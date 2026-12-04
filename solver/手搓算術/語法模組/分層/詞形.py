r"""詞形（視窗Claude 11-29，v0.46）：名詞還原成單數——接 語法模組\語形\還原.py（11-25，Claude 子代理〈語形還原〉：規則＋WordNet 例外表），不再自己列規則。
程式地圖 A 節第一列：「概念庫自己列詞形…`_單數` 把 glasses 改成 glasse」→ 改成先過 語形\還原.py。
語形 載不進來（單獨拿 分層\ 去別處跑）時退回原本的小規則，結果可能不同，所以會記在 來源 上。"""
from functools import lru_cache

try:
    from 語形 import 還原 as _Y
    來源 = "語形\\還原.py"
except Exception:                                 # 沒有 語形\ 可用
    _Y = None
    來源 = "分層自己的小規則（語形 載不進來）"


def _舊(w):
    return w[:-3] + "y" if w.endswith("ies") and len(w) > 4 else w[:-2] if w.endswith(("ches", "shes", "xes")) else w[:-1] if w.endswith("s") and not w.endswith("ss") and len(w) > 3 else w


@lru_cache(maxsize=None)
def 單數(w):
    """一個英文名詞 → 單數原形（小寫）。不是名詞或查不到 → 照小規則。"""
    w = str(w).strip().lower()
    if not w.isalpha() or _Y is None:
        return _舊(w)
    try:
        名 = [x for x in _Y._候選(w) if x[0] == "n"]
    except Exception:
        return _舊(w)
    if not 名:
        return _舊(w) if w.endswith("s") else w
    短 = [x[1] for x in 名 if x[1] != w]              # 有比較短的原形就用它（glasses → glass；shorts 只有自己 → shorts）
    return 短[0] if 短 else 名[0][1]


def 詞組單數(t):
    """名詞詞組：只還原最後一個詞（pink hard hats → pink hard hat；pairs of shorts → pair of shorts）。"""
    ws = str(t).strip().lower().split()
    if "of" in ws[1:-1]:                              # pairs of shorts → pair of shorts：of 前面那個才是數的單位
        i = ws.index("of", 1)
        ws[i - 1] = 單數(ws[i - 1])
    return " ".join(ws[:-1] + [單數(ws[-1])]) if ws else ""
