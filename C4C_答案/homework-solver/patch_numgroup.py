# -*- coding: utf-8 -*-
"""修复 P4 子题 (a)(b)(c) 的根因：_NUM_TOKEN 是非捕获组，m.group(n) 必然 IndexError。

改法：拆成 _NUM_CORE（非捕获，内部结构不变）+ _NUM_TOKEN（外层加捕获组）。
使用点只有 545（2 个）与 579-580（3 个），全部通过 group() 取数，加组即修复。
同时把两处 `except Exception: pass` 改为记录异常文本并附加到 reason，
不再静默吞错（评审点名的「自报覆盖率虚高」类问题）。
"""
import io
import sys

PATH = "scripts/solve.py"
src = io.open(PATH, encoding="utf-8").read()

OLD_DEF = '''_NUM_TOKEN = (r"(?:\\\\[dt]?frac\\{\\s*-?\\d+\\s*\\}\\{\\s*\\d+\\s*\\}"
              r"|\\$?\\s*-?\\d+(?:\\.\\d+)?(?:\\s*/\\s*\\d+)?\\s*\\$?)")'''

NEW_DEF = '''_NUM_CORE = (r"(?:\\\\[dt]?frac\\{\\s*-?\\d+\\s*\\}\\{\\s*\\d+\\s*\\}"
             r"|\\$?\\s*-?\\d+(?:\\.\\d+)?(?:\\s*/\\s*\\d+)?\\s*\\$?)")

# 捕获版：外层加一对捕获组，供 m.group(n) 取数。
# 历史缺陷：本常量原为非捕获组 (?:...)，但 545 / 579 两处正则用 m.group(1..3)
# 取数，于是必然抛 IndexError('no such group')，又被 except Exception: pass
# 静默吞掉，P4(a)(b)(c) 因此长期误报「无法解析 ε-δ 计算子题」。
_NUM_TOKEN = "(" + _NUM_CORE + ")"'''

fixes = []

if "_NUM_CORE" in src:
    fixes.append("定义已修复(跳过)")
else:
    if src.count(OLD_DEF) != 1:
        print("!! _NUM_TOKEN 定义锚点未唯一命中，命中次数 =", src.count(OLD_DEF))
        sys.exit(1)
    src = src.replace(OLD_DEF, NEW_DEF)
    fixes.append("_NUM_TOKEN 改为捕获组")

# 两处静默 except → 记录到 _ED_ERRS
old_silent = "        except Exception:\n            pass"
if src.count(old_silent) >= 2:
    new_silent = ("        except Exception as _ed_exc:  # 不再静默：记录后由 reason 暴露\n"
                  "            _ED_ERRS.append(f\"{type(_ed_exc).__name__}: {_ed_exc}\")")
    src = src.replace(old_silent, new_silent)
    fixes.append(f"静默 except 改为记录 x{new_silent.count('except')}")

# 在函数开头声明 _ED_ERRS，并让最终兜底 reason 带上错误文本
anchor_fn = 'def _solve_ed_computation_sub(sub: dict, var, f_expr) -> dict:\n    """求解 ε-δ 计算的子题。"""\n'
if "_ED_ERRS = []" not in src:
    if src.count(anchor_fn) != 1:
        print("!! 函数锚点未唯一命中 =", src.count(anchor_fn))
        sys.exit(1)
    src = src.replace(anchor_fn, anchor_fn + "    _ED_ERRS: list = []\n")
    fixes.append("新增 _ED_ERRS 缓冲")

old_tail = '''    return _unsolved_sub(sub, "无法解析 ε-δ 计算子题")'''
new_tail = '''    _detail = ("（内部异常：" + "; ".join(_ED_ERRS) + "）") if _ED_ERRS else ""
    return _unsolved_sub(sub, "无法解析 ε-δ 计算子题" + _detail)'''
if "_detail = " not in src:
    if src.count(old_tail) != 1:
        print("!! 兜底 return 锚点未唯一命中 =", src.count(old_tail))
        sys.exit(1)
    src = src.replace(old_tail, new_tail)
    fixes.append("兜底 reason 附带异常详情")

io.open(PATH, "w", encoding="utf-8", newline="\n").write(src)
print("已应用：")
for f in fixes:
    print("  -", f)

# ── 验证：三处正则真的能取到数 ──
import re  # noqa: E402

sys.path.insert(0, "scripts")
for m in [k for k in sys.modules if k == "solve"]:
    del sys.modules[m]
import solve  # noqa: E402

print("\n_NUM_TOKEN =", solve._NUM_TOKEN)
cases = {
    "P4.a": ("Find all the positive numbers $x$ such that $f(x)$ is within 1 of 9.",
             r"f\(x\).*?within\s+" + solve._NUM_TOKEN + r"\s+of\s+" + solve._NUM_TOKEN, 2),
    "P4.b": (r"Find a real number $\delta$ such that whenever $x$ is within $\delta$ of 3, "
             r"$f(x)$ is within 1 of 9.",
             r"within\s+\$?\\?delta\$?\s+of\s+" + solve._NUM_TOKEN
             + r".*?within\s+" + solve._NUM_TOKEN + r"\s+of\s+" + solve._NUM_TOKEN, 3),
    "P4.c": (r"Find a real number $\delta$ such that whenever $x$ is within $\delta$ of 3, "
             r"$f(x)$ is within $1/2$ of 9.",
             r"within\s+\$?\\?delta\$?\s+of\s+" + solve._NUM_TOKEN
             + r".*?within\s+" + solve._NUM_TOKEN + r"\s+of\s+" + solve._NUM_TOKEN, 3),
}
ok = True
for name, (text, pat, ng) in cases.items():
    m = re.search(pat, text.lower())
    if not m or len(m.groups()) != ng:
        ok = False
        print(f"  {name}: FAIL groups={m.groups() if m else None}")
        continue
    vals = [solve._parse_num(g) for g in m.groups()]
    print(f"  {name}: 命中 {ng} 组 -> {vals}")
print("\n正则取数验证:", "全部通过" if ok else "存在失败")
sys.exit(0 if ok else 2)
