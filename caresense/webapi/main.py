from fastapi import FastAPI, Query
from pydantic import BaseModel
from app.orchestration.run_pipeline import run

app = FastAPI(title="CareSense Demo API")

class BriefResponse(BaseModel):
    path: str
    tldr: str | None = None

@app.get("/brief", response_model=BriefResponse)
def brief(query: str = Query("heart failure SGLT2 outcome RCT")):
    memory = run(query)
    return BriefResponse(path=memory.get("artifact_path"), tldr=memory.get("decision"))
