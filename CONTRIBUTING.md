# Contributing to Awesome TTT

Thank you! We welcome papers, verified implementation links, missing dates and careful taxonomy corrections.

## Submit a paper

1. Check the [scope rules](./TAXONOMY.md) and search `data/papers.json` for title or arXiv ID.
2. Add one record to `data/papers.json`. Use the existing field order and one primary category. Record the **earliest public date**; publication venue is separate.
3. Write a neutral **original** one-sentence description (no copied abstracts). Add a `code` URL **only** if confirmed. Empty is better than guessed.
4. Run `python3 scripts/build.py` and `python3 -m unittest discover -s tests -v`.
5. Include a paper URL and what makes it in scope in your PR. If you're unsure, use the *Suggest a paper* Issue template.

No paper is accepted simply because its title mentions TTT; we verify that inference-time parameter updates actually occur. Add `track: related` for borderline neural-memory work and explain why.

## Reporting errors

For incorrect title/venue/dates, please include a publisher or author link. For code release, link the *official* repository or mark community implementation explicitly in the PR. We do not invent arXiv entries, DOI, benchmarks, star counts, or code availability.

## Reviews and editorial policy

Discovery candidates in `data/candidates.json` are **unverified suggestions**. Curated papers live **only** in `data/papers.json`. Automated scripts never silently promote candidates. The maintainer may revise summaries and tags for consistency before merging. Avoid dumping raw citation lists without curation.

## Licensing

By submitting, you agree that original catalog contributions use CC BY 4.0, and source code contributions use MIT, as declared in the root license files.
