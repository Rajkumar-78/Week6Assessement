# Task 3 - Vector Storage and ANN

```bash
docker compose up -d                                   # pgvector + qdrant
python -m task3_vector_storage.faiss_experiment        # exact vs HNSW (50k vectors)
python -m task3_vector_storage.run_pgvector            # pgvector path
python -m task3_vector_storage.run_qdrant              # qdrant path (alternative)
```
Only one of pgvector/Qdrant is required; both are provided. Written parts: `ann_hnsw_explained.md`,
`comparison.md`.

Note: with only ~20 chunks Postgres prefers a sequential scan even when an HNSW index exists, so the
script turns `enable_seqscan` off to show the index scan in `EXPLAIN ANALYZE`.

## My results
(paste output here)
