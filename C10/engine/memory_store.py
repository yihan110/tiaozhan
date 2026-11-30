# -*- coding: utf-8 -*-
"""记忆加载与检索（L1/L2/L4）。纯标准库，只读 Markdown，不写入记忆。"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEM = ROOT / "memory"

STOP = set("的 了 和 是 在 我 你 他 她 它 我们 这 那 就 都 而 及 与 或 一个 没有 自己 可以".split())


def _tokens(text: str) -> list[str]:
    cn = re.findall(r"[一-龥]{2,4}", text)
    en = re.findall(r"[A-Za-z][A-Za-z0-9+#.\-]{1,}", text)
    return [t for t in cn + en if t not in STOP and len(t) >= 2]


def load_identity() -> str:
    f = MEM / "L4_identity" / "identity.md"
    return f.read_text(encoding="utf-8") if f.exists() else ""


def _docs(level_dir: str) -> list[Path]:
    d = MEM / level_dir
    return sorted(d.glob("*.md")) if d.exists() else []


def search_memory(query: str, top_n: int = 3) -> list[dict]:
    """按关键词在 L1/L2 文件名与正文中检索，返回命中片段。"""
    q_tokens = set(_tokens(query))
    hits: list[dict] = []
    for level in ("L1_raw", "L2_episodes"):
        for f in _docs(level):
            text = f.read_text(encoding="utf-8", errors="ignore")
            score = sum(1 for t in q_tokens if t in f.stem or t in text)
            if score > 0:
                hits.append({"level": level, "file": f.name, "score": score,
                             "excerpt": text[:160].replace("\n", " ").strip()})
    hits.sort(key=lambda x: -x["score"])
    return hits[:top_n]
