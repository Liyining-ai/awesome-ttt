<div align="center">

# 🧠 Awesome Test-Time Training (TTT)

**A living map of models that learn at inference time.**

[![Awesome](https://awesome.re/badge.svg)](https://awesome.re) [![CI](https://img.shields.io/badge/CI-validated-14b8a6?style=flat-square)](./.github/workflows/ci.yml) [![Update](https://img.shields.io/badge/discovery-daily-8b5cf6?style=flat-square)](./.github/workflows/discover.yml) [![License: CC BY 4.0](https://img.shields.io/badge/curation-CC%20BY%204.0-0ea5e9?style=flat-square)](./LICENSE)

**[🔎 Interactive Explorer](./site/index.html) · [🗞️ Latest Papers](./LATEST.md) · [📡 RSS](./site/feed.xml) · [📘 中文介绍](./README_zh.md) · [🤝 Contribute](./CONTRIBUTING.md)**

*TTT layers · nonlinear memory · fast weights · long-context LMs · efficient kernels · meta-learning · applications*

</div>

---

## What is TTT?

**Test-Time Training** refers to models that update some parameters using information available **at inference/test time**. This repository focuses on two closely linked directions:

1. **TTT as recurrent memory:** neural networks or projections act as *fast-weight hidden states*, updated while reading a sequence. This covers TTT-Linear/MLP, LaCT, DeltaTTT, uTTT, ParaTTT, and related analysis.
2. **TTT as model adaptation:** models adapt their weights on a prompt, sample, stream, or retrieved data before a prediction. This covers original TTT/TTA, TTT-E2E, In-Place TTT, and variants.

**Boundary:** We do **not** mix in every paper that says “test-time”. Pure chain-of-thought search, sampling-time compute scaling, ordinary RAG, and models with no test-time weight update are out of scope. Titans and ATLAS appear in an explicitly labeled *related neural memory* track. See [TAXONOMY.md](./TAXONOMY.md).

## Why this repository?

- **Live research discovery:** a scheduled GitHub Action queries arXiv daily and opens **reviewable candidate PRs**; candidate papers are *never* silently labeled as curated.
- **Research-first organization:** one canonical JSON catalog, multiple research directions and tags; distinguish core / foundational / related work.
- **Readable from day one:** a clean Markdown paper index plus a fast, searchable, filterable, **offline-capable static site**.
- **Evidence over hype:** verified paper/code links, honest missing-code markers, no invented benchmarks, editorial must-read tags are not rankings.
- **Easy community maintenance:** lightweight issue forms, JSON schema validation, deterministic builds, and GitHub Pages publishing.

> **Freshness note:** automated discovery runs daily *after deployment and enabling GitHub Actions*. Newly discovered papers are only **candidates** until a human merges a review PR. This is a near-daily tracking workflow, not a claim of second-by-second indexing.

## 🗺️ Research map

| Direction | Key question |
|:--|:--|
| Architecture & Fast Weights | What is stored, how is memory updated, who owns the fast weights? |
| Efficient & Parallel TTT | How do we retain causality and accelerate inner-loop optimization? |
| End-to-End & In-Place | How do we make TTT work with autoregressive LM objectives and pretrained checkpoints? |
| Theory & Analysis | When is TTT equivalent to linear attention? What are its limits? |
| Applications | Video, world models, agents, personalization and other tasks |
| Foundations & TTA | Historical roots in self-supervised adaptation to distribution shift |
| Related Neural Memory | Closely related ideas, explicitly separated from core TTT |

## 📚 Paper catalog

*Papers are sorted by first public preprint date (where verified), not conference year. Visit the [interactive explorer](./site/index.html) for filters, tags, and a timeline.*

<!-- CATALOG:START -->
**22 curated papers** · 18 core works · 10 code repositories linked.

### Latest research

| First online | Paper | Area | Code |
|:--|:--|:--|:--:|
| 2026-10-28 | [ParaTTT: Parallelizing Test-Time Training Layers with Deep Memories](https://arxiv.org/abs/2610.38255) | Efficient & Parallel TTT | — |
| 2026-10-27 | [Select-TTT: Query-Conditioned Selective Fast Weight Updates for In-Place Test-Time Training](https://arxiv.org/abs/2610.36794) | End-to-End & In-Place | — |
| 2026-10-12 | [World-T3: Test-Time Training as Persistent Memory for Real-Time Video World Models](https://arxiv.org/abs/2610.17434) | Applications | — |
| 2026-10-08 | [Agentic-TTT: Training Test-Time Policy for Test-Time Training](https://arxiv.org/abs/2610.12002) | Applications | — |
| 2026-10-06 | [DeltaTTT: Layerwise Optimization for Nonlinear Recurrent Memory](https://arxiv.org/abs/2610.08553) | Architecture & Fast Weights | — |
| 2026-10-04 | [Universal Test-Time Training](https://arxiv.org/abs/2610.05484) | Architecture & Fast Weights | [Code](https://github.com/Zefan-Cai/uTTT) |
| 2026-10 | [PrimeTTT: Priming Test-Time Training for LLMs via Meta-Learned Initialization](https://aclanthology.org/2026.emnlp-main.271/) | End-to-End & In-Place | — |
| 2026-09-26 | [ProTTT: Learning to Learn Semantic User Memory with Test-Time Training](https://arxiv.org/abs/2609.32564) | Applications | — |
| 2026-08-07 | [Modular TTT: Rethinking Test-Time Training as Composable Modules](https://arxiv.org/abs/2608.07110) | Architecture & Fast Weights | [Code](https://github.com/ByteDance-Seed/Modular-TTT) |
| 2026-06-19 | [Test-Time Training with Next-Token Prediction](https://arxiv.org/abs/2606.21803) | End-to-End & In-Place | [Code](https://github.com/yancyou/TTT-NTP) |
| 2026-04-07 | [In-Place Test-Time Training](https://arxiv.org/abs/2604.06169) | End-to-End & In-Place | [Code](https://github.com/ByteDance-Seed/In-Place-TTT) |
| 2026-02 | [Test-Time Training with KV Binding Is Secretly Linear Attention](https://arxiv.org/abs/2602.21204) | Theory & Analysis | [Code](https://github.com/nv-tlabs/tttla) |

### Browse by research direction

<details>
<summary><b>Architecture &amp; Fast Weights</b> (4 papers)</summary>


- **2026** — [DeltaTTT: Layerwise Optimization for Nonlinear Recurrent Memory](https://arxiv.org/abs/2610.08553) · arXiv 2026
- **2026** — [Universal Test-Time Training](https://arxiv.org/abs/2610.05484) · arXiv 2026 · [Code](https://github.com/Zefan-Cai/uTTT)
- **2026** — [Modular TTT: Rethinking Test-Time Training as Composable Modules](https://arxiv.org/abs/2608.07110) · arXiv 2026 · [Code](https://github.com/ByteDance-Seed/Modular-TTT)
- **2024** — [Learning to (Learn at Test Time): RNNs with Expressive Hidden States](https://arxiv.org/abs/2407.04620) · ICML 2025 · [Code](https://github.com/test-time-training/ttt-lm-jax)

</details>

<details>
<summary><b>Efficient &amp; Parallel TTT</b> (2 papers)</summary>


- **2026** — [ParaTTT: Parallelizing Test-Time Training Layers with Deep Memories](https://arxiv.org/abs/2610.38255) · arXiv 2026
- **2025** — [Test-Time Training Done Right (LaCT)](https://arxiv.org/abs/2505.23884) · ICLR 2026 · [Code](https://github.com/a1600012888/LaCT)

</details>

<details>
<summary><b>End-to-End &amp; In-Place</b> (6 papers)</summary>


- **2026** — [Select-TTT: Query-Conditioned Selective Fast Weight Updates for In-Place Test-Time Training](https://arxiv.org/abs/2610.36794) · arXiv 2026
- **2026** — [PrimeTTT: Priming Test-Time Training for LLMs via Meta-Learned Initialization](https://aclanthology.org/2026.emnlp-main.271/) · EMNLP 2026
- **2026** — [Test-Time Training with Next-Token Prediction](https://arxiv.org/abs/2606.21803) · EMNLP 2026 Findings · [Code](https://github.com/yancyou/TTT-NTP)
- **2026** — [In-Place Test-Time Training](https://arxiv.org/abs/2604.06169) · ICLR 2026 (Oral) · [Code](https://github.com/ByteDance-Seed/In-Place-TTT)
- **2025** — [End-to-End Test-Time Training for Long Context](https://arxiv.org/abs/2512.23675) · arXiv 2025 · [Code](https://github.com/test-time-training/e2e)
- **2023** — [Test-Time Training on Nearest Neighbors for Large Language Models](https://arxiv.org/abs/2305.18466) · arXiv 2023

</details>

<details>
<summary><b>Theory &amp; Analysis</b> (1 papers)</summary>


- **2026** — [Test-Time Training with KV Binding Is Secretly Linear Attention](https://arxiv.org/abs/2602.21204) · ICML 2026 · [Code](https://github.com/nv-tlabs/tttla)

</details>

<details>
<summary><b>Applications</b> (5 papers)</summary>


- **2026** — [World-T3: Test-Time Training as Persistent Memory for Real-Time Video World Models](https://arxiv.org/abs/2610.17434) · arXiv 2026
- **2026** — [Agentic-TTT: Training Test-Time Policy for Test-Time Training](https://arxiv.org/abs/2610.12002) · arXiv 2026
- **2026** — [ProTTT: Learning to Learn Semantic User Memory with Test-Time Training](https://arxiv.org/abs/2609.32564) · arXiv 2026
- **2025** — [One-Minute Video Generation with Test-Time Training](https://openaccess.thecvf.com/content/CVPR2025/html/Dalal_One-Minute_Video_Generation_with_Test-Time_Training_CVPR_2025_paper.html) · CVPR 2025 · [Code](https://github.com/test-time-training/ttt-video-dit)
- **2023** — [Test-Time Training on Video Streams](https://arxiv.org/abs/2307.05014) · JMLR 2025 · [Code](https://github.com/test-time-training/ttt-video)

</details>

<details>
<summary><b>Foundations &amp; TTA</b> (2 papers)</summary>


- **2022** — [Test-Time Training with Masked Autoencoders](https://arxiv.org/abs/2209.07522) · NeurIPS 2022 · *Foundation*
- **2019** — [Test-Time Training with Self-Supervision for Generalization under Distribution Shifts](https://arxiv.org/abs/1909.13231) · ICML 2020 · *Foundation*

</details>

<details>
<summary><b>Related Neural Memory</b> (2 papers)</summary>


- **2025** — [ATLAS: Learning to Optimally Memorize the Context at Test Time](https://arxiv.org/abs/2505.23735) · ICML 2026 · *Related*
- **2024** — [Titans: Learning to Memorize at Test Time](https://arxiv.org/abs/2501.00663) · arXiv 2025 · *Related*

</details>
<!-- CATALOG:END -->

## 🚀 Getting started

```bash
# 1. Download or clone this repository
python3 scripts/build.py           # regenerate README index, site data, RSS, stats
python3 -m unittest discover -s tests -v

# 2. Open site/index.html in a browser (works without a web server)
# 3. Submit a paper: edit data/papers.json and run the build + tests

# Optional: discover candidate papers (requires internet; does NOT auto-curate)
python3 scripts/discover.py --days 21 --max-results 100
```

No frontend packages, build dependencies, API keys or server required. All scripts use the Python standard library.

## 🔄 How updates work

```text
arXiv metadata (daily) ──> candidate filter ──> GitHub review PR
                                                │
                                         human verification
                                                │
                                         data/papers.json
                                                │
                                   deterministic scripts/build.py
                                                │
                            README + site + RSS + GitHub Pages
```

The discovery job is *suggestion-only* by design. Read [MAINTAINERS.md](./MAINTAINERS.md) to configure automated discovery and Pages after pushing to GitHub. Subscribers can **Watch → Custom → Pull requests** on GitHub and follow the curated [RSS feed](./site/feed.xml).

## 🤝 Add a paper

Please start with [Contributing](./CONTRIBUTING.md). A paper should have a verifiable publication link, correct metadata, a one-sentence neutral summary, and a meaningful connection to TTT. We prioritize reproducibility and well-scoped contributions over raw paper count.

## 🙏 Acknowledgements

Inspired by the organization and interactive discovery experience of [Awesome Loop Models](https://github.com/huskydoge/Awesome-Loop-Models). For complementary resources, see the [TTT research group](https://test-time-training.github.io/) and [Awesome Test-Time Adaptation](https://github.com/Test-Time-Learning/adaptation). This catalog is independent of the authors and projects it lists; paper rights remain with their respective copyright holders.

## 📄 License

Original catalog annotations, metadata organization and documentation in this repository are shared under [Creative Commons Attribution 4.0](./LICENSE). All source code and assets authored for this repository are available under the [MIT License](./LICENSE-CODE). Linked research has its own licenses.
