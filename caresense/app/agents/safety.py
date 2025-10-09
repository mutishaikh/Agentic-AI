from app.tools.redactor import Redactor
class SafetyAgent:
    name = "safety"
    def __init__(self):
        self.red = Redactor()
    def run(self, memory: dict):
        redacted_docs = []
        for d in memory.get("docs", []):
            d2 = dict(d)
            d2["abstract"] = self.red.redact(d2.get("abstract",""))
            redacted_docs.append(d2)
        memory["docs_redacted"] = redacted_docs
        return {"status": "ok", "redacted_docs": len(redacted_docs)}
