# -*- coding: utf-8 -*-
r"""A1 第四十三任：族內綁定（【改動】，錯靠設計擋；接 A1四十二 綁定掃描的輸出）。

出口的 綁定核對（A1四十二）是「整題」看物，很多族因為題目本來就有別的物（friends、hours、$）會誤拒，政策只好關掉 物。
這裡改成「族內」看：族自己知道哪幾個子句是帳（起點／加／減／剩），只核那些子句的物要綁上所求。
  帳物核(問, 帳句們, 可換=())：帳句裡「數字／more 後面的物」(A1四十二.物們) 要和所求物同物（同詞或 集合.屬於 子類，兩向都算）；
      所求沒有物（how much／what）時，帳句的物要彼此一致。可換＝族內有換算的容器物（each pie makes 8 slices 的 pie）。
  開關 --不要A1四十三族內綁定（只供兩臂量測）。
"""
import os
import re
import sys

import 英文樣板_A1四十二 as A42


def 全關():
    """兩臂量測用：環境變數 A1四十三=0 或 --不要A1四十三 → 本任全部改動關掉（外池.py 判 --基 "A1四十三=0" --臂 "A1四十三=1"）"""
    return "--不要A1四十三" in sys.argv or os.environ.get("A1四十三") == "0"


def _開():
    return "--不要A1四十三族內綁定" not in sys.argv and not 全關()


def _同1(x, y):
    """同詞，或 x 是 y 的子類（方式＝部分 的不算：slice 是 cake 的部分，但帳上 2 slices ≠ 2 cakes）"""
    if x == y:
        return True
    try:
        b = A42._集合().屬於(x, y)
        return b.get("種") == "答" and b.get("值") == 1 and b.get("方式") != "部分"
    except Exception:
        return False


def _同(x, y):
    return _同1(x, y) or _同1(y, x)


_前可跳 = set("new more other extra additional times as many much fewer less different whole full half the a an".split())
_虛 = set("""are is was were be been being will would can could did does do have has had them it they him her he she us we you i
its this that these those there""".split())


def _寬物們(st):
    """A1四十二.物們 只取片語最後一字（100 books before it → it）；族內版：數字後面那段片語的每個字都算候選，
    片語裡有一個字綁上所求就算綁上（寬；換物反例的 pebbles 片語裡沒有所求物，照樣擋）"""
    W = A42._詞(st)
    w = [x.lower() for x in W]
    out = []
    for i, x in enumerate(w):
        是數 = re.fullmatch(A42._數, x) is not None
        if not (是數 or x in ("more", "fewer", "less") or (x in ("many", "much") and i and w[i - 1] == "as")):
            continue
        if 是數 and i and (w[i - 1] == "$" or w[i - 1] in A42._境介):
            continue
        run, j = set(), i + 1
        while j < len(w) and j < i + 5:
            y = w[j]
            if y in ("of",) and run:
                j += 1
                continue
            if not re.fullmatch(r"[a-z]+", y) or re.fullmatch(A42._數, y) or W[j][0].isupper() or y in _虛:
                break
            if y not in A42._停 and y not in A42._非物:
                run.add(A42._單(y))
            elif run or y not in _前可跳:
                break
            j += 1
        if run:
            out.append(frozenset("$" if a in A42._錢 else a for a in run))
    return out


def 帳物核(問, 帳句們, 可換=()):
    """回 拒答理由 或 None"""
    if not _開():
        return None
    可換 = {A42._單(w) for w in 可換}
    # has 20 pens left：物們 遇到尾巴 left 會整段不算 → 先去掉剩量副詞
    帳句們 = [re.sub(r"(?i)\b(?:left|remaining|left over|in all|in total)\b|\b\d+(?:st|nd|rd|th)\b", " ", st) for st in 帳句們]
    物 = [a for st in 帳句們 for a in _寬物們(st) if not a <= 可換]
    X = A42.問物(問)
    if X:
        壞 = sorted({"/".join(sorted(a)) for a in 物 if not any(_同(x, X) for x in a)})
        return f"族內物沒綁：所求 {X}，帳句有 {'、'.join(壞)}" if 壞 else None
    for a in 物[1:]:
        if not any(_同(x, y) for x in a for y in 物[0]):
            return f"族內物沒綁：帳句的物 {'/'.join(sorted(物[0]))}、{'/'.join(sorted(a))} 不一致"
    return None


# ─────────────────────────── 新族（【新增】）───────────────────────────
from fractions import Fraction

_免 = r"(?:free(?: of charge)?|for free|complimentary|at no (?:extra )?(?:cost|charge)|on the house)"   # free 的同義說法（說法表 A1 行同步）
_N = r"(\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
_詞數 = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}


def _值(x):
    return Fraction(_詞數.get(x.lower(), x))


def _ok(v, 過程):
    return {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}


def 部分免費寬(q):
    """N X（單價 $C：at $C per X／that cost $C each／$C each）＋ K of them are free（complimentary／at no cost…）
    ＋ How much (money) does P pay/spend → (N−K)×C。主 agent :47 手拆（NIM 變形 部分免費-1：offers Sofia 18 ballet sessions at $9
    per session, and 5 of those sessions are complimentary）。綁定：N 的物＝單價的物（per X）＝免費的物（of those X）；
    人名最多一個，問句的人＝付錢的人（offers P 的受方也算）；數字剛好吃 N、C、K 三個。"""
    p = A42.拆(q)
    if not p:
        return None
    陳, 問 = p
    mq = re.fullmatch(r"(?i)how much(?: money)? (?:does|did|will|do) ([A-Z][a-z]+|he|she|they) (?:have to |need to )?(?:pay|spend)(?: in total| altogether| for (?:them|it|the [a-z]+))?\?", 問.strip())
    if not mq:
        return None
    文 = " ".join(陳)
    # A1 第五十九任【改動】（主 agent 轉 視窗Claude／Codex：前面多一句 Sofia is 12 years old. 就拒；使用者 12-03 07:53「數字都要用到」只通報不擋）：
    #   數字至少 3 個（N、C、K 要讀得到）；多出來沒用到的數 → 過程標【未用：干擾】照答，不擋。A1五十九=0 → 舊路（剛好 3 個）。
    寬59 = os.environ.get("A1五十九") != "0"
    if (len(A42._數們(文)) < 3 if 寬59 else len(A42._數們(文)) != 3) or A42._數們(問):
        return None
    m量 = re.search(rf"(?i)\b{_N} ((?:[a-z]+ )?)([a-z]+?)(?:s)? (?:at|for|that cost|which cost|costing) \$(\d+(?:\.\d+)?) (?:per|each|a|an|for each) ?([a-z]+)?", 文)
    if not m量:
        return None
    N, X, C, X2 = _值(m量.group(1)), A42._單(m量.group(3) + "s"), Fraction(m量.group(4)), m量.group(5)
    if X2 and X2.lower() not in ("each",) and A42._單(X2) != X and not re.fullmatch(r"(?i)each", X2 or ""):
        return None
    _of = r"(?:of (?:them|those|these|the)(?: (?!(?:are|were|is|was|will|for|free)\b)([a-z]+))? )?"
    m免 = re.search(rf"(?i)\b{_N} {_of}(?:(?:are|were|is|was|will be|are being) (?:given |offered |provided )?{_免}|"
                    rf"(?:for free|free of charge))", 文) or \
        re.search(rf"(?i)\bgets? {_N} {_of}{_免}", 文)
    if not m免:
        return None
    K, X3 = _值(m免.group(1)), m免.group(2)
    if X3 and A42._單(X3) != X:
        return None
    if K > N:
        return None
    名 = A42.人名們(文) | A42.人名們(re.sub(r"^\W*[A-Za-z]+", "", 問))
    if len(名) > 1:
        return None
    v = (N - K) * C
    步 = [f"短句：{X} 共 {N}；免費 {K}；單價 ${C}", f"等式：付費數＝{N}−{K}＝{N - K}；花費＝{N - K}×{C}"]
    if 寬59 and len(A42._數們(文)) > 3:
        用 = {m量.span(1), m量.span(4), m免.span(1)}
        未 = [x for x in re.finditer(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", 文) if not any(a <= x.start() < b for a, b in 用)]
        # A1 第六十任【改動】（主 agent 急件 12-05：$5 delivery／$3 off 被標干擾 → 答 36 真錯）：沒用到的數先當【未用】；
        #   只有句級證明跟所求無關才可標【干擾】照答——那一句是「P is N years old」，或那一句完全沒有錢、沒有所買的物、
        #   也沒有錢的增減詞（運費、折扣、稅、小費…一律算相關）。證不了 → 不答。
        for x in 未:
            if os.environ.get("A1六十") != "0" and not _干擾句60(文, x, X):
                return None
        步.append("【未用：干擾】" + "、".join(x.group(0) for x in 未) + "（句級證明無關：年齡句／無錢無物句；A1六十）")
    return _ok(v, 步)


_錢增減60 = r"\$|dollars?|cents?|bucks?|pay|pays|paid|paying|fee|fees|delivery|shipping|postage|handling|discount|off|coupon|tax|taxes|tip|tips|charge[sd]?|cost|costs|price|prices|save[sd]?|extra|plus|surcharge|refund|rebate|deposit|total|spend|spent|bill"


def _干擾句60(文, x, X):
    """A1 第六十任：數 x 所在那一句能不能證明跟「花多少錢」無關。年齡句（Ben is 12 years old）→ 無關；
    那一句沒有錢的詞、沒有錢的增減詞、也沒有所買的物 X → 無關；其餘 → 有關（不可當干擾）。"""
    頭 = 文.rfind(".", 0, x.start()) + 1
    尾 = 文.find(".", x.end())
    句 = 文[頭:尾 if 尾 >= 0 else len(文)].strip()
    if re.fullmatch(rf"(?:[A-Z][a-z]+|He|She|They)(?:'s [a-z]+)? (?:is|was|are|were|turned|turns) {re.escape(x.group(0))} years? old", 句):
        return True
    if re.search(rf"(?i)\b(?:{_錢增減60})\b", 句) or "$" in 句:
        return False
    if X and re.search(rf"(?i)\b{re.escape(X.rstrip('s'))}", 句):
        return False
    return True


_長單 = r"(?:inch(?:es)?|feet|foot|yards?|miles?|meters?|metres?|centimeters?|centimetres?|millimeters?|kilometers?|cm|mm|m|km|ft|in)"
_縮詞 = r"(?:shorter|reduced|decreased|shortened|smaller|less)"


def 縮短百分比(q):
    """使用者 12-03 10:18：英文繞來繞去的說法都對到標準動作 cut(X, p%)：X 長 L → cut(X, p%) → len(X)＝L·(1−p/100)。
    NIM 第三輪換說法（A1三十二 時序帳-1／-4 種子）：became 20% shorter／its length decreased by 15%／was reduced by 30%／
    was shortened by 20%／trimmed to be 15% shorter／cut to be 10% shorter。
    綁定：問句的物＝起點的物（rope≠plank → 拒）；問句點名別的單位 → 拒；before that（順序標記）→ 拒（未做改序）；
    數字剛好兩個（L、p）。"""
    t = re.sub(r"\s+", " ", q.strip())
    if re.search(r"(?i)\b(?:before (?:that|this|then)|longer|increased|grew|extended|stretched by)\b", t):
        return None
    數 = re.findall(r"\d+(?:\.\d+)?", t)
    if len(數) != 2:
        return None
    m起 = re.search(rf"(?i)\b(?:a|an|the) (?:piece of |length of )?((?:[a-z]+ ){{0,2}}?)([a-z]+) (?:is|was|measures|measured|measuring|that (?:originally )?(?:stretched to|measured)|"
                    rf"had an? (?:initial |original )?length of|has a length of|with a length of)( an? (?:initial |original )?length of)? (\d+(?:\.\d+)?) ({_長單})\b(?: long| in length)?", t)
    if not m起:
        return None
    X, L, U = m起.group(2).lower(), Fraction(m起.group(4)), m起.group(5).lower()
    mp = re.search(rf"(?i)(?:{_縮詞} by (\d+(?:\.\d+)?) ?(?:%|percent)|(\d+(?:\.\d+)?) ?(?:%|percent) (?:shorter|smaller|less long))", t)
    if not mp:
        return None
    p = Fraction(mp.group(1) or mp.group(2))
    if not 0 < p < 100:
        return None
    問 = re.split(r"(?<=[.!?,])\s+(?=[A-Za-z])", t)[-1]
    if not problem_問長(問):
        return None
    # 綁定：問句的物要是起點的物
    物問 = re.findall(r"(?i)\b(?:the|its|it's) ([a-z]+)(?:'s)?\b", 問)
    物問 = [A42._單(w) for w in 物問 if w.lower() not in ("length", "new", "current", "final", "original", "remaining", "size")]
    if 物問 and any(w != A42._單(X) for w in 物問):
        return None
    u問 = re.findall(rf"(?i)\b{_長單}\b", 問)
    if any(A42._單(u.lower()) != A42._單(U) for u in u問):
        return None
    v = L * (1 - p / 100)
    return _ok(v, [f"短句：{X} 長 {L} {U}｜cut({X}, {p}%)", f"等式：len({X})＝{L}×(1−{p}/100)＝{v} {U}"])


def problem_問長(問):
    return re.search(r"(?i)^(?:how long is (?:the|its|it)\b|what (?:is|was) (?:the|its|it'?s) (?:[a-z]+'s )?(?:new |current |final |remaining )?length\b|"
                     r"what (?:is|was) the (?:[a-z]+ )?[a-z]+'s (?:new |current |final )?length\b|what (?:is|was) the (?:new |current |final )length of\b)", 問) is not None


族們 = (("部分免費寬", 部分免費寬), ("縮短百分比", 縮短百分比))


def 試(q):
    """英文樣板_A1三十三.試 尾端（A1四十二 之後）呼叫：回 (族名, 結果) 或 None。"""
    if "--不要A1四十三樣板" in sys.argv or 全關():
        return None
    for 名, f in 族們:
        if f"--不要A1四十三{名}" in sys.argv:
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return 名, r
    return None


_代 = {"He", "She", "They", "It", "We", "I", "You"}


def 帳人(問, 主詞們, 帳句們):
    """帳的主人要是同一人：帳句的人名主詞＋帳句裡的 X's 所有格＋問句裡的人名（句首字不算），合起來只能有一個名字。
    換人反例：Zoltan has 3 boxes… If Kim gave 5 crayons to Joe → Zoltan／Kim 兩個帳主 → 拒。回 理由 或 None。"""
    if not _開():
        return None
    名 = {n for n in 主詞們 if re.fullmatch(r"[A-Z][a-z]+", n) and n not in _代}
    for st in 帳句們:
        名 |= set(re.findall(r"\b([A-Z][a-z]+)['’]s\b", st))
    問2 = re.sub(r"^\W*[A-Za-z]+", "", 問)
    名 |= {n for n in re.findall(r"\b[A-Z][a-z]+\b", 問2) if n not in A42._非名}
    return f"族內人沒綁：帳主有 {'、'.join(sorted(名))}" if len(名) > 1 else None
