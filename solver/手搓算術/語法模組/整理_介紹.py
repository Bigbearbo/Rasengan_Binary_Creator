# -*- coding: utf-8 -*-
import 螺旋語 as 語
import 詞形

def _介紹(句: str) -> tuple:
    import 基本
    from 基本.查 import 用處的字
    行 = 基本.讀(句)
    詞, 動 = ({d['號']: d for d in 語.取欄(行, '詞')}, 語.取欄(行, '動'))
    if len(動) != 1 or (動[0]['原形'] != 'be' and 動[0]['原形'] not in 用處的字('待在那裡的動作')):
        return ()
    角 = [d for d in 語.取欄(行, '角') if d['號'] == 動[0]['號'] and d['誰'] in 詞]
    那裡有 = any((d['角色'] == '受' for d in 角))
    主 = [d['誰'] for d in 角 if d['角色'] == ('受' if 那裡有 else '主')]
    地 = [d['誰'] for d in 角 if d['角色'] in (('主', '處') if 那裡有 else ('處',))]
    if len(主) != 1 or not 地 or 詞[主[0]]['單複'] != '單' or (詞[主[0]]['型別'] in ('人', '數')):
        return ()
    return (int(詞[主[0]]['位']), {int(詞[h]['位']) for h in 地})

def 裝得下的(候: list, 帳, 物: str) -> list:
    from 常識 import 集合
    字 = lambda h: 詞形.單((w := 帳.提過[h].字.split()[-1].lower())) or w if h in 帳.提過 else ''
    部 = [(h, f'{因}、{字(物)} 是 {字(h)} 的一部分') for h, 因 in 候 if 字(h) and 字(物) and (集合.屬於(字(物), 字(h), 用候選=False).get('方式') == '部分')]
    if 部:
        return 部 if len(部) == 1 else 候
    中 = [(h, f'{因}、只有它是裝東西的') for h, 因 in 候 if h in 帳.提過 and 帳.提過[h].類 == '容器']
    不是 = [h for h, _ in 中 if 字(h) and 字(物) and (集合.屬於(字(物), 字(h), 用候選=False).get('值') == 0)]
    return 中 if len(中) == 1 and (not 不是) else 候

def 一個的(候: list, 帳) -> list:
    幾個 = lambda v: v.isdigit() and int(v) > 1
    群 = {帳.填.get(f[4], f[4]) for f in 帳.事實 if f[0] == '量' and len(f) > 5 and 幾個(str(f[5]))}
    return [c for c in 候 if c[0] not in 群] or 候

def 剛動過的(候: list, 空: dict, f: list, 帳, 旁=()) -> list:
    from 事實種類 import 拿
    from 基本.查 import 用處的字
    if 空['缺'] != '東西' or 空['原字'].split('@')[0].lower().split(' ')[-1] not in 用處的字('其餘') | {'remainder'}:
        return 候
    動過 = [(帳.填.get(g[3], g[3]), o) for g in 帳.事實 if g[1] != f[1] and (g[0] == '取分' or 拿(g[0]).搬東西) and ('x' not in map(str, g)) for o in [帳.填.get(g[5], g[5])] if o in 帳.提過]
    誰們 = {帳.填.get(x, x) for x in 旁}
    動過 = [o for p, o in 動過 if p in 誰們] or [o for _, o in 動過]
    return [(動過[-1], '剛動過的是這一種，剩下的就是它')] if 動過 else 候

def 剩在原來那裡(候: list, f: list, 說的: str, 帳) -> list:
    if len(候) < 2 or f[0] != '量' or 說的 != '剩下':
        return 候
    真 = lambda x: 帳.填.get(x, x)
    搬 = [g for g in 帳.事實 if g[0] == '移轉' and g[1] != f[1] and (真(g[5]) == 真(f[4]))]
    if not 搬:
        return 候
    少過, 拿到 = ({真(g[3]) for g in 搬}, 真(搬[-1][4]))
    return [(h, f'{因}、剩下的在被拿走的那裡') for h, 因 in 候 if h != 拿到 or h in 少過] or 候

def 挑(候: list, 行們: list) -> list:
    前, 那些, 主角, 說到 = (None, {c[0] for c in 候}, {}, set())
    for x in 行們:
        if x.startswith('(佔 ') and len((f := x.strip('()').split())) > 5 and (f[5] == '整塊') and (那些 == {f[3], f[4]}):
            主角[f[4]] = f[1]
            說到 |= 那些
        elif x.startswith('句｜'):
            前 = 語.取欄([x], '句')[0]
        elif 前 and x.startswith('丟｜') and (介 := _介紹(語.取欄([x], '丟')[0]['丟的'])):
            位 = {int(p.rpartition('@')[2]): p.split('=')[0] for p in 前['提到'].split('、') if '@' in p}
            if 位.get(介[0]) in 那些:
                主角[位[介[0]]] = f"句{前['號']}"
                說到 |= {位[介[0]], *(位.get(p) for p in 介[1])}
    return [(h, f'{因}、{主角[h]} 介紹的就是它') for h, 因 in 候 if h in 主角] if len(主角) == 1 and 那些 <= 說到 else 候

def 變過的那個(帳) -> list:
    們 = {帳.填.get(f[3], f[3]): f for f in 帳.事實 if f[0] == '升降'}
    們 = {h: f for h, f in 們.items() if h in 帳.提過 and (not 帳.提過[h].多) and (帳.提過[h].類 not in ('人', '單位'))}
    return [(h, f'{f[1]} 變的就是它') for h, f in 們.items()] if len(們) == 1 else []
