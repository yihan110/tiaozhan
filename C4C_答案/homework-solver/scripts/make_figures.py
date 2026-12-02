# -*- coding: utf-8 -*-
"""make_figures.py —— 可复现生成 C4C 的 5 张示意图（唯一入口）。

设计要点（回应评审意见「图形参数严谨性」）：
1. 所有参数集中在 PARAMS，不散落在绘图代码里；改一个数就能复现另一组图。
2. 题目本身是符号题，图里用的是**示例参数**，所以每张图的标题都会写明
   "示意参数 a=…, δ=…, L=…"，绝不把示例数值伪装成原题答案。
3. 采样点、dpi、字体全部显式写死；输出文件路径由脚本自身位置推出，
   在任何机器上 cd 到哪个目录都能跑，不依赖作者桌面路径。
4. 运行结束打印每个文件的字节数与 sha256 前 12 位，便于比对"图是否被换过"。

用法：
    cd homework-solver
    python scripts/make_figures.py
输出：../figures/*.png （即 C4C_答案/figures/）
"""
import hashlib
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------------- 参数区（唯一真相源） ----------------
PARAMS = {
    # 示例可视参数：题目是符号题，这里取一组方便看图的数
    "a": 2.0,          # 邻域中心
    "delta": 0.6,      # ε-δ 中的 δ
    "L": 1.0,          # 极限值 L
    # 曲线采样：xs 从 a-1.5 到 a+1.5，步长 0.005，共 601 点
    "span": 1.5,
    "step": 0.005,
    "dpi": 160,
    "figsize_1d": (7.0, 1.9),
    "figsize_lim": (5.2, 4.0),
    "font_candidates": ["Microsoft YaHei", "SimHei", "SimSun"],
}
N_SAMPLES = int(round(2 * PARAMS["span"] / PARAMS["step"])) + 1  # 601

# ---------------- 环境 ----------------
_HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(_HERE, "..", "..", "figures"))
os.makedirs(OUT, exist_ok=True)

_PLOT_FONT = None
for _cand in PARAMS["font_candidates"]:
    if any(_cand == f.name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.sans-serif"] = [_cand]
        _PLOT_FONT = _cand
        break
plt.rcParams["axes.unicode_minus"] = False

A, DELTA, L = PARAMS["a"], PARAMS["delta"], PARAMS["L"]
MADE = []


def save(fig, name):
    p = os.path.join(OUT, name)
    fig.tight_layout()
    fig.savefig(p, dpi=PARAMS["dpi"])
    plt.close(fig)
    MADE.append((name, os.path.getsize(p)))
    return p


def fig_within_delta():
    """test1 P2(a)：|x-a|<δ 的全部 x —— 开区间，两端不含。"""
    fig, ax = plt.subplots(figsize=PARAMS["figsize_1d"])
    ax.axhline(0, color="black", lw=1.2)
    ax.plot([A - DELTA, A + DELTA], [0, 0], color="#c0392b", lw=6, alpha=.55,
            solid_capstyle="butt", label="(a-δ, a+δ)")
    ax.plot([A], [0], "o", color="#c0392b", ms=9)
    for x, txt in [(A - DELTA, "a-δ"), (A, "a"), (A + DELTA, "a+δ")]:
        ax.plot([x, x], [-0.18, 0.18], color="black", lw=1)
        ax.annotate(txt, (x, -0.34), ha="center", fontsize=11)
    ax.annotate("", xy=(A + DELTA + 0.55, 0), xytext=(A - DELTA - 0.55, 0),
                arrowprops=dict(arrowstyle="<->", color="#7f8c8d", lw=1))
    ax.text(A, 0.42, "开区间 (a-δ, a+δ)，端点不含", ha="center", fontsize=11,
            color="#c0392b")
    ax.set_xlim(A - 1.6, A + 1.6)
    ax.set_ylim(-0.6, 0.65)
    ax.set_yticks([])
    ax.set_xticks([])
    for s in ["left", "right", "top"]:
        ax.spines[s].set_visible(False)
    ax.set_title("test1 P2(a): 示意参数 a=%g, δ=%g 下的 |x-a|<δ" % (A, DELTA),
                 fontsize=10.5)
    return save(fig, "fig_test1_P2a_within_delta.png")


def fig_punctured():
    """test1 P3(a)：0<|x-a|<δ —— 去心邻域，a 处空心。"""
    fig, ax = plt.subplots(figsize=PARAMS["figsize_1d"])
    ax.axhline(0, color="black", lw=1.2)
    ax.plot([A - DELTA, A - 0.06], [0, 0], color="#2980b9", lw=6, alpha=.6,
            solid_capstyle="butt")
    ax.plot([A + 0.06, A + DELTA], [0, 0], color="#2980b9", lw=6, alpha=.6,
            solid_capstyle="butt")
    ax.plot([A], [0], "o", mfc="white", mec="#2980b9", mew=2.2, ms=11)
    for x, txt in [(A - DELTA, "a-δ"), (A, "a 空心"), (A + DELTA, "a+δ")]:
        ax.plot([x, x], [-0.18, 0.18], color="black", lw=1)
        ax.annotate(txt, (x, -0.34), ha="center", fontsize=11)
    ax.text(A, 0.42, "去心开区间：a 处取空心点，x ≠ a", ha="center", fontsize=11,
            color="#2980b9")
    ax.set_xlim(A - 1.6, A + 1.6)
    ax.set_ylim(-0.6, 0.65)
    ax.set_yticks([])
    ax.set_xticks([])
    for s in ["left", "right", "top"]:
        ax.spines[s].set_visible(False)
    ax.set_title("test1 P3(a): 示意参数 a=%g, δ=%g 下的 0<|x-a|<δ" % (A, DELTA),
                 fontsize=10.5)
    return save(fig, "fig_test1_P3a_punctured.png")


def _sample_curve():
    """确定性采样：601 个等距点，无随机数，故无需 seed。"""
    xs = [A - PARAMS["span"] + i * PARAMS["step"] for i in range(N_SAMPLES)]
    ys = [L + 0.55 * (x - A) ** 2 / 2.25 for x in xs]
    return xs, ys


def _limit_panel(ax, mode):
    """mode: 'b'=f(a)=L, 'c'=f(a)≠L, 'd'=f(a) 未定义。"""
    xs, ys = _sample_curve()
    ax.plot(xs, ys, color="#2c3e50", lw=2, zorder=2)
    ax.axhline(L, color="#95a5a6", lw=1, ls="--", zorder=1)
    ax.axvline(A, color="#95a5a6", lw=1, ls=":", zorder=1)
    if mode == "b":
        ax.plot([A], [L], "o", color="#27ae60", ms=10, zorder=4)
        note, col = "f(a) = L  （曲线连续穿过 (a,L)）", "#27ae60"
    elif mode == "c":
        ax.plot([A], [L], "o", mfc="white", mec="#c0392b", mew=2.2, ms=10, zorder=4)
        ax.plot([A], [L + 0.75], "o", color="#c0392b", ms=10, zorder=4)
        ax.annotate("f(a) ≠ L", (A, L + 0.75), textcoords="offset points",
                    xytext=(8, 2), color="#c0392b", fontsize=10)
        note, col = "lim = L，但在 a 处跳到另一点", "#c0392b"
    else:
        ax.plot([A], [L], "o", mfc="white", mec="#8e44ad", mew=2.2, ms=10, zorder=4)
        note, col = "lim = L，但 f(a) 不存在（a 处无定义）", "#8e44ad"
    ax.set_xlim(A - 1.4, A + 1.4)
    ax.set_ylim(L - 0.75, L + 1.15)
    ax.set_xticks([A])
    ax.set_xticklabels(["a"])
    ax.set_yticks([L])
    ax.set_yticklabels(["L"])
    for s in ["right", "top"]:
        ax.spines[s].set_visible(False)
    ax.set_title(note, fontsize=9.5, color=col)


def fig_limit(mode, fname):
    fig, ax = plt.subplots(figsize=PARAMS["figsize_lim"])
    _limit_panel(ax, mode)
    fig.suptitle("test2 Q1(%s): 示意 L=%g, a=%g" % (mode, L, A), fontsize=11)
    return save(fig, fname)


def main():
    print("font:", _PLOT_FONT)
    print("params:", {k: v for k, v in PARAMS.items() if k != "font_candidates"})
    print("samples per curve:", N_SAMPLES)
    fig_within_delta()
    fig_punctured()
    fig_limit("b", "fig_test2_Q1b_limit_eq_value.png")
    fig_limit("c", "fig_test2_Q1c_limit_ne_value.png")
    fig_limit("d", "fig_test2_Q1d_value_undefined.png")
    print("outdir:", OUT)
    for name, size in MADE:
        with open(os.path.join(OUT, name), "rb") as f:
            h = hashlib.sha256(f.read()).hexdigest()[:12]
        print("OK %-42s %7d bytes  sha256:%s" % (name, size, h))
    print("COUNT", len(MADE))


if __name__ == "__main__":
    main()
