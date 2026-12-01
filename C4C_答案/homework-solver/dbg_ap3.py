# -*- coding: utf-8 -*-
"""打印 AP3 在 2_parsed.json 里的子题文本，与 3_solutions.json 里的子答案，
确认「b 拿到 a 的答案」是解析编号错位还是路由错。"""
import io
import json


def load(p):
    return json.load(io.open(p, encoding="utf-8"))


for d in ("test_cases/test1_output_v3", "test_cases/test2_output_v3"):
    for f in ("2_parsed.json", "3_solutions.json"):
        path = d + "/" + f
        try:
            data = load(path)
        except Exception as e:
            print(f"{path}: 读取失败 {e}")
            continue
        probs = data if isinstance(data, list) else data.get("problems", [])
        for p in probs:
            if p.get("id") != "AP3":
                continue
            print("=" * 78)
            print(f"{path}")
            print(f"  [父题] {p.get('text', '')[:120]}")
            for s in p.get("sub_problems", []):
                print(f"  [{s.get('id')}] text={ (s.get('text') or '')[:110] }")
                if "answer_latex" in s or "answer" in s:
                    print(f"        answer_latex={s.get('answer_latex')!r} solved={s.get('solved')}")
            for s in p.get("sub_solutions", []):
                print(f"  ->subsol[{s.get('id')}] ans={s.get('answer_latex')!r}")
