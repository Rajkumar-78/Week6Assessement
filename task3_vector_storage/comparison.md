# pgvector vs Qdrant

| | pgvector (PostgreSQL) | Qdrant |
|---|---|---|
| **Setup** | Postgres + `CREATE EXTENSION vector`; fits an existing DB, backups and tooling | Separate service (Docker / cloud); new system to run and monitor |
| **Filtering** | Plain SQL `WHERE` + joins with business tables; filter is applied around the index scan (can lower recall on strict filters) | Payload filters built into HNSW search; payload indexes; very good filtered-search performance |
| **Scale** | Comfortable up to a few million vectors; scaling = scaling Postgres | Built for tens/hundreds of millions: sharding, replication, quantization |
| **Index / ops** | `hnsw` or `ivfflat`, `m`, `ef_construction`, `hnsw.ef_search` | HNSW `m`, `ef_construct`, optimizer thresholds, on-disk vectors |
| **Choose when** | Data already in Postgres, need transactions/joins, moderate size, small team | Large or fast-growing collections, heavy metadata filtering, dedicated vector workload |
