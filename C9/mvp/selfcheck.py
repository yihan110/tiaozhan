# -*- coding: utf-8 -*-
"""
StudyLoop 自检脚本（selfcheck.py）—— 把"自我验收标准"变成可复跑的断言
=====================================================================
用法（在 mvp 目录下）：
    python selfcheck.py

行为：
  1. 把 mvp 目录复制到系统临时目录，在副本里跑真实 CLI，不污染交付的 data/cards.json
  2. 逐条执行验收标准 A1–A8，打印 PASS/FAIL 与实测数字
  3. 全过 exit 0，任一失败 exit 1
  4. 结果同时写入 运行记录/07_自检报告.txt

验收标准来源：阮依涵_C9_AAR_W.md 的「自我验收标准」表。
"""
import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
import datetime

sys.stdout.reconfigure(encoding="utf-8")

MVP = os.path.dirname(os.path.abspath(__file__))
SCRIPT_NAME = "阮依涵_C9_mvp.py"
LOGDIR = os.path.join(MVP, "运行记录")
PY = sys.executable

results = []


def record(code, name, passed, detail):
    results.append({"code": code, "name": name, "passed": bool(passed), "detail": detail})
    print("[%s] %-4s %s | %s" % ("PASS" if passed else "FAIL", code, name, detail))


def main():
    tmp = tempfile.mkdtemp(prefix="c9_selfcheck_")
    work = os.path.join(tmp, "mvp")
    try:
        shutil.copytree(MVP, work, ignore=shutil.ignore_patterns("__pycache__", "data"))
        script = os.path.join(work, SCRIPT_NAME)
        env = dict(os.environ, PYTHONIOENCODING="utf-8")

        def run(args):
            r = subprocess.run([PY, script] + args, cwd=work, capture_output=True,
                               text=True, encoding="utf-8", env=env)
            return r.returncode, (r.stdout or "") + (r.stderr or "")

        # ---------- A1 五命令闭环可跑 ----------
        codes = []
        codes.append(run(["add", "--front", "二重积分交换次序的条件", "--back", "区域可拆成 X/Y 型且被积函数连续", "--tag", "高数"])[0])
        codes.append(run(["add", "--front", "accrue 与 accumulate 的区别", "--back", "accrue 强调自然累积，accumulate 强调人为积累", "--tag", "四级"])[0])
        codes.append(run(["add", "--front", "进程与线程的区别", "--back", "线程共享地址空间，进程独占", "--tag", "专业课"])[0])
        codes.append(run(["--today", "2026-12-02", "due"])[0])
        codes.append(run(["--today", "2026-12-02", "review", "1", "good"])[0])
        codes.append(run(["--today", "2026-12-02", "stats"])[0])
        codes.append(run(["list"])[0])
        record("A1", "五命令闭环 exit code 全 0", all(c == 0 for c in codes), "exit codes=%s" % codes)

        # ---------- A2 due 只列到期卡 ----------
        rc, out = run(["--today", "2026-12-02", "due"])
        # 卡1 刚复习完（due=12-03），卡2/卡3 是当天新卡（due=今天）
        has1 = "#1 " in out
        has2 = "#2 " in out
        record("A2", "已复习卡不再出现在当日 due", (not has1) and has2,
               "12-02 的 due 含卡1=%s 含卡2=%s" % (has1, has2))

        rc, out = run(["--today", "2026-12-03", "due"])
        record("A3", "跨日到期正确（12-03 出现卡1）", "#1 " in out, "STDOUT 片段：%s" %
               " / ".join(l.strip() for l in out.strip().splitlines()[:3]))

        # ---------- A4 逾期标记 ----------
        rc, out = run(["--today", "2026-12-06", "due"])
        record("A4", "逾期卡带逾期标记", ("逾期" in out), "含'逾期'=%s" % ("逾期" in out))

        # ---------- A5 ease 下限 / 间隔上限（纯函数） ----------
        import importlib.util
        spec = importlib.util.spec_from_file_location("c9mvp_chk", script)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        d = datetime.date(2026, 12, 2)

        card = {"id": 9, "reps": 5, "interval": 26, "ease": 2.5, "history": []}
        for _ in range(10):
            m.schedule(card, "again", d)
        record("A5", "连续 again 后 ease 不低于 1.3", card["ease"] >= 1.3, "ease=%.2f" % card["ease"])

        card = {"id": 10, "reps": 0, "interval": 0, "ease": 2.5, "history": []}
        ivls = []
        for _ in range(10):
            m.schedule(card, "good", d)
            ivls.append(card["interval"])
        record("A6", "间隔严格递增且封顶 365", all(ivls[i] < ivls[i + 1] for i in range(6)) and max(ivls) == m.MAX_INTERVAL,
               "ivls=%s MAX_INTERVAL=%d" % (ivls, m.MAX_INTERVAL))

        # ---------- A7 history 可追溯 ----------
        card = {"id": 11, "reps": 0, "interval": 0, "ease": 2.5, "history": []}
        for i in range(6):
            m.schedule(card, "good", d)
        record("A7", "history 条数 == 复习次数", len(card["history"]) == 6 and card["reps"] == 6,
               "history=%d reps=%d" % (len(card["history"]), card["reps"]))

        # ---------- A8 零第三方依赖 ----------
        tree = ast.parse(open(script, encoding="utf-8").read())
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    mods.add(a.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                mods.add(node.module.split(".")[0])
        stdlib = set(getattr(sys, "stdlib_module_names", ()))
        third = sorted(m for m in mods if m not in stdlib)
        record("A8", "仅用标准库（无第三方依赖）", not third, "imports=%s 非标准库=%s" % (sorted(mods), third or "无"))

        # ---------- 数据完整性 ----------
        cards = json.load(open(os.path.join(work, "data", "cards.json"), encoding="utf-8"))
        record("A9", "卡片数与复习留痕完整", len(cards["cards"]) == 3 and cards["cards"][0]["history"],
               "cards=%d 卡1 history=%d 条" % (len(cards["cards"]), len(cards["cards"][0]["history"])))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    passed = sum(1 for r in results if r["passed"])
    total = len(results)
    print("\n汇总：%d/%d PASS，%d FAIL" % (passed, total, total - passed))

    os.makedirs(LOGDIR, exist_ok=True)
    path = os.path.join(LOGDIR, "07_自检报告.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("# StudyLoop 自检报告（selfcheck.py 实跑）\n")
        f.write("# 运行时间：%s\n" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        f.write("# 解释器：%s\n" % PY)
        f.write("=" * 64 + "\n\n")
        for r in results:
            f.write("[%s] %-4s %s\n        实测：%s\n" % ("PASS" if r["passed"] else "FAIL", r["code"], r["name"], r["detail"]))
        f.write("\n汇总：%d/%d PASS\n" % (passed, total))
    print("已写入：%s" % path)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
