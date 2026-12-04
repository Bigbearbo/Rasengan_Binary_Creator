# -*- coding: utf-8 -*-
r"""A1 第三十三任【新增】：接在 A1三十二 之後，只在英文讀解（含 A1二九～三十二）都拒答時才試；原本會答的路徑一行不動。
每族吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None。

做法（使用者 12-03 10:18「每一族是一行『英文說法 → 標準動作』」）：
  說法表放 英文階梯\說法表.jsonl 的 "線": "A1" 行（A1 第三十四任合併；格式：族／線／類／說法／動作／例，另加「改寫」欄＝標準英文說法）；
  常識列（eat＝meal、parents＝2）在 常識\常識預設.json 的 詞常識。
  本檔只做三件事：①照表把英文說法換成主程式已經會讀的標準說法，再交回 英文讀解.解 重讀；
  ②把一題拆成子問句（某人有多少 X）交回 英文讀解.解 各自讀（不重寫讀帳）；③在子答案上做標準動作（差、缺口、乘積鏈）。

族（開關：--不要A1三十三X；全部：--不要A1三十三樣板）
  說法改寫：表裡 類＝改寫 的行（例：S has half as many X as T, plus N → S has N more X than half the number of X T has）。
  需求缺口：S needs N X (for …). ＋ How many more X does S need? → 目標量 N 入帳（不是持有），所求＝N − 持有(S)；持有用子問句讀。
           缺口 < 0 → 不答。（Codex 12-03 10:39 快驗缺口 2）
  式差問：How many more X does S have than <倍數> (the number of X T has｜of T's X)? → 所求＝持有(S) − 倍數×持有(T)（Codex 缺口 3）。
           問句沒有 than → 不收（省略比較對象維持拒答）。
"""
import json
import os
import re
import sys
from fractions import Fraction

# 螺旋宣告：宣告\A1三十三_說法表與子問句.json

HERE = os.path.dirname(os.path.abspath(__file__))
表檔 = os.path.join(HERE, "英文階梯", "說法表.jsonl")     # A1 第三十四任：兩份說法表合併成一份，A1 的行標 "線": "A1"

_NUMW = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
         "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "hundred": 100}
_NUM = r"(?:\d+(?:,\d{3})*(?:\.\d+)?|" + "|".join(_NUMW) + r")"
_倍 = {"half": Fraction(1, 2), "twice": Fraction(2), "double": Fraction(2), "triple": Fraction(3), "a third": Fraction(1, 3),
      "one third": Fraction(1, 3), "a quarter": Fraction(1, 4), "one quarter": Fraction(1, 4), "three times": Fraction(3),
      "four times": Fraction(4), "two times": Fraction(2), "five times": Fraction(5)}
_KRX = r"(?:" + "|".join(sorted(_倍, key=len, reverse=True)) + r"|\d+ times)"
# 說法表的佔位
_槽 = {"S": r"(?P<S>[A-Z][a-z]+)", "T": r"(?P<T>[A-Z][a-z]+)", "N": rf"(?P<N>{_NUM})", "X": r"(?P<X>[a-z]+(?: [a-z]+)?)",
      "K": rf"(?P<K>{_KRX})", "V": r"(?P<V>has|have|had)"}


def _值(s):
    s = s.lower().replace(",", "")
    return Fraction(_NUMW[s]) if s in _NUMW else Fraction(s)


def _k(s):
    s = s.lower()
    if s in _倍:
        return _倍[s]
    m = re.fullmatch(r"(\d+) times", s)
    return Fraction(int(m.group(1))) if m else None


def _開(x):
    return "--不要A1三十三樣板" not in sys.argv and f"--不要A1三十三{x}" not in sys.argv


def _ok(v, 過程):
    return {"status": "ok", "路由": "英文讀解", "value": v, "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}


_深 = [0]


def _問(q):
    """子問句交回主程式（英文讀解.解）；本檔族不再巢狀進入（深度 1）。"""
    import 英文讀解 as ER
    _深[0] += 1
    try:
        r = ER.解(q)
    finally:
        _深[0] -= 1
    return r


def _句們(q):
    return [s for s in re.split(r"(?<=[.?!])\s+", q.strip()) if s]


# ───────────────────── 說法表（資料）─────────────────────
def 載表():
    """只取 線＝A1 的行（讀英文線的行是 regex 說法，由 英文讀解._說表 讀）。讀一次就快取。"""
    if not hasattr(載表, "快"):
        out = []
        if os.path.exists(表檔):
            for l in open(表檔, encoding="utf-8"):
                if l.strip():
                    d = json.loads(l)
                    if d.get("線") == "A1":
                        out.append(d)
        載表.快 = out
    return 載表.快


def _式(說法):
    rx = re.escape(說法)
    for k, v in _槽.items():
        rx = rx.replace(re.escape("{" + k + "}"), v)
    return rx


def _改寫(q):
    """表裡 類＝改寫：句子整句對上「說法」→ 換成「改寫」（主程式會讀的標準說法）。回 (新題, 說明們)。"""
    if not _開("說法改寫"):
        return q, []
    句 = _句們(q)
    改 = []
    for row in 載表():
        if row.get("類") != "改寫":
            continue
        rx = _式(row["說法"])
        for i, s in enumerate(句):
            m = re.fullmatch(rx, s, flags=0)
            if m:
                新 = row["改寫"].format(**m.groupdict())
                句[i] = 新
                改.append(f"說法表〔{row['族']}〕：{s} → {新}（動作 {row['動作']}）")
    return (" ".join(句) if 改 else q), 改


def 說法改寫(q):
    """改寫後整題交回主程式重讀。"""
    q2, 改 = _改寫(q)
    if not 改:
        return None
    r = _問(q2)
    if r.get("status") != "ok":
        return None
    return dict(r, 過程=改 + list(r.get("過程", [])))


# ───────────────────── 需求缺口 ─────────────────────
_需句 = re.compile(rf"^(?P<S>[A-Z][a-z]+) (?:needs|requires) (?P<N>{_NUM}) (?P<X>[a-z]+(?: [a-z]+)?)(?: (?:for|to) [^.]*)?\.$")
_需問 = re.compile(r"^How many more (?P<X>[a-z]+(?: [a-z]+)?) does (?P<S>[A-Z][a-z]+) (?:still )?need(?: (?:for|to) [^?]*)?\?$")


def 需求缺口(q):
    if not _開("需求缺口"):
        return None
    句 = _句們(q)
    if len(句) < 3:
        return None
    m問 = _需問.match(句[-1])
    if not m問:
        return None
    需 = [(i, _需句.match(s)) for i, s in enumerate(句[:-1]) if _需句.match(s)]
    if len(需) != 1:
        return None
    i, m = 需[0]
    S, X = m問.group("S"), m問.group("X")
    if m.group("S") != S or m.group("X") != X:
        return None
    N = _值(m.group("N"))
    前 = [s for j, s in enumerate(句[:-1]) if j != i]
    子 = " ".join(前 + [f"How many {X} does {S} have?"])
    r = _問(子)
    if r.get("status") != "ok":
        return None
    有 = Fraction(r["value"])
    if 有 > N:
        return None
    return _ok(N - 有, [f"短句：目標(需要)：{S} 需要 {X} = {N}（目標量，不是持有）",
                       f"子問句：How many {X} does {S} have? → 持有 = {有}"] +
               ["    " + x for x in r.get("過程", [])] +
               [f"所求解析：還差 = 目標 − 持有 = {N} − {有}"])


# ───────────────────── 式差問 ─────────────────────
_式差問 = re.compile(rf"^How many (?P<d>more|fewer|less) (?P<X>[a-z]+(?: [a-z]+)?) does (?P<S>[A-Z][a-z]+) have than (?P<K>{_KRX}) "
                  rf"(?:the (?:number|amount) of (?P<X2>[a-z]+(?: [a-z]+)?) (?P<T>[A-Z][a-z]+) has|of (?P<T2>[A-Z][a-z]+)'s (?P<X3>[a-z]+(?: [a-z]+)?)|"
                  rf"(?:what|as many as) (?P<T3>[A-Z][a-z]+) has)\?$")


def 式差問(q):
    if not _開("式差問"):
        return None
    句 = _句們(q)
    if len(句) < 2:
        return None
    m = _式差問.match(句[-1])
    if not m:
        return None
    X, S = m.group("X"), m.group("S")
    T = m.group("T") or m.group("T2") or m.group("T3")
    X2 = m.group("X2") or m.group("X3") or X
    if X2 != X or T == S:
        return None
    k = _k(m.group("K"))
    if k is None:
        return None
    前 = 句[:-1]
    rs, rt = _問(" ".join(前 + [f"How many {X} does {S} have?"])), _問(" ".join(前 + [f"How many {X} does {T} have?"]))
    if rs.get("status") != "ok" or rt.get("status") != "ok":
        return None
    a, b = Fraction(rs["value"]), Fraction(rt["value"])
    v = a - k * b if m.group("d") == "more" else k * b - a
    if v < 0:
        return None
    return _ok(v, [f"子問句：{S} 的 {X} = {a}", f"子問句：{T} 的 {X} = {b}",
                   f"所求解析：{m.group('d')} … than {m.group('K')} of {T} → " +
                   (f"{a} − {k}×{b}" if m.group("d") == "more" else f"{k}×{b} − {a}")])


# ───────────────────── 乘積鏈（乘積型總量）─────────────────────
# 每個字面數讀成「值＋量綱」（分子／分母單位）；所求單位從問句來；單位換算查 單位\模組.convert（題外常識，可選用）；
# 找「每個字面數恰用一次（指數 ±1）、乘起來量綱＝所求單位」的鏈，所有鏈答案相同才答。
# each／they each／each person 的「每人」是可選的分母（每人每餐 vs 每餐），兩種都試，答案要唯一。
_詞數 = dict(_NUMW, **{"thirteen": 13, "fourteen": 14, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
                     "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90, "zero": 0})
_數RX = r"(?:\$?\d+(?:,\d{3})*(?:\.\d+)?|\b(?:" + "|".join(_詞數) + r")\b)"
_前綴 = {"k": 1000, "kilo": 1000}           # SI 前綴（常識）：kw/h、kwh＝1000 watt-hour


def _單位(w):
    w = w.lower().strip().rstrip(".,")
    if w in ("$", "dollar", "dollars", "money", "usd"):
        return "usd"
    if w in ("cent", "cents", "¢"):
        return "cent"
    if re.fullmatch(r"(?:kw/h|kwh|kw-h|kilowatt[- ]hours?|kilowatts? per hour)", w):
        return "kwh"
    if re.fullmatch(r"watts?(?:[- ]hours?)?", w):
        return "wh"
    路 = os.path.join(HERE, "單位")
    sys.path[:] = [路, *(p for p in sys.path if p != 路)]
    import 表 as _T
    return _T.singular(w)


def _數值(s):
    s = s.lower().replace("$", "").replace(",", "")
    return Fraction(_詞數[s]) if s in _詞數 else Fraction(s)


def _常識(鍵):
    """A1 第三十四任：常識列搬到 常識\\常識預設.json 的 詞常識（說法表只放說法）。"""
    try:
        from 常識 import 常識預設 as D
        return D.詞常識(鍵)
    except Exception:
        return None


# 讀量的說法（資料化：每條＝英文說法 → 量綱）；{N} 數、{X}{U}{Y} 名詞。順序重要：先長後短；吃掉的片段換成 ◇ 不再讀。
_量說法 = [
    # A building has four floors with ten rooms each → floor=4；room/floor=10
    (rf"(?P<N>{_數RX}) (?P<X>[a-z]+) with (?P<M>{_數RX}) (?P<Y>[a-z]+) each", "有N個X各M個Y"),
    # Every time she goes to the coffee shop, she orders 3 cups of coffee → cup/time
    (rf"every time [^,.]+, (?:he|she|they|[A-Z][a-z]+) [a-z]+ (?P<N>{_數RX}) (?P<X>[a-z]+)(?: of [a-z]+)?", "每次"),
    # Each pack has 7 cards (inside)／Each page can hold 10 cards → card/pack
    (rf"\beach (?P<Y>[a-z]+) (?:can )?(?:has|have|holds?|contains?|fits?) (?P<N>{_數RX}) (?P<X>[a-z]+)", "每容器"),
    # He buys 60 packs of baseball cards → pack=60（只收句首主詞＋買／有＋數＋物）
    (rf"(?:^|(?<=\. ))(?:he|she|they|[A-Z][a-z]+) (?:buys|bought|has|had|owns|gets|got) (?P<N>{_數RX}) (?P<X>[a-z]+)(?: of [a-z]+(?: [a-z]+)?)?(?=[.,])", "個數"),
    # it takes her 6 hours to clean one room → hour/room
    (rf"takes? (?:[a-z]+ )?(?P<N>{_數RX}) (?P<U>minutes?|hours?|days?|seconds?) to [a-z]+ (?:one|a|an|each) (?P<Y>[a-z]+)", "每Y費時"),
    # uses 125 watts of electricity per hour → wh/hour
    (rf"(?P<N>{_數RX}) (?P<X>watts?) (?:of (?:electricity|power) )?(?:per|an|a|each) (?P<U>hour)", "瓦時率"),
    # cost 14 cents per kw/h ／ earns $15 per hour (of work)
    (rf"(?P<N>{_數RX}) ?(?P<X>cents?|dollars?)? (?:per|a|an|each|every) (?P<U>kw/h|kwh|kilowatt[- ]hour|[a-z]+)", "率"),
    # eat 3 times a day → meal/day（eat 的事件名＝meal：常識）
    (rf"(?P<V>[a-z]+) (?P<N>{_數RX}) times (?:a|an|per|each|every) (?P<U>[a-z]+)", "次率"),
    # runs it for 4 hours a day → hour/day（上面 率 已吃）；for the 4 days／for a week → 時段
    (rf"for (?:the |a total of )?(?P<N>{_數RX}) (?P<U>minutes?|hours?|days?|weeks?|months?|years?)\b(?! (?:a|an|per|each|every) )", "時段"),
    (rf"for (?P<A>a|an|one) (?P<U>minute|hour|day|week|month|year)\b", "時段一"),
]


def _除人(c):
    """量綱再除一個 person（每人）；Counter 相加會丟負數，用指定。"""
    d = c.copy()
    d["person"] = d.get("person", 0) - 1
    return d


def _讀量們(全):
    """回 (量們, 剩字)。量＝{"名","值","alts":[Counter…],"可選":bool}"""
    import collections
    s = 全
    out = []
    每人 = bool(re.search(r"\b(?:they each|each person|each guest|per person|each of them)\b", 全, flags=re.I))
    for rx, 類 in _量說法:
        while True:
            m = re.search(rx, s, flags=re.I)
            if not m:
                break
            g = m.groupdict()
            if 類 == "每次":
                X = _單位(g["X"])
                out.append({"名": f"{X}/time={g['N']}", "值": _數值(g["N"]), "alts": [collections.Counter({X: 1, "time": -1})]})
            elif 類 == "每容器":
                X, Y = _單位(g["X"]), _單位(g["Y"])
                out.append({"名": f"{X}/{Y}={g['N']}", "值": _數值(g["N"]), "alts": [collections.Counter({X: 1, Y: -1})]})
            elif 類 == "個數":
                X = _單位(g["X"])
                out.append({"名": f"{X}={g['N']}", "值": _數值(g["N"]), "alts": [collections.Counter({X: 1})]})
            elif 類 == "有N個X各M個Y":
                X, Y = _單位(g["X"]), _單位(g["Y"])
                out.append({"名": f"{X}={g['N']}", "值": _數值(g["N"]), "alts": [collections.Counter({X: 1})]})
                out.append({"名": f"{Y}/{X}={g['M']}", "值": _數值(g["M"]), "alts": [collections.Counter({Y: 1, X: -1})]})
            elif 類 == "每Y費時":
                U, Y = _單位(g["U"]), _單位(g["Y"])
                out.append({"名": f"{U}/{Y}={g['N']}", "值": _數值(g["N"]), "alts": [collections.Counter({U: 1, Y: -1})]})
            elif 類 == "瓦時率":
                out.append({"名": f"wh/hour={g['N']}", "值": _數值(g["N"]), "alts": [collections.Counter({"wh": 1, "hour": -1})]})
            elif 類 == "率":
                n = g["N"]
                if g.get("X"):
                    X = _單位(g["X"])
                elif n.startswith("$"):
                    X = "usd"
                else:
                    # 「N 物 per U」的物在數字前面讀不到：看數字後面那個名詞（例 2 plates per meal 已被下面處理）
                    return None
                U = _單位(g["U"])
                if U in ("person", "people"):
                    U = "person"
                c = collections.Counter({X: 1, U: -1})
                out.append({"名": f"{X}/{U}={n}", "值": _數值(n), "alts": [c]})
            elif 類 == "次率":
                事 = _常識("事件名:" + g["V"].lower()) or {"值": "time"}     # 沒有事件名常識 → 「次」（配 every time …）
                U = _單位(g["U"])
                c = collections.Counter({事["值"]: 1, U: -1})
                alts = [c] + ([_除人(c)] if 每人 else [])
                out.append({"名": f"{事['值']}/{U}={g['N']}", "值": _數值(g["N"]), "alts": alts})
            elif 類 == "時段":
                U = _單位(g["U"])
                out.append({"名": f"{U}={g['N']}", "值": _數值(g["N"]), "alts": [collections.Counter({U: 1})]})
            elif 類 == "時段一":
                U = _單位(g["U"])
                out.append({"名": f"{U}=1", "值": Fraction(1), "alts": [collections.Counter({U: 1})], "可選": True})
            s = s[:m.start()] + " ◇ " + s[m.end():]
    return out, s


def _物率(s, 每人):
    """「N 物 per U」（2 plates per meal）：數字後面就是物名 → 物/U；每人 → 可選再除 person。"""
    import collections
    out = []
    while True:
        m = re.search(rf"(?P<N>{_數RX}) (?P<X>[a-z]+) (?:per|a|an|each|every) (?P<U>[a-z]+)", s, flags=re.I)
        if not m:
            break
        X, U = _單位(m.group("X")), _單位(m.group("U"))
        c = collections.Counter({X: 1, U: -1})
        out.append({"名": f"{X}/{U}={m.group('N')}", "值": _數值(m.group("N")),
                    "alts": [c] + ([_除人(c)] if 每人 and U != "person" else [])})
        s = s[:m.start()] + " ◇ " + s[m.end():]
    return out, s


_人數式 = re.compile(r"\b(?P<S>[A-Z][a-z]+) invites (?P<L>[^.]*?) (?:to|over to|for) ")


def _人數(全, s):
    """S invites his parents and 3 siblings … ＋ 問句 S and his guests → 人數＝1＋各項（parents＝2：常識）。"""
    import collections
    m = _人數式.search(s)
    if not m:
        return None, s
    if not re.search(rf"\b{m.group('S')} and (?:his|her|their) guests\b", 全):
        return None, s
    n = 1
    名 = [m.group("S")]
    for 項 in re.split(r",? and |, ", m.group("L")):
        項 = 項.strip()
        mm = re.fullmatch(rf"(?:his |her )?(?P<N>{_數RX})? ?(?P<W>[a-z]+)", 項)
        if not mm:
            return False, s
        if mm.group("N"):
            n += _數值(mm.group("N"))
            名.append(項)
        else:
            row = _常識("人數:" + mm.group("W"))
            if not row:
                return False, s
            n += row["值"]
            名.append(f"{項}（常識：{row['值']}）")
    q = {"名": f"person={n}（{'＋'.join(名)}）", "值": Fraction(n), "alts": [collections.Counter({"person": 1})]}
    s = s[:m.start()] + " ◇ " + s[m.end():]
    s = re.sub(rf"\b{m.group('S')} and (?:his|her|their) guests\b", "◇", s)
    return q, s


_所求RX = [
    (r"\bhow many (?P<X>[a-z]+)", None),
    (r"\b(?:calculate|find|what is|what's) the total (?:amount of money|cost|earnings)\b", "usd"),
    (r"\bhow much money\b", "usd"),
]
_排除 = re.compile(r"\b(?:more|less|fewer|left|remain\w*|than|average|differen\w*|percent|half|twice|each other|after|before|now|already|still|change)\b|%", re.I)


def 乘積鏈(q):
    if not _開("乘積鏈"):
        return None
    import collections
    import itertools
    句 = _句們(q)
    if len(句) < 2:
        return None
    問 = 句[-1]
    if not (問.endswith("?") or re.search(r"(?i)\b(?:calculate|find|determine)\b", 問)):
        return None
    if _排除.search(問):
        return None
    目 = None
    for rx, u in _所求RX:
        m = re.search(rx, 問, flags=re.I)
        if m:
            目 = u or _單位(m.group("X"))
            break
    if not 目:
        return None
    全 = " ".join(句)
    人, s = _人數(全, 全)
    if 人 is False:
        return None
    r = _讀量們(s)
    if r is None:
        return None
    量, s = r
    每人 = bool(re.search(r"\b(?:they each|each person|each guest|per person|each of them)\b", 全, flags=re.I))
    物, s = _物率(s, 每人)
    量 = ([人] if 人 else []) + 量 + 物
    # 每個字面數都要被吃掉（剩字裡不准再有數）
    if re.search(_數RX, s, flags=re.I):
        return None
    mp = re.search(r"\b(?:per|a|each|every) (?P<U>minute|hour|day|week|month|year)\?$", 問)
    必 = [x for x in 量 if not x.get("可選")]
    if len(必) < (2 if mp else 3):
        return None
    單位們 = {u for x in 量 for c in x["alts"] for u in c} | {目}
    # 換算（常識，可選）：單位\模組.convert；SI 前綴 kwh＝1000 wh
    換 = []
    _單位路 = os.path.join(HERE, "單位")
    if _單位路 not in sys.path:          # 每題都 insert 會讓 sys.path 一直變長（A1 第四十六任回報；讀英文三十一 去重）
        sys.path.insert(0, _單位路)
    import 模組 as _UM
    ctx = _UM.UnitContext()
    for a, b in itertools.permutations(sorted(單位們), 2):
        try:
            f = Fraction(_UM.convert(1, a, b, ctx)["value"])
        except Exception:
            continue
        if f > 1:
            換.append({"名": f"1 {a}={f} {b}", "值": f, "alts": [collections.Counter({b: 1, a: -1})], "可選": True})
    if "kwh" in 單位們 and "wh" in 單位們:
        換.append({"名": "1 kwh=1000 wh（SI 前綴 k）", "值": Fraction(_前綴["k"]), "alts": [collections.Counter({"wh": 1, "kwh": -1})], "可選": True})
    可 = [x for x in 量 if x.get("可選")] + 換
    目綱 = collections.Counter({目: 1})
    if mp:
        目綱[_單位(mp.group("U"))] = -1
    解們 = {}
    for 子 in range(len(可) + 1):
        for 選 in itertools.combinations(可, 子):
            用 = 必 + list(選)
            for 取 in itertools.product(*[range(len(x["alts"])) for x in 用]):
                for 號 in itertools.product((1, -1), repeat=len(用)):
                    d = collections.Counter()
                    v = Fraction(1)
                    for x, a, e in zip(用, 取, 號):
                        for u, k in x["alts"][a].items():
                            d[u] += k * e
                        v = v * x["值"] if e > 0 else v / x["值"]
                    if {u: k for u, k in d.items() if k} == dict(目綱):
                        解們.setdefault(v, (用, 取, 號))
        if 解們:
            break          # 用最少的可選換算就成鏈 → 停
    if len(解們) != 1:
        return None
    v, (用, 取, 號) = next(iter(解們.items()))
    if v <= 0:
        return None
    步 = [f"短句：{x['名']}" for x in 量]
    鏈 = " × ".join((f"{x['值']}" if e > 0 else f"(1/{x['值']})") + f"〔{x['名']}〕" for x, e in zip(用, 號))
    步 += [f"所求：{'/'.join(u for u in 目綱)}（問句）", f"乘積鏈（量綱約到所求）：{鏈}"]
    if v.denominator != 1:
        if re.search(r"\bneed\b", 問) and 目 not in ("usd", "cent", "hour", "minute", "day", "week", "mile", "pound", "gallon"):
            步.append(f"【進位】{v} 份不夠 → 要 {-(-v.numerator // v.denominator)}")
            v = Fraction(-(-v.numerator // v.denominator))
        else:
            return None
    return _ok(v, 步)


# ───────────────────── 年齡時間軸（接 A1三十一 年齡差的 _齡／_讀齡子句／_時移）─────────────────────
# 使用者 09:55「年齡題用模擬時間點」：時間點 now 每人 age_人；推 t 年每人都 +t。本族只補 A1三十一 沒收的三種說法＋祈使所求：
#   A is N years less／more than K the age of B（＝K×B ∓ N）；The sum of the ages of A, B and C in M years is N（Σ(age+M)＝N）；
#   A's age is N；所求 calculate／find／what is A's age (M years from now／in M years／M years ago)。
def 年齡時間軸(q):
    if not _開("年齡時間軸"):
        return None
    import 英文樣板_A1三十一 as A31
    if not re.search(r"(?i)\b(?:age|ages|old)\b", q):
        return None
    s = A31._句們(q)
    if len(s) < 2:
        return None
    # 問句前段的條件：If C, calculate … → C 當一句事實
    mc = re.fullmatch(r"(?i:if) (?P<C>.+?),\s*(?P<Q>(?i:then )?(?i:calculate|find|determine|what is|what will be|what was)\b.+)", s[-1])
    if mc:
        s = s[:-1] + [mc.group("C") + ".", mc.group("Q")]
    A = A31._齡()
    sp = A.sp
    D = A31._數字
    人 = r"((?:(?:[Hh]is|[Hh]er|[Tt]heir) [a-z]+ )?[A-Z][a-z]+|[Hh]e|[Ss]he)"
    用數 = 0
    新說 = []
    for st in s[:-1]:
        st = re.sub(r"(?i)^(?:if|and|currently,?|now,?)\s+", "", st.rstrip(".").strip())
        st = re.sub(r"(?i)^(?:currently|now),?\s+", "", st)
        # The sum of the ages of A, B and C in M years is N
        m = re.fullmatch(rf"(?i:the sum of (?:the )?(?:their )?ages)(?: of (?P<L>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+))?(?: (?P<w>in (?P<m>{D}) years?|(?P<m2>{D}) years? (?P<d>from now|ago)))? (?:is|was|will be) (?P<n>{D})", st)
        if m and m.group("L"):
            名們 = re.split(r",? and |, ", m.group("L"))
            t = A31._值(m.group("m") or m.group("m2")) if (m.group("m") or m.group("m2")) else Fraction(0)
            if m.group("d") and m.group("d").lower() == "ago":
                t = -t
            A.eqs.append(sp.Eq(sum(A.變(x) + sp.Rational(t.numerator, t.denominator) for x in 名們), A31._值(m.group("n"))))
            用數 += 1 + (1 if t else 0)
            新說.append(f"和約束：Σ age(人)+{t} over {名們} = {m.group('n')}")
            continue
        t, 本 = A31._時移(st)
        if t is None:
            return None
        tt = sp.Rational(t.numerator, t.denominator)
        # A is N years less/more/younger/older than K the age of B ／ than K times B's age
        m = re.fullmatch(rf"{人} (?:is|was|will be) (?P<n>{D}) years? (?P<d>less|more|younger|older) than (?P<k>half|twice|thrice|a third|one third|a quarter|{D} times)(?: of)? (?:the age of {人}|{人}'s age)", 本)
        if m:
            a, b = A.指(m.group(1)), A.指(m.group(5) or m.group(6))
            k = A31._倍(m.group("k"))
            if not a or not b or a == b or k is None:
                return None
            n = A31._值(m.group("n"))
            sg = 1 if m.group("d") in ("more", "older") else -1
            A.eqs.append(sp.Eq(A.變(a) + tt, k * (A.變(b) + tt) + sg * n))
            A.最近 = a
            用數 += 1 + (1 if re.match(D, m.group("k")) else 0) + (1 if t else 0)
            新說.append(f"age({a}) = {m.group('k')}×age({b}) {'+' if sg > 0 else '−'} {n}")
            continue
        # A's age is N
        m = re.fullmatch(rf"{人}'s age (?:is|was|will be) (?P<n>{D})", 本)
        if m:
            a = A.指(m.group(1))
            if not a:
                return None
            A.eqs.append(sp.Eq(A.變(a) + tt, A31._值(m.group("n"))))
            A.最近 = a
            用數 += 1 + (1 if t else 0)
            continue
        前 = A.用數
        if not A31._讀齡子句(A, 本, tt):
            return None
        用數 += (A.用數 - 前) + (1 if t else 0)
    # 所求：calculate／find／what is A's age (時移)?
    問 = s[-1].rstrip("?.").strip()
    m = re.fullmatch(rf"(?i:(?:.*?,\s*)?(?:then )?(?:calculate|find|determine|what is|what will be|what was))\s+{人}'s age(?P<r>.*)", 問)
    if not m:
        return None
    b = A.指(m.group(1))
    r = m.group("r").strip()
    if r:
        t0, rest = A31._時移(r)
        if t0 is None or rest.strip():
            return None
        if t0:
            用數 += 1
    else:
        t0 = Fraction(0)
    if not b or b not in A.人:
        return None
    if 用數 != len(A31._數們(q)):
        return None
    syms = list(A.人.values())
    try:
        sol = sp.solve(A.eqs, syms, dict=True)
    except Exception:
        return None
    if len(sol) != 1:
        return None
    v = (A.變(b) + sp.Rational(t0.numerator, t0.denominator)).subs(sol[0])
    if v.free_symbols:
        return None
    v = Fraction(str(sp.nsimplify(v)))
    if v <= 0:
        return None
    式 = "；".join(str(e).replace("Eq(", "").replace(")", "").replace(", ", " = ") for e in A.eqs)
    return _ok(v, [f"短句：{x}" for x in 新說] + [f"時間點 now 各人 age_人；推 t 年每人 +t；等式 {式}",
                   f"解：{ {str(k): str(x) for k, x in sol[0].items()} }", f"所求：age({b}) + {t0}"])


# ───────────────────── 容器移出帳 ─────────────────────
# In a truck, there are 26 pink hard hats, 15 green hard hats, and 24 yellow hard hats. ＋ 各人 takes away N X（and K as many Y as
# the number of X that he removed）＋ 所求 total number of <物> that remained／left → 所求＝Σ 起始 − Σ 移出。
_移動 = r"(?:takes? away|took away|removes?|removed|takes? out|took out|sells?|sold|gives? away|gave away|eats?|ate)"


def 容器移出帳(q):
    if not _開("容器移出帳"):
        return None
    import 英文樣板_A1三十一 as A31
    D = A31._數字
    # 祈使所求併在條件句尾：If E, then calculate the total number of X that remained (in the T). → E. How many X are left?
    q = re.sub(r"(?:^|(?<=\. ))If (?P<E>[^.]+?),? then (?:calculate|find|determine|what is) the total number of (?P<h>[a-z]+(?: [a-z]+)??) (?:that )?(?:remained|remain|are left|were left|left)(?: in the [a-z]+)?[.?]$",
               lambda m: f"{m.group('E')}. How many {m.group('h')} are left?", re.sub(r"\s+", " ", q.strip()))
    s = A31._句們(q)
    if len(s) != 3:
        return None
    m0 = re.fullmatch(rf"(?:(?:In|On|Inside) (?:a|an|the) [a-z]+(?: [a-z]+)?, )?there (?:are|were) (?P<L>.+?)(?: in (?:a|an|the) [a-z]+(?: [a-z]+)?)?\.", s[0])
    if not m0:
        return None
    項 = re.split(r",? and |, ", m0.group("L"))
    起 = {}
    頭 = None
    for x in 項:
        mm = re.fullmatch(rf"(?P<n>{D}) (?P<a>[a-z]+) (?P<h>[a-z]+(?: [a-z]+)?)", x.strip())
        if not mm:
            return None
        if 頭 and mm.group("h") != 頭:
            return None
        頭 = mm.group("h")
        起[mm.group("a")] = A31._值(mm.group("n"))
    if len(起) < 2:
        return None
    # 第 2 句：事件＋所求（If …, then calculate the total number of X that remained）
    句2 = s[1].rstrip(".")
    問 = s[2]
    mq = re.fullmatch(rf"(?i:how many) {re.escape(頭)} (?:are|were) (?:left|remaining|still there)(?: in the [a-z]+)?\?", 問)
    if not mq:
        return None
    事們 = re.split(r",? and (?=[A-Z][a-z]+ )", re.sub(r"^If ", "", 句2))
    移 = Fraction(0)
    說 = []
    for 事 in 事們:
        me = re.fullmatch(rf"(?P<P>[A-Z][a-z]+) {_移動} (?P<body>.+)", 事.strip())
        if not me:
            return None
        前 = None
        for 片 in re.split(r" and ", me.group("body")):
            mn = re.fullmatch(rf"(?P<n>{D}) (?P<a>[a-z]+) {re.escape(頭)}", 片)
            mk = re.fullmatch(rf"(?P<k>half|twice|thrice|{D} times) as many (?P<a>[a-z]+) {re.escape(頭)} as (?:the number of (?P<b>[a-z]+) {re.escape(頭)} (?:that )?(?:he|she|they) (?:removed|took away|took)|that)", 片)
            if mn and mn.group("a") in 起:
                n = A31._值(mn.group("n"))
                前 = (mn.group("a"), n)
            elif mk and mk.group("a") in 起 and 前 and (mk.group("b") in (None, 前[0])):
                k = A31._倍(mk.group("k"))
                if k is None:
                    return None
                n = k * 前[1]
            else:
                return None
            移 += n
            說.append(f"{me.group('P')} 移出 {n}")
    if not 說:
        return None
    v = sum(起.values()) - 移
    if v < 0:
        return None
    return _ok(v, [f"短句：起始 {頭}：" + "＋".join(f"{k} {n}" for k, n in 起.items()) + f"＝{sum(起.values())}"] + 說 +
               [f"所求：剩下＝{sum(起.values())} − {移}"])


# ───────────────────── 比例反推（花掉 P% 後剩 N → 原量）─────────────────────
# 原量 W；花掉 p×W；剩 (1−p)×W＝N → 所求 W＝N÷(1−p)。
_花 = r"(?:spent|spends|used|uses|gave away|gives away|lost|loses|donated|donates|ate|eats|sold|sells)"


def 比例反推(q):
    if not _開("比例反推"):
        return None
    import 英文樣板_A1三十一 as A31
    q1 = re.sub(r"\s+", " ", q.strip())
    if len(A31._數們(q1)) != 2:
        return None
    m = re.search(rf"\b[A-Z][a-z]+ {_花} (?P<p>{A31._數字})(?:%| percent) of (?:his|her|their|this|the) (?P<W>[a-z]+)\b", q1) or \
        re.search(rf"\b[A-Z][a-z]+ {_花} (?P<k>half|a third|one third|a quarter|one quarter|\d+/\d+) of (?:his|her|their|this|the) (?P<W>[a-z]+)\b", q1)
    if not m:
        return None
    p = A31._值(m.group("p")) / 100 if m.groupdict().get("p") else A31._k(m.group("k"))
    if p is None or not 0 < p < 1:
        return None
    # A1 第五十三任【改動】（主 agent 急件，讀英文三七查到：Mia spent half of her money on books. Then she spent $8 on lunch. She had $15 left.
    #   → 舊答 30（數字數 2 的門檻把 $8＋$15 當成「百分比＋剩餘」，$8 沒用到）；應 (15＋8)×2＝46）：
    #   比例是文字（half／a third）時只准一個數（剩餘），多出來的數＝另一筆花費 → 本族不收。A1五十三=0 → 舊版
    另 = None
    if __import__("os").environ.get("A1五十三") != "0":
        要 = 1 + (1 if (m.groupdict().get("p") or re.match(r"\d", m.groupdict().get("k") or "")) else 0)
        if len(A31._數們(q1)) == 要 + 1:
            # 多一筆整額花費（Then she spent $8 on lunch）：照句子先後算 → 先比例後整額 x(1−p)−a＝N；先整額後比例 (x−a)(1−p)＝N
            ma = list(re.finditer(rf"\b(?:he|she|they|[A-Z][a-z]+) {_花} \$(?P<a>{A31._數字})\b", q1))
            if len(ma) != 1:
                return None
            另 = (A31._值(ma[0].group("a")), ma[0].start() > m.start())
        elif len(A31._數們(q1)) != 要:
            return None
    m2 = re.search(rf"\b(?:he|she|they|[A-Z][a-z]+) (?:is|was|are|were) left with \$?(?P<n>{A31._數字})\b|\b(?:he|she|they|[A-Z][a-z]+) (?:has|had|have) \$?(?P<n2>{A31._數字}) left\b", q1)
    if not m2:
        return None
    N = A31._值(m2.group("n") or m2.group("n2"))
    W = m.group("W")
    問 = A31._句們(q1)[-1]
    if not re.search(rf"(?i)\bhow much (?:were|was|is|are) (?:his|her|their|the) {re.escape(W)}\b|\bhow much money did (?:he|she|they|[A-Z][a-z]+) have (?:at first|initially|before|originally|to begin with)\b", 問):
        return None
    if 另:
        if W != "money":
            return None
        a, 後 = 另
        if 後:
            v = (N + a) / (1 - p)
            return _ok(v, [f"短句：原量 x；先花 {p}×x，剩 (1−{p})x；再花 {a}；剩 {N}", f"所求：x＝({N}＋{a})÷(1−{p})＝{v}"])
        return None          # 先整額後「half of her money」：half 指原有還是剩下的有兩種讀法（爭議）→ 不答
    v = N / (1 - p)
    return _ok(v, [f"短句：原量 {W}＝x；花掉 {p}×x；剩 (1−{p})×x＝{N}", f"所求：x＝{N}÷(1−{p})"])


# ───────────────────── 子集鏈（N 個 X；K of the X are Y；P% of the Y X are Z）─────────────────────
def 子集鏈(q):
    if not _開("子集鏈"):
        return None
    import 英文樣板_A1三十一 as A31
    D = A31._數字
    s = A31._句們(re.sub(r"\s+", " ", q.strip()))
    if len(s) < 3:
        return None
    m0 = re.fullmatch(rf"(?:[A-Z][a-z]+|There) (?:has|have|had|are|were) (?P<n>{D}) (?P<X>[a-z]+)\.", s[0])
    if not m0:
        return None
    N = A31._值(m0.group("n"))
    X = m0.group("X")
    現 = [X]
    k總 = Fraction(1)
    用 = 1
    片們 = re.split(r",? and (?=(?:\d|half|a third|a quarter|one))", " ".join(s[1:-1]).rstrip("."))
    for 片 in 片們:
        mm = re.fullmatch(rf"(?P<k>{D}(?:%| percent)|half|a third|one third|a quarter|one quarter|\d+/\d+) of (?:the |these |those )?(?P<set>[A-Za-z]+(?: [A-Za-z]+)*?) (?:are|were|is) (?P<Y>[A-Za-z]+)(?: (?:{'|'.join(re.escape(w) for w in 現)}))*\.?", 片.strip())
        if not mm:
            return None
        set詞 = mm.group("set").split()
        if set詞[-1] != X or any(w not in 現 for w in set詞[:-1]):
            return None
        kk = mm.group("k")
        if kk.endswith("%") or kk.endswith("percent"):
            k = A31._值(re.sub(r"%| percent", "", kk)) / 100
            用 += 1
        else:
            k = A31._k(kk)
            if k is None:
                return None
            用 += 1 if re.match(r"\d", kk) else 0
        k總 *= k
        現.insert(0, mm.group("Y"))
    if len(現) < 3:
        return None
    if 用 != len(A31._數們(" ".join(s))):
        return None
    mq = re.fullmatch(r"How many (?P<w>[A-Za-z]+(?: [A-Za-z]+)*) (?:does|do|did) [A-Z][a-z]+ have\?|How many (?P<w2>[A-Za-z]+(?: [A-Za-z]+)*) (?:are|were) there\?", s[-1])
    if not mq:
        return None
    問詞 = (mq.group("w") or mq.group("w2")).split()
    if 問詞[-1] != X or set(問詞[:-1]) != set(現[:-1]):
        return None
    v = N * k總
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X}＝{N}"] + [f"子集：{現[i]} ⊂ {' '.join(現[i + 1:])}" for i in range(len(現) - 1)] +
               [f"所求：{' '.join(問詞)}＝{N}×{k總}"])


# ───────────────────── 等分用掉（cut N U X into K equal parts；used M parts）─────────────────────
def 等分用掉(q):
    if not _開("等分用掉"):
        return None
    import 英文樣板_A1三十一 as A31
    D = A31._數字
    q1 = re.sub(r"\s+", " ", q.strip())
    s = A31._句們(q1)
    if len(s) != 3:
        return None
    m = re.fullmatch(rf"[A-Z][a-z]+ (?:cut|cuts|divided|divides|split|splits) (?:his|her|their|a|the) (?P<n>{D})[- ](?P<U>[a-z]+) (?:long )?(?P<X>[a-z]+) into (?P<k>{D}) equal (?:parts|pieces)\.", s[0])
    m2 = re.fullmatch(rf"(?:He|She|They)(?: then)? (?:used|uses|gave away|gives away|sold|took) (?P<m>{D}) (?:parts|pieces)(?: of (?:the|it|his|her) ?[a-z]*)?\.", s[1])
    if not m or not m2:
        return None
    mq = re.fullmatch(rf"How many {re.escape(m.group('U'))} of {re.escape(m.group('X'))} (?:are|were) (?:not used|left|unused|remaining)\?", s[2])
    if not mq:
        return None
    N, K, M = A31._值(m.group("n")), A31._值(m.group("k")), A31._值(m2.group("m"))
    if M > K:
        return None
    v = N / K * (K - M)
    return _ok(v, [f"短句：每份＝{N}÷{K}＝{N / K}", f"短句：用掉 {M} 份，剩 {K}−{M} 份", f"所求：{N / K}×{K - M}"])


# ───────────────────── 比值式（The ratio of A's X to B's X is a:b ＋ 一方已知 → 另一方）─────────────────────
def 比值式(q):
    if not _開("比值式"):
        return None
    import 英文樣板_A1三十一 as A31
    D = A31._數字
    q1 = re.sub(r"\s+", " ", q.strip()).replace("’", "'")
    s = A31._句們(q1)
    if len(s) != 4 and len(s) != 3:
        return None
    m = None
    i比 = None
    for i, st in enumerate(s[:-1]):
        m = re.fullmatch(rf"The ratio of (?P<A>[A-Z][a-z]+)'s (?P<X>[a-z]+) to (?P<B>[A-Z][a-z]+)'s (?P=X) is (?P<a>\d+):(?P<b>\d+)\.", st)
        if m:
            i比 = i
            break
    if not m:
        return None
    A, B, X = m.group("A"), m.group("B"), m.group("X")
    a, b = Fraction(m.group("a")), Fraction(m.group("b"))
    知 = [st for j, st in enumerate(s[:-1]) if j != i比 and not re.fullmatch(r"[A-Z][a-z]+ and [A-Z][a-z]+ [a-z]+[^0-9]*\.", st)]
    if len(知) != 1:
        return None
    mk = re.fullmatch(rf"(?P<P>[A-Z][a-z]+) (?:won|has|had|got|scored|made|collected) (?P<n>{D})(?: (?P<u>[a-z]+))?\.", 知[0])
    if not mk or mk.group("P") not in (A, B):
        return None
    n = A31._值(mk.group("n"))
    mq = re.fullmatch(rf"How many (?:times |(?P<qu>[a-z]+) )?(?:did|does|do) (?P<Q>[A-Z][a-z]+) [a-z]+\?", s[-1])
    if not mq or mq.group("Q") not in (A, B) or mq.group("Q") == mk.group("P"):
        return None
    # A1 第四十三任【改動】族內綁物：已知句的量詞（Bob won 10 pebbles）要是 times／所求物／比的物（wins、games…）
    if mk.group("u") and os.environ.get("A1四十三") != "0":
        單 = A31._單數
        可 = {"time", "game", "match", "win", "round", 單(X)} | ({單(mq.group("qu"))} if mq.group("qu") else set())
        if 單(mk.group("u")) not in 可:
            return None
    一份 = n / (a if mk.group("P") == A else b)
    v = 一份 * (b if mq.group("Q") == B else a)
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X}({A}):{X}({B}) = {a}:{b}", f"短句：{X}({mk.group('P')}) = {n} → 一份 = {一份}", f"所求：{X}({mq.group('Q')}) = 一份×{b if mq.group('Q') == B else a}"])


# ───────────────────── 百分比餘集（N X；P1% of X are A；P2% …；The rest … are C → C）─────────────────────
def 百分比餘集(q):
    if not _開("百分比餘集"):
        return None
    import 英文樣板_A1三十一 as A31
    D = A31._數字
    s = A31._句們(re.sub(r"\s+", " ", q.strip()))
    if len(s) < 4:
        return None
    m0 = re.fullmatch(rf"There (?:are|were) (?P<n>{D}) (?P<X>[A-Za-z]+)(?: (?:in|at|on) [A-Za-z ]+)?\.|(?:[A-Z][a-z]+) (?:has|had|have) (?P<n2>{D}) (?P<X2>[a-z]+)\.", s[0])
    if not m0:
        return None
    N = A31._值(m0.group("n") or m0.group("n2"))
    X = m0.group("X") or m0.group("X2")
    p總 = Fraction(0)
    剩名 = None
    用 = 1
    述 = []          # 子集描述片語（under 30 years old）裡的數是名字的一部分，不算題給量
    for st in s[1:-1]:
        mp = re.fullmatch(rf"(?P<p>{D}) (?:percent|%) of (?:the )?{re.escape(X)} (?:are|were) (?P<Y>.+)\.", st)
        mr = re.fullmatch(rf"The rest(?: of (?:the )?{re.escape(X)})? (?:are|were) (?P<Y>.+)\.", st)
        if mp:
            p總 += A31._值(mp.group("p")) / 100
            用 += 1
            述.append(mp.group("Y"))
        elif mr and 剩名 is None:
            剩名 = mr.group("Y")
            述.append(剩名)
        else:
            return None
    全 = " ".join(s)
    for y in 述:
        全 = 全.replace(y, " ")
    if 剩名 is None or not 0 < p總 < 1 or 用 != len(A31._數們(全)):
        return None
    mq = re.fullmatch(rf"How many (?:of the )?{re.escape(X)} (?:are|were) (?P<Y>.+)\?", s[-1])
    if not mq or mq.group("Y") != 剩名:
        return None
    v = N * (1 - p總)
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X}＝{N}；已分出 {p總}", f"所求：the rest（{剩名}）＝{N}×(1−{p總})"])


# ───────────────────── 每件用料合計（it takes N U to make a X and K to make a Y ＋ make A X and B Y）─────────────────────
def 每件用料(q):
    if not _開("每件用料"):
        return None
    import 英文樣板_A1三十一 as A31
    D = A31._數字
    q1 = re.sub(r"\s+", " ", q.strip())
    m = re.search(rf"\bit takes (?P<n1>{D}) (?P<U>[a-z]+) of (?P<M>[a-z]+(?: [a-z]+)?) to make (?:a|an|one|each) (?P<X1>[a-z]+(?: [a-z]+)?) and (?P<n2>{D})(?: (?P=U))? to make (?:a|an|one|each) (?P<X2>[a-z]+(?: [a-z]+)?),", q1)
    if not m:
        return None
    mq = re.search(rf"how (?:much|many (?P=U)) (?:of )?(?:{re.escape(m.group('M'))} |{re.escape(m.group('U'))} )?(?:does|do|will|did) (?:he|she|they|[A-Z][a-z]+) need to make (?P<a>{D}) (?P<Y1>[a-z]+(?: [a-z]+)?) and (?P<b>{D}) (?P<Y2>[a-z]+(?: [a-z]+)?)\?$".replace("(?P=U)", re.escape(m.group("U"))), q1)
    if not mq:
        return None
    sing = lambda w: " ".join(w.split()[:-1] + [_單位(w.split()[-1])])
    x1, x2, y1, y2 = (sing(m.group("X1")), sing(m.group("X2")), sing(mq.group("Y1")), sing(mq.group("Y2")))
    if {x1, x2} != {y1, y2} or x1 == x2:
        return None
    每 = {x1: A31._值(m.group("n1")), x2: A31._值(m.group("n2"))}
    個 = {y1: A31._值(mq.group("a")), y2: A31._值(mq.group("b"))}
    if len(A31._數們(q1)) != 4:
        return None
    v = sum(每[k] * 個[k] for k in 每)
    return _ok(v, [f"短句：每個 {k} 用 {每[k]} {m.group('U')}；做 {個[k]} 個" for k in 每] + [f"所求：Σ 每個用料×個數"])


# ───────────────────── 清單單價合計（N X at $P each, …／takes N X a week ＋ One X costs $P → Σ N×P）─────────────────────
# 免費模型起草手拆（GSM8K 開發 起草逐題_GSM8K）＋2.5 對照：程式把 buys three toys 入帳、at $10 each 丟了，問 spend in all 讀不出。
def 清單單價合計(q):
    if not _開("清單單價合計"):
        return None
    import 英文樣板_A1三十一 as A31
    D = A31._數字
    q1 = re.sub(r"\s+", " ", q.strip())
    s = A31._句們(q1)
    問 = s[-1]
    if not re.search(r"(?i)\bhow much (?:money )?(?:does|did|do|will) (?:he|she|they|[A-Z][a-z]+) (?:spend|pay)(?: in all| in total| altogether| total)?\?$|\bwhat is the total cost of\b", 問):
        return None
    個 = {}
    價 = {}
    用 = 0
    冠 = 0           # 清單裡寫成 one 的個數（one 從題數裡拿掉了，這裡也扣掉）
    key = lambda w: " ".join(w.lower().split()[:-1] + [_單位(w.split()[-1])])
    for st in s[:-1]:
        st = st.rstrip(".")
        # N X at $P each（清單）
        for m in re.finditer(rf"(?P<n>{D}) (?P<X>[a-z]+(?:[- ][a-z]+){{0,3}}?) (?:at|for) \$(?P<p>{_NUM}) (?:each|apiece|a piece)\b", st):
            k = key(m.group("X"))
            if k in 個:
                return None
            個[k], 價[k] = A31._值(m.group("n")), _值(m.group("p"))
            用 += 2
            冠 += m.group("n").lower() == "one"
        # takes N X a week, …（次數清單）
        for m in re.finditer(rf"(?:takes |, |and )(?P<n>{D}) (?P<X>[a-z]+(?:[- ][a-z]+){{0,2}}?) (?:a|per|each) (?P<U>week|day|month)\b", st):
            k = key(m.group("X"))
            if k in 個:
                return None
            個[k] = A31._值(m.group("n"))
            用 += 1
            冠 += m.group("n").lower() == "one"
        # One X costs $P
        for m in re.finditer(rf"(?i:one|a|each) (?P<X>[a-z]+(?:[- ][a-z]+){{0,2}}?) costs? \$(?P<p>{_NUM})\b", st):
            k = key(m.group("X"))
            if k in 價:
                return None
            價[k] = _值(m.group("p"))
            用 += 1
    if len(個) < 2 or set(個) != set(價):
        return None
    # 數字都要用到（one 當冠詞：One ballet class、in one week，不算題給量）
    if len(A31._數們(re.sub(r"(?i)\bone\b", " ", q1))) != 用 - 冠:
        return None
    v = sum(個[k] * 價[k] for k in 個)
    return _ok(v, [f"短句：{k} 個數 {個[k]}、單價 {價[k]}" for k in 個] + ["所求：Σ 個數×單價"])


族們 = (("說法改寫", 說法改寫), ("需求缺口", 需求缺口), ("式差問", 式差問), ("乘積鏈", 乘積鏈), ("年齡時間軸", 年齡時間軸),
       ("容器移出帳", 容器移出帳), ("比例反推", 比例反推), ("子集鏈", 子集鏈), ("等分用掉", 等分用掉), ("比值式", 比值式),
       ("百分比餘集", 百分比餘集), ("每件用料", 每件用料), ("清單單價合計", 清單單價合計))


def 試(q):
    """英文讀解.解 原本拒答時呼叫：回 (族名, 結果) 或 None。子問句裡不再進本檔（防遞迴）。"""
    if _深[0]:
        return None
    try:
        q2, 改 = _改寫(q)
    except Exception:
        q2, 改 = q, []
    for 名, f in 族們:
        try:
            r = f(q) if 名 == "說法改寫" else f(q2)
        except Exception:
            r = None
        if r is not None:
            if 改 and 名 != "說法改寫":
                r = dict(r, 過程=改 + list(r["過程"]))
            return 名, r
    # A1 第三十四任【新增】：本檔各族都不收時，再試 英文樣板_A1三十四（--不要A1三十四樣板／--不要A1三十四<族>）
    try:
        import 英文樣板_A1三十四 as A34
        a = A34.試(q)
    except Exception:
        a = None
    if a:
        return "A1三十四:" + a[0], a[1]
    # A1 第三十五任【新增】：A1三十四 也不收時，再試 英文樣板_A1三十五（--不要A1三十五樣板／--不要A1三十五<族>）
    try:
        import 英文樣板_A1三十五 as A35
        a = A35.試(q)
    except Exception:
        a = None
    if a:
        return "A1三十五:" + a[0], a[1]
    # A1 第三十六任【新增】：A1三十五 也不收時，再試 英文樣板_A1三十六（--不要A1三十六樣板／--不要A1三十六<族>）
    try:
        import 英文樣板_A1三十六 as A36
        a = A36.試(q)
    except Exception:
        a = None
    if a:
        return "A1三十六:" + a[0], a[1]
    # A1 第三十七任【新增】：A1三十六 也不收時，再試 英文樣板_A1三十七（--不要A1三十七樣板／--不要A1三十七<族>）
    try:
        import 英文樣板_A1三十七 as A37
        a = A37.試(q)
    except Exception:
        a = None
    if a:
        return "A1三十七:" + a[0], a[1]
    # A1 第三十八任【新增】：A1三十七 也不收時，再試 英文樣板_A1三十八（--不要A1三十八樣板／--不要A1三十八<族>）
    try:
        import 英文樣板_A1三十八 as A38
        a = A38.試(q)
    except Exception:
        a = None
    if a:
        return "A1三十八:" + a[0], a[1]
    # A1 第三十九任【新增】：A1三十八 也不收時，再試 英文樣板_A1三十九（--不要A1三十九樣板／--不要A1三十九<族>）
    try:
        import 英文樣板_A1三十九 as A39
        a = A39.試(q)
    except Exception:
        a = None
    if a:
        return "A1三十九:" + a[0], a[1]
    # A1 第四十任【新增】：A1三十九 也不收時，再試 英文樣板_A1四十（--不要A1四十樣板／--不要A1四十<族>）
    try:
        import 英文樣板_A1四十 as A40
        a = A40.試(q)
    except Exception:
        a = None
    if a:
        return "A1四十:" + a[0], a[1]
    # A1 第四十一任【新增】：A1四十 也不收時，再試 英文樣板_A1四十一（--不要A1四十一樣板／--不要A1四十一<族>）
    try:
        import 英文樣板_A1四十一 as A41
        a = A41.試(q)
    except Exception:
        a = None
    if a:
        return "A1四十一:" + a[0], a[1]
    # A1 第四十二任【新增】：A1四十一 也不收時，再試 英文樣板_A1四十二（--不要A1四十二樣板／--不要A1四十二<族>）
    try:
        import 英文樣板_A1四十二 as A42
        a = A42.試(q)
    except Exception:
        a = None
    if a:
        return "A1四十二:" + a[0], a[1]
    # A1 第四十三任【新增】：A1四十二 也不收時，再試 英文樣板_A1四十三（--不要A1四十三樣板／--不要A1四十三<族>）
    try:
        import 英文樣板_A1四十三 as A43
        a = A43.試(q)
    except Exception:
        a = None
    if a:
        return "A1四十三:" + a[0], a[1]
    # A1 第四十四任【新增】：A1四十三 也不收時，再試 英文樣板_A1四十四（--不要A1四十四樣板／--不要A1四十四<族>；環境變數 A1四十四=0 全關）
    try:
        import 英文樣板_A1四十四 as A44
        a = A44.試(q)
    except Exception:
        a = None
    if a:
        return "A1四十四:" + a[0], a[1]
    # A1 第四十五任【新增】：A1四十四 也不收時，再試 英文樣板_A1四十五（--不要A1四十五樣板／--不要A1四十五<族>；環境變數 A1四十五=0 全關）
    try:
        import 英文樣板_A1四十五 as A45
        a = A45.試(q)
    except Exception:
        a = None
    if a:
        return "A1四十五:" + a[0], a[1]
    # A1 第四十六任【新增】：A1四十五 也不收時，再試 英文樣板_A1四十六（族入口有觸發詞；--不要A1四十六樣板／--不要A1四十六<族>；環境變數 A1四十六=0 全關）
    try:
        import 英文樣板_A1四十六 as A46
        a = A46.試(q)
    except Exception:
        a = None
    if a:
        return "A1四十六:" + a[0], a[1]
    # A1 第四十七任【新增】：A1四十六 也不收時，再試 英文樣板_A1四十七（#381 繼承缺口；族入口有觸發詞；--不要A1四十七樣板／--不要A1四十七<族名>；環境變數 A1四十七=0 全關）
    try:
        import 英文樣板_A1四十七 as A47
        a = A47.試(q)
    except Exception:
        a = None
    if a:
        return "A1四十七:" + a[0], a[1]
    return None


if __name__ == "__main__":
    for x in sys.argv[1:]:
        if not x.startswith("--"):
            print(試(x))
