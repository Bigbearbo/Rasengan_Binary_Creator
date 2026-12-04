# -*- coding: utf-8 -*-
r"""A1 第五十九任【新增】：繼承缺口 401「都不對」第四輪（剩 133 題；按骨架分群：關係鏈代入／來源合計扣損／分數其餘／率×量合計／取整裝箱／百分比…）。

掛法：英文樣板_A1四十七.試 尾端 `_說法們59()`（第五十八任說法之後；前面全部說法都拒時才試）→ 本檔 說法們（每個說法掛進原族）。
開關：環境變數 A1五十九=0 全關（回第五十八任）；--不要A1四十七<說法名或族名> 關單一說法。
每個說法 docstring：手拆（原句 → 短句與變數 → 等式 → 答）＋分歧（程式原本卡在哪）＋綁定（什麼樣的句子才收，其餘一律 None＝不答）。
學的是句型（說法），不是題目：綁定只看句型骨架，名詞、人名、數字都可以換（見 分層\變形卡\A1五十九_新說法.jsonl 換說法換數字卡＋反例）。
共用守則：全題每個數都要用掉（_全用）；物名對不上 → 拒；算出非正／可數非整 → 不答。
"""
import os, re, sys, math
from fractions import Fraction
import 英文樣板_A1四十九 as C

_我 = "A1線第五十九任"
_N = C._N
_ok, _拒, _F, _數位, _句, _拆, _幹 = C._ok, C._拒, C._F, C._數位, C._句, C._拆, C._幹
_t, _倍, _全用, _整正 = C._t, C._倍, C._全用, C._整正


def _同(a, b):
    """單複數同一個名詞（含 shelf／shelves、knife／knives、leaf／leaves）。"""
    def f(w):
        w = w.lower()
        return w[:-3] + "f" if w.endswith("ves") and len(w) > 4 else w
    return C._同(a, b) or C._同(f(a), f(b))
_倍RX = C._倍RX
_名 = r"[A-Z][a-z]+"
_詞數 = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
        "twelve": 12, "twenty": 20}
_序 = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6}


def 全關59():
    return os.environ.get("A1五十九") == "0"


def _數詞(s):
    s = s.lower()
    return Fraction(_詞數[s]) if s in _詞數 else _F(s)


def _拆2(q):
    p = _拆(_t(q))
    return p if p else (None, None)


# ─────────────── ① 年份鏈：序數物件之間「早／晚 D 年」，一個錨定年份 → 問另一個的年份 ───────────────
def 年份鏈(q):
    """手拆（train-1990）：The first car, made in 1970, was made 10 years earlier than the second car｜The third car was manufactured 20 years later after the second car
    → 第二＝1970＋10＝1980；第三＝1980＋20＝2000。分歧：序數物件（first／second／third car）當成「人」的關係網沒有，年份錨點在同位語 made in 1970。
    綁定：恰一個錨點 the ORD X, (made|built|manufactured) in YYYY 或 The ORD X was made in YYYY；其餘每句恰兩個序數＋D years earlier/later/before/after；
    開頭可有「N X」總數（要等於序數物件個數）；問句 year … the ORD X；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    mq = re.search(r"(?i)\byear\b.*?\bthe (first|second|third|fourth|fifth|sixth) ([a-z]+)", 問)
    if not mq or _數位(問):
        return None
    X = mq.group(2)
    錨 = list(re.finditer(rf"(?i)\bthe (first|second|third|fourth|fifth|sixth) ([a-z]+),? (?:was )?(?:made|built|manufactured|produced|founded) in (\d{{4}})\b", 全))
    if len(錨) != 1 or not _同(錨[0].group(2), X):
        return None
    值 = {錨[0].group(1).lower(): Fraction(錨[0].group(3))}
    spans = [錨[0].span(3)]
    關 = []
    for s in _句(全):
        md = re.search(r"\b(\d+) years? (earlier|later|before|after)\b", s)
        序們 = re.findall(r"(?i)\bthe (first|second|third|fourth|fifth|sixth) ([a-z]+)", s)
        if not md:
            continue
        if len(re.findall(r"\b\d+ years?\b", s)) != 1 or len(序們) != 2 or not all(_同(x, X) for _, x in 序們):
            return None
        d = Fraction(md.group(1)) * (-1 if md.group(2) in ("earlier", "before") else 1)
        關.append((序們[0][0].lower(), 序們[1][0].lower(), d))
        i = 全.index(s)
        spans.append((i + md.start(1), i + md.end(1)))
    if not 關:
        return None
    for _ in range(len(關) + 1):
        for a, b, d in 關:
            if b in 值 and a not in 值:
                值[a] = 值[b] + d
            elif a in 值 and b not in 值:
                值[b] = 值[a] - d
    物們 = {x for a, b, _ in 關 for x in (a, b)}
    mn = next((m for m in [re.match(rf"(\d+) (?:[a-z]+ ){{0,2}}?([a-z]+)\b(?<={w})", 全) for w in (X, X + "s", X + "es")] if m), None)
    if mn and _同(mn.group(2), X):
        if Fraction(mn.group(1)) != len(物們):
            return None
        spans.append(mn.span(1))
    if not _全用(全, spans):
        return None
    k = mq.group(1).lower()
    if k not in 值:
        return None
    return _ok(值[k], [f"{a}＝{b}{'+' if d > 0 else ''}{d}" for a, b, d in 關] + [f"{k}＝{值[k]}"])


# ─────────────── ② 來源合計扣損：from 各來源 N X（as did 另一位＝再一份）－ 打破／掉了 → 剩 ───────────────
def 來源合計扣損(q):
    """手拆（train-3161）：from the family's 4 chickens｜got 4 eggs from Gertrude and 3 eggs from Blanche｜Nancy laid 2 eggs as did Martha（Martha 也 2）｜dropped 2 eggs
    → 4＋3＋2＋2＝11，11－2＝9。分歧：「X laid N as did Y」＝Y 也 N，沒有族把 as did 展成第二份；來源總數 4 只是核對用。
    綁定：來源總數句 N 來源（chickens／hens／cows／trees…）＝具名來源個數；每份 N X from NAME 或 NAME laid/gave/produced N X (as did NAME)；
    損失句 dropped/broke/lost/cracked N X（可無）；問 how many X did/does P have (left|in total|altogether)；物名全對、全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    mq = re.search(r"(?i)how many ([a-z]+) (?:did|does) (?:[A-Z][a-z]+|he|she) (?:have|end up with)(?: left| in total| altogether)?\?", 問)
    if not mq or _數位(問):
        return None
    X = mq.group(1)
    mc = re.search(r"\b(\d+) (chickens|hens|cows|goats|trees|ducks|bees|hives|plants|gardens|farms)\b", 全)
    if not mc:
        return None
    spans = [mc.span()]
    名們, 加 = [], []
    for m in re.finditer(rf"\b(\d+) ([a-z]+) from ({_名})\b", 全):
        if not _同(m.group(2), X):
            return None
        名們.append(m.group(3)); 加.append(Fraction(m.group(1))); spans.append(m.span())
    for m in re.finditer(rf"\b({_名}) (?:laid|gave|produced|made) (\d+) ([a-z]+)(?:,? as did ({_名}))?", 全):
        if not _同(m.group(3), X):
            return None
        名們.append(m.group(1)); 加.append(Fraction(m.group(2)))
        if m.group(4):
            名們.append(m.group(4)); 加.append(Fraction(m.group(2)))
        spans.append(m.span())
    減 = []
    for m in re.finditer(r"\b(?:dropped|broke|lost|cracked|spilled) (\d+) ([a-z]+)", 全):
        if not _同(m.group(2), X):
            return None
        減.append(Fraction(m.group(1))); spans.append(m.span())
    if len(名們) < 3 or len(set(名們)) != len(名們) or Fraction(mc.group(1)) != len(名們) or not _全用(全, spans):
        return None
    v = sum(加) - sum(減)
    if v <= 0:
        return None
    return _ok(v, ["來源 " + "＋".join(map(str, 加)), f"扣 {sum(減)}", f"＝{v}"])


# ─────────────── ③ 單帳給倍還半：P has N；別人給 P K 倍她現有的量；P 再給回 f 的新總數 ± d ───────────────
def 給倍還分(q):
    """手拆（train-452）：Emily has 6 marbles｜Megan gives Emily double the number she has（＋12 → 18）｜Emily then gives Megan back half of her new total plus 1（－(9＋1)）→ 8。
    分歧：「double the number she has」以現有量為基準、「half of her new total plus 1」以新總數為基準；單帳鏈沒有這兩個說法。
    綁定：首句 P has N X；事件句只認 ① NAME gives P K the number/amount she has ② P (then) gives NAME (back) f of her (new) total (plus|minus d)；
    問 how many X does P have now；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m0 = re.match(rf"({_名}) has (\d+) ([a-z]+)\.", 全)
    if not m0:
        return None
    P, X = m0.group(1), m0.group(3)
    mq = re.search(rf"(?i)how many ([a-z]+) does {P} have now\?", 問)
    if not mq or not _同(mq.group(1), X):
        return None
    cur = Fraction(m0.group(2))
    spans = [m0.span()]
    步 = [f"起 {cur}"]
    事 = []
    for m in re.finditer(rf"\b{_名} gives {P} ({_倍RX}) the (?:number|amount) (?:she|he) has\b", 全):
        事.append((m.start(), "加", m))
    for m in re.finditer(rf"\b{P} (?:then )?gives {_名} (?:back )?({_倍RX}) of (?:her|his) (?:new )?total(?: (plus|minus) (\d+))?", 全):
        事.append((m.start(), "減", m))
    if not 事:
        return None
    for _, k, m in sorted(事, key=lambda x: x[0]):
        if k == "加":
            cur += _倍(m.group(1)) * cur
        else:
            d = _倍(m.group(1)) * cur + (Fraction(m.group(3)) if m.group(2) == "plus" else -Fraction(m.group(3)) if m.group(2) else 0)
            cur -= d
        spans.append(m.span()); 步.append(f"→ {cur}")
    if not _全用(全, spans) or not _整正(cur):
        return None
    return _ok(cur, 步)


# ─────────────── ④ 倍差巢狀：A got K as many as B, who got K2 as many as D more than C got ───────────────
def 倍差巢狀(q):
    """手拆（train-458）：Marcy got 3 times as many votes as Barry｜Barry, who got twice as many as 3 more than the number of votes Joey got｜Joey got 8 votes
    → Barry＝2×(8＋3)＝22，Marcy＝3×22＝66。分歧：「K as many as D more than the number of X C got」（先加差再乘倍）是 who 子句裡的巢狀，關係網沒讀。
    綁定：A V K as many X as B, who V K2 as many as D (more|fewer|less) than the number of X C V；C V N X；問 how many X did A／B V；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    V = r"(?:got|had|received|collected|scored|won|earned)"
    m = re.search(rf"\b({_名}) {V} ({_倍RX}) as many ([a-z]+) as ({_名}), who {V} ({_倍RX}) as many as (\d+) (more|fewer|less) than the number of ([a-z]+) ({_名}) {V}\b", 全)
    if not m or not _同(m.group(3), m.group(8)):
        return None
    A_, B_, Cn = m.group(1), m.group(4), m.group(9)
    mn = re.search(rf"\b{Cn} {V} (\d+) ([a-z]+)", 全)
    if not mn or not _同(mn.group(2), m.group(3)):
        return None
    mq = re.search(rf"(?i)how many ([a-z]+) did ({_名}) (?:get|have|receive|collect|score|win|earn)\?", 問)
    if not mq or not _同(mq.group(1), m.group(3)) or _數位(問):
        return None
    c = Fraction(mn.group(1))
    d = Fraction(m.group(6)) * (1 if m.group(7) == "more" else -1)
    b = _倍(m.group(5)) * (c + d)
    a = _倍(m.group(2)) * b
    if not _全用(全, [m.span(), mn.span()]):
        return None
    v = {A_: a, B_: b, Cn: c}.get(mq.group(2))
    if v is None or not _整正(v):
        return None
    return _ok(v, [f"{B_}＝{_倍(m.group(5))}×({c}{'+' if d > 0 else ''}{d})＝{b}", f"{A_}＝{_倍(m.group(2))}×{b}＝{a}"])


# ─────────────── ⑤ 年齡倍鏈：P1 N 歲；下一位＝K times younger than（÷K）／K times her age（×K），代名詞指前一位 ───────────────
def 年齡倍鏈(q):
    """手拆（train-1047）：Eddie is 92 years old｜Becky is currently 4 times younger than he is（92÷4＝23）｜Irene, is 2 times her age（2×23）→ 46。
    分歧：「K times younger than」＝÷K（依標答的讀法），代名詞 he／her 指前一句的人；關係網沒有 times younger。
    綁定：首句 NAME is N years old；之後每句恰一個「NAME is (currently) K times younger than (he|she|him|her|前一位) (is)」或「NAME,? is K times (his|her) age／K times as old as (him|her|前一位)」；
    鏈中每句都指前一位；問 How old is 最後一位；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    mq = re.fullmatch(rf"How old is ({_名})\?", 問)
    if not mq:
        return None
    s = _句(全)
    m0 = re.search(rf"\b({_名}) is (\d+) years old\.?$", s[0])
    if not m0 or len(s) < 3:
        return None
    前, v = m0.group(1), Fraction(m0.group(2))
    步 = [f"{前}＝{v}"]
    for x in s[1:]:
        m1 = re.search(rf"\b({_名}) is (?:currently |now )?({_倍RX}) younger than (he|she|him|her|{_名})(?: is)?\.?$", x)
        m2 = re.search(rf"\b({_名}),? is (?:currently |now )?(?:({_倍RX}) (?:his|her) age|({_倍RX}) as old as (him|her|{_名}))\.?$", x)
        if m1 and not m1.group(2).endswith("%"):
            if m1.group(3)[0].isupper() and m1.group(3) != 前:
                return None
            k = _倍(m1.group(2))
            if k <= 1:
                return None
            v, 前 = v / k, m1.group(1)
        elif m2:
            k = _倍(m2.group(2) or m2.group(3))
            if m2.group(4) and m2.group(4)[0].isupper() and m2.group(4) != 前:
                return None
            v, 前 = v * k, m2.group(1)
        else:
            return None
        if len(_數位(x)) != 1:
            return None
        步.append(f"{前}＝{v}")
    if mq.group(1) != 前 or not _整正(v):
        return None
    return _ok(v, 步)


# ─────────────── ⑥ 每日一份週期耗盡：每天一份；每 N 週用完一個；用完一個要 W 單位 → 每份 W÷(天數) ───────────────
def 週期用完每份(q):
    """手拆（train-297）：fills out the daily crossword every day｜uses up a pencil every 2 weeks（14 天）｜takes him 1050 words to use up a pencil → 每份 1050÷14＝75。
    分歧：「every 2 weeks」要換成天數（每天一份），再把總量平分到每份；量綱鏈沒有「用完一個」的週期。
    綁定：有 every day／daily；uses up a/one T ... every N (weeks|days)；takes (him|her) W U to use up a/one T；問 How many U are in each …；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全 or not re.search(r"\b(?:every day|daily)\b", 全):
        return None
    m1 = re.search(r"\buses? up (?:a|one) ([a-z]+)\b.*?\bevery (\d+) (weeks?|days?)\b", 全)
    if not m1:
        return None
    T = m1.group(1)
    m2 = re.search(rf"\btakes (?:him|her|them) (\d+) ([a-z]+) to use up (?:a|one) {T}\b", 全)
    mq = re.search(r"(?i)how many ([a-z]+) are in each\b", 問)
    if not m2 or not mq or mq.group(1) != m2.group(2) or _數位(問):
        return None
    天 = Fraction(m1.group(2)) * (7 if m1.group(3).startswith("week") else 1)
    if not _全用(全, [m1.span(2), m2.span(1)]):
        return None
    v = Fraction(m2.group(1)) / 天
    if not _整正(v):
        return None
    return _ok(v, [f"天數 {天}", f"{m2.group(1)}÷{天}＝{v}"])


# ─────────────── ⑦ 架子堆疊取整：每層 a 個高 × b 疊並排 → 需要 ⌈N÷(a×b)⌉ 層 ───────────────
def 堆疊取整(q):
    """手拆（train-1384）：needs to stack 60 pots｜On each shelf, he can stack 5 pots vertically and 3 sets of vertically stacked pots side-by-side（每層 15）→ 60÷15＝4。
    分歧：「a 個直疊 × b 組並排」是兩個率相乘成每層容量，再取整求層數；裝箱族只認單一「holds N」。
    綁定：needs to (stack|store|place|fit) N X；On each S, (he|she|they) can (stack|fit|place) a X (vertically|high)? and b (sets|stacks|rows|columns) … (side-by-side|side by side|next to each other)；
    問 How many S (does|do|will) … need；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\bneeds? to (?:stack|store|place|fit|put) (\d+) ([a-z]+)", 全)
    m2 = re.search(r"\b[Oo]n each ([a-z]+), (?:he|she|they|[A-Z][a-z]+) can (?:stack|fit|place|put) (\d+) ([a-z]+)(?: vertically| high| tall)? and (\d+) (?:sets|stacks|rows|columns)\b[^.]*?\b(?:side-by-side|side by side|next to each other)", 全)
    if not m1 or not m2 or not _同(m1.group(2), m2.group(3)):
        return None
    mq = re.search(r"(?i)how many ([a-z]+) (?:does|do|will) [^?]*\bneed\b", 問)
    if not mq or not _同(mq.group(1), m2.group(1)) or _數位(問):
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    每 = Fraction(m2.group(2)) * Fraction(m2.group(4))
    v = math.ceil(Fraction(m1.group(1)) / 每)
    return _ok(Fraction(v), [f"每{m2.group(1)} {每}", f"⌈{m1.group(1)}÷{每}⌉＝{v}"])


# ─────────────── ⑧ 一瓶用 K 次：頻率×期數＝用次；⌈用次÷K⌉ 瓶 × 單價 ───────────────
_頻 = {"once": 1, "twice": 2, "thrice": 3}


def 一瓶多次花費(q):
    """手拆（train-1681）：can wash his car with 1 bottle of soap 4 times｜each bottle costs $4｜washes his car once a week for 20 weeks（20 次）→ ⌈20÷4⌉＝5 瓶 × 4＝20。
    分歧：一個容器可用 K 次＋週期頻率×期數，再取整買瓶；量綱鏈沒有「一瓶 K 次」。
    綁定：can V … with 1 (bottle|tube|box|bag|can|jar|pack) of … K times；each 容器 costs P；(once|twice|N times) a U for W Us；問 how much does … spend；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\bcan ([a-z]+) [^.,]*? with (?:1|one|a) (bottle|tube|box|bag|can|jar|pack|container) of [a-z ]+? (\d+) times\b", 全)
    if not m1:
        return None
    m2 = re.search(rf"\b[Ee]ach {m1.group(2)} costs (\d+(?:\.\d+)?)\b", 全)
    m3 = re.search(r"\b(once|twice|thrice|\d+ times) (?:a|per|every) (week|day|month)\b for (\d+) (weeks|days|months)\b", 全)
    if not m2 or not m3 or not m3.group(4).startswith(m3.group(2)):
        return None
    if not re.search(r"(?i)how much (?:money )?(?:does|will|did) [^?]* spend\b", 問) or _數位(問):
        return None
    if not _全用(全, [m1.span(), m2.span(1), m3.span()]):
        return None
    f = _頻.get(m3.group(1)) or Fraction(m3.group(1).split()[0])
    次 = f * Fraction(m3.group(3))
    瓶 = math.ceil(次 / Fraction(m1.group(3)))
    v = 瓶 * _F(m2.group(1))
    return _ok(v, [f"用 {次} 次", f"⌈{次}÷{m1.group(3)}⌉＝{瓶} {m1.group(2)}", f"×{m2.group(1)}＝{v}"])


# ─────────────── ⑨ 多人各帶 N 個 K 面骰 → 總面數 ───────────────
def 骰面合計(q):
    """手拆（train-1804）：Tom and Tim both brought 4, six-sided dice → 每人 4 顆 × 6 面 × 2 人＝48。
    分歧：six-sided 是「每顆面數」藏在複合形容詞裡，both 表示每人各 4 顆。
    綁定：NAME (, NAME)* and NAME (both|each|all) (brought|have|has|own|bought) N,? K-sided dice；問 how many (total )?sides；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m = re.search(rf"\b({_名}(?:, {_名})*,? and {_名}) (?:both|each|all) (?:brought|have|own|bought|got) (\d+),? ([a-z]+|\d+)-sided (?:dice|die)\b", 全)
    if not m or not re.search(r"(?i)how many (?:total )?sides\b", 問) or _數位(問):
        return None
    人 = len(re.findall(_名, m.group(1)))
    try:
        k = _數詞(m.group(3))
    except Exception:
        return None
    if not _全用(全, [m.span()]):
        return None
    v = 人 * Fraction(m.group(2)) * k
    return _ok(v, [f"{人} 人 × {m.group(2)} 顆 × {k} 面＝{v}"])


# ─────────────── ⑩ 倍數油耗行程：B 的車 K 倍 A 的 mpg；D 英里要幾加侖 ───────────────
def 倍油耗行程(q):
    """手拆（train-1843）：Darlene's car gets 20 miles/gallon｜Martha's car gets half as many miles per gallon as Darlene's car（10）｜300-mile trip → 300÷10＝30。
    分歧：mpg 的倍數關係＋「D-mile trip」複合形容詞裡的距離；量綱鏈沒把倍數 mpg 接上。
    綁定：A's car gets M miles (per|/) gallon；B's car gets K as many miles per gallon as A's car；問 How many gallons does B's car (require|need|use) … D-mile trip；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(rf"\b({_名})'s car gets (\d+(?:\.\d+)?) miles(?: per |/)gallon\b", 全)
    m2 = re.search(rf"\b({_名})'s car gets ({_倍RX}) as many miles per gallon as ({_名})'s car\b", 全)
    if not m1 or not m2 or m2.group(3) != m1.group(1):
        return None
    mq = re.search(rf"(?i)how many gallons (?:does|will) ({_名})'s car (?:require|need|use) [^?]*?\b(\d+)-mile trip\?", 問)
    if not mq or mq.group(1) != m2.group(1):
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    mpg = _倍(m2.group(2)) * _F(m1.group(2))
    v = Fraction(mq.group(2)) / mpg
    return _ok(v, [f"{m2.group(1)} mpg＝{mpg}", f"{mq.group(2)}÷{mpg}＝{v}"])


# ─────────────── ⑪ 總花費扣零件 → 工時：(T − n×p) ÷ 工資率，換成問的時間單位 ───────────────
def 工時反推(q):
    """手拆（train-2904）：spent 220 dollars to fix his car｜2 parts that cost 20 dollars each（40）｜labor cost .5 dollars a minute → (220−40)÷0.5＝360 分＝6 小時。
    分歧：總額扣零件得工錢，再除以每分鐘工資、換成小時；沒有族收「labor cost r a minute」反推工時。
    綁定：spent T (dollars)? to (fix|repair) …；n parts? that cost p (dollars)? each；labor cost r (dollars)? (a|per) (minute|hour)；問 How many (hours|minutes) did … work；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\bspent (\d+(?:\.\d+)?)(?: dollars)? to (?:fix|repair) ", 全)
    m2 = re.search(r"\b(\d+) parts? that cost (\d+(?:\.\d+)?)(?: dollars)? each\b", 全)
    m3 = re.search(r"\blabor cost (\d+(?:\.\d+)?)(?: dollars)? (?:a|an|per) (minute|hour)\b", 全)
    mq = re.search(r"(?i)how many (hours|minutes) did [^?]* work\?", 問)
    if not (m1 and m2 and m3 and mq) or _數位(問):
        return None
    if not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    工錢 = _F(m1.group(1)) - Fraction(m2.group(1)) * _F(m2.group(2))
    if 工錢 <= 0:
        return None
    t = 工錢 / _F(m3.group(1))
    if m3.group(2) == "minute" and mq.group(1) == "hours":
        t /= 60
    elif m3.group(2) == "hour" and mq.group(1) == "minutes":
        t *= 60
    return _ok(t, [f"工錢 {工錢}", f"時間 {t} {mq.group(1)}"])


# ─────────────── ⑫ 那量的分數＋兩者合併：一份 a；第二份 f×a；第三份＝前兩份合計 → 全部 ───────────────
def 那量合併(q):
    """手拆（train-302）：One present needs 2 square feet｜The second present needs 3/4 of that amount（1.5）｜The third present needs the same amount as both other presents put together（3.5）→ 7。
    分歧：「the same amount as both other X put together」＝前兩份之和；關係網沒有「both other」。
    綁定：One X needs a U；The second X needs (f|K times) (of )?that amount；The third X needs the same amount as both (other|of the other) X (put together|combined)；問 … for all 3 X；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\b[Oo]ne ([a-z]+) needs (\d+(?:\.\d+)?) ([a-z ]+?)(?: of [a-z ]+)?(?: to [a-z]+)?\.", 全)
    m2 = re.search(rf"\b[Tt]he second ([a-z]+) needs ({_倍RX}) (?:of )?that amount\b", 全)
    m3 = re.search(r"\b[Tt]he third ([a-z]+) needs the same amount as both (?:of the )?other ([a-z]+) (?:put together|combined)\b", 全)
    if not (m1 and m2 and m3) or not (_同(m1.group(1), m2.group(1)) and _同(m1.group(1), m3.group(1)) and _同(m1.group(1), m3.group(2))):
        return None
    mq = re.search(r"(?i)\bfor all (\d+) ([a-z]+)\?", 問)
    if not mq or mq.group(1) != "3" or not _同(mq.group(2), m1.group(1)):
        return None
    sp = [m1.span(), m2.span(), m3.span()]
    mn = re.search(rf"\b(3) [a-z ]*?{m1.group(1)}", 全)
    if mn:
        sp.append(mn.span(1))
    if not _全用(全, sp):
        return None
    a = _F(m1.group(2))
    b = _倍(m2.group(2)) * a
    v = a + b + (a + b)
    return _ok(v, [f"{a}＋{b}＋({a}＋{b})＝{v}"])


# ─────────────── ⑬ 房數×每房牆 × 其餘分數：N-room house with W walls in each room；paints f …, the rest … ───────────────
def 房牆其餘(q):
    """手拆（train-1356）：a ten-bedroom house with 8 walls in each room｜paints 3/5 of the rooms green and the rest purple → 其餘房 10×2/5＝4 × 8＝32。
    分歧：房數藏在 ten-bedroom（複合形容詞的數詞），再接分數其餘；部分比例族讀不到房數。
    綁定：has a(n) N-(bedroom|room) (house|apartment|building) with W walls in each room；paints f of the rooms … C1 and paints the rest … C2；
    問 How many walls … paint C1／C2；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\bhas an? ([a-z]+|\d+)-(?:bedroom|room) (?:house|apartment|building|home) with (\d+) walls in each (?:room|bedroom)\b", 全)
    m2 = re.search(r"\bpaints (\d+/\d+|\d+%) of the rooms (?:in the house )?([a-z]+) and paints the rest of the rooms (?:with )?([a-z]+)", 全)
    mq = re.search(r"(?i)how many walls [^?]*\bpaint(?:ed)? ([a-z]+)\?", 問)
    if not (m1 and m2 and mq) or _數位(問):
        return None
    try:
        房 = _數詞(m1.group(1))
    except Exception:
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    f = _倍(m2.group(1))
    if mq.group(1) == m2.group(2):
        房數 = 房 * f
    elif mq.group(1) == m2.group(3):
        房數 = 房 * (1 - f)
    else:
        return None
    v = 房數 * Fraction(m1.group(2))
    if not _整正(v) or 房數.denominator != 1:
        return None
    return _ok(v, [f"房 {房}", f"{房數} 間 × {m1.group(2)}＝{v}"])


# ─────────────── ⑭ 總人數按倍數分兩組 × 各自單價 → 總額 ───────────────
def 倍分組計價(q):
    """手拆（train-1358）：80 guests｜3 times as many guests want steak as chicken（chicken 20、steak 60）｜steak $25、chicken $18 → 60×25＋20×18＝1860。
    分歧：總數按「K 倍」拆兩組（N÷(K＋1)），再各乘單價；比例分配族沒接「each A entree costs」。
    綁定：(have|has|invited) N (guests|people|students|customers)；K as many (同物) want A as B；each A (entree|meal|plate|dish)? costs p and each B … costs q；
    問 total (budget|cost)；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\b(?:have|has|invited|expects?) (\d+) (guests|people|students|customers|kids|children)\b", 全)
    m2 = re.search(rf"\b({_倍RX}) as many ([a-z]+) want ([a-z]+) as ([a-z]+)\b", 全)
    if not m1 or not m2 or not _同(m1.group(2), m2.group(2)):
        return None
    A_, B_ = m2.group(3), m2.group(4)
    m3 = re.search(rf"\b[Ee]ach {A_}(?: [a-z]+)? costs (\d+(?:\.\d+)?) and each {B_}(?: [a-z]+)? costs (\d+(?:\.\d+)?)\b", 全)
    if not m3 or not re.search(r"(?i)\btotal [a-z ]*(?:budget|cost)\b", 問) or _數位(問):
        return None
    if not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    k = _倍(m2.group(1))
    b = Fraction(m1.group(1)) / (k + 1)
    a = k * b
    if a.denominator != 1 or b.denominator != 1:
        return None
    v = a * _F(m3.group(1)) + b * _F(m3.group(2))
    return _ok(v, [f"{B_} {b}、{A_} {a}", f"{a}×{m3.group(1)}＋{b}×{m3.group(2)}＝{v}"])


# ─────────────── ⑮ 每份配方（末項 K 倍前一項）× 份數 → 總數 ───────────────
def 配方乘份數(q):
    """手拆（train-1792）：Each arrangement needs to have 8 roses, 12 daisies, 3 snapdragons and twice as many lilies（6）＝29｜10 tables（每桌一份 centerpiece）→ 290。
    分歧：清單末項「twice as many X」以前一項為基準；份數由 tables 給（centerpieces 每桌一份）。
    綁定：Each (arrangement|centerpiece|bouquet|basket) needs (to have)? a X, b Y, … and (K as many Z|c Z)；(will have|has) T (tables|guests)，且題目提到 centerpiece(s)；
    問 How many flowers … in total；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全 or "centerpiece" not in 全:
        return None
    m1 = re.search(rf"\bEach (?:arrangement|centerpiece|bouquet|basket) needs (?:to have )?((?:\d+ [a-z]+, ?)+(?:\d+ [a-z]+,? )?and (?:{_倍RX} as many [a-z]+|\d+ [a-z]+))\.", 全)
    m2 = re.search(r"\b(?:will have|has|have) (\d+) tables\b", 全)
    if not m1 or not m2 or not re.search(r"(?i)how many flowers\b[^?]*\bin total\b", 問) or _數位(問):
        return None
    項 = []
    for m in re.finditer(rf"(?:({_倍RX}) as many ([a-z]+)|(\d+) ([a-z]+))", m1.group(1)):
        if m.group(1):
            if not 項:
                return None
            項.append(_倍(m.group(1)) * 項[-1])
        else:
            項.append(Fraction(m.group(3)))
    if len(項) < 3 or not _全用(全, [m1.span(), m2.span()]):
        return None
    每 = sum(項)
    v = 每 * Fraction(m2.group(1))
    return _ok(v, ["每份 " + "＋".join(map(str, 項)) + f"＝{每}", f"×{m2.group(1)}＝{v}"])


# ─────────────── ⑯ 總人數分三組（分數／數／其餘）；部分離開 → 留下 ───────────────
def 分組離開剩(q):
    """手拆（train-2858）：60 guests｜half women（30）、15 men、the rest children（15）｜1/3 of the men（5）and 5 children left → 60−5−5＝50。
    分歧：「f of the men」要先從分組求出 men 的量；部分比例族只做一層。
    綁定：a total of N G；f of the G are A, n are B, and the rest are C；(g of the|n) 組名 and (g of the|n) 組名 left；問 How many (people|guests) stayed；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\b(?:a total of|total of) (\d+) ([a-z]+)\b", 全)
    m2 = re.search(r"\b(\d+/\d+|\d+%) of the ([a-z]+) are ([a-z]+), (\d+) are ([a-z]+),? and the rest are ([a-z]+)\b", 全)
    if not m1 or not m2 or not _同(m1.group(2), m2.group(2)):
        return None
    N = Fraction(m1.group(1))
    組 = {m2.group(3): _倍(m2.group(1)) * N, m2.group(5): Fraction(m2.group(4))}
    組[m2.group(6)] = N - sum(組.values())
    if 組[m2.group(6)] <= 0:
        return None
    m3 = re.search(r"\b(?:(\d+/\d+|\d+%) of the ([a-z]+)|(\d+) ([a-z]+)) and (?:(\d+/\d+|\d+%) of the ([a-z]+)|(\d+) ([a-z]+)) left\b", 全)
    if not m3 or not re.search(r"(?i)how many (?:people|guests|of them) stayed\b", 問) or _數位(問):
        return None
    走 = Fraction(0)
    for f, g, n, g2 in ((m3.group(1), m3.group(2), m3.group(3), m3.group(4)), (m3.group(5), m3.group(6), m3.group(7), m3.group(8))):
        名 = g or g2
        if 名 not in 組:
            return None
        走 += _倍(f) * 組[名] if f else Fraction(n)
    if not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    v = N - 走
    if not _整正(v) or not all(x.denominator == 1 for x in 組.values()):
        return None
    return _ok(v, [f"分組 {組}", f"離開 {走}", f"留 {v}"])


# ─────────────── ⑰ 兩類物各自每株產量 → 某類佔總量百分比 ───────────────
def 產量百分比(q):
    """手拆（train-3026）：6 sunflowers and 8 dandelions｜sunflowers 9 seeds per plant、dandelions 12 seeds per plant → 54、96，96÷150＝64%。
    分歧：先各算產量（株數×每株），再求占比；百分比族只會兩數直接比。
    綁定：has a A and b B；The A have p X per (plant|tree|bush) and the B have q X per …；問 What percent(age) of … X come from the A／B；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\bhas (\d+) ([a-z]+) and (\d+) ([a-z]+)\b", 全)
    if not m1:
        return None
    A_, B_ = m1.group(2), m1.group(4)
    m2 = re.search(rf"\b[Tt]he {A_} have (\d+) ([a-z]+) per (plant|tree|bush|flower) and the {B_} have (\d+) ([a-z]+) per \3\b", 全)
    if not m2 or m2.group(2) != m2.group(5):
        return None
    mq = re.search(rf"(?i)what percent(?:age)? of [^?]*\b{m2.group(2)} comes? from the ([a-z]+)\?", 問)
    if not mq or mq.group(1) not in (A_, B_) or _數位(問):
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    a = Fraction(m1.group(1)) * Fraction(m2.group(1))
    b = Fraction(m1.group(3)) * Fraction(m2.group(4))
    v = (a if mq.group(1) == A_ else b) / (a + b) * 100
    return _ok(v, [f"{A_} {a}、{B_} {b}", f"占 {v}%"])


# ─────────────── ⑱ N 個中 p 有某性質、其中 f 又是某類 → 兩者都是的個數 ───────────────
def 性質再分數(q):
    """手拆（train-1649）：In a field of 500 clovers, 20% have four leaves（100）and one quarter of these are purple（25）→ 25。
    分歧：「f of these」以前一層（有四葉的）為基準；問句 both A and B 要乘兩層。題尾 Assuming … correct 是旁白（無數字）。
    綁定：In a (field|group|bag|box|garden|class|jar) of N X, (p%|f) have … and (p%|f) of these are …；問 how many X … both；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m = re.search(rf"\bIn an? [a-z]+ of (\d+) ([a-z]+), ({_N}%?) (?:have|are) [^.,]*? and ({_N}%?) of these are\b", 全)
    if not m or not re.search(rf"(?i)how many {m.group(2)}\b[^?]*\bboth\b", 問):
        return None
    if not _全用(全, [m.span()]):
        return None
    v = Fraction(m.group(1)) * _倍(m.group(3)) * _倍(m.group(4))
    if not _整正(v):
        return None
    return _ok(v, [f"{m.group(1)}×{m.group(3)}×{m.group(4)}＝{v}"])


# ─────────────── ⑲ 三類共 N；兩類各佔分數 → 第三類 ───────────────
def 三類其餘(q):
    """手拆（train-1112）：42 raspberries, blackberries, and blueberries in total｜half raspberries（21）｜a third blackberries（14）→ blueberries 42−21−14＝7。
    分歧：開頭清單「N A, B, and C … in total」的 N 是三類合計；部分比例族沒讀這種主語清單。
    綁定：N A, B,? and C were (picked|bought|collected|found|sold) in total；f of (all )?the … (had been|were) A；g of the … were B；問 how many … were C；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.match(r"(\d+) ([a-z]+), ([a-z]+),? and ([a-z]+) were (?:picked|bought|collected|found|sold|caught) in total\b", 全)
    if not m1:
        return None
    類 = [m1.group(2), m1.group(3), m1.group(4)]
    分 = {}
    sp = [m1.span()]
    for m in re.finditer(rf"\b({_N}%?) of (?:all )?the [a-z]+ (?:had been|were) ([a-z]+)\b", 全):
        if m.group(2) not in 類 or m.group(2) in 分:
            return None
        分[m.group(2)] = _倍(m.group(1)); sp.append(m.span())
    mq = re.search(r"(?i)how many (?:of them )?were ([a-z]+)\?", 問)
    if len(分) != 2 or not mq or mq.group(1) not in 類 or mq.group(1) in 分 or not _全用(全, sp):
        return None
    v = Fraction(m1.group(1)) * (1 - sum(分.values()))
    if not _整正(v):
        return None
    return _ok(v, [f"{m1.group(1)}×(1−{'−'.join(map(str, 分.values()))})＝{v}"])


# ─────────────── ⑳ 主物＋M 個小容器各 K 倍主物 → 總量 ÷ 時數 ───────────────
def 附帶倍量每時(q):
    """手拆（train-1883）：spends 8 hours｜a chest with 100 gold coins｜2 smaller bags that have half as much gold each（各 50）→ (100＋100)÷8＝25。
    分歧：「M bags that have K as much X each」以主物為基準；再除時數；量綱鏈沒有附帶倍量。
    綁定：spends H hours …；finds a C with N X；also finds M … (bags|chests|boxes) that have K as much X each；問 How much X does … find per hour；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\bspends (\d+) hours\b", 全)
    m2 = re.search(r"\bfinds an? [a-z ]+? with (\d+) ([a-z]+)(?: ([a-z]+))?", 全)
    m3 = re.search(rf"\balso finds (\d+) [a-z ]*?(?:bags|chests|boxes|pouches) that have ({_倍RX}) as much ([a-z]+) each\b", 全)
    if not (m1 and m2 and m3):
        return None
    X = m3.group(3)
    if X not in (m2.group(2), m2.group(3)):
        return None
    if not re.search(rf"(?i)how much {X} does [^?]* find per hour\?", 問) or not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    主 = Fraction(m2.group(1))
    v = (主 + Fraction(m3.group(1)) * _倍(m3.group(2)) * 主) / Fraction(m1.group(1))
    return _ok(v, [f"總 {主}＋{m3.group(1)}×{_倍(m3.group(2))}×{主}", f"÷{m1.group(1)}＝{v}"])


# ─────────────── ㉑ 一袋＝K 個別人的袋；別人每袋 N；總 T → 袋數 ───────────────
def 袋當幾袋(q):
    """手拆（train-295）：Each of her bags has as many apples as 3 of Gerald's bags｜Gerald's bags have 40 apples each（她每袋 120）｜Pam has 1200 apples → 10 袋。
    分歧：「as many X as K of B's bags」是以別人的袋為單位的倍量；量綱鏈沒這種比較。
    綁定：Each of (her|his) C has as many X as K of B's C；B's C have N X each；P has T X in total；問 how many C (of X)? does … have；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(rf"\bEach of (?:her|his) ([a-z]+) has as many ([a-z]+) as (\d+) of ({_名})'s ([a-z]+)\b", 全)
    if not m1 or not _同(m1.group(1), m1.group(5)):
        return None
    m2 = re.search(rf"\b{m1.group(4)}'s {m1.group(5)} (?:have|hold|contain) (\d+) ([a-z]+) each\b", 全)
    m3 = re.search(rf"\b{_名} has (\d+) ([a-z]+) in total\b", 全)
    if not m2 or not m3 or not _同(m2.group(2), m1.group(2)) or not _同(m3.group(2), m1.group(2)):
        return None
    mq = re.search(r"(?i)how many ([a-z]+)\b[^?]*\bdoes (?:she|he|[A-Z][a-z]+) have\?", 問)
    if not mq or not _同(mq.group(1), m1.group(1)) or not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    每 = Fraction(m1.group(3)) * Fraction(m2.group(1))
    v = Fraction(m3.group(1)) / 每
    if not _整正(v):
        return None
    return _ok(v, [f"每袋 {每}", f"{m3.group(1)}÷{每}＝{v}"])


# ─────────────── ㉒ 各人原有＋分配（其餘給最後一人）→ 兩人差 ───────────────
def 分配其餘比較(q):
    """手拆（train-1836）：Billy took 6, Caleb took 11, Andy left with 9｜bought a packet of 36｜gave 8 to Billy, 11 to Caleb and the rest to Andy（17）
    → Andy 9＋17＝26、Caleb 11＋11＝22 → 4。分歧：「and the rest to C」要用包裝總數扣前兩份；多人比較帳沒有「其餘給某人」。
    綁定：每人原有 NAME (took|had|left with|brought) N；(bought|got) a (packet|bag|box|pack) of T X；gave a X to A, b to B and the rest to C；
    問 How many more X does A have than B (now)?；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    有 = {}
    sp = []
    for m in re.finditer(rf"\b({_名}) (?:took|had|left with|brought|has) (\d+)(?: [a-z]+)?", 全):
        if m.group(1) in 有:
            return None
        有[m.group(1)] = Fraction(m.group(2)); sp.append(m.span())
    m1 = re.search(r"\b(?:bought|got|buys) an? (?:packet|bag|box|pack) of (\d+) ([a-z]+)\b", 全)
    m2 = re.search(rf"\bgave (\d+) ([a-z]+ )?to ({_名}), (\d+) to ({_名}),? and the rest to ({_名})\b", 全)
    if not m1 or not m2 or len(有) < 3:
        return None
    mq = re.search(rf"(?i)how many more ([a-z]+) does ({_名}) (?:now )?have than ({_名})(?: now)?\?", 問)
    if not mq or not _同(mq.group(1), m1.group(2)):
        return None
    a, b, c = m2.group(3), m2.group(5), m2.group(6)
    if not {a, b, c} <= set(有) or not _全用(全, sp + [m1.span(), m2.span()]):
        return None
    餘 = Fraction(m1.group(1)) - Fraction(m2.group(1)) - Fraction(m2.group(4))
    if 餘 < 0:
        return None
    新 = dict(有)
    新[a] += Fraction(m2.group(1)); 新[b] += Fraction(m2.group(4)); 新[c] += 餘
    if mq.group(2) not in 新 or mq.group(3) not in 新:
        return None
    v = 新[mq.group(2)] - 新[mq.group(3)]
    if v <= 0:
        return None
    return _ok(v, [f"其餘 {餘}", f"現在 {新}", f"差 {v}"])


# ─────────────── ㉓ 排容：N 個中 a 要 A、b 要 B、c 兩者都要 → 都不要 ───────────────
def 排容都不(q):
    """手拆（train-766）：Out of her 30 clients, 7 need vegan, 8 need kosher, 3 need both vegan and kosher → 30−(7＋8−3)＝18。
    分歧：「both」是重疊（排容），「neither」要扣聯集；合計句族把三數直接相加。
    綁定：Out of (her|his|the) N X, a need/like/have A …, b … B …, and c … both A and B；問 … neither A nor B；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m = re.search(r"\bOut of (?:her|his|their|the) (\d+) ([a-z]+), (\d+) (need|like|have|want|play|speak|own|take) ([a-z]+)\b[^,]*, (\d+) \4 ([a-z]+)\b[^,]*,? and (\d+) [a-z ]*?\b\4 [a-z ]*?\bboth ([a-z]+) and ([a-z]+)\b", 全)
    if not m or {m.group(9), m.group(10)} != {m.group(5), m.group(7)}:
        return None
    mq = re.search(r"(?i)\bneither ([a-z]+) nor ([a-z]+)\?", 問)
    if not mq or {mq.group(1), mq.group(2)} != {m.group(5), m.group(7)} or not _全用(全, [m.span()]):
        return None
    a, b, c = Fraction(m.group(3)), Fraction(m.group(6)), Fraction(m.group(8))
    if c > min(a, b):
        return None
    v = Fraction(m.group(1)) - (a + b - c)
    if v < 0:
        return None
    return _ok(v, [f"聯集 {a}＋{b}−{c}", f"都不 {v}"])


# ─────────────── ㉔ 第三人＝前兩人合計＋D → 三人合計 ───────────────
def 兩人合加差(q):
    """手拆（train-2404）：Tommy has 3 toy cars｜Jessie has 3 cars too｜Jessie's older brother has 5 more cars than Tommy and Jessie（3＋3＋5＝11）→ 3＋3＋11＝17。
    分歧：「D more than A and B」的基準是兩人合計；差關係網只認單一對象。
    綁定：A has a X；B has b X (too)；C has D (more|fewer|less) X than A and B (combined|together)?；問 How many X do the 3 of them have (altogether|in total)；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(rf"\b({_名}) has (\d+) (?:[a-z]+ )?([a-z]+)\b", 全)
    m2 = re.search(rf"\b({_名}),? has (\d+) ([a-z]+)(?: too| as well)?\.", 全[m1.end():]) if m1 else None
    m3 = re.search(rf"\b(?:{_名}'s [a-z ]+?|{_名}) has (\d+) (more|fewer|less) ([a-z]+) than ({_名}) and ({_名})(?: combined| together)?\.", 全)
    if not (m1 and m2 and m3) or m2.group(1) == m1.group(1):
        return None
    if {m3.group(4), m3.group(5)} != {m1.group(1), m2.group(1)} or not (_同(m1.group(3), m2.group(3)) and _同(m2.group(3), m3.group(3))):
        return None
    mq = re.search(r"(?i)how many ([a-z]+) do the (3|three) of them have(?: altogether| in total| together)?\?", 問)
    if not mq or not _同(mq.group(1), m3.group(3)):
        return None
    o = m1.end()
    if not _全用(全, [m1.span(), (o + m2.start(), o + m2.end()), m3.span()]):
        return None
    a, b = Fraction(m1.group(2)), Fraction(m2.group(2))
    c = a + b + (Fraction(m3.group(1)) if m3.group(2) == "more" else -Fraction(m3.group(1)))
    if c <= 0:
        return None
    v = a + b + c
    return _ok(v, [f"第三人 {a}＋{b}{'+' if m3.group(2) == 'more' else '−'}{m3.group(1)}＝{c}", f"合計 {v}"])


# ─────────────── ㉕ 雙（pairs）帳：A 雙；B 多 D 雙；C＝K 倍 (A＋B) 雙 → 問單隻 ───────────────
def 雙數單隻(q):
    """手拆（train-6114）：6 pairs of boots｜9 more pairs of slippers than boots（15）｜pairs of heels equal to 3 times the combined number of slippers and boots（63）
    → 84 雙 × 2＝168 隻。分歧：問 individual shoes（不是 pairs）要 ×2；「K times the combined number of A and B」以兩項合計為基準。
    綁定：has a pairs of A, d more pairs of B than A, and a number of pairs of C equal to K times the combined number of B and A；問 How many shoes (individual …)；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m = re.search(rf"\bhas (\d+) pairs of ([a-z]+), (\d+) (more|fewer|less) pairs of ([a-z]+) than ([a-z]+), and a number of pairs of ([a-z]+) equal to ({_倍RX}) the combined number of ([a-z]+) and ([a-z]+)\b", 全)
    if not m or m.group(6) != m.group(2) or {m.group(9), m.group(10)} != {m.group(2), m.group(5)}:
        return None
    if not re.search(r"(?i)how many (?:shoes|socks|gloves)\b[^?]*\b(?:individual|single|not pairs)\b", 問) or not _全用(全, [m.span()]):
        return None
    a = Fraction(m.group(1))
    b = a + (Fraction(m.group(3)) if m.group(4) == "more" else -Fraction(m.group(3)))
    c = _倍(m.group(8)) * (a + b)
    if b <= 0:
        return None
    v = 2 * (a + b + c)
    return _ok(v, [f"雙 {a}＋{b}＋{c}", f"×2＝{v}"])


# ─────────────── ㉖ 同伴半量、第三人 K 倍「最年幼的」→ 鏈 ───────────────
def 同時段倍鏈(q):
    """手拆（train-2574）：Yvonne swims 10 laps in 5 minutes｜Her younger sister can swim half as many laps as Yvonne in the same time frame（5）｜Joel can swim three times the number of laps as the youngest sister（15）。
    分歧：「the youngest sister」回指前句的 younger sister；時間 5 minutes 是共同時段（不是除數）。
    綁定：A V N X in T U；(Her|His) (younger|older) (sister|brother) can V K as many X as A in the same time (frame|period)；NAME can V K2 (times )?the number of X as the (youngest|oldest|younger|older) (sister|brother)；
    問 How many X can NAME V；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(rf"\b({_名}) ([a-z]+) (\d+) ([a-z]+) in (\d+) (minutes|hours|seconds)\b", 全)
    if not m1:
        return None
    X = m1.group(4)
    m2 = re.search(rf"\b(?:Her|His) (younger|older) (sister|brother) can [a-z]+ ({_倍RX}) as many {X} as {m1.group(1)} in the same time(?: frame| period)?\b", 全)
    m3 = re.search(rf"\b({_名}) can [a-z]+ ({_倍RX}) the number of {X} as the (?:youngest|oldest|younger|older) {m2.group(2) if m2 else 'x'}\b", 全)
    if not m2 or not m3:
        return None
    mq = re.search(rf"(?i)how many {X} can ({_名}) [a-z]+\?", 問)
    if not mq or mq.group(1) != m3.group(1) or not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    b = _倍(m2.group(3)) * Fraction(m1.group(3))
    v = _倍(m3.group(2)) * b
    if not _整正(v):
        return None
    return _ok(v, [f"手足 {b}", f"{m3.group(1)}＝{v}"])


# ─────────────── ㉗ 總數已知；B 比總數少 D；A 比 B 多 E → 第三人＝總−A−B ───────────────
def 總數扣兩人(q):
    """手拆（train-1050）：Paul has 10 more than Tim｜Tim has 100 less than the total amount which is 152（52）→ Paul 62 → Tom＝152−52−62＝38。
    分歧：「less than the total amount which is T」的基準是三人總數；問未出現在關係裡的第三人＝總數扣其餘。
    綁定：開頭列三人 A, B, and C；B has D (less|fewer) X than the total (amount|number) (of X)? which is T；A has E X (more|less|fewer) than B 或 A has E (more|…) X than B；
    問 How many X does C have；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m0 = re.match(rf"({_名}), ({_名}),? and ({_名}) (?:are|were) ", 全)
    if not m0:
        return None
    三 = {m0.group(1), m0.group(2), m0.group(3)}
    m1 = re.search(rf"\b({_名}) has (\d+) (?:([a-z]+) )?(less|fewer) (?:([a-z]+) )?than the total (?:amount|number) of ([a-z]+) which is (\d+)\b", 全)
    m2 = re.search(rf"\b({_名}) has (\d+) (?:([a-z]+) )?(more|less|fewer) (?:([a-z]+) )?than ({_名})\b", 全)
    if not m1 or not m2 or m2.group(6) != m1.group(1) or not {m1.group(1), m2.group(1)} < 三 or m1.group(1) == m2.group(1):
        return None
    X = m1.group(6)
    mq = re.search(rf"(?i)how many ([a-z]+) does ({_名}) have\?", 問)
    if not mq or not _同(mq.group(1), X) or mq.group(2) not in 三 - {m1.group(1), m2.group(1)} or not _全用(全, [m1.span(), m2.span()]):
        return None
    T = Fraction(m1.group(7))
    b = T - Fraction(m1.group(2))
    a = b + (Fraction(m2.group(2)) if m2.group(4) == "more" else -Fraction(m2.group(2)))
    v = T - a - b
    if v <= 0:
        return None
    return _ok(v, [f"{m1.group(1)} {b}", f"{m2.group(1)} {a}", f"{mq.group(2)}＝{T}−{a}−{b}＝{v}"])


# ─────────────── ㉘ 兩段每日服用（前 N 週 a＋b、後 N 週改 a＋c）→ 一個月總顆數 ───────────────
def 兩段每日顆數(q):
    """手拆（train-6841）：takes 2 multivitamins and 3 calcium supplements every day for the first 2 weeks｜For the last 2 weeks … only takes one (calcium) per day
    → 14×(2＋3)＋14×(2＋1)＝70＋42＝112。分歧：後段只改其中一種的量，另一種照舊；兩段各換成天數。
    綁定：takes a A and b B every day for the first N weeks (of the month)；For the last M weeks …, … (only )?takes (one|c) per day（指 B：句中提到 B 的名）；問 How many pills … (that|the) month；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\btakes (\d+) ([a-z]+) and (\d+) ([a-z]+) ([a-z]+) every day for the first (\d+) weeks\b", 全)
    m2 = re.search(rf"\b[Ff]or the last (\d+) weeks\b[^.]*?\b({m1.group(4)}) ({m1.group(5)})\b[^.]*?\bonly takes (one|\d+) per day\b", 全) if m1 else None
    if not m1 or not m2 or not re.search(r"(?i)how many pills\b[^?]*\bmonth\?", 問):
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    a, b = Fraction(m1.group(1)), Fraction(m1.group(3))
    c = Fraction(1) if m2.group(4) == "one" else Fraction(m2.group(4))
    v = 7 * Fraction(m1.group(6)) * (a + b) + 7 * Fraction(m2.group(1)) * (a + c)
    return _ok(v, [f"前段 {7 * Fraction(m1.group(6))}×{a + b}", f"後段 {7 * Fraction(m2.group(1))}×{a + c}", f"＝{v}"])


# ─────────────── ㉙ 總量扣序數鏈（第二＝K 倍第一、第三＝第二＋D）→ 留給最後一個 ───────────────
def 序數鏈剩給末(q):
    """手拆（train-1048）：holds 1200 barrels｜one neighborhood uses 150｜the second uses twice as many as the first（300）｜the third uses 100 more than the second（400）→ fourth 1200−850＝350。
    分歧：序數物件鏈（第二以第一為基準、第三以第二為基準），問「left for the fourth」＝總量扣前三；序數鏈合計族不扣總量。
    綁定：serves N Gs；holds T X；(one|the first) G uses a X；the ORD G uses (K as many X as the ORD G|d more/fewer X than the ORD G)；問 how many X are left for the (最後序數) G；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m0 = re.search(r"\bserves (\d+) ([a-z]+)\b", 全)
    mt = re.search(r"\bholds (\d+) ([a-z]+)\b", 全)
    m1 = re.search(r"\b(?:[Oo]ne|[Tt]he first) ([a-z]+) uses (\d+) ([a-z]+)\b", 全)
    if not (m0 and mt and m1) or not _同(m0.group(2), m1.group(1)) or not _同(mt.group(2), m1.group(3)):
        return None
    G, X = m1.group(1), mt.group(2)
    值 = {1: Fraction(m1.group(2))}
    sp = [m0.span(), mt.span(), m1.span()]
    for m in re.finditer(rf"\bthe (second|third|fourth|fifth) {G} uses (?:({_倍RX}) as many {X}(?: of [a-z]+)? as the (first|second|third|fourth) {G}|(\d+) (more|fewer|less) {X}(?: of [a-z]+)? than the (first|second|third|fourth) {G})", 全):
        k = _序[m.group(1)]
        if m.group(2):
            r = _序[m.group(3)]
            if r not in 值:
                return None
            值[k] = _倍(m.group(2)) * 值[r]
        else:
            r = _序[m.group(6)]
            if r not in 值:
                return None
            值[k] = 值[r] + (Fraction(m.group(4)) if m.group(5) == "more" else -Fraction(m.group(4)))
        sp.append(m.span())
    n = Fraction(m0.group(1))
    mq = re.search(rf"(?i)how many {X} are left for the (second|third|fourth|fifth|sixth) {G}\?", 問)
    if not mq or _序[mq.group(1)] != n or len(值) != n - 1 or sorted(值) != list(range(1, int(n))) or not _全用(全, sp):
        return None
    v = Fraction(mt.group(1)) - sum(值.values())
    if v < 0:
        return None
    return _ok(v, [f"前 {int(n) - 1} 個 {sum(值.values())}", f"剩 {v}"])


# ─────────────── ㉚ 兩種件各用量；件數倍數；給出小件用量 → 全部用量 ───────────────
def 兩類件用量(q):
    """手拆（train-136）：Large animals take 4 sticks｜small animals take 2 sticks｜3 times as many small as large｜used 12 sticks for small（6 隻小 → 2 隻大 → 8）→ 12＋8＝20。
    分歧：由一類的用量反推件數、倍數換另一類件數、再乘用量；量綱鏈沒有這條反推。
    綁定：A Xs take a U and B Xs take b U；made K times as many B Xs as A Xs；used c U (of …)? for B Xs；問 How many U … all the Xs；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m1 = re.search(r"\b([A-Z]?[a-z]+) ([a-z]+) take (\d+) ([a-z]+)(?: of [a-z]+)? and ([a-z]+) \2 take (\d+) \4\b", 全)
    if not m1:
        return None
    A_, X, B_ = m1.group(1).lower(), m1.group(2), m1.group(5)
    m2 = re.search(rf"\bmade ({_倍RX}) as many ([a-z]+) {X} as ([a-z]+) {X}\b", 全)
    m3 = re.search(rf"\bused (\d+) {m1.group(4)}(?: of [a-z]+)? for ([a-z]+) {X}\b", 全)
    if not m2 or not m3 or {m2.group(2), m2.group(3)} != {A_, B_}:
        return None
    if not re.search(rf"(?i)how many {m1.group(4)}\b[^?]*\ball the {X}\?", 問) or not _全用(全, [m1.span(), m2.span(), m3.span()]):
        return None
    每 = {A_: Fraction(m1.group(3)), B_: Fraction(m1.group(6))}
    已 = m3.group(2)
    if 已 not in 每:
        return None
    件 = {已: Fraction(m3.group(1)) / 每[已]}
    k = _倍(m2.group(1))
    多, 少 = m2.group(2), m2.group(3)
    if 已 == 多:
        件[少] = 件[多] / k
    else:
        件[多] = 件[少] * k
    if any(x.denominator != 1 or x <= 0 for x in 件.values()):
        return None
    v = sum(件[x] * 每[x] for x in 件)
    return _ok(v, [f"件數 {件}", f"用量 {v}"])


# ─────────────── ㉛ 兩人花一樣多：A 的帳算出總額；B 已知部分＋n 件未知單價 → 單價 ───────────────
def 同額反推單價(q):
    """手拆（train-631）：They spent the same amount｜Mary bought 2 pairs of sunglasses for $50 each and a pair of jeans for $100（200）｜Rose bought shoes at $150 and 2 decks of cards → (200−150)÷2＝25。
    分歧：「spent the same amount」把兩人的帳接起來；價格子句族只算單人帳。
    綁定：A and B …；They spent the same amount；A bought (n X for p each|a X for p)（逗號／and 串）；B bought (a X at|for p) and n Y；問 How much did one Y cost；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全 or not re.search(r"\b[Tt]hey spent the same amount\b", 全):
        return None
    mA = re.search(rf"\b({_名}) bought ((?:(?:an?|\d+) [a-z ]+? (?:for|at) \d+(?:\.\d+)?(?: each)?(?:,? and |, )?)+)\.", 全)
    mB = re.search(rf"\b({_名}) bought ((?:(?:an?|\d+) [a-z ]+? (?:for|at) \d+(?:\.\d+)?(?: each)?(?:,? and |, )?)+)(?:and )?(\d+) ([a-z ]+?)\.", 全)
    if not mA or not mB or mA.group(1) == mB.group(1):
        return None
    def 帳(s):
        tot = Fraction(0)
        for m in re.finditer(r"(an?|\d+) [a-z ]+? (?:for|at) (\d+(?:\.\d+)?)( each)?", s):
            n = Fraction(1) if m.group(1) in ("a", "an") else Fraction(m.group(1))
            tot += (n if m.group(3) else 1) * _F(m.group(2))
        return tot
    a, b = 帳(mA.group(2)), 帳(mB.group(2))
    mq = re.search(r"(?i)how much did (?:one|each|a) ([a-z ]+?) cost\?", 問)
    if not mq or mq.group(1).split()[0] not in mB.group(4) or not _全用(全, [mA.span(), mB.span()]):
        return None
    v = (a - b) / Fraction(mB.group(3))
    if v <= 0:
        return None
    return _ok(v, [f"{mA.group(1)} {a}", f"({a}−{b})÷{mB.group(3)}＝{v}"])


# ─────────────── ㉜ 兩時期的 X：先 a 比 b 多、後「d 多於 K 倍前者」→ 增加百分比 ───────────────
def 兩期增幅百分比(q):
    """手拆（train-1974）：During middle school, her allowance was $2 more than $8（10）｜during her senior year, … $5 more than twice her middle school allowance（25）→ (25−10)÷10＝150%。
    分歧：兩個「d more than …」的量都要先算出來；問 percentage increase。
    綁定：(During|In) P1, (her|his) X was d1 more than a；(during|in) P2, (her|his) X was d2 more than K (her|his) P1 X；問 percentage increase；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全 or not re.search(r"(?i)\bpercent(?:age)? increase\b", 問):
        return None
    m1 = re.search(r"\b(?:During|during|In|in) (?:the )?([a-z ]+?), (?:her|his) ([a-z]+) was (\d+(?:\.\d+)?) more than (\d+(?:\.\d+)?)\b", 全)
    m2 = re.search(rf"\b(?:during|in|During|In) (?:her |his |the )?[a-z ]+?, (?:her|his) ([a-z]+) was (\d+(?:\.\d+)?) more than ({_倍RX}) (?:her|his) ([a-z ]+?) ({m1.group(2)})\b", 全) if m1 else None
    if not m1 or not m2 or m2.group(1) != m1.group(2) or m2.group(5) != m1.group(2) or m2.group(4).strip() not in m1.group(1):
        return None
    if not _全用(全, [m1.span(), m2.span()]):
        return None
    a = _F(m1.group(3)) + _F(m1.group(4))
    b = _F(m2.group(2)) + _倍(m2.group(3)) * a
    v = (b - a) / a * 100
    if v <= 0:
        return None
    return _ok(v, [f"前 {a}", f"後 {b}", f"增 {v}%"])


# ═══════════════ 外池（MAWPS／ASDiv／SVAMP 拒答大群）═══════════════
_倍詞RX = rf"(?:twice|thrice|double|triple|{_N} times)"


def 倍數單步59(q):
    """手拆（asdiv-0382）：already has 6 feet of rope｜additional ropes having 5 times the length of what he already have → 30。
    手拆（asdiv-0398）：Tom and Michael have 9 car robots｜Bob has 9 times more than that → 81（使用者 12-04 01:18：N times more＝N 倍）。
    手拆（asdiv-0399）：pay 3 times the original price｜original price of $3.00 → 9。手拆（asdiv-0420）：usually takes 10 hours｜took 10 times longer than the usual → 100。
    分歧：倍數的基準用「what he already have／that／the original price／the usual」回指，第五十八任 倍數單步 的五型沒這四種回指。
    綁定：全題恰 2 個數（倍數 K、基準 N）；基準句與倍數句各一，型如
      ① has N U of X ＋ … having K the (length|amount|number|weight) of what … already ha(s|ve)；② (have|has) N X ＋ … has K (times) more than that；
      ③ pay K the original price ＋ original price of N；④ usually takes … N U ＋ took K longer than the usual。問句不帶數。"""
    全, 問 = _拆2(q)
    if not 全 or _數位(問):
        return None
    數 = _數位(全)
    if not 2 <= len(數) <= 3:
        return None
    型 = [
        (rf"\bha(?:s|ve) ({_N}) ([a-z]+) of ([a-z]+)\b", rf"\bhaving ({_倍詞RX}) the (?:length|amount|number|weight|size) of what (?:he|she|they|it) (?:already )?ha(?:s|ve)\b", r"(?i)\bhow (?:long|much|many)\b"),
        (rf"\bha(?:s|ve) ({_N}) (?!times\b)([a-z]+(?: [a-z]+)?)\b", rf"\bha(?:s|ve) ({_倍詞RX}) more than that\b", r"(?i)\bhow many\b"),
        (rf"\boriginal price of \$?({_N})\b", rf"\bpay ({_倍詞RX}) the original price\b", r"(?i)\bhow much\b"),
        (rf"\busually takes (?:[A-Z][a-z]+|him|her|them) ({_N}) (hours|minutes|days|seconds)\b", rf"\btook ({_倍詞RX}) longer than (?:the )?usual\b", r"(?i)\bhow (?:many (?:hours|minutes|days|seconds)|long)\b"),
    ]
    for 基RX, 倍RX, 問RX in 型:
        mb = list(re.finditer(基RX, 全))
        mk = list(re.finditer(倍RX, 全))
        if len(mb) == 1 and len(mk) == 1 and re.search(問RX, 問):
            sp = [mb[0].span(1), mk[0].span(1)]
            if "usually" in 基RX:      # ④ 基準句後段的「his N favorite places」是背景（不是量）
                尾 = re.match(r"[^.]*", 全[mb[0].end():])
                sp.append((mb[0].end(), mb[0].end() + 尾.end()))
            elif len(數) != 2:
                continue
            if not _全用(全, sp):
                continue
            k = _倍(mk[0].group(1))
            if k <= 1:
                return None
            v = k * _F(mb[0].group(1))
            return _ok(v, [f"基準 {mb[0].group(1)}", f"×{k}＝{v}"])
    return None


_除外RX = (r"(?i)\b(?:more|less|fewer|left|remain\w*|than|each|every|per|times|twice|double|half|out of|difference|gave|give|gives|spent|spend|change|ate|lost|away|took|cost|costs|price|already|needs?|needed|minutes?|hours?|days?|weeks?|percent|equally|share|divide\w*"
          r"|missed|first|second|third|new|old|large|mini|small|big|total|uses?|used|long|meters?|miles?|feet|inches|cubes|years?|friends|coops?|boxes)\b|[%/$]|\d\.\d")


def 背景相加(q):
    """手拆（asdiv-0242）：Hazel caught 48 different fishes while her father caught 46｜How many fishes did they catch → 48＋46＝94。
    手拆（asdiv-0233）：Robyn sold 55 packs of cookies while Lucy sold 43｜How many packs were they able to sell → 98。
    分歧：前面是故事背景句（沒數），量句是「A V N X while/and B V M」（後項省略名詞）；問句問合計但沒有 total 字樣，主答欄讀不出所求。
    綁定：全題 2～4 個數，每個數後面的名詞跟所問名詞同（_同）或省略（後面接標點／and／while）；至少一個同名；
      全題沒有比較／剩餘／每份／倍數／金錢／時間詞（_除外RX）；問 How many X (did|were|do|are) they/… 或含 in total／in all／altogether／together／combined。"""
    全, 問 = _拆2(q)
    if not 全 or _數位(問) or re.search(_除外RX, q):
        return None
    mq = re.search(r"(?i)^how many ([a-z]+(?: [a-z]+)?) (?:did|were|was|do|are|does|will|would|have|has)\b(.*)\?$", 問)
    if not mq:
        return None
    合 = re.search(r"(?i)\b(?:they|both|in total|in all|altogether|together|combined)\b", mq.group(2))
    if not 合 or " " in mq.group(1):
        return None
    X = mq.group(1).split()
    數 = _數位(全)
    if len(數) != 2:
        return None
    同, vs = 0, []
    for m in 數:
        後 = 全[m.end():m.end() + 40]
        mw = re.match(r" (?:(?:different|more|other|kinds of|pieces of|packs of|species of|sets of) )?([a-z]+)(?: ([a-z]+))?", 後)
        if not mw or re.match(r" (?:and|while|but|on|in|at|from|to|for|this|that|the|so)\b", 後) or re.match(r"[.,;!?]", 後 or "."):
            vs.append(_F(m.group(0))); continue
        詞 = [w for w in (mw.group(1), mw.group(2)) if w]
        if any(_同(w, X[-1]) or _同(w, X[0]) for w in 詞) or (len(X) == 2 and " ".join(詞) == " ".join(X)):
            同 += 1; vs.append(_F(m.group(0))); continue
        return None
    if 同 == 0:
        return None
    v = sum(vs)
    return _ok(v, ["＋".join(map(str, vs)) + f"＝{v}"])


def 平分每份59(q):
    """手拆（asdiv-0472）：6 neighbors｜drew 54 animals｜give the same number to her neighbors → 54÷6＝9。手拆（asdiv-0489）：24 potatoes｜equal amount to Jane, herself and her husband（3 人）→ 8。
    分歧：總量和人數分在不同句、中間有背景；人數可由「A, B and C」列名數出。
    綁定：有 equal／equally／same number；全題恰 2 個數（總量 T、份數 M）或 1 個數＋問句前「A, B(,) and C」列 3 個對象；T÷M 為正整數；
      問 how many … each (of them)? (receive|have|get)｜how many … in each …。"""
    全, 問 = _拆2(q)
    if not 全 or not re.search(r"(?i)\b(?:equal|equally|same number|same amount)\b", q):
        return None
    if not re.search(r"(?i)\bhow (?:many|much)\b.*\beach\b", 問) and not re.search(r"(?i)\bhow many\b[^?]*\b(?:did|does|will) [A-Z][a-z]+ (?:eat|get|have|receive)\?", 問):
        return None
    if _數位(問) and not re.search(r"(?i)\beach of the (\d+)\b", 問):
        return None
    數 = _數位(全) + [m for m in _數位(問)]
    if re.search(r"(?i)\b(?:more|less|fewer|left|remain\w*|than|times|twice|half|percent|kept|keep|lost|gave away|ate|already|(?:milli|centi|kilo)\w+|L|kg|g|ml)\b|%", q):
        return None
    vs = [_F(m.group(0)) for m in 數]
    if len(vs) == 1:
        ml = re.search(rf"\b(?:to|among|between) ({_名}), (herself|himself|{_名}),? and (?:her|his) ([a-z]+)\b", 全)
        if not ml:
            return None
        vs.append(Fraction(3))
    if len(set(vs)) == 1 and len(vs) == 2:
        return None
    if len(vs) != 2:
        return None
    T, M = max(vs), min(vs)
    v = T / M
    if not _整正(v) or M <= 1:
        return None
    return _ok(v, [f"{T}÷{M}＝{v}"])


def 容器件數59(q):
    """手拆（asdiv-0462）：envelopes which can contain 10 white papers｜has 120 papers → 12 個信封。手拆（asdiv-0487）：jars which can contain 8｜56 tomatoes → 7。
    分歧：容量（can contain／can hold／at a time）和總量分在不同句（常在 If 子句）；問的是容器數。
    綁定：全題恰 2 個數；容量句 (can contain|can hold|holds) N (X)? 或 N X (is|are) in each C 或 needs N X 或 place N X on a C at a time；
      問 how many C (does|do|will|can|were) …；C 要在陳述出現；總量÷容量為正整數。"""
    全, 問 = _拆2(q)
    if not 全 or _數位(問) and len(_數位(問)) != 1:
        return None
    mq = re.search(r"(?i)^how many ([a-z]+(?: [a-z]+)?) (?:does|do|will|can|were|was|did|are|would)\b", 問)
    if not mq:
        return None
    C = mq.group(1).split()[-1]
    數 = _數位(全) + _數位(問)
    if len(數) != 2 or re.search(r"(?i)\b(?:more|less|fewer|left|remain\w*|than|times|twice|half|percent|each of|already|gave away|lost)\b|%", q):
        return None
    容 = re.search(rf"(?i)\b(?:{C}|[a-z]+) (?:which |that )?(?:can|could) (?:contain|hold|fit)(?: around| only| up to)? ({_N})\b"
                  rf"|\b({_N}) (?:pieces of )?[a-z ]*?(?:is|are) in each {C}\b"
                  rf"|\beach {re.escape(C[:-1] if C.endswith('s') else C)} needs ({_N})\b"
                  rf"|\bplace ({_N}) [a-z ]+? on an? {re.escape(C[:-1] if C.endswith('s') else C)} at a time\b"
                  rf"|\bwanted to have ({_N}) of [a-z ]+ in each\b", q)
    if not 容 or not re.search(rf"(?i)\b{re.escape(C[:-1] if C.endswith('s') else C)}", 全):
        return None
    k = _F(next(g for g in 容.groups() if g))
    vs = [_F(m.group(0)) for m in 數]
    if vs.count(k) != 1 and not (vs[0] == vs[1] == k):
        return None
    T = vs[0] if vs[1] == k else vs[1]
    v = T / k
    if not _整正(v) or k <= 1:
        return None
    return _ok(v, [f"{T}÷{k}＝{v}"])


def 每單位乘數59(q):
    """手拆（asdiv-0437）：268 kg of fruit for every row｜7 rows → 268×7＝1876。手拆（asdiv-0452）：Every entrance has … 283 people｜5 entrances → 1415。
    分歧：率（for every／per／each／in one Y）和單位數（M Ys）分在不同句；前文是背景，主答欄讀不出所求。
    綁定：全題恰 2 個數；率句：N … (for every|for each|per|in each|in one|every) Y，或 Every/Each Y has … N；另一個數 M 直接接 Y 的複數（M Ys／M Y）；
      問句不含 each／every／per／left／more；不含 比較／剩餘 詞；答 N×M。"""
    全, 問 = _拆2(q)
    if not 全 or _數位(問) and len(_數位(問)) != 1:
        return None
    if re.search(r"(?i)\b(?:each|every|per|left|more|less|than|average|remain\w*|spent|change|half|twice|times|percent)\b", 問) or not re.search(r"(?i)^(?:how many|how much|what is the total)\b", 問):
        return None
    if re.search(r"(?i)\b(?:more|less|fewer|left|remain\w*|than|twice|half|percent|already|equally|divided|shared?|gave|lost|spent)\b|%", 全):
        return None
    數 = _數位(全) + _數位(問)
    if len(數) != 2:
        return None
    全問 = 全 + " " + 問
    率 = re.search(rf"\b({_N})\b[^.?]*?\b(?:for every|for each|per|in each|in one|every|each) ([a-z]+)\b", 全問) or \
        re.search(rf"\b(?:[Ee]very|[Ee]ach) ([a-z]+) (?:has|had|have|contains?|holds?|having)\b[^.?]*?\b({_N})\b", 全問)
    if not 率:
        return None
    if 率.re.pattern.startswith(r"\b(?:[Ee]very"):
        Y, n = 率.group(1), 率.group(2)
    else:
        n, Y = 率.group(1), 率.group(2)
    m = [x for x in 數 if x.group(0) != n or x.start() not in (率.start(1), 率.start(2))]
    其 = [x for x in 數 if not (率.start() <= x.start() < 率.end())]
    if len(其) != 1:
        return None
    後 = re.match(r" ([a-z]+)(?: ([a-z]+))?", 全問[其[0].end():])
    if not 後 or not any(_同(w, Y) for w in 後.groups() if w):
        return None
    mq = re.match(r"(?i)how many ([a-z]+)(?: ([a-z]+))?", 問)
    if mq and any(_同(w, Y) for w in mq.groups() if w):
        return None          # 問的是單位數（how many pencil boxes）→ 是除法，不是乘
    if mq:
        # 開發半 asdiv-0647（Each box has four dogs … How many legs → 不是 dogs，要常識腳數）：所問物要等於率的物（N 後面的名詞，跳過 kg／pieces of…）
        nm = next((x for x in 數 if x.group(0) == n and 率.start() <= x.start() < 率.end()), None)
        物 = re.match(r" (?:(?:kg|kilograms?|pieces?|pounds?|liters?|grams?|different|more) (?:of )?)?([a-z]+)(?: ([a-z]+))?", 全問[nm.end():]) if nm else None
        停 = {"in", "on", "at", "of", "to", "for", "each", "every", "per", "and", "the", "a", "an", "it", "them", "there", "are", "is", "how", "many", "much", "all", "total"}
        問詞 = [w for w in re.findall(r"[a-z]+", 問.lower()) if w not in 停]
        if not 物 or not any(x and x not in 停 and _同(w, x) for x in (物.group(1), 物.group(2)) for w in 問詞):
            return None
    v = _F(n) * _F(其[0].group(0))
    return _ok(v, [f"率 {n} / {Y}", f"×{其[0].group(0)}＝{v}"])


def 包裝帳59(q):
    """手拆（主 agent 轉 視窗Claude 自測）：12 trays of cookies with 8 cookies on each tray（96）｜sells 70｜gives 6 to his neighbor → 96−70−6＝20。
    分歧：起點量藏在「N 容器 of X with K X on/in each 容器」（要先乘）；帳本把 12 trays 當起點件數，算出 −64。
    綁定：首句 (makes|bakes|buys|has|picks|packs) N C of X with K X (on|in|per) (each|every) C；之後只准 (sells|gives|eats|uses|loses|donates|drops) N (X)?（＋to …）
      或 (buys|gets|makes|bakes) N more X；問 How many X does/did … have left；全部數用掉。"""
    全, 問 = _拆2(q)
    if not 全:
        return None
    m0 = re.search(r"\b(?:makes|made|bakes|baked|buys|bought|has|had|picks|picked|packs|packed) (\d+) ([a-z]+) of ([a-z]+) with (\d+) ([a-z]+) (?:on|in|per) (?:each|every) ([a-z]+)\b", 全)
    if not m0 or not _同(m0.group(3), m0.group(5)) or not _同(m0.group(2), m0.group(6)):
        return None
    X = m0.group(3)
    mq = re.search(r"(?i)how many ([a-z]+) (?:does|did|will) (?:he|she|they|[A-Z][a-z]+) have left\?", 問)
    if not mq or not _同(mq.group(1), X):
        return None
    帳 = Fraction(m0.group(1)) * Fraction(m0.group(4))
    sp = [m0.span()]
    步 = [f"起點 {m0.group(1)}×{m0.group(4)}＝{帳}"]
    加詞 = ("buys", "bought", "gets", "got", "makes", "made", "bakes", "baked")
    for m in re.finditer(r"\b(sells|sold|gives|gave|eats|ate|uses|used|loses|lost|donates|donated|drops|dropped|buys|bought|gets|got|makes|made|bakes|baked) (\d+)( more)?(?: ([a-z]+))?", 全[m0.end():]):
        if m.group(4) and not _同(m.group(4), X) and m.group(4) not in ("to", "of"):
            return None
        加 = m.group(1) in 加詞
        if 加 and not m.group(3):
            return None
        帳 += Fraction(m.group(2)) if 加 else -Fraction(m.group(2))
        sp.append((m0.end() + m.start(), m0.end() + m.end()))
        步.append(f"{'＋' if 加 else '－'}{m.group(2)} → {帳}")
    if len(sp) < 2 or not _全用(全, sp) or 帳 < 0:
        return None
    return _ok(帳, 步)


說法們 = (("年份鏈", 年份鏈), ("來源合計扣損", 來源合計扣損), ("給倍還分", 給倍還分), ("倍差巢狀", 倍差巢狀), ("年齡倍鏈", 年齡倍鏈),
        ("週期用完每份", 週期用完每份), ("堆疊取整", 堆疊取整), ("一瓶多次花費", 一瓶多次花費), ("骰面合計", 骰面合計), ("倍油耗行程", 倍油耗行程),
        ("工時反推", 工時反推), ("那量合併", 那量合併), ("房牆其餘", 房牆其餘), ("倍分組計價", 倍分組計價), ("配方乘份數", 配方乘份數),
        ("分組離開剩", 分組離開剩), ("產量百分比", 產量百分比), ("性質再分數", 性質再分數), ("三類其餘", 三類其餘), ("附帶倍量每時", 附帶倍量每時),
        ("袋當幾袋", 袋當幾袋), ("分配其餘比較", 分配其餘比較), ("排容都不", 排容都不), ("兩人合加差", 兩人合加差), ("雙數單隻", 雙數單隻),
        ("同時段倍鏈", 同時段倍鏈), ("總數扣兩人", 總數扣兩人), ("兩段每日顆數", 兩段每日顆數), ("序數鏈剩給末", 序數鏈剩給末),
        ("兩類件用量", 兩類件用量), ("同額反推單價", 同額反推單價), ("兩期增幅百分比", 兩期增幅百分比),
        ("倍數單步59", 倍數單步59), ("背景相加", 背景相加), ("平分每份59", 平分每份59), ("容器件數59", 容器件數59), ("每單位乘數59", 每單位乘數59), ("包裝帳59", 包裝帳59))

族 = {"年份鏈": "關係網通用", "來源合計扣損": "單帳鏈", "給倍還分": "單帳鏈", "倍差巢狀": "關係網通用", "年齡倍鏈": "關係網通用",
     "週期用完每份": "率乘量", "堆疊取整": "總量分配", "一瓶多次花費": "率乘量", "骰面合計": "率乘量", "倍油耗行程": "率乘量",
     "工時反推": "合計句", "那量合併": "關係網通用", "房牆其餘": "部分比例", "倍分組計價": "合計句", "配方乘份數": "率乘量",
     "分組離開剩": "部分比例", "產量百分比": "部分比例", "性質再分數": "部分比例", "三類其餘": "部分比例", "附帶倍量每時": "率乘量",
     "袋當幾袋": "率乘量", "分配其餘比較": "單帳鏈", "排容都不": "部分比例", "兩人合加差": "關係網通用", "雙數單隻": "關係網通用",
     "同時段倍鏈": "關係網通用", "總數扣兩人": "關係網通用", "兩段每日顆數": "率乘量", "序數鏈剩給末": "關係網通用",
     "兩類件用量": "率乘量", "同額反推單價": "合計句", "兩期增幅百分比": "部分比例",
     "倍數單步59": "關係網通用", "背景相加": "合計句", "平分每份59": "總量分配", "容器件數59": "總量分配", "每單位乘數59": "率乘量", "包裝帳59": "單帳鏈"}

觸發 = {"年份鏈": {"years earlier", "years later", "years before", "years after"}, "來源合計扣損": {" from "}, "給倍還分": {"total"},
      "倍差巢狀": {", who "}, "年齡倍鏈": {"younger", "her age", "his age"}, "週期用完每份": {"use up", "uses up"},
      "堆疊取整": {"side-by-side", "side by side", "next to each other"}, "一瓶多次花費": {" times"}, "骰面合計": {"-sided"},
      "倍油耗行程": {"gallon", "gallons"}, "工時反推": {"labor"}, "那量合併": {"put together", "combined"}, "房牆其餘": {"walls"},
      "倍分組計價": {" want "}, "配方乘份數": {"centerpiece", "centerpieces"}, "分組離開剩": {"left"}, "產量百分比": {"percent", "percentage"},
      "性質再分數": {"of these"}, "三類其餘": {"in total"}, "附帶倍量每時": {"per hour"}, "袋當幾袋": {"bags", "boxes", "baskets"},
      "分配其餘比較": {"the rest to"}, "排容都不": {"neither"}, "兩人合加差": {"of them"}, "雙數單隻": {"pairs"},
      "同時段倍鏈": {"same time"}, "總數扣兩人": {"total"}, "兩段每日顆數": {"pills"}, "序數鏈剩給末": {"left for"},
      "兩類件用量": {"take"}, "同額反推單價": {"same amount"}, "兩期增幅百分比": {"increase"},
      "倍數單步59": {"times", "twice", "thrice", "double", "triple"}, "背景相加": {"how many"},
      "平分每份59": {"equal", "equally", "same number", "same amount"}, "容器件數59": {"contain", "hold", "in each", "needs", "at a time"}, "每單位乘數59": {"every", "each", "per", "in one"}, "包裝帳59": {"left"}}
