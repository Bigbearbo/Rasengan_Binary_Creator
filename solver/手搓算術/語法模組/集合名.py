# -*- coding: utf-8 -*-
import json
import os
import re
_HERE = os.path.dirname(os.path.abspath(__file__))
_夾 = os.path.join(_HERE, '英文階梯', '概念表_分')
_快 = {}
_單 = '[A-Z][a-z]+'

def _表():
    try:
        fs = sorted((f for f in os.listdir(_夾) if f.startswith('字換集合_') and f.endswith('.jsonl')))
        鍵 = tuple(((f, os.stat(os.path.join(_夾, f)).st_mtime_ns) for f in fs))
    except OSError:
        return {}
    if _快.get('鍵') != 鍵:
        表 = {}
        for f in fs:
            for l in open(os.path.join(_夾, f), encoding='utf-8'):
                if l.strip():
                    d = json.loads(l)
                    表.setdefault(d['概念'], []).append((d.get('序', 10 ** 6), d['詞']))
        _快.update(鍵=鍵, 表={k: [w for _, w in sorted(v, key=lambda x: x[0])] for k, v in 表.items()})
    return _快['表']

def 集(名):
    return '|'.join(_表()[名])

def 多元():
    return os.environ.get('字換集合多元', '0') == '1'

def 式():
    if not 多元():
        return _單
    return f'{_單}(?:(?:, {_單})*,? and {_單})?'

def 成員(s):
    s = str(s)
    if ' and ' not in s:
        return [s]
    頭, 尾 = s.rsplit(' and ', 1)
    return [x.strip() for x in 頭.rstrip(',').split(',') if x.strip()] + [尾.strip()]

class 集合名(str):

    @property
    def 成員(self):
        return 成員(self)
