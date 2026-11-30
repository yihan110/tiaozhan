# -*- coding: utf-8 -*-
"""命令行入口：python -m engine "场景描述"。"""
from __future__ import annotations

import sys

from . import loop


def main() -> int:
    if len(sys.argv) < 2:
        print('用法: python -m engine "要处理的场景，例如：要发一条寝室卫生检查通知"')
        return 0

    query = " ".join(sys.argv[1:])
    res = loop.run(query)

    print("== 场景 ==")
    print(res["query"])
    print("\n== K 阶段：检索到的记忆 ==")
    for m in res["memory"]:
        print(f"  [{m['level']}] {m['file']} (score={m['score']})")
    print("\n== 命中 Skill ==")
    for s in res["skills"]:
        print(f"  - {s['dir']}：{s['description']}")

    llm = res["llm"]
    print(f"\n== LLM 模式：{llm['mode']} == ")
    print(llm["note"])
    if llm["text"]:
        print("\n== 模型建议 ==")
        print(llm["text"])
    else:
        print("\n== 待人工投喂的 prompt（离线）==")
        print(res["user_prompt"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
