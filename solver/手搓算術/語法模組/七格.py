# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import 螺旋語 as 語
_有的 = ('有', '是')
_對面 = {'交出去': '拿到', '拿到': '交出去', '用錢換出去': '用錢換進來', '用錢換進來': '用錢換出去'}
_各做各的 = ('做', '做出', '移動', '用掉')
_換手 = ('交出去', '用錢換出去', '拿到', '用錢換進來')
_同邊 = ({'交出去', '用錢換出去'}, {'拿到', '用錢換進來'})

@functools.lru_cache(maxsize=256)
def _讀(句: str) -> tuple:
    import 接基本行
    return 接基本行.基本行(句)

def 格們(句: str) -> list:
    行 = _讀(句)
    取 = lambda 種: 語.取欄(行, 種)
    詞, 代 = ({d['號']: d for d in 取('詞') if d['位'] != ''}, {d['號']: d for d in 取('代')})
    看情況 = {d['號'] for d in 取('類') if '看情況' in d['依據']}
    角, 類, 動 = (取('角'), {d['號']: d['類'] for d in 取('類')}, {d['號']: d for d in 取('動') if d['位'] != ''})
    修: dict = {}
    for d in 取('修'):
        修.setdefault(d['號'], []).append(d['修'].lower())
    字 = {d['號']: d['原形'].lower() for d in 取('字')}

    def 叫(h):
        if h in 代:
            return f"代詞 {代[h]['原字'].lower()}"
        return ' '.join([*修.get(h, []), 詞[h]['原形'].lower() if h in 詞 else 字.get(h, '')]).strip()
    出 = []
    for n in 取('數'):
        if n['位'] == '' or (n['值'] == '1' and n['原字'].lower() in ('a', 'an', 'the', '一')):
            continue
        h = n['跟']
        事 = [r['號'] for r in 角 if r['誰'] == h and r['號'] in 動 and (r['角色'] in ('受', '主', '久', '剩'))]
        v = 事[0] if 事 else next(iter(動), '')
        這 = lambda *色: [r['誰'] for r in 角 if r['號'] == v and r['角色'] in 色]
        主 = [x for x in 這('主') if x != h]
        處 = [r['誰'] for r in 角 if r['號'] == h and r['角色'] == '處'] or 這('處') or [x for x in 主 if x in 詞 and 詞[x]['型別'] in ('地方', '容器', '家具')]
        出.append({'數': n['原字'], '位': int(n['位']), '值': n['值'], '怎麼跟': n['怎麼跟'], '誰': {叫(x) for x in 主 if x in 詞 or x in 代}, '什麼': 詞[h]['原形'].lower() if h in 詞 else '', '型': 詞[h]['型別'] if h in 詞 else '', '樣': {w for w in 修.get(h, [])}, '在哪': {叫(x) for x in 處 if x in 詞 or x in 代}, '何時': {叫(x) for x in 這('時')} - {''}, '受': any((r['誰'] == h and r['號'] == v and (r['角色'] == '受') for r in 角)), '動': 動[v]['原形'].lower() if v else '', '類': 類.get(v, ''), '情形': 動[v]['情形'] if v else '', '靜': 類.get(v, '') in _有的 and v not in 看情況})
    return 出

def 比何時(甲: set, 乙: set):
    if not 甲 or not 乙:
        return None
    import 描述入口
    果 = []
    for a in 甲:
        for b in 乙:
            if a == b:
                果.append(True)
            elif any((a.split()[-1] in 排 and b.split()[-1] in 排 for 排 in 描述入口.字表()['先後的日子'])):
                果.append(a.split()[-1] == b.split()[-1])
            elif a.split()[-1] == b.split()[-1] and len(a.split()) > 1 and (len(b.split()) > 1):
                果.append(False)
    return True if True in 果 else False if 果 else None

def _比較晚(甲: set, 乙: set) -> bool:
    import 描述入口
    序 = {'last': 0, 'this': 1, 'next': 2}
    for a in 甲:
        for b in 乙:
            (*前, 末), (*前二, 末二) = (a.split(), b.split())
            if 末 == 末二 and 前 and 前二 and ({前[0], 前二[0]} <= {*序}):
                return 序[前[0]] > 序[前二[0]]
            if 描述入口._比較早(末二, 末):
                return True
    return False

def _還在(甲: set, 乙: set) -> bool:
    import 描述入口
    return any((描述入口._比較早(a.split()[-1], b.split()[-1]) for a in 甲 for b in 乙))

def 比動作(問: dict, 事: dict):
    if not 問['動'] or 問['靜'] or 事['靜'] or (not 事['動']):
        return None
    if 問['動'] == 事['動']:
        return True
    if not 問['類'] or not 事['類']:
        return None
    if 問['類'] == 事['類']:
        return None if 問['類'] not in _各做各的 or _也算(問['動'], 事['動']) or _也算(事['動'], 問['動']) else False
    if _對面.get(問['類']) == 事['類'] or (any(({問['類'], 事['類']} <= x for x in _同邊)) and '用錢' not in 問['類']):
        return None
    return False

@functools.lru_cache(maxsize=4096)
def _也算(大: str, 小: str) -> bool:
    from 詞網帳 import wn
    上 = {h for y in wn.synsets(小, 'v') for p in y.hypernym_paths() for h in p}
    return bool(上 & set(wn.synsets(大, 'v')))

def 比誰(問: dict, 事: dict):
    名 = lambda s: {x for x in s if not x.startswith('代詞')}
    if not 名(問['誰']) or 名(問['誰']) != 問['誰'] or 名(事['誰']) != 事['誰'] or (not 事['誰']):
        return None
    return bool(問['誰'] & 事['誰'])
_活的 = ('植物', '動物', '人', '一群人')

def _切(題: str) -> tuple:
    import 題文正規
    句們 = 題文正規.切句(題)
    return ([s for s in 句們[:-1]], 句們[-1] if 句們 else '')

def _問的(問: str):
    x們 = [g for g in 格們(問) if g['值'] == 'x']
    return x們[0] if len(x們) == 1 and len(格們(問)) == 1 else None

def 讀得動(題: str) -> bool:
    import 題文正規
    try:
        return all((_讀(s) is not None for s in 題文正規.切句(題)))
    except TypeError:
        return False

def _收的人(句: str) -> set:
    行 = _讀(句)
    人 = {d['號']: d['原形'].lower() for d in 語.取欄(行, '詞') if d['型別'] in ('人', '一群人')}
    分 = {d['號'] for d in 語.取欄(行, '動') if d['原形'] == 'share' or _也算('divide', d['原形'])}
    return {人[r['誰']] for r in 語.取欄(行, '角') if r['誰'] in 人 and (r['角色'] in ('到', '處') or (r['角色'] == '主' and r['號'] in 分))}

def _對面有說(q: dict, 身: list) -> bool:
    if q['類'] not in _對面 or not q['誰']:
        return False
    收 = set().union(*(_收的人(s) for s in 身 if any((g['什麼'] == q['什麼'] and (q['類'] == '拿到' or g['類'] == _對面[q['類']]) for g in 格們(s)))))
    if q['類'] == '拿到':
        自己 = [g['誰'] for s in 身 for g in 格們(s) if g['什麼'] == q['什麼'] and g['類'] in _同邊[1]]
        收 |= set().union(*自己) | (q['誰'] if 自己 and any((x.startswith('代詞') for 們 in (*自己, q['誰']) for x in 們)) else set())
    return q['誰'] <= 收

def 沒說過(題: str) -> str:
    身, 問 = _切(題)
    q = _問的(問)
    if not q or not q['什麼'] or 語.取欄(_讀(問), '連'):
        return ''
    全 = [g for s in 身 for g in 格們(s)]
    事們 = [g for g in 全 if g['什麼'] == q['什麼']]
    時 = [None if q['靜'] and _還在(g['何時'], q['何時']) else 比何時(q['何時'], g['何時']) for g in 事們]
    if 時 and all((x is False for x in 時)) and (not any((_提過時候(s, q['何時']) for s in 身))):
        return f"何時：問的是 {'、'.join(sorted(q['何時']))}，題目說的都是別的時候"
    if q['情形'] == '發生' and q['受'] and (q['類'] in (*_換手, *_各做各的)) and (not {r['角色'] for r in 語.取欄(_讀(問), '角')} & {'剩', '帶'}) and all((_幾件(s, q['什麼']) for s in 身)) and 事們 and all((g['類'] in (*_換手, *_各做各的) and g['動'] and g['受'] and (比動作(q, g) is not True) for g in 事們)) and any((比動作(q, g) is False for g in 事們)) and (not _對面有說(q, 身)) and (not _提過動作(身, q['動'])):
        return f"動作：問的是 {q['動']}，題目沒有人做這件事"
    同 = [g for g in 全 if g['受'] and 比動作(q, g) is True]
    if 同 and 事們 and all((g['靜'] for g in 事們)) and all((g['什麼'] != q['什麼'] and g['型'] in _活的 and (g['型'] != q['型']) for g in 同)):
        return f"什麼：問 {q['動']} 幾個 {q['什麼']}，題目 {q['動']} 的是 {同[0]['什麼']}"
    專 = {d['原形'].lower() for d in 語.取欄(_讀(問), '詞') if d['型別'] == '人' and d['原字'][:1].isupper()}
    有的字 = {d['原形'].lower() for s in 身 for 種 in ('詞', '字') for d in 語.取欄(_讀(s), 種)}
    只有他 = any((語.取欄(_讀(x), '代') for x in 身)) and (not any((d['型別'] == '人' and d['原字'][:1].isupper() for x in 身 for d in 語.取欄(_讀(x), '詞'))))
    if 事們 and (not 只有他) and (沒 := next((x for x in sorted((q['誰'] | _收的人(問)) & 專) if not any((w.startswith(x) or x.startswith(w) for w in 有的字 if w))), '')):
        return f'誰：問的是 {沒}，題目沒提過'
    return ''

def _提過時候(句: str, 何時: set) -> bool:
    行 = _讀(句)
    修 = {}
    for d in 語.取欄(行, '修'):
        修.setdefault(d['號'], []).append(d['修'].lower())
    return bool(何時 & {' '.join([*修.get(d['號'], []), d['原形'].lower()]) for d in 語.取欄(行, '詞')})

def _提過動作(身: list, 動: str) -> bool:
    return any((d['原形'].lower() == 動 for s in 身 for d in 語.取欄(_讀(s), '動')))

def 只留(題: str) -> str | None:
    身, 問 = _切(題)
    q = _問的(問)
    if not q or not 身 or (not q['什麼']) or (q['情形'] != '發生') or (len(q['何時']) > 1) or (not q['靜'] and q['類'] not in (*_換手, *_各做各的, *_有的)) or (q['靜'] and (not q['何時'])) or ({r['角色'] for r in 語.取欄(_讀(問), '角')} & _不單純) or any((d['哪種'] in ('比多少', '又一份', '其餘') for d in 語.取欄(_讀(問), '用處'))):
        return None
    件 = [_幾件(s, q['什麼']) for s in 身]
    if None in 件:
        return None
    丟 = [k for k, 們 in enumerate(件) if 們 and all((_無關(q, g) for g in 們))]
    留 = [k for k, 們 in enumerate(件) if 們 and k not in 丟]
    if any((_無關(q, g) for k in 留 for g in 件[k])):
        return None
    if not q['靜'] and sum((g['靜'] for k in 留 for g in 件[k])) > 1:
        return None
    if not 丟 or not 留 or any((_牽連(身[k], 身[k + 1:], [身[j] for j in 留]) for k in 丟)):
        return None
    return ' '.join([*(s for k, s in enumerate(身) if k not in 丟), 問])
_不單純 = {'比', '倍', '每', '剩', '內', '帶', '久', '屬'}

def _幾件(句: str, 什麼: str):
    行, 事 = (_讀(句), 格們(句))
    if 語.取欄(行, '疑') or 語.取欄(行, '連') or {r['角色'] for r in 語.取欄(行, '角')} & _不單純:
        return None
    if not 事:
        return [] if all((d['類'] in _有的 for d in 語.取欄(行, '類'))) else None
    好 = len(事) == len(語.取欄(行, '類')) and all((g['受'] and g['怎麼跟'] == '幾個' and (g['情形'] in ('發生', '沒說')) and (g['什麼'] == 什麼) and g['值'][:1].isdigit() for g in 事))
    return 事 if 好 else None

def _無關(q: dict, g: dict) -> bool:
    if 比何時(q['何時'], g['何時']) is False:
        return not q['靜'] or _比較晚(g['何時'], q['何時'])
    if q['靜']:
        return False
    return 比動作(q, g) is False or (比動作(q, g) is True and 比誰(q, g) is False)

def _牽連(句: str, 後面: list, 留的: list) -> bool:
    詞們 = [d for d in 語.取欄(_讀(句), '詞')]
    人 = {d['原字'] for d in 詞們 if d['型別'] == '人' and d['原字'][:1].isupper()}
    for s in 留的:
        行 = _讀(s)
        if any((r['角色'] in ('比', '倍') for r in 語.取欄(行, '角'))) and 人 & {d['原字'] for d in 語.取欄(行, '詞')}:
            return True
        if 人 and s in 後面 and 語.取欄(行, '代'):
            return True
    return False
