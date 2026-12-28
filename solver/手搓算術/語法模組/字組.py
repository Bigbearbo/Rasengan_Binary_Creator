# -*- coding: utf-8 -*-
import json
import os
import re
import time
_HERE = os.path.dirname(os.path.abspath(__file__))
_快 = {}

def 表():
    if _快 and time.monotonic() < _快['下次看']:
        return _快['表']
    p = os.path.join(_HERE, '介面', '組塊表.json')
    k = os.path.getmtime(p)
    if _快.get('k') != k:
        _快.clear()
        _快['表'] = json.load(open(p, encoding='utf-8')).get('字組', {})
        _快['k'] = k
    _快['下次看'] = time.monotonic() + 1
    return _快['表']

def 字(組, *, 表快照=None):
    資料 = (表() if 表快照 is None else 表快照)[組]
    return list(資料.get('字') or 資料.get('對') or [])

def 對(組):
    return dict(表()[組]['對'])

def _首(w):
    return f'[{w[0].upper()}{w[0].lower()}]' + re.escape(w[1:]) if w[0].isalpha() and w[0].lower() != w[0].upper() and (w != 'I') else re.escape(w)
_詞夾 = os.path.join(os.path.dirname(os.path.dirname(_HERE)), '科目區', '程式語言', '詞')

def 卡(字):
    if '卡帳' not in _快:
        try:
            import importlib.util as u
            s = u.spec_from_file_location('字卡帳', os.path.join(_詞夾, '字卡帳.py'))
            m = u.module_from_spec(s)
            s.loader.exec_module(m)
            _快['卡帳'] = m
        except Exception:
            _快['卡帳'] = None
    m = _快['卡帳']
    return m.查(字) if m else None

def _互同(a, b):
    return b in ((卡(a) or {}).get('同義') or []) and a in ((卡(b) or {}).get('同義') or [])

def 同義擴(組):
    原們 = list(dict.fromkeys(((卡(w) or {}).get('原形') or w for w in 字(組))))
    out = {}
    for 原 in 原們:
        新 = [s for s in (卡(原) or {}).get('同義') or [] if s not in 原們 and _互同(原, s)]
        if 新:
            out[原] = 新
    return out

def 核對(組):
    卡們 = {w: 卡(w) or {} for w in 字(組)}
    原 = {w: c.get('原形') or w for w, c in 卡們.items()}
    out = {}
    for w, r in 原.items():
        同 = set(卡們[w].get('同義') or [])
        out[w] = (r, sorted({原[x] for x in 原 if 原[x] != r and (原[x] in 同 or r in set(卡們[x].get('同義') or []))}))
    return out

def 選(組, 首大寫=False):
    k = ('選', 組, 首大寫)
    if k not in _快:
        式 = 表()[組].get('式')
        if 式:
            _快[k] = '(?:' + '|'.join(式) + ')'
        else:
            ws = 字(組)
            _快[k] = '(?:' + '|'.join((_首(w) if 首大寫 else re.escape(w) for w in ws)) + ')' if ws else '(?!)'
    return _快[k]
