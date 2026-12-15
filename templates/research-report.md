# GitHub 开源项目研究报告

## 研究概要

| 项目 | 信息 |
|------|------|
| 研究主题 | {{topic}} |
| 研究目的 | {{purpose}} |
| 执行时间 | {{timestamp}} |
| 候选项目数 | {{candidate_count}} |
| 推荐项目 | {{recommended}} |

### 执行摘要

{{executive_summary}}

---

## 候选项目列表

{{#each candidates}}
### {{index}}. {{name}}

| 属性 | 值 |
|------|-----|
| GitHub | {{url}} |
| 语言 | {{language}} |
| Stars | {{stars}} |
| Forks | {{forks}} |
| 许可证 | {{license}} |
| 最后更新 | {{updated_at}} |
| 核心定位 | {{positioning}} |

**主要能力**: {{capabilities}}

**适用场景**: {{use_cases}}

{{/each}}

---

## 应用价值分析

{{#each candidates}}
### {{name}}

#### 解决什么问题
{{problem_solved}}

#### 实际收益
{{benefits}}

#### 相对优势
{{advantages}}

#### 可用性评估
- 功能完整度: {{completeness}}
- 文档质量: {{doc_quality}}
- 部署难度: {{deploy_difficulty}}

#### 适用建议
{{usage_recommendation}}

{{/each}}

---

## 技术与工程分析

{{#each candidates}}
### {{name}}

#### 核心架构
{{architecture}}

#### 技术栈
{{tech_stack}}

#### 依赖情况
{{dependencies}}

#### 工程成熟度
- CI/CD: {{ci_cd}}
- 测试覆盖: {{test_coverage}}
- 代码质量: {{code_quality}}

{{/each}}

---

## 部署与集成成本

{{#each candidates}}
### {{name}}

| 成本类型 | 评估 |
|----------|------|
| 安装配置 | {{install_cost}} |
| 学习曲线 | {{learning_curve}} |
| 集成成本 | {{integration_cost}} |
| 维护成本 | {{maintenance_cost}} |

**集成方式**: {{integration_method}}

{{/each}}

---

## 风险与限制

{{#each candidates}}
### {{name}}

#### 已知限制
{{limitations}}

#### 潜在风险
{{risks}}

#### 许可证说明
{{license_notes}}

#### 待验证事项
{{to_verify}}

{{/each}}

---

## 横向对比

| 项目 | 应用价值 | 匹配度 | 可用性 | 集成价值 | 成熟度 | 社区 | 成本 | 综合 |
|------|----------|--------|--------|----------|--------|------|------|------|
{{#each candidates}}
| {{name}} | {{scores.value}} | {{scores.match}} | {{scores.usability}} | {{scores.integration}} | {{scores.maturity}} | {{scores.community}} | {{scores.cost}} | {{scores.total}} |
{{/each}}

### 对比说明

{{comparison_notes}}

---

## 最终推荐

### 推荐项目: {{top_recommendation.name}}

**推荐类型**: {{top_recommendation.type}}

**推荐理由**:
{{top_recommendation.reasons}}

### 其他选项

{{#each other_recommendations}}
- **{{name}}**: {{type}} - {{brief_reason}}
{{/each}}

---

## 下一步行动建议

{{action_items}}

---

## 附录

### 数据获取时间
{{data_timestamp}}

### 信息来源
- GitHub API
- 项目 README
- 源码分析
- Issue/PR 分析

### 免责声明
本报告基于公开信息分析，部分判断可能存在不准确之处。建议在重要决策前进行独立验证。

---

*报告由 GitHub 开源项目研究 Skill 生成*
