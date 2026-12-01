# -*- coding: utf-8 -*-
"""定位 AP3：3_solutions.json 的条目键是 problem_id，不是 id。"""
import io
import json

p2 = "test_cases/test2_output_v3/2_parsed.json"
p3 = "test_cases/test2_output_v3/3_solutions.json"

parsed = json.load(io.open(p2, encoding="utf-8"))
sols = json.load(io.open(p3, encoding="utf-8"))
parsed = parsed if isinstance(parsed, list) else parsed.get("problems", [])
sols = sols if isinstance(sols, list) else sols.get("problems", [])

pid = None
for p in parsed:
    if (p.get("id") or p.get("problem_id")) == "AP3":
        pid = p.get("id") or p.get("problem_id")
        print("[2_parsed] 子题顺序：")
        for s in p.get("sub_problems", []) or []:
            print(f"   {s.get('id')}: {(s.get('text') or '')[:95]}")

for s in sols:
    if (s.get("problem_id") or s.get("id")) == pid:
        print("\n[3_solutions] solver =", s.get("solver"), "| parent answer =", repr(s.get("answer_latex")))
        print("[3_solutions] 子答案顺序：")
        for sub in s.get("sub_solutions", []) or []:
            print(f"   {sub.get('id')}: solved={sub.get('solved')} ans={sub.get('answer_latex')!r}")
            print(f"      题面={(sub.get('text') or '')[:90]}")
