# -*- coding: utf-8 -*-
from .底層 import 概念, 式

def 組量(w, 容器, 物):
    if not hasattr(w, '每組表'):
        w.每組表 = {}
    k = (容器, 物)
    if k not in w.每組表:
        w.每組表[k] = w.未知數(f'每{容器}.{物}')
    return w.每組表[k]

@概念('每組')
def 每組(w, 容器, 物, 值):
    w.設(組量(w, 容器, 物), 值)

@概念('組成')
def 組成(w, 主體, 容器, 個數, 物, 每組值=None):
    if 每組值 is not None:
        每組(w, 容器, 物, 每組值)
    n = w.乘(個數, 組量(w, 容器, 物))
    w.帳本(主體, 物, n)
    return n

@概念('重複')
def 重複(w, 每次, *次數):
    r = 式.常(每次)
    for n in 次數:
        r = w.乘(r, n)
    return r
from .比例層 import 份, 其餘

@概念('產出')
def 產出(w, 主體, 物, 速率, 時間):
    n = w.乘(速率, 時間)
    w.帳本(主體, 物, n)
    return n

@概念('裝成')
def 裝成(w, 東西, 容器, 物):
    return w.除(東西, 組量(w, 容器, 物))
_量詞表 = None

def 量詞表():
    global _量詞表
    if _量詞表 is None:
        import json, os
        _量詞表 = {}
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '知識庫', '換算.json'), encoding='utf-8') as f:
                for x in json.load(f)['換算']:
                    值 = (x.get('換算') or {}).get('值')
                    if str(x.get('語境', '')).startswith('個數') and 值 and str(值).isdigit():
                        for t in x.get('詞', []):
                            _量詞表.setdefault(t.lower(), (int(值), x.get('反線索式', [])))
        except (OSError, ValueError, KeyError):
            pass
    return _量詞表

def 組大小(詞, 原文=None):
    import re
    e = 量詞表().get(str(詞).lower())
    if e is None:
        return None
    if 原文 and any((re.search(rx, 原文.lower()) for rx in e[1])):
        return None
    return e[0]

@概念('量詞組')
def 量詞組(w, 詞, 物, 原文=None):
    n = 組大小(詞, 原文)
    if n is None:
        return None
    每組(w, 詞, 物, 式.常(n))
    return 組量(w, 詞, 物)
