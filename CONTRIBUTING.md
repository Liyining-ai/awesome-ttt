# Contributing to Awesome TTT

We welcome research papers, technical posts, verified implementations and corrections.

## Suggest or add an entry

1. Check the [scope](TAXONOMY.md) and existing titles, URLs and arXiv IDs. For a suggestion, open an issue with the canonical URL and describe the test-time update.
2. For a reviewed entry, edit [papers.json](data/papers.json) or [blogs.json](data/blogs.json). Follow the [schema](data/schema.md). Use the earliest verifiable public date and a brief original description. Only add code links you have checked.
3. Run `python scripts/build.py` and `python -m unittest discover -s tests -v`. Include the regenerated outputs in your pull request.

Automated matches in the candidate files appear with an **Auto-discovered** label. A maintainer checks the mechanism, metadata and links before adding any of these items to the curated files. Classify neighboring neural memory research as `related`.

To suggest a blog feed, include its stable HTTPS RSS or Atom URL and an example of a post on test-time training. When adding a source, update `data/sources.json` and run a dry scan with `python scripts/discover.py --dry-run`.

For corrections, link to an author or publisher page and identify which field needs to change. Label community implementations clearly in the pull request.

## Licensing

Original catalog contributions use CC BY 4.0. Source code contributions use MIT, as declared in the root license files.
