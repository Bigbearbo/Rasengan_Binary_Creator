# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import re
from fractions import Fraction as F
import 數詞
import 螺旋語 as 語
import 詞形通用
from . import 字條, 比例
from .傳行 import 清憑
_字表 = 比例.字
_有, _全 = ((*_字表['有'], *_字表['問的有']), _字表['全部'])

def 答(題: str, 回條們=()) -> tuple:
    import 基本
    import 題文正規
    from 基本 import 換寫
    題 = 換寫.如果問(題.strip())
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 2:
        return (None, '不歸它', [])
    底 = [基本.讀(x) for x in 句們]
    全 = [比例.讀(x) for x in 底]
    比們 = [(k, d) for k, y in enumerate(全) for d in 語.取欄(y, '比')]
    行們 = [語.改(x, 位=' '.join((f'{w}@{k}' for w in 語.拆(x)[1]['位'].split()))) if 語.種類(x) == '比' else x for k, y in enumerate(全, 1) for x in y]
    if not 比們 and (not 語.取(行們, '不懂')):
        return (None, '不歸它', [])
    if (錯 := 語.取(行們, '不懂')):
        return (None, 錯[0], 行們)
    if len(比們) != 1:
        return (None, '說了兩個比，還不會', 行們)
    k比, d = 比們[0]
    if k比 == len(句們) - 1:
        return (None, '比寫在問句裡，還不會', 行們)
    if len((處 := _幾個地方(底))) > 1:
        return (None, f"講了兩個地方：{'、'.join(sorted(處))}", 行們)
    說他們 = None
    if d['樣'] == '他們':
        說他們, 新 = _他們是誰(底[:k比], len(d['比'].split()))
        if not 新:
            return (None, '他們是哪幾個，前面沒說清楚', 行們)
        d = {**d, **新}
        行們 = [語.改(x, **新) if 語.種類(x) == '比' else x for x in 行們]
    料 = _料(d)
    if d['樣'] == '混':
        return _混好了(句們, 底, k比, 料, 行們)
    料['群'] = _哪一群(底[k比])
    if [x['型別'] for x in 語.取欄(底[k比], '詞') if 比例.名(x, 底[k比]) in 料['種']] == ['人'] * len(料['種']):
        料['型'] = {'人'}
    if (包 := _一種包著另一種(料, 底[k比])):
        return (None, f'{包}：不是分成兩邊，不知道一共是哪一種', 行們)
    定, 用句 = ([], [])
    if d['總'] and 料['樣'] in ('東西', '占全部'):
        詞 = next((x for x in 語.取欄(底[k比], '詞') if 比例.名(x, 底[k比]) == d['物']), None)
        if 詞 is None or _全名(詞, 底[k比], 料) != '全':
            return (None, f"{d['總']} {d['物']} 是不是一共，看不出來", 行們)
        料['物'] = ''
    if d['總']:
        定.append(('全', None, F(d['總'])))
    for k, y in enumerate(底[:-1]):
        if k == k比:
            continue
        if (x := _定(y, 料)):
            定.append(x)
            用句.append(k)
        elif k > k比:
            break
    if not 定 and d['樣'] == '東西':
        from 比例的說法 import 不是合起來的
        for k, y in enumerate(底[:-1]):
            詞們 = {x['號']: x for x in 語.取欄(y, '詞')}
            們 = [詞們[n['跟']]['原形'].lower() for n in 語.取欄(y, '數') if n['跟'] in 詞們 and n['原字'].lower() not in 數詞.冠 and (n['怎麼跟'] == '幾個')]
            if k != k比 and len(們) == 1 and (len(句們) == 3) and (料['樣'] == '東西') and 不是合起來的([' '.join([*x.split()[:-1], 詞形通用.生(x.split()[-1], 'n', '複')]) for x in 料['種']], 們[0]):
                from 事實種類 import 題目沒說
                return (None, 題目沒說(f"{們[0]} 不是 {'、'.join(料['種'])} 合起來的，一共幾個沒說"), 行們)
    if not 定 and d['樣'] == '東西':
        return _混好了(句們, 底, k比, 料, 行們)
    if not 定:
        return (None, '只說了幾比幾，沒說有幾個', 行們)
    份 = _定一份(定, 料)
    if 份 is None:
        return (None, '說的幾個跟比兜不攏', 行們)
    幾 = [份 * b for b in 料['比']]
    if any((v <= 0 or (v.denominator != 1 and (not 料['切得開'])) for v in 幾)):
        return (None, '算出來不是整數個', 行們)
    if 料['總名'] and (別 := _總數裡還有別的(底[:-1], 料)):
        return (None, f"{別} 也是 {料['總名']}，算不算在一共裡，沒說", 行們)
    餘 = [(k, x) for k, x in enumerate(句們[:-1]) if k != k比 and k not in 用句 and (not (k == 說他們 and (not [n for n in 語.取欄(底[k], '數') if n['原字'].lower() not in 數詞.冠])))]
    for k in (*用句, *(k for k, _ in 餘)):
        數們 = [n for n in 語.取欄(底[k], '數') if n['值'] not in ('x', 'every', 'total')]
        if 數們:
            行們.append(語.行('比', d['種們'], d['比'], d['樣'], '', '', ' '.join((n['值'] for n in 數們)), ' '.join((f"{n['位']}@{k + 1}" for n in 數們))))
        行們 += [r for z in 語.取欄(底[k], '疑') for r in 清憑(底[k], z, '算比例')]
    if 料['單位'] and (別單 := _問別種單位(底[-1], 料)):
        from 事實種類 import 題目沒說
        return (None, 題目沒說(f"說的是幾 {料['單位']}，問的是幾 {別單}，怎麼換沒說"), 行們)
    try:
        直 = None if 餘 else _直接(底[-1], 料, 幾)
        轉 = _交出去([x for k, x in 餘 if k < k比], [x for k, x in 餘 if k > k比], 句們[-1], 料, 幾, 字條.夾('比例', 回條們))
    except ValueError as e:
        return (None, str(e), 行們)
    果 = {v for v in (直, 轉) if v is not None}
    if len(果) != 1:
        return (None, '換算好了，後面那幾句還沒人會' if not 果 else '兩條路算得不一樣', 行們)
    return (str(果.pop()), '', 行們)

def _混好了(句們, 底, k比, 料, 行們) -> tuple:
    if 料['樣'] == '東西':
        詞們 = {x['號']: x for x in 語.取欄(底[k比], '詞')}
        處 = [詞們[a['誰']] for a in 語.取欄(底[k比], '角') if a['角色'] == '處' and a['誰'] in 詞們]
        料['物'] = 比例.名(處[0], 底[k比]) if len(處) == 1 and 處[0]['型別'] not in ('一群人', '人', '時間', '容器', '地方') else ''
    if len(句們) > 3 or any((_還說了別的(y) for y in 底)):
        return (None, '混好以後還說了別的事，還不會', 行們)
    說 = [(k, n, x) for k, y in enumerate(底) if k != k比 for n, x in _多少(y, 料)]
    知 = [t for t in 說 if t[1]['值'] != 'x']
    求 = [t for t in 說 if t[1]['值'] == 'x']
    if len(知) != 1 or len(求) != 1 or 求[0][0] != len(底) - 1:
        return (None, '說了哪一種有多少、問的是哪一種，沒讀到', 行們)
    (k, n, (單, 哪)), (_, _, (問單, 問哪)) = (知[0], 求[0])
    if 哪 is None or 問哪 is None:
        return (None, '說的不是混的那幾種', 行們)
    if 單 and (not 問單) and any((x['原形'].lower() == 單 and x['型別'] == '容器' for x in 語.取欄(底[k], '詞'))):
        return (None, f'一個 {單} 裝多少，沒說', 行們)
    if 問單 and 問單 != 單:
        return (None, f"說的是 {單 or '個'}，問的是 {問單}，還不會換", 行們)
    份 = [*料['比'], sum(料['比'])]
    得 = F(n['值']) / 份[哪] * 份[問哪]
    if not 單 and (not 問單) and (得.denominator != 1):
        return (None, '算出來不是整數個', 行們)
    行們.append(語.行('比', '；'.join(料['種']), ' '.join(map(str, 料['比'])), '混', n['值'], 料['物'], n['值'], f"{n['位']}@{k + 1}"))
    for i, y in enumerate(底):
        行們 += [r for z in 語.取欄(y, '疑') for r in 清憑(y, z, '算比例')]
    return (str(得), '', 行們)

def _還說了別的(行們) -> bool:
    return bool(語.取欄(行們, '沒讀')) or any((d['原形'] not in (*_字表['混'], *_字表['問的混'], *_有, 'do', 'want', 'must', 'should') or d['情形'] in ('沒做', '不能') for d in 語.取欄(行們, '動'))) or any((d['原字'].lower() in _字表['問別的'] for d in 語.取欄(行們, '字'))) or any((d['修'].lower() in _字表['問別的'] for d in 語.取欄(行們, '修'))) or any((d['角色'] in ('比', '每', '剩', '時') for d in 語.取欄(行們, '角')))

def _多少(行們, 料) -> list:
    詞們 = {x['號']: x for x in 語.取欄(行們, '詞')}
    出 = []
    for n in 語.取欄(行們, '數'):
        if n['原字'].lower() in 數詞.冠 or n['跟'] not in 詞們:
            continue
        內 = [a['誰'] for a in 語.取欄(行們, '角') if a['號'] == n['跟'] and a['角色'] == '內' and (a['誰'] in 詞們)]
        名 = 比例.名(詞們[內[0] if 內 else n['跟']], 行們)
        哪 = 料['種'].index(名) if 名 in 料['種'] else len(料['種']) if 料['物'] and 名.lower() in (料['物'], 料['物'].split()[-1]) or (料['樣'] == '混' and 名 in _字表['混的通稱']) or (料['樣'] == '東西' and _全名(詞們[內[0] if 內 else n['跟']], 行們, 料)) else None
        出.append((n, (詞們[n['跟']]['原形'].lower() if 內 else '', 哪)) if n['值'] == 'x' or (re.fullmatch('\\d+(?:/\\d+)?', n['值']) and n['怎麼跟'] == '幾個') else (n, ('', None)))
    return 出

def _哪一群(行們) -> str:
    詞們 = {x['號']: x for x in 語.取欄(行們, '詞')}
    們 = {詞們[a['誰']]['原形'].lower() for a in 語.取欄(行們, '角') if a['角色'] == '主' and a['誰'] in 詞們 and (詞們[a['誰']]['型別'] in ('一群人', '組織', '地方'))}
    return 們.pop() if len(們) == 1 else ''

def _他們是誰(底, 幾: int) -> tuple:
    for k, y in reversed([*enumerate(底)]):
        詞們 = {x['號']: x for x in 語.取欄(y, '詞')}
        for n in 語.取欄(y, '數'):
            if n['跟'] in 詞們 and n['值'] == str(幾) and (詞們[n['跟']]['單複'] == '多'):
                return (k, {'樣': '沒名字', '物': 比例.名(詞們[n['跟']], y)})
        受 = sorted({a['誰'] for a in 語.取欄(y, '角') if a['角色'] == '受' and a['誰'] in 詞們}, key=lambda h: int(詞們[h]['位']))
        if len(受) == 幾 and all((詞們[h]['單複'] == '多' for h in 受)):
            return (k, {'樣': '東西', '種們': '；'.join((比例.名(詞們[h], y) for h in 受))})
    return (None, {})

def _在哪(行們) -> set:
    詞們 = {x['號']: x for x in 語.取欄(行們, '詞')}
    數 = [n for n in 語.取欄(行們, '數') if n['跟'] in 詞們]
    出 = {f"{詞們[n['跟']]['原字']} {n['原字']}" for n in 數 if n['怎麼跟'] == '編號'}
    有數 = {n['跟'] for n in 數 if n['原字'].lower() not in 數詞.冠}
    for a in 語.取欄(行們, '角'):
        w = 詞們.get(a['誰'])
        if w and a['誰'] not in 有數 and (a['角色'] == '處' or (a['角色'] == '主' and w['型別'] in ('容器', '地方', '一群人', '組織'))) and (w['原形'].lower() not in _字表['不是地方']) and (w['型別'] not in ('人', '時間')):
            主 = [詞們[b['誰']]['原字'] for b in 語.取欄(行們, '角') if b['號'] == a['誰'] and b['角色'] == '屬' and (b['誰'] in 詞們)]
            出.add(' '.join([*主, 比例.名(w, 行們)]))
    return 出

def _幾個地方(底) -> set:
    全 = {x for y in 底 for x in _在哪(y)}
    return {x for x in 全 if not any((y != x and y.endswith(' ' + x) for y in 全))}

def _料(d) -> dict:
    import 文法部件
    種 = d['種們'].split('；') if d['種們'] else []
    if d['樣'] == '占全部':
        a, b = (int(x) for x in d['比'].split())
        return {**_料({**d, '樣': '東西', '種們': 種[0], '比': f'{a} {b - a}'}), '種': [種[0], '（別的）'], '樣': '占全部'}
    頭 = {x.split()[-1] for x in 種}
    型 = {x for w in 頭 for x in 文法部件.型別(w)} if d['樣'] == '東西' else set()
    物型 = 文法部件.型別(d['物'].split()[-1]) if d['物'] else ()
    return {'種': 種, '比': [F(x) for x in d['比'].split()], '樣': d['樣'], '物': d['物'], '頭': 頭, '型': 型, '切得開': bool(set(物型) & {'錢', '度量'}) or d['物'] in _字表['錢的單位'], '單位': '', '總名': '', '群': ''}

def _是(x: str, y: str) -> bool:
    from 常識 import 集合
    r = 集合.屬於(x, y)
    return r['值'] == 1 and r['方式'] != '部分'

def _一種包著另一種(料, 行們) -> str:
    if 料['樣'] != '東西':
        return ''
    學生 = {比例.名(x, 行們) for x in 語.取欄(行們, '詞') if 'enrollee' in x['屬於'].split()}
    for a in 料['種']:
        for b in 料['種']:
            if a != b and ' ' not in b and (_是(a.split()[-1], b) or (b in 學生 and _是(a.split()[-1], 'child'))):
                return f'{a} 也算 {b}'
    return ''

def _總數裡還有別的(底, 料) -> str:
    for y in 底:
        詞們 = {x['號']: x for x in 語.取欄(y, '詞')}
        for n in 語.取欄(y, '數'):
            if n['原字'].lower() not in 數詞.冠 and n['跟'] in 詞們 and (n['怎麼跟'] == '幾個') and ((名 := 比例.名(詞們[n['跟']], y)) not in (*料['種'], 料['總名'])) and _是(名, 料['總名']):
                return 名
    return ''

def _問別種單位(行們, 料) -> str:
    詞們 = {x['號']: x for x in 語.取欄(行們, '詞')}
    單們 = [詞們[a['號']] for a in 語.取欄(行們, '角') if a['角色'] == '內' and a['號'] in 詞們 and (a['誰'] in 詞們) and (比例.名(詞們[a['誰']], 行們) in 料['種'])]
    return next((x['原形'].lower() for x in 單們 if x['型別'] in ('容器', '度量', '單位') and x['原形'].lower() != 料['單位']), '')

def _是什麼(行們, 號, 料, 單獨=False):
    詞們 = {x['號']: x for x in 語.取欄(行們, '詞')}
    角 = 語.取欄(行們, '角')
    有全 = any((x['原字'].lower() in _全 for x in 語.取欄(行們, '字'))) or any((x['哪種'] == '全部' for x in 語.取欄(行們, '用處')))
    if 料['樣'] not in ('東西', '占全部'):
        人 = [詞們[a['誰']]['原字'] for a in 角 if a['角色'] == '主' and a['誰'] in 詞們]
        if 號 in 詞們 and 比例.名(詞們[號], 行們) in (料['物'], 'money') and (len(人) == 1) and (人[0] in 料['種']):
            return 料['種'].index(人[0])
        return None
    內 = [a['誰'] for a in 角 if a['號'] == 號 and a['角色'] == '內' and (a['誰'] in 詞們)]
    伴 = 內 or [號] if 內 or 單獨 else sorted({a['誰'] for a in 角 if a['角色'] == '受' and a['誰'] in 詞們} | {號})
    名們 = [比例.名(詞們[h], 行們) for h in 伴 if h in 詞們]
    if 內 and 詞們[號]['型別'] in ('容器', '度量', '單位'):
        單 = 詞們[號]['原形'].lower()
        if 料['單位'] not in ('', 單):
            return None
        料['單位'], 料['切得開'] = (單, True)
    if len(名們) == len(料['種']) and set(名們) == set(料['種']):
        return '全' if 有全 else None
    if len(名們) != 1:
        return None
    名 = 名們[0]
    if 名 in 料['種']:
        return 料['種'].index(名)
    return _全名(詞們[伴[0]], 行們, 料)

@functools.lru_cache(None)
def _稱呼() -> dict:
    import json
    from pathlib import Path
    return json.loads((Path(__file__).resolve().parents[1] / '份與整體.json').read_text(encoding='utf-8'))

def _全名(詞, 行們, 料):
    from 常識 import 集合
    名 = 比例.名(詞, 行們)
    if len(料['頭']) == 1 and 名 in 料['頭']:
        return '全'
    if ' ' in 名:
        return None
    if 料['型'] == {'人'} and 'enrollee' in 詞['屬於'].split() and all((集合.屬於(x, 'child')['值'] == 1 for x in 料['頭'])):
        料['總名'] = 名
        return '全'
    稱 = _稱呼()
    if 料['型'] == {'人'} and 名 in 稱['人稱'] and (名 in 稱['通稱'] or (料['群'] and _哪一群(行們) == 料['群'])):
        料['總名'] = 名
        return '全'
    if 名 in 稱['什麼都可能是'] and (any((x['哪種'] == '全部' for x in 語.取欄(行們, '用處'))) or any((x['角色'] == '共' for x in 語.取欄(行們, '角')))):
        return '全'
    是全 = all((集合.屬於(x, 名)['值'] == 1 for x in 料['頭'])) or all((' ' in x and 集合.屬於(x, 名)['值'] == 1 for x in 料['種']))
    料['總名'] = 名 if 是全 else 料['總名']
    return '全' if 是全 else None

def _定(行們, 料):
    數們 = [n for n in 語.取欄(行們, '數') if n['原字'].lower() not in 數詞.冠 and n['值'] != 'total']
    動 = 語.取欄(行們, '動')
    if 料['樣'] == '沒名字':
        return _定數字(行們, 料)
    if 語.取欄(行們, '沒讀'):
        return None
    if (合 := [n for n in 數們 if n['怎麼跟'] == '合起來']):
        詞們 = {x['號']: x for x in 語.取欄(行們, '詞')}
        名們 = {比例.名(詞們[n['跟']], 行們) for n in 合 if n['跟'] in 詞們}
        整 = len(合) == len(數們) and len({n['位'] for n in 合}) == 1 and re.fullmatch('\\d+', 合[0]['值']) and (名們 == {*料['種']})
        return ('全', None, F(合[0]['值'])) if 整 and len(動) == 1 and (動[0]['原形'] in _有) and (動[0]['情形'] in ('發生', '沒說')) else None
    單獨 = False
    if len(數們) == 2 and (not any((a['角色'] == '比' for a in 語.取欄(行們, '角')))):
        數們, 單獨 = (_只有一個算(數們, 行們, 料), True)
    if len(數們) != 1 or not re.fullmatch('\\d+(?:/\\d+)?', 數們[0]['值']) or 數們[0]['怎麼跟'] != '幾個' or (len(動) != 1) or (動[0]['原形'] not in _有) or (動[0]['情形'] not in ('發生', '沒說')):
        return None
    if any((a['角色'] in ('每', '樣', '時', '久') for a in 語.取欄(行們, '角'))) or any((u['哪種'] in ('每一個', '又一份', '不到', '不只', '最少', '最多', '大約') for u in 語.取欄(行們, '用處'))):
        return None
    值, 號 = (F(數們[0]['值']), 數們[0]['跟'])
    比的 = [a['誰'] for a in 語.取欄(行們, '角') if a['角色'] == '比']
    if 比的 or any((u['哪種'] == '比多少' for u in 語.取欄(行們, '用處'))):
        詞們 = {x['號']: x for x in 語.取欄(行們, '詞')}
        字 = {x['原字'].lower() for x in 語.取欄(行們, '字')}
        if len(比的) != 1 or 比的[0] not in 詞們 or 號 not in 詞們 or (料['樣'] != '東西') or (not 字 & {*_字表['比多少']}):
            return None
        甲, 乙 = (比例.名(詞們[號], 行們), 比例.名(詞們[比的[0]], 行們))
        if 甲 not in 料['種'] or 乙 not in 料['種'] or 甲 == 乙:
            return None
        i, j = (料['種'].index(甲), 料['種'].index(乙))
        return ('差', (i, j) if 'more' in 字 else (j, i), 值)
    哪 = _是什麼(行們, 號, 料, 單獨)
    提到 = {名 for x in 語.取欄(行們, '詞') if (名 := 比例.名(x, 行們)) in 料['種']}
    if len(提到) > 1 and 哪 != '全':
        有全 = any((x['原字'].lower() in _全 for x in 語.取欄(行們, '字'))) or any((x['哪種'] == '全部' for x in 語.取欄(行們, '用處')))
        哪 = '全' if 有全 and 提到 == {*料['種']} else None
    return None if 哪 is None else ('全', None, 值) if 哪 == '全' else ('種', 哪, 值)

def _只有一個算(數們, 行們, 料) -> list:
    詞們 = {x['號']: x for x in 語.取欄(行們, '詞')}
    if any((n['跟'] not in 詞們 for n in 數們)):
        return 數們
    名們 = [比例.名(詞們[n['跟']], 行們) for n in 數們]
    算 = [i for i, n in enumerate(數們) if 名們[i] in 料['種'] or _全名(詞們[n['跟']], 行們, 料) == '全']
    if len(算) != 1:
        return 數們
    別 = 名們[1 - 算[0]]
    return 數們 if _是(別, 名們[算[0]]) or any((_是(x, 別) for x in 料['種'])) else [數們[算[0]]]

def _大小(行們, 號):
    修 = {d['修'].lower() for d in 語.取欄(行們, '修') if d['號'] == 號}
    大, 小 = (修 & {*_字表['大的']}, 修 & {*_字表['小的']})
    return ('大' if 大 else '小') if len(修) == 1 and (大 or 小) else ''

def _定數字(行們, 料):
    if (x := 比例.是多少(行們, 比例._合)):
        return ('全', None, F(x[0]['值']))
    if len(料['比']) == 2 and (x := 比例.是多少(行們, _字表['差'])):
        大 = 料['比'].index(max(料['比']))
        return ('差', (大, 1 - 大), F(x[0]['值']))
    for d in 語.取欄(行們, '詞'):
        if 比例._單(d) == 料['物'] and (樣 := _大小(行們, d['號'])) and (x := 比例.是多少(行們, (d['原形'].lower(),))):
            return ('種', 料['比'].index((max if 樣 == '大' else min)(料['比'])), F(x[0]['值']))
    return None

def _定一份(定, 料):
    份們 = set()
    for 種, 哪, 值 in 定:
        if 種 == '差' and 值 == 0 and (料['比'][哪[0]] == 料['比'][哪[1]]):
            continue
        份們.add(_一份((種, 哪, 值), 料))
    return 份們.pop() if len(份們) == 1 else None

def _一份(定, 料):
    種, 哪, 值 = 定
    b = sum(料['比']) if 種 == '全' else 料['比'][哪] if 種 == '種' else 料['比'][哪[0]] - 料['比'][哪[1]]
    return 值 / b if b > 0 else None

def _直接(行們, 料, 幾):
    x們 = [n for n in 語.取欄(行們, '數') if n['值'] in _字表['要問的數']]
    別 = [n for n in 語.取欄(行們, '數') if n['值'] not in _字表['要問的數'] and n['原字'].lower() not in 數詞.冠 and (n['值'] != 'total')]
    動 = [d for d in 語.取欄(行們, '動') if not any((x['值'] == 'number' and a['號'] == d['號'] and (a['角色'] == '受') and (a['誰'] == x['跟']) for x in x們 for a in 語.取欄(行們, '角')))]
    字 = {x['原字'].lower() for x in 語.取欄(行們, '字')}
    if len(x們) != 1 or 別 or any((d['原形'] not in _有 or d['情形'] not in ('發生', '沒說') for d in 動)) or 字 & {*_字表['問別的']} or 語.取(行們, '要'):
        return None
    詞們 = {x['號']: x for x in 語.取欄(行們, '詞')}
    號 = x們[0]['跟']
    if 號 in 詞們 and (詞們[號]['原形'] in _字表['一份'] or (料['樣'] == '沒名字' and 比例._單(詞們[號]) == 料['物'])):
        樣 = _大小(行們, 號)
        return max(幾) if 樣 == '大' else min(幾) if 樣 == '小' else None
    if 料['樣'] == '沒名字':
        return None
    if 號 not in 詞們 and 料['樣'] == '人分' and (料['物'] == 'dollar'):
        人 = [詞們[a['誰']]['原字'] for a in 語.取欄(行們, '角') if a['角色'] == '主' and a['誰'] in 詞們]
        return 幾[料['種'].index(人[0])] if len(人) == 1 and 人[0] in 料['種'] else None
    哪 = _是什麼(行們, 號, 料)
    又 = {料['種'].index(名) for x in 詞們.values() if x['號'] != 號 and (名 := 比例.名(x, 行們)) in 料['種']}
    if 又 and len(料['種']) != len(又):
        return 幾[又.pop()] if 哪 == '全' and len(又) == 1 else None
    return None if 哪 is None else sum(幾) if 哪 == '全' else 幾[哪]

def _多(名: str) -> str:
    import 詞形通用
    *修, 頭 = 名.split()
    return ' '.join([*修, 詞形通用.生(頭, 'n', '複')])

def _交出去(前, 後, 問, 料, 幾, 夾):
    if 料['樣'] in ('沒名字', '占全部'):
        return None
    if 料['樣'] == '人分':
        換 = ' '.join((f"{人} has {v} {_多(料['物'])}." for 人, v in zip(料['種'], 幾)))
        問 = re.sub('\\b(?:get|receive)\\b', 'have', 問)
    else:
        們 = [f'{v} {_寫法(名, 料)}' for 名, v in zip(料['種'], 幾)]
        換 = 'There are ' + (', '.join(們[:-1]) + ' and ' + 們[-1]) + '.'
    return 夾.幾個(' '.join([*前, 換, *後, 問]))

def _寫法(名: str, 料) -> str:
    return f"{_多(料['單位'])} of {名}" if 料['單位'] else _多(名)
