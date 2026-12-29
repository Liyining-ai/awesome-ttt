# Awesome Test-Time Training

A searchable collection of papers and research blogs about models that learn at inference time.

[Web index](https://liyining-ai.github.io/awesome-ttt/) · [Curated papers](./LATEST.md) · [Blog notes](./data/blogs.json) · [Daily RSS](https://liyining-ai.github.io/awesome-ttt/latest.xml) · [中文介绍](./README_zh.md) · [Contribute](./CONTRIBUTING.md)

Open `site/index.html` directly after downloading the repository. The web index and hosted RSS links require [GitHub Pages setup](./MAINTAINERS.md).

## What is TTT?

**Test-Time Training** refers to models that update some parameters using information available **at inference/test time**. This repository focuses on two closely linked directions:

1. **TTT as recurrent memory:** neural networks or projections act as *fast-weight hidden states*, updated while reading a sequence. This covers TTT-Linear/MLP, LaCT, DeltaTTT, uTTT, ParaTTT, and related analysis.
2. **TTT as model adaptation:** models adapt their weights on a prompt, sample, stream, or retrieved data before a prediction. This covers original TTT/TTA, TTT-E2E, In-Place TTT, and variants.

**Boundary:** We do **not** mix in every paper that says “test-time”. Pure chain-of-thought search, sampling-time compute scaling, ordinary RAG, and models with no test-time weight update are out of scope. Titans and ATLAS appear in an explicitly labeled *related neural memory* track. See [TAXONOMY.md](./TAXONOMY.md).

## Following new work

The [daily workflow](.github/workflows/discover.yml) checks arXiv and [research blog feeds](data/sources.json) at **04:18 UTC (12:18 Beijing time)** once enabled on `main`. Check dates reflect successful scans and may vary by source. Select the date in the web index to see the full list.

Automatic matches appear under **Auto-discovered**. Choose **Filters → Review → Curated** for reviewed entries only. Search titles, authors, arXiv IDs and topics, or use bookmarks to save items in your browser. The web index supports English and Chinese controls.

## Research map

| Direction | Key question |
|:--|:--|
| Architecture & Fast Weights | What is stored, how is memory updated, who owns the fast weights? |
| Efficient & Parallel TTT | How do we retain causality and accelerate inner-loop optimization? |
| End-to-End & In-Place | How do we make TTT work with autoregressive LM objectives and pretrained checkpoints? |
| Theory & Analysis | When is TTT equivalent to linear attention? What are its limits? |
| Applications | Video, world models, agents, personalization and other tasks |
| Foundations & TTA | Historical roots in self-supervised adaptation to distribution shift |
| Related Neural Memory | Closely related ideas, explicitly separated from core TTT |

## Curated papers

Entries are ordered by their earliest known public date. The venue may reflect a later conference year.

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

## Local development

Use Python 3.10 or newer. The site needs no JavaScript dependencies, server or API key.

```sh
# Optional live preview of discovery without writing files
python scripts/discover.py --dry-run

# Rebuild the static data and validate it offline
python scripts/build.py
python -m unittest discover -s tests -v
python scripts/build.py --check
```

[Contribute a paper or post](CONTRIBUTING.md) · [Configure updates and publishing](MAINTAINERS.md) · [Curated paper RSS](https://liyining-ai.github.io/awesome-ttt/feed.xml)

## Acknowledgements

Inspired by the organization and interactive discovery experience of [Awesome Loop Models](https://github.com/huskydoge/Awesome-Loop-Models). For complementary resources, see the [TTT research group](https://test-time-training.github.io/) and [Awesome Test-Time Adaptation](https://github.com/Test-Time-Learning/adaptation). This catalog is independent of the authors and projects it lists. Paper rights remain with their respective copyright holders.

## License

Original catalog annotations, metadata organization and documentation in this repository are shared under [Creative Commons Attribution 4.0](./LICENSE). All source code and assets authored for this repository are available under the [MIT License](./LICENSE-CODE). Linked research has its own licenses.
