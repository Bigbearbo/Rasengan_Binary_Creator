# -*- coding: utf-8 -*-
r"""常識預設（共用模組；使用者 12-03 09:55「題目沒說，預設每題同分，這種預設也是常識的一部分，可能弄成一塊叫常識預設？每次呼叫」）。

資料全在 常識\常識預設.json（這裡只讀，不寫死值）。題目明說的一律優先，預設只補「沒說的」。
用法：
    from 常識 import 常識預設 as D
    D.套用(題目)              # 這題線索式命中的預設們 → [(鍵, 條目)]；每題都可以呼叫，用到的步驟標【常識預設：鍵】
    D.預設("滿分")            # → 條目 dict（值、說明）；沒有 → None
    D.關係("考試")            # → 關係 dict（考試詞、成員詞、對詞、錯詞、式…）
    D.屬性預設("dog", "腳數")  # → (值, 說明)：先問 常識\集合.屬性（沿類別繼承，鳥 2、昆蟲 6…），
                              #    集合 查不到統一值時才用這裡的類別預設（普通動物 4）；不是該類 → None
命令列：python -B -X utf8 常識\常識預設.py "<題目>"   印這題套得到的預設
"""
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

_檔 = Path(__file__).resolve().parent / "常識預設.json"
_快 = {}


def _資料():
    if "d" not in _快:
        try:
            _快["d"] = json.loads(_檔.read_text(encoding="utf-8"))
        except Exception:
            _快["d"] = {}
    return _快["d"]


def 預設(鍵):
    return _資料().get("預設", {}).get(鍵)


def 關係(名):
    return _資料().get("關係", {}).get(名)


def 詞常識(鍵):
    """A1 第三十四任：「類:英文詞」→ 條目 dict（值、說明），例 事件名:eat → meal、人數:parents → 2；沒有 → None。"""
    e = _資料().get("詞常識", {}).get(鍵)
    return e if isinstance(e, dict) else None


def 套用(題目):
    out = []
    for 鍵, e in _資料().get("預設", {}).items():
        式 = e.get("線索式")
        if 式 and re.search(式, 題目, flags=re.I):
            out.append((鍵, e))
    return out


def _集合():
    if "S" not in _快:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from 常識 import 集合 as S
        _快["S"] = S
    return _快["S"]


def 屬性預設(物, 名):
    """回 (值 Fraction, 說明) 或 None。集合有答（含繼承、例外）就用集合的；集合說『這一類沒有統一值』或缺，
    且物屬於預設表的類（animal），才用類別預設，說明標【常識預設】。"""
    S = _集合()
    r = S.屬性(物, 名)
    b = None
    if r.get("種") == "答" and re.search(r"屬於 \S+ person ", r.get("句", "")):
        # A1 第三十二任（外池 asdiv-nluds-0535：tiger 被 WordNet 次要義「兇猛的人」繼承成 person 2 腳）：
        # 經 person 繼承、但它也可能是動物（屬於 animal 是 或 疑）→ 這個繼承不可信，當作集合查不到
        e0 = _資料().get("屬性預設", {}).get(名)
        b = S.屬於(物, e0["類"]) if e0 else None
        if b and (b.get("值") == 1 or b.get("種") == "疑"):
            r = {"種": "缺"}
    if r.get("種") == "答" and r.get("值") is not None:
        return Fraction(r["值"]), r.get("句", "")
    e = _資料().get("屬性預設", {}).get(名)
    if not e:
        return None
    b = b or S.屬於(物, e["類"])
    if b.get("種") == "疑" and re.search(r"候選[^)]*動物", b.get("句", "")):
        b = dict(b, 種="答", 值=1)          # 人／動物 兩可：問腳數時照動物算，但標推測（下面一定帶【推測】）
    if b.get("種") == "答" and b.get("值") == 1:
        # A1 第三十二任：集合查不到（缺／這一類沒有統一值）才走到這裡 → 不硬套，標【推測：腳數預設】（呼叫端據此設 推測）
        return Fraction(e["值"]), f"【推測：{名}預設】【常識預設：{e['類']} 的{名} {e['值']}】{b.get('句', '')}"
    return None


if __name__ == "__main__":
    for q in sys.argv[1:]:
        for 鍵, e in 套用(q):
            print(鍵, e.get("值"), e.get("說明"))
