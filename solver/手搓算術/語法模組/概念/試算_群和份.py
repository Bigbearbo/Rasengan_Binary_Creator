# -*- coding: utf-8 -*-
import json
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本.查 import 用處的字, 查行
from 概念 import 群和份 as 群
from 概念.群和份 import _說樣子, _不算樣, _什麼人都可能是, _剩, _同源, _同群, _大類, _度量, _整數, _根, _變動, _通稱, _鏈, 不懂, 份表, 看

@lru_cache(1)
def _時間字() -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parents[1] / '字義.json').read_text(encoding='utf-8'))['時間'])

def 問(問行: list, 行們: list, 行們們: list) -> tuple:
    try:
        return _問(看(問行, 0), 行們, [看(x, k) for k, x in enumerate(行們們, 1)])
    except 不懂 as e:
        return ('不懂', '群和份', str(e), '')

def _問(料: 看, 行們, 料們) -> str:
    群, 份 = (語.取欄(行們, '整')[0], 份表(行們))
    if not 群['值']:
        raise 不懂(f"全部有幾個 {群['名']}，沒說")
    問數 = [n for n in 料.全部('數') if n['值'] == 'x']
    if len(問數) != 1 or 料.型別(問數[0]['跟']) in _度量:
        raise 不懂('問的不是一群東西有幾個')
    h = 問數[0]['跟']
    if any((x['號'] == h for x in 料.全部('沒讀'))):
        raise 不懂('問的那個東西沒讀到')
    字, 否 = (料.意(h) if h in 料.卡 else set(), False)
    字 |= 料.從(問數[0])[1]
    後 = set()
    for a in 料.事們(h):
        x, y = 料.說(a, h)
        字, 否 = (字 | x, 否 or y)
        後 |= x if y else set()
    原 = {_根(d['原字']) for d in 料.全部('字')}
    if 料.有字 & {'more', 'fewer', 'less', 'than'} or 料.比多少():
        raise 不懂('問的是差多少')
    if not 料.事們(h):
        字 |= 料.全字() - {'be', 'have', 'do'}
    字 = 字 | {_根(料.卡[d['號']]['原字']) for d in 料.全部('沒讀') if d['號'] in 料.卡} - {群['名']}
    字 = {w for w in 字 if w != 群['名'] and (not (w.isdigit() and w == 群['值']))} - {'neither', 'nor', 'how', 'many', 'still', 'yet'}
    全 = set().union(*(料2.意(x) for 料2 in 料們 for x in 料2.卡), *({_根(v['原形'])} for 料2 in 料們 for v in 料2.動們), *(樣 for _, 樣, _ in 份.values()))
    for w in list(字):
        if w not in 全 and w.startswith('un') and (_根(w[2:]) in 全) and (not 否):
            字, 否 = (字 - {w} | {_根(w[2:])}, True)
    from 常識.兩半 import 另一半, 還有別種
    寫法 = {**{_根(v['原字']): v['原字'].lower() for v in 料.動們}, **{_根(d['原字']): d['原字'].lower() for d in 料.全部('字')}}
    for w in list(字):
        if w not in 全 and len((反 := {x for x in 另一半(寫法.get(w, w)) if _根(x) in 全 or x in 全})) == 1 and (not 否):
            那半 = next((x for x in (*反, *map(_根, 反)) if x in 全))
            if 還有別種(寫法.get(w, w)) and any((從 == '群1' and 那半 not in 樣 for 從, 樣, _ in 份.values())):
                raise 不懂('另外還有別種樣子，不是兩半')
            字, 否 = (字 - {w} | {那半}, True)
    首料 = 料們[int(群['句']) - 1]
    占們 = [d for d in 語.取欄(行們, '份') if any((還有別種(w) for x in 料們[int(d['句']) - 1].全部('字') for w in [x['原字'].lower()] if _根(w) in d['樣'].split()))]
    for 份料 in {int(d['句']) - 1: 料們[int(d['句']) - 1] for d in 占們}.values():
        全名 = lambda 看們, x: (看們.名(x), 看們.卡[x]['原字'].lower(), frozenset(看們.飾(x)), frozenset((n['值'] for n in 看們.數.get(x, []) if n['怎麼跟'] == '編號')))
        有 = {全名(看們, x) for 看們 in (料, 首料) for x in 看們.卡}
        處 = {全名(份料, r['誰']) for r in 份料.全部('角') if r['角色'] == '處' and r['誰'] in 份料.卡 and (份料.名(r['誰']) != 群['名'])}
        時 = {全名(份料, r['誰']) for r in 份料.全部('角') if r['角色'] == '時' and r['誰'] in 份料.卡 and (份料.卡[r['誰']]['原字'].lower() not in 用處的字('現在') | {'today'})}
        if 處 and 份料 is not 首料 and (not 處 & 有):
            raise 不懂('占著的是別的地方的')
        if 時 and (not 時 & 有):
            raise 不懂('占著是那時候的事，問的不是那時候')
    首號 = next((x for x in 首料.卡 if 首料.名(x) == 群['名'] and any((n['值'] == 群['值'] for n in 首料.數.get(x, [])))), '')
    if any((n['值'] == 群['值'] and n['原字'] != n['值'] and n['原字'][:1].isdigit() for n in 首料.數.get(首號, []))) and h in 料.卡 and (料.名(h) != 群['名']):
        raise 不懂('整群換算過，問的單位不一樣')
    名們 = {群['名']} | {w for _, 樣, _ in 份.values() for w in 樣}
    同問 = {料.名(h)} if h in 料.卡 and 料.型別(h) == '人' == 首料.型別(首號) and (料.名(h) not in _什麼人都可能是()) else set()
    if h in 料.卡 and (問名 := 料.名(h)) and (問名 not in 名們 | _通稱) and (not _大類(群['名'], 問名)) and (not _大類(問名, 群['名'])) and (問名 not in 首料.飾(首號)) and (not (料.型別(h) == '人' == 首料.型別(首號) and 問名 not in _什麼人都可能是())):
        raise 不懂(f"問的是 {問名}，不是 {群['名']}")
    if (生 := {w for w in 字 - 同問 if w not in 全 and (not any((_同源(w, x) for x in 全)))}):
        raise 不懂(f"問句有沒見過的字：{'、'.join(sorted(生))}")
    全樣 = {w for _, 樣, _ in 份.values() for w in 樣} - {'不'}
    要 = 字 & 全樣
    別 = {料2.名(x) for 料2 in 料們 for x in 料2.卡 if 料2.名(x) not in 首料.飾(首號) and (not _同群(群['名'], 料2.名(x))) and any((_整數(n['值']) and n['怎麼跟'] == '幾個' for n in 料2.數.get(x, []))) and (料2.型別(x) not in _度量)} - 全樣 - {群['名'], ''}
    if h in 料.卡 and 料.名(h) in 別:
        raise 不懂(f'問的是另一群：{料.名(h)}')
    變 = {_根(v['原形']) for 料2 in 料們 for v in 料2.動們 if 料2.類.get(v['號']) in ('拿到', '交出去', '用掉')}
    問動 = {_根(v['原形']) for v in 料.動們}
    if 變 and (原 & {'still', 'before', 'left', 'now', 'already'} or any((料.類.get(v['號']) == '有' and h in 料.誰(v['號'], '受') and any((料.是人(x) or 料.是代(x) for x in 料.誰(v['號'], '主'))) for v in 料.動們))):
        raise 不懂('有進出，問的是哪個時候的，歸移轉')
    主們 = [x for a in 首料.事們(首號) for x in 首料.誰(a, '主') if 首料.是人(x) and x != 首號] if 首料.型別(首號) != '人' else []
    問主 = [x for a in 料.事們(h) for x in 料.誰(a, '主') if 料.是人(x)]
    if len(主們) > 1 and len(問主) == 1:
        raise 不懂('那群是幾個人的，只問其中一個')
    if not 要:
        原飾 = set().union(*(首料.飾(x) for x in 首料.卡 if 首料.名(x) == 群['名']))
        if h in 料.卡 and 料.飾(h) - 原飾:
            raise 不懂(f"{'、'.join(sorted(料.飾(h) - 原飾))} 的沒說")
        if (外 := {w for w in 料.全字() - {'be', 'have', 'do'} - _通稱 - _不算樣 if w not in set().union(*(x.全字() for x in 料們[:int(群['句'])])) and (not _大類(w, 群['名'])) and (w not in 同問)}):
            raise 不懂(f"問句的 {'、'.join(sorted(外))} 沒說過")
        if not 否 and (not 字 & _剩) and (not 原 & {'neither', 'now', 'left', 'still'}) and all((料2.類[a] not in _變動 | {'放'} for 料2 in 料們[1:] for a in 料2.類)):
            return ('問', '群1', '是')
        raise 不懂('問的那一份沒說過')
    帶 = {g: set().union(*(份[x][1] for x in _鏈(g, 份))) for g in 份}
    中 = [g for g in 份 if 要 <= 帶[g] and 要 & 份[g][1]]
    中 = [g for g in 中 if not any((x in 中 for x in _鏈(g, 份)[1:]))]
    不們 = [g for g in 中 if '不' in 份[g][1]]
    if 否 and 不們:
        中, 否 = (不們, False)
    elif not 否:
        中 = [g for g in 中 if g not in 不們]
        if not 中 and len(不們) == 1 and (份[不們[0]][2] != '其餘'):
            中, 否 = (不們, True)
    if not 中 and 'neither' in 原:
        頂 = {g for g, (母, _, 值) in 份.items() if 母 == '群1' and 值 != '其餘'}
        if 頂 == {g for g in 份 if 要 & 份[g][1]} and len(頂) == 2:
            return ('問', '其餘', '是')
    首字 = set().union(*(x.全字() for x in 料們[:int(群['句'])]))
    if len(中) == 1 and (沒 := {w for w in 字 - 要 - 首字 - _通稱 - _剩 - 同問 if not _大類(w, 群['名']) and (not any((_同源(w, x) for x in 首字 | 要)))}):
        raise 不懂(f"{'、'.join(sorted(沒))} 跟哪一份有關，看不出來")
    if len(中) == 1:
        句 = {d['號']: d for d in 語.取欄(行們, '份')}
        for g, d in 句.items():
            料2 = 料們[int(d['句']) - 1]
            if d['從'] == 中[0] and any((料2.類.get(v['號']) in ('拿到', '交出去', '用掉', '用錢換出去', '用錢換進來') and _根(v['原形']) in 份[g][1] for v in 料2.動們)):
                raise 不懂('問的那一份後來又有進出，歸移轉')
        料2, 問修 = (料們[int(句[中[0]]['句']) - 1], 字 | 原 | {_根(m['修']) for ms in 料.修.values() for m in ms})
        if (少 := ({_根(m['修']) for v in 料2.動們 if _根(v['原形']) in 份[中[0]][1] & 要 for m in 料2.修.get(v['號'], []) if not _說樣子(m['修'].lower())} & 份[中[0]][1] - 問修 - _時間字())):
            raise 不懂(f"那一份說的是 {'、'.join(sorted(少))}，問句沒說")
    if len(中) == 1:
        料2 = 料們[next((int(d['句']) for d in 語.取欄(行們, '份') if d['號'] == 中[0])) - 1]
        for a in 料2.類:
            for 色 in ('樣', '主', '受', '處'):
                並 = [料2.意(x) for x in 料2.誰(a, 色) if x in 料2.卡 and 料2.意(x) & 份[中[0]][1]]
                if len(並) > 1 and 0 < sum((bool(x & 要) for x in 並)) < len(並):
                    raise 不懂('那一份有好幾種，只問其中一種')
    if len(中) == 1 and '@' in (位 := next((d['數位'] for d in 語.取欄(行們, '份') if d['號'] == 中[0]))):
        料2 = 料們[int(位.split('@')[1]) - 1]
        號們 = {n['跟'] for n in 料2.全部('數') if n['位'] == 位.split('@')[0]}
        後動 = {v['號'] for v in 料2.動們 if v['情形'] != '不知道' and int(v['位'] or 0) > int(位.split('@')[0])}
        件 = [料2.說(r['號'], r['誰'])[0] for r in 料2.全部('角', 角色='主') if r['號'] in 後動 and r['誰'] in 號們 and any((x['號'] in 後動 and x['寫的'] == '借主語' and (x['誰'] == r['誰']) for x in 料2.全部('角')))]
        if len(件) > 1 and any((not x & 要 for x in 件)):
            raise 不懂('那幾個做的不只一件事，只問其中一件')
    if len(中) == 1 and any((g != 中[0] and 份[g][0] == 份[中[0]][0] and (份[中[0]][1] <= 份[g][1]) for g in 份)):
        raise 不懂('那一份跟別份差在哪，沒讀到')
    if len(中) == 1:
        料2 = 料們[next((int(d['句']) for d in 語.取欄(行們, '份') if d['號'] == 中[0])) - 1]
        if (沒 := ({w for x in 料2.全部('沒讀') if x['號'] in 料2.卡 for w in 料2.意(x['號'])} & 份[中[0]][1] - 字)):
            raise 不懂(f"那一份還有 {'、'.join(sorted(沒))}，怎麼接的沒讀到")
    問全 = 料.全字()
    for r in 首料.全部('角'):
        並 = [首料.意(x) for x in 首料.誰(r['號'], r['角色']) if x in 首料.卡 and x != 首號]
        if r['角色'] != '主' and len(並) > 1 and (0 < sum((bool(x & 問全) for x in 並)) < len(並)):
            raise 不懂('整群裡有好幾種，只問其中一種')
    if len(中) == 1:
        料2 = 料們[next((int(d['句']) for d in 語.取欄(行們, '份') if d['號'] == 中[0])) - 1]
        for d in 料2.全部('並列'):
            們 = [x for h2 in d['號們'].split('、') if (x := (料2.意(h2) & 份[中[0]][1]))]
            if len(們) > 1 and any((x & 要 for x in 們)) and (not all((x <= 要 for x in 們))):
                raise 不懂('那一份有好幾種，只問其中一種')
    if 'neither' in 原 and len(中) == 1 and (not 否):
        否 = True
    if 'not' in 原 and (not 否):
        raise 不懂('有 not，沒讀到是哪一件事')
    if 否 and 要 <= 後 and (len(中) != 1) and (頂 := [g for g in 份 if 份[g][1] and 份[g][2] not in ('其餘', '空') and ('不' not in 份[g][1]) and (份[g][0] == '群1' or not 份[份[g][0]][1])]) and all((份[g][0] in ('群1', *頂) or not 份[份[g][0]][1] for g in 份)):
        沾 = [g for g in 頂 if 要 & 份[g][1]]
        if len(沾) > 1 and 要 <= set().union(*(份[g][1] for g in 沾)) and all((any((要 & 份[g][1] == {w} for w in 要)) or 要 <= 份[g][1] for g in 沾)):
            return ('問', ' '.join(沾), '都不是')
    if len(中) != 1:
        raise 不懂('對到兩份' if 中 else '沒有一份全部對得上')
    if 否 and 份[中[0]][0] in 份 and 後 & 份[份[中[0]][0]][1]:
        raise 不懂('問的是整群裡不是這一份的')
    return ('問', 中[0], '不是' if 否 else '是')

def 答(題: str) -> tuple:
    import 題文正規
    句 = [x.strip() for x in 題文正規.切句(__import__('re').sub('\\b(Mr|Mrs|Ms|Dr)\\. ', '\\1 ', 題))]
    if not 句 or not 句[-1].endswith('?') or sum((x.endswith('?') for x in 句)) != 1:
        return (None, '不是剛好一個問句在最後', [])
    import 基本
    底 = [基本.讀(x) for x in 句]
    行們 = 群.讀全(底[:-1])
    if not 行們:
        return (None, '不歸它', 行們)
    if 語.取(行們, '不懂') or 語.取(行們, '空'):
        return (None, 行們[0], 行們)
    原行 = 行們
    if not 語.取欄(行們, '整')[0]['值']:
        份們 = 語.取欄(行們, '份')
        對 = [(a, b) for a in 份們 for b in 份們 if '/' in a['值'] and b['值'].isdigit() and (a['樣'] == b['樣']) and (a['從'] == b['從'] == '群1')]
        if len(對) == 1 and (全 := (F(對[0][1]['值']) / F(對[0][0]['值']))).denominator == 1:
            整 = 語.取欄(行們, '整')[0]
            行們 = [語.行('整', '群1', 整['名'], 全, 整['句'])] + [x for x in 行們[1:] if 語.取欄([x], '份') and 語.取欄([x], '份')[0]['號'] != 對[0][1]['號']]
    問的 = 問(底[-1], 行們, 底[:-1])
    if 問的[0] == '不懂':
        return (None, '｜'.join(問的), 行們)
    份, 總 = (群.份表(行們), F(語.取欄(行們, '整')[0]['值']))

    def 算(h):
        if h == '群1':
            return 總
        母, _, 值 = 份[h] if h in 份 else ('群1', None, '其餘')
        if 值 == '空':
            raise ValueError('那一份沒說幾個')
        if 值 != '其餘':
            return 算(母) * F(值) if '/' in 值 else F(值)
        if not 群.不重疊(行們, 母):
            raise ValueError('分法不同，可能重疊')
        return 算(母) - sum((算(g) for g, (m, _, v) in 份.items() if m == 母 and v != '其餘'))
    d = {'號': 問的[1], '是': 問的[2]}
    if d['是'] == '都不是':
        們 = d['號'].split()
        for 母 in {份[g][0] for g in 們}:
            if not 群.不重疊(行們, 母):
                return (None, '那幾份可能重疊', 行們)
        try:
            v = 總 - sum((算(g) for g in 們))
        except ValueError as e:
            return (None, str(e), 行們)
        return (str(v), '｜'.join(問的), 原行) if v.denominator == 1 and v >= 0 else (None, f'不是整數：{v}', 行們)
    try:
        v = 算(d['號'])
        if d['是'] == '不是':
            底號 = 份[d['號']][0] if d['號'] in 份 else '群1'
            while 底號 in 份 and (not 份[底號][1]):
                if {_根(x['原字']) for x in 語.取欄(底[-1], '字') + 語.取欄(底[-1], '詞')} & _剩:
                    return (None, '問的是剩下的裡面不是的，還不會', 行們)
                底號 = 份[底號][0]
            問字 = 看(底[-1], 0).全字()
            if 底號 in 份 and (not 份[底號][1] & 問字):
                return (None, f"只說了 {'、'.join(sorted(份[底號][1]))} 裡的，別的沒說", 行們)
            v = 算(底號) - v
    except ValueError as e:
        return (None, str(e), 行們)
    要 = 語.取(底[-1], '要')
    if any(('*100' in x for x in 要)):
        料 = 查行(底[-1])
        們 = [n['跟'] for n in 料.全部('數') if n['值'] == 'x' and n['跟'] in 料.卡]
        if len(們) != 1 or 料.修.get(們[0]) or 料.卡[們[0]].get('原形') != 語.取欄(行們, '整')[0]['名'] or (d['號'] in 份 and 份[d['號']][0] != '群1'):
            return (None, '占的是哪一群的幾成，看不出', 行們)
        v = v / 總 * 100
    elif 要:
        return (None, f'問的不是幾個：{要[0]}', 行們)
    elif any((n['值'] == 'x' and 'fraction' in n['原字'].lower() for n in 語.取欄(底[-1], '數'))):
        return (None, '問的是幾分之幾', 行們)
    if v.denominator != 1 or v < 0:
        return (None, f'不是整數：{v}', 行們)
    return (str(v), '｜'.join(問的), 原行)
