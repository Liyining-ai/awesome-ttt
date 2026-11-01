# Catalog schema

`data/papers.json` is the single source of truth. Every record is manually reviewed.

Required: `id`, `title`, `authors`, `date` (ISO `YYYY-MM` or `YYYY-MM-DD`), `venue`, `category`, `track`, `tags`, `summary`, `featured`, and at least one of `arxiv` or `paper`.

Optional: `code` (verified public source repository), `project`, `paper` (non-arXiv canonical page). Use an empty string when the URL is unknown — **never guess a code URL**.

- `track`: `core` (explicit test-time parameter/fast-weight learning), `foundation` (earlier TTT/TTA foundations), `related` (nearby learnable/long-term memory research, not necessarily identical to TTT).
- `category`: one primary category from `scripts/catalog.py`.
- `tags`: controlled tags from `scripts/catalog.py`. Add new tags only with a schema change.
- `date`: first public preprint date when available, not necessarily conference publication year. Partial month is accepted when the exact day has not been checked.
- `venue`: paper's confirmed venue; otherwise `arXiv YYYY`. Do not infer acceptance.
- `summary`: neutral, one-sentence original wording. Avoid unsupported benchmark claims.
- `featured`: editorial must-read flag (not a performance ranking).

The repository intentionally excludes pure chain-of-thought/test-time compute scaling unless parameter learning occurs; see `TAXONOMY.md`.
