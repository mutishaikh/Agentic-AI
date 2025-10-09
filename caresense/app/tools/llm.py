import os
USE_MOCKS = os.getenv("USE_MOCKS", "true").lower() == "true"

class LLM:
    def __init__(self):
        pass

    def extract(self, schema: str, text: str):
        if USE_MOCKS:
            return {
                "population": "Adults with heart failure",
                "intervention": "SGLT2 inhibitor",
                "comparator": "Placebo or standard of care",
                "outcomes": ["All-cause mortality", "Hospitalization"],
                "design": "Randomized controlled trial",
                "quality": 2
            }
        raise NotImplementedError("Wire your LLM endpoint and return parsed JSON")

    def format(self, template_name: str, context: dict) -> str:
        tldr = context.get("decision", "SGLT2 inhibitors likely reduce HF hospitalization in our cohort.")
        pico = context.get("pico", {})
        applicability = context.get("applicability", {})
        citations = context.get("citations", [])
        return f"""# Evidence Brief\n\n**TL;DR:** {tldr}\n\n## PICO\n- Population: {pico.get('population')}\n- Intervention: {pico.get('intervention')}\n- Comparator: {pico.get('comparator')}\n- Outcomes: {', '.join(pico.get('outcomes', []))}\n- Design: {pico.get('design')} (Quality: {pico.get('quality')})\n\n## Applicability\n- Eligible cohort: {applicability.get('eligible_pct', '—')}%\n- N (synthetic): {applicability.get('n', '—')}\n\n## Citations\n{chr(10).join(f'- {c}' for c in citations)}\n"""
