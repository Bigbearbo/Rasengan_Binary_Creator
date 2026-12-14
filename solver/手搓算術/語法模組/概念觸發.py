# -*- coding: utf-8 -*-
import importlib
import json
import os
import re
_HERE = os.path.dirname(os.path.abspath(__file__))
_表 = {}
_函 = {}
_計 = {'觸發': {}, '連環': {}}
_處理中 = set()

def 表():
    global _表
    p = os.path.join(_HERE, '介面', '概念觸發.json')
    k = os.path.getmtime(p)
    舊表 = _表
    if 舊表.get('_k') == k:
        舊字組 = 舊表.get('_字組')
        if 舊字組 is None:
            return 舊表
        import 字組 as _字
        if _字.表() is 舊字組:
            return 舊表
    with open(p, encoding='utf-8') as f:
        d = json.load(f)
    字組快照 = None
    新 = {'_k': k}
    for 段, 列 in d.items():
        if 段.startswith('_'):
            continue
        for x in 列:
            組們 = x.get('觸發組', [])
            ws = list(x.get('觸發字', []))
            if 組們:
                import 字組 as _字
                if 字組快照 is None:
                    字組快照 = _字.表()
                ws.extend((w for g in 組們 for w in _字.字(g, 表快照=字組快照)))
            x['_re'] = re.compile('(?s).') if ws == ['*'] else re.compile('(?i)\\b(?:' + '|'.join((re.escape(w) for w in ws)) + ')\\b')
            x['_段'] = 段
        新[段] = sorted(列, key=lambda x: x['優先'])
    if 字組快照 is not None:
        新['_字組'] = 字組快照
    _表 = 新
    return 新

def 函式(名):
    if 名 not in _函:
        m, f = 名.rsplit('.', 1)
        try:
            _函[名] = getattr(importlib.import_module(m), f)
        except (ImportError, AttributeError):
            return None
    return _函[名]

def 概念們(階段):
    return [x for x in 表().get(階段, []) if 函式(x['函式']) is not None]

def 觸發(x, 句):
    if not x['_re'].search(句):
        return False
    k = (x['_段'], x['概念'], 句.strip()[:80])
    _計['觸發'][k] = _計['觸發'].get(k, 0) + 1
    return True

def 依序(階段, 句):
    鍵 = (階段, 句.strip())
    if 鍵 in _處理中:
        _計['連環'][鍵] = _計['連環'].get(鍵, 0) + 1
        return
    _處理中.add(鍵)
    try:
        for x in 表().get(階段, []):
            f = 函式(x['函式'])
            if f is not None and 觸發(x, 句):
                yield (x['概念'], f)
    finally:
        _處理中.discard(鍵)

def 整題解(q):
    for 名, f in 依序('整題解', q):
        try:
            r = f(q)
        except Exception:
            r = None
        if r and r.get('拒'):
            因 = f"【缺量：{名.split('（')[0]}判定不能答】{r['拒']}"
            return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': 因, '過程': [*r.get('過程', []), 因, f'（大修 概念觸發·整題解：{名}）'], '確認缺量': True}
        if r:
            out = {'status': 'ok', 'value': r['值'], '路由': '英文讀解', '推測': False, '過程': [*r['過程'], f'（大修 概念觸發·整題解：{名}）']}
            if r.get('答們'):
                out['答們'] = list(r['答們'])
            return out
    return None

def 整題正規(q):
    try:
        import 拆句積木
        if not 拆句積木.大修開():
            return q
        from 句子成分 import 切句
    except Exception:
        return q
    句們 = 切句(q.strip())
    改 = False
    for i, s in enumerate(句們):
        for _名, f in 依序('整題正規', s):
            try:
                r = f(s)
            except Exception:
                r = None
            if r and r[0] != s:
                s, 改 = (r[0], True)
        句們[i] = s
    q2 = ' '.join(句們) if 改 else q
    for _名, f in 依序('整題改寫', q2):
        try:
            r = f(q2)
        except Exception:
            r = None
        if r and r != q2:
            q2 = r
    return q2

def 拒後(q, r):
    for _名, f in 依序('拒後', q):
        try:
            r2 = f(q, r)
        except Exception:
            r2 = None
        if r2:
            return r2
    return r

def 計數():
    return _計

def 清計數():
    _計['觸發'].clear()
    _計['連環'].clear()
