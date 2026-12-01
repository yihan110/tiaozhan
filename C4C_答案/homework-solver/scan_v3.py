# -*- coding: utf-8 -*-
"""C4C v3 覆盖率量产：按「题目主答案 + 每个子题答案」逐条判定，输出可复核计数。"""
import io, json, re, sys

BASE = r"C:\Users\lucky\Desktop\Desktop\阮依涵_Elite20挑战交付包_2026-11-30\C4C_答案\homework-solver\test_cases"

PLACEHOLDER_PAT = [
    re.compile(r"\\text\{See graph\}"),
    re.compile(r"\\text\{See sub-problems\}"),
    re.compile(r"\bSee graph\b"),
    re.compile(r"\bTODO\b"),
    re.compile(r"待补充"),
]
EMPTY_PAT = re.compile(r"^\s*$")


def classify(item):
    ans = item.get("answer_latex") or item.get("answer") or ""
    solved = item.get("solved", None)
    if not isinstance(ans, str):
        ans = str(ans)
    for p in PLACEHOLDER_PAT:
        if p.search(ans):
            return "PLACEHOLDER", ans
    if EMPTY_PAT.match(ans):
        return "EMPTY", ans
    if ans.strip().upper() in ("VOID", "NONE", "NULL"):
        return "VOID", ans
    if solved is False:
        return "UNSOLVED", ans
    return "SUBSTANTIVE", ans


def entries(data):
    """产出 (label, item) —— 主答案 + 子题答案。"""
    problems = data if isinstance(data, list) else data.get("solutions", data.get("problems", []))
    for prob in problems:
        pid = prob.get("id") or prob.get("problem_id") or "?"
        yield pid, prob
        for sub in (prob.get("sub_solutions") or []):
            sid = sub.get("id") or sub.get("sub_id") or "?"
            yield f"{pid}.{sid}", sub


total = 0
buckets = {}
flagged = []
for tag in ("test1_output_v3", "test2_output_v3"):
    path = BASE + "\\" + tag + "\\3_solutions.json"
    data = json.load(io.open(path, encoding="utf-8"))
    n = sub = 0
    for label, item in entries(data):
        kind, ans = classify(item)
        total += 1
        n += 1
        buckets[kind] = buckets.get(kind, 0) + 1
        if kind == "SUBSTANTIVE":
            sub += 1
        else:
            flagged.append((tag, label, kind, ans[:70]))
    print(f"{tag}: entries={n} substantive={sub} ({100.0*sub/n:.1f}%)")

print("\n== totals ==")
print(f"entries={total}")
for k in sorted(buckets):
    print(f"  {k}: {buckets[k]}")
print(f"coverage={buckets.get('SUBSTANTIVE',0)}/{total} = "
      f"{100.0*buckets.get('SUBSTANTIVE',0)/total:.1f}%")

print("\n== non-substantive detail ==")
for row in flagged:
    print(" | ".join(row))
