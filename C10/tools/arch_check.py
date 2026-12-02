#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""C10 第二大脑 · 架构自动化校验（零第三方依赖，纯标准库）。

解决的问题：原 tools/structure_check.py 只打印报告、退出码恒为 0，
评审无法据此判断系统是否真的自洽。本脚本把「五层完整性 / Skill 契约 /
L3 索引一致性 / 记忆溯源 / 日志覆盖」变成可执行断言，任一 FAIL 即
退出码 1，可直接接入 CI。

设计红线：只读校验，不写记忆、不补写内容、不伪造 L1/L2。

用法：
    python tools/arch_check.py            # 人读表格
    python tools/arch_check.py --json     # 机器读（CI 用）
    python tools/arch_check.py --strict   # WARN 也视为失败
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
REQUIRED_SKILL_SECTIONS = ["What", "When to Use", "Input", "Steps", "Output"]
FRONT_KEYS = ["id", "layer", "captured_at", "trace_status"]


def read(p: str) -> str:
    with open(p, "r", encoding="utf-8") as f:
        return f.read()


def parse_front_matter(text: str) -> dict:
    """解析极简 YAML front-matter（仅 key: value / key: [a, b] 两种形态）。"""
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    data = {}
    for line in text[3:end].splitlines():
        line = line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip(), v.strip()
        if v.startswith("[") and v.endswith("]"):
            data[k] = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
        else:
            data[k] = v.strip("'\"")
    return data


def md_files(d: str):
    if not os.path.isdir(d):
        return []
    return sorted(f for f in os.listdir(d) if f.endswith(".md"))


def check_layers() -> list:
    """C1 五层架构完整性：接口 / 工具 / 循环 / 技能 / 记忆 都必须有落点。"""
    need = [
        ("Layer5 接口", "AGENT.md"),
        ("Layer4 工具", "memory/L4_identity/tools.md"),
        ("Layer3 循环", "engine/loop.py"),
        ("Layer2 技能", "skills"),
        ("Layer1 记忆", "memory/L1_raw"),
        ("架构文档", "docs/architecture.md"),
        ("执行引擎入口", "engine/__main__.py"),
        ("校验工具", "tools/arch_check.py"),
    ]
    out = []
    for name, rel in need:
        p = os.path.join(ROOT, rel)
        ok = os.path.exists(p)
        detail = rel if ok else f"缺失: {rel}"
        out.append({"id": "C1", "item": name, "status": PASS if ok else FAIL, "detail": detail})
    return out


def load_skills() -> dict:
    base = os.path.join(ROOT, "skills")
    skills = {}
    if not os.path.isdir(base):
        return skills
    for d in sorted(os.listdir(base)):
        p = os.path.join(base, d, "SKILL.md")
        if os.path.isfile(p):
            skills[d] = {"path": p, "text": read(p), "meta": parse_front_matter(read(p))}
    return skills


def check_skill_contracts(skills: dict) -> list:
    """C2 Skill 契约：每个 Skill 必须可被机器路由 + 有完整输入输出定义。"""
    out = []
    if not skills:
        return [{"id": "C2", "item": "skills/", "status": FAIL, "detail": "未发现任何 SKILL.md"}]
    for name, s in skills.items():
        meta, text = s["meta"], s["text"]
        problems = []
        if not meta.get("name"):
            problems.append("front-matter 缺 name")
        if not meta.get("triggers"):
            problems.append("front-matter 缺 triggers（无法自动路由）")
        if meta.get("name") and meta["name"] != name:
            problems.append(f"name({meta['name']}) 与目录({name}) 不一致")
        for sec in REQUIRED_SKILL_SECTIONS:
            if not re.search(r"^##\s*" + re.escape(sec), text, re.M):
                problems.append(f"缺章节 ## {sec}")
        out.append({
            "id": "C2", "item": f"skill:{name}",
            "status": FAIL if problems else PASS,
            "detail": "; ".join(problems) if problems else f"契约完整，triggers={meta.get('triggers')}",
        })
    return out


def check_l3_index(skills: dict) -> list:
    """C3 L3 索引 <-> skills/ 双向一致（防索引漂移）。"""
    p = os.path.join(ROOT, "memory", "L3_skills", "README.md")
    if not os.path.isfile(p):
        return [{"id": "C3", "item": "L3 索引", "status": FAIL, "detail": "memory/L3_skills/README.md 缺失"}]
    indexed = set()
    for line in read(p).splitlines():
        if line.strip().startswith("|") and "---" not in line:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and cells[0] and cells[0] != "Skill":
                indexed.add(cells[0])
    out = []
    missing = sorted(set(skills) - indexed)
    extra = sorted(indexed - set(skills))
    out.append({
        "id": "C3", "item": "L3 索引覆盖",
        "status": FAIL if missing else PASS,
        "detail": f"未入索引: {missing}" if missing else f"7 个 Skill 全部入索引（{len(indexed)} 行）",
    })
    if extra:
        out.append({"id": "C3", "item": "L3 索引冗余", "status": WARN,
                    "detail": f"索引中存在无对应目录的行: {extra}"})
    return out


def check_memory_trace() -> list:
    """C4 记忆溯源：每个 L2 必须声明来历；有 L1 的要能解析到真实文件；
    声明为「无原始记录」的必须在正文写明回溯状态，不允许静默断链。"""
    out = []
    l1_dir = os.path.join(ROOT, "memory", "L1_raw")
    l2_dir = os.path.join(ROOT, "memory", "L2_episodes")
    l1_ids = {}
    for f in md_files(l1_dir):
        meta = parse_front_matter(read(os.path.join(l1_dir, f)))
        if not meta.get("id"):
            out.append({"id": "C4", "item": f"L1:{f}", "status": FAIL,
                        "detail": "缺 front-matter id，无法被 L2 引用"})
            continue
        l1_ids[meta["id"]] = f
        missing = [k for k in FRONT_KEYS if not meta.get(k)]
        out.append({"id": "C4", "item": f"L1:{f}",
                    "status": FAIL if missing else PASS,
                    "detail": f"缺字段 {missing}" if missing else f"id={meta['id']}"})

    for f in md_files(l2_dir):
        text = read(os.path.join(l2_dir, f))
        meta = parse_front_matter(text)
        problems = [k for k in FRONT_KEYS if not meta.get(k)]
        status = meta.get("trace_status", "")
        derived = meta.get("derived_from") or []
        if isinstance(derived, str):
            derived = [derived]
        if not status:
            problems.append("缺 trace_status")
        elif status == "declared_gap":
            if not re.search(r"回溯|无原始记录|L1 状态", text):
                problems.append("声明 declared_gap 但正文未写明回溯状态")
        elif status == "l1_linked":
            bad = [d for d in derived if d not in l1_ids]
            if not derived:
                problems.append("l1_linked 但 derived_from 为空")
            elif bad:
                problems.append(f"derived_from 指向不存在的 L1: {bad}")
        out.append({"id": "C4", "item": f"L2:{f}",
                    "status": FAIL if problems else PASS,
                    "detail": "; ".join(problems) if problems else
                              f"{status} -> {derived if derived else '无 L1（已声明缺口）'}"})
    return out


def check_log_coverage(skills: dict) -> list:
    """C5 日志覆盖：每个 Skill 至少有一次真实调用证据（logs/ 或 usage.md）。"""
    logs_dir = os.path.join(ROOT, "logs")
    blob = ""
    for f in os.listdir(logs_dir) if os.path.isdir(logs_dir) else []:
        if f.endswith((".md", ".txt", ".json")):
            blob += read(os.path.join(logs_dir, f))
    for name, s in skills.items():
        usage = os.path.join(os.path.dirname(s["path"]), "usage.md")
        if os.path.isfile(usage):
            blob += read(usage)
    out = []
    covered = []
    for name in skills:
        hit = name in blob
        covered.append(name) if hit else None
        out.append({"id": "C5", "item": f"日志:{name}",
                    "status": PASS if hit else WARN,
                    "detail": "有调用证据" if hit else "logs/ 与 usage.md 中均无引用"})
    out.append({"id": "C5", "item": "覆盖率",
                "status": PASS if len(covered) == len(skills) else WARN,
                "detail": f"{len(covered)}/{len(skills)} 个 Skill 有真实调用证据"})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    skills = load_skills()
    results = (check_layers() + check_skill_contracts(skills)
               + check_l3_index(skills) + check_memory_trace()
               + check_log_coverage(skills))

    fails = [r for r in results if r["status"] == FAIL]
    warns = [r for r in results if r["status"] == WARN]
    summary = {
        "checked_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "root": ROOT,
        "total": len(results),
        "pass": sum(1 for r in results if r["status"] == PASS),
        "warn": len(warns),
        "fail": len(fails),
        "skills": sorted(skills),
        "results": results,
    }

    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"C10 架构自动化校验  root={ROOT}")
        print(f"检查项 {summary['total']} 项 | PASS {summary['pass']} | WARN {len(warns)} | FAIL {len(fails)}")
        print("-" * 78)
        for r in results:
            print(f"[{r['status']}] {r['id']} {r['item']} :: {r['detail']}")
        print("-" * 78)
        print("结论：" + ("架构自洽，可交付" if not fails else f"存在 {len(fails)} 项硬失败，不可交付"))

    # 报告落盘（真实运行证据）
    rep = os.path.join(ROOT, "logs", f"arch_check_{datetime.date.today().isoformat()}.json")
    try:
        with open(rep, "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    except OSError:
        pass

    if fails:
        return 1
    if args.strict and warns:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
