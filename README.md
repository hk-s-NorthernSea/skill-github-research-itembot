# GitHub 开源项目研究 Skill

> 帮助用户从 GitHub 海量开源项目中发现真正有应用价值的项目，判断其是否值得使用、集成、二次开发、借鉴或持续关注。

## 核心特点

- **应用价值导向**：以实际使用价值为核心，而非单纯的代码审计
- **智能发现**：基于自然语言描述需求，自动搜索和筛选候选项目
- **多维评估**：从活跃度、社区、成熟度、集成价值等多个维度评估项目
- **结构化报告**：生成清晰的研究报告，包含推荐结论和行动建议
- **轻量设计**：作为 Skill 被 AI Agent 调用，无需复杂的后台服务

## 使用方式

### 基本用法

```
# 发现特定领域的项目
帮我找 GitHub 上值得使用的 Agent 记忆系统

# 研究指定项目
研究一下这个项目 https://github.com/example/project

# 比较多个项目
比较 A、B、C 三个项目，哪个适合接入我的 Java 系统？

# 技术借鉴
我想学习这个项目的设计思路
```

### 研究流程

1. **理解需求** - 从自然语言中提取研究主题、使用场景、技术要求
2. **发现候选** - 调用 Repo Radar MCP 搜索相关项目
3. **初步筛选** - 根据元数据进行快速筛选
4. **深入分析** - 评估应用价值、技术成熟度、集成成本
5. **横向比较** - 多维度对比，确定推荐顺序
6. **生成报告** - 输出结构化的研究报告

## 评估维度

| 维度 | 权重 | 说明 |
|------|------|------|
| 实际应用价值 | 25% | 是否解决真实问题，能否带来明确收益 |
| 需求匹配度 | 20% | 是否符合用户当前需求和使用场景 |
| 可用性 | 20% | 功能是否完整，部署使用是否方便 |
| 集成价值 | 15% | 是否容易接入，接口是否清晰 |
| 工程成熟度 | 10% | 代码质量、测试、维护情况 |
| 社区活跃度 | 10% | 维护状态、发展前景 |

## 推荐分类

- ✅ **直接采用** - 项目成熟，功能满足需求，使用成本低
- 🔗 **集成使用** - 核心价值明确，需要通过接口或适配层接入
- 🔧 **二次开发** - 具有较高潜力，需要改造后才能满足需求
- 📚 **技术借鉴** - 不建议直接使用，但设计/架构/算法值得学习
- 👀 **持续关注** - 潜力较大，但成熟度或应用价值暂时不足
- ❌ **不建议使用** - 价值有限、成本过高、风险明显或有更好替代

## 项目结构

```
github-project-research/
├── SKILL.md                    # Skill 定义文件
├── README.md                   # 本文件
├── LICENSE                     # MIT 许可证
├── references/                 # 参考文档
│   ├── application-value.md    # 应用价值评估指南
│   └── evaluation-dimensions.md # 评估维度详解
├── scripts/                    # 核心脚本
│   ├── evaluate_projects.py    # 项目评估逻辑
│   └── generate_report.py      # 报告生成逻辑
├── templates/                  # 报告模板
│   └── research-report.md      # Markdown 报告模板
├── reports/                    # 生成的报告存放目录
└── upstream/                   # 上游项目引用
    ├── repo-radar-mcp/         # 项目发现能力来源
    └── repo-audit/             # 评估方法论参考
```

## 技术依赖

### 项目发现

通过 MCP 调用 [Repo Radar MCP](https://github.com/javiermorron/repo-radar-mcp) 的工具：

| 工具 | 功能 |
|------|------|
| `search_repositories` | 搜索 GitHub 仓库 |
| `rank_repositories` | 搜索并评分 |
| `analyze_repository` | 分析单个仓库 |
| `compare_repositories` | 比较多个仓库 |
| `get_repository_readme` | 获取 README |

### 评估方法论

借鉴 [repo-audit](https://github.com/bunlongheng/repo-audit) 的评估框架：

- 多镜头分析方法
- 证据支撑的判断原则
- 结构化报告格式

## 配置要求

### MCP 配置

确保 Repo Radar MCP 已配置为 MCP 服务。在 `.kiro/settings/mcp.json` 中：

```json
{
  "mcpServers": {
    "repo-radar-mcp": {
      "command": "python",
      "args": ["path/to/repo-radar-mcp/server.py"],
      "env": {
        "GITHUB_TOKEN": "your_github_token"
      }
    }
  }
}
```

### GitHub Token

Repo Radar MCP 需要 GitHub Token 以提高 API 请求限制：

1. 访问 GitHub Settings → Developer settings → Personal access tokens
2. 创建新 Token，授予 `public_repo` 读取权限
3. 配置到 MCP 的环境变量中

## 上游项目致谢

本 Skill 整合了以下开源项目的能力，遵守各自的 MIT 许可证：

### Repo Radar MCP

- **GitHub**: https://github.com/javiermorron/repo-radar-mcp
- **作者**: Javier Morrón
- **许可证**: MIT
- **用途**: GitHub 仓库搜索、筛选、评分和比较

### repo-audit

- **GitHub**: https://github.com/bunlongheng/repo-audit
- **作者**: Bunlong Heng
- **许可证**: MIT
- **用途**: 借鉴评估框架和报告生成方法论

## 许可证

MIT License

Copyright (c) 2026

基于以下开源项目：
- Repo Radar MCP - Copyright (c) 2026 Javier Morrón
- repo-audit - Copyright (c) 2026 Bunlong Heng

## 限制与说明

1. **元数据分析为主**：当前版本主要基于 GitHub API 返回的元数据进行评估，深入的代码分析需要额外的 clone 和阅读
2. **评分算法简化**：评分算法基于可量化的指标，部分主观判断需要人工确认
3. **实时性限制**：数据来自 GitHub API，可能存在延迟
4. **需要 MCP 环境**：依赖 Repo Radar MCP 作为数据源

## 后续改进方向

- [ ] 增强代码深入分析能力
- [ ] 支持更多评估维度（安全、性能等）
- [ ] 支持历史趋势分析
- [ ] 支持自定义评估权重
- [ ] 支持导出 HTML 报告
