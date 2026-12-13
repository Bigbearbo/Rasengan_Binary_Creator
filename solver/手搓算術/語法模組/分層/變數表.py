# -*- coding: utf-8 -*-
import os
import re
from fractions import Fraction as F
from 分層 import 中間量展開 as M, 兩層組式 as Z
呼, _切, _印 = (M.呼, M._切, M._印)

def _出處(尾):
    q = re.search('\\"([^\\"]*)\\"', 尾 or '')
    n = re.search('#\\s*(\\d+)', 尾 or '')
    if q:
        return q.group(1)
    if '常識' in (尾 or '') or '出處（無）' in (尾 or ''):
        return '常識'
    return f'#{n.group(1)}' if n else ''

def _數(x):
    try:
        s = str(x).strip().replace(',', '').lstrip('$')
        if s.endswith('%'):
            return F(s[:-1]) / 100
        return F(s)
    except Exception:
        return None

def _引用(a, out):
    if isinstance(a, 呼):
        if M._是引用(a):
            out.append('/'.join((x for x in M._鍵(a) if x)))
        elif a.名 not in ('add', 'sub', 'mul', 'div') and any((str(x).strip() in ('?', '？') for x in a if not isinstance(x, 呼))):
            out.append('/'.join((a.名,) + tuple((str(x).strip().lower() for x in a if not isinstance(x, 呼) and str(x).strip() not in ('?', '？')))[:3]))
        for y in a:
            _引用(y, out)
    return out

def 建(卡行):
    try:
        _, 記 = M.展開(list(卡行))
    except Exception:
        記 = []
    展 = {r['名']: r for r in 記}
    列們 = []
    for i, l in enumerate(卡行):
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = _切(raw[:k])
        except Exception:
            continue
        if not isinstance(t, 呼) or t.名 in ('ask', '參考算法'):
            continue
        尾 = raw[k:]
        if len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and (isinstance(t[2], 呼) or _數(t[2]) is not None):
            kk = M._鍵(t)
            名 = '/'.join((x for x in kk if x))
            a = t[2]
            if isinstance(a, 呼):
                值 = _數(展[名]['值']) if 名 in 展 else None
                式 = _印(a)
                引 = _引用(a, [])
            else:
                值, 式, 引 = (_數(a), '', [])
        else:
            位 = next((j for j, x in enumerate(t) if j >= 1 and (_數(x) is not None or (isinstance(x, 呼) and x.名 in ('add', 'sub', 'mul', 'div')))), None)
            kk = (t.名,) + tuple((str(x).strip().lower() for j, x in enumerate(t) if j != 位 and (not isinstance(x, 呼))))[:3]
            名 = '/'.join(kk)
            a = t[位] if 位 is not None else None
            if isinstance(a, 呼):
                值 = _數(展[名]['值']) if 名 in 展 else None
                式 = _印(a)
            else:
                值, 式 = (_數(a) if a is not None else None, '')
            引 = _引用(t, [])
        列們.append({'名': 名, '鍵': list(kk), '謂詞': t.名, '值': 值, '式': 式, '行': i, '出處': _出處(尾), '引用': 引, '被引用': []})
    名到 = {r['名']: r for r in 列們}
    for r in 列們:
        for u in r['引用']:
            if u in 名到:
                名到[u]['被引用'].append(r['名'])
    return 列們

def 印(列們):
    L = ['| 名 | 值 | 式 | 出處 | 引用 | 被引用 |', '|---|---|---|---|---|---|']
    for r in 列們:
        v = r['值']
        L.append(f"| {r['名']} | {('' if v is None else v.numerator if v.denominator == 1 else v)} | {r['式']} | 第{r['行']}行 {r['出處'][:30]} | {'、'.join(r['引用']) or '—'} | {'、'.join(r['被引用']) or '—'} |")
    return '\n'.join(L)

def 具名合計(卡行):
    from 分層 import 問句合計 as QS
    asks = []
    for l in 卡行:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = _切(raw[:k])
        except Exception:
            continue
        if isinstance(t, 呼) and t.名 == 'ask':
            asks.append(t)
    if len(asks) != 1 or not asks[0] or (not isinstance(asks[0][0], 呼)):
        return {'status': '拒', 'reason': '具名合計：所求不是一個 P(主, 物, ?)'}
    q = asks[0][0]
    if len(q) < 3 or isinstance(q[0], 呼) or str(q[2]).strip() not in ('?', '？'):
        return {'status': '拒', 'reason': '具名合計：所求不是 P(主, 物, ?)'}
    主 = str(q[0]).strip().lower()
    人們 = [x.strip() for x in re.split('\\s*,\\s*|\\s+and\\s+|\\s*&\\s*', 主) if x.strip()]
    if len(人們) < 2:
        return {'status': '拒', 'reason': '具名合計：所求的主人不是「X and Y」'}
    表 = 建(卡行)
    if any((r['謂詞'] in QS.事件名 for r in 表)):
        return {'status': '拒', 'reason': '具名合計：卡上有事件（帳會變），交給帳本'}
    物 = Z.單數(q[1])
    if any((r['鍵'][1:3] == [主, 物] or (len(r['鍵']) > 2 and r['鍵'][1] == 主 and (r['鍵'][2] == 物)) for r in 表)):
        return {'status': '拒', 'reason': '具名合計：所求就是卡上現成的一個變數'}
    取 = []
    for p in 人們:
        c = [r for r in 表 if len(r['鍵']) > 2 and r['謂詞'] == q.名 and (r['鍵'][1] == Z.單數(p)) and M._字頭同族(r['鍵'][2], 物) and (r['值'] is not None)]
        if len(c) != 1:
            return {'status': '拒', 'reason': f'具名合計：{p} 的 {物} 有 {len(c)} 個變數（要剛好一個）'}
        取.append(c[0])
    v = sum((r['值'] for r in 取))
    return {'status': 'ok', 'value': str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}', '式': 'add(' + ', '.join((f"{r['名']}={r['值']}" for r in 取)) + ')', '積木': '具名合計', '取自變數': [r['名'] for r in 取]}

def _字面數(式, 分數=True):
    pat = '(?:(?<=\\()|(?<=,))\\s*(-?\\d[\\d,]*(?:\\.\\d+)?' + ('(?:/\\d+)?' if 分數 else '') + ')\\s*(?=[,)])'
    if os.environ.get('YANSHAI_OLD_USED') == '1':
        pat = '-?\\d[\\d,]*(?:\\.\\d+)?' + ('(?:/\\d+)?' if 分數 else '')
        return re.findall(pat, 式 or '')
    return [m.replace(',', '') if m.count(',') and re.fullmatch('-?\\d{1,3}(,\\d{3})+(\\.\\d+)?', m) else m for m in re.findall(pat, 式 or '')]

def 被路徑用到(列們, 用到數們):
    沒 = []
    for r in 列們:
        if r['值'] is None or r['出處'] == '常識':
            continue
        字 = [x for x in (_數(m) for m in _字面數(r['式'])) if x is not None]
        新字 = [x for x in 字 if x != 1 and x not in 用到數們]
        if r['引用'] and (not 新字):
            continue
        if r['被引用'] and (not r['引用']):
            continue
        if r['引用'] and 新字:
            沒.append(r['名'])
            continue
        v = r['值']
        if v == 1 or v in 用到數們 or any((v == u * 100 or v * 100 == u for u in 用到數們)):
            continue
        if r['式']:
            字 = [x for x in (_數(m) for m in _字面數(r['式'], 分數=False)) if x is not None]
            if 字 and all((x == 1 or x in 用到數們 for x in 字)):
                continue
        沒.append(r['名'])
    return 沒
