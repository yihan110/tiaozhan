"""C4C 正确率可复跑审计脚本（stdlib only，无需 sympy）。

用途：把 homework-solver 的两份 3_solutions.json 压成逐题清单，
输出「条目数 / 已答 / 未答 / 占位符 / 已答率」，供 正确率量化报告 复核。

用法：
    python scripts/audit_correctness.py
    python scripts/audit_correctness.py --json > audit.json
"""
import argparse
import json
import os
import sys

PLACEHOLDER_MARKS = ("See graph", "\\text{See graph}", "TODO", "待补充")

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = os.path.join(HERE, "test_cases")


def walk(items, prefix=""):
    rows = []
    for it in items:
        pid = it.get("problem_id", "?")
        label = prefix + pid
        answer = (it.get("answer") or "").strip()
        solved = bool(it.get("solved"))
        is_placeholder = any(m in answer for m in PLACEHOLDER_MARKS)
        rows.append({
            "id": label,
            "solver": it.get("solver", ""),
            "solved": solved,
            "answered": bool(answer),
            "placeholder": is_placeholder,
            "steps": len(it.get("steps") or []),
            "answer": answer.replace("\n", " ")[:150],
        })
        subs = it.get("sub_solutions") or []
        if subs:
            rows.extend(walk(subs, label + "."))
    return rows


def summarize(name):
    path = os.path.join(CASES, name, "3_solutions.json")
    if not os.path.exists(path):
        return None
    data = json.load(open(path, encoding="utf-8"))
    rows = walk(data)
    total = len(rows)
    answered = [r for r in rows if r["answered"]]
    placeholders = [r for r in rows if r["placeholder"]]
    unsolved = [r for r in rows if not r["solved"]]
    return {
        "case": name,
        "file": path,
        "top_level": len(data),
        "items": total,
        "answered": len(answered),
        "unsolved": len(unsolved),
        "placeholders": len(placeholders),
        "answered_rate": round(100.0 * len(answered) / total, 1) if total else 0.0,
        "unsolved_ids": [r["id"] for r in unsolved],
        "placeholder_ids": [r["id"] for r in placeholders],
        "rows": rows,
    }


def main():
    ap = argparse.ArgumentParser(description="C4C 求解结果结构与覆盖率审计")
    ap.add_argument("--json", action="store_true", help="输出 JSON 而非表格")
    args = ap.parse_args()

    results = [s for s in (summarize("test1_output"), summarize("test2_output")) if s]
    if not results:
        print("未找到 test_cases/*_output/3_solutions.json", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0

    grand_items = grand_answered = 0
    for s in results:
        grand_items += s["items"]
        grand_answered += s["answered"]
        print("=" * 70)
        print(f"{s['case']}: 条目 {s['items']} | 已答 {s['answered']} | "
              f"未答 {s['unsolved']} | 占位 {s['placeholders']} | 已答率 {s['answered_rate']}%")
        if s["unsolved_ids"]:
            print(f"  未答: {', '.join(s['unsolved_ids'])}")
        if s["placeholder_ids"]:
            print(f"  占位: {', '.join(s['placeholder_ids'])}")
        print("-" * 70)
        for r in s["rows"]:
            flag = "OK " if (r["solved"] and r["answered"] and not r["placeholder"]) else "!!!"
            print(f"  {flag} {r['id']:<8} {r['solver']:<24} {r['answer'][:80]}")

    print("=" * 70)
    rate = round(100.0 * grand_answered / grand_items, 1) if grand_items else 0.0
    print(f"合计: 条目 {grand_items} | 已答 {grand_answered} | 已答率 {rate}%")
    print("注意：本脚本只判定结构（有没有答、是不是占位符），不判定数学正确性。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
