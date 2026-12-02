import json
from pathlib import Path
import numpy as np
import faiss

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_FILE = ROOT / "task2_chunking" / "chunks.jsonl"
EMBEDDINGS_FILE = ROOT / "task1_embeddings" / "embeddings.npz"

def main():
    if not CHUNKS_FILE.exists():
        raise SystemExit("Run Task 2 first. chunks.jsonl not found.")

    if not EMBEDDINGS_FILE.exists():
        raise SystemExit("Run Task 1 first. embeddings.npz not found.")

    chunks = [
        json.loads(line)
        for line in CHUNKS_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    saved = np.load(EMBEDDINGS_FILE)
    vectors = saved["embeddings"].astype("float32")

    if len(chunks) != len(vectors):
        raise SystemExit(
            f"Chunk/vector mismatch: {len(chunks)} chunks, {len(vectors)} vectors"
        )

    dimension = vectors.shape[1]

    exact_index = faiss.IndexFlatIP(dimension)
    exact_index.add(vectors)

    hnsw_index = faiss.IndexHNSWFlat(
        dimension, 32, faiss.METRIC_INNER_PRODUCT
    )
    hnsw_index.hnsw.efConstruction = 100
    hnsw_index.hnsw.efSearch = 64
    hnsw_index.add(vectors)

    query = vectors[:1]

    exact_scores, exact_ids = exact_index.search(query, min(3, len(chunks)))
    hnsw_scores, hnsw_ids = hnsw_index.search(query, min(3, len(chunks)))

    print("TASK 3: FAISS VECTOR STORAGE")
    print("----------------------------")
    print("Vectors:", len(vectors))
    print("Dimensions:", dimension)
    print("Exact FAISS index:", exact_index.ntotal)
    print("HNSW index:", hnsw_index.ntotal)

    print("\nExact search results:")
    for score, idx in zip(exact_scores[0], exact_ids[0]):
        print(round(float(score), 4), chunks[idx]["source"], chunks[idx]["text"][:100])

    print("\nHNSW search results:")
    for score, idx in zip(hnsw_scores[0], hnsw_ids[0]):
        print(round(float(score), 4), chunks[idx]["source"], chunks[idx]["text"][:100])

    faiss.write_index(exact_index, str(ROOT / "task3_vector_storage" / "faiss.index"))
    faiss.write_index(hnsw_index, str(ROOT / "task3_vector_storage" / "hnsw.index"))

    print("\nSaved FAISS and HNSW indexes.")
    print("Task 3 FAISS experiment completed.")

if __name__ == "__main__":
    main()
