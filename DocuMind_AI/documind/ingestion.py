from io import BytesIO
from pathlib import Path

def extract_text(data: bytes, filename: str) -> str:
    """Extract text from supported document formats."""
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        text = data.decode("utf-8", errors="replace")
    elif suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(BytesIO(data))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            raise ValueError(f"Could not read PDF: {exc}") from exc
    elif suffix == ".docx":
        try:
            from docx import Document
            doc = Document(BytesIO(data))
            text = "\n".join(p.text for p in doc.paragraphs)
            for table in doc.tables:
                for row in table.rows:
                    text += "\n" + " | ".join(cell.text for cell in row.cells)
        except Exception as exc:
            raise ValueError(f"Could not read DOCX: {exc}") from exc
    else:
        raise ValueError("Unsupported format. Upload PDF, DOCX or TXT.")
    text = text.strip()
    if not text:
        raise ValueError("No extractable text found. Scanned/image-only PDFs need OCR.")
    return text
