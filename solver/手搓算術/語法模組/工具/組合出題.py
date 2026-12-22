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
    k = repr(list(欄.items()))
    if k not in _組表:
        組們 = list(itertools.product(*欄.values()))
        random.Random(k).shuffle(組們)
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

def 買賣(i, r):
    件 = _組(i, {'問': ['How', 'What', 'Find'], '量': ['單件', '多件'], '動詞': ['一般', '正式'], '向': ['利', '虧', '反利', '反虧', '減少']})
    名 = r.choice(詞['名'])
    他 = 詞['他'].get(名, 'he')
    d = {'名': 名, '他': 他, '他H': 他.capitalize(), '所': {'he': 'his', 'she': 'her'}[他], '物': r.choice(詞['物']), '件': r.choice(詞['買賣']['件'])}
    向 = 件['向']
    if 向 == '減少':
        件['量'] = 件['動詞'] = '-'
        d.update(n1=r.randint(20, 90))
        d['n2'] = r.randint(3, d['n1'] - 5)
        return (f"{_填(詞['買賣']['減少']['句'], d)} {_填(詞['買賣']['減少']['問'][件['問']], d)}", d['n2'], 件)
    賺 = 向 in ('利', '反虧')
    if 件['量'] == '單件':
        a, b = (r.randint(10, 200), r.randint(3, 60))
        d.update(n1=a, n2=a + b if 賺 else a - b if a > b + 2 else a + b)
        if not 賺 and a <= b + 2:
            d.update(n1=a + b + 5, n2=a)
        本, 賣 = (d['n1'], d['n2'])
    else:
        k, p, q = (r.randint(3, 30), r.randint(2, 20), r.randint(1, 15))
        d.update(k=k, p1=p if 賺 else p + q, p2=p + q if 賺 else p)
        本, 賣 = (k * d['p1'], k * d['p2'])
    問向 = '利' if 向 in ('利', '反利') else '虧'
    答 = (賣 - 本 if 問向 == '利' else 本 - 賣) if 向 in ('利', '虧') else '拒'
    return (f"{_填(詞['買賣'][件['量']][件['動詞']], d)} {_填(詞['買賣']['問'][問向][件['問']], d)}", 答, 件)
二 = 詞['第二輪']
每組 = 4

def _組事實(名, i, 種子):
    g = i // 每組
    return (g, random.Random(f'{種子}-{名}-組{g}'))

def 指代移轉(i, r, 種子='1221'):
    g, rf = _組事實('指代移轉', i, 種子)
    事件 = ['給', '買'][g % 2]
    名 = rf.choice(詞['名'])
    性 = 詞['他'][名]
    乙 = rf.choice([n for n in 詞['名'] if 詞['他'][n] != 性])
    物, n1 = (rf.choice(詞['物']), rf.randint(20, 90))
    n2 = rf.randint(3, n1 - 5) if 事件 == '給' else rf.randint(3, 40)
    答 = n1 - n2 if 事件 == '給' else n1 + n2
    件 = _組(i, {'問': 問型, '指代': ['重複名', '代名詞', '定指', '所有格'], '省略': ['無', '省名詞', '省主詞'], '動詞': ['一般', '正式']})
    件['事件'], 件['組'] = (事件, f'指代移轉{g}')
    if 件['省略'] == '省主詞':
        件['指代'] = '-'
    if 件['指代'] == '所有格' and 件['省略'] == '省名詞':
        件['省略'] = '無'
    他, 所, _, 定 = 二['指稱'][性]
    主 = {'重複名': 名, '代名詞': 他, '定指': 定, '所有格': 名, '-': 名}[件['指代']]
    d = {'名': 名, '乙': 乙, '物': 物, 'n1': n1, 'n2': n2, '主': 主, '所': 所, **詞['持有']['動詞'][件['動詞']]}
    if 件['省略'] == '省主詞':
        文 = _填(二['指代移轉']['省主詞'][事件], d)
    else:
        s2 = 二['指代移轉']['所有格' if 件['指代'] == '所有格' else '省名詞' if 件['省略'] == '省名詞' else '句'][事件]
        文 = _填('{名} has {n1} {物}.', d) + ' ' + _填(s2, d)
    問名 = {'代名詞': 他, '定指': 定}.get(件['指代'], 名)
    q = 詞['持有']['問'][件['問']].replace('{名}', 問名)
    return (f'{文} {_填(q, d)}', 答, 件)

def 指代對照(i, r, 種子='1221'):
    g = i // 2
    rf = random.Random(f'{種子}-指代對照-組{g}')
    甲 = rf.choice(詞['名'])
    乙 = rf.choice([n for n in 詞['名'] if 詞['他'][n] != 詞['他'][甲]])
    物, n1, n2 = (rf.choice(詞['物']), rf.randint(10, 60), rf.randint(10, 60))
    k = rf.randint(2, min(n1, n2) - 2)
    件 = _組(g, {'指代': ['代名詞', '定指'], '動詞': ['一般', '正式'], '問': 問型})
    件 = dict(件)
    指誰 = ['甲', '乙'][i % 2]
    件.update(組=f'指代對照{g}', 指向=指誰, 省略='-')
    對象 = 甲 if 指誰 == '甲' else 乙
    他, _, _, 定 = 二['指稱'][詞['他'][對象]]
    主 = 他 if 件['指代'] == '代名詞' else 定
    動 = {'一般': 'gives away', '正式': 'donates'}[件['動詞']]
    文 = f'{甲} has {n1} {物}. {乙} has {n2} {物}. {_填(主, {})} {動} {k} {物}. '
    q = _填(詞['持有']['問'][件['問']].replace('{名}', 甲), {'物': 物})
    return (文 + q, n1 - k if 指誰 == '甲' else n1, 件)

def 兩人合計(i, r, 種子='1221'):
    g, rf = _組事實('兩人合計', i, 種子)
    甲, 乙 = rf.sample(詞['名'], 2)
    物, n1, n2 = (rf.choice(詞['物']), rf.randint(5, 60), rf.randint(5, 60))
    件 = _組(i, {'問': 問型, '省略': list(二['兩人合計']['句']), '指代': list(二['兩人合計']['指'])})
    件['組'], 件['動詞'] = (f'兩人合計{g}', '-')
    d = {'甲': 甲, '乙': 乙, '物': 物, 'n1': n1, 'n2': n2}
    d['指'] = 二['兩人合計']['指'][件['指代']].replace('{甲}', 甲).replace('{乙}', 乙)
    return (f"{_填(二['兩人合計']['句'][件['省略']], d)} {_填(二['兩人合計']['問'][件['問']], d)}", n1 + n2, 件)

def 剩餘(i, r, 種子='1221'):
    g, rf = _組事實('剩餘', i, 種子)
    物 = rf.choice(二['剩餘']['物'])
    N = rf.randint(20, 90)
    n = rf.randint(3, N - 3)
    件 = _組(i, {'問': 問型, '其餘': list(二['剩餘']['其餘']), '省略': ['無', '省名詞']})
    件['組'], 件['動詞'] = (f'剩餘{g}', '-')
    d = {'物': 物, 'N': N, 'n': n}
    d['其餘'] = 二['剩餘']['其餘'][件['其餘']].replace('{物}', 物)
    return (f"{_填('A box holds {N} {物}.', d)} {_填(二['剩餘']['句'][件['省略']], d)} {_填(二['剩餘']['問'][件['問']], d)}", N - n, 件)

def 圖形省略(i, r, 種子='1221'):
    g, rf = _組事實('圖形省略', i, 種子)
    u = rf.choice(['meters', 'centimeters', 'inches', 'feet'])
    if g % 2 == 0:
        l, w = (rf.randint(3, 20), rf.randint(2, 15))
        件 = _組(i, {'問': 問型, '說法': list(二['圖形省略']['長方'])})
        件['型'] = '長方面積'
        d = {'l': l, 'w': w, 'u': u}
        文 = f"{_填(二['圖形省略']['長方'][件['說法']], d)} {_填(二['圖形省略']['長方問'][件['問']], d)}"
        答 = l * w
    else:
        s = rf.randint(3, 25)
        件 = _組(i, {'問': 問型, '說法': list(二['圖形省略']['邊和'])})
        件['型'] = '邊和周長'
        d = {'t': 3 * s, 'u': u}
        文 = f"{_填(二['圖形省略']['邊和'][件['說法']], d)} {_填(二['圖形省略']['邊和問'][件['問']], d)}"
        答 = 4 * s
    件['組'], 件['動詞'] = (f'圖形省略{g}', '-')
    return (文, 答, 件)

def 時長相加(i, r, 種子='1222'):
    g, rf = _組事實('時長相加', i, 種子)
    T = 詞['時長相加']
    甲, 乙 = rf.sample(詞['名'], 2)
    v3, v1, v2, ving = rf.choice(T['活動'])
    n = rf.randint(5, 55)
    件 = _組(i, {'問': 問型, '說法': list(T['句']), '時長1': list(T['時長1']), '做者': ['同人', '換人']})
    if 件['說法'] != '完整':
        件['做者'] = '同人'
    件['組'], 件['動詞'] = (f'時長相加{g}', '-')
    t1 = 件['時長1']
    d = {'甲': 甲, 't1': t1, 'n': n, 'v3': v3, 'v3b': v3, 'v1': v1, 'v2': v2, 'v_ing': ving, '做者': 甲 if 件['做者'] == '同人' else 乙}
    文 = f"{_填(T['句'][件['說法']], d)} {_填(T['問'][件['問']], d)}"
    答 = T['時長1'][t1] + (n if 件['做者'] == '同人' else 0)
    件['型'] = '同人相加' if 件['做者'] == '同人' else '換人不加'
    return (文, 答, 件)

def 概念組合(i, r, 種子='1222'):
    g, rf = _組事實('概念組合', i, 種子)
    T = 詞['概念組合']
    S = T['句']
    型們 = ['正方面積百分', '比後移轉', '子集百分', '正方繞周', '水槽排空', '平均移轉']
    型 = 型們[g % len(型們)]
    問們 = list(S[型 + '問'])
    件 = _組(i, {'問型': 問們, '干擾': ['無', '有']})
    名 = rf.choice(詞['名'])
    物 = rf.choice(詞['物'])
    if 型 == '正方面積百分':
        s, p, c = (rf.choice([4, 6, 8, 10, 12, 14, 16, 18, 20]), rf.choice([25, 50, 75]), rf.choice(T['顏色']))
        K = rf.choice([2, 3])
        說 = '邊和' if g // len(型們) % 2 == 0 else '給邊'
        d = {'K詞': T['邊數詞'][str(K)], 'T': K * s, 's': s, 'u': 'inches', 'p': p, 'c': c}
        身 = _填(S[型][說], d)
        塗 = F(p, 100) * s * s
        答 = 塗 if 件['問型'].startswith('塗') else s * s - 塗
        件['說法'] = 說
    elif 型 == '比後移轉':
        A, B = rf.sample([n for n in 詞['名'] if 詞['他'].get(n) == 'she'], 2)
        a, b = rf.choice([(1, 2), (2, 3), (3, 5), (1, 3), (3, 4)])
        k = rf.choice([2, 3, 4, 5])
        N = (a + b) * k * rf.randint(2, 12)
        d = {'N': N, 'A': A, 'B': B, 'a': a, 'b': b, 'k詞': T['分數詞'][str(k)], 'A她': 'her'}
        身 = _填(S[型], d)
        甲, 乙 = (F(N * a, a + b), F(N * b, a + b))
        答 = 乙 + 甲 / k if 件['問型'] == '收方' else 甲 - 甲 / k
        d.update({'A': A, 'B': B})
    elif 型 == '子集百分':
        p1, p2 = (rf.choice([20, 40, 50, 60, 80]), rf.choice([10, 20, 25, 50]))
        N = 100 * rf.randint(2, 12)
        身 = _填(S[型], {'N': N, 'p1': p1, 'p2': p2})
        男 = F(N * p1, 100)
        答 = 男 * F(p2, 100) if 件['問型'] == '參加' else 男 - 男 * F(p2, 100)
    elif 型 == '正方繞周':
        v = rf.choice([1, 2, 3, 4])
        s = v * rf.randint(2, 15)
        身 = _填(S[型], {'A2': s * s, '名': 名, 'v': v})
        答 = F(4 * s, v)
    elif 型 == '水槽排空':
        p, r_ = (rf.choice([25, 50, 75]), rf.choice([2, 3, 5, 6]))
        C = 4 * r_ * rf.randint(2, 10)
        身 = _填(S[型], {'C': C, 'p': p, 'r': r_})
        答 = F(C * p, 100) / r_
    else:
        M, t = (rf.randint(20, 90), rf.randint(2, 15))
        身 = _填(S[型], {'M': M, 't': t})
        答 = M if 件['問型'] == '新平均' else 3 * M
    if 件['干擾'] == '有':
        干 = _填(T['干擾'][型], {'名': 名, 'n': rf.randint(3, 40), '物': 物})
        身 = f'{身} {干}'
    問 = _填(S[型 + '問'][件['問型']], {'u': 'inches', 'c': locals().get('c', ''), **({'A': d['A'], 'B': d['B']} if 型 == '比後移轉' else {})})
    件['組'], 件['動詞'], 件['型'] = (f'概念組合{g}', '-', 型)
    答 = 答.numerator if isinstance(答, F) and 答.denominator == 1 else 答
    return (f'{身} {問}', 答, 件)
情境們 = {'持有祈使': 持有, '將來問句': 將來, '圖形反解': 圖形, '問句單位': 單位問, '買賣': 買賣, '指代移轉': 指代移轉, '指代對照': 指代對照, '兩人合計': 兩人合計, '剩餘': 剩餘, '圖形省略': 圖形省略, '時長相加': 時長相加, '概念組合': 概念組合}
第二輪 = {'指代移轉', '指代對照', '兩人合計', '剩餘', '圖形省略', '時長相加', '概念組合'}
題族 = {k: v for k, v in 詞['題族'].items() if k != '說明'}

def _選(輪, 族=None):
    if 族:
        if 族 not in 題族:
            sys.exit(f'沒有題族「{族}」；用 族 列出全部')
        return [題族[族]['情境']]
    return [n for n in 情境們 if 輪 == '全' or (n in 第二輪) == (輪 == '2')]

def 列族():
    for 名, x in 題族.items():
        print(f"{名}｜情境 {x['情境']}｜種子 {x['種子']}｜代表題：{x['代表題']}")

def 出(每型, 種子, 夾, 輪='全', 族=None):
    os.makedirs(夾, exist_ok=True)
    for 名 in _選(輪, 族):
        f = 情境們[名]
        r = random.Random(f'{種子}-{名}')
        題, 件們 = ([], [])
        for i in range(每型):
            文, 答, 件 = f(i, r, 種子) if 名 in 第二輪 else f(i, r)
            題.append(f'{文}\nAnswer: {答}\n')
            件們.append({'題': 文, '答': 答, **件})
        open(os.path.join(夾, 名 + '.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(題))
        with open(os.path.join(夾, 名 + '.零件.jsonl'), 'w', encoding='utf-8', newline='\n') as w:
            for x in 件們:
                w.write(json.dumps(x, ensure_ascii=False) + '\n')
        print(f'{名}：{len(題)} 題 → {夾}')

def 交叉(夾, 版='主線', 輪='全', 族=None):
    總 = defaultdict(lambda: [0, 0, 0])
    錯們 = []
    組 = defaultdict(list)
    for 名 in _選(輪, 族):
        題檔 = os.path.join(夾, 名 + '.txt')
        結檔 = os.path.join(夾, 名 + f'.結果_{版}.jsonl')
        if not os.path.exists(題檔):
            continue
        out = subprocess.run([sys.executable, '-B', '-X', 'utf8', 驗證, 題檔, '--版', 版, '--出', 結檔], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
        print(out.strip().splitlines()[-1] if out.strip() else f'{名}：驗證.py 沒輸出')
        件們 = [json.loads(l) for l in open(os.path.join(夾, 名 + '.零件.jsonl'), encoding='utf-8')]
        結們 = [json.loads(l) for l in open(結檔, encoding='utf-8')]
        for 件, 結 in zip(件們, 結們):
            v = 結.get('verdict')
            k = 0 if v == '對' else 1 if v == '錯' else 2
            if str(件.get('答')) == '拒':
                k = 0 if v == '拒' or 結.get('answer') in (None, '', 'None') else 1
            總[名, '合計', ''][k] += 1
            for 欄 in ('問', '語態', '動詞', '子句', '事件', '形', '型', '指代', '省略', '其餘', '說法', '指向', '做者', '時長1'):
                if 欄 in 件 and 件[欄] != '-':
                    總[名, 欄, 件[欄]][k] += 1
            if '組' in 件:
                組[名, 件['組']].append(k)
            if k == 1:
                錯們.append((名, 件['題'], 結.get('answer'), 件['答']))
    print('情境｜零件｜值：對／錯／拒')
    for (名, 欄, 值), (a, b, c) in sorted(總.items()):
        print(f'{名}｜{欄}｜{值}：{a}／{b}／{c}')
    按情境 = defaultdict(lambda: [0, 0, 0])
    for (名, _), ks in 組.items():
        按情境[名][0] += 1
        按情境[名][1] += all((k == 0 for k in ks))
        按情境[名][2] += any((k == 1 for k in ks))
    for 名, (n, 全對, 有錯) in sorted(按情境.items()):
        print(f'組｜{名}：{n} 組，整組全對 {全對}（{全對 / n:.0%}），組內有錯 {有錯}（{有錯 / n:.0%}）')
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
    族 = 取('--族', None)
    每型, 種子, 夾 = (int(取('--每型', '40')), 取('--種子', 題族[族]['種子'] if 族 in 題族 else '1221'), 取('--到', 預設夾))
    版, 輪 = (取('--版', '主線'), 取('--輪', '全'))
    if a and a[0] == '出':
        出(每型, 種子, 夾, 輪, 族)
    elif a and a[0] == '交叉':
        交叉(a[1] if len(a) > 1 else 夾, 版, 輪, 族)
    elif a and a[0] == '族':
        列族()
    else:
        print(__doc__)
