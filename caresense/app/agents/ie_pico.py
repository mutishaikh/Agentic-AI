from app.tools.llm import LLM
class IEAgent:
    name = "ie_pico"
    def __init__(self):
        self.llm = LLM()
    def run(self, memory: dict):
        abstracts = memory.get("docs", [])
        if not abstracts:
            raise ValueError("No docs to extract from")
        pico = self.llm.extract(schema="pico_v1", text=abstracts[0]["abstract"])
        memory["pico"] = pico
        return pico
