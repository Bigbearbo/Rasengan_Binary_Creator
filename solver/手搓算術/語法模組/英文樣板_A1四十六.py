# -*- coding: utf-8 -*-
r"""A1 第四十六任【新增】：NIM 第四輪（NIM候選_1203.jsonl 第 439 列起）A1 種子拒答最多的族，放寬讀法（綁定照樣查）。
接 英文樣板_A1三十三.試 尾端（A1四十五 之後；只在原本拒答時試，已會答的路一行不動）。

觸發詞（使用者 22:16「詞碼觸發」；電腦Codex #380 增量重跑用）：寫在本檔族常數 觸發詞 = {族名: {詞…}}。
  題目（小寫）一個觸發詞都沒有 → 這族不試（入口先擋，省時間；也是增量重跑的索引）。

開關：環境變數 A1四十六=0 → 本任全部關（外池.py 判 --基 "A1四十六=0" --臂 "A1四十六=1"）；--不要A1四十六樣板；--不要A1四十六<族名>。
"""
import os
import re
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))


def 全關():
    return "--不要A1四十六樣板" in sys.argv or os.environ.get("A1四十六") == "0"


def _A42():
    import 英文樣板_A1四十二 as A42
    return A42


def _拆(q):
    p = _A42().拆(q)
    if not p:
        # 祈使問句（Find／Determine／Calculate … .）＝問句（NIM 縮短百分比-3／反序：Determine the ribbon's initial length.）
        s = [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z$\d])", q.strip()) if x]
        if len(s) >= 2 and "?" not in q and re.match(r"(?:Find|Determine|Calculate|Compute|Work out) ", s[-1]):
            return [x.strip() for x in s[:-1]], s[-1].strip()
        return None
    return [x.strip() for x in p[0]], p[1].strip()


def _ok(v, 過程):
    return {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}


def _單(w):
    return _A42()._單(w.lower())


def _同(a, b):
    if not a or not b:
        return False
    a, b = _單(a), _單(b)
    return a == b or a.rstrip("s") == b.rstrip("s")


def _名們(t):
    import 英文樣板_A1四十四 as A44
    out = []
    for w, a, b in A44.名位(t):
        if w.endswith("ing") and " " not in w:      # 句首分詞（Rowing his rowboat…, Marco …）不是人名
            continue
        if w not in out:
            out.append(w)
    return out


_詞數 = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20}
_數詞RX = "|".join(_詞數)
_N = r"(\d+(?:\.\d+)?)"


def _值(w):
    w = w.lower().replace(",", "").lstrip("$")
    if w in _詞數:
        return Fraction(_詞數[w])
    try:
        return Fraction(w)
    except Exception:
        return None


def _數位(s):
    """陳述裡的數：[(值, 起, 迄)]；$、逗號去掉；數字詞也算；1/4 算一個；N% 算一個（值 N）。"""
    out = []
    for m in re.finditer(rf"(?<![\w./])\$?(\d+(?:,\d{{3}})*(?:\.\d+)?(?:/\d+)?)%?(?![\w/])|(?<![\w-])({_數詞RX})(?![\w-])(?! (?:night|day|morning|afternoon|evening|weekend|time|years? ago|months? ago|weeks? ago|seasons? ago)\b)", s, re.I):
        out.append((m.group(1) or m.group(2), m.start(), m.end()))
    return out


_分詞 = {"half": Fraction(1, 2), "a half": Fraction(1, 2), "one-half": Fraction(1, 2), "a third": Fraction(1, 3), "one-third": Fraction(1, 3),
        "a quarter": Fraction(1, 4), "one-quarter": Fraction(1, 4), "one-fourth": Fraction(1, 4), "a fourth": Fraction(1, 4), "one-fifth": Fraction(1, 5),
        "two-thirds": Fraction(2, 3), "three-quarters": Fraction(3, 4), "three-fourths": Fraction(3, 4), "two-fifths": Fraction(2, 5),
        "three-fifths": Fraction(3, 5), "four-fifths": Fraction(4, 5), "three-eighths": Fraction(3, 8), "one-sixth": Fraction(1, 6),
        "one-eighth": Fraction(1, 8), "one-tenth": Fraction(1, 10)}
_倍詞 = {"twice": 2, "double": 2, "triple": 3, "thrice": 3}
_分RX = r"\d+/\d+|" + "|".join(sorted(map(re.escape, _分詞), key=len, reverse=True))
_倍RX = rf"(?:twice|double|triple|thrice|(?:\d+|{_數詞RX}) times|{_分RX})"


def _倍值(w):
    w = w.lower().strip()
    if w in _倍詞:
        return Fraction(_倍詞[w])
    if w in _分詞:
        return _分詞[w]
    m = re.fullmatch(rf"(\d+|{_數詞RX}) times", w)
    if m:
        return _值(m.group(1))
    if re.fullmatch(r"\d+/\d+", w):
        return Fraction(w)
    return None


_總RX = r"\b(?:in total|in all|altogether|total|combined|together|all together|so far|over the (?:two|three|four|both|\d+) [a-z]+|over the (?:weekend|summer)|across (?:both|the (?:two|three|four|\d+)) [a-z]+|over both [a-z]+|that day)\b"


# ─────────────────────────── 族一：期段鏈合計 ───────────────────────────
_月們 = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
_期RX = (r"\b(?:(?:on|in|during) )?(?:(?:the|her|his|their|its) )?"
         r"(?P<L>monday|tuesday|wednesday|thursday|friday|saturday|sunday|" + "|".join(_月們) +
         r"|morning|afternoon|evening|yesterday|today|before lunch|after lunch|"
         r"(?:first|second|third|fourth) (?:week|day|month|year)|"
         r"(?:following|next|previous|prior) (?:week|day|month|year)|(?:week|day|month|year) after(?: that)?|(?:week|day|month|year) before|"
         r"(?:last|this) (?:year|season|month|week)|(?:a|one|two|three) (?:years?|months?|weeks?|seasons?) ago)\b")
_序詞 = re.compile(r"^(?:following|next) |^(?:week|day|month|year) after")
_前詞 = re.compile(r"^(?:previous|prior) |^(?:week|day|month|year) before")


def _期名(s):
    m = re.search(_期RX, s, re.I)
    return (m.group("L").lower(), m) if m else (None, None)


def 期段鏈合計(q):
    """一個人、幾個期段（星期／月份／早午／午餐前後／第幾週／隔月…）各一筆量；後面的期段用「比某期多／少 K」「是前一期的 k 倍」接上；
    問合計（in total／over the two days／across the three months…）→ 解每期、加總。也收「問某一期」。
    （NIM 第四輪 期間鏈合計-1／2／3 換說法）手拆：Saturday＝Sunday−7；Saturday＝15 → Sunday＝22；合計 37。
    綁定：只一個人名；每段剛好一個數；比較對象要是已出現的期段（或 the previous／that amount＝前一段）；問的物＝第一筆的物（錢題全是 $）；
    問句說了期數（two days／three months／weekend）要等於期段數。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    if len(_名們(" ".join(陳) + " " + 問)) > 1:
        return None
    段們 = []
    for s in 陳:
        for x in re.split(r",? (?:and|but|while) (?=(?:\$?\d|" + _數詞RX + r")\b)", s):
            段們.append(x.strip())
    值 = {}            # 期名 → Fraction
    關 = []            # (a, b, 種, c)：a＝b＋c（加）／a＝b×c（乘）
    序 = []            # 期名（依出現順序）
    匿 = 0
    物 = None          # 第一筆量後面的詞（最多 3 個）＝物的候選
    錢 = None
    基 = None
    基物 = set()
    for s in 段們:
        數 = _數位(s)
        ht = re.split(r"\bthan\b", s, maxsplit=1)
        頭, 尾 = ht[0], (ht[1] if len(ht) > 1 else "")
        mm = re.search(rf"\b({_倍RX}) (?:that (?:amount|many|number|much)|as (?:much|many)|the (?:amount|number))\b", 頭, re.I)
        if not 數 and not mm:
            if _期名(s)[0] and re.search(r"\d", s):
                return None
            continue
        # GSM 開發 train-5659（increased by 15%）、train-2434（10 fewer than twice that number）：百分比增減、倍數＋差合寫 → 本族不收
        if "%" in s or re.search(r"(?i)\b(?:increased|decreased|rose|fell|grew|dropped|went up|went down) by\b", s):
            return None
        if mm and re.search(r"(?i)\b(?:more|fewer|less|lower|higher)\b", s):
            return None
        # 起始存量（If the museum already had 150 paintings before adding any new ones…）：所有期段之前的量，問 now 時加上
        if (len(數) == 1 and not mm and not 尾 and re.search(r"\b(?:had|owned|offered|kept|held|already had)\b", s)
                and re.search(r"\bbefore (?!lunch)", s)):
            if 基 is not None:
                return None
            基 = _值(數[0][0])
            基物 = set(re.findall(r"[a-z]+", s[數[0][2]:數[0][2] + 30])[:3])
            continue
        L, mL = _期名(頭)
        if L is None:
            if not 序 and not mm and len(數) == 1:
                L = "起"
            else:
                return None
        前 = 序[-1] if 序 else None
        if _序詞.search(L):
            if 前 in _月們 and L.endswith("month"):
                L = _月們[(_月們.index(前) + 1) % 12]
            else:
                匿 += 1
                L = f"匿{匿}"
        elif _前詞.search(L):
            return None
        if L in 序:
            # 同一期第二次出現：只准給絕對值（Saturday 先被比較、後給量）
            pass
        else:
            序.append(L)

        def 參照(t):
            R, _ = _期名(t)
            if R is None or _前詞.search(R) or re.search(r"\b(?:previous|prior|before)\b", t) and R is None:
                return 前
            if R not in 序 or R == L:
                # 沒出現過的期名：前一段是「隔月／隔週」匿名段才綁上（the third week … than in the second week）
                if R != L and 前 and 前.startswith("匿"):
                    return 前
                if R != L and R not in 序:
                    序.append(R)       # 比較對象是還沒給量的期（Saturday than Sunday）
                    return R
                return None
            return R
        if mm:
            k = _倍值(mm.group(1))
            if k is None:
                return None
            if len(數) != (1 if re.match(r"\d|" + _數詞RX, mm.group(1), re.I) else 0):
                return None
            mas = re.search(r"(?i)\bas (?:much|many)(?: [a-z]+)? as (.+)$", 頭)
            if mas:                                       # half as many as Saturday：參照點名的期段（自指 as Sunday → 拒；GSM train-2434）
                R = 參照(mas.group(1))
            else:
                R = 參照(尾) if 尾 else 前
            if R is None or R == L:
                return None
            關.append((L, R, "乘", k))
            continue
        if len(數) != 1:
            return None
        n, a, b = 數[0]
        v = _值(n)
        if v is None:
            return None
        後 = s[b:b + 40]
        if 錢 is None:
            錢 = "$" in s[max(0, a - 1):b]
        elif 錢 != ("$" in s[max(0, a - 1):b]):
            return None
        md = re.match(r"\s*(?:([a-z]+(?: [a-z]+)?) )?(more|fewer|less|lower|higher|greater|extra)\b", 後, re.I)
        if 尾:
            if not md:
                return None
            R = 參照(尾)
            if R is None or R == L:
                return None
            sg = -1 if md.group(2).lower() in ("fewer", "less", "lower") else 1
            關.append((L, R, "加", sg * v))
            if md.group(1) and not 錢 and 物 is None:
                物 = md.group(1).split()
            continue
        if md:
            return None
        if L in 值 and 值[L] != v:
            return None
        值[L] = v
        if not 錢 and 物 is None:
            物 = re.findall(r"[a-z]+", 後)[:3]
    if len(序) < 2 or not 關:
        return None
    for _ in range(len(關) + 2):
        for a, b, 種, c in 關:
            if b in 值 and a not in 值:
                值[a] = 值[b] + c if 種 == "加" else 值[b] * c
            elif a in 值 and b not in 值:
                值[b] = 值[a] - c if 種 == "加" else 值[a] / c
    for a, b, 種, c in 關:
        if a not in 值 or b not in 值:
            return None
        if 值[a] != (值[b] + c if 種 == "加" else 值[b] * c):
            return None
    if any(x not in 值 or 值[x] < 0 for x in 序):
        return None
    ql = 問.lower()
    # 問句的物
    mq = re.match(r"(?i)how many ([a-z]+(?: [a-z]+)?) (?:did|does|do|were|was|has|have|had|are|is)\b", 問) or \
        re.match(r"(?i)what is the total number of ([a-z]+(?: [a-z]+)?) (?=[A-Z]|he |she |they )", 問)
    if mq:
        if 錢:
            return None
        w = mq.group(1).split()
        if not 物 or not any(_同(a, b) for a in w for b in 物):
            return None
        if 基 is not None and not any(_同(a, b) for a in w for b in 基物):
            return None
    elif re.search(r"\b(?:how much|amount|earned|made|taken in|take in|how many dollars)\b", ql):
        if not 錢:
            return None
    else:
        return None
    if 基 is not None:
        if not re.search(r"\bnow\b", ql) or re.search(r"\b(?:more|fewer|less|than)\b", ql):
            return None
        # 起始＋各期「加進來」：每期段都要是流入動詞，不准有流出動詞（sold／lost／gave…）
        for s in 段們:
            if re.search(r"\bbefore (?!lunch)", s):
                continue
            if re.search(r"\b(?:sold|lost|gave|removed|donated|spent|used|ate|broke|threw|retired|discarded)\b", s):
                return None
            if (_數位(s) or re.search(_倍RX, s)) and not re.search(r"\b(?:added|adds|planted|bought|introduced|got|received|acquired|built|made|collected|displayed|purchased)\b", s):
                return None
        v = 基 + sum(值[x] for x in 序)
        return _ok(v, [f"短句：起始 {基}；" + "；".join(f"{x} 加 {值[x]}" for x in 序), f"所求：{基}＋{'＋'.join(str(值[x]) for x in 序)}＝{v}"])
    if re.search(_總RX, ql):
        mk = re.search(r"\b(?:over|across) (?:the )?(two|three|four|both|\d+) ", ql)
        if mk:
            k = {"both": 2}.get(mk.group(1)) or _值(mk.group(1))
            if k != len(序):
                return None
        if "weekend" in ql and len(序) != 2:
            return None
        v = sum(值[x] for x in 序)
        return _ok(v, ["短句：" + "；".join(f"{x}＝{值[x]}" for x in 序), "等式：" + "；".join(f"{a}＝{b}{'＋' if 種 == '加' and c >= 0 else ('−' if 種 == '加' else '×')}{abs(c) if 種 == '加' else c}" for a, b, 種, c in 關),
                       f"所求：合計＝{'＋'.join(str(值[x]) for x in 序)}＝{v}"])
    Q, _ = _期名(問)
    if Q and Q in 值 and not re.search(r"\b(?:more|fewer|less|than|difference)\b", ql):
        return _ok(值[Q], ["短句：" + "；".join(f"{x}＝{值[x]}" for x in 序), f"所求：{Q}＝{值[Q]}"])
    return None


# ─────────────────────────── 族二：盒裝合計寬 ───────────────────────────
_停 = {"each", "apiece", "in", "per", "and", "into", "inside", "plus", "to", "on", "at", "for", "that", "which"}
_泛物 = {"item", "thing", "object"}


def 盒裝合計寬(q):
    """N 個容器、每個 K 件（with／containing／holding／that each carry K X each／apiece／per C／in each）＋ 單一容器 K 件（1 cup with 9 markers／
    put 12 X into a single sack）→ Σ N×K。（NIM 第四輪 盒裝合計-1／2 換說法）手拆：4×8＋3×5＋2×7＝61。
    綁定：陳述的數全部要被組吃掉；至少兩組；每組的物＝所求物（同字、或 集合 屬於、或所求是 items）。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    mq = re.match(r"(?i)how many ((?:[a-z]+ ){0,2}?[a-z]+) (?:are|does|did|is|do|were|will|has|have|can)\b", 問)
    if not mq or not re.search(r"(?i)\b(?:in all|altogether|in total|total|together|have|now|combined)\b", 問):
        return None
    Y = mq.group(1).split()[-1]
    # GSM 開發 train-1221（How many ducks and ducklings…：容器 ducks 本身也要算）：問句問兩種東西 → 不收
    if re.match(r"(?i)how many [a-z]+ and [a-z]+\b", 問):
        return None
    組 = []
    用 = set()
    for m in re.finditer(rf"\b(\d+|a single|one|a|an) ((?:[a-z]+ ){{0,2}}?)([a-z]+) (?:of [a-z]+(?: [a-z]+)? )?(?:(?:that|which) (?:each )?)?(?:with|containing|holding|carrying|carry|carries|contain|contains|hold|holds|having|of) (\d+) ", 文):
        n = m.group(1)
        C = m.group(3)
        if C in ("of", "with") or re.fullmatch(r"\d+", C):
            continue
        k = Fraction(m.group(4))
        rest = 文[m.end():]
        ws = []
        for w in re.findall(r"[a-z-]+|[^a-z\s-]", rest[:60]):
            if w in _停 or not re.fullmatch(r"[a-z-]+", w) or len(ws) >= 3:
                break
            ws.append(w)
        if not ws:
            continue
        X = ws[-1]
        after = rest[len(" ".join(ws)):].strip()
        單 = n in ("a single", "one", "a", "an", "1")
        每 = re.match(r"(?:each|apiece|per [a-z]+|in each|in every)\b", after) or re.search(r"\b(?:that|which) each\b", m.group(0)) or re.search(r"\beach (?:carry|contain|hold|have)", m.group(0))
        if not (單 or 每):
            continue
        N = Fraction(1) if 單 and not re.fullmatch(r"\d+", n) else Fraction(n)
        if not 單 and N == 1:
            pass
        組.append((N, C, k, X))
        if re.fullmatch(r"\d+", n):
            用.add(m.start(1))
        用.add(m.start(4))
    for m in re.finditer(r"\b(\d+) ((?:[a-z]+ ){0,2}?)([a-z]+) (?:into|in) (?:a single|one|a|an) (?:[a-z]+ )?[a-z]+\b", 文):
        if m.start(1) in 用:
            continue
        組.append((Fraction(1), "單", Fraction(m.group(1)), m.group(3)))
        用.add(m.start(1))
    if len(組) < 2:
        return None
    for n, a, b in _數位(文):
        if a not in 用:
            return None
    if any(_同(C, Y) for N, C, k, X in 組):
        return None                                       # 容器本身就是所求物（ducks with 5 ducklings each，問 ducks）→ 不收
    同字 = any(_同(X, Y) for N, C, k, X in 組)
    for N, C, k, X in 組:
        # 所求就是某一組的物名（pencils）→ 每組都要同字；類屬只在所求是總稱（fruits）時用（知識庫 eraser 屬於 pencil 這種會誤放）
        if not (_同(X, Y) or (not 同字 and (_單(Y) in _泛物 or _A42()._同快查(_單(X), _單(Y)))) or
                # A1 第五十三任【新增】：所求是多字總稱（baked goods／writing tools）→ 用整個片語查 集合.屬於（常識\集合_事實 上位類）
                (not 同字 and " " in mq.group(1) and os.environ.get("A1五十三") != "0" and
                 (_A42()._同快查(_單(X), mq.group(1).lower()) or _A42()._同快查(X.lower(), mq.group(1).lower())))):    # cookies→cooky（_單 的 ies 規則）→ 原字再查一次
            return None
    v = sum(N * k for N, C, k, X in 組)
    return _ok(v, ["短句：" + "；".join(f"{N} {C}×{k} {X}" for N, C, k, X in 組), f"所求：{'＋'.join(str(N * k) for N, C, k, X in 組)}＝{v}"])


# ─────────────────────────── 族三：總量減每份寬 ───────────────────────────
def 總量減每份寬(q):
    """S has N U (of X) to divide evenly among K C／that is to be used equally to … K C／to hand out equally to K friends／distributed evenly across K C
    ＋ If each／every C (uses／needs／takes／gets) M U ＋ 問 U left／remain／unused／left over → N−K×M。
    （NIM 第四輪 總量減每份-1／2 換說法）手拆：56 碼分 8 盒、每盒 5 → 用 40、剩 16。綁定：只三個數；U、C 前後同字。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(_數位(文)) != 3 or _數位(問):
        return None
    m1 = re.search(rf"\b(?:has|have|had|bought|collected|got|received|owns|purchased) (\d+) ([a-z]+)(?: of ((?:wrapping |gift |masking |duct |sticky )?[a-z]+))?\b([^.]*?)\b(?:among|to|across|between|for|into|on)(?: (?:tie|make|decorate|wrap|fill|cover|share with|give to))? (\d+) (?:[a-z]+ )?([a-z]+)\b", 文)
    if not m1 or not re.search(r"\b(?:equally|evenly)\b", m1.group(4)):
        return None
    N, U, X, K, C = Fraction(m1.group(1)), m1.group(2), m1.group(3), Fraction(m1.group(5)), m1.group(6)
    m2 = re.search(r"\b(?:each|every) ([a-z]+) (?:will )?(?:uses?|needs?|takes?|requires?|is supposed to get|gets?|get|should get|is to get|will get|use|need|take|require) (\d+) ([a-z]+)\b", 文)
    if not m2 or not _同(m2.group(1), C) or not _同(m2.group(3), U):
        return None
    M = Fraction(m2.group(2))
    mq = re.match(rf"(?i)how many ([a-z]+)(?: of ((?:[a-z]+ )?[a-z]+))? (?:will|would|are|is|does|do)\b[^?]*\b(?:left|remain|remaining|unused|left over|leftover)\b", 問)
    if not mq or not _同(mq.group(1), U) or (mq.group(2) and not (X and _同(mq.group(2).split()[-1], X.split()[-1]))):
        return None
    v = N - K * M
    if v < 0:
        return None
    return _ok(v, [f"短句：{U} 有 {N}；{K} {C}，每 {C} {M}", f"所求：{N}−{K}×{M}＝{v}"])


# ─────────────────────────── 族四：部分免費寬二 ───────────────────────────
_免RX = r"\b(?:free of charge|for free|complimentary|cost (?:(?:her|him|them|me|us) )?nothing|at no (?:cost|charge)|no charge|free|waives? the fee)\b"


def 部分免費寬二(q):
    """N 次課／件 at $P per X（priced at／that cost／for $P each／apiece）＋ 其中 K 次免費（free of charge／complimentary／cost nothing／
    come at no charge／given for free／waives the fee for K）＋ 問付多少 → (N−K)×P。（NIM 第四輪 部分免費寬-1／2 換說法）
    手拆：20 堂、每堂 12、4 堂免費 → 付 16×12＝192。綁定：只三個數；免費那句的 K 在 N 之後；0<K<N。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    數 = _數位(文)
    if len(數) != 3 or _數位(問):
        return None
    m = re.search(r"\b(\d+) ((?:[a-z-]+ ){0,2}?)([a-z]+) (?:that cost|which cost|costing|priced at|at|for|cost) \$(\d+(?:\.\d+)?)(?: (?:per [a-z]+|each|apiece|a [a-z]+))?", 文)
    if not m:
        return None
    # 人綁定：全題只一個人名（問 Ben、陳述是 Ana → 拒；卡 A1四十三 部分免費寬-反人）
    if len(_名們(文 + " " + 問)) > 1:
        return None
    N, X, P = Fraction(m.group(1)), m.group(3), Fraction(m.group(4))
    mper =re.search(r"per ([a-z]+)", m.group(0))
    if mper and not _同(mper.group(1), X):
        return None                                       # 單價是 per lesson、買的是 sessions（卡 A1四十三 部分免費寬-反單價物）
    後 = 文[m.end():]
    if not re.search(_免RX, 後, re.I):
        return None
    mk = re.search(r"\b(\d+)\b", 後)
    if not mk:
        return None
    K = Fraction(mk.group(1))
    句 = 後[mk.start():]
    句 = re.split(r"[.;]", 句)[0]
    mw = re.search(r"\bwaives? the fee for (\d+)\b", 後)
    if not (re.search(_免RX, 句, re.I) or mw):
        return None
    if mw and Fraction(mw.group(1)) != K:
        return None
    # K 後面的物要是 them／those／同物
    kx = re.match(r"\d+ (?:of (?:them|those|the|these)\b(?: ([a-z]+))?|([a-z]+))", 句)
    kw = kx and (kx.group(1) if kx.group(1) not in (None, "are", "is", "were", "come", "cost", "given") else None) or (kx and kx.group(2))
    if not kx or (kw and not _同(kw, X)):                # of those pebbles（卡 A1四十三 部分免費寬-反物）
        return None
    if not re.search(r"(?i)\b(?:pay|pays|paid|spend|spends|spent|cost|owe|owes|payment|total amount|how many dollars)\b", 問):
        return None
    if not 0 < K < N:
        return None
    v = (N - K) * P
    return _ok(v, [f"短句：{N} {X}，每 {P}；{K} 免費", f"所求：({N}−{K})×{P}＝{v}"])


# ─────────────────────────── 族五：縮短百分比寬 ───────────────────────────
_減RX = r"\b(?:shorter|reduced|shortened|decrease|decreased|removed|cut (?:down|off)?|trimmed|less)\b"
_長單 = r"(?:inches|inch|feet|foot|yards?|meters?|metres?|centimeters?|millimeters?|kilometers?|miles?|cm|m)"


def 縮短百分比寬(q):
    """順：X 原本 N 單位（initially measured／originally／measuring／that was … long）＋ cut／reduced／shortened by P%（P% shorter）＋ 問現在長 → N×(1−P%)。
    反：現在 N 單位（now／currently／current length／measures N after …）＋ 減了 P% ＋ 問原本（originally／initial／before／prior）→ N÷(1−P%)。
    （NIM 第四輪 縮短百分比-2／3／反序 換說法）綁定：只兩個數（一個 %、一個帶長度單位）；問的方向和陳述的時點要對上。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    全 = 文 + " " + 問
    數 = _數位(全)
    if len(數) != 2:
        return None
    mp = re.search(r"(\d+(?:\.\d+)?)%", 全)
    mn = re.search(rf"(?<![\d.])(\d+(?:\.\d+)?) ({_長單})\b", 全)
    if not mp or not mn:
        return None
    if not re.search(_減RX, 全, re.I):
        return None
    if re.search(r"\b(?:longer|increased|extended|grew|stretched)\b", 全, re.I):
        return None
    P = Fraction(mp.group(1)) / 100
    N = Fraction(mn.group(1))
    if not 0 < P < 1:
        return None
    ql = 問.lower()
    if mn.start() >= len(文):
        return None
    # 改序標記（Before that it was cut…）本族不排時序 → 拒（卡 A1三十二 時序帳-4、A1四十三 縮短百分比-反序）
    if re.search(r"(?i)\bbefore (?:that|this|then)\b|\bearlier\b", 文):
        return None
    # 物綁定：問句點名的物（the plank's／of the rod）要在陳述出現（卡 A1四十三 縮短百分比-反物）
    for w in re.findall(r"(?i)\bthe ([a-z]+)(?:'s| now| after| is| was)\b|\bof the (?:remaining )?([a-z]+)\b", 問):
        w = (w[0] or w[1]).lower()
        if w in ("length", "cut", "alteration", "modification", "change"):
            continue
        if not re.search(rf"(?i)\b{re.escape(w.rstrip('s'))}", 文):
            return None
    # 單位綁定：問句有長度單位就要和陳述的一樣（本族不換算；卡 A1四十三 縮短百分比-反單位）
    for u in re.findall(rf"(?i)\b({_長單})\b", 問):
        if not _同(u, mn.group(2)):
            return None
    問原 =re.search(r"\b(?:originally|original|initial|initially|before|prior|at first|at the start|used to be)\b", ql)
    問今 = re.search(r"\b(?:now|final|after|remaining|currently|left|new length)\b", ql)
    前文 = 文[max(0, mn.start() - 60):mn.start()]
    後文 = 文[mn.end():mn.end() + 30]
    N是今 = re.search(r"\b(?:now|currently|current)\b", 前文 + " " + 後文) or re.search(r"(?i)\b(?:after|following)\b", 文[:mn.start()])
    N是原 = re.search(r"\b(?:initially|originally|original|measuring|was|measured|had|spanned)\b", 前文 + " " + 後文) and not N是今
    if 問原 and not 問今 and N是今:
        v = N / (1 - P)
        return _ok(v, [f"短句：現在 {N}；減了 {P}", f"等式：原本×(1−{P})＝{N} → 原本＝{v}"])
    if 問今 and not 問原 and N是原:
        v = N * (1 - P)
        return _ok(v, [f"短句：原本 {N}；減 {P}", f"所求：{N}×(1−{P})＝{v}"])
    if re.search(r"\b(?:how long is|what is the [a-z]+'s length|length of the remaining)\b", ql) and N是原 and not 問原:
        v = N * (1 - P)
        return _ok(v, [f"短句：原本 {N}；減 {P}", f"所求：{N}×(1−{P})＝{v}"])
    return None


# ─────────────────────────── 族六：錢分數再花 ───────────────────────────
def 錢分數再花(q):
    """S had／started with／earned／got／received／was given $N ＋ 用掉 F of it（spent／used／donated／bought X for／purchased X with F of (it|the money|her savings…)）
    ＋ then／afterwards／later paid／spent $K ＋ 問還剩多少錢 → N−F×N−K。（NIM 第四輪 說法重讀-時序帳-1／2 換說法）
    手拆：120 的 1/4＝30；120−30−20＝70。綁定：只三個數（$N、F、$K）；F 指的是起始那筆錢（it／that money／his earnings…）；只一個人名。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(_名們(文 + " " + 問)) > 1:
        return None
    數 = _數位(文)
    if len(數) != 3 or _數位(問):
        return None
    m0 = re.search(r"\b(?:had|has|started with|started out with|earned|got|received|was given|saved|made|began with) \$(\d+(?:\.\d+)?)", 文)
    mf = re.search(rf"\b(?:spent|used|donated|gave|bought [a-z ]+? for|purchased [a-z ]+? with|paid) ({_分RX}) of (?:it|that money|the money|that|(?:her|his|their) (?:money|earnings|savings|allowance|gift|cash|paycheck|salary|wages))\b", 文)
    mk = re.search(r"\b(?:then|afterwards?|later|after that)\b[^.]*?(?:\b(?:spent|paid|used|gave) (?:another )?|(?<=then) )\$(\d+(?:\.\d+)?)", 文)
    if not (m0 and mf and mk) or not (m0.start() < mf.start() < mk.start()):
        return None
    if not re.search(r"(?i)\b(?:how much|what amount|how many dollars|amount)\b", 問) or not re.search(r"(?i)\b(?:left|remain|remaining|still|now)\b", 問):
        return None
    N, F, K = Fraction(m0.group(1)), _倍值(mf.group(1)), Fraction(mk.group(1))
    if F is None or not 0 < F < 1:
        return None
    v = N - F * N - K
    if v < 0:
        return None
    return _ok(v, [f"短句：起 {N}；用 {F}×{N}＝{F * N}；再付 {K}", f"所求：{N}−{F * N}−{K}＝{v}"])


# ─────────────────────────── 族七：倍後加 ───────────────────────────
def 倍後加(q):
    """A's age／height is k (of) B's age ＋ If B is N years old ＋ how old will A be in K years → k×N＋K；
    X has k as many A as B ＋ If there are N B ＋ how many A … after planting／adding K more A → k×N＋K。
    （NIM 第四輪 年齡說法重讀-1／3 換說法）手拆：Carlos＝30÷3＝10；5 年後 15。綁定：只兩個數；k 句、N 句、K 句各一。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(_數位(文)) != 1 or len(_數位(問)) != 1:
        return None
    m = re.search(rf"\b([A-Z][a-z]+)'s (age|height) is ({_倍RX})(?: (?:of|that of))? ([A-Z][a-z]+)'s \2\b", 文, re.I)
    if m:
        A, 屬, k, B = m.group(1), m.group(2).lower(), _倍值(m.group(3)), m.group(4)
        if 屬 == "age":
            mn = re.search(rf"\b(?:If |if )?{B} is (\d+) years? old\b", 文)
            mq = re.match(rf"(?i)how old will {A} be in (\d+) years\?$", 問)
        else:
            mn = re.search(rf"\b(?:If |if )?{B} is (\d+(?:\.\d+)?) ([a-z]+) tall\b", 文)
            mq = re.match(rf"(?i)how tall will {A} be after growing (\d+(?:\.\d+)?) more ([a-z]+)\?$", 問)
            if mn and mq and not _同(mn.group(2), mq.group(2)):
                return None
        if not (mn and mq) or k is None:
            return None
        N, K = Fraction(mn.group(1)), Fraction(mq.group(1))
        v = k * N + K
        return _ok(v, [f"短句：{A}＝{k}×{B}；{B}＝{N}", f"所求：{k}×{N}＋{K}＝{v}"])
    m = re.search(rf"\b(?:has|have|uses|use|grows|holds) ({_倍RX}) as (?:many|much) ([a-z]+) as ([a-z]+)\b", 文)
    if not m:
        return None
    k, Ax, Bx = _倍值(m.group(1)), m.group(2), m.group(3)
    mn = re.search(rf"\b(?:there are|calls for|has|uses|needs) (\d+) (?:([a-z]+) of )?([a-z]+)\b", 文[m.end():])
    if not mn or not _同(mn.group(3), Bx) or k is None:
        return None
    mq = re.match(rf"(?i)how many (?:([a-z]+) of )?([a-z]+)\b[^?]*\bafter (?:planting|adding|buying|getting|putting in|growing) (\d+) (?:more|extra)(?: ([a-z]+))?(?: of ([a-z]+))?\b[^?]*\?$", 問)
    if not mq or not _同(mq.group(2), Ax):
        return None
    if mq.group(4) and not (_同(mq.group(4), Ax) or (mn.group(2) and _同(mq.group(4), mn.group(2)))):
        return None
    if (mq.group(1) or mn.group(2)) and not (mq.group(1) and mn.group(2) and _同(mq.group(1), mn.group(2))):
        return None
    N, K = Fraction(mn.group(1)), Fraction(mq.group(3))
    v = k * N + K
    return _ok(v, [f"短句：{Ax}＝{k}×{Bx}；{Bx}＝{N}", f"所求：{k}×{N}＋{K}＝{v}"])


# ─────────────────────────── 族八：單人帳模擬 ───────────────────────────
_入動 = r"(?:gave|gives|handed|hands|passed|sent|brought)"
_出動 = r"(?:carried off|took|takes|dropped|lost|loses|rolled|wandered off|ran away|ruined|rotten|borrowed|borrow|keep|take|ate|eaten|broke|broken|spoiled|stolen|gave|gives|sold|donated|used|flew away|escaped|went missing|melted|popped|spilled)"


def 單人帳模擬(q):
    """主角起始 N X ＋ 依句子順序的事件（使用者 10:10：句子順序＝時間順序）：
      收到 K／收到「k 倍 that number／double the amount she began with／twice as many X as S already owned」（別人 gave／handed 主角）；
      失去 K（K of them／K X ＋ 流出動詞）；失去「half／F of S's X／her remaining X／the X that remained／the X he had left」（比例照當下帳）。
    問 How many (good／undamaged) X does S have (now／left／still／in the end／finish with)。→ 逐事件模擬。
    （NIM 第四輪 時序帳-8／9 換說法）手拆：Marcus 8；+2×8＝24；被拿走一半 → 12。
    綁定：起始物＝所求物；每句剛好一個量；給的人不是主角、接受的是主角（him／her／主角名）；主角自己 gave K → 流出。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    if len(陳) < 3:
        return None
    名 = _名們(" ".join(陳))
    m0 = re.match(rf"(?:[A-Z][a-z]+ ){{0,1}}?([A-Z][a-z]+) (?:keeps|has|had|began the day with|began with|started out with|started with|started (?:a|her|his) [a-z]+ with|collects|collected|picked|opened (?:her|his) collection with|owns|owned) (\d+) ((?:[a-z]+ ){{0,2}}?[a-z]+?)(?:\b(?: (?:on|in|from|at)\b.*)?)\.?$", 陳[0])
    if not m0 or m0.group(1) not in 名:
        return None
    S, 帳, X = m0.group(1), Fraction(m0.group(2)), m0.group(3).split()[-1]
    起 = 帳
    過程 = [f"短句：{S} 起始 {帳} {X}"]
    代 = r"(?:him|her|them)"
    for s in 陳[1:]:
        數 = _數位(s)
        mf = re.search(rf"\b(half|{_分RX}) of (?:{S}'s|her|his|their|the) (?:remaining )?([a-z]+)(?: (?:that remained|(?:he|she|they) had left|left))?\b", s, re.I)
        mk = re.search(rf"\b({_倍RX}) (?:that number of|that many|the amount (?:she|he|they) (?:began|started) with|as many [a-z ]+? as {S} already (?:owned|had)|what (?:she|he) had)\b", s, re.I)
        主語 = re.match(rf"(?:[A-Z][a-z]+(?: [a-z]+){{0,3}}, )?(?:His|Her|Their|A|An|The|One night a|{S}|He|She|They|[A-Z][a-z]+)\b", s)
        if mf:
            F = _倍值(mf.group(1))
            if F is None or not 0 < F < 1 or not _同(mf.group(2), X) and mf.group(2) not in ("cards", "books"):
                if F is None or not 0 < F < 1:
                    return None
            if len(數) != (1 if re.match(r"\d", mf.group(1)) else 0):
                return None
            if not re.search(rf"\b{_出動}\b", s):
                return None
            減 = 帳 * F
            過程.append(f"短句：{mf.group(0)} → 帳 {帳}−{F}×{帳}＝{帳 - 減}")
            帳 -= 減
            continue
        if mk:
            k = _倍值(re.sub(r"\s+", " ", mk.group(1)))
            if k is None or len(數) != (1 if re.match(r"\d|" + _數詞RX, mk.group(1), re.I) else 0):
                return None
            # 別人給主角：句首是別人（His brother Tyler／Her cousin Liam／Omar），動詞後接 him／her／主角
            if not re.search(rf"\b{_入動} (?:{代}|{S})\b", s) or re.match(rf"(?:{S}|He|She)\b", s):
                return None
            base = 起 if re.search(r"began|started|already", mk.group(0)) else 帳
            if re.search(r"that number|that many", mk.group(0)):
                base = 帳
            過程.append(f"短句：收到 {k}×{base}＝{k * base} → 帳 {帳 + k * base}")
            帳 += k * base
            continue
        if len(數) != 1:
            return None
        K = _值(數[0][0])
        # A1 第五十九任【改動】（主 agent 急件：Omar started with 50 cards. Then he gave away some, and only had 32 cards left. He gave away 7 more → 舊答 11＝把 had 32 left 當失去 32）：
        #   末量句（(only) had／has N (X) left、was left with N (X)、had N (X) remaining）＝帳的新值，後面同物事件從末量往下接；末量的物不是帳的物 → 拒。A1五十九=0 → 舊路。
        if os.environ.get("A1五十九") != "0":
            m末 = re.search(r"\b(?:(?:only |just )?(?:had|has|have) \d+(?: ([a-z]+))? left|(?:was|is|were) left with \d+(?: ([a-z]+))?|(?:only |just )?(?:had|has) \d+(?: ([a-z]+))? remaining)\b", s)
            if m末:
                物末 = m末.group(1) or m末.group(2) or m末.group(3)
                if 物末 and not _同(物末, X) and 物末 not in ("of", "in", "on", "at", "after", "now", "and"):
                    return None
                帳 = K
                過程.append(f"短句：末量句 → 帳＝{K}（之後同物事件從這裡往下接）")
                continue
        後 = s[數[0][2]:數[0][2] + 30]
        if not re.match(rf"\s*(?:of them|(?:[a-z]+ ){{0,2}}?{re.escape(X[:-1]) if len(X) > 3 else X})", 後):
            return None
        if re.search(rf"\b{_入動} (?:{代}|{S})\b", s) and not re.match(rf"(?:{S}|He|She)\b", s):
            帳 += K
            過程.append(f"短句：收到 {K} → 帳 {帳}")
        elif re.search(rf"\b{_出動}\b", s):
            # A1 第五十一任【改動】主答欄真錯：His cousin gave Sam another 6 cards＝第三人轉手（給的人、收的人都不是主角）→ 不是主角的流出。
            #   給出類動詞（gave／sold／donated／handed…）的主詞不是主角（名字／he／she／they）→ 拒（交 A1四十七 帳外句濾除判斷）。A1五十一=0 關。
            if os.environ.get("A1五十一") != "0" and re.search(r"\b(?:gave|gives|handed|hands|passed|sent|sold|donated)\b", s) and \
                    not re.match(rf"(?:[A-Z][a-z]+(?: [a-z]+){{0,3}}, )?(?:{S}|He|She|They|Then (?:he|she|they|{S}))\b", s):
                return None
            帳 -= K
            過程.append(f"短句：失去 {K} → 帳 {帳}")
        else:
            return None
    mq = re.match(rf"(?i)how many (?:(?:good|undamaged|unbroken|healthy|fresh) )?((?:[a-z]+ )?[a-z]+) does ({S}|he|she) (?:still )?(?:have|own|finish with|end up with|keep)(?: (?:now|left|in the end|remaining|at the end))?\?$", 問)
    if not mq or not _同(mq.group(1).split()[-1], X):
        return None
    if 帳 < 0 or 帳.denominator != 1:
        return None
    return _ok(帳, 過程 + [f"所求：{S} 的 {X}＝{帳}"])


# ─────────────────────────── 族九：兩處減賣 ───────────────────────────
def 兩處減賣(q):
    """S has N X (on the tray／in the vase) while M are still (in the oven／in the cooler) ＋ If S has sold K (X) from the 第一處
    ＋ how many more X are left to be sold → N＋M−K。（NIM 第四輪 時序帳-4 換說法）綁定：只三個數；賣的地點＝第一處。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(_數位(文)) != 3:
        return None
    m = re.search(r"\bhas (\d+) ((?:[a-z]+ )?[a-z]+) (on|in|at) the ((?:[a-z]+ )?[a-z]+),? (?:while|and) (\d+) (?:more )?(?:are|is) still (?:on|in|at) the ((?:[a-z]+ )?[a-z]+)\b", 文)
    ms = re.search(r"\bhas sold (\d+) (?:((?:[a-z]+ )?[a-z]+) )?from the ((?:[a-z]+ )?[a-z]+)\b", 文)
    if not m or not ms or ms.group(3) != m.group(4) or (ms.group(2) and not _同(ms.group(2).split()[-1], m.group(2).split()[-1])):
        return None
    mq = re.match(r"(?i)how many more ((?:[a-z]+ )?[a-z]+) are left to be sold\?$", 問)
    if not mq or not _同(mq.group(1).split()[-1], m.group(2).split()[-1]):
        return None
    N, M, K = Fraction(m.group(1)), Fraction(m.group(5)), Fraction(ms.group(1))
    if K > N:
        return None
    v = N + M - K
    return _ok(v, [f"短句：{m.group(4)} {N}＋{m.group(6)} {M}；賣 {K}", f"所求：{N}＋{M}−{K}＝{v}"])


# ─────────────────────────── 族十：倍關係合計 ───────────────────────────
def 倍關係合計(q):
    """S takes／needs／spends N minutes (to A／A-ing) and (double／twice／k times) that (amount of time／long／time)／twice as long (to B／B-ing)
    ＋ 問兩件合計（both／altogether／combined／in total）→ N＋kN。
    A contains k times the number of X as B ＋ If B has N X ＋ how many X in total on the two → N＋kN。（NIM 第四輪 關係合計-1／3 換說法）"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    ql = 問.lower()
    if not re.search(r"\b(?:both|altogether|combined|in total|total|together|in all|these (?:two )?(?:activities|tasks|jobs)|(?:entire|whole|complete) job)\b", ql):
        return None
    if len(_數位(文)) != (1 if not re.search(r"\b(?:\d+|" + _數詞RX + r") times\b", 文) else 2) or _數位(re.sub(r"\b(?:the )?two\b", "", 問)):
        return None
    # 只准一個倍數關係（train-4830：six times that long … and half as much time … 三件事 → 舊答 15）
    if len(re.findall(rf"(?i)\b{_倍RX}\b", 文)) != 1:
        return None
    # 量另帶時段（this year／this season）→ 不一定是關係句那一份 → 拒（卡 A1四十一 關係合計-反時點）
    if re.search(r"(?i)\b(?:this|last|next) (?:year|season|month|week)\b|\b(?:today|yesterday)\b", 文):
        return None
    m = re.search(rf"\b(?:takes|needs|spends|requires|took|needed|spent|required) (\d+) (minutes|hours|days|seconds)\b[^.]*?\band (?:(?:needs|takes|spends|requires) )?({_倍RX}) (?:that (?:amount of time|long|time|amount|many [a-z]+)|as long|as much time)\b", 文)
    if not m and len(陳) == 2:
        # Sarah can paint a fence in 25 minutes. Staining the deck takes her twice as long as painting the fence.（兩句、第二句無數）
        m = re.search(rf"\b(?:in|takes|needs|spends|requires|takes [a-z]+) (\d+) (minutes|hours|days|seconds)\b", 陳[0])
        m2 = re.search(rf"\b(?:takes|requires|needs)(?: (?:him|her|them))? ({_倍RX}) (?:as long|as much time|that amount of time|the [a-z]+ time)\b", 陳[1])
        if m and m2 and not _數位(陳[1]) and len(_數位(陳[0])) == 1:
            U = m.group(2)
            if not re.match(rf"(?i)(?:how many {U}|what is the total number of {U}|how long does the (?:entire|whole|complete) job)\b", 問):
                return None
            N, k = Fraction(m.group(1)), _倍值(m2.group(1))
            if k is None:
                return None
            v = N + k * N
            return _ok(v, [f"短句：第一件 {N} {U}；第二件 {k}×{N}", f"所求：{N}＋{k * N}＝{v}"])
        m = None
    if m:
        U = m.group(2)
        mq = re.match(rf"(?i)(?:how many {U}|what is the combined time|in total, how much time|how much time)\b", 問)
        if not mq:
            return None
        N, k = Fraction(m.group(1)), _倍值(m.group(3))
        if k is None:
            return None
        v = N + k * N
        return _ok(v, [f"短句：第一件 {N} {U}；第二件 {k}×{N}", f"所求：{N}＋{k * N}＝{v}"])
    m = re.search(rf"\b([A-Z][a-z]+(?: [A-Z][a-z]+)*) (?:contains|has|holds) ({_倍RX}) the number of ([a-z]+) (?:as|that) ([A-Z][a-z]+(?: [A-Z][a-z]+)*)\b", 文)
    if not m:
        return None
    mn = re.search(rf"\b{m.group(4)} (?:has|contains|holds) (\d+) ([a-z]+)\b", 文)
    if not mn or not _同(mn.group(2), m.group(3)):
        return None
    mq = re.match(rf"(?i)how many ([a-z]+)\b[^?]*\b(?:in total|altogether|combined|in all)\b[^?]*\b(?:two|both)\b", 問)
    if not mq or not _同(mq.group(1), m.group(3)):
        return None
    N, k = Fraction(mn.group(1)), _倍值(m.group(2))
    if k is None:
        return None
    v = N + k * N
    return _ok(v, [f"短句：{m.group(4)}＝{N}；{m.group(1)}＝{k}×{N}", f"所求：{N}＋{k * N}＝{v}"])


# ─────────────────────────── 族十一：單價加一件 ───────────────────────────
def 單價加一件(q):
    """S buys／selects N X that cost／at／priced at／costing $P each／apiece ＋ (and／then adds／along with／also chooses) a $Q Y
    ＋ 問總花費 → N×P＋Q。（NIM 第四輪 說法重讀-錢買-1 換說法）綁定：只三個數；只一個人名；問句問付／花／總額。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(_數位(文)) != 3 or _數位(問) or len(_名們(文 + " " + 問)) > 1:
        return None
    m = re.search(r"\b(\d+) ((?:[a-z-]+ ){0,2}?)([a-z]+) (?:that cost|which cost|costing|priced at|at|for) \$(\d+(?:\.\d+)?) ?(?:each|apiece|per [a-z]+|a piece)\b", 文)
    if not m:
        return None
    m2 = re.search(r"\b(?:an?|one) \$(\d+(?:\.\d+)?) ([a-z]+)\b", 文[m.end():])
    if not m2:
        return None
    if re.search(r"\b(?:discount|off|refund|returned|change|left|remain|coupon|sale|profit|earn|earned|sell|sells|sold|revenue|each)\b", 文[:m.start()] + " " + 文[m.end():] + " " + 問, re.I):
        return None
    if not re.search(r"(?i)\b(?:spend|spent|pay|pays|paid|total cost|total amount|cost|how much money)\b", 問):
        return None
    N, P, Q = Fraction(m.group(1)), Fraction(m.group(4)), Fraction(m2.group(1))
    v = N * P + Q
    return _ok(v, [f"短句：{N} {m.group(3)}×{P}；{m2.group(2)} {Q}", f"所求：{N}×{P}＋{Q}＝{v}"])


# ─────────────────────────── 族十二：速度面積寬 ───────────────────────────
def 速度面積寬(q):
    """一個速度 v miles per hour（mph）＋ 長邊花 t1（hours／minutes）、寬邊花 t2 ＋ 問面積（area／square miles／cover）→ (v×t1)×(v×t2)。
    （NIM 第四輪 速度面積-2／3 換說法）手拆：8 mph；長 4 時＝32 哩；寬 15 分＝2 哩；面積 64。綁定：只三個數；length、width 各一個時間。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if os.environ.get("A1五十三") != "0":
        # A1 第五十三任【新增】說法：N hour(s) and M minutes＝一段時長（換成分鐘）；the long way＝the length、the short way＝the width（NIM 速度面積-基準#2／acres#3）
        文 = re.sub(r"\b(\d+|an?|one) hours? and (\d+) minutes?\b", lambda m: f"{(1 if not m.group(1).isdigit() else int(m.group(1))) * 60 + int(m.group(2))} minutes", 文)
        文 = re.sub(r"\bthe long way\b", "the length", 文)
        文 = re.sub(r"\bthe short way\b", "the width", 文)
        # 「the rectangular park … the park」「the ice rink … the rink」：修飾語＋中心詞，後面用中心詞指回 → 同一個地物（提到一部分就指回整體）
        for m in list(re.finditer(r"\bthe ([a-z]+) ([a-z]+)\b", 文)):
            A, B = m.group(1), m.group(2)
            if A not in ("length", "width", "area", "long", "short", "full", "entire", "whole") and \
                    len(re.findall(rf"\bthe {B}\b|\b{B}'s\b", 文 + " " + 問)) >= 1 and not re.search(rf"\bthe (?!{A}\b)[a-z]+ {B}\b", 文 + " " + 問):
                文 = re.sub(rf"\bthe {A} {B}\b", f"the {B}", 文)
    if len(_數位(文)) != 3 or _數位(問):
        return None
    mv = re.search(r"\b(\d+(?:\.\d+)?) (?:mph|miles per hour|miles an hour)\b", 文)
    if not mv:
        return None
    新53 = os.environ.get("A1五十三") != "0"
    if not re.search(r"(?i)\b(?:area|square miles)\b", 問) and not (新53 and re.search(r"(?i)\bhow many acres (?:does|is|will) the [a-z]+ (?:cover|measure|span)\b", 問)):
        return None
    # 所求單位護欄（主 agent 急件，GPT 23:10：in splorch units／分句版 hectares 舊答 36）：本族只答平方哩；
    # 問句 in X／how many X 的 X 不是 square miles、問句有任何別的單位詞、或明寫的單位不在換算表 → 拒（不換算、不頂替）
    import 英文樣板_A1四十五 as A45
    # A1 第五十三任【改動】（acres 卡衝突裁定，見 變形卡 A1四十六-速度面積寬-反單位 的「理由」）：問句要 acres 時不再一律拒，
    # 改走共用 所求單位（排除語／比較子句背景／雙單位 都照 A1四十五 規則）＋ 知識庫 換算（square mile→acre）換算；A1五十三=0 → 舊版（一律拒）
    英畝 = os.environ.get("A1五十三") != "0" and re.search(r"(?i)\bacres?\b", 問)
    if not 英畝:
        if A45.未知單位(問):
            return None
        for m in re.finditer(r"(?i)\b(?:in|how many) ((?:square |cubic )?[a-z]+)", 問):
            x = m.group(1).lower()
            if x.split()[0] in A45._非單位:
                continue
            if x != "square miles":
                return None
        if any(A45.是單位(w) for w in re.findall(r"(?i)\b[a-z]+\b", 問) if len(w) > 2 and w.lower() not in ("square", "miles", "mile", "area", "the", "what")):
            return None
    # 人綁定：只准一個人名；換手（takes over／another person／visitor …）不收（卡 A1四十二 速度面積-訪客）
    if len(_名們(文)) > 1 or re.search(r"(?i)\b(?:takes over|took over|another|instead|visitor|friend|guest|stranger|someone|arrives)\b", 文):
        return None
    # 物綁定：length／width／所求 點名的地物都要同一個（卡 A1三十九 速度面積-反寬物／反問物）
    物們 = set()
    for m in re.finditer(r"(?i)\b(?:length|width|area) of the ([a-z]+)\b|\bthe ([a-z]+)'s (?:length|width|area)\b|\b(?:does|is) the ([a-z]+) (?:cover|measure)\b|\bthe ([a-z]+) (?:lengthwise|widthwise)\b|\b(?:crossing|across|cross|along) the (?!length\b|width\b|full\b|entire\b|whole\b)([a-z]+)\b", 文 + " " + 問):
        w = next(g for g in m.groups() if g)
        if w.lower() in ("length", "width", "full", "long", "short", "entire", "whole"):
            continue
        物們.add(_單(w))
    if len(物們) != 1:
        return None
    換 = None
    if 英畝:
        物 = next(iter(物們))
        u, 排, _ = A45.所求單位(問, ("in尾", "in任", "how many"), 平方=True, 剝=True, 目標=物)
        if 排 == "多" or not u or A45.未知單位(問, 目標=物) or not re.fullmatch(r"(?i)acres?", u):
            return None                     # 雙單位／acres 只修飾別的名詞（the map in acres）／排除語剝不乾淨 → 照舊拒
        import 英文樣板_A1四十 as A40
        面 = [(b, val) for (a, b), val in A40._換算圖().items() if a == A40._u(u) and b.startswith("square ")]
        if len(面) != 1:
            return None
        k = A40._比值("mile", 面[0][0][7:])
        if k is None:
            return None
        換 = (k * k / 面[0][1], f"短句：1 mile＝{k} {面[0][0][7:]}；1 acre＝{面[0][1]} {面[0][0]}（知識庫 換算）→ 1 平方哩＝{k * k / 面[0][1]} acres")
    時 = {}
    if os.environ.get("A1四十九") != "0":
        文 = re.sub(r"\bbreadth\b", "width", 文)       # A1 第四十九任【新增】：breadth＝width（NIM 第六輪變形 寬族平方哩 #0）
    for s in re.split(r"(?<=[.;])\s+|,\s*(?:but|while|whereas|and)\s+|\band\b", 文):
        for m in re.finditer(r"\b(\d+(?:\.\d+)?) (hours?|minutes?)\b", s):
            邊 = re.findall(r"\b(length|width)\b", s)
            if len(set(邊)) != 1:
                # 「It takes 3 hours to paddle across the length and 20 minutes to … width」：看數後面最近的 length／width
                後 = re.search(r"\b(length|width)\b", s[m.end():])
                if not 後:
                    return None
                邊 = [後.group(1)]
            e = 邊[0]
            if e in 時:
                return None
            t = Fraction(m.group(1)) / (60 if m.group(2).startswith("minute") else 1)
            時[e] = t
    if set(時) != {"length", "width"}:
        return None
    v = Fraction(mv.group(1))
    a = v * 時["length"] * v * 時["width"]
    if 換:
        return _ok(a * 換[0], [f"短句：速度 {v} 哩／時；長 {v}×{時['length']}＝{v * 時['length']}；寬 {v}×{時['width']}＝{v * 時['width']}",
                              f"短句：面積＝{a} 平方哩", 換[1], f"所求：{a}×{換[0]}＝{a * 換[0]} acres"])
    return _ok(a, [f"短句：速度 {v} 哩／時；長 {v}×{時['length']}＝{v * 時['length']}；寬 {v}×{時['width']}＝{v * 時['width']}", f"所求：面積＝{a}"])


# ─────────────────────────── 族十三：清單加計 ───────────────────────────
def 清單加計(q):
    """There are N1 a, N2 b, and N3 c (in the tray／on display) ＋ (plans to／expects to／intends to／anticipates) add／put K1 (more) a and K2 b ＋ 問全部 → Σ。
    （NIM 第四輪 清單合計-1（A1四十一）換說法）綁定：加的類要在清單裡；所求是清單的總稱（同字、集合 屬於、或清單每類都屬於所求）。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    if len(陳) != 2:
        return None
    ml = re.findall(r"\b(\d+) ((?:[a-z]+ ){0,2}?[a-z]+?)(?=,|\.| and | in | on | at |$)", 陳[0])
    if len(ml) < 2 or len(_數位(陳[0])) != len(ml):
        return None
    類 = [w.split()[-1] for n, w in ml]
    if not re.search(r"\b(?:plans? to|intends? to|expects? to|anticipates?|wants? to|is going to|will)\b", 陳[1]):
        return None
    ma = re.findall(r"\b(\d+) (?:more |additional |extra )?((?:[a-z]+ ){0,2}?[a-z]+?)(?=,|\.| and | in | on | to | will |$)", 陳[1])
    if not ma or len(_數位(陳[1])) != len(ma):
        return None
    for n, w in ma:
        if not any(_同(w.split()[-1], c) for c in 類):
            return None
    mq = re.match(r"(?i)(?:how many ((?:[a-z]+ ){0,1}[a-z]+) will|what will be the total number of ((?:[a-z]+ ){0,1}[a-z]+))\b", 問)
    if not mq:
        return None
    新53 = os.environ.get("A1五十三") != "0"
    # A1 第五十三任【改動】：舊碼 mq.group(3) 不存在（只有兩組）→ what will be the total number of … 一律例外拒；改 group(2)
    Yf = (mq.group(1) or (mq.group(2) if 新53 else mq.group(3))).lower()
    Y = Yf.split()[-1]
    if not (_單(Y) in _泛物 or all(_同(c, Y) or _A42()._同快查(_單(c), _單(Y)) for c in 類) or
            re.search(rf"\b{re.escape(Y)}\b", 陳[0]) and len(set(類)) == 1 or
            # A1 第五十三任【新增】：清單類用整個片語（toy cars、teddy bears）、所求用整個片語（baked goods）查 集合.屬於
            新53 and all(_同(w.split()[-1], Y) or _A42()._同快查(w.lower(), Yf) for n, w in ml)):
        # 所求是清單共同字尾（7 red markers, 3 blue markers → markers）
        if not all(_同(c, Y) for c in 類):
            return None
    v = sum(Fraction(n) for n, w in ml) + sum(Fraction(n) for n, w in ma)
    return _ok(v, [f"短句：原有 {'＋'.join(n for n, w in ml)}；加 {'＋'.join(n for n, w in ma)}", f"所求：{v}"])


# ─────────────────────────── 族十四：免運差額 ───────────────────────────
def 免運差額(q):
    """門檻 $T（free shipping on orders of at least $T／a $T minimum purchase／once a cart reaches $T／for orders of $T or more）
    ＋ 已買 N1 X at $P1 each and N2 Y at $P2 each ＋ 問還要多買多少 → T−Σ。（NIM 第四輪 清單合計-1（A1三十七）換說法）"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    mt = re.search(r"\b(?:at least|minimum purchase of|once (?:a|the) cart reaches|orders of|reaches|spend(?:ing)? at least) \$(\d+(?:\.\d+)?)|\ba \$(\d+(?:\.\d+)?) minimum\b", 文)
    if not mt:
        return None
    T = Fraction(mt.group(1) or mt.group(2))
    項 = re.findall(r"\b(\d+) (?:[a-z]+ ){0,3}?[a-z]+ (?:priced at|at|for|costing|that cost|which cost) \$(\d+(?:\.\d+)?) ?(?:each|apiece)?", 文)
    if len(項) < 1:
        return None
    數 = _數位(文 + " " + 問)
    if len(數) != 1 + 2 * len(項) + (1 if re.search(r"\$\d", 問) else 0):
        return None
    mq = re.search(r"(?i)\bhow (?:much|many) more\b", 問)
    if not mq or re.search(r"\$(\d+(?:\.\d+)?)", 問) and Fraction(re.search(r"\$(\d+(?:\.\d+)?)", 問).group(1)) != T:
        return None
    s = sum(Fraction(n) * Fraction(pr) for n, pr in 項)
    v = T - s
    if v <= 0:
        return None
    return _ok(v, [f"短句：門檻 {T}；已買 {'＋'.join(f'{n}×{pr}' for n, pr in 項)}＝{s}", f"所求：{T}−{s}＝{v}"])


# ─────────────────────────── 族十五：正確率反推寬 ───────────────────────────
_題物 = {"question", "problem", "item", "exercise", "word", "answer"}


def 正確率反推寬(q):
    """S got／answered／solved／spelled N X right／correctly ＋ score／grade／mark／P% ＋ 問總題數 → N÷P%。
    （NIM 第四輪 正確率反推-1／反物 換說法）手拆：45 題對＝75% → 總 60。綁定：只兩個數；X 和所求都是題目類名詞（answers 算 questions）；要有 right／correctly。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(_數位(文)) != 2 or _數位(問):
        return None
    m = re.search(r"\b(\d+) ([a-z]+)(?: [a-z]+){0,3}? (?:right|correctly)\b|\bcorrectly (?:solving|answering|spelling) (\d+) ([a-z]+)\b", 文)
    mp = re.search(r"\b(\d+(?:\.\d+)?)%", 文)
    if not m or not mp:
        return None
    N, X = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
    if _單(X) not in _題物:
        return None
    if not re.search(r"\b(?:score|scored|grade|mark|points|achieved|earned|got)\b", 文):
        return None
    mq = re.search(r"(?i)\b(?:how many ([a-z]+)\b[^?]*\b(?:on|in|did|does|were|was)\b|total number of ([a-z]+))", 問)
    if not mq or _單(mq.group(1) or mq.group(2)) not in _題物:
        return None
    P = Fraction(mp.group(1)) / 100
    if not 0 < P <= 1:
        return None
    v = Fraction(N) / P
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：對 {N}＝總數×{P}", f"所求：{N}÷{P}＝{v}"])


# ─────────────────────────── 族十六：比例部分寬 ───────────────────────────
def 比例部分寬(q):
    """N X（群體）＋ P% 或 a/b of the X (who …) were／said／preferred A ＋ 問 How many X were not A／did not A → N×(1−P)；
    問 How many (of the) X were A（同述語）→ N×P。（NIM 第四輪 部分補集寬-1、部分補集-1／反 換說法）
    綁定：只兩個數；群體名詞前後同字；不是 not 的問法，述語要和陳述一字不差（women／printed books 這種補集名詞不收）。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(_數位(文)) != 2 or _數位(問):
        return None
    mp = re.search(r"\b(\d+(?:\.\d+)?%|\d+/\d+) of (?:the |those )?((?:[a-z]+ )?[a-z]+?)(?: who [a-z ]+?)?,? (were|was|said|had|chose|wore|took|[a-z]{2,}ed) ([a-z][a-z -]*?)\.?$", 文)
    if not mp:
        mp = re.search(r"\b(\d+(?:\.\d+)?%|\d+/\d+) of (?:the |those )?((?:[a-z]+ )?[a-z]+?)(?: who [a-z ]+?)?,? (were|was|said|had|chose|wore|took|[a-z]{2,}ed) ([a-z][a-z -]*?)(?=\.)", 文)
    if not mp:
        # Of the 56 guests who arrived, 5/8 were fans of strategy games.／Out of the 45 students who registered, 2/5 preferred hand-building.
        mo = re.search(r"\b(?:Of|Out of|of|out of) the (\d+) ((?:[a-z]+ )?[a-z]+?)(?: who [a-z ]+?)?, (\d+(?:\.\d+)?%|\d+/\d+) (were|was|said|had|chose|wore|took|[a-z]{2,}ed) ([a-z][a-z -]*?)(?=\.)", 文)
        if not mo:
            return None
        mp = type("M", (), {})()
        _g = {1: mo.group(3), 2: mo.group(2), 3: mo.group(4), 4: mo.group(5)}
        mp.group = lambda i, _g=_g: _g[i]
    P = Fraction(mp.group(1).rstrip("%")) / (100 if mp.group(1).endswith("%") else 1)
    if not 0 < P < 1:
        return None
    X = mp.group(2).split()[-1]
    mn = None
    for m in re.finditer(r"\b(\d+) ((?:[a-z]+ ){0,2}?)([a-z]+)\b", 文):
        if m.group(0).startswith(mp.group(1)):
            continue
        if _同(m.group(3), X):
            mn = m
            break
    if not mn:
        return None
    N = Fraction(mn.group(1))
    動, 述 = mp.group(3), mp.group(4).strip()
    ql = 問
    m1 = re.match(rf"(?i)how many (?:[a-z]+ )?([a-z]+) (?:were not|was not|weren't|did not|didn't) ([a-z][a-z -]*?)\?$", ql)
    m2 = re.match(r"(?i)how many (?:of the )?(?:[a-z]+ )?([a-z]+) (were|was|said|had|chose|wore|took|[a-z]{2,}ed) ([a-z][a-z -]*?)\?$", ql)
    if m1 and _同(m1.group(1), X):
        qw = m1.group(2).split()
        sw = 述.split()
        # were not fans of … ↔ were fans of …（述語一字不差）；did not prefer hand-building ↔ preferred hand-building（動詞同字根＋其餘一字不差）
        if 動 in ("were", "was"):
            if not re.match(r"(?i)how many [a-z ]+ (?:were not|was not|weren't)", ql) or qw != sw:
                return None
        elif not (qw and 動.startswith(qw[0][:4]) and qw[1:] == sw):
            return None
        v = N * (1 - P)
        if v.denominator != 1:
            return None
        return _ok(v, [f"短句：{X} {N}；{P} {動} {述}", f"所求：不是的＝{N}×(1−{P})＝{v}"])
    if m2 and _同(m2.group(1), X) and m2.group(2) == 動 and m2.group(3).strip() == 述:
        v = N * P
        if v.denominator != 1:
            return None
        return _ok(v, [f"短句：{X} {N}；{P} {動} {述}", f"所求：{N}×{P}＝{v}"])
    return None


# ─────────────────────────── 族十七：缺席百分比 ───────────────────────────
def 缺席百分比(q):
    """訂了／發了 N 個（invitations／seats／places／prepared for N visitors）＋ about P% won't show up／stay away／cancel／never arrive
    ＋ 問會來幾個（expect／likely to attend／probably come／actually turn up）→ N×(1−P)。（NIM 第四輪 百分比補集-2 換說法）綁定：只兩個數。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(_數位(文)) != 2 or _數位(問):
        return None
    mn = re.search(r"\b(?:sent out|reserved|booked|prepared for|invited|ordered|expects?|planned for|set up) (\d+) ([a-z]+)\b", 文)
    mp = re.search(r"\b(\d+(?:\.\d+)?)% of (?:the |those )?[a-z ]+? (?:(?:won't|will not|don't|do not|never|typically|usually) )?(?:show up|stay away|cancel|arrive|come|attend)\b|(\d+(?:\.\d+)?)% of [a-z ]+? (?:stay away|cancel)\b", 文)
    if not mn or not mp:
        return None
    seg = 文[mp.start():mp.end() + 5]
    if not re.search(r"\b(?:won't|will not|don't|do not|never|stay away|cancel|no-show)\b", seg):
        return None
    if not re.search(r"(?i)\b(?:expect|likely|probably|actually|will (?:come|attend|show)|turn up|show up)\b", 問):
        return None
    P = Fraction(mp.group(1) or mp.group(2)) / 100
    N = Fraction(mn.group(1))
    v = N * (1 - P)
    if v.denominator != 1 or not 0 < P < 1:
        return None
    return _ok(v, [f"短句：{N}；不來 {P}", f"所求：{N}×(1−{P})＝{v}"])


# ─────────────────────────── 族十九：多項單價合計 ───────────────────────────
def 多項單價合計(q):
    """N1 X1 at $P1 each, N2 X2 at $P2 each, and N3 X3 at $P3 each ＋ 問 how much … worth／cost／spend／pay → Σ Ni×Pi。
    （GSM 開發 train-6936 手拆：60×3＋40×2.5＋700×0.5＝630）綁定：至少兩項；陳述的數全被吃掉；只一個人名；沒有找零／折扣／剩下。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if _數位(問) or len(_名們(文 + " " + 問)) > 1:
        return None
    if re.search(r"(?i)\b(?:discount|off|refund|change|left|remain|coupon|sale|profit|sell|sells|sold|tax|tip|budget|save|saved)\b", 文 + " " + 問):
        return None
    項 = list(re.finditer(r"\b(\d+) ((?:[a-z-]+ ){0,3}?)([a-z]+) (?:at|for|costing|priced at) \$(\d+(?:\.\d+)?) ?(?:each|apiece|a piece|per [a-z]+)\b", 文))
    if len(項) < 2:
        return None
    for m in 項:
        mper = re.search(r"per ([a-z]+)", m.group(0))
        if mper and not (_同(mper.group(1), m.group(3)) or mper.group(1) in ("bundle", "box", "item", "piece")):
            return None
    吃 = {m.start(1) for m in 項} | {m.start(4) - 1 for m in 項} | {m.start(4) for m in 項}
    for n, a, b in _數位(文):
        if a not in 吃:
            return None
    if not re.search(r"(?i)\bhow much\b[^?]*\b(?:worth|cost|spend|spent|pay|paid|total)\b|\bwhat is the total (?:cost|value)\b", 問):
        return None
    mo = re.search(r"(?i)\b(?:spend|spends|spent|pay|pays|paid)\b[^?]*?\b(?:on|for) (?:the |his |her |their |these |those |all (?:the )?)?((?:[a-z-]+ ){0,2}?[a-z]+)\s*(?:altogether|in total|in all)?\?", 問)
    if os.environ.get("A1五十一") != "0" and mo and not re.search(r"(?i)\b(?:more|less|fewer|than|difference|greater)\b", 問):   # 問差交別族（卡兩臂：spend on hats than on scarves 誤當單項）
        # A1 第五十一任【改動】主答欄真錯（讀英文三十四轉：問 spend on the toys 舊答 32＝把別項也加進去）：問句 spend on X →
        #   X 是某一項的名字 → 只算那一項；X 是各項的上位詞（video games／supplies 這種，每項都屬於 X）→ 全部加總；分不出 → 拒。A1五十一=0 → 舊版
        X = mo.group(1).split()[-1]
        中 = [m for m in 項 if _同(m.group(3), X) or _同((m.group(2) + m.group(3)).replace(" ", ""), X)]
        if 中 and len(中) < len(項):
            v = sum(Fraction(m.group(1)) * Fraction(m.group(4)) for m in 中)
            return _ok(v, ["短句：" + "；".join(f"{m.group(1)} {m.group(3)}×{m.group(4)}" for m in 項), f"問 spend on {X}＝只算這一項", f"所求：{v}"])
        try:
            上 = all(_A42().同物(_單(m.group(3)), _單(X)) for m in 項)
        except Exception:
            上 = False
        if not 中 and 上:
            v = sum(Fraction(m.group(1)) * Fraction(m.group(4)) for m in 項)
            return _ok(v, ["短句：" + "；".join(f"{m.group(1)} {m.group(3)}×{m.group(4)}" for m in 項), f"{X}＝各項的上位詞 → 全部加總", f"所求：Σ＝{v}"])
        return None
    if os.environ.get("A1四十九") != "0":
        # A1 第四十九任【改動】（使用者規則四 換所求卡 找零-2／3／6／7）：問句只點名其中一項（How much did the shirts cost）
        # 或問差（how much more … than）→ 不是全部加總 → 拒
        if re.search(r"(?i)\b(?:more|less|fewer|than|difference)\b", 問):
            return None
        if any(re.search(rf"(?i)\b{re.escape(m.group(3)[:-1] if m.group(3).endswith('s') else m.group(3))}", 問) for m in 項) and \
                not re.search(r"(?i)\b(?:all|everything|altogether|in all|together)\b", 問):
            return None
    v = sum(Fraction(m.group(1)) * Fraction(m.group(4)) for m in 項)
    return _ok(v, ["短句：" + "；".join(f"{m.group(1)} {m.group(3)}×{m.group(4)}" for m in 項), f"所求：Σ＝{v}"])


# ─────────────────────────── 族二十：多類關係網 ───────────────────────────
_類K = rf"(?:twice|double|triple|thrice|half|(?:\d+|{_數詞RX}) times)"


def _類鍵(np):
    ws = re.sub(r"(?i)^(?:the|a|an|his|her|its|their)\s+", "", np.strip()).lower().split()
    if not ws:
        return None
    ws[-1] = _單(ws[-1])
    return " ".join(ws)


def 多類關係網(q):
    """一個場所（A port／A zoo）裡幾類東西的關係網：起始 N X；and twice as many Y（省略 has，沿用前一主詞動詞）；
    It (has) K times the number of Y than X（題目漏 has → 輸入標準化補上）；The number of Y is D more than X and K times more than Z（一主詞兩比較 → 拆兩條）；
    Y is half the number of X and Z added up；there are D fewer Y than X。問 How many V are there（V＝各類的上位詞 → 全部加總；on the water 是地點修飾）
    或 the difference in number between X and Y → |X−Y|。（主 agent :47 手拆 train-2548、train-783；使用者 01:18 seven times more＝7 倍）
    綁定：陳述的數全被吃掉；每類都要解得出非負整數、每條關係都要成立；上位詞要每類都屬於它（集合.屬於）；有人名不收。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    if _名們(" ".join(陳) + " " + 問):
        return None
    文 = " ".join(陳)
    # 輸入標準化：句首「It N times the number of」漏了 has（train-783 題目打錯字）；補不上的照舊拒
    文 = re.sub(rf"(?<=\. )It ((?:\d+|{_數詞RX}) times the number of)", r"It has \1", 文)
    值, 關, 序 = {}, [], []          # 關：(目標, 種, 參數)
    用 = 0
    前類 = None
    NP = r"((?:the )?[a-z]+(?: [a-z]+)?)"

    def 記(k):
        if k and k not in 序:
            序.append(k)
        return k

    for s in re.split(r"(?<=\.)\s+", 文):
        s = s.rstrip(".")
        子們 = re.split(r",? and (?=(?:there are|the number of|" + _類K + r"|\d|" + _數詞RX + r")\b)|, (?=there are)", s)
        主 = None
        for 子 in 子們:
            子 = 子.strip()
            m = re.fullmatch(r"(?:A|An|The) [a-z]+(?: [a-z]+)? (?:has|have|had) (\d+) ([a-z]+(?: [a-z]+)?)", 子)
            if m:
                k = 記(_類鍵(m.group(2)))
                值[k] = Fraction(m.group(1)); 用 += 1; 前類 = k
                continue
            m = re.fullmatch(rf"({_類K}) as many ([a-z]+(?: [a-z]+)?)(?: as {NP})?", 子)
            if m and 前類:
                K = _倍值(m.group(1))
                if K is None:
                    return None
                k = 記(_類鍵(m.group(2))); R = 記(_類鍵(m.group(3))) if m.group(3) else 前類
                關.append((k, "乘", (R, K))); 用 += len(_數位(m.group(1))); 前類 = k
                continue
            m = re.fullmatch(rf"(?:It (?:has|have) )?({_類K}) the number of ([a-z]+(?: [a-z]+)?) (?:than|as) {NP}", 子)
            if m:
                K = _倍值(m.group(1))
                if K is None:
                    return None
                k = 記(_類鍵(m.group(2))); R = 記(_類鍵(m.group(3)))
                關.append((k, "乘", (R, K))); 用 += len(_數位(m.group(1))); 前類 = k
                continue
            m = re.fullmatch(r"[Tt]he number of ([a-z]+(?: [a-z]+)?) is (.+)", 子)
            if m:
                主 = 記(_類鍵(m.group(1))); 子 = m.group(2)
            elif 子.startswith("there are"):
                主 = None                                     # 新主詞（there are D fewer Y than X）
            if 主 is None:
                m = re.fullmatch(rf"there are (\d+|{_數詞RX}) (fewer|more|less) ([a-z]+(?: [a-z]+)?) than {NP}", 子)
                if m:
                    k = 記(_類鍵(m.group(3))); R = 記(_類鍵(m.group(4)))
                    D = _值(m.group(1)) * (-1 if m.group(2) != "more" else 1)
                    關.append((k, "加", (R, D))); 用 += 1
                    continue
                return None
            m = re.fullmatch(rf"(\d+|{_數詞RX}) (more|fewer|less) than {NP}", 子)
            if m:
                R = 記(_類鍵(m.group(3))); D = _值(m.group(1)) * (-1 if m.group(2) != "more" else 1)
                關.append((主, "加", (R, D))); 用 += 1
                continue
            m = re.fullmatch(rf"({_類K}) (?:more than|as many as|the number of) {NP}", 子)
            if m:
                K = _倍值(m.group(1))
                if K is None:
                    return None
                R = 記(_類鍵(m.group(2)))
                關.append((主, "乘", (R, K))); 用 += len(_數位(m.group(1)))
                continue
            m = re.fullmatch(rf"half (?:of )?the number of {NP} and {NP} (?:added up|combined|together)", 子)
            if m:
                A_, B_ = 記(_類鍵(m.group(1))), 記(_類鍵(m.group(2)))
                關.append((主, "半和", (A_, B_)))
                continue
            return None
    if len(_數位(文)) != 用 or not 關:
        return None
    for _ in range(len(關) * 2 + 2):
        for k, 種, 參 in 關:
            if 種 == "乘":
                R, K = 參
                if R in 值 and k not in 值:
                    值[k] = 值[R] * K
                elif k in 值 and R not in 值:
                    值[R] = 值[k] / K
            elif 種 == "加":
                R, D = 參
                if R in 值 and k not in 值:
                    值[k] = 值[R] + D
                elif k in 值 and R not in 值:
                    值[R] = 值[k] - D
            else:
                A_, B_ = 參
                if A_ in 值 and B_ in 值 and k not in 值:
                    值[k] = (值[A_] + 值[B_]) / 2
    if any(x not in 值 or 值[x] < 0 or 值[x].denominator != 1 for x in 序):
        return None
    for k, 種, 參 in 關:                                    # 每條關係都要成立（一類兩比較時核對）
        if 種 == "乘" and 值[k] != 值[參[0]] * 參[1]:
            return None
        if 種 == "加" and 值[k] != 值[參[0]] + 參[1]:
            return None
        if 種 == "半和" and 值[k] != (值[參[0]] + 值[參[1]]) / 2:
            return None
    步 = ["短句：" + "；".join(f"{x}＝{值[x]}" for x in 序)]
    md = re.match(r"(?i)what is the difference in (?:the )?number between (?:the )?([a-z]+(?: [a-z]+)?) and (?:the )?([a-z]+(?: [a-z]+)?)\?$", 問)
    if md:
        a, b = _類鍵(md.group(1)), _類鍵(md.group(2))
        if a not in 值 or b not in 值:
            return None
        v = abs(值[a] - 值[b])
        return _ok(v, 步 + [f"所求：|{a}−{b}|＝{v}"])
    mq = re.match(r"(?i)how many ([a-z]+(?: [a-z]+)?) (?:are there|does (?:the|it) [a-z]+ have|are in (?:the|it)|in total)\b", 問)
    if not mq:
        return None
    V = _類鍵(mq.group(1))
    if V in 值:
        return _ok(值[V], 步 + [f"所求：{V}＝{值[V]}"])
    if all(_A42()._同快查(x, V.split()[-1]) or _A42()._同快查(x.split()[-1], V.split()[-1]) for x in 序):
        v = sum(值[x] for x in 序)
        return _ok(v, 步 + [f"所求：{V} 是每類的上位詞 → 全部加總＝{v}"])
    return None


# ─────────────────────────── 族十八：子集分數鏈 ───────────────────────────
_鏈分 =rf"(\d+/\d+|\d+(?:\.\d+)?%|{_分RX})"


def _鏈值(w):
    w = w.lower()
    if w.endswith("%"):
        return Fraction(w[:-1]) / 100
    return _倍值(w)


def _幹(w):
    return w.lower().rstrip("s")[:6]


def 子集分數鏈(q):
    """主 agent :47 手拆 train-791：Of the N 群, f1 were A.／Of the f2 of the A who were also B, f3 got P.／問 the number of A B who …
    → 每個 Of 子句把母集縮成子集：N×f1×f2×f3（所求＝鏈的最後一層）。
    守門：①每層都要是前一層的子集（Of the … 後面的名詞＝前一層的標籤）；②問句名詞要含所有標籤、問句述語和最後一層述語共用實詞；③結果要整數（使用者 09:04）。"""
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    m0 = re.match(rf"^Of the (\d+) ([a-z]+)(?: [^,]+)?, {_鏈分} (?:were|are) ([A-Za-z-]+)\.$", 陳[0]) if 陳 else None
    if not m0 or len(陳) < 2:
        return None
    v = Fraction(m0.group(1)) * _鏈值(m0.group(3))
    標 = [m0.group(4)]
    步 = [f"短句：{m0.group(2)} {m0.group(1)}；{m0.group(3)} 是 {m0.group(4)} → {v}"]
    述 = None
    for s in 陳[1:]:
        if 述 is not None:
            return None
        ma = re.match(rf"^Of the {_鏈分} of the ([A-Za-z-]+) who were (?:also )?([A-Za-z-]+), {_鏈分} (got|were|had|took|chose|wore|sat|bought|ordered) ([a-z ]+?)\.$", s)
        mb = re.match(rf"^Of the ([A-Za-z-]+)(?: who [^,]+)?, {_鏈分} (were|are) ([A-Za-z-]+)\.$", s)
        mc = re.match(rf"^Of the ([A-Za-z-]+)(?: who [^,]+)?, {_鏈分} (got|had|took|chose|wore|sat|bought|ordered) ([a-z ]+?)\.$", s)
        if ma:
            if _幹(ma.group(2)) != _幹(標[-1]):
                return None                                   # 不是前一層的子集
            f1, f2 = _鏈值(ma.group(1)), _鏈值(ma.group(4))
            if f1 is None or f2 is None:
                return None
            v = v * f1
            標.append(ma.group(3))
            步.append(f"短句：{ma.group(1)} 的 {標[-2]} 也是 {標[-1]} → {v}")
            v = v * f2
            述 = ma.group(5) + " " + ma.group(6)
            步.append(f"短句：其中 {ma.group(4)} {述} → {v}")
        elif mb or mc:
            m = mb or mc
            if _幹(m.group(1)) != _幹(標[-1]):
                return None
            f = _鏈值(m.group(2))
            if f is None:
                return None
            v = v * f
            if mb:
                標.append(mb.group(4))
                步.append(f"短句：其中 {mb.group(2)} 是 {標[-1]} → {v}")
            else:
                述 = mc.group(3) + " " + mc.group(4)
                步.append(f"短句：其中 {mc.group(2)} {述} → {v}")
        else:
            return None
    mq = re.match(r"(?i)(?:what(?:'s| is) the number of|how many) ([A-Za-z -]+?)(?: who| that|\?| were| are| did)(.*)$", 問)
    if not mq:
        return None
    詞 = [_幹(w) for w in mq.group(1).split()]
    if not all(_幹(x) in 詞 for x in 標):
        return None
    if 述 is not None:
        實 = {_幹(w) for w in re.findall(r"[a-z]{4,}", 述)}
        if not 實 & {_幹(w) for w in re.findall(r"[a-z]{4,}", mq.group(2).lower())}:
            return None
    if v.denominator != 1 or v < 0:
        return None
    return _ok(v, 步 + [f"所求：最後一層＝{v}"])


# ─────────────────────────── 入口 ───────────────────────────
族們 = (("期段鏈合計", 期段鏈合計), ("盒裝合計寬", 盒裝合計寬), ("總量減每份寬", 總量減每份寬), ("部分免費寬二", 部分免費寬二),
       ("縮短百分比寬", 縮短百分比寬), ("錢分數再花", 錢分數再花), ("倍後加", 倍後加), ("單人帳模擬", 單人帳模擬), ("兩處減賣", 兩處減賣),
       ("倍關係合計", 倍關係合計), ("單價加一件", 單價加一件), ("速度面積寬", 速度面積寬), ("清單加計", 清單加計), ("免運差額", 免運差額),
       ("正確率反推寬", 正確率反推寬), ("比例部分寬", 比例部分寬), ("缺席百分比", 缺席百分比), ("子集分數鏈", 子集分數鏈), ("多項單價合計", 多項單價合計), ("多類關係網", 多類關係網))

# 詞碼觸發（使用者 22:16）：題目小寫後至少含一個觸發詞，這族才試；電腦Codex #380 增量重跑：改了哪族，就只重跑含該族觸發詞的題。
觸發詞 = {
    "期段鏈合計": {"than", "twice", "times", "double", "previous"},
    "盒裝合計寬": {"each", "apiece", "per", "single"},
    "總量減每份寬": {"equally", "evenly"},
    "部分免費寬二": {"free", "complimentary", "nothing", "no charge", "waive", "waives"},
    "縮短百分比寬": {"shorter", "reduced", "shortened", "decrease", "removed", "cut", "trimmed"},
    "錢分數再花": {"/", "half", "third", "quarter", "fourth", "fifth"},
    "倍後加": {"years", "after growing", "after planting", "after adding", "after buying", "after getting"},
    "單人帳模擬": {"half", "/", "times", "twice", "double", "of them", "remaining", "remained", "left"},
    "兩處減賣": {"sold", "still"},
    "倍關係合計": {"twice", "double", "times", "triple"},
    "單價加一件": {"each", "apiece", "per"},
    "速度面積寬": {"mph", "miles per hour", "miles an hour"},
    "清單加計": {"plan", "plans", "intends", "expects", "anticipates", "wants", "will"},
    "免運差額": {"free shipping", "free delivery", "minimum", "delivery fee", "complimentary delivery", "threshold", "at least"},
    "正確率反推寬": {"right", "correctly"},
    "比例部分寬": {"%", "/"},
    "缺席百分比": {"show up", "stay away", "cancel", "never arrive", "won't"},
    "子集分數鏈": {"of", "who", "were"},
    "多項單價合計": {"each", "apiece", "per"},
    "多類關係網": {"as many", "the number of", "times", "twice", "half", "fewer", "more"},
}


# 族來源（使用者 01:08：每條規則記下是誰加的，方便統計和維護）
_我 = "A1線第四十六任"
_NIM = {"誰": _我, "時間": "12-03 22:3x", "依據": "NIM 第四輪（NIM候選_1203.jsonl 第 439 列起）A1 種子拒答 依族統計", "實作": _我}
族來源 = {名: dict(_NIM) for 名, _ in 族們}
族來源["速度面積寬"] = {"誰": _我, "時間": "12-03 22:5x；12-04 00:0x 加所求單位護欄", "依據": "NIM 第四輪 速度面積-2／3；護欄＝GPT 面積審查 23:10（主 agent 急件）", "實作": _我}
族來源["子集分數鏈"] = {"誰": "主 agent", "時間": "12-04 01:0x", "依據": "主 agent :47 手拆 train-791（Of the … 子集分數鏈）", "實作": _我}
族來源["多項單價合計"] = {"誰": _我, "時間": "12-04 02:5x", "依據": "GSM8K 開發半拒答抽 20 手拆 train-6936", "實作": _我}
族來源["多類關係網"] = {"誰": "主 agent", "時間": "12-04 03:5x", "依據": "主 agent :47 手拆 train-2548、train-783（錯題公開區）；seven times more＝7 倍（使用者 01:18 裁定）", "實作": _我}
族來源["面積所求單位護欄"] = {"誰": "主 agent", "時間": "12-04 00:0x", "依據": "GPT 面積審查 23:10（splorch units／hectares 頂替、map in acres 誤取）；程式在 A1四十五.未知單位／所求單位(目標=)、A1三十九.速度面積", "實作": _我}


def 觸發(名, q):
    t = q.lower()
    return any((w in t) if (" " in w or not w.isalpha()) else re.search(rf"\b{w}\b", t) for w in 觸發詞.get(名, ()))


def 試(q):
    """英文樣板_A1三十三.試 尾端（A1四十五 之後）呼叫：回 (族名, 結果) 或 None。"""
    if 全關():
        return None
    多時點 = len({m.lower() for m in re.findall(r"(?i)\b(?:last|this|next) (?:year|month|week|season)\b|\b(?:yesterday|today|tomorrow)\b", q)}) >= 2
    # 全族共用的人綁定：問句點名的人要在陳述出現過（換人反例）
    p = _拆(q)
    if p:
        陳文 = " ".join(p[0])
        問名 = [x for w in _名們(p[1]) for x in w.split() if x not in ("What", "How", "Find", "Determine", "Calculate", "Compute", "In")]
        if any(not re.search(rf"\b{re.escape(w[:-1] if w.endswith('s') else w)}", 陳文) for w in 問名):     # Americans ↔ American
            return None
    for 名, f in 族們:
        if f"--不要A1四十六{名}" in sys.argv or not 觸發(名, q):
            continue
        if 多時點 and 名 != "期段鏈合計":
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return 名, r
    return None


if __name__ == "__main__":
    for x in sys.argv[1:]:
        if not x.startswith("--"):
            print(試(x))
