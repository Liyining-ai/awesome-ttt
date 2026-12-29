# Running Awesome TTT

## Publish the site

1. In [Settings → Pages](https://github.com/Liyining-ai/awesome-ttt/settings/pages), set **Source** to **GitHub Actions**. The deployment publishes only `site/`.
2. Merge the changes into `main`. Check [Daily research and Pages](https://github.com/Liyining-ai/awesome-ttt/actions/workflows/discover.yml) and open the URL from the deployment job. The expected address is `https://liyining-ai.github.io/awesome-ttt/`.
3. To refresh immediately, select **Run workflow** on `main`. A normal push deploys the verified files without fetching external sources.

The scheduled run starts at **04:18 UTC (12:18 in Beijing)**. GitHub can queue scheduled runs, so actual publication may be later. The schedule runs only from the default branch. The workflow requests repository write access for the snapshot job and Pages and OIDC permissions for the deployment job. No personal token or pull request approval permission is needed. If branch rules disallow the bot's normal fast-forward pushes, its save step will fail. Check the job log before rerunning.

## Discovery

- `python scripts/discover.py --dry-run` queries arXiv and the RSS/Atom sources in [sources.json](data/sources.json). The standard run requests the newest 200 matches and considers dates within the last 60 days. This is a topic filter with limited source coverage.
- `python scripts/discover.py` updates [candidate papers](data/candidates.json), [candidate posts](data/blog_candidates.json) and the successful check dates in `data/last_scan.json`. It retains up to 300 recent paper candidates and 150 blog candidates across runs. Matches can include false positives.
- Successful snapshots keep previous records from unreachable sources. Exit code 2 signals a partial scan. The workflow publishes the working sources, then flags the run so the failed sources can be retried. If all sources fail, the workflow stops before writing or deploying.
- The daily commit includes only the queues, dates and derived site files. The same workflow performs deployment because pushes with the built-in GitHub token do not automatically run another push workflow.
- Automatic and curated results appear together in `site/latest.xml`. `site/feed.xml`, `LATEST.md`, the README paper tables and `site/assets/stats.json` cover curated papers only.

## Review

Check each title, publication date, author or publisher, mechanism and canonical link. Confirm implementation links separately. Add reviewed items to [papers.json](data/papers.json) or [blogs.json](data/blogs.json) using the [schema](data/schema.md). The build gives reviewed records priority. The next scan removes matching candidates.

Run the following commands with Python 3.10 or newer from the repository root.

```sh
python scripts/build.py
python -m unittest discover -s tests -v
python scripts/build.py --check
```

Open `site/index.html` locally to review the page. Commit modified data and generated files together. CI on contributions uses fixtures and requires no network access to research sources.
