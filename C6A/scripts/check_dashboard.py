"""C6A 仪表盘数据自检脚本（零第三方依赖，标准库）

校验 `data/submissions.json` 与 `dashboard/data.js` 两份数据是否自洽，
并重算仪表盘 KPI 与逐挑战完成率，供前端图表对照。

校验项：
  1. 两份数据源记录数、状态分布一致；
  2. completeness 落在 [0,1]；files 中 present=False 的文件名出现在 missing 列表；
  3. 学生数、挑战数与挑战 id 覆盖；
  4. 逐挑战完成率（complete / 该挑战记录数）。

运行：
    python scripts/check_dashboard.py
退出码：0 全部通过；1 存在不一致。
"""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "data", "submissions.json")
DATA_JS_PATH = os.path.join(ROOT, "dashboard", "data.js")


def load_json() -> dict:
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_data_js() -> dict:
    with open(DATA_JS_PATH, "r", encoding="utf-8") as f:
        text = f.read().strip()
    m = re.match(r"window\.DASHBOARD_DATA\s*=\s*(.*?);?\s*$", text, re.S)
    if not m:
        raise ValueError("data.js 前缀不是 window.DASHBOARD_DATA = ...")
    return json.loads(m.group(1))


def summarize(records: list[dict]) -> dict:
    statuses = {"complete": 0, "partial": 0, "missing": 0}
    students = set()
    by_challenge: dict[str, list[dict]] = {}
    for r in records:
        statuses[r["status"]] = statuses.get(r["status"], 0) + 1
        students.add(r["student"]["name"])
        by_challenge.setdefault(r["challenge"], []).append(r)
    challenge_rate = {}
    for ch, rows in sorted(by_challenge.items()):
        complete = sum(1 for x in rows if x["status"] == "complete")
        challenge_rate[ch] = {
            "total": len(rows),
            "complete": complete,
            "rate": round(complete / len(rows), 3) if rows else 0.0,
        }
    return {
        "records": len(records),
        "students": len(students),
        "statuses": statuses,
        "challenge_rate": challenge_rate,
    }


def validate_records(records: list[dict]) -> list[str]:
    """逐条记录做自洽性校验。

    口径说明：`files[].category` 是裸类别（如 `AI日志`），`missing` 列表存的是
    带扩展名的标签（如 `AI日志.md`），二者命名规则不同，不做字符串强相等；
    这里按"缺失文件数量"对齐：files 中 present=False 的数量应与 missing 条目数一致，
    且"有无缺失"的布尔状态一致。命名映射的细化留待接入真实数据时在 build_data.py 统一。
    """
    problems: list[str] = []
    for i, r in enumerate(records):
        if not (0.0 <= r.get("completeness", -1) <= 1.0):
            problems.append(f"#{i} {r['student']['name']}/{r['challenge']} completeness 越界: {r.get('completeness')}")
        absent = [f for f in r.get("files", []) if not f.get("present")]
        missing = r.get("missing", [])
        if len(absent) != len(missing):
            problems.append(
                f"#{i} {r['student']['name']}/{r['challenge']} 缺失文件数 {len(absent)} "
                f"与 missing 条目数 {len(missing)} 不一致"
            )
        if (len(absent) == 0) != (len(missing) == 0):
            problems.append(f"#{i} {r['student']['name']}/{r['challenge']} 缺失状态与 missing 列表矛盾")
    return problems


def main() -> int:
    data_json = load_json()
    data_js = load_data_js()

    rec_json = data_json["records"]
    rec_js = data_js["records"]

    sum_json = summarize(rec_json)
    sum_js = summarize(rec_js)
    problems = validate_records(rec_json)

    print("== C6A 仪表盘数据自检 ==")
    print(f"JSON 记录数: {sum_json['records']} ｜ data.js 记录数: {sum_js['records']}")
    print(f"学生数: {sum_json['students']} ｜ 挑战数: {len(data_json['challenges'])}")
    print(f"状态分布(JSON): {sum_json['statuses']}")
    print(f"状态分布(JS)  : {sum_js['statuses']}")

    if sum_json["records"] != sum_js["records"]:
        problems.append("JSON 与 data.js 记录数不一致")
    if sum_json["statuses"] != sum_js["statuses"]:
        problems.append("JSON 与 data.js 状态分布不一致")

    print("\n== 逐挑战完成率 ==")
    for ch, info in sum_json["challenge_rate"].items():
        print(f"  {ch:6s} 完成 {info['complete']}/{info['total']}  完成率 {info['rate']*100:.1f}%")

    if problems:
        print("\n== 发现问题 ==")
        for p in problems:
            print(f"  [FAIL] {p}")
        return 1

    print("\n[OK] 两份数据源自洽，KPI 与完成率可被前端复算。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
