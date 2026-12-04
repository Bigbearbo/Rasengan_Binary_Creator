# -*- coding: utf-8 -*-
r"""A1 第四十四任：多人族綁定（【改動】，錯靠設計擋；接 A1四十二 出口綁定核對＋A1四十三 主／孤）。

多人族（最大公因數換人、清單合計 Cally／Danny、列舉平均、和關係、反向距離…）每一筆帳都有自己的主人；
主（單主）核對在這些族會誤拒（本來就有兩三個人），所以以前政策只能關掉。這裡改成「每個人都要被綁住」：
  名（單現名核對）：題目裡的人名，每一個都要出現 ≥2 次（自己的帳＋被問／被點名／被介紹），
      只出現一次＝這筆帳的主人沒人認領，或是被問的人沒有帳 → 拒。
      換人反例：Zoltan has 39 headphones… Tim wants to sell… → Zoltan 只出現一次 → 拒；
               Cally and Danny washed… Zoltan has 10 white shirts… while Danny has… → Zoltan 一次、Cally 只剩介紹一次 → 拒。
      合法多人題：Marcus, Humphrey, and Darrel are bird watching. Marcus sees 7… → 每人 2 次 → 過。
      免責（只出現一次也算有主）：親屬／同伴同位語（his friend Pete）、to／by／with 後的對象、ratio of A to B、
      真清單（≥2 個只出現一次的人各自「名字＋動詞＋數」：Ryan passed out 42, Alyssa passed out 67…）、主角＋親屬題的主角。
      相鄰大寫字連成一個名字（Li Na）；句首字要後面接動詞／'s／and 才算人名。
  認（帳要有人認領）：每個人名至少在一個有數的子句裡；只出現在介紹句／意圖句／問句＝沒帳 → 拒。
  零（數字後的孤物）：A1四十二.物們 把 of／at 後的數當情境略過（a total of 700 pebbles），這裡直接看數字後的片語。
  哪一族開哪幾種＝綁定政策.json（綁定掃描.py --定政策 在答對種子上 0 誤拒才開）。
二、新族（【新增】，A1三十三.試 尾端、A1四十三 之後）：NIM 第三輪換說法——百分比補集寬、正確率反推、百分比分割差寬、部分補集寬、時序帳說法重讀。
  開關：環境變數 A1四十四=0 → 本任全部關（外池.py 判 --基 "A1四十四=0" --臂 "A1四十四=1"）；--不要A1四十四<族>。
"""
import os
import re
import sys

import 英文樣板_A1四十二 as A42


def 全關():
    return "--不要A1四十四" in sys.argv or os.environ.get("A1四十四") == "0"


_句首動 = re.compile(r"^(?:['’]s\b|,|\s+(?:(?:[a-z]+ly|then|also|just|and|or)\s+)?"
                    r"(?:[a-z]+(?:s|ed)|has|had|is|was|are|were|can|cannot|could|will|would|did|does|do|bought|gave|took|made|ate|sold|"
                    r"got|spent|ran|went|saw|read|wrote|drove|rode|paid|left|lost|found|kept|sent|built|grew|drew|threw|caught|won|swam|"
                    r"began|brought|came|chose|cut|dug|fed|flew|forgot|hid|hung|knew|led|lent|met|put|quit|rang|sang|sat|shot|"
                    r"slept|spun|stood|stole|swept|taught|told|thought|tore|wore|wove|and|,)\b)")


def 名位(q):
    """回 [(人名, 起, 迄)]。相鄰大寫字連成一個名字（Li Na）；句首字要後面接動詞／'s／and／, 才算人名。"""
    out = []
    句首們 = {0} | {m.end() for m in re.finditer(r"[.!?]\s+|[\"“]\s*", q)}
    toks = [m for m in re.finditer(r"\b[A-Z][a-z]+\b", q) if not (m.group(0) in A42._非名 or m.group(0) in _非人 or
                                                                  (m.group(0).endswith("ly") and q[m.end():m.end() + 1] == ","))]   # Currently, …（Cally 是人名）
    i = 0
    while i < len(toks):
        j = i
        while j + 1 < len(toks) and re.fullmatch(r" ", q[toks[j].end():toks[j + 1].start()]):
            j += 1
        a, b = toks[i].start(), toks[j].end()
        i = j + 1
        首 = a in 句首們 or (a < 3 and re.fullmatch(r"\W*", q[:a]) is not None)
        if 首 and not _句首動.match(q[b:b + 40]):
            continue
        out.append((q[a:b], a, b))
    return out


def 名計(q):
    """回 {人名: 次數}"""
    計 = {}
    for w, _, _ in 名位(q):
        計[w] = 計.get(w, 0) + 1
    return 計


_親 = (r"(?:friends?|sisters?|brothers?|cousins?|nephews?|nieces?|sons?|daughters?|children|kids|classmates?|teammates?|neighbou?rs?|"
      r"parents?|mother|father|mom|dad|aunt|uncle|grandmother|grandfather|grandma|grandpa|wife|husband|partner|coworkers?|colleagues?|"
      r"roommates?|boss|coach|teacher|students?|employees?|workers?|helpers?)")


def _清單帳(q, a, b):
    """名字＋動詞開頭、子句裡有數、不是合稱主詞（Sam and Zoltan collected… 不算）"""
    if re.search(r"[A-Z][a-z]+,? and\s+$", q[max(0, a - 30):a]) or re.match(r",? and [A-Z][a-z]+", q[b:]):
        return False
    if re.match(r"\s+(?:(?:[a-z]+ly|also|then|just)\s+)?(?:[a-z]+(?:s|ed)|has|had|is|was|got|spent|ran|ate|sold|made|gave|took|bought|paid|won|read|drove|rode|swam|caught|found|lost|kept|sent|grew|drew|threw)\b", q[b:]):
        子 = re.split(r"[,;.?!]|\s+(?:and|but|while|whereas)\s+", q[b:])[0]
        return _有數.search(子) is not None
    return False


def _免(q, w, a, b, 多人):
    """只出現一次的名字，在這些位置不算「沒人認領」：
      親屬／同伴名詞後的同位語（his friend Pete、his three nephews Alan, Ben and Carl）；
      to／by／with／from 後的對象（gave 1/4 to Allan、collected by Anie）；ratio of … 名 … to … 名 的比例帳；
      三人以上題裡「名字＋動詞」開頭、子句裡有數的人（Ryan passed out 42 flyers, Alyssa passed out 67…：清單裡各自有帳）。"""
    前 = q[max(0, a - 60):a]
    if re.search(rf"(?i)\b{_親}(?: [A-Z][a-z]+)?(?:,? (?:and )?[A-Z][a-z]+)*,? (?:and )?$", 前) or re.search(rf"(?i)\b{_親},? $", 前):
        return True
    m人 = re.search(r"\b([a-z]{3,})\s+(?:[A-Z][a-z]+,?\s+(?:and\s+)?)*$", 前)       # three apprentices Emma, Jack and Oliver（人類名詞查 集合）
    if m人 and _人類(m人.group(1)):
        return True
    if re.search(r"(?i)\b(?:to|by|with|from|for)\s+$", 前):
        return True
    句頭 = max(q.rfind(". ", 0, a), q.rfind("? ", 0, a), -1)
    if re.search(r"(?i)\bratio of\b(?:(?!\b(?:is|was|are|were)\b).)*$", q[句頭 + 1:a]):
        return True
    return bool(多人 and _清單帳(q, a, b))


_有數 = re.compile(r"(?i)(?:\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
                  r"seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|dozen|half|twice|"
                  r"double|triple|thrice|quarter|third)\b)")


def 核認(陳, 問):
    """認（帳要有人認領）：每個人名至少要出現在一個「有數」的子句裡（自己的帳）。
    只出現在介紹句（Cally and Danny washed their clothes.）、意圖句（Tim wants to sell all of…）、或問句的人＝沒有自己的帳 → 拒。
    換人反例：Zoltan has 39 headphones… Tim wants to sell… What is the greatest number of packages Tim can make? → Tim 沒有帳 → 拒；
    合法：Fred has 5, Sally has 3, Sara has 4 → 每人都有數。"""
    if 全關():
        return None
    句們 = [s for st in 陳 + [問] for s in re.split(r"(?<=[;:])\s+|,\s+(?:while|but|and|whereas)\s+", st)]
    計 = 名計(" ".join(陳) + " " + 問)
    if len(計) < 2:
        return None
    缺 = sorted(n for n in 計 if not any(re.search(rf"\b{n}\b", s) and _有數.search(s) for s in 句們))
    if 缺 and "--不要讀解_二九旁觀名" not in sys.argv:
        # 讀英文線第二十九任【改動】（主 agent 21:1x 轉 Codex 21:10：Nora waves to Mia. It takes her 45 minutes… → 樣板綁對 Nora 答 108，出口卻因 Mia 沒帳拒）：
        # 只在 to／with／at 後面當受詞、而且那些子句都沒有數的人名＝旁觀者，不要求有帳；帶數字或當主詞做事件的人名照舊要有帳。--不要讀解_二九旁觀名
        全 = " ".join(陳) + " " + 問
        def _旁觀(n):
            ms = list(re.finditer(rf"\b{n}\b", 全))
            return bool(ms) and all(re.search(r"\b(?:to|with|at)\s+$", 全[max(0, m.start() - 6):m.start()]) for m in ms) \
                and not any(re.search(rf"\b{n}\b", s) and _有數.search(s) for s in 句們)
        缺 = [n for n in 缺 if not _旁觀(n)]
    return f"名沒認：{'、'.join(缺)} 沒有自己的帳（出現的子句都沒有數）" if 缺 else None


_數詞 = (r"(?:\d+(?:[.,]\d+)*(?:/\d+)?%?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|"
        r"hundred|thousand|dozen)")


_虛 = set("""are is was were be been being will would can could did does do have has had them it they him her he she us we you i
its this that these those there both each who which before after into onto from about""".split())


def 核零(陳, 問):
    """零（數字後的孤物，比 孤 嚴）：A1四十二.物們 遇到 of／in／at 前面的數（a total of 700 X、at 48 X）當情境整個略過，
    換物反例就從這縫漏掉。這裡直接看「數字＋片語」：片語裡的字（形容詞也算）沒有一個在整題出現第二次，
    也沒有一個跟所求或別的名詞有類屬關係（集合.屬於 兩向）→ 這筆量沒綁到任何東西 → 拒。
    反例：scored a total of 700 pebbles… How many points → pebbles 孤 → 拒。"""
    if 全關():
        return None
    X = A42.問物(問)
    全 = " ".join(陳) + " " + 問
    詞 = [A42._單(w) for w in re.findall(r"[A-Za-z]+", 全)]
    計 = {}
    for w in 詞:
        計[w] = 計.get(w, 0) + 1
    名詞 = {x for st in 陳 + [問] for a in A42.物們(st, 含境=True) for x in a}
    名詞 |= {A42._單(w) for w in re.findall(r"(?i)\b(?:the|his|her|their|a|an|each|every|per|of|some|all|other|many|much) ([a-z]{3,})", 全)}
    for st in 陳:
        ms = [m for m in re.finditer(rf"(?i)(?<![\w$.]){_數詞}\s+((?:[a-z]+[\s-]+){{0,2}}[a-z]+)\b", st)
              if "%" not in m.group(0).split()[0]                                             # 20% before…：百分比不是件數
              and not re.match(r",? (?:and )?\d", st[m.start(1) + len(m.group(1).split()[0]):])     # 8 apples, 12 oranges, and 5 mangoes：並列清單互相綁
              and not re.search(r"\d+ [a-z]+,? (?:and )?$", st[:m.start()])]
        ms += list(re.finditer(r"(?i)\b\d+(?:\.\d+)?%\s+(?:of (?:them|the [a-z]+) )?(?:are|were)\s+([a-z]+s)\b", st))   # 35% are teens（複數名詞；single／married 這種形容詞不算）
        for m in ms:
            片 = []
            for w in re.split(r"[\s-]+", m.group(1).lower()):         # 數字後最多三字，遇到虛詞（of／were／and…）就停：2 large pizzas both → large/pizza
                if w in A42._停 or w in _虛:
                    break
                if re.fullmatch(_數詞, w):
                    continue
                片.append(A42._單(w))
            片 = [w for w in 片 if w not in A42._非物 and len(w) > 2]
            if not 片 or any(w in A42._錢 or A42._量綱.get(A42._不規則.get(w, w)) for w in 片):
                continue
            if any(A42._同快查(w, "person") for w in 片):       # 3 members／two friends：人類名詞是情境（誰），不是帳上的物
                continue
            if any(計.get(w, 0) >= 2 for w in 片):
                continue
            if X and any(w == X or A42._同快查(w, X) or A42._同快查(X, w) for w in 片):
                continue
            別 = {w for w in 名詞 if w not in 片}
            if any(A42._同快查(x, w) or A42._同快查(w, x) for x in 片 for w in 別):
                continue
            return f"零物：{'/'.join(片)} 整題只出現一次、沒綁上所求 {X or '（無）'} 或別的名詞"
    return None


_非人 = set("""No Yes Okay Christmas Halloween Easter Thanksgiving Valentine Water Art History Music Math Science English Spanish French
Chinese German Japanese Biology Chemistry Physics Geography Earth Moon Sun God Internet Grade Level Room Building Street Avenue Road
Park Lake River Ocean Sea Mount Mountain Island Day Week Month Year Team Club Company Store Shop Inc Co""".split())


def 核名(陳, 問):
    if 全關():
        return None
    q = " ".join(陳) + " " + 問
    位 = 名位(q)
    計 = 名計(q)
    if len(計) < 2:            # 單人題交給 主 核對；這裡只管多人
        return None
    # 清單帳免責要「真的是清單」：只出現一次、各自有帳的人 ≥2 個（Ryan…, Alyssa…, Scott…）；只有一個＝換掉的帳主（Zoltan has 17 boxes）
    清 = sum(1 for w, a, b in 位 if 計[w] == 1 and _清單帳(q, a, b))
    單 = [(w, a, b) for w, a, b in 位 if 計[w] == 1 and not _免(q, w, a, b, 清 >= 2)]
    # 主角＋親屬：題目第一個字是主角、其他人全是「his three cousins Sandra, Amy and Ruth」這種同位語介紹的 → 主角不必再出現
    if len(單) == 1 and 單[0][1] < 3 and all(w == 單[0][0] or 計[w] > 1 or _免(q, w, a, b, False) for w, a, b in 位) and \
            any(re.search(rf"(?i)\b{_親}\b", q[max(0, a - 40):a]) for w, a, b in 位 if w != 單[0][0]):
        單 = []
    單 = sorted({w for w, a, b in 單})
    return f"名沒綁：{'、'.join(單)} 整題只出現一次（帳沒有主人認領，或被點名的人沒有帳）" if 單 else None


def 核排(q):
    """排（所求單位排除語，不看政策、A1 族全開）：問句有「in X, not Y」「X rather than Y」這種排除語，而且 X 或 Y 是知識庫 換算 的單位
    → A1 族的所求單位擷取各族各寫一份（16 個檔），多數只認「in X?」結尾，會默默預設 → 一律拒，除非族在 _排可 裡自己處理過。
    （Codex 19:10：What is the area of the lake in acres, not square miles? 舊答 36）"""
    if 全關():
        return None
    p = A42.拆(q)
    if not p:
        return None
    問 = p[1]
    m = re.search(r"(?i)\bin ((?:square |cubic )?[a-z]+),?\s+(?:and |but )?(?:not|rather than|instead of) (?:in )?((?:square |cubic )?[a-z]+)\b", 問)
    if not m:
        return None
    try:
        import 英文樣板_A1四十 as A40
        單位 = {a for pair in A40._換算圖() for a in pair}
    except Exception:
        單位 = set()
    if A40._u(m.group(2).split()[-1]) in 單位:
        return f"所求單位有排除語：{m.group(0)}（族沒宣告會處理 → 拒，不准預設）"
    return None


_排可 = {"A1三十三:A1三十九:速度面積"}          # 自己剝排除語、取 X 的族


def 排核對(q, 族):
    """A1四十二.綁定核對 呼叫（不看政策）"""
    if 族 in _排可:
        return None
    return 核排(q)


def 已內核(族):
    """說法重讀 的答案：改寫後整題交回 英文讀解.解，內層已經照「真正答題的族」核過綁定（改寫後的題）；
    外層再用 說法重讀 這個空殼族的政策核原題會錯核（物 核對把 cats／birds 當不一致）→ 外層不重核。"""
    return not 全關() and 族.endswith(":說法重讀")


def 掛上():
    """A1四十二 的 核們 加 名（A1四十二.綁定核對、綁定掃描.py --定政策 都照 核們 跑）"""
    A42.核們.setdefault("名", 核名)
    A42.核們.setdefault("認", 核認)
    A42.核們.setdefault("零", 核零)


項 = ("名", "認", "零")


# ─────────────────────────── 二、新族（【新增】）───────────────────────────
from fractions import Fraction

_N = r"(\d+(?:\.\d+)?)"
_場 = r"(?:(?:At|In|On|During|For) (?:a |an |the |his |her |their )?[A-Za-z' -]+?, )?"


def _ok(v, 過程):
    return {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}


def _同詞(a, b):
    a, b = A42._單(a.lower()), A42._單(b.lower())
    return a == b or (len(a) > 4 and len(b) > 4 and a[:5] == b[:5])


def _人類(w):
    try:
        return A42._同快查(A42._單(w.lower()), "person")
    except Exception:
        return False


def 百分比補集寬(q):
    """P% of the G are A ＋ 另一類 B 有 N（and there are N B／and N G are B／If there are N B／There are N B／If N G are B）
    → G 只列兩類＝補集：T＝N÷(1−P)；問 A → T×P、問 G 總數 → T。
    （A1四十一 百分比補集反推 只收 “and N are B.”＋ how many A are there?；NIM 第三輪 百分比補集-7／反推-1 換說法）
    綁定：A≠B、B≠G；問 A＝A，問總數的物＝G；整題只有兩個數。手拆：chess club 40% girls, 60 boys → T＝60÷0.6＝100 → girls 40。"""
    p = A42.拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(A42._數們(文 + " " + 問)) != 2:
        return None
    m = re.search(rf"(?i)\b{_N}% of the ([a-z]+) (?:are|were) ([a-z]+)\b", 文)
    if not m:
        return None
    P, G, A = Fraction(m.group(1)) / 100, m.group(2), m.group(3)
    後 = 文[m.end():]
    mb = (re.search(rf"(?i)^,? and (?:there (?:are|were) )?{_N} (?:([a-z]+) (?:are|were) )?([a-z]+)\.?\s*$", 後) or
          re.search(rf"(?i)^\.\s*(?:If )?there (?:are|were) {_N} ()([a-z]+)\b[^.]*\.?,?\s*$", 後) or
          re.search(rf"(?i)^\.\s*If {_N} ([a-z]+) (?:are|were) ([a-z]+),?\s*$", 後))
    if not mb or not 0 < P < 1:
        return None
    N, G2, B = Fraction(mb.group(1)), mb.group(2), mb.group(3)
    if G2 and not _同詞(G2, G):
        return None
    if _同詞(A, B) or _同詞(B, G):
        return None
    if not G2:          # B 沒掛 G 時，B 要和 A 同類（都是人／集合.屬於 G），否則是換物（60 pebbles）→ 拒
        a, b, g = (A42._單(w.lower()) for w in (A, B, G))
        if not ((_人類(a) and _人類(b)) or (A42._同快查(a, g) and A42._同快查(b, g))):
            return None
    T = N / (1 - P)
    問 = 問.strip()
    mq = re.fullmatch(r"(?i)how many ([a-z]+) (?:are|were) (?:there|(?:in|on|at) the [a-z ]+)\?", 問)
    if mq and _同詞(mq.group(1), A):
        v, 求 = T * P, A
    else:
        mq = (re.fullmatch(r"(?i)how many ([a-z]+) (?:does|do|did) the [a-z ]+ have(?: in total| altogether| in all)?\?", 問) or
              re.fullmatch(r"(?i)how many ([a-z]+) (?:are|were) (?:there )?(?:in|on|at) the [a-z ]+ (?:in total|altogether|in all)\?", 問) or
              re.fullmatch(r"(?i)what is the total number of ([a-z]+)(?: (?:at|in|on) the [a-z ]+)?\?", 問))
        if not mq or not _同詞(mq.group(1), G):
            return None
        v, 求 = T, G
    if T.denominator != 1 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：{G} 只分 {A}／{B} 兩類（補集）；{A}＝{P}×T；{B}＝{N}", f"等式：(1−{P})×T＝{N} → T＝{T}", f"所求：{求}＝{v}"])


def 正確率反推(q):
    """S answered／got N questions correctly／right ＋ got／scored P% (on the quiz)／her score was P% ＋ 問 題目總數 → N÷P%。
    （NIM 第三輪 百分比補集-6：Mike answered 45 questions correctly and got 75% on his quiz → 60）綁定：答對的物＝問的物（question）。"""
    p = A42.拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(A42._數們(文 + " " + 問)) != 2:
        return None
    m = re.search(rf"(?i)\b(?:answered|got|solved) {_N} ([a-z]+) (?:correctly|right|correct)\b", 文)
    mp = re.search(rf"(?i)\b(?:got|scored|earned) (?:a )?{_N}%|\bscore was {_N}%", 文)
    if not (m and mp):
        return None
    N, X = Fraction(m.group(1)), m.group(2)
    P = Fraction(mp.group(1) or mp.group(2)) / 100
    mq = (re.fullmatch(r"(?i)what (?:was|is) the total number of ([a-z]+)(?: on the [a-z]+)?\?", 問.strip()) or
          re.fullmatch(r"(?i)how many ([a-z]+)(?: in total| total)? (?:were|are) (?:there )?on the [a-z]+(?: in total)?\?", 問.strip()))
    if not mq or not _同詞(mq.group(1), X) or not 0 < P <= 1:
        return None
    v = N / P
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：答對 {X}＝{N}；答對率＝{P}", f"等式：{P}×T＝{N} → T＝{v}"])


def 百分比分割差寬(q):
    """p1% of the G are A, p2% are B, and the rest／remainder／remaining G are C ＋ 總數（there are T G／If T people attended／
    With T G in total／If T people came to …）＋ how many more A are there than C → (pA−pC)×T。
    （A1三十九 百分比分割差 只收 the rest are＋there are T G；NIM 第三輪 百分比分割差-1 換說法，主 agent :47 手拆 180）
    綁定：總數的物＝G，或 people 而 G 是人類名詞（attendee／respondent）；問的 A、C 要在三類裡。"""
    p = A42.拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(A42._數們(文 + " " + 問)) != 3:
        return None
    m = re.search(rf"(?i)\b{_N}% of the ([a-z]+) are ([a-z]+), {_N}% are ([a-z]+),? and the (?:rest|remainder|remaining(?: [a-z]+)?) (?:are|were) ([a-z]+)\b", 文)
    if not m:
        return None
    G = m.group(2)
    mw = re.match(rf"(?i)with {_N} ([a-z]+) in total, ", 問.strip())      # With 1200 respondents in total, how many…（拆 不搬這種前導）
    if mw:
        文, 問 = 文 + " " + mw.group(0).rstrip(", ") + ".", 問.strip()[mw.end():]
    mt = (re.search(rf"(?i)\bthere (?:are|were) {_N} ([a-z]+)\b", 文) or re.search(rf"(?i)\bwith {_N} ([a-z]+) in total\b", 文) or
          re.search(rf"(?i)\bif {_N} ([a-z]+) (?:attended|came|showed up|visited|went)\b", 文))
    if not mt:
        return None
    G2 = mt.group(2)
    if not (_同詞(G2, G) or (G2.lower() == "people" and _人類(G))):
        return None
    T = Fraction(mt.group(1))
    組 = {m.group(3).lower(): Fraction(m.group(1)) / 100, m.group(5).lower(): Fraction(m.group(4)) / 100}
    組[m.group(6).lower()] = 1 - sum(組.values())
    if 組[m.group(6).lower()] < 0:
        return None
    mq = re.fullmatch(r"(?i)how many (more|fewer) ([a-z]+) are there than ([a-z]+)\?", 問.strip())
    if not mq:
        return None
    a = next((k for k in 組 if _同詞(k, mq.group(2))), None)
    b = next((k for k in 組 if _同詞(k, mq.group(3))), None)
    if not a or not b or a == b:
        return None
    v = (組[a] - 組[b]) * T * (1 if mq.group(1).lower() == "more" else -1)
    if v <= 0 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：{k}＝{p}×{T}＝{p * T}" for k, p in 組.items()] + [f"所求：{a}−{b}＝{v}"])


def 部分補集寬(q):
    """Out of the N X who showed up／attended／came, K were A ＋ How many (X｜attendees｜people) were not A → N×(1−K)。
    （NIM 第三輪 部分補集-3，主 agent :47 手拆 60×(1−3/4)＝15）attendee＝「showed up／attended／came 的人」：
    問句的物＝X，或 X 是人類名詞、前面有 showed up／attended／came 而問的是 attendee。問句的 A 要和子集的 A 同一片語。"""
    p = A42.拆(q)
    if not p:
        return None
    陳, 問 = p
    文 = " ".join(陳)
    if len(A42._數們(文 + " " + 問)) != 2:
        return None
    m = re.search(r"(?i)\bout of the (\d+) ([a-z]+) (?:who|that) (showed up|attended|came|arrived)\b[^,.]*, (\d+/\d+|\d+(?:\.\d+)?%) (?:of them )?(?:were|are) ([a-z]+(?: [a-z]+)?)\.", 文)
    if not m:
        return None
    N, X = Fraction(m.group(1)), m.group(2)
    k = m.group(4)
    K = Fraction(k[:-1]) / 100 if k.endswith("%") else Fraction(k)
    A = m.group(5).lower()
    mq = re.fullmatch(r"(?i)how many ([a-z]+) (?:were|are) not ([a-z]+(?: [a-z]+)?)\?", 問.strip())
    if not mq or mq.group(2).lower() != A or not 0 < K < 1:
        return None
    Y = mq.group(1)
    if not (_同詞(Y, X) or (_人類(X) and Y.lower() in ("attendees", "attendee", "guests", "people") and m.group(3))):
        return None
    v = N * (1 - K)
    if v.denominator != 1:
        return None
    return _ok(v, [f"短句：{X}（{m.group(3)}）＝{N}；{A}＝{K}×{N}", f"所求：不是 {A}＝{N}×(1−{K})＝{v}（{Y}＝{m.group(3)} 的人）"])


_每件價 = r"at \$\d+(?:\.\d+)? each"
_序改 = (   # (族, 說法 regex, 標準說法（{S}＝題目主角）, 說明, 題目要有的條件 regex)；使用者 10:18：各種說法對到同一個標準動作；只在原本拒答時試
    ("時序帳", r"^([A-Z][a-z]+) (?:received|started with|starts with|began with|was given|owns|carries|holds|keeps|collected|gathered) "
               r"(\$\d+(?:\.\d+)?|\d+ [a-z]+(?: [a-z]+)?)(?: (?:in (?:his|her|their)|at the|on (?:his|her|the)|over the) [a-z]+)?\.",
     r"\1 has \2.", "起點說法（received／started with／owns／carries／collected…）→ has", None),
    ("時序帳", r"\bspent (\d+/\d+) of (?:the money|her money|his money|it) on ([a-z ]+?) and (?:then )?(?:paid|spent) (\$\d+(?:\.\d+)?) (?:for|on) ",
     r"spent \1 of it on \2 and another \3 on ", "spent K of the money on A and then paid $N for B → spent K of it on A and another $N on B", None),
    ("時序帳", r"How much money is left\?$", "How much money does {S} have left?", "How much money is left? → How much money does S have left?", None),
    ("時序帳", r"\bdoes ([A-Z][a-z]+|he|she|they) (?:still own|have now)\?$", r"does \1 have?", "still own／have now → have", None),
    ("時序帳", r"How many ([a-z]+(?: [a-z]+)?) are in ([A-Z][a-z]+)['’]s [a-z]+\?$", r"How many \1 does \2 have?", "are in S's pocket → does S have", None),
    ("錢買", r"\b(?:purchases|buys|orders) (\d+ [a-z ]+?) (?:priced at|costing) \$(\d+(?:\.\d+)?) (?:apiece|each)\b", r"buys \1 that cost $\2 each",
     "purchases N X priced at $C apiece／costing $C each → buys N X that cost $C each", None),
    ("錢買", r"\b(He|She) also (?:adds|buys|gets|grabs) an? \$(\d+(?:\.\d+)?) ([a-z]+(?: [a-z]+)?)(?: to (?:his|her) cart)?\.", r"\1 also buys $\2 in \3s.",
     "He also adds a $C X (to his cart) → He also buys $C in Xs", None),
    ("錢買", r"What is the total (?:amount (?:he|she) spends|amount spent)\?$", "How much does {S} spend?",
     "What is the total amount he spends／spent → How much does S spend?", r"\$\d"),
    ("百分比餘集", r"^(?:A|The) ([a-z]+) (?:owns|has|holds|contains) (\d+) ([a-z]+)\.", r"There are \2 \3 in the \1.",
     "A library owns N books → There are N books in the library", r"(?i)\b(?:the rest|all the remaining|the remaining) "),
    ("百分比餘集", r"\bAll the remaining ([a-z]+) are ", r"The rest of the \1 are ", "All the remaining X are → The rest of the X are", None),
    ("少比", r"\b([A-Z][a-z]+) (?:keeps|owns|holds) (twice|half|three times|four times|five times) the number of ([a-z]+) that ([A-Z][a-z]+) does\b",
     r"\1 has \2 as many \3 as \4", "S keeps K the number of X that T does → S has K as many X as T", None),
    ("少比", r"\b([A-Z][a-z]+) counted (\d+) ([a-z]+) in (?:his|her|their) [a-z]+, and ([A-Z][a-z]+) counted ((?:twice|\w+ times) as many \3) in (?:his|hers|theirs)\.",
     r"\1 has \2 \3, and \4 has \5.", "S counted N X in his P, and T counted K as many X in hers → has", None),
    ("少比", r"How many fewer ([a-z]+) did ([A-Z][a-z]+) count than ([A-Z][a-z]+)\?$", r"How many fewer \1 does \2 have than \3?",
     "did S count → does S have", None),
    ("屬性個數", r"(?:What is the total number of (?:animal )?legs(?: they have)?\?|Count all the animal legs\.|Find the total number of legs\.)$",
     "How many legs do they have?", "total number of legs／Count all the legs → How many legs do they have?", None),
    ("清單單價合計", r"\b(She|He|They) (?:purchases|gets|picks up|grabs)\b", r"\1 buys", "purchases／gets／picks up … at $N each → buys", _每件價),
    ("清單單價合計", r"(?:What is (?:her|his|their) total cost|How much money does (?:he|she) need altogether|What is the total amount (?:she|he) pays)\?$",
     "How much does {S} spend in all?", "total cost／need altogether／total amount she pays → How much does S spend in all?", _每件價),
    ("式差問", r"\b([A-Z][a-z]+) (?:owns|holds|gathered|collected) (\w+) more ([a-z]+) than half (?:the number of \3 ([A-Z][a-z]+) (?:has|owns|holds|collected|gathered)|of ([A-Z][a-z]+)['’]s \3)\.",
     lambda m: f"{m.group(1)} has {m.group(2)} more {m.group(3)} than half the number of {m.group(3)} {m.group(4) or m.group(5)} has.",
     "S owns／holds K more X than half of T's X → S has K more X than half the number of X T has", None),
    ("式差問", r"How many more ([a-z]+) does ([A-Z][a-z]+) have (?:than|compared to) half of ([A-Z][a-z]+)['’]s \1\?$",
     r"How many more \1 does \2 have than half the number of \1 \3 has?", "compared to half of T's X → than half the number of X T has", None),
    ("式差問", r"By how many ([a-z]+) does ([A-Z][a-z]+)['’]s total exceed half of ([A-Z][a-z]+)['’]s total\?$",
     r"How many more \1 does \2 have than half the number of \1 \3 has?", "By how many X does S's total exceed half of T's total → 式差問", None),
    ("式差問", r"What is the difference between the number of ([a-z]+) ([A-Z][a-z]+) (?:holds|has|owns) and half the number of \1 ([A-Z][a-z]+) (?:owns|has|holds)\?$",
     r"How many more \1 does \2 have than half the number of \1 \3 has?", "difference between S's X and half of T's X → 式差問", None),
)


_重入 = [0]


def 說法重讀(q):
    """時序帳／清單單價合計／式差問 的 NIM 第三輪換說法：說法改成主程式會讀的標準說法，整題交回英文讀解重讀（深度 1）。
    重讀時出口綁定照樣核（改寫不放寬綁定）。手拆：Ava received $80｜spent 1/8 of the money on clothes＝10｜then paid $12＝12｜left＝80−10−12＝58。"""
    import 英文樣板_A1三十三 as A33
    if A33._深[0] or _重入[0]:
        return None
    t = re.sub(r"\s+", " ", q.strip())
    主 = re.match(r"^(?:[^.]*?\b)?([A-Z][a-z]+) (?:is|has|had|received|started|bought|buys|purchases|orders|went|owns|carries|collected|gathered|attends|schedules)\b", t)
    改 = []
    補主 = None
    import 英文樣板_A1四十五 as A45          # A1 第四十五任：規則搬進 說法表.jsonl（線＝A1、類＝重讀）；A1四十五=0 → 程式內舊表
    表 = (None if A45.全關() else A45.序改()) or _序改
    for 族, rx, to, 說, 條 in 表:
        if 條 and not re.search(條, t):
            continue
        if isinstance(to, str) and "{S}" in to:
            if not 主 or 主.group(1) in A42._非名:
                continue
            to = to.replace("{S}", 主.group(1))
            if re.search(rx, t):
                補主 = 主.group(1)
        t2 = re.sub(rx, to, t)
        if t2 != t:
            改.append(f"說法改寫〔{族}〕：{說}")
            t = t2
    # 百分比餘集 問句：How many Y X does the Z own／are on the Z？（Y＝The rest of the X are Y 的 Y）→ How many X are Y?
    mr = re.search(r"\bThe rest of the ([a-z]+) are ([a-z]+(?: [a-z]+)?)\.", t)
    mq = re.search(r"How many ([a-z]+(?: [a-z]+){0,2}) (?:does the ([a-z]+) (?:own|have)|are (?:there )?(?:on|in|at) the ([a-z]+))\?$", t)
    容 = set()
    if mr and mq:
        X, Y, 問片 = mr.group(1), mr.group(2), mq.group(1)
        if 問片 in (f"{Y} {X}", Y) or (Y.endswith(" " + X) and 問片 == Y):
            # A1 第四十五任：問句的 Z 要是整體的容器（There are N X in the Z），才算「同一個物」可以省；不是就讓守門擋
            Z = mq.group(2) or mq.group(3)
            if re.search(rf"\bThere are \d+ {re.escape(X)} in the {re.escape(Z)}\.", t):
                容.add(Z)
            t = t[:mq.start()] + f"How many {X} are {Y}?"
            改.append("說法改寫〔百分比餘集〕：How many Y X does the Z own → How many X are Y?")
    if not 改:
        return None
    # A1 第四十五任【改動】說法重讀守門（主 agent 覆核「錯靠設計擋」）：改寫前後 人名／數字／名詞片語 要相同，只准換說法表登記過的詞；不同就拒
    if A45.重讀守門(re.sub(r"\s+", " ", q.strip()), t, 補主, 容):
        return None
    # 重讀不經 A33._問（深度 1 會關掉 A1 樣板族，清單單價合計／式差問 本身就是 A1 族）；自己的旗子擋重入
    import 英文讀解 as ER
    _重入[0] = 1
    try:
        r = ER.解(t)
    finally:
        _重入[0] = 0
    if r.get("status") != "ok":
        return None
    return dict(r, 過程=改 + [f"改寫後：{t}"] + list(r.get("過程", [])))


族們 = (("百分比補集寬", 百分比補集寬), ("正確率反推", 正確率反推), ("百分比分割差寬", 百分比分割差寬), ("部分補集寬", 部分補集寬),
       ("說法重讀", 說法重讀))


def 試(q):
    """英文樣板_A1三十三.試 尾端（A1四十三 之後）呼叫：回 (族名, 結果) 或 None。"""
    if "--不要A1四十四樣板" in sys.argv or 全關():
        return None
    for 名, f in 族們:
        if f"--不要A1四十四{名}" in sys.argv:
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return 名, r
    return None
