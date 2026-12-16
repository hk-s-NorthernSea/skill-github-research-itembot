#!/usr/bin/env python3
"""
GitHub 开源项目研究报告保存脚本

整合所有分析能力，生成完整报告并保存到文件。
支持命令行调用，适合被 Kiro Agent 自动调用。

MIT License
"""

import os
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

# 添加脚本目录到 path
script_dir = Path(__file__).parent
sys.path.insert(0, str(script_dir))

import github_api
import evaluate_projects
import generate_report


def ensure_reports_dir(base_path: Path) -> Path:
    """确保 reports 目录存在"""
    reports_dir = base_path / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    return reports_dir


def generate_filename(topic: str, timestamp: Optional[str] = None) -> str:
    """生成报告文件名"""
    if timestamp is None:
        timestamp = datetime.now().strftime("%Y-%m-%d")
    
    # 清理主题名作为文件名的一部分
    safe_topic = "".join(c if c.isalnum() or c in "-_ " else "" for c in topic)
    safe_topic = safe_topic.strip().replace(" ", "-")[:50]
    
    if safe_topic:
        return f"{timestamp}-{safe_topic}.md"
    return f"{timestamp}-research-report.md"


def fetch_repo_info(full_name: str) -> Optional[dict[str, Any]]:
    """获取仓库基本信息"""
    if "/" not in full_name:
        return None
    
    owner, repo = full_name.split("/", 1)
    info = github_api.get_repository_info(owner, repo)
    
    if not info:
        return None
    
    return {
        "full_name": full_name,
        "url": info.get("html_url", f"https://github.com/{full_name}"),
        "stars": info.get("stargazers_count", 0),
        "forks": info.get("forks_count", 0),
        "open_issues": info.get("open_issues_count", 0),
        "license": info.get("license", {}).get("spdx_id") if info.get("license") else None,
        "language": info.get("language"),
        "description": info.get("description"),
        "topics": info.get("topics", []),
        "updated_at": info.get("updated_at"),
        "archived": info.get("archived", False),
        "created_at": info.get("created_at"),
    }


def analyze_and_evaluate_repo(full_name: str) -> tuple[Optional[dict], Optional[dict], Optional[dict]]:
    """
    分析并评估单个仓库
    
    Returns:
        (repo_info, evaluation, deep_analysis)
    """
    # 获取基本信息
    repo_info = fetch_repo_info(full_name)
    if not repo_info:
        print(f"⚠️ 无法获取仓库信息: {full_name}")
        return None, None, None
    
    print(f"  ✓ 获取基本信息: {repo_info.get('stars', 0):,} stars")
    
    # 执行深度分析
    print(f"  → 执行深度分析...")
    deep_analysis = github_api.quick_analyze(full_name)
    
    if deep_analysis.get("error"):
        print(f"  ⚠️ 深度分析部分失败: {deep_analysis.get('error')}")
        deep_analysis = None
    else:
        print(f"  ✓ 深度分析完成")
    
    # 获取 README
    owner, repo = full_name.split("/", 1)
    readme = github_api.get_file_content(owner, repo, "README.md")
    if not readme:
        readme = github_api.get_file_content(owner, repo, "readme.md")
    
    # 提取 README 摘要（项目介绍）
    readme_summary = extract_readme_summary(readme) if readme else ""
    repo_info["readme_summary"] = readme_summary
    
    # 执行评估
    evaluation = evaluate_projects.evaluate_project(
        repo_info,
        readme or "",
        deep_analysis=deep_analysis
    )
    
    print(f"  ✓ 评估完成: {evaluation['scores']['total']:.1f} 分 - {evaluation['recommendation']}")
    
    return repo_info, evaluation, deep_analysis


def extract_readme_summary(readme_content: str, max_length: int = 2000) -> str:
    """
    从 README 中提取项目介绍摘要
    
    策略：
    1. 提取标题后的第一段介绍
    2. 提取 Features/功能/What is 部分
    3. 限制总长度
    """
    if not readme_content:
        return ""
    
    lines = readme_content.split("\n")
    summary_parts = []
    
    intro_lines = []
    features_lines = []
    what_is_lines = []
    
    in_intro = False
    in_features = False
    in_what_is = False
    skip_badges = True  # 跳过开头的徽章区域
    
    for i, line in enumerate(lines):
        stripped = line.strip()
        
        # 跳过空行
        if not stripped:
            if in_intro and intro_lines:
                in_intro = False  # 遇到空行结束介绍段落
            continue
        
        # 跳过徽章行和 HTML 标签
        if skip_badges:
            if any(x in stripped for x in ["![", "<img", "<a href", "<p align", "<div", "</", "badge", "shield"]):
                continue
            if stripped.startswith("<") and ">" in stripped:
                continue
        
        # 检测 What is / 项目介绍 部分
        if stripped.startswith("#") and any(kw in stripped.lower() for kw in ["what is", "what's", "介绍", "about", "overview", "简介"]):
            in_what_is = True
            in_intro = False
            in_features = False
            skip_badges = False
            continue
        
        # 检测 Features 部分
        if stripped.startswith("#") and any(kw in stripped.lower() for kw in ["feature", "功能", "特性", "highlights", "亮点", "capability", "能力"]):
            in_features = True
            in_intro = False
            in_what_is = False
            skip_badges = False
            continue
        
        # 检测其他标题（结束当前收集）
        if stripped.startswith("#"):
            if in_features and features_lines:
                in_features = False
            if in_what_is and what_is_lines:
                in_what_is = False
            # 第一个非徽章的标题后开始收集介绍
            if not in_intro and not in_features and not in_what_is and not intro_lines:
                in_intro = True
                skip_badges = False
            continue
        
        # 收集 What is 内容
        if in_what_is:
            if not stripped.startswith("["):  # 跳过纯链接行
                what_is_lines.append(stripped)
                if len(" ".join(what_is_lines)) > 600:
                    in_what_is = False
        
        # 收集 Features 内容
        if in_features:
            if stripped.startswith(("-", "*", "•", "✅", "✓", "🔥", "⭐", "📌")) or (len(stripped) > 1 and stripped[0].isdigit() and stripped[1] in ".)"):
                # 清理列表项前缀
                clean_item = stripped.lstrip("-*•✅✓🔥⭐📌0123456789.) ")
                if clean_item:
                    features_lines.append(f"- {clean_item}")
                if len(features_lines) >= 10:
                    in_features = False
            elif stripped and not stripped.startswith("#"):
                # 非列表的描述文字
                features_lines.append(stripped)
        
        # 收集介绍段落
        if in_intro and not stripped.startswith("#"):
            # 跳过纯链接行
            if stripped.startswith("[") and stripped.endswith(")"):
                continue
            # 跳过短行（可能是按钮等）
            if len(stripped) < 20 and ("[" in stripped or "<" in stripped):
                continue
            intro_lines.append(stripped)
            if len(" ".join(intro_lines)) > 500:
                in_intro = False
    
    # 组合摘要
    result = []
    
    # 优先使用 What is 内容
    if what_is_lines:
        what_is_text = " ".join(what_is_lines)
        what_is_text = " ".join(what_is_text.split())  # 清理多余空格
        if len(what_is_text) > 800:
            what_is_text = what_is_text[:800] + "..."
        result.append(what_is_text)
    elif intro_lines:
        # 使用介绍段落
        intro_text = " ".join(intro_lines)
        intro_text = " ".join(intro_text.split())
        if len(intro_text) > 800:
            intro_text = intro_text[:800] + "..."
        result.append(intro_text)
    
    # 添加特性列表
    if features_lines:
        if result:
            result.append("")
        result.append("**主要功能/特性**:")
        for feat in features_lines[:8]:
            result.append(feat)
    
    summary = "\n".join(result)
    
    # 限制总长度
    if len(summary) > max_length:
        summary = summary[:max_length] + "..."
    
    return summary


def create_full_report(
    topic: str,
    purpose: str,
    repo_names: list[str],
    verbose: bool = False
) -> tuple[str, list[dict], list[dict]]:
    """
    创建完整的研究报告
    
    Args:
        topic: 研究主题
        purpose: 研究目的
        repo_names: 仓库名列表 (owner/repo 格式)
        verbose: 是否输出详细信息
    
    Returns:
        (report_content, repos, evaluations)
    """
    repos = []
    evaluations = []
    deep_analyses = []
    
    print(f"\n📊 开始分析 {len(repo_names)} 个仓库...")
    print("-" * 50)
    
    for i, name in enumerate(repo_names, 1):
        print(f"\n[{i}/{len(repo_names)}] 分析: {name}")
        
        repo_info, evaluation, deep_analysis = analyze_and_evaluate_repo(name)
        
        if repo_info and evaluation:
            repos.append(repo_info)
            evaluations.append(evaluation)
            if deep_analysis:
                deep_analyses.append(deep_analysis)
    
    print(f"\n-" * 50)
    print(f"✓ 成功分析 {len(repos)}/{len(repo_names)} 个仓库")
    
    if not repos:
        return "# 研究报告\n\n未能成功分析任何仓库。", [], []
    
    # 比较项目
    comparison = evaluate_projects.compare_projects(evaluations)
    
    # 生成报告
    report = generate_report.generate_research_report(
        topic=topic,
        purpose=purpose,
        repos=repos,
        evaluations=evaluations,
        comparison=comparison,
        additional_analysis={"deep_analyses": deep_analyses} if deep_analyses else None
    )
    
    return report, repos, evaluations


def save_report_to_file(
    content: str,
    output_path: Path,
    verbose: bool = False
) -> bool:
    """保存报告到文件"""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")
        
        if verbose:
            print(f"\n✓ 报告已保存: {output_path}")
            print(f"  文件大小: {len(content):,} 字符")
        
        return True
    except Exception as e:
        print(f"❌ 保存失败: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="GitHub 开源项目研究报告生成工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 分析多个仓库并生成报告
  python save_report.py --topic "文档转换工具" --repos "microsoft/markitdown,pandoc/pandoc"
  
  # 指定输出文件
  python save_report.py --topic "AI 框架" --repos "langchain-ai/langchain" --output reports/ai-frameworks.md
  
  # 从 JSON 文件读取仓库列表
  python save_report.py --topic "办公工具" --repos-file repos.json
        """
    )
    
    parser.add_argument(
        "--topic", "-t",
        required=True,
        help="研究主题"
    )
    
    parser.add_argument(
        "--purpose", "-p",
        default="评估项目的应用价值和集成可行性",
        help="研究目的 (默认: 评估项目的应用价值和集成可行性)"
    )
    
    parser.add_argument(
        "--repos", "-r",
        help="仓库列表，逗号分隔 (格式: owner/repo)"
    )
    
    parser.add_argument(
        "--repos-file", "-f",
        help="从 JSON 文件读取仓库列表"
    )
    
    parser.add_argument(
        "--output", "-o",
        help="输出文件路径 (默认: reports/YYYY-MM-DD-topic.md)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="输出详细信息"
    )
    
    parser.add_argument(
        "--json-output",
        help="同时输出 JSON 格式的分析数据"
    )
    
    args = parser.parse_args()
    
    # 获取仓库列表
    repo_names = []
    
    if args.repos:
        repo_names = [r.strip() for r in args.repos.split(",") if r.strip()]
    
    if args.repos_file:
        try:
            with open(args.repos_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    repo_names.extend(data)
                elif isinstance(data, dict) and "repos" in data:
                    repo_names.extend(data["repos"])
        except Exception as e:
            print(f"❌ 读取仓库文件失败: {e}")
            sys.exit(1)
    
    if not repo_names:
        print("❌ 未指定仓库。请使用 --repos 或 --repos-file 参数。")
        parser.print_help()
        sys.exit(1)
    
    # 验证仓库名格式
    valid_repos = []
    for name in repo_names:
        if "/" in name:
            valid_repos.append(name)
        else:
            print(f"⚠️ 跳过无效仓库名: {name} (应为 owner/repo 格式)")
    
    if not valid_repos:
        print("❌ 没有有效的仓库名")
        sys.exit(1)
    
    # 确定输出路径
    base_path = Path(__file__).parent.parent
    
    if args.output:
        output_path = Path(args.output)
        if not output_path.is_absolute():
            output_path = base_path / output_path
    else:
        reports_dir = ensure_reports_dir(base_path)
        filename = generate_filename(args.topic)
        output_path = reports_dir / filename
    
    # 生成报告
    print(f"\n{'=' * 60}")
    print(f"📝 GitHub 开源项目研究报告生成")
    print(f"{'=' * 60}")
    print(f"主题: {args.topic}")
    print(f"目的: {args.purpose}")
    print(f"仓库数量: {len(valid_repos)}")
    print(f"输出路径: {output_path}")
    
    report_content, repos, evaluations = create_full_report(
        topic=args.topic,
        purpose=args.purpose,
        repo_names=valid_repos,
        verbose=args.verbose
    )
    
    # 保存 Markdown 报告
    if save_report_to_file(report_content, output_path, verbose=True):
        print(f"\n{'=' * 60}")
        print(f"✅ 报告生成成功!")
        print(f"📄 文件路径: {output_path}")
        print(f"{'=' * 60}")
    else:
        sys.exit(1)
    
    # 可选: 保存 JSON 数据
    if args.json_output:
        json_path = Path(args.json_output)
        if not json_path.is_absolute():
            json_path = base_path / json_path
        
        json_data = {
            "topic": args.topic,
            "purpose": args.purpose,
            "generated_at": datetime.now().isoformat(),
            "repos": repos,
            "evaluations": evaluations,
        }
        
        try:
            json_path.write_text(
                json.dumps(json_data, indent=2, ensure_ascii=False),
                encoding="utf-8"
            )
            print(f"📊 JSON 数据: {json_path}")
        except Exception as e:
            print(f"⚠️ JSON 保存失败: {e}")
    
    # 输出摘要
    if evaluations:
        print(f"\n📊 评估摘要:")
        sorted_evals = sorted(evaluations, key=lambda x: x["scores"]["total"], reverse=True)
        for ev in sorted_evals[:5]:
            score = ev["scores"]["total"]
            rec = ev["recommendation"]
            name = ev["full_name"]
            print(f"  • {name}: {score:.1f} 分 - {rec}")


if __name__ == "__main__":
    main()
