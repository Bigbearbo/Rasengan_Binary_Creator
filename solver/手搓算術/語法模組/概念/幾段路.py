# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
from 事實種類 import 題目沒說

def 第幾(角色: str) -> str:
    return next((r for r in 角色.split('·') if r[:1] == '第' and r[-1:] == '段' and r[1:-1].isdigit()), '')

def 配(趟們: list, 組: list, 主: str, 新: dict, 速, 開, 事們: list, 角色) -> list:
    角們 = {r for _, 角 in 組 for r in 角}
    同 = lambda t: t.主 == 主 or '無' in (t.主, 主)
    if (段 := 第幾('·'.join(角們))):
        候 = [t for t in 趟們 if f'第{t.段}段' == 段 and 同(t) and (not {*新} & {*t.量}) and (not (速 and t.速))]
        沒標 = [t for t in 趟們 if t.類 == '走' and 同(t) and ('長' in t.量)]
        候 = 候 or ([t for t in 沒標[int(段[1:-1]) - 1:][:1] if not t.速 and (not t.段)] if 速 and (not 新) and (len(沒標) == 2) else [])
        t = 候[-1] if 候 else 開(主, '走')
        t.段, t.回程, t.接 = (int(段[1:-1]), t.回程 or '回程' in 角們, True)
        if t.主 == '無':
            t.主 = 主
        if t.回程 and '長' not in t.量 and (not 新) and (len((前 := [o for o in 趟們 if o is not t and o.類 == '走' and ('長' in o.量) and 同(o)])) == 1):
            t.同長 = '長'
            t.量['長'] = f'段{前[0].號}長'
        有名 = {o.主 for o in 趟們 if o.段} - {'無'}
        if len(有名) == 1:
            for o in 趟們:
                o.主 = next(iter(有名)) if o.段 else o.主
        動 = 組[0][0][4].lower()
        t.動 |= set() if 動 in ('is', 'are', 'was', 'were', 'has', 'have', 'had', 'makes', 'made') else {動}
        return [t]
    還沒 = [t for t in 趟們 if t.段 and (not t.速) and 同(t)]
    if not 速 or 新 or (not 還沒):
        return []
    if '回程' in 角們:
        return [t for t in 還沒 if t.回程 or t.段 == 2][-1:]
    有回來的 = any((f[0] == '做率' and '回程' in 角色(f).split('·') for f in 事們))
    return 還沒[:1] if 有回來的 and '每一段' not in 角們 else 還沒

def 叫第幾段(字: list) -> int:
    import 數詞
    from 基本.查 import 字的用處
    if not 字 or not {'一段路', '單趟', '去向'} & {*字的用處(字[-1])}:
        return 0
    return next((數詞.第幾[w] for w in 字[:-1] if w in 數詞.第幾), 0) or (1 if any(('去的那趟' in 字的用處(w) for w in 字)) else 2 if any(('回來的那趟' in 字的用處(w) for w in 字)) else 0)

def 問哪段多快(問句: str) -> str:
    import 基本
    from 事實_做量 import 是一趟
    from 基本.查 import 字的用處, 用處的字
    行 = 基本.讀(問句) if 問句.isascii() and 問句.endswith('?') else []
    問, 詞, 數 = (語.取欄(行, '問'), {d['號']: d for d in 語.取欄(行, '詞') if d['位']}, 語.取欄(行, '數'))
    if len(問) != 1 or any((n['值'] not in ('x', '1') for n in 數)) or (not (問[0]['原字'].lower() == 'how fast' or 詞.get(問[0]['什麼'], {}).get('原形') in 用處的字('快慢的名字'))):
        return ''
    段 = set()
    for r in 語.取欄(行, '角'):
        if r['角色'] in ('處', '到', '時', '久') and r['誰'] in 詞:
            字 = 問句[:int(詞[r['誰']]['位'])].lower().split()[-2:] + [詞[r['誰']]['原字'].lower()]
            後 = 問句[int(詞[r['誰']]['位']):].lower().rstrip('?').split()[1:]
            段.add(2 if 字[-1] == 'way' and len(後) == 1 and {'回來', '回家'} & {*字的用處(後[0])} else 0 if 後 else 叫第幾段(字) or (1 if '去的那趟' in 字的用處(字[-2]) else 2 if '回來的那趟' in 字的用處(字[-2]) else 0) * 是一趟(字[-1]))
    return {1: 'The average speed for the outward trip is x.', 2: 'The average speed for the return trip is x.'}.get(段.pop(), '') if len(段) == 1 and (not (行 and 語.取欄(行, '比'))) else ''

def 問哪段多長(要: list, 事們: list, 看):
    if 要[0] not in ('尺寸', '整份') or len(要) < 6 or str(要[-1]) != 'x' or any((f[0] in ('尺寸', '尺寸比', '整份', '份', '取分', '目標') for f in 事們)):
        return None
    from 事實_做量 import 是一趟, 是哪種單位
    from 基本.查 import 字的用處
    物, 單 = (要[3], 要[5]) if 要[0] == '尺寸' else (要[4], next((字 for 格, _, 字 in 看.文們(要) if 格 == '依' and 是哪種單位(字) == '長'), ''))
    字 = 看.叫(物).lower().split() if 物 in 看.提過 else []
    一段一段 = any((f[0] == '做率' and (第幾(看.角色(f)) or 是哪種單位(f[5]) == '長') for f in 事們))
    if 要[0] == '整份' and 字 and ('長度的名字' in 字的用處(字[-1])) and any((f[0] == '做率' and '走' in 看.角色(f).split('·') for f in 事們)) and (len({f[3] for f in 事們 if f[0] in ('做量', '做率')} - {'無'}) < 2):
        return (0, 單 or 'distance')
    if not 一段一段 or not 字 or (not 單) or (要[0] == '尺寸' and 要[4] != '長') or (是哪種單位(單) != '長'):
        return None
    if {'一段路', '單趟', '去向'} & {*字的用處(字[-1])}:
        return (段, 單) if (段 := 叫第幾段(字)) else None
    return (0, 單) if 是一趟(字[-1]) or __import__('文法部件').走動(字[-1]) else None

def 沒說齊(趟們: list, 看) -> str:
    from 基本.查 import 字的用處
    from 概念.走一段 import 是路
    段們 = [t for t in 趟們 if t.段]
    if not 段們:
        return ''
    叫 = lambda h: 看.叫(h).lower() if h in 看.提過 else ''
    說 = {int(f[5]) for f in 看.帳.事實 if f[0] == '量' and str(f[5]).isdigit() and 叫(f[4]) and ('一段路' in 字的用處(叫(f[4]).split()[-1])) and ('分幾段' in 看.角色(f).split('·') or 是路(叫(f[3])))}
    有 = {t.段 for t in 段們}
    if any((len({k for k in 有 if 1 <= k <= n}) < n for n in 說)):
        return 題目沒說(f'分 {max(說)} 段走，只說了 {len(有)} 段')
    return ''

def 多長(趟們: list, 段: int, 倍, 名, 看):
    走 = [t for t in 趟們 if t.類 == '走' or (t.類 == '做' and t.速 and (t.速[0] == '長'))]
    挑 = [t for t in 走 if t.段 == 段] if 段 else 走
    if not 挑 or (段 and len(挑) != 1) or len({t.主 for t in 走} - {'無'}) > 1 or any((t.加 or (t.類 == '做' and t not in 走) for t in 趟們)) or (len(走) < 2 and (not 走[0].速)) or (not all(('長' in t.量 or (t.速 and '時' in t.量) for t in 挑))):
        return (None, '哪一段多長，沒有都說')
    if not 段 and (因 := 沒說齊(趟們, 看)):
        return (None, 因)
    if 段:
        看.各份 = [*getattr(看, '各份', []), '(' + ' + '.join((名(t, '長') for t in 走)) + f') / ({倍})']
    return ('(' + ' + '.join((名(t, '長') for t in 挑)) + f') / ({倍})', '')

def 整趟又說一次(題: str) -> str:
    整 = '(?i)\\b(?P<整>(?:the|his|her|its|their) (?:entire|whole|full|complete)) (?P<久>(?:\\d[\\d.]*|[a-z]+)[- ](?P<單>[a-z]+)) (?P<趟>[a-z]+)'
    if not re.search(整, 題):
        return 題
    import 數詞
    import 題文正規
    from 兩個在動 import 數們 as 說的數
    *身, 問 = 題文正規.切句(題) or ['']
    import 單位換算
    分 = lambda 值, 單: 值 * (單位換算.倍(單.lower().rstrip('s'), 'minute') or 0)
    m = re.search(整, 問)
    if not m or not 身 or (not 分(1, m['單'])):
        return 題
    時 = [(值, 單) for _, _, 值, 種, 單 in 說的數(' '.join(身)) if 種 == '時']
    時 += [(1, w[1]) for w in re.finditer(f"(?i)\\b(?:{'|'.join(數詞.第幾)}|next|last) ([a-z]+)\\b", ' '.join(身)) if 分(1, w[1])]
    整的 = 說的數(m['久'].replace('-', ' '))
    if len(時) < 2 or len(整的) != 1 or sum((分(*t) for t in 時)) != 分(整的[0][2], 整的[0][4]):
        return 題
    return ' '.join([*身, 問[:m.start()] + f"{m['整']} {m['趟']}" + 問[m.end():]])
_一截 = re.compile('(?i)\\b(?:an?|another) (?P<幾>\\d[\\d.]*|half|[a-z]+)[- ](?P<單>[a-z]+) (?:stretch|section|segment|leg|portion)\\b')
_接著的 = re.compile('(?i),? followed by (?P<多>(?:half an?|an?|\\d[\\d.]*|[a-z]+) (?P<單>[a-z]+))\\b')

def _是長度(字: str) -> bool:
    import 單位換算
    return any((單位換算.倍(w, 尺) for w in (字.lower(), 字.lower().rstrip('s')) for 尺 in ('meter', 'mile')))

def _多長(m) -> str:
    幾, 單 = (m['幾'].lower(), m['單'].lower())
    if not _是長度(單) or 幾 in ('quarter', 'square'):
        return m[0]
    return f'half a {單}' if 幾 == 'half' else f"{幾} {單}{('' if 幾 in ('one', '1') else 's')}"

def 接著一截(題: str) -> str:
    if not re.search('(?i)\\b(?:stretch|section|segment|leg|portion)\\b|\\bfollowed by\\b|\\bthen\\b', 題) or not 題.isascii():
        return 題
    import 基本
    import 題文正規
    from 事實_做量 import 同動作
    出 = []
    for 句 in 題文正規.切句(題):
        行 = 基本.讀(句)
        動 = {d['號']: d['原形'] for d in 語.取欄(行, '動')}
        走 = {d['號'] for d in 語.取欄(行, '類') if d['類'] == '移動'} | {號 for 號, 原 in 動.items() if 同動作({'walk'}, {原})}
        if not 句.endswith('?') and (兩截 := _路的兩截(句)) != 句:
            句 = 兩截
        elif 走 and 'have' not in 動.values() and (not 句.endswith('?')):
            句 = _接著的.sub(lambda m: f" and then {m['多']}" if _是長度(m['單']) else m[0], _一截.sub(_多長, 句))
        出.append(句)
    return ' '.join(出)
_整條 = re.compile('(?P<頭>(?:An?|The) (?:[a-z-]+ ){0,4}?[a-z]+) (?:has|begins with|starts with|features|includes|consists of) (?P<身>.+)\\.')
_接著 = re.compile(',? (?:and )?(?:is )?(?:followed by|then(?: by)?) |(?:,? and|,) (?=an? )')

def _路的兩截(句: str) -> str:
    from 基本.查 import 字的用處
    整 = _整條.fullmatch(句)
    if not 整:
        return 句
    塊們 = [x for x in _接著.split(整['身']) if x]
    只用和 = not re.search('\\bfollowed by\\b|\\bthen\\b', 整['身'])
    多長 = [_一截多長(x) for x in 塊們]
    if len(塊們) < 2 or not all(多長) or (只用和 and (not all((any(('一段路' in 字的用處(w) for w in re.findall('[a-z]+', x))) for x in 塊們)))):
        return 句
    import 詞形通用
    from 數詞 import 第幾字
    return ' '.join([f"{整['頭']} has {len(多長)} sections.", *(f"The {第幾字[i]} section is {幾} {詞形通用.生(單, 'n', '複')} long." for i, (幾, 單) in enumerate(多長, 1))])

def _一截多長(塊: str) -> tuple:
    import 數
    出, 字們 = ([], re.findall('\\d+(?:[./]\\d+)?|[a-z]+', 塊.lower()))
    for i, w in enumerate(字們):
        if not _是長度(w) or w in ('m', 'in'):
            continue
        半 = i >= 2 and 字們[i - 2] == 'half' and (字們[i - 1] in ('a', 'an')) or (i and 字們[i - 1] == 'half')
        值 = '1/2' if 半 else 數.取值(字們[i - 1]) if i else None
        出.append((值, _一個(w)))
    數們 = [w for w in 字們 if w[0].isdigit()]
    if 字們.count('half') > sum((值 == '1/2' for 值, _ in 出)):
        return ()
    return (str(出[0][0]), 出[0][1]) if len(出) == 1 and 出[0][0] is not None and (len(數們) <= 1) else ()

def _一個(單: str) -> str:
    return 'foot' if 單.lower() == 'feet' else 'inch' if 單.lower() == 'inches' else 單.lower().removesuffix('s')

def _從頭到尾(趟們: list, 角: list, 倍, 名):
    from 概念.一趟 import 是停
    頭, 尾 = (next((r[1:] for r in 角 if r[:1] == 字), '') for 字 in '從到')
    if 頭 == 尾 and [t.類 for t in 趟們] == ['起', '止'] and (len({t.主 for t in 趟們} - {'無'}) < 2) and (趟們[0].量['鐘'] < 趟們[1].量['鐘']):
        return (f"({名(趟們[1], '鐘')} - {名(趟們[0], '鐘')}) / ({倍})", '')
    像 = lambda w: [i for i, t in enumerate(趟們) if (t.類 == '停') == 是停(w, 'n')]
    頭們, 尾們 = (像(頭), 像(尾))
    if not 頭們 or not 尾們 or (len(頭們) > 1 and 頭們[0]) or (len(尾們) > 1 and 尾們[-1] != len(趟們) - 1) or (頭們[0] > 尾們[-1]):
        return (None, '從哪一件到哪一件，分不出來')
    中 = 趟們[頭們[0]:尾們[-1] + 1]
    if len({t.主 for t in 趟們} - {'無'}) > 1 or any((t.加 or not ('時' in t.量 or (t.速 and t.速[0] in t.量)) for t in 中)):
        return (None, '從頭到尾每一件多久，沒有都說')
    return ('(' + ' + '.join((名(t, '時') for t in 中)) + f') / ({倍})', '')

def 問多久(趟們: list, 要: list, 角: list, 倍, 事們: list, 看, 名):
    if any((r[:1] == '從' for r in 角)) and '整趟' in 角:
        return _從頭到尾(趟們, 角, 倍, 名)
    from 事實_做量 import 是一趟
    from 基本.查 import 字的用處
    字 = 看.叫(要[3]).lower().split() if 要[3] in 看.提過 else []
    有 = lambda *們: any(({*們} & {*字的用處(w)} for w in 字))
    趟名 = bool(字) and 是一趟(字[-1])
    問句們 = [w for d in 語.取欄(看.帳.行們, '問法') for w in d['原問句'].lower().rstrip('?').split()]
    if any(({'在跟別的比', '比多少'} & {*字的用處(w)} or w in ('more', 'longer', 'less', 'fewer', 'average') for w in 問句們)):
        return None
    if 看.哪天(要) and '整趟' not in 角:
        return None
    問回 = any(({'回來', '回來的那趟', '回家', '自己就是回來'} & {*字的用處(w)} for w in 問句們)) and (not any(('來回' in 字的用處(w) for w in 問句們)))
    走 = [t for t in 趟們 if t.類 == '走']
    停 = [t for t in 趟們 if t.類 == '停']
    if len(走) < 2 or len({t.主 for t in 走} - {'無'}) > 1 or len(走) + len(停) != len(趟們) or (not (趟名 or 叫第幾段(字) or '無' in (要[3], 走[0].主) or (要[3] == 走[0].主))):
        return None
    if any((t.加 for t in 趟們)):
        return None
    from 概念.一趟 import 是停
    if any((是停(w, 'v') for w in 看.沒說多少的動作())) and '不含停' not in 角:
        return None
    if 趟名 and 有('來回') and (not any((t.回程 or t.段 == 2 for t in 走))) and (not any((f[0] == '去回' for f in 看.帳.事實))):
        return None
    加 = lambda 們: ('(' + ' + '.join((名(t, '時') for t in 們)) + f') / ({倍})', '')
    if (段 := 叫第幾段(字)):
        們 = [t for t in 走 if t.段 == 段]
    elif 問回:
        們 = [t for t in 走 if t.回程] or [t for t in 走 if t.段 == 2]
    elif 趟名 and 有('去的那趟'):
        們 = [走[0]] if len(走) == 2 and (走[1].回程 or 走[1].段 == 2) else []
    elif '整趟' in 角:
        return 加(走 if '在動' in 角 else [*走, *停]) if all(('時' in t.量 or (t.速 and '長' in t.量) for t in 走)) else None
    elif 趟名 and 有('來回', '全部') or (not 停 and all((t.接 for t in 走[1:])) and (趟名 and len(字) == 1 or (角 == ['走'] and all((not t.動 or 要[4].lower() in t.動 for t in 走))))):
        return 加([*走, *停]) if all(('時' in t.量 or (t.速 and '長' in t.量) for t in 走)) else None
    else:
        return None
    if len(們) != 1 or not all(('時' in t.量 or (t.速 and '長' in t.量) for t in 們)):
        return None
    用 = {f[1] for f in 事們 if f[1] in 們[0].哪幾筆}
    for f in 事們:
        if f[0] == '做率' and f[1] not in 用:
            看.記下(str(f[7]), '問的是另一段，用不到')
    式 = 加(們)
    看.各份 = [*getattr(看, '各份', []), 加(走)[0]]
    return 式
