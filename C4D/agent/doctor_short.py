"""精简后端探测：只输出 selected / model / host，供证据截图一屏展示。"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import local_agent as la  # noqa: E402

be, info = la.detect_backend()
print(json.dumps({
    "selected": info.get("selected"),
    "model": info.get("ollama_model"),
    "host": info.get("ollama_host"),
}, ensure_ascii=False))
