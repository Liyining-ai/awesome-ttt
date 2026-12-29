# Catalog schema

`data/papers.json` holds the reviewed paper catalog.

Required: `id`, `title`, `authors`, `date` (ISO `YYYY-MM` or `YYYY-MM-DD`), `venue`, `category`, `track`, `tags`, `summary`, `featured`, and at least one of `arxiv` or `paper`.

Optional: `code` (verified public source repository), `project`, `paper` (non-arXiv canonical page). Use an empty string when the URL is unknown — **never guess a code URL**.

- `track`: `core` (explicit test-time parameter/fast-weight learning), `foundation` (earlier TTT/TTA foundations), `related` (nearby learnable/long-term memory research, not necessarily identical to TTT).
- `category`: one primary category from `scripts/catalog.py`.
- `tags`: controlled tags from `scripts/catalog.py`. Add new tags only with a schema change.
- `date`: first public preprint date when available, not necessarily conference publication year. Partial month is accepted when the exact day has not been checked.
- `venue`: paper's confirmed venue or `arXiv YYYY`. Do not infer acceptance.
- `summary`: neutral, one-sentence original wording. Avoid unsupported benchmark claims.
- `featured`: editorial must-read flag (not a performance ranking).
- `model` (optional string) adds a visible name such as T⁵ when absent from the official title. `aliases` (optional list of strings) adds other searchable names. Keep the canonical title for cross-source matching. The search index treats numeric superscripts, caret notation and plain digits alike.

The repository intentionally excludes pure chain-of-thought/test-time compute scaling unless parameter learning occurs; see `TAXONOMY.md`.

## Blogs and automatic matches

- `data/blogs.json` lists reviewed posts. Each entry has a unique `url` (HTTPS), `title`, `date` (YYYY-MM-DD), `source` and an original one-sentence `summary`. An optional `paper_id` connects the post to a catalog paper.
- `data/sources.json` maps source names to HTTPS RSS or Atom feed URLs. Automatic posts must link to the source host.
- `data/candidates.json`, `data/doi_candidates.json` and `data/blog_candidates.json` hold unreviewed matches. A paper is identified by arXiv ID, DOI URL or normalized title. Curated records take precedence, followed by arXiv and then OpenAlex. A blog post is identified by URL or normalized title. `data/last_scan.json` records the last successful calendar date in UTC+8 for each source.
- The `arXiv history` date tracks the monthly title check separately from the daily arXiv date. Historical candidates retain their original `published` date. Their `first_seen` date records the import.
