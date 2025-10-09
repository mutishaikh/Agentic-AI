from app.tools.llm import LLM
class BriefAgent:
    name = "brief"
    def __init__(self):
        self.llm = LLM()
    def run(self, memory: dict):
        brief = self.llm.format("brief_template.md", memory)
        memory["brief"] = brief
        return brief
