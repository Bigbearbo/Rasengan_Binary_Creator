# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import re
import 文法還原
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

def _前後(依據: str) -> bool:
    from 基本 import 查
    return bool({'往前', '往後'} & {*查.字的用處(依據)})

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
        出.append({'數': n['原字'], '位': int(n['位']), '值': n['值'], '怎麼跟': n['怎麼跟'], '誰': {叫(x) for x in 主 if x in 詞 or x in 代}, '什麼': 詞[h]['原形'].lower() if h in 詞 else '', '型': 詞[h]['型別'] if h in 詞 else '', '樣': {w for w in 修.get(h, [])}, '在哪': {叫(x) for x in 處 if x in 詞 or x in 代}, '何時': {叫(r['誰']) for r in 角 if r['號'] == v and r['角色'] == '時' and (not _前後(r['依據']))} - {''}, '受': any((r['誰'] == h and r['號'] == v and (r['角色'] == '受') for r in 角)), '動': 動[v]['原形'].lower() if v else '', '類': 類.get(v, ''), '情形': 動[v]['情形'] if v else '', '靜': 類.get(v, '') in _有的 and v not in 看情況})
    return 出

def 比何時(甲: set, 乙: set):
    if not 甲 or not 乙:
        return None
    import 讀者寫行
    果 = []
    for a in 甲:
        for b in 乙:
            if a == b:
                果.append(True)
            elif any((a.split()[-1] in 排 and b.split()[-1] in 排 for 排 in 讀者寫行.字表()['先後的日子'])):
                果.append(a.split()[-1] == b.split()[-1])
            elif a.split()[-1] == b.split()[-1] and len(a.split()) > 1 and (len(b.split()) > 1):
                果.append(False)
    return True if True in 果 else False if 果 else None

def _比較晚(甲: set, 乙: set) -> bool:
    import 看表
    序 = {'last': 0, 'this': 1, 'next': 2}
    for a in 甲:
        for b in 乙:
            (*前, 末), (*前二, 末二) = (a.split(), b.split())
            if 末 == 末二 and 前 and 前二 and ({前[0], 前二[0]} <= {*序}):
                return 序[前[0]] > 序[前二[0]]
            if 看表._比較早(末二, 末):
                return True
    return False

def _還在(甲: set, 乙: set) -> bool:
    import 看表
    return any((看表._比較早(a.split()[-1], b.split()[-1]) for a in 甲 for b in 乙))

def 也算做出(問: str, 動: str, 物: str) -> bool:
    from 概念.動作 import 做出來的
    from 時間速度讀者 import 做出通稱
    import 詞形
    return bool(物 and (做出通稱(問) or 也算(問, 動)) and 做出來的(動, 詞形.幹(物) or 物))

def 比動作(問: dict, 事: dict):
    if not 問['動'] or 問['靜'] or 事['靜'] or (not 事['動']):
        return None
    if 問['動'] == 事['動']:
        return True
    if not 問['類'] or not 事['類']:
        return None
    if 問['類'] == '做出' and 問.get('什麼') == 事.get('什麼') and 也算做出(問['動'], 事['動'], 事.get('什麼', '')):
        return True
    if 問['類'] == 事['類']:
        return None if 問['類'] not in _各做各的 or 也算(問['動'], 事['動']) or 也算(事['動'], 問['動']) else False
    if _對面.get(問['類']) == 事['類'] or (any(({問['類'], 事['類']} <= x for x in _同邊)) and '用錢' not in 問['類']):
        return None
    if {問['類'], 事['類']} <= {*_各做各的} and 也算(問['動'], 事['動']):
        return None
    return False

@functools.lru_cache(maxsize=4096)
def 也算(大: str, 小: str) -> bool:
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

def _對面有說(q: dict, 身: list) -> bool:
    if q['類'] not in _對面 or not q['誰']:
        return False
    收 = set().union(*(_收的人(s) for s in 身 if any((g['什麼'] == q['什麼'] and (q['類'] == '拿到' or g['類'] == _對面[q['類']]) for g in 格們(s)))))
    if q['類'] == '拿到':
        自己 = [g['誰'] for s in 身 for g in 格們(s) if g['什麼'] == q['什麼'] and g['類'] in _同邊[1]]
        收 |= set().union(*自己) | (q['誰'] if 自己 and any((x.startswith('代詞') for 們 in (*自己, q['誰']) for x in 們)) else set())
    return q['誰'] <= 收

def _收的人(句: str) -> set:
    行 = _讀(句)
    人 = {d['號']: d['原形'].lower() for d in 語.取欄(行, '詞') if d['型別'] in ('人', '一群人')}
    分 = {d['號'] for d in 語.取欄(行, '動') if d['原形'] == 'share' or 也算('divide', d['原形'])}
    角 = [r for r in 語.取欄(行, '角') if r['誰'] in 人]
    給 = {人[r['誰']] for r in 角 if r['角色'] in ('到', '處')}
    return 給 or {人[r['誰']] for r in 角 if r['角色'] == '主' and r['號'] in 分}

def _走那段路(q: dict, 身: list) -> bool:
    import 描述搬到前面
    import 文法部件
    from 概念 import 相距
    if not q['動'] or not 文法部件.走動(文法部件._原(q['動'])) or (not any((描述搬到前面.住多遠(s) or 相距.讀(_讀(s)) for s in 身))):
        return False
    有的人 = {d['原形'].lower() for s in 身 for d in 語.取欄(_讀(s), '詞') if d['型別'] == '人' and d['原字'][:1].isupper()}
    return not 有的人 or bool(q['誰'] & 有的人) or any((x.startswith('代詞') for x in q['誰']))

@functools.lru_cache(maxsize=1)
def 要的字() -> frozenset:
    import 共用線_還差
    return frozenset(共用線_還差._表['要'])

def 沒說過(題: str) -> str:
    身, 問 = _切(文法還原.前一天是星期幾(題))
    if (換 := (_裝的不一樣(身, 問) or _給的沒提過(身, 問) or _人數對不上(身, 問) or _昨天沒說(身, 問) or _代名詞對不上(身, 問) or _跟誰比沒說(身, 問) or _合起來的不知道一個人(身, 問) or _那樣的沒說(身, 問) or _好壞沒說(身, 問))):
        return 換
    q = _問的(問)
    if not q or not q['什麼'] or 語.取欄(_讀(問), '連'):
        return ''
    import 兩半的動作
    if _走那段路(q, 身) or 兩半的動作.認得(題):
        return ''
    全 = [g for s in 身 for g in 格們(s)]
    事們 = [g for g in 全 if g['什麼'] == q['什麼']]
    時 = [None if q['靜'] and _還在(g['何時'], q['何時']) else 比何時(q['何時'], g['何時']) for g in 事們]
    if 時 and all((x is False for x in 時)) and (not any((_提過時候(s, q['何時']) for s in 身))):
        import 那段幾天
        from 概念 import 一列數第幾個, 哪天幾個
        if 哪天幾個.算到哪天(問):
            return ''
        if any((那段幾天.在那幾天裡(句, 問) for 句 in 身)):
            return ''
        if 一列數第幾個.說得出那格(題):
            return ''
        身低 = ' '.join(身).lower()
        if all((x.startswith('second ') and re.search(f'\\bfirst {re.escape(x[7:])}\\b', 身低) and re.search(f'\\b(?:next|following) {re.escape(x[7:])}\\b', 身低) for x in q['何時'])):
            return ''
        return f"何時：問的是 {'、'.join(sorted(q['何時']))}，題目說的都是別的時候"
    from 常識 import 結果
    if q['情形'] == '發生' and q['受'] and (not (not q['誰'] and q['動'] in 要的字())) and (q['類'] in (*_換手, *_各做各的)) and (not {r['角色'] for r in 語.取欄(_讀(問), '角')} & {'剩', '帶'}) and all((_幾件(s, q['什麼']) for s in 身)) and 事們 and all((g['類'] in (*_換手, *_各做各的) and g['動'] and g['受'] and (比動作(q, g) is not True) for g in 事們)) and any((比動作(q, g) is False for g in 事們)) and (not _對面有說(q, 身)) and (not _提過動作(身, q['動'])) and (not 結果.在說(題)):
        return f"動作：問的是 {q['動']}，題目沒有人做這件事"
    同 = [g for g in 全 if g['受'] and 比動作(q, g) is True]
    if 同 and 事們 and all((g['靜'] for g in 事們)) and all((g['什麼'] != q['什麼'] and g['型'] in _活的 and (g['型'] != q['型']) and (not (g['型'] == '一群人' and q['類'] in _換手)) for g in 同)):
        return f"什麼：問 {q['動']} 幾個 {q['什麼']}，題目 {q['動']} 的是 {同[0]['什麼']}"
    專 = {d['原形'].lower() for d in 語.取欄(_讀(問), '詞') if d['型別'] == '人' and d['原字'][:1].isupper() and (not (d['原字'].isupper() and len(d['原字']) in (2, 3)))}
    有的字 = {d['原形'].lower() for s in 身 for 種 in ('詞', '字') for d in 語.取欄(_讀(s), 種)}
    只有他 = any((語.取欄(_讀(x), '代') for x in 身)) and (not any((d['型別'] == '人' and d['原字'][:1].isupper() for x in 身 for d in 語.取欄(_讀(x), '詞'))))
    沒人 = not any((語.取欄(_讀(x), '代') or any((d['型別'] in ('人', '一群人') for d in 語.取欄(_讀(x), '詞'))) for x in 身))
    if 沒人 and (q['動'] in 要的字() or re.search('(?i)\\b(?:must|should|needs? to|ha(?:s|ve) to)\\b', 問)):
        return ''
    if 事們 and (not 只有他) and (沒 := next((x for x in sorted((q['誰'] | _收的人(問)) & 專) if not any((w.startswith(x) or x.startswith(w) for w in 有的字 if w))), '')):
        return f'誰：問的是 {沒}，題目沒提過'
    return ''

def _數的人做什麼(句: str) -> list:
    行 = _讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    動, 類 = ({d['號']: d['原形'].lower() for d in 語.取欄(行, '動')}, {d['號']: d['類'] for d in 語.取欄(行, '類')})
    角 = 語.取欄(行, '角')
    數的 = {d['跟'] for d in 語.取欄(行, '數') if d['怎麼跟'] in ('幾個', '其中') and (d['值'] == 'x' or d['值'].isdigit()) and (d['跟'] in 詞)}
    return [(詞[甲['誰']]['原形'].lower(), 動[甲['號']], 類.get(甲['號'], ''), 詞[乙['誰']]['原形'].lower()) for 甲 in 角 for 乙 in 角 if 甲['角色'] == '主' and 乙['角色'] == '受' and (甲['號'] == 乙['號']) and (甲['號'] in 動) and (甲['誰'] in 數的) and (乙['誰'] in 詞)]

def _那樣的沒說(身: list, 問: str) -> str:
    問的 = _數的人做什麼(問)
    if len(問的) != 1 or 'x' not in {d['值'] for d in 語.取欄(_讀(問), '數')}:
        return ''
    誰, 動, 類, 物 = 問的[0]
    說過 = {str(d.get('原形') or d.get('修')).lower() for s in 身 for 種 in ('詞', '字', '修', '動') for d in 語.取欄(_讀(s), 種)}
    做的 = [x for s in 身 for x in _數的人做什麼(s) if x[0] == 誰]
    活的 = any((d['型別'] in ('人', '動物') and d['原形'].lower() == 誰 for d in 語.取欄(_讀(問), '詞')))
    from 文法部件 import 型別
    if '人' in 型別(物) and all(('人' in 型別(x[3]) for x in 做的)):
        return ''
    import 單位換算
    if 做的 and all((單位換算.倍(x[3], 物) for x in 做的)):
        return ''
    if 物 in 說過 or not 做的 or (not all((x[1] == 動 or (類 == '有' and 活的) for x in 做的))):
        return ''
    from 詞網帳 import wn
    上 = {h for x in 做的 for y in wn.synsets(x[3], 'n') for p in y.hypernym_paths() for h in p}
    return '' if 上 & set(wn.synsets(物, 'n')) else f'什麼：問的是 {動} {物} 的，題目說的是 {做的[0][1]} {做的[0][3]}'

def _好壞沒說(身: list, 問: str) -> str:
    import 載入
    from 份與整體 import 哪幾種分法
    好 = {*載入.表('常識/兩半.json')['好壞'][0], *載入.表('常識/兩半.json')['會動']}
    人在做 = {r['號'] for r in 語.取欄(_讀(問), '角') if r['角色'] == '主' and r['誰'] in {d['號'] for d in 語.取欄(_讀(問), '詞') if d['型別'] == '人'}}
    問的 = [w for d in 語.取欄(_讀(問), '修') for w in [d['修'].lower()] if w in 好] + [w for d in 語.取欄(_讀(問), '動') + 語.取欄(_讀(問), '字') for w in [d['原字'].lower()] if w in 好 and d['號'] not in 人在做]
    if len({*問的}) != 1 or not any((d['值'] == 'x' for d in 語.取欄(_讀(問), '數'))):
        return ''
    別種 = {'色', '大小', '長短', '形', '材'}
    for s in 身:
        行 = _讀(s)
        if any((d['類'] not in _有的 for d in 語.取欄(行, '類'))):
            return ''
        樣 = [d['修'].lower() for d in 語.取欄(行, '修')] + [d['原字'].lower() for d in 語.取欄(行, '字') if d['號'] in {r['誰'] for r in 語.取欄(行, '角')}]
        if any((not 哪幾種分法(w) & 別種 for w in 樣)):
            return ''
    return f'什麼：問的是 {問的[0]} 的，題目沒說壞了幾個'

def _給誰(句: str) -> list:
    詞 = {d['號']: d for d in 語.取欄(_讀(句), '詞')}
    return [詞[d['誰']] for d in 語.取欄(_讀(句), '角') if d['角色'] in ('到', '為') and d['依據'].lower() in ('for', 'to') and (d['誰'] in 詞) and (詞[d['誰']]['型別'] not in ('時間', '錢', '度量'))]

def _給的沒提過(身: list, 問: str) -> str:
    說的 = [x for s in 身 for x in _給誰(s)]
    有 = {d['原形'].lower() for s in 身 for 種 in ('詞', '字') for d in 語.取欄(_讀(s), 種)}
    for x in _給誰(問):
        if len(說的) > 1 and x['原形'].lower() not in 有 and (x['單複'] == '單') and (not (x['型別'] == '人' and any((y['型別'] == '人' for y in 說的)))):
            return f"給誰：問的是 {x['原字']}，題目說的是 {'、'.join(dict.fromkeys((y['原字'] for y in 說的)))}"
    return ''

def _人數對不上(身: list, 問: str) -> str:
    詞 = {d['號']: d for d in 語.取欄(_讀(問), '詞')}
    名 = {d['原形'] for s in 身 for d in 語.取欄(_讀(s), '詞') if d['型別'] == '人' and d['原字'][:1].isupper()}
    有 = {(d.get('原形') or d['原字']).lower() for s in 身 for 種 in ('詞', '代') for d in 語.取欄(_讀(s), 種)}
    for d in 語.取欄(_讀(問), '數'):
        x = 詞.get(d['跟'])
        if x and x['型別'] == '人' and (d['怎麼跟'] == '幾個') and d['值'].isdigit() and (int(d['值']) > len(名) > 1) and re.search(f"\\bthe {re.escape(d['原字'])} {re.escape(x['原字'])}\\b", 問) and (not 有 & {x['原形'].lower(), 'they', 'i', 'we', 'you', 'my'}):
            return f"誰：問的是 {d['原字']} 個 {x['原字']}，題目只說了 {'、'.join(sorted(名))}"
    return ''

def _昨天沒說(身: list, 問: str) -> str:
    字 = lambda s: {w.lower() for w in re.findall('[A-Za-z]+', s)}
    if 'yesterday' not in 字(問) or not any(('now' in 字(s) for s in 身)):
        return ''
    from 讀者寫行 import 字表
    return '' if any((字(s) & {*map(str.lower, 字表()['哪天的字']), 'ago', 'morning', 'afternoon', 'evening', 'night'} - {'now'} for s in 身)) else '何時：問的是 yesterday，題目沒說哪一件是哪天做的'

def _跟誰比沒說(身: list, 問: str) -> str:
    for i, s in enumerate(身):
        後 = re.fullmatch('([A-Z][a-z]+) ([a-z]+) (?:(?:\\d+|\\w+ times|half|twice) (?:more|fewer|less|as many|that many|as much)(?: [a-z]+)?)\\.', s.strip())
        前 = [re.fullmatch('([A-Z][a-z]+) ([a-z]+) (?:\\$?(\\d+)(?: [a-z ]+)?|(?:\\d+|\\w+ times|half|twice) (?:more|fewer|less|as many|as much)(?: [a-z]+)? (?:than|as) [A-Z][a-z]+)\\.', x.strip()) for x in 身[:i]]
        if not 後 or len(前) < 2 or (not all((m and m[2] == 後[2] for m in 前))):
            continue
        if len({m[1] for m in 前} | {後[1]}) == len(前) + 1 and len({m[3] or m[0] for m in 前}) > 1 and re.search(f'\\b(?:{後[1]}|they|in all|altogether|total)\\b', 問):
            return f"誰：{s.strip()} 沒說跟 {'還是 '.join((m[1] + ' ' for m in 前)).strip()} 比"
    return ''

def _合起來的不知道一個人(身: list, 問: str) -> str:
    if not (m := re.search('\\bhow many ([a-z]+) (?:did|does) ([A-Z][a-z]+) ([a-z]+)(?: (?:at first|now))?\\?$', 問, re.I)):
        return ''
    群 = [k for s in 身 if (k := re.fullmatch(f'(?P<誰>(?:[A-Z][a-z]+, )*[A-Z][a-z]+,? and [A-Z][a-z]+) (?P<做>[a-z]+) \\d+ {m[1]}\\.', s.strip()))]
    if len(群) != 1 or m[2] not in 群[0]['誰'] or 文法還原._原(群[0]['做']) != m[3] or re.search('\\b(?:equal\\w*|evenly|split|shared?|same)\\b', ' '.join(身)):
        return ''
    別 = [s for s in 身 if s.strip() != 群[0][0] and re.search(f"\\b(?:{'|'.join(re.findall('[A-Z][a-z]+', 群[0]['誰']))})\\b", s) or (re.search(f"\\b{群[0]['做']}\\b", s) and s.strip() != 群[0][0])]
    return '' if 別 else f"誰：{群[0]['誰']} 合起來{群[0][0][群[0].end('誰'):]} 沒說 {m[2]} 一個人幾個"

def _代名詞對不上(身: list, 問: str) -> str:
    import 補空格
    做 = [re.fullmatch('([A-Z][a-z]+) [a-z]+ (?:\\d+) [a-z ]+\\.', s.strip()) for s in 身]
    if 做 and all(做) and (len({m[1] for m in 做}) > 2) and re.search('\\bdid both(?: of them)? [a-z]+(?: together| in all| altogether)?\\?$', 問):
        return '誰：問的是 both，題目說了三個人以上，不知道是哪兩個'
    件 = [re.fullmatch('([A-Z][a-z]+) (?:has|had) (\\d+) ([a-z ]+)\\.', s.strip()) for s in 身]
    if not 件 or not all(件):
        return ''
    名 = list(dict.fromkeys((m[1] for m in 件)))
    if len(名) == 1 and (m := re.search('\\bdo (they|both)(?: of them)? have(?: (?:in all|altogether|in total|together))?\\?$', 問)) and (m[1] == 'both' or not 問.endswith('they have?')):
        return f'誰：問的是 {m[1]}，題目只說了 {名[0]}'
    m = re.search('\\bdoes (he|she) have(?: in all| now)?\\?$', 問)
    同 = [n for n in 名 if m and 補空格._性別(n) == {'he': 'm', 'she': 'f'}[m[1]]]
    return f"誰：{m[1]} 是 {'還是 '.join(同)}，分不出來" if len(同) > 1 else ''

def _裝的(句: str) -> list:
    名 = {d['號']: d['原形'].lower() for d in 語.取欄(_讀(句), '詞')}
    器 = {d['號'] for d in 語.取欄(_讀(句), '詞') if d['型別'] == '容器'}
    return [(名[d['號']], 名[d['誰']]) for d in 語.取欄(_讀(句), '角') if d['角色'] == '內' and d['號'] in 器 and (d['誰'] in 名)]

def _裝的不一樣(身: list, 問: str) -> str:
    import 大類小類
    import 補空格
    說的 = [x for s in 身 for x in _裝的(s)]
    有 = {d['原形'].lower() for s in 身 for d in 語.取欄(_讀(s), '詞')}
    for 器, 物 in _裝的(問):
        別 = [z for c, z in 說的 if c == 器]
        if 別 and 物 not in 有 and (not 補空格.剛說的那幾樣(問, 物)) and (not any((大類小類._是一種(z, 物) or 大類小類._是一種(物, z) for z in 有))):
            return f'什麼：問的是裝 {物} 的 {器}，題目說的是裝 {別[0]} 的'
    return ''

def _提過時候(句: str, 何時: set) -> bool:
    行 = _讀(句)
    修 = {}
    for d in 語.取欄(行, '修'):
        修.setdefault(d['號'], []).append(d['修'].lower())
    return bool(何時 & {' '.join([*修.get(d['號'], []), d['原形'].lower()]) for d in 語.取欄(行, '詞')})

def _提過動作(身: list, 動: str) -> bool:
    return any((d['原形'].lower() == 動 for s in 身 for d in 語.取欄(_讀(s), '動')))
_不單純 = {'比', '倍', '每', '剩', '內', '帶', '久', '屬'}

def _幾件(句: str, 什麼: str):
    行, 事 = (_讀(句), 格們(句))
    if 語.取欄(行, '疑') or 語.取欄(行, '連') or {r['角色'] for r in 語.取欄(行, '角')} & _不單純:
        return None
    if not 事:
        return [] if all((d['類'] in _有的 for d in 語.取欄(行, '類'))) else None
    好 = len(事) == len(語.取欄(行, '類')) and all((g['受'] and g['怎麼跟'] == '幾個' and (g['情形'] in ('發生', '沒說')) and (g['什麼'] == 什麼) and g['值'][:1].isdigit() for g in 事))
    return 事 if 好 else None
