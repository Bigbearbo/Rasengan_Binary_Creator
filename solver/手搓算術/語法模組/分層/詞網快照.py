"""WordNet 查詢快照（12-01 Claude子代理-D 量測加速，#361）。

為什麼：每個量測程序第一次查 WordNet 要載入 NLTK 詞庫約 12 秒（60 題樣本 18 秒裡佔 12.5 秒）。
做法：只快取「純 WordNet」的查詢結果（同樣輸入 → 同樣輸出），存 知識庫\WordNet查詢快照.json。
  查(類, 鍵, 算)：快照有 → 直接回；沒有 → 呼叫 算()（這時才載 WordNet），結果照舊回傳。
  設環境變數 詞網快照記錄=<jsonl 路徑> 時，沒命中的查詢會追加一行 {類, 鍵, 值}；建快照.py 把它併進快照。
  沒設就只讀快照、不寫檔，行為和沒快照時一樣，只是快。
值的編碼：set → {"集": [...]}、tuple → {"組": [...]}、Fraction → {"分": "a/b"}，其餘照 JSON。
快照裡記 WordNet 版本；建快照時版本不同就整份重建。驗：python -B -X utf8 -m 分層.驗_詞網快照（每筆和現查比對）。
換電腦／升級 nltk 資料後先跑一次驗；不同就刪掉快照檔重建（刪掉只會變慢，不會錯）。
"""
import json
import os
from fractions import Fraction
from pathlib import Path

_檔 = Path(__file__).resolve().parent.parent / "知識庫" / "WordNet查詢快照.json"
_快 = None
_記 = os.environ.get("詞網快照記錄") or os.environ.get("WN_SNAP_LOG")     # bash 不收中文環境變數名 → 另給 ASCII 名


def _編(v):
    if isinstance(v, (set, frozenset)):
        return {"集": sorted(_編(x) for x in v)}
    if isinstance(v, tuple):
        return {"組": [_編(x) for x in v]}
    if isinstance(v, list):
        return [_編(x) for x in v]
    if isinstance(v, Fraction):
        return {"分": str(v)}
    return v


def _解(v):
    if isinstance(v, dict):
        if "集" in v:
            return {_解(x) for x in v["集"]}
        if "組" in v:
            return tuple(_解(x) for x in v["組"])
        if "分" in v:
            return Fraction(v["分"])
    if isinstance(v, list):
        return [_解(x) for x in v]
    return v


def _載():
    global _快
    if _快 is None:
        try:
            d = json.loads(_檔.read_text(encoding="utf-8"))
            _快 = d.get("查", {})
        except Exception:
            _快 = {}
    return _快


def 鍵(*a):
    return "\x1f".join(str(x) for x in a)


def 查(類, k, 算):
    桶 = _載().get(類)
    if 桶 is not None and k in 桶:
        return _解(桶[k])
    v = 算()
    if _記:
        try:
            with open(_記, "a", encoding="utf-8") as f:
                f.write(json.dumps({"類": 類, "鍵": k, "值": _編(v)}, ensure_ascii=False) + "\n")
        except OSError:
            pass
    return v


def 建(記錄們, 版本):
    """把記錄 jsonl 併進快照（舊快照保留）。回 (新增筆數, 總筆數)。"""
    try:
        d = json.loads(_檔.read_text(encoding="utf-8"))
    except Exception:
        d = {}
    if d.get("WordNet版本") not in (None, 版本):
        d = {}                                  # 版本變了 → 全部重建
    查表 = d.get("查", {}); 新 = 0
    for p in 記錄們:
        for line in open(p, encoding="utf-8"):
            r = json.loads(line)
            桶 = 查表.setdefault(r["類"], {})
            if r["鍵"] not in 桶:
                桶[r["鍵"]] = r["值"]; 新 += 1
    d = {"_說明": "WordNet 純查詢的快照（分層\\詞網快照.py）；沒命中照樣現查 WordNet，結果相同只是快。",
         "WordNet版本": 版本, "查": {k: dict(sorted(v.items())) for k, v in sorted(查表.items())}}
    tmp = _檔.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding="utf-8")
    os.replace(tmp, _檔)
    return 新, sum(len(v) for v in 查表.values())


if __name__ == "__main__":
    import sys
    from nltk.corpus import wordnet as wn
    print(建(sys.argv[1:], wn.get_version()))
