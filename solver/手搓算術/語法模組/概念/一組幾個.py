# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
from 補省略 import 段

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _是東西(物: str) -> bool:
    import 文法部件
    from 還剩幾個要做 import _單數
    尾 = 物.split()[-1]
    return (單 := _單數(尾)) != 尾 and (not {'度量', '時間', '錢'} & set(文法部件.型別(單))) and (單 not in 字()['說多大的'])

def _寫(m, 頭: str, 中: str, 尾: str) -> list:
    return [(段([(頭, None), (m['數'], m.start('數')), (' ', None), (m['物'], m.start('物')), (中, None), (m['組'], m.start('組')), (尾 + '.', None)]), [])]

def 照句(句: str) -> list:
    句, 逗, 再 = 句.partition(', and ')
    句, 後面 = (f'{句}.' if 逗 else 句, [(段([(再[:1].upper(), None), (再[1:], len(句) + len(逗) + 1)]), [])] if 逗 else [])
    if (m := re.fullmatch("(?:There (?P<是>is|was) )?(?P<一>an?|one) (?P<組>(?:[a-z]+ )?[a-z]+) of (?P<數>\\d+) (?P<物>(?:[a-z]+ )?[a-z]+?)(?P<後>(?: (?:stands?|stood|sits?|sat|waits?|waited|waiting|standing|sitting|forms?|is|was|are|were|in|on|at|near|beside|by|outside|along|tied|against) [a-z' ]+)?)\\.", 句, re.I)):
        組, 物, 後 = (m['組'].lower(), m['物'], m['後'])
        if (m['是'] or 後) and 組.split()[-1] not in 字()['不是一組'] and _是東西(物) and (not re.search('\\b(?:sold|bought|cost|costs|priced|each|every|per|split|divided|shared|if|half|except)\\b', 後)):
            是 = 'were' if m['是'] == 'was' or re.search('^ (?:stood|sat|waited|was|were)', 後) else 'are'
            return _寫(m, f'There {是} ', ' in the ', '') + 後面
    if (m := re.fullmatch("(?P<前>There (?:are|were)) (?P<數>\\d+) (?P<物>(?:[a-z]+ )?[a-z]+(?: of [a-z]+)?) to an? (?P<組>[a-z]+)(?: (?:in|at|on|along|inside) [a-z' ]+)?\\.", 句)):
        if _是東西(m['物'].split(' of ')[0]) and m['組'] not in 字()['不是一組']:
            return _寫(m, 'There are ', ' in each ', '') + 後面
    if 逗:
        return []
    if (m := re.fullmatch('(?P<數>\\d+) (?P<物>(?:[a-z]+ )?[a-z]+) (?P<是>are|were) (?:standing|waiting|sitting|lined up) in (?P<組>(?:an? |the )?(?:line|row|queue|circle))\\.', 句)) and _是東西(m['物']):
        return _寫(m, f"There {m['是']} ", ' in ', '')
    if (m := re.fullmatch('(?:Then )?(?P<數>\\d+)(?: more| other)? (?P<物>(?:[a-z]+ )?[a-z]+) (?:get|gets|got|step|stepped) (?P<向>in|into|out of) (?:an? |the )?(?P<組>line|row|queue|circle)\\.', 句)) and _是東西(m['物']):
        return _寫(m, '', ' left the ' if m['向'] == 'out of' else ' joined the ', '')
    return []

def _那一組(題: str) -> str:
    import 英文拆接
    import 題文正規
    *身, 問 = 題文正規.切句(英文拆接.大數字(題, 2)) or ['']
    文 = ' '.join(身)
    問的 = re.fullmatch('How many (?P<物>[a-z]+)(?: are)?(?: now)?(?: left)? (?:in|does) that (?P<組>[a-z]+)(?: (?:hold|have|contain))?(?: now| left)*\\?', 問)
    if not 問的:
        return ''
    物, 組 = (問的['物'], 問的['組'])
    每 = re.findall(f'\\b(?:[Ee]ach|[Ee]very) {組} (?:has|holds|contains|had|held) (\\d+) {物}\\b|\\b(\\d+) {物} (?:in|on|per) (?:each|every)\\b|\\b(\\d+) {物} per {組}\\b|\\bwith (\\d+) {物} each\\b', 文)
    動 = re.findall(f'([A-Z][a-z]+|He|She) (takes|took|removes|removed|eats|ate|adds|added|puts|put) (\\d+) (?:more )?{物} (out of|from|to|into|in) one (?:of the )?{組}s?\\b', 文)
    if len(每) != 1 or len(動) != 1 or len(re.findall('\\d+', 文)) > 3:
        return ''
    誰, 做, 幾, 介 = 動[0]
    return f"The {組} has {''.join(每[0])} {物}. {誰} {做} {幾} {物} {介} the {組}. How many {物} are in the {組} now?"

def 拿走一組(題: str) -> str:
    import 接基本行
    import 題文正規
    import 詞形
    if 接基本行.中文題(題):
        return 題
    首, *中 = 題文正規.切句(題)
    m = re.fullmatch('(?:There (?:are|were) (?P<幾>\\d+) (?P<物>[a-z]+)|(?P<幾2>\\d+) (?P<物2>[a-z]+)(?: (?:are|were)(?: put| packed| arranged)?)?) (?:in|into) (?P<組>[a-z]+) of (?P<每>\\d+)\\.', 首)
    if not m or len(中) < 2:
        return _拿走幾組(首, 中) or 題
    物, 組 = (m['物'] or m['物2'], m['組'])
    單 = 詞形.單(組) or 組
    動到 = any((re.search(f'\\b(?:{單}|{組})\\b', x) for x in 中[:-1]))
    if 單 == 組 or not 動到 or (not re.search(f'(?i)\\bhow many {物}\\b', 中[-1])):
        return 題
    from 基本.查 import 用處的字
    剩字 = '|'.join(sorted(用處的字('剩下來')))
    if (剩 := re.search(f'(?i)\\b(?:{剩字})\\b', 中[-1])):
        少 = [_少了幾組(x, 單, 組) for x in 中[:-1]]
        中 = [*少, 中[-1][:剩.end()] + '?' if 少 != 中[:-1] else 中[-1]]
    return ' '.join([f"There are {m['幾'] or m['幾2']} {物}.", f"Each {單} has {m['每']} {物}.", *中])

def _拿走幾組(首: str, 中: list) -> str:
    import 詞形
    from 基本.查 import 用處的字
    if len(中) != 2 or not (m := re.fullmatch('There (?:are|were) \\d+ (?P<物>[a-z]+)\\.', 首)) or (not re.search(f"(?i)\\bhow many {m['物']}\\b.*\\b(?:{'|'.join(sorted(用處的字('剩下來')))})\\b", 中[1])):
        return ''
    k = re.fullmatch(f"(?P<頭>.+?) (?P<幾>\\d+) (?P<組>[a-z]+) of (?P<每>\\d+) {m['物']}(?: each)?(?P<尾>.*)\\.", 中[0])
    if not k or (單 := (詞形.單(k['組']) or k['組'])) == k['組']:
        return ''
    少 = _少了幾組(f"{k['頭']} {k['幾']} {k['組']}{k['尾']}.", 單, k['組'])
    return f"{首} Each {單} has {k['每']} {m['物']}. {少} {中[1]}" if 少.endswith(' removed.') else ''

def _少了幾組(句: str, 單: str, 組: str) -> str:
    import 接基本行
    import 移轉字
    import 螺旋語 as 語
    行 = 接基本行.基本行(句)
    動們, 數們 = (語.取欄(行, '動'), 語.取欄(行, '數'))
    那組 = {d['號'] for d in 語.取欄(行, '詞') if d['原形'] == 單}
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or len(數們) != 1 or (數們[0]['跟'] not in 那組) or (not 數們[0]['值'].isdigit()):
        return 句
    角 = 語.取欄(行, '角')
    動到 = next((r['角色'] for r in 角 if r['誰'] in 那組 and r['角色'] in ('主', '受')), '')
    向 = (移轉字.動詞表().get(動們[0]['原字'].lower()) or 移轉字.動詞表().get(動們[0]['原形']) or ('', ''))[1]
    掉 = 動到 == '主' and (any((r['角色'] == '從' for r in 角)) or any((d['號'] == 動們[0]['號'] and d['修'] == 'off' for d in 語.取欄(行, '修'))))
    if not (動到 == '受' and 向 == '失' or (掉 and 向 != '得')):
        return 句
    幾 = 數們[0]['值']
    return f"{幾} {(單 + ' is' if 幾 == '1' else 組 + ' are')} removed."

def _排好的和零散的(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 詞形
    import 題文正規
    if not _有(題, 字()['排成的']):
        return 題
    *身, 問 = 題文正規.切句(題)
    if sum((_有(句, 字()['排成的']) for 句 in 身)) > 1:
        return 題
    出 = []
    for 句 in 身:
        行 = 接基本行.基本行(句)
        詞, 動們 = ({d['號']: d for d in 語.取欄(行, '詞')}, 語.取欄(行, '動'))
        數 = {d['跟']: d for d in 語.取欄(行, '數') if d['怎麼跟'] == '幾個' and d['值'].isdigit()}
        角 = {(d['號'], d['角色'], d['誰']) for d in 語.取欄(行, '角')}
        排 = next((d for d in 詞.values() if d['原字'].lower() in 字()['排成的'] and d['號'] in 數), None)
        主 = next((詞[c] for a, b, c in 角 if 動們 and a == 動們[0]['號'] and (b == '主') and (c in 詞)), None)
        裡 = sorted((詞[c] for a, b, c in 角 if 排 and a == 排['號'] and (b == '內') and (c in 詞) and (c in 數)), key=lambda d: int(d['位']))
        寫的 = ' and '.join((f"{數[d['號']]['原字']} {d['原字']}" for d in 裡))
        if len(動們) != 1 or not 主 or len(裡) not in (1, 2) or (len(數) != len(裡) + 1) or (int(主['位']) != 0) or (int(數[排['號']]['位']) != int(動們[0]['位']) + len(動們[0]['原字']) + 1) or (句 != f"{句[:int(排['位'])]}{排['原字']} of {寫的}."):
            出.append(句)
            continue
        出 += [f"{句[:int(排['位'])]}{排['原字']}.", f"Each {詞形.單(排['原字']) or 排['原字']} has {數[裡[0]['號']]['原字']} {裡[0]['原字']}."]
        出 += [f"{句[:int(數[排['號']]['位'])]}{數[裡[1]['號']]['原字']} {裡[1]['原字']}."] if len(裡) == 2 else []
    return ' '.join([*出, 問]) if 出 != 身 else 題

def _一個人的(題: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    return any((d['角色'] == '每' and d['號'].startswith('動') for 句 in 題文正規.切句(題)[:-1] for d in 語.取欄(接基本行.基本行(句), '角')))

def 照題(題: str) -> str:
    if (新 := _那一組(題)):
        return 新
    '句子其他地方長怎樣不管（A baker prepared 5 trays of 9 cinnamon rolls），認到兩個數各是哪一格、問的是哪一格，就寫成最普通的那一種。'
    格, 問, 缺 = _認(題)
    if 缺 or not 問:
        return 題 if 缺 else _排好的和零散的(題)
    if 問 not in ('一共', '組數') and _一個人的(題):
        return 題
    組, 物 = 格['叫']
    if 問 == '一共':
        return f"There are {格['組數']} {組[1]}. Each {組[0]} has {格['每']} {物[1]}. How many {物[1]} are there in all?"
    if 問 == '組數':
        return f"There are {格['一共']} {物[1]} in all. Each {組[0]} has {格['每']} {物[1]}. How many {組[1]} are there?"
    import 文法部件
    if {'人', '一群人'} & set(文法部件.型別(組[0])):
        return f"There are {格['一共']} {物[1]}. {格['組數']} {組[1]} share the {物[1]} equally. How many {物[1]} does each {組[0]} get?"
    return f"There are {格['一共']} {物[1]} in {格['組數']} {組[1]}. Each {組[0]} has the same number of {物[1]}. How many {物[1]} are in each {組[0]}?"

def 缺什麼(題: str) -> str:
    return _認(題)[2]

def _有(文: str, 們) -> bool:
    return any((re.search(f'(?i)(?<![\\w-]){re.escape(w)}(?![\\w-])', 文) for w in 們))

def _認(題: str) -> tuple:
    import 接基本行
    import 英文拆接
    import 題文正規
    from 還剩幾個要做 import _單數, _名們
    沒有 = ({}, '', '')
    *身, 問 = 題文正規.切句(英文拆接.大數字(題, 2)) or ['']
    文 = ' '.join(身)
    if any((名 not in 文 for 名 in _名們(問))):
        return 沒有
    if not 身 or 接基本行.中文題(題) or re.search('[%$/:]|\\d\\.\\d', 文) or re.search('\\d', 問) or _有(f'{文} {問}', 字()['還有別的算法']):
        return 沒有
    數 = [m for m in re.finditer('(?<![\\w.-])\\d+(?![\\w:%])', 文)]
    if len(數) not in (1, 2) or len(數) != len(re.findall('\\d+', 文)) or (not (問的 := re.search('(?i)\\bhow many ((?:[a-z]+ ){0,3}?[a-z]+)(?= (?:are|is|do|does|did|will|can|were|was|went|sat|fit|long|wide|in|on|of)\\b|\\?)', 問))):
        return 沒有
    from 讀者寫行 import 數們
    if any((d.字.isalpha() and d.值 for x in 身 for d in 數們(x))):
        return 沒有
    for 式, _ in 字()['語法']:
        if (m := re.search(f'(?<![\\w-]){式}(?![\\w-])', 文)):
            break
    else:
        return 沒有
    格 = {k: int(v) for k, v in m.groupdict().items() if k in ('組數', '每') and v}
    物們 = (m.groupdict().get('物') or 'x').split()
    組, 物 = (_單數(m['組']), _單數(next((w for w in 物們 if _單數(w) != w), 物們[-1])))
    另 = [n for n in 數 if not m.start() <= n.start() < m.end()]
    if 格.get('組數', 1) != 1 and m['組'] == 組:
        return 沒有
    if 格.get('組數', 1) != 1 and re.search(f'(?i)\\bin (?:only |just )?(?:one|a single)(?: of the)? {re.escape(組)}', 文):
        return 沒有
    if len(另) > 1 or (組 in 字()['不是一組'] and m[0][:2] != 'in') or 組 in 字()['說多大的']:
        return 沒有
    if 另 and '組數' not in 格 and any((_單數(w) == 組 for w in re.findall('[a-z]+', 文[另[0].end():])[:2])):
        格['組數'], 物2 = (int(另[0][0]), set())
    elif 另:
        格['一共'] = int(另[0][0])
        物2 = {_單數(w) for w in re.findall('[a-z]+', 文[另[0].end():])[:3]}
        物 = 物 if 物 != 'x' else ''
    else:
        物2 = set()
    if __import__('概念.認角色', fromlist=['問的樣沒說過']).問的樣沒說過([文], 問):
        return 沒有
    問名 = _單數(問的[1].split()[-1].lower())
    每個 = _有(問, ('each', 'every', 'per', 'apiece')) or bool(re.search(f'(?i)\\b(?:in|on) (?:an?|one) (?:single )?{組}\\b', 問))
    問格 = '每' if 每個 and 問名 != 組 and (問名 in ({物} | 物2) - {'', 'x'}) else '組數' if 問名 == 組 else '一共' if 問名 in {物} | 物2 or 物 == 'x' else ''
    if not 問格 or 問格 in 格:
        if not (問格 == '' and len(格) == 1 and (not 另)):
            return 沒有
    if len(格) == 1 and (not 另):
        if '組數' in 格 and '物' in m.groupdict() and ('度量' in _型({問名})) and ('度量' not in _型({組})):
            return (格, '', f'題目沒說每個 {組} 有多少 {問名}')
        if 問格 == '一共' and '每' in 格:
            if 組 in ('side', 'edge') and __import__('概念.沿邊放', fromlist=['整題幾邊']).整題幾邊(文):
                return 沒有
            return (格, '', f'題目沒說有幾個 {組}')
        if 問格 == '一共' and '組數' in 格 and ('物' in m.groupdict()):
            return (格, '', f'題目沒說每個 {組} 有幾個 {物}')
        return 沒有
    if len(格) != 2 or 0 in 格.values():
        return 沒有
    if 問格 != '一共':
        除 = 格['每'] if 問格 == '組數' else 格['組數']
        if 問格 == '每' and (not _有(文, 字()['要一樣多'])):
            return 沒有
        if 格['一共'] % 除:
            return 沒有
    全文 = {w.lower() for w in re.findall('[A-Za-z]+', 題)}
    叫 = lambda 單, 替: next(((單, w) for w in sorted(全文) if w != 單 and _單數(w) == 單), 替)
    東西 = 物 if 物 not in ('x', '', 組) else 問名 if 問格 != '組數' else next((_單數(w) for w in re.findall('[a-z]+', 文[另[0].end():])[:3] if _單數(w) not in (w, 組)), '') if 另 else ''
    return ({**格, '叫': (叫(組, ('row', 'rows')), 叫(東西, ('chair', 'chairs')))}, 問格, '')

def _型(們: set) -> set:
    import 文法部件
    return {t for w in 們 if w for t in 文法部件.型別(w)}
