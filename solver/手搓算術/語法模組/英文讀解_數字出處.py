# -*- coding: utf-8 -*-
r"""數字出處守門（使用者規則線第十五任，12-05）。只看 (題, 答) 不解題。

使用者 12-05 03:18：「換數字有意義嗎？現在的解題方式感覺不會被數字影響，反而是沒讀到，讀錯數字」。
主 agent 裁定（判斷紀錄 12-05 03:2x）：
  ① 題目裡每個數都要說得出被讀成什麼角色（起始量、移出量、單價、運費、件數…），或明確標【未用】；
  ② 有一個數沒角色就不准照答（主答欄拒、改放通報欄）；
  ③ 只有句級證明跟所求無關才可以標【未用：干擾】照答；
  ④ 錢的增減（運費、折扣、稅、小費…）一律不能當干擾（A1 六十在 四十三 做的規則，推廣到全引擎）。
使用者 12-03 07:53「數字都要用到只通報不擋」：擋不擋看淨效益（錯 ≤ 救的 1/10），通報一律寫。

「角色」的證據＝答案過程（去掉照抄題文的段落）裡出現了這個數（含 % → ÷100、千分位、數字詞 seventeen → 17），
或通報／過程把它標成【未用…】【核對】。照抄題文＝跟題目連續 5 個詞相同的那一段，那段裡的數不算有角色（改寫重讀的回顯行）。
不算題中數：序數（1st、3rd）、時刻（3:30 的兩邊）、題目編號式的數（No. 5）。
"""
import re
from fractions import Fraction

_數 = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?:\s*/\s*(\d+))?(?![\w])")
_序數 = re.compile(r"^(?:st|nd|rd|th)\b", re.I)
_詞 = re.compile(r"[a-z]+|\d+(?:\.\d+)?", re.I)
_代號 = re.compile(r"(?<![A-Za-z])[a-z]{1,2}\d+(?=\()|(?<![A-Za-z])[nsqxyk]\d+\b")      # 帳本代號 n1(4)、s3、q6
_句序 = re.compile(r"第\s*\d+\s*(?:句|段|步|筆)")
_錢增減 = re.compile(r"\b(?:delivery|deliver(?:ed|y)? fee|shipping|ship(?:ped)?|fees?|discount(?:ed|s)?|off|tax(?:es)?|tips?|tipped|charges?|charged|"
                   r"surcharge|coupons?|rebates?|refunds?|service|handling|postage|deposit|commission|interest|penalt(?:y|ies)|fine[sd]?|extra)\b", re.I)
_錢 = re.compile(r"\$|\b(?:dollars?|cents?|bucks?|money|price|cost|costs|pay|pays|paid|spend|spends|spent|percent)\b|%", re.I)


def _值(m):
    a = m.group(1).replace(",", "")
    try:
        if m.group(3):
            return Fraction(int(a), int(m.group(3))) if int(m.group(3)) else None
        return Fraction(a + ("." + m.group(2) if m.group(2) else ""))
    except Exception:
        return None


def 題中數(q, 數字詞=None):
    """[(字面, 值, 所在句)]：題目裡的數（數字詞先轉成數字）。"""
    t = 數字詞(q) if 數字詞 else q
    句們 = re.split(r"(?<=[.!?])\s+", t)
    out = []
    for s in 句們:
        for m in _數.finditer(s):
            後 = s[m.end():m.end() + 3]
            前 = s[max(0, m.start() - 1):m.start()]
            if _序數.match(後) or 後.startswith(":") or 前 == ":":
                continue
            if re.search(r"\b(?:no\.|number|#)\s*$", s[max(0, m.start() - 8):m.start()], re.I):
                continue
            v = _值(m)
            if v is not None:
                out.append((m.group(0), v, s))
    return out


def _五元(q):
    w = [x.lower() for x in _詞.findall(q)]
    return {tuple(w[i:i + 5]) for i in range(len(w) - 4)}


def 過程數(q, 行們, 數字詞=None):
    """過程（去掉照抄題文的段落、帳本代號、句序）裡出現的數值集合。"""
    五 = _五元(q) | (_五元(數字詞(q)) if 數字詞 else set())
    值們 = set()
    for x in 行們:
        x = _句序.sub(" ", _代號.sub(" ", str(x)))
        # 照抄題文：連續 5 個詞跟題目相同 → 那幾個詞蓋掉
        詞位 = [(m.start(), m.end(), m.group(0).lower()) for m in _詞.finditer(x)]
        蓋 = [False] * len(詞位)
        for i in range(len(詞位) - 4):
            if tuple(w for _, _, w in 詞位[i:i + 5]) in 五:
                for j in range(i, i + 5):
                    蓋[j] = True
        if any(蓋):
            段, 前 = [], 0
            for (a, b, _), c in zip(詞位, 蓋):
                if c:
                    段.append(x[前:a])
                    前 = b
            段.append(x[前:])
            x = " ".join(段)
        for m in _數.finditer(x):
            v = _值(m)
            if v is not None:
                值們.add(v)
        for m in re.finditer(r"(?<![\w.])\.(\d+)", x):
            值們.add(Fraction("0." + m.group(1)))
    return 值們


def _有角色(v, 字面, 句, 值們):
    if v in 值們:
        return True
    if "%" in 句 or "percent" in 句.lower():
        if v / 100 in 值們 or 1 - v / 100 in 值們 or 1 + v / 100 in 值們:
            return True
    return False


def 缺(q, r, 數字詞=None):
    """→ (沒角色的數們, 錢增減當干擾的數們)。r 不是 ok 回 ([], [])。"""
    if r.get("status") != "ok":
        return [], []
    行們 = [str(x) for x in r.get("過程", ())] + [str(x) for x in (r.get("通報") or ())]
    行們 = [x for x in 行們 if "數字出處" not in x and not x.startswith("答：")]      # 自己寫的通報、答案行不算角色證據
    未用行 = [x for x in 行們 if "【未用" in x]
    用值 = 過程數(q, [x for x in 行們 if "【未用" not in x], 數字詞)
    未用值 = set()
    for x in 未用行:
        for m in _數.finditer(_代號.sub(" ", x)):
            v = _值(m)
            if v is not None:
                未用值.add(v)
    沒, 錢干, 看過 = [], [], set()
    for 字面, v, 句 in 題中數(q, 數字詞):
        if (v, 句) in 看過:
            continue
        看過.add((v, 句))
        if _有角色(v, 字面, 句, 用值):
            continue
        if not _有角色(v, 字面, 句, 未用值):
            沒.append(字面)
        elif _錢增減.search(句) and _錢.search(句):
            錢干.append(字面)          # ④ 錢的增減標成未用 → 不准當干擾
    return 沒, 錢干


def 守門(q, r, 開, 數字詞=None):
    """r ok 而有沒角色的數／錢增減當干擾：通報一律寫；開 → 主答欄拒（原答進通報欄）。"""
    if r.get("status") != "ok":
        return r
    try:
        沒, 錢干 = 缺(q, r, 數字詞)
    except Exception as e:      # noqa: BLE001 守門自己壞了不准擋答案
        return dict(r, 通報=[*(r.get("通報") or ()), f"【數字出處診斷失敗】{type(e).__name__}"])
    if not 沒 and not 錢干:
        return r
    因 = "；".join(x for x in (
        f"數 {'、'.join(沒)} 沒讀成任何角色（沒進帳、也沒標未用）" if 沒 else "",
        f"數 {'、'.join(錢干)} 是錢的增減（運費／折扣／稅／小費…），不能當干擾" if 錢干 else "") if x)
    報 = f"【通報：數字出處】{因}（原答 {r.get('value')}）"
    if not 開:
        return dict(r, 通報=[*(r.get("通報") or ()), 報])
    return {"status": "refuse", "路由": r.get("路由", "英文讀解"), "value": None, "推測": False, "拒因": "數字出處：" + 因,
            "過程": [*[x for x in r.get("過程", []) if not str(x).startswith("答：")], f"沒答：{因}（數字出處守門；原答 {r.get('value')}）"],
            "通報": [*(r.get("通報") or ()), 報], "通報答": r.get("value")}
