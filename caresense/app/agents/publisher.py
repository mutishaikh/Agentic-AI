from app.tools.word_export import WordExport
class PublisherAgent:
    name = "publisher"
    def __init__(self):
        self.exporter = WordExport()
    def run(self, memory: dict, channel: str = "file"):
        brief_md = memory.get("brief", "# Evidence Brief\n\n(No content)")
        path = self.exporter.export(brief_md)
        memory["artifact_path"] = path
        return {"channel": channel, "path": path}
