# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 基本 import 查
from .行成事實_共用 import 失
_自己的 = ('their', 'his', 'her', 'its')
_角色 = '各自'

def 可能是(句: str) -> bool:
    return any((f' {w} ' in 句 for w in _自己的))

def _沒了(原: str) -> bool:
    from . import 動作
    看 = 動作.看(原)
    return 看.哪種 in 失 or (看.手上 == '看情況' and 看.哪種 == '移動' and ('give' in 看.成對))

def 讀(寫) -> bool:
    料 = 寫.料
    數們 = [n for n in 料.數 if not 查.數是(n, '每一個')]
    if len(料.動) != 1 or len(數們) != 1 or len(料.數) != 1:
        return False
    號, v, n = (next(iter(料.動)), next(iter(料.動.values())), 數們[0])
    主, 受, 到 = (料.誰(號, '主'), 料.誰(號, '受'), 料.誰(號, '到'))
    if v['情形'] not in ('發生', '沒說') or not _沒了(v['原形']) or (not n['值'].isdigit()) or (n['怎麼跟'] != '幾個') or (主 != [n['跟']]) or (not 料.會做事(主[0])) or (len(受) != 1) or (受[0] not in 料.詞) or (料.詞[受[0]]['型別'] in ('人', '一群人', '時間')):
        return False
    屬 = [料.代[x] for x in 料.誰(受[0], '屬') if x in 料.代 and 料.代[x]['原字'].lower() in _自己的]
    然後 = [r for r in 料.角 if r['號'] == 號 and r['角色'] == '時' and (料.字.get(r['誰'], {}).get('原字', '').lower() in ('then', 'later'))]
    if len(屬) != 1 or len(到) > 1 or any((not 料.會做事(x) for x in 到)) or any((r['號'] == 號 and r['角色'] not in ('主', '受', '到', '變成') and (r not in 然後) for r in 料.角)):
        return False
    寫.筆.寫('移轉', 寫.人(主[0]), 寫.人(到[0]) if 到 else '外', 寫.物(受[0]), 寫.筆.空('數', int(屬[0]['位']), 屬[0]['原字']), 角色=f"{v['原字']}·{_角色}", 依=(寫.數(n),))
    寫.說過的動.add(號)
    寫.筆.用到('各拿自己的', 0, len(料.句))
    return True
_幾個在 = {'量': 5, '移轉': 6, '率': 6}

def _乘前(g, 看) -> tuple:
    值, 句 = (str(g[_幾個在[g[0]]]), str(g[1])[1:].split('.')[0])
    for d in 語.取欄([x for x in 看.帳.行們 if isinstance(x, str)], '拆'):
        if d['號'] == 句 and (m := re.search(f'值={re.escape(看.帳.填.get(值, 值))}＝(\\d+)×(\\d+)', d['補的'])):
            return (m[1], m[2])
    return ()

def _一人幾個(g, 看) -> str:
    from 事實種類 import 性質
    if g[0] == '率' or '每個' in 性質(g):
        return str(看.帳.填.get(g[_幾個在[g[0]]], g[_幾個在[g[0]]]))
    return (*_乘前(g, 看), '', '')[1]

def 乘好了(人: str, 事們: list, 看) -> bool:
    from 事實種類 import 性質
    拿到 = [f for f in 事們 if f[0] == '量' and f[3] == 人 or (f[0] == '移轉' and f[4] == 人)]
    幾人 = {str(f[5]) for f in 事們 if f[0] == '量' and f[4] == 人}
    return bool(拿到) and len(幾人) == 1 and all(('每個' not in 性質(f) and _乘前(f, 看)[:1] == (*幾人,) for f in 拿到))

def 每人幾個(f, 看):
    角 = 看.角色(f).split('·')
    if f[0] != '移轉' or _角色 not in 角:
        return None
    from 讀者寫行 import 數們
    群, 填 = ({*看.帳.可能是(f[3])}, 看.帳.填)
    幾人 = next((d.值 for 格, _, 字 in 看.文們(f) if 格 == '依' for d in 數們(字)), None)
    人在 = {'量': slice(3, 4), '率': slice(4, 5), '移轉': slice(3, 5), '取分': slice(3, 5)}
    進出 = [g for g in 看.帳.事實 if g[1] != f[1] and g[0] in 人在 and 看.算是(填.get(f[5], f[5]), 填.get((o := g[4 if g[0] == '量' else 5]), o)) and {填.get(x, x) for x in g[人在[g[0]]]} & 群 and ('x' not in g)]
    名 = 看.叫(f[5])
    if not 幾人 or len(進出) != 1 or 進出[0][0] == '取分' or (進出[0][0] == '移轉' and 填.get(進出[0][4], 進出[0][4]) not in 群) or (not (各 := _一人幾個(進出[0], 看)).isdigit()):
        from 事實種類 import 題目沒說
        return (None, 題目沒說(f'那幾個人一個人有幾個 {名}，沒說'))
    全群 = ' '.join((g[1] for g in 看.帳.事實 if g[0] == '量' and 填.get(g[4], g[4]) in 群))
    return (str(F(各) * F(str(幾人))), f'算進去 {全群} {進出[0][1]}：一人 {各} 個，{幾人} 個人')
