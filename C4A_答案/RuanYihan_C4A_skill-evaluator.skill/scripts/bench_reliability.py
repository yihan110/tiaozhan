#!/usr/bin/env python3
"""bench_reliability.py —— C4A 评审器可靠性基准（确定性、可复跑）。

回答三个问题，全部用同一份 tests/fixtures/群文件 实测，不引入随机数：
  Q1 重复性：同一输入跑两遍，逐字段（30 个交付物判定单元 + 6 位作者总分）是否完全一致？
  Q2 准确性：交付物判定与「目录清单人工核对」标注是否一致（混淆矩阵 / 误判明细）？
  Q3 稳健性：三类扰动下判定是否朝正确方向变化
     P1 文件名加后缀 → 判定应不变
     P2 加入无关文件   → 判定应不变，且无关文件被归入 non_c4
     P3 删除一个必需交付物 → 该单元应由「有」翻转为「无」，总分应下降

用法：python scripts/bench_reliability.py [--json 输出路径]
退出码：0 = 全部断言通过；1 = 存在未通过的断言（可复现的失败，不隐藏）。
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_ROOT))

from src.evaluator import run_evaluation  # noqa: E402

FIXTURE = SKILL_ROOT / "tests" / "fixtures" / "群文件"
AUTHORS = ["ChenYu", "SunQi", "TomZhang", "WangXia", "ZhaoLei", "阮依涵"]
ITEMS = ["skill_doc", "executable_content", "demo", "teaching_doc", "ai_log"]

# 标注（ground truth）：逐目录核对文件清单得到，属于「客观存在性标注」，
# 不是主观质量分标注。依据 = 该作者名下是否真有对应文件（见 tests/fixtures/群文件）。
LABELS = {
    # ChenYu: script.py(可执行) + skill说明 + 教学说明；无 demo、无 AI 日志
    "ChenYu": dict(skill_doc=1, executable_content=1, demo=0, teaching_doc=1, ai_log=0),
    # SunQi: 只有草稿.md
    "SunQi": dict(skill_doc=0, executable_content=0, demo=0, teaching_doc=0, ai_log=0),
    # TomZhang: _v1/_v2 AI日志 + demo.mp4 + skill说明 + 技能包_v2 + 教学说明
    "TomZhang": dict(skill_doc=1, executable_content=1, demo=1, teaching_doc=1, ai_log=1),
    # WangXia: AI日志 + demo.mp4 + weather-brief.skill + skill说明 + 教学说明
    "WangXia": dict(skill_doc=1, executable_content=1, demo=1, teaching_doc=1, ai_log=1),
    # ZhaoLei: AI日志 + demo.png + skill说明 + 教学说明 + notes.md(非必需)
    "ZhaoLei": dict(skill_doc=1, executable_content=0, demo=1, teaching_doc=1, ai_log=1),
    # 阮依涵: AI日志 + .skill + demo.png + skill说明 + 教学说明 + 推广话术(非必需)
    "阮依涵": dict(skill_doc=1, executable_content=1, demo=1, teaching_doc=1, ai_log=1),
}


def snapshot(folder: Path) -> dict:
    """跑一次完整评审，返回结构化快照（不写报告）。"""
    r = run_evaluation(str(folder))
    snap = {"_authors": sorted(r.scan.authors), "_non_c4": sorted(f.name for f in r.scan.non_c4_files)}
    for a in r.completeness:
        comp = r.completeness[a]
        snap[a] = {
            "present": {k: int(comp.items[k].present) for k in ITEMS if k in comp.items},
            "fuzzy": {k: int(comp.items[k].fuzzy) for k in ITEMS if k in comp.items},
            "present_count": comp.present_count,
            "quality": round(r.quality[a].score * 4, 4),
            "total": round(r.scores[a], 4),
        }
    return snap


def cells(snap: dict, authors) -> dict:
    out = {}
    for a in authors:
        if a not in snap:
            continue
        for k, v in snap[a]["present"].items():
            out[f"{a}/{k}"] = v
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(SKILL_ROOT / "tests" / "bench_reliability.json"))
    args = ap.parse_args(argv)

    result: dict = {"fixture": str(FIXTURE), "assertions": []}

    def check(name: str, ok: bool, detail: str):
        result["assertions"].append({"name": name, "pass": bool(ok), "detail": detail})

    run1 = snapshot(FIXTURE)
    run2 = snapshot(FIXTURE)

    # ---------- Q1 重复性 ----------
    c1, c2 = cells(run1, AUTHORS), cells(run2, AUTHORS)
    cell_agree = sum(1 for k in c1 if c1[k] == c2.get(k))
    total_diff = {a: round(run1[a]["total"] - run2[a]["total"], 6) for a in AUTHORS if a in run1}
    result["repeat"] = {
        "cell_total": len(c1), "cell_agree": cell_agree,
        "author_total": len(total_diff), "max_abs_total_drift": max(
            (abs(v) for v in total_diff.values()), default=0.0),
    }
    check("重复性：30 个交付物判定单元两遍完全一致", cell_agree == len(c1) and len(c1) == 30,
          f"{cell_agree}/{len(c1)}")
    check("重复性：6 位作者综合分两遍零漂移", all(v == 0 for v in total_diff.values()),
          f"max|Δ|={result['repeat']['max_abs_total_drift']}")

    # ---------- Q2 准确性 ----------
    tp = fp = fn = tn = 0
    errors = []
    for a, lab in LABELS.items():
        got = run1.get(a, {}).get("present", {})
        for k, want in lab.items():
            have = got.get(k)
            if have is None:
                errors.append({"author": a, "item": k, "want": want, "got": None, "type": "作者未识别"})
                fn += want
                continue
            if want and have:
                tp += 1
            elif not want and not have:
                tn += 1
            elif not want and have:
                fp += 1
                errors.append({"author": a, "item": k, "want": 0, "got": 1, "type": "假阳性"})
            else:
                fn += 1
                errors.append({"author": a, "item": k, "want": 1, "got": 0, "type": "漏判"})
    unit = tp + fp + fn + tn
    result["accuracy"] = {
        "units": unit, "TP": tp, "FP": fp, "FN": fn, "TN": tn,
        "precision": round(tp / (tp + fp), 4) if tp + fp else None,
        "recall": round(tp / (tp + fn), 4) if tp + fn else None,
        "accuracy": round((tp + tn) / unit, 4) if unit else None,
        "errors": errors,
    }
    check("准确性：交付物判定准确率 = 100%（30 单元）",
          fp == 0 and fn == 0 and unit == 30,
          f"acc={result['accuracy']['accuracy']} FP={fp} FN={fn}")

    # ---------- Q3 稳健性 ----------
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # P1 文件名加后缀（不含数字版本号，避免触发版本归并）
        p1 = td / "p1"
        shutil.copytree(FIXTURE, p1)
        for f in p1.iterdir():
            if f.is_file() and "_C4_" in f.name:
                f.rename(f.with_name(f.stem + "_改名测试" + f.suffix))
        s1 = snapshot(p1)
        same1 = cells(s1, AUTHORS) == c1
        check("P1 文件名加后缀：判定不变", same1, f"{sum(cells(s1, AUTHORS)[k] == c1[k] for k in c1)}/{len(c1)} 一致")

        # P2 加入无关文件
        p2 = td / "p2"
        shutil.copytree(FIXTURE, p2)
        (p2 / "无关说明.md").write_text("与本挑战无关的群聊记录片段。\n", encoding="utf-8")
        s2 = snapshot(p2)
        same2 = cells(s2, AUTHORS) == c1
        check("P2 加入无关文件：判定不变且被归入 non_c4",
              same2 and "无关说明.md" in s2["_non_c4"],
              f"一致={same2} non_c4={s2['_non_c4']}")

        # P3 删除一个必需交付物（每位作者删除其 教学说明）
        p3 = td / "p3"
        shutil.copytree(FIXTURE, p3)
        removed = []
        for f in list(p3.rglob("*")):
            if f.is_file() and "教学说明" in f.name:
                removed.append(f.name)
                f.unlink()
        s3 = snapshot(p3)
        c3 = cells(s3, AUTHORS)
        flipped = [k for k in c3 if k.endswith("/teaching_doc") and c1.get(k) == 1 and c3[k] == 0]
        stayed = [k for k in c3 if k.endswith("/teaching_doc") and c1.get(k) == 1 and c3[k] == 1]
        drops = {a: round(c1[a + "/teaching_doc"] * 0 + run1[a]["total"] - s3[a]["total"], 4)
                 for a in AUTHORS if a in run1 and a in s3}
        check("P3 删除教学说明：对应单元翻转为「无」", len(stayed) == 0,
              f"删除 {len(removed)} 个文件；翻转 {len(flipped)} 个；未翻转 {stayed}")
        check("P3 删除教学说明：作者总分不上升", all(v >= 0 for v in drops.values()), str(drops))
        result["perturb"] = {"p1_same": same1, "p2_same": same2,
                             "p3_flipped": flipped, "p3_stayed": stayed,
                             "p3_total_drop": drops, "p3_removed": removed}

    # ---------- 排名稳定性 ----------
    order = sorted(run1, key=lambda a: -run1[a]["total"] if isinstance(run1[a], dict) else 0)
    result["ranking"] = [a for a in order if not a.startswith("_")]

    passed = sum(1 for a in result["assertions"] if a["pass"])
    result["summary"] = {"assertions": len(result["assertions"]), "passed": passed,
                         "all_pass": passed == len(result["assertions"])}

    out = Path(args.json)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print("== C4A 可靠性基准 ==")
    for a in result["assertions"]:
        print(("PASS " if a["pass"] else "FAIL ") + a["name"] + " | " + a["detail"])
    print(f"单元 {unit}：TP={tp} FP={fp} FN={fn} TN={tn} 准确率={result['accuracy']['accuracy']}")
    print(f"重复性：{cell_agree}/{len(c1)} 单元一致，总分最大漂移 {result['repeat']['max_abs_total_drift']}")
    print(f"断言 {passed}/{result['summary']['assertions']} 通过 → {out}")
    return 0 if result["summary"]["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
