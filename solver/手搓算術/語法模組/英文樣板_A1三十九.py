# -*- coding: utf-8 -*-
r"""A1 第三十九任【新增】：接在 A1三十八 之後（由 英文樣板_A1三十三.試 尾端呼叫），只在英文讀解（含 A1二九～三十八）都拒答時才試；
原本會答的路徑一行不動。每族吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None。
說法對照寫在 英文階梯\說法表.jsonl 的 "線": "A1" 行（族名同下）。共用小工具借 英文樣板_A1三十四／三十五／三十八（不另寫一份）。

防線（每族都有）：先把數詞正規成阿拉伯數字；題裡每個數字都要被某個角色吃掉，數字個數對不上就不答。

族（開關：--不要A1三十九<族>；全部：--不要A1三十九樣板）
  和關係：Together they V N U ＋ P V n more／fewer U than Q（或 K times／half as many）… → 各量＝a·r＋b，Σ＝N 解 r。
          關係子句直接呼叫 A1三十四._讀關（A1三十四 和比 只收倍數；這族補「差」）。（變形-A1三十四-反例-1）
  關係鏈換單位：問句 in feet／inches／… → 拿掉換單位尾，交 A1三十四.關係鏈 算原單位，再查 知識庫\換算.json 換成問的單位。（變形-A1三十四-反例-3）
  速度面積：S's boat／S goes R mph（速度句）＋ It takes T1 hours to V across the length of X ＋ T2 minutes … the width
          → length＝R×T1、width＝R×T2（分鐘→小時 查 知識庫 換算）、面積＝length×width。
          題目說 square 也照算出來的長寬（標答用時間算的長寬）。（主 agent 手拆 train-7288：10×2＝20、10×0.5＝5、100）
  其餘族（各函式 docstring 有說法與種子）：百分比問部分、同率比例、總量減分項、總量減每份、百分比分割差、週費差年、盒裝合計、
  填到分數、年齡說法重讀（改寫後交回英文讀解，深度 1）、需求減已做、分數預算其餘、倍量合計、
  折扣省錢／面積塗層／分裂期數（主 agent :47 手拆 train-138／1833／455；分裂期數一期一期模擬，不用 log）。
"""
import re
import sys
from fractions import Fraction

import 英文樣板_A1三十四 as A34
import 英文樣板_A1三十五 as A35
import 英文樣板_A1三十八 as A38

正規, _數, _F, _同, _單數 = A35.正規, A35._數, A35._F, A35._同, A35._單數
_換算 = A38._換算
N = r"(\d+(?:\.\d+)?)"


def 開(x):
    return "--不要A1三十九樣板" not in sys.argv and f"--不要A1三十九{x}" not in sys.argv


def _ok(v, 過程, 標=None):
    r = {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}
    if 標:
        r["標記"] = [標]
        r["過程"].insert(-1, 標)
    return r


def _單(u):
    """單位字 → 換算.json 的單位寫法（inches→inch、feet→foot、minutes→minute）。"""
    u = u.lower()
    if u == "feet":
        return "foot"
    if re.search(r"(?:ch|sh|x)es$", u):
        return u[:-2]
    return u[:-1] if u.endswith("s") and not u.endswith("ss") else u


def _比(大, 小):
    """1 大 ＝ k 小（查 知識庫 換算；兩個方向都試）；查不到 None。"""
    k = _換算(大, _單(小))
    if k is None:
        for w in (大, _單(大)):
            k2 = _換算(_單(小), w) or _換算(小, w)
            if k2:
                return 1 / k2
    return k


# ───────────────────── 和關係（和＋差／倍）─────────────────────
def 和關係(q):
    if not 開("和關係"):
        return None
    s = A34._句(q)
    if len(s) < 3:
        return None
    問 = s[-1]
    mt, it = None, None
    for i, st in enumerate(s[:-1]):
        mt = re.search(rf"\bTogether,? (?:they|[A-Z][a-z]+ and [A-Z][a-z]+) [a-z]+ (?:a total of )?(?P<n>{A34.D}) (?P<U>[a-z]+)\.?$", st) or \
            re.search(rf"^(?:They|[A-Z][a-z]+ and [A-Z][a-z]+) [a-z]+ (?:a total of )?(?P<n>{A34.D}) (?P<U>[a-z]+) (?:together|in total|altogether|combined)\.?$", st)
        if mt:
            it = i
            break
    if not mt:
        return None
    T = A34._值(mt.group("n"))
    U = mt.group("U")
    ma = re.search(r"\b([A-Z][a-z]+) and ([A-Z][a-z]+)\b", s[0])
    if not ma:
        return None
    名 = [ma.group(1), ma.group(2)]
    關, 用 = [], 1
    前主 = 前客 = None
    for i, st in enumerate(s[:-1]):
        if i == it or (i == 0 and not A34._數(st)):
            continue
        for cl in re.split(r",? and (?=[A-Z])|, while ", st):
            r = A34._讀關(cl, 前主, 前客)
            if r is None or r[0] != "關":
                return None
            關.append(r[1:5])
            用 += r[5]
            前主, 前客 = r[1], r[3]
    if len(關) != len(名) - 1 or any(E1 not in 名 or E2 not in 名 for E1, _, E2, _b in 關):
        return None
    if A34._數(" ".join(s)) != 用:
        return None
    # 每人＝α·r＋β（根＝名[0]）
    式 = {名[0]: (Fraction(1), Fraction(0))}
    for _ in range(len(名)):
        for E1, a, E2, b in 關:
            if E2 in 式 and E1 not in 式:
                式[E1] = (a * 式[E2][0], a * 式[E2][1] + b)
            elif E1 in 式 and E2 not in 式 and a != 0:
                式[E2] = (式[E1][0] / a, (式[E1][1] - b) / a)
    if len(式) != len(名):
        return None
    mq = re.fullmatch(rf"How (?:many|much|far)(?: [a-z]+)*? (?:did|does|do|will) (?P<R>[A-Z][a-z]+) [a-z]+(?: [a-z]+)?\?", 問)
    if not mq or mq.group("R") not in 式:
        return None
    A = sum(x[0] for x in 式.values())
    B = sum(x[1] for x in 式.values())
    if A == 0:
        return None
    r = (T - B) / A
    值 = {k: a * r + b for k, (a, b) in 式.items()}
    if any(v <= 0 or v.denominator != 1 for v in 值.values()):
        return None
    R = mq.group("R")
    return _ok(值[R], [f"短句：{U} 總和＝{T}（{'＋'.join(名)}）"] +
               [f"短句：{E1}＝{a}×{E2}{'＋' if b >= 0 else '−'}{abs(b)}" for E1, a, E2, b in 關] +
               [f"等式：{' ＋ '.join(f'({a}r{chr(43) if b >= 0 else chr(8722)}{abs(b)})' for a, b in 式.values())}＝{T} → r＝{r}", f"所求：{R}＝{值[R]}"])


# ───────────────────── 關係鏈換單位 ─────────────────────
_單位字 = r"(?:feet|foot|inches|inch|yards?|miles?|meters?|centimeters?|minutes?|hours?|seconds?|days?|weeks?|pounds?|ounces?)"


def 關係鏈換單位(q):
    if not 開("關係鏈換單位"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i),? in ({_單位字})(?=\?$)", s)
    if not m:
        return None
    目 = m.group(1)
    q2 = s[:m.start()] + s[m.end():]
    r = A34.關係鏈(q2)
    if r is None:
        return None
    源們 = {_單(u) for u in re.findall(rf"(?<![\w.])\d+(?:\.\d+)? ({_單位字})\b", s[:m.start()], flags=re.I)}
    if len(源們) != 1:
        return None
    源 = 源們.pop()
    if 源 == _單(目):
        return _ok(r["value"], [x for x in r["過程"] if not x.startswith("答：")] + [f"短句：問的單位 {目} 和題給單位相同，不換"])
    k = _比(目, 源)      # 1 目 ＝ k 源
    if k is None:
        return None
    v = Fraction(r["value"]) / k
    return _ok(v, [x for x in r["過程"] if not x.startswith("答：")] +
               [f"短句：1 {_單(目)}＝{k} {源}（知識庫 換算）", f"所求：{r['value']} {源} ÷ {k}＝{v} {目}"])


# ───────────────────── 速度面積 ─────────────────────
_速句 = rf"(?i)\b(?:goes|travels|moves|sails|rows|swims|runs|drives|flies|walks|can go|can travel|can sail|can row|can swim|can run|can drive|can fly|can walk)(?: at)?(?: a (?:constant |top |steady )?speed of)? {N} (?:mph|miles per hour|miles an hour|km/h|kilometers per hour|kilometers an hour|meters per (?:second|minute)|feet per (?:second|minute))\b"
_段 = rf"(?i)(?:\b(?:it )?(?:then |also )?(?:takes|took) (?P<誰>him|her|them|it|the [a-z]+|[A-Z][a-z]+) |\band (?:another )?){N} (hours?|minutes?) to [a-z]+ (?:across|along|down|over|up) the (length|width) of the ([a-z]+)\b"
_代 = {"him", "her", "them", "it", "his", "its", "their"}
_人非名 = {"It", "The", "A", "An", "He", "She", "They", "What", "How", "If", "Then", "His", "Her", "Their", "Find", "Calculate", "In", "On"}


def _名詞片語(s, i):
    """s[i:] 開頭的完整名詞片語（Lake Alpha、lake、Lake Beta）：第一個字＋後面接著的大寫字"""
    m = re.match(r"[A-Za-z]+(?: [A-Z][a-z]+)*", s[i:])
    return m.group(0) if m else ""


def _人線(s):
    """依位置列出人：[(位置, 人)]；人＝名字、或 a/an/the＋名詞（A visitor arrives → visitor）"""
    out = []
    for m in re.finditer(r"(?<![Tt]he )(?<![Oo]f the )\b([A-Z][a-z]+)\b", s):
        if m.group(1) not in _人非名 and not re.match(r" (?:of|is|was)\b", s[m.end():]) and not s[:m.start()].rstrip().endswith("the") \
                and not re.search(r"\b[A-Z][a-z]+ $", s[:m.start()]):        # Lake Alpha 的 Alpha 是地名片語的一部分
            out.append((m.start(), m.group(1)))
    for m in re.finditer(r"(?:^|[.!?]\s+)(?:A|An|The) ([a-z]+) (?!speed)", s):
        out.append((m.start(1), m.group(1)))
    for m in re.finditer(r"(?i)\btakes? the ([a-z]+) ", s):
        out.append((m.start(1), m.group(1).lower()))
    return sorted(out)


def _誰在(人線, i, s=None, 代=None):
    前 = [p for pos, p in 人線 if pos < i]
    if s is not None and "--不要讀解_二七代名主詞" not in sys.argv:
        # 讀英文線第二十七任【改動】（主 agent 插單，Codex 19:10 Nora waves to Omar）：代名詞改走共用規則 英文讀解.代名主詞回指
        #   （只指句子主詞、不指受詞；性別分不出來就 None → 拒）。--不要讀解_二七代名主詞 → 舊版（最近提到的人）
        import 英文讀解 as ER
        x = ER.代名主詞回指(s, i, 代)
        return next((p for p in reversed(前) if p.lower() == x), None) if x else None
    return 前[-1] if 前 else None


def 速度面積(q):
    """A1 第四十二任【改動】（主 agent 急件，Codex 17:10 複驗 5 錯）：每一段的時長接到「那一段主人自己的速率」（代名詞指最近的人；
    A visitor／Omar then takes over 換了人、那人沒有速率 → 拒；兩人各有速率 → 各算各的）；地物比完整名詞片語（Lake Alpha ≠ Lake Beta）；
    所求單位：square U 查長度換算後平方，acres 這類面積單位查 換算.json（acre＝43560 square foot），查不到就拒。
    開關 --不要A1四十二速度面積綁定 → 舊版（只供兩臂量測）。"""
    if "--不要A1四十二速度面積綁定" in sys.argv:
        return _速度面積舊(q)
    if not 開("速度面積"):
        return None
    s = 正規(q)
    mv = list(re.finditer(_速句, s))
    段 = list(re.finditer(_段, s))
    if not mv or len(段) != 2 or {m.group(4).lower() for m in 段} != {"length", "width"}:
        return None
    if not re.search(r"(?i)\b(?:what is|how (?:big|large) is|find|calculate) the (?:area|square (?:footage|mileage))\b|\bhow many square [a-z]+\b|\barea of the [a-z]+\b", s):
        return None
    if len(_數(s)) != 1 + len(mv) + 1:
        return None
    人線 = _人線(s)
    # 速率：每句速率的主人（名字、或代名詞指最近的人）
    速們, 單們 = {}, set()
    for m in mv:
        句首 = max(s.rfind(". ", 0, m.start()), s.rfind("? ", 0, m.start()), -1) + 1
        主 = s[句首:m.start()].strip()
        mp = re.fullmatch(r"(?i)(?:(his|her|their)|([A-Z][a-z]+)'s) [a-z]+", 主)        # His boat／Kara's canoe → 船的主人
        if mp:
            主 = _誰在(人線, m.start(), s, mp.group(1)) if mp.group(1) else mp.group(2)
        elif re.fullmatch(r"(?i)he|she|they|it", 主):
            主 = _誰在(人線, m.start(), s, 主)
        elif re.fullmatch(r"[A-Z][a-z]+", 主):
            pass
        elif re.fullmatch(r"(?i)(?:a|an|the) ([a-z]+)", 主):
            主 = re.fullmatch(r"(?i)(?:a|an|the) ([a-z]+)", 主).group(1).lower()
        else:
            return None
        if not 主 or 主 in 速們:
            return None
        單 = m.group(0).lower()
        if not re.search(r"mph|per hour|an hour|km/h", 單):
            return None
        速們[主] = _F(m.group(1))
        單們.add("kilometer" if re.search(r"km/h|kilometers", 單) else "mile")
    if len(單們) != 1:
        return None
    距 = 單們.pop()
    # 物：兩段、所求 的完整名詞片語要一樣
    物們 = {_名詞片語(s, m.start(5)).lower() for m in 段}
    問 = A35._句(s)[-1]
    mo = re.search(r"(?i)\b(?:area of|square [a-z]+ (?:is|are|does)|big is|large is) the ", 問)
    if len(物們) != 1 or not mo:
        return None
    問物 = _名詞片語(問, mo.end()).lower()
    if 問物 not in 物們 and _單數(問物) not in {_單數(x) for x in 物們}:
        return None
    邊 = {}
    步 = []
    前主 = None
    for m in 段:
        誰 = (m.group("誰") or "").strip()
        if not 誰:
            主 = 前主                                     # and another N minutes … → 同一個人
        elif 誰.lower() in _代:
            主 = _誰在(人線, m.start("誰"), s, 誰)
        elif 誰.lower().startswith("the "):
            主 = 誰[4:].lower()
        else:
            主 = 誰
        if 主 not in 速們:
            return None                                   # 這段的主人沒有自己的速率（訪客、接手的人）
        前主 = 主
        t = _F(m.group(2))
        if m.group(3).lower().startswith("minute"):
            k = _換算("hour", "minute")
            if k is None:
                return None
            t = t / k
            步.append(f"短句：{m.group(2)} minutes＝{t} 小時（知識庫 換算 1 hour＝{k} minute）")
        邊[m.group(4).lower()] = 速們[主] * t
        步.append(f"短句：{m.group(4).lower()}（{主} 量）＝{主} 的速度×時間＝{速們[主]}×{t}＝{速們[主] * t}")
    v = 邊["length"] * 邊["width"]
    步.insert(0, "短句：速度 " + "、".join(f"{k}＝{x}／小時" for k, x in 速們.items()))
    步.append(f"短句：面積＝length×width＝{邊['length']}×{邊['width']}＝{v} square {距}")
    # 所求單位
    # A1 第四十四任【改動】（Codex 19:10 反例：in acres, not square miles → 舊碼抓不到單位、默默當 square miles 答 36）：
    # 排除語「, not (in) Y」先剝掉、取前面的 X；剝完還有排除語 → 拒（不准預設）
    # A1 第四十五任：所求單位擷取改呼叫共用函式 英文樣板_A1四十五.所求單位（排除語 not／rather than／instead of 都剝）
    import 英文樣板_A1四十五 as A45
    剝 = __import__("os").environ.get("A1四十四") != "0"
    新 = __import__("os").environ.get("A1四十五") != "0"
    # A1 第四十五任【改動】（主 agent 插單，Codex 21:10：In acres, what is…／… in acres to compare with the county map? 舊答 36）：
    # 整句找 in＋單位詞；in X and Y 兩個單位 → 拒；問句有單位詞卻沒擷取到 → 拒（不准預設）。A1四十五=0 → 只看句尾
    # A1 第四十六任【改動】（主 agent 急件，GPT 23:10）：①問句明寫的單位不在換算表（in splorch units）→ 拒，不准拿平方英里頂替；
    # ②所求單位＝修飾所求物（area of the lake in square miles）的 in X；修飾別的名詞（the map in acres）不算。環境變數 A1四十六=0 → 舊版
    新46 = __import__("os").environ.get("A1四十六") != "0"
    # 電腦Codex 補丁（12-04 a46-area-unit-replay）：先擷取所求單位；已有明確所求時，未知單位守門重用 _修飾他物（比較子句的背景單位不擋）
    u, _排, 剝後問 = A45.所求單位(問, ("in尾", "in任", "how many") if 新 else ("in尾", "how many"), 平方=True, 剝=剝, 目標=問物 if 新46 else None)
    if 新46 and A45.未知單位(問, 目標=問物 if u else None):
        return None
    問 = 剝後問
    if 剝 and re.search(r"(?i)\b(?:not|rather than|instead of)\b", 問):
        return None
    if 新 and (_排 == "多" or (not u and A45.問句有單位詞(問))):
        return None
    if u:
        u = u.lower()
        import 英文樣板_A1四十 as A40
        if u.startswith("square "):
            if _單(u[7:]) != 距:
                k = A40._比值(距, _單(u[7:]))
                if k is None:
                    return None
                v = v * k * k
                步.append(f"短句：1 {距}＝{k} {_單(u[7:])}（知識庫 換算）→ ×{k}²")
        else:
            圖 = A40._換算圖()
            面 = [(b, val) for (a, b), val in 圖.items() if a == A40._u(u) and b.startswith("square ")]
            if len(面) != 1:
                return None                                # 面積單位查不到換算 → 拒
            b, val = 面[0]
            k = A40._比值(距, b[7:])
            if k is None:
                return None
            v = v * k * k / val
            步.append(f"短句：1 {距}＝{k} {b[7:]}；1 {u}＝{val} {b}（知識庫 換算）→ ×{k}²÷{val}")
    標 = "【提示】題目說 square，照時間算出的長寬（使用者規格：算出來的值優先）" if re.search(r"(?i)\bsquare\b(?! (?:feet|foot|miles?|meters?|yards?|kilometers?|footage|mileage|inches|inch|furlongs?))", s) else None
    return _ok(v, 步 + [f"所求：{v}"], 標)


def _速度面積舊(q):
    """A1 第三十九任【改動】（Codex 15:10 快驗）：length／width／所求 綁同一個物；兩段的人都要是速度句的主人（代名詞或同名）；
    所求單位（square U）要和速度的距離單位一致，不一致查 知識庫 換算，查不到就拒。"""
    if not 開("速度面積"):
        return None
    s = 正規(q)
    mv = list(re.finditer(_速句, s))
    段 = list(re.finditer(_段, s))
    if len(mv) != 1 or len(段) != 2 or {m.group(4).lower() for m in 段} != {"length", "width"}:      # group 1＝誰、2＝時間、3＝單位、4＝邊、5＝物
        return None
    if not re.search(r"(?i)\b(?:what is|how (?:big|large) is|find|calculate) the (?:area|square (?:footage|mileage))\b|\bhow many square [a-z]+\b|\barea of the [a-z]+\?$", s):
        return None
    if len(_數(s)) != 3:
        return None
    # 物綁定：兩段的物、所求的物要同一個
    物們 = {_單數(m.group(5).lower()) for m in 段}
    問 = A35._句(s)[-1]
    mo = re.search(r"(?i)\b(?:area of|square [a-z]+ (?:is|are|does)|big is|large is) the ([a-z]+)\b", 問) or re.search(r"(?i)\bthe ([a-z]+)(?: in square [a-z]+)?\?$", 問)
    if len(物們) != 1 or not mo or _單數(mo.group(1).lower()) not in 物們:
        return None
    # 人綁定：速度句的主人＝兩段的人（代名詞沿用；換成別的名字就拒）
    前文 = s[:mv[0].start()]
    主m = re.search(r"\b([A-Z][a-z]+)(?:'s| )[a-z ]*$", 前文)
    主 = 主m.group(1) if 主m and 主m.group(1) not in ("A", "An", "The", "His", "Her", "Their", "It") else None
    for m in 段:
        誰 = (m.group("誰") or "").strip()
        if not 誰 or 誰.lower() in _代 or 誰.lower().startswith("the "):
            continue
        if 誰 != 主:
            return None
    速 = _F(mv[0].group(1))
    單 = mv[0].group(0).lower()
    if not re.search(r"mph|per hour|an hour|km/h", 單):
        return None
    距 = "kilometer" if re.search(r"km/h|kilometers", 單) else "mile"
    邊 = {}
    步 = [f"短句：速度＝{速}／小時"]
    for m in 段:
        t = _F(m.group(2))
        if m.group(3).lower().startswith("minute"):
            k = _換算("hour", "minute")
            if k is None:
                return None
            t = t / k
            步.append(f"短句：{m.group(2)} minutes＝{t} 小時（知識庫 換算 1 hour＝{k} minute）")
        邊[m.group(4).lower()] = 速 * t
        步.append(f"短句：{m.group(4).lower()}＝速度×時間＝{速}×{t}＝{速 * t}")
    v = 邊["length"] * 邊["width"]
    步.append(f"短句：面積＝length×width＝{邊['length']}×{邊['width']}＝{v} square {距}")
    # 所求單位：square U 要等於 square 距；不同就查換算（1 距＝k U → ×k²），查不到拒
    mu = re.search(r"(?i)\bsquare (feet|foot|miles?|meters?|yards?|kilometers?|inches|inch)\b", 問)
    if mu and _單(mu.group(1)) != 距:
        k = _換算(距, _單(mu.group(1)))
        if k is None:
            return None
        v = v * k * k
        步.append(f"短句：1 {距}＝{k} {_單(mu.group(1))}（知識庫 換算）→ ×{k}²")
    標 = "【提示】題目說 square，照時間算出的長寬（使用者規格：算出來的值優先）" if re.search(r"(?i)\bsquare\b(?! (?:feet|foot|miles?|meters?|yards?|kilometers?|footage|mileage|inches|inch))", s) else None
    return _ok(v, 步 + [f"所求：{v}"], 標)


# ───────────────────── 百分比問部分 ─────────────────────
_停 = {"the", "a", "an", "of", "are", "is", "were", "was", "did", "does", "do", "has", "have", "had", "in", "on", "to", "and", "his",
      "her", "their", "its", "ones", "one", "that", "who", "which", "students", "people", "now"}


def _詞(t):
    return {_單數(w.lower()) for w in re.findall(r"[A-Za-z]+", t)} - _停


def 百分比問部分(q):
    """各部分的量（＋總量／the rest）＋ What percentage of X …K? → 部分÷總量×100。
    總量：第一個只含一個數、名詞＝X 的句子；沒有就用各部分相加。所求的部分＝問句尾的內容詞對到唯一一個分句（或 the rest／兩類只給一類）。"""
    if not 開("百分比問部分"):
        return None
    s = 正規(q)
    句 = A35._句(s)
    if len(句) < 2:
        return None
    問 = 句[-1]
    前 = 句[:-1]
    m條 = re.match(r"(?i)if (.+?), (?=what)", 問)
    if m條:
        前 = 前 + [m條.group(1)]
        問 = 問[m條.end():]
    問 = re.sub(r"(?i),? rounded to the nearest (?:percent|integer|whole(?: number)?)(?=\?$)", "", 問)
    mq = re.fullmatch(r"(?i)what (?:percent|percentage) of (?:the |all )?(?:[A-Z][a-z]+'s |his |her |their )?(?P<X>[a-z]+(?: [a-z]+)?) (?P<尾>(?:are|is|were|was|did|does|do|has|have|had|take|prefer|like)\b.*?)\?", 問)
    if not mq:
        return None
    X = _單數(mq.group("X").split()[-1])
    尾 = mq.group("尾")
    否 = bool(re.match(r"(?i)(?:are|is|were|was) not\b", 尾))
    尾詞 = _詞(尾) - {"not"}
    if not 尾詞:
        return None
    數總 = len(_數(s))
    if re.search(r"(?i)\b(?:than|as many|as much|twice|times|half|double|triple|each|per|every|more|fewer|less|left|eat|ate|lost|gave)\b|%|\$", " ".join(前)):
        return None              # 關係／倍數／速率／移出：不是單純分部，交別族
    總, 分 = None, []          # 分＝[(n, 分句)]
    rest句 = None
    for st in 前:
        ns = _數(st)
        if 總 is None and not 分 and len(ns) == 1:
            m = re.search(rf"\b{re.escape(ns[0])} ([a-z]+(?: [a-z]+)?)\b", st)
            if m and X in {_單數(w) for w in m.group(1).split()} and not re.search(r"(?i)\bthe rest\b", st):
                總 = _F(ns[0])
                continue
        if not ns and re.search(r"(?i)\b[a-z]+ ones and [a-z]+ ones\b", st):
            if rest句 is not None:
                return None
            rest句 = ("兩類", st)
            continue
        for cl in re.split(r",? and |, |\bwhile\b", st):
            n = _數(cl)
            if re.search(r"(?i)\bthe rest\b|\bthe others?\b", cl):
                if n or rest句 is not None:
                    return None
                rest句 = cl
            elif len(n) == 1:
                分.append((_F(n[0]), cl))
            elif len(n) > 1:
                return None
    if not 分:
        return None
    if (1 if 總 is not None else 0) + len(分) != 數總:
        return None
    if 總 is None:
        if rest句 is not None:
            return None
        總 = sum(n for n, _ in 分)
    # 判別詞＝只出現在一個分句的內容詞（take／passed out 這類各句共用的動詞不算）
    各 = [_詞(cl) for _, cl in 分] + ([_詞(rest句)] if isinstance(rest句, str) else [])
    共 = {w for w in set().union(*各) if sum(w in x for x in 各) >= 2}
    合 = [(n, cl) for n, cl in 分 if 尾詞 & (_詞(cl) - 共)]
    if isinstance(rest句, tuple):           # He has red ones and green ones ＋ 只給一類
        類 = re.search(r"(?i)\b([a-z]+) ones and ([a-z]+) ones\b", rest句[1])
        給 = [k for k in (類.group(1), 類.group(2)) if any(k.lower() in cl.lower() for _, cl in 分)]
        if len(分) != 1 or len(給) != 1:
            return None
        另 = ({類.group(1), 類.group(2)} - set(給)).pop()
        if 另.lower() in 尾詞:
            部 = 總 - 分[0][0]
            說 = f"{另}＝總量−{給[0]}＝{總}−{分[0][0]}"
        elif 合:
            部, 說 = 合[0][0], f"{給[0]}＝{合[0][0]}"
        else:
            return None
    elif len(合) == 1:
        部, 說 = 合[0][0], f"所求部分＝{合[0][0]}（{合[0][1].strip()}）"
    elif not 合 and isinstance(rest句, str) and 尾詞 & (_詞(rest句) - 共):
        部 = 總 - sum(n for n, _ in 分)
        說 = f"the rest＝{總}−{'−'.join(str(n) for n, _ in 分)}＝{部}"
    else:
        return None
    if 部 < 0 or 部 > 總 or 總 <= 0:
        return None
    if 否:
        部 = 總 - 部
        說 += f"；not → 總量−部分＝{部}"
    v = 部 / 總 * 100
    標 = None
    if v.denominator != 1:
        if not re.search(r"(?i)rounded to the nearest (?:percent|integer|whole)", s):
            return None
        v = Fraction(int(v + Fraction(1, 2)))
        標 = "【四捨五入】題目指定 rounded to the nearest"
    return _ok(v, [f"短句：總量 {X}＝{總}", f"短句：{說}", f"所求：{部}÷{總}×100"], 標)


# ───────────────────── 同率比例 ─────────────────────
_量 = rf"\$?{N}(?: ([a-z]+))?"


def 同率比例(q):
    """S V $A for B U of V（或 V A X in B U）＋ At the same rate, how many U … to V $C／how much … for C U → 比例。（628）"""
    if not 開("同率比例"):
        return None
    s = 正規(q)
    句 = A35._句(s)
    if len(句) != 2 or not re.search(r"(?i)\bat (?:the|this|that) same rate\b", 句[1]) or len(_數(s)) != 3:
        return None
    m1 = re.search(rf"(?i)\b(?:earned|earns|made|makes|was paid|is paid|gets|got|charged|charges) \${N} for {N} ([a-z]+)\b", 句[0])
    m2 = re.search(rf"(?i)\b[a-z]+ {N} ([a-z]+) in {N} ([a-z]+)\b", 句[0])
    if m1:
        a, ua, b, ub = _F(m1.group(1)), "$", _F(m1.group(2)), _單數(m1.group(3))
    elif m2:
        a, ua, b, ub = _F(m2.group(1)), _單數(m2.group(2)), _F(m2.group(3)), _單數(m2.group(4))
    else:
        return None
    問 = 句[1]
    mq = re.search(r"(?i)\bhow (?:many ([a-z]+)|much(?: money)?)\b", 問)
    if not mq:
        return None
    問單 = _單數(mq.group(1)) if mq.group(1) else "$"
    mc = re.search(rf"\${N}", 問) if ua == "$" and 問單 != "$" else None
    if mc:
        c, uc = _F(mc.group(1)), "$"
    else:
        mc = re.search(rf"(?i)\b{N} ([a-z]+)\b", 問)
        if not mc:
            return None
        c, uc = _F(mc.group(1)), _單數(mc.group(2))
    if uc == ua and 問單 == ub:
        v = b * c / a
    elif uc == ub and 問單 == ua:
        v = a * c / b
    else:
        return None
    if v <= 0:
        return None
    return _ok(v, [f"短句：率＝{a} {ua}／{b} {ub}", f"短句：同率，已知 {c} {uc}", f"所求：{問單}＝{v}"])


# ───────────────────── 總量減分項 ─────────────────────
def 總量減分項(q):
    """S has／takes a T U X ＋ spends a U V, b U V, and c U V ＋ How many U does S have left (to V)? → T−Σ。（1812）"""
    if not 開("總量減分項"):
        return None
    s = 正規(q)
    句 = A35._句(s)
    if len(句) != 3:
        return None
    mt = re.search(rf"(?i)\b(?:takes|took|has|had|gets|got) (?:a |an )?{N}[- ]([a-z]+?)s?\b", 句[0])
    if not mt or len(_數(句[0])) != 1:
        return None
    U = _單數(mt.group(2))
    T = _F(mt.group(1))
    if not re.search(r"(?i)\bspends?\b|\bspent\b", 句[1]):
        return None
    項 = re.findall(rf"(?i)\b{N} ([a-z]+)\b", 句[1])
    if len(項) < 2 or len(項) != len(_數(句[1])) or any(_單數(u) != U for _, u in 項):
        return None
    mq = re.fullmatch(rf"(?i)how (?:many|much) ([a-z]+) (?:does|did|will|do) (?:he|she|they|[A-Z][a-z]+) have left(?: (?:to|for) [a-z ]+)?\?", 句[2])
    if not mq or _單數(mq.group(1)) != U:
        return None
    v = T - sum(_F(n) for n, _ in 項)
    if v < 0:
        return None
    return _ok(v, [f"短句：總 {U}＝{T}", f"短句：已用＝{'＋'.join(n for n, _ in 項)}", f"所求：剩＝{v}"])


# ───────────────────── 總量減每份 ─────────────────────
def 總量減每份(q):
    """S has T U of X (to be used equally) to n Y ＋ each Y will use k U ＋ how many U … left → T−n×k。（763）"""
    if not 開("總量減每份"):
        return None
    s = 正規(q)
    if len(_數(s)) != 3:
        return None
    mt = re.search(rf"(?i)\bhas {N} ([a-z]+) of ([a-z]+)\b.*?\b(?:to|for|among|between) {N} ([a-z]+)\b", s)
    me = re.search(rf"(?i)\beach ([a-z]+) (?:will use|uses|needs|will need|gets|will get|takes|will take) {N} ([a-z]+)\b", s)
    mq = re.search(r"(?i)\bhow (?:many|much) ([a-z]+)(?: of [a-z]+)? (?:will|would) be left\?$", s)
    if not (mt and me and mq):
        return None
    if not (_同(mt.group(5), me.group(1)) and _同(mt.group(2), me.group(3)) and _同(mt.group(2), mq.group(1))):
        return None
    T, n, k = _F(mt.group(1)), _F(mt.group(4)), _F(me.group(2))
    v = T - n * k
    if v < 0:
        return None
    return _ok(v, [f"短句：總＝{T} {mt.group(2)} {mt.group(3)}", f"短句：{n} {mt.group(5)} × 每份 {k}＝{n * k}", f"所求：剩＝{v}"])


# ───────────────────── 百分比分割差 ─────────────────────
def 百分比分割差(q):
    """p1% of the G are A, p2% are B, and the rest are C ＋ there are T G ＋ how many more A are there than C → 各組＝%×T 相減。（3194）"""
    if not 開("百分比分割差"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\b{N}% of the ([a-z]+) are ([a-z]+), {N}% are ([a-z]+),? and the rest are ([a-z]+)\b", s)
    mt = re.search(rf"(?i)\bthere are {N} ([a-z]+)\b", s)
    mq = re.search(r"(?i)\bhow many (more|fewer) ([a-z]+)(?: [a-z]+)? are there than ([a-z]+)\?$", s)
    if not (m and mt and mq) or len(_數(s)) != 3 or not _同(m.group(2), mt.group(2)):
        return None
    T = _F(mt.group(1))
    組 = {m.group(3).lower(): _F(m.group(1)) / 100, m.group(5).lower(): _F(m.group(4)) / 100}
    組[m.group(6).lower()] = 1 - sum(組.values())
    if 組[m.group(6).lower()] < 0:
        return None

    def 找(w):
        w = w.lower()
        for k in 組:
            if w.startswith(k[:5]) or k.startswith(w[:5]):
                return k
        return None
    a, b = 找(mq.group(2)), 找(mq.group(3))
    if not a or not b or a == b:
        return None
    v = (組[a] - 組[b]) * T * (1 if mq.group(1).lower() == "more" else -1)
    if v <= 0 or v.denominator != 1:
        return None
    return _ok(v, [f"短句：{k}＝{p}×{T}＝{p * T}" for k, p in 組.items()] + [f"所求：{a}−{b}＝{v}"])


# ───────────────────── 年齡說法重讀 ─────────────────────
_年改 = (
    (rf"\b([A-Z][a-z]+)['’]s age is ({A35._KRX}) ([A-Z][a-z]+)['’]s age\b", r"\1 is \2 as old as \3", "A's age is K B's age → A is K as old as B"),
    (rf"\bIf ([A-Z][a-z]+) is {N} years old, (how|what)\b", lambda m: f"{m.group(1)} is {m.group(2)} years old. {m.group(3).capitalize()}", "If B is N years old, how … → 先陳述再問"),
    (rf"\bIf ([A-Z][a-z]+)['’]s age is {N}, (how|what|calculate)\b", lambda m: f"{m.group(1)} is {m.group(2)} years old. {m.group(3).capitalize()}", "If B's age is N, … → B is N years old."),
    (rf"(?i)\b(how old will [A-Z][a-z]+ be) after {N} years\?", r"\1 in \2 years?", "be after N years → be in N years"),
)


def 年齡說法重讀(q):
    """年齡說法改成主程式會讀的標準說法，整題交回英文讀解重讀（A1三十三._問，深度 1）。（1400）"""
    if not 開("年齡說法重讀"):
        return None
    import 英文樣板_A1三十三 as A33
    if A33._深[0]:
        return None
    s, 改 = 正規(q), []
    for rx, to, 說 in _年改:
        s2 = re.sub(rx, to, s)
        if s2 != s:
            改.append(f"說法改寫：{說}")
            s = s2
    if not 改 or not re.search(r"(?i)\bold\b|\bage", s):
        return None
    r = A33._問(s)
    if r.get("status") != "ok":
        return None
    return dict(r, 過程=改 + [f"短句：改寫後：{s}"] + list(r.get("過程", [])))


# ───────────────────── 週費差年 ─────────────────────
def 週費差年(q):
    """$a/hour for h1 hours per week of X and $b/hour for h2 hours a week of Y ＋ how much more … on Y than X in a year
    → (b·h2 − a·h1)×(1 year＝52 week，知識庫 換算)。（7466）"""
    if not 開("週費差年"):
        return None
    s = 正規(q)
    項 = re.findall(rf"(?i)\${N}(?:/| per | an | a )hour for {N} hours? (?:per|a|each|every) week of ([a-z]+)(?: [a-z]+)?", s)
    mq = re.search(r"(?i)how much more (?:does|did|will) (?:he|she|they|[A-Z][a-z]+) (?:spend|pay) on ([a-z]+)(?: [a-z]+)? than (?:on )?([a-z]+)(?: [a-z]+)? (?:in|per|each|every) (?:a |one )?(year|month)\?$", s)
    if len(項) != 2 or not mq or len(_數(s)) != 4:
        return None
    週 = {_單數(x).lower(): _F(p) * _F(h) for p, h, x in 項}
    A, B = _單數(mq.group(1)).lower(), _單數(mq.group(2)).lower()
    if A not in 週 or B not in 週 or A == B:
        return None
    k = _換算(mq.group(3).lower(), "week")
    if k is None:
        return None
    v = (週[A] - 週[B]) * k
    if v <= 0:
        return None
    return _ok(v, [f"短句：{x} 每週＝{w}" for x, w in 週.items()] + [f"短句：1 {mq.group(3)}＝{k} week（知識庫 換算）", f"所求：({週[A]}−{週[B]})×{k}＝{v}"])


# ───────────────────── 盒裝合計 ─────────────────────
def 盒裝合計(q):
    """There are n boxes of X that hold／have m Y. …（多句）＋ There is 1 box of k Y ＋ How many X are there in total → Σ n×m。（2703）"""
    if not 開("盒裝合計"):
        return None
    s = 正規(q)
    句 = A35._句(s)
    if len(句) < 3:
        return None
    mq = re.fullmatch(r"(?i)how many ([a-z]+) are there(?: in total| altogether| in all)?\?", 句[-1])
    if not mq:
        return None
    X = _單數(mq.group(1))
    合, 步 = Fraction(0), []
    for st in 句[:-1]:
        m = re.fullmatch(rf"(?i)there (?:are|is) {N} (?:boxes|box|bags?|packs?|jars?|cartons?|crates?) of {N}? ?(?:[a-z]+ )?([a-z]+)(?: (?:that|which) (?:hold|holds|have|has|contain|contains) {N} (?:[a-z]+ )?([a-z]+))?\.", st)
        if not m:
            return None
        n = _F(m.group(1))
        if m.group(2) and not m.group(4):          # There is 1 box of 11 red crayons
            k, Y = _F(m.group(2)), m.group(3)
        elif m.group(4) and not m.group(2):        # boxes of crayons that hold 8 orange crayons
            k, Y = _F(m.group(4)), m.group(5)
            if not _同(m.group(3), Y):
                return None
        else:
            return None
        if _單數(Y) != X:
            return None
        合 += n * k
        步.append(f"短句：{n} 盒 × {k} {Y}＝{n * k}")
    return _ok(合, 步 + [f"所求：Σ＝{合}"])


# ───────────────────── 填到分數 ─────────────────────
def 填到分數(q):
    """capacity of C U ＋ fills … at the rate of r U per T ＋ how long … to fill … to f of its capacity → C×f÷r。（6973）"""
    if not 開("填到分數"):
        return None
    s = 正規(q)
    mc = re.search(rf"(?i)\bcapacity of {N} ([a-z]+)\b", s)
    mr = re.search(rf"(?i)\bat (?:the |a )?rate of {N} ([a-z]+) (?:per|an|a|each) ([a-z]+)\b", s)
    mq = re.search(r"(?i)\bhow long will it take to fill (?:the|it)(?: [a-z]+)? to (\d+/\d+|half|a (?:third|quarter)|one[- ](?:third|quarter|half)|three[- ]quarters|\d+%) of its capacity\?$", s)
    if A38._開54():
        # A1 第五十四任【新增】換說法（NIM 填到分數-2#3；舊說法沒對上才試）：
        #   容量＝total volume of／volume of／holds N U；率＝delivers／pumps／pours／adds N U (of water) each／every／per T；
        #   問＝What is the time required／needed to fill …／How many T will it take to fill … to F of its capacity?
        mc = mc or re.search(rf"(?i)\b(?:has a )?(?:total )?volume of {N} ([a-z]+)\b", s) or re.search(rf"(?i)\b(?:holds|can hold) {N} ([a-z]+)\b", s)
        mr = mr or re.search(rf"(?i)\b(?:delivers|pumps|pours|adds|supplies) {N} ([a-z]+)(?: of [a-z]+)? (?:per|an|a|each|every) ([a-z]+)\b", s)
        mq = mq or re.search(r"(?i)\b(?:how long will it take|how long does it take|what is the time (?:required|needed)|how many [a-z]+ will it take) to fill (?:the|it)(?: [a-z]+)? to (\d+/\d+|half|a (?:third|quarter)|one[- ](?:third|quarter|half)|three[- ]quarters|\d+%) of its capacity\?$", s)
        mu = re.search(r"(?i)\bhow many ([a-z]+) will it take to fill\b", s)
        if mu and mr and not _同(mu.group(1), mr.group(3)):
            return None
    if not (mc and mr and mq) or not _同(mc.group(2), mr.group(2)):
        return None
    f = mq.group(1).lower()
    k = Fraction(f[:-1]) / 100 if f.endswith("%") else (Fraction(f) if "/" in f else A35._K詞.get(f.replace("-", " ")) or A35._K詞.get(f))
    if k is None or not 0 < k <= 1:
        return None
    if len(_數(re.sub(r"\d+/\d+", "frac", s))) != 2 + (1 if f.endswith("%") else 0):
        return None
    v = _F(mc.group(1)) * k / _F(mr.group(1))
    return _ok(v, [f"短句：容量＝{mc.group(1)} {mc.group(2)}", f"短句：要填＝{k}×容量＝{_F(mc.group(1)) * k}", f"所求：÷ 率 {mr.group(1)}／{mr.group(3)}＝{v} {mr.group(3)}"])


# ───────────────────── 需求減已做 ─────────────────────
def 需求減已做(q):
    """S needs to V T U of X ＋ So far, S has V-ed a U of …, b U of …, and c U of … ＋ How many more U (of X) does S need to V? → T−Σ。（2720）"""
    if not 開("需求減已做"):
        return None
    s = 正規(q)
    句 = A35._句(s)
    if len(句) != 3:
        return None
    mn = re.fullmatch(rf"(?i)([A-Z][a-z]+) needs to ([a-z]+) {N} ([a-z]+)(?: of ([a-z]+))?(?: [a-z ]+)?\.", 句[0])
    if not mn:
        return None
    U = _單數(mn.group(4))
    X = mn.group(5)
    if not re.match(r"(?i)(?:so far, )?(?:she|he|they|[A-Z][a-z]+) (?:has|have|had) (?:already )?[a-z]+ ", 句[1]):
        return None
    項 = re.findall(rf"(?i)\b{N} ([a-z]+)\b", 句[1])
    if len(項) < 2 or len(項) != len(_數(句[1])) or any(_單數(u) != U for _, u in 項):
        return None
    mq = re.fullmatch(rf"(?i)how many more ([a-z]+)(?: of ([a-z]+))? (?:does|do|will) (?:she|he|they|{mn.group(1)}) (?:still )?need to {mn.group(2)}\?", 句[2])
    if not mq or _單數(mq.group(1)) != U or (mq.group(2) and X and not _同(mq.group(2), X)):
        return None
    v = _F(mn.group(3)) - sum(_F(n) for n, _ in 項)
    if v < 0:
        return None
    return _ok(v, [f"短句：要 {mn.group(2)} {mn.group(3)} {U}（目標）", f"短句：已 {mn.group(2)}＝{'＋'.join(n for n, _ in 項)}", f"所求：還要＝{v}"])


# ───────────────────── 分數預算其餘 ─────────────────────
def 分數預算其餘(q):
    """spends F1 of his budget on A, F2 of his budget on B, and the rest of his budget on C ＋ budget is $T ＋ how much … on C／A → 份額×T。（1655）"""
    if not 開("分數預算其餘"):
        return None
    s = 正規(q)
    F = r"(\d+/\d+|\d+%|a (?:third|quarter|fourth|fifth|half)|half|one[- ](?:third|quarter|fourth|fifth|half))"
    m = re.search(rf"(?i)\bspends? {F} of (?:his|her|their|the) ([a-z]+) on ([a-z ]+?), {F} of (?:his|her|their|the) \2 on ([a-z ]+?),? and the rest of (?:his|her|their|the) \2 on ([a-z ]+?)\.", s)
    mt = re.search(rf"(?i)\b(?:his|her|their|the) ([a-z]+) is \${N}\b", s)
    mq = re.search(r"(?i)\bhow much (?:is|does|did|will) (?:he|she|they|[A-Z][a-z]+) (?:spending|spend|spent) on ([a-z ]+?)\?$", s)
    if not (m and mt and mq) or mt.group(1).lower() != m.group(2).lower():
        return None

    def 分(f):
        f = f.lower().replace("-", " ")
        if f.endswith("%"):
            return Fraction(f[:-1]) / 100
        if "/" in f:
            return Fraction(f)
        return A35._K詞.get(f)
    p1, p2 = 分(m.group(1)), 分(m.group(4))
    if p1 is None or p2 is None or p1 + p2 >= 1:
        return None
    用 = 1 + sum(1 for x in (m.group(1), m.group(4)) if re.match(r"\d", x))
    if len(_數(re.sub(r"\d+/\d+", "frac", s))) != 用 - sum(1 for x in (m.group(1), m.group(4)) if "/" in x):
        return None
    份 = {m.group(3).strip().lower(): p1, m.group(5).strip().lower(): p2, m.group(6).strip().lower(): 1 - p1 - p2}
    目 = mq.group(1).strip().lower()
    k = next((份[x] for x in 份 if x == 目 or x.split()[-1] == 目.split()[-1]), None)
    if k is None:
        return None
    T = _F(mt.group(2))
    v = k * T
    return _ok(v, [f"短句：{x}＝{p}×{m.group(2)}" for x, p in 份.items()] + [f"短句：{m.group(2)}＝{T}", f"所求：{目}＝{k}×{T}＝{v}"])


# ───────────────────── 倍量合計 ─────────────────────
def 倍量合計(q):
    """A Vs K times the amount of X that B does ＋ If B Vs N X ＋ how many X do they both V altogether → N＋K·N。（3342）
    S can V1 X in N U ＋ If it takes S K that long to V2 X ＋ how long … to both V1 and V2 → N＋K·N。（6931）"""
    if not 開("倍量合計"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\b([A-Z][a-z]+) [a-z]+ ({A35._KRX}) the (?:amount|number) of ([a-z]+) that ([A-Z][a-z]+) does\.", s)
    if m:
        mb = re.search(rf"(?i)\bif {m.group(4)} [a-z]+ {N} ([a-z]+), how many ([a-z]+) do they (?:both )?[a-z]+(?: altogether| in total| together)?\?$", s)
        if not mb or not (_同(mb.group(2), m.group(3)) and _同(mb.group(3), m.group(3))):
            return None
        k, n = A35._K(m.group(2)), _F(mb.group(1))
        if k is None or len(_數(s)) != 1 + (1 if re.search(r"\d", m.group(2)) else 0):
            return None
        return _ok(n + k * n, [f"短句：{m.group(4)}＝{n}", f"短句：{m.group(1)}＝{k}×{n}＝{k * n}", f"所求：合計＝{n + k * n}"])
    m = re.search(rf"(?i)\b([A-Z][a-z]+) can ([a-z]+) the ([a-z]+) in {N} ([a-z]+)\. If it takes (?:him|her|them) ({A35._KRX}) that long to ([a-z]+) the \3, how long will it take (?:him|her|them) to both \2 and \7 the \3\?$", s)
    if m:
        k, n = A35._K(m.group(6)), _F(m.group(4))
        if k is None or len(_數(s)) != 1 + (1 if re.search(r"\d", m.group(6)) else 0):
            return None
        return _ok(n + k * n, [f"短句：{m.group(2)}＝{n} {m.group(5)}", f"短句：{m.group(7)}＝{k}×{n}＝{k * n}", f"所求：兩步加總＝{n + k * n} {m.group(5)}"])
    return None


# ───────────────────── 折扣省錢（主 agent 手拆 train-138）─────────────────────
def 折扣省錢(q):
    """A U of X that normally costs $a is now sold at $b（每件省 a−b）／A U of Y was sold at a discount of $d（每件省 d）
    ＋ How much will you save via discounts if you buy n1 U of X and n2 U of Y? → Σ 每件省×件數。"""
    if not 開("折扣省錢"):
        return None
    s = 正規(q)
    省, 用 = {}, 0
    for m in re.finditer(rf"(?i)\b(?:a|an|one|each) ([a-z]+) of ([a-z ]+?) (?:that|which) (?:normally|usually|regularly) costs? \${N} (?:is|was) now (?:sold at|selling for|sold for|priced at) \${N}\b", s):
        省[(_單數(m.group(1)), m.group(2).split()[-1].lower())] = _F(m.group(3)) - _F(m.group(4))
        用 += 2
    for m in re.finditer(rf"(?i)\b(?:a|an|one|each) ([a-z]+) of ([a-z ]+?) (?:was|is) (?:sold|offered|priced) (?:at|with) a discount of \${N}\b", s):
        省[(_單數(m.group(1)), m.group(2).split()[-1].lower())] = _F(m.group(3))
        用 += 1
    mq = re.search(r"(?i)\bhow much (?:will|would|do|does|did) (?:you|he|she|they|[A-Z][a-z]+) save(?: via| from| with| through| in) (?:the )?discounts? if (?:you|he|she|they|[A-Z][a-z]+) (?:buy|buys|bought) (.+?)\?$", s)
    if len(省) < 2 or not mq or any(v <= 0 for v in 省.values()):
        return None
    買 = re.findall(rf"(?i)\b{N} ([a-z]+) of ([a-z ]+?)(?=,| and |$)", mq.group(1))
    if len(買) != len(省) or len(_數(s)) != 用 + len(買):
        return None
    合, 步 = Fraction(0), []
    for n, u, x in 買:
        k = (_單數(u), x.split()[-1].lower())
        if k not in 省:
            return None
        合 += _F(n) * 省[k]
        步.append(f"短句：{x} 每{k[0]}省 {省[k]} × {n}＝{_F(n) * 省[k]}")
    return _ok(合, 步 + [f"所求：Σ 每件省×件數＝{合}"])


# ───────────────────── 面積塗層（主 agent 手拆 train-1833）─────────────────────
def 面積塗層(q):
    """wall area is A sq. ft.（或 walls take up A square feet）＋ a gallon of paint can cover C ＋ do K coats
    → 要蓋＝A×K；買幾罐＝ceil(A×K÷C)【進位】（每罐蓋 C＝容量率，同容量進位的道理）。"""
    if not 開("面積塗層"):
        return None
    s = 正規(q)
    U = r"(?:sq\.? ?ft\.?|square (?:feet|foot|meters?|yards?))"
    ma = re.search(rf"(?i)\b(?:wall|walls|room|floor|fence|house)(?: area)? (?:is|are|has an area of|take up|takes up|measures?) {N} {U}", s)
    mc = re.search(rf"(?i)\b(?:a|one|each) (gallon|can|bucket|liter|quart)(?: can)? of paint (?:can |will )?covers? {N} {U}", s)
    mk = re.search(rf"(?i)\b(?:do|apply|paint|needs?|wants?|use) {N} coats\b|\b(?:a )?(second|double) coat\b", s)
    mq = re.search(r"(?i)\bhow many (?:gallon |paint )?(gallons?|cans?|buckets?|liters?|quarts?)(?: cans)?(?: of paint)? (?:will|does|do|would|should|must) [a-z ]*?(?:buy|need|use)\b", s)
    if not (ma and mc and mk and mq):
        return None
    k = _F(mk.group(1)) if mk.group(1) else Fraction(2)
    if len(_數(s)) != 2 + (1 if mk.group(1) else 0):
        return None
    A, C = _F(ma.group(1)), _F(mc.group(2))
    要 = A * k
    v = Fraction(-(-要 // C))
    return _ok(v, [f"短句：面積＝{A}", f"短句：{k} 層 → 要蓋＝{A}×{k}＝{要}", f"短句：每{mc.group(1)}蓋 {C}", f"所求：ceil({要}÷{C})＝{v}"], "【進位】")


# ───────────────────── 分裂期數（主 agent 手拆 train-455）─────────────────────
def 分裂期數(q):
    """splitting itself into K X（每期 ×K）＋ reproduces every T days（期長）＋ how many days … one X to divide into M X
    → 一期一期模擬（速率＝隨時間重複的事件，使用者 09:32）：1→K→K²… 到 M 的期數 × T。不用 log；到不了剛好 M 就拒。"""
    if not 開("分裂期數"):
        return None
    s = 正規(q)
    mk = re.search(rf"(?i)\b(?:splitting|splits|split|dividing|divides|divide) (?:itself )?into {N} (?:separate |new )?([a-z]+)\b", s)
    mt = re.search(rf"(?i)\b(?:reproduces|divides|splits|doubles) (?:once )?every {N} (days|hours|minutes|weeks)\b", s)
    mq = re.search(rf"(?i)\bhow many (days|hours|minutes|weeks) will it take (one|1|a|an) ([a-z]+) to (?:divide|split|grow|multiply) into {N} ([a-z]+)\?$", s)
    if not (mk and mt and mq) or mt.group(2).lower() != mq.group(1).lower():
        return None
    if len(_數(s)) != 3 + (1 if mq.group(2) == "1" else 0):
        return None
    K, T, M = _F(mk.group(1)), _F(mt.group(1)), _F(mq.group(4))
    if K < 2 or K.denominator != 1:
        return None
    量, 期, 軌 = Fraction(1), 0, ["1"]
    while 量 < M and 期 < 64:
        量 *= K
        期 += 1
        軌.append(str(量))
    if 量 != M:
        return None
    return _ok(期 * T, [f"時間軸：每 {T} {mt.group(2)} 一期，每期 ×{K}", "逐期：" + "→".join(軌), f"所求：{期} 期 × {T}＝{期 * T} {mq.group(1)}"], "【時間軸模擬】")


族們 = (("和關係", 和關係), ("關係鏈換單位", 關係鏈換單位), ("速度面積", 速度面積), ("百分比問部分", 百分比問部分),
       ("同率比例", 同率比例), ("總量減分項", 總量減分項), ("總量減每份", 總量減每份), ("百分比分割差", 百分比分割差),
       ("週費差年", 週費差年), ("盒裝合計", 盒裝合計), ("填到分數", 填到分數), ("年齡說法重讀", 年齡說法重讀),
       ("需求減已做", 需求減已做), ("分數預算其餘", 分數預算其餘), ("倍量合計", 倍量合計),
       ("折扣省錢", 折扣省錢), ("面積塗層", 面積塗層), ("分裂期數", 分裂期數))


def 試(q):
    if "--不要A1三十九樣板" in sys.argv:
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
