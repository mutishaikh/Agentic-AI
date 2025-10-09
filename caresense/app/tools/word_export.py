from pathlib import Path
class WordExport:
    def export(self, brief_md: str, out_dir: str = "dist") -> str:
        Path(out_dir).mkdir(parents=True, exist_ok=True)
        out_path = Path(out_dir) / "evidence_brief.md"
        out_path.write_text(brief_md, encoding="utf-8")
        return str(out_path)
