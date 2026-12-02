# Task 2 - Chunking, Metadata, Stable IDs

Run (from project root): `python -m task2_chunking.task2`

Code lives mostly in `common/` because Tasks 3 and 4 reuse it:
`common/sample_docs.py` (6 docs: 3 PDF, 2 DOCX, 1 TXT), `common/loaders.py`, `common/chunkers.py`,
`common/pipeline.py` (`build_chunks`, `stable_id`, `describe_chunk`), `common/eval_data.py`.

Decisions
- Documents are chunked **page by page**, so every chunk has an exact page number and an edit on one page
  never shifts ids on other pages.
- Stable id = `uuid5(source | page | chunk_index)`. A `content_hash` in the metadata tells whether the text
  changed -> unchanged chunks are skipped/rewritten identically, edited chunks are "replaced".
- Fixed chunking uses 64-token windows (tiktoken, or words if tiktoken data is unavailable) so that the demo cuts sentences; sentence and recursive
  chunking use characters. Chunk-size experiment sizes are therefore in characters (overlap = 10%).
- Paste your final numbers (chunk counts, hit-rate table, run1/run2/run3 counts) below after running.

## My results
(paste output here)
