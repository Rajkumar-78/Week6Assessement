"""Shared paths/settings."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MINILM = "sentence-transformers/all-MiniLM-L6-v2"
DIM = 384


def docs_dir() -> Path:
    """Folder holding the policy/manual documents (override with DOCS_DIR)."""
    p = Path(os.getenv("DOCS_DIR", ROOT / "data" / "docs"))
    p.mkdir(parents=True, exist_ok=True)
    return p
