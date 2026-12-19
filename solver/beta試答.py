# -*- coding: utf-8 -*-
"""Beta 新概念（使用者 12-19 22:41／22:43：Space 多一個測試版，放 Neon 在做的新概念）。

正式版事實表拒答的題才進來：把 beta/Beta清單.json 列的模組（Neon 的主線插槽，能力卡同款接口
讀句函式 f(讀者, 句號, 句)／讀問函式 f(讀者, 問句)）暫時掛到主線讀句／讀問卡的最後面，再跑一次事實表；
跑完立刻拿掉，正式版的卡清單不受影響。模組出錯或逾時 → 回「Beta 模組出錯」，不影響正式結果。
"""
import importlib
import json
import os
import sys
import threading

BETA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "beta")
_鎖 = threading.Lock()
_載 = None


def 清單():
    p = os.path.join(BETA_DIR, "Beta清單.json")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return json.load(f).get("模組", [])


def _載入():
    """回 (句讀者們, 問讀者們, 載入失敗們)；只載一次。"""
    global _載
    if _載 is not None:
        return _載
    if BETA_DIR not in sys.path:
        sys.path.insert(0, BETA_DIR)
    句, 問, 壞 = [], [], []
    for m in 清單():
        名 = m.get("名") or m.get("檔")
        try:
            mod = importlib.import_module(os.path.splitext(m["檔"])[0])
            if m.get("讀句函式"):
                句.append(("Beta·" + 名, getattr(mod, m["讀句函式"])))
            if m.get("讀問函式"):
                問.append(("Beta·" + 名, getattr(mod, m["讀問函式"])))
        except Exception as e:      # noqa: BLE001
            壞.append(f"{名}: {type(e).__name__}")
    _載 = (句, 問, 壞)
    return _載


def 試答(q, 秒=20):
    """回 事實表答 同形的 dict，多「Beta」欄（用到哪個 Beta 模組）；出錯回 判=錯誤。"""
    import 每句出事實 as 每
    from 指揮前置 import 事實表答
    句, 問, 壞 = _載入()
    if not (句 or 問):
        return {"判": "拒", "因": "Beta 沒有可用模組" + (f"（載入失敗：{'；'.join(壞)}）" if 壞 else "")}
    out = {}
    用 = []

    def _包(名, f):          # 讀成（回 None）就記下是哪個 Beta 模組
        def g(*a):
            r = f(*a)
            if r is None and 名 not in 用:
                用.append(名)
            return r
        return (名, g)

    句 = [_包(n, f) for n, f in 句]
    問 = [_包(n, f) for n, f in 問]

    def _跑():
        try:
            out["r"] = 事實表答(q)
        except Exception as e:      # noqa: BLE001
            out["e"] = e

    with _鎖:      # 卡清單是模組全域：同一時間只准一題掛 Beta 卡
        原句, 原問 = list(每._句讀者們()), list(每._問讀者們())
        每._句讀者快, 每._問讀者快 = 原句 + 句, 原問 + 問
        try:
            t = threading.Thread(target=_跑, daemon=True)
            t.start()
            t.join(秒)
        finally:
            每._句讀者快, 每._問讀者快 = 原句, 原問
    if t.is_alive():
        return {"判": "錯誤", "因": f"Beta 模組出錯（逾時 {秒} 秒）"}
    if "e" in out:
        e = out["e"]
        return {"判": "錯誤", "因": f"Beta 模組出錯（{type(e).__name__}）"}
    r = dict(out["r"])
    r["Beta"] = 用
    return r
