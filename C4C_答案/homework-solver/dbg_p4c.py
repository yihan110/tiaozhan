# -*- coding: utf-8 -*-
"""直接调用真实函数 _solve_ed_computation_sub，并检查是否有重复定义。"""
import io
import json
import sys
import traceback

sys.path.insert(0, "scripts")
import solve  # noqa: E402
from sympy import symbols  # noqa: E402

src = io.open("scripts/solve.py", encoding="utf-8").read()
print("def _solve_ed_computation_sub 出现次数:", src.count("def _solve_ed_computation_sub"))
print("def solve_epsilon_delta_computation 出现次数:", src.count("def solve_epsilon_delta_computation"))

probs = json.load(io.open("test_cases/test1_output_v3/2_parsed.json", encoding="utf-8"))
p = [q for q in probs if (q.get("id") or q.get("problem_id")) == "P4"][0]
var, f_expr = solve.extract_function_definition(p["text"], p.get("math_expressions", []))
print("var/f_expr:", var, f_expr)

for s in p.get("sub_problems", []):
    sid = s.get("id") or s.get("problem_id")
    r = solve._solve_ed_computation_sub(s, var, f_expr)
    print("\nSUB", sid, "solved=", r.get("solved"))
    print("  answer_latex=", r.get("answer_latex"))
    print("  reason=", r.get("reason"))

print("\n== 整题入口 ==")
res = solve.solve_epsilon_delta_computation(p)
print("parent solved=", res.get("solved"), "answer=", res.get("answer_latex"))
for s in res.get("sub_solutions", []):
    print("  ", s.get("problem_id"), s.get("solved"), repr(s.get("answer_latex"))[:90], s.get("reason"))
