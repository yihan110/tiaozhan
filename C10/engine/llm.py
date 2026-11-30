# -*- coding: utf-8 -*-
"""可选 LLM 客户端（OpenAI 兼容，含智谱）。无 Key 或失败时不抛错，交由上层回退离线模板。"""
from __future__ import annotations

import json
import os
import urllib.request
import urllib.error


def config() -> dict:
    return {
        "api_key": os.environ.get("OPENAI_API_KEY", "").strip(),
        "base_url": os.environ.get(
            "OPENAI_BASE_URL",
            os.environ.get("OPENAI_API_BASE", "https://open.bigmodel.cn/api/paas/v4"),
        ).strip(),
        "model": os.environ.get("OPENAI_MODEL", "glm-4-flash").strip(),
        "timeout": int(os.environ.get("OPENAI_TIMEOUT", "60")),
    }


def available() -> bool:
    return bool(config()["api_key"])


def chat(system: str, user: str) -> dict:
    """返回 {ok, mode, text, note}。mode: real / offline / error。"""
    cfg = config()
    if not cfg["api_key"]:
        return {"ok": False, "mode": "offline", "text": "",
                "note": "未配置 OPENAI_API_KEY，离线回退：下方 prompt 可手动喂给任意 AI。"}

    payload = {
        "model": cfg["model"],
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": 0.4,
    }
    req = urllib.request.Request(
        cfg["base_url"].rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {cfg['api_key']}",
                 "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=cfg["timeout"]) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["choices"][0]["message"]["content"]
        return {"ok": True, "mode": "real", "text": text,
                "note": f"由 {cfg['model']}（{cfg['base_url']}）生成。"}
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, TimeoutError) as e:
        return {"ok": False, "mode": "error", "text": "", "note": f"调用失败：{e}，已回退离线模板。"}
