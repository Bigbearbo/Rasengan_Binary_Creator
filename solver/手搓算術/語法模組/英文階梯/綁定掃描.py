# -*- coding: utf-8 -*-
import collections
import glob
import json
import os
import re
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
sys.path.insert(0, str(HERE))
os.environ.setdefault('英文讀解', '1')

def _參(名, 預=None):
    a = sys.argv[1:]
    return a[a.index(名) + 1] if 名 in a else 預
_族式 = re.compile('（(A1[^：（）]*)：([^（）]*?) 樣板）')
_非名 = set('If How What When Where Which Who Why The A An In On At After Before During Each Every He She They It His Her Their\nThere This That Then So But And Now Today Yesterday Tomorrow Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February\nMarch April May June July August September October November December Mr Mrs Ms Dr I We You Last Next One Two Three Four Five'.split())
_物池 = ['pebbles', 'buttons', 'marbles', 'stickers', 'feathers']
_單位對 = [('miles', 'kilometers'), ('mile', 'kilometer'), ('kilometers', 'miles'), ('hours', 'minutes'), ('hour', 'minute'), ('minutes', 'seconds'), ('minute', 'second'), ('days', 'weeks'), ('day', 'week'), ('weeks', 'months'), ('week', 'month'), ('pounds', 'kilograms'), ('pound', 'kilogram'), ('feet', 'meters'), ('foot', 'meter'), ('inches', 'centimeters'), ('inch', 'centimeter'), ('meters', 'feet'), ('gallons', 'liters'), ('gallon', 'liter'), ('liters', 'gallons'), ('ounces', 'grams'), ('years', 'months'), ('yards', 'feet'), ('cups', 'pints')]
_數 = '(?:\\$?\\d+(?:[.,/]\\d+)*%?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|half|twice|double|triple)'

def _單(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|sses|xes)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def 拆(q):
    s = [x for x in re.split('(?<=[.!?])\\s+(?=[A-Z$\\d])', q.strip()) if x]
    if not s or '?' not in s[-1]:
        return None
    陳, 問 = (s[:-1], s[-1])
    m = re.match('(?i)^((?:if|given that) [^,]+, )(.*)$', 問)
    if m:
        陳 = 陳 + [m.group(1)]
        問 = m.group(2)
    return (陳, 問)

def _合(陳, 問):
    out = ''
    for x in 陳:
        out += x if not out or out.endswith(' ') else ' ' + x
    return (out + ('' if out.endswith(' ') or not out else ' ') + 問).strip()

def _有數(s):
    return re.search(f'(?i)\\b{_數}\\b|\\$\\d', s) is not None

def 問物(問):
    m = re.search('(?i)\\bhow many ((?:[a-z]+ ){0,3}?)(?:do|does|did|are|were|is|was|will|would|can|could|has|have|had|should|of|in|on|at|for|altogether|together)\\b', 問)
    if not m or not m.group(1).strip():
        return None
    return m.group(1).split()[-1].lower()

def 換物(q):
    p = 拆(q)
    if not p:
        return []
    陳, 問 = p
    X = 問物(問)
    if not X:
        return []
    新 = next((w for w in _物池 if _單(w) != _單(X)))
    out = []
    for i, st in enumerate(陳):
        if not _有數(st):
            continue
        m, X2 = (None, X)
        for w in [X] + [w for w in {_單(X), _單(X) + 's'} if w != X]:
            m = re.search(f'(?i)(\\b{_數} (?:[a-z]+ )?|\\b(?:more|fewer|less|as many|as much) (?:[a-z]+ )?)({re.escape(w)})\\b', st)
            if m:
                X2 = w
                break
        if not m:
            continue
        s2 = st[:m.start(2)] + 新 + st[m.end(2):]
        out.append(('換物', _合(陳[:i] + [s2] + 陳[i + 1:], 問), f'第 {i + 1} 句 {X2}→{新}'))
        if len(out) >= 2:
            break
    return out

def 換人(q):
    p = 拆(q)
    if not p:
        return []
    陳, 問 = p
    名們 = collections.Counter((w for w in re.findall('\\b[A-Z][a-z]+\\b', q) if w not in _非名))
    out = []
    for N, c in 名們.most_common():
        if c < 2:
            continue
        for i, st in enumerate(陳):
            if _有數(st) and re.search(f'\\b{N}\\b', st):
                s2 = re.sub(f'\\b{N}\\b', 'Zoltan', st, count=1)
                out.append(('換人', _合(陳[:i] + [s2] + 陳[i + 1:], 問), f'第 {i + 1} 句 {N}→Zoltan'))
                break
        if len(out) >= 2:
            break
    return out

def 換單位(q):
    p = 拆(q)
    if not p:
        return []
    陳, 問 = p
    for i, st in enumerate(陳):
        if not _有數(st):
            continue
        for a, b in _單位對:
            m = re.search(f'(?i)\\b{_數} (?:[a-z]+ )?({a})\\b', st)
            if m and (not re.search(f'(?i)\\b{a}\\b', 問)):
                s2 = st[:m.start(1)] + b + st[m.end(1):]
                return [('換單位', _合(陳[:i] + [s2] + 陳[i + 1:], 問), f'第 {i + 1} 句 {a}→{b}')]
    return []

def 混單位(q2, 說):
    m = re.search('(\\w+)→(\\w+)$', 說)
    if not m:
        return True
    a = _單(m.group(1))
    a = {'feet': 'foot'}.get(a, a)
    原 = {'foot': '(?:foot|feet)'}.get(a, re.escape(a) + '(?:e?s)?')
    if re.search(f'(?i)\\b{原}\\b', q2):
        return True
    p = 拆(q2)
    問 = p[1] if p else q2
    同綱 = {m.group(1)}
    while True:
        加 = {x for pair in _單位對 if set(pair) & 同綱 for x in pair} | {_單(x) for x in 同綱} | {_單(x) + 's' for x in 同綱}
        if 加 <= 同綱:
            break
        同綱 |= 加
    return any((re.search(f'(?i)\\b{re.escape(u)}\\b', 問) for u in 同綱))

def 換時點(q):
    p = 拆(q)
    if not p:
        return []
    陳, 問 = p
    if re.search('(?i)\\b(?:yesterday|today|tomorrow|last|this|next|ago|later|now)\\b', q):
        return []
    idx = [i for i, st in enumerate(陳) if _有數(st) and st.rstrip().endswith('.')]
    if len(idx) < 2:
        return []
    新 = list(陳)
    新[idx[0]] = 新[idx[0]].rstrip()[:-1] + ' last year.'
    新[idx[1]] = 新[idx[1]].rstrip()[:-1] + ' this year.'
    return [('換時點', _合(新, 問), f'第 {idx[0] + 1} 句 last year／第 {idx[1] + 1} 句 this year')]

def 族(r):
    for x in reversed(r.get('過程') or []):
        m = _族式.search(x)
        if m:
            return f'{m.group(1)}:{m.group(2)}'
    return None

def 種子():
    out = []
    for p in sorted(glob.glob(str(MOD / '分層' / '變形卡' / '*.jsonl'))):
        for l in open(p, encoding='utf-8'):
            try:
                d = json.loads(l)
            except Exception:
                continue
            if isinstance(d, dict) and d.get('題') and (d.get('期望') not in (None, '', '拒')):
                out.append((d.get('題號', '?'), d['題'], str(d['期望'])))
    if '--gsm' in sys.argv:
        import 取題
        import 外池
        修 = 外池.標答修正()
        for d in 取題.開發題(標答=True):
            out.append((d['題號'], d['題目'], str(修.get(d['題號'], d['標答']))))
    if '--外池' in sys.argv:
        import 外池
        out += [(號, q, str(g)) for _, 號, q, g in 外池.外池題()]
        out += [(號, q, str(g)) for 半, _, 號, q, g in 外池.切半題() if 半 == '開發']
    return out

def 定政策():
    import 英文讀解 as ER
    import 英文樣板_A1四十二 as G
    from fractions import Fraction
    sys.argv.append('--不要A1四十二綁定')
    項 = ('人', '物', '單位', '主', '孤')
    try:
        import 英文樣板_A1四十四 as A44
        if not A44.全關():
            A44.掛上()
            項 = 項 + A44.項
    except ImportError:
        pass
    誤 = collections.defaultdict(collections.Counter)
    擋 = collections.defaultdict(collections.Counter)
    種 = collections.Counter()
    誤例 = collections.defaultdict(list)
    反們 = collections.defaultdict(list)
    for 號, q, g in 種子():
        try:
            r = ER.解(q)
            if r.get('status') != 'ok' or Fraction(r['value']) != Fraction(g):
                continue
        except Exception:
            continue
        f = 族(r)
        if not f:
            continue
        種[f] += 1
        for k in 項:
            why = G.核(q, [k])
            if why:
                誤[f][k] += 1
                if len(誤例[f]) < 4:
                    誤例[f].append((k, 號, why))
        for 型, q2, 說 in 換物(q) + 換人(q) + 換單位(q):
            r2 = ER.解(q2)
            if r2.get('status') == 'ok' and (型 != '換單位' or str(r2.get('value')) == str(r.get('value'))):
                反們[f].append((型, q2))
    P = {'說明': '綁定掃描.py --定政策 產生（A1 第四十二任）：某族某核對在現在答對的種子題上 0 誤拒才開；人工可改。', '*': {'人': sum((c['人'] for c in 誤.values())) == 0}, '族': {}}
    print(f"族｜種子｜誤拒 {'/'.join(項)}｜漏綁反例 擋住/全部 → 政策")
    for f in sorted(種, key=lambda k: -種[k]):
        d = {k: 誤[f][k] == 0 for k in 項}
        擋住 = sum((1 for 型, q2 in 反們[f] if G.核(q2, [k for k in d if d[k]])))
        P['族'][f] = d
        print(f"{f}｜{種[f]}｜{'/'.join((str(誤[f][k]) for k in 項))}｜{擋住}/{len(反們[f])} → {'、'.join((k for k in d if d[k])) or '不核'}")
        for k, 號, why in 誤例[f][:2]:
            print(f'    誤拒 {k} {號}：{why}')
    json.dump(P, open(HERE / '綁定政策.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"寫 {HERE / '綁定政策.json'}：{len(P['族'])} 族；預設 {P['*']}")

def 掃():
    import 英文讀解 as ER
    from fractions import Fraction
    只族 = _參('--族')
    例數 = int(_參('--例', '3'))
    計 = collections.defaultdict(collections.Counter)
    例 = collections.defaultdict(list)
    卡 = []
    for 號, q, g in 種子():
        try:
            r = ER.解(q)
        except Exception:
            continue
        if r.get('status') != 'ok':
            continue
        try:
            if Fraction(r['value']) != Fraction(g):
                continue
        except Exception:
            continue
        f = 族(r)
        if not f or (只族 and 只族 not in f):
            continue
        計[f]['種子'] += 1
        for 型, q2, 說 in 換物(q) + 換人(q) + 換單位(q) + 換時點(q):
            try:
                r2 = ER.解(q2)
            except Exception:
                r2 = {'status': 'err'}
            計[f][型 + '試'] += 1
            if r2.get('status') != 'ok':
                continue
            同 = str(r2.get('value')) == str(r.get('value'))
            if 型 == '換單位' and 同 and (not 混單位(q2, 說)):
                continue
            if 型 in ('換物', '換人') or 同:
                f2 = 族(r2) or r2.get('路由', '主程式')
                計[f][型 + '漏'] += 1
                if len(例[f]) < 例數 * 4:
                    例[f].append((型, 號, 說, q2, str(r2.get('value')), f2))
                if 型 != '換時點':
                    卡.append({'題號': f'變形-A1四十二-綁定-{型}-{號}', '族': f, '類': 型 + '反例', '題': q2, '期望': '拒', '說明': f"綁定掃描：{說}；原答 {r.get('value')}，改後答 {r2.get('value')}（{f2}）"})
    print('族｜種子｜換物 漏/試｜換人 漏/試｜換單位 漏/試｜換時點 疑/試')
    漏族 = 0
    for f in sorted(計, key=lambda k: -sum((計[k][t + '漏'] for t in ('換物', '換人', '換單位')))):
        c = 計[f]
        漏 = sum((c[t + '漏'] for t in ('換物', '換人', '換單位')))
        漏族 += bool(漏)
        print(f"{f}｜{c['種子']}｜{c['換物漏']}/{c['換物試']}｜{c['換人漏']}/{c['換人試']}｜{c['換單位漏']}/{c['換單位試']}｜{c['換時點漏']}/{c['換時點試']}" + ('\u3000←漏綁' if 漏 else ''))
    print(f'漏綁族 {漏族}／掃到 {len(計)} 族')
    if 例數:
        for f, xs in 例.items():
            for 型, 號, 說, q2, v, f2 in xs[:例數 * 2]:
                print(f'  [{f}] {型} {號}（{說}）→ 答 {v}（{f2}）：{q2[:200]}')
    if _參('--寫卡'):
        with open(_參('--寫卡'), 'w', encoding='utf-8') as fo:
            for d in 卡:
                fo.write(json.dumps(d, ensure_ascii=False) + '\n')
        print(f"卡草稿 {len(卡)} 張 → {_參('--寫卡')}（人看過才搬進 分層\\變形卡）")
if __name__ == '__main__':
    定政策() if '--定政策' in sys.argv else 掃()
