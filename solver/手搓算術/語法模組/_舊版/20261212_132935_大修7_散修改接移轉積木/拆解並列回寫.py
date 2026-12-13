# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from fractions import Fraction
from 拆解共用 import _強制
_五列RE = re.compile('\\b([A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+)\\b')

def 並列開():
    return '--不要讀解_並列綁定' not in sys.argv and os.environ.get('樣板回寫_並列綁定', '1') not in ('0', 'false', 'False')

def 並列綁定(句們):
    if not 並列開():
        return None
    全 = ' '.join(句們)
    列們 = []
    for m in _五列RE.finditer(全):
        名 = re.findall('[A-Z][a-z]+', m.group(1))
        if len(名) < 2 or len(set(名)) != len(名) or any((x in _八人外 for x in 名)):
            continue
        列們.append((m.group(1), 名))
    if len({x for x, _ in 列們}) != 1:
        return None
    列, 名 = 列們[0]
    剩 = 全.replace(列, ' ')
    if any((re.search(f'\\b{x}\\b', 剩) for x in 名)):
        return None
    群 = 名[0] + ''.join((x.lower() for x in 名[1:-1])) + 'and' + 名[-1].lower() if len(名) > 2 else 名[0] + 'and' + 名[1].lower()
    k = len(名)
    說 = []
    新們 = []
    for s in 句們:
        t = s
        t = re.sub('\\b(?:[Tt]hey|[Bb]oth of them|[Tt]he two of them) (both )?each\\b', lambda m: f"{列} {m.group(1) or ''}each", t)
        if 列 in t:
            m = re.search(re.escape(列) + ' (?:both )?each (?P<r>[^.?]+)', t)
            if m:
                數 = list(re.finditer('(?<![\\w./])\\$?(\\d+)(?![\\w./])', m.group('r')))
                if len(數) > 1 and re.search('\\bat \\$?\\d+(?![\\w./])(?: [a-z]+)? (?:per|each|a|an)\\b|\\bat \\$?\\d+(?![\\w./])(?: [a-z]+)?$', m.group('r')):
                    數 = 數[:1]
                if len(數) != 1:
                    return None
                d = 數[0]
                r = m.group('r')[:d.start(1)] + str(int(d.group(1)) * k) + m.group('r')[d.end(1):]
                t = t[:m.start()] + f'{列} {r}' + t[m.end():]
                說.append(f'each {d.group(1)} × {k} 人 ＝ {int(d.group(1)) * k}')
            t = re.sub(re.escape(列) + ' both\\b', 列, t)
            t = t.replace(列, 群)
        if re.search('\\b(?:[Tt]hey|both of them|the two of them|[Tt]he two)\\b', t):
            t = re.sub('\\b(?:both of them|the two of them)\\b', 群, t)
            t = re.sub('\\b[Tt]he two\\b(?= [a-z]+)', 群, t)
            t = re.sub('\\b[Tt]hey\\b', 群, t)
            t = re.sub('\\bthem\\b', 群, t) if 群 in t else t
            說.append('they ＝ 群組')
        t = re.sub(f'\\bdo {群}\\b', f'does {群}', t)
        if not t.endswith('?'):
            t = re.sub(f'\\b{群} (have|are|were)\\b', lambda m: f'{群} ' + {'have': 'has', 'are': 'is', 'were': 'was'}[m.group(1)], t)
        新們.append(t)
    if 新們 == list(句們):
        return None
    return (新們, f'並列綁定：{列} → {群}（{k} 人）' + ('；' + '；'.join(dict.fromkeys(說)) if 說 else ''))
_回寫序 = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth']
_回寫數字詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve'.split())}
_回寫比RE = re.compile('^The ratio of (?P<a>.+?) to (?P<b>.+?)(?: in (?:the|a|an) (?P<c>[a-z]+))? (?:is|was) (?P<p>\\d+) (?:to|:) (?P<q>\\d+)\\.$')

def 回寫開():
    return os.environ.get('樣板回寫', '1') not in ('0', 'false', 'False')

def _回寫切(q):
    return [s.strip() for s in re.split('(?<=[.?!])\\s+', q.strip()) if s.strip()]

def _回寫字(v):
    v = _F(v)
    return str(v.numerator) if v.denominator == 1 else None

def _回寫換(句們, 刪, 插於, 新句):
    out = []
    for i, s in enumerate(句們):
        if i == 插於:
            out.append(新句)
        if i not in 刪:
            out.append(s)
    return ' '.join(out)

def _回寫子解(解器, 句們, 問):
    try:
        r = 解器(' '.join(句們 + [問]))
    except Exception:
        return None
    if r.get('欄') != '主' or r.get('答') is None:
        return None
    try:
        return _F(str(r.get('答')))
    except (ValueError, ZeroDivisionError):
        return None

def 回寫_比例總量(句們, 解器):
    out = []
    for i, s in enumerate(句們[:-1]):
        m = _回寫比RE.match(s)
        if not m:
            continue
        a, b, c = (m.group('a'), m.group('b'), m.group('c'))
        p, qq = (_F(m.group('p')), _F(m.group('q')))
        人a = re.fullmatch("([A-Z][a-z]+)'s (money|[a-z]+)", a)
        人b = re.fullmatch("([A-Z][a-z]+)'s (money|[a-z]+)", b)
        for j in (i - 1, i + 1):
            if j < 0 or j >= len(句們) - 1:
                continue
            t = 句們[j]
            if 人a and 人b:
                mt = re.fullmatch(f'{人a.group(1)} and {人b.group(1)} (?:had|have|has) (?P<n>\\d+) dollars(?: in total| altogether| together)?\\.', t)
                if not mt:
                    continue
                N = _F(mt.group('n'))
                va, vb = (N * p / (p + qq), N * qq / (p + qq))
                if va.denominator != 1 or vb.denominator != 1:
                    continue
                子 = _回寫子解(解器, [句們[k] for k in sorted((i, j))], f'How much money did {人a.group(1)} have?')
                if 子 != va:
                    continue
                時 = 'had' if re.search('\\bhad\\b|\\bwas\\b', t + ' ' + s) else 'has'
                新 = f'{人a.group(1)} {時} {_回寫字(va)} dollars. {人b.group(1)} {時} {_回寫字(vb)} dollars.'
            else:
                mt = re.fullmatch('(?:There (?:are|were) (?P<n>\\d+) (?P<x>[a-z]+)(?: in (?:the|a) (?P<c2>[a-z]+))? in total|The (?P<c3>[a-z]+) contains a total of (?P<n2>\\d+) (?P<x2>[a-z]+))\\.', t)
                if not mt:
                    continue
                N = _F(mt.group('n') or mt.group('n2'))
                x = mt.group('x') or mt.group('x2')
                容 = c or mt.group('c2') or mt.group('c3')
                if not 容 or not a.endswith(x) or b.split()[-1] != a.split()[-1]:
                    continue
                va, vb = (N * p / (p + qq), N * qq / (p + qq))
                if va.denominator != 1 or vb.denominator != 1:
                    continue
                子 = _回寫子解(解器, [句們[k] for k in sorted((i, j))], f'How many {a} are in the {容}?')
                if 子 != va:
                    continue
                新 = f'There are {_回寫字(va)} {a} and {_回寫字(vb)} {b} in the {容}.'
            out.append(('比例總量', _回寫換(句們, {i, j}, min(i, j), 新), f'比例 {p}:{qq} × 總量 {N} → {_回寫字(va)}／{_回寫字(vb)}（子問句引擎解 {子}）', 新))
    return out

def 回寫_二元(句們, 解器):
    out = []
    for i, s in enumerate(句們[:-1]):
        m = re.fullmatch('(?P<s>A|The) (?P<who>[a-z]+) bought (?P<n>\\d+) (?P<x>[a-z]+)s(?P<rest> (?:for|at) [^.]+)?\\.', s)
        if not m:
            continue
        x = m.group('x')
        for j in range(i + 1, min(i + 3, len(句們) - 1)):
            mp = re.fullmatch(f'An? (?P<A>[a-z]+) {x} costs (?P<a>\\d+) dollars and an? (?P<C>[a-z]+) {x} costs (?P<c>\\d+) dollars\\.', 句們[j])
            if not mp or j + 1 >= len(句們) - 1:
                continue
            k = j + 1
            mt = re.fullmatch('The total cost was (?P<t>\\d+) dollars\\.', 句們[k])
            if not mt:
                continue
            N, a, c, T = (_F(m.group('n')), _F(mp.group('a')), _F(mp.group('c')), _F(mt.group('t')))
            if a == c:
                continue
            nA = (T - N * c) / (a - c)
            nC = N - nA
            if nA.denominator != 1 or nA < 0 or nC < 0:
                continue
            子 = _回寫子解(解器, [句們[i], 句們[j], 句們[k]], f"How many {mp.group('A')} {x}s did the {m.group('who')} buy?")
            if 子 != nA:
                continue
            新 = f"The {m.group('who')} bought {_回寫字(nA)} {mp.group('A')} {x}s and {_回寫字(nC)} {mp.group('C')} {x}s{m.group('rest') or ''}."
            out.append(('二元', _回寫換(句們, {i, j, k}, i, 新), f'二元：({T}−{N}×{c})÷({a}−{c})＝{_回寫字(nA)}（子問句引擎解 {子}）', 新))
    return out

def 回寫_平均(句們, 解器):
    out = []
    for i, s in enumerate(句們[:-1]):
        m = re.fullmatch('(?P<s>[A-Z][a-z]+) took (?P<n>\\w+) (?P<x>(?:[a-z]+ )?)(?P<u>tests|exams|quizzes)\\.', s)
        if not m or i + 1 >= len(句們) - 1:
            continue
        n0 = m.group('n').lower()
        n = _回寫數字詞.get(n0) if n0 in _回寫數字詞 else int(n0) if n0.isdigit() else None
        if not n:
            continue
        ma = re.fullmatch('(?P<p>Her|His) average score was (?P<A>\\d+) points\\.', 句們[i + 1])
        if not ma:
            continue
        A = _F(ma.group('A'))
        已, 刪 = ({}, {i, i + 1})
        for k in range(i + 2, len(句們) - 1):
            mk = re.fullmatch(f"{ma.group('p')} score on the (?P<o>{'|'.join(_回寫序)}) (?:{m.group('u')[:-1]}|test) was (?P<v>\\d+) points\\.", 句們[k])
            if mk:
                已[_回寫序.index(mk.group('o'))] = _F(mk.group('v'))
                刪.add(k)
        if not 已 or max(已) >= n:
            continue
        剩 = [o for o in range(n) if o not in 已]
        和 = n * A - sum(已.values())
        if 和 <= 0:
            continue
        代 = ma.group('p')
        if len(剩) == 1:
            新 = f'{代} score on the {_回寫序[剩[0]]} test was {_回寫字(和)} points.'
        elif len(剩) == 2:
            新 = f'The sum of {代.lower()} {_回寫序[剩[0]]} score and {代.lower()} {_回寫序[剩[1]]} score is {_回寫字(和)}.'
        else:
            continue
        out.append(('平均', _回寫換(句們, 刪, i, 新), f"平均：{n}×{A}−{'−'.join((str(v) for v in 已.values()))}＝{_回寫字(和)}", 新))
    return out

def 回寫_並列(句們, 解器):
    r = 並列綁定(句們)
    if not r:
        return []
    新們, 說 = r
    return [('並列', ' '.join(新們), 說, 說.split('：', 1)[-1].split('（')[0])]
回寫框們 = (回寫_比例總量, 回寫_二元, 回寫_平均, 回寫_並列)

def 回寫候選們(q, 解器):
    句們 = _回寫切(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return []
    out = []
    for f in 回寫框們:
        try:
            out += f(句們, 解器)
        except Exception:
            pass
    return out

def 樣板回寫(q, r, 解器, 層=1):
    if r.get('欄') == '主' or not 回寫開() or (not isinstance(q, str)):
        return r
    from 降解重跑 import 數都用到
    試 = []
    for 框, 新題, 依, 新句 in 回寫候選們(q, 解器):
        try:
            r2 = 解器(新題)
        except Exception as e:
            試.append(f'{框}：例外 {type(e).__name__}')
            continue
        if (r2.get('欄') != '主' or r2.get('答') is None) and 層 < 2:
            r2 = 樣板回寫(新題, r2, 解器, 層 + 1)
        if r2.get('欄') != '主' or r2.get('答') is None:
            試.append(f'{框}：回寫後仍拒')
            continue
        ok, 缺 = 數都用到(新題, r2)
        if not ok:
            試.append(f"{框}：答 {r2.get('答')} 但沒用到 {','.join((str(x) for x in 缺[:3]))}")
            continue
        r2 = dict(r2)
        r2['步驟'] = [f'［拆解第 8 步·樣板量寫成短句·第 {層} 層］{框}：{依} → 改寫「{新句}」整題重跑'] + list(r2.get('步驟') or [])
        r2['路'] = (r2.get('路') or '') + '＋樣板回寫'
        r2['樣板回寫'] = {'層': 層, '框': 框, '新題': 新題, '試': 試}
        return r2
    if 試 and 層 == 1:
        r = dict(r)
        r['拒因'] = (str(r.get('拒因') or '') + '；樣板回寫試過：' + '、'.join(試)).lstrip('；')
    return r
if __name__ == '__main__':
    _強制[0] = True
    for q in sys.argv[1:]:
        報 = []
        print(q)
        for s in 拆(q, 報):
            print('  ｜', s)
        print('  報：', '、'.join(報) or '（沒拆）')
from 拆解第八步 import _八人外
