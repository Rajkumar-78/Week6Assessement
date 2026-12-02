# ANN and HNSW in 5 lines

1. Exact (brute-force) search compares the query with every vector: perfect results, but time grows linearly with the data.
2. ANN (Approximate Nearest Neighbour) search trades a little accuracy (recall, e.g. 96%) for a huge speed-up by not visiting every vector.
3. HNSW (Hierarchical Navigable Small World) builds a multi-layer graph: sparse top layers give long "jumps", dense bottom layers give fine neighbours.
4. A query enters at the top layer, greedily moves to closer neighbours, drops a layer, and repeats until the bottom layer - roughly O(log N).
5. Key knobs: `m` (links per node), `ef_construction` (build quality), `ef_search` (query quality vs speed). Costs: more RAM and slower inserts.
