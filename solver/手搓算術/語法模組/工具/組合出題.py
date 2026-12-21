# -*- coding: utf-8 -*-
from __future__ import annotations
import itertools
import json
import os
import random
import subprocess
import sys
from collections import defaultdict
from fractions import Fraction as F
這 = os.path.dirname(os.path.abspath(__file__))
詞 = json.load(open(os.path.join(這, '組合出題_詞件.json'), encoding='utf-8'))
問型 = ['How', 'What', 'Find', 'Determine', 'Calculate']
預設夾 = '__internal__/組合出題_1221'
驗證 = os.path.normpath(os.path.join(這, '..', '..', '..', '團隊系統', '驗證.py'))
_組表 = {}

def _組(i, 欄):
    k = tuple(欄)
    if k not in _組表:
        組們 = list(itertools.product(*欄.values()))
        random.Random('|'.join(k)).shuffle(組們)
        _組表[k] = 組們
    件 = dict(zip(欄, _組表[k][i % len(_組表[k])]))
    if '語態' in 件:
        件['子句'] = '分詞' if 件['語態'] == '分詞' else '一般句'
    return 件

def _填(t, d):
    for k, v in d.items():
        t = t.replace('{' + k + '}', str(v))
    assert '{' not in t, t
    return t[0].upper() + t[1:]

def _兩人(r):
    a, b = r.sample(詞['名'], 2)
    return (a, b)

def 持有(i, r):
    件 = _組(i, {'問': 問型, '語態': ['主動', '被動', '分詞'], '動詞': ['一般', '正式'], '事件': ['給', '買']})
    名, 乙 = _兩人(r)
    物 = r.choice(詞['物'])
    n1 = r.randint(20, 90)
    n2 = r.randint(3, n1 - 5) if 件['事件'] == '給' else r.randint(3, 40)
    答 = n1 - n2 if 件['事件'] == '給' else n1 + n2
    d = {'名': 名, '乙': 乙, '物': 物, 'n1': n1, 'n2': n2, **詞['持有']['動詞'][件['動詞']]}
    s1 = _填('{名} has {n1} {物}.', d)
    if 件['子句'] == '分詞':
        s2 = _填(詞['持有']['分詞'][件['事件']], d)
    else:
        s2 = _填(詞['持有']['句'][件['語態']][件['事件']], d)
    q = _填(詞['持有']['問'][件['問']], d)
    return (f'{s1} {s2} {q}', 答, 件)

def 將來(i, r):
    件 = _組(i, {'問': 問型, '語態': ['主動', '被動', '分詞'], '動詞': ['一般', '正式'], '事件': ['給', '買']})
    名, 乙 = _兩人(r)
    物 = r.choice(詞['物'])
    n1 = r.randint(20, 90)
    n2 = r.randint(3, n1 - 5) if 件['事件'] == '給' else r.randint(3, 40)
    答 = n1 - n2 if 件['事件'] == '給' else n1 + n2
    d = {'名': 名, '乙': 乙, '物': 物, 'n1': n1, 'n2': n2, '他': 詞['他'][名], **詞['持有']['動詞'][件['動詞']]}
    s1 = _填('{名} has {n1} {物}.', d)
    前 = 詞['將來']['分詞'][件['事件']] if 件['子句'] == '分詞' else 詞['將來']['條件'][件['語態']][件['事件']]
    問 = 詞['將來']['問'][件['問']]
    s2 = _填(前, d) + ', ' + _填(問, d)[0].lower() + _填(問, d)[1:]
    return (f'{s1} {s2}', 答, 件)

def 圖形(i, r):
    形們 = list(詞['圖形']['形'])
    件 = _組(i, {'問': 問型, '語態': ['主動', '被動', '分詞'], '形': 形們})
    件['動詞'] = '-'
    形 = 件['形']
    規 = 詞['圖形']['形'][形]
    單, 平, 立 = r.choice(詞['圖形']['單位'])
    邊們 = 規['邊']
    求 = r.choice(邊們)
    值 = {e: r.randint(2, 15) for e in 邊們}
    if 規['式'] == 'b*h/2' and 值['base'] * 值['height'] % 2:
        值['base'] += 1
    積 = F(1)
    for e in 邊們:
        積 *= 值[e]
    if 規['式'] == 'b*h/2':
        積 /= 2
    積單 = 立 if 規['積'] == 'volume' else 平
    給 = [f"{('an' if 規['積'] == 'area' else 'a')} {規['積']} of {積} {積單}"] + [f'a {e} of {值[e]} {單}' for e in 邊們 if e != 求]
    給們 = ', '.join(給[:-1]) + ' and ' + 給[-1]
    d = {'形': 形, '給們': 給們, '求': 求, '單': 單}
    s1 = _填(詞['圖形']['分詞'] if 件['子句'] == '分詞' else 詞['圖形']['句'][件['語態']], d)
    q = _填(詞['圖形']['問'][件['問']], d)
    return (f'{s1} {q}', 值[求], 件)

def 單位問(i, r):
    件 = _組(i, {'問': 問型, '語態': ['主動', '被動', '分詞'], '型': ['速率', '容量', '長度'], '動詞': ['一般', '正式']})
    型 = 件['型']
    if 型 != '速率':
        件['動詞'] = '-'
    d = {'車': r.choice(詞['單位問']['車']), '長': r.choice(詞['單位問']['長']), '器': r.choice(詞['單位問']['器'])}
    if 型 == '速率':
        n2 = r.randint(2, 9)
        速 = r.randint(3, 18) * 5
        d.update(n1=速 * n2, n2=n2, **詞['單位問']['走'][件['動詞'] if 件['動詞'] != '-' else '一般'])
        答 = 速
    elif 型 == '容量':
        d['n1'] = r.randint(2, 30)
        答 = d['n1'] * 1000
    else:
        d['n1'] = r.randint(2, 40)
        答 = d['n1'] * 100
    s1 = _填(詞['單位問']['型'][型][件['語態']], d)
    q = _填(詞['單位問']['問'][型][件['問']], d)
    return (f'{s1} {q}', 答, 件)
情境們 = {'持有祈使': 持有, '將來問句': 將來, '圖形反解': 圖形, '問句單位': 單位問}

def 出(每型, 種子, 夾):
    os.makedirs(夾, exist_ok=True)
    for 名, f in 情境們.items():
        r = random.Random(f'{種子}-{名}')
        題, 件們 = ([], [])
        for i in range(每型):
            文, 答, 件 = f(i, r)
            題.append(f'{文}\nAnswer: {答}\n')
            件們.append({'題': 文, '答': 答, **件})
        open(os.path.join(夾, 名 + '.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(題))
        with open(os.path.join(夾, 名 + '.零件.jsonl'), 'w', encoding='utf-8', newline='\n') as w:
            for x in 件們:
                w.write(json.dumps(x, ensure_ascii=False) + '\n')
        print(f'{名}：{len(題)} 題 → {夾}')

def 交叉(夾, 版='主線'):
    總 = defaultdict(lambda: [0, 0, 0])
    錯們 = []
    for 名 in 情境們:
        題檔 = os.path.join(夾, 名 + '.txt')
        結檔 = os.path.join(夾, 名 + '.結果.jsonl')
        if not os.path.exists(題檔):
            continue
        out = subprocess.run([sys.executable, '-B', '-X', 'utf8', 驗證, 題檔, '--版', 版, '--出', 結檔], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
        print(out.strip().splitlines()[-1] if out.strip() else f'{名}：驗證.py 沒輸出')
        件們 = [json.loads(l) for l in open(os.path.join(夾, 名 + '.零件.jsonl'), encoding='utf-8')]
        結們 = [json.loads(l) for l in open(結檔, encoding='utf-8')]
        for 件, 結 in zip(件們, 結們):
            v = 結.get('verdict')
            k = 0 if v == '對' else 1 if v == '錯' else 2
            總[名, '合計', ''][k] += 1
            for 欄 in ('問', '語態', '動詞', '子句', '事件', '形', '型'):
                if 欄 in 件 and 件[欄] != '-':
                    總[名, 欄, 件[欄]][k] += 1
            if k == 1:
                錯們.append((名, 件['題'], 結.get('answer'), 件['答']))
    print('情境｜零件｜值：對／錯／拒')
    for (名, 欄, 值), (a, b, c) in sorted(總.items()):
        print(f'{名}｜{欄}｜{值}：{a}／{b}／{c}')
    for 名, 文, 答, 標 in 錯們:
        print(f'錯 {名}：答 {答} 標 {標}｜{文}')
if __name__ == '__main__':
    a = sys.argv[1:]

    def 取(k, d):
        if k in a:
            i = a.index(k)
            v = a[i + 1]
            del a[i:i + 2]
            return v
        return d
    每型, 種子, 夾 = (int(取('--每型', '40')), 取('--種子', '1221'), 取('--到', 預設夾))
    版 = 取('--版', '主線')
    if a and a[0] == '出':
        出(每型, 種子, 夾)
    elif a and a[0] == '交叉':
        交叉(a[1] if len(a) > 1 else 夾, 版)
    else:
        print(__doc__)
