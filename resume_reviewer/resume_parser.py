"""
resume_parser.py
----------------
Extracts plain text from PDF, DOCX, or TXT resume files.
"""
import os


def extract_text_from_file(filepath: str) -> str:
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".pdf":
        return _from_pdf(filepath)
    elif ext == ".docx":
        return _from_docx(filepath)
    else:
        return _from_txt(filepath)


def _from_pdf(filepath: str) -> str:
    try:
        import PyPDF2
        text_parts = []
        with open(filepath, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        return "\n".join(text_parts)
    except Exception as exc:
        raise RuntimeError(f"PDF extraction failed: {exc}")


def _from_docx(filepath: str) -> str:
    try:
        from docx import Document
        doc = Document(filepath)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)
    except Exception as exc:
        raise RuntimeError(f"DOCX extraction failed: {exc}")


def _from_txt(filepath: str) -> str:
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as exc:
        raise RuntimeError(f"TXT extraction failed: {exc}")
