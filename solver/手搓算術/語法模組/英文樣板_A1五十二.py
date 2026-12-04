# -*- coding: utf-8 -*-
r"""A1 第六十一任【新增】【句級】：外池拒答大群（ASDiv 故事串的「列舉合計」、目標還差、兩量比差）。

做法（主 agent 12-04 23:3x 句級；使用者 12-04 23:3x「and 很多時候是等價的主詞省略句子」）：
  一種句子一個讀法，讀出來的量都記進同一本「份帳」（每份＝數＋物＋所在子句的字），問句另外讀，最後才從帳上算。
  句讀法：列舉句（P caught 15 catfishes, 20 sturgeons and 10 eels｜she ate 598 grams and her sister ate 354）→ 每個數一份，省略物名的份沿用前一份；
          目標句（needs a total of N｜goal is to find N｜the total needed is N｜wants to buy a $N X｜agreed to move N）→ 目標；
          已有句（has／already has／got／found／saved／moved N）→ 已有。
  問句讀法：合計（in total／altogether／combined／同一個動詞）、還差（how many more … need／remain／to reach）、比差（how many more A than B）。
掛法：英文樣板_A1五十一.說法們 尾端（第六十任四族之後；前面全部說法都拒才試）。
開關：環境變數 A1六十一=0 全關（回第六十任）；--不要A1四十七<說法名或族名> 關單一說法。
綁定：每個數都要被讀成一份（沒讀到的數＝【未用】→ 不答）；問句裡的區別字只對到部分份 → 是問部分，不答；單位不同不答。
"""
import os, re
from fractions import Fraction
import 英文樣板_A1四十九 as C
import 英文樣板_A1五十一 as E

_我 = "A1線第六十一任"
_ok = C._ok
_N = E._N


def 全關61():
    return os.environ.get("A1六十一") == "0"


# ─────────────── 共用：拆陳述／問句、份帳 ───────────────
def _拆問(q):
    """→ (陳述句們, 問句)；If …, how …?／How … if …? 的條件子句移回陳述。讀不出 → None。"""
    t = E._正(q)
    句們 = C._句(t)
    if len(句們) < 1:
        return None
    問 = 句們[-1]
    陳 = 句們[:-1]
    if not 問.rstrip().endswith("?"):
        return None
    m = re.match(r"(?i)(?:if|after|when) (.+?),\s*((?:then )?(?:how|what)\b.+)$", 問)
    if m:
        陳, 問 = 陳 + [m.group(1)], m.group(2)
    m = re.match(r"(?i)((?:how|what)\b.+?),? if (.+?)\?$", 問)
    if m:
        陳, 問 = 陳 + [m.group(2)], m.group(1) + "?"
    m = re.match(r"(?i)(.+?), (how (?:many|much|far|long|old|tall)\b.+)$", 問)
    if m and not re.match(r"(?i)how\b", 問):
        陳, 問 = 陳 + [m.group(1)], m.group(2)
    if not re.match(r"(?i)(?:then )?(?:how|what)\b", 問):
        return None
    陳 = [re.sub(r"^(?i:if|so|and|but|then|also)\s+", "", s.strip()) for s in 陳]
    return 陳, 問.strip()


_單位 = {"inches", "inch", "feet", "foot", "meters", "meter", "centimeters", "cm", "miles", "mile", "kilometers", "km", "yards", "yard",
       "pounds", "pound", "lbs", "lb", "ounces", "ounce", "grams", "gram", "kilograms", "kg", "tons", "ton", "gallons", "gallon", "liters", "liter",
       "cups", "cup", "quarts", "pints", "minutes", "minute", "hours", "hour", "seconds", "days", "day", "weeks", "week", "months", "years",
       "dollars", "dollar", "cents", "cent", "degrees", "points", "point", "steps", "square", "acres", "pages", "page"}
_時名 = r"(?:hours?|minutes?|seconds?|days?|weeks?|months?|years?)"
_禁陳 = r"\b(?:each|per|every|times|twice|double|triple|thrice|half|quarter|than|percent|out of|of them|of the|of her|of his|of their|left|remain(?:s|ed|ing)?|rest|except|instead|average|fewer|less|didn't|did not|don't|not|n't|no longer|ratio|equal(?:ly)?|split|divide[sd]?|share[sd]?|some|several|a few|how|[a-z]+ed up|o'clock|am|pm)\b|%|:\d|\d+/\d+|\d+\.\d+"
_減 = {"lost", "lose", "loses", "gave", "give", "gives", "ate", "eat", "eats", "spent", "spend", "spends", "sold", "sell", "sells", "used", "use", "uses",
      "took", "take", "takes", "broke", "threw", "donated", "returned", "paid", "pay", "pays", "drank", "lent", "shared", "sent", "mailed", "removed",
      "deleted", "cut", "dropped", "missed", "subtract", "subtracted", "minus", "away", "off", "out"}
_不規 = {"caught": "catch", "ate": "eat", "made": "make", "bought": "buy", "found": "find", "got": "get", "took": "take", "saw": "see", "met": "meet",
       "brought": "bring", "spent": "spend", "sold": "sell", "had": "have", "has": "have", "gave": "give", "ran": "run", "drove": "drive",
       "flew": "fly", "won": "win", "did": "do", "wrote": "write", "built": "build", "grew": "grow", "drew": "draw", "swam": "swim", "threw": "throw",
       "kept": "keep", "lost": "lose", "paid": "pay", "sent": "send", "spun": "spin", "sang": "sing", "rode": "ride", "fed": "feed", "read": "read",
       "picked": "pick", "baked": "bake", "planted": "plant", "collected": "collect", "gathered": "gather", "counted": "count", "received": "receive",
       "were": "be", "was": "be", "is": "be", "are": "be", "felt": "feel", "put": "put", "told": "tell", "taught": "teach", "dug": "dig"}


def _詞幹(w):
    w = w.lower()
    if w in _不規:
        return _不規[w]
    for suf in ("ies", "ied", "ing", "es", "ed", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            b = w[: -len(suf)]
            if suf in ("ies", "ied"):
                b += "y"
            if len(b) >= 3 and b[-1] == b[-2] and suf in ("ed", "ing"):
                b = b[:-1]
            return b
    return w


_數RX = rf"(?<![\w/:.]){_N}(?![\w/:])"


def _份帳(陳們):
    """陳述句 → 份們 [(值, 頭名詞或None, 子句字串)]。子句＝在 , and／and／, ／while 處切，每子句恰一個數才收；
    省略物名（and her sister ate 354／28 on the other）沿用前一份的頭。讀不懂 → None。"""
    份 = []
    for s in 陳們:
        if not re.search(_數RX, s):
            continue
        s = s.strip().rstrip(".!")
        子 = re.split(r",? and (?=\d)|, (?=\d)|,? and (?=(?:[A-Z][a-z]+|[Hh]is \w+|[Hh]er \w+|[Tt]heir \w+|[Tt]he other \w+|[Tt]hey|[Hh]e|[Ss]he) )|,? while |; ", s)
        for c in 子:
            ns = list(re.finditer(_數RX, c))
            if not ns:
                continue
            if len(ns) != 1:
                return None
            m = ns[0]
            前 = c[: m.start()]
            if re.search(r"(?i)\b(?:grade|room|page|chapter|day|level|number|no|year|class|route|bus|channel|floor|lake|street|avenue|highway|team)\s*$", 前):
                return None
            v = Fraction(m.group(0))
            if 1900 <= v <= 2100 and re.search(r"(?i)\b(?:in|since|year)\s*$", 前):
                return None
            後 = c[m.end():]
            頭 = E._頭(後)
            if 頭 and 頭.lower() in ("more", "new"):
                頭 = None
            if 頭 is None and 份:
                頭 = 份[-1][1]
            份.append((v, 頭, c))
    return 份 or None


def _同字(w, 字串):
    return bool(re.search(rf"(?i)\b{re.escape(w[:max(4, len(w) - 2)])}", 字串))


_泛 = {"how", "many", "much", "did", "do", "does", "were", "was", "are", "is", "there", "in", "total", "all", "altogether", "combined", "together",
      "both", "the", "a", "an", "of", "they", "he", "she", "it", "we", "i", "you", "his", "her", "their", "them", "have", "has", "had", "be", "been",
      "able", "to", "will", "would", "could", "can", "that", "this", "those", "these", "from", "on", "at", "for", "with", "by", "and", "so", "far",
      "get", "got", "make", "made", "day", "trip", "group", "s", "who", "what", "number", "amount", "overall", "whole", "entire", "number"}


# ─────────────── ① 列舉合計【句級】 ───────────────
_合標 = r"\b(?:in total|total|altogether|in all|combined|together|both|overall|all together|all)\b"


def 列舉合計(q):
    """【句級】列舉句每個數一份記進份帳，問句另讀「合計」。
    手拆（asdiv-nluds-0244）：They were able to catch 15 catfishes, 20 sturgeons, 25 pikes and 10 eels（四份，同一動詞 catch）｜
      How many fishes did they catch?（動詞 catch 相同、fishes 不是任何一份的區別字）→ 15＋20＋25＋10＝70。
      分歧：前面三句背景沒有數，舊路被長背景擋掉；fishes 是上位詞，舊路要求問的物和份的物相同。
    綁定：陳述每個數都讀成一份；陳述沒有倍數／比較／剩下／每份詞；減少動詞（ate／spent…）只在問句問同一個動詞時收；
      問句的區別字（green／yesterday／Annie…）只對到部分份 → 問部分，不答；份的單位不同（hours＋minutes）不答；
      問句要有合計詞（in total／altogether／both…）或問同一個動詞；問句有數字、比較、剩下、每份 → 不答。"""
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    ql = 問.lower()
    if re.search(r"\d", 問) or re.search(r"(?i)\b(?:more|less|fewer|than|left|remain\w*|each|per|every|difference|need\w*|still|average|times|half|percent|rest|other|others|else|except|not|n't|only|first|second|third|last|extra|change|longer|shorter|older|younger|farther|far|fast|tall|long|old|wide|high|deep|heavy|cost|price|spare|before|after|now|then|initially|start|begin|originally|per|without|instead|another|would|could|should|left|altogether if)\b", 問):
        return None
    if not re.match(r"(?i)how (?:many|much)\b", 問):
        return None
    陳文 = " ".join(陳們)
    數句 = [s for s in 陳們 if re.search(_數RX, s)]
    if len(數句) != 1 or re.search(_禁陳, " ".join(數句), re.I) or re.search(r"\$", 陳文):
        return None                                   # 份都在同一個列舉句（多句＝時序帳／前後狀態，交量帳）
    if re.search(r"(?i)\b(?:now|left|double|twice|half|times|than|rest|remain\w*)\b", 陳文) or \
            re.search(r"(?i)\b(?:gave|gives|lost|loses|sold|sells|ate|eats|spent|spends|took|takes)\b", " ".join(s for s in 陳們 if not re.search(_數RX, s))):
        return None                                   # Now Mark has exactly double…／Mark gave some to Evan：背景句其實是增減或關係 → 不答                                   # Now Mark has exactly double…／some of his marbles：背景句其實是增減或關係 → 不答
    if re.search(r"(?i)\b(?:rest|remaining|remainder|pattern|trend|continues?|ratio|perimeter|width|length|wide|long|tall|each|per|every|left|times|twice|half|than)\b|\barea of\b|\d:\d", 陳文 + " " + 問):
        return None                                   # The rest is commercials／If this trend continues／ratio 5:2／perimeter → 不是單純列舉
    if re.search(r"(?i)\b(?:now|total|totally|altogether|in all|together|combined|then|after|before|later|more|another|first|second|third|fourth|last|next|other)\b", 數句[0]):
        return None                                   # 陳述給了合計／前後狀態／序數容器 → 不是單純列舉
    份 = _份帳(數句)
    if not 份 or len(份) < 2:
        return None
    if len(份) != len(re.findall(_數RX, 陳文)):
        return None                                   # 有數字不在份帳裡（【未用】）→ 不答
    頭們 = [h for _, h, _ in 份]
    if any(h is None for h in 頭們):
        return None
    單 = {h.lower() for h in 頭們 if h.lower() in _單位}
    if 單 and (len(單) > 1 or len(單) != len({h.lower() for h in 頭們})):
        return None                                   # hours＋minutes、grams＋eggs：單位不同 → 不答
    if 單 and next(iter(單)) in ("dollars", "dollar", "cents", "cent"):
        return None                                   # 錢的合計交錢的族（運費／折扣等增減詞）
    if 單 and not re.search(rf"(?i)\bhow much\b|\b{re.escape(next(iter(單))[:4])}", 問):
        return None
    if not 單 and re.match(r"(?i)how much\b", 問):
        return None
    # 減少動詞：問句要問同一個動詞
    動陳 = {_詞幹(w) for w in re.findall(r"[a-z']+", 陳文.lower())}
    動問 = {_詞幹(w) for w in re.findall(r"[a-z']+", ql)}
    減陳 = {_詞幹(w) for w in re.findall(r"[a-z']+", " ".join(數句).lower()) if w in _減}
    if 減陳 and not (減陳 <= 動問):
        return None
    # 問句區別字：只對到部分份 → 問部分
    共字 = re.sub(_數RX, " ", " ".join(s for s in 陳們 if not re.search(_數RX, s)))
    共前 = 數句[0][: re.search(_數RX, 數句[0]).start()]          # 列舉句第一個數之前（主詞＋動詞）＝每份共用
    份字 = [" ".join(re.findall(r"[A-Za-z']+", c[re.search(_數RX, c).start():])) for _, _, c in 份]
    份字[0] = " ".join(re.findall(r"[A-Za-z']+", 份[0][2][len(共前):] if 份[0][2].startswith(共前) else 份[0][2]))
    for w in re.findall(r"[A-Za-z']+", 問):
        wl = w.lower()
        if wl in _泛 or len(wl) < 3:
            continue
        中 = sum(1 for s in 份字 if _同字(wl, s))
        if 0 < 中 < len(份) and not _同字(wl, 共前):
            return None                               # green／Annie／yesterday 只對到部分份 → 問部分
    # 問的物：要等於每一份的物，或是背景句（沒數字的句子／列舉句的前段）講過的上位詞（appetizers／dangerous animals）
    問頭 = E._頭(re.sub(r"(?i)^how (?:many|much) ", "", 問))
    if 問頭 and 問頭.lower() not in _單位:
        全同 = all(h and C._同(h, 問頭) for h in 頭們)
        if not 全同:
            if any(h and C._同(h, 問頭) for h in 頭們):
                return None                           # bottles of soda＋apples 問 bottles → 部分
            if not (_同字(問頭.lower(), 共字) or _同字(問頭.lower(), 共前)):
                return None                           # reptiles／wheels／instruments：上位詞沒有背景撐著 → 不答
    # 人：問句點名一人，但份屬於不同的人 → 不答（Marcus 26 and Annie 37. How many did Marcus make?）
    名們 = {w for w in re.findall(r"\b[A-Z][a-z]+\b", " ".join(c for _, _, c in 份)) if w not in E._非名60}
    問名 = {w for w in re.findall(r"\b[A-Z][a-z]+\b", 問) if w not in E._非名60 and w != "How"}
    有合 = bool(re.search(_合標, 問, re.I))
    多人 = len(名們) >= 2 or bool(re.search(r"(?i)\b(?:his|her|their) (?:sister|brother|friend|mother|father|mom|dad|cousin|son|daughter|wife|husband)s?\b|\bthe other\b", " ".join(c for _, _, c in 份)))
    if 多人 and (len(問名) == 1 or re.search(r"(?i)\b(?:he|she|i|you)\b", 問)):
        return None                                   # Tom 5 and Sam 6. How many does Tom have in total? → 問單一個人 → 不答
    背景名 = {w for w in re.findall(r"\b[A-Z][a-z]+\b", 共字) if w not in E._非名60}
    if 問名 and 名們 and not (問名 <= 名們 | 背景名 | set(re.findall(r"\b[A-Z][a-z]+\b", 共前))):
        return None
    if 多人 and (名們 - 背景名) and (背景名 - 名們) and re.search(r"(?i)\b[A-Z][a-z]+ and [A-Z][a-z]+\b", 共字):
        return None                                   # Cally and Danny washed… Zoltan has…：份的人和背景介紹的人對不上 → 不答
    # 問句動詞＝份的動詞，或有合計詞，或 how many X are/were there
    同動 = any(v in 動陳 for v in 動問 - {_詞幹(w) for w in _泛} - {"how", "many", "much"} if len(v) >= 3 and v not in {_詞幹(h) for h in 頭們})
    if not (有合 or 同動 or re.search(r"(?i)\b(?:are|were|is|was) there\b", 問)):
        return None
    v = sum(x for x, _, _ in 份)
    return _ok(v, ["列舉合計：" + "＋".join(f"{x}（{h}）" for x, h, _ in 份) + f"＝{v}"])


# ─────────────── ② 目標還差【句級】 ───────────────
_目RX = [
    rf"(?i)\b(?:needs?|needed|will need|requires?|required) (?:to (?:have|get|collect|make|find|move|learn|read|buy|sell|raise|plant|bake|fill it with|reach|earn|save) )?(?:a total of |at least )?(?P<n>{_N})\b",
    rf"(?i)\bgoal is (?:to (?:\w+ ){{1,2}})?(?P<n>{_N})\b",
    rf"(?i)\b(?:the )?total (?:needed|required) is (?P<n>{_N})\b",
    rf"(?i)\b(?:required|needed|target) [a-z ]{{0,20}}?is (?P<n>{_N})\b",
    rf"(?i)\bagreed to \w+ (?P<n>{_N})\b",
    rf"(?i)\bwants? to (?:buy|get) an? (?P<n>{_N}) dollars? [a-z]+",
    rf"(?i)\bfill it with (?P<n>{_N})\b",
]
_有RX = rf"(?i)\b(?:has|have|had|already has|already have|got|gets|found|finds|saved|has saved|moved|has moved|collected|has collected|learned|has learned|covered|gathered|picked|made|read|raised|earned|bought|sold|planted|initially has|initially have|already|contains?|is at|is)\b(?:[a-z ]{{0,24}}?)\b(?:another |already )?(?P<n>{_N})\b"


def 目標還差(q):
    """【句級】目標句一個讀法、已有句一個讀法，記進同一本帳；問句「how many/much more … need／remain／to reach」另讀 → 目標−已有。
    手拆（asdiv-nluds-0347）：If he already has 247 nails（已有）｜he found another 144 in his toolshed（已有）｜he needs a total of 500 nails（目標）｜
      how many more nails does he need to buy → 500−247−144＝109。分歧：目標句在 if 子句尾巴、已有分兩句；舊路的目標差額要整題形狀。
    綁定：目標恰一個（wants to buy a $N X 可以多個相加）；其餘每個數都要讀成已有；問句不能有 than／each／per；目標≤已有 → 不答；單位要同。"""
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    if not re.match(r"(?i)how (?:many|much) more\b", 問) or re.search(r"(?i)\b(?:than|each|per|every|times|left over|change)\b", 問):
        return None
    if not re.search(r"(?i)\b(?:need|needs|needed|remain|remains|left|to reach|reach|should|must|have to|has to|to buy|to collect|to get|to fill|to go|to add|increase|to finish|to make|to move|to learn|to find|to save)\b", 問):
        return None
    陳文 = " ".join(陳們)
    if re.search(r"(?i)\b(?:each|per|times|twice|double|half|than|%|percent|lost|gave|spent|ate|used|broke|sold|left|of them)\b|\d+/\d+", 陳文):
        return None
    if re.search(r"(?i)\b(?:every|each) (?:day|week|month|year|night|morning)\b", 陳文) and not re.search(r"(?i)goal is to \w+ \d+ \w+ every", 陳文):
        return None
    目, 有, 用 = [], [], set()
    for s in 陳們:
        for rx in _目RX:
            for m in re.finditer(rx, s):
                if m.start("n") not in 用:
                    目.append((Fraction(m.group("n")), s, m))
                    用.add(m.start("n"))
    if not 目:
        return None
    if len(目) > 1 and not all(re.search(r"(?i)wants? to (?:buy|get)", m.group(0)) for _, _, m in 目):
        return None
    for s in 陳們:
        for m in re.finditer(_數RX, s):
            if m.start() in 用 and any(mm.start("n") == m.start() and ss is s for _, ss, mm in 目):
                continue
            前 = s[: m.start()]
            if not re.search(r"(?i)\b(?:has|have|had|got|gets|found|finds|saved|moved|collected|learned|covered|gathered|picked|made|read|raised|earned|bought|planted|baked|cooked|built|sewed|knitted|painted|wrote|contains?|is at|is|already|another|initially)\b[^.,;]{0,40}$", 前):
                return None
            if re.search(r"(?i)\b(?:wants?|need|needs|goal|required|total)\b[^.,;]{0,30}$", 前):
                return None
            有.append((Fraction(m.group(0)), s, m))
    if not 有:
        return None
    if len(目) + len(有) != len(re.findall(_數RX, 陳文)):
        return None
    # 單位：目標／已有的頭要同（省略不算）；錢只跟錢
    def 頭(s, m):
        if re.match(r"\s*dollars?\b", s[m.end():]):
            return "dollars"
        h = E._頭(s[m.end():])
        return h.lower() if h and h.lower() not in ("more", "new", "so", "already") else None
    頭們 = {頭(s, m) for _, s, m in 目 + 有} - {None}
    單 = {h for h in 頭們 if h in _單位}
    if len({h.rstrip("s") for h in 單}) > 1:
        return None                                   # inches＋feet、hours＋minutes → 不答
    物 = {h.rstrip("s") for h in 頭們 if h not in _單位}
    if len(物) > 1 or (物 and 單):
        return None                                   # 28 students … 19 pencils：已有和目標不是同一物 → 不答
    錢目 = any("dollar" in (頭(s, m) or "") for _, s, m in 目)
    錢有 = any("dollar" in (頭(s, m) or "") for _, s, m in 有)
    if 錢目 != 錢有:
        return None
    if re.search(r"(?i)\bmoney\b", 問) and not 錢目:
        return None
    # 材料：12 cups of flour／12 cups of sugar 不是同一物
    def 料(s, m):
        mm = re.match(r"\s*(?:[a-z]+ ){1,2}?of (?:the |his |her |their )?([a-z]+(?: [a-z]+)?)", s[m.end():], re.I)
        return (E._頭(mm.group(1)) or mm.group(1).split()[-1]).lower().rstrip("s") if mm else None
    料們 = {料(s, m) for _, s, m in 目 + 有} - {None}
    if len(料們) > 1:
        return None
    問料 = re.search(r"(?i)^how (?:many|much) more (?:[a-z]+ of )?([a-z]+)", 問)
    if 料們 and 問料 and 問料.group(1).lower().rstrip("s") not in 料們 | {h.rstrip("s") for h in 頭們} | {"money"}:
        return None
    # 人：目標的人、已有的人、問句的人要同一個（Zoltan has 17. Bob needs 30 → 不答）
    def 名(s, m):
        return {w for w in re.findall(r"\b[A-Z][a-z]+\b", s[: m.start()]) if w not in E._非名60 and w not in ("Each", "Every")}
    名們 = set().union(*(名(s, m) for _, s, m in 目 + 有)) | {w for w in re.findall(r"\b[A-Z][a-z]+\b", 問) if w not in E._非名60 and w != "How"}
    if len(名們) > 1:
        群 = re.findall(r"\b([A-Z][a-z]+) and ([A-Z][a-z]+)\b", 陳文)
        if not (re.search(r"\b(?:they|we)\b", 問) and any(set(g) >= 名們 for g in 群)):
            return None                               # 例外：Carey and Pat … They agreed to move 74 … 問 they → 兩人合起來是同一個帳
    v = sum(x for x, _, _ in 目) - sum(x for x, _, _ in 有)
    if v <= 0:
        return None
    return _ok(v, ["目標還差：目標 " + "＋".join(str(x) for x, _, _ in 目) + " − 已有 " + "＋".join(str(x) for x, _, _ in 有) + f"＝{v}"])


# ─────────────── ③ 兩量比差【句級】 ───────────────
def 兩量比差(q):
    """【句級】兩個數各讀成一份（數＋物＋子句的人），問句「how many more A than B」另讀：A、B 各對到恰一份 → A−B。
    手拆（asdiv-nluds-0320）：the chest contains 421 diamonds and 377 rubies（兩份）｜how many more diamonds are there than rubies
      → diamonds 對到 421、rubies 對到 377 → 44。分歧：前一句背景沒有數，舊路的比差族要求整題兩句。
    綁定：陳述恰兩個數、都讀成份；A 只對到一份、B 只對到另一份；陳述沒有增減動詞／倍數；A−B≤0 不答。"""
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    m = re.match(r"(?i)how (?:many|much) more (?P<a>.+?) than (?P<b>.+?)\?$", 問)
    if not m:
        return None
    陳文 = " ".join(陳們)
    數句 = [s for s in 陳們 if re.search(_數RX, s)]
    if re.search(_禁陳.replace(r"than|", ""), " ".join(數句), re.I) or re.search(r"(?i)\b(?:than|more|lost|gave|spent|ate|used|sold|added|bought|found|got)\b", " ".join(數句)):
        return None
    份 = _份帳(數句)
    if not 份 or len(份) != 2 or len(re.findall(_數RX, 陳文)) != 2:
        return None
    a, b = m.group("a"), m.group("b")
    a = re.sub(r"(?i)\b(?:are there|were there|is there|was there|does|do|did|has|have|had|is|are|was|were)\b.*$", "", a).strip() or a
    def 對(片, 另):
        ws = [w for w in re.findall(r"[A-Za-z']+", 片) if w.lower() not in _泛 and len(w) >= 3 and not _同字(w.lower(), 另)]
        if not ws:
            return None
        中 = [i for i, (_, _, c) in enumerate(份) if all(_同字(w.lower(), c) for w in ws)]
        return 中[0] if len(中) == 1 else None
    ia = 對(m.group("a"), m.group("b"))
    ib = 對(m.group("b"), m.group("a"))
    if ia is None or ib is None or ia == ib:
        return None
    def 動(c):
        return {_詞幹(w) for w in re.findall(r"[a-z]+", c.lower()) if w in _不規 or (w.endswith("ed") and len(w) > 4)} - {"be", "have"}
    va, vb = 動(份[ia][2]), 動(份[ib][2])
    if va and vb and not (va & vb):
        return None                                   # read 30 pages … wrote 18 pages：動詞不同 → 不答
    單 = {(h or "").lower() for _, h, _ in 份}
    if len(單) > 1 and 單 & _單位:
        return None
    v = 份[ia][0] - 份[ib][0]
    if v <= 0:
        return None
    return _ok(v, [f"兩量比差：{份[ia][0]}（{m.group('a')}）−{份[ib][0]}（{m.group('b')}）＝{v}"])


# ─────────────── ④ 率乘量【句級】 ───────────────
_名 = r"[a-z][a-z'-]*(?: [a-z][a-z'-]*){0,3}?"
_率RX = [
    # K X for every／in each／per／in a Y
    rf"(?P<k>{_N}) (?P<x>{_名}) (?:for|in|on|from|to) (?:each|every|one|a|an|1|per) (?P<y>{_名})(?=[ ,.?;]|$)",
    rf"(?P<k>{_N}) (?P<x>{_名}) per (?P<y>{_名})(?=[ ,.?;]|$)",
    # each／every Y has／having／with K X
    rf"\b(?:each|every) (?P<y>{_名}) (?:has|have|had|having|holds?|contains?|containing|gets?|weighs?|costs?|is|was|scored|earned|can hold|can carry|takes?|can take|with)(?: an? [a-z ]+? of| an? [a-z ]+?, with| about| around)? (?P<k>{_N}) (?P<x>{_名})(?=[ ,.?;]|$)",
    # It takes K X to VERB one／a Y
    rf"\bit takes (?P<k>{_N}) (?P<x>{_名}) to [a-z]+ (?:one|a|an|1) (?P<y>{_名})(?=[ ,.?;]|$)",
    # charges K dollars to VERB a Y／uses K X to VERB a Y
    rf"\b(?:charges?|uses?|needs?) (?P<k>{_N}) (?P<x>{_名}) to [a-z]+ (?:one|a|an|1) (?P<y>{_名})(?=[ ,.?;]|$)",
    # M Y …, (with) each (one) having K X（Y 取件數句的名詞）
    rf"(?P<y>[a-z]+)\b[^.?]*?, (?:with )?each (?:one |of them )?(?:having|has|with|containing|holding|weighing|costing) (?P<k>{_N}) (?P<x>{_名})(?=[ ,.?;]|$)",
    # Y were sold at K dollars each／3 touchdowns worth 7 points each／Our watermelons have 100 seeds each（Y＝同句 K 前面的字）
    rf"^(?P<y>[^.?]*?)\b(?:worth|at|for|have|has|had|having|with|weigh|weighs|cost|costs|is|are|was|were) (?P<k>{_N}) (?P<x>{_名}) each\b",
]
_數名RX = rf"(?<![\w/:.])(?P<n>{_N}) (?P<y>[a-z][a-z' -]{{0,40}})"
_別名 = {"kg": "kilograms", "kgs": "kilograms", "kilogram": "kilograms", "lbs": "pounds", "lb": "pounds", "pound": "pounds", "km": "kilometers",
       "kilometer": "kilometers", "cm": "centimeters", "bucks": "dollars", "buck": "dollars", "dollar": "dollars", "hr": "hours", "hrs": "hours",
       "mins": "minutes", "min": "minutes", "oz": "ounces"}


def _尾(片):
    ws = [_別名.get(w, w) for w in re.findall(r"[a-z]+", (片 or "").lower()) if w not in ("of", "the", "a", "an", "his", "her", "their")]
    return ws


def _名合(a, b):
    """a、b 兩個名詞片語有一個字同（單複數）→ True（cow herd／herds、candy bar／candy bars、teacup／tea cups、kg／kilograms）。"""
    A, B = _尾(a), _尾(b)
    if not A or not B:
        return False
    if any(C._同(x, y) for x in A for y in B if len(x) >= 3 and len(y) >= 3):
        return True
    a2, b2 = "".join(A).rstrip("s"), "".join(B).rstrip("s")
    return min(len(a2), len(b2)) >= 5 and (a2.endswith(b2) or b2.endswith(a2))


def 率乘量(q):
    """【句級】率句一個讀法（K X for every Y｜each Y has K X｜It takes K X to … one Y），件數句一個讀法（M Y），問句另讀（問 X 的總量）→ K×M。
    手拆（asdiv-nluds-0437）：they can get 268 kg of fruit for every row of strawberry plants（率 268 kg／row）｜there are 7 rows of strawberry plants（件數 7 rows）｜
      how many kilograms of strawberries → 268×7＝1876。分歧：kg／kilograms 同一單位；舊路的率乘量要三個數。
    綁定：全題恰兩個數（一率一件數）；件數的名詞要對到率的「每」那個名詞；問句問的是率的分子（同物或同單位、錢問 how much money）；
      問句有 each／per／every／left／more／average → 不答；時間單位不同（day／week）→ 不答。"""
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    陳文 = " ".join(陳們)
    陳數 = [Fraction(m.group(0)) for m in re.finditer(_數RX, 陳文)]
    陳數名 = {re.sub(r"\s+", " ", m.group(0)).lower() for m in re.finditer(rf"(?<![\w/:.]){_N} [a-z]+", 陳文)}
    問重 = [m.group(0).lower() for m in re.finditer(rf"(?<![\w/:.]){_N} [a-z]+", 問) if m.group(0).lower() in 陳數名]
    問數 = [Fraction(m.group(0)) for m in re.finditer(_數RX, 問)]
    if len(陳數) + len(問數) - len(問重) != 2 or len(問數) > 1:
        return None                                   # 恰兩個數（問句重述陳述的「數＋名」不算：in 5 dollars bills／all 4 continents）
    if re.search(r"(?i)\b(?:daily|weekly|monthly|yearly|hourly|nightly)\b|\b(?:a|an|per|each|every) (?:day|week|month|year|hour|night)\b", 陳文) and \
            re.search(r"(?i)\b(?:days?|weeks?|months?|years?|hours?|nights?)\b", 問):
        return None                                   # 5 sandwiches daily … in 4 weeks：時間率換算 → 不答
    主問 = re.search(r"\b(?:did|does|do|will|would|can|could|should|must) (?:the ([a-z]+)|(?:he|she|they|I|you|we|it)\b|([A-Z][a-z]+))", 問)
    數陳 = " ".join(s for s in 陳們 if re.search(_數RX, s))
    if 主問:
        if 主問.group(1) and not re.search(rf"(?i)\b{re.escape(主問.group(1)[:-1] if len(主問.group(1)) > 4 else 主問.group(1))}", 數陳):
            return None                               # How much did the teacher spend？帶數的句子沒有 teacher → 問別人 → 不答
        if 主問.group(2) and 主問.group(2) not in 陳文:
            return None
    if re.search(r"(?i)\b(?:each|per|every|average|left|remain\w*|more|less|fewer|than|rest|only|half|twice|double|times|percent|except|change|difference|extra|save[sd]?|other|after|before|now)\b|%", 問):
        return None
    陳查 = re.sub(r"(?i)\b(?:was|were|is|are) divided into (?=\d)", " has ", 陳文)
    if re.search(r"(?i)\b(?:than|half|twice|double|triple|times|left|remain\w*|rest|but|except|lost|gave away|ate|used up|percent|of them|out of|shar\w*|split\w*|divid\w*|equally|evenly|another|more|less|fewer|discount|off|tax|tip|fee|shipping|delivery|plus|extra|already|then|after|before|additional|drops?|added|adds?|total)\b|%|\d+/\d+", 陳查.replace("a total of", "")):
        return None
    if not re.match(r"(?i)how (?:many|much|far|long)\b|what (?:is|was) the total\b", 問):
        return None
    m = re.search(rf"(?i)(?P<n>{_N}) (?:pieces of )?(?P<k>{_N}) dollars? (?:dollar )?bills?\b", 陳文)
    if m:                                             # 10 pieces of $5 bills：件數＋面額在同一個名詞片語
        if len(陳數) != 2 or not re.search(r"(?i)\b(?:value|how much|money|amount|savings)\b", 問):
            return None
        k, n = Fraction(m.group("k")), Fraction(m.group("n"))
        return _ok(k * n, [f"率乘量：{n} 張 × 面額 {k} dollars ＝ {k * n}"])
    率們 = []
    for s in 陳們 + [問]:
        for j, rx in enumerate(_率RX):
            for m in re.finditer(rx, s, re.I):
                y = m.group("y")
                if j < len(_率RX) - 2:                # 「每」後面的名詞片語取中心詞（every cow herd → herd；each car wheel → wheel）
                    y = E._頭(s[m.start("y"):]) or y
                else:                                 # …, each having K X／K X each：「每」指同句前面的件數名詞 → y＝同句 K 前面整段
                    y = s[: m.start("k")]
                率們.append((Fraction(m.group("k")), m.group("x"), y, s, m.start("k"), j >= len(_率RX) - 2))
    if len({(id(r[3]), r[4]) for r in 率們}) != 1:
        return None                                   # 率要恰一個
    k, x, y, 率句, 率位, 前段 = 率們[0]
    if re.match(r"(?i)(?:of )?(?:them|it|those|these)\b", x):
        return None
    件 = []
    for s in 陳們 + [問]:
        for m in re.finditer(_數名RX, s):
            if s is 率句 and m.start("n") == 率位:
                continue
            if s is 問 and Fraction(m.group("n")) in 陳數:
                continue
            件.append((Fraction(m.group("n")), m.group("y"), s))
    if len(件) != 1:
        return None
    n, 件名, 件句 = 件[0]
    件頭 = E._頭(件名) or ""
    件名 = re.sub(r"(?i)\b(?:in|on|at|with|that|which|who|to|for|from|and|into|onto)\b.*$", "", 件名).strip(" ,") or 件名
    if not 前段 and y and len(y.split()) <= 3:
        y頭 = y.split()[-1]
        合 = bool(件頭) and (C._同(件頭, y頭) or _別名.get(件頭.lower(), 件頭.lower()).rstrip("s") == _別名.get(y頭.lower(), y頭.lower()).rstrip("s"))
        if not 合:
            a2, b2 = "".join(_尾(件名)).rstrip("s"), "".join(_尾(y)).rstrip("s")
            合 = len(b2) >= 5 and a2.endswith(b2)
    else:
        合 = bool(件頭) and _名合(件頭, y)
    if not 合:
        return None                                   # 件數的名詞不是「每」的那個名詞（four people vs passenger；cars vs car wheel）→ 不答
    ys = _尾(y)
    時 = r"^(?:second|minute|hour|day|week|month|year)s?$"
    if any(re.match(時, w) for w in ys) and not any(re.match(時, w) and any(C._同(w, z) for z in ys) for w in _尾(件名)):
        return None
    # 問句：問的是率的分子
    問名 = re.sub(r"(?i)^(?:how (?:many|much)|what (?:is|was) the total(?: number of| amount of)?) ", "", 問)
    問頭 = E._頭(問名)
    if re.match(r"(?i)how much money\b|how much (?:will|would|did|does|do)\b|what (?:is|was) the total (?:value|cost|amount|price)\b", 問):
        if not re.search(r"(?i)\b(?:dollars?|bucks|cents?)\b", x):
            return None
    elif re.match(r"(?i)how far\b", 問):
        if not re.search(r"(?i)\b(?:miles?|kilometers?|km|meters?|feet|yards?)\b", x):
            return None
    elif re.match(r"(?i)how long\b", 問):
        if not re.search(r"(?i)\b(?:minutes?|hours?|seconds?|days?)\b", x):
            return None
    elif re.match(r"(?i)what (?:is|was) the total area\b", 問):
        if not re.search(r"(?i)\b(?:acres?|square)\b", x):
            return None
    elif 問頭 is None and re.match(r"(?i)how many (?:did|does|do|will|would|can|could)\b", 問):
        if not re.search(r"(?i)\btotal|in all|altogether\b", 問):
            return None                               # how many did she get total?（物省略＝率的分子）
    else:
        if not 問頭 or not (_名合(問頭, x) or _名合(" ".join(_尾(問名)[:3]), _尾(x)[-1] if _尾(x) else "")):
            return None
        if _名合(問頭, y) and not _名合(問頭, x):
            return None
    v = k * n
    return _ok(v, [f"率乘量：每 {y} {k} {x} × {n} {件名} ＝ {v}"])


# ─────────────── ⑤ 總分差【句級】 ───────────────
_總RX = [
    rf"(?i)\b(?:a|the) (?:combined )?total (?:of )?(?P<t>{_N})\b",
    rf"(?i)(?<![\w/:.])(?P<t>{_N}) (?:[a-z]+ ){{0,4}}?(?:in total|in all|altogether|total|totals|combined)\b",
    rf"(?i)\btogether,? (?:they |we |the [a-z]+ )?(?:have|has|had|found|picked|weigh|weighed|collected|made|scored|got|earned|own|owned|read|sold|caught|planted|baked) (?:a total of )?(?P<t>{_N})\b",
    rf"(?i)\b(?:have|has|had|weigh|weighed|own|owned) (?P<t>{_N}) (?:[a-z]+ ){{0,3}}?together\b",
    rf"(?i)\b(?:the )?total (?:was|is|were|came to) (?P<t>{_N})\b",
]


def 總分差(q):
    """【句級】總量句一個讀法（a total of T｜T … in all／altogether｜together they have T｜The total was T），其餘每個數各讀成一份（誰／哪類＋數），
    問句另讀「沒給數的那一個」→ T−Σ份。
    手拆（asdiv-nluds-1030）：Matthew found 46 big, red apples（份：Matthew 46）｜Billie found some as well（沒數）｜Together they found 80 apples（總 80）｜
      How many apples did Billie find? → 問句的 Billie 不在任何份的子句裡 → 80−46＝34。
    綁定：總量恰一個；其餘數都是份；問句的區別字（人名／類別）不能出現在任何份的子句（出現＝問已給的份）；要有至少一個區別字；
      陳述有倍數／比較／每份／剩下 → 不答；差 ≤ 0 → 不答。"""
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    if not re.match(r"(?i)how (?:many|much|old)\b", 問) or re.search(r"(?i)\b(?:more|less|fewer|than|left|remain\w*|each|per|every|average|(?<!many )times|half|difference|now|then|after|before|total|altogether|in all|together|both|combined|change|extra|still)\b|\d", 問):
        return None
    陳文 = " ".join(陳們)
    if re.search(r"(?i)\b(?:than|twice|double|half|each|per|every|left|remain\w*|percent|more|less|fewer|after|before|then|now|equal(?:ly)?|same|average|ratio|but)\b|(?<!\d )\btimes\b|\btimes (?:as|more|less|the)\b|%|\d+/\d+", 陳文):
        return None
    if re.search(r"(?i)\b(?:a|an|one) (?:day|week|month|year|hour|minute|second|night|game|time)\b", 陳文):
        return None                                   # 6 bottles a day：率句，不是分類 → 不答
    總 = []
    for i, s in enumerate(陳們):
        for rx in _總RX:
            for m in re.finditer(rx, s):
                if (i, m.start("t")) not in [(j, p) for j, p, _ in 總]:
                    總.append((i, m.start("t"), Fraction(m.group("t"))))
    if not 總:
        # 沒寫 total：第一個數句只有一個數（67 medals are displayed），其他數都是同一物的子類（19 gold medals and 32 silver medals）
        數句 = [i for i, s in enumerate(陳們) if re.search(_數RX, s)]
        if len(數句) >= 2 and len(re.findall(_數RX, 陳們[數句[0]])) == 1:
            m0 = re.search(_數RX, 陳們[數句[0]])
            h0 = E._頭(陳們[數句[0]][m0.end():])
            後頭 = [E._頭(s[m.end():]) for i in 數句[1:] for m in re.finditer(_數RX, 陳們[i]) for s in [陳們[i]]]
            問頭 = E._頭(re.sub(r"(?i)^how many (?:[a-z]+ )??(?=[a-z]+ (?:are|were|is|was|did|do|does|have|has)\b)", "", 問)) if False else None
            if h0 and 後頭 and all(h and C._同(h, h0) for h in 後頭) and re.search(rf"(?i)^how many [a-z]+ {re.escape(h0[:-1])}", 問):
                總 = [(數句[0], m0.start(), Fraction(m0.group(0)))]
    if len(總) != 1:
        return None
    ti, tp, T = 總[0]
    if len(re.findall(_數RX, 陳們[ti])) != 1 or re.search(r"(?i)\b(?:one|two|three|four|five|six|seven|eight|nine|ten|first|second|third|fourth|single|identical)\b", 陳們[ti]):
        return None                                   # 總量句只能有總數（a total of 55 tree frogs, 10 …／to three schools）→ 不答
    if re.match(r"\s*[A-Z][a-z]+ and [A-Z][a-z]+ (?:have|has|had|own|owned)\b", 陳們[ti]) and not re.search(r"(?i)\btotal\b", 陳們[ti]):
        return None                                   # Sam and Erica have $91 together：量掛在 and 群組（使用者 12-05 00:36 例外；卡 使用者規則八-錢帳-反2 期望拒）
    if re.search(r"(?i)\b(?:one|single|apiece|identical)\b", 問):
        return None
    總頭 = E._頭(陳們[ti][tp:].split(" ", 1)[1] if " " in 陳們[ti][tp:] else "")
    for i, s in enumerate(陳們):
        if i != ti and re.search(r"(?i)\b(?:lost|gave away|spent|ate|sold|used|bought)\b", s) and not re.search(r"(?i)\b(?:lost|spent|ate|sold|used|bought)\b", 陳們[ti]):
            return None                               # 份句是增減動作（不是分類）→ 交量帳
    份 = []
    for i, s in enumerate(陳們):
        for c in re.split(r",? and (?=\S+ (?:\S+ )?\d)|,? and (?=\d)|, |; | and (?=[A-Z])", s):
            if len(re.findall(_數RX, c)) > 1:
                return None                           # 一個子句兩個數：份的區別字分不開 → 不答
            for m in re.finditer(_數RX, c):
                if i == ti and re.search(re.escape(m.group(0)), 陳們[ti][max(0, tp - 2): tp + len(m.group(0)) + 2]) and 陳們[ti].find(c) <= tp < 陳們[ti].find(c) + len(c) + 1:
                    continue
                份.append((Fraction(m.group(0)), c))
    if not 份 or len(份) + 1 != len(re.findall(_數RX, 陳文)):
        return None
    if len(份) > 3:
        return None
    總單 = (總頭 or "").lower() if (總頭 or "").lower() in _單位 else None
    for x, c in 份:
        mm = re.search(re.escape(str(x.numerator)) + r"\b", c)
        h = (E._頭(c[mm.end():]) or "").lower() if mm else ""
        if 總單 and h and h != 總單 and (h in _單位 or 總單 in ("dollars", "dollar", "cents")):
            return None                               # 總 55 dollars、份 4 notebooks：單位不同 → 不答
    # 問句區別字（去掉 P's 的 P、泛字、總句與每份共有的字）
    問2 = re.sub(r"\b[A-Za-z]+ ?'s\b", " ", 問)
    共 = 陳們[ti]
    目標 = []
    for w in re.findall(r"[A-Za-z]+", 問2):
        wl = w.lower()
        if wl in _泛 or len(wl) < 3 or wl in ("old", "weigh", "weighs", "find", "found", "have", "has"):
            continue
        中 = sum(1 for _, c in 份 if _同字(wl, c))
        if 中 == len(份) and (_同字(wl, 共) or (w[0].islower() and len(份) >= 1 and wl not in E._人群)):
            continue                                  # points／apples／live：總句和每份都有（或每份都有的動詞／物）→ 共用，不是區別字
        if 中 > 0:
            return None                               # 問的是已經給了數的那一份
        目標.append(wl)
    if not 目標:
        return None
    if re.match(r"(?i)how old\b", 問) and not re.search(r"(?i)\bages?\b", 陳文):
        return None
    v = T - sum(x for x, _ in 份)
    if v <= 0:
        return None
    return _ok(v, [f"總分差：總 {T} − 份 " + "＋".join(str(x) for x, _ in 份) + f"＝{v}（問 {' '.join(目標)}）"])


# ─────────────── ⑥ 總除【句級】 ───────────────
_平詞 = r"\b(?:equally|equal|evenly|the same number|the same amount|same number|same amount|divided|divides|divide|split|splits|share|shares|shared)\b"


def 總除(q):
    """【句級】總量句一個讀法（P has T X｜T X），份數句或率句一個讀法（into N equal Y｜for N days｜each ticket cost K），問句另讀：
      問「每一份多少」＝T÷N（平分）；問「幾份」＝T÷K（率除）。只收整除。
    手拆（asdiv-nluds-1601）：A farmer had 225 seeds to plant（總 225 seeds）｜He planted the same number of seeds each day（平分詞）｜
      it took him 5 days（份數 5 days）｜How many seeds did he plant per day?（問每份）→ 225÷5＝45。分歧：份數在 took him 5 days 這種子句裡，舊路的平分族要 among／into。
    綁定：全題恰兩個數；平分要有 equally／same number／divided／split 或問句 each of N；問每份要 each／per／every；不整除 → 不答；
      問句的物要是總量的物（或單位）；有 left／more／than／times → 不答。"""
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    陳文 = " ".join(陳們)
    全 = 陳文 + " " + 問
    數 = [(Fraction(m.group(0)), m) for m in re.finditer(_數RX, 全)]
    if len(數) != 2:
        return None
    if re.search(r"(?i)\b(?:left|remain\w*|more|less|fewer|than|times|twice|half|double|rest|but|except|about|approximately|around|percent|after|before|already|another|extra|lost|gave away|minus|himself|herself|themselves|myself|including|include|includes|plus|and (?:his|her|their|my) [a-z]+)\b|%|\d+/\d+|\d+\.\d+", 全):
        return None                                   # with his 2 brothers and himself：份數要 +1（A60 守過）→ 不答
    if not re.match(r"(?i)how (?:many|much|long)\b|what (?:would|will|is|was) the (?:length|weight|cost)\b", 問):
        return None
    (a, ma), (b, mb) = 數
    名a = (E._頭(全[ma.end():]) or "").lower()
    名b = (E._頭(全[mb.end():]) or "").lower()
    問名 = re.sub(r"(?i)^how (?:many|much) ", "", 問)
    問頭 = (E._頭(問名) or "").lower()
    每問 = re.search(r"(?i)\b(?:each|per|every|apiece)\b|\bin one\b", 問)
    平 = re.search(_平詞, 全, re.I) or re.search(rf"(?i)\beach of (?:his|her|their|the) {_N}\b", 問)
    # 平分：T X 平分給 N 份，問每份 → T÷N
    if 每問 and 平:
        T, n = (a, b) if a > b else (b, a)
        T名, n名 = (名a, 名b) if a > b else (名b, 名a)
        if not T名 or not n名 or C._同(T名, n名):
            return None
        if 問頭 and not (C._同(問頭, T名) or _別名.get(問頭, 問頭).rstrip("s") == _別名.get(T名, T名).rstrip("s")) and 問頭 not in ("much",):
            if not re.match(r"(?i)how much\b", 問):
                return None
        if T % n:
            return None
        v = T / n
        return _ok(v, [f"總除（平分）：{T} {T名} ÷ {n} {n名} ＝ {v}"])
    # 率除：K X per Y（或 It takes K X to make a Y／each Y costs K），T X 總量，問幾個 Y → T÷K
    if 每問:
        return None
    率們 = []
    for s in 陳們 + [問]:
        for j, rx in enumerate(_率RX[:5]):
            for m in re.finditer(rx, s, re.I):
                率們.append((Fraction(m.group("k")), m.group("x"), E._頭(s[m.start("y"):]) or m.group("y")))
        for m in re.finditer(rf"(?i)\b(?:each|every|one|a|an) (?P<y>[a-z]+(?: [a-z]+)?) (?:costs?|cost|is|was|weighs?) (?P<k>{_N}) (?P<x>[a-z]+)", s):
            率們.append((Fraction(m.group("k")), m.group("x"), m.group("y")))
        for m in re.finditer(rf"(?i)\b(?:charges?|costs?) (?P<k>{_N}) (?P<x>dollars) to [a-z]+ (?:a|an|one) (?P<y>[a-z]+)", s):
            率們.append((Fraction(m.group("k")), m.group("x"), m.group("y")))
    if len({(k, x) for k, x, _ in 率們}) != 1:
        return None
    k, x, y = 率們[0]
    T = b if k == a else a if k == b else None
    if T is None or T == k:
        return None
    T名 = 名a if T == a else 名b
    x頭 = (E._頭(x) or x.split()[0]).lower()
    if not (C._同(T名, x頭) or _別名.get(T名, T名).rstrip("s") == _別名.get(x頭, x頭).rstrip("s")):
        return None                                   # 總量和率的分子不是同一物／單位 → 不答
    y頭 = (y.split()[-1] if y else "").lower()
    if not 問頭 or not (C._同(問頭, y頭) or "".join(_尾(問名)[:2]).rstrip("s").endswith(y頭.rstrip("s")) or y頭.rstrip("s").endswith(問頭.rstrip("s"))):
        return None                                   # 問的要是「每」的那個名詞（幾件 tee-shirts／幾張 tickets）
    if T % k:
        return None
    v = T / k
    return _ok(v, [f"總除（率除）：{T} {T名} ÷ 每 {y} {k} {x} ＝ {v}"])


說法們 = (("列舉合計", 列舉合計), ("目標還差", 目標還差), ("兩量比差", 兩量比差), ("率乘量", 率乘量), ("總分差", 總分差), ("總除", 總除))
族 = {"列舉合計": "部分比例", "目標還差": "目標差", "兩量比差": "差比較", "率乘量": "率乘量", "總分差": "部分比例", "總除": "總量分配"}
觸發 = {"列舉合計": {"how many", "how much"}, "目標還差": {"more"}, "兩量比差": {"than"},
      "率乘量": {"each", "every", "per", " a ", " an ", "one", "takes", "bills"}, "總分差": {"how many", "how much", "how old"},
      "總除": {"how many", "how much", "how long"}}

# 本檔比 英文樣板_A1五十一 先被 import 時（循環 import，A1五十一 尾端的掛接拿到半成品而略過）→ 這裡補掛一次。
if not any(n == "列舉合計" for n, _ in E.說法們):
    E.說法們 = E.說法們 + 說法們
    E.族.update(族)
    E.觸發.update(觸發)
