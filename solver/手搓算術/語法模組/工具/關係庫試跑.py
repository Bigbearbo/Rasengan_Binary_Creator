# -*- coding: utf-8 -*-
import sys, os, re, json
from fractions import Fraction as F
M = '__internal__/語法模組'
sys.path.insert(0, M)
os.chdir(M)
import 思考迴圈 as T
import 思考迴圈_翻成交換格式 as 翻
import 因果模擬 as CS
import 關係庫
import 題文正規
詳 = '-v' in sys.argv

def 鐘(h, mi, ap):
    h = int(h) % 12 + (12 if ap.startswith('p') else 0)
    return h * 60 + int(mi or 0)

def 鐘字(v):
    v = int(v) % (24 * 60)
    h, mi = divmod(v, 60)
    ap = 'a.m.' if h < 12 else 'p.m.'
    return f'{h % 12 or 12}:{mi:02d} {ap}'

def 試(q):
    句們 = [s for s in 題文正規.切句(q.strip(), '舊') if s.strip()]
    簿 = 翻._簿(T)
    簿.數格, 簿.問時刻 = ({}, False)
    for i, s in enumerate(句們):
        佔 = []
        for m in re.finditer('\\b(\\d{1,2}):(\\d{2})\\s*([ap])\\.?m\\.?', s, re.I):
            g = 簿.新量名('n')
            簿.量名[g] = F(鐘(m.group(1), m.group(2), m.group(3).lower()))
            簿.數格[i, m.start()] = {'格': g, '值': 簿.量名[g], '文': m.group(0), '物': '時刻分'}
            佔.append((m.start(), m.end()))
        for m in re.finditer('(?<![\\w.:/])\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?(?:/\\d+)?(?![\\w:])', s):
            if any((a <= m.start() < b for a, b in 佔)) or re.match('(?:π|pi)\\s*=', s[max(0, m.start() - 5):m.start()].strip() + '=', re.I):
                continue
            if re.search('(?:π|pi)\\s*=\\s*$|use\\s*$', s[:m.start()], re.I):
                continue
            g = 簿.新量名('n')
            簿.量名[g] = F(m.group(0).lstrip('$').replace(',', ''))
            簿.數格[i, m.start()] = {'格': g, '值': 簿.量名[g], '文': s[m.start():m.start() + 30]}
    缺 = 關係庫.補(簿, 句們)
    _, 表 = 簿.輸出(None)
    if 詳:
        print('   缺:', 缺)
        print('   ' + 表.replace('\n', '\n   '))
    if not 簿.問 or 缺:
        return (None, 缺)
    r = CS.模擬(表)[0]
    if r.get('判') != '答':
        return (None, [r.get('拒因')])
    v = r.get('值')
    return (鐘字(v) if 簿.問時刻 else v, [])

def 等(a, b):
    try:
        return abs(float(F(str(a))) - float(F(str(b)))) < 1e-06
    except Exception:
        return str(a).strip().lower() == str(b).strip().lower()
計 = {'對': 0, '錯': 0, '拒': 0, '該拒而拒': 0}
for l in open(sys.argv[1], encoding='utf-8-sig'):
    if not l.strip():
        continue
    d = json.loads(l)
    try:
        v, 缺 = 試(d['題目'])
    except Exception as e:
        v, 缺 = (None, [f'例外 {type(e).__name__}: {e}'])
    拒 = d.get('應拒')
    判 = ('該拒而拒' if 拒 else '拒') if v is None else '錯' if 拒 else '對' if 等(v, d['標答']) else '錯'
    計[判] += 1
    print(f"{d['題號']} | {判} | {v} | 標 {d.get('標答')} | {'；'.join(map(str, 缺))[:150]}")
print(計)
