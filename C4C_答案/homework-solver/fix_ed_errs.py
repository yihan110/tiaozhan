# -*- coding: utf-8 -*-
"""还原 patch_numgroup.py 误伤的两处 except（313 行积分上限解析、1653 行 solve_advanced），
这两处不在 _solve_ed_computation_sub 作用域内，引用 _ED_ERRS 会抛 NameError。
只保留 P4 函数内的两处记录。"""
import io
import sys

PATH = "scripts/solve.py"
src = io.open(PATH, encoding="utf-8").read()
APP = ('            except Exception as _ed_exc:  # 不再静默：记录后由 reason 暴露\n'
       '                _ED_ERRS.append(f"{type(_ed_exc).__name__}: {_ed_exc}")')
PASS = "            except Exception:\n                pass"

targets = [
    ("积分上下限解析",
     "                bounds = (safe_parse(lower), safe_parse(upper))\n" + APP),
    ("solve_advanced 兜底",
     "                    return adv\n" + APP),
]

for name, old in targets:
    n = src.count(old)
    if n != 1:
        print(f"!! {name} 锚点命中 {n} 次，终止")
        sys.exit(1)
    new = old[: -len(APP)] + PASS
    src = src.replace(old, new)
    print(f"已还原: {name}")

io.open(PATH, "w", encoding="utf-8", newline="\n").write(src)

# 校验：_ED_ERRS 只应出现在 P4 函数内
lines = src.split("\n")
hits = [i + 1 for i, ln in enumerate(lines) if "_ED_ERRS" in ln]
print("\n_ED_ERRS 剩余行号:", hits)
print("函数起始行:", [i + 1 for i, ln in enumerate(lines) if ln.startswith("def _solve_ed_computation_sub")])

import py_compile  # noqa: E402
py_compile.compile(PATH, doraise=True)
print("语法编译: OK")
