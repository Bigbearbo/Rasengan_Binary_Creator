# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib
import inspect
import re
from fractions import Fraction as F
import 螺旋語 as 語
from . import 字條

def 宣告() -> dict:
    import 接基本行
    return {k: v for k, v in 接基本行.登記().get('補', {}).items() if k != '說明'}

def _叫(處: str):
    檔, _, 名 = 處.partition(':')
    return getattr(importlib.import_module(檔), 名)

def 填(名: str, 題: str, 誰來答) -> tuple:
    import 基本
    import 題文正規
    宣 = 宣告()[名]
    讀 = _叫(宣['讀'])
    句們 = _拆如果([x.strip() for x in 題文正規.切句(題) if x.strip()], lambda x: 讀(x, 基本.讀(x)))
    原讀, 卡們 = (讀, [])
    if '卡們' in inspect.signature(讀).parameters:
        from . import 跟前面
        卡們 = 語.取欄(跟前面.全卡片([基本.讀(x) for x in 句們]), '卡片')
        讀 = lambda x, y, k=len(句們): 原讀(x, y, [d for d in 卡們 if d['數位'].endswith(f'@{k}')])
    問行 = 讀(句們[-1], 基本.讀(句們[-1])) if 句們 else []
    if not any((語.種類(x) in (*宣['要'], '不懂') for x in 問行)):
        return (None, '不歸它', [])
    底 = [基本.讀(x) for x in 句們]
    全 = [*(讀(x, y, k) if 卡們 else 讀(x, y) for k, (x, y) in enumerate(zip(句們[:-1], 底), 1)), 問行]
    if (要有 := 宣.get('前面要有')) and (not any((語.種類(x) in 要有 for y in 全[:-1] for x in y))):
        return (None, '不歸它', [])
    行們 = [語.改(x, 位=' '.join((f'{w}@{k}' for w in 語.拆(x)[1]['位'].split()))) if '位' in 語.拆(x)[1] else x for k, y in enumerate(全, 1) for x in y]
    if (錯 := 語.取(行們, '不懂')):
        return (None, _因(錯[0]), 行們)
    if sum((語.種類(x) in 宣['要'] for x in 行們)) != 1:
        return (None, '不是剛好一問、放在最後', 行們)
    背景 = [(_剩的話(x, z), y) for x, y, z in zip(句們[:-1], 底, 全) if {語.種類(r) for r in z} <= {*宣.get('背景也給', ()), '背景句'} or 語.取(z, '背景句')]
    前文 = ' '.join((x for x, _ in 背景))

    def 回(條, 用表=None):
        if 條['線索'] in 看背景:
            return 看背景[條['線索']](條['問什麼'], [y for _, y in 背景], 底[:-1])
        return 誰來答({**條, '問什麼': f"{前文} {條['問什麼']}"}, 用表) if 背景 else (None, '前面沒說有哪些東西')
    給 = [x for x in 行們 if 語.種類(x) in 宣['收']]
    回的, 來往 = 字條.收發(lambda 回條們, 做=_叫(宣['補']): 做(給, 回條們), 回)
    if (錯 := 語.取(回的, '不懂')):
        return (None, _因(錯[0]), [*行們, *來往, *回的])
    好 = 語.取欄(回的, '補好')
    if len(好) != 1:
        return (None, f'{名} 沒有剛好回一行', [*行們, *來往, *回的])
    return (好[0]['值'], '', [*行們, *(_數去哪(名, 全, 底) if any((d['線索'] == '有幾個' for d in 語.取欄(來往, '字條'))) else _疑清掉(名, 底[:1])), *來往, *回的])

def _剩的話(句: str, 行們: list) -> str:
    return next((d['話'] for d in 語.取欄(行們, '背景句') if d['話']), 句)

def _因(話: str):
    from 事實種類 import 題目沒說
    前, 有, 後 = 話.partition('題目沒說：')
    return 題目沒說(後.strip('｜')) if 有 else 話

def _拆如果(句們: list, 讀) -> list:
    if not 句們 or not (m := re.fullmatch('(?:If|When|Suppose) ([^.?]+?), ([^?]+\\?)', 句們[-1])):
        return 句們
    前, 後 = (m[1][0].upper() + m[1][1:] + '.', m[2][0].upper() + m[2][1:])
    return [*句們[:-1], 前, 後] if (行 := 讀(前)) and (not 語.取(行, '不懂')) else 句們

def _疑清掉(名: str, 底: list) -> list:
    from .傳行 import 清憑
    return [r for y in 底 for d in 語.取欄(y, '疑') for r in 清憑(y, d, '算機率' if 名 == '機率' else 名)]

def _數去哪(名: str, 全: list, 底: list) -> list:
    出 = []
    for k, (y, z) in enumerate(zip(底[:-1], 全), 1):
        數們 = [d for d in 語.取欄(y, '數') if d['值'] != 'x']
        if not z and 數們:
            出.append(語.行('中', '', '', 名, ' '.join((d['值'] for d in 數們)), ' '.join((f"{d['位']}@{k}" for d in 數們))))
    return 出 + _疑清掉(名, 底[:-1])

def _數了哪些(問: str, 底們: list, _全) -> tuple:
    import 數詞
    出 = {}
    for y in 底們:
        詞 = {d['號']: d for d in 語.取欄(y, '詞')}
        for n in 語.取欄(y, '數'):
            if n['跟'] in 詞 and n['原字'].lower() not in 數詞.冠 and (n['值'] != 'x'):
                d = 詞[n['跟']]
                if d['型別'] == '容器' and d['原形'] != 問:
                    continue
                出[d['原形']] = d['原字'].lower() if d['單複'] == '多' else 出.get(d['原形'], '')
                if 問 == '各挑一個' and (雙 := 數詞.單位的字(n['原字'], 數詞.一組當一件)):
                    出[d['原形']] = f"{雙[1]} of {出[d['原形']]}"
    return ('、'.join((f'{k}={v}' for k, v in 出.items())) or None, '前面沒數什麼東西')

def _比過大小(問: str, 底們: list, _全) -> tuple:
    return ('有' if any(('比較' in d.values() for y in 底們 for d in 語.取欄(y, '字'))) else '沒有', '')

def _幾個容器(問: str, 底們: list, 全: list) -> tuple:
    們 = [d for y in 全 for d in 語.取欄(y, '詞') if d['型別'] == '容器' and d['原形'] != 問 and (d['單複'] == '多' or '新的' in [t['怎麼'] for t in 語.取欄(y, '提到') if t['號'] == d['號']])]
    return ('有' if len(們) > 1 else '沒有', '')

def _事實格(問: str, 底們: list, _全) -> tuple:
    import 單位換算
    單 = 問.rpartition('|')[2].strip().lower()
    有 = []
    for y in 底們:
        詞 = {d['號']: d['原形'].lower() for d in 語.取欄(y, '詞')}
        for n in 語.取欄(y, '數'):
            u = 詞.get(n['跟'], '')
            倍 = 1 if u == 單 else 單位換算.倍(u, 單) if u else None
            if 倍 is not None and n['怎麼跟'] == '幾個' and re.fullmatch('[\\d./]+', n['值']):
                有.append(str(F(n['值']) * F(倍)))
    return (有[0], '') if len(有) == 1 else (None, f'{單} 說了 {len(有)} 個，不知道是哪一個' if 有 else f'前面沒說幾 {單}')

def _挖掉的(問: str, 底們: list, _全) -> tuple:
    from .按大小算 import 字表
    for y in 底們:
        詞 = {d['原形'] for d in 語.取欄(y, '詞')}
        小字 = {d['原字'].lower() for 種 in ('字', '數') for d in 語.取欄(y, 種)} | {d['依據'] for d in 語.取欄(y, '角')}
        if 'side' in 詞 and (小字 & {'no', 'not', 'along', 'against', 'without'} or 詞 & {'wall', 'river', 'house', 'barn', 'building', 'lake'}):
            return ('side', '')
    們 = [d['原形'] for y in 底們 for d in 語.取欄(y, '詞') if d['原形'] in 字表()['挖掉的']]
    return (們[0] if 們 else '沒有', '')

def _蓋一部分(問: str, 底們: list, _全) -> tuple:
    return ('有' if any(('/' in d['值'] for y in 底們 for d in 語.取欄(y, '數'))) else '沒有', '')

def _哪一塊(問: str, 底們: list, _全) -> tuple:
    from .按大小算 import 字表
    們 = {d['原形'] for y in 底們 for d in 語.取欄(y, '詞') if d['原形'] in 字表()['地方'] and d['原形'] not in 字表()['圍']}
    return (們.pop(), '') if len(們) == 1 else (None, '說過好幾塊，或沒說')

def _好幾塊(問: str, 底們: list, _全) -> tuple:
    from .按大小算 import 字表
    return ('有' if any((d['原字'].lower() in ('each', 'every', 'both', 'identical') for y in 底們 for 種 in ('字', '數') for d in 語.取欄(y, 種))) or any((d['原形'] in 字表()['地方'] and d['單複'] == '多' for y in 底們 for d in 語.取欄(y, '詞'))) else '沒有', '')

def _還說了別的(問: str, 底們: list, _全) -> tuple:
    return (str(len(底們)), '')
看背景 = {'還說了幾句別的': _還說了別的, '有沒有好幾塊': _好幾塊, '說的是哪一塊': _哪一塊, '有沒有挖掉的': _挖掉的, '有沒有只蓋一部分': _蓋一部分, '事實格': _事實格, '數了哪些東西': _數了哪些, '有沒有比大小': _比過大小, '有沒有好幾個容器': _幾個容器}
