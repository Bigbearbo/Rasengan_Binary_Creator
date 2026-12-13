# -*- coding: utf-8 -*-
import re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '讀題整合研究' / 'A方向', MOD / '分層', MOD / '正版卡' / '老實卡', HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 逐句量尺 as Q
import 共用前處理 as P
import 正規化卡 as NC
import 逐句多路 as M
_快 = {}

def 讀整題(整題):
    if 整題 not in _快:
        try:
            _快[整題] = {r['句號']: r for r in M.讀(整題, 路=('卡', '構式', 'W109')).get('逐句') or []}
        except Exception:
            _快[整題] = {}
    return _快[整題]

def 取讀(row):
    if not row or not row.get('路'):
        return []
    if row.get('判') == '衝突':
        return ['衝突()']
    m = re.match('用\\s*([^＋\\s]+)', row.get('判', ''))
    got = (row.get('路') or {}).get(m.group(1)) if m else None
    return [str(x) for x in got] if got else ['讀成沒有事實()']

def 讀句(全句, 句號, 新句們=None):
    if 新句們 is None:
        新句們 = [全句[句號 - 1]]
    句們 = list(全句[:句號 - 1]) + list(新句們) + list(全句[句號:])
    整題 = ' '.join(句們)
    重切 = P.sentences(整題)
    if 重切 != [re.sub('\\s+', ' ', 句.strip()) for 句 in 句們]:
        return (None, len(新句們))
    rows = 讀整題(整題)
    out = []
    for i in range(len(新句們)):
        out += 取讀(rows.get(句號 + i))
    return (out, len(新句們))

def 判(讀出, 卡行):
    return NC.判句(讀出, 卡行)
