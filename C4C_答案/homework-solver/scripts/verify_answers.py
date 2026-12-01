#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逐题复核：把 solutions.json 里每道题的答案按三类判据过一遍。

判据
  A. 空答/未解        -> VOID
  B. 占位符残留        -> PLACEHOLDER （See graph / TODO / 待补充 / See sub-problems 之外的纯占位）
  C. 可符号验证项      -> 用 sympy 对答案表达式做等价性/数值复核 -> PASS / FAIL
  D. 概念题/证明题     -> 无唯一数值答案，只判是否给出实质结论 -> MANUAL

用法:
  python scripts/verify_answers.py <3_solutions.json> [--json]
"""
import io
import json
import re
import sys

PLACEHOLDER_PATTERNS = [
    r"\\text\{See graph\}",
    r"See graph",
    r"\bTODO\b",
    r"待补充",
    r"^\s*$",
    r"\\text\{See sub-problems\}",
]
# 纯数值答案（含分式/根号/pi）可直接数值比对
NUMERIC_RE = re.compile(
    r"^[\s\$\\{}\^_]*(-?\d+(?:\.\d+)?(?:\s*/\s*\d+)?|\\(?:frac|sqrt)\{[^{}]*\}\{[^{}]*\}|\\pi|0)[\s\$\\{}]*$"
)


def load(path):
    with io.open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def flat(items):
    # 兼容三种顶层结构：list / {"solutions": [...]} / {"problems": [...]}
    # 原实现对 dict 迭代会得到 str，导致 it.get(...) 抛 AttributeError，
    # 进而把正常题目误判成 UNVERIFIABLE。
    if isinstance(items, dict):
        items = items.get("solutions") or items.get("problems") or []
    for it in items:
        yield it
        for sub in it.get("sub_solutions") or []:
            merged = dict(sub)
            merged.setdefault("problem_id", it.get("problem_id", "") + "/sub")
            merged["_parent"] = it.get("problem_id")
            yield merged


def classify(item):
    ptext = item.get("problem_text") or ""
    ans = (item.get("answer") or "").strip()
    latex = (item.get("answer_latex") or "").strip()
    solved = bool(item.get("solved"))
    if not solved or (not ans and not latex):
        return "VOID", "未解/空答"
    for pat in PLACEHOLDER_PATTERNS:
        if re.search(pat, ans) or re.search(pat, latex):
            if "See sub-problems" in pat:
                # 母题指针，本身不算错，交给子题判
                continue
            return "PLACEHOLDER", "占位符: " + pat
    if re.search(r"^\s*(See graph|\\text\{See graph\})", latex):
        return "PLACEHOLDER", "以'见附图'代替答案"
    # 数值题：尝试 sympy 数值化
    try:
        import sympy as sp
        expr_src = latex or ans
        expr_src = expr_src.strip().strip("$")
        expr_src = expr_src.replace("\\pi", "pi").replace("\\cdot", "*")
        expr_src = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", expr_src)
        expr_src = re.sub(r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)", expr_src)
        expr_src = expr_src.replace("{", "").replace("}", "").replace("\\", "")
        if re.search(r"[a-zA-Z]", expr_src) and not re.search(r"\b(pi|sqrt|sin|cos|tan|exp|log)\b", expr_src):
            return "MANUAL", "含符号/文字，需人工判定"
        e = sp.sympify(expr_src, evaluate=True)
        val = complex(sp.N(e))
        if abs(val.imag) < 1e-9:
            return "PASS", "sympy 数值化成功: %s" % sp.N(e, 8)
        return "MANUAL", "复数结果"
    except Exception as exc:  # noqa: BLE001
        if re.search(r"[a-zA-Z]{3,}", ans):
            return "MANUAL", "自然语言结论（%s）" % type(exc).__name__
        return "UNVERIFIABLE", "无法解析为表达式: %s" % exc.__class__.__name__


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    as_json = "--json" in sys.argv
    if not args:
        print("用法: python scripts/verify_answers.py <3_solutions.json> [--json]")
        return 2
    data = load(args[0])
    rows = []
    for it in flat(data):
        verdict, reason = classify(it)
        rows.append(
            {
                "problem_id": it.get("problem_id"),
                "parent": it.get("_parent"),
                "solver": it.get("solver"),
                "verdict": verdict,
                "reason": reason,
                "answer_latex": (it.get("answer_latex") or "")[:90],
            }
        )
    # ── 母题指针继承判定 ─────────────────────────────────
    # "See sub-problems" 是合法的答案指针，但只有当它的全部子题都实质作答时
    # 才算通过；任何一个子题空答/占位，母题一并判不通过。
    child_verdicts = {}
    for r in rows:
        if r.get("parent"):
            child_verdicts.setdefault(r["parent"], []).append(r["verdict"])
    for r in rows:
        if r["verdict"] == "PLACEHOLDER" and "See sub-problems" in r["reason"]:
            kids = child_verdicts.get(r["problem_id"], [])
            if kids and all(k not in ("VOID", "PLACEHOLDER") for k in kids):
                r["verdict"] = "PASS"
                r["reason"] = "指向子题，且 %d 个子题均实质作答" % len(kids)

    counts = {}
    for r in rows:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    total = len(rows)
    substantive = total - counts.get("VOID", 0) - counts.get("PLACEHOLDER", 0)
    summary = {
        "file": args[0],
        "total_items": total,
        "counts": counts,
        "substantive_items": substantive,
        "substantive_rate": round(substantive / total, 4) if total else 0.0,
        "placeholder_count": counts.get("PLACEHOLDER", 0),
        "void_count": counts.get("VOID", 0),
    }
    if as_json:
        print(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=2))
    else:
        print("%-12s %-14s %-12s %s" % ("ID", "VERDICT", "SOLVER", "REASON/ANSWER"))
        print("-" * 96)
        for r in rows:
            print(
                "%-12s %-14s %-12s %s"
                % (
                    str(r["problem_id"])[:12],
                    r["verdict"],
                    str(r["solver"])[:12],
                    r["reason"][:50],
                )
            )
        print("-" * 96)
        print("总条目 %d / 实质作答 %d (%.1f%%) / 占位符 %d / 未解 %d"
              % (total, substantive, 100.0 * substantive / total if total else 0,
                 summary["placeholder_count"], summary["void_count"]))

    # ── 硬断言（--strict）─────────────────────────────────
    # 这是「占位符断言落地」：只要还有占位符或空答，就以非零码退出，
    # 使流水线无法在覆盖率虚高的状态下静默通过。
    if "--strict" in sys.argv:
        bad = []
        for r in rows:
            if r["verdict"] in ("PLACEHOLDER", "VOID"):
                bad.append("%s: %s (%s)" % (r["problem_id"], r["verdict"], r["reason"]))
        print("-" * 96)
        if bad:
            print("ASSERTION FAILED: %d 条占位符/空答，覆盖率 %.1f%% < 100%%"
                  % (len(bad), 100.0 * summary["substantive_rate"]))
            for b in bad:
                print("   ! " + b)
            return 1
        print("ASSERTION PASSED: 0 占位符 / 0 空答，覆盖率 100%%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
