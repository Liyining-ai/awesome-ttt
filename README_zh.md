[![Awesome Test-Time Training](assets/ttt.svg)](https://liyining-ai.github.io/awesome-ttt/)

<p align="center">
  <strong><a href="https://liyining-ai.github.io/awesome-ttt/">浏览论文和博客 ↗</a></strong>　·　<a href="PAPERS.md">精选论文</a>　·　<a href="https://liyining-ai.github.io/awesome-ttt/latest.xml">订阅 RSS</a>　·　<a href="README.md">English</a>　·　<a href="CONTRIBUTING.md">参与贡献</a>
</p>

**测试时训练（TTT）**让模型在处理新输入时更新权重。例如，视频模型可以根据当前场景调整参数，语言模型可以把长文本中的信息写入一个小网络的权重。

<!-- CATALOG:START -->
## 近期论文与博客

**245 篇论文**（含 24 篇精选） · **6 篇博客** · 每天北京时间 12:18 检索。自动发现的条目待审核。

| 发布日期 | 类型 | 标题 |
| :--- | :--- | :--- |
| 2026-12-22 | 论文 · 自动 | [PlayForge: Test-Time Training of Multimodal Agents for End-to-End Game Creation](https://arxiv.org/abs/2612.40781) |
| 2026-12-22 | 论文 · 自动 | [Position as Structure: Scaling Attention-Free, Position-Encoding-Free Language Models via Dyadic Fenwick Trees and Associative Fast-Weight Memory](https://doi.org/10.5281/zenodo.25514621) |
| 2026-12-21 | 论文 · 自动 | [Spectral Cone Geometry for Local Intelligence: Zero-Optimizer-State Geometric Test-Time Training and Bit-Packed Cone-Debiased KV Compression from 4B Dense Models to 35B Hybrid Sparse MoEs](https://doi.org/10.5281/zenodo.25502869) |
| 2026-12-16 | 博客 · 自动 | [Test-Time Generation](https://zefancai.com/en/blog/ttg/) |
| 2026-12-02 | 博客 · 精选 | [Universal Test-Time Training](https://zefancai.com/en/blog/uttt/) |
<!-- CATALOG:END -->

## 入门阅读路线

| 研究问题 | 论文 | 核心思路 |
| :--- | :--- | :--- |
| 没有标签，怎样适应新样本？ | [Sun 等 · 2019](https://arxiv.org/abs/1909.13231) | 先用自监督任务更新模型，再做预测。 |
| 一个网络能充当隐状态吗？ | [TTT layers · 2024](https://arxiv.org/abs/2407.04620) | 用小网络的权重存储上下文。 |
| 怎样提高更新效率？ | [LaCT · 2025](https://arxiv.org/abs/2505.23884) | 用更大的 token 块批量更新快速权重。 |
| 模型怎样从长上下文中学习？ | [TTT-E2E · 2025](https://arxiv.org/abs/2512.23675) | 通过元学习获得适合在测试时预测下一个 token 的初始参数。 |
| 怎样把 TTT 用于视觉？ | [ViT³ · CVPR 2026](https://arxiv.org/abs/2512.01643) · [T⁵ · ICML 2026](https://arxiv.org/abs/2605.02772) | 前者从头训练视觉骨干网络，后者将预训练 Transformer 转为 TTT 模型。 |

[收录范围](TAXONOMY.md)涵盖推理时适应、快速权重及相关神经记忆机制。仅增加采样、搜索或检索的工作不在范围内。

[扫描历史](DISCOVERY.md) · [来源与方法](MAINTAINERS.md) · [仅订阅精选论文](https://liyining-ai.github.io/awesome-ttt/feed.xml) · [CC BY 4.0](LICENSE) / [MIT](LICENSE-CODE)
