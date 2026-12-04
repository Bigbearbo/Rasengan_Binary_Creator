# -*- coding: utf-8 -*-
r"""A1 第二十九任【新增】快修族：只在英文讀解原本拒答時才試（英文讀解.解 的尾端接線），不動原本會答的路徑。
每族一個函式，吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None（認不得就不答）。
防線：題裡每個數字都要被某個角色吃掉（沒被吃到的數字＝樣板外的東西 → 不答）。

族：
  1 代數「Find the number」：一個未知數的線性句（X less than Y／N times a number／difference between…／of a number…）
    ＋兩數和差、連續數、比例（ratio p:q）
  2 最大公因數「greatest number of groups」：全部數字取 gcd
  3 面積／周長：長方形、正方形、正 n 邊形、圓、三角形／平行四邊形 的 已知兩個量求第三個
  6 成堆列量句：N piles of A and M piles of B. each pile K → (N+M)*K
開關：--不要A1二九代數／最大公因數／面積周長／成堆列量／比例（預設開）
"""
import math
import re
import sys
from fractions import Fraction

_NUM = r"\d[\d,]*(?:\.\d+)?"


def _開(x):
    return f"--不要A1二九{x}" not in sys.argv


def _F(s):
    return Fraction(s.replace(",", ""))


def _ok(v, *過程):
    return {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程)}


_詞數 = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
       "eleven": 11, "twelve": 12, "thirteen": 13, "fifteen": 15, "twenty": 20, "sixteen": 16}
_序 = {"half": 2, "third": 3, "thirds": 3, "fourth": 4, "fifth": 5, "fifths": 5, "sixth": 6, "tenth": 10}


# ───────────────────────── 族 1：代數 ─────────────────────────
_T = r"(?:-?\d+(?:\.\d+)?|x|§\d+)"


def _代數式化(s):
    """把一句英文代數敘述變成 (左, 右) 兩個 python 式字串（變數 x）；認不得回 None。"""
    s = s.lower().strip().rstrip(".?!")
    s = re.sub(r"\b(?:a|the|an) (?:certain |mystery |unknown |new )?number\b(?: in my mind)?|\bthe unknown number\b|\bnumber\b|\bthe same number\b|\bit\b(?= (?:is|equals|gives))", "x", s)
    s = re.sub(r"\b(?:a |the )?x\b", "x", s)
    s = re.sub(r"\bitself\b", "x", s)
    # 數字詞、分數詞
    def 分(m):
        a, b = m.group(1), m.group(2)
        if a in _詞數 and b in _序:
            return f"{_詞數[a]}/{_序[b]}"
        return m.group(0)
    s = re.sub(r"\b([a-z]+)[- ](thirds?|fourths?|fifths?|sixths?|tenths?|halfs?)\b", 分, s)
    s = re.sub(r"\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fifteen|sixteen|twenty)\b", lambda m: str(_詞數[m.group(1)]), s)
    s = s.replace(",", " ")
    if re.search(r"[^a-z0-9§ .\-/]", s):
        return None
    表 = []

    def new(e):
        表.append(e)
        return f"§{len(表) - 1}"
    規則 = [
        (rf"\b(?:twice|double|doubled) (?:of )?({_T})", lambda m: f"2*{m.group(1)}"),
        (rf"\b(?:thrice|triple) ({_T})", lambda m: f"3*{m.group(1)}"),
        (rf"\bhalf (?:of )?({_T})", lambda m: f"{m.group(1)}/2"),
        (rf"(?<![\w§.])({_T}) times ({_T})", lambda m: f"{m.group(1)}*{m.group(2)}"),
        (rf"(?<![\w§.])({_T}) of ({_T})", lambda m: f"{m.group(1)}*{m.group(2)}"),
        (rf"\bthe sum of ({_T}) and ({_T})", lambda m: f"{m.group(1)}+{m.group(2)}"),
        (rf"\bsum of ({_T}) and ({_T})", lambda m: f"{m.group(1)}+{m.group(2)}"),
        (rf"\bthe difference (?:between|of) ({_T}) and ({_T})", lambda m: f"{m.group(1)}-{m.group(2)}"),
        (rf"\bsubtract ({_T}) from ({_T})", lambda m: f"{m.group(2)}-{m.group(1)}"),
        (rf"\bsubtracted from ({_T})", None),
        (rf"(?<![\w§.])({_T}) less than ({_T})", lambda m: f"{m.group(2)}-{m.group(1)}"),
        (rf"(?<![\w§.])({_T}) more than ({_T})", lambda m: f"{m.group(2)}+{m.group(1)}"),
        (rf"(?<![\w§.])({_T}) (?:decreased|reduced|diminished) by ({_T})", lambda m: f"{m.group(1)}-{m.group(2)}"),
        (rf"(?<![\w§.])({_T}) (?:increased|added with|added to|plus) ({_T})", lambda m: f"{m.group(1)}+{m.group(2)}"),
        (rf"(?<![\w§.])({_T}) is subtracted from ({_T})", lambda m: f"{m.group(2)}-{m.group(1)}"),
        (rf"(?<![\w§.])({_T}) is added to ({_T})", lambda m: f"{m.group(2)}+{m.group(1)}"),
        (rf"(?<![\w§.])({_T}) minus ({_T})", lambda m: f"{m.group(1)}-{m.group(2)}"),
        (rf"\badd ({_T}) to ({_T})", lambda m: f"{m.group(2)}+{m.group(1)}"),
        (rf"\badd up ({_T}) to ({_T})", lambda m: f"{m.group(2)}+{m.group(1)}"),
        (rf"\badded to ({_T}) is", None),
    ]
    s = re.sub(r"(?<![\w.])(\d+)/(\d+)(?![\w.])", lambda m: new(f"({m.group(1)}/{m.group(2)})"), s)
    s = re.sub(r"\ba (§\d+)", r"\1", s)
    for _ in range(12):
        變 = False
        for pat, f in 規則:
            if f is None:
                continue
            m = re.search(pat, s)
            if m:
                s = s[:m.start()] + new("(" + f(m) + ")") + s[m.end():]
                變 = True
                break
        if not 變:
            break
    # 等號：... (is|equals|gives|is equal to|will get|the result is|result is|you will get) ...
    s = re.sub(r"\b(?:the )?result (?:is|as)\b|\byou will get\b|\bi will get\b|\bis equal to\b|\bequals?\b|\bgives?\b|\bis\b|\bgets?\b|\bwill be\b", "=", s)
    s = re.sub(r"\bthe result\b", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    if s.count("=") != 1:
        return None
    L, R = [t.strip() for t in s.split("=")]
    L, R = re.sub(r"^(?:if |when |then |and )+", "", L).strip(), R.strip()

    def 展(t):
        t = t.strip()
        if not t:
            return None
        for _ in range(20):
            t2 = re.sub(r"§(\d+)", lambda m:表[int(m.group(1))], t)
            if t2 == t:
                break
            t = t2
        return t
    L, R = 展(L), 展(R)
    if not L or not R:
        return None
    if not re.fullmatch(r"[0-9x+\-*/(). ]+", L) or not re.fullmatch(r"[0-9x+\-*/(). ]+", R):
        return None
    return L, R


def _解線性(L, R):
    def f(v):
        return eval(re.sub(r"(\d+(?:\.\d+)?)", r"Fraction('\1')", L), {"Fraction": Fraction, "x": v}) - \
            eval(re.sub(r"(\d+(?:\.\d+)?)", r"Fraction('\1')", R), {"Fraction": Fraction, "x": v})
    try:
        a, b = f(Fraction(0)), f(Fraction(1))
        c = f(Fraction(2))
        if c - b != b - a or b == a:       # 不是線性或沒有未知數
            return None
        return -a / (b - a)
    except Exception:
        return None


def 代數(q):
    if not _開("代數"):
        return None
    t = q.strip()
    if not re.search(r"(?i)\bnumbers?\b", t):
        return None
    句們 = [x.strip() for x in re.split(r"(?<=[.?!])\s+", t) if x.strip()]
    # 1) 單句等式＋「Find／What is the number」
    if len(句們) == 2 and re.fullmatch(r"(?i)(?:find|what is|what was|calculate) (?:the )?(?:number|unknown number)(?: in my mind)?\s*[.?]|(?i:what number do you think .*)|(?i:find the (?:unknown )?number in my mind\.)", 句們[1]) \
            or (len(句們) == 2 and re.fullmatch(r"(?i)(?:find|what is) the (?:unknown |mystery |certain )?number\s*[.?]", 句們[1])):
        答 = _代數句(句們[0])
        if 答 is not None:
            return 答
    # 2) 「Find the number」跟在同一句後面
    m = re.fullmatch(r"(?s)(.*?)[.,]\s*(?:find|what is) the (?:unknown )?number\.?\??", t, re.I)
    if m:
        答 = _代數句(m.group(1))
        if 答 is not None:
            return 答
    # 3) 兩數和／差
    m = re.fullmatch(rf"(?i)The (sum|difference) of two numbers is ({_NUM})\. (?:One of the numbers is|The (smaller|larger) number is) ({_NUM})\. What is the (other|larger|smaller) number\?", t)
    if m:
        st, S, 給, K, 問 = m.group(1).lower(), _F(m.group(2)), (m.group(3) or "").lower(), _F(m.group(4)), m.group(5).lower()
        if st == "sum" and 給 == "":
            return _ok(S - K, f"兩數和 {S}，一個是 {K} → 另一個 {S}−{K}", f"答：{S - K}")
        if st == "difference" and 給 in ("smaller", "larger"):
            if 給 == "smaller" and 問 in ("larger", "other"):
                return _ok(K + S, f"差 {S}，小的 {K} → 大的 {K}+{S}", f"答：{K + S}")
            if 給 == "larger" and 問 in ("smaller", "other"):
                return _ok(K - S, f"差 {S}，大的 {K} → 小的 {K}−{S}", f"答：{K - S}")
    # 4) 連續數
    m = re.fullmatch(rf"(?i)The sum of three consecutive (even |odd )?numbers is ({_NUM}|[a-z\- ]+)\. What is the (smallest|largest) of the three numbers ?\?", t)
    if m:
        s = m.group(2)
        S = _F(s) if re.fullmatch(_NUM, s) else _英數(s)
        if S is not None:
            步 = 2 if m.group(1) else 1
            n = (S - 3 * 步) / 3
            if n.denominator == 1:
                n0 = n
                if m.group(3).lower() == "largest":
                    n0 = n + 2 * 步
                return _ok(n0, f"三個連續{'偶／奇' if 步 == 2 else ''}數 n, n+{步}, n+{2 * 步}：和 {S} → n = {n}", f"答：{n0}")
    return None


def _英數(s):
    s = s.strip().lower()
    表 = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
    m = re.fullmatch(r"(one )?hundred(?: and)? ?(.*)", s)
    for k, v in list(表.items()) + [(k, v) for k, v in _詞數.items()]:
        pass
    p = re.split(r"[ \-]+", s)
    總 = 0
    for w in p:
        if w == "and":
            continue
        if w == "hundred":
            總 = (總 or 1) * 100
        elif w in 表:
            總 += 表[w]
        elif w in _詞數:
            總 += _詞數[w]
        else:
            return None
    return Fraction(總)


def _代數句(s):
    r = _代數式化(s)
    if not r:
        return None
    L, R = r
    x = _解線性(L, R)
    if x is None:
        return None
    d = x.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d != 1:         # 除不盡的小數（標答是四捨五入）不猜
        return None
    return _ok(x, f"短句：{s.strip()}", f"式：{L} = {R}（x＝這個數）", f"答：{x}")


# ───────────────────────── 比例 ─────────────────────────
def 比例(q):
    if not _開("比例"):
        return None
    t = q.strip()
    m = re.fullmatch(rf"(?is)Two numbers are in the ratio (\d+):(\d+)\. (?:Their sum is|The difference between the numbers is) ({_NUM})\. What is the (larger number|difference between the two numbers)\?", t)
    if m:
        p, qq, V = int(m.group(1)), int(m.group(2)), _F(m.group(3))
        if "sum" in t.split(".")[1].lower():
            u = V / (p + qq)
        else:
            u = V / abs(qq - p)
        if m.group(4) == "larger number":
            return _ok(u * max(p, qq), f"比 {p}:{qq}，一份 {u}", f"答：{u * max(p, qq)}")
        if "sum" in t.split(".")[1].lower():
            return _ok(u * abs(qq - p), f"比 {p}:{qq}，一份 {u}", f"答：{u * abs(qq - p)}")
    m = re.search(r"(?i)\bratio of (?:the )?(?:number of )?([a-z ]+?) to (?:the )?(?:number of )?([a-z ]+?) (?:in [a-z ]+ )?(?:is|are) (\d+):(\d+)", t)
    if m:
        X, Y, p, qq = m.group(1).strip().lower(), m.group(2).strip().lower(), int(m.group(3)), int(m.group(4))
        問 = re.search(r"(?i)find (?:the )?(?:number of )?([a-z ]+?)\s*[.?]\s*$", t)
        if not 問:
            return None
        目 = 問.group(1).strip().lower()
        數們 = re.findall(_NUM, re.sub(r"\d+:\d+", "", t))
        if len(數們) != 1:
            return None
        N = _F(數們[0])
        if 目 == Y or 目 + "s" == Y or 目 == Y + "s":
            return _ok(N * qq / p, f"比 {X}:{Y} = {p}:{qq}，{X} 是 {N} → {Y} = {N}×{qq}÷{p}", f"答：{N * qq / p}")
        if 目 == X or 目 + "s" == X or 目 == X + "s":
            return _ok(N * p / qq, f"比 {X}:{Y} = {p}:{qq}，{Y} 是 {N} → {X} = {N}×{p}÷{qq}", f"答：{N * p / qq}")
    return None


# ───────────────────────── 族 2：最大公因數 ─────────────────────────
def 最大公因數(q):
    if not _開("最大公因數"):
        return None
    t = q.strip()
    低 = t.lower()
    if not re.search(r"\b(greatest|maximum|largest) (?:number of|square tile|tile)", 低) and not re.search(r"what is the largest tile", 低):
        return None
    if not re.search(r"\b(same|identical|equal|each)\b", 低):
        return None
    if not re.search(r"left over|leftover|no [a-z ]*left|same (?:number|combination)|identical|each (?:row|box|basket|bouquet|kit|table|set|platter|backpack|office)|per row|in each", 低):
        return None
    if re.search(r"\b(least|smallest|minimum|fewest)\b", 低):
        return None
    if re.search(r"\d(?:st|nd|rd|th)\b", 低):      # 6th grade 之類的序數不是量
        t = re.sub(r"\d+(?:st|nd|rd|th)\b", "", t)
    數們 = re.findall(r"(?<![\d.,])\d[\d,]*(?:\.\d+)?(?![\d.])(?!\w)", t)
    if len(數們) < 2 or any(("." in x) for x in 數們):
        return None
    ns = [int(x.replace(",", "")) for x in 數們]
    if any(n < 2 for n in ns):
        return None
    g = 0
    for n in ns:
        g = math.gcd(g, n)
    # 「greatest number of teams possible, how many X will be on each team?」→ X 的總數 ÷ gcd
    mq = re.search(r"(?i)how many ([a-z]+) (?:will|would|are|can|does|do)?\s*(?:be )?(?:in|on) each\b", t)
    if mq:
        x = mq.group(1).lower().rstrip("s")
        命 = [int(n.replace(",", "")) for n, nn in re.findall(rf"(\d[\d,]*) ([a-z]+)", t) if nn.lower().rstrip("s") == x]
        if len(命) != 1:
            return None
        return _ok(Fraction(命[0], g), f"短句：最多份數＝gcd({', '.join(map(str, ns))}) = {g}", f"式：{x} 共 {命[0]} ÷ {g} 份", f"答：{Fraction(命[0], g)}")
    if re.search(r"(?i)\bhow many\b", t) and not re.search(r"(?i)greatest number of", t):
        return None
    return _ok(g, f"短句：把 {'、'.join(map(str, ns))} 平均分給最多的份數／每份最多的量 → 公因數最大者", f"式：gcd({', '.join(map(str, ns))}) = {g}", f"答：{g}")


# ───────────────────────── 族 3：面積／周長 ─────────────────────────
_PI = Fraction(314, 100)
_邊數 = {"triangle": 3, "square": 4, "pentagon": 5, "hexagon": 6, "hexagonal": 6, "octagon": 8, "octagonal": 8, "decagon": 10}


def _單位尾(s):
    return r"(?:\s+(?:inch|inches|feet|foot|feets|ft|meters?|m|yards?|yd|cm|centimeters?|miles?|mi|sq\.? (?:ft|yards|cm|m)|square (?:inches|feet|feets|meters?|centimeters?|yards?|miles?)))?"


_U = r"(?:\s*(?:inches|inch|feet|foot|feets|ft|meters|meter|m|yards|yard|yd|centimeters|centimeter|cm|miles|mile|mi))"
_SQ = r"(?:\s*(?:square|sq\.?)\s*(?:inches|inch|feet|foot|feets|ft|meters|meter|m|yards|yard|yd|centimeters|centimeter|cm|miles|mile|mi))"


def 面積周長(q):
    if not _開("面積周長"):
        return None
    t = q.strip().replace("Sq.", "sq.")
    低 = t.lower()
    if not re.search(r"\b(area|perimeter|distance around|circumference|rectangle|rectangular|square|circle|triangle|parallelogram|octagon|hexagon|pentagon)\b", 低):
        return None
    if re.search(r"\b(?:tiles?|border|pond|ratio|percent|%|times|twice|double|doubling|rate|per|minutes|cost|charges?|\$)\b|\$", 低) and "square tile" not in 低:
        return None
    if re.search(r"\bsquare (?:tile|piece|paper|sheet)s?\b.*\b(cut|tore|enlarge)|\bcut\b|\bborder\b|\bsections?\b|\bfence\b|\bfencing\b|\blay\b|\bsod\b|\bcover the floor|\bhow many\b", 低):
        return None
    # 形狀
    形 = None
    形低 = re.sub(r"\b(?:square|sq\.?) (?:inches|inch|feet|foot|feets|ft|meters|meter|yards|yard|miles|mile|centimeters|centimeter|cm|units)\b", "", 低)
    if re.search(r"\b(?:circle|circular|round|diameter|radius|circumference)\b", 形低):
        形 = "circle"
    elif re.search(r"\b(equilateral triangle|regular (?:pentagon|hexagon|octagon)|hexagonal|octagonal)\b|\bsquare\b", 形低) and not re.search(r"\brectang", 形低):
        形 = "regular"
    elif re.search(r"\btriangle\b", 低):
        形 = "triangle"
    elif re.search(r"\bparallelogram\b", 低):
        形 = "para"
    else:
        形 = "rect"
    # 角色
    已 = {}
    吃 = []          # 被吃掉的數字區間

    def 取(名, pat, 轉=lambda x: x):
        for m in re.finditer(pat, t, re.I):
            已.setdefault(名, 轉(_F(m.group(1))))
            吃.append(m.span(1))
    num = r"(" + _NUM + r")"
    取("A", num + _SQ)
    取("A", r"\barea (?:of|is|was) (?:about )?(?:a |an )?(?:total )?(?:of )?" + num)
    取("A", r"\bis of area " + num)
    取("A", r"\barea of size " + num)
    取("A", r"\bsize " + num + _SQ)
    取("P", r"\bperimeter (?:of|is|was) (?:about )?(?:a |an )?(?:total )?(?:of )?" + num)
    取("P", r"\bdistance around [a-z ]+? (?:is|was) " + num)
    取("P", r"\btotal perimeter of the [a-z ]+? is " + num)
    取("C", r"\bcircumference of " + num)
    取("d", r"\bdiameter of " + num)
    取("r", r"\bradius of " + num)
    取("W", num + _U + r"?\s+(?:wide|in width)\b")
    取("W", r"\bwidth (?:of|was|is) " + num)
    取("W", r"\bwidth of " + num)
    取("W", r"\b(?:was|is|be) " + num + _U + r"? width\b")
    取("L", num + _U + r"?\s+(?:long|tall|in length|high)\b")
    取("L", r"\blength (?:of|was|is) " + num)
    取("L", r"\bheight (?:of|is|was) " + num)
    取("L", r"\bbase (?:of the [a-z ]+? )?(?:is|was) " + num)
    取("s", r"\b(?:each )?sides?(?: that| which| of the [a-z ]+?)?(?: (?:measure|measures|are|is|was|were))? " + num)
    取("s", r"\bsides? measure " + num)
    取("s", r"\beach side of [a-z ]+? (?:is|was) " + num)
    取("s", num + _U + r"? (?:on|for) each side")
    取("s", num + _U + r" each\b")
    取("s", r"\bmeasure " + num + _U + r" each")
    m = re.search(num + _U + r"? by " + num + _U + r"?", t)
    if m and 形 == "rect":
        已.setdefault("L", _F(m.group(1)))
        已.setdefault("W", _F(m.group(2)))
        吃.extend([m.span(1), m.span(2)])
    # 長方形「measures N by M」之類在上面；若有「N inch」單位數字漏吃 → 不答
    所有 = [m.span() for m in re.finditer(r"(?<![\w.,])\d[\d,]*(?:\.\d+)?(?![\w])", t)]
    for sp in 所有:
        if not any(a <= sp[0] and sp[1] <= b for a, b in 吃):
            # 允許吃到「N sq.」形（span 內已含）；其餘＝沒被吃
            return None
    # 問什麼
    問 = None
    if re.search(r"(?i)\bwhat is (?:the |its |their )?(?:[a-z']+(?: [a-z']+)?'s |of the [a-z ]+'s )?(?:total )?area\b|\bwhat is the area\b|\bwhat will the area\b|\barea\?|(?:'s|its) area\?", t):
        問 = "A"
    if re.search(r"(?i)perimeter\s*\?|find the perimeter|what is (?:the |its )?[a-z' ]*perimeter|\bperimeter of the [a-z ]+\?", t):
        問 = "P" if 問 is None else "?"
    if re.search(r"(?i)\bhow (?:long|far) (?:is|was) (?:the |each |it\b)|\bhow (?:long|tall) is (?:it|each side)|\bwhat is the length\b|\bfind the length of each side|\bfind the (?:length|measure) of (?:each|the) side|\bmeasure of each side|\blength of the woods|\bfind the height\b|\bwhat is the height\b|find its height|\bhow tall\b|\bhow long was it\b|\bhow long\b|find the required length", t) and 問 is None:
        問 = "L"
    if re.search(r"(?i)\bhow wide\b|\bwhat is the width\b|find the (?:required )?width\b|find the width of", t) and 問 is None:
        問 = "W"
    if re.search(r"(?i)\bwhat is the circle's diameter\b|\bdiameter\?", t) and 問 is None:
        問 = "d"
    if 問 is None or 問 == "?":
        return None
    v = _幾何(形, 已, 問, 低)
    if v is None:
        return None
    名 = {"rect": "長方形", "regular": "正多邊形（邊相等）", "circle": "圓", "triangle": "三角形", "para": "平行四邊形"}[形]
    return _ok(v, f"短句：{名}，已知 " + "、".join(f"{k}={x}" for k, x in 已.items()) + f"；問 {問}", f"答：{v}")


def _幾何(形, 已, 問, 低):
    A, P, L, W, s = 已.get("A"), 已.get("P"), 已.get("L"), 已.get("W"), 已.get("s")
    if 形 == "circle":
        r = 已.get("r")
        d = 已.get("d")
        C = 已.get("C")
        if r is None and d is not None:
            r = d / 2
        if r is None and C is not None:
            r = C / (2 * _PI)
        if r is None:
            return None
        if 問 == "A":
            return _PI * r * r
        if 問 == "d":
            return 2 * r
        return None
    if 形 == "regular":
        n = 4
        for k, v in _邊數.items():
            if re.search(r"\b" + k, 低) and k != "square":
                n = v
        if s is None and P is not None:
            s = P / n
        if s is None and A is not None and n == 4:
            r = _開方(A)
            if r is None:
                return None
            s = r
        if s is None:
            return None
        if 問 == "P":
            return n * s
        if 問 == "A" and n == 4:
            return s * s
        if 問 == "L":
            return s
        return None
    if 形 == "triangle" or 形 == "para":
        if 問 == "L" and A is not None and L is not None:
            return (2 * A / L) if 形 == "triangle" else A / L
        if 問 == "A" and L is not None and W is not None:
            return (L * W / 2) if 形 == "triangle" else L * W
        return None
    # rect
    if s is not None and L is None and W is None:
        return None
    if 問 == "A":
        if L is not None and W is not None:
            return L * W
        if P is not None and L is not None:
            return L * (P / 2 - L)
        if P is not None and W is not None:
            return W * (P / 2 - W)
        return None
    if 問 == "P":
        if L is not None and W is not None:
            return 2 * (L + W)
        if A is not None and L is not None:
            return 2 * (L + A / L)
        if A is not None and W is not None:
            return 2 * (W + A / W)
        return None
    if 問 == "L":      # 長／高／另一邊：已知寬（或另一個）
        if W is not None and A is not None:
            return A / W
        if W is not None and P is not None:
            return P / 2 - W
        if L is None and W is None:
            return None
        return None
    if 問 == "W":
        if L is not None and A is not None:
            return A / L
        if L is not None and P is not None:
            return P / 2 - L
        return None
    return None


def _開方(a):
    n = a.numerator
    d = a.denominator
    rn, rd = math.isqrt(n), math.isqrt(d)
    if rn * rn == n and rd * rd == d:
        return Fraction(rn, rd)
    return None


# ───────────────────────── 族 6：成堆列量句 ─────────────────────────
def 成堆列量(q):
    if not _開("成堆列量"):
        return None
    t = q.strip()
    m = re.search(rf"(?i)\b(?:had|has|have|made|put|bought) (\d+) (piles?|stacks?|rows?|groups?) of [a-z]+(?: and (\d+) \2 of [a-z]+)+", t)
    if not m:
        return None
    總堆 = sum(int(x) for x in re.findall(r"(\d+) (?:piles?|stacks?|rows?|groups?) of", t))
    mm = re.search(rf"(?i)\bif each (?:pile|stack|row|group) (?:had|has|have|contains?|contained) ({_NUM}) [a-z]+(?: [a-z]+)? in (?:it|them)?, how many [a-z ]+ (?:did|does|do) (?:he|she|they|[A-Z][a-z]+) (?:have )?(?:in )?(?:total|altogether)\?|\bif each (?:pile|stack|row|group) (?:had|has|have|contains?|contained) ({_NUM}) [a-z]+ in it, how many [a-z]+ did (?:he|she|they|[A-Z][a-z]+) have total\?", t)
    if not mm:
        return None
    K = _F(mm.group(1) or mm.group(2))
    if len(re.findall(_NUM, t)) != len(re.findall(r"(\d+) (?:piles?|stacks?|rows?|groups?) of", t)) + 1:
        return None
    return _ok(總堆 * K, f"短句：共 {總堆} 堆，每堆 {K}", f"式：{總堆}×{K}", f"答：{總堆 * K}")


族們 = (("代數", 代數), ("比例", 比例), ("最大公因數", 最大公因數), ("面積周長", 面積周長), ("成堆列量", 成堆列量))


def 試(q):
    """英文讀解.解 原本拒答時呼叫：回 (族名, 結果) 或 None。"""
    for 名, f in 族們:
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return 名, r
    return None
