# -*- coding: utf-8 -*-
import json, re
from pathlib import Path
卡夾 = Path(__file__).resolve().parent
出檔 = 卡夾 / '事實補行_v1.jsonl'

def 保留(來):
    m = re.match('批次(\\d+)_', 來 or '')
    return bool(m) and (int(m.group(1)) == 2 or int(m.group(1)) >= 25)

def 組卡(原卡, 補行, 新ask):
    問 = [l for l in 原卡 if l.lstrip().startswith('ask(')]
    句 = 號 = ''
    if 問:
        m = re.search('(\\"[^\\"]*\\")', 問[-1])
        句 = m.group(1) if m else ''
        n = re.search('#\\s*\\d+\\s*$', 問[-1])
        號 = n.group(0) if n else ''
    out = [l for l in 原卡 if not l.lstrip().startswith(('ask(', '參考算法('))]
    out += list(補行)
    out.append((f'ask({新ask}). ' + 句 + (' ' + 號 if 號 else '')).rstrip())
    return out

def 載入(R=None, 來源=None):
    if not 出檔.exists() or R is None:
        return {}
    out = {}
    for l in 出檔.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        k = r['題號']
        if k not in R or 保留((來源 or {}).get(k)) or 保留(r.get('來源')):
            continue
        out[k] = 組卡(list(R[k]['卡']), r['補行'], r['新ask'])
    return out
