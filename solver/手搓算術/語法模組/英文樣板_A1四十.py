# -*- coding: utf-8 -*-
r"""A1 第四十任【新增】：接在 A1三十九 之後（由 英文樣板_A1三十三.試 尾端呼叫），只在英文讀解（含 A1二九～三十九）都拒答時才試；
原本會答的路徑一行不動。每族吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None。
說法對照寫在 英文階梯\說法表.jsonl 的 "線": "A1" 行（族名同下）。共用小工具借 英文樣板_A1三十五／三十八（不另寫一份）。

防線（每族都有）：先把數詞正規成阿拉伯數字；題裡每個數字都要被某個角色吃掉，數字個數對不上就不答。
綁定核對（Codex 15:10 速度面積快驗，本任各族照做）：物（所求的東西＝帳上的東西）、人（率的主人＝所求的主人）、
單位（量綱相乘後要剛好消成所求單位；時間單位只靠 知識庫\換算.json 換）、時點（問的時段＝題目給的時段）對上才答。

族（開關：--不要A1四十<族>；全部：--不要A1四十樣板）
  量綱鏈：N U per/a/each T（速率＝隨時間重複的事件，使用者 09:32）＋ for N T／in N T ＋ 問 how many U／how much money
          → 全部相乘、時間單位查知識庫換成同一單位，量綱要剛好剩所求單位。（train-309、1206、1232、1352）
  率差：A can V a U per T and B can V b U per T ＋ how many more U can A V than B in (an|N) T2／After N T2, how much higher … → (a−b)×時長。
          （train-1372、917）
  單率多段：earns $R per T ＋ worked n1 T on D1, n2 T on D2 and n3 T on D3 → R×Σn。（train-651、1519）
  剩餘鏈：起點（N X／N dozen X／a load of N U；或未知，問 at first／to start）＋ 依句序的拿走事件：
          K of (them|X) → 起點×K；K of the remaining／the rest／what's left → 現帳×K；V N (X)／N X each to k Y → 減數量；
          the rest are/ordered Y → 所求問 Y 就答帳尾。問 left／remaining → 帳尾；If S has M left … at first → 解起點。
          （train-1501、621、1532、474、3473、336、2702、650、344、1533）
"""
import re
import sys
from fractions import Fraction

import 英文樣板_A1三十五 as A35
import 英文樣板_A1三十八 as A38

正規, _數, _F, _同, _單數, _句, _K = A35.正規, A35._數, A35._F, A35._同, A35._單數, A35._句, A35._K
_KX = A35._KRX
N = r"(\d+(?:\.\d+)?)"


def 開(x):
    return "--不要A1四十樣板" not in sys.argv and f"--不要A1四十{x}" not in sys.argv


def _ok(v, 過程, 標=None):
    r = {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}
    if 標:
        r["標記"] = [標]
        r["過程"].insert(-1, 標)
    return r


# ───────────────────── 知識庫 換算（讀表，不寫死）─────────────────────
_圖 = None


def _換算圖():
    """知識庫\\換算.json → {(大, 小): 值}；單列（week→7 day）和合併列（hour=60 minute, minute=60 second, day=24 hour）都讀。"""
    global _圖
    if _圖 is not None:
        return _圖
    import json
    import os
    g = {}
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "知識庫", "換算.json")
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:
        _圖 = {}
        return _圖
    for row in d.get("換算", []) if isinstance(d, dict) else d:
        if not isinstance(row, dict):
            continue
        c = row.get("換算", {})
        值, 單 = str(c.get("值", "")), c.get("單位", "")
        if "=" in 值:
            for 段 in 值.split(","):
                t = 段.strip().split("=")
                if len(t) < 2:
                    continue
                頭 = _u(t[0].strip())
                for x in t[1:]:
                    m = re.match(r"\s*(\d+(?:\.\d+)?) ([a-z]+(?: [a-z]+)?)", x)
                    if m:
                        g[(頭, _u(m.group(2)))] = Fraction(m.group(1))
            continue
        if not 單 or "／" in 單 or not re.fullmatch(r"\d+(?:\.\d+)?", 值):
            continue
        for w in row.get("詞", []):
            if " " not in w:
                g.setdefault((_u(w), _u(單)), Fraction(值))
    _圖 = g
    return g


def _u(w):
    w = w.lower().strip()
    w = {"dollar": "$", "dollars": "$", "hr": "hour", "hrs": "hour", "min": "minute", "mins": "minute", "feet": "foot", "sec": "second", "secs": "second"}.get(w, w)
    return _單數(w) if w != "$" else "$"


def _比值(大, 小):
    """1 大 ＝ ? 小（沿 知識庫 換算 的邊走，最多 4 步；兩個方向都可）；查不到 None。"""
    大, 小 = _u(大), _u(小)
    if 大 == 小:
        return Fraction(1)
    g = _換算圖()
    邊 = {}
    for (a, b), v in g.items():
        邊.setdefault(a, []).append((b, v))
        邊.setdefault(b, []).append((a, 1 / v))
    前 = {大: Fraction(1)}
    層 = [大]
    for _ in range(4):
        新 = []
        for x in 層:
            for y, v in 邊.get(x, []):
                if y not in 前:
                    前[y] = 前[x] * v
                    新.append(y)
        if 小 in 前:
            return 前[小]
        層 = 新
    return None


_時 = ("second", "minute", "hour", "day", "week")


def _是時(u):
    return _u(u) in _時


_非名 = {"If", "How", "What", "The", "A", "An", "He", "She", "It", "They", "His", "Her", "When", "After", "Before", "In", "On", "Calculate",
        "Find", "Each", "Every", "There", "This", "That", "I", "My", "Then", "Last", "Next", "At", "During", "For", "Assuming", "We", "Our",
        "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday", "Their", "Its", "One", "Also", "But", "And", "So",
        "Determine", "Given", "Now", "Today", "Yesterday", "Tomorrow", "Mr", "Mrs", "Ms", "Dr", "While", "Of", "To", "By", "With", "From", "Out"}


def _人名(s):
    return {w for w in re.findall(r"\b[A-Z][a-z]+\b", s) if w not in _非名}


# ───────────────────── 量綱鏈 ─────────────────────
_率RX = rf"(?i)\$(?P<d>{N[1:-1]}) (?:per|a|an|each|every) (?P<dT>[a-z]+)\b|(?P<n>{N[1:-1]}) (?P<U>[a-z]+)(?: of [a-z]+)?(?: (?:per|a|an|each|every) |/)(?P<T>[a-z]+)\b"
_段RX = rf"(?i)\b(?:for|in|after|over) (?P<n>{N[1:-1]}) (?P<T>[a-z]+)\b(?! (?:per|a|an|each|every)\b)"


def 量綱鏈(q):
    """每個量帶單位相乘（速率＝每期重複的事件）；時間單位查 知識庫 換算；量綱要剛好剩所求單位。人只能一個（率的主人＝所求的主人）。"""
    if not 開("量綱鏈"):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) < 2:
        return None
    問 = 句[-1]
    if len(_人名(s)) > 1:
        return None
    # 時點綁定：只在某些日子做（every Monday and Tuesday／weekdays／closed 3 days／every other day）→ 每期不是整期，這族不收
    if re.search(r"(?i)\b(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|weekdays?|weekends?|every other|except|closed|off|holidays?)\b", s):
        return None
    因, 用, 佔 = [], 0, []
    for m in re.finditer(_率RX, s):
        if m.group("d"):
            因.append((_F(m.group("d")), {"$": 1, _u(m.group("dT")): -1}, m.group(0)))
        else:
            U = m.group("U")
            if U.lower() == "times":
                mv = re.search(r"([a-z]+) $", s[:m.start()])
                if not mv:
                    return None
                U = mv.group(1)
            if _u(U) == _u(m.group("T")):
                return None
            因.append((_F(m.group("n")), {_u(U): 1, _u(m.group("T")): -1}, m.group(0)))
        用 += 1
        佔.append((m.start(), m.end()))
    if not 因:
        return None
    for m in re.finditer(_段RX, s):
        if any(a <= m.start() < b for a, b in 佔) or not _是時(m.group("T")) and not re.search(rf"(?i)\b{m.group('T')[:-1]}", " ".join(x[2] for x in 因)):
            continue
        因.append((_F(m.group("n")), {_u(m.group("T")): 1}, m.group(0)))
        用 += 1
    m1 = re.search(r"(?i)\bin (?:an|one|a) (second|minute|hour|day|week)\b", 問)
    if m1:
        因.append((Fraction(1), {_u(m1.group(1)): 1}, m1.group(0)))
    if len(因) < 2 or 用 != len(_數(s)):
        return None
    # 所求
    錢 = re.search(r"(?i)\bhow much (?:money )?(?:will|does|did|do|would|can|could|has|have) [a-z ]*?(?:earn|make|get|collect|receive)\b|\btotal earnings\b|\bhow many dollars\b", 問)
    import 英文樣板_A1四十五 as A45          # A1 第四十五任：所求單位擷取改呼叫共用函式
    mx, _排, _ = A45.所求單位(問, ("how many", "名詞of"))
    if 錢:
        目 = "$"
    elif mx and mx.lower() not in ("dollars", "more", "times"):
        目 = _u(mx)
    else:
        return None
    dim, v = {}, Fraction(1)
    for x, d, _ in 因:
        v *= x
        for k, e in d.items():
            dim[k] = dim.get(k, 0) + e
    dim = {k: e for k, e in dim.items() if e}
    時們 = {k: e for k, e in dim.items() if _是時(k)}
    if 時們:
        if sum(時們.values()) != 0:
            return None
        for k, e in 時們.items():
            r = _比值(k, "second")
            if r is None:
                return None
            v *= r ** e
            del dim[k]
    if len(dim) != 1 or list(dim.values())[0] != 1:
        return None
    剩 = list(dim)[0]
    if 剩 != 目:
        # 物綁定：所求名詞要是「X of N U per T」的 X（an airflow of 10 liters per second）
        if not re.search(rf"(?i)\b{re.escape(目)}s? of \d", s):
            return None
    if v <= 0:
        return None
    return _ok(v, ["短句：" + "；".join(f"{t}（{'·'.join(f'{k}^{e}' for k, e in d.items())}）" for _, d, t in 因),
                   "等式：全部相乘；時間單位查 知識庫 換算 換成 second 消去", f"所求：{v} {剩}"], "【量綱鏈】")


# ───────────────────── 率差 ─────────────────────
def 率差(q):
    if not 開("率差"):
        return None
    s = 正規(q)
    句 = _句(s)
    問 = 句[-1]
    率們 = list(re.finditer(rf"\b([A-Z][a-z]+)(?:'s [a-z]+)? (?:can |could )?([a-z]+) (?:at )?{N} ([a-z]+)(?:/| per | a | an | each )([a-z]+)\b", s))
    if len(率們) != 2:
        return None
    (A, vA, a, UA, TA), (B, vB, b, UB, TB) = (m.groups() for m in 率們)
    if A == B or _u(UA) != _u(UB) or _u(TA) != _u(TB) or not _是時(TA):
        return None
    m = re.fullmatch(rf"(?i)how many more ([a-z]+) (?:can|could|will|does|do) ([A-Z][a-z]+) [a-z]+ than ([A-Z][a-z]+)(?: does| can)? in (an|a|one|{N[1:-1]}) ([a-z]+)\?", 問)
    mh = re.fullmatch(rf"After {N} ([a-z]+), how much (higher|farther|further) will ([A-Z][a-z]+) be than ([A-Z][a-z]+)\?", 問)
    if m:
        U, P, Q, n, T = m.groups()
        if _u(U) != _u(UA):
            return None
        n = Fraction(1) if n.lower() in ("an", "a", "one") else _F(n)
    elif mh:
        n, T, _, P, Q = mh.groups()
        n = _F(n)
        if _比值(UA, "inch") is None and _比值(UA, "meter") is None and _u(UA) not in ("meter", "kilometer", "mile", "foot"):
            return None
    else:
        return None
    if {P, Q} != {A, B}:
        return None
    if len(_數(s)) != 2 + len(_數(問)):
        return None
    k = _比值(T, TA)
    if k is None:
        return None
    r = {A: _F(a), B: _F(b)}
    v = (r[P] - r[Q]) * n * k
    if v <= 0:
        return None
    return _ok(v, [f"短句：{A} 每 {TA} {a} {UA}；{B} 每 {TA} {b} {UB}", f"短句：時長＝{n} {T}＝{n * k} {TA}（知識庫 換算）",
                   f"所求：({r[P]}−{r[Q]})×{n * k}＝{v}"])


# ───────────────────── 單率多段 ─────────────────────
def 單率多段(q):
    if not 開("單率多段"):
        return None
    s = 正規(q)
    if len(_人名(s)) > 1:
        return None
    問 = _句(s)[-1]
    mr = list(re.finditer(rf"(?i)\b(?:earns|makes|is paid|gets paid|gets|charges|earned|made) \${N} (?:per|an|a) ([a-z]+)\b", s))
    if len(mr) != 1:
        return None
    R, T = _F(mr[0].group(1)), mr[0].group(2)
    段 = list(re.finditer(rf"\b{N} ({T}s?) on ([A-Z][a-z]+)\b", s))
    if len(段) < 2 or len(_數(s)) != 1 + len(段):
        return None
    if not re.search(r"(?i)\bhow much (?:money )?(?:did|does|will|has) (?:she|he|[A-Z][a-z]+) (?:earn|make|made|earned)\b", 問):
        return None
    日 = [m.group(3) for m in 段]
    問日 = re.findall(r"\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b", 問)
    if 問日 and set(問日) != set(日):
        return None
    Σ = sum(_F(m.group(1)) for m in 段)
    v = R * Σ
    return _ok(v, [f"短句：每 {T} ${R}", "短句：" + "＋".join(f"{m.group(1)}({m.group(3)})" for m in 段) + f"＝{Σ} {T}", f"所求：{R}×{Σ}＝{v}"])


# ───────────────────── 剩餘鏈 ─────────────────────
_拿 = r"(?:gave|gives|give|ate|eats|eat|used|uses|use|sold|sells|sell|lost|loses|lose|took|takes|take|removed|removes|scare|scares|scared|spent|spends|unloaded|ordered|walk out|walked out|quit|quits|catches|caught|eaten|given away|gives away|gave away|tore off|tears off|tore|broke|breaks)"
_剩詞 = r"(?:the remaining(?: (?!to\b|for\b|from\b|in\b|on\b|at\b|by\b|with\b|were\b|are\b|is\b|was\b)[a-z]+)?|the remainder|the rest|what's left|what is left|the [a-z]+ left)"


def _物合(w, 別):
    """物綁定：w 就是帳上的物，或帳上的物屬於 w（seagull 屬於 bird，查 常識\\集合.屬於）。"""
    u = _u(w)
    if u in 別:
        return True
    try:
        import os
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "常識")
        if p not in sys.path:
            sys.path.insert(0, p)
        import 集合 as C
        return any(C.屬於(x, u).get("值") == 1 for x in 別 if x not in ("weight", "load"))
    except Exception:
        return False


_分母 = {"half": 2, "halves": 2, "third": 3, "fourth": 4, "quarter": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10}
_分子 = {"one": 1, "a": 1, "an": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
_KX2 = rf"(?:(?:one|a|two|three|four|five|six|seven|eight|nine)[- ](?:{'|'.join(_分母)})s?|{_KX})"


def _K2(w):
    """分數詞：two-fifths／one-sixth／three-quarters …（A35._K 沒收的分母也收）；其餘交 A35._K。"""
    m = re.fullmatch(rf"(?i)(one|a|an|two|three|four|five|six|seven|eight|nine)[- ]({'|'.join(_分母)})s?", w.strip())
    if m:
        return Fraction(_分子[m.group(1).lower()], _分母[m.group(2).lower()])
    return _K(w)


_停 = {"on", "in", "at", "to", "for", "that", "which", "and", "with", "of", "from", "by", "the", "a", "an", "is", "are", "was", "were", "each", "both", "all"}


def _物詞(t):
    """數字後的名詞組 → (中心詞, 全部詞)：3 個字內第一個複數字是中心（100 gummy bear candies → candy）；沒有複數就取第一個字。"""
    詞 = []
    for w in re.findall(r"[a-z]+", t.lower())[:3]:
        if w in _停:
            break
        詞.append(w)
        if w.endswith("s") and not w.endswith("ss"):
            break
    if not 詞:
        return None, set()
    return _u(詞[-1] if 詞[-1].endswith("s") else 詞[0]), {_u(w) for w in 詞}


def 剩餘鏈(q):
    """帳＝a·S＋b（S＝起點；給了數就是常數）。依句序扣：K of them／X → K×起點；K of the remaining → K×現帳；拿 N (X) → 減 N。
    問 left／remaining／currently have → 帳尾；If S has M left … start with／at first → 解 S。the rest are Y ＋ 問 Y → 帳尾。"""
    if not 開("剩餘鏈"):
        return None
    s = 正規(q)
    if _比值("dozen", "個") == 12:
        s = re.sub(r"(?i)\b(\d+) dozens? (?:of )?([a-z]+)", lambda m: f"{int(m.group(1)) * 12} {m.group(2)}", s)
    s = re.sub(r"(?i)\b(Of (?:the remaining|the rest|what's left)(?: ones)?), ", r"\1 ", s)
    # 時點標記（after 1 hour of teaching／at 7 AM）不是帳上的量：換成無數字的時點詞，不進數字核對
    s = re.sub(r"(?i)\b(after|at) \d+(?::\d\d)?( (?:hours?|minutes?)\b| ?(?:AM|PM)\b)", r"\1 某時\2", s)
    句 = _句(s)
    if len(句) < 2:
        return None
    問 = 句[-1]
    條 = None
    mc = re.fullmatch(r"(?i)if (.+?), (how .+)", 問)
    if mc:
        條, 問 = mc.group(1), mc.group(2)
    import 英文樣板_A1四十五 as A45          # A1 第四十五任：所求單位擷取改呼叫共用函式（插入語 , in X, 剝掉）
    mu, _排, 問 = A45.所求單位(問, ("插入",))
    單問 = _u(mu) if mu else None
    用 = 0
    頭 = 句[0]
    主人m = re.match(r"([A-Z][a-z]+)\b", 頭)
    主人 = 主人m.group(1) if 主人m and 主人m.group(1) not in _非名 else None
    起, X, 別 = None, None, set()
    mb = None
    尾 = 0
    # N bags of X. Each bag has M X → 起點＝N×M（兩句併成一句）
    mbag = re.search(rf"(?i)\b{N} (bags|boxes|packs|packages|cartons|crates|jars) of ([a-z ]+?)\.$", 頭)
    if mbag and len(句) > 2:
        me = re.fullmatch(rf"(?i)each (?:{mbag.group(2)[:-1]}|one) (?:has|contains|holds|had|contained|held) {N} ([a-z]+)\.", 句[1])
        if me and _同(me.group(2), mbag.group(3).split()[-1]):
            頭 = f"had {_F(mbag.group(1)) * _F(me.group(1))} {me.group(2)}."
            句 = [頭] + 句[2:]
            用 = -1                                    # 兩個數（袋數、每袋）併成一個起點：數字核對補 1
    m = re.search(rf"(?i)\b(?:a|the) (load|weight|total) of {N} ([a-z]+)\b", 頭)
    if m:
        起, X, 別, 尾 = _F(m.group(2)), _u(m.group(3)), {m.group(1).lower(), _u(m.group(3))}, m.end()
    else:
        m = re.search(rf"(?i)\b(?:has|had|have|bought|ordered|owns|got|received|baked|picked|collected|of (?:his|her|their)|out of the) (?:a [a-z ]+ of )?{N}(?: |-)", 頭) or \
            re.search(rf"(?i)^(?:there (?:are|were)|in the [a-z]+ of|[a-z ]+ with) {N} ", 頭)
        if m:
            X, 別 = _物詞(頭[m.end():])
            if X is None:
                return None
            起, 尾 = _F(m.group(1)), m.end()
            mm = re.match(r"([a-z]+) ([a-z]+)", 頭[m.end():])
            if 頭[m.end() - 1] == "-" and mm:          # 20-meter rope：量＝20 meter，物＝rope
                別.add(_u(mm.group(2)))
            mb = re.search(rf"(?i)\b(?:each|both|all) (?:cut into|with|containing|has|have) {N} ([a-z]+)\b", 頭)
            if mb:
                起, X, 別, 尾 = 起 * _F(mb.group(1)), _u(mb.group(2)), {_u(mb.group(2))}, mb.end()
    事前 = []
    if 起 is not None:
        併 = 用 == -1
        用 = 2 if mb else 1
        S0 = (Fraction(0), 起)                        # 帳＝a·S＋b，起點已知 → a＝0
        if len(_數(頭)) != 用 + len(_數(頭[尾:])):
            return None
        用 += 1 if 併 else 0
        if re.match(r"(?i)of (?:his|her|their)", m.group(0)):
            mk0 = re.search(rf"(?i)\b({_KX2}) $", 頭[:m.start()])
            if not mk0 or _K2(mk0.group(1)) is None:
                return None
            事前 = [mk0.group(1) + " of them"]
            用 += len(_數(mk0.group(1)))
        文 = " ".join(事前 + [頭[尾:]] + 句[1:-1] + ([條] if 條 else []))
    else:
        # 起點沒給：條件句 there were N X 給起點，或起點未知（S）
        if 條:
            mt = re.fullmatch(rf"(?i)there (?:are|were) {N} (.+)", 條.strip()) or re.fullmatch(rf"(?i){N} (.+?) (?:show up|showed up|arrive|arrived|came)\b.*", 條.strip())
            if mt:
                X, 別 = _物詞(mt.group(2))
                起 = _F(mt.group(1))
                用 = 1
                條 = None
        if 起 is None:
            mx = re.search(r"(?i)\b(?:his|her|their|a (bag|box|jar) of) ([a-z]+)\b", 頭)
            if not mx:
                return None
            X, 別 = _u(mx.group(2)), {_u(mx.group(2))} | ({mx.group(1).lower()} if mx.group(1) else set())
        文 = " ".join(句[:-1] + ([條] if 條 else []))
        S0 = (Fraction(0), 起) if 起 is not None else (Fraction(1), Fraction(0))
    if X is None or X in ("time", "year", "month", "week", "day", "hour", "minute", "dollar", "$", "percent", "more", "less"):
        return None
    if X in ("pound", "ton", "kilogram", "ounce"):
        別 |= {"weight", "load"}
    if 單問 and 單問 not in 別:                       # 單位綁定：問 in pounds 要是帳上的單位
        return None
    a, b = S0
    子們 = [x.strip() for x in re.split(r"(?i)(?:[.,;]\s*(?:and\s+)?(?:then\s+)?|\s+and\s+(?=(?:he|she|they|then|also|[a-z]+ (?:of|the)|\d))|\s+then\s+)", 文) if x.strip()]
    步 = [f"起點＝{起 if 起 is not None else 'S'} {X}"]
    其餘標, 末 = None, None
    拿數 = 0
    for 子 in 子們:
        子 = re.sub(r"(?i)^(?:of course|also)\s+", "", 子.strip().rstrip("."))
        mL = re.fullmatch(rf"(?i)(?:he|she|they|[A-Z][a-z]+) (?:has|have|had|is left with|was left with|were left with) {N}(?: [a-z]+)? left(?: [a-z ]+)?", 子)
        if mL and 起 is None:
            末 = _F(mL.group(1))
            用 += 1
            continue
        if not re.search(r"\d|half|third|quarter|fourth|fifth|sixth|rest|remain", 子, re.I):
            continue
        mr = re.fullmatch(r"(?i)the rest (?:are|were|is|was|ordered|went to|will be|are all) (.+)", 子)
        if mr:
            其餘標 = mr.group(1).lower()
            continue
        mk2 = re.match(rf"(?i)of {_剩詞}(?: ones)?,? (?:(?:he|she|they) )?(?:[a-z]+ ){{0,2}}({_KX2})\b", 子)
        mk = re.search(rf"(?i)\b({_KX2}) (?:of )?({_剩詞}|them|it|his [a-z]+|her [a-z]+|the [a-z]+|its [a-z]+)?", 子)
        if mk2:
            p, of, kx = _K2(mk2.group(1)), "the remaining", mk2.group(1)
            後 = 子[mk2.end():]
        elif mk and _K2(mk.group(1)) is not None and _K2(mk.group(1)) < 1:
            p, of, kx = _K2(mk.group(1)), (mk.group(2) or "").lower(), mk.group(1)
            名 = re.match(r"(?:the remaining|the|his|her|its) ([a-z]+)$", of)
            if 名 and 名.group(1) not in ("remainder", "rest", "remaining") and not _物合(名.group(1), 別):
                return None
            後 = 子[mk.end():]
        else:
            ma = re.search(rf"(?i)\b(?:gave (?:him|her|them) another|gives (?:him|her|them) another|got another|received another|bought another|found another|found|got|received|bought) {N} (?:more )?([a-z]+)\b", 子)
            主 = 子[:ma.start()].strip().lower() if ma else ""
            給 = bool(ma) and ma.group(0).lower().startswith(("gave", "gives"))
            if 給 and (not 主 or 主 in ("he", "she", "they") or 主 == (主人 or "").lower()):
                ma = None                          # 人綁定：「S gave her another N」的 S 要是別人，帳主自己給出去不是加入
            if ma and len(_數(子)) == 1 and _物合(ma.group(2), 別) and not re.search(rf"(?i)\b{_拿}\b", 子[:ma.start()]):
                b += _F(ma.group(1))              # 加入（another N X）：帳增加
                用 += 1
                拿數 += 1
                步.append(f"＋ {ma.group(1)}")
                continue
            # A1 第四十六任【改動】（主 agent 急件；NIM 讀英文二十-MiaLeo-還一部分 Zoe：Later the customer gave 4 cupcakes back to her. 舊答 24、應 32）：
            # 別人「gave／returned／brought N X back (to him／her／帳主)」＝還回來，帳增加；帳主自己 gave back → 照舊拒。環境變數 A1四十六=0 → 舊版
            if __import__("os").environ.get("A1四十六") != "0" and re.search(r"(?i)\bback\b|\breturned\b", 子):
                mback = re.search(rf"(?i)\b(?:gave|gives|returned|returns|brought|brings|handed|hands) (?:back )?{N} (?:more )?([a-z]+)?\b(?: back)?(?: to (him|her|them|[A-Z][a-z]+))?", 子)
                主b = re.sub(r"^(?:later|then|afterwards?|after that|next|finally),? ", "", 子[:mback.start()].strip().lower()) if mback else ""
                收 = (mback.group(3) or "").lower() if mback else ""
                if (mback and len(_數(子)) == 1 and 主b and 主b not in ("he", "she", "they") and 主b != (主人 or "").lower()
                        and (not 收 or 收 in ("him", "her", "them") or 收 == (主人 or "").lower())
                        and (mback.group(2) is None or _物合(mback.group(2), 別))):
                    b += _F(mback.group(1))
                    用 += 1
                    拿數 += 1
                    步.append(f"＋ {mback.group(1)}（{主b} 還回來）")
                    continue
                if mback and 主b and 主b not in ("he", "she", "they") and 主b != (主人 or "").lower():
                    return None                    # 別人還回、但收的人／物讀不出 → 拒，不准當成扣掉；帳主自己 gave back → 照舊扣
            mn = re.search(rf"(?i)\b{_拿} (?:his |her |their )?(?:[a-z]+ )?(?:\d+ [a-z]+ {N} ([a-z]+) each|{N}(?: ([a-z]+))?)\b", 子)
            mp =re.search(rf"(?i)\b(?:only )?{N} ([a-z]+) (?:were|was) (?:used|eaten|sold|lost|broken|given away|taken)\b", 子)
            if not mn and mp and _物合(mp.group(2), 別) and len(_數(子)) == 1:
                b -= _F(mp.group(1))              # 被動：N X were used
                用 += 1
                拿數 += 1
                步.append(f"− {mp.group(1)}")
                continue
            if not mn:
                return None
            if "--不要讀解_三二他人給" not in sys.argv:
                # 讀英文三二【改動】舊路錯答（Mia had 30 stickers … Her friend gave 8 stickers to Tom → 被扣到 Mia 身上）：
                #   給出／賣出類（gave／sold）的主詞是別人（her friend、另一個大寫名）→ 不是帳主的事件 → 拒，不准扣。--不要讀解_三二他人給
                主n = re.sub(r"(?i)^(?:later|then|afterwards?|after that|next|finally|also|on [a-z]+|in the [a-z]+),? ", "", 子[:mn.start()].strip()).strip()
                if re.match(r"(?i)(?:gave|gives|give|sold|sells|sell|given away|gives away|gave away)\b", mn.group(0)) and 主n and \
                        (re.fullmatch(r"(?i)(?:his|her|their|a|the) [a-z]+(?: [a-z]+)?", 主n) and not re.search(rf"(?i)\b{re.escape(主n.split()[-1])}\b", 頭)
                         or (re.fullmatch(r"[A-Z][a-z]+", 主n) and 主n != (主人 or "") and 主n.lower() not in ("he", "she", "they"))):
                    return None
            if mn.group(1):          # give his 3 siblings 10 candies each
                k前 = re.search(rf"(?i)\b{N} [a-z]+ {re.escape(mn.group(1))} {re.escape(mn.group(2))} each", 子)
                if not k前 or not _物合(mn.group(2), 別):
                    return None
                減 = _F(k前.group(1)) * _F(mn.group(1))
                b -= 減
                用 += 2
                拿數 += 1
                步.append(f"− {k前.group(1)}×{mn.group(1)}＝{減}（each）")
                continue
            if mn.group(4) and not _物合(mn.group(4), 別) and mn.group(4).lower() not in ("of", "from", "to"):
                return None
            if len(_數(子)) != 1:
                return None
            b -= _F(mn.group(3))
            用 += 1
            拿數 += 1
            步.append(f"− {mn.group(3)}")
            continue
        if p is None or p >= 1 or re.search(r"\d", 後):
            return None
        數變 = any(re.fullmatch(r"[＋−] [\d./]+", x) or "（each）" in x for x in 步[1:])
        if re.search(r"remain|rest|left", of) or 數變:      # 帳被加／減過數量後，K of her X／them 指的是現帳
            步.append(f"− {p}×現帳")
            a, b = a * (1 - p), b * (1 - p)
        else:
            if 起 is None and 拿數:
                return None
            步.append(f"− {p}×起點")
            a, b = a - p * S0[0], b - p * S0[1]
        用 += len(_數(kx))
        拿數 += 1
        if len(_數(子)) != len(_數(kx)):
            return None
    # 問句裡「the N deliveries」＝事件數（時點綁定）
    for mq in re.finditer(r"(?i)\bthe (\d+) [a-z]+\b", 問):
        if int(mq.group(1)) == 拿數:
            用 += 1
    if 拿數 < 2 or 用 != len(_數(s)):
        return None
    if 起 is None:
        if 末 is None or a == 0:
            return None
        if not re.search(r"(?i)\b(?:start(?:ed)? with|at first|to start|in the beginning|originally|at the start)\b", 問):
            return None
        S = (末 - b) / a
        if S <= 0 or S.denominator != 1:
            return None
        return _ok(S, ["短句：" + "；".join(步), f"等式：{a}·S＋{b}＝{末}", f"所求：S＝{S}"])
    cur = b
    ml = re.fullmatch(rf"(?i)how (?:many|much)(?: ([a-z]+))?(?: [a-z]+)*? (?:are|is|were|was|does|do|did|will)(?: [a-z]+)*? (?:left|remaining|remained|left over|unused)(?: [a-z0-9 ,-]+)?\?", 問) or \
        re.fullmatch(r"(?i)how many ([a-z]+) (?:are|were) remaining\?", 問) or \
        re.fullmatch(r"(?i)how many ([a-z]+) (?:does|do) (?:he|she|they|[A-Z][a-z]+) (?:currently have|have now|now have)\?", 問)
    if ml:
        if ml.group(1) and ml.group(1).lower() not in ("more",) and not _物合(ml.group(1), 別) and ml.group(1).lower() not in ("weight",):
            return None
    elif 其餘標:
        詞 = [w for w in re.findall(r"[a-z]+", 其餘標) if len(w) > 3 and w not in ("with", "their", "from", "doing")]
        if not 詞 or not all(w in 問.lower() for w in 詞[:2]) or not re.match(r"(?i)how many\b", 問):
            return None
    else:
        return None
    if cur < 0 or (cur.denominator != 1 and X not in ("$", "pound", "liter", "gallon", "meter", "foot", "kilogram", "ton")):
        return None
    return _ok(cur, ["短句：" + "；".join(步), f"所求：帳尾＝{cur}"])


# ───────────────────── 利潤反推（主 agent 手拆 train-2155）─────────────────────
def 利潤反推(q):
    """S needs to sell N X at $P per X to make $R in profit ＋ How much did S buy each X for?
    → 常識預設 關係「利潤」：利潤＝收入−成本 → 成本＝N·P−R；每件成本＝成本÷N。物綁定：賣的 X＝問的 each X。"""
    if not 開("利潤反推"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\b(?:sell|sells|sold) {N} ([a-z]+) (?:at|for) \${N} (?:per|each|a|an) ([a-z]+) to (?:make|earn|get) \${N} (?:in |of )?profit\b", s)
    mq = re.search(r"(?i)\bhow much did (?:she|he|they|[A-Z][a-z]+) (?:buy|pay for|purchase) each ([a-z]+)(?: for)?\?$", s)
    if not m or not mq or not (_同(m.group(2), m.group(4)) and _同(m.group(2), mq.group(1))):
        return None
    if len(_數(s)) != 3:
        return None
    try:
        import os
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "常識")
        if p not in sys.path:
            sys.path.insert(0, p)
        import 常識預設 as CD
        式 = (CD.關係("利潤") or {}).get("式", {}).get("利潤")
    except Exception:
        式 = None
    if 式 != "收入-成本":
        return None
    n, P, R = _F(m.group(1)), _F(m.group(3)), _F(m.group(5))
    收 = n * P
    本 = 收 - R
    v = 本 / n
    if v <= 0:
        return None
    return _ok(v, [f"短句：收入＝{n}×{P}＝{收}", f"常識：利潤＝收入−成本（常識預設.json 利潤）→ 成本＝{收}−{R}＝{本}", f"所求：每 {m.group(2)} 成本＝{本}÷{n}＝{v}"])


# ───────────────────── 總和倍數（主 agent 手拆 train-6269）─────────────────────
_倍1 = rf"(?i)\b(?:the )?([a-z]+) are ({_KX2}) as many as (?:the )?([a-z]+)\b"
_倍2 = rf"(?i)\b({_KX2}) as many (?:([a-z]+) [a-z]+|([a-z]+)) (?:as|than) (?:there are )?(?:the )?([a-z]+)\b"


def 總和倍數(q):
    """整體 T（has T items／hold T fruit altogether／there are T members）＝ A＋B＋其他；A＝K·B（A are K times as many as B／K times as many A as/than B）
    ＋ there's one C（其他）→ 解 B＝(T−其他)/(K＋1)。物綁定：A、B 都不是整體名詞；問的是 A 或 B。"""
    if not 開("總和倍數"):
        return None
    s = 正規(q)
    s = re.sub(r"(?i)\bthere's (?:a|an|one) ", "there's 1 ", s)
    if len(_人名(s)) > 1:
        return None
    問 = _句(s)[-1]
    mh = re.search(r"(?i)(?:^|, )(how many [^,]+\?)$", 問)
    if not mh:
        return None
    問 = mh.group(1)
    r1, r2 = re.search(_倍1, s), re.search(_倍2, s)
    if r1:
        A, kx, B = r1.group(1), r1.group(2), r1.group(3)
    elif r2:
        kx, A, B = r2.group(1), r2.group(2) or r2.group(3), r2.group(4)
    else:
        return None
    K = _K2(kx)
    if K is None or K <= 1:
        return None
    mt = re.search(rf"(?i)\b(?:has|have|had|holding|hold|holds|there are|there were|are) {N} (?!times\b)([a-z]+)\b", s)
    if not mt:
        return None
    T, W = _F(mt.group(1)), _u(mt.group(2))
    if W in (_u(A), _u(B)):
        return None
    其他 = [(_F(x), y) for x, y in re.findall(r"(?i)\bthere's (\d+) ([a-z]+)", s)]
    if len(_數(s)) != 1 + len(_數(kx)) + len(其他):
        return None
    mq = re.match(r"(?i)how many ([a-z]+)(?: ([a-z]+))?", 問)
    要 = _u(mq.group(1))
    if 要 not in (_u(A), _u(B)):
        return None
    if mq.group(2) and mq.group(2).lower() not in ("are", "were", "is", "there", "does", "do", "did") and _u(mq.group(2)) != W:
        return None
    Σ他 = sum(x for x, _ in 其他)
    b = (T - Σ他) / (K + 1)
    if b <= 0 or b.denominator != 1:
        return None
    v = b if 要 == _u(B) else K * b
    return _ok(v, [f"短句：整體 {W}＝{T}", f"短句：{A}＝{K}×{B}" + (f"；其他＝{Σ他}" if 其他 else ""),
                   f"等式：{B}＋{K}·{B}＋{Σ他}＝{T} → {B}＝{b}", f"所求：{要}＝{v}"])


# ───────────────────── 兩期倍量 ─────────────────────
def 兩期倍量(q):
    """S V N U (時段1)。(S 或 P) V K times as many／twice as many (U) (時段2)。＋ 問 total／in 2 U／combined → N＋K·N。
    第二句省略的量＝第一句的量（同物同單位）；第二句不能有別的數字。「K times more」照 A1三十五 倍速工時 的讀法＝K 倍。"""
    if not 開("兩期倍量"):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) != 3:
        return None
    一, 二, 問 = 句
    同期 = re.search(r"(?i)\bin the same (?:period|time|time period)\b", 二)
    一淨 = re.sub(r"(?i)\b(?:in|over) \d+ (?:years?|months?|weeks?|days?)\b", "", 一) if 同期 else 一
    m1 = list(re.finditer(rf"(?i)\b{N} ([a-z]+(?: [a-z]+){{0,2}})\b", 一淨))
    if len(m1) != 1 or len(_數(一淨)) != 1:
        return None
    n = _F(m1[0].group(1))
    mo = re.match(r"([a-z]+) of ([a-z]+)", m1[0].group(2))
    物詞 = {_u(mo.group(1)), _u(mo.group(2))} if mo else _物詞(m1[0].group(2))[1]
    物 = m1[0].group(2)
    頭物 = 物詞 if 物詞 and not any(_是時(w) for w in 物詞) else None
    m2 = re.search(rf"(?i)\b({_KX2}) (?:as many|as much)(?: ([a-z]+(?: [a-z]+)*?))?(?: as [A-Z][a-z]+| as (?:he|she|they) did)?(?: (?:the following|the next|this|in the same|that|a) [a-z]+)?\.?$", 二) or \
        re.search(rf"(?i)\b({_KX2}) (?:as high|as far|as long)\.?$", 二) or \
        re.search(rf"(?i)\b({_KX2}) more(?: ([a-z]+(?: [a-z]+)*?))?(?: (?:the following|the next|this|that|a) [a-z]+)?\.?$", 二)
    if not m2:
        return None
    K = _K2(m2.group(1))
    if K is None or K <= 0 or K == 1:
        return None
    if len(_數(二)) != len(_數(m2.group(1))):
        return None
    if m2.lastindex and m2.lastindex >= 2 and m2.group(2):
        二物 = m2.group(2).split()[0]
        if 二物.lower() not in ("the", "in", "a", "this", "that") and 頭物 and _u(二物) not in 頭物:
            return None
    合 = re.search(r"(?i)\b(?:total|combined|altogether|together|in (?:the )?(?:2|both) [a-z]+|in all)\b", 問)
    if not 合 or re.search(r"(?i)\bhow many more\b|\bthan\b|\bper\b|\beach\b", 問):
        return None
    # 問句物綁定：問 how many X 的 X 要是第一句的物
    import 英文樣板_A1四十五 as A45          # A1 第四十五任：所求單位擷取改呼叫共用函式
    mqx, _排, _ = A45.所求單位(問, 後="", 錨=True)
    if mqx and 頭物 and _u(mqx) not in 頭物:
        return None
    if len(_數(s)) != len(_數(一)) + len(_數(m2.group(1))) + len(re.findall(r"(?i)\b(?:in )?the 2 [a-z]+|\bin 2 [a-z]+", 問)):
        return None
    v = n + K * n
    return _ok(v, [f"短句：第一份＝{n} {物}", f"短句：第二份＝{K}×{n}＝{K * n}（省略的量＝第一句的量）", f"所求：合計＝{v}"])


族們 = (("量綱鏈", 量綱鏈), ("率差", 率差), ("單率多段", 單率多段), ("剩餘鏈", 剩餘鏈), ("利潤反推", 利潤反推), ("總和倍數", 總和倍數),
       ("兩期倍量", 兩期倍量))


def 試(q):
    if "--不要A1四十樣板" in sys.argv:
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
