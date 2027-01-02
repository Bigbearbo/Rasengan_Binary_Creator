# -*- coding: utf-8 -*-
from __future__ import annotations
from functools import lru_cache
from 基本 import 查

def _有(字: str, *用處們: str) -> bool:
    return bool({*用處們} & {*查.字的用處(字.lower())})

class _一句:

    def __init__(self, 寫):
        import 單位換算
        料 = self.料 = 寫.料
        self.詞, self.動, self.代, self.角 = (料.詞, 料.動, 料.代, 料.角)
        是長 = lambda w: any((單位換算.倍(w, u) for u in ('meter', 'inch')))
        self.每 = {r['號']: r['誰'] for r in self.角 if r['角色'] == '每' and r['號'] in self.詞 and (r['誰'] in self.詞)}
        self.長們, self.快們, self.別的數 = ([], [], [])
        for n in sorted((n for n in 料.數 if n['值'] not in ('x', 'each', 'every', 'both') and (not (n['值'] == '1' and (not n['原字'][:1].isdigit())))), key=lambda n: int(n['位'])):
            卡 = self.詞.get(n['跟'])
            if 卡 and 是長(卡['原形']) and 單位換算.倍(self.詞.get(self.每.get(卡['號']), {}).get('原形', ''), 'minute'):
                self.快們.append((n, 卡, self.詞[self.每[卡['號']]]))
            elif 卡 and 是長(卡['原形']):
                self.長們.append((n, 卡))
            else:
                self.別的數.append((n, 卡))
        self.小字們 = [d for d in 料.字.values() if not d['原字'][:1].isdigit()]
        self.字們 = sorted({(int(d['位']), d['原字']) for 們 in (self.小字們, self.詞.values(), self.動.values(), self.代.values(), 料.數) for d in 們 if d['位'] and (not d['原字'][:1].isdigit())} | {(int(m['位']), m['修']) for m in 料.修 if m['位']})
        self.單位卡 = {c['號'] for _, c in self.長們} | {x for _, c, 時 in self.快們 for x in (c['號'], 時['號'])}

    def 記號(self) -> list:
        import 數詞
        出 = []
        第幾 = {int(m['位']) for m in self.料.修 if m['位'] and _有(self.詞.get(m['號'], {}).get('原形', ''), '一段路', '單趟', '去向', '一趟')}
        for 位, w in self.字們:
            原 = next((v['原形'] for v in self.動.values() if v['位'] and int(v['位']) == 位), w)
            序 = 位 in 第幾 and (數詞.第幾.get(w.lower()) or (2 if _有(w, '後面那個') else w.lower() == 'one'))
            段 = int(序) if 序 and 序 > 2 else 2 if 序 == 2 or _有(w, '回來', '回來的那趟') or _有(原, '自己就是回來') else 1 if 序 or _有(w, '去的那趟') else 0
            if 段 and (not (出 and 出[-1][1] == 段)):
                出.append((位, 段))
        return 出

    def 沒有別的字(self, *多的) -> bool:
        認得 = {'per', 'two', 'first', 'second', 'respectively', 'both', 'each', 'for', 'on', 'at', 'in', 'and', 'while', 'when', 'then', 'the', *多的}
        認得 |= {m['修'].lower() for m in self.料.修 if m['號'] in self.主們() and self.詞.get(m['號'], {}).get('型別') in ('人', '車', '動物')}
        return all((not {'比較', '最'} & {*d['級'].split('、')} and (d['原形'].lower() in 認得 or _有(d['原形'], '去的那趟', '回來', '回來的那趟', '回家', '自己就是回來', '後面那個', '一條路')) for d in self.小字們))

    def 主們(self) -> list:
        return list(dict.fromkeys((r['誰'] for r in self.角 if r['角色'] == '主')))

    def 走的(self) -> str:
        from 事實_做量 import 是一趟
        們 = [h for h in self.主們() if h not in self.單位卡 and (h in self.代 or (h in self.詞 and (not _有(self.詞[h]['原形'], '快慢的名字', '一段路', '單趟', '去向', '一趟', '長度的名字', '去的那趟', '回來的那趟')) and (not 是一趟(self.詞[h]['原形']))))]
        屬 = [r['誰'] for r in self.角 if r['角色'] == '屬' and self.詞.get(r['號'], {}).get('原形') in 查.用處的字('快慢的名字')]
        們 = list({(self.代.get(h) or self.詞.get(h) or {'原字': h})['原字'].lower(): h for h in 屬}.values()) or 們
        if any((self.代.get(h, {}).get('原字', '').lower() in ('their', 'they', 'them') for h in 們)):
            return '？'
        return '' if not 們 else 們[0] if len(們) == 1 else '？'

def _每段多長(句: _一句):
    字, 段 = ([w for _, w in 句.字們], lambda c: bool(c) and _有(c['原形'], '一段路', '單趟', '去向'))
    if not 1 <= len(句.長們) <= 2 or len({(n['值'], c['原形']) for n, c in 句.長們}) != 1 or (not 句.沒有別的字('equal', 'same', 'away', 'twice', 'to', 'from', 'of')):
        return None
    if any((c['型別'] == '時間' and c['號'] not in 句.單位卡 and (not _有(c['原形'], '一趟', '一段路', '單趟', '去向')) for c in 句.詞.values())):
        return None
    if any((r['依據'] in ('against', 'with', 'into') and (not _有(句.詞.get(r['誰'], {}).get('原形', ''), '一段路')) for r in 句.角)):
        return None
    卡, 回, 兩 = (句.長們[0][1], any((_有(w, '回來') for w in 字)), [c for n, c in 句.別的數 if n['值'] == '2'])
    if len(句.別的數) != len(兩) or len(兩) > 1:
        return None
    if len(句.長們) == 2:
        return True if 回 and (not 兩) else None
    每 = any((_有(w, '每一個') and w.lower() != 'per' or w.lower() == 'both' for w in 字)) and any((段(c) for c in 句.詞.values()))
    裝 = {r['號'] for r in 句.角 if r['角色'] == '內' and r['誰'] == 卡['號']}
    同長 = any((c['號'] in 裝 and (c in 兩 or _有(c['原形'], '長度的名字')) for c in 句.詞.values()))
    if 每 and (not 兩 or 段(兩[0])) or (兩 and 段(兩[0]) and 同長):
        return any((段(c) and _有(c['原形'], '單趟', '去向') for c in 句.詞.values()))
    if not 兩 and 回 and any((w.lower() in ('away', 'there') for w in 字)):
        return True
    return False if 兩 and (not 兩[0]) or (any((w.lower() == 'twice' for w in 字)) and any((__import__('文法部件').走動(v['原形']) for v in 句.動.values()))) else None

def _快配哪段(句: _一句) -> list | None:
    段們 = [段 for _, 段 in 句.記號()]
    if 句.長們:
        段們 = [段 for 位, 段 in 句.記號() if 位 > max((int(c['位']) for _, c in 句.長們))]
        段們 = 段們[-2:] if len(段們) > 2 else 段們
    if len(句.快們) == 1:
        return [段們[0]] if len(段們) == 1 else [0] if not 段們 else None
    if len(句.快們) != 2:
        return None
    if not 段們:
        return [1, 2]
    if 段們 == [2] and [位 for 位, _ in 句.記號()][-1] > int(句.快們[0][0]['位']):
        return [1, 2]
    return 段們 if sorted(段們) == [1, 2] else None

def _分成幾段(寫, 句: _一句) -> bool:
    from 事實_做量 import 是一趟
    段們 = [(n, c) for n, c in 句.別的數 if c and _有(c['原形'], '一段路')]
    走的 = 句.走的()
    if len(段們) != 1 or len(句.別的數) != 1 or 句.長們 or 句.快們 or (走的 in ('', '？')) or (not 句.沒有別的字()):
        return False
    if any((h not in (走的, 段們[0][1]['號']) and (not 是一趟(c['原形'])) for h, c in 句.詞.items())) or not any((r['號'] == next(iter(句.動)) and r['誰'] == 段們[0][1]['號'] for r in 句.角)):
        return False
    動 = next(iter(句.動.values()))
    if not __import__('文法部件').走動(動['原形']) and (not any((是一趟(c['原形']) for c in 句.詞.values()))):
        return False
    名 = lambda d: 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    寫.筆.寫('量', 寫.人(走的), 名(段們[0][1]), 寫.數(段們[0][0]), 角色='分幾段', 依=(名(動),))
    _交代(寫, 句)
    for d in 句.詞.values():
        寫.筆.用到('哪一段路', int(d['位']), int(d['位']) + len(d['原字']))
    return True

def _一段自己說(寫, 句: _一句) -> bool:
    import 單位換算
    import 文法部件
    from 事實_做量 import 是一趟
    from 概念.走一段 import 是路
    import 數詞
    主們, 記 = (句.主們(), 句.記號())
    if 主們 == ['空']:
        主們 = [r['誰'] for r in 句.角 if r['角色'] == '受' and r['誰'] in 句.詞 and (r['誰'] not in 句.單位卡)]
    幾分 = {d['原字'].lower() for d in 句.小字們 for n in 句.料.數 if int(n['位']) <= int(d['位']) < int(n['位']) + len(n['原字'])}
    怎麼走 = {m['修'].lower() for m in 句.料.修 if m['號'] in 主們 and (文法部件.走動(m['修'].lower()) or 是一趟(m['修']))}
    if len(主們) != 1 or 主們[0] not in 句.詞 or (not _有(句.詞[主們[0]]['原形'], '一段路', '單趟', '去向')) or (len(記) != 1) or (len(句.快們) != 1) or (len(句.長們) > 1) or (not 句.沒有別的字('of', *數詞.第幾, *幾分, *怎麼走)):
        return False
    時們 = [(n, c) for n, c in 句.別的數 if c and 單位換算.倍(c['原形'], 'minute')]
    if len(時們) != len(句.別的數) or len(時們) + len(句.長們) != 1:
        return False
    誰 = [r['誰'] for r in 句.角 if r['號'] == 主們[0] and r['角色'] == '屬' and (r['誰'] in 句.詞)]
    走的 = [h for h in 誰 if not 是路(句.詞[h]['原形']) and (not 文法部件.走動(句.詞[h]['原形']))]
    用 = {'空', 主們[0], *誰, *句.單位卡, *(c['號'] for _, c in 時們)}
    if len(走的) > 1 or any((h not in 用 and (not 是路(c['原形'])) and (not 文法部件.走動(c['原形'])) for h, c in 句.詞.items())):
        return False
    動 = next(iter(句.動.values()))
    名 = lambda d: 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    他, 色 = (寫.人(走的[0]) if 走的 else '無', f'走·第{記[0][1]}段')
    for 數, 卡 in (*時們, *句.長們):
        寫.筆.寫('做量', 他, 動['原字'], 卡['原字'], 寫.數(數), 角色=色, 依=(名(動), 名(卡)))
    數, 卡, 時 = 句.快們[0]
    寫.筆.寫('做率', 他, 動['原字'], 卡['原字'], 時['原形'], 寫.數(數), 角色=色, 依=(名(動), 名(卡), 名(時)))
    _交代(寫, 句)
    return True

def _去回各多久(寫, 句: _一句, 誰或什麼) -> bool:
    import 單位換算
    from 事實_做量 import 是一趟
    時們 = [(n, c) for n, c in 句.別的數 if c and 單位換算.倍(c['原形'], 'minute')]
    記 = 句.記號()
    if len(時們) != 2 or len(句.別的數) != 2 or 句.長們 or 句.快們 or (sorted((段 for _, 段 in 記)) != [1, 2]) or (not int(時們[0][0]['位']) < 記[0][0] < int(時們[1][0]['位']) < 記[1][0]):
        return False
    首 = min(句.動.items(), key=lambda kv: int(kv[1]['位']))
    主 = [r['誰'] for r in 句.角 if r['號'] == 首[0] and r['角色'] == '主']
    用 = {c['號'] for _, c in 時們}
    if 首[1]['原形'] not in ('take', 'spend', 'last') or len(主) != 1 or any((h not in {*用, *主} for h in 句.詞)) or (not 句.沒有別的字('coming', 'came', 'come')):
        return False
    是它 = 主[0] in 句.代 and 句.代[主[0]]['原字'].lower() == 'it' or (主[0] in 句.詞 and 是一趟(句.詞[主[0]]['原形']))
    他 = '無' if 是它 or 主[0] == '空' else 誰或什麼(寫, 主[0])
    名 = lambda d: 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    for (數, 卡), (_, 段) in zip(時們, 記):
        寫.筆.寫('做量', 他, 首[1]['原字'], 卡['原字'], 寫.數(數), 角色=f'走·第{段}段' + ('·回程' if 段 == 2 else ''), 依=(名(首[1]), 名(卡)))
    _交代(寫, 句)
    return True

def _只說快慢(句: _一句) -> bool:
    from 事實_做量 import 是一趟
    誰 = 句.走的()
    return not 句.長們 and 句.沒有別的字() and all((n['值'] == '2' for n, _ in 句.別的數)) and all((c['號'] in 句.單位卡 or c['號'] == 誰 or _有(c['原形'], '快慢的名字', '一段路', '單趟', '去向', '一趟', '去的那趟', '回來的那趟', '回家', '自己就是回來') or 是一趟(c['原形']) for c in 句.詞.values()))

def _交代(寫, 句: _一句) -> None:
    for 位, w in 句.字們:
        寫.筆.用到('哪一段路', 位, 位 + len(w))
    寫.用字(tuple(查.用處的字('去的那趟', '回來', '回來的那趟')), '哪一段路')

@lru_cache(1024)
def 一起說(句: str) -> bool:
    from 基本.查 import 字的用處
    字們 = 句.rstrip('.').split() or ['']
    if not 句.isascii() or '每一個' in 字的用處(字們[-1].lower()) or sum((w[:1].isdigit() for w in 字們)) < 2 or (not any((_有(w, '去的那趟', '回來', '回來的那趟', '後面那個', '快慢的名字', '一段路') or _有(w.rstrip('s'), '快慢的名字', '一段路') for w in 字們))):
        return False
    from . import 行成事實
    from .行成事實_共用 import 不懂
    try:
        角色們 = [x.split()[4] for x in 行成事實.讀(句) if x.startswith('(源 ')]
    except 不懂:
        return False
    return sum(('·第' in x for x in 角色們)) == len(角色們) >= 2

def 讀(寫, 誰或什麼) -> bool:
    if any((n['值'] == 'x' for n in 寫.料.數)):
        return _問整趟(寫) or _問從頭到尾(寫)
    句 = _一句(寫)
    名 = lambda d: 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    動們 = [v for v in 句.動.values() if v['位'] and v['情形'] == '發生']
    if len(動們) == len(句.動) and 動們 and _去回各多久(寫, 句, 誰或什麼):
        return True
    走的 = 句.走的()
    去回 = _每段多長(句) if 句.長們 else None
    if not 動們 or 走的 == '？' or len(動們) != len(句.動):
        return False
    if len(動們) == 1 and (_一段自己說(寫, 句) or _分成幾段(寫, 句)):
        return True
    說快慢的 = any((_有(c['原形'], '快慢的名字') for c in (*句.詞.values(), *句.動.values())))
    if 去回 is None and (not 句.快們 or not _只說快慢(句) or (not (句.記號() and (說快慢的 or len(句.快們) == 2 or any((_有(c['原形'], '一段路') for c in 句.詞.values()))) or (說快慢的 and len(句.快們) == 2)))):
        return False
    段們 = _快配哪段(句) if 句.快們 else []
    if 段們 is None:
        return False
    他 = 誰或什麼(寫, 走的) if 走的 else '無'
    動 = 動們[0]
    兩 = tuple((名(n) for n, _ in 句.別的數)) + tuple((名(n) for n in 句.料.數 if n['值'] in ('each', 'every', 'both')))
    if 去回 is not None:
        量們 = [寫.數(n) for n, _ in 句.長們]
        for i in (0, 1):
            卡 = 句.長們[min(i, len(句.長們) - 1)][1]
            寫.筆.寫('做量', 他, 動['原字'], 卡['原字'], 量們[min(i, len(量們) - 1)], 角色=f'走·第{i + 1}段' + ('·回程' if i and 去回 else ''), 依=(名(動), 名(卡), *兩))
    回字 = any((_有(w, '回來', '回來的那趟', '自己就是回來') for _, w in 句.字們))
    for (數, 卡, 時), 段 in zip(句.快們, 段們):
        寫.筆.寫('做率', 他, 動['原字'], 卡['原字'], 時['原形'], 寫.數(數), 角色=f'走·第{段}段' + ('·回程' if 段 == 2 and (去回 or 回字) else '') if 段 else '走·每一段', 依=(名(動), 名(卡), 名(時), *兩))
    _交代(寫, 句)
    return True

def _問整趟(寫) -> bool:
    import 文法部件
    import 詞形
    from 事實_做量 import 是一趟, 是哪種單位
    料 = 寫.料
    名 = lambda d: 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    幾 = [n for n in 料.數 if n['值'] != '1']
    主 = [r['誰'] for r in 料.角 if r['角色'] == '主']
    if len(幾) != 1 or 幾[0]['值'] != 'x' or len(料.動) != 1 or (len(主) != 1) or (主[0] not in 料.詞):
        return False
    動, 頭 = (next(iter(料.動.values())), 料.詞[主[0]])
    if _有(頭['原形'], '快慢的名字'):
        return _問平均多快(寫, 頭, 動, 幾[0])
    修 = lambda 號: [m['修'] for m in 料.修 if m['號'] == 號]
    單 = [d for d in (*料.詞.values(), *料.字.values()) if 是哪種單位(d['原形']) == '時' and d['原形'] != 'time' or d['原形'] == 'long']
    趟們 = [c for c in 料.詞.values() if 是一趟(c['原形']) and c['原形'] != 'time' and (c['號'] not in {d['號'] for d in 單})]
    餘 = {*料.詞} - {頭['號']} - {c['號'] for c in 趟們} - {d['號'] for d in 單} - {r['誰'] for r in 料.角 if r['號'] == 頭['號'] and r['角色'] == '屬'}
    if len(單) > 1 or len(趟們) > 1 or 餘:
        return False
    if 頭['原形'] == 'time' and 動['原形'] == 'be':
        事 = [w for w in 修(頭['號']) if not _有(w, '全部')]
        if len(事) == len(修(頭['號'])) or len(事) > 1 or (not (事 or 趟們)) or any((not 文法部件.走動(詞形.動詞原形(w) or w) and (not 是一趟(w)) for w in 事)) or (趟們 and any((not _有(w, '全部', '來回') for w in 修(趟們[0]['號'])))):
            return False
        屬 = 料.誰(頭['號'], '屬')
        色, 他 = ('走·整趟' + ('·在動' if any((w.endswith('ing') and 詞形.動詞原形(w) != 'travel' for w in 事)) else ''), 寫.人(屬[0]) if 屬 else '無')
    elif 趟們 == [頭] and 動['原形'] in ('last', 'take') and 單 and (單[0]['原形'] == 'long'):
        色, 他 = ('做', 寫.人(頭['號']))
    else:
        return False
    單 = 單[0] if 單 else 頭
    寫.筆.寫('做量', 他, 動['原字'], 單['原字'], 寫.數(幾[0]), 角色=色, 依=(名(動), 名(單)))
    for d in (*料.字.values(), *料.詞.values(), *料.代.values(), 動):
        寫.筆.用到('哪一段路', int(d['位']), int(d['位']) + len(d['原字']))
    for m in 料.修:
        寫.筆.用到('哪一段路', int(m['位']), int(m['位']) + len(m['修']))
    return True

def _問平均多快(寫, 頭, 動, 幾) -> bool:
    from 事實_做量 import 是一趟
    料 = 寫.料
    修 = lambda 號: [m['修'].lower() for m in 料.修 if m['號'] == 號]
    if 動['原形'] != 'be' or any((w != 'average' and (not _有(w, '全部')) for w in 修(頭['號']))):
        return False
    誰 = [r['誰'] for r in 料.角 if r['號'] == 頭['號'] and r['角色'] in ('屬', '內', '到', '處') and (r['誰'] in 料.詞)]
    趟們 = [h for h in 誰 if 是一趟(料.詞[h]['原形']) or (__import__('文法部件').走動(料.詞[h]['原形']) and 料.詞[h]['型別'] not in ('車', '人'))]
    from 概念.幾段路 import 叫第幾段
    段 = 0
    for h in 誰:
        if (n := 叫第幾段([*修(h), 料.詞[h]['原形']])):
            段, 趟們 = (n, [h])
        elif h in 趟們 and any((_有(w, '回來的那趟', '回來') for w in 修(h))):
            段 = 2
    人們 = [h for h in 誰 if h not in 趟們]
    if not 段 and 'average' not in 修(頭['號']):
        return False
    if {*料.詞} != {頭['號'], *誰} or len(趟們) > 1 or len(人們) > 1 or (not 段 and any((not _有(w, '全部', '來回') for h in 趟們 for w in 修(h)))) or any((修(h) for h in 人們)) or any((料.詞[h]['型別'] in ('時間', '度量', '單位') for h in 人們)):
        return False
    if any((n['值'] not in ('x', '1') for n in 料.數)) or (not 段 and any((_有(d['原形'], '回來', '回來的那趟', '去的那趟') for d in 料.字.values()))):
        return False
    名 = lambda d: 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    寫.筆.寫('做率', 寫.人(人們[0]) if 人們 else '無', 動['原字'], 頭['原字'], 頭['原字'], 寫.數(幾), 角色=f'走·第{段}段·平均' if 段 else '走·整趟', 依=(名(動), 名(頭)))
    for d in (*料.字.values(), *料.詞.values(), *料.代.values(), 動):
        寫.筆.用到('哪一段路', int(d['位']), int(d['位']) + len(d['原字']))
    for m in 料.修:
        寫.筆.用到('哪一段路', int(m['位']), int(m['位']) + len(m['修']))
    return True

def _問從頭到尾(寫) -> bool:
    料 = 寫.料
    幾 = [n for n in 料.數 if n['值'] != '1']
    if len(幾) != 1 or 幾[0]['值'] != 'x' or len(料.動) != 1:
        return False
    (號, 動), = 料.動.items()
    主, 從, 到 = (料.誰(號, 格) for 格 in ('主', '從', '到'))
    if 動['原形'] not in ('pass', 'elapse') or not len(主) == len(從) == len(到) == 1 or 主[0] != 幾[0]['跟'] or (料.詞.get(主[0], {}).get('型別') != '時間'):
        return False
    頭, 尾 = (料.詞.get(從[0], {}), 料.詞.get(到[0], {}))
    if 頭.get('原形') not in ('start', 'beginning') or 尾.get('原形') not in ('end', 'finish'):
        return False
    事們 = [料.誰(x, '內') for x in (從[0], 到[0])]
    if any((len(x) != 1 or x[0] not in 料.詞 for x in 事們)) or len(料.詞) != 5 or 料.修:
        return False
    名 = lambda d: 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    甲, 乙 = (料.詞[x[0]] for x in 事們)
    if 甲['原形'] == 乙['原形']:
        return False
    單 = 料.詞[主[0]]
    寫.筆.寫('做量', '無', 動['原字'], 單['原字'], 寫.數(幾[0]), 角色=f"走·整趟·從{甲['原形']}·到{乙['原形']}", 依=(名(動), 名(單)))
    for d in (*料.詞.values(), *料.字.values()):
        寫.筆.用到('地方、時候' if d in (甲, 乙) else '從頭到尾', int(d['位']), int(d['位']) + len(d['原字']))
    寫.用字(('from', 'to', 'the', 'of'), '從頭到尾')
    return True
