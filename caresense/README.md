# CareSense — Agentic Literature-to-Insight Demo (Microsoft Agent Framework)

**One-liner:** A multi-agent app that scans medical literature, extracts structured insights (PICO, outcomes),
checks against a synthetic FHIR patient cohort, and produces an “evidence brief”.

## Quick start (local dev)

```bash
# 1) Create venv and install
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2) Run the pipeline once (uses synthetic data + local LLM stubs)
python app/orchestration/run_pipeline.py --query "heart failure SGLT2 outcome RCT"

# 3) Start a thin API for the brief
uvicorn webapi.main:app --reload
```

> This scaffold includes stubbed calls to the Microsoft Agent Framework.
> Replace TODOs to wire your actual Agent Framework SDK / Azure AI Foundry Agent Service endpoints and tools.

## Structure

```
caresense/
  app/
    agents/                 # Planner, Retriever, IE (PICO), Cohort, Safety, Brief, Publisher
    tools/                  # Web/Azure Search tool stubs, FHIR rules, redactor, export
    orchestration/          # Runner that chains agents
    data/fhir_synthetic/    # Synthetic FHIR bundle
  webapi/                   # FastAPI façade (ingest + get brief)
  infra/                    # IaC placeholders
  clients/                  # (Optional) clients like a Teams tab
```

## Environment variables

Create a `.env` file (or set in your shell) if you wire to Azure resources:

- `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`
- `AZURE_SEARCH_ENDPOINT`, `AZURE_SEARCH_API_KEY`, `AZURE_SEARCH_INDEX` (e.g., `papers`)
- `AGENT_SERVICE_ENDPOINT`, `AGENT_SERVICE_API_KEY`
- `STORAGE_CONN` (for exporting briefs)


## Autonomous Postdoc Job Agent

A new autonomous workflow is available under `app/job_agent/`.

### What it does
- Searches LinkedIn postdoc postings daily (default: **8:00 AM** in `America/New_York`).
- Builds job-specific CV + cover letter + application-answer packages for each posting.
- Saves artifacts to `app/job_agent/output/` and tracks seen jobs in `app/job_agent/state/seen_jobs.json`.

### Run once
```bash
python -m app.job_agent.run_job_agent --once \
  --profile app/job_agent/profile.sample.json \
  --keywords "postdoctoral researcher machine learning" \
  --top-n 5
```

### Run continuously at 8:00 AM every day
```bash
python -m app.job_agent.run_job_agent \
  --profile app/job_agent/profile.sample.json \
  --hour 8 --timezone America/New_York
```

### Personalize for your profile
1. Copy `app/job_agent/profile.sample.json` and replace name, email, skills, publications, and achievements.
2. Replace `app/job_agent/base_cv.md` with your real CV content.
3. Run once with `--once`, verify outputs, then run continuously.

### LinkedIn API configuration
Set:
- `LINKEDIN_API_KEY`
- `LINKEDIN_API_HOST` (optional; defaults to `linkedin-data-api.p.rapidapi.com`)

If no API key is set, the agent runs in mock mode with synthetic job results.

## Notes

- Uses **synthetic** data only. No PHI.
- The `llm` calls are mocked by default so the demo runs offline.
  Flip `USE_MOCKS=false` to integrate with your services.
