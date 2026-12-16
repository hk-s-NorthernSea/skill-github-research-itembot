# GitHub 开源项目研究 Skill

> 帮助用户从 GitHub 海量开源项目中发现真正有应用价值的项目，判断其是否值得使用、集成、二次开发、借鉴或持续关注。

## 🚀 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/re0rs/skill-github-research.git
cd skill-github-research
```

### 2. 安装 MCP Server

**Windows (PowerShell):**
```powershell
cd mcp
.\setup.ps1
```

**macOS / Linux:**
```bash
cd mcp
chmod +x setup.sh
./setup.sh
```

### 3. 配置 GitHub Token

编辑 `mcp/.env` 文件，填入你的 GitHub Token：

```
GITHUB_TOKEN=ghp_your_token_here
```

> 获取 Token: https://github.com/settings/tokens（勾选 `public_repo` 权限即可）

### 4. 配置 MCP

将 MCP 配置添加到 `.kiro/settings/mcp.json`（如果文件不存在则创建）：

**Windows:**
```json
{
  "mcpServers": {
    "repo-radar": {
      "command": "${workspaceFolder}/mcp/.venv/Scripts/python.exe",
      "args": ["-m", "repo_radar_mcp.server"],
      "cwd": "${workspaceFolder}/mcp"
    }
  }
}
```

**macOS / Linux:**
```json
{
  "mcpServers": {
    "repo-radar": {
      "command": "${workspaceFolder}/mcp/.venv/bin/python",
      "args": ["-m", "repo_radar_mcp.server"],
      "cwd": "${workspaceFolder}/mcp"
    }
  }
}
```

> 💡 GitHub Token 已在 `mcp/.env` 中配置，MCP 启动时会自动读取，无需在此处重复配置。

### 5. 重启 IDE

重启后，MCP Server 会自动加载，你就可以开始使用了！

---

## 🔧 其他平台配置

### Cursor

1. 完成上述步骤 1-3（克隆、安装、配置 Token）
2. 创建 `.cursor/mcp.json`（或全局配置），内容同上
3. 将 `AGENT_GUIDE.md` 添加到 Cursor 的 Rules 或 Context

### Claude Desktop

1. 完成上述步骤 1-3
2. 编辑配置文件（需要使用**绝对路径**）：
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "repo-radar": {
      "command": "/完整路径/skill-github-research/mcp/.venv/bin/python",
      "args": ["-m", "repo_radar_mcp.server"],
      "cwd": "/完整路径/skill-github-research/mcp"
    }
  }
}
```

3. 将 `AGENT_GUIDE.md` 上传到 Project Knowledge

### OpenAI Codex CLI

1. 完成上述步骤 1-3
2. 使用命令添加 MCP Server：

**macOS / Linux:**
```bash
codex mcp add repo-radar -- /完整路径/skill-github-research/mcp/.venv/bin/python -m repo_radar_mcp.server
```

**Windows:**
```powershell
codex mcp add repo-radar -- /完整路径/skill-github-research/mcp/.venv/Scripts/python.exe -m repo_radar_mcp.server
```

3. 验证配置：
```bash
codex mcp list
```

4. 在 Codex 中输入 `/mcp` 确认连接成功
5. 参考 `AGENT_GUIDE.md` 了解如何使用

---

## 核心特点

- **应用价值导向**：以实际使用价值为核心，而非单纯的代码审计
- **智能发现**：基于自然语言描述需求，自动搜索和筛选候选项目
- **多维评估**：从活跃度、社区、成熟度、集成价值等多个维度评估项目
- **结构化报告**：生成清晰的研究报告，包含推荐结论和行动建议
- **一键部署**：内置 Repo Radar MCP，无需额外安装依赖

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
6. **生成报告** - 输出结构化的研究报告到 `reports/` 目录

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
skill-github-research/
├── SKILL.md                    # Skill 定义文件
├── README.md                   # 本文件
├── LICENSE                     # MIT 许可证
├── mcp/                        # 内置 MCP Server
│   ├── setup.ps1               # Windows 安装脚本
│   ├── setup.sh                # macOS/Linux 安装脚本
│   ├── mcp.json.example        # MCP 配置模板 (Windows)
│   ├── mcp-unix.json.example   # MCP 配置模板 (Unix)
│   ├── .env.example            # 环境变量模板
│   ├── pyproject.toml          # Python 项目配置
│   ├── requirements.txt        # 依赖列表
│   ├── server.py               # MCP 入口
│   └── repo_radar_mcp/         # MCP 核心代码
├── .kiro/
│   └── steering/
│       └── github-research.md  # Agent 执行指导（核心）
├── references/                 # 参考文档
│   ├── application-value.md    # 应用价值评估指南
│   └── evaluation-dimensions.md # 评估维度详解
└── reports/                    # 生成的报告存放目录
```

## MCP 工具说明

| 工具 | 功能 |
|------|------|
| `search_repositories` | 搜索 GitHub 仓库 |
| `rank_repositories` | 搜索并评分 |
| `analyze_repository` | 分析单个仓库 |
| `compare_repositories` | 比较多个仓库 |
| `get_repository_readme` | 获取 README |

## 系统要求

- Python 3.10+
- GitHub Personal Access Token
- Kiro IDE（或其他支持 MCP 的 AI Agent）

## 上游项目致谢

本 Skill 内置了以下开源项目，遵守各自的 MIT 许可证：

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

## 常见问题

### MCP Server 无法启动？

1. 确认 Python 3.10+ 已安装：`python --version`
2. 确认安装脚本执行成功
3. 确认 `.env` 文件中配置了 `GITHUB_TOKEN`
4. 检查 MCP 配置路径是否正确

### GitHub API 返回 401？

GitHub Token 无效或已过期，请重新生成。

### 搜索结果太少？

GitHub API 有速率限制。确保配置了 Token 可提高限额。

## 后续改进方向

- [ ] 增强代码深入分析能力
- [ ] 支持更多评估维度（安全、性能等）
- [ ] 支持历史趋势分析
- [ ] 支持自定义评估权重
- [ ] 支持导出 HTML 报告
