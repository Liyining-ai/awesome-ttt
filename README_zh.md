# 🧠 Awesome Test-Time Training (TTT) · 中文介绍

[English](./README.md) · [交互式论文浏览器](./site/index.html) · [最新论文](./LATEST.md) · [贡献指南](./CONTRIBUTING.md)

这是一个**持续维护的 Test-Time Training（测试时训练）研究追踪项目**，特别关注大模型的长上下文建模、fast weights、非线性记忆、在线更新机制、并行化与工程实现。

## 我们收录哪些工作？

- **TTT as memory**：把小模型或线性映射的参数作为循环状态，在处理上下文时通过内层优化持续写入信息。代表性方向包括 TTT-Linear/MLP、LaCT、DeltaTTT、uTTT、ParaTTT。
- **TTT as adaptation**：在推理时，针对输入序列、提示词或数据流更新部分模型权重，例如 TTT-E2E、In-Place TTT、TTT-NTP。
- **理论与系统**：TTT 与线性注意力的关系、近似与精确更新、内层训练优化及 GPU 并行化。
- **应用**：语言模型、视频、世界模型、个性化与智能体。
- **相关但非同一概念**：Titans 和 ATLAS 等长时记忆工作单独标注为 Related，不与核心 TTT 混淆。

**不纳入**只增加思考 token、只做采样搜索、普通 RAG、没有测试时参数更新的项目。具体边界见 [TAXONOMY.md](./TAXONOMY.md)。

## 核心特性

每日报送机制由 GitHub Actions 在部署后触发：自动扫描 arXiv，筛选候选论文并提交审核 PR。**自动发现不等于自动收录**，正式目录经维护者核验后更新。交互式网页支持关键词搜索、年份与类别筛选、代码可用性筛选、研究时间线；无需安装前端框架。

## 如何使用

下载仓库后直接打开 `site/index.html`。修改 `data/papers.json` 后，执行：

```bash
python3 scripts/build.py
python3 -m unittest discover -s tests -v
```

生成的 `README.md`、站点索引、`LATEST.md` 和 RSS 会自动保持一致。发布与自动更新部署步骤见 [MAINTAINERS.md](./MAINTAINERS.md)。

欢迎通过 Issue / Pull Request 推荐论文、补充官方代码或纠正元信息。我们更重视**论文来源可靠、分类准确、系统性和可长期维护**，而不单纯追求条目数量。
