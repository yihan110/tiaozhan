# -*- coding: utf-8 -*-
"""定位 v3 残留空答：原题文本 + solutions 条目 + 子题答案。"""
import io, json, re

B = r"C:\Users\lucky\Desktop\Desktop\阮依涵_Elite20挑战交付包_2026-11-30\C4C_答案\homework-solver"

def show_problem(md, keys):
    t = io.open(B + r"\test_cases\%s" % md, encoding="utf-8").read()
    for k in keys:
        m = re.search(r"(?ms)^#+\s*" + k + r".*?(?=^#+\s|\Z)", t)
        print("=" * 24, md, k)
        print((m.group(0) if m else "NOT FOUND")[:560])

def show_sol(js, keys):
    j = json.load(io.open(B + r"\test_cases\%s" % js, encoding="utf-8"))
    if isinstance(j, dict):
        items = j.get("solutions") or j.get("problems") or []
    else:
        items = j
    for it in items:
        if not isinstance(it, dict):
            continue
        if it.get("problem_id") in keys:
            print("-" * 12, js, it.get("problem_id"), "solved=", it.get("solved"))
            print("   ans=", repr(it.get("answer_latex"))[:220])
            for s in (it.get("sub_solutions") or []):
                print("   sub", s.get("label"), repr(s.get("answer_latex"))[:140])

show_problem("test2_limits.md", ["AP3", "AP1"])
show_problem("test1_tangent_epsilon_delta.md", ["P4"])
show_sol("test2_output_v3/3_solutions.json", {"AP3", "AP1"})
show_sol("test1_output_v3/3_solutions.json", {"P4"})
