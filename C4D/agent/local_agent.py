"""C4D 本地大模型 Agent —— 主程序

运行方式：
    python local_agent.py doctor               # 探测本机可用的推理后端
    python local_agent.py chat "你的问题"       # 单轮对话（自动带记忆）
    python local_agent.py demo                 # 四轮演示，跑完写日志
    python local_agent.py skill note_triage --text "..."   # 直接调技能（不经过模型）

为什么写成"后端可插拔"：
    本地部署最大的不确定性是"模型能不能跑起来"。把 llama.cpp / Ollama / LM Studio
    三种后端统一成一个 complete(prompt) 接口，任何一层可用即可工作；
    全部不可用时退化为 rule_based，程序不崩、日志如实记录退化原因。
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from memory_store import MemoryStore
from skills.builtin_skills import SKILLS, call_skill, skill_manifest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(ROOT, "runtime", "models")
LOG_DIR = os.path.join(ROOT, "logs")
MEM_DIR = os.path.join(ROOT, "memory")
os.makedirs(LOG_DIR, exist_ok=True)

MEM = MemoryStore(MEM_DIR)
TURN_LOG = os.path.join(LOG_DIR, "turns.jsonl")


# ---------------- 后端探测 ----------------

def _find_gguf() -> str | None:
    if not os.path.isdir(MODEL_DIR):
        return None
    for name in sorted(os.listdir(MODEL_DIR)):
        if name.endswith(".gguf"):
            p = os.path.join(MODEL_DIR, name)
            if os.path.getsize(p) > 100 * 1024 * 1024:   # 小于 100MB 视为未下载完
                return p
    return None


class LocalLlamaBackend:
    """llama.cpp Python 绑定，纯 CPU 推理。"""
    name = "llama_cpp"

    def __init__(self, model_path: str):
        from llama_cpp import Llama
        self.model_path = model_path
        self.llm = Llama(
            model_path=model_path,
            n_ctx=2048,
            n_threads=max(2, (os.cpu_count() or 4) - 1),
            verbose=False,
        )

    def complete(self, prompt: str, max_tokens: int = 320) -> str:
        out = self.llm(
            prompt,
            max_tokens=max_tokens,
            temperature=0.2,
            top_p=0.9,
            repeat_penalty=1.18,   # v1 没有这个参数，0.5B 模型会用逗号无限循环
            stop=["\n\n\n", "<|im_end|>", "\n理由：", "\n用户：", "\n助手："],
        )
        return out["choices"][0]["text"].strip()


def _probe_ollama() -> tuple[str, str] | None:
    """探测本机 Ollama 服务是否在线。

    题目指定 Gemma 4 家族（gemma4:e2b / e4b / 26b / 31b）；默认对齐最小的
    gemma4:e2b（纯 CPU / 老设备可跑）。可通过环境变量覆盖：
      OLLAMA_HOST   服务地址，默认 http://127.0.0.1:11434
      OLLAMA_MODEL  模型标签，默认 gemma4:e2b
    探测到已拉取模型列表时，优先选列表里的 gemma4 标签，避免硬拉未下载的模型。
    """
    host = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
    want = os.environ.get("OLLAMA_MODEL", "gemma4:e2b")
    try:
        req = urllib.request.Request(f"{host}/api/tags", headers={"User-Agent": "c4d-agent"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            tags = json.loads(resp.read().decode("utf-8"))
        names = [m.get("name", "") for m in tags.get("models", []) if m.get("name")]
        model = want
        if names:
            gemma = [n for n in names if n.startswith("gemma4")]
            model = want if want in names else (gemma[0] if gemma else names[0])
        return host, model
    except Exception:
        return None


class OllamaBackend:
    """Ollama 本地服务后端，走原生 /api/generate，纯标准库无第三方依赖。"""
    name = "ollama"

    def __init__(self, model: str, host: str):
        self.model = model
        self.host = host

    def complete(self, prompt: str, max_tokens: int = 512) -> str:
        # Gemma4 自带思考链，思考会先占一段 token；预算给足，避免结论被截断成空串。
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.2, "num_predict": max_tokens},
        }
        req = urllib.request.Request(
            f"{self.host}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "c4d-agent"},
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        return (body.get("response") or "").strip()


class RuleBackend:
    """兜底：没有模型时用关键词规则路由技能，保证程序可运行。"""
    name = "rule_based"

    def complete(self, prompt: str, max_tokens: int = 320) -> str:
        user_part = prompt.split("用户：")[-1] if "用户：" in prompt else prompt
        # 告别与回忆问句不触发技能，与 rule_route 的前置判断保持一致
        if re.search(r"再见|拜拜|告辞|先到这里|今天先|结束对话|退下", user_part):
            return json.dumps({"skill": "__goodbye__", "args": {}}, ensure_ascii=False)
        if re.search(r"刚才|之前|上一次|我让你", user_part):
            return "（回忆类问句，不触发技能；相关历史见记忆召回）"
        skill = None
        if any(w in user_part for w in ("分拣", "整理", "归类", "待办")):
            skill = "note_triage"
        elif any(w in user_part for w in ("卡片", "记忆卡", "背诵", "复习")):
            skill = "study_card"
        if skill:
            return json.dumps({"skill": skill, "args": {"text": user_part}}, ensure_ascii=False)
        return "（当前无可用模型，规则后端无法回答开放式问题）"


def detect_backend(verbose: bool = False) -> tuple[object | None, dict]:
    info: dict = {"candidates": []}
    gguf = _find_gguf()
    info["gguf_found"] = gguf

    # 1) llama.cpp Python 绑定（本地 GGUF，纯 CPU）
    if gguf:
        info["candidates"].append("llama_cpp")
        try:
            be = LocalLlamaBackend(gguf)
            info["selected"] = "llama_cpp"
            info["backend_error"] = None
            if verbose:
                print(f"[backend] llama_cpp OK, model={os.path.basename(gguf)}")
            return be, info
        except Exception as e:
            info["backend_error"] = f"{type(e).__name__}: {e}"
    else:
        info["backend_error"] = "no gguf model found under runtime/models"

    # 2) Ollama 本地服务（题目推荐方式，对齐 Gemma 4 家族）
    info["candidates"].append("ollama")
    probe = _probe_ollama()
    if probe:
        host, model = probe
        try:
            be = OllamaBackend(model, host)
            info["selected"] = "ollama"
            info["ollama_model"] = model
            info["ollama_host"] = host
            info["ollama_error"] = None
            if verbose:
                print(f"[backend] ollama OK, model={model}")
            return be, info
        except Exception as e:
            info["ollama_error"] = f"{type(e).__name__}: {e}"
    else:
        info["ollama_error"] = "ollama service unreachable on 127.0.0.1:11434"

    if verbose:
        print(f"[backend] llama_cpp unavailable: {info['backend_error']}")
        print(f"[backend] ollama unavailable: {info['ollama_error']}")
        print("[backend] falling back to rule_based")
    info["selected"] = "rule_based"
    return RuleBackend(), info


# ---------------- 提示词与工具调用 ----------------

def build_prompt(user_text: str, recalled: list[dict]) -> str:
    ident = MEM.identity()
    mem_block = "\n".join(f"- [{r['ts'][:10]}] {r['summary']}" for r in recalled) or "（无相关历史）"
    return f"""你是{ident['name']}的{ident['role']}，在本地离线运行。
偏好：{'；'.join(ident['preferences'])}

{skill_manifest()}

相关历史记忆：
{mem_block}

规则：如果用户的请求属于某个技能，只输出一行 JSON，格式 {{"skill":"技能名","args":{{...}}}}，不要输出别的字。
如果不需要技能，直接用中文回答。

用户：{user_text}
助手："""


def _extract_json_objects(text: str) -> list[str]:
    """按花括号配平抠出所有候选 JSON 片段。

    v1 用的是正则 \\{.*\\}（贪婪）——实测发现模型会先输出一个 JSON 再说一段中文解释，
    贪婪匹配把两者吞在一起导致 json.loads 报错，工具调用被静默降级成普通回答。
    改成逐字符配平 + 字符串感知（JSON 字符串里的花括号不算深度），
    这样"JSON 后面跟废话"和"一句话里嵌了 JSON"都能正确切开。
    """
    out: list[str] = []
    depth = 0
    start = -1
    in_str = False
    esc = False
    for i, ch in enumerate(text):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            if depth > 0:
                depth -= 1
                if depth == 0 and start >= 0:
                    out.append(text[start:i + 1])
                    start = -1
    return out


def parse_tool_call(text: str) -> dict | None:
    """从模型输出里找出第一个合法的能力调用。"""
    for cand in _extract_json_objects(text):
        try:
            obj = json.loads(cand)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and obj.get("skill") in SKILLS:
            obj.setdefault("args", {})
            if isinstance(obj["args"], dict):
                return obj
    return None


def sanitize_output(text: str) -> str:
    """压掉小模型的退化解：同一字符连续重复超过 8 次视为崩塌，截断到重复之前。"""
    m = re.search(r"(.)\1{7,}", text)
    if m:
        return text[:m.start()].rstrip(" ，,。") + "……（已截断：检测到重复退化）"
    return text.strip()


def strip_json_echo(text: str) -> str:
    """把回答里残留的 JSON 片段剥掉。

    v2 实测：模型没给出合法调用时，原始输出会被原样当回答回显给用户，
    例如 '{"skill":"tool:note_triage","args":{...}} 依据提供的技能……'。
    这种回答对用户毫无意义，所以剥掉花括号块再交付。
    """
    prev = None
    out = text
    while prev != out:
        prev = out
        out = re.sub(r"\{[^{}]*\}", "", out)
    out = re.sub(r"[ \t]+", " ", out)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip() or "（模型未产出可用内容）"


def rule_route(user_text: str) -> dict | None:
    """确定性路由兜底：意图词命中就走对应技能，不依赖模型输出。

    为什么需要它：0.5B 模型实测无法稳定生成合法 JSON——会拼接两个对象、
    留尾随逗号、把技能名写成 "tool:note_triage"。这些输出 parse_tool_call
    一律拒绝（这是对的，不能猜），但拒绝之后整条技能链路就断了。
    规则兜底把"模型优先、规则兜底"落成两层：模型给得出合法调用就用模型，
    给不出就按意图词匹配。这条路径完全可解释、可复现，也让 L3_skill_usage
    记录的是真实发生的技能调用，而不是模型是否恰好吐对了格式。
    """
    t = user_text.strip()
    # 告别 / 结束对话：不调技能，走专门的告别分支
    if re.search(r"再见|拜拜|告辞|先到这里|今天先|结束对话|退下|谢谢[，,]?拜拜|聊到这", t):
        return {"skill": "__goodbye__", "args": {}}
    # 回忆类问句要排除：它问的是"刚才做了什么"，不是要再执行一次
    if re.search(r"刚才|之前|上一次|我让你", t):
        return None
    parts = re.split(r"[：:]", t, maxsplit=1)
    payload = parts[1].strip() if len(parts) == 2 else t
    if re.search(r"分拣|整理.{0,4}笔记|待办|归类", t):
        return {"skill": "note_triage", "args": {"text": payload}}
    if re.search(r"记忆卡片|做成卡片|卡片|抽.{0,2}概念", t):
        return {"skill": "study_card", "args": {"text": payload, "max_cards": 5}}
    return None


# ---------------- 一轮对话 ----------------

def one_turn(user_text: str, backend, backend_info: dict, log: bool = True) -> dict:
    ts = datetime.now().isoformat(timespec="seconds")
    recalled = MEM.recall(user_text, k=3)
    prompt = build_prompt(user_text, recalled)

    raw = backend.complete(prompt)
    tool = parse_tool_call(raw)
    decided_by = "model" if tool else None

    if not tool:
        # 模型没给出合法调用（0.5B 常见：拼两个对象、尾随逗号、技能名写成 "tool:xxx"）
        # 退到确定性规则路由，避免整条技能链路断掉
        tool = rule_route(user_text)
        if tool:
            decided_by = "rule_fallback"

    result = None
    if tool and tool["skill"] == "__goodbye__":
        answer = "好的，今天就到这里。需要时再叫我，本轮记录已存入本地记忆。"
        route = "goodbye"
        result = {"ok": True, "note": "goodbye"}
    elif tool:
        result = call_skill(tool["skill"], tool.get("args") or {})
        answer = json.dumps(result, ensure_ascii=False)
        route = f"tool:{tool['skill']}"
        if decided_by == "rule_fallback":
            route += "(rule)"
    else:
        answer = strip_json_echo(sanitize_output(raw))
        route = "direct"

    real_skill = tool["skill"] if (tool and tool["skill"] != "__goodbye__") else None
    MEM.add_turn("user", user_text, {"route": route})
    MEM.add_turn("assistant", answer, {"route": route, "backend": backend.name})
    MEM.add_episode(
        summary=f"用户：{user_text[:60]}｜处理：{route}",
        tags=re.findall(r"[\u4e00-\u9fff]{2}", user_text)[:4],
        skill=real_skill,
        outcome="error" if (result or {}).get("error") else "ok",
    )

    rec = {
        "ts": ts,
        "backend": backend.name,
        "model": backend_info.get("ollama_model") or os.path.basename(backend_info.get("gguf_found") or "") or None,
        "user": user_text,
        "recalled": [r["summary"] for r in recalled],
        "raw_model_output": raw,
        "route": route,
        "answer": answer,
    }
    if log:
        with open(TURN_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


# ---------------- CLI ----------------

DEMO_TURNS = [
    "帮我分拣一下今天的笔记：明天要交 C4D demo；熵是信息量的期望值；记得改相对路径；哈哈好累；下周整理 AI 日志",
    "把这些做成记忆卡片：熵是信息量的期望值。条件概率是指在已知事件发生的前提下另一事件发生的概率。过拟合是指模型在训练集表现好但在测试集差。",
    "我刚才让你分拣了什么？",          # 考记忆召回
    "谢谢，今天先到这里。",
]


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] == "doctor":
        be, info = detect_backend(verbose=True)
        print(json.dumps({k: v for k, v in info.items() if k != "candidates"}, ensure_ascii=False, indent=2))
        print("memory stats:", json.dumps(MEM.stats(), ensure_ascii=False))
        return

    if args[0] == "skill":
        name = args[1]
        text = ""
        if "--text" in args:
            text = args[args.index("--text") + 1]
        print(json.dumps(call_skill(name, {"text": text}), ensure_ascii=False, indent=2))
        return

    if args[0] == "chat":
        be, info = detect_backend(verbose=True)
        rec = one_turn(" ".join(args[1:]), be, info)
        print(rec["answer"])
        return

    if args[0] == "demo":
        be, info = detect_backend(verbose=True)
        print(f"backend={be.name} model={info.get('gguf_found')}\n")
        for i, t in enumerate(DEMO_TURNS, 1):
            rec = one_turn(t, be, info)
            print(f"--- turn {i} ---")
            print("用户:", t)
            print("路由:", rec["route"], "| 召回:", rec["recalled"])
            print("模型原始输出:", rec["raw_model_output"][:200].replace("\n", " "))
            print("最终回答:", rec["answer"][:300])
            print()
        print("memory stats:", json.dumps(MEM.stats(), ensure_ascii=False))
        return

    print(__doc__)


if __name__ == "__main__":
    main()
