"""語法模組核心：拒答例外、策略載入（一條策略一個檔）、正反例執行。

Claude 子代理（語法模組化）2026-11-25 建。設計見同資料夾 設計.md。
只用標準函式庫；策略檔不 import 任何東西，需要的資料由呼叫端放進 ctx 傳入。
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent


# 拒答三種狀態（Pro 11-25 MathWorld 比較實驗：原版全回「未知」，分不出來）
INSUFFICIENT = "insufficient"    # 資料不足：條件不夠決定答案（缺定義、缺初值、欠定）
INCONSISTENT = "inconsistent"    # 條件矛盾：題目給的條件互相衝突（同一盒子兩種容量、s×0=5）
UNSUPPORTED = "unsupported"      # 超出本模組能力：數學上可能有解，但目前策略／後端沒做（聯立方程、跨維度）
STATUSES = (INSUFFICIENT, INCONSISTENT, UNSUPPORTED)


class Refusal(ValueError):
    """模組拒答：reason 是固定的機器碼（英文短句層看得懂），status 是三種狀態之一，detail 給人看。"""

    def __init__(self, reason: str, detail: str = "", status: str = UNSUPPORTED):
        assert status in STATUSES, status
        super().__init__(f"[{status}] {reason}: {detail}" if detail else f"[{status}] {reason}")
        self.reason = reason
        self.detail = detail
        self.status = status

    def as_dict(self):
        return {"status": self.status, "reason": self.reason, "detail": self.detail}


def need(cond, reason, detail="", status=UNSUPPORTED):
    if not cond:
        raise Refusal(reason, detail, status)


_CACHE: dict[str, list] = {}


def load_strategies(folder: Path) -> list:
    """載入資料夾內每個 *.py 策略檔，依 PRIORITY（小的先）排序。

    每個策略檔至少要有 NAME（字串）、PRIORITY（整數）；其餘函式依模組種類而定。
    檔名以 _ 開頭的不載入（草稿／停用）。
    """
    key = str(folder)
    if key in _CACHE:
        return _CACHE[key]
    found = []
    for path in sorted(folder.glob("*.py")):
        if path.name.startswith("_"):
            continue
        spec = importlib.util.spec_from_file_location(f"語法模組策略_{folder.name}_{path.stem}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for attr in ("NAME", "PRIORITY"):
            if not hasattr(mod, attr):
                raise TypeError(f"策略檔 {path} 缺 {attr}")
        mod.PATH = path
        found.append(mod)
    names = [m.NAME for m in found]
    if len(names) != len(set(names)):
        raise TypeError(f"{folder} 有重名策略：{names}")
    found.sort(key=lambda m: (m.PRIORITY, m.NAME))
    _CACHE[key] = found
    return found


def run_examples(cases, call):
    """cases：[{"名": , "輸入": {...}, "預期": 值 或 {"拒答": 原因碼}}]；call(**輸入) → 值。

    回傳 (通過數, 失敗清單)。拒答例只看原因碼，不看 detail。
    """
    ok, bad = 0, []
    for case in cases:
        want = case["預期"]
        try:
            got = call(**case["輸入"])
        except Refusal as exc:
            got = {"拒答": exc.reason}
            if isinstance(want, dict) and "狀態" in want:
                got["狀態"] = exc.status
        if got == want:
            ok += 1
        else:
            bad.append({"名": case.get("名"), "預期": want, "得到": got})
    return ok, bad
