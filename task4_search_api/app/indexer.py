
from pathlib import Path

from common.loaders import DOC_TYPES
from common.pipeline import build_chunks

from . import store

CHUNK_SIZE, CHUNK_OVERLAP = 512, 50


def index_file(client, embedder, path: Path) -> int:
    chunks = build_chunks(path, "recursive", CHUNK_SIZE, CHUNK_OVERLAP)
    if chunks:
        vectors = embedder.encode([c["text"] for c in chunks])
        store.upsert_chunks(client, chunks, vectors)
    # remove chunks of this source that no longer exist (e.g. document got shorter)
    stale = store.stale_ids(client, path.name, {c["id"] for c in chunks})
    if stale:
        from qdrant_client.models import PointIdsList
        client.delete(store.COLLECTION, points_selector=PointIdsList(points=stale), wait=True)
    return len(chunks)


def index_folder(client, embedder, folder: Path) -> int:
    return sum(index_file(client, embedder, p) for p in sorted(folder.iterdir())
               if p.suffix.lower() in DOC_TYPES)
