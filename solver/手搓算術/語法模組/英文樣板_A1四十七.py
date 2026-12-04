# -*- coding: utf-8 -*-
r"""A1 第四十七任【新增】：#381 繼承缺口——舊主鏈（方言＋正版卡）答對、新版引擎拒答的 401 題，按舊卡族照「概念層」改寫成新版族。
接 英文樣板_A1三十三.試 尾端（A1四十六 之後；只在原本拒答時試，已會答的路一行不動）。

舊卡只當參考（看它怎麼綁定：have(人, 物, 式)、equation(add(...), N)、ask(...)），不照抄卡；每族讀「概念」：
  關係網通用：原子＝(主, 物)；關係子句（K 倍、多／少 D、K 倍再多／少 D、同值、合計＝N）＋ 錨點 → 線性方程解；
            兩個以上不同的主（人／具名物／期段）→ 以主為變數（人模式）；否則以物為變數（類別模式）。問 某實體／合計／差／平均。

觸發詞：族常數 觸發詞 = {族名: {詞…}}；題目（小寫）一個都沒有 → 這族不試。
族來源：族常數 族來源 = {族名: {誰, 時間, 依據, 實作}}；依據一律「#381 繼承缺口」＋舊卡族名。
開關：環境變數 A1四十七=0 → 本任全部關（外池.py 判 --基 "A1四十七=0" --臂 "A1四十七=1"）；--不要A1四十七樣板；--不要A1四十七<族名>。

A1 第四十八任（接著往下寫，檔尾「族們48」）：NIM 第四輪 A1 拒答＋#381 繼承缺口 單數族＋錯題公開區 共 29 族（比例分配、缺項補足、
分數加入、百分比補集、留下平分、每期日量、時數單價、工時件數、包內分數、部分免費、同率比例、注到分數、分鐘換小時、分數預算、每日倍增、
兩段求後段、兩事件差、反推起點、前推剩餘、序列鏈、分數套分數、逐一發放、增幅反推、加權平均、每對比例反推、總減其餘、和的倍數、淨利反推、週排程產量；星期範圍詞 _日數48 暫放本檔，待併入共用時間單位詞表）。
開關：A1四十八=0 只關第四十八任段（外池.py 判 --基 "A1四十八=0" --臂 "A1四十八=1"）；--不要A1四十八樣板；--不要A1四十七<族名>。
卡：分層\變形卡\A1四十八_新族.jsonl。
"""
import os
import re
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
_我 = "A1線第四十七任"


def 全關():
    return "--不要A1四十七樣板" in sys.argv or os.environ.get("A1四十七") == "0"


def _A46():
    import 英文樣板_A1四十六 as A46
    return A46


_因 = []


def _拒(因):
    if os.environ.get("A47調試"):
        _因.append(因)
    return None


def _ok(v, 過程):
    return {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}


# ─────────────────────────── 共用：正規化 ───────────────────────────
_個 = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
      "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
      "nineteen": 19}
_十 = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_分 = {"half": "1/2", "a half": "1/2", "one-half": "1/2", "one half": "1/2", "a third": "1/3", "one-third": "1/3", "one third": "1/3",
      "a quarter": "1/4", "one-quarter": "1/4", "one quarter": "1/4", "a fourth": "1/4", "one-fourth": "1/4", "one fourth": "1/4",
      "a fifth": "1/5", "one-fifth": "1/5", "two-thirds": "2/3", "two thirds": "2/3", "three-quarters": "3/4", "three-fourths": "3/4",
      "three quarters": "3/4", "one-sixth": "1/6", "a sixth": "1/6", "an eighth": "1/8", "one-eighth": "1/8", "a tenth": "1/10", "one-tenth": "1/10"}


def _詞轉數(t):
    """數字詞 → 阿拉伯數字（one hundred forty-four → 144；twenty-five → 25）。one／a 當冠詞（one of、One box）不轉。"""
    十RX = "|".join(_十)
    個RX = "|".join(k for k in _個 if k != "one")
    t = re.sub(rf"(?i)\b(?:({個RX}|one|a) )?hundred(?: (?:and )?(?:({十RX})(?:[- ]({個RX}|one))?|({個RX}|one)))?\b",
               lambda m: str((_個.get((m.group(1) or "one").lower().replace("a", "one") if (m.group(1) or "a").lower() == "a" else m.group(1).lower(), 1)) * 100
                             + (_十[m.group(2).lower()] if m.group(2) else 0)
                             + (_個[m.group(3).lower()] if m.group(3) else 0) + (_個[m.group(4).lower()] if m.group(4) else 0)), t)
    t = re.sub(rf"(?i)\b({十RX})[- ]({個RX}|one)\b", lambda m: str(_十[m.group(1).lower()] + _個[m.group(2).lower()]), t)
    t = re.sub(rf"(?i)\b({十RX})\b", lambda m: str(_十[m.group(1).lower()]), t)
    t = re.sub(rf"(?i)\b({個RX})\b(?!-)", lambda m: str(_個[m.group(1).lower()]), t)
    return t


def 正(q):
    t = q.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    t = re.sub(r"\$\s?(\d)", r"\1", t)
    t = re.sub(r"(?i)\bone and (?:a )?half\b", "1.5", t)
    t = _詞轉數(t)
    t = re.sub(r"(?i)\b(\d+) dozen\b", lambda m: str(int(m.group(1)) * 12), t)      # 2 dozen → 24（一個數）
    for k in sorted(_分, key=len, reverse=True):
        t = re.sub(rf"(?i)\b{re.escape(k)}\b", _分[k], t)
    t = re.sub(r"(?i)\btwice\b", "2 times", t)
    t = re.sub(r"(?i)\bthrice\b", "3 times", t)
    t = re.sub(r"(?i)\b(?:double|doubled)\b(?= (?:the|that|what|as|his|her|their))", "2 times", t)
    t = re.sub(r"(?i)\btriple\b(?= (?:the|that|what|as|his|her|their))", "3 times", t)
    t = re.sub(r"(?i)\bquadruple\b(?= (?:the|that|what|as|his|her|their))", "4 times", t)
    # 分數倍：1/2 as many／1/2 the number／1/3 of → 1/2 times …
    t = re.sub(r"(?<![\w/])(\d+/\d+) (?=as |the |of |that |what |his |her |their )", r"\1 times ", t)
    t = re.sub(r"(\d+/\d+) times of ", r"\1 times ", t)
    t = re.sub(r"(?<![\w.])(\d+(?:\.\d+)?)% (?=as |of |the )", lambda m: f"{Fraction(m.group(1)) / 100} times ", t)
    return t


def _數們(s):
    return re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?:/\d+)?(?![\w/])", s)


def _去名數(s):
    """名字裡的數（District 1、Districts 1 - 3、Jar 2）不算題目數字。"""
    return re.sub(r"\b((?:District|Jar|Box|Room|Team|Group|Bus|Building|Floor|Level|Grade|Section|Class|Field|Tank|Store|Farm)s?) \d+(?: ?(?:-|to|and) ?\d+)?\b", r"\1 X", s)


def _F(w):
    return Fraction(w)


def _拆題(q):
    """陳述／問句：先用 A1四十六._拆；拆不開時，最後一句是「If X, calculate／find／what … .」也收（條件放回陳述）。"""
    p = _A46()._拆(q)
    if p:
        return p
    s = [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z$\d])", q.strip()) if x]
    if len(s) < 2:
        return None
    m = re.fullmatch(r"(?i)if (.+?), ((?:calculate|find|determine|compute|what|how)\b.+)", s[-1].strip())
    if m:
        return [x.strip() for x in s[:-1]] + [m.group(1)], m.group(2).strip()
    return None


def _單(w):
    try:
        return _A46()._單(w)
    except Exception:
        return w.lower().rstrip("s")


# ─────────────────────────── 族一：關係網通用 ───────────────────────────
_比詞 = r"more|less|fewer|older|younger|taller|shorter|longer|heavier|lighter|higher|lower|deeper|bigger|smaller|farther|further"
_負詞 = {"less", "fewer", "younger", "shorter", "lighter", "lower", "smaller"}
_量形 = r"(?:many|much|old|long|tall|far|big|large|heavy|high|deep|fast|often|wide)"
_代 = {"he", "she", "they", "it", "him", "her", "them", "his", "their", "its", "hers", "theirs"}
_單位 = {"year", "inch", "foot", "feet", "pound", "kilogram", "kg", "ounce", "gram", "cm", "centimeter", "meter", "mile", "minute", "hour",
       "second", "day", "dollar", "cent", "point", "vote", "time", "lb", "unit", "gallon", "cup", "liter"}
_期 = r"(?:yesterday|today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|may|june|july|august|september|october|november|december)"
_停名 = {"if", "the", "how", "what", "on", "in", "there", "he", "she", "they", "it", "her", "his", "their", "its", "a", "an", "after", "before",
       "when", "by", "then", "and", "but", "also", "each", "every", "calculate", "find", "determine", "considering", "since", "while", "of",
       "at", "during", "today", "finally", "next", "this", "that", "together", "altogether", "both", "another", "all", "currently", "now",
       "so", "for", "to", "with", "mr", "mrs", "ms", "dr", "starting", "assuming", "given"}
_動 = (r"(?:has|have|had|is|are|was|were|will be|would be|will have|got|gets|caught|catches|sold|sells|made|makes|scored|scores|weighs|weighed|"
      r"won|wins|owns|collected|collects|earned|earns|ate|eats|picked|picks|bought|buys|received|receives|uses|used|"
      r"found|finds|counted|counts|reads|drew|draws|ran|runs|swam|swims|walked|walks|fell down|fell|spent|spends|"
      r"saw|sees|takes|took|brought|brings|baked|bakes|planted|plants|wrote|writes|played|plays|kept|keeps|drank|drinks|"
      r"contains|contained|holds|held|stalls|stalled|lasted|lasts|travels|traveled|travelled|drove|drives|carried|carries|grew|grows|"
      r"climbed|climbs|jumped|jumps|threw|throws|cooked|cooks|weigh|measures|measured|lifted|lifts|invited|invites|needs|"
      r"served|serves|did|does|worked|works|raised|raises|recorded|records|cut|cuts|lost|loses|visited|visits)")


def _頭(np_):
    """名詞片語 → 類別鍵（去冠詞／限定詞，最後一字單數化）；單位詞回 None。"""
    w = re.sub(r"(?i)^(?:the|a|an|his|her|their|its|my|our|all|only|of|those|these)\s+", "", np_.strip().strip(",."))
    w = re.sub(r"(?i)^(?:the|a|an|his|her|their|its)\s+", "", w)
    w = re.sub(r"(?i)^(?:pairs?|pieces?|cans?|boxes|box|bags?|cups?|crates?) of ", "", w)
    ws = [x for x in w.lower().split() if x]
    if not ws or len(ws) > 3:
        return None
    ws[-1] = _單(ws[-1])
    if ws[-1] in _單位 and len(ws) == 1:
        return None
    return " ".join(ws)


_名RX = r"(?-i:[A-Z][a-z]+(?: (?:[A-Z][a-z]+|[A-Z]|\d+))*)"      # 大小寫敏感（外層 (?i) 也不放寬）


class _網:
    def __init__(s, q):
        import sympy as sp
        s.sp = sp
        s.事 = []          # (種, 左原子, 右: [(係數, 原子)] , 常數)
        s.用 = 0
        s.上主 = None
        s.上原 = None
        s.上物 = None
        s.主角 = None
        s.總 = []          # (N, 物)：類別合計
        s.名鍵 = set()
        s.上錨 = None
        s.上參 = None
        s.計數 = None
        s.原文 = q
        s.類主 = set()


def _主(t, 網):
    """主詞文字 → 主（人名／具名物／期段／所有格物）或 None（＝沿用情境主）；回 (主, 物提示)。"""
    t = t.strip().strip(",")
    t = re.sub(r"(?i)^(?:if|considering|given that|assuming|by the time|when|after|so|but|and|also|then|finally|meanwhile|currently,|now,|today,)\s+", "", t)
    mp = re.match(r"(?i)(?:on|in|during|by) (?:the )?(" + _期 + r"|(?:first|second|third|fourth|fifth|last|next|following) (?:week|day|month|year|game|round))\b,? ?(?:he|she|they|it|[A-Z][a-z]+)?$", t)
    if mp:
        return "期:" + mp.group(1).lower(), None
    t = re.sub(r"(?i)^(?:on|in|during|by) (?:the )?((?:first|second|third|fourth|fifth|last|next|following) (?:week|day|month|year|game|round)|" + _期 + r")(?: [a-z]+)*?,\s*", lambda m: "@" + m.group(1).lower() + "@ ", t)
    期 = re.match(r"@([^@]+)@\s*(.*)", t)
    if 期:
        return "期:" + 期.group(1), None
    t = re.sub(r"(?i)^(?:in|at|on|during|for|from|over) [^,]+,\s*", "", t)
    t = re.sub(rf"^({_名RX}), (?:their|his|her|its|a|an|the) [a-z]+(?: [a-z]+)?$", r"\1", t)     # Wolverine, their friend
    tl = t.lower()
    if tl in _代 or tl in ("who", "which"):
        return "代", None
    m = re.fullmatch(r"(?i)there", t)
    if m:
        return None, None
    m = re.fullmatch(rf"(?:the )?({_名RX})'s? ([a-z]+(?: [a-z]+)?)", t)
    if m and m.group(1).lower() not in _停名:
        n = m.group(2).lower()
        if n.split()[-1] in ("age", "height", "weight", "score", "share", "collection", "pool", "salary", "allowance", "amount", "total"):
            return m.group(1).lower(), None
        return m.group(1).lower() + "'s " + _單(n.split()[-1]), None
    m = re.fullmatch(r"(?i)(?:his|her|their|its) ([a-z]+(?: [a-z]+)?)(?:,? ([A-Z][a-z]+))?", t)
    if m:
        if m.group(2):
            網.名鍵.add(m.group(2).lower())
            return m.group(2).lower(), None
        if 網.主角:
            return 網.主角 + "'s " + _單(m.group(1).split()[-1]), None
        return "壞", None
    if tl in 網.名鍵:
        return tl, None
    m = re.fullmatch(r"(?:the )?([A-Z][a-z]+ (?:city|town|island|school|county|lake|river|park|street|woods|forest|farm|zoo|team|district|village|state))", t)
    if m:
        網.名鍵.add(m.group(1).lower())
        return m.group(1).lower(), None
    m = re.fullmatch(rf"({_名RX}) the [a-z]+", t)              # Penelope the pig
    if m and m.group(1).split()[0].lower() not in _停名:
        網.名鍵.add(m.group(1).lower())
        return m.group(1).lower(), None
    m = re.fullmatch(rf"(?:(?:Governor|President|Coach|Mr\.?|Mrs\.?|Ms\.?|Dr\.?|Uncle|Aunt|Grandma|Grandpa) )?(?:[Tt]he |a |an )?({_名RX})", t)
    if m and m.group(1).split()[0].lower() not in _停名:
        網.名鍵.add(m.group(1).lower())
        return m.group(1).lower(), None
    m = re.fullmatch(r"(?i)(?:the |a |an )?((?:first|second|third|fourth|last|other|middle|next|highest|lowest|shortest|tallest|biggest|smallest) [a-z]+)", t)
    if m:
        w = m.group(1).lower().split()
        return w[0] + " " + (w[1] if w[1] in ("bus", "class", "glass", "box") else _單(w[1])), None
    t = re.sub(r"(?i)^(?:the )?(?:number|amount) of ", "", t)
    m = re.fullmatch(r"(?i)(?:the |a |an )?([a-z]+(?: [a-z]+){0,2})", t)
    if m and not set(m.group(1).lower().split()) & {"this", "that", "means", "there", "it", "which", "who", "what", "one", "some", "each", "every"}:
        return None, _頭(m.group(1))
    return "壞", None


def _參(t, 網, 主):
    """比較對象 → [(係數, 原子)]（可為 A and B 的和）或 None。原子＝(主, 物)；主 None＝情境主。"""
    t = t.strip().strip(",")
    mp = re.search(r"(?i)\b(?:on|in|during) (?:the )?(" + _期 + r"|(?:first|second|third|fourth|previous) (?:week|day|month|year))\b", t)
    if mp and re.fullmatch(r"(?i)(?:(?:he|she|they|it|[A-Z][a-z]+) (?:did|does|do|sold|sells|made|makes|had|has|got|gets|[a-z]+s|[a-z]+ed) )?(?:on|in|during) .+|the (?:number|amount) .+|(?:she|he|they) [a-z]+ .+", t.strip()):
        return [(1, ("期:" + mp.group(1).lower(), None))]
    t = re.sub(r"(?i)^(?:did|does|do|there are|there were|there is|that of|those of|the one|what)\s+", "", t)
    t = re.sub(r"(?i)^(?:the )?(?:catches|times|votes|points|falls|games|number of (?:times|catches|votes|points|games)) (?:that )?", "", t)
    t = re.sub(r"(?i)^the (?:combined|total|sum of the|combined total) (?:number|amount|height|age|weight) of (?:[a-z]+ )?(?:both )?(?=[A-Z])", "", t)
    t = re.sub(r"(?i)^the (?:combined|total|sum of the) (?:number|amount|height|age|weight) of ", "", t)
    t = re.sub(r"(?i)^the (?:people|population|residents|number of people) (?:of|in) ", "", t)
    t = re.sub(r"^(?:[Tt]he )?(?:number|amount) of [a-z]+(?: [a-z]+)? (?:that )?(?=[A-Z])", "", t)
    t = re.sub(r"(?i)^the (?:number|amount|age|height|weight|size|length|score|value|distance|price) of (?:the )?", "", t)
    t = re.sub(r"(?i)\s+(?:combined|together|put together)$", "", t)
    t = re.sub(r"(?i)\s+(?:did|does|do|has|had|have|is|was|were|are|got|gets|caught|sold|sells|made|makes|scored|won|weighs|eats|uses|used|"
               r"receives|received|traveled|travelled|will be|would be|caught|catches|currently|now|right now|currently does)\b.*$", "", t)
    t = re.sub(r"(?i)\s+(?:in|on|at|for|during|per|each|from|this|last|to|after|before|when|while)\b.*$", "", t).strip()
    if not t:
        return None
    mb = re.fullmatch(rf"({_名RX})'s", t.strip())
    if mb:                                            # than Oli's（省略的所有格物）
        同 = {k for k in 網.名鍵 | {e[1][0] for e in 網.事 if e[0] == "等" and e[1][0]} if str(k).startswith(mb.group(1).lower() + "'s ")}
        if len(同) == 1:
            return [(1, (同.pop(), None))]
        t = mb.group(1)
    mn = re.fullmatch(rf"({_名RX})((?: [a-z]+)+)", t)
    if mn and mn.group(1).split()[0].lower() not in _停名 and not re.search(r"\band\b", t) and \
            mn.group(2).split()[0] not in ("city", "town", "island", "school", "county", "lake", "river", "park", "street", "woods", "forest", "farm", "zoo", "team", "district", "village", "state"):
        t = mn.group(1)                               # Patrick take during … → Patrick
    t = re.sub(r"(?i)^(?:the )?(first|second|third|fourth) and (first|second|third|fourth|last) ([a-z]+?)s$", r"the \1 \3 and the \2 \3", t)
    if re.search(r"\band\b", t):
        out = []
        for x in re.split(r",? and |, ", t):
            r = _參(x, 網, 主)
            if r is None or len(r) != 1:
                return None
            out += r
        return out
    tl = t.lower()
    if tl in ("he", "she", "him", "her", "it"):
        return [(1, (網.上主, None))] if 網.上主 and 網.上主 != 主 else None
    if tl in ("that", "this", "that amount", "that number", "that long", "that much", "it"):
        return [(1, 網.上原)] if 網.上原 else None
    m = re.fullmatch(r"(?i)(?:on )?(?:the )?(" + _期 + r"|(?:first|second|third|previous) (?:week|day|month|year))", t)
    if m:
        return [(1, ("期:" + m.group(1).lower(), None))]
    s, 物 = _主(t, 網)
    if s == "代" or s == "壞":
        return None
    if s is None and 物 is None:
        return None
    網.上參 = (s, 物)
    return [(1, (s, 物))]


def _子句們(陳):
    out = []
    for s in 陳:
        s = s.strip().rstrip(".")
        片 = re.split(r"(, and |,? and |,? while |, but | but (?=(?:has|have|had|is|was|are|were) )|; |, whereas |,? (?=who |which )|, (?=\d+(?:/\d+)?(?:\.\d+)? (?:times|more|fewer|less)\b|\d+(?:\.\d+)? [a-z]+ [a-z]+ than\b))", s)
        cur = 片[0]
        for i in range(1, len(片), 2):
            sep, 右 = 片[i], 片[i + 1]
            if "and" in sep and not re.search(rf"\b(?:{_動}|wants|needs)\b|\d", cur):
                cur += sep + 右                         # 左邊只是名字（Tamara and Kim have …）→ 不切
                continue
            if "and" in sep and not re.match(rf"(?:(?:[A-Za-z']+|\d+) ){{0,4}}?(?:{_動})\b|(?:{_比詞}) than |there|\d+(?:/\d+)?(?:\.\d+)? (?:times|more|fewer|less)\b|(?:\d+(?:\.\d+)? )(?:[a-z]+ )?(?:more|fewer|less|[a-z]+s?\b(?! of\b))", 右):
                cur += sep + 右
                continue
            out.append(cur.strip().strip(","))
            cur = 右
        if cur.strip().strip(","):
            out.append(cur.strip().strip(","))
    return out


def _述(述, 網):
    """述語 → (物提示, [(係數, 原子)], 常數, 吃掉數字) 或 None；錨點 → (物, [], N, 1)。"""
    述 = re.sub(r"(?i)\b(?:only|about|exactly|already|currently|now|just|still|also|right now)\b ?", "", 述).strip().rstrip(".")
    述 = re.sub(r"(?i)\b(?:in total|total|altogether|in all)$", "", 述).strip()
    # 錨點（N times 當次數單位：He caught the ball 23 times）
    m = re.fullmatch(r"(\d+(?:\.\d+)?) times", 述)
    if m:
        return None, [], _F(m.group(1)), 1
    m = re.fullmatch(rf"(\d+(?:\.\d+)?(?:/\d+)?)(?: ([a-z]+(?: [a-z]+){{0,4}}))?", 述)
    if m and not re.search(rf"\b(?:{_比詞}|times|than)\b", 述):
        rest = m.group(2) or ""
        rest = re.sub(r"(?i)\s+(?:in|on|at|for|during|from|over|with|to|across|this|last|that|which|who)\b.*$", "", rest)
        物 = _頭(rest) if rest else None
        return 物, [], _F(m.group(1)), 1
    外 = 0
    n = 0
    # P% more/less than T
    m = re.fullmatch(rf"(\d+(?:\.\d+)?)% (more|less|fewer|higher|lower|bigger|smaller) than (.+)", 述)
    if m:
        r = _參(m.group(3), 網, None)
        if r is None:
            return None
        K = 1 + (-1 if m.group(2) in ("less", "fewer", "lower", "smaller") else 1) * _F(m.group(1)) / 100
        return None, [(K * c, a) for c, a in r], 0, 1
    # N X for every Y（3 pigs for every sheep）
    m = re.fullmatch(r"(\d+(?:\.\d+)?) ([a-z]+(?: [a-z]+)?) for (?:every|each) ([a-z]+(?: [a-z]+)??)(?: (?:he|she|they) (?:had|has|have|owned|owns))?", 述)
    if m:
        return _頭(m.group(2)), [(_F(m.group(1)), (None, _頭(m.group(3))))], 0, 1
    m = re.fullmatch(r"a number of ([a-z]+(?: [a-z]+)?) equal to (.+)", 述)
    if m:
        r = _述(m.group(2), 網)
        return None if r is None else (_頭(m.group(1)),) + tuple(r[1:])
    # D [unit|物] more/less than REST
    m = re.fullmatch(rf"(\d+(?:\.\d+)?)(?: ([a-z]+(?: [a-z]+)?))? ({_比詞})(?: ([a-z]+(?: [a-z]+)?))? than (.+)", 述)
    if m and not re.search(r"\btimes\b", 述[:m.start(5)]):
        外 = (-1 if m.group(3) in _負詞 else 1) * _F(m.group(1))
        物 = _頭(m.group(4)) if m.group(4) else (_頭(m.group(2)) if m.group(2) else None)
        述 = m.group(5)
        n = 1
    else:
        物 = None
        m = re.fullmatch(rf"({_比詞}) than (.+?) by (\d+(?:\.\d+)?)(?: [a-z]+)?", 述)
        if m:
            r = _參(m.group(2), 網, None)
            return None if r is None else (None, r, (-1 if m.group(1) in _負詞 else 1) * _F(m.group(3)), 1)
        m = re.fullmatch(rf"(.+?\btimes\b.+?) (less|minus|plus|more) (\d+(?:\.\d+)?)(?: [a-z]+)?", 述)
        if m:
            外 = (-1 if m.group(2) in ("less", "minus") else 1) * _F(m.group(3))
            述 = m.group(1)
            n = 1
    # 倍數
    m = re.fullmatch(rf"(\d+(?:\.\d+)?(?:/\d+)?) times (.+)", 述)
    if m:
        K = _F(m.group(1))
        rest = m.group(2)
        mm = re.fullmatch(rf"(?:(more|less|fewer|younger|older|smaller|bigger|larger|longer|farther|further|higher|taller)) (?:([a-z]+(?: [a-z]+){{0,3}}) )?than (.+)", rest)
        if mm:
            if mm.group(1) in ("less", "fewer", "younger", "smaller"):
                K = 1 / K
            物 = 物 or (_頭(mm.group(2)) if mm.group(2) else None)
            r = _參(mm.group(3), 網, None)
        else:
            mm = re.fullmatch(rf"as {_量形}(?: ([a-z]+(?: [a-z]+){{0,2}}))? as (.+)", rest)
            if mm:
                物 = 物 or (_頭(mm.group(1)) if mm.group(1) else None)
                r = _參(mm.group(2), 網, None)
            else:
                mm = re.fullmatch(rf"as {_量形}(?: ([a-z]+(?: [a-z]+)?))?", rest)
                if mm:
                    物 = 物 or (_頭(mm.group(1)) if mm.group(1) else None)
                    r = [(1, ("前錨", None))]
                else:
                    mm = re.fullmatch(r"(?:the |that |what )?(?:number|amount) of ([a-z]+(?: [a-z]+)?)(?: (?:on|in) it)? (?:as|than|that) (.+)", rest)
                    if mm:
                        物 = 物 or _頭(mm.group(1))
                        r = _參(mm.group(2), 網, None)
                    else:
                        mm = re.fullmatch(r"(?:the )?(?:age|height|weight|size|length|score|distance) of (.+)|(.+?)'s? (?:age|height|weight|score|share(?: of the [a-z]+)?|money|amount|total|number)", rest)
                        if mm:
                            r = _參(mm.group(1) or mm.group(2), 網, None)
                        else:
                            r = _參(rest, 網, None)
        if r is None:
            return None
        return 物, [(K * c, a) for c, a in r], 外, n + 1
    if n:
        mm = re.fullmatch(r"(?:the )?(?:number|amount) of ([a-z]+(?: [a-z]+)?) (?:as|than|that) (.+)", 述)
        r = _參(mm.group(2), 網, None) if mm else _參(述, 網, None)
        if r is None:
            return None
        return 物, r, 外, n
    m = re.fullmatch(r"(?:the same(?: number| amount| age| height)?(?: of ([a-z]+(?: [a-z]+)?))? as|equal to) (.+)", 述)
    if m:
        r = _參(m.group(2), 網, None)
        return None if r is None else ((_頭(m.group(1)) if m.group(1) else None), r, 0, 0)
    return None


def _讀子句(子, 網):
    子 = re.sub(r"(?i)\byears? old\b", "years", 子)
    子 = re.sub(r"(?i)^(?:in|at|on|inside) [^,]+?,? (?=there (?:are|were|is)\b)", "", 子)     # In Jacob's toy bin there are …
    子 = re.sub(r"(?i)^(yesterday|today|tomorrow),? ", r"On \1, ", 子)
    子 = re.sub(r"(?i)\b(has|had|have|owns) a (?:collection|set|stack|pile|bag|box) of (?=\d)", r"\1 ", 子)
    數 = _數們(子)
    # 合計句
    m = re.fullmatch(rf"(?i)(?:together,? )?(.+?,? and [^,]+?) (?:{_動}|have|together have|weigh) (?:a (?:total|combined|sum)(?: [a-z]+)? of |a combined [a-z]+ of )?(\d+(?:\.\d+)?)(?: [a-z]+(?: [a-z]+)?)?(?: (?:in total|together|combined|altogether|in all|in their [a-z]+))?", 子)
    if m and re.search(r"(?i)\b(?:total|together|combined|altogether|in all|sum)\b", 子):
        r = _參(m.group(1), 網, None)
        if r is None or len(r) < 2:
            return None
        網.事.append(("合", r, _F(m.group(2))))
        網.用 += 1
        return "合"
    m = re.fullmatch(rf"(?i)(?:together,? )?(?:they|both of them|the \d+ of them|the \d+ [a-z]+) (?:together )?(?:{_動}|have|weigh)(?: a total of)? (\d+(?:\.\d+)?)(?: [a-z]+)?(?: (?:together|in total|combined|altogether|in all))?", 子)
    if m and re.search(r"(?i)\b(?:total|together|combined|altogether|in all|both)\b", 子):
        網.事.append(("全合", None, _F(m.group(1))))
        網.用 += 1
        return "合"
    m = re.fullmatch(rf"(?i).*?\b(?:(\d+) [a-z]+ whose )?(?:ages|heights|weights|scores) (?:add up to|sum to|total) (\d+)(?: [a-z]+)?", 子)
    if m:
        網.事.append(("全合", None, _F(m.group(2))))
        網.用 += 1 + (1 if m.group(1) else 0)
        if m.group(1):
            網.計數 = int(m.group(1)) + (1 if re.match(r"(?i)[A-Z][a-z]+ has", 子) and False else 0)
        return "合"
    m = re.fullmatch(rf"(?i)the (?:sum|total) of (?:the )?(?:ages|heights|weights|scores|number of [a-z]+) of (.+?) (?:is|was|are|were) (\d+)(?: [a-z]+)?", 子)
    if m:
        r = _參(m.group(1), 網, None)
        if r is None or len(r) < 2:
            return None
        網.事.append(("合", r, _F(m.group(2))))
        網.用 += 1
        return "合"
    m = re.fullmatch(r"(?i)the total (?:amount|number) of ([a-z]+(?: [a-z]+)?) (?:is|was) (\d+(?:\.\d+)?)", 子)
    if m:
        網.事.append(("全合", None, _F(m.group(2))))
        網.用 += 1
        return "合"
    m = re.fullmatch(r"(\d+) ([a-z]+) (?:were|are|was) [a-z]+ (?:to|for|in|on)\b[^\d]*", 子)
    if m:                                             # 4 buses were hired …（實體個數）
        網.計數 = int(m.group(1))
        網.計數物 = _單(m.group(2).lower()) if m.group(2).lower() != "buses" else "bus"
        網.用 += 1
        return "略"
    mc = re.fullmatch(r"(?i).*?\b(?:construct|build|built|has|have|had|owns|bought|made|planted|ordered) (\d+) ([a-z]+?)s(?: [^\d]*)?", 子)
    if mc and len(數) == 1 and not re.search(rf"\b(?:{_比詞}|times|than|as)\b", 子) and \
            re.search(rf"(?i)\b(?:first|second|third|fourth|last) {mc.group(2)}\b", 網.原文):
        網.計數 = int(mc.group(1))                    # construct 3 buildings … the second building（實體個數）
        網.計數物 = _單(mc.group(2).lower())
        網.用 += 1
        return "略"
    # There are …（類別）
    m = re.fullmatch(r"(?i)there (?:are|were|is) (.+)", 子)
    m0 = re.fullmatch(rf"(?:(?:{_動}) |(?=(?:{_比詞}) ))(.+)", 子)
    mw = re.fullmatch(rf"(who|which) (?:{_動}) (.+)", 子)
    if mw:
        原 = 網.上參 if mw.group(1) == "who" else 網.上原
        if not 原 or not 原[0]:
            return None
        if mw.group(1) == "which" and not (網.事 and 網.事[-1][0] == "等" and not 網.事[-1][2]):
            return None                               # which 只接在錨點句後（Penelope eats 20 pounds, which is …）
        r = _述(mw.group(2), 網)
        if r is None:
            return None
        物, 右, 常, n = r
        網.事.append(("等", (原[0], 物 or 原[1]), 右, 常))
        網.用 += n
        if not 右:
            網.上錨 = (原[0], 物 or 原[1])
        return "關"
    m1 = re.fullmatch(r"(?i)there (?:are|were) (\d+(?:\.\d+)?) ([a-z]+(?: [a-z]+)?) (?:in|on|at) ((?:the )?[A-Z][A-Za-z]*(?: (?:[A-Z][a-z]*|\d+))*)", 子)
    if m1:                                        # There are 322 voters in District 1 → 地點當主
        主文, 述 = m1.group(3), m1.group(1) + " " + m1.group(2)
    elif m:
        主文, 述 = "there", m.group(1)
    elif m0:
        主文, 述 = "代", m0.group(1)
    else:
        m = re.fullmatch(rf"(.+?) (?:(?:{_動})|(?:wants|wanted|needs|needed|plans|planned|decided|decides|has|had|have|is going|was going)(?: [a-z]+ed)? to [a-z]+|(?:can|could|will|would)(?: only)? [a-z]+)(?: (?:to|up|down|out|for|in|on|about|with|off|away|back))?(?: (?:[a-z]+ed|[a-z]+ing))?(?: (?:for|to|in|on|at|up|of))?(?: the [a-z]+| [a-z]+s(?: for| of)?)? ((?:\d|the same|equal|as (?:many|much)).+)", 子)
        if not m:
            # 一般動詞（主詞是 人名／代名詞／期段 開頭）：On Wednesday he washed 6 loads；Yesterday, he was able to reap 120
            m = re.fullmatch(rf"((?:(?:On|In|During|on|in|during) [^,]+?,? )?(?:he|she|they|it|He|She|They|It|{_名RX}))(?:(?: (?:was|were) able to| could(?: only)?| would| managed to) [a-z]+| (?:[a-z]+(?:ed|s)|ran|swam|ate|drew|grew|threw|wrote|rode|sold|made|did|took)) (?:(?:up|down|out|for|of|in|on) )?((?:\d|the same|equal|as (?:many|much)|(?:\d+/\d+) times).+)", 子)
        if not m:
            m = re.fullmatch(rf"(.+?) (?:{_動})(?: to)? (.+)", 子)
        if not m:
            # 省略主詞的述語（and 2 times as many sheep）
            if re.match(r"\d+(?:\.\d+)?(?:/\d+)? (?:times|more|fewer|less)\b|\d+(?:\.\d+)? [a-z]+", 子):
                主文, 述 = "代", 子
            else:
                return None if 數 or re.search(r"\b(?:times|than)\b", 子) else "略"
        else:
            主文, 述 = m.group(1), m.group(2)
    if 主文 == "代":
        s, 物h = "代", None
    elif 主文 == "there":
        s, 物h = None, None
    else:
        s, 物h = _主(主文, 網)
    if s == "壞":
        return None if 數 else "略"
    代主 = s == "代"
    if s == "代":
        if 網.上原:
            s, 物h = 網.上原
        else:
            s = 網.上主 if 網.上主 is not None else (網.首名 or "情境")
    if not re.search(rf"\d|\b(?:{_比詞}|times|same|equal)\b", 述):
        return "略"
    if s and not s.startswith("期:") and s != "情境":
        網.主角 = 網.主角 or s.split("'s ")[0]
    r = _述(述, 網)
    if r is None:
        return None
    物, 右, 常, n = r
    if s is None and 物h and 物 and 物h != 物 and 主文 not in ("代", "there") and not 代主:
        # 小寫專名當主（olivine has 5 more precious stones than agate）：比較對象也是小寫名詞、不是所說的物 → 名詞當主
        if 右 and all(a[0] is None and a[1] and a[1] != 物 for _, a in 右):
            s, 物 = 物h, None
            右 = [(c, (a[1], None)) for c, a in 右]
            網.類主.add(s)
            網.類主 |= {a[0] for _, a in 右}
        elif not 右 and 物h in 網.類主:
            s, 物 = 物h, None
    物 = 物 or 物h
    if 主文 == "there" and 物 is None:
        return None
    左 = (s, 物)
    if not 右:
        mt = re.search(r"(?i)\btotal\b", 子)
        if mt and s is not None and s in (網.主角, "情境"):
            網.總.append((常, 物))
        elif 物 in _泛 and 網.上錨 is None and s is None and 主文 not in ("代", "there"):
            網.總.append((常, 物))                       # The marching band has 110 members（泛稱當各類合計）
            網.泛主 = s
        else:
            網.事.append(("等", 左, [], 常))
            網.上錨 = 左
    else:
        右 = [(c, a if a != ("前錨", None) else 網.上錨) for c, a in 右]
        if any(a is None for _, a in 右):
            return None
        網.事.append(("等", 左, 右, 常))
    網.用 += n
    網.上主 = s if s not in (None,) else 網.上主
    網.上原 = 左
    網.上物 = 物 or 網.上物
    return "關" if 右 else "錨"


_泛 = {"member", "people", "person", "student", "animal", "item", "employee", "worker", "guest", "vehicle", "utensil", "writing utensil"}


def _讀問(問, 網):
    q = 問.strip().rstrip("?.").strip()
    q = re.sub(r"(?i)^(?:calculate|find|determine|compute|what is|what's|what was|what will be)\s+", "", q)
    q = re.sub(r"(?i)\byears? old\b", "years", q)
    q = re.sub(r"(?i),? in (?:pounds|dollars|inches|feet|years|minutes|hours|cm|kilograms|kg|miles),?", "", q)
    ql = q.lower()
    數 = len(_數們(_去名數(q)))
    m = re.fullmatch(r"(?i)how (?:many|much)(?: [a-z]+)*? (more|older|taller|longer|heavier|bigger|fewer|less|younger|shorter)(?: [a-z]+)*? (?:does|did|is|was|will|do|are|were|can) ((?:[A-Za-z]+'s [a-z]+)|.+?)(?: [a-z]+){0,4}? than (.+)", q)
    if m:
        A, B = _參(m.group(2), 網, None), _參(m.group(3), 網, None)
        if A and B and len(A) == 1 and len(B) == 1:
            if m.group(1).lower() in ("fewer", "less", "younger", "shorter"):
                return ("差", B[0][1], A[0][1]), 數              # how many fewer does Ivy have than Omar ＝ Omar−Ivy
            return ("差", A[0][1], B[0][1]), 數
        return None
    m = re.fullmatch(r"(?i)how (?:many|much) more ([a-z]+(?: [a-z]+)?) than ([a-z]+(?: [a-z]+)?) (?:did|does|do) .+", q)
    if m:
        return ("差", (None, _頭(m.group(1))), (None, _頭(m.group(2)))), 數
    m = re.fullmatch(r"(?i)how many more [a-z]+(?: [a-z]+)? (?:should|do|does|must|would|will) (?:they|the \d+ of them) (?:collect|need|get|buy|gather)(?: [a-z]+)? (?:so that|in order for|to make sure|so) (?:all (\d+) of them|they|the \d+ of them) (?:will |would |can )?have a (?:total|combined total) of (\d+)(?: [a-z]+)?", q)
    if m:                                             # 還差多少才到合計目標＝目標−目前合計（train-940）
        return ("目標差", int(m.group(1)) if m.group(1) else None, _F(m.group(2))), 數
    m = re.fullmatch(r"(?i)what (?:percentage|percent) of (her|his|their|the) ([a-z]+(?: [a-z]+)?) (?:are|were|is|was) ([a-z]+(?: [a-z]+)?)(, rounded to the nearest (?:percent|integer|whole number))?", q)
    if m:
        return ("百分", _頭(m.group(3)), _頭(m.group(2)), bool(m.group(4)), m.group(1).lower() != "the"), 0
    if re.search(r"\baverage\b", ql):
        mm = re.search(r"\b(?:the|all|these) (\d+)\b", ql)
        return ("平均", int(mm.group(1)) if mm else None), (1 if mm else 0)
    mt = re.search(r"\b(?:total|altogether|in all|together|combined|sum|in total|all \d+|the \d+ of them|all of them|both|these \d+ days|the \d+ days)\b", ql)
    if mt:
        mm = re.search(r"\b(?:the|all|these|for the|over the) (\d+)\b", ql)
        物 = None
        m2 = re.match(r"(?i)how (?:many|much) (?:total )?([a-z]+(?: [a-z]+)??) (?=in all|in total|altogether|total|together|combined|are|were|do|does|did|is|was|will|have|has|had|can|could|would|should)", q)
        if m2 and m2.group(1).lower() not in ("money", "time", "more", "in", "total", "do", "does", "did", "is", "are", "were", "will"):
            物 = _頭(m2.group(1))
        return ("合", int(mm.group(1)) if mm else None, 物), (1 if mm else 0)
    pats = [r"(?i)how (?:many|much)(?: ([a-z]+(?: [a-z]+){0,2}?))? (?:does|did|do|is|was|are|were|will|would|can|could|has|have|had) ((?:[A-Za-z]+'s [a-z]+)|(?:the )?" + _名RX + r"|.+?)(?: (?:[a-z]+|in [a-z ]+|on [a-z ]+|at [a-z ]+))*",
            r"(?i)how (?:old|tall|long|far|heavy|deep|high|big) (?:is|was|will|would|does|did|are) (.+?)(?: (?:be|now|currently|today|tall|long|weigh|go|travel|run|grow|in [a-z ]+))*",
            r"(?i)how (?:many|much) ([a-z]+(?: [a-z]+){0,2}?) (?:are|were|is|was|live|lives|work|works) (?:there )?(?:on|in|at) (.+)",
            r"(?i)how (?:many|much) ([a-z]+(?: [a-z]+){0,2}?) (?:are|were|is|was|will be) there",
            r"(?i)(?:the )?(?:age|height|weight|score|year) (?:of|that) (.+?)(?: (?:was|is) [a-z]+)?",
            r"(?i)(.+?)'s (?:age|height|weight|score|share)(?: now| currently)?",
            r"(?:the )?(?:total )?number of [a-z]+(?: [a-z]+)? (?:that )?([A-Z].+)"]
    for i, pt in enumerate(pats):
        m = re.fullmatch(pt, q)
        if not m:
            continue
        g = m.groups()
        if i == 0:
            物 = _頭(g[0]) if g[0] else None
            if re.match(r"(?:on|in|at|there)\b", g[1]):
                continue
            if g[1].lower() in ("he", "she", "they", "it"):
                return ("一", ("人代", 物), 物), 數               # 代名詞問句：期段模式＝各期加總；人模式不准猜是誰
            if 物 and re.fullmatch(r"[a-z]+", g[1]) and g[1] not in _代 and g[1] not in ("there", "left", "now", "on", "in", "at", "with", "for", "there", "remaining", "needed", "total", "altogether"):
                return ("一", (None, g[1] + " " + 物), None), 數          # how many books were damaged → damaged book
            r = _參(g[1], 網, None)
            if r is None or len(r) != 1:
                continue
            a = r[0][1]
            return ("一", (a[0], a[1] or 物), 物), 數
        if i in (2,):
            r = _參(g[1], 網, None)
            if r is None or len(r) != 1:
                continue
            a = r[0][1]
            return ("一", (a[0], _頭(g[0])), _頭(g[0])), 數
        if i == 3:
            return ("一", (None, _頭(g[0])), _頭(g[0])), 數
        r = _參(g[0], 網, None)
        if r is None or len(r) != 1:
            continue
        return ("一", r[0][1], None), 數
    return None


def 關係網通用(q):
    """實體之間的倍數、加減關係＋錨點 → 線性方程組，問某實體／合計／差／平均。
    （#381 繼承缺口：舊卡族 正版卡所求／have、方程反推、問句合計、家族合計、R8K、正版卡所求／total、sub、其他謂詞）
    舊卡綁定：have(A, 物, mul(K, have(B, 物, ?)))、have(A, 物, add(…, D))、equation(add(A, B), N)、ask(have(C, 物, ?))。
    手拆（train-2264）：Sun＝2·Rose＋1000、Rose＝3·Willow−500、Willow＝2000 → Rose＝5500 → Sun＝12000。
    綁定：陳述的數字全部吃掉；每個含數子句都要讀成一條關係或錨點，讀不懂 → 拒；解唯一、正、整數（錢可兩位小數）；問的實體要出現過。"""
    p = _拆題(q)
    if not p:
        return None
    陳, 問 = p
    陳 = [re.sub(r"(?i),? with the ([a-z]+ [a-z]+) being ", r". The \1 is ", 正(x)) for x in 陳]
    陳 = [y for x in 陳 for y in re.split(r"(?<=\.) (?=The )", x)]
    if os.environ.get("A1五十三") != "0":
        # A1 第五十三任【改動】（主 agent 急件，NIM 第九輪 關係量-非整數-換數#2：Priya spotted 18 birds, and her friend Elena counted 5 more than
        #   half the number Priya saw → 舊碼把 her friend Elena 的主詞讀成 Priya（priya＝number priya saw/2＋5），答 44；應 18＋(9＋5)＝32）：
        # ①同位語「her／his／their 親屬 Name」＝Name；②「the number (that) Name V-ed」＝Name 的量（Name 只有一個量時）
        親 = r"(?:friend|brother|sister|cousin|neighbor|classmate|teammate|roommate|mother|father|mom|dad|son|daughter|aunt|uncle|grandma|grandpa|partner|wife|husband)"
        陳 = [re.sub(rf"\b(?:[Hh]er|[Hh]is|[Tt]heir) (?:[a-z]+ )?{親},? ([A-Z][a-z]+)\b,?", r"\1", x) for x in 陳]
        陳 = [re.sub(r"\bthe (?:number|amount|count) (?:of [a-z]+ )?(?:that )?([A-Z][a-z]+) (?:saw|counted|spotted|found|had|has|got|collected|picked|caught|made|did|scored|read|bought|sold|owned|owns)\b",
                     r"\1", x) for x in 陳]
    問 = 正(問)
    m = re.fullmatch(r"(?i)((?:calculate|find|determine|what is|how)\b.+?) if (.+?)[.?]?", 問)
    if m:
        陳 = 陳 + [m.group(2)]
        問 = m.group(1) + "?"
    全 = " ".join(陳) + " " + 問
    # 擋錯（讀英文線反例卡）：①單位要換算（feet↔inches、hours↔minutes…）另族；②事件句（loses／gives／spent…）是帳本不是關係；③期段×多人是二維表
    for a, b in (("feet|foot", "inch"), ("hour", "minute"), ("pound", "ounce"), ("meter", "centimeter"), ("yard", "feet|foot"),
                 ("dollar|\\$", "cent"), ("week", "day"), ("gallon", "quart|cup"), ("kilogram|kg", "gram"), ("mile", "kilometer|km\\b")):
        if re.search(rf"(?i)\b(?:{a})", 全) and re.search(rf"(?i)\b(?:{b})", 全):
            return _拒("單位要換算")
    # ④問未來／過去時點（in 4 years、after 10 years、ago）另族（年齡時間軸）；⑤時點標記（this year／last year）可能只屬某一句；
    # ⑥率（per hour）＋問一段時間 另族；⑦how many more … need（缺口）另族
    if re.search(r"(?i)\b(?:in|after) \d+ (?:years?|months?|weeks?|days?)\b|\bago\b|\b(?:this|last|next) (?:year|month|week)\b", 全):
        return _拒("時點另族")
    if re.search(r"(?i)\d+-(?:hour|day|week|minute)|\bfor (?:a|an|\d+) (?:hours?|days?|weeks?|workday|months?)\b|\bin (?:\d+) (?:hours|days|weeks|months)\b", 問):
        return _拒("率另族")
    if re.search(r"(?i)\bhow many more\b(?!.*\b(?:than|so that|total)\b)|\bneeds?\b(?! to)", 問):
        return _拒("缺口另族")
    if re.search(r"(?i)\bafter (?:growing|adding|getting|buying|giving|losing|eating|selling|receiving|\d)", 問):
        return _拒("問句帶事件")
    if re.search(r"(?i)\b(?:as long|as far|as fast)\b", 全):
        return _拒("時長／速率比較另族")
    # A1 第五十一任【改動】主答欄真錯（使用者規則六查到：Liam cycles 8 kilometers on each training ride. If he rides 3 times a week, how many
    #   kilometers … in one week? 舊答 8，把 rides 3 times a week 讀成 kilometer＝3×week；應 24）：「N times a week／per week／a day」是頻率
    #   （事件幾次），不是兩量之間的倍數關係 → 本族不收，交週頻帳族。A1五十一=0 → 舊版
    if os.environ.get("A1五十一") != "0" and re.search(
            r"(?i)\b(?:\d+|once|twice|thrice) times? (?:a|an|per|each|every) (?:day|week|month|year|hour|minute|morning|night|weekend)\b|"
            r"\b(?:once|twice|thrice) (?:a|an|per|each|every) (?:day|week|month|year)\b|\b(?:\d+) times? (?:daily|weekly|monthly|yearly)\b", 全):
        return _拒("頻率句另族")
    # ⑧問句點名的人／物要在陳述出現（換人、換物）
    陳全 = " ".join(陳)
    for w in re.findall(r"\b([A-Z][a-z]+)\b", 問):
        if w.lower() not in _停名 and not re.search(rf"\b{w}", 陳全) and not re.search(rf"\b{w[:-1]}\b", 陳全):
            return _拒(f"問句的人沒出現：{w}")
    mqn = re.match(r"(?i)how many ([a-z]+)", 問)
    if mqn and not re.search(r"(?i)\b(?:total|altogether|in all|together|combined)\b", 問) and \
            mqn.group(1).lower() not in ("more", "fewer", "less", "times", "total", "years", "people", "in") and \
            not re.search(rf"(?i)\b{re.escape(_單(mqn.group(1).lower()))}", 陳全):
        A42 = _A46()._A42()
        名詞們 = {_單(w.lower()) for w in re.findall(r"\b\d+(?:\.\d+)? ([a-z]+)", 陳全)}
        if not any(A42._同快查(n, _單(mqn.group(1).lower())) for n in 名詞們):
            return _拒(f"問句的物沒出現：{mqn.group(1)}")
    if re.search(r"(?i)\b(?:loses|lost|gives|gave|give|spent|spends|ate|dropped|broke|traded|took|withdrew|donated|"
                 r"threw|left with|kept|returned|sold \d+ of|used \d+ of|uses \d+ of)\b", " ".join(陳)):
        return _拒("事件句另族")
    if re.search(r"(?i)\b(?:on|in|during) (?:the )?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|first|second|third)\b", 全) and \
            len({w for w in re.findall(r"\b[A-Z][a-z]+\b", " ".join(陳)) if w.lower() not in _停名 and not re.fullmatch(_期, w.lower())}) >= 2:
        return _拒("期段×多人")
    網 = _網(q)
    mf = re.match(r"([A-Z][a-z]+) ", 陳[0]) if 陳 else None
    網.首名 = mf.group(1).lower() if mf and mf.group(1).lower() not in _停名 else None
    for 子 in _子句們(陳):
        子 = re.sub(r"(?i)^(?:if|considering|given that|assuming|also|so|then|finally)\s+", "", 子).strip()
        r = _讀子句(子, 網)
        if r is None:
            return _拒("子句讀不懂：" + 子)
    if not any(e[0] == "等" and e[2] for e in 網.事):
        return _拒("沒有關係句")
    目 = _讀問(問, 網)
    if 目 is None:
        return _拒("問句讀不懂：" + 問)
    目, 問用 = 目
    if 網.用 + 問用 != len(_數們(_去名數(" ".join(陳) + " " + 問))):
        return _拒(f"數字沒吃完 {網.用}+{問用}≠{len(_數們(_去名數(' '.join(陳) + ' ' + 問)))}")
    # 決定模式：不同的主（人／具名物／期段）兩個以上 → 人模式
    原們 = []
    for e in 網.事:
        if e[0] == "等":
            原們.append(e[1]); 原們 += [a for _, a in e[2]]
        elif e[0] == "合":
            原們 += [a for _, a in e[1]]
    主們 = {a[0] for a in 原們 if a[0] and a[0] != "情境"}
    if os.environ.get("A1五十三") != "0" and any(str(a[0]).startswith("期:") for a in 原們 if a[0]) and \
            re.search(r"(?i)\b(?:today|yesterday|tomorrow|tonight|this (?:morning|afternoon|evening|week|month|year)|last (?:night|week|month|year)|next (?:week|month|year))\b", 問):
        # A1 第五十三任【改動】（急件 Sofia 倍鏈 的反例卡：Ben 9 pears yesterday、Today three times、問 … tomorrow → 舊答 9）：
        # 前文有時段變數、問句又點時段 → 所求要綁時段，本族的 所求 只綁人 → 不答（交 A1三十一 關係量 的時段所求）
        return _拒("問句點時段、前文有時段變數（本族不綁時段）")
    人 = len(主們) >= 2
    if 人:
        物們 = {_單(a[1].split()[-1]) for a in 原們 if a[0] and a[1] and a[1] != a[0] and not str(a[0]).startswith("期:")}
        if len(物們) > 1:
            return _拒(f"人模式物不一致 {物們}")      # Lake Willow 4 times as many swans … Crystal Lake has 12 herons
        詞們 = {_單((a or b).lower()) for a, b in re.findall(r"(?i)\b\d+(?:\.\d+)? (?:more |fewer |less )?([a-z]+)|\b(?:more|fewer|less) ([a-z]+) than", _去名數(" ".join(陳)))}
        詞們 -= {網.計數物} if getattr(網, "計數物", None) else set()
        詞們 = {w for w in 詞們 if w not in _單位 and w not in ("time", "more", "less", "fewer", "than", "year", "foot", "feet", "inch", "pound", "dollar", "cent", "mile", "minute", "hour", "of", "and", "the", "a", "as", "times", "percent")}
        if len(詞們) > 1 and not all(網.類主 & {w} for w in 詞們):
            return _拒(f"人模式名詞不一致 {詞們}")    # Together they swam 45 laps. Leo swam 5 more lengths than Mia
        if os.environ.get("A1五十四") != "0" and len(物們) == 1:
            # A1 第五十四任【改動】（名詞化問句的反例卡：painted canvases … 問 total number of drawings they made → 舊答 9）：
            #   問句點名的物（total number of Y／how many Y）陳述裡一次都沒出現、也不是陳述的物的上位詞 → 不答
            #   （batches of cookies 問 batches、comic books 問 comic books：Y 在陳述出現過 → 照舊）
            mY = re.search(r"(?i)\b(?:total number of|how many) ([a-z]+)\b", 問)
            if mY:
                Y, X0 = _單(mY.group(1)), next(iter(物們))
                陳詞 = {_單(w) for w in re.findall(r"[A-Za-z]+", " ".join(陳))}
                if Y not in _單位 and Y not in ("more", "less", "fewer", "of", "times", "total") and Y != X0 and Y not in 陳詞 and \
                        not _A46()._A42().同物(X0, Y):
                    return _拒(f"人模式所求物不是陳述的物 {Y}／{X0}")

    所有 = [a[0] for a in 原們 if a[0] and "'s " in a[0]]
    裸 = {a[0] for a in 原們 if a[0] and "'s " not in a[0]}
    if 目[0] in ("一", "差"):
        裸 |= {a[0] for a in 目[1:3] if isinstance(a, tuple) and a[0]}
    別 = {}
    for o in set(所有):
        x = o.split("'s ")[0]
        if x in 裸 and len({p for p in 所有 if p.split("'s ")[0] == x}) == 1:
            別[o] = x                                 # Oli's banana split ↔ than Oli's ↔ Oli

    def 鍵(a):
        if 人:
            o = 別.get(a[0], a[0])
            return o if o and o != "情境" else a[1]
        return a[1] if a[1] else a[0]
    sp = 網.sp
    var = {}

    def V(a):
        k = 鍵(a)
        if k is None:
            raise KeyError("空鍵")
        if k not in var:
            同 = [kk for kk in var if kk.endswith("'s " + k) or k.endswith("'s " + kk) or (" " in kk and kk.split()[-1] == k and len(k.split()) == 1 and False)]
            if len(同) == 1:
                return var[同[0]]
            var[k] = sp.Symbol("x%d" % len(var))
        return var[k]
    eqs = []
    try:
        for e in 網.事:
            if e[0] == "等":
                if any(鍵(a) == 鍵(e[1]) for _, a in e[2]):
                    return _拒("自己比自己：" + str(網.事))
                eqs.append(sp.Eq(V(e[1]), sum((sp.Rational(c.numerator, c.denominator) * V(a) for c, a in e[2]), sp.Integer(0)) + sp.Rational(e[3].numerator, e[3].denominator)))
            elif e[0] == "合":
                eqs.append(sp.Eq(sum(V(a) for _, a in e[1]), sp.Rational(e[2].numerator, e[2].denominator)))
        if 網.總:
            if 人 or len(網.總) != 1:
                return _拒("合計句在人模式")
            N, 物 = 網.總[0]
            部 = [x for k, x in var.items() if k != 物]
            if 物 in var:
                return _拒("合計物也是一類")
            eqs.append(sp.Eq(sum(部), sp.Rational(N.numerator, N.denominator)))
        for e in 網.事:
            if e[0] == "全合":
                eqs.append(sp.Eq(sum(var.values()), sp.Rational(e[2].numerator, e[2].denominator)))
        if 目[0] == "一":
            k = 鍵(目[1])
            if k not in var:
                if 人 and all(str(x).startswith("期:") for x in var) and 目[1][0] and not str(目[1][0]).startswith("期:"):
                    同 = ["＋".join(var)]                        # 期段模式問「某人一共」：各期加總（Yesterday 120, Today 50 more → 290）
                    var[同[0]] = sum(list(var.values()))
                elif 人 and 目[1][0] and 目[1][0] in 網.名鍵:
                    return _拒(f"問的人沒有量：{目[1][0]}")
                else:
                    同 = []
                if not 同:
                    同 = [kk for kk in var if kk.endswith("'s " + str(k)) or (not 人 and 目[2] and kk == 目[2])]
                if len(同) != 1:
                    # 類別：query 多了中心詞（brass ↔ brass players）；同中心詞多修飾（bead ↔ silver bead）不算
                    同 = [kk for kk in var if k and set(kk.split()) < set(str(k).split()) and kk.split()[-1] != str(k).split()[-1]]
                if len(同) != 1 and not 人 and 目[2] and len(var) >= 2 and str(k) == 目[2] and len(目[2].split()) == 1 and \
                        all(x.split()[-1] != 目[2] for x in var):         # 上位詞（animals ⊃ cow, sheep）；silver bead 不是上位詞
                    A42 = _A46()._A42()
                    if all(A42._同快查(x, 目[2]) or A42._同快查(x.split()[-1], 目[2].split()[-1]) for x in var):
                        同 = ["＋".join(var)]
                        var[同[0]] = sum(list(var.values()))
                if len(同) != 1:
                    return _拒(f"問的實體沒出現：{k}｜{list(var)}")
                k = 同[0]
            目式, 目名 = var[k], k
        elif 目[0] == "差":
            ka, kb = 鍵(目[1]), 鍵(目[2])
            if ka not in var or kb not in var:
                return _拒(f"差的實體沒出現 {ka} {kb} {list(var)}")
            目式, 目名 = var[ka] - var[kb], f"{ka}−{kb}"
        elif 目[0] == "目標差":
            _, n, N = 目
            if n and n != len(var):
                return _拒("目標差人數不符")
            目式, 目名 = sp.Rational(N.numerator, N.denominator) - sum(var.values()), f"{N}−全部合計"
        elif 目[0] == "百分":
            _, y, 全, 捨, 她的 = 目
            if 人 or y not in var:
                return _拒("百分比：部分不在類別裡")
            A42 = _A46()._A42()
            # her hair decorations：同一主人的所有類別合起來（使用者 02:04 上位詞＝全部項目總和；主 agent :47 手拆 train-2416）
            if not 她的 and not all(A42._同快查(x, 全) or A42._同快查(x.split()[-1], 全.split()[-1]) or x.split()[-1] == 全.split()[-1] for x in var):
                return _拒("百分比：上位詞不涵蓋各類")
            目式, 目名 = var[y] * 100 / sum(var.values()), f"{y}÷全部×100"
            網.四捨 = 捨
        elif 目[0] == "平均":
            if 目[1] and 目[1] != len(var):
                return _拒("平均人數不符")
            目式, 目名 = sum(var.values()) / len(var), "平均"
        else:
            _, n, 物 = 目
            ks = list(var)
            點名 = [w.lower() for w in re.findall(r"\b([A-Z][a-z]+)\b", 問) if w.lower() not in _停名]
            if 人 and len(點名) >= 2:                     # How many … do Theo and Priya own in total → 只加點名的
                if any(w not in var for w in 點名):
                    return _拒("合計點名的人不在")
                ks = 點名
            if 物 and not 人:
                ks2 = [k for k in var if k.split()[-1] == 物.split()[-1] or k == 物]
                if len(ks2) == 1 and len(ks) > 1:
                    return _拒("合計的物只對到一類")
                if ks2 and len(ks2) < len(ks):
                    ks = ks2
            if n and n != len(ks):
                return _拒("合計個數不符")
            目式, 目名 = sum(var[k] for k in ks), "合計 " + "＋".join(ks)
    except KeyError:
        return _拒("空鍵" + str(網.事))
    if len(var) < 2:
        return _拒("變數不足")
    if "情境" in var or any(str(k).startswith("情境") for k in var):
        return _拒("有沒綁到主的量")
    if 網.計數 is not None and 網.計數 != len(var) and not (網.計數 + 1 == len(var) and any(e[0] == "全合" for e in 網.事) and False):
        if not (網.計數 == len([k for k in var if k != 網.主角])):
            return _拒(f"個數不符 {網.計數}≠{len(var)}")
    try:
        解 = sp.solve(eqs, list(var.values()), dict=True)
    except Exception:
        return _拒("解不出")
    if len(解) != 1:
        return _拒("解不唯一／無解：" + str(eqs))
    值 = sp.sympify(目式).subs(解[0])
    if 值.free_symbols:
        return _拒("所求沒定：" + str(eqs) + str(網.事))
    try:
        v = Fraction(str(sp.nsimplify(值)))
    except Exception:
        return None
    四捨 = ""
    if getattr(網, "四捨", None) is not None:
        if v.denominator != 1:
            if not 網.四捨:
                return _拒("百分比不整除又沒說四捨五入")
            原 = v
            v = Fraction(int(v + Fraction(1, 2)))
            四捨 = f"四捨五入：{float(原):.2f} → {v}"
    for x in var.values():
        y = x.subs(解[0])
        if not y.free_symbols and y < 0:
            return _拒("有負值")
    錢 = bool(re.search(r"\$|\bdollars?\b|\bcents?\b", q))
    if not 錢 and v.denominator != 1 and not re.search(r"\d\.\d|\d/\d", q):
        return _拒("可數物件解出非整數")              # A1 第五十任：主 agent 12-04 整數守門（訊息改名；行為同前）
    if v <= 0 or (v * 100).denominator != 1:
        return _拒("答非正或非整數")
    for x in var.values():
        y = x.subs(解[0])
        if not y.free_symbols and y == 0:
            return _拒("有零值")
    名表 = {str(x): k for k, x in var.items()}
    式 = "；".join(re.sub(r"x\d+", lambda mm: 名表.get(mm.group(0), mm.group(0)), f"{e.lhs} = {e.rhs}") for e in eqs)
    return _ok(v, [f"短句：{'人' if 人 else '類別'}模式，每個實體一個變數", f"等式：{式}", f"所求：{目名}"] + ([四捨] if 四捨 else []))


# ─────────────────────────── 族二：單帳流水 ───────────────────────────
_加動 = (r"received|receives|got|gets|found|finds|earned|earns|added|adds|put in|puts in|deposited|deposits|collected|collects|"
        r"picked|picks|won|wins|gained|gains|got on|get on|got in|joined|join|came|arrived|enrolled|bought|buys|caught|catches|harvested|"
        r"signed up|added|baked|made|grew|planted|brings|brought")
_減動 = (r"spent|spends|lost|loses|dropped|drops|ate|eats|withdrew|withdraws|sold|sells|used|uses|took out|takes out|took|takes|"
        r"got off|get off|removed|removes|paid|pays|donated|donates|threw away|throws away|broke|gave away|gives away|gave|gives|"
        r"left|dropped out|borrowed|quit|quits|drank|drinks|mailed|spilled|burned|melted|wilted|popped|died|ran away|flew away|swam away")


def 單帳流水(q):
    """一個主體（人或容器）一本帳：起點＋依序的流入／流出（N、K 倍那筆、幾分之幾當下的量、the rest），問最後剩多少／一開始多少／某一筆。
    （#381 繼承缺口：舊卡族 守恆帳本、正版卡所求／have 的 have(人, 物, ?, now)＝start＋Σchange；帳本反解）
    舊卡綁定：have(S, 物, N, start)；change(S, 物, ±N)；give(A, S, 物, N)＝S 流入；ask(have(S, 物, ?, now|start))。
    手拆（train-1680）：bowl 起點 349；Talitha took 108 → −108；Solomon took 153 → −153；remain＝88。
    綁定：只能一本帳（其他人只能是給主體或從容器拿）；每個含數子句都要讀成一筆；數字全吃掉；未知（some／at first／by lunchtime）最多一個；答非負。"""
    p = _A46()._拆(q)
    if not p:
        return None
    陳, 問 = p
    陳 = [正(x) for x in 陳]
    問 = 正(問)
    import sympy as sp
    x = sp.Symbol("x")
    錢 = bool(re.search(r"(?i)\bmoney\b|\$|\bdollars?\b|\bcents?\b|how much (?:did|does|will|is|was|has|of)", q)) and not re.search(r"(?i)how many", 問)
    qm = re.search(r"(?i)\bhow many (?:(?:pieces|cups|pairs|cans|bags|boxes|bottles|slices) of )?([a-z]+(?: (?!(?:are|is|was|were|do|does|did|will|can|could|remain|remained|has|have|had|left|now|in|on|at)\b)[a-z]+)?)", 問)
    物 = _頭(qm.group(1)) if qm else None
    主 = None
    mq = re.search(rf"(?i)\b(?:does|did|do|will|would) ({_名RX}|he|she|they|it|the [a-z]+)\b", 問)
    if mq:
        主 = mq.group(1).lower()
    帳 = None          # 當下值（sympy 式）
    步 = []
    用 = 0
    上額 = {}
    未知 = 0
    價 = {}
    終 = None
    未事 = None
    # 先掃價表（Each X cost $P 可能寫在買之後）
    for s in 陳:
        for 子 in re.split(r",? and (?=each )|, ", s.strip().rstrip(".")):
            子 = re.sub(r"(?i)^(?:if|and) ", "", 子.strip())
            m = re.fullmatch(r"(?i)each ([a-z]+(?: [a-z]+){0,3}) (?:costs?|is|was) (\d+(?:\.\d+)?)(?: each)?", 子) or \
                re.fullmatch(r"(?i)(?:the |a )?[a-z]+(?: [a-z]+){0,3} (?:sells|sold|offers) ([a-z]+(?: [a-z]+)?) (?:for|at) (\d+(?:\.\d+)?)(?: each| apiece)?", 子) or \
                re.fullmatch(r"(?i)(?:the )?([a-z]+(?: [a-z]+)?) costs? (\d+(?:\.\d+)?) each", 子)
            if m and 錢:
                價[_頭(m.group(1).split(" of ")[-1]) if " of " in m.group(1) else _頭(m.group(1))] = _F(m.group(2))
                if " of " in m.group(1):
                    價[_頭(m.group(1).split(" of ")[0])] = _F(m.group(2))
    mw = re.search(r"(?i),? when (?:he|she|they) had (\d+(?:\.\d+)?) at the beginning\??$", 問)
    if mw:                                          # 問句尾帶起點（…left, when she had $760 at the beginning?）
        陳 = [f"She had {mw.group(1)}"] + 陳
        問 = 問[:mw.start()] + "?"
    動RX = "|".join(sorted(set((_加動 + "|" + _減動).split("|")), key=len, reverse=True))
    # 擋錯（讀英文三十／三一 反例卡，主 agent 05:xx 轉交）
    陳文 = " ".join(陳)
    if re.search(r"(?i)\b(?:traded|trades|trade|swapped|exchanged|shared|lent)\b", 陳文):
        return _拒("交換方向不明")
    if re.search(r"(?i)\bthan\b", 陳文):
        return _拒("比較句不是帳")
    if re.search(r"(?i)\b(?:customers|shoppers|visitors|buyers|guests|tourists|people|someone)\b (?:bought|buy|buys|took|purchased|ate)\b", 陳文):
        return _拒("外人買走（店帳另族）")
    人名們 = {w for w in re.findall(r"(?<!\bto )(?<!\bin )(?<!\bat )(?<!\bfrom )(?<!\bof )\b([A-Z][a-z]+)(?:'s)? [a-z]", 陳文)
            if w.lower() not in _停名 and not re.fullmatch(_期, w.lower())}
    if len(人名們) >= 2 and re.search(r"(?i)(?:^|[.,;] |\band |\bthen )(?:he|she|they)\b", 陳文):
        return _拒("代名詞候選不只一個（使用者 02:53：往前找到段首）")
    if re.search(r"(?i)\b(?:[A-Z][a-z]+|they|both) (?:have|had|has) \d+(?:\.\d+)? [a-z]+(?: [a-z]+)? each\b", 陳文):
        return _拒("各有 N（多主）")
    if not 全關49():
        擋 = _帳容器擋49(陳文, 問, 物)
        if 擋:
            return _拒(擋)
    帳主 = None
    for s in 陳:
        s = s.strip().rstrip(".")
        片 = re.split(rf"(,? and then |, then |\. Then |,? and (?=(?:he|she|they|[A-Z][a-z]+) [a-z]+)|,? and (?=\d+ [a-z]+ (?:{動RX})\b)|,? and (?=(?:gave|gives|spent|spends)\b)|,? and (?=\d+(?:/\d+)?(?:\.\d+)? times (?:that|it)\b)|,? so |, but |; )", s)
        子們 = [片[0]]
        for i in range(1, len(片), 2):
            if "and" in 片[i] and not re.search(rf"\b(?:{動RX}|has|have|had|is|are|was|were)\b|\d", 子們[-1]):
                子們[-1] += 片[i] + 片[i + 1]           # 左邊只是名字（Leticia, Nina, and Rosalie have …）→ 不切
            else:
                子們.append(片[i + 1])
        for 子 in 子們:
            子 = re.sub(r"(?i)^(?:if|then|after that|later|finally|next|also|on the way|after the party|by evening|by lunchtime|in the evening|however|at checkout),? ", "", 子.strip()).strip()
            子 = re.sub(r"(?i)^(?:at|on|in|during|by) (?:the|her|his|its|a) (?:first|second|third|fourth|fifth|next|last|certain) [a-z]+,? ", "", 子)
            子 = re.sub(r"(?i)^(?:the )?(?:next|following|previous) (?:day|week|month|year),? ", "", 子)
            子 = re.sub(r"(?i)\b(?:has|had) saved(?: up)?\b", "had", 子)
            子 = re.sub(r"(?i)\ba (?:bouquet|bag|box|jar|pile|basket|collection) of (?=\d)", "", 子)
            子 = re.sub(r"(?i)\b(\d+) dozen\b", lambda mm: str(int(mm.group(1)) * 12), 子)
            期數 = 1
            mp = re.match(r"(?i)(?:during|for|in|over) the next (\d+) [a-z]+,? (.+?)(?: each time| every time| each [a-z]+)$", 子)
            if mp:
                期數 = int(mp.group(1)); 子 = mp.group(2); 用 += 1
            ns = _數們(子)
            # 價表：Each X cost(s) $P／X cost $P each／A X is $P
            m = re.fullmatch(r"(?i)(?:if )?each ([a-z]+(?: [a-z]+){0,3}) (?:costs?|is|was) (\d+(?:\.\d+)?)(?: each)?(?:,? and each [a-z]+(?: [a-z]+){0,3} (?:costs?|is|was) (\d+(?:\.\d+)?))?", 子) or \
                re.fullmatch(r"(?i)(?:if )?(?:the )?([a-z]+(?: [a-z]+)?) costs? (\d+(?:\.\d+)?) each", 子)
            m = m or re.fullmatch(r"(?i)(?:the |a )?[a-z]+(?: [a-z]+){0,3} (?:sells|sold|offers) ([a-z]+(?: [a-z]+)?) (?:for|at) (\d+(?:\.\d+)?)(?: each| apiece)?", 子)
            if m and 錢:
                價.setdefault(_頭(m.group(1)), _F(m.group(2))); 用 += 1 + (1 if m.lastindex and m.lastindex >= 3 and m.group(3) else 0)
                continue
            # 終態：She has $70 left／There were 60 books remaining
            m = re.fullmatch(rf"(?i)(?:{_名RX}|he|she|they|it|the [a-z]+) (?:has|had|have|is left with|was left with|ends up with|ended up with) (\d+(?:\.\d+)?)(?: [a-z]+)*? (?:left|remaining|left over)(?: by [a-z ]+| at the end[a-z ]*)?", 子)
            if m and 帳 is not None:
                終 = sp.Rational(m.group(1)); 用 += 1
                continue
            # 起點
            m = re.fullmatch(r"(?i)(?:in [a-z ]+, )?(\d+) ([a-z]+) (?:have|has|had|own|brought) (\d+) ([a-z]+(?: [a-z]+)?) each", 子)
            if m and 帳 is None:                       # 10 children have 7 books each
                if 物 and not _同物(m.group(4), 物):
                    return _拒("起點的物不是所問")
                帳 = sp.Integer(int(m.group(1)) * int(m.group(3))); 用 += 2
                步.append(f"起點＝{m.group(1)}×{m.group(3)}＝{帳}")
                continue
            m = re.fullmatch(rf"(?i)(?:there (?:were|are|was) |(?:{_名RX}|he|she|they|it|(?:the|a|an) [a-z]+(?: [a-z]+)?|.+? and {_名RX})(?: (?:neatly|initially|originally|first|already))? (?:had|has|have|held|holds|contained|contains|saved|started with|starts with|start with|brought|collected|baked|made|bought|picked|got|arranges|arranged|placed|put|puts|filled|stocked|stacked)(?: a total of| neatly| initially| originally)? )(\d+(?:\.\d+)?|some|a number of|a few)(?: ([a-z]+(?: [a-z]+){{0,3}}?))?(?: (?:in|on|at|to|with|for|into) [a-z0-9' ]+)?", 子)
            if m and 帳 is None:
                if not 錢 and 物 and m.group(2) and not _同物(m.group(2), 物):
                    return _拒("起點的物不是所問")
                if m.group(1).isdigit() or re.fullmatch(r"\d+\.\d+", m.group(1)):
                    帳 = sp.Integer(0) + sp.Rational(str(m.group(1))); 用 += 1
                else:
                    帳 = x; 未知 += 1
                ms = re.match(rf"({_名RX})\b", 子)
                帳主 = ms.group(1).lower() if ms and ms.group(1).lower() not in _停名 else "容器"
                if re.match(r"(?i)(?:he|she|they)\b", 子):
                    帳主 = "代"
                步.append(f"起點＝{帳}")
                continue
            # 別人給主體：S's mother gave her $N／X gave him N
            m = re.fullmatch(rf"(?i)(?:(?:{_名RX}'s [a-z]+|his [a-z]+|her [a-z]+|{_名RX}) )?(?:gave|gives|handed|sent) (him|her|them|{_名RX}) (?:another |an extra )?(\d+(?:\.\d+)?)(?: (?!times\b|than\b|as\b)[a-z]+)*", 子)
            if m and (m.group(1).lower() in ("him", "her", "them") or m.group(1).lower() == 主):
                m = re.match(r".*?(\d+(?:\.\d+)?)", 子)
                帳 = (帳 if 帳 is not None else sp.Integer(0)) + sp.Rational(m.group(1)); 用 += 1
                步.append(f"流入 +{m.group(1)}"); 上額["gave"] = sp.Rational(m.group(1))
                continue
            # 一般流入／流出
            # 被動：a certain number of books had been borrowed／30 more books had been borrowed
            mp2 = re.fullmatch(rf"(?i)(a certain number|some|a number|\d+(?: more)?)(?: of)? ([a-z]+(?: [a-z]+)?) (?:had been|have been|has been|were|was|got) ({動RX})", 子)
            me = re.match(r"(?i)(\d+(?:/\d+)?(?:\.\d+)?) times (?:that|it|that amount)\b", 子)
            mf = re.fullmatch(rf"(?i)(\d+/\d+|\d+(?:\.\d+)?%) (?:times )?(?:of )?(?:the|them|these|those|her|his)(?: [a-z]+)*? (?:were|was|had been|have been|got) ({動RX})", 子)
            if mf and 帳 is not None:                  # 1/3 of the flowers in the vase were wilted（當下的幾分之幾流出）
                w = mf.group(1)
                f = sp.Rational(w[:-1]) / 100 if w.endswith("%") else sp.Rational(w)
                v = f * 帳
                帳 = 帳 - v if re.fullmatch(_減動, mf.group(2).lower()) else 帳 + v
                用 += 1
                步.append(f"流{'出' if re.fullmatch(_減動, mf.group(2).lower()) else '入'} {w}×當下＝{v}")
                continue
            if mp2:
                動 = mp2.group(3).lower()
                量文 = mp2.group(1) + " " + mp2.group(2)
            elif me and 上額:                           # … and half that for the hotel（沿用前一個動詞）
                動 = list(上額)[-1]
                量文 = me.group(0)
            else:
                m = re.fullmatch(rf"(?i)(?:(?:{_名RX}|he|she|they|it|(?:the|their|his|her) [a-z]+|\d+ (?:new |more )?(?:people|students|passengers|kids|children|members)(?: more)?)(?: (?:also|then|only|accidentally|immediately))? )?({動RX})(?: (?:him|her|them))?(?: (.+))?", 子)
                if not m:
                    if ns:
                        return _拒("子句讀不懂：" + 子)
                    continue
                動, 量文 = m.group(1).lower(), (m.group(2) or "")
                # 誰做的：帳主本人／代名詞／無主詞 才算；容器帳可以讓具名的人「拿走」；其他人（Anna spent、Tom broke、Her mom baked）→ 拒
                主詞 = 子[:m.start(1)].strip()
                if 主詞 and not re.fullmatch(r"(?i)(?:he|she|they|it)(?: (?:also|then|only|accidentally|immediately))?|\d+ .*", 主詞):
                    名 = re.match(rf"({_名RX})", 主詞)
                    if 帳主 is None and 主:
                        帳主 = 主
                    if 帳主 == "容器":
                        if not (名 and re.fullmatch(r"took|takes|ate|eats|borrowed|removed|removes|picked|spent|spends|used|uses", 動)):
                            if not re.fullmatch(r"(?i)(?:the|a|an) [a-z]+", 主詞):
                                return _拒("容器帳的別人動作：" + 子)
                    elif not (名 and 名.group(1).lower() == 帳主):
                        return _拒("別人的動作：" + 子)
                mn = re.match(r"(\d+) (?:new |more )?(?:people|students|passengers|kids|children|members)", 子)
                if mn:
                    量文 = mn.group(1) + " " + 量文
            加 = bool(re.fullmatch(_加動, 動)) and not re.fullmatch(_減動, 動)
            if 動 in ("bought", "buys") and 錢:
                加 = False
            倍 = 1
            mr = re.fullmatch(r"(?i)(?:(?:her|his|their) )?([a-z]+) and ([a-z]+) (.+) each", 量文)
            if mr:                                       # gave her brother and sister 5 each → ×2
                倍 = 2; 量文 = mr.group(3)
            量文 = re.sub(r"(?i)^the remaining ", "", 量文)
            量文 = re.sub(r"(?i)\s+the (?:week|day|month|year|next day) after(?: that)?$|\s+(?:the next|that) (?:week|day|month|year)$", "", 量文)
            量文 = re.sub(r"(?i)\s+(?:out|away|off|back|up|down|over|in)$", "", 量文)
            if re.match(r"(?i)(?:a certain number|some|a number)\b", 量文):
                amt = (x, 0, 1)
                未事 = 動
            else:
                amt = _額(量文, 帳, 上額, 價, 錢, 物, x)
            if amt is None:
                return _拒("量讀不懂：" + 子)
            v, n, 未 = amt
            v = v * 倍 * 期數
            if 帳 is None:
                帳 = sp.Integer(0)
            帳 = 帳 + (v if 加 else -v)
            用 += n; 未知 += 未
            上額[動] = v
            步.append(f"{'流入' if 加 else '流出'} {'+' if 加 else '−'}{v}")
    if 帳 is None or not 步:
        return _拒("沒有帳")
    ql = 問.lower()
    if 用 != len(_數們(" ".join(陳) + " " + 問)) - len(_數們(問)) or _數們(問):
        return _拒(f"數字沒吃完 {用}")
    if 未知 > 1:
        return _拒("未知太多")
    if 未事 and 未知 == 1:
        if 終 is None or not re.search(rf"\b{re.escape(未事)}\b", ql):
            return _拒("未知事件缺終態或沒問它")
        解 = sp.solve(sp.Eq(帳, 終), x)
        if len(解) != 1:
            return _拒("未知事件解不出")
        v = Fraction(str(sp.nsimplify(解[0])))
        if v <= 0 or (not 錢 and v.denominator != 1):
            return _拒("未知事件非正")
        return _ok(v, ["短句：一本帳 起點＋流入−流出（其中一筆＝x）＝終態"] + 步 + [f"終態＝{終}", f"所求：那一筆＝{v}"])
    if re.search(r"\b(?:at first|to start|in the beginning|originally|at the beginning|start with|initially)\b", ql):
        if 未知 != 1 or 終 is None or 帳.free_symbols != {x}:
            return _拒("反推缺終態")
        解 = sp.solve(sp.Eq(帳, 終), x)
        if len(解) != 1:
            return _拒("反推解不出")
        v = Fraction(str(sp.nsimplify(解[0])))
        if v <= 0 or (not 錢 and v.denominator != 1):
            return _拒("反推非正")
        return _ok(v, ["短句：一本帳 起點(x)＋流入−流出＝終態"] + 步 + [f"終態＝{終}", f"所求：起點＝{v}"])
    if 終 is not None:
        return _拒("有終態卻問剩")
    if not re.search(r"\b(?:left|now|remain|remaining|remained|end|still|after|altogether|in all|in total)\b", ql):
        return _拒("問句不是剩")
    if 未知:
        return _拒("有未知")
    v = Fraction(str(sp.nsimplify(帳)))
    if v < 0 or (not 錢 and v.denominator != 1):
        return _拒("剩為負或非整數")
    return _ok(v, ["短句：一本帳 起點＋流入−流出"] + 步 + [f"所求：剩＝{v}"])


def _同物(a, b):
    a, b = _頭(a) or a, _頭(b) or b
    if a == b or a.split()[-1] == b.split()[-1] or _單(a.split()[0]) == b.split()[-1]:
        return True
    try:
        A42 = _A46()._A42()
        return bool(A42._同快查(a.split()[-1], b.split()[-1]))      # rose ⊂ flower
    except Exception:
        return False


def _額(t, 帳, 上額, 價, 錢, 物, x):
    """流量文字 → (值, 吃掉數字, 未知數)。"""
    import sympy as sp
    t = t.strip()
    # 帶價的買：3 dolls, each of which cost $1／a pair of earrings that cost $23／5 shirts for $7 each／N X at $P each
    m = re.fullmatch(r"(?i)(\d+|an?) ([a-z]+(?: [a-z]+){0,3}?)(?:,? (?:each of which|which each|that each|each|that|which) (?:costs?|was|were|is) |,? (?:for|at) )(\d+(?:\.\d+)?)(?: each| apiece)?", t)
    if m and 錢:
        n = 1 if m.group(1).lower() in ("a", "an") else int(m.group(1))
        if n > 1 and not re.search(r"(?i)\beach|apiece\b", t):
            return None
        return n * sp.Rational(m.group(3)), (2 if m.group(1)[0].isdigit() else 1), 0
    m = re.fullmatch(r"(?i)(\d+(?:/\d+)?(?:\.\d+)?) times as much(?: money)? as ([A-Z][a-z]+)", t)
    if m and 上額:
        return sp.Rational(m.group(1)) * list(上額.values())[-1], 1, 0
    t = re.sub(r"(?i)\s+(?:to|for|from|at|on|in|into|with|during|while|because|so|buying|to buy)\b.*$", "", t) if not re.match(r"(?i)\d+(?:\.\d+)? on ", t) else t
    m = re.fullmatch(r"(?i)(?:another |an extra |a further )?(\d+(?:\.\d+)?)(?: more)?(?: ([a-z]+(?: [a-z]+){0,3}))?", t)
    if m:
        if 物 and m.group(2) and not 錢 and not _同物(m.group(2), 物) and not re.match(r"(?i)of (?:them|it)", m.group(2)):
            if not re.fullmatch(r"(?:people|person|passengers?|students?|kids?|children|pieces?|cups?|loads?)", m.group(2).split()[0]):
                return None
        n = sp.Rational(m.group(1))
        if 錢 and m.group(2) and 價:
            k = _頭(m.group(2))
            if k in 價:
                return n * sp.Rational(str(價[k])), 1, 0
            return None
        return n, 1, 0
    # $14 on oranges, $25 on apples and $6 on candy
    ps = re.findall(r"(\d+(?:\.\d+)?) on [a-z]+(?: [a-z]+)?", t)
    if ps and re.fullmatch(r"(?:\d+(?:\.\d+)? on [a-z]+(?: [a-z]+)?(?:,? and |, )?)+", t):
        return sum(sp.Rational(p) for p in ps), len(ps), 0
    m = re.fullmatch(r"(?i)(\d+(?:/\d+)?(?:\.\d+)?) times (?:that|that amount|that number|what (?:he|she|they) [a-z]+|as much(?: money)? as (?:he|she|they) [a-z]+)", t)
    if m:
        動 = re.search(r"(?:what|as) (?:\w+ )*?(?:he|she|they) ([a-z]+)$", t)
        base = 上額.get(動.group(1)) if 動 else (list(上額.values())[-1] if 上額 else None)
        if base is None:
            return None
        return sp.Rational(m.group(1)) * base, 1, 0
    m = re.fullmatch(r"(?i)(\d+/\d+|\d+(?:\.\d+)?%) (?:times )?(?:of )?(?:them|it|her [a-z]+|his [a-z]+|the [a-z]+|what (?:was|is) left|the rest|the remaining(?: [a-z]+)?)", t)
    if m and 帳 is not None:
        w = m.group(1)
        f = sp.Rational(w[:-1]) / 100 if w.endswith("%") else sp.Rational(w)
        return f * 帳, 1, 0
    m = re.fullmatch(r"(?i)(\d+/\d+)(?: times)?", t)
    if m and 帳 is not None:                          # She gave half to her daughter（當下的幾分之幾）
        return sp.Rational(m.group(1)) * 帳, 1, 0
    m = re.fullmatch(r"(?i)(\d+(?:/\d+)?) times (?:the amount|what|the number(?: of [a-z]+)?) (?:that )?(?:she|he|they|it) (?:already )?(?:had|has|have)(?: [a-z0-9' ]+)?", t)
    if m and 帳 is not None:                          # adds twice the amount she already had
        return sp.Rational(m.group(1)) * 帳, 1, 0
    if re.fullmatch(r"(?i)(?:the rest|the remaining(?: [a-z]+)?|all of (?:them|it)|everything)", t) and 帳 is not None:
        return 帳, 0, 0
    if 錢 and 價:
        # bought 5 loaves of bread and 4 cartons of orange juice（價另句給）
        W = r"[a-z]+(?: of [a-z]+(?: (?!and\b)[a-z]+)?| (?!and\b)[a-z]+)?"
        items = re.findall(rf"(\d+) ({W})", t)
        if items and re.fullmatch(rf"(?:\d+ {W}(?:,? and |, )?)+", t):
            tot = 0
            for n, w in items:
                k = _頭(w.split(" of ")[-1]) if " of " in w else _頭(w)
                k2 = _頭(w.split(" of ")[0]) if " of " in w else None
                if k in 價:
                    tot += int(n) * sp.Rational(str(價[k])) if False else int(n) * sp.Rational(str(價[k]))
                elif k2 and k2 in 價:
                    tot += int(n) * sp.Rational(str(價[k2]))
                else:
                    return None
            return tot, len(items), 0
    return None


# ─────────────────────────── 族三：總量分配 ───────────────────────────
_人詞 = r"(?:people|persons?|friends?|kids?|children|students?|daughters?|sons?|nephews?|nieces?|guests?|members?|brothers?|sisters?|cousins?|players?|workers?)"


def 總量分配(q):
    """先把同一種東西加總（N U、N 組 × 每組 M U），再依容量／每份／人數分：
    要幾個容器 ⌈T÷C⌉、能做幾個 ⌊T÷C⌋（或每份原料做 K 個 → T×K）、每人幾個 T÷P（要整除）、平均 T÷n。
    （#381 繼承缺口：舊卡族 容器取整、問句每份；舊卡 have(全部, U, add(…)) → div(…, 容量)／ceil）
    手拆（train-2558）：yarn 12＋15＋6＝33 spools；一頂 beret 要 3 spools → ⌊33÷3⌋＝11。
    綁定：所有數字都要吃掉（人數詞只當人數）；加總的每一筆單位要和容量單位同中心詞；每人分要整除。"""
    p = _拆題(q)
    if not p:
        return None
    陳, 問 = p
    文 = 正(" ".join(陳))
    問 = 正(問)
    文 = re.sub(r"(?i)\b(\d+) dozen\b", lambda m: str(int(m.group(1)) * 12), 文)
    用 = 0
    # 容量／產出
    容 = None        # (C, U, 種) 種：容器 (C U per 容器)｜原料 (C U → 1 件)｜產出 (1 U → K 件)
    已 = set()
    m = re.search(r"(?i)\b(?:a|one|each|the) ([a-z]+(?: of [a-z]+| [a-z]+)?) (?:can )?(?:fit|fits|hold|holds|cover|covers|contain|contains|carry|carries) (\d+(?:\.\d+)?) ([a-z]+(?: [a-z]+)?)(?: for (?:one|each|a) [a-z]+(?: of [a-z]+)?)?", 文)
    if m:
        容 = (_F(m.group(2)), _頭(m.group(3)), "容器", _頭(m.group(1).split(" of ")[0]) or m.group(1).split(" of ")[0].lower())
        已.add(m.start(2))
    m2 = re.search(r"(?i)\bcan make (?:a|one) ([a-z]+) (?:from|with|using) (\d+(?:\.\d+)?) ([a-z]+(?: of [a-z]+)?)", 文)
    if m2:
        容 = (_F(m2.group(2)), _頭(m2.group(3).split(" of ")[-1]), "原料", _頭(m2.group(1)))
        已.add(m2.start(2))
    m3 = re.search(r"(?i)\bcan [a-z]+ (\d+) ([a-z]+) (?:using|with|from) (?:one|a|each) ([a-z]+)", 文)
    if m3:
        容 = (_F(m3.group(1)), _頭(m3.group(3)), "產出", _頭(m3.group(2)))
        已.add(m3.start(1))
    # 人數
    人 = None
    mp = re.search(rf"(?i)\b(?:to|among|between) (?:her|his|their|the) (\d+) ([a-z]+) and (\d+) ([a-z]+)\b", 文)
    if mp and re.fullmatch(_人詞, mp.group(2)) and re.fullmatch(_人詞, mp.group(4)):
        人 = int(mp.group(1)) + int(mp.group(3)); 用 += 2; 已 |= {mp.start(1), mp.start(3)}
    mp = re.search(rf"(?-i:[A-Z][a-z]+) (?:with|and) (?:his|her) (\d+) {_人詞}\b", 文)
    if mp:
        人 = int(mp.group(1)) + 1; 用 += 1; 已.add(mp.start(1))
    if 容 is None and 人 is None:
        return _拒("沒有容量或人數")
    if 人 is None:
        for mh in re.finditer(rf"(?i)\b(?:her|his|their) (\d+) {_人詞} (?:use|uses|used|have|has|eat|eats)\b", 文):
            用 += 1; 已.add(mh.start(1))          # her 2 daughters use a total of 6 towels（人數只當主詞）
    U = 容[1] if 容 else None
    if U is None:
        mq = re.search(r"(?i)how many ([a-z]+(?: [a-z]+)?) (?:did|does|do|will|would|can|should)\b", 問)
        U = _頭(mq.group(1)) if mq else None
    # 加總：N 組 × 每組 M U；N U
    T = Fraction(0)
    步 = []
    組 = {}
    for mg in re.finditer(r"(?i)\b(?:has|have|had|ordered|bought|are|were|with) (\d+) ([a-z]+?)s?\b(?=[.,]| and)", 文):
        組[_單(mg.group(2))] = int(mg.group(1))
    for me in re.finditer(r"(?i)\b(?:each|every|per) ([a-z]+) (?:had|has|have|takes? up|holds?|contains?|is|weighs?|of [a-z ]+ takes? up) (\d+(?:\.\d+)?) ([a-z]+(?: [a-z]+)?)", 文):
        g = _單(me.group(1))
        if g in 組 and 組[g]:
            T += 組[g] * _F(me.group(2)); 用 += 2
            步.append(f"{組[g]} {g} × {me.group(2)} {me.group(3)}")
            U = U or _頭(me.group(3))
            mg2 = re.search(rf"(?i)\b(\d+) {re.escape(g)}", 文)
            已 |= {me.start(2)} | ({mg2.start(1)} if mg2 else set())
            組[g] = None
    for mi in re.finditer(r"(?<![\w./])(\d+(?:\.\d+)?) ((?:spools? of |pounds? of |cups? of |bags? of |bottles? of )?[a-z]+(?: (?!(?:in|on|at|for|to|of|and|from|with|by|per|each)\b)[a-z]+)?)", 文):
        if mi.start() in 已:
            continue
        u = _頭(re.sub(r"(?i)^(?:spools?|pounds?|cups?|bags?|bottles?) of ", "", mi.group(2)))
        if U and u and (u == U or u.split()[-1] == U.split()[-1] or (U.split()[-1] in u.split())):
            T +=_F(mi.group(1)); 用 += 1
            步.append(f"{mi.group(1)} {u}")
    if 人 is None and 容:
        mi2 = None
    數 = len(_數們(文))
    if 容:
        用 += 1 if 容[2] != "產出" else 1
    if 用 != 數 or _數們(問):
        return _拒(f"數字沒吃完 {用}≠{數}")
    if T <= 0:
        return _拒("沒有總量")
    ql = 問.lower()
    if 人 and re.search(r"\beach (?:person|one|of them|[a-z]+ or [a-z]+|nephew|niece|friend|kid|child|student)\b", ql):
        v = T / 人
        if v.denominator != 1:
            return _拒("每人不整除")
        return _ok(v, [f"短句：總量＝{'＋'.join(步)}＝{T}", f"人數＝{人}", f"所求：每人＝{T}÷{人}＝{v}"])
    if 容 and 人 is None:
        C, U, 種, 件 = 容
        if 種 == "容器" and re.search(rf"\bhow many {re.escape(件.split()[-1])}s?\b.*\bneed", ql) or \
                (種 == "容器" and re.search(r"\bhow many (?:loads|gallons|boxes|trips|bags|crates|cans|bottles|shelves)\b.*\bneed", ql)):
            import math
            v = Fraction(math.ceil(T / C))
            return _ok(v, [f"短句：總量＝{'＋'.join(步)}＝{T} {U}", f"每{件}裝 {C}", f"所求：⌈{T}÷{C}⌉＝{v}"])
        if 種 == "原料" and re.search(rf"\bhow many {re.escape(件)}s?\b.*\b(?:make|knit|bake|build)\b", ql):
            v = Fraction(int(T // C))
            return _ok(v, [f"短句：原料＝{'＋'.join(步)}＝{T} {U}", f"每個{件}要 {C}", f"所求：⌊{T}÷{C}⌋＝{v}"])
        if 種 == "產出" and re.search(rf"\bhow many {re.escape(件)}s?\b.*\b(?:make|knit|bake|build)\b", ql):
            v = T * C
            return _ok(v, [f"短句：原料＝{'＋'.join(步)}＝{T} {U}", f"每 1 {U} 做 {C} 個{件}", f"所求：{T}×{C}＝{v}"])
    return _拒("問句不合")


# ═══════════════════════════ A1 第四十八任（接著往下寫；【新增】只在原本拒答時試）═══════════════════════════
# 來源：NIM 第四輪 A1 拒答（同概念換說法）＋#381 繼承缺口 單數族。每族＝一個概念句型（英文說法 → 標準動作），
# 綁定：題目數字要全部吃掉、問句點名的東西要對得上前文、答案要合理（正數／該整除就整除），否則拒。
# 開關：環境變數 A1四十八=0 → 本段全關（外池.py 判 --基 "A1四十八=0" --臂 "A1四十八=1"）；--不要A1四十八樣板；--不要A1四十七<族名>。
_我48 = "A1線第四十八任"


def 全關48():
    return "--不要A1四十八樣板" in sys.argv or os.environ.get("A1四十八") == "0"      # 預設開（【新增】只在原本拒答時試）


_序48 = {"half": 2, "halve": 2, "third": 3, "fourth": 4, "quarter": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8,
        "ninth": 9, "tenth": 10, "twelfth": 12}
_月48 = {"january": 31, "february": 28, "march": 31, "april": 30, "may": 31, "june": 30, "july": 31, "august": 31,
        "september": 30, "october": 31, "november": 30, "december": 31}
_週48 = r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)s?"
_不規則48 = {"gave": "give", "broke": "break", "ate": "eat", "took": "take", "sold": "sell", "lost": "lose", "found": "find",
           "threw": "throw", "spent": "spend", "drank": "drink", "made": "make", "got": "get", "read": "read", "saw": "see",
           "bought": "buy", "kept": "keep", "lent": "lend", "won": "win", "paid": "pay", "drew": "draw", "wrote": "write"}


def 正48(q):
    """輕量正規化：數字詞、分數詞（a fifth／two fifths／one-tenth／half → a/b）、percent → %、$、千分位。twice／double 保留原字。"""
    t = q.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\b(Mr|Mrs|Ms|Dr)\. (?=[A-Z])", r"\1 ", t)          # Ms. Delmont 不切句
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    t = re.sub(r"\$\s?(\d)", r"\1", t)
    t = re.sub(r"(?i)\bone and (?:a )?half\b", "1.5", t)
    t = _詞轉數(t)
    t = re.sub(r"(?i)\b(\d+) dozen\b", lambda m: str(int(m.group(1)) * 12), t)
    t = re.sub(r"(?i)\ba dozen\b", "12", t)
    t = re.sub(r"(?i)\b(a|an|one|\d+)[- ](half|halves|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|twelfths?)\b",
               lambda m: f"{1 if m.group(1).lower() in ('a', 'an', 'one') else m.group(1)}/"
                         f"{_序48[m.group(2).lower()[:-1] if m.group(2).lower().endswith('s') else m.group(2).lower()]}", t)
    t = re.sub(r"(?i)\bhalf\b", "1/2", t)
    t = re.sub(r"(?i)(\d+(?:\.\d+)?) ?(?:percent|per cent)\b", r"\1%", t)
    return t


def _幹(w):
    w = w.lower().strip(".,?!'\"")
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if w.endswith(("ches", "shes", "xes", "sses")):
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    return w


def _詞們(s):
    return [_幹(x) for x in re.findall(r"[A-Za-z][A-Za-z\-']*", s)]


def _動幹(w):
    """動詞原形（handed→hand、popped→pop、swapped→swap、gave→give）。"""
    w = w.lower()
    if w in _不規則48:
        return _不規則48[w]
    for suf in ("ed", "es", "s", "ing"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[: -len(suf)]
            break
    if len(w) >= 4 and w[-1] == w[-2] and w[-1] not in "ls":
        w = w[:-1]
    return w


def _數48(s):
    return [_F(x) for x in _數們(s)]


def _問48(t):
    """(陳述句們, 問句)；問句＝最後一句（? 結尾或 How／What／Find… 開頭）；If X, how … → X 放回陳述。"""
    s = [x.strip() for x in re.split(r"(?<=[.?!])\s+(?=[A-Z\d])", t) if x.strip()]
    if len(s) < 2:
        return None
    q = s[-1]
    if not (q.endswith("?") or re.match(r"(?i)(?:how|what|find|calculate|determine|compute)\b", q)):
        return None
    陳 = s[:-1]
    m = re.match(r"(?i)(?:if|given that|assuming) (.+?), ((?:how|what|find|calculate|determine)\b.+)", q)
    if m:
        陳 = 陳 + [m.group(1)]
        q = m.group(2)
    return 陳, q


def _整(v):
    return v > 0 and v.denominator == 1


# ─────────────── 族四：比例分配（a:b；給總量或給一方 → 問一方／差／較大較小）───────────────
_停48 = {"the", "a", "an", "of", "his", "her", "their", "its", "between", "in", "on", "with", "and", "into", "at", "so", "that",
        "for", "by", "to", "while", "during", "when", "if", "there", "is", "are", "was", "were", "share", "split", "divide",
        "shared", "divided", "who", "which", "whose"}


def _兩方48(句, 比位):
    """比例句 → (P, Q) 片語。ratio of P to Q／P and Q … a:b。"""
    m = re.search(r"(?i)\bratio of (?:the )?([a-z][\w\-']*(?: [a-z][\w\-']*)?) to (?:the )?([a-z][\w\-']*(?: [a-z][\w\-']*)?)\b", 句)
    if m:
        q = [w for w in m.group(2).split() if w.lower() not in _停48]
        p = [w for w in m.group(1).split() if w.lower() not in _停48]
        return (" ".join(p), " ".join(q)) if p and q else None
    左 = 句[:比位]
    i = 左.rfind(" and ")
    if i < 0:
        return None
    前 = 左[:i].split()
    後 = 左[i + 5:].split()
    if not 前 or not 後:
        return None
    if 後[0][:1].isupper():
        q = []
        for w in 後:
            if w[:1].isupper():
                q.append(w.strip(",'"))
            else:
                break
    else:
        q = []
        for w in 後:
            if w.lower() in _停48 or w.lower().endswith("ed") or re.match(r"\d", w):
                break
            q.append(w.strip(","))
            if len(q) == 2:
                break
    if 前[-1][:1].isupper():
        p = [前[-1].strip(",")]
    else:
        p = []
        for w in reversed(前):
            if w.lower() in _停48 or w.lower().endswith("ed") or re.match(r"\d", w) or w[:1].isupper():
                break
            p.insert(0, w.strip(","))
            if len(p) == 2:
                break
    if not p or not q:
        return None
    return " ".join(p), " ".join(q)


def 比例分配(q):
    """A:B 比例分東西（#381 繼承缺口＋NIM 比例分配補）。
    手拆（NIM 比例分配補-反物 #0）：360 張，Mia:Zoe＝7:5 → 每份 360÷12＝30；差＝(7−5)×30＝60。
    綁定：恰一個比例、恰一個其他數字（總量或某一方）；總量句不准點名任一方；問句要點名一方／兩方差／較大較小。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳) + " " + 問
    rs = list(re.finditer(r"(?<![\d:./])(\d+):(\d+)(?![\d:])", 全))
    if len(rs) != 1:
        return _拒("比例不是恰一個")
    a, b = _F(rs[0].group(1)), _F(rs[0].group(2))
    比句 = next((s for s in 陳 + [問] if rs[0].group(0) in s), None)
    if 比句 is None:
        return None
    方 = _兩方48(比句, 比句.find(rs[0].group(0)))
    份數 = None
    if 方 is None:
        mp = re.search(r"(?i)\binto (2) (?:sections|pieces|parts|segments|portions|groups|lengths)\b", 比句)
        if not mp:
            return _拒("比例兩方讀不出")
        份數 = 2
    else:
        P, Q = 方
        wp, wq = set(_詞們(P)), set(_詞們(Q))
        kp, kq = wp - wq, wq - wp
        if not kp or not kq:
            return _拒("兩方分不開")
    # 其他數字
    其他 = []
    for m in re.finditer(r"(?<![\w./:])(\d+(?:\.\d+)?)(?![\w/:])", 全):
        if rs[0].start() <= m.start() < rs[0].end():
            continue
        if 份數 and m.group(1) == "2" and re.match(r" (?:sections|pieces|parts|segments|portions|groups|lengths)\b", 全[m.end():]):
            continue
        其他.append(m)
    if len(其他) != 1 or re.search(r"(?i)\btimes\b|%|\d/\d|\btwice\b|\bdouble\b|\bdonat|\bgave\b|\bsold\b|\blost\b", 全):
        return _拒("比例題數字不合")
    m = 其他[0]
    N = _F(m.group(1))
    後詞 = set(_詞們(" ".join(re.split(r"[.?!,;]", 全[m.end():])[0].split()[:3])))
    所在 = next(s for s in 陳 + [問] if m.group(0) in s and 全.find(s) <= m.start() < 全.find(s) + len(s) + 1)
    角 = "總"
    差每 = None
    if 方 and os.environ.get("A1五十九") != "0":
        # A1 第五十九任【改動】（主 agent 急件 讀英文四十-比例分-4：ratio 4:3＋There are 8 more boys than girls → 舊答 6＝把 8 當 boys 那一方）：
        #   「N more/fewer/less X than Y」＝兩方的差 → 每份＝N÷|a−b|；X、Y 要分別對上比例兩方，而且多的那方比例份數也要比較大，對不上 → 拒。A1五十九=0 → 舊路。
        m差 = re.search(rf"(?<![\w.]){re.escape(m.group(1))} (more|fewer|less) ([^.?!,]+?) than ([^.?!,]+)", 所在)
        if m差:
            前, 後 = set(_詞們(m差.group(2))), set(_詞們(m差.group(3)))
            if 前 & kp and 後 & kq and not 前 & kq and not 後 & kp:
                大 = "P" if m差.group(1) == "more" else "Q"
            elif 前 & kq and 後 & kp and not 前 & kp and not 後 & kq:
                大 = "Q" if m差.group(1) == "more" else "P"
            else:
                return _拒("比例差句的兩方對不上")
            if (大 == "P" and a <= b) or (大 == "Q" and b <= a):
                return _拒("差的方向跟比例對不上")
            差每 = N / abs(a - b)
    if 方:
        if 差每 is not None:
            角 = "差"
        elif 後詞 & kp and not 後詞 & kq:
            角 = "P"
        elif 後詞 & kq and not 後詞 & kp:
            角 = "Q"
        else:
            句詞 = set(_詞們(所在)) | {w.lower() for w in re.findall(r"[A-Z][a-z]+", 所在)}
            if 所在 is not 比句 and (句詞 & kp or 句詞 & kq):
                return _拒("總量句點名了一方")
            if not re.search(r"(?i)\b(?:total|in all|altogether|contains?|holds?|there (?:are|were|is)|of)\b", 所在):
                return _拒("總量說法不明")
            物 = [w for w in _詞們(" ".join(全[m.end():].split()[:2])) if w not in _停48]
            if 物 and not re.search(r"(?i)\btotal\b", 所在) and 物[0] not in set(_詞們(比句)) | set(_詞們(問)):
                return _拒("總量的物對不上")
            # A1 第五十五任【改動】（臂0 就錯：ratio of blue pens to red pens … 200 pencils in total → 答 120）：
            # 兩方共用中心詞（blue pens／red pens → pen）＝比例已經點明「這一類」；總量句的物要是這一類（或 total／all 這類虛詞），
            # 換成別類（pencils）就不是同一堆 → 拒。兩方沒有共用中心詞（dogs:cats）照舊，總量可用上位詞（animals）。
            共48 = (wp & wq) - _停48
            if os.environ.get("A1五十五") != "0" and 物 and 共48 and 物[0] not in 共48 and 物[0] not in {"total", "all", "altogether", "them", "item", "thing", "in"}:
                return _拒("總量的物不是比例那一類")
        份 = {"P": a, "Q": b}
        if 角 == "差":
            每 = 差每
        elif 角 == "總":
            每 = N / (a + b)
        else:
            每 = N / 份[角]
        值 = {"P": a * 每, "Q": b * 每}
        qw = set(_詞們(問)) | {w.lower() for w in re.findall(r"[A-Z][a-z]+", 問)}
        qs = 問.lower()
        hp, hq = qw & kp, qw & kq
        步 = [f"短句：{P}:{Q}＝{a}:{b}", f"{'總量' if 角 == '總' else (P if 角 == 'P' else Q)}＝{N}", f"每份＝{每}"]
        if re.search(r"\b(?:more|exceed|exceeds|difference|surpass|larger than|greater than)\b", qs) and hp and hq:
            ip = min(qs.find(w) for w in hp if qs.find(w) >= 0) if any(qs.find(w) >= 0 for w in hp) else 99
            iq = min(qs.find(w) for w in hq if qs.find(w) >= 0) if any(qs.find(w) >= 0 for w in hq) else 99
            v = 值["P"] - 值["Q"] if ip < iq else 值["Q"] - 值["P"]
            if "difference" in qs:
                v = abs(v)
            if v <= 0:
                return _拒("差為負")
            return _ok(v, 步 + [f"所求：差＝{v}"])
        if hp and not hq and 角 != "P":
            return _ok(值["P"], 步 + [f"所求：{P}＝{a}×{每}＝{值['P']}"])
        if hq and not hp and 角 != "Q":
            return _ok(值["Q"], 步 + [f"所求：{Q}＝{b}×{每}＝{值['Q']}"])
        return _拒("比例問句不合")
    # 無名兩段（切成 2 段 a:b）
    if not re.search(r"(?i)\b(?:of|a|an) \d+(?:\.\d+)? ?(?:cm|centimeters?|inch|inches|meters?|feet|foot|yards?|m|mm|km|miles?)\b|\b\d+(?:\.\d+)?[- ](?:cm|centimeter|inch|meter|foot|yard)\b", 比句):
        return _拒("無名兩段 總量不是長度")
    每 = N / (a + b)
    qs = 問.lower()
    if re.search(r"\b(?:larger|longer|bigger|greater)\b", qs):
        v = max(a, b) * 每
    elif re.search(r"\b(?:smaller|shorter)\b", qs):
        v = min(a, b) * 每
    else:
        return _拒("問句不是較大／較小")
    return _ok(v, [f"短句：{N} 分成 {a}:{b}", f"每份＝{每}", f"所求＝{v}"])


# ─────────────── 族五：缺項補足（目標 N − 已有各項）───────────────
def 缺項補足(q):
    """目標 N 個，已有 a 個甲、b 個乙 → 還要 N−a−b 個丙（NIM 缺項補足）。
    手拆（NIM 缺項補足-1 #2）：目標 20；已放 7 紅＋5 藍；綠＝20−7−5＝8。
    綁定：第一句要有 想要／需要／計畫 和恰一個數 N；其餘句只准「已有」動詞（不准 給／吃／賣／用掉）；沒有乘除詞；問句數字只能是 N；問的東西不能剛好是已有的某一項。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    if not re.match(r"(?i)how many\b", 問) or not re.search(r"(?i)\b(?:need|needs|must|should|still|reach|complete|meet|goal|to have|to add)\b", 問):
        return None
    首 = 陳[0]
    if not re.search(r"(?i)\b(?:needs?|wants?|plans?|preparing|aims?|hopes?|goal|target)\b", 首):
        return _拒("首句不是目標")
    nf = _數48(首)
    if len(nf) != 1:
        return _拒("目標句數字不是一個")
    N = nf[0]
    全 = " ".join(陳)
    if re.search(r"(?i)\b(?:each|per|every|times|twice|gave|give|gives|ate|eat|sold|sell|used|lost|broke|spent|took|left|remain\w*)\b|%|\d/\d", 全 + " " + 問):
        return _拒("有乘除或減少")
    項 = []
    for s in 陳[1:]:
        for m in re.finditer(r"(?<![\w./])(\d+(?:\.\d+)?) ([a-z][a-z\-]*(?: (?!and\b|to\b|for\b|in\b|on\b|at\b|so\b|with\b|from\b)[a-z][a-z\-]*)?)", s):
            項.append((_F(m.group(1)), m.group(2)))
        if not re.search(r"(?i)\b(?:has|have|had|already|also|put|picked|gathered|selected|hung|placed|baked|collected|bought|made|added|got|so far|found|packed)\b", s):
            return _拒("已有句動詞不明")
    if len(項) < 2 or len(項) != len(_數48(全)) - 1:
        return _拒("已有項數字不合")
    for x in _數48(問):
        if x != N:
            return _拒("問句多了數字")
    mq = re.match(r"(?i)how many ([a-z][a-z\-]*(?: [a-z][a-z\-]*)?) (?:does|do|did|must|should|will|is|are|can)\b", 問)
    if not mq:
        return _拒("問句讀不出物")
    C = mq.group(1).lower()
    if any(C == x[1].lower() for x in 項):
        return _拒("問的是已有項")
    if any(_幹(x[1].split()[0]) in _單位 or x[1].split()[0].lower() in ("minutes", "hours", "days", "dollars", "cents", "weeks") for x in 項):
        return _拒("已有項是單位（時間／錢）")
    mN = re.search(r"(?<![\w./])\d+(?:\.\d+)? (?:pieces of |kinds of |types of )?([a-z]+)", 首)
    if mN:                                            # 常識：問的東西屬於目標類、某已有項卻不屬於（carrots 不是 fruit）→ 拒
        try:
            import 常識.集合 as _集
        except Exception:
            _集 = None
        if _集 is not None:
            目 = _幹(mN.group(1))
            if _集.屬於(_幹(C.split()[-1]), 目).get("值") == 1 and any(_集.屬於(_幹(x[1].split()[-1]), 目).get("值") == 0 for x in 項):
                return _拒("已有項不屬於目標類（常識）")
    v = N - sum(x[0] for x in 項)
    if v <= 0:
        return _拒("不缺")
    return _ok(v, [f"短句：目標＝{N}", "已有：" + "＋".join(f"{x[0]} {x[1]}" for x in 項), f"所求：{C}＝{N}−{sum(x[0] for x in 項)}＝{v}"])


# ─────────────── 族六：分數加入（總數 N 的 f 是甲；又來 k 個甲 → 甲＝fN＋k）───────────────
def 分數加入(q):
    """手拆（NIM 分數加入-1 #1）：50 個 muffin，1/10 是 blueberry → 5；再加 7 個 blueberry → 12。
    綁定：恰三個數（N、f、k）；k 句的形容詞要和 f 句的屬性同字根；問句也要問同一屬性。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    mf = re.search(r"(?i)\b(\d+/\d+) of (?:the |her |his |their |those |these )?(?:[a-z]+ )?(?:are|is|were|have|has|carry|carries|contain) ([a-z\- ]+)", 全)
    mk = re.search(r"(?i)\b(\d+) (?:more|extra|additional) ([a-z\-]+)", 全)
    if not mf or not mk:
        return None
    數 = _數們(全)
    if len(數) != 3 or _數們(問):
        return _拒("數字不是三個")
    f, k = _F(mf.group(1)), _F(mk.group(1))
    其 = [x for x in 數 if x not in (mf.group(1), mk.group(1))]
    if len(其) != 1 or 全.find(其[0]) > mf.start():
        return _拒("總數位置不合")
    N = _F(其[0])
    屬 = [w for w in _詞們(mf.group(2)) if w not in _停48 and w not in ("them", "it", "one", "on")]
    if not 屬:
        return None

    def 同根(w):
        return any(w[:5] == x[:5] and len(w) >= 3 for x in 屬)
    mq = re.match(r"(?i)how many ([a-z\-]+)\b", 問)
    if not 同根(_幹(mk.group(2))) or not mq or not 同根(_幹(mq.group(1))):
        return _拒("屬性對不上")
    mn = re.match(r" ([a-z]+)\b", 全[mk.end():])
    物們 = {_幹(w) for w in re.findall(r"(?<![\w./])\d+ ((?:[a-z]+ )?[a-z]+)", 全[:mf.start()])[0].split()} if re.findall(r"(?<![\w./])\d+ ((?:[a-z]+ )?[a-z]+)", 全[:mf.start()]) else set()
    物們 |= {_幹(w) for w in mf.group(0).split()[2:4]}
    if mn and mn.group(1).lower() not in _停48 and mn.group(1).lower() not in ("on", "for", "from", "at") and _幹(mn.group(1)) not in 物們:
        return _拒("加入的物對不上")
    if re.search(r"(?i)\b(?:gave|ate|sold|lost|used|broke|took|removed|spent|left|remain)\b", 全 + " " + 問):
        return _拒("有減少")
    v = f * N + k
    if not _整(v):
        return _拒("不整")
    return _ok(v, [f"短句：總數＝{N}；{f} 是 {mf.group(2).strip()} → {f * N}", f"又加 {k}", f"所求：{f * N}＋{k}＝{v}"])


# ─────────────── 族七：百分比補集（調查 N 人 p% 是甲 → 乙＝N(1−p)；p% 是甲、乙有 k → 甲；得 p% 錯 k 題 → 總題數）───────────────
def 百分比補集(q):
    """手拆（NIM 部分補集-1 #0）：250 人，40% 是 men → women＝250×60%＝150。
    （NIM 百分比補集寬）60% female、28 male → 全＝28÷40%＝70；female＝42。（NIM 百分比補集-反物）75% 對、錯 6 → 6÷25%＝24。
    綁定：恰兩個數；問句問的類別要不是甲（補集）或就是甲。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    數 = _數們(全)
    mp = re.search(r"(?<![\w.])(\d+(?:\.\d+)?)%", 全)
    if not mp or len(數) != 2 or _數們(問) or not re.match(r"(?i)how many\b", 問):
        return None
    pct = _F(mp.group(1)) / 100
    if not 0 < pct < 1:
        return None
    k = _F([x for x in 數 if x != mp.group(1)][0]) if len(set(數)) == 2 else None
    if k is None:
        return None
    qs = 問.lower()
    # (c) 考試：得 p%、錯 k 題 → 總題數
    mt = re.search(r"(?i)\b(?:earned|scored|got|achieved|received) (?:a )?\d+(?:\.\d+)?% (?:on|in) (?:a|an|the|his|her) ([a-z ]+?)\.? (?:He|She|They) (?:had|got|answered|missed) (\d+) ([a-z]+ )?(?:incorrect|wrong|incorrectly)\b", 全)
    if mt:
        mq = re.search(r"(?i)\bhow many ([a-z]+) (?:were|are|was) (?:on|in) the\b", 問)
        if not mq:
            return _拒("考試問句不合")
        if mt.group(3) and _幹(mt.group(3).strip()) != _幹(mq.group(1)):
            return _拒("錯的東西對不上")
        v = k / (1 - pct)
        return _ok(v, [f"短句：對 {pct * 100}%、錯 {k}", f"所求：總＝{k}÷{1 - pct}＝{v}"]) if _整(v) else _拒("不整")
    # (b) p% 是甲 and there are k 乙
    mb = re.search(r"(?i)\b\d+(?:\.\d+)?% of the ([a-z]+) (?:are|were|is) ([a-z]+) and there (?:are|were) (\d+) ([a-z]+)(?: [a-z]+)?\b", 全)
    _人們 = {"adult", "man", "men", "woman", "women", "boy", "girl", "male", "female", "child", "children", "kid", "teenager", "senior",
           "student", "member", "teacher", "volunteer", "parent", "player", "worker", "employee", "guest", "freshman", "sophomore", "junior"}
    if mb and mb.group(2).lower() != mb.group(4).lower():
        甲, 乙 = mb.group(2).lower(), mb.group(4).lower()
        if _幹(乙) not in _人們 or _幹(甲) not in _人們:
            return _拒("補集兩類不是人")
        全數 = k / (1 - pct)
        if re.search(rf"\b{甲}\b", qs) and not re.search(rf"\b{乙}\b", qs):
            v = 全數 * pct
        elif re.search(rf"\bhow many {mb.group(1).lower()}\b", qs) or re.search(r"\b(?:in total|total|altogether)\b", qs):
            v = 全數
        else:
            return _拒("問句不合")
        return _ok(v, [f"短句：{甲} {pct * 100}%、{乙}＝{k}", f"全＝{k}÷{1 - pct}＝{全數}", f"所求＝{v}"]) if _整(v) else _拒("不整")
    # (a) 調查 N；p% 是甲；問乙
    mN = re.search(r"(?i)\b(?:asked|polled|surveyed|mailed [a-z ]+ to|sent [a-z ]+ to|interviewed) (\d+) ([a-z]+(?: [a-z]+)?)", 全)
    ma = re.search(r"(?i)\b\d+(?:\.\d+)?% of (?:the )?([a-z]+)(?: who [a-z]+)? (?:were|are|reported|said|preferred|chose|answered|have|had|owned) ([a-z\- ]+)", 全)
    if mN and ma and _F(mN.group(1)) == k:
        甲詞 = set(_詞們(ma.group(2))) - _停48 - {"they", "having", "a", "that", "preferred", "said", "reported", "prefer", "chose", "choose",
                                                "answered", "answer", "owned", "own", "say", "report", "like", "liked"}
        問詞 = set(_詞們(問))
        if 甲詞 & 問詞:
            return _拒("問的是甲本身（不收）")
        if not re.search(r"(?i)\b(?:were|are|reported|said|preferred|prefer|prefers|chose|choose|like|likes|had|have|did)\b", 問):
            return _拒("問句不合")
        v = k * (1 - pct)
        return _ok(v, [f"短句：全＝{k}；{pct * 100}% 是 {ma.group(2).strip()}", f"所求：其餘＝{k}×{1 - pct}＝{v}"]) if _整(v) else _拒("不整")
    return _拒("百分比補集句型不合")


# ─────────────── 族八：留下再平分（N − 留下 k，再平分給 m）───────────────
def 留下平分(q):
    """手拆（NIM 留下平分-1 #0）：84 個，自己留 12 → 72；平分給 6 個表親 → 12。
    綁定：恰三個數 N、k、m 依序出現；平分句要說 remaining／rest／leftover；問句要有 each；要整除。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    m = re.search(r"(?i)\b(\d+) ([a-z][a-z ]*?)\b[^.]*\. [^.]*?\b(?:set aside|gave|reserved|kept|saved|took out|put aside|ate|used) (\d+)\b[^.]*?\b(?:divided|split|distributed|shared|divides|splits|distributes|shares|sorted) the (?:remaining|rest|leftover|remainder)(?: [a-z]+)?(?: ones)? (?:equally|evenly) (?:among|between|into) (?:his |her |their |the )?(\d+) ([a-z ]+?)$", 全.rstrip("."))
    if not m:
        return None
    if len(_數們(全)) != 3 or _數們(問) or not re.search(r"(?i)\beach\b", 問):
        return _拒("數字或問句不合")
    N, k, n = _F(m.group(1)), _F(m.group(3)), _F(m.group(4))
    v = (N - k) / n
    if not _整(v):
        return _拒("不整除")
    return _ok(v, [f"短句：{N}−{k}＝{N - k}", f"平分給 {n}", f"所求：{N - k}÷{n}＝{v}"])


# ─────────────── 族九：每期日量（每天 r 個 × 某月天數；每週固定幾天 × N 週）───────────────
def 每期日量(q):
    """手拆（NIM 每期模擬-反物 #0）：每天 7 盤 × June 30 天＝210。（NIM 量綱鏈-反時點）每天 3 張，每週一二 → 3×2×6 週＝36。
    綁定：恰一個率句（N X every day／daily／a day／each morning…）；問句 in <月>（可給 assuming D days）或 in N weeks＋每週列出的星期幾。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    率s = re.findall(r"(?i)\b(\d+(?:\.\d+)?) ([a-z]+(?: of [a-z]+)?(?: [a-z]+)?) (?:every day|each day|daily|a day|per day|each evening|every evening|each morning|every morning|each night|every night)\b", 全)
    if len(率s) != 1 or len(_數們(全)) != 1:
        return None
    r = _F(率s[0][0])
    mq0 = re.match(r"(?i)how many ([a-z]+)\b", 問)
    if not mq0:
        return None
    if _幹(mq0.group(1)) not in set(_詞們(率s[0][1])):
        return _拒("問的物和率的物對不上")
    mm = re.search(r"(?i)\b(?:in|during|for) (?:the month of )?(" + "|".join(_月48) + r")\b(?:,? assuming (\d+) days)?", 問)
    if mm and len(re.findall(r"(?i)\b(?:" + "|".join(_月48) + r")\b", 問)) == 1:
        d = _F(mm.group(2)) if mm.group(2) else _F(_月48[mm.group(1).lower()])
        if _數們(問) and not mm.group(2):
            return _拒("問句多數字")
        if mm.group(1).lower() == "february" and not mm.group(2) and re.search(r"(?i)\bleap\b", t):
            return _拒("閏年")
        v = r * d
        return _ok(v, [f"短句：每天 {r}", f"{mm.group(1)} {d} 天", f"所求：{r}×{d}＝{v}"])
    mw = re.search(r"(?i)\bin (\d+) weeks?\b", 問)
    天 = re.findall(rf"\b{_週48}\b", 全)
    if mw and len(_數們(問)) == 1 and 天 and re.search(rf"(?i)\bevery {_週48}(?:,? (?:and )?{_週48})*\b", 全):
        n = len(set(x.rstrip("s") for x in 天))
        w = _F(mw.group(1))
        v = r * n * w
        return _ok(v, [f"短句：每天 {r}", f"每週 {n} 天", f"所求：{r}×{n}×{w}＝{v}"])
    return _拒("每期日量 問句不合")


# ─────────────── 族十：時數單價（每天 h 小時 × d 天 × 每小時 r；單率多段 r × (h1＋h2＋…)）───────────────
def 時數單價(q):
    """手拆（NIM 租時日價-1 #0）：每天 5 小時 × 6 天＝30 小時；每小時 12 → 360。
    （NIM 單率多段-1 #0）每小時 15；週三 3、週六 4、週日 6 → 15×13＝195。
    綁定：數字全吃；每小時價只能一個；問句問總額（total／pay／spend／earn／make／receive）。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if not re.search(r"(?i)\b(?:total|pay|pays|spend|spends|earn|earnings|make|receive|cost|altogether|in all)\b", 問) or _數們(問):
        return None
    mr = list(re.finditer(r"(?i)\b(\d+(?:\.\d+)?) (?:per hour|an hour|a hour|every hour|each hour|for each hour|for every hour)\b|\b(?:each|every) hour(?: of [a-z ]+?)? costs (\d+(?:\.\d+)?)\b|\b(\d+(?:\.\d+)?) for (?:each|every) hour\b|\bmakes (\d+(?:\.\d+)?) every hour\b", 全))
    if len(mr) != 1:
        return None
    r = _F(next(g for g in mr[0].groups() if g))
    數 = _數48(全)
    if re.search(rf"\b{_週48}\b", 問):
        return _拒("問句限定了某幾天")
    名們 = {w for w in re.findall(r"\b[A-Z][a-z]+\b", 全) if not re.fullmatch(_週48, w) and w not in ("He", "She", "They", "Last", "Each", "Every", "The", "Her", "His", "On", "In", "It")}
    if len({w.replace("'s", "") for w in 名們}) > 1:
        return _拒("不只一個人")
    mh = re.search(r"(?i)\b(\d+(?:\.\d+)?) hours? (?:each day|a day|daily|per day|every day) (?:for|over) (\d+) days\b", 全)
    if mh and len(數) == 3:
        h, d = _F(mh.group(1)), _F(mh.group(2))
        v = h * d * r
        return _ok(v, [f"短句：{h} 小時/天 × {d} 天＝{h * d} 小時", f"每小時 {r}", f"所求：{h * d}×{r}＝{v}"])
    段 = re.findall(rf"(?i)\b(\d+(?:\.\d+)?)(?: hours?)?(?: [a-z]+ing(?: [a-z]+)?)? on ({_週48})\b", 全)
    if len(段) >= 2 and len(數) == len(段) + 1 and len({x[1] for x in 段}) == len(段):
        s = sum(_F(x[0]) for x in 段)
        v = r * s
        return _ok(v, [f"短句：每小時 {r}", "時數：" + "＋".join(x[0] for x in 段) + f"＝{s}", f"所求：{r}×{s}＝{v}"])
    return _拒("時數單價 句型不合")


# ─────────────── 族十一：工時件數（每天 h 小時；t 小時做 k 件 → d 天做 h÷t×k×d 件）───────────────
def 工時件數(q):
    """手拆（NIM 工時件數-1 #0）：每班 8 小時；4 小時做 1 批 → 每天 2 批；6 天 12 批。
    綁定：恰四個數；每天時數句、每件時數句各一；問句 in d days；要整除。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    md = re.search(r"(?i)\b(\d+)-hour shifts?\b|\b(\d+(?:\.\d+)?) hours (?:at [a-z ]+? )?(?:each day|a day|daily|per day|every day)\b", 全)
    mt = re.search(r"(?i)\b(?:needs|takes|requires|need|take)(?: him| her| them)? (\d+(?:\.\d+)?) hours? to [a-z]+ (\d+|a|an|one) ([a-z\- ]+?)\.?$|\bIt takes (?:him|her|them) (\d+(?:\.\d+)?) hours? to [a-z]+ (\d+|a|an|one) ([a-z\- ]+?)\.?$", 全)
    if not md or not mt:
        mt = None
        for s in 陳:
            mt = re.search(r"(?i)\b(?:needs|takes|requires)(?: him| her| them)? (\d+(?:\.\d+)?) hours? to [a-z]+ (\d+|a|an|one) ([a-z\- ]+?)\.?$|\bIt takes (?:him|her|them) (\d+(?:\.\d+)?) hours? to [a-z]+ (\d+|a|an|one) ([a-z\- ]+?)\.?$", s)
            if mt:
                break
        if not md or not mt:
            return None
    h = _F(md.group(1) or md.group(2))
    g = mt.groups()
    tt = _F(g[0] or g[3])
    kk = g[1] or g[4]
    k = _F(1) if kk.lower() in ("a", "an", "one") else _F(kk)
    物 = (g[2] or g[5]).strip()
    mq = re.search(r"(?i)\bhow many ([a-z\- ]+?) (?:can|could|will|would|does|do|did)\b.*\bin (\d+) days\b", 問)
    if not mq:
        return _拒("問句不合")
    if _幹(mq.group(1).split()[-1]) not in (_幹(物.split()[-1]), _幹(物.split()[0])):
        return _拒("問的物對不上")
    if len(_數們(全)) != (3 if kk.lower() not in ("a", "an", "one") else 2):
        return _拒("數字不合")
    d = _F(mq.group(2))
    v = h / tt * k * d
    if not _整(v):
        return _拒("不整")
    return _ok(v, [f"短句：每天 {h} 小時", f"{tt} 小時做 {k} 個 → 每天 {h / tt * k}", f"所求：×{d} 天＝{v}"])


# ─────────────── 族十二：包內分數補集（n 包 × 每包 m，其中 f 是甲 → 非甲）───────────────
def 包內分數(q):
    """手拆（NIM 包內分數-反補 #0）：8 包 × 45＝360；2/5 亮面 → 非亮面＝360×3/5＝216。
    綁定：恰三個數；問句的形容詞跟甲不同（或 non-甲／not 甲）→ 補集；跟甲同 → 甲。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    m = re.search(r"(?i)\b(\d+) ([a-z]+) of ([a-z]+)\.? (?:Each|every) ([a-z]+) (?:contains|holds|has|have) (\d+) ([a-z]+), and (\d+/\d+) of (?:them|those [a-z]+|the [a-z]+) (?:are|is) ([a-z\-]+)\b", 全)
    if not m or len(_數們(全)) != 3 or _數們(問):
        return None
    if _幹(m.group(2)) != _幹(m.group(4)):
        return _拒("包名對不上")
    n, k, f = _F(m.group(1)), _F(m.group(5)), _F(m.group(7))
    甲 = m.group(8).lower()
    qs = 問.lower()
    mq = re.match(r"how many ((?:non-)?[a-z\-]+)(?: ([a-z]+))?\b", qs)
    if not mq:
        return None
    if re.search(rf"\b(?:non-{甲}|not {甲})\b", qs):
        補 = True
    elif re.search(rf"\b{甲}\b", qs):
        補 = False
    elif mq.group(2) and _幹(mq.group(2)) == _幹(m.group(6)) and mq.group(1) not in ("more", "of", "total"):
        補 = True
    else:
        return _拒("問句不合")
    全數 = n * k
    v = 全數 * (1 - f) if 補 else 全數 * f
    if not _整(v):
        return _拒("不整")
    return _ok(v, [f"短句：{n}×{k}＝{全數}", f"{f} 是 {甲}", f"所求：{'非' if 補 else ''}{甲}＝{v}"])


# ─────────────── 族十三：部分免費（n 次 × 單價 p，其中 k 次免費 → (n−k)p）───────────────
def 部分免費(q):
    """手拆（NIM 部分免費寬-1 #0）：20 堂 × 12，其中 4 堂免費 → 16×12＝192。綁定：恰三個數；問總付款。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    m = re.search(r"(?i)\b(\d+) ([a-z]+(?: [a-z]+)?) (?:costing|at|for|priced at) (\d+(?:\.\d+)?) (?:apiece|each|per [a-z]+|a [a-z]+|an [a-z]+)\b,? (?:but|with|and) (\d+) (of them |of those |[a-z]+ )?(?:are |is |were )?(?:included at no cost|free|provided free of charge|free of charge|at no charge|complimentary|offered free)\b", 全)
    if not m or len(_數們(全)) != 3 or _數們(問):
        return None
    if m.group(5) and not m.group(5).startswith("of ") and _幹(m.group(5).strip()) != _幹(m.group(2).split()[-1]):
        return _拒("免費的東西對不上")
    if not re.search(r"(?i)\b(?:total|pay|pays|cost|spend|owe)\b", 問):
        return _拒("問句不合")
    n, pr, k = _F(m.group(1)), _F(m.group(3)), _F(m.group(4))
    if k >= n:
        return None
    v = (n - k) * pr
    return _ok(v, [f"短句：{n} 次，其中 {k} 次免費 → 付 {n - k} 次", f"單價 {pr}", f"所求：{n - k}×{pr}＝{v}"])


# ─────────────── 族十四：同率比例（h 小時賺 a → 賺 b 要幾小時）───────────────
def 同率比例(q):
    """手拆（NIM 同率比例-2 #0）：6 小時 84 → 每小時 14；126÷14＝9 小時。綁定：恰三個數；錢句有 hours；問 how many hours … earn／make／collect／reach b。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if "$" not in q or len(_數們(全)) != 2 or len(_數們(問)) != 1:
        return None
    mh = re.search(r"(?i)\b(\d+(?:\.\d+)?) hours\b", 全)
    if not mh:
        return None
    a = [x for x in _數們(全) if x != mh.group(1)]
    if len(a) != 1:
        return None
    a = _F(a[0])
    mq = re.search(r"(?i)\bhow many hours\b.*\b(?:earn|make|collect|reach|get)\b(?: [a-z]+)*? (\d+(?:\.\d+)?)\b", 問)
    if not mq or not re.search(r"(?i)\b(?:same rate|that rate|that same rate|at the same|same pay)\b", t):
        return _拒("問句或同率不合")
    b = _F(mq.group(1))
    h = _F(mh.group(1))
    v = b * h / a
    return _ok(v, [f"短句：{h} 小時賺 {a} → 每小時 {a / h}", f"所求：{b}÷{a / h}＝{v}"])


# ─────────────── 族十五：注到分數（容量 C，每分鐘 r → 到 f 滿要幾分鐘）───────────────
def 注到分數(q):
    """手拆（NIM 填到分數-2 #0）：800 L，每分鐘 40 → 半滿 400÷40＝10 分。綁定：恰兩數（問句可有分數 f）。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    mc = re.search(r"(?i)\b(?:hold|holds|stores|store|can hold|capacity of|total volume of|volume of|has room for) (\d+(?:\.\d+)?) (liters|gallons)\b", 全)
    mr = re.search(r"(?i)\b(\d+(?:\.\d+)?) (liters|gallons) (?:every|per|each|a|an) (minute|hour)\b", 全)
    if not mc or not mr or len(_數們(全)) != 2 or mc.group(2) != mr.group(2):
        return None
    mf = re.search(r"(?i)\b(\d+/\d+) (?:full|of (?:its|the) (?:capacity|maximum|max)|of capacity)\b", 問)
    if not mf or len(_數們(問)) != 1:
        return _拒("問句不合")
    if re.search(r"(?i)\bhours?\b", 問) and mr.group(3).lower() == "minute" or re.search(r"(?i)\bminutes?\b", 問) and mr.group(3).lower() == "hour":
        return _拒("單位要換")
    C, r, f = _F(mc.group(1)), _F(mr.group(1)), _F(mf.group(1))
    v = C * f / r
    return _ok(v, [f"短句：容量 {C}、每{mr.group(3)} {r}", f"目標 {f} → {C * f}", f"所求：{C * f}÷{r}＝{v}"])


# ─────────────── 族十六：分鐘換小時（D 單位 in T 分 → 每小時；n 件 × 每件 m 分 → 小時）───────────────
def 分鐘換小時(q):
    """手拆（NIM 求速率換單位-2 #0）：15 miles／45 分 → 15÷(45/60)＝20 mph。（NIM 件數乘長換單位-1 #0）6 集 × 50 分＝300 分＝5 小時。
    綁定：恰兩數；速率題問句要 in <同單位> per hour；件數題 each／every 在兩數之間、問 how many hours。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if len(_數們(全)) != 2 or _數們(問):
        return None
    ms = re.search(r"(?i)\b(\d+(?:\.\d+)?) ([a-z]+(?: [a-z]+)?) in (\d+) minutes\b", 全)
    mq = re.search(r"(?i)\b(?:speed|velocity|pace|rate)\b.*\bin ([a-z]+(?: [a-z]+)?) per hour\b", 問)
    if ms and mq:
        if _幹(ms.group(2).split()[-1]) != _幹(mq.group(1).split()[-1]):
            return _拒("單位對不上")
        D, T = _F(ms.group(1)), _F(ms.group(3))
        v = D * 60 / T
        return _ok(v, [f"短句：{D} {ms.group(2)} 用 {T} 分", f"所求：{D}÷({T}/60)＝{v}"])
    mn = re.search(r"(?i)\b(\d+) ([a-z]+(?: [a-z]+)?)\b(.*?)\b(\d+) minutes(?: long)?\b", 全)
    if mn and re.search(r"(?i)\bhow many hours\b", 問) and re.search(r"(?i)\b(?:each|every)\b", mn.group(3)) and \
            not re.search(r"(?i)\b(?:break|pause|intermission|rest)s?\b(?! )", 全 + 問.replace("without pausing", "").replace("no intermissions", "").replace("without stopping", "")):
        n, m = _F(mn.group(1)), _F(mn.group(4))
        中 = mn.group(3)
        物 = _幹(mn.group(2).split()[-1])
        me = re.search(r"(?i)\b(?:each|every) ([a-z]+)\b", 中)
        if me and me.group(1).lower() not in ("lasting", "running", "is", "runs", "lasts") and _幹(me.group(1)) != 物:
            return _拒("每件的物對不上")
        v = n * m / 60
        return _ok(v, [f"短句：{n} 個 × {m} 分＝{n * m} 分", f"所求：÷60＝{v} 小時"])
    return _拒("分鐘換小時 句型不合")


# ─────────────── 族十七：分數預算（收入 M，f 用在甲 → 問甲）───────────────
def 分數預算(q):
    """手拆（NIM 分數預算其餘-3 #0）：月收 3000；1/3 住、1/6 食、其餘存 → 住＝1000。綁定：收入一個數；每項 f of … for／on／to 甲；問句點名恰一項。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if not re.search(r"(?i)\b(?:income|earns|earnings|stipend|allowance|salary|paycheck)\b", 全):
        return None
    項 = re.findall(r"(?i)\b(\d+/\d+) (?:of [^,.]*? )?(?:for|on|to|toward|towards|into) ((?:his |her |their |the )?[a-z]+(?: [a-z]+)?)(?=,|\.| and\b|$)", 全)
    if len(項) < 2:
        return None
    錢 = [x for x in _數們(全) if "/" not in x]
    if len(錢) != 1 or len(_數們(全)) != len(項) + 1 or _數們(問):
        return _拒("數字不合")
    M = _F(錢[0])
    qw = set(_詞們(問))
    中 = [(f, x) for f, x in 項 if (set(_詞們(x)) - _停48) & qw]
    if len(中) != 1:
        return _拒("問句點名不是恰一項")
    f, x = 中[0]
    if sum(_F(a) for a, _ in 項) >= 1:
        return _拒("分數超過 1")
    v = _F(f) * M
    return _ok(v, [f"短句：收入 {M}", f"{x}＝{f}", f"所求：{f}×{M}＝{v}"])


# ─────────────── 族十八：每日倍增（第一天 a，每天是前一天 k 倍，n 天合計）───────────────
def 每日倍增(q):
    """手拆（NIM 每日倍增-1 #1）：4、16、64 → 84。綁定：恰三個數（a、k、n）；k 倍句要 the day before；問 total／in total。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    ma = re.search(r"(?i)\b(?:on (?:the )?first day|on day one|on day 1)\b,? [^.]*?\b(\d+) ([a-z]+)", 全)
    mk = re.search(r"(?i)\beach day,? [^.]*?\b(\d+) times as many(?: [a-z]+)? as [^.]*\bthe day before\b", 全)
    mn = re.search(r"(?i)\bfor (\d+) days\b", 全 + " " + 問)
    if not ma or not mk or not mn or len(_數們(全 + " " + 問)) != 3:
        return None
    if not re.search(r"(?i)\b(?:in total|total|altogether|in all)\b", 問):
        return _拒("問句不合")
    a, k, n = _F(ma.group(1)), _F(mk.group(1)), int(mn.group(1))
    if n > 30:
        return None
    項 = [a * k ** i for i in range(n)]
    v = sum(項)
    return _ok(v, [f"短句：第 1 天 {a}，每天 ×{k}", "＋".join(str(x) for x in 項), f"所求＝{v}"])


# ─────────────── 族十九：兩段求後段（先 a 個，之後又一些，合計 T → 後段 T−a）───────────────
def 兩段求後段(q):
    """手拆（NIM 時序帳收窄-反4 #1）：午前 12 個，之後又烤一些；收店共 25 → 之後＝13。
    綁定：首句恰一數 a，and 後半句沒有數字且有 some／more／continued；次句恰一數 T；問句點名後半句的時段詞。"""
    t = 正48(q)
    p = _問48(t)
    if not p or len(p[0]) != 2:
        return None
    陳, 問 = p
    s1, s2 = 陳
    if len(_數們(s1)) != 1 or len(_數們(s2)) != 1 or _數們(問) or not re.match(r"(?i)how many\b", 問):
        return None
    i = s1.find(" and ")
    if i < 0:
        return None
    左, 右 = s1[:i], s1[i + 5:]
    if _數們(右) or not _數們(左) or not re.search(r"(?i)\b(?:some|several|more|additional|continued|a few)\b", 右):
        return None
    if re.search(r"(?i)\b(?:gave|ate|sold|lost|used|broke|spent|took|left|remain|away)\b", t):
        return _拒("有減少")
    if not re.search(r"(?i)\b(?:ended up with|total|for the entire|finished|in all|altogether|by the end|showed|by sunset|by closing)\b", s2):
        return _拒("次句不是合計")
    右詞 = set(_詞們(右)) - set(_詞們(左)) - _停48 - {"some", "several", "more", "additional", "continued", "few", "ones", "later"}
    if not 右詞 & set(_詞們(問)):
        return _拒("問句沒點名後段")
    a, T = _F(_數們(左)[0]), _F(_數們(s2)[0])
    物 = re.search(r"(?<![\w.])\d+ ([a-z]+)", 左)
    mq = re.match(r"(?i)how many ([a-z]+)", 問)
    if not 物 or not mq or _幹(物.group(1)) != _幹(mq.group(1)):
        return _拒("物對不上")
    v = T - a
    if v <= 0:
        return _拒("不合")
    return _ok(v, [f"短句：前段 {a}", f"合計 {T}", f"所求：後段＝{T}−{a}＝{v}"])


# ─────────────── 族二十：兩事件差（V1 了 a 個、V2 了 b 個 → 多 V2 幾個）───────────────
def 兩事件差(q):
    """手拆（NIM 時序帳收窄-反1 #1）：弄斷 6、給妹妹 28 → 給的比斷的多 22。綁定：問句 than 前後各點名一個動作，動詞原形對上。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    m = re.search(r"(?i)\b(?:He|She|They) ([a-z]+)(?: away| out)? (\d+)(?: [a-z]+)?(?: of them)?\b[^.]*? and ([a-z]+)(?: away| out)? (\d+)\b", 全)
    if not m:
        return None
    mq = re.match(r"(?i)how many more(?: [a-z]+)? did (?:he|she|they) ([a-z]+)\b(.*)\bthan\b(.*)$", 問)
    if not mq:
        return None
    v1, a, v2, b = _動幹(m.group(1)), _F(m.group(2)), _動幹(m.group(3)), _F(m.group(4))
    前 = _動幹(mq.group(1))
    後們 = {_動幹(w) for w in re.findall(r"[a-z]+", mq.group(3).lower())}
    if len(_數們(全)) != 3 or _數們(問) or not re.match(r"(?i)[A-Z][a-z]+ (?:had|has|kept|owned|bought) \d+", 全):
        return _拒("數字不合")
    if 前 == v2 and v1 in 後們:
        v = b - a
    elif 前 == v1 and v2 in 後們:
        v = a - b
    else:
        return _拒("動作對不上")
    if v <= 0:
        return _拒("差非正")
    return _ok(v, [f"短句：{m.group(1)} {a}、{m.group(3)} {b}", f"所求：差＝{v}"])


# ─────────────── 族二十一：反推起點（未知起點 x，經過 拿走 f／k、加 k … 剩 R → 解 x）───────────────
_減48 = (r"gave|give|gives|donated|donates|handed|hands|paid|pays|spent|spends|sold|sells|lost|loses|drops|dropped|misplaced|"
        r"ate|eats|took|takes|grabbed|grabs|picked up|picks up|removed|removes|peeled off|melted|cleared|drank|drinks|threw|used|uses|"
        r"bought|buys|claimed|claims|withdrew|gave away")
_加48 = r"added|adding|adds|received|receives|found|finds|earned|earns|got|gets|fell"


def _帳鏈48(陳, 起=None):
    """單帳逐步：起點 x（或已知 起）；回 (x, cur, 終, 步, 吃, 數總) 或 str（拒因）。共用：反推起點／前推剩餘。"""
    import sympy as sp
    x = sp.Symbol("x", positive=True)
    cur = x if 起 is None else 起
    終 = None
    步 = []
    上 = None
    陳 = [re.sub(rf"(?i)\b({_減48}|{_加48}) (?:one|an?) (?=[a-z]+ (?:to|for|from|with|away|back)\b|[a-z]+$|[a-z]+,)", r"\1 1 ", s) for s in 陳]
    for s in 陳:
        if re.search(rf"(?i)\b(?:{_減48}|{_加48})\b (?:away |off |out |up )?(?:some|several|a few|a number|part|a portion|more)\b", s):
            return ("中途有未知量（some）")
    數總 = len(_數們(" ".join(陳)))
    吃 = 0
    子們 = []
    for s in 陳:
        for c in re.split(r"(?i),? (?:and )?then (?!\d+(?:\.\d+)? (?:extra|more|additional)\b)|; |, and (?=(?:he|she|they|[A-Z][a-z]+) )|\. ", s.rstrip(".")):
            if c.strip():
                子們.append(c.strip())
    for c in 子們:
        cl = c.lower()
        nums = _數們(c)
        # 終態：has/had k left／remaining；the last k；the k … that were left／remained／still in
        mfin = re.search(r"(?i)\b(?:has|had|have|having|ended up with|was left with|were left with|is left with)\b(?: only)? (\d+(?:\.\d+)?)\b(?: [a-z]+)* ?(?:left|remaining|left over|remain)\b|\b(\d+(?:\.\d+)?)(?: [a-z]+)? (?:left|remaining)\b$", c)
        mlast = re.search(rf"(?i)\b(?:{_減48})\b.*?\bthe (?:last |final )?(\d+)(?: [a-z]+)*? (?:that (?:were|was) left|that remained|left|remaining|still in [a-z ]+)\b|\b(?:{_減48})\b.*?\bthe last (\d+)\b", c)
        mlast1 = re.search(rf"(?i)\b(?:{_減48})\b (?:up |down )?the last ([a-z]+)\b(?! \d)", c)
        if mlast1 and not nums and not mlast1.group(1).lower().endswith("s"):
            if 終 is not None:
                return ("終態不只一個")
            終 = sp.Eq(cur, 1)                         # drank the last cup → 最後剩 1
            步.append(f"拿走最後 1 → {cur}＝1")
            continue
        m除 = re.search(rf"(?i)\b(\d+(?:\.\d+)?) of (?:the|her|his|their) [a-z]+ and (?:{_減48}|removes|removed|deletes|deleted) them\b", c)
        if m除 and len(nums) == 1:
            cur = cur - _F(m除.group(1))
            吃 += 1
            步.append(f"拿掉 {m除.group(1)} → {sp.simplify(cur)}")
            continue
        if mlast:
            k = _F(mlast.group(1) or mlast.group(2))
            if 終 is not None or len(nums) != 1:
                return ("終態不只一個")
            終 = sp.Eq(cur, k)
            步.append(f"拿走最後 {k} → {cur}＝{k}")
            吃 += 1
            continue
        if mfin and not re.search(rf"(?i)\b(?:{_減48}|{_加48})\b", c):
            k = _F(mfin.group(1) or mfin.group(2))
            if 終 is not None or len(nums) != 1:
                return ("終態不只一個")
            終 = sp.Eq(cur, k)
            步.append(f"剩 {k} → {cur}＝{k}")
            吃 += 1
            continue
        mpv = re.match(r"(?i)^(?:after that,? |then,? |the next day,? |later,? )?(?:(\d+/\d+)|(\d+(?:\.\d+)?)%) of (?:the |her |his |their |its )?(?:[a-z]+ ){0,4}?(?:were |was |got |had )?(wilted|exploded|erupted|died|broke|melted|spoiled|rotted|escaped|wandered off|flew away|ran away|disappeared)\b(.*)$", c)
        if mpv:                                       # 被動完蛋：1/3 of the flowers in the vase were wilted／40% of the remaining exploded
            if _數們(mpv.group(4)):
                return (f"讀不懂：{c}")
            f = _F(mpv.group(1)) if mpv.group(1) else _F(mpv.group(2)) / 100
            cur = cur * (1 - f)
            吃 += 1
            上 = None
            步.append(f"{mpv.group(3)} {f} → {sp.simplify(cur)}")
            continue
        mv = re.search(rf"(?i)\b({_減48}|{_加48})\b(.*)$", c)
        if not mv:
            if nums:
                return (f"讀不懂：{c}")
            continue
        動 = mv.group(1).lower()
        rest = mv.group(2)
        減 = re.fullmatch(_減48, 動, flags=re.I) is not None
        if 減 and re.search(r"(?i)\b(?:bought|buys|paid|pays|spent|spends)\b", 動) and re.search(r"\d+/\d+|%", rest):
            return ("買東西用分數")
        if 動 in ("bought", "buys") and not re.search(r"(?i)\bfor \d", rest):
            減 = False                                    # 買進東西（bought 5 new cards）＝加；花錢（bought X for 11）＝減
        of餘 = re.search(r"(?i)^(?:of (?:the )?[a-z ]*?(?:still with (?:her|him|them)|she kept|he kept|remaining|left|that remained|she had left|he had left|she still had|he still had)),", c)
        mf = re.match(r"(?i)\s*(?:away |off |up )?(?:(?:of )?(?:it|them|the [a-z]+|her [a-z]+|his [a-z]+|their [a-z]+|its [a-z]+) )?(?:(\d+/\d+)|(\d+(?:\.\d+)?)%)(?: of)?\b(?! that\b| as\b)(.*)$", rest)
        if mf:
            f = _F(mf.group(1)) if mf.group(1) else _F(mf.group(2)) / 100
            吃 += 1
            新 = cur * (1 - f) if 減 else cur * (1 + f)
            尾 = mf.group(3)
            mx = re.search(r"(?i)\b(?:plus|and then|and|along with|with)\b (\d+(?:\.\d+)?) (?:extra|additional|more)\b|\b(\d+(?:\.\d+)?) (?:more )?besides\b|\band (\d+(?:\.\d+)?) more\b", 尾)
            if mx:
                k = _F(next(g for g in mx.groups() if g))
                新 = 新 - k if 減 else 新 + k
                吃 += 1
            elif _數們(尾):
                return (f"分數步多數字：{c}")
            步.append(f"{動} {f}{'' if not mx else ' 再 ' + str(k)} → {sp.simplify(新)}")
            上 = None
            cur = 新
            continue
        mtw = re.match(r"(?i)\s*(twice|double|triple|(\d+) times) the (?:amount|number)(?: of [a-z]+)? (?:she|he|they|it) (?:already )?(?:had|has|have)\b(.*)$", rest)
        if mtw and not _數們(mtw.group(3)):                # adds twice the amount she already had → cur＋2cur
            K = {"twice": 2, "double": 2, "triple": 3}.get(mtw.group(1).lower()) or _F(mtw.group(2))
            if mtw.group(2):
                吃 += 1
            cur = cur - K * cur if 減 else cur + K * cur
            步.append(f"{動} {K} 倍目前量 → {sp.simplify(cur)}")
            continue
        mt = re.match(r"(?i)\s*(?:away |off |up |another )?(?:1/2 that amount|1/2 that|1/2 as many)\b(.*)$", rest)
        if mt and 上 is not None:
            k = 上 / 2
            吃 += 1
            cur = cur - k if 減 else cur + k
            步.append(f"{動} 前一筆的一半 {k} → {sp.simplify(cur)}")
            上 = k
            continue
        mas = None if 全關49() else re.match(r"(?i)\s*(?:another |up |away |out )?(?:(twice|double|triple)|(\d+(?:\.\d+)?(?:/\d+)?) times) (?:as (?:many|much)(?: [a-z]+)?|that(?: amount| many| much| number)?)\s*$", rest)
        if mas:                                       # A1 第四十九任：K 倍「最近提到的量」（as many／that amount）：前一步的量；沒有前一步＝目前量
            if 上 is None and 步:
                return ("K 倍指回不明（前一步是分數步）")
            K = {"twice": 2, "double": 2, "triple": 3}.get((mas.group(1) or "").lower()) or _F(mas.group(2))
            if mas.group(2):
                吃 += 1
            k = K * (上 if 上 is not None else cur)
            cur = cur - k if 減 else cur + k
            步.append(f"{動} {K} 倍{'前一步' if 上 is not None else '目前量'} {sp.simplify(k)} → {sp.simplify(cur)}")
            上 = k
            continue
        if not 全關49() and re.search(r"(?i)\b(?:times|twice|double|triple|as many|as much)\b", rest):
            return (f"倍數指回讀不懂：{c}")             # 3 times the number of cards Ann gave him：不准把 3 當成加 3
        mk = re.match(r"(?i)\s*(?:away |off |up |another |out )?(?:a [a-z ]+? for |[a-z ]*?for )?(\d+(?:\.\d+)?)\b(.*)$", rest)
        if mk and len(nums) == 1:
            k = _F(mk.group(1))
            cur = cur - k if 減 else cur + k
            吃 += 1
            上 = k
            步.append(f"{動} {k} → {sp.simplify(cur)}")
            continue
        if nums:
            return (f"讀不懂：{c}")
    return x, cur, 終, 步, 吃, 數總


def 反推起點(q):
    """手拆（NIM 時序帳補-3 #0）：x；給妹妹 1/2 → x/2；計程車 9 → x/2−9；剩 27 → x＝72。
    （NIM 反推起始-反物 #0）x；Leo 拿 1/2 再 4 個 → x/2−4；Nina 拿走最後 7 個 → x/2−4＝7 → 22。
    （NIM 剩餘鏈-3 #0）x；掉 25% → 0.75x；剩下的再給 1/4 → 0.5625x＝36 → 64。
    綁定：每個數字都要被某一步吃掉；只准一個終態；問句要問起點（originally／at first／start／begin／receive／win…）；解要正。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    if not re.search(r"(?i)\b(?:originally|at first|initially|to begin with|at the start|start(?:ed)? (?:out )?with|begin with|in the beginning|did (?:he|she|they|[A-Z][a-z]+) (?:receive|win|collect|bring|get|make|have)|were (?:there|in [a-z ]+) (?:originally|initially|at first))\b", 問):
        return None
    if not re.match(r"(?i)how (?:many|much)\b", 問) or _數們(問):
        return None
    r = _帳鏈48(陳)
    if isinstance(r, str):
        return _拒(r)
    x, cur, 終, 步, 吃, 數總 = r
    import sympy as sp
    if 終 is None or 吃 != 數總:
        return _拒(f"沒終態或數字沒吃完 {吃}≠{數總}")
    if cur == x:
        return _拒("沒有任何步驟")
    sol = sp.solve(終, x)
    if len(sol) != 1:
        return _拒("解不唯一")
    v = Fraction(str(sp.nsimplify(sol[0])))
    if v <= 0 or (v.denominator != 1 and "$" not in q):
        return _拒("解不合理")
    return _ok(v, ["短句：起點＝x"] + 步 + [f"所求：x＝{v}"])


def 前推剩餘(q):
    """已知起點 → 逐步 拿走 f／k、加 k → 問剩下（#381 繼承缺口 正版卡所求／have、守恆帳本；舊卡 have(S, 物, N, start)＋change … ask(have now)）。
    手拆（train-1046）：起 36 朵；給女兒 1/2 → 18；1/3 枯了 → 12；問 remained → 12。
    綁定：首句恰一個起點數（has／had／owns／starts with…）；之後每個數字都要被一步吃掉；不准有終態句；問句要問 left／remain／now／still。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    問 = re.sub(r"(?i)^(?:after|by|at) [^,\d]+, ", "", 問)
    if not re.search(r"(?i)\b(?:left|remain|remains|remained|remaining|now|still|in the end|at the end)\b", 問) or _數們(問):
        return None
    if not re.match(r"(?i)how (?:many|much)\b", 問) or re.search(r"(?i)\b(?:more|than|total|altogether|in all|each)\b", 問):
        return None
    if not 全關49():
        陳 = _起點前置49(陳)
    while 陳 and not _數們(陳[0]):                   # 背景句（沒有數字）跳過
        陳 = 陳[1:]
    if not 陳:
        return None
    m = re.match(r"(?i)^(.*?)\b(?:has|had|have|owns|owned|starts? with|started with|began with|keeps|holds|contains|had a bouquet of|has a bouquet of)\b (?:a bouquet of |a collection of |a total of |a box of |a bag of |only )?(\d+(?:\.\d+)?) ([a-z]+(?: [a-z]+)?)(.*)$", 陳[0])
    if not m or len(_數們(陳[0][: m.start(2)])) or re.search(r"(?i)\band\b", m.group(1)):
        return None
    if len(re.findall(r"\b[A-Z][a-z]+\b", m.group(1))) > 1:
        return _拒("起點主詞不只一個名字")
    起 = _F(m.group(2))
    物 = _幹(m.group(3).split()[-1] if m.group(3).split()[-1] not in _停48 else m.group(3).split()[0])
    mq = re.match(r"(?i)how many ([a-z]+)\b", 問)
    if mq and _幹(mq.group(1)) not in (物, _幹(m.group(3).split()[0])) and mq.group(1).lower() not in ("are", "were", "is", "does", "do", "did", "of"):
        try:
            import 常識.集合 as _集
            上位 = _集.屬於(物, _幹(mq.group(1))).get("值") == 1        # roses → flowers
        except Exception:
            上位 = False
        if not 上位:
            return _拒("問的物對不上")
    餘 = m.group(4).strip(" .,")
    陳2 = ([餘] if 餘 else []) + 陳[1:]
    if not 陳2:
        return None
    if not 全關49():
        陳2 = _帳主視角49(陳2, m.group(1))
        if 陳2 is None:
            return _拒("帳主視角：改寫失敗")
    文2 = " ".join(陳2)
    if re.search(r"(?i)\b(?:interest|per year|each year|every year|a year|per month|each month|every month|per week|each week|every week|"
                 r"per day|a day|each day|every day|daily|weekly|monthly|picked up|picks up|took out|takes out|looked|counted|put them back|putting them back|"
                 r"will|would|plans? to|wants? to|whereas|while|each|per)\b", 文2):
        return _拒("前推：週期率／取出放回／未來／對比句")
    主名 = set(re.findall(r"\b[A-Z][a-z]+\b", m.group(1)))
    for s in re.split(r"(?<=[.,;])\s+|\band then\b|\bthen\b", 文2):
        s = re.sub(r"(?i)^(?:and |then |later,? |after that,? |afterward,? |the next day,? |next,? |so |but )+", "", s.strip())
        mw = re.match(r"([A-Z][a-z]+)\b", s)
        if mw and mw.group(1) not in ("He", "She", "They", "It", "After", "Then", "Of", "On", "In", "Later", "Next", "The", "This", "That", "When", "As", "By") \
                and mw.group(1) not in 主名:
            return _拒("別人當主詞（他的帳）")
        if re.match(r"(?i)(?:her|his|their|its|a|an|the|some) [a-z]+ (?:[a-z]+ )?(?:gave|gives|sold|sells|took|takes|bought|buys|ate|eats|handed|hands)\b|(?i:customers|people|someone|everyone|friends)\b", s):
            return _拒("別人當主詞（他的帳）")
    for mn in re.finditer(r"(?<![\w./])\d+(?:\.\d+)? ([a-z]+)", 文2):
        w = mn.group(1).lower()
        if w in _停48 or w in ("of", "more", "extra", "additional", "besides", "back", "away", "ones", "from", "then", "percent", "plus", "minus", "times"):
            continue
        if _幹(w) != 物:
            try:
                import 常識.集合 as _集
                同類 = _集.屬於(_幹(w), 物).get("值") == 1
            except Exception:
                同類 = False
            if not 同類:
                return _拒(f"步驟的物對不上：{w}")
    r = _帳鏈48(陳2, 起)
    if isinstance(r, str):
        return _拒(r)
    x, cur, 終, 步, 吃, 數總 = r
    if 終 is not None or 吃 != 數總 or not 步:
        return _拒(f"前推：有終態或數字沒吃完 {吃}≠{數總}")
    try:
        v = Fraction(str(cur))
    except Exception:
        return _拒("不是數")
    if v < 0 or v.denominator != 1:
        return _拒("剩下不合理")
    return _ok(v, [f"短句：起點＝{起} {物}"] + 步 + [f"所求：剩＝{v}"])


# ─────────────── 族二十三：序列鏈（一段一段的量，後面的用 K 倍／多 D／少 D 指回前面某段 → 問合計／某段）───────────────
_序號48 = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "final": None, "last": None, "next": "+1"}
_週序48 = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
_泛詞48 = {"she", "he", "they", "it", "did", "does", "do", "done", "time", "number", "amount", "many", "much", "as", "the", "a", "an", "of",
          "that", "this", "than", "his", "her", "their", "its", "was", "were", "is", "are", "had", "has", "have", "been", "be", "in", "on",
          "at", "for", "with", "to", "by", "from", "and", "also", "only", "could", "can", "would", "will", "long", "far", "more", "less",
          "fewer", "time", "times", "alone", "spent", "spend", "spends", "got", "get", "made", "make", "all", "total", "what", "how",
          "farther", "further", "higher", "longer", "as", "same", "there", "then", "when", "while", "it", "them", "him", "doe", "wa"}


def _序列標48(s, 前):
    """段標籤：(星期, 序號)；The next day → 前一段星期＋1；next X → 前一段序號＋1。"""
    sl = s.lower()
    週 = None
    mw = re.search(r"\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|night)\b", sl)
    if mw and not re.search(r"\b(?:than|as|of|from)\b[^,]*\b" + mw.group(1), sl):
        週 = mw.group(1)
    elif re.search(r"\bthe next day\b|\bthe following day\b", sl) and 前 and 前["週"] in _週序48:
        週 = _週序48[(_週序48.index(前["週"]) + 1) % 7]
    序 = None
    mo = re.search(r"\b(first|second|third|fourth|fifth|sixth|seventh|next|final|last) (?:hour|day|week|month|year|lock|round|game|time|level|quarter|half)\b", sl)
    md = re.search(r"\bday #?(\d+|one)\b", sl)
    if mo and not re.search(r"\b(?:than|as|of|from)\b[^,]*\b" + mo.group(1) + r" ", sl):
        k = _序號48[mo.group(1)]
        序 = (前["序"] + 1 if 前 and 前["序"] else None) if k == "+1" else k
    elif md:
        mds = [x for x in re.finditer(r"\bday #?(\d+|one)\b", sl) if not re.search(r"\b(?:from|than|as|of)\b[^,]*$", sl[:x.start()])]
        if mds:
            序 = 1 if mds[-1].group(1) == "one" else int(mds[-1].group(1))
    return 週, 序


def 序列鏈(q):
    """手拆（train-3177）：週三 6；隔天＝前一天 2 倍＝12；週五＝週四的 1/2＝6；週六＝週三的 1/3＝2 → 合計 26。
    （train-4830）10 分；6 倍 that＝60；on hold 的 1/2＝30 → 合計 100。（train-3033）car 200；lawn chair 2 倍 car＝400；birdhouse 3 倍 lawn chair＝1200。
    綁定：每段恰一個量（數字或 K 倍／多 D 指回）；指回要唯一（that／the day before＝前一段；星期／序號／名詞重疊唯一）；
    數字全吃（day 2、for 3 hours 這種標籤數除外）；問句 total → 全部加；點名某段（星期／序號／名詞）→ 那段；How long is that → 最後一段。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    t2 = re.sub(r"(?i)\btwice\b", "2 times", " ".join(陳))
    t2 = re.sub(r"(?i)\b(?:double|doubled|doubles)\b", "2 times", t2)
    t2 = re.sub(r"(?i)\b(?:triple|tripled|triples)\b", "3 times", t2)
    t2 = re.sub(r"(?i)\b(?:quadruple|quadrupled|quadruples)\b", "4 times", t2)
    t2 = re.sub(r"(?i)\bthree times\b", "3 times", t2)
    if re.search(r"(?i)\b(?:each|per|every|ratio|left|remain\w*|daily|weekly|monthly|a day|a week|a month|a year|"
                 r"together|combined|in total|a total of|in all|altogether|both of them|they both|divides?|divided|split|equally|share[sd]?|dozen|now|"
                 r"wants?|needs?|plans?|enough|ago|old|age|years? old|in \d+ years|tall|height|percent)\b", t2) or "%" in t2:
        return None
    if re.search(r"(?i)\b(?:gave|gives|give|donated|sold|sells|lost|loses|ate|eats|threw|dropped|misplaced|removed|knocked over|"
                 r"melted|took away|used|uses|saved|came|joined|received|bought|paid)\b", t2):
        return None
    if re.search(r"(?i)\b(?:rest|remainder|nickels?|dimes?|quarters?|pennies|penny|half-dollars?|cents?)\b|\$", t2 + " " + q):
        return None
    if re.match(r"(?i)^(?:[A-Z][a-z]+|an? [a-z]+|the [a-z]+) and (?:[A-Z][a-z]+|an? [a-z]+|the [a-z]+)\b", 陳[0]):
        return _拒("兩人合併主詞（合計句）")
    if not re.match(r"(?i)(?:how (?:many|much|long|far)\b|what (?:is|was) the total\b)", 問):
        return None
    ql0 = re.sub(r"\b(?:in|over|after|during) the (?:first |last |past )?\d+ (?:days|hours|weeks|months|years)\b", " ", 問.lower())
    for u in re.findall(r"\bin (feet|inches|hours|minutes|meters|yards|pounds|ounces|dollars|cents|kilograms|grams|miles|seconds)\b", ql0):
        if re.search(rf"(?i)\b{u}\b", t2):
            ql0 = ql0.replace("in " + u, " ")             # 問句重述原單位（How far, in feet）→ 不是換算
    if os.environ.get("A1五十二") != "0" and re.search(r"\b(?:additional|extra)\b.*\b(?:must|have to|has to)\b", ql0):
        return None      # A1 第五十二任【改動】：還要再 V 幾個＝缺口問句，不是某段的量（Mia 舊答 19，應拒）
    if _數們(ql0) or re.search(r"\b(?:more|fewer|less|than|times|each|left|remain\w*|after|before|split|per|average|percent|half|now|not|"
                              r"exceed\w*|surpass\w*|outnumber\w*|difference|larger|smaller|bigger|older|younger|taller|shorter|"
                              r"in (?:feet|inches|hours|minutes|meters|yards|pounds|ounces|dollars|cents|kilograms|grams|miles|seconds))\b", ql0):
        return None
    問名 = set(re.findall(r"\b[A-Z][a-z]+\b", 問)) - {"How", "What", "Find", "Calculate", "Determine", "If", "In", "On"} - {w.capitalize() for w in _週序48}
    if 問名 - set(re.findall(r"\b[A-Z][a-z]+\b", " ".join(陳))):
        return _拒("問句的人前文沒出現")
    標數 = 0
    mc = re.search(r"(?i)\bfor (\d+) (hours|days|weeks)\b", t2)
    if mc:
        標數 = 1
    t3 = re.sub(r"(?i)\bday (\d+)\b", lambda m: "day #" + m.group(1), t2)
    段們 = []
    for s in re.split(r"(?<=[.!?])\s+", t3):
        for c in re.split(r",? and (?=(?:\d|1/\d|the |on |in |a |an |she |he |it |her |his |\d+/\d+ ))|, (?=(?:\d|on |in |and |the next|then ))|; |,? (?:while|but|whereas) ", s.rstrip(".")):
            c = c.strip(" ,")
            if c:
                段們.append(c)
    項 = []
    用 = 標數
    _首 = re.match(r"([A-Z][a-z]+)\b", 陳[0])
    首名 = _首.group(1) if _首 and _首.group(1) not in ("The", "A", "An", "In", "On", "It", "There", "During", "After", "Before", "When", "If") else None
    for c in 段們:
        cl = c.lower()
        if mc and mc.group(0).lower() in cl and len(_數們(c)) == 1 and not re.search(r"\btimes\b", cl):
            continue                                   # Kylie picks apples for 3 hours（段數標籤）
        有倍 = re.search(r"(?i)(?<![\w./#])(\d+(?:\.\d+)?(?:/\d+)?) times\b(?= (?:as|more|less|that|the|his|her|their|what|longer|farther|further|higher|faster|bigger|larger)\b)|(?<![\w./#])(\d+/\d+)(?= (?:as|the|of|that|his|her|their)\b)", c)
        nums = [x for x in _數們(re.sub(r"day #\d+", "day", c))]
        if not nums and not 有倍:
            continue
        前 = 項[-1] if 項 else None
        週, 序 = _序列標48(c, 前)
        _非名 = {"He", "She", "They", "It", "The", "On", "In", "Then", "Finally", "Also", "When", "During", "After", "Before", "His", "Her",
               "Their", "Its", "A", "An", "By", "For", "At", "This", "That", "Next", "Day", "And", "But", "Over", "Starting"}
        頭 = re.sub(r"(?i)^(?:(?:on|in|during|by|for|finally|then|also|and|but|the next day|next|later),? (?:the )?(?:[a-z]+ )?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|day|hour|week|month|year|lock)?,? )+", "", c)
        名c = [w for w in re.findall(r"\b[A-Z][a-z]+\b", " ".join(頭.split()[:2])) if w not in _非名
               and w.lower() not in _週序48 and w.lower() not in _月48]
        主人 = 名c[0] if 名c else (前["主"] if 前 else 首名)
        if 序 is None and 前 is not None and 前["序"] and re.search(r"(?i)\bthe next\b", c):
            序 = 前["序"] + 1
        D = Fraction(0)
        ref = None
        K = None
        if 有倍:
            K = _F(有倍.group(1) or 有倍.group(2))
            用 += 1
            後 = c[有倍.end():]
            前文 = c[:有倍.start()]
            md = re.search(r"(?i)(?<![\w./])(\d+(?:\.\d+)?) (?:[a-z]+ ){0,2}?(more|less|fewer|farther|longer|higher)(?: [a-z]+){0,3}? than\s*$", 前文)
            if md:
                D = _F(md.group(1)) * (-1 if md.group(2).lower() in ("less", "fewer") else 1)
                用 += 1
            mp = re.search(r"(?i)\b(plus|minus) (\d+(?:\.\d+)?)\b", 後)
            if mp:
                D += _F(mp.group(2)) * (1 if mp.group(1).lower() == "plus" else -1)
                用 += 1
            if len(nums) != 1 + (1 if md else 0) + (1 if mp else 0):
                return _拒(f"序列段數字多：{c}")
            ref = re.sub(r"(?i)\b(?:plus|minus) \d+(?:\.\d+)?(?: [a-z]+)*", "", 後)
        else:
            mr = re.search(r"(?i)(?<![\w./])(\d+(?:\.\d+)?) (?:[a-z]+ ){0,3}?(more|less|fewer)\b(.*?)\bthan\b(.*)$", c)
            if mr and len(nums) == 1:
                D = _F(mr.group(1)) * (-1 if mr.group(2).lower() in ("less", "fewer") else 1)
                用 += 1
                ref = mr.group(4)
                K = Fraction(1)
            elif re.search(r"(?i)\bas (?:many|much|long|far)(?: [a-z]+)? as\b", c) and len(nums) <= 1:
                ma = re.search(r"(?i)\bas (?:many|much|long|far)(?: [a-z]+)? as\b(.*)$", c)
                ref = ma.group(1)
                K = Fraction(1)
                mpd = re.search(r"(?i)\bthe previous (\d+) (?:days|hours|weeks)\b", ref)
                if nums and not (mpd and int(mpd.group(1)) == len(項)):
                    return _拒(f"比較段數字不合：{c}")
                if nums:
                    用 += 1
            elif len(nums) == 1:
                if re.search(r"(?i)\b(?:than|as many|as much|as long|as far|fewer|less|times)\b", c):
                    return _拒(f"比較段讀不懂：{c}")
                項.append({"值": _F(nums[0]), "週": 週, "序": 序 or (1 if not 項 else None), "詞": set(_詞們(c)) - _泛詞48, "文": c, "主": 主人})
                用 += 1
                continue
            else:
                return _拒(f"序列段讀不懂：{c}")
        # 指回（先去掉本段自己的標籤：for the second hour／for day #3）
        rl = re.sub(r"\bfor (?:the )?(?:(?:first|second|third|fourth|fifth|next|final|last) (?:hour|day|week|month|year|lock|round|game)|day #\d+)\b", "", (ref or "").lower())
        參名 = [w for w in re.findall(r"\b[A-Z][a-z]+\b", ref or "") if w not in _非名 and w.lower() not in _週序48 and w.lower() not in _月48]
        if re.search(r"\b(?:number|amount) of [a-z]+ (?:in|on) (?:his|her|their|the) [a-z]+", rl):
            return _拒("指回的是存量（in his garden），不是前一段")
        if re.match(r"\s*that\b", rl) and 項:
            基 = 項[-1]["值"]                           # 6 times that long on hold with Comcast → 前一段
        elif 參名:                                     # 指回某人：那人要恰好一段
            候 = [x for x in 項 if x["主"] in 參名]
            if len(候) != 1 or len(set(參名)) != 1:
                return _拒(f"指回的人不是恰一段：{c}")
            基 = 候[0]["值"]
        elif re.search(r"\btotal\b", rl) and re.search(r"\b(?:already|previous|so far|that week|before)\b", rl):
            基 = sum(x["值"] for x in 項)
        elif re.search(r"\bthat\b|\bthe day before\b|\bthe previous (?:day|week|hour|month|year)\b|\b(?:his|her|their|the) (?:[a-z]+ ){0,2}(?:rate|pace|speed)\b(?! from)|^\s*(?:the [a-z]+)?\s*(?:for|on|in) (?:day|the)\b", rl) and 項 and not re.search(r"\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|first|second|third|day #)\b", rl):
            基 = 項[-1]["值"]
        else:
            mrw = re.search(r"\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|night)\b", rl)
            rw = mrw.group(1) if mrw else None
            mo = re.search(r"\b(first|second|third|fourth|fifth)(?: [a-z]+)?\b", rl)
            mdn = re.search(r"\bday #(\d+)\b|\bday (one)\b", rl)
            候 = []
            if rw:
                候 = [x for x in 項 if x["週"] == rw]
            elif mdn:
                n = 1 if mdn.group(2) else int(mdn.group(1))
                用 += 0
                候 = [x for x in 項 if x["序"] == n]
            elif mo:
                候 = [x for x in 項 if x["序"] == _序號48[mo.group(1)]]
            else:
                rt = set(_詞們(rl)) - _泛詞48
                if not rt:
                    if 項 and re.fullmatch(r"\s*(?:as (?:many|much|long|far)(?: [a-z]+)?|the (?:[a-z]+ )?(?:miles|amount|number))?\s*", rl):
                        候 = [項[-1]]
                else:
                    分 = [(len(rt & x["詞"]), i) for i, x in enumerate(項)]
                    最 = max((s for s, _ in 分), default=0)
                    if 最 > 0 and sum(1 for s, _ in 分 if s == 最) == 1:
                        cand = 項[next(i for s, i in 分 if s == 最)]
                        rtok = [w for w in _詞們(rl)]
                        ctok = _詞們(cand["文"])
                        衝 = False                       # 修飾詞衝突：reading homework 指回 math homework → 拒
                        for i in range(1, len(rtok)):
                            a, b = rtok[i - 1], rtok[i]
                            if b in cand["詞"] and a not in cand["詞"] and a not in _泛詞48:
                                if any(ctok[j] == b and ctok[j - 1] not in _泛詞48 and ctok[j - 1] != a for j in range(1, len(ctok))):
                                    衝 = True
                        if not 衝:
                            候 = [cand]
            if len(候) != 1:
                return _拒(f"指回不唯一：{c}")
            基 = 候[0]["值"]
        v = K * 基 + D
        if v <= 0:
            return _拒("段值不合理")
        mth = re.match(r"(?i)\s*that(?: long| amount(?: of time)?| much| number| many| far)?\b", ref or "")
        去 = mth.group(0) if mth else (ref or "")
        項.append({"值": v, "週": 週, "序": 序, "詞": set(_詞們(c.replace(去, " ") if 去.strip() else c)) - _泛詞48, "文": c, "主": 主人})
    if len(項) < 2:
        return None
    數 = len(_數們(t3.replace("#", "")))
    標 = len(re.findall(r"day #\d+", t3))
    if 用 + 標 != 數:
        return _拒(f"序列：數字沒吃完 {用}+{標}≠{數}")
    ql = 問.lower()
    if len({x["主"] for x in 項 if x["主"]}) <= 1:
        問名 = set()                                   # 單一主角（或沒有人名）：問句的名字不用來挑段
    if 問名 and any(x["主"] is None for x in 項):
        return _拒("問句點名人但有段沒有主人")
    if 問名:
        項問 = [x for x in 項 if x["主"] in 問名]
        if any(sum(1 for x in 項 if x["主"] == n) != 1 for n in 問名) and len(問名) > 1:
            return _拒("點名的人不是各一段")
    _試關 = os.environ.get("A48試關", "")
    if re.search(r"\b(?:total|altogether|in all|combined|these activities|that week|in the (?:first )?\d+ (?:days|hours|weeks)|over the \d+ days|both)\b", ql):
        if "合" in _試關:
            return None
        if 問名 and len({x["主"] for x in 項}) > 1:
            if len(問名) < 2:
                return _拒("合計只點名一人")
            v = sum(x["值"] for x in 項問)
            return _ok(v, ["短句：" + "；".join(f"{x['主']} {x['值']}" for x in 項), f"所求：{'＋'.join(sorted(問名))}＝{v}"])
        mn = re.search(r"\b(?:the |first )(\d+) (?:days|hours|weeks)\b", ql)
        if mn and int(mn.group(1)) != len(項):
            return _拒("問的段數對不上")
        if mc and int(mc.group(1)) != len(項):
            return _拒("段數標籤對不上")
        v = sum(x["值"] for x in 項)
        return _ok(v, ["短句：" + "；".join(f"{x['週'] or x['序'] or ''} {x['值']}" for x in 項), f"所求：合計＝{v}"])
    mw = re.search(r"\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|night)\b", ql)
    mo = re.search(r"\b(first|second|third|fourth|fifth)\b", ql)
    if re.search(r"\bstill\b", ql):
        return _拒("問 still（狀態題）")
    if 問名 and len({x["主"] for x in 項}) > 1:
        候 = 項問 if len(問名) == 1 else []
    elif mw:
        候 = [x for x in 項 if x["週"] == mw.group(1)]
    elif mo:
        候 = [x for x in 項 if x["序"] == _序號48[mo.group(1)]]
    elif re.fullmatch(r"how (?:long|far|much|many)(?: [a-z]+)? (?:is|was) that\?", ql):
        候 = [項[-1]]
    elif re.match(r"how many ", ql) and not re.match(r"how many (?:minutes|hours|seconds|days|weeks|months|years|feet|inches|miles|meters|pounds|dollars)\b", ql):
        候 = []          # how many X（非單位）挑一段：驗收半總數有錯，整條不收（A1 第四十八任 二分）
    else:
        # 點名名詞：問句要有 the <名詞>，那個名詞只出現在恰一段（How far had the birdhouse flown）
        候 = []
        for mt in re.finditer(r"\bthe ([a-z]+)\b", ql):
            w = _幹(mt.group(1))
            if w in _泛詞48:
                continue
            含 = [x for x in 項 if w in x["詞"]]
            if len(含) == 1:
                候 = 含
                break
    if len(候) != 1:
        return _拒("問句點名不唯一")
    路 = "人" if (問名 and len({x["主"] for x in 項}) > 1) else "週" if mw else "序" if mo else "那" if 候[0] is 項[-1] and ql.endswith("that?") else \
        "多" if re.match(r"how many ", ql) and not re.match(r"how many (?:minutes|hours|seconds|days|weeks|months|years|feet|inches|miles|meters|pounds|dollars)\b", ql) else "名"
    if 路 in _試關:
        return None
    v = 候[0]["值"]
    return _ok(v, ["短句：" + "；".join(f"{x['週'] or x['序'] or ''} {x['值']}" for x in 項), f"所求＝{v}"])


# ─────────────── 族二十四：分數套分數（N 個；其中 f1 是甲；甲之中 f2 是乙 → 乙＝N·f1·f2）───────────────
def 分數套分數(q):
    """手拆（train-767，錯題公開區）：40 kids；1/4 去 tubing → 10；tubers 的 1/2 去 rafting → 5。
    綁定：首個數是總數 N，之後每個數都是分數／百分比；第二個分數要說 of the <前一個屬性的同根詞>；問句要點名最後一個屬性。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    數 = _數們(全)
    if len(數) != 3 or _數們(問) or not re.match(r"(?i)how many\b", 問):
        return None
    mN = re.search(r"(?i)\b(\d+) ([a-z]+)\b", 全)
    if not mN or mN.group(1) != 數[0] or "/" in 數[0] or "%" in 全[mN.end():mN.end() + 1]:
        return None
    m1 = re.search(r"(?i)\b(?:(\d+/\d+)|(\d+(?:\.\d+)?)%) (?:of (?:the |them|those )?(?:[a-z]+ )?)?(?:are|were|is|was|went|go|have|had) ([a-z\- ]+?)(?:,|\.| and\b| but\b|$)", 全)
    if not m1:
        return None
    m2 = re.search(r"(?i)\b(?:(\d+/\d+)|(\d+(?:\.\d+)?)%) of (?:the |those |these )?([a-z\- ]+?) (?:are|were|is|was|went|go|have|had|joined) ([a-z\- ]+?)(?:,|\.|$)", 全[m1.end() - 1:])
    if not m2:
        return None
    a1 = set(_詞們(m1.group(3))) - _停48
    ref = set(_詞們(m2.group(3))) - _停48
    if not any(r[:3] == a[:3] for r in ref for a in a1 if len(r) >= 4 and len(a) >= 4):
        return _拒("第二層不是指前一層")
    總物 = _幹(mN.group(2))
    if 總物 in ref or re.search(r"(?i)\b(?:rest|remaining|remainder|other)\b", 全):
        return _拒("第二層指的是總體（並列分類），不是子集")
    問名 = set(re.findall(r"\b[A-Z][a-z]+\b", 問)) - {"How", "What", "If"}
    if 問名 - set(re.findall(r"\b[A-Z][a-z]+\b", 全)):
        return _拒("問句的人前文沒出現")
    a2 = [w for w in _詞們(m2.group(4)) if w not in _停48]
    qw = _詞們(問)
    if not a2 or not any((w[:4] == x[:4] if len(w) >= 4 else w == x) for w in a2 for x in qw):
        return _拒("問句沒點名最後一層")
    if re.search(r"(?i)\b(?:not|rest|remaining|other|neither|left)\b", 問):
        return _拒("問補集（不收）")
    f1 = _F(m1.group(1)) if m1.group(1) else _F(m1.group(2)) / 100
    f2 = _F(m2.group(1)) if m2.group(1) else _F(m2.group(2)) / 100
    N = _F(數[0])
    v = N * f1 * f2
    if not _整(v):
        return _拒("不整")
    return _ok(v, [f"短句：總 {N}", f"{f1} 是 {m1.group(3).strip()} → {N * f1}", f"其中 {f2} 是 {m2.group(4).strip()} → {v}", f"所求＝{v}"])


# ─────────────── 族二十五：逐一發放（N 個；給 K 人每人一個、再給列名的幾個人各一個 → 剩）───────────────
def 逐一發放(q):
    """手拆（train-647，錯題公開區）：40 個；18 人各 1、16 人各 1、再給 4 位（Ms. Delmont、Mrs. Donnelly、nurse、principal）→ 40−38＝2。
    綁定：每句只准 gave a/one X to each of the K …（每人一個）或 gave a/one X to A, B, C and D（數列名）；問 left (over)。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    if not re.search(r"(?i)\bleft(?: over)?\b|\bremain", 問) or _數們(問):
        return None
    m0 = re.match(r"(?i)^[A-Z][a-z]+ (?:brought|had|has|baked|made|bought) (\d+) ([a-z]+)\b", 陳[0])
    if not m0 or len(_數們(陳[0])) != 1:
        return None
    物 = m0.group(2).lower().rstrip("s")
    剩 = _F(m0.group(1))
    步 = [f"起 {剩} {物}"]
    for s in 陳[1:]:
        me = re.search(rf"(?i)\bgave (?:a|one) ([a-z]+) to each of the (\d+) ([a-z]+)\b", s)
        ml = re.search(rf"(?i)\bgave (?:a|one) ([a-z]+) to (.+?)\.?$", s)
        if me and len(_數們(s)) == 1 and me.group(1).lower().rstrip("s") == 物:
            剩 -= _F(me.group(2))
            步.append(f"每人 1 × {me.group(2)} → {剩}")
        elif ml and not _數們(s) and ml.group(1).lower().rstrip("s") == 物 and not re.search(r"(?i)\beach\b", ml.group(2)):
            項 = [x for x in re.split(r",\s*(?:and\s+)?|\s+and\s+", ml.group(2)) if x.strip()]
            if not 2 <= len(項) <= 8 or any(re.search(r"(?i)\b(?:class|family|students|team|all|everyone)\b", x) for x in 項):
                return _拒("列名不清")
            剩 -= len(項)
            步.append(f"列名 {len(項)} 人各 1 → {剩}")
        else:
            return _拒(f"讀不懂：{s}")
    if 剩 < 0 or len(步) < 2:
        return _拒("不合理")
    return _ok(剩, ["短句：" + "；".join(步), f"所求：剩＝{剩}"])


# ─────────────── 族二十六：加入後增幅反推（加 k 個＝增 p% → 原 k÷p；之後 k÷p＋k）───────────────
def 增幅反推(q):
    """手拆（train-2844，錯題公開區）：兩個新娃娃讓收藏增加 25% → 原 2÷25%＝8；加進後 10。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    m = re.search(r"(?i)\b(\d+) (?:new |more |extra )?([a-z]+)\b[^.]*\.\s*This (?:increased|raised|grew) (?:the |her |his |their )?[a-z ]*?\bby (\d+(?:\.\d+)?)%", 全)
    if not m or len(_數們(全)) != 2 or any(x != m.group(1) for x in _數們(問)):
        return None
    k, pct = _F(m.group(1)), _F(m.group(3)) / 100
    原 = k / pct
    if re.search(r"(?i)\b(?:after|now|in total|altogether)\b", 問) and re.search(r"(?i)\bhow many\b", 問):
        v = 原 + k
    elif re.search(r"(?i)\b(?:before|originally|at first|initially)\b", 問):
        v = 原
    else:
        return _拒("問句不合")
    if not _整(v):
        return _拒("不整")
    return _ok(v, [f"短句：加 {k} ＝ 原量的 {pct * 100}% → 原＝{原}", f"所求＝{v}"])


# ─────────────── 族二十七：加權平均（n1 個平均 a1、n2 個平均 a2 → 全部平均）───────────────
def 加權平均(q):
    """手拆（train-6106，錯題公開區）：8 人均 190、6 人均 120 → (1520＋720)÷14＝160。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    ms = re.findall(r"(?i)\b(\d+) ([a-z]+)(?: [a-z]+){0,4}? (?:with|who have|having) an average (?:[a-z]+ )?of (\d+(?:\.\d+)?)", 全)
    if len(ms) != 2 or len(_數們(全)) != 4 or not re.search(r"(?i)\baverage\b", 問):
        return None
    if len(_數們(問)) > 1 or (_數們(問) and _F(_數們(問)[0]) != _F(ms[0][0]) + _F(ms[1][0])):
        return _拒("問句人數不合")
    n1, a1, n2, a2 = _F(ms[0][0]), _F(ms[0][2]), _F(ms[1][0]), _F(ms[1][2])
    v = (n1 * a1 + n2 * a2) / (n1 + n2)
    return _ok(v, [f"短句：{n1}×{a1}＋{n2}×{a2}＝{n1 * a1 + n2 * a2}", f"所求：÷{n1 + n2}＝{v}"])


# ─────────────── 族二十八：每對比例反推（For every 甲 there are K 乙；f of the 乙 are 丙；丙＝N → 甲＝N÷f÷K）───────────────
def 每對比例反推(q):
    """手拆（train-1346，錯題公開區）：每 1 綠對 25 棕；棕的 1/4 有斑；有斑 50 → 棕 200 → 綠 8。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    m = re.search(r"(?i)\bfor every ([a-z]+(?: [a-z]+)?),? there (?:are|is) (\d+) ([a-z]+(?: [a-z]+)?), and (\d+/\d+|\d+(?:\.\d+)?%) of the ([a-z]+(?: [a-z]+)?) (?:are|is) ([a-z]+)\b", 全)
    mn = re.search(r"(?i)\bthere (?:are|is) (\d+) ([a-z]+) ([a-z]+(?: [a-z]+)?)\b", 全[m.end():] if m else "")
    if not m or not mn or len(_數們(全)) != 3 or _數們(問):
        return None
    甲, K, 乙, f, 乙2, 丙 = m.group(1), _F(m.group(2)), m.group(3), m.group(4), m.group(5), m.group(6)
    if _幹(乙.split()[-1]) != _幹(乙2.split()[-1]) or _幹(mn.group(2)) != _幹(丙) or _幹(mn.group(3).split()[0]) != _幹(乙.split()[0]):
        return _拒("對不上")
    mq = re.match(r"(?i)how many ([a-z]+(?: [a-z]+)?) ", 問)
    if not mq or _幹(mq.group(1).split()[-1]) != _幹(甲.split()[-1]) or set(_詞們(mq.group(1))) != set(_詞們(甲)):
        return _拒("問句不是問甲")
    fr = _F(f.rstrip("%")) / 100 if f.endswith("%") else _F(f)
    N = _F(mn.group(1))
    v = N / fr / K
    if not _整(v):
        return _拒("不整")
    return _ok(v, [f"短句：{丙} {乙}＝{N} → {乙}＝{N}÷{fr}＝{N / fr}", f"每 1 {甲} 對 {K} {乙} → {甲}＝{v}", f"所求＝{v}"])


# ─────────────── 族二十九：總減其餘（G 個單位共 T；前 G−1 個各是 a、b… → 最後一個＝T−Σ）───────────────
def 總減其餘(q):
    """手拆（train-2284）：3 間舞蹈教室共 376 人；前兩間 110、135 → 第三間 376−245＝131。
    綁定：首句 G 個 <單位> have／has T <物>；次句 The first (G−1) have a and b (<物>)；問句 the third／last／other <單位>。"""
    t = 正48(q)
    p = _問48(t)
    if not p or len(p[0]) != 2:
        return None
    陳, 問 = p
    m1 = re.match(r"(?i)^(\d+) (?:[a-z]+ ){0,3}?([a-z]+) (?:have|has|had|hold|holds|contain|contains) (?:a total of )?(\d+) ([a-z]+)\.?$", 陳[0])
    m2 = re.match(r"(?i)^The first (\d+) (?:[a-z]+ )?(?:have|has|had|hold|contain) (\d+)( [a-z]+)?,? and (\d+)( [a-z]+)?\.?$", 陳[1])
    if not m1 or not m2 or _數們(re.sub(r"(?i)\b(?:third|last|other|remaining)\b", "", 問)):
        return None
    if any(g and _幹(g.strip()) != _幹(m1.group(4)) for g in (m2.group(3), m2.group(5))):
        return _拒("部分的物對不上")
    m2 = re.match(r"(?i)^The first (\d+) (?:[a-z]+ )?(?:have|has|had|hold|contain) (\d+)(?: [a-z]+)?,? and (\d+)(?: [a-z]+)?\.?$", 陳[1])
    G, T, K = int(m1.group(1)), _F(m1.group(3)), int(m2.group(1))
    if K != G - 1 or K != 2:
        return _拒("段數不合")
    單 = _幹(m1.group(2))
    mq = re.search(r"(?i)\bthe (third|last|other|remaining) ([a-z]+)\b", 問)
    if not mq or _幹(mq.group(2)) != 單 or (mq.group(1).lower() == "third" and G != 3):
        return _拒("問句不合")
    物q = re.match(r"(?i)how many ([a-z]+)", 問)
    if not 物q or _幹(物q.group(1)) != _幹(m1.group(4)):
        return _拒("物對不上")
    v = T - _F(m2.group(2)) - _F(m2.group(3))
    if v <= 0:
        return _拒("不合理")
    return _ok(v, [f"短句：{G} 個 {單} 共 {T}", f"前 {K} 個：{m2.group(2)}＋{m2.group(3)}", f"所求：{T}−{_F(m2.group(2)) + _F(m2.group(3))}＝{v}"])


# ─────────────── 族三十：和的倍數（幾個成員的值 → K 倍的和）───────────────
def 和的倍數(q):
    """手拆（train-3476）：3 個哥哥都 8 歲 → 和 24；Hannah 是和的 2 倍 → 48。（train-3024）兩隻貓 7、10 → 和 17；狗是 2 倍 → 34。
    綁定：成員值句恰一句（are a and b／are all a，配成員數 n）；倍數句 K times／twice … the sum of；數字全吃。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳) + " " + 問
    mk = re.search(r"(?i)\b(twice|(\d+(?:\.\d+)?) times|half)(?: as [a-z]+ as)? the (?:sum|total) of (?:her|his|their|the) (?:(\d+) )?([a-z]+)(?:'s?|s')? ?([a-z]+)?", 全)
    if not mk:
        return None
    K = {"twice": 2, "half": Fraction(1, 2)}.get(mk.group(1).lower()) or _F(mk.group(2))
    成 = _幹(mk.group(4))
    值們 = None
    用 = 1 if mk.group(2) else 0
    ma = re.search(r"(?i)\b(?:(\d+) )?" + re.escape(mk.group(4).rstrip("s")) + r"s?'?s?(?: [a-z]+)? (?:are|were|weigh) (\d+(?:\.\d+)?) and (\d+(?:\.\d+)?)\b", 全)
    mb = re.search(r"(?i)\b" + re.escape(mk.group(4).rstrip("s")) + r"s? (?:are|were) all (\d+(?:\.\d+)?)\b", 全)
    mn = re.search(r"(?i)\bhas (\d+) " + re.escape(mk.group(4).rstrip("s")) + r"s\b", 全)
    if ma and (not ma.group(1) or ma.group(1) == "2"):
        值們 = [_F(ma.group(2)), _F(ma.group(3))]
        用 += 2 + (1 if ma.group(1) else 0)
    elif mb and mn:
        值們 = [_F(mb.group(1))] * int(mn.group(1))
        用 += 2
    else:
        return _拒("成員值讀不出")
    if mk.group(3):
        if int(mk.group(3)) != len(值們):
            return _拒("成員數不合")
        用 += 1 if not (ma and ma.group(1) and ma.start(1) == mk.start(3)) else 0
    if 用 != len(_數們(全)):
        return _拒(f"數字沒吃完 {用}≠{len(_數們(全))}")
    s = sum(值們)
    v = K * s
    return _ok(v, [f"短句：{成} 的值 {'＋'.join(str(x) for x in 值們)}＝{s}", f"所求：{K}×{s}＝{v}"])


# ─────────────── 族三十一：淨利反推支出（淨利＝毛收入＋其他收入−支出 → 支出）───────────────
def 淨利反推(q):
    """手拆（train-1989，主 agent :47 拆）：淨利 44；檸檬水毛收入 47；保姆另賺 31 → 支出＝47＋31−44＝34。
    綁定：要有 net／profit 句（P）、gross revenue／made／earned 收入句；問 spend／cost to operate／expenses；數字全吃；
    「淨利只算某攤」（profit from the stand only）→ 拒（只能加那攤）。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    mp = re.search(r"(?i)\b(?:net|netted)\b[^.]*?\b(\d+(?:\.\d+)?)\b[^.]*\bprofit\b|\bnet (?:profit|income) (?:of|was|is) (\d+(?:\.\d+)?)\b|\bmade a (?:net )?profit of (\d+(?:\.\d+)?)\b", 全)
    if not mp or not re.search(r"(?i)\b(?:spend|spent|cost|costs|expenses?)\b", 問) or _數們(問):
        return None
    if re.search(r"(?i)\bprofit (?:from|of) (?:her|his|the) [a-z ]+? (?:only|alone)\b|\bonly (?:from|on) (?:her|his|the)\b", 全):
        return _拒("淨利只算某一項（不准加其他收入）")
    P = _F(next(g for g in mp.groups() if g))
    收 = []
    for m in re.finditer(r"(?i)\b(?:gross revenue|revenue|made|earned|earns|makes|brought in|took in)\b(?: of| was| is)?(?: a gross revenue of)? (\d+(?:\.\d+)?)\b", 全):
        if mp.start() <= m.start() < mp.end():
            continue
        收.append(_F(m.group(1)))
    if not 收 or len(收) + 1 != len(_數們(全)):
        return _拒("收入數字沒吃完")
    v = sum(收) - P
    if v <= 0:
        return _拒("支出不合理")
    return _ok(v, [f"短句：淨利＝收入合計−支出", f"收入＝{'＋'.join(str(x) for x in 收)}＝{sum(收)}；淨利＝{P}", f"所求：支出＝{sum(收)}−{P}＝{v}"])


# ─────────────── 族三十二：週排程產量（每單位每小時 r × 單位數 × 一週時數 × 週數）───────────────
def _日數48(片):
    """星期範圍詞 → 天數。A1 第五十一任【改動】：改用共用表 英文樣板_使用者規則一.星期天數()（高層詞碼 413「星期範圍」），本檔不再自帶詞表。"""
    import 英文樣板_使用者規則一 as U
    return U.星期天數(片)


def 週排程產量(q):
    """手拆（train-2732，主 agent :47 拆）：每爐每小時 5 條 × 4 爐＝20；一週 5 天×5 小時＋2 天×2 小時＝29 小時；×3 週 → 1740。
    綁定：率句 N X an hour in one <機>＋has K <機>（沒有 in one 就 1）；排程段＝星期範圍＋for h hours，天數加起來要＝7；問 in W weeks。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    mr = re.search(r"(?i)\b(\d+(?:\.\d+)?) ([a-z]+)(?: of [a-z]+)? (?:an|per|each|every) hour(?: (?:in|on|with) (?:one|1|a|each) ([a-z]+))?", 全)
    mw = re.search(r"(?i)\bin (\d+) weeks?\b", 問)
    if not mr or not mw:
        return None
    r = _F(mr.group(1))
    機 = 1
    用 = 1
    if mr.group(3):
        mk = re.search(rf"(?i)\bhas (\d+) {re.escape(mr.group(3).rstrip('s'))}s?\b", 全)
        if not mk:
            return _拒("機台數讀不出")
        機 = _F(mk.group(1)); 用 += 1
    段們 = re.split(r"(?i),? but |; |\. ", 全[mr.end():])
    天 = 0; 時 = Fraction(0); 步 = []
    for s in 段們:
        mh = re.search(r"(?i)\b(?:for|bakes|works|runs|operates)(?: for)?(?: only)? (\d+(?:\.\d+)?) hours?\b", s)
        d = _日數48(s)
        if mh and d:
            天 += d; 時 += d * _F(mh.group(1)); 用 += 1
            步.append(f"{d} 天×{mh.group(1)} 小時")
        elif mh or d:
            return _拒(f"排程段讀不懂：{s}")
    if 天 != 7:
        return _拒(f"一週天數不是 7（{天}）")
    if 用 != len(_數們(全)) or len(_數們(問)) != 1:
        return _拒("數字沒吃完")
    物q = re.match(r"(?i)how many ([a-z]+)", 問)
    if not 物q or _幹(物q.group(1)) != _幹(mr.group(2)):
        return _拒("問的物對不上")
    W = _F(mw.group(1))
    v = r * 機 * 時 * W
    return _ok(v, [f"短句：每小時 {r}×{機}＝{r * 機}", "一週：" + "＋".join(步) + f"＝{時} 小時", f"所求：{r * 機}×{時}×{W}＝{v}"])


族們48 = (("比例分配", 比例分配), ("缺項補足", 缺項補足), ("分數加入", 分數加入), ("百分比補集", 百分比補集), ("留下平分", 留下平分),
        ("每期日量", 每期日量), ("時數單價", 時數單價), ("工時件數", 工時件數), ("包內分數", 包內分數), ("部分免費", 部分免費),
        ("同率比例", 同率比例), ("注到分數", 注到分數), ("分鐘換小時", 分鐘換小時), ("分數預算", 分數預算), ("每日倍增", 每日倍增),
        ("兩段求後段", 兩段求後段), ("兩事件差", 兩事件差), ("反推起點", 反推起點), ("前推剩餘", 前推剩餘), ("序列鏈", 序列鏈),
        ("分數套分數", 分數套分數), ("逐一發放", 逐一發放), ("增幅反推", 增幅反推), ("加權平均", 加權平均), ("每對比例反推", 每對比例反推), ("總減其餘", 總減其餘), ("和的倍數", 和的倍數),
        ("淨利反推", 淨利反推), ("週排程產量", 週排程產量))


# ─────────────────────────── 入口 ───────────────────────────
族們 = (("關係網通用", 關係網通用), ("單帳流水", 單帳流水), ("總量分配", 總量分配))

觸發詞 = {
    "關係網通用": {"times", "twice", "thrice", "half", "than", "older", "younger", "taller", "shorter",
              "heavier", "longer", "double", "same", "triple", "quadruple", "as many", "as much", "%"},
    "單帳流水": {"left", "remain", "remaining", "now", "still", "at first", "initially", "originally", "had been", "altogether", "in all"},
    "總量分配": {"each", "equally", "need", "make", "fit", "hold", "holds", "cover", "using"},
    # A1 第四十八任
    "比例分配": {"ratio"},
    "缺項補足": {"need", "needs", "want", "wants", "plan", "plans", "preparing", "goal", "aims", "hopes"},
    "分數加入": {"more", "extra", "additional"},
    "百分比補集": {"%", "percent"},
    "留下平分": {"remaining", "rest", "leftover", "remainder"},
    "每期日量": {"every day", "each day", "daily", "a day", "per day", "each evening", "every evening", "each morning",
             "every morning", "each night", "every night"},
    "時數單價": {"hour"},
    "工時件數": {"hours", "hour"},
    "包內分數": {"each"},
    "部分免費": {"free", "no cost", "no charge", "complimentary"},
    "同率比例": {"rate"},
    "注到分數": {"full", "capacity", "maximum"},
    "分鐘換小時": {"minutes"},
    "分數預算": {"income", "earns", "earnings", "stipend", "allowance", "salary", "paycheck"},
    "每日倍增": {"day before"},
    "兩段求後段": {"some", "several", "more", "additional", "continued"},
    "兩事件差": {"than"},
    "反推起點": {"originally", "at first", "initially", "begin", "start", "receive", "win", "collect", "bring"},
    "前推剩餘": {"left", "remain", "remains", "remained", "remaining", "now", "still"},
    "序列鏈": {"times", "twice", "double", "doubled", "doubles", "triple", "tripled", "quadruple", "half", "than"},
    "分數套分數": {"of the", "of those", "of these"},
    "逐一發放": {"each of the"},
    "增幅反推": {"increased", "raised", "grew"},
    "加權平均": {"average"},
    "每對比例反推": {"for every"},
    "總減其餘": {"the first"},
    "和的倍數": {"sum of", "total of"},
    "淨利反推": {"profit", "net"},
    "週排程產量": {"weeks", "week"},
}

_源 = {"誰": _我, "時間": "12-04 05:xx", "實作": _我}
族來源 = {
    "關係網通用": dict(_源, 依據="#381 繼承缺口：舊卡族 正版卡所求／have、方程反推、問句合計、家族合計、R8K、正版卡所求／total（舊卡 have(A, mul(K, have(B)))／equation(add(...), N)）"),
    "總量分配": dict(_源, 依據="#381 繼承缺口：舊卡族 容器取整、問句每份（舊卡 have(全部, U, add(…)) → ceil(div(…, 容量))／div(…, 人數)）"),
    "單帳流水": dict(_源, 依據="#381 繼承缺口：舊卡族 守恆帳本、正版卡所求／have（舊卡 have(S, 物, N, start)＋change(S, 物, ±N)＋give(A, S, 物, N) → ask(have(S, 物, ?, now))）"),
}
_源48 = {"誰": _我48, "時間": "12-04 06:xx", "實作": _我48}
族來源.update({
    "比例分配": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十一-比例分配補／A1四十四-綁定-比例分配（share in the ratio a:b、ratio of P to Q）"),
    "缺項補足": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十一-缺項補足（needs N；has a 甲、b 乙；how many 丙）"),
    "分數加入": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十一-分數加入（f of the X are 甲；k more 甲）"),
    "百分比補集": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1三十七-部分補集、A1四十四-百分比補集寬、A1四十三-百分比補集"),
    "留下平分": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1三十六-留下平分（set aside k, divided the rest equally among m）"),
    "每期日量": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十三-每期模擬（every day × 月天數）、A1四十-量綱鏈-反時點（every Monday and Tuesday × N weeks）"),
    "時數單價": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1三十六-租時日價、A1四十-單率多段（$r per hour × 時數）"),
    "工時件數": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十一-工時件數（h-hour shifts；t hours to make k）"),
    "包內分數": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十一-包內分數（n packs × m each, f of them are 甲 → 非甲）"),
    "部分免費": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十三-部分免費寬（n at $p, k free）"),
    "同率比例": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1三十九-同率比例（$a for h hours, same rate → $b）"),
    "注到分數": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1三十九-填到分數（容量 C、每分 r、到 f 滿）"),
    "分鐘換小時": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十二-求速率換單位、A1四十二-件數乘長換單位"),
    "分數預算": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1三十九-分數預算其餘（income M；f for 甲）"),
    "每日倍增": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1三十七-每日倍增（k times as many as the day before）"),
    "兩段求後段": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十一-時序帳收窄-反4（a 個＋又一些＝T）"),
    "兩事件差": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十一-時序帳收窄-反1／反3（V1 a、V2 b → how many more V2 than V1）"),
    "反推起點": dict(_源48, 依據="NIM 第四輪 A1 拒答：A1四十三-反推起始、A1三十八-時序帳補、A1四十-剩餘鏈；#381 繼承缺口 正版卡所求／have（倒推起點）"),
    "分數套分數": dict(_源48, 依據="錯題公開區 train-767（of the tubers 1/2 → 分數鏈）；#381 繼承缺口 正版卡所求／have train-7222"),
    "逐一發放": dict(_源48, 依據="錯題公開區 train-647（gave a cupcake to each of the K ＋ 列名各一）"),
    "增幅反推": dict(_源48, 依據="錯題公開區 train-2844（加 k 個＝增 p%）"),
    "加權平均": dict(_源48, 依據="錯題公開區 train-6106（兩組平均合併）"),
    "淨利反推": dict(_源48, 依據="錯題公開區 train-1989（主 agent 12-04 :47 手拆：淨利＝毛收入＋其他收入−支出）"),
    "週排程產量": dict(_源48, 依據="錯題公開區 train-2732（主 agent 12-04 :47 手拆：in one oven × 爐數；From Monday to Friday＝5 天、Saturday and Sunday＝2 天；延伸使用者 01:56 週＝7 天）"),
    "和的倍數": dict(_源48, 依據="#381 繼承缺口：舊卡族 正版卡所求／have train-3024、train-3476（have(X, mul(K, add(…)))）"),
    "總減其餘": dict(_源48, 依據="#381 繼承缺口：舊卡族 正版卡所求／have train-2284（have(全部, 376)＋have(第一, 110)… → ask(第三)）"),
    "每對比例反推": dict(_源48, 依據="錯題公開區 train-1346（for every 甲 there are K 乙；f of 乙 are 丙）"),
    "序列鏈": dict(_源48, 依據="#381 繼承缺口：舊卡族 正版卡所求／其他謂詞、時段推算合計、正版卡所求／have（舊卡 have(期N, mul(K, have(期M)))＋ask(add(...))）；NIM A1三十九-倍量合計、A1三十六-期間鏈合計"),
    "前推剩餘": dict(_源48, 依據="#381 繼承缺口：舊卡族 正版卡所求／have、守恆帳本（舊卡 have(S, 物, N, start)＋change(S, 物, −f·have) → ask(have(S, 物, ?, now))）"),
})


def 觸發(名, q):
    t = q.lower()
    return any((w in t) if (" " in w or not w.isalpha()) else re.search(rf"\b{w}\b", t) for w in 觸發詞.get(名, ()))


# ─────────────── A1 第四十九任：概念合併（32 族 → 10 族；每族底下的「說法」＝同一概念的不同英文寫法）───────────────
# 合併只改「族」的層級：族名、觸發詞、族來源以族為單位；說法照原本先後順序試（答案不變），回報「族·說法」。
# 泛化（【改動】只在 單帳鏈）：K 倍「最近提到的量」（gave her 4 times as many／2 times that amount／added 2 times as many）、
#   帳主視角（別人 gave her → 帳主收入；別人 took 1/2 of Maya's → 帳主支出；非人帳主 the library → it）、
#   起點在 If 子句（If the library had 40 books before last month → 起點前置）。
# 開關：環境變數 A1四十九=0 → 回到第四十八任的族表與讀法（外池.py 判 --基 "A1四十九=0" --臂 "A1四十九=1"）；--不要A1四十九樣板。
_我49 = "A1線第四十九任"


def 全關49():
    return "--不要A1四十九樣板" in sys.argv or os.environ.get("A1四十九") == "0"


族群49 = (
    ("關係網通用", ("關係網通用",)),                                                     # 多句線性關係（倍／多少／%／合計）
    ("單帳鏈", ("單帳流水", "反推起點", "前推剩餘", "兩段求後段", "逐一發放", "淨利反推")),   # 一個帳：起點＋流入流出＝終點；問哪個未知就解哪個
    ("總量分配", ("總量分配", "留下平分", "倍數總額平分")),                                         # 總量 ÷ 每份（容量／人數），可先扣留下的
    ("比例", ("比例分配", "每對比例反推")),                                              # a:b、for every 甲 K 乙
    ("合計句", ("缺項補足", "總減其餘", "和的倍數", "價表合計", "其餘分割")),                         # 合計＝各部分之和（缺一項→減；倍數的和→乘；價×量再打折／加稅）
    ("部分比例", ("分數加入", "百分比補集", "包內分數", "分數套分數", "分數預算", "增幅反推", "分數鏈")),  # 部分＝f × 整體（補集、套疊、反推整體）
    ("序列鏈", ("序列鏈", "每日倍增")),                                                  # 一段一段的量，後段用 K 倍／多 D 指回前段
    ("率乘量", ("每期日量", "時數單價", "工時件數", "同率比例", "注到分數", "分鐘換小時", "週排程產量", "部分免費", "硬幣帳")),  # 率 × 量（時間／件數），或反除
    ("兩事件差", ("兩事件差",)),
    ("加權平均", ("加權平均",)),
)
_說法族49 = {說: 族 for 族, 說們 in 族群49 for 說 in 說們}
_說法數49 = len(_說法族49)                     # 37（第四十七、四十八任 32 族＋本任新說法 價表合計、其餘分割、分數鏈、倍數總額平分、硬幣帳）
觸發詞["倍數總額平分"] = {"making the total"}
觸發詞["硬幣帳"] = {"nickel", "nickels", "dime", "dimes", "quarters", "pennies", "penny"}
觸發詞["價表合計"] = {"%", "percent", "tax", "discount", "left over", "change", "to spend", "budget"}
觸發詞["其餘分割"] = {"the rest", "the remainder", "the remaining", "the others"}
觸發詞["分數鏈"] = {"%", "percent", "half", "third", "quarter", "fourth", "fifth", "/"}
for _族, _說們 in 族群49:
    觸發詞.setdefault(_族, set().union(*(觸發詞[x] for x in _說們)))
_源49 = {"誰": _我49, "時間": "12-04 10:xx", "實作": _我49}
族來源.update({
    "單帳鏈": dict(_源49, 依據="合併：單帳流水／反推起點／前推剩餘／兩段求後段／逐一發放／淨利反推（同一概念：單帳 起點＋流入流出＝終點）；"
                         "泛化依 NIM 變形（A1四十六-單人帳模擬、期段鏈合計-反出）：K 倍最近量、帳主視角、起點在 If 子句"),
    "比例": dict(_源49, 依據="合併：比例分配／每對比例反推（a:b、for every）"),
    "合計句": dict(_源49, 依據="合併：缺項補足／總減其餘／和的倍數（合計＝各部分之和）"),
    "部分比例": dict(_源49, 依據="合併：分數加入／百分比補集／包內分數／分數套分數／分數預算／增幅反推（部分＝f×整體）"),
    "率乘量": dict(_源49, 依據="合併：每期日量／時數單價／工時件數／同率比例／注到分數／分鐘換小時／週排程產量／部分免費（率×量）"),
})
for _族, _說們 in 族群49:
    if _族 in _說們 and _族 in 族來源:
        族來源[_族] = dict(族來源[_族], 說法=list(_說們))
    elif _族 in 族來源:
        族來源[_族]["說法"] = list(_說們)


_容器49 = r"(?:bags?|packs?|packets?|packages?|boxes|box|cartons?|cases?|crates?|bundles?|sets?|jars?|cans?|bottles?|baskets?|bunch(?:es)?|trays?|rolls?|dozens?)"


def _帳容器擋49(陳文, 問, 物):
    """單帳的兩個擋（讀英文三十二 外池兩臂、使用者規則四 卡回報）：
    ① 包數不是件數：bought 3 bags of cookies（每包幾塊沒給）→ 拒；問的單位就是包（how many bags）才收。
       有寫每包件數（3 bags of 4 apples／with 4 apples in each bag）→ 單帳流水不展開，也拒（交給會乘的族）。
    ② 問事件量不是帳：How many did John use and give away in total → 問的是動作的量，不是剩下 → 拒。"""
    for m in re.finditer(rf"(?i)(?<![\w./])\d+(?:\.\d+)? ({_容器49}) of (?:\d+(?:\.\d+)? )?([a-z]+)", 陳文):
        容, 內 = _頭(m.group(1)), _頭(m.group(2))
        if 物 and _頭(物) == 內 and 容 != _頭(物):       # 帳的物是內容物（cookies），卻寫成 3 bags of cookies → 包數≠件數
            return "包數不是件數（N bags of X：每包幾個要另外算）"
    if re.search(r"(?i)\b(?:did|does|do|will)\b.*\b(?:use|used|give|gave|eat|ate|spend|spent|sell|sold|lose|lost|buy|bought|take|took)\b.*\b(?:and|in total|altogether)\b", 問) and \
            not re.search(r"(?i)\b(?:left|remain\w*|now|still|have|has|had)\b", 問):
        return "問的是事件量（用掉＋給出），不是帳"
    return None


def _起點前置49(陳):
    """起點寫在 If 子句（If the library had 40 books before last month, how many … now）→ 拿掉時間尾巴、移到最前面。"""
    if re.match(r"(?i)^(?:[^.]*?)\b(?:has|had|have|owns|owned|starts? with|started with|began with)\b (?:only )?\d", 陳[0]):
        return 陳
    for j in range(len(陳) - 1, 0, -1):
        m = re.match(r"(?i)^(.*?\b(?:had|has|owned|kept)\b (?:only )?\d+(?:\.\d+)? [a-z]+(?: [a-z]+)?)\s+(?:before|at the (?:start|beginning) of) (?:last|this|the) [a-z]+\.?$", 陳[j].strip())
        if m:
            return [m.group(1)] + 陳[:j] + 陳[j + 1:]
    return 陳


_前綴49 = r"(?:after that|afterwards?|then|later|next|the next day|the following day|(?:last|this|that|the next|the following) (?:month|week|year|morning|afternoon|evening|night)|yesterday|today)"


def _帳主視角49(陳2, 主詞片):
    """別人做的事改成帳主的流入／流出：Her uncle Leo gave her 4 times as many shells → received 4 times as many shells；
    her sister Nina took 1/2 of Maya's shells → lost 1/2 of them；非人帳主（the library）→ it。時間前綴（After that,／Last month,）拿掉。"""
    主詞 = 主詞片.strip()
    名們 = re.findall(r"\b[A-Z][a-z]+\b", 主詞)
    mnp = re.fullmatch(r"(?i)(?:the|a|an) ([a-z]+(?: [a-z]+)?)", 主詞)
    給者 = r"(?:(?:[Hh]er|[Hh]is|[Tt]heir) [a-z]+(?: [A-Z][a-z]+)?|(?!He\b|She\b|It\b|They\b)[A-Z][a-z]+)"
    出 = []
    for s in 陳2:
        s0 = s.strip().rstrip(".")
        s0 = re.sub(rf"(?i)^(?:{_前綴49},?\s+)+", "", s0)
        if mnp:
            s0 = re.sub(rf"(?i)\b(?:the|a|an) {re.escape(mnp.group(1))}\b", "it", s0)
        對象 = r"(?:her|him|them" + "".join("|" + re.escape(n) for n in 名們) + ")"
        mg = re.match(rf"^({給者}) (?:gave|gives|handed|hands|sent|sends) {對象} (.+)$", s0)
        if mg and not set(re.findall(r"\b[A-Z][a-z]+\b", mg.group(1))) & set(名們):
            s0 = "received " + mg.group(2)
        elif 名們:
            mt = re.match(rf"^({給者}) (?:took|takes|ate|eats|grabbed|grabs) (.+?) of {re.escape(名們[0])}'s [a-z]+$", s0)
            if mt and not set(re.findall(r"\b[A-Z][a-z]+\b", mt.group(1))) & set(名們):
                s0 = "lost " + mt.group(2) + " of them"
        出.append(s0 + ".")
    return 出


# ─────────────── 合計句·價表合計（A1 第四十九任【新增】：#381 繼承缺口 折扣族）───────────────
_價泛49 = {"item", "items", "everything", "all", "thing", "things", "purchase", "purchases", "price", "prices", "store", "bill", "order",
          "merchandise", "total", "cost", "costs", "meal", "goods", "the", "of", "on", "in", "she", "he", "they", "her", "his", "their",
          "it", "that", "which", "who", "purchased", "bought", "for", "today", "whole", "entire", "every", "sale"}


def _品頭49(片):
    ws = [w for w in re.findall(r"[a-z]+", 片.lower()) if w not in ("a", "an", "the", "new", "pair", "pairs", "of", "set", "sets", "each", "his", "her", "their")]
    return _幹(ws[-1]) if ws else None


def 價表合計(q):
    """購物合計＝Σ(數量×單價)，整單再打折／加稅（只准一個百分比，且要套全部）；有預算 → 問剩下／找零＝預算−合計。
    手拆（train-1521）：2 台 × 110＋3 個 × 120＝580；全部 95 折 → 551。（train-1218）150＋120＝270；稅 10% → 297。
    （train-1643）要 3 小＋1 大；小 8、大 12 → 36；有 60 → 剩 24。
    綁定：數字全吃；每個「要買 N 件」都要在價表找到唯一單價、價表每項都要用到；百分比句不准點名單一品項；問 pay／spend／cost／bring／left／change。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    m = re.match(r"(?i)^(.*?),? if (.+?)\?$", 問)
    if m and re.match(r"(?i)how\b", 問):
        陳, 問 = 陳 + [m.group(2)], m.group(1) + "?"
    if _數們(問):
        return None
    要剩 = re.search(r"(?i)\b(?:left|left over|remain\w*|change)\b", 問)
    要付 = re.search(r"(?i)\b(?:pay|pays|paid|spend|spent|bring|cost|costs|total|final)\b", 問)
    if not (要剩 or 要付) or re.search(r"(?i)\b(?:each|per|how many|profit|tip|save|saved|discount|tax)\b", 問):
        return None
    全 = " ".join(陳)
    if re.search(r"(?i)\b(?:each of|split|share|per person|every month|a month|a week|a day|per hour|an hour|profit|sell|sells|sold|coupon|tip|"
                 r"service charge|half|1/2|twice|times|more than|less than|returned?|refund)\b", 全):
        return _拒("價表：有分攤／週期／賣出／倍數")
    pcts = re.findall(r"(?<![\w.])(\d+(?:\.\d+)?)%", 全)
    if len(pcts) > 1:
        return _拒("價表：百分比不只一個")
    for s in re.split(r"(?<=[.!?])\s+", 全):
        if re.search(r"(?i)\b(?:discounts?|off|coupons?|rebates?|less|save[sd]?|savings?|cheaper|reduced|deducted?|refund)\b", s) and \
                not re.search(r"(?<![\w.])\d+(?:\.\d+)?%", s):
            return _拒("價表：有固定金額的折扣／扣款（方向要扣，本說法只收整單百分比）")   # asdiv-nluds-0338：a $399 discount 被當成一件 → 866
    率 = Fraction(1)
    吃 = 0
    句們 = [x.strip() for x in re.split(r"(?<=[.!?])\s+", 全) if x.strip()]
    for s in 句們:
        mp = re.search(r"(?<![\w.])(\d+(?:\.\d+)?)%", s)
        if not mp:
            continue
        r = _F(mp.group(1)) / 100
        if re.search(r"(?i)\b(?:discount|off|reduced|cheaper|on sale)\b", s):
            率 = 1 - r
        elif re.search(r"(?i)\btax\b", s):
            率 = 1 + r
        else:
            return _拒("價表：百分比不是折扣／稅")
        if not re.search(r"(?i)\b(?:all|everything|every|whole|entire|items|purchase|order|bill)\b", s) and \
                not re.search(r"(?i)^(?:the )?(?:sales )?tax is \d+(?:\.\d+)?%\.?$|\bthere is a discount of \d+(?:\.\d+)?%\.?$|^(?:the )?discount is \d+(?:\.\d+)?%\.?$", s):
            return _拒("價表：百分比句沒說套全部")
        吃 += 1
    線 = []          # (金額, 品)
    價 = {}          # 品頭 → 單價
    量 = []          # (數量, 品頭)
    單數 = set()
    預算 = None
    for s in 句們:
        s2 = re.sub(r"(?<![\w.])\d+(?:\.\d+)?%", " ", s)
        mb = re.search(r"(?i)\b(?:has|had|with) (?:a total of |only )?(\d+(?:\.\d+)?)(?: dollars)? to spend\b|\bbudget of (\d+(?:\.\d+)?)\b|\bgave (?:her|him|them) an? (\d+(?:\.\d+)?) bill\b|\bfrom (?:his|her|their) (\d+(?:\.\d+)?)\b|\bpays? with an? (\d+(?:\.\d+)?)(?: dollar)? bill\b", s2)
        if mb:
            if 預算 is not None:
                return _拒("價表：預算不只一個")
            預算 = _F(next(g for g in mb.groups() if g))
            吃 += 1
            s2 = s2[:mb.start()] + " " + s2[mb.end():]
        for c in re.split(r"(?i),? and (?=(?:a|an|the|\d|everything|there)\b)|, (?=(?:a|an|the|\d)\b)|; | and (?=[a-z ]+ (?:costs?|is|are|was|were) \d)", s2):
            c = c.strip(" .,")
            if not _數們(c):
                continue
            m1 = re.search(r"(?i)(?<![\w.])(\d+) ([a-z][a-z \-]*?) (?:at|for|priced at|costing) (\d+(?:\.\d+)?)(?: each| apiece| per [a-z]+)?$", c)
            m2 = re.search(r"(?i)\b(?:a|an|one) (\d+(?:\.\d+)?) ((?:pair of |set of )?[a-z][a-z \-]*)$", c)
            m3 = re.search(r"(?i)^(?:(?:[A-Z][a-z]+ )?(?:found out that |saw that )?)?(?:the |a |an )?(?:price of (?:a |an |the )?)?([a-z][a-z \-]*?)(?: (?:she|he|they) wanted)? (?:costs?|is|are|was|were|is priced at|are priced at|priced at|sells? for) (?:only )?(\d+(?:\.\d+)?)(?: each| apiece| per [a-z]+)?$", c)
            m4 = re.search(r"(?i)\bhas a combined cost of (\d+(?:\.\d+)?)$", c)
            m5 = re.search(r"(?i)\b(?:buy|buys|bought|need|needs|order|orders|purchase|purchases|purchased|get|gets)(?: to buy)? (\d+) ([a-z][a-z \-]*)$|^(\d+) ([a-z][a-z \-]*)$", c)
            if m1 and len(_數們(c)) == 2:
                線.append((_F(m1.group(1)) * _F(m1.group(3)), _品頭49(m1.group(2))))
                吃 += 2
            elif m4 and len(_數們(c)) == 1:
                線.append((_F(m4.group(1)), "其他"))
                吃 += 1
            elif m2 and len(_數們(c)) == 1:
                線.append((_F(m2.group(1)), _品頭49(m2.group(2))))
                吃 += 1
            elif m3 and len(_數們(c)) == 1:
                if re.fullmatch(r"(?i)(?:original |regular |full |sticker )?(?:price|cost)", m3.group(1).strip()):
                    品 = "_單件"                         # the original price is 90（問句點名的那一件）
                else:
                    品 = _品頭49(m3.group(1))
                if not 品 or 品 in _價泛49 or 品 in 價:
                    return _拒(f"價表：單價品名不清：{c}")
                價[品] = _F(m3.group(2))
                if 品 != "_單件" and not re.search(r"[a-z]s$|\bpairs? of\b", m3.group(1).strip().lower()):
                    單數.add(品)                         # The coach cost 2500（單數＝買了這一件）；small light bulbs cost 8（複數＝單價）
                吃 += 1
            elif m5 and len(_數們(c)) == 1:
                量.append((_F(m5.group(1) or m5.group(3)), _品頭49(m5.group(2) or m5.group(4))))
                吃 += 1
            else:
                return _拒(f"價表：讀不懂：{c}")
    if 吃 != len(_數們(全)):
        return _拒(f"價表：數字沒吃完 {吃}≠{len(_數們(全))}")
    用 = set()
    for n, 品 in 量:
        if 品 not in 價:
            return _拒(f"價表：{品} 沒有單價")
        線.append((n * 價[品], 品))
        用.add(品)
    if 量 and set(價) - 用:
        return _拒("價表：有單價沒用到")
    if not 量 and 價:
        if len(價) == 1 and not 線:
            (品, v0), = 價.items()
            if 品 != "_單件" and not re.search(rf"(?i)\b{re.escape(品)}", 問) and not re.search(r"(?i)\b(?:final|it)\b", 問):
                return _拒("價表：問句沒點名這件")
            線.append((v0, 品))
        elif set(價) == 單數:
            線 += [(v, 品) for 品, v in 價.items()]
        else:
            return _拒("價表：單價沒有數量")
    if not 線 or (len(線) < 2 and 率 == 1):
        return _拒("價表：項目太少")
    if len(線) > 1 and any(x[1] and re.search(rf"(?i)\b{re.escape(x[1])}", 問) for x in 線) and not re.search(r"(?i)\b(?:everything|all)\b", 問):
        return _拒("價表：問句只點名其中一項")
    小 = sum(x[0] for x in 線)
    合 = 小 * 率
    步 = ["短句：" + "＋".join(f"{x[1]} {x[0]}" for x in 線) + f"＝{小}"] + ([f"×{率}＝{合}"] if 率 != 1 else [])
    if 要剩:
        if 預算 is None:
            return _拒("價表：問剩下但沒有預算")
        v = 預算 - 合
        if v < 0:
            return _拒("價表：錢不夠")
        return _ok(v, 步 + [f"所求：{預算}−{合}＝{v}"])
    if 預算 is not None:
        return _拒("價表：有預算但問付多少")
    return _ok(合, 步 + [f"所求＝{合}"])


# ─────────────── 合計句·其餘分割（A1 第四十九任【新增】：#381 繼承缺口 其餘族）───────────────
_餘停49 = _停48 | {"are", "were", "is", "was", "will", "be", "been", "them", "it", "of", "that", "pair", "piece", "number", "total", "how", "many",
                 "much", "do", "does", "did", "use", "uses", "used", "she", "he", "they", "there", "have", "has", "had", "make", "made", "makes",
                 "rest", "remainder", "remaining", "other", "others", "combined", "same", "as", "than", "more", "fewer", "less", "time", "times",
                 "twice", "either", "or", "this", "those", "these", "its", "all", "each", "both", "also", "then", "if", "in", "today", "were",
                 "doe", "wa", "ha", "can", "could", "would", "should"}


def 其餘分割(q):
    """總量 T 分成幾部分（數字／T 的分數或百分比／K 倍、多 D 指回別部分／幾部分之和），其餘＝T−Σ；其餘可再平分給 either A or B。
    手拆（train-1832）：145 顆；足球 20；籃球＝足球＋5＝25；網球＝2×足球＝40；棒球＝足球＋10＝30 → 排球＝145−115＝30。
    （train-100）1/3、1/4、其餘；共 36 → 36×5/12＝15。（train-1343）1250；藍 540；其餘綠紫一樣多 → 710÷2＝355。
    綁定：總量句恰一個；每個數字都吃掉；指回要唯一；問句點名的部分要唯一；答案正整數。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if not re.search(r"(?i)\b(?:the rest|the remainder|the remaining|the others)\b", 全) or _數們(問):
        return None
    if not re.match(r"(?i)how many\b", 問) or re.search(r"(?i)\b(?:more|than|percent|percentage|each|left|now|average)\b", 問):
        return None
    if re.search(r"(?i)\b(?:left|gave|ate|sold|lost|broke|joined|arrived|went home|per|every|average|price|cost|\$)\b", 全.replace("will be sold", "")):
        return _拒("其餘：有事件／率")
    子們 = []
    for s in re.split(r"(?<=[.!?])\s+", 全):
        for c in re.split(r"(?i),? and (?=the rest|the remainder|(?:the |a )?\d|\d+/\d|[a-z]+ \d|[A-Z][a-z]+ [a-z]+ the (?:rest|remainder)\b)|, (?=\d|the rest|and )|; |,? while ", s.strip().rstrip(".")):
            c = re.sub(r"(?i)^(?:and|then|finally|next|also|if|but)\s+", "", c.strip(" ,"))
            if c:
                子們.append(c)
    def 標(片):
        return frozenset(w for w in _詞們(片) if w not in _餘停49 and not re.match(r"\d", w))
    T = None; T物 = None; 部 = []; 餘標 = None; 等分 = None; 吃 = 0
    for c in 子們:
        nums = _數們(c)
        if T is None and not re.search(r"(?i)\b(?:rest|remainder|remaining|others|more|fewer|less|times|twice|than|same)\b|%|/", c):
            m1 = re.search(r"(?i)\b(\d+) [a-z]+(?: [a-z]+)? with (\d+) ([a-z]+(?: of [a-z]+)?) each\b", c)
            if m1 and len(nums) == 2:
                T = _F(m1.group(1)) * _F(m1.group(2)); T物 = _幹(m1.group(3).split()[-1]); 吃 += 2
                continue
            m0 = re.search(r"(?i)(?<![\w./])(\d+) (?:pairs of |pieces of )?([a-z]+)", c)
            if m0 and len(nums) == 1:
                T = _F(m0.group(1)); T物 = _幹(m0.group(2)); 吃 += 1
                continue
        if re.search(r"(?i)\b(?:the rest|the remainder|the remaining|the others)\b", c):
            if nums or 餘標 is not None:
                return _拒(f"其餘：其餘句不合：{c}")
            me = re.search(r"(?i)\beither ([a-z]+) or ([a-z]+)\b", c)
            if me:
                等分 = (_幹(me.group(1)), _幹(me.group(2)))
                餘標 = frozenset(等分)
            else:
                mr = re.match(r"(?i)^(.*?)\b(?:picked|took|got|ate|made|has|have|received) the (?:rest|remainder)$", c)
                餘標 = 標(mr.group(1)) if mr else 標(re.sub(r"(?i)^.*?\bthe (?:rest|remainder|remaining|others)\b(?: of (?:the |her |his )?[a-z]+(?: (?:she|he|they) [a-z]+)?)?", "", c))
            if not 餘標:
                return _拒("其餘：其餘的名字讀不出")
            continue
        if 等分 and re.search(r"(?i)\bequal to\b|\bthe same as\b", c) and not nums:
            if not set(等分) <= set(_詞們(c)):
                return _拒("其餘：等分句不合")
            continue
        mf = re.match(r"(?i)^(?:.*?\b)?(\d+/\d+|\d+(?:\.\d+)?%)(?: of (?:the |them|its |her |his |their )?(?:[a-z]+)?)? (.+)$", c)
        if mf and len(nums) == 1:
            f = _F(mf.group(1).rstrip("%")) / 100 if mf.group(1).endswith("%") else _F(mf.group(1))
            部.append((標(mf.group(2)), ("分", f))); 吃 += 1
            continue
        md = re.search(r"(?i)\b(\d+) (more|fewer|less) ([a-z]+(?: [a-z]+)?) than (?:the )?([a-z]+(?: [a-z]+)?)$", c)
        if md and len(nums) == 1:
            D = _F(md.group(1)) * (-1 if md.group(2).lower() != "more" else 1)
            部.append((標(md.group(3)), ("加", 標(md.group(4)), D))); 吃 += 1
            continue
        mk = re.search(r"(?i)\b(?:(\d+(?:\.\d+)?) times|twice) as many ([a-z]+(?: [a-z]+)?) as (?:the )?([a-z]+(?: [a-z]+)?)$", c)
        mk2 = re.search(r"(?i)^(?:(\d+(?:\.\d+)?) times|twice) the number of ([a-z]+(?: [a-z]+)?) (?:were|are) ([a-z]+(?: [a-z]+)?)$", c)
        if mk and len(nums) <= 1:
            部.append((標(mk.group(2)), ("倍", 標(mk.group(3)), _F(mk.group(1) or 2)))); 吃 += 1 if mk.group(1) else 0
            continue
        if mk2 and len(nums) <= 1:
            部.append((標(mk2.group(3)), ("倍", 標(mk2.group(2)), _F(mk2.group(1) or 2)))); 吃 += 1 if mk2.group(1) else 0
            continue
        ms = re.search(r"(?i)\bthe same number of ([a-z]+(?: [a-z]+)?) as the ([a-z]+) and (?:the )?([a-z]+)(?: [a-z]+)? combined$", c)
        if ms and not nums:
            部.append((標(ms.group(1)), ("和", 標(ms.group(2)), 標(ms.group(3)))))
            continue
        mo = re.search(r"(?i)\b(\d+) on each of (\d+) ([a-z]+)$", c)
        if mo and len(nums) == 2:
            部.append((標(c[:mo.start()]), ("數", _F(mo.group(1)) * _F(mo.group(2))))); 吃 += 2
            continue
        if re.search(r"(?i)\beach\b|\bcouples?\b|\bfamil(?:y|ies)\b|\bteams?\b|\bboxes\b|\bbags\b|\bpacks?\b|\bdozens?\b", c) or \
                (re.search(r"(?i)\bpairs?\b", c) and T物 != "pair" and not re.search(r"(?i)\bpairs\b", 子們[0] + " " + 全[:60])):
            return _拒(f"其餘：部分句有每／組（要乘）：{c}")
        mn = re.match(r"(?i)^(.*?)(?<![\w./])(\d+) (.*)$", c)
        if mn and len(nums) == 1:
            名 = 標(mn.group(3)) or 標(mn.group(1))
            部.append((名, ("數", _F(mn.group(2))))); 吃 += 1
            continue
        if nums or re.search(r"(?i)\b(?:times|twice|more|fewer|less|than)\b", c):
            return _拒(f"其餘：讀不懂：{c}")
    if T is None or 餘標 is None or not 部 or 吃 != len(_數們(全)):
        return _拒(f"其餘：缺總量／其餘／數字沒吃完 {吃}≠{len(_數們(全))}")
    T標 = {T物} if T物 else set()
    部 = [(frozenset(set(n) - T標), v) for n, v in 部]
    if any(not n for n, _ in 部) or len({n for n, _ in 部}) != len(部):
        return _拒("其餘：部分名字重複或空")
    值 = {}
    def 找(標0):
        標0 = frozenset(set(標0) - T標)
        候 = [n for n, _ in 部 if n == 標0] or [n for n, _ in 部 if 標0 and 標0 <= n]
        return 候[0] if len(候) == 1 else None
    for _ in range(len(部) + 1):
        for n, v in 部:
            if n in 值:
                continue
            if v[0] == "數":
                值[n] = v[1]
            elif v[0] == "分":
                值[n] = v[1] * T
            elif v[0] in ("加", "倍"):
                r = 找(v[1])
                if r is None:
                    return _拒("其餘：指回不唯一")
                if r in 值:
                    值[n] = 值[r] + v[2] if v[0] == "加" else 值[r] * v[2]
            elif v[0] == "和":
                a, b = 找(v[1]), 找(v[2])
                if a is None or b is None:
                    return _拒("其餘：和的指回不唯一")
                if a in 值 and b in 值:
                    值[n] = 值[a] + 值[b]
    if len(值) != len(部):
        return _拒("其餘：解不出")
    餘 = T - sum(值.values())
    if 餘 <= 0:
        return _拒("其餘：不合理")
    qw = set(_詞們(問)) - _餘停49 - T標
    全詞 = set(_詞們(全))
    if any(w not in 全詞 and _動幹(w) not in {_動幹(x) for x in 全詞} for w in qw):
        return _拒("其餘：問句有前文沒出現的詞（換容器／換物）")
    中餘 = len(qw & set(餘標))
    中部 = [n for n in 值 if len(qw & set(n)) >= 中餘]
    if 中餘 and not 中部:
        v = 餘 / 2 if 等分 else 餘
        if 等分 and len(qw & set(等分)) != 1:
            return _拒("其餘：等分問句不合")
    else:
        return _拒("其餘：問句點名不是其餘")
    if not _整(v):
        return _拒("其餘：不整")
    return _ok(v, [f"短句：總 {T}", "部分：" + "、".join(f"{'/'.join(sorted(n))} {x}" for n, x in 值.items()), f"其餘＝{T}−{sum(值.values())}＝{餘}" + ("，平分兩類" if 等分 else ""), f"所求＝{v}"])


# ─────────────── 部分比例·分數鏈（A1 第四十九任【新增】：#381 繼承缺口 比例鏈／百分比補集族）───────────────
def 分數鏈(q):
    """整體 N（恰一個數）→ 一層一層的分數／百分比（of these／of the 紅的 → 上一層；沒寫 of → 整體）＋ the rest／the other 1/2（補集）
    → 問某一層（問句有 not／non- → 那層在母層裡的補集）。
    手拆（train-2257）：4000；3/4 紅 → 3000；紅的 1/4 椰子 → 750。（train-2402）39 的 1/3 參加 → 沒參加＝39×2/3＝26。
    （train-1510）50 人；60% 男、其餘女 → 女 20；女的一半 junior → 10。
    綁定：恰一個整數 N；每個分數子句都要讀出「指回誰」；問句要唯一對到一層；答案正整數。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if _數們(問) or not re.match(r"(?i)how many\b", 問):
        return None
    if re.search(r"(?i)\b(?:more|than|times|twice|each|per|every|left|gave|sold|ate|lost|added|another|additional|then|after|before|average|cost|price)\b|\$", 全 + " " + 問):
        return None
    數 = _數們(全)
    整 = [x for x in 數 if "/" not in x and not re.search(rf"(?<![\w./]){re.escape(x)}%", 全)]
    分s = [x for x in 數 if x not in 整]
    if len(整) != 1 or not 分s or len(數) != len(整) + len(分s):
        return None
    N = _F(整[0])
    mN = re.search(rf"(?<![\w./]){re.escape(整[0])} ([a-z]+)", 全)
    if not mN:
        return None
    根物 = _幹(mN.group(1))
    if re.search(rf"(?i)(?<![\w./]){re.escape(整[0])} [a-z]+ (?:are|were|is|was)\b", 全):
        return _拒("分數鏈：唯一的整數是某一部分（20 students are girls），不是整體")
    if re.search(r"(?i)\b(?:not|never|no|none)\b|n't\b", 全):
        return _拒("分數鏈：陳述裡有否定（don't come），正反不收")
    if os.environ.get("A1五十三") != "0":
        # A1 第五十三任【改動】（主 agent 急件，NIM 第九輪 對戰合計-反#1：Oscar claimed one-third the wins that Priya achieved. Some matches concluded in a tie. 舊答 12）：
        # ①分數後面接「the X that 人名 V」／「人名's X」＝跟另一個人的量比（關係），不是整體的一部分 → 拒；
        # ②有「some／a few／a portion … tie／draw」這種數量沒給的部分 → 整體扣不掉它 → 拒
        if re.search(r"(?i)(?:\d+/\d+|\d+(?:\.\d+)?%)\s+(?:of\s+)?(?:the\s+[a-z]+\s+(?:that|which)\s+[A-Z][a-z]+|[A-Z][a-z]+'s\b)", 全):
            return _拒("分數鏈：分數指的是別人的量（關係），不是整體的一部分")
        if re.search(r"(?i)\b(?:some|a few|several|a portion|a number|part|others?|the rest)\b[^.]*\b(?:tie|ties|tied|draw|draws|drawn|stalemate|stalemates)\b", 全):
            return _拒("分數鏈：有數量沒給的部分（平手），整體扣不出")
    停 = _餘停49 | {"doe", "how", "many", "field", "class", "jar", "team", "all", "kind", "kinds", "both", "number", "assuming", "proportion",
                  "correct", "exactly", "in", "the", "a", "an"}
    def 詞(片):
        return {w for w in _詞們(片) if w not in 停 and not re.match(r"\d", w)}
    節 = [{"母": None, "f": Fraction(1), "詞": {根物}, "名": "整體"}]      # 節點：母、占母的分數、屬性詞
    整句 = next((s for s in 陳 if re.search(rf"(?<![\w./]){re.escape(整[0])}\b", s)), "")
    子們 = []
    for s in 陳:
        for c in re.split(r"(?i),? and (?=(?:the rest|the other|\d|1/\d))|, (?=\d)|; ", s.strip().rstrip(".")):
            if not c.strip():
                continue
            if 子們 and re.match(r"(?i)^of (?:the |those |these )?[a-z ]+$", 子們[-1]) and re.match(r"\d", c.strip()):
                子們[-1] += ", " + c.strip()             # Of the students that play sports, 12.5% play soccer（前置 of 接回）
            else:
                子們.append(c.strip())
    def 找節(片):
        w = 詞(片)
        if not w or w <= {根物} or re.search(rf"(?<![\w./]){re.escape(整[0])}\b", 片):
            return 0
        候 = [i for i, x in enumerate(節) if i and x["詞"] and (x["詞"] & w)]
        if not 候 and 根物 in w and w <= set(_詞們(整句)):
            return 0                                      # of the jelly beans（整體句裡的名詞＋修飾）→ 整體；of the French stamps（修飾不在整體句）→ 不明
        return 候[0] if len(候) == 1 else None
    for c in 子們:
        mpre = re.match(r"(?i)^of (?:the |those |these )?(.+?), (?=\d)", c)
        前母 = None
        if mpre:                                          # Of the students that play sports, 12.5% play soccer
            前母 = 找節(mpre.group(1))
            if 前母 is None:
                return _拒(f"分數鏈：前置 of 指回不明：{c}")
            c = c[mpre.end():]
        mf = re.search(r"(?<![\w.])(\d+/\d+|\d+(?:\.\d+)?%)", c)
        mr = re.search(r"(?i)\b(?:the rest|the remainder|the other(?: 1/2| ones)?)\b(?: (?:are|were|is|was))? (.+)$", c)
        if mr and (not mf or re.search(r"(?i)\bthe other (?:1/2|\d+/\d+|\d+(?:\.\d+)?%)", c)):
            if len(節) < 2:
                return _拒("分數鏈：其餘前面沒有分數")
            兄 = 節[-1]
            同母 = [x for x in 節 if x["母"] == 兄["母"]]
            節.append({"母": 兄["母"], "f": 1 - sum(x["f"] for x in 同母), "詞": 詞(mr.group(1)), "名": mr.group(1)})
            continue
        if not mf:
            if _數們(c):
                continue                                    # 整體句
            continue
        f = _F(mf.group(1).rstrip("%")) / 100 if mf.group(1).endswith("%") else _F(mf.group(1))
        if not 0 < f < 1:
            return _拒("分數鏈：分數不在 0～1")
        後 = c[mf.end():]
        mo = re.match(r"(?i)\s*(?:of )?(these|those|them|that number|this number)\b(.*)$", 後)
        mo2 = re.match(r"(?i)\s*(?:of )?(?:the |all |all the |a [a-z]+ of \d+ )?([a-z]+(?: [a-z]+){0,2}?) (are|were|is|was|have|had|took|came|got|went|did|play|plays|played|like|liked)\b(.*)$", 後)
        if mo:
            if mo.group(1).lower() in ("these", "those") and len(節) > 1:
                母 = len(節) - 1
            else:
                母 = 0
            屬 = mo.group(2)
        elif mo2:
            母 = 找節(mo2.group(1))
            if 母 is None:
                return _拒(f"分數鏈：指回不明：{c}")
            屬 = mo2.group(2) + mo2.group(3)
        else:
            if len(節) > 1 and 前母 is None and not re.search(r"(?i)\b(?:is|are|was|were)\s*$", c[:mf.start()]):
                return _拒(f"分數鏈：第二層以後沒寫指回誰：{c}")
            母 = 0
            屬 = 後
        if 前母 is not None:
            if mo or mo2:
                return _拒(f"分數鏈：前置 of 又有 of：{c}")
            母 = 前母
        w = 詞(屬) - 節[母]["詞"]
        if not w:
            return _拒(f"分數鏈：屬性讀不出：{c}")
        節.append({"母": 母, "f": f, "詞": w, "名": 屬.strip()})
    if len(節) < 2:
        return None
    for i, x in enumerate(節):
        if i and x["f"] <= 0:
            return _拒("分數鏈：其餘不合理")
    def 值(i):
        v = N
        while i:
            v *= 節[i]["f"]
            i = 節[i]["母"]
        return v
    def 路詞(i):
        s = set()
        while i:
            s |= 節[i]["詞"]
            i = 節[i]["母"]
        return s
    否 = bool(re.search(r"(?i)\b(?:not|n't|non)\b|\bnon-", 問))
    qw = 詞(問) - {"not", "non", "did", "do"}
    if not qw:
        return _拒("分數鏈：問句沒點名")
    分 = [(len(qw & 路詞(i)), -len(路詞(i) - qw), i) for i in range(1, len(節))]
    最 = max(分)
    if 最[0] == 0 or sum(1 for x in 分 if x[:2] == 最[:2]) != 1:
        return _拒("分數鏈：問句對不到唯一一層")
    i = 最[2]
    其他層詞 = set().union(*(x["詞"] for j, x in enumerate(節) if j and j != i)) - 路詞(i)
    if any(w not in set(_詞們(全)) or w in 其他層詞 for w in qw - 路詞(i) - {根物}):
        return _拒("分數鏈：問句有沒讀到的詞")
    v = 值(i)
    if 否:
        兄弟 = [j for j in range(1, len(節)) if 節[j]["母"] == 節[i]["母"]]
        if len(兄弟) != 1:
            return _拒("分數鏈：補集有兄弟層")
        v = 值(節[i]["母"]) - v if 節[i]["母"] else N - v
    if not _整(v):
        return _拒("分數鏈：不整")
    return _ok(v, [f"短句：整體 {N} {根物}"] + [f"{x['名']}：占上一層 {x['f']}" for x in 節[1:]] + [f"所求：{'不是 ' if 否 else ''}{節[i]['名']}＝{v}"])


# ─────────────── 總量分配·倍數總額平分、率乘量·硬幣帳（A1 第四十九任【新增】：錯題公開區 主 agent :47 手拆 train-3498／2413）───────────────
_時背49 = r"(?<![\w./])\d+ (?:weeks?|days?|months?|years?|hours?) (?:after|before|ago|later|earlier)\b"


def 倍數總額平分(q):
    """總額用倍數定（X 加了 a，使總額＝K 倍 X 出的）→ 其他 N 人平分其餘：每人＝(K·a−a)÷N。
    手拆（train-3498，主 agent :47）：總額 3×30＝90；朋友合計 90−30＝60；每人 60÷3＝20。three weeks after＝背景時間（不吃）。
    綁定：making the total … K times as much as X contributed；N 人 equal；問 each；其餘數字只准是背景時間（N weeks after）。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    mk = re.search(r"(?i)\bmaking the (?:total|whole|entire)(?: [a-z]+)? (?:(\d+(?:\.\d+)?) times|twice|triple) (?:as much as|what|the amount) ([A-Z][a-z]+) (?:contributed|added|gave|put in|donated|paid)\b", 全)
    if not mk:
        return None
    X = mk.group(2)
    ma = re.search(rf"\b{X} (?:added|contributed|gave|put in|donated|paid|chipped in) (\d+(?:\.\d+)?)\b", 全)
    mN = re.search(r"(?i)\b(\d+) ([a-z]+) (?:decided to |agreed to |each |all )?(?:contribute|chip in|pay|donate|give|put in)[^.]*?\bequal(?:ly| amount| share)?\b", 全)
    if not ma or not mN:
        return _拒("倍數總額：讀不出 X 出的錢或平分人數")
    if not re.search(r"(?i)\beach\b", 問) or _數們(問):
        return _拒("倍數總額：問句不是每人")
    if _幹(mN.group(2)) not in {_幹(w) for w in re.findall(r"[a-z]+", 問.lower())}:
        return _拒("倍數總額：問句的人對不上")
    背 = len(re.findall(_時背49, 全))
    K = _F(mk.group(1)) if mk.group(1) else (2 if "twice" in mk.group(0).lower() else 3)
    用 = 2 + (1 if mk.group(1) else 0) + 背
    if 用 != len(_數們(全)):
        return _拒(f"倍數總額：數字沒吃完 {用}≠{len(_數們(全))}")
    a, N = _F(ma.group(1)), _F(mN.group(1))
    總 = K * a
    v = (總 - a) / N
    if v <= 0:
        return _拒("倍數總額：不合理")
    return _ok(v, [f"短句：總額＝{K}×{a}（{X} 出的）＝{總}", f"其他人合計＝{總}−{a}＝{總 - a}", f"所求：每人＝{總 - a}÷{N}＝{v}"])


def _幣值49():
    """知識庫\\換算.json 的硬幣（penny／nickel／dime／quarter）→ 美分（不在程式裡寫死面值）。"""
    try:
        import json as _json
        d = _json.load(open(os.path.join(HERE, "知識庫", "換算.json"), encoding="utf-8"))
    except Exception:
        return {}
    表 = d if isinstance(d, list) else next((v for v in d.values() if isinstance(v, list)), [])
    out = {}
    for x in 表:
        if not isinstance(x, dict):
            continue
        詞 = [w.lower() for w in x.get("詞", [])]
        換 = x.get("換算", {})
        if 換.get("單位") == "cent" and any(w in ("penny", "nickel", "dime", "quarter") for w in 詞):
            for w in 詞:
                out[_幹(w) if w != "pennies" else "penny"] = _F(換["值"])
    return out


def 硬幣帳(q):
    """硬幣數量（K times as many A as B 關係＋錨點 had N B＋找到 N 個／K 倍她當時有的）→ 總值（in cents／in dollars；面值查 知識庫\\換算.json）。
    手拆（train-2413，主 agent :47）：nickel 起 20（問句尾 if she had 20 nickels before 回填）；dime＝3×20＝60；
    找到 2 倍「她當時有的 nickel」＝40 → nickel 60；值＝60×10＋60×5＝900 分＝9 元。
    綁定：每句都要讀懂、數字全吃、錨點至少一個、解唯一；有花掉／給出 → 拒；問句要說 dollars 或 cents。"""
    import sympy as sp
    幣 = _幣值49()
    if not 幣:
        return None
    t = 正48(q)
    t = re.sub(r"(?i)\btwice\b", "2 times", t)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    if not re.search(r"(?i)\b(?:value|how much money|worth|in dollars|in cents)\b", 問):
        return None
    全文 = " ".join(s.strip().rstrip(".") + "." for s in 陳) + " " + 問
    句們 = [s.strip(" ,.?") for s in re.split(r"(?<=[.?])\s+|,\s*(?=if\b|and takes\b|what\b|how\b)", 全文) if s.strip(" ,.?")]
    符 = {}

    def 號(w):
        k = _幹(w)
        if k == "pennie":
            k = "penny"
        if k not in 幣:
            return None
        符.setdefault(k, sp.Symbol(k, positive=True))
        return k
    關 = []; 錨 = []; 事 = []; 問句 = None; 吃 = 0
    for s in 句們:
        if re.match(r"(?i)^(?:what|how)\b", s):
            問句 = s
            continue
        m = re.search(r"(?i)\bhas (\d+(?:\.\d+)?) times as many ([a-z]+) as ([a-z]+)$", s)
        if m and 號(m.group(2)) and 號(m.group(3)):
            關.append((號(m.group(2)), _F(m.group(1)), 號(m.group(3)))); 吃 += 1
            continue
        m = re.search(r"(?i)\b(?:had|has) (\d+) ([a-z]+)(?: before .+)?$", s)
        if m and 號(m.group(2)):
            錨.append((號(m.group(2)), _F(m.group(1)))); 吃 += 1
            continue
        m = re.search(r"(?i)\b(?:finds|found|gets|got|receives|received|is given|was given) (\d+(?:\.\d+)?) times as many ([a-z]+) as (?:she|he|they) (?:has|had|have)\b", s)
        if m and 號(m.group(2)):
            事.append((號(m.group(2)), "倍", _F(m.group(1)))); 吃 += 1
            continue
        m = re.search(r"(?i)\b(?:finds|found|gets|got|receives|received) (\d+) (?:more )?([a-z]+)\b", s)
        if m and 號(m.group(2)):
            事.append((號(m.group(2)), "加", _F(m.group(1)))); 吃 += 1
            continue
        if re.search(r"(?i)^and takes them\b|^takes them\b", s) and not _數們(s):
            continue
        if _數們(s) or re.search(r"(?i)\b(?:gave|gives|spent|spends|lost|loses|used|uses|ate|sold|buys|bought)\b", s):
            return _拒(f"硬幣帳：讀不懂：{s}")
    if 問句 is None or 吃 != len(_數們(全文)) or not 錨:
        return _拒("硬幣帳：數字沒吃完或沒有錨點")
    eqs = [sp.Eq(符[a], K * 符[b]) for a, K, b in 關] + [sp.Eq(符[c], n) for c, n in 錨]
    sol = sp.solve(eqs, list(符.values()), dict=True)
    if len(sol) != 1 or len(sol[0]) != len(符):
        return _拒("硬幣帳：解不唯一")
    量 = {k: Fraction(str(sol[0][s])) for k, s in 符.items()}
    步 = ["起：" + "、".join(f"{k} {v}" for k, v in 量.items())]
    for c, 型, k in 事:
        加 = k * 量[c] if 型 == "倍" else k
        量[c] += 加
        步.append(f"{c} ＋{加} → {量[c]}")
    分 = sum(量[c] * 幣[c] for c in 量)
    if re.search(r"(?i)\bdollars?\b", 問句):
        v = 分 / 100
    elif re.search(r"(?i)\bcents?\b", 問句):
        v = 分
    else:
        return _拒("硬幣帳：問句沒說單位")
    return _ok(v, ["短句：" + "；".join(步), "值：" + "＋".join(f"{量[c]}×{幣[c]}" for c in 量) + f"＝{分} 分", f"所求＝{v}"])


# ─────────────── A1 第五十任【新增】：NIM 第四輪 A1 拒 142 診斷後補的通用說法（37 個說法都拒時才試；掛在原本 10 族底下）───────────────
# 前 10 群（動詞類 × 句型骨架）→ 說法：
#   單帳鏈：帳外句濾除（別物事件／第三人轉手＝帳外句，拿掉再整條 A1 鏈重讀）、關係流出（容器起點 N 箱×M＋給 A 比給 B 多 D＋B 拿 N）
#   關係網通用：問差說法（By how many … surpass／exceed、How much larger is A's … than B's）、指回代換（than she did／than him／the red one／his brother）、
#              共同時段（over 3 years … during that same timeframe＝同一段時間，不是量）
#   率乘量：帳後每件（收藏帳合計 × 每件幾分鐘）、率日時數（每小時／每秒 R × 每天 D 小時／分 × N 天／週；多段工時合計 × 時薪）
#   部分比例：百分比分割差（P1%、P2%、其餘＋總數 N → 差／某類）、百分比問部分（總數−各人＝其餘 → 佔幾 %；兩方 A、B → A 佔幾 %）
#   合計句：總額反推單價（已知價品項＋N 件同價＋總額 → 每件）
# 開關：環境變數 A1五十=0 → 回到第四十九任；--不要A1五十樣板；--不要A1四十七<說法名或族名>。
_我50 = "A1線第五十任"
_深50 = [0]


def 全關50():
    return "--不要A1五十樣板" in sys.argv or os.environ.get("A1五十") == "0"


def _句們50(q):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-Z$\d])", q.strip()) if x.strip()]


def _子解50(q2):
    """改寫後的題目整條重讀（英文讀解.解，含全部 A1 鏈）；子問題裡不再進本任說法（防遞迴）。推測／拒 → None。"""
    if _深50[0]:
        return None
    _深50[0] = 1
    try:
        import 英文讀解 as E
        存 = list(getattr(E, "_末w", []) or [])
        try:
            r = E.解(q2)
        except Exception:
            r = None
        finally:
            if hasattr(E, "_末w"):
                E._末w[:] = 存
    finally:
        _深50[0] = 0
    if not r or r.get("status") != "ok" or r.get("推測") or r.get("value") is None:
        return None
    return r


def _名們50(s):
    return [w for w in re.findall(r"\b[A-Z][a-z]+\b", s) if w.lower() not in _停名 and not re.fullmatch(_期, w.lower())]


# ── 單帳鏈·帳外句濾除 ──
def 帳外句濾除(q):
    """帳外句＝跟所問的帳沒關係的事件句，拿掉後整題重讀（使用者 02:53「往前找到段首」同精神：先確認句子屬於誰的帳）。
    ① 別物事件：句子裡每個數後面的物都是「孤物」（整題只出現這一次、不是所求物、跟題目裡別的名詞都沒有類屬關係），
       例 Maria has 36 chickens. Yesterday she spilled some feed and dropped 7 eggs. … → eggs 句拿掉。
    ② 第三人轉手：別人（His classmate／Her cousin）把東西給了「只出現這一次、問句沒點名」的人（Jake）→ 不是帳主的帳。
    拿掉後重讀還是拒 → 拒（換物反例 She got 3 pebbles wrong 拿掉就缺資料，自然拒）。首句、問句、含 each／per／%／than／of them 的句子不拿。
    【爭議，預設關】外池判 M1250：既有反例卡 A1四十三-時序帳-反物（lost 4 pebbles）、A1四十-剩餘鏈-反人（gave Tom）期望「拒」（換物／換人＝題目被改壞），
    NIM 第四輪同型題標答卻當無關句（27／6）→ 兩種合理讀法＝爭議題（使用者 12-03 09:37／12-04 02:28），登記 白板\\待使用者解題.md，不上主答欄。
    （上兩行是第五十任當時的狀態，已被下面的裁定取代。）
    A1 第五十二任：主 agent 12-04 14:0x 正式裁定預設開（判斷紀錄：變形卡 拒→對 17、錯→對 7、新錯 0），A1五十帳外句=0 關。
    A1 第五十一任【改動】：主 agent 12-04 11:0x 裁定（判斷紀錄）帳外句＝GSM 慣例的干擾句 → 預設開；A1五十帳外句=0 關。
    略過的數字標【未用：干擾】寫進通報欄（12-03 07:53「數字都要用到只做檢查、改通報」）。
    問句對象不明（問句沒點名、只有代名詞）時不拿第三人轉手句 → 維持拒（代名詞可能指那個第三人）。"""
    if _深50[0] or os.environ.get("A1五十帳外句") == "0":
        return None
    s = _句們50(q)
    if len(s) < 3 or "?" not in s[-1]:
        return None
    問 = s[-1]
    A42 = _A46()._A42()
    X = A42.問物(問)
    if not X or X == "$":
        return None
    if re.search(r"\$|\bdollars?\b|\bcents?\b|\bmoney\b", q):
        return None
    全 = " ".join(s)
    計 = {}
    for w in re.findall(r"[A-Za-z]+", 全):
        if len(w) > 2:
            計[A42._單(w)] = 計.get(A42._單(w), 0) + 1
    問名 = set(_名們50(re.sub(r"^\W*[A-Za-z]+", "", 問)))
    帳主名 = 問名 | set(_名們50(s[0])[:1])
    拿 = []
    for i, st in enumerate(s[:-1]):
        if i == 0:
            continue
        if re.search(r"(?i)%|\bpercent\b|\beach\b|\bper\b|\bevery\b|\btimes\b|\bthan\b|\bas many\b|\bof (?:them|it|those|these|the)\b|\bhalf\b|\d/\d|\bif\b|\bremaining\b|\bleft\b|\brest\b", st):
            continue
        ns = re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", st)
        if not ns:
            continue
        # ② 第三人轉手
        m = re.match(r"^(?:(?:His|Her|Their|The) [a-z]+(?: [A-Z][a-z]+)?|[A-Z][a-z]+) (?:gave|handed|passed|sent|lent|mailed|tossed|threw) ([A-Z][a-z]+) (?:another |an extra |extra |more )?\d+(?: (?:extra|more))? [a-z]+(?: [a-z]+)?\.?$", st)
        if m and 帳主名 and 問名:      # A1五十一：問句只有代名詞＝對象不明 → 不拿
            給者名 = set(_名們50(st.split(" ")[0] + " " + st.split(" ")[1])) - {m.group(1)}
            收 = m.group(1)
            if 收 not in 帳主名 and 計.get(A42._單(收), 0) == 1 and not (給者名 & 帳主名):
                拿.append(st)
                continue
        # ① 別物事件（只收事件句；狀態句 Ava has 9 stickers 可能是被比較的錨點，換物反例 → 不拿）
        if re.search(r"(?i)\b(?:has|have|had|owns|own|owned|keeps|kept|holds|is|are|was|were|contains)\b (?:only |about |exactly )?\d", st):
            continue
        # 外池兩臂（M1250）抓到 物們 會把動詞當物（2 more owls joined them → them；4 died → died）→ 改嚴：
        # 每個數字前面緊接一個事件動詞（dropped／lost／misplaced／spilled／broke／drank…），後面緊接一個名詞（不是 more／are／-ed／-ing）。
        物s = []
        for mm in re.finditer(r"(?<![\w./])(\d+(?:\.\d+)?)(?![\w/]) ([a-z]+)", st):
            前 = st[:mm.start()].rstrip().split(" ")[-1].lower() if st[:mm.start()].strip() else ""
            詞 = mm.group(2).lower()
            if 前 not in ("dropped", "lost", "misplaced", "spilled", "broke", "drank", "ate", "burned", "tore", "cracked", "smashed") or \
                    詞 in ("more", "extra", "other", "of", "are", "were", "is", "was", "times", "each", "them", "it") or re.search(r"(?:ed|ing|ly)$", 詞) or \
                    (os.environ.get("A1五十九") != "0" and 詞 in ("in", "on", "at", "into", "onto", "from", "to", "by", "along", "near", "under", "over",
                                                                "behind", "inside", "outside", "while", "and", "as", "during", "down", "off", "out", "of")):
                # A1 第五十九任【改動】（主 agent 轉 使用者規則十三：Nina … dropped 3 in the sand 被當帳外句拿掉，答 18，應 15）：
                #   數後面直接接介系詞＝名詞省略、指的就是帳上的物（dropped 3 [seashells] in the sand）→ 不是別物事件，不拿。A1五十九=0 → 舊路。
                物s = []
                break
            物s.append(frozenset({A42._單(詞)}))
        if len(物s) != len(ns):
            continue
        名詞 = {x for j, t in enumerate(s) if j != i for a in A42.物們(t, 含境=True) for x in a}
        名詞 |= {A42._單(w) for j, t in enumerate(s) if j != i for w in re.findall(r"(?i)\b(?:the|his|her|their|a|an|of|some|all|other) ([a-z]{3,})", t)}
        孤 = True
        for a in 物s:
            if "$" in a or any(A42._同快查(x, X) or A42._同快查(X, x) for x in a) or any(計.get(x, 0) >= 2 for x in a) or \
                    any(A42._量綱.get(x) for x in a) or any(_同物(x, X) for x in a):
                孤 = False; break
            if any(A42._同快查(x, w) or A42._同快查(w, x) for x in a for w in 名詞 if w not in a):
                孤 = False; break
        if 孤:
            拿.append(st)
    if not 拿:
        return None
    q2 = " ".join(x for x in s if x not in 拿)
    r = _子解50(q2)
    if r is None or Fraction(r["value"]) <= 0:
        return _拒("帳外句：拿掉後重讀仍拒（或答非正）")
    o = _ok(r["value"], [f"帳外句（跟所問的帳無關，拿掉）：{x}" for x in 拿] + ["改寫後重讀：" + q2] + [str(x) for x in r.get("過程", [])][-6:])
    o["通報"] = [*(r.get("通報") or ())] + [f"【未用：干擾】數字 {n}（帳外句：{x}）" for x in 拿 for n in re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", x)]
    return o


# ── 單帳鏈·關係流出 ──
_出動50 = r"handed|gave|sold|lent|passed|mailed|sent|donated|loaned|shipped"


def 關係流出(q):
    """容器起點（packed 4 bags … with 12 marbles in each bag＝48）＋兩筆流出用關係連起來（handed Leo 6 more than she handed to Tom）＋
    其中一筆的錨點（If Tom received 7）→ 剩下＝起點−(B＋(B±D))。手拆：48−(7＋13)＝28。"""
    s = _句們50(正(q))
    if len(s) < 3:
        return None
    問 = s[-1]
    陳 = s[:-1]
    mq = re.match(r"(?i)^if (.+?), (how many .+)$", 問)
    if mq:
        陳 = 陳 + [mq.group(1)]
        問 = mq.group(2)
    if not re.search(r"(?i)\b(?:left|remain\w*|still)\b", 問) or len(陳) != 3:
        return None
    m0 = re.fullmatch(r"(?i)(?:.+?) (?:packed|filled|arranged|stocked|loaded|stacked|put|placed|lined|set out|prepared) (\d+) ([a-z]+)(?: of [a-z]+(?: [a-z]+)?)? (?:with|holding|containing) (\d+) ([a-z]+(?: [a-z]+)?) (?:in|on|inside|per) (?:each|every) ([a-z]+)\.?", 陳[0])
    if not m0 or (_頭(m0.group(2)) != _頭(m0.group(5)) and _頭(m0.group(2))[:4] != _頭(m0.group(5))[:4]):      # shelves／shelf
        return _拒("關係流出：起點不是 N 容器×每個 M")
    物 = m0.group(4)
    起 = int(m0.group(1)) * int(m0.group(3))
    m1 = re.fullmatch(rf"(?i)(?:she|he|they|it|the [a-z]+|[A-Z][a-z]+) ({_出動50}) ([A-Z][a-z]+) (\d+) (more|fewer) ([a-z]+(?: [a-z]+)?) than (?:she|he|they|it) (?:did|{_出動50})(?: to)? ([A-Z][a-z]+)\.?", 陳[1])
    if not m1:
        return _拒("關係流出：關係句不合")
    A, D, 向, 物1, B = m1.group(2), int(m1.group(3)), m1.group(4).lower(), m1.group(5), m1.group(6)
    m2 = re.fullmatch(r"(?i)([A-Z][a-z]+) (?:received|got|bought|borrowed|took|collected|was given|was handed|was sold|was lent) (\d+) ([a-z]+(?: [a-z]+)?)\.?", 陳[2])
    if not m2 or A == B:
        return _拒("關係流出：錨點句不合")
    for w in (物1, m2.group(3)):
        if not (_同物(w, 物) or _頭(w).split()[-1] in _頭(物) or _頭(物).split()[-1].endswith(_頭(w).split()[-1])):
            return _拒("關係流出：物對不上")
    mq2 = re.match(r"(?i)how many ([a-z]+(?: [a-z]+)?) ", 問)
    if not mq2 or not (_同物(mq2.group(1), 物) or _頭(mq2.group(1)).split()[-1] == _頭(物).split()[-1]):
        return _拒("關係流出：問的物不對")
    N = int(m2.group(2))
    if m2.group(1) == B:
        b, a = N, N + D if 向 == "more" else N - D
    elif m2.group(1) == A:
        a, b = N, N - D if 向 == "more" else N + D
    else:
        return _拒("關係流出：錨點的人不在關係裡")
    v = 起 - a - b
    if a < 0 or b < 0 or v < 0:
        return _拒("關係流出：負")
    return _ok(v, [f"短句：起點＝{m0.group(1)}×{m0.group(3)}＝{起}", f"流出：{B}＝{b}；{A}＝{B}{'＋' if 向 == 'more' else '−'}{D}＝{a}", f"所求：剩＝{起}−{a}−{b}＝{v}"])


# ── 關係網通用·問差說法／指回代換／共同時段（改寫後交回 關係網通用）──
def _去所有格50(t):
    t = t.strip()
    t = re.sub(r"(?i)^(?:the )", "", t)
    m = re.fullmatch(r"([A-Z][a-z]+)(?:'s?(?: [a-z]+){0,2})?", t)
    return m.group(1) if m else None


def _同位50(t):
    """同位語：His sister Emma／Her friend Marcus／Her assistant Marco＝Emma、Marcus、Marco（名字就是那個實體，不是「Liam's Emma」）。"""
    return re.sub(r"\b(?:[Hh]is|[Hh]er|[Tt]heir) (?:sister|brother|cousin|friend|assistant|neighbor|mother|father|mom|dad|son|daughter|uncle|aunt|"
                  r"classmate|teammate|coworker|colleague|roommate|partner|wife|husband|grandmother|grandfather|grandma|grandpa) ([A-Z][a-z]+)\b", r"\1", t)


def 問差說法(q):
    """比較問的別種寫法 → How many more X does A have than B?（A、B 是人；Emma's pile／Ravi's stash／Marco's batch＝那個人的量）。
    By how many seashells does Emma's pile surpass Liam's／By how many cards does Ravi's stash exceed Sofia's／How much larger is Marco's batch than Nina's／
    By how many postcards is Theo's collection larger than Priya's。"""
    s = _句們50(q)
    if len(s) < 2:
        return None
    問 = s[-1]
    m = re.fullmatch(r"(?i)by how (?:many|much)(?: ([a-z]+(?: [a-z]+)?))? (?:does|did|do|will) (.+?) (?:surpass|exceed|outnumber|outweigh|go beyond|top)(?: that of)? (.+?)\?", 問) or \
        re.fullmatch(r"(?i)(?:by how (?:many|much)(?: ([a-z]+(?: [a-z]+)?))?|how (?:many|much)(?: ([a-z]+(?: [a-z]+)?))?) (?:is|was|are|were) (.+?) (?:larger|bigger|greater|more|longer|taller|heavier) than (.+?)\?", 問) or \
        re.fullmatch(r"(?i)how (?:much|many)(?: ([a-z]+(?: [a-z]+)?))? (?:larger|bigger|greater|longer|taller|heavier) (?:is|was|are|were) (.+?) than (.+?)\?", 問)
    if not m:
        return None
    g = [x for x in m.groups()]
    X, A, B = (g[0] or (g[1] if len(g) == 4 else None)), g[-2], g[-1]
    a, b = _去所有格50(A), _去所有格50(B)
    if not a or not b or a == b:
        return _拒("問差說法：比較的不是兩個人")
    if X and X.lower() in ("more", "larger", "bigger"):
        X = None
    q2 = _同位50(" ".join(s[:-1])) + f" How many more {X + ' ' if X else ''}does {a} have than {b}?"
    r = 關係網通用(q2)
    if r is None:
        return None
    return dict(r, 過程=[f"問句改寫：{問} → How many more … does {a} have than {b}?"] + list(r["過程"]))


def 指回代換(q):
    """比較句的參照寫成代名詞／省略（than she did、than him、the red one、his brother）→ 換回那個實體再讀關係網。
    ① than she did／than him／than her：參照＝前文唯一的另一個人名（使用者 02:53：找到段首，候選不只一個 → 拒）。
    ② the red one：one＝同句主詞的中心詞（The blue ribbon … than the red one → the red ribbon）。
    ③ his brother／her sister（沒名字、出現兩次以上）＝同一個人 → 當名字 Brother。
    另外：整題只有一個時間詞（tonight）、所有格尾巴（of her novel／from his allowance）是背景，拿掉。"""
    s = _句們50(q)
    if len(s) < 2:
        return None
    陳, 問 = [_同位50(x) for x in s[:-1]], s[-1]
    改 = [] if 陳 == s[:-1] else ["同位語（His sister Priya＝Priya）"]
    新 = []
    for i, st in enumerate(陳):
        t = st
        # 場所當主：(This means) there are 10 more than 2 times as many turtles on Happy Island as on Lonely Island → Happy Island has … as many turtles as Lonely Island
        m = re.fullmatch(r"(?:This means |That means |So )?there (?:are|were|is) (.+? as many) ([a-z]+) (?:on|in|at) ((?:[A-Z][a-z]+ )*[A-Z][a-z]+) as (?:on|in|at) ((?:[A-Z][a-z]+ )*[A-Z][a-z]+)\.?", t)
        if m:
            t = f"{m.group(3)} has {m.group(1)} {m.group(2)} as {m.group(4)}."
            改.append("場所當主：" + t)
        m = re.search(r"(?i)\bthan (?:(she|he) (?:did|does|has|had|do|was|is)|(him|her))\b(?! [a-z]+'s)(?=[ .,]|$)", t)
        if m:
            主 = (_名們50(t) or [None])[0]
            候 = []
            for p in 陳[:i]:
                for n in _名們50(p):
                    if n != 主 and n not in 候:
                        候.append(n)
            if len(候) != 1 or not 主:
                return _拒("指回代換：候選不只一個")
            t = t[:m.start()] + "than " + 候[0] + t[m.end():]
            改.append(f"{m.group(0)} → than {候[0]}")
        m = re.match(r"(?i)^the ([a-z]+) ([a-z]+) (?:is|was|measures|has) .*\bthan the ([a-z]+) one\b", t)
        if m:
            t = re.sub(rf"(?i)\bthe {m.group(3)} one\b", f"the {m.group(3)} {m.group(2)}", t)
            改.append(f"the {m.group(3)} one → the {m.group(3)} {m.group(2)}")
        新.append(t)
    全 = " ".join(新) + " " + 問
    for m in set(re.findall(r"(?i)\b(?:his|her|their) (brother|sister|cousin|friend|mother|father|dad|mom|uncle|aunt|neighbor|son|daughter|teacher|coach)\b(?! [A-Z])", 全)):
        if len(re.findall(rf"(?i)\b(?:his|her|their) {m}\b(?! [A-Z])", 全)) >= 2:
            新 = [re.sub(rf"(?i)\b(?:his|her|their) {m}\b(?! [A-Z])", m.capitalize(), t) for t in 新]
            問 = re.sub(rf"(?i)\b(?:his|her|their) {m}\b(?! [A-Z])", m.capitalize(), 問)
            改.append(f"his/her {m} → {m.capitalize()}")
    時 = re.findall(r"(?i)\b(?:tonight|today|this morning|this afternoon|this evening|yesterday|last night)\b", " ".join(新) + " " + 問)
    if len(時) == 1:
        新 = [re.sub(r"(?i),? \b(?:tonight|today|this morning|this afternoon|this evening|yesterday|last night)\b", "", t) for t in 新]
        改.append(f"時間詞 {時[0]} 只出現一次 → 拿掉")
    新 = [re.sub(r"(?i) (?:of|from) (?:his|her|their) [a-z]+(?= ?\.$|$)", "", t) for t in 新]
    if not 改:
        return None
    q2 = " ".join(新) + " " + 問
    if q2 == q:
        return None
    r = 關係網通用(q2)
    if r is None:
        return _拒("指回代換：改寫後關係網仍拒：" + q2)
    return dict(r, 過程=["指回：" + "；".join(改)] + list(r["過程"]))


def 共同時段(q):
    """over 3 years … during that same timeframe／in 4 weeks … in those same 4 weeks：時段是共同背景（同一段時間），不是量 → 拿掉再讀關係網。
    兩句的時段數字不同（in 4 weeks … in 5 weeks）→ 拒。"""
    if not re.search(r"(?i)\b(?:same|that) (?:period|timeframe|time frame|time|span|\d+ [a-z]+)\b", q):
        return None
    段 = r"(?:over|in|during|within|across|throughout) (?:the |those |that |a )?(?:same )?(?:(\d+) )?(?:years?|months?|weeks?|days?|hours?|period|timeframe|time frame|span)\b"
    數 = {m.group(1) for m in re.finditer(r"(?i)" + 段, q) if m.group(1)}
    if len(數) != 1:
        return _拒("共同時段：時段數字不唯一")
    q2 = re.sub(r"(?i),? " + 段, "", q)
    if _數們(q2) == _數們(q):
        return None
    mq = re.search(r"(?i)\bhow many ([a-z]+)", _句們50(q)[-1]) or re.search(r"(?i)\btotal number of ([a-z]+)", _句們50(q)[-1])
    if mq and not re.search(rf"(?i)\b{re.escape(_單(mq.group(1))[:5])}", " ".join(_句們50(q)[:-1])):
        return _拒("共同時段：問的物陳述裡沒有（換物反例）")
    r = 關係網通用(q2)
    if r is None:
        return _拒("共同時段：改寫後關係網仍拒：" + q2)
    return dict(r, 過程=[f"共同時段（{數.pop()} …）是背景 → 拿掉"] + list(r["過程"]))


# ── 率乘量·帳後每件／率日時數 ──
_時50 = {"second": Fraction(1, 3600), "minute": Fraction(1, 60), "hour": Fraction(1), "day": Fraction(24)}


def _時單50(w):
    w = w.lower().rstrip("s")
    return w if w in _時50 else None


_帳說法50 = (   # 收藏帳的說法 → 標準動作（使用者 12-03 10:18：每族一行「英文說法 → 標準動作」）
    # A1 第五十一任：已由訂正吸收上線的說法從手寫表刪掉（began her collection with → had #3edc8621ee；came across → found #23c7198427；
    #   英文讀解.解 開頭 正規化() 先換好才進 A1 鏈）。其餘仍在候選區（小測試沒過的是基線就壞的卡），上線後再刪。
    (r"(?i)\b(?:began (?:his|their)|(?:begins|started|starts) (?:her|his|their)) collection with\b", "had"),
    (r"(?i)\b(?:started|starts) out with\b|\balready (?:owned|had|owns|has)\b|\bstarted with\b", "had"),
    (r"(?i)\b(?:mailed|sent|handed|presented) (her|him|them)(?: with)?\b", r"gave \1"),
    (r"(?i)\b(?:picked up|purchased|bought|found|got) (\d+) (?:more|additional|extra)(?: ones)?\b", r"found \1 more"),
)


def _帳句正50(st):
    t = st
    for a, b in _帳說法50:
        t = re.sub(a, b, t)
    # 數量後面的場合／時間尾巴（as a souvenir／at a little shop／for Christmas／at graduation）：不含數字才拿掉
    t = re.sub(r"(?i)(\d+(?: [a-z]+){0,2}?(?: more)?) (?:as|at|for|during|from|in) (?:a |an |the |his |her |their )?[a-z]+(?: [a-z]+){0,2}(?=,|\.|$)", r"\1", t)
    t = re.sub(r"(?i)^(?:During|At|On|For) [a-z ]+, ([a-z])", lambda m: m.group(1).upper(), t)
    return t


def 帳後每件(q):
    """收藏帳（起點＋收到＋買到）算出件數 × 每件要花的時間（It takes her 2 minutes to organize 1 postcard／He needs 4 days to detail a single car／
    Finishing 1 puzzle takes her 5 hours／He spends 6 days cataloging each card）。件數交回整條讀題重讀（問 how many X does she have now）。"""
    s = _句們50(q)
    if len(s) < 3:
        return None
    問 = s[-1]
    mq = re.match(r"(?i)how (?:many|much) (seconds|minutes|hours|days|weeks|time)\b", 問)
    if not mq or not re.search(r"(?i)\b(?:whole|entire|every|all|complete)\b", 問):
        return None
    率 = None
    for i, st in enumerate(s[:-1]):
        t = 正(st)
        m = re.search(r"(?i)\b(?:takes?|needs?|spends?|requires?)(?: (?:her|him|them))? (\d+(?:\.\d+)?) (seconds?|minutes?|hours?|days?)\b.*\b(?:1|a single|one|each|every|per|a) ([a-z]+(?: [a-z]+)?)\.?$", t) or \
            re.search(r"(?i)^(?:[a-z]+ing )?(?:1|a single|one|each) ([a-z]+(?: [a-z]+)?) takes (?:her|him|them) (\d+(?:\.\d+)?) (seconds?|minutes?|hours?|days?)\.?$", t)
        if m:
            if 率 is not None:
                return _拒("帳後每件：率句不只一句")
            if m.re.pattern.startswith("(?i)^"):
                物, n, u = m.group(1), m.group(2), m.group(3)
            else:
                n, u, 物 = m.group(1), m.group(2), m.group(3)
            率 = (i, Fraction(n), _時單50(u), _頭(物))
    if 率 is None:
        return None
    i, n, u, 物 = 率
    qu = _時單50(mq.group(1)) if mq.group(1).lower() != "time" else u
    if not u or not qu:
        return _拒("帳後每件：時間單位讀不出")
    帳句 = [_帳句正50(st) for j, st in enumerate(s[:-1]) if j != i]
    主 = (_名們50(s[0]) or [None])[0]
    if not 主:
        return _拒("帳後每件：沒有帳主")
    物複 = 物 + ("s" if not 物.endswith("s") else "")
    r = _子解50(" ".join(帳句) + f" How many {物複} does {主} have now?")
    if r is None:
        return _拒("帳後每件：件數讀不出")
    件 = Fraction(r["value"])
    v = 件 * n * _時50[u] / _時50[qu]
    if 件 <= 0 or 件.denominator != 1:
        return _拒("帳後每件：件數不是正整數")
    return _ok(v, [f"短句：件數（收藏帳）＝{件}", f"每件 {n} {u}", f"所求：{件}×{n}" + ("" if u == qu else f" 換成 {qu}") + f"＝{v}"])


def 率日時數(q):
    """每小時／每秒 R 個 × 每天做 D 小時／分 × N 天（或 a week＝7 天）；或 時薪 R × 多段工時合計（On Wednesday 3 hours, on Saturday 4 hours …）。
    手拆：40 loaves every hour × 3 hours daily × 8 days＝960；4 liters per second × 8 minutes daily（×60）× a week（7）＝13440。"""
    t = 正(q)
    s = _句們50(t)
    if len(s) < 2:
        return None
    問 = s[-1]
    mr = re.search(r"(?i)(\d+(?:\.\d+)?)(?: ([a-z]+(?: [a-z]+){0,3}?))? (?:per|every|each|an|a) (second|minute|hour)\b", t)
    if not mr:
        return None
    R, 物, ru = Fraction(mr.group(1)), (mr.group(2) or "").lower(), mr.group(3).lower()
    物詞 = {_單(w) for w in 物.split()}
    if len(set(_名們50(" ".join(s)))) > 1:
        return _拒("率日時數：人不只一個（換人反例：Carl 的速率、Dana 的時數）")
    數 = _數們(t)
    md = re.search(r"(?i)\bfor (\d+(?:\.\d+)?) (seconds?|minutes?|hours?) (?:daily|a day|each day|every day|per day)\b", t)
    mp = re.search(r"(?i)\b(?:over|in|for|throughout|during)(?: the next)? (\d+|a|one) (days?|weeks?)\b", 問)
    if md and mp:
        if len(數) != 3 - (0 if mp.group(1).isdigit() else 1):
            return _拒("率日時數：數字沒吃完")
        天 = (int(mp.group(1)) if mp.group(1).isdigit() else 1) * (7 if mp.group(2).lower().startswith("week") else 1)
        每天 = Fraction(md.group(1)) * _時50[_時單50(md.group(2))] / _時50[ru]
        mq = re.search(r"(?i)\bhow many ([a-z]+)|\bwhat (?:amount|volume|quantity) of ([a-z]+)", 問)
        if not mq or not 物詞:
            return _拒("率日時數：問句不是件數")
        qw = _單(mq.group(1) or mq.group(2))
        if qw not in 物詞:
            return _拒("率日時數：問的物不是率的物")
        v = R * 每天 * 天
        return _ok(v, [f"短句：率＝{R} {物}／{ru}", f"每天 {md.group(1)} {md.group(2)}＝{每天} {ru}", f"天數＝{天}", f"所求＝{R}×{每天}×{天}＝{v}"])
    # 時薪 × 多段工時
    if ru == "hour" and re.search(r"(?i)\b(?:paid|earns?|makes?|charges?|gets?)\b", t) and re.search(r"(?i)\b(?:earnings|earn|earned|make|made|paid|money)\b", 問):
        段 = re.findall(r"(?i)\b(?:on|for) [A-Za-z]+,? (?:he |she |they )?(?:worked |works )?(\d+(?:\.\d+)?) hours?\b", t)
        if len(段) >= 2 and len(數) == len(段) + 1:
            v = R * sum(Fraction(x) for x in 段)
            return _ok(v, [f"短句：時薪 {R}", "工時：" + "＋".join(段) + f"＝{sum(Fraction(x) for x in 段)}", f"所求＝{v}"])
    return None


# ── 部分比例·百分比分割差／百分比問部分 ──
def 百分比分割差(q):
    """P1% 是 A、P2% 是 B、其餘（the rest／the remainder／everyone left over）是 C；總數 N（If 250 people came）→ 問 A 比 C 多幾／某一類幾個。"""
    t = q.replace("’", "'")
    s = _句們50(t)
    問 = s[-1]
    分 = {}
    for m in re.finditer(r"(?i)(\d+(?:\.\d+)?)% (?:of (?:the |all )?[a-z]+ )?(?:are|were|is|was) (?:a |an )?([a-z]+)", t):
        分[_頭(m.group(2))] = Fraction(m.group(1))
    mr = re.search(r"(?i)\b(?:the (?:remainder|rest|others)|everyone (?:left over|else)|the remaining [a-z]+) (?:are|were|is|was) (?:a |an )?([a-z]+)", t)
    if len(分) < 2 or not mr:
        return None
    其 = _頭(mr.group(1))
    if 其 in 分 or sum(分.values()) >= 100:
        return _拒("百分比分割差：其餘不合")
    分[其] = 100 - sum(分.values())
    mN = re.search(r"(?i)\bif (\d+) [a-z]+ (?:came|attended|showed up|took part|participated|were sold|joined|went|visited|were there|signed up)", 問) or \
        re.search(r"(?i)\b(?:there (?:are|were)|a total of|total of) (\d+)\b", t)
    數 = _數們(t)
    if not mN or len(數) != len(分):
        return _拒("百分比分割差：總數讀不出或數字沒吃完")
    N = Fraction(mN.group(1))
    m = re.search(r"(?i)how many more ([a-z]+) than ([a-z]+)", 問)
    if m:
        a, b = _頭(m.group(1)), _頭(m.group(2))
        if a not in 分 or b not in 分:
            return _拒("百分比分割差：問的類不在")
        v = N * (分[a] - 分[b]) / 100
        if v <= 0 or v.denominator != 1:
            return _拒("百分比分割差：非正整數")
        return _ok(v, [f"短句：{a} {分[a]}%、{b} {分[b]}%（其餘＝100−其他）", f"總數 {N}", f"所求：{N}×({分[a]}−{分[b]})%＝{v}"])
    return None


def 百分比問部分(q):
    """問「X 佔幾 %」：① 總數 N，列出其他人各做了多少，X 做其餘（the rest／the remaining ones／leftover）→ (N−Σ)/N；
    ② 兩方 A 拿 a、B 拿 b（Omar has taken 15 games and his cousin has taken 5）→ a/(a+b)。"""
    t = 正(q.replace("’", "'"))
    s = _句們50(t)
    問 = s[-1]
    # ③ 兩類（rare and common）：總數 N、其中 M 是 甲 → 問 乙 佔幾 %＝(N−M)/N
    m3 = re.search(r"(?i)\bwhat (?:percentage|percent) of (?:the |all |his |her |their )?([a-z]+(?: [a-z]+)?) (?:are|is|were|was) ([a-z]+)\?", 問)
    if m3:
        乙 = m3.group(2).lower()
        mc = re.search(rf"(?i)\b([a-z]+) and {乙}\b|\b{乙} and ([a-z]+)\b", " ".join(s[:-1]))
        甲 = (mc.group(1) or mc.group(2)).lower() if mc else None
        mm = re.search(rf"(?i)\b(\d+) of (?:them|the [a-z]+) (?:are|is|were|was) {甲}\b", t) if 甲 else None
        數3 = _數們(t)
        if not mm or len(數3) != 2:
            return _拒("百分比問部分：兩類讀不出")
        N, M = Fraction(數3[0]), Fraction(mm.group(1))
        if M >= N or 數3[1] != mm.group(1):
            return _拒("百分比問部分：部分不小於總數")
        v = (N - M) * 100 / N
        return _ok(v, [f"短句：總數 {N}，{甲} {M}，其餘是 {乙}＝{N - M}", f"所求：{N - M}÷{N}×100＝{v}"])
    mq = re.search(r"(?i)\bwhat (?:percentage|percent) of (?:the |all )?([a-z]+)(?: [a-z]+)? (?:did|does|has|have|belongs to|belong to|were|was|are|is) ([A-Z][a-z]+)\b", 問)
    if not mq:
        return None
    X, 物 = mq.group(2), _頭(mq.group(1))
    陳 = " ".join(s[:-1])
    數 = _數們(陳)
    if _數們(問):
        return None
    # ① 總數＋各人＋其餘
    if re.search(r"(?i)\b(?:remaining|rest|leftover|left over|remainder)\b", 陳) and re.search(rf"\b{X}\b.*\b(?:remaining|rest|leftover|left over|remainder)\b|\b(?:remaining|rest|leftover|left over|remainder)\b.*\b{X}\b", 陳):
        mN = re.search(rf"(?i)\b(?:printed|created|prepared|made|had|has|bought|ordered|baked|wrote|collected) (\d+) ([a-z]+)", 陳)
        if not mN or not (_頭(mN.group(2)) == 物 or _同物(mN.group(2), 物)):
            return _拒("百分比問部分：總數讀不出")
        N = Fraction(mN.group(1))
        別 = [Fraction(x) for x in 數[1:]]
        人 = [n for n in _名們50(陳) if n != X]
        if len(別) < 1 or len(set(人)) != len(別):
            return _拒("百分比問部分：各人數量對不上")
        v = (N - sum(別)) * 100 / N
        if v <= 0:
            return _拒("百分比問部分：其餘非正")
        return _ok(v, [f"短句：總數 {N}；其他人 " + "＋".join(map(str, 別)) + f"＝{sum(別)}", f"{X}＝其餘＝{N - sum(別)}", f"所求：{N - sum(別)}÷{N}×100＝{v}"])
    # ② 兩方
    if len(數) == 2 and re.search(rf"\b{X}\b (?:has |have |had )?(?:[a-z]+ ){{0,4}}?(?:in )?{數[0]}\b", 陳) and not re.search(r"(?i)\b(?:total|of them|played|in all)\b", 陳):
        a, b = Fraction(數[0]), Fraction(數[1])
        if 物 not in ("game", "match", "round") and not re.search(rf"\b{數[0]} {mq.group(1)[:-1]}", 陳):
            return _拒("百分比問部分：物不對")
        v = a * 100 / (a + b)
        return _ok(v, [f"短句：{X}＝{a}、另一方＝{b}", f"所求：{a}÷({a}＋{b})×100＝{v}"])
    return None


# ── 合計句·總額反推單價 ──
def 總額反推單價(q):
    """已知價的品項（a notebook for $8）＋N 件同價品（4 pens that each had the same price／5 identical wristbands／2 paintbrushes priced equally／
    6 matching keychains）＋總額（Her total spending was $28／Altogether, he paid $42）→ 每件＝(總額−已知)÷N。"""
    t = q.replace("’", "'")
    t = re.sub(r"\$\s?(\d)", r"\1", t)
    s = _句們50(t)
    if len(s) < 2:
        return None
    問 = s[-1]
    mq = re.search(r"(?i)\b(?:each|one|a single|per) ([a-z]+)\b|\bprice of (?:each|one|a) ([a-z]+)|\bcost of (?:each|one|a) ([a-z]+)", 問)
    if not mq:
        return None
    Y = _頭(mq.group(1) or mq.group(2) or mq.group(3))
    陳 = " ".join(s[:-1])
    已 = [Fraction(m.group(2)) for m in re.finditer(r"(?i)\b(?:a|an|one) ([a-z]+(?: [a-z]+)?) (?:for|that cost|costing|priced at|at) (\d+(?:\.\d+)?)\b", 陳)]
    mu = re.search(r"(?i)\b(\d+) (?:identical |matching |equally priced |same-priced )?([a-z]+(?: [a-z]+)?)(?: (?:that|which) each (?:had|has|cost|costs) the same price| priced equally| of the same price| at the same price| each at the same price)?\b", 陳)
    if not mu or not 已:
        return None
    # N 件那組要是問的物，且有「同價」標記
    件們 = [m for m in re.finditer(r"(?i)\b(\d+) (?:identical |matching |equally priced |same-priced )?([a-z]+)\b", 陳) if _頭(m.group(2)) == Y or _同物(m.group(2), Y) or
            (len(Y) >= 4 and _頭(m.group(2))[:len(Y) - 1] == Y[:-1] and len(_頭(m.group(2))) <= len(Y) + 2)]      # scarves／scarf
    if len(件們) != 1:
        return _拒("總額反推單價：同價組不是恰一組")
    件 = 件們[0]
    if not re.search(r"(?i)\b(?:identical|matching|same price|priced equally|equally priced|same-priced)\b", 陳):
        return _拒("總額反推單價：沒說同價")
    mT = re.search(r"(?i)\b(?:total(?: spending| bill| cost)? (?:was|is|came to)|paid|spent|came to|bill (?:was|came to)|in total,? (?:she|he|they) paid)(?: a total of)? (\d+(?:\.\d+)?)\b", 陳)
    if not mT:
        return _拒("總額反推單價：總額讀不出")
    T = Fraction(mT.group(1))
    N = Fraction(件.group(1))
    if len(_數們(陳)) != len(已) + 2:
        return _拒("總額反推單價：數字沒吃完")
    v = (T - sum(已)) / N
    if v <= 0:
        return _拒("總額反推單價：非正")
    return _ok(v, [f"短句：已知價 " + "＋".join(map(str, 已)) + f"＝{sum(已)}", f"{N} 件 {Y} 同價 p；總額 {T}", f"所求：p＝({T}−{sum(已)})÷{N}＝{v}"])


def 未做補集(q):
    """部分比例：f of (a class of) N X 做了某事 → 問 how many … did not／didn't／were not … ＝N×(1−f)（train-2402）。"""
    t = 正(q)
    s = _句們50(t)
    if len(s) != 2 or not re.search(r"(?i)\b(?:did not|didn't|do not|don't|were not|weren't|have not|haven't|not)\b", s[-1]):
        return None
    m = re.fullmatch(r"(?i)(\d+/\d+|\d+(?:\.\d+)?%) (?:times )?(?:of )?(?:a|the) (?:(?:class|group|team|crowd|set|total) of )?(\d+) ([a-z]+) (.+?)\.", s[0])
    if not m or re.search(r"\d", m.group(4)):
        return None
    f = Fraction(m.group(1)[:-1]) / 100 if m.group(1).endswith("%") else Fraction(m.group(1))
    N = int(m.group(2))
    mq = re.search(r"(?i)\bhow many ([a-z]+)", s[-1])
    if not mq or not (_同物(mq.group(1), m.group(3).split()[-1]) or _頭(mq.group(1)) == _頭(m.group(3).split()[-1])):
        return _拒("未做補集：問的物不是那一群")
    v = N * (1 - f)
    if v.denominator != 1 or v <= 0:
        return _拒("未做補集：非正整數")
    return _ok(v, [f"短句：全體 {N}，做了的＝{m.group(1)}×{N}＝{N * f}", f"所求：沒做的＝{N}−{N * f}＝{v}"])


def 對戰合計(q):
    """A and B played N games (against each other)＝兩人勝場合計 N（沒提平手才收；提到 tie／draw → 拒）→ 改寫成 A and B won N games in total 交關係網。"""
    if re.search(r"(?i)\b(?:tie|ties|tied|draw|draws|drew)\b", q):
        return _拒("對戰合計：有平手")
    m = re.search(r"\b([A-Z][a-z]+) and ([A-Z][a-z]+) played (\d+) (games|matches|rounds)(?: of [a-z ]+?)?(?: against each other| together)?(?=[.,])", q)
    if not m or not re.search(r"(?i)\b(?:won|win|wins)\b", q):
        return None
    q2 = q[:m.start()] + f"Together {m.group(1)} and {m.group(2)} won {m.group(3)} {m.group(4)}" + q[m.end():]
    r = 關係網通用(q2)
    if r is None:
        return _拒("對戰合計：改寫後關係網仍拒：" + q2)
    return dict(r, 過程=[f"對戰合計：{m.group(0)}＝兩人勝場合計 {m.group(3)}"] + list(r["過程"]))


def 包內件數(q):
    """單帳鏈：每包件數寫在下一句（bought 6 bags of blue marbles. There were 10 marbles in each bag.）→ 併成 bought 60 blue marbles；
    包成禮物送人（created a gift of 6 green marbles and 8 blue marbles and gave it to a friend）＝gave away 那些。改寫後整題重讀（train-3019）。"""
    s = _句們50(q)
    if len(s) < 3:
        return None
    改 = []
    for i in range(1, len(s) - 1):
        m = re.fullmatch(r"(?i)there (?:were|are|was|is) (\d+) ([a-z]+) in each ([a-z]+)\.?", s[i])
        if not m:
            continue
        容 = _頭(m.group(3))
        mp = re.search(rf"(?i)\b(\d+) {re.escape(m.group(3))}s? of ((?:[a-z]+ )?){re.escape(m.group(2))}\b|\b(\d+) (?:{re.escape(容)}s|{re.escape(容)}es|{re.escape(容)}) of ((?:[a-z]+ )?){re.escape(m.group(2))}\b", s[i - 1])
        if not mp:
            return _拒("包內件數：前一句沒有 N 包 of 同物")
        n = int(mp.group(1) or mp.group(3))
        形 = (mp.group(2) if mp.group(1) else mp.group(4)) or ""
        s[i - 1] = s[i - 1][:mp.start()] + f"{n * int(m.group(1))} {形}{m.group(2)}" + s[i - 1][mp.end():]
        s[i] = ""
        改.append(f"{n} 包×每包 {m.group(1)}＝{n * int(m.group(1))}")
    # 群組各有（10 children have 7 books each）＝一共 70 本（問的是全部合計時才展開；train-446）
    if re.search(r"(?i)\b(?:altogether|in total|in all|total)\b", s[-1]):
        for i in range(len(s) - 1):
            m = re.search(r"(?i)\b(\d+) ([a-z]+) (?:have|has|had|own|owns|brought|bring) (\d+) ([a-z]+) each\b", s[i])
            if m and re.search(rf"(?i)\bhow many {re.escape(m.group(4))}\b", s[-1]):
                s[i] = s[i][:m.start()] + f"there are {int(m.group(1)) * int(m.group(3))} {m.group(4)}" + s[i][m.end():]
                s[i] = re.sub(r"^(?:In|At|On) ([a-z ]+), there", lambda mm: f"There", s[i]) if s[i].startswith(("In ", "At ", "On ")) else s[i][0].upper() + s[i][1:]
                改.append(f"{m.group(1)} {m.group(2)}×各 {m.group(3)}＝{int(m.group(1)) * int(m.group(3))}")
    if not 改:
        return None
    s = [re.sub(r"(?i)\b(she|he|they) (?:created|made|put together|assembled) a gift of (.+?) and gave it to (?:a|her|his|their) [a-z]+\b", r"\1 gave away \2", x) for x in s if x]
    q2 = " ".join(s)
    r = _子解50(q2)
    if r is None or Fraction(r["value"]) < 0:
        return _拒("包內件數：改寫後重讀仍拒：" + q2)
    return _ok(r["value"], ["包內件數：" + "；".join(改), "改寫後重讀：" + q2] + [str(x) for x in r.get("過程", [])][-6:])


def 價表換單位(q):
    """合計句：Σ 數量×單價，單價有兩種貨幣／單位（gold、silver），換算句 There are 9 silver to a gold（或 1 gold is 9 silver）→ 全部換成問的單位（train-1829）。"""
    t = 正(q)
    mc = re.search(r"(?i)\bthere (?:are|is) (\d+(?:\.\d+)?) ([a-z]+) (?:to|in|per) (?:a|an|one|each|1) ([a-z]+)\b", t) or \
        re.search(r"(?i)\b(?:a|an|one|1|each) ([a-z]+) (?:is|equals|is worth|=) (\d+(?:\.\d+)?) ([a-z]+)\b", t)
    if not mc:
        return None
    if mc.re.pattern.startswith("(?i)\\bthere"):
        K, 小, 大 = Fraction(mc.group(1)), _單(mc.group(2)), _單(mc.group(3))
    else:
        大, K, 小 = _單(mc.group(1)), Fraction(mc.group(2)), _單(mc.group(3))
    s = _句們50(t)
    問 = s[-1]
    mu = re.search(r"(?i)\bin ([a-z]+)\??$", 問.strip()) or re.search(r"(?i)\bhow many ([a-z]+)\b", 問)
    if not mu or not re.search(r"(?i)\b(?:total|pay|cost|spend|altogether|in all)\b", 問):
        return None
    目 = _單(mu.group(1))
    if 目 not in (小, 大):
        return _拒("價表換單位：問的單位不在換算裡")
    項 = []
    for m in re.finditer(r"(?i)\b(\d+|a|an|one) ([a-z]+(?: [a-z]+)?) (?:that |which )?(?:each )?(?:costs?|is|are|for|at|priced at) (\d+(?:\.\d+)?) ([a-z]+)(?: each)?\b", t):
        u = _單(m.group(4))
        if u not in (小, 大):
            return _拒("價表換單位：單價單位不明：" + m.group(0))
        n = Fraction(1) if m.group(1).lower() in ("a", "an", "one") else Fraction(m.group(1))
        項.append((n, Fraction(m.group(3)), u, m.group(2)))
    if len(項) < 2 or len({u for *_, u, _ in 項}) < 2:
        return None
    用 = sum((1 if 項i[0] == 1 and not re.search(rf"\b1 {re.escape(項i[3])}", t) else 2) for 項i in 項) + 1
    if 用 != len(_數們(t)):
        return _拒(f"價表換單位：數字沒吃完 {用}≠{len(_數們(t))}")
    小計 = sum(n * p * (K if u == 大 else 1) for n, p, u, _ in 項)    # 全換成 小 單位
    v = 小計 if 目 == 小 else 小計 / K
    return _ok(v, ["短句：" + "＋".join(f"{n}×{p} {u}" for n, p, u, _ in 項), f"換算：1 {大}＝{K} {小}", f"所求：合計＝{v} {目}"])


_說法們50 = (("帳外句濾除", 帳外句濾除), ("對戰合計", 對戰合計), ("未做補集", 未做補集), ("包內件數", 包內件數), ("價表換單位", 價表換單位), ("關係流出", 關係流出), ("問差說法", 問差說法), ("指回代換", 指回代換), ("共同時段", 共同時段),
            ("帳後每件", 帳後每件), ("率日時數", 率日時數), ("百分比分割差", 百分比分割差), ("百分比問部分", 百分比問部分), ("總額反推單價", 總額反推單價))
for _名, _族 in (("帳外句濾除", "單帳鏈"), ("對戰合計", "合計句"), ("未做補集", "部分比例"),("包內件數", "單帳鏈"), ("價表換單位", "合計句"), ("關係流出", "單帳鏈"), ("問差說法", "關係網通用"), ("指回代換", "關係網通用"), ("共同時段", "關係網通用"),
                ("帳後每件", "率乘量"), ("率日時數", "率乘量"), ("百分比分割差", "部分比例"), ("百分比問部分", "部分比例"), ("總額反推單價", "合計句")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)
觸發詞["帳外句濾除"] = {"left", "remain", "remaining", "still", "now", "are there", "how many"}
觸發詞["關係流出"] = {"more", "fewer"}
觸發詞["問差說法"] = {"surpass", "exceed", "larger", "bigger", "greater", "outnumber", "go beyond"}
觸發詞["指回代換"] = {"than she", "than he", "than him", "than her", "one", "brother", "sister", "cousin", "friend", "there are", "there were"}
觸發詞["對戰合計"] = {"played"}
觸發詞["未做補集"] = {"not", "didn't", "don't", "weren't", "haven't"}
觸發詞["包內件數"] = {"in each", "each"}
觸發詞["價表換單位"] = {" to a ", " to an ", " to one ", " is worth "}
觸發詞["共同時段"] = {"same"}
觸發詞["帳後每件"] = {"whole", "entire", "every", "all", "complete"}
觸發詞["率日時數"] = {"per", "every", "an hour", "a minute", "a second"}
觸發詞["百分比分割差"] = {"%", "percent"}
觸發詞["百分比問部分"] = {"percentage", "percent"}
觸發詞["總額反推單價"] = {"identical", "matching", "same price", "priced equally", "equally priced", "same-priced"}
_說法數50 = len(_說法族49)                     # 47（第四十九任 37＋本任 10）


# ─────────────── A1 第五十一任【新增】：NIM 第四輪 A1 剩餘拒答（前面全部說法都拒時才試；掛進原族）───────────────
# 開關：環境變數 A1五十一=0（連同 A1三十一／三十四／四十六 三處主答欄真錯修正一起關）；--不要A1四十七<說法名或族名>。
#   合計句·和差：兩人合計 N＋A 比 B 多 D → A＝(N＋D)/2、B＝(N−D)/2（和關係-4：Eagles／Hawks 88、8 more → 48）
#   關係網通用·修飾改寫：去掉不影響帳的修飾（句首情境片語、her friend Marcus＝Marcus、33 pages of her novel＝33 pages、全題只出現一次的時間詞、
#                       than she did＝than 前一個人），改寫後整條 A1 鏈重讀（關係量-對照：Sofia 33、Marcus 9 more → 42）
#   關係網通用·式差問：A 比 K 倍的 B 多 D（four more than half of Mia's）＋問「A 比 K 倍的 B 多多少」→ 答 D（式差問 4 題）
#   部分比例·百分比剩餘鏈：起點 N，依序拿掉 p%／分數（of them／of what is left／of the rest）→ 剩；或已知剩 → 反推起點
def 全關51():
    return os.environ.get("A1五十一") == "0"


_名詞51 = r"(?:[A-Z][a-z]+|[Tt]he [A-Z][a-z]+)"


def _值51(w):
    w = w.lower().strip()
    if w in _個:
        return Fraction(_個[w])
    try:
        return Fraction(w)
    except (ValueError, ZeroDivisionError):
        return None


def 和差(q):
    s = _句們50(q)
    if len(s) < 3:
        return None
    問 = s[-1]
    全 = " ".join(s[:-1])
    ns = re.findall(r"(?<![\w./])(\d+(?:\.\d+)?)(?![\w/])", 全)
    if not 1 <= len(ns) <= 2 or re.search(r"\d", 問):
        return None
    mt =re.search(r"(?i)\b(?:combined|in all|in total|altogether|together|a total of|total)\b", 全)
    mr = re.search(rf"({_名詞51}) (?:[a-z]+ed|scored|read|ran|won|got|had|has|made|ate|sold|drew|wrote|grew|caught|took|found) (\d+|{'|'.join(_個)}) (more|fewer) (?:[a-z]+ ){{0,2}}than ({_名詞51})(?: did)?\b", 全)
    if not mt or not mr:
        return None
    X, Y = mr.group(1).replace("the ", "The "), mr.group(4).replace("the ", "The ")
    if X == Y or re.search(r"\b(?:times|half|twice|percent|%)\b", 全):
        return None
    # 合計句要點名兩人（或 they／the two／both 指回前句的兩人）
    合句 = next((x for x in s[:-1] if mt.group(0) in x), "")
    if not ((X.split()[-1] in 合句 and Y.split()[-1] in 合句) or
            (re.search(r"(?i)\b(?:they|the two|both)\b", 合句) and X.split()[-1] in s[0] and Y.split()[-1] in s[0])):
        return None
    D = _值51(mr.group(2))
    mN = re.findall(r"(?<![\w./])(\d+(?:\.\d+)?)(?![\w/])", 合句)
    if len(mN) != 1 or len(ns) != (2 if mr.group(2)[0].isdigit() else 1) or D is None:
        return None
    N = Fraction(mN[0])
    mq = re.match(rf"[Hh]ow (?:many|much) [a-z ]*?(?:did|does|do|were|was) ({_名詞51})\b", 問)
    if not mq:
        return None
    Z = mq.group(1).replace("the ", "The ")
    大 = (N + D) / 2 if mr.group(3) == "more" else (N - D) / 2
    小 = N - 大
    if Z.split()[-1] == X.split()[-1]:
        v = 大
    elif Z.split()[-1] == Y.split()[-1]:
        v = 小
    else:
        return None
    if v <= 0 or 小 <= 0 or 大 <= 0 or v.denominator != 1:
        return _拒("和差：解出非正整數")
    return _ok(v, [f"短句：{X}＋{Y}＝{N}；{X}＝{Y}{'＋' if mr.group(3) == 'more' else '−'}{D}", f"{X}＝{大}、{Y}＝{小}", f"所求：{Z}＝{v}"])


def _子解51(q2):
    """同 _子解50；另收「推測：生字四類 … 各類答案相同」（生字動詞 read／drew 不論歸哪一類答案都一樣＝動詞類別不影響答案）。"""
    if _深50[0]:
        return None
    _深50[0] = 1
    try:
        import 英文讀解 as E
        存 = list(getattr(E, "_末w", []) or [])
        try:
            r = E.解(q2)
        except Exception:
            r = None
        finally:
            if hasattr(E, "_末w"):
                E._末w[:] = 存
    finally:
        _深50[0] = 0
    if not r or r.get("status") != "ok" or r.get("value") is None:
        return None
    if r.get("推測"):
        推 = [str(x) for x in r.get("過程", []) if "推測" in str(x)]
        if not 推 or not all("生字四類" in x and "各類答案相同" in x for x in 推):
            return None
    return r


_時詞51 = r"\b(?:tonight|today|yesterday|this morning|this afternoon|this evening|last night|this week|last week)\b"


def 修飾改寫(q):
    s = _句們50(q)
    if len(s) < 2 or _深50[0]:
        return None
    # 驗收半兩臂（只看族標記）抓到 1 題 拒→錯 → 收窄：只收「兩人比較」題（陳述有 more／fewer … than），改寫後只准走關係類讀法
    if not re.search(r"(?i)\b(?:more|fewer|less|longer|shorter|older|younger|taller)\b[^.?]*\bthan\b", " ".join(s[:-1])):
        return None
    新 = []
    前名 = None
    規 = set()
    時們 = re.findall(_時詞51, q, flags=re.I)
    for st in s:
        t = st
        for 名規, a, b in (("情境", r"^(?:At|In|During|Over|On|While|After) [^,\d]{3,40}, (?=[A-Z])", ""),
                          ("同位語", r"\b(?:[Hh]er|[Hh]is|[Tt]heir) (?:friend|brother|sister|cousin|classmate|neighbor|mother|father|mom|dad|son|daughter|uncle|aunt|teammate) ([A-Z][a-z]+)\b", r"\1"),
                          ("of其", r"\b(\d+ [a-z]+) of (?:her|his|their) [a-z]+\b", r"\1")):
            t2 = re.sub(a, b, t)
            if t2 != t:
                規.add(名規); t = t2
        if len(時們) == 1:
            t2 = re.sub(r",? ?" + _時詞51, "", t, flags=re.I)
            if t2 != t:
                規.add("時間"); t = t2
        if 前名:
            t2 = re.sub(r"\bthan (?:she|he) did\b", f"than {前名} did", t)
            if t2 != t:
                規.add("指回"); t = t2
        名 = [w for w in re.findall(r"\b[A-Z][a-z]+\b", t) if w not in ("How", "What", "If", "The", "A", "An", "Her", "His", "Their", "She", "He", "They")]
        if 名:
            前名 = 名[-1] if len(set(名)) == 1 else 前名
        新.append(t[:1].upper() + t[1:])
    q2 = " ".join(新)
    if q2 == " ".join(s):
        return None
    r = _子解51(q2)
    if r is None or Fraction(r["value"]) <= 0:
        return _拒("修飾改寫：改寫後重讀仍拒")
    # 卡兩臂抓到：Rosa 9、Her aunt Kim handed her 3 times…、Tom took 1/3 → 改寫後被 序列鏈 當成逐日序列答 9（應 24）。
    # 序列鏈 是「逐日／逐期參照前值」的族，人名帳不該走它 → 改寫後走到序列鏈就不採用
    if any("序列鏈" in str(x) for x in r.get("過程", [])):
        return _拒("修飾改寫：改寫後落到序列鏈，不採用")
    if Fraction(r["value"]).denominator != 1 and re.search(r"(?i)\bhow many\b", s[-1]) and not re.search(
            r"(?i)\bhow many (?:dollars|cents|hours|minutes|seconds|days|weeks|months|years|miles|meters|feet|inches|pounds|ounces|grams|kilograms|liters|gallons|cups)\b", s[-1]):
        return _拒("修飾改寫：可數物解出非整數（題目自相矛盾，主 agent 12-04 11:0x）")
    return _ok(r["value"], [f"說法改寫〔修飾〕〔規則：{'、'.join(sorted(規))}〕：句首情境／her friend X＝X／N X of her Y＝N X／單一時間詞／than she did＝than 前一人", "改寫後重讀：" + q2] +
               [str(x) for x in r.get("過程", [])][-6:])


def 式差問(q):
    """Mia has 70 stamps. Her cousin Leo collects four more stamps than half of Mia's collection. How much larger is Leo's collection compared to half of Mia's?
    → A＝K·B＋D，問 A 比 K·B 多多少＝D（只讀關係句，錨點數字不參與但要在）。"""
    s = _句們50(q)
    if len(s) < 3:
        return None
    問 = s[-1]
    全 = " ".join(s[:-1])
    _分51 = r"(half|a third|a quarter|one third|one half|twice|double|\d+ times|three times|two times)"
    mr = re.search(rf"\b(\d+|{'|'.join(_個)}) (?:[a-z]+ ){{0,2}}more (?:[a-z]+ )?than {_分51} (?:of )?(?:the )?([A-Za-z]+(?:'s)?)", 全)
    if not mr:
        return None
    主 = re.sub(r"'s$", "", mr.group(3))
    mq = re.search(rf"(?i)\b(?:how much (?:larger|bigger|more|greater)|how many more|by (?:what amount|how much|how many [a-z]+))\b.*\b(?:than|compared to|beyond|surpass|exceed)\b.*\b{re.escape(mr.group(2))} (?:of )?(?:the )?{re.escape(主)}\b", 問)
    if not mq:
        return None
    if len(re.findall(r"\d", 問)):
        return None
    ns = re.findall(r"(?<![\w./])\d+(?![\w/])", 全)
    if len(ns) != (2 if mr.group(1)[0].isdigit() else 1):
        return None
    D = _值51(mr.group(1))
    if D is None or D <= 0:
        return None
    return _ok(D, [f"短句：A＝{主} 的 {mr.group(2)}＋{D}", f"所求：A−（{主} 的 {mr.group(2)}）＝{D}（錨點數只決定兩邊大小，不影響差）"])


def 百分比剩餘鏈(q):
    """Sarah has 120 stickers. She uses 20% of them for a project and then loses one third of what is left. → 120×0.8×2/3＝64。
    反推：misplaced 20% … gave away half … ended up with 32 → 32÷(1/2)÷0.8＝80。"""
    s = _句們50(q)
    if len(s) < 2:
        return None
    問 = s[-1]
    全 = " ".join(s[:-1])
    比例 = []
    for m in re.finditer(rf"\b(?:uses?|used|loses?|lost|misplaced|gave away|gives away|sold|sells|ate|eats|spent|spends|donated|broke)\s+(\d+(?:\.\d+)?%|half|a third|one third|a quarter|one quarter|a fourth|one fourth|a fifth|one fifth|two thirds|\d+/\d+)(?: of)?\b", 全, flags=re.I):
        w = m.group(1).lower()
        f = Fraction(w[:-1]) / 100 if w.endswith("%") else (Fraction(w) if "/" in w else {"half": Fraction(1, 2), "a third": Fraction(1, 3), "one third": Fraction(1, 3),
             "a quarter": Fraction(1, 4), "one quarter": Fraction(1, 4), "a fourth": Fraction(1, 4), "one fourth": Fraction(1, 4), "a fifth": Fraction(1, 5),
             "one fifth": Fraction(1, 5), "two thirds": Fraction(2, 3)}[w])
        if not 0 < f < 1:
            return None
        比例.append(f)
    if len(比例) < 2 or re.search(r"(?i)\b(?:twice|double|tripled?|times|more|bought|buys|found|finds|received|receives|got|gets|added|adds|collected|won|earned)\b", 全):
        return None
    # 第二步以後一定要指「剩下的」（of what is left／of the rest／of the remaining／Of the cards he still had）
    if not re.search(r"(?i)\bof (?:what (?:is|was) left|the rest|the remaining|those left)\b|\bof the [a-z]+ (?:he|she|they) still had\b|\bremaining\b|\bwhat remained\b", 全):
        return None
    ns = re.findall(r"(?<![\w./%])\d+(?:\.\d+)?(?![\w/%])", 全 + " " + 問)
    留 = Fraction(1)
    for f in 比例:
        留 *= 1 - f
    mq_left = re.match(r"(?i)how many [a-z ]*?(?:does|did|do) (?:she|he|they|[A-Z][a-z]+) have (?:left|now|remaining)\??$|how many [a-z ]*?(?:are|were) left\??$", 問)
    mq_start = re.search(r"(?i)\b(?:at first|at the start|to begin with|in the beginning|originally|initially)\b", 問)
    if mq_left and len(ns) == 1:
        起 = Fraction(ns[0])
        v = 起 * 留
        if v.denominator != 1:
            return _拒("百分比剩餘鏈：非整數")
        return _ok(v, [f"短句：起點 {起}；依序留下 " + "×".join(str(1 - f) for f in 比例), f"所求：{起}×{留}＝{v}"])
    me = re.search(r"(?i)\b(?:ended up with|was left with|is left with|had|has) (\d+)(?: [a-z]+)?(?: left)?\b", 全 + " " + 問)
    if mq_start and me and len(ns) == 1:
        末 = Fraction(me.group(1))
        v = 末 / 留
        if v.denominator != 1:
            return _拒("百分比剩餘鏈：反推非整數")
        return _ok(v, [f"短句：剩 {末}＝起點×" + "×".join(str(1 - f) for f in 比例), f"所求：起點＝{末}÷{留}＝{v}"])
    return None


_十51 = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_分51詞 = {"half": Fraction(1, 2), "a half": Fraction(1, 2), "a third": Fraction(1, 3), "one-third": Fraction(1, 3), "one third": Fraction(1, 3),
          "a quarter": Fraction(1, 4), "one-quarter": Fraction(1, 4), "one quarter": Fraction(1, 4), "a fourth": Fraction(1, 4), "a fifth": Fraction(1, 5),
          "two-thirds": Fraction(2, 3), "two thirds": Fraction(2, 3), "three-quarters": Fraction(3, 4), "three quarters": Fraction(3, 4)}


def _數字化51(t):
    t = re.sub(r"(?i)\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:-(one|two|three|four|five|six|seven|eight|nine))?\b",
               lambda m: str(_十51[m.group(1).lower()] + (_個[m.group(2).lower()] if m.group(2) else 0)), t)
    t = re.sub(r"(?i)\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen)\b(?=\s+(?:pieces|pounds|bags|boxes|dollars|[a-z]+s)\b)",
               lambda m: str(_個[m.group(1).lower()]), t)
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)


def 其餘帳(q):
    """總量 → 依序拿掉（P% of 總量／P% of what's left＝當下帳／固定量 N）→ 剩下的「the rest」就是所問。
    手拆 train-801：500；−10%×500＝50（tax）；−55（bill）；−10%×500＝50（tithe）→ 345。train-2142：400；−50%＝200；−25% of what's left＝50 → 150。
    綁定：每個數都要吃到；「of what's left／of the remaining」＝當下帳，其餘百分比＝總量；問句要問 left／the rest 的動作（sold／saved／fed）。"""
    t = _數字化51(q)
    s = _句們50(t)
    if len(s) < 2 or "?" not in s[-1]:
        return None
    問 = s[-1]
    陳 = s[:-1]
    mi = re.match(r"(?i)^if (.+?), ((?:how|what).+)$", 問)
    if mi:
        # 總量在 If 子句（If Carson harvests 400 pounds of seaweed, how many …）且陳述的第一個數是百分比 → 總量提到最前
        首 = next((x for x in 陳 if re.search(r"\d", x)), "")
        陳 = ([mi.group(1)] + 陳) if re.search(r"%|\bpercent\b", 首) else (陳 + [mi.group(1)])
        問 = mi.group(2)
    if re.search(r"(?i)\b(?:more|increase|increased|raise|bonus|commission|interest|earns?|times|twice|double|each day|per day|every|average)\b", " ".join(陳)):
        return None
    子們 = [c.strip() for st in 陳 for c in re.split(r"(?i),? and (?=the rest|\d|another|gives|pays|spends)|; |, (?=and the rest|the rest|while)", st) if c.strip()]
    起 = None
    帳 = None
    步 = []
    尾動 = None
    用 = 0
    for c in 子們:
        有數 = re.search(r"\d", c)
        if re.search(r"(?i)\bthe rest\b|\bthe remainder\b|\bwhatever is left\b", c):
            if 有數 or 尾動:
                return None
            mv = re.search(r"(?i)\b(?:the rest|the remainder)(?: of [a-z ]+?)? (?:is|are|was|were|will be|goes|go) ([a-z]+)", c)
            尾動 = (mv.group(1).lower() if mv else "rest")
            continue
        if not 有數:
            continue
        if 起 is None:
            mp = re.search(r"(\d+) [a-z]+ (?:with|of|holding|containing) (\d+) [a-z]+(?: each)?\b", c)
            if mp:
                起 = Fraction(mp.group(1)) * Fraction(mp.group(2)); 用 += 2
            else:
                ns = re.findall(r"(?<![\w./%])\$?(\d+(?:\.\d+)?)(?![\w/%])", c)
                if len(ns) != 1 or re.search(r"%|\bpercent\b", c):
                    return None
                起 = Fraction(ns[0]); 用 += 1
            帳 = 起
            步.append(f"起點 {起}")
            continue
        mp = re.search(r"(\d+(?:\.\d+)?)(?:%| percent)", c)
        if mp:
            p = Fraction(mp.group(1)) / 100
            當 = re.search(r"(?i)\bof (?:what's left|what is left|what was left|the remaining|the rest|that|those|these)\b", c)
            減 = p * (帳 if 當 else 起)
            步.append(f"−{p}×{'當下' if 當 else '總量'}＝{減}")
            帳 -= 減; 用 += 1
            if len(re.findall(r"\d+(?:\.\d+)?", c)) != 1:
                return None
            continue
        ns = re.findall(r"(?<![\w./%])\$?(\d+(?:\.\d+)?)(?![\w/%])", c)
        if len(ns) != 1 or not re.search(r"(?i)\b(?:rotten|kept|keep|keeps|bill|pays?|paid|spends?|spent|lost|broken|used|uses|eaten|ate|gives?|gave|donated|sold|is|are|were|will be)\b", c):
            return None
        帳 -= Fraction(ns[0]); 用 += 1
        步.append(f"−{ns[0]}")
    if 起 is None or len(步) < 3 or not any("×" in x for x in 步):
        return None
    # 只收一本帳：陳述裡出現第二個人名（Her friend sold Ann 4 pens）＝別人的事件，交帳外句濾除，不在這裡扣
    人 = {w for w in re.findall(r"\b[A-Z][a-z]+\b", " ".join(陳)) if w not in ("If", "The", "A", "An", "He", "She", "They", "It", "Her", "His", "Their", "Then", "Of", "There", "Mr", "Mrs", "Ms", "Dr", "Tax")}
    if len(人) > 1:
        return None
    全數 = re.findall(r"(?<![\w./])\$?(\d+(?:\.\d+)?)(?![\w/])", " ".join(陳) + " " + 問)
    if 用 != len(全數):
        return None
    if 尾動:
        if 尾動 != "rest" and not re.search(rf"(?i)\b{re.escape(尾動[:4])}", 問):
            return None
    elif not re.search(r"(?i)\b(?:left|remain|remaining|still have)\b", 問):
        return None
    if 帳 <= 0:
        return _拒("其餘帳：剩下非正")
    return _ok(帳, ["短句：" + "；".join(步), f"所求：剩下（the rest）＝{帳}"])


def 價表折稅(q):
    """品項價表（n X at $p each／a $p X／X costs $p）合計 → 整單百分比（discount／% off／reduced → ×(1−p)；tax／service charge／tip → ×(1＋p)）
    → 問付多少（pay／spend／final cost／total cost／bring）或找零（change from $B）。
    手拆 train-1043：2500＋3500＋2000＝8000；10% discount on everything → 7200。train-1500：40＋15＋25＝80；＋10%＋5% → 92；100−92＝8。
    綁定：百分比句要是整單（everything／all／the bill／the store／in all／whole）或只有一個品項；每個數都要吃到。"""
    t = _數字化51(q)
    t = re.sub(r"(?i)\b(a|an|one)\b(?= (?:pair|set|box|bag|dress|shirt|coat|pound|loaf|carton))", "1", t)
    t = re.sub(r"\b(Mr|Mrs|Ms|Dr)\. ", r"\1 ", t)
    s = _句們50(t)
    if len(s) < 2 or "?" not in s[-1]:
        return None
    問 = s[-1]
    全 = " ".join(s)
    if re.search(r"(?i)\b(?:before|without|original|regular|undiscounted|saved?|savings?|discount amount|how much (?:of a )?discount|tax amount|how much tax)\b", 問):
        return None       # 卡兩臂：問折扣前／省多少／稅額 → 不是整單付款（件價合計-2 舊答 243，應 270）
    if re.search(r"(?i)\b(?:profit|sells?|sold|earns?|per hour|an hour|per day|each day|every|week|month|split|share|half|times|coupon|budget|left over|apples? (?:which|that))\b", 全):
        return None
    項 = []
    用 = 0
    for m in re.finditer(r"(?i)\b(\d+) ([a-z]+(?: [a-z]+){0,3}?) (?:at|for) \$(\d+(?:\.\d+)?)(?: each| apiece| per [a-z]+)?\b", t):
        項.append((Fraction(m.group(1)), Fraction(m.group(3)))); 用 += 2
    for m in re.finditer(r"(?i)\b(?:a|an|1) \$(\d+(?:\.\d+)?) (?:pair of )?[a-z]+", t):
        項.append((Fraction(1), Fraction(m.group(1)))); 用 += 1
    for m in re.finditer(r"(?i)\b(?:the|a|an|1) ([a-z]+(?: [a-z]+){0,2}) (?:costs?|was|is|are|were|priced at|sells for)(?: only)? \$(\d+(?:\.\d+)?)(?! each| apiece)\b", t):
        項.append((Fraction(1), Fraction(m.group(2)))); 用 += 1
    for m in re.finditer(r"(?i)\b(?:original price|regular price|price) (?:is|was|of) \$(\d+(?:\.\d+)?)\b", t):
        項.append((Fraction(1), Fraction(m.group(1)))); 用 += 1
    m = re.search(r"(?i)\beverything else has a combined cost of \$(\d+(?:\.\d+)?)", t)
    if m:
        項.append((Fraction(1), Fraction(m.group(1)))); 用 += 1
    if not 項:
        return None
    合 = sum(n * p for n, p in 項)
    倍 = Fraction(1)
    步 = []
    for m in re.finditer(r"(\d+(?:\.\d+)?)%( (?:off|discount|tip|service charge|tax|sales tax))?", t):
        p = Fraction(m.group(1)) / 100
        前後 = t[max(0, m.start() - 60):m.end() + 60].lower()
        句 = next((x for x in s if m.group(0) in x), "")
        if re.search(r"\b(?:discount|off|reduced|sale|cheaper)\b", 句, re.I):
            號 = -1
        elif re.search(r"\b(?:tax|service charge|tip|gratuity|fee)\b", 句, re.I):
            號 = 1
        else:
            return None
        if len(項) > 1 and not re.search(r"\b(?:everything|all|the bill|bill includes|the store|in all|whole|entire|total|tax is|sales tax)\b", 句, re.I):
            return _拒("價表折稅：百分比沒說是整單")
        倍 += 號 * p
        用 += 1
        步.append(f"{'−' if 號 < 0 else '＋'}{m.group(1)}%")
    if not 步:
        return None
    總 = 合 * 倍
    mc = re.search(r"(?i)\bchange\b.*\bfrom (?:his|her|their|the) \$(\d+(?:\.\d+)?)", 問) or (re.search(r"(?i)\bchange\b", 問) and re.search(r"(?i)\bgave [a-z ]*?\$(\d+(?:\.\d+)?)", 全))
    if mc:
        B = Fraction(mc.group(1)); 用 += 1
        v = B - 總
        所 = f"找零＝{B}−{總}"
    elif re.search(r"(?i)\b(?:pay|paid|spend|spent|final cost|total cost|cost of|bring|how much (?:will|does|did|do) [a-z ]+ cost)\b", 問):
        v = 總
        所 = f"付＝{總}"
    else:
        return None
    全數 = re.findall(r"(?<![\w./])(\d+(?:\.\d+)?)(?![\w/])", _數字化51(q))
    if 用 != len(全數):
        return _拒(f"價表折稅：數字沒吃完 {用}≠{len(全數)}")
    if v <= 0:
        return None
    return _ok(v, ["短句：" + "＋".join(f"{n}×{p}" for n, p, in 項) + f"＝{合}", "整單：" + "".join(步) + f" → ×{倍}＝{總}", f"所求：{所}"])


_容器51 = r"(?:packs?|packets?|bags?|boxes|box|sheets?|cartons?|cases?|crates?|jars?|bundles?|rolls?|sets?|bottles?|cans?|bunches|bunch|baskets?|trays?|buckets?)"
缺量標記 = "【缺量：每包幾個】"


def 包數缺量(q):
    """主 agent 急件（NIM 第八輪 A1四十九-單帳-反包數 三題：Maria purchased 4 packs of pencils／Kevin got 2 sheets of stickers／Aisha found 5 bags of marbles，
    沒說一包幾個 → 應拒；英文讀解 已拒，但 引擎 後備 程式讀題 答 10／22／5）：
    題目用「N 容器 of X」進出所問的 X，全題卻沒給每個容器裝幾個 → 回拒答結果並在 拒因 加標記 缺量標記（【缺量：每包幾個】），
    讓 引擎 看到標記就不再交後備路（X 線接）。只標記、不給答案；放在本模組最後（前面任何說法答得出就輪不到）。A1五十一=0 關。"""
    if 全關51() or _深50[0]:
        return None
    s = _句們50(q)
    if len(s) < 2 or "?" not in s[-1]:
        return None
    X = re.match(r"(?i)how many ([a-z]+)", s[-1])
    if not X:
        return None
    x = _幹(X.group(1).lower())
    全 = " ".join(s)
    包們 = [m for m in re.finditer(rf"(?i)\b(\d+|{'|'.join(_個)}) ({_容器51}) of ([a-z]+)\b", 全) if _幹(m.group(3).lower()) == x]
    if not 包們:
        return None
    for m in 包們:
        容 = m.group(2).lower().rstrip("s")
        容 = "box" if 容 in ("boxe", "box") else ("bunch" if 容.startswith("bunche") else 容)
        if re.search(rf"(?i)\b(?:each|every|per|a|one|1|the) {容}e?s? (?:of [a-z]+ )?(?:has|have|had|holds?|held|contains?|contained|comes? with|includes?)\b|"
                     rf"\b\d+ [a-z]+ (?:in|per) (?:each|every|a|one|1) {容}\b|\b{容}e?s? (?:of|with|holding|containing) \d+\b|\b\d+ [a-z]+ (?:each|apiece)\b|"
                     rf"\b{容}e?s? (?:that|which) (?:hold|contain|have)\b|\bin each\b|\bper {容}\b", 全):
            return None
        # A1 第五十九任【改動】（主 agent 轉 視窗Claude／Codex：12 trays of cookies with 8 cookies on each tray → 誤標【缺量】且擋後備路）：
        #   每容器量的證據 in／on／per 都認，但要綁同一物（N X）和同一容器（each/every/a/one/per 容器）。A1五十九=0 → 舊路。
        if os.environ.get("A1五十九") != "0":
            for mm in re.finditer(rf"(?i)\b\d+ ([a-z]+) (?:in|on|inside|per) (?:each|every|a|one|1|the) {容}e?s?\b|\b\d+ ([a-z]+) per {容}\b", 全):
                if _幹((mm.group(1) or mm.group(2)).lower()) == x:
                    return None
    return f"缺量·包數缺量", {"status": "refuse", "路由": "英文讀解", "value": None, "推測": False,
                         "拒因": f"{缺量標記}題目用「{包們[0].group(0)}」進出 {X.group(1)}，沒給每{包們[0].group(2).rstrip('s')}幾個（缺資訊，不交後備路）",
                         "過程": [f"{缺量標記}{包們[0].group(0)}：每{包們[0].group(2).rstrip('s')}幾個沒給 → 缺資訊，拒答（不猜、不交後備路）"]}


def _時長51(t):
    """一段時間 → 小時（Fraction）；N hours／N minutes／half an hour／an hour／N hour(s) and M minutes／1.5 hours。讀不出 → None。"""
    t = t.lower()
    m = re.search(r"\b(\d+(?:\.\d+)?|an?|one) hours? and (\d+) minutes?\b", t)
    if m:
        return (Fraction(1) if not m.group(1)[0].isdigit() else Fraction(m.group(1))) + Fraction(m.group(2)) / 60
    if re.search(r"\bhalf an hour\b", t):
        return Fraction(1, 2)
    if re.search(r"\ban hour and a half\b", t):
        return Fraction(3, 2)
    m = re.search(r"\b(\d+(?:\.\d+)?|an?|one) hours?\b", t)
    if m:
        return Fraction(1) if not m.group(1)[0].isdigit() else Fraction(m.group(1))
    m = re.search(r"\b(\d+(?:\.\d+)?) minutes?\b", t)
    if m:
        return Fraction(m.group(1)) / 60
    return None


_長詞51 = r"\b(?:length|lengthwise|long way|end to end|from one end\b[^.,]*\bto the other|down the [a-z ]*?(?:lake|bay|pond|lagoon|river))\b"
_寬詞51 = r"\b(?:width|widthwise|short way|side to side|from one side\b[^.,]*\bto the other|across its (?:narrower )?width)\b"


def 速度面積(q):
    """速度：距離＝速率×時間；面積：長×寬。以速率 v 走長邊 t1、寬邊 t2 → 長＝v·t1、寬＝v·t2 → 面積＝長×寬（mph → 平方哩；問 acres ×640；km/h → 平方公里）。
    手拆（NIM 第四輪 速度面積-5#0）：9 mph；長 2 小時＝18 哩；寬 20 分＝3 哩 → 54 平方哩。
    綁定：每條邊的速率要是走那條邊的人／船的（兩人各有速率 → 各用各的；別人的速率句當旁觀）；陳述的數都要吃到（旁觀人的速率除外）；
    問句單位要是 square miles／acres／square kilometers 或只問 area（預設平方哩）；虛構單位（florb units）→ 拒。
    【預設關】外池兩臂第五次：繞過既有速度面積族的守門，卡新錯 16 → 改由 速度面積改寫 交回原族；A1五十一速度面積=1 才開本解法。"""
    if os.environ.get("A1五十一速度面積") != "1":
        return None
    s = _句們50(_數字化51(q))
    if len(s) < 2 or not ("?" in s[-1] or re.match(r"(?i)(?:compute|find|calculate|determine|what)\b", s[-1])):
        return None
    問 = s[-1]
    if not re.search(r"(?i)\barea\b|\bsquare (?:miles|kilometers|km)\b|\bacres\b|\bhow many square\b|\bcover\b", 問):
        return None
    if re.search(r"(?i)\bunits?\b|\bsquare (?!miles|kilometers|km)[a-z]+", 問) and not re.search(r"(?i)\bacres\b", 問):
        return _拒("速度面積：問句單位不是平方哩／公頃／英畝")
    速們 = []      # (句序, 主詞名或 None, 速率, 單位)
    for i, st in enumerate(s[:-1]):
        for m in re.finditer(r"(?i)(\d+(?:\.\d+)?) (mph|miles? per hour|miles an hour|km per hour|kilometers per hour|km/h)", st):
            名 = re.findall(r"\b[A-Z][a-z]+\b", st[:m.start()])
            名 = [w for w in 名 if w not in ("A", "An", "The", "It", "She", "He", "Pedaling", "Rowing", "Captain")]
            速們.append((i, 名[0] if 名 else None, Fraction(m.group(1)), "km" if "k" in m.group(2).lower() else "mi"))
    if not 速們 or len({u for *_, u in 速們}) != 1:
        return None
    邊 = {}
    用 = 0
    for i, st in enumerate(s[:-1]):
        有長 = re.search(_長詞51, st, re.I)
        有寬 = re.search(_寬詞51, st, re.I)
        片們 = re.split(r"(?i)(?<!hour)(?<!hours),? (?:while|whereas|but|and then|then|and) (?=[a-z]*\s*(?:crossing|going|sailing|paddling|traveling|travelling|measuring|a trip|it|the|its|she|he|just|only|crosses|paddles|across|along|to|\d))", st) if 有長 and 有寬 else [st]
        for 片 in 片們:
            長 = re.search(_長詞51, 片, re.I)
            寬 = re.search(_寬詞51, 片, re.I)
            if not 長 and not 寬:
                continue
            if 長 and 寬:
                return None
            t = _時長51(片)
            if t is None:
                continue
            k = "長" if 長 else "寬"
            if k in 邊:
                return None
            名 = [w for w in re.findall(r"\b[A-Z][a-z]+\b", st) if w not in ("A", "An", "The", "It", "She", "He", "Crossing", "Going", "Sailing", "Paddling", "Traveling", "Measuring", "Captain")]
            邊[k] = (i, t, 名[0] if 名 else None)
            用 += len(re.findall(r"\d+(?:\.\d+)?", re.sub(r"(?i)\ban? hour\b|half an hour", "", 片)))
    if set(邊) != {"長", "寬"}:
        return None

    def 速於(i, 名):
        # 同一句有速率 → 用它；否則找同名的人的速率；再不然唯一速率；兩人以上沒法綁 → None
        同句 = [v for j, n, v, u in 速們 if j == i]
        if 同句:
            return 同句[0]
        if 名:
            同名 = [v for j, n, v, u in 速們 if n == 名]
            if 同名:
                return 同名[0]
        前 = [v for j, n, v, u in 速們 if j < i]
        if len({v for *_, v, _u in 速們}) == 1:
            return 速們[0][2]
        return 前[-1] if 名 is None and 前 and len(速們) == 1 else None
    v長 = 速於(邊["長"][0], 邊["長"][2])
    v寬 = 速於(邊["寬"][0], 邊["寬"][2])
    if v長 is None or v寬 is None:
        # 代名主詞：Mia pedals at 18 mph … Lucas pedals at 24 mph … She needs 30 minutes → 用帳主（第一句的人）的速率
        首名 = 速們[0][1]
        if 首名 and all(n for _, n, _, _ in 速們):
            v長 = v長 or 速們[0][2]
            v寬 = v寬 or 速們[0][2]
        else:
            return _拒("速度面積：速率綁不到邊")
    全數 = re.findall(r"(?<![\w./])(\d+(?:\.\d+)?)(?![\w/])", " ".join(s[:-1]))
    if len(全數) != 用 + len(速們):         # 每個數不是速率就是某條邊的時間（rings her bell 6 times → 拒）
        return _拒("速度面積：數字沒吃完")
    單 = 速們[0][3]
    長 = v長 * 邊["長"][1]
    寬 = v寬 * 邊["寬"][1]
    面 = 長 * 寬
    if re.search(r"(?i)\bacres\b", 問):
        if 單 != "mi":
            return None
        面 *= 640
        所單 = "acres（1 平方哩＝640 acres）"
    else:
        所單 = "平方哩" if 單 == "mi" else "平方公里"
    return _ok(面, [f"短句：長＝{v長}×{邊['長'][1]}＝{長}；寬＝{v寬}×{邊['寬'][1]}＝{寬}", f"所求：面積＝長×寬＝{面} {所單}"])


def 速度面積改寫(q):
    """外池兩臂（第五次）抓到：自己另寫的 速度面積 解法繞過 A1三十九／四十二／四十六 既有守門（反寬物／反人／訪客／接手／hectares／雙單位…16 張卡新錯）
    → 速度面積 解法改預設關（A1五十一速度面積=1 才開）；改成「說法改寫 → 交回既有速度面積族重讀」，守門照舊由原族負責：
      lengthwise／the long way／from one end … to the other → across its length；widthwise／side to side → across its width；
      half an hour → 30 minutes；an hour and a half → 90 minutes；Compute／Find … area. → What is … area?"""
    t = q
    for a, b in ((r"(?i)\blengthwise\b", "across its length"), (r"(?i)\bwidthwise\b", "across its width"),
                 (r"(?i)\bhalf an hour\b", "30 minutes"), (r"(?i)\ban hour and a half\b", "90 minutes"),
                 (r"(?i)\bfrom one end of the ([a-z]+) to the other\b", r"across the length of the \1"),
                 (r"(?i)\bfrom one side (?:of the [a-z]+ )?to the other\b", "across its width")):
        t = re.sub(a, b, t)
    t = re.sub(r"(?i)(?:^|(?<=[.!?] ))(?:Compute|Find|Calculate|Determine) (the [^.?]*?\barea\b[^.?]*)\.\s*$", lambda m: "What is " + m.group(1) + "?", t)
    旁 = []
    if os.environ.get("A1五十三") != "0":
        t, 旁 = _速度旁觀53(t)
    if t == q or _深50[0]:
        return None
    r = _子解51(t)
    if r is None or Fraction(r["value"]) <= 0:
        return _拒("速度面積改寫：改寫後重讀仍拒")
    o = _ok(r["value"], ["說法改寫〔速度面積〕：lengthwise＝across its length／half an hour＝30 minutes／Compute … area.＝What is … area?", "改寫後重讀：" + t] +
            [f"旁觀句（不是走邊的人，略過）：{x}" for x in 旁] + [str(x) for x in r.get("過程", [])][-6:])
    if 旁:
        o["通報"] = [f"【未用：干擾】數字 {n}（旁觀句：{x}）" for x in 旁 for n in re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", x)]
    return o


_長寬53 = r"(?i)\b(?:length|width|lengthwise|widthwise|long way|short way|side to side|end to end)\b"


def _速度旁觀53(t):
    """A1 第五十三任【新增】（主 agent 轉讀英文三六：A1五十一 速度面積 改預設關後 NIM 讀英文 代名主詞-2／旁觀名-1 6 題 對→拒）。
    手拆（代名主詞-2#0）：Mia pedals at 18 mph.｜She needs 1 hour … across the length of the rectangular park.｜Lucas pedals at 24 mph.（旁觀人自己的速率）｜
      Mia waves at Lucas.（互動句，無數）｜She needs 30 minutes … width of the park. → 長 18×1＝18、寬 18×½＝9 → 162。
    改寫：拿掉「旁觀人 B 自己的速率句」和「P 對 B 的互動句」，再交回原族重讀（守門照舊由原族負責）。
    條件（任一不符就不改）：P＝第一句的主詞名、有速率；B 只出現在要拿掉的句子裡；拿掉的句子沒有 length／width；
      每句走邊句的主詞是 P 的名字、或代名詞且前一句（拿掉前）的主詞是 P（Mia waves at Lucas. She … → She＝Mia）；
      B 的速率句後面緊接的走邊句用代名詞 → 不改（She 可能指 B）。→ (改寫後, 拿掉的句子們)"""
    s = _句們50(t)
    if len(s) < 4:
        return t, []
    主 = lambda st: (re.match(r"([A-Z][a-z]+)\b", st) or [None, None])[1]
    m0 = re.match(r"(?:A [a-z ]+ (?:captained|driven|steered|rowed) by )?([A-Z][a-z]+)\b", s[0])
    if not m0 or not re.search(r"(?i)\d+(?:\.\d+)? (?:mph|miles? per hour|km/h)", s[0]):
        return t, []
    P = m0.group(1)
    if P in ("A", "An", "The", "It", "She", "He"):
        return t, []
    拿, 旁人 = [], set()
    for i, st in enumerate(s[:-1]):
        if i == 0:
            continue
        n = 主(st)
        if n and n != P and n not in ("It", "She", "He", "They", "Sailing", "Going", "Crossing", "Paddling", "Rowing") and \
                re.fullmatch(r"(?i)[A-Z][a-z]+ [a-z]+(?: a [a-z]+)? at \d+(?:\.\d+)? (?:mph|miles? per hour)\.", st):
            拿.append(i); 旁人.add(n)
            continue
        mi = re.fullmatch(rf"{P} (?:waves|nods|smiles|signals|shouts|calls|winks|points|looks|glances|calls out|waved|nodded|smiled|signaled)(?: to| at)? ([A-Z][a-z]+)(?: [a-z ]+)?\.", st)
        if mi:
            拿.append(i); 旁人.add(mi.group(1))
    if not 拿 or not 旁人:
        return t, []
    for i in 拿:
        if re.search(_長寬53, s[i]):
            return t, []
    for i, st in enumerate(s):
        if i in 拿:
            continue
        if any(re.search(rf"\b{b}\b", st) for b in 旁人):
            return t, []                                   # 旁觀人在走邊句／問句裡出現 → 可能接手 → 不改
        if re.search(_長寬53, st) and i > 0:
            n = 主(st)
            if n == P:
                continue
            前 = s[i - 1]
            if i - 1 in 拿 and 主(前) != P:
                return t, []                               # 前一句主詞是旁觀人 → 代名詞可能指他
    留 = [st for i, st in enumerate(s) if i not in 拿]
    return " ".join(留), [s[i] for i in 拿]


def 面積塗層(q):
    """面積 A 平方呎、一加侖蓋 C 平方呎、塗 K 層 → 加侖數＝⌈A×K÷C⌉（買整加侖）。
    手拆（NIM 面積塗層-3#0）：600×2÷200＝6。綁定：三個數剛好；問 gallons；沒說層數 → K＝1 但要 coats 字樣不在。"""
    t = _數字化51(q)
    s = _句們50(t)
    if len(s) < 2:
        return None
    問 = s[-1]
    if not re.search(r"(?i)\bhow many (?:gallons|cans|liters|quarts)\b", 問):
        return None
    全 = " ".join(s)
    mA = re.search(r"(?i)(\d+(?:\.\d+)?) square (feet|foot|meters|metres|yards)\b", 全)
    mC = re.search(r"(?i)\b(?:gallon|can|liter|quart)s?\b[^.]*?\b(?:covers?|treats?|can cover|paints?)\b[^.]*?(\d+(?:\.\d+)?) square (feet|foot|meters|metres|yards)\b", 全)
    if not mA or not mC:
        return None
    if mA.start() == mC.start(1):
        return None
    if mA.group(2)[:4] != mC.group(2)[:4]:
        return _拒("面積塗層：單位不同")
    mK = re.search(r"(?i)\b(\d+) coats?\b", 全)
    K = Fraction(mK.group(1)) if mK else Fraction(1)
    全數 = re.findall(r"(?<![\w./])(\d+(?:\.\d+)?)(?![\w/])", 全)
    if len(全數) != 2 + (1 if mK else 0):
        return _拒("面積塗層：數字沒吃完")
    A, C = Fraction(mA.group(1)), Fraction(mC.group(1))
    import math
    v = Fraction(math.ceil(A * K / C))
    return _ok(v, [f"短句：面積 {A}×{K} 層＝{A * K}；每加侖 {C}", f"所求：⌈{A * K}÷{C}⌉＝{v}"])


_說法們51 = (("和差", 和差), ("修飾改寫", 修飾改寫), ("式差問", 式差問), ("百分比剩餘鏈", 百分比剩餘鏈), ("其餘帳", 其餘帳), ("價表折稅", 價表折稅),
            ("速度面積改寫", 速度面積改寫), ("速度面積", 速度面積), ("面積塗層", 面積塗層))
觸發詞["速度面積"] = {"mph", "per hour", "an hour"}
觸發詞["速度面積改寫"] = {"lengthwise", "widthwise", "half an hour", "an hour and a half", "from one end", "from one side", "compute", "find", "calculate", "determine",
                     "waves", "nods", "smiles", "signals", "shouts", "winks", "glances", "points", "mph"}   # A1 第五十三任：旁觀句改寫
_說法族49["速度面積改寫"] = "率乘量"
觸發詞["面積塗層"] = {"square"}
_說法族49["速度面積"] = "率乘量"
_說法族49["面積塗層"] = "率乘量"
觸發詞["價表折稅"] = {"%"}
_說法族49["價表折稅"] = "合計句"
觸發詞["其餘帳"] = {"rest", "remainder", "left", "remaining"}
for _名, _族 in (("和差", "合計句"), ("修飾改寫", "關係網通用"), ("式差問", "關係網通用"), ("百分比剩餘鏈", "部分比例"), ("其餘帳", "單帳鏈")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)
觸發詞["和差"] = {"more", "fewer"}
觸發詞["修飾改寫"] = {"friend", "brother", "sister", "cousin", "classmate", "neighbor", "than she did", "than he did", "tonight", "today", "yesterday", " of her ", " of his ", ", "}
觸發詞["式差問"] = {"half", "third", "quarter", "twice", "times"}
觸發詞["百分比剩餘鏈"] = {"%", "half", "third", "quarter", "fourth", "fifth", "/"}


# ─────────────── A1 第五十二任【新增】：NIM 第四輪 A1 剩餘拒答（前面全部說法都拒時才試；掛進原族）───────────────
# 開關：環境變數 A1五十二=0；--不要A1四十七<說法名或族名>。
#   總量分配·分裝箱寬：每 Y 裝 N 個 X ＋ K 個 Y 到貨 ＋（拿掉 m 個 X）＋ 剩下的 X 改裝成每 Z P 個 → (N·K−m)÷P
#   率乘量·兩段工時倍：做 V1 要 N 分 ＋ 做 V2 要 V1 的 K 倍時間 ＋ 問 V1、V2 合計 → N＋K·N
#   單帳鏈·取走說法：grabbed／peeled off／scooped＝took、the N X that remained＝the remaining N X、found the last N X and took them away＝took the last N X
#                   （反推起始；改寫後整條 A1 鏈重讀）
#   關係網通用·無名親屬：his brother／her sister（後面沒接名字）整題當同一個人 → 改成 Brother／Sister 重讀
#   單帳鏈·那量倍：received a shipment of K times that amount＝received K times as many X（X＝前一句的物）
def 全關52():
    return os.environ.get("A1五十二") == "0"


def 分裝箱寬(q):
    """手拆（NIM 分裝箱-反物#0）：A warehouse stores 45 balls in each box. Six boxes of balls arrived at the gym. The coach drank 8 bottles of water.
    The leftover balls are divided into tubes of 9 each. How many tubes of balls are there? → balls＝45×6＝270（coach 的水＝帳外句，不動 balls）→ 270÷9＝30。
    綁定：到貨的容器＝每容器句的容器、物一致；拿掉的物是 X 才扣；別物的拿掉句＝帳外句（A1五十帳外句=0 時拒）；數字全吃；整除才答。"""
    t = _數字化51(q)
    t = re.sub(r"(?i)\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\b(?= [a-z]+ of )", lambda m: str(_個[m.group(1).lower()]), t)
    s = _句們50(t)
    if len(s) < 4 or "?" not in s[-1]:
        return None
    問 = s[-1]
    單 = _A46()._A42()._單
    每, 到, 拿, 分, 外 = None, None, [], None, []
    for st in s[:-1]:
        m = (re.search(r"(?i)\b(\d+) ([a-z]+) in each ([a-z]+)\b", st) or None)
        m2 = re.match(r"(?i)^each ([a-z]+) (?:holds|contains|has|can hold|fits) (\d+) ([a-z]+)\.?$", st)
        if m and 每 is None and not re.search(r"(?i)\b(?:arrived|delivered|brought|shipped|sent)\b", st):
            每 = (Fraction(m.group(1)), 單(m.group(2)), 單(m.group(3)))
            continue
        if m2 and 每 is None:
            每 = (Fraction(m2.group(2)), 單(m2.group(3)), 單(m2.group(1)))
            continue
        m = re.search(r"(?i)\b(\d+) ([a-z]+) of ([a-z]+) (?:arrived|were delivered|were brought|were shipped|were sent|came|were taken)\b", st)
        if m and 到 is None:
            到 = (Fraction(m.group(1)), 單(m.group(2)), 單(m.group(3)))
            continue
        m = re.search(r"(?i)\bthe (?:remaining|leftover) ([a-z]+) (?:are|were) (?:packed|placed|put|divided|sorted|grouped|split|repacked|bundled) into (?:smaller |bigger |larger )?([a-z]+) of (\d+)(?: each)?\.?$", st)
        if m and 分 is None:
            分 = (單(m.group(1)), 單(m.group(2)), Fraction(m.group(3)))
            continue
        m = re.match(r"(?i)^(?:the [a-z]+(?: [a-z]+)?|[A-Z][a-z]+|(?:she|he|they)) (?:have |has |had )?(?:ate|eaten|sold|removed|took|taken|dropped|lost|broke|broken|spilled|drank|used) (\d+) ([a-z]+)(?: of [a-z]+)?\.?$", st)
        if m:
            拿.append((Fraction(m.group(1)), 單(m.group(2)), st))
            continue
        return None
    if not (每 and 到 and 分):
        return None
    N, X, Y = 每
    K, Y2, X2 = 到
    if Y2 != Y or X2 != X or 分[0] != X:
        return None
    mq = re.match(r"(?i)^how many ([a-z]+)(?: of ([a-z]+))? (?:are|were) (?:there|made|filled|needed)\?$", 問)
    if not mq or 單(mq.group(1)) != 分[1] or (mq.group(2) and 單(mq.group(2)) != X):
        return None
    扣 = Fraction(0)
    for m_, 物, st in 拿:
        if 物 == X:
            扣 += m_
        elif 物 in (Y, 分[1]):
            return None
        else:
            if os.environ.get("A1五十帳外句") == "0":
                return None
            外.append(st)
    全數 = re.findall(r"(?<![\w./])(\d+(?:\.\d+)?)(?![\w/])", " ".join(s[:-1]))
    if len(全數) != 3 + len(拿):
        return None
    總 = N * K - 扣
    if 總 <= 0:
        return None
    v = 總 / 分[2]
    if v.denominator != 1:
        return _拒("分裝箱寬：分不完（不整除）")
    o = _ok(v, [f"短句：每 {Y} {N} 個 {X}；{K} 個 {Y} 到貨 → {X}＝{N}×{K}＝{N * K}"] +
            ([f"短句：拿掉 {扣} 個 {X} → {總}"] if 扣 else []) +
            [f"帳外句（跟 {X} 的帳無關，略過）：{x}" for x in 外] + [f"所求：{總}÷{分[2]}＝{v} 個 {分[1]}"])
    if 外:
        o["通報"] = [f"【未用：干擾】數字 {n}（帳外句：{x}）" for x in 外 for n in re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", x)]
    return o


_倍詞52 = {"twice": 2, "double": 2, "triple": 3, "thrice": 3}


def _幹52(w):
    """動詞／動名詞 → 詞幹（baking→bak、bake→bak、washing→wash、decorating→decorat、decorate→decorat）。"""
    w = w.lower()
    for suf in ("ing", "ed", "es", "e", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)]
    return w


def 兩段工時倍(q):
    """手拆（NIM 倍量合計-3#1）：Rita needs 30 minutes to bake a batch of cookies, while decorating the cookies takes twice as much time as baking them.
    What is the total number of minutes for baking and decorating? → 烤＝30；裝飾＝2×30＝60 → 90。
    說法：needs N U to V1／It takes P N U to V1／P can V1 … in N U ＋ V2-ing … takes (him) K times (as much time as V1-ing／the V1-ing time／that long)
    綁定：倍數句指回的活動＝第一段活動（詞幹相同）；問句兩個活動都點到（或 complete job of V1-ing and V2-ing）；數字只有 N（和數字倍數）。"""
    t = _數字化51(q)
    s = _句們50(t)
    if len(s) < 2 or "?" not in s[-1]:
        return None
    問 = s[-1]
    陳 = " ".join(s[:-1])
    U = r"(minutes?|hours?|seconds?|days?)"
    m1 = (re.search(rf"(?i)\b(?:needs|takes|spends|requires) (\d+(?:\.\d+)?) {U} to ([a-z]+)\b", 陳) or
          re.search(rf"(?i)\bit takes (?:[A-Z][a-z]+|him|her|them) (\d+(?:\.\d+)?) {U} to ([a-z]+)\b", 陳))
    if m1:
        N, 單位, V1 = Fraction(m1.group(1)), m1.group(2), m1.group(3)
    else:
        m1 = re.search(rf"(?i)\bcan ([a-z]+) [a-z ]*?\bin (\d+(?:\.\d+)?) {U}\b", 陳)
        if not m1:
            return None
        V1, N, 單位 = m1.group(1), Fraction(m1.group(2)), m1.group(3)
    K詞 = r"(twice|double|triple|thrice|\d+ times|(?:two|three|four|five) times)"
    m2 = re.search(rf"(?i)\b([a-z]+ing)\b[^.?,]*?\btakes? (?:him |her |them )?(?:about |exactly )?{K詞} (?:as much time as ([a-z]+ing)\b|as long as ([a-z]+ing)\b|the ([a-z]+ing) time\b|that long\b|that time\b|that\b)", 陳)
    if not m2:
        return None
    V2 = m2.group(1)
    指 = m2.group(3) or m2.group(4) or m2.group(5)
    if 指 and _幹52(指) != _幹52(V1):
        return None
    if _幹52(V2) == _幹52(V1):
        return None
    k詞 = m2.group(2).lower()
    if k詞 in _倍詞52:
        K = Fraction(_倍詞52[k詞])
    else:
        n0 = k詞.split()[0]
        K = Fraction(n0) if n0.isdigit() else Fraction(_個.get(n0, 0))
    if K <= 0:
        return None
    全數 = re.findall(r"(?<![\w./])(\d+(?:\.\d+)?)(?![\w/])", 陳)
    if len(全數) != 1 + (1 if re.match(r"\d", k詞) else 0):
        return None
    if not re.search(r"(?i)^(?:how many|how long|what is the total|what's the total|in total|altogether)", 問) and not re.search(r"(?i)\b(?:total|altogether|combined|complete|in all)\b", 問):
        return None
    問詞 = {_幹52(w) for w in re.findall(r"[A-Za-z]+", 問)}
    if not (_幹52(V1) in 問詞 and _幹52(V2) in 問詞):
        return None
    if re.search(rf"(?i)\bhow many (?!{單位[:4]})[a-z]+\b", 問):
        return None
    v = N + K * N
    return _ok(v, [f"短句：{V1}＝{N} {單位}", f"短句：{V2}＝{K}×{V1}＝{K * N} {單位}", f"所求：兩段合計＝{v} {單位}"])


def 取走說法(q):
    """反推起始的取走說法改寫（同一個概念「從容器拿走」的不同英文寫法）：
    grabbed／snatched／scooped (up)／peeled off／picked up／removed → took；found the last N X and took them away → took the last N X；
    claimed／took the N X that remained → took the remaining N X；N more besides → N more；at the start／at the beginning → at first。
    手拆（NIM 反推起始-反物#0）：box 有 a；Leo 拿 a/2＋4；Nina 拿最後 7 → a/2−4＝7 → a＝22。只在問句問起點時用。"""
    s = _句們50(q)
    if len(s) < 3 or _深50[0]:
        return None
    問 = s[-1]
    if not re.search(r"(?i)\b(?:at first|originally|at the start|at the beginning|in the beginning|to begin with|initially)\b", 問):
        return None
    新 = []
    for st in s[:-1]:
        t = st
        t = re.sub(r"(?i)\bfound the last (\d+) ([a-z]+) and took them (?:away|out)\b", r"took the last \1 \2", t)
        t = re.sub(r"(?i)\b(?:claimed|occupied|took|grabbed|collected) the (\d+) ([a-z]+) that (?:remained|were left)\b", r"took the remaining \1 \2", t)
        t = re.sub(r"(?i)\b(?:grabbed|snatched|scooped up|scooped|peeled off|picked up|removed)\b", "took", t)
        t = re.sub(r"(?i)\b(\d+) more besides\b", r"\1 more", t)
        新.append(t)
    q2 = " ".join(新 + [re.sub(r"(?i)\b(?:at the start|at the beginning|in the beginning|to begin with)\b", "at first", 問)])
    if q2 == " ".join(s):
        return None
    r = _子解51(q2)
    if r is None or Fraction(r["value"]) <= 0:
        return _拒("取走說法：改寫後重讀仍拒")
    return _ok(r["value"], ["說法改寫〔取走〕：grabbed／peeled off＝took、the N X that remained＝the remaining N X", "改寫後重讀：" + q2] +
               [str(x) for x in r.get("過程", [])][-6:])


_親52 = r"(?:brother|sister|cousin|friend|neighbor|classmate|teammate|roommate)"


def 無名親屬(q):
    """his brother／her sister 後面沒接名字、全題指同一個人 → 當一個人（Brother）重讀。
    手拆（NIM 段加總寬-1#1）：Noah read 6 times as many pages as his brother. His brother read 4 pages. 合計？ → brother 4、Noah 24 → 28。
    綁定：同一稱謂出現 ≥2 次、都沒接名字；全題只有一個其他人名；稱謂只有一種。"""
    if _深50[0]:
        return None
    ms = list(re.finditer(rf"\b(?:[Hh]is|[Hh]er|[Tt]heir) ({_親52})\b(?! [A-Z][a-z]+)", q))
    if len(ms) < 2 or len({m.group(1) for m in ms}) != 1:
        return None
    if re.search(rf"\b{ms[0].group(1)}s\b|\b(?:[Hh]is|[Hh]er|[Tt]heir) (?:other|older|younger) {ms[0].group(1)}", q):
        return None
    名 = set(_名們50(q)) - {"How", "What", "His", "Her", "Their"}
    if len(名) != 1:
        return None
    if os.environ.get("A1五十三") != "0" and re.search(r"(?i)\b(?:splits?|shares?|shared|divides?|divided|eating|ate|eats|gives?|gave|hands?|handed)\b", q):
        # A1 第五十三任【改動】（主 agent 急件，讀英文三七查到：Maria 40 oranges、After eating 16 of them, she splits the remaining evenly with her neighbor、
        #   問 Maria 吃的比鄰居拿到的多幾個 → 應 16−12＝4；舊答 24：改寫成 Neighbor 後交關係網，把 eating 16 讀成 neighbor 的量）：
        # 本說法只收「關係」題（倍數、多少）；有事件（吃、分、給）是帳本題，不改寫
        return None
    代 = ms[0].group(1).capitalize()
    q2 = re.sub(rf"\b(?:[Hh]is|[Hh]er|[Tt]heir) {ms[0].group(1)}\b(?! [A-Z][a-z]+)", 代, q)
    r = _子解51(q2)
    if r is None or Fraction(r["value"]) <= 0:
        return _拒("無名親屬：改寫後重讀仍拒")
    return _ok(r["value"], [f"說法改寫〔無名親屬〕：his {ms[0].group(1)}＝同一個人 {代}", "改寫後重讀：" + q2] + [str(x) for x in r.get("過程", [])][-6:])


def 那量倍(q):
    """received a shipment of K times that amount＝received K times as many X（X＝前一句的物）。
    手拆（NIM 兩期倍量-1#3）：A toy store had 18 action figures in stock. They received a shipment of five times that amount. 合計？ → 18＋5×18＝108。"""
    if _深50[0]:
        return None
    s = _句們50(q)
    if len(s) < 3:
        return None
    for i in range(1, len(s) - 1):
        m = re.search(r"(?i)\b(received|got|bought|ordered|added|collected|made|sold|baked) (?:a (?:shipment|delivery|batch|order|load) of |an (?:order|amount) of )?(\d+|twice|two|three|four|five|six|seven|eight|nine|ten) times? that (?:amount|number|many|quantity)\b", s[i])
        if not m:
            continue
        mp = list(re.finditer(r"(?<![\w./])\d+(?:\.\d+)? ((?:[a-z]+ ){0,2}?[a-z]+?s)\b(?= in stock| on | in |\.|,| at | for )", s[i - 1]))
        if len(mp) != 1:
            return None
        X = mp[0].group(1)
        k = m.group(2).lower()
        k = "2" if k == "twice" else k
        新 = s[i][:m.start()] + f"{m.group(1)} {k} times as many {X}" + s[i][m.end():]
        q2 = " ".join(s[:i] + [新] + s[i + 1:])
        r = _子解51(q2)
        if r is None or Fraction(r["value"]) <= 0:
            return _拒("那量倍：改寫後重讀仍拒")
        return _ok(r["value"], [f"說法改寫〔那量倍〕：{m.group(0)}＝{m.group(1)} {k} times as many {X}", "改寫後重讀：" + q2] + [str(x) for x in r.get("過程", [])][-6:])
    return None


def 問句情態(q):
    """問句的情態說法：How many additional X must P V?＝How many extra X does P have to V?（must＝have to；additional＝extra）。
    手拆（NIM 需求另欄-問找#1）：Ava 50；Noah＝8＋50/2＝33；Noah 要 40 → 還要找 7。只改問句，陳述不動。"""
    if _深50[0]:
        return None
    s = _句們50(q)
    if len(s) < 2:
        return None
    問 = s[-1]
    m = re.match(r"(?i)^how many (additional|extra|more) ([a-z]+(?: [a-z]+)?) must ([A-Z][a-z]+|he|she|they|we|you) ([a-z]+)\b(.*)\?$", 問)
    if not m:
        return None
    主 = m.group(3)
    助 = "do" if 主.lower() in ("they", "we", "you") else "does"
    問2 = f"How many extra {m.group(2)} {助} {主} have to {m.group(4)}{m.group(5)}?"
    q2 = " ".join(s[:-1] + [問2])
    r = _子解51(q2)
    if r is None or Fraction(r["value"]) <= 0:
        return _拒("問句情態：改寫後重讀仍拒")
    return _ok(r["value"], ["說法改寫〔問句情態〕：must P V＝does P have to V；additional＝extra", "改寫後重讀：" + q2] + [str(x) for x in r.get("過程", [])][-6:])


_K詞52 = {"twice": "2", "double": "2", "half": "1/2", "one-half": "1/2", "a third": "1/3", "one-third": "1/3", "one third": "1/3",
         "a quarter": "1/4", "one-quarter": "1/4", "one-fourth": "1/4", "three times": "3", "four times": "4", "five times": "5"}


def 省略比較(q):
    """K as long（比較對象省略）＝K 倍「前面那個人」的量：Amber worked for 12 hours last weekend. Armand worked one-third as long and Ella worked twice as long.
    → Armand worked 1/3 as many hours as Amber；Ella worked 2 as many hours as Amber → 關係網通用重讀（train-776：12＋4＋24＝40）。
    綁定：前文恰一個人給了「N 小時／分鐘／天」；省略句的人都不是他；as long 後面沒接 as。"""
    if _深50[0]:
        return None
    s = _句們50(_數字化51(q))
    if len(s) < 3:
        return None
    U = r"(hours|minutes|days|weeks)"
    m0 = re.match(rf"^([A-Z][a-z]+) ([a-z]+ed|ran|swam|read|slept|spent|drove|rode) (?:for )?(\d+(?:\.\d+)?) {U}(?: (?:last weekend|last week|yesterday|today|this week|on [A-Z][a-z]+))?\.$", s[0])
    if not m0:
        return None
    P1, 單位 = m0.group(1), m0.group(4)
    K式 = "|".join(sorted((re.escape(k) for k in _K詞52), key=len, reverse=True)) + r"|\d+ times"
    新 = [f"{P1} {m0.group(2)} {m0.group(3)} {單位}."]
    改 = 0
    for st in s[1:-1]:
        子們 = re.split(r",? and (?=[A-Z][a-z]+ )", st.rstrip("."))
        出 = []
        for 子 in 子們:
            m = re.fullmatch(rf"([A-Z][a-z]+) ([a-z]+ed|ran|swam|read|slept|spent|drove|rode) ({K式}) as long", 子.strip())
            if m:
                if m.group(1) == P1:
                    return None
                k = _K詞52.get(m.group(3).lower(), m.group(3).split()[0])
                出.append(f"{m.group(1)} {m.group(2)} {k} times as many {單位} as {P1}." if "/" not in k else f"{m.group(1)} {m.group(2)} {k} as many {單位} as {P1}.")
                改 += 1
            elif re.search(r"\bas long\b", 子):
                return None
            else:
                出.append(子.strip() + ".")
        新 += 出
    if not 改:
        return None
    q2 = " ".join(新 + [s[-1]])
    q2 = re.sub(r"\b1/2 as many\b", "half as many", q2)
    q2 = re.sub(r"\b1/3 as many\b", "one-third as many", q2)
    q2 = re.sub(r"\b1/4 as many\b", "a quarter as many", q2)
    r = _子解51(q2)
    if r is None or Fraction(r["value"]) <= 0:
        return _拒("省略比較：改寫後重讀仍拒")
    return _ok(r["value"], ["說法改寫〔省略比較〕：K as long＝K 倍前面那個人的時數", "改寫後重讀：" + q2] + [str(x) for x in r.get("過程", [])][-6:])


def 百分比其餘反推(q):
    """一群東西只分兩類：P% 是 A、另外 N 個是 B → 總數＝N÷(1−P%)。
    手拆（train-1534）：A library has a number of books. 35% of them are intended for children and 104 of them are for adults. How many books are in the library?
    → 104 是其餘 65% → 160。綁定：同一句兩部分、只有兩個數；問句問總數（物＝首句的物）；整除才答。"""
    s = _句們50(q)
    if len(s) < 3:
        return None
    m0 = re.search(r"(?i)\b(?:has|have|had|contains|holds) (?:a number of|some|many|several|a certain number of) ([a-z]+)\b", s[0]) or \
        re.search(r"(?i)^there (?:are|were) (?:a number of|some|many|several) ([a-z]+)\b", s[0])
    if not m0 or re.search(r"\d", s[0]):
        return None
    X = m0.group(1).lower()
    單 = _A46()._A42()._單
    m = re.fullmatch(r"(?i)(\d+(?:\.\d+)?)% of (?:them|the " + X + r") (?:are|were) ([a-z ]+?),? and (\d+)(?: of them)? (?:are|were) ([a-z ]+?)\.", s[1]) or \
        re.fullmatch(r"(?i)(\d+)(?: of them| of the " + X + r")? (?:are|were) ([a-z ]+?),? and (?:the other )?(\d+(?:\.\d+)?)% (?:of them )?(?:are|were) ([a-z ]+?)\.", s[1])
    if not m or len(s) != 3:
        return None
    if "%" in s[1][:s[1].index(" ")]:
        P, N = Fraction(m.group(1)), Fraction(m.group(3))
    else:
        N, P = Fraction(m.group(1)), Fraction(m.group(3))
    if re.search(r"(?i)\b(?:rest|remaining|other|others|left)\b", s[1]) or not 0 < P < 100:
        return None
    mq = re.match(r"(?i)^how many ([a-z]+) (?:are|were) (?:there )?(?:in|at|on) (?:the|this|that) [a-z]+\?$|^how many ([a-z]+) (?:are|were) there(?: in total| altogether)?\?$", s[2])
    if not mq or 單((mq.group(1) or mq.group(2)).lower()) != 單(X):
        return None
    v = N / (1 - P / 100)
    if v.denominator != 1:
        return _拒("百分比其餘反推：總數不是整數")
    return _ok(v, [f"短句：{X} 只分兩類：{P}% 是 {m.group(2) if '%' in s[1][:s[1].index(' ')] else m.group(4)}，另一類 {N}", f"短句：{N} 佔 {100 - P}%",
                   f"所求：總數＝{N}÷{(100 - P) / 100}＝{v}"])


_時換52 = {("hour", "minute"): 60, ("minute", "second"): 60, ("day", "hour"): 24, ("week", "day"): 7}


def _換52(a, b):
    a, b = a.rstrip("s"), b.rstrip("s")
    if a == b:
        return Fraction(1)
    if (a, b) in _時換52:
        return Fraction(_時換52[(a, b)])
    if (b, a) in _時換52:
        return Fraction(1, _時換52[(b, a)])
    return None


def 線性增長(q):
    """起點 S，每 t 單位時間多 a 個 → ①到 T 個要多久：(T−S)÷a×t ②D 時間後有 T 個，起點：T−a×(D÷t)。
    手拆（train-2301）：10 at first；4 every 5 minutes；58 → (58−10)÷4×5＝60 分。（train-2415）some at first；4 every 5 minutes；1 hour 後 58 → 58−4×12＝10。
    綁定：只有這幾個數；物一致；時間單位換算只收 時／分／秒／天／週；整除才答。"""
    t = _數字化51(q)
    s = _句們50(t)
    if len(s) < 3:
        return None
    單 = _A46()._A42()._單
    全 = " ".join(s)
    mr = re.search(r"(?i)\b(?:an additional|another|additional|more)? ?(\d+) ([a-z]+) (?:every|each) (\d+)? ?(minutes?|hours?|seconds?|days?|weeks?)\b", 全)
    if not mr or not re.search(r"(?i)\b(?:snowed|fell|grew|added|arrived|joined|came|were added|are added|appeared|bloomed|hatched)\b", s[1] if len(s) > 1 else ""):
        return None
    a, X, t0, 時 = Fraction(mr.group(1)), 單(mr.group(2)), Fraction(mr.group(3) or 1), mr.group(4)
    ms = re.match(r"(?i)^there (?:were|was) (\d+|some) ([a-z]+) at first\.$", s[0])
    if not ms or 單(ms.group(2)) != X:
        return None
    數 = re.findall(r"(?<![\w./])(\d+(?:\.\d+)?)(?![\w/])", 全)
    問 = s[-1]
    if ms.group(1) != "some":
        S = Fraction(ms.group(1))
        mq = re.match(r"(?i)^how many (minutes|hours|seconds|days|weeks) (?:passed|will pass|did it take|will it take) (?:before|until) there (?:were|are|will be) (\d+) ([a-z]+)\?$", 問)
        if not mq or 單(mq.group(3)) != X or len(數) != 3 + (1 if mr.group(3) else 0) or len(s) != 3:
            return None
        T = Fraction(mq.group(2))
        k = _換52(時, mq.group(1))
        if k is None or T <= S:
            return None
        n = (T - S) / a
        if n.denominator != 1:
            return _拒("線性增長：加不到剛好")
        v = n * t0 * k
        return _ok(v, [f"短句：起點 {S}；每 {t0} {時} 多 {a}", f"短句：要多 {T - S}＝{n} 次", f"所求：{n}×{t0} {時}＝{v} {mq.group(1)}"])
    mq = re.match(r"(?i)^if there (?:were|are) (\d+) ([a-z]+) after (\d+|an?|one) (minutes?|hours?|days?|weeks?), how many ([a-z]+) were there at first\?$", 問)
    if not mq or 單(mq.group(2)) != X or 單(mq.group(5)) != X or len(s) != 3:
        return None
    D = Fraction(1) if not mq.group(3)[0].isdigit() else Fraction(mq.group(3))
    if len(數) != 2 + (1 if mr.group(3) else 0) + (1 if mq.group(3)[0].isdigit() else 0):
        return None
    k = _換52(mq.group(4), 時)
    if k is None:
        return None
    n = D * k / t0
    if n.denominator != 1:
        return None
    v = Fraction(mq.group(1)) - a * n
    if v < 0:
        return None
    return _ok(v, [f"短句：每 {t0} {時} 多 {a}；{D} {mq.group(4)}＝{n} 次", f"所求：起點＝{mq.group(1)}−{a}×{n}＝{v}"])


def 分項時數合計(q):
    """P spends N1 U V-ing A, N2 U V-ing B, and N3 U V-ing C ＋ How many U2 does P spend …（the K X）→ Σ 換成 U2。
    手拆（NIM 分項合計換單位-1#0）：45＋35＋25＝105 分＝1.75 小時。綁定：各項同單位、數字全吃、the K X 的 K＝項數；問句的人＝陳述的人。"""
    s = _句們50(_數字化51(q))
    if len(s) != 2:
        return None
    m = re.match(r"^([A-Z][a-z]+) spends (\d+(?:\.\d+)?) (minutes|hours|seconds) (.+)\.$", s[0])
    if not m:
        return None
    U = m.group(3)
    項 = re.split(r",? and |, ", f"{m.group(2)} {U} {m.group(4)}")
    值 = []
    for x in 項:
        mm = re.fullmatch(rf"(\d+(?:\.\d+)?) {U} (?:[a-z]+ing |in |on )?(?:the )?[A-Za-z]+(?: [a-z]+)?", x.strip())
        if not mm:
            return None
        值.append(Fraction(mm.group(1)))
    mq = re.fullmatch(rf"(?i)how many (hours|minutes|seconds) does ({m.group(1)}|he|she) spend [a-z]+(?: on)? (?:the|those|these|all) (?:(\d+) )?[a-z]+(?: in total| altogether)?\?", s[1])
    if not mq or len(值) < 2:
        return None
    if mq.group(3) and int(mq.group(3)) != len(值):
        return None
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", " ".join(s))) != len(值) + (1 if mq.group(3) else 0):
        return None
    k = _換52(mq.group(1), U)          # 1 個 U2 ＝ k 個 U
    if k is None:
        return None
    v = sum(值) / k
    return _ok(v, [f"短句：Σ＝{'＋'.join(str(x) for x in 值)}＝{sum(值)} {U}", f"所求：換成 {mq.group(1)}＝{v}"])


_週52 = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def 週日均高(q):
    """每天平均 A；某一天（星期 D）比平均多 P%；營業 X 到 Y → (天數−1)×A＋A×(1＋P%)。
    手拆（NIM 週日均高-1#2）：15／天；週三多 20%＝18；週一到週三 → 15＋15＋18＝48。綁定：D 在範圍裡；只有 A、P 兩個數。"""
    s = _句們50(q)
    全 = " ".join(s)
    ma = re.search(r"(?i)\b(?:averages|sells an average of|serves an average of|watches an average of|makes an average of|an average of) (\d+(?:\.\d+)?) ([a-z]+) (?:per day|a day|every day|each day)\b", 全)
    md = re.search(r"(?i)\b(?:on|every) (monday|tuesday|wednesday|thursday|friday|saturday|sunday)s?\b[^.]*?\babout (\d+(?:\.\d+)?)% (?:more|higher)\b[^.]*?\b(?:daily )?average\b", 全)
    mr = re.search(r"(?i)\b(?:from )?(monday|tuesday|wednesday|thursday|friday|saturday|sunday) (?:through|to|until|thru) (monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", s[-1])
    if not (ma and md and mr) or not re.match(r"(?i)^how many\b", s[-1]):
        return None
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", 全)) != 2:
        return None
    單 = _A46()._A42()._單
    X = 單(ma.group(2).lower())
    mqx = re.match(r"(?i)^how many ([a-z]+)\b", s[-1])
    if not mqx or 單(mqx.group(1).lower()) != X:          # 換物反例：平均的是 pebbles、問 cups → 拒（A1四十三-週日均高-反物）
        return None
    if any(單(w.lower()) not in (X,) for w in re.findall(r"(?i)\b(?:sold|more|of) ([a-z]+s)\b", md.group(0)) if 單(w.lower()) not in ("day", "average")):
        return None
    i, j = _週52.index(mr.group(1).lower()), _週52.index(mr.group(2).lower())
    if j < i:
        return None
    天 = _週52[i:j + 1]
    if md.group(1).lower() not in 天:
        return None
    A, P = Fraction(ma.group(1)), Fraction(md.group(2))
    v = (len(天) - 1) * A + A * (1 + P / 100)
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：平均每天 {A}；{md.group(1)} 多 {P}%＝{A * (1 + P / 100)}", f"短句：{mr.group(1)}～{mr.group(2)} 共 {len(天)} 天", f"所求：{v}"])


def 長度比較(q):
    """A 長 N U；B 比 A 長（短）D U → B＝N±D。手拆（NIM 關係量-對照-1#2）：red 47 cm；blue 比 red one 長 18 → 65。
    綁定：兩句陳述、兩個數、同單位；the red one＝the red ribbon（同名詞）；問句問 B 的長度。"""
    s = _句們50(q)
    if len(s) != 3:
        return None
    m1 = re.match(r"(?i)^(?:a|the) ([a-z]+) ([a-z]+) (?:measures|is) (\d+(?:\.\d+)?) (centimeters|meters|inches|feet|yards|millimeters)(?: in length| long)\.$", s[0])
    m2 = re.match(r"(?i)^(?:a|the) ([a-z]+) ([a-z]+) is (\d+(?:\.\d+)?) (centimeters|meters|inches|feet|yards|millimeters) (longer|shorter) than the ([a-z]+)(?: one| ([a-z]+))\.$", s[1])
    if not (m1 and m2) or m1.group(4) != m2.group(4) or m2.group(2) != m1.group(2) or m2.group(6) != m1.group(1) or (m2.group(7) and m2.group(7) != m1.group(2)):
        return None
    mq = re.match(rf"(?i)^(?:what is the length of the {m2.group(1)} {m2.group(2)}(?: in {m1.group(4)})?|how long is the {m2.group(1)} {m2.group(2)}(?: in {m1.group(4)})?)\?$", s[2])
    if not mq:
        return None
    N, D = Fraction(m1.group(3)), Fraction(m2.group(3))
    v = N + D if m2.group(5).lower() == "longer" else N - D
    if v <= 0:
        return None
    return _ok(v, [f"短句：{m1.group(1)} {m1.group(2)}＝{N}", f"短句：{m2.group(1)}＝{N}{'＋' if v > N else '−'}{D}", f"所求：{v} {m1.group(4)}"])


def 價格子句(q):
    """單價寫在關係子句：bought 3 pounds of peaches, which are $2 per pound (at the market)＝bought 3 pounds of peaches at $2 per pound。
    手拆（train-2253）：Ines $20；買 3 磅×$2＝6 → 剩 14。改寫後整條 A1 鏈重讀。"""
    if _深50[0]:
        return None
    t = re.sub(r"(?i)\b(\d+(?:\.\d+)?) ([a-z]+) of ([a-z]+), which (?:are|is|cost|costs|sell for|sells for) (\$\d+(?:\.\d+)?) (per|a|each) ([a-z]+)(?: at [^.,?]+)?(?=[.,])",
               lambda m: f"{m.group(1)} {m.group(2)} of {m.group(3)} at {m.group(4)} {m.group(5)} {m.group(6)}", q)
    if t == q:
        return None
    r = _子解51(t)
    if r is None or Fraction(r["value"]) <= 0:
        return _拒("價格子句：改寫後重讀仍拒")
    return _ok(r["value"], ["說法改寫〔價格子句〕：N U of X, which are $P per U＝N U of X at $P per U", "改寫後重讀：" + t] + [str(x) for x in r.get("過程", [])][-6:])


def 那倍合計(q):
    """同一句「N 個 X（時段一）and K times that（時段二）」＋問一天／合計 → N＋K·N。
    手拆（train-3502）：Spike hunts 5 crickets every morning and three times that over the afternoon and evening → 5＋15＝20 per day。
    綁定：整題只有 N（和數字 K）；問句的物＝X；問 per day／a day／in total／altogether。"""
    s = _句們50(_數字化51(q))
    全 = " ".join(s[:-1])
    m = re.search(r"(?i)\b(\d+(?:\.\d+)?) ([a-z]+) (?:every|each|in the|on) [a-z]+\b[^.]*?\band (twice|three times|four times|five times|\d+ times|double) that\b", 全)
    if not m:
        return None
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", " ".join(s))) != 1 + (1 if m.group(3)[0].isdigit() else 0):
        return None
    單 = _A46()._A42()._單
    mq = re.match(r"(?i)^how many ([a-z]+) (?:does|do|did|will) (?:he|she|they|it|[A-Z][a-z]+) [a-z]+ (?:per day|a day|each day|every day|in total|altogether|in all)\?$", s[-1])
    if not mq or 單(mq.group(1)) != 單(m.group(2)):
        return None
    k詞 = m.group(3).lower()
    K = Fraction(_倍詞52[k詞]) if k詞 in _倍詞52 else Fraction(k詞.split()[0]) if k詞[0].isdigit() else Fraction(_個[k詞.split()[0]])
    N = Fraction(m.group(1))
    v = N + K * N
    return _ok(v, [f"短句：第一段 {N} {m.group(2)}；第二段＝{K}×{N}＝{K * N}", f"所求：{v}"])


def 等分取部分(q):
    """N U 的東西切成 K 等份、用了 M 份 → N÷K×M。手拆（train-3319）：10 m 切 5 份、用 3 份 → 6 m。
    綁定：只有 N、K、M 三個數；M ≤ K；問句問用掉的（how long／how much／how many U）。"""
    t = _數字化51(q)
    m1 = re.search(r"(?i)\b(?:an? |the )?(\d+(?:\.\d+)?)[- ](meters?|feet|foot|inches|yards?|centimeters?|pounds?|kilograms?|liters?|cups?) (?:long )?([a-z]+)? ?(?:was|is|were) (?:cut|divided|split) into (\d+) equal (?:parts|pieces|portions|sections)\b", t)
    m2 = re.search(r"(?i)\b(\d+) (?:parts|pieces|portions|sections) (?:were|are|was) (?:used|taken|eaten|given away|sold)\b", t)
    if not (m1 and m2):
        return None
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", t)) != 3:
        return None
    if not re.search(r"(?i)\bhow (?:long|much|many [a-z]+) (?:was|were|is|are|of)\b[^?]*\b(?:used|taken|eaten|given away|sold)\b[^?]*\?$", t):
        return None
    N, K, M = Fraction(m1.group(1)), Fraction(m1.group(4)), Fraction(m2.group(1))
    if M > K or K == 0:
        return None
    v = N / K * M
    return _ok(v, [f"短句：每份＝{N}÷{K}＝{N / K} {m1.group(2)}", f"所求：{M} 份＝{v}"])


def 其餘未知(q):
    """總數 N；some 做 A、分數 f 做 B、剩下 R 個做 C → A＝N−f·N−R。手拆（train-3166）：30 張；half 橫掛 15；剩 5 → 直掛 10。
    綁定：一句裡 some／分數／the remaining 三段；只有 N、R 兩個數；問句問 some 那段的動作（vertically）。"""
    s = _句們50(_數字化51(q))
    if len(s) != 3:
        return None
    m0 = re.search(r"(?i)\b(\d+)(?: of (?:her|his|their|the))? ([a-z]+)\b", s[0])
    m = re.search(r"(?i)\b(?:\w+s) some of them ((?:in |on )?[a-z]+), (half|a third|a quarter|one-third|one-quarter|\d+/\d+) of them ((?:in |on )?[a-z]+),? (?:and |then )?(?:\w+s )?the remaining (\d+)(?: [a-z]+)? ([a-z]+)", s[1])
    if not (m0 and m):
        return None
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", " ".join(s))) != 2 + (1 if "/" in m.group(2) else 0):
        return None
    mq = re.match(rf"(?i)^how many ([a-z]+) did (?:she|he|they|[A-Z][a-z]+) [a-z]+ {m.group(1)}\?$", s[2])
    單 = _A46()._A42()._單
    if not mq or 單(mq.group(1)) != 單(m0.group(2)):
        return None
    f詞 = m.group(2).lower()
    f = Fraction(f詞) if "/" in f詞 else Fraction(_分[f詞]) if f詞 in _分 else None
    if f is None:
        return None
    N, R = Fraction(m0.group(1)), Fraction(m.group(4))
    v = N - f * N - R
    if v <= 0 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：總 {N}；{m.group(3)}＝{f}×{N}＝{f * N}；剩 {R} 個 {m.group(5)}", f"所求：{m.group(1)}＝{N}−{f * N}−{R}＝{v}"])


def 升到目標(q):
    """起點 S、每分（時）升 r、要到 T → (T−S)÷r。手拆（train-3745）：要 100 度；現在 20 度；每分 +5 → 16 分。
    綁定：只有 T、S、r 三個數、同單位（degrees）；問 how many minutes／hours。"""
    t = _數字化51(q)
    mT = re.search(r"(?i)\bneeds? to (?:be|reach|get to) (?:at )?(\d+(?:\.\d+)?) (degrees)\b", t)
    mS = re.search(r"(?i)\b(?:it|the [a-z]+) (?:is|was|starts at) (\d+(?:\.\d+)?) (degrees)\b", t)
    mr = re.search(r"(?i)\b(?:heats up|warms up|rises|goes up|increases|gets hotter) (?:by )?(\d+(?:\.\d+)?) (degrees) (?:every|each|per|a) (minute|hour|second)\b", t)
    mq = re.search(r"(?i)\bhow many (minutes|hours|seconds) will it take\b", t)
    if not (mT and mS and mr and mq) or len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", t)) != 3:
        return None
    k = _換52(mr.group(3), mq.group(1))
    T, S, r = Fraction(mT.group(1)), Fraction(mS.group(1)), Fraction(mr.group(1))
    if k is None or T <= S:
        return None
    v = (T - S) / r * k
    return _ok(v, [f"短句：要 {T}、現在 {S}、每 {mr.group(3)} +{r}", f"所求：({T}−{S})÷{r}＝{v} {mq.group(1)}"])


_K詞改52 = {"double": "twice", "twice": "twice", "three times": "three times", "four times": "four times", "five times": "five times"}


def 多人比較說法(q):
    """出題工廠 A1 群（多人合計／比較鏈／多步主鏈）的說法改寫，改完整條 A1 鏈重讀：
      ① A and B, each V N X＝A V N X. B V N X.（each＝集合裡每個人都給到；使用者 12-04 02:53）
      ② A V N X, and (his friend) B V N X too／as well＝兩句；問句 the two friends／both of them＝they
      ③ B V double／twice the amount (that) A V-ed、B filled a basket with twice the number of X that A V-ed＝B V twice as many X as A
      ④ six more than four times the number of X in P＝6 more than 4 times as many X as P
      ⑤ the remaining X are divided equally among＝divides the rest equally among；and plus＝and
      ⑥ 題目裡重述問句的尾巴（and then asks for …／they are both N years older in the future）拿掉
    手拆（工廠 Fiona）：Fiona 5；Grace＝2×5＝10 → 問 Grace 10。"""
    if _深50[0]:
        return None
    t = q
    t = re.sub(r"(?:^|(?<=\. ))(?:[A-Z][a-z]+ [a-z]+, )?([A-Z][a-z]+) and ([A-Z][a-z]+),? each ([a-z]+) (\d+) ([^.]+)\.", r"\1 \3 \4 \5. \2 \3 \4 \5.", t)
    t = re.sub(r"(?:^|(?<=\. ))(?:(?:During|At|On|In) [^,]{3,30}, )?([A-Z][a-z]+) ([a-z]+) (\d+) ([a-z ]+?),? and (?:(?:his|her|their) (?:friend|brother|sister|cousin|classmate|neighbor) )?([A-Z][a-z]+) ([a-z]+) (\d+) ([a-z ]+?) (?:too|as well)\.",
               r"\1 \2 \3 \4. \5 \6 \7 \8.", t)
    t = re.sub(r"(?i)\b(?:the two friends|the two of them|both of them)\b", "they", t)
    t = re.sub(r"\b([A-Z][a-z]+) ([a-z]+) (\d+) ([a-z ]+?) and ([A-Z][a-z]+) [a-z]+ (double|twice|three times|four times) the amount (?:that )?\1 \2\.",
               lambda m: f"{m.group(1)} {m.group(2)} {m.group(3)} {m.group(4)}. {m.group(5)} {m.group(2)} {_K詞改52[m.group(6)]} as many {m.group(4)} as {m.group(1)}.", t)
    t = re.sub(r"\b([A-Z][a-z]+) ([a-z]+) (\d+) ([a-z]+)((?: at the [a-z]+)?\.) ([A-Z][a-z]+) [a-z]+ (?:a [a-z]+ with )?(double|twice|three times|four times) the (?:number|amount) of \4 that \1 \2\.",
               lambda m: f"{m.group(1)} {m.group(2)} {m.group(3)} {m.group(4)}{m.group(5)} {m.group(6)} {m.group(2)} {_K詞改52[m.group(7)]} as many {m.group(4)} as {m.group(1)}.", t)
    t = re.sub(r"\b(\w+) more than (\w+) times the number of ([a-z ]+?) in ((?:[A-Z][a-z]+ )?[A-Z][a-z]+)\.", r"\1 more than \2 times as many \3 as \4.", t)
    t = re.sub(r",? and the remaining ([a-z]+) are divided equally among", ", and divides the rest equally among", t)
    t = re.sub(r"\band plus\b", "and", t)
    問 = _句們50(t)[-1] if _句們50(t) else ""

    def _去尾(m):
        # 尾巴只是重述問句：尾巴裡的數字都要在問句出現（in 5 years），問句不能用 at that time 指回尾巴
        if re.search(r"(?i)\bat that time\b|\bthen\b", 問) or not all(re.search(rf"\b{n}\b", 問) for n in re.findall(r"\d+", m.group(0))):
            return m.group(0)
        return ""
    t = re.sub(r",? and (?:then )?(?:in \d+ years )?asks for [^.?]*(?=\.)|,? and they are both \d+ years older in the future(?=\.)|,? and their combined age in \d+ years is asked(?=\.)", _去尾, t)
    if t == q:
        return None
    r = _子解51(t)
    if r is None or Fraction(r["value"]) <= 0:
        return _拒("多人比較說法：改寫後重讀仍拒")
    return _ok(r["value"], ["說法改寫〔多人比較〕：each／too／as well 拆句、K the amount A V-ed＝K as many X as A、重述問句尾巴拿掉", "改寫後重讀：" + t] +
               [str(x) for x in r.get("過程", [])][-6:])


觸發詞["多人比較說法"] = {"each", "too", "as well", "the amount", "the number of", "the remaining", "and plus", "asks for", "years older in the future", "is asked"}
_說法族49["多人比較說法"] = "關係網通用"
族來源.setdefault("關係網通用", {}).setdefault("說法", []).append("多人比較說法")


_說法們52 = (("分裝箱寬", 分裝箱寬), ("兩段工時倍", 兩段工時倍), ("取走說法", 取走說法), ("無名親屬", 無名親屬), ("那量倍", 那量倍), ("問句情態", 問句情態), ("多人比較說法", 多人比較說法),
            ("省略比較", 省略比較), ("百分比其餘反推", 百分比其餘反推), ("線性增長", 線性增長), ("分項時數合計", 分項時數合計), ("週日均高", 週日均高), ("長度比較", 長度比較),
            ("價格子句", 價格子句), ("那倍合計", 那倍合計), ("等分取部分", 等分取部分), ("其餘未知", 其餘未知), ("升到目標", 升到目標))
觸發詞["那倍合計"] = {"times that", "twice that", "double that"}
觸發詞["等分取部分"] = {"equal parts", "equal pieces", "equal portions", "equal sections"}
觸發詞["其餘未知"] = {"the remaining"}
觸發詞["升到目標"] = {"degrees"}
for _名, _族 in (("那倍合計", "率乘量"), ("等分取部分", "總量分配"), ("其餘未知", "單帳鏈"), ("升到目標", "率乘量")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)
觸發詞["價格子句"] = {", which"}
_說法族49["價格子句"] = "合計句"
族來源.setdefault("合計句", {}).setdefault("說法", []).append("價格子句")
觸發詞["分項時數合計"] = {"spends"}
觸發詞["週日均高"] = {"average"}
觸發詞["長度比較"] = {"longer", "shorter"}
for _名, _族 in (("分項時數合計", "合計句"), ("週日均高", "率乘量"), ("長度比較", "關係網通用")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)
觸發詞["問句情態"] = {" must "}
觸發詞["省略比較"] = {"as long"}
觸發詞["百分比其餘反推"] = {"%"}
觸發詞["線性增長"] = {"every", "each"}
for _名, _族 in (("分裝箱寬", "總量分配"), ("兩段工時倍", "率乘量"), ("取走說法", "單帳鏈"), ("無名親屬", "關係網通用"), ("那量倍", "單帳鏈"), ("問句情態", "單帳鏈"),
                 ("省略比較", "關係網通用"), ("百分比其餘反推", "部分比例"), ("線性增長", "率乘量")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)
觸發詞["分裝箱寬"] = {"in each", "each"}
觸發詞["兩段工時倍"] = {"twice", "double", "triple", "thrice", "times"}
觸發詞["取走說法"] = {"at first", "originally", "at the start", "at the beginning", "in the beginning", "to begin with", "initially"}
觸發詞["無名親屬"] = {"brother", "sister", "cousin", "friend", "neighbor", "classmate", "teammate", "roommate"}
觸發詞["那量倍"] = {"that amount", "that number", "that many", "that quantity"}


# ─────────────── A1 第五十三任【新增】：繼承缺口／工廠 A1 剩餘拒答（前面全部說法都拒時才試；掛進原族）───────────────
# 開關：環境變數 A1五十三=0；--不要A1四十七<說法名或族名>。
#   單帳鏈·句型改寫53：一次套完下面幾種說法，再整題交回原族重讀（守門照舊）：
#     ①If 陳述句：「If he sold 1/4 of the oranges.」（句號結尾、沒有逗號後的主句）＝事實句（使用者 12-04 01:56「If 子句是事實描述」）→ 拿掉 If
#     ②省略物名：「2 umbrellas in his house and 1 in the car」→ 1 umbrella；「If they cost $P each,」（全題只有一種計數物 X）→ If each X costs $P,
#     ③同物併計：「9 books about whales and 7 books about fish」→ 16 books（同一個中心詞、修飾語 about／on／of／for …）
#     ④關係先解：「B has K more X than A」A 前面有 N X（A and B 合計也收）→ B has N±K X（後面還有 B 的事件句時才改；只關係就交原族）
#     ⑤句首轉折詞：However, then／However,／But then → 拿掉
#   率乘量·日率日數：S V for T minutes each day ＋ N1 days … N2 days ＋ 問 hours／minutes total → T×ΣN（換算 知識庫）
#   率乘量·共耗天數：A consumes a U, and B consumes b U per day ＋ If they have T U ＋ 問 how many days … last → T÷(a＋b)
#   關係網通用·頻率倍：J V N times more often than W ＋ W V M times per week ＋ 問 J in K weeks → N×M×K（使用者 12-04 01:18 N times more＝N 倍）
def 全關53():
    return os.environ.get("A1五十三") == "0"


def 句型改寫53(q):
    """手拆（train-1994）：Tom got 40 oranges and 70 apples.｜If he sold 1/4 of the oranges and 1/2 of the apples.（事實句）｜問 fruits left
    → 40×¾＋70×½＝65。分歧：第 2 句以 If 開頭、句號結尾，讀成條件 → 讀不出。改寫成 He sold … 後原族會讀。"""
    if _深50[0] or _深53[0]:
        return None
    s = _句們50(q)
    if len(s) < 2:
        return None
    改 = []
    新 = []
    人帳 = {}
    for i, st in enumerate(s):
        t = st
        尾 = i == len(s) - 1
        # ⑤
        t2 = re.sub(r"^(?:However, then|However,|But then,?|And then,?) ([A-Za-z])", lambda m: m.group(1).upper(), t)
        if t2 != t:
            改.append("句首轉折詞"); t = t2
        # ①
        if not 尾 and re.match(r"If [a-z]+ ", t) and t.endswith(".") and "," not in t:
            t = t[3].upper() + t[4:]
            改.append("If 陳述句")
        # （⑥ 問句前置條件 If …, how many …? → 陳述句：外池兩臂 M1366 對→錯 20（This pattern continues 數列題等，改寫後被讀成加總）→ 拿掉，不上線）
        # ⑦ 代稱＋比高說法（工廠 NIM變形拒答#52：The Grand Oak is the tallest tree in the park. It grows 7 feet taller than the Old Elm beside it.）：
        #    It＝前一句主詞（專名）；grows／stands N U taller than＝is N U taller than；than 的對象後面的 beside it／next to it 是位置修飾，拿掉；
        #    前一句是沒有數字的最高級背景句 → 拿掉
        mt = re.fullmatch(r"It (?:grows|stands|is|measures) (\d+(?:\.\d+)?) (feet|foot|inches|meters|centimeters|yards) (taller|shorter|longer|higher) than (the [A-Z][a-z]+(?: [A-Z][a-z]+)*)(?: (?:beside|next to|near) it)?\.", t)
        if mt and 新 and not re.search(r"\d", 新[-1]):
            mp = re.match(r"(The [A-Z][a-z]+(?: [A-Z][a-z]+)*) is the [a-z]+est\b", 新[-1])
            if mp:
                新.pop()
                t = f"{mp.group(1)} is {mt.group(1)} {mt.group(2)} {mt.group(3)} than {mt.group(4)}."
                改.append("代稱比高")
        # ②a 省略物名
        m = re.search(r"\b(\d+) ([a-z]+) ((?:in|at|on) (?:his|her|their|the) [a-z]+) and (\d+) ((?:in|at|on) (?:his|her|their|the) [a-z]+)\b", t)
        if m:
            X1 = m.group(2) if m.group(4) != "1" else _A46()._A42()._單(m.group(2))
            t = t[:m.start(4)] + f"{m.group(4)} {X1} " + t[m.start(5):]
            改.append("省略物名")
        # ②b 代稱單價
        m = re.search(r"^If (?:they|these|those) (?:cost|costs|are) \$(\d+(?:\.\d+)?) each, ", t)
        物們 = {_A46()._A42()._單(x) for x in re.findall(r"\b\d+(?:\.\d+)? ([a-z]+)\b", " ".join(新))}
        if m and len(物們) == 1 and not re.search(r"\d", t[:m.start()]):
            X = next(iter(物們))
            t = f"If each {X} costs ${m.group(1)}, " + t[m.end():]
            改.append("代稱單價")
        # ③ 同物併計
        # （只收主題修飾 about／on；of 是「量詞 of 物」：10 cups of sugar and 4 cups of butter 是兩種物，不能併——主 agent 急件 NIM 食譜-1 舊答 8／12）
        # （on 也不收：5 kids on tuesday and 96 kids on wednesday 是兩個時段，外池卡 讀英文七-名詞修飾反 抓到）
        m = re.search(r"\b(\d+) ([a-z]+) about [a-z]+(?: [a-z]+)? and (\d+) \2 about [a-z]+(?: [a-z]+)?(?=[.,]| and )", t)
        if m and not re.fullmatch(r"(?:cups?|pounds?|ounces?|grams?|kilograms?|liters?|gallons?|boxes|bags?|packs?|bottles?|cans?|jars?|pieces?|slices?|pairs?|dozens?)", m.group(2)):
            t = t[:m.start()] + f"{int(m.group(1)) + int(m.group(3))} {m.group(2)}" + t[m.end():]
            改.append("同物併計")
        # ④ 關係先解
        mh = re.fullmatch(r"([A-Z][a-z]+) has (?:a collection of )?(\d+) ([a-z]+(?: [a-z]+)?)\.", t)
        if mh:
            人帳[mh.group(1)] = (int(mh.group(2)), mh.group(3).split()[-1])
        mr = re.fullmatch(r"([A-Z][a-z]+) has (\d+) (more|fewer) ([a-z]+) than ([A-Z][a-z]+)(?: and ([A-Z][a-z]+)(?: combined| together)?)?\.", t)
        if mr and not 尾 and i + 1 < len(s) - 1 and re.match(rf"(?:However, then |Then |But then )?{mr.group(1)}\b", s[i + 1]):
            錨 = [mr.group(5)] + ([mr.group(6)] if mr.group(6) else [])
            if all(a in 人帳 and _同51(人帳[a][1], mr.group(4)) for a in 錨):
                N = sum(人帳[a][0] for a in 錨)
                v = N + int(mr.group(2)) if mr.group(3) == "more" else N - int(mr.group(2))
                if v > 0:
                    t = f"{mr.group(1)} has {v} {mr.group(4)}."
                    人帳[mr.group(1)] = (v, mr.group(4))
                    改.append("關係先解")
                    # 錨點的人後面（含問句）不再出現 → 錨點句的數已併進 B 的帳，拿掉錨點句（不然會變成帳外的別人帳）
                    if all(not any(re.search(rf"\b{a}\b", x) for x in s[i + 1:]) for a in 錨):
                        新 = [x for x in 新 if not any(re.match(rf"{a} has ", x) for a in 錨)]
        新.append(t)
    if not 改:
        return None
    t = " ".join(新)
    r = _子解53(t)
    if r is None or Fraction(r["value"]) <= 0:
        return None
    o = _ok(r["value"], [f"說法改寫〔{'／'.join(dict.fromkeys(改))}〕", "改寫後重讀：" + t] + [str(x) for x in r.get("過程", [])][-6:])
    if r.get("推測"):
        o["推測"] = r["推測"]          # 重讀的推測（上位詞）照實帶出，主欄怎麼收由原規則決定
    return o


_深53 = [0]


def _子解53(q2):
    """改寫後整題重讀；跟 _子解50 不同：不設 _深50（改寫後的句子常要靠 A1 其他說法才讀得出，例 He sold 1/4 of the oranges and 1/2 of the apples），
    只用自己的 _深53 防本說法遞迴（別的改寫說法各有 _深50 守，最多再一層）。推測／拒 → None。"""
    if _深53[0]:
        return None
    _深53[0] = 1
    try:
        import 英文讀解 as E
        存 = list(getattr(E, "_末w", []) or [])
        try:
            r = E.解(q2)
        except Exception:
            r = None
        finally:
            if hasattr(E, "_末w"):
                E._末w[:] = 存
    finally:
        _深53[0] = 0
    if not r or r.get("status") != "ok" or r.get("value") is None:
        return None
    if r.get("推測"):        # 主欄本來就收的推測（上位詞下位合計＝WordNet；生字四類答案相同）才收，其他推測不收
        推 = [str(x) for x in r.get("過程", []) if "推測" in str(x)]
        if not 推 or not all(("上位詞" in x) or ("生字四類" in x and "各類答案相同" in x) for x in 推):
            return None
    return r


def _同51(a, b):
    a, b = a.lower().rstrip("s"), b.lower().rstrip("s")
    return a == b or a.endswith(" " + b) or b.endswith(" " + a)


def 日率日數(q):
    """手拆（train-3306）：Larry jogs for 30 minutes each day.｜first week 3 days｜second week 5 days｜問 hours total → 30×(3＋5)＝240 分＝4 時。
    綁定：只一句有 each day 的時長；其餘數字都接 days；問句 how many hours／minutes … total／in all。"""
    s = _句們50(q)
    if len(s) < 3 or "?" not in s[-1]:
        return None
    問 = s[-1]
    文 = " ".join(s[:-1])
    mc = re.match(r"(?i)(If [^,]+), (how many .*)$", 問)       # If he continues to train for the next 12 days, how many hours …（條件併進陳述）
    if mc:
        文, 問 = 文 + " " + mc.group(1) + ".", mc.group(2)
    mq = re.match(r"(?i)how many (hours|minutes) (?:does|did|will) (?:he|she|they|[A-Z][a-z]+) [a-z]+ (?:[a-z]+ ){0,3}?(?:in total|in all|altogether|total)\b", 問)
    if not mq:
        return None
    mr = list(re.finditer(r"\bfor (\d+(?:\.\d+)?) (minutes|hours) (?:each|every|a|per) day\b", 文))
    if len(mr) != 1:
        return None
    天 = re.findall(r"\b(\d+) days\b", 文)
    全 = re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", 文)
    if not 天 or len(全) != 1 + len(天):
        return None
    import 英文樣板_A1四十 as A40
    k = A40._比值(mr[0].group(2), mq.group(1))
    if k is None:
        return None
    v = Fraction(mr[0].group(1)) * sum(Fraction(x) for x in 天) * k
    return _ok(v, [f"短句：每天 {mr[0].group(1)} {mr[0].group(2)}；天數 {'＋'.join(天)}", f"所求：{mr[0].group(1)}×{sum(int(x) for x in 天)}×{k}＝{v} {mq.group(1)}"])


def 共耗天數(q):
    """手拆（train-3461）：lion consumes 25 kg, tiger consumes 20 kg of meat per day｜have 90 kg｜問 days last → 90÷45＝2。
    綁定：剛好 3 個數、同單位；兩個消耗者；問 how many days … last。不整除 → 拒。"""
    s = _句們50(q)
    if len(s) < 2:
        return None
    t = " ".join(s)
    if not re.search(r"(?i)how many days (?:will|would|can|does) [a-z ]+ last\?$", t):
        return None
    m = re.search(r"\bthe ([a-z]+) (?:consumes|eats|uses|needs) (\d+(?:\.\d+)?) ([a-z]+)(?: of ([a-z]+))?,? and the ([a-z]+) (?:consumes|eats|uses|needs) (\d+(?:\.\d+)?) ([a-z]+)(?: of ([a-z]+))? (?:per|a|each|every) day\b", t)
    if not m or m.group(3) != m.group(7) or m.group(1) == m.group(5):
        return None
    mh = re.search(rf"\b(?:they|we) have (\d+(?:\.\d+)?) {m.group(3)}\b", t)
    if not mh or len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", t)) != 3:
        return None
    總 = Fraction(m.group(2)) + Fraction(m.group(6))
    v = Fraction(mh.group(1)) / 總
    if v.denominator != 1:
        return _拒("共耗天數：不整除")
    return _ok(v, [f"短句：每天共耗 {m.group(2)}＋{m.group(6)}＝{總} {m.group(3)}；有 {mh.group(1)}", f"所求：{mh.group(1)}÷{總}＝{v} 天"])


def 頻率倍(q):
    """手拆（train-948）：Jason goes 4 times more often than William｜William goes 2 times per week｜問 Jason in 4 weeks → 4×2×4＝32。"""
    s = _句們50(q)
    t = " ".join(s)
    m = re.search(r"\b([A-Z][a-z]+) ([a-z]+) (?:to the [a-z]+ )?(\d+|twice|three) times (?:more often|as often) (?:than|as) ([A-Z][a-z]+)(?: does| goes| did)?\b", t)
    if not m:
        return None
    J, W = m.group(1), m.group(4)
    n = {"twice": 2, "three": 3}.get(m.group(3)) or int(m.group(3))
    mw = re.search(rf"\b{W} [a-z]+ (\d+) times (?:per|a|each|every) (week|day|month)\b", t)
    mq = re.search(rf"(?i)how many times (?:does|did|will) {J} [a-z]+ [^?]*?\bin (\d+) ({mw.group(2) if mw else 'x'})s\?$", t) if mw else None
    if not mq or len(re.findall(r"(?<![\w./])\d+(?![\w/])", t)) != (3 if m.group(3).isdigit() else 2):
        return None
    v = Fraction(n) * int(mw.group(1)) * int(mq.group(1))
    return _ok(v, [f"短句：{W} 每{mw.group(2)} {mw.group(1)} 次；{J}＝{n} 倍（N times more＝N 倍，使用者 12-04 01:18）", f"所求：{n}×{mw.group(1)}×{mq.group(1)}＝{v}"])


def 合力率(q):
    """手拆（train-3146）：George carries 2 buckets each round｜Harry carries 3 buckets each round｜110 buckets｜問 rounds → 110÷(2＋3)＝22。
    同族（train-1370 8＋3 strands per minute、22 strands → 2 分；train-4025 3＋5 people a week、72 people → 9 週）。
    綁定：剛好 3 個數；兩個率同物 X、同期間 P；總量也是 X；問 how many P(s)／how long；兩個率的主人不同；不整除 → 拒。"""
    t = _數字化51(q)
    s = _句們50(t)
    if len(s) < 2:
        return None
    問 = s[-1]
    文 = " ".join(s)
    全 = re.findall(r"(?<![\w./$])\d+(?:\.\d+)?(?![\w/])", 文)
    if len(全) != 3:
        return None
    單 = _A46()._A42()._單
    率 = list(re.finditer(r"\b(\d+(?:\.\d+)?) ([a-z]+) (?:each|per|a|every) (round|trip|minute|hour|day|week)\b", 文))
    if len(率) != 2 or 單(率[0].group(2)) != 單(率[1].group(2)) or 率[0].group(3) != 率[1].group(3):
        return None
    X, P = 單(率[0].group(2)), 率[0].group(3)
    主們 = []
    for m in 率:
        前 = 文[:m.start()]
        句首 = max(前.rfind(". "), 前.rfind(", and "), 前.rfind(" and "), 前.rfind(", "))
        n = re.findall(r"\b(?:[A-Z][a-z]+|the [a-z]+|an? [a-z]+|her [a-z]+ son|her son|his [a-z]+|her [a-z]+|[a-z]+ (?:who|that))\b", 文[max(句首, 0):m.start()])
        if not n:
            return None
        主們.append(n[0].lower())
    if 主們[0] == 主們[1]:
        return None
    其 = [x for x in re.finditer(r"(?<![\w./$])(\d+(?:\.\d+)?) ([a-z]+)\b", 文) if x.start() not in (率[0].start(), 率[1].start())]
    if len(其) != 1 or 單(其[0].group(2)) != X:
        return None
    if not re.search(rf"(?i)\bhow (?:many {P}s|long)\b", 問) or re.search(r"(?i)\bmore\b", 問):
        return None
    if not re.search(r"(?i)\b(?:fill|last|free|complete|finish|it take|will it|to do)\b", 問):
        return None
    總 = Fraction(率[0].group(1)) + Fraction(率[1].group(1))
    v = Fraction(其[0].group(1)) / 總
    if v.denominator != 1:
        return _拒("合力率：不整除")
    return _ok(v, [f"短句：每 {P} 合計 {率[0].group(1)}＋{率[1].group(1)}＝{總} {X}；總量 {其[0].group(1)} {X}", f"所求：{其[0].group(1)}÷{總}＝{v} {P}"])


def 目標差額(q):
    """手拆（train-350）：needs to sell 12 rolls｜So far sold 3 … 4 … 3｜問 how many more → 12−10＝2。
    綁定：一個目標句（needs to／wants to／has to V N X）；其餘數字都在 so far／already 句；問 how many more X … need。"""
    s = _句們50(_數字化51(q))
    if len(s) < 3:
        return None
    問 = s[-1]
    mq = re.match(r"(?i)how many more ([a-z]+(?: of [a-z ]+?)?) (?:does|do|will) [A-Za-z]+ (?:need|have) to ([a-z]+)\b", 問)
    if not mq:
        return None
    單 = _A46()._A42()._單
    X = 單(mq.group(1).split()[0])
    目 = re.search(rf"\b(?:needs|wants|has) to {mq.group(2)} (\d+) ([a-z]+)\b", s[0] + " " + (s[1] if len(s) > 2 else ""))
    if not 目 or 單(目.group(2)) != X:
        return None
    做 = " ".join(x for x in s[:-1] if re.search(r"(?i)\b(?:so far|already)\b", x))
    if not 做:
        return None
    已 = re.findall(r"(?<![\w./$])(\d+) ([a-z]+)\b", 做)
    全 = re.findall(r"(?<![\w./$])\d+(?![\w/])", " ".join(s[:-1]))
    if not 已 or len(全) != 1 + len(已) or any(單(w) != X for n, w in 已):
        return None
    v = Fraction(目.group(1)) - sum(Fraction(n) for n, w in 已)
    if v < 0:
        return None
    return _ok(v, [f"短句：目標 {目.group(1)} {X}；已做 {'＋'.join(n for n, w in 已)}", f"所求：{目.group(1)}−{sum(int(n) for n, w in 已)}＝{v}"])


_全數53 = lambda t: re.findall(r"(?<![\w./$])\d+(?:\.\d+)?(?![\w/])", t)


def 包裝件數(q):
    """手拆（train-2857）：3 packs of white T-shirts＋2 packs of blue T-shirts｜white come in packs of 6、blue in packs of 4｜問 T-shirts in all → 3×6＋2×4＝26。
    綁定：每種（修飾＋物）各一個包數、一個每包件數；物同一個；數字全吃；問 how many 物。"""
    s = _句們50(_數字化51(q))
    if len(s) < 3:
        return None
    問 = s[-1]
    文 = " ".join(s[:-1])
    容 = r"(packs?|box(?:es)?|bags?|cases?|cartons?|packages?|crates?)"
    包 = re.findall(rf"\b(\d+) {容} of ([a-z]+) ([A-Za-z-]+)\b", 文)
    每 = re.findall(rf"\b[Tt]he ([a-z]+) ([A-Za-z-]+) (?:come|comes|are sold|are packed) in {容} of (\d+)\b", 文)
    if len(包) < 2 or len(每) != len(包):
        return None
    單 = _A46()._A42()._單
    X = {單(x.lower()) for _, _, _, x in 包} | {單(x.lower()) for _, x, _, _ in 每}
    if len(X) != 1:
        return None
    X = X.pop()
    k = {m: Fraction(n) for m, _, _, n in 每}
    if len(k) != len(每) or any(m not in k for _, _, m, _ in 包) or len({m for _, _, m, _ in 包}) != len(包):
        return None
    if len(_全數53(文)) != 2 * len(包) or _全數53(問):
        return None
    mq = re.match(r"(?i)how many ([A-Za-z-]+)", 問)
    if not mq or 單(mq.group(1).lower()) != X or not re.search(r"(?i)\b(?:in all|in total|altogether|total)\b", 問):
        return None
    v = sum(Fraction(n) * k[m] for n, _, m, _ in 包)
    return _ok(v, ["短句：" + "；".join(f"{m} {n} 包×{k[m]}" for n, _, m, _ in 包), f"所求：{v} {X}"])


def 量和除率(q):
    """手拆（train-3494）：bathroom 24 square feet＋kitchen 80 square feet｜mop 8 square feet per minute｜問 minutes → 104÷8＝13。
    綁定：一個率（N U per T）；其餘每個數都接同一個 U；問 how many T(s)；數字全吃。"""
    s = _句們50(q)
    t = " ".join(s)
    if not s or "?" not in s[-1]:
        return None
    U = r"((?:square |cubic )?[a-z]+)"
    mr = list(re.finditer(rf"\b(\d+(?:\.\d+)?) {U} (?:per|a|an|each) (minute|hour|day)\b", t))
    if len(mr) != 1:
        return None
    u, T = mr[0].group(2), mr[0].group(3)
    if re.fullmatch(r"dollars?|cents?|euros?|pounds?", u) or re.search(r"(?i)\b(?:plus|charges?|fee|paid|pays|cost)\b", t):
        return None          # 錢（17 dollars plus 7 dollars an hour：固定費＋時薪）不是「量÷率」（外池兩臂 M1366 拒→錯）
    if re.search(rf"(?i)\b(?:{_時RX53}|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", t):
        return None          # 量分屬不同時段（9 shirts yesterday and 8 shirts today，問 today）→ 不加總（svamp-chal-67 拒→錯）
    if not re.search(rf"(?i)\bhow many {T}s\b", s[-1]):
        return None
    其 = [m for m in re.finditer(rf"\b(\d+(?:\.\d+)?) {re.escape(u)}\b", t) if m.start() != mr[0].start()]
    if len(其) < 2 or len(_全數53(t)) != len(其) + 1:
        return None
    總 = sum(Fraction(m.group(1)) for m in 其)
    v = 總 / Fraction(mr[0].group(1))
    return _ok(v, [f"短句：{'＋'.join(m.group(1) for m in 其)}＝{總} {u}；每 {T} {mr[0].group(1)} {u}", f"所求：{總}÷{mr[0].group(1)}＝{v} {T}s"])


def 產率天數(q):
    """手拆（train-1961）：produces 50 candies per hour｜produce 4000 candies｜works 10 hours every day｜問 days → 4000÷50÷10＝8。不整除 → 拒。"""
    t = " ".join(_句們50(_數字化51(q)))
    mr = re.search(r"\b(?:produces|makes|bakes|builds|prints|packs) (\d+(?:\.\d+)?) ([a-z]+) (?:per|an|each|every) hour\b", t)
    if not mr:
        return None
    單 = _A46()._A42()._單
    mt = re.search(rf"\b(?:produce|make|bake|build|print|pack) (\d+) {mr.group(2)}\b", t)
    mh = re.search(r"\bworks? (?:for )?(\d+(?:\.\d+)?) hours (?:every|each|a|per) day\b", t)
    if not mt or not mh or not re.search(r"(?i)\bhow many days\b", t) or len(_全數53(t)) != 3:
        return None
    v = Fraction(mt.group(1)) / Fraction(mr.group(1)) / Fraction(mh.group(1))
    if v.denominator != 1:
        return _拒("產率天數：不整除")
    return _ok(v, [f"短句：每時 {mr.group(1)} {單(mr.group(2))}；每天 {mh.group(1)} 時 → 每天 {Fraction(mr.group(1)) * Fraction(mh.group(1))}", f"所求：{mt.group(1)}÷{Fraction(mr.group(1)) * Fraction(mh.group(1))}＝{v} 天"])


_實53 = r"((?:[Bb]ucket|[Bb]ox|[Bb]asket|[Bb]ag|[Jj]ar|[Tt]eam|[Cc]lass|[Gg]roup|[Ss]helf|[Tt]ank) [A-Z]\b|[A-Z][a-z]+)"


def 鏈式多少合計(q):
    """手拆（train-775）：Bucket A has 4 more pieces of fruit than bucket B｜bucket B has 3 more than bucket C｜If bucket C has 9｜問 all 3 buckets
    → C＝9、B＝12、A＝16 → 37。綁定：每條關係 E1 has K more／fewer X than E2；一個錨點 E has N X；物同一個；問 in all／altogether／total；
    實體全部解得出、數字全吃；問句點的實體數（all 3／the three）要等於實體數。"""
    t = _數字化51(re.sub(r"\s+", " ", q.strip()))
    s = _句們50(t)
    if len(s) < 2:
        return None
    問 = s[-1]
    mi = re.match(r"If ([^,]+), (how many .+\?)$", 問)
    文 = " ".join(s[:-1]) + ((" " + mi.group(1) + ".") if mi else "")
    問 = mi.group(2) if mi else 問
    mq = re.match(r"(?i)how many ((?:pieces of )?[a-z]+) (?:are|do|did|were) .*\b(?:in all|altogether|in total|total|combined)\b", 問)
    if not mq:
        return None
    單 = _A46()._A42()._單
    X = 單(mq.group(1).split()[-1])
    關 = [(m.group(1).lower(), Fraction(m.group(2)) * (1 if m.group(3) == "more" else -1), 單(m.group(4).split()[-1]), m.group(5).lower())
         for m in re.finditer(rf"{_實53} has (\d+) (more|fewer) ((?:pieces of )?[a-z]+) than {_實53}", 文)]
    錨 = [(m.group(1).lower(), Fraction(m.group(2)), 單(m.group(3).split()[-1])) for m in re.finditer(rf"{_實53} has (\d+) ((?:pieces of )?[a-z]+)\b", 文)
         if m.group(3) not in ("more", "fewer", "less")]
    if len(關) < 2 or len(錨) != 1 or any(r[2] != X for r in 關) or 錨[0][2] != X:
        return None
    實 = {r[0] for r in 關} | {r[3] for r in 關} | {錨[0][0]}
    開 = re.match(r"(\d+) [a-z]+ (?:are|hold|contain|have)\b", 文)          # Three buckets are holding …（開場句的數＝實體數）
    if len(_全數53(文)) != len(關) + 1 + (1 if 開 and int(開.group(1)) == len(實) else 0):
        return None
    值 = {錨[0][0]: 錨[0][1]}
    for _ in range(len(關) + 1):
        for a, k, _x, b in 關:
            if b in 值 and a not in 值:
                值[a] = 值[b] + k
            elif a in 值 and b not in 值:
                值[b] = 值[a] - k
    實 = {r[0] for r in 關} | {r[3] for r in 關} | {錨[0][0]}
    if set(值) != 實 or any(v <= 0 for v in 值.values()):
        return None
    for a, k, _x, b in 關:
        if 值[a] - 值[b] != k:
            return None
    mn = re.search(r"\b(?:all|the) (\d+)\b", 問)
    if mn and int(mn.group(1)) != len(實):
        return None
    v = sum(值.values())
    return _ok(v, ["短句：" + "；".join(f"{k}＝{x}" for k, x in 值.items()), f"所求：合計＝{v}"])


_說法們53 = (("句型改寫53", 句型改寫53), ("日率日數", 日率日數), ("共耗天數", 共耗天數), ("頻率倍", 頻率倍), ("合力率", 合力率), ("目標差額", 目標差額),
            ("包裝件數", 包裝件數), ("量和除率", 量和除率), ("產率天數", 產率天數), ("鏈式多少合計", 鏈式多少合計))
觸發詞["鏈式多少合計"] = {"more", "fewer"}
_說法族49["鏈式多少合計"] = "關係網通用"
族來源.setdefault("關係網通用", {}).setdefault("說法", []).append("鏈式多少合計")
觸發詞["包裝件數"] = {"packs of", "boxes of", "bags of", "cases of", "come in"}
觸發詞["量和除率"] = {"per minute", "per hour", "a minute", "an hour", "per day"}
觸發詞["產率天數"] = {"how many days"}
for _名, _族 in (("包裝件數", "合計句"), ("量和除率", "率乘量"), ("產率天數", "率乘量")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)
觸發詞["合力率"] = {"each round", "per minute", "per hour", "a week", "a day", "per day", "per week", "an hour", "a minute"}
觸發詞["目標差額"] = {"so far", "already"}
for _名, _族 in (("合力率", "率乘量"), ("目標差額", "合計句")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)
觸發詞["句型改寫53"] = {"if ", "however", " and ", "then", "more", "fewer", "taller", "shorter"}
觸發詞["日率日數"] = {"each day", "every day", "a day", "per day"}
觸發詞["共耗天數"] = {"last"}
觸發詞["頻率倍"] = {"often"}
for _名, _族 in (("句型改寫53", "單帳鏈"), ("日率日數", "率乘量"), ("共耗天數", "率乘量"), ("頻率倍", "關係網通用")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)


# ─────────────── A1 第五十四任【新增】：NIM 第四輪 A1 剩餘拒答（前面全部說法都拒時才試；掛進原族）───────────────
# 開關：環境變數 A1五十四=0；--不要A1四十七<說法名或族名>。
#   單帳鏈·名詞化問句：問句問「V 的成品」（paintings they made），陳述用動詞 V 帶物 X（painted 8 times as many canvases）→ 問句改成 X they V-ed 重讀
#   關係網通用·屬性倍加：A's height is K times B's height／A is K times as tall as B ＋ B is N U tall ＋ 問 how tall will A be after growing M (more) U → K×N＋M
#   關係網通用·序數容器：N X in one／the first C ＋ a second／third C held K more／fewer X than the first C ＋ 問 the second and third Cs together → 逐個算再加
def 全關54():
    return os.environ.get("A1五十四") == "0"


_深54 = [0]


def _子解54(q2):
    """改寫後整題重讀（同 _子解53，用自己的 _深54 防遞迴）。推測／拒 → None。"""
    if _深54[0]:
        return None
    _深54[0] = 1
    try:
        import 英文讀解 as E
        存 = list(getattr(E, "_末w", []) or [])
        try:
            r = E.解(q2)
        except Exception:
            r = None
        finally:
            if hasattr(E, "_末w"):
                E._末w[:] = 存
    finally:
        _深54[0] = 0
    if not r or r.get("status") != "ok" or r.get("value") is None or r.get("推測"):
        return None
    return r


def 名詞化問句(q):
    """手拆（NIM 段加總寬-1#3）：Ava painted 8 times as many canvases as her sister.｜Her sister painted 1 canvas.｜
    問 the total number of paintings they made → paintings＝painted 的成品＝canvases → sister 1、Ava 8 → 9。
    分歧：問句的物 painting 陳述沒出現 → 讀不出所求。綁定：問句物＝陳述某動詞的 -ing 名詞化；那個動詞在陳述只帶一種物；改寫後原族重讀。"""
    if _深54[0]:
        return None
    s = _句們50(q)
    if len(s) < 2:
        return None
    問 = s[-1]
    m = re.search(r"(?i)\b(total number of|how many) ([a-z]+?)ings? (?:(did|do|does|have|has|had) )?(they|he|she|[A-Z][a-z]+) "
                  r"(?:make|made|do|did|create|created|produce|produced|complete|completed|finish|finished)\b", 問)
    if not m:
        return None
    幹 = m.group(2).lower()
    陳 = " ".join(s[:-1])
    動 = list(re.finditer(rf"(?i)\b({幹}e?d)\b (?:(?:\w+ )?times as many|twice as many|\d+ (?:more|fewer)|(?:\d+|a|an|one)(?! times\b)) ([a-z]+)\b", 陳))
    if not 動:
        return None
    物們 = {_單(x.group(2)) for x in 動}
    if len(物們) != 1 or re.search(rf"(?i)\b{幹}ings?\b", 陳):
        return None
    X = next(iter(物們))
    Xs = next((x.group(2) for x in 動 if _單(x.group(2)) != x.group(2).lower()), X + "s")
    過去 = 動[0].group(1).lower()
    動詞 = 幹 if m.group(3) else 過去
    新問 = 問[:m.start(2)] + f"{Xs} " + 問[m.start(3) if m.group(3) else m.start(4):m.start(4)] + m.group(4) + f" {動詞}" + 問[m.end():]
    t = " ".join(s[:-1] + [新問])
    r = _子解54(t)
    if r is None or Fraction(r["value"]) <= 0:
        return None
    return _ok(r["value"], [f"說法改寫〔名詞化問句〕：{幹}ings＝{過去} 的 {Xs}", "改寫後重讀：" + t] + [str(x) for x in r.get("過程", [])][-6:])


_量詞54 = {"twice": 2, "double": 2, "triple": 3, "thrice": 3}
_長單54 = r"meters?|metres?|feet|foot|inches|inch|centimeters?|cm|yards?"


def 屬性倍加(q):
    """手拆（NIM 年齡說法重讀-1#1）：Emma's height is four times Noah's height.｜Noah is 2 meters tall.｜問 how tall will Emma be after growing 5 more meters
    → 4×2＝8，再長 5 → 13。綁定：剛好 3 個數（倍數、B 身高、長高量），單位一致；問句主詞＝倍數句主詞。"""
    s = _句們50(q)
    t = " ".join(s)
    m1 = re.search(r"\b([A-Z][a-z]+)'s height is ([a-z]+|\d+(?:\.\d+)?) times ([A-Z][a-z]+)'s height\b", t) or \
        re.search(r"\b([A-Z][a-z]+) is ([a-z]+|\d+(?:\.\d+)?) times as tall as ([A-Z][a-z]+)\b", t) or \
        re.search(r"\b([A-Z][a-z]+) is (twice|thrice) as tall as ([A-Z][a-z]+)\b", t)
    if not m1 or m1.group(1) == m1.group(3):
        return None
    k = _量詞54.get(m1.group(2).lower()) or _值51(m1.group(2))
    if not k or k <= 0:
        return None
    A, B = m1.group(1), m1.group(3)
    m2 = re.search(rf"\b(?:If )?{B} is (\d+(?:\.\d+)?) ({_長單54}) tall\b", t)
    mq = re.search(rf"(?i)\bhow tall will {A} be (?:after|once|when) (?:(?:he|she) )?(?:grows?|growing|has grown) (?:by )?(?:another )?(\d+(?:\.\d+)?) (?:more )?({_長單54})(?: more)?\?$", t)
    if not (m2 and mq):
        return None
    if _A46()._A42()._單(m2.group(2)) != _A46()._A42()._單(mq.group(2)):
        return None
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", t)) != 2 + (1 if re.fullmatch(r"\d+(?:\.\d+)?", m1.group(2)) else 0):
        return None
    v = k * Fraction(m2.group(1)) + Fraction(mq.group(1))
    return _ok(v, [f"短句：{B}＝{m2.group(1)} {m2.group(2)}；{A}＝{k}×{B}＝{k * Fraction(m2.group(1))}", f"短句：{A} 再長 {mq.group(1)} {mq.group(2)}",
                   f"所求：{k * Fraction(m2.group(1))}＋{mq.group(1)}＝{v}"])


_序54 = {"first": 1, "one": 1, "second": 2, "another": 2, "third": 3, "fourth": 4, "fifth": 5}


def 序數容器(q):
    """手拆（NIM 關係量-換人-2#3）：17 goldfish in one tank｜A second tank held 4 more goldfish than the first tank｜a third tank held 6 fewer … than the first tank
    ｜問 the second and third tanks together → 21＋11＝32。綁定：容器名一致；錨點容器只有一個給數；每個關係句一個數；問句列出的序數都算得出。"""
    s = _句們50(q)
    if len(s) < 2 or "?" not in s[-1]:
        return None
    陳 = " ".join(s[:-1])
    陳 = re.sub(r",? and (?=(?:a|an|the) (?:second|third|fourth|fifth)\b)", ". ", 陳)
    錨 = re.findall(r"\b(\d+) ([a-z]+) in (?:one|the first|a) ([a-z]+)\b", 陳)
    if len(錨) != 1:
        return None
    n0, X, C = 錨[0]
    X1, C1 = _單(X), _單(C)
    值 = {1: Fraction(n0)}
    關 = re.findall(r"(?i)\b(?:a|an|the) (second|third|fourth|fifth|another) ([a-z]+) (?:held|holds|had|has|contained|contains|was holding) (\d+) (more|fewer|less) ([a-z]+) than the (first|second|third|fourth) ([a-z]+)\b", 陳)
    if not 關 or any(_單(c) != C1 or _單(c2) != C1 or _單(x) != X1 for _, c, _, _, x, _, c2 in 關):
        return None
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", 陳)) != 1 + len(關):
        return None
    for _ in range(len(關) + 1):
        for a, _c, k, d, _x, b, _c2 in 關:
            ia, ib = _序54[a.lower()], _序54[b.lower()]
            if ib in 值 and ia not in 值:
                值[ia] = 值[ib] + (Fraction(k) if d.lower() == "more" else -Fraction(k))
    if len(值) != 1 + len(關) or any(v < 0 for v in 值.values()):
        return None
    問 = s[-1]
    mq = re.search(rf"(?i)\bhow many {X}s? (?:were|are|was|is) (?:there )?in the (first|second|third|fourth) (?:{C1}s? )?and (?:the )?(first|second|third|fourth) {C1}s?(?: together| combined| in total| altogether)?\?$", 問)
    mq1 = re.search(rf"(?i)\bhow many {X}s? (?:were|are|was|is) (?:there )?in the (first|second|third|fourth) {C1}\?$", 問)
    mqa = re.search(rf"(?i)\bhow many {X}s? (?:were|are) (?:there )?in (?:all (?:three|four|the) {C1}s|the {C1}s)(?: together| combined| in total| altogether)?\?$", 問)
    if mq:
        要 = [_序54[mq.group(1).lower()], _序54[mq.group(2).lower()]]
    elif mq1:
        要 = [_序54[mq1.group(1).lower()]]
    elif mqa:
        要 = sorted(值)
    else:
        return None
    if any(i not in 值 for i in 要) or len(set(要)) != len(要):
        return None
    v = sum(值[i] for i in 要)
    return _ok(v, ["短句：" + "；".join(f"第{i}個 {C1}＝{值[i]}" for i in sorted(值)), f"所求：{'＋'.join(str(值[i]) for i in 要)}＝{v}"])


def 問句改寫54(q):
    """手拆（train-741）：Angelina is 4 years older than Justin is now.｜In 5 years, Angelina will be 40.｜Calculate the age of Justin currently.
    → Angelina now 35、Justin 31。分歧：問句「Calculate the age of X currently」讀不出所求；改成 How old is X now? 原族會讀。
    只改問句（祈使句／what is 問年齡），陳述一個字都不動。"""
    if _深54[0]:
        return None
    s = _句們50(q)
    if len(s) < 2:
        return None
    問 = s[-1]
    m = re.fullmatch(r"(?i)(?:calculate|find|determine|compute|what is|what's) (?:the )?(?:current |present )?age of ([A-Z][a-z]+)(?: (?:currently|now|today|at present|right now))?[.?]", 問) or \
        re.fullmatch(r"(?i)(?:calculate|find|determine|compute|what is|what's) ([A-Z][a-z]+)'s (?:current |present )?age(?: (?:currently|now|today|at present|right now))?[.?]", 問)
    if not m:
        return None
    新問 = f"How old is {m.group(1)} now?"
    t = " ".join(s[:-1] + [新問])
    r = _子解54(t)
    if r is None or Fraction(r["value"]) <= 0:
        return None
    return _ok(r["value"], ["說法改寫〔問句改寫54〕：" + 問 + " → " + 新問, "改寫後重讀：" + t] + [str(x) for x in r.get("過程", [])][-6:])


def 硬幣差額(q):
    """手拆（train-788）：Karen 32 quarters｜Christopher 64 quarters｜問 How much more money does Christopher have → (64−32)×25 分＝$8。
    綁定：剛好兩個人、各一句「has N <同一種硬幣>」、全題只有這兩個數；問 how much more money does B have (than A)；面值查知識庫 換算.json。"""
    s = _句們50(q)
    if len(s) < 3:
        return None
    陳 = " ".join(s[:-1])
    帳 = re.findall(r"\b([A-Z][a-z]+) has (\d+) (pennies|penny|nickels?|dimes?|quarters?)\b", 陳)
    if len(帳) != 2 or 帳[0][0] == 帳[1][0] or _幹(帳[0][2]) != _幹(帳[1][2]):
        return None
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", " ".join(s))) != 2:
        return None
    mq = re.fullmatch(r"(?i)how much more money does ([A-Z][a-z]+) have(?: than ([A-Z][a-z]+))?\?", s[-1])
    if not mq:
        return None
    人 = {a: Fraction(n) for a, n, _ in 帳}
    B = mq.group(1)
    if B not in 人 or (mq.group(2) and mq.group(2) not in 人):
        return None
    A = mq.group(2) or next(a for a in 人 if a != B)
    幣 = "penny" if 帳[0][2].lower().startswith("penn") else _幹(帳[0][2])
    值 = _幣值49().get(幣)
    if not 值:
        return None
    差 = 人[B] - 人[A]
    if 差 <= 0:
        return None
    v = 差 * 值 / 100
    return _ok(v, [f"短句：{A}＝{人[A]} {幣}；{B}＝{人[B]} {幣}；1 {幣}＝{值} 分（知識庫 換算）", f"所求：({人[B]}−{人[A]})×{值}÷100＝{v} 元"])


# ── 率乘量·量綱鏈54：每個量帶單位（X per Y＝率），全部相乘（必要時某些率倒過來除），單位要剛好消成問句要的單位 ──
# 換算（同量綱才換）：時間 分；長度 吋；容量 杯；重量 克；錢 元。month 只在題目給「N day month」或題目裡有 week 的率時才換（4 週；GSM 慣例）。
_綱54 = {
    "second": ("時", Fraction(1, 60)), "minute": ("時", Fraction(1)), "hour": ("時", Fraction(60)), "day": ("時", Fraction(1440)),
    "week": ("時", Fraction(10080)), "year": ("時", Fraction(10080 * 52)),
    "inch": ("長", Fraction(1)), "foot": ("長", Fraction(12)), "yard": ("長", Fraction(36)), "mile": ("長", Fraction(63360)),
    "cup": ("容", Fraction(1)), "pint": ("容", Fraction(2)), "quart": ("容", Fraction(4)), "gallon": ("容", Fraction(16)),
    "gram": ("重", Fraction(1)), "kilogram": ("重", Fraction(1000)),
    "$": ("錢", Fraction(1)), "dollar": ("錢", Fraction(1)), "cent": ("錢", Fraction(1, 100)),
}
_數54 = r"(\$?(?:\d+/\d+|\d+(?:\.\d+)?|\.\d+))"
_助54 = {"do", "does", "did", "are", "is", "were", "was", "will", "would", "can", "could", "has", "have", "had", "should", "must", "of", "in",
        "to", "per", "a", "an", "each", "for", "on", "at", "from", "every", "and", "with", "by", "there", "he", "she", "they", "it", "we", "you"}


def _值54(x):
    x = x.lstrip("$")
    try:
        return Fraction(x)
    except (ValueError, ZeroDivisionError):
        return None


def _詞54(w):
    w = w.lower().strip()
    if w in ("$", "dollars", "dollar"):
        return "$"
    w = _單(w)
    return {"feet": "foot", "hr": "hour", "hrs": "hour", "min": "minute", "mins": "minute", "kg": "kilogram", "lb": "pound", "cents": "cent"}.get(w, w)


def 量綱鏈54(q):
    """手拆（train-6729）：1 chocolate bar 要 1.5 grams sugar（gram/bar）｜每分鐘做 36 bars（bar/minute）｜問 2 minutes 要幾 grams
    → 1.5×36×2＝108。手拆（train-2565）：9 flights｜each flight is 10 feet（foot/flight）｜each step is 18 inches（inch/step）｜問 how many steps
    → 9×10×12÷18＝60（step 要在分子，inch/step 只能倒過來除）。
    綁定：題中每個數都要進一個量；先試全部相乘，對不上才試倒除，倒除只收唯一一種組合；無單位的倍數（by a factor of K）只能乘。"""
    import itertools
    import 英文樣板_A1三十五 as A35
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", A35.正規(q))          # 974,000 → 974000
    s = _句們50(t)
    if len(s) < 2 or not ("?" in s[-1] or re.match(r"(?i)(?:if [^,]+, )?(?:calculate|find|determine|compute)\b", s[-1])):
        return None
    問 = s[-1]
    全數 = [m for m in re.finditer(r"(?<![\w/.])\$?(?:\d+/\d+|\d+(?:\.\d+)?|\.\d+)(?![\w/])", t)]
    if not 2 <= len(全數) <= 5:
        return None
    用號 = set()      # 用掉的 全數 序號
    量 = []          # (值, {單位: 次方})

    def _號(pos):
        return next((i for i, x in enumerate(全數) if x.start() <= pos < x.end()), None)

    class _用集:
        def __contains__(self, pos):
            return _號(pos) in 用號

        def add(self, pos):
            i = _號(pos)
            if i is not None:
                用號.add(i)

        def update(self, ps):
            for p in ps:
                self.add(p)
    用 = _用集()

    def 取(m, gi):
        用.add(m.start(gi))

    def _物(a, b):
        """N a (b)：b 是 a 後面的字；b 存在且不是介系詞／of → 物＝b（36 chocolate bars），否則＝a（10 hours of work）"""
        if b and b.lower() not in ("of", "in", "to", "per", "a", "an", "each", "for", "on", "at", "from", "every", "and", "with", "by"):
            return b
        return a

    月天 = None
    for m in re.finditer(rf"\b{_數54}[- ]day months?\b", t):
        月天 = _值54(m.group(1)); 取(m, 1)
    # P3：To produce one X, … needs N Y
    for m in re.finditer(rf"(?i)\bto (?:produce|make|bake|build|create) (?:1|one|a|an) (?:[a-z]+ )?([a-z]+), [^.?]*?\bneeds? {_數54} ([a-z]+)\b", t):
        量.append((_值54(m.group(2)), {_詞54(m.group(3)): 1, _詞54(m.group(1)): -1}))
        取(m, 2)
        用.update(x.start() for x in 全數 if m.start() <= x.start() < m.start(2))
    # P2：Every／Each Y(,) … N X（同一句、第一個數）／During one Y, … N X
    for m in re.finditer(rf"(?:^|(?<=[.?!] ))(?:Every|Each|During (?:1|one|an?)) ([a-z]+),? [^.?]*?{_數54} ([a-z]+)(?: ([a-z]+))?\b", t):
        if m.start(2) in 用 or _詞54(m.group(1)) not in _綱54 or _綱54[_詞54(m.group(1))][0] != "時":
            continue          # 只收時間（Every minute／Each day）；Each table leg has 3 screws 不是率（外池卡 每件中心詞-反2）
        量.append((_值54(m.group(2)), {_詞54(_物(m.group(3), m.group(4))): 1, _詞54(m.group(1)): -1}))
        取(m, 2)
        用.update(x.start() for x in 全數 if m.start() <= x.start() < m.start(2))
    # P15：Each／Every Y has／contains／is made up of N (adj) X（Y 緊接動詞；Each table leg has … 的 Y 後面不是動詞 → 不收）
    for m in re.finditer(rf"(?:^|(?<=[.?!] ))(?:Every|Each) ([a-z]+) (?:has|have|contains|holds|is made up of|consists of|needs|requires|uses) {_數54} ([a-z]+)(?: ([a-z]+))?(?: ([a-z]+))?\b", t):
        if m.start(2) in 用:
            continue
        物 = _物(m.group(3), m.group(4))
        if m.group(5) and m.group(4) and m.group(5).lower() not in _助54 and m.group(4).lower() not in _助54:
            物 = m.group(5)            # eight huge steps／three massive blocks：兩個修飾語
        量.append((_值54(m.group(2)), {_詞54(物): 1, _詞54(m.group(1)): -1}))
        取(m, 2)
    # P5：N X … every M Y（1/2 gallon jugs of coffee every 4 days）
    for m in re.finditer(rf"\b{_數54} ([a-z]+)\b[a-z ]*? every {_數54} ([a-z]+)\b", t):
        if m.start(1) in 用 or m.start(3) in 用 or _詞54(m.group(4)) not in _綱54:
            continue
        v1, v2 = _值54(m.group(1)), _值54(m.group(3))
        量.append((v1 / v2, {_詞54(m.group(2)): 1, _詞54(m.group(4)): -1}))
        取(m, 1); 取(m, 3)
    # P10：each X is N Y
    for m in re.finditer(rf"(?i)\beach ([a-z]+) is {_數54} ([a-z]+)\b", t):
        if m.start(2) in 用:
            continue
        量.append((_值54(m.group(2)), {_詞54(m.group(3)): 1, _詞54(m.group(1)): -1}))
        取(m, 2)
    # P12：N X per M Y（673 cell phones per 1000 people）
    for m in re.finditer(rf"\b{_數54} ([a-z]+)(?: ([a-z]+))? per {_數54} ([a-z]+)\b", t):
        if m.start(1) in 用 or m.start(4) in 用:
            continue
        量.append((_值54(m.group(1)) / _值54(m.group(4)), {_詞54(_物(m.group(2), m.group(3))): 1, _詞54(m.group(5)): -1}))
        取(m, 1); 取(m, 4)
    # P13：takes N Y to V M X（takes 3 days to make 18 drums）＝M X per N Y
    for m in re.finditer(rf"\btakes? {_數54} ([a-z]+) to [a-z]+ {_數54} ([a-z]+)\b", t):
        if m.start(1) in 用 or m.start(3) in 用 or _詞54(m.group(2)) not in _綱54:
            continue
        量.append((_值54(m.group(3)) / _值54(m.group(1)), {_詞54(m.group(4)): 1, _詞54(m.group(2)): -1}))
        取(m, 1); 取(m, 3)
    # P14：The population of P is N ＝ N 人
    for m in re.finditer(rf"(?i)\bthe population of (?:[A-Z][a-z]+ ?)+ (?:is|was) {_數54}\b", t):
        if m.start(1) in 用:
            continue
        量.append((_值54(m.group(1)), {"person": 1}))
        取(m, 1)
    # P1：N X (of Z) per／a／an／each Y
    for m in re.finditer(rf"\b{_數54} ([a-z]+)(?: of [a-z]+)? (?:per|a|an|each) ([a-z]+)\b", t):
        if m.start(1) in 用 or _詞54(m.group(3)) in ("lot", "bit", "few", "total", "couple"):
            continue
        X = "$" if m.group(1).startswith("$") else _詞54(m.group(2))
        if m.group(1).startswith("$"):
            量.append((_值54(m.group(1)), {"$": 1, _詞54(m.group(2)): -1}))     # $.01 per visit：第 2 組是 per 後的字
        else:
            量.append((_值54(m.group(1)), {X: 1, _詞54(m.group(3)): -1}))
        取(m, 1)
    for m in re.finditer(r"\$((?:\d+(?:\.\d+)?|\.\d+)) (?:per|a|an|each) ([a-z]+)\b", t):
        if m.start(1) in 用:
            continue
        量.append((_值54(m.group(1)), {"$": 1, _詞54(m.group(2)): -1}))
        用.add(m.start(1))
    # 倍數（無單位）
    倍 = []
    for m in re.finditer(rf"\bby a factor of {_數54}\b", t):
        倍.append(_值54(m.group(1))); 取(m, 1)
    # P6：for／in／during／over N Y（時間、長度）
    for m in re.finditer(rf"\b(?:for|in|during|over) {_數54} ([a-z]+)\b", t):
        if m.start(1) in 用 or _詞54(m.group(2)) not in _綱54:
            continue
        量.append((_值54(m.group(1)), {_詞54(m.group(2)): 1}))
        取(m, 1)
    # P11：剩下的「N X」（climbs up 9 flights；問句的 to make 360 drums 也算）
    for m in re.finditer(rf"\b{_數54} ([a-z]+)(?: ([a-z]+))?\b", t):
        if m.start(1) in 用 or m.group(2) in ("times", "more", "less", "fewer", "percent", "of", "and", "or"):
            continue
        量.append((_值54(m.group(1)), {_詞54(_物(m.group(2), m.group(3)) if (m.group(3) or "").lower() not in _助54 else m.group(2)): 1}))
        取(m, 1)
    if len(用號) != len(全數) or not 量 or any(v is None or v <= 0 for v, _ in 量):
        return None
    if len(量) == 1 and not 倍 and len(量[0][1]) != 2:
        return None
    if not any(len(u) == 2 for _, u in 量):
        return None
    # 外池兩臂 第一次（12-04）抓到的錯，改成擋：
    #   ① 題裡有分數詞／差／剩／交易詞（one-fourth of the slices、how many more、left）→ 不是純乘除鏈（asdiv-0679、svamp-455／701、補整除-反1）
    if re.search(r"(?i)\b(?:half|third|thirds|fourth|fourths|quarter|fifth|percent|twice|double|triple|more|less|fewer|left|remain|remaining|rest|sold|gave|lost|ate|spent|total of)\b|%", t):
        return None
    #   ② 兩個以上的人名 → 率和時數可能不是同一人（量綱鏈-反人：Carl types 50 words per minute. If Dana types …）
    if len(set(_名們50(t)) - {"How", "What", "If", "Each", "Every", "During", "To", "The", "A", "An", "In", "At", "Making"}) > 1:
        return None
    #   ③ 題裡出現的「每 時間」（Every week、a day）一定要進某個量或所求（Ivan：Every week 沒用到 → train-802 錯答 28）
    for w in re.findall(r"(?i)\b(?:every|each|per|a|an) (second|minute|hour|day|week|month|year)s?\b", t):
        if not any(_詞54(w) in u for _, u in 量) and _詞54(w) not in {_詞54(x) for x in re.findall(r"[a-z]+", 問.lower())}:
            return None
    # 所求單位
    mq = re.search(r"(?i)\bhow many ([a-z]+(?: [a-z]+)?)(?: of [a-z]+)? .*?(?:\b(?:a|per|each|an) ([a-z]+))?\?$", 問) or \
        re.search(r"(?i)\btotal number of ([a-z]+(?: [a-z]+)?)\b.*?(?:\bin (?:a|an|one) ([a-z]+))?[.?]$", 問)
    if mq and mq.group(2) and mq.group(2).lower() in ("lot", "bit", "few", "total", "couple", "row"):
        return None
    if mq:
        w = mq.group(1).split()
        所物 = w[1] if len(w) == 2 and w[1].lower() not in _助54 and w[1].lower() not in ("of",) else w[0]
    錢問 = re.search(r"(?i)\bhow much (?:money )?(?:does|did|will|would|can) (?:he|she|they|it|[A-Z][a-z]+) (?:make|earn|get|spend|pay)\b.*?(?:\b(?:a|per|each|an) ([a-z]+))?\?$", 問)
    if mq:
        目 = {_詞54(所物): 1}
        if mq.group(2):
            目[_詞54(mq.group(2))] = 目.get(_詞54(mq.group(2)), 0) - 1
    elif 錢問:
        目 = {"$": 1}
        if 錢問.group(1):
            目[_詞54(錢問.group(1))] = -1
    else:
        return None
    有週 = any("week" in u for _, u in 量)

    def 歸(u):
        """→ (尺度, {量綱或物: 次方})"""
        k, d = Fraction(1), {}
        for w, e in u.items():
            if w == "month":
                if 月天:
                    kk = 月天 * 1440
                elif 有週:
                    kk = Fraction(4 * 10080)
                else:
                    return None
                k *= kk ** e
                d["時"] = d.get("時", 0) + e
            elif w in _綱54:
                g, kk = _綱54[w]
                k *= kk ** e
                d[g] = d.get(g, 0) + e
            else:
                d[w] = d.get(w, 0) + e
        return k, {a: b for a, b in d.items() if b}

    目歸 = 歸(目)
    if 目歸 is None:
        return None
    解們 = []
    for 號 in itertools.product((1, -1), repeat=len(量)):
        k, d, v = Fraction(1), {}, Fraction(1)
        壞 = False
        for (值, u), e in zip(量, 號):
            r = 歸(u)
            if r is None:
                壞 = True; break
            v *= 值 ** e
            k *= r[0] ** e
            for a, b in r[1].items():
                d[a] = d.get(a, 0) + b * e
        if 壞:
            continue
        d = {a: b for a, b in d.items() if b}
        if d == 目歸[1]:
            解們.append((號, v * k / 目歸[0]))
        if all(e == 1 for e in 號) and 解們:
            break
    if not 解們:
        return None
    if not all(e == 1 for e in 解們[0][0]) and len({x[1] for x in 解們}) != 1:
        return None
    號, v = 解們[0]
    for k in 倍:
        v *= k
    if v <= 0:
        return None
    return _ok(v, ["短句：" + "；".join(f"{值}{' '.join(f'{w}^{e}' for w, e in u.items())}" for 值, u in 量) + (f"；倍 {'×'.join(map(str, 倍))}" if 倍 else ""),
                   f"所求：單位消成 {目}（{'乘' if all(e == 1 for e in 號) else '有倒除'}）＝{v}"])


def 複合名詞簡稱(q):
    """手拆（NIM 關係網補-1#3）：Tom has 7 more toy cars than Jerry who has 6 toy cars｜Emma collected 2 times the number of toy cars both boys have
    ｜問 toy cars → Jerry 6、Tom 13、Emma 2×19＝38。分歧：兩個字的物名（toy cars）原族只吃一個字 → 讀不出。
    改寫：全題每次出現中心詞（cars）前面都是同一個修飾語（toy）、至少 2 次 → 修飾語拿掉（物還是同一種），交原族重讀。"""
    if _深54[0]:
        return None
    t = q
    對 = re.findall(r"\b(?:\d+|more|fewer|many|of|the) ([a-z]+) ([a-z]+s)\b", t)
    改 = []
    for 修, 頭 in dict.fromkeys(對):
        if 修 in ("more", "fewer", "many", "of", "the", "less", "other", "extra", "new", "old", "same", "different") or (修.endswith("s") and not 修.endswith("ss")):
            continue
        全 = re.findall(rf"\b([a-z]+) {頭}\b", t)
        if len(全) < 2 or any(x != 修 for x in 全) or re.search(rf"(?<![a-z] ){頭}\b", re.sub(rf"\b{修} {頭}\b", "", t)):
            continue
        t = re.sub(rf"\b{修} {頭}\b", 頭, t)
        改.append(f"{修} {頭}→{頭}")
    if not 改:
        return None
    r = _子解54(t)
    if r is None or Fraction(r["value"]) <= 0:
        return None
    return _ok(r["value"], [f"說法改寫〔複合名詞簡稱〕：{'、'.join(改)}", "改寫後重讀：" + t] + [str(x) for x in r.get("過程", [])][-6:])


def 硬幣合計(q):
    """手拆（train-1835）：Teagan 200 pennies｜Rex 100 nickels｜Toni 330 dimes｜問 How much money did the three kids save altogether
    → 200×1＋100×5＋330×10 分＝4000 分＝$40。綁定：每個數後面都是硬幣名、全題只有這些數；問 how much money … altogether／in total／combined；
    「the three kids」的人數要等於有硬幣的人數；面值查知識庫 換算.json。"""
    s = _句們50(q)
    t = " ".join(s)
    項 = re.findall(r"\b(\d+) (pennies|penny|nickels?|dimes?|quarters?)\b", t)
    全 = re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", t)
    if len(項) < 2 or len(全) != len(項):
        return None
    mq = re.search(r"(?i)\bhow much money (?:did|do|does|will) (?:the (\w+) [a-z]+|they|[A-Z][a-z]+ and [A-Z][a-z]+) (?:save|have|has|collect|collected|saved)(?: [a-z]+)? (?:altogether|in total|combined|in all)\?$", t)
    if not mq:
        return None
    if mq.group(1) and _值51(mq.group(1)) != len(項):
        return None
    值表 = _幣值49()
    合 = Fraction(0)
    for n, c in 項:
        幣 = "penny" if c.lower().startswith("penn") else _幹(c)
        if 幣 not in 值表:
            return None
        合 += Fraction(n) * 值表[幣]
    v = 合 / 100
    return _ok(v, ["短句：" + "；".join(f"{n} {c}" for n, c in 項) + "（面值：知識庫 換算）", f"所求：合計 {合} 分＝{v} 元"])


def 時長剩餘(q):
    """手拆（train-769）：The recommended time was 5 minutes｜He put them in for 45 seconds｜問 How many seconds remained → 5×60−45＝255。
    綁定：剛好兩個時長（總時長、已過），單位不同時換成問句的單位（知識庫 換算）；問 how many U remained／are left／were left。"""
    s = _句們50(q)
    t = " ".join(s)
    全 = re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", t)
    if len(全) != 2:
        return None
    m1 = re.search(r"\b(?:recommended|required|needed|total|full|planned) (?:time|duration|cooking time|baking time) (?:was|is) (\d+(?:\.\d+)?) (seconds?|minutes?|hours?)\b", t)
    m2 = re.search(r"\b(?:put|left|kept|cooked|baked|ran|had) (?:them|it) (?:in )?for (\d+(?:\.\d+)?) (seconds?|minutes?|hours?)\b", t)
    mq = re.search(r"(?i)\bhow many (seconds|minutes|hours) (?:remained|remain|were left|are left|are remaining|were remaining)\?$", t)
    if not (m1 and m2 and mq):
        return None
    import 英文樣板_A1四十 as A40
    k1, k2 = A40._比值(m1.group(2), mq.group(1)), A40._比值(m2.group(2), mq.group(1))
    if k1 is None or k2 is None:
        return None
    總, 過 = Fraction(m1.group(1)) * k1, Fraction(m2.group(1)) * k2
    v = 總 - 過
    if v <= 0:
        return None
    return _ok(v, [f"短句：總時長 {m1.group(1)} {m1.group(2)}＝{總} {mq.group(1)}；已過 {過} {mq.group(1)}（知識庫 換算）", f"所求：{總}−{過}＝{v}"])


def 定速變化到時點(q):
    """手拆（train-77）：A boxer weighs 97 kg at 4 months from a fight｜lose 3 kg per month until the day of the fight｜問 weigh on the day
    → 97−3×4＝85。綁定：剛好三個數；起點句 weighs N U at T months from E；變化句 lose／gain R U per month until (the day of) E；單位一致。"""
    s = _句們50(q)
    t = " ".join(s)
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", t)) != 3:
        return None
    m1 = re.search(r"\bweighs (\d+(?:\.\d+)?) ([a-z]+) (?:at|with) (\d+) (weeks?|months?|days?) (?:from|before|away from|until) (?:the |a |an |his |her )?([a-z]+)\b", t)
    m2 = re.search(r"\b(lose|gain|lost|gained|losing|gaining) (\d+(?:\.\d+)?) ([a-z]+) (?:per|a|each|every) (week|month|day) until (?:the day of )?(?:the |his |her )?([a-z]+)\b", t)
    mq = re.search(r"(?i)\bhow much will (?:he|she|it|[A-Z][a-z]+|the [a-z]+) weigh (?:on|at|by) (?:the day of )?(?:the |his |her )?([a-z]+)\?$", t)
    if not (m1 and m2 and mq):
        return None
    if _單(m1.group(2)) != _單(m2.group(3)) or _單(m1.group(4)) != _單(m2.group(4)) or not (m1.group(5) == m2.group(5) == mq.group(1)):
        return None
    sg = -1 if m2.group(1).startswith("los") or m2.group(1) == "lose" else 1
    v = Fraction(m1.group(1)) + sg * Fraction(m2.group(2)) * Fraction(m1.group(3))
    if v <= 0:
        return None
    return _ok(v, [f"短句：起點 {m1.group(1)} {m1.group(2)}，離 {m1.group(5)} 還有 {m1.group(3)} {m1.group(4)}", f"短句：每 {m2.group(4)} {m2.group(1)} {m2.group(2)}",
                   f"所求：{m1.group(1)}{'−' if sg < 0 else '＋'}{m2.group(2)}×{m1.group(3)}＝{v}"])


def 分數容量箱數(q):
    """手拆（train-2436）：ship 5000 brochures｜Each box can only contain one-fifth of the brochures｜問 how many boxes are needed → 1÷(1/5)＝5。
    綁定：容量句 each Y can (only) contain／hold K of the X（K 是單位分數）；問 how many Ys are needed；總量數字只是背景（不影響答案）。"""
    s = _句們50(q)
    t = " ".join(s)
    m = re.search(r"\b[Ee]ach ([a-z]+) can (?:only )?(?:contain|hold|fit|carry) (one-[a-z]+|one [a-z]+|a [a-z]+|half|\d+/\d+) of the ([a-z]+)\b", t)
    mq = re.search(r"(?i)\bhow many ([a-z]+) (?:are|will be|would be) needed\b[^?]*\?$", t)
    if not (m and mq) or _單(mq.group(1)) != _單(m.group(1)):
        return None
    k = _K詞54(m.group(2))
    if k is None or not 0 < k < 1 or (1 / k).denominator != 1:
        return None
    if not re.search(rf"\b\d+ {m.group(3)}\b", t) or len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", t)) != 1:
        return None
    v = 1 / k
    return _ok(v, [f"短句：每個 {m.group(1)} 裝 {m.group(2)}＝{k} 的 {m.group(3)}", f"所求：1÷{k}＝{v} 個 {m.group(1)}"])


def _K詞54(w):
    w = w.lower().replace("-", " ")
    表 = {"one half": Fraction(1, 2), "a half": Fraction(1, 2), "half": Fraction(1, 2), "one third": Fraction(1, 3), "a third": Fraction(1, 3),
         "one fourth": Fraction(1, 4), "a fourth": Fraction(1, 4), "one quarter": Fraction(1, 4), "a quarter": Fraction(1, 4),
         "one fifth": Fraction(1, 5), "a fifth": Fraction(1, 5), "one sixth": Fraction(1, 6), "a sixth": Fraction(1, 6),
         "one eighth": Fraction(1, 8), "an eighth": Fraction(1, 8), "one tenth": Fraction(1, 10), "a tenth": Fraction(1, 10)}
    if w in 表:
        return 表[w]
    try:
        return Fraction(w)
    except (ValueError, ZeroDivisionError):
        return None


def 產能缺口(q):
    """【不上線】外池兩臂 第一次撞到既有卡 讀英文三二-率和-反兩率（期望 拒；asdiv-0755 同型標答不是「需求−產能」）→ 兩種讀法＝爭議題，
    不掛進 _說法們54，留著程式碼等使用者裁定（白板\\待使用者解題.md）。
    手拆（工廠 NIM變形拒答 #49～51）：A bottling plant can fill 75 bottles per hour.｜If 300 bottles are required per hour,｜
    how many bottles stay unfilled each hour? → 每小時要 300、做得出 75 → 沒做到 300−75＝225。
    綁定：產能句（can V N X per T）、需求句（M X required／need V-ing／to be V-ed per T）同物同時段；問 un-V-ed each T；全題只有這兩個數。"""
    s = _句們50(q)
    t = " ".join(s)
    m1 = re.search(r"\bcan ([a-z]+) (\d+(?:\.\d+)?) ((?:[a-z]+ )?[a-z]+) (?:per|an|a|each|every) ([a-z]+)\b", t)
    if not m1:
        return None
    m2 = re.search(r"(?i)\bif (?:there are )?(\d+(?:\.\d+)?) ((?:[a-z]+ )??[a-z]+) (?:that )?(?:are required|are needed|need [a-z]+ing|to be [a-z]+|must be [a-z]+)(?: [a-z]+)? (?:per|an|a|each|every) ([a-z]+)\b", t)
    mq = re.search(r"(?i)\bhow many ([a-z]+) (?:are|stay|remain|will be|will stay|will remain|would be|go) (?:left )?un([a-z]+) (?:each|per|every|an|a) ([a-z]+)\?$", t)
    if not (m2 and mq):
        return None
    X1, X2, Xq = _單(m1.group(3).split()[-1]), _單(m2.group(2).split()[-1]), _單(mq.group(1))
    if not (X1 == X2 == Xq) or not (_單(m1.group(4)) == _單(m2.group(3)) == _單(mq.group(3))):
        return None
    幹 = m1.group(1).lower()
    if not (mq.group(2).lower().startswith(幹[:4]) or 幹.startswith(mq.group(2).lower()[:4])):
        return None
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", t)) != 2:
        return None
    v = Fraction(m2.group(1)) - Fraction(m1.group(2))
    if v <= 0:
        return None
    return _ok(v, [f"短句：每 {m1.group(4)} 做得出 {m1.group(2)} {X1}；要 {m2.group(1)} {X2}", f"所求：沒做到＝{m2.group(1)}−{m1.group(2)}＝{v}"])


def 時限剩餘(q):
    """手拆（工廠 NIM變形拒答 #24）：Every minute, Priya seals 4 envelopes.｜320 invitations in her stack｜truck arrives in 1 hour｜
    問 how many invitations will still be unsealed → 1 hour＝60 分，封 4×60＝240 → 320−240＝80。
    綁定：率句（Every T, P V-s N X）、總量句（There are M Y）、時限（in (exactly) K U）；問 un-V-ed（同一個動詞）；全題只有這三個數；換算查知識庫。"""
    s = _句們50(q)
    t = " ".join(s)
    m1 = re.search(r"\bEvery ([a-z]+), (?:[A-Z][a-z]+|he|she|they) ([a-z]+?)(?:e?s) (\d+(?:\.\d+)?) ([a-z]+)\.", t)
    m2 = re.search(r"\bThere are (\d+(?:\.\d+)?) ([a-z]+)(?: ([a-z]+))?\b", t)
    m3 = re.search(r"\bin (?:exactly |just )?(\d+(?:\.\d+)?) ([a-z]+)\b", t)
    mq = re.search(r"(?i)\bhow many ([a-z]+) will (?:still )?be un([a-z]+?)(?:e?d) when\b[^?]*\?$", t)
    if not (m1 and m2 and m3 and mq):
        return None
    if _單(mq.group(1)) not in (_單(m2.group(2)), _單(m2.group(3) or "")) or not mq.group(2).lower().startswith(m1.group(2).lower()[:4]):
        return None
    if len(re.findall(r"(?<![\w./])\d+(?:\.\d+)?(?![\w/])", t)) != 3:
        return None
    import 英文樣板_A1四十 as A40
    k = A40._比值(m3.group(2), m1.group(1))
    if k is None:
        return None
    做 = Fraction(m1.group(3)) * Fraction(m3.group(1)) * k
    v = Fraction(m2.group(1)) - 做
    if v < 0:
        return None
    return _ok(v, [f"短句：每 {m1.group(1)} {m1.group(3)}；時限 {m3.group(1)} {m3.group(2)}＝{Fraction(m3.group(1)) * k} {m1.group(1)}（知識庫 換算）",
                   f"短句：做完 {做}", f"所求：{m2.group(1)}−{做}＝{v}"])


_說法們54 = (("名詞化問句", 名詞化問句), ("屬性倍加", 屬性倍加), ("序數容器", 序數容器), ("問句改寫54", 問句改寫54), ("硬幣差額", 硬幣差額),
            ("量綱鏈54", 量綱鏈54), ("時限剩餘", 時限剩餘), ("複合名詞簡稱", 複合名詞簡稱),
            ("硬幣合計", 硬幣合計), ("時長剩餘", 時長剩餘), ("定速變化到時點", 定速變化到時點), ("分數容量箱數", 分數容量箱數))
觸發詞["硬幣合計"] = {"penny", "pennies", "nickel", "nickels", "dime", "dimes", "quarter", "quarters"}
觸發詞["時長剩餘"] = {"remained", "left", "remaining", "remain"}
觸發詞["定速變化到時點"] = {"weigh", "weighs"}
觸發詞["分數容量箱數"] = {"needed"}
for _名, _族 in (("硬幣合計", "合計句"), ("時長剩餘", "單帳鏈"), ("定速變化到時點", "率乘量"), ("分數容量箱數", "率乘量")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)
觸發詞["複合名詞簡稱"] = {"more", "fewer", "times", "number of"}
_說法族49["複合名詞簡稱"] = "關係網通用"
族來源.setdefault("關係網通用", {}).setdefault("說法", []).append("複合名詞簡稱")
觸發詞["產能缺口"] = {"can"}
觸發詞["時限剩餘"] = {"every"}
for _名, _族 in (("產能缺口", "率乘量"), ("時限剩餘", "率乘量")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)
觸發詞["量綱鏈54"] = {"per", "every", "each", "a day", "a week", "a month", "a year", "an hour", "a minute", "factor", "takes", "population"}
_說法族49["量綱鏈54"] = "率乘量"
族來源.setdefault("率乘量", {}).setdefault("說法", []).append("量綱鏈54")
觸發詞["問句改寫54"] = {"age"}
觸發詞["硬幣差額"] = {"penny", "pennies", "nickel", "nickels", "dime", "dimes", "quarter", "quarters"}
for _名, _族 in (("問句改寫54", "單帳鏈"), ("硬幣差額", "合計句")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)
觸發詞["名詞化問句"] = {"made", "make", "did", "created", "create", "produced", "completed", "finished"}
觸發詞["屬性倍加"] = {"tall"}
觸發詞["序數容器"] = {"second", "third"}
for _名, _族 in (("名詞化問句", "單帳鏈"), ("屬性倍加", "關係網通用"), ("序數容器", "關係網通用")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)


# ─────────────── A1 第五十五任【新增】：繼承缺口 401「都不對」（前面全部說法都拒時才試；掛進原族）───────────────
# 開關：環境變數 A1五十五=0；--不要A1四十七<說法名或族名>。
#   合計句·每件多類合計：into K X ＋ each X has N1 A Y and N2 B Y → K×ΣNi（問共用中心詞 Y）
#   合計句·價項合計：N X that cost P each／pay P for each of her N X／a P fee／N X for P each … → 問 spend in total → Σ
#   合計句·兩方帳差：問 how much more did A spend/earn than B → 各方 Σ(量×價) 相減（價、量可分句給）
#   率乘量·多組率乘時：N A V-ing R X/day and M B V-ing R2 X/day, all for D days → (N R＋M R2)×D
#   合計句·目標剩餘：required/needs to V T X ＋ 之後 V-ed N1 X、N2 X → 問 remaining → T−ΣNi
#   部分比例·清單百分比補集：picks a on D1, b on D2 … ＋ P% of the X are A and the rest are not → 問 non-A／A
#   合計句·倍量價合計：N A and K times more B ＋ earn P1 for each B and P2 for each A → Σ
#   關係網通用·序數鏈合計：The first X V N U；the second V twice as much；the third V M U more than the second → 問三個合計
#   合計句·起價加里程：fee of F ＋ N miles ＋ charge per mile is R → F＋N R
#   關係網通用·分類倍量合計：A bought N1 X and N2 Y；B bought K1 as many X as A, and K2 times the number of Y → 問 B in total
#   加權平均·目標平均：已考 a, b, c ＋ 想要平均 G（共 T 次）→ 最後一次 G T−Σ；或 averaging a over n games, goal averaging g over T games → (gT−an)/(T−n)
#   加權平均·序數平均：has N of them；The first K weigh W each；the third weighs …；the fourth weighs … → 問 average
#   合計句·單價加運費每件：Each X costs P and they buy N；It will cost S to ship all of them → 問 each X end up costing → (N P＋S)/N
def 全關55():
    return os.environ.get("A1五十五") == "0"


_N55 = r"\d+(?:\.\d+)?"
_交易擋55 = r"(?i)\b(?:gave|give|gives|given|lost|lose|loses|ate|eats|eat|broke|threw|stole|left|remain\w*|discount|off|tax|tip|change|saved?|refund\w*)\b|%"
_倍擋55 = r"(?i)\b(?:more|fewer|less|times|twice|half|double|triple|thrice)\b|\d/\d"


def _數位55(s):
    return [m for m in re.finditer(rf"(?<![\w./]){_N55}(?![\w/])", s)]


def 每件多類合計(q):
    """手拆（train-1979）：Val cuts a single watermelon into 40 slices｜each slice has 20 black seeds and 20 white seeds｜問 the total number of seeds in a watermelon
    → 每片 seed＝20＋20＝40 → 40 片×40＝1600。分歧：種子分兩色（black seed／white seed），問句問共用中心詞 seed，沒有族把「每件各色加總×件數」接起來。
    綁定：一句 each X has/contains N1 A Y and N2 B Y [and …]（各項共用中心詞 Y、修飾語互不相同）；件數 K 只能從 into K X／K X 來；
    全題的數＝K＋各 Ni；問句問 Y（how many Y／total number of Y）、不帶數字、不點修飾語；沒有交易、倍數詞。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if re.search(_交易擋55, 全 + " " + 問) or re.search(_倍擋55, 全 + " " + 問):
        return _拒("每件多類：有交易／倍數詞")
    m = re.search(r"(?i)\beach ([a-z]+) (?:has|have|had|contains|contained|holds|held|includes|included) (.+?)(?=[.;?]|$)", 全)
    if not m:
        return None
    X = _幹(m.group(1))
    項們 = [x.strip() for x in re.split(r",? and |, ", m.group(2)) if x.strip()]
    if len(項們) < 2:
        return _拒("每件多類：不到兩項")
    值們, 修們, 心們 = [], set(), set()
    for x in 項們:
        mm = re.fullmatch(rf"({_N55}) ([a-z]+) ([a-z]+)", x)
        if not mm:
            return _拒("每件多類：項不是 N 修飾 中心詞")
        值們.append(_F(mm.group(1)))
        修們.add(mm.group(2).lower())
        心們.add(_幹(mm.group(3)))
    if len(心們) != 1 or len(修們) != len(項們):
        return _拒("每件多類：中心詞不一或修飾重複")
    Y = next(iter(心們))
    剩 = 全[:m.start()] + 全[m.end():]
    件 = [k for k in re.finditer(rf"(?i)\b(?:into )?({_N55}) ([a-z]+)\b", 剩) if _幹(k.group(2)) == X]
    if len(件) != 1 or len(_數位55(剩)) != 1 or _數位55(問):
        return _拒("每件多類：件數不是恰一個")
    問詞 = set(_詞們(問))
    if Y not in 問詞 or 問詞 & 修們 or not re.search(r"(?i)\b(?:how many|total number of|number of)\b", 問):
        return _拒("每件多類：問句不是問中心詞總數")
    # 兩臂第一次：svamp-chal-530 問 in each basket（每件，不是總數）；讀英文七 每份列a 問 peaches and apples（陳述沒出現的物）
    if re.search(r"(?i)\b(?:each|per|every|one|single)\b", 問):
        return _拒("每件多類：問句問的是每一件")
    陳詞 = set(_詞們(全)) | {"how", "many", "what", "is", "are", "the", "total", "number", "of", "in", "on", "there", "a", "an", "all", "altogether",
                          "does", "do", "did", "have", "ha", "had", "they", "he", "she", "it", "were", "was", "whole", "entire", "together"}
    if 問詞 - 陳詞:
        return _拒("每件多類：問句有陳述沒出現的詞")
    K = _F(件[0].group(1))
    v = K * sum(值們)
    return _ok(v, [f"短句：每個 {X}：" + "＋".join(f"{a} {b}" for a, b in zip(值們, 項們)) + f"＝{sum(值們)} {Y}", f"短句：{X} {K} 個",
                   f"所求：{Y}＝{K}×{sum(值們)}＝{v}"])


# 價項：(量, 單價, 起點, 終點)。單價說法：for／at P each、that cost P each、pay P for each of her N X、a P X fee、a fee of P、a/an X for P
_價項RX55 = (
    (rf"(?i)\b({_N55}) ((?:[a-z]+ ){{0,3}}?[a-z]+) (?:that|which) costs? ({_N55}) each\b", 1, 3),
    (rf"(?i)\b({_N55}) ((?:[a-z]+ ){{0,3}}?[a-z]+) (?:for|at) ({_N55}) each\b", 1, 3),
    (rf"(?i)\bpays? ({_N55}) for each of (?:his|her|their|the|its) ({_N55}) ([a-z]+)\b", 2, 1),
    (rf"(?i)\b(?:a|an|one) ({_N55}) (?:[a-z]+ )?fee\b", None, 1),
    (rf"(?i)\b(?:a|an|one) (?:[a-z]+ )?fee of ({_N55})\b", None, 1),
    (rf"(?i)\b(?:a|an|one) ((?:[a-z]+ ){{0,2}}[a-z]+) for ({_N55})\b(?! each)", None, 2),
)


def _價項們55(s):
    """s 裡的價項 → [(量, 價, 起, 終)]；重疊的只取先找到的（RX 順序＝優先）。"""
    out = []
    for rx, 量位, 價位 in _價項RX55:
        for m in re.finditer(rx, s):
            if any(not (m.end() <= a[3] or m.start() >= a[2]) for a in out):
                continue
            量 = _F(m.group(量位)) if 量位 else Fraction(1)
            out.append((量, _F(m.group(價位)), m.start(), m.end()))
    return out


def 價項合計(q):
    """手拆（train-1364）：Gina … taking 14 credits that cost 450 each｜pay 120 for each of her 5 textbooks｜plus a 200 facilities fee｜問 spend in total
    → 14×450＋5×120＋200＝7100。分歧：that cost P each／pay P for each of her N X／a P fee 三種說法讀不出價項（換成 for P each 就會）。
    綁定：問句 how much … spend／pay／cost … in total（或 total cost）；全題每個數都剛好落在一個價項裡；沒有交易擋詞、倍數詞、more than。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    if not re.search(r"(?i)\bhow much\b.*\b(?:spend|spent|pay|paid|cost)\b.*\b(?:in total|altogether|in all)\b|\btotal cost\b", 問) or re.search(r"(?i)\bmore\b|\beach\b|\bper\b", 問):
        return None
    全 = " ".join(陳)
    if re.search(_交易擋55, 全) or re.search(_倍擋55, 全) or _數位55(問):
        return _拒("價項合計：有擋詞")
    項 = _價項們55(全)
    數 = _數位55(全)
    if len(項) < 2 or any(not any(a[2] <= m.start() < a[3] for a in 項) for m in 數):
        return _拒("價項合計：有數字沒落在價項")
    if sum(1 for a in 項 for m in 數 if a[2] <= m.start() < a[3]) != len(數):
        return _拒("價項合計：價項數字對不上")
    # 兩臂第一次：NIM 找零-2（How much did the notebooks cost in total? 只問其中一項）→ 問句點名某一項的物就不收
    物詞 = set()
    for a in 項:
        物詞 |= set(_詞們(全[a[2]:a[3]])) - {"for", "at", "each", "that", "which", "cost", "pay", "a", "an", "one", "of", "his", "her",
                                          "their", "the", "its", "fee"}
    if set(_詞們(問)) & 物詞:
        return _拒("價項合計：問句只點了某一項")
    v = sum(a[0] * a[1] for a in 項)
    return _ok(v, [f"短句：價項 {a[0]}×{a[1]}" for a in 項] + [f"所求：合計＝{v}"])


def _方名55(s):
    s = re.sub(r"(?i)^(?:the|a|an)\s+", "", s.strip())
    return s.lower()


def 兩方帳差(q):
    """手拆（train-1703）：Coach A bought 10 basketballs for 29 each｜while coach B bought 14 baseballs for 2.50 each and a baseball bat for 18｜問 how much more did coach A spend than coach B
    → A＝290；B＝35＋18＝53 → 237。手拆（train-2429）：Bea sells … at 25 cents while Dawn sells hers at 28 cents｜If Bea sold 10 glasses and Dawn sold 8 glasses｜問 how much more money did Bea earn than Dawn
    → Bea＝10×25＝250；Dawn＝8×28＝224 → 26。分歧：兩方各自的價量帳沒有族分開記。
    綁定：問句 how much more (money) did A spend/earn/pay/make than B（A、B 都在陳述出現）；子句（句號／while／whereas／, and／and 名字）點名一方就歸那方，沒點名就跟前一個；
    每方：價項 Σ(量×價)，或「只有一個單價（at P (cents)）＋只有一個量（sold／bought N X）」→ 量×價；每個數都要用到；有交易擋詞、倍數詞 → 拒。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    m = re.search(r"(?i)\bhow much more (?:money )?(?:\(in [a-z]+\) )?(?:did|does|will|would) (.+?) (?:spend|earn|pay|make|get|have to pay)\b(?: [a-z ]+?)? than (.+?)[?.]?$", 問)
    if not m:
        return None
    A, B = _方名55(m.group(1)), _方名55(m.group(2))
    if A == B or not A or not B:
        return None
    全 = " ".join(陳)
    if re.search(_交易擋55, 全) or re.search(_倍擋55, 全):
        return _拒("兩方帳差：有擋詞")
    子句們 = [x.strip() for x in re.split(r"(?i)[.;]\s+|,?\s+while\s+|,?\s+whereas\s+|,\s+(?:and\s+)?|\s+and\s+(?=(?:the\s+)?[A-Z]|coach\b)", 全) if x.strip()]
    帳 = {A: [], B: []}
    單價 = {A: [], B: []}
    單量 = {A: [], B: []}
    現 = None
    for c in 子句們:
        cl = c.lower()
        有A = re.search(rf"\b{re.escape(A)}\b", cl) is not None
        有B = re.search(rf"\b{re.escape(B)}\b", cl) is not None
        數 = _數位55(c)
        if 有A and 有B:
            if 數:
                return _拒("兩方帳差：一子句點名兩方又有數")
            continue
        if 有A:
            現 = A
        elif 有B:
            現 = B
        if not 數:
            continue
        if 現 is None:
            return _拒("兩方帳差：數字前沒有點名")
        項 = _價項們55(c)
        用 = 0
        for a in 項:
            帳[現].append((a[0], a[1]))
            用 += sum(1 for x in 數 if a[2] <= x.start() < a[3])
        剩數 = [x for x in 數 if not any(a[2] <= x.start() < a[3] for a in 項)]
        for x in 剩數:
            前 = c[:x.start()].lower()
            後 = c[x.end():].lower()
            if re.search(r"\b(?:at|for|costs?|charges?)\s*$", 前) and re.match(r"\s*(?:cents?|dollars?)?\s*(?:a|per|each|$|[,.])", 後 + " "):
                單價[現].append(_F(x.group(0)))
            elif re.search(r"\b(?:sold|sells|sell|bought|buys|buy|made|makes)\s*$", 前):
                單量[現].append(_F(x.group(0)))
            else:
                return _拒("兩方帳差：有數讀不出是價還是量")
    值 = {}
    for k in (A, B):
        if len(單價[k]) > 1 or len(單量[k]) > 1 or (len(單價[k]) != len(單量[k])):
            return _拒("兩方帳差：單價／量配不起來")
        v = sum(a * b for a, b in 帳[k]) + (單價[k][0] * 單量[k][0] if 單價[k] else 0)
        if not 帳[k] and not 單價[k]:
            return _拒("兩方帳差：某方沒帳")
        值[k] = v
    if re.search(r"(?i)\bcents?\b", t) and re.search(r"\$|\bdollars?\b", q):
        return _拒("兩方帳差：cents 和 dollars 混用")
    d = 值[A] - 值[B]
    if d <= 0:
        return _拒("兩方帳差：差為負")
    return _ok(d, [f"短句：{A} 帳＝{值[A]}", f"短句：{B} 帳＝{值[B]}", f"所求：{值[A]}−{值[B]}＝{d}"])


_時段55 = {"day": "day", "days": "day", "hour": "hour", "hours": "hour", "week": "week", "weeks": "week", "minute": "minute", "minutes": "minute"}


def 多組率乘時(q):
    """手拆（train-900）：2 busy squirrels have been stockpiling 30 nuts/day｜one sleepy squirrel has been stockpiling 20 nuts/day｜all for 40 days｜問 how many nuts
    → 每天 2×30＋1×20＝80 → ×40＝3200。分歧：「N 個主體 各 R X/天」兩組合併，再乘共用天數，沒有族讀 N A V-ing R X/day。
    綁定：每組＝(N|one|a) [形容詞] A (have/has been) V-ing R X(/day｜per day｜a day｜each day)；兩組以上，X 相同、時間單位相同；
    共用時長 (all) for D 同單位；全題的數＝各組 N、R、D；問句 how many X、不帶數字；沒有交易、倍數詞。"""
    t = 正48(q)
    t = re.sub(r"(?i)\b(?:one|a|an) (?=(?:[a-z]+ )?[a-z]+ (?:has|have|is|are|was|were) )", "1 ", t)
    p = _問48(t)
    if not p:
        m0 = re.fullmatch(r"(?i)if (.+?), ((?:how|what)\b.+)", t.strip())
        p = ([m0.group(1)], m0.group(2)) if m0 else None
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if re.search(_交易擋55, 全 + " " + 問) or re.search(_倍擋55, 全 + " " + 問) or _數位55(問):
        return _拒("多組率：有擋詞")
    組RX = rf"(?i)\b({_N55}) ((?:[a-z]+ )?[a-z]+) (?:(?:have|has) been |(?:is|are|was|were) )?([a-z]+ing|[a-z]+s|[a-z]+ed) ({_N55}) ([a-z]+)(?:/| per | a | an | each )(day|hour|week|minute)\b"
    組 = list(re.finditer(組RX, 全))
    if len(組) < 2:
        return None
    物 = {_幹(g.group(5)) for g in 組}
    段 = {g.group(6).lower() for g in 組}
    if len(物) != 1 or len(段) != 1:
        return _拒("多組率：物或時間單位不一")
    X, U = next(iter(物)), next(iter(段))
    mD = list(re.finditer(rf"(?i)\b(?:all |both )?for ({_N55}) ([a-z]+)\b", 全))
    if len(mD) != 1 or _時段55.get(mD[0].group(2).lower()) != U:
        return _拒("多組率：共用時長不是恰一個或單位不同")
    用 = {g.start(1) for g in 組} | {g.start(4) for g in 組} | {mD[0].start(1)}
    if {m.start() for m in _數位55(全)} != 用:
        return _拒("多組率：有數沒用到")
    if X not in set(_詞們(問)) or not re.search(r"(?i)\bhow many\b", 問):
        return _拒("多組率：問句不是問 X")
    D = _F(mD[0].group(1))
    率 = sum(_F(g.group(1)) * _F(g.group(4)) for g in 組)
    v = 率 * D
    return _ok(v, [f"短句：{g.group(1)} {g.group(2)} 各 {g.group(4)} {X}/{U}" for g in 組] + [f"每{U}合計＝{率}", f"所求：{率}×{D}＝{v}"])


def 目標剩餘(q):
    """手拆（train-2731）：Jeff's coach required him to swim 98 laps over the weekend｜On Saturday, Jeff swam 27 laps｜On Sunday morning, he swam 15 laps, took a break, then resumed …｜
    問 how many laps did Jeff have remaining when he took the break → 98−27−15＝56。分歧：目標句（required … to V T X）沒有族當成起點，後面的完成量沒扣。
    綁定：目標句 required/needs/has to/wants to/plans to V T X（第一個數）；之後每個數後面都直接接同一個物 X（單複數不計）；
    問句 how many X … remaining／left／still need（不帶數）；之後還有沒數字的活動（resumed／then／continued）→ 問句要有 when／before；沒有倍數、交易詞。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if not re.search(r"(?i)\bhow many ([a-z]+)\b.*\b(?:remaining|left|remain|still need|still have to)\b", 問) or _數位55(問):
        return None
    if re.search(_倍擋55, 全) or re.search(r"(?i)\b(?:gave|give|lost|ate|sold|broke|bought|more|fewer|less|each|per|every)\b|%", 全):
        return _拒("目標剩餘：有擋詞")
    mt = re.search(rf"(?i)\b(?:required|requires|require|needs?|needed|has to|had to|have to|wants? to|wanted to|plans? to|planned to|aims? to|goal (?:is|was) to)\b(?: (?:him|her|them|us|me))?(?: to)? ([a-z]+) ({_N55}) ([a-z]+)\b", 全)
    if not mt:
        return _拒("目標剩餘：讀不出目標句")
    X = _幹(mt.group(3))
    數 = _數位55(全)
    if not 數 or 數[0].start() != mt.start(2):
        return _拒("目標剩餘：目標不是第一個數")
    完 = []
    for m in 數[1:]:
        後 = re.match(r"\s+([a-z]+)", 全[m.end():])
        if not 後 or _幹(後.group(1)) != X:
            return _拒("目標剩餘：完成量後面不是同一物")
        完.append(_F(m.group(0)))
    if not 完:
        return _拒("目標剩餘：沒有完成量")
    qX = re.search(r"(?i)\bhow many ([a-z]+)\b", 問).group(1)
    if _幹(qX) != X:
        return _拒("目標剩餘：問的物不同")
    if re.search(r"(?i)\b(?:resumed|continued|then|later|afterwards?)\b", 全[數[-1].end():]) and not re.search(r"(?i)\b(?:when|before)\b", 問):
        return _拒("目標剩餘：之後還有沒給量的活動")
    T = _F(mt.group(2))
    v = T - sum(完)
    if v < 0:
        return _拒("目標剩餘：剩為負")
    return _ok(v, [f"短句：目標 {T} {X}", "完成：" + "＋".join(map(str, 完)), f"所求：剩＝{T}−{sum(完)}＝{v}"])


_週日55 = r"(?:Sunday|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|January|February|March|April|May|June|July|August|September|October|November|December)"


def 清單百分比補集(q):
    """手拆（train-1818）：Joel picks 7 on Sunday, 12 on Monday, … and 12 on Saturday｜20% of the peppers are hot and the rest are not｜問 how many non-hot peppers did he pick
    → 合計 80；非 hot＝80×80%＝64。分歧：逐日清單沒合計，「P% are A, the rest are not」補集沒接。
    綁定：一句（或連續）N on 星期／月份 列 ≥2 項；一句 P% of the X are A (and the rest are not／the rest are B)；問 how many non-A X／X are not A（→補集）或 how many A X（→P%）；
    全題其他數都不准有；答非整數 → 拒。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    列 = list(re.finditer(rf"\b({_N55}) (?:[a-z]+ )?on {_週日55}\b", 全))
    mp = re.search(rf"(?i)\b({_N55})% of (?:the |his |her |their |all )?([a-z]+) (?:are|were|is) ([a-z\-]+)\b(?:,? and the rest (?:are|were) (?:not|([a-z\-]+)))?", 全)
    if len(列) < 2 or not mp:
        return None
    if re.search(_倍擋55, 全 + " " + 問) or re.search(r"(?i)\b(?:gave|give|lost|ate|sold|broke|threw|left)\b", 全):
        return _拒("清單百分比：有擋詞")
    用 = {m.start(1) for m in 列} | {mp.start(1)}
    if {m.start() for m in _數位55(全)} != 用 or _數位55(問):
        return _拒("清單百分比：有數沒用到")
    X, A, B = _幹(mp.group(2)), mp.group(3).lower(), (mp.group(4) or "").lower()
    ql = 問.lower()
    if X not in set(_詞們(問)):
        return _拒("清單百分比：問的物不同")
    總 = sum(_F(m.group(1)) for m in 列)
    P = _F(mp.group(1)) / 100
    if re.search(rf"\bnon-?{re.escape(A)}\b|\bnot {re.escape(A)}\b" + (rf"|\b{re.escape(B)}\b" if B else ""), ql):
        v = 總 * (1 - P)
    elif re.search(rf"\b{re.escape(A)}\b", ql) and not re.search(r"\bnot\b|\bnon", ql):
        v = 總 * P
    else:
        return _拒("清單百分比：問句不是問 A／非 A")
    if v.denominator != 1:
        return _拒("清單百分比：答非整數")
    return _ok(v, [f"短句：清單合計＝{'＋'.join(m.group(1) for m in 列)}＝{總}", f"短句：{mp.group(1)}% {X} 是 {A}", f"所求＝{v}"])


def 倍量價合計(q):
    """手拆（train-5477）：She has 20 cows and 4 times more pigs｜earn 400 for each pig and 800 for each cow｜問 how much money would she earn if she would sell all the animals
    → pig＝4×20＝80（K times more＝K 倍，使用者 12-04 01:18）；80×400＋20×800＝48000。分歧：「N A and K times more B」＋「P for each B」價量沒接。
    綁定：一句 N A and K times more／K times as many B；一句 P1 for each B and P2 for each A（兩物都要有價）；全題只有這 4 個數；問句 how much money … earn／make／get … all；沒有交易擋詞。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    m1 = re.search(rf"(?i)\b({_N55}) ([a-z]+) and ({_N55}|twice|three) times (?:more|as many) ([a-z]+)\b", 全)
    if not m1:
        return None
    if not re.search(r"(?i)\bhow much (?:money )?\b.*\b(?:earn|make|get|receive)\b.*\ball\b", 問) or _數位55(問):
        return _拒("倍量價：問句不是賣全部的錢")
    if re.search(r"(?i)\b(?:gave|give|lost|ate|broke|died|left|remain\w*|discount|tax|fewer|less|half)\b|%", 全):
        return _拒("倍量價：有擋詞")
    A, B = _幹(m1.group(2)), _幹(m1.group(4))
    價 = {}
    for m in re.finditer(rf"(?i)\b({_N55}) (?:for|per) (?:each|every|a|an|one) ([a-z]+)\b", 全):
        價[_幹(m.group(2))] = (_F(m.group(1)), m.start(1))
    if set(價) != {A, B}:
        return _拒("倍量價：價對不上兩物")
    用 = {m1.start(1), m1.start(3), 價[A][1], 價[B][1]}
    if {m.start() for m in _數位55(全)} != 用:
        return _拒("倍量價：有數沒用到")
    N = _F(m1.group(1))
    K = {"twice": Fraction(2), "three": Fraction(3)}.get(m1.group(3).lower()) or _F(m1.group(3))
    v = N * 價[A][0] + K * N * 價[B][0]
    return _ok(v, [f"短句：{A} {N}；{B}＝{K}×{N}＝{K * N}", f"價：{A} {價[A][0]}、{B} {價[B][0]}", f"所求＝{v}"])


_序55 = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5}
_倍字55 = {"twice": Fraction(2), "half": Fraction(1, 2), "thrice": Fraction(3), "double": Fraction(2), "triple": Fraction(3)}


def 序數鏈合計(q):
    """手拆（train-797）：Hannah has 3 dogs｜The first dog eats 1.5 cups of dog food a day｜The second dog eats twice as much｜while the third dog eats 2.5 cups more than the second dog｜
    問 how many cups … in a day for her 3 dogs → 1.5＋3＋5.5＝10。分歧：序數主詞（the first／second／third X）各自一筆量，後面的用前面的倍／多少，沒有族串起來。
    綁定：the first X V N U；其餘 the k-th X V (twice|half|K times) as much [as the j-th]（沒說就是前一個）／M U more/less than the j-th X；
    序數從 first 連續到 n，問句要合計（for her n X／in total／altogether／all n）且 n 一致；問句的 U 要等於量的單位；其他數都不准有。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if not re.search(r"(?i)\bthe first ([a-z]+)\b", 全):
        return None
    子 = [x.strip() for x in re.split(r"(?i)[.;]\s+|,?\s+while\s+|,?\s+whereas\s+|,\s+and\s+|,\s+", 全) if x.strip()]
    值, 用, X, U = {}, set(), None, None
    for c in 子:
        m = re.match(r"(?i)(?:and )?the (first|second|third|fourth|fifth) ([a-z]+)\b(.*)$", c)
        if not m:
            continue
        k = _序55[m.group(1).lower()]
        if X is None:
            X = _幹(m.group(2))
        elif _幹(m.group(2)) not in (X, "one"):
            return _拒("序數鏈：主詞不一")
        尾 = m.group(3)
        off = 全.find(c) + m.start(3)
        if k == 1:
            mm = re.search(rf"\b({_N55}) ([a-z]+)\b", 尾)
            if not mm or re.search(_倍擋55, 尾):
                return _拒("序數鏈：第一個不是直接量")
            值[1] = _F(mm.group(1))
            U = _幹(mm.group(2))
            用.add(off + mm.start(1))
            continue
        ref = re.search(r"(?i)\bthe (first|second|third|fourth) (?:[a-z]+|one)\b", 尾)
        j = _序55[ref.group(1).lower()] if ref else k - 1
        if j not in 值:
            return _拒("序數鏈：參照的還沒算")
        mk = re.search(rf"(?i)\b(twice|half|thrice|({_N55}) times) as (?:much|many)\b", 尾)
        md = re.search(rf"(?i)\b({_N55}) ([a-z]+ )?(more|less|fewer)\b", 尾)
        if mk and not md:
            K = _倍字55.get(mk.group(1).lower()) or _F(mk.group(2))
            if mk.group(2):
                用.add(off + mk.start(2))
            值[k] = K * 值[j]
        elif md and not mk:
            if md.group(2) and _幹(md.group(2).strip()) != U:
                return _拒("序數鏈：差的單位不同")
            d = _F(md.group(1))
            用.add(off + md.start(1))
            值[k] = 值[j] + d if md.group(3).lower() == "more" else 值[j] - d
        else:
            return _拒("序數鏈：關係讀不出")
    n = len(值)
    if n < 2 or sorted(值) != list(range(1, n + 1)):
        return _拒("序數鏈：序數不連續")
    其他 = [m for m in _數位55(全) if m.start() not in 用]
    宣 = re.search(rf"(?i)\b(?:has|have|owns?) ({_N55}) ([a-z]+)\b", 全)
    if 宣 and _幹(宣.group(2)) == X and _F(宣.group(1)) == n:
        其他 = [m for m in 其他 if m.start() != 宣.start(1)]
    if 其他:
        return _拒("序數鏈：有數沒用到")
    ql = 問.lower()
    qn = [_F(x.group(0)) for x in _數位55(問)]
    if not (re.search(r"\b(?:in total|altogether|combined|in all|all|together|for (?:her|his|their|the|all) )", ql) and U and U in set(_詞們(問))):
        return _拒("序數鏈：問句不是合計同單位")
    if qn and qn != [n]:
        return _拒("序數鏈：問句個數不符")
    if re.search(r"\b(?:first|second|third|fourth|fifth)\b", ql):
        return _拒("序數鏈：問句點了某一個")
    v = sum(值.values())
    return _ok(v, [f"短句：第{k}個 {X}＝{值[k]} {U}" for k in sorted(值)] + [f"所求：合計＝{v}"])


def 起價加里程(q):
    """手拆（train-3168）：pay a ride fee of 2｜rode … 4 miles｜the taxi charge per mile is 2.5｜問 how much … pay in total for her ride → 2＋4×2.5＝12。
    分歧：起價（fee）＋每里程價×里程 沒有族接。綁定：恰一個 fee（fee of F／F fee／base fare of F）、恰一個里程 N mile(s)/km、恰一個 per mile 價；全題只有這 3 個數；問句 how much … pay／cost … (total)。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    mf = re.search(rf"(?i)\b(?:fee|fare|charge) of ({_N55})\b|\b({_N55}) (?:[a-z]+ )?(?:fee|fare)\b", 全)
    單 = r"(miles?|kilometers?|km|blocks?)"
    mr = re.search(rf"(?i)\b(?:charge|cost|rate|price|fare) per (mile|kilometer|km|block) is ({_N55})\b|\b({_N55}) (?:per|a|for each|every) (mile|kilometer|km|block)\b", 全)
    if not mf or not mr:
        return None
    if not re.search(r"(?i)\bhow much\b.*\b(?:pay|paid|cost|charged?)\b", 問) or _數位55(問):
        return _拒("起價里程：問句不是付多少")
    if re.search(_倍擋55, 全) or re.search(r"(?i)\b(?:discount|tip|tax|change|round trip|back|each way|both ways|return)\b|%", 全 + " " + 問):
        return _拒("起價里程：有擋詞")
    rU = _幹(mr.group(1) or mr.group(4))
    mN = [m for m in re.finditer(rf"(?i)\b({_N55}) {單}\b", 全) if _幹(m.group(2)) == rU and not (mr.start() <= m.start() < mr.end())]
    if len(mN) != 1:
        return _拒("起價里程：里程不是恰一個")
    F = _F(mf.group(1) or mf.group(2))
    R = _F(mr.group(2) or mr.group(3))
    N = _F(mN[0].group(1))
    用 = {(mf.start(1) if mf.group(1) else mf.start(2)), (mr.start(2) if mr.group(2) else mr.start(3)), mN[0].start(1)}
    if {m.start() for m in _數位55(全)} != 用:
        return _拒("起價里程：有數沒用到")
    v = F + N * R
    return _ok(v, [f"短句：起價 {F}", f"短句：{N} {rU}，每 {rU} {R}", f"所求：{F}＋{N}×{R}＝{v}"])


def _倍量55(s):
    """'1/3 as many'／'2 times the number of'／'twice as many'／'half as many' → Fraction；沒有 → None。"""
    m = re.search(rf"(?i)\b({_N55}(?:/\d+)?|twice|half|thrice) (?:times )?(?:as many|the number of|as much)\b", s)
    if not m:
        return None
    w = m.group(1).lower()
    return _倍字55.get(w) or Fraction(w)


def 分類倍量合計(q):
    """手拆（train-857）：Sarah bought 6 paperback books and 4 hardback books｜Her brother bought 1/3 as many paperback books as Sarah bought, and 2 times the number of hardback books that she bought｜
    問 how many books did her brother buy in total → 2＋8＝10。分歧：B 對 A 的兩類各給一個倍數，沒有族逐類套倍數再合計。
    綁定：A 句 V N1 m1 H and N2 m2 H（共用中心詞 H、修飾 m1≠m2）；B 句（另一主詞）對每個修飾各一個倍數（K as many／K times the number of）；
    全題只有 N1、N2、K1、K2；問句 how many H did B V in total／altogether；各類結果要是整數。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    if len(陳) != 2 or not re.search(r"(?i)\b(?:in total|altogether|in all|combined)\b", 問):
        return None
    ma = re.search(rf"(?i)^(.+?) (bought|has|had|owns|collected|picked|read|made|sold) ({_N55}) ([a-z\-]+) ([a-z]+) and ({_N55}) ([a-z\-]+) ([a-z]+)\.?$", 陳[0].strip())
    if not ma or _幹(ma.group(5)) != _幹(ma.group(8)) or ma.group(4).lower() == ma.group(7).lower():
        return None
    H = _幹(ma.group(5))
    m1, m2 = ma.group(4).lower(), ma.group(7).lower()
    b = 陳[1]
    if re.search(r"(?i)\b(?:more|fewer|less|gave|lost|sold|ate)\b|%", b + " " + 問):
        return _拒("分類倍量：有擋詞")
    部 = re.split(r"(?i),? and (?=(?:\d|twice|half|thrice)[^,]*?(?:as many|the number of))", b)
    if len(部) != 2:
        return _拒("分類倍量：B 句分不成兩類")
    K = {}
    for 段 in 部:
        k = _倍量55(段)
        詞 = set(w.lower() for w in re.findall(r"[a-zA-Z\-]+", 段))
        類 = [m for m in (m1, m2) if m in 詞]
        if k is None or len(類) != 1:
            return _拒("分類倍量：某類倍數讀不出")
        K[類[0]] = k
    if set(K) != {m1, m2}:
        return _拒("分類倍量：兩類沒都給倍數")
    if len(_數位55(b)) + len(re.findall(r"\d+/\d+", b)) + len(re.findall(r"(?i)\b(?:twice|half|thrice)\b", b)) != 2 or _數位55(問):
        return _拒("分類倍量：B 句數字不合")
    if H not in set(_詞們(問)):
        return _拒("分類倍量：問的物不同")
    v1, v2 = K[m1] * _F(ma.group(3)), K[m2] * _F(ma.group(6))
    if v1.denominator != 1 or v2.denominator != 1:
        return _拒("分類倍量：類量非整數")
    v = v1 + v2
    return _ok(v, [f"短句：{m1} {H}＝{K[m1]}×{ma.group(3)}＝{v1}", f"短句：{m2} {H}＝{K[m2]}×{ma.group(6)}＝{v2}", f"所求：{v}"])


def 目標平均(q):
    """手拆（train-3293）：graded on 4 tests｜got an 80, a 75 and a 90 on his first 3 tests｜wants an 85 average｜問 grade he needs on his last test → 85×4−245＝95。
    手拆（train-1225）：averaging 26 points per game｜played 15 games｜goal of averaging 30 points per game for the entire 20 game season｜問 how many points per game he needs to average → (30×20−26×15)/5＝42。
    分歧：「平均×次數＝總和」反推缺的那次／剩下場次，沒有族。
    說法一：N tests（總次數）＋ got a, b, c on (his) first k tests（k＝N−1）＋ wants a/an G average → 問 last／final test。graded out of M 的 M 不算。
    說法二：averaging a U per X ＋ played n Xs ＋ goal of averaging g U per X for the (entire) T X season → 問 average per X (to reach)。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    if re.search(r"(?i)\b(?:gave|lost|bought|sold|times|twice|half)\b|%|\d/\d", 全 + " " + 問) or _數位55(問):
        return _拒("目標平均：有擋詞")
    全2 = re.sub(rf"(?i)\b(?:graded |scored )?out of ({_N55})\b", "", 全)
    # 說法一
    mN = re.search(rf"(?i)\b({_N55}) (tests|exams|quizzes|games|rounds|assignments)\b", 全2)
    mg = re.search(rf"(?i)\b(?:got|scored|earned|received|had) ((?:an? )?{_N55}(?:,? (?:and )?(?:an? )?{_N55})+) (?:on|in) (?:his|her|their|the) first ({_N55}) ([a-z]+)\b", 全2)
    mG = re.search(rf"(?i)\b(?:wants?|needs?|hopes?|wishes|would like) (?:to (?:have|get|end with|average) )?(?:an? )?({_N55}) average\b", 全2)
    if mN and mg and mG and re.search(r"(?i)\b(?:last|final|remaining|fourth|fifth|next)\b", 問):
        分 = [_F(x) for x in re.findall(_N55, mg.group(1))]
        N, k = _F(mN.group(1)), _F(mg.group(2))
        if len(分) != k or k != N - 1 or _幹(mg.group(3)) != _幹(mN.group(2)):
            return _拒("目標平均：次數對不上")
        用 = {mN.start(1), mG.start(1), mg.start(2)} | {mg.start(1) + x.start() for x in re.finditer(_N55, mg.group(1))}
        if {m.start() for m in _數位55(全2)} != 用:
            return _拒("目標平均：有數沒用到")
        G = _F(mG.group(1))
        v = G * N - sum(分)
        if v < 0:
            return _拒("目標平均：答為負")
        return _ok(v, [f"短句：目標平均 {G}×{N}＝{G * N}", f"已得：{'＋'.join(map(str, 分))}＝{sum(分)}", f"所求：{G * N}−{sum(分)}＝{v}"])
    # 說法二
    ma = re.search(rf"(?i)\b(?:currently |now )?averag(?:ing|es) ({_N55}) ([a-z]+) (?:per|a|each) ([a-z]+)\b", 全2)
    mn = re.search(rf"(?i)\b(?:played|completed|finished|had) ({_N55}) ([a-z]+)\b", 全2)
    mg2 = re.search(rf"(?i)\bgoal of averaging ({_N55}) ([a-z]+) (?:per|a|each) ([a-z]+) for the (?:entire |whole |full )?({_N55})[- ]([a-z]+) ([a-z]+)\b", 全2)
    if ma and mn and mg2 and re.search(r"(?i)\baverage\b", 問) and re.search(r"(?i)\b(?:per|a|each)\b", 問):
        X = _幹(ma.group(3))
        if not (_幹(mn.group(2)) == X == _幹(mg2.group(3)) == _幹(mg2.group(5)) and _幹(ma.group(2)) == _幹(mg2.group(2))):
            return _拒("目標平均：單位對不上")
        if {m.start() for m in _數位55(全2)} != {ma.start(1), mn.start(1), mg2.start(1), mg2.start(4)}:
            return _拒("目標平均：有數沒用到")
        a, n, g, T = _F(ma.group(1)), _F(mn.group(1)), _F(mg2.group(1)), _F(mg2.group(4))
        if T <= n:
            return _拒("目標平均：剩場次 ≤0")
        v = (g * T - a * n) / (T - n)
        return _ok(v, [f"短句：已 {n} {X}×{a}＝{a * n}", f"目標 {T} {X}×{g}＝{g * T}", f"所求：({g * T}−{a * n})÷{T - n}＝{v}"])
    return None


def 序數平均(q):
    """手拆（train-2135）：She has 4 of them｜The first 2 weigh 12 pounds each｜The third weighs 14.7 pounds and the fourth weighs 9.3 pounds｜問 their average weight
    → (12×2＋14.7＋9.3)÷4＝12。分歧：the first K … each／the third／the fourth 逐個給量，沒有族收成清單再平均。
    綁定：N of them／N X（總個數）；the first K V W U each；the k-th V W U（序數接續到 N）；問句 average；全題只有這些數；單位一致。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    if not re.search(r"(?i)\baverage\b", 問) or _數位55(問):
        return None
    全 = " ".join(陳)
    mN = re.search(rf"(?i)\b(?:has|have|had|owns?) ({_N55}) (?:of them|[a-z]+)\b", 全)
    m1 = re.search(rf"(?i)\bthe first ({_N55}) (?:[a-z]+ )?(?:weighs?|measures?|costs?|is|are|scored?) ({_N55}) ([a-z]+) each\b", 全)
    if not mN or not m1:
        return None
    if re.search(_倍擋55, 全) or re.search(r"(?i)\b(?:gave|lost|ate|sold|more|less)\b|%", 全):
        return _拒("序數平均：有擋詞")
    N, K, w, U = _F(mN.group(1)), _F(m1.group(1)), _F(m1.group(2)), _幹(m1.group(3))
    值 = [w] * int(K)
    用 = {mN.start(1), m1.start(1), m1.start(2)}
    下 = int(K) + 1
    for m in re.finditer(rf"(?i)\bthe (first|second|third|fourth|fifth|sixth) (?:[a-z]+ )?(?:weighs|measures|costs|is|scored|scores) ({_N55}) ([a-z]+)\b", 全):
        k = _序55.get(m.group(1).lower(), {"sixth": 6}.get(m.group(1).lower()))
        if k != 下 or _幹(m.group(3)) != U:
            return _拒("序數平均：序數不接續或單位不同")
        值.append(_F(m.group(2)))
        用.add(m.start(2))
        下 += 1
    if len(值) != N or {m.start() for m in _數位55(全)} != 用:
        return _拒("序數平均：個數或數字對不上")
    v = sum(值) / N
    return _ok(v, [f"短句：{'、'.join(map(str, 值))} {U}", f"所求：{sum(值)}÷{N}＝{v}"])


def 單價加運費每件(q):
    """手拆（train-2420）：Each pineapple costs 1.25 and they buy 12（a dozen）｜It will cost 21.00 to ship all of them｜問 how much will each pineapple end up costing them
    → (12×1.25＋21)÷12＝3。分歧：運費攤到每件，沒有族。
    綁定：Each X costs P (and) … buy N；It will cost S to ship／deliver all of them（或 shipping costs S）；全題只有 P、N、S；問句 each X end up costing／cost per X in total。"""
    t = 正48(q)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    mp = re.search(rf"(?i)\beach ([a-z]+) costs? ({_N55})\b", 全)
    mn = re.search(rf"(?i)\b(?:buy|buys|bought|order|ordered|orders) ({_N55})\b(?: ([a-z]+))?", 全)
    ms = re.search(rf"(?i)\b(?:it )?(?:will |would )?costs? ({_N55}) to (?:ship|deliver|mail|send) (?:all of them|them all|all|them)\b|\b(?:shipping|delivery) (?:costs?|is|was) ({_N55})\b", 全)
    if not (mp and mn and ms):
        return None
    X = _幹(mp.group(1))
    if not re.search(rf"(?i)\beach {re.escape(mp.group(1))}\b.*\b(?:end up costing|cost in total|really cost|cost in all)\b", 問) or _數位55(問):
        return _拒("運費攤：問句不是每件總成本")
    if mn.group(2) and _幹(mn.group(2)) not in (X, "more"):
        return _拒("運費攤：買的物不同")
    if re.search(_倍擋55, 全) or re.search(r"(?i)\b(?:discount|tax|tip|gave|lost|sold|broke)\b|%", 全):
        return _拒("運費攤：有擋詞")
    用 = {mp.start(2), mn.start(1), ms.start(1) if ms.group(1) else ms.start(2)}
    if {m.start() for m in _數位55(全)} != 用:
        return _拒("運費攤：有數沒用到")
    P, N, S = _F(mp.group(2)), _F(mn.group(1)), _F(ms.group(1) or ms.group(2))
    v = (N * P + S) / N
    return _ok(v, [f"短句：{N} {X}×{P}＝{N * P}", f"運費 {S}", f"所求：({N * P}＋{S})÷{N}＝{v}"])


_說法們55 = (("每件多類合計", 每件多類合計), ("價項合計", 價項合計), ("兩方帳差", 兩方帳差), ("多組率乘時", 多組率乘時), ("目標剩餘", 目標剩餘),
            ("清單百分比補集", 清單百分比補集), ("倍量價合計", 倍量價合計), ("序數鏈合計", 序數鏈合計), ("起價加里程", 起價加里程),
            ("分類倍量合計", 分類倍量合計), ("目標平均", 目標平均), ("序數平均", 序數平均), ("單價加運費每件", 單價加運費每件))
觸發詞["每件多類合計"] = {"each"}
觸發詞["價項合計"] = {"total", "altogether", "in all"}
觸發詞["兩方帳差"] = {"how much more"}
觸發詞["多組率乘時"] = {"/day", "per day", "a day", "each day", "/hour", "per hour", "an hour", "/week", "per week", "a week"}
觸發詞["目標剩餘"] = {"remaining", "left", "remain", "still need"}
觸發詞["清單百分比補集"] = {"%", "percent"}
觸發詞["倍量價合計"] = {"times more", "times as many"}
觸發詞["序數鏈合計"] = {"the first", "the second"}
觸發詞["起價加里程"] = {"fee", "fare"}
觸發詞["分類倍量合計"] = {"as many", "the number of"}
觸發詞["目標平均"] = {"average", "averaging"}
觸發詞["序數平均"] = {"average"}
觸發詞["單價加運費每件"] = {"ship", "shipping", "deliver", "delivery"}
for _名, _族 in (("每件多類合計", "合計句"), ("價項合計", "合計句"), ("兩方帳差", "合計句"), ("多組率乘時", "率乘量"), ("目標剩餘", "合計句"),
                 ("清單百分比補集", "部分比例"), ("倍量價合計", "合計句"), ("序數鏈合計", "關係網通用"), ("起價加里程", "合計句"),
                 ("分類倍量合計", "關係網通用"), ("目標平均", "加權平均"), ("序數平均", "加權平均"), ("單價加運費每件", "合計句")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)


# ─────────────── A1 第五十六任【新增】：繼承缺口 401「都不對」（前面全部說法都拒時才試；掛進原族）───────────────
# 開關：環境變數 A1五十六=0；--不要A1四十七<說法名或族名>。
#   合計句·價量帳：價項（N X at/for P each、X cost P、the price of a X was P、that of the Y was P、spent P on X、X for P）＋數量（N X）配對，
#     問 剩多少（預算−Σ）／還能買幾個 Y（⌊(預算−Σ)/p⌋）／某件付了多少（預算−剩−Σ）／付多少（Σ×(1−折)×(1＋稅)）／買了幾個 Y（(總付−Σ)/p）／利潤（Σ賣−成本）
def 全關56():
    return os.environ.get("A1五十六") == "0"


_停56 = {"if", "and", "the", "a", "an", "one", "her", "his", "their", "its", "of", "to", "each", "every", "per", "she", "he", "they", "it", "also", "only",
         "buy", "buys", "bought", "buying", "purchase", "purchases", "purchased", "purchasing", "get", "gets", "got", "order", "orders", "ordered",
         "sell", "sells", "sold", "selling", "need", "needs", "needed", "has", "have", "had", "want", "wants", "wanted", "spend", "spent", "pay", "paid",
         "cost", "costs", "are", "is", "was", "were", "for", "at", "on", "in", "with", "which", "that", "then", "so", "but", "new", "some", "all",
         "going", "will", "would", "can", "could", "plus", "while", "from", "by", "as", "than", "there", "this", "these", "those", "be", "being",
         "after", "before", "when", "decides", "decided", "plans", "planned", "store", "shop", "market", "price", "prices", "priced", "dollars", "dollar",
         "costing", "worth"}
_元56 = r"(\d+(?:\.\d+)?) dollars?\b"
_詞56 = r"[a-z][a-z'\-]*"


def _正56(q):
    t = q.replace("’", "'").replace("‘", "'")
    t = re.sub(r"\$\s?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)", lambda m: m.group(1).replace(",", "") + " dollars", t)
    t = 正48(t)
    t = re.sub(r"(\d+(?:\.\d+)?) dollars? (?:and )?(\d+) cents\b", lambda m: str(_F(m.group(1)) + _F(m.group(2)) / 100) + " dollars", t)
    return t


def _名鍵56(片, 後=False):
    """名詞片語 → 鍵（每字單數）。後=True：數字後面的片語（遇停詞截斷，of 可留在中間）；否則：價格句前面的片語（取最後一個停詞之後）。"""
    ws = [w for w in re.findall(r"[a-z][a-z'\-]*", 片.lower())]
    if 後:
        out = []
        for w in ws:
            if w in _停56 and not (w == "of" and out):
                break
            out.append(w)
        while out and out[-1] == "of":
            out.pop()
        ws = out
    else:
        i = max([k for k, w in enumerate(ws) if w in _停56] + [-1])
        ws = ws[i + 1:]
    ws = [w for w in ws if w not in ("new",)]
    return " ".join(_幹56(w) for w in ws[-4:]) if ws else None


_ves56 = {"scarves": "scarf", "knives": "knife", "leaves": "leaf", "wolves": "wolf", "loaves": "loaf", "shelves": "shelf", "halves": "half",
          "wives": "wife", "lives": "life", "calves": "calf", "thieves": "thief"}


def _幹56(w):
    return _ves56.get(w.lower()) or _幹(w)


def _鍵起56(片, 鍵):
    """片語裡鍵（最後 len(鍵) 個字）開始的位置。"""
    ws = list(re.finditer(r"[A-Za-z][A-Za-z'\-]*", 片))
    n = len(鍵.split())
    return ws[-n].start() if len(ws) >= n else 0


def _配56(鍵, 表):
    """鍵在表（dict 鍵→值）裡找：全等 → 後綴相同（leather jacket↔jacket）→ 中心詞唯一相同。"""
    if 鍵 is None:
        return None
    if 鍵 in 表:
        return 鍵
    候 = [k for k in 表 if k.endswith(" " + 鍵) or 鍵.endswith(" " + k)]
    if len(候) == 1:
        return 候[0]
    候 = [k for k in 表 if k.split()[-1] == 鍵.split()[-1]]
    if len(候) == 1:
        return 候[0]
    return None


def 價量帳(q):
    """手拆（train-1643）：needs 3 small light bulbs and 1 large light bulb｜has $60 to spend｜If small light bulbs cost $8 and large light bulbs cost $12｜
    問 how much money will Valerie have left over → 60−(3×8＋1×12)＝24。（There are four lamps＝沒有價、沒有被定價的物 → 干擾，通報）
    手拆（train-761）：has a total of $60 to spend｜2 containers of hummus, which are $5 each｜chicken for $20, bacon for $10, vegetables for $10｜apples which are $2 each｜
    問 With her remaining money, how many apples can she purchase → (60−50)÷2＝5。
    手拆（train-8）：budget of $200｜spent $30 on …, $46 on …, $38 on …, $11 on …, $18 on …｜also purchased a pair of shoes（沒價）｜has $16 left｜問 pay for the shoes → 200−16−143＝41。
    手拆（train-3182）：reduced the prices … by 20%｜price of a shirt was $60, that of the leather jacket was $90｜問 pay for buying 5 shirts and 10 leather jackets → (300＋900)×80%＝960。
    手拆（train-3501）：9 plates at $2 each｜spoons at $1.50 each｜問 how many spoons … if she paid a total of $24 → (24−18)÷1.5＝4。
    手拆（train-1076）：has 3 dolls, 2 clocks and 5 glasses｜sells the dolls for $5 each｜clocks are priced at $15 each｜glasses … $4 each｜spent $40 to buy everything｜問 profit → 65−40＝25。
    分歧：價項和數量分在不同句（或在 If 子句），沒有族把「物 → 單價」和「物 → 數量」按名詞配起來再套預算／折扣／反推。
    綁定：每個帶錢的數都要讀成 價項／預算／剩／成本／總付；每個定了單價的物都要有數量（問句要反推的那一個除外）；有數量沒價格的物 → 拒；
    沒有錢、也沒有定價物的句子裡的數＝干擾（通報）；兩種以上讀法（for P 沒 each 又有數量）→ 拒。"""
    t = _正56(q)
    p = _問48(t)
    if not p:
        s = _句們50(t)
        m0 = re.fullmatch(r"(?i)if (.+?), ((?:calculate|find|determine|compute|what|how)\b.+)", s[-1]) if len(s) >= 2 else None
        p = (s[:-1] + [m0.group(1)], m0.group(2)) if m0 else None
    if not p:
        return None
    陳, 問 = p
    mif = re.fullmatch(r"(?i)(how many .+?) if (.+?)[?.]?", 問)
    if mif:
        陳, 問 = 陳 + [mif.group(2)], mif.group(1) + "?"
    if not re.search(r"\bdollars?\b", " ".join(陳) + " " + 問) or re.search(r"(?i)\bcents?\b|\bbills?\b|\btip\b|\bper (?:hour|day|week|month|pound|ounce|kilogram|kg)\b|\ban hour\b|/", t):
        return None
    if re.search(r"(?i)\b(?:times|twice|half|double|triple|more than|less than|fewer|instead|every \d|each of (?:them|the)|per person|a month|a week|a day|as many|as much)\b|\d/\d", t):
        return _拒("價量帳：有倍數／比較／頻率詞")
    # 句子：陳述＋問句；位置記在全文 S 上
    S = " | ".join(陳) + " || " + 問
    分界 = S.index(" || ")
    用 = set()
    價 = {}          # 鍵 → 單價
    量 = {}          # 鍵 → 數量
    線 = []          # (鍵, 總額)  spent P on X／X for P（數量 1）
    單名 = {}        # 鍵 → 原片語
    冠量 = set()     # 由「a／an／one X」給的 1 件

    def 收(m, *gs):
        for g in gs:
            用.add(m.start(g))
    # ① N X (at|for) P each／N X, which are P each／N X that cost P each
    for m in re.finditer(rf"(?i)\b(\d+(?:\.\d+)?) ({_詞56}(?: {_詞56}){{0,3}}?),? (?:(?:at|for)|(?:which|that) (?:are|were|cost|costs|is)) {_元56} (?:each|apiece|a piece)\b", S):
        k = _名鍵56(m.group(2), 後=True)
        if not k or k in 價:
            return _拒("價量帳：價項名詞讀不出或重複")
        價[k], 量[k] = _F(m.group(3)), _F(m.group(1)); 單名[k] = m.group(2); 收(m, 1, 3)
    # ② spent P on X（可連列：P on X, P on Y, and P on Z）
    for m in re.finditer(rf"(?i){_元56} on (?:a |an |the |some )?((?:{_詞56}[ -]?){{1,3}}?)(?=[,.|]| and\b| but\b)", S):
        if m.start(1) in 用:
            continue
        k = _名鍵56(m.group(2), 後=True)
        if not k:
            return _拒("價量帳：spent on 名詞讀不出")
        線.append((k, _F(m.group(1)))); 收(m, 1)
    # ③ 單價句：X cost(s)/are/is P (each)／X at P each／the price of a X was P／that of the Y was P／sells the X for P each
    for rx, 名位, 價位 in (
            (rf"(?i)\bthe price of (?:a |an |one |the |each )?({_詞56}(?: {_詞56}){{0,2}}?)(?: in the [a-z]+)? (?:is|was|are|were) {_元56}", 1, 2),
            (rf"(?i)\bthat of (?:a |an |the |each )?({_詞56}(?: {_詞56}){{0,2}}) (?:is|was) {_元56}", 1, 2),
            (rf"(?i)\b(?:sells?|sold) (?:the |her |his |their )?({_詞56}(?: {_詞56}){{0,2}}) (?:for|at) {_元56}(?: each| apiece| a piece)?\b", 1, 2),
            (rf"(?i)((?:{_詞56} ){{0,4}}{_詞56}) (?:costs?|are|is|were|was|are priced at|is priced at|were priced at|sell for|sells for|go for|goes for)(?: only)? {_元56}(?: each| apiece| a piece)?\b", 1, 2),
            (rf"(?i)((?:{_詞56} ){{0,4}}{_詞56}),? (?:which|that) (?:are|were|cost|costs|is) {_元56} (?:each|apiece|a piece)\b", 1, 2),
            (rf"(?i)((?:{_詞56} ){{0,4}}{_詞56}) at {_元56}(?: each| apiece| a piece)?\b", 1, 2),
            (rf"(?i)((?:{_詞56} ){{0,4}}{_詞56}),? (?:costing|priced at) {_元56}(?: each| apiece| a piece)?\b", 1, 2)):
        for m in re.finditer(rx, S):
            if m.start(價位) in 用:
                continue
            k = _名鍵56(m.group(名位))
            if not k:
                continue
            前 = S[:m.start(名位) + _鍵起56(m.group(名位), k)].rstrip()
            if re.search(r"\d+(?:\.\d+)?(?: (?!dollars?\b|and\b|each\b|apiece\b)[a-z'\-]+){0,2}$", 前, re.I):
                continue
            if k in 價 and 價[k] != _F(m.group(價位)):
                return _拒("價量帳：同物兩個單價")
            價[k] = _F(m.group(價位)); 單名.setdefault(k, m.group(名位)); 收(m, 價位)
            冠 = m.group(名位).lower().split()
            句首 = max(S.rfind("|", 0, m.start()), 0)
            if len(冠) > len(k.split()) and 冠[-len(k.split()) - 1] in ("a", "an", "one") and k not in 量 and \
                    re.search(r"(?i)\b(?:buys?|bought|buying|purchases?|purchased|orders?|ordered|gets|got)\b", S[句首:m.start(名位) + _鍵起56(m.group(名位), k)]):
                量[k] = Fraction(1)                    # one bag costing 18 → 1 件（後面若再給數字數量，以數字為準）
                冠量.add(k)
    # ④ X for P（沒有 each，前面沒有數字 → 一件的總額）
    for m in re.finditer(rf"(?i)((?:{_詞56} ){{0,3}}{_詞56}) for {_元56}\b(?! each| apiece| a piece| per)", S):
        if m.start(2) in 用:
            continue
        k = _名鍵56(m.group(1))
        if not k:
            return _拒("價量帳：X for P 名詞讀不出")
        前文 = S[:m.start(1) + _鍵起56(m.group(1), k)].rstrip()
        if re.search(r"\d+(?:\.\d+)?(?: (?!dollars?\b|and\b|each\b|apiece\b)[a-z'\-]+){0,2}$", 前文, re.I):
            return _拒("價量帳：N X for P 沒有 each（總額／單價兩讀）")
        線.append((k, _F(m.group(2)))); 收(m, 2)
    # ⑤ 預算／剩／成本／總付／折扣／稅
    預 = 剩 = 成本 = 總付 = 折 = 稅 = None
    物折 = {}
    for m in re.finditer(rf"(?i)((?:{_詞56} ){{0,3}}{_詞56}) (?:is|are|was|were) (?:on sale (?:with|for|at) an? (\d+(?:\.\d+)?)% (?:discount|off)|(\d+(?:\.\d+)?)% off)\b", S):
        g = 2 if m.group(2) else 3
        k = _配56(_名鍵56(m.group(1)), 價)
        if k is None or k in 物折:
            return _拒("價量帳：單品折扣的物讀不出")
        物折[k] = _F(m.group(g)) / 100; 收(m, g)
    for m in re.finditer(rf"(?i)\bbudget of {_元56}|\b(?:has|had|have|with|pays with|paid with|pay with) (?:a total of |only |exactly |a )?{_元56}(?: bill)?(?: to spend| in (?:her|his|their) [a-z]+)?(?! left| remaining| (?:to|for) buy)", S):
        g = 1 if m.group(1) else 2
        if m.start(g) in 用:
            continue
        if 預 is not None:
            return _拒("價量帳：預算兩個")
        預 = _F(m.group(g)); 收(m, g)
    for m in re.finditer(rf"(?i)\b(?:has|had|have|is left with|was left with|left with) {_元56} (?:left|remaining)\b|\bleft with {_元56}", S):
        g = 1 if m.group(1) else 2
        剩 = _F(m.group(g)); 收(m, g)
    for m in re.finditer(rf"(?i)\bspent {_元56} (?:to buy|on buying|for) (?:everything|all of (?:it|them)|all (?:the|her|his|its) [a-z]+|the [a-z]+)\b", S):
        if m.start(1) in 用:
            continue
        成本 = _F(m.group(1)); 收(m, 1)
    for m in re.finditer(rf"(?i)\bpaid (?:a total of )?{_元56}(?: in total)?", S):
        if m.start(1) in 用:
            continue
        總付 = _F(m.group(1)); 收(m, 1)
    for m in re.finditer(r"(?i)\b(?:by|offering|offers|gives|give|with) (?:an? )?(\d+(?:\.\d+)?)%(?: off| discount)?|\b(\d+(?:\.\d+)?)% (?:off|discount)\b", S):
        g = 1 if m.group(1) else 2
        if m.start(g) in 用:
            continue
        if not re.search(r"(?i)\b(?:off|discount|reduced|reduce|cut|lowered|sale)\b", S[max(0, m.start() - 80):m.end() + 20]):
            return _拒("價量帳：% 讀不出是折扣")
        if re.search(r"(?i)\btax\b", S[max(0, m.start() - 20):m.end() + 10]):
            continue
        if 折 is not None:
            return _拒("價量帳：兩個折扣")
        折 = _F(m.group(g)) / 100; 收(m, g)
    for m in re.finditer(r"(?i)\b(?:sales )?tax (?:is|of|was) (\d+(?:\.\d+)?)%|\b(\d+(?:\.\d+)?)% (?:sales )?tax\b", S):
        g = 1 if m.group(1) else 2
        稅 = _F(m.group(g)) / 100; 收(m, g)
    # ⑥ 數量：剩下的 N X，X 配得上某個價 → 數量
    干 = []
    for m in re.finditer(rf"(?i)\b(\d+(?:\.\d+)?|one) ({_詞56}(?: {_詞56}){{0,3}})", S):
        if m.start(1) in 用:
            continue
        if m.group(1).lower() == "one":
            後文 = S[m.start(2) + len(m.group(2).split(" ")[0]):]
            if re.match(r"(?i)\s+(?:costs?|is|was|are|were|sells|goes|at|for)\b", 後文):
                continue                               # one folder costs $2＝單價句，不是數量
        k = _名鍵56(m.group(2), 後=True)
        kk = _配56(k, 價)
        if kk is not None:
            if kk in 冠量:
                冠量.discard(kk); 量.pop(kk)
            if kk in 量:
                if m.group(1).lower() == "one":
                    continue
                if m.start() > 分界:
                    return _拒("價量帳：問句又給一次數量")
                return _拒("價量帳：同物兩個數量")
            量[kk] = Fraction(1) if m.group(1).lower() == "one" else _F(m.group(1)); 收(m, 1)
        elif m.group(1).lower() != "one":
            干.append(m)
    # 干擾：所在句沒有錢、也沒有任何定價物 → 通報；否則拒
    句界 = [0] + [x.end() for x in re.finditer(r" \| | \|\| ", S)] + [len(S)]
    未用 = []
    for m in 干:
        a = max(b for b in 句界 if b <= m.start())
        b = min(b for b in 句界 if b > m.start())
        句 = S[a:b]
        if m.start() > 分界 or re.search(r"\bdollars?\b|%", 句) or any(re.search(rf"\b{re.escape(單名[k].split()[-1])}", 句, re.I) for k in 價 if k in 單名):
            return _拒(f"價量帳：有數讀不出（{m.group(0)}）")
        未用.append(m.group(0)); 用.add(m.start(1))
    if {x.start() for x in _數位55(S)} - 用:
        return _拒("價量帳：有數沒用到 " + "、".join(x.group(0) for x in _數位55(S) if x.start() not in 用))
    ql = 問.lower()
    # 買了「a／an／one X」卻沒有價（Liam buys 3 pens at $2 each and one ruler → 不能當 0 元）→ 除了問那件的價，一律拒
    if not re.search(r"\bhow much (?:money )?did .+? (?:pay|spend) (?:for|on)\b", ql):
        for m in re.finditer(rf"(?i)\b(?:buys?|bought|buying|purchases?|purchased|purchasing|gets|got|orders?|ordered)\b[^|.]*?\b(?:a|an|one) ({_詞56}(?: {_詞56}){{0,2}})", S):
            for mm in re.finditer(rf"(?i)\b(?:a|an|one) ({_詞56}(?: {_詞56}){{0,2}})", S[m.start():S.find("|", m.start()) if "|" in S[m.start():] else len(S)]):
                k = _名鍵56(mm.group(1), 後=True)
                if k and _配56(k, 價) is None and not any(k == a for a, _ in 線) and k not in ("total", "lot", "bit", "few", "couple", "pair"):
                    return _拒(f"價量帳：買了沒價的 {k}")
    過 = [f"短句：{k} 單價 {價[k]}" + (f"×{量[k]}" if k in 量 else "") for k in 價] + [f"短句：{k} 總額 {v}" for k, v in 線]
    if 未用:
        過.append("【未用：干擾】" + "、".join(未用))

    def 和(除=None):
        s = Fraction(0)
        for k in 價:
            if k == 除:
                continue
            if k not in 量:
                return None
            s += 價[k] * 量[k] * (1 - 物折.get(k, 0))
        return s + sum(v for _, v in 線)
    # 問句型
    if re.search(r"\bhow much (?:money )?(?:will|does|did|would|should|could|can) .+? (?:have|be) left(?: over)?\b|\bhow much (?:money )?(?:is|was|will be) left\b|\bhow much money (?:will|does|did) .+? have remaining\b|"
                 r"^(?:what is|what's|how much is|how much) (?:[a-z]+'s |her |his |their |the )?change\b|\bhow much change (?:will|does|did|should|would) .+? (?:get|receive)\b", ql):
        if 預 is None or 剩 is not None or 成本 is not None or 總付 is not None or 稅 is not None:
            return _拒("價量帳：問剩但帳不齊")
        s = 和()
        if s is None or (not 價 and len(線) < 2):
            return _拒("價量帳：有價沒量")
        s = s * (1 - (折 or 0))
        v = 預 - s
        if v < 0:
            return _拒("價量帳：剩為負")
        return _ok(v, 過 + [f"預算 {預}", f"所求：{預}−{s}＝{v}"])
    m = re.search(r"\bhow many ([a-z][a-z' \-]*?) (?:can|could|will|would|does|did) .+? (?:buy|purchase|get|afford|order)\b", ql)
    if m:
        k = _配56(_名鍵56(m.group(1), 後=True), 價)
        if k is None or k in 量:
            return _拒("價量帳：問的物沒有單價或已有數量")
        if 總付 is not None and 預 is None and 剩 is None and 折 is None and 稅 is None:
            s = 和(除=k)
            if s is None:
                return _拒("價量帳：有價沒量")
            v = (總付 - s) / 價[k]
            if v <= 0 or v.denominator != 1:
                return _拒("價量帳：反推數量不是正整數")
            return _ok(v, 過 + [f"總付 {總付}", f"所求：({總付}−{s})÷{價[k]}＝{v}"])
        if 預 is None or 剩 is not None or 成本 is not None or 總付 is not None or 折 is not None or 稅 is not None:
            return _拒("價量帳：問可買幾個但帳不齊")
        s = 和(除=k)
        if s is None:
            return _拒("價量帳：有價沒量")
        if 預 - s < 0:
            return _拒("價量帳：剩為負")
        v = Fraction((預 - s) // 價[k])
        return _ok(v, 過 + [f"預算 {預}", f"所求：⌊({預}−{s})÷{價[k]}⌋＝{v}"])
    m = re.search(r"\bhow much (?:money )?did .+? (?:pay|spend) (?:for|on) (?:the |her |his |a |an )?([a-z][a-z' \-]*?)$", ql.rstrip("?. "))
    if m:
        k = _名鍵56(m.group(1), 後=True)
        if 預 is None or 剩 is None or 折 is not None or 稅 is not None or 成本 is not None or k is None or _配56(k, 價) is not None or any(k == a for a, _ in 線):
            return _拒("價量帳：問未知價但帳不齊")
        if not re.search(rf"(?i)\b{re.escape(k.split()[-1])}", S[:分界]):
            return _拒("價量帳：問的物陳述沒出現")
        s = 和()
        if s is None:
            return _拒("價量帳：有價沒量")
        v = 預 - 剩 - s
        if v <= 0:
            return _拒("價量帳：未知價不為正")
        return _ok(v, 過 + [f"預算 {預}、剩 {剩}", f"所求：{預}−{剩}−{s}＝{v}"])
    if re.search(r"\bprofit\b", ql):
        if 成本 is None or 預 is not None or 剩 is not None or 總付 is not None or 折 is not None or 稅 is not None or 線:
            return _拒("價量帳：問利潤但帳不齊")
        if not re.search(r"(?i)\bsells? (?:all|everything)\b", S):
            return _拒("價量帳：沒說全部賣出")
        s = 和()
        if s is None:
            return _拒("價量帳：有價沒量")
        v = s - 成本
        return _ok(v, 過 + [f"成本 {成本}", f"所求：{s}−{成本}＝{v}"])
    if re.search(r"\bhow much (?:money )?(?:will|does|did|would|should|do|has) .+? (?:pay|spend|have to pay|need to pay)\b|\b(?:amount of money|total cost|total amount) .+? (?:pay|spend)\b|\bhow much will .+? cost\b", ql):
        if 預 is not None or 剩 is not None or 成本 is not None or 總付 is not None or (折 is None and 稅 is None and not 物折):
            return _拒("價量帳：問付多少但帳不齊（沒折扣／稅交別族）")
        s = 和()
        if s is None:
            return _拒("價量帳：有價沒量")
        v = s * (1 - (折 or 0)) * (1 + (稅 or 0))
        return _ok(v, 過 + [f"折扣 {折 or 0}、稅 {稅 or 0}", f"所求：{s}×(1−{折 or 0})×(1＋{稅 or 0})＝{v}"])
    return _拒("價量帳：問句型不收")


_深56 = [0]


def _子解56(q2):
    """改寫後整題重讀（同 _子解54，用自己的 _深56 防遞迴）。推測／拒 → None。"""
    if _深56[0] or _深54[0] or _深53[0] or _深50[0]:
        return None
    _深56[0] = 1
    try:
        import 英文讀解 as E
        存 = list(getattr(E, "_末w", []) or [])
        try:
            r = E.解(q2)
        except Exception:
            r = None
        finally:
            if hasattr(E, "_末w"):
                E._末w[:] = 存
    finally:
        _深56[0] = 0
    if not r or r.get("status") != "ok" or r.get("value") is None or r.get("推測"):
        return None
    return r


_頭銜56 = r"(?:Governor|Senator|Mayor|President|Coach|Captain|Professor|Officer|Judge|Principal|Sergeant|General|Chef|Nurse|Pastor)"
_演說56 = r"(?:commencement )?(?:addresses|address|speeches|speech|talks|talk|lectures|lecture|presentations|presentation|performances|performance|concerts|concert|sermons|sermon|interviews|interview)"
_流出56 = {"drained": "drains", "removed": "removes", "spilled": "spills", "poured out": "pours out", "leaked out": "leaks out", "taken out": "takes out",
         "used": "uses", "pumped out": "pumps out"}


def 句型改寫56(q):
    """說法層的句型改寫（全部說法都拒時才試；改完整題重讀，原族來答）。每條規則＝一個英文說法 → 已會的說法：
    ①頭銜＋名（Governor Sandoval）→ 名；②gave N 場演說（gave … commencement addresses，句中沒有 to 受者）→ delivered（不是轉手）；
    ③句尾 in the same amount of time／句首 In her first term, → 拿掉（全題共用的時段）；
    ④場景子句：She then visited the camels and learned that there were … → There were …；Carla went to the zoo and counted … → Carla counted …；
      句首 Next,／Finally,／Then, 拿掉；as there were X → as X；
    ⑤has a deaf student population three times the size of (the) blind student population → The number of deaf students is 3 times the number of blind students；
    ⑥被動流出：After that, 5 liters are drained → After that, <唯一的人名> drains 5 liters；
    ⑦問句：What total distance does Dana cycle? → What is the total distance?；
    ⑧後設問句：…, and then their combined age in 3 years is asked.／and then asks for their combined age in 5 years. → 拿掉，時段搬進問句（What is their combined age in N years?）。
    手拆（train-768）：Sandoval＝2·Hawkins｜Sloan＝Sandoval＋10｜Sandoval＝12 → 12＋6＋22＝40。分歧：Governor 頭銜讓名字變兩字；gave 被當轉手事件 → 關係網拒。
    手拆（train-6503）：zebras 12｜camels＝½ zebras＝6｜monkeys＝4×camels＝24｜giraffes 2｜問 monkeys 比 giraffes 多 → 22。分歧：visited … and learned that／counted 的場景子句讀不懂。
    手拆（train-3292）：deaf＝3·blind｜deaf＝180 → blind 60 → 240。分歧：population … times the size of … population 說法讀不出。"""
    if _深56[0] or _深54[0] or _深53[0] or _深50[0]:
        return None
    s = _句們50(q.replace("’", "'"))
    if len(s) < 2:
        return None
    改 = []
    新 = []
    全 = " ".join(s)
    for i, t0 in enumerate(s):
        t = t0
        尾 = i == len(s) - 1
        # ①
        t2 = re.sub(rf"\b{_頭銜56} ([A-Z][a-z]+)\b", r"\1", t)
        if t2 != t:
            改.append("頭銜"); t = t2
        # ②
        if not re.search(r"(?i)\bto (?:the |a |an |her |his |their )?[A-Za-z]+\b", t):
            t2 = re.sub(rf"\b(gave|give|gives)\b(?=(?: [a-z0-9]+){{0,4}} {_演說56}\b)", lambda m: {"gave": "delivered", "give": "deliver", "gives": "delivers"}[m.group(1)], t)
            if t2 != t:
                改.append("演說 gave"); t = t2
        # ③
        t2 = re.sub(r"(?i),? in the same (?:amount of|period of|length of) time\b", "", t)
        t2 = re.sub(r"^In (?:her|his|their) (?:first|second|third|last|final) (?:term|year|season|month), ", "", t2)
        if t2 != t:
            改.append("共用時段"); t = t2[0].upper() + t2[1:]
        # ④
        t2 = re.sub(r"^(?:Next|Finally|Then|After that|Later),? (?=[a-z])", "", t)
        t2 = re.sub(r"(?i)\b(?:she|he|they|[A-Z][a-z]+) (?:then |next |finally |later )?(?:visited|went to|walked to|stopped by|reached|saw) (?:the |some |a |an )?[a-z ]+? and (?:learned|found out|found|noticed|saw|discovered) that (?:there )?", "There ", t2) \
            if re.search(r"(?i)and (?:learned|found out|found|noticed|saw|discovered) that there\b", t2) else \
            re.sub(r"(?i)\b(she|he|they|[A-Z][a-z]+) (?:then |next |finally |later )?(?:visited|went to|walked to|stopped by|reached|saw) (?:the |some |a |an )?[a-z' ]+? and (?=(?:counted|saw|found|spotted|picked|caught|collected)\b)", r"\1 ", t2)
        t2 = re.sub(r"\b(as many|as much) ([a-z]+) as there (?:were|are|was|is) ([a-z]+)\b", r"\1 \2 as \3", t2)
        t2 = re.sub(r"\b(?:counted|saw|spotted) only (\d)", lambda m: "counted " + m.group(1), t2)
        if t2 != t:
            改.append("場景子句"); t = t2[0].upper() + t2[1:]
        # ⑤
        m = re.fullmatch(r"(?i).*?\bhas an? ([a-z]+) ([a-z]+) population (\S+ times|twice|half) the size of (?:the |its |their )?([a-z]+) \2 population\.", t)
        if m:
            t = f"The number of {m.group(1)} {m.group(2)}s is {m.group(3)} the number of {m.group(4)} {m.group(2)}s."
            改.append("population 倍")
        # ⑥
        m = re.fullmatch(r"((?:After that|Then|Later|Next|Finally),? )?(\d+(?:\.\d+)?) ([a-z]+) (?:are|is|were|was) (drained|removed|spilled|poured out|leaked out|taken out|pumped out)(?: from (?:the|it) [a-z]+)?\.", t)
        if m and not 尾:
            主 = sorted({w for w in re.findall(r"\b([A-Z][a-z]+) (?:pours|poured|adds|added|fills|filled|puts|put)\b", 全)})
            if len(主) == 1:
                t = f"{m.group(1) or ''}{主[0]} {_流出56[m.group(4)]} {m.group(2)} {m.group(3)}."
                改.append("被動流出")
        # ⑦
        if 尾:
            m = re.fullmatch(r"What total ([a-z]+) (?:does|did|do) (?:[A-Z][a-z]+|she|he|they) [a-z]+(?: in all| altogether)?\?", t)
            if m:
                t = f"What is the total {m.group(1)}?"
                改.append("問句 What total X does P V")
        # ⑪ 年齡比較省略對象：A is N years old, and her brother B is K years younger. → A is N years old. B is K years younger than A.
        m = re.fullmatch(r"([A-Z][a-z]+) is (\d+|[a-z]+) years old,? and (?:(?:her|his|their) (?:[a-z]+ )?(?:brother|sister|friend|cousin|son|daughter|mother|father|mom|dad|husband|wife|neighbor),? )?([A-Z][a-z]+),? is (\d+|[a-z]+) years? (younger|older)\.", t)
        if m and not 尾:
            t = f"{m.group(1)} is {m.group(2)} years old. {m.group(3)} is {m.group(4)} years {m.group(5)} than {m.group(1)}."
            改.append("年齡比較省略對象")
        # ⑫ 問句：How old will the two of them／they／both of them be together in N years? → What is their combined age in N years?
        if 尾:
            m = re.fullmatch(r"How old will (?:the two of them|they|both of them|the two|they both) be (?:together|combined|altogether) (in \d+ years|in [a-z]+ years)\?", t)
            if m:
                t = f"What is their combined age {m.group(1)}?"
                改.append("問句 How old will the two of them be together")
        # ⑩ 非問句、句號結尾、沒有逗號的「If X.」＝事實句（svamp：If there are 692 girls.／If they make $10 off each t-shirt sold.）→ 拿掉 If
        if not 尾 and re.fullmatch(r"If (?:there|they|he|she|it|[A-Z][a-z]+|the [a-z]+) [^,?]+\.", t):
            t = t[3].upper() + t[4:]
            改.append("If 事實句")
        # ⑨ 問句前的條件「If P V all N of her X at …」＝P 有 N 個 X（all N of her X 是持有量）；問句尾「, which she could …」是修飾，拿掉
        if 尾:
            m = re.fullmatch(r"If ([A-Z][a-z]+) (?:throws|gives|uses|eats|sells|spends|shares|donates|puts|tosses) all (\d+) of (?:her|his|their) ([a-z]+(?: [a-z]+)?) (?:at|to|on|with|into) [^,]+, (how many [^,?]+?)(?:, which [^?]+)?\?", t)
            if m:
                t = f"{m.group(1)} has {m.group(2)} {m.group(3)}. {m.group(4)[0].upper()}{m.group(4)[1:]}?"
                改.append("all N of her X＝持有")
        # ⑧
        m = re.fullmatch(r"(.+?),? and (?:then )?(?:(their|the) (combined|total) ([a-z]+) (in \d+ (?:years?|months?|weeks?|days?)) is asked|asks? for (their|the) (combined|total) ([a-z]+) (in \d+ (?:years?|months?|weeks?|days?))"
                         + ("" if os.environ.get("A1五十八") == "0" else r"|asks? what (their|the) (combined|total) ([a-z]+) will be (in \d+ (?:years?|months?|weeks?|days?))")
                         + r")\.", t)   # A1 第五十八任【新增】：asks what their combined age will be in N years（工廠 1949#20）；A1五十八=0 → 舊樣
        if m and not 尾:
            g = [x for x in m.groups()[1:] if x]
            t = m.group(1) + "."
            時 = g[3]
            改.append("後設問句")
            mq = re.fullmatch(r"What (?:is|will be) (?:their|the) (?:combined|total) ([a-z]+)(?: at that time| then"
                              + ("" if os.environ.get("A1五十八") == "0" else r"| (in \d+ (?:years?|months?|weeks?|days?))") + r")?\?", s[-1])
            if not mq or mq.group(1) != g[2] or (len(mq.groups()) > 1 and mq.group(2) and mq.group(2) != 時):
                return _拒("句型改寫56：後設問句和問句的所求不同")
            s[-1] = f"What is their combined {g[2]} {時}?"
        新.append(t)
    if not 改:
        return None
    t2 = " ".join(新)
    if t2 == " ".join(s) and "後設問句" not in 改:
        return None
    r = _子解56(t2)
    if r is None:
        return _拒("句型改寫56：改寫後重讀仍拒")
    return _ok(r["value"], ["說法改寫〔句型改寫56〕：" + "、".join(dict.fromkeys(改)), "改寫後重讀：" + t2] + [str(x) for x in r.get("過程", [])][-6:])


_週頻56 = ((r"\btwice (?:a|per|each|every) week\b", 2), (r"\bonce (?:a|per|each|every) week\b", 1), (r"\bthrice (?:a|per|each|every) week\b", 3),
          (r"\b(\d+) times (?:a|per|each|every) week\b", None), (r"\b(?:on (?:the )?weekdays|every weekday|each weekday|on weekdays|every school day|each school day)\b", 5),
          (r"\b(?:on (?:the )?weekends|every weekend day)\b", 2))


def 週頻年量(q):
    """手拆（train-4）：James writes a 3-page letter to 2 different friends twice a week｜問 how many pages … a year
    → 每次 3 頁×2 人＝6 頁；每週 2 次＝12 頁；一年 52 週＝624。
    手拆（train-3187）：performs 5 sun salutation yoga poses …, on the weekdays｜問 how many sun salutations … throughout an entire year → 5×5×52＝1300。
    分歧：「每次的量（N-頁、N 個、給 K 人）× 每週次數（twice a week／weekdays＝5）× 一年 52 週」沒有族把頻率詞當乘數。
    綁定：只有一句陳述（可帶 as soon as／before … 時間子句）；數字都是「每次」的量（N-X 複合、N X、to N (different) 人）；一個每週頻率詞；
    問 how many Y … (a|per|in a|each|every|throughout an entire|in an entire) year，Y＝某個數字後面（3 字內）的名詞；沒有比較、交易、錢、%、分數。"""
    t = 正48(q.replace("’", "'"))
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    if len(陳) != 1:
        return None
    if not re.search(r"(?i)\bhow many ([a-z]+)\b.*\b(?:(?:a|per|in a|each|every|in one|throughout an? (?:entire|whole)|in an? (?:entire|whole)|over a|over an entire) year)\b", 問) or _數位55(問):
        return None
    全 = 陳[0]
    頻們 = []
    for rx, k in _週頻56:
        for m in re.finditer("(?i)" + rx, 全):
            頻們.append((m, _F(m.group(1)) if k is None else Fraction(k)))
    if len(頻們) != 1:
        return _拒("週頻年量：每週頻率不是恰一個")
    頻m, 頻 = 頻們[0]
    去頻 = 全[:頻m.start()] + 全[頻m.end():]
    if re.search(_交易擋55, 去頻) or re.search(_倍擋55, 去頻 + " " + 問) or re.search(r"(?i)\$|\bdollars?\b|\bcents?\b|\beach other\b|\bevery (?:\d+|other)\b|\bdays?\b|\bmonths?\b|\bhours?\b|\bminutes?\b|\btimes\b", 去頻):
        return _拒("週頻年量：有擋詞")
    數 = [m for m in _數位55(全) if not (頻m.start() <= m.start() < 頻m.end())]
    if not 數:
        return _拒("週頻年量：沒有每次的量")
    Y = _幹(re.search(r"(?i)\bhow many ([a-z]+)", 問).group(1))
    Y = {"sides": "side"}.get(Y, Y)
    看 = []
    for m in 數:
        後 = re.match(r"(?:-| )([a-z]+)(?: ([a-z]+))?(?: ([a-z]+))?", 全[m.end():].lower())
        if not 後:
            return _拒("週頻年量：數字後面沒有名詞")
        看.append({_幹(w) for w in 後.groups() if w})
    if not any(Y in w for w in 看):
        return _拒("週頻年量：問的物不在任何數字後面")
    v = Fraction(1)
    for m in 數:
        v *= _F(m.group(0))
    v = v * 頻 * 52
    return _ok(v, ["每次：" + "×".join(m.group(0) for m in 數), f"每週 {頻} 次（{頻m.group(0)}）", f"所求：{'×'.join(m.group(0) for m in 數)}×{頻}×52 週＝{v}"])


_加班閾56 = r"(?:over|more than|above|beyond|after|in excess of) (\d+(?:\.\d+)?)(?: hours?)?(?: (?:in a|a|per|each) (week|shift|day))?"


def 加班分段(q):
    """手拆（train-2735）：$5 an hour regular｜$6 an hour overtime｜All hours over 40 in a week｜works 44 hours in the first week and 48 hours in the second week
    → 週一：40×5＋4×6＝224；週二：40×5＋8×6＝248 → 472。
    手拆（train-9）：makes $18.00 an hour｜more than 8 hours per shift → overtime paid by your hourly wage + 1/2 your hourly wage（27）｜works 10 hours every day for 5 days
    → 每天 8×18＋2×27＝198 → ×5＝990。
    分歧：門檻（over 40／more than 8 per shift）把工時切兩段、兩段單價不同，沒有族。
    綁定：一個基本時薪（第一個 $R an hour／per hour）；門檻恰一個；加班時薪＝第二個 $R2 an hour（句中有 overtime）或倍數（1.5 times／time and a half／hourly wage + 1/2 your hourly wage）；
    工時＝H hours in the first week and H2 hours in the second week …（各段）或 H hours every day for D days（D 段）或 works H hours（一段）；全題數字都用到；問 how much (money) … make／earn／get paid。"""
    t = 正48(q.replace("’", "'"))
    t = re.sub(r"(\d+(?:\.\d+)?)\s*(?:dollars? )?(?:an|per|a|/) ?hour\b", r"\1 per hour", t)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    mif = re.fullmatch(r"(?i)(how .+?) if (.+?)[?.]?", 問)
    if mif:
        陳, 問 = 陳 + [mif.group(2)], mif.group(1) + "?"
    全 = " ".join(陳)
    if not re.search(r"(?i)\bovertime\b", 全):
        return None
    全 = re.sub(r"\s*\((?:before|after) (?:taxes|tax) (?:are|is) (?:taken out|deducted|removed)\)", "", 全)   # 括號註記「稅前」＝不扣稅
    反 = re.search(r"(?i)\bhow many hours did .+? work\b", 問) is not None
    if not 反 and not re.search(r"(?i)\bhow much (?:money )?(?:does|did|will|would|do) .+? (?:make|earn|get paid|receive|be paid)\b", 問) or _數位55(問):
        return _拒("加班分段：問句不是問賺多少")
    if re.search(r"(?i)\b(?:tax|taxes|bonus|commission|tip|tips|deduct\w*|docked|spend|spent|save|saved)\b|%", 全):
        return _拒("加班分段：有擋詞")
    用 = set()
    if 反:
        # 反推（train-470）：paycheck came out to $696｜normally earns $12 per hour｜every hour after 40 → 1.5 times → 40×12＝480；(696−480)÷18＝12 → 52
        mp = list(re.finditer(r"(?i)\b(?:paycheck|pay|earnings|wages|salary)\b[^.]*? (?:came out to|came to|was|totaled|totals|amounted to) (\d+(?:\.\d+)?)", 全))
        if len(mp) != 1:
            return _拒("加班分段：反推讀不出總薪")
        P = _F(mp[0].group(1)); 用.add(mp[0].start(1))
    率們 = list(re.finditer(r"(\d+(?:\.\d+)?) per hour", 全))
    if not 率們:
        return _拒("加班分段：沒有時薪")
    R = _F(率們[0].group(1)); 用.add(率們[0].start(1))
    閾們 = list(re.finditer("(?i)" + _加班閾56, 全))
    if len(閾們) != 1:
        return _拒("加班分段：門檻不是恰一個")
    T = _F(閾們[0].group(1)); 用.add(閾們[0].start(1))
    R2 = None
    if len(率們) == 2 and re.search(r"(?i)\bovertime\b", 全[率們[1].end():率們[1].end() + 40]):
        R2 = _F(率們[1].group(1)); 用.add(率們[1].start(1))
    elif len(率們) == 1:
        mm = re.search(r"(?i)\b(\d+(?:\.\d+)?) times (?:the |his |her |their |your )?(?:normal |regular |hourly |base )?(?:wage|rate|pay)\b|\btime and a half\b|"
                       r"(?:your|his|her|their|the) hourly (?:wage|rate) \+ (1/2|\d+/\d+) (?:of )?(?:your|his|her|their|the) hourly (?:wage|rate)", 全)
        if not mm:
            return _拒("加班分段：讀不出加班時薪")
        if mm.group(1):
            R2 = R * _F(mm.group(1)); 用.add(mm.start(1))
        elif mm.group(2):
            R2 = R * (1 + _F(mm.group(2))); 用.add(mm.start(2))
        else:
            R2 = R * Fraction(3, 2)
    else:
        return _拒("加班分段：時薪太多")
    if 反:
        if {x.start() for x in _數位55(全)} - 用:
            return _拒("加班分段：有數沒用到")
        v = P / R if P <= T * R else T + (P - T * R) / R2
        if v <= 0 or v.denominator != 1 and v * 2 % 1 != 0:
            return _拒("加班分段：反推工時不整")
        return _ok(v, [f"短句：時薪 {R}、門檻 {T}、加班時薪 {R2}、總薪 {P}", f"所求：{T}＋({P}−{T}×{R})÷{R2}＝{v}" if P > T * R else f"所求：{P}÷{R}＝{v}"])
    段們 = []
    m = re.search(r"(?i)\bworks? (\d+(?:\.\d+)?) hours? (?:every|each|a|per) (?:day|shift) for (\d+) (?:days|shifts)\b", 全)
    if m:
        段們 = [_F(m.group(1))] * int(m.group(2)); 用 |= {m.start(1), m.start(2)}
    else:
        for m in re.finditer(r"(?i)\b(\d+(?:\.\d+)?) hours? (?:in|during|on) the (?:first|second|third|fourth|fifth|next|last) (?:week|day|shift)\b", 全):
            段們.append(_F(m.group(1))); 用.add(m.start(1))
        if not 段們:
            ms = list(re.finditer(r"(?i)\bwork(?:s|ed)? (\d+(?:\.\d+)?) hours\b", 全))
            if len(ms) != 1:
                return _拒("加班分段：讀不出工時")
            段們 = [_F(ms[0].group(1))]; 用.add(ms[0].start(1))
    if {x.start() for x in _數位55(全)} - 用:
        return _拒("加班分段：有數沒用到")
    v = sum(min(h, T) * R + max(h - T, 0) * R2 for h in 段們)
    return _ok(v, [f"短句：時薪 {R}、門檻 {T}、加班時薪 {R2}", "工時：" + "、".join(map(str, 段們)),
                   "所求：" + "＋".join(f"({min(h, T)}×{R}＋{max(h - T, 0)}×{R2})" for h in 段們) + f"＝{v}"])


def 每件屬性合計(q):
    """手拆（train-799）：4 tables, 1 sofa and 2 chairs that have 4 legs each｜3 tables with 3 legs each, 1 table with 1 leg, and 1 rocking chair with 2 legs｜問 how many legs
    → (4＋1＋2)×4＝28；3×3＝9；1×1＝1；1×2＝2 → 40。分歧：「清單 that have K Y each」「N X with K Y (each)」兩種說法把每件的屬性乘回件數，沒有族。
    綁定：每組＝「N X(, N X)* (and N X)? that/which have K Y each」或「N X with K Y (each)」；Y 全題同一個（單複數不計）且就是問句 how many Y；
    全題數字都進某一組；沒有比較、交易、錢、%、分數詞。"""
    t = 正48(q.replace("’", "'"))
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    mq = re.search(r"(?i)\bhow many ([a-z]+)\b", 問)
    if not mq or _數位55(問):
        return None
    Y = _幹(mq.group(1))
    if re.search(_交易擋55, 全 + " " + 問) or re.search(_倍擋55, 全 + " " + 問) or re.search(r"(?i)\$|\bdollars?\b", 全):
        return _拒("每件屬性：有擋詞")
    用 = set()
    組 = []
    件RX = rf"{_N55} [a-z]+(?: [a-z]+)?"
    for m in re.finditer(rf"(?i)\b((?:{件RX}, )*{件RX},? and {件RX}|{件RX}) (?:that|which) (?:have|has|had) ({_N55}) ([a-z]+) each\b", 全):
        if _幹(m.group(3)) != Y:
            return _拒("每件屬性：屬性名詞不是所問")
        件 = [x for x in _數位55(m.group(1))]
        組.append((sum(_F(x.group(0)) for x in 件), _F(m.group(2))))
        用 |= {m.start(1) + x.start() for x in 件} | {m.start(2)}
    for m in re.finditer(rf"(?i)\b({_N55}) ((?:[a-z]+ )?[a-z]+) with ({_N55}) ([a-z]+)(?: each)?\b", 全):
        if m.start(1) in 用:
            continue
        if _幹(m.group(4)) != Y:
            return _拒("每件屬性：屬性名詞不是所問")
        組.append((_F(m.group(1)), _F(m.group(3))))
        用 |= {m.start(1), m.start(3)}
    if len(組) < 2:
        return _拒("每件屬性：不到兩組")
    if {x.start() for x in _數位55(全)} - 用:
        return _拒("每件屬性：有數沒用到")
    v = sum(a * b for a, b in 組)
    return _ok(v, [f"短句：{a} 件×每件 {b} {Y}" for a, b in 組] + [f"所求：{v}"])


def 兩組平均乘數(q):
    """手拆（train-1808）：Swanson 班 average of 5 zits each｜Jones 班 average of 6 zits each｜Swanson 25 kids、Jones 32｜問 how many more zits in Jones' class than in Swanson's
    → 32×6＝192；25×5＝125 → 67。分歧：「每組平均 N 個（each）× 組人數」兩組再相減，沒有族。
    綁定：恰兩句 The <成員> in <A> have an average of N X (each)；人數 there are P <成員> in <A> (class) and Q in <B>（或分句）；
    問 how many more X … in B than in A（→ 差）或 how many X … in total／altogether（→ 和）；組名要對上；全題只有這 4 個數。"""
    t = 正48(q.replace("’", "'"))
    t = re.sub(r"\b(Mr|Mrs|Ms|Dr)\.? ", r"\1 ", t)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    組RX = r"((?:Mr |Mrs |Ms |Dr )?[A-Z][a-z]+(?:'s|')?(?: [a-z]+)?)"
    均 = list(re.finditer(rf"\b[Tt]he ([a-z]+) in {組RX} have an average of ({_N55}) ([a-z]+)(?: each)?\b", 全))
    if len(均) != 2:
        return None
    成員 = {_幹(m.group(1)) for m in 均}
    X = {_幹(m.group(4)) for m in 均}
    if len(成員) != 1 or len(X) != 1:
        return _拒("兩組平均：成員或物不一")
    成, X = next(iter(成員)), next(iter(X))
    名 = [re.sub(r"'s?$|'$", "", m.group(2).split(" ")[0] if not m.group(2).startswith(("Mr ", "Mrs ", "Ms ", "Dr ")) else " ".join(m.group(2).split(" ")[:2])) for m in 均]
    名 = [re.sub(r"'s?$|'$", "", n) for n in 名]
    人 = {}
    for m in re.finditer(rf"({_N55}) (?:{re.escape(成)}s? |{re.escape(成)}ren )?in {組RX}", 全):
        n = m.group(2)
        n = " ".join(n.split(" ")[:2]) if n.startswith(("Mr ", "Mrs ", "Ms ", "Dr ")) else n.split(" ")[0]
        n = re.sub(r"'s?$|'$", "", n)
        if n in 名 and n not in 人:
            人[n] = _F(m.group(1))
    if len(人) != 2 or len(_數位55(全)) != 4 or _數位55(問):
        return _拒("兩組平均：人數讀不出或有多餘數字")
    值 = {名[i]: _F(均[i].group(3)) * 人[名[i]] for i in range(2)}
    md = re.search(rf"(?i)\bhow many more {X}s? .*?\bin {組RX} .*?\bthan (?:in )?{組RX}", 問)
    if md:
        a = re.sub(r"'s?$|'$", "", " ".join(md.group(1).split(" ")[:2]) if md.group(1).startswith(("Mr ", "Mrs ", "Ms ", "Dr ")) else md.group(1).split(" ")[0])
        b = re.sub(r"'s?$|'$", "", " ".join(md.group(2).split(" ")[:2]) if md.group(2).startswith(("Mr ", "Mrs ", "Ms ", "Dr ")) else md.group(2).split(" ")[0])
        if a not in 值 or b not in 值 or a == b:
            return _拒("兩組平均：問句組名對不上")
        v = 值[a] - 值[b]
        if v <= 0:
            return _拒("兩組平均：差為負")
        return _ok(v, [f"短句：{k} {X}＝{值[k]}" for k in 值] + [f"所求：{值[a]}−{值[b]}＝{v}"])
    if re.search(rf"(?i)\bhow many {X}s?\b.*\b(?:in total|altogether|in all|total|both)\b", 問):
        v = sum(值.values())
        return _ok(v, [f"短句：{k} {X}＝{值[k]}" for k in 值] + [f"所求：合計＝{v}"])
    return _拒("兩組平均：問句型不收")


def 追趕天數(q):
    """手拆（train-1852）：Kameron has 100 kangaroos｜Bert has 20｜問 in how many more days will Bert have the same number as Kameron does now if he buys … 2 new kangaroos per day
    → (100−20)÷2＝40。分歧：「追到對方現在的量」＝差÷每天增加量，沒有族。
    綁定：恰兩人各 has N X；問句 (In) how many (more) days will B have the same number of X as A (does now|has now) if he buys/gets/adds R (new) X per day/a day；
    A 的量 > B；全題只有這 3 個數；答要正整數。"""
    t = 正48(q.replace("’", "'"))
    s = _句們50(t)
    if len(s) < 2:
        return None
    全 = " ".join(s[:-1])
    問 = s[-1]
    m = re.fullmatch(r"(?i)in how many (?:more )?days will ([A-Z][a-z]+) have the same (?:number|amount) of ([a-z]+) as ([A-Z][a-z]+) (?:does|has|have) now if (?:he|she|they|\1) (?:buys|gets|adds|collects|receives|buy|get|add)(?: [a-z]+)*? (?:at )?(?:the )?(?:same )?(?:rate of )?(\d+(?:\.\d+)?) (?:new )?([a-z]+) (?:per|a|each) day\?", 問)
    if not m:
        return None
    B, X, A = m.group(1), _幹(m.group(2)), m.group(3)
    if _幹(m.group(5)) != X:
        return _拒("追趕天數：每天增加的物不同")
    帳 = {k: _F(n) for k, n, x in re.findall(r"\b([A-Z][a-z]+) has (\d+(?:\.\d+)?) ([a-z]+)\b", 全) if _幹(x) == X}
    if set(帳) != {A, B} or len(_數位55(全)) != 2:
        return _拒("追趕天數：兩人的量讀不出")
    if re.search(_交易擋55, 全) or re.search(_倍擋55, 全):
        return _拒("追趕天數：有擋詞")
    R = _F(m.group(4))
    v = (帳[A] - 帳[B]) / R
    if v <= 0 or v.denominator != 1:
        return _拒("追趕天數：天數不是正整數")
    return _ok(v, [f"短句：{A} {帳[A]}、{B} {帳[B]}", f"每天 +{R}", f"所求：({帳[A]}−{帳[B]})÷{R}＝{v}"])


def 扣薪(q):
    """手拆（train-3443）：makes $30/hour and works 18 hours per week｜pay is docked $5 each time she's late｜late 3 times this week｜問 how much does she get paid
    → 30×18＝540；−5×3＝525。分歧：「每次扣 D × 次數」從時薪×工時裡扣，沒有族。
    綁定：一個時薪 R（/hour、an hour、per hour）、一個每週工時 H（works H hours per/a week）、一句 docked／fined／deducted D each time …、次數 K（late K times）；全題只有這 4 個數；問 how much … get paid／earn／make。"""
    t = 正48(q.replace("’", "'"))
    t = re.sub(r"(\d+(?:\.\d+)?)\s*(?:dollars? )?(?:an|per|a|/) ?hour\b", r"\1 per hour", t)
    p = _問48(t)
    if not p:
        return None
    陳, 問 = p
    全 = " ".join(陳)
    md = re.search(r"(?i)\b(?:docked|fined|deducted|penalized|charged) (\d+(?:\.\d+)?) (?:each|every|per) time\b", 全)
    if not md:
        return None
    if not re.search(r"(?i)\bhow much (?:money )?(?:does|did|will|would) .+? (?:get paid|earn|make|be paid|receive)\b", 問) or _數位55(問):
        return _拒("扣薪：問句型不收")
    mr = list(re.finditer(r"(\d+(?:\.\d+)?) per hour", 全))
    mh = list(re.finditer(r"(?i)\bworks? (\d+(?:\.\d+)?) hours (?:per|a|each|every) week\b", 全))
    mk = list(re.finditer(r"(?i)\b(?:was|is|were|came in|arrived) late (\d+) times\b", 全))
    if len(mr) != 1 or len(mh) != 1 or len(mk) != 1 or len(_數位55(全)) != 4:
        return _拒("扣薪：時薪／工時／次數不是各恰一個")
    if re.search(r"(?i)\b(?:overtime|tax|bonus|tip|commission)\b|%", 全):
        return _拒("扣薪：有擋詞")
    R, H, D, K = _F(mr[0].group(1)), _F(mh[0].group(1)), _F(md.group(1)), _F(mk[0].group(1))
    v = R * H - D * K
    if v < 0:
        return _拒("扣薪：結果為負")
    return _ok(v, [f"短句：{R}×{H}＝{R * H}", f"扣 {D}×{K}＝{D * K}", f"所求：{R * H}−{D * K}＝{v}"])


_說法們56 = (("價量帳", 價量帳), ("句型改寫56", 句型改寫56), ("週頻年量", 週頻年量), ("加班分段", 加班分段), ("每件屬性合計", 每件屬性合計),
            ("兩組平均乘數", 兩組平均乘數), ("追趕天數", 追趕天數), ("扣薪", 扣薪))
觸發詞["兩組平均乘數"] = {"average of"}
觸發詞["追趕天數"] = {"same number", "same amount"}
觸發詞["扣薪"] = {"docked", "fined", "deducted", "penalized"}
觸發詞["每件屬性合計"] = {"each", "with"}
觸發詞["週頻年量"] = {"year"}
觸發詞["加班分段"] = {"overtime"}
觸發詞["價量帳"] = {"$", "dollar", "dollars"}
觸發詞["句型改寫56"] = {"governor", "senator", "mayor", "president", "coach", "captain", "professor", "officer", "judge", "principal", "sergeant",
                   "general", "chef", "nurse", "pastor", "gave", "give", "gives", "same amount of time", "first term", "visited", "went to", "walked to",
                   "stopped by", "population", "drained", "removed", "spilled", "poured out", "leaked out", "taken out", "pumped out", "what total",
                   "is asked", "asks for", "ask for", "asks what", "next,", "finally,", "throws all", "gives all", "uses all", "eats all", "sells all",
                   "spends all", "shares all", "donates all", "puts all", "tosses all", ". if ", "if there", "be together", "years younger.", "years older."}
for _名, _族 in (("價量帳", "合計句"), ("句型改寫56", "單帳鏈"), ("週頻年量", "率乘量"), ("加班分段", "率乘量"), ("每件屬性合計", "合計句"),
                 ("兩組平均乘數", "加權平均"), ("追趕天數", "率乘量"), ("扣薪", "率乘量")):
    _說法族49[_名] = _族
    族來源.setdefault(_族, {}).setdefault("說法", []).append(_名)


def _可數非整53(q, r):
    """A1 第五十三任【改動】（主 agent 急件換數字卡：Sam 21 birds、Tom 4 more than half → 序列鏈 答 71/2）：
    問 how many X（X 不是單位詞、不是錢）而答案不是整數 → True（呼叫端改拒）。捨去體例（分裝除法帶【捨去】）不受影響：那種已經回整數。A1五十三=0 → 永遠 False。"""
    if os.environ.get("A1五十三") == "0" or not isinstance(r, dict) or r.get("status") != "ok":
        return False
    try:
        v = Fraction(str(r.get("value")))
    except Exception:
        return False
    if v.denominator == 1:
        return False
    m = re.search(r"(?i)\bhow many ([a-z]+)", q.split(". ")[-1] if "?" not in q else q[q.rfind(". ", 0, q.rfind("?")) + 1:])
    if not m:
        return False
    w = m.group(1).lower()
    # 量測單位（可以有小數）；A45.是單位 會把 換算.json 腳數語境的 bird 也算進去，不能用
    if re.fullmatch(r"(?:more|fewer|less|times|percent|square|cubic|of|total|hours?|minutes?|seconds?|days?|weeks?|months?|years?|miles?|meters?|metres?|"
                    r"kilometers?|km|feet|foot|inch(?:es)?|yards?|pounds?|ounces?|grams?|kilograms?|kg|liters?|litres?|gallons?|quarts?|pints?|cups?|"
                    r"tablespoons?|teaspoons?|acres?|degrees?|dollars?|cents?|calories?|points?|laps?|ml|lbs?|oz)", w):
        return False
    return True


_時RX53 = r"today|yesterday|tomorrow|tonight|this (?:morning|afternoon|evening|week|month|year)|last (?:night|week|month|year)|next (?:week|month|year)"


def _問時不在53(q):
    """A1 第五十三任【改動】：問句點的時段（tomorrow）前文完全沒出現、前文卻有別的時段（yesterday／today）→ True（換時點，呼叫端改拒）。A1五十三=0 → False。"""
    if os.environ.get("A1五十三") == "0":
        return False
    s = _句們50(q)
    if len(s) < 2:
        return False
    問時 = set(re.findall(rf"(?i)\b(?:{_時RX53})\b", s[-1].lower()))
    陳時 = set(re.findall(rf"(?i)\b(?:{_時RX53})\b", " ".join(s[:-1]).lower()))
    return bool(問時 and 陳時 and not (問時 & 陳時))


def _說法們57():
    """A1 第五十七任【新增】：說法放在 英文樣板_A1四十八.py（第五十六任說法之後才試）。A1五十七=0 → 全關。"""
    if os.environ.get("A1五十七") == "0":
        return ()
    try:
        import 英文樣板_A1四十八 as B
    except Exception:
        return ()
    for 名, _ in B.說法們:
        if 名 not in _說法族49:
            _說法族49[名] = B.族[名]
            觸發詞[名] = B.觸發[名]
            族來源.setdefault(B.族[名], {}).setdefault("說法", []).append(名)
    return B.說法們


def _說法們58():
    """A1 第五十八任【新增】：說法放在 英文樣板_A1四十九.py（第五十七任說法之後才試）。A1五十八=0 → 全關。"""
    if os.environ.get("A1五十八") == "0":
        return ()
    try:
        import 英文樣板_A1四十九 as C
    except Exception:
        return ()
    for 名, _ in C.說法們:
        if 名 not in _說法族49:
            _說法族49[名] = C.族[名]
            觸發詞[名] = C.觸發[名]
            族來源.setdefault(C.族[名], {}).setdefault("說法", []).append(名)
    return C.說法們


def _說法們59():
    """A1 第五十九任【新增】：說法放在 英文樣板_A1五十.py（第五十八任說法之後才試）。A1五十九=0 → 全關。"""
    if os.environ.get("A1五十九") == "0":
        return ()
    try:
        import 英文樣板_A1五十 as D
    except Exception:
        return ()
    for 名, _ in D.說法們:
        if 名 not in _說法族49:
            _說法族49[名] = D.族[名]
            觸發詞[名] = D.觸發[名]
            族來源.setdefault(D.族[名], {}).setdefault("說法", []).append(名)
    return D.說法們


def _說法們60():
    """A1 第六十任【新增】【句級】：說法放在 英文樣板_A1五十一.py（量帳／分裝帳；第五十九任說法之後才試）。A1六十=0 → 全關。"""
    if os.environ.get("A1六十") == "0":
        return ()
    try:
        import 英文樣板_A1五十一 as E
    except Exception:
        return ()
    for 名, _ in E.說法們:
        if 名 not in _說法族49:
            _說法族49[名] = E.族[名]
            觸發詞[名] = E.觸發[名]
            族來源.setdefault(E.族[名], {}).setdefault("說法", []).append(名)
    return E.說法們


def _問錢無錢59(q, 名=""):
    """A1 第五十九任【改動】（主 agent 急件：Sam had 6 quarters … spent 2 … How much money → 舊答 4）：問句問錢（how much money／in dollars／in cents），
    陳述卻完全沒有錢的量（沒有 $、dollar、cent、cost、price、pay…）→ 帳是件數（含硬幣個數），單帳族答的是件數 → 不答。硬幣換錢交 A1三十二 時序帳。A1五十九=0 → 舊路。"""
    if os.environ.get("A1五十九") == "0":
        return False
    s = re.split(r"(?<=[.!])\s+", q.strip())
    問 = s[-1]
    if not re.search(r"(?i)\bhow much money\b|\bin dollars\b|\bin cents\b", 問):
        return False
    陳 = re.sub(r"(?i)\bhow much money\b|\bin dollars\b|\bin cents\b", " ", q)      # 全題（含 If 子句／問句裡的 $80）扣掉問錢詞本身，都算陳述
    if re.search(r"(?i)\$|\b(?:dollars?|cents?|costs?|price[sd]?|pays?|paid|earn(?:s|ed)?|spen[dt]s?|sells?|sold|buys?|bought|worth|salary|wages?|money|allowance|bills?|purchases?|purchased|charges?|fee|tickets?)\b|\b(?:for|at) \d+(?:\.\d+)? (?:each|apiece|a piece|per)\b", 陳):
        return False
    # 硬幣（pennies／nickels／dimes／quarters）本身是錢：只有懂幣值的說法（名稱含「硬幣」）能答；件數帳的說法 → 不答
    if re.search(r"(?i)\b(?:penn(?:y|ies)|nickels?|dimes?|quarters?|coins?)\b", 陳):
        return "硬幣" not in 名
    return True


def 試(q):
    """英文樣板_A1三十三.試 尾端（A1四十六 之後）呼叫：回 (族名, 結果) 或 None。第四十九任起族名＝「族·說法」。"""
    if 全關():
        return None
    if not 全關49():
        for 名, f in 族們 + (() if 全關48() else 族們48) + (("價表合計", 價表合計), ("其餘分割", 其餘分割), ("分數鏈", 分數鏈), ("倍數總額平分", 倍數總額平分), ("硬幣帳", 硬幣帳)) + \
                (() if 全關50() else _說法們50) + (() if 全關51() else _說法們51) + (() if 全關52() else _說法們52) + (() if 全關53() else _說法們53) + \
                (() if 全關54() else _說法們54) + (() if 全關55() else _說法們55) + (() if 全關56() else _說法們56) + _說法們57() + _說法們58() + _說法們59() + _說法們60():
            族 = _說法族49[名]
            if f"--不要A1四十七{名}" in sys.argv or f"--不要A1四十七{族}" in sys.argv or not 觸發(名, q):
                continue
            try:
                r = f(q)
            except Exception:
                r = None
            if r is not None and r.get("status") == "ok" and _問錢無錢59(q, 名):
                r = _拒("問錢，題目卻沒有錢的量（硬幣個數／物件數）→ 換不了，不答")
            if r is not None and _可數非整53(q, r):
                r = _拒("可數物算出非整數（關係／方程解出的量；判斷紀錄 12-04 11:0x 第 1 件）")
            if r is not None and r.get("status") == "ok" and _問時不在53(q):
                r = _拒("問句的時段前文沒出現（換時點）")
            if r is not None:
                return f"{族}·{名}", r
        try:
            return 包數缺量(q)       # A1 第五十一任：全部說法都拒 → 缺資訊題回帶 缺量標記 的拒答（不是答案）
        except Exception:
            return None
    for 名, f in 族們:
        if f"--不要A1四十七{名}" in sys.argv or not 觸發(名, q):
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return 名, r
    if 全關48():
        return None
    for 名, f in 族們48:
        if f"--不要A1四十七{名}" in sys.argv or not 觸發(名, q):
            continue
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
