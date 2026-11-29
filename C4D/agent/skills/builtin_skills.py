"""C4D 技能实现 —— 每个技能都是纯 Python 函数，可被本地模型调用，也可独立单测。

设计原则：技能必须能在**没有模型**的情况下跑通。
模型只负责"决定调用哪个技能、传什么参数"，技能本身不依赖模型。
这样即使 0.5B 模型输出格式崩了，技能的确定性部分仍然可信。
"""
from __future__ import annotations

import inspect
import json
import re
from typing import Any

# ---------------- 技能 1：笔记分拣 ----------------

_TODO_HINTS = ("要", "需要", "记得", "截止", "明天", "下周", "待办", "TODO", "deadline")
_KNOW_HINTS = ("定义", "原理", "因为", "所以", "结论", "公式", "是指", "本质")
_NOISE_HINTS = ("哈哈", "嗯", "收到", "闲聊", "广告")


def note_triage(text: str) -> dict:
    """把一段混杂笔记分拣成 todo / knowledge / noise 三类。"""
    # v1 只按 splitlines() 切。实测模型会把 5 条笔记塞进一个 text 参数（用「；」分隔），
    # 结果整段被当成 1 条待办（todo:1, knowledge:0, noise:0）——分拣等于没做。
    # 这里补一层：单行内若含中英文分号，先按分号切成多条，再逐条归类。
    raw_lines = [ln.strip(" -•\t") for ln in text.splitlines() if ln.strip()]
    lines: list[str] = []
    for ln in raw_lines:
        if re.search(r"[；;]", ln):
            lines.extend(p.strip(" 。.") for p in re.split(r"[；;]", ln) if p.strip(" 。."))
        else:
            lines.append(ln)
    buckets: dict[str, list[str]] = {"todo": [], "knowledge": [], "noise": []}
    for ln in lines:
        low = ln.lower()
        if any(h in low for h in _NOISE_HINTS) and not any(h in low for h in _TODO_HINTS):
            buckets["noise"].append(ln)
        elif any(h in low for h in _TODO_HINTS):
            buckets["todo"].append(ln)
        elif any(h in low for h in _KNOW_HINTS):
            buckets["knowledge"].append(ln)
        else:
            buckets["knowledge"].append(ln)   # 默认归知识，宁可留不可丢
    return {
        "counts": {k: len(v) for k, v in buckets.items()},
        "buckets": buckets,
    }


# ---------------- 技能 2：记忆卡片 ----------------

def study_card(text: str, max_cards: int = 5) -> dict:
    """从文本抽取"概念—解释"对，生成问答式记忆卡片。

    不给模型的话，用中文句式规则抽：X 是指/是/的定义为 Y。
    给模型的话，模型可以改写措辞，但结构由这里保证。
    """
    pat = re.compile(
        r"([\u4e00-\u9fffA-Za-z0-9_\-（）() ]{2,30}?)\s*(?:是指|指的是|定义为|指的是|是)\s*([^。；\n]{6,120})"
    )
    cards = []
    seen = set()
    for m in pat.finditer(text):
        q = m.group(1).strip(" ，,：:")
        a = m.group(2).strip(" ，,：:")
        if len(q) < 2 or q in seen:
            continue
        seen.add(q)
        cards.append({"q": f"{q}是什么？", "a": a, "src": "规则抽取"})
        if len(cards) >= max_cards:
            break
    return {"count": len(cards), "cards": cards}


# ---------------- 技能注册表 ----------------

SKILLS: dict[str, dict[str, Any]] = {
    "note_triage": {
        "fn": note_triage,
        "desc": "把混杂的笔记/聊天记录分拣成 待办、知识、杂讯 三类。输入 text 为原始多行文本。",
        "params": {"text": "str, 必需的原始文本"},
    },
    "study_card": {
        "fn": study_card,
        "desc": "从一段学习材料中抽取概念解释，生成问答记忆卡片。输入 text 为材料正文。",
        "params": {"text": "str, 必需的材料正文", "max_cards": "int, 可选, 默认 5"},
    },
}


def call_skill(name: str, args: dict) -> dict:
    """按函数签名过滤参数后再调用。

    v3 实测：模型给 note_triage 塞了多余的 "max_cards"，fn(**args) 直接抛
    TypeError，整个技能返回错误——模型"多写一个字段"就让能力彻底失效，
    这在小模型上会频繁发生。这里用 inspect 取真实形参名做白名单，
    多出来的 key 丢弃并记录，缺必填参数才报错。
    """
    if name not in SKILLS:
        return {"error": f"unknown skill: {name}", "available": sorted(SKILLS)}
    fn = SKILLS[name]["fn"]
    sig = inspect.signature(fn)
    accepted = set(sig.parameters)
    dropped = sorted(k for k in args if k not in accepted)
    clean = {k: v for k, v in args.items() if k in accepted}
    try:
        result = fn(**clean)
    except TypeError as e:
        return {
            "error": f"bad args for {name}: {e}",
            "params": SKILLS[name]["params"],
            "received": sorted(args),
            "accepted": sorted(accepted),
        }
    if dropped:
        result["_dropped_args"] = dropped
    return result


def skill_manifest() -> str:
    rows = ["可用技能："]
    for name, meta in SKILLS.items():
        rows.append(f"- {name}: {meta['desc']}")
        for p, d in meta["params"].items():
            rows.append(f"    * {p} —— {d}")
    return "\n".join(rows)


if __name__ == "__main__":
    demo = """明天要交 C4D 的 demo 录屏
熵是信息量的期望值
记得把模型路径改成相对路径
哈哈今天好累
条件概率是指在已知事件发生的前提下另一事件发生的概率
下周要把 AI 日志整理进仓库"""
    print(json.dumps(note_triage(demo), ensure_ascii=False, indent=2))
    print(json.dumps(study_card(demo), ensure_ascii=False, indent=2))
