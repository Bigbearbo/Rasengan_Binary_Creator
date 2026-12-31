# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
from 基本.查 import 用處的字
_量的類 = {'length': '長度', 'distance': '長度', 'height': '長度', 'width': '長度', 'time': '時間', 'duration': '時間', 'weight': '重量', 'mass': '重量'}

def _讀(句: str) -> dict:
    import 接基本行
    行 = list(接基本行.基本行(句))
    return {種: 語.取欄(行, 種) for 種 in ('詞', '數', '動', '修', '用處', '角')}

def _幾個這樣的(句們: list) -> dict:
    問 = 句們[-1]
    m = re.search('\\b(?P<數>[a-z]+|\\d+) such (?P<物>[a-z]+)\\b', 問)
    if not m:
        return {}
    import 數
    import 詞形
    幾 = 數.取值(m['數'])
    單 = 詞形.單(m['物'])
    if 幾 is None or 幾 < 2 or 單 == m['物'] or (not any((d['原形'] == 單 for s in 句們[:-1] for d in _讀(s)['詞']))):
        return {}
    新問 = f'{問[:m.start()]}the {單}{問[m.end():]}'
    新問 = re.sub(f'\\bare (?=the {單}\\b)', 'is ', 新問)
    return {'問什麼': ' '.join([*句們[:-1], 新問]), '乘': str(幾)}

def _占了幾成(句們: list) -> dict:
    import 數
    問 = 句們[-1]
    if not re.search('(?i)\\barea\\b', 問):
        return {}
    for i, 句 in enumerate(句們[:-1]):
        切 = re.fullmatch('(?P<乙>.+?),? (?:and )?(?:is |was )?(?:divided|cut|split|sliced|partitioned) (?:in half )?(?:along (?:a|its|the) diagonal|diagonally)(?: into two (?:(?:equal|identical|congruent) )?(?:triangles|parts|halves))?\\.', 句)
        占 = re.fullmatch('(?:A|An|The) (?P<甲>(?:[a-z]+ )?[a-z]+) (?:occupies|covers|takes up|fills) (?:exactly )?(?P<幾>half|(?:a|one|two|three) [a-z]+) (?:of )?(?P<乙>(?:a|an|the) .+)\\.', 句)
        if 切 and re.search('\\btriangles?\\b', 問):
            甲, 成 = ('triangle', '1/2')
        elif 占 and (值 := 數.取值(占['幾'])) and (0 < 值 < 1):
            甲, 成 = (占['甲'].split()[-1], str(值))
        else:
            continue
        乙 = (切 or 占)['乙']
        if 切 and 乙.strip().lower() == 'it' and (i > 0):
            前句 = 句們[i - 1]
            if re.search('(?i)\\b(?:trapezoid|trapezium|irregular)\\b', 前句) or not re.search('(?i)\\b(?:rectang\\w*|square|parallelogram|rhombus)\\b', 前句):
                return {}
            乙名 = next((d['原形'] for d in _讀(前句)['詞']), '')
        else:
            乙名 = next((d['原形'] for d in _讀(乙 + '.')['詞']), '')
        代 = 占 and re.search('\\b(?:its|it)\\b', 問)
        if not 乙名 or 乙名 == 甲 or (not (代 or re.search(f'\\b{re.escape(甲)}\\b', 問))) or re.search(f'\\b{re.escape(乙名)}\\b', 問):
            return {}
        多大 = re.sub('^(?:An?|The) (?:[a-z]+ )*?' + re.escape(乙名) + '(?: measuring| that is| that measures)? ?', '', 乙, flags=re.I)
        乙句 = [f'The {乙名} is {多大}.'] if re.search('\\d', 多大) else []
        位 = m[0] if (m := re.search(' in square [a-z]+', 問)) else ''
        return {'問什麼': ' '.join([*(s for k, s in enumerate(句們[:-1]) if k != i), *乙句, f'What is the area of the {乙名}{位}?']), '乘': 成}
    return {}

def _全部的什麼(問: str, 名: str) -> str:
    m = re.fullmatch(f'(?i)(?:what is|find|give|calculate|compute) (?:their|the) (?:total|combined) (?P<量>[a-z]+)(?P<誰> of (?:the|all|both|all the) (?:[a-z]+ )?{re.escape(名)})?(?P<單位> in [a-z ]+)?[?.]', 問)
    return m['量'].lower() if m else ''

def _一個的(句: str) -> tuple:
    import 單位換算
    句 = re.sub('^Each of (?:the )?(\\d+ [a-z ]+?) (?:is|was) (?=\\d)', '\\1 are each ', 句)
    料 = _讀(句)
    每 = [u for u in 料['用處'] if u['位'] and (u['哪種'] == '每一個' or (u['哪種'] == '全部' and re.match('\\s+(?:measuring|with|having)\\b', 句[int(u['位']) + len(u['原字']):], re.I)))]
    詞 = {d['號']: d for d in 料['詞']}
    幾們 = [(n, 詞[n['跟']]) for n in 料['數'] if n['值'].isdigit() and int(n['值']) > 1 and (n['跟'] in 詞) and (詞[n['跟']]['單複'] == '多') and (not 單位換算.單位(詞[n['跟']]['原字']))]
    量們 = [(n['值'], 單位換算.單位(詞[n['跟']]['原字'])) for n in 料['數'] if n['值'][:1].isdigit() and n['跟'] in 詞 and 單位換算.單位(詞[n['跟']]['原字'])]
    if len(每) != 1 or len(幾們) != 1 or (not 量們) or (len({u.dim for _, u in 量們}) != 1):
        return ()
    n, 物 = 幾們[0]
    if not (n['位'] and 物['位'] and 每[0]['位']):
        return ()
    起, 迄, 每起 = (int(n['位']), int(物['位']) + len(物['原字']), int(每[0]['位']))
    if not 起 < 迄 <= 每起:
        return ()
    前, 中, 尾 = (句[:起].strip(), 句[迄:每起], 句[每起 + len(每[0]['原字']):])
    if 前 and (not re.fullmatch('(?:The|There are|There were|(?:An?|The) [a-z]+ (?:has|had|is made up of|was made up of|consists of|consisted of|is composed of|was composed of|contains|contained))', 前)):
        return ()
    修 = ' '.join((m['修'] for m in 料['修'] if m['號'] == 物['號'] and m['修'].lower() in _形()))
    說 = (中 + 尾).replace('  ', ' ').strip(' ,.')
    有 = re.match('(?:have|has|with) ', 說)
    說 = re.sub('^(?:is|are|was|were|with|have|has|measuring|measure) ', '', 說)
    return (int(n['值']), 物['原字'], f"The {(修 + ' ' if 修 else '')}{物['原形']} {('has' if 有 else 'is')} {說}.", 量們)

def _形() -> set:
    from . import 圖形帳
    return {w for w in 用處的字('說形狀') if 圖形帳._形的(w)}

def 管得到(題: str) -> bool:
    import 題文正規
    句們 = 題文正規.切句(題)
    return len(句們) == 2 and bool(re.search('(?i)\\b(?:total|combined)\\b', 句們[1])) and bool((一 := _一個的(句們[0]))) and (_全部的什麼(句們[1], 一[1]) in ('area', 'perimeter', 'volume'))

def 要先求(題: str) -> dict:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or not re.search('(?i)\\b(?:such|total|combined|area)\\b', 題):
        return {}
    句們 = 題文正規.切句(題)
    if len(句們) < 2:
        return {}
    if (出 := (_幾個這樣的(句們) or _占了幾成(句們))):
        return 出
    if len(句們) != 2 or not (一 := _一個的(句們[0])):
        return {}
    幾, 名, 單句, 量們 = 一
    量 = _全部的什麼(句們[1], 名)
    if not 量:
        return {}
    import 單位換算
    if len(量們) == 1 and any(((u := 單位換算.單位(w)) and u.canon != 量們[0][1].canon for w in re.findall('[a-z]+', 句們[1].lower()))):
        return {}
    if len(量們) == 1 and 量們[0][1].dim.startswith(_量的類.get(量, '沒有')):
        return {'已知': 量們[0][0], '乘': str(幾)}
    if 量 not in ('area', 'perimeter', 'volume'):
        return {}
    位 = m[0] if (m := re.search(' in [a-z ]+(?=[?.]$)', 句們[1])) else ''
    return {'問什麼': f'{單句} What is its {量}{位}?', '乘': str(幾)}
