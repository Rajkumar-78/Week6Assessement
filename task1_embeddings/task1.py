from pathlib import Path
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from common.loaders import load_documents
from common.embedder import embed_texts

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "embeddings.npz"

def main():
    documents = load_documents()

    if not documents:
        raise SystemExit("No documents found.")

    texts = [doc["text"] for doc in documents]

    print("Loading embedding model...")
    embeddings = embed_texts(texts)

    similarity = cosine_similarity(embeddings)

    print("\nTASK 1: EMBEDDINGS AND COSINE SIMILARITY")
    print("----------------------------------------")
    print("Documents:", len(documents))
    print("Embedding shape:", embeddings.shape)
    print("Similarity matrix shape:", similarity.shape)

    print("\nDocument similarity results:")

    for i, doc in enumerate(documents):
        for j in range(i + 1, len(documents)):
            print(
                doc["source"],
                "<->",
                documents[j]["source"],
                ":",
                round(float(similarity[i][j]), 4)
            )

    np.savez_compressed(
        OUTPUT,
        embeddings=embeddings,
        similarity=similarity,
        sources=np.array([doc["source"] for doc in documents])
    )

    print("\nSaved embeddings:", OUTPUT)
    print("Task 1 completed successfully.")

if __name__ == "__main__":
    main()
