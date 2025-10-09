from app.tools.fhir_rules import FhirRules
class CohortAgent:
    name = "cohort"
    def __init__(self, bundle_path: str = "app/data/fhir_synthetic/bundle.json"):
        self.rules = FhirRules(bundle_path)
    def run(self, memory: dict):
        pico = memory.get("pico", {})
        fit = self.rules.evaluate(pico)
        memory["applicability"] = fit
        return fit
