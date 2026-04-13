#!/usr/bin/env python3
"""Fine-tune a Hugging Face model to predict next-day stock direction.

This script:
1. Downloads daily historical prices for a ticker (NVDA or NVO by default).
2. Converts rolling windows of OHLCV features into token sequences.
3. Fine-tunes DistilBERT for binary classification:
   - label 1: next close > current close
   - label 0: next close <= current close
4. Evaluates and saves the trained model/tokenizer.
"""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import pandas as pd
import torch
import yfinance as yf
from datasets import Dataset
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    DataCollatorWithPadding,
    Trainer,
    TrainingArguments,
)


@dataclass
class Config:
    ticker: str
    start_date: str
    end_date: str
    window: int
    pretrained_model: str
    output_dir: str
    train_split: float
    epochs: int
    batch_size: int
    learning_rate: float
    seed: int


def set_seed(seed: int) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def load_prices(ticker: str, start_date: str, end_date: str) -> pd.DataFrame:
    df = yf.download(ticker, start=start_date, end=end_date, auto_adjust=True, progress=False)
    if df.empty:
        raise ValueError(
            f"No price data returned for {ticker}. Check ticker symbol and date range."
        )
    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna().copy()
    return df


def _bucketize_return(value: float) -> str:
    if value < -0.02:
        return "drop_big"
    if value < -0.005:
        return "drop_small"
    if value <= 0.005:
        return "flat"
    if value <= 0.02:
        return "rise_small"
    return "rise_big"


def _bucketize_volume_ratio(value: float) -> str:
    if value < 0.7:
        return "vol_low"
    if value < 1.3:
        return "vol_norm"
    return "vol_high"


def build_text_samples(df: pd.DataFrame, window: int) -> pd.DataFrame:
    prices = df.copy()
    prices["return_1d"] = prices["Close"].pct_change()
    prices["volume_ratio"] = prices["Volume"] / prices["Volume"].rolling(20).mean()
    prices = prices.dropna().copy()

    rows: List[Dict[str, object]] = []
    for idx in range(window, len(prices) - 1):
        window_df = prices.iloc[idx - window : idx]
        tokens = []
        for _, row in window_df.iterrows():
            tokens.append(
                f"ret_{_bucketize_return(float(row['return_1d']))} {_bucketize_volume_ratio(float(row['volume_ratio']))}"
            )

        text = " [SEP] ".join(tokens)
        current_close = float(prices.iloc[idx]["Close"])
        next_close = float(prices.iloc[idx + 1]["Close"])
        label = int(next_close > current_close)

        rows.append(
            {
                "text": text,
                "label": label,
                "date": str(prices.index[idx].date()),
                "current_close": current_close,
                "next_close": next_close,
            }
        )

    samples = pd.DataFrame(rows)
    if samples.empty:
        raise ValueError(
            "No training samples were created. Increase the date range or reduce --window."
        )
    return samples


def split_dataset(samples: pd.DataFrame, train_split: float) -> tuple[Dataset, Dataset]:
    split_idx = int(len(samples) * train_split)
    if split_idx <= 0 or split_idx >= len(samples):
        raise ValueError("train_split generated an empty train or test partition.")

    train_df = samples.iloc[:split_idx].copy()
    test_df = samples.iloc[split_idx:].copy()

    train_ds = Dataset.from_pandas(train_df[["text", "label"]], preserve_index=False)
    test_ds = Dataset.from_pandas(test_df[["text", "label"]], preserve_index=False)
    return train_ds, test_ds


def tokenize_datasets(train_ds: Dataset, test_ds: Dataset, model_name: str):
    tokenizer = AutoTokenizer.from_pretrained(model_name)

    def _tok(batch):
        return tokenizer(batch["text"], truncation=True, max_length=256)

    train_tok = train_ds.map(_tok, batched=True)
    test_tok = test_ds.map(_tok, batched=True)
    return tokenizer, train_tok, test_tok


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = np.argmax(logits, axis=-1)
    return {
        "accuracy": accuracy_score(labels, preds),
        "precision": precision_score(labels, preds, zero_division=0),
        "recall": recall_score(labels, preds, zero_division=0),
        "f1": f1_score(labels, preds, zero_division=0),
    }


def train_model(cfg: Config) -> Dict[str, float]:
    set_seed(cfg.seed)

    prices = load_prices(cfg.ticker, cfg.start_date, cfg.end_date)
    samples = build_text_samples(prices, window=cfg.window)
    train_ds, test_ds = split_dataset(samples, train_split=cfg.train_split)

    tokenizer, train_tok, test_tok = tokenize_datasets(
        train_ds, test_ds, model_name=cfg.pretrained_model
    )

    model = AutoModelForSequenceClassification.from_pretrained(
        cfg.pretrained_model,
        num_labels=2,
    )

    args = TrainingArguments(
        output_dir=cfg.output_dir,
        learning_rate=cfg.learning_rate,
        per_device_train_batch_size=cfg.batch_size,
        per_device_eval_batch_size=cfg.batch_size,
        num_train_epochs=cfg.epochs,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        logging_steps=25,
        load_best_model_at_end=True,
        metric_for_best_model="f1",
        greater_is_better=True,
        seed=cfg.seed,
        report_to=[],
    )

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=train_tok,
        eval_dataset=test_tok,
        tokenizer=tokenizer,
        data_collator=DataCollatorWithPadding(tokenizer=tokenizer),
        compute_metrics=compute_metrics,
    )

    trainer.train()
    metrics = trainer.evaluate()

    model_dir = os.path.join(cfg.output_dir, "final_model")
    trainer.save_model(model_dir)
    tokenizer.save_pretrained(model_dir)

    metrics_path = os.path.join(cfg.output_dir, "metrics.txt")
    with open(metrics_path, "w", encoding="utf-8") as f:
        for k, v in metrics.items():
            f.write(f"{k}: {v}\n")

    return metrics


def parse_args() -> Config:
    parser = argparse.ArgumentParser(
        description="Fine-tune a Hugging Face model for next-day NVDA/NVO direction prediction"
    )
    parser.add_argument("--ticker", type=str, default="NVDA", choices=["NVDA", "NVO"])
    parser.add_argument("--start-date", type=str, default="2018-01-01")
    parser.add_argument("--end-date", type=str, default="2026-01-01")
    parser.add_argument("--window", type=int, default=20)
    parser.add_argument("--pretrained-model", type=str, default="distilbert-base-uncased")
    parser.add_argument("--output-dir", type=str, default="artifacts/stock_hf_model")
    parser.add_argument("--train-split", type=float, default=0.8)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--learning-rate", type=float, default=2e-5)
    parser.add_argument("--seed", type=int, default=42)

    args = parser.parse_args()
    return Config(
        ticker=args.ticker,
        start_date=args.start_date,
        end_date=args.end_date,
        window=args.window,
        pretrained_model=args.pretrained_model,
        output_dir=args.output_dir,
        train_split=args.train_split,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        seed=args.seed,
    )


def main() -> None:
    cfg = parse_args()
    metrics = train_model(cfg)
    print("Training completed.")
    for key, value in metrics.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
