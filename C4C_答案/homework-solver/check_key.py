# -*- coding: utf-8 -*-
"""核验关键题目的答案正确性（不只看非空）：P4 ε-δ、Q1 极限反例、AP3 内接多边形。"""
import io
import json
import re


def load(path):
    return json.load(io.open(path, encoding="utf-8"))


TARGETS = {"test1_output_v3": ["P4", "Q1", "AP1"], "test2_output_v3": ["AP3", "AP1"]}

for d, ids in TARGETS.items():
    probs = load(f"test_cases/{d}/3_solutions.json")
    print("\n" + "=" * 78)
    print("DIR", d)
    for pid in ids:
        p = next((q for q in probs if q.get("problem_id") == pid), None)
        if not p:
            print(f"  [{pid}] 未找到")
            continue
        print(f"\n[{pid}] solved={p.get('solved')} solver={p.get('solver')}")
        print("  Q:", re.sub(r"\s+", " ", p.get("problem_text", ""))[:150])
        print("  A:", p.get("answer_latex"))
        for s in p.get("sub_solutions", []) or []:
            print(f"   - {s.get('problem_id')}: solved={s.get('solved')} | {s.get('answer_latex')}")
            if s.get("reason"):
                print(f"     reason={s.get('reason')}")
            for st in (s.get("steps") or [])[:3]:
                print(f"     · {st}")
