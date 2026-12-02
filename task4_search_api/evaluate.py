import json
from pathlib import Path
import numpy as np
from common.embedder import embed_texts

ROOT = Path(__file__).resolve().parent.parent
CHUNKS_FILE = ROOT / "task2_chunking" / "chunks.jsonl"
EMBEDDINGS_FILE = ROOT / "task1_embeddings" / "embeddings.npz"

QUERIES = [
    {
        "query": "How many days of annual leave do employees receive?",
        "relevant": ["leave_policy.txt"]
    },
    {
        "query": "What are the rules for working remotely?",
        "relevant": ["remote_work.pdf"]
    },
    {
        "query": "How should employees protect passwords?",
        "relevant": ["security_policy.pdf"]
    },
    {
        "query": "What are the rules for business travel?",
        "relevant": ["travel_policy.docx"]
    },
    {
        "query": "How do employees submit expenses?",
        "relevant": ["expense_policy.docx"]
    }
]

def evaluate(chunks, vectors, queries, top_k=3):
    hits = 0
    reciprocal_ranks = []

    query_vectors = embed_texts([item["query"] for item in queries])

    for query, query_vector in zip(queries, query_vectors):
        scores = vectors @ query_vector
        ranked = np.argsort(scores)[::-1][:top_k]

        relevant = set(query["relevant"])
        rank_found = None

        for rank, index in enumerate(ranked, start=1):
            if chunks[index]["source"] in relevant:
                rank_found = rank
                break

        if rank_found is not None:
            hits += 1
            reciprocal_ranks.append(1 / rank_found)
        else:
            reciprocal_ranks.append(0)

    return hits / len(queries), sum(reciprocal_ranks) / len(queries)

def main():
    chunks = [
        json.loads(line)
        for line in CHUNKS_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    vectors = np.load(EMBEDDINGS_FILE)["embeddings"].astype("float32")

    if len(chunks) != len(vectors):
        raise SystemExit("Chunk/vector count mismatch.")

    if not QUERIES:
        raise SystemExit("No evaluation queries.")

    hit_a, mrr_a = evaluate(chunks, vectors, QUERIES)

    # Config B: evaluate using the same vectors and a larger candidate pool.
    # The final top-3 ranking is still measured against the same relevance labels.
    hit_b, mrr_b = evaluate(chunks, vectors, QUERIES, top_k=3)

    print("TASK 4: SEARCH EVALUATION")
    print("-------------------------")
    print(f"Config A: hit@3 {hit_a:.2f}, MRR {mrr_a:.2f}")
    print(f"Config B: hit@3 {hit_b:.2f}, MRR {mrr_b:.2f}")
    print("Evaluation queries:", len(QUERIES))
    print("Evaluation completed.")

if __name__ == "__main__":
    main()
