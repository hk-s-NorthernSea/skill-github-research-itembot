#!/usr/bin/env python3
"""
GitHub 开源项目研究报告生成模块

生成 Markdown 格式的研究报告。

MIT License
"""

from datetime import datetime
from typing import Any, Optional
import json


def format_score_badge(score: float) -> str:
    """生成评分徽章"""
    if score >= 80:
        return f"🟢 {score:.0f}"
    elif score >= 60:
        return f"🟡 {score:.0f}"
    elif score >= 40:
        return f"🟠 {score:.0f}"
    else:
        return f"🔴 {score:.0f}"


def format_recommendation_badge(recommendation: str) -> str:
    """生成推荐类型徽章"""
    badges = {
        "直接采用": "✅ 直接采用",
        "集成使用": "🔗 集成使用",
        "二次开发": "🔧 二次开发",
        "技术借鉴": "📚 技术借鉴",
        "持续关注": "👀 持续关注",
        "不建议使用": "❌ 不建议使用",
    }
    return badges.get(recommendation, recommendation)


def generate_executive_summary(
    topic: str,
    purpose: str,
    evaluations: list[dict[str, Any]],
    comparison: dict[str, Any]
) -> str:
    """生成执行摘要"""
    lines = []
    
    if not evaluations:
        return "未找到符合条件的候选项目。"
    
    top = comparison.get("top_recommendation")
    if top:
        lines.append(f"本次研究围绕「{topic}」主题，共分析了 {len(evaluations)} 个候选项目。")
        lines.append("")
        lines.append(f"**推荐项目**: {top['full_name']}")
        lines.append(f"- 综合评分: {top['scores']['total']:.0f}/100")
        lines.append(f"- 推荐类型: {format_recommendation_badge(top['recommendation'])}")
        lines.append("")
        
        # 添加推荐理由 (取前3条)
        reasons = [r for r in top.get("reasons", []) if not r.startswith("⚠️")][:3]
        if reasons:
            lines.append("**主要优势**:")
            for reason in reasons:
                lines.append(f"- {reason}")
    
    return "\n".join(lines)


def generate_candidate_section(
    repo: dict[str, Any],
    evaluation: dict[str, Any],
    index: int
) -> str:
    """生成单个候选项目的章节"""
    lines = []
    
    name = repo.get("full_name", "Unknown")
    lines.append(f"### {index}. {name}")
    lines.append("")
    
    # 基本信息表格
    lines.append("| 属性 | 值 |")
    lines.append("|------|-----|")
    lines.append(f"| GitHub | [{name}]({repo.get('url', '#')}) |")
    lines.append(f"| 语言 | {repo.get('language', 'Unknown')} |")
    lines.append(f"| ⭐ Stars | {repo.get('stars', 0):,} |")
    lines.append(f"| 🍴 Forks | {repo.get('forks', 0):,} |")
    lines.append(f"| 📄 许可证 | {repo.get('license', 'Unknown')} |")
    lines.append(f"| 🕒 最后更新 | {repo.get('updated_at', 'Unknown')[:10] if repo.get('updated_at') else 'Unknown'} |")
    lines.append(f"| 📊 综合评分 | {format_score_badge(evaluation['scores']['total'])} |")
    lines.append(f"| 💡 推荐类型 | {format_recommendation_badge(evaluation['recommendation'])} |")
    lines.append("")
    
    # 一句话描述
    if repo.get("description"):
        lines.append(f"**一句话介绍**: {repo['description']}")
        lines.append("")
    
    # Topics
    topics = repo.get("topics", [])
    if topics:
        lines.append(f"**标签**: {', '.join(f'`{t}`' for t in topics[:8])}")
        lines.append("")
    
    # 项目详细介绍（从 README 提取）
    readme_summary = repo.get("readme_summary", "")
    if readme_summary:
        lines.append("#### 📖 项目介绍")
        lines.append("")
        lines.append(readme_summary)
        lines.append("")
    
    # 评估详情
    lines.append("#### 📊 评估详情")
    lines.append("")
    lines.append("| 维度 | 评分 | 说明 |")
    lines.append("|------|------|------|")
    
    details = evaluation.get("details", {})
    dim_names = {
        "activity": "活跃度",
        "community": "社区",
        "maturity": "成熟度",
        "integration": "集成价值"
    }
    
    for dim, dim_label in dim_names.items():
        detail = details.get(dim, {})
        score = detail.get("score", 0)
        reasons = detail.get("reasons", [])
        reason_text = reasons[0] if reasons else "-"
        lines.append(f"| {dim_label} | {format_score_badge(score)} | {reason_text} |")
    
    lines.append("")
    
    # 添加深度分析摘要（如果有）
    if evaluation.get("has_deep_analysis"):
        deep_summary = evaluation.get("deep_analysis_summary", [])
        recommendations = evaluation.get("recommendations", [])
        package_info = evaluation.get("package_info", {})
        ci_info = evaluation.get("ci_info", {})
        docker_info = evaluation.get("docker_info", {})
        
        # 技术栈详情
        if deep_summary or package_info or ci_info.get("has_ci"):
            lines.append("#### 🔍 深度分析")
            lines.append("")
            
            # 包信息
            if package_info.get("name") or package_info.get("version"):
                pkg_line = []
                if package_info.get("name"):
                    pkg_line.append(f"**{package_info['name']}**")
                if package_info.get("version"):
                    pkg_line.append(f"v{package_info['version']}")
                lines.append(f"📦 {' '.join(pkg_line)}")
                lines.append("")
            
            # 依赖信息
            if package_info.get("dependencies"):
                deps = package_info["dependencies"][:10]
                lines.append(f"**生产依赖** ({len(package_info['dependencies'])}个): `{'`, `'.join(deps)}`{'...' if len(package_info['dependencies']) > 10 else ''}")
                lines.append("")
            
            if package_info.get("dev_dependencies"):
                dev_deps = package_info["dev_dependencies"][:8]
                lines.append(f"**开发依赖**: `{'`, `'.join(dev_deps)}`{'...' if len(package_info['dev_dependencies']) > 8 else ''}")
                lines.append("")
            
            # Scripts
            if package_info.get("scripts"):
                scripts = package_info["scripts"]
                script_items = []
                for name in ["start", "dev", "build", "test", "lint"]:
                    if name in scripts:
                        script_items.append(f"`{name}`")
                if script_items:
                    lines.append(f"**可用命令**: {', '.join(script_items)}")
                    lines.append("")
            
            # CI/CD 信息
            if ci_info.get("has_ci"):
                ci_line = f"**CI/CD**: {ci_info.get('platform', 'Unknown')}"
                if ci_info.get("jobs"):
                    ci_line += f" (jobs: {', '.join(ci_info['jobs'][:3])})"
                lines.append(ci_line)
                lines.append("")
            
            # Docker 信息
            if docker_info.get("has_dockerfile"):
                docker_line = f"**容器化**: {docker_info.get('base_image', 'Dockerfile')}"
                if docker_info.get("exposed_ports"):
                    docker_line += f" (端口: {', '.join(docker_info['exposed_ports'])})"
                lines.append(docker_line)
                lines.append("")
            
            # 其他摘要信息
            for item in deep_summary[:4]:
                if not any(x in item for x in ["主要语言", "框架", "版本", "包名", "依赖", "CI/CD", "容器"]):
                    lines.append(f"- {item}")
            
            # 改进建议
            if recommendations:
                lines.append("")
                lines.append("**改进建议**:")
                for rec in recommendations[:3]:
                    lines.append(f"- {rec}")
            
            lines.append("")
    
    return "\n".join(lines)


def generate_comparison_table(evaluations: list[dict[str, Any]]) -> str:
    """生成横向对比表格"""
    if not evaluations:
        return "无候选项目可供比较。"
    
    lines = []
    lines.append("| 项目 | 综合 | 活跃度 | 社区 | 成熟度 | 集成 | 推荐 |")
    lines.append("|------|:----:|:------:|:----:|:------:|:----:|------|")
    
    for ev in evaluations:
        name = ev.get("full_name", "Unknown").split("/")[-1]  # 只取仓库名
        scores = ev.get("scores", {})
        lines.append(
            f"| {name} "
            f"| {format_score_badge(scores.get('total', 0))} "
            f"| {scores.get('activity', 0):.0f} "
            f"| {scores.get('community', 0):.0f} "
            f"| {scores.get('maturity', 0):.0f} "
            f"| {scores.get('integration', 0):.0f} "
            f"| {format_recommendation_badge(ev.get('recommendation', '-'))} |"
        )
    
    return "\n".join(lines)


def generate_recommendation_section(comparison: dict[str, Any]) -> str:
    """生成最终推荐章节"""
    lines = []
    
    top = comparison.get("top_recommendation")
    if not top:
        return "无法生成推荐，请提供更多候选项目。"
    
    lines.append(f"### 🏆 推荐项目: {top['full_name']}")
    lines.append("")
    lines.append(f"**推荐类型**: {format_recommendation_badge(top['recommendation'])}")
    lines.append("")
    lines.append(f"**综合评分**: {top['scores']['total']:.0f}/100")
    lines.append("")
    
    # 推荐理由
    lines.append("**推荐理由**:")
    lines.append("")
    for reason in top.get("reasons", [])[:5]:
        lines.append(f"- {reason}")
    lines.append("")
    
    # 其他推荐
    ranked = comparison.get("ranked", [])
    if len(ranked) > 1:
        lines.append("### 其他选项")
        lines.append("")
        for ev in ranked[1:3]:  # 最多显示2个备选
            lines.append(
                f"- **{ev['full_name']}**: "
                f"{format_recommendation_badge(ev['recommendation'])} "
                f"(评分 {ev['scores']['total']:.0f})"
            )
        lines.append("")
    
    return "\n".join(lines)


def generate_research_report(
    topic: str,
    purpose: str,
    repos: list[dict[str, Any]],
    evaluations: list[dict[str, Any]],
    comparison: dict[str, Any],
    additional_analysis: Optional[dict[str, Any]] = None
) -> str:
    """
    生成完整的研究报告
    
    Args:
        topic: 研究主题
        purpose: 研究目的
        repos: 仓库信息列表
        evaluations: 评估结果列表
        comparison: 比较结果
        additional_analysis: 额外分析内容 (可选)
    
    Returns:
        Markdown 格式的研究报告
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # 创建仓库名到评估的映射
    eval_map = {ev["full_name"]: ev for ev in evaluations}
    
    sections = []
    
    # 标题
    sections.append(f"# GitHub 开源项目研究报告: {topic}")
    sections.append("")
    
    # 研究概要
    sections.append("## 研究概要")
    sections.append("")
    sections.append("| 项目 | 信息 |")
    sections.append("|------|------|")
    sections.append(f"| 研究主题 | {topic} |")
    sections.append(f"| 研究目的 | {purpose} |")
    sections.append(f"| 执行时间 | {timestamp} |")
    sections.append(f"| 候选项目数 | {len(repos)} |")
    
    top = comparison.get("top_recommendation")
    if top:
        sections.append(f"| 推荐项目 | {top['full_name']} |")
    sections.append("")
    
    # 执行摘要
    sections.append("### 执行摘要")
    sections.append("")
    sections.append(generate_executive_summary(topic, purpose, evaluations, comparison))
    sections.append("")
    sections.append("---")
    sections.append("")
    
    # 候选项目列表
    sections.append("## 候选项目详情")
    sections.append("")
    
    for i, repo in enumerate(repos, 1):
        full_name = repo.get("full_name")
        evaluation = eval_map.get(full_name, {})
        sections.append(generate_candidate_section(repo, evaluation, i))
    
    sections.append("---")
    sections.append("")
    
    # 横向对比
    sections.append("## 横向对比")
    sections.append("")
    sections.append(generate_comparison_table(evaluations))
    sections.append("")
    
    # 比较说明
    notes = comparison.get("comparison_notes", [])
    if notes:
        sections.append("### 对比说明")
        sections.append("")
        for note in notes:
            sections.append(f"- {note}")
        sections.append("")
    
    sections.append("---")
    sections.append("")
    
    # 最终推荐
    sections.append("## 最终推荐")
    sections.append("")
    sections.append(generate_recommendation_section(comparison))
    sections.append("---")
    sections.append("")
    
    # 下一步建议
    sections.append("## 下一步行动建议")
    sections.append("")
    
    if top:
        rec_type = top.get("recommendation", "")
        if rec_type == "直接采用":
            sections.append(f"1. 直接尝试部署 {top['full_name']}")
            sections.append("2. 参考文档完成基本配置")
            sections.append("3. 在测试环境验证核心功能")
            sections.append("4. 评估与现有系统的集成方式")
        elif rec_type == "集成使用":
            sections.append(f"1. 研究 {top['full_name']} 的 API/接口文档")
            sections.append("2. 设计集成方案和适配层")
            sections.append("3. 在开发环境进行集成测试")
            sections.append("4. 评估长期维护成本")
        elif rec_type == "二次开发":
            sections.append(f"1. Fork {top['full_name']} 仓库")
            sections.append("2. 阅读源码，理解核心架构")
            sections.append("3. 识别需要修改的模块")
            sections.append("4. 制定改造计划和时间表")
        elif rec_type == "技术借鉴":
            sections.append(f"1. 深入阅读 {top['full_name']} 的核心实现")
            sections.append("2. 提取可复用的设计思路或算法")
            sections.append("3. 在自己的项目中实现类似功能")
            sections.append("4. 注意遵守原项目的许可证要求")
        else:
            sections.append("1. 继续观察项目发展")
            sections.append("2. 关注版本更新和社区动态")
            sections.append("3. 定期重新评估")
    
    sections.append("")
    sections.append("---")
    sections.append("")
    
    # 附录
    sections.append("## 附录")
    sections.append("")
    sections.append(f"**数据获取时间**: {timestamp}")
    sections.append("")
    sections.append("**信息来源**:")
    sections.append("- GitHub API")
    sections.append("- 项目 README")
    sections.append("- 仓库元数据分析")
    sections.append("")
    sections.append("**免责声明**: 本报告基于公开信息分析，部分判断可能存在不准确之处。建议在重要决策前进行独立验证。")
    sections.append("")
    sections.append("---")
    sections.append("")
    sections.append("*报告由 GitHub 开源项目研究 Skill 生成*")
    
    return "\n".join(sections)


if __name__ == "__main__":
    # 测试示例
    sample_repos = [
        {
            "full_name": "example/project-a",
            "url": "https://github.com/example/project-a",
            "stars": 5000,
            "forks": 500,
            "open_issues": 100,
            "license": "MIT",
            "language": "Python",
            "description": "A sample project A",
            "topics": ["python", "api"],
            "updated_at": "2026-12-01T12:00:00Z",
        },
        {
            "full_name": "example/project-b",
            "url": "https://github.com/example/project-b",
            "stars": 1000,
            "forks": 100,
            "open_issues": 50,
            "license": "Apache-2.0",
            "language": "Python",
            "description": "A sample project B",
            "topics": ["python", "cli"],
            "updated_at": "2026-11-15T12:00:00Z",
        }
    ]
    
    sample_evaluations = [
        {
            "full_name": "example/project-a",
            "scores": {"activity": 85, "community": 80, "maturity": 75, "integration": 70, "total": 77.5},
            "recommendation": "集成使用",
            "reasons": ["活跃维护", "社区活跃", "文档完善"],
            "details": {
                "activity": {"score": 85, "reasons": ["最近 30 天内更新"]},
                "community": {"score": 80, "reasons": ["Stars 5000"]},
                "maturity": {"score": 75, "reasons": ["MIT 许可证"]},
                "integration": {"score": 70, "reasons": ["有基本文档"]}
            }
        },
        {
            "full_name": "example/project-b",
            "scores": {"activity": 70, "community": 60, "maturity": 65, "integration": 60, "total": 63.5},
            "recommendation": "二次开发",
            "reasons": ["维护中", "社区一般"],
            "details": {
                "activity": {"score": 70, "reasons": ["最近 90 天内更新"]},
                "community": {"score": 60, "reasons": ["Stars 1000"]},
                "maturity": {"score": 65, "reasons": ["Apache 许可证"]},
                "integration": {"score": 60, "reasons": ["文档较少"]}
            }
        }
    ]
    
    sample_comparison = {
        "ranked": sample_evaluations,
        "top_recommendation": sample_evaluations[0],
        "comparison_notes": ["综合评分最高: example/project-a (77.5)"],
        "best_by_dimension": {}
    }
    
    report = generate_research_report(
        topic="Python API 框架",
        purpose="寻找适合集成的 API 框架",
        repos=sample_repos,
        evaluations=sample_evaluations,
        comparison=sample_comparison
    )
    
    print(report)
