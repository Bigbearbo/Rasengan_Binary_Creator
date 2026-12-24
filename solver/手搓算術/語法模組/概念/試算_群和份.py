# -*- coding: utf-8 -*-
from fractions import Fraction as F
import 螺旋語 as 語
from 基本.查 import 查行
from 概念 import 群和份 as 群
from 概念.群和份 import _不算樣, _什麼人都可能是, _剩, _同源, _同群, _大類, _度量, _整數, _根, _變動, _通稱, _鏈, 不懂, 份表, 看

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
    if 料.有字 & {'more', 'fewer', 'less', 'than'} or 料.全部('角', 角色='比'):
        raise 不懂('問的是差多少')
    if not 料.事們(h):
        字 |= 料.全字() - {'be', 'have', 'do'}
    字 = 字 | {_根(料.卡[d['號']]['原字']) for d in 料.全部('沒讀') if d['號'] in 料.卡} - {群['名']}
    字 = {w for w in 字 if w != 群['名'] and (not (w.isdigit() and w == 群['值']))} - {'neither', 'nor', 'how', 'many', 'still'}
    全 = set().union(*(料2.意(x) for 料2 in 料們 for x in 料2.卡), *({_根(v['原形'])} for 料2 in 料們 for v in 料2.動們), *(樣 for _, 樣, _ in 份.values()))
    for w in list(字):
        if w not in 全 and w.startswith('un') and (_根(w[2:]) in 全) and (not 否):
            字, 否 = (字 - {w} | {_根(w[2:])}, True)
    from 常識.兩半 import 另一半
    寫法 = {**{_根(v['原字']): v['原字'].lower() for v in 料.動們}, **{_根(d['原字']): d['原字'].lower() for d in 料.全部('字')}}
    for w in list(字):
        if w not in 全 and len((反 := {x for x in 另一半(寫法.get(w, w)) if _根(x) in 全 or x in 全})) == 1 and (not 否):
            字, 否 = (字 - {w} | {next((x for x in (*反, *map(_根, 反)) if x in 全))}, True)
    首料 = 料們[int(群['句']) - 1]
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
        料2 = 料們[next((int(d['句']) for d in 語.取欄(行們, '份') if d['號'] == 中[0])) - 1]
        for a in 料2.類:
            for 色 in ('樣', '主', '受', '處'):
                並 = [料2.意(x) for x in 料2.誰(a, 色) if x in 料2.卡 and 料2.意(x) & 份[中[0]][1]]
                if len(並) > 1 and 0 < sum((bool(x & 要) for x in 並)) < len(並):
                    raise 不懂('那一份有好幾種，只問其中一種')
    if 'not' in 原 and (not 否):
        raise 不懂('有 not，沒讀到是哪一件事')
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
    try:
        v = 算(d['號'])
        if d['是'] == '不是':
            v = 算(份[d['號']][0] if d['號'] in 份 else '群1') - v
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
    return (str(v), '｜'.join(問的), 行們)
