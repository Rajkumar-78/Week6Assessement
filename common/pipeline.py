"""Document -> chunks with metadata and stable ids."""
import hashlib
import re
import uuid
from datetime import date
from pathlib import Path

from .chunkers import chunk_text
from .config import docs_dir
from .loaders import DOC_TYPES, load_document

HEADING_RE = re.compile(r"^\s*\d+\.\s+\S.*$", re.MULTILINE)


def stable_id(source: str, page: int, chunk_index: int) -> str:
    """Same place in the same document -> same id (uuid5), so re-indexing upserts
    instead of duplicating. Editing text changes content_hash, not the id."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{source}|{page}|{chunk_index}"))


def content_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def section_for(page_text: str, chunk: str) -> str:
    """Nearest heading at or before the chunk start (falls back to first heading)."""
    heads = [(m.start(), m.group().strip()) for m in HEADING_RE.finditer(page_text)]
    if not heads:
        return "N/A"
    pos = page_text.find(chunk[:40])
    pos = 0 if pos < 0 else pos
    best = heads[0][1]
    for start, title in heads:
        if start <= pos:
            best = title
    return re.sub(r"^\d+\.\s*", "", best)


def build_chunks(path, method="recursive", size=512, overlap=50) -> list[dict]:
    """Chunk one file page by page (so every chunk has an exact page number)."""
    path = Path(path)
    doc_type, pages = load_document(path)
    created = date.fromtimestamp(path.stat().st_mtime).isoformat()
    chunks = []
    for pg in pages:
        for idx, text in enumerate(chunk_text(pg["text"], method, size, overlap)):
            chunks.append({
                "id": stable_id(path.name, pg["page"], idx),
                "text": text,
                "metadata": {
                    "source": path.name, "page": pg["page"],
                    "section": section_for(pg["text"], text),
                    "created": created, "chunk_index": idx,
                    "doc_type": doc_type, "content_hash": content_hash(text),
                },
            })
    return chunks


def build_all_chunks(folder=None, method="recursive", size=512, overlap=50) -> list[dict]:
    folder = Path(folder) if folder else docs_dir()
    out = []
    for p in sorted(folder.iterdir()):
        if p.suffix.lower() in DOC_TYPES:
            out.extend(build_chunks(p, method, size, overlap))
    return out


def describe_chunk(chunk: dict) -> str:
    """Citation string for a chunk."""
    m = chunk["metadata"] if "metadata" in chunk else chunk
    return (f'{m["source"]}, page {m["page"]}, section "{m["section"]}" '
            f'[{m["doc_type"]}, chunk {m["chunk_index"]}, created {m["created"]}]')
