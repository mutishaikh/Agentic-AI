import os
class AiSearch:
    def __init__(self):
        self.endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
        self.api_key = os.getenv("AZURE_SEARCH_API_KEY")
        self.index = os.getenv("AZURE_SEARCH_INDEX", "papers")
    def search(self, query: str):
        return [{
            "title": "Dapagliflozin in Patients with Heart Failure",
            "pmid": "31474176",
            "abstract": "In patients with heart failure, SGLT2 inhibitors reduced risk of worsening HF... (mock abstract)",
            "url": "https://pubmed.ncbi.nlm.nih.gov/31474176/"
        }]
