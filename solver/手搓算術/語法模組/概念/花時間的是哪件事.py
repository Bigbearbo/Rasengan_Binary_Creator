# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 文法部件
import 螺旋語 as 語
import 詞形

def _行(句: str, *種們) -> list:
    from 接基本行 import 基本行
    底 = list(基本行(句))
    return [語.取欄(底, 種) for 種 in 種們]

def _每個花(句: str) -> tuple:
    from 基本.查 import 用處的字
    詞們, 動們, 數們, 用處 = _行(句, '詞', '動', '數', '用處')
    花 = next((d for d in 動們 if d['原形'] == 'take' and str(d['位']).isdigit()), None)
    if not 花 or not any((u['哪種'] == '每一個' and str(u['位']).isdigit() and (int(u['位']) == 0) for u in 用處)):
        return ()
    起 = int(花['位'])
    尾 = 句[起:].rstrip('. ').split()
    if len(尾) != 3 or 文法部件.主型(詞形.單(尾[2])) != '時間' or sum((1 for n in 數們 if str(n['位']).isdigit() and int(n['位']) > 起)) != 1:
        return ()
    前 = [d for d in 詞們 if str(d['位']).isdigit() and int(d['位']) < 起]
    if not 前:
        return ()
    物 = 前[0]
    中 = 句[int(物['位']) + len(物['原字']):起].split()
    做 = 詞形.動詞原形(中[0]) if 中 and (詞形.動詞變化(詞形.動詞原形(中[0]) or '') or {}).get('分') == 中[0] else ''
    return (物['原形'], 起, 做, int(物['位']) + len(物['原字'])) if not 中 or 做 or 中[0] not in 用處的字('每一個') else ()

def _對它做的(句: str, 物: str) -> set:
    詞們, 動們, 角們 = _行(句, '詞', '動', '角')
    是它 = {d['號'] for d in 詞們 if d['原形'] == 物}
    return {d['原形'] for d in 動們 for r in 角們 if d.get('情形') != '沒做' and r['號'] == d['號'] and (r['角色'] == '受') and (r['誰'] in 是它)}

def _問的那件(句們: list) -> list:
    m = re.search('^(?P<前>.* spend) (?P<做>[a-z]+ing)(?: (?:the |these |those |all )*(?P<物>[a-z]+))?\\?$', 句們[-1])
    if not m:
        return 句們
    for 句 in 句們[:-1]:
        詞們, 動們, 用處 = _行(句, '詞', '動', '用處')
        原們 = [d['原形'] for d in 動們]
        if 原們[:1] == ['take'] and any((u['哪種'] == '每一個' for u in 用處)) and (句.rstrip('.').split()[-1] == 詞形.動詞原形(m['做'])) and (not m['物'] or 詞形.單(m['物']) in {d['原形'] for d in 詞們}):
            return [*句們[:-1], m['前'] + '?']
    return 句們

def _幾個們(句們: list, 物: str) -> set:
    出 = set()
    for 句 in 句們:
        詞們, 數們 = _行(句, '詞', '數')
        是它 = {d['號'] for d in 詞們 if d['原形'] == 物}
        出 |= {n['值'] for n in 數們 if n['值'].isdigit() and (n['跟'] in 是它 or not n['跟'] or n['怎麼跟'] in ('省略', '其中'))}
    return 出

def 換(題: str) -> str:
    import 題文正規
    新 = _補(題)
    句們 = 題文正規.切句(新)
    換好 = _問的那件(句們)
    return ' '.join(換好) if 換好 is not 句們 else 新

def _補(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    候選 = [(i, 句, 花) for i, 句 in enumerate(句們[:-1]) if (花 := _每個花(句))]
    if len(候選) != 1:
        return 題
    i, 句, 花 = 候選[0]
    物, 起, 做, 物尾 = 花
    if len(_幾個們([s for k, s in enumerate(句們[:-1]) if k != i], 物)) > 1:
        return 題
    做們 = set().union(*(_對它做的(s, 物) for k, s in enumerate(句們[:-1]) if k != i))
    if 做:
        if 做 not in 做們:
            return 題
    else:
        if len(做們) != 1:
            return 題
        做 = 做們.pop()
    if 做 in ('have', 'be', 'take') or '·' in 做:
        return 題
    句們[i] = f"{句[:物尾]} {句[起:].rstrip('. ')} to {做}."
    return ' '.join(句們)
