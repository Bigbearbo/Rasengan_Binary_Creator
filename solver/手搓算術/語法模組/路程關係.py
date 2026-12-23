# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
import 行程
_表 = json.loads(Path(__file__).with_name('路程關係.json').read_text(encoding='utf-8'))
_速對 = re.compile(f'(?i)\\b({行程._數}) and ({行程._數} {行程._長} per {行程._時})\\b')
_鐘 = '(\\d{1,2})(?::(\\d\\d))? ?([ap])\\.?m\\b\\.?'

def _有(文, 類):
    return any((re.search(f'(?i)\\b{re.escape(x)}\\b', 文) for x in _表[類]))

def _同起點(身):
    return _有(身, '同起點') or bool(re.search('(?i)\\b(?:from|leaves?|left|at|in) the same (?!direction|way|road|path|trail|route|speed|time|straight|day)[a-z]+', 身))

def _找(文):
    出 = {'速': [], '時': [], '距': []}
    for 名, 式 in (('速', 行程._速式), ('時', 行程._段時), ('距', 行程._距式)):
        for m in 式.finditer(文):
            出[名].append((行程._值(m['n']), m['u'], m['t']) if 名 == '速' else 行程._時長(m) if 名 == '時' else (行程._值(m['n']), m['u']))
        文 = 式.sub(f'⟨{名}⟩', 文)
    return (出, 文)

class _寫:

    def __init__(self, 讀者, 長單, 時單):
        self.簿, self.長單, self.時單, self.號 = (讀者.簿, 長單, 時單, 0)
        單 = 長單.lower()
        self.物 = self.簿.物號(re.sub('s$', '', {'km': 'kilometer', 'm': 'meter', 'feet': 'foot'}.get(單, 單)))
        self.簿.物註[self.物] = '可分'

    def 新(self, 頭, v=None):
        n = self.簿.新量名(頭)
        self.簿.量名[n] = v
        return n

    def 量(self, 名, x):
        if x is None:
            return self.新(名)
        if 名 == '速':
            a, b = (行程._倍(x[1], self.長單), 行程._倍(x[2], self.時單))
            k = None if a is None or b is None else a / b
        else:
            k = 行程._倍(x[1], self.長單 if 名 == '距' else self.時單)
        if k is None:
            raise ValueError('單位換不過來')
        return self.新(名, x[0] * k)

    def _行(self, *事):
        self.號 += 1
        self.簿.事實.append((事[0], f'W路程{self.號}', 0, *事[1:]))

    def 段(self, 距, 時, 速):
        self._行('比較', 距, 時, self.物, '倍', 速)

    def 加(self, 總, 們):
        self._行('加總', 總, 們)

def _問量(問):
    低 = 問.lower()
    if re.search('\\b(?:speed|fast|pace)\\b', 低):
        return '速'
    if re.search('\\bhow (?:long|much time|many (?:hours?|minutes?|seconds?))\\b|\\btime\\b', 低):
        return '時'
    if re.search(f'\\bhow (?:far|many {行程._長})\\b|\\b(?:distance|apart|separation|farther|further)\\b', 低):
        return '距'
    return None

def _單們(問, 找們, 問量):
    長 = next((x[1] for f in 找們 for k in ('距', '速') for x in f[k]), None)
    時 = next((x[2] for f in 找們 for x in f['速']), None) or next((x[1] for f in 找們 for x in f['時']), None)
    if (m := re.search(f'(?i)\\b({行程._長}) per ({行程._時})\\b', 問)):
        return (m[1], m[2])
    if 問量 == '距' and (m := re.search(f'(?i)\\b(?:many|in) ({行程._長})\\b', 問)):
        長 = m[1]
    if 問量 == '時' and (m := re.search(f'(?i)\\b(?:many|in) ({行程._時})\\b', 問)):
        時 = m[1]
    return (長, 時)

def _乾淨(剩):
    return not re.search('\\d', 剩)

def _來回(讀者, 身, 問):
    m = re.search('(?i)[,.]? (?:(?:and|then|and then|later|it|he|she|they|the [a-z]+)\\s)*(?P<動>returns?|returned|(?:[a-z]+ )?(?:back))\\b', 身)
    if not m or not _有(身[m.start():], '回來'):
        return '不歸'
    去, 回 = (身[:m.start()], 身[m.start():])
    回 = re.sub('|'.join(sorted((re.escape(x) for x in _表['一樣的路']), key=len, reverse=True)), '', 回, flags=re.I)
    (a, 剩a), (b, 剩b), (c, 剩c) = (_找(去), _找(回), _找(問))
    if any(c.values()) or not all(map(_乾淨, (剩a, 剩b, 剩c))) or b['距'] or (len(b['時']) + len(b['速']) != 1) or any((len(v) > 1 for v in a.values())) or (sum(map(len, a.values())) != 2) or re.search('(?i)\\b(?:half|twice|part|part way|halfway|stops?|rests?|breaks?|waits?|faster|slower|longer|shorter|away)\\b', 剩a + 剩b):
        return '不歸'
    量 = _問量(問)
    if not 量 or (not _有(問, '整趟') and 'average' not in 問.lower()) or re.search('(?i)\\b(?:return|back|than|more)\\b', re.sub('(?i)\\b(?:there and back|round[- ]trip)\\b', '', 問)):
        return '不歸'
    長, 時 = _單們(問, [a, b], 量)
    if not 長 or not 時:
        return '不歸'
    寫 = _寫(讀者, 長, 時)
    路, t1, t2 = (寫.量('距', *(a['距'] or [None])), 寫.量('時', *(a['時'] or [None])), 寫.量('時', *(b['時'] or [None])))
    寫.段(路, t1, 寫.量('速', *(a['速'] or [None])))
    寫.段(路, t2, 寫.量('速', *(b['速'] or [None])))
    總路, 總時, 均 = (寫.新('總距'), 寫.新('總時'), 寫.新('均速'))
    寫.加(總路, [路, 路])
    寫.加(總時, [t1, t2])
    寫.段(總路, 總時, 均)
    寫.簿.問 = {'距': 總路, '時': 總時, '速': 均}[量]
    return None

def _兩人(讀者, 身, 問):
    全 = f'{身} {問}'
    走 = '|'.join(sorted({x for w in 行程._載()['走'] + ['start', 'leave', 'set', 'depart'] for x in 行程._形(w)}, key=len, reverse=True))
    if not re.search(f'(?i)^(?:2|two) (?:[a-z]+ )?[a-z]+s (?:both )?(?:{走})\\b', 身) and (not re.search('(?i)^an? (?:fast|faster) ([a-z]+) .* and an? (?:slow|slower) \\1\\b', 身)):
        return '不歸'
    反, 同 = (_有(身, '反方向'), _有(身, '同方向'))
    方位 = {x for x in _表['方位'] if re.search(f'(?i)\\b{x}(?:ward)?\\b', 身)}
    同 = 同 or (len(方位) == 1 and (not 反))
    if 反 == 同 or len(方位) > 1 or (not _同起點(身)) or re.search('(?i)\\btowards?\\b|\\bmeet\\b|\\blater than\\b|\\bbefore\\b|\\bafter another\\b|\\bstops?\\b|\\brests?\\b|\\bbreak\\b|\\bahead\\b|\\breturns?\\b|\\bback\\b', 身):
        return '不歸'
    f, 剩 = _找(_速對.sub(lambda m: f"{m[1]} {re.sub(f'^{行程._數} ', '', m[2])} and {m[2]}", 全))
    剩 = re.sub('(?i)^(?:2|two) |\\b(?:1|one) (?=[a-z]|⟨)|\\bfirst\\b|\\bsecond\\b', '', 剩)
    if not _乾淨(剩) or re.search('(?i)\\b(?:each|twice|half|times|average|stop|rest)\\b', 剩):
        return '不歸'
    速, 時, 距 = (f['速'], f['時'], f['距'])
    if len(時) > 1:
        return '不歸'
    量 = _問量(問)
    長, 時單 = _單們(問, [f], 量)
    if not 長:
        return '不歸'
    寫 = _寫(讀者, 長, 時單 or 'hour')
    if 量 == '速':
        if not (len(速) == 1 and len(距) == 1 and (len(時) == 1) and 反 and re.search('(?i)\\bother\\b', 問) and _有(身, '問相隔')):
            return '不歸'
        隔, 快 = (寫.量('距', 距[0]), 寫.新('速'))
        速格 = [寫.量('速', 速[0]), 快]
        寫.簿.問 = 快
    elif 量 == '時' and _有(問, '問相隔') and (len(速) == 2) and (len(距) == 1) and (not 時) and (not _找(身)[0]['距']):
        隔 = 寫.量('距', 距[0])
        速格 = [寫.量('速', x) for x in 速]
        大小 = sorted(range(2), key=lambda i: -速[i][0])
        t = 寫.簿.問 = 寫.新('時')
        路 = None
    elif 量 == '距' and (_有(問, '問相隔') or (同 and _有(問, '問多走'))):
        隔 = 寫.新('相隔')
        寫.簿.問 = 隔
        if len(距) == 2 and (not 速) and (not 時):
            路 = [寫.量('距', x) for x in 距]
            大小 = sorted(range(2), key=lambda i: -距[i][0])
        elif len(速) == 2 and len(時) == 1 and (not 距):
            速格 = [寫.量('速', x) for x in 速]
            大小 = sorted(range(2), key=lambda i: -速[i][0])
            路 = None
        else:
            return '不歸'
    else:
        return '不歸'
    if 量 == '速' or 路 is None:
        t = 寫.量('時', 時[0]) if 時 else t
        路 = [寫.新('距'), 寫.新('距')]
        for d, v in zip(路, 速格):
            寫.段(d, t, v)
    if 反:
        寫.加(隔, 路)
    else:
        寫.加(路[大小[0]], [路[大小[1]], 隔])
    return None

def _晚出發(讀者, 身, 問):
    全 = f'{身} {問}'
    f, 剩身 = _找(身)
    c, 剩問 = _找(問)
    晚 = re.search('(?i)⟨時⟩ later,? (?:an?|the) (?:other|second|[a-z]+)\\b|for ⟨時⟩ before (?:another|(?:an?|the) [a-z]+)\\b', 剩身)
    if not 晚 or not _同起點(身):
        return '不歸'
    方位 = [x.lower() for x in re.findall('(?i)\\b(east|west|north|south)(?:ward)?\\b', 身)]
    反 = _有(身, '反方向') or set(方位) in ({'east', 'west'}, {'north', 'south'})
    同 = _有(身, '同方向') or (len(方位) == 2 and len(set(方位)) == 1)
    if 反 == 同 or len(f['速']) != 2 or len(f['時']) != 1 or f['距'] or c['距'] or c['速'] or re.search('\\d', re.sub('(?i)\\b(?:1|one) (?=[a-z])', '', 剩身 + 剩問)) or re.search('(?i)\\b(?:stops?|rests?|breaks?|returns?|back|each|twice|half|ahead|towards?)\\b', 剩身):
        return '不歸'
    問追 = re.search('(?i)\\b(?:catch(?:es)?|caught|overtakes?|reach(?:es)?) (?:up (?:with|to) )?(?:the|it|him|her)\\b|\\bcatch up\\b', 問)
    問隔 = _有(問, '問相隔') and len(c['時']) == 1 and re.search('(?i)⟨時⟩ after (?:the|it|he|she) ?(?:second|other|car|train|bus|walker|cyclist|runner)?[a-z ]*(?:starts?|leaves?|departs?|sets? (?:off|out))', 剩問)
    長, 時單 = _單們(問, [f], '時' if 問追 else '距')
    if not 長 or not 時單 or bool(問追) == bool(問隔) or (問追 and (反 or c['時'] or _問量(問) != '時' or re.search('(?i)\\bafter\\b|\\bfrom when\\b|\\bsince\\b', 問) or (f['速'][1][0] <= f['速'][0][0]))):
        return '不歸'
    if 問隔 and re.search('(?i)after (?:the )?(?:first|one)\\b', 問):
        return '不歸'
    寫 = _寫(讀者, 長, 時單)
    晚走 = 寫.新('時') if 問追 else 寫.量('時', c['時'][0])
    先走 = 寫.新('時')
    寫.加(先走, [晚走, 寫.量('時', f['時'][0])])
    先路, 晚路 = (寫.新('距'), 寫.新('距'))
    v1, v2 = (寫.量('速', x) for x in f['速'])
    if 問追:
        寫.段(先路, 先走, v1)
        寫.段(先路, 晚走, v2)
        寫.簿.問 = 晚走
        return None
    寫.段(先路, 先走, v1)
    寫.段(晚路, 晚走, v2)
    隔 = 寫.新('相隔')
    if 反:
        寫.加(隔, [先路, 晚路])
    else:
        a = f['速'][0][0] * (c['時'][0][0] * (行程._倍(c['時'][0][1], f['時'][0][1]) or 0) + f['時'][0][0])
        b = f['速'][1][0] * c['時'][0][0] * (行程._倍(c['時'][0][1], f['時'][0][1]) or 0)
        大, 小 = (先路, 晚路) if a >= b else (晚路, 先路)
        寫.加(大, [小, 隔])
    寫.簿.問 = 隔
    return None

def _停含在內(讀者, 身, 問):
    動 = '|'.join(_表['在動'])
    if not _有(身, '含在內') or not _有(身, '停') or re.search('(?i)\\b(?:not|without|excluding)\\b', 身) or (not re.search(f'(?i)\\b(?:{動})(?: time)?(?=\\?|\\.|$| in {行程._時})', 問)):
        return '不歸'
    鐘 = re.findall(f'(?i)\\bfrom {_鐘} to {_鐘}', 身)
    身2 = re.sub(f'(?i)\\bfrom {_鐘} to {_鐘}', '', 身)
    停名 = '|'.join(_表['停'])
    停式 = re.compile(f'(?i)\\b(?:an? )?(?:({行程._數})[ -](minutes?|hours?)[ -](?:[a-z]+ )?(?:{停名})|(?:{停名}) of ({行程._數}) (minutes?|hours?))\\b')
    停們 = 停式.findall(身2)
    (f, 剩), (c, 剩c) = (_找(停式.sub('', 身2)), _找(問))
    if len(停們) != 1 or any(c.values()) or (not _乾淨(剩 + 剩c)) or (len(f['時']) + len(鐘) != 1) or f['速'] or (len(f['距']) > 1):
        return '不歸'
    x = [y for y in 停們[0] if y]
    停 = (行程._值(x[0]), x[1])
    量 = _問量(問)
    長, 時單 = _單們(問, [f], 量)
    if 量 == '速' and (not f['距']) or 量 not in ('速', '時'):
        return '不歸'
    寫 = _寫(讀者, 長 or 'km', 時單 or 'minute' if 量 == '時' else 'hour' if not re.search('\\bper\\b', 問) else 時單)
    全, 動 = (寫.新('全時'), 寫.新('動時'))
    if 鐘:
        分 = [行程.F((int(h) % 12 + (12 if ap.lower() == 'p' else 0)) * 60 + int(mm or 0)) for h, mm, ap in (鐘[0][:3], 鐘[0][3:])]
        if 分[1] <= 分[0]:
            return '不歸'
        起, 到 = (寫.量('時', (分[0], 'minute')), 寫.量('時', (分[1], 'minute')))
        寫.加(到, [起, 全])
    else:
        全 = 寫.量('時', f['時'][0])
    寫.加(全, [動, 寫.量('時', 停)])
    寫.簿.問 = 動
    if 量 == '速':
        均 = 寫.新('均速')
        寫.段(寫.量('距', f['距'][0]), 動, 均)
        寫.簿.問 = 均
    return None

def _剩下的時間(讀者, 身, 問):
    m = re.search('(?i)\\bfor (?:the )?(?:remaining time|rest of the (?:time|trip|journey|way)|remaining part|remainder)\\b', 身)
    if not m or _問量(問) not in ('距', '速') or re.search('(?i)\\b(?:stops?|rests?(?! of)|breaks?|remaining distance)\\b', 身):
        return '不歸'
    首 = re.search(f"(?i)\\bfor the first (?P<時>{行程._段時.pattern.replace('(?P<', '(?P<首')}|hour|minute)", 身)
    if not 首:
        return '不歸'
    前 = 行程._段時.search('the first ' + 首['時']) if re.fullmatch('(?i)hour|minute', 首['時']) else 行程._段時.search(首['時'])
    (f, 剩), (c, 剩c) = (_找(身[:首.start()] + 身[首.end():]), _找(問))
    if not f['時'] and len(c['時']) == 1:
        f['時'], c['時'] = (c['時'], [])
    if not 前 or any(c.values()) or (not _乾淨(剩 + 剩c)) or (len(f['時']) != 1) or (len(f['速']) != 2) or f['距']:
        return '不歸'
    文 = 身
    速位 = [k.start() for k in 行程._速式.finditer(文)]
    if not (首.start() < 速位[1] and (速位[0] < m.start() < 速位[1] or 速位[0] < 首.start() < 速位[1] < m.start())):
        return '不歸'
    量 = _問量(問)
    長, 時單 = _單們(問, [f], 量)
    寫 = _寫(讀者, 長, 時單)
    全, t1, t2 = (寫.量('時', f['時'][0]), 寫.量('時', 行程._時長(前)), 寫.新('時'))
    寫.加(全, [t1, t2])
    路 = [寫.新('距'), 寫.新('距')]
    for d, t, v in zip(路, (t1, t2), f['速']):
        寫.段(d, t, 寫.量('速', v))
    總, 均 = (寫.新('總距'), 寫.新('均速'))
    寫.加(總, 路)
    寫.段(總, 全, 均)
    寫.簿.問 = 總 if 量 == '距' else 均
    return None

def 讀(讀者, q):
    if not re.search(f'(?i)\\b(?:speed|pace|apart|separation|moving|return|returns|returned|back|km/h|mph|per hour|farther|further|remaining time)\\b', q):
        return '不歸'
    import 單位換算
    import 題文正規
    文 = re.sub('\\s+', ' ', 單位換算.速率全名(q)).strip()
    文 = re.sub('(?i)\\bmph\\b', 'miles per hour', re.sub('(?i)\\b(?:km/hr?|kph|kmh)\\b', 'kilometers per hour', 文))
    文 = re.sub('(?i)\\b(?:1|an) hours? before\\b', 'an hour before', 文)
    import 描述搬到前面
    for 這 in dict.fromkeys((文, 描述搬到前面.照題(文), 描述搬到前面.代回(文))):
        句們 = [s for s in 題文正規.切句(這) if s]
        if len(句們) < 2:
            continue
        身, 問 = (' '.join(句們[:-1]), 句們[-1])
        for 法 in (_來回, _晚出發, _兩人, _停含在內, _剩下的時間):
            記 = (len(讀者.簿.事實), dict(讀者.簿.量名))
            try:
                if 法(讀者, 身, 問) is None:
                    return None
            except ValueError:
                pass
            del 讀者.簿.事實[記[0]:]
            讀者.簿.量名.clear()
            讀者.簿.量名.update(記[1])
    return '不歸'
自測例 = [('A cyclist travels 48 km in 3 hours and returns the same distance in 1 hour. What is the round-trip average speed in km/h?', '24'), ('A cyclist rides 36 km in 2 hours and then returns along the same route in 3 hours. What is the average speed for the whole trip?', '72/5'), ('A bus travels 60 km in 2 hours. It returns along the same road at 20 km/h. What is its average speed for the whole trip?', '24'), ('Tom walks 6 km to school in 2 hours and walks back in 1 hour. How many hours does he walk in total?', '3'), ('Two cyclists leave the same point in the same direction at 11 km/h and 8 km/h. How far apart are they after 2 hours?', '6'), ('Two cyclists start together in opposite directions at 22 and 5 km/h. What is their separation after 2 hours in km?', '54'), ("Two walkers start together in opposite directions and are 27 km apart after 3 hours. One walks at 4 km/h. What is the other's speed?", '5'), ('A fast cyclist rides 24 km and a slow cyclist rides 16 km along the same straight road from the same starting point. How far apart are they?', '8'), ('A train covers 90 km in 45 minutes, including a 15-minute stop. What is its average speed while moving?', '180'), ('A train journey from 8:45 AM to 11:10 AM includes a 15-minute stop. How many minutes is the train moving?', '130'), ('A trip lasts 3 hours. A break of 6 minutes is included. What is moving time in minutes?', '174'), ('A bus travels for 150 minutes. Its speed for the first hour is 60 km/h and for the remaining time is 40 km/h. What is the total distance?', '120'), ('One walker travels east at 4 km/h for an hour before another starts west from the same starting point at 5 km/h. How far apart are they two hours after the second starts?', '22'), ('A bus leaves town at 40 km/h. One hour later a car leaves the same town in the same direction at 60 km/h. How long does it take the car to catch the bus?', '2'), ('How far apart are two cyclists after 2 hours if they leave the same point in the same direction at 11 km/h and 8 km/h?', '6'), ('Two trains leave the same station in opposite directions at 80 km/h and 65 km/h. After how many hours are they 435 km apart?', '3'), ('A bus leaves town at 60 km/h. One hour later a car leaves the same town in the same direction at 40 km/h. How long does it take the car to catch the bus?', None), ('A truck leaves a depot at 50 km/h. Two hours later a van leaves another depot in the same direction at 75 km/h. How many hours does it take the van to catch up with the truck?', None), ('A bus leaves town at 40 km/h. One hour later a car leaves the same town in the same direction at 60 km/h. How many hours after the bus leaves does the car catch it?', None), ('Two cars start 100 km apart and drive toward each other at 30 km/h and 20 km/h. How far apart are they after 1 hour?', None), ('Two cyclists leave town at 11 km/h and 8 km/h. How far apart are they after 2 hours?', None), ('A cyclist rides 36 km in 2 hours and returns in 3 hours. What is his average speed on the way back?', None), ('A cyclist rides 36 km in 2 hours and returns half the way in 3 hours. What is the average speed for the whole trip?', None), ('A train covers 90 km in 45 minutes, including a 15-minute stop. What is its average speed?', None), ('A shop is open for 9 hours, including a 1-hour break. How many hours is Tom moving boxes?', None), ('A bus covers 100 km in 3 hours, not including a 1-hour stop. What is its average speed while moving?', None), ('Tom returned 6 books in 2 days. How many books did he return per day in total?', None)]
if __name__ == '__main__':
    import 指揮前置
    import 每句出事實
    import 思考迴圈_方程
    壞 = []
    for q, 答 in 自測例:
        因 = 讀(每句出事實._讀者(), 思考迴圈_方程._數正規(q))
        得 = str(指揮前置.事實表答(q).get('答')) if 因 is None else None
        if 得 != 答:
            壞.append((q, 因, 得, 答))
    print(f'路程關係 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
