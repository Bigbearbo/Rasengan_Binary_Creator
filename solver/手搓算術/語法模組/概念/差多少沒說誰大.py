# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 單位換算
import 文法部件
import 螺旋語 as 語
import 詞形
import 題文正規
from 年齡的說法 import 差的字
_陪字 = {'have', 'be', 'number', 'amount'}
_長, _重 = ({單位換算.單位(x).dim for x in 們} for 們 in (('inch', 'meter'), ('pound', 'gram')))

@lru_cache(None)
def _量() -> dict:
    return json.loads(Path(__file__).with_name('..').joinpath('哪一個比較.json').resolve().read_text(encoding='utf-8'))['量']

def _哪種量(字: str) -> str:
    們 = [量 for 量, t in _量().items() if 量 not in ('裝', '年紀') and any((re.search(t['問'], w) or w in (*t['大'], *t['小']) for w in {字, 詞形.單(字) or 字}))]
    return 們[0] if len(們) == 1 else ''

def _誰大(句: str) -> 'dict | None':
    from 基本 import 讀
    行 = 讀(句)
    角, 字, 詞 = (語.取欄(行, '角'), 語.取欄(行, '字'), {d['號']: d for d in 語.取欄(行, '詞')})
    比 = [r for r in 角 if r['角色'] == '比' and r['誰'] in 詞]
    主 = [r for r in 角 if r['角色'] == '主' and r['誰'] in 詞 and 比 and (r['號'] == 比[0]['號'])]
    數 = [n for n in 語.取欄(行, '數') if n['怎麼跟'] not in ('編號',) and n['原字'].lower() not in ('a', 'an')]
    if len(比) != 1 or len(主) != 1 or len(語.取欄(行, '動')) != 1:
        return None
    動 = 語.取欄(行, '動')[0]
    比較 = [d for d in 字 if d['級'] == '比較']
    受 = [詞[r['誰']] for r in 角 if r['角色'] == '受' and r['誰'] in 詞]
    名 = [{詞[x['誰']]['原字'].lower(), *(m['修'].lower() for m in 語.取欄(行, '修') if m['號'] == x['誰'])} for x in (主[0], 比[0])]
    種 = '' if 受 else _哪種量(比較[0]['原字']) or _哪種量(動['原字']) if 比較 else ''
    if len(比較) == 1 and (not 數) and (種 or 受):
        位 = int(比較[0]['位'])
        return dict(名=名, 種=種, 物=受[0]['原形'] if 受 else '', 放=lambda n: f'{句[:位]}{n} {句[位:]}', 留=False)
    if len(數) == 1 and 數[0]['怎麼跟'] == '倍' and 數[0]['值'].isdigit() and 受 and (數[0]['跟'] == 受[0]['號']):
        位, 後 = (int(數[0]['位']), max((int(d['位']) for d in 字 if d['原字'] == 'as')))
        return dict(名=名, 種='', 物=受[0]['原形'], 放=lambda n: f"{句[:位]}{n} more {受[0]['原字']} than {句[後 + 3:]}", 留=True)
    return None

def _差幾多(句: str, 誰: dict) -> str:
    from 基本 import 讀
    行 = 讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    數 = [n for n in 語.取欄(行, '數') if n['值'].isdigit() and n['原字'].lower() not in ('a', 'an')]
    們 = [*詞.values(), *語.取欄(行, '動'), *語.取欄(行, '字')]
    if len(數) != 1 or not {d['原字'].lower() for d in 們} & 差的字:
        return ''
    單 = 詞.get(數[0]['跟']) if 數[0]['怎麼跟'] == '幾個' else None
    兩邊 = 誰['名'][0] | 誰['名'][1]
    餘 = [d for d in 們 if d is not 單 and (not d['原字'].isdigit()) and (not {d['原字'].lower(), d['原形'].lower()} & (_陪字 | 差的字 | 兩邊 | {誰['物']}))]
    人 = [d['原字'].lower() for d in 詞.values() if d['原字'][:1].isupper()]
    if 人 and (not all((名 & {*人} for 名 in 誰['名']))) or (餘 and (not 誰['種'])) or any((_哪種量(d['原字'].lower()) != 誰['種'] for d in 餘)):
        return ''
    是錢 = 單 is not None and '錢' in 文法部件.型別(單['原形'])
    量 = 單位換算.單位(單['原字']) if 單 else None
    對 = {'錢': 是錢, '長度': bool(量) and 量.dim in _長, '重量': bool(量) and 量.dim in _重, '': 單 is None or 單['原形'] == 誰['物']}[誰['種']]
    if not 對:
        return ''
    return 數[0]['原字'] if not 誰['種'] or 數[0]['原字'].startswith('$') else f"{數[0]['原字']} {單['原字']}"

def 照題(題: str) -> str:
    if not 題.isascii() or not re.search(f"(?i)\\b(?:{'|'.join(差的字)})\\b", 題) or (not re.search('\\b(?:than|as)\\b', 題)):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    大們 = [(i, d) for i, x in enumerate(身) if (d := _誰大(x))]
    if len(大們) != 1:
        return 題
    i, 誰 = 大們[0]
    差們 = [(k, n) for k, x in enumerate(身) if k != i and (n := _差幾多(x, 誰))]
    if len(差們) != 1:
        return 題
    k, 數 = 差們[0]
    新 = 誰['放'](數)
    身[i] = f'{身[i]} {新}' if 誰['留'] else 新
    return ' '.join([x for j, x in enumerate(身) if j != k] + [問])
