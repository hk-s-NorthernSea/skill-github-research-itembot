# 使用示例

本文档展示 GitHub 开源项目研究 Skill 的典型使用场景和示例。

## 场景一：发现特定领域的项目

### 用户需求

```
帮我找 GitHub 上值得使用的 MCP Server 项目
```

### 执行流程

1. **理解需求**
   - 研究主题: MCP Server
   - 目的: 发现值得使用的项目
   - 技术栈: 未指定
   - 期望: 直接使用

2. **项目发现**（调用 MCP 工具）
   ```
   mcp_repo_radar_mcp_rank_repositories(
       topic="mcp server",
       limit=10,
       min_stars=50
   )
   ```

3. **初步筛选**
   - 过滤掉归档项目
   - 过滤掉 90 天未更新的项目
   - 保留 Stars > 100 的项目

4. **深入分析**
   - 获取 README 了解项目功能
   - 评估活跃度、社区、成熟度
   - 判断是否可直接使用

5. **输出报告**
   - 推荐 Top 3 项目
   - 给出推荐理由和使用建议

---

## 场景二：研究指定项目

### 用户需求

```
研究一下 langchain-ai/langchain 这个项目，判断是否值得使用
```

### 执行流程

1. **理解需求**
   - 目标项目: langchain-ai/langchain
   - 目的: 评估是否值得使用
   - 需要: 深入分析

2. **获取项目信息**
   ```
   mcp_repo_radar_mcp_analyze_repository(
       full_name="langchain-ai/langchain"
   )
   
   mcp_repo_radar_mcp_get_repository_readme(
       full_name="langchain-ai/langchain"
   )
   ```

3. **应用价值分析**
   - 解决什么问题？
   - 能带来什么收益？
   - 是否可直接使用？
   - 集成成本如何？

4. **输出评估报告**
   - 综合评分
   - 推荐类型
   - 使用建议

---

## 场景三：比较多个项目

### 用户需求

```
比较 LangChain、LlamaIndex 和 Haystack，哪个更适合构建 RAG 系统？
```

### 执行流程

1. **理解需求**
   - 比较对象: 三个 RAG 框架
   - 目的: 选择最适合的
   - 场景: 构建 RAG 系统

2. **获取项目信息**
   ```
   mcp_repo_radar_mcp_compare_repositories(
       repositories="langchain-ai/langchain, run-llama/llama_index, deepset-ai/haystack"
   )
   ```

3. **多维度对比**
   | 维度 | LangChain | LlamaIndex | Haystack |
   |------|-----------|------------|----------|
   | 功能 | ... | ... | ... |
   | 成熟度 | ... | ... | ... |
   | 社区 | ... | ... | ... |
   | 集成难度 | ... | ... | ... |

4. **推荐结论**
   - 根据 RAG 场景给出具体推荐
   - 说明各项目的适用情况

---

## 场景四：技术借鉴

### 用户需求

```
我想学习 mem0ai/mem0 的 Agent 记忆设计
```

### 执行流程

1. **理解需求**
   - 目的: 技术学习，非直接使用
   - 关注点: 记忆设计
   - 期望: 了解设计思路

2. **获取项目信息**
   ```
   mcp_repo_radar_mcp_analyze_repository(
       full_name="mem0ai/mem0"
   )
   
   mcp_repo_radar_mcp_get_repository_readme(
       full_name="mem0ai/mem0"
   )
   ```

3. **技术分析**（重点关注）
   - 核心架构设计
   - 记忆存储机制
   - 检索策略
   - 可借鉴的模式

4. **输出学习指南**
   - 核心设计要点
   - 推荐阅读的代码模块
   - 可复用的设计模式

---

## 场景五：寻找特定技术栈的项目

### 用户需求

```
找一个 Python 实现的、可以集成到 FastAPI 项目中的向量数据库客户端
```

### 执行流程

1. **理解需求**
   - 技术栈: Python
   - 集成目标: FastAPI
   - 类型: 向量数据库客户端
   - 期望: 易于集成

2. **项目发现**
   ```
   mcp_repo_radar_mcp_rank_repositories(
       topic="vector database client",
       language="Python",
       limit=10,
       min_stars=100
   )
   ```

3. **筛选条件**
   - 必须是 Python 包
   - 检查是否有 FastAPI 集成示例
   - 检查依赖是否与 FastAPI 兼容

4. **推荐结论**
   - 推荐最适合 FastAPI 的选项
   - 给出集成示例代码

---

## 常用 MCP 工具调用示例

### 搜索仓库

```python
# 按主题搜索
mcp_repo_radar_mcp_search_repositories(
    topic="ai agent framework",
    language="Python",
    limit=5,
    min_stars=100,
    sort="stars"
)

# 返回 Markdown 报告
mcp_repo_radar_mcp_search_repositories_markdown(
    topic="ai agent framework",
    language="Python"
)
```

### 评分排名

```python
# 搜索并评分
mcp_repo_radar_mcp_rank_repositories(
    topic="mcp server",
    limit=10,
    min_stars=50
)

# 返回 Markdown
mcp_repo_radar_mcp_rank_repositories_markdown(
    topic="mcp server"
)
```

### 分析单个仓库

```python
# 分析仓库
mcp_repo_radar_mcp_analyze_repository(
    full_name="owner/repo"
)

# 返回 Markdown
mcp_repo_radar_mcp_analyze_repository_markdown(
    full_name="owner/repo"
)
```

### 比较多个仓库

```python
# 比较
mcp_repo_radar_mcp_compare_repositories(
    repositories="owner1/repo1, owner2/repo2, owner3/repo3"
)

# 返回 Markdown 表格
mcp_repo_radar_mcp_compare_repositories_markdown(
    repositories="owner1/repo1, owner2/repo2"
)
```

### 获取 README

```python
mcp_repo_radar_mcp_get_repository_readme(
    full_name="owner/repo",
    max_chars=8000
)
```

---

## 注意事项

1. **GitHub API 限制**
   - 未认证: 60 次/小时
   - 已认证: 5000 次/小时
   - 建议配置 GitHub Token

2. **搜索限制**
   - 单次最多返回 10 个结果
   - 搜索结果可能不完整
   - 建议多次搜索不同关键词

3. **评估局限**
   - 元数据评估无法深入代码质量
   - 需要结合 README 和实际使用验证
   - 高 Stars 不等于高质量

4. **报告使用**
   - 报告是决策参考，非最终结论
   - 重要决策需要实际测试验证
   - 建议关注报告中的"待验证"事项
