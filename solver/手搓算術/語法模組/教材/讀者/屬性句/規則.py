# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))

def 讀(讀者, 句號: int, 句: str):
    import 教材
    import 每句出事實 as M
    s = 句.strip()
    for 型, pat in (_表.get('句型') or {}).items():
        m = re.match(pat, s, re.I)
        if not m:
            continue
        數們 = [x for x in M._數們(s)]
        if len(數們) != 1:
            return '不歸：屬性句要恰好一個題給數'
        屬性 = {'型': 型, 'X': m['x'].lower(), 'Y': m['y'].lower(), 'N': 數們[0][2], '數': 數們[0], '句': s}
        f = 教材.模擬('常識復述')
        if f is None:
            return '不歸：模擬教材 常識復述 沒上線'
        return f(讀者, 句號, 句, 屬性)
    return '不歸'
