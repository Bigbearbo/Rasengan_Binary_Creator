# -*- coding: utf-8 -*-
r"""A1 第三十七任【新增】：接在 A1三十六 之後（由 英文樣板_A1三十三.試 尾端呼叫），只在英文讀解（含 A1二九～三十六）都拒答時才試；
原本會答的路徑一行不動。每族吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None。
說法對照寫在 英文階梯\說法表.jsonl 的 "線": "A1" 行（族名同下）。共用小工具借 英文樣板_A1三十五／三十六（正規、_數、_K、_句、_解一）。

防線（每族都有）：先把數詞正規成阿拉伯數字；題裡每個數字都要被某個角色吃掉，數字個數對不上就不答。

族（開關：--不要A1三十七<族>；全部：--不要A1三十七樣板）
  部分補集：整體 N X ＋ 子集（P% of the X were A／K were A X／M A X）＋ 問另一邊。另一邊＝二分屬性（知識庫\二分屬性.json，
           經 英文讀解._二分對 查，不寫死）、the rest、或 did not V at all（列出的子集全扣）；子集再分（P% of the A …）照鏈。（1041、1702、2889、1529）
  清單合計：N X for/at/that cost $P each 的清單 Σ ＋ 一次性服務費（For $F they will …，If … agrees）→ 合計；
           或 minimum purchase of $M ＋ how much more → M − Σ。（2862、1677）
  關係網：每個東西一個變數；A is N U ADJer than B／K times as many X as Y／K times the size of／worth $N less than B's amount／
           twice the amount B received ＋ 已知（If A is N U ADJ）→ 解聯立問一個或 together 總和；拼錯 in→is 記【猜：拼字】。（6381、1807、2426）
  每日倍增：On the first day, N X ＋ each day K times as many as the day before ＋ for D days → Σ N·K^i【時間軸模擬】。（1538）
  乘積速率：N rows of X with M Y in each row ＋ took H hours ＋ how many X each hour → N·M÷H。（4926）
  等量分送：equal number of A and B ＋ had N A ＋ gave a A and b B to each of K friends ＋ how many A and B left → 2N − K(a+b)。（436）
  繞圈合計：circuit N U long ＋ runs it a times in the morning and b times in the afternoon ＋ during a week → (a+b)·N·7（週＝7 天查 知識庫 換算）。（3178）
"""
import re
import sys
from fractions import Fraction

import 英文樣板_A1三十五 as A35
import 英文樣板_A1三十六 as A36

正規, _數, _F, _K, _K數, _同, _句, _單數 = A35.正規, A35._數, A35._F, A35._K, A35._K數, A35._同, A35._句, A35._單數
_R, _解一, _sp = A36._R, A36._解一, A36._sp
N = r"(\d+(?:\.\d+)?)"
_KX = A35._KRX


def _開(x):
    return "--不要A1三十七樣板" not in sys.argv and f"--不要A1三十七{x}" not in sys.argv


def _ok(v, 過程, 標=None):
    r = {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}
    if 標:
        r["標記"] = [標]
        r["過程"].insert(-1, 標)
    return r


def _二分另(a):
    """a 的二分屬性另一邊（知識庫\\二分屬性.json，經 英文讀解._二分對）；不是二分值 → None。"""
    try:
        import 英文讀解 as ER
        對 = ER._二分對(a.lower())
    except Exception:
        return None
    if not 對:
        return None
    return set(對[1])


# ───────────────────── 部分補集 ─────────────────────
def 部分補集(q):
    if not _開("部分補集"):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) < 2:
        return None
    問 = 句[-1]
    事 = 句[:-1]
    mc = re.fullmatch(r"(?i)(?:if )?(.+?), (how many\b.+)", 問)
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    子們 = []
    for st in 事:
        子們 += [x.strip() for x in re.split(r"(?i),? and (?=(?:\d|the rest|[A-Z]))|\. ", st.rstrip(".")) if x.strip()]
    全, X = None, None
    部 = {}                 # 名 → 值（相對全體的絕對量，sympy 式）
    父 = {}                 # 名 → 所屬集合名（None＝全體）
    用 = 0
    sp = _sp()
    T = sp.Symbol("T")
    剩名 = None
    for 子 in 子們:
        # 整體
        m = re.search(rf"(?i)(?:to|invited|of (?:her|his|their|the)|had|has) {N} ([a-z]+)\b", 子) if 全 is None else None
        m = m or (re.fullmatch(rf"(?i)(?:if )?the total number of ([a-z]+) (?:were|was|is|are) {N}", 子) if 全 is None else None)
        m = m or (re.fullmatch(rf"(?i){N} ([a-z]+) live in [a-z ]+", 子) if 全 is None else None)
        if m and not re.search(r"(?i)%|percent|/\d", 子):
            g = m.groups()
            if g[0].replace(".", "").isdigit():
                全, X = _F(g[0]), g[1]
            else:
                全, X = _F(g[1]), g[0]
            用 += 1
            continue
        if 全 is None:
            if re.search(r"\d", 子):
                return None
            continue
        # 子集：P% of the X were A／K were A X／P% of the X V with a W response
        m = re.fullmatch(rf"(?i)(?:if )?({_KX}) (?:of (?:the|them|these|those) ?([a-z]+ )?(?:population )?)?(?:were|are|was|is) ([a-z]+)(?: ([a-z]+))?", 子)
        if m and _K(m.group(1)) is not None:
            p = _R(_K(m.group(1)))
            if m.group(2) and m.group(2).strip() not in (X, _單數(X)) and m.group(2).strip() not in 部 and _單數(m.group(2).strip()) not in 部:
                return None
            源 = (m.group(2) or "").strip()
            源 = 源 if 源 in 部 else (_單數(源) if _單數(源) in 部 else None)
            名 = m.group(3).lower()
            if m.group(4) and not (_同(m.group(4), X) or m.group(4).lower() in ("ones",)):
                return None
            部[名] = p * (部[源] if 源 else T)
            父[名] = 源
            用 += _K數(m.group(1))
            continue
        m = re.fullmatch(rf"(?i)(?:if )?({_KX}) of the ([a-z]+) ([a-z]+) (?:with|by) (?:a|an) ([a-z]+) response", 子)
        if m and _K(m.group(1)) is not None and _同(m.group(2), X):
            部[m.group(4).lower()] = _R(_K(m.group(1))) * T
            父[m.group(4).lower()] = None
            用 += _K數(m.group(1))
            continue
        m = re.fullmatch(rf"(?i){N} ([a-z]+) live in [a-z ]+", 子)
        if m:
            部[_單數(m.group(2))] = _R(_F(m.group(1)))
            父[_單數(m.group(2))] = None
            用 += 1
            continue
        m = re.fullmatch(r"(?i)the rest of the (?:population|[a-z]+) (?:are|were) ([a-z]+)", 子)
        if m:
            剩名 = _單數(m.group(1))
            部[剩名] = T - sum(部[k] for k in 部 if 父[k] is None)
            父[剩名] = None
            continue
        m = re.fullmatch(rf"(?i)({_KX}) of the ([a-z]+) population (?:wears?|has|have|owns?) ([a-z]+)", 子)
        if m and _K(m.group(1)) is not None and _單數(m.group(2)) in 部:
            名 = _單數(m.group(2)) + "+" + m.group(3).lower()
            部[名] = _R(_K(m.group(1))) * 部[_單數(m.group(2))]
            父[名] = _單數(m.group(2))
            用 += _K數(m.group(1))
            continue
        return None
    if 全 is None or not 部:
        return None
    問 = 問.strip()
    標 = None
    目 = None
    m = re.fullmatch(r"(?i)how many (?:of the [a-z]+ [a-z]+ )?(?:([a-z]+) )?([a-z]+ )?(?:were|are|attended(?: the [a-z]+)?)( [a-z]+)?\?", 問)
    if m:
        if m.group(3):                    # how many of the vaccinated people were children
            b = m.group(3).strip().lower()
        elif m.group(1):                  # how many female guests attended
            b = m.group(1).lower()
            if not m.group(2) or not _同(m.group(2).strip(), X):
                return None
        else:
            return None
        if b in 部:
            目 = 部[b]
        else:
            for k in [k for k in 部 if 父[k] is None]:
                另 = _二分另(k)
                if 另 and (b in 另 or _單數(b) in {_單數(x) for x in 另}):
                    if len([kk for kk in 部 if 父[kk] is None]) != 1:
                        return None
                    目 = T - 部[k]
                    標 = f"二分屬性補集：{b}＝全體−{k}（查 知識庫\\二分屬性.json）"
                    break
    m = m or re.fullmatch(r"(?i)how many ([a-z]+) did not ([a-z]+) at all\?", 問)
    if 目 is None and m and m.lastindex == 2 and _同(m.group(1), X):
        頂 = [k for k in 部 if 父[k] is None]
        if len(頂) < 2:
            return None
        目 = T - sum(部[k] for k in 頂)
        標 = "did not V at all＝全體−列出的子集（補集）"
    m2 = re.fullmatch(r"(?i)how many ([a-z]+) (wears?|has|have|owns?) ([a-z]+)\?", 問)
    if 目 is None and m2:
        k = _單數(m2.group(1)) + "+" + m2.group(3).lower()
        if k in 部:
            目 = 部[k]
    if 目 is None:
        return None
    if 用 != len(_數(s)):
        return None
    v = Fraction(str(sp.nsimplify(目.subs(T, _R(全)))))
    if v < 0 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：全體 {X}＝{全}", "短句：子集 " + "；".join(f"{k}＝{部[k]}" for k in 部), f"所求：{目}"] + ([標] if 標 else []))


# ───────────────────── 清單合計 ─────────────────────
def 清單合計(q):
    if not _開("清單合計"):
        return None
    s = 正規(q)
    項 = re.findall(rf"(?i)\b{N} ((?:[a-z-]+ ){{0,3}}?[a-z]+) (?:for|at|that cost|costing) \$(\d+(?:\.\d+)?) each\b", s)
    if len(項) < 2:
        return None
    Σ = sum(_F(n) * _F(p) for n, _, p in 項)
    用 = 2 * len(項)
    過 = [f"短句：{n} {x} × ${p}" for n, x, p in 項]
    句 = _句(s)
    問 = 句[-1]
    mm = re.search(rf"(?i)\bfree [a-z]+ for a minimum purchase of \$(\d+(?:\.\d+)?)", s)
    if mm and re.fullmatch(r"(?i)how much more (?:worth of [a-z]+ )?(?:should|does|do|must|will) (?:he|she|they|[A-Z][a-z]+) (?:order|buy|spend)\b.*\?", 問):
        用 += 1
        if 用 != len(_數(s)):
            return None
        v = max(Fraction(0), _F(mm.group(1)) - Σ)
        return _ok(v, 過 + [f"已買 Σ＝{Σ}", f"所求：門檻 {mm.group(1)} − {Σ}"])
    mf = re.search(rf"(?i)\bFor \$(\d+(?:\.\d+)?),? (?:they|we|the store) will\b", s)
    if mf and re.fullmatch(r"(?i)if (?:she|he|they|[A-Z][a-z]+) agrees? to (?:this|the) service, how much will (?:her|his|their) (?:entire|whole|total) order cost\?", 問):
        用 += 1
        if 用 != len(_數(s)):
            return None
        v = Σ + _F(mf.group(1))
        return _ok(v, 過 + [f"短句：服務費一次 ${mf.group(1)}（If agrees → 加入）", f"所求：Σ＋服務費＝{v}"])
    return None


# ───────────────────── 關係網 ─────────────────────
_限 = r"(?:the |his |her |their |a |an )"


def _名(w):
    w = re.sub(r"(?i)^(?:the|his|her|their|a|an) ", "", w.strip())
    w = re.sub(r"(?i)\s+collection$", "", w)
    w = re.sub(r"(?i)'s (?:amount|scholarship)$", "", w)
    ws = w.lower().split()
    if ws:
        ws[-1] = _單數(ws[-1])
    return " ".join(ws)


def _關係網補38(子, v, var, eqs, 物):
    """A1 第三十八任【新增】：關係網子句補件放在 英文樣板_A1三十八.關係網補（關：--不要A1三十八關係網補）。回吃掉的數字個數或 None。"""
    try:
        import 英文樣板_A1三十八 as A38
        return A38.關係網補(子, v, var, eqs, 物)
    except ImportError:
        return None


def _關係問補38(問, var, 物):
    try:
        import 英文樣板_A1三十八 as A38
        return A38.關係問補(問, var, 物)
    except ImportError:
        return None


def 關係網(q):
    if not _開("關係網"):
        return None
    s = 正規(q)
    猜 = []
    s2 = re.sub(r"(?i)\b(the [a-z]+ [a-z]+) in (\d+ (?:inches|feet|cm|meters) tall)\b", r"\1 is \2", s)
    if s2 != s:
        猜.append("【猜：拼字】in → is（條件句照 A is N U tall 讀）")
        s = s2
    sp = _sp()
    var = {}

    def v(w):
        k = _名(w)
        if not k or k in ("he", "she", "they", "it"):
            return None
        if k not in var:
            # 省略修飾的同指（the middle tree ＝ the middle height tree）：同中心詞、詞是子集、只有一個 → 沿用
            同 = [kk for kk in var if kk.split()[-1] == k.split()[-1] and len(k.split()) > 1 and set(k.split()) < set(kk.split())]
            if len(同) == 1:
                別名.append(f"【同指】{k} ＝ {同[0]}")
                return var[同[0]]
            var[k] = sp.Symbol("v%d" % len(var))
        return var[k]
    別名 = []
    句 = _句(s)
    問 = 句[-1]
    事 = 句[:-1]
    mc = re.fullmatch(r"(?i)(.+?) if (.+?)\?", 問)
    if mc and not re.match(r"(?i)if ", 問):
        事 = 事 + [mc.group(2)]
        問 = mc.group(1) + "?"
    mc = re.fullmatch(r"(?i)if (.+?), ((?:how|what|find)\b.+)", 問)
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    mc = re.fullmatch(r"(?i)if (.+?), (calculate\b.+)", 問) if "--不要A1三十八關係網補" not in sys.argv and "--不要A1三十八樣板" not in sys.argv else None
    if mc:                       # A1 第三十八任【新增】：If …, calculate … 原本整句當問句、一定拒
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    eqs, 用 = [], 0
    物 = [None]
    上人 = [None]
    集 = [None]
    E = r"((?:[A-Z][a-z]+)|(?:(?:the|his|her|their) )?[A-Za-z]+(?: [A-Za-z]+){0,3}?)"
    for st in 事:
        st = re.sub(rf"^(?i:if )?([A-Z][a-z]+) (weighs {N} [a-z]+) and is ", r"\1 \2. \1 is ", st)       # 一句兩事實，主詞補回
        # A1 第四十六任【改動】（主 agent 急件；讀英文三十 查到「Together Ann and Bo have 30 shells…」答 18、應 6）：
        # 舊碼在「, and (?=Bo have)」切開 → 「Bo have 30 shells」被讀成 Bo＝30（合計量被當成一個人的量）。
        # 「Together A and B have N X」／「A and B have N X together／in total／combined」＝合計：A＋B＝N。環境變數 A1四十六=0 → 舊版
        if __import__("os").environ.get("A1四十六") != "0":
            mt =re.fullmatch(rf"(?i:if )?(?:(?i:together|combined|altogether),? )?([A-Z][a-z]+) and ([A-Z][a-z]+) (?:have|has|own|owns|collected|had) {N} ([a-z]+(?: [a-z]+)??)(,? (?:together|in total|combined|altogether|in all))?\.?", st.strip())
            if mt and (re.match(r"(?i)(?:if )?(?:together|combined|altogether)\b", st.strip()) or mt.group(5)):
                if 物[0] and not _同(物[0].split()[-1], mt.group(4).split()[-1]):
                    return None
                物[0] = 物[0] or mt.group(4)
                eqs.append(sp.Eq(v(mt.group(1)) + v(mt.group(2)), _R(_F(mt.group(3)))))
                用 += 1
                continue
            if re.search(r"(?i)\b(?:together|combined|altogether|in total)\b", st) and re.search(r"\b[A-Z][a-z]+ and [A-Z][a-z]+ (?:have|own|collected|had)\b", st):
                return None                                  # 合計句讀不成上面的樣子 → 拒，不准切成單人量
        for 子 in re.split(r"(?i)\. |,? and (?=the |his |her )|,? and (?=[A-Z][a-z]+ (?:has|owns|have)\b)", st.rstrip(".")):
            子 = re.sub(r"(?i)^if ", "", 子.strip())
            m = re.fullmatch(rf"(?i){E} is {N} ([a-z]+) (taller|shorter|older|younger|longer|heavier|lighter) than {E}", 子)
            if m:
                a, b = v(m.group(1)), v(m.group(5))
                if a is None or b is None:
                    return None
                sg = 1 if m.group(4).lower() in ("taller", "older", "longer", "heavier") else -1
                eqs.append(sp.Eq(a, b + sg * _R(_F(m.group(2)))))
                用 += 1
                continue
            m = re.fullmatch(rf"([A-Z][a-z]+) weighs {N} (?:pounds|kg|kilograms|ounces)", 子) or \
                re.fullmatch(rf"((?:[A-Z][a-z]+ )?[A-Z]) has {N} people in it", 子)
            if m:
                eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
                用 += 1
                continue
            m = re.fullmatch(rf"((?:[A-Z][a-z]+ )?[A-Z][a-z]*) is (?:also )?({_KX}) (?:as (?:big|large) as|the size of) ((?:[A-Z][a-z]+ )?[A-Z][a-z]*)", 子)
            if m and _K(m.group(2)) is not None:
                eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
                用 += _K數(m.group(2))
                continue
            # 能力量：P can V N U／N U less than Q／K times as long as Q／half as many U as Q／N more U than Q（in 1 hour 是單位標籤）
            if re.search(r"\bcan [a-z]+", 子):
                n1 = len(re.findall(r"(?i)\bin 1 hour\b", 子))
                子c = re.sub(r"(?i)\s*\bin 1 hour\b", "", 子)
                VV = r"can [a-z]+(?: [a-z]+)?(?: for)?"
                m = re.fullmatch(rf"([A-Z][a-z]+) {VV} {N} ([a-z]+)", 子c)
                if m:
                    eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
                    物[0] = 物[0] or m.group(3)
                    用 += 1 + n1
                    continue
                m = re.fullmatch(rf"([A-Z][a-z]+) {VV} {N} ([a-z]+) (less|fewer|more|longer|shorter) than ([A-Z][a-z]+)", 子c) or \
                    re.fullmatch(rf"([A-Z][a-z]+) can [a-z]+ {N} (more|fewer) ([a-z]+) than ([A-Z][a-z]+)", 子c)
                if m:
                    g = m.groups()
                    方 = g[3] if g[3] in ("less", "fewer", "more", "longer", "shorter") else g[2]
                    sg = 1 if 方 in ("more", "longer") else -1
                    eqs.append(sp.Eq(v(g[0]), v(g[4]) + sg * _R(_F(g[1]))))
                    用 += 1 + n1
                    continue
                m = re.fullmatch(rf"([A-Z][a-z]+) {VV} ({_KX}) as (?:long|much|many [a-z]+) as ([A-Z][a-z]+)", 子c)
                if m and _K(m.group(2)) is not None:
                    eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
                    用 += _K數(m.group(2)) + n1
                    continue
                return None
            # 比例屬性：E is K the height／size of E
            m = re.fullmatch(rf"(?i){E} is ({_KX}) the (?:height|size|length|weight) of {E}", 子)
            if m and _K(m.group(2)) is not None and v(m.group(1)) is not None and v(m.group(3)) is not None:
                eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
                用 += _K數(m.group(2))
                continue
            m = re.fullmatch(rf"(?i)there are {N} ([a-z]+)(?: in [a-z ]+)?", 子)
            if m:
                集[0] = (_F(m.group(1)), _單數(m.group(2)))
                用 += 1
                continue
            m = re.fullmatch(rf"(?i){E} is {N} ([a-z]+) (?:tall|old|long)", 子)
            if m and v(m.group(1)) is not None:
                eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
                用 += 1
                continue
            # 人當變數（同一種東西）：P owns N X／P owns K as many X as Q(, plus M)／P has N fewer X than Q
            子 = re.sub(r"(?i)\s+in (?:his|her|their) [a-z]+$", "", 子)
            m = re.fullmatch(rf"(?:(?:[Hh]er|[Hh]is|[Tt]heir) [a-z]+ )?([A-Z][a-z]+) (?:owns|has|have|collected) {N} ([a-z]+(?: [a-z]+)?)", 子)
            if m and m.group(1) not in ("He", "She", "They", "His", "Her"):
                if 物[0] and not _同(物[0].split()[-1], m.group(3).split()[-1]):
                    return None
                物[0] = 物[0] or m.group(3)
                eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
                上人[0] = m.group(1)
                用 += 1
                continue
            m = re.fullmatch(rf"(?:(?:[Hh]er|[Hh]is|[Tt]heir) [a-z]+ )?([A-Z][a-z]+) (?:owns|has|have) ({_KX}) as many(?: ([a-z]+(?: [a-z]+)?))?(?: as ([A-Z][a-z]+))?(?:,? (plus|minus) {N})?", 子)
            if m and _K(m.group(2)) is not None and (m.group(3) is None or 物[0] is None or _同(物[0].split()[-1], m.group(3).split()[-1])) \
                    and (m.group(4) or 上人[0]):
                sg = {"plus": 1, "minus": -1}.get(m.group(5), 0)
                參 = m.group(4) or 上人[0]          # 省略 as Q → 前文最近的具名人（使用者：省略詞往前找最近相符的）
                eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(參) + (sg * _R(_F(m.group(6))) if sg else 0)))
                用 += _K數(m.group(2)) + (1 if sg else 0)
                上人[0] = m.group(1)
                continue
            m = re.fullmatch(rf"([A-Z][a-z]+) (?:owns|has|have) {N} (less|fewer|more) ([a-z]+(?: [a-z]+)?) than ([A-Z][a-z]+)", 子)
            if m:
                sg = 1 if m.group(3) == "more" else -1
                eqs.append(sp.Eq(v(m.group(1)), v(m.group(5)) + sg * _R(_F(m.group(2)))))
                用 += 1
                continue
            m = re.fullmatch(rf"(?i)(?:he|she|they|[A-Z][a-z]+) (?:has|have|owns?) ({_KX}) as many ([A-Za-z ]+?) as ([A-Za-z ]+)", 子)
            if m and _K(m.group(1)) is not None:
                eqs.append(sp.Eq(v(m.group(2)), _R(_K(m.group(1))) * v(m.group(3))))
                用 += _K數(m.group(1))
                continue
            m = re.fullmatch(rf"(?i)((?:his|her|their) [A-Za-z ]+?) is the (?:largest|biggest|smallest) at {N} ([a-z]+), ({_KX}) the size of ((?:his|her|their) [A-Za-z ]+)", 子)
            if m and _K(m.group(4)) is not None:
                a = v(m.group(1))
                eqs.append(sp.Eq(a, _R(_F(m.group(2)))))
                eqs.append(sp.Eq(a, _R(_K(m.group(4))) * v(m.group(5))))
                用 += 1 + _K數(m.group(4))
                continue
            m = re.fullmatch(rf"(?i)([A-Z][a-z]+) (?:has )?received a [a-z]+ worth \$?{N} (less|more) than ([A-Z][a-z]+)'s amount", 子)
            if m:
                sg = 1 if m.group(3).lower() == "more" else -1
                eqs.append(sp.Eq(v(m.group(1)), v(m.group(4)) + sg * _R(_F(m.group(2)))))
                用 += 1
                continue
            m = re.fullmatch(rf"(?i)([A-Z][a-z]+) (?:has )?received a [a-z]+ worth ({_KX}) the amount ([A-Z][a-z]+) received", 子)
            if m and _K(m.group(2)) is not None:
                eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
                用 += _K數(m.group(2))
                continue
            m = re.fullmatch(rf"(?i)([A-Z][a-z]+) (?:has )?received a [a-z]+ worth \$?{N}", 子)
            if m:
                eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
                用 += 1
                continue
            a38 = _關係網補38(子, v, var, eqs, 物)          # A1 第三十八任【新增】：原本走到 return None 的子句
            if a38 is not None:
                用 += a38
                continue
            if re.search(r"\d", 子) or re.search(r"(?i)\b(?:than|as many|times)\b", 子):
                return None
    if not eqs:
        return None
    問 = 問.strip()
    m = re.fullmatch(rf"(?i)how tall is {E}(?: in [a-z]+)?\?", 問) or \
        re.fullmatch(r"(?i)find the weight of ([A-Z][a-z]+)\.?\??", 問) or \
        re.fullmatch(r"how long can ([A-Z][a-z]+) [a-z]+(?: [a-z]+)?\?", 問[0].lower() + 問[1:]) or \
        re.fullmatch(r"how many [a-z]+ can ([A-Z][a-z]+) [a-z]+(?: in 1 hour)?\?", 問[0].lower() + 問[1:]) or \
        re.fullmatch(r"how many people are in ((?:[A-Z][a-z]+ )?[A-Z][a-z]*)\?", 問[0].lower() + 問[1:]) or \
        re.fullmatch(r"(?i)how many ([A-Za-z ]+?) does (?:he|she|they|[A-Z][a-z]+) have\?", 問)
    if m:
        k = _名(m.group(1))
        if k not in var:
            return None
        目 = var[k]
    elif re.fullmatch(r"(?i)how much money did they receive in [a-z]+ together\?", 問):
        目 = sum(var.values())
    elif re.fullmatch(r"by how many ([a-z]+(?: [a-z]+)?) does ([A-Z][a-z]+)'s collection exceed ([A-Z][a-z]+)'s\?", 問[0].lower() + 問[1:]) or \
            re.fullmatch(r"how many more ([a-z]+(?: [a-z]+)?) does ([A-Z][a-z]+) have than ([A-Z][a-z]+)\?", 問[0].lower() + 問[1:]):
        mm = re.fullmatch(r"(?i)(?:by )?how many (?:more )?([a-z]+(?: [a-z]+)?) does ([A-Z][a-z]+)(?:'s collection exceed| have than) ([A-Z][a-z]+)(?:'s)?\?", 問)
        a, b = _名(mm.group(2)), _名(mm.group(3))
        if a not in var or b not in var or not 物[0] or not _同(物[0].split()[-1], mm.group(1).split()[-1]):
            return None
        目 = var[a] - var[b]
    elif re.fullmatch(r"(?i)how many ([a-z]+) do the (?:boys|girls|kids|children|friends) have in total\?", 問):
        mm = re.fullmatch(r"(?i)how many ([a-z]+) do", 問[:問.index(" do") + 3])
        if not 物[0] or not _同(物[0].split()[-1], mm.group(1)):
            return None
        目 = sum(var.values())
    elif _關係問補38(問, var, 物) is not None:          # A1 第三十八任【新增】問句（原本 return None）；回 (所求式, 問句裡吃掉的數字個數)
        目, 問用 = _關係問補38(問, var, 物)
        用 += 問用
    else:
        return None
    用 += len(re.findall(r"(?i)\bin 1 hour\b", 問))
    mu = re.match(r"(?i)how many ([a-z]+) can ", 問)
    if mu and (not 物[0] or not _同(物[0].split()[-1], mu.group(1))):
        return None
    if 集[0] and (集[0][0] != len(var) or any(k.split()[-1] != 集[0][1] for k in var)):
        return None
    if 用 != len(_數(s)):
        return None
    r = _解一(eqs, 目, list(var.values()))
    if r is None or r <= 0:
        return None
    if _開("整數守門") and __import__("os").environ.get("A1五十") != "0":
        # A1 第五十任【改動】（主 agent 12-04 轉 NIM 第七輪 Gina／Hank 35＝7 倍＋1 倍 → 105/4）：可數物件（stickers、cards、people…）
        # 解出非整數＝題目本身矛盾 → 拒答，通報「可數物件解出非整數」；錢、長度、時間、重量（單位詞或 $）不受限，題目本身有小數／分數也不受限。
        量物 = (物[0] or "").split()[-1].lower() if 物[0] else ""
        不可數 = re.search(r"\$|\bdollars?\b|\bcents?\b|\bmoney\b|\d\.\d|\d/\d", s) or re.fullmatch(
            r"(?:dollar|cent|money|inch|inche|foot|feet|yard|mile|meter|centimeter|kilometer|cm|km|m|hour|minute|second|day|week|month|year|"
            r"pound|ounce|gram|kilogram|kg|liter|litre|gallon|cup|quart|pint|ml|mile|acre|degree|percent)s?", 量物)
        if not 不可數:
            try:
                import sympy as _符
                解們 = _符.solve(eqs, list(var.values()), dict=True)
                非整 = Fraction(r).denominator != 1 or any(not _符.sympify(x).subs(解們[0]).is_integer for x in var.values()) if len(解們) == 1 else Fraction(r).denominator != 1
            except Exception:
                非整 = Fraction(r).denominator != 1
            if 非整:
                return {"status": "拒", "路由": "英文讀解", "value": None, "推測": False, "拒因": "可數物件解出非整數",
                        "通報": ["可數物件解出非整數（" + (量物 or "物") + f"＝{r}；題目數字互相矛盾）"], "過程": ["可數物件解出非整數 → 拒答"]}
    名表 = {str(x): k for k, x in var.items()}
    式 = "；".join(re.sub(r"v\d+", lambda mm: 名表.get(mm.group(0), mm.group(0)), str(e)) for e in eqs)
    return _ok(r, 猜 + 別名 + ["短句：每個東西一個變數", f"等式：{式}", f"所求：{re.sub(r'v[0-9]+', lambda mm: 名表.get(mm.group(0), mm.group(0)), str(目))}"])


# ───────────────────── 每日倍增 ─────────────────────
def 每日倍增(q):
    if not _開("每日倍增"):
        return None
    s = 正規(q)
    m1 = re.search(rf"(?i)on the first day, (?:he|she|they|[A-Z][a-z]+) [a-z]+ {N} ([a-z]+)", s)
    m2 = re.search(rf"(?i)each day,? (?:he|she|they|[A-Z][a-z]+) [a-z]+ ({_KX}) as many(?: [a-z]+)? as (?:he|she|they|[A-Z][a-z]+) [a-z]+ the day before", s)
    m3 = re.search(rf"(?i)if (?:he|she|they|[A-Z][a-z]+) [a-z]+ for {N} days, how many ([a-z]+) will (?:he|she|they|[A-Z][a-z]+) have [a-z]+ in total\?$", s)
    if not (m1 and m2 and m3) or _K(m2.group(1)) is None or not _同(m1.group(2), m3.group(2)):
        return None
    if 2 + _K數(m2.group(1)) != len(_數(s)):
        return None
    a, k, d = _F(m1.group(1)), _K(m2.group(1)), int(_F(m3.group(1)))
    量 = [a * k ** i for i in range(d)]
    return _ok(sum(量), [f"時間軸：day1＝{a}；day(t)＝{k}×day(t−1)", "逐日：" + "、".join(str(x) for x in 量), f"所求：Σ day1..day{d}"], "【時間軸模擬】")


# ───────────────────── 乘積速率 ─────────────────────
def 乘積速率(q):
    if not _開("乘積速率"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\b{N} (rows|boxes|bags|crates|packs|trays|shelves) of ([a-z]+) with {N} ([a-z]+) in each (?:row|box|bag|crate|pack|tray|shelf)\b", s)
    mt = re.search(rf"(?i)\bit took (?:him|her|them) {N} (hours|minutes|days)\b", s)
    mq = re.search(r"(?i)how many ([a-z]+) did (?:he|she|they|[A-Z][a-z]+) [a-z]+ (?:each|per|every) (hour|minute|day)\?$", s)
    if not (m and mt and mq) or not mt.group(2).startswith(mq.group(2)):
        return None
    if not (_同(mq.group(1), m.group(3)) or _同(mq.group(1), m.group(5))):
        return None
    if len(_數(s)) != 3:
        return None
    tot = _F(m.group(1)) * _F(m.group(4))
    h = _F(mt.group(1))
    if h == 0:
        return None
    v = tot / h
    return _ok(v, [f"短句：總量＝{m.group(1)}×{m.group(4)}＝{tot}", f"短句：時長＝{h} {mt.group(2)}", f"所求：每{mq.group(2)}＝{tot}÷{h}"])


# ───────────────────── 等量分送 ─────────────────────
def 等量分送(q):
    if not _開("等量分送"):
        return None
    s = 正規(q)
    m0 = re.search(r"(?i)\bhad an equal number of ([a-z]+) and ([a-z]+)\b", s)
    m1 = re.search(rf"(?i)\bhad {N} ([a-z]+) and gave {N} ([a-z]+) and {N} ([a-z]+) to each of (?:her|his|their) {N} friends\b", s)
    mq = re.search(r"(?i)how many ([a-z]+) and ([a-z]+) did (?:she|he|they) have left\?$", s)
    if not (m0 and m1 and mq):
        return None
    A, B = _單數(m0.group(1)), _單數(m0.group(2))
    if {_單數(m1.group(2))} != {_單數(m1.group(4))} - set() or {_單數(m1.group(4)), _單數(m1.group(6))} != {A, B}:
        if not ({_單數(m1.group(4)), _單數(m1.group(6))} == {A, B} and _單數(m1.group(2)) in (A, B)):
            return None
    if {_單數(mq.group(1)), _單數(mq.group(2))} != {A, B}:
        return None
    if len(_數(s)) != 4:
        return None
    n, k = _F(m1.group(1)), _F(m1.group(7))
    每 = _F(m1.group(3)) + _F(m1.group(5))
    v = 2 * n - k * 每
    if v < 0:
        return None
    return _ok(v, [f"短句：{A}＝{B}＝{n}（equal number）", f"短句：each of {k} friends 各給 {m1.group(3)}＋{m1.group(5)}", f"所求：({n}+{n}) − {k}×{每}"])


# ───────────────────── 繞圈合計 ─────────────────────
def 繞圈合計(q):
    if not _開("繞圈合計"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\b(?:circuit|track|loop|lap|trail) that is {N} (meters|miles|kilometers|feet|yards) long\b", s)
    m2 = re.search(rf"(?i)\bruns (?:the [a-z]+|it) {N} times in the morning and runs it {N} times in the afternoon\b", s)
    mq = re.search(r"(?i)how many (meters|miles|kilometers|feet|yards) does (?:he|she|[A-Z][a-z]+) run (?:during|in) (?:a|one) (week|day)\?$", s)
    if not (m and m2 and mq) or m.group(2) != mq.group(1) or len(_數(s)) != 3:
        return None
    天 = 7 if mq.group(2).lower() == "week" else 1
    日 = (_F(m2.group(1)) + _F(m2.group(2))) * _F(m.group(1))
    return _ok(日 * 天, [f"短句：一天＝({m2.group(1)}+{m2.group(2)})×{m.group(1)}＝{日}", f"所求：{mq.group(2)}＝{天} 天×{日}"])


# ───────────────────── 剩餘比例鏈 ─────────────────────
def 剩餘比例鏈(q):
    """起點（N X／N dozens of X／N boxes of X. Each box contained M X／monthly salary is $N）→ 依句序扣：
    P% (of …) goes to／uses／sold／gave → 起點×P；of what's left／of the remaining／of the money left → 現帳×P；問 left／after → 帳尾。"""
    if not _開("剩餘比例鏈"):
        return None
    s = re.sub(r", (How|What) ", r". \1 ", 正規(q))
    句 = _句(s)
    if len(句) < 2:
        return None
    問 = 句[-1]
    用 = 0
    起 = None
    m = re.search(rf"(?i)\b(?:had|has|bought|have) {N} dozens? of ([a-z]+)\b", 句[0])
    if m:
        起, X = _F(m.group(1)) * 12, m.group(2)
        用 += 1
    m = m or re.search(rf"(?i)\bbought {N} boxes of ([a-z]+)\b", 句[0])
    if 起 is None and m:
        m2 = re.fullmatch(rf"(?i)each box contained {N} ([a-z]+)\.", 句[1]) if len(句) > 2 else None
        if not m2 or not _同(m2.group(2), m.group(2)):
            return None
        起, X = _F(m.group(1)) * _F(m2.group(1)), m.group(2)
        用 += 2
        句 = [句[0]] + 句[2:]
    if 起 is None:
        m = re.search(rf"(?i)\b(?:has|had) {N} (bars of [a-z]+|[a-z]+)\b", 句[0]) or re.search(rf"(?i)\b(?:monthly )?(salary) is \$?{N}\b", 句[0])
        if not m:
            return None
        if m.group(1).replace(".", "").isdigit():
            起, X = _F(m.group(1)), m.group(2)
        else:
            起, X = _F(m.group(2)), m.group(1)
        用 += 1
    if len(_數(句[0])) != (1 if 用 == 1 or 用 == 2 and len(_數(句[0])) == 1 else 用):
        if len(_數(句[0])) != 1:
            return None
    cur = 起
    步 = [f"起點＝{起} {X}"]
    事 = " ".join(句[1:-1]) + (" " + 句[0] if False else "")
    文 = 句[0] + " " + 事 if len(_數(句[0])) == 1 and re.search(r"(?i)\b(?:uses|sold|gave|goes|spent)\b", 句[0]) else 事
    if len(_數(句[0])) == 1 and re.search(r"(?i)\b(?:uses|sold|gave|goes|spent)\b", 句[0]):
        文 = 句[0][re.search(rf"\b{N}\b", 句[0]).end():]
    子們 = [x.strip() for x in re.split(r"(?i)[.,]? (?:and then|then|and|also,)\s+|\. |, ", 文.strip().rstrip(".")) if x.strip()]
    for 子 in 子們:
        子 = re.sub(r"(?i)^(?:also|then|he|she|they|it|and)\s+", "", 子.strip())
        子 = re.sub(r"(?i)^(?:he|she|they)\s+", "", 子)
        m = re.match(rf"(?i)(?:uses|used|sold|sells|gave|gives|loses|lost|spent|spends)?\s*({_KX}) (?:of )?(it|them|her salary|his salary|what is left|what's left|the remaining|the money left after the deductions|the rest|the [a-z]+(?! left))?", 子)
        if not m or _K(m.group(1)) is None or _K(m.group(1)) >= 1:
            if re.search(r"\d|half|third|quarter|fourth|fifth", 子):
                return None
            continue
        p = _K(m.group(1))
        of = (m.group(2) or "").lower()
        rest = 子[m.end():]
        if re.search(r"\d", rest):
            return None
        if of in ("what is left", "what's left", "the remaining", "the money left after the deductions", "the rest") or re.match(r"(?i)\s*of (?:what is left|what's left|the remaining)", rest):
            base = cur
            步.append(f"− {p}×現帳({cur})")
        else:
            base = 起
            步.append(f"− {p}×起點({起})")
        cur -= p * base
        用 += _K數(m.group(1))
    if 用 != len(_數(s)) or len(步) < 3:
        return None
    if not re.fullmatch(r"(?i)how (?:many|much) (?:[a-z]+ )*?(?:are|is|were|does|do|did) (?:[a-z]+ )*?(?:left|have left|have after the deductions and [a-z ]+|remaining)(?: to be [a-z]+ [a-z]+| for [A-Z][a-z]+)?\?", 問):
        return None
    if cur < 0 or (cur.denominator != 1 and X != "salary"):
        return None
    return _ok(cur, ["短句：" + "；".join(步), f"所求：帳尾＝{cur}"])


# ───────────────────── 單價清單 ─────────────────────
def 單價清單(q):
    """N X at/that costs $P（清單）＋ 問總價／短缺／還差：respectively 對位、K of each、has saved $M。"""
    if not _開("單價清單"):
        return None
    s = 正規(q)
    問 = _句(s)[-1]
    # 對位：at a unit cost of $a, $b, and $c respectively ＋ buys n1 A, n2 B, and n3 C
    m = re.search(r"(?i)\bunit cost of \$(\d+(?:\.\d+)?), \$(\d+(?:\.\d+)?),? and \$(\d+(?:\.\d+)?) respectively\b", s)
    mb = re.search(rf"(?i)\bbuys {N} [a-z]+, {N} [a-z]+,? and {N} [a-z ]+?\?$", s)
    if m and mb and re.match(r"(?i)how much does (?:she|he|they) spend\b", 問) and len(_數(s)) == 6:
        v = sum(_F(m.group(i)) * _F(mb.group(i)) for i in (1, 2, 3))
        return _ok(v, [f"短句：單價 {m.group(1)}、{m.group(2)}、{m.group(3)}（respectively 對位）", f"短句：數量 {mb.group(1)}、{mb.group(2)}、{mb.group(3)}", f"所求：Σ＝{v}"])
    價 = re.findall(r"(?i)\b(?:the )?([a-z]+(?: [a-z]+)?) (?:CDs |books? )?(?:are|is|that costs?) \$(\d+(?:\.\d+)?)(?: each)?\b", s)
    if len(價) >= 2:
        Σ = sum(_F(p) for _, p in 價)
        mk = re.search(rf"(?i)\bwants to buy {N} of each, but (?:she|he|they) only (?:has|have) \$?{N}(?: dollars)?\b", s)
        if mk and re.fullmatch(r"(?i)how much money is (?:she|he|they) short\?", 問) and len(_數(s)) == len(價) + 2:
            v = _F(mk.group(1)) * Σ - _F(mk.group(2))
            if v > 0:
                return _ok(v, [f"短句：每種 {mk.group(1)} 個，單價 Σ＝{Σ}", f"短句：有 {mk.group(2)}", f"所求：短缺＝{mk.group(1)}×{Σ}−{mk.group(2)}"])
        mh = re.search(rf"(?i)\b(?:has|have) saved \${N}\b", s)
        if mh and re.fullmatch(r"(?i)how much more money does [A-Z][a-z]+ need to buy all (?:\d+ )?(?:the )?[a-z]+\?", 問):
            n = re.search(r"(?i)all (\d+)", 問)
            if n and int(n.group(1)) != len(價):
                return None
            if len(_數(s)) == len(價) + 1 + (1 if n else 0):
                v = Σ - _F(mh.group(1))
                if v > 0:
                    return _ok(v, [f"短句：清單 Σ＝{Σ}", f"短句：有 {mh.group(1)}", f"所求：還差＝{Σ}−{mh.group(1)}"])
    return None


# ───────────────────── 每項率合計 ─────────────────────
def 每項率合計(q):
    """it takes T1 hours to V an A and T2 hours to V a B ＋ how long to V n1 A and n2 B → Σ n·T；
    can V N1 A in an hour／N2 B in an hour ＋ spends h1 hours V A and h2 hours V B → Σ N·h；made K-point shots n times → Σ K·n。"""
    if not _開("每項率合計"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\bit takes [A-Z][a-z]+ {N} hours to [a-z]+ an? ([a-z' ]+?) and {N} hours to [a-z]+ an? ([a-z' ]+?), how long does it take (?:him|her|them) to [a-z]+ {N} ([a-z' ]+?) and (?:{N}|one|1) ([a-z' ]+?)\?$", s)
    if m:
        a1, a2, b1, b2 = m.group(2), m.group(4), m.group(6), m.group(8)
        if not (_同(a1.split()[-1], b1.split()[-1]) and a1.split()[0] == b1.split()[0] and a2.split()[0] == b2.split()[0]):
            return None
        n2 = _F(m.group(7)) if m.group(7) else Fraction(1)
        if len(_數(s)) != 4 + (1 if m.group(7) else 0):
            return None
        v = _F(m.group(1)) * _F(m.group(5)) + _F(m.group(3)) * n2
        return _ok(v, [f"短句：每個 {a1}＝{m.group(1)} h；每個 {a2}＝{m.group(3)} h", f"所求：{m.group(5)}×{m.group(1)}＋{n2}×{m.group(3)}"])
    率 = re.findall(rf"(?i)\bcan [a-z]+ {N} ([a-z ]+?) in an hour\b", s)
    mh = re.search(rf"(?i)\bspends {N} hours [a-z]+ ([a-z ]+?) and {N} hours [a-z]+ ([a-z ]+?), how many pieces of [a-z]+ has (?:he|she) [a-z]+\?$", s)
    if len(率) == 2 and mh and len(_數(s)) == 4:
        if not (_同(率[0][1].split()[-1], mh.group(2).split()[-1]) and _同(率[1][1].split()[-1], mh.group(4).split()[-1])):
            return None
        v = _F(率[0][0]) * _F(mh.group(1)) + _F(率[1][0]) * _F(mh.group(3))
        return _ok(v, [f"短句：{率[0][1]} {率[0][0]}/h × {mh.group(1)} h", f"短句：{率[1][1]} {率[1][0]}/h × {mh.group(3)} h", f"所求：Σ＝{v}"])
    次 = {"once": 1, "twice": 2, "thrice": 3}
    sh = re.findall(rf"(?i)\b{N}-point shots ({N} times|twice|once|thrice)", s)
    if sh and re.search(r"(?i)how many points did (?:he|she) score\b", s):
        tot, 用 = Fraction(0), 0
        for k, t, n in sh:
            c = _F(n) if n else Fraction(次[t.lower()])
            tot += _F(k) * c
            用 += 2 if n else 1
        if len(sh) >= 2 and 用 == len(_數(s)):
            return _ok(tot, ["短句：" + "；".join(f"{k} 分×{t}" for k, t, _ in sh), f"所求：Σ＝{tot}"])
    return None


# ───────────────────── 乘積鏈 ─────────────────────
def 乘積鏈(q):
    """had N A. In each A, he opened M B, each with K C → 問 total C＝N·M·K；V N U for M reps and does K sets → 問 total weight。"""
    if not _開("乘積鏈"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\bhad {N} ([a-z]+)\b[^.]*\. In each ([a-z]+), (?:he|she|they) [a-z]+ {N} ([a-z]+), each with {N} ([a-z]+)\. What's the total number of ([a-z]+)\b", s)
    if m and _同(m.group(2), m.group(3)) and _同(m.group(7), m.group(8)) and len(_數(s)) == 3:
        v = _F(m.group(1)) * _F(m.group(4)) * _F(m.group(6))
        return _ok(v, [f"短句：each 全稱：{m.group(1)} {m.group(2)} × {m.group(4)} {m.group(5)} × {m.group(6)} {m.group(7)}", f"所求：{v}"])
    m = re.search(rf"(?i)\b[a-z]+ {N} (pounds|kg|kilograms) for {N} reps and does {N} sets\. How much total weight\b", s)
    if m and len(_數(s)) == 3:
        v = _F(m.group(1)) * _F(m.group(3)) * _F(m.group(4))
        return _ok(v, [f"短句：每下 {m.group(1)} {m.group(2)} × {m.group(3)} reps × {m.group(4)} sets", f"所求：{v}"])
    return None


族們 = (("部分補集", 部分補集), ("清單合計", 清單合計), ("關係網", 關係網), ("每日倍增", 每日倍增), ("乘積速率", 乘積速率),
       ("等量分送", 等量分送), ("繞圈合計", 繞圈合計), ("剩餘比例鏈", 剩餘比例鏈), ("單價清單", 單價清單), ("每項率合計", 每項率合計),
       ("乘積鏈", 乘積鏈))


def 試(q):
    if "--不要A1三十七樣板" in sys.argv:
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
