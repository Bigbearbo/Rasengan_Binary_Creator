r"""多層組式的外殼（Claude子代理-模擬器守恆與組式，11-30；需求清單 N1）。
使用者 11-30 05:1x：「N1太基礎了，模擬器自己做?…適合加在模擬器，或是外面的殼」；
05:2x：「兩層計算是運算的結果儲存再運算，有這個概念的話只要資源夠，就能做很多層的運算」。

做法：每一步算出來的結果都存成一個「具名量」（名字、值、從哪幾筆來、什麼運算、主人、時點）。下一步把具名量當普通事實用。
  所以層數不寫死；只設步數上限（預設 8），超過就拒。解題紀錄＝整棵具名量樹（印 樹()）。
這支只提供三樣共用的東西，給 守恆帳本.py 和自己的「家族合計」用：
  1. 具名量庫（存、取、印樹）
  2. 換算圖：卡上「1 個 A＝k 個 B」的行（have(A, B, k, -)、rate(A, B, k, A／each)、cut(A, B, k)、#常識 行）
     ＋ 轉換層.換算率（時間／長度／重量…）＋「同字頭」子類（cucumber sandwich → sandwich，係數 1）。
  3. 家族合計：所求 P(主, U, ?, 標) 卡上沒有同名行，但有 ≥2 行同謂詞、同主人、不同單位 → 各自換成 U 再相加。
守門（不准猜）：
  ‧ 換算路徑不唯一（兩條路係數不同）→ 拒；子類只收「同字頭」（不收 WordNet 遠親：chair ⊂ people 是靠「主席」連上的）。
  ‧ 家族裡有兩行單位互為子類（會重複算）→ 拒。
  ‧ 所求的標籤要是合計類（total、in all、altogether…或沒寫）；具體標籤（pool cleaning）不是合計 → 拒。
  ‧ 卡上每個寫了數的行都要用到；用不到 → 拒（Dot 11-30 04:40：門檻／另一人不是略過理由）。
重複事件（每天、每週、直到…）還沒做，介面留在 具名量 的「運算＝重複」：模擬側一步一個時點存一個具名量，
  認得出規律的就換成 產出層.重複 的乘法；兩邊在小次數時互驗（見 守恆帳本.py 檔頭）。
"""
import re
from fractions import Fraction as F
from 分層 import 正版卡翻譯 as T

呼, _切, _印 = T.呼, T._切, T._印
_問 = ("?", "？")
_數 = T._值字      # #361 整理R2：「卡上的數字字面」正則本體在 正版卡翻譯（原本 正版卡翻譯／兩層組式／帳本反解 三份逐字相同）
步數上限 = 8
合計字 = {"", "-", "total", "in total", "in all", "all", "altogether", "combined", "whole", "overall", "together", "sum",
        "all together", "in all together", "total amount"}


class 拒(Exception):
    pass


可分單位 = {"dollar", "cent", "usd", "euro", "pound", "meter", "kilogram", "kg", "gram", "liter", "foot", "feet", "inch", "yard",
        "mile", "ounce", "oz", "gallon", "cup", "centimeter", "cm", "km", "kilometer", "milliliter", "ml", "quart", "pint", "ton",
        "hour", "minute", "second", "day", "week", "month", "year", "percent", "kilo", "acre", "degree", "mph"}


def 非整數不行(v, U):
    """數得出個數的東西（人、蘋果、份）答案不是整數 → True（該拒）。錢、長度、時間等可以有小數。"""
    return F(v).denominator != 1 and not (set(單數(U).replace("-", " ").split()) & 可分單位)


def 數值(s):
    s = str(s).strip().replace("$", "").replace(",", "")
    pct = s.endswith("%")
    v = F(s.rstrip("%"))
    return v / 100 if pct else v


def 是數(a):
    return not isinstance(a, 呼) and bool(_數.match(str(a).strip()))


def 單數(w):
    w = str(w).strip().lower()
    out = []
    for x in w.split():
        for a, b in (("ies", "y"), ("ches", "ch"), ("shes", "sh"), ("sses", "ss"), ("xes", "x"), ("s", "")):
            if x.endswith(a) and len(x) > len(a) + 2 and not x.endswith("ss"):
                x = x[: -len(a)] + b
                break
        out.append(x)
    return " ".join(out)


def 讀行(lines):
    """卡上的行 → [(行號, 呼, 原字串)]；不是呼叫的行跳過。"""
    out = []
    for i, l in enumerate(lines):
        raw = l.strip()
        try:
            k = T.J._body_end(raw)
        except Exception:
            continue
        t = _切(raw[:k])
        if isinstance(t, 呼):
            out.append((i, t, raw))
    return out


# ---------- 具名量 ----------
class 具名量庫:
    """每一步的結果存一筆：名、值、來源（行號或其他具名量的名）、運算、主人、時點。"""

    def __init__(self, 上限=步數上限):
        self.筆, self.上限 = {}, 上限

    def 存(self, 名, 值, 來源, 運算, 主人=None, 時點=None):
        if len(self.筆) >= self.上限 * 8:
            raise 拒("具名量太多")
        深 = 1 + max([self.筆[s]["深"] for s in 來源 if isinstance(s, str) and s in self.筆] or [0])
        if 深 > self.上限:
            raise 拒(f"超過 {self.上限} 層")
        # S 第四任：說數（帶說式）原樣留
        self.筆[名] = dict(值=值 if isinstance(值, F) else F(值), 來源=list(來源), 運算=運算, 主人=主人, 時點=時點, 深=深)
        return 名

    def 值(self, 名):
        return self.筆[名]["值"]

    def 樹(self, 名, 縮=0):
        r = self.筆[名]
        行 = ["  " * 縮 + f"{名} ＝ {_分(r['值'])}（{r['運算']}；主人 {r['主人'] or '-'}；時點 {r['時點'] or '-'}）"]
        for s in r["來源"]:
            行 += self.樹(s, 縮 + 1) if isinstance(s, str) and s in self.筆 else ["  " * (縮 + 1) + f"卡上第 {s} 行" if isinstance(s, int) else "  " * (縮 + 1) + str(s)]
        return 行


def _分(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


# ---------- 換算圖 ----------
def 換算邊(行們):
    """卡上的「1 個 A＝k 個 B」→ [(A, B, k, 行號)]。"""
    邊 = []
    for i, t, raw in 行們:
        n, a = t.名, list(t)
        if any(isinstance(x, 呼) for x in a[:2]) or len(a) < 3:
            continue
        A, B = 單數(a[0]), 單數(a[1])
        if n == "have" and len(a) == 4 and 是數(a[2]) and str(a[3]).strip().lower() in ("-", "each", "per", "") and A != B:
            邊.append((A, B, 數值(a[2]), i))
        elif n == "rate" and len(a) == 4 and 是數(a[2]) and not isinstance(a[3], 呼):
            per = 單數(a[3])
            if per in (A, "each", "per") and A != B:
                邊.append((A, B, 數值(a[2]), i))
            elif per not in (A, B):
                邊.append((per, B, 數值(a[2]), i))        # rate(cat, feet, 8, minute)：1 minute＝8 feet
        elif n in ("cut", "split", "divide") and len(a) == 3 and 是數(a[2]) and A != B:
            邊.append((A, B, 數值(a[2]), i))
    return 邊


def _字頭子類(a, b):
    """a 是 b 的「同字頭」子類（cucumber sandwich ⊂ sandwich）。"""
    if " of " in a and " of " not in b:                 # pair of earrings 不是一種 earring（train-1060）；bag of marbles 也不是
        return False
    x, y = a.split(), b.split()
    return len(x) > len(y) and x[-len(y):] == y


def 換算(u, U, 邊, 深=4):
    """1 個 u ＝ 幾個 U：回 (係數, 用到的行號集合, 路徑字)；找不到 → None；兩條路係數不同 → 拒。"""
    u, U = 單數(u), 單數(U)
    if u == U:
        return F(1), set(), u
    圖 = {}
    for A, B, k, i in 邊:
        圖.setdefault(A, []).append((B, k, {i}))
        圖.setdefault(B, []).append((A, 1 / k, {i}))
    結果 = []

    def 走(x, 係, 用, 路, 剩):
        if x == U:
            結果.append((係, 用, 路)); return
        if 剩 == 0:
            return
        nxt = list(圖.get(x, []))
        for y in list(圖):                                 # 同字頭子類：係數 1
            if _字頭子類(x, y):
                nxt.append((y, F(1), set()))
        if _字頭子類(x, U):
            nxt.append((U, F(1), set()))
        for y, k, i in nxt:
            if y in 路.split("→"):
                continue
            走(y, 係 * k, 用 | i, 路 + "→" + y, 剩 - 1)
    走(u, F(1), set(), u, 深)
    if not 結果 and " of " in u:                       # oz of ice → 量的單位是 oz（of 後面是什麼東西）
        r = 換算(u.split(" of ", 1)[0].strip(), U, 邊, 深)
        if r is not None:
            return r
    if not 結果:                                       # 卡上沒有 → 標準換算（時間／長度／重量…）
        try:
            from 分層 import 轉換層 as C
            return F(C.換算率(u, U)), set(), f"{u}→{U}（標準換算）"
        except Exception:
            return None
    if len({r[0] for r in 結果}) > 1:
        raise 拒(f"換算 {u}→{U} 有兩條路、係數不同")
    return min(結果, key=lambda r: len(r[2]))


# ---------- 家族合計（不帶事件的多層組式） ----------
_事件名 = {"give", "transfer", "lend", "pass", "sell", "buy", "change", "spend", "pay", "eat", "lose", "use", "donate"}


import sys as _sys
自帶率開 = "--不要A2自帶率" not in _sys.argv
# A2 第十任（12-01，#361 缺連結；#363 階2 率×量合計）：train-799「4 tables, 1 sofa and 2 chairs that have 4 legs each.
#   There are also 3 tables with 3 legs each, 1 table with 1 leg, and 1 rocking chair with 2 legs」問房間幾條腿。兩條連結沒接：
#   ①萬用率 rate(-, leg, 4, each) 不知道套到誰 → 只套到「同一句」的家族行（table、sofa、chair），它們自己沒有到 leg 的率；
#   ②rocking chair ⊂ chair 被「會重複算」擋下；換算也會走 rocking chair→chair→leg（×4）跟自帶的 ×2 打架。
#     兩種都卡上自帶「每個幾 leg」而且數不同 → 不可能是同一批（rocking chair 若算在 4 腿的 chairs 裡就該是 4 腿）→ 分開算，直接用自帶的率。
#   暫解：屬「誰的每個幾」（率的適用範圍）的子集；之後併入通用的萬用主人範圍（開發卡 rate(-, …) 約 50 張，要整批驗）。

推算成員開 = "--不要C十九家族推算" not in _sys.argv
# C 第十九任（12-01，前瞻封存洞 train-2395；缺連結，用既有塊 家族合計，不做新積木）：
#   「chef 服務 58 adults、children 比 adults 少 35、seniors 是 children 兩倍，問 total number of guests」卡上是
#     serve(chef, adult, 58)、serve(chef, child, sub(serve(chef, adult, ?), 35))、serve(chef, senior, mul(2, serve(chef, child, ?)))、
#     ask(serve(chef, guest, ?))。家族合計 斷在兩處連結：
#   ①推算成員：值是式子、只引用同家族（同謂詞同主人）別的成員的行，不算成員 →「家族不到兩筆」。照引用逐一代回成數（說數照帶出處）。
#   ②人類上位：adult／child／senior → guest 沒有換算邊。圈 裡成員和所求都是「人」、所求不是任何成員、問句有合計字 → 每個 ×1。
#     暫解：屬「上位詞合計」的子集（只收 人）；之後併進 圈 的通用上位（反解一次.並列合計 上位詞 分支也是同一件事）。
#   開關 --不要C十九家族推算（模組內，預設開；兩處連結同一個開關）。
_合計問字 = re.compile(r"\b(total|in all|altogether|all together|combined|in total|sum)\b")

單筆換算開 = "--不要C二一單筆換算" not in _sys.argv
# C 第二十一任（12-01，前瞻封存洞 train-3319；缺連結，用既有塊 家族合計 的換算圖，不做新積木）：
#   「10 公尺的毛線剪成 5 等份，3 份拿去鉤織，用了幾公尺」卡上 have(yarn, meter, 10)、cut(yarn, equal part, 5)、
#     use(crocheting, part, 3)、ask(use(crocheting, meter, ?))。換算圖本來就有 yarn→meter（×10）、yarn→equal part（×5），
#     斷在兩處連結：①家族只有一筆（不是合計，是單筆換單位）→「家族不到兩筆」／所求標籤不是合計；
#     ②part 和 equal part：equal 只是「等分」的修飾，換算圖找不到 part。
#   做法：所求沒有合計標籤、同謂詞同主人剛好一筆、單位不同、換算要走 ≥1 條卡上的邊 → 照換算圖換單位；
#     只在這條路上把「equal X」當 X（邊兩端改名）。其他守門（事件、沒用到的事實、整數）照舊。


def _推算成員(行們, P, 主, 家, 源):
    """家族外、同謂詞同主人、值是式子的行 → 代回成數。回 ({行號: 說數}, [(行號, 新行)])；有一行代不回 → None。"""
    已 = {單數(t[1]): 源(i, 2, 數值(t[2])) for i, t in 家}
    待 = [(i, t, raw) for i, t, raw in 行們 if t.名 == P and len(t) >= 3 and not isinstance(t[0], 呼) and 單數(t[0]) == 主
          and not isinstance(t[1], 呼) and isinstance(t[2], 呼)]
    if not 待:
        return None
    from 說式 import 數 as _說

    def 值(x, raw):
        if not isinstance(x, 呼):
            if not 是數(x):
                raise 拒("不是數")
            return _說.句數(_說.句字(str(x).strip(), raw), 數值(x))
        if x.名 == P and len(x) >= 3 and not isinstance(x[0], 呼) and 單數(x[0]) == 主 and str(x[2]).strip() in _問:
            w = 單數(x[1])
            if w not in 已:
                raise KeyError(w)
            return 已[w]
        if x.名 in ("add", "sub", "mul", "div") and len(x) >= 2:
            v = [值(a, raw) for a in x]
            out = v[0]
            for b in v[1:]:
                out = out + b if x.名 == "add" else out - b if x.名 == "sub" else out * b if x.名 == "mul" else out / b
            return out
        raise 拒("式子裡有別的引用")
    值們, 新 = {}, []
    while 待:
        動 = False
        for e in list(待):
            i, t, raw = e
            try:
                v = 值(t[2], raw)
            except KeyError:
                continue
            except (拒, ZeroDivisionError):
                return None
            w = 單數(t[1])
            if w in 已 or F(v) <= 0:
                return None
            已[w] = 值們[i] = v
            新.append((i, 呼(t.名, [t[0], t[1], 分數字(F(v))] + list(t[3:]))))
            待.remove(e)
            動 = True
        if not 動:
            return None                        # 引用繞圈、或引用家族外的東西
    return 值們, 新


def 分數字(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def _人上位(單位們, U, 問):
    """成員和所求都是「人」（圈）、所求不是成員也不是成員的子類、問句有合計字 → True。"""
    if not _合計問字.search(問 or ""):
        return False
    from 分層 import 圈

    def 人(w):                                   # 只認 學過的類別（WordNet 上位詞太寬：cow 也會到 person）
        return str(圈.是子集(w, "person") or "").startswith("學過的類別")
    if U in 單位們 or not 人(U):
        return False
    return all(人(u) and not 圈.是子集(U, u) for u in 單位們)


def _句號(raw):
    import re as _re
    m = _re.search(r"#\s*(\d+)\s*$", raw or "")
    return int(m.group(1)) if m else None


def _自帶率(行們, 家, U, P):
    """家族各單位 → (每個幾 U, 行號)：卡上 rate(X, U, k, X／each) 直接寫的；沒寫的、跟唯一一行同句的萬用率 rate(-, U, k, each) 套上。"""
    原 = {i: raw for i, _, raw in 行們}
    直接 = {}
    for i, t, _ in 行們:
        if t.名 == "rate" and len(t) == 4 and not any(isinstance(z, 呼) for z in t) and 是數(t[2]) and 單數(t[1]) == U:
            A, per = 單數(t[0]), 單數(t[3])
            if A not in ("-", "", "—") and per in (A, "each", "per"):
                if A in 直接 and 直接[A][0] != 數值(t[2]):
                    return {}
                直接[A] = (數值(t[2]), i)
    萬 = [(i, t) for i, t, _ in 行們 if t.名 == "rate" and len(t) == 4 and not any(isinstance(z, 呼) for z in t) and 是數(t[2])
         and 單數(t[1]) == U and str(t[0]).strip() in ("-", "", "—") and 單數(t[3]) in ("each", "per")]
    for j, w in 萬:
        號 = _句號(原.get(j))
        if 號 is None or sum(1 for jj, _ in 萬 if _句號(原.get(jj)) == 號) != 1:
            continue
        套 = [單數(t[1]) for i, t in 家 if _句號(原.get(i)) == 號 and 單數(t[1]) not in 直接]
        if not 套:
            continue
        for x in 套:
            直接[x] = (數值(w[2]), j)
    return 直接


# C 第二十任（12-01，前瞻洞 train-1688；缺連結）：拆所求 拆不了（帳欄 ask 還是算式 mul(add(drink(…), drink(…)), have(pint, cup, ?))）
#   → 算式整個丟掉、不讀；所求改從英文問句造：How many <U> … the two／three… <群> … <P>（問句有卡上的謂詞 P）、
#   卡上 P 的數值行主人剛好 n 個（＝問句的群人數）→ 主人都換成那個群、所求 P(群, U, ?, total)，交回 家族合計（各行換成 U 相加）。
#   --不要C二十群體合計 可關。
群體合計開 = "--不要C二十群體合計" not in _sys.argv
# A1 第二十一任（12-03 批次33 train-870）：家族裡兩行同主同物、標籤一個是另一個加幾個字（bake／bake that day）→ 後者多半是前者的修訂版
#   （「那天烤的時間是平常的 2 倍」）或細分，一起加會重複算（1＋1.5＋1＋3＝6.5，應 1＋3＋1＝5）。卡上寫不出「取代」關係，缺連結 → 拒。
#   --不要A1二一標籤包含 可關（模組內，預設開）。
標籤包含開 = "--不要A1二一標籤包含" not in _sys.argv
_標虛字 = {"the", "of", "a", "an", "in", "on", "at", "to", "total", "-", ""}


def _標字(t):
    return frozenset(w for w in re.findall(r"[a-z0-9]+", str(t).lower()) if w not in _標虛字)


def 標籤包含(家):
    """家＝[(i, t)]：回 (甲, 乙) 兩個標籤（甲 ⊊ 乙，同單位）；沒有 → None。"""
    for a in range(len(家)):
        for b in range(len(家)):
            if a == b or 單數(家[a][1][1]) != 單數(家[b][1][1]):
                continue
            ta, tb = _標字(家[a][1][3] if len(家[a][1]) > 3 else ""), _標字(家[b][1][3] if len(家[b][1]) > 3 else "")
            if ta and ta < tb:
                return str(家[a][1][3]).strip(), str(家[b][1][3]).strip()
    return None


_群數詞 = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "both": 2}
_算子 = {"add", "sub", "mul", "div"}


def _群體所求(行們, lines):
    """回改寫後的 lines；條件不合回 None。"""
    _q = next((raw for _, t, raw in 行們 if t.名 == "ask"), "")
    問 = (re.search(r'"([^"]*)"', _q) or [None, ""])[1].lower()
    m = re.search(r"\bhow many ([a-z]+)\b", 問)
    g = re.search(r"\b(?:the )?(two|three|four|five|six|both)(?: of the)? ([a-z]+)\b", 問)
    if not m or not g:
        return None
    U, n = 單數(m.group(1)), _群數詞[g.group(1)]
    謂 = {t.名 for _, t, _ in 行們 if t.名 not in ("ask", "have", "rate", "price") and re.search(rf"\b{re.escape(t.名)}\b", 問)}
    if len(謂) != 1:
        return None
    P = next(iter(謂))
    家 = [t for _, t, _ in 行們 if t.名 == P]
    if not 家 or any(len(t) < 3 or isinstance(t[0], 呼) or not 是數(t[2]) for t in 家):
        return None
    主們 = {str(t[0]).strip() for t in 家}
    if len(主們) != n or len(家) != n:
        return None
    of = re.search(r"\bhow many [a-z]+ of ([a-z]+)", 問)          # cups of coffee：只問其中一種 → 不是全家合計
    if of and any(of.group(1) in 單數(t[1]).split() for t in 家) and not all(of.group(1) in 單數(t[1]).split() for t in 家):
        return None
    群 = f"{g.group(1)} {g.group(2)}"
    新 = []
    for l in lines:
        s = str(l)
        if re.match(r"\s*ask\(", s):
            尾 = s[s.index('"'):] if '"' in s else ""
            新.append(f"ask({P}({群}, {U}, ?, total)). {尾}".rstrip())
            continue
        for o in 主們:
            s2 = re.sub(rf"^(\s*){re.escape(P)}\(\s*{re.escape(o)}\s*,", rf"\g<1>{P}({群},", s)
            if s2 != s:
                s = s2
                break
        新.append(s)
    return 新


def 答(lines):
    行們 = 讀行(lines)
    asks = [t for _, t, _ in 行們 if t.名 == "ask"]
    if len(asks) != 1 or len(asks[0]) != 1 or not isinstance(asks[0][0], 呼):
        return {"status": "拒", "reason": "家族合計：問題不是剛好一個量"}
    Q = asks[0][0]
    if 群體合計開 and Q.名 in _算子:
        新 = _群體所求(行們, lines)
        if 新 is None:
            return {"status": "拒", "reason": "家族合計：所求是算式，問句也讀不出群體合計"}
        return 答(新)
    if len(Q) < 3 or isinstance(Q[0], 呼) or isinstance(Q[1], 呼) or str(Q[2]).strip() not in _問:
        return {"status": "拒", "reason": "家族合計：所求不是 P(主, 單位, ?, 標)"}
    P, 主, U = Q.名, 單數(Q[0]), 單數(Q[1])
    標 = str(Q[3]).strip().lower() if len(Q) > 3 else ""
    if 標 not in 合計字 and "total" not in 標 and not 標.startswith("all "):
        return {"status": "拒", "reason": f"家族合計：所求標籤不是合計（{標}）"}
    if any(t.名 in _事件名 for _, t, _ in 行們 if t.名 != P):
        return {"status": "拒", "reason": "家族合計：卡上有事件，交給守恆帳本"}
    家 = [(i, t) for i, t, _ in 行們 if t.名 == P and len(t) >= 3 and not isinstance(t[0], 呼) and 單數(t[0]) == 主
          and not isinstance(t[1], 呼) and 是數(t[2])]
    if any(單數(t[1]) == U and (str(t[3]).strip().lower() if len(t) > 3 else "") == 標 for _, t in 家):
        return {"status": "拒", "reason": "家族合計：卡上已有同單位同標籤的行（交給一般程式腦）"}
    推值, 人上位 = {}, False
    _q = next((raw for _, t, raw in 行們 if t.名 == "ask"), "")
    _問句 = (re.search(r'"([^"]*)"', _q) or [None, ""])[1].lower()
    # C 二十一：所求沒標籤、問句沒合計字、同謂詞同主人剛好一筆而且單位不同 → 只試「單筆換單位」
    只換算 = (單筆換算開 and 標 in ("", "-") and len(家) == 1 and 單數(家[0][1][1]) != U and not _合計問字.search(_問句))
    if 推算成員開 and 家 and _合計問字.search(_問句) and not 只換算:   # C 第十九任：①推算成員（見 _推算成員）；問句要明說合計（3961 問回家要多久，方向會抵銷）
        from 說式 import 數 as _說0
        _原0 = {i: raw for i, _, raw in 行們}
        _行0 = {i: t for i, t, _ in 行們}
        _r = _推算成員(行們, P, 主, 家, lambda i, j, v: _說0.句數(_說0.句字(str(_行0[i][j]).strip(), _原0.get(i, "")), v))
        if _r:
            推值 = _r[0]
            家 = sorted(家 + _r[1], key=lambda e: e[0])
    if len(家) < 2 and not 只換算:
        return {"status": "拒", "reason": "家族合計：家族不到兩筆"}
    if 標籤包含開 and (含 := 標籤包含(家)):
        return {"status": "拒", "reason": f"家族合計：標籤「{含[0]}」被「{含[1]}」包含，後者多半是前者的修訂或細分，相加會重複算"}
    直接 = _自帶率(行們, 家, U, P) if 自帶率開 else {}
    單位們 = [單數(t[1]) for _, t in 家]
    if 推算成員開 and 推值:                   # C 第十九任：②人類上位（只在有推算成員時開，不動舊的家族）
        人上位 = _人上位(單位們, U, _問句)
    for a in 單位們:
        for b in 單位們:
            if a != b and (_字頭子類(a, b)) and not (a in 直接 and b in 直接 and 直接[a][0] != 直接[b][0]):
                return {"status": "拒", "reason": f"家族合計：{a} 和 {b} 會重複算"}
    庫 = 具名量庫()
    # S 第四任（說式）：卡上字面 → 說數（葉＝源(那一行原句, 字面)）；換算邊、自帶率的 k 也帶出處；答案交 VM（說式\數.交）
    from 說式 import 數 as _說
    原 = {i: raw for i, _, raw in 行們}
    行t = {i: t for i, t, _ in 行們}
    源 = lambda i, j, v: _說.句數(_說.句字(str(行t[i][j]).strip(), 原.get(i, "")), v)
    直接 = {x: (源(j, 2, k), j) for x, (k, j) in 直接.items()}
    try:
        邊 = [(A, B, 源(i, 2, k), i) for A, B, k, i in 換算邊([(i, t, r) for i, t, r in 行們 if t.名 != P])]
        if 只換算:                           # C 二十一：equal X ＝ X（等分只是修飾）；只在單筆換單位這條路
            _去 = lambda w: w[6:] if w.startswith("equal ") else w
            邊 = [(_去(A), _去(B), k, i) for A, B, k, i in 邊]
        用 = {i for i, _ in 家}
        小計們 = []
        for i, t in 家:
            if 單數(t[1]) in 直接:
                k, j = 直接[單數(t[1])]
                用.add(j)
                名 = 庫.存(f"{主}.{單數(t[1])}→{U}#{i}", 源(i, 2, 數值(t[2])) * k, [i, j], f"每個 {單數(t[1])} {_分(k)} 個 {U}（卡上自帶）", 主,
                        str(t[3]).strip() if len(t) > 3 else None)
                小計們.append(名)
                continue
            r = 換算(t[1], U, 邊)
            if r is None and 人上位:
                r = (1, set(), f"{單數(t[1])}⊂人、{U}⊂人（上位合計）")
            if r is None:
                return {"status": "拒", "reason": f"家族合計：{單數(t[1])} 換不到 {U}"}
            k, 行, 路 = r
            if 只換算 and not 行:
                return {"status": "拒", "reason": "家族合計：單筆換單位沒走卡上的換算行"}
            用 |= 行
            名 = 庫.存(f"{主}.{單數(t[1])}→{U}#{i}", (推值[i] if i in 推值 else 源(i, 2, 數值(t[2]))) * k, [i] + sorted(行), f"換算 {路}（×{_分(k)}）", 主,
                    str(t[3]).strip() if len(t) > 3 else None)
            小計們.append(名)
        總 = 庫.存(f"{主}.{U}（{P}，合計）", sum(庫.值(n) for n in 小計們), 小計們, "相加", 主, 標 or None)
    except 拒 as e:
        return {"status": "拒", "reason": f"家族合計：{e}"}
    for i, t, raw in 行們:
        if t.名 == "ask" or i in 用:
            continue
        if any(是數(a) for a in t) or (len(t) and any(isinstance(a, 呼) for a in t)):
            return {"status": "拒", "reason": f"家族合計：有事實沒用到（{t.名}）"}
    v = 庫.值(總)
    if v <= 0:
        return {"status": "拒", "reason": "家族合計：答案不是正數"}
    if 只換算 and F(v).denominator != 1:
        return {"status": "拒", "reason": "家族合計：單筆換單位得到非整數（可能要取整，交給取整積木）"}   # train-1010 rounded
    if 非整數不行(v, U):
        return {"status": "拒", "reason": f"家族合計：{U} 的個數不是整數"}
    return _說.交({"status": "ok", "value": _分(v), "積木": "家族合計", "樹": 庫.樹(總)}, lines, v, 格式=_分)


# ---------- 家族合計 的挑法：子類（S 第四任 12-01 照 說式\重疊表.md 合併：相加 正本＝家族合計） ----------
# 原 分層\子類合計.py（A3 第十八任，train-1792；S 第一任改說式）整塊搬進正本，挑格子法和觸發條件原樣留下：
#   上面的 答() 挑「同謂詞、同主人、不同單位、換算得過去」的行；這裡挑「同容器的 have(C, Xᵢ, vᵢ, each)、Xᵢ 都屬於上位詞 W
#   （常識\集合）」再乘容器個數。兩種挑法在開發卡 0 重疊（重疊表），所以各自觸發、不互相改答案。
#   子類合計.py 只剩轉接（開關 --不要A3子類合計、接法 其餘.答_原 家族迴圈最後，都不變）。
#   說式：只讀結構、說出 乘(加(格(have, C, X₁, each), …), 容器個數)，值由倉鼠 VM 從卡讀格算。
class 子類拒(Exception):
    pass


_子類禁 = re.compile(r"\b(not|never|than|more|fewer|less|left|remain|remaining|rest|each|per|average|percent|percentage|"
                  r"ratio|times|twice|half|cost|money|dollars?|spend|spent)\b|n't\b|%|\$")
_子類粗 = re.compile(r"類別＝")


def 子類答(lines):
    try:
        return _子類答(list(lines))
    except 子類拒 as e:
        return {"status": "拒", "reason": "子類合計：" + str(e)}


def _子類單(w):
    from 分層.百分比補集 import _單
    return _單(w)


def _子類是引用(a, C):
    return isinstance(a, 呼) and a.名 == "have" and len(a) >= 3 and _子類單(a[0]) == C and str(a[2]).strip() == "?"


def _子類說值(樹, lines):
    """說式：VM 從卡讀格算值；VM／出處守門拒 → 這塊拒（拒因＝回話句）。"""
    from 說式 import 說 as _說
    try:
        return _說.執行(樹, lines)[0]
    except _說.說拒 as e:
        raise 子類拒(f"說式：{e}")


def _子類算(a, C, 值, 式, 說=False):
    from 分層 import 問句共用 as QC
    if 是數(a):
        v = 數值(a)
        return v, QC.分數字(v)
    if _子類是引用(a, C):
        X = _子類單(a[1])
        if X not in 式:
            raise 子類拒(f"引用的子類沒有值（{X}）")
        return 值.get(X), 式[X]
    if isinstance(a, 呼) and a.名 in ("mul", "add", "sub") and len(a) >= 2:
        對 = [_子類算(x, C, 值, 式, 說) for x in a]
        號 = {"mul": " × ", "add": " + ", "sub": " − "}[a.名]
        if 說:                                          # 說式：只讀形狀、說出式子，值交給 VM
            return None, 號.join(s for _, s in 對)
        v = 對[0][0]
        for x, _ in 對[1:]:
            v = v * x if a.名 == "mul" else v + x if a.名 == "add" else v - x
        return v, 號.join(s for _, s in 對)
    raise 子類拒(f"子類的值讀不懂（{_印(a)[:40] if isinstance(a, 呼) else a}）")


def _子類答(lines):
    from 分層 import 問句共用 as QC
    import 說式
    _單 = _子類單
    原 = QC.卡行解析(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == "ask"]
    if len(asks) != 1:
        raise 子類拒("所求不是剛好一個")
    q = asks[0][0]
    if len(q) != 1 or not isinstance(q[0], 呼) or q[0].名 != "have" or len(q[0]) < 3 or str(q[0][2]).strip() != "?":
        raise 子類拒("所求不是 have(O, W, ?)")
    O, W = _單(q[0][0]), _單(q[0][1])
    句 = " ".join(QC.取問句(asks[0][1]).lower().split())
    if _子類禁.search(句):
        raise 子類拒("問句是別的形狀")
    if not re.search(r"\b" + re.escape(W[:5]), 句):
        raise 子類拒(f"問句沒點名 {W}")
    if (m := re.search(r"\b" + re.escape(W) + r"s? of ([a-z]+)\b", 句)) and W in ("piece", "item", "kind", "type"):
        W = _單(m.group(1))                              # 「pieces of fruit」拆所求取到量詞 piece → 用 of 後面的上位詞
    說 = 說式.開
    待, 容, 率, 容鍵 = [], {}, [], {}
    for t, 尾 in 原:
        if t.名 in ("ask", "參考算法"):
            continue
        if t.名 == "event" and not any(是數(x) or isinstance(x, 呼) for x in t):
            continue
        if t.名 == "rate" and QC.常識行(尾) and len(t) == 4 and 是數(t[2]) and not any(isinstance(x, 呼) for x in t):
            率.append((_單(t[0]), _單(t[1]), 數值(t[2]), _單(t[3])))
            continue
        if t.名 == "have" and len(t) == 4 and _單(t[3]) == "each" and not isinstance(t[0], 呼) and not isinstance(t[1], 呼):
            待.append((_單(t[0]), _單(t[1]), t[2]))
            continue
        if t.名 == "have" and len(t) >= 3 and 是數(t[2]) and not any(isinstance(x, 呼) for x in t):
            容[(_單(t[0]), _單(t[1]))] = 數值(t[2])
            容鍵[(_單(t[0]), _單(t[1]))] = tuple(_單(x) for j, x in enumerate(t) if j != 2)   # 說式：這一格的鍵（拿掉值）
            continue
        raise 子類拒(f"有別的行（{_印(t)[:40]}）")
    if len(待) < 2 or len({c for c, _, _ in 待}) != 1:
        raise 子類拒("子類行不是同一容器的兩行以上 have(C, X, v, each)")
    C = 待[0][0]
    if len({x for _, x, _ in 待}) != len(待):
        raise 子類拒("同一子類兩行")
    值, 式 = {}, {}
    剩 = list(待)
    while 剩:                                           # 先算字面、再算引用（twice as many lilies）
        進 = False
        for e in list(剩):
            try:
                v, s = _子類算(e[2], C, 值, 式, 說)
            except 子類拒:
                continue
            值[e[1]], 式[e[1]] = v, s
            剩.remove(e)
            進 = True
        if not 進:
            raise 子類拒("子類的值算不出來（引用繞圈或讀不懂）")
    if 說:                                              # 說式：每個子類的值＝VM 讀 格(have, C, X, each)（守門「不是正數」要用）
        from 說式 import 說 as _說
        子說 = {X: _說.格("have", C, X, "each") for X in 式}
        值 = {X: _子類說值(子說[X], lines) for X in 式}
    from 常識 import 集合 as _集
    強 = False
    for X in 值:
        r = _集.屬於(X, W)
        if r.get("種") != "答" or r.get("值") != 1:
            raise 子類拒(f"{X} 不確定屬於 {W}（{r.get('句')}）")
        強 = 強 or not _子類粗.search(r.get("句", ""))
    if not 強:
        raise 子類拒(f"子類全靠粗類別才算進 {W}")
    if (O, C) in 容 and len(容) == 1 and not 率:
        n, n式 = 容[(O, C)], QC.分數字(容[(O, C)])
        n說 = ("格", "have", 容鍵[(O, C)])
    elif len(容) == 1 and len(率) == 1:
        (o, T), m = next(iter(容.items()))
        t0, c, r, t1 = 率[0]
        if o != O or t0 != T or t1 != T or c != C:
            raise 子類拒("容器個數接不上（have(O, T, n)＋rate(T, C, r, T)）")
        n式 = f"({QC.分數字(m)} × {QC.分數字(r)})"
        n說 = ("乘", ("格", "have", 容鍵[(o, T)]), ("格", "rate", (t0, c, t1)))
        n = _子類說值(n說, lines) if 說 else m * r
    else:
        raise 子類拒("容器個數不是剛好一條路")
    if any(v <= 0 for v in 值.values()) or n <= 0:
        raise 子類拒("有不是正數的量")
    if 說:                                              # 說式：答案＝VM 跑 乘(加(各子類格), 容器個數)
        全說 = ("乘", ("加",) + tuple(子說[x] for x in 值) if len(值) > 1 else 子說[next(iter(值))], n說)
        v = _子類說值(全說, lines)
    else:
        v = sum(值.values(), F(0)) * n
    if v.denominator != 1:
        raise 子類拒("答案不是整數")
    out = {"status": "ok", "value": QC.分數字(v), "積木": "其餘",
           "式": "(" + " + ".join(式[x] for x in 值) + f") × {n式}",
           "依據": f"子類合計（暫解）：{'、'.join(值)} 都屬於 {W}（常識\\集合）；每個 {C} 相加 × {C} 個數"}
    if 說:
        from 說式 import 說 as _說
        out["說"] = _說.說字(全說)
    return out
