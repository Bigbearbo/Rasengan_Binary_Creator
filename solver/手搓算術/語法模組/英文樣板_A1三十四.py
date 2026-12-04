# -*- coding: utf-8 -*-
r"""A1 第三十四任【新增】：接在 A1三十三 之後（由 英文樣板_A1三十三.試 尾端呼叫），只在英文讀解（含 A1二九～三十三）都拒答時才試；
原本會答的路徑一行不動。每族吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None。
說法對照寫在 英文階梯\說法表.jsonl 的 "線": "A1" 行（族名同下）。

族（開關：--不要A1三十四<族>；全部：--不要A1三十四樣板）
  和比：Together they V N U ／ a total of N ＋ P V K (of the distance that／as many U as) Q … → 各量＝K 鏈 × 一份，Σ＝N。（2222、1369）
  反推起始：起始量未知，依句序一筆筆移出（N、K that amount、K of all／the remaining ＋ N more、the remaining N）＋ 剩 N → 起始。（2285、298）
  找零：單價（Each X is N cents／costs $N）＋ paid $P ＋ got $C (in) change → 個數＝(P−C)÷單價。（3050）
  撐多久：存量 N X ＋ 每期幾種移出（eats N per week；Each week gives N）→ 期數＝N ÷ Σ每期。（1098）
  週平均：Monday N、Tuesday K as many、N each day Wednesday through Friday → Σ÷天數（問句天數要對上）。（2874）
  兩期合計（窄）：this month N ＋ Last month N2 fewer／more than this month ＋ in total → 兩期相加。（2138）
  百分比多少合計（窄）：the number of A is P% more／less than the number of B ＋ there are N B ＋ total of A and B。（1659）
  需求另欄：S needs N X (for …) 是目標量，不進持有帳 → 拿掉需求句後、問句不問需求時，交回主程式讀。（Codex 11:10 缺口）
  amount＝number：half the amount of X ＝ half the number of X（Codex 11:10 缺口；說法改寫後交回主程式重讀）。
"""
import re
import sys
from fractions import Fraction

import 英文樣板_A1三十一 as A31

D = A31._數字
_序 = ("first", "second", "third", "fourth", "fifth")


def _開(x):
    return "--不要A1三十四樣板" not in sys.argv and f"--不要A1三十四{x}" not in sys.argv


def _ok(v, 過程):
    return {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}


def _句(q):
    return A31._句們(re.sub(r"\s+", " ", q.strip()).replace("’", "'"))


def _數(q):
    return len(A31._數們(q))


def _值(s):
    return A31._值(s.replace("$", "").replace(",", ""))


def _K(s):
    return A31._k(s)


_KRX = r"(?:half|twice|double|triple|thrice|a third|one[- ]third|a quarter|one[- ]quarter|one[- ]fourth|\d+/\d+|(?:two|three|four|five|six|seven|eight|nine|ten|\d+) times)"
_REF = r"(?:[Tt]he (?:first|second|third|fourth|fifth)(?: [a-z]+)?|(?!The\b|They\b|He\b|She\b|Together\b|If\b|How\b)[A-Z][a-z]+)"


def _ref(s):
    s = s.strip()
    m = re.match(r"[Tt]he (first|second|third|fourth|fifth)\b", s)
    return m.group(1) if m else s


# ───────────────────── 和比 ─────────────────────
def 和比(q):
    if not _開("和比"):
        return None
    s = _句(q)
    if len(s) < 3:
        return None
    全 = " ".join(s)
    問 = s[-1]
    # 總量
    mt = None
    for st in s[:-1]:
        mt = re.search(rf"\bTogether,? (?:they|[A-Z][a-z]+ and [A-Z][a-z]+) [a-z]+ (?:a total of )?(?P<n>{D}) (?P<U>[a-z]+)\b", st) or \
            re.search(rf"\b(?P<c>{D}) (?:members|players|people|friends|children|kids|boys|girls|students|siblings|bowlers)\b(?: [a-z]+)? [a-z]+ a total of (?P<n>{D}) (?P<U>[a-z]+)\b", st)
        if mt:
            break
    if not mt:
        return None
    N = _值(mt.group("n"))
    U = mt.group("U")
    人數 = _值(mt.group("c")) if mt.groupdict().get("c") else None
    # 關係（全文找）
    rx1 = rf"(?P<P>{_REF}) [a-z]+ (?P<k>{_KRX}) (?:of )?the (?:distance|number|amount)(?: of [a-z]+)? (?:that )?(?P<Q>{_REF})(?: [a-z]+)?\b"
    rx2 = rf"(?P<P>{_REF}) [a-z]+ (?P<k>{_KRX}) as (?:many|much|high|far|long)(?: [a-z]+)? as (?P<Q>{_REF})\b"
    關 = []
    用 = []
    for rx in (rx1, rx2):
        for m in re.finditer(rx, 全):
            k = _K(m.group("k"))
            if k is None:
                return None
            關.append((_ref(m.group("P")), _ref(m.group("Q")), k))
            用.append(m.group("k"))
    if not 關:
        return None
    名 = []
    for p, qq, _ in 關:
        for x in (p, qq):
            if x not in 名:
                名.append(x)
    if len(關) != len(名) - 1:
        return None
    if 人數 is not None and 人數 != len(名):
        return None
    ma = re.search(r"\b([A-Z][a-z]+) and ([A-Z][a-z]+)\b", s[0])
    if 人數 is None:
        if not ma or {ma.group(1), ma.group(2)} != set(名):
            return None
    # 一份（根＝名[?]）：值 = 係數 × r
    係 = {名[0]: Fraction(1)}
    for _ in range(len(名)):
        for p, qq, k in 關:
            if qq in 係 and p not in 係:
                係[p] = 係[qq] * k
            elif p in 係 and qq not in 係:
                係[qq] = 係[p] / k
    if len(係) != len(名):
        return None
    mq = re.fullmatch(rf"How (?:many|much|far)(?: [a-z]+)*? (?:did|does|do|will) (?P<R>{_REF}) [a-z]+(?: [a-z]+)?\?", 問)
    if not mq or _ref(mq.group("R")) not in 係:
        return None
    # 數字都要用到：總量、人數、數字型倍數
    需 = 1 + (1 if 人數 is not None else 0) + sum(1 for k in 用 if re.match(r"\d", k) or re.match(rf"{D} times", k, re.I))
    if _數(全) != 需:
        return None
    r = N / sum(係.values())
    v = 係[_ref(mq.group("R"))] * r
    if v <= 0 or any((c * r).denominator != 1 for c in 係.values()):
        return None
    return _ok(v, [f"短句：{U} 總和＝{N}（{'＋'.join(名)}）"] + [f"短句：{p}＝{k}×{qq}" for p, qq, k in 關] +
               [f"等式：一份 r＝{N}÷({'＋'.join(str(係[x]) for x in 名)})＝{r}", f"所求：{_ref(mq.group('R'))}＝{係[_ref(mq.group('R'))]}×r"])


# ───────────────────── 反推起始 ─────────────────────
_移 = r"(?:took|takes|ate|eats|spent|spends|gave|gives|transferred|transfers|sent|sends|used|uses|sold|sells|paid|pays|lost|loses|removed|removes|withdrew|withdraws|donated|donates)"


def 反推起始(q):
    if not _開("反推起始"):
        return None
    s = _句(q)
    if len(s) < 3:
        return None
    問 = s[-1]
    if not re.search(r"(?i)\bhow (?:many|much)\b.*\b(?:at first|initially|originally|in the beginning|to begin with|at the start|before (?:the|any|she|he|they)\b[^?]*|before)\?$", 問):
        return None
    a, b = Fraction(1), Fraction(0)          # 現量＝a·x＋b
    約 = []                                  # (a, b, 值)：a·x＋b＝值
    步 = []
    上筆 = None
    用 = 0
    次數 = None
    for st in s[:-1]:
        mc = re.search(rf"\bmade (?P<n>{D}) (?:[a-z]+ )*?(?:transactions|transfers|purchases|withdrawals)\b", st)
        if mc:
            次數 = _值(mc.group("n"))
        for m in re.finditer(rf"\b{_移} (?P<obj>[^.]*)", st):
            obj = m.group("obj")
            片們 = re.split(r",? and (?=(?:half|twice|a third|a quarter|\$?\d|the remaining|then)\b)", obj)
            for 片 in 片們:
                片 = 片.strip()
                mr = re.match(rf"the (?:remaining|rest(?: of the)?) \$?(?P<n>{D})\b", 片)
                mk = re.match(rf"(?P<k>{_KRX}) (?:of )?(?:all |the remaining |what was left|the rest|the )?", 片)
                mkt = re.match(rf"(?P<k>{_KRX}) (?:of )?th(?:at|is) amount\b", 片)
                mn = re.match(rf"\$?(?P<n>{D})(?: more)?\b", 片)
                if mr:
                    約.append((a, b, _值(mr.group("n"))))
                    步.append(f"移出 剩下的 {mr.group('n')} → 之前＝{mr.group('n')}")
                    a, b = Fraction(0), Fraction(0)
                    用 += 1
                elif mkt:
                    if 上筆 is None:
                        return None
                    k = _K(mkt.group("k"))
                    b -= k * 上筆
                    步.append(f"移出 {mkt.group('k')} that amount＝{k * 上筆}")
                    上筆 = k * 上筆
                elif mk and _K(mk.group("k")) is not None and re.match(rf"{_KRX} (?:of )?(?:all|the|what)", 片):
                    k = _K(mk.group("k"))
                    a, b = a * (1 - k), b * (1 - k)
                    步.append(f"移出 {mk.group('k')}（現量×{k}）")
                    m2 = re.search(rf"\band (?P<n>{D}) more\b", 片)
                    if m2:
                        b -= _值(m2.group("n"))
                        步.append(f"再移出 {m2.group('n')}")
                        用 += 1
                elif mn:
                    n = _值(mn.group("n"))
                    b -= n
                    上筆 = n
                    步.append(f"移出 {n}")
                    用 += 1
                else:
                    return None
        ml = re.search(rf"\b(?:has|had|have|is left with|was left with|were left with|now has) \$?(?P<n>{D}) (?:left|remaining)\b|\bleft with \$?(?P<n2>{D})\b", st)
        if ml:
            v = _值(ml.group("n") or ml.group("n2"))
            約.append((a, b, v))
            步.append(f"剩 {v}")
            用 += 1
    if not 約 or len(步) < 2:
        return None
    約 = [c for c in 約 if c[0] != 0]
    if not 約:
        return None
    a0, b0, v0 = 約[0]
    x = (v0 - b0) / a0
    if any(ai * x + bi != vi for ai, bi, vi in 約):
        return None
    需 = 用 + (1 if 次數 is not None else 0)
    if _數(" ".join(s)) != 需:
        return None
    if x <= 0:
        return None
    # A1 第四十三任【改動】族內綁物：問 how many X 時，陳述裡「數字（more）後面的名詞」都要和 X 同物（集合.屬於 兩向）
    # 換物反例「…took half of all the cookies and 3 more pebbles…How many cookies…」原答 16 → 拒
    import 英文樣板_A1四十五 as A45          # A1 第四十五任：所求單位擷取改呼叫共用函式
    mQ, _排, _ = A45.所求單位(問, 後="")
    if mQ and __import__("os").environ.get("A1四十三") != "0":
        import 英文樣板_A1四十三 as A43
        Q = A43.A42._單(mQ)
        for st in s[:-1]:
            for a in A43._寬物們(re.sub(r"(?i)\b(?:left|remaining)\b", " ", st)):
                if not any(A43._同(w, Q) for w in a):
                    return None
    return _ok(x, ["短句：起始＝x"] + 步 + [f"等式：{a0}·x＋({b0})＝{v0}", f"所求：起始 x＝{x}"])


# ───────────────────── 找零 ─────────────────────
def 找零(q):
    if not _開("找零"):
        return None
    s = _句(q)
    全 = " ".join(s)
    mp = re.search(rf"\b(?:Each|One|A|An) (?P<X>[a-z]+) (?:is|costs|cost) (?P<v>\$?{D}) ?(?P<c>cents?|dollars?)?\b", 全) or \
        re.search(rf"\b(?P<X>[a-z]+) (?:cost|costs|are|is) (?P<v>\$?{D}) ?(?P<c>cents?|dollars?)? (?:each|apiece)\b", 全)
    mpay = re.search(rf"\b(?:paid|pays|gave|gives|handed|hands)(?: the [a-z]+)? \$(?P<p>{D})\b", 全)
    mch = re.search(rf"\b(?:got|gets|received|receives)(?: back)? \$(?P<c>{D}) (?:in )?change\b|\b(?:got|gets|received|receives) \$(?P<c2>{D}) back\b", 全)
    if not mp or not mpay or not mch:
        return None
    mq = re.fullmatch(r"How many (?P<X>[a-z]+) (?:did|does|do) (?:he|she|they|[A-Z][a-z]+) (?:buy|purchase|get)\?", s[-1])
    if not mq or A31._單數(mq.group("X")) != A31._單數(mp.group("X")):
        return None
    價 = _值(mp.group("v"))
    if (mp.group("c") or "").startswith("cent") and not mp.group("v").startswith("$"):
        價 = 價 / 100
    if _數(全) != 3:
        return None
    P, C = _值(mpay.group("p")), _值(mch.group("c") or mch.group("c2"))
    v = (P - C) / 價
    if v <= 0 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：單價＝${價}", f"短句：付 ${P}、找回 ${C} → 花 ${P - C}", f"所求：個數＝{P - C}÷{價}"])


# ───────────────────── 撐多久 ─────────────────────
def 撐多久(q):
    if not _開("撐多久"):
        return None
    s = _句(q)
    if len(s) < 3:
        return None
    m0 = re.fullmatch(rf"(?:[A-Z][a-z]+) (?:buys|bought|has|had|picks|picked|gets|got|harvests|harvested|owns) (?P<n>{D}) (?P<X>[a-z]+)\.", s[0])
    if not m0:
        return None
    N, X = _值(m0.group("n")), m0.group("X")
    U = None
    率 = []
    for st in s[1:-1]:
        m = re.fullmatch(rf"(?:He|She|They|[A-Z][a-z]+) (?:eats|uses|drinks|gives away|sells|feeds|gives) (?P<n>{D})(?: {re.escape(X)})? (?:to [a-z ]+ )?(?:per|a|each|every) (?P<U>day|week|month)(?: to [a-z ]+)?\.", st) or \
            re.fullmatch(rf"(?:Each|Every) (?P<U>day|week|month),? (?:he|she|they) (?:eats|uses|drinks|gives|sells|feeds)(?: away)? (?P<n>{D})(?: {re.escape(X)})?(?: to [a-z ]+)?\.", st)
        if not m:
            return None
        if U and m.group("U") != U:
            return None
        U = m.group("U")
        率.append(_值(m.group("n")))
    if len(率) < 2:
        return None
    mq = re.fullmatch(rf"How many {U}s will (?:the |his |her |their )?{re.escape(X)} last\?", s[-1])
    if not mq:
        return None
    if _數(" ".join(s)) != 1 + len(率):
        return None
    v = N / sum(率)
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X} 存量＝{N}", f"短句：每 {U} 移出 " + "＋".join(str(r) for r in 率) + f"＝{sum(率)}", f"所求：{U} 數＝{N}÷{sum(率)}"])


# ───────────────────── 週平均 ─────────────────────
_日 = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
_日RX = "|".join(_日)


def 週平均(q):
    if not _開("週平均"):
        return None
    s = _句(q)
    if len(s) != 2:
        return None
    st = s[0].rstrip(".")
    m = re.match(rf"(?:[A-Z][a-z]+) [a-z]+ (?P<rest>.+)$", st)
    if not m:
        return None
    片們 = re.split(r",? and |, ", m.group("rest"))
    天 = {}
    上 = None
    用 = 0
    for 片 in 片們:
        a = re.fullmatch(rf"(?P<n>{D})(?: [a-z ]+?)? on (?P<d>{_日RX})", 片)
        b = re.fullmatch(rf"(?P<k>{_KRX}) as many(?: [a-z ]+?)? on (?P<d>{_日RX})", 片)
        c = re.fullmatch(rf"(?P<n>{D})(?: [a-z ]+?)? each day(?: from)? (?P<d1>{_日RX}) (?:through|to|thru) (?P<d2>{_日RX})", 片)
        if a:
            if a.group("d") in 天:
                return None
            天[a.group("d")] = 上 = _值(a.group("n"))
            用 += 1
        elif b:
            k = _K(b.group("k"))
            if 上 is None or k is None or b.group("d") in 天:
                return None
            天[b.group("d")] = 上 = k * 上
            用 += 1 if re.match(r"\d", b.group("k")) else 0
        elif c:
            i, j = _日.index(c.group("d1")), _日.index(c.group("d2"))
            if j <= i:
                return None
            for d in _日[i:j + 1]:
                if d in 天:
                    return None
                天[d] = _值(c.group("n"))
            用 += 1
        else:
            return None
    mq = re.fullmatch(rf"How many [a-z ]+? did (?:he|she|they|[A-Z][a-z]+) [a-z]+ on average (?:during|over|in|for) (?:those|these|the) (?P<n>{D}) days\?", s[1])
    if not mq or _值(mq.group("n")) != len(天) or len(天) < 3:
        return None
    if _數(" ".join(s)) != 用 + 1:
        return None
    v = sum(天.values()) / len(天)
    return _ok(v, [f"短句：{d}＝{天[d]}" for d in _日 if d in 天] + [f"所求：平均＝{sum(天.values())}÷{len(天)}"])


# ───────────────────── 兩期合計（窄）─────────────────────
def 兩期合計(q):
    if not _開("兩期合計"):
        return None
    s = _句(q)
    if len(s) != 3:
        return None
    m1 = re.fullmatch(rf"(?:A|An|The) (?P<S>[a-z]+) (?P<V>[a-z]+) (?P<n>{D}) (?P<X>[a-z]+) (?:for |in |during )?this (?P<U>month|week|year)\.", s[0])
    if not m1:
        return None
    U, X, V = m1.group("U"), m1.group("X"), m1.group("V")
    m2 = re.fullmatch(rf"(?P<T>Last|Next) {U},? (?:he|she|they|the {m1.group('S')}) {V} (?P<n>{D}) (?P<d>fewer|more|less) {re.escape(X)} than (?:this {U}|he did this {U}|she did this {U})\.", s[1])
    if not m2:
        return None
    mq = re.fullmatch(rf"How many {re.escape(X)} did (?:the {m1.group('S')}|he|she|they) [a-z]+ (?:in total|altogether|in all)\?", s[2])
    if not mq or _數(" ".join(s)) != 2:
        return None
    a = _值(m1.group("n"))
    d = _值(m2.group("n"))
    b = a - d if m2.group("d") in ("fewer", "less") else a + d
    if b < 0:
        return None
    return _ok(a + b, [f"短句：this {U}＝{a}", f"短句：{m2.group('T').lower()} {U}＝{a}{'−' if b < a else '＋'}{d}＝{b}", f"所求：合計＝{a}＋{b}"])


# ───────────────────── 百分比多少合計（窄）─────────────────────
def 百分比合計(q):
    if not _開("百分比合計"):
        return None
    s = _句(q)
    if len(s) != 2:
        return None
    m1 = re.fullmatch(rf"(?:In [a-z ]+, )?the number of (?P<A>[a-z]+) is (?P<p>{D})% (?P<d>more|less|fewer) than the number of (?P<B>[a-z]+)\.", s[0], flags=re.I)
    if not m1:
        return None
    A, B = m1.group("A").lower(), m1.group("B").lower()
    m2 = re.match(rf"If there (?:are|were) (?P<n>{D}) (?P<B>[a-z]+)\b[^,]*, (?P<ask>.+)[?.]$", s[1])
    if not m2 or m2.group("B") != B:
        return None
    ask = m2.group("ask")
    if not re.fullmatch(rf"(?:calculate|find|what is|how many are) (?:the )?total(?: number)? of (?:{A} and {B}|{B} and {A})(?: [a-z ]+)?", ask):
        return None
    if _數(" ".join(s)) != 2:
        return None
    n = _值(m2.group("n"))
    p = _值(m1.group("p")) / 100
    a = n * (1 + p) if m1.group("d").lower() == "more" else n * (1 - p)
    if a.denominator != 1:
        return None
    return _ok(n + a, [f"短句：{B}＝{n}", f"短句：{A}＝{n}×(1{'＋' if a > n else '−'}{p})＝{a}", f"所求：{A}＋{B}＝{n + a}"])


# ───────────────────── 需求另欄（Codex 11:10）─────────────────────
_需句 = re.compile(rf"^(?P<S>[A-Z][a-z]+) (?:needs|requires|wants) (?P<N>{D}) (?P<X>[a-z]+(?: [a-z]+)?)(?: (?:for|to) [^.]*)?\.$")


def 需求另欄(q):
    if not _開("需求另欄"):
        return None
    s = _句(q)
    需 = [i for i, st in enumerate(s[:-1]) if _需句.match(st)]
    if len(需) != 1 or len(s) < 3:
        return None
    問 = s[-1]
    if re.search(r"(?i)\b(?:need|needs|needed|require|enough|short|left to|still|want|wants)\b", 問) or (
            __import__("os").environ.get("A1四十四") != "0" and      # A1 第四十四任：NIM 需求缺口-2「How many extra X does S have to find?」也是問需求（舊答持有 26）
            re.search(r"(?i)\b(?:extra|additional|more)\b.*\b(?:have to|has to|must|should)\b|\b(?:have to|has to|must) (?:find|get|buy|collect|gather|make)\b|\brequires?\b|\bmissing\b", 問)):
        return None
    import 英文樣板_A1三十三 as A33
    rest = " ".join(st for i, st in enumerate(s) if i != 需[0])
    r = A33._問(rest)
    if r.get("status") != "ok":
        return None
    m = _需句.match(s[需[0]])
    return dict(r, 過程=[f"短句：（需求另欄）目標({m.group('S')}, {m.group('X')})＝{m.group('N')}，不進持有帳；問句沒問需求 → 這一欄不用"] + list(r.get("過程", [])))


# ───────────────────── amount＝number（Codex 11:10）─────────────────────
def amount改寫(q):
    if not _開("amount改寫"):
        return None
    if not re.search(rf"\b{_KRX} the amount of [a-z]+", q):
        return None
    q2 = re.sub(rf"\b({_KRX}) the amount of ([a-z]+)", r"\1 the number of \2", q)
    import 英文樣板_A1三十三 as A33
    r = A33._問(q2)
    if r.get("status") != "ok":
        return None
    return dict(r, 過程=["說法表〔amount＝number〕：K the amount of X → K the number of X（同一個倍數動作）"] + list(r.get("過程", [])))


# ───────────────────── 關係鏈（具名量用 ±N／×K 互相定義，一個已知 → 問另一個）─────────────────────
# 使用者示範例五（Carter 身高）同型：tall(A)=2×tall(B)、tall(C)=tall(A)−12 → 沿關係推。只收：每句都讀得出、數字都用到、答案正整數。
_比加 = r"(?:more|longer|taller|older|heavier|bigger|larger|higher|farther|deeper|faster)"
_比減 = r"(?:fewer|less|shorter|younger|lighter|smaller|lower|slower|cheaper)"
_同度 = r"(?:many|much|long|tall|old|high|far|big|deep|heavy|fast)"
_動R = r"(?:is|are|was|were|has|have|had|[a-z]+s|[a-z]+ed|ran|ate|sold|bought|made|got|swam|read|grew|saw|caught|drew|wrote|took|gave|won|spent)"
_E = r"(?P<E>(?:(?:[A-Z][a-z]+'s|[Hh]is|[Hh]er|[Tt]heir|[Tt]he|[Aa]n?) (?:[a-z]+ ){0,3}?)?(?:[A-Z][a-z]+|[a-z]+))"


def _實(np):
    np = np.strip()
    m = re.search(r"([A-Z][a-z]+|[a-z]+)$", np)
    return m.group(1) if m else None


def _讀關(cl, 前主, 前客):
    """回 ('知', E, 值, 用) ／ ('關', E1, a, E2, b, 用) ／ None。E1＝a·E2＋b。用＝這句用掉的題給數個數。"""
    cl = cl.strip().rstrip(".").strip()
    cl = re.sub(r"^(?:If|And|Then|So) ", "", cl)
    if cl.startswith("who "):
        if not 前客:
            return None
        cl = 前客 + " " + cl[4:]
    主m = re.match(r"(?:He|She|They|It)\b", cl)
    if 主m:
        if not 前主:
            return None
        cl = 前主 + cl[主m.end():]
    E2 = r"(?P<F>(?:(?:[A-Z][a-z]+'s|[Hh]is|[Hh]er|[Tt]heir|[Tt]he) (?:[a-z]+ ){0,3}?)?(?:[A-Z][a-z]+|[a-z]+))"
    尾 = r"(?: (?:does|did|is|was|has|had|do|are|were|can|[a-z]+s|[a-z]+ed))?"
    m = re.fullmatch(rf"{_E} {_動R} (?P<n>{D}) (?:[a-z]+ )?(?P<c>{_比加}|{_比減})(?: [a-z]+)? than {E2}{尾}", cl)
    if m:
        n = _值(m.group("n"))
        return ("關", _實(m.group("E")), Fraction(1), _實(m.group("F")), n if re.fullmatch(_比加, m.group("c")) else -n, 1)
    m = re.fullmatch(rf"{_E} {_動R} (?P<k>{_KRX}) (?:as {_同度}(?: [a-z]+){{0,3}}? as|{_比加} than) {E2}{尾}", cl)
    if m:
        k = _K(m.group("k"))
        return None if k is None else ("關", _實(m.group("E")), k, _實(m.group("F")), Fraction(0), _數(m.group("k")))
    m = re.fullmatch(rf"{_E} {_動R} (?P<k>{_KRX}) (?:(?:her|his|their) (?:height|age|weight|size|length)|the number of [a-z ]+? (?:that )?{E2}{尾})", cl)
    if m:
        k = _K(m.group("k"))
        F = _實(m.group("F")) if m.groupdict().get("F") else 前主
        if k is None or not F:
            return None
        return ("關", _實(m.group("E")), k, F, Fraction(0), _數(m.group("k")))
    m = re.fullmatch(rf"{_E} {_動R} \$?(?P<n>{D})(?: [a-z]+){{0,3}}", cl)
    if m and not re.search(r"\b(?:than|as|times|half|twice)\b", cl):
        return ("知", _實(m.group("E")), _值(m.group("n")), 1)
    return None


def 關係鏈(q):
    if not _開("關係鏈"):
        return None
    s = _句(q)
    if len(s) < 2:
        return None
    問 = s[-1]
    前 = s[:-1]
    m = re.match(r"(If [^,]+), (?=how|what)", 問, flags=re.I)
    if m:
        前 = 前 + [m.group(1)]
        問 = 問[m.end():]
    mq = re.fullmatch(rf"(?i:how) (?:many|much|long|tall|old|far|deep|high)(?: [a-z]+){{0,3}}? (?:does|did|is|was|do|will|can) {_E}(?: [a-z]+){{0,2}}\?", 問)
    if not mq:
        return None
    if re.search(r"\bin (?:feet|inches|meters|centimeters|minutes|hours|seconds|days|weeks|dollars|cents|pounds|ounces)\b", 問):
        return None
    目 = _實(mq.group("E"))
    # A1 第五十一任【改動】主答欄真錯（NIM 第四輪 A1四十一-同人兩類合計-1#0：Liam has 15 yellow marbles. He has 4 times as many green marbles
    #   as yellow marbles. How many marbles does Liam have altogether? 舊答 15，應 75）：問 altogether／in total＝合計，本族一人只有一個量、
    #   不會加總類別 → 拒（交合計族）。同一人在陳述裡先有已知量、又被關係句重定義（Liam＝15、Liam＝4×yellow）也拒。環境變數 A1五十一=0 → 舊版
    新51 = __import__("os").environ.get("A1五十一") != "0"
    if 新51 and re.search(r"(?i)\b(?:altogether|in total|in all|total|combined|together)\b", 問):
        return None
    差 = None
    if __import__("os").environ.get("A1五十") != "0" and re.search(r"(?i)\bthan\b", 問):
        # A1 第五十任【改動】（主 agent 急件；使用者第三批第 8 題：How many years older is their father than Tom? 舊答 14＝句尾的 Tom）：
        # 問句有「比較詞 … than」＝問兩者的差 X−Y（younger／fewer／less／shorter… 是 Y−X）；抓不到兩個比較對象 → 拒。環境變數 A1五十=0 → 舊版
        mc = re.fullmatch(r"(?i)how (?:many|much)(?: [a-z]+)? (older|younger|more|fewer|less|taller|shorter|longer|heavier|lighter|bigger|smaller|higher|farther|further) "
                          r"(?:[a-z]+ )?(?:is|was|are|were|does|did|will|do) (.+?)(?: (?:have|has|be|weigh|run|travel|measure|grow|earn|collect|own|get))? than (.+?)\??", 問.strip())
        if not mc:
            return None
        X, Y = _實(mc.group(2)), _實(re.sub(r"(?i)\s+(?:is|was|does|did|has|have|do)$", "", mc.group(3)))
        if not X or not Y or X == Y:
            return None
        差 = (X, Y) if mc.group(1).lower() not in ("younger", "fewer", "less", "shorter", "lighter", "smaller") else (Y, X)
        目 = 差[0]
    知, 關 = {}, []
    用 = 0
    前主 = 前客 = None
    for st in 前:
        for cl in re.split(r",? and (?=[A-Z]|her |his |their )|, while |, (?=who )", st):
            r = _讀關(cl, 前主, 前客)
            if r is None:
                return None
            if r[0] == "知":
                if r[1] in 知:
                    return None
                # A1 第四十六任【改動】（主 agent 急件；NIM 第五輪 A1四十五-和差寬-1：A baker and a chef made 120 cupcakes. 舊答 100）：
                # 「A and B made N」是兩人合計，不是其中一人的量 → 本族不收（交和差族）。環境變數 A1四十六=0 → 舊版
                if __import__("os").environ.get("A1四十六") != "0" and re.search(r"(?i)\b[a-z]+ and (?:the |a |an |his |her )?[A-Za-z]+\b[^\d]*\d", cl):
                    return None
                知[r[1]] = r[2]
                用 += r[3]
                前主 = r[1]
            else:
                if 新51 and r[1] in 知:
                    return None
                關.append(r[1:5])
                用 += r[5]
                前主, 前客 = r[1], r[3]
    if not 關 or not 知:
        return None
    # A1 第四十六任【改動】（主 agent 急件；NIM 第五輪 A1三十七-關係網-1：Emma's sunflower … Lily's sunflower … 舊答 60）：
    # 所有格的主人被剝掉、兩邊變成同一個 sunflower（E1＝E2 自己比自己）→ 讀錯，拒。環境變數 A1四十六=0 → 舊版
    if __import__("os").environ.get("A1四十六") != "0" and any(E1 == E2 for E1, _a, E2, _b in 關):
        return None
    if _數(" ".join(s)) != 用:
        return None
    for _ in range(len(關) + 1):
        for E1, a, E2, b in 關:
            if E2 in 知 and E1 not in 知:
                知[E1] = a * 知[E2] + b
            elif E1 in 知 and E2 not in 知 and a != 0:
                知[E2] = (知[E1] - b) / a
    if 目 not in 知:
        return None
    if 差:
        if 差[1] not in 知:
            return None
        v = 知[差[0]] - 知[差[1]]
    else:
        v = 知[目]
    if v <= 0 or v.denominator != 1 or any(x <= 0 for x in 知.values()):
        return None
    名 = {E for r in 關 for E in (r[0], r[2])}
    if 目 not in 名:
        return None
    if 差:
        return _ok(v, [f"短句：{E1}＝{a}×{E2}{'＋' if b >= 0 else '−'}{abs(b)}" for E1, a, E2, b in 關] +
                   [f"{差[0]}＝{知[差[0]]}、{差[1]}＝{知[差[1]]}", f"所求：差＝{差[0]}−{差[1]}＝{v}"])
    return _ok(v, [f"短句：{E1}＝{a}×{E2}{'＋' if b >= 0 else '−'}{abs(b)}" for E1, a, E2, b in 關] + [f"所求：{目}＝{v}"])


# ───────────────────── 列舉平均（各人／各天的量 ＋ on average／average per day）─────────────────────
def 列舉平均(q):
    if not _開("列舉平均"):
        return None
    s = _句(q)
    問 = s[-1]
    if not re.search(r"(?i)\baverage\b", 問):
        return None
    每人 = re.search(r"(?i)\beach of them\b|\bper person\b", 問)
    每天 = re.search(r"(?i)\bper day\b", 問)
    if not (每人 or 每天):
        return None
    值們 = []
    上 = None
    用 = 0
    for st in s[:-1]:
        for cl in re.split(r",? and (?=[A-Z])|, (?=[A-Z])", st.rstrip(".")):
            a = re.fullmatch(rf"(?:On (?P<d>{_日RX}),? )?(?:[A-Z][a-z]+|they|he|she|the [a-z]+) (?:only )?{_動R} (?P<n>{D}) [a-z]+(?: of [a-z ]+)?", cl)
            b = re.fullmatch(rf"(?:On (?P<d>{_日RX}),? )?(?:[A-Z][a-z]+|they|he|she|the [a-z]+) (?:only )?{_動R} (?P<k>{_KRX}) that amount", cl)
            if a:
                if 每天 and not a.group("d"):
                    return None
                上 = _值(a.group("n"))
                值們.append(上)
                用 += 1
            elif b and 上 is not None and _K(b.group("k")) is not None:
                if 每天 and not b.group("d"):
                    return None
                上 = _K(b.group("k")) * 上
                值們.append(上)
            else:
                if not 值們 and not re.search(r"\d", cl):
                    continue          # 開場背景句（A, B, and C are bird watching）
                return None
    if len(值們) < 2 or _數(" ".join(s)) != 用:
        return None
    v = sum(值們) / len(值們)
    return _ok(v, [f"短句：各量 " + "、".join(str(x) for x in 值們), f"所求：平均＝{sum(值們)}÷{len(值們)}"])


# ───────────────────── 比例分配（in the ratio of a:b for X and Y ＋ 總量 → X 那一份）─────────────────────
def 比例分配(q):
    if not _開("比例分配"):
        return None
    全 = " ".join(_句(q))
    m = re.search(r"\bin the ratio of (?P<a>\d+):(?P<b>\d+) for (?P<X>[a-z]+(?: [a-z]+)?) and (?P<Y>[a-z]+(?: [a-z]+)?)(?:,? respectively)?\b", 全)
    if not m:
        return None
    mt = re.search(rf"\b(?:has|have|had|is|of|earns|earned|makes|made) \$(?P<n>{D})\b", 全)
    if not mt or _數(全) != 3:
        return None
    問 = _句(q)[-1]
    Xw, Yw = m.group("X").split()[0], m.group("Y").split()[0]
    inX, inY = bool(re.search(rf"\b{Xw}", 問)), bool(re.search(rf"\b{Yw}", 問))
    if inX == inY:
        return None
    a, b, N = Fraction(m.group("a")), Fraction(m.group("b")), _值(mt.group("n"))
    v = N * (a if inX else b) / (a + b)
    return _ok(v, [f"短句：{m.group('X')}:{m.group('Y')}＝{a}:{b}，總＝{N}", f"所求：{(m.group('X') if inX else m.group('Y'))}＝{N}×{a if inX else b}/{a + b}"])


# ───────────────────── 清單買價（bought N X and M Y …；each X cost $P …／sell a X for $P → Σ）─────────────────────
def 清單買價(q):
    if not _開("清單買價"):
        return None
    s = _句(q)
    問 = s[-1]
    if not re.search(r"(?i)\bhow much (?:money )?(?:did|does|do|can|will|would) (?:he|she|they|[A-Z][a-z]+) (?:spend|make|earn|pay|get)\b", 問):
        return None
    def key(w):
        w = w.split()[-1].lower()
        if w.endswith("oes") or w.endswith("ches") or w.endswith("shes"):
            return w[:-2]
        if w.endswith("ves") and len(w) > 4:
            return w[:-3] + "f"
        if w.endswith("ies") and len(w) > 4:
            return w[:-3] + "y"
        return w[:-1] if w.endswith("s") and not w.endswith("ss") else w
    個, 價 = {}, {}
    用 = 0
    for st in (x[0] + x[1:].replace("CDs", "cds").replace("CD", "cd").replace("DVDs", "dvds").replace("DVD", "dvd") for x in s):
        for m in re.finditer(rf"\b(?:bought|buys|harvested|harvests|picked|picks|ordered|orders|collected|also bought)\s+(?P<L>{D} [a-z]+(?:(?:,| and|, and) {D} [a-z]+)*)", st):
            for mm in re.finditer(rf"(?P<n>{D}) (?P<X>[a-z]+)", m.group("L")):
                k = key(mm.group("X"))
                if k in 個:
                    return None
                個[k] = _值(mm.group("n"))
                用 += 1
        for mm in re.finditer(rf"(?i:each|a|an|one) (?P<X>[a-z]+) costs? \$(?P<p>{D})", st):
            k = key(mm.group("X"))
            if k in 價:
                return None
            價[k] = _值(mm.group("p"))
            用 += 1
        for mm in re.finditer(rf"(?:sell|sells) (?:a|an|one|each) (?P<X>[a-z]+) for \$(?P<p>{D})(?P<rest>(?: and (?:a|an|one|each) [a-z]+ for \${D})*)", st):
            for m2 in re.finditer(rf"(?:^|(?<=for \$))|(?:a|an|one|each) (?P<X>[a-z]+) for \$(?P<p>{D})", mm.group(0)):
                if m2.group("X"):
                    k = key(m2.group("X"))
                    if k in 價:
                        return None
                    價[k] = _值(m2.group("p"))
                    用 += 1
    if len(個) < 2 or set(個) != set(價):
        return None
    if _數(" ".join(s)) != 用:
        return None
    v = sum(個[k] * 價[k] for k in 個)
    return _ok(v, [f"短句：{k} 個數 {個[k]}、單價 {價[k]}" for k in 個] + ["所求：Σ 個數×單價"])


族們 = (("和比", 和比), ("反推起始", 反推起始), ("找零", 找零), ("撐多久", 撐多久), ("週平均", 週平均),
       ("兩期合計", 兩期合計), ("百分比合計", 百分比合計), ("需求另欄", 需求另欄), ("amount改寫", amount改寫),
       ("關係鏈", 關係鏈), ("列舉平均", 列舉平均), ("比例分配", 比例分配), ("清單買價", 清單買價))


def 試(q):
    if "--不要A1三十四樣板" in sys.argv:
        return None
    # A1 第五十九任【改動】（主 agent 急件延伸：Omar has 4 times less marbles than Ben 舊答 1×Ben−4＝20，把 4 times 讀成差 4）：
    #   「K times less/fewer/smaller」方向和基準都有兩讀（÷K 或 −K 倍），關係鏈不答。A1五十九=0 → 舊路。
    if __import__("os").environ.get("A1五十九") != "0" and re.search(r"(?i)\b(?:\d+|two|three|four|five|six|seven|eight|nine|ten) times (?:less|fewer|smaller|shorter|lower)\b", q):
        return None
    for 名, f in 族們:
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
