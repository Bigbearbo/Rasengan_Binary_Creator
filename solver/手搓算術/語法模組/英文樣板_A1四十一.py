# -*- coding: utf-8 -*-
r"""A1 第四十一任【新增】：接在 A1四十 之後（由 英文樣板_A1三十三.試 尾端呼叫），只在英文讀解（含 A1二九～四十）都拒答時才試；
原本會答的路徑一行不動。每族吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None。
說法對照寫在 英文階梯\說法表.jsonl 的 "線": "A1" 行（族名同下）。共用小工具借 英文樣板_A1三十五／四十（不另寫一份）。

防線（每族都有）：先把數詞正規成阿拉伯數字；題裡每個數字都要被某個角色吃掉，數字個數對不上就不答。
綁定核對（每族）：物（所求的東西＝帳上的東西，上位詞查 常識\集合.屬於）、人（率／量的主人＝所求的主人）、
單位（時間單位查 知識庫\換算.json）、時點（問的時段＝題目給的時段）對上才答。

族（開關：--不要A1四十一<族>；全部：--不要A1四十一樣板）
  百分比補集：P% (of X) 有性質 A ＋ 總數 T X ＋ 問 how many X 有性質 B。A、B 是同一組二分屬性的兩邊（查 知識庫\二分屬性.json
          「出席」「門檻上下」；否定 don't V → not V）→ T×(1−P)；同一邊 → T×P；兩邊對不上就不答。（train-35、330）
  率做後剩：S can V n U an T ＋ S has N U to V ＋ works for k T2 ＋ 問 how many U still need to V → N − n·k（T2→T 查換算）。（train-1341）
  關係合計：A V K times the number of U as B／A V n more U than B ＋ If B V N U ＋ 問 total／together → N＋A。
          N T V-ing X and K times that amount (of time) V-ing Y ＋ 問 total → N＋K·N。（train-1526、934、1514）
  子集之子集：there are T X ＋ K1 of them are A ＋ K2 of the A X have/are B ＋ 問 A B X → T·K1·K2。（train-2441）
  清單合計：每個數都是「N 物」而且物都屬於問的類別（查 常識\集合.屬於）、只有加的動詞 ＋ 問 how many C → Σ。（train-2710、1698）
  容器乘積：A X can fill N Y ＋ Each Y can be filled with／holds M Z ＋ 問 how many Z from K X → N·M·K。（train-3449）
  找零：價目（X at $p each）＋ 買 n X … ＋ 有 $M（或 k $d bills、$c in coins）＋ 問 change／left → 錢−Σ。（train-3179、2738）
  目標平均：got a, b, c, and d in first k Y ＋ goal a A average on n Y ＋ 問 第 n 個 → A·n − Σ（k＝n−1、k＝分數個數）。（train-2692）
  關係鏈合計：produced N X, n fewer Y and K times as many Z than the Y ＋ 問 how many C（X、Y、Z 都屬於 C）→ Σ。（train-76）
  缺項補足：buy a total of T C ＋ 已有 a X、b Y（屬於 C）＋ 問 how many Z to have T → T − Σ。（train-1517）
  份數差：drinks T U every day ＋ used to … in a-U servings ＋ now … in b-U servings ＋ 問 how many fewer servings → T/a − T/b。（train-2417）
  率反推時數：sells n X every T, each … for $p ＋ 問 how many T to make $M → M ÷ (n·p)。（train-1099）
"""
import json
import os
import re
import sys
from fractions import Fraction

import 英文樣板_A1三十五 as A35
import 英文樣板_A1四十 as A40

正規, _數, _F, _同, _單數, _句, _K = A35.正規, A35._數, A35._F, A35._同, A35._單數, A35._句, A35._K
_KX = A35._KRX
_u, _比值, _物合, _人名 = A40._u, A40._比值, A40._物合, A40._人名
N = r"(\d+(?:\.\d+)?)"
_HERE = os.path.dirname(os.path.abspath(__file__))


def 開(x):
    return "--不要A1四十一樣板" not in sys.argv and f"--不要A1四十一{x}" not in sys.argv


def _ok(v, 過程, 標=None):
    r = {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}
    if 標:
        r["標記"] = [標]
        r["過程"].insert(-1, 標)
    return r


def _屬(x, c):
    """物 x 屬於類別 c（同字或 常識\\集合.屬於 值＝1）。"""
    if _同(x, c):
        return True
    try:
        p = os.path.join(_HERE, "常識")
        if p not in sys.path:
            sys.path.insert(0, p)
        import 集合 as C
        for a in {x.lower(), _單數(x)}:
            for b in {c.lower(), _單數(c)}:
                if C.屬於(a, b).get("值") == 1:
                    return True
    except Exception:
        return False
    return False


# ───────────────────── 百分比補集 ─────────────────────
_二分快 = None


def _二分組(名):
    """知識庫\\二分屬性.json 的某一組（值的兩邊）；讀不到 None。"""
    global _二分快
    if _二分快 is None:
        try:
            d = json.load(open(os.path.join(_HERE, "知識庫", "二分屬性.json"), encoding="utf-8"))
            _二分快 = {x["名"]: [list(v) for v in x["值"]] for x in d["屬性"]}
        except Exception:
            _二分快 = {}
    return _二分快.get(名)


_否RX = r"(?i)\b(?:don't|do not|didn't|did not|won't|will not|doesn't|does not|can't|cannot|couldn't|wouldn't|never)\s+"


def _邊(片, 組名):
    """片語在二分組的哪一邊（0／1）；長說法先比；都沒有 None。"""
    g = _二分組(組名)
    if not g:
        return None
    t = " " + re.sub(_否RX, "not ", 片.lower()) + " "
    候 = sorted(((w, i) for i in (0, 1) for w in g[i]), key=lambda x: -len(x[0]))
    for w, i in 候:
        if re.search(rf"(?<![a-z]){re.escape(w)}(?![a-z])", t):
            if i == 0 and re.search(rf"\bnot {re.escape(w)}\b", t):
                continue
            return i
    return None


def 百分比補集(q):
    if not 開("百分比補集"):
        return None
    s = 正規(q)
    # 「Grade 5」這類名稱裡的數字是標籤不是量（暫解：只收 Grade／Room／Class N）
    s2 = re.sub(r"\b(Grade|Room|Class) (\d+)\b", r"\1#", s)
    ps = list(re.finditer(r"(?i)\b(?:approximately |about |around )?(\d+(?:\.\d+)?) ?(?:%|percent\b)", s2))
    if len(ps) != 1:
        return None
    mp = ps[0]
    P = _F(mp.group(1)) / 100
    if not 0 < P < 1:
        return None
    句 = _句(s2)
    問 = 句[-1]
    if mp.start() >= s2.find(問):
        return None
    後 = s2[mp.end():]
    mo = re.match(r"(?i) of (?:(?:his|her|their|the|these|those|all) )?((?:[A-Za-z#]+ ){0,2}?)([a-z]+)(?=[ ,.])", 後)
    X1 = None
    if mo:
        X1 = mo.group(2)
        後 = 後[mo.end():]
    m述 = re.match(r"([^.;?]*)", 後)
    述 = m述.group(1).strip(" ,")
    if not 述 or re.search(r"\d", 述):
        return None
    mq = re.match(r"(?i)how many (?:of (?:his|her|their|the) )?(?:[A-Za-z#]+ )??([a-z]+) (.+?)\?$", 問)
    if not mq:
        return None
    X = mq.group(1)
    問述 = mq.group(2)
    mt = re.search(rf"(?i)\b(?:has|have|had|expects|expected|invited|invites|there (?:are|were)) {N} ([a-z]+)\b", s2)
    if not mt or not _同(mt.group(2), X) or (X1 and not _同(X1, X)):
        return None
    T = _F(mt.group(1))
    問述 = re.sub(rf"(?i)\s*\bif\b.*$", "", 問述)
    if len(_數(s2)) != 2:
        return None
    if re.search(r"(?i)\b(?:more|less|fewer|than|each|per|left|remain|percent|%)\b", 問述):
        return None
    邊們 = [(g, _邊(述, g), _邊(問述, g)) for g in ("出席", "門檻上下")]
    對 = [(g, a, b) for g, a, b in 邊們 if a is not None and b is not None]
    if len(對) == 1:
        g, a, b = 對[0]
        補 = a != b
    elif not 對 and not any(a is not None or b is not None for _, a, b in 邊們):
        核 = lambda t: {_單數(w) for w in re.findall(r"[a-z]+", t.lower()) if w not in ("will", "the", "a", "an", "his", "her", "their", "typically", "usually", "to", "of")}
        if 核(述) != 核(問述):
            return None
        補 = False
    else:
        return None
    v = T * (1 - P) if 補 else T * P
    if v.denominator != 1:
        return None
    步 = [f"短句：{X} 總數 T＝{T}", f"短句：{mp.group(1)}% 的 {X}：{述}（子集）",
         f"短句：問 {問述} → " + (f"另一邊（補集，查 二分屬性「{對[0][0]}」）" if 補 else "同一個子集")]
    return _ok(v, 步 + [f"所求：{T}×{1 - P if 補 else P}＝{v}"])


# ───────────────────── 率做後剩 ─────────────────────
def 率做後剩(q):
    if not 開("率做後剩"):
        return None
    s = 正規(q)
    m = re.search(rf"\b([A-Z][a-z]+) can ([a-z]+) {N} ([a-z]+) (?:an?|per|each|every) ([a-z]+)\.", s)
    if not m:
        return None
    P, V, n, U, T = m.group(1), m.group(2), _F(m.group(3)), m.group(4), m.group(5)
    if _人名(s) != {P}:
        return None
    代 = rf"(?:she|he|they|{P})"
    mn = re.search(rf"(?i)\b{代} (?:has|have|needs?) (?:to {V} )?{N} ([a-z]+)(?: to {V}| left to {V})?\b", s)
    mw = re.search(rf"(?i)\b{代} (?:works?|worked|has worked) (?:for )?{N} ([a-z]+)\b", s)
    mq = re.search(rf"(?i)\bhow many ([a-z]+) (?:does|do|will) {代} still (?:need|have) to {V}\?$", s)
    if not (mn and mw and mq):
        return None
    if not (_同(mn.group(2), U) and _同(mq.group(1), U)):
        return None
    r = _比值(mw.group(2), T)
    if r is None or not A40._是時(T):
        return None
    if len(_數(s)) != 3:
        return None
    做 = n * _F(mw.group(1)) * r
    v = _F(mn.group(1)) - 做
    if v < 0:
        return None
    return _ok(v, [f"短句：{P} 每 {T} {V} {n} {U}", f"短句：要 {V} {mn.group(1)} {U}", f"短句：做了 {mw.group(1)} {mw.group(2)} → {n}×{_F(mw.group(1)) * r}＝{做}",
                   f"所求：還要＝{mn.group(1)}−{做}＝{v}"])


# ───────────────────── 關係合計 ─────────────────────
_合RX = r"(?i)\b(?:in total|total|together|altogether|combined|in all|both|the 2 [a-z]+)\b"
_體 = r"([A-Z][a-z]+(?: [A-Za-z][a-z]+){0,2}?)"


def 關係合計(q):
    if not 開("關係合計"):
        return None
    s = 正規(q)
    句 = _句(s)
    問 = 句[-1]
    if not re.search(_合RX, 問) or re.search(r"(?i)\b(?:more|fewer|less|than|each|per|left|difference)\b", 問):
        return None
    # 形一：N T V-ing X and K times that amount (of time) V-ing Y
    m = re.fullmatch(rf"(?i)([A-Z][a-z]+) [a-z]+ {N} ([a-z]+) ([a-z]+ing [a-z ]+?) and ({_KX}) that (?:amount|much|many|long)(?: of time)? ([a-z]+ing [a-z ]+?)\.", 句[0])
    if m and len(句) == 2:
        k = _K(m.group(5))
        if k is None or k <= 0:
            return None
        if len(_數(s)) != 1 + len(_數(m.group(5))):
            return None
        mq = re.match(r"(?i)how (?:much time|many ([a-z]+)|long) ", 問)
        if not mq or (mq.group(1) and not _同(mq.group(1), m.group(3))):
            return None
        if mq.group(0).lower().startswith("how much time") and not A40._是時(m.group(3)):
            return None
        n = _F(m.group(2))
        v = n + k * n
        return _ok(v, [f"短句：{m.group(4)}＝{n} {m.group(3)}", f"短句：{m.group(6)}＝{k}×{n}＝{k * n}", f"所求：合計＝{v}"])
    # 形二：A V K times the number of U as B／K times as many U as B／n more U than B ＋ If B V N U
    m = re.match(rf"{_體} (has|have|had|received|collected|got|caught|found|picked|sold|ate|made) (?:({_KX}) (?:the number of|as many) ([a-z]+) as|(\d+) (more|fewer|less) ([a-z]+) than) (?:the )?([A-Z][a-z]+(?: [A-Z][a-z]+)*)(?=[.,]| [a-z])", 句[0])
    if not m:
        return None
    A, V = m.group(1), m.group(2).lower()
    B = m.group(8)
    U = m.group(4) or m.group(7)
    if A.lower() == B.lower():
        return None
    mb = re.search(rf"(?i)\b(?:if )?{re.escape(B)} (has|have|had|received|collected|got|caught|found|picked|sold|ate|made) {N} ([a-z]+)\b", s)
    if not mb or not _同(mb.group(3), U):
        return None
    動同 = lambda a, b: a == b or {a, b} <= {"has", "have", "had"}
    if not 動同(mb.group(1).lower(), V):
        return None
    import 英文樣板_A1四十五 as A45          # A1 第四十五任：所求單位擷取改呼叫共用函式
    mq, _排, _ = A45.所求單位(問)
    if not mq or not _同(mq, U):
        return None
    # 時點：給 B 的那句和問句不能另帶時段（另一個時段就不是同一份量）
    if re.search(r"(?i)\b(?:year|month|week|day|hour|minute|yesterday|today|tomorrow|morning|afternoon|evening|next|last|later)s?\b", mb.group(0) + " " + 問):
        return None
    nB = _F(mb.group(2))
    if m.group(3):
        k = _K(m.group(3))
        if k is None or k <= 0:
            return None
        nA = k * nB
        用 = len(_數(m.group(3))) + 1
        關 = f"{A}＝{k}×{B}"
    else:
        d = _F(m.group(5))
        nA = nB + d if m.group(6).lower() == "more" else nB - d
        用 = 2
        關 = f"{A}＝{B}{'＋' if m.group(6).lower() == 'more' else '－'}{d}"
    if re.search(r"(?i)\bthe 2 [a-z]+\b", 問):        # on the two beaches＝A、B 兩個（數字是指人／地的個數）
        用 += 1
    if len(_數(s)) != 用 or nA < 0:
        return None
    v = nA + nB
    return _ok(v, [f"短句：{關}", f"短句：{B}＝{nB} {U}", f"短句：{A}＝{nA}", f"所求：合計＝{v}"])


# ───────────────────── 子集之子集 ─────────────────────
def 子集之子集(q):
    if not 開("子集之子集"):
        return None
    s = 正規(q)
    mt = re.search(rf"(?i)\bthere (?:are|were) {N} ([a-z]+)\b", s)
    if not mt:
        return None
    T, X = _F(mt.group(1)), mt.group(2)
    m1 = re.search(rf"(?i)\b({_KX}) of (?:them|the {X}|these {X}) (?:are|were) ([a-z]+)\b", s)
    if not m1:
        return None
    A = m1.group(2)
    m2 = re.search(rf"(?i)\b({_KX}) of (?:the|these|those) {A} (?:{X}|ones) (have|has|are|were) ([a-z]+)\b", s)
    if not m2:
        return None
    k1, k2 = _K(m1.group(1)), _K(m2.group(1))
    if None in (k1, k2) or not (0 < k1 < 1 and 0 < k2 < 1):
        return None
    B = m2.group(3).lower()
    問 = _句(s)[-1]
    if re.search(r"(?i)\b(?:not|n't|without|no|left|remain|rest|other)\b", 問):
        return None
    mq = re.match(rf"(?i)how many (?:{X} )?(?:in the [a-z]+ )?(?:are|were|have|has)? ?(.+?)\?$", 問)
    if not mq:
        return None
    詞 = re.findall(r"[a-z]+", mq.group(1).lower())
    根 = _單數(B)
    if A.lower() not in 詞 or not any(w.startswith(根[:max(3, len(根) - 1)]) for w in 詞 if w != A.lower()):
        return None
    if len(_數(s)) != 1 + len(_數(m1.group(1))) + len(_數(m2.group(1))):
        return None
    v = T * k1 * k2
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X}＝{T}", f"短句：{A} {X}＝{k1}×{T}＝{T * k1}", f"短句：{A} 而且 {B}＝{k2}×{T * k1}", f"所求：{v}"])


# ───────────────────── 清單合計 ─────────────────────
_減動 = r"(?i)\b(?:gave|gives|give|sold|sells|sell|ate|eats|eat|lost|loses|lose|removed|removes|took|takes|used|uses|spent|spends|broke|died|left|ran away|escaped|donated|threw|eaten|minus|less|fewer|more|than|each|per|every|times|twice|half)\b"


def 清單合計(q):
    if not 開("清單合計"):
        return None
    s = 正規(q)
    句 = _句(s)
    問 = 句[-1]
    mq = re.match(r"(?i)how many ([a-z]+) (?:will there be|are there|were there|did (?:they|you|we) [a-z]+|do (?:they|you|we) (?:have|own)|does the [a-z]+ have|in total|altogether)\b.*\?$", 問)
    if not mq:
        return None
    C = mq.group(1)
    if re.search(r"\d", 問) or re.search(r"(?i)\b(?:more|left|remain|each|per|now)\b", 問):
        return None
    if re.search(r"\b(?:did|does|do|will) (?:she|he|[A-Z][a-z]+) ", 問):      # 問單一個人 → 不是全部相加
        return None
    體 = " ".join(句[:-1])
    if re.search(_減動, 體) or re.search(r"\$", 體):
        return None
    # A1 第五十九任【改動】（主 agent 轉 使用者規則十三：A student has one-fifth as many books as the teacher, plus 6 books → 清單合計直接加，沒看 as many as）：
    #   陳述有倍數／比較關係（as many／as much／times／twice／half／分數／than／plus）→ 不是並列清單，不答。A1五十九=0 → 舊路。
    if __import__("os").environ.get("A1五十九") != "0" and re.search(r"(?i)\bas (?:many|much)\b|\btimes\b|\btwice\b|\bthrice\b|\bhalf\b|\d+/\d+|\bthan\b|\bplus\b|\bdouble\b|\b(?:one|two|three)-(?:half|third|fourth|fifth|quarter)s?\b|\bgives? away\b|\bgave away\b", 體):
        return None
    項 = list(re.finditer(rf"(?i)\b{N} (?:pairs? of )?((?:[a-z]+ ){{0,2}}?)([a-z]+)(?=,|\.| and\b| while\b| in\b| on\b)", 體))
    if len(項) < 2 or len(項) != len(_數(體)):
        return None
    for m in 項:
        if not _屬(m.group(3), C):
            return None
    v = sum(_F(m.group(1)) for m in 項)
    return _ok(v, ["短句：" + "＋".join(f"{m.group(1)} {m.group(3)}" for m in 項) + f"（都屬於 {C}，查 常識\\集合）", f"所求：Σ＝{v}"])


# ───────────────────── 容器乘積 ─────────────────────
def 容器乘積(q):
    if not 開("容器乘積"):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) != 3:
        return None
    m1 = re.fullmatch(rf"(?i)(?:an?|each|1) (?:[a-z]+ )?([a-z]+) can (?:fill|hold|produce|make) {N} ([a-z]+)\.", 句[0])
    m2 = re.fullmatch(rf"(?i)each ([a-z]+) can (?:be filled with|hold|contain|fit) {N} ([a-z]+)\.", 句[1])
    mq = re.fullmatch(rf"(?i)how many ([a-z]+) can (?:you|we|they|he|she|the farmer) (?:get|harvest|pick|collect) from {N} ([a-z]+)\?", 句[2])
    if not (m1 and m2 and mq):
        return None
    if not (_同(m1.group(3), m2.group(1)) and _同(m2.group(3), mq.group(1)) and _同(mq.group(3), m1.group(1))):
        return None
    if len(_數(s)) != 3:
        return None
    a, b, c = _F(m1.group(2)), _F(m2.group(2)), _F(mq.group(2))
    v = a * b * c
    return _ok(v, [f"短句：每 {m1.group(1)}＝{a} {m1.group(3)}", f"短句：每 {m2.group(1)}＝{b} {m2.group(3)}", f"所求：{c}×{a}×{b}＝{v}"])


# ───────────────────── 找零 ─────────────────────
def 找零(q):
    if not 開("找零"):
        return None
    s = 正規(q)
    問 = _句(s)[-1]
    if not re.search(r"(?i)\bhow much (?:change|money (?:will|would|does|did) (?:be )?(?:she|he|they) (?:have )?left|money will be left|money is left)\b", 問):
        return None
    用 = 0
    錢 = Fraction(0)
    bills = list(re.finditer(rf"(?i)\b{N} \${N} bills\b", s))
    for b in bills:
        錢 += _F(b.group(1)) * _F(b.group(2))
        用 += 2
    mc = re.search(rf"(?i)\$({N[1:-1]}) in (?:loose )?(?:coins|change)\b", s)
    if mc:
        錢 += _F(mc.group(1))
        用 += 1
    mh = re.search(rf"(?i)\b(?:has|had|have|with|gave (?:the cashier )?|pays? with) \${N}(?! [a-z]+ bills)(?! in )", s)
    if mh and not bills:
        錢 += _F(mh.group(1))
        用 += 1
    if 錢 == 0:
        return None
    價 = {}
    for m in re.finditer(rf"(?i)\b([a-z]+) (?:at|for) \${N}(?: each| apiece)?", s):
        價[_單數(m.group(1))] = _F(m.group(2))
    買 = []
    mb = re.search(rf"(?i)\bbuys? ({N[1:-1]} [a-z]+(?:,? (?:and )?{N[1:-1]} [a-z]+)*)", s)
    if mb and 價:
        for n, x in re.findall(rf"{N} ([a-z]+)", mb.group(1)):
            if _單數(x) not in 價:
                return None
            買.append((_F(n), 價[_單數(x)], x))
        用 += len(價) + len(買)
        if len(買) != len(價):
            return None
    else:
        mk = re.search(rf"(?i)\bbuys? an? ([a-z]+) that costs? \${N}", s)
        if not mk or 價:
            return None
        買.append((Fraction(1), _F(mk.group(2)), mk.group(1)))
        用 += 1
    if len(_數(s.replace("$", " "))) != 用:
        return None
    花 = sum(n * p for n, p, _ in 買)
    v = 錢 - 花
    if v < 0:
        return None
    return _ok(v, [f"短句：手上的錢＝{錢}", "短句：花＝" + "＋".join(f"{n}×{p}" for n, p, _ in 買) + f"＝{花}", f"所求：{錢}−{花}＝{v}"])


# ───────────────────── 目標平均 ─────────────────────
def 目標平均(q):
    if not 開("目標平均"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\bgot ({N[1:-1]}(?:, {N[1:-1]})*,? and {N[1:-1]}) (?:in|on) (?:his|her|their|the) first {N} ([a-z]+)\.", s)
    if not m:
        return None
    分 = [_F(x) for x in re.findall(N, m.group(1))]
    k, Y = int(m.group(2)), m.group(3)
    mg = re.search(rf"(?i)\b(?:goal|wants?|aim|hopes?) (?:is )?(?:to (?:get|have|achieve) )?an? {N} average (?:on|for|in|across) (?:his|her|their|the|all) {N} ([a-z]+)\b", s)
    if not mg or not _同(mg.group(3), Y):
        return None
    A, n = _F(mg.group(1)), int(mg.group(2))
    if len(分) != k or n != k + 1:
        return None
    mq = re.search(r"(?i)\bwhat score (?:should|does|must|will) (?:he|she|they) (?:need to )?get (?:on|in) the (third|fourth|fifth|sixth|seventh|eighth|last|final|next) ([a-z]+)\b", s)
    if not mq or not Y.lower().startswith(mq.group(2).lower()):
        return None
    序 = {"third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8}.get(mq.group(1).lower())
    if 序 is not None and 序 != n:
        return None
    if len(_數(s)) != k + 3:
        return None
    v = A * n - sum(分)
    return _ok(v, [f"短句：前 {k} 個 {Y}＝{'＋'.join(str(x) for x in 分)}＝{sum(分)}", f"短句：目標 平均 {A} × {n} 個＝{A * n}", f"所求：{A * n}−{sum(分)}＝{v}"])


# ───────────────────── 關係鏈合計 ─────────────────────
def 關係鏈合計(q):
    if not 開("關係鏈合計"):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) != 2:
        return None
    m = re.fullmatch(rf"(?i)(?:an?|the) [a-z]+ (?:produced|grew|harvested|has|had|made|sold|collected) {N} ([a-z]+), (.+)\.", 句[0])
    if not m:
        return None
    值 = {_單數(m.group(2)): _F(m.group(1))}
    原 = {_單數(m.group(2)): m.group(2)}          # 查 集合 用原字（potatoes 的 _單數 是 potatoe）
    序 = [(_單數(m.group(2)), _F(m.group(1)))]
    前 = _單數(m.group(2))
    用 = 1
    for 片 in re.split(r",? and |, ", m.group(3)):
        a = re.fullmatch(rf"(?i){N} (more|fewer|less) ([a-z]+)(?: than (?:the )?([a-z]+))?", 片)
        b = re.fullmatch(rf"(?i)({_KX}) as many ([a-z]+)(?: (?:as|than) (?:the )?([a-z]+))?", 片)
        if a:
            基 = _單數(a.group(4)) if a.group(4) else 前
            if 基 not in 值:
                return None
            v = 值[基] + (_F(a.group(1)) if a.group(2).lower() == "more" else -_F(a.group(1)))
            x = _單數(a.group(3))
            原[x] = a.group(3)
            用 += 1
        elif b:
            基 = _單數(b.group(3)) if b.group(3) else 前
            k = _K(b.group(1))
            if 基 not in 值 or k is None:
                return None
            v = 值[基] * k
            x = _單數(b.group(2))
            原[x] = b.group(2)
            用 += len(_數(b.group(1)))
        else:
            return None
        if x in 值 or v < 0:
            return None
        值[x] = v
        序.append((x, v))
        前 = x
    mq = re.fullmatch(r"(?i)how many ([a-z]+) did the [a-z]+ (?:produce|grow|harvest|have|make|sell|collect)(?: in total| altogether)?\?", 句[1])
    if not mq or not all(_屬(原[x], mq.group(1)) for x, _ in 序):
        return None
    if len(_數(s)) != 用:
        return None
    t = sum(v for _, v in 序)
    return _ok(t, ["短句：" + "；".join(f"{x}＝{v}" for x, v in 序), f"所求：{mq.group(1)} Σ＝{t}"])


# ───────────────────── 缺項補足 ─────────────────────
def 缺項補足(q):
    if not 開("缺項補足"):
        return None
    s = 正規(q)
    mt = re.search(rf"(?i)\bbuy a total of {N} (?:pieces of )?([a-z]+)\b", s)
    if not mt:
        return None
    T, C = _F(mt.group(1)), mt.group(2)
    句 = _句(s)
    問 = 句[-1]
    mq = re.fullmatch(rf"(?i)how many ([a-z]+) (?:does|do|will) (?:he|she|they) (?:need|have) to (?:pick out|buy|get|choose|add|pick)(?: to have {N} (?:total )?(?:pieces of )?([a-z]+)(?: in total)?)?\?", 問)
    if not mq:
        return None
    if mq.group(2) and (_F(mq.group(2)) != T or not _同(mq.group(3), C)):
        return None
    Z = mq.group(1)
    if not _屬(Z, C):
        return None
    已 = []
    for x in 句[1:-1]:
        mm = re.findall(rf"(?i)\b{N} ([a-z]+)\b", x)
        if len(mm) != 1 or len(_數(x)) != 1:
            return None
        n, w = mm[0]
        if not _屬(w, C) or _同(w, Z):
            return None
        if re.search(_減動, x):
            return None
        已.append((_F(n), w))
    if not 已 or len(_數(s)) != 1 + len(已) + (1 if mq.group(2) else 0):
        return None
    v = T - sum(n for n, _ in 已)
    if v < 0:
        return None
    return _ok(v, [f"短句：目標 {T} {C}", "短句：已有 " + "＋".join(f"{n} {w}" for n, w in 已), f"所求：{Z}＝{T}−{sum(n for n, _ in 已)}＝{v}"])


# ───────────────────── 份數差 ─────────────────────
def 份數差(q):
    if not 開("份數差"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\b([A-Z][a-z]+) (drinks|eats|uses) {N} ((?:fluid )?[a-z]+) of [a-z ]+? (?:every|each|a|per) day\.", s)
    if not m:
        return None
    T, U = _F(m.group(3)), _u(m.group(4).split()[-1])
    a = re.search(rf"(?i)\bused to [a-z]+ (?:this|the|his|her) [a-z]+ in {N}-([a-z]+)[- ]servings\b", s)
    b = re.search(rf"(?i)\bnow,? (?:he|she|they) [a-z]+ (?:his|her|their|the) [a-z]+ in {N}-([a-z]+)[- ]servings\b", s)
    mq = re.search(r"(?i)\bhow many fewer servings per day does it now take\b", s)
    if not (a and b and mq):
        return None
    if _u(a.group(2)) != U or _u(b.group(2)) != U:
        return None
    if len(_數(s.replace("-", " "))) != 3:
        return None
    x, y = T / _F(a.group(1)), T / _F(b.group(1))
    if x.denominator != 1 or y.denominator != 1 or x <= y:
        return None
    return _ok(x - y, [f"短句：每天 {T} {U}", f"短句：以前 {T}÷{a.group(1)}＝{x} 份", f"短句：現在 {T}÷{b.group(1)}＝{y} 份", f"所求：{x}−{y}＝{x - y}"])


# ───────────────────── 率反推時數 ─────────────────────
def 率反推時數(q):
    if not 開("率反推時數"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\bsells {N} ((?:[a-z]+ )?[a-z]+) (?:every|each|an?|per) ([a-z]+), each (1 )?(?:selling for|for|costing|at) \${N}\.", s)
    if not m:
        return None
    mq = re.search(rf"(?i)\bhow many ([a-z]+) does the [a-z ]+ need to (?:run|work|stay open|operate) to (?:make|earn) \${N}(?: in sales)?\?$", s)
    if not mq or not _同(mq.group(1), m.group(3)):
        return None
    if len(_數(s.replace("$", " "))) != 3 + (1 if m.group(4) else 0):        # each one → each 1（正規化）是代詞不是量
        return None
    每 = _F(m.group(1)) * _F(m.group(5))
    v = _F(mq.group(2)) / 每
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：每 {m.group(3)} 賣 {m.group(1)} × ${m.group(5)}＝${每}", f"所求：{mq.group(2)}÷{每}＝{v} {mq.group(1)}"])


# ───────────────────── 學剩每日 ─────────────────────
def 學剩每日(q):
    """S got N X ＋ S knew K of (the Y on them|them) ＋ has D T to V the rest ＋ 問 how many Y … V a T → N·(1−K)÷D。
    Y≠X（words on flashcards）時照題意一張一個（暫解，過程寫明）。（train-2411）"""
    if not 開("學剩每日"):
        return None
    s = 正規(q)
    mt = re.search(rf"(?i)\b(?:got|has|had|bought|received) {N} ([a-z]+)\.", s)
    mk = re.search(rf"(?i)\b(?:knew|knows|already knew|already knows|has already learned|already learned) ({_KX}) of (?:the ([a-z]+) on them|them|the ([a-z]+))\.", s)
    md = re.search(rf"(?i)\b(?:has|have|had) {N} ([a-z]+) to ([a-z]+) the rest\.", s)
    if not (mt and mk and md):
        return None
    X = mt.group(2)
    Y = mk.group(2) or X
    if mk.group(3) and not _同(mk.group(3), X):
        return None
    k = _K(mk.group(1))
    if k is None or not 0 < k < 1:
        return None
    T, V = md.group(2), md.group(3)
    if not A40._是時(T):
        return None
    mq = re.search(rf"(?i)\bhow many ([a-z]+) (?:does|do|will) (?:he|she|they) need to {V} (?:a|per|each|every) ([a-z]+)\?$", s)
    if not mq or not (_同(mq.group(1), Y) or _同(mq.group(1), X)) or not _同(mq.group(2), T):
        return None
    if len(_數(s)) != 2 + len(_數(mk.group(1))):
        return None
    剩 = _F(mt.group(1)) * (1 - k)
    v = 剩 / _F(md.group(1))
    if v.denominator != 1 or 剩.denominator != 1:
        return None
    步 = [f"短句：{X}＝{mt.group(1)}" + (f"（一張 {X} 一個 {Y}，暫解）" if not _同(X, Y) else ""), f"短句：已會 {mk.group(1)} → 剩 {剩}",
         f"所求：{剩}÷{md.group(1)} {T}＝{v}"]
    return _ok(v, 步)


# ───────────────────── 工時件數 ─────────────────────
def 工時件數(q):
    """S works H-hour shifts（每天一班，暫解）／works H hours a day ＋ It takes S t hours to V 1 X ＋ 問 how many X can S V in D days → H·D÷t。（train-899）"""
    if not 開("工時件數"):
        return None
    s = 正規(q)
    mh = re.search(rf"(?i)\b([A-Z][a-z]+) works (?:{N}-hour shifts|{N} hours (?:a|per|each) day)\b", s)
    mt = re.search(rf"(?i)\bit takes (?:him|her|them) {N} hours to ([a-z]+) (?:1|a|an) ((?:[a-z]+ )?[a-z]+)\.", s)
    mq = re.search(rf"(?i)\bhow many ([a-z]+) can (?:he|she|they) ([a-z]+) in {N} days\?$", s)
    if not (mh and mt and mq):
        return None
    if _人名(s) != {mh.group(1)} or mq.group(2).lower() != mt.group(2).lower():
        return None
    if not _同(mq.group(1), mt.group(3).split()[-1]):
        return None
    H = _F(mh.group(2) or mh.group(3))
    n1 = 1 if re.search(r"(?i)\bto [a-z]+ 1 ", mt.group(0)) else 0
    if len(_數(s.replace("-", " "))) != 3 + n1:
        return None
    v = H * _F(mq.group(3)) / _F(mt.group(1))
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：每天 {H} 小時" + ("（一天一班，暫解）" if mh.group(2) else ""), f"短句：每 {mt.group(1)} 小時 1 件",
                   f"所求：{H}×{mq.group(3)}÷{mt.group(1)}＝{v}"])


# ───────────────────── 分組價 ─────────────────────
_分子詞 = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
_分母詞 = {"half": 2, "halves": 2, "third": 3, "thirds": 3, "fourth": 4, "fourths": 4, "quarter": 4, "quarters": 4, "fifth": 5, "fifths": 5,
         "sixth": 6, "sixths": 6, "seventh": 7, "sevenths": 7, "eighth": 8, "eighths": 8, "ninth": 9, "ninths": 9, "tenth": 10, "tenths": 10}


def _分(w):
    k = _K(w)
    if k is not None:
        return k
    m = re.fullmatch(r"(?i)([a-z]+)[- ]([a-z]+)", w.strip())
    if m and m.group(1).lower() in _分子詞 and m.group(2).lower() in _分母詞:
        return Fraction(_分子詞[m.group(1).lower()], _分母詞[m.group(2).lower()])
    return None


def 分組價(q):
    """K of S's X can be sold for $a each and the rest for $b each ＋ 問 how much will S earn if all N X were sold → N·K·a＋N·(1−K)·b。（train-3036）"""
    if not 開("分組價"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\b([A-Za-z]+(?:[- ][a-z]+)?) of ([A-Z][a-z]+)'s ([a-z]+) (?:can be|could be|are|were|will be) sold (?:for|at) \${N} each,? and the rest (?:for|at) \${N} each\.", s)
    if not m:
        return None
    k = _分(m.group(1))
    if k is None or not 0 < k < 1:
        return None
    P, X = m.group(2), m.group(3)
    mq = re.search(rf"(?i)\bhow much (?:money )?will {P} (?:earn|make|get) if all {N} ([a-z]+) (?:were|are) sold\?$", s)
    if not mq or not _同(mq.group(2), X):
        return None
    if len(_數(s)) != 3 + len(_數(m.group(1))):
        return None
    n = _F(mq.group(1))
    a = n * k
    if a.denominator != 1:
        return None
    v = a * _F(m.group(4)) + (n - a) * _F(m.group(5))
    return _ok(v, [f"短句：{X} 共 {n}；{m.group(1)}＝{a} 本 × ${m.group(4)}", f"短句：其餘 {n - a} × ${m.group(5)}", f"所求：{v}"])


# ───────────────────── 分裝箱 ─────────────────────
def 分裝箱(q):
    """N X in each Y ＋ k Ys of X were delivered ＋ eaten／sold m X ＋ the remaining X are packed into Z of p each ＋ 問 how many Z → (N·k−m)÷p。（train-2865）"""
    if not 開("分裝箱"):
        return None
    s = 正規(q)
    m1 = re.search(rf"(?i)\bthere (?:were|are) {N} ([a-z]+) in each ([a-z]+)\.", s)
    m2 = re.search(rf"(?i)\b{N} ([a-z]+) of ([a-z]+) (?:were|are|was) (?:delivered|brought|sent|shipped)\b", s)
    m3 = re.search(rf"(?i)\b(?:have |had )?(?:eaten|ate|sold|eat|eats|removed|took|taken) {N} ([a-z]+)\.", s)
    m4 = re.search(rf"(?i)\bthe remaining ([a-z]+) are packed into (?:smaller |bigger |larger )?([a-z]+) of {N} each\.", s)
    mq = re.search(r"(?i)\bhow many ([a-z]+)(?: of ([a-z]+))? are there\?$", s)
    if not (m1 and m2 and m3 and m4 and mq):
        return None
    X, Y = m1.group(2), m1.group(3)
    if not (_同(m2.group(2), Y) and _同(m2.group(3), X) and _同(m3.group(2), X) and _同(m4.group(1), X) and _同(mq.group(1), m4.group(2))):
        return None
    if mq.group(2) and not _同(mq.group(2), X):
        return None
    if len(_數(s)) != 4:
        return None
    總 = _F(m1.group(1)) * _F(m2.group(1)) - _F(m3.group(1))
    if 總 < 0:
        return None
    v = 總 / _F(m4.group(3))
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X}＝{m1.group(1)}×{m2.group(1)}−{m3.group(1)}＝{總}", f"所求：{總}÷{m4.group(3)}＝{v} {m4.group(2)}"])


# ───────────────────── 百分比差 ─────────────────────
def 百分比差(q):
    """P1% of the X V O1. P2% V O2. ＋ there are N X ＋ 問 how many more V O_a than O_b → N·(Pa−Pb)。（train-5199）"""
    if not 開("百分比差"):
        return None
    s = 正規(q)
    項 = list(re.finditer(r"(?i)(\d+(?:\.\d+)?)% (?:of the ([a-z]+)(?: in (?:a|the) [a-z]+)? )?([a-z]+) ([A-Za-z ]+?)\.", s))
    if len(項) != 2 or 項[0].group(3).lower() != 項[1].group(3).lower():
        return None
    V = 項[0].group(3).lower()
    X = 項[0].group(2) or 項[1].group(2)
    mt = re.search(rf"(?i)\bthere (?:are|were) {N} ([a-z]+)\b", s)
    if not mt or not X or not _同(mt.group(2), X):
        return None
    mq = re.search(rf"(?i)\bhow many more (?:{X} )?{V} ([A-Za-z ]+?) than ([A-Za-z ]+?)\?$", s)
    if not mq:
        return None
    名 = [m.group(4).strip().lower() for m in 項]
    a, b = mq.group(1).strip().lower(), mq.group(2).strip().lower()
    if a not in 名 or b not in 名 or a == b:
        return None
    if len(_數(s)) != 3:
        return None
    P = {名[i]: _F(項[i].group(1)) / 100 for i in (0, 1)}
    v = _F(mt.group(1)) * (P[a] - P[b])
    if v.denominator != 1 or v < 0:
        return None
    return _ok(v, [f"短句：{X}＝{mt.group(1)}", f"短句：{V} {a}＝{P[a]}；{V} {b}＝{P[b]}", f"所求：{mt.group(1)}×({P[a]}−{P[b]})＝{v}"])


# ───────────────────── 百分比補集反推 ─────────────────────
def 百分比補集反推(q):
    """P% of the X are A and M are B（只列兩類＝分成兩半，補集）＋ 問 how many A → M÷(1−P)×P。（train-1080）"""
    if not 開("百分比補集反推"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\b{N}% of the ([a-z]+) are ([a-z]+) and {N} are ([a-z]+)\.", s)
    if not m or m.group(3).lower() == m.group(5).lower():
        return None
    mq = re.search(r"(?i)\bhow many ([a-z]+) are there\?$", s)
    if not mq or mq.group(1).lower() != m.group(3).lower():
        return None
    if len(_數(s)) != 2:
        return None
    P = _F(m.group(1)) / 100
    if not 0 < P < 1:
        return None
    T = _F(m.group(4)) / (1 - P)
    v = T * P
    if T.denominator != 1 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：{m.group(2)} 只分 {m.group(3)}／{m.group(5)} 兩類（補集）", f"等式：{m.group(5)}＝(1−{P})×T＝{m.group(4)} → T＝{T}",
                   f"所求：{m.group(3)}＝{P}×{T}＝{v}"])


# ───────────────────── 同人兩類合計 ─────────────────────
def 同人兩類合計(q):
    """P has N A X. P has n more／fewer B X than A X（K times as many B X as A X）＋ 問 how many X does P have in total → N＋B。（train-2290）"""
    if not 開("同人兩類合計"):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) != 3:
        return None
    m1 = re.fullmatch(rf"([A-Z][a-z]+) has {N} ([a-z]+) ([a-z]+)\.", 句[0])
    if not m1:
        return None
    P, A, X = m1.group(1), m1.group(3).lower(), m1.group(4)
    m2 = re.fullmatch(rf"(?:He|She|{P}) has (?:{N} (more|fewer) ([a-z]+) {X} than {A} {X}|({_KX}) as many ([a-z]+) {X} as {A} {X})\.", 句[1])
    if not m2:
        return None
    mq = re.fullmatch(rf"(?i)how many {X} does {P} have (?:in total|altogether|in all)\?", 句[2])
    if not mq:
        return None
    n = _F(m1.group(2))
    if m2.group(1):
        B = m2.group(3).lower()
        b = n + _F(m2.group(1)) if m2.group(2) == "more" else n - _F(m2.group(1))
        用 = 2
    else:
        B = m2.group(5).lower()
        k = _K(m2.group(4))
        if k is None:
            return None
        b = k * n
        用 = 1 + len(_數(m2.group(4)))
    if B == A or b < 0 or len(_數(s)) != 用:
        return None
    return _ok(n + b, [f"短句：{A} {X}＝{n}", f"短句：{B} {X}＝{b}", f"所求：{n}＋{b}＝{n + b}"])


# ───────────────────── 分數加入 ─────────────────────
def 分數加入(q):
    """P has N X. K of the X have／are A. … gives P m more A X ＋ 問 how many A X does P have (in total) → N·K＋m。（train-1092）"""
    if not 開("分數加入"):
        return None
    s = 正規(q)
    m1 = re.search(rf"\b([A-Z][a-z]+) has {N} ([a-z]+)\.", s)
    if not m1:
        return None
    P, X = m1.group(1), m1.group(3)
    m2 = re.search(rf"(?i)\b([A-Za-z0-9/]+(?:[- ][a-z]+)?) of the {X} (?:have|are) ([a-z]+(?:-[a-z]+)?)\.", s)
    if not m2:
        return None
    k = _分(m2.group(1))
    if k is None or not 0 < k < 1:
        return None
    A根 = re.sub(r"s$", "", m2.group(2).lower())
    m3 = re.search(rf"(?i)\bgives (?:him|her|{P}) {N} more {re.escape(A根)}s?(?: [a-z]+)? {X}\.", s)
    mq = re.search(rf"(?i)\bhow many {re.escape(A根)}s? {X} does {P} have(?: in total| now| altogether)?\?$", s)
    if not (m3 and mq):
        return None
    if len(_數(s)) != 2 + len(_數(m2.group(1))):
        return None
    a = _F(m1.group(2)) * k
    if a.denominator != 1:
        return None
    v = a + _F(m3.group(1))
    return _ok(v, [f"短句：{X}＝{m1.group(2)}；{m2.group(2)} 的＝{k}×{m1.group(2)}＝{a}", f"短句：又拿到 {m3.group(1)} 個 {A根} {X}", f"所求：{a}＋{m3.group(1)}＝{v}"])


# ───────────────────── 包內分數 ─────────────────────
def 包內分數(q):
    """buys N packs of X ＋ Each pack has M X and K of those X are A ＋ 問 how many A X → N·M·K。（train-106）"""
    if not 開("包內分數"):
        return None
    s = 正規(q)
    m1 = re.search(rf"(?i)\bbuys {N} (packs|boxes|bags|packets) of (?:[a-z]+ )?([a-z]+)\.", s)
    m2 = re.search(rf"(?i)\beach (pack|box|bag|packet) has {N} ([a-z]+) and ({_KX}) of (?:those|these|the|them)(?: ([a-z]+))? are ([a-z]+)\.", s)
    if not (m1 and m2):
        return None
    X = m1.group(3)
    if not (_同(m2.group(1), m1.group(2)) and _同(m2.group(3), X)) or (m2.group(5) and not _同(m2.group(5), X)):
        return None
    k = _K(m2.group(4))
    if k is None or not 0 < k < 1:
        return None
    A = m2.group(6)
    mq = re.search(rf"(?i)\bhow many {A} {X} did (?:he|she|they) get\?$", s)
    if not mq or len(_數(s)) != 2 + len(_數(m2.group(4))):
        return None
    v = _F(m1.group(1)) * _F(m2.group(2)) * k
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X}＝{m1.group(1)}×{m2.group(2)}", f"短句：{A}＝{k}×{_F(m1.group(1)) * _F(m2.group(2))}", f"所求：{v}"])


# ───────────────────── 差額 ─────────────────────
def 差額(q):
    """P wants a X that costs $a, a Y that costs $b, and a Z that costs $c ＋ P already has $M ＋ 問 how much more money does P need → Σ−M。（train-1949）"""
    if not 開("差額"):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) != 3:
        return None
    m1 = re.match(r"([A-Z][a-z]+) (?:wants|wants to buy|needs) ", 句[0])
    if not m1:
        return None
    P = m1.group(1)
    價 = re.findall(rf"(?i)\b(?:an?|1) [a-z ]+? that costs \${N}", 句[0])
    if len(價) < 2 or len(價) != len(_數(句[0])):
        return None
    mh = re.fullmatch(rf"(?:{P}|He|She) (?:already )?has \${N}\.", 句[1])
    mq = re.fullmatch(rf"(?i)how much more money does {P} need\?", 句[2])
    if not (mh and mq):
        return None
    t = sum(_F(x) for x in 價)
    v = t - _F(mh.group(1))
    if v <= 0:
        return None
    return _ok(v, [f"短句：要花＝{'＋'.join(價)}＝{t}", f"短句：已有 {mh.group(1)}", f"所求：{t}−{mh.group(1)}＝{v}"])


族們 = (("百分比補集", 百分比補集), ("率做後剩", 率做後剩), ("關係合計", 關係合計), ("子集之子集", 子集之子集), ("清單合計", 清單合計),
       ("容器乘積", 容器乘積), ("找零", 找零), ("目標平均", 目標平均), ("關係鏈合計", 關係鏈合計), ("缺項補足", 缺項補足),
       ("份數差", 份數差), ("率反推時數", 率反推時數), ("學剩每日", 學剩每日), ("工時件數", 工時件數), ("分組價", 分組價), ("分裝箱", 分裝箱),
       ("百分比差", 百分比差), ("百分比補集反推", 百分比補集反推), ("同人兩類合計", 同人兩類合計), ("分數加入", 分數加入), ("包內分數", 包內分數),
       ("差額", 差額))


def 試(q):
    if "--不要A1四十一樣板" in sys.argv:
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
