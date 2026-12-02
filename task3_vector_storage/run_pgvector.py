
import os

import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

from common.config import DIM, docs_dir
from common.embedder import get_embedder
from common.pipeline import build_all_chunks
from common.sample_docs import create_sample_docs

load_dotenv()
DB = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/vectordb")

UPSERT = """
INSERT INTO chunks (id, source, page, section, doc_type, chunk_index, created,
                    content, content_hash, embedding)
VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
ON CONFLICT (id) DO UPDATE SET
  content = EXCLUDED.content, content_hash = EXCLUDED.content_hash,
  section = EXCLUDED.section, embedding = EXCLUDED.embedding
"""


def count(conn):
    return conn.execute("SELECT count(*) FROM chunks").fetchone()[0]


def explain(conn, qvec, title):
    print(f"\n--- EXPLAIN ANALYZE ({title}) ---")
    rows = conn.execute("EXPLAIN ANALYZE SELECT id FROM chunks "
                        "ORDER BY embedding <=> %s LIMIT 5", (qvec,)).fetchall()
    print("\n".join(r[0] for r in rows))


def search(conn, qvec, k=5, doc_type=None, min_page=None):
    sql, params = ["SELECT source, page, section, 1 - (embedding <=> %s) AS score FROM chunks"], [qvec]
    where = []
    if doc_type:
        where.append("doc_type = %s"); params.append(doc_type)
    if min_page is not None:
        where.append("page >= %s"); params.append(min_page)
    if where:
        sql.append("WHERE " + " AND ".join(where))
    sql.append("ORDER BY embedding <=> %s LIMIT %s")
    params += [qvec, k]
    return conn.execute(" ".join(sql), params).fetchall()


def main():
    create_sample_docs()
    chunks = build_all_chunks(docs_dir(), "recursive", 512, 50)
    emb = get_embedder()
    vecs = emb.encode([c["text"] for c in chunks])
    qvec = emb.encode(["How many days of annual leave do I get?"])[0]

    with psycopg.connect(DB, autocommit=True) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(conn)
        conn.execute("DROP TABLE IF EXISTS chunks")
        conn.execute(f"""CREATE TABLE chunks (
            id uuid PRIMARY KEY, source text, page int, section text, doc_type text,
            chunk_index int, created date, content text, content_hash text,
            embedding vector({DIM}))""")

        def upsert_all():
            with conn.cursor() as cur:
                cur.executemany(UPSERT, [
                    (c["id"], m["source"], m["page"], m["section"], m["doc_type"], m["chunk_index"],
                     m["created"], c["text"], m["content_hash"], v)
                    for c, v in zip(chunks, vecs) for m in [c["metadata"]]])

        upsert_all()
        print(f"Stored {count(conn)} chunks")

        explain(conn, qvec, "BEFORE index -> sequential scan")
        conn.execute("CREATE INDEX chunks_hnsw ON chunks USING hnsw "
                     "(embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64)")
        conn.execute("ANALYZE chunks")
        # with only a few dozen rows the planner prefers a seq scan, so force the index to show it works
        conn.execute("SET enable_seqscan = off")
        explain(conn, qvec, "AFTER index -> Index Scan using chunks_hnsw")
        conn.execute("SET enable_seqscan = on")

        print("\n--- Filtered searches ---")
        r = search(conn, qvec, 5, doc_type="PDF")
        print(f"doc_type=PDF: {len(r)} results"); [print("  ", x) for x in r]
        r = search(conn, qvec, 5, min_page=3)
        print(f"page >= 3: {len(r)} results"); [print("  ", x) for x in r]

        before = count(conn)
        upsert_all()
        print(f"\nRe-upsert: {before} -> {count(conn)} rows (no growth)")

        conn.execute("DELETE FROM chunks WHERE source = %s", ("expense_policy.txt",))
        print(f"After deleting source 'expense_policy.txt': {count(conn)} rows")


if __name__ == "__main__":
    main()
