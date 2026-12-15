#!/usr/bin/env python3
"""
GitHub API 远程分析模块

通过 GitHub REST API 远程分析仓库，无需 clone。
支持获取文件树、文件内容、提交历史等，实现深度代码分析。

MIT License
"""

import os
import re
import json
import base64
from typing import Any, Optional
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


# GitHub API 配置
GITHUB_API_BASE = "https://api.github.com"
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")


def _make_request(url: str, headers: Optional[dict] = None) -> dict | list | str | None:
    """发送 GitHub API 请求"""
    default_headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "GitHub-Research-Skill/1.0",
    }
    
    if GITHUB_TOKEN:
        default_headers["Authorization"] = f"token {GITHUB_TOKEN}"
    
    if headers:
        default_headers.update(headers)
    
    try:
        req = Request(url, headers=default_headers)
        with urlopen(req, timeout=30) as response:
            content_type = response.headers.get("Content-Type", "")
            data = response.read().decode("utf-8")
            
            if "application/json" in content_type:
                return json.loads(data)
            return data
    except HTTPError as e:
        if e.code == 404:
            return None
        elif e.code == 403:
            # Rate limit or permission issue
            print(f"GitHub API 限制: {e.reason}")
            return None
        raise
    except URLError as e:
        print(f"网络错误: {e.reason}")
        return None
    except Exception as e:
        # 捕获网络不完整读取等错误
        print(f"请求错误: {type(e).__name__}: {e}")
        return None


def get_repository_info(owner: str, repo: str) -> Optional[dict[str, Any]]:
    """获取仓库基本信息"""
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}"
    return _make_request(url)


def get_file_tree(owner: str, repo: str, branch: str = "main", recursive: bool = True) -> Optional[list[dict]]:
    """
    获取仓库文件树
    
    Args:
        owner: 仓库所有者
        repo: 仓库名
        branch: 分支名 (默认 main)
        recursive: 是否递归获取
    
    Returns:
        文件树列表，每项包含 path, type (blob/tree), size
    """
    # 先尝试 main，再尝试 master
    for try_branch in [branch, "master"] if branch == "main" else [branch]:
        url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/trees/{try_branch}"
        if recursive:
            url += "?recursive=1"
        
        result = _make_request(url)
        if result and "tree" in result:
            return result["tree"]
    
    return None


def get_file_content(owner: str, repo: str, path: str, ref: str = "main") -> Optional[str]:
    """
    获取单个文件内容
    
    Args:
        owner: 仓库所有者
        repo: 仓库名
        path: 文件路径
        ref: 分支或 commit SHA
    
    Returns:
        文件内容 (UTF-8 文本)
    """
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contents/{path}?ref={ref}"
    result = _make_request(url)
    
    if not result:
        return None
    
    # 检查是否是文件
    if isinstance(result, dict) and result.get("type") == "file":
        encoding = result.get("encoding", "")
        content = result.get("content", "")
        
        if encoding == "base64" and content:
            try:
                return base64.b64decode(content).decode("utf-8")
            except (UnicodeDecodeError, ValueError):
                return None
    
    return None


def get_commits(
    owner: str, 
    repo: str, 
    path: Optional[str] = None,
    since: Optional[str] = None,
    per_page: int = 30
) -> Optional[list[dict]]:
    """
    获取提交历史
    
    Args:
        owner: 仓库所有者
        repo: 仓库名
        path: 限定文件路径 (可选)
        since: 起始时间 ISO 8601 格式 (可选)
        per_page: 每页数量
    
    Returns:
        提交列表
    """
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/commits?per_page={per_page}"
    
    if path:
        url += f"&path={path}"
    if since:
        url += f"&since={since}"
    
    return _make_request(url)


def get_languages(owner: str, repo: str) -> Optional[dict[str, int]]:
    """获取仓库语言统计"""
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/languages"
    return _make_request(url)


def get_contributors(owner: str, repo: str, per_page: int = 30) -> Optional[list[dict]]:
    """获取贡献者列表"""
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/contributors?per_page={per_page}"
    return _make_request(url)


def get_releases(owner: str, repo: str, per_page: int = 10) -> Optional[list[dict]]:
    """获取发布版本列表"""
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/releases?per_page={per_page}"
    return _make_request(url)


# ============== 深度分析功能 ==============

def analyze_project_structure(owner: str, repo: str) -> dict[str, Any]:
    """
    分析项目结构
    
    返回项目的目录结构、关键文件、技术栈等信息
    """
    result = {
        "directories": [],
        "key_files": [],
        "file_stats": {
            "total": 0,
            "by_extension": {},
            "by_directory": {},
        },
        "tech_indicators": {
            "languages": [],
            "frameworks": [],
            "build_tools": [],
            "package_managers": [],
            "ci_cd": [],
            "testing": [],
            "documentation": [],
        },
        "analysis_notes": [],
    }
    
    tree = get_file_tree(owner, repo)
    if not tree:
        result["analysis_notes"].append("无法获取文件树，可能是私有仓库或 API 限制")
        return result
    
    # 关键文件模式
    key_file_patterns = {
        # 配置文件
        "package.json": ("package_managers", "npm/yarn"),
        "pyproject.toml": ("package_managers", "poetry/pip"),
        "setup.py": ("package_managers", "pip"),
        "Cargo.toml": ("package_managers", "cargo"),
        "go.mod": ("package_managers", "go modules"),
        "pom.xml": ("build_tools", "maven"),
        "build.gradle": ("build_tools", "gradle"),
        "Makefile": ("build_tools", "make"),
        "CMakeLists.txt": ("build_tools", "cmake"),
        
        # CI/CD
        ".github/workflows": ("ci_cd", "GitHub Actions"),
        ".gitlab-ci.yml": ("ci_cd", "GitLab CI"),
        "Jenkinsfile": ("ci_cd", "Jenkins"),
        ".travis.yml": ("ci_cd", "Travis CI"),
        ".circleci": ("ci_cd", "CircleCI"),
        
        # 容器化
        "Dockerfile": ("frameworks", "Docker"),
        "docker-compose.yml": ("frameworks", "Docker Compose"),
        "docker-compose.yaml": ("frameworks", "Docker Compose"),
        "kubernetes": ("frameworks", "Kubernetes"),
        "k8s": ("frameworks", "Kubernetes"),
        
        # 测试
        "jest.config": ("testing", "Jest"),
        "pytest.ini": ("testing", "pytest"),
        "test": ("testing", "has tests"),
        "tests": ("testing", "has tests"),
        "__tests__": ("testing", "has tests"),
        "spec": ("testing", "has tests"),
        
        # 文档
        "README.md": ("documentation", "README"),
        "CONTRIBUTING.md": ("documentation", "Contributing Guide"),
        "CHANGELOG.md": ("documentation", "Changelog"),
        "docs": ("documentation", "Documentation folder"),
        "API.md": ("documentation", "API docs"),
        
        # 框架特征
        "next.config": ("frameworks", "Next.js"),
        "nuxt.config": ("frameworks", "Nuxt.js"),
        "angular.json": ("frameworks", "Angular"),
        "vue.config": ("frameworks", "Vue.js"),
        "svelte.config": ("frameworks", "Svelte"),
        "app.py": ("frameworks", "Flask/Python web"),
        "manage.py": ("frameworks", "Django"),
        "main.go": ("frameworks", "Go application"),
        "index.ts": ("frameworks", "TypeScript entry"),
        "index.js": ("frameworks", "JavaScript entry"),
    }
    
    directories = set()
    
    for item in tree:
        path = item.get("path", "")
        item_type = item.get("type", "")
        size = item.get("size", 0)
        
        if item_type == "tree":
            directories.add(path)
            # 检查目录级别的关键模式
            dir_name = path.split("/")[-1]
            for pattern, (category, value) in key_file_patterns.items():
                if dir_name == pattern or path.endswith(f"/{pattern}"):
                    result["tech_indicators"][category].append(value)
        
        elif item_type == "blob":
            result["file_stats"]["total"] += 1
            
            # 统计扩展名
            if "." in path:
                ext = "." + path.rsplit(".", 1)[-1].lower()
                result["file_stats"]["by_extension"][ext] = \
                    result["file_stats"]["by_extension"].get(ext, 0) + 1
            
            # 统计目录
            if "/" in path:
                top_dir = path.split("/")[0]
                result["file_stats"]["by_directory"][top_dir] = \
                    result["file_stats"]["by_directory"].get(top_dir, 0) + 1
            
            # 检查关键文件
            file_name = path.split("/")[-1]
            for pattern, (category, value) in key_file_patterns.items():
                if file_name == pattern or file_name.startswith(pattern):
                    result["key_files"].append(path)
                    if value not in result["tech_indicators"][category]:
                        result["tech_indicators"][category].append(value)
    
    result["directories"] = sorted(list(directories))[:50]  # 限制数量
    result["key_files"] = list(set(result["key_files"]))[:30]
    
    # 去重
    for category in result["tech_indicators"]:
        result["tech_indicators"][category] = list(set(result["tech_indicators"][category]))
    
    # 推断主要语言
    languages = get_languages(owner, repo)
    if languages:
        sorted_langs = sorted(languages.items(), key=lambda x: x[1], reverse=True)
        result["tech_indicators"]["languages"] = [lang for lang, _ in sorted_langs[:5]]
    
    return result


def analyze_code_quality(owner: str, repo: str, structure: dict[str, Any]) -> dict[str, Any]:
    """
    分析代码质量指标
    
    基于文件结构和关键文件内容进行分析
    """
    result = {
        "has_tests": False,
        "has_ci": False,
        "has_docs": False,
        "has_linting": False,
        "has_types": False,
        "code_organization": "unknown",
        "estimated_complexity": "unknown",
        "quality_score": 0,
        "quality_notes": [],
    }
    
    tech = structure.get("tech_indicators", {})
    file_stats = structure.get("file_stats", {})
    key_files = structure.get("key_files", [])
    
    # 检查测试
    if tech.get("testing"):
        result["has_tests"] = True
        result["quality_score"] += 20
        result["quality_notes"].append("✓ 有测试代码")
    
    # 检查 CI/CD
    if tech.get("ci_cd"):
        result["has_ci"] = True
        result["quality_score"] += 15
        result["quality_notes"].append(f"✓ 有 CI/CD ({', '.join(tech['ci_cd'])})")
    
    # 检查文档
    if tech.get("documentation"):
        result["has_docs"] = True
        doc_count = len(tech["documentation"])
        result["quality_score"] += min(15, doc_count * 5)
        result["quality_notes"].append(f"✓ 有文档 ({', '.join(tech['documentation'][:3])})")
    
    # 检查类型支持
    ext_stats = file_stats.get("by_extension", {})
    if ext_stats.get(".ts", 0) > 0 or ext_stats.get(".tsx", 0) > 0:
        result["has_types"] = True
        result["quality_score"] += 10
        result["quality_notes"].append("✓ 使用 TypeScript")
    
    # 检查 Python 类型提示 (通过 py.typed 或 mypy.ini)
    for kf in key_files:
        if "mypy.ini" in kf or "py.typed" in kf:
            result["has_types"] = True
            result["quality_score"] += 10
            result["quality_notes"].append("✓ 有 Python 类型提示")
            break
    
    # 检查代码风格工具
    lint_files = [".eslintrc", ".prettierrc", ".flake8", "pylintrc", ".rubocop", "biome.json"]
    for kf in key_files:
        for lf in lint_files:
            if lf in kf:
                result["has_linting"] = True
                result["quality_score"] += 10
                result["quality_notes"].append("✓ 有代码风格检查")
                break
        if result["has_linting"]:
            break
    
    # 评估代码组织
    total_files = file_stats.get("total", 0)
    dir_stats = file_stats.get("by_directory", {})
    
    if total_files < 10:
        result["code_organization"] = "simple"
        result["estimated_complexity"] = "low"
    elif total_files < 50:
        result["code_organization"] = "moderate"
        result["estimated_complexity"] = "medium"
    elif total_files < 200:
        result["code_organization"] = "structured"
        result["estimated_complexity"] = "medium-high"
    else:
        result["code_organization"] = "complex"
        result["estimated_complexity"] = "high"
    
    # 检查常见的良好实践目录结构
    good_dirs = ["src", "lib", "pkg", "internal", "cmd", "app"]
    if any(d in dir_stats for d in good_dirs):
        result["quality_score"] += 10
        result["quality_notes"].append("✓ 有良好的目录结构")
    
    # 确保分数在 0-100 范围内
    result["quality_score"] = min(100, result["quality_score"])
    
    return result


def analyze_maintenance_status(owner: str, repo: str) -> dict[str, Any]:
    """分析项目维护状态"""
    result = {
        "last_commit_date": None,
        "commit_frequency": "unknown",
        "active_contributors": 0,
        "has_recent_releases": False,
        "latest_release": None,
        "maintenance_score": 0,
        "maintenance_notes": [],
    }
    
    # 获取最近提交
    commits = get_commits(owner, repo, per_page=30)
    if commits and isinstance(commits, list) and len(commits) > 0:
        # 最近提交日期
        last_commit = commits[0]
        commit_date_str = last_commit.get("commit", {}).get("committer", {}).get("date")
        if commit_date_str:
            result["last_commit_date"] = commit_date_str[:10]
            
            # 计算天数
            try:
                commit_date = datetime.fromisoformat(commit_date_str.replace("Z", "+00:00"))
                days_ago = (datetime.now(timezone.utc) - commit_date).days
                
                if days_ago <= 7:
                    result["commit_frequency"] = "very active"
                    result["maintenance_score"] += 30
                    result["maintenance_notes"].append("✓ 一周内有提交")
                elif days_ago <= 30:
                    result["commit_frequency"] = "active"
                    result["maintenance_score"] += 25
                    result["maintenance_notes"].append("✓ 一月内有提交")
                elif days_ago <= 90:
                    result["commit_frequency"] = "moderate"
                    result["maintenance_score"] += 15
                    result["maintenance_notes"].append("△ 三个月内有提交")
                elif days_ago <= 365:
                    result["commit_frequency"] = "low"
                    result["maintenance_score"] += 5
                    result["maintenance_notes"].append("⚠ 超过三个月未提交")
                else:
                    result["commit_frequency"] = "inactive"
                    result["maintenance_notes"].append("⚠ 超过一年未提交")
            except ValueError:
                pass
        
        # 统计贡献者
        unique_authors = set()
        for commit in commits:
            author = commit.get("author")
            if author:
                unique_authors.add(author.get("login", ""))
        result["active_contributors"] = len(unique_authors)
        
        if result["active_contributors"] >= 5:
            result["maintenance_score"] += 20
            result["maintenance_notes"].append(f"✓ 有 {result['active_contributors']} 位活跃贡献者")
        elif result["active_contributors"] >= 2:
            result["maintenance_score"] += 10
            result["maintenance_notes"].append(f"△ 有 {result['active_contributors']} 位贡献者")
    
    # 获取发布版本
    releases = get_releases(owner, repo, per_page=5)
    if releases and isinstance(releases, list) and len(releases) > 0:
        latest = releases[0]
        result["latest_release"] = latest.get("tag_name")
        
        pub_date_str = latest.get("published_at")
        if pub_date_str:
            try:
                pub_date = datetime.fromisoformat(pub_date_str.replace("Z", "+00:00"))
                days_ago = (datetime.now(timezone.utc) - pub_date).days
                
                if days_ago <= 180:
                    result["has_recent_releases"] = True
                    result["maintenance_score"] += 20
                    result["maintenance_notes"].append(f"✓ 有近期发布 ({result['latest_release']})")
            except ValueError:
                pass
    
    # 确保分数在 0-100 范围内
    result["maintenance_score"] = min(100, result["maintenance_score"])
    
    return result


def analyze_documentation(owner: str, repo: str, structure: dict[str, Any]) -> dict[str, Any]:
    """分析文档质量"""
    result = {
        "has_readme": False,
        "readme_quality": "unknown",
        "readme_sections": [],
        "has_api_docs": False,
        "has_examples": False,
        "has_changelog": False,
        "has_contributing": False,
        "documentation_score": 0,
        "documentation_notes": [],
    }
    
    key_files = structure.get("key_files", [])
    
    # 检查 README
    readme_content = get_file_content(owner, repo, "README.md")
    if not readme_content:
        readme_content = get_file_content(owner, repo, "readme.md")
    
    if readme_content:
        result["has_readme"] = True
        result["documentation_score"] += 20
        
        readme_lower = readme_content.lower()
        
        # 检查 README 章节
        section_patterns = {
            "installation": ["install", "getting started", "quick start", "setup"],
            "usage": ["usage", "how to use", "example"],
            "api": ["api", "reference", "methods", "functions"],
            "configuration": ["config", "configuration", "options", "settings"],
            "contributing": ["contribut", "development"],
            "license": ["license"],
        }
        
        for section, patterns in section_patterns.items():
            if any(p in readme_lower for p in patterns):
                result["readme_sections"].append(section)
        
        # 评估 README 质量
        section_count = len(result["readme_sections"])
        readme_length = len(readme_content)
        
        if section_count >= 4 and readme_length >= 2000:
            result["readme_quality"] = "excellent"
            result["documentation_score"] += 30
            result["documentation_notes"].append("✓ README 非常完善")
        elif section_count >= 3 and readme_length >= 1000:
            result["readme_quality"] = "good"
            result["documentation_score"] += 20
            result["documentation_notes"].append("✓ README 较为完善")
        elif section_count >= 2:
            result["readme_quality"] = "basic"
            result["documentation_score"] += 10
            result["documentation_notes"].append("△ README 有基本信息")
        else:
            result["readme_quality"] = "minimal"
            result["documentation_notes"].append("⚠ README 信息不足")
    else:
        result["documentation_notes"].append("⚠ 没有 README")
    
    # 检查其他文档
    tech = structure.get("tech_indicators", {})
    docs = tech.get("documentation", [])
    
    if "Changelog" in docs:
        result["has_changelog"] = True
        result["documentation_score"] += 10
    
    if "Contributing Guide" in docs:
        result["has_contributing"] = True
        result["documentation_score"] += 10
    
    if "API docs" in docs or "Documentation folder" in docs:
        result["has_api_docs"] = True
        result["documentation_score"] += 15
    
    # 检查示例
    dir_stats = structure.get("file_stats", {}).get("by_directory", {})
    if any(d in dir_stats for d in ["examples", "example", "samples", "demo"]):
        result["has_examples"] = True
        result["documentation_score"] += 15
        result["documentation_notes"].append("✓ 有示例代码")
    
    # 确保分数在 0-100 范围内
    result["documentation_score"] = min(100, result["documentation_score"])
    
    return result


def perform_deep_analysis(owner: str, repo: str) -> dict[str, Any]:
    """
    执行完整的深度分析
    
    整合所有分析维度，返回综合分析结果
    """
    result = {
        "full_name": f"{owner}/{repo}",
        "analysis_time": datetime.now(timezone.utc).isoformat(),
        "structure": {},
        "code_quality": {},
        "maintenance": {},
        "documentation": {},
        "overall_score": 0,
        "analysis_summary": [],
        "warnings": [],
        "recommendations": [],
    }
    
    # 1. 分析项目结构
    structure = analyze_project_structure(owner, repo)
    result["structure"] = structure
    
    if not structure.get("file_stats", {}).get("total"):
        result["warnings"].append("无法获取仓库文件信息，分析可能不完整")
        return result
    
    # 2. 分析代码质量
    code_quality = analyze_code_quality(owner, repo, structure)
    result["code_quality"] = code_quality
    
    # 3. 分析维护状态
    maintenance = analyze_maintenance_status(owner, repo)
    result["maintenance"] = maintenance
    
    # 4. 分析文档
    documentation = analyze_documentation(owner, repo, structure)
    result["documentation"] = documentation
    
    # 5. 计算综合评分
    scores = {
        "code_quality": code_quality.get("quality_score", 0),
        "maintenance": maintenance.get("maintenance_score", 0),
        "documentation": documentation.get("documentation_score", 0),
    }
    
    # 加权平均
    weights = {"code_quality": 0.35, "maintenance": 0.35, "documentation": 0.30}
    result["overall_score"] = sum(scores[k] * weights[k] for k in weights)
    
    # 6. 生成分析摘要
    tech = structure.get("tech_indicators", {})
    
    if tech.get("languages"):
        result["analysis_summary"].append(f"主要语言: {', '.join(tech['languages'][:3])}")
    
    if tech.get("frameworks"):
        result["analysis_summary"].append(f"框架/工具: {', '.join(tech['frameworks'][:3])}")
    
    if maintenance.get("commit_frequency"):
        result["analysis_summary"].append(f"活跃度: {maintenance['commit_frequency']}")
    
    if documentation.get("readme_quality"):
        result["analysis_summary"].append(f"文档质量: {documentation['readme_quality']}")
    
    # 7. 生成建议
    if not code_quality.get("has_tests"):
        result["recommendations"].append("建议: 添加测试代码以提高可靠性")
    
    if not code_quality.get("has_ci"):
        result["recommendations"].append("建议: 添加 CI/CD 以自动化质量检查")
    
    if documentation.get("readme_quality") in ["minimal", "unknown"]:
        result["recommendations"].append("建议: 完善 README 文档")
    
    if maintenance.get("commit_frequency") in ["low", "inactive"]:
        result["warnings"].append("⚠ 项目维护活跃度较低")
    
    return result


# ============== 便捷函数 ==============

def quick_analyze(full_name: str) -> dict[str, Any]:
    """
    快速分析一个仓库
    
    Args:
        full_name: 仓库全名 (owner/repo 格式)
    
    Returns:
        深度分析结果
    """
    if "/" not in full_name:
        return {"error": f"无效的仓库名格式: {full_name}，应为 owner/repo"}
    
    owner, repo = full_name.split("/", 1)
    return perform_deep_analysis(owner, repo)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        repo_name = sys.argv[1]
    else:
        repo_name = "microsoft/markitdown"
    
    print(f"分析仓库: {repo_name}")
    print("-" * 50)
    
    result = quick_analyze(repo_name)
    print(json.dumps(result, indent=2, ensure_ascii=False))
