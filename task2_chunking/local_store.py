import numpy as np


class LocalStore:
    def __init__(self):
        self.points = {}   # id -> {"vector", "payload"}

    def __len__(self):
        return len(self.points)

    def sync(self, chunks, vectors) -> dict:
        """Upsert chunks; delete stale ids of the same sources. Returns a report."""
        report = {"added": 0, "replaced": 0, "unchanged": 0, "deleted": 0}
        new_ids = set()
        for c, v in zip(chunks, vectors):
            new_ids.add(c["id"])
            old = self.points.get(c["id"])
            if old is None:
                report["added"] += 1
            elif old["payload"]["content_hash"] != c["metadata"]["content_hash"]:
                report["replaced"] += 1
            else:
                report["unchanged"] += 1
            self.points[c["id"]] = {"vector": v, "payload": {**c["metadata"], "text": c["text"]}}
        sources = {c["metadata"]["source"] for c in chunks}
        for pid in [p for p, d in self.points.items()
                    if d["payload"]["source"] in sources and p not in new_ids]:
            del self.points[pid]
            report["deleted"] += 1
        return report
