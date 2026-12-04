# -*- coding: utf-8 -*-
r"""A1 第四十二任：綁定核對（【改動】，錯靠設計擋）＋ 新族（【新增】，接在 A1四十一 之後）。

一、綁定核對（主 agent 12-03：速度面積、時序帳、關係量 連續三族都是綁定漏掉 → 改工具讓它做不出來）
  英文讀解.解 最後：答案來自 A1 樣板族（過程尾巴「（A1…：族 樣板）」）時，呼叫 綁定核對(q, 族)；回理由就改成拒答。
  三種核對（哪一族開哪幾種＝資料，寫在 英文階梯\綁定政策.json；由 英文階梯\綁定掃描.py --定政策 從「現在答對的題」量出來：
  某核對在該族答對的題上 0 誤拒才開；沒登記的族用 "*" 預設）：
    人：問句裡的人名要在陳述裡出現過（If 子句算陳述）。換人反例：Tom 的量改成 Zoltan 的，問 Tom → 拒。
    物：陳述裡「數字／more／as many 後面的物」都要和所求的物一致（同詞，或查 常識\集合.屬於 是子類）；
        in／for／per／every… 後面的數是情境（in 1 hour），不算物。沒有所求物時，陳述的物要彼此一致。
    單位：陳述＋問句裡同一量綱（長度／時間／重量／容量）出現兩種單位 → 拒（族本身不換算時）。
  開關 --不要A1四十二綁定（只供兩臂量測）。
"""
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_政策檔 = HERE / "英文階梯" / "綁定政策.json"
_快 = {}

_非名 = set("""If How What When Where Which Who Why The A An In On At After Before During Each Every He She They It His Her Their
There This That Then So But And Now Today Yesterday Tomorrow Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February
March April May June July August September October November December Mr Mrs Ms Dr I We You Last Next One Two Three Four Five Six
Seven Eight Nine Ten Half Twice Assuming Given Since For From To With By Of As All Some Most Both Either Neither Each Every Over
Under About Per Only Also Then Than While Because Although However Therefore Including Excluding Altogether Together""".split())
_境介 = {"in", "for", "per", "every", "each", "within", "after", "over", "at", "by", "on", "during", "of", "before", "than"}
_數 = r"(?:\d+(?:[.,]\d+)*(?:/\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|dozen)"
_停 = set("""more less fewer than as of the a an and or times time each per every on in at from for to with by during this that
last next his her their its my our your total all some only just also about over under into out up down off away most many much
other another new old same then now if when while so but more taller older longer heavier bigger larger higher farther further
shorter younger lighter smaller lower cheaper extra additional different whole full half""".split())
_錢 = {"$", "dollar", "money", "cent", "buck"}
_量綱 = {}
for _g, _ws in (("長度", "mile kilometer meter foot feet inch centimeter millimeter yard"),
                ("時間", "second minute hour day week month year"),
                ("重量", "pound kilogram ounce gram ton"),
                ("容量", "gallon liter quart pint cup milliliter")):
    for _w in _ws.split():
        _量綱[_w] = _g


_不規則 = {"feet": "foot", "geese": "goose", "mice": "mouse", "children": "child", "people": "person", "women": "woman",
          "men": "man", "teeth": "tooth", "clothes": "clothes", "series": "series", "species": "species"}
# 數字後面常見、但不是「物」的詞（形容詞／副詞／量詞）：run 尾巴是這些就不算物
_非物 = set("""tall wide long high deep big old young wrong right correct correctly incorrectly yesterday today tomorrow altogether
together respectively ago left remaining percent sq square cubic times total apiece each overall instead later earlier already
alone again too even still back extra""".split())


# A1 第五十四任【改動】：-as／-us 結尾的單數名詞（canvas、gas、bus、cactus）去 s 會壞成 canva／canvase，
#   同一個物單複數被當兩種（NIM 段加總寬-1#3：8 times as many canvases … painted 1 canvas → 人模式物不一致）。只收列出的詞；A1五十四=0 → 舊版。
_單複54 = {"canvas": "canvas", "canvases": "canvas", "gas": "gas", "gases": "gas", "bus": "bus", "buses": "bus", "cactus": "cactus",
          "cactuses": "cactus", "cacti": "cactus", "atlas": "atlas", "atlases": "atlas", "bonus": "bonus", "bonuses": "bonus",
          "lens": "lens", "lenses": "lens", "walrus": "walrus", "walruses": "walrus", "octopus": "octopus", "octopuses": "octopus",
          "circus": "circus", "circuses": "circus", "iris": "iris", "irises": "iris", "virus": "virus", "viruses": "virus"}


def _單(w):
    w = w.lower()
    if w in _不規則:
        return _不規則[w]
    if w in _單複54 and __import__("os").environ.get("A1五十四") != "0":
        return _單複54[w]
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    if re.search(r"(?:ches|shes|sses|xes|uses|oes)$", w):
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    return w


def 拆(q):
    """→ (陳述們, 問句)；問句的 If／Given 子句算陳述"""
    s = [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z$\d])", q.strip()) if x]
    if not s or "?" not in s[-1]:
        return None
    陳, 問 = s[:-1], s[-1]
    m = re.match(r"(?i)^((?:if|given that|assuming) [^?]+?),\s*((?:how|what)\b.*)$", 問)
    if m:
        陳, 問 = 陳 + [m.group(1)], m.group(2)
    return 陳, 問


def _詞(s):
    return re.findall(r"\$|[A-Za-z]+(?:'s)?|\d+(?:[.,]\d+)*(?:/\d+)?%?|[^\sA-Za-z\d$]", s)


def 物們(s, 含境=False):
    """數字／$／more／as many 後面的物名。回 [frozenset(可能的物名)]：box of pens → {box, pen}（容器、內容都算）。
    含境=False：in／for／per… 後面的數（in 1 hour）跳過。人名（句中大寫）、-ed／-ly 詞、形容詞不算物。"""
    W = _詞(s)
    w = [x.lower() for x in W]
    out = []
    for i, x in enumerate(w):
        if x == "$":
            out.append(frozenset({"$"}))
            continue
        是數 = re.fullmatch(_數, x) is not None
        if not (是數 or x in ("more", "fewer", "less") or (x in ("many", "much") and i and w[i - 1] == "as")):
            continue
        if 是數 and i and w[i - 1] == "$":
            continue
        if 是數 and not 含境 and i and (w[i - 1] in _境介 or (i > 1 and w[i - 1] in ("a", "an", "the") and w[i - 2] in _境介)):
            continue
        run, j = [], i + 1
        while j < len(w) and j < i + 4:
            y = w[j]
            if not re.fullmatch(r"[a-z]+", y) or y in _停 or re.fullmatch(_數, y) or W[j][0].isupper():
                break
            run.append(y)
            j += 1
        while len(run) > 1 and re.search(r"ing$", run[-1]) and len(run[-1]) > 5 and _四三開():     # A1 四十三：4 hours waiting → hours（動名詞是活動，不是物）
            run.pop()
        if not run or run[-1] in _非物 or re.search(r"(?:ed|ly)$", run[-1]) and len(run[-1]) > 4:
            continue
        # A1 第五十一任【改動】：one third of what is left／a quarter of the rest 的 third／quarter 是分數詞不是物
        #   （NIM 第四輪 剩餘比例鏈-1#0 舊：A1三十七 答 64 被綁定誤拒「陳述有 left/third」）。A1五十一=0 → 舊版
        if os.environ.get("A1五十一") != "0" and len(run) == 1 and re.fullmatch(r"(?:half|halves|third|thirds|quarter|quarters|fourth|fourths|fifth|fifths|sixth|sixths|eighth|eighths|tenth|tenths)", run[0]):
            continue
        alt = {_單(run[-1])}
        if j + 1 < len(w) and w[j] == "of" and re.fullmatch(r"[a-z]+", w[j + 1]) and w[j + 1] not in _停:
            k = j + 1
            while k + 1 < len(w) and re.fullmatch(r"[a-z]+", w[k + 1]) and w[k + 1] not in _停 and k < j + 3:
                k += 1
            alt.add(_單(w[k]))
        out.append(frozenset("$" if a in _錢 else a for a in alt))
    return out


def 問物(問):
    m = re.search(r"(?i)\bhow (?:many|much) ((?:[a-z]+ ){0,3}?)(?:do|does|did|are|were|is|was|will|would|can|could|has|have|had|should|of|in|on|at|for|altogether|together|in total|to)\b", 問)
    if not m:
        return None
    run = [x for x in m.group(1).lower().split() if x not in _停]
    if not run:
        return None
    x = _單(run[-1])
    return "$" if x in _錢 else x


def _集合():
    if "S" not in _快:
        sys.path.insert(0, str(HERE))
        from 常識 import 集合 as S
        _快["S"] = S
    return _快["S"]


def 同物(x, y):
    if x == y:
        return True
    try:
        b = _集合().屬於(x, y)
        return b.get("種") == "答" and b.get("值") == 1
    except Exception:
        return False


def 人名們(s):
    return {w for w in re.findall(r"\b[A-Z][a-z]+\b", s) if w not in _非名}


def 核人(陳, 問, 比較=True):
    陳文 = " ".join(陳)
    問2 = re.sub(r"^\W*[A-Za-z]+", "", 問)          # 問句第一個字（Currently／Without…）大寫是句首，不算人名
    缺 = sorted(n for n in 人名們(問2) if not re.search(rf"\b{n}\b", 陳文))
    # A1 第五十二任【改動】：the Smiths＝Smith 一家（姓氏複數＝那一家人；train-1401 in the Smith house … the Smiths）；
    #   Districts 1 - 3＝District 1、2、3（編號實體的複數；train-2717）
    if 缺 and __import__("os").environ.get("A1五十二") != "0":
        缺 = [n for n in 缺 if not (n.endswith("s") and re.search(rf"\b{n[:-1]}\b", 陳文) and
                                   (re.search(rf"\bthe {n}\b", 問2) or re.search(rf"\b{n} \d+ ?(?:-|–|to|through) ?\d+\b", 問2)))]
    # A1 第五十九任【改動】（主 agent 急件 train-3309：how much will Denver charge to Danny for buying two birdhouses → 拒）：
    #   問句裡沒出現過的人只當「交易對方」（charge／sell／give／pay … to|for NAME），問句主詞是陳述裡的人 → 算綁上（對方不帶量）。
    #   反例：主詞換成新人（How much will Danny pay?）、或新人後面接 has/have/get（問他的量）→ 照舊拒。A1五十九=0 → 舊路。
    if 缺 and __import__("os").environ.get("A1五十九") != "0":
        主 = re.search(r"\b(?:will|would|does|did|do|should|must|can)\s+([A-Z][a-z]+)\b", 問)
        if 主 and 主.group(1) not in 缺 and re.search(rf"\b{主.group(1)}\b", 陳文):
            缺 = [n for n in 缺 if not (re.search(rf"\b(?:charge|charges|sell|sells|give|gives|pay|pays|bill|bills)\b[^?]*?\b(?:to|for)\s+{n}\b", 問2)
                                       and not re.search(rf"\b{n}\s+(?:has|have|had|get|gets|got|pays?|paid|buys?|bought|own|owns)\b", 問2))]
    if 缺:
        return f"人沒綁：問句的 {'、'.join(缺)} 陳述裡沒出現"
    if not 比較:
        return None
    # 只當參照（than N／as N）出現、自己從沒當過主詞或給過量的人 → 量沒給（換人反例：Zoltan has 24. Bob has half as many as Alice.）
    全文 = 陳文 + " " + 問
    for n in 人名們(陳文):
        前們 = []
        for m in re.finditer(rf"\b{n}\b", 全文):
            mp = re.search(r"(\w+)([^\w]*)$", 全文[:m.start()])
            後 = 全文[m.end():m.end() + 8]
            前們.append("" if re.match(r",? (?:who|whose)\b", 後) else
                       mp.group(1).lower() if mp and not re.search(r"[.!?;]", mp.group(2)) else "")
        if 前們 and all(p in ("than", "as") for p in 前們):
            return f"人沒綁：{n} 只當比較對象，沒給量"
    return None


def 核物(陳, 問):
    陳物 = [x for st in 陳 for x in 物們(st)]
    X = 問物(問)
    if X:
        壞 = sorted({"/".join(sorted(a)) for a in 陳物 if not any(同物(x, X) for x in a)})
        if 壞 and __import__("os").environ.get("A1五十四") != "0":
            # A1 第五十四任【改動】（NIM 關係量-換單位-1#1：7 more seashells than Finn … Finn gathered 2 shells → 所求 seashell、陳述有 shell）：
            #   複合名詞的中心詞簡稱（seashell→shell、toy car→car）指回前文的全稱：所求 X 以 x 結尾（x ≥4 字）、陳述裡也出現過全稱 X → 算綁上
            全 = {y for a in 陳物 for y in a}
            壞 = [b for b in 壞 if not (X in 全 and any(X != x and X.endswith(x) and len(x) >= 4 for x in b.split("/")))]
            # before／after school（work、breakfast…）是時段，不是物（NIM 月份日量-2#1）
            陳文54 = " ".join(陳)
            壞 = [b for b in 壞 if not all(re.search(rf"(?i)\b(?:before|after) {re.escape(x)}\b", 陳文54) for x in b.split("/"))]
        return f"物沒綁：所求 {X}，陳述有 {'、'.join(壞)}" if 壞 else None
    if len(set(陳物)) > 1:
        a0 = 陳物[0]
        for a in 陳物[1:]:
            if not any(同物(x, y) or 同物(y, x) for x in a for y in a0):
                return f"物沒綁：陳述的物 {'/'.join(sorted(a0))}、{'/'.join(sorted(a))} 不一致"
    return None


def 核單位(陳, 問):
    綱 = {}
    for st in 陳 + [問]:
        直 = [_單(w) for w in re.findall(rf"(?i)\b{_數} (?:square |cubic )?([a-z]+)", st)] if _四三開() else []   # A1 四十三：10 centimeters long（long 尾巴讓 物們 整段略過）
        for x in [x for a in 物們(st, 含境=True) for x in a] + [_單(w) for w in re.findall(r"(?i)\b(?:in|of|how many) ([a-z]+)\b", st)] + 直:
            x = _不規則.get(x, x) if _四三開() else x          # square feets（題目錯字）→ feet → foot
            g = _量綱.get(x)
            if g:
                綱.setdefault(g, set()).add(x)
    for g, us in 綱.items():
        if len(us) > 1:
            return f"單位沒綁：{g} 有 {'、'.join(sorted(us))}"
    return None


def 核主(陳, 問):
    """A1 第四十三任：單主核對（換人反例 Zoltan can type 65 words… Mike cannot use his right hand… → 兩個帳主）。
    每句句首的人名（可帶 On his birthday, ／If 這類前導）＋問句裡的人名，合起來只能一個；單主的族才開（政策量出來）。"""
    名 = set()
    for st in 陳:
        for 前 in ("", r"[^,.]{0,40},\s*"):
            m = re.match(rf"^\W*{前}(?:(?:[Ii]f|[Ww]hen|[Gg]iven that|[Aa]ssuming|[Aa]fter|[Bb]efore)\s+)?(?:(?:Mr|Mrs|Ms|Dr)\.?\s+)?([A-Z][a-z]+)(?=['’]s\b|,|\s+(?:[a-z]+ly\s+|then\s+|also\s+|just\s+)?"
                         r"(?:[a-z]+(?:s|ed)|has|had|is|was|can|cannot|could|will|would|did|does|do|and|bought|gave|took|made|ate|sold|"
                         r"got|spent|ran|went|saw|read|wrote|drove|rode|paid|left|lost|found|kept|sent|built|grew|drew|threw|caught|won|swam|"
                         r"began|brought|came|chose|cut|dug|fed|flew|forgot|gets|hid|hung|knew|led|lent|met|put|quit|rang|sang|sat|shot|"
                         r"slept|sold|spun|stood|stole|swept|taught|told|thought|tore|understood|wore|wove|wanted|needed)\b)", st)
            if m and m.group(1) not in _非名:
                名.add(m.group(1))
                break
    問2 = re.sub(r"^\W*[A-Za-z]+", "", 問)
    名 |= 人名們(問2)
    return f"主沒綁：帳主有 {'、'.join(sorted(名))}" if len(名) > 1 else None


_同快 = {}


def _同快查(x, y):
    k = (x, y, __import__("os").environ.get("A1五十三"))      # A1 第五十三任：集合事實的新列由 A1五十三 開關控制 → 快取分臂，不然臂0 的結果會被臂1 沿用
    if k not in _同快:
        _同快[k] = 同物(x, y)
    return _同快[k]


def 核孤(陳, 問):
    """A1 第四十三任：孤物核對（比 物 寬：物 要「陳述的物都綁所求」，很多族本來就有別的物會誤拒）。
    只擋「孤物」：數字後面的物，不是所求物、整題只出現這一次、也跟題目裡別的名詞都沒有類屬關係（集合.屬於 兩向）。
    換物反例 Ann scored 90% on a test. She got 3 pebbles wrong. How many questions… → pebbles 孤 → 拒；
    合法題 Sam invites 5 friends… each person uses 4 cups → friend 屬於 person → 不孤。"""
    X = 問物(問)
    if not X:
        return None
    全 = " ".join(陳) + " " + 問
    詞們 = [_單(w) for w in re.findall(r"[A-Za-z]+", 全) if len(w) > 2 and w.lower() not in _停]
    計 = {}
    for w in 詞們:
        計[w] = 計.get(w, 0) + 1
    # 名詞候選（比對類屬用，不全詞比對以免慢）：數字後的物＋限定詞後的詞
    名詞 = {x for st in 陳 + [問] for a in 物們(st, 含境=True) for x in a}
    名詞 |= {_單(w) for w in re.findall(r"(?i)\b(?:the|his|her|their|a|an|each|every|per|of|some|all|other) ([a-z]{3,})", 全) if w.lower() not in _停}
    for st in 陳:
        st = re.sub(r"(?i)\b(?:" + "|".join(sorted(_非物)) + r")\b", " ", st)       # 3 pebbles wrong → 3 pebbles
        for a in 物們(st):
            if "$" in a or any(_同快查(x, X) or _同快查(X, x) for x in a):
                continue
            if any(計.get(x, 0) >= 2 for x in a):
                continue
            if any(_量綱.get(x) for x in a):
                continue
            別 = {w for w in 名詞 if w not in a and w != X}
            if any(_同快查(x, w) or _同快查(w, x) for x in a for w in 別):
                continue
            return f"孤物：{'/'.join(sorted(a))} 整題只出現一次、跟所求 {X} 和別的名詞都沒有關係"
    return None


核們 = {"人": 核人, "物": 核物, "單位": 核單位, "主": 核主, "孤": 核孤}
# A1 第五十二任【改動】：關係網通用（sympy 聯立、唯一解、數字全吃）解得出來＝只當比較對象的人已被別的等式定住
#   （train-1101 Olaf：Beckett 12＝Olaf−3、Shannen＝Olaf−2 → Olaf 15；train-3176 Rebecca：三人年齡和 35）→ 這族不查「只當比較對象」。
#   換人反例（Sam 30、Maya＝Pat/3＋4）本來就解不出唯一解，照拒。A1五十二=0 → 舊版。
核們["人寬"] = lambda 陳, 問: 核人(陳, 問, 比較=False)


def 政策():
    if "P" not in _快:
        try:
            _快["P"] = json.load(open(_政策檔, encoding="utf-8"))
        except Exception:
            _快["P"] = {}
    return _快["P"]


def 核(q, 項們):
    """跑指定核對，回第一個理由或 None（掃描程式也用）"""
    p = 拆(q)
    if not p:
        return None
    陳, 問 = p
    for k in 項們:
        try:
            why = 核們[k](陳, 問)
        except Exception:
            why = None
        if why:
            return why
    return None


def 綁定核對(q, 族):
    """英文讀解.解 呼叫：族＝「A1三十三:A1三十四:關係鏈」這種名字；回 拒答理由 或 None"""
    if "--不要A1四十二綁定" in sys.argv:
        return None
    P = 政策()
    d = P.get("族", {}).get(族, P.get("*", {}))
    try:                                  # A1 第四十四任【改動】多人族 名（單現名）核對；環境變數 A1四十四=0 → 不掛
        import 英文樣板_A1四十四 as _A44
        if not _A44.全關():
            _A44.掛上()
            why = _A44.排核對(q, 族)          # 所求單位排除語（不看政策，A1 族全開）
            if why:
                return why
            if _A44.已內核(族):               # 說法重讀：內層已照真正的族核過改寫後的題
                return None
    except ImportError:
        pass
    項 = [k for k in ("人", "物", "單位", "主", "孤", "名", "認", "零") if d.get(k) and (k not in ("主", "孤") or _四三開()) and k in 核們]
    if 族.endswith("關係網通用·關係網通用") and __import__("os").environ.get("A1五十二") != "0":
        項 = ["人寬" if k == "人" else k for k in 項]
    return 核(q, 項)


def _四三開():
    """A1 第四十三任的改動（主 核對、動名詞不算物）兩臂量測開關：環境變數 A1四十三=0 → 關"""
    import os
    return os.environ.get("A1四十三") != "0" and "--不要A1四十三" not in sys.argv


# ─────────────────────────── 二、新族（【新增】）───────────────────────────
# 族的說法對照在 英文階梯\說法表.jsonl 的 "線": "A1" 行。綁定：每族答前再跑一次 核(q, 人／物／單位)，數字要全部吃完。
from fractions import Fraction


def _F(s):
    s = s.strip()
    if "/" in s:
        a, b = s.split("/")
        return Fraction(int(a), int(b))
    return Fraction(s)


_詞數 = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}
_數RX = r"\d+(?:\.\d+)?(?:/\d+)?"


def _數們(s):
    return re.findall(rf"(?<![\w.]){_數RX}(?![\w/])", s) + [w for w in re.findall(r"(?i)\b[a-z]+\b", s) if w.lower() in _詞數]


def _ok(v, 過程):
    return {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}


def _開(名):
    return "--不要A1四十二樣板" not in sys.argv and f"--不要A1四十二{名}" not in sys.argv


_月 = "January|February|March|April|May|June|July|August|September|October|November|December"


def 月份日量(q):
    """train-90（主 agent 手拆）：in M1, M2 and M3 ＋ 每天的量（a U in the morning and b U in the afternoon；現在式習慣句＝每天一次，
    同一天的兩段相加）＋ 問 how many U … for all (N) months → Σ月份天數（查 換算.json 月份天數，2 月預設 28）× 每天量。"""
    s = [x for x in re.split(r"(?<=[.!?])\s+", q.strip()) if x]
    if len(s) < 2 or "?" not in s[-1]:
        return None
    ml = re.findall(rf"\b(?:{_月})\b", " ".join(s[:-1]))
    if len(ml) < 2 or len(set(ml)) != len(ml):
        return None
    問 = s[-1]
    問k = None
    mq = re.match(r"(?i)^how many (?P<U>[a-z]+)(?: of [a-z]+)? (?:will|does|did|do|would) (?:he|she|they|[A-Z][a-z]+) (?:need|use|feed|eat|give|drink)\b.*\bfor (?:all (?:the )?)?(?P<k>[a-z]+|\d+) months\?$", 問)
    if not mq and __import__("os").environ.get("A1五十四") != "0":
        # A1 第五十四任【新增】問句換說法（NIM 月份日量-2：for both months／for those two months／for the entire two-month period）：
        #   both＝2；數字照讀，仍要等於列出的月份數
        mq = re.match(r"(?i)^how many (?P<U>[a-z]+)(?: of [a-z]+)? (?:will|does|did|do|would) (?:he|she|they|[A-Z][a-z]+) (?:need|use|feed|eat|give|drink)\b.*"
                      r"\bfor (?:(?P<b>both) months|(?:those|these|the) (?P<k>[a-z]+|\d+) months|the (?:entire |whole )?(?P<k2>[a-z]+|\d+)-month period)\?$", 問)
        if mq:
            k = "2" if mq.group("b") else (mq.group("k") or mq.group("k2"))
            mq = re.match(r"(?i)^how many (?P<U>[a-z]+)", 問)
            問k = k
    if not mq:
        return None
    k = 問k or mq.group("k")
    k = k.lower()
    if k == "both" and __import__("os").environ.get("A1五十四") != "0":
        k = "2"          # A1 第五十四任：for both months＝2 個月（舊版這裡查不到 both → 不答）
    k = _詞數.get(k, int(k) if k.isdigit() else None)
    if k != len(ml):
        return None
    U = _單(mq.group("U"))
    量句 = [x for x in s[:-1] if _數們(x)]
    if len(量句) != 1:
        return None
    段們 = re.findall(rf"(?i)\b({_數RX}) ([a-z]+) (?:of [a-z]+ )?(?:in the (morning|afternoon|evening)|at (night|noon|lunch|dinner))", 量句[0])
    if len(段們) < 2 and __import__("os").environ.get("A1五十四") != "0":
        # A1 第五十四任【新增】日內時段換說法（NIM 月份日量-2#1：2 cups before school and 3 cups after school）：before／after X＝一天裡的兩段
        段們 = [(n, u, f"{a} {b}", "") for n, u, a, b in
               re.findall(rf"(?i)\b({_數RX}) ([a-z]+) (?:of [a-z]+ )?(before|after) (school|work|breakfast|lunch|dinner)\b", 量句[0])]
    if len(段們) < 2 or len(_數們(量句[0])) != len(段們) or len({x[2] or x[3] for x in 段們}) != len(段們):
        return None
    if any(_單(u) != U for _, u, _, _ in 段們):
        return None
    if re.search(r"(?i)\b(?:every|each|per|a) (?:other|week|month|weekend)\b|\btimes\b", 量句[0]):
        return None
    日 = sum(_F(n) for n, _, _, _ in 段們)
    try:
        import 英文樣板_A1三十一 as A31
        天們 = [A31.查天數(m) for m in ml]
    except Exception:
        return None
    if any(t is None for t in 天們):
        return None
    總天 = sum(t[0] for t in 天們)
    return _ok(日 * 總天, [f"短句：每天＝{'＋'.join(f'{n} {u}（{a or b}）' for n, u, a, b in 段們)}＝{日} {U}（現在式習慣句＝每天一次）",
                         f"短句：月份 {'、'.join(ml)} 天數 {'＋'.join(str(t[0]) for t in 天們)}＝{總天}（{t[1] if (t := 天們[0]) else ''} 等；2 月預設 28）",
                         f"所求：{日}×{總天}"])


_單位別 = {"km": "kilometer", "kms": "kilometer", "hr": "hour", "hrs": "hour", "min": "minute", "mins": "minute", "mi": "mile"}


def _正單(w):
    w = w.lower()
    return _單(_單位別.get(w, w))


def 求速率換單位(q):
    """train-2293（主 agent 手拆）：S V D U1 in T U2 ＋ 問 speed in U3 per U4 → (D×U1→U3) ÷ (T×U2→U4)；換算查 知識庫\\換算.json
    （借 英文樣板_A1四十._比值）；U1、U3 同量綱，U2、U4 是時間。只有一個距離、一個時間。"""
    s = [x for x in re.split(r"(?<=[.!?])\s+", q.strip()) if x]
    if len(s) != 2:
        return None
    m = re.match(rf"(?i)^(?:A|An|The) [a-z]+ (?:runs|ran|walks|walked|swims|swam|drives|drove|rides|rode|cycles|cycled|travels|traveled|travelled|covers|covered) (?P<d>{_數RX}) (?P<U1>[a-z]+) in (?P<t>{_數RX}) (?P<U2>[a-z]+)\.$", s[0]) or \
        re.match(rf"^(?:[A-Z][a-z]+) (?:runs|ran|walks|walked|swims|swam|drives|drove|rides|rode|cycles|cycled|travels|traveled|travelled|covers|covered) (?P<d>{_數RX}) (?P<U1>[a-z]+) in (?P<t>{_數RX}) (?P<U2>[a-z]+)\.$", s[0])
    mq = re.match(r"(?i)^what (?:is|was) (?:his|her|its|their|the) (?:average )?speed in (?P<U3>[a-z]+) (?:per|an|a) (?P<U4>[a-z]+)\?$", s[1])
    if not m or not mq:
        return None
    import 英文樣板_A1四十 as A40
    U1, U2, U3, U4 = (_正單(m.group("U1")), _正單(m.group("U2")), _正單(mq.group("U3")), _正單(mq.group("U4")))
    if not (A40._是時(U2) and A40._是時(U4)) or A40._是時(U1) or A40._是時(U3):
        return None
    距比 = A40._比值(U1, U3)
    時比 = A40._比值(U2, U4)
    if 距比 is None or 時比 is None:
        return None
    d, t = _F(m.group("d")) * 距比, _F(m.group("t")) * 時比
    if t == 0:
        return None
    return _ok(d / t, [f"短句：距離＝{m.group('d')} {U1}＝{d} {U3}；時間＝{m.group('t')} {U2}＝{t} {U4}（換算.json）",
                       f"所求：速率＝距離÷時間＝{d}÷{t}（{U3} per {U4}）"])


def 買齊差額(q):
    """train-305：S wants to (earn enough money to) buy N X ＋ Each X costs $p ＋ If S already has $h ＋ 問 how much (more money)
    does S need (to save up) → N·p − h。物：buy 的 X＝Each X；人：三句同一人（代名詞或同名）。"""
    s = [x for x in re.split(r"(?<=[.!?])\s+", q.strip()) if x]
    if len(s) != 3:
        return None
    m1 = re.match(rf"^([A-Z][a-z]+) wants to (?:earn enough money to |save (?:up )?(?:enough )?(?:money )?to )?buy ({_數RX}) (?:new )?([a-z]+)\.$", s[0])
    m2 = re.match(rf"(?i)^Each ([a-z]+) costs \$({_數RX})\.$", s[1])
    m3 = re.match(rf"^If (?P<a>[A-Z][a-z]+|he|she) already has \$(?P<h>{_數RX}), how much (?:more )?(?:money )?(?:does|will) (?P<b>[A-Z][a-z]+|he|she) need(?: to save(?: up)?)?\?$", s[2])
    if not (m1 and m2 and m3):
        return None
    人 = m1.group(1)
    if any(x not in (人, "he", "she") for x in (m3.group("a"), m3.group("b"))):
        return None
    if _單(m1.group(3)) != _單(m2.group(1)):
        return None
    n, p, h = _F(m1.group(2)), _F(m2.group(2)), _F(m3.group("h"))
    v = n * p - h
    if v <= 0:
        return None
    return _ok(v, [f"短句：要買 {n} {m1.group(3)}，每個 ${p} → 總價＝{n * p}", f"短句：已有 ${h}", f"所求：還要存＝{n * p}−{h}"])


def 件數乘長換單位(q):
    """train-2866：There are N X that are each M U1 long ＋ 問 how many U2 will S spend (watching) → N·M 換成 U2（換算.json）。"""
    s = [x for x in re.split(r"(?<=[.!?])\s+", q.strip()) if x]
    ms = [re.search(rf"\bThere are ({_數RX}) ([a-z]+) that are each ({_數RX}) ([a-z]+) long\.$", x) for x in s[:-1]]
    ms = [m for m in ms if m]
    mq = re.search(r"(?i)\bhow many ([a-z]+) will (?:he|she|they|[A-Z][a-z]+) spend (?:watching|reading|listening to|playing) (?:the|all|them|it)\b[^?]*\?$", s[-1])
    if len(ms) != 1 or not mq or len([x for x in _數們(q) if x.lower() != "one"]) != 2:      # in one sitting／one after the other 不是量
        return None
    if re.search(r"(?i)\b(?:break|pause|minutes? between|twice|again|skip)", s[-1]) and not re.search(r"(?i)\bno breaks\b", s[-1]):
        return None
    m = ms[0]
    import 英文樣板_A1四十 as A40
    U1, U2 = _單(m.group(4)), _單(mq.group(1))
    if not (A40._是時(U1) and A40._是時(U2)):
        return None
    k = A40._比值(U1, U2)
    if k is None:
        return None
    v = _F(m.group(1)) * _F(m.group(3)) * k
    return _ok(v, [f"短句：{m.group(1)} {m.group(2)} × 每個 {m.group(3)} {U1}＝{_F(m.group(1)) * _F(m.group(3))} {U1}",
                   f"短句：1 {U1}＝{k} {U2}（換算.json）", f"所求：{v} {U2}"])


族們 = (("月份日量", 月份日量), ("求速率換單位", 求速率換單位), ("買齊差額", 買齊差額), ("件數乘長換單位", 件數乘長換單位))


def 試(q):
    """英文樣板_A1三十三.試 尾端（A1四十一 之後）呼叫：回 (族名, 結果) 或 None。"""
    if "--不要A1四十二樣板" in sys.argv:
        return None
    for 名, f in 族們:
        if f"--不要A1四十二{名}" in sys.argv:
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return 名, r
    return None
