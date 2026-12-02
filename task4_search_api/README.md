# Task 4 - Search API and Evaluation

```bash
cp .env.example .env                                   # set API_KEY
uvicorn task4_search_api.app.main:app --reload         # http://localhost:8000/docs
python -m task4_search_api.evaluate                    # hit@1/3/5 + MRR, writes eval_results.md
python -m task4_search_api.evaluate --bge              # add a 3rd config (other embedding model)
pytest                                                 # 6 tests (offline fake embedder)
```

Example:
```bash
curl -X POST localhost:8000/search -H "X-API-Key: change-me" -H "Content-Type: application/json" \
     -d '{"query":"how many days of annual leave","top_k":3,"doc_type":"PDF","min_score":0.2}'
curl -X POST localhost:8000/documents -H "X-API-Key: change-me" -F "file=@my_policy.pdf"
```

| Requirement | Where |
|---|---|
| `POST /search` {query, top_k 1-20, doc_type, min_score} | `app/schemas.py`, `app/main.py` |
| model loaded once at startup | `lifespan` in `app/main.py` |
| `GET /health`, `POST /documents`, API key | `app/main.py` (`X-API-Key` header) |
| 15 queries, hit@1/3/5, MRR, 2 configs | `evaluate.py`, `common/eval_data.py` |
| 6 pytest tests | `tests/test_api.py` |

Storage: Qdrant. Without `QDRANT_URL` it runs in-memory (no Docker); set `QDRANT_URL` to use the server.

## My evaluation results
(paste the table from `eval_results.md` and write which config you choose and why, with numbers)
