r"""概念庫（視窗Claude 11-29，v0.24）：一個概念一筆資料，說法掛在概念上。

使用者 11-29 05:40：「跟他們說要用概念，寫程式時都忘了= =，概念的話當然可以連結不同說法」；GPT 對話 11-01：「自然語言概念，只要有概念就用一個詞碼」；
01:xx：「先把句型文法都吃進去（衝突的另標）」。
**資料在 `知識庫\\概念說法.json`（團隊共用的那一份，Claude Code 11-29 05:46 指定）；這個檔只負責讀和查。各層不再自己登記。**
之前各層各列一張「詞 → 類」的字串表（去處詞、空的詞、共用詞…），英文中文還分開列。現在改成：每層用 `登` 登記自己的概念，
一筆裡面有：概念名、屬於哪一層、上位概念、標記、各語言的說法、（之後）句型。讀題、守門、說話都從這裡查。
  查(詞)            → 這個詞連到哪些概念（可以不只一個：share＝送出／共用——衝突的另標，由句型或閱讀測驗決定）
  找(句子, 上位…)   → 句子裡第一個命中的說法是哪個概念、哪個詞
  說法(概念, 語)    → 這個概念有哪些說法（說話時反查）
  視圖(上位, 語)    → {詞: 概念名}（舊程式用的字串表，從這裡生出來，不再另外列）
說法寫成一個字串，用「, 」分開；「詞=註」可以給單一個詞加註（empty=空的）。
"""
import json
import os
import re

庫 = {}            # 概念名 → 記錄
_詞 = {}           # (語, 詞) → [概念名…]


def 登(概念, 層, 上位=None, 標記=None, en="", zh="", 條件=None, 例=None):
    r = 庫.setdefault(概念, {"概念": 概念, "層": 層, "上位": 上位, "標記": {}, "說法": {"en": [], "zh": []}, "註": {}, "條件": {}, "例": []})
    r["標記"].update(標記 or {})
    r["例"] += [例] if 例 else []
    for 語, 串 in (("en", en), ("zh", zh)):
        for w in [x.strip() for x in 串.split(", ") if x.strip()]:
            w, _, 註 = w.partition("=")
            if w not in r["說法"][語]:
                r["說法"][語].append(w)
            if 註:
                r["註"][w] = 註
            if 條件:
                r["條件"][w] = 條件
            if 概念 not in _詞.setdefault((語, w), []):
                _詞[(語, w)].append(概念)
    return r


def 查(詞, 語=None):
    """這個詞連到的所有概念記錄（照登記順序）。"""
    return [庫[c] for l in (("en", "zh") if 語 is None else (語,)) for c in _詞.get((l, str(詞).lower() if l == "en" else str(詞)), [])]


def 說法(概念, 語="en"):
    return list(庫[概念]["說法"][語]) if 概念 in 庫 else []


def 視圖(上位, 語="en", 用註=False):
    """{詞: 概念名（或那個詞的註）}：一個詞連到好幾個同上位的概念時，先登記的算數（和舊字串表一樣）。"""
    out = {}
    for c, r in sorted(庫.items()):
        if r["上位"] == 上位:
            for w in r["說法"][語]:
                out.setdefault(w, r["註"].get(w, c) if 用註 else c)
    return out


def 標記的(鍵, 值):
    return {c for c, r in 庫.items() if r["標記"].get(鍵) == 值}


def 找全(句子, 上位們=None, 語=None):
    """句子裡命中的說法 → [(概念記錄, 命中的詞)…]，所有候選都回（照概念名排序，和載入順序無關）。
    一個詞連到好幾個概念時：有條件式的，句子對得上才留；沒有條件式的一律留。中文照詞長（長的先）、英文照句子裡的順序，取第一個命中的詞的全部候選。"""
    句子 = 句子 or ""
    def 候(l, w):
        out = []
        for c in sorted(_詞.get((l, w), [])):
            if 上位們 is not None and 庫[c]["上位"] not in 上位們:
                continue
            rx = 條件式.get((c, l, w))
            if rx is None or rx.search(句子):
                out.append((庫[c], w))
        return out
    if 語 in (None, "zh"):
        for w in sorted({k[1] for k in _詞 if k[0] == "zh"}, key=lambda w: (-len(w), w)):
            if w in 句子 and (r := 候("zh", w)):
                return r
    if 語 in (None, "en"):
        for t in re.findall(r"[a-z]+", 句子.lower()):
            if r := 候("en", t):
                return r
    return []


def 找(句子, 上位們=None, 語=None):
    """只有一個候選 → (概念記錄, 命中的詞)；沒有、或分不出是哪一個（好幾個候選）→ (None, None)。要看全部候選用 找全。
    （Codex 11-29 05:47 抓到：原本一詞多概念時默默取先登記的那個，結果跟模組載入順序走。）"""
    r = 找全(句子, 上位們, 語)
    return r[0] if len(r) == 1 else (None, None)


# ---------------------------------------------------------------- v0.25 句型：格子＋語序也放進概念的那一筆，讀和說都從它生出來
# 句型寫法：一句話，格子用 {名} 表示。{動}＝這個概念的任何一個說法；其餘格子照 格式 表認字。
# 卡＝這個句型讀出來寫成卡上哪一行：(卡上的概念名, [參數…])，參數寫格子名；"-量"＝負的量；其他字原樣放。
格式 = {"en": {"人": r"(?:[A-Z][a-z]+|[Tt]he [a-z]+)", "量": r"\$?\d[\d,]*(?:\.\d+)?", "物": r"[a-z]+(?: [a-z]+)??"},
      "zh": {"人": r"[\u4e00-\u9fff]{1,4}?", "量": r"\d[\d,]*(?:\.\d+)?(?: ?[個顆張本枝杯塊條件隻罐瓶包元])?", "物": r"[\u4e00-\u9fff]{1,4}"}}
人格 = ("主體", "給方", "收方")
_句型 = []         # (上位 或 None, 概念 或 None, 卡, {語: [句型…]})


def 句型(卡, en=(), zh=(), 上位=None, 概念=None):
    """登記句型。給 上位＝這個上位底下每個概念都能用（流出的每個去處都是「誰 動 幾個 什麼」）；給 概念＝只有它用。"""
    _句型.append((上位, 概念, 卡, {"en": list(en), "zh": list(zh)}))


def _可用(概念):
    r = 庫[概念]
    return [(卡, 型) for 上, 概, 卡, 型 in _句型 if 概 == 概念 or (概 is None and 上 == r["上位"])]


def _單數(w):
    from .詞形 import 單數                        # v0.46：接 語形\還原.py，不再自己列規則
    return 單數(w)


def _複數(w, 量):
    return w if str(量) in ("1", "one") or w.endswith("s") or not re.fullmatch(r"[a-z ]+", w) else w + ("es" if w.endswith(("x", "ch", "sh")) else "s")


def 說句(概念, 值, 語="en", 動=None):
    """卡上的值 → 一句話。值＝{格子名: 值}。動＝指定用哪個說法（例如原句那個詞）；沒給就挑一個（英文挑第三人稱的寫法）。讀不出格子 → None。"""
    if 概念 not in 庫:
        return None
    詞 = 庫[概念]["說法"][語]
    動 = 動 or next((w for w in 詞 if 語 == "en" and w.endswith("s") and not w.endswith("ss")), 詞[0] if 詞 else None)
    for 卡, 型 in _可用(概念):
        for t in 型[語]:
            需 = set(re.findall(r"\{(.+?)\}", t)) - {"動"}
            if 動 is None or not 需 <= set(值):
                continue
            填 = dict(值, 動=動)
            if 語 == "en":
                填 = {k: (str(v)[:1].upper() + str(v)[1:] if k in 人格 else _複數(str(v), 值.get("量")) if k == "物" else v) for k, v in 填.items()}
            return re.sub(r"\{(.+?)\}", lambda m: str(填[m.group(1)]), t)
    return None


def 讀句(句子, 語="en", 上位們=None):
    """一句話 → [(概念名, 卡上那一行 {"概念", "參數"}, 命中的說法)…]（可能不只一種讀法：一詞多概念時每種都回）。讀不出來 → []。"""
    句 = (句子 or "").strip().rstrip(".。!！")
    out = []
    for c, r in 庫.items():
        if (上位們 is not None and r["上位"] not in 上位們) or not r["說法"][語]:
            continue
        for 卡, 型 in _可用(c):
            for t in 型[語]:
                def 換(m):
                    k = m.group(1)
                    if k == "動":
                        return "(?P<動>" + "|".join(sorted(map(re.escape, r["說法"][語]), key=len, reverse=True)) + ")"
                    return f"(?P<{k}>" + 格式[語]["人" if k in 人格 else k] + ")"
                pat = re.sub(r"\\\{(.+?)\\\}", 換, re.escape(t)).replace("\\ ", " ?" if 語 == "zh" else " ")
                m = re.fullmatch(pat, 句, 0 if 語 == "zh" else re.I) if 語 == "zh" else re.fullmatch(pat, 句)
                if not m:
                    continue
                g = m.groupdict()
                def 值(k):
                    if k in ("量", "-量"):
                        v = re.sub(r"[^\d.]", "", g["量"])
                        return ("-" + v) if k == "-量" else v
                    if k in 人格:
                        return re.sub(r"^[Tt]he ", "", g[k]).lower()
                    if k == "物":
                        return _單數(g[k]) if 語 == "en" else g[k]
                    return k
                out.append((c, {"概念": 卡[0], "參數": [值(k) for k in 卡[1]]}, g.get("動")))
    return out


# ---------------------------------------------------------------- v0.30 資料在 知識庫\概念說法.json（共用的那一份）；這裡只負責讀
資料檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "知識庫", "概念說法.json")


def 載入(路徑=None):
    """讀共用的概念說法。照檔內順序（＝概念名排序）登記，所以結果和哪個模組先載入無關。"""
    with open(路徑 or 資料檔, encoding="utf-8") as f:
        d = json.load(f)
    庫.clear(); _詞.clear(); _句型.clear(); 條件式.clear()
    for x in sorted(d["概念"], key=lambda x: x["概念"]):
        r = 登(x["概念"], x["層"], 上位=x.get("上位"), 標記=x.get("標記"), en=", ".join(x["說法"].get("en", [])), zh=", ".join(x["說法"].get("zh", [])))
        r["註"].update(x.get("註", {})); r["例"] = list(x.get("例", []))
        for w in x.get("條件的詞", []):
            r["條件"][w] = x.get("條件", "")
        for 語, m in (x.get("條件式") or {}).items():
            for w, rx in m.items():
                條件式[(x["概念"], 語, w)] = re.compile(rx, re.I)
    for y in d.get("句型", []):
        句型((y["卡"][0], list(y["卡"][1])), en=y["句型"].get("en", ()), zh=y["句型"].get("zh", ()), 上位=y.get("上位"), 概念=y.get("概念"))
    return d.get("_meta", {})


條件式 = {}        # (概念, 語, 詞) → 編好的正規式：句子對得上，這個詞才算這個概念
載入()
