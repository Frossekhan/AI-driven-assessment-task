import fitz
from typing import Optional


class ResumeParser:
    @staticmethod
    def extract_text(pdf_path: str) -> str:
        # Use PyMuPDF (fitz) to extract text. Let import errors propagate so
        # the environment must have PyMuPDF installed for the real demo.
        doc = fitz.open(pdf_path)
        text = []
        for page in doc:
            try:
                page_text = page.get_text()
                if page_text:
                    text.append(page_text)
            except Exception:
                continue
        return "\n".join(text)
