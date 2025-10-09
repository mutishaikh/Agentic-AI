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

## Notes

- Uses **synthetic** data only. No PHI.
- The `llm` calls are mocked by default so the demo runs offline.
  Flip `USE_MOCKS=false` to integrate with your services.
