"""C10 第二大脑 · 四层记忆结构自检脚本（零第三方依赖）。

用途：静态检查 L1_raw -> L2_episodes -> L3_skills -> skills/ 的可达性，
报告断链、命名不一致与缺标注项。只做报告，不自动补写、不伪造记忆。

用法：
    python tools/structure_check.py
退出码：0（报告工具；警告不改变退出码，结果见输出文本）。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEM = ROOT / "memory"
L1 = MEM / "L1_raw"
L2 = MEM / "L2_episodes"
L3 = MEM / "L3_skills"
SKILLS = ROOT / "skills"

TRACE_MARKS = ("回溯", "无原始记录", "记忆回溯", "L1 状态")


def md_files(d: Path) -> list[Path]:
    return sorted(p for p in d.glob("*.md") if p.is_file()) if d.exists() else []


def date_prefix(name: str) -> str:
    m = re.match(r"(\d{4}-\d{2}-\d{2})", name)
    return m.group(1) if m else ""


def parse_l3_table(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 4:
            continue
        if cells[0] in ("Skill", "-------") or set(cells[0]) <= set("-: "):
            continue
        rows.append({"skill": cells[0], "source": cells[2], "status": cells[3]})
    return rows


def main() -> int:
    l1 = md_files(L1)
    l2 = md_files(L2)
    skills = sorted(p.name for p in SKILLS.iterdir() if p.is_dir()) if SKILLS.exists() else []
    l3_doc = L3 / "README.md"
    l3_rows = parse_l3_table(l3_doc.read_text(encoding="utf-8")) if l3_doc.exists() else []
    l3_skills = [r["skill"] for r in l3_rows]

    warnings: list[str] = []
    oks: list[str] = []

    print("== C10 四层记忆结构自检 ==")
    print(f"根目录: {ROOT}")
    print(f"L1_raw  文件数: {len(l1)}")
    print(f"L2_episodes 文件数: {len(l2)}")
    print(f"L3_skills 索引条目: {len(l3_rows)}")
    print(f"skills/ 目录数: {len(skills)}")
    print()

    # 1. skills 目录 与 L3 索引一致性
    only_dir = sorted(set(skills) - set(l3_skills))
    only_idx = sorted(set(l3_skills) - set(skills))
    if not only_dir and not only_idx:
        oks.append(f"skills/ 目录与 L3 索引一一对应（{len(skills)}= {len(l3_skills)}）")
    else:
        if only_dir:
            warnings.append(f"skills/ 有目录但 L3 索引未列: {only_dir}")
        if only_idx:
            warnings.append(f"L3 索引有条目但 skills/ 缺目录: {only_idx}")

    # 2. L2 -> L1 溯源（按日期前缀匹配；缺 L1 时检查文首回溯标注）
    l1_dates = {date_prefix(p.name) for p in l1}
    l1_names = [p.stem for p in l1]
    for f in l2:
        d = date_prefix(f.name)
        head = "\n".join(f.read_text(encoding="utf-8", errors="ignore").splitlines()[:12])
        has_mark = any(m in head for m in TRACE_MARKS)
        if d and d in l1_dates:
            oks.append(f"L2 {f.name} 有同日期 L1")
            continue
        # 日期不匹配时，再做宽松关键词包含判断
        matched = any(any(k in p.stem for k in f.stem.split("_")[1:]) for p in l1)
        if matched:
            oks.append(f"L2 {f.name} 关键词可对应 L1")
        elif has_mark:
            oks.append(f"L2 {f.name} 无同日期 L1，已标注记忆回溯")
        else:
            warnings.append(
                f"L2 {f.name} 缺对应 L1 原始记录，且文首未标注「记忆回溯/无原始记录」"
            )

    # 3. L3 来源 -> L2 关键词复核（模糊匹配，仅提示人工复核）
    l2_text = " ".join(p.stem for p in l2)
    for r in l3_rows:
        src = r["source"]
        # 取来源描述里的中文关键词片段，与 L2 文件名做包含判断
        kw = re.sub(r"2026-[\d-]+", "", src).strip()
        if not kw:
            continue
        # 人工可读的来源描述，不强制一一匹配；只在完全找不到关键词时提示
        tokens = [t for t in re.split(r"[\s/（）()、，,]+", kw) if len(t) >= 2]
        hit = any(any(tok in p.stem for p in l2) for tok in tokens) if tokens else True
        if not hit:
            warnings.append(
                f"Skill {r['skill']} 来源「{src}」在 L2 层未直接命中，请人工复核溯源"
            )

    print("== 通过项 ==")
    for o in oks:
        print(f"  [OK] {o}")
    print()
    print("== 警告 / 待补 ==")
    if warnings:
        for w in warnings:
            print(f"  [WARN] {w}")
    else:
        print("  无")
    print()
    print(f"合计: OK {len(oks)} 项, WARN {len(warnings)} 项")
    return 0


if __name__ == "__main__":
    sys.exit(main())
