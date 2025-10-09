from app.tools.ai_search import AiSearch
from app.tools.web_search import WebSearch
class RetrieverAgent:
    name = "retriever"
    def __init__(self):
        self.ai = AiSearch()
        self.web = WebSearch()
    def run(self, query: str, memory: dict):
        docs = self.ai.search(query) or self.web.search(query)
        memory["docs"] = docs
        memory["citations"] = [f"{d['title']} ({d.get('pmid','n/a')}) — {d['url']}" for d in docs]
        return docs
