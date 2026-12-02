
import os

from qdrant_client import QdrantClient
from qdrant_client.models import (Distance, FieldCondition, Filter, FilterSelector,
                                  MatchValue, PointStruct, VectorParams)

COLLECTION = "policy_chunks"


def get_client() -> QdrantClient:
    url = os.getenv("QDRANT_URL")
    return QdrantClient(url=url) if url else QdrantClient(":memory:")


def ensure_collection(client: QdrantClient, dim: int = 384):
    if not client.collection_exists(COLLECTION):
        client.create_collection(COLLECTION,
                                 vectors_config=VectorParams(size=dim, distance=Distance.COSINE))
        try:
            client.create_payload_index(COLLECTION, "doc_type", field_schema="keyword")
            client.create_payload_index(COLLECTION, "source", field_schema="keyword")
        except Exception:      # local mode ignores payload indexes
            pass


def upsert_chunks(client, chunks, vectors):
    client.upsert(COLLECTION, wait=True, points=[
        PointStruct(id=c["id"], vector=v.tolist(), payload={**c["metadata"], "text": c["text"]})
        for c, v in zip(chunks, vectors)])


def _source_filter(source):
    return Filter(must=[FieldCondition(key="source", match=MatchValue(value=source))])


def delete_source(client, source):
    client.delete(COLLECTION, points_selector=FilterSelector(filter=_source_filter(source)), wait=True)


def stale_ids(client, source, keep_ids):
    ids, offset = [], None
    while True:
        pts, offset = client.scroll(COLLECTION, scroll_filter=_source_filter(source),
                                    limit=256, offset=offset, with_payload=False)
        ids += [str(p.id) for p in pts if str(p.id) not in keep_ids]
        if offset is None:
            return ids


def count(client) -> int:
    return client.count(COLLECTION).count


def search(client, vector, top_k, doc_type=None, min_score=None):
    flt = None
    if doc_type:
        flt = Filter(must=[FieldCondition(key="doc_type", match=MatchValue(value=doc_type))])
    return client.query_points(COLLECTION, query=vector.tolist(), query_filter=flt, limit=top_k,
                               score_threshold=min_score, with_payload=True).points
