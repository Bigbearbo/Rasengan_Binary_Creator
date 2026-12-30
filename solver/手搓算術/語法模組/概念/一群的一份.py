# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
_幾成 = {'percentage', 'percent', 'fraction'}
_不是問全部 = {'more', 'left', 'remaining', 'other', 'rest', 'empty', 'not', 'remain', 'remains'}

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return 題
    句們[-1] = _剪下的那段(句們[:-1], 句們[-1])
    新 = [_像(x) and _拆(list(接基本行.基本行(x.replace('-handed ', 'handed ')))).replace('handed.', '-handed.') or x for x in 句們[:-1]]
    問 = _兩樣都是(_補是誰的(_補幾個什麼(句們[-1], 新), 新), 新)
    return ' '.join([*新, 問]) if ' '.join([*新, 問]) != ' '.join((x.strip() for x in 題文正規.切句(題) if x.strip())) else 題

def _剪下的那段(前: list, 問: str) -> str:
    m = re.fullmatch('(?:How (?:long|many [a-z]+ long) is|What is the length of) the (?:(?P<剪>(?:cut|cut-off|removed|severed) (?:piece|part|section|portion)|(?:piece|part|section|portion) (?:that )?(?:(?:is|was) (?:cut off|removed)|(?:he|she|they|[A-Z][a-z]+) (?:cuts?|removed|removes) off))|(?:remaining|leftover|other) (?:piece|part|section|portion))\\?', 問)
    長 = [x for s in 前 if (x := re.fullmatch('(?:An?|The) (?P<物>[a-z]+(?: [a-z]+)?) is [\\d./]+ (?P<單>[a-z]+) long\\.', s))]
    if not m or len(長) != 1 or sum((bool(re.search('\\b(?:cuts?|removed|removes)\\b', s)) for s in 前)) != 1:
        return 問
    return f"How many {長[0]['單']} are cut off?" if m['剪'] else f"How long is the {長[0]['物']} now?"

def _像(句: str) -> bool:
    字們 = 句.split()
    return any((甲 == 'of' and 乙[:1].isdigit() for 甲, 乙 in zip(字們, 字們[1:])))

def _是裡面的(群: dict, 物: dict) -> bool:
    活的 = 物['型別'] in ('人', '動物')
    return 物['型別'] == {'一群人': '人'}.get(群['型別'], '動物' if 'animal_group' in ' '.join(map(str, 群.values())) else None) or (群['型別'] == '容器' and (not 活的))

def 全部有多少(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if (新 := _同一筆錢(句們)):
        return 新
    if len(句們) != 2 or not 句們[1].endswith('?') or ' of ' not in 句們[0] or {'is', 'are', 'was', 'were'}.isdisjoint(句們[0].split()):
        return 題
    return _全部(*句們) or 題

def 剩的占原來(題: str) -> str:
    import 接基本行
    import 載入
    import 題文正規
    from 基本.查 import 用處的字
    if 接基本行.中文題(題) or not {*re.findall('[a-z]+', 題.lower())} & 用處的字('剩下來'):
        return 題
    *身, 問 = [x.strip() for x in 題文正規.切句(題) if x.strip()] or ['']
    問的 = 載入.表('問什麼.json')
    原 = re.compile(f"\\b(?:{'|'.join([*問的['起初'], *載入.表('少算了一筆.json')['問原來']])})\\b")
    if not 身 or not 問.endswith('?') or (not 原.search(問)):
        return 題
    行們 = [list(接基本行.基本行(x)) for x in 身]
    數們 = [(k, d) for k, 行 in enumerate(行們) for d in 語.取欄(行, '數') if re.search('\\d', d['值'])]
    幾們, 成們 = ([x for x in 數們 if x[1]['值'].isdigit()], [x for x in 數們 if '/' in x[1]['值']])
    if len(數們) != 2 or len(幾們) != 1 or len(成們) != 1:
        return 題
    (k, 幾), (j, 成) = (幾們[0], 成們[0])
    前, 後 = (身[j][:int(成['位'])], 身[j][int(成['位']) + len(成['原字']):])
    物 = next((d['原字'] for d in 語.取欄(行們[k], '詞') if d['號'] == 幾['跟']), '')
    是 = {d['原形'] for d in 語.取欄(行們[j], '動') if int(d['位']) < int(成['位'])} <= {'be', 'have', 'represent', 'equal', 'make'} and re.search('\\b(?:is|are|was|were|represents?|represented|equals?|makes? up)(?: only| exactly| just)? $', 前)
    if not 物 or not 是 or (not 後.startswith(' of ')) or (not 原.search(後)) or (k > j) or (not {*re.findall('[a-z]+', 身[k].lower())} & 用處的字('剩下來')):
        return 題
    if 物.lower() not in 問.lower() and (not any((re.search(f'\\b{名}\\b', 問) for 名 in 問的['就是幾個']))):
        return 題
    return f"{幾['值']} {物} are {成['值'].rstrip('*')} of the {物}. How many {物} were there at first?"

def _同一筆錢(句們: list) -> str:
    if len(句們) != 3:
        return ''
    甲 = re.fullmatch('The ([a-z]+) (?:is|was) (?:\\$(\\d+)|(\\d+) dollars)\\.', 句們[0])
    乙 = re.fullmatch('The ([a-z]+) (?:is|was) (\\d+%|\\d+/\\d+) of (the (?:[a-z]+ )?price)\\.', 句們[1])
    問 = re.fullmatch('What (?:is|was) (the (?:[a-z]+ )?price)\\?', 句們[2])
    if not 甲 or not 乙 or (not 問) or (甲[1] != 乙[1]) or (乙[3] != 問[1]):
        return ''
    return f'{甲[2] or 甲[3]} points are {乙[2]} of the points. How many points are there?'

def _問它多少錢(問行: list, 物: str) -> bool:
    from 基本.查 import 用處的字
    修 = {d['修'].lower() for d in 語.取欄(問行, '修')}
    詞 = [d['原形'] for d in 語.取欄(問行, '詞') if d['型別'] != '錢']
    return 詞 == [物] and 修 <= {*用處的字('全部'), *用處的字('指前面那個'), 'full'}

def _全部(句: str, 問: str) -> str:
    import 事實_份
    import 問句還原
    import 接基本行
    if not {*問.lower().rstrip('?').split()}.isdisjoint(_不是問全部):
        return ''
    行們, 問行 = (list(接基本行.基本行(句)), list(接基本行.基本行(問)))
    詞, 問詞 = ({d['號']: d for d in 語.取欄(x, '詞')} for x in (行們, 問行))
    數們, 動們 = (語.取欄(行們, '數'), 語.取欄(行們, '動'))
    份, 個 = ([d for d in 數們 if d['乘'] == '*' and d['怎麼跟'] == '其中'], [d for d in 數們 if d['值'].isdigit() and (not d['乘']) and (d['怎麼跟'] == '幾個')])
    if len(數們) != 2 or len(份) != 1 or len(個) != 1 or (len(詞) != 2) or (not {份[0]['跟'], 個[0]['跟']} == {*詞}) or (len(動們) != 1) or (語.取欄(行們, '類')[0]['類'] != '是') or (動們[0]['情形'] != '發生'):
        return ''
    整, 物 = (詞[份[0]['跟']], 詞[個[0]['跟']])
    問數 = [d for d in 語.取欄(問行, '數') if d['值'] == 'x']
    別的詞 = [d for d in 問詞.values() if d['原形'] != 整['原形']]
    if 整['單複'] != '單' or 物['單複'] != '多' or (物['型別'] == '錢' and (not _問它多少錢(問行, 整['原形']))) or (len(問數) != 1) or (len(語.取欄(問行, '數')) != 1) or (整['原形'] not in {d['原形'] for d in 問詞.values()}) or (len(別的詞) > 1):
        return ''
    成, 幾, 名 = (份[0]['值'], 個[0]['值'], 物['原字'])
    if 物['型別'] == '錢':
        return f'{幾} points are {成} of the points. How many points are there?'
    if 整['型別'] == '一群人':
        return f"{幾} {名} are {成} of the {別的詞[0]['原字']} in the {整['原字']}. {問}" if len(別的詞) == 1 and 別的詞[0]['型別'] == 物['型別'] == '人' and (別的詞[0]['原形'] == 物['原形'] or 事實_份.是通稱(別的詞[0]['原形'])) else ''
    if 別的詞 and 別的詞[0]['原形'] != 物['原形'] or (別的詞 and 'cost' in 問.lower()) or (not 別的詞 and (not 問句還原.問得到(問, 物['原形']))):
        return ''
    return f'{幾} {名} are {成} of the {名}. How many {名} are there?'

def 問的是它(物: str, 問: str) -> bool:
    import 事實_份
    import 問句還原
    import 詞形
    單 = lambda w: 詞形.幹(w.lower()) or w.lower()
    物字, 字們 = ([單(w) for w in 物.split()][-1:], 問.lower().rstrip('?').split())
    if not 物字 or 字們[:1] != ['how'] or len(字們) < 3 or (物字[0] in ('dollar', 'cent')):
        return True
    if 字們[1] != 'many':
        return 'cost' not in 字們 and (字們[1] not in ('long', 'deep', 'far', 'tall', 'high', 'wide', 'much') or 物字[0] in {單(w) for w in 字們} or 問句還原.問得到(問, 物字[0]))
    return 物字[0] in {單(w) for w in 字們} or any((事實_份.是通稱(w) for w in 字們[2:4]))

def _拆(行們: list) -> str:
    import 數詞
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    數們 = [d for d in 語.取欄(行們, '數') if d['原字'].lower() not in 數詞.冠]
    動們, 角 = (語.取欄(行們, '動'), 語.取欄(行們, '角'))
    有 = {d['號'] for d in 語.取欄(行們, '類') if d['類'] == '有'}
    if len(數們) != 2 or len(詞) != 2 or len(動們) != 1 or (動們[0]['號'] not in 有) or (動們[0]['情形'] != '發生'):
        return ''
    誰 = lambda 號, 色: [d['誰'] for d in 角 if d['號'] == 號 and d['角色'] == 色]
    主, 受 = (誰(動們[0]['號'], '主'), 誰(動們[0]['號'], '受'))
    if len(主) != 1 or len(受) != 1 or (not {*主, *受} <= {*詞}):
        return ''
    群, 物 = (詞[主[0]], 詞[受[0]])
    全, 份 = ([d for d in 數們 if d['跟'] == x] for x in ((誰(主[0], '內') or [''])[0], 受[0]))
    樣 = [m['修'] for m in sorted(語.取欄(行們, '修'), key=lambda m: int(m['位'] or 0)) if m['號'] == 受[0]]
    if len(全) != 1 or len(份) != 1 or (not 樣) or (物['單複'] != '多') or (群['單複'] != '單') or (not _是裡面的(群, 物)) or (not all((d['值'].isdigit() for d in (*全, *份)))) or (int(份[0]['值']) >= int(全[0]['值'])):
        return ''
    return f"There are {全[0]['值']} {物['原字']} in the {群['原字']}. {份[0]['值']} of the {物['原字']} are {' '.join(樣)}."

def _兩樣都是(問: str, 前: list) -> str:
    m = re.fullmatch('(How many) ([a-z]+) (are|were) (?:both )?([a-z-]+) and ([a-z-]+)\\?', 問)
    if not m:
        return 問
    頭, 物, 是, 甲, 乙 = m.groups()
    對 = [(x, y) for x, y in ((甲, 乙), (乙, 甲)) if any((f'of the {x} {物} ' in 句 + ' ' and 句.rstrip('.').split()[-1] == y for 句 in 前))]
    return f'{頭} {對[0][0]} {物} {是} {對[0][1]}?' if len(對) == 1 else 問

def _補幾個什麼(問: str, 前: list) -> str:
    import 接基本行
    import 詞形
    m = re.fullmatch('How many (?P<做>(?P<動>[a-z]+)(?: [^?]*)?)\\?', 問)
    if not m or not 詞形.查動詞(m['動']) or 詞形.查動詞(m['動'])['原形'] != m['動'] or (m['做'].split()[1:2] == ['of']) or re.search('\\b(?:are|is|were|was|do|does|did|can|could|will|would|should|must|have|has|had)\\b', m['做']):
        return 問
    if not any((d['位'] == str(m.start('動')) and d['情形'] == '發生' for d in 語.取欄(list(接基本行.基本行(問)), '動'))):
        return 問
    數過 = set()
    for x in 前:
        行們 = list(接基本行.基本行(x))
        詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
        數過 |= {詞[d['跟']]['原字'].lower() for d in 語.取欄(行們, '數') if d['跟'] in 詞 and 詞[d['跟']]['單複'] == '多' and (d['怎麼跟'] in ('幾個', '其中'))}
    return f"How many {數過.pop()} {m['做']}?" if len(數過) == 1 and (not 數過 & {m['動'], m['動'] + 's'}) else 問

def _補是誰的(問: str, 前: list) -> str:
    import 接基本行
    頭, 是, 樣 = next((x for 字 in (' is ', ' are ', ' were ', ' was ') if (x := 問.partition(字))[1]), (問, '', ''))
    字們 = 頭.lower().split()
    if len(字們) != 2 or 字們[0] != 'what' or 字們[1] not in _幾成 or (not 樣) or (樣.split()[0].lower() in ('the', 'a', 'an', 'of', 'that', 'this')):
        return 問
    群們 = set()
    for x in 前:
        行們 = list(接基本行.基本行(x))
        詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
        群們 |= {詞[d['跟']]['原字'] for d in 語.取欄(行們, '數') if d['怎麼跟'] == '其中' and d['跟'] in 詞}
    return f"{頭} of the {群們.pop()} {('were' if 是.strip().startswith('w') else 'are')} {樣}" if len(群們) == 1 else 問
