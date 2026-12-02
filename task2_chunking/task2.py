import json
from pathlib import Path
from common.loaders import load_documents
from common.chunkers import create_chunks

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "chunks.jsonl"

def main():
    documents = load_documents()
    chunks = create_chunks(documents)

    with OUTPUT.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print("TASK 2: CHUNKING AND METADATA")
    print("Documents:", len(documents))
    print("Total chunks:", len(chunks))
    print("Unique IDs:", len(set(c["id"] for c in chunks)))
    print("All IDs unique:", len(set(c["id"] for c in chunks)) == len(chunks))
    print("Saved:", OUTPUT)
    print("Task 2 completed successfully.")

if __name__ == "__main__":
    main()
