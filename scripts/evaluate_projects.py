#!/usr/bin/env python3
"""
GitHub 开源项目应用价值评估模块

基于 repo-radar-mcp 的评分算法进行增强，增加应用价值维度的评估。

MIT License
基于 Repo Radar MCP (Copyright (c) 2026 Javier Morrón) 的评分逻辑进行扩展
"""

from datetime import datetime, timezone
from math import log10
from typing import Any, Optional


def parse_datetime(value: str | None) -> datetime | None:
    """解析 GitHub API 返回的时间格式"""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def calculate_activity_score(repo: dict[str, Any]) -> dict[str, Any]:
    """计算活跃度评分 (0-100)"""
    score = 0
    reasons = []
    
    updated_at = parse_datetime(repo.get("updated_at"))
    if updated_at:
        days = (datetime.now(timezone.utc) - updated_at).days
        if days <= 30:
            score = 100
            reasons.append("最近 30 天内更新，非常活跃")
        elif days <= 90:
            score = 85
            reasons.append("最近 90 天内更新，较为活跃")
        elif days <= 180:
            score = 70
            reasons.append("最近半年内更新，维护中")
        elif days <= 365:
            score = 50
            reasons.append("最近一年内更新，低活跃度")
        else:
            score = 20
            reasons.append("超过一年未更新，可能已停止维护")
    else:
        score = 0
        reasons.append("无法获取更新时间")
    
    if repo.get("archived"):
        score = max(0, score - 50)
        reasons.append("项目已归档")
    
    return {"score": score, "reasons": reasons}


def calculate_community_score(repo: dict[str, Any]) -> dict[str, Any]:
    """计算社区评分 (0-100)"""
    stars = int(repo.get("stars") or 0)
    forks = int(repo.get("forks") or 0)
    open_issues = int(repo.get("open_issues") or 0)
    
    score = 0
    reasons = []
    
    # Stars 评分 (40分)
    if stars >= 10000:
        score += 40
        reasons.append(f"Stars {stars:,}，社区关注度极高")
    elif stars >= 1000:
        score += 35
        reasons.append(f"Stars {stars:,}，社区关注度高")
    elif stars >= 100:
        score += 25
        reasons.append(f"Stars {stars:,}，有一定社区关注")
    elif stars >= 10:
        score += 15
        reasons.append(f"Stars {stars:,}，社区关注度较低")
    else:
        score += 5
        reasons.append(f"Stars {stars}，新项目或小众项目")
    
    # Forks 评分 (30分)
    if forks >= 1000:
        score += 30
        reasons.append(f"Forks {forks:,}，二次开发活跃")
    elif forks >= 100:
        score += 25
        reasons.append(f"Forks {forks:,}，有二次开发")
    elif forks >= 10:
        score += 15
        reasons.append(f"Forks {forks:,}，少量二次开发")
    else:
        score += 5
    
    # Issues 评分 (30分) - 有适量 issues 是健康的
    if stars > 0:
        issue_ratio = open_issues / stars
        if issue_ratio < 0.01:
            score += 25
            reasons.append("Issue 比例健康")
        elif issue_ratio < 0.05:
            score += 30
            reasons.append("Issue 活跃，社区参与度高")
        elif issue_ratio < 0.1:
            score += 20
            reasons.append("Issue 较多，可能有待解决问题")
        else:
            score += 10
            reasons.append("Issue 比例偏高，需关注")
    else:
        score += 15
    
    return {"score": min(100, score), "reasons": reasons}


def calculate_maturity_score(repo: dict[str, Any]) -> dict[str, Any]:
    """计算成熟度评分 (0-100)"""
    score = 0
    reasons = []
    
    # 许可证
    license_id = repo.get("license")
    if license_id and license_id not in ("NOASSERTION", ""):
        score += 25
        if license_id.upper() in ("MIT", "APACHE-2.0", "BSD-3-CLAUSE", "BSD-2-CLAUSE"):
            reasons.append(f"宽松许可证 ({license_id})")
        elif "GPL" in license_id.upper():
            reasons.append(f"GPL 系许可证 ({license_id})，注意传染性")
        else:
            reasons.append(f"许可证: {license_id}")
    else:
        reasons.append("⚠️ 无明确许可证，使用需谨慎")
    
    # 描述
    if repo.get("description"):
        score += 15
    else:
        reasons.append("缺少项目描述")
    
    # Topics
    topics = repo.get("topics") or []
    if len(topics) >= 3:
        score += 15
        reasons.append(f"有 {len(topics)} 个主题标签")
    elif len(topics) > 0:
        score += 10
    
    # 语言
    if repo.get("language"):
        score += 10
    
    # 综合 Stars/Forks 判断项目规模
    stars = int(repo.get("stars") or 0)
    forks = int(repo.get("forks") or 0)
    
    if stars > 1000 and forks > 100:
        score += 35
        reasons.append("具有生产级项目规模")
    elif stars > 100 and forks > 10:
        score += 25
        reasons.append("中等规模项目")
    elif stars > 10:
        score += 15
        reasons.append("小型项目")
    else:
        score += 5
        reasons.append("早期项目")
    
    return {"score": min(100, score), "reasons": reasons}


def calculate_integration_score(repo: dict[str, Any], readme_content: str = "") -> dict[str, Any]:
    """计算集成价值评分 (0-100)
    
    注意：这是基于元数据的初步评估，深入评估需要分析源码
    """
    score = 50  # 基础分
    reasons = []
    
    readme_lower = readme_content.lower() if readme_content else ""
    
    # 检查文档完整度信号
    doc_signals = {
        "installation": ["install", "getting started", "quick start", "pip install", "npm install"],
        "usage": ["usage", "example", "how to use"],
        "api": ["api", "reference", "documentation"],
        "config": ["configuration", "config", "settings", "environment"],
    }
    
    found_docs = []
    for doc_type, keywords in doc_signals.items():
        if any(kw in readme_lower for kw in keywords):
            found_docs.append(doc_type)
    
    if len(found_docs) >= 3:
        score += 25
        reasons.append(f"文档完整度高 ({', '.join(found_docs)})")
    elif len(found_docs) >= 2:
        score += 15
        reasons.append(f"有基本文档 ({', '.join(found_docs)})")
    elif len(found_docs) >= 1:
        score += 5
        reasons.append("文档较少")
    else:
        reasons.append("文档信息不足")
    
    # 检查技术栈信号
    tech_signals = {
        "python": ["python", "pip", "pypi", ".py"],
        "javascript": ["npm", "node", "yarn", "javascript", "typescript"],
        "docker": ["docker", "container", "dockerfile"],
        "api": ["rest", "graphql", "api", "endpoint"],
        "cli": ["cli", "command line", "terminal"],
    }
    
    found_tech = []
    for tech, keywords in tech_signals.items():
        if any(kw in readme_lower for kw in keywords):
            found_tech.append(tech)
    
    if "docker" in found_tech:
        score += 10
        reasons.append("支持 Docker 部署")
    
    if "api" in found_tech or "cli" in found_tech:
        score += 10
        reasons.append("提供 API/CLI 接口")
    
    # 检查项目是否活跃
    if repo.get("archived"):
        score -= 30
        reasons.append("⚠️ 项目已归档，集成风险高")
    
    return {"score": max(0, min(100, score)), "reasons": reasons}


def evaluate_project(
    repo: dict[str, Any],
    readme_content: str = "",
    user_requirements: Optional[dict[str, Any]] = None
) -> dict[str, Any]:
    """
    综合评估项目的应用价值
    
    Args:
        repo: 仓库信息 (来自 repo-radar-mcp)
        readme_content: README 内容
        user_requirements: 用户需求 (可选，用于匹配度评估)
    
    Returns:
        完整的评估结果
    """
    # 计算各维度评分
    activity = calculate_activity_score(repo)
    community = calculate_community_score(repo)
    maturity = calculate_maturity_score(repo)
    integration = calculate_integration_score(repo, readme_content)
    
    # 计算综合评分 (加权平均)
    weights = {
        "activity": 0.25,      # 活跃度
        "community": 0.20,     # 社区
        "maturity": 0.25,      # 成熟度
        "integration": 0.30,   # 集成价值
    }
    
    total_score = (
        activity["score"] * weights["activity"] +
        community["score"] * weights["community"] +
        maturity["score"] * weights["maturity"] +
        integration["score"] * weights["integration"]
    )
    
    # 确定推荐类型
    if total_score >= 80:
        recommendation = "直接采用"
        recommendation_en = "adopt"
    elif total_score >= 65:
        recommendation = "集成使用"
        recommendation_en = "integrate"
    elif total_score >= 50:
        recommendation = "二次开发"
        recommendation_en = "fork"
    elif total_score >= 35:
        recommendation = "技术借鉴"
        recommendation_en = "reference"
    elif total_score >= 20:
        recommendation = "持续关注"
        recommendation_en = "watch"
    else:
        recommendation = "不建议使用"
        recommendation_en = "avoid"
    
    # 汇总所有原因
    all_reasons = []
    all_reasons.extend([f"[活跃度] {r}" for r in activity["reasons"]])
    all_reasons.extend([f"[社区] {r}" for r in community["reasons"]])
    all_reasons.extend([f"[成熟度] {r}" for r in maturity["reasons"]])
    all_reasons.extend([f"[集成] {r}" for r in integration["reasons"]])
    
    return {
        "full_name": repo.get("full_name"),
        "scores": {
            "activity": activity["score"],
            "community": community["score"],
            "maturity": maturity["score"],
            "integration": integration["score"],
            "total": round(total_score, 1),
        },
        "recommendation": recommendation,
        "recommendation_en": recommendation_en,
        "reasons": all_reasons,
        "details": {
            "activity": activity,
            "community": community,
            "maturity": maturity,
            "integration": integration,
        }
    }


def compare_projects(evaluations: list[dict[str, Any]]) -> dict[str, Any]:
    """
    比较多个项目的评估结果
    
    Args:
        evaluations: 评估结果列表
    
    Returns:
        比较结果，包含排名和对比分析
    """
    # 按总分排序
    ranked = sorted(
        evaluations,
        key=lambda x: x["scores"]["total"],
        reverse=True
    )
    
    # 找出各维度最优
    best_by_dimension = {}
    for dim in ["activity", "community", "maturity", "integration"]:
        best = max(evaluations, key=lambda x: x["scores"][dim])
        best_by_dimension[dim] = {
            "project": best["full_name"],
            "score": best["scores"][dim]
        }
    
    # 生成比较说明
    top = ranked[0] if ranked else None
    comparison_notes = []
    
    if top:
        comparison_notes.append(f"综合评分最高: {top['full_name']} ({top['scores']['total']})")
        
        for dim, info in best_by_dimension.items():
            if info["project"] != top["full_name"]:
                dim_name = {
                    "activity": "活跃度",
                    "community": "社区",
                    "maturity": "成熟度",
                    "integration": "集成价值"
                }[dim]
                comparison_notes.append(
                    f"{dim_name}最优: {info['project']} ({info['score']})"
                )
    
    return {
        "ranked": ranked,
        "best_by_dimension": best_by_dimension,
        "comparison_notes": comparison_notes,
        "top_recommendation": top,
    }


if __name__ == "__main__":
    # 测试示例
    sample_repo = {
        "full_name": "example/project",
        "stars": 5000,
        "forks": 500,
        "open_issues": 100,
        "license": "MIT",
        "language": "Python",
        "description": "A sample project",
        "topics": ["python", "api", "example"],
        "updated_at": "2026-12-01T12:00:00Z",
        "archived": False,
    }
    
    result = evaluate_project(sample_repo, "# Example\n\nInstallation: pip install example\n\nUsage: import example")
    
    import json
    print(json.dumps(result, indent=2, ensure_ascii=False))
