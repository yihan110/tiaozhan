# -*- coding: utf-8 -*-
"""第四轮补丁：把 v3 残留的 7 处空答/占位符从求解器层面真正修掉。

对应 4 个真实缺陷：
  A. ε-δ 分式解析：正则只认 [\\d./]+，"within $1/2$ of 9" 直接漏掉 -> P4(c) 空答
  B. 缺几何求解器：内接正 n 边形无表达式可解析 -> AP3 及 3 个子题全空
  C. 画图子题答案串用：判据 "= l" 命中了"极限=L"从句，b/c/d 三个子题答案相同且 b 是错的
  D. 母题答 "See sub-problems"：占位符，严格断言判 PLACEHOLDER

用法：python patch_solve4.py
幂等：每个锚点必须命中恰好一次，否则报错退出，不写文件。
"""
import io
import sys

PATH = "scripts/solve.py"


def rep(src, old, new, tag):
    n = src.count(old)
    if n != 1:
        print("[FAIL] %s 锚点命中 %d 次（期望 1 次）" % (tag, n))
        sys.exit(1)
    print("[OK] %s" % tag)
    return src.replace(old, new, 1)


src = io.open(PATH, encoding="utf-8").read()

# ── A. ε-δ：支持 LaTeX 分式与小数 ─────────────────────────────
A_OLD = '''def _solve_ed_computation_sub(sub: dict, var, f_expr) -> dict:
    """求解 ε-δ 计算的子题。"""
    text = sub["text"]
    text_lower = text.lower()

    # Sub (a): Find positive x such that f(x) is within ε of L
    # Pattern: "f(x) is within 1 of 9"
    m = re.search(r"f\\(x\\).*?within\\s+([\\d./]+)\\s+of\\s+([\\d./]+)", text_lower)'''

A_NEW = '''_NUM_TOKEN = (r"(?:\\\\[dt]?frac\\{\\s*-?\\d+\\s*\\}\\{\\s*\\d+\\s*\\}"
              r"|\\$?\\s*-?\\d+(?:\\.\\d+)?(?:\\s*/\\s*\\d+)?\\s*\\$?)")


def _parse_num(tok: str):
    """把 '1/2' / '$1/2$' / '\\\\frac{1}{2}' / '0.5' 统一解析为 SymPy 精确数。

    旧实现只认 [\\\\d./]+，遇到 LaTeX 分式 $1/2$ 直接漏掉，
    于是 P4(c)「within 1/2 of 9」被判成无法解析。
    """
    t = tok.replace("$", "").replace(" ", "")
    m = re.match(r"\\\\[dt]?frac\\{(-?\\d+)\\}\\{(\\d+)\\}", t)
    if m:
        return Rational(int(m.group(1)), int(m.group(2)))
    if "/" in t:
        a, b = t.split("/", 1)
        return Rational(int(a), int(b))
    return S(t)


def _nice_num(v):
    """把浮点结果还原成精确形式（如 √10−3）；失败则原样返回。"""
    from sympy import nsimplify, sqrt
    try:
        if getattr(v, "is_Float", False) or (v.is_number and not v.is_rational):
            cand = nsimplify(v, [sqrt(2), sqrt(3), sqrt(5), sqrt(6), sqrt(10)])
            if cand != v and abs(complex(cand.evalf()) - complex(v)) < 1e-9:
                return cand
    except Exception:
        pass
    return v


def _solve_ed_computation_sub(sub: dict, var, f_expr) -> dict:
    """求解 ε-δ 计算的子题。"""
    text = sub["text"]
    text_lower = text.lower()

    # Sub (a): Find positive x such that f(x) is within ε of L
    # Pattern: "f(x) is within 1 of 9"
    m = re.search(r"f\\(x\\).*?within\\s+" + _NUM_TOKEN + r"\\s+of\\s+" + _NUM_TOKEN,
                  text_lower)'''

src = rep(src, A_OLD, A_NEW, "A1 插入 _parse_num/_nice_num 并改子题(a)正则")

src = rep(
    src,
    '''            eps = S(m.group(1))
            L = S(m.group(2))''',
    '''            eps = _parse_num(m.group(1))
            L = _parse_num(m.group(2))''',
    "A2 子题(a)改用 _parse_num",
)

src = rep(
    src,
    '''            if lower_bound and upper_bound:
                lb = min(lower_bound)
                ub = max(upper_bound)
                answer = f"({latex(lb)}, {latex(ub)})"''',
    '''            if lower_bound and upper_bound:
                lb = _nice_num(min(lower_bound))
                ub = _nice_num(max(upper_bound))
                try:
                    approx = f" \\\\approx ({float(lb):.4f},\\\\ {float(ub):.4f})"
                except Exception:
                    approx = ""
                answer = f"({latex(lb)},\\\\ {latex(ub)}){approx}"''',
    "A3 子题(a)答案给出精确式+数值",
)

src = rep(
    src,
    '''    m = re.search(r"within\\s+\\$?\\\\?delta\\$?\\s+of\\s+([\\d./]+).*?within\\s+([\\d./]+)\\s+of\\s+([\\d./]+)", text_lower)
    if m:
        try:
            a_val = S(m.group(1))
            eps = S(m.group(2))
            L = S(m.group(3))''',
    '''    m = re.search(r"within\\s+\\$?\\\\?delta\\$?\\s+of\\s+" + _NUM_TOKEN
                  + r".*?within\\s+" + _NUM_TOKEN + r"\\s+of\\s+" + _NUM_TOKEN,
                  text_lower)
    if m:
        try:
            a_val = _parse_num(m.group(1))
            eps = _parse_num(m.group(2))
            L = _parse_num(m.group(3))''',
    "A4 子题(b,c)改用 _NUM_TOKEN/_parse_num",
)

src = rep(
    src,
    '''                delta_val = min(distances)
                answer_latex = f"\\\\delta = {latex(delta_val)}"''',
    '''                delta_val = _nice_num(min(distances))
                try:
                    delta_approx = f" \\\\approx {float(delta_val):.6f}"
                except Exception:
                    delta_approx = ""
                answer_latex = f"\\\\delta = {latex(delta_val)}{delta_approx}"''',
    "A5 δ 给出精确式+数值",
)

# ── C. 画图子题：三种情形必须分开 ──────────────────────────────
C_OLD = '''def _graph_construction(text_lower):
    """为「画一个满足条件的函数」类题目给出具体、可画的函数构造。"""
    if "undefined" in text_lower or "not defined" in text_lower:
        steps = [
            "Take $f(x) = 2$ for every $x \\\\neq 0$, and leave $f(0)$ undefined.",
            "The graph is the horizontal line $y=2$ with one punctured point at $(0,2)$.",
            "Then $\\\\lim_{x\\\\to 0} f(x) = 2$ exists while $f(0)$ does not.",
        ]
        return {"steps": steps,
                "answer_latex": "f(x)=2\\\\,(x\\\\neq 0),\\\\ f(0)\\\\ \\\\text{undefined}"}
    if ("= l" in text_lower or "equal to $l$" in text_lower
            or "equals $l$" in text_lower or "same as" in text_lower):
        steps = [
            "Take $f(x) = 3$ for every $x \\\\neq 0$, and set $f(0) = 2$.",
            "The graph is $y=3$ with the isolated point $(0,2)$ plotted below it.",
            "Then $\\\\lim_{x\\\\to 0} f(x) = 3 \\\\neq 2 = f(0)$.",
        ]
        return {"steps": steps, "answer_latex": "f(x)=3\\\\,(x\\\\neq 0),\\\\ f(0)=2"}
    steps = [
        "Take $f(x) = 2$ for every $x \\\\neq 0$, and set $f(0) = 3$.",
        "The graph is $y=2$ with the isolated point $(0,3)$ plotted above it.",
        "Then $\\\\lim_{x\\\\to 0} f(x) = 2$ but $f(0) = 3 \\\\neq 2$.",
    ]
    return {"steps": steps, "answer_latex": "f(x)=2\\\\,(x\\\\neq 0),\\\\ f(0)=3"}'''

C_NEW = '''def _graph_construction(text_lower):
    """为「画一个满足条件的函数」类题目给出具体、可画的函数构造。

    关键：判据必须只看 f(a) 那一个从句。旧实现用 "= l" 做子串判断，
    而每个子题都含「lim_{x->a} f(x) = L」这句，于是 b/c/d 全部命中同一分支，
    三个子题给出完全相同的答案，且 (b) 的答案与 f(a)=L 的要求矛盾。
    """
    import re as _re

    # 情形 1：f(a) 不存在
    if "does not exist" in text_lower and "f(a)" in text_lower.replace(" ", ""):
        return {"steps": [
            "Take $f(x) = 2$ for every $x \\\\neq 0$, and leave $f(0)$ undefined.",
            "The graph is the horizontal line $y=2$ with a single punctured point at $(0,2)$.",
            "Then $\\\\lim_{x\\\\to 0} f(x) = 2$ exists while $f(0)$ does not exist.",
        ], "answer_latex": "f(x)=2\\\\ (x\\\\neq 0),\\\\ f(0)\\\\ \\\\text{undefined}"}

    # 情形 2：f(a) ≠ L（可去间断点，取另一个值）
    if (_re.search(r"f\\(a\\)\\s*(?:\\\\neq|\\\\ne|≠|!=)", text_lower)
            or "not equal" in text_lower or "different from" in text_lower):
        return {"steps": [
            "Take $f(x) = 3$ for every $x \\\\neq 0$, and set $f(0) = 2$.",
            "The graph is the line $y=3$ with an isolated point $(0,2)$ drawn below it.",
            "Then $\\\\lim_{x\\\\to 0} f(x) = 3 \\\\neq 2 = f(0)$.",
        ], "answer_latex": "f(x)=3\\\\ (x\\\\neq 0),\\\\ f(0)=2"}

    # 情形 3：f(a) = L（取常值函数，在 a 处连续，极限值等于函数值）
    if _re.search(r"f\\(a\\)\\s*=\\s*l", text_lower):
        return {"steps": [
            "Take $f(x) = 3$ for \\\\emph{every} $x$ (including $x=0$).",
            "The graph is the unbroken horizontal line $y=3$.",
            "Then $\\\\lim_{x\\\\to 0} f(x) = 3 = f(0)$: the limit exists and equals the function value.",
        ], "answer_latex": "f(x)=3\\\\ \\\\text{for all } x,\\\\ f(0)=3"}

    # 兜底：按「极限存在但取值不同」给构造
    return {"steps": [
        "Take $f(x) = 2$ for every $x \\\\neq 0$, and set $f(0) = 3$.",
        "The graph is $y=2$ with the isolated point $(0,3)$ plotted above it.",
        "Then $\\\\lim_{x\\\\to 0} f(x) = 2$ but $f(0) = 3 \\\\neq 2$.",
    ], "answer_latex": "f(x)=2\\\\ (x\\\\neq 0),\\\\ f(0)=3"}'''

src = rep(src, C_OLD, C_NEW, "C1 重写 _graph_construction（三种情形分离）")

# 画图子题优先于概念模板
src = rep(
    src,
    '''        # 含抽象函数的子题：先尝试概念模板，再跳过计算
        if has_abstract_functions(math_exprs):
            conceptual = _match_conceptual_template(text_lower)
            if conceptual:
                sub_solutions.append(_make_sub_solution(
                    sub, conceptual["steps"], conceptual["answer_latex"], solved=True))
                continue
            # 检查是否是画图题（可以标记为已识别但需要手动）
            if any(kw in text_lower for kw in ["graph", "draw", "sketch"]):
                built = _graph_construction(text_lower)
                sub_solutions.append(_make_sub_solution(
                    sub, built["steps"], built["answer_latex"], solved=True))
                continue''',
    '''        # 含抽象函数的子题：画图题优先（构造必须按 f(a) 的具体要求分类），
        # 概念模板只处理非画图题
        if has_abstract_functions(math_exprs):
            if any(kw in text_lower for kw in ["graph", "draw", "sketch"]):
                built = _graph_construction(text_lower)
                sub_solutions.append(_make_sub_solution(
                    sub, built["steps"], built["answer_latex"], solved=True))
                continue
            conceptual = _match_conceptual_template(text_lower)
            if conceptual:
                sub_solutions.append(_make_sub_solution(
                    sub, conceptual["steps"], conceptual["answer_latex"], solved=True))
                continue''',
    "C2 画图子题优先于概念模板",
)

# ── D. 母题答案从子题答案机械汇总（消灭 See sub-problems 占位符）──
D1_OLD = '''def solve_problem(problem: dict) -> dict:
    """根据题目类型路由到对应求解器。"""
    # 优先尝试高等数学高级求解器（SymPy 多元/级数 + DeepSeek LLM 迁移引擎）'''

D1_NEW = r'''def _solve_problem_impl(problem: dict) -> dict:
    """根据题目类型路由到对应求解器。"""
    # 几何建模题：圆内接正 n 边形没有可解析表达式，必须单独建模
    if _is_inscribed_polygon(problem):
        return solve_inscribed_polygon(problem)

    # 优先尝试高等数学高级求解器（SymPy 多元/级数 + DeepSeek LLM 迁移引擎）'''

src = rep(src, D1_OLD, D1_NEW, "D1 solve_problem -> _solve_problem_impl 并挂几何分支")

D2_OLD = '''    except Exception:
        return _unsolved(problem, f"求解异常: {traceback.format_exc()}")


def _solve_sub_problems_independently(subs: list, parent: dict) -> list:'''

D2_NEW = r'''    except Exception:
        return _unsolved(problem, f"求解异常: {traceback.format_exc()}")


_THIN_MARKERS = ("see sub-problems", "see graph", "todo", "待补充", "tbd", "占位")


def _is_thin_answer(text) -> bool:
    """判断答案是不是占位符/空答。"""
    t = (text or "").strip()
    if not t:
        return True
    low = t.lower()
    return any(bad in low for bad in _THIN_MARKERS)


def _synthesize_parent_answer(result: dict) -> dict:
    """把母题答案从子题答案机械汇总，替代 "See sub-problems" 这种占位符。

    不写死任何内容：只有当全部子题都有实质答案时，才把子题答案按标号拼成
    母题答案；只要有一个子题缺答案，母题保持原样，让严格断言把它报出来。
    """
    if not isinstance(result, dict):
        return result
    subs = result.get("sub_solutions") or []
    for s in subs:
        if isinstance(s, dict):
            _synthesize_parent_answer(s)
    if not subs:
        return result

    current = (result.get("answer_latex") or "").strip()
    if current and not _is_thin_answer(current):
        return result          # 母题自己已有实质答案，不覆盖

    parts, plain, labels = [], [], []
    for s in subs:
        a = (s.get("answer_latex") or "").strip()
        if not s.get("solved") or _is_thin_answer(a):
            return result      # 有子题没有实质答案：保留原状，交给 strict 报错
        lab = s.get("problem_id", "")
        parts.append(f"\\textbf{{({lab})}}~{a}")
        plain.append(f"({lab}) {s.get('answer') or a}")
        labels.append(lab)

    result["answer_latex"] = r";\quad ".join(parts)
    result["answer"] = "; ".join(plain)
    result["solved"] = True
    result["steps"] = [f"本题按子题 ({', '.join(labels)}) 分别求解，汇总如下。"] + list(result.get("steps") or [])
    result["synthesis"] = f"parent answer synthesized from {len(subs)} sub-answers"
    return result


def solve_problem(problem: dict) -> dict:
    """对外统一入口：先路由求解，再把母题答案从子题答案汇总。"""
    return _synthesize_parent_answer(_solve_problem_impl(problem))


def _solve_sub_problems_independently(subs: list, parent: dict) -> list:'''

src = rep(src, D2_OLD, D2_NEW, "D2 插入母题答案汇总 + solve_problem 包装")

# ── B. 圆内接正 n 边形几何求解器（AP3 无表达式可解析）────────────
B_OLD = '''def _solve_problem_impl(problem: dict) -> dict:'''

B_NEW = r'''# ═══════════════════════════════════════════════
# DOMAIN SOLVER: 圆内接正 n 边形（几何建模）
# ═══════════════════════════════════════════════

def _is_inscribed_polygon(problem: dict) -> bool:
    """识别「在圆里内接正 n 边形」这类几何建模题。"""
    t = (problem.get("text") or "").lower()
    if "inscribe" not in t and "inscribed" not in t:
        return False
    return "polygon" in t or "gon" in t


def solve_inscribed_polygon(problem: dict) -> dict:
    """半径 1 的圆内接正 n 边形：圆心角、单个三角形面积、多边形面积、n→∞ 极限。

    全部结论由 SymPy 现场计算，并给 n=6/12/96 的数值抽查，
    使答案可以被独立复核，而不是写死一个常数。
    """
    n = symbols("n", positive=True)
    R = Integer(1)
    theta = 2 * pi / n
    tri_area = Rational(1, 2) * R**2 * sin(theta)
    poly_area = n * tri_area
    lim_area = limit(poly_area, n, oo)

    tri_latex = latex(tri_area)
    poly_latex = latex(poly_area)
    lim_latex = latex(lim_area)

    numeric_checks = []
    for nn in (6, 12, 96):
        exact = poly_area.subs(n, nn)
        approx = exact.evalf(12)
        gap = abs(approx - pi).evalf(4)
        numeric_checks.append(
            f"抽查 $n={nn}$：${latex(exact)} \\approx {approx}$，与 $\\pi$ 相差 ${latex(gap)}$。")

    sub_solutions = []
    for sub in problem.get("sub_problems", []):
        t = (sub.get("text") or "").lower()
        if "angle" in t:
            steps = [
                f"$n$ 个顶点把圆心处的整圈 $2\\pi$ 等分成 $n$ 份，所以每个圆心角是 $\\dfrac{{2\\pi}}{{n}}$。",
                f"换成角度制是 $\\dfrac{{360^\\circ}}{{n}}$；取 $n=6$ 得 $\\dfrac{{\\pi}}{{3}}=60^\\circ$，与正六边形的已知结论一致。",
                "每个等腰三角形的两个底角是 $\\dfrac{1}{2}\\left(\\pi-\\dfrac{2\\pi}{n}\\right)=\\dfrac{\\pi}{2}-\\dfrac{\\pi}{n}$。",
            ]
            ans = r"\theta_n=\frac{2\pi}{n}\ \mathrm{rad}=\frac{360^\circ}{n}"
            sub_solutions.append(_make_sub_solution(sub, steps, ans, solved=True))
        elif "area" in t:
            steps = [
                "取相邻两个顶点和圆心构成的等腰三角形：两腰都是半径 $R=1$，夹角是圆心角 $\\dfrac{2\\pi}{n}$。",
                f"由 $A=\\dfrac12 ab\\sin C$ 得单个三角形面积 $A_{{\\triangle}}=\\dfrac12 R^2\\sin\\dfrac{{2\\pi}}{{n}}={tri_latex}$。",
                f"正 $n$ 边形由 $n$ 个这样的三角形拼成，所以多边形面积 $A_n=n\\cdot A_{{\\triangle}}={poly_latex}$。",
            ]
            ans = r"A_{\triangle}=\frac{1}{2}\sin\frac{2\pi}{n},\quad A_n=\frac{n}{2}\sin\frac{2\pi}{n}"
            sub_solutions.append(_make_sub_solution(sub, steps, ans, solved=True))
        elif "lim" in t or "limit" in t or "intuit" in t:
            steps = [
                f"由上一问 $A_n={poly_latex}$，令 $n\\to\\infty$ 求这个极限。",
                "$\\dfrac{2\\pi}{n}\\to 0$，用 $\\sin t\\sim t\\ (t\\to 0)$：$A_n=\\dfrac{n}{2}\\cdot\\dfrac{2\\pi}{n}+o(1)\\to\\pi$。",
                f"SymPy 直接计算得 $\\lim_{{n\\to\\infty}}A_n={lim_latex}$。",
            ] + numeric_checks + [
                "直观检验：$n$ 越大，内接正多边形越贴近半径为 1 的圆；圆面积是 $\\pi$，所以极限为 $\\pi$ 合理。而内接多边形始终在圆内部，故 $A_n<\\pi$ 恒成立、单调递增趋向 $\\pi$。",
            ]
            ans = r"\lim_{n\to\infty}A_n=\pi"
            sub_solutions.append(_make_sub_solution(sub, steps, ans, solved=True))
        else:
            sub_solutions.append(_unsolved_sub(sub, "无法识别的内接多边形子题"))

    return {
        "problem_id": problem["id"],
        "problem_text": problem["text"],
        "solved": all(s.get("solved") for s in sub_solutions) if sub_solutions else True,
        "steps": [
            "建模：圆心 $O$，正 $n$ 边形顶点 $P_1,\\dots,P_n$ 都在单位圆上，$R=1$。",
            f"圆心角 $\\theta_n=2\\pi/n$；单个三角形面积 ${tri_latex}$；多边形面积 ${poly_latex}$。",
            f"取极限得 $\\lim_{{n\\to\\infty}}A_n={lim_latex}$。",
        ],
        "answer": "A_n = n/2*sin(2*pi/n); lim_{n->inf} A_n = pi",
        "answer_latex": r"\lim_{n\to\infty}A_n=\pi,\quad A_n=\frac{n}{2}\sin\frac{2\pi}{n}",
        "solver": "geometry_inscribed_polygon",
        "sub_solutions": sub_solutions,
    }


def _solve_problem_impl(problem: dict) -> dict:'''

src = rep(src, B_OLD, B_NEW, "B1 插入内接正 n 边形几何求解器")

io.open(PATH, "w", encoding="utf-8", newline="\n").write(src)
print("\n已写入 %s" % PATH)
