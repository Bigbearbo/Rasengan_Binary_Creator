r"""英文拆接（讀英文線第一任，12-03；使用者原話 01:26「把句子以逗號拆解，再把句子關係接起來，句子裡面有子句的就再拆」）。

「拆」＝句內拆成零件（動作、數、物、人）；「接」＝句間靠回指把零件接起來（代名詞指前一句的人、省略的單位向前文借）。
逐句多路 的一路「拆接」：其他路都沒讀出的句子才試；原本讀得出的句子不受影響。另有兩個讀句前的前處理（數字詞、稱謂）。

通用機制（不寫死單一句型）：
  回指  代名詞 him／her 或人名 → 前文行裡「有帳的人」（have／change 的主人、transfer 的收方）；
        排除本句主詞；前文候選不唯一就不讀（寧缺勿猜）。
  借單位 句子沒寫物（gave him 145 more／took 63 from him）→ 向被指的人最近一筆帳借（前文行的物欄）。
型（都以「動詞任意單字＋結構詞」為線索，不綁動詞表）：
  給  S VERB him|her|N1 N more [X]      → transfer(S, R, U, N, -)
  取  S VERB N [X] from him|her|N1       → transfer(R, S, U, N, -)
  均分 S [wants to] VERB N X among|between M Y → have(S, X, N, start)＋have(S, Y, M, -)
  切片 [S] VERB each X into N Y          → rate(-, Y, N, X)
前處理（讀句前，整題）：
  數字詞  seventeen／twenty-one／a dozen／two hundred／half a dozen → 阿拉伯數字（one 單獨不轉，代名詞用法多）
  稱謂    Mrs. Hilt → Mrshilt（句點不再造成切句或人名斷成兩半；Mr.／Mrs.／Ms.／Dr.；不同稱謂是不同的人）

  import 英文拆接 as EJ
  EJ.前處理(q)                    → (新題目, [(型, 改前, 改後)])
  EJ.讀(原子句, 原題, 主體, 前文行) → [資訊句…] 或 None
開關：團隊參數 英文拆接_開；環境變數 英文拆接=0／1；--不要英文拆接 全關；
      分型 --不要拆接_數字詞／--不要拆接_稱謂／--不要拆接_給取／--不要拆接_均分／--不要拆接_切片
讀英文線第二任（12-03）加：未知量命名（some more → 事件行量欄 ?，所求＝現在−起點）、倒裝總數（If total＋容器）、增加量（S VERB N more）、冠詞主詞（A museum had）；
      --不要拆接_未知量／倒裝總數／增加量／冠詞主詞。英文詞查 英文階梯\概念詞表.json（詞(概念)），規則不寫死詞。
"""
from __future__ import annotations

import os
import re
import sys

# 螺旋宣告：宣告\英文拆接.json


def 開(型=None):
    if "--不要英文拆接" in sys.argv:
        return False
    if 型 and f"--不要拆接_{型}" in sys.argv:
        return False
    if 型 and os.environ.get(f"英文拆接_{型}") in ("0", "1"):      # 量測用：單型強制
        return os.environ[f"英文拆接_{型}"] == "1"
    e = os.environ.get("英文拆接")
    if e in ("0", "1"):
        return e == "1"
    try:
        路 = r"H:\Agent共用\專案\團隊系統"
        sys.path[:] = [路, *(p for p in sys.path if p != 路)]
        import 團隊參數
        return bool(int(團隊參數.get("英文拆接_開", 0)))
    except Exception:
        return False


# ───────────────────────── 前處理一：數字詞 ─────────────────────────
_個 = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
      "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
      "seventeen": 17, "eighteen": 18, "nineteen": 19}
_十 = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_倍 = {"hundred": 100, "thousand": 1000, "dozen": 12}
_分母 = r"(?:halves|half|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)"
_T = "|".join(sorted(_十, key=len, reverse=True))
_O = "|".join(sorted((w for w in _個 if w != "one"), key=len, reverse=True))
_O19 = "|".join(sorted((w for w in _個 if 1 <= _個[w] <= 9), key=len, reverse=True))
_M = "|".join(_倍)
# 一個數字詞串：[tens[-|空白 ones1-9] | ones(不含 one)] [hundred|thousand|dozen]；one 只在後面接 hundred／thousand／dozen 時算
_RE數 = re.compile(
    r"(?<![\w-])(?:(?P<half>half an?)\s+(?P<hd>dozen)|(?P<art>an?)\s+(?P<am>hundred|thousand|dozen)"
    r"|(?:(?P<t>" + _T + r")(?:[- ](?P<o1>" + _O19 + r"))?|(?P<o>" + _O + r"|one(?=\s+(?:" + _M + r")\b)))"
    r"(?:\s+(?P<m>" + _M + r")\b)?)(?![\w])", re.I)


def _數值(m):
    if m.group("half"):
        return 6
    if m.group("art"):
        return _倍[m.group("am").lower()]
    v = _十[m.group("t").lower()] + (_個[m.group("o1").lower()] if m.group("o1") else 0) if m.group("t") else _個[m.group("o").lower()]
    if m.group("m"):
        v *= _倍[m.group("m").lower()]
    return v


def 數字詞(s):
    """seventeen → 17；後面接分數詞（two thirds）、of（one of）不轉；a dozen → 12。"""
    def f(m):
        後 = s[m.end():m.end() + 12].lstrip().lower()
        if re.match(_分母 + r"\b", 後):
            return m.group(0)
        if re.match(r"(?:of|or)\b", 後) and not m.group("art") and not m.group("half"):
            return m.group(0)
        return str(_數值(m))
    if "--不要讀解_三二複合數" in sys.argv:
        return _RE數.sub(f, s)
    # 讀英文三二【改動】（使用者規則三回報、主 agent 轉）：複合數詞合成一個數——three hundred twenty-nine → 329（原本 300 29）、
    #   three hundred and five → 305、two thousand five hundred → 2500。只在「帶 hundred／thousand 的數詞」後面、中間只有空白或 and、
    #   後面的數比那一級小時才併；逗號隔開（three, twenty）照舊是兩個數。--不要讀解_三二複合數
    out, i = [], 0
    ms = list(_RE數.finditer(s))
    k = 0
    while k < len(ms):
        m = ms[k]
        out.append(s[i:m.start()])
        r = f(m)
        if r == m.group(0) or not r.isdigit():
            out.append(r)
            i = m.end()
            k += 1
            continue
        v = int(r)
        級 = _倍.get((m.group("m") or m.group("am") or "").lower()) if not m.group("half") else None
        end = m.end()
        while 級 in (100, 1000) and k + 1 < len(ms):
            n = ms[k + 1]
            if not re.fullmatch(r"\s+(?:and\s+)?", s[end:n.start()], re.I):
                break
            r2 = f(n)
            if not r2.isdigit() or r2 == n.group(0) or int(r2) >= 級 or n.group("art") or n.group("half"):
                break
            v += int(r2)
            級2 = _倍.get((n.group("m") or "").lower())
            end = n.end()
            k += 1
            級 = 級2 if 級2 in (100,) and 級 == 1000 else None
        out.append(str(v))
        i = end
        k += 1
    out.append(s[i:])
    return "".join(out)


# ───────────────────────── 前處理二：稱謂 ─────────────────────────
_稱 = re.compile(r"\b(Mr|Mrs|Ms|Dr)\.?\s+([A-Z][a-z]+)\b")


def 稱謂(s):
    """Mrs. Hilt → Mrshilt（單一人名字：稱謂＋名，小寫接上；Mr. Smith 和 Mrs. Smith 不同人）。"""
    return _稱.sub(lambda m: m.group(1) + m.group(2).lower(), s)


_月日 = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day)"
_數後大寫 = re.compile(r"(?<=\d )([A-Z][a-z]{2,})\b(?! [A-Z][a-z])")


def 物名小寫(s):
    """MAWPS 的物名常大寫開頭（165 Flower、18 Box）：數字後面的大寫字（不是月份星期）→ 小寫。"""
    return _數後大寫.sub(lambda m: m.group(1) if re.fullmatch(_月日, m.group(1)) else m.group(1).lower(), s)


_冠主 = re.compile(r"(?:(?<=^)|(?<=[.!?] ))(?:A|An|The) ([a-z]{3,}) (?=(?:had|has|have|bought|picked|found|received|made|sold|ate|lost|collected)\b)")


def 冠詞主詞(s):
    """句首「A museum had 14 paintings」：冠詞＋普通名詞當主詞 → 單一名字 Museum（和 Mrs. Hilt→Mrshilt 同做法；人名表只認大寫名字）。"""
    return _冠主.sub(lambda m: m.group(1).capitalize() + " ", s)


_問詞 = r"(?:how|what|which|who)"


def 斷句(s):
    """MAWPS 的「…cherry . how many cherry in each bag?」：句點前有空白、問句小寫開頭 → 正常斷句（問句接前一句會變成問句前段沒讀出）。"""
    s = re.sub(r"(?<=\w)\s+\.\s+(" + _問詞 + r")\b", lambda m: ". " + m.group(1).capitalize(), s)
    # 問句後面才給總數（If total N X S VERB.）：總數句搬到問句前，問句留在最後
    return re.sub(r"((?:How|What|Which|Who)\b[^.?]*\?)\s+(If\s+" + 詞("總共", 只=("total",)) + r"[^.?]*\.)\s*$", r"\2 \1", s)


def 前處理(q):
    log = []
    s = q
    if 開("物名"):
        s2 = 物名小寫(s)
        if s2 != s:
            log.append(("物名", s, s2))
            s = s2
    if os.environ.get("英文拆接_冠詞主詞") == "1" and 開("冠詞主詞"):      # 試做、預設關：開發題 4 張 rate→have、ASDiv 2150 對→拒（A store sold …），沒過兩臂
        s2 = 冠詞主詞(s)
        if s2 != s:
            log.append(("冠詞主詞", s, s2))
            s = s2
    if 開("倒裝總數"):
        s2 = 斷句(s)
        if s2 != s:
            log.append(("斷句", s, s2))
            s = s2
    if 開("稱謂"):
        s2 = 稱謂(s)
        if s2 != s:
            log.append(("稱謂", s, s2))
            s = s2
    if 開("數字詞"):
        s2 = 數字詞(s)
        if s2 != s:
            log.append(("數字詞", s, s2))
            s = s2
    return s, log


# ───────────────────────── 前文（接）─────────────────────────
_行頭 = re.compile(r'^\s*(?:\d+\.\s*)?([a-z_]+)\((.*?)\)\.\s+"')


def _拆參(a):
    out, d, cur = [], 0, ""
    for ch in a:
        if ch == "(":
            d += 1
        elif ch == ")":
            d -= 1
        if ch == "," and d == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    out.append(cur.strip())
    return out


def _事實(前文行):
    """前文行 → [(述詞, [參…])]（舊→新）。"""
    out = []
    for ln in 前文行 or []:
        m = _行頭.match(ln)
        if m and m.group(1) != "ask":
            out.append((m.group(1), _拆參(m.group(2))))
    return out


_非人 = {"-", "?", "usd", "dollar", "start", "now", "everyone", "all"}


def _有帳的人(前文行):
    """[(人, 物)]（舊→新）：have／change／buy 的主人、transfer 的收方。物欄原樣。"""
    out = []
    for p, a in _事實(前文行):
        if p in ("have", "change", "buy", "get", "sell", "spend") and len(a) >= 2 and re.fullmatch(r"[a-z][a-z ]*", a[0]) and a[0] not in _非人:
            out.append((a[0], a[1]))
        elif p == "transfer" and len(a) >= 3 and re.fullmatch(r"[a-z][a-z ]*", a[1]) and a[1] not in _非人:
            out.append((a[1], a[2]))
    return out


def _指(代, 本句主, 前文行):
    """代名詞 → 前文唯一的人（排除本句主詞）；不唯一／沒有 → None。人名直接回小寫。"""
    if 代 not in ("him", "her"):
        return 代.lower()
    人 = {p for p, _ in _有帳的人(前文行) if p != 本句主}
    return next(iter(人)) if len(人) == 1 else None


def _借單位(人, 前文行):
    """向 人 最近一筆帳借物欄；找不到回 None。"""
    for p, u in reversed(_有帳的人(前文行)):
        if p == 人 and u not in _非人:
            return u
    return None


# ───────────────────────── 型 ─────────────────────────
_數詞 = r"\d+(?:\.\d+)?"
_名 = r"[A-Z][a-z]+(?: [A-Z][a-z]+)?"
_副 = r"(?:(?:also|then|just|later|again|now)\s+)*"
class _非動集(set):
    """讀英文線第四任 12-03（Codex 04:50：gave→owed／promised 仍讀成已移轉）：概念「未完成移轉」的動詞也不算移轉動詞。
    --不要未完成移轉 關（回到只看黑名單）。"""
    def __contains__(self, v):
        if set.__contains__(self, v):
            return True
        if "--不要未完成移轉" in sys.argv or not isinstance(v, str):
            return False
        return bool(re.fullmatch(詞("未完成移轉"), v, re.I))


_非動 = _非動集({"has", "had", "have", "is", "was", "are", "were", "does", "did", "will", "would", "can", "could", "see", "saw"})
_物 = r"(?i:[a-z][a-z-]*(?: [a-z][a-z-]*)?)"       # MAWPS 的物名常大寫開頭（Begs、Banana）


def _單(w):
    import 逐句多路 as M
    return M._sing(w.lower())


def _句首大寫名(x):
    return x.lower() if " " not in x else x.lower()


_RG = re.compile(r"^(?P<S>" + _名 + r")\s+" + _副 + r"(?P<v>[a-z]{3,})\s+(?P<r>him|her|" + _名 + r")\s+(?P<n>" + _數詞 + r")\s+more"
                 r"(?:\s+(?P<u>" + _物 + r"))?\s*[.!]?$")
_RT = re.compile(r"^(?P<S>" + _名 + r")\s+" + _副 + r"(?P<v>[a-z]{3,})\s+(?P<n>" + _數詞 + r")(?:\s+(?P<u>(?!from\b)" + _物 + r"))?"
                 r"\s+from\s+(?P<r>him|her|" + _名 + r")\s*[.!]?$")


def _給(t, q, 主體, 前文行):
    m = _RG.match(t)
    if not m or m.group("v") in _非動:
        return None
    S = m.group("S").lower()
    R = _指(m.group("r"), S, 前文行)
    if not R or R == S:
        return None
    U = _單(m.group("u")) if m.group("u") else _借單位(R, 前文行)
    if not U:
        return None
    return [f"transfer({S}, {R}, {U}, {m.group('n')}, -)"]


def _取(t, q, 主體, 前文行):
    m = _RT.match(t)
    if not m or m.group("v") in _非動:
        return None
    S = m.group("S").lower()
    R = _指(m.group("r"), S, 前文行)
    if not R or R == S:
        return None
    U = _單(m.group("u")) if m.group("u") else _借單位(R, 前文行)
    if not U:
        return None
    return [f"transfer({R}, {S}, {U}, {m.group('n')}, -)"]


_RS = re.compile(r"^(?P<S>" + _名 + r")\s+(?:(?:wants|decides|plans|needs|tries|likes|has) to\s+|would like to\s+|will\s+|can\s+)?"
                 r"(?P<v>[a-z]{3,})\s+(?P<n>" + _數詞 + r")\s+(?P<u>" + _物 + r")\s+(?:(?:equally|evenly|fairly)\s+)?(?:among|between)\s+"
                 r"(?P<m>" + _數詞 + r")\s+(?P<x>" + _物 + r")\s*[.!]?$")


def _均分(t, q, 主體, 前文行):
    m = _RS.match(t)
    if not m or m.group("v") in _非動:
        return None
    S = m.group("S").lower()
    U, X = _單(m.group("u")), _單(m.group("x"))
    if any(p == S and u == U for p, u in _有帳的人(前文行)) or U == X:
        return None
    return [f"have({S}, {U}, {m.group('n')}, start)", f"have({S}, {X}, {m.group('m')}, -)"]


_RP = re.compile(r"^(?:(?:" + _名 + r"|He|She|They|I|We)\s+)?" + _副 + r"(?P<v>[a-z]{3,}(?: up| out)?)\s+each\s+(?:of the\s+)?(?P<x>" + _物 + r")"
                 r"\s+into\s+(?P<n>" + _數詞 + r")\s+(?:equal\s+)?(?P<y>" + _物 + r")\s*[.!]?$")


def _切片(t, q, 主體, 前文行):
    m = _RP.match(t)
    if not m or m.group("v").split()[0] in _非動:
        return None
    X, Y = _單(m.group("x")), _單(m.group("y"))
    if X == Y:
        return None
    return [f"rate(-, {Y}, {m.group('n')}, {X})"]


_RU = re.compile(r"^(?P<S>" + _名 + r")\s+had\s+some\s+(?P<x>" + _物 + r")\s*[.!]?$")
_RF = re.compile(r"^(?:Now|Then|Finally|At the end),?\s+(?P<S>" + _名 + r")\s+(?:has|have|had)\s+(?P<n>" + _數詞 + r")\s+(?P<x>" + _物 + r")\s*[.!]?$")


def _未知起點(t, q, 主體, 前文行):
    """S had some X.（some＝沒說的數量）→ have(S, X, ?, start)；構式把它讀成空行，後面的給／取／最終量接不起來。"""
    m = _RU.match(t)
    if not m:
        return None
    S, X = m.group("S").lower(), _單(m.group("x"))
    if any(p == "have" and a[:2] == [S, X] and a[2] == "?" for p, a in _事實(前文行)):
        return None
    return [f"have({S}, {X}, ?, start)"]


def _最終量(t, q, 主體, 前文行):
    """前文有 have(S, X, ?, start)（沒說的起點），Now S has N X. → have(S, X, N, now)（構式把它讀成 start，兩個 start 打架）。"""
    m = _RF.match(t)
    if not m:
        return None
    S, X = m.group("S").lower(), _單(m.group("x"))
    if not any(p == "have" and a[:2] == [S, X] and a[2] == "?" and a[3:4] == ["start"] for p, a in _事實(前文行)):
        return None
    return [f"have({S}, {X}, {m.group('n')}, now)"]


# ───────────────────────── 概念詞表（拆解規則的英文詞都從這查）─────────────────────────
_詞表 = {}


def 詞(概念, 只=None):
    """概念 → 正則片段（英文階梯\概念詞表.json）；只＝只取這幾個詞（精確字串）。查不到回永不匹配。"""
    if not _詞表:
        try:
            import json
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "英文階梯", "概念詞表.json")
            _詞表.update(json.load(open(p, encoding="utf-8"))["概念"])
        except Exception:
            _詞表["_壞"] = True
    d = _詞表.get(概念)
    if not d:
        return r"(?!)"
    ws = [x["詞"] for x in d["詞"] if not 只 or x["詞"] in 只]
    return "(?:" + "|".join(ws) + ")" if ws else r"(?!)"


# ───────────────────────── 未知量命名（some more）─────────────────────────
# 使用者 12-03 02:47～02:58：「some more」讀成命名未知量 a，不寫巢狀算式；事件行 transfer／get 的量欄放 ?（帳本反解的未知格）。
_更多 = lambda: 詞("未知", 只=("some more",))


def _給未知(t, q, 主體, 前文行):
    """S VERB him|her|Name some more [X] → transfer(S, R, U, ?, -)（量＝未知 a）。"""
    m = re.match(r"^(?P<S>" + _名 + r")\s+" + _副 + r"(?P<v>[a-z]{3,})\s+(?P<r>him|her|" + _名 + r")\s+" + _更多() +
                 r"(?:\s+(?P<u>" + _物 + r"))?\s*[.!]?$", t)
    if not m or m.group("v") in _非動:
        return None
    S = m.group("S").lower()
    R = _指(m.group("r"), S, 前文行)
    if not R or R == S:
        return None
    U = _單(m.group("u")) if m.group("u") else _借單位(R, 前文行)
    if not U:
        return None
    return [f"transfer({S}, {R}, {U}, ?, -)"]


def _得未知(t, q, 主體, 前文行):
    """He|She|Name got|bought|found… some more [X]（沒說從誰）→ get(P, U, ?, -)；P＝前文唯一有帳的人。"""
    m = re.match(r"^(?P<S>He|She|" + _名 + r")\s+" + _副 + r"(?P<v>[a-z]{3,})\s+" + _更多() + r"(?:\s+(?P<u>" + _物 + r"))?\s*[.!]?$", t)
    if not m or m.group("v") in _非動:
        return None
    s = m.group("S")
    if s in ("He", "She"):
        人 = {p for p, _ in _有帳的人(前文行)}
        if len(人) != 1:
            return None
        P = next(iter(人))
    else:
        P = s.lower()
    U = _單(m.group("u")) if m.group("u") else _借單位(P, 前文行)
    if not U:
        return None
    return [f"change({P}, {U}, ?, -)"]


_未知流 = ("transfer", "change")


def _有未知流(前文行):
    for p, a in _事實(前文行):
        if p in _未知流 and "?" in a:
            return (p, a)
    return None


_RN = re.compile(r"^(?:(?:Now|Then|Finally|At the end),?\s+)?(?P<S>[Hh]e|[Ss]he|" + _名 + r")\s+(?:has|have|had|owns)\s+(?P<n>\$?" + _數詞 + r")"
                 r"(?:\s+(?P<x>(?!now\b)" + _物 + r"))?(?:\s+(?:on|in|at) (?:his|her|the|their) [a-z]+)?(?:\s+now)?\s*[.!]?$")


def _有起點的人(前文行):
    return {a[0] for p, a in _事實(前文行) if p == "have" and len(a) >= 4 and a[3] == "start" and a[2] != "?"}


def _有事件(前文行, S):
    return any(p in ("change", "transfer") and S in a[:2] for p, a in _事實(前文行))


def _現有量(t, q, 主體, 前文行):
    """前文有事件（沒說的流量 some more／花掉 $13）、S 還沒有「現在」量時，Now S has N X → have(S, X, N, now)
    （構式把它讀成 start 或怪物名「X now」，和起點打架）。代名詞 he／she＝前文有起點數的唯一人，沒有就看有帳的唯一人。"""
    m = _RN.match(t)
    if not m:
        return None
    s = m.group("S")
    if s.lower() in ("he", "she"):
        人 = _有起點的人(前文行) or {p for p, _ in _有帳的人(前文行)}
        S = next(iter(人)) if len(人) == 1 else None
    else:
        S = s.lower()
    if not S:
        return None
    if not (_有未知流(前文行) or (_有事件(前文行, S) and S not in _有起點的人(前文行))):
        return None
    n = m.group("n")
    x = re.sub(r"\s+now$", "", m.group("x") or "", flags=re.I)
    if n.startswith("$"):
        n, U = n[1:], "usd"
    else:
        U = _單(x) if x else _借單位(S, 前文行)
    if not U:
        return None
    return [f"have({S}, {U}, {n}, now)"]


def _偷未知(t, q, 主體, 前文行):
    """S VERB some of his|her X（拿走對方沒說的量）→ transfer(R, S, U, ?, -)；R＝前文有起點數、不是 S 的唯一人（Kirsten stole some of her meatballs）。"""
    m = re.match(r"^(?P<S>" + _名 + r")\s+" + _副 + r"(?P<v>[a-z]{3,})\s+some of (?:his|her)\s+(?P<u>" + _物 + r")(?:\s+(?:on|in|at) (?:his|her|the) [a-z]+)?\s*[.!]?$", t)
    if not m or m.group("v") in _非動:
        return None
    S = m.group("S").lower()
    人 = _有起點的人(前文行) - {S}
    if len(人) != 1:
        return None
    R = next(iter(人))
    U = _單(m.group("u"))
    if not any(p == R and u == U for p, u in _有帳的人(前文行)):
        return None
    return [f"transfer({R}, {S}, {U}, ?, -)"]


def _多N(t, q, 主體, 前文行):
    """S VERB N more [PP]（沒寫物、沒寫從誰；增加動詞從 概念詞表 查）→ change(S, 借來的物, N, -)（Pat earned 22 more during the week）。"""
    m = re.match(r"^(?P<S>" + _名 + r")\s+" + _副 + r"(?P<v>[a-z]{3,})\s+(?P<n>" + _數詞 + r")\s+more(?:\s+(?:during|in|on|at|over|for)\s+[a-z ]+)?\s*[.!]?$", t)
    if not m or not re.fullmatch(詞("增加動詞"), m.group("v"), re.I):
        return None
    S = m.group("S").lower()
    U = _借單位(S, 前文行)
    if not U:
        return None
    return [f"change({S}, {U}, {m.group('n')}, -)"]


# ───────────────────────── 倒裝總數句（If total N X S VERB.）─────────────────────────
def _倒總(t, q, 主體, 前文行):
    """If total N X S VERB. → have(S, X, N, now)（總數，倒裝；MAWPS 同義詞替換題）。「total」從 概念詞表（總共）查。"""
    m = re.match(r"^If\s+" + 詞("總共", 只=("total",)) + r"\s+(?P<n>" + _數詞 + r")\s+(?P<x>" + _物 + r")\s+(?P<S>" + _名 + r")\s+(?P<v>[a-z]{3,})\s*[.!]?$", t)
    if not m or m.group("v") in _非動:
        return None
    x = m.group("x")
    return [f"have({m.group('S').lower()}, {_單(x)}, {m.group('n')}, now)"]


def _容器量(t, q, 主體, 前文行):
    """S VERB N <容器>s of X → have(S, 容器, N, -)（X 的總數由後面的倒裝總數句給；MAWPS 同義詞替換題 procure／take／obtain）。"""
    m = re.match(r"^(?P<S>" + _名 + r")\s+" + _副 + r"(?P<v>[a-z]{3,})\s+(?P<n>" + _數詞 + r")\s+(?P<c>" + 詞("容器") + r")\s+of\s+(?P<x>" + _物 + r")\s*[.!]?$", t)
    if not m or m.group("v") in _非動:
        return None
    return [f"have({m.group('S').lower()}, {_單(m.group('c'))}, {m.group('n')}, -)"]


最近型 = None


def 讀(t, q, 主體=None, 前文行=None):
    global 最近型
    最近型 = None
    t = str(t).strip()
    if not t or t.endswith("?"):
        return None
    for 型, 開型, f in (("給取", "給取", lambda: _給(t, q, 主體, 前文行)), ("給取", "給取", lambda: _取(t, q, 主體, 前文行)),
                      ("均分", "均分", lambda: _均分(t, q, 主體, 前文行)), ("切片", "切片", lambda: _切片(t, q, 主體, 前文行)),
                      ("未知起點", "未知起點", lambda: _未知起點(t, q, 主體, 前文行)), ("最終量", "未知起點", lambda: _最終量(t, q, 主體, 前文行)),
                      ("未知量", "未知量", lambda: _給未知(t, q, 主體, 前文行)), ("未知量", "未知量", lambda: _得未知(t, q, 主體, 前文行)),
                      ("現有量", "未知量", lambda: _現有量(t, q, 主體, 前文行)),
                      ("未知量", "未知量", lambda: _偷未知(t, q, 主體, 前文行)), ("多N", "增加量", lambda: _多N(t, q, 主體, 前文行)),("倒裝總數", "倒裝總數", lambda: _倒總(t, q, 主體, 前文行)),
                      ("倒裝總數", "倒裝總數", lambda: _容器量(t, q, 主體, 前文行))):
        if not 開(開型):
            continue
        try:
            r = f()
        except Exception:
            r = None
        if r:
            最近型 = 型
            return r
    return None


# ───────────────────────── 所求（問句接回前文）─────────────────────────
def 所求(qs, lines, ask_old=None, 型們=()):
    """拆接用過時，問句也接回前文：MAWPS 問句常帶同義詞雜訊（have join／together／take away／minus），構式問句讀成怪值或讀不出。
    →「How many [X] [does|did] S have …」＝問 S 的 X；前文有沒說的起點就問起點，沒有就問現在。
      均分：How many would each Y get → div(物, Y 個數)；切片：How many [X] Ys → have(S, Y, ?, now)。
    只在 ask_old 沒有或和這裡算的不同才回；沒把握（人不唯一、物不唯一）回 None。"""
    if not 型們 or not 開("所求"):
        return None
    qs = str(qs).strip()
    ql = qs.lower()
    if not re.match(r"(?:now,?\s+)?how (?:many|much)\b", ql):
        return None
    facts = _事實(lines)
    if "未知量" in 型們:
        流 = _有未知流(lines)
        if 流 and re.match(r"(?:now,?\s+)?how (?:many|much)\b", ql):
            # 命名未知量 a＝這一筆流量；問 a ＝ 現在量 − 起點量（只算新增的資訊；解題器 sub 兩時點、事件行的 ? 當未知）
            U = 流[1][2] if 流[0] == "transfer" else 流[1][1]
            mw = re.match(r"(?:now,?\s+)?how (?:many|much) ([a-z]+)", ql)
            if mw and mw.group(1) not in ("did", "does", "do", "more", "are", "is", "was", "were", "has", "have", "had", "will") \
                    and _單(mw.group(1)) != U:
                return None             # 問的物和事件的物不同（How many oranges …）→ 不替它答
            for 位, R in ((1, 流[1][1]), (0, 流[1][0])) if 流[0] == "transfer" else ((1, 流[1][0]),):
                # 位 1＝收方（現在−起點）、位 0＝送方（起點−現在）；帳在有起點＋現在兩個數的那個人身上
                有 = [(p, a) for p, a in facts if p == "have" and a[:2] == [R, U]]
                動 = [(p, a) for p, a in facts if p in ("transfer", "change") and (R in a[:2] and U in a[:3])]
                起 = [a for p, a in 有 if a[3:4] == ["start"] and a[2] != "?"]
                現 = [a for p, a in 有 if a[3:4] == ["now"] and a[2] != "?"]
                if len(起) == 1 and len(現) == 1 and len(動) == 1:
                    if 位 == 1:
                        want = f"sub(have({R}, {U}, ?, now), have({R}, {U}, ?, start))"
                    else:
                        want = f"sub(have({R}, {U}, ?, start), have({R}, {U}, ?, now))"
                    return want if _norm(ask_old) != _norm(want) else None
            return None
    if "倒裝總數" in 型們:
        m = re.search(r"how many (?P<x>[a-z][a-z-]*(?: [a-z][a-z-]*)?) (?:are |is )?(?:in|per|for) each (?P<c>[a-z]+)", ql)
        if m:
            c = _單(m.group("c"))
            for p, a in facts:
                if p == "have" and len(a) >= 4 and a[1] == c and a[2] != "?":
                    S = a[0]
                    for p2, a2 in facts:
                        if p2 == "have" and a2[0] == S and a2[3:4] == ["now"] and a2[1] != c and _單(m.group("x")).split()[-1] in a2[1]:
                            want = f"div(have({S}, {a2[1]}, ?, now), have({S}, {c}, ?, -))"
                            return want if _norm(ask_old) != _norm(want) else None
    if "均分" in 型們 and not ask_old:
        for i, (p, a) in enumerate(facts):
            if p == "have" and len(a) >= 4 and a[3] == "start" and i + 1 < len(facts):
                p2, a2 = facts[i + 1]
                if p2 == "have" and a2[0] == a[0] and len(a2) >= 4 and a2[3] == "-" and a2[1] != a[1] \
                        and re.search(r"\beach\s+" + re.escape(a2[1]) + r"s?\b", ql):
                    return f"div(have({a[0]}, {a[1]}, ?, start), have({a[0]}, {a2[1]}, ?, -))"
    if "切片" in 型們:
        for p, a in facts:
            if p == "rate" and len(a) == 4 and a[0] == "-":
                Y, X = a[1], a[3]
                if re.search(r"how many (?:" + re.escape(X) + r"s? )?" + re.escape(Y) + r"s?\b", ql):
                    人 = {pp for pp, u in _有帳的人(lines) if u == X}
                    if len(人) == 1:
                        want = f"have({next(iter(人))}, {Y}, ?, now)"
                        return want if _norm(ask_old) != _norm(want) else None
    if ({"給取", "未知起點", "最終量"} & set(型們)) and re.search(r"\b(?:have|has|had)\b", ql):
        人們 = {p for p, _ in _有帳的人(lines) if re.search(r"\b" + re.escape(p) + r"\b", ql)}
        if len(人們) != 1:
            return None
        S = next(iter(人們))
        def _見(u):
            return re.search(r"\b" + re.escape(u) + r"(?:s|es)?\b", ql) or (u.endswith("y") and re.search(r"\b" + re.escape(u[:-1]) + r"ies\b", ql))
        物們 = {u for p, u in _有帳的人(lines) if p == S and u not in _非人 and _見(u)}
        if len(物們) != 1:
            return None
        U = next(iter(物們))
        未知 = any(p == "have" and a[:3] == [S, U, "?"] and a[3:4] == ["start"] for p, a in facts)
        want = f"have({S}, {U}, ?, " + ("start" if 未知 else "now") + ")"
        if 未知 and not re.search(r"\b(?:had|have|has)\b", ql):
            return None
        if _norm(ask_old) != _norm(want):
            return want
    return None


def _norm(x):
    return re.sub(r"\s+", "", str(x or "").lower())
