import json
class FhirRules:
    def __init__(self, bundle_path: str):
        with open(bundle_path, "r", encoding="utf-8") as f:
            self.bundle = json.load(f)
    def evaluate(self, pico: dict):
        patients = {e["resource"]["id"]: e["resource"]
                    for e in self.bundle["entry"]
                    if e["resource"]["resourceType"] == "Patient"}
        conditions = [e["resource"] for e in self.bundle["entry"]
                      if e["resource"]["resourceType"] == "Condition"]
        hf_codes = {"84114008"}
        hf_patients = set([c["subject"]["reference"].split("/")[-1]
                           for c in conditions
                           if c["code"]["coding"][0]["code"] in hf_codes])
        n = len(patients)
        eligible = len(hf_patients & set(patients.keys()))
        eligible_pct = round(100 * eligible / n, 1) if n else 0.0
        return {"n": n, "eligible": eligible, "eligible_pct": eligible_pct}
