# -*- coding: utf-8 -*-
from __future__ import annotations
from functools import lru_cache

def _表() -> dict:
    import 載入
    return 載入.表('常識/在那裡的身分.json')

@lru_cache(512)
def 算(小: str, 大: str):
    import 文法部件
    import 載入
    import 詞形
    from 詞網帳 import wn
    根 = lambda w: 詞形.幹(w.lower().split()[-1]) or w.lower().split()[-1]
    表, 小, 大 = (_表(), 根(小), 根(大))
    if 大 not in 表['身分'] or 小 == 大 or '人' not in 文法部件.型別(小):
        return False
    if 小 in 表['在那裡做事']:
        return False
    if 小 in 表['也是平常人'] or 小 in 表['身分'] or 小 in 載入.表('描述入口.json')['泛稱的人']:
        return True
    往上 = {h.name() for s in wn.synsets(小, 'n')[:2] for h in s.closure(lambda x: x.hypernyms())}
    return False if 往上 & {*表['在那裡做事的類']} else None

def 看過(小: str, 大: str) -> bool:
    import 詞形
    大根 = 大.lower().split()[-1]
    return (詞形.幹(大根) or 大根) in (*_表()['身分'], *_表()['加入才是']) and 算(小, 大) is not None

def 不是加入的(句們: list) -> bool:
    import 基本
    import 螺旋語 as 語
    import 文法部件
    問 = {d['原形'].lower() for d in 語.取欄(基本.讀(句們[-1]), '詞')} if 句們 else set()
    for 物 in {*_表()['加入才是']} & 問:
        for 句 in 句們[:-1]:
            行 = 基本.讀(句)
            詞 = {d['號']: d['原形'].lower() for d in 語.取欄(行, '詞')}
            動 = {d['號']: d['原形'].lower() for d in 語.取欄(行, '動')}
            for d in 語.取欄(行, '角'):
                if d['角色'] == '主' and d['誰'] in 詞 and (詞[d['誰']] != 物) and ('人' in 文法部件.型別(詞[d['誰']])) and (動.get(d['號'], 'have') not in (*_表()['加入才是'][物], 'have', 'be')):
                    return True
    return False

def _在哪裡有(表: list, 人的) -> dict:
    return {(f[3], f[4]) for f in 表 if f[0] in ('量', '裝載') and len(f) > 5 and (not 人的(f[3]))}

def 誰的地方(物: str, 前: list, 帳) -> dict:
    提過 = 帳.提過
    人的 = lambda k: k not in 提過 or 提過[k].類 in ('人', '一群人')
    有 = [(帳.填.get(p, p), o) for p, o in _在哪裡有(前, lambda k: 人的(帳.填.get(k, k)))]
    import 詞形
    泛 = 物 in 提過 and (詞形.幹((w := 提過[物].字.lower().split()[-1])) or w) in (*_表()['沒說男女大小'], *_表()['身分'])
    return {p: f'{提過[p].字} 有 {提過[o].字}，走進去的就是' for p, o in 有 if 物 in 提過 and o in 提過 and (算(提過[物].字, 提過[o].字) is not False or (泛 and 人的(o)))}

def 是哪一種沒說(表上: list, 要: list, 提過: dict) -> str:
    import 詞形
    if len(要) != 6 or 要[0] != '量' or 要[3] not in 提過 or (要[4] not in 提過):
        return ''
    根 = lambda k: 詞形.幹((w := 提過[k].字.lower().split()[-1])) or w
    人的 = lambda k: k in 提過 and 提過[k].類 in ('人', '一群人')
    那裡 = {f[4] for f in 表上 if f[0] == '量' and len(f) > 5 and (f[3] == 要[3])}
    泛 = {*_表()['沒說男女大小'], *_表()['身分']}
    if 要[4] not in 那裡 or not 人的(要[4]) or 根(要[4]) in (*_表()['身分'], *_表()['加入才是'], 'person', 'people'):
        return ''
    來 = lambda f: int(f[2][1:]) <= int(要[2][1:])
    進出 = next((f for f in 表上 if f[0] == '移轉' and 要[3] in f[3:5] and (f[5] in 提過) and (f[5] not in 那裡) and (根(f[5]) in 泛) and (根(f[5]) != 根(要[4])) and 來(f)), None)
    return f'進出的那幾個 {提過[進出[5]].字} 是不是 {提過[要[4]].字}，沒說' if 進出 else ''

def 換成(表上: list, 要: list, 提過: dict, 動作=lambda f: ''):
    人的號 = lambda k: k in 提過 and 提過[k].類 in ('人', '一群人')
    有 = _在哪裡有(表上, 人的號)
    if len(要) == 7 and 要[0] == '移轉' and (要[5] in 提過) and any((f[0] == '移轉' and f[5] == 要[5] and (not str(f[6]).isdigit()) for f in 表上)):
        們 = {o for _, o in 有 if o in 提過 and 算(提過[要[5]].字, 提過[o].字)}
        if len(們) != 1 or 要[5] in {o for _, o in 有} or len({f[3] for f in 表上 if f[0] == '量' and f[4] in 們}) != 1:
            return (表上, 要)
        那處 = {f[3] for f in 表上 if f[0] == '量' and f[4] in 們}
        同處 = lambda f: {x for x in f[3:5] if x != '外' and (not 人的號(x))} <= 那處 and bool({*f[3:5]} & 那處)
        if not 同處(要) or not all((同處(f) for f in 表上 if f[0] == '移轉' and f[5] == 要[5])):
            return (表上, 要)
        換 = lambda f: [*f[:5], *們, f[6]] if f[0] == '移轉' and len(f) == 7 and (f[5] == 要[5]) else f
        return ([換(f) for f in 表上], 換(要))
    if len(要) != 6 or 要[0] != '量' or 要[3] not in 提過 or (要[4] not in 提過):
        return (表上, 要)
    處, 物, 出 = (要[3], 要[4], [])
    if (處, 物) not in 有:
        import 詞形
        那裡的 = [o for p, o in 有 if p == 處 and o in 提過]
        if (詞形.幹((w := 提過[物].字.lower().split()[-1])) or w) not in ('person', 'people') or len(那裡的) != 1 or (詞形.幹((w := 提過[那裡的[0]].字.lower().split()[-1])) or w) not in _表()['身分']:
            return (表上, 要)
        換好 = 換成(表上, [*要[:4], 那裡的[0], 要[5]], 提過, 動作)
        return (表上 if isinstance(換好, str) else 換好[0], 要)
    並排 = {o for p, o in 有 if p == 處 and o != 物 and (o in 提過) and (算(提過[o].字, 提過[物].字) is True)}
    for f in 表上:
        if 並排 & {*map(str, f[3:])} and f[0] in ('量', '移轉') and (處 in f[3:5]):
            continue
        if f[0] == '移轉' and len(f) == 7 and (處 in f[3:5]) and (f[5] != 物) and (f[5] in 提過) and ((處, f[5]) not in 有):
            import 詞形
            根 = lambda k: 詞形.幹((w := 提過[k].字.lower().split()[-1])) or w
            加入 = _表()['加入才是'].get(根(物))
            if 加入 and 動作(f).split('·')[0] in 加入 and (根(f[5]) not in _表()['在那裡做事']):
                出.append([*f[:5], 物, f[6]])
                continue
            if (是 := 算(提過[f[5]].字, 提過[物].字)) is None:
                return f'{提過[f[5]].字} 算不算 {提過[物].字}，看不出來'
            if not 是 and (加入 or 根(物) in _表()['身分']):
                continue
            f = [*f[:5], 物, f[6]] if 是 else f
        出.append(f)
    return (出, 要)
