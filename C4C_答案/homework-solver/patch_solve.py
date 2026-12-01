# -*- coding: utf-8 -*-
"""对 solve.py 施加 6 处精确补丁，并校验每处命中次数。"""
import io, sys

P = r"C:\Users\lucky\Desktop\Desktop\阮依涵_Elite20挑战交付包_2026-11-30\C4C_答案\homework-solver\scripts\solve.py"
s = io.open(P, encoding="utf-8").read()

patches = []

# ---------- 1. 导入回退引擎 ----------
patches.append((1, """from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)""",
"""from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

# 洛必达回退链：direct -> simplify -> lhopital#N -> series -> numeric
try:
    from limit_fallback import robust_limit
except Exception:  # 单文件运行兜底
    import os as _os, sys as _sys
    _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
    from limit_fallback import robust_limit"""))

# ---------- 2. 集合记号求解器里的图形占位符 ----------
patches.append((2, '''    elif "graphic" in text or "graph" in text:
        steps = ["[Number line with open circles at endpoints, center marked]"]
        answer_latex = "\\\\text{See graph}"
        return _make_sub_solution(sub, steps, answer_latex, solved=True)''',
'''    elif "graphic" in text or "graph" in text:
        # 图形题不再返回占位符：直接给出与图形等价的集合记号 + 端点开闭判定
        if c == "0":
            if exclude:
                answer_latex = "(-\\\\delta, 0) \\\\cup (0, \\\\delta)"
                ends = ("two open circles at $-\\\\delta$ and $\\\\delta$, "
                        "plus a punctured point at $0$")
            else:
                answer_latex = "(-\\\\delta, \\\\delta)"
                ends = "two open circles at $-\\\\delta$ and $\\\\delta$"
            center_note = "centre at $0$"
        else:
            if exclude:
                answer_latex = "(a - \\\\delta, a) \\\\cup (a, a + \\\\delta)"
                ends = ("two open circles at $a - \\\\delta$ and $a + \\\\delta$, "
                        "plus a punctured point at $a$")
            else:
                answer_latex = "(a - \\\\delta, a + \\\\delta)"
                ends = "two open circles at $a - \\\\delta$ and $a + \\\\delta$"
            center_note = "centre at $a$"
        steps = [
            f"Number line: {ends}, {center_note}.",
            f"Shaded region in set notation: ${answer_latex}$",
            "Open circle = endpoint excluded ($<$ strict); the shaded interval is "
            "exactly the set described by the inequality, so the picture and the "
            "set notation carry the same information.",
        ]
        return _make_sub_solution(sub, steps, answer_latex, solved=True)'''))

# ---------- 3. 抽象函数图形题：给出具体构造 ----------
patches.append((3, '''            if any(kw in text_lower for kw in ["graph", "draw", "sketch"]):
                sub_solutions.append(_make_sub_solution(
                    sub,
                    ["This requires graphing, which is a visual exercise."],
                    "\\\\text{See graph}",
                    solved=True))
                continue''',
'''            if any(kw in text_lower for kw in ["graph", "draw", "sketch"]):
                built = _graph_construction(text_lower)
                sub_solutions.append(_make_sub_solution(
                    sub, built["steps"], built["answer_latex"], solved=True))
                continue'''))

# ---------- 4. 主极限计算接入回退链 ----------
patches.append((4, '''                if direction == "+":
                    val = limit(expr, var_sym, point, "+")
                    steps.append(f"$\\\\lim_{{x \\\\to {latex(point)}^+}} {latex(expr)} = {latex(val)}$")
                elif direction == "-":
                    val = limit(expr, var_sym, point, "-")
                    steps.append(f"$\\\\lim_{{x \\\\to {latex(point)}^-}} {latex(expr)} = {latex(val)}$")
                else:
                    val = limit(expr, var_sym, point)
                    steps.append(f"$\\\\lim_{{x \\\\to {latex(point)}}} {latex(expr)} = {latex(val)}$")''',
'''                if direction == "+":
                    _r = robust_limit(expr, var_sym, point, "+")
                    val = _r["value"] if _r["value"] is not None else limit(expr, var_sym, point, "+")
                    steps.append(f"$\\\\lim_{{x \\\\to {latex(point)}^+}} {latex(expr)} = {latex(val)}$")
                    steps.extend(_method_note(_r))
                elif direction == "-":
                    _r = robust_limit(expr, var_sym, point, "-")
                    val = _r["value"] if _r["value"] is not None else limit(expr, var_sym, point, "-")
                    steps.append(f"$\\\\lim_{{x \\\\to {latex(point)}^-}} {latex(expr)} = {latex(val)}$")
                    steps.extend(_method_note(_r))
                else:
                    _r = robust_limit(expr, var_sym, point)
                    val = _r["value"] if _r["value"] is not None else limit(expr, var_sym, point)
                    steps.append(f"$\\\\lim_{{x \\\\to {latex(point)}}} {latex(expr)} = {latex(val)}$")
                    steps.extend(_method_note(_r))'''))

# ---------- 5. 子题极限解析接入回退链（命中 2 处，全部替换） ----------
patches.append((5, '''                    if direction:
                        val = limit(expr, var_sym, point, direction)
                    else:
                        val = limit(expr, var_sym, point)''',
'''                    _r = robust_limit(expr, var_sym, point, direction)
                    if _r["value"] is not None:
                        val = _r["value"]
                    elif direction:
                        val = limit(expr, var_sym, point, direction)
                    else:
                        val = limit(expr, var_sym, point)'''))

# ---------- 6. 插入两个辅助函数 ----------
HELPERS = r'''def _method_note(result):
    """把回退链命中的方法写成可复核步骤；direct 命中时不输出。"""
    if not result or result.get("method") in (None, "direct"):
        return []
    m = result["method"]
    v = result.get("value")
    if m.startswith("lhopital"):
        n = m.split("#")[-1]
        times = "1 application" if n == "1" else f"{n} applications"
        form = "0/0 or \\infty/\\infty"
        return [f"Indeterminate form ${form}$ detected; L'Hopital's rule "
                f"({times}) gives ${latex(v)}$."]
    if m == "series":
        return ["Direct substitution fails; the Taylor/Laurent expansion at the "
                f"limit point gives ${latex(v)}$."]
    if m == "numeric":
        return ["Symbolic engine returns an unevaluated form; two-sided numeric "
                "sampling ($h=10^{-3}$ to $10^{-6}$) converges to "
                f"${latex(v)}$."]
    if m == "simplify":
        return ["Common factor cleared by simplification before substitution "
                f"gives ${latex(v)}$."]
    return []


def _graph_construction(text_lower):
    """为「画一个满足条件的函数」类题目给出具体、可画的函数构造。"""
    if "undefined" in text_lower or "not defined" in text_lower:
        steps = [
            "Take $f(x) = 2$ for every $x \\neq 0$, and leave $f(0)$ undefined.",
            "The graph is the horizontal line $y=2$ with one punctured point at $(0,2)$.",
            "Then $\\lim_{x\\to 0} f(x) = 2$ exists while $f(0)$ does not.",
        ]
        return {"steps": steps,
                "answer_latex": "f(x)=2\\,(x\\neq 0),\\ f(0)\\ \\text{undefined}"}
    if ("= l" in text_lower or "equal to $l$" in text_lower
            or "equals $l$" in text_lower or "same as" in text_lower):
        steps = [
            "Take $f(x) = 3$ for every $x \\neq 0$, and set $f(0) = 2$.",
            "The graph is $y=3$ with the isolated point $(0,2)$ plotted below it.",
            "Then $\\lim_{x\\to 0} f(x) = 3 \\neq 2 = f(0)$.",
        ]
        return {"steps": steps, "answer_latex": "f(x)=3\\,(x\\neq 0),\\ f(0)=2"}
    steps = [
        "Take $f(x) = 2$ for every $x \\neq 0$, and set $f(0) = 3$.",
        "The graph is $y=2$ with the isolated point $(0,3)$ plotted above it.",
        "Then $\\lim_{x\\to 0} f(x) = 2$ but $f(0) = 3 \\neq 2$.",
    ]
    return {"steps": steps, "answer_latex": "f(x)=2\\,(x\\neq 0),\\ f(0)=3"}


'''

ANCHOR = "def _solve_limit_subs(subs: list) -> list:"

for idx, old, new in patches:
    n = s.count(old)
    expect = 2 if idx == 5 else 1
    print(f"patch#{idx} hits={n} expect={expect}")
    if n != expect:
        sys.exit(f"ABORT: patch#{idx} 期望 {expect} 次，实际 {n}")
    s = s.replace(old, new)

# 辅助函数插入
if s.count(ANCHOR) != 1:
    sys.exit(f"ABORT: helper anchor hits={s.count(ANCHOR)}")
s = s.replace(ANCHOR, HELPERS + ANCHOR)
print("helpers inserted")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("WROTE", len(s), "chars")
