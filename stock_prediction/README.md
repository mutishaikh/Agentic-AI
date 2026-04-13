# Hugging Face Stock Direction Model (NVDA / NVO)

This folder contains a training script that fine-tunes a Hugging Face model to predict whether the **next day close** will be higher than today's close for:
- `NVDA` (NVIDIA)
- `NVO` (Novo Nordisk)

## Approach

- Data source: Yahoo Finance (`yfinance`) daily OHLCV prices.
- Feature engineering:
  - Daily return buckets (e.g., `drop_big`, `flat`, `rise_big`).
  - Volume ratio buckets relative to the 20-day volume mean.
- Input format:
  - A rolling window of daily buckets is converted into a token sequence.
- Model:
  - `distilbert-base-uncased` from Hugging Face, fine-tuned with `Trainer` for binary classification.

## Install

```bash
pip install torch transformers datasets yfinance scikit-learn pandas numpy
```

## Train

```bash
python stock_prediction/train_hf_stock_model.py \
  --ticker NVDA \
  --start-date 2018-01-01 \
  --end-date 2026-01-01 \
  --epochs 3 \
  --output-dir artifacts/nvda_distilbert
```

For Novo Nordisk:

```bash
python stock_prediction/train_hf_stock_model.py --ticker NVO --output-dir artifacts/nvo_distilbert
```

## Output

The script writes:
- Fine-tuned model + tokenizer in `<output-dir>/final_model`
- Metrics in `<output-dir>/metrics.txt`

Metrics include accuracy, precision, recall, and F1 on the time-ordered test split.
