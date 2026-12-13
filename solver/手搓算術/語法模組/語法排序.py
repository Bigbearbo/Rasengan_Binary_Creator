# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent
清單檔 = HERE / '積木架構' / '語法插件清單_v0.md'
白板檔 = HERE.parents[2] / '白板' / '專案原則白板.md'
_保底 = {'N03': ('詞彙 apiece', 80), 'N12': ('數字詞→阿拉伯', 100), 'N13': ('N dollars→$N', 100), 'N14': ('分數連字號', 90), 'N15': ('比較 倍數 the number of', 90), 'C02': ('容器 A Y has N Z with M X each', 80), 'C09': ('單價 cost $N', 80)}
_保底詞組 = ['and then', 'after that', 'as well as', 'more than']

@lru_cache(maxsize=1)
def 清單():
    out = {}
    try:
        for line in 清單檔.read_text(encoding='utf-8').splitlines():
            c = [x.strip() for x in line.strip().strip('|').split('|')]
            if len(c) >= 8 and re.fullmatch('[NC]\\d\\d', c[0]):
                m = re.match('(\\d+)', c[-1])
                out[c[0]] = (c[1], c[-2], int(m.group(1)) if m else None)
    except OSError:
        pass
    for k, (n, s) in _保底.items():
        out.setdefault(k, (n, '黏', s))
    return out

@lru_cache(maxsize=1)
def 固定詞組():
    try:
        for line in 白板檔.read_text(encoding='utf-8').splitlines():
            if '≥100' in line and '`' in line:
                ws = list(dict.fromkeys((w for w in re.findall('`([^`]+)`', line) if re.fullmatch('[a-z]+(?: [a-z]+)+', w))))
                if ws:
                    return ws
    except OSError:
        pass
    return list(_保底詞組)

def 分(編號):
    r = 清單().get(編號)
    return r[2] if r and r[2] is not None else _保底.get(編號, ('', 0))[1]
_虛 = '(?!(?:of|and|or|to|than|more|fewer|less|times|as|for|from|in|on|at|with|by|the|is|are|was|were|each|per|a|an|every)\\b)'
_量 = '(?:\\$\\d[\\d,]*(?:\\.\\d+)?|\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?%?)(?: (?:dozen|hundred|thousand))?(?:[ -]' + _虛 + '[a-z]+(?:-[a-z]+)?){0,1}'
_分倍 = '(?:half|twice|double|triple|thrice|a quarter|a third|\\d+/\\d+|\\d+(?:\\.\\d+)? times)'
_樣式 = [('N13', re.compile(_量)), ('N15', re.compile(_分倍 + ' (?:as (?:many|much)(?: [a-z]+)? as|of(?: the| his| her| their)?)\\b')), ('N14', re.compile('\\b\\d+/\\d+ of\\b')), ('C09', re.compile(_量 + ' (?:per|each|every|apiece|an?(?= (?:day|week|month|year|hour|minute|pound|person|piece|night|gallon|mile|kg|dozen)\\b))(?: [a-z]+)?')), ('N03', re.compile('\\b(?:apiece|per [a-z]+)\\b'))]

def 鎖定(句):
    s = 句
    塊 = []
    for w in 固定詞組():
        for m in re.finditer('\\b' + re.escape(w) + '\\b', s, flags=re.I):
            塊.append([m.start(), m.end(), 100, '固定詞組'])
    for 編號, pat in _樣式:
        for m in pat.finditer(s):
            if m.end() > m.start() and m.group(0).strip():
                a, b = (m.start(), m.end())
                while b > a and s[b - 1] in ' .,?!':
                    b -= 1
                塊.append([a, b, 分(編號), 編號])
    塊.sort(key=lambda x: (x[0], -x[1]))
    併 = []
    for a, b, p, n in 塊:
        if 併 and a < 併[-1][1]:
            x = 併[-1]
            x[1] = max(x[1], b)
            x[2] = max(x[2], p)
            if n not in x[3].split('+'):
                x[3] += '+' + n
        else:
            併.append([a, b, p, n])
    out = [(s[a:b], p, n) for a, b, p, n in 併]
    return sorted(out, key=lambda x: -x[1])

def 守鎖(舊, 新, 門檻=80):
    for 片, p, n in 鎖定(舊):
        if p >= 門檻 and 新.count(片) < 舊.count(片):
            return f'拆到鎖定塊〔{片}〕（{n}，{p}）'
    return None

def 套用(句, 規則, 名='', 門檻=80):
    新 = 規則(句)
    if 新 == 句:
        return (句, None)
    因 = 守鎖(句, 新, 門檻)
    return (句, f'{名}：{因}') if 因 else (新, None)
if __name__ == '__main__':
    錯 = 0
    例 = 'The cost is 12 dollars per craft.'
    塊 = 鎖定(例)
    print(例, '→', 塊)
    錯 += not any((片 == '12 dollars per craft' for 片, _, _ in 塊))
    新, 因 = 套用(例, lambda s: re.sub(' per craft', '', s), '正規句清理')
    print('刪 per →', 新, '｜', 因)
    錯 += 新 != 例
    新, 因 = 套用('Evan has 12 dollars in his class.', lambda s: s.replace(' in his class', ''), '範圍')
    print('搬範圍 →', 新, '｜', 因)
    錯 += 因 is not None
    for s in ['She ate half of the 20 cookies, and then gave 3 to her brother.', 'Leila has twice as many viewers as Voltaire.', 'Apples cost $3 a pound.', 'Chocolate doughnuts are $2 each.', 'Carrie works 35 hours per week.']:
        print(s, '→', 鎖定(s))
    print('清單讀到', len(清單()), '條；固定詞組', 固定詞組())
    print('錯', 錯)
    raise SystemExit(1 if 錯 else 0)
