# -*- coding: utf-8 -*-
"""KSTAR 一步循环：K(检索记忆+Skill) -> 组装上下文 -> 可选 LLM 调用 -> 产出建议与待记日志。"""
from __future__ import annotations

from pathlib import Path

from . import memory_store, skill_router, llm

ROOT = Path(__file__).resolve().parent.parent


def _skill_brief(skill: dict) -> str:
    p = Path(skill["path"])
    text = p.read_text(encoding="utf-8", errors="ignore") if p.exists() else ""
    return f"### Skill: {skill['name']}\n{text[:600]}"


def run(query: str) -> dict:
    query = (query or "").strip()
    identity = memory_store.load_identity()
    mem = memory_store.search_memory(query)
    skills = skill_router.route(query)

    mem_block = "\n".join(
        f"- [{m['level']}] {m['file']}：{m['excerpt']}" for m in mem
    ) or "（未检索到相关 L1/L2 记忆）"
    skill_block = "\n\n".join(_skill_brief(s) for s in skills) or "（未命中现成 Skill，按通用原则处理）"

    system = (
        "你是阮依涵的第二大脑助手。严格遵守身份原则：务实落地、保真不编造、去 AI 味、"
        "高压场景要硬要短、学习类可视化。只基于下方身份、记忆与 Skill 给建议，"
        "不要编造经历、分数或数据。\n\n"
        f"## 身份（L4 Identity）\n{identity}\n\n"
        f"## 命中的 Skill\n{skill_block}"
    )
    user = (
        f"## 当前场景\n{query}\n\n"
        f"## 检索到的相关记忆（K 阶段）\n{mem_block}\n\n"
        "请按 KSTAR 给出：Situation / Task / Action Plan（选哪些 Skill、预期结果 R̂），"
        "以及可直接执行的下一步；最后留一行待写入 logs 的 ΔR 记录模板。"
    )

    res = llm.chat(system, user)

    return {
        "query": query,
        "memory": mem,
        "skills": [{"dir": s["dir"], "name": s["name"], "description": s["description"]} for s in skills],
        "llm": res,
        "system_prompt": system,
        "user_prompt": user,
    }
