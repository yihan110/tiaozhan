# -*- coding: utf-8 -*-
"""诊断 P4 子题为什么仍然解析失败：打印原文并逐条试正则。"""
import io
import json
import re
import sys

sys.path.insert(0, "scripts")

d = json.load(io.open("test_cases/test1_output_v3/2_parsed.json", encoding="utf-8"))
probs = d if isinstance(d, list) else (d.get("problems") or d.get("parsed") or [])
print("2_parsed top type:", type(d).__name__, "count:", len(probs))

target = None
for p in probs:
    pid = p.get("id") or p.get("problem_id")
    if pid == "P4":
        target = p
if target is None:
    print("P4 not found; ids =", [p.get("id") or p.get("problem_id") for p in probs])
    sys.exit(0)

print("\nPARENT TEXT:\n", target.get("text"))
subs = target.get("sub_problems") or []
for s in subs:
    print("\nSUB", s.get("id") or s.get("problem_id"), ":", repr(s.get("text")))

import solve  # noqa: E402

print("\n_NUM_TOKEN =", solve._NUM_TOKEN)
NUM = solve._NUM_TOKEN
pat_c = re.compile(r"within\s+\$?\\?delta\$?\s+of\s+" + NUM + r".*?within\s+" + NUM + r"\s+of\s+" + NUM)
pat_a = re.compile(r"f\(x\).*?within\s+" + NUM + r"\s+of\s+" + NUM)
for s in subs:
    t = (s.get("text") or "").lower()
    print("\n--", s.get("id") or s.get("problem_id"))
    print("   (b/c) delta-pattern groups:", pat_c.findall(t))
    print("   (a)   f(x)-pattern groups :", pat_a.findall(t))
    print("   _solve_ed_computation_sub ->", solve._solve_ed_computation_sub(s, None, None).get("reason"))
