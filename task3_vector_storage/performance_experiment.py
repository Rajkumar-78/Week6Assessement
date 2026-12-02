import json
import time
from pathlib import Path
import numpy as np
import faiss

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_FILE = ROOT / "task2_chunking" / "chunks.jsonl"
EMBEDDINGS_FILE = ROOT / "task1_embeddings" / "embeddings.npz"

def main():
    chunks = [
        json.loads(line)
        for line in CHUNKS_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    vectors = np.load(EMBEDDINGS_FILE)["embeddings"].astype("float32")

    if len(chunks) != len(vectors):
        raise SystemExit("Chunk/vector count mismatch.")

    dimension = vectors.shape[1]

    exact = faiss.IndexFlatIP(dimension)
    exact.add(vectors)

    hnsw = faiss.IndexHNSWFlat(
        dimension, 32, faiss.METRIC_INNER_PRODUCT
    )
    hnsw.hnsw.efSearch = 64
    hnsw.add(vectors)

    query = vectors[:1]
    k = min(10, len(chunks))

    start = time.perf_counter()
    exact.search(query, k)
    exact_ms = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    hnsw.search(query, k)
    hnsw_ms = (time.perf_counter() - start) * 1000

    exact_ids = set(exact.search(query, k)[1][0])
    hnsw_ids = set(hnsw.search(query, k)[1][0])
    recall = len(exact_ids & hnsw_ids) / len(exact_ids)

    print("TASK 3: PERFORMANCE AND FILTERED SEARCH")
    print("---------------------------------------")
    print(f"Exact search: {exact_ms:.3f} ms")
    print(f"HNSW search: {hnsw_ms:.3f} ms")
    print(f"Recall@{k}: {recall:.2f}")

    pdf_ids = [
        i for i, chunk in enumerate(chunks)
        if chunk["doc_type"].lower() == "pdf"
    ]

    filtered = [
        (float(np.dot(vectors[i], query[0])), i)
        for i in pdf_ids
    ]
    filtered.sort(reverse=True)

    print("\nFiltered search (doc_type=PDF):", len(filtered), "results")
    for score, idx in filtered[:10]:
        print(
            f"{score:.4f} | {chunks[idx]['source']} | "
            f"page {chunks[idx]['page']} | {chunks[idx]['text'][:100]}"
        )

    print("\nPerformance experiment completed.")

if __name__ == "__main__":
    main()
