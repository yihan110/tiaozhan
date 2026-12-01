# -*- coding: utf-8 -*-
"""复现 P4 子题 (a)/(b) 的真实异常，打印 traceback。"""
import io
import json
import sys
import traceback

sys.path.insert(0, "scripts")
import solve  # noqa: E402
from sympy import latex, solve as sp_solve, symbols  # noqa: E402

probs = json.load(io.open("test_cases/test1_output_v3/2_parsed.json", encoding="utf-8"))
p = [q for q in probs if (q.get("id") or q.get("problem_id")) == "P4"][0]

fd = solve.extract_function_definition(p["text"], p.get("math_expressions", []))
print("func_def =", fd)
if fd:
    var, f_expr = fd
    print("var =", repr(var), type(var))
    print("f_expr =", repr(f_expr), type(f_expr))

    subs = {s.get("id") or s.get("problem_id"): s for s in p.get("sub_problems", [])}

    # ---- 子题 (a) ----
    sa = subs["a"]
    eps = solve._parse_num("1")
    L = solve._parse_num("9")
    print("\n(a) eps=", eps, "L=", L)
    try:
        print("solve(f-L+eps) =", sp_solve(f_expr - (L - eps), var))
        print("solve(f-L-eps) =", sp_solve(f_expr - (L + eps), var))
        print("nice(lb) =", solve._nice_num(min([s for s in sp_solve(f_expr - (L - eps), var) if s.is_real and s > 0])))
        print("latex ok =", latex(solve._nice_num(min([s for s in sp_solve(f_expr - (L - eps), var) if s.is_real and s > 0]))))
    except Exception:
        traceback.print_exc()

    # ---- 子题 (b) ----
    sb = subs["b"]
    print("\n(b) a_val=", solve._parse_num("3"), "eps=", solve._parse_num("1"), "L=", solve._parse_num("9"))
    try:
        a_val, eps2, L2 = solve._parse_num("3"), solve._parse_num("1"), solve._parse_num("9")
        bp = sp_solve(f_expr - (L2 + eps2), var)
        bm = sp_solve(f_expr - (L2 - eps2), var)
        print("bp=", bp, "bm=", bm)
        dists = [abs(s - a_val) for s in bp + bm if s.is_real]
        print("dists=", dists)
        dv = solve._nice_num(min(dists))
        print("dv=", dv, "latex=", latex(dv), "float=", float(dv))
        print("full answer_latex =", '\\delta = %s \\approx %.6f' % (latex(dv), float(dv)))
    except Exception:
        traceback.print_exc()

    # ---- 子题 (c) 分式 ----
    sc = subs["c"]
    print("\n(c) raw text:", sc["text"])
    print("    parse 1/2 ->", solve._parse_num("$1/2$"))
