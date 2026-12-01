# -*- coding: utf-8 -*-
"""
import_real_csv.py
==================
C6A 提交数据仪表盘 —— 真实数据导入脚本（Level 2）

与 build_data.py 的区别：
    build_data.py        生成【模拟数据】用于演示流程；
    import_real_csv.py   读取【真实提交记录 CSV】（data/submissions.csv），
                         直接生成 dashboard/data.js，is_mock_data=false。

输入列（UTF-8 BOM）：
    学生,拼音,专业,GitHub,挑战编号,挑战标题,提交时间,状态,完成度,缺失项,达到Level,备注

用法：
    python scripts/import_real_csv.py                     # 默认 data/ -> dashboard/
    python scripts/import_real_csv.py --csv data/submissions.csv --out dashboard/data.js
"""
import argparse
import csv
import json
import os
import re
from datetime import datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STATUS_MAP = {
    "complete": "complete", "完整": "complete",
    "partial": "partial", "部分": "partial",
    "missing": "missing", "缺失": "missing", "未交": "missing",
}


def parse_missing(cell):
    if not cell:
        return []
    parts = re.split(r"[、,;；|/]", cell.strip())
    return [p.strip() for p in parts if p.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=os.path.join(BASE, "data", "submissions.csv"))
    ap.add_argument("--out", default=os.path.join(BASE, "dashboard", "data.js"))
    args = ap.parse_args()

    records, challenges, students = [], {}, {}
    with open(args.csv, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            name = (row.get("学生") or "").strip()
            ch = (row.get("挑战编号") or "").strip()
            if not name or not ch:
                continue
            students[name] = {
                "name": name,
                "pinyin": (row.get("拼音") or "").strip(),
                "major": (row.get("专业") or "").strip(),
                "github": (row.get("GitHub") or "").strip(),
            }
            if ch not in challenges:
                challenges[ch] = {
                    "id": ch,
                    "title": (row.get("挑战标题") or "").strip(),
                    "required_files": [],
                }
            status = STATUS_MAP.get((row.get("状态") or "").strip().lower(),
                                    STATUS_MAP.get((row.get("状态") or "").strip(), "partial"))
            try:
                completeness = float((row.get("完成度") or "0").strip() or 0)
            except ValueError:
                completeness = 0.0
            if completeness > 1:
                completeness = completeness / 100.0
            records.append({
                "student": students[name],
                "challenge": ch,
                "submitted_at": (row.get("提交时间") or "").strip(),
                "status": status,
                "completeness": round(completeness, 3),
                "missing": parse_missing(row.get("缺失项")),
                "level": (row.get("达到Level") or "").strip(),
                "files": [],
                "notes": (row.get("备注") or "").strip(),
            })

    data = {
        "generated_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "is_mock_data": False,
        "source_file": os.path.relpath(args.csv, BASE),
        "source_rows": len(records),
        "note": "数据来源：%s（真实提交记录，共 %d 条）；由 import_real_csv.py 生成" % (
            os.path.relpath(args.csv, BASE), len(records)),
        "challenges": sorted(challenges.values(), key=lambda c: c["id"]),
        "records": records,
    }

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        f.write("window.DASHBOARD_DATA = ")
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write(";\n")
    print("OK records=%d students=%d challenges=%d -> %s" % (
        len(records), len(students), len(challenges), args.out))


if __name__ == "__main__":
    main()
