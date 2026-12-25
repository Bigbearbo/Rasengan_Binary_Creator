# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
import 數詞
import 螺旋語 as 語
from . import 字條
們 = {'群和份': '概念.試算_群和份', '每個帶幾': '概念.試算_每個帶幾', '份裡每個': '概念.試算_份裡每個', '連乘': '概念.試算_連乘', '夠幾份': '概念.試算_夠幾份', '集合帳': '概念.試算_集合帳', '數和代數': '概念.數和代數', '高低': '概念.算高低', '機率': '概念.算機率', '比例': '概念.算比例', '在裡面': '概念.試算_在裡面', '每第幾個': '概念.每第幾個'}
會寫字條 = {'機率', '比例'}
沒人答 = lambda 條, 表: (None, '沒有總指揮可以問')

def 開著的(值=None) -> tuple:
    import os
    值 = os.environ.get('ZHENGTI_LINGJIAN') if 值 is None else 值
    if 值 is None:
        import 接基本行
        return ('交', 支) if (支 := 接基本行.登記().get('整題零件', {}).get('開')) else ('', None)
    開法, _, 只 = 值.partition(':')
    return (開法, 只.split('、') if 只 else None)

def _底(題: str) -> list:
    import re
    import 基本
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        前們, 問, _ = 接基本行.中文切題(題)
        return [接基本行.基本行(x) for x in (*前們, 問)]
    from . import 英文補格
    from .群和份 import 兩種算一群
    return 英文補格.補([兩種算一群(list(基本.讀(x))) for x in 題文正規.切句(re.sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', 題))])

def 沒人用的字(行: list) -> list:
    from 基本.查 import 字的用處
    提過 = {str(v) for x in 行 if 語.拆(x)[0] not in ('字', '沒讀', '疑') for v in 語.拆(x)[1].values()}
    位們 = {d['位'] for 種 in ('數', '修', '用處', '動', '詞', '代', '提到') for d in 語.取欄(行, 種)}
    倍 = [int(d['位']) + len(d['原字']) for d in 語.取欄(行, '數') if d['怎麼跟'] == '倍' and d['位']]
    位們 |= {d['位'] for d in 語.取欄(行, '字') if any((0 < int(d['位']) - x <= 4 for x in 倍))}
    return [d['原字'] for d in 語.取欄(行, '字') if d['號'] not in 提過 and d['位'] not in 位們 and ('沒說幾個' in 字的用處(d['原字'].lower()))]

def _根(字: str) -> str:
    import 詞形
    w = 字.lower()
    return 詞形.幹(w) or w

def 沒去處(底: list, 名: str, 行們: list) -> str:
    from .傳行 import 桌
    b = 桌(底[:-1])
    b.行 = [(名, 0, r) for r in 行們]
    if (漏 := b.漏的數()):
        return f'第 {漏[0][0]} 句的 {漏[0][1]} 沒有去處'
    用到 = lambda 數行: {str(v) for r in 行們 if 數行 or 語.拆(r)[0] != '數' for 欄, v in 語.拆(r)[1].items() if 欄 not in ('句', '號', '數位')}
    if (沒用 := [d['原字'] for d in 語.取欄(底[-1], '數') if d['怎麼跟'] in ('幾個', '其中') and d['值'][:1].isdigit() and (d['值'] not in 用到(d['怎麼跟'] == '幾個')) and (d['原字'].lower() not in 數詞.冠)]):
        return f'問句的 {沒用[0]} 沒有去處'
    號 = lambda 行: {d['原字'] for d in 語.取欄(行, '數') if d['怎麼跟'] == '編號'}
    if (別號 := (號(底[-1]) - set().union(*map(號, 底[:-1])))):
        return f"問的是 {'、'.join(sorted(別號))}，前面沒說過"
    認了 = {_根(w) for r in 行們 for x in 語.拆(r)[1].values() for w in str(x).replace('_', ' ').split()}
    扣 = {語.拆(r)[1]['數位'] for r in 行們 if 語.拆(r)[0] == '份'}
    from . import 每第幾個
    if 名 != 每第幾個.我 and (隔 := next((x for 行 in 底 for x in 每第幾個.找(行)), None)):
        return f'{隔[2]} 是隔幾個才一個，沒讀到'
    import 總數又說一次
    if (k := 總數又說一次.哪一句又說(底[:-1])):
        return f'第 {k} 句說的是前面合起來的，不是又一次'
    for k, 行 in enumerate(底[:-1], 1):
        字們 = {d['號']: d for 種 in ('詞', '字', '代') for d in 語.取欄(行, 種)}
        if (沒扣 := [字們[x]['原字'] for d in 語.取欄(行, '角') if d['角色'] == '除外' and (x := d['誰']) in 字們 and (not any((位 == f"{字們[y['誰']]['位']}@{k}" for y in 語.取欄(行, '角') if y['角色'] == '除外' and y['號'] == d['號'] and (y['誰'] in 字們) for 位 in 扣)))]):
            return f'第 {k} 句除了 {沒扣[0]}，沒有扣掉'
        if any((x.endswith(f'@{k}') or 語.拆(x)[1].get('句') == str(k) for x in 行們)) and (漏 := 沒人用的字(行)):
            return f"第 {k} 句有字沒讀到：{'、'.join(漏)}"
        if any((d['怎麼跟'] != '編號' and d['原字'].lower() not in 數詞.冠 for d in 語.取欄(行, '數'))):
            號字 = {d['號']: d['原字'] for 種 in ('詞', '字', '代', '動') for d in 語.取欄(行, 種)}
            if (沒 := [w for d in 語.取欄(行, '沒讀') if (w := 號字.get(d['號'], '')) and _根(w) not in 認了 and (not b.清了(k, 語.行('疑', d['號'], '沒讀到', '')))]):
                return f"第 {k} 句有字沒讀到：{'、'.join(沒)}"
        每的 = {d['號'] for d in 語.取欄(行, '角') if d['角色'] == '每'}
        時們 = {d['號']: d['原字'] for d in 語.取欄(行, '詞') if d['型別'] == '時間'}
        if (限 := [時們[d['誰']] for d in 語.取欄(行, '角') if d['號'] in 每的 and d['角色'] in ('處', '時') and (d['誰'] in 時們) and (_根(時們[d['誰']]) not in 認了)]):
            return f'第 {k} 句的 {限[0]} 說只有那些時候，沒有去處'
        數的 = {d['跟'] for d in 語.取欄(行, '數')} | {d['號'] for d in 語.取欄(行, '字') if d['原字'][:1].isdigit()}
        做的 = {d['號'] for d in 語.取欄(行, '角') if d['誰'] in 數的 and d['角色'] == '主'}
        for d in 語.取欄(行, '疑'):
            if (d['號'] in 數的 or (d['號'] in 做的 and '不是動詞' in d['為什麼'])) and (not b.清了(k, 語.行('疑', *d.values()))):
                return f"第 {k} 句的 {d['號']} 有疑：{d['為什麼']}"
    return ''

def 答(題: str, 只=None, 誰來答=None) -> dict:
    出, 因們, 各行, 底 = ({}, [], {}, None)
    if 只 and (錯名 := [x for x in 只 if x not in 們]):
        raise KeyError(f"整題零件沒有這幾支：{'、'.join(錯名)}")
    for 名, 檔 in 們.items():
        if 只 and 名 not in 只:
            continue
        try:
            零件 = importlib.import_module(檔)
            v, 因, 行們 = 字條.收發(lambda 回, 做=零件.答: 做(題, 回), 誰來答 or 沒人答)[0] if 名 in 會寫字條 else 零件.答(題)
        except Exception as e:
            v, 因, 行們 = (None, f'當掉了 {type(e).__name__}', [])
        各行[名] = 行們
        if v is not None:
            底 = 底 or _底(題)
            if (沒 := 沒去處(底, 名, 行們)):
                v, 因 = (None, 沒)
        if v is None:
            因們.append(f'{名}：{因}') if 行們 or 因.startswith('當掉') else None
        else:
            出[名] = v
    if len(set(出.values())) == 1:
        return {'答': next(iter(出.values())), '誰': list(出), '因': '', '行們': [x for 名 in 出 for x in 各行[名] if 語.拆(x)[0] not in ('不懂', '空')]}
    return {'答': None, '誰': list(出), '因': '兩支答得不一樣' if 出 else '；'.join(因們) or '都說不歸它', '行們': [x for 們行 in 各行.values() for x in 們行]}
