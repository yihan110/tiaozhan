# -*- coding: utf-8 -*-
"""把 _solve_ed_computation_sub 的静默 except 换成打印 traceback（只在内存里改），
不动 scripts/solve.py，直接拿到 P4(a)/(b)/(c) 的真实异常。"""
import io
import json
import re
import sys
import traceback

sys.path.insert(0, "scripts")
import solve  # noqa: E402

src = io.open("scripts/solve.py", encoding="utf-8").read()
start = src.index("def _solve_ed_computation_sub(")
end = src.index('无法解析 ε-δ 计算子题")', start) + len('无法解析 ε-δ 计算子题")')
fn_src = src[start:end]

patched = fn_src.replace(
    "        except Exception:\n            pass",
    "        except Exception as _e:\n"
    "            print('>>> 内部异常:', repr(_e))\n"
    "            traceback.print_exc()",
)
print("替换处数:", fn_src.count("except Exception:\n            pass"))
print("正则能否匹配 sub a:")
m = re.search(r"f\(x\).*?within\s+" + solve._NUM_TOKEN + r"\s+of\s+" + solve._NUM_TOKEN,
              "Find all the positive numbers $x$ such that $f(x)$ is within 1 of 9.".lower())
print("  m =", m.groups() if m else None)

ns = dict(solve.__dict__)
exec(compile(patched, "<ed_sub>", "exec"), ns)
fn = ns["_solve_ed_computation_sub"]

probs = json.load(io.open("test_cases/test1_output_v3/2_parsed.json", encoding="utf-8"))
p = [q for q in probs if q.get("id") == "P4"][0]
var, f_expr = solve.extract_function_definition(p["text"], p.get("math_expressions", []))

for s in p.get("sub_problems", []):
    print("\n=== SUB", s.get("id"), "===", s["text"][:80])
    try:
        r = fn(s, var, f_expr)
        print("  solved=", r.get("solved"), "| answer=", r.get("answer_latex"), "| reason=", r.get("reason"))
    except Exception:
        traceback.print_exc()
