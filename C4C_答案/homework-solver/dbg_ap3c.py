# -*- coding: utf-8 -*-
"""用正确字段名（problem_id / problem_text）打印 AP3 子答案与题面对应关系。"""
import io
import json

p3 = "test_cases/test2_output_v3/3_solutions.json"
sols = json.load(io.open(p3, encoding="utf-8"))
sols = sols if isinstance(sols, list) else sols.get("problems", [])

for s in sols:
    if (s.get("problem_id") or s.get("id")) != "AP3":
        continue
    print("parent:", s.get("solver"))
    for sub in s.get("sub_solutions", []) or []:
        print("-" * 70)
        print("  problem_id  :", sub.get("problem_id"))
        print("  problem_text:", (sub.get("problem_text") or "")[:160])
        print("  solved      :", sub.get("solved"))
        print("  answer_latex:", sub.get("answer_latex"))
        print("  steps[0]    :", (sub.get("steps") or [""])[0][:100])
