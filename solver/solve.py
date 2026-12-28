# -*- coding: utf-8 -*-
"""START HERE. Runs the current solver (fact-table route) and prints what it read, sentence by sentence.

  python solve.py "Tom has 5 apples. He buys 3 more. How many apples does he have now?"

Prints: the rows each sentence became and the finished fact table, the answer (or the reason it was refused).
run.py is the frozen 2026-12 legacy route; do not use it to study or change the solver.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "手搓算術", "語法模組")
sys.path.insert(0, HERE)
import 團隊參數  # noqa: E402,F401
sys.path.insert(0, MOD)


def solve(text):
    """-> dict: 判 (答 / 拒), 答 (answer), 因 (reason when refused), 表 (rows of every sentence, then the fact table), 來源 (描述入口 = new route, 舊… = legacy fallback)"""
    os.chdir(MOD)
    import 指揮
    return 指揮.解題(text)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for q in sys.argv[1:]:
        r = solve(q)
        print("problem:", q)
        print("table  :", *str(r.get("表") or "(no table: answered or refused by the legacy fallback)").split("\n"), sep="\n  ")
        print("answer :", r.get("答"))
        print("route  :", r.get("來源"))
        if r.get("因"):
            print("reason :", r["因"])
