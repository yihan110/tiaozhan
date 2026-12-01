# -*- coding: utf-8 -*-
"""行级修复：把 _solve_ed_computation_sub 函数体【之外】被误改的
`except Exception as _ed_exc: / _ED_ERRS.append(...)` 还原为 `except Exception: / pass`。
函数体内两处保留（那里有 _ED_ERRS 定义）。"""
import io
import re
import sys

PATH = "scripts/solve.py"
lines = io.open(PATH, encoding="utf-8").read().split("\n")

start = next(i for i, ln in enumerate(lines) if ln.startswith("def _solve_ed_computation_sub("))
end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("def "))
print(f"P4 函数体行范围: {start + 1} - {end}")

reverted = 0
i = 0
while i < len(lines):
    if "_ED_ERRS.append" in lines[i]:
        inside = start <= i < end
        if not inside:
            indent = len(lines[i]) - len(lines[i].lstrip())
            lines[i] = " " * indent + "pass"
            j = i - 1
            if j >= 0 and "except Exception as _ed_exc" in lines[j]:
                lines[j] = re.sub(r"except Exception as _ed_exc.*$", "except Exception:", lines[j])
            reverted += 1
            print(f"  还原第 {i + 1} 行（缩进 {indent}）")
    i += 1

print("还原处数:", reverted)
io.open(PATH, "w", encoding="utf-8", newline="\n").write("\n".join(lines))

src = "\n".join(lines)
hits = [k + 1 for k, ln in enumerate(lines) if "_ED_ERRS" in ln]
print("_ED_ERRS 剩余行号:", hits, "（应全部落在", start + 1, "-", end, "）")

import py_compile  # noqa: E402
py_compile.compile(PATH, doraise=True)
print("语法编译: OK")

bad = [h for h in hits if not (start + 1 <= h <= end)]
sys.exit(1 if bad else 0)
