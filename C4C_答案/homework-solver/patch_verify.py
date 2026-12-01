# -*- coding: utf-8 -*-
"""给 verify_answers.py 打 3 个补丁：结构兼容、母题继承判定、严格断言。"""
import io, sys

P = r"C:\Users\lucky\Desktop\Desktop\阮依涵_Elite20挑战交付包_2026-11-30\C4C_答案\homework-solver\scripts\verify_answers.py"
s = io.open(P, encoding="utf-8").read()

patches = []

# 1) flat() 兼容 dict 顶层结构（原先对 dict 迭代出 str，触发 AttributeError）
patches.append(("""
def flat(items):
    for it in items:""",
"""
def flat(items):
    # 兼容三种顶层结构：list / {"solutions": [...]} / {"problems": [...]}
    # 原实现对 dict 迭代会得到 str，导致 it.get(...) 抛 AttributeError，
    # 进而把正常题目误判成 UNVERIFIABLE。
    if isinstance(items, dict):
        items = items.get("solutions") or items.get("problems") or []
    for it in items:""")) 

# 2) 母题指针继承判定：全部子题实质作答时才通过
patches.append(("""    counts = {}
    for r in rows:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1""",
"""    # ── 母题指针继承判定 ─────────────────────────────────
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
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1""")) 

# 3) 严格断言：--strict 有占位符/空答即非零退出
patches.append(("""                 summary["placeholder_count"], summary["void_count"]))
    return 0""",
"""                 summary["placeholder_count"], summary["void_count"]))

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
    return 0""")) 

for i, (old, new) in enumerate(patches, 1):
    n = s.count(old)
    print("patch#%d hits=%d" % (i, n))
    if n != 1:
        sys.exit("ABORT patch#%d" % i)
    s = s.replace(old, new)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)

import ast
ast.parse(io.open(P, encoding="utf-8").read())
print("WROTE + SYNTAX OK", len(s))
