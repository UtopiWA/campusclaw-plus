"""显式、可审计的开发依赖安全例外。

例外只有同时满足以下条件才会被 `scan.py` 接受：
- 文件显式传入（`--exceptions`），不是默认静默生效；
- `approved=true`、批准人/日期、到期日、补偿措施齐全且未过期；
- npm audit 中每一个 high/critical 包都能匹配到例外列出的包和公告；
- 原始 audit JSON/失败码继续保留，输出标记“接受例外”，不写成 0 告警。
"""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import re
from typing import Any
from urllib.parse import urlparse

ADVISORY = re.compile(r"(GHSA-[a-z0-9-]+)", re.IGNORECASE)


def _date(value: Any, field: str, errors: list[str]) -> date | None:
    if not isinstance(value, str):
        errors.append(f"{field} 必须是 ISO 日期")
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        errors.append(f"{field} 必须是 ISO 日期")
        return None


def validate(document: Any, today: date | None = None) -> list[str]:
    """返回结构/批准/有效期错误；空列表表示可接受。"""
    today = today or date.today()
    errors: list[str] = []
    if not isinstance(document, dict):
        return ["例外文件必须是 JSON 对象"]
    if document.get("schemaVersion") != 1:
        errors.append("schemaVersion 必须为 1")
    if document.get("approved") is not True:
        errors.append("approved 必须为 true")
    if not str(document.get("approvedBy", "")).strip():
        errors.append("approvedBy 不能为空")
    _date(document.get("approvedAt"), "approvedAt", errors)
    expires = _date(document.get("expiresAt"), "expiresAt", errors)
    if expires is not None and expires < today:
        errors.append("例外已过期")
    controls = document.get("compensatingControls")
    if not isinstance(controls, list) or not controls or not all(
            isinstance(item, str) and item.strip() for item in controls):
        errors.append("compensatingControls 必须是非空字符串数组")
    advisories = document.get("advisories")
    if not isinstance(advisories, list) or not advisories:
        errors.append("advisories 不能为空")
    else:
        for index, advisory in enumerate(advisories):
            if not isinstance(advisory, dict):
                errors.append(f"advisories[{index}] 必须是对象")
                continue
            if not ADVISORY.fullmatch(str(advisory.get("id", ""))):
                errors.append(f"advisories[{index}].id 必须是 GHSA 编号")
            packages = advisory.get("packages")
            if not isinstance(packages, list) or not packages or not all(
                    isinstance(item, str) and item.strip() for item in packages):
                errors.append(f"advisories[{index}].packages 必须是非空字符串数组")
            severities = advisory.get("severities", ["high", "critical"])
            if not isinstance(severities, list) or not severities:
                errors.append(f"advisories[{index}].severities 必须是非空数组")
    return errors


def load(path: Path, today: date | None = None) -> dict:
    """读取并校验例外；任何问题抛出 ValueError，调用方必须非零退出。"""
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exception:
        raise ValueError("例外文件无法读取或不是合法 JSON") from exception
    problems = validate(document, today)
    if problems:
        raise ValueError("; ".join(problems))
    return document


def evaluate(audit_text: str, document: dict, today: date | None = None) -> tuple[bool, list[str], list[str]]:
    """评估 npm audit JSON。

    返回 (是否全部覆盖, 未覆盖问题, 实际应用的公告 ID)。
    只有 high/critical 需要例外；其他条目仍校验结构与严重性。
    """
    problems = validate(document, today)
    if problems:
        return False, problems, []
    try:
        audit = json.loads(audit_text)
    except json.JSONDecodeError:
        return False, ["npm audit 输出不是合法 JSON"], []
    vulnerabilities = audit.get("vulnerabilities") if isinstance(audit, dict) else None
    if isinstance(audit, dict) and audit.get("error") is not None:
        return False, ["npm audit 返回扫描错误"], []
    if not isinstance(vulnerabilities, dict):
        return False, ["npm audit JSON 缺少 vulnerabilities"], []

    exceptions = document["advisories"]
    uncovered: list[str] = []
    applied: set[str] = set()
    for package, row in vulnerabilities.items():
        if not isinstance(row, dict) or row.get("severity") not in {
                "info", "low", "moderate", "high", "critical"}:
            uncovered.append(f"{package}: 漏洞条目或严重性无效")
    if uncovered:
        return False, uncovered, []

    def sources(package: str, visiting: set[str]) -> set[str]:
        # 传播包必须沿实际 via 链回到公告；包名白名单不能替代公告核对。
        if package in visiting or package not in vulnerabilities:
            uncovered.append(f"{package}: 公告传播链循环或来源缺失")
            return set()
        row = vulnerabilities[package]
        via = row.get("via")
        if not isinstance(via, list) or not via:
            uncovered.append(f"{package}: 缺少公告来源")
            return set()
        ids: set[str] = set()
        for item in via:
            if isinstance(item, str):
                ids.update(sources(item, visiting | {package}))
            elif isinstance(item, dict):
                try:
                    url = urlparse(str(item.get("url", "")))
                except ValueError:
                    uncovered.append(f"{package}: 公告 URL 无效")
                    continue
                advisory = url.path.removeprefix("/advisories/")
                if (url.scheme != "https" or url.netloc != "github.com"
                        or not url.path.startswith("/advisories/") or not ADVISORY.fullmatch(advisory)):
                    uncovered.append(f"{package}: 无法识别的公告来源")
                else:
                    ids.add(advisory)
            else:
                uncovered.append(f"{package}: 公告来源格式无效")
        return ids

    for package, row in vulnerabilities.items():
        severity = str(row.get("severity", "")).lower()
        if severity not in {"high", "critical"}:
            continue
        matches = [
            item for item in exceptions
            if package in item.get("packages", [])
            and severity in [str(value).lower() for value in item.get("severities", ["high", "critical"])]
        ]
        if not matches:
            uncovered.append(f"{package}:{severity} 没有匹配的已批准例外")
        allowed = {item["id"].upper(): item["id"] for item in matches}
        actual = sources(package, set())
        for advisory in actual:
            if advisory.upper() not in allowed:
                uncovered.append(f"{package}:{severity} 新公告 {advisory} 未覆盖")
            else:
                applied.add(allowed[advisory.upper()])
    return not uncovered, uncovered, sorted(applied)
