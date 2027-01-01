# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
from 事實種類 import 分不清, 題目沒說
from 詞形 import 單

def _用(字: str, *種: str) -> bool:
    from 基本.查 import 字的用處
    return bool({*種} & 字的用處(字))

def _尾(d: dict) -> int:
    return int(d['位']) + len(d['原字'])

def _那種(行: list, 句: str) -> list:
    取 = lambda 種: [d for d in 語.取欄(行, 種) if d.get('位') != '']
    詞, 修, 角, 出 = ({d['號']: d for d in 取('詞')}, 取('修'), 語.取欄(行, '角'), [])
    for 號, d in 詞.items():
        位, 尾, 拿 = (int(d['位']), _尾(d), [])
        for m in 修:
            if m['號'] == 號 and _用(m['修'], '跟前面同一種', '一樣的一批'):
                起 = int(m['位'])
                拿.append((起, 起 + len(m['修']) + 1))
        for r in 角:
            種 = 詞.get(r['誰'])
            if r['號'] == 號 and 種 and _用(種['原形'], '叫種類的') and any((m['號'] == 種['號'] and _用(m['修'], '指前面那個') for m in 修)) and (句[尾:int(種['位'])].count(' ') == 3):
                拿.append((尾, _尾(種)))
        for x in 取('字'):
            if _用(x['原字'], '那個數') and int(x['位']) > 尾 and _用(句[尾:int(x['位'])].strip(), '跟誰一樣'):
                拿.append((尾, _尾(x)))
        for g in 語.取欄(行, '數'):
            if g['跟'] == 號 and g['怎麼跟'] == '其中' and g['值'].isdigit():
                頭 = int(g['位']) + len(g['原字'])
                if len((中 := 句[頭:位].split())) == 2 and _用(中[1], '指前面那個') and 句[頭:位].endswith(' ') and any((m['號'] == 號 and m['修'] == 中[1] and 中[1].endswith('se') for m in 修)):
                    拿.append((頭 + 1, 位))
        幾 = any((n['跟'] == 號 and n['怎麼跟'] in ('幾個', '其中') and re.fullmatch('\\d+', n['值']) for n in 取('數')))
        if 拿 and (幾 or d['單複'] == '多'):
            樣 = {m['修'].lower() for m in 修 if m['號'] == 號 and m['位'] != '' and (not _用(m['修'], '跟前面同一種', '一樣的一批', '指前面那個'))}
            出.append((單(d['原形'].lower()), 拿, 尾, 位, 幾, 樣))
    return 出

def _怎麼說的(行: list, 句: str, 名: str, 到: int, 樣=frozenset()) -> dict | None:
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    樣們 = {號: {m['修'].lower() for m in 語.取欄(行, '修') if m['號'] == 號} for 號 in 詞}
    們 = [d for d in 詞.values() if 單(d['原形'].lower()) == 名 and int(d['位']) < 到 and (樣 <= 樣們[d['號']])]
    if not 們:
        return None
    d = 們[-1]
    數 = [n for n in 語.取欄(行, '數') if n['跟'] == d['號'] and n['位'] != '' and (int(n['位']) < int(d['位']))]
    起 = _頭 = int(數[-1]['位']) if 數 else int(d['位'])
    前 = 句[起 + len(數[-1]['原字']):int(d['位'])].strip() if 數 else ''
    後 = ''
    for r in 語.取欄(行, '角'):
        裡 = 詞.get(r['誰'])
        if r['號'] == d['號'] and r['角色'] == '內' and 裡 and any((n['跟'] == 裡['號'] and n['位'] != '' and (句[_尾(d):int(n['位'])].count(' ') == 2) for n in 語.取欄(行, '數'))):
            後 = 句[_尾(d):_尾(裡)]
    一個 = bool(數) and 數[-1]['值'] in ('1', 'each', 'every') or (bool(數) and _用(數[-1]['原字'], '每一個'))
    是主 = 一個 and any((r['誰'] == d['號'] and r['角色'] == '主' for r in 語.取欄(行, '角'))) and (not 句[:_頭].strip()) or (bool(數) and 數[-1]['值'] == '1' and any((r['誰'] == d['號'] and r['角色'] == '主' and (r['依據'] == '在那裡') for r in 語.取欄(行, '角'))))
    return {'前': 前, '後': 後, '主': (_頭, _頭 + len(數[-1]['原字'])) if 是主 else None, '每': 是主 and _用(數[-1]['原字'], '每一個')}

def 第二個什麼(題: str) -> str:
    import 補省略
    import 題文正規
    if not re.search('\\b(?:The first|One) [a-z]| than the [a-z]+\\?', 題):
        return 題
    句們 = 題文正規.切句(題)
    for i, s in enumerate(句們[:-1]):
        頭 = next((m for m in re.finditer('^(?:The first|One)(?: [a-z]+)*? [a-z]+(?= (?P<動>[a-z]+) )', s) if (形 := 補省略.動詞形(m['動'])) and 形[1] in ('三', '過', '助')), None)
        if not 頭 or ' of ' in 頭[0]:
            continue
        if re.search('\\bthe (?:second|other) [^.]*\\b(?:more|fewer|less|[a-z]+er|times|twice|half|as)\\b', s):
            continue
        for m in reversed([*re.finditer('(?<=[a-z\\d,] )the (?:second|third|fourth|last|other)(?= (?P<動>[a-z]+) )', s)]):
            形 = 補省略.動詞形(m['動'])
            if 形 and 形[1] in ('三', '過', '助') and (什麼 := 補省略.第幾個什麼(m[0], (頭[0], 0))):
                s = f'{s[:m.end()]} {什麼[0]}{s[m.end():]}'
        句們[i] = s
    if (頭 := re.search('\\bthe (?:first|second|third|fourth|last|other) (?P<物>[a-z]+)\\b(?=[^?]* than the (?:first|second|third|fourth|last|other)\\?$)', 句們[-1])):
        句們[-1] = f"{句們[-1][:-1]} {頭['物']}?"
    return ' '.join(句們) if ' '.join(句們) != ' '.join(題文正規.切句(題)) else 題

def 照題(題: str) -> str:
    import 尺寸句
    import 接基本行
    import 題文正規
    from 形狀的邊 import 是形狀
    if 接基本行.中文題(題) or not re.search('\\b(?:such|identical|similar|like th(?:at|is)|of th(?:is|at|ese|ose))\\b', 題):
        return 題
    句們 = 題文正規.切句(題)
    行 = [list(接基本行.基本行(s)) for s in 句們]
    新 = list(句們)
    改主: dict = {}
    for i in range(len(句們)):
        for 名, 拿, 尾, 位, 幾, 樣 in sorted(_那種(行[i], 句們[i]), key=lambda x: -x[3]):
            if 是形狀(名) or 是形狀(f'right {名}') or 尺寸句.圖形是哪種(名):
                continue
            說 = _怎麼說的(行[i], 句們[i], 名, min(位, *(a for a, _ in 拿)), 樣)
            在 = i
            while 說 is None and 在 > 0:
                在 -= 1
                說 = _怎麼說的(行[在], 句們[在], 名, len(句們[在]), 樣)
            if 說 is None or any((re.search(f'\\b(?:the|this|that) {名}\\b', 句們[k]) for k in range(在 + 1, i))):
                continue
            if not (說['主'] or 說['後'] or 說['前']):
                continue
            if (any((_用(w, '說形狀') for w in 說['前'].lower().split())) or any((d['原形'] in ('edge', 'side', 'base', 'height') for d in 語.取欄(行[在], '詞')))) and any((d['原形'] in 尺寸句.說尺寸的字('屬') for d in 語.取欄(行[-1], '詞'))):
                continue
            if any(((別 := _怎麼說的(行[k], 句們[k], 名, len(句們[k]), 樣)) and 別['主'] and (別['前'] != 說['前']) for k in range(在))):
                if not _問的是它幾個(句們[-1], 名):
                    raise 分不清(題目沒說(f'前面說了兩種 {名}，後面這幾個是哪一種，沒說'))
                continue
            if 樣 or 說['前'].startswith('-'):
                說 = {**說, '前': ''}
            if not 幾:
                說 = {**說, '主': None}
            s = 新[i]
            if 說['後']:
                s = s[:尾] + 說['後'] + s[尾:]
            for 起, 迄 in sorted(拿, reverse=True):
                移 = len(說['後']) if 起 >= 尾 and 說['後'] else 0
                s = s[:起 + 移] + s[迄 + 移:]
            if 說['前']:
                位 = 位 - sum((迄 - 起 for 起, 迄 in 拿 if 起 < 位))
                s = s[:位] + 說['前'] + ' ' + s[位:]
            新[i] = s
            if 說['主'] and (not 說['每']):
                改主[在] = 說['主']
    for k, (起, 迄) in 改主.items():
        新[k] = 新[k][:起] + ('each' if 起 else 'Each') + 新[k][迄:]
    return ' '.join(新) if 新 != 句們 else 題

def _問的是它幾個(問: str, 名: str) -> bool:
    return any((單(w) == 名 for w in 問.lower().split()[2:4])) and 問.startswith('How many')

def 大一點的(題: str) -> str:
    import 接基本行
    import 題文正規
    句們 = 題文正規.切句(題)
    if 接基本行.中文題(題) or len(句們) < 3 or (not re.search('\\b[a-z]+er [a-z]+s\\b', ' '.join(句們[1:-1]))):
        return 題
    行 = [list(接基本行.基本行(s)) for s in 句們]

    def 比較的(i: int) -> list:
        比 = {d['位']: d['原字'].lower() for d in 語.取欄(行[i], '字') if d['級'] == '比較' and (not _用(d['原字'], '比多少'))}
        詞 = {d['號']: d for d in 語.取欄(行[i], '詞')}
        return [(單(詞[m['號']]['原形'].lower()), 比[m['位']], 詞[m['號']]) for m in 語.取欄(行[i], '修') if m['位'] in 比 and m['號'] in 詞]
    for i in range(1, len(句們) - 1):
        for 名, 樣, d in 比較的(i):
            if d['單複'] != '多' or not any((n['跟'] == d['號'] and n['怎麼跟'] == '幾個' for n in 語.取欄(行[i], '數'))) or _問的是它幾個(句們[-1], 名):
                continue
            說過 = [k for k in range(i) if (x := _怎麼說的(行[k], 句們[k], 名, len(句們[k]), set())) and (x['主'] or x['後'])]
            if not 說過 or any(((名, 樣) in [(a, b) for a, b, _ in 比較的(k)] for k in range(len(句們) - 1) if k != i)):
                continue
            主 = {k['原字'].lower() for r in 語.取欄(行[i], '角') if r['角色'] == '主' for k in 語.取欄(行[i], '詞') if k['號'] == r['誰']}
            if 主 & {*re.findall('[a-z]+', 句們[-1].lower())} or re.search('(?i)\\b(?:he|she|they|in all|in total|altogether|are there)\\b', 句們[-1]):
                raise 分不清(題目沒說(f'{樣} 的 {名} 一個多少，沒說'))
    return 題
