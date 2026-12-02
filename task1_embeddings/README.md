# Task 1 - Embeddings and Cosine Similarity

Run (from project root): `python -m task1_embeddings.task1`

| Requirement | Where |
|---|---|
| 10 sentences, local vs API, dims + time | `embed_local`, `embed_api` (API part needs `OPENAI_API_KEY`) |
| own `cosine_similarity` + sklearn check | `cosine_similarity`, `test_cosine` |
| matrix, top-3 pairs, pair with no common words | `similarity_matrix`, `top_pairs`, `pair_without_common_words` |
| semantic search / duplicates / clusters | `semantic_search`, `find_duplicates`, `cluster` |
| local vs API (4 lines) | `CHOICE_NOTES` |

Decisions: vectors are compared with cosine because direction (meaning) matters, not length.
Clusters are named after the sentence closest to the cluster centre. Duplicate threshold 0.75 is a starting
point - tune it on your own data.
