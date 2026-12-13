# -*- coding: utf-8 -*-
import json
import os
from fractions import Fraction
from pathlib import Path
_檔 = Path(__file__).resolve().parent.parent / '知識庫' / 'WordNet查詢快照.json'
_快 = None
_記 = os.environ.get('詞網快照記錄') or os.environ.get('WN_SNAP_LOG')

def _編(v):
    if isinstance(v, (set, frozenset)):
        return {'集': sorted((_編(x) for x in v))}
    if isinstance(v, tuple):
        return {'組': [_編(x) for x in v]}
    if isinstance(v, list):
        return [_編(x) for x in v]
    if isinstance(v, Fraction):
        return {'分': str(v)}
    return v

def _解(v):
    if isinstance(v, dict):
        if '集' in v:
            return {_解(x) for x in v['集']}
        if '組' in v:
            return tuple((_解(x) for x in v['組']))
        if '分' in v:
            return Fraction(v['分'])
    if isinstance(v, list):
        return [_解(x) for x in v]
    return v

def _載():
    global _快
    if _快 is None:
        try:
            d = json.loads(_檔.read_text(encoding='utf-8'))
            _快 = d.get('查', {})
        except Exception:
            _快 = {}
    return _快

def 鍵(*a):
    return '\x1f'.join((str(x) for x in a))

def 查(類, k, 算):
    桶 = _載().get(類)
    if 桶 is not None and k in 桶:
        return _解(桶[k])
    v = 算()
    if _記:
        try:
            行 = json.dumps({'類': 類, '鍵': k, '值': _編(v)}, ensure_ascii=False)
            try:
                __import__('鎖追加_入口').追加(_記, 行)
            except ImportError:
                with open(_記, 'a', encoding='utf-8') as f:
                    f.write(行 + '\n')
        except OSError:
            pass
    return v

def 建(記錄們, 版本):
    try:
        d = json.loads(_檔.read_text(encoding='utf-8'))
    except Exception:
        d = {}
    if d.get('WordNet版本') not in (None, 版本):
        d = {}
    查表 = d.get('查', {})
    新 = 0
    for p in 記錄們:
        for line in open(p, encoding='utf-8'):
            r = json.loads(line)
            桶 = 查表.setdefault(r['類'], {})
            if r['鍵'] not in 桶:
                桶[r['鍵']] = r['值']
                新 += 1
    d = {'_說明': 'WordNet 純查詢的快照（分層\\詞網快照.py）；沒命中照樣現查 WordNet，結果相同只是快。', 'WordNet版本': 版本, '查': {k: dict(sorted(v.items())) for k, v in sorted(查表.items())}}
    tmp = _檔.with_suffix('.tmp')
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding='utf-8')
    os.replace(tmp, _檔)
    return (新, sum((len(v) for v in 查表.values())))
if __name__ == '__main__':
    import sys
    from nltk.corpus import wordnet as wn
    print(建(sys.argv[1:], wn.get_version()))
