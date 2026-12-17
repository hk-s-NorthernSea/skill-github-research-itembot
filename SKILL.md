---
name: github-research
description: 研究 GitHub 开源项目的应用价值，帮助发现、评估、比较和推荐值得使用、集成或二次开发的项目
argument-hint: "[topic|owner/repo] [--compare]"
user-invocable: true
---

# GitHub 开源项目研究 Skill

帮助用户从 GitHub 海量开源项目中发现真正有应用价值的项目，判断其是否值得使用、集成、二次开发或技术借鉴。

## 核心理念

**以应用价值为中心，而非代码审计为中心。**

技术分析只是判断应用价值的支撑手段。不要仅仅因为项目 Star 多、技术先进、架构复杂或代码规范，就认为项目值得推荐。

## 使用方式

```
# 发现特定领域的项目
帮我找 GitHub 上值得使用的 Agent 记忆系统
寻找能够集成到现有 Java 项目中的 AI Agent 框架

# 研究指定项目
研究一下这个项目 https://github.com/xxx/xxx
帮我判断 owner/repo 是否值得使用

# 比较多个项目
比较 A、B、C 三个项目，哪个适合接入我的系统？

# 技术借鉴
我想学习这个项目的 Agent 记忆设计
```

## 功能特点

- **智能搜索**：通过 Repo Radar MCP 搜索和筛选项目
- **价值提炼**：从 README 中提炼项目介绍、应用场景、技术特点
- **横向对比**：多项目结构化比较
- **报告生成**：自动生成 Markdown 研究报告

## 报告内容

每份研究报告包含：
- 项目介绍（2-3 段，说清楚项目是什么）
- 实际应用价值（具体使用场景）
- 技术特点/研究价值
- 部署难度评估
- 许可证风险提醒
- 横向对比和推荐排序

## Agent 执行指南

- **Kiro**：自动加载 `.kiro/steering/github-research.md`
- **Cursor / Claude Desktop / Codex / 其他通用agent**：参考 `AGENT_GUIDE.md`

## 技术依赖

- **Repo Radar MCP**：项目搜索、分析、比较（已内置在 `mcp/` 目录）
- 安装说明见 `README.md`

## 上游项目

本 Skill 整合了以下开源项目的能力：

1. **Repo Radar MCP** (MIT License)
   - GitHub: https://github.com/javiermorron/repo-radar-mcp
   - 用于：GitHub 仓库搜索、筛选、评分和比较

2. **repo-audit** (MIT License)
   - GitHub: https://github.com/bunlongheng/repo-audit
   - 用于：借鉴评估框架和报告生成方法论
