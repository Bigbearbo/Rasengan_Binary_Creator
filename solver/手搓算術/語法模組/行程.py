# -*- coding: utf-8 -*-
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = None

def _載():
    global _表
    if _表 is None:
        _表 = json.loads((Path(__file__).parent / '英文階梯' / '概念表_分' / '行程.json').read_text(encoding='utf-8'))
    return _表
_長 = '(?:miles?|kilometers?|kilometres?|km|meters?|metres?|m|feet|foot|ft|yards?|centimeters?|cm|inches|inch|blocks?|laps?|mi)'
_時 = '(?:hours?|hrs?|h|minutes?|mins?|min|seconds?|secs?|s|days?)'
_數 = '(?:\\d[\\d,]*(?:\\.\\d+)?(?: \\d+/\\d+|/\\d+)?)'
_速式 = re.compile(f'(?P<n>{_數})[ -]?(?P<u>{_長}) ?(?:/|per|an?|each|every) ?(?P<t>{_時})\\b', re.I)
_段時 = re.compile(f'(?:(?P<n1>{_數})[ -]hours? (?:and )?(?P<n2>{_數})[ -]min(?:ute)?s?|(?P<h>(?:half an?|an?|one|the next|the first|the last|a quarter of an|three quarters of an) (?:hour|minute|day)(?: and a half)?)|(?P<n3>{_數}) and (?:a half|1/2) (?P<u3>{_時})|(?P<n>{_數})(?: more| additional| full| whole| straight)?[ -]?(?P<u>{_時}))\\b', re.I)
_距式 = re.compile(f'(?P<n>{_數})(?: more| additional| full)?[ -]?(?P<u>{_長})\\b', re.I)

def _值(s):
    s = s.replace(',', '')
    整, _, 分 = s.partition(' ')
    return F(整) + (F(分) if 分 else 0)

def _倍(甲, 乙):
    import 單位換算
    正 = {'km': 'kilometer', 'm': 'meter', 'ft': 'foot', 'feet': 'foot', 'mi': 'mile', 'h': 'hour', 'hr': 'hour', 'hrs': 'hour', 'min': 'minute', 'mins': 'minute', 's': 'second', 'sec': 'second', 'secs': 'second', 'cm': 'centimeter', 'inches': 'inch', 'kilometre': 'kilometer', 'metre': 'meter'}

    def 單(u):
        u = u.lower()
        u = 正.get(u, u)
        u = u if u in ('foot', 'inch') else u.rstrip('s')
        return 正.get(u, u)
    甲, 乙 = (單(甲), 單(乙))
    if 甲 == 乙:
        return F(1)
    if 甲 in ('block', 'lap') or 乙 in ('block', 'lap'):
        return None
    k = 單位換算.倍(甲, 乙)
    return None if k is None else F(k)

def _時長(m):
    if m['n1']:
        return (_值(m['n1']) + _值(m['n2']) / 60, 'hour')
    if m['n3']:
        return (_值(m['n3']) + F(1, 2), m['u3'])
    if m['h']:
        h = m['h'].lower()
        基 = F(1, 2) if h.startswith('half') else F(1, 4) if h.startswith('a quarter') else F(3, 4) if h.startswith('three') else F(1)
        return (基 + (F(1, 2) if h.endswith('a half') else 0), re.search('hour|minute|day', h)[0])
    return (_值(m['n']), m['u'])

def _件們(句: str) -> list:
    句 = re.sub('^(?:Then|Next|Later|After that|Finally|Afterwards?|First),? ', '', 句.strip().rstrip('.?! '))
    動 = '|'.join(sorted({x for w in _載()['走'] + _載()['停'] + ['take', 'spend', 'finish', 'slow', 'speed', 'return', 'do', 'come'] for x in _形(w)}, key=len, reverse=True))
    接 = f'(?=(?:then |finally |later |lastly )*(?:(?:at |for |covers? |another )*(?:a |an )?(?:{_數}|half|another)|(?:{動})\\b))'
    return [x for x in re.split(f',? (?:and then|then|and finally|and|but|before|after which|finally)(?: (?:in|on|during|for) the (?:morning|afternoon|evening|night|way|next [a-z]+|second [a-z]+|last [a-z]+))?,?(?: (?:he|she|it|they|the [a-z]+))?,? {接}|, {接}', 句) if x]
_形快 = {}

def _形(w):
    if w not in _形快:
        import 詞形
        _形快[w] = {w} | {x for x in 詞形.動詞變化(w).values() if x}
    return _形快[w]

def _有動(段, 類):
    字 = set(re.findall('[a-z]+', 段.lower()))
    return any((字 & _形(w) for w in _載()[類]))

def _有詞(段, 詞們):
    字 = set(re.findall('[a-z]+', 段.lower()))
    return any((字 & _形(w) for w in 詞們))

def _吃(段: str):
    出 = {}
    for 名, 式 in (('速', _速式), ('時', _段時), ('距', _距式)):
        ms = list(式.finditer(段))
        if len(ms) > 1:
            return None
        if ms:
            m = ms[0]
            出[名] = (_值(m['n']), m['u'], m['t']) if 名 == '速' else _時長(m) if 名 == '時' else (_值(m['n']), m['u'])
            段 = 段[:m.start()] + '⟨' + 名 + '⟩' + 段[m.end():]
    return (出, 段)

def 讀(讀者, q: str) -> str | None:
    import 單位換算
    import 題文正規
    表 = _載()
    文 = re.sub('\\s+', ' ', 單位換算.速率全名(q)).strip()
    文 = re.sub('(?i)\\bmph\\b', 'miles per hour', re.sub('(?i)\\b(?:km/hr?|kph|kmh)\\b', 'kilometers per hour', 文))
    if re.search(f"(?i)\\b{'(?:' + '|'.join(表['繞圈']) + ')'}\\b", 文) and re.search(f'(?i)\\b(?:sides?|long|wide|length|width|perimeter|circumference|radius|diameter)\\b', 文):
        return '不歸'
    文 = re.sub(f'(?i)\\b({_數}|one|an?) hours?,? (?:and )?({_數})[ -]min(?:ute)?s?\\b', lambda k: f"{(1 if k[1].lower() in ('one', 'a', 'an') else _值(k[1])) * 60 + _值(k[2])} minutes", 文)
    if not _速式.search(文) and (not re.search(f'(?i)\\b(?:speed|fast|pace)\\b|\\bhow many {_長} [^?.]*\\b(?:per|an?|each|every) {_時}\\b', 文)):
        return '不歸'
    文 = re.sub('(?:(?<=^)|(?<=[.?!] ))(?:After|Having) (?P<a>[a-z]+(?:ing|n|ed)? [^,.]*\\d[^,.]*), (?P<s>(?:(?:The|the|A|a|An|an|His|Her|his|her) )?[A-Za-z]+) (?=[a-z]+)', lambda k: f"{k['s'][0].upper() + k['s'][1:]} {k['a']}. {k['s'][0].upper() + k['s'][1:]} ", 文)
    文 = re.sub('(?i)\\ba half[ -]hour\\b', 'half an hour', 文)
    停名 = '|'.join(表['停'])
    文 = re.sub(f"(?i),? with (?:an? )?(?P<t>{_段時.pattern[:-2].replace('(?P<', '(?P<停')})[ -](?:long )?(?:{停名})(?: in between| between (?:them|the two)| in the middle| along the way)?", lambda k: f", rests for {k['t']}", 文)
    文 = re.sub('(?i)(?:(?<=^)|(?<=[.?!] ))(?P<算>(?:not )?(?:counting|including)|excluding|without) (?P<停>[^,.?]+), (?P<問>(?:how|what)\\b[^?]*)\\?', lambda k: f"{k['問'][0].upper() + k['問'][1:]}, {k['算'].lower()} {k['停']}?", 文)
    文 = re.sub('(?i)[;,] (?:so |and |then )?(?=(?:how (?:many|far|long|fast|much)|what (?:is|was)|at what|calculate|find)\\b)', '. ', 文)
    句們 = [s for s in 題文正規.切句(文) if s]
    問 = 句們[-1]
    身們 = 句們[:-1]
    if (m := re.match('(?i)^(?P<問>(?:how|what|find|calculate)\\b[^?]*?),? if (?P<身>[^?]+)\\?$', 問)):
        身們, 問 = (身們 + [m['身']], m['問'] + '?')
    elif (m := re.match('(?i)^if (?P<身>[^?]+), (?P<問>(?:how|what)\\b[^?]*\\?)$', 問)):
        身們, 問 = (身們 + [m['身']], m['問'])
    if not 身們 and (not re.search(f'(?i)^how (?:long|many {_時}|much time)\\b.* at \\d', 問)):
        return '不歸'
    if (m := re.match(f"(?i)^(?P<前>how (?:long|many {_時}|much time)\\b[^?]*?) at (?P<速>{_速式.pattern.replace('(?P<', '(?P<問')})(?P<單>, in {_時})?\\?$", 問)) and (not 身們):
        身們, 問 = (['At ' + m['速']], m['前'] + (m['單'] or '') + '?')
    段們, 停們, 常速, 誰們, 停不明 = ([], [], None, [], False)
    句號, 件文, 限速 = ([], [], False)
    全程 = False
    for s in 身們:
        for 件 in _件們(s):
            r = _吃(件)
            if r is None:
                return '不歸'
            量, 剩 = r
            剩 = re.sub('\\$?\\d[\\d,.]*[ -](?!(?:times|percent|of|more|and|or|trips?|rides?|runs?|rounds?|stops?|legs?|sessions?|walks?|others?|equal|identical|different)\\b)(?=[a-z])', '⟨他⟩', 剩)
            if not 量:
                if re.search('\\d', 剩) and (_有動(剩, '走') or _有動(剩, '停')):
                    return '不歸'
                if re.search('(?i)\\b(?:twice|half|double|same|back|returns?|round trip|another (?:cyclist|car|runner|train)|halfway|drift\\w*|reverse\\w*|opposite|toward|less|more|far|farther|quarter|thirds?|fourths?|fifths?|detour|traffic|speeds? up|slows?|faster|slower)\\b', 剩):
                    return '不歸'
                if _有動(剩, '停') and (not re.search('(?i)\\b(?:not|never|without|no)\\b', 剩)):
                    停不明 = True
                continue
            if re.search('\\d', 剩) or re.search('(?i)\\b(?:each|every|twice|half|times|per|if|would|could|limit|usually|instead|both|remaining|rest of|the other)\\b', 剩) or (len(量) < 2 and re.search('(?i)\\b(?:returns?|back|same)\\b', 剩)):
                return '不歸'
            走, 停 = (_有動(剩, '走'), _有動(剩, '停'))
            if len(量) >= 2 and re.search(f'(?i)\\bwith (?:an?|some|one|two|several|\\d+) (?:[a-z]+ )?(?:{停名})s?\\b', 剩):
                停不明 = True
            if re.search('(?i)\\bincluding\\b|\\bstops?\\b.*⟨時⟩.*⟨', 剩):
                return '不歸'
            誰 = re.match("^(?:(?:On|In|At|During|After|Before|Without|For) [^,]*, )?((?:(?:The|A|An|His|Her|My) )?[A-Za-z][A-Za-z']*(?: [a-z]+)??) (?=[a-z⟨])", 剩)
            if 誰 and (名 := 誰[1]).split()[-1].lower() not in {x for w in 表['走'] + 表['停'] + ['finish', 'slow', 'speed', 'start', 'begin', 'end', 'come', 'do'] for x in _形(w)} | {'for', 'at', 'another', 'it', 'he', 'she', 'they', 'his', 'her', 'a', 'the', 'in', 'without', 'over', 'taking', 'take', 'takes', 'took'}:
                誰們.append(名)
            if 停 and '時' in 量 and (len(量) == 1):
                停們.append(量['時'])
            elif len(量) == 1 and '速' in 量:
                if 常速 and 常速 != 量['速']:
                    return '不歸'
                常速 = 量['速']
                if (限 := re.search('⟨速⟩.*?\\b(?:on|in|through|during|along|over|up|down|when|while|if|until|with) (.+)$', 剩)) and 限[1].lower() not in 問.lower():
                    限速 = True
            elif len(量) >= 2 or 走 or re.search('(?i)\\b(?:takes?|took|spends?|spent|away|long|trip|distance|apart|from)\\b', 剩):
                段們.append(量)
                句號.append(s)
                件文.append(剩)
                全程 = 全程 or bool(re.search('(?i)\\b(?:trip|journey|total|altogether|entire|whole|overall|in all)\\b', re.sub('^(?:On|During|In|For) [^,⟨]*, ', '', 剩)))
            else:
                return '不歸'
    if len(段們) >= 2 and len(段們) % 2 == 0 and (len(set(句號)) == 1) and (not 常速) and all((set(段們[i]) == {'時'} and set(段們[i + 1]) == {'距'} and _有詞(件文[i + 1], 表['走了多遠']) for i in range(0, len(段們), 2))):
        段們 = [{**段們[i], **段們[i + 1]} for i in range(0, len(段們), 2)]
    問帶 = None
    if 常速 and (not 段們) and (not 停們) and (not 停不明) and (not 限速) and (not re.search(f'(?i){_數}[ -]hours?,? (?:and )?{_數}[ -]min[^.?]*\\?', q)) and (r := _吃(問)) and (len(r[0]) == 1) and ('速' not in r[0]) and (not re.search('\\d|(?i:\\b(?:more|longer|than|each|every|left|already|half|twice)\\b)', r[1])):
        問帶 = next(((k, v[1]) for k, v in r[0].items()))
        段們, 問 = ([r[0]], re.sub(' (?:in|for|within|over) ⟨時⟩|⟨[^⟩]⟩|,? at (?:that|this|the same|the|its|a|such a) (?:[a-z]+ )?(?:speed|rate|pace)', '', r[1]))
    if len(段們) == 2 and all((len(x) == 1 for x in 段們)) and (not 常速) and (set(段們[0]) != set(段們[1])):
        法 = [{w for w in 表['走'] if w not in 表['走了多遠'] and _有詞(x, [w])} for x in 件文]
        if all(法) and (not 法[0] & 法[1]):
            return '不歸'
        段們 = [{**段們[0], **段們[1]}]
    if 全程 and len(段們) > 1:
        return '不歸'
    用常 = False
    for x in 段們:
        if len(x) == 1 and '速' not in x and 常速:
            x['速'], 用常 = (常速, True)
    if 常速 and (not 用常) or not 段們 or any((len(x) == 3 for x in 段們)):
        return '不歸'
    import 詞形
    頭們 = {n.split()[-1].lower() for n in 誰們}
    人 = {h for h in 頭們 if h[:1]} - {'trip', 'journey', 'ride', 'route', 'trail', 'distance', 'way', 'home', 'flight'}
    if len(人) > 1:
        return '不歸'
    低 = re.sub('\\blast(?=[,?]| in\\b)', 'take', re.sub(' (?:in|during|over|for) (?:those|these) \\d+ [a-z]+', '', 問.lower()))
    只 = [w for w in 表['只問一段'] if re.search(f'\\b{w}\\b', re.sub('\\b(?:in|from) (?:start|the start|when)\\b.*|\\b(?:per|an?|each|every) (?:second|minute|hour)\\b', '', 低))]
    含 = any((w in 低 for w in 表['含停'])) and (not any((w in 低 for w in 表['不含停'])))
    不含 = any((w in 低 for w in 表['不含停']))
    if 只 or re.search('\\d|\\bsame\\b|\\bhalf\\b', 低):
        return '不歸'
    if re.search(f'\\b(?:speed|fast|pace|rate)\\b|\\bhow many {_長} (?:per|an?|each|every) {_時}\\b|\\bhow many {_長} [^?]*\\b(?:per|each|every) {_時}\\b', 低):
        問量 = '速'
    elif (mt := re.search('\\bhow many (hours?|minutes?|seconds?|days?)\\b', 低)) or re.search('\\bhow (?:long|much time)\\b|\\btime\\b', 低):
        問量 = '時'
    elif re.search(f'\\bhow (?:far|many {_長})\\b|\\bdistance\\b', 低):
        問量 = '距'
    else:
        return '不歸'
    if any((len(x) < 2 and 問量 not in {'距': '距', '時': '時'}.get(next(iter(x)), '') for x in 段們)) or (len(段們) == 1 and len(段們[0]) < 2):
        return '不歸'
    if 停不明 and 問量 != '距':
        return '不歸'
    if 停們 and 問量 != '距' and (not 含) and (not 不含):
        return '不歸'
    長單 = next((x[k][1] for x in 段們 for k in ('距', '速') if k in x), None)
    時單 = next((x['速'][2] if '速' in x else x['時'][1] for x in 段們 if '速' in x or '時' in x), 'hour')
    if 長單 is None:
        return '不歸'
    if (m := re.search(f'\\b({_長}) (?:per|an?|/) ?({_時})\\b', 低)) and 問量 == '速':
        長單, 時單 = (m[1], m[2])
    elif 問量 == '距' and (m := re.search(f'\\b(?:how many|in) ({_長})\\b', 低)):
        長單 = m[1]
    elif 問量 == '時' and (m := re.search(f'\\b(?:how many|in) ({_時})\\b', 低)):
        時單 = m[1]
    elif 問量 == '時' and len({x['速'][2] for x in 段們 if '速' in x}) > 1:
        return '不歸'
    if 問帶:
        時單, 長單 = (問帶[1], 長單) if 問帶[0] == '時' else (時單, 問帶[1])
    簿 = 讀者.簿

    def 新(頭, v=None):
        n = 簿.新量名(頭)
        簿.量名[n] = v
        return n
    物 = 簿.物號(re.sub('s$', '', {'km': 'kilometer', 'm': 'meter', 'feet': 'foot'}.get(長單.lower(), 長單.lower())))
    簿.物註[物] = '可分'
    距們, 時們 = ([], [])
    for x in 段們:
        v = {'距': None, '時': None, '速': None}
        if '距' in x:
            k = _倍(x['距'][1], 長單)
            v['距'] = None if k is None else x['距'][0] * k
        if '時' in x:
            k = _倍(x['時'][1], 時單)
            v['時'] = None if k is None else x['時'][0] * k
        if '速' in x:
            a, b = (_倍(x['速'][1], 長單), _倍(x['速'][2], 時單))
            v['速'] = None if a is None or b is None else x['速'][0] * a / b
        if any((v[k] is None for k in x)):
            return '不歸'
        if len(x) == 1:
            (距們 if '距' in x else 時們).append(新(next(iter(x)), v[next(iter(x))]))
            continue
        d, t, s = (新('距', v['距']), 新('時', v['時']), 新('速', v['速']))
        簿.事實.append(('比較', f'W行程{len(距們) + 1}', 0, d, t, 物, '倍', s))
        距們.append(d)
        時們.append(t)
    停量 = []
    if 含 and 問量 != '距':
        for n, u in 停們:
            k = _倍(u, 時單)
            if k is None:
                return '不歸'
            停量.append(新('停', n * k))

    def 合(頭, 們):
        if len(們) == 1:
            return 們[0]
        n = 新(頭)
        簿.事實.append(('加總', f'W行程{頭}', 0, n, 們))
        return n
    if 問量 == '距':
        簿.問 = 合('總距', 距們)
    elif 問量 == '時':
        簿.問 = 合('總時', 時們 + 停量)
    else:
        均 = 新('均速')
        簿.事實.append(('比較', 'W行程均速', 0, 合('總距', 距們), 合('總時', 時們 + 停量), 物, '倍', 均))
        簿.問 = 均
    return None
自測例 = [('In the morning, Sophie walked for 2 hours at 3 miles per hour, and in the afternoon she rode her bike for 1.5 hours at 10 miles per hour. How many miles did Sophie travel in total?', '21'), ('On a Saturday trip, Claire walked for 1 hour at 3 miles per hour, biked for 2 hours at 11 miles per hour, and rode a ferry for 0.5 hours at 20 miles per hour. How many miles did Claire travel in total?', '35'), ('Sofia took a 5-hour road trip of 260 miles. She drove 2 hours at 50 miles per hour and 2 hours at 60 miles per hour. How fast did she drive during the final hour?', None), ('A cyclist travels 84 km at 32 km/h. How many hours does the journey take?', '21/8'), ('Ivo walks 12 km at 4 km/h, rests for 1 hour, and then walks 10 km at 5 km/h. How many hours pass from when he starts to when he finishes?', '6'), ('A bus travels 80 km in 2 hours and then covers 100 km in 1 hour. What is its average speed for the whole trip in km/h?', '60'), ('A car completes a 105-mile journey in 1 hour and 45 minutes. What is its speed in mph?', '60'), ('Nerissa cycles 42 kilometers. She then cycles at 11 kilometers per hour for 2 hours. How many kilometers does she cycle altogether?', '64'), ('Carrying a 5-kg backpack with 4 apples inside, Hannah walks 9 km in 1.5 hours; what is her walking speed in km/h?', '6'), ('Ivo walks 12 km at 4 km/h, rests for 1 hour, and then walks 10 km at 5 km/h. How many hours does the trip take?', None), ('Eleni walks 20 kilometers in 5 hours. How many kilometers does she walk in 2 hours at the same speed?', None), ('Ann walks 4 miles per hour for 3 hours. Ben walks 5 miles per hour for 2 hours. How many miles do they walk altogether?', None), ('A bus drives at 50 mph on a trip that takes 4 hours in total, including one rest stop. How far does the bus travel?', None), ('Tom runs at 6 mph. How many miles does Tom run?', None), ('Tom runs once around a square park with sides of 18 meters at 3 meters per second. How many seconds does it take?', None), ('At 32 km/h, how many hours would 96 km take a cyclist?', '3'), ('The bus averages 40 km/h. How far does it get in 90 minutes, in kilometers?', '60'), ('After walking 12 km at 4 km/h, Ivo sits down for 1 hour and then does another 10 km at 5 km/h. How many hours go by in all, rest included?', '6'), ('Kai cycles 12 km at 6 km/h and 10 km at 5 km/h, with a 1-hour break in between. Counting the break, how many hours does he need?', '5'), ('Kai cycles 12 km at 6 km/h and 10 km at 5 km/h, with a break in between. Counting the break, how many hours does he need?', None), ('A bus drove for 2 hours and went 80 km, then drove for 1 hour and went 100 km. Find its average speed in km/h.', '60'), ('A ferry travels at a steady speed of 21 kilometers per hour. How many kilometers does it travel in 4 hours at that speed?', '84'), ('Nora travels at 30 miles per hour on the paved leg. How many hours does Nora take to go 120 miles on the gravel leg?', None), ('Ana walked for 2 hours and biked 30 km. What was her average speed in km/h?', None)]
if __name__ == '__main__':
    import 指揮前置
    import 每句出事實
    壞 = []
    for q, 答 in 自測例:
        因 = 讀(每句出事實._讀者(), q)
        得 = str(指揮前置.事實表答(q).get('答')) if 因 is None else None
        if 得 != 答:
            壞.append((q, 因, 得, 答))
    print(f'行程 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
