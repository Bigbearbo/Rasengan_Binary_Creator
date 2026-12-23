# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
import 數詞 as N
import 單位換算 as U
表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8-sig'))
數 = {**N.冠, **N.整數詞(百=False, 打=False)}
組 = {k: (N.成組詞 | N.倍)[k] for k in 表['組詞接法']}
時間 = 表['時間']

def 選(xs):
    return '(?:' + '|'.join(map(re.escape, sorted(xs, key=len, reverse=True))) + ')'

def 含(q, xs):
    return re.search('\\b' + 選(xs) + '\\b', q, re.I)
量 = f'(?P<n>[0-9]{{1,6}}|{選(數)})'
成組 = re.compile(f'(?<![\\w.,/+$-]){量} +(?P<g>{選(組)})\\b', re.I)
率 = re.compile(f"\\b{選(表['率'])} +(?P<u>{選(時間)})\\b", re.I)
期 = re.compile(f"\\b(?P<p>{選(表['期間'])}) +{量} +(?P<t>{選([*時間, *時間.values(), *表['工作週']])})\\b", re.I)
_打 = 'dozens?'
_問幾打 = re.compile(f'\\bhow many (?:(?:more|fewer|less) )?(?P<打>{_打}(?: of)? )(?P<x>[a-z]+)\\b[^.?!]*\\?$', re.I)

def 用打來數(q):
    問 = _問幾打.search(q)
    if not 問:
        return None
    x, 改 = (re.escape(問['x']), [(問.start('打'), 問.end('打'), 問['打'], '')])
    身 = q[:max(q.rfind('. ', 0, 問.start()), 0)]
    問頭 = q[len(身):問.start('打')] + q[問.end('打'):]
    if not 身 or re.search('\\d', 問頭) or 含(身 + '.', ['each', 'per', 'every', 'half', 'quarter', 'third', 'score', 'pair', 'pairs', 'percent']) or re.search('[$%/]|\\d[.,]\\d', 身):
        return None
    for m in re.finditer(f"\\b(?:\\d+|{選([k for k in 數 if k not in ('a', 'an')])}|an?(?= dozen\\b))\\b", 身, re.I):
        n, 尾 = (int(m[0]) if m[0].isdigit() else 數.get(m[0].lower(), 1), 身[m.end():])
        if (t := re.match(f' {_打}(?: of)?(?= )(?! (?:and|or)\\b)', 尾, re.I)):
            改.append((m.start(), m.end() + t.end(), m[0] + t[0], str(n)))
        elif re.match(' times\\b', 尾):
            continue
        elif re.match(f' (?:more |fewer |less )?{x}\\b', 尾, re.I) and n % N.倍['dozen'] == 0:
            改.append((m.start(), m.end(), m[0], str(n // N.倍['dozen'])))
        else:
            return None
    出 = q
    for a, b, _, 新 in sorted(改, reverse=True):
        出 = 出[:a] + 新 + 出[b:]
    return (出, sorted(改)) if len(改) > 1 else None

def 正規(q):
    if (打 := 用打來數(q)):
        return 打
    改 = []

    def 記(m, 新):
        a, b = (m.start('n'), m.end())
        if 新 != q[a:b]:
            改.append((a, b, q[a:b], 新))
    if not 含(q, 表['保留組別']) and (not re.search('[=/]|\\d[.,-]\\d', q)):
        for m in 成組.finditer(q):
            n, g = (m['n'].lower(), m['g'].lower())
            if re.search(f'\\b(?:{選(數)}|\\d+) +$', q[:m.start()], re.I):
                continue
            尾 = q[m.end():]
            if g == 表['追加'] and re.match(f" +{選([表['增量']])}(?=[.?!,]|$)", 尾, re.I):
                if n in N.冠:
                    記(m, str(組[g]))
                continue
            接 = 表['組詞接法'][g]
            可接 = 表['雙件'] if g in 表['雙件詞'] else 表['可數']
            if g == 表['計分'] and n not in N.冠:
                continue
            後 = re.match((' +' + re.escape(接) if 接 else '') + f' +{選(可接)}\\b', 尾, re.I)
            if 後:
                v = int(n) if n.isdigit() else 數[n]
                a, b = (m.start(), m.end() + 後[0].rfind(' '))
                改.append((a, b, q[a:b], str(v * 組[g])))
    rs, ts = (list(率.finditer(q)), list(期.finditer(q)))
    rs = [r for r in rs if not any((t.start() <= r.start() < t.end() for t in ts))]
    工作率 = list(re.finditer('\\b' + 選(表['每工作日']) + '\\b', q, re.I))
    if len(工作率) == len(ts) == 1 and (not rs) and (not 含(q, 表['歧義'])) and (not re.search('[=/]|\\d[.,-]\\d', q)):
        r, m = (工作率[0], ts[0])
        if r.end() <= m.start() and (not q[r.end():m.start()].strip()) and (m[0].lower() in 表['單週']) and re.search('\\b\\d+ +[a-z]+ +$', q[:r.start()], re.I):
            改.append((r.start(), r.end(), r[0], r[0].split()[0] + ' ' + 表['日']))
            記(m, str(表['工作日數']) + ' ' + 時間[表['日']])
    if len(ts) == len(rs) == 1 and (not 含(q, 表['歧義'])) and (not re.search('[=/]|\\d[.,-]\\d', q)):
        r, m = (rs[0], ts[0])
        u, t, n = (r['u'].lower(), m['t'].lower(), m['n'].lower())
        間 = q[r.end():m.start()].strip()
        if 間 and (not (re.match('[.] +' + 選(表['問句']) + '\\b', 間, re.I) and (not re.search('[.?!0-9]', 間[1:])))):
            return (q, [])
        if r.end() <= m.start() and re.search('\\b\\d+ +[a-z]+ +$', q[:r.start()], re.I):
            v = int(n) if n.isdigit() else 數[n]
            s = next((k for k, p in 時間.items() if t in (k, p)), None)
            if t in 表['工作週'] and u == 表['日']:
                k = 表['工作日數']
            elif s == u:
                k = 1
            elif [s, u] in 表['可換']:
                k = U.倍(s, u, 題內=q, 根=lambda w: next((a for a, b in 時間.items() if w.lower() == b), w.lower()))
            else:
                k = None
            if k and int(k) == k and (v > 0):
                total = v * int(k)
                記(m, f'{total} {(時間[u] if total != 1 else u)}')
    out = q
    for a, b, old, new in sorted(改, reverse=True):
        out = out[:a] + new + out[b:]
    return (out, sorted(改))
