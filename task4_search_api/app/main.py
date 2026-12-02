
import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile

from common.config import docs_dir
from common.embedder import get_embedder
from common.loaders import DOC_TYPES
from common.sample_docs import create_sample_docs

from . import indexer, store
from .schemas import SearchHit, SearchRequest, SearchResponse

load_dotenv()
MAX_UPLOAD = 10 * 1024 * 1024


@asynccontextmanager
async def lifespan(app: FastAPI):
    # model and DB client are created ONCE at startup, not per request
    app.state.embedder = get_embedder()
    app.state.client = store.get_client()
    store.ensure_collection(app.state.client, app.state.embedder.dim)
    if os.getenv("AUTO_INDEX", "1") == "1":
        folder = docs_dir()
        create_sample_docs(folder)               # only creates missing sample files
        indexer.index_folder(app.state.client, app.state.embedder, folder)
    yield


app = FastAPI(title="Semantic Search Service", version="1.0", lifespan=lifespan)


def require_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")):
    expected = os.getenv("API_KEY")
    if not expected:
        raise HTTPException(500, "API_KEY is not configured on the server")
    if not x_api_key or not secrets.compare_digest(x_api_key, expected):
        raise HTTPException(401, "Invalid or missing API key")


@app.get("/health")
def health():
    return {"status": "ok", "model": app.state.embedder.name,
            "points": store.count(app.state.client)}


@app.post("/search", response_model=SearchResponse, dependencies=[Depends(require_api_key)])
def search(req: SearchRequest):
    vector = app.state.embedder.encode([req.query])[0]
    points = store.search(app.state.client, vector, req.top_k, req.doc_type, req.min_score)
    results = [SearchHit(source=p.payload["source"], page=p.payload["page"],
                         section=p.payload["section"], score=round(p.score, 4),
                         text=p.payload["text"]) for p in points]
    return SearchResponse(query=req.query, count=len(results), results=results)


@app.post("/documents", status_code=201, dependencies=[Depends(require_api_key)])
def upload_document(file: UploadFile = File(...)):
    name = Path(file.filename or "").name            # strip any path -> no path traversal
    if Path(name).suffix.lower() not in DOC_TYPES:
        raise HTTPException(415, f"Only {', '.join(DOC_TYPES)} files are supported")
    data = file.file.read(MAX_UPLOAD + 1)
    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "File larger than 10 MB")
    path = docs_dir() / name
    path.write_bytes(data)
    try:
        n = indexer.index_file(app.state.client, app.state.embedder, path)
    except Exception as exc:
        path.unlink(missing_ok=True)
        raise HTTPException(422, f"Could not read document: {exc}")
    return {"source": name, "chunks_indexed": n, "total_points": store.count(app.state.client)}
