# -*- coding: utf-8 -*-
"""Speaking Python: public entry point of the rule-based word-problem solver.

Python rules: read an English math word problem sentence by sentence, build a ledger /
fact table, solve it, and say what it read. If it is not sure, it refuses.
The only neural network is the small spaCy model en_core_web_sm, used as a dictionary / syntax lookup
(sentence and clause splitting, part of speech, dependencies). Every lookup is logged so it can later be
absorbed into the program's own dictionary. All solving logic and rules are plain Python; nothing calls an
LLM or an API (a one-time WordNet download by nltk, with a bundled snapshot as fallback).

  python run.py "There are 47 apples shared equally among 5 children. ..."
  from run import solve_one; d = solve_one(text)      # dict of sections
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
# Same as the development tree: spaCy en_core_web_sm is the dictionary / syntax lookup (no longer blocked).
# Every lookup is logged by 剖句記錄.py into solver/手搓算術/語法模組/知識庫/spaCy查詢紀錄.sqlite
# (this run only: the Space disk is wiped on restart; to be organised later).

sys.path.insert(0, HERE)
import 團隊參數  # noqa: E402,F401  (the shim; cached in sys.modules before the solver imports its own)

sys.path.insert(0, os.path.join(MOD, "工具"))
sys.path.insert(0, MOD)


_NLTK = os.path.join(HERE, "nltk_data")      # bundled WordNet corpus (the tree needs it; no download at build/run time)
if os.path.isdir(_NLTK):
    os.environ["NLTK_DATA"] = _NLTK + os.pathsep + os.environ.get("NLTK_DATA", "")


def _wordnet():
    try:
        import nltk
        if os.path.isdir(_NLTK) and _NLTK not in nltk.data.path:
            nltk.data.path.insert(0, _NLTK)
        try:
            nltk.data.find("corpora/wordnet.zip")
        except LookupError:
            try:
                nltk.data.find("corpora/wordnet")
            except LookupError:
                nltk.download("wordnet", quiet=True)
    except Exception:       # noqa: BLE001  no nltk / no network -> bundled WordNet snapshot files
        pass


_wordnet()
import 引擎  # noqa: E402
import 英文讀解 as E  # noqa: E402

THINK = "［思考迴圈］"
LEDGER = re.compile(r"^(短句|所求|答)：")


def _fact_tables(q):
    """Event / fact tables from the fact-table readers (ownership, location, kinds, equal pay); only narrow grammars build one."""
    out = []
    for modname, fns in (("事實表移轉", ("判", "判位置")), ("事實表句型", ("判", "判種類", "判同工"))):
        try:
            m = __import__(modname)
        except Exception:       # noqa: BLE001
            continue
        for fn in fns:
            try:
                d = getattr(m, fn)(q) or {}
            except Exception:       # noqa: BLE001
                continue
            if d.get("表"):
                tail = f"  -> {d.get('結')}" + (f" {_num(d['值'])}" if d.get("值") is not None else "") + (f" ({d['拒因']})" if d.get("拒因") else "")
                out.append(str(d["表"]) + "\n" + tail)
    return out


def _num(v):
    from fractions import Fraction
    try:
        f = Fraction(str(v))
        return str(f.numerator) if f.denominator == 1 else f"{f} (≈{float(f):.4g})"
    except Exception:       # noqa: BLE001
        return str(v)


CONSERVATION = ("［事件守恆］", "［所求守恆］", "［多所求交付檢查］")


def _route_answers(r):
    """Every solving route's own result (engine field 各路), even when it was not the one used:
    {route: {"status": "answer"|"refuse"|..., "answer": str|None, "reported_answer": str|None, "refusal": str}}."""
    out = {}
    for name, x in (r.get("各路") or {}).items():
        if not isinstance(x, dict):
            continue
        status = {"答": "answer", "拒": "refuse", "讓位": "gave_way", "關": "off"}.get(str(x.get("判")), str(x.get("判")))
        out[str(name)] = {
            "status": status,
            "answer": _num(x["答"]) if x.get("答") is not None else None,
            "reported_answer": _num(x["通報答"]) if x.get("通報答") is not None else None,
            "refusal": str(x.get("拒因") or "")[:300],
        }
    return out


def solve_one(q):
    """One problem -> dict: answer / refusal / route / extra / triggers / sentences / ledger / thinking / steps / notices,
    plus (GPT code review 12-14: show what the solver knows even when it does not commit to a main answer; the judging logic is unchanged):
      main_answer          the committed answer (same as answer; None when refused or only reported)
      reported_answer      the answer kept in the notice column (欄=通報): computed, but not trusted enough for the main answer
      route_answers        every route's own answer / refusal (engine field 各路), see _route_answers
      asked_items          what the question asks, in order; with the paired answer when several are asked and all answered
      unread_clauses       sentences the reader could not read (❌ lines)
      conservation_checks  event / asked-quantity conservation and multi-ask delivery checks that fired (steps tagged ［事件守恆］ etc.)"""
    q = (q or "").strip()
    t0 = time.time()
    try:
        r = 引擎.解(q)
    except Exception as ex:     # noqa: BLE001
        r = {"答": None, "欄": "拒", "拒因": f"engine exception {type(ex).__name__}: {ex}"}
    sec = time.time() - t0
    try:
        e = E.解(q)
    except Exception as ex:     # noqa: BLE001
        e = {"過程": [f"reader exception {type(ex).__name__}: {ex}"], "拒因": None}
    answered = r.get("欄") == "主" and r.get("答") is not None
    steps = [str(s) for s in (r.get("步驟") or [])]
    think, on = [], False
    for s in steps:
        if s.startswith(THINK):
            think.append(s)
            on = True
        elif on and s.startswith("  "):
            think.append(s)
        else:
            on = False
    sentences = []
    try:        # shared explanation generator (same one 題目入口.py uses): when the thinking loop answered,
        import 思考迴圈 as _T        # sentences the main reader lost are shown with the loop's reading instead of ❌
        marked = _T.逐句標示(q, r, (e.get("過程") or [])[:60])
    except Exception:       # noqa: BLE001  (older bundled solver without 逐句標示)
        marked = [("❌" if ("【丟失】" in str(s) or "沒答" in str(s) or "讀不出" in str(s)) else (
            "⚠️" if ("【推測】" in str(s) or "【缺常識】" in str(s) or "【預設】" in str(s)) else "✅"), str(s))
            for s in (e.get("過程") or [])[:60]]
    for mark, s in marked:
        sentences.append(f"{mark} {s[:400]}")
    notices = [str(s)[:400] for s in (e.get("通報") or [])] + [str(s)[:400] for s in (r.get("通報") or [])]
    ledger = [s for s in steps if s not in think and LEDGER.search(s)]
    if not ledger:      # refused / answered by another route: show what the English reader did write into its ledger
        ledger = [str(s) for s in (e.get("過程") or []) if LEDGER.search(str(s))]
    tables = _fact_tables(q)
    reported = r.get("欄") == "通報" and r.get("答") is not None
    asked = r.get("所求對應")
    if not asked:
        try:
            import 多所求 as _M
            asked = [{"所求": s, "名": _M.所求名(s)} for s in _M.所求們(q)]
        except Exception:       # noqa: BLE001  (older bundled solver without 多所求)
            asked = []
    asked = [{"asked": a.get("所求"), "name": a.get("名"), **({"answer": a["答"]} if "答" in a else {})} for a in asked]
    return {
        "answered": answered,
        "answer": _num(r["答"]) if answered else None,
        "main_answer": _num(r["答"]) if answered else None,
        "reported_answer": _num(r["答"]) if reported else None,
        "route_answers": _route_answers(r),
        "asked_items": asked,
        "unread_clauses": [s[:400] for mark, s in marked if mark == "❌"],
        "conservation_checks": [s for s in steps if s.startswith(CONSERVATION) or "帳守恆" in s],
        "route": r.get("路"),
        "refusal": None if answered else str(e.get("拒因") or r.get("拒因") or "refused"),
        "extra": r.get("額外"),
        "triggers": list(r.get("觸發") or []),
        "sentences": sentences,
        "ledger": ledger,
        "fact_tables": tables,
        "thinking": think,
        "steps": [s for s in steps if s not in think],
        "notices": notices,
        "seconds": round(sec, 2),
        "raw": r,
    }


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(2)
    d = solve_one(args[0])
    d.pop("raw")
    for k, v in d.items():
        print(k, ":", v)
