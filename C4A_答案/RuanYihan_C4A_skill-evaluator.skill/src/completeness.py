"""completeness.py —— Level 2：提交完整性检查。

对照 c4_rubric.yaml 的 required_deliverables，对每个作者的提交检查
C4 要求的五个必需文件是否齐全，并给出具体缺失项。

两次检测以降低误判率（v1.1 起修正了两类实测误判，见 tests/bench_reliability.json）：
  第一遍（权威）：按文件名模式匹配 → 命中即计为「已提供」。
  第二遍（回退）：仅对仍未命中的必需文件，在"未被其它交付物占用"的剩余文件里
                 扫描内容信号，用于拯救命名不规范但内容确实存在的提交。
                 v1.1 三条硬约束：
                   ① 一文件一用途：已被其它必需项按文件名占用的文件不再参与回退，
                      避免「AI 日志」被复用去凑「教学说明」（实测假阳性来源）。
                   ② 信号数下限：内容命中信号数须 ≥ min_content_signals（默认 2），
                      单点命中不足以判定。
                   ③ 载体约束：若配置了 fallback_extensions，回退只在这些扩展名内进行，
                      例如「可执行内容」必须来自 .py/.skill/.zip，说明文档不能代偿。
                 回退命中一律标记 fuzzy=True → 报告中显示 ⚠️ 需人工复核。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .config import load_rubric, normalize_text

DEFAULT_MIN_SIGNALS = 2


@dataclass
class CompletenessItem:
    key: str
    label: str
    present: bool = False
    matched_files: list[str] = field(default_factory=list)
    evidence: list[str] = field(default_factory=list)
    fuzzy: bool = False   # True = 仅在内容层命中（文件名未命中），需人工复核


@dataclass
class CompletenessResult:
    author: str
    items: dict[str, CompletenessItem] = field(default_factory=dict)
    present_count: int = 0
    total: int = 5

    @property
    def status(self) -> str:
        """✅ 齐全(5/5) / ⚠️ 部分缺失(3-4/5) / ❌ 严重缺失(<3/5)"""
        if self.present_count >= self.total:
            return "齐全"
        if self.present_count >= 3:
            return "部分缺失"
        return "严重缺失"

    @property
    def score(self) -> float:
        return self.present_count / self.total


def _file_matches_filename(name_lower: str, patterns: list[str]) -> bool:
    return any(p.lower() in name_lower for p in patterns)


def _text_hits(text: str, signals: list[str]) -> list[str]:
    """返回命中的内容信号（归一化后做包含匹配）。"""
    norm = normalize_text(text)
    hits = []
    for s in signals:
        if s.lower() in norm:
            hits.append(s)
    return hits


def check_completeness(
    author: str,
    files: list,
    rubric: dict | None = None,
) -> CompletenessResult:
    """对单个作者的全部文件做五必需文件完整性检查。

    files: scanner 输出的 FileInfo 列表（含可选 `_content`）。
    """
    rubric = rubric or load_rubric()
    req = rubric.get("required_deliverables", {})
    result = CompletenessResult(author=author)

    # 第一遍（全部交付物）：文件名命中，权威信号
    # v1.2：若配置了 carrier_extensions，只认白名单内的载体扩展名——
    #       文件名含 "skill" 的说明文档（.md）不再被当成可执行内容。
    for key, spec in req.items():
        label = spec.get("label_cn", key)
        item = CompletenessItem(key=key, label=label)
        det = spec.get("detection", {})
        carriers = det.get("carrier_extensions") or []
        for fi in files:
            name_hit = _file_matches_filename(fi.name.lower(), det.get("filename_patterns", []))
            if not name_hit:
                continue
            if carriers and fi.ext not in carriers:
                continue
            item.present = True
            item.matched_files.append(fi.name)
            item.evidence.append(f"文件名命中: {fi.name}")
        # 载体白名单下：仅凭扩展名即可判定可执行内容（脚本名未必含 skill/技能）
        if carriers and not item.present:
            for fi in files:
                if fi.ext in carriers and fi.name not in item.matched_files:
                    item.present = True
                    item.matched_files.append(fi.name)
                    item.evidence.append(f"可执行载体: {fi.name}")
                    break
        result.items[key] = item

    # 一文件一用途：已被文件名占用的文件不可再被其它交付物复用
    claimed = {n for it in result.items.values() for n in it.matched_files}

    # 第二遍（仅未命中的交付物）：内容回退，受信号数下限与载体约束
    for key, spec in req.items():
        item = result.items[key]
        if item.present:
            continue
        det = spec.get("detection", {})
        content_signals = det.get("content_signals", [])
        if not content_signals:
            continue
        preferred = det.get("preferred_extensions", [])
        allowed_ext = det.get("fallback_extensions") or preferred
        min_signals = int(det.get("min_content_signals", DEFAULT_MIN_SIGNALS))

        for fi in files:
            if fi.name in claimed:
                continue
            if allowed_ext and preferred and fi.ext not in allowed_ext:
                continue
            content = getattr(fi, "_content", None)
            if not content:
                continue
            hits = _text_hits(content, content_signals)
            if len(hits) >= min_signals:
                item.present = True
                item.fuzzy = True
                item.matched_files.append(fi.name)
                item.evidence.append(f"内容命中({len(hits)} 信号: {'/'.join(hits[:4])}): {fi.name}")
                claimed.add(fi.name)   # 回退命中的文件也即被占用
                break

    result.present_count = sum(1 for it in result.items.values() if it.present)
    return result
