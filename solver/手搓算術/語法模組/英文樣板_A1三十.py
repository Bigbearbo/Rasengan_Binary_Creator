# -*- coding: utf-8 -*-
r"""A1 第三十任【新增】GSM8K 開發題快修族：只在英文讀解原本拒答時才試（英文讀解.解 尾端接線），不動原本會答的路徑。
每族一個函式，吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None（認不得就不答）。
防線：題裡每個數字都要被某個角色吃掉（沒被吃到的數字＝樣板外 → 不答）。

手寫拆解（照使用者示範格式；GSM8K train-1646）：
  198 passengers fit into 9 buses.   → a=198 passengers／9 buses，每台 p=a/9
  How many passengers fit in 5 buses? → x=p*5，x=?
  式：x=198/9*5=110
  對照器第一個分歧：問句讀不出所求（沒有「量÷單位＝每份」再「×另一個單位數」的概念）→ 補成【正比二量】族。

族：
  1 正比二量：「A 單位甲 … B 單位乙。問：C 單位乙（或 單位甲）時另一量多少」→ 兩量成正比
  2 頻率期間：「（N 個）X every K 時間單位（a day／every morning）。問：在 M 時間單位內共幾個」
  3 單量增減：「基準 N。（增加／減少 P%、花掉／吃掉 分數 of it）。問：剩下／新值」
  4 列平均：「得 a, b, and c … average score」
開關：--不要A1三十X，X＝正比二量／頻率期間／單量增減／列平均（預設開）；全部：--不要A1三十樣板
"""
import re
import sys
from fractions import Fraction

# 螺旋宣告：宣告\A1三十_GSM8K四族快修.json

_NUMW = r"\d[\d,]*(?:\.\d+)?"
_詞數 = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
       "twelve": 12, "half": Fraction(1, 2)}
_分數詞 = {"half": Fraction(1, 2), "one-third": Fraction(1, 3), "one-fourth": Fraction(1, 4), "one-fifth": Fraction(1, 5),
        "two-thirds": Fraction(2, 3), "three-fourths": Fraction(3, 4), "three-quarters": Fraction(3, 4), "one-quarter": Fraction(1, 4),
        "four-fifths": Fraction(4, 5), "two-fifths": Fraction(2, 5), "three-fifths": Fraction(3, 5), "one-tenth": Fraction(1, 10)}


def _開(x):
    return "--不要A1三十樣板" not in sys.argv and f"--不要A1三十{x}" not in sys.argv


def _F(s):
    return Fraction(s.replace(",", ""))


def _ok(v, *過程):
    return {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程)}


def _句們(q):
    return [x.strip() for x in re.split(r"(?<=[.?!])\s+", q.strip()) if x.strip()]


def _單數(w):
    w = w.lower()
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w


def _量們(s):
    """句內所有「數＋單位」：回 [(Fraction, 單位)]；$N → 單位 '$'。"""
    out = []
    for m in re.finditer(rf"(\$)?\s?({_NUMW})(?:[ -]([A-Za-z]+))?", s):
        v = _F(m.group(2))
        u = "$" if m.group(1) else (_單數(m.group(3)) if m.group(3) else "")
        out.append((v, u))
    return out


# ───────────────────────── 族 1：正比二量 ─────────────────────────
_人類 = {"worker", "man", "men", "people", "person", "machine", "pump", "painter", "student", "child", "children", "woman", "women",
       "friend", "member", "builder", "printer", "farmer", "team", "boy", "girl", "cook", "chef", "robot", "truck", "faucet", "hose"}


def 正比二量(q):
    if not _開("正比二量"):
        return None
    s = _句們(q)
    if len(s) != 2 or not s[1].endswith("?"):
        return None
    st, qq = s
    if re.search(r"(?i)\b(?:each|per|every|average|percent|ratio|twice|half|times|more|less|fewer|than|and|total|combined|together)\b|%|/", st + " " + qq):
        return None
    if not re.match(r"(?i)(?:at this rate,? )?(?:how (?:many|much|far|long)|what)\b", qq):
        return None
    a = _量們(st)
    b = _量們(re.sub(r"(?i)^(?:at this rate,?\s*)", "", qq))
    if len(a) != 2 or len(b) != 1:
        return None
    if re.sub(r"\d", "", "".join(re.findall(_NUMW, q))) != "" and False:
        return None
    (n1, u1), (n2, u2) = a
    n3, u3 = b[0]
    if not u1 or not u2 or u1 == u2 or u3 not in (u1, u2):
        return None
    if {u1, u2, u3} & _人類:
        return None
    # 陳述句的動詞必須是「量 在 量 內」型：in／for／into／over 連接
    if not re.search(r"(?i)\b(?:in|for|into|over|within)\b", st):
        return None
    if u3 == u2:
        v = n1 * n3 / n2
        換 = f"每 1 {u2} ＝ {n1}/{n2} {u1}；{n3} {u2} → {v} {u1}"
    else:
        v = n2 * n3 / n1
        換 = f"每 1 {u1} ＝ {n2}/{n1} {u2}；{n3} {u1} → {v} {u2}"
    if n3 == 0 or v <= 0:
        return None
    return _ok(v, f"短句：{n1} {u1} 對 {n2} {u2}（正比）；問 {n3} {u3}", 換, f"答：{v}")


# ───────────────────────── 族 2：頻率期間 ─────────────────────────
_時 = {"minute": 1, "hour": 60, "day": 1440, "week": 10080, "year": 52 * 10080, "decade": 520 * 10080,
      "morning": 1440, "night": 1440, "evening": 1440, "afternoon": 1440}
_時詞數 = {"a": 1, "an": 1, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}


def _期(s):
    """片語（含數）→ 分鐘數；認不得 None。例 'a decade'／'two weeks'／'2.5-hour'／'4 weeks'。"""
    s = re.sub(r"(?<=[a-z]) [a-z]+$", "", s.lower().strip()) if re.search(rf"[\d a-z.]-(?:minute|hour|day|week|year)\b", s.lower()) else s
    m = re.fullmatch(rf"\s*(?:an? |the )?({_NUMW}|[a-z]+)?[ -]?(minutes?|hours?|days?|weeks?|years?|decades?)\s*", s.lower())
    if not m:
        return None
    k = m.group(1)
    if k is None:
        n = Fraction(1)
    elif re.fullmatch(_NUMW, k):
        n = _F(k)
    elif k in _時詞數:
        n = Fraction(_時詞數[k])
    else:
        return None
    return n * _時[_單數(m.group(2))]


def 頻率期間(q):
    if not _開("頻率期間"):
        return None
    s = _句們(q)
    if len(s) != 2 or not s[1].endswith("?"):
        return None
    st, qq = s
    mq = re.match(r"(?i)how many\b.*\b(?:in|during|for|over) (?P<p>(?:an? |the )?[\w.\- ]+?)\s*\?$", qq)
    if not mq or re.search(_NUMW, qq.replace(mq.group("p"), "")):
        return None
    P = _期(re.sub(r"(?i)^(?:a|the) (?=\d)", "", mq.group("p")))
    if P is None:
        return None
    # 陳述句：…every (K )?單位／every morning
    me = re.search(r"(?i)\bevery (?:(?P<k>" + _NUMW + r"|[a-z]+) )?(?P<u>minutes?|hours?|days?|weeks?|years?|mornings?|nights?|evenings?|afternoons?)\b", st)
    if not me:
        return None
    k = me.group("k")
    if k is None:
        K = Fraction(1)
    elif re.fullmatch(_NUMW, k):
        K = _F(k)
    elif k.lower() in _時詞數:
        K = Fraction(_時詞數[k.lower()])
    else:
        return None
    週 = K * _時[_單數(me.group("u"))]
    其他 = st[:me.start()] + " " + st[me.end():]
    # 每次的量：「every」以外的數（沒有就 1，但 every 後面沒寫 K 時不猜）；只能有一個
    數們 = re.findall(rf"\b(?:{_NUMW}|one|two|three|four|five|six|seven|eight|nine|ten)\b", 其他, flags=re.I)
    if len(數們) > 1:
        return None
    if me.group("k") is None and not 數們:
        return None  # 'every morning' 沒說幾個 → 不猜
    c = Fraction(1)
    if 數們:
        t = 數們[0].lower()
        c = _F(t) if re.fullmatch(_NUMW, t) else Fraction(_時詞數[t])
    v = c * P / 週
    if v.denominator != 1:
        return None
    return _ok(v, f"短句：每 {週} 分鐘做 {c} 次／個；期間 {P} 分鐘", f"式：{c}*{P}/{週}", f"答：{v}")


# ───────────────────────── 族 3：單量增減 ─────────────────────────
def 單量增減2(q):
    if not _開("單量增減"):
        return None
    s = _句們(q)
    if len(s) == 3 and s[2].endswith("?"):
        基, 變, 問 = s
    elif len(s) == 2 and s[1].endswith("?"):
        基, 問 = s
        變 = None
    else:
        return None
    # 基準：恰一個數
    nb = re.findall(_NUMW, 基)
    if len(nb) != 1 and 變 is not None:
        return None
    if 變 is not None:
        N = _F(re.findall(_NUMW, 基)[0])
        mv = re.fullmatch(rf"(?:He|She|They|It) (?:spends|spent|gives|gave|eats|ate|uses|used|loses|lost|sells|sold|donates|donated) (?P<f>[a-z\-]+|{_NUMW}%|{_NUMW}/{_NUMW}) of (?:that|it|them|his money|her money)\.?", 變)
        if not mv or not re.search(r"(?i)\b(?:left|remain|remaining)\b", 問) or re.search(_NUMW, 問):
            return None
        f = mv.group("f")
        if f.lower() in _分數詞:
            fr = _分數詞[f.lower()]
        elif f.endswith("%"):
            fr = _F(f[:-1]) / 100
        elif "/" in f:
            a, b = f.split("/")
            fr = Fraction(int(a), int(b))
        else:
            return None
        if not 0 < fr < 1:
            return None
        v = N * (1 - fr)
        return _ok(v, f"短句：基準 {N}；花掉／用掉 {fr}", f"式：{N}*(1-{fr})", f"答：{v}")
    # 兩句：「基準 … increased by P% … What is the new price?」
    m = re.search(rf"(?i)\b(?:was|were|is|are)\s+(?:increased|raised|decreased|reduced|lowered)\s+by\s+(?P<p>{_NUMW})%", 基)
    if not m or not re.search(r"(?i)\bnew\b", 問) or len(re.findall(_NUMW, 基)) != 2 or re.search(_NUMW, 問):
        return None
    N = None
    for x in re.findall(rf"\$({_NUMW})", 基):
        N = _F(x)
    if N is None:
        return None
    P = _F(m.group("p")) / 100
    sign = 1 if re.search(r"(?i)increased|raised", m.group(0)) else -1
    v = N * (1 + sign * P)
    return _ok(v, f"短句：基準 {N}；{'增' if sign > 0 else '減'} {P}", f"式：{N}*(1{'+' if sign > 0 else '-'}{P})", f"答：{v}")


# ───────────────────────── 族 4：列平均 ─────────────────────────
def 列平均(q):
    if not _開("列平均"):
        return None
    s = _句們(q)
    if len(s) != 2 or not re.fullmatch(r"(?i)what is (?:his|her|their|the) (?:average|mean)(?: [a-z]+)?\?", s[1]):
        return None
    m = re.search(rf"\b((?:{_NUMW}(?:, and |, | and ))+{_NUMW})\b", s[0])
    if not m:
        return None
    xs = [_F(x) for x in re.findall(_NUMW, m.group(1))]
    if len(re.findall(_NUMW, s[0])) != len(xs) or len(xs) < 3:
        return None
    v = sum(xs) / len(xs)
    if (v * 10).denominator != 1:
        return None
    return _ok(v, f"短句：列出 {len(xs)} 個數 {'、'.join(str(x) for x in xs)}", f"式：總和 {sum(xs)} ÷ {len(xs)}", f"答：{v}")


族們 = (("正比二量", 正比二量), ("頻率期間", 頻率期間), ("單量增減", 單量增減2), ("列平均", 列平均))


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
