# -*- coding: utf-8 -*-
import re
import time
from fractions import Fraction
import 詞形通用 as G
動形 = ('原形', '現在三單', '過去', '過去分詞', '進行')
寬 = ['只這個形', '動詞＋條件', '動詞＋同結構', '名詞', '動詞', '不分詞性']

def _對(答, 標):
    try:
        return Fraction(str(答)) == Fraction(str(標).replace(',', '').replace('$', ''))
    except Exception:
        return str(答) == str(標)

def _後類(w):
    w = w.lower()
    if re.match('\\$?\\d', w) or w in ('a', 'an', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'some', 'several', 'half'):
        return '數量'
    if w in ('the', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'all'):
        return '限定'
    if w in ('by', 'to', 'from', 'in', 'on', 'at', 'off', 'out', 'up', 'down', 'into', 'for', 'with', 'over'):
        return '介:' + w
    return '其他'

def _中(題文, w):
    中 = G._句中(題文, w)
    if 中:
        return 中
    v = [x for x in G.讀法們(w) if x[0] == 'v']
    return ('v', v[0][1]) if v else None

def 範圍們(左, 右, 題文, 條件=None):
    a, b = (左.split(), 右.split())
    out = {'只這個形': ('字面', [(左, 右)])}
    for 名, p in (('動詞', 'v'), ('名詞', 'n')):
        L = [x for x in G.讀法們(a[0]) if x[0] == p]
        R = [x for x in G.讀法們(b[0]) if x[0] == p]
        if L and R:
            中 = _中(題文, a[0])
            l = 中[1] if 中 and 中[0] == p else L[0][1]
            out[名] = ('規則', [{'id': None, '詞性': p, '左': l, '左尾': a[1:], '右': R[0][1], '右尾': b[1:], '原左': 左, '原右': 右}])
    if '動詞' in out:
        d = out['動詞'][1][0]
        m = re.search('(?<![A-Za-z])' + re.escape(左) + '(?![A-Za-z])\\s+(\\S+)', 題文)
        if m:
            out['動詞＋同結構'] = ('結構', (out['動詞'][1], _後類(m.group(1))))
        if 條件:
            out['動詞＋條件'] = ('條件', (out['動詞'][1], 條件))
        對 = []
        for f in 動形:
            p = (' '.join([G.生(d['左'], 'v', f)] + a[1:]), ' '.join([G.生(d['右'], 'v', f)] + b[1:]))
            if p[0] not in [x[0] for x in 對]:
                對.append(p)
        out['不分詞性'] = ('字面', 對)
    for 名, p, 到, 到名 in (('動詞', 'v', 'n', '名詞'), ('名詞', 'n', 'v', '動詞')):
        if 名 in out and out[名][0] == '規則':
            for x in G.轉規則(out[名][1][0], 到):
                out[f"{名}＋轉{到名}（{x['左']}→{x['右']}）"] = ('規則', [out[名][1][0], x])
    return out

def 位置們(q, 範, 合=None):
    類, 內 = 範
    if 類 == '規則':
        return [(a, b, 新) for a, b, 新, _d in G.位置們(q, 內)[0]]
    if 類 in ('結構', '條件'):
        規, 限 = 內
        out = []
        for a, b, 新, _d in G.位置們(q, 規)[0]:
            if 類 == '結構':
                m = re.match('\\s+(\\S+)', q[b:])
                if m and _後類(m.group(1)) == 限:
                    out.append((a, b, 新))
            elif 合 is not None and 合(q, a, b, 限):
                out.append((a, b, 新))
        return out
    候 = []
    for l, r in 內:
        for m in re.finditer('(?<![A-Za-z])' + re.escape(l) + '(?![A-Za-z])', q, re.I):
            候.append((m.start(), m.end(), r))
    候.sort(key=lambda x: (-(x[1] - x[0]), x[0]))
    佔 = []
    for x in 候:
        if all((x[1] <= y[0] or x[0] >= y[1] for y in 佔)):
            佔.append(x)
    return [(s, e, r[:1].upper() + r[1:] if q[s:s + 1].isupper() else r) for s, e, r in 佔]

def 套(q, 範, 合=None):
    for a, b, 新 in sorted(位置們(q, 範, 合), key=lambda x: -x[0]):
        q = q[:a] + 新 + q[b:]
    return q

def 換形題(左, 題文):
    a = 左.split()
    中 = _中(題文, a[0])
    if not 中 or 中[0] != 'v':
        return []
    l = 中[1]
    out = []
    m = re.search('(?<![A-Za-z])' + re.escape(a[0]) + '(?![A-Za-z])', 題文)
    if not m:
        return []
    前, 後 = (題文[:m.start()], 題文[m.end():])
    if re.search('\\b(?:has|have|had|is|are|was|were|will|to)\\s*$', 前):
        return []
    for 名, 新 in (('現在三單', G.生(l, 'v', '現在三單')), ('過去', G.生(l, 'v', '過去')), ('完成', 'has ' + G.生(l, 'v', '過去分詞')), ('進行', 'is ' + G.生(l, 'v', '進行')), ('未來', 'will ' + l)):
        if 新 != a[0]:
            out.append((名, 前 + 新 + 後))
    return out

def 自測(左, 右, 題文, 標答, 解, 看過=(), 條件=None, 合=None, 上限=25, 秒上限=None):
    t0 = time.time()
    帳 = {}
    R = 範圍們(左, 右, 題文, 條件)
    基 = {}

    def 原判(q, g, 原):
        if 原 is not None:
            return 原
        if q not in 基:
            x = 解(q)
            基[q] = '拒' if x is None else '對' if _對(x, g) else '錯'
        return 基[q]
    if '動詞' in R or '名詞' in R:
        l = (R.get('動詞') or R.get('名詞'))[1][0]['左']
        形們 = {G.生(l, 'v', f) for f in 動形} | {G.生(l, 'n', '複'), l, 左.split()[0].lower()}
        for 範 in R.values():
            if 範[0] == '規則':
                for d in 範[1]:
                    形們 |= {G.生(d['左'], 'v', f) for f in 動形} if d['詞性'] == 'v' else {d['左'], G.生(d['左'], 'n', '複')}
        含 = re.compile('(?<![A-Za-z])(?:' + '|'.join(map(re.escape, sorted(形們, key=len, reverse=True))) + ')(?![A-Za-z])', re.I)
    else:
        含 = re.compile('(?<![A-Za-z])' + re.escape(左) + '(?![A-Za-z])', re.I)
    for 名, 範 in R.items():
        a = 解(套(題文, 範, 合))
        t = {'教的題': bool(a is not None and _對(a, 標答)), '換形': [], '看過': {'改到': 0, '傷': [], '救': []}}
        for 形, q in 換形題(左, 題文):
            x = 解(套(q, 範, 合))
            t['換形'].append((形, bool(x is not None and _對(x, 標答))))
        for q, g, 原 in 看過:
            if 秒上限 and time.time() - t0 > 秒上限:
                t['超時'] = True
                break
            if not 含.search(q):
                continue
            q2 = 套(q, 範, 合)
            if q2 == q:
                continue
            if t['看過']['改到'] >= 上限:
                break
            t['看過']['改到'] += 1
            原 = 原判(q, g, 原)
            x = 解(q2)
            新 = '拒' if x is None else '對' if _對(x, g) else '錯'
            if 原 == '對' and 新 != '對':
                t['看過']['傷'].append((原 + '→' + 新, q2[:110]))
            elif 原 != '對' and 新 == '對':
                t['看過']['救'].append((原 + '→' + 新, q2[:110]))
            elif 原 == '拒' and 新 == '錯':
                t['看過']['傷'].append((原 + '→' + 新, q2[:110]))
        帳[名] = t
    可 = [n for n in 帳 if 帳[n]['教的題'] and (not 帳[n]['看過']['傷'])]
    序 = lambda n: 寬.index(n) if n in 寬 else 寬.index('不分詞性') - 0.5
    選 = max(可, key=lambda n: (sum((ok for _f, ok in 帳[n]['換形'])), len(帳[n]['看過']['救']), 序(n))) if 可 else None
    return (選, 帳, R)

def 帳摘要(帳):
    out = {}
    for 名, t in 帳.items():
        out[名] = {'教的題': t['教的題'], '換形': f"{sum((ok for _f, ok in t['換形']))}/{len(t['換形'])}", '改到': t['看過']['改到'], '傷': len(t['看過']['傷']), '救': len(t['看過']['救'])}
        if t['看過']['傷']:
            out[名]['傷例'] = ' '.join(t['看過']['傷'][0])[:130]
        if t.get('超時'):
            out[名]['超時'] = True
    return out
