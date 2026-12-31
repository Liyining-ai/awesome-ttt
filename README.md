[![Awesome Test-Time Training](assets/ttt.svg)](https://liyining-ai.github.io/awesome-ttt/)

<p align="center">
  <strong><a href="https://liyining-ai.github.io/awesome-ttt/">Explore the index ↗</a></strong>　·　<a href="PAPERS.md">Curated papers</a>　·　<a href="https://liyining-ai.github.io/awesome-ttt/latest.xml">RSS</a>　·　<a href="README_zh.md">中文</a>　·　<a href="CONTRIBUTING.md">Contribute</a>
</p>

**Test-time training (TTT)** lets a model update its weights as it processes a new input. A video model might adapt to the scene in front of it. A language model might write a long passage into a small network’s weights.

<!-- CATALOG:START -->
## Recent papers and posts

**252 papers** (24 curated) · **6 blog posts** · Daily search at 04:18 UTC. Automatic matches await review.

| Published | Type | Title |
| :--- | :--- | :--- |
| 2026-12-30 | Paper · Auto | [AdaWrite: Adaptive Write Depth Routing for Test-Time Training](https://arxiv.org/abs/2612.48634) |
| 2026-12-30 | Paper · Auto | [Breaking Silent Collapse in Deep Test-Time-Training Memories: SVD-Free Spectral Isotropy and Direction Repulsion](https://doi.org/10.5281/zenodo.25799426) |
| 2026-12-30 | Paper · Auto | [HybridBrain: Linear-Time Language Modeling via Hebbian Fast-Weight Memory, Sliding-Window Attention, and SwiGLU](https://doi.org/10.5281/zenodo.25792138) |
| 2026-12-16 | Blog · Auto | [Test-Time Generation](https://zefancai.com/en/blog/ttg/) |
| 2026-12-02 | Blog · Curated | [Universal Test-Time Training](https://zefancai.com/en/blog/uttt/) |
<!-- CATALOG:END -->

## A short reading path

| Research question | Paper | Key idea |
| :--- | :--- | :--- |
| Can a model adapt without labels? | [Sun et al. · 2019](https://arxiv.org/abs/1909.13231) | Train on a self-supervised task before predicting. |
| Can a network be the hidden state? | [TTT layers · 2024](https://arxiv.org/abs/2407.04620) | Store context in the weights of a small recurrent learner. |
| How can updates run efficiently? | [LaCT · 2025](https://arxiv.org/abs/2505.23884) | Update fast weights over large chunks of tokens. |
| Can the whole model learn from context? | [TTT-E2E · 2025](https://arxiv.org/abs/2512.23675) | Meta-learn an initialization for next-token updates. |
| How does TTT work in vision? | [ViT³ · CVPR 2026](https://arxiv.org/abs/2512.01643) · [T⁵ · ICML 2026](https://arxiv.org/abs/2605.02772) | Build a visual backbone with TTT or convert a pretrained Transformer. |

[Scope](TAXONOMY.md) covers adaptation, fast weights and related neural memory. Search, sampling and retrieval alone fall outside the index.

[Scan history](DISCOVERY.md) · [Sources and method](MAINTAINERS.md) · [Curated RSS](https://liyining-ai.github.io/awesome-ttt/feed.xml) · [CC BY 4.0](LICENSE) / [MIT](LICENSE-CODE)
