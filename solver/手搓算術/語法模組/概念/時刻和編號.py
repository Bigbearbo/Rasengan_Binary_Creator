# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import 文法部件
import 詞形
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def 字們(k: str) -> set:
    return set(字()[k].split())

def _底(句: str) -> list:
    import 接基本行
    return 接基本行.基本行(句)

def _尾(d: dict) -> int:
    return int(d['位']) + len(d['原字'])

def _時刻們(行: list) -> list:
    return sorted([d for d in 語.取欄(行, '數') if d['位'] and d['原字'][:1].isdigit()] + [d for d in 語.取欄(行, '詞') if d['位'] and d['原形'] in 字們('不寫數的時刻')], key=lambda d: int(d['位']))

def 各一刻(句: str) -> list:
    行 = _底(句)
    if len((刻 := _時刻們(行))) != 2:
        return []
    甲, 乙 = 刻
    午 = [_尾(d) for d in 語.取欄(行, '詞') if d['位'] and int(d['位']) == _尾(甲) + 1 and (d['型別'] == '時間')]
    甲尾 = 午[0] if 午 else _尾(甲)
    中 = [w.strip(',').lower() for w in 句[甲尾:int(乙['位'])].split()]
    中 = [w for w in 中 if w and w not in 字們('又一次的小字')]
    前 = 句[:int(甲['位'])].split()
    if len(中) != 3 or 中[0] != 'and' or 中[1] not in 字們('方向的小字') or (中[2] != 'at') or (前[-1:] != ['at']):
        return []
    動 = [d for d in 語.取欄(_底(' '.join(前[:-1]) + '.'), '動') if d['位']]
    if len(動) != 1:
        return []
    from 補省略 import 段
    小位 = 句.index(中[1], 甲尾)
    return [(段([(句[:甲尾], 0), ('.', None)]), []), (段([(句[:_尾(動[0])], 0), (' ', None), (中[1], 小位), (' at ', None), (句[int(乙['位']):].rstrip(' .'), int(乙['位'])), ('.', None)]), [])]

def 幾號到幾號(句: str) -> str:
    行 = _底(句)
    數們, 詞們, 動們 = ([d for d in _時刻們(行) if d['原字'].isdigit()], [d for d in 語.取欄(行, '詞') if d['位']], [d for d in 語.取欄(行, '動') if d['位']])
    for 甲, 乙 in zip(數們, 數們[1:]):
        到 = 句[_尾(甲):int(乙['位'])].strip().lower()
        前面的 = [d for d in 詞們 if _尾(d) < int(甲['位'])]
        if 到 not in 字們('到的小字') or int(乙['原字']) <= int(甲['原字']) or (not 前面的) or (句[_尾(乙):_尾(乙) + 1] in ('%', ':', '/', '-')):
            continue
        詞 = max(前面的, key=lambda d: int(d['位']))
        夾 = 句[_尾(詞):int(甲['位'])].replace(',', ' ').lower().split()
        if not {*夾} <= 字們('編號的話') or (夾 and 'numbered' not in 夾) or 詞['原字'].lower() in 字們('說的是範圍') or (詞['單複'] != '多') or (詞['型別'] in ('時間', '度量', '錢')):
            continue
        if not 夾 and 到 == 'to' and {d['原形'] for d in 動們} & 字們('比數的動作'):
            continue
        if any((int(d['位']) == _尾(乙) + 1 and d['單複'] == '多' for d in 詞們)):
            continue
        起 = min([int(詞['位']), *(int(x['位']) for x in 語.取欄(行, '修') if x['號'] == 詞['號'] and x['位'] and (int(x['位']) < int(詞['位'])) and x['修'].isalpha() and (x['修'].lower() not in 字們('不是名字')))])
        頭 = 句[起:int(詞['位'])].partition(' ')[0]
        if 起 and 頭.endswith('ed') and (not any((int(d['位']) < 起 for d in 動們))):
            起 += len(頭) + 1
        if 'numbered' in 夾 and (前數 := [n['值'] for n in 語.取欄(行, '數') if n['跟'] == 詞['號'] and n['位'] and (int(n['位']) < int(詞['位']))]):
            return f'{句[:_尾(詞)]}{句[_尾(乙):]}' if 前數 == [str(int(乙['原字']) - int(甲['原字']) + 1)] else ''
        名 = 句[起:_尾(詞)]
        名 = 名[0].lower() + 名[1:] if not 起 else 名
        return f"{句[:起]}{int(乙['原字']) - int(甲['原字']) + 1} {名}{句[_尾(乙):]}"
    return ''

def 上下午(題: str) -> str:
    題 = re.sub("\\b([Ii])t['’]s (?=(?:now |already |only )?\\d{1,2}(?::| ?[AaPp]\\.?[Mm]\\b))", '\\1t is ', 題)
    題 = re.sub('\\b(?:was|were) done (?=at \\d{1,2}(?::| ?[AaPp]\\.?[Mm]\\b))', 'finished ', 題)
    題 = re.sub('(?<![\\d:.$])(\\d{1,2})(:\\d\\d)? ?([AaPp])\\.?[Mm]\\b\\.?', lambda m: f"{m[1]}{m[2] or ':00'} {m[3].lower()}.m.", 題)
    做 = '(?:[a-z]+ )?[a-z]+s\\b'
    誰 = '|'.join(['it', *__import__('文法部件').字表()['格']['主']])
    題 = re.sub(f'\\b(and at \\d{{1,2}}:\\d\\d [ap]\\.m\\.) ((?i:{誰})|The|An?) (?={做})', lambda m: f'{m[1]} {m[2].lower()} ', 題)
    return re.sub(f'\\b((?:At \\d{{1,2}}:\\d\\d [ap]\\.m\\.)|(?:at \\d{{1,2}}:\\d\\d [ap]\\.m\\.)(?! [A-Z])) (?=(?:an?|the|his|her|{誰}|[A-Z][a-z]+) {做})', '\\1, ', 題)

def 還有多久(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if len(re.findall('\\d:\\d\\d', ' '.join(身))) != 2 or not re.search('(?i)\\b(?:it is|the time is|the clock (?:shows|reads|says)|now)\\b', ' '.join(身)):
        return 題
    誰 = '(?:(?:the|a|an|his|her|their|its|my|our) )?[A-Za-z]+(?: [a-z]+)?'
    單 = '(?i)how many (?:more )?(?P<單>minutes?|hours?)'
    if (m := re.fullmatch(f'{單} away (?:is|are) (?P<件>{誰})\\?', 問)):
        件 = m['件']
    elif (m := re.fullmatch(f'{單} (?:must|will|should|does|do|did) {誰} (?:(?:have|need) to )?wait (?:for (?P<誰>{誰})|(?:until|before|till) (?P<件>.+))\\?', 問)):
        件 = m['件'] or f"{m['誰']} comes"
    elif (m := re.fullmatch(f'(?i)how many more (?P<單>minutes?|hours?) (?:will|does|do) (?P<誰>{誰}) (?:last|go on|run|continue)\\?', 問)):
        件 = f"{m['誰']} ends"
    else:
        return 題
    return ' '.join([*身, f"How many {m['單']} until {件}?"])

def 問隔多久(題: str) -> str:
    if not re.search('(?i)\\b(?:how long (?:is|was) it|how much time) ', 題):
        return 題
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.fullmatch('(?i)(?:how long (?:is|was) it|how much time (?:(?:is|was) there|pass(?:es|ed)|elapse[sd]|goes by|went by)) (?:from (?P<從>.+?) (?:to|until|till) (?P<到>.+)|between (?P<甲>.+) and (?P<乙>.+))\\?', 問)
    前 = ' '.join(身)
    if not m or re.search('(?i)\\bwhen\\b', 問) or re.search('(?i)\\d [a-z]+ long\\b', 前) or (not re.search('\\d:\\d\\d', 前) and (not re.match('(?i)the (?:start|beginning|end) of ', m['從'] or m['甲']))):
        return 題
    import 單位換算
    單們 = {w.lower().rstrip('s') + 's' for w in re.findall('(?i)\\b(?:\\d+|an?)[ -]([a-z]+)\\b', 前) if 單位換算.倍(w.lower().rstrip('s'), 'minute')}
    return ' '.join([*身, f"How many {(單們.pop() if len(單們) == 1 else 'minutes')} pass from {m['從'] or m['甲']} to {m['到'] or m['乙']}?"])
_隔幾分的鐘 = re.compile('(?i)\\b(?P<幾>\\d+|an?|half an?) (?P<單>minutes?|hours?) (?P<向>after|past|before) (?P<時>\\d{1,2}):(?P<分>\\d\\d) (?P<午>[ap])\\.m\\.')

def 隔幾分的鐘(題: str) -> str:
    import 題文正規
    from fractions import Fraction as F

    def 換(m):
        幾 = {'a': F(1), 'an': F(1)}.get(m['幾'].lower()) or (F(1, 2) if m['幾'].lower().startswith('half') else F(m['幾']))
        分 = 幾 * (60 if m['單'].lower().startswith('hour') else 1) * (-1 if m['向'].lower() == 'before' else 1)
        點 = int(m['時']) % 12 * 60 + int(m['分']) + (720 if m['午'].lower() == 'p' else 0) + 分
        if 點.denominator != 1 or not 0 <= 點 < 1440:
            return m[0]
        return f"at {int(點) // 60 % 12 or 12}:{int(點) % 60:02d} {('p' if 點 >= 720 else 'a')}.m."
    整 = {w: f"12:00 {('p' if __import__('事實表句型').時刻分(w) else 'a')}.m." for w in ('midday', 'noon', 'midnight')}
    中午 = re.sub('(?i)\\b((?:minutes?|hours?) (?:after|past|before)) (noon|midnight)\\b', lambda m: f'{m[1]} {整[m[2].lower()]}', 題)
    *身, 問 = 題文正規.切句(中午) or ['']
    問 = re.sub('(?i)\\bis the (?:end|ending|finish)(?: of (?P<件>the [a-z]+))?\\?$', lambda m: f"does {m['件'] or 'it'} end?", 問)
    新 = [_隔幾分的鐘.sub(換, s) for s in 身]
    if __import__('兩個時刻').問離幾點(問):
        新 = [re.sub('(?i)\\bat (noon|midnight)\\b(?P<點>\\.$)?', lambda m: f'at {整[m[1].lower()]}', s) for s in 新]
    return ' '.join([*新, 問]) if [*新, 問] != 題文正規.切句(中午) else 題

def _光寫幾點(題: str) -> str:
    import 接基本行
    import 題文正規
    import 載入
    from 兩個時刻 import 字 as 進出
    if 接基本行.中文題(題) or not re.search('\\b(?:at|[Ii]t is) (?:1[0-2]|[1-9])(?=[.,]| (?:and|now)\\b)', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    問時候 = re.match('(?i)(?:for |in |at |after )?(?:how (?:long|many (?:more )?(?:minutes|hours))|when|what time)\\b', 問)
    時 = 載入.表('時間速度讀者.json')
    起止 = {*時['開始'], *時['結束']}
    準的 = {x.split()[0] for k in ('睡了', '醒了') for x in 進出()[k]} - {'go', 'get', 'fall'} | {'leave', 'depart', 'arrive'}
    出 = []
    for s in 身:
        行 = _底(s)
        動們 = sorted(((int(d['位']), d['原形']) for d in 語.取欄(行, '動') if d['位']), reverse=True)
        for n in sorted((n for n in 語.取欄(行, '數') if n['位'] and n['原字'].isdigit() and (1 <= int(n['原字']) <= 12) and (n['怎麼跟'] == '省略')), key=lambda n: -int(n['位'])):
            位, 尾 = (int(n['位']), int(n['位']) + len(n['原字']))
            動 = next((v for p, v in 動們 if p < 位), '')
            前, 後 = (s[:位].rstrip().lower(), s[尾:])
            if re.match('(?:[.,]|$| and\\b| now\\b)', 後) and (前.endswith(' at') and (動 in 準的 or (前.endswith(' up at') and 動 == 'get') or (問時候 and 動 in 起止)) or (後.startswith(' now') and 前.split()[-2:] == ['it', 'is'])):
                s = f'{s[:尾]}:00{後}'
        出.append(s)
    return ' '.join([*出, 問]) if 出 != 身 else 題

def 整點(題: str) -> str:
    import 數詞
    字 = 數詞.一到(12)
    數 = lambda w: int(w) if w.isdigit() else 字.get(w.lower())
    題 = _光寫幾點(題)
    return re.sub("(?<!\\band )(?<!\\bto )(?<!\\bor )\\b([A-Za-z]+|\\d{1,2}) o['’]clock\\b", lambda m: f'{h}:00' if (h := 數(m[1])) and 1 <= h <= 12 else m[0], 題)

def 只用幾號(文: str) -> bool:
    return bool(re.search('(?i)\\b(?:are|were) numbered\\b', 文) and re.search('(?i)\\b(?:only|just) (?:the )?(?:even|odd|alternate|multiples?|every)\\b|\\b(?:even|odd|alternate|every (?:other|second|third)|consecutive even|consecutive odd)[- ]number(?:s|ed)?\\b|\\bskip|\\bmultiples? of\\b|\\bnumbers? (?:\\d+ )?(?:is|are|was|were|has|have) (?!from\\b)', 文))

def _編號先理順(句: str) -> list:
    if not re.search('(?i)\\b(?:are|were) numbered\\b|\\bhave numbers from\\b', 句):
        return [句]
    句 = re.sub('(?i)\\bhave numbers from\\b', 'are numbered from', 句)
    句 = re.sub('(?i)\\bnumbered (?:consecutively|in order)\\b', 'numbered', re.sub('(?i)\\b(from|to|through) number (?=\\d)', '\\1 ', 句))
    句 = re.sub('(?i)(?<=\\d),? inclusive(?=\\.$)', '', 句)
    前, 接, 後 = 句.partition(', and the ')
    片 = [前 + '.', 'The ' + 後] if 接 and re.match('[a-z ]+ (?:are|were) numbered\\b', 後) else [句]
    return [*片[:-1], re.sub('^((?:All )?[Tt]he [a-z]+)( (?:in|on) (?:the|his|her|their) [a-z]+) ((?:are|were) numbered\\b.*?)\\.$', '\\1 \\3\\2.', 片[-1])]

def _說成有(新: str, 前面: list) -> str:
    m = re.fullmatch('(?:All )?(?:The|These|the) (\\d+) ([a-z][a-z ]*?)( (?:in|on) (?:the|his|her|their) [a-z]+)?\\.', 新)
    末 = m[2].split()[-1] if m else ''
    同批 = lambda 這, 那: not 這 or not 那 or 這 == 那
    處 = m[3].split()[-1] if m and m[3] else ''
    說過 = set()
    誰的 = lambda 文: (a[1].lower() if (a := re.search(f'(?i)\\b(his|her|their) (?:[a-z]+ )?{處}\\b', 文)) else '') if 處 else ''
    for x in 前面 if m else ():
        if (甲 := 誰的(新)) and (乙 := 誰的(x)) and (甲 != 乙):
            continue
        行 = _底(x)
        詞 = {w['號']: w for w in 語.取欄(行, '詞')}
        for d in 語.取欄(行, '數'):
            if d['跟'] in 詞 and 詞[d['跟']]['原字'].lower() == 末:
                他修 = {r['修'].lower() for r in 語.取欄(行, '修') if r['號'] == d['跟'] and r['修'].isalpha()}
                角們 = 語.取欄(行, '角')
                有的 = {r['號'] for r in 角們 if r['角色'] == '受' and r['誰'] == d['跟']}
                他處 = {詞[r['誰']]['原字'].lower() for r in 角們 if r['誰'] in 詞 and (r['號'] == d['跟'] and r['角色'] == '處' or (r['號'] in 有的 and r['依據'] == '在那裡'))}
                if 同批({*m[2].lower().split()[:-1]}, 他修) and (not 處 or not 他處 or 處 in 他處):
                    說過.add(d['值'].rstrip('*'))
    return 新 if not m else f"There are {m[1]} {m[2]}{m[3] or ''}." if not 說過 else '' if 說過 == {m[1]} else 新

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    if not re.search('\\d (?:through|thru|to) (?:number )?\\d|\\bare numbered\\b', 題) or 接基本行.中文題(題):
        return 題
    *身, 問 = 題文正規.切句(題)
    from 概念.符合條件的數 import 問的是號碼
    if 問的是號碼(問):
        return 題
    出 = []
    挑號 = 只用幾號(' '.join(身)) or bool(re.search('(?i)\\b(?:multiples?|divisible|divided|digits?|even|odd|prime)\\b', 問))
    for i, x in enumerate(身):
        片 = _編號先理順(x)
        新 = 幾號到幾號(片[-1])
        if 新 and re.search('\\b(?:are|were) numbered\\b', 片[-1]) and (挑號 or not re.search('\\d(?: (?:in|on) (?:the|his|her|their) [a-z]+)?\\.$', 片[-1])):
            出.append(x)
            continue
        出 += [y for y in (*片[:-1], _說成有(新, 身[:i])) if y] if 新 else [] if _只說照順序(x) else [x]
    return ' '.join([*出, 問])

def 兩個鐘點之間(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or not re.search('\\d:\\d\\d', 題):
        return 題
    問 = (題文正規.切句(題) or [''])[-1]
    行 = _底(問)
    鐘, 問的 = ([n for n in 語.取欄(行, '數') if ':' in n['原字']], [n for n in 語.取欄(行, '數') if n['值'] == 'x'])
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    單 = 詞.get(問的[0]['跟'], {}) if len(問的) == 1 else {}
    if len(鐘) != 2 or not 問.endswith('?') or 單.get('型別') != '時間' or {k for k, d in 詞.items() if d['型別'] != '時間'} or 語.取欄(行, '代') or {d['原形'] for d in 語.取欄(行, '動')} - {'pass', 'be', 'elapse', 'do'}:
        return 題
    兩 = [問[int(a['位']):b].strip(' ,?') for a, b in ((鐘[0], int(鐘[1]['位'])), (鐘[1], len(問)))]
    兩[0] = ' '.join(兩[0].split()[:-1])
    return f"The event starts at {兩[0]} and ends at {兩[1].rstrip('.')}. How many {單['原字']} does the event last?"

def 先走才到(題: str) -> str:
    import 接基本行
    import 題文正規
    if len(re.findall('\\d:\\d\\d', 題)) != 2 or 接基本行.中文題(題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    return ' '.join([*新, 問]) if 1 <= len(身) <= 2 and (新 := _到了先說(身)) != 身 else 題

def _到了先說(身: list) -> list:
    from fractions import Fraction as F
    from 基本.查 import 用處的字
    from 時間速度讀者 import 端
    件, 頭們 = ([], [])
    for 句 in 身:
        行 = _底(句)
        動, 數 = (語.取欄(行, '動'), 語.取欄(行, '數'))
        for k, v in enumerate(動):
            鐘 = [n for n in 數 if ':' in n['原字'] and any((r['號'] == v['號'] and r['角色'] == '時' and (r['誰'] == n['跟']) for r in 語.取欄(行, '角')))]
            if len(鐘) != 1 or int(鐘[0]['位']) < int(v['位']):
                return 身
            起, 尾 = (int(v['位']), int(動[k + 1]['位']) if k + 1 < len(動) else len(句))
            依 = {r['依據'].lower() for r in 語.取欄(行, '角') if r['號'] == v['號']}
            地 = sorted(((int(d['位']), d['原字'].lower()) for 種 in ('詞', '字') for d in 語.取欄(行, 種) if d['位'] and _尾(v) <= int(d['位']) < int(鐘[0]['位']) and (d['原字'].lower() not in 依)))
            if {*句[_尾(鐘[0]):尾].strip(' .,').split()} - {'and', 'then'}:
                return 身
            小字 = [m['修'].lower() for m in 語.取欄(行, '修') if m['號'] == v['號']]
            哪端 = 端(v['原形'], 小字, any((r['號'] == v['號'] and r['角色'] == '到' for r in 語.取欄(行, '角'))))
            件.append((哪端, 地[-1][1] if 地 else '', F(鐘[0]['值'].rstrip('*')), 句[起:_尾(鐘[0])]))
            頭們.append(句[:起])
    if len(件) != 2 or [x[0] for x in 件] != ['止', '起'] or (not 件[0][1]) or (not 件[1][1]) or (件[0][1] == 件[1][1]) or (件[1][2] >= 件[0][2]):
        return 身
    到, 走 = (件[0][3], 件[1][3])
    return [f'{頭們[0]}{走} and {到}.'] if len(身) == 1 else [f'{頭們[0]}{走}.', f'{頭們[1]}{到}.'] if 頭們[1].strip().lower() in 用處的字('做事的代名詞') else 身

def _只說照順序(句: str) -> bool:
    行 = _底(句)
    動 = 語.取欄(行, '動')
    return len(動) == 1 and 動[0]['原形'] == 'number' and (not 語.取欄(行, '數')) and any((r['角色'] == '主' and r['誰'] == '空' for r in 語.取欄(行, '角'))) and ('order' in {d['原形'] for d in 語.取欄(行, '詞')})

def 問多久(問句: str) -> list:
    q = 問句.strip()
    if (m := re.fullmatch('(?i)in how many (?P<單>minutes?|hours?) (?P<助>is|are|does|do|will|did) (?P<誰>(?:(?:the|a|an|his|her|their|its|my|our) )?[A-Za-z]+(?: [a-z]+)*?)(?: (?P<動>[a-z]+(?: (?:[a-z]+))?))?\\?', q)):
        誰, 動 = (m['誰'], m['動'])
        if 動 is None and m['助'].lower() not in ('is', 'are') and (' ' in 誰):
            誰, _, 動 = 誰.rpartition(' ')
        if m['助'].lower() in ('is', 'are'):
            件 = f"{誰}{(' ' + 動 if 動 else '')} {m['助'].lower()}"
        elif 動:
            件 = f"{誰} {('will ' if m['助'].lower() == 'will' else '')}{_現在式(動, m['助'].lower())}"
        else:
            return []
        return [f"{件[0].upper()}{件[1:]} in x {m['單']}."]
    if (m := re.fullmatch('(?i)how many (?:more )?(?P<單>minutes?|hours?)(?: (?:is|are) (?:it|there|left))? ?(?:left )?(?:until|till|before) (?P<件>.+)\\?', q)):
        件 = m['件']
        行 = [d for d in 語.取欄(_底(件[0].upper() + 件[1:] + '.'), '動') if d['位']]
        件 = 件 if 行 else 件 + ' is'
        return [f"{件[0].upper()}{件[1:]} in x {m['單']}."]
    if (m := re.fullmatch('(?i)(?:for )?how many (?P<單>minutes?|hours?) (?P<助>is|are|was|were) (?P<誰>(?:the|a|an|his|her|their|its|my|our) [a-z]+|[A-Z][a-z]+|it|he|she|they) (?P<樣>[a-z]+(?: [a-z]+){0,3})\\?', q)):
        if m['樣'].split()[0].lower() not in 字們('不是樣子') and (not m['樣'].endswith('ing')):
            return [f"{m['誰'][0].upper()}{m['誰'][1:]} {m['助'].lower()} {m['樣']} for x {m['單']}."]
    return []

def 拆鐘面(句: str) -> list:
    from 補省略 import 段
    from 讀者寫行 import 數們
    if 句.rstrip().endswith('?') or not (字們('不寫數的時刻') & {*句.lower().split()} or any((':' in d.字 or 句[d.位 + len(d.字):].strip().lower()[:4].replace('.', '')[:2] in ('am', 'pm') for d in 數們(句)))):
        return []
    點 = '(?:\\d{1,2}:\\d\\d(?: ?[ap]\\.?m\\b\\.?)?|\\d{1,2} ?[ap]\\.?m\\b\\.?|noon)'
    文 = 句.strip()
    文 = 文 if re.search('[ap]\\.m\\.$', 文, re.I) else 文.rstrip('.')

    def 成(文們):
        出 = []
        for 頭, 鐘, 位, 尾 in 文們:
            出.append((段([(頭, None), ('12:00 p.m.' if 鐘.lower() == 'noon' else 鐘, None if 鐘.lower() == 'noon' else 位), (尾, None)]), []))
        return 出
    if (m := (re.fullmatch(f"(?i)(?:when|if) it(?: is|'s) (?P<甲>{點}) in (?P<哪甲>[^,]+), it(?: is|'s) (?P<乙>{點}) in (?P<哪乙>.+)", 文) or re.fullmatch(f"(?i)it(?: is|'s) (?P<甲>{點}) in (?P<哪甲>[^,]+?),? (?:and|but|while)(?: it(?: is|'s))? (?P<乙>{點}) in (?P<哪乙>.+)", 文))):
        return 成([('It is ', m['甲'], m.start('甲'), f" in {m['哪甲']}."), ('It is ', m['乙'], m.start('乙'), f" in {m['哪乙']}.")])
    if (m := (re.fullmatch(f'(?i)(?P<件>[^,]+?)(?: first)? at (?P<甲>{點}),?(?: and| then| and then)(?: again)? at (?P<乙>{點})(?: again)?', 文) or re.fullmatch(f'(?i)(?P<件>[^,]+?)(?: first)? at (?P<甲>{點}) and(?: again at)? (?P<乙>{點})', 文) or re.fullmatch(f'(?i)(?P<件>[^,]*? (?P<動>[a-z]+)) at (?P<甲>{點}),? and(?: then)?(?: it| he| she)? (?P=動)(?: again)? at (?P<乙>{點})(?: again)?', 文))):
        件 = m['件'][0].upper() + m['件'][1:]
        return 成([(f'{件} at ', m[k], m.start(k), '' if m[k].endswith('.') else '.') for k in ('甲', '乙')])
    if (m := re.fullmatch(f'(?i)(?P<件>[^,]+?) (?:a|for the) (?:second|third|fourth|fifth) time at (?P<甲>{點})', 文)):
        return 成([(f"{m['件']} again at ", m['甲'], m.start('甲'), '' if m['甲'].endswith('.') else '.')])
    if (m := re.fullmatch(f'(?P<前>.+? at (?P<甲>(?i:{點}))),? (?:and|then|and then) (?P<中>[a-z]+ (?:.+ )?)at (?P<乙>(?i:{點}))', 文)) and (主 := _一個頭一個尾(m['前'], m['中'])):
        return 成([(m['前'][:-len(m['甲'])], m['甲'], m.start('甲'), '' if m['甲'].endswith('.') else '.'), (f"{主} {m['中']}at ", m['乙'], m.start('乙'), '' if m['乙'].endswith('.') else '.')])
    if (m := re.fullmatch(f'(?P<前>.+? at (?P<甲>(?i:{點}))),? (?:and|then|and then) (?P<動>[a-z]+)(?: (?:at|in) [^,]+?)? after (?P<幾>\\S+) (?P<單>minutes?|hours?)', 文)) and (主 := _一個頭一個尾(m['前'], m['動'])):
        return [*成([(m['前'][:-len(m['甲'])], m['甲'], m.start('甲'), '' if m['甲'].endswith('.') else '.')]), (段([(f"{主} {m['動']} ", None), (m['幾'], m.start('幾')), (f" {m['單']} later.", None)]), [])]
    鐘 = '|'.join((f'{w}s?|{w}ed' for w in 字們('鐘面的動作')))
    if (m := re.fullmatch(f'(?i)(?:the|a|an|her|his) (?:[a-z]+ )?(?:clock|watch) (?:{鐘}) (?P<甲>{點}) (?:when|as) (?P<件>.+)', 文)):
        return 成([(f"{m['件'][0].upper()}{m['件'][1:]} at ", m['甲'], m.start('甲'), '.' if not m['甲'].endswith('.') else '')])
    if (m := re.fullmatch(f'(?P<件>.+?) at (?P<甲>(?i:{點})) in (?P<哪>(?:an?|one|the) [a-z]+|[A-Z][A-Za-z ]+?),?(?: which is| that is)? (?P<差>\\S+ (?:hours?|minutes?) (?:ahead of|behind) .+)', 文)):
        那 = re.sub('^(?:an?|one) ', 'The ', m['哪'])
        那 = 那[0].upper() + 那[1:]
        return [*成([(f"{m['件']} at ", m['甲'], m.start('甲'), '' if m['甲'].endswith('.') else '.'), ('It is ', m['甲'], m.start('甲'), f" in {m['哪']}.")]), (段([(那 + ' is ', None), (m['差'], m.start('差')), ('.', None)]), [])]
    if (m := re.fullmatch(f'(?P<件>.+?) (?P<幾>\\S+) (?P<單>minutes?|hours?) (?P<向>after|before) (?P<甲>{點})', 文, re.I)) and m['幾'] != 'x' and _一件(m['件']):
        後 = f" in {m['幾']} {m['單']}." if m['向'].lower() == 'after' else f" {m['幾']} {m['單']} ago."
        return [*成([('It is ', m['甲'], m.start('甲'), ' now.')]), (段([(m['件'], m.start('件')), (' in ' if m['向'].lower() == 'after' else ' ', None), (m['幾'], m.start('幾')), (f" {m['單']}" + ('.' if m['向'].lower() == 'after' else ' ago.'), None)]), [])]
    return []

def _一個頭一個尾(前: str, 後: str) -> str:
    import 詞形
    from 時間速度讀者 import 端
    行 = _底(前 + '.')
    動 = [d for d in 語.取欄(行, '動') if d['位']]
    if len(動) == 1 and any((n['位'] and int(n['位']) < int(動[0]['位']) and (n['原字'].lower() not in ('a', 'an', 'one')) for n in 語.取欄(行, '數'))):
        return ''
    尾 = 後.split()[0]
    if len(動) != 1 or 端(詞形.動詞原形(尾) or 尾) != '止' or 端(動[0]['原形'], [w.lower() for w in 前[int(動[0]['位']):].split()[1:2]]) != '起':
        return ''
    return re.sub('^An? ', 'The ', 前[:int(動[0]['位'])].strip())

def _一件(文: str) -> bool:
    from 時間速度讀者 import 端
    行 = _底(文 + '.')
    動 = 語.取欄(行, '動')
    return len(動) == 1 and 端(動[0]['原形']) != '無' and (not [n for n in 語.取欄(行, '數') if n['原字'].lower() not in ('a', 'an')])

def 問鐘面(問句: str) -> list:
    問 = re.sub('(?i)^(?:then |now )', '', 問句.strip().rstrip('?').strip())
    if (m := re.fullmatch('(?i)how long (?P<向>after|past|before) (?P<點>\\d{1,2}(?::\\d\\d)? ?[ap]\\.?m\\.?|\\d{1,2}:\\d\\d|noon|midnight) (?P<助>does|did|will) (?P<誰>.+?) (?P<動>[a-z]+)', 問)):
        import 詞形
        變 = 詞形.動詞變化(m['動'].lower()) or {}
        return [f"{m['誰'][0].upper()}{m['誰'][1:]} {變.get('過' if m['助'].lower() == 'did' else '三') or m['動']} x minutes {m['向'].lower()} {m['點']}."]
    問 = _問的那一截(re.sub('(?i)^(what|which|when) (?:the )?(?:local time|hour)\\b', '\\1 time', 問))
    隔 = _多久後(re.sub('(?i)(?<=\\bit) now$', '', 問))
    if 隔 is None:
        return []
    問, 說 = 隔
    if (m := (re.fullmatch('(?i)what time (?:is|was|will) it(?: be)?(?P<哪>(?: in| at) .+)?', 問) or re.fullmatch('(?i)what (?:is|was|will be|will) the (?:(?:local|current) )?time(?P<哪>(?: in| at) .+?)?(?: be)?', 問))):
        頭 = 'It was' if 說.endswith(' ago') else 'It will be' if 說 else 'It is'
        return [f"{頭} x o'clock{m['哪'] or ''}{說}."] if not (m['哪'] and 說) else []
    if (m := re.fullmatch('(?i)(?:what time|when) (?:does|did|will|should) (?P<誰>it|the .+?|her .+?|his .+?) (?P<動>[a-z]+)', 問)):
        import 詞形
        if (詞形.動詞原形(m['動'].lower()) or m['動'].lower()) in 字們('停下來的動作'):
            return [f"{m['誰'][0].upper()}{m['誰'][1:]} ends at x AM."] if not 說 else []
    if re.fullmatch('(?i)what time is it (?:really|actually)|what time is it really', 問):
        return ["The correct time is x o'clock."] if not 說 else []
    if (m := re.fullmatch(f"(?i)what (?:is|was|will be) the (?P<對>{'|'.join(字們('對的時間'))}) time", 問)):
        return [f"The {m['對'].lower()} time is x o'clock."] if not 說 else []
    鐘 = '|'.join(字們('鐘面的動作'))
    if (m := re.fullmatch(f'(?i)what(?: time)? (?:does|did|will|should) (?P<誰>it|the .+?|her .+?|his .+?) (?:{鐘})', 問)):
        誰 = m['誰']
        return [f"{誰[0].upper()}{誰[1:]} shows x o'clock{說}."]
    if (句 := _問兩次(問)):
        return [句]
    if (m := (re.fullmatch('(?i)what is the (?:time )?difference(?: (?:in|between) .+?)?(?: in (?P<單>hours|minutes))?(?: between .+)?', 問) or re.fullmatch('(?i)how many (?P<單>hours|minutes)(?: is the time)? (?:difference|apart).*', 問))):
        if re.search('(?i)\\b(?:duration|length)s?\\b', 問):
            return []
        兩 = re.search('(?i)\\bthe two ([a-z]+)$', 問)
        return [f"The two {兩[1]} are x {m['單']} apart." if 兩 and m['單'] else f"The time difference is x {m['單'] or 'hours'}."]
    if (m := re.fullmatch('(?i)how many (?P<單>hours|minutes) (?P<向>ahead of|behind) (?P<乙>.+?) is (?P<甲>.+)', 問)):
        return [f"{m['甲'][0].upper()}{m['甲'][1:]} is x {m['單']} {m['向']} {m['乙']}."]
    if (m := re.fullmatch('(?i)how many (?P<單>hours|minutes) is (?P<甲>.+?) (?P<向>ahead of|behind) (?P<乙>.+)', 問)):
        return [f"{m['甲'][0].upper()}{m['甲'][1:]} is x {m['單']} {m['向']} {m['乙']}."]
    return []

def _問兩次(問: str) -> str:
    import 詞形
    單 = '(?P<單>hours|minutes)'
    m = re.fullmatch(f'(?i)how many {單} (?:.+? )?between (?:the|her|his|its|their) (?:two )?(?P<件>[a-z]+(?: [a-z]+)?s)', 問) or re.fullmatch(f'(?i)how many {單} apart (?:are|were) the (?:two )?(?P<件>[a-z]+(?: [a-z]+)?s)', 問)
    if m:
        return f"The two {m['件'].lower()} are x {m['單'].lower()} apart."
    if (m := re.fullmatch(f'(?i)how many {單} later (?:does|did|will) (?:it|he|she|the [a-z ]+?|[A-Z][a-z]+) (?P<動>[a-z]+) again', 問)):
        return f"The two {詞形.動詞變化(m['動'].lower()).get('三') or m['動'] + 's'} are x {m['單'].lower()} apart."
    return ''

def _問的那一截(問: str) -> str:
    import 詞形
    if (m := re.fullmatch('(?i)what (?:is|will be) the (?:hour|minutes?)(?: component| part| value| hand)?(?: of (?:the )?(?:clock reading|time|clock)| (?:on|shown on|shown by) (?:a|the) (?:(?:24|12)-hour )?clock)?(?P<後>(?: (?:in|when) .+)?)', 問)):
        問 = f"What time is it{m['後']}" if not m['後'].lower().startswith(' when') else f"What time does the clock show{m['後']}"
    鐘 = '|'.join(字們('鐘面的動作'))
    if (m := re.fullmatch(f'(?i)what(?: time)? (?:does|did|will) (?:the|a|her|his) (?:[a-z]+ )?(?:clock|watch) (?:{鐘}) (?:when|as) (?P<誰>it|the [a-z ]+?) (?P<動>[a-z]+)', 問)):
        問 = f"What time does {m['誰']} {詞形.動詞原形(m['動'].lower()) or m['動']}"
    return 問

def 問裡有鐘點(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or not re.search('(?i)\\b(?:what|how many (?:hours|minutes))\\b.*\\?\\s*$', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if (m := re.fullmatch('(?i)(?P<頭>what time (?:is|was|will) it(?: be)?|what (?:is|will be) the time) (?P<久>.+?) (?P<向>after|before|past) (?P<鐘>\\d{1,2}:\\d\\d(?: ?[ap]\\.?m\\.?)?|\\d{1,2} ?[ap]\\.?m\\.?|noon)\\?', 問)):
        鐘 = '12:00 p.m.' if m['鐘'].lower() == 'noon' else m['鐘']
        後 = f"will it be in {m['久']}" if m['向'].lower() != 'before' else f"was it {m['久']} ago"
        身, 問 = ([*身, f"It is {鐘.rstrip('.') + '.'}"], f'What time {後}?')
    if (n := re.fullmatch('(?i)(?:after|in) (?P<久>[^,?]+), (?P<問>what (?:time )?(?:is|will|does)\\b.+)\\?', 問)) and any(('時間' in 文法部件.型別(w) for w in n['久'].lower().split())):
        問 = f"{n['問'][0].upper()}{n['問'][1:]} after {n['久']}?"
    if len(re.findall('\\d+', 問)) > 1 or m:
        隔 = _多久後(問.rstrip('?'))
        問 = f'{隔[0]}{隔[1]}?' if 隔 and 隔[1] else 問
    if (n := re.fullmatch('(?i)(?P<問>.*what time is it in [^,?]+?),? if (?P<若>[^,?]+)\\?', 問)):
        身, 問 = ([*身, f"{n['若'][0].upper()}{n['若'][1:]}."], n['問'] + '?')
    身, 問 = ([_地方的鐘(x, 題) for x in 身], _地方的鐘(問, 題))
    return ' '.join([*身, 問])

def _地方的鐘(句: str, 題: str) -> str:
    地 = {*re.findall('(?i:(?:\\d ?[ap]\\.?m\\b\\.?|:\\d\\d|noon|midnight|time(?: is it| will it be)?)) in ([A-Z][A-Za-z]*(?: [A-Z][A-Za-z]*)*)', 題)}
    if not any((x in 句 for x in 地)):
        return 句
    行 = _底(句)
    比 = 字們('鐘面比較多') | 字們('鐘面比較少')
    說 = {*(d['原字'].lower() for d in 語.取欄(行, '字')), *(d['修'].lower() for d in 語.取欄(行, '修')), *(d['依據'].lower() for d in 語.取欄(行, '角'))}
    if not 比 & 說 or not any((d['型別'] == '時間' for d in 語.取欄(行, '詞'))):
        return 句
    名 = [(int(d['位']), d['原字']) for d in 語.取欄(行, '詞') if d['位'] and d['原字'][:1].isupper() and (d['型別'] != '時間')]
    if len(名) == 1 and len(地) == 2 and (名[0][1] in 地) and (not 句.rstrip().endswith('?')) and (句.rstrip(' .').split()[-1].lower() in 比):
        位, 字 = 名[0]
        頭 = 句 if any((d['原形'] == 'time' for d in 語.取欄(行, '詞'))) else f'{句[:位]}The time in {字}{句[位 + len(字):]}'
        return f"{頭.rstrip(' .')} {('of' if 頭.rstrip(' .').lower().endswith('ahead') else '')} the time in {(地 - {字}).pop()}.".replace('  ', ' ')
    if len(名) != 2 or not {w for _, w in 名} & 地 or any((d['原形'] == 'time' for d in 語.取欄(行, '詞'))):
        return 句
    for 位, 字 in sorted(名, reverse=True):
        句 = f'{句[:位]}the time in {字}{句[位 + len(字):]}'
    return 句[0].upper() + 句[1:]

def 一站一句(題: str) -> str:
    import 接基本行
    if 接基本行.中文題(題):
        return 題

    def 換(m):
        後 = f"At {m['站']}, {m['後']}."
        自己 = [d for d in 語.取欄(_底(後), '角') if d['角色'] in ('主', '受')]
        return f"{m['前']}. {後}" if 自己 else m[0]
    序 = '(?:first|second|third|fourth|fifth|last|next)'

    def 兩邊(m):
        甲, 乙 = (_底(x + '.') for x in (m['甲'], m['乙']))
        全 = all((語.取欄(x, '動') and any((d['角色'] in ('主', '受') for d in 語.取欄(x, '角'))) for x in (甲, 乙)))
        return f"{m['甲']}. {m['乙'][0].upper()}{m['乙'][1:]}." if 全 else m[0]
    題 = re.sub(f'(?P<甲>(?<![^ ])[^.,?]+ at the {序} [a-z]+),? (?:and|then|and then) (?P<乙>[^.,?]+ at the {序} [a-z]+)\\.', 兩邊, 題)
    return re.sub('(?P<前>\\bAt the [^,.?]+, [^.?]+?),? (?:and|then|and then) at (?P<站>the [a-z]+(?: [a-z]+)?), (?P<後>[^.?]+)\\.', 換, 題)

def 每站都一樣(題: str) -> str:
    import 數
    import 數詞
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or not re.search('(?i)\\bat each\\b|\\bat each [a-z]+\\.', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    站 = '(?P<站>[a-z]+?)s?'
    們 = [(i, m) for i, s in enumerate(身) if (m := (re.fullmatch(f'At each(?: of (?:the )?(?:next |first )?(?P<幾>\\S+))? {站}, (?P<事>.+)\\.', s) or re.fullmatch(f'(?P<幾>)(?P<事>[^,]+) at each {站}\\.', s)))]
    值 = lambda x: next((int(n.值) for n in 數.吃數(x) if n.值.denominator == 1), 0) if x else 0
    if len(們) != 1 or not 問.endswith('?'):
        return 題
    i, m = 們[0]
    序 = {v: w for w, v in 數詞.第幾.items()}
    共, 名 = (值(m['幾']), m['站'])
    if (n := re.search(f',? after (?:the (?P<第>[a-z]+) {名}|(?P<數>\\S+) {名}s)(?=\\?)', 問)):
        到 = 數詞.第幾.get(n['第'], 0) if n['第'] else 值(n['數'])
        問 = 問[:n.start()] + (f' after the {序[到]} {名}' if 到 in 序 else '') + 問[n.end():]
    else:
        到 = 共 if re.search('(?i)\\bget(?:s|ting)? (?:on|off)\\b|\\bboards?\\b', m['事']) else 0
        問 = re.sub('(?i) (?:then|after that|at the end)(?=\\?)', ' now', 問)
    if not 到 and (not 共) and re.search('(?i)\\bget(?:s|ting)? (?:on|off)\\b|\\bboards?\\b', m['事']) and re.search('(?i)\\b(?:now|left|on|in|aboard|there)\\b', 問):
        from 事實種類 import 分不清
        raise 分不清(f'一共幾個 {名}，沒說')
    if not 1 <= 到 <= 10 or (共 and 到 > 共) or i == 0:
        return 題
    開頭 = [n for n in 語.取欄(_底(身[0]), '數') if n['位'] and n['原字'].lower() not in ('a', 'an')]
    物 = {d['號']: d['原字'] for d in 語.取欄(_底(身[0]), '詞')}.get(開頭[0]['跟'], '') if len(開頭) == 1 else ''
    事 = re.sub('\\b(\\d+)(?= (?:gets?|boards?|leaves?) ?)', f'\\1 {物}', m['事']) if 物 else m['事']
    車 = re.match('(?:An?|The) ([a-z]+) ', 身[0])
    if 車:
        問 = re.sub('\\b(are|were) aboard\\b', f'\\1 on the {車[1]}', 問)
    return ' '.join([*身[:i], *(f'At the {序[k]} {名}, {事}.' for k in range(1, (共 or 到) + 1) if k in 序), *身[i + 1:], 問])

def 問裡過了多久(題: str) -> str:
    import 接基本行
    import 題文正規
    單 = '|'.join((f'{w}s?' for w in 字們('一段時間的單位')))
    if 接基本行.中文題(題):
        return 題
    題 = re.sub(f'(?i)\\b(?P<頭>(?:there (?:are|is|were|was)|has|had) (?:still |only )?\\S+ (?:more )?(?:{單})) (?:remaining|to go)(?=[.,])', '\\g<頭> left', 題)
    題 = re.sub('(?i)\\b(?:a )?half (?:an |a )?hour (?:has|have) (?=(?:already )?(?:passed|elapsed|gone))', '30 minutes have ', 題)
    題 = re.sub(f"(?i)\\ban? (?={'|'.join(字們('一段時間的單位'))})(?=[a-z]+ (?:ago|has (?:already )?(?:passed|elapsed|gone by))\\b)", '1 ', 題)
    if not re.search('(?i)\\bafter\\b[^.?]*\\?\\s*$|\\bafter\\b[^.?]*, how\\b', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    久 = f'(?P<久>(?:the first )?(?:\\d+|[a-z-]+) (?:{單}))'
    if (m := re.fullmatch(f'(?i)(?:after )?{久} (?:of|into) an? (?P<整>\\d+)-(?P<單>{單}) (?P<件>[a-z]+(?: [a-z]+)?), (?P<問>how (?:many (?:more )?(?:{單})|much (?:longer|more time|time))\\b.+)\\?', 問)):
        久們 = m['久']
        return ' '.join([*身, f"The {m['件']} lasts {m['整']} {m['單'].rstrip('s')}s.", f'{久們[0].upper()}{久們[1:]} have passed.', f"{m['問'][0].upper()}{m['問'][1:]}?"])
    m = re.fullmatch(f'(?i)after {久},? (?P<問>how (?:many (?:more )?(?:{單})|much (?:longer|more time|time)|long)\\b.+)\\?', 問) or re.fullmatch(f'(?i)(?P<問>how (?:many (?:more )?(?:{單})|much (?:longer|more time|time))\\b.+?),? after {久}\\?', 問)
    m = m or re.fullmatch(f'(?i)(?P<問>how (?:many (?:more )?(?:{單})|much (?:longer|more time|time))\\b.+?),? {久} after (?:it|the [a-z]+) (?:starts?|begins?|started|began)\\?', 問)
    if not m or not {*re.findall('[a-z]+', m['問'].lower())} & {'left', 'remain', 'remains', 'remaining', 'longer', 'more'}:
        return 題
    久 = re.sub('(?i)^the first ', '', m['久'])
    return ' '.join([*身, f'{久[0].upper()}{久[1:]} have passed.', f"{m['問'][0].upper()}{m['問'][1:]}?"])

def _多久後(問: str):
    import 單位換算
    from 讀者寫行 import 數們
    數 = [d for d in 數們(問) if d.值 not in (None, 'x') and (not re.search('(?i)\\b(?:the|her|his|its|their) $', 問[:d.位]))]
    if not 數:
        return (問, '')
    單們 = [單位換算.倍(問[d.位 + len(d.字):].split()[0], 'minute') if 問[d.位 + len(d.字):].split() else None for d in 數]
    if None in 單們:
        return None
    from fractions import Fraction as F
    起, 迄 = (數[0].位, 數[-1].位 + len(數[-1].字))
    迄 += len(re.match(' ?[A-Za-z]+', 問[迄:])[0])
    前, 後 = (問[:起].rstrip(), 問[迄:].strip())
    中 = re.sub('[a-z]+|\\d+(?:\\.\\d+)?|[\\s,-]', '', 問[起:迄].lower())
    分 = sum((F(str(d.值)) * F(k) for d, k in zip(數, 單們)))
    if 中 or 分.denominator != 1:
        return None
    向 = '前' if 後 in ('ago', 'earlier') else '後' if 後 in ('later', 'from now', 'from then') or (not 後 and re.search('(?i)\\b(?:in|after)$', 前)) else ''
    if not 向:
        return None
    前 = re.sub('(?i) (?:in|after|exactly)$', '', 前)
    return (前, f' {分} minutes ago' if 向 == '前' else f' in {分} minutes')

def _現在式(動: str, 助: str) -> str:
    import 詞形
    頭, 空, 尾 = 動.partition(' ')
    return (詞形.動詞變化(頭)['三'] if 助 == 'does' and '三' in 詞形.動詞變化(頭) else 詞形.動詞變化(頭)['過'] if 助 == 'did' else 頭) + 空 + 尾
_到那時 = re.compile('(?i),? (?:at|by) (?:(?P<那>that (?:time|point))|(?P<刻>[a-z]+?)(?:[- ]?time)?)(?=\\?)')

def 到那時就是現在(題: str) -> str:
    from 基本.查 import 字式
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not (m := _到那時.search(問)):
        return 題
    if m['刻'] and (m['刻'][0].isupper() or '人' in __import__('文法部件').型別(m['刻'].lower()) or m['刻'].lower() in __import__('基本.查', fromlist=['用處的字']).用處的字('做事的代名詞') | {'him', 'her', 'them'}):
        return 題
    if m['刻'] and '車' in __import__('文法部件').型別(m['刻'].lower()):
        return 題
    文, 刻 = (' '.join(身), (m['刻'] or '').lower())
    if re.search(f"(?i)\\b(?:after|afternoon|evening|later|tonight|until|between|from \\d|a\\.m\\.|p\\.m\\.|{字式('每一個')} {字式('一段時間')})\\b", 文):
        return 題
    if m['那'] or (前 := re.compile(f'(?i),? (?:before|by) {刻}(?:[- ]?time)?\\b')).search(文):
        文 = 文 if m['那'] else 前.sub('', re.sub(f'(?i)(^|[.!?] )(?:before|by) {刻}(?:[- ]?time)?, ([a-z0-9])', lambda x: x[1] + x[2].upper(), 文))
        後 = ' after that' if re.match('(?i)what (?:is|was)\\b', 問) and re.search('\\d', 文) else ''
        return f'{文} {問[:m.start()]}{後}?'
    return 題
