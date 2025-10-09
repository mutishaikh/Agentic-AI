import argparse
from rich import print
from app.agents.planner import PlannerAgent
from app.agents.retriever import RetrieverAgent
from app.agents.ie_pico import IEAgent
from app.agents.cohort_fhir import CohortAgent
from app.agents.safety import SafetyAgent
from app.agents.brief import BriefAgent
from app.agents.publisher import PublisherAgent

def run(query: str):
    memory = {"query": query}
    planner = PlannerAgent()
    steps = planner.plan(query)
    agents = {
        "retrieve": RetrieverAgent(),
        "extract_pico": IEAgent(),
        "cohort_check": CohortAgent(),
        "safety_review": SafetyAgent(),
        "draft_brief": BriefAgent(),
        "publish": PublisherAgent(),
    }
    for name, args in steps:
        print(f"[bold cyan]>> Step:[/bold cyan] {name}")
        if name == "retrieve":
            agents[name].run(args.get("query"), memory)
        elif name == "publish":
            res = agents[name].run(memory, **args)
            print(f"[green]Published:[/green] {res['path']}")
        else:
            agents[name].run(memory)
    print("\n[bold]Final memory keys:[/bold]", list(memory.keys()))
    return memory

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--query", default="heart failure SGLT2 outcome RCT")
    args = p.parse_args()
    run(args.query)
