from pathlib import Path
from datetime import datetime
import pymupdf
from docx import Document

ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT / "data" / "docs"

def load_documents():
    documents = []

    for path in sorted(DOCS_DIR.iterdir()):
        if not path.is_file():
            continue

        if path.suffix.lower() not in [".pdf", ".docx", ".txt"]:
            continue

        created_date = datetime.fromtimestamp(
            path.stat().st_ctime
        ).date().isoformat()

        if path.suffix.lower() == ".pdf":
            pdf = pymupdf.open(path)
            for page_number, page in enumerate(pdf, start=1):
                text = page.get_text().strip()
                if text:
                    documents.append({
                        "source": path.name,
                        "page": page_number,
                        "text": text,
                        "doc_type": "pdf",
                        "created_date": created_date
                    })
            pdf.close()

        elif path.suffix.lower() == ".docx":
            doc = Document(path)
            text = "\n".join(
                p.text for p in doc.paragraphs if p.text.strip()
            )
            if text:
                documents.append({
                    "source": path.name,
                    "page": 1,
                    "text": text,
                    "doc_type": "docx",
                    "created_date": created_date
                })

        elif path.suffix.lower() == ".txt":
            text = path.read_text(encoding="utf-8").strip()
            if text:
                documents.append({
                    "source": path.name,
                    "page": 1,
                    "text": text,
                    "doc_type": "txt",
                    "created_date": created_date
                })

    return documents
