
import os
import time

from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import (Distance, FieldCondition, Filter, FilterSelector,
                                  HnswConfigDiff, MatchValue, OptimizersConfigDiff,
                                  PointStruct, Range, VectorParams)

from common.config import DIM, docs_dir
from common.embedder import get_embedder
from common.pipeline import build_all_chunks
from common.sample_docs import create_sample_docs

load_dotenv()
NAME = "chunks_demo"


def status(client, title):
    info = client.get_collection(NAME)
    print(f"[{title}] status={info.status} points={info.points_count} "
          f"indexed_vectors={info.indexed_vectors_count}")


def show(points):
    for p in points:
        print(f"   {p.score:.3f}  {p.payload['source']} p.{p.payload['page']}  ({p.payload['doc_type']})")


def main():
    create_sample_docs()
    chunks = build_all_chunks(docs_dir(), "recursive", 512, 50)
    emb = get_embedder()
    vecs = emb.encode([c["text"] for c in chunks])
    qvec = emb.encode(["How many days of annual leave do I get?"])[0].tolist()

    client = QdrantClient(url=os.getenv("QDRANT_URL", "http://localhost:6333"))
    if client.collection_exists(NAME):
        client.delete_collection(NAME)
    client.create_collection(
        NAME,
        vectors_config=VectorParams(size=DIM, distance=Distance.COSINE),
        hnsw_config=HnswConfigDiff(m=16, ef_construct=100),
        optimizers_config=OptimizersConfigDiff(indexing_threshold=0),   # 0 = HNSW indexing disabled
    )
    client.create_payload_index(NAME, "doc_type", field_schema="keyword")
    client.create_payload_index(NAME, "page", field_schema="integer")
    client.create_payload_index(NAME, "source", field_schema="keyword")

    def upsert_all():
        client.upsert(NAME, points=[PointStruct(id=c["id"], vector=v.tolist(),
                                                payload={**c["metadata"], "text": c["text"]})
                                    for c, v in zip(chunks, vecs)], wait=True)

    upsert_all()
    status(client, "BEFORE index (HNSW off, exact scan)")

    client.update_collection(NAME, optimizers_config=OptimizersConfigDiff(indexing_threshold=1))
    for _ in range(30):                         # wait for the optimizer to build the index
        if str(client.get_collection(NAME).status).lower().endswith("green"):
            break
        time.sleep(1)
    status(client, "AFTER index (HNSW built)")

    print("\n--- Filtered searches ---")
    pdf = Filter(must=[FieldCondition(key="doc_type", match=MatchValue(value="PDF"))])
    res = client.query_points(NAME, query=qvec, query_filter=pdf, limit=5).points
    print(f"doc_type=PDF: {len(res)} results"); show(res)
    p3 = Filter(must=[FieldCondition(key="page", range=Range(gte=3))])
    res = client.query_points(NAME, query=qvec, query_filter=p3, limit=5).points
    print(f"page >= 3: {len(res)} results"); show(res)

    before = client.count(NAME).count
    upsert_all()
    print(f"\nRe-upsert: {before} -> {client.count(NAME).count} points (no growth)")

    client.delete(NAME, points_selector=FilterSelector(filter=Filter(
        must=[FieldCondition(key="source", match=MatchValue(value="expense_policy.txt"))])), wait=True)
    print(f"After deleting source 'expense_policy.txt': {client.count(NAME).count} points")


if __name__ == "__main__":
    main()
