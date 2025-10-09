.PHONY: setup run api lint

setup:
	python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt

run:
	python app/orchestration/run_pipeline.py --query "heart failure SGLT2 outcome RCT"

api:
	uvicorn webapi.main:app --reload
