# Maintainer playbook: publish and keep the tracker alive

## 1 · Create repository

Create a **public** GitHub repo named `awesome-ttt` (or any name) and push **the contents of this directory**, preserving `.github/`.

```bash
git init -b main
git add .
git commit -m "feat: launch Awesome Test-Time Training tracker"
git remote add origin https://github.com/YOUR_USER/awesome-ttt.git
git push -u origin main
```

Replace `YOUR_USER` with your own account. Don't commit GitHub tokens or secret credentials.

## 2 · Enable Pages

Under **Settings → Pages**, choose **Source: GitHub Actions**. The `pages.yml` workflow builds and deploys the `site/` folder on pushes to `main`; its deploy URL appears in the job output. Add that URL in the repository **About → Website** field. Also update the README's **Interactive Explorer** link from `./site/index.html` to your deployed Pages URL, since GitHub's repository browser displays HTML source instead of running it. No custom domain required.

## 3 · Enable daily paper discovery

Under **Settings → Actions → General → Workflow permissions**, use **Read and write permissions** and enable **Allow GitHub Actions to create and approve pull requests** (if your repo/org permits it). The `discover.yml` workflow runs every day at 04:18 UTC and can be run manually from Actions. It reads public arXiv metadata, writes candidates to `data/candidates.json`, and opens a **candidate-review PR** via `peter-evans/create-pull-request`.

This bot cannot add papers to the public catalog. After verification, manually add selected candidates to `data/papers.json` on a normal PR. The discovery workflow retains pending items, so it doesn't lose old candidates.

## 4 · Manage the update signal

- **GitHub Watch** for PR alerts (near-daily candidates when new papers appear)
- **GitHub Pages** for searchable curated entries
- **`site/feed.xml`** for the newest curated items, updated on merges
- **`LATEST.md`** for a simple Markdown listing of recent papers

If arXiv rate-limits or fails, discovery raises an error; revisit the Actions log and use **Run workflow** to retry. It does not claim a successful scan on network failure. CI never depends on the external API.

## 5 · Checklist for review

Confirm canonical paper link, initial submission/public date, author names/venue, TTT update rule and category, summary fidelity, code release URL, duplicates, and license assumptions. Prefer explicit `related` classification over stretching the scope.
