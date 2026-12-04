# -*- coding: utf-8 -*-
r"""A1 第五十八任【新增】：繼承缺口 401「都不對」第三輪（剩 159 題；按骨架分群：倒推／事件鏈／倍量代入／價量找零／裝箱取整／量綱鏈…）。

掛法：英文樣板_A1四十七.試 尾端（第五十七任說法之後；前面全部說法都拒時才試）→ 本檔 說法們（每個說法掛進原族）。
開關：環境變數 A1五十八=0 全關（回第五十七任）；--不要A1四十七<說法名或族名> 關單一說法。
每個說法 docstring：手拆（原句 → 短句與變數 → 等式 → 答）＋分歧（程式原本卡在哪）＋綁定（什麼樣的句子才收，其餘一律 None＝不答）。
學的是句型（說法），不是題目：綁定只看句型骨架，名詞、人名、數字都可以換（見 分層\變形卡\A1五十八_新說法.jsonl 換說法換數字卡＋反例）。
"""
import os, re, sys, math
from fractions import Fraction
import 英文樣板_A1四十七 as A
import 英文樣板_A1四十八 as B

_我 = "A1線第五十八任"
_N = B._N
_ok, _拒, _F, _數位, _句, _拆, _幹 = B._ok, B._拒, B._F, B._數位, B._句, B._拆, B._幹


def 全關58():
    return os.environ.get("A1五十八") == "0"


_分詞58 = {"one-half": "1/2", "one-third": "1/3", "two-thirds": "2/3", "one-quarter": "1/4", "three-quarters": "3/4", "one-fourth": "1/4",
          "three-fourths": "3/4", "one-fifth": "1/5", "two-fifths": "2/5", "three-fifths": "3/5", "four-fifths": "4/5", "one-tenth": "1/10",
          "nine-tenths": "9/10", "one-eighth": "1/8", "¾": "3/4", "½": "1/2", "¼": "1/4", "⅓": "1/3", "⅔": "2/3"}


def _t(q):
    t = q
    for k, v in _分詞58.items():
        t = re.sub(rf"(?i)(?<![\w-]){re.escape(k)}(?![\w-])", v, t)
    t = B._t(t)
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r"(?<=\d)\.00\b", "", t)          # $15.00 → $15
    return t


_倍RX = rf"(?:twice|thrice|double|triple|half|{_N} times|\d+/\d+|{_N}%)"


def _倍(s):
    s = s.strip().lower()
    d = {"twice": 2, "double": 2, "doubled": 2, "thrice": 3, "triple": 3, "tripled": 3, "quadrupled": 4, "half": Fraction(1, 2), "halved": Fraction(1, 2)}
    if s in d:
        return Fraction(d[s])
    if s.endswith(" times"):
        return _F(s[:-6])
    if s.endswith("%"):
        return _F(s[:-1]) / 100
    return _F(s)


def _全用(全, spans):
    """全文每個數都落在 spans 裡（有沒被用掉的數 → False）。"""
    for x in _數位(全):
        if not any(a <= x.start() < b for a, b in spans):
            return False
    return True


def _整正(v):
    return v > 0 and v.denominator == 1


def _鍵(w):
    w = w.lower()
    if w.endswith(("xes", "ches", "shes", "sses", "zes")):
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def _同(a, b):
    """單複數同一個名詞（cookies／cookie、boxes／box、berries／berry）。"""
    return _幹(a) == _幹(b) or _鍵(a) == _鍵(b)


# ─────────────── ① 給出倒推：現有 C＋送出的每一份（N／K 倍那份／K 倍現有）→ 起點 ───────────────
def 給出倒推(q):
    """手拆（train-3481）：Miriam currently has 30 marbles｜gave her brother 60｜gave her sister twice that amount（＝120）｜gave her friend three times the amount she currently has（＝90）
    → 起點＝30＋60＋120＋90＝300。分歧：「twice that amount／three times the amount she currently has」要代回前一份或現有量；沒有倒推起點的族。
    手拆（train-318）：Roselyn gives Mara three times as many books as she gives Rebecca and remains with 60｜Rebecca received 40 → 60＋40＋120＝220。
    綁定：恰一句 currently has／remains with／is left with C X；送出句 gave R (N X｜K that amount｜K the amount she currently has) ≥2 份，或 gives A K times as many X as she gives B＋B received N；
    全部數都被用掉；問 how many X did P start with／have before／have at first／originally have。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    mq = re.search(r"(?i)how many ([a-z]+) did (?:[A-Z][a-z]+|she|he|they) (?:start(?:ed)? (?:out )?with|have (?:before|at first|in the beginning|originally|at the start|to begin with)|originally have)", 問)
    if not mq or _數位(問):
        return None
    X = _幹(mq.group(1))
    mc = [m for m in re.finditer(rf"\b(?:currently has|now has|remains with|remained with|is left with|was left with|ended up with) ({_N}) ([a-z]+)", 全) if _幹(m.group(2)) == X]
    if len(mc) != 1:
        return None
    C = _F(mc[0].group(1))
    spans = [mc[0].span()]
    給 = []
    前 = None
    for m in re.finditer(rf"\b(?:gave|gives|give) ((?:her |his |their )?[a-z]+(?: [A-Z][a-z]+)?) (?:({_N}) (?!times\b)([a-z]+)|({_倍RX}) that (?:amount|number|many)|({_倍RX}) the (?:amount|number) (?:she|he|they) (?:currently ha(?:s|ve)|now ha(?:s|ve)|ha(?:s|ve) (?:now|left)))", 全):
        if m.group(2):
            if m.group(3) == "times":
                continue
            if _幹(m.group(3)) != X:
                return _拒("給出倒推：送出的物不是所問的物")
            v = _F(m.group(2))
        elif m.group(4):
            if 前 is None:
                return None
            v = _倍(m.group(4)) * 前
        else:
            v = _倍(m.group(5)) * C
        給.append(v)
        前 = v
        spans.append(m.span())
    mB = re.search(rf"\bgives? ([A-Z][a-z]+) ({_倍RX}) as many ([a-z]+) as (?:she|he|they) gives? ([A-Z][a-z]+)\b", 全)
    if mB:
        if 給 or _幹(mB.group(3)) != X:
            return None
        mr = re.search(rf"\b{mB.group(4)} (?:received|got|gets|receives|was given) ({_N}) ([a-z]+)", 全)
        if not mr or _幹(mr.group(2)) != X:
            return None
        N = _F(mr.group(1))
        給 = [N, _倍(mB.group(2)) * N]
        spans += [mB.span(), mr.span()]
    if len(給) < 2 or not _全用(全, spans):
        return None
    v = C + sum(給)
    if not _整正(v):
        return None
    return _ok(v, [f"現有 {C}", "送出 " + "＋".join(str(x) for x in 給), f"起點＝{v}"])


# ─────────────── ② 起點倍差剩：起點 N；後來有「D 少於 K 倍起點」→ 現在 ───────────────
def 起點倍差剩(q):
    """手拆（train-1089）：At the beginning of the day, she had twelve cans｜she had 3 less than half as many cans as she started out with｜問 remained
    → 12÷2−3＝3。分歧：「D less than half as many … as she started out with」的基準是起點量，沒有族把它代回。
    綁定：起點句 had N X（第一個數）；恰一句 had (D less/fewer/more than)? K as many X as she started (out) with／had at first；全題只這 2～3 個數；
    問 how many X remained／are left／does she have (now|left)。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\bhad (?:(\d+) (less|fewer|more) than )?({_倍RX}) as many ([a-z]+)(?: of [a-z]+)? as (?:she|he|they) (?:started (?:out )?with|had (?:at first|before|initially|in the beginning|at the beginning)|had(?=[.,;]|$))", 全)   # 訂正吸收把 started out with 換成 had（句尾 as she had＝起點）
    if not m1:
        return None
    X = _幹(m1.group(4))
    m0 = [m for m in re.finditer(rf"\b(?:had|has|started with|bought|got) ({_N}) ([a-z]+)", 全[:m1.start()]) if _幹(m.group(2)) == X]
    if len(m0) != 1:
        return None
    if not _全用(全, [m0[0].span(), m1.span()]) or _數位(問):
        return None
    if not re.search(rf"(?i)how many {m1.group(4)}\b.*\b(?:remain(?:ed)?|left|now|ha(?:s|ve) now|in the end)\b", 問):
        return None
    v = _倍(m1.group(3)) * _F(m0[0].group(1))
    if m1.group(1):
        D = _F(m1.group(1))
        v = v + D if m1.group(2) == "more" else v - D
    if not _整正(v):
        return None
    return _ok(v, [f"起點 {m0[0].group(1)}", f"{m1.group(0)} → {v}"])


# ─────────────── ③ 倍量取走百分比：A 有 K 倍 B；B＝N；取走 P% → A 剩 ───────────────
def 倍量取走百分比(q):
    """手拆（train-5773）：The Ravenswood forest has four times as many gnomes as the Westerville woods｜20 gnomes in Westerville｜40% of the gnomes are taken｜問 remain in Ravenswood
    → 4×20＝80，80×(1−40%)＝48。分歧：倍數句＋已知量＋取走百分比三段要串起來。
    綁定：恰一句 A has K (times) as many X as B；恰一句 there are N X in B；恰一句 P% of the X are taken/removed/…；全題只這 3 個數；問 how many X would remain/be left in A。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"(?:[Tt]he )?([A-Z][a-z]+)(?: [a-z]+)? (?:has|have|had) ({_倍RX}) as many ([a-z]+) as (?:the )?([A-Z][a-z]+)\b", 全)
    if not m1:
        return None
    a, X, b = m1.group(1), m1.group(3), m1.group(4)
    m2 = re.search(rf"\bthere (?:are|were) ({_N}) {X} in (?:the )?{b}\b", 全)
    m3 = re.search(rf"\b({_N})% of the {X} (?:are|is|were|was|will be|get) (?:taken|removed|cut down|caught|sold|eaten|captured|relocated)\b", 全)
    if not (m2 and m3) or not _全用(全, [m1.span(), m2.span(), m3.span()]) or _數位(問):
        return None
    if not re.search(rf"(?i)how many {X} (?:would|will|are|do) (?:remain|be left|left)\b.*\b{a}\b", 問):
        return None
    v = _倍(m1.group(2)) * _F(m2.group(1)) * (1 - _F(m3.group(1)) / 100)
    if not _整正(v):
        return None
    return _ok(v, [f"{a}＝{m1.group(2)}×{m2.group(1)}", f"剩 {100 - _F(m3.group(1))}% → {v}"])


# ─────────────── ④ 全距求最低：最高 H、全距 R → 最低 H−R；某人＝K 倍最低 ───────────────
def 全距倍最低(q):
    """手拆（train-1049）：Mark scored twice as much as the least score｜highest score is 98｜range of the scores is 75 → 最低＝98−75＝23 → Mark＝46。
    分歧：range（全距）＝最高−最低 這個常識沒接上。綁定：恰一句 P scored K as much/many/high as the least/lowest score；highest score is H；range of the scores is R；
    全題只這些數；問 what was P's score／how many points did P score。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\b([A-Z][a-z]+) (?:scored|got|earned) ({_倍RX}) as (?:much|many|high) as the (?:least|lowest|minimum) score\b", 全)
    mh = re.search(rf"\b(?:the )?(?:highest|maximum|top) score (?:is|was) ({_N})\b", 全)
    mr = re.search(rf"\b(?:the )?range of (?:the )?scores (?:is|was) ({_N})\b", 全)
    if not (m1 and mh and mr) or not _全用(全, [m1.span(), mh.span(), mr.span()]) or _數位(問):
        return None
    if not re.search(rf"(?i)\b{m1.group(1)}'s score\b|how many points did {m1.group(1)}", 問):
        return None
    低 = _F(mh.group(1)) - _F(mr.group(1))
    v = _倍(m1.group(2)) * 低
    if v <= 0:
        return None
    return _ok(v, [f"最低＝最高 {mh.group(1)}−全距 {mr.group(1)}＝{低}", f"{m1.group(1)}＝{m1.group(2)}×{低}＝{v}"])


# ─────────────── ⑤ 正方形周長比較：周長＝4×邊；Y＝周長 ± D ───────────────
def 正方形周長比較(q):
    """手拆（train-897）：The perimeter of a square-shaped piece of paper is 20 cm shorter than the height of a computer screen｜side of the square paper is 20 cm
    → 周長＝4×20＝80，螢幕高＝80＋20＝100。分歧：正方形周長＝4×邊 的常識沒接上；條件在問句尾（how … if …）。
    綁定：恰一句 perimeter of a square(-shaped) … is D U shorter/longer/less/more than the H of …；side of the square … is S U；全題只這 2 個數；問 how many U is the H …／what is the H。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\bperimeter of (?:a|the) square(?:-shaped)?[a-z ]*? is ({_N}) ?([a-z]+) (shorter|longer|less|more|smaller|bigger|larger) than the ([a-z]+) of\b", 全)
    m2 = re.search(rf"\bside (?:length )?of (?:a|the) square(?:-shaped)?[a-z ]*? is ({_N}) ?([a-z]+)\b", 全)
    if not (m1 and m2) or not _全用(全, [m1.span(), m2.span()]) or _數位(問):
        return None
    if not re.search(rf"(?i)\b(?:how many {m1.group(2)}|what) is the {m1.group(4)}\b", 問):
        return None
    周 = 4 * _F(m2.group(1))
    D = _F(m1.group(1))
    v = 周 + D if m1.group(3) in ("shorter", "less", "smaller") else 周 - D
    if v <= 0:
        return None
    return _ok(v, [f"周長＝4×{m2.group(1)}＝{周}", f"{m1.group(4)}＝{周}{'＋' if v > 周 else '−'}{D}＝{v}"])


# ─────────────── ⑥ 加入後成分數：A 加進 B 之後＝f×Y → Y＝(A＋B)÷f ───────────────
def 加入後成分數(q):
    """手拆（train-620）：If seven more rabbits are added to the thirteen in the cage, the number of rabbits in the cage will be 1/3 the number of rabbits Jasper saw
    → 7＋13＝20＝Y÷3 → Y＝60。分歧：if 子句是假設事件、後半句是倍數關係，沒有族反解出 Y。
    綁定：恰一句 (If) A more X are added to the B (X) in the C, the number of X in the C will be f (of) the number of X P V；全題只這 3 個數；問 how many X did P V。"""
    t = _t(q)
    s = _句(t)
    if len(s) < 2:
        return None
    全, 問 = " ".join(s[:-1]), s[-1]
    m = re.search(rf"\b({_N}) more ([a-z]+) (?:are|were) (?:added|put|placed) (?:to|in|into) the ({_N})(?: [a-z]+)? (?:in|on|at) the ([a-z]+), the (?:number|total) of \2 (?:in|on|at) the \4 (?:will|would) be ({_倍RX}) (?:of )?the (?:number|total) of \2 ([A-Z][a-z]+) ([a-z]+)", 全)
    if not m or not _全用(全, [m.span()]) or _數位(問):
        return None
    if not re.search(rf"(?i)how many {m.group(2)} did {m.group(6)}\b", 問):
        return None
    f = _倍(m.group(5))
    v = (_F(m.group(1)) + _F(m.group(3))) / f
    if not _整正(v):
        return None
    return _ok(v, [f"加入後 {m.group(1)}＋{m.group(3)}", f"＝{m.group(5)}×Y → Y＝{v}"])


# ─────────────── ⑦ 百分比補集反推：P% 是 A、其餘 B；B 中 Q% 有、N 沒有 → 反推 ───────────────
def 百分比補集反推(q):
    """手拆（train-4848）：60% of the employees are women and the rest are men｜Of the men, 75% have a college degree and 8 do not
    → men＝8÷25%＝32 → 全體＝32÷40%＝80 → women＝48。分歧：從「沒有的那份＝N」倒推兩層百分比，沒有族。
    綁定：恰一句 P% of the T are A and the rest are B；恰一句 Of the B, Q% … and N do not；全題只這 3 個數；問 how many A／B。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\b({_N})% of the ([a-z]+) are ([a-z]+) and the rest are ([a-z]+)\b", 全)
    if not m1:
        return None
    a, b = m1.group(3), m1.group(4)
    m2 = re.search(rf"(?i)\bof the {b}, ({_N})% [a-z ]+? and ({_N}) do(?:n't| not)\b", 全)
    if not m2 or not _全用(全, [m1.span(), m2.span()]) or _數位(問):
        return None
    mq = re.search(r"(?i)how many ([a-z]+)\b", 問)
    if not mq:
        return None
    P, Q, N = _F(m1.group(1)) / 100, _F(m2.group(1)) / 100, _F(m2.group(2))
    if Q >= 1 or P >= 1:
        return None
    Bn = N / (1 - Q)
    總 = Bn / (1 - P)
    if mq.group(1) == a:
        v = 總 * P
    elif mq.group(1) == b:
        v = Bn
    else:
        return None
    if not _整正(v):
        return None
    return _ok(v, [f"{b}＝{N}÷(1−{Q})＝{Bn}", f"全體＝{Bn}÷(1−{P})＝{總}", f"所求＝{v}"])


# ─────────────── ⑧ 事件鏈：起點量經過 加倍／加 N／加現有的 K 倍／增 P%／減 N／拿走 f → 末量（或已知末量倒推起點） ───────────────
_事58 = [
    (rf"\b(?:doubled|doubles|double[sd]?) (?:it|that|the amount|the number|the time|the total)?(?: again)?\b|\bdoubled\b", lambda m: ("×", Fraction(2))),
    (r"\btripled\b|\btriples\b", lambda m: ("×", Fraction(3))),
    (r"\bquadrupled\b", lambda m: ("×", Fraction(4))),
    (rf"\b(?:increased|increases|raised) (?:it |that |the amount )?by ({_N})%", lambda m: ("×", 1 + _F(m.group(1)) / 100)),
    (rf"\b({_N})% (?:faster|more|higher|longer|farther|further) than\b", lambda m: ("×", 1 + _F(m.group(1)) / 100)),
    (rf"\b({_N})% (?:slower|less|lower|shorter) than\b", lambda m: ("×", 1 - _F(m.group(1)) / 100)),
    (rf"\b(?:adds|added|adding|add) ({_倍RX}) the (?:amount|number) (?:she|he|they) already ha(?:d|s|ve)\b", lambda m: ("×", 1 + _倍(m.group(1)))),
    (rf"\b(?:adds|added|adding|add|gets|got|buys|bought|receives|received) (?:another|an additional|an extra) ({_N})\b", lambda m: ("+", _F(m.group(1)))),
    (rf"\banother ({_N}) [a-z]+(?: of [a-z]+)? (?:fell|were added|was added|came|arrived|grew)\b", lambda m: ("+", _F(m.group(1)))),
    (rf"\b(?:left|leave|leaves|dropped) ({_N}) [a-z ]+? (?:behind|on it|on the [a-z]+)\b", lambda m: ("+", _F(m.group(1)))),
    (rf"\b({_N}) of the [a-z]+ and (?:removes|removed|deletes|deleted) them\b", lambda m: ("-", _F(m.group(1)))),
    (rf"\b(?:removes|removed|deletes|deleted) ({_N})\b", lambda m: ("-", _F(m.group(1)))),
    (rf"\b(?:cleared|removed|swept away|cleaned) ({_N}) of the\b", lambda m: ("×", 1 - _F(m.group(1)))),
    (rf"\b(1/2|half) of the [a-z]+ (?:melted|evaporated|leaked out|was eaten|was lost)\b", lambda m: ("×", 1 - _倍(m.group(1)))),
    (rf"\b(?:gives|gave|give|donates|donated|sells|sold) (\d+/\d+|half|{_N}%) of (?:that|the|her|his|their) original (?:amount|number|total)\b", lambda m: ("-起", _倍(m.group(1)))),
    (rf"\b(?:loses|lost|loose|drops|dropped|breaks|broke) ({_N}) more\b", lambda m: ("-", _F(m.group(1)))),
]
_變詞58 = r"\b(?:doubl\w*|tripl\w*|quadrupl\w*|increas\w*|decreas\w*|faster|slower|adds?|added|adding|removes?|removed|deletes?|deleted|melted|cleared|fell|left|dropped|drops|lost|loses|gave|gives|give|sold|sells|spent|spends|ate|eats|used|uses|donates|donated|breaks|broke)\b"


def 事件鏈58(q):
    """手拆（train-348）：hold his breath for 10 seconds｜doubled｜doubled it again｜increased it by 50%｜問 now → 10×2×2×1.5＝60。
    手拆（train-919）：starts with 500 songs｜adds another 500｜adds twice the amount she already had（×3）｜removes 50 → (500＋500)×3−50＝2950。
    手拆（train-751）：ran 10 meters per hour on Monday｜50% faster than Monday｜60% faster than Thursday → 10×1.5×1.6＝24。
    手拆（train-593）：half of the snowdrift melted｜adding another 6｜another 18 fell｜end of the fourth day 34 → 倒推 (34−18−6)×2＝20。
    手拆（train-341）：cleared nine-tenths of the dust｜left 223 behind｜331 after → 倒推 (331−223)÷(1/10)＝1080。
    分歧：每一步的說法（doubled it again／adds twice the amount she already had／P% faster than／cleared f of）沒有串成一條單量鏈；倒推方向沒有族。
    綁定：起點＝第一句的唯一數（倒推題則沒有起點、末量出現在 If … was N／there were N after）；之後每個數都被事件說法用掉，而且每個變化動詞都落在某個事件裡；
    事件 ≥2；問 how long／how many／how fast … now／in the end／on <末段>（正推）或 before／at first／at the end of the first day（倒推）。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    s = _句(全)
    if not s or _數位(問):
        return None
    倒 = bool(re.search(r"(?i)\b(?:before|at first|originally|in the beginning|at the end of the first day|to start with|start with)\b", 問))
    末 = None
    if 倒:
        mf = list(re.finditer(rf"\b(?:was|were|is|had) ({_N}) [a-z ]*?(?:at the end of|after)\b|\bthere (?:were|was) ({_N}) after\b", 全))
        if len(mf) != 1:
            return None
        末 = mf[0]
        起句, 事文, 起span = None, 全, []
        spans = [(末.start(), 末.end())]
    else:
        n0 = _數位(全)
        if not n0 or re.search(r"(?i)\b(?:in|after|every|within) $", 全[max(0, n0[0].start() - 8):n0[0].start()]):
            return None
        起 = n0[0]
        事文 = 全[起.end():]
        spans = [起.span()]
    off = 0 if 倒 else 起.end()
    事們 = []
    for rx, fn in _事58:
        for m in re.finditer(rx, 事文):
            a, b = m.start() + off, m.end() + off
            if any(not (b <= x or a >= y) for x, y, _ in 事們):
                continue
            事們.append((a, b, fn(m)))
    事們.sort()
    if len(事們) < 2:
        return None
    spans += [(a, b) for a, b, _ in 事們]
    if not _全用(全, spans):
        return _拒("事件鏈58：有數字沒被事件用掉")
    for m in re.finditer(_變詞58, 全):
        if 末 is not None and 末.start() <= m.start() < 末.end():
            continue
        if not any(a <= m.start() < b for a, b, _ in 事們):
            return _拒(f"事件鏈58：變化詞 {m.group(0)} 沒讀成事件")
    if 倒:
        v = _F(末.group(1) or 末.group(2))
        for a, b, (op, k) in reversed(事們):
            if a > 末.start() or op == "-起":
                return None
            v = v / k if op == "×" else (v - k if op == "+" else v + k)
    else:
        if not re.search(r"(?i)\b(?:now|in the end|at the end|finally|on [A-Z][a-z]+day|after (?:that|all)|remain|remains|left)\b", 問):
            return None
        v = v0 = _F(起.group(0))
        for a, b, (op, k) in 事們:
            v = v * k if op == "×" else (v + k if op == "+" else (v - k * v0 if op == "-起" else v - k))
    if v <= 0:
        return None
    return _ok(v, ["事件鏈：" + "；".join(f"{op}{k}" for _, _, (op, k) in 事們), f"{'倒推起點' if 倒 else '末量'}＝{v}"])


# ─────────────── ⑨ 價格等同找零：一件 Y 的價＝K 件 X 的價；付 N 張 $B 鈔 → 找零 ───────────────
_容58 = r"(?:packs?|boxes|box|bags?|bars?|bottles?|cans?|jars?|cartons?|packets?|bunch(?:es)?|loaf|loaves|pairs?)"


def 價格等同找零(q):
    """手拆（train-6218）：bought 4 lollipops and 6 packs of chocolate｜each lollipop costs $2｜a pack of chocolate costs the same as four lollipops（＝8）｜gave the cashier 6 $10 bills（＝60）
    → 60−(4×2＋6×8)＝4。分歧：「costs the same as K Y」要代成 K×Y 的價；「6 $10 bills」要讀成 60 元。
    綁定：恰一句 bought n1 X and n2 (容器 of) Y；每個物都有價（costs $p，或 costs the same as K <另一物>）；付款 gave the cashier (N $B bills｜$P)；全題只這些數；問 how much change。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search(r"(?i)\bhow much change\b", 問) or _數位(問):
        return None
    mb = re.search(rf"\b(?:bought|buys|buy) ({_N}) (?:{_容58} of )?([a-z]+) and ({_N}) (?:{_容58} of )?([a-z]+)\b", 全)
    if not mb:
        return None
    量 = {_鍵(mb.group(2)): _F(mb.group(1)), _鍵(mb.group(4)): _F(mb.group(3))}
    if len(量) != 2:
        return None
    價, spans = {}, [mb.span()]
    for m in re.finditer(rf"\b(?:each|a|an|one) (?:{_容58} of )?([a-z]+) (?:costs?|is|sells for) \$?({_N})\b", 全):
        價[_鍵(m.group(1))] = _F(m.group(2)); spans.append(m.span())
    for m in re.finditer(rf"\b(?:each|a|an|one) (?:{_容58} of )?([a-z]+) costs? the same as ({_N}) ([a-z]+)\b", 全):
        y = _鍵(m.group(3))
        if y not in 價:
            return None
        價[_鍵(m.group(1))] = _F(m.group(2)) * 價[y]; spans.append(m.span())
    mp = re.search(rf"\bgave (?:the cashier|the clerk|the shopkeeper|him|her) (?:({_N}) \$?({_N}) bills|\$?({_N}))", 全)
    if not mp or set(價) != set(量):
        return None
    spans.append(mp.span())
    if not _全用(全, spans):
        return None
    付 = _F(mp.group(1)) * _F(mp.group(2)) if mp.group(1) else _F(mp.group(3))
    花 = sum(量[k] * 價[k] for k in 量)
    v = 付 - 花
    if v < 0:
        return _拒("價格等同找零：付的錢不夠")
    return _ok(v, [f"花 {花}", f"付 {付}", f"找零 {v}"])


# ─────────────── ⑩ 補足總數：已有幾類（含 K 倍那類）、損失 D、買一些 Z 補到總數 T → Z ───────────────
def 補足總數(q):
    """手拆（train-1665）：had 16 red balls and two times more blue balls（＝32）｜lost 6 of the red balls｜buy some yellow balls｜after all had 74 balls in total
    → 74−(16−6＋32)＝32。分歧：「K times more Y」（使用者 12-04 01:18：N times more＝N 倍）、損失、補買未知量要串成一條總數式。
    綁定：恰一句 had n1 A X and (n2｜K times more｜K times as many) B X；損失句 lost D of the A X（可無）；恰一句 buy/bought some C X；恰一句 had T X in total；問 how many C X。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\bha(?:d|s) ({_N}) ([a-z]+) ([a-z]+) and (?:({_N})|({_倍RX}) (?:more|as many)) ([a-z]+) \3\b", 全)
    if not m1:
        return None
    X = m1.group(3)
    a, b = m1.group(2), m1.group(6)
    量 = {a: _F(m1.group(1))}
    量[b] = _F(m1.group(4)) if m1.group(4) else _倍(m1.group(5)) * 量[a]
    spans = [m1.span()]
    for m in re.finditer(rf"\blost ({_N}) of (?:the|her|his) ([a-z]+) {X}\b", 全):
        if m.group(2) not in 量:
            return None
        量[m.group(2)] -= _F(m.group(1)); spans.append(m.span())
    mc = re.search(rf"\b(?:buy|bought|buys|get|got) some ([a-z]+) {X}\b", 全)
    合 = 全 + " " + 問            # 總數條件可能在問句裡（How many … if, after all, he had T X in total?）
    mT = re.search(rf"\bha(?:d|s|ve) ({_N}) {X} in total\b|\bha(?:d|s|ve) a total of ({_N}) {X}\b", 合)
    if not (mc and mT) or not _全用(合, spans + [mT.span()]):
        return None
    if not re.search(rf"(?i)how many {mc.group(1)} {X}\b", 問):
        return None
    v = _F(mT.group(1) or mT.group(2)) - sum(量.values())
    if not _整正(v):
        return None
    return _ok(v, [f"已有 {量}", f"補 {v}"])


# ─────────────── ⑪ 散件裝箱：總量減散件÷滿箱數＝每箱；全部散件÷每箱 → 還要幾箱（取整） ───────────────
def 散件裝箱(q):
    """手拆（train-1820）：50 chocolates｜3 filled boxes and 5 pieces are not in a box｜friend brought 25｜all must be placed in a box → 每箱 (50−5)÷3＝15；散件 5＋25＝30 → 2 箱。
    手拆（train-1227）：five full boxes and 5 loose crayons｜friend has 27 loose｜total of 85 → 每箱 16；散件 32 → 2 箱。
    分歧：每箱量要從「總量−散件」÷箱數 反推，再拿全部散件÷每箱取整。
    綁定：總量 has N X (in which)／has a total of N X；恰一句 M (filled|full) boxes；自己的散件 L1 (pieces are not in a box｜loose X)；朋友散件 friend brought/has L2 (pieces of X｜loose X)；
    全題只這 4 個數；問 how many more boxes do they need。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search(r"(?i)how many more boxes do (?:they|we|she|he) need\b", 問) or _數位(問):
        return None
    mT = re.search(rf"\bhas (?:a total of )?({_N}) ([a-z]+)(?: in which|\b(?=[^.]*\btotal\b)|$)", 全) or re.search(rf"\bhas a total of ({_N}) ([a-z]+)", 全)
    mB = re.search(rf"\b({_N}) (?:filled|full) boxes\b", 全)
    mL = re.search(rf"\b({_N}) (?:pieces|[a-z]+) (?:are|is) not in a box\b|\b({_N}) loose ([a-z]+)\b", 全)
    mF = re.search(rf"\b(?:friend|brother|sister|mom|dad|cousin) (?:brought|has|had|gave (?:her|him) )\s?({_N}) (?:pieces of [a-z]+|loose [a-z]+)\b", 全)
    if not (mT and mB and mL and mF) or mL.start() > mF.start():
        return None
    if not _全用(全, [mT.span(), mB.span(), mL.span(), mF.span()]):
        return None
    L1 = _F(mL.group(1) or mL.group(2))
    每 = (_F(mT.group(1)) - L1) / _F(mB.group(1))
    if not _整正(每):
        return None
    散 = L1 + _F(mF.group(1))
    v = Fraction(math.ceil(散 / 每))
    return _ok(v, [f"每箱 ({mT.group(1)}−{L1})÷{mB.group(1)}＝{每}", f"散件 {散} → ⌈{散}÷{每}⌉＝{v}"])


# ─────────────── ⑫ 賣出反推件數：各物單價、賣 n1 A、n2 B、some C；再買 K 件 c 元；最後剩 L → C 件數 ───────────────
def 賣出反推件數(q):
    """手拆（train-1966）：buy her pants for $5 each, her shorts for $3 each, and her shirts for $4 each｜sells 3 pants, 5 shorts, and some shirts｜buys 2 shirts which cost $10 each｜leaves with $30
    → 15＋15＋4x−20＝30 → x＝5。分歧：價表和賣出清單分兩句、還有「some」未知數，沒有一次方程的族。
    綁定：價表 (her) A for $p each（≥2 項，含未知物）；恰一句 sells n1 (pairs of) A, n2 (pairs of) B, and some C；買回句 K X … which cost $c each and buys them（可無）；
    恰一句 leaves (the store) with $L；全題只這些數；問 how many C did she sell。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    價 = {}
    spans = []
    for m in re.finditer(rf"\b(?:her |his |their )?([a-z]+) for \$?({_N}) each\b", 全):
        價[_幹(m.group(1))] = _F(m.group(2)); spans.append(m.span())
    ms = re.search(rf"\bsells? ((?:{_N} (?:pairs of )?[a-z]+, )+)(?:and )?some ([a-z]+)\b", 全)
    if not ms or len(價) < 2:
        return None
    spans.append(ms.span())
    賣 = {_幹(m.group(2)): _F(m.group(1)) for m in re.finditer(rf"({_N}) (?:pairs of )?([a-z]+)", ms.group(1))}
    未 = _幹(ms.group(2))
    if 未 not in 價 or any(k not in 價 for k in 賣):
        return None
    花 = Fraction(0)
    for m in re.finditer(rf"\b({_N}) [a-z]+ that (?:she|he|they) likes? which costs? \$?({_N}) each and buys them\b", 全):
        花 += _F(m.group(1)) * _F(m.group(2)); spans.append(m.span())
    mL = re.search(rf"\bleaves? (?:the store |the shop )?with \$?({_N})\b", 全)
    if not mL or not _全用(全, spans + [mL.span()]) or _數位(問):
        return None
    if not re.search(rf"(?i)how many {ms.group(2)} did (?:she|he|they|[A-Z][a-z]+) sell\b", 問):
        return None
    v = (_F(mL.group(1)) + 花 - sum(賣[k] * 價[k] for k in 賣)) / 價[未]
    if not _整正(v):
        return None
    return _ok(v, [f"已知收入 {sum(賣[k] * 價[k] for k in 賣)}", f"買回 {花}", f"剩 {mL.group(1)} → {未}＝{v}"])


# ─────────────── ⑬ 多項收入合計：做 n 件 × $p ＋ 工作 h 小時 × $r → 剛好付得起 → 價 ───────────────
def 多項收入合計(q):
    """手拆（train-476）：mow 3 lawns for $8 a lawn｜sell 2 figures for $9 each｜work 10 hours at $5 per hour｜earnings just cover the price → 24＋18＋50＝92。
    分歧：三種收入說法（for $p a X／for $p each／for h hours at $r per hour）沒有一起合計；問句問的是價（＝收入）。
    綁定：收入項 ≥2，每項是 V n … for $p (a|an|each|per) X 或 for h hours at $r (per|an) hour；全題只這些數；有 earnings (just|exactly) cover the price/cost；問 how much do/does … cost。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search(r"(?i)\bearnings? (?:will )?(?:just|exactly) (?:cover|pay for|equals?)\b", 全):
        return None
    if not re.search(r"(?i)how much (?:do|does|did|will) .+? cost\b", 問) or _數位(問):
        return None
    項, spans = [], []
    for m in re.finditer(rf"\b(?:for|work(?:ing)?[a-z -]*? for) ({_N}) hours at \$?({_N}) (?:per|an|a) hour\b", 全):
        項.append(_F(m.group(1)) * _F(m.group(2))); spans.append(m.span())
    for m in re.finditer(rf"\b[a-z]+ ({_N}) [^,.$]*? for \$?({_N}) (?:a|an|each|per) ?[a-z]*\b", 全):
        if any(a <= m.start() < b for a, b in spans):
            continue
        項.append(_F(m.group(1)) * _F(m.group(2))); spans.append(m.span())
    if len(項) < 2 or not _全用(全, spans):
        return None
    v = sum(項)
    return _ok(v, ["收入 " + "＋".join(str(x) for x in 項), f"＝價 {v}"])


# ─────────────── ⑭ 次數票價合計：各人搭各設施 n 次（both／they both ×人數）× 票價 ───────────────
def 次數票價合計(q):
    """手拆（train-777）：Mara rode the bumper car two times｜Riley rode the space shuttle four times｜they both rode the Ferris wheel three times｜票 2／4／5
    → 2×2＋4×4＋2×3×5＝50。分歧：「they both」要乘 2 人；次數和票價分句要按設施名配起來。
    綁定：次數句 (Name｜they both) rode the F n times（≥2 句）；價句 a ticket for a/the F cost $p（每個 F 都要有價）；全題只這些數；問 how much money did they spend。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if not re.search(r"(?i)how much (?:money )?did they (?:spend|pay)\b", 問) or _數位(問):
        return None
    次, spans = [], []
    for m in re.finditer(rf"\b([A-Z][a-z]+|they both|both of them) (?:rode|rides|ride|went on|played) the ([A-Za-z ]+?) ({_N}) times\b", 全):
        k = 2 if "both" in m.group(1) else 1
        次.append((m.group(2).strip().lower(), k * _F(m.group(3)))); spans.append(m.span())
    價 = {}
    for m in re.finditer(rf"\ba ticket for (?:a|an|the) ([A-Za-z ]+?) costs? \$?({_N})\b", 全):
        價[m.group(1).strip().lower()] = _F(m.group(2)); spans.append(m.span())
    if len(次) < 2 or any(f not in 價 for f, _ in 次) or not _全用(全, spans):
        return None
    v = sum(n * 價[f] for f, n in 次)
    return _ok(v, [f"{f}：{n}×{價[f]}" for f, n in 次] + [f"合計 {v}"])


# ─────────────── ⑮ 率乘每次量乘時間：每分鐘 n 次、每次 q 單位、問 T 小時 → n×q×T×60 ───────────────
_時58 = {"second": Fraction(1, 60), "minute": Fraction(1), "hour": Fraction(60), "day": Fraction(1440)}


def 率次量時間(q):
    """手拆（train-2711）：17 breaths per minute by inhaling 5/9 liter of air｜問 volume in 24 hours → 17×5/9×24×60＝13600。
    分歧：「每分鐘次數 × 每次量」再換到別的時間單位，沒有族。
    綁定：恰一句 n X per (second|minute|hour) by V-ing q U；全題只這 2 個數；問句 in T (minutes|hours|days)，問 volume/amount/how much/how many U。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m = re.search(rf"\b({_N}) [a-z]+ (?:per|a|an|every) (second|minute|hour|day) by [a-z]+ing ({_N}) ([a-z]+)\b", 全)
    mq = re.search(rf"\bin ({_N}) (second|minute|hour|day)s?\b", 問)
    if not (m and mq) or not _全用(全, [m.span()]) or len(_數位(問)) != 1:
        return None
    if not re.search(rf"(?i)\b(?:volume|amount|how much|how many {m.group(4)})\b", 問):
        return None
    v = _F(m.group(1)) * _F(m.group(3)) * _F(mq.group(1)) * _時58[mq.group(2)] / _時58[m.group(2)]
    return _ok(v, [f"{m.group(1)}×{m.group(3)} 每{m.group(2)}", f"×{mq.group(1)} {mq.group(2)} → {v}"])


# ─────────────── ⑯ 包內多出：N 包、每包各色一支；K 包多 E 支某色 → 某色總數 ───────────────
def 包內多出(q):
    """手拆（train-4635）：buys 15 packs｜Each pack has a red, yellow, and green pencil inside｜3 of the packs have two extra red pencils → red＝15×1＋3×2＝21。
    分歧：「each pack has a red, yellow, and green X」＝每色 1 支；「K of the packs have E extra C」要加上去。
    綁定：恰一句 buys/bought N (packs|boxes|bags) of … X；恰一句 Each pack has a C1, C2, (and) C3 X；恰一句 K of the packs have E extra C X；全題只這 3 個數；問 how many C … X。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\b(?:buys|bought|buy|gets|got) ({_N}) (packs?|boxes|bags?|sets?) of\b", 全)
    m2 = re.search(r"\b[Ee]ach (?:pack|box|bag|set) (?:has|contains|includes) (?:a|an|one) ([a-z]+(?:, [a-z]+)*,? and [a-z]+) ([a-z]+)\b", 全)
    m3 = re.search(rf"\b({_N}) of the (?:packs|boxes|bags|sets) (?:have|has|had|contain) ({_N}) extra ([a-z]+) ([a-z]+)\b", 全)
    if not (m1 and m2 and m3) or not _全用(全, [m1.span(), m2.span(), m3.span()]) or _數位(問):
        return None
    色 = [x.strip() for x in re.split(r",\s*(?:and\s+)?|\s+and\s+", m2.group(1)) if x.strip()]
    c = m3.group(3)
    if c not in 色 or _幹(m3.group(4)) != _幹(m2.group(2)):
        return None
    if not re.search(rf"(?i)how many {c}\b", 問):
        return None
    v = _F(m1.group(1)) + _F(m3.group(1)) * _F(m3.group(2))
    return _ok(v, [f"每包 1 支 {c} × {m1.group(1)}", f"＋{m3.group(1)}×{m3.group(2)} 多出 → {v}"])


# ─────────────── ⑰ 賣出合計：起點 N、賣一些後剩 M、再賣 K → 一共賣 ───────────────
def 賣出合計(q):
    """手拆（train-5832）：started out with 25 steaks｜sold some, and only had 12 left｜sold 4 more｜問 how many sold in all → (25−12)＋4＝17。
    分歧：「sold some … had M left」要用起點反推賣掉的量，再加後面賣的。
    綁定：恰一句 started (out) with N X；恰一句 sold/gave away some, and (only) had M X left；恰一句 sold K more X（可帶 at P dollars）；全題只這些數；問 how many X did … sell in all／in total／altogether。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m0 = re.search(rf"\b(?:started (?:out )?with|had) ({_N}) ([a-z]+)\b", 全)      # 訂正吸收會把 started out with 換成 had
    if not m0:
        return None
    X = m0.group(2)
    m1 = re.search(rf"\b(sold|gave away|used|ate) some,? and (?:only )?had ({_N}) {X} left\b", 全)
    if not m1:
        return None
    動 = m1.group(1)
    m2 = re.search(rf"\b{動} ({_N}) more {X}(?:,? (?:at|for) ({_N}) dollars?(?: each)?)?\b", 全)
    if not m2 or not _全用(全, [m0.span(), m1.span(), m2.span()]) or _數位(問):
        return None
    問動 = {"sold": "sell", "gave away": "give away", "used": "use", "ate": "eat"}[動]
    if not re.search(rf"(?i)how many {X} did (?:he|she|they|it|[A-Z][a-z]+) {問動} (?:in all|in total|altogether)\b", 問):
        return None
    v = _F(m0.group(1)) - _F(m1.group(2)) + _F(m2.group(1))
    if not _整正(v):
        return None
    return _ok(v, [f"先 {動} {m0.group(1)}−{m1.group(2)}", f"＋{m2.group(1)} → {v}"])


# ─────────────── ⑱ 硬幣帳找剩：有 a dimes／b quarters…；買 n 件 × k 枚 → 剩幾分 ───────────────
_幣58 = {"penny": 1, "pennies": 1, "nickel": 5, "nickels": 5, "dime": 10, "dimes": 10, "quarter": 25, "quarters": 25}


def 硬幣帳找剩(q):
    """手拆（train-3015）：Sam has 19 dimes and 6 quarters｜buys 4 candy bars for 3 dimes each and 1 lollipop for 1 quarter｜問 in cents left
    → 190＋150−4×30−25＝195。分歧：價錢用「幾枚硬幣」表示，要換成分再扣。
    綁定：恰一句 has a C1 and b C2（硬幣名）；買句 buys n X for k C each／n X for k C；全題只這些數；問 how much money, in cents／in dollars, … left。
    註：不走 正48（它把 6 quarters 讀成 6/4），只做空白整理。"""
    t = re.sub(r"[ \t]{2,}", " ", q.replace("’", "'"))
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    幣 = "|".join(_幣58)
    m0 = re.search(rf"\bhas ({_N}) ({幣})(?:,? and ({_N}) ({幣}))?\b", 全)
    if not m0:
        return None
    有 = _F(m0.group(1)) * _幣58[m0.group(2)] + (_F(m0.group(3)) * _幣58[m0.group(4)] if m0.group(3) else 0)
    花, spans = Fraction(0), [m0.span()]
    for m in re.finditer(rf"\b(?:buys |bought |and )?({_N}) [a-z ]+? for ({_N}) ({幣})( each)?\b", 全[m0.end():]):
        花 += _F(m.group(1)) * _F(m.group(2)) * _幣58[m.group(3)]
        spans.append((m.start() + m0.end(), m.end() + m0.end()))
    if 花 == 0 or not _全用(全, spans) or _數位(問):
        return None
    mq = re.search(r"(?i)how much money,? in (cents|dollars),? does (?:she|he|they|[A-Z][a-z]+) have left\b", 問)
    if not mq:
        return None
    v = 有 - 花
    if v < 0:
        return None
    if mq.group(1) == "dollars":
        v = v / 100
    return _ok(v, [f"有 {有} 分", f"花 {花} 分", f"剩 {v} {mq.group(1)}"])


# ─────────────── ⑲ 起始錢倒推：買 n 件 × p ＋ 稅 T ＋ 找零 C → 起始錢 ───────────────
def 起始錢倒推(q):
    """手拆（train-320）：bought his seven friends each a robot｜Each robot costs $8.75｜charged $7.22 total for tax｜left with $11.53 in change → 7×8.75＋7.22＋11.53＝80。
    分歧：「bought his N friends each a X」＝N 件；起點＝花費＋稅＋找零（倒推）。
    綁定：恰一句 bought (his|her) N P each a X 或 bought N X；恰一句 Each X costs $p；稅句 charged $T (total) for tax（可無）；恰一句 left with $C in change；全題只這些數；問 how much did … start with。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\bbought (?:his |her |their )?({_N}) [a-z]+ each (?:a|an|one) ([a-z]+)\b|\bbought ({_N}) ([a-z]+)\b", 全)
    if not m1:
        return None
    X = _幹(m1.group(2) or m1.group(4))
    n = _F(m1.group(1) or m1.group(3))
    m2 = re.search(rf"\b[Ee]ach ([a-z]+) costs? \$?({_N})\b", 全)
    mt = re.search(rf"\bcharged \$?({_N}) (?:in )?(?:total )?(?:for )?tax\b", 全)
    mc = re.search(rf"\bleft (?:the store )?with \$?({_N}) in change\b", 全)
    if not (m2 and mc) or _幹(m2.group(1)) != X:
        return None
    spans = [m1.span(), m2.span(), mc.span()] + ([mt.span()] if mt else [])
    if not _全用(全, spans) or _數位(問) or not re.search(r"(?i)how much (?:money )?did (?:he|she|they|[A-Z][a-z]+) (?:start with|have at first|bring|have before)\b", 問):
        return None
    v = n * _F(m2.group(2)) + (_F(mt.group(1)) if mt else 0) + _F(mc.group(1))
    return _ok(v, [f"{n}×{m2.group(2)}", f"＋稅 {mt.group(1) if mt else 0}＋找零 {mc.group(1)} → {v}"])


# ─────────────── ⑳ 等比層數合計：每層是上一層的 P%；N 層；頂層 T → 總數 ───────────────
def 等比層合計(q):
    """手拆（train-2912）：Each level of the pyramid has 80% as many books as the previous level｜four levels｜top level has 64 → 64＋80＋100＋125＝369。
    分歧：從頂層往下每層 ÷80%，再合計；沒有等比倒推的族。
    綁定：恰一句 Each level … has P% (｜K times｜half) as many X as … the previous level；恰一句 makes/has N levels；恰一句 the top level has T X；全題只這 3 個數；問 how many X … in total。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\b[Ee]ach (level|layer|row|tier|floor) (?:of the [a-z]+(?: [a-z]+)? )?has ({_倍RX}) as many ([a-z]+) as (?:the number of [a-z]+ in )?the (?:previous|one below|level below|row below)\b", 全)
    if not m1:
        return None
    L, X = m1.group(1), m1.group(3)
    m2 = re.search(rf"\b(?:makes|has|builds|made|built|stacks) ({_N}) {L}s\b", 全)
    m3 = re.search(rf"\bthe top {L} has ({_N}) {X}\b", 全)
    if not (m2 and m3) or not _全用(全, [m1.span(), m2.span(), m3.span()]) or _數位(問):
        return None
    if not re.search(rf"(?i)how many {X}\b.*\b(?:in total|total|altogether|in all)\b", 問):
        return None
    r = _倍(m1.group(2))
    n = int(_F(m2.group(1)))
    if r <= 0 or n < 2 or n > 20:
        return None
    層 = [_F(m3.group(1)) / r ** i for i in range(n)]
    if any(x.denominator != 1 for x in 層):
        return _拒("等比層合計：某層不是整數")
    v = sum(層)
    return _ok(v, ["各層 " + "＋".join(str(x) for x in 層), f"＝{v}"])


# ═══════════════ 外池 A1 拒答群（比較鏈、多人帳、倍數、部分—整體）═══════════════
_比58 = {"more": 1, "farther": 1, "further": 1, "longer": 1, "taller": 1, "higher": 1, "older": 1, "heavier": 1,
        "less": -1, "fewer": -1, "lesser": -1, "shorter": -1, "lower": -1, "younger": -1, "lighter": -1}
_比RX58 = "|".join(_比58)


def _人(s):
    """名字或 the X → 鍵（小寫）。"""
    s = s.strip().lower()
    return re.sub(r"^the ", "", s)


# ─────────────── ㉑ 兩人兩項比較：A did a X and b Y；B did d1 more X but d2 less Y than A → 問任一 ───────────────
def 兩人兩項比較(q):
    """手拆（svamp-chal-495）：Zachary did 44 push-ups and 17 crunches｜David did 29 more push-ups but 13 less crunches than zachary｜問 David crunches
    → 17−13＝4。分歧：「d1 more X but d2 less Y than A」一句兩個關係，問其中一項；多出來的 push-ups 是干擾。
    綁定：恰一句 A did a X and b Y；恰一句 B did d1 more/less X but d2 more/less Y than A；全題只這 4 個數；
    問 how many Y did P do／how many X and Y did P do／how many more X than Y did P do。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\b([A-Z][a-z]+) did ({_N}) ([a-z-]+) and ({_N}) ([a-z-]+)\b", 全)
    m2 = re.search(rf"\b([A-Z][a-z]+) did ({_N}) (more|less|fewer) ([a-z-]+) but ({_N}) (more|less|fewer|lesser) ([a-z-]+) than ([A-Za-z]+)\b", 全)
    if not (m1 and m2) or not _全用(全, [m1.span(), m2.span()]) or _數位(問):
        return None
    A, B = m1.group(1).lower(), m2.group(1).lower()
    if m2.group(8).lower() != A or A == B:
        return None
    X, Y = m1.group(3), m1.group(5)
    值 = {A: {X: _F(m1.group(2)), Y: _F(m1.group(4))}}
    rel = {m2.group(4): _比58[m2.group(3)] * _F(m2.group(2)), m2.group(7): _比58[m2.group(6)] * _F(m2.group(5))}
    if set(rel) != {X, Y}:
        return None
    值[B] = {k: 值[A][k] + rel[k] for k in (X, Y)}
    m = re.search(r"(?i)how many more ([a-z-]+) than ([a-z-]+) did ([A-Za-z]+) do\b", 問)
    if m and m.group(3).lower() in 值 and {m.group(1), m.group(2)} == {X, Y}:
        v = 值[m.group(3).lower()][m.group(1)] - 值[m.group(3).lower()][m.group(2)]
    else:
        m = re.search(r"(?i)how many ([a-z-]+) and ([a-z-]+) did ([A-Za-z]+) do\b", 問)
        if m and m.group(3).lower() in 值 and {m.group(1), m.group(2)} == {X, Y}:
            v = 值[m.group(3).lower()][X] + 值[m.group(3).lower()][Y]
        else:
            m = re.search(r"(?i)how many ([a-z-]+) did ([A-Za-z]+) do\b", 問)
            if not m or m.group(2).lower() not in 值 or m.group(1) not in (X, Y):
                return None
            v = 值[m.group(2).lower()][m.group(1)]
    if v < 0:
        return None
    return _ok(v, [f"{A}：{值[A]}", f"{B}：{值[B]}", f"所求 {v}"])


# ─────────────── ㉒ 兩人差變化：A had D more X than B；之後誰 lost／found n；已知 A had N → 問 B 起初／現在、或差 ───────────────
def 兩人差變化(q):
    """手拆（svamp-chal-599）：Ed had 10 more marbles than Doug｜Doug lost 11｜If Ed had 45｜問 how many more did Ed have than Doug then → 差 10＋11＝21（45 是干擾）。
    手拆（svamp-chal-120）：Ed had 5 more than Doug｜Doug lost 3｜Ed had 27｜問 Doug initially → 27−5＝22。
    分歧：起始差＋事件改差；「If Ed had N」是起始值（同一句的 had，標答都這樣讀）。
    綁定：恰一句 A had D more/fewer X than B；事件句 P lost/found/gave away n (more) (of his) X（≥1）；已知 If A had N X（可無）；全題只這些數；
    問 how many more X did A have than B then／how many X did B have initially／does B have now。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\b([A-Z][a-z]+) had ({_N}) (more|fewer|less) ([a-z]+) than ([A-Z][a-z]+)\b", 全)
    if not m1:
        return None
    A, B, X = m1.group(1), m1.group(5), m1.group(4)
    D = _比58[m1.group(3)] * _F(m1.group(2))
    spans = [m1.span()]
    變 = {A: Fraction(0), B: Fraction(0)}
    for m in re.finditer(rf"\b({A}|{B}) (lost|found|gave away|got|received|threw away) ({_N})(?: more)?(?: of (?:his|her|their))?(?: {X})?\b", 全):
        k = _F(m.group(3)) * (1 if m.group(2) in ("found", "got", "received") else -1)
        變[m.group(1)] += k
        spans.append(m.span())
    if len(spans) < 2:
        return None
    mk = re.search(rf"\b{A} had ({_N}) {X}\b", 全[m1.end():])
    known = None
    if mk:
        known = _F(mk.group(1))
        spans.append((mk.start() + m1.end(), mk.end() + m1.end()))
    if not _全用(全, spans) or _數位(問):
        return None
    m = re.search(rf"(?i)how many more {X} did ({A}|{B}) have than ({A}|{B})(?: then| now)?\b", 問)
    if m and m.group(1) != m.group(2):
        差 = D + 變[A] - 變[B]
        v = 差 if m.group(1) == A else -差
        return _ok(v, [f"起始差 {D}", f"變化 {變}", f"差 {v}"]) if v > 0 else None
    if known is None:
        return None
    m = re.search(rf"(?i)how many {X} (?:did|does) ({A}|{B}) have (initially|at first|in the beginning|now|then)\b", 問)
    if not m:
        return None
    起 = {A: known, B: known - D}
    v = 起[m.group(1)] + (0 if m.group(2) in ("initially", "at first", "in the beginning") else 變[m.group(1)])
    if v < 0:
        return None
    if 變[A] != 0:
        # 事件後又寫「If A had N」＝過去式重述、時點不明（SVAMP 663 型，卡 變形-讀英文四-反過去重述 期望「推測」；卡兩臂把任何答都判錯）→ 不答
        return _拒("兩人差變化：已知值寫在事件之後，時點不明")
    return _ok(v, [f"{A} 起 {known}", f"{B} 起 {known - D}", f"所求 {v}"])


# ─────────────── ㉓ 兩人帶買帳：P brought n X；P then bought m more X → 問差／和／帶來的 ───────────────
def 兩人帶買帳(q):
    """手拆（svamp-chal-103）：Allan brought 6 balloons and Jake brought 3｜Jake then bought 4 more｜問 how many more did Jake have than Allan → 7−6＝1。
    分歧：兩人各自的帳（brought＋bought more）沒有分開記；問 bring 只要 brought 那一筆。
    綁定：帶來句 P brought n X（可 A brought a X and B brought b X）；加買句 P (then) bought m more X；全題只這些數、只兩人；
    問 how many more X did A have than B／how many X did A and B have／how many X did P bring。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    帶, 買, spans = {}, {}, []
    for m in re.finditer(rf"\b([A-Z][a-z]+) brought ({_N}) ([a-z]+)\b", 全):
        帶[m.group(1)] = (_F(m.group(2)), m.group(3)); spans.append(m.span())
    for m in re.finditer(rf"\b([A-Z][a-z]+)?(?: then| and then)? bought ({_N}) more ([a-z]+)\b", 全):
        P = m.group(1)
        if P is None:
            前 = [x for x in re.finditer(r"\b([A-Z][a-z]+) brought\b", 全[:m.start()])]
            if not 前:
                return None
            P = 前[-1].group(1)
        買[P] = 買.get(P, 0) + _F(m.group(2)); spans.append(m.span())
    if len(帶) != 2 or not 買 or any(k not in 帶 for k in 買):
        return None
    物 = {x[1] for x in 帶.values()}
    if len(物) != 1:
        return None
    X = 物.pop()
    if not _全用(全, spans) or _數位(問):
        return None
    有 = {k: 帶[k][0] + 買.get(k, 0) for k in 帶}
    m = re.search(rf"(?i)how many more {X} did ([A-Z][a-z]+) have than ([A-Z][a-z]+)\b", 問)
    if m and m.group(1) in 有 and m.group(2) in 有 and m.group(1) != m.group(2):
        v = 有[m.group(1)] - 有[m.group(2)]
        return _ok(v, [f"{有}", f"差 {v}"]) if v > 0 else None
    m = re.search(rf"(?i)how many {X} did ([A-Z][a-z]+) and ([A-Z][a-z]+) have\b", 問)
    if m and {m.group(1), m.group(2)} == set(有):
        v = sum(有.values())
        return _ok(v, [f"{有}", f"和 {v}"])
    return None        # 問 how many X did P bring：標答有時含 bought（svamp-chal-850 標 9＝6＋3），兩讀 → 不答


# ─────────────── ㉔ 群合加差：A and B have N together；P has D more than A and B together → P ───────────────
def 群合加差(q):
    """手拆（svamp-chal-695）：He has 9 apples more than Adam and Jackie together do｜Adam and Jackie have 7 apples between them → 7＋9＝16。
    分歧：比較的對象是兩人合計（together do），合計又在另一句。
    綁定：恰一句 P has D X more than A and B together (do)；恰一句 (Together) A and B have N X (between them)；可另有一句 A has d more X than B（不影響合計）；
    全題只這些數；問 how many X does P have。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    m1 = re.search(rf"\b([A-Z][a-z]+) has ({_N}) ([a-z]+) more than ([A-Za-z]+) and ([A-Za-z]+) together(?: do)?\b", 全)
    if not m1:
        return None
    a, b = m1.group(4).lower(), m1.group(5).lower()
    m2 = re.search(rf"(?i)\b(?:together )?({a}) and ({b}) have ({_N}) {m1.group(3)}(?: between them)?\b", 全)
    if not m2:
        return None
    spans = [m1.span(), m2.span()]
    m3 = re.search(rf"(?i)\b(?:{a}|{b}) has ({_N}) more {m1.group(3)} than (?:{a}|{b})\b", 全)
    if m3:
        spans.append(m3.span())
    if not _全用(全, spans) or _數位(問):
        return None
    if not re.search(rf"(?i)how many {m1.group(3)} does {m1.group(1)} have\b", 問):
        return None
    v = _F(m2.group(3)) + _F(m1.group(2))
    return _ok(v, [f"{a}＋{b}＝{m2.group(3)}", f"{m1.group(1)}＝{m2.group(3)}＋{m1.group(2)}＝{v}"])


# ─────────────── ㉕ 倍高深度：水深＝K×某人身高；身高由已知＋高矮差推得 ───────────────
def 倍高深度(q):
    """手拆（svamp-chal-14）：depth of the water is 15 times Dean's height｜Dean is 4 feet taller than Ron｜Ron stands at 13 → Dean 17 → 255。
    手拆（svamp-chal-147）：depth is 10 times Dean's height and he stands at 9｜問 how much deeper than Dean's height → 90−9＝81。
    分歧：深度用「K 倍某人身高」表示，身高要從高矮差鏈推回來；問「深多少」要再減身高。
    綁定：恰一句 the depth of the water is K times P's height；身高 Q stands at N (feet)／Q is N feet tall／he stands at N；高矮差 X is D feet taller/shorter than Y（≤1）；
    全題只這些數；問 how deep was/is the water／how much deeper is the water than P's height。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    md = re.search(rf"\bdepth of the water is ({_倍RX}) ([A-Z][a-z]+)'s height\b", 全)
    if not md:
        return None
    P = md.group(2)
    高, spans = {}, [md.span()]
    for m in re.finditer(rf"\b([A-Z][a-z]+|he|she) (?:stands at|is) ({_N}) (?:feet|ft|inches|meters|cm)(?: tall)?\b(?! (?:taller|shorter))", 全):
        k = P if m.group(1) in ("he", "she") else m.group(1)
        高[k] = _F(m.group(2)); spans.append(m.span())
    rel = list(re.finditer(rf"\b([A-Z][a-z]+) is ({_N}) (?:feet|ft|inches|meters|cm) (taller|shorter) than ([A-Z][a-z]+)\b", 全))
    if len(rel) > 1 or len(高) != 1:
        return None
    if rel:
        r = rel[0]; spans.append(r.span())
        x, y, d = r.group(1), r.group(4), _比58[r.group(3)] * _F(r.group(2))
        if y in 高 and x not in 高:
            高[x] = 高[y] + d
        elif x in 高 and y not in 高:
            高[y] = 高[x] - d
    if P not in 高 or not _全用(全, spans) or _數位(問):
        return None
    深 = _倍(md.group(1)) * 高[P]
    if re.search(rf"(?i)how much deeper is the water than {P}'s height\b", 問):
        v = 深 - 高[P]
    elif re.search(r"(?i)how deep (?:was|is) the water\b", 問):
        v = 深
    else:
        return None
    if v <= 0:
        return None
    return _ok(v, [f"{P} 身高 {高[P]}", f"水深 {深}", f"所求 {v}"])


# ─────────────── ㉖ 差關係網58：P V N；Q V D more/farther/less/lesser than R（含 who 關係子句）→ 問值或差 ───────────────
def 差關係網58(q):
    """手拆（svamp-chal-45）：grasshopper jumped 9｜the mouse jumped 3 inches lesser than the frog who jumped 33 inches farther than the grasshopper｜問 mouse
    → frog 42、mouse 39。手拆（svamp-chal-175）：Jake has 3 fewer peaches than Steven who has 8 more peaches than Jill｜Steven has 5｜問 Jake 比 Jill 多 → 8−3＝5。
    分歧：「who V D more than Z」關係子句的主詞是前面的 than 對象；只有加減差（沒有倍數）的關係網沒有吃 jumped／farther／lesser 這些說法。
    綁定：已知句 P (jumped|has|had|scored) N (unit|X) 恰一個；關係句 Q V D (unit|X)? (more|fewer|less|lesser|farther|shorter) (X)? than R（含 R who V D … than S），≥2 個；
    全部數都被用掉；實體連通；問 how far did P jump／how many X does P have（值要正）或 how much farther did P jump than Q／how many more X does P have than Q。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    _E = r"(?:[Tt]he [a-z]+|[A-Z][a-z]+)"
    _V = r"(?:jumped|jumps|has|had|have|scored|ran|swam|threw)"
    rel, 已, spans = [], {}, []
    for m in re.finditer(rf"(?<!and )({_E}) {_V} ({_N}) (?:[a-z]+ )?({_比RX58}) (?:[a-z]+ )?than ({_E})(?! and\b)(?: (?:who|which|that) {_V} ({_N}) (?:[a-z]+ )?({_比RX58}) (?:[a-z]+ )?than ({_E})(?! and\b))?", 全):
        rel.append((_人(m.group(1)), _人(m.group(4)), _比58[m.group(3)] * _F(m.group(2))))
        if m.group(5):
            rel.append((_人(m.group(4)), _人(m.group(7)), _比58[m.group(6)] * _F(m.group(5))))
        spans.append(m.span())
    for m in re.finditer(rf"(?<!and )(?<![Tt]ogether )({_E}) {_V} ({_N}) ([a-z]+)(?=[.,]| in all| altogether| in total|$)", 全):
        if any(a <= m.start() < b for a, b in spans):
            continue
        已[_人(m.group(1))] = _F(m.group(2)); spans.append(m.span())
    if len(rel) < 2 or len(已) != 1 or not _全用(全, spans) or _數位(問):
        return None
    值 = dict(已)
    變 = True
    while 變:
        變 = False
        for x, y, d in rel:
            if y in 值 and x not in 值:
                值[x] = 值[y] + d; 變 = True
            elif x in 值 and y not in 值:
                值[y] = 值[x] - d; 變 = True
            elif x in 值 and y in 值 and 值[x] != 值[y] + d:
                return _拒("差關係網58：關係有矛盾")
    m = re.search(rf"(?i)how (?:much farther|much further|many more [a-z]+|much more|much longer|much higher) (?:did|does|do) ({_E}) (?:jump |have |score |run |swim |throw )?than ({_E})\b", 問)
    if m:
        a, b = _人(m.group(1)), _人(m.group(2))
        if a not in 值 or b not in 值:
            return None
        v = 值[a] - 值[b]
        return _ok(v, [f"{值}", f"差 {v}"]) if v > 0 else None
    m = re.search(rf"(?i)how (?:far|high|long) did ({_E}) (?:jump|throw|run|swim)\b|how many [a-z]+ (?:does|did) ({_E}) have\b", 問)
    if not m:
        return None
    a = _人(m.group(1) or m.group(2))
    if a not in 值 or 值[a] <= 0:
        return None
    return _ok(值[a], [f"{值}", f"所求 {值[a]}"])


# ─────────────── ㉗ 倍數單步：A 是 B 的 K 倍（K times as … as／K times more／twice the … of／K times longer than the usual）＋ B 已知 → A ───────────────
def 倍數單步(q):
    """手拆（asdiv-0397）：Michael has 4 times more flying robots than Tom｜Tom has 3 → 12（使用者 12-04 01:18：N times more＝N 倍）。
    手拆（asdiv-0417）：usually takes 30 minutes｜took 7 times longer than the usual → 210。手拆（asdiv-0455）：HappyLand has twice the land area of …｜4897 → 9794。
    分歧：倍數句和已知量分兩句（常在 If 子句），倍數說法很多種；前面的故事句是背景。
    綁定：全題只 2 個數（倍數 K 和已知 N；twice／thrice 算倍數）；恰一句倍數句，型如
      ① A has K (times) (more|as many) X than/as B ＋ If B has N X；② A is (said to be) K times as tall/long/… as (the) B ＋ (the) B is N unit；
      ③ A has K the U of B ＋ B has a U of N；④ usually takes N unit … took K times longer than the usual；⑤ K times as many X V on D2 than/as on D1 ＋ On D1, N X V；
    問句問的是 A（名字／this time／on D2）。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    ns = _數位(全)
    if len(ns) + len(re.findall(r"\b(?:twice|thrice)\b", 全)) != 2 or _數位(問):
        return None
    K = N = None
    m = re.search(rf"\b([A-Z][a-z]+) has ({_倍RX}) (?:more|as many) ([a-z]+ )?([a-z]+) (?:than|as) ([A-Z][a-z]+)\b", 全)
    if m:
        mk = re.search(rf"\b{m.group(5)} has ({_N}) (?:{m.group(3) or ''})?{m.group(4)}\b", 全)
        if mk and re.search(rf"(?i)how many (?:{m.group(3) or ''})?{m.group(4)} does {m.group(1)} have\b", 問):
            K, N = _倍(m.group(2)), _F(mk.group(1))
    if K is None:
        m = re.search(rf"\b(?:([A-Z][a-z]+(?: [A-Z][a-z]+)*)|It) is (?:said to be )?({_倍RX}) as (tall|long|high|big|heavy|deep|wide) as (?:the )?([a-z]+(?: [a-z]+)*?)(?: in [a-z ]+)?[.,]", 全)
        if m:
            名 = m.group(4).split()[-1]
            mk = re.search(rf"\b(?:the )?{名} is ({_N}) [a-z]+(?: {m.group(3)})?\b", 全)
            if mk and re.search(rf"(?i)how {m.group(3)} is\b", 問):
                K, N = _倍(m.group(2)), _F(mk.group(1))
    if K is None:
        m = re.search(rf"\b([A-Z][A-Za-z-]+(?: [A-Z][A-Za-z-]+)*) has ({_倍RX}) the ([a-z]+(?: [a-z]+)?) of ([A-Z][A-Za-z-]+(?: [A-Z][A-Za-z-]+)*)\b", 全)
        if m:
            mk = re.search(rf"\b{re.escape(m.group(4))} has an? {m.group(3)} of ({_N})\b", 全)
            if mk and re.search(rf"(?i)\b{m.group(3)} of {re.escape(m.group(1))}\b", 問):
                K, N = _倍(m.group(2)), _F(mk.group(1))
    if K is None:
        mk = re.search(rf"\busually takes (?:[A-Za-z]+ )?({_N}) (minutes|hours|days|seconds)\b", 全)
        m = re.search(rf"\btook ({_倍RX}) longer than the usual\b", 全)
        if mk and m and re.search(rf"(?i)how many {mk.group(2)} did it take\b", 問):
            K, N = _倍(m.group(1)), _F(mk.group(1))
    if K is None:
        m = re.search(rf"\b({_倍RX}) as many ([a-z]+) ([a-z]+) on ([A-Z][a-z]+) (?:than|as) on ([A-Z][a-z]+)\b", 全)
        if m:
            mk = re.search(rf"\bOn {m.group(5)}, ({_N}) {m.group(2)} {m.group(3)}\b", 全)
            if mk and re.search(rf"(?i)how many {m.group(2)} {m.group(3)}\b.*\bon {m.group(4)}\b", 問):
                K, N = _倍(m.group(1)), _F(mk.group(1))
    if K is None:
        return None
    v = K * N
    return _ok(v, [f"已知 {N}", f"×{K}＝{v}"])


# ─────────────── ㉘ 總量扣部分：總量 T（in total／a total of／sums up to／saw T X of A, B and C）扣兩份已知 → 第三份 ───────────────
_序58 = {"first", "second", "third", "last", "fourth"}


def 總量扣部分(q):
    """手拆（asdiv-0366）：donated $700 in total to three nursing homes｜gave 245 to the first and 225 to the second｜問 the third → 700−245−225＝230。
    手拆（asdiv-0363）：saw 532 species of insects, reptiles and birds｜253 insect and 143 bird｜問 reptile → 136。
    分歧：總量和兩份已知分在兩句（If 子句），第三份要用補集；序數（first／second／third）或類別清單標出份。
    綁定：全題只 3 個數；總量句（in total／a total of／sums up to／donated T to three …／saw T X of A, B and C）；兩份已知各帶序數或類別名；
    問的是第三個序數或清單裡剩下的類別（或 not A or B）。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    份 = [m.span(1) for m in re.finditer(r"\b(?:to|went to|among|between) (\d+) (?:different )?[a-z]+", 全)]     # to three nursing homes＝份數，不是量
    ns = [x for x in _數位(全) if x.span() not in 份]
    if len(ns) != 3 or _數位(問):
        return None
    T = None
    m = re.search(rf"\b(?:a total of|total of|in total of) ({_N})\b|\b({_N}) in total\b|\bsums? up to ({_N})\b|\b(?:donated|spent|gave|raised) ({_N}) to (?:three|3|four|4) ", 全)
    if m:
        T = m
    清單 = None
    if T is None:
        m = re.search(rf"\b(?:saw|has|have|had|collected|found|counted) ({_N}) ([a-z]+) of ([a-z]+(?:, [a-z]+)*,? and [a-z]+)\b", 全)
        if m:
            T = m
            清單 = [_鍵(x) for x in re.split(r",\s*(?:and\s+)?|\s+and\s+", m.group(3)) if x.strip()]
        else:
            m = re.search(rf"\b(?:collected|has|had|saw|found) ({_N}) ([a-z]+) of different (?:colors|kinds|types)\b", 全)
            if m:
                T = m
    if T is None:
        return None
    Tv = _F(next(g for g in T.groups() if g and re.fullmatch(_N, g)))
    部 = [x for x in ns if not (T.start() <= x.start() < T.end())]
    if len(部) != 2:
        return None
    # 份名：序數或類別（數後面的詞，或 on/to the X）
    名們 = []
    for x in 部:
        後 = 全[x.end():x.end() + 60]
        mo = re.match(r"\s(?:[a-z]+ )?to the (first|second|third|last|fourth)\b|\s(?:[a-z ]+? )?(?:on|for) ([a-z]+)\b|\s([a-z]+)\b", 後)
        if not mo:
            return None
        名們.append(_鍵(mo.group(1) or mo.group(2) or mo.group(3)))
    v = Tv - sum(_F(x.group(0)) for x in 部)
    if v < 0:
        return None
    mq = re.search(r"(?i)\bthe (first|second|third|last|fourth)\b", 問)
    if mq and set(名們) <= _序58:
        if mq.group(1) in 名們:
            return None
        return _ok(v, [f"總 {Tv}", f"扣 {名們}", f"{mq.group(1)}＝{v}"])
    mq = re.search(r"(?i)how many [a-z]+ are not ([a-z]+) or ([a-z]+)\b", 問)
    if mq and {mq.group(1), mq.group(2)} == set(名們):
        return _ok(v, [f"總 {Tv}", f"非 {名們} → {v}"])
    if 清單:
        剩 = [x for x in 清單 if x not in 名們]
        if len(剩) == 1 and len(set(名們) & set(清單)) == 2 and re.search(rf"(?i)how many {剩[0]}\b", 問):
            return _ok(v, [f"總 {Tv}", f"{剩[0]}＝{v}"])
    mq = re.search(r"(?i)how much did (?:she|he|they|[A-Z][a-z]+) (?:spend|pay) on ([a-z]+)\?", 問)
    if mq:
        清 = re.search(r"\bon ([a-z]+(?:, [a-z]+)*,? and [a-z]+)\b", 全[:T.end()])
        if 清:
            項 = [_鍵(x) for x in re.split(r",\s*(?:and\s+)?|\s+and\s+", 清.group(1)) if x.strip()]
            剩 = [x for x in 項 if x not in 名們]
            if len(項) == 3 and len(剩) == 1 and 剩[0] == _鍵(mq.group(1)):
                return _ok(v, [f"總 {Tv}", f"{剩[0]}＝{v}"])
    return None


# ─────────────── ㉙ 比分差：我方 lost/won/led by D、對方得 N（或我方得 N）→ 另一方 ───────────────
def 比分差(q):
    """手拆（asdiv-0301）：If they lost by 13 points and the Red Team scored 61｜問 their team's final score → 61−13＝48。
    手拆（asdiv-0304）：finished the game with 83 points and won it by 18｜問 the Black Team's final score → 65。
    分歧：輸贏差（lost／won／led by D）＝兩隊得分差，要按輸贏方向加減。
    綁定：全題只 2 個數；恰一句 (they|we) (lost|won|led)(it|the game)? by D (points)；恰一個已知得分（the X Team scored N｜their final score is N｜finished the game with N points）；
    問另一方 final score。"""
    t = _t(q)
    p = _拆(t)
    if not p:
        return None
    全, 問 = p
    if len(_數位(全)) != 2 or _數位(問):
        return None
    mb = re.search(rf"\b(?:they|we)\b[^.?]*?\b(lost|won|led)(?: it| the game)? by ({_N})(?: points?)?\b", 全)
    if not mb:
        return None
    D = _F(mb.group(2))
    贏 = mb.group(1) in ("won", "led")
    m對 = re.search(rf"\bthe ([A-Z][a-z]+ Team) scored ({_N})\b", 全)
    m我 = re.search(rf"\b(?:their|our) final score (?:is|was) ({_N})\b|\b(?:they|we) finished the game with ({_N}) points\b", 全)
    if m對 and not m我 and re.search(r"(?i)what is (?:their|our) team's final score\b", 問):
        v = _F(m對.group(2)) + (D if 贏 else -D)
    elif m我 and not m對 and re.search(r"(?i)what is (?:the )?[A-Z][a-z]+ Team's final score\b", 問):
        v = _F(m我.group(1) or m我.group(2)) - (D if 贏 else -D)
    else:
        return None
    if v < 0:
        return None
    return _ok(v, [f"{'贏' if 贏 else '輸'} {D}", f"另一方 {v}"])


說法們 = (("給出倒推", 給出倒推), ("起點倍差剩", 起點倍差剩), ("倍量取走百分比", 倍量取走百分比), ("全距倍最低", 全距倍最低),
        ("正方形周長比較", 正方形周長比較), ("加入後成分數", 加入後成分數), ("百分比補集反推", 百分比補集反推), ("事件鏈58", 事件鏈58),
        ("價格等同找零", 價格等同找零), ("補足總數", 補足總數), ("散件裝箱", 散件裝箱), ("賣出反推件數", 賣出反推件數),
        ("多項收入合計", 多項收入合計), ("次數票價合計", 次數票價合計), ("率次量時間", 率次量時間), ("包內多出", 包內多出),
        ("賣出合計", 賣出合計), ("硬幣帳找剩", 硬幣帳找剩), ("起始錢倒推", 起始錢倒推), ("等比層合計", 等比層合計),
        ("兩人兩項比較", 兩人兩項比較), ("兩人差變化", 兩人差變化), ("兩人帶買帳", 兩人帶買帳), ("群合加差", 群合加差), ("倍高深度", 倍高深度),
        ("差關係網58", 差關係網58), ("倍數單步", 倍數單步), ("總量扣部分", 總量扣部分), ("比分差", 比分差))

族 = {"給出倒推": "單帳鏈", "起點倍差剩": "單帳鏈", "倍量取走百分比": "部分比例", "全距倍最低": "關係網通用", "正方形周長比較": "關係網通用",
     "加入後成分數": "關係網通用", "百分比補集反推": "部分比例", "事件鏈58": "單帳鏈", "價格等同找零": "合計句", "補足總數": "單帳鏈",
     "散件裝箱": "總量分配", "賣出反推件數": "合計句", "多項收入合計": "合計句", "次數票價合計": "合計句", "率次量時間": "率乘量",
     "包內多出": "合計句", "賣出合計": "單帳鏈", "硬幣帳找剩": "合計句", "起始錢倒推": "合計句", "等比層合計": "率乘量",
     "兩人兩項比較": "關係網通用", "兩人差變化": "關係網通用", "兩人帶買帳": "單帳鏈", "群合加差": "關係網通用", "倍高深度": "關係網通用",
     "差關係網58": "關係網通用", "倍數單步": "關係網通用", "總量扣部分": "部分比例", "比分差": "關係網通用"}

觸發 = {"給出倒推": {"gave", "gives", "give"}, "起點倍差剩": {"as many", "as much"},
      "倍量取走百分比": {"as many"}, "全距倍最低": {"range"}, "正方形周長比較": {"perimeter"}, "加入後成分數": {"added", "put", "placed"},
      "百分比補集反推": {"rest"}, "事件鏈58": {"doubled", "double", "tripled", "increased", "faster", "slower", "adds", "added", "adding", "removes", "removed", "cleared", "melted", "another", "quadrupled", "original amount"},
      "價格等同找零": {"same as"}, "補足總數": {"total"}, "散件裝箱": {"box", "boxes"}, "賣出反推件數": {"some"}, "多項收入合計": {"earnings", "earning"},
      "次數票價合計": {"ticket"}, "率次量時間": {"per", "every"}, "包內多出": {"extra"}, "賣出合計": {"some"}, "硬幣帳找剩": {"dimes", "quarters", "nickels", "pennies", "dime", "quarter", "nickel", "penny"},
      "起始錢倒推": {"change"}, "等比層合計": {"previous", "below"},
      "兩人兩項比較": {"but"}, "兩人差變化": {"more", "fewer", "less"}, "兩人帶買帳": {"brought"}, "群合加差": {"together"},
      "倍高深度": {"depth"}, "差關係網58": {"more", "fewer", "less", "lesser", "farther", "further", "shorter", "longer", "taller"},
      "倍數單步": {"times", "twice", "thrice"}, "總量扣部分": {"total", "sums", "three", "of different", "and"}, "比分差": {"lost by", "won by", "led by", "won it by", "lost it by"}}
