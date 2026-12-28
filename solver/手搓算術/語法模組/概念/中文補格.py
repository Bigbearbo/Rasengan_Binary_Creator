# -*- coding: utf-8 -*-
from __future__ import annotations
from functools import lru_cache
import 螺旋語 as 語
_放東西的 = ('容器', '地方', '家具', '車')
_又 = {'又', '再', '多'}

@lru_cache(None)
def 短名(名: str) -> str:
    from 基本.中文 import 詞庫
    if len(名) < 2 or not 名.endswith('子'):
        return 名
    長, 短 = (詞庫.查(名).get('型別'), 詞庫.查(名[:-1]).get('型別'))
    return 名[:-1] if 短 and 長 == 短 and set(長) & set(_放東西的) else 名

def _放回東西(基本們: list) -> list:
    from 基本.中文 import 詞庫
    物們 = {d['原形']: d for 行們 in 基本們 for d in 語.取欄(行們, '詞') if d['型別'] not in ('人', '時間', '錢', '度量', '地方', '家具')}
    出 = []
    for 行們 in 基本們:
        新 = []
        for x in 行們:
            if 語.種類(x) == '代' and (d := 語.拆(x)[1])['線索'].startswith('量詞 '):
                量 = d['線索'].split()[-1]
                用過 = {n for 行 in 基本們 for m in 語.取欄(行, '修') if m['寫的'] == '量詞' and m['修'] == 量 for n in [next((w['原形'] for w in 語.取欄(行, '詞') if w['號'] == m['號']), '')] if n in 物們}
                中 = 用過 or {n for n in 物們 if 詞庫.數得了(量, n) == '是'}
                if len(中) == 1:
                    w = 物們[next(iter(中))]
                    x = 語.行('詞', *{**w, '號': d['號'], '位': d['位'], '寫的': '放回東西'}.values())
            新.append(x)
        出.append(新)
    return 出

def _一句(行們: list, 說過: set) -> list:
    取 = lambda 種: 語.取欄(行們, 種)
    數 = {}
    for n in 取('數'):
        數.setdefault(n['跟'], []).append(n)
    人名 = {x.split(語.格式()['分隔'])[2] for x in 行們 if 語.種類(x) == '字' and '人名' in x.split(語.格式()['分隔'])}
    都 = {m['號'] for m in 取('修') if m['修'] == '都'}
    又們 = {m['號'] for m in 取('修') if m['修'] in _又}
    做的 = {}
    for r in 取('角'):
        做的.setdefault(r['誰'], set()).add(r['號'])
    出, 提 = ([], [])
    for x in 行們:
        種 = 語.種類(x)
        if 種 == '修' and 語.拆(x)[1]['寫的'] == '量詞':
            continue
        if 種 == '動' and (d := 語.拆(x)[1])['情形'] == '沒說':
            x = 語.行('動', *{**d, '情形': '發生'}.values())
        if 種 == '詞':
            d = 語.拆(x)[1]
            h, 原 = (d['號'], 短名(d['原形']))
            有 = 數.get(h, [])
            幾 = next((int(n['值']) for n in 有 if n['值'].isdigit() and n['怎麼跟'] == '幾個'), None)
            名字 = d['原字'] in 人名 and d['型別'] == '人'
            單 = '單' if 名字 or 幾 == 1 or (幾 is None and (not 有) and (d['型別'] in _放東西的)) else '多' if 幾 is not None or any((n['值'] == 'x' for n in 有)) else d['單複']
            x = 語.行('詞', *{**d, '單複': 單, '原形': 原}.values())
            怎 = '名字' if 名字 else '問的' if any((n['值'] == 'x' for n in 有)) else '每一個' if any((n['值'] == 'each' for n in 有)) else '前面的' if 幾 is not None and 原 in 說過 and 做的.get(h, set()) & 都 else '新的' if 幾 is not None else '前面的' if 原 in 說過 or d['型別'] in _放東西的 else '沒說'
            提.append(語.行('提到', h, 怎, d['原字'], d['位'], '補格'))
            if 做的.get(h, set()) & 又們 and 幾 is not None:
                提.append(語.行('用處', h, '又一份', '又', d['位'], '補格'))
        出.append(x)
    說過 |= {短名(d['原形']) for d in 取('詞')}
    return 出 + 提

def _那裡有(行們: list) -> list:
    動, 角 = (語.取欄(行們, '動'), 語.取欄(行們, '角'))
    if len(動) != 1 or [c['類'] for c in 語.取欄(行們, '類')] != ['有'] or [(r['角色'], r['誰'] == '空') for r in 角 if r['角色'] not in ('內', '剩')] not in ([('主', True), ('受', False)], [('受', False), ('主', True)]):
        return 行們
    出 = []
    for x in 行們:
        種, d = (語.種類(x), 語.拆(x)[1])
        if 種 == '角' and d['角色'] in ('主', '受'):
            x = 語.改(x, 依據='沒寫在哪' if d['角色'] == '主' else '那裡有', 寫的='那裡有')
        elif 種 == '類':
            x = 語.改(x, 類='是')
        出.append(x)
    return [*出, 語.行('當', 動[0]['號'], 'have', '那裡有', '那裡有')]

def 補(基本們: list) -> list:
    說過: set = set()
    頭 = _那裡有(list(基本們[0])) if 基本們 else []
    沒主人 = any((r['依據'] == '沒寫在哪' for r in 語.取欄(頭, '角')))
    基本們 = [頭 if i == 0 else _那裡有(list(x)) if 沒主人 and i == len(基本們) - 1 and any((r['角色'] == '剩' for r in 語.取欄(x, '角'))) else x for i, x in enumerate(基本們)]
    return [_一句(list(x), 說過) for x in _放回東西(基本們)]
