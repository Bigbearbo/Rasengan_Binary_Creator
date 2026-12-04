# -*- coding: utf-8 -*-
"""HandWired-LeftBrain-1 v1.0 word-problem solver: public entry point.

Pure-Python rules: read an English math word problem sentence by sentence, build an event
ledger, solve it, and say in plain words what it read. If it is not sure, it refuses.
No neural network is on the solving path and nothing calls a model or the network.

  python run.py "A tank starts with 21 liters. ..."          one problem
  python run.py problems.txt                                 a file: problems separated by a blank line (or a line ---);
                                                             an optional line "答案: 52" / "answer: 52" checks the answer
  from run import solve_text; print(solve_text(text))

Same output format as the team's local entry (語法模組/工具/題目入口.py). Only the English-reading
route (英文讀解) runs here; the team's slower fallback routes, the second-machine cross-check and the
model-teacher for corrections are switched off. Correction lines ("訂正: ...") are ignored here
(learning writes files; that only runs locally).
"""
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "手搓算術", "語法模組")

# Only the English-reading route; no fallback worker process, no second-machine check, no G1 bridge.
FLAGS = ["--不要引擎程式讀題", "--不要引擎混合入口", "--不要引擎倉鼠雙算", "--不要G1事件橋"]
for _f in FLAGS:
    if _f not in sys.argv:
        sys.argv.append(_f)
os.environ["引擎後備秒"] = "0"
os.environ["G1事件橋"] = "0"
os.environ.setdefault("英文讀解", "1")

sys.path.insert(0, HERE)
import 團隊參數  # noqa: E402,F401  (the shim; cached in sys.modules before the solver imports its own)

sys.path.insert(0, os.path.join(MOD, "工具"))
sys.path.insert(0, MOD)


def _wordnet():
    import nltk
    try:
        nltk.data.find("corpora/wordnet.zip")
    except LookupError:
        try:
            nltk.data.find("corpora/wordnet")
        except LookupError:
            nltk.download("wordnet", quiet=True)


_wordnet()
import 題目入口 as T  # noqa: E402


def solve_text(text):
    """Problems text -> the result text (same layout as 題目入口's 結果.txt)."""
    題們 = T.切題(text or "")
    if not 題們:
        return "No problem found. Paste one English word problem (several: separate them with a blank line)."
    統 = {"對": 0, "錯": 0, "答": 0, "拒": 0}
    內容 = []
    for i, x in enumerate(題們, 1):
        x["訂正"] = []
        r, e, 秒 = T.跑一題(x["題"])
        主答 = r.get("欄") == "主" and r.get("答") is not None
        if 主答:
            統["答"] += 1
            if x["答"] is not None:
                統["對" if T._同(r["答"], x["答"]) else "錯"] += 1
        else:
            統["拒"] += 1
        T.寫一題(內容, i, x, r, e, 秒)
    摘 = f"總結：作答 {統['答']} 題、拒答 {統['拒']} 題"
    if 統["對"] or 統["錯"]:
        摘 += f"；有給答案的題 對 {統['對']}、錯 {統['錯']}"
    行 = [f"解題結果（{time.strftime('%Y-%m-%d %H:%M', time.gmtime())} UTC；{len(題們)} 題；不呼叫模型）\n", 摘, "",
         "圖例：✅ 讀懂　❌ 卡住　⚠️ 推測／缺常識　🔎 卡住的句子裡其實讀得到的部分　📣 其他通報", ""] + 內容
    return "\n".join(行)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(2)
    src = args[0]
    text = open(src, encoding="utf-8-sig").read() if os.path.isfile(src) else src
    print(solve_text(text))
