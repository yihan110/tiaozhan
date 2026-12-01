#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
洛必达回退极限引擎 (limit_fallback)

背景
----
solve.py 原先直接调用 sympy.limit()。在下列情况下它会返回未求值形式
(sympy.limit(...) 原样返回) 或抛异常，导致题目落到 UNVERIFIABLE/VOID：

  1. 未定式 0/0、oo/oo 且表达式含参数化结构，sympy 默认策略未命中；
  2. 含 Abs / Piecewise 造成分支不一致；
  3. 振荡型 (如 x^2*sin(1/x)) 在符号路径上耗时过长。

本模块提供 robust_limit()：按
    直接求解 -> 通分约简 -> 洛必达迭代 -> 级数展开 -> 数值抽样
逐级回退，并返回每一步的判定记录，供交付报告逐条引用（可复核）。

用法
----
    from limit_fallback import robust_limit
    r = robust_limit(expr, x, 0)
    r["value"]    # 最终极限值 (sympy 对象)
    r["method"]   # direct / simplify / lhopital#2 / series / numeric
    r["trace"]    # list[str]，每步的形态判定与结果
"""

import math

from sympy import (
    Abs, S, Symbol, diff, fraction, limit as sp_limit, nan, oo,
    series, simplify, together, zoo,
)

MAX_LHOPITAL = 4
NUMERIC_H = (1e-3, 1e-4, 1e-5, 1e-6)
NUMERIC_TOL = 1e-6


def _is_bad(value):
    """未求值 / 无定义 / 复数无穷 一律视为失败。"""
    if value is None:
        return True
    if value in (nan, zoo, S.NaN, S.ComplexInfinity):
        return True
    # sympy 在放弃时会原样返回 Limit 对象
    if value.__class__.__name__ in ("Limit", "Derivative", "Integral"):
        return True
    return False


def _is_inf(value):
    return value in (oo, -oo)


def _indeterminate_form(num_val, den_val):
    """识别 0/0 与 oo/oo。返回形态名或 None。"""
    if num_val == 0 and den_val == 0:
        return "0/0"
    if _is_inf(num_val) and _is_inf(den_val):
        return "oo/oo"
    return None


def _split_form(expr, var, point):
    """把 expr 拆成 num/den 并各自求值，用于判定未定式形态。"""
    try:
        num, den = fraction(together(expr))
        num_val = sp_limit(num, var, point)
        den_val = sp_limit(den, var, point)
    except Exception:
        return None, None, None, None
    return _indeterminate_form(num_val, den_val), num, den, (num_val, den_val)


def _numeric_probe(expr, var, point, direction=None):
    """数值抽样：两侧（或单侧）各取 4 个尺度，要求收敛且一致。"""
    def eval_at(xv):
        try:
            val = expr.subs(var, xv).evalf()
            return float(val)
        except Exception:
            return None

    def sweep(sign):
        vals = []
        for h in NUMERIC_H:
            v = eval_at(point + sign * h)
            if v is None or math.isnan(v) or math.isinf(v):
                return None
            vals.append(v)
        return vals

    if direction == "-":
        sides = [-1]
    elif direction == "+":
        sides = [1]
    else:
        sides = [-1, 1]

    finals = []
    for sign in sides:
        vals = sweep(sign)
        if vals is None:
            return None
        # 相邻尺度的差应随 h 收缩
        if abs(vals[-1] - vals[-2]) > max(NUMERIC_TOL, abs(vals[-1]) * 1e-3):
            return None
        finals.append(vals[-1])

    if len(finals) == 2:
        if abs(finals[0] - finals[1]) > max(NUMERIC_TOL, abs(finals[0]) * 1e-3):
            return None  # 左右不一致 => 极限不存在
    # 用高精度重建近似值
    guess = finals[0]
    for denom in (1, 2, 3, 4, 6):
        cand = S(round(guess * denom)) / denom
        if abs(float(cand) - guess) < 1e-4:
            return cand
    return S(str(round(guess, 9)))


def robust_limit(expr, var, point, direction=None):
    """带回退链的极限求解。

    返回 dict: {"value": sympy值或None, "method": str, "trace": list[str]}
    """
    trace = []
    dir_tag = f" [{direction}]" if direction else ""

    def attempt(e, tag):
        try:
            v = sp_limit(e, var, point, direction) if direction else sp_limit(e, var, point)
        except Exception as exc:
            trace.append(f"{tag}: 抛异常 {type(exc).__name__}")
            return None
        if _is_bad(v):
            trace.append(f"{tag}: 未求值")
            return None
        trace.append(f"{tag}: {v}")
        return v

    # ---- 步骤 1: 直接求解 ----
    v = attempt(expr, "direct")
    if v is not None:
        return {"value": v, "method": "direct", "trace": trace}

    # ---- 步骤 2: 通分约简后重试 ----
    try:
        simplified = simplify(together(expr))
        if simplified is not expr:
            v = attempt(simplified, "simplify(together)")
            if v is not None:
                return {"value": v, "method": "simplify", "trace": trace}
            expr = simplified
    except Exception:
        pass

    # ---- 步骤 3: 洛必达迭代 ----
    form, num, den, pair = _split_form(expr, var, point)
    trace.append(f"形态判定: {form or '非未定式'}" + (f" (num={pair[0]}, den={pair[1]})" if pair else ""))
    if form:
        cur_num, cur_den = num, den
        for i in range(1, MAX_LHOPITAL + 1):
            try:
                cur_num = diff(cur_num, var)
                cur_den = diff(cur_den, var)
                cand = simplify(cur_num / cur_den)
            except Exception as exc:
                trace.append(f"lhopital#{i}: 求导失败 {type(exc).__name__}")
                break
            v = attempt(cand, f"lhopital#{i}")
            if v is not None:
                return {"value": v, "method": f"lhopital#{i}", "trace": trace}
            nxt, n2, d2, _ = _split_form(cand, var, point)
            trace.append(f"lhopital#{i}: 形态 {nxt or '已非未定式'}")
            if not nxt:
                break
            cur_num, cur_den = n2, d2

    # ---- 步骤 4: 级数展开 ----
    try:
        s = series(expr, var, point, 8).removeO()
        v = attempt(simplify(s), "series")
        if v is not None:
            return {"value": v, "method": "series", "trace": trace}
    except Exception as exc:
        trace.append(f"series: 失败 {type(exc).__name__}")

    # ---- 步骤 5: 数值抽样 ----
    num_val = _numeric_probe(expr, var, point, direction)
    if num_val is not None:
        trace.append(f"numeric: 收敛到 {num_val}")
        return {"value": num_val, "method": "numeric", "trace": trace}

    trace.append("numeric: 未收敛（左右不一致或发散）")
    return {"value": None, "method": "failed", "trace": trace}


def limit_with_trace_latex(expr, var, point, direction=None):
    """便捷封装：返回 (latex 值, 方法名, 步骤列表)。"""
    from sympy import latex as sp_latex

    r = robust_limit(expr, var, point, direction)
    if r["value"] is None:
        return None, r["method"], r["trace"]
    return sp_latex(r["value"]), r["method"], r["trace"]
