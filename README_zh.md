# Awesome Test-Time Training (TTT) · 中文介绍

[English](./README.md) · [论文与博客](https://liyining-ai.github.io/awesome-ttt/) · [精选论文](./LATEST.md) · [每日订阅](https://liyining-ai.github.io/awesome-ttt/latest.xml) · [贡献指南](./CONTRIBUTING.md)

这是一个**持续维护的 Test-Time Training（测试时训练）研究追踪项目**，特别关注大模型的长上下文建模、fast weights、非线性记忆、在线更新机制、并行化与工程实现。

## 我们收录哪些工作？

- **TTT as memory**：把小模型或线性映射的参数作为循环状态，在处理上下文时通过内层优化持续写入信息。代表性方向包括 TTT-Linear/MLP、LaCT、DeltaTTT、uTTT、ParaTTT。
- **TTT as adaptation**：在推理时，针对输入序列、提示词或数据流更新部分模型权重，例如 TTT-E2E、In-Place TTT、TTT-NTP。
- **理论与系统**：TTT 与线性注意力的关系、近似与精确更新、内层训练优化及 GPU 并行化。
- **应用**：语言模型、视频、世界模型、个性化与智能体。
- **相关但非同一概念**：Titans 和 ATLAS 等长时记忆工作单独标注为 Related，不与核心 TTT 混淆。

**不纳入**只增加思考 token、只做采样搜索、普通 RAG、没有测试时参数更新的项目。具体边界见 [TAXONOMY.md](./TAXONOMY.md)。

## 每日更新

工作流合入主分支并启用 GitHub Pages 后，计划在北京时间每天 **12:18** 检查 arXiv 和[研究博客订阅源](./data/sources.json)。GitHub 排队可能造成延迟。点击网页上的检查日期可以查看每个来源最近一次成功获取的日期。

自动发现的论文和博客会标记为「自动发现」，供读者及时浏览。选择「筛选 → 收录状态 → 精选」可只看人工审核的内容。网页支持中英文界面、按作者或关键词搜索、研究方向和年份筛选，以及仅保存在当前浏览器的收藏。论文和博客保留原文标题。

## 本地使用

下载仓库后打开 `site/index.html` 即可离线浏览。使用 Python 3.10 或更高版本运行下列命令。

```sh
# 可选，联网试跑，不写入文件
python scripts/discover.py --dry-run

# 修改 data/papers.json 或 data/blogs.json 后重新构建
python scripts/build.py
python -m unittest discover -s tests -v
python scripts/build.py --check
```

[发布与自动更新指南](./MAINTAINERS.md) · [推荐论文与博客](./CONTRIBUTING.md) · [仅订阅精选论文](https://liyining-ai.github.io/awesome-ttt/feed.xml)
