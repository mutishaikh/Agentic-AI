import re
class Redactor:
    def redact(self, text: str) -> str:
        text = re.sub(r"[\w\.-]+@[\w\.-]+", "[REDACTED_EMAIL]", text)
        text = re.sub(r"\b\d{2,}\b", "[REDACTED_NUM]", text)
        return text
