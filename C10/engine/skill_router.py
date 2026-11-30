# -*- coding: utf-8 -*-
"""Skill 路由：按场景关键词从 skills/ 下挑选最匹配的 Skill。"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

# AGENT.md 调用规则里的场景关键词映射（与主配置保持一致）
KEYWORD_MAP: dict[str, list[str]] = {
    "notice-hardener": ["通知", "寝室", "检查", "例会", "通报", "扣分", "综测", "卫生"],
    "resume-expander": ["简历", "实践", "实习", "自我介绍", "材料", "竞选", "扩写"],
    "math-visual-tutor": ["高数", "积分", "偏导", "导数", "画图", "辅导", "解题"],
    "debug-workflow": ["报错", "调试", "排错", "bug", "异常", "编译", "配置"],
    "research-scanner": ["调研", "三下乡", "竞品", "资料", "扫描", "对接"],
    "weekly-planning": ["周计划", "排期", "社团", "计划", "日程", "安排"],
    "aar-generator": ["复盘", "总结", "AAR", "回顾", "偏差", "周复盘"],
}


def _frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("---", 3)
    meta: dict[str, str] = {}
    if end != -1:
        for line in text[3:end].splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta


def list_skills() -> list[dict]:
    out = []
    for d in sorted(SKILLS.iterdir()):
        if not d.is_dir():
            continue
        skill_md = d / "SKILL.md"
        if not skill_md.exists():
            continue
        text = skill_md.read_text(encoding="utf-8", errors="ignore")
        meta = _frontmatter(text)
        out.append({"dir": d.name, "name": meta.get("name", d.name),
                    "description": meta.get("description", ""), "path": str(skill_md)})
    return out


def route(query: str, top_n: int = 2) -> list[dict]:
    scored: list[dict] = []
    for sk in list_skills():
        kws = KEYWORD_MAP.get(sk["dir"], [])
        score = sum(1 for k in kws if k in query)
        score += sum(1 for t in [sk["description"]] if t and any(k in query for k in kws))
        if score > 0:
            scored.append({**sk, "score": score})
    scored.sort(key=lambda x: -x["score"])
    return scored[:top_n]
