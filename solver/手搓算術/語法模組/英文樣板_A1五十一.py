# -*- coding: utf-8 -*-
r"""A1 第六十任【新增】【句級】：外池拒答大群（多步主鏈：一個量從起點經過幾次增減到末量，未知的那一格可以在起點、中間某一步或末量）。

做法（主 agent 12-04 23:3x 句級；使用者 12-04 23:3x「and 很多時候是等價的主詞省略句子」）：
  一種句子一個讀法，讀出來的東西都記進同一本「量帳」（_帳），問句另外讀，最後才從帳上解。
  句讀法：起點句（P had N X｜There were N X in L｜P had some X｜A tape was N meters long…）、
          增減句（P lost N｜found N｜sold 1/2 of …｜N girls came in｜some more arrived｜his dad gave him N…）、
          末量句（If he had N after that｜There are now N X｜leaving him with N X｜kept N for herself…）。
  問句讀法：問起點（at first／to begin with／originally…）、問某一步（how many did she cut／customers left）、問末量（how many … now／left）。
  解法：帳是一串仿射步（＋a／−a／×k），未知數恰一個 → 用末量方程解。
掛法：英文樣板_A1四十七.試 尾端 `_說法們60()`（第五十九任說法之後；前面全部說法都拒時才試）。
開關：環境變數 A1六十=0 全關（回第五十九任）；--不要A1四十七<說法名或族名> 關單一說法。
綁定：讀不懂的子句只要帶數字就整題不答；別人（非帳主）做的動作只收「gave him／brought」「bought … from him」兩種；
      題目每個數都要進帳；未知數恰一個；解出來要 > 0、可數物要整數。
"""
import os, re, sys
from fractions import Fraction
import 英文樣板_A1四十九 as C

_我 = "A1線第六十任"
_ok, _拒 = C._ok, C._拒


def 全關60():
    return os.environ.get("A1六十") == "0"


def _同(a, b):
    def f(w):
        w = w.lower()
        return w[:-3] + "f" if w.endswith("ves") and len(w) > 4 else w
    return C._同(a, b) or C._同(f(a), f(b))


_N = r"\d+(?:\.\d+)?(?:/\d+)?"
_代 = {"he", "she", "they", "it", "we", "i", "you"}
_人群 = {"children", "kids", "people", "students", "persons", "customers", "visitors", "guests", "passengers", "friends", "players", "kid", "child",
        "person", "student", "customer", "visitor", "guest", "passenger"}
_人子 = {"girls", "boys", "men", "women", "adults", "kids", "children", "people", "girl", "boy", "adult", "kid", "child"}

# 增減動詞（過去式／現在式／原形 → 方向 +1／−1）；cut 要看 off（cut off＝減，cut … from＝加）
_增 = {"found": "find", "finds": "find", "find": "find", "got": "get", "gets": "get", "get": "get", "bought": "buy", "buys": "buy", "buy": "buy",
      "received": "receive", "receives": "receive", "receive": "receive", "picked": "pick", "picks": "pick", "pick": "pick",
      "earned": "earn", "earns": "earn", "earn": "earn", "won": "win", "wins": "win", "win": "win", "collected": "collect", "collects": "collect",
      "collect": "collect", "added": "add", "adds": "add", "add": "add", "stacked": "stack", "stacks": "stack", "stack": "stack",
      "stored": "store", "stores": "store", "store": "store", "arrived": "arrive", "arrive": "arrive", "arrives": "arrive",
      "joined": "join", "join": "join", "joins": "join", "came in": "come in", "come in": "come in", "got on": "get on", "get on": "get on"}
_減 = {"lost": "lose", "loses": "lose", "lose": "lose", "gave away": "give", "gives away": "give", "give away": "give", "gave": "give", "gives": "give",
      "give": "give", "sold": "sell", "sells": "sell", "sell": "sell", "spent": "spend", "spends": "spend", "spend": "spend",
      "ate": "eat", "eats": "eat", "eat": "eat", "used": "use", "uses": "use", "use": "use", "threw away": "throw", "throws away": "throw",
      "throw away": "throw", "donated": "donate", "donates": "donate", "donate": "donate", "deleted": "delete", "deletes": "delete", "delete": "delete",
      "broke": "break", "breaks": "break", "break": "break", "left": "leave", "leave": "leave", "got off": "get off", "get off": "get off",
      "drank": "drink", "drinks": "drink", "drink": "drink", "got rid of": "rid", "get rid of": "rid", "got rid": "rid", "get rid": "rid",
      "disappeared": "disappear", "disappear": "disappear", "removed": "remove", "remove": "remove", "took out": "take out", "take out": "take out",
      "cut off": "cut off", "cuts off": "cut off"}
_問動 = dict(_增, **{"cut": "cut", "cuts": "cut", "sell": "sell"})
_動RX = "|".join(sorted({*map(re.escape, _增), *map(re.escape, _減), "cut", "cuts"}, key=len, reverse=True))
_動單 = {w for k in (*_增, *_減) for w in [k.split()[0]]} | {"came", "went", "were", "was", "brought", "cut", "is", "are"}
_起標 = r"at first|to begin with|to start with|in the beginning|at the beginning|originally|initially|at the start|earlier|before"
_末標 = r"after that|in the end|at the end|now|left|still|then|altogether|after|ended"


def _正(q):
    t = re.sub(r"\$\s?(\d[\d,]*(?:\.\d+)?)", r"\1 dollars", q)      # $2 → 2 dollars（C._t 會把 $ 拿掉，錢的單位就不見了）
    t = C._t(t)
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    t = re.sub(r"(?<=\d), (?=\d{3}\b)", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


class _帳:
    """量帳：起點（值或未知）→ 一串步（＋a／−a／×k，a 可以未知）→ 末量（值或未知）。未知數恰一個。"""
    def __init__(self):
        self.起 = None            # Fraction｜"x"
        self.步 = []              # (符號 +1/-1/"×", 量 Fraction|"x"|("前", k), 動詞原形, 原文)
        self.末 = None            # Fraction
        self.物 = None            # 帳的物名（可無）
        self.主 = None            # 帳主（人名小寫／代名詞／地點）
        self.地 = None            # There were N X in the L 的 L
        self.用 = []              # 用掉的數字 span（在正規化後全文裡）


_停 = {"in", "on", "at", "to", "for", "from", "of", "with", "that", "and", "but", "the", "a", "an", "his", "her", "their", "left", "after", "now", "still",
      "today", "yesterday", "this", "last", "into", "when", "while", "if", "so", "as", "then", "before", "during", "by", "away", "initially", "earlier",
      "originally", "first", "altogether", "total", "totally", "did", "does", "do", "were", "was", "are", "is", "had", "has", "have", "will", "would",
      "there", "he", "she", "they", "it", "more", "new", "extra", "some", "them", "him", "back", "home", "up", "down", "out", "off", "each", "every",
      "can", "could", "should", "must", "might", "may", "be", "been", "i", "you", "we", "need", "needed", "plus", "will", "would", "isn't", "not"}


def _頭(s):
    """數量後面的名詞片語 → 中心詞（story books → books；bales of hay → bales；beanie babies to her cousin → babies）。沒有名詞 → None。"""
    w = []
    for x in re.findall(r"[a-z]+|[^a-z\s]", (s or "").lower()):
        if not re.fullmatch(r"[a-z]+", x) or x in _停 or x in _動單 or (w and x.endswith("ing") and len(x) > 5):
            break
        w.append(x)
    return w[-1] if w and len(w) <= 3 else None


def _物合(x, 帳物):
    if x:
        x = x.split()[-1]
    if x and x.lower() in _停:
        return True
    if not x or not 帳物:
        return True
    if _同(x, 帳物):
        return True
    # girls／boys 記進 children 帳＝上下位混記：使用者規則六 卡（場所帳-52）期望拒 → 不收（判斷紀錄 12-05 A1 六十）
    return x.lower() in {"of", "them", "more", "new", "in", "from", "to", "at", "on", "for", "pieces", "piece", "away"}


_主RX = r"(?P<s>[A-Z][a-z]+(?:'s [a-z]+)?|[Aa]n? [a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Ii]t|[Ww]e|I|[Yy]ou|[Tt]he [a-z]+|[Hh]is [a-z]+|[Hh]er [a-z]+|[Tt]heir [a-z]+|[a-z]+'s [a-z]+)"


def _是主(s, 帳):
    """s 這個主詞是不是帳主（人名、代名詞、the team／they 這種群體都算帳主一方）。"""
    if not s:
        return True
    sl = s.lower()
    if sl in _代 or sl in ("the team", "the group", "the class", "the store", "the shop", "the bakery"):
        return True
    if 帳.主 and sl == 帳.主:
        return True
    if 帳.主 in _代 or 帳.主 is None:
        return bool(re.fullmatch(r"[a-z]+", sl)) and s[0].isupper()   # 帳主是代名詞時，第一個人名就是他
    return False


def _他人(s, 帳):
    """主詞是帳主的親友（his dad／Baker's friend／her mom）→ True。"""
    return bool(s) and bool(re.fullmatch(r"(?:his|her|their|[a-z]+'s) (?:dad|father|mom|mother|son|daughter|brother|sister|friend|grandma|grandpa|aunt|uncle|cousin|neighbor|teacher)", s.lower()))


def _量(m, 全, 偏):
    """量字串 → Fraction｜'x'｜('前', k)｜('分', k)。並記 span。"""
    a = m.group("amt")
    if a is None:
        return None
    a = re.sub(r"^another ", "", a.strip().lower())
    if re.fullmatch(r"(?:some|some more|more|several|a few|some of the [a-z]+|some of them)", a):
        return "x"
    mm = re.fullmatch(rf"({_N}) that amount", a)
    if mm:
        return ("前", Fraction(mm.group(1)))
    mm = re.fullmatch(rf"({_N}) of (?:his|her|their|its|the|them|it)(?: [a-z]+(?: [a-z]+)?)?", a)
    if mm and "/" in mm.group(1):
        return ("分", Fraction(mm.group(1)))
    mm = re.fullmatch(rf"({_N})(?: more| of them| of the [a-z]+| of (?:his|her|their) [a-z]+)?", a)
    if mm:
        return Fraction(mm.group(1))
    return None


def _讀子句(c, 帳, 第一, 標, 問起=False):
    """一個子句 → 記進帳。回 True＝讀懂；None＝沒數也沒動作（背景，略過）；False＝看不懂（帶數字）。標＝這句有沒有末量標記詞。
    問起＝問句問起點：起點句只收 had／has／started with（bought／baked 這時是增減步，不是起點）。"""
    c = c.strip(" ,.;")
    c = re.sub(r"^(?:[Ii]f|[Tt]hen|[Ss]o|[Aa]nd|[Bb]ut|[Nn]ow,?|[Tt]oday|[Yy]esterday)\s+", "", c)
    c = re.sub(r"^(?:[Ii]f|[Tt]hen)\s+", "", c)
    有數 = bool(re.search(rf"(?<![\w/]){_N}(?![\w/])", c))
    # ── 起點句 ──
    起動 = r"had|has|have|started with|starts with|had made|had grown|had saved" + ("" if 問起 else r"|made|raised|grew|planted|collected|memorized|bought|baked|picked|received|was given")
    m = re.fullmatch(rf"{_主RX} (?:only |still |now )?(?:{起動}) "
                     rf"(?P<amt>{_N}|some|several|a lot of|a large collection of|many|a box of {_N}|a bag of {_N}) (?:(?:new|old|extra|fresh) )?(?P<x>[a-z]+)(?P<r>.*)", c)
    if m and not re.search(rf"\b(?:{_末標.replace('altogether|', '')})\b", m.group("r") + " " + 標.replace("altogether", "")) and (第一 or re.search(rf"\b(?:{_起標})\b", m.group("r"))):
        if 帳.起 is not None:
            return False
        if re.search(rf"\b(?:{_動RX})\b", m.group("r")) or re.search(r"\band\b.*\d", m.group("r")):
            return False
        if m.group("s").lower() in ("the team",) or not re.fullmatch(r"(?:\s(?:in|on|at|for|from|to|of)\b[^\d]*)?(?:\s(?:" + _起標 + r"))?\s*", m.group("r") or ""):
            if re.search(r"\d", m.group("r")):
                return False
        a = m.group("amt").replace("a box of ", "").replace("a bag of ", "")
        帳.起 = Fraction(a) if re.fullmatch(_N, a) else "x"
        帳.物 = _頭(m.group("x") + m.group("r")) or m.group("x")
        if 帳.主 is None:
            帳.主 = m.group("s").lower()
        return True
    m = re.fullmatch(rf"[Tt]here (?:are|were|was|is) (?P<amt>{_N}|some) (?:(?:new|old) )?(?P<x>[a-z]+(?: [a-z]+)?)(?: of [a-z]+)?(?: (?:in|on|at) (?:the |a |his |her )?(?P<l>[a-z]+(?: [a-z]+)?))?(?: totally| in total| total)?", c)
    if m and 第一 and not re.search(r"\b(?:now|left)\b", c + " " + 標):
        if 帳.起 is not None:
            return False
        帳.起 = Fraction(m.group("amt")) if m.group("amt") != "some" else "x"
        帳.物, 帳.地, 帳.主 = m.group("x").split()[-1], m.group("l"), (m.group("l") or "there")
        return True
    m = re.fullmatch(rf"(?:[Aa]|[Tt]he|[Hh]is|[Hh]er|[A-Z][a-z]+'s) (?P<x>[a-z]+) (?:was|is) (?P<amt>{_N}) (?P<u>[a-z]+) long(?P<init> initially| at first| originally)?", c)
    if m and (第一 or m.group("init")) and 帳.起 is None:
        帳.起, 帳.物, 帳.主 = Fraction(m.group("amt")), m.group("u"), (帳.主 or "it")
        帳.地 = m.group("x")
        return True
    m = re.fullmatch(r"[Aa] group (?:was|were) (?:sitting|standing|waiting) (?:at|in|on) (?:a |the )?[a-z ]+", c)
    if m and 第一:
        帳.起, 帳.物, 帳.主 = "x", "people", "they"
        return True
    # ── 末量句 ──
    末 = None
    for rx in (rf"{_主RX}? ?(?:only |still |now |then )*(?:had|has|have|ended (?:up )?with|was left with|is left with|ends with) (?:only )?(?P<amt>{_N})(?: (?:new )?(?P<x>[a-z]+(?: [a-z]+)?))?(?: of [a-z]+)?(?: (?:left|after that|in the end|at the end|now|in (?:his|her|their) [a-z]+|at (?:the|his|her) [a-z]+(?: [a-z]+)?|to take back home))*",
               rf"[Tt]here (?:are|were|was|is) (?:now |only |still )?(?P<amt>{_N})(?: (?P<x>[a-z]+(?: [a-z]+)?))?(?: of [a-z]+)?(?: (?:left|now|altogether|in the end))*(?: (?:in|on|at) (?:the |a )?[a-z]+(?: [a-z]+)?)?(?: now| in the end| at the end)?",
               rf"leaving (?:him|her|them|it) with (?P<amt>{_N})(?: (?P<x>[a-z]+))?",
               rf"{_主RX}? ?kept (?P<amt>{_N})(?: (?P<x>[a-z]+))? for (?:himself|herself|themselves)",
               rf"(?P<amt>{_N}) of them (?:remain|remained|are left|were left)",
               rf"(?:[Tt]he|[Hh]is|[Hh]er) (?P<x0>[a-z]+) (?:is|was) (?:now )?(?P<amt>{_N}) (?P<x>[a-z]+) long(?: now)?"):
        m = re.fullmatch(rx, c)
        if m and (帳.起 is not None or 帳.步):
            if "s" in m.groupdict() and m.group("s") and not _是主(m.group("s"), 帳) and m.group("s").lower() != "there":
                return False
            if not _物合(m.groupdict().get("x"), 帳.物):
                return False
            末 = Fraction(m.group("amt"))
            帳.末物 = m.groupdict().get("x")
            break
    if 末 is not None:
        if 帳.末 is not None:
            return False
        帳.末 = 末
        return True
    # ── 增減句 ──
    amtRX = rf"(?P<amt>{_N} that amount|{_N}/\d+ of (?:his|her|their|its|the|them|it)(?: [a-z]+(?: [a-z]+)?)?|{_N} of (?:his|her|their|its|the|them|it)(?: [a-z]+(?: [a-z]+)?)?|another {_N}|{_N}(?: more)?|some(?: more)?(?: of (?:the [a-z]+|them))?|more|several|a few)(?![a-z%])(?! percent)"
    m = re.fullmatch(rf"(?:{_主RX} )?(?:also |then |only |just )?(?P<v>{_動RX}|cut|cuts|brought|brings)(?: away)? (?P<him>him |her |them )?{amtRX}(?P<x>(?: [a-z]+(?: [a-z]+)?)?)(?P<r>.*)", c)
    if m is None:
        m = re.fullmatch(rf"{amtRX}(?: (?:new |more )?(?P<x>[a-z]+))? (?P<v>came in|got on|arrived|joined|left|got off)(?P<r>.*)", c)
        if m and not _物合(m.group("x"), 帳.物):
            return False
    if m is None:
        return None if not 有數 and not re.search(rf"\b(?:some|more|several)\b", c) else (None if not re.search(rf"\b(?:{_動RX})\b", c) and not 有數 else False)
    gd = m.groupdict()
    v = m.group("v")
    s = gd.get("s")
    r = c[m.end("amt"):]
    if re.search(rf"(?<![\w/]){_N}(?![\w/])", r):
        return False
    if v in ("brought", "brings"):
        if not _他人(s, 帳):
            return False                         # 帳主自己 brought（帶去學校）方向不明 → 不答
        號 = +1
    elif v in ("cut", "cuts"):
        if not re.search(r"\bfrom\b", r):
            return False
        號 = +1
    else:
        號 = +1 if v in _增 else -1
    if 帳.末 is not None:
        return False                             # 末量之後還有動作（After some left he still had 5. Then he got 99…）→ 中途核對點，不答
    if gd.get("him") and _是主(s, 帳) and not _他人(s, 帳) and re.search(r"\bmore\b", m.group("amt")):
        return False                             # Barbara gave him 7 more（帳主 gave him … more：給出還是收到說不清）→ 不答
    if gd.get("him"):                          # his dad gave him 10 → 加；P gave her N → 給別人，減
        if _他人(s, 帳) and v in ("gave", "gives") or (s and not _是主(s, 帳) and v in ("gave", "gives")):
            號 = +1
        elif not _是主(s, 帳):
            return False
    elif s and not _是主(s, 帳):
        if 帳.地 and (re.search(rf"\b{re.escape(帳.地.split()[-1])}\b", r) or v in ("cut", "cuts")):
            pass                                 # 地點帳：別人往這個地方放／拿（Keith stacked more bales in the barn）
        elif 號 == +1 and re.search(r"\bfrom (?:him|her|them)\b", r):
            號 = -1                              # Baker's friend bought 137 cakes from him → 帳主減
        elif _他人(s, 帳) and v == "brought" and not re.search(r"\bto [A-Z]", r):
            號 = +1
        else:
            return False
    if 帳.物 and not _物合(_頭(c[m.end("amt"):]), 帳.物):
        return False
    if 帳.主 is None and s:
        帳.主 = s.lower()
    a = _量(m, c, 0)
    if a is None:
        return False
    if isinstance(a, tuple) and a[0] == "分":
        帳.步.append(("×", 1 - a[1] if 號 < 0 else 1 + a[1], v, c))
        return True
    帳.步.append((號, a, v, c))
    return True


def _子句們(s):
    """一句 → 子句：and／but／then／leaving 接新動作就切（使用者 12-04 23:3x：and＝主詞省略句）；After／As／When 子句前置也切。"""
    s = s.strip().rstrip(".")
    out = []
    m = re.match(rf"(?i)^(?:after|as|when|while|by) (.+?)(?:,\s*| (?=(?:he|she|they|[a-z]+) (?:had|has|still|only|got|now)\b))(.+)$", s)
    if m:
        前 = m.group(1)
        mm = re.match(r"(?i)(finding|collecting|buying|selling|losing|eating|using|picking|deleting) (.+)", 前)
        if mm:
            字 = {"finding": "found", "collecting": "collected", "buying": "bought", "selling": "sold", "losing": "lost", "eating": "ate", "using": "used",
                 "picking": "picked", "deleting": "deleted"}[mm.group(1).lower()]
            前 = f"{字} {mm.group(2)}"
        elif re.fullmatch(r"(?i)(?:finishing|the sale|that|a while|lunch|dinner|the game|they were [a-z ]+|[a-z]+ing [a-z ]*)", 前) and not re.search(r"\d|\bsome\b", 前):
            前 = ""
        out += ([前] if 前 else []) + _子句們(m.group(2))
        return out
    parts = re.split(rf",? (?:and then|and|but|then|,) (?=(?:(?:he|she|they|it|his \w+|her \w+|[A-Z][a-z]+) )?(?:also |then |only )?(?:{_動RX}|cut|cuts|brought|there|had|has|was|were)\b|{_N} [a-z]+ (?:came in|got on|arrived|joined|left|got off)\b)"
                     rf"|,? (?=leaving (?:him|her|them|it) with)", s)
    return [p for p in parts if p and p.strip()]


def _讀問(問, 帳):
    """問句 → ('起',)｜('末',)｜('步', 方向)。讀不懂 → None。"""
    q = re.sub(r"\s+\?$", "?", 問.strip())
    if re.search(r"(?i)\b(?:about|approximately|more .* than|difference|each|per|every)\b", q):
        return None
    if re.search(rf"(?<![\w/]){_N}(?![\w/])", q):
        return None
    if not re.match(r"(?i)(?:how|what)\b", q):
        return None
    物 = _頭(re.sub(r"(?i)^how (?:many|much) (?:(?:new|more|whole) )?", "", q)) if re.match(r"(?i)how (?:many|much) ", q) else None
    if 物 and 帳 is not None and not _物合(物, 帳.物) and not (帳.地 and _同(物, 帳.地.split()[-1])):
        return None
    名 = re.search(r"\b(?:did|does|do|will|would|can|could) ([A-Z][a-z]+)\b", q)
    if 名 and 帳 is not None and not _是主(名.group(1), 帳) and not (帳.主 or "").startswith(("a ", "an ", "the ")):
        return None                              # 問的是別人（Leo gave 4 to Nina. How many does Nina have?）→ 不答
    if re.search(r"(?i)\b(?:to start with|to begin with|at first|originally|initially|in the beginning|at the start|(?:did|does|do) (?:[A-Z][a-z]+|he|she|they) (?:begin|start) with|started with)\b", q):
        return ("起",)
    if re.match(r"(?i)what (?:is|was) (?:his|her|their) (?:weekly |monthly |daily )?(?:allowance|budget|salary)\b", q):
        return ("起",)
    mx = re.match(rf"(?i)how (?:many|much)(?: [a-z]+){{0,3}}? (?:did|does|do|will|would|had|has|have)(?: (?P<s>[A-Z][a-z]+(?: and [A-Z][a-z]+)?|he|she|they|it|the [a-z]+))? (?P<v>{_動RX}|cut|store|stack)\b(?P<r>.*)\?$", q)
    if mx is None:
        mx = re.match(rf"(?i)how many(?: (?!are\b|were\b|is\b|was\b)[a-z]+){{0,2}}? (?P<v>came in|got on|arrived|joined|left|got off|disappeared|were (?:lost|sold|eaten|used))\b(?P<r>.*)\?$", q)
    if mx:
        v = mx.group("v").lower().replace("were ", "")
        if v in ("cut", "store", "stack", "stored", "stacked"):
            return ("步", +1)
        if v in _增:
            return ("步", +1)
        if v in _減:
            return ("步", -1)
        return None
    if re.match(r"(?i)how (?:many|much)(?: [a-z]+){0,3}? (?:does|did|will|would|do) (?:[A-Z][a-z]+|he|she|they|the [a-z]+) (?:still )?have(?: now| left| in the end)?\?$", q) or \
            re.match(r"(?i)how long is (?:his|her|the) [a-z]+ now\?$", q) or \
            re.match(r"(?i)how many(?: [a-z]+)? (?:are|were) (?:there )?(?:left|now)(?: in the [a-z]+)?\?$", q):
        return ("末",)
    return None


def _解(帳, 問型):
    """仿射：值＝α·x＋β。"""
    α, β = (Fraction(1), Fraction(0)) if 帳.起 == "x" else (Fraction(0), 帳.起)
    未 = 1 if 帳.起 == "x" else 0
    前量 = None
    過程 = [f"起點 {'x' if 帳.起 == 'x' else 帳.起}"]
    隱 = None
    for 號, a, v, c in 帳.步:
        if 號 == "×":
            α, β = α * a, β * a
            過程.append(f"{v} → ×{a}")
            前量 = None
            continue
        if isinstance(a, tuple):            # half that amount
            if 前量 is None or 前量 == "x":
                return None
            a = 前量 * a[1]
        if a == "x":
            未 += 1
            隱 = 號
            α += 號
            過程.append(f"{v} {'+' if 號 > 0 else '−'}x")
        else:
            β += 號 * a
            過程.append(f"{v} {'+' if 號 > 0 else '−'}{a}")
        前量 = a
    if 問型[0] == "末":
        if 未 or 帳.末 is not None or 帳.起 is None:
            return None
        v = β
    else:
        if 帳.末 is None:
            return None
        if 未 == 0 and 問型[0] == "步" and 帳.起 != "x":
            # 隱含的一步（Paige raised 15 goldfish … Now she has 4 left. How many disappeared?）：只有起點和末量、沒有別的步
            if 帳.步:
                return None
            差 = 帳.末 - β
            if (差 > 0) != (問型[1] > 0) or 差 == 0:
                return None
            過程.append(f"隱含一步 ＝ |{帳.末}−{β}|")
            return abs(差), 過程
        if 未 != 1 or α == 0:
            return None
        if 問型[0] == "起" and 帳.起 != "x":
            return None
        if 問型[0] == "步" and (帳.起 == "x" or 隱 != 問型[1]):
            return None
        x = (帳.末 - β) / α
        過程.append(f"末量 {帳.末} ＝ {α}·x＋{β} → x＝{x}")
        v = x
    if v <= 0:
        return None
    # 中途量不能是負的（3 roses, threw away 5 → 中途 −2；使用者規則十一 反-中途負 → 拒）
    x值 = v if 問型[0] != "末" else None
    cur = x值 if 帳.起 == "x" else 帳.起
    前 = None
    for 號, a, _, _ in (帳.步 if cur is not None else []):
        if 號 == "×":
            cur = cur * a
        else:
            if isinstance(a, tuple):
                a = 前 * a[1]
            a = x值 if a == "x" else a
            cur = cur + 號 * a
            前 = a
        if cur < 0:
            return None
    return v, 過程


_非名60 = {"The", "A", "An", "There", "If", "After", "As", "When", "While", "Then", "Now", "He", "She", "They", "It", "We", "I", "You", "His", "Her",
         "Their", "Its", "Our", "My", "On", "In", "At", "During", "Before", "Today", "Yesterday", "Later", "So", "But", "And", "How", "What", "Mr",
         "Mrs", "Ms", "Dr", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday", "One", "Some", "All", "Each", "Every",
         "Lake", "Christmas", "Halloween", "Easter", "Facebook", "This", "That", "These", "Those", "Of", "For", "With", "By", "To", "From", "Mom", "Dad"}


def 量帳(q):
    """【句級】量帳：起點句／增減句／末量句各一個讀法記進同一本帳，問句另讀，再解未知。
    手拆（asdiv-nluds-0695）：Blithe has a lot of toys（起＝x）｜lost 6（−6）｜found 9 in his closet（＋9）｜had 43 after that（末 43）
      → x−6＋9＝43 → x＝40。分歧：程式沒有「起點未知」的帳（a lot of／some 當起點），and 後的 found 9 主詞省略。
    手拆（svamp-chal-866）：sold some books（−x）｜leaving him with 27（末）｜If he had 136 initially（起，句子在後面也算起點）→ 136−x＝27 → 109。"""
    if 全關60():
        return None
    t = _正(q)
    句們 = C._句(t)
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    陳句 = 句們[:-1]
    m = re.match(r"(?i)(?:if|after) (.+?),\s*((?:then )?(?:how|what)\b.+)$", 問)
    if m:
        陳句 = 陳句 + [m.group(1)]
        問 = m.group(2)
    m = re.match(r"(?i)((?:how|what)\b.+?),? if (.+?)\?$", 問)
    if m:
        陳句 = 陳句 + [m.group(2)]
        問 = m.group(1) + "?"
    m = re.match(r"(?i)(.+?), (how (?:many|much)\b.+)$", 問)
    if m and not re.match(r"(?i)how\b", 問):
        陳句 = 陳句 + [m.group(1)]
        問 = m.group(2)
    if not 問.endswith("?") and not re.match(r"(?i)(?:how|what)\b", 問):
        return None
    if re.search(r"(?i)\band\b.*\band\b", 問):
        return None
    帳 = _帳()
    # 先讀有起點標記的句子（If he had 136 books initially 可在任何位置），再照順序讀其餘
    子們 = []
    for s in 陳句:
        標 = " ".join(re.findall(rf"(?i)\b(?:{_末標})\b", s))
        for c in _子句們(s):
            子們.append((c, 標))
    起標子 = [i for i, (c, _) in enumerate(子們) if re.search(rf"(?i)\b(?:initially|earlier|at first|originally|in the beginning)\b", c)]
    順 = 起標子 + [i for i in range(len(子們)) if i not in 起標子]
    第一 = True
    讀了 = 0
    問起 = _讀問(問, None) == ("起",)
    for i in 順:
        c, 標 = 子們[i]
        r = _讀子句(c, 帳, 第一 and 帳.起 is None, 標, 問起)
        if os.environ.get("A60除錯"):
            print("  子句", repr(c), "→", r, "| 起", 帳.起, "步", [(a, b) for a, b, _, _ in 帳.步], "末", 帳.末, "主", 帳.主, "物", 帳.物, "| 問", 問)
        if r is False:
            return None
        if r:
            讀了 += 1
            if 帳.起 is not None:
                第一 = False
        elif r is None and 帳.起 is None and re.search(r"\d", c):
            return None
    問型 = _讀問(問, 帳)
    if not 問型:
        return None
    陳文 = " ".join(陳句)
    問頭 = _頭(re.sub(r"(?i)^how (?:many|much) (?:(?:new|more) )?", "", 問)) if re.match(r"(?i)how (?:many|much) ", 問) else None
    if 問頭 and not re.search(rf"(?i)\b{re.escape(問頭.rstrip('s'))}", 陳文):
        return None                    # After selling 40 he had 12 left. How many apples …（問的物前文沒出現）→ 不答
    末物 = getattr(帳, "末物", None)
    if 問頭 and 末物 and _頭(末物) and _頭(末物).lower() not in _停 and not _同(_頭(末物), 問頭):
        return None                    # sold 12 muffins … has 15 cookies left. How many muffins：末量是別的物 → 不答
    if re.search(r"(?i)\b(?:bought|got|buys|gets|made|picked) [^.]*\bfor (?:his|her|their|a|the) [a-z]+\b", 陳文) or \
            re.search(r"(?i)\b[a-z]+ed and [a-z]+ed \d", 陳文) or re.search(r"(?i)\b(?:bought|sold) and (?:bought|sold)\b", 陳文):
        return None                    # bought 6 more pencils for her friend／bought and sold 5 cars：歸屬或共用數量不清 → 不答
    if re.search(r"(?i)\bafter some\b", 陳文):
        return None                    # After some left he still had 4（使用者規則二 反推帳-3 期望拒）
    人名 = {w for w in re.findall(r"\b[A-Z][a-z]+\b", 陳文) if w not in _非名60}
    if len(人名) >= 2 and re.search(r"\b(?:[Hh]e|[Ss]he|[Hh]im|[Hh]er|[Hh]is)\b", 陳文 + " " + 問):
        return None                    # Marco and Leo had 30 each. He gave away 12（He 指誰不清）→ 不答
    if 帳.起 is None and 問型 == ("起",) and 帳.步 and 帳.末 is not None:
        帳.起 = "x"                    # Benny sold half of his comic books … How many did he begin with?（起點沒寫＝要問的那格）
    if 帳.起 is None or 讀了 < 2:
        return None
    # 題目每個數都要進帳（子句讀懂才算）：數數字個數＝帳裡的常數個數
    帳數 = (0 if 帳.起 == "x" else 1) + (帳.末 is not None) + sum(1 for 號, a, _, _ in 帳.步 if not (a == "x") and not (號 == "×" and False))
    陳數 = len(re.findall(rf"(?<![\w/]){_N}(?![\w/])", " ".join(陳句)))
    if 陳數 != 帳數:
        return None
    r = _解(帳, 問型)
    if not r:
        return None
    v, 過程 = r
    if v.denominator != 1 and (帳.物 or "").lower() not in ("inches", "feet", "meters", "pounds", "lbs", "dollars", "gallons", "ounces", "miles", "allowance"):
        return None
    return _ok(v, [f"量帳（{帳.主 or ''}／{帳.物 or ''}）"] + 過程 + [f"問{問型[0]} ＝ {v}"])


# ─────────────── 分裝帳【句級】：總量句＋每份句（率）各一個讀法，問句決定「商（捨去）／上取整／餘數」 ───────────────
# 使用者 12-03 09:04「不可分的可數物，分不完就捨去」；問「需要幾個」才進位（裝不下的也要一個容器）；問「剩／多出／不滿那份／最後一天」＝餘數。
_容 = r"packs?|packages?|boxes|box|bags?|groups?|rows?|piles?|cases?|loads?|sets?|teams?|bundles?|cartons?|crates?|trays?|shelves|shelf|stacks?"


def _每份(t):
    """每份句讀法（一句一個）→ [(K, X 件物或 None, Y 份名或 None, span)]。"""
    out = []
    R = [
        # each Y has/holds/gets K (X)
        (rf"\b(?:each|every|one|a single) (?P<y>[a-z]+(?:-[a-z]+)?(?: (?!can\b|could\b|will\b|is\b|should\b|would\b|has\b|have\b|holds?\b|gets?\b|got\b|takes?\b|needs?\b|needed\b|uses?\b|carry\b|carries\b|fits?\b|had\b|contains?\b|serves?\b)[a-z]+)?)(?: (?:in|on|at|of) (?:a|the) [a-z]+(?: [a-z]+)?)? (?:can |could |will |is to |should |would )?(?:has|have|holds?|held|contains?|contained|gets?|got|takes?|took|needs?|needed|uses?|used|carry|carries|fits?|hold|take|get|receive[sd]?|seats?|serves?|serve|had|has room for|has a capacity of|is (?:to )?(?:contain|hold)) (?:exactly |only |up to |a maximum of |at most )?(?P<k>{_N})(?: (?P<x>[a-z]+))?", "每Y有K"),
        (rf"\b(?:each|every|one) (?P<y>[a-z]+) is (?P<k>{_N}) (?P<x>[a-z]+) long\b", "每Y長K"),
        (rf"\b[Tt]he capacity of (?:a|an|each|the|one) (?P<y>[a-z]+) is (?P<k>{_N})(?: (?P<x>[a-z]+))?", "容量K"),
        (rf"\b(?:each|every|per) (?P<y>[a-z]+),? (?:you|he|she|they|we|I) (?:get|gets|got|use|uses|used|need|needs) (?P<k>{_N})(?: (?P<x>[a-z]+))?", "每Y得K"),
        # K X in/on/per each Y ／ K X to a Y ／ K X in every Y
        (rf"\b(?P<k>{_N}) (?P<x>[a-z]+)(?: [a-z]+){{0,3}}? (?:is |are )?(?:(?:in|on|for|to|into) (?:each|every)|per) (?P<y>[a-z]+)\b", "K件每Y"),
        (rf"\b(?P<k>{_N}) (?P<x>[a-z]+) to a (?P<y>{_容})\b", "K件一箱"),
        (rf"\b(?P<k>{_N}) (?P<x>[a-z]+)? ?(?:in|on|into|for|to) each(?: one)?\b", "K件每個"),
        (rf"\b(?P<k>{_N}) (?:each|every|a|per) (?P<y>day|week|hour|minute)\b", "每時K0"),
        (rf"\bcharges? (?P<k2>{_N}) (?P<x>dollars|cents) (?:to [a-z]+|for|per) (?:a|an|each|one|every)? ?(?P<y>[a-z]+)\b", "收費K"),
        # X come in / are sold in / can be purchased in packs of K ／ in groups of K ／ into piles with K in each
        (rf"\b(?:come|comes|are sold|is sold|sold|can be purchased|are purchased|packed|are packed|only came|came|are|is) in (?P<y>{_容}) of (?P<k>{_N})\b", "裝K"),
        (rf"\b(?:into|in) (?P<y>{_容}|pieces|piles) (?:of|with) (?P<k>{_N})(?: (?P<x>[a-z]+))?(?: (?:in )?each)?\b", "分K"),
        (rf"\bwith (?P<k>{_N})(?: (?P<x>[a-z]+))? (?:in|on) each(?: (?P<y>[a-z]+))?\b", "每份K"),
        # It takes K X to make a Y ／ a Y needs K X
        (rf"\b[Ii]t takes (?P<k>{_N}) (?:(?:grams?|ounces?|feet|pounds?|cups?|kilograms?) of )?(?P<x>[a-z]+)(?: [a-z]+)? to (?:make|build|fill) (?:a|an|one) (?P<y>[a-z]+(?:-[a-z]+)?)\b", "做一個要K"),
        (rf"\b(?:a|an|each|every) (?:new )?(?P<y>[a-z]+(?: (?!he\b|she\b|they\b|it\b|you\b|we\b|i\b)[a-z]+){{0,2}}?) (?:needs|requires|takes|uses) (?P<k>{_N})(?: (?P<x>[a-z]+))?", "一個要K"),
        # Y can hold/take/carry/transport K X
        (rf"\b(?:a|an|the|each) (?P<y>[a-z]+(?:-[a-z]+)?(?: (?!can\b|could\b)[a-z]+)?) (?:can|could) (?:only )?(?:hold|take|carry|transport|fit|seat) (?:up to |a maximum of |at most )?(?P<k>{_N})(?: (?P<x>[a-z]+))?", "容K"),
        (rf"\b(?:could|can) only carry (?P<k>{_N}) (?P<x>[a-z]+) at a time\b", "一趟K"),
        # 價：each/one Y costs $K ／ Y that cost K dollars each ／ cost K tickets a piece
        (rf"\b(?:each|one|a|every) (?P<y>[a-z]+(?:-[a-z]+)?) (?:costs?|is) (?:\$ ?(?P<k>{_N})|(?P<k2>{_N}) (?P<x>dollars|cents|tickets|quarters))\b", "單價"),
        (rf"\b(?P<y>[a-z]+) that cost (?:\$ ?(?P<k>{_N})|(?P<k2>{_N}) (?P<x>dollars|cents|tickets)) (?:each|a piece|apiece)\b", "單價2"),
        (rf"\bcost (?:\$ ?(?P<k>{_N})|(?P<k2>{_N}) (?P<x>dollars|cents|tickets|quarters)) (?:each|a piece|apiece|for each (?P<y>[a-z]+))\b", "單價3"),
        # 一天 K：S can arrange K X in a day ／ at a rate of K X per day ／ K X each day
        (rf"\b(?P<k>{_N}) (?P<x>[a-z]+)(?: of [a-z]+)? (?:in a|a|per|each) (?P<y>day|week|hour|minute|round)\b", "每時K"),
        (rf"\b(?:sit|seat|put|place) (?P<k>{_N}) (?P<x>[a-z]+) (?:in|on) (?:every|each) (?P<y>[a-z]+)\b", "每Y坐K"),
    ]
    for rx, 名 in R:
        for m in re.finditer(rx, t, re.I):
            gd = m.groupdict()
            k = gd.get("k") or gd.get("k2")
            if not k:
                continue
            x = gd.get("x")
            x = None if not x or x.lower() in _停 or x.lower() in _動單 else x.lower()
            y = gd.get("y")
            y = y.split()[-1].lower() if y else None
            if y in _停:
                y = None
            out.append((Fraction(k), x, _包(y), (m.start("k") if gd.get("k") else m.start("k2"), m.end("k") if gd.get("k") else m.end("k2")), 名))
    return out


def _包(y):
    """容器同義：packages／packs、package／pack。"""
    if not y:
        return y
    return {"packages": "packs", "package": "pack"}.get(y, y)


def _均分(t):
    """均分句：divide/split/share … (equally|evenly) among/between/into K Y → (K, Y, span)。"""
    out = []
    for m in re.finditer(rf"\b(?:divide[sd]?|split|splits|splitting|share[sd]?|sharing|distribute[sd]?|distributing|arrange[sd]?|placing|place[sd]?|give|gives|giving|sort(?:ed|s)?|serve)\b[^.?]*?\b(?:equally |evenly |the same amount |an equal number )?(?:among|between|into|to|in|for) (?:the |her |his |their |all )?(?P<k>{_N})(?: (?:[a-z]+-)?(?P<y>[a-z]+))?", t, re.I):
        out.append((Fraction(m.group("k")), m.group("y"), m.span("k")))
    for m in re.finditer(rf"\b(?:live|lives|are|were|stay|stays|sit|sits) (?:in|among|between) (?P<k>{_N}) (?P<y>[a-z]+(?:-[a-z]+)?) (?:equally|evenly)\b", t, re.I):
        if all(m.span("k") != o[2] for o in out):
            out.append((Fraction(m.group("k")), m.group("y"), m.span("k")))
    return out


def _問分(q):
    """問句 → (型, 名詞)。型：商／進／餘／每份。"""
    q = re.sub(r"\s+\?$", "?", q.strip())
    if re.search(r"(?i)\b(?:about|approximately|estimate|round|average|percent|fraction)\b", q):
        return None
    if re.search(rf"(?<![\w/]){_N}(?![\w/])", q) or re.search(r"(?i)\bplus\b|\band\b|,", q):
        return None
    ql = q.lower()
    頭 =_包(_頭(re.sub(r"^how (?:many|much) (?:(?:extra|more|full|whole|entire|complete) )?(?:of (?:the|his|her|their|these|those) )?(?:pieces of |kinds of )?", "", ql)))
    if re.search(r"\b(?:left over|leftover|left|extra|remain(?:ing|s)?|not (?:be )?full|isn't full|is not full|not fully (?:occupied|loaded|filled)|isn't fully (?:occupied|loaded|filled)|unconsumed|last day|not be on|won't be on|will not be)\b", ql) and \
            not re.search(r"\bhow many (?:" + _容 + r"|[a-z]+s) (?:can|could|will|would|did|does|are|were)\b.*\b(?:left|extra)\b.*\b(?:make|fill)\b", ql):
        return ("餘", 頭)
    if re.match(r"how many (?:will|can|could|did|does|would) (?:each|every)\b", ql) or re.match(r"how many(?: [a-z]+)? (?:can|could|will|would|did|does) each\b", ql):
        return ("每份", None)
    m = re.match(r"how many (?:(?:full|whole|entire|complete) )?(?:[a-z]+ ){0,2}?([a-z]+(?:-[a-z]+)?)\b(.*)", ql)
    if m and 頭:
        r = ql[len("how many "):]
        if re.search(r"\b(?:are|is|will be|would be) (?:needed|required)\b|\b(?:need|needs|needed) to\b|\b(?:should|must) (?:be )?(?:rented|bought|used)\b|\bmust\b|\bdo(?:es)? (?:he|she|they|it|[a-z]+) need\b|\bwill (?:he|she|they|it|the [a-z]+|[a-z]+) need\b|\bneed(?: in all)?\??$|\bneeded\??$", r) or 頭 in ("trips",):
            return ("進", 頭)
        if re.search(r"\b(?:can|could)\b|\bwould (?:the [a-z]+|that|this|it|they|he|she) (?:fill(?: up)?|cover|last)\b|\bwould they last\b|\bwill be (?:filled|full)\b", r) or re.match(r"how many (?:full|whole|entire|complete) ", ql):
            return ("商", 頭)
        if re.search(r"\beach\b", r):
            return ("每份", 頭)
        if re.search(r"\b(?:will|would) there be\b|\b(?:will|would|did|does) (?:she|he|they|it|[a-z]+) (?:have|make|fill|get|play|buy|prepare|use|bake|need)\b", r):
            return ("整", 頭)                     # 一般動詞：要整除才答（不整除時捨去／進位說不清）
    return None


def 分裝帳(q):
    """【句級】分裝帳：每份句（each Y has K｜in packs of K｜It takes K X to make a Y｜Y can hold K X｜each costs $K）＋總量句（剩下唯一的數）
    ＋問句（how many Y can … → 商捨去；are needed／need to buy → 上取整；left over／extra／not full／last day → 餘數；each … get → 平分捨去）。
    手拆（asdiv-nluds-1237）：11 pieces of pepperoni（總）｜each pizza got 2 pieces（率）｜how many extra pieces → 11 mod 2＝1。
    手拆（asdiv-nluds-0766）：A bus can transport 48 passengers（率）｜1230 students and teachers（總）｜how many buses should be rented → ⌈1230/48⌉＝26。
    綁定：率恰一個、總量恰一個（其餘數字＝不答）；總量的物要對上率的物（有寫的話）；問 Y 要對上率的 Y；about／approximately → 不答。"""
    if 全關60():
        return None
    import math
    t = _正(q)
    句們 = C._句(t)
    if len(句們) < 2 and not re.search(r",\s*how\b", t, re.I):
        if not re.match(r"(?i)if\b", t):
            return None
    m = re.search(r"(?i)(?:^|(?<=[.?!] )|, |\bknow |\bfind out )((?:how|what)\b[^.?!]*\?)\s*$", t)
    if not m:
        return None
    問 = m.group(1)
    陳 = t[:m.start(1)]
    m2 = re.match(r"(?i)(how\b.+?),? if (.+?)\?$", 問)
    if m2:
        陳 = 陳 + " " + m2.group(2) + "."
        問 = m2.group(1) + "?"
    m2 = re.match(rf"(?i)(how many [a-z ]+?) with (?:them|(?P<w>{_N} [a-z]+(?: of [a-z]+)?))\?$", 問)
    if m2:
        if m2.group("w"):
            陳 = 陳 + " She has " + m2.group("w") + "."
        問 = m2.group(1) + "?"
    m2 = re.match(rf"(?i)how many ({_容}) of ({_N}) (.+)$", 問)
    if m2:                                        # How many groups of 3 can you make → 每份句在問句裡
        陳 = 陳 + f" They are in {m2.group(1)} of {m2.group(2)}."
        問 = f"how many {m2.group(1)} {m2.group(3)}"
    pq = _問分(問)
    if not pq:
        return None
    型, 問物 = pq
    if re.search(r"(?i)\b(?:and|including) (?:herself|himself|themselves|me|myself|him|her)\b|\bincluding\b", 陳 + 問):
        return None                               # 分給 5 個表親和她自己：份數要 +1 → 不答
    if 型 == "餘" and (re.search(r"(?i)\bneed|\bmore\b|\bshort\b", 問) or re.search(r"(?i)\bsome (?:full |of the )?(?:" + _容 + r"|boxes)\b|\bstops?\b|\bstopped\b", 陳)):
        return None                               # how many more … need to buy on the last day＝差額，不是餘數
    if 型 == "餘" and not re.search(r"(?i)\b(?:extra|left ?over|not full|isn't full|not fully|isn't fully|last day|unconsumed|not be on|will not be|won't be)\b", 問) and \
            not re.search(r"(?i)\b(?:put|puts|putting|pack|packs|packed|packing|split|splits|splitting|divide[sd]?|share[sd]?|as many|fill|filled|make|made|got|get|gets|each|every)\b", 陳):
        return None                               # 單純 left：要有分裝的動作才是餘數
    if 型 == "餘" and not re.search(r"(?i)\b(?:extra|left ?over|not full|isn't full|not fully|isn't fully|last day|unconsumed|not be on|will not be|won't be)\b", 問) and \
            not re.search(r"(?i)\b(?:full|as many|equally|evenly|same number|each)\b", 陳):
        return None                               # packs them into boxes of 6, how many left?（沒說裝滿）→ 不答（讀英文三二 反無整 卡）
    if re.search(r"(?i)\b(?:a|an|one) [a-z]+ with \d", 問):
        return None                               # after making a cake with 37 eggs：只做一個，不是分裝（使用者規則十四 率帳-反3）
    每物 = re.search(r"(?i)\beach ([a-z]+)", 問)
    if 型 == "每份" and 每物 and 每物.group(1).lower() not in _停 and not re.search(rf"(?i)\b{re.escape(每物.group(1).rstrip('s'))}", 陳):
        return None                               # 分成 8 boxes，問 each girl：問的份前文沒出現 → 不答
    for u in re.findall(r"(?i)\b(grams?|milliliters?|millilitres?|centimeters?|meters?|kilograms?|liters?|minutes?|seconds?|hours?|inches|feet|ounces?|pounds?|cups?|quarts?|gallons?|cents?|dollars?)\b", 問):
        if not re.search(rf"(?i)\b{u.rstrip('s')}", 陳):
            return None                           # 問句換單位（kg → grams）→ 不答
    率們 = _每份(陳)
    均們 = _均分(陳)
    數們 = [(Fraction(x.group(0)), x.span()) for x in re.finditer(rf"(?<![\w/$]){_N}(?![\w/])|(?<=\$){_N}(?![\w/])|(?<=\$ ){_N}(?![\w/])", 陳)]
    if len(數們) != 2:
        return None
    if 型 == "每份" or (型 == "餘" and not 率們 and len(均們) == 1):
        if len(均們) != 1 or 率們:
            return None
        if 型 == "餘":
            K, Y, sp = 均們[0]
            總 = [(v, s) for v, s in 數們 if s != sp]
            if len(總) != 1 or K.denominator != 1 or 總[0][0].denominator != 1:
                return None
            v = 總[0][0] % K
            return _ok(Fraction(v), [f"分裝帳：{總[0][0]} 平分成 {K} 份", f"餘 {總[0][0]} mod {K}＝{v}"]) if v > 0 else None
        K, Y, sp = 均們[0]
        總 = [(v, s) for v, s in 數們 if s != sp]
        if len(總) != 1:
            return None
        N = 總[0][0]
        if K <= 0 or N.denominator != 1 or K.denominator != 1 or N % K:
            return None                           # 平分不整除：題庫常要分數答（MAWPS split 644 among 11）→ 不答
        v = N // K
        return _ok(Fraction(v), [f"分裝帳：{N} 平分成 {K} 份", f"每份 ⌊{N}/{K}⌋＝{v}"]) if v > 0 else None
    率們 = [r for r in 率們 if r[0] > 0]
    # 同一個數被兩種讀法讀成率 → 去重；率要恰一個
    sps = {r[3] for r in 率們}
    if len(sps) != 1:
        return None
    K, X, Y, sp, 名 = 率們[0]
    for r in 率們[1:]:
        X = X or r[1]
        Y = Y or r[2]
    總 = [(v, s) for v, s in 數們 if s != sp]
    if len(總) != 1:
        return None
    N, ns = 總[0]
    後 = 陳[ns[1]:]
    總物 = _頭(re.sub(r"^ (?:(?:pieces|kilograms?|grams?|pounds?|feet|ounces?|cups?) of )", " ", 後))
    首 = re.match(r" ([a-z]+)", 後)
    總物2 = 總物
    if X and 首 and _同(X, 首.group(1)):
        總物 = X                                   # 777 kilograms of food：率的物是單位 kilograms
    if X and 總物 and not _同(X, 總物) and X not in ("dollars", "cents", "tickets") and 總物 not in ("dollars", "cents"):
        if not (X.lower() in _人子 | _人群 and 總物.lower() in _人子 | _人群):
            return None
    if 名.startswith("單價") and not re.search(r"\$|dollars?|cents?|tickets?|quarters?", 陳[ns[0] - 2:ns[1] + 12]):
        return None
    if K.denominator != 1 or N.denominator != 1 or K <= 0 or N <= 0:
        return None
    if 型 == "整":
        if N % K:
            return None
        型 = "商"
    if 型 in ("商", "進"):
        if 問物 and Y and not _同(問物, Y) and not (問物 in ("trips",)) and not (Y in ("day", "week", "hour", "minute") and 問物 in (Y + "s",)):
            return None
        if 問物 and not Y:
            return None
        v = N // K if 型 == "商" else -(-N // K)
        if 型 == "商" and re.search(r"(?i)\bto (?:beat|exceed|pass)\b", 陳 + 問):
            return None
    else:
        if 問物 and X and not _同(問物, X) and not (總物2 and _同(問物, 總物2)) and 問物 not in ("money", "more", "pieces", "will", "would", "did", "does", "can", "is", "are") and not (問物 in ("money",) and X in ("dollars", "cents")):
            if not (問物 in ("pieces",)):
                return None
        if 問物 and Y and _同(問物, Y):
            return None
        v = N % K
    if v <= 0:
        return None
    return _ok(Fraction(v), [f"分裝帳：總 {N}（{總物 or ''}）｜每份 {K}（{名}：{X or ''}／{Y or ''}）", f"{型} ＝ {v}"])


# ─────────────── 合量帳【句級】：兩個量先合成「件數」（相加／扣掉／差），再跟一個率句（單價／每件分數／每件用量／每份 K）相乘或相除 ───────────────
_乘位 = r"dollars|cents|points|tickets|bucks|minutes|hours|cups|ounces|pounds|songs|seeds|books|biscuits|stickers|marbles|pieces|slices|items|cookies|apples"


def _乘率(t):
    """乘法率句（一句一個）→ [(K, 單位, span)]：each X costs K dollars｜for K dollars each｜each enemy gives you K points｜K minutes on each｜each album had K songs。"""
    R = [
        rf"\b(?:each|every|one|a single) (?:[a-z]+ ){{0,3}}?(?:costs?|was|is|were|are) (?P<k>{_N}) (?P<u>dollars|cents|points|tickets|bucks)\b",
        rf"\b(?:costs?|cost|charges?|was|were|for|at) (?P<k>{_N}) (?P<u>dollars|cents|tickets|tokens|coins|credits|bucks|points) (?:each|a piece|apiece)\b",
        rf"\beach (?:[a-z]+ ){{0,2}}?(?:defeated |destroyed )?(?:gives|gave|earns|earned|is worth|was worth) (?:you |him |her )?(?P<k>{_N}) (?P<u>points|dollars|tickets)\b",
        rf"\bscores? (?P<k>{_N}) (?P<u>points) for each\b",
        rf"\b(?P<k>{_N}) (?P<u>points|dollars|tickets) (?:for|from) (?:each|every) [a-z]+",
        rf"\b(?:spent|spends|spend|took|takes) (?:about )?(?P<k>{_N}) (?P<u>minutes|hours)(?: [a-z]+)? on each\b",
        rf"\b(?:used|uses|use) (?P<k>{_N}) (?P<u>cups|ounces|pounds)(?: of [a-z]+)? (?:on|for|in) each\b",
        rf"\b(?:got|gets|earned|earns) (?:\w+ )?(?P<k>{_N}) (?P<u>dollars) each\b",
        rf"\beach (?:[a-z]+ ){{0,3}}?(?:had|has|have|came with a [a-z ]+ and had|contained|contains) (?:exactly )?(?P<k>{_N}) (?P<u>{_乘位})\b",
        rf"\beach (?:[a-z]+ ){{0,2}}?(?:costs?|was|is) (?P<k>{_N}) (?P<u>dollars|cents)\b",
        rf"\b(?:meal|ticket|item|one|piece|flower|rose|necklace|game) (?:costs?|was|is) (?P<k>{_N}) (?P<u>dollars|cents)\b",
    ]
    out = []
    for rx in R:
        for m in re.finditer(rx, t, re.I):
            sp = m.span("k")
            if all(sp != o[2] for o in out):
                out.append((Fraction(m.group("k")), m.group("u").lower(), sp))
    return out


def _兩量(陳, 數們):
    """兩個數 a（前）、b（後）→ (件數, 說明)；關係讀不出 → None。"""
    (a, sa), (b, sb) = 數們
    中 = 陳[sa[1]:sb[0]]
    後 = 陳[sb[1]:sb[1] + 60]
    前b = 陳[max(0, sb[0] - 25):sb[0]]
    if re.match(r"(?i) (?:times|fewer|less|more [a-z]+ than|more than|as many)\b", 後) or re.search(r"(?i)\b(?:twice|half|times)\s*$", 前b):
        return None                               # 15 goats and 3 times more sheep：b 是倍數，不是件數
    if re.match(r"(?i)(?: of (?:them|the [a-z]+|those|these))? (?:wilted|died|didn't|did not|weren't|were not|couldn't|could not|broke|were broken|were rotten|were kids|went bad)\b", 後) and \
            re.search(r"(?i)\bbut\b|,|\band\b|\bif\b", 前b + " "):
        return a - b, f"{a}−{b}"
    if re.search(r"(?i)\ball but $", 前b):
        return a - b, f"{a}−{b}（all but）"
    if re.search(r"(?i)\b(?:started with|bought|had|has)\b[^.]*$", 陳[:sa[0]]) and re.match(r"(?i)(?: [a-z]+)? left\b", 後) and re.search(r"(?i)\b(?:had|has|have)(?: only)? $", 前b):
        return a - b, f"{a}−{b}（剩 {b}）"
    if re.search(r"(?i)\bneeded $", 前b) and re.match(r"(?i)(?: [a-z]+)? total\b", 後):
        return b - a, f"{b}−{a}（還差）"
    if re.search(r"(?i)\b(?:another|more)\b", 前b + 後[:12]) or re.match(r"(?i) more\b", 後):
        if not re.search(r"(?i)\b(?:but|left|needed|didn't|weren't|all but)\b", 中):
            return a + b, f"{a}＋{b}"
    if re.fullmatch(r"(?i) [a-z' -]{0,45}? and (?:[a-z]+ ){0,1}", 中) and not re.search(r"(?i)\b(?:but|left|needed|each|every|per|cost|costs)\b", 中) and \
            not any(w in _減 for w in re.findall(r"[a-z]+", 中.lower())):
        return a + b, f"{a}＋{b}"
    return None


def 合量帳(q):
    """【句級】合量帳：率句（單價／每件分數／每件用量／每份 K）一句一個讀法，另外兩個數合成件數（and＝相加；but N wilted／all but N＝扣；had N left＝用掉；needed N total＝還差），
    問句決定 × 率（how much money／points／score／minutes）或 ÷ 率（how many could he buy／make → 捨去；each … → 平分要整除）。
    手拆（asdiv-nluds-2203）：won 8 tickets … and 7 tickets（件數 15）｜candy that cost 5 tickets a piece（率）｜how many could he buy → ⌊15/5⌋＝3。
    手拆（asdiv-nluds-2245）：each enemy defeated gives you 3 points（率）｜6 enemies total, destroy all but 2（件數 4）｜how many points → 4×3＝12。
    綁定：陳述恰三個數（兩個量＋一個率）；問句沒有數；兩量關係讀不出、率不是恰一個 → 不答。"""
    if 全關60():
        return None
    t = _正(q)
    m = re.search(r"(?i)(?:^|(?<=[.?!] )|, )((?:how|what)\b[^.?!]*\?)\s*$", t)
    if not m:
        return None
    問 = m.group(1)
    陳 = t[:m.start(1)]
    m2 = re.match(r"(?i)(how\b.+?),? if (.+?)\?$", 問)
    if m2:
        陳 = 陳 + " " + m2.group(2) + "."
        問 = m2.group(1) + "?"
    if re.search(rf"(?<![\w/]){_N}(?![\w/])", 問) or re.search(r"(?i)\b(?:about|approximately|more than|less than|difference|left|extra|each of|still have|still has|now have|now has)\b", 問):
        return None
    數們 = [(Fraction(x.group(0)), x.span()) for x in re.finditer(rf"(?<![\w/]){_N}(?![\w/])", 陳)]
    if len(數們) != 3:
        return None
    乘 = _乘率(陳)
    除 = [r for r in _每份(陳) if r[0] > 0]
    ql = 問.lower()
    # ── × 率 ──（每份句也讀到同一個數 → 還是同一個率句，不算兩個率）
    if len(乘) == 1 and all(r[3] == 乘[0][2] for r in 除) and not re.match(r"(?i)how many (?!points|songs|minutes|hours|cups|ounces|pounds|tickets|dollars|cents)[a-z]+ (?:could|can)\b|how many (?:could|can)\b", 問):
        K, u, sp = 乘[0]
        兩 = [(v, s) for v, s in 數們 if s != sp]
        if len(兩) != 2:
            return None
        r = _兩量(陳, 兩)
        if not r or r[0] <= 0:
            return None
        C, 說 = r
        名們 = [_頭(陳[s[1]:]) for _, s in 兩]
        if any(n and (_同(n, u) or n in ("points", "dollars", "cents", "tickets", "bucks", "minutes", "hours")) for n in 名們):
            return None                           # another 8 points：加的是率的單位（分數），不是件數 → 不答
        率物 = re.search(r"(?i)\b(?:each|every|one|the|a) ([a-z]+) (?:costs?|was|is|were|are|gives|earned|earns)\b[^.]*?" + re.escape(str(K).split("/")[0]), 陳)
        if 率物 and len({n for n in 名們 if n}) == 2 and sum(1 for n in 名們 if n and _同(n, 率物.group(1))) == 1:
            return None                           # 3 pears and 2 plums, the pears cost $2 each：單價只管一種 → 不答
        要 = {"dollars": r"how much(?: money)?\b|\bcost\b|\bspend\b|\bspent\b|\bbill\b|\bearn\b|\bpay\b", "cents": r"how much(?: money)?\b|\bcost\b", "bucks": r"how much(?: money)?\b",
             "points": r"\bpoints?\b|\bscore\b", "tickets": r"\btickets?\b", "minutes": r"\bminutes?\b|how long", "hours": r"\bhours?\b|how long",
             "cups": r"\bcups?\b", "ounces": r"\bounces?\b", "pounds": r"\bpounds?\b"}.get(u, rf"\b{u}\b|\b{u.rstrip('s')}\b")
        if not re.search(要, ql) or re.search(r"\bhow many (?!points|songs|minutes|hours|cups|ounces|pounds|tickets|dollars|cents|books|biscuits|seeds|stickers|marbles|pieces|slices|items|cookies|apples)[a-z]+", ql):
            return None
        if re.search(r"\b(?:kids|children) eat free\b|\bfree\b", 陳.lower()) and not re.search(r"\bwere kids\b|\bwere children\b", 陳.lower()):
            return None
        v = C * K
        return _ok(v, [f"合量帳：件數 {說}＝{C}", f"×{K} {u} ＝ {v}"]) if v > 0 else None
    # ── ÷ 率（買得起幾個／做得成幾份）──
    if len(乘) <= 1 and (len({r[3] for r in 除}) == 1 or (len(乘) == 1 and not 除)):
        if 除:
            K, X, Y, sp, 名 = 除[0]
        else:
            K, u, sp = 乘[0]
            Y = None
        兩 = [(v, s) for v, s in 數們 if s != sp]
        if len(兩) != 2:
            return None
        r = _兩量(陳, 兩)
        if not r or r[0] <= 0:
            return None
        C, 說 = r
        名們 = [_頭(陳[s[1]:]) for _, s in 兩]
        if 除 and X and any(n and not _同(n, X) for n in 名們):
            return None                           # 35 pencils and 7 crayons、每排 5 pencils：只有一種物進排 → 不答
        if not 除 and len({n for n in 名們 if n}) > 1:
            return None
        mq = re.match(r"how many(?: (?:of the |more )?([a-z]+))? (?:could|can|would)\b.*\b(?:buy|make|get|fill|have|purchase|afford|do)\b|how many(?: ([a-z]+))? (?:could|can) (?:they|he|she|you|we) make\b", ql)
        if not mq:
            return None
        頭 = _包(_頭(re.sub(r"^how many (?:of the )?", "", ql)))
        if Y and 頭 and not _同(頭, Y) and not (_包(頭) == Y):
            return None
        if K <= 0 or C.denominator != 1 or K.denominator != 1:
            return None
        v = C // K
        return _ok(Fraction(v), [f"合量帳：件數 {說}＝{C}", f"÷{K} 捨去 ＝ {v}"]) if v > 0 else None
    return None


# ─────────────── 部分和帳【句級】：總數句（a total of N X｜N X in all｜Together they found N）＋部分句（N of them are A｜There are N A｜P is N）＋其餘句（The rest are B） ───────────────
_總標 = r"a total of|total of|in total|in all|altogether|all together|combined|together"


def 部分和帳(q):
    """【句級】部分和帳：總數＝各部分的和，未知的恰一格（問沒給數的那一類／the rest／問總數）。
    手拆（asdiv-nluds-0712）：a total of 90 items（總）｜49 of them are bread rolls｜19 of them are croissants｜How many bagels（沒給數的類）→ 90−49−19＝22。
    手拆（asdiv-nluds-0749）：35 of them are classrooms｜10 of them are office｜the remaining 6 are reading rooms｜How many rooms are in the building（問總）→ 51。
    綁定：陳述每個數都要是總或部分；總數最多一個（要有 total／in all／together 或 the rest 句撐著）；部分的物要跟問句、總數同一類；
      問句問的類已經有數 → 不答（那是別的族）；問句有 more／than／left／each → 不答。"""
    if 全關60():
        return None
    t = _正(q)
    m = re.search(r"(?i)(?:^|(?<=[.?!] )|, )((?:how|what)\b[^.?!]*\?)\s*$", t)
    if not m:
        return None
    問 = m.group(1)
    陳 = t[:m.start(1)]
    m2 = re.match(r"(?i)(how\b.+?),? if (.+?)\?$", 問)
    if m2:
        陳 = 陳 + " " + m2.group(2) + "."
        問 = m2.group(1) + "?"
    ql = 問.lower()
    if re.search(rf"(?<![\w/]){_N}(?![\w/])", 問) or re.search(r"\b(?:more|than|left|each|per|every|difference|about|after|now|lost|gave|sold|ate|used|spent|still)\b", ql):
        return None
    mq = re.match(r"how (?:many|much)(?: ([a-z]+(?:-[a-z]+)?(?: [a-z]+)?))? (?:are|were|is|was|did|does|do|has|have|had)\b", ql) or re.match(r"how old is ([A-Z][a-z]+|[a-z]+)\b", 問)
    if not mq:
        return None
    數們 = list(re.finditer(rf"(?<![\w/]){_N}(?![\w/])", 陳))
    if len(數們) < 3 or len(數們) > 5:
        return None
    總, 部 = None, []
    其餘句 = re.search(r"(?i)\b(?:the rest|the remaining|the others?|all the rest)(?: of (?:the |them|the [a-z]+))?(?: [a-z]+)? (?:are|were|was|is)\b", 陳)
    for x in 數們:
        前 = 陳[max(0, x.start() - 28):x.start()].lower()
        後 = 陳[x.end():x.end() + 40].lower()
        v = Fraction(x.group(0))
        if re.search(rf"\b(?:{_總標})\s*$", 前) or re.match(rf"(?: [a-z]+){{0,3}} (?:{_總標})\b", 後) or re.search(r"\btotal (?:was|is|of)\s*$", 前) or re.search(r"\btogether (?:they|we|he|she) [a-z]+\s*$", 前):
            if 總 is not None:
                return None
            總 = (v, x)
            continue
        if re.search(r"\b(?:the remaining|the rest|the other)\s*$", 前):
            部.append((v, x, "其餘"))
            continue
        部.append((v, x, None))
    if 總 is None and 其餘句 and 部 and 部[0][1].start() < 其餘句.start():
        總 = 部[0][:2]                          # 94 students signed up …（後面有 The rest …）→ 第一個數＝總
        部 = 部[1:]
    if len(部) < 2:
        return None
    # 部分不能是錢、時間（干擾數）；每個部分句要有「是」或「有」的骨架，不能是事件動詞
    for v, x, 標 in 部:
        句 = 陳[max(0, 陳.rfind(".", 0, x.start()) + 1):陳.find(".", x.end()) if 陳.find(".", x.end()) > 0 else len(陳)]
        if re.search(r"(?i)\b(?:" + "|".join(sorted({w for w in _減 if " " not in w} - {"left"})) + r")\b", 句) and not re.search(r"(?i)\b(?:of them|of the)\b", 句):
            return None
        後 = 陳[x.end():x.end() + 3]
        if re.match(r" ?(?:%|percent|dollars|cents|years? old|minutes|hours|days|weeks)", 陳[x.end():x.end() + 12]) and not re.match(r"how old", ql):
            return None
    if 總 is None:
        return None                               # 問總（各部分相加）別的族已會；本族只做「問沒給數的那一份」（量過：問總讀法錯太多）
    if re.search(r"(?i)\b(?:each|every|per|ratio|times|twice|half|than|as many|as much)\b|\d\.\d|/|\d:\d|\d ?: ?\d", 陳) or any(p[0].denominator != 1 for p in 部) or 總[0].denominator != 1:
        return None
    # 問其中一份：問的那一類不能已經有數
    if any(標 == "其餘" for _, _, 標 in 部):
        return None
    問物 = (mq.group(1) or "").strip()
    if not 問物 or re.search(r"\b(?:in all|altogether|total)\b", ql):
        return None
    頭 = 問物.split()[0]
    for v, x, _ in 部:
        後 = 陳[x.end():x.end() + 40].lower()
        if re.match(rf" (?:of them (?:are|were) |[a-z]+ ){{0,2}}{re.escape(頭)}\b", 後) or re.match(rf" {re.escape(頭)}\b", 後):
            return None                           # 問的類已經有數
    if re.match(r"how old is", 問, re.I):
        if not re.search(r"(?i)\b(?:ages|age)\b", 陳):
            return None
    v = 總[0] - sum(p[0] for p in 部)
    if v <= 0:
        return None
    return _ok(v, ["部分和帳：問沒給數的那一份", f"{總[0]}−(" + "＋".join(str(p[0]) for p in 部) + f")＝{v}"])


說法們 = (("量帳", 量帳), ("分裝帳", 分裝帳), ("合量帳", 合量帳), ("部分和帳", 部分和帳))
族 = {"量帳": "單帳鏈", "分裝帳": "總量分配", "合量帳": "率乘量", "部分和帳": "部分比例"}
觸發 = {"量帳": {"some", "at first", "begin", "start", "initially", "originally", "now", "left", "after", "earlier", "a lot of", "allowance", "more", "kept"},
      "分裝帳": {"each", "every", "per", "of ", "takes", "hold", "carry", "transport", "equal", "split", "divide", "share", "a day", "at a time", "cost"},
      "合量帳": {"each", "cost", "costs", "a piece", "apiece", "per"},
      "部分和帳": {"total", "in all", "altogether", "together", "the rest", "remaining", "combined"}}

# A1 第六十一任【新增】【句級】：英文樣板_A1五十二.py 的五族（列舉合計／目標還差／兩量比差／率乘量／總分差）接在第六十任四族之後。
# 開關在各說法裡面（A1六十一=0 → 每個說法都回 None）；A1六十=0 時 _說法們60 整串不掛，本檔五族也一起關。
try:
    import 英文樣板_A1五十二 as _F61
    說法們 = 說法們 + _F61.說法們
    族.update(_F61.族)
    觸發.update(_F61.觸發)
except Exception:          # noqa: BLE001
    pass
