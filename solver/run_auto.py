# -*- coding: utf-8 -*-
"""Entry point for both languages (same rule as the Space app.py).
If the problem contains a Chinese character (U+4E00..U+9FFF) it goes to the early Chinese reader solver/中文/位置.py;
otherwise to the English solver run.py. The Chinese reader refuses with its reason; it never falls back to English.

  python run_auto.py "Tom has 5 apples. He buys 3 more. How many apples does he have now?"
  python run_auto.py "小明有8顆糖果。小華給了小明5顆糖果。小明現在有幾顆糖果？"
"""
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CJK = re.compile(r"[\u4e00-\u9fff]")


def _包內路徑():
    # Claude 12-17：中文夾裡的模組（讀者查表→指稱工具等）互相 import 同層模組，語法模組夾（因果模擬）在 solver/手搓算術/語法模組；
    # 兩個都是包內路徑，載入中文位置.py 前先放進 sys.path（原本只放 solver 根目錄 → 連敗 71 次）
    for d in (os.path.join(HERE, "中文"), os.path.join(HERE, "手搓算術", "語法模組")):
        if os.path.isdir(d) and d not in sys.path:
            sys.path.insert(0, d)


def solve_zh(text):
    _包內路徑()
    p = os.path.join(HERE, "中文", "位置.py")
    s = importlib.util.spec_from_file_location("中文位置", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    q = re.sub(r"(?<=[\u4e00-\u9fff\d])\s+(?=[\u4e00-\u9fff\d])", "", text.replace("\n", ""))
    try:
        out = m.接力(q)
    except ValueError as ex:
        return {"answered": False, "answer": None, "route": "中文版（早期）", "refusal": "中文版還讀不懂這句：" + str(ex), "lines": []}
    a = re.search(r"'答案' '數量（(-?[\d.]+)", out)
    return {"answered": a is not None, "answer": a.group(1) if a else None, "route": "中文版（早期）",
            "refusal": None if a else "中文版讀懂了，但沒有讀到問句或答案", "lines": [x for x in out.splitlines() if x.strip()]}


def solve(text):
    if CJK.search(text or ""):
        return solve_zh(text)
    sys.path.insert(0, HERE)
    import run
    return run.solve_one(text)


if __name__ == "__main__":
    d = solve(" ".join(a for a in sys.argv[1:] if not a.startswith("--")))
    for k, v in d.items():
        print(k, ":", v)
