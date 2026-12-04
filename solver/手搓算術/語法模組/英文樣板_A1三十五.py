# -*- coding: utf-8 -*-
r"""A1 第三十五任【新增】：接在 A1三十四 之後（由 英文樣板_A1三十三.試 尾端呼叫），只在英文讀解（含 A1二九～三十四）都拒答時才試；
原本會答的路徑一行不動。每族吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None。
說法對照寫在 英文階梯\說法表.jsonl 的 "線": "A1" 行（族名同下）。

防線（每族都有）：先把數詞正規成阿拉伯數字；題裡每個數字都要被某個角色吃掉，數字個數對不上就不答。

族（開關：--不要A1三十五<族>；全部：--不要A1三十五樣板）
  單位換算：If one U1 is N U2 ＋ 另一量 M U2 ＋ how many U1 → M÷N（反向 → M×N）。（3326）
  百分比否定：P% of the X V ＋ there were N X ＋ how many did not V → N×(1−P%)。（3037）
  連續子集：N X ＋ P1% of the X were A ＋ P2% of the A were B … ＋ how many … B → N×ΠP。（3523）
  連續剩下：起始量（有 N／每期 N × K 期）＋ 依序 spends F of it／of what is left ＋ how much left → 起始×Π(1−F)。（2124）
  扣其餘：總量 T ＋ 各部分（數值／K as many as 另一部分）＋ the rest → 問 the rest ＝ T−Σ。（6061、1944、454）
  倍加反推：A ＝ K×B ± N（N more than K times the number of B）＋ 一邊已知 → 另一邊。（2096、1360）
  倍數合計：A 是 B 的 K 倍 ＋ 總共 N → B＝N÷(K+1)。（2260）
  速率流入：有 N U ＋ flows in／drains at R U/min for T min → N±R×T。（2423）
  倍速工時：A makes K times more per hour than B ＋ B earns $N per hour ＋ H-hour workday → K×N×H。（7188）
  每時賺：It takes S H hours to V one X ＋ N X ＋ earn $M for N X ＋ per hour → M÷(H×N)。（1793）
  往返：each made K round trips ＋ D miles from ＋ total distance → 人數×K×2×D。（5113）
  反向距離：opposite directions ＋ 兩速率 ＋ after T hours ＋ distance between them → (R1+R2)×T。（2252）
  速率變慢：V R U per minute ＋ now N U less per minute ＋ W U → 分鐘＝W÷(R−N)。（600）
  平分：divide it equally with his K siblings → T÷(K+1)；$N a month split evenly with your friend after a year → N×12÷2。（1373、1382）
  成對：N attended ＋ K attended on their own ＋ how many couples → (N−K)÷2。（2295）
  勝率：A has won N games and B has won M ＋ what percentage has A won → N÷(N+M)×100。（2299）
  分期省：$C cash or $D down payment and $M a month for K months ＋ save by paying cash → D+M×K−C。（1079）
  每期倍增：save twice the amount saved the previous month ＋ In January $N ＋ in May → N×2^(月差)。（2708）
  存減用：buy N X a week ＋ eat M X every K weeks, saving the rest ＋ After W weeks → N×W − M×W÷K。（1042）
  折扣單價：$P per kilogram ＋ D% discount on each kilogram ＋ pay for N kilograms → P×N×(1−D)。（5625）
  固定加面積：cost $A to remove ＋ $P per square foot ＋ L*W feet ＋ cost to replace → A＋P×L×W。（1239）
  分給買：gave F of his allowance to a friend ＋ X cost C cents apiece ＋ allowance is $A → A×F÷C。（2292）
"""
import os
import re
import sys
from fractions import Fraction

_個 = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
_十 = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_單 = {"ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
      "seventeen": 17, "eighteen": 18, "nineteen": 19, "hundred": 100}
_分母詞 = r"(?:half|halves|third|thirds|quarter|quarters|fourth|fourths|fifth|fifths)"
N = r"(\d+(?:\.\d+)?)"
_月 = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]


def _開(x):
    return "--不要A1三十五樣板" not in sys.argv and f"--不要A1三十五{x}" not in sys.argv


def _ok(v, 過程):
    return {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}


_正規快取 = {}


def 正規(q):
    """數詞→阿拉伯數字（one-third／one quarter 這類分數詞不動）；去千分位逗號、$3,600.00 → $3600.00。
    12-04 X 第十七任（提速）：純函式、回 str → 同一題文只算一次（外池快照一次 41 萬次呼叫）。非 str 照舊走原式。"""
    if isinstance(q, str) and os.environ.get("A1三十五正規快取") != "0":     # 環境變數 A1三十五正規快取=0 關（兩臂量測用）
        s = _正規快取.get(q)
        if s is None:
            if len(_正規快取) > 20000:
                _正規快取.clear()
            s = _正規快取[q] = _正規0(q)
        return s
    return _正規0(q)


def _正規0(q):
    s = re.sub(r"\s+", " ", q.strip()).replace("’", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)

    def 複(m):
        t, u = m.group(1).lower(), m.group(2)
        return str(_十[t] + (_個[u.lower()] if u else 0))
    s = re.sub(rf"(?i)\b({'|'.join(_十)})(?:-({'|'.join(_個)}))?\b(?![- ]{_分母詞})", 複, s)
    # 「One day,」「at school one day」是時間片語不是數量（in／for／per one day 照常轉）
    s = re.sub(r"(?i)(?<!\bin )(?<!\bfor )(?<!\bper )(?<!\bof )(?<!\bthan )\bone day\b", lambda m: m.group(0)[0] + "\x00" + m.group(0)[1:], s)
    s = re.sub(rf"(?i)\b({'|'.join(list(_個) + list(_單))})\b(?![- ]{_分母詞}|-)", lambda m: str({**_個, **_單}[m.group(1).lower()]), s)
    return s.replace("\x00", "")


def _數(s):
    return re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.]*\d)", s)


def _F(x):
    return Fraction(x)


_K詞 = {"half": Fraction(1, 2), "a half": Fraction(1, 2), "one-half": Fraction(1, 2), "one half": Fraction(1, 2),
       "a third": Fraction(1, 3), "one-third": Fraction(1, 3), "one third": Fraction(1, 3), "two-thirds": Fraction(2, 3), "two thirds": Fraction(2, 3),
       "a quarter": Fraction(1, 4), "one-quarter": Fraction(1, 4), "one quarter": Fraction(1, 4), "one-fourth": Fraction(1, 4),
       "one fourth": Fraction(1, 4), "a fourth": Fraction(1, 4), "three-quarters": Fraction(3, 4), "three quarters": Fraction(3, 4),
       "three-fourths": Fraction(3, 4), "a fifth": Fraction(1, 5), "one-fifth": Fraction(1, 5),
       "twice": Fraction(2), "double": Fraction(2), "triple": Fraction(3), "thrice": Fraction(3)}
_KRX = r"(?:" + "|".join(sorted((re.escape(k) for k in _K詞), key=len, reverse=True)) + r"|\d+/\d+|\d+(?:\.\d+)? ?(?:%|percent)|\d+(?:\.\d+)? times)"


def _K(s):
    s = s.lower().strip()
    if s in _K詞:
        return _K詞[s]
    m = re.fullmatch(r"(\d+)/(\d+)", s)
    if m:
        return Fraction(int(m.group(1)), int(m.group(2)))
    m = re.fullmatch(r"(\d+(?:\.\d+)?) ?(?:%|percent)", s)
    if m:
        return Fraction(m.group(1)) / 100
    m = re.fullmatch(r"(\d+(?:\.\d+)?) times", s)
    if m:
        return Fraction(m.group(1))
    return None


def _K數(s):
    """倍數詞裡吃掉幾個數字"""
    return len(_數(s))


def _單數(w):
    w = w.lower()
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if re.search(r"(?:ches|shes|sses|xes)$", w):
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    return w


def _同(a, b):
    return _單數(a) == _單數(b)


def _句(s):
    return [x.strip() for x in re.split(r"(?<!\bMr\.)(?<!\bMrs\.)(?<!\bMs\.)(?<!\bDr\.)(?<=[.?!])\s+(?=[A-Z$\d(])", s) if x.strip()]


# ───────────────────── 單位換算 ─────────────────────
def 單位換算(q):
    if not _開("單位換算"):
        return None
    s = 正規(q)
    # 換算句要明說（If one ton is 2000 pounds／One foot equals 12 inches）；「the capacity of a tank is 32 gallons」是容量不是換算（外池 asdiv-0772 要進位）
    m = re.search(r"(?:\b[Ii]f |(?:^|[.?!] ))(?:1|[Oo]ne|[Aa]n?) ([a-z]+) (?:is|equals|is equal to) (\d+(?:\.\d+)?) ([a-z]+)\b", s)
    if not m or re.search(r"(?i)\bneed(?:ed|s)?\b", s):
        return None
    u1, n, u2 = m.group(1), _F(m.group(2)), m.group(3)
    if n == 0:
        return None
    餘 = s[:m.start()] + " " + s[m.end():]
    if len(_數(餘)) != 1:
        return None
    mm = re.search(r"(?<![\w.])(\d+(?:\.\d+)?) ([a-z]+)\b", 餘)
    if not mm:
        return None
    v, u = _F(mm.group(1)), mm.group(2)
    import 英文樣板_A1四十五 as A45          # A1 第四十五任：所求單位擷取改呼叫共用函式
    uq, _排, _ = A45.所求單位(s, 後=r"\b[^?]*\?$")
    if not uq:
        return None
    if _同(u, u2) and _同(uq, u1):
        r = v / n
    elif _同(u, u1) and _同(uq, u2):
        r = v * n
    else:
        return None
    return _ok(r, [f"短句：1 {u1} ＝ {n} {u2}", f"短句：量 ＝ {v} {u}", f"所求：換成 {uq}"])


# ───────────────────── 百分比否定 ─────────────────────
_不規則 = {"fell": "fall", "got": "get", "became": "become", "caught": "catch", "went": "go", "took": "take", "ate": "eat",
        "came": "come", "left": "leave", "won": "win", "ran": "run", "drank": "drink", "bought": "buy", "made": "make"}


def _原形(w):
    w = w.lower()
    if w in _不規則:
        return _不規則[w]
    if w.endswith("ied"):
        return w[:-3] + "y"
    if w.endswith("ed"):
        return w[:-2] if not w.endswith("eed") else w
    return w


def 百分比否定(q):
    if not _開("百分比否定"):
        return None
    s = 正規(q)
    m = re.search(r"(?i)\b(\d+(?:\.\d+)?) ?(?:%|percent) of (?:the )?([a-z ]+?) ([a-z]+ed|fell|got|became|caught|went|took|ate|came|left|won|ran|drank) ([a-z]+)\b", s)
    if not m:
        return None
    p = _F(m.group(1)) / 100
    X = m.group(2).split()[-1]
    動, 補 = _原形(m.group(3)), m.group(4).lower()
    mt = re.search(r"(?i)\bthere (?:were|are|was) (\d+(?:\.\d+)?) ([a-z]+)\b", s)
    if not mt or not _同(mt.group(2), X):
        return None
    mq = re.search(r"(?i)\bhow many(?: [a-z]+)*? (?:did not|didn't) ([a-z]+) ([a-z]+)\b[^?]*\?$", s)
    if not mq or mq.group(1).lower() != 動 or mq.group(2).lower() != 補:
        return None
    if len(_數(s)) != 2:
        return None
    T = _F(mt.group(1))
    v = T * (1 - p)
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X} 總數 T＝{T}", f"短句：{m.group(1)}% 的 {X} {m.group(3)} {補}（子集）", f"所求：did not {動} {補}＝補集＝T×(1−{p})"])


# ───────────────────── 連續子集 ─────────────────────
def 連續子集(q):
    if not _開("連續子集"):
        return None
    s = 正規(q)
    mt = re.search(r"(?i)\b(?:there (?:were|are)|(?:has|had)) (\d+) ([a-z]+)\b", s)
    if not mt:
        return None
    T, 前 = _F(mt.group(1)), mt.group(2)
    rx = rf"(?i)\b({_KRX}) of (?:the |these |those )?([a-z ]+?) (?:were|are|was|is) ([a-z0-9 ]+?)(?=[,.?]| and |, then)"
    鏈 = []
    for m in re.finditer(rx, s):
        k = _K(m.group(1))
        if k is None or k >= 1:
            return None
        ref = m.group(2).split()[-1]
        if not _同(ref, 前.split()[-1]):
            return None
        鏈.append((k, m.group(3), m))
        前 = m.group(3)
    if len(鏈) < 2:
        return None
    問 = _句(s)[-1]
    mq = re.search(r"(?i)\bhow many\b(.*)\?$", 問)
    if not mq or 前 not in mq.group(1):
        return None
    去 = s
    for k, cat, m in 鏈:
        去 = 去.replace(cat, " ")
    if len(_數(去)) != 1 + sum(_K數(m.group(1)) for _, _, m in 鏈):
        return None
    v = T
    for k, _, _ in 鏈:
        v *= k
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：總數＝{T}"] + [f"短句：{cat}＝{k}×上一層" for k, cat, _ in 鏈] + ["所求：最後一層"])


# ───────────────────── 連續剩下 ─────────────────────
_用 = r"(?:spends|spent|gives|gave|uses|used|donates|donated|loses|lost|eats|ate|pays|paid|sends|sent|saves|saved)"


def 連續剩下(q):
    if not _開("連續剩下"):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) < 3:
        return None
    問 = 句[-1]
    if not re.search(r"(?i)\bhow (?:much|many)\b.*\b(?:left|remain|remaining)\b.*\?$", 問):
        return None
    m0 = re.search(r"(?i)\b(?:earns|makes|gets|receives|saves) \$(\d+(?:\.\d+)?) (?:per|a|an|each|every) (week|month|day)\b", 句[0])
    if m0:
        mk = re.search(rf"(?i)\bfor (\d+) {m0.group(2)}s\b", s)
        if not mk:
            return None
        起 = _F(m0.group(1)) * _F(mk.group(1))
        起數 = 2
    else:
        m0 = re.search(r"(?i)\b(?:has|had|have|got|received|earned|saved) \$(\d+(?:\.\d+)?)\b", 句[0])
        if not m0:
            return None
        起, 起數 = _F(m0.group(1)), 1
    ops = []
    rx = rf"(?i)\b{_用} ({_KRX}) of (?:it|that|what is left|what was left|what remains|the remaining(?: amount| money)?|the rest|the remainder|his money|her money|the money)\b"
    for m in re.finditer(rx, s):
        k = _K(m.group(1))
        if k is None or k >= 1:
            return None
        ops.append((k, m))
    if len(ops) < 2:
        return None
    # 防：不准有沒吃到的分數詞
    全分 = re.findall(rf"(?i)\b{_KRX}\b", s)
    if len(全分) != len(ops):
        return None
    if len(_數(s)) != 起數 + sum(_K數(m.group(1)) for _, m in ops):
        return None
    v = 起
    步 = [f"短句：起始＝{起}"]
    for k, m in ops:
        v = v * (1 - k)
        步.append(f"短句：用掉 {k}，剩 {v}")
    return _ok(v, 步 + ["所求：剩下"])


# ───────────────────── 扣其餘 ─────────────────────
_時長 = {"half-hour": 30, "half hour": 30, "hour-long": 60, "one-hour": 60, "1-hour": 60, "hour": 60}


def 扣其餘(q):
    if not _開("扣其餘"):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) < 3 or not re.search(r"(?i)\bthe rest\b", s):
        return None
    問 = 句[-1]
    # (c) 清單型：The half-hour newscast includes N minutes of a, N minutes of b, … The rest is c. How many minutes of c …?
    mc = re.search(r"(?i)\bthe (half-hour|half hour|hour-long|one-hour|1-hour|(\d+)-minute) ([a-z]+) (?:includes|has|consists of|contains) (.+?)\. the rest (?:is|are) ([a-z ]+)\.", s)
    if mc:
        T = _F(mc.group(2)) if mc.group(2) else _F(_時長[mc.group(1).lower()])
        項 = re.findall(r"(?i)(\d+(?:\.\d+)?) minutes? of ([a-z ]+?)(?=,|$| and )", mc.group(4))
        if len(項) < 2:
            return None
        if len(_數(mc.group(4))) != len(項):
            return None
        rest = mc.group(5).split()[-1]
        if not re.search(rf"(?i)\bhow many minutes\b.*\b{rest[:6]}", 問):
            return None
        if len(_數(s)) != len(項) + (1 if mc.group(2) else 0):
            return None
        v = T - sum(_F(n) for n, _ in 項)
        if v < 0:
            return None
        return _ok(v, [f"短句：全長＝{T} 分"] + [f"短句：{x}＝{n}" for n, x in 項] + [f"所求：the rest（{rest}）＝全長−Σ"])
    r = _扣其餘名字(s, 句, 問)
    if r is not None:
        return r
    return _扣其餘顏色(s, 句, 問)


_名 = r"[A-Z][A-Za-z]+"


def _扣其餘名字(s, 句, 問):
    # (a) 名字型：N X were collected. A V N X. B V K as many X as A. C V the rest (of the X). How many X did C V?
    mT = re.fullmatch(r"(?i)(\d+) ([a-z]+) (?:were|was) [a-z]+\.", 句[0]) or \
        re.fullmatch(rf"{_名} (?:has|had) (\d+) ([a-z]+)\.", 句[0])
    if not mT:
        return None
    T, X = _F(mT.group(1)), mT.group(2)
    值 = {}
    rest = None
    k數 = 0
    m1n = 0
    for st in 句[1:-1]:
        m1 = re.fullmatch(rf"({_名}) [a-z]+(?: up)? (\d+) ([a-z]+)\.", st)
        m2 = re.fullmatch(rf"({_名}) [a-z]+(?: up)? ({_KRX}) as many (?:times as many )?(?:([a-z]+) )?as ({_名})\.", st)
        m3 = re.fullmatch(rf"({_名}) [a-z]+(?: up)? the rest(?: of the ([a-z]+))?\.", st)
        if m1 and _同(m1.group(3), X) and m1.group(1) not in 值:
            值[m1.group(1)] = _F(m1.group(2))
            m1n += 1
        elif m2 and (not m2.group(3) or _同(m2.group(3), X)) and m2.group(4) in 值 and _K(m2.group(2)) is not None and m2.group(1) not in 值:
            值[m2.group(1)] = 值[m2.group(4)] * _K(m2.group(2))
            k數 += _K數(m2.group(2))
        elif m3 and (not m3.group(2) or _同(m3.group(2), X)) and rest is None:
            rest = m3.group(1)
        else:
            return None
    if rest is None or not 值 or rest in 值:
        return None
    mq = re.fullmatch(rf"How many ([a-z]+) did {rest} [a-z]+(?: up)?\?", 問)
    if not mq or not _同(mq.group(1), X):
        return None
    if len(_數(s)) != 1 + m1n + k數:
        return None
    v = T - sum(值.values())
    if v < 0 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：總數＝{T} {X}"] + [f"短句：{k}＝{x}" for k, x in 值.items()] + [f"所求：{rest}＝the rest＝總−Σ"])


def _扣其餘顏色(s, 句, 問):
    # (b) 顏色型：S has T X. There are K times as many A X as B (while|and) the rest are C. If there are N B X, how many C X are there?
    mT = re.fullmatch(r"(?i)(?:[A-Z][a-z]+) (?:has|had|have) (\d+) ([a-z]+)\.", 句[0])
    if not mT or len(句) != 3:
        return None
    T, X = _F(mT.group(1)), mT.group(2)
    m2 = re.fullmatch(rf"There (?:are|were) ({_KRX}) as many ([a-z]+) {X} as ([a-z]+),? (?:while|and) the rest (?:are|were) ([a-z]+)\.", 句[1])
    if not m2:
        return None
    k = _K(m2.group(1))
    A, B, C = m2.group(2), m2.group(3), m2.group(4)
    mq = re.fullmatch(rf"If there (?:are|were) (\d+) {B} {X}, how many {C} {X} (?:are|were) there\?", 問)
    if not mq or k is None:
        return None
    if len(_數(s)) != 2 + _K數(m2.group(1)):
        return None
    b = _F(mq.group(1))
    v = T - b - k * b
    if v < 0 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X} 總數＝{T}", f"短句：{B}＝{b}", f"短句：{A}＝{k}×{B}＝{k * b}", f"所求：{C}＝the rest＝{T}−{b}−{k * b}"])


# ───────────────────── 倍加反推 ─────────────────────
_停 = {"the", "a", "an", "of", "at", "in", "that", "there", "are", "is", "has", "have", "had", "if", "how", "many", "much", "she",
      "he", "they", "number", "amount", "did", "does", "do", "buy", "bought", "were", "was", "than", "more", "fewer", "less", "times"}


def _詞(t):
    return {_單數(w) for w in re.findall(r"[A-Za-z]+", t) if w.lower() not in _停}


def 倍加反推(q):
    if not _開("倍加反推"):
        return None
    s = 正規(q)
    句 = _句(s)
    if not 2 <= len(句) <= 4:
        return None
    m = None
    for i, st in enumerate(句[:-1]):
        m = re.search(rf"(?i)\b(\d+(?:\.\d+)?) (more|fewer|less) ([a-z ]*?)\bthan ({_KRX}) (?:the (?:number|amount) of )?([a-z ]+?)(?: that [a-z]+ [a-z]+)?(?=[.,])", st)
        if m:
            break
    if not m:
        return None
    k = _K(m.group(4))
    if k is None or k <= 0:
        return None
    n = _F(m.group(1)) * (1 if m.group(2).lower() == "more" else -1)
    A詞 = _詞(st[:m.start()] + " " + m.group(3))
    B詞 = _詞(m.group(5))
    A, B = A詞 - B詞, B詞 - A詞
    if not A or not B:
        return None
    # 已知句：最後一句的 If 子句，或中間另一句
    問 = 句[-1]
    mm = re.fullmatch(r"(?i)if (.+?),? (how many .+\?)", 問)
    if mm:
        已, 問子 = mm.group(1), mm.group(2)
        if any(_數(x) for j, x in enumerate(句[:-1]) if j != i):
            return None
    else:
        其 = [x for j, x in enumerate(句[:-1]) if j != i and _數(x)]
        if len(其) != 1:
            return None
        已, 問子 = 其[0], 問
    mv = _數(已)
    if len(mv) != 1:
        return None
    M = _F(mv[0])
    已詞, 問詞 = _詞(已), _詞(問子)
    if not re.match(r"(?i)how many\b", 問子) or _數(問子):
        return None
    if (已詞 & B) and not (已詞 & A) and (問詞 & A) and not (問詞 & B):
        v, 向 = k * M + n, "順推"
    elif (已詞 & A) and not (已詞 & B) and (問詞 & B) and not (問詞 & A):
        v, 向 = (M - n) / k, "反推"
    else:
        return None
    if len(_數(s)) != 2 + _K數(m.group(4)):
        return None
    if v <= 0 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：A＝{k}×B{'+' if n > 0 else '−'}{abs(n)}（A＝{'/'.join(sorted(A))}，B＝{'/'.join(sorted(B))}）",
                   f"短句：已知 {'B' if 向 == '順推' else 'A'}＝{M}", f"所求：{向}"])


# ───────────────────── 倍數合計 ─────────────────────
def 倍數合計(q):
    if not _開("倍數合計"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\bhas an? ([a-z]+)-([a-z]+) population ({_KRX}) its ([a-z]+)-\2 population\b", s)
    if not m:
        return None
    k = _K(m.group(3))
    if k is None:
        return None
    mt = re.search(r"(?i)\b(?:there are|there were|has) (\d+) ([a-z]+) in total\b|\ba total of (\d+) ([a-z]+)\b", s)
    if not mt:
        return None
    T = _F(mt.group(1) or mt.group(3))
    U = mt.group(2) or mt.group(4)
    if not _同(U, m.group(2)):
        return None
    A, B = m.group(1), m.group(4)
    mq = re.search(rf"(?i)\bhow many ({A}|{B})[- ]{m.group(2)}", s)
    if not mq:
        return None
    if len(_數(s)) != 1 + _K數(m.group(3)):
        return None
    b = T / (k + 1)
    v = b if mq.group(1).lower() == B.lower() else T - b
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{A}＝{k}×{B}", f"短句：{A}＋{B}＝{T}", f"等式：{B}＝{T}÷({k}+1)", f"所求：{mq.group(1)}"])


# ───────────────────── 速率流入 ─────────────────────
def 速率流入(q):
    if not _開("速率流入"):
        return None
    s = 正規(q)
    m0 = re.search(r"(?i)\b(?:has|had|contains|contained|holds) (\d+(?:\.\d+)?) ([A-Za-z]+) of ([a-z]+)\b", s)
    if not m0:
        return None
    m = re.search(r"(?i)\b([a-z]+) (flows|flowed|pours|poured|drains|drained|leaks|leaked) (into|out of) (?:the|his|her|a) [a-z]+ at (?:a rate of )?(\d+(?:\.\d+)?) ([A-Za-z]+)(?:/| per )(min|minute|hour|hr|h)\b for (\d+(?:\.\d+)?) (minutes|hours)\b", s)
    if not m:
        return None
    if m.group(5).lower() != m0.group(2).lower() or not (_同(m.group(1), m0.group(3)) or m0.group(3).lower().endswith(m.group(1).lower())):
        return None
    if {"min": "minutes", "minute": "minutes", "hour": "hours", "hr": "hours", "h": "hours"}[m.group(6).lower()] != m.group(8).lower():
        return None
    進 = m.group(3).lower() == "into"
    if 進 and m.group(2).lower().startswith(("drain", "leak")):
        return None
    問 = _句(s)[-1]
    if not re.search(r"(?i)\bhow much\b.*\bat the end\b", 問) or _數(問):
        return None
    if len(_數(s)) != 3:
        return None
    a, r, t = _F(m0.group(1)), _F(m.group(4)), _F(m.group(7))
    v = a + r * t if 進 else a - r * t
    if v < 0:
        return None
    return _ok(v, [f"短句：起始＝{a}", f"短句：每{m.group(6)} {'流入' if 進 else '流出'} {r}，共 {t} {m.group(8)}", f"所求：期末＝{a}{'+' if 進 else '−'}{r}×{t}"])


# ───────────────────── 倍速工時 ─────────────────────
def 倍速工時(q):
    if not _開("倍速工時"):
        return None
    s = 正規(q)
    m = re.search(rf"\b([A-Z][a-z]+) (?:makes|earns) ({_KRX}) (?:more money|more|as much money|as much) per hour (?:than|as) ([A-Z][a-z]+)\b", s)
    if not m:
        return None
    k = _K(m.group(2))
    A, B = m.group(1), m.group(3)
    mb = re.search(rf"\b{B} (?:earns|makes|is paid|gets) \$(\d+(?:\.\d+)?) (?:per|an|a) hour\b", s)
    mh = re.search(rf"(?i)\bhow much (?:money )?(?:does|will|did) {A} (?:earn|make) (?:for|in) an? (\d+(?:\.\d+)?)-hour (?:work)?day\?$", s) or \
        re.search(rf"(?i)\bhow much (?:money )?(?:does|will|did) {A} (?:earn|make) in (\d+(?:\.\d+)?) hours\?$", s)
    if not mb or not mh or k is None:
        return None
    if len(_數(s)) != 2 + _K數(m.group(2)):
        return None
    w, h = _F(mb.group(1)), _F(mh.group(1))
    return _ok(k * w * h, [f"短句：{B} 時薪＝{w}", f"短句：{A} 時薪＝{k}×{w}", f"所求：{A} {h} 小時＝{k * w}×{h}"])


# ───────────────────── 每時賺 ─────────────────────
def 每時賺(q):
    if not _開("每時賺"):
        return None
    s = 正規(q)
    m = re.search(r"\bIt takes ([A-Z][a-z]+) (\d+(?:\.\d+)?) hours? to [a-z]+ (1|a|an|one) ([a-z]+(?: [a-z]+)?)\.", s)
    if not m:
        return None
    S, h, X = m.group(1), _F(m.group(2)), m.group(4).split()[-1]
    me = re.search(rf"\b(?:{S}|[Hh]e|[Ss]he) (?:will )?(?:earn|earns|make|makes|get|gets|be paid|is paid) \$(\d+(?:\.\d+)?) for (?:these|the|those|all) (\d+) ([a-z]+)\b", s)
    if not me or not _同(me.group(3), X):
        return None
    if not re.search(rf"(?i)\bhow much (?:money )?(?:does|will|did) {S} (?:make|earn|get) per hour\?$", s):
        return None
    n = me.group(2)
    其他 = [x for x in _數(s) if x not in (m.group(2), me.group(1), n, m.group(3))]
    if _數(s).count("1") > (1 if m.group(3) == "1" else 0) + (1 if "1" in (m.group(2), me.group(1), n) else 0):
        return None
    if 其他 or _數(s).count(m.group(2)) != 1:
        return None
    v = _F(me.group(1)) / (h * _F(n))
    return _ok(v, [f"短句：每件 {h} 小時", f"短句：{n} 件共 ${me.group(1)}", f"所求：每小時＝{me.group(1)}÷({h}×{n})"])


# ───────────────────── 往返 ─────────────────────
def 往返(q):
    if not _開("往返"):
        return None
    s = 正規(q)
    m = re.search(r"(?i)\b(?:each )?(?:made|makes|make|took|takes|take|did|does) (\d+) round[- ]trips\b", s)
    md = re.search(r"(?i)\b(\d+(?:\.\d+)?) (miles|kilometers|km|meters|feet|yards) (?:away )?from\b", s)
    if not m or not md:
        return None
    if not re.search(r"(?i)\bwhat is the total distance\b|\bhow (?:many (?:miles|kilometers|meters|feet|yards)|far)\b", _句(s)[-1]):
        return None
    人 = Fraction(1)
    mp = re.match(r"(?i)(\d+) ([a-z]+)(?: [a-z]+)* each\b", s)
    數 = 2
    if mp and "each" in s[:m.end()].lower():
        人 = _F(mp.group(1))
        數 = 3
    elif re.search(r"(?i)\beach\b|\bthey\b|\bboth\b", s):
        return None
    if len(_數(s)) != 數:
        return None
    k, d = _F(m.group(1)), _F(md.group(1))
    v = 人 * k * 2 * d
    return _ok(v, [f"短句：單程＝{d} {md.group(2)}，一趟來回＝2×{d}", f"短句：每位 {k} 趟，{人} 位", f"所求：總距離＝{人}×{k}×2×{d}"])


# ───────────────────── 反向距離 ─────────────────────
def 反向距離(q):
    if not _開("反向距離"):
        return None
    s = 正規(q)
    if not re.search(r"(?i)\bin opposite directions\b", s):
        return None
    rs = re.findall(r"(?i)\b(?:runs|walks|drives|rides|bikes|swims|travels|goes|moves) at (?:a speed of )?(\d+(?:\.\d+)?) (miles|kilometers|km|meters) (?:per|an|a) hour\b", s)
    if len(rs) != 2 or rs[0][1] != rs[1][1]:
        return None
    mt = re.search(r"(?i)\bwhat is the distance between them after (\d+(?:\.\d+)?|an|one) hours?\?$", s)
    if not mt:
        return None
    t = Fraction(1) if mt.group(1).lower() in ("an", "one") else _F(mt.group(1))
    if len(_數(s)) != 2 + (0 if mt.group(1).lower() in ("an", "one") else 1):
        return None
    v = (_F(rs[0][0]) + _F(rs[1][0])) * t
    return _ok(v, [f"短句：反方向，距離每小時增加 {rs[0][0]}+{rs[1][0]}", f"所求：{t} 小時後＝({rs[0][0]}+{rs[1][0]})×{t}"])


# ───────────────────── 速率變慢 ─────────────────────
def 速率變慢(q):
    if not _開("速率變慢"):
        return None
    s = 正規(q)
    m = re.search(r"(?i)\bcan [a-z]+ (\d+(?:\.\d+)?) ([a-z]+) (?:per|a|each) minute\b", s)
    if not m:
        return None
    U = m.group(2)
    m2 = re.search(rf"(?i)\bspeed is now (\d+(?:\.\d+)?) {U} (less|fewer|more) per minute\b", s)
    m3 = re.search(rf"(?i)\bwith (\d+(?:\.\d+)?) {U}, how many minutes will it take\b[^?]*\?$", s)
    if not m2 or not m3:
        return None
    if len(_數(s)) != 3:
        return None
    r = _F(m.group(1)) + (_F(m2.group(1)) if m2.group(2).lower() == "more" else -_F(m2.group(1)))
    if r <= 0:
        return None
    v = _F(m3.group(1)) / r
    return _ok(v, [f"短句：原速 {m.group(1)} {U}/分", f"短句：現速＝{r}", f"所求：{m3.group(1)}÷{r}"])


# ───────────────────── 平分 ─────────────────────
def 平分(q):
    if not _開("平分"):
        return None
    s = 正規(q)
    m = re.search(r"(?i)\b(?:bought|has|had|got|inherited|owns) (\d+(?:\.\d+)?) ([a-z ]+?) and (?:needs|wants|has|decides) to (?:divide|split|share) it (?:equally|evenly) with (?:his|her|their) (\d+) (siblings|brothers|sisters|friends|cousins|children|kids)\.", s)
    if m:
        mq = re.search(r"(?i)\bhow much\b[^?]*\bwill [A-Z]?[a-z]+ have\b[^?]*\?$", s)
        if not mq or len(_數(s)) != 2:
            return None
        v = _F(m.group(1)) / (_F(m.group(3)) + 1)
        return _ok(v, [f"短句：總量＝{m.group(1)}", f"短句：和 {m.group(3)} 位{m.group(4)}平分＝{m.group(3)}+1 份", "所求：自己一份"])
    m = re.search(r"(?i)\bcosts \$(\d+(?:\.\d+)?) (?:a|per|each) month\. If (?:you're|you are|he's|he is|she's|she is) (?:evenly|equally) splitting the cost with (?:your|his|her) friend, how much (?:do you|does he|does she) pay in total after the first year\b[^?]*\?$", s)
    if m and len(_數(s)) == 1:
        v = _F(m.group(1)) * 12 / 2
        return _ok(v, [f"短句：每月 {m.group(1)}", "常識：一年 12 個月", "短句：兩人平分", f"所求：{m.group(1)}×12÷2"])
    return None


# ───────────────────── 成對 ─────────────────────
def 成對(q):
    if not _開("成對"):
        return None
    s = 正規(q)
    m = re.search(r"(?i)\bthere were (\d+) ([a-z]+) who attended\. If (\d+) \2 attended (?:on their own|alone|by themselves|solo), how many (couples|pairs) (?:came|attended)\b[^?]*\?$", s)
    if not m or len(_數(s)) != 2:
        return None
    v = (_F(m.group(1)) - _F(m.group(3))) / 2
    if v.denominator != 1 or v < 0:
        return None
    return _ok(v, [f"短句：出席 {m.group(1)}", f"短句：單獨 {m.group(3)}", "常識：一對＝2 人", f"所求：({m.group(1)}−{m.group(3)})÷2"])


# ───────────────────── 勝率 ─────────────────────
def 勝率(q):
    if not _開("勝率"):
        return None
    s = 正規(q)
    m = re.search(r"\b([A-Z][a-z]+) has (won|lost) (\d+) ([a-z]+) and (?:his|her) ([a-z]+) has \2 (\d+)(?: \4)?\.", s)
    if not m:
        return None
    mq = re.search(rf"(?i)\bwhat percent(?:age)? of (?:the )?{m.group(4)} has {m.group(1)} {m.group(2)}\?$", s)
    if not mq or len(_數(s)) != 2:
        return None
    a, b = _F(m.group(3)), _F(m.group(6))
    if a + b == 0:
        return None
    v = a / (a + b) * 100
    return _ok(v, [f"短句：{m.group(1)} {a}、{m.group(5)} {b}", f"所求：{a}÷({a}+{b})×100"])


# ───────────────────── 分期省 ─────────────────────
def 分期省(q):
    if not _開("分期省"):
        return None
    s = 正規(q)
    m = re.search(r"(?i)\bfor \$(\d+(?:\.\d+)?) cash or \$(\d+(?:\.\d+)?) down(?: payment)? and \$(\d+(?:\.\d+)?) (?:a|per|each) month for (\d+) months\.", s)
    if not m or not re.search(r"(?i)\bhow much (?:can|could|will|would) (?:he|she|they|[A-Z][a-z]+) save by paying (?:in )?cash\?$", s):
        return None
    if len(_數(s)) != 4:
        return None
    c, d, p, k = (_F(x) for x in m.groups())
    v = d + p * k - c
    return _ok(v, [f"短句：分期＝{d}+{p}×{k}", f"短句：現金＝{c}", "所求：分期−現金"])


# ───────────────────── 每期倍增 ─────────────────────
def 每期倍增(q):
    if not _開("每期倍增"):
        return None
    s = 正規(q)
    m = re.search(r"(?i)\b(?:has to |must |will )?(?:save|saves|saved) (twice|double|triple|thrice) the amount (?:she|he|they) saved (?:from|in) the previous month\b", s)
    if not m:
        return None
    m0 = re.search(r"(?i)\bIn (" + "|".join(_月) + r"),? (?:she|he|they|[A-Z][a-z]+) saved \$(\d+(?:\.\d+)?)\.", s)
    mq = re.search(r"(?i)\bhow much (?:is|will|does) (?:she|he|they|[A-Z][a-z]+) (?:going to )?save in (" + "|".join(_月) + r")\?$", s)
    if not m0 or not mq or len(_數(s)) != 1:
        return None
    d = _月.index(mq.group(1).lower()) - _月.index(m0.group(1).lower())
    if d <= 0:
        return None
    k = _K詞[m.group(1).lower()]
    v = _F(m0.group(2)) * k ** d
    return _ok(v, [f"短句：{m0.group(1)} 存 {m0.group(2)}", f"短句：每月是上月的 {k} 倍", f"所求：{mq.group(1)}＝{m0.group(2)}×{k}^{d}"])


# ───────────────────── 存減用 ─────────────────────
def 存減用(q):
    if not _開("存減用"):
        return None
    s = 正規(q)
    m1 = re.search(r"(?i)\b(?:buy|buys|bought|give|gives|gave|get|gets|got) (?:her|him|them)? ?(\d+) ([a-z ]+?) (?:a|per|each|every) (week|day|month)\b", s)
    if not m1:
        return None
    X, P = m1.group(2), m1.group(3)
    m2 = re.search(rf"(?i)\b(?:eat|eats|ate|use|uses|used) (\d+) ([a-z ]+?) every (\d+) {P}s, saving the rest\b", s)
    mw = re.search(rf"(?i)\bafter (\d+) {P}s, how many ([a-z ]+?) did [A-Z][a-z]+ have saved\?$", s)
    if not m2 or not mw:
        return None
    if not (_同(m2.group(2).split()[-1], X.split()[-1]) and _同(mw.group(2).split()[-1], X.split()[-1])):
        return None
    if len(_數(s)) != 4:
        return None
    n, e, k, w = (_F(x) for x in (m1.group(1), m2.group(1), m2.group(3), mw.group(1)))
    if (w / k).denominator != 1:
        return None
    v = n * w - e * (w / k)
    if v < 0:
        return None
    return _ok(v, [f"短句：每{P} 進 {n}", f"短句：每 {k} {P} 用 {e}", f"所求：{w} {P} 後＝{n}×{w}−{e}×{w}÷{k}"])


# ───────────────────── 折扣單價 ─────────────────────
def 折扣單價(q):
    if not _開("折扣單價"):
        return None
    s = 正規(q)
    m = re.search(r"(?i)\bfor \$(\d+(?:\.\d+)?) (?:per|a|each) ([a-z]+)\.", s)
    md = re.search(r"(?i)\b(?:get|gets|got|receive|receives) an? (\d+(?:\.\d+)?) ?(?:%|percent) discount on (?:each|every) ([a-z]+)\b", s)
    mq = re.search(r"(?i)\bhow much would (?:she|he|they|[A-Z][a-z]+) pay for (\d+(?:\.\d+)?) ([a-z]+)\b[^?]*\?$", s)
    if not m or not md or not mq:
        return None
    if not (_同(m.group(2), md.group(2)) and _同(m.group(2), mq.group(2))):
        return None
    if len(_數(s)) != 3:
        return None
    p, d, n = _F(m.group(1)), _F(md.group(1)) / 100, _F(mq.group(1))
    v = p * (1 - d) * n
    return _ok(v, [f"短句：單價 {p}", f"短句：每{m.group(2)} 打 {1 - d} 折後 {p * (1 - d)}", f"所求：×{n}"])


# ───────────────────── 固定加面積 ─────────────────────
def 固定加面積(q):
    if not _開("固定加面積"):
        return None
    s = 正規(q)
    m0 = re.search(r"(?i)\bIt costs? \$(\d+(?:\.\d+)?) to remove the ([a-z]+)\.", s)
    mp = re.search(r"(?i)\bThe new ([a-z]+) costs \$(\d+(?:\.\d+)?) per square (foot|meter|yard)\b", s)
    ma = re.search(r"(?i)\b(?:room|kitchen|floor|yard|area) is (\d+(?:\.\d+)?) ?(?:\*|x|by) ?(\d+(?:\.\d+)?) (feet|meters|yards)\b", s)
    mq = re.search(r"(?i)\bhow much did it cost to replace the ([a-z]+)\?$", s)
    if not (m0 and mp and ma and mq):
        return None
    if not (m0.group(2) == mp.group(1) == mq.group(1)):
        return None
    if {"foot": "feet", "meter": "meters", "yard": "yards"}[mp.group(3).lower()] != ma.group(3).lower():
        return None
    if len(_數(s)) != 4:
        return None
    a, p, l, w = _F(m0.group(1)), _F(mp.group(2)), _F(ma.group(1)), _F(ma.group(2))
    v = a + p * l * w
    return _ok(v, [f"短句：拆除 {a}", f"短句：面積＝{l}×{w}，單價 {p}", f"所求：{a}+{p}×{l}×{w}"])


# ───────────────────── 分給買 ─────────────────────
def 分給買(q):
    if not _開("分給買"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\bgave ({_KRX}) of (?:his|her) ([a-z ]+?) to an? [a-z ]*?friend\b", s)
    mc = re.search(r"(?i)\b([a-z]+) cost (\d+(?:\.\d+)?) cents (?:apiece|each)\b", s)
    if not m or not mc:
        return None
    X = m.group(2)
    ma = re.search(rf"(?i)\b{X} is \$(\d+(?:\.\d+)?)\b", s)
    mq = re.search(rf"(?i)\bhow many ([a-z]+) can (?:his|her) friend (?:purchase|buy)\b[^?]*\?$", s)
    if not ma or not mq or not _同(mq.group(1), mc.group(1)):
        return None
    k = _K(m.group(1))
    if k is None or k >= 1:
        return None
    if len(_數(s)) != 2 + _K數(m.group(1)):
        return None
    v = _F(ma.group(1)) * 100 * k / _F(mc.group(2))
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X}＝${ma.group(1)}", f"短句：給朋友 {k}", f"所求：{k}×{ma.group(1)}×100÷{mc.group(2)}"])


# ───────────────────── 主 agent :47 四題 ─────────────────────
def _常():
    路 = __import__("os").path.dirname(__file__)
    sys.path[:] = [路, *(p for p in sys.path if p != 路)]
    from 常識 import 常識預設 as D
    from 常識 import 集合 as S
    return D, S


def 和差(q):
    """總量 T 個 X ＋ got N more A than B（A、B ⊂ X，查 集合.屬於）＋ how many A／B → A＝(T+N)/2、B＝(T−N)/2。（5099）"""
    if not _開("和差"):
        return None
    s = 正規(q)
    mt = re.search(r"(?i)\b(?:received|got|has|have|had|took in|adopted|bought|collected)(?: their| its| his| her)?(?: first)? (\d+) ([a-z]+)\.", s)
    mr = re.search(r"(?i)\b(?:got|have|has|had|received|took in|adopted|bought|collected) (\d+) (more|fewer) ([a-z]+) than ([a-z]+)\.", s)
    mq = re.search(r"(?i)\bhow many ([a-z]+) did (?:they|he|she|it|[A-Z][a-z]+) [a-z]+(?: in)?\?$", s)
    if not (mt and mr and mq) or len(_數(s)) != 2:
        return None
    D, S = _常()
    X, A, B = _單數(mt.group(2)), _單數(mr.group(3)), _單數(mr.group(4))
    if A == B or not all((S.屬於(y, X) or {}).get("值") == 1 for y in (A, B)):
        return None
    T, n = _F(mt.group(1)), _F(mr.group(1)) * (1 if mr.group(2).lower() == "more" else -1)
    Q = _單數(mq.group(1))
    if Q == A:
        v = (T + n) / 2
    elif Q == B:
        v = (T - n) / 2
    else:
        return None
    if v < 0 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：{A}＋{B}＝{T}（{A}、{B} ⊂ {X}，集合.屬於）", f"短句：{A}＝{B}{'+' if n > 0 else '−'}{abs(n)}", f"所求：{Q}"])


def 每件利潤(q):
    """spend $c on Y for each X（可多項）＋ sell the X for $p each ＋ sell N X ＋ profit → (p−Σc)×N（常識預設.關係('利潤')）。（715）"""
    if not _開("每件利潤"):
        return None
    s = 正規(q)
    D, _ = _常()
    rel = D.關係("利潤") or {}
    詞 = rel.get("利潤詞") or []
    if not 詞 or not re.search(r"(?i)\bhow much (?:" + "|".join(map(re.escape, 詞)) + r") (?:will|do|did|does|would) (?:you|he|she|they|[A-Z][a-z]+) (?:make|earn|get)\?$", s):
        return None
    ms = re.search(r"(?i)\b(?:spend|spends|spent|pay|pays|paid) ((?:\$\d+(?:\.\d+)? on (?:the )?[a-z ]+? for each [a-z]+(?:,? and )?)+)\.", s)
    if not ms:
        return None
    成 = re.findall(r"\$(\d+(?:\.\d+)?) on (?:the )?[a-z ]+? for each ([a-z]+)", ms.group(1))
    if not 成 or len({_單數(x) for _, x in 成}) != 1:
        return None
    X = _單數(成[0][1])
    mp = re.search(r"(?i)\bsells? (?:the |each )?([a-z]+) for \$(\d+(?:\.\d+)?)(?: each| apiece)?\.", s)
    mn = re.search(r"(?i)\bif (?:you|he|she|they|[A-Z][a-z]+) sells? (\d+) ([a-z]+),", s)
    if not mp or not mn or _單數(mp.group(1)) != X or _單數(mn.group(2)) != X:
        return None
    if len(_數(s)) != len(成) + 2:
        return None
    c = sum(_F(a) for a, _ in 成)
    p, n = _F(mp.group(2)), _F(mn.group(1))
    v = (p - c) * n
    return _ok(v, [f"短句：每件成本＝{'+'.join(a for a, _ in 成)}＝{c}", f"短句：售價 {p}", f"關係：{rel['式']['每件利潤']}＝{p - c}（常識預設 利潤）",
                   f"所求：{rel['式']['總利潤']}＝{p - c}×{n}"])


def 隔期加薪(q):
    """works H hours every other day ＋ a P% raise from his former $W an hour ＋ in a D day month → (D÷週期)×H×W×(1+P)。（2798）"""
    if not _開("隔期加薪"):
        return None
    s = 正規(q)
    D, _ = _常()
    週 = ((D.關係("週期") or {}).get("週期詞")) or {}
    mw = re.search(r"(?i)\bworks (\d+(?:\.\d+)?) hours (every (?:day|other day|second day|third day|fourth day))\.", s)
    mr = re.search(r"(?i)\bgets an? (\d+(?:\.\d+)?) ?(?:%|percent) raise from (?:his|her|their) (?:former|old|previous) \$(\d+(?:\.\d+)?) (?:an|per|a) hour(?: job)?\.", s)
    mq = re.search(r"(?i)\bhow much does (?:he|she|[A-Z][a-z]+) make in an? (\d+)[- ]day month\?$", s)
    if not (mw and mr and mq) or len(_數(s)) != 4:
        return None
    k = 週.get(mw.group(2).lower())
    if not k:
        return None
    天 = _F(mq.group(1))
    if (天 / k).denominator != 1:
        return None
    新 = _F(mr.group(2)) * (1 + _F(mr.group(1)) / 100)
    v = 天 / k * _F(mw.group(1)) * 新
    return _ok(v, [f"短句：週期 {k} 天、每期工作 {mw.group(1)} 小時（常識預設 週期）", f"短句：新時薪＝{mr.group(2)}×(1+{mr.group(1)}%)＝{新}（加薪基準＝former）",
                   f"模擬：{天} 天內 {天 / k} 期", f"所求：{天 / k}×{mw.group(1)}×{新}"])


_序數 = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5}


def 各件百分比(q):
    """has N X ＋ The first X is P1% A … ＋ The second X is P2% A … ＋ If they each produce M Y ＋ how many A Y → Σ M×Pi。（4073）
    each＝對集合 they（N 個 X）的全稱事件：每個 X 各產 M。"""
    if not _開("各件百分比"):
        return None
    s = 正規(q)
    mh = re.search(r"(?i)\bhas (\d+) ([a-z ]+?) and\b|\bhas (\d+) ([a-z ]+?)\.", s)
    if not mh:
        return None
    n = int(mh.group(1) or mh.group(3))
    X = (mh.group(2) or mh.group(4)).split()[-1]
    各 = re.findall(rf"(?i)\bThe (first|second|third|fourth|fifth) {_單數(X)} is (\d+(?:\.\d+)?)% ([a-z]+) and (\d+(?:\.\d+)?)% ([a-z]+)\.", s)
    if len(各) != n or sorted(_序數[o.lower()] for o, *_ in 各) != list(range(1, n + 1)):
        return None
    me = re.search(r"(?i)\bIf they each produce (\d+) ([a-z]+), how many ([a-z]+) ([a-z]+) does (?:he|she|they|[A-Z][a-z]+) get\?$", s)
    if not me or not _同(me.group(2), me.group(4)):
        return None
    # A1 第四十五任【改動】族內綁物（綁定掃描 換物：three pebbles trees … each produce 40 pears → 舊答 10）：
    # has N 「修飾語 X」的修飾語＝產出的物（pear trees → pears）；修飾語換成別的物 → 拒。A1四十五=0 → 舊版
    修 = (mh.group(2) or mh.group(4)).split()
    if len(修) >= 2 and __import__("os").environ.get("A1四十五") != "0" and not _同(修[-2], me.group(2)):
        return None
    A = me.group(3).lower()
    if len(_數(s)) != 1 + 2 * n + 1:
        return None
    M = _F(me.group(1))
    v = Fraction(0)
    步 = []
    for o, p1, a1, p2, a2 in 各:
        if _F(p1) + _F(p2) != 100:
            return None
        p = _F(p1) if a1.lower() == A else _F(p2) if a2.lower() == A else None
        if p is None:
            return None
        v += M * p / 100
        步.append(f"短句：{o} {_單數(X)}：{M}×{p}%＝{M * p / 100}")
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：they＝{n} 個 {X}，each 各產 {M}"] + 步 + [f"所求：Σ {A}"])


# ───────────────────── 抽樣 20 題：剩下類（最多）＋利潤＋總價＋合計 ─────────────────────
def 預算剩下(q):
    """起始錢（has an $B budget／If he has $B／earns $B a year）＋ 依序花掉（$N on X、that costs $N、N U of X that cost $P per U、
    pay P% of this amount in taxes）＋ how much is left／change → B−Σ。（2418、5427、332）"""
    if not _開("預算剩下"):
        return None
    s = 正規(q)
    問 = _句(s)[-1]
    if not re.search(r"(?i)\bhow much (?:money )?(?:is left|will (?:she|he|they) have left|does (?:she|he|they) have left|change (?:was|is|did|will) (?:he|she|they)? ?(?:given|get|receive)|change)\b", 問):
        return None
    mb = re.search(r"(?i)\bhas an? \$(\d+(?:\.\d+)?) budget\b", s) or re.search(r"(?i)\bif (?:he|she|they|[A-Z][a-z]+) (?:has|had) \$(\d+(?:\.\d+)?),", s) or \
        re.search(r"(?i)\bearns \$(\d+(?:\.\d+)?) a year\b", s)
    if not mb:
        return None
    B = _F(mb.group(1))
    去 = s[:mb.start()] + " " + s[mb.end():]
    花 = []
    rx單 = r"(?i)\b(\d+(?:\.\d+)?) ([a-z]+) of [a-z]+ that costs? \$(\d+(?:\.\d+)?) per ([a-z]+)\b"
    for m in re.finditer(rx單, 去):
        if not _同(m.group(2), m.group(4)):
            return None
        花.append(_F(m.group(1)) * _F(m.group(3)))
    去 = re.sub(rx單, " ", 去)
    for m in re.finditer(r"(?i)\b(?:1|a|an|one) [a-z ]+? that costs? \$(\d+(?:\.\d+)?)\b", 去):
        花.append(_F(m.group(1)))
    去 = re.sub(r"(?i)\b(?:1|a|an|one) [a-z ]+? that costs? \$(\d+(?:\.\d+)?)\b", " ", 去)
    mspend = re.search(r"(?i)\bspends? ((?:\$\d+(?:\.\d+)? on [a-z]+(?:,? and |, )?)+)", 去)
    if mspend:
        for m in re.finditer(r"\$(\d+(?:\.\d+)?) on [a-z]+", mspend.group(1)):
            花.append(_F(m.group(1)))
        去 = 去.replace(mspend.group(1), " ")
    mt = re.search(r"(?i)\bpay (\d+(?:\.\d+)?)% of this amount in taxes\b", 去)
    if mt:
        花.append(B * _F(mt.group(1)) / 100)
        去 = 去.replace(mt.group(0), " ")
    if not 花 or _數(去):
        return None
    v = B - sum(花)
    if v < 0:
        return None
    return _ok(v, [f"短句：起始＝{B}"] + [f"短句：花 {x}" for x in 花] + [f"所求：剩下＝{B}−Σ＝{v}"])


def 比例其餘(q):
    """Out of the N X, F1 are A while／and F2 are B. The rest are C. How many C → N×(1−F1−F2)。（1192）"""
    if not _開("比例其餘"):
        return None
    s = 正規(q)
    m = re.fullmatch(rf"(?i)Out of the (\d+) ([a-z]+) who [a-z ]+?, ({_KRX}) (?:are|were) ([a-z]+),? (?:while|and) ({_KRX}) (?:are|were) ([a-z]+)\. The rest (?:are|were) ([a-z]+)\. How many ([a-z]+) [a-z ]+\?", s)
    if not m or m.group(7).lower() != m.group(8).lower():
        return None
    k1, k2 = _K(m.group(3)), _K(m.group(5))
    if k1 is None or k2 is None or k1 + k2 >= 1:
        return None
    if len(_數(s)) != 1 + _K數(m.group(3)) + _K數(m.group(5)):
        return None
    T = _F(m.group(1))
    v = T * (1 - k1 - k2)
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：總＝{T}", f"短句：{m.group(4)}＝{k1}×總，{m.group(6)}＝{k2}×總", f"所求：the rest＝{T}×(1−{k1}−{k2})"])


def 買賣利潤(q):
    """buys X for $c and sells them for $p ＋ profit by selling N X → (p−c)×N（常識預設.關係('利潤')）。（1547）"""
    if not _開("買賣利潤"):
        return None
    s = 正規(q)
    D, _ = _常()
    rel = D.關係("利潤") or {}
    m = re.search(r"(?i)\bbuys? ([a-z ]+?) for \$(\d+(?:\.\d+)?)(?: each)? and sells? them for \$(\d+(?:\.\d+)?)(?: each)?\.", s)
    mq = re.search(r"(?i)\bhow much (" + "|".join(map(re.escape, rel.get("利潤詞") or ["profit"])) + r") does (?:he|she|they|[A-Z][a-z]+) (?:get|make|earn) by selling (\d+) ([a-z]+)\?$", s)
    if not m or not mq or not (_同(m.group(1).split()[0], mq.group(3)) or _同(m.group(1).split()[-1], mq.group(3))) or len(_數(s)) != 3:
        return None
    c, p, n = _F(m.group(2)), _F(m.group(3)), _F(mq.group(2))
    return _ok((p - c) * n, [f"短句：進價 {c}、售價 {p}", f"關係：每件利潤＝{p - c}（常識預設 利潤）", f"所求：×{n}"])


def 倍價合買(q):
    """A costs F of the cost of a B ＋ If a B costs $N ＋ buy a B and K As → N＋K×F×N。（627）"""
    if not _開("倍價合買"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\bAn? ([a-z]+) costs ({_KRX}) (?:of )?the (?:cost|price) of an? ([a-z]+)\.", s)
    if not m:
        return None
    A, B = m.group(1), m.group(3)
    mb = re.search(rf"(?i)\bif an? {B} costs \$(\d+(?:\.\d+)?), how much will it cost to buy (?:an? {B} and (\d+) ([a-z]+)|(\d+) ([a-z]+) and an? {B})\?$", s)
    if not mb:
        return None
    k = _K(m.group(2))
    K, 物 = (mb.group(2), mb.group(3)) if mb.group(2) else (mb.group(4), mb.group(5))
    if k is None or not _同(物, A) or len(_數(s)) != 2 + _K數(m.group(2)):
        return None
    N_ = _F(mb.group(1))
    v = N_ + _F(K) * k * N_
    return _ok(v, [f"短句：{B}＝{N_}", f"短句：{A}＝{k}×{B}＝{k * N_}", f"所求：{B}＋{K}×{A}"])


def 倍數合計二(q):
    """A V N X … while B V K what A V／K as many as A ＋ how many … A and B … in total → N＋K×N。（2092）"""
    if not _開("倍數合計二"):
        return None
    s = 正規(q)
    m = re.search(rf"\b([A-Z][a-z]+) [a-z]+ (\d+) ([a-z]+)(?: [a-z]+ [a-z]+)? while (?:his|her) [a-z]+ ([A-Z][a-z]+) [a-z]+ ({_KRX}) ", s)
    if not m:
        return None
    A, B = m.group(1), m.group(4)
    mt = re.match(rf"(?:what ([A-Z][a-z]+) [a-z]+|as many(?: {m.group(3)})? as ([A-Z][a-z]+))\.", s[m.end():])
    if not mt:
        return None
    if A in ("He", "She"):
        A = mt.group(1) or mt.group(2)
        if not re.search(rf"\b{A} is\b", s[:m.start()]):
            return None
    elif A != (mt.group(1) or mt.group(2)):
        return None
    if not re.search(rf"(?i)\bhow many {m.group(3)} did {A} and {B} [a-z]+ in total\?$", s):
        return None
    k = _K(m.group(5))
    if k is None or len(_數(s)) != 1 + _K數(m.group(5)):
        return None
    a = _F(m.group(2))
    return _ok(a + k * a, [f"短句：{A}＝{a}", f"短句：{B}＝{k}×{A}＝{k * a}", f"所求：{A}＋{B}"])


# ───────────────────── 抽樣第二批（剩下／需求差／缺項／均攤／鏈加總）─────────────────────
def 兩類移出(q):
    """has／contains N1 A and N2 B ＋ If K1 A and K2 B quit／leave ＋ how many A and B are left → Σ−Σ；
    After S eats K of the {上位} ＋ how many {上位} remain → N1+N2−K（A、B ⊂ 上位 查集合.屬於）。（4773、1691）"""
    if not _開("兩類移出"):
        return None
    s = 正規(q)
    m0 = re.search(r"(?i)\b(?:has|have|had|contains|holds) (\d+) ([a-z]+) and (\d+) ([a-z]+)\.", s)
    if not m0:
        return None
    A, B = _單數(m0.group(2)), _單數(m0.group(4))
    if A == B:
        return None
    a, b = _F(m0.group(1)), _F(m0.group(3))
    m1 = re.search(rf"(?i)\bIf (\d+) {m0.group(2)} and (\d+) {m0.group(4)} (?:quit|leave|left|retire|retired), how many {m0.group(2)} and {m0.group(4)} are left\?$", s)
    if m1 and len(_數(s)) == 4:
        v = a + b - _F(m1.group(1)) - _F(m1.group(2))
        if v < 0:
            return None
        return _ok(v, [f"短句：{A} {a}、{B} {b}", f"短句：移出 {m1.group(1)}、{m1.group(2)}", "所求：兩類合計剩下"])
    m2 = re.search(r"(?i)\bAfter [A-Z][a-z]+ (?:eats|ate|takes|took|removes|removed|gives away|gave away) (\d+) of the ([a-z]+), how many ([a-z]+) remain in [^?]*\?$", s)
    if m2 and _同(m2.group(2), m2.group(3)) and len(_數(s)) == 3:
        _, S = _常()
        上 = _單數(m2.group(2))
        if not all((S.屬於(y, 上) or {}).get("值") == 1 for y in (A, B)):
            return None
        v = a + b - _F(m2.group(1))
        if v < 0:
            return None
        return _ok(v, [f"短句：{A} {a}、{B} {b}（⊂ {上}，集合.屬於）", f"短句：移出 {m2.group(1)} {上}", f"所求：{上} 剩下"])
    return None


def 需求差(q):
    """making X for her N friends ＋ needs K Y per X ＋ has M Y ＋ how many more Y does she need → N×K−M。（1197）"""
    if not _開("需求差"):
        return None
    s = 正規(q)
    m = re.search(r"(?i)\bis making ([a-z]+) for (?:his|her|their) (\d+) ([a-z]+)\. (?:She|He|They) needs? (\d+) ([a-z]+) per ([a-z]+)\. (?:She|He|They) (?:has|have) (\d+) ([a-z]+)\. How many more ([a-z]+) does (?:she|he) need to make all (\d+) ([a-z]+)\?$", s)
    if not m:
        return None
    X, N_, Y1, K, Y2, Y3 = m.group(1), m.group(2), m.group(5), m.group(4), m.group(8), m.group(9)
    if not (_同(m.group(6), X) and _同(m.group(11), X) and _同(Y1, Y2) and _同(Y2, Y3) and m.group(10) == N_):
        return None
    v = _F(N_) * _F(K) - _F(m.group(7))
    if v < 0:
        return None
    return _ok(v, [f"短句：{N_} 個 {X}，每個 {K} {Y1}", f"短句：有 {m.group(7)}", f"所求：還要＝{N_}×{K}−{m.group(7)}"])


def 缺項(q):
    """On a K-day trip, drove N1 on the first day, and N2 on the second day ＋ total … is T ＋ 問 third day → T−Σ。（3041）"""
    if not _開("缺項"):
        return None
    s = 正規(q)
    m = re.search(r"(?i)\bOn a (3|three)-day trip, [A-Z][a-z]+ (drove|walked|hiked|biked|ran|traveled) (\d+(?:\.\d+)?) ([a-z]+) on the first day, and (\d+(?:\.\d+)?) ([a-z]+ )?on the second day\.", s)
    mq = re.search(r"(?i)\bHow many ([a-z]+) did (?:she|he|[A-Z][a-z]+) [a-z]+ on the third day, if the total \1 (?:that )?[A-Z][a-z]+ [a-z]+ for the trip (?:is|was) (\d+(?:\.\d+)?) \1\?$", s)
    if not m or not mq or not _同(m.group(4), mq.group(1)):
        return None
    if len(_數(s)) != (4 if m.group(1) == "3" else 3):
        return None
    v = _F(mq.group(2)) - _F(m.group(3)) - _F(m.group(5))
    if v < 0:
        return None
    return _ok(v, [f"短句：第一天 {m.group(3)}、第二天 {m.group(5)}", f"短句：三天合計 {mq.group(2)}", "所求：第三天＝合計−Σ"])


def 均攤(q):
    """N friends agreed to pay an equal amount for buying K X ＋ they each pay $P ＋ how much does each X cost → N×P÷K。（3172）"""
    if not _開("均攤"):
        return None
    s = 正規(q)
    m = re.fullmatch(r"(\d+) ([a-z]+) agreed to pay an equal amount of money for buying (\d+) ([a-z]+) of ([a-z]+)\. If they each pay \$(\d+(?:\.\d+)?), how much does each ([a-z]+) of \5 cost\?", s)
    if not m or not _同(m.group(4), m.group(7)):
        return None
    v = _F(m.group(1)) * _F(m.group(6)) / _F(m.group(3))
    return _ok(v, [f"短句：{m.group(1)} 人各付 {m.group(6)}，總＝{_F(m.group(1)) * _F(m.group(6))}", f"所求：每 {m.group(4)}＝總÷{m.group(3)}"])


def 鏈加總(q):
    """there are N A. There are K more B than A, and there are L more C than B ＋ How many … in all → A＋B＋C。（1683）"""
    if not _開("鏈加總"):
        return None
    s = 正規(q)
    m0 = re.search(r"(?i)\bthere are (\d+) ([a-z]+) ([a-z]+)\.", s)
    if not m0:
        return None
    X = m0.group(3)
    值 = {m0.group(2).lower(): _F(m0.group(1))}
    rels = re.findall(rf"(?i)\bthere are (\d+) (more|fewer) ([a-z]+) {X} than ([a-z]+) {X}\b", s)
    if not rels:
        return None
    for n, d, a, b in rels:
        if b.lower() not in 值 or a.lower() in 值:
            return None
        值[a.lower()] = 值[b.lower()] + (_F(n) if d.lower() == "more" else -_F(n))
    if not re.search(rf"(?i)\bHow many {X} are in [^?]* in all\?$", s):
        return None
    if len(_數(s)) != 1 + len(rels):
        return None
    v = sum(值.values())
    return _ok(v, [f"短句：{k}＝{x}" for k, x in 值.items()] + ["所求：in all＝Σ"])


族們 = (("單位換算", 單位換算), ("百分比否定", 百分比否定), ("連續子集", 連續子集), ("連續剩下", 連續剩下), ("扣其餘", 扣其餘),
       ("倍加反推", 倍加反推), ("倍數合計", 倍數合計), ("速率流入", 速率流入), ("倍速工時", 倍速工時), ("每時賺", 每時賺),
       ("往返", 往返), ("反向距離", 反向距離), ("速率變慢", 速率變慢), ("平分", 平分), ("成對", 成對), ("勝率", 勝率),
       ("分期省", 分期省), ("每期倍增", 每期倍增), ("存減用", 存減用), ("折扣單價", 折扣單價), ("固定加面積", 固定加面積),
       ("分給買", 分給買), ("和差", 和差), ("每件利潤", 每件利潤), ("隔期加薪", 隔期加薪), ("各件百分比", 各件百分比),
       ("預算剩下", 預算剩下), ("比例其餘", 比例其餘), ("買賣利潤", 買賣利潤), ("倍價合買", 倍價合買), ("倍數合計二", 倍數合計二),
       ("兩類移出", 兩類移出), ("需求差", 需求差), ("缺項", 缺項), ("均攤", 均攤), ("鏈加總", 鏈加總))


def 試(q):
    if "--不要A1三十五樣板" in sys.argv:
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
