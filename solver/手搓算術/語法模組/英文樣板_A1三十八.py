# -*- coding: utf-8 -*-
r"""A1 第三十八任【新增】：接在 A1三十七 之後（由 英文樣板_A1三十三.試 尾端呼叫），只在英文讀解（含 A1二九～三十七）都拒答時才試；
原本會答的路徑一行不動。每族吃整題文字，回 {"status":"ok","value":Fraction,"過程":[…]} 或 None。
說法對照寫在 英文階梯\說法表.jsonl 的 "線": "A1" 行（族名同下）。共用小工具借 英文樣板_A1三十五／三十六／三十七。

防線（每族都有）：先把數詞正規成阿拉伯數字；題裡每個數字都要被某個角色吃掉，數字個數對不上就不答。

補件（接進既有通用零件，不另寫一份）
  時序帳補：A1三十六.時序帳 原本走到 return None 的子句，改呼叫 時序帳補（關：--不要A1三十八時序帳補）。
           起點 has N X to V／brought N X (to …)／won a prize（未知 x）；V N of them（減，記上筆）；
           will V K the number of X S did this week（減 K×上筆）；gave／donated K of them／his winnings（×(1−K)）；
           Of the remaining X, S gave K to A, and another N to B（×(1−K)，−N）；spent $N on …（減）；
           had $N left (over)（末，解起點）；, then 連接的兩事件各自入帳。問 did S win（起點）／will be left to V after …（帳尾）。

族（開關：--不要A1三十八<族>；全部：--不要A1三十八樣板）
  最小成本組合：packs of N … at $P per package ＋ individual … $Q each ＋ 各類需求 n_i ＋ least amount → Σ min_k(kP＋max(0,n−kN)Q)
           （允許多買；train-803 主 agent 裁定 16，標答 17 列題壞）。
"""
import re
import sys
from fractions import Fraction

import 英文樣板_A1三十五 as A35
import 英文樣板_A1三十六 as A36

正規, _數, _F, _K, _K數, _同, _句, _單數 = A35.正規, A35._數, A35._F, A35._K, A35._K數, A35._同, A35._句, A35._單數
_R, _解一, _sp = A36._R, A36._解一, A36._sp
N = r"(\d+(?:\.\d+)?)"
_KX = A35._KRX


def 開(x):
    return "--不要A1三十八樣板" not in sys.argv and f"--不要A1三十八{x}" not in sys.argv


def _開54():
    """A1 第五十四任開關：環境變數 A1五十四=0 → 全回第五十三任。"""
    import os
    return os.environ.get("A1五十四") != "0"


def _ok(v, 過程, 標=None):
    r = {"status": "ok", "路由": "英文讀解", "value": Fraction(v), "推測": False, "拒因": "", "過程": list(過程) + [f"答：{v}"]}
    if 標:
        r["標記"] = [標]
        r["過程"].insert(-1, 標)
    return r


# ───────────────────── 時序帳補（接 A1三十六.時序帳）─────────────────────
_主 = r"^(?:(?:he|she|they|it|(?!Of\b|The\b|In\b|On\b)[A-Z][a-z]+) )?(?:only |then |also )?"
_時頭 = r"(?i)^(?:(?:(?:this|next|last|that) )?(?:week|month|year|day|morning|evening)|the next (?:day|morning|week)|on [A-Z][a-z]+),\s*"


def 時序帳補(子, 事件們, 上筆):
    """回 (事件們, 吃掉的數字個數) 或 None。事件＝(起／加／減／乘／末, 值)。"""
    if not 開("時序帳補"):
        return None
    子 = re.sub(_時頭, "", 子.strip())
    片 = re.split(r"(?i),? (?:and )?then ", 子)
    if len(片) > 1:
        out, 用 = [], 0
        已 = list(事件們)
        for p in 片:
            a = 時序帳補(p, 已, 上筆)
            if a is None:
                return None
            out += a[0]
            已 += a[0]
            用 += a[1]
        return out, 用
    子 = re.sub(_主, "", 子.strip())
    子l = 子
    if not 事件們:
        m = re.fullmatch(rf"(?i)(?:has|have|had|brought|bought) {N} ([a-z]+)(?: to [a-z]+(?: [a-z]+)?)?", 子l)
        if m:
            return [("起", _R(_F(m.group(1))))], 1
        m = re.fullmatch(r"(?i)won (?:a|an|the) (?:[a-z]+ )*?(?:prize|lottery|award|jackpot)(?: at (?:a|the) [a-z ]+)?", 子l)
        if m:
            return [("起", None)], 0
        m = re.fullmatch(rf"(?i)(?:started|starts) off with {N} (?:[a-z]+ )?([a-z]+)", 子l)
        if m:
            return [("起", _R(_F(m.group(1))))], 1
        return None
    m = re.fullmatch(rf"(?i)gave (?:her|him|them) {N} ([a-z]+)(?: for (?:her|his|their) [a-z]+)?", 子l)
    if m:
        v = _R(_F(m.group(1)))
        上筆[0] = v
        return [("加", v)], 1
    m = re.fullmatch(rf"(?i)(?:bought|got|received) {N} more(?: [a-z]+)?(?: at (?:a|the) [a-z ]+)?", 子l)
    if m:
        v = _R(_F(m.group(1)))
        上筆[0] = v
        return [("加", v)], 1
    m = re.fullmatch(rf"(?i)(?:will )?(?:paints?|paint|eats?|ate|sells?|sold|uses?|used|reads?|read|finish(?:es|ed)?|plants?|planted) {N} of them", 子l)
    if m:
        v = _R(_F(m.group(1)))
        上筆[0] = v
        return [("減", v)], 1
    m = re.fullmatch(rf"(?i)will [a-z]+ ({_KX}) the number of ([a-z]+) (?:he|she|they) did (?:this|last) [a-z]+", 子l)
    if m and 上筆[0] is not None and _K(m.group(1)) is not None:
        v = _R(_K(m.group(1))) * 上筆[0]
        上筆[0] = v
        return [("減", v)], _K數(m.group(1))
    m = re.fullmatch(rf"(?i)(?:gave|gives|donated|donates|sold|sells) ({_KX}) of (?:them|it|(?:his|her|their) [a-z]+)(?: back)?(?: to [a-z ]+)?", 子l)
    if m and _K(m.group(1)) is not None and _K(m.group(1)) < 1:
        return [("乘", _R(1 - _K(m.group(1))))], _K數(m.group(1))
    m = re.fullmatch(rf"(?i)of the remaining ([a-z]+), (?:he|she|they) gave ({_KX}) to [A-Za-z ,]+?, and another {N} to [A-Za-z ,]+", 子l)
    if m and _K(m.group(2)) is not None and _K(m.group(2)) < 1:
        return [("乘", _R(1 - _K(m.group(2)))), ("減", _R(_F(m.group(3))))], _K數(m.group(2)) + 1
    m = re.fullmatch(rf"(?i)(?:spent|spends|paid|pays) \${N} (?:on|for) [a-z ]+", 子l)
    if m:
        return [("減", _R(_F(m.group(1))))], 1
    m = re.fullmatch(rf"(?i)(?:had|has) \${N} left(?: over)?", 子l)
    if m:
        return [("末", _R(_F(m.group(1))))], 1
    return None


def 時序帳問補(問, 末們, 完成):
    """回 "起"（問起點）／"尾"（問帳尾）／None。"""
    if not 開("時序帳補"):
        return None
    if 末們 and re.fullmatch(r"(?i)how (?:many dollars|much(?: money)?) did (?:she|he|they|[A-Z][a-z]+) win\?", 問):
        return "起"
    if not 末們 and 完成 is None and (re.fullmatch(r"(?i)how many [a-z]+ will be left(?: to [a-z]+)?(?: after (?:next|this) [a-z]+)?\?", 問) or
                                     re.fullmatch(r"(?i)how many [a-z]+ did (?:she|he|they|[A-Z][a-z]+) have left\?", 問)):
        return "尾"
    return None


# ───────────────────── 關係網補（接 A1三十七.關係網）─────────────────────
def 關係網補(子, v, var, eqs, 物):
    """S has N more X than her sister T who has M X（兩條）；S has (already) V-en K the number of X that both girls have（＝K×Σ前面的人）；
    A farm has N less than K times the amount of A as B（A＝K·B∓N，類別當變數）；there are N total X（Σ類別＝N）。回吃掉的數字個數。"""
    if not 開("關係網補"):
        return None
    sp = _sp()
    m = re.fullmatch(rf"([A-Z][a-z]+) (?:has|have|owns) {N} (more|fewer|less) ([a-z]+) than (?:her|his|their) [a-z]+ ([A-Z][a-z]+),? who (?:has|have|owns) {N} ([a-z]+)", 子)
    if m and _同(m.group(4), m.group(7)):
        if 物[0] and not _同(物[0].split()[-1], m.group(4)):
            return None
        物[0] = 物[0] or m.group(4)
        a, b = v(m.group(1)), v(m.group(5))
        sg = 1 if m.group(3) == "more" else -1
        eqs.append(sp.Eq(a, b + sg * _R(_F(m.group(2)))))
        eqs.append(sp.Eq(b, _R(_F(m.group(6)))))
        return 2
    m = re.fullmatch(rf"([A-Z][a-z]+) (?:has|have) (?:already )?[a-z]+ ({_KX}) the number of ([a-z]+) that (?:both|the 2|all the) (?:girls|boys|kids|children) have", 子)
    if m and _K(m.group(2)) is not None and len(var) >= 2 and 物[0] and _同(物[0].split()[-1], m.group(3)):
        前 = list(var.values())
        eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * sum(前)))
        return _K數(m.group(2))
    m = re.fullmatch(rf"(?i)(?:a|the) [a-z]+ has {N} (less|fewer|more) than ({_KX}) the (?:amount|number) of ([a-z]+) as ([a-z]+)", 子)
    if m and _K(m.group(3)) is not None:
        sg = 1 if m.group(2).lower() == "more" else -1
        eqs.append(sp.Eq(v(m.group(4)), _R(_K(m.group(3))) * v(m.group(5)) + sg * _R(_F(m.group(1)))))
        物[0] = 物[0] or "類"
        return 1 + _K數(m.group(3))
    m = re.fullmatch(rf"(?i)there are {N} total ([a-z]+)", 子)
    if m and len(var) >= 2:
        eqs.append(sp.Eq(sum(var.values()), _R(_F(m.group(1)))))
        return 1
    # 地名多字：New York is K as populated as (all of) New England；New England has N people
    P = r"((?:[A-Z][a-z]+ )*[A-Z][a-z]+)"
    m = re.fullmatch(rf"{P} is ({_KX}) as (?:populated|populous|large|big) as (?:all of )?{P}", 子)
    if m and _K(m.group(2)) is not None:
        eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(3))))
        物[0] = 物[0] or "people"
        return _K數(m.group(2))
    m = re.fullmatch(rf"{P} has {N} people", 子)
    if m and len(m.group(1).split()) > 1:
        eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
        物[0] = 物[0] or "people"
        return 1
    # 名單：A, B, C and(,) D are siblings／friends → 每人一個變數
    m = re.fullmatch(r"((?:[A-Z][a-z]+, )+[A-Z][a-z]+,? and,? [A-Z][a-z]+) are (?:siblings|friends|cousins|classmates|brothers|sisters)", 子)
    if m:
        for w in re.findall(r"[A-Z][a-z]+", m.group(1)):
            v(w)
        return 0
    # the N of them crowd onto a scale … → 人數核對
    m = re.fullmatch(rf"(?i)the {N} of them [a-z]+ (?:onto|on) (?:a|the) [a-z]+(?: [a-z ]+)?", 子)
    if m:
        return 1 if _F(m.group(1)) == len(var) else None
    # 一句兩事實（, and 接下一個人）
    片 = re.split(r",? and (?=[A-Z][a-z]+ (?:is|has|weighs)\b)", 子)
    tot = 0
    for p in 片:
        a = _關係子(p.strip(), v, eqs, 物, sp)
        if a is None:
            return None
        tot += a
    return tot


def _關係子(p, v, eqs, 物, sp):
    m = re.fullmatch(rf"([A-Z][a-z]+) weighs {N} (more|less|fewer) (pounds|kg|kilograms) than ([A-Z][a-z]+)", p)
    if m:
        sg = 1 if m.group(3) == "more" else -1
        eqs.append(sp.Eq(v(m.group(1)), v(m.group(5)) + sg * _R(_F(m.group(2)))))
        return 1
    m = re.fullmatch(rf"([A-Z][a-z]+) is {N} years? (older|younger) than ([A-Z][a-z]+)", p)
    if m:
        sg = 1 if m.group(3) == "older" else -1
        eqs.append(sp.Eq(v(m.group(1)), v(m.group(4)) + sg * _R(_F(m.group(2)))))
        return 1
    m = re.fullmatch(rf"([A-Z][a-z]+) is {N} years? old", p)
    if m:
        eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
        return 1
    m = re.fullmatch(rf"([A-Z][a-z]+) (?:has|owns) ({_KX}) as many ([a-z]+) as ([A-Z][a-z]+)(?: has| does)?", p)
    if m and _K(m.group(2)) is not None and (物[0] is None or _同(物[0].split()[-1], m.group(3))):
        物[0] = 物[0] or m.group(3)
        eqs.append(sp.Eq(v(m.group(1)), _R(_K(m.group(2))) * v(m.group(4))))
        return _K數(m.group(2))
    m = re.fullmatch(rf"([A-Z][a-z]+) (?:has|owns) {N}", p)
    if m and 物[0]:
        eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
        return 1
    return None


def 關係問補(問, var, 物):
    """回 (所求式, 問句裡吃掉的數字個數) 或 None。"""
    if not 開("關係網補"):
        return None
    import 英文樣板_A1三十七 as A37
    問 = re.sub(r",\?$", "?", 問.strip())
    m = re.fullmatch(r"(?i)how many [a-z]+ (?:has|have|did) ([A-Z][a-z]+) (?:already )?[a-z]+\?", 問) or \
        re.fullmatch(r"(?i)how many ([a-z]+) are there\?", 問)
    if m:
        k = A37._名(m.group(1))
        return (var[k], 0) if k in var else None
    m = re.fullmatch(r"(?i)how many more ([a-z]+) does ([A-Z][a-z]+) have than ([A-Z][a-z]+)\?", 問)
    if m and 物[0] and _同(物[0].split()[-1], m.group(1)):
        a, b = A37._名(m.group(2)), A37._名(m.group(3))
        return (var[a] - var[b], 0) if a in var and b in var else None
    if re.fullmatch(r"(?i)what is their total weight\?", 問) and len(var) >= 2:
        return sum(var.values()), 0
    if re.fullmatch(r"(?i)calculate the combined population of both (?:states|cities|towns|countries)\.?", 問) and len(var) == 2:
        return sum(var.values()), 0
    m = re.fullmatch(rf"(?i)how old are all {N} (?:family members|siblings|of them) (?:in total|combined|together)\?", 問)
    if m and _F(m.group(1)) == len(var):
        return sum(var.values()), 1
    return None


# ───────────────────── 期間補（接 A1三十六.期間鏈合計）─────────────────────
_週日 = r"(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)"


def 期間補(st, v, var, eqs, 上):
    """人數當主詞：On P, N X V-ed Y → 期(P)＝N；On P, N fewer/more X V-ed Y → 期(P)＝上一期±N。回吃掉的數字個數。"""
    if not 開("期間補"):
        return None
    sp = _sp()
    m = re.fullmatch(rf"On ({_週日}), {N} (fewer|more|less) ([a-z]+) [a-z]+(?: [a-z]+)?", st)
    if m and 上[0] is not None:
        prev = var[上[0]]
        sg = 1 if m.group(3) == "more" else -1
        eqs.append(sp.Eq(v(m.group(1)), prev + sg * _R(_F(m.group(2)))))
        return 1
    m = re.fullmatch(rf"On ({_週日}), {N} ([a-z]+) [a-z]+(?: [a-z]+)?", st)
    if m and not var:
        eqs.append(sp.Eq(v(m.group(1)), _R(_F(m.group(2)))))
        return 1
    return None


def 期間問補(問, var):
    if not 開("期間補"):
        return False
    m = re.fullmatch(rf"(?i)how many [a-z]+ [a-z]+(?: [a-z]+)? on ({_週日}) and ({_週日})\?", 問)
    return bool(m) and {m.group(1).lower(), m.group(2).lower()} == set(var)


# ───────────────────── 剩餘鏈分項補（接 A1三十六.剩餘鏈分項）─────────────────────
_平分 = r"(?:each employee (?:receives|gets|earns|is paid) the same (?:wage|amount|salary)|the (?:wages?|salary|money) (?:is|are) (?:split|shared|divided|distributed) (?:equally|evenly) (?:among|between) (?:the|all the|all) (?:\d+ )?employees|(?:the )?employees (?:are paid|share the wages?|get paid) (?:equally|evenly))"
_每人問 = r"(?:amount of money each employee is paid|how much (?:money )?(?:does|will|is) each employee (?:get|earn|receive|make|paid|get paid))"


def 剩餘鏈分項補(s, mh, mr):
    """Codex 快驗三說法：①P% of the original/initial/total revenue（基準＝原收入）②平分同義（split equally among the employees …）
    ③口語 the rest (of the money) goes to / is paid as / on employee wages（餘額全當薪資）。第一項之後沒交代基準（不是 of the remaining／original）→ 照樣拒。"""
    if not 開("剩餘鏈分項補"):
        return None
    項 = re.split(r", and |, | and (?=the rest\b)", mr.group(3))
    R = _F(mr.group(1))
    鏈 = []                # (p, 名, 基)：基＝剩／原
    用 = 2
    for i, x in enumerate(項):
        x = x.strip()
        m = re.fullmatch(rf"{N}% (?:of the (remaining(?: amount)?|original revenue|initial revenue|total revenue|original amount) )?(?:in|on|for|as) ([a-z ]+)", x)
        if m:
            基 = "剩" if (m.group(2) or "").startswith("remaining") else ("原" if m.group(2) else None)
            if i == 0:
                基 = "原" if 基 in (None, "原") else None
            if 基 is None:
                return None              # 沒交代百分比基準 → 照樣拒
            鏈.append((_F(m.group(1)) / 100, m.group(3), 基))
            用 += 1
            continue
        m = re.fullmatch(r"(?:(?:and )?the rest(?: of the (?:money|amount|revenue))? (?:goes to|is paid as|is paid in|on|in|as|for) ([a-z ]+))", x)
        if m and i == len(項) - 1 and i > 0:
            鏈.append((Fraction(1), m.group(1), "剩"))
            continue
        return None
    if len(鏈) < 2 or not re.search(r"wages?$", 鏈[-1][1]):
        return None
    if not (re.search(rf"(?i)\b{_平分}\b", s) and re.search(rf"(?i)\b{_每人問}\b", s)):
        return None
    用 += len(re.findall(r"(?i)among (?:the|all the|all) (\d+) employees", s))
    if 用 != len(_數(s)):
        return None
    人 = _F(mh.group(1) or mh.group(2))
    if 人 == 0:
        return None
    rem = R
    for p, _, 基 in 鏈[:-1]:
        rem = rem - p * (R if 基 == "原" else rem)
    p, _, 基 = 鏈[-1]
    v = p * (R if 基 == "原" else rem) / 人
    if v < 0 or (v * 100).denominator != 1:
        return None
    return _ok(v, [f"短句：收入 R＝{R}", "短句：依序扣 " + "、".join(f"{p}×{'原收入' if b == '原' else '剩下'}（{a}）" for p, a, b in 鏈),
                   f"所求：wages ÷ 人數 {人}"])


# ───────────────────── 最小成本組合 ─────────────────────
def 最小成本組合(q):
    """通用零件：每一類需求 n 各自取 min over k 包（k＝0…ceil(n/包量)）kP＋max(0, n−k·包量)·Q；允許多買（剩袋）。"""
    if not 開("最小成本組合"):
        return None
    s = 正規(q)
    問 = _句(s)[-1]
    if not re.search(r"(?i)\b(?:least|minimum|cheapest|lowest)\b.*\b(?:amount of money|spend|cost|pay)\b|\b(?:least|minimum) (?:she|he|they) (?:can|could) (?:spend|pay)\b", 問):
        return None
    mp = re.search(rf"(?i)\bpacks? of {N}(?: of each [a-z]+| [a-z-]+)*? (?:at a price of|for) \${N} (?:per|a|each|for each) (?:pack|package)\b", s)
    mq = re.search(rf"(?i)\bindividual [a-z-]+(?: of each [a-z]+)? (?:at a price of|for) \${N} each\b", s)
    if not mp or not mq:
        return None
    包, P, Q = _F(mp.group(1)), _F(mp.group(2)), _F(mq.group(1))
    需 = re.findall(rf"(?i)\b{N} (?:indicate (?:that )?(?:they|she|he) )?(?:want|wants|chose|choose|request|requested|asked for) (?:the|a|an) ([a-z-]+)", s)
    if len(需) < 1:
        return None
    用 = 3 + len(需)
    mt = re.search(rf"(?i)\bOf (?:her|his|their|the) {N} [a-z]+,", s)
    if mt:
        if _F(mt.group(1)) != sum(_F(n) for n, _ in 需):
            return None
        用 += 1
    if 用 != len(_數(s)) or 包 <= 1 or P >= 包 * Q * 10:
        return None
    tot, 步 = Fraction(0), []
    for n, 類 in 需:
        n = _F(n)
        if n.denominator != 1:
            return None
        best = None
        for k in range(0, int(-(-n // 包)) + 1):
            c = k * P + max(Fraction(0), n - k * 包) * Q
            if best is None or c < best[0]:
                best = (c, k)
        tot += best[0]
        單 = max(Fraction(0), n - best[1] * 包)
        步.append(f"{類} 需 {n}：{best[1]} 包×{P}＋{單} 個×{Q}＝{best[0]}" + ("（多買，剩袋）" if best[1] * 包 > n else ""))
    return _ok(tot, ["短句：包＝" + f"{包} 個 {P} 元；單買 {Q} 元", *("比較組合：" + x for x in 步), f"所求：最少＝Σ＝{tot}"])


# ───────────────────── 比例分配 ─────────────────────
def 比例分配(q):
    """成員依序對 a:b(:c)；已知一個成員的量或總量（total／gives K of his N X to A and B）→ 每份＝已知÷份數；
    可再接一個成員的後續動作（B spends K of what she has → ×(1−K)）；問某成員。"""
    if not 開("比例分配"):
        return None
    s = 正規(q)
    mr = re.search(r"\b(\d+):(\d+)(?::(\d+))?\b", s)
    if not mr:
        return None
    份 = [_F(x) for x in mr.groups() if x]
    用 = len(份)
    名 = None
    m = re.search(r"(?i)\bratio of (?:[a-z]+ (?:that|which) )?([A-Z][a-z]+) (?:has|have) to (?:that which |what |those )?([A-Z][a-z]+) (?:has|have) is \d", s)
    if m:
        名 = [m.group(1), m.group(2)]
    if not 名:
        m = re.search(r"\b((?:[a-z]+ )?[A-Za-z]+) and ((?:[a-z]+ )?[A-Za-z]+),? (?:who [a-z]+ (?:the [a-z]+ )?)?in (?:the|a) ratio of \d", s)
        if m:
            名 = [m.group(1), m.group(2)]
            名 = [re.sub(r"^(?:bought|has|had|have|friends) ", "", x) for x in 名]
    if not 名:
        m = re.search(r"\b(?:between|among) (?:his|her|their) (?:(\d+) )?[a-z]+ ((?:[A-Z][a-z]+, )*[A-Z][a-z]+,? and [A-Z][a-z]+) in the ratio(?: of)? \d[\d:]* respectively\b", s)
        if m:
            名 = re.findall(r"[A-Z][a-z]+", m.group(2))
            if m.group(1):
                if int(m.group(1)) != len(名):
                    return None
                用 += 1
    # A1 第四十一任【新增】（舊路徑到這裡 名 是 None 就不答；以下只補 名 還是 None 的情形）：
    #   ratio of boys to girls (in …) is a:b（5558）／X was cut into k parts in the ratio a:b（2305）／
    #   (k friends) A and B, …, divided the X in the ratio of a:b（1247）
    分物 = None          # 被分的東西（總量句、問句要對上）
    段 = False           # 名是 part1、part2（問 shorter／longer part）
    頭54 = None          # A1 第五十四任：成員是「修飾語＋共同中心詞」（blue pens to red pens／fiction to non-fiction books）時的中心詞（單數）
    if not 名 and 開("比例分配補"):
        m = re.search(r"(?i)\bratio of ([a-z]+) to ([a-z]+)(?: (?:in|at|on|of) (?:a|an|the|his|her|their) [a-z ]+?)? is \d", s)
        if m and not _同(m.group(1), m.group(2)):
            名 = [m.group(1), m.group(2)]
        if not 名 and _開54():
            # A1 第五十四任【新增】（NIM 比例分配-3#1、比例分配補-1#3；舊路徑到這裡 名＝None 就不答）：
            #   ratio of A X to B X ／ ratio of A to B X（A、B 是修飾語，可帶連字號 non-fiction）→ 成員＝A、B，中心詞＝X
            m = re.search(r"(?i)\bratio of ([a-z][a-z-]*) ([a-z]+) to ([a-z][a-z-]*) ([a-z]+)(?: (?:in|at|on|of) (?:a|an|the|his|her|their) [a-z ]+?)? is \d", s)
            if m and _同(m.group(2), m.group(4)) and m.group(1).lower() != m.group(3).lower():
                名, 頭54 = [m.group(1), m.group(3)], _單數(m.group(4).lower())
            else:
                m = re.search(r"(?i)\bratio of ([a-z][a-z-]*) to ([a-z][a-z-]*) ([a-z]+)(?: (?:in|at|on|of) (?:a|an|the|his|her|their) [a-z ]+?)? is \d", s)
                if m and m.group(1).lower() != m.group(2).lower() and m.group(3).lower() not in ("is", "was"):
                    名, 頭54 = [m.group(1), m.group(2)], _單數(m.group(3).lower())
        if not 名:
            m = re.search(r"(?i)\b(?:cut|divided|split) into (\d+) (?:parts|pieces) in the ratio(?: of)? \d", s)
            if m and int(m.group(1)) == len(份):
                名 = [f"part{i + 1}" for i in range(len(份))]
                段 = True
                用 += 1
        if not 名:
            m = re.search(r"\b(?:(\d+) [a-z]+ )?([A-Z][a-z]+) and ([A-Z][a-z]+),?(?: [a-z ]+,)? (?:divided|shared|split) (?:the )?([a-z]+) in the ratio(?: of)? \d", s)
            if m:
                if m.group(1):
                    if int(m.group(1)) != 2:
                        return None
                    用 += 1
                名 = [m.group(2), m.group(3)]
                分物 = m.group(4)
    if not 名 or len(名) != len(份):
        return None
    名l = [x.lower() for x in 名]
    已知 = None          # (成員序 或 "總", 值)
    步 = [f"短句：{'、'.join(名)} 依序 ＝ {':'.join(str(x) for x in 份)}"]
    m = re.search(rf"(?i)\btotal (?:number|amount) of [a-z]+ (?:they|the [a-z]+) (?:have|has) is {N}\b", s)
    if m:
        已知 = ("總", _F(m.group(1)))
        用 += 1
    m2 = re.search(rf"(?i)\bgives ({_KX}) of (?:his|her|their) {N} ([a-z]+) to (?:his|her|their) (?:\d+ )?[a-z]+ ([A-Z][a-z]+) and ([A-Z][a-z]+)\b", s)
    if 已知 is None and m2 and _K(m2.group(1)) is not None and [m2.group(4), m2.group(5)] == 名:
        已知 = ("總", _K(m2.group(1)) * _F(m2.group(2)))
        用 += _K數(m2.group(1)) + 1 + (1 if re.search(r"(?i)\b(?:his|her|their) \d+ [a-z]+ [A-Z]", s[m2.start():m2.end()]) else 0)
        步.append(f"短句：分的總量＝{m2.group(1)}×{m2.group(2)}＝{已知[1]}")
    if 已知 is None:
        m = re.search(rf"\b([A-Z][a-z]+) (?:got|gets|received|receives) \$?{N}(?! [a-z]+ [a-z]+)", s)
        if m and m.group(1) in 名:
            已知 = (名.index(m.group(1)), _F(m.group(2)))
            用 += 1
    if 已知 is None:
        m = re.search(rf"(?i)\b(?:had|has|have|bought|got) {N} ([a-z]+(?: [a-z]+)?)\b", s)
        if m:
            w = m.group(2).lower()
            hit = [i for i, x in enumerate(名l) if x == w or (len(x.split()) > 1 and x.split()[0] == w.split()[0] and _同(x.split()[-1], w.split()[-1]))]
            if len(hit) == 1:
                已知 = (hit[0], _F(m.group(1)))
                用 += 1
    if 已知 is None and 開("比例分配補"):
        # A1 第四十一任【新增】總量句（舊路徑到這裡就不答）：total number of X (in the Y) is N（X 不是成員）／
        #   A N U X was cut into …（段）／The number of X (in …) was N（X＝被分的東西）
        m = re.search(rf"(?i)\btotal (?:number|amount) of ([a-z]+)(?: in the [a-z]+)? is {N}\b", s)
        if m and m.group(1).lower() not in 名l and not 段:
            已知 = ("總", _F(m.group(2)))
            用 += 1
        m = re.search(rf"(?i)\b(?:an?|the) {N} ([a-z]+) ([a-z]+) (?:was|is) (?:cut|divided|split) into\b", s)
        if 已知 is None and m and 段:
            已知 = ("總", _F(m.group(1)))
            分物 = m.group(2)        # 單位（meters）
            用 += 1
        m = re.search(rf"(?i)\bnumber of ([a-z]+)(?: in (?:a|an|the) [a-z ]+?)? (?:was|is) {N}\b", s)
        if 已知 is None and m and 分物 and not 段 and _同(m.group(1), 分物):
            已知 = ("總", _F(m.group(2)))
            用 += 1
    if 已知 is None and 頭54:
        # A1 第五十四任【新增】總量句換說法：there are N X in total／there are a total of N X（X＝中心詞）
        m = re.search(rf"(?i)\bthere (?:are|were) (?:a total of )?{N} ([a-z]+)(?: in total| altogether| in all)?\b", s)
        if m and _單數(m.group(2).lower()) == 頭54 and (re.search(r"(?i)\b(?:in total|altogether|in all|a total of)\b", m.group(0))):
            已知 = ("總", _F(m.group(1)))
            用 += 1
    if 已知 is None:
        return None
    每份 = 已知[1] / (sum(份) if 已知[0] == "總" else 份[已知[0]])
    值 = [每份 * x for x in 份]
    步.append(f"等式：每份＝{已知[1]}÷{sum(份) if 已知[0] == '總' else 份[已知[0]]}＝{每份}；" + "、".join(f"{a}＝{v}" for a, v in zip(名, 值)))
    問 = re.sub(r"(?i)^.*,\s*(?=how\b)", "", _句(s)[-1])
    if 頭54:
        # A1 第五十四任【新增】問句：how many A X are (there) in/on the Y (if …)?／成員被拿走一部分後 how many A X are left?
        #   取走句：(and) the A X are donated/given away/sold K of their quantity ／ K of the A X are/were donated/given away/sold/removed
        頭R = rf"{re.escape(頭54)}s?"
        名l54 = [x.lower() for x in 名]
        md1 = re.search(rf"(?i)\b(?:the )?([a-z][a-z-]*) {頭R} (?:are|were) (?:donated|given away|sold|removed|taken away) ({_KX}) of (?:their|its) (?:quantity|number|total|amount)\b", s)
        md2 = re.search(rf"(?i)\b({_KX}) of the ([a-z][a-z-]*) {頭R} (?:are|were) (?:donated|given away|sold|removed|taken away)\b", s)
        md = md1 or md2
        mq = re.fullmatch(rf"(?i)how many ([a-z][a-z-]*) {頭R} (?:are|were) (?:there )?(?:in|on) the [a-z]+(?: if .*)?\?", 問)
        mq2 = re.fullmatch(rf"(?i)how many ([a-z][a-z-]*) {頭R} (?:are|were) (?:left|remaining|still there)\?", 問)
        if md:
            成, kx = (md1.group(1), md1.group(2)) if md1 else (md2.group(2), md2.group(1))
            k = _K(kx)
            if mq2 and k is not None and 0 < k < 1 and 成.lower() == mq2.group(1).lower() and 成.lower() in 名l54:
                v = 值[名l54.index(成.lower())] * (1 - k)
                用 += _K數(kx)
                if 用 == len(_數(s)) and v.denominator == 1 and v >= 0:
                    return _ok(v, 步 + [f"短句：{成} 拿走 {kx} → 剩 {值[名l54.index(成.lower())]}×(1−{k})", f"所求：{v}"])
            return None
        if mq and mq.group(1).lower() in 名l54:
            v = 值[名l54.index(mq.group(1).lower())]
            if 用 == len(_數(s)) and v.denominator == 1 and v >= 0:
                return _ok(v, 步 + ["所求：照問句（成員）", f"所求：{v}"])
            return None
    後 = re.search(rf"(?i)\band ([A-Z][a-z]+) spends ({_KX}) of what (?:she|he) has(?: on [a-z ]+)?, how many will (?:she|he) remain with\?$", s)
    if 後 and 後.group(1) in 名 and _K(後.group(2)) is not None and _K(後.group(2)) < 1:
        i = 名.index(後.group(1))
        v = 值[i] * (1 - _K(後.group(2)))
        用 += _K數(後.group(2))
        步.append(f"短句：{名[i]} 用掉 {後.group(2)} → 剩 {v}")
    else:
        m = re.fullmatch(r"(?i)how (?:many [a-z]+|much(?: money)?) (?:does|did|will) ([A-Z][a-z]+) (?:get|receive|have)\?", 問) or \
            re.fullmatch(r"(?i)how many ([a-z]+ [a-z]+) did (?:she|he|they) have\?", 問)
        補 = None
        if not m and 開("比例分配補"):
            # A1 第四十一任【新增】問句（舊路徑到這裡就不答）
            m1 = re.fullmatch(r"(?i)how many ([a-z]+) are (?:there )?in the [a-z]+(?: if .*)?\?", 問)
            m2 = re.fullmatch(r"(?i)how long is the (shorter|longer|shortest|longest) (?:part|piece)\?", 問)
            m3 = re.fullmatch(r"(?i)how many more ([a-z]+) did ([A-Z][a-z]+) (?:get|receive|have) than ([A-Z][a-z]+)\?", 問)
            if m1 and m1.group(1).lower() in 名l and not 段:
                補 = 值[名l.index(m1.group(1).lower())]
            elif m2 and 段:
                補 = min(值) if m2.group(1).lower() in ("shorter", "shortest") else max(值)
                if 值.count(補) != 1:
                    return None
            elif m3 and 分物 and _同(m3.group(1), 分物) and m3.group(2) in 名 and m3.group(3) in 名 and m3.group(2) != m3.group(3):
                補 = 值[名.index(m3.group(2))] - 值[名.index(m3.group(3))]
            if 補 is not None:
                步.append("所求：照問句（成員／較短段／差）")
        if not m and 補 is None:
            return None
        if 補 is not None:
            v = 補
        else:
            w = m.group(1).lower()
            if w not in 名l:
                return None
            v = 值[名l.index(w)]
    if 用 != len(_數(s)) or v.denominator != 1 or v < 0:
        return None
    return _ok(v, 步 + [f"所求：{v}"])


# ───────────────────── 量綱乘積 ─────────────────────
_單位別 = {"dollar": "$", "dollars": "$", "hr": "hour", "hrs": "hour", "min": "minute", "mins": "minute"}


def _u(w):
    w = w.lower()
    w = _單位別.get(w, w)
    return _單數(w) if w != "$" else "$"


def 量綱乘積(q):
    """每個量帶單位：N X a/per/each Y → X/Y；$N per Y → $/Y；for N Y／N Y → Y。全部相乘，單位要剛好消成問句要的單位（量綱檢查）。
    （train-629：5 periods a day × 24 days a month × $5 per period × 6 months → $）"""
    if not 開("量綱乘積"):
        return None
    s = 正規(q)
    s = re.sub(r"(?i)\bif (?=[a-z]+ has been)", "", s)
    因, 用 = [], 0
    for m in re.finditer(rf"(?i)\b(?:\$)?{N} ([a-z]+) (?:a|an|per|each|every) ([a-z]+)\b|\$({N[1:-1]}) (?:per|a|an|each) ([a-z]+)\b", s):
        if m.group(1):
            因.append((_F(m.group(1)), {_u(m.group(2)): 1, _u(m.group(3)): -1}, m.group(0)))
        else:
            因.append((_F(m.group(4)), {"$": 1, _u(m.group(5)): -1}, m.group(0)))
        用 += 1
    for m in re.finditer(rf"(?i)\b(?:working|worked|works|work|for) (?:for )?{N} ([a-z]+)\b(?! (?:a|an|per|each|every)\b)", s):
        因.append((_F(m.group(1)), {_u(m.group(2)): 1}, m.group(0)))
        用 += 1
    if len(因) < 3 or 用 != len(_數(s)):
        return None
    問 = re.sub(r"(?i)^.*?,?\s*(?=how\b)", "", _句(s)[-1]) if re.search(r"(?i)\bhow\b", _句(s)[-1]) else ""
    q2 = " ".join(_句(s)[-2:]) if not 問 else 問
    if re.search(r"(?i)\bhow much (?:money )?(?:has|have|did|does|will) (?:he|she|they|[A-Z][a-z]+) (?:earned|earn|make|made|get|got)\b", q2) or \
            re.search(r"(?i)\bhow much has (?:he|she|they) earned\b", s):
        目 = {"$": 1}
    else:
        return None
    dim, v = {}, Fraction(1)
    for x, d, _ in 因:
        v *= x
        for k, e in d.items():
            dim[k] = dim.get(k, 0) + e
    dim = {k: e for k, e in dim.items() if e}
    if dim != 目:
        return None
    return _ok(v, ["短句：" + "；".join(f"{t}（{'·'.join(f'{k}^{e}' for k, e in d.items())}）" for _, d, t in 因), "等式：全部相乘，單位消成 $", f"所求：{v}"])


# ───────────────────── 分段率 ─────────────────────
def 分段率(q):
    """For the first T1 U, S Vs $R per U. The remaining T2 U, S Vs P% more per U. → T1·R＋T2·R(1＋P)。"""
    if not 開("分段率"):
        return None
    s = 正規(q)
    m1 = re.search(rf"(?i)\bfor the first {N} ([a-z]+), (?:he|she|they|[A-Z][a-z]+) [a-z]+ \${N} per ([a-z]+)\.", s)
    m2 = re.search(rf"(?i)\b(?:for )?the (?:remaining|next|last) {N} ([a-z]+), (?:he|she|they|[A-Z][a-z]+) [a-z]+ {N}(?:%| percent) (more|less) per ([a-z]+)\.", s)
    if not m1 or not m2 or not (_u(m1.group(2)) == _u(m1.group(4)) == _u(m2.group(2)) == _u(m2.group(5))):
        return None
    if not re.search(r"(?i)\bhow much (?:total )?money does (?:he|she|they) make\b|\bhow much (?:money )?does (?:he|she|they) make in total\b", _句(s)[-1]):
        return None
    if len(_數(s)) != 4:
        return None
    r1 = _F(m1.group(3))
    p = _F(m2.group(3)) / 100
    r2 = r1 * (1 + p if m2.group(4).lower() == "more" else 1 - p)
    v = _F(m1.group(1)) * r1 + _F(m2.group(1)) * r2
    return _ok(v, [f"短句：段1 {m1.group(1)} {m1.group(2)} × {r1}", f"短句：段2 {m2.group(1)} {m2.group(2)} × {r1}×(1{'+' if m2.group(4).lower() == 'more' else '−'}{p})＝{r2}", f"所求：Σ＝{v}"])


# ───────────────────── 帳後率 ─────────────────────
def 帳後率(q):
    """時序帳（A1三十六）先算出帳尾的件數，再乘「It takes S T U to V 1 X」的每件時長。問 how many U will it take S to V (her) X collection。"""
    if not 開("帳後率"):
        return None
    s = 正規(q)
    句 = _句(s)
    率 = [i for i, x in enumerate(句) if re.fullmatch(rf"(?i)it takes (?:her|him|them) {N} ([a-z]+) to [a-z]+(?: to)? (?:1|a|an) ([a-z]+)\.", x)]
    if len(率) != 1 or 率[0] != len(句) - 2:
        return None
    m = re.fullmatch(rf"(?i)it takes (?:her|him|them) {N} ([a-z]+) to [a-z]+(?: to)? (?:1|a|an) ([a-z]+)\.", 句[率[0]])
    T, U, X = _F(m.group(1)), m.group(2), m.group(3)
    mq = re.fullmatch(r"(?i)how many ([a-z]+) will it take (?:her|him|them) to [a-z]+(?: to)? (?:her|his|their|the|all (?:her|his|their)) ([a-z]+)(?: collection)?\?", 句[-1])
    if not mq or not _同(mq.group(1), U) or not (_同(mq.group(2), X) or mq.group(2).lower() == X.lower()):
        return None
    pr = {"her": "she", "him": "he", "them": "they"}[re.search(r"(?i)takes (her|him|them)", 句[率[0]]).group(1).lower()]
    q2 = " ".join(句[:率[0]]) + f" How many {X}s does {pr} have left?"
    r = A36.時序帳(q2)
    if r is None or r["status"] != "ok":
        return None
    n = Fraction(r["value"])
    v = n * T
    return _ok(v, [x for x in r["過程"] if not x.startswith("答")] + [f"短句：每 1 {X} 花 {T} {U}", f"所求：{n}×{T}＝{v}"])


# ───────────────────── 屬性關係網 ─────────────────────
_K2 = rf"(?:{_KX}|\d+/\d+ times)"


def _k2(w):
    return _K(re.sub(r"(?i)(\d+/\d+) times$", r"\1", w))


def 屬性關係網(q):
    """關係網（A1三十七）的二維版：變數＝(人, 屬性)，屬性＝形容詞＋同一個名詞（red marbles／blue hats）。
    句型：S V N A X (and M B X)；S V K as many A X as T；S V K the number of A X (collected by T｜T V)；S V N more A X than T；
    , who → 主詞換成前一個人；and 省略主詞＝沿用。代名詞 she/he＝前文最近、不是本句主詞的人；省略比較對象＝本句上一個對象。
    問：total number of A X collected by the friends together（Σ 人）；combine all … share them equally … each gets（Σ÷人數）。"""
    if not 開("屬性關係網"):
        return None
    s = 正規(q)
    sp = _sp()
    句 = _句(s)
    問 = 句[-1]
    事 = 句[:-1]
    mc = re.fullmatch(r"(?i)if (.+?), ((?:what|how|calculate|find)\b.+)", 問)
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    var, eqs = {}, []
    人序 = []
    物 = [None]
    用 = 0

    def v(p, a):
        if p not in 人序:
            人序.append(p)
        if (p, a) not in var:
            var[(p, a)] = sp.Symbol(f"{p}_{a}")
        return var[(p, a)]

    def 物同(x):
        x = _單數(x.lower())
        if 物[0] is None:
            物[0] = x
        return 物[0] == x
    合分 = [False]
    人數 = [None]
    上對 = [None]
    for st in 事:
        上對[0] = None
        st = st.rstrip(".")
        st = re.sub(r"(?i)^from [A-Z][a-z]+ to [A-Z][a-z]+,\s*", "", st)
        st = re.sub(r"^(?:Her|His|Their) (?:friend|sister|brother|cousin) (?=[A-Z])", "", st)
        mm = re.fullmatch(rf"([A-Z][a-z]+) and (?:her|his|their) {N} friends came up with [a-z ,]+", st)
        if mm:
            人數[0] = 1 + int(_F(mm.group(2)))
            用 += 1
            continue
        if re.fullmatch(r"(?i)they combine all the [a-z]+ together and share them equally between themselves", st):
            合分[0] = True
            continue
        # , who → 新主詞
        段 = []
        for i, p in enumerate(re.split(r", who ", st)):
            if i == 0:
                段.append((None, p))
            else:
                prev = re.findall(r"\b([A-Z][a-z]+)\b", 段[-1][1])
                if not prev:
                    return None
                段.append((prev[-1], p))
        for 主, p in 段:
            for j, 子 in enumerate(re.split(r" and (?=(?:twice|half|thrice|triple|double|\d|[A-Z][a-z]+ [a-z]+ \d))", p)):
                子 = 子.strip()
                ms = re.match(r"([A-Z][a-z]+) (?=[a-z]+ )", 子)
                if ms and ms.group(1) not in ("If", "From"):
                    主 = ms.group(1)
                    子 = 子[ms.end():]
                if 主 is None:
                    return None
                子 = re.sub(r"^(?:collected|collects|has|have|had|owns|got) ", "", 子)
                m = re.fullmatch(rf"{N} ([a-z]+) ([a-z]+)", 子)
                if m and 物同(m.group(3)):
                    eqs.append(sp.Eq(v(主, m.group(2)), _R(_F(m.group(1)))))
                    用 += 1
                    continue
                m = re.fullmatch(rf"({_K2}) (?:as many ([a-z]+) ([a-z]+) as ([A-Za-z]+)(?: has| does| did| collected)?|the number of ([a-z]+) ([a-z]+)(?: collected by ([A-Z][a-z]+)| ([A-Z][a-z]+) [a-z]+)?)", 子)
                if m and _k2(m.group(1)) is not None:
                    a, x = (m.group(2), m.group(3)) if m.group(2) else (m.group(5), m.group(6))
                    t = m.group(4) or m.group(7) or m.group(8)
                    if t and t.lower() in ("she", "he"):
                        t = next((pp for pp in reversed(人序) if pp != 主), None)
                    if t is None:
                        t = 上對[0] if 上對[0] else next((pp for pp in reversed(人序) if pp != 主), None)
                    if t is None or not 物同(x):
                        return None
                    上對[0] = t
                    eqs.append(sp.Eq(v(主, a), _R(_k2(m.group(1))) * v(t, a)))
                    用 += len(_數(m.group(1)))
                    continue
                m = re.fullmatch(rf"{N} (more|fewer|less) ([a-z]+) ([a-z]+) than ([A-Z][a-z]+)", 子)
                if m and 物同(m.group(4)):
                    sg = 1 if m.group(2) == "more" else -1
                    eqs.append(sp.Eq(v(主, m.group(3)), v(m.group(5), m.group(3)) + sg * _R(_F(m.group(1)))))
                    用 += 1
                    continue
                return None
    if not eqs:
        return None
    m = re.fullmatch(r"(?i)what's the total number of ([a-z]+) ([a-z]+) collected by the friends together\?", 問)
    if m and 物同(m.group(2)):
        if 人數[0] is not None and 人數[0] != len(人序):
            return None
        目 = sum(v(p, m.group(1)) for p in list(人序))
    elif 合分[0] and re.fullmatch(r"(?i)calculate the number of ([a-z]+) each gets\.?", 問) and 物同(re.fullmatch(r"(?i)calculate the number of ([a-z]+) each gets\.?", 問).group(1)):
        目 = sum(var.values()) / len(人序)
    else:
        return None
    if 用 != len(_數(s)):
        return None
    r = _解一(eqs, 目, list(var.values()))
    if r is None or r <= 0 or r.denominator != 1:
        return None
    return _ok(r, ["短句：變數＝(人, 屬性)", "等式：" + "；".join(str(e) for e in eqs), f"所求：{目}"])


# ───────────────────── 價量對位 ─────────────────────
def 價量對位(q):
    """價目句（A X, which costs $p／a Y for $p／Z for $p per bottle）＋ 賣出句（sell n1 bottles of X, n2 bottles of Y, and n3 …）
    → 依品名對位 Σ n·p；問 how much did the shop/store earn/make。品名要一對一。"""
    if not 開("價量對位"):
        return None
    s = 正規(q)
    句 = _句(s)
    if not re.fullmatch(r"(?i)how much (?:money )?did the (?:shop|store) (?:earn|make)(?: in total)?\?", 句[-1]):
        return None
    價句 = [x for x in 句 if re.search(r"\$\d", x)]
    if len(價句) != 1:
        return None
    價 = {}
    for m in re.finditer(rf"(?i)\b(?:an? )?([a-z]+),? (?:which costs|for|that costs|costs) \${N}(?: per [a-z]+| each)?", 價句[0]):
        價[_單數(m.group(1).lower())] = _F(m.group(2))
    mm = re.search(rf"(?i)\bsell {N} (?:bottles of |cans of |boxes of )?([a-z]+)((?:, {N} (?:bottles of |cans of |boxes of )?[a-z]+)*),? and {N} (?:bottles of |cans of |boxes of )?([a-z]+)\b", s)
    if len(價) < 2 or not mm:
        return None
    量 = re.findall(rf"(?i)\b{N} (?:bottles of |cans of |boxes of )?([a-z]+)", mm.group(0))
    量 = {_單數(x.lower()): _F(n) for n, x in 量}
    種 = re.search(rf"(?i)\bthere are {N} kinds of\b", s)
    if 種 and _F(種.group(1)) != len(價):
        return None
    if set(量) != set(價) or len(_數(s)) != len(價) + len(量) + (1 if 種 else 0):
        return None
    v = sum(量[k] * 價[k] for k in 價)
    return _ok(v, ["短句：" + "；".join(f"{k} {量[k]}×{價[k]}" for k in 價), f"所求：Σ＝{v}"])


# ───────────────────── 分項合計換單位 ─────────────────────
def 分項合計換單位(q):
    """S spends N1 U studying A, N2 U in B, and N3 U in C ＋ How many U2 does S spend … → Σ 換成 U2（U2→U 查 知識庫 換算）。"""
    if not 開("分項合計換單位"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\bspends {N} (minutes|hours|seconds) [a-z]+ [A-Za-z]+((?:, {N} \2 (?:in|on) [A-Za-z]+)*),? and {N} \2 (?:in|on) [A-Za-z]+\.", s)
    mq = re.fullmatch(r"(?i)how many (hours|minutes|seconds) does (?:he|she|[A-Z][a-z]+) spend [a-z]+ the (?:\d+ )?subjects\?", _句(s)[-1])
    if not m or not mq:
        return None
    值 = [_F(x) for x in re.findall(rf"\b{N} {m.group(2)}\b", m.group(0))]
    n = re.search(r"the (\d+) subjects", mq.group(0))
    if n and int(n.group(1)) != len(值):
        return None
    if len(_數(s)) != len(值) + (1 if n else 0):
        return None
    U, U2 = _單數(m.group(2).lower()), _單數(mq.group(1).lower())
    if U == U2:
        k = Fraction(1)
    else:
        k = _換算(U2, U)
        if k is None:
            return None
    v = sum(值) / k
    return _ok(v, [f"短句：Σ＝{'＋'.join(str(x) for x in 值)}＝{sum(值)} {U}", f"短句：1 {U2}＝{k} {U}（知識庫 換算）", f"所求：{v}"])


# ───────────────────── 日段合計 ─────────────────────
def _換算(詞, 單位):
    """知識庫\\換算.json：詞（week）→ 換成 單位（day）的值；查不到 None。"""
    import json
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "知識庫", "換算.json")
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:
        return None
    for row in d.get("換算", []) if isinstance(d, dict) else d:
        if isinstance(row, dict) and 詞 in row.get("詞", []) and row.get("換算", {}).get("單位") == 單位:
            try:
                return Fraction(str(row["換算"]["值"]))
            except Exception:
                return None
    return None


def 日段合計(q):
    """S Vs twice a day, once in the morning and once in the evening ＋ In the morning she Vs a X and in the evening she Vs b X
    ＋ for a week（週→天 查 知識庫 換算）→ (a＋b)×天數。"""
    if not 開("日段合計"):
        return None
    s = 正規(q)
    m0 = re.search(r"(?i)\b[a-z]+ (?:twice|2 times) a day, once in the (morning|afternoon|evening) and once in the (morning|afternoon|evening)\b", s)
    m1 = re.search(rf"(?i)\bin the (morning|afternoon|evening),? (?:she|he|they) [a-z]+ {N} ([a-z]+) and in the (morning|afternoon|evening),? (?:she|he|they) [a-z]+ {N} ([a-z]+)\b", s)
    mq = re.search(r"(?i)\bfor (?:a|one|1) (week|day)\b.*?, how many ([a-z]+) will (?:she|he|they) [a-z]+\?$", s)
    if not (m0 and m1 and mq) or {m0.group(1), m0.group(2)} != {m1.group(1), m1.group(4)} or not (_同(m1.group(3), m1.group(6)) and _同(m1.group(3), mq.group(2))):
        return None
    用 = 2 + (1 if re.search(r"\bfor 1 ", mq.group(0)) else 0) + (1 if re.search(r"\b2 times\b", m0.group(0)) else 0)
    if 用 != len(_數(s)):
        return None
    天 = Fraction(1) if mq.group(1).lower() == "day" else _換算("week", "day")
    if 天 is None:
        return None
    日 = _F(m1.group(2)) + _F(m1.group(5))
    return _ok(日 * 天, [f"短句：一天＝{m1.group(2)}＋{m1.group(5)}＝{日}", f"短句：{mq.group(1)}＝{天} 天（知識庫 換算）", f"所求：{日}×{天}"])


# ───────────────────── 總額反推單價 ─────────────────────
def 總額反推單價(q):
    """bought A for $a and n Y that cost the same amount of money ＋ spent a total of $T ＋ pay for each Y → (T−a)÷n。"""
    if not 開("總額反推單價"):
        return None
    s = 正規(q)
    m = re.search(rf"(?i)\bbought [a-z ]+? for \${N} and {N} ([a-z]+) that cost the same(?: amount of money| price)?\b", s)
    mt = re.search(rf"(?i)\b(?:she|he|they) spent a total of \${N}\b", s)
    mq = re.search(r"(?i)how much did (?:she|he|they|[A-Z][a-z]+) pay for each of the ([a-z]+)\?$", s)
    if not (m and mt and mq) or not _同(m.group(3), mq.group(1)) or len(_數(s)) != 3:
        return None
    v = (_F(mt.group(1)) - _F(m.group(1))) / _F(m.group(2))
    if v <= 0:
        return None
    return _ok(v, [f"等式：{m.group(1)}＋{m.group(2)}·y＝{mt.group(1)}", f"所求：y＝{v}"])


族們 = (("價量對位", 價量對位), ("分項合計換單位", 分項合計換單位), ("日段合計", 日段合計), ("總額反推單價", 總額反推單價), ("最小成本組合", 最小成本組合), ("比例分配", 比例分配), ("量綱乘積", 量綱乘積), ("分段率", 分段率), ("帳後率", 帳後率),
       ("屬性關係網", 屬性關係網))


def 試(q):
    if "--不要A1三十八樣板" in sys.argv:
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
