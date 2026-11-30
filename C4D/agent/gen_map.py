"""C4D 交互式地图生成脚本

职责：
  1. 读取 ``map_data.json`` 中的地点数据；
  2. 渲染一份可在浏览器直接打开的 Leaflet 交互式 HTML（可缩放、可点击标记）；
  3. 预留 ``build_locations_from_model()`` 钩子：本地 Gemma 4 / Ollama 后端
     接通后，由模型返回结构化地点 JSON，再替换预置示例数据。

合规口径：
  当前本机本地模型后端不可用（llama_cpp 绑定缺失、无 cmake/MSVC 工具链），
  本脚本默认使用人工预置的 ``map_data.json`` 示例数据，不在 HTML 或文档中
  谎称坐标由模型生成。模型后端复跑后，把 ``build_locations_from_model()``
  返回的数据写入 ``map_data.json`` 即可重新生成地图。

运行：
    python gen_map.py            # 用预置数据生成 ../阮依涵_C4D_map.html
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "map_data.json")
OUT_PATH = os.path.join(os.path.dirname(HERE), "阮依涵_C4D_map.html")

# Ollama 兼容本地接口（预留，未在当前环境调用）
LOCAL_OLLAMA_URL = "http://localhost:11434/v1/chat/completions"
LOCAL_MODEL = "gemma4:e2b"


def load_seed_locations() -> dict:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_locations_from_model() -> list[dict] | None:
    """预留：向本地 Ollama 兼容后端请求结构化地点 JSON。

    后端未启动 / 解析失败时返回 None，调用方回落到预置示例数据。
    当前环境未运行本地模型，因此正常情况下不会拿到结果。
    """
    prompt = (
        "List 6 notable locations at or near SIAS University (西亚斯学院) "
        "in Xinzheng, Henan, China. Respond with a JSON array only; each item "
        "has fields name, name_zh, latitude, longitude, description."
    )
    payload = {
        "model": LOCAL_MODEL,
        "messages": [
            {"role": "system", "content": "You are a geography assistant. Respond with valid JSON only."},
            {"role": "user", "content": prompt},
        ],
    }
    try:
        req = urllib.request.Request(
            LOCAL_OLLAMA_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        text = body["choices"][0]["message"]["content"]
        return json.loads(text[text.find("["): text.rfind("]") + 1])
    except Exception:
        return None


def render_html(data: dict, locations: list[dict], from_model: bool) -> str:
    meta = data.get("_meta", {})
    center = meta.get("center", [34.4046, 113.7356])
    zoom = meta.get("zoom", 14)
    source_note = (
        "地点数据来自本地模型结构化输出（已接通后端）。"
        if from_model
        else "地点坐标为人工预置示例数据：当前本地模型后端不可用，待 Gemma 4 / Ollama 后端接通后由模型输出替换。"
    )
    locations_js = json.dumps(locations, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>阮依涵_C4D · 西亚斯周边交互式地图</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
  <style>
    html, body {{ margin: 0; height: 100%; font-family: system-ui, "Microsoft YaHei", sans-serif; }}
    #map {{ height: 100%; }}
    .banner {{
      position: absolute; top: 12px; left: 50%; transform: translateX(-50%);
      z-index: 1000; background: rgba(255,255,255,0.94); border: 1px solid #ddd;
      border-radius: 10px; padding: 10px 14px; max-width: 86%; box-shadow: 0 2px 10px rgba(0,0,0,.15);
      font-size: 13px; line-height: 1.5;
    }}
    .banner h1 {{ font-size: 15px; margin: 0 0 4px; }}
    .banner .note {{ color: #666; }}
  </style>
</head>
<body>
  <div class="banner">
    <h1>郑州西亚斯学院（SIAS University）周边地点地图 · C4D</h1>
    <div class="note">{source_note} 标记点 {len(locations)} 个，支持缩放与点击查看详情。</div>
  </div>
  <div id="map"></div>
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script>
    const locations = {locations_js};
    const map = L.map('map').setView({json.dumps(center)}, {zoom});
    L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
      attribution: '&copy; OpenStreetMap contributors'
    }}).addTo(map);
    locations.forEach(loc => {{
      const marker = L.marker([loc.latitude, loc.longitude]).addTo(map);
      marker.bindPopup(
        `<b>${{loc.name_zh || loc.name}}</b><br>` +
        `<span style="color:#666">${{loc.name || ''}}</span><br>` +
        `${{loc.description || ''}}<br>` +
        `<span style="font-size:12px;color:#888">坐标：${{loc.latitude}}, ${{loc.longitude}}</span>`
      );
      marker.bindTooltip(loc.name_zh || loc.name);
    }});
  </script>
</body>
</html>"""


def main() -> None:
    data = load_seed_locations()
    model_locations = build_locations_from_model()
    from_model = model_locations is not None
    locations = model_locations if from_model else data["locations"]
    html = render_html(data, locations, from_model)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"地图已生成：{OUT_PATH}")
    print(f"标记点：{len(locations)} 个；数据来源：{'local_model' if from_model else 'seed_manual'}")


if __name__ == "__main__":
    sys.exit(main())
