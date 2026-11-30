"""四层记忆存储 —— C4D 本地大模型 Agent 的记忆骨架

设计取舍：不用向量库。
理由：本地小模型（0.5B）场景下，一次对话的记忆检索量只有几十条，
暴力关键词 + 时间衰减排序比 embedding 更**可解释、可调试、零依赖**。
真要用向量检索，0.5B 模型的理解力也提取不出稳定的语义向量。

分层（对应 AGENT.md 里的定义）：
  L1_raw      原始逐字记录，不加工，用于追溯"我到底说过什么"
  L2_episodes 事件级摘要，带时间/标签，用于跨会话回忆
  L3_skills   技能使用索引，记录"哪个技能在什么情况下被用过、效果如何"
  L4_identity 稳定身份与偏好，人写得少、改得慢，是长期约束
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime
from typing import Any


class MemoryStore:
    def __init__(self, root: str):
        self.root = root
        self.paths = {
            "L1_raw": os.path.join(root, "L1_raw", "turns.jsonl"),
            "L2_episodes": os.path.join(root, "L2_episodes", "episodes.jsonl"),
            "L3_skills": os.path.join(root, "L3_skills", "skill_usage.jsonl"),
            "L4_identity": os.path.join(root, "L4_identity", "identity.json"),
        }
        for p in self.paths.values():
            os.makedirs(os.path.dirname(p), exist_ok=True)
        if not os.path.exists(self.paths["L4_identity"]):
            self._write_json(self.paths["L4_identity"], {
                "name": "阮依涵",
                "role": "本地学习助理",
                "preferences": [
                    "回答用中文，先给结论再给理由",
                    "不要编造，不确定就说不确定",
                    "涉及提交/外发的动作必须先问",
                ],
                "updated_at": datetime.now().isoformat(timespec="seconds"),
            })

    # ---------- 基础 IO ----------
    @staticmethod
    def _write_json(path: str, obj: Any) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)

    @staticmethod
    def _append_jsonl(path: str, obj: Any) -> None:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")

    @staticmethod
    def _read_jsonl(path: str) -> list[dict]:
        if not os.path.exists(path):
            return []
        out = []
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        out.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        return out

    # ---------- 写入 ----------
    def add_turn(self, role: str, content: str, meta: dict | None = None) -> None:
        self._append_jsonl(self.paths["L1_raw"], {
            "ts": datetime.now().isoformat(timespec="seconds"),
            "role": role,
            "content": content,
            "meta": meta or {},
        })

    def add_episode(self, summary: str, tags: list[str], skill: str | None = None,
                    outcome: str = "ok") -> None:
        self._append_jsonl(self.paths["L2_episodes"], {
            "ts": datetime.now().isoformat(timespec="seconds"),
            "summary": summary,
            "tags": tags,
        })
        if skill:
            self._append_jsonl(self.paths["L3_skills"], {
                "ts": datetime.now().isoformat(timespec="seconds"),
                "skill": skill,
                "outcome": outcome,
                "summary": summary,
            })

    # ---------- 检索 ----------
    @staticmethod
    def _terms(text: str) -> set[str]:
        # 中文按 2-gram 切，英文按词切；够笨但不用分词器
        zh = re.findall(r"[\u4e00-\u9fff]", text)
        bigrams = {"".join(zh[i:i + 2]) for i in range(len(zh) - 1)}
        words = {w.lower() for w in re.findall(r"[A-Za-z0-9_]+", text) if len(w) > 2}
        return bigrams | words

    def recall(self, query: str, k: int = 3) -> list[dict]:
        """从 L2 事件与 L1 原始轮次里按关键词重叠 + 时间新旧打分取前 k 条。

        补强点：此前只检索 L2 事件摘要；"刚才/之前做了什么"这类回忆问句，
        原始信息在 L1 最近轮次里，因此这里合并两层，统一返回
        {ts, summary, source, score} 结构。
        """
        q = self._terms(query)
        scored = []

        for row in self._read_jsonl(self.paths["L2_episodes"]):
            r = self._terms(row.get("summary", ""))
            inter = len(q & r)
            if inter:
                scored.append((inter, row.get("ts", ""), "L2", row.get("summary", "")))

        for row in self._read_jsonl(self.paths["L1_raw"])[-20:]:
            text = row.get("content", "")
            r = self._terms(text)
            inter = len(q & r)
            if inter:
                summary = f"{row.get('role', '')}：{text[:60]}"
                scored.append((inter, row.get("ts", ""), "L1", summary))

        scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
        return [
            {"ts": ts, "summary": summary, "source": src, "score": inter}
            for inter, ts, src, summary in scored[:k]
        ]

    def identity(self) -> dict:
        with open(self.paths["L4_identity"], "r", encoding="utf-8") as f:
            return json.load(f)

    def stats(self) -> dict:
        l1 = self._read_jsonl(self.paths["L1_raw"])
        l2 = self._read_jsonl(self.paths["L2_episodes"])
        l3 = self._read_jsonl(self.paths["L3_skills"])
        skill_dist: dict[str, int] = {}
        for row in l3:
            s = row.get("skill", "unknown")
            skill_dist[s] = skill_dist.get(s, 0) + 1
        last_ts = max((r.get("ts", "") for r in l1), default=None)
        return {
            "L1_raw_turns": len(l1),
            "L2_episodes": len(l2),
            "L3_skill_usage": len(l3),
            "L4_identity_keys": sorted(self.identity().keys()),
            "skill_distribution": skill_dist,
            "last_active": last_ts,
        }
