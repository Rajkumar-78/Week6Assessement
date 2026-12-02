import json
from pathlib import Path

from common.chunkers import fixed_token_chunks, recursive_chunks
from common.ids import stable_chunk_id, content_hash

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "task2_chunking" / "upsert_results.jsonl"

def make_dataset():
    topics = [
        "Leave policy and annual holidays",
        "Remote work and attendance",
        "Information security and passwords",
        "Business travel and reimbursements",
        "Employee conduct and working hours",
        "Expense reporting and approvals"
    ]

    records = []

    for i in range(120):
        topic = topics[i % len(topics)]
        text = (
            f"Company policy record {i}. {topic}. "
            "Employees must follow company procedures and obtain "
            "manager approval where required. All records must be "
            "maintained accurately and reviewed according to policy. "
        ) * 3

        records.append({
            "source": f"policy_{i:03}.txt",
            "page": 1,
            "chunk_index": 0,
            "text": text
        })

    return records

def build_points(records):
    points = []

    for record in records:
        chunks = recursive_chunks(record["text"])

        for index, chunk in enumerate(chunks):
            points.append({
                "id": stable_chunk_id(
                    record["source"], record["page"], index
                ),
                "source": record["source"],
                "chunk_index": index,
                "content_hash": content_hash(chunk),
                "text": chunk
            })

    return points

def main():
    sample_text = " ".join(
        f"Company policy sentence number {i} explains employee procedures. "
        for i in range(2500)
    )

    print(
        "Fixed 512/50:",
        len(fixed_token_chunks(sample_text)),
        "chunks"
    )
    print(
        "Recursive 512/50:",
        len(recursive_chunks(sample_text)),
        "chunks"
    )

    records = make_dataset()

    run1 = build_points(records)
    run2 = build_points(records)

    edited_records = [dict(record) for record in records]
    edited_records[0]["text"] += (
        " Updated policy: employees must follow the revised procedure."
    )

    run3 = build_points(edited_records)

    ids1 = {point["id"] for point in run1}
    ids2 = {point["id"] for point in run2}
    ids3 = {point["id"] for point in run3}

    replaced = sum(
        1 for point in run3
        if point["id"] in ids1
        and next(p for p in run1 if p["id"] == point["id"])["content_hash"]
        != point["content_hash"]
    )

    with OUTPUT.open("w", encoding="utf-8") as file:
        for point in run3:
            file.write(json.dumps(point) + "\n")

    print("\nStable ID upsert experiment")
    print("Run 1:", len(run1), "points")
    print("Run 2:", len(run2), "points")
    print("Run 1 and Run 2 IDs stable:", ids1 == ids2)
    print("Run 3:", len(run3), "points")
    print("Changed content with same ID:", replaced)
    print("New IDs:", len(ids3 - ids1))
    print("Removed IDs:", len(ids1 - ids3))
    print("Saved:", OUTPUT)

if __name__ == "__main__":
    main()
