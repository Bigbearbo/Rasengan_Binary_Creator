# -*- coding: utf-8 -*-
r"""A1 第三十一任【新增】GSM8K 開發題概念族：只在英文讀解（含 A1二九／A1三十 樣板）都拒答時才試（英文讀解.解 尾端接線），
不動原本會答的路徑。每族吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None（認不得就不答）。
常識一律查共用知識庫：腳數／輪數 → 常識\集合.py（會繼承）；月份天數、一週幾天 → 分層\常識工具.查（日曆＋知識庫\換算.json）。不在本檔寫死。

族（開關：--不要A1三十一X，X＝屬性個數／百分比補集／每期模擬／年齡差／關係量；全部：--不要A1三十一樣板）
  1 屬性個數：「N1 X1 and N2 X2 …；How many (animal) legs／wheels …?」→ Σ Ni × 屬性(Xi)（集合.屬性，含繼承）
  2 百分比補集：「P% 是甲（對／男生）；N 個乙（錯／女生）；問全部」→ 乙≠甲 優先猜補集：全部＝N÷(1−P%)；乙＝甲：N÷P%
  3 每期模擬：「每天（每週）N 個 X（單價 $P）；問 <月份／N 週／一年> 內共幾個／花多少」→ 照使用者 09:32 速率＝事件：
     時間軸每過一期發生一次事件、帳本變一次（逐期模擬，不是直接乘）
  4 年齡差：年齡事實＝ age(人)＋t（t＝時間位移）；「A is K years older than B」「half as old as」「In K years, …」「When A is N」
     都寫成等式交給程式解（sympy）；年齡差隨時間不變是等式自己帶出來的
  5 關係量：每句＝「具名變數＝式子」（N more/less than K×X、K as many as、P% more than），問句由 所求解析 拆成
     前文具名變數的式子：具名量／總量／差／剩下（每份留給下一任）。

防線：題裡每個數字都要被某個角色吃掉（沒吃到＝樣板外 → 不答）；每一句都要讀得懂（有讀不懂的句子 → 不答）。
"""
import re
import sys
from fractions import Fraction

# 螺旋宣告：宣告\A1三十一_GSM8K概念族.json

_NUM = r"\d[\d,]*(?:\.\d+)?"
_詞數 = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
       "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
       "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50}
_數字 = rf"(?:{_NUM}|{'|'.join(_詞數)})"
_倍詞 = {"half": Fraction(1, 2), "twice": Fraction(2), "thrice": Fraction(3), "a third": Fraction(1, 3), "one third": Fraction(1, 3),
       "a quarter": Fraction(1, 4), "one quarter": Fraction(1, 4), "one-third": Fraction(1, 3), "one-fourth": Fraction(1, 4)}


def _開(x):
    return "--不要A1三十一樣板" not in sys.argv and f"--不要A1三十一{x}" not in sys.argv


def _值(s):
    s = s.lower().replace(",", "")
    if s in _詞數:
        return Fraction(_詞數[s])
    return Fraction(s)


def _ok(v, *過程, 推測=False):
    return {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": 推測, "拒因": "", "過程": list(過程)}


def _句們(q):
    q = re.sub(r"\s+", " ", q.strip())
    return [x.strip() for x in re.split(r"(?<!\bMr\.)(?<!\bMrs\.)(?<!\bMs\.)(?<!\bDr\.)(?<=[.?!])\s+(?=[A-Z$\d])", q) if x.strip()]


def _數們(s):
    """句中所有數（阿拉伯數字＋數詞）"""
    return re.findall(rf"(?i)(?<![\w./])(?:\d+/\d+|{_數字})(?![\w/]|-[a-z])", s)


def _單數(w):
    w = w.lower()
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if re.search(r"(?:ches|shes|sses|xes)$", w):
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    return w


_S = {}


def _集合():
    if "S" not in _S:
        sys.path.insert(0, __import__("os").path.dirname(__file__))
        from 常識 import 集合 as S
        _S["S"] = S
    return _S["S"]


def _預設():
    if "D" not in _S:
        _集合()
        from 常識 import 常識預設 as D
        _S["D"] = D
    return _S["D"]


def 查天數(詞):
    """詞（april／week／fortnight／year／month）→ 幾天。接主程式現成的 分層\\常識工具.查（①日曆：月份天數，2 月閏年不定不答；
    ②換算表：知識庫\\換算.json）；不另寫一份。查不到 None。"""
    import os
    if "換" not in _S:
        import json
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "知識庫", "換算.json")
        _S["換"] = [e for e in json.load(open(p, encoding="utf-8"))["換算"] if str(e.get("語境", "")).startswith("時間（月份天數）")]
    w = 詞.lower().strip()
    for e in _S["換"]:                     # 月份天數（使用者 09:59：直接寫進知識庫，2 月預設 28）
        if w in e.get("詞", []):
            return Fraction(e["換算"]["值"]), f"換算.json #{e['id']}"
    if "T" not in _S:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "分層"))
        import 常識工具
        _S["T"] = 常識工具
    r = _S["T"].查(w, "day")
    return (Fraction(r[0]), r[1]) if r else None


# ───────────────────────── 族 1：屬性個數 ─────────────────────────
_持有 = r"(?:has|have|had|owns|own|owned|keeps|keep|kept|raises|raise|raised|bought|buys|buy|sees|saw|see|counted|counts|adopted|adopts|got|gets|gave him|there (?:is|are|were|was))"


def 屬性個數(q):
    if not _開("屬性個數"):
        return None
    S = _集合()
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith("?"):
        return None
    問 = s[-1]
    m = re.match(r"(?i)how many (?:(?P<mod>[a-z]+) )?(?P<attr>legs|wheels|tires|tyres|arms|sides|faces)\b(?P<rest>[^?]*)\?$", 問)
    if not m or _數們(問):
        return None
    名 = S.屬性名(m.group("attr"))
    if 名 not in S.屬性單位:
        return None
    if re.search(r"(?i)\b(?:himself|herself|themselves|including|include|with (?:him|her|them)|lost|missing|broken|each|only|except)\b", q):
        return None
    項 = []
    # A1 第五十三任【新增】（NIM 屬性鏈-boat 換說法：spots／notices／watches … beside the barn／out on the ice）：看見類動詞、地點介系詞補齊；A1五十三=0 → 舊版
    新53 = __import__("os").environ.get("A1五十三") != "0"
    持 = _持有[:-1] + r"|spots|spotted|spot|notices|noticed|notice|watches|watched|watch|observes|observed|finds|found)" if 新53 else _持有
    for st in s[:-1]:
        if not re.search(rf"(?i)\b{持}\b", st):
            return None
        rest = re.sub(rf"(?i)^.*?\b{持}\b", "", st, count=1)
        # 列表：N X(, N X)*( and N X)
        rest = re.sub(r"[.!]$", "", rest).strip()
        if 新53:
            rest = re.sub(r"(?i)\s+(?:out |over |down |up )?(?:in|on|at|beside|near|by|behind|inside|outside|along|under|next to) (?:the|his|her|their|a) [a-z ]+$", "", rest).strip()
        rest = re.sub(r"(?i)\b(?:in (?:the|his|her|their) [a-z ]+|on (?:the|his|her|their) [a-z ]+|at (?:the|his|her|their) [a-z ]+)$", "", rest).strip()
        部分 = [x.strip() for x in re.split(r"(?i),\s*(?:and\s+)?|\s+and\s+", rest) if x.strip()]
        for 片 in 部分:
            mm = re.fullmatch(rf"(?i)(?P<n>{_數字}) (?:[a-z\-]+ )?(?P<x>[a-z]+)", 片)
            if not mm:
                return None
            項.append((_值(mm.group("n")), _單數(mm.group("x"))))
    if not 項 or sum(len(_數們(x)) for x in s[:-1]) != len(項):
        return None
    mod = (m.group("mod") or "").lower()
    總 = Fraction(0)
    過程 = []
    D = _預設()
    # A1 第三十七任【改動】（NIM 變形 Emma 3 birds and 1 boat）：問句主詞是 the animals → 只算屬於 animal 的成員（查 集合.屬於；
    # 不屬於的排除、查不到就拒），不屬於的不去查腳數
    限 = re.search(r"(?i)\b(?:do|did|does) the (animal)s (?:have|own)\b", m.group("rest") or "")
    if 限 and "--不要A1三十七只算類" not in sys.argv:
        留 = []
        for n, x in 項:
            b = S.屬於(x, 限.group(1).lower())
            if b.get("種") != "答" or b.get("值") is None:
                return None
            if b.get("值") == 0:
                過程.append(f"{x}：不屬於 {限.group(1)}，不算（{b.get('句')}）")
                continue
            留.append((n, x))
        if not 留:
            return None
        項 = 留
    for n, x in 項:
        r = D.屬性預設(x, 名)          # 集合.屬性（沿類別繼承）優先；查不到統一值才用 常識預設（普通動物 4）
        if r is None:
            return None
        # A1 第四十三任【改動】（NIM 變形 Emma 3 birds and 1 boat：boat→craft→occupation→person 腳數 2）：屬性是繼承來的
        # （依據 (屬性 C)，C≠x）就直接再查 屬於(x, C)；直接查是「否」＝繼承鏈跨了詞義 → 這個物沒綁上屬性 → 拒（--不要A1四十三屬性鏈核）
        mc = re.search(r"\(屬性 ([a-z_\-]+)\)", str(r[1]))
        if mc and mc.group(1) != x and "--不要A1四十三屬性鏈核" not in sys.argv and __import__("os").environ.get("A1四十三") != "0":
            bc = S.屬於(x, mc.group(1))
            if bc.get("種") == "答" and bc.get("值") == 0:
                return None
        if mod and mod not in ("the", "total"):
            b = S.屬於(x, mod)
            if b.get("種") == "答" and b.get("值") == 0:
                return None
        總 += n * r[0]
        過程.append(f"{x}：{n} 個 × {名} {r[0]}（{r[1]}）")
    return _ok(總, f"短句：{'；'.join(f'{x}={n}' for n, x in 項)}；問 {名} 總和", *過程, f"式：Σ 個數×{名}＝{總}",
               推測=any("【推測" in p for p in 過程))     # A1 第三十二任：用到類別預設（集合查不到）→ 標推測


# ───────────────────────── 族 2：百分比補集 ─────────────────────────
def 百分比補集(q):
    if not _開("百分比補集"):
        return None
    s = _句們(q)
    if len(s) != 3 or not s[2].endswith("?"):
        return None
    a, b, 問 = s
    if _數們(問) or not re.match(r"(?i)how many\b", 問):
        return None
    mp = re.search(rf"(?i)(?P<p>{_NUM})(?:%| percent)", a)
    if not mp or len(_數們(a)) != 1 or len(_數們(b)) != 1:
        return None
    P = _值(mp.group("p")) / 100
    if not 0 < P < 1:
        return None
    nb = _值(_數們(b)[0])
    # 型 A：考試得分。關係全讀 常識預設.關係("考試")：考試＝題目集合；每題同分（常識預設）→ 百分比＝對的比例＝對題數/總題數
    考 = _預設().關係("考試") or {}
    _分 = "(?:" + "|".join(考.get("考試詞", ["$^"])) + ")"
    得 = "(?:" + "|".join(考.get("得分動詞", ["$^"])) + ")"
    成員 = "(?:" + "|".join(w + "s?" for w in 考.get("成員詞", ["$^"])) + ")"
    if re.search(rf"(?i)\b{得}\b.*{re.escape(mp.group(0))}.*\b(?:on|in|of)\b.*\b{_分}\b", a) or \
            re.search(rf"(?i){re.escape(mp.group(0))}\s*(?:correct|right)?\s*(?:on|in) (?:a|an|the|his|her|their) (?:[a-z]+ )?{_分}\b", a):
        甲 = "對（" + 考.get("百分比預設指", "") + "）"
        詞們 = {_單數(w) for w in re.findall(r"[a-z]+", b.lower())} | set(re.findall(r"[a-z]+", b.lower()))
        錯, 對 = set(考.get("錯詞", [])), set(考.get("對詞", []))
        if not re.search(rf"(?i)\b{成員}\b", 問) or not re.search(rf"(?i)\b(?:{_分}|there|total|in all)\b", 問):
            return None
        # A1 第四十三任【改動】族內綁物：乙句數字後面若接名詞，要是成員詞（題目）或對／錯詞（She got 3 pebbles wrong → 拒）
        mb = re.search(rf"(?i)\b{_數字} ([a-z]+)", b)
        if mb and __import__("os").environ.get("A1四十三") != "0" and not re.fullmatch(rf"(?i){成員}", mb.group(1)) \
                and _單數(mb.group(1).lower()) not in 錯 | 對 and mb.group(1).lower() not in 錯 | 對 | {"of", "out", "on", "in"}:
            return None
        if 詞們 & 錯 and not 詞們 & 對:
            v = nb / (1 - P)
            how = f"【常識預設：每題同分】乙＝錯（{'、'.join(sorted(詞們 & 錯))}）＝對的補集；錯的比例＝1−對的比例＝1−{P}"
        elif 詞們 & 對 and not 詞們 & 錯:
            v = nb / P
            how = "【常識預設：每題同分】乙＝答對；對的比例＝對題數/總題數"
        else:
            return None
    else:
        # 型 B：P% of (the) X are/were Y.  There are N Z.  How many X …?
        m2 = re.search(rf"(?i){re.escape(mp.group(0))} of (?:the |his |her |their )?(?P<X>[a-z]+) (?:are|were|is|was) (?P<Y>[a-z]+)", a)
        m3 = re.search(rf"(?i)(?:there (?:are|were) |(?:he|she|they|it) (?:has|have|had) )?(?P<n>{_數字}) (?P<Z>[a-z]+)\b", b)
        if not m2 or not m3:
            return None
        X, Y, Z = _單數(m2.group("X")), _單數(m2.group("Y")), _單數(m3.group("Z"))
        mq = re.match(r"(?i)how many (?P<Q>[a-z]+)", 問)
        if not mq or _單數(mq.group("Q")) != X or Z == X:
            return None
        甲 = Y
        if Z == Y:
            v = nb / P
            how = f"乙＝{Z}＝甲本身"
        else:
            v = nb / (1 - P)
            how = f"乙＝{Z}≠甲（{Y}）→ 優先猜補集（使用者 04:07），占 1−{P}【推測：補集】"
    if v.denominator != 1 or v <= 0:
        return None
    return _ok(v, f"短句：甲（{甲}）＝{P}×全部；乙＝{nb}", how, f"式：全部＝{nb}÷{'(1−' + str(P) + ')' if '補' in how else P}＝{v}",
               推測="推測" in how)


# ───────────────────────── 族 3：每期模擬 ─────────────────────────
_期詞 = r"(?:day|week)"
_月 = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"


def _期間天數(p):
    """問句裡的期間片語 → (天數, 說明)；全部查 換算.json。"""
    p = p.strip().lower()
    p = re.sub(r"^(?:the month of |the |a |an |one )", "", p)
    m = re.fullmatch(rf"(?:(?P<n>{_數字}) )?(?P<u>[a-z]+?)s?", p)
    if not m:
        return None
    n = _值(m.group("n")) if m.group("n") else Fraction(1)
    u = m.group("u")
    if u == "day":
        return n, f"{n} 天"
    d = 查天數(u)
    if d is None:
        return None
    return n * d[0], f"{n} {u}＝{n}×{d[0]} 天（{d[1]}）"


def 每期模擬(q):
    if not _開("每期模擬"):
        return None
    s = _句們(q)
    if not 2 <= len(s) <= 3 or not s[-1].endswith("?"):
        return None
    率句, 問 = s[0], s[-1]
    價句 = s[1] if len(s) == 3 else None
    mr = re.search(rf"(?i)^(?:[A-Z][a-z]+|He|She|They) (?P<v>[a-z]+) (?P<n>{_數字}) (?P<x>[a-z]+(?: of [a-z]+)?)(?: [a-z ]+?)? (?:a|per|each|every) (?P<u>{_期詞})\b(?P<tail>.*)$", 率句)
    if not mr or len(_數們(率句)) != 1:
        return None
    c = _值(mr.group("n"))
    x = mr.group("x")
    單價 = None
    m價 = re.search(rf"(?i)\bfor \$(?P<p>{_NUM}) each\b", 率句) or re.search(rf"(?i)\bat \$(?P<p>{_NUM}) each\b", 率句)
    if m價:
        return None
    if 價句 is not None:
        mp = re.fullmatch(rf"(?i)(?:they|each(?: one| [a-z]+)?|it|the [a-z]+) (?:cost|costs|is|are) \$(?P<p>{_NUM})(?: each| apiece| per [a-z]+)?\.", 價句)
        if not mp or len(_數們(價句)) != 1:
            return None
        單價 = _值(mp.group("p"))
    mq = re.match(rf"(?i)how (?P<k>much|many)\b(?P<mid>[^?]*?)\b(?:in|during|for|over) (?P<p>(?:the month of )?{_月}|(?:a|an|one|the|{_數字}) (?:days?|weeks?|years?|months?|fortnights?)|{_月})\s*\?$", 問)
    if not mq:
        return None
    if re.search(r"(?i)\b(?:left|remain|more|less|save|saves|earn|earns|profit)\b", 問):
        return None
    p = _期間天數(mq.group("p"))
    if p is None:
        return None
    天, 期說 = p
    期長 = Fraction(1) if mr.group("u").lower() == "day" else 查天數("week")[0]
    if (天 / 期長).denominator != 1:
        return None
    期數 = int(天 / 期長)
    要錢 = mq.group("k").lower() == "much"
    if 要錢 and 單價 is None:
        return None
    # A1 第四十三任【改動】族內綁物：問 how many Y 時，率句的物（3 glasses of milk 的 glass）要是 Y
    # （換物反例 Mia drinks 3 pebbles of milk a day. How many glasses of milk… 原答 93 → 拒）
    if not 要錢 and __import__("os").environ.get("A1四十三") != "0":
        import 英文樣板_A1四十五 as A45          # A1 第四十五任：所求單位擷取改呼叫共用函式
        mY, _排, _ = A45.所求單位(問, 後="", 錨=True)
        if not mY or _單數(mY.lower()) != _單數(x.split()[0].lower()):
            return None
    if not 要錢 and 單價 is not None:
        return None
    if 要錢 and not re.search(r"(?i)\b(?:spend|spends|spent|pay|pays|cost|costs|money)\b", 問):
        return None
    # 速率＝隨時間重複發生的事件：每過一期發生一次事件，帳本變一次
    帳 = Fraction(0)
    for _ in range(期數):
        帳 += c * 單價 if 要錢 else c
    事 = f"每{'天' if 期長 == 1 else '週'}一次事件：{mr.group('v')} {c} {x}" + (f"，付 {c}×${單價}" if 要錢 else "")
    return _ok(帳, f"短句：速率＝事件 {事}；期間 {期說}", f"模擬：{期數} 期，每期帳 +{c * 單價 if 要錢 else c}",
               f"答：期末帳＝{帳}")


# ───────────────────────── 族 4：年齡差 ─────────────────────────
_代 = {"he", "she", "his", "her", "him", "they", "herself", "himself"}
_非名 = {"When", "In", "How", "What", "The", "If", "His", "Her", "He", "She", "Their", "They", "Now", "After", "Before", "Ago",
       "Years", "Next", "Last", "This", "Today", "And", "But", "So", "Then", "Mr", "Mrs", "Ms"}


def _人名(s):
    return [w for w in re.findall(r"\b[A-Z][a-z]+\b", s) if w not in _非名]


class _齡:
    def __init__(self):
        import sympy
        self.sp = sympy
        self.人 = {}
        self.eqs = []
        self.最近 = None
        self.用數 = 0

    def 變(self, 名):
        if 名 not in self.人:
            self.人[名] = self.sp.Symbol(f"age_{名}")
        return self.人[名]

    def 指(self, w):
        w2 = w.strip()
        if w2.lower() in _代 or w2.lower() in ("his brother", "her brother", "his sister", "her sister"):
            return self.最近
        mm = re.fullmatch(r"(?:(?i:his|her|their) (?:brother|sister|son|daughter|mother|father|dad|mom|friend|cousin|wife|husband) )?([A-Z][a-z]+)(?:'s)?", w2)
        if mm and mm.group(1) not in _非名:
            return mm.group(1)
        return None


def _倍(w):
    w = w.lower().strip()
    if w in _倍詞:
        return _倍詞[w]
    m = re.fullmatch(rf"({_數字}) times", w)
    if m:
        return _值(m.group(1))
    return None


def _讀齡子句(A, 子, t):
    """一個子句 → 等式加進 A.eqs；讀不懂回 False。t＝這子句的時間位移（sympy 式）。"""
    sp = A.sp
    子 = 子.strip().rstrip(".").strip()
    子 = re.sub(r"(?i)\s+(?:now|currently|right now|today)$", "", 子)
    子 = re.sub(r"(?i)^(?:now|currently|today),?\s+", "", 子)
    人 = r"((?:(?:[Hh]is|[Hh]er|[Tt]heir) [a-z]+ )?[A-Z][a-z]+|[Hh]e|[Ss]he)"
    be = r"(?:is|are|was|will be|would be)"
    # A is N (years old)
    m = re.fullmatch(rf"{人} {be} (?P<n>{_數字})(?: years?(?: old)?| years? of age)?", 子)
    if m:
        a = A.指(m.group(1))
        if not a:
            return False
        A.eqs.append(sp.Eq(A.變(a) + t, _值(m.group("n"))))
        A.最近 = a
        A.用數 += 1
        return True
    # A is N years older/younger than B
    m = re.fullmatch(rf"{人} {be} (?P<n>{_數字}) years? (?P<d>older|younger) than {人}", 子)
    if m:
        a, b = A.指(m.group(1)), A.指(m.group(4))
        if not a or not b or a == b:
            return False
        n = _值(m.group("n"))
        A.eqs.append(sp.Eq(A.變(a), A.變(b) + (n if m.group("d") == "older" else -n)))
        A.最近 = a
        A.用數 += 1
        return True
    # A is (half|twice|K times) as old as B (who is N)?
    m = re.fullmatch(rf"{人} {be} (?P<k>half|twice|thrice|a third|one third|a quarter|{_數字} times) as old as {人}(?:,? who is (?P<n>{_數字})(?: years?(?: old)?)?)?", 子)
    if m:
        a, b = A.指(m.group(1)), A.指(m.group(3))
        k = _倍(m.group("k"))
        if not a or not b or a == b or k is None:
            return False
        A.eqs.append(sp.Eq(A.變(a) + t, k * (A.變(b) + t)))
        if re.match(_數字, m.group("k")):
            A.用數 += 1
        if m.group("n"):
            A.eqs.append(sp.Eq(A.變(b) + t, _值(m.group("n"))))
            A.用數 += 1
        A.最近 = a
        return True
    # A is half (of)? B's age／half the age of B
    m = re.fullmatch(rf"{人} {be} (?P<k>half|twice|thrice|a third|one third|a quarter|{_數字} times)(?: of)? (?:{人}'s age|the age of {人})", 子)
    if m:
        a = A.指(m.group(1))
        b = A.指(m.group(3) or m.group(4))
        k = _倍(m.group("k"))
        if not a or not b or a == b or k is None:
            return False
        A.eqs.append(sp.Eq(A.變(a) + t, k * (A.變(b) + t)))
        if re.match(_數字, m.group("k")):
            A.用數 += 1
        A.最近 = a
        return True
    return False


def _時移(片):
    """'In 5 years'／'5 years ago'／'Two years from now' → Fraction；無 → 0；讀不懂 None"""
    m = re.match(rf"(?i)^in (?P<n>{_數字}) years?,?\s*", 片)
    if m:
        return _值(m.group("n")), 片[m.end():]
    m = re.match(rf"(?i)^(?P<n>{_數字}) years? (?P<d>ago|from now),?\s*", 片)
    if m:
        n = _值(m.group("n"))
        return (-n if m.group("d").lower() == "ago" else n), 片[m.end():]
    m = re.search(rf"(?i),?\s*(?:in (?P<n>{_數字}) years?|(?P<n2>{_數字}) years? (?P<d>ago|from now))$", 片)
    if m:
        if m.group("n"):
            return _值(m.group("n")), 片[:m.start()]
        n = _值(m.group("n2"))
        return (-n if m.group("d").lower() == "ago" else n), 片[:m.start()]
    return Fraction(0), 片


def 年齡差(q):
    if not _開("年齡差"):
        return None
    if not re.search(r"(?i)\b(?:old|age|older|younger)\b", q):
        return None
    try:
        A = _齡()
    except Exception:
        return None
    sp = A.sp
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith("?"):
        return None
    for st in s[:-1]:
        st = st.rstrip(".")
        t, 本 = _時移(st)
        if t is None:
            return None
        子們 = re.split(r",? and (?=(?:[A-Z][a-z]+|he|she|his|her) )|, (?=(?:[A-Z][a-z]+|he|she) (?:is|was|will))", 本)
        for 子 in 子們:
            if not _讀齡子句(A, 子, sp.Integer(0) + sp.Rational(t.numerator, t.denominator)):
                return None
    # 問句
    問 = s[-1]
    t問 = sp.Integer(0)
    m = re.match(rf"(?i)^when (?P<a>[A-Z][a-z]+|he|she) (?:is|will be|turns|becomes) (?P<n>{_數字})(?: years?(?: old)?)?(?: (?:herself|himself))?,\s*(?P<r>.*)$", 問)
    if m:
        a = A.指(m.group("a"))
        if not a or a not in A.人:
            return None
        τ = sp.Symbol("tau")
        A.eqs.append(sp.Eq(A.變(a) + τ, _值(m.group("n"))))
        A.用數 += 1
        t問 = τ
        問 = m.group("r")
    else:
        t0, 問2 = _時移(問.rstrip("?").strip())
        if t0 is None:
            return None
        if t0 != 0:
            A.用數 += 1
        t問 = sp.Rational(t0.numerator, t0.denominator)
        問 = 問2.strip() + "?"
    mq = re.fullmatch(r"(?i)how old (?:is|was|will) (?P<b>(?:(?:his|her) [a-z]+ )?[A-Z][a-z]+|he|she)(?: be)?(?: now| then)?\s*\?", 問.strip()) or \
        re.fullmatch(r"(?i)how old (?:is|was|will) (?P<b>[a-z]+)(?: be)?(?: now| then)?\s*\?", 問.strip())
    if not mq:
        return None
    b = A.指(mq.group("b")) if mq.group("b")[0].isupper() or mq.group("b").lower() in _代 else (mq.group("b").capitalize() if mq.group("b").capitalize() in A.人 else None)
    if not b or b not in A.人:
        return None
    # 每個數都要用到（片語的時間位移也算）
    全數 = len(_數們(q))
    時數 = sum(1 for st in s[:-1] if _時移(st.rstrip("."))[0] != 0)
    if A.用數 + 時數 != 全數:
        return None
    syms = list(A.人.values()) + ([t問] if isinstance(t問, sp.Symbol) else [])
    try:
        sol = sp.solve(A.eqs, syms, dict=True)
    except Exception:
        return None
    if len(sol) != 1:
        return None
    v = (A.變(b) + t問).subs(sol[0])
    if not v.is_number or v.free_symbols:
        return None
    v = Fraction(str(sp.nsimplify(v)))
    if v <= 0 or v.denominator != 1:
        return None
    式 = "；".join(str(e).replace("Eq(", "").replace(")", "").replace(", ", " = ") for e in A.eqs)
    # 時間點模擬（使用者 09:55「模擬時間點」）：時間點 1＝now 各人 age；時間推移 t 年，每個人都 +t（不另寫年齡差規則）
    return _ok(v, f"短句：時間點 1 各人 age_人；時間點 now+t：每人 age_人+t；等式 {式}",
               f"解：{ {str(k): str(x) for k, x in sol[0].items()} }", f"答：問的時間點 age({b})＝{v}")


# ───────────────────────── 族 5：關係量＋所求解析 ─────────────────────────
# 使用者拆法：每句寫成「具名變數＝式子」（名字＝人名／時段／子集），問句也拆成「所求＝前文具名變數組成的式子」。
# 所求結構（20 題手拆歸類，見交接）：具名量（某人的量）、總量（全部具名量相加）、差（A−B）、剩下（全部−子集）、每份（總÷份數）。
# 句型：N more/less than K×X（使用者 09:59：half 沒指明對象 → 預設對上全部，再 ±N）、K as many as、N more than、P% more than。
_K = r"(?:half|twice|double|triple|thrice|a third|one[- ]third|a quarter|one[- ]quarter|one[- ]fourth|\d+/\d+|(?:two|three|four|five|six|seven|eight|nine|ten|\d+) times)"
_時段 = r"(?:On|on) (?P<slot>Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)|(?P<slot2>Yesterday|Today|Tomorrow)|In the (?P<slot3>morning|afternoon|evening)"
_K值 = {"half": Fraction(1, 2), "twice": Fraction(2), "double": Fraction(2), "triple": Fraction(3), "thrice": Fraction(3),
       "a third": Fraction(1, 3), "one third": Fraction(1, 3), "one-third": Fraction(1, 3), "a quarter": Fraction(1, 4),
       "one quarter": Fraction(1, 4), "one-quarter": Fraction(1, 4), "one fourth": Fraction(1, 4), "one-fourth": Fraction(1, 4)}
_動 = r"(?:has|have|had|is|are|was|were|owns|collected|collects|sold|sells|bought|buys|read|reads|made|makes|caught|catches|drove|drives|ran|runs|climbed|climbs|picked|picks|scored|scores|earned|earns|saved|saves|baked|bakes|found|finds|ate|eats|got|gets|received|dropped off|drops off|planted|plants|counted|walked|walks|swam|wrote|writes|spent|spends|did|does|took|takes|fell down|fell|need|needs|used|uses|weighs|weighed|costs|cost)"


_加詞 = r"(?:more|taller|older|longer|heavier|bigger|larger|higher|farther|further)"
_減詞 = r"(?:less|fewer|shorter|younger|lighter|smaller|lower|cheaper)"


def _k(s):
    s = s.lower().strip()
    if s in _K值:
        return _K值[s]
    m = re.fullmatch(r"(\d+)/(\d+)", s)
    if m:
        return Fraction(int(m.group(1)), int(m.group(2)))
    m = re.fullmatch(rf"({_數字}) times", s)
    if m:
        return _值(m.group(1))
    return None


class _帳:
    def __init__(self):
        import sympy
        self.sp = sympy
        self.名 = {}          # 鍵 → Symbol
        self.序 = []          # 出現順序
        self.eqs = []
        self.別名 = {}        # 名詞 → 鍵（Sam has 18 cows → cow → Sam）
        self.前 = None
        self.主 = None        # 最近的人名主詞（代名詞指回）
        self.用數 = 0
        self.子集 = set()
        self.有值 = set()

    def 變(self, k):
        if k not in self.名:
            self.名[k] = self.sp.Symbol("v" + str(len(self.名)))
            self.序.append(k)
        return self.名[k]


def _解指(B, ref):
    """ref 片語 → 鍵；讀不懂 None"""
    r = ref.strip().rstrip(".,")
    r = re.sub(rf"\s+(?:{_動}|did|does|do|had|has)(?:\s.*)?$", "", r)
    r = re.sub(r"(?i)^(?:the (?:number|amount|total)(?: of [a-z]+)? (?:of|in|at|that) |the (?:number|amount|total) of |what |those |the ones )", "", r)
    r = re.sub(r"^(?:Mr|Mrs|Ms|Dr)\. ", "", r)
    mo = re.match(r"^([A-Z][a-z]+)'s ([a-z]+)$", r)
    if mo and f"{mo.group(1)}'s {mo.group(2)}" in B.名:
        return f"{mo.group(1)}'s {mo.group(2)}"
    rl = r.lower()
    if rl in ("that", "that number", "that amount", "that many", "it", "this", "that much", "the previous one", "him", "her"):
        return B.前 if rl not in ("him", "her") else B.主
    m = re.match(rf"(?i)^(?:{_時段})$", r)
    if m:
        return (m.group("slot") or m.group("slot2") or m.group("slot3")).lower()
    m = re.match(r"^(?:the )?([A-Z][a-z]+(?: [A-Z][a-z]+)?)(?:'s?\b.*)?$", r)
    if m and m.group(1) in B.名:
        return m.group(1)
    if m and m.group(1).split()[0] not in _非名:      # 後面才給值的人名（If Bill has 60 toys）→ 先開變數
        return m.group(1)
    m = re.match(r"(?i)^(?:the |his |her |their )?([a-z]+)$", r)
    if m:
        n = _單數(m.group(1))
        if n in B.別名:
            return B.別名[n]
    return None


# ── A1 第四十二任【改動】關係量 物／時點 綁定（A1 四十一 發現：「Ana collected 12 more shells than Ben. If Ben collected 30 stones,
#    how many shells…」答 42，應拒）。陳述裡數後面／比較詞後面的物要和所求的物一致（抽法共用 英文樣板_A1四十二.核物：
#    同詞，或查 集合.屬於 是子類），不一致就拒。時點：非時段鍵的子句帶不同時點詞（yesterday／today／last week…）→ 拒。
#    開關 --不要A1四十二綁物（只供兩臂量測）。
_時點詞 = r"\b(?:yesterday|today|tomorrow|tonight|last (?:week|month|year|night|weekend)|this (?:week|month|year|morning|afternoon|evening|weekend)|next (?:week|month|year|weekend))\b"


def _綁定拒(陳述, 問, 有時段):
    """回 拒答理由（字串）或 None"""
    if "--不要A1四十二綁物" in sys.argv:
        return None
    try:            # 物的抽法共用 英文樣板_A1四十二（綁定核對同一套：box of pens、in 1 hour、60 inches tall 都處理過）
        import 英文樣板_A1四十二 as G
        why = G.核物(陳述, 問)
    except Exception:
        why = None
    if why:
        return why
    if not 有時段:
        時們 = {m.lower() for st in 陳述 + [問] for m in re.findall(rf"(?i){_時點詞}", st)}
        if len(時們) > 1:
            return f"時點不一致：{'、'.join(sorted(時們))}"
    return None


def _讀關係(B, 鍵, 體):
    """體＝主詞之後的片語；回 True＝讀成一條等式"""
    sp = B.sp
    體 = 體.strip().rstrip(".")
    體 = re.sub(rf"^(?:only |just |also )?(?:{_動})(?: [a-z]+){{0,4}}? (?=(?:\$?{_數字}|{_K}|\d+%))", "", 體)
    體 = re.sub(rf"^(?:[a-z]+ ){{1,8}}?and (?:{_動}) (?=(?:\$?{_數字}|{_K}|\d+%))", "", 體)   # 前面是沒有數的動作（walked down the street and dropped off 33）
    # 1. N more/less than K (as many X as | the number of X | of) REF
    m = re.match(rf"(?i)^\$?(?P<n>{_數字})(?: [a-z$]+)? (?P<d>more|less|fewer)(?: [a-z]+){{0,3}}? than (?P<k>{_K})(?: (?:as many|as much)(?: [a-z]+)*? as| the (?:number|amount|cans|times)(?: of)?(?: [a-z]+)*? (?:as|that|by|in|of)| of| the)? (?P<ref>.+)$", 體)
    if m:
        k = _k(m.group("k"))
        ref = _解指(B, m.group("ref"))
        if k is None or ref is None or ref == 鍵:
            return False
        n = _值(m.group("n"))
        B.eqs.append(sp.Eq(B.變(鍵), k * B.變(ref) + (n if m.group("d").lower() == "more" else -n)))
        B.用數 += 1 + (1 if re.match(r"\d|(?:two|three|four|five|six|seven|eight|nine|ten) times", m.group("k")) else 0)
        return True
    # 2. P% more/less than REF
    m = re.match(rf"(?i)^(?P<p>{_NUM})% (?P<d>more|less|fewer)(?: [a-z]+){{0,3}}? than (?P<ref>.+)$", 體)
    if m:
        ref = _解指(B, m.group("ref"))
        if ref is None or ref == 鍵:
            return False
        p = _值(m.group("p")) / 100
        B.eqs.append(sp.Eq(B.變(鍵), B.變(ref) * (1 + (p if m.group("d").lower() == "more" else -p))))
        B.用數 += 1
        return True
    # A1 第五十九任【改動】（主 agent 急件：A1五十八-倍數單步-1「Lily has 3 times more stickers than Max」舊答 10＝把 times 當名詞、讀成 +3）：
    #   K times more X than REF → K×REF（依主 agent：照 ×K 讀；×(K+1) 讀法登記爭議）；K times less/fewer → 方向不明，拒。A1五十九=0 → 舊路。
    if __import__("os").environ.get("A1五十九") != "0":
        m = re.match(rf"(?i)^(?P<k>{_數字}) times (?P<d>more|less|fewer|greater|larger|bigger)(?: [a-z]+){{0,3}}? than (?P<ref>.+)$", 體)
        if m:
            if m.group("d").lower() in ("less", "fewer"):
                return False
            k = _k(m.group("k") + " times")
            ref = _解指(B, m.group("ref"))
            if k is None or ref is None or ref == 鍵:
                return False
            B.eqs.append(sp.Eq(B.變(鍵), k * B.變(ref)))
            B.用數 += 1
            return True
    # 3. N more/less X than REF（比較級：taller／older… 為加，shorter／younger… 為減）；省略 than REF → 指回前一個（Riley has 3 fewer.）
    m = re.match(rf"(?i)^\$?(?P<n>{_數字})(?: [a-z]+){{0,3}}? (?P<d>{_加詞}|{_減詞})(?:(?: [a-z]+){{0,3}}? than (?P<ref>.+))?$", 體)
    if m:
        if not m.group("ref") and m.group("d").lower() == "more":
            return False        # A1 第三十二任（外池 Shelby：Today, she earned 3 more＝再多 3 個，不是比昨天多 3）：省略 than 的 more 兩讀，不答
        ref = _解指(B, m.group("ref")) if m.group("ref") else B.前
        if ref is None or ref == 鍵:
            return False
        n = _值(m.group("n"))
        B.eqs.append(sp.Eq(B.變(鍵), B.變(ref) + (n if re.fullmatch(_加詞, m.group("d").lower()) else -n)))
        B.用數 += 1
        return True
    # 4. K as many X as REF／K the number of X REF／K REF's；省略 as REF（her brother has half as much）→ 指回前一個
    m = re.match(rf"(?i)^(?P<k>{_K}) as (?:many|much)(?: [a-z]+)?(?P<ref>)$", 體) or \
        re.match(rf"(?i)^(?P<k>{_K})(?: (?:as many|as much)(?: [a-z]+)*? as| the (?:number|amount)(?: of)?(?: [a-z]+)*? (?:as|that|of)| of| the)? (?P<ref>.+)$", 體)
    if m:
        k = _k(m.group("k"))
        ref = _解指(B, m.group("ref")) if m.group("ref") else B.前
        if k is None or ref is None or ref == 鍵:
            return False
        B.eqs.append(sp.Eq(B.變(鍵), k * B.變(ref)))
        B.用數 += 1 if re.match(r"\d|(?:two|three|four|five|six|seven|eight|nine|ten) times", m.group("k")) else 0
        return True
    # 5. 直接值：(\$)N (X)
    m = re.match(rf"(?i)^\$?(?P<n>{_數字})(?: (?P<x>[a-z]+))?(?: [a-z]+){{0,4}}$", 體)
    if m and len(_數們(體)) == 1 and not re.search(rf"(?i)\b(?:than|as|and|or|times|half|each|per|every|a day|a week|{_加詞}|{_減詞})\b", 體):
        B.eqs.append(sp.Eq(B.變(鍵), _值(m.group("n"))))
        if m.group("x"):
            B.別名.setdefault(_單數(m.group("x")), 鍵)
        B.用數 += 1
        return True
    return False


def _子句們(st):
    st = st.strip().rstrip(".")
    st = re.sub(r"^(?:If|And|But|So|Then|Meanwhile),?\s+", "", st)
    return [x for x in re.split(r",? while |, but |,? and (?=[A-Z])|,? and (?=(?:his|her|their) [a-z]+ (?:has|have|had|is|was)\b)|; ", st) if x.strip()]


def 關係量(q):
    if not _開("關係量"):
        return None
    try:
        B = _帳()
    except Exception:
        return None
    sp = B.sp
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith("?"):
        return None
    if "--不要A1四十三關係量寬" not in sys.argv and __import__("os").environ.get("A1四十三") != "0":
        # A1 第四十三任【改動】：exceed／outnumber／larger／difference 是差的問法，本族所求解析沒接（會落到合計 → NIM 變形
        # 「By how many stickers does Diego's collection exceed Maria's?」答 60，應 36）→ 不收
        if re.search(r"(?i)\b(?:exceed|exceeds|outnumber|outnumbers|larger|bigger|greater|difference|surpass|surpasses)\b", s[-1]):
            return None
        # A1 第四十三任【新增】（NIM 第三輪換說法 關係量-17）：句首情境片語（While working in the orchard,／During a bake sale,）
        # 去掉；「his friend Sarah／her brother Leo」＝同位語，人就是 Sarah／Leo
        s = [re.sub(r"^(?:While|During|At|In|On|After|Before) (?![A-Z][a-z]+ (?:has|had|have)\b)[^,]{3,40}, (?=[A-Z][a-z]+ )", "", x) for x in s[:-1]] + [s[-1]]
        s = [re.sub(r"\b(?:[Hh]is|[Hh]er|[Tt]heir) (?:brother|sister|mother|father|mom|dad|son|daughter|friend|wife|husband|cousin|neighbor|classmate) ([A-Z][a-z]+)\b", r"\1", x) for x in s]
    # 問句可能帶條件「If Bill has 60 toys, how many …?」→ 拆出條件當陳述
    問 = s[-1]
    mi = re.match(r"(?i)^(?:if|given that) (?P<c>[^,]+), (?P<q>(?:how|what).*)$", 問)
    陳述 = s[:-1] + ([mi.group("c")] if mi else [])
    if mi:
        問 = mi.group("q")
    # A1 第三十二任（外池 關係量 拒→錯 17 題收窄）：有移轉／消耗事件（gives／takes away／lost…）、週期（every）、名次（in line）、
    # 量詞（dozen）的題不是「具名變數＝關係式」，交給帳本路；問 same／need／both／until／give 的也不是
    # A1 第三十八任【改動】（讀英文十九回報 變形卡「讀英文十-運算尾-無now不認」誤答 75）：took／takes … from 也是移轉事件，交給帳本路
    if re.search(r"(?i)\b(?:give|gives|gave|giving|away|lose|loses|lost|ate|eats|dozen|dozens|every|in line|in front|behind|spots?|place)\b", " ".join(陳述)) \
            or ("--不要A1三十八樣板" not in sys.argv and re.search(r"(?i)\b(?:took|takes|take|taken|stole|steals|borrowed|borrows)\b(?:\s+\S+){0,3}\s+from\b", " ".join(陳述))) \
            or re.search(r"(?i)\b(?:same|need|needs|both|until|give|gives|place|received)\b", 問):
        return None
    # A1 第五十二任【改動】：問 additional／extra … must／have to V（還要再 V 幾個＝缺口）不是問某人的量
    # （Leo 30、Mia 4 more than half of Leo's、How many additional stamps must Mia buy? 舊答 19，題目沒給目標量 → 應拒）
    if __import__("os").environ.get("A1五十二") != "0" and re.search(r"(?i)\b(?:additional|extra)\b.*\b(?:must|have to|has to)\b", 問):
        return None
    if re.search(r"(?i)\bmoney\b", 問) and not re.search(r"(?i)\$|\bdollars?\b|\bcents?\b", " ".join(陳述)):
        return None
    # A1 第五十六任【改動】（主 agent 急件，NIM 第十輪：Maria is 12, her brother Luis is 5 years younger. How old will the two of them be
    #   together in 3 years? 舊答 19＝沒處理 in 3 years；應 (12＋3)＋(7＋3)＝25）：問句帶時間位移（in N years／N years from now／ago／after N years）
    #   本族的所求只綁「現在」→ 不收（交 年齡差 族／句型改寫56）。A1五十六=0 → 舊版
    if __import__("os").environ.get("A1五十六") != "0" and \
            re.search(rf"(?i)\b(?:in|after) (?:{_數字}|a|one) (?:years?|months?|weeks?|days?)\b|\b(?:{_數字}|a|one) (?:years?|months?|weeks?|days?) (?:ago|from now|later|earlier)\b", 問):
        return None
    有時段 = False
    for st in 陳述:
        if not _數們(st) and not re.search(rf"(?i)\b(?:{_K}|{_加詞}|{_減詞}|as many|as much)\b", st):
            continue      # 沒有數的開場句：只記角色，不進算式（使用者示範拆解 例二）
        for 子 in _子句們(st):
            子 = 子.strip()
            mt =re.match(rf"^(?:{_時段}),?\s+(?:(?:he|she|they|[A-Z][a-z]+) )?(?P<rest>.*)$", 子)
            if mt:
                有時段 = True
                鍵 = (mt.group("slot") or mt.group("slot2") or mt.group("slot3")).lower()
                體 = mt.group("rest")
            else:
                # 子集句：「5 more than half the cows are black」
                mz = re.match(rf"(?i)^(?P<e>.+?) (?:of )?(?:the |his |her )?(?P<x>[a-z]+) (?:are|were|is) (?P<adj>[a-z]+)$", 子)
                if mz and re.search(rf"{_數字}|{_K}", mz.group("e")) and _單數(mz.group("x")) in B.別名:
                    鍵 = mz.group("adj") + " " + _單數(mz.group("x"))
                    B.子集.add(鍵)
                    體 = mz.group("e") + " the " + mz.group("x")
                    體 = re.sub(r"\bthe the\b", "the", 體)
                    if not _讀關係(B, 鍵, 體):
                        return None
                    B.前 = 鍵
                    continue
                ms = re.match(r"^(?P<s>(?:(?:Mr|Mrs|Ms|Dr)\. )?[A-Z][a-z]+'s [a-z]+|(?:Mr\.|Mrs\.|Ms\.) [A-Z][a-z]+|(?:[Hh]is|[Hh]er|[Tt]heir) (?:brother|sister|mother|father|mom|dad|son|daughter|friend|wife|husband|cousin)|[A-Z][a-z]+(?: [A-Z][a-z]+)?|He|She|They|It)\b(?P<rest>.*)$", 子)
                if not ms:
                    return None
                主 = ms.group("s")
                if 主 in ("He", "She", "They", "It"):
                    if B.前 is None:
                        return None
                    鍵 = B.主 if 主 in ("He", "She") and B.主 else B.前
                    # 代名詞後面又是新量 → 主詞已有值時不覆寫
                    if 鍵 in B.有值:
                        return None
                else:
                    鍵 = re.sub(r"^(?:Mr|Mrs|Ms|Dr)\. ", "", 主)
                    鍵 = 鍵[0].lower() + 鍵[1:] if re.match(r"(?:His|Her|Their) ", 鍵) else 鍵
                    if 主.split()[0] in _非名 and not re.match(r"(?i)(?:his|her|their) ", 主) and 主 not in B.名:
                        return None
                    B.主 = 鍵
                體 = ms.group("rest").strip()
                if 鍵 in B.有值:          # 同一個具名量已經有式子 → 不覆寫（多半是時間點變化，留給帳本路）
                    return None
            if not _讀關係(B, 鍵, 體):
                return None
            B.有值.add(鍵)
            B.前 = 鍵
    if not B.序:
        return None
    if _綁定拒(陳述, 問, 有時段):        # A1 第四十二任【改動】物／時點 綁定
        return None
    # A1 第四十三任【改動】族內綁人：陳述裡出現的人名（by Dan／than Dan／Dan's）都要是有式子的具名變數；
    # 換人反例「Zoltan collected 40 shells while Eve collected 6 more than half the shells collected by Dan」原答 66 → 拒
    if "--不要A1四十三關係量綁人" not in sys.argv and __import__("os").environ.get("A1四十三") != "0":
        有名 = {re.sub(r"['’]s$", "", w) for k in B.名 for w in k.split() if w[:1].isupper()}
        文 = " ".join(陳述)
        for n in set(re.findall(r"\b[A-Z][a-z]+\b", 文)):
            if n not in _非名 and n not in 有名 and n not in ("Mr", "Mrs", "Ms", "Dr") and \
                    re.search(rf"\b(?:by|than|as) {n}\b|\b{n}['’]s [a-z]+ (?:is|was|are|were|has|had)\b|\b{n} and [A-Z][a-z]+\b|\b[A-Z][a-z]+ and {n}\b", 文):
                return None
    # ── 所求解析：問句＝前文具名變數組成的式子 ──
    ql = 問.lower()
    所求, 結構 = None, None
    名們 = [k for k in B.序 if k[0].isupper() and k in 問]
    if __import__("os").environ.get("A1五十三") != "0":
        # A1 第五十三任【改動】（主 agent 急件，讀英文三七查到 NIM 倍鏈-反1#2：Sofia picked 7 apples yesterday. Today, she picked twice as many.
        #   問 Sofia … today → 舊答 7（問句綁到 Sofia、沒綁 today）；應 14）：時段變數（today／yesterday／this week…）在問句裡 → 所求＝那個時段；
        #   問句的時段詞不是變數、而前文有時段變數 → 綁不清 → 不答
        _時RX = r"today|yesterday|tomorrow|tonight|this (?:morning|afternoon|evening|week|month|year)|last (?:night|week|month|year)|next (?:week|month|year)"
        時們 = [k for k in B.序 if re.fullmatch(_時RX, k.lower())]
        問時 = re.findall(rf"\b(?:{_時RX})\b", ql)
        if 時們 and 問時:
            中 = [k for k in 時們 if k.lower() in 問時]
            if len(中) != 1 or len(set(問時)) != 1:
                return None
            v = B.名[中[0]]
            return _ok(v, f"短句：具名變數 {'、'.join(B.序)}；等式 {len(B.eqs)} 條", f"所求解析：問句的時段 {中[0]}＝{v}")
    m差 = re.search(r"how (?:many|much) more\b.*?\b(?:does|did|do|will|is|was) (?P<a>[A-Z][a-z]+)\b.*\bthan (?P<b>[A-Z][a-z]+)", 問)
    m不 = re.search(r"\b(?:not|aren't|weren't|isn't) (?P<adj>[a-z]+)\?$", 問)
    if re.search(r"\b(?:percent|percentage|ratio|fraction|each|per|left|remain|remaining|change|times)\b|%", ql):
        return None       # 每份／比例／剩下（花掉）等所求結構，本族還沒接
    if "average" in ql or "mean" in ql.split():
        鍵們 = 名們 if len(名們) >= 2 else [k for k in B.序 if k not in B.子集]
        所求, 結構 = sum(B.名[k] for k in 鍵們) / len(鍵們), "平均：(" + "＋".join(鍵們) + f")÷{len(鍵們)}"
    elif m差 and m差.group("a") in B.名 and m差.group("b") in B.名:
        所求, 結構 = B.名[m差.group("a")] - B.名[m差.group("b")], f"差：{m差.group('a')}−{m差.group('b')}"
    elif re.search(r"\b(?:more|fewer|less|longer|shorter|older|younger|taller|heavier|lighter|difference|differ|than|compared)\b", ql):
        # A1 第三十二任（主 agent 緊急：外池 Kate 223／John 388 問 how many more → 答 388）：問句是差／比較，
        # 但不是上面讀得懂的「how many more … A … than B」→ 不答（原本掉進下面的 具名量／總量）
        return None
    elif m不:
        子 = [k for k in B.序 if k.startswith(m不.group("adj") + " ")]
        if len(子) != 1:
            return None
        全 = B.別名.get(子[0].split(" ", 1)[1])
        if 全 is None:
            return None
        所求, 結構 = B.名[全] - B.名[子[0]], f"剩下：{全}（全部）−{子[0]}"
    elif len(名們) >= 2 or re.search(r"\b(?:total|altogether|together|combined|in all|both|over the (?:two|three|\d+) days|all \d+|the \d+ (?:men|women|people|boys|girls)|the (?:two|three|four) (?:of them|boys|girls|men|women|days))\b|\bsum\b", ql):
        if len(名們) >= 2:
            鍵們 = 名們
        else:
            鍵們 = [k for k in B.序 if k not in B.子集]
        所求, 結構 = sum(B.名[k] for k in 鍵們), "總量：" + "＋".join(鍵們)
    else:
        if len(名們) == 1:
            所求, 結構 = B.名[名們[0]], f"具名量：{名們[0]}"
        else:
            m1 = re.search(r"\b(?:does|did|do|will|is|was|are|were|has|have)(?: the)? ([A-Z][a-z]+)\b", 問)
            if not m1 or m1.group(1) not in B.名:
                return None
            所求, 結構 = B.名[m1.group(1)], f"具名量：{m1.group(1)}"
    # 每個數都要被吃掉（問句裡的數只准是份數詞，如 the 2 men / over the two days）
    問數 = len(_數們(問))
    if B.用數 != len(_數們(q)) - 問數:
        return None
    if 問數 and not re.search(rf"(?i)\b(?:the|all|over the) {_數字} (?:men|women|people|boys|girls|days|of them)\b", 問):
        return None
    try:
        sol = sp.solve(B.eqs, list(B.名.values()), dict=True)
    except Exception:
        return None
    if len(sol) != 1:
        return None
    v = sp.nsimplify(所求.subs(sol[0]))
    if v.free_symbols:
        return None
    v = Fraction(str(v))
    if v <= 0:
        return None
    if __import__("os").environ.get("A1五十一") != "0":
        # A1 第五十一任【改動】主答欄真錯（NIM 第四輪）：
        # ① 關係量-換物-3「Eva has three times as many pencils as Ben. Ben has 4 erasers. How many pencils …」舊答 16（4 erasers 當成 Ben 的 pencils）：
        #    問的物 X 出現在「as many X as」，錨點句「has N Y」的 Y（數字後緊接的名詞）≠ X → 物沒綁上，拒。
        # ② 關係量-同位語#3「Dana found 7 more than half the screws found by Ryan(15)」解出 14.5 個：可數物件由關係解出非整數
        #    ＝題目自相矛盾（主 agent 12-04 11:0x 裁定：關係網解出非整數 → 拒＋通報，不捨去）。
        mx = re.search(r"(?i)\bhow many ([a-z]+)", 問)
        if mx:
            X = _單數(mx.group(1).lower())
            文 = " ".join(陳述)
            if re.search(rf"(?i)\bas (?:many|much) {re.escape(mx.group(1).lower())}\b", 文):
                for m in re.finditer(r"(?i)\b(?:has|have|had|owns|owned|got|bought|collected)\s+(\d+(?:\.\d+)?)\s+([a-z]+)(?=\s*(?:[.,;]|$|\bin\b|\bon\b|\bat\b))", 文):
                    if _單數(m.group(2).lower()) != X:
                        return None
            可數 = not re.fullmatch(r"(?:dollar|cent|hour|minute|second|day|week|month|year|mile|meter|kilometer|foot|feet|inch|pound|ounce|gram|kilogram|liter|gallon|cup|point|degree|percent)", X)
            if 可數 and v.denominator != 1:
                return None
            for k in (B.序 if 可數 else ()):
                try:
                    x = Fraction(str(sp.nsimplify(B.名[k].subs(sol[0]))))
                except Exception:
                    continue
                if x.denominator != 1:
                    return None
    式 = "；".join(f"{k}＝{sp.nsimplify(B.名[k].subs(sol[0]))}" for k in B.序)
    return _ok(v, f"短句：具名變數 {'、'.join(B.序)}；等式 {len(B.eqs)} 條", f"解：{式}", f"所求解析：{結構}＝{v}")


族們 = (("屬性個數", 屬性個數), ("百分比補集", 百分比補集), ("每期模擬", 每期模擬), ("年齡差", 年齡差), ("關係量", 關係量))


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


if __name__ == "__main__":
    for x in sys.argv[1:]:
        if not x.startswith("--"):
            print(試(x))
