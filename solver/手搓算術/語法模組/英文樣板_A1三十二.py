# -*- coding: utf-8 -*-
r"""A1 第三十二任【新增】GSM8K 所求結構族（接在 A1三十一 之後；只在英文讀解（含 A1二九／三十／三十一）都拒答時才試）。
不動原本會答的路徑。每族吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None（認不得就不答）。
所求一律寫成「所求＝前文具名變數組成的式子」（使用者示範拆解），不是每題一個樣板。

族（開關：--不要A1三十二X，X＝時序帳／段加總／每份／和約束／件量和；全部：--不要A1三十二樣板）
  （族 4 和約束、族 5 件量和 的說明寫在各族段落開頭）
  1 時序帳（使用者 10:10 經主 agent 定案：句子順序＝時間順序）：第一句現在式／過去式給起點狀態（具名量 x0），
     後面每個事件照句子順序往後排：x1＝x0 ∘ 事件1、x2＝x1 ∘ 事件2…（cut … P% shorter、spent half of it、another $5、doubled…）。
     出現 had＋過去分詞／before／after／now／earlier 這類順序標記 → 不答（照標記改順序的讀法還沒做）。
     問句沒有 now／originally → 問「所有事件之後」的狀態：所求＝x_末；問 spent／used（花掉）→ 所求＝x0−x_末。
  2 段加總（使用者 10:07 裁定 train-1806）：一個總行程（trip／journey／total time）由幾個活動段組成，各段＝具名變數
     （段名＝活動動詞原形；stuck in traffic 是自己一段，不算 driving）；「for K times as long as P was VERBing」省略的單位是時長，
     沿用被比的那段。問 trip／total／altogether → 所求＝Σ 各段。
  3 每份：所求＝總量÷份數。總量＝前文同單位具名量之和（含 N 個 K-單位容器＝N×K），份數＝問句的 N-單位一份（How many 10 oz servings）
     或 each／per 後面那個集合的個數；除不盡且物不可分 → 捨去並標【捨去餘數】（常識 集合.可分；查不到就不答）。

防線：題裡每個數字都要被吃掉（沒吃到＝樣板外 → 不答）；每一句都要讀得懂（有讀不懂的句子 → 不答）。
"""
import re
import sys
from fractions import Fraction

import 英文樣板_A1三十一 as _A31

# 螺旋宣告：宣告\A1三十二_GSM8K所求結構.json

_NUM = _A31._NUM
_數字 = _A31._數字
_K = _A31._K
_值 = _A31._值
_k = _A31._k
_句們 = _A31._句們
_數們 = _A31._數們
_單數 = _A31._單數
_ok = _A31._ok


def _全數(s):
    """句中所有數（含 12-oz 這種連字號單位前的數；A1三十一 的 _數們 不收連字號）"""
    return re.findall(rf"(?i)(?<![\w./])(?:\d+/\d+|{_數字})(?![\w/])", s)


def _開(x):
    return "--不要A1三十二樣板" not in sys.argv and f"--不要A1三十二{x}" not in sys.argv


_順序標記 = r"\b(?:had (?:been |already )?[a-z]+(?:ed|en|t)|before|after|now|earlier|previously|originally|at first|initially|beforehand|first|then|later)\b"


def _原形(w):
    """接主程式 語形\\還原.py（不另寫詞形表）"""
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "語形")
    if p not in sys.path:
        sys.path.insert(0, p)
    import 還原
    r = 還原.還原(w)
    return r[0]["原形"] if r else w.lower()


# ───────────────────────── 族 1：時序帳 ─────────────────────────
_起動 = r"(?:is|was|are|were|has|had|have|brought|brings|starts? with|started with|weighs|weighed|measures|measured|saved|saves|earned|earns|received|receives|got|gets|collected|collects|bought|buys|owns|owned|is given|was given|stands?|stood)"
_減動 = r"(?:spent|spends|spend|gave|gives|give|gave away|gives away|used|uses|use|lost|loses|lose|ate|eats|eat|sold|sells|sell|donated|donates|paid|pays|pay|threw away|throws away|cut off|cuts off|removed|removes|drank|drinks|took|takes|withdrew|withdraws|shared|shares|put|puts)"
_增動 = r"(?:got|gets|received|receives|earned|earns|found|finds|added|adds|bought|buys|saved|saves|won|wins|gained|gains|collected|collects|picked|picks|grew|grows|deposited|deposits|made|makes)"
_長詞 = {"shorter": -1, "less": -1, "smaller": -1, "lighter": -1, "lower": -1, "cheaper": -1, "fewer": -1,
        "longer": 1, "more": 1, "bigger": 1, "larger": 1, "heavier": 1, "higher": 1, "taller": 1}
_倍變 = {"doubled": 2, "doubles": 2, "tripled": 3, "triples": 3, "quadrupled": 4, "halved": Fraction(1, 2), "halves": Fraction(1, 2)}


def _事件(子, x):
    """一個事件子句作用在現況 x 上 → (新 x, 吃了幾個數, 說明, 是減)／None"""
    子 = 子.strip().rstrip(".").strip()
    子 = re.sub(r"^(?:and |then |so |but )", "", 子, flags=re.I)
    子 = re.sub(r"^(?:(?:he|she|they|it|[A-Z][a-z]+)(?: also)? )", "", 子)
    # a. 百分比變化：… (left|making|leaving) it P% shorter／longer；… is P% shorter now 不收（有 now 前面已擋）
    m = re.search(rf"(?i)\b(?:cut|trimmed|shrank|shrunk|reduced|decreased|increased|grew|raised|left|leaving|making|made|became|becomes|got|was|is)\b.*?\b(?P<p>{_NUM})% (?P<d>{'|'.join(_長詞)})$", 子)
    if m and len(_數們(子)) == 1:
        p = _值(m.group("p")) / 100
        k = 1 + _長詞[m.group("d").lower()] * p
        return x * k, 1, f"×(1{'+' if k > 1 else '−'}{p})", k < 1
    # b. 倍變：doubled／halved／cut in half
    m = re.search(r"(?i)\b(?P<w>doubled|doubles|tripled|triples|quadrupled|halved|halves)\b", 子) or \
        re.search(r"(?i)\b(?:cut|split|broke|broken) (?:it |them )?in(?:to)? (?P<h>half|halves)\b", 子)
    if m and not _數們(子):
        k = _倍變[m.group("w").lower()] if m.groupdict().get("w") else Fraction(1, 2)
        return x * k, 0, f"×{k}", k < 1
    # c. 比例減：spent half of it／gave away 1/3 of them／used 25% of the money
    m = re.search(rf"(?i)\b{_減動}\b (?P<k>{_K}|{_NUM}%) of (?:it|them|that|this|the (?:money|rest|remaining(?: [a-z]+)?|amount|remainder)|(?:his|her|their) (?:money|savings|allowance|[a-z]+)|what (?:was |is )?left)\b", 子)
    if m:
        kk = m.group("k")
        k = _值(kk[:-1]) / 100 if kk.endswith("%") else _k(kk)
        if k is None:
            return None
        用 = len(_數們(子))
        if 用 != (1 if re.match(r"\d", kk) or kk.endswith("%") or re.search(r"\d|(?:two|three|four|five|six|seven|eight|nine|ten) times", kk) else 0):
            return None
        return x - k * x, 用, f"−{k}×現況", True
    # d. 定量減／增：spent (another) $5 (on …)
    m = re.search(rf"(?i)\b(?P<v>{_減動}|{_增動})\b (?:another |an additional |a further |an extra |a total of )?\$?(?P<n>{_NUM})\b", 子)
    if m and len(_數們(子)) == 1:
        v = m.group("v").lower()
        n = _值(m.group("n"))
        減 = re.fullmatch(_減動, v) is not None
        增 = re.fullmatch(_增動, v) is not None
        if 減 == 增:          # bought／saved 兩邊都可能（花錢買 vs 買進物）→ 不答
            return None
        return (x - n if 減 else x + n), 1, f"{'−' if 減 else '＋'}{n}", 減
    return None


def 時序帳(q):
    if not _開("時序帳"):
        return None
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith("?"):
        return None
    問 = s[-1]
    # A1 第三十八任【改動】（讀英文十九回報 變形卡「讀英文十-運算尾-無now不認」）：問句動詞是運算詞（subtracted／added…）、
    # 又沒有 now／left／in all 這類帳尾標記 → 所求不明（問被減的量還是帳尾？），拒答
    if "--不要A1三十八樣板" not in sys.argv and re.search(r"(?i)\b(?:subtracted|added|multiplied|divided|taken away)\?$", 問) and not re.search(r"(?i)\b(?:now|left|in all|altogether)\b", 問):
        return None
    # A1 第四十一任【改動】（讀英文二十二 搶答衝突.jsonl：svamp-chal-89／94／8／948，時序帳搶答錯、主程式對）：
    #   問「how many more … V1 than … V2」是比兩個事件的量，不是帳尾；題裡有 some more／a total of（事件量未知、給的是總量）→ 不是順著加減的帳 → 拒
    if "--不要A1四十一時序帳收窄" not in sys.argv and (re.search(r"(?i)\bhow many more\b.*\bthan\b", 問)
                                                   or re.search(r"(?i)\bsome (?:more|other)\b|\ba total of\b", q)):
        return None
    if re.search(_順序標記, q, flags=re.I):
        return None               # 有順序標記 → 照標記改順序（還沒做）
    m0 = re.match(rf"^(?P<subj>(?:A|An|The|His|Her|Their)? ?[A-Za-z][a-z]+(?: [a-z]+)?|[A-Z][a-z]+) {_起動} (?P<d>\$)?(?P<n>{_NUM})(?: (?P<u>[a-z]+))?(?: (?:long|tall|high|wide|deep|heavy|worth of [a-z ]+|in (?:the bank|savings|[a-z ]+)))?(?: (?:to|at|in|for) the [a-z ]+)?\.?$", s[0])
    if not m0 or len(_數們(s[0])) != 1:
        return None
    x0 = _值(m0.group("n"))
    x = x0
    步 = [f"x0＝{x0}{m0.group('u') or ('$' if m0.group('d') else '')}（{s[0]}）"]
    用數 = 1
    減和 = Fraction(0)
    事件數 = 0
    前動 = None
    起錢 = bool(m0.group("d"))
    起單 = _單數(m0.group("u") or "")
    # 問句裡出現別的人名 → 問的不是起點那個帳（gave 3 to Mary；How many does Mary have?）
    主名 = m0.group("subj").split()[-1]
    if any(w != 主名 and w not in ("How", "What", "In", "If") for w in re.findall(r"\b[A-Z][a-z]+\b", 問)):
        return None
    for st in s[1:-1]:
        for 子 in re.split(r",? and (?=(?:another|then|an additional|a further|[a-z]+ (?:another|\$?\d)))|, ", st.rstrip(".")):
            if not 子.strip():
                continue
            if re.fullmatch(r"(?i)(?:on|for|at|in) [a-z ]+", 子.strip()):
                continue          # 只是事件的去處（on rides）
            子 = 子.strip()
            if 前動 and re.match(r"(?i)(?:another|an additional|a further|an extra) ", 子):
                子 = 前動 + " " + 子          # 省略動詞：沿用前一個事件的動詞（spent half … and another $5）
            mv = re.search(rf"(?i)\b({_減動}|{_增動})\b", 子)
            if mv and "--不要讀解_三二他人給" not in sys.argv:
                # 讀英文三二【改動】舊路錯答（Mia had 30 stickers … Her friend gave 8 stickers to Tom → x2＝17）：
                #   事件主詞是別人（his／her／their／a／the＋名詞、或另一個大寫名）→ 不是起點那本帳的事件 → 拒。--不要讀解_三二他人給
                主e = re.sub(r"(?i)^(?:later|then|afterwards?|after that|next|finally|also),? ", "", 子[:mv.start()].strip()).strip()
                if 主e and (re.fullmatch(r"(?i)(?:his|her|their|a|an|the) [a-z]+(?: [a-z]+)?", 主e) and not re.search(rf"(?i)\b{re.escape(主e.split()[-1])}\b", s[0])
                           or (re.fullmatch(r"[A-Z][a-z]+", 主e) and 主e != 主名 and 主e.lower() not in ("he", "she", "they", "it"))):
                    return None
            前動 = mv.group(1) if mv else 前動
            # 事件的量要跟起點同一種東西：起點是錢 → 事件的數要帶 $；起點有單位 → 數後面的名詞要同單位（或省略）
            mu = re.search(rf"(?i)(?P<d>\$)?\b(?:{_NUM})(?!%)(?: (?P<w>[a-z]+))?", 子)
            if mu and not re.search(rf"(?i)\b{_K} of\b", 子):
                w = (mu.group("w") or "").lower()
                if 起錢 and not mu.group("d"):
                    return None
                if not 起錢 and w and w not in ("on", "to", "for", "at", "in", "from", "of", "and", "with", "into") and _單數(w) != 起單:
                    return None
            r = _事件(子, x)
            if r is None:
                return None
            nx, n, 說, 減 = r
            if 減:
                減和 += x - nx
            x = nx
            用數 += n
            事件數 += 1
            步.append(f"x{事件數}＝x{事件數 - 1}{說}＝{x}（{子.strip()}）")
    if 事件數 == 0 or 用數 != len(_數們(q)) - len(_數們(問)) or _數們(問):
        return None
    ql = 問.lower()
    if not re.match(r"how (?:much|many|long|tall|heavy|high|big)\b", ql):
        return None
    if re.search(rf"\b(?:{_減動})\b", ql):
        所求, 結構 = x0 - x, "花掉：x0−x末"
        if 減和 != 所求:
            return None
    elif re.search(r"\b(?:left|remain\w*|is|are|does|do|did|have|has|now)\b", ql):
        所求, 結構 = x, f"所有事件之後：x{事件數}"
    else:
        return None
    if 所求 < 0:
        return None
    # A1 第五十九任【改動】（主 agent 急件：Sam had 6 quarters … spent 2 … How much money 舊答 4）：問錢（how much money／in dollars／worth）、
    #   帳卻是硬幣個數 → 先乘幣值（quarter 0.25／dime 0.1／nickel 0.05／penny 0.01）；起點不是錢也不是硬幣 → 換不了，拒。A1五十九=0 → 舊路。
    if __import__("os").environ.get("A1五十九") != "0" and not 起錢 and re.search(r"\bhow much money\b|\bin dollars\b|\bin cents\b|\bworth\b", ql):
        幣 = {"quarter": Fraction(1, 4), "dime": Fraction(1, 10), "nickel": Fraction(1, 20), "penny": Fraction(1, 100), "pennie": Fraction(1, 100)}.get(起單)
        if 幣 is None:
            return None
        所求 = 所求 * 幣 * (100 if "in cents" in ql else 1)
        步.append(f"換錢：×{幣}{'×100' if 'in cents' in ql else ''}")
    return _ok(所求, "短句：句子順序＝時間順序（使用者 10:10）", *步, f"所求解析：{結構}＝{所求}")


# ───────────────────────── 族 2：段加總 ─────────────────────────
_時長 = r"(?:hours?|minutes?|seconds?|days?|weeks?|months?|years?)"
_問總程 = r"how (?:long|many (?:hours|minutes|days)|much time) (?:was|is|will be|did|does|do|will)\b.*?\b(?:(?:the|his|her|their|whole|entire|total) (?:trip|journey|commute|drive|process|day|outing|vacation|errand|project|ride|flight|visit)|in total|altogether|total|combined|in all)\b"


def _段鍵(片):
    """活動片語 → 段名（動詞原形；固定片語照抄，如 stuck in traffic）"""
    片 = 片.strip().lower()
    片 = re.sub(r"^(?:was |were |is |are |been |be |got |gets |spent |spends |spend )", "", 片)
    m = re.match(r"^(stuck|waiting|waited|wait|in line|in traffic)\b(.*)$", 片)
    if m:
        return 片.strip()
    w = 片.split()[0] if 片 else ""
    return _原形(w) if w else None


def 段加總(q):
    if not _開("段加總"):
        return None
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith("?"):
        return None
    問 = s[-1]
    # A1 第四十三任【新增】（NIM 第三輪換說法）：總時間另兩種問法；問單一段（How long was she stuck in traffic?）→ 答那一段
    寬 = "--不要A1四十三段加總寬" not in sys.argv and __import__("os").environ.get("A1四十三") != "0"
    問段 = None
    if _數們(問):
        return None
    if not re.search(_問總程, 問, flags=re.I):
        if not 寬:
            return None
        if re.search(r"(?i)^(?:what (?:is|was) the total (?:time|duration|length of time)|how much total time|how long (?:in total|altogether))\b", 問):
            pass
        else:
            mq = re.fullmatch(r"(?i)how long was (?:he|she|they|[A-Z][a-z]+) ((?:stuck in traffic|waiting in line|stuck|waiting|[a-z]+ing)(?: [a-z]+)?)\?", 問)
            if not mq:
                return None
            問段 = mq.group(1)
    段 = {}       # 段名 → (值 或 ('倍', k, 參照段))
    單位 = set()
    用數 = 0
    主們 = set()
    for st in s[:-1]:
        st = st.strip().rstrip(".")
        if 寬:          # A1 第四十三任：句首 Then、主詞後 then 去掉；人名主詞記下來綁定（段都要是同一人的）
            st = re.sub(r"(?i)^then,? ", "", st)
            mn = re.match(r"^([A-Z][a-z]+)(?:'s [a-z]+)? ", st)
            if mn and mn.group(1) not in ("He", "She", "They", "The", "A", "An", "It", "Then"):
                主們.add(mn.group(1))
            st = re.sub(r"^((?:[A-Z][a-z]+|He|She|They) )then ", r"\1", st)
            # spent K times as many hours A as she did B／spent twice as long A as he did B
            mk = re.match(rf"(?i)^(?:[A-Z][a-z]+|he|she|they) (?:spent|spends) (?P<k>{_K}) as (?:many {_時長}|long) (?P<a>[a-z]+(?: [a-z]+){{0,2}}?) as (?:he|she|they) did (?P<r>[a-z]+)(?: [a-z]+){{0,2}}$", st)
            if mk:
                k = _k(mk.group("k"))
                a, r = _段鍵(mk.group("a")), _段鍵(mk.group("r"))
                if k is None or not a or not r or a == r or a in 段:
                    return None
                段[a] = ("倍", k, r)
                用數 += 1 if re.match(r"\d|(?:two|three|four|five|six|seven|eight|nine|ten) times", mk.group("k")) else 0
                continue
        st = re.sub(r"^(?:[A-Z][a-z]+|He|She|They) ", "", st)
        # 「(is) stuck in traffic for twice as long as he was driving」
        m = re.match(rf"(?i)^(?P<a>.+?) for (?P<k>{_K}) as long as (?:he|she|they|it|[A-Z][a-z]+)(?: (?:was|were|is|did|does|spent))? (?P<r>[a-z]+)$", st) or \
            (寬 and re.match(rf"(?i)^(?P<a>.+?) for (?P<k>{_K}) as long as (?P<r>[a-z]+ing)$", st))     # A1 四十三：as long as driving（省主詞）
        if m:
            k = _k(m.group("k"))
            a, r = _段鍵(m.group("a")), _段鍵(m.group("r"))
            if k is None or not a or not r or a == r or a in 段:
                return None
            段[a] = ("倍", k, r)
            用數 += 1 if re.match(r"\d|(?:two|three|four|five|six|seven|eight|nine|ten) times", m.group("k")) else 0
            continue
        # 「drove 5 hours」「drove for 5 hours」「spent 3 hours shopping」
        m = re.match(rf"(?i)^(?:spent|spends|spend) (?P<n>{_數字}) (?P<u>{_時長}) (?P<a>[a-z]+(?: [a-z]+)?)$", st) or \
            re.match(rf"(?i)^(?P<a>[a-z]+(?: [a-z]+){{0,2}}?) (?:for )?(?P<n>{_數字}) (?P<u>{_時長})(?: [a-z]+){{0,3}}$", st)
        if m and len(_數們(st)) == 1:
            a = _段鍵(m.group("a"))
            if not a or a in 段:
                return None
            段[a] = _值(m.group("n"))
            單位.add(_單數(m.group("u")))
            用數 += 1
            continue
        return None
    if len(段) < 2 or len(單位) != 1 or 用數 != len(_數們(q)):
        return None
    值 = {}
    for _ in range(len(段)):
        for a, v in 段.items():
            if isinstance(v, Fraction):
                值[a] = v
            elif v[2] in 值:
                值[a] = v[1] * 值[v[2]]
    if len(值) != len(段):
        return None
    u = next(iter(單位))
    if 寬:
        問名 = {n for n in re.findall(r"\b[A-Z][a-z]+\b", 問[3:]) if n not in ("He", "She", "They")}
        if len(主們 | 問名) > 1:
            return None          # 綁定：段的主人不只一人
    if 問段 is not None:
        鍵 = _段鍵(問段)
        if 鍵 not in 值:
            return None
        return _ok(值[鍵], "短句：各活動段＝具名變數（使用者 10:07：塞車和開車是分開的兩段）",
                   *[f"{a}＝{值[a]} {u}" for a in 段], f"所求：{鍵}＝{值[鍵]} {u}")
    總 = sum(值.values())
    return _ok(總, "短句：總行程＝各活動段相加（使用者 10:07：塞車和開車是分開的兩段）",
               *[f"{a}＝{值[a]} {u}" + (f"（＝{段[a][1]}×{段[a][2]}；省略單位＝時長，沿用 {段[a][2]}）" if not isinstance(段[a], Fraction) else "") for a in 段],
               f"所求解析：trip＝{'＋'.join(段)}＝{總} {u}")


# ───────────────────────── 族 3：每份 ─────────────────────────
def 每份(q):
    if not _開("每份"):
        return None
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith("?"):
        return None
    問 = s[-1]
    # 份＝問句的「N-單位 一份」：How many 10 oz servings／10-ounce glasses …?
    m = re.match(rf"(?i)^how many (?P<n>{_NUM})[- ]?(?P<u>[a-z]+) (?P<x>[a-z]+)\b[^?]*\?$", 問)
    if not m or len(_數們(問)) != 1:
        return None
    u = _單數(m.group("u"))
    份 = _值(m.group("n"))
    總 = Fraction(0)
    項 = []
    用數 = 0
    for st in s[:-1]:
        # N K-u X（6 12-oz cans）＝N×K；N u（28 oz）；a K u X（a 40 oz bottle）
        for mm in re.finditer(rf"(?i)(?:(?P<c>{_NUM}|an?) )?(?P<k>{_NUM})[- ]?(?P<u>[a-z]+)\b", st):
            if _單數(mm.group("u")) != u:
                continue
            c = mm.group("c")
            cv = Fraction(1) if c is None or c.lower() in ("a", "an") else _值(c)
            v = cv * _值(mm.group("k"))
            總 += v
            項.append(f"{'' if c is None or c.lower() in ('a', 'an') else c + '×'}{mm.group('k')}")
            用數 += (0 if c is None or c.lower() in ("a", "an") else 1) + 1
    if not 項 or 用數 != len(_全數(q)) - 1:
        return None
    v = 總 / 份
    步 = [f"短句：總量＝{'＋'.join(項)}＝{總} {u}；一份＝{份} {u}", f"所求解析：每份 → 份數＝總量÷一份＝{總}÷{份}"]
    if v.denominator != 1:
        return None               # 除不盡：捨不捨去看物可不可分（份 本身不可分，但題意常要整份 → 留給下一任問常識）
    return _ok(v, *步, f"＝{v}")


# ───────────────────────── 族 4：和約束（兩人合計＋關係句）─────────────────────────
# 「A and B have a combined age of 54／together own $250／shared $40」＝ A＋B＝N；其餘句交給 A1三十一 _讀關係（具名變數＝式子）；
# 問句＝前文具名變數之一（所求解析：具名量）。所有格屬性詞（Joshua's share、Drew's age）＝那個人的具名量。
_屬詞 = r"(?:share|age|money|weight|savings|salary|portion|part|amount|allowance|earnings|height|score)"
_合句 = rf"^(?P<a>[A-Z][a-z]+) and (?P<b>[A-Z][a-z]+) (?:(?:have|has|had) a (?:combined|total) (?:age|total|weight|amount|sum)(?: of [a-z ]+)? of|(?:together|combined) (?:own|owns|have|has|had|earn|earned|weigh|weighed|are)|(?:have|had|own|earned|weigh) a total of|shared|share|split) (?P<d>\$)?(?P<n>{_NUM})(?: [a-z]+){{0,3}}?$"


def 和約束(q):
    if not _開("和約束"):
        return None
    try:
        B = _A31._帳()
    except Exception:
        return None
    sp = B.sp
    q2 = re.sub(rf"\b([A-Z][a-z]+)['’]s {_屬詞}\b", r"\1", q)
    q2 = re.sub(r"\b([A-Z][a-z]+)['’]s(?=[.?,]|\s*$)", r"\1", q2)
    s = _句們(q2)
    if len(s) < 2:
        return None
    問 = s[-1]
    mi = re.match(r"(?i)^(?:if|given that) (?:you know that )?(?P<c>[^,]+), (?:then )?(?P<q>.*)$", 問)
    陳述 = s[:-1] + ([mi.group("c")] if mi else [])
    if mi:
        問 = mi.group("q")
    if not re.match(r"(?i)(?:how|what|calculate|find)\b", 問):
        return None
    合 = 0
    for st in 陳述:
        st = re.sub(r"(?i)^(?:if )?(?:you know that |we know that )", "", st.strip().rstrip("."))
        m = re.match(_合句, st)
        if m and len(_數們(st)) == 1:
            a, b = m.group("a"), m.group("b")
            B.eqs.append(sp.Eq(B.變(a) + B.變(b), _值(m.group("n"))))
            合 += 1
            continue
        # The sum of A, B, and C ages is N（多人合計；所有格已在上面去掉；Codex 第二批 train-5352）
        m = re.match(rf"(?i)^the (?:sum|total) of (?:the ages of )?(?P<L>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+)(?:['’]s?)?(?: ages?)? (?:is|was|are) (?P<n>{_NUM})(?: years(?: old)?)?$", st)
        if m and len(_數們(st)) == 1:
            名 = re.findall(r"[A-Z][a-z]+", m.group("L"))
            B.eqs.append(sp.Eq(sum(B.變(x) for x in 名), _值(m.group("n"))))
            合 += 1
            continue
        st = re.sub(rf"(?i)\b({_K}) as old as\b", r"\1 as many as", st)      # K as old as X ＝ 年齡的 K 倍（同 as many as）
        for 子 in _A31._子句們(st):
            ms = re.match(r"^(?P<s>[A-Z][a-z]+)\b(?P<rest>.*)$", 子.strip())
            if not ms or ms.group("s") not in B.名:
                return None
            鍵 = ms.group("s")
            if 鍵 in B.有值:
                return None
            if not _A31._讀關係(B, 鍵, ms.group("rest").strip()):
                return None
            B.有值.add(鍵)
            B.前 = 鍵
    if 合 != 1 or not 2 <= len(B.名) <= 4 or len(B.eqs) != len(B.名):
        return None
    if B.用數 + 合 != len(_數們(q2)) - len(_數們(問)) or _數們(問):
        return None
    名們 = [k for k in B.序 if re.search(rf"\b{k}\b", 問)]
    if len(名們) != 1:
        return None
    sol = sp.solve(B.eqs, list(B.名.values()), dict=True)
    if len(sol) != 1:
        return None
    v = sp.nsimplify(B.名[名們[0]].subs(sol[0]))
    if v.free_symbols:
        return None
    v = Fraction(str(v))
    if v <= 0 or (v.denominator != 1 and "$" not in q):
        return None              # 人數／年齡解出非整數 → 讀錯了，不答
    式 = "；".join(f"{k}＝{sp.nsimplify(B.名[k].subs(sol[0]))}" for k in B.序)
    return _ok(v, f"短句：具名變數 {'、'.join(B.序)}；合計等式＋關係等式 {len(B.eqs)} 條", f"解：{式}", f"所求解析：具名量 {名們[0]}＝{v}")


# ───────────────────────── 族 5：件量和（N 個 K-單位的東西相加）─────────────────────────
# 「watches 5 28-minute shows and one 10-minute cartoon」「drinks a 1.5-quart bottle … then a 12 ounce can」→ 所求＝Σ 件數×每件量，
# 換成問句單位（換算接 分層\常識工具.查，不寫死）。
_量單 = r"(?:minutes?|hours?|seconds?|days?|ounces?|oz|quarts?|gallons?|liters?|litres?|cups?|pints?|pounds?|grams?|kilograms?|kg|inch(?:es)?|feet|foot|yards?|meters?|miles?|pages?|calories?)"
_單正 = {"oz": "ounce", "feet": "foot", "inches": "inch", "kg": "kilogram", "litre": "liter"}


def _單(u):
    u = u.lower()
    u = _單正.get(u, u)
    return _單正.get(_單數(u), _單數(u)) if u not in ("inch",) else u


def _換(u, 目):
    if u == 目:
        return Fraction(1)
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "分層")
    if p not in sys.path:
        sys.path.insert(0, p)
    import 常識工具
    r = 常識工具.查(u, 目)
    return Fraction(r[0]) if r else None


def 件量和(q):
    if not _開("件量和"):
        return None
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith("?"):
        return None
    問 = s[-1]
    if _全數(問):
        return None
    m = re.match(rf"(?i)^how (?:many (?P<u>{_量單})|long|much time)\b(?:(?! each| per| left| more| less| remain).)*\?$", 問)
    if not m:
        return None
    項 = []      # (件數, 每件量, 單位)
    用 = 0
    for st in s[:-1]:
        for mm in re.finditer(rf"(?i)\b(?P<c>{_NUM}|an?|one|two|three|four|five|six|seven|eight|nine|ten)[ ,]+(?P<k>{_NUM})[- ](?P<u>{_量單})\b(?P<x> [a-z]+)?", st):
            c = mm.group("c").lower()
            cv = Fraction(1) if c in ("a", "an") else _值(c)
            項.append((cv, _值(mm.group("k")), _單(mm.group("u"))))
            用 += (0 if c in ("a", "an") else 1) + 1
    if len(項) < 2 or 用 != len(_全數(q)):
        return None
    if m.group("u"):
        目 = _單(m.group("u"))
    else:
        目 = 項[0][2]
        if 目 not in ("minute", "hour", "second", "day"):
            return None
    總 = Fraction(0)
    步 = []
    for c, k, u in 項:
        f = _換(u, 目)
        if f is None:
            return None
        總 += c * k * f
        步.append(f"{c}×{k} {u}" + (f"（×{f} → {目}）" if f != 1 else ""))
    return _ok(總, f"短句：{'；'.join(步)}", f"所求解析：總量＝Σ 件數×每件量＝{總} {目}")


# ───────────────────────── 族 6：百分比佔比（所求介面：What percentage of W are (not) X）─────────────────────────
# 前文每個數＝一個類別的個數（25 roses、9 prefer carrots）；全部＝列出的各類相加；
# 問 X 的佔比＝100×X÷全部；問 not X（補集）＝100×(全部−X)÷全部（Codex 第二批 train-55；使用者：猜測時優先補集）。
def 百分比佔比(q):
    if not _開("百分比佔比"):
        return None
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith("?"):
        return None
    問 = s[-1]
    m = re.match(r"(?i)^what (?:percent|percentage) of (?:the |all (?:the )?)?(?P<w>[a-z ]+?) (?:are|were|is|was|do|did|does|prefer|prefers|like|likes|chose|have|has)(?P<not> not)? (?P<x>[a-z ]+)\?$", 問)
    if not m or _全數(問):
        return None
    if re.search(r"(?i)\b(?:total|in all|altogether|each|per|more|less|than|percent|%)\b", " ".join(s[:-1])):
        return None                  # 有給全部／比較／每份 → 不是「列出的各類相加」
    項 = []
    for st in s[:-1]:
        for mm in re.finditer(rf"(?i)\b(?P<n>{_NUM})(?P<t>(?: [a-z]+)+)", st):
            項.append((_值(mm.group("n")), mm.group("t").strip().lower()))
    if len(項) < 2 or len(項) != len(_全數(q)):
        return None
    x = _單數(m.group("x").split()[-1])
    中 = [(n, t) for n, t in 項 if x in {_單數(w) for w in t.split()}]
    if len(中) != 1:
        return None
    總 = sum(n for n, _ in 項)
    部 = 中[0][0] if not m.group("not") else 總 - 中[0][0]
    v = 部 * 100 / 總
    return _ok(v, f"短句：{'；'.join(f'{t}＝{n}' for n, t in 項)}；全部＝各類相加＝{總}",
               f"所求解析：{'not ' if m.group('not') else ''}{x} 的佔比＝100×{部}÷{總}" + (f"（補集＝全部−{x}）" if m.group("not") else ""),
               f"＝{v}%")


族們 = (("時序帳", 時序帳), ("段加總", 段加總), ("每份", 每份), ("和約束", 和約束), ("件量和", 件量和), ("百分比佔比", 百分比佔比))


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
