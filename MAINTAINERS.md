# Running Awesome TTT

## Publish the site

1. In [Settings → Pages](https://github.com/Liyining-ai/awesome-ttt/settings/pages), set **Source** to **GitHub Actions**. The deployment publishes only `site/`.
2. Merge the changes into `main`. Check [Daily research and Pages](https://github.com/Liyining-ai/awesome-ttt/actions/workflows/discover.yml) and open the URL from the deployment job. The expected address is `https://liyining-ai.github.io/awesome-ttt/`.
3. To refresh immediately, select **Run workflow** on `main`. A normal push deploys the verified files without fetching external sources.

The scheduled run starts at **04:18 UTC (12:18 in Beijing)**. GitHub can queue scheduled runs, so actual publication may be later. The schedule runs only from the default branch. The workflow requests repository write access for the snapshot job and Pages and OIDC permissions for the deployment job. No personal token or pull request approval permission is needed. If branch rules disallow the bot's normal fast-forward pushes, its save step will fail. Check the job log before rerunning.

## Discovery

Each scheduled or manual scan searches the last **60 calendar dates** ending on the Beijing run date. The window overlaps so delayed listings can still be picked up. [Scan history](DISCOVERY.md) shows the last 30 saved runs. New counts compare against the previous snapshot by title and link. A newly indexed paper may have been published days earlier. Push-only deployments do not count as searches.

| Source | What gets searched | Limits |
| :--- | :--- | :--- |
| [arXiv](https://info.arxiv.org/help/api/user-manual.html) | Title and abstract queries for TTT, fast weights, inference-time learning and related mechanisms. Broad adaptation matches need evidence of a model update. | Submission dates in UTC, up to five pages of 200 by default, with a pause between pages. |
| [OpenAlex](https://help.openalex.org/api/authentication/) | Articles and preprints with a DOI and a title mentioning test-time training or fast-weight memory. | Up to 100 hits. Skip arXiv mirrors, Kaggle records and normalized title duplicates. A shared anonymous quota can limit access. |
| [Blog feeds](data/sources.json) | RSS or Atom titles and the start of the supplied descriptions, with English and Chinese keywords. | Only posts retained in each feed and linked to that publisher's host. |

The first successful history check each Beijing calendar month also covers arXiv from 2019-01-01 through the day before the daily window. It looks specifically for “test-time training” or “TTT layers” in titles. This catches older papers missed when the catalog was first assembled. The job retries on the next run if the check fails. The history check uses the same arXiv source and has its own date in `data/last_scan.json`. Run `python scripts/discover.py --backfill --dry-run` to preview it at any time. Omit `--dry-run` to save the results.

Automatic matches stay unreviewed. The catalog retains explicit TTT titles alongside the newest 300 other arXiv matches, 150 DOI papers and 150 posts. These queries use selected metadata. Papers using other terminology, abstracts without matching titles outside the daily window, and work missing from the indexes can still escape detection.

- Preview the scan with `python scripts/discover.py --dry-run`. Run without `--dry-run` to update local queues and successful source dates.
- The scheduled job uses `--report` to record new matches and source failures in GitHub Actions. If a feed fails or a query exceeds its cap, its prior snapshot stays available. A partial scan publishes the healthy sources before reporting failure. A total outage leaves the published snapshot unchanged.
- The workflow saves candidate data, both README tables, the scan log and derived site files together. The same run deploys Pages. `site/latest.xml` mixes reviewed and automatic items. [PAPERS.md](PAPERS.md), [LATEST.md](LATEST.md), `site/feed.xml` and `site/assets/stats.json` cover reviewed papers only.

## Review

Check each title, publication date, author or publisher, mechanism and canonical link. Confirm implementation links separately. Add reviewed items to [papers.json](data/papers.json) or [blogs.json](data/blogs.json) using the [schema](data/schema.md). Include model names missing from paper titles. Check the site with common spellings such as [ViT^3](https://liyining-ai.github.io/awesome-ttt/?q=ViT%5E3) and [T5](https://liyining-ai.github.io/awesome-ttt/?q=T5). The build gives reviewed records priority. The next scan removes matching candidates.

Run the following commands with Python 3.10+ and Node.js 20+ from the repository root.

```sh
python scripts/build.py
python -m unittest discover -s tests -v
python scripts/build.py --check
node --test tests/search.test.cjs
```

Open `site/index.html` locally to review the page. Commit modified data and generated files together. CI on contributions uses fixtures and requires no network access to research sources.

## Acknowledgements

The original index drew inspiration from [Awesome Loop Models](https://github.com/huskydoge/Awesome-Loop-Models). See also the [TTT research group](https://test-time-training.github.io/) and [Awesome Test-Time Adaptation](https://github.com/Test-Time-Learning/adaptation).
