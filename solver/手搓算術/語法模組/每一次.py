# -*- coding: utf-8 -*-
import re
import 換成問的單位
import 移轉字
import 詞形
import 題文正規
_數 = '(?<![\\w.])\\$?(?P<{}>\\d+(?:\\.\\d+)?)(?![\\w:]|\\.\\d)'
_每 = '(?:each|every)'
_時單 = ('second', 'minute', 'hour', 'day', 'week', 'month', 'year')

def _幹(w: str) -> str:
    return 詞形.幹(w.lower()) or w.lower()

def _字根(文: str) -> set:
    return {x for w in re.findall('[a-z]{2,}', 文.lower()) if w not in ('the', 'an', 'he', 'she', 'it', 'they', 'his', 'her', 'to', 'of', 'in', 'on', 'at', 'up', 'out', 'away', 'by') for x in (_幹(w), 詞形.動詞原形(w) or _幹(w))}

def _多少(句: str, 幾) -> dict | None:
    m = re.search(f"(?:^|\\b)(?P<主>(?:[Tt]he |[Aa]n? |[Hh]is |[Hh]er )?[A-Za-z]+(?: [a-z]+)?) (?:can |could |will |must |should |is able to |has to |had to )?(?P<動>(?!up\\b|out\\b|away\\b|in\\b|only\\b)[a-z]+)(?: up| out| away| in)? {_數.format('幾')}(?: more| new)?(?P<物>(?: [a-z]+){{0,3}})", 句)
    if not m and (k := re.match(f'\\$?{re.escape(幾)}(?: more)? (?P<物>[a-z]+(?: [a-z]+)?) (?P<動>[a-z]+)(?: (?:out|away|in|on|off|up|down))?(?: (?:the|from|into|of) [a-z ]+)?$', 句)) and 詞形.查動詞(k['動']):
        return {'主': '', '動': k['動'], '幾': 幾, '物': _幹(k['物'].split()[-1])}
    if not m or m['幾'] != 幾:
        return None
    物 = []
    for w in m['物'].split():
        if w in ('on', 'in', 'at', 'to', 'for', 'from', 'with', 'of', 'into', 'each', 'every', 'per', 'up', 'out', 'a', 'an', 'during', 'and', 'by', 'when', 'left', 'away'):
            break
        物.append(w)
    錢 = f"${m['幾']}" in 句 or (物 and _幹(物[-1]) == 'dollar')
    return {'主': m['主'], '動': m['動'], '幾': m['幾'], '物': 'dollar' if 錢 else _幹(物[-1]) if 物 else ''} if 物 or 錢 else None

def _率(句: str) -> dict | None:
    體 = 句.rstrip('.')
    隔 = ''
    if (m := re.match(f'(?i)(?:{_每} time|whenever|when) (?P<事>[^,\\d]+), (?P<主句>.+)$', 體)):
        次, 主句 = (_字根(m['事']) | {'time', 'trip'}, m['主句'])
    elif (m := re.match(f"(?i)(?:(?:with|on|in|during|for|at) )?(?:the end of )?{_每} (?P<次>[a-z]+)(?P<又>(?: (?:to|of|in|on|up|at|around) [^,\\d]+| (?:he|she|it|they) [a-z]+(?=,))?),? (?P<主句>(?:(?:(?:the|his|her) )?[A-Za-z]+(?: [a-z]+)* )?{_數.format('甲')}.*)$", 體)):
        次, 主句 = (_字根(m['次']), m['主句'])
        if m['又'] and (not m['主句'].split()[0][:1].isupper()) and (',' not in 體):
            主句 = f"It {m['主句']}"
        elif not re.match('\\$?\\d', 主句) and 詞形.查動詞(主句.split()[0]) and (not 主句.split()[0][:1].isupper()) and (主句.split()[0] not in ('he', 'she', 'it', 'they')):
            主句 = f'It {主句}'
    elif (m := re.match(f'(?P<主句>.+?) (?:(?:on|in|with|for|during|per|at) )?(?:{_每}|per|a) (?P<隔>\\d+) (?P<次>[a-z]+)(?P<後>[^\\d]*)$', 體)):
        次, 主句, 隔 = (_字根(m['次']), m['主句'], m['隔'])
    elif (m := re.match('(?P<主句>.+?) at a time(?P<後>[^\\d]*)$', 體)):
        次, 主句 = ({'time', 'trip'}, m['主句'])
    elif (m := re.match(f'(?P<主句>.+?) {_每} time (?P<事>[^\\d]+)$', 體)):
        次, 主句 = (_字根(m['事']) | {'time', 'trip'}, m['主句'])
    elif (m := re.match(f'(?P<主句>.+?) (?:(?:(?:up|out|down|over) )?(?:on|in|with|for|during|at) (?:the end of )?{_每}|{_每}|per) (?P<次>[a-z]+)(?P<後>[^\\d]*)$', 體)):
        次, 主句 = (_字根(m['次']), m['主句'])
    else:
        return None
    們 = re.findall(_數.format('_'), 主句)
    if len(們) != 1 or re.search(f'(?i)\\b{_每}\\b', 主句) or (not (多 := _多少(主句, 們[0]))):
        return None
    return {**多, '次': 次 | ({詞形.動詞原形(多['動']) or 多['動']} if 'time' in 次 else set()), '隔': 隔, '句': 體}

def _做幾次(句: str, 次: set, 隔: str) -> str:
    們 = list(re.finditer(f"{_數.format('幾')} (?P<名>[A-Za-z]+)", 句))
    if len(們) != 1 or len(re.findall('\\d+', 句)) != 1 or '$' in 句:
        return ''
    名 = _字根(們[0]['名'])
    if 'time' in 名:
        動們 = {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', 句[:們[0].start()]) if 詞形.查動詞(w)}
        return 們[0]['幾'] if 動們 & (次 | {'do'}) else ''
    return 們[0]['幾'] if 名 & 次 else ''

def _沒有這幾次(句: str, 率: dict) -> bool:
    import 接基本行
    import 做幾個用掉多少
    import 螺旋語 as 語
    底 = 接基本行.基本行(句)
    動 = 語.取欄(底, '動')
    if any((d['情形'] == '沒做' for d in 動)):
        return True
    if (詞形.動詞原形(率['動']) or 率['動']) not in ('need', 'require', 'take', 'use') or (_幹(率['主'].split()[-1]) not in 率['次'] and (not re.match('(?i)each|every', 率['句']))):
        return False
    詞 = {d['號']: d['原形'].lower() for d in 語.取欄(底, '詞')}
    數的 = [詞[d['跟']] for d in 語.取欄(底, '數') if d['值'].isdigit() and d['原字'].lower() not in ('a', 'an') and (d['跟'] in 詞)]
    return any((not {w, _幹(w)} & (率['次'] | _字根(率['句'])) for w in 數的)) or (len(動) == 1 and bool(re.search(f"\\b{動[0]['原字']} (?:[a-z]+ )?\\d", 句)) and (' to ' not in 句) and 做幾個用掉多少.不是在做(動[0]['原形']))
_就是在做 = {'do', 'continue', 'keep', 'last', 'go', 'take', 'pass', 'repeat'}

def _是那件事(句: str, 率: dict) -> bool:
    m = re.search('^(?:(?:[A-Z][a-z]+ [\\w ]*, )?)(?P<主>(?:The|An?|His|Her|This|That) [a-z]+(?: [a-z]+)??|[A-Z][a-z]+) (?P<前>(?:(?:only|also|then|just|has|have|had|is|are|was|were|will|can|could) )*)(?P<動>[a-z]+)', 句)
    if not m or not 詞形.查動詞(m['動']):
        return True
    動 = 詞形.動詞原形(m['動']) or m['動']
    人 = m['主'].split()[0] not in ('The', 'A', 'An', 'This', 'That', 'It')
    if 動 in _就是在做 or 動 == (詞形.動詞原形(率['動']) or 率['動']) or (re.search('\\b(?:is|are|was|were)\\b', m['前']) and (not 人)):
        return True
    if 動 in ('work', 'operate', 'run'):
        return 動 != 'run' or not 人
    return bool((_字根(句) & _字根(率['句'])) - 率['次'] - _字根(m['主']) - _字根(率['主']))

def _本來(句: str, 物: str) -> str:
    m = re.fullmatch(f"(?:[A-Z][a-z]+|He|She|It|They|(?:The|An?|His|Her) [a-z]+(?: [a-z]+)?|There) (?:currently |already )?(?:(?:has|had) (?:saved|collected)|has|had|have|carries|carried|holds|held|contains?|contained|is|are|was|were|(?:starts|started|begins|began)(?: (?:on )?[A-Z][a-z]+)? with) {_數.format('幾')} ?(?P<物>[a-z ]*?)(?: (?:in|on|inside|at) [a-z' ]+)?\\.", 句)
    if not m:
        return ''
    名 = 'dollar' if '$' in 句 else _幹((m['物'].split() or [''])[-1])
    return m['幾'] if 名 == 物 else ''
_還有別的 = re.compile('(?i)\\b(?:square|area|perimeter|half|twice|double|triple|percent|closed|empty|rest|(?:third|quarter|fourth|fifth|sixth|tenth)s? (?:of|as))\\b|%')

def _是一次(率: dict) -> bool:
    import 文法部件
    if any(({'度量', '錢'} & set(文法部件.型別(w)) for w in 率['次'])) or 'second' in 率['次']:
        return False
    return not (率['物'] == 'dollar' and (詞形.動詞原形(率['動']) or 率['動']) in ('cost', 'charge', 'sell', 'be', 'price'))

def _失(動: str) -> str:
    return (移轉字.動詞表().get(動) or ('', ''))[1]

def _件(身: list) -> list:
    出 = []
    for s in 身:
        s = re.sub('^(?:While|As|When) [^,\\d]*ing [^,\\d]+, ', '', s)
        片 = re.split(',? and (?:then )?', s.rstrip('.'))
        if len(片) == 2 and all((len(re.findall('\\d+(?:\\.\\d+)?', x)) >= 1 for x in 片)) and (m := re.match('(?:The [a-z]+|[A-Z][a-z]+)', 片[0])):
            後 = 片[1] if re.match(f'(?:he|she|it|they|the|{re.escape(m[0])})\\b', 片[1], re.I) or not 詞形.查動詞(片[1].split()[0]) else f'{m[0]} {片[1]}'
            if re.match('\\$?\\d', 後) and (k := re.match('(.*?)\\$?\\d', 片[0])):
                後 = f'{k[1]}{後}'
            出 += [片[0] + '.', 後[:1].upper() + 後[1:] + '.']
        else:
            出.append(s)
    return 出

class _別的事(Exception):
    pass

def 少了什麼(題: str) -> str:
    try:
        _換(題)
    except _別的事 as e:
        return str(e)
    return ''

def 照題(題: str) -> str:
    if re.search('\\b(?:seconds|minutes|hours|days|weeks|months) of (?:the )?(?:work|practice|study)\\b[^.?]*[.?]$', 題):
        return 題
    try:
        return _換(題)
    except _別的事:
        return 題

def _換(題: str) -> str:
    if not re.search('(?i)\\b(?:each|every|per|whenever|at a time)\\b', 題) or not re.search('\\d', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if any((re.search('(?i)\\b(?:some|several|a few|many) (?:[a-z]+ )?[a-z]+s\\b', s) for s in 身)):
        return 題
    if __import__('概念.行成事實_流進流出', fromlist=['x']).還有一條沒說多快([*身, 問]):
        return 題
    import 分開說
    if __import__('概念.收費', fromlist=['費沒說多少']).費沒說多少(題):
        return 題
    if any((分開說.每管好幾樣(s) for s in 身)):
        return 題
    問數 = ''
    if (m := (re.match('(?i)(?:after|by the end of|in|during|over|within|at the end of) (?P<段>(?:those |these |the )?\\d+ [A-Za-z]+(?: [^,\\d]*)?), (?P<問>how .+\\?)$', 問) or re.match('(?P<問>How .+?) (?:after|by the end of|in|during|over|for|at the end of) (?P<段>\\d+ [A-Za-z]+(?: [^,\\d?]*)?)\\?$', 問))):
        問數, 問 = (m['段'], m['問'][:1].upper() + m['問'][1:].rstrip('?') + '?')
    import 句子成分
    if re.search('\\bweigh|\\bweight', 問) and (not re.search('\\bweigh', ' '.join(身))) or len({w for w in re.findall('(?<![a-z] of )\\b[A-Z][a-z]+\\b', ' '.join([*身, 問])) if 句子成分.是人名(w)}) > 1:
        return 題
    if not 1 <= len(身) <= 4 or not re.match('How (?:many|much)\\b', 問):
        return 題
    件們 = _件(身)
    率們 = [(i, r) for i, s in enumerate(件們) if re.search('(?i)\\b(?:each|every|per|whenever|when|at a time)\\b', s) and (r := _率(s))]
    if len(率們) != sum((bool(re.search('(?i)\\b(?:each|every|per|whenever|at a time)\\b', s)) for s in 件們)):
        return 題
    if re.search('(?i)\\b(?:and back|round trips?|both ways)\\b', 題) or re.search(f"(?i)\\b(?:{_每}|\\d+) (?!(?:other|more|days?|hours?|weeks?|minutes?|months?|years?)\\b)[a-z]+ (?:{'|'.join(_時單)})s?\\b", 題):
        return 題
    問物 = _字根(re.sub('\\bmoney\\b', 'dollar', 問))
    from 概念.認角色 import 問的樣沒說過
    from 事實_率 import 哪天的字
    天 = lambda 文: 哪天的字() & {*re.findall('[a-z]+', 文.lower())}
    if 天(問) and 天(' '.join(身)) - 天(問):
        return 題
    if 問的樣沒說過(身, 問):
        return 題
    if len(率們) == 2:
        對 = [x for x in 率們 if x[1]['物'] in 問物]
        其他 = [s for i, s in enumerate(件們) if i not in {j for j, _ in 率們}]
        特 = [_字根(r['句']) for _, r in 率們]
        if len(對) != 1 or not any((_字根(s) & 特[率們.index(對[0])] - 特[1 - 率們.index(對[0])] for s in 其他)):
            return 題
        件們 = [s for i, s in enumerate(件們) if i == 對[0][0] or i not in {j for j, _ in 率們}]
        率們 = [(件們.index(件們[[k for k, s in enumerate(件們) if _率(s) and _率(s)['物'] == 對[0][1]['物']][0]]), 對[0][1])]
    if len(率們) != 1 or _還有別的.search(題) or (not _是一次(率們[0][1])):
        return 題
    if len(re.findall('(?i)\\b(?:each|every|per)\\b', 件們[率們[0][0]])) > 1 or re.search('(?i)\\b(?:in|for|during|over) (?:an?|one|the|the whole|the entire) (?:day|week|month|year|hour)\\b', 問):
        return 題
    i, 率 = 率們[0]
    同動 = lambda w: (詞形.動詞原形(w) or w) == (詞形.動詞原形(率['動']) or 率['動'])
    from 基本.查 import 用處的字
    if any(((詞形.動詞原形(w) or w) in {*用處的字('做完')} - {'do'} and (not 同動(w)) for w in re.findall('[a-z]+', 問))):
        return 題
    物, 次, 隔 = (率['物'], 率['次'], 率['隔'])
    if (m := re.search('(?i)\\b(?:each|every|per)\\b(?P<後>[^?]*)', 問)):
        問動 = re.search('\\b(?:does|do|did) (?:the |his |her )?[A-Za-z]+ (?P<動>[a-z]+)', 問)
        一次 = not 隔 and _字根(m['後']) & 次 - {'time'} and 問動 and 同動(問動['動']) and (物 in 問物) and (not re.search('\\b(?:average|more|left)\\b', 題))
        return f"Tom gets {率['幾']} cards. How many cards does Tom get in all?" if 一次 else 題
    if (問動 := re.search('\\b(?:does|do|did|will|can|could) (?:the |his |her )?[A-Za-z]+(?: [a-z]+)?? (?P<動>[a-z]+)(?: [^?]*)?\\?$', 問)) and 問動['動'] not in ('need', 'have', 'get', 'want') and (not re.match('How (?:many|much) more\\b', 問)) and 詞形.查動詞(問動['動']) and (not 同動(問動['動'])) and ('失' in (向們 := {_失(問動['動']), _失(率['動'])})) and (len(向們) == 2):
        raise _別的事(f"題目說的是 {率['動']} 了幾個，問的是 {問動['動']} 幾個，沒說")
    本, 數, 總 = ('', _做幾次(問數, 次, 隔) if 問數 else '', '')
    if 問數 and (not 數):
        return 題
    問次 = (q := re.match('How many (?P<次>[a-z]+)\\b', 問)) and _字根(q['次']) & 次 and (物 not in _字根(q['次']))
    from 基本.查 import 字式
    if any((_字根(w) & 次 for w in re.findall(f"(?i)\\b{字式('每一個')} (?P<個>[a-z]+)", 問))):
        return 題
    for j, s in enumerate(件們):
        if j == i:
            continue
        if not re.search('\\d', s):
            return 題
        if not 數 and (x := _做幾次(s, 次, 隔)):
            if _沒有這幾次(s, 率):
                return 題
            if not 隔 and 次 & {*_時單, 'night', 'morning', 'evening', 'afternoon', 'weekend', 'weekday'} and (not _是那件事(s, 率)):
                raise _別的事(f"{s} 說的是另一件事做了幾次，不是 {率['句']}")
            數 = x
        elif not 本 and (not re.search('\\b(?:extra|more|other|another|additional)\\b', s)) and (j < i or re.search('\\bhad\\b', s)) and (x := _本來(s, 物)):
            本 = x
        elif 問次 and (not 總) and (多 := _多少(s, (re.findall(_數.format('_'), s) or [''])[0])) and (多['物'] == 物) and 同動(多['動']) and (len(re.findall('\\d+', s)) == 1):
            總 = 多['幾']
        else:
            return 題
    if 問次 and (not 總) and (m := re.search(f" to (?P<動>[a-z]+)(?: all)? {_數.format('幾')} (?P<物>[a-z ]+?)\\?$", 問)) and (_幹(m['物'].split()[-1]) == 物):
        總 = m['幾']
    elif re.search('\\d', 問):
        return 題
    if 隔 and (問次 or not 數):
        return 題
    每 = f'every {隔} minutes' if 隔 else 'each day'
    if 問次:
        from 文法部件 import 型別
        if '容器' in 型別(詞形.單(q['次']) or q['次']):
            return 題
        return f"Tom gets {率['幾']} cards each day. How many days does Tom need to get {總} cards?" if 總 and (not 數) and (not 本) else 題
    if not 數 or (物 not in 問物 and (not (物 == 'dollar' and re.match('How much (?:has|have|did|does|do|will)\\b', 問)))):
        return 題
    久 = f" for {數} {('minutes' if 隔 else 'day' if 數 == '1' else 'days')}"
    剩 = bool(re.search('\\b(?:left|remains?|remaining)\\b', 問))
    做了 = re.search('\\bhave (?P<動>[a-z]+)\\b', 問)
    現 = not (做了 and 同動(做了['動'])) and (bool(re.search('\\bstill (?:in|on|at|there)\\b', 問)) or bool(re.search('\\b(?:does|do|did|will) [a-z ]*have\\b|\\b(?:is|are|was|were) (?:there|in|on|now)\\b|\\bin (?:the|his|her) [a-z]+ now\\b', 問, re.I)))
    from 基本.查 import 字的用處
    if 現 and ('灌進去' in 字的用處(詞形.動詞原形(率['動']) or 率['動']) or (re.search('\\b(?:in|on|inside) (?:the|his|her|its|their) [a-z]+', 問) and (not re.search(f"\\b{re.escape(str(率['幾']))} (?:[a-z]+ )*{re.escape(率['動'])}\\b", 率['句'])) and (not re.search('\\d (?:[a-z]+ )?in(?= (?:every|each)\\b|[.,]|$)', 率['句'])))):
        return 題
    if 剩 or 現:
        進 = re.search('\\b(?:is|are) (?:there )?in (?:the|his|her) (?P<器>[a-z]+)', 問) and re.search('\\d+(?:\\.\\d+)?(?: [a-z]+)? in(?:to)?\\b', 率['句'])
        向 = '得' if 進 else '失' if 剩 and _失(率['動']) != '得' else '得' if not 剩 and (_失(率['動']) == '得' or (re.search(' (?:in|into)\\b', 率['句']) and _失(率['動']) != '失')) else _失(率['動'])
        if 剩 and (not 本) or (剩 and 向 == '得') or 向 not in ('得', '失') or (向 == '失' and (not 本)):
            return 題
        頭 = f'Tom has {本} cards. ' if 本 else ''
        return f"{頭}Tom {('gets' if 向 == '得' else 'uses')} {率['幾']} cards {每}{久}. How many cards does Tom {('have left' if 剩 else 'have now' if 本 else 'get in all')}?"
    if re.search('(?i)^how (?:many|much) more\\b', 問):
        return 題
    return f"Tom gets {率['幾']} cards {每}{久}. How many cards does Tom get in all?"
