# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式
_鐘 = '(?:\\d{1,2}:\\d\\d(?: ?(?i:[ap]\\.?m)\\b\\.?)?|\\d{1,2} ?(?i:[ap]\\.?m)\\b\\.?|(?i:noon|midnight)\\b)'
_序 = '甲乙丙丁戊己庚辛'
_寫成 = {'做': 'works', '停': 'rests'}
_單 = '(?P<單>minute|hour)s?\\b'

@lru_cache(None)
def _字() -> dict:
    return json.loads((Path(__file__).resolve().parent / '做和休息.json').read_text(encoding='utf-8'))

def _有(類: str, 文: str):
    return re.search(f"(?i)\\b(?:{'|'.join(_字()[類])})\\b", 文)

@lru_cache(None)
def _原(w: str) -> str:
    import 詞形
    w = w.lower()
    原 = 詞形.動詞原形(w) or 詞形.幹(w) or w
    if 原 == w and w.endswith('ing'):
        原 = next((x for x in (w[:-3], w[:-3] + 'e', w[:-4]) if 詞形.動詞原形(x) == x), w)
    return 原

@lru_cache(None)
def _說停(w: str) -> bool:
    from 概念.一趟 import _是停
    幹 = _原(w)
    return bool(re.fullmatch('|'.join(_字()['停']), 幹)) or _是停(幹, 'n') or _是停(幹, 'v') or (w.lower().startswith('half') and _是停(w.lower(), 'n'))

def _停在(文: str) -> bool:
    文 = re.sub(f"(?i)\\b{'(?:' + '|'.join(_字()['弄吃的']) + ')'} (?:the |his |her |their |a )?[a-z]+", '', 文)
    return any((_說停(w) for w in re.findall('[a-z-]+', 文.lower()))) or bool(_有('停', 文))
_小 = set('a an the he she it they his her their its and then for of to in on at from is was are were be been more another again total minutes minute hours hour time many how long does did do with'.split())

def _意(文: str) -> set:
    return {_原(w) for w in re.findall('[a-z]+', 文.lower()) if w not in _小}

def _那幾個小時(文: str) -> str:
    return re.sub('(?i)(\\d+|one|two|three|four|five) of (?:those|the|these|his|her|their) (hours|minutes)\\b', '\\1 \\2', 文)

def _幾段(句: str) -> list:
    import 數
    文 = re.sub('(?i)\\bhalf an hour\\b|\\b(?:a )?half[- ]hour\\b', lambda m: '30 minutes'.ljust(len(m[0]))[:max(len(m[0]), 10)], 句)
    文 = re.sub('(?i)\\b(an?|one) (?:and a half hours|hour and a half)\\b', '90 minutes', 文)
    文 = re.sub('(?i)\\ban hour\\b', '1 hour', 文)
    出, 次 = ([], None)
    for n in 數.吃數(文):
        m = re.match(f'[ -](?:more |full |straight |whole )?{_單}', 文[n.迄:])
        if m:
            乘 = 60 if m['單'] == 'hour' else 1
            寫 = f"{re.sub('-', ' ', 文[n.起:n.迄])} {m['單']}{('' if n.值 == 1 else 's')}"
            if 出 and re.fullmatch(',? (?:and )?', 文[出[-1][1]:n.起]) and (乘 == 1) and (出[-1][5] == 60) and (not 次):
                總 = 出[-1][2] + n.值
                出[-1] = (出[-1][0], n.迄 + m.end(), 總, f'{總} minutes', 出[-1][4], 1)
            else:
                幾 = 1
                if 次:
                    夾 = 文[次[1]:n.起]
                    if 夾 != ' ' and (not (not re.search('(?i)[,;.]|\\b(?:and|then|but|before|after)\\b', 夾) and (_停在(夾) or re.search('(?i)[a-z]s (?:of|for)\\b', 夾)))):
                        return (None, 文)
                    幾, 次 = (次[2], None)
                出.append((n.起, n.迄 + m.end(), n.值 * 乘, 寫, 幾, 乘))
        elif re.fullmatch('(?i)one', 文[n.起:n.迄]):
            continue
        elif 次 or n.值.denominator != 1 or (not 1 <= n.值 <= 12):
            return (None, 文)
        else:
            次 = (n.起, n.迄, int(n.值))
    return (None if 次 else 出, 文)

def _平均多快(身: str, 問: str) -> str:
    import 單位換算
    路們 = []

    def 收(m):
        u = 單位換算.單位(m['單'])
        if not u or not u.dim.startswith('長度'):
            return m[0]
        路們.append(f"{m['多']} {u.english[1]}")
        return '路' + _序[len(路們) - 1] if len(路們) <= len(_序) else m[0]
    if not re.search('(?i)\\baverage speed\\b', 問) or re.search('\\d', 問):
        return ''
    段們, 文 = _幾段(re.sub('(?P<多>\\d[\\d,]*(?:\\.\\d+)?) (?P<單>[a-z]+)\\b(?! per\\b)', 收, 身))
    if not 段們 or not 路們 or _有('看不懂', 文) or (len(_誰們(文)) > 1) or any((x[4] != 1 for x in 段們)):
        return ''
    界 = [0, *[m.start() for m in re.finditer('(?i)[,;.] |,? (?:and|but|then) ', 文)], len(文)]
    出 = []
    for a, b in zip(界, 界[1:]):
        片, 時 = (文[a:b], [x for x in 段們 if a <= x[0] < b])
        路 = re.findall(f'路[{_序}]', 片)
        if not 時 and (not 路):
            if _停在(片):
                return ''
            continue
        if len(時) != 1 or len(路) > 1 or bool(路) == _停在(片):
            return ''
        出.append((路們[_序.index(路[0][1])] if 路 else '', 時[0][3]))
    在 = re.search('(?i)\\bwhile\\b(.+)', 問)
    if 在 and _停在(在[1]):
        return ''
    走 = bool(在 or _有('問扣停', 問))
    if sum((1 for x, _ in 出 if x)) != len(路們) or not 路們:
        return ''
    單 = re.search('(?i) in (?P<長>[a-z]+) per (?P<時>hour|minute|second)\\b', 問)
    長, 時 = (單['長'], 單['時']) if 單 else (路們[0].split()[-1], 'hour' if any(('hour' in t for _, t in 出)) else '')
    if _有('已經算進去', 文):
        if 走:
            return ''
        走 = True
    if not 時:
        return ''
    段 = [f'The driver drives {x} in {t}.' if x else f'The driver rests for {t}.' for x, t in 出 if x or not 走]
    return f"{' '.join(段)} How many {長} does the driver drive per {時} in all?"

def _問什麼(問: str, 做的: set, 裝: bool) -> str:
    身 = re.sub('(?i)^(?:[a-z ]+, )?how (?:many (?:total )?(?:minutes|hours)|long)\\b', '', 問).rstrip('?')
    if _有('問扣停', 身):
        return '做'
    if _有('問連停', 問):
        return '連'
    意 = _意(身)
    if any((_說停(w) for w in 意)):
        return '停'
    if re.search('(?i)\\b(?:does|did|do|will) (?:it|the [a-z ]+?) (?:take|last)$', 身):
        return '連'
    if 意 & 做的 - {*_字()['問整段的動詞'], *_字()['不是在做']}:
        return '做' if not _有('整段在問', 身) or not re.search('(?i)\\b(?:is|was|are|were) (?:[a-z]+|the [a-z]+|[A-Z][a-z]+) (?:at|in|on|out|gone|away)\\b', 身) else '連'
    if 裝 and (m := re.search('(?i)\\b(?:is|was|are|were) (?:they|the [a-z]+) (?:on|in) (?:the )?([a-z]+)$', 身)) and (_原(m[1]) not in 做的):
        return '做'
    if 意 & {*_字()['問整段的動詞']} or re.search('(?i)\\b(?:is|was|are|were) (?:[a-z]+|the [a-z]+|[A-Z][a-z]+) (?:at|in|on|out|gone|away)\\b', 身) or re.fullmatch('(?i) (?:is|was) (?:it|the [a-z ]+?)(?: in all| in total)?', 身):
        return '連'
    if 裝 and (m := re.search('(?i)\\b(?:do|does|did)\\b(?: [a-z]+){1,3}? ([a-z]+)(?: in all| in total| each day| a day)?$', 身)) and (_原(m[1]) not in _字()['不是在做']) or (裝 and re.search('(?i)\\b(?:is|was|are|were)\\b.* [a-z]+ing\\b|\\bspend(?:s|ing)? [a-z]+ing\\b|\\bin class\\b| of [a-z]+(?: time)? (?:are|is|were|was) ', 身)):
        return '做'
    return ''

def _哪端們(文: str) -> set:
    import 詞形
    from 時間速度讀者 import 端
    return {端(詞形.動詞原形(w) or w) for w in re.findall('[a-z]+', 文.lower())} - {'無'}

def _鐘們(身: str) -> tuple:
    身 = re.sub(f'(?<=[a-z]) at {_鐘}(?=\\.? ?$)', '', 身) if len(re.findall(_鐘, 身)) == 3 and _停在(re.split('[.,;] ', 身.rstrip('. '))[-1]) else 身
    們 = [*re.finditer(_鐘, 身)]
    if not 們:
        return ('', '', 身)
    if len(們) != 2:
        return None
    甲, 乙 = 們
    中, 前 = (身[甲.end():乙.start()], 身[:甲.start()])
    if '止' in (頭 := _哪端們(前)) and '起' not in 頭 and ('起' in (尾 := _哪端們(中))) and ('止' not in 尾):
        return None
    到 = '|'.join(_字()['到'])
    if re.fullmatch(f' (?:{到}) ', 中) and re.search('(?i)\\bfrom $|\\b(?:runs?|ran) $', 前) or (中 == ' and ' and re.search('(?i)\\bbetween $', 前)):
        pass
    elif not (_有('開始', 前) and _有('結束', 中) and re.search('(?i)(?:at|by) $', 前) and re.search('(?i)(?:at|by) $', 中)):
        return None
    elif re.search('\\d', 中) or _停在(re.sub(f"(?i)\\b(?:{'|'.join(_字()['結束'])})\\b(?=[a-z ]*$)", '', 中)):
        return None
    if (新 := re.search('(?i)(?:^|[.;]) (?:then |later )?(an?|another|the next|the other|the second|the) ([a-z]+)', 中)) and (新[1].lower() != 'the' or 新[2].lower() not in 前.lower().split()):
        return None
    寫 = lambda x: {'noon': '12:00 PM', 'midnight': '12:00 AM'}.get(x.lower(), re.sub('(?i) ?([ap])\\.?m\\.?$', lambda m: f' {m[1].upper()}M', x))
    return (寫(甲[0].strip()), 寫(乙[0].strip()), 身[:甲.start()] + '鐘甲' + 中 + '鐘乙' + ('.' if 乙[0].endswith('.') and re.match(' [A-Z]|$', 身[乙.end():]) else '') + 身[乙.end():])

def _誰們(身: str) -> set:
    import 句子成分
    名 = {w for w in re.findall('(?<![.?!] )(?<!^)\\b[A-Z][a-z]+\\b', 身)}
    頭 = {m[1] for m in re.finditer('(?:^|[.?!] )([A-Z][a-z]+)(?= [a-z])', 身)}
    return {w for w in 名 | {x for x in 頭 if 句子成分.是人名(x)}}

def _拆問(題: str) -> tuple:
    句 = re.split('(?<=[A-Za-z\\d][.?!]) (?=[A-Z])', re.sub('\\s+', ' ', 題.strip()))
    問 = 句.pop()
    if not 問.endswith('?'):
        return ('', '', False)
    扣 = False
    if (m := re.match(f"(?i)(?:{'|'.join(_字()['扣掉放前面'])}) (?P<停>[^,]+), (?P<問>how .+)$", 問)):
        句.append(f"There is a break of {m['停']}." if not _停在(m['停']) else f"They take {m['停']}.")
        問, 扣 = (m['問'], True)
    if (m := re.match('(?i)(?P<問>(?:[a-z ]+, )?how .+?),? if (?P<身>.+)\\?$', 問)):
        句.append(m['身'] + '.')
        問 = m['問'] + '?'
    return (' '.join(句), 問, 扣)

def _去旁枝(身: str, 問: str) -> str:
    問字 = set(re.findall('[a-z]+', 問.lower()))
    _時詞 = frozenset({'minute', 'minutes', 'hour', 'hours', 'second', 'seconds', 'day', 'days', 'week', 'weeks', 'month', 'months', 'year', 'years'})

    def _去過(m):
        物 = m['物'].lower()
        return '' if 物 not in _時詞 and 物 not in 問字 else m[0]
    身 = re.sub('(?i)(?:,\\s*)?(?:\\b[a-z]+ing\\s+)?\\b(?:past|passing)\\s+(?:\\d+|[a-z-]+)\\s+(?P<物>[a-z]+)(?:\\s*,)?', _去過, 身)

    def _去率(m):
        物 = m['物'].lower()
        return '' if 物 not in _時詞 and 物 not in 問字 else m[0]
    身 = re.sub('(?i)(?:,\\s*)?\\b(?:at|paid)\\s+(?:\\d+|[a-z-]+)\\s+(?P<物>[a-z]+)\\s+(?:per|each|an?)\\s+(?:minute|hour|second)s?\\b', _去率, 身)
    return re.sub('\\s+', ' ', 身).strip()

def _問哪段到哪段(題: str) -> bool:
    from 時間速度讀者 import 端
    m = re.search('(?i)\\b(?:from|between) (?:the )?([a-z]+) of (?:the )?([a-z -]+?) (?:to|and) (?:the )?([a-z]+) of (?:the )?([^?.]+)[?.]$', 題.strip())
    if not m or (m[2].lower() == m[4].lower() and (not re.search(f'(?i)\\b{re.escape(m[2])}(?:s|ed)?\\b', 題[:m.start()]))):
        return False
    return all((端(w.lower()) in ('起', '止') for w in (m[1], m[3])))

def 照題(題: str) -> str:
    import 題文正規
    if _問哪段到哪段(題):
        return 題
    import 拔問
    if (m := re.search(f'(?i)(?<=[.?!] )(?:{拔問.命令式()}|what is) the (?:actual )?(?P<做>[a-z]+ing) time in (?P<單>minutes|hours)[.?]$', 題)) and _原(m['做']) not in _字()['不是在做'] and (not _停在(m['做'])):
        題 = 題[:m.start()] + f"How many {m['單']} is the actual {m['做']} time?"
    if (m := re.search('(?i)\\bexcept(?: for)?(?= (?:an? )?\\d+[- ](?:minute|hour)s?\\b(?P<後>[^.,?]*))', 題)) and _停在(m['後']):
        題 = f'{題[:m.start()]}with{題[m.end():]}'
    身, 問, 扣 = _拆問(題)
    if __import__('兩個時刻').問離幾點(題文正規.切句(題)[-1]):
        return 題
    _問總式 = f'(?i)(?:{拔問.命令式()}|what is) (?:the )?(?:total )?(?:elapsed )?time(?: in (?:minutes|hours))?[.?]?$'
    if not 身:
        句 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
        if len(句) >= 2 and re.match(_問總式, 句[-1]):
            身, 問, 扣 = (' '.join(句[:-1]), 句[-1], False)
    if 身 and 'average speed' in 問 and (not re.search('[\\u4e00-\\u9fff$%]', 題)):
        return 題 if __import__('問整趟多快').只問幾段(問) else _平均多快(身, 問) or 題
    問總時 = bool(re.match(_問總式, 問))
    if not 身 or (not 問總時 and (not re.match('(?i)(?:(?:in all|altogether|in total|from start to finish), )?how (?:many (?:total )?(?:minutes|hours)|long)\\b', 問))) or re.search('\\d', 問) or _有('看不懂的問法', 問) or re.search('[\\u4e00-\\u9fff$%]', 題):
        return 題
    單 = re.search('(?i)\\b(minutes|hours)\\b', 問)
    if 單:
        單 = 單[1].lower()
    elif 問總時:
        身單 = {m[1].lower() for m in re.finditer('(?i)\\b(minute|hour)s?\\b', 身)}
        if len(身單) != 1:
            return 題
        單 = next(iter(身單)) + 's'
    else:
        return 題
    問 = re.sub('(?i),? in (?:minutes|hours)(?=\\?)', '', 問)
    天 = f"(?i),?\\b ?(?:{'|'.join(_字()['一天'])})\\b"
    if not (鐘 := _鐘們(re.sub(天, '', 身) if not re.search('(?i)\\b(?:every|each|a|per) day\\b', 身) or re.search('(?i)\\bday\\b', 問) else 身)):
        return 題
    起, 止, 文 = 鐘
    if 問總時:
        問 = f'How many {單} pass altogether?'
    文 = _去旁枝(文, 問)
    段們, 文 = _幾段(_那幾個小時(文))
    if 段們 is None or _有('看不懂', re.sub('(?i)\\b(?:minutes?|hours?) each\\b', '', 文)) or len(_誰們(文)) > 1 or (not 段們 and (not 起)):
        return 題
    件, 界 = ([], [0, *[m.start() for m in re.finditer('(?i)[,;.] |,? (?:and|but|then|with|including|includes?|included|plus|has|had|(?:after|before)(?= (?:[a-z]+ing\\b|(?:an? )?\\d))) ', 文)], len(文)])
    for k, (a, b, 分, 寫, 幾, _) in enumerate(段們):
        頭 = max((x for x in 界 if x <= a))
        尾 = min((x for x in 界 if x >= b))
        片 = 文[頭:尾]
        停 = _停在(re.sub('(?i)\\bstops? at\\b', '', 片))
        if 停 and _有('之間', 片):
            前 = [x for x in 件 if x[0] == '做']
            if 幾 != 1 or len(前) != 1 or 前[0][3] < 2:
                return 題
            幾 = 前[0][3] - 1
        件.append(('停' if 停 else '做', 分, 寫, 幾, 片, 文[:頭 + 1].rstrip()[-1:] + 片))
    沒說多久 = [i for i, (a, b) in enumerate(zip(界, 界[1:])) if not re.search('鐘[甲乙]', 文[a:b]) and _停在(文[a:b]) and (not any((a <= x[0] < b for x in 段們)))]
    沒說多久 = [i for i in 沒說多久 if not (i and re.fullmatch(',? and [a-z]+[.,]?', 文[界[i]:界[i + 1]]) and any((界[i - 1] <= x[0] < 界[i] for x in 段們)))]
    if any((not (i + 2 < len(界) and _停在(文[界[i + 1]:界[i + 2]]) and any((界[i + 1] <= x[0] < 界[i + 2] for x in 段們))) for i in 沒說多久)):
        return 題
    去天 = lambda x: re.sub(天, '', x)
    做, 停 = ([x for x in 件 if x[0] == 種] for 種 in '做停')
    if len(件) > 1 and (哪件 := re.fullmatch('(?i)how (?:many (?:minutes|hours)|long) (?:is|was) (?:the |his |her |their )?([a-z]+)\\?', 問)) and (sum((bool(re.search(f'(?i)\\b{哪件[1]}\\b', x[5])) for x in 件)) == 1):
        return 題
    if 做 and 停 and (not 起) and all((x[3] == 1 for x in 件)) and re.search('(?i)\\b[a-z]+ and (?:the |an? )?[a-z]+(?: last| take)?(?: (?:together|combined|altogether|in all|in total)\\b|(?<=last|take)\\?)', 問) and _停在(問):
        return ' '.join((f'The worker {_寫成[x[0]]} for {x[2]}.' for x in 件)) + f' How many {單} does it take in all?'
    事 = [_意(re.sub('\\d+|鐘.', '', x[4])) for x in 做]
    if 起:
        頭 = max((x for x in 界 if x <= 文.index('鐘甲')))
        事 = [_意(文[頭:文.index('鐘甲')])]
        if 做:
            return 題
    同 = set.intersection(*事) if 事 else set()
    別 = []
    if len(同) and _意(問) & set().union(*事) - 同:
        return 題
    if (問者 := re.search('(?i:\\b(?:does|did|do|is|was) )(?P<誰>[A-Z][a-z]+)\\b', 問)):
        if 問者['誰'] not in 身 and (not re.search(f"(?i)\\b{字式('做事的代名詞')}\\b", 身)):
            return 題
    if len(做) > 1 and (not 同):
        問的 = _意(問)
        別 = [x for x, 意 in zip(做, 事) if not 意 & 問的]
        同 = set.intersection(*(意 for 意 in 事 if 意 & 問的)) if len(別) < len(做) else set()
        if not 同 and (not _有('問連停', 問)):
            return 題
    接 = bool(停) and bool(_有('接著', 停[0][4] if 停[0] is 件[0] else 停[0][5])) and (起 or len(做) == 1)
    裝 = bool(停) and (not 接) and (bool(起) or (len(做) == 1 and 做[0][3] == 1 and bool(_有('裝著', 去天(做[0][4])) or _有('整段的說法', 去天(做[0][4])) or any((_有('裝著', 去天(x[4])) or re.match('(?i) (?:has|had) ', x[4]) for x in 停)))))
    if 停 and (not 裝) and (not 接) and (not 起) and (len(做) == 1) and re.match('(?i)^\\s*and\\s+(?:takes?|took|rests?|rested|pauses?|paused|stops?|stopped|cools?|cooled)\\b', 停[0][4]):
        接 = True
    if 停 and (not (裝 or 接 or len(做) > 1 or (len(做) == 1 and 做[0][3] > 1))) and 做:
        return 題
    要 = '做' if 扣 else _問什麼(問, 同 | {*re.findall('[a-z]+', ' '.join(事[0] if 事 else []))}, 裝 or bool(起) or (any((x[3] > 1 for x in 做)) and bool(停)))
    if not 要 or (要 == '停' and (not 停 or 別)):
        return 題
    if not 停 and (not 起):
        return 題
    做句 = [f'The worker works for {x[2]}.' for x in 做 if x not in 別 for _ in range(x[3])]
    停句 = [f'The worker rests for {x[2]}.' for x in 停 for _ in range(x[3])]
    if 要 == '停':
        return f"{' '.join(停句)} How many {單} does the worker rest in all?" if not 做 and (not 起) or 停 else 題
    if 起:
        if 要 == '做' and 停 and (not 接):
            return f"The worker works from {起} to {止}{('' if 止.endswith('.') else '.')} {' '.join(停句)} How many {單} does the worker work?"
        if 接:
            return f"The worker works from {起} to {止}{('' if 止.endswith('.') else '.')} Then {停句[0][0].lower()}{停句[0][1:]} How many {單} does the worker work?" if 要 == '做' and len(停句) == 1 else 題
        if re.search('(?i)\\b(?:leaves?|left|departs?|departed)\\b.*鐘甲.*\\b(?:arrives?|arrived|gets?|got)\\b.*鐘乙', 文) and re.search('(?i)\\b(?:at|in) (?:the )?[a-z]+$', 問.rstrip('?')):
            return 題
        return f"The event starts at {起} and ends at {止}{('' if 止.endswith('.') else '.')} How many {單} does the event last?"
    if 停 and 做 and (not 起) and re.search('(?i)^how (?:many [a-z]+|long) (?:(?:are|were) (?:they|both|there|the two)\\b(?=.*\\b(?:in all|in total|altogether|together)\\b)|(?:do|did|will) (?:they|both|the two)(?: both)? (?:last|take)\\b)', 問):
        return ' '.join((f'The worker {_寫成[x[0]]} for {x[2]}.' for x in 件 for _ in range(x[3]))) + f' How many {單} does it take in all?'
    if 裝:
        return f'A shift lasts {做[0][2]}. ' + (f"{' '.join(停句)} How many {單} does the worker work?" if 要 == '做' else f'How many {單} does the shift last?')
    if 要 == '做':
        return f"{' '.join(做句)} How many {單} does the worker work in all?"
    全 = ' '.join((f'The worker {_寫成[x[0]]} for {x[2]}.' for x in 件 for _ in range(x[3])))
    return f'{全} How many {單} does it take in all?'

def 做幾個(題: str) -> str:
    import 長方水箱
    import 題文正規
    if re.search('[\\u4e00-\\u9fff$%:]', 題):
        return 題
    *句, 問 = 題文正規.切句(長方水箱.寫成數(re.sub('\\s+', ' ', 題.strip())))
    身 = re.sub('(?i)\\bone(?= (?:minute|hour|day|week)s?\\b)', '1', re.sub('\\bWork(?= is| was)', 'The work', ' '.join(句)))
    單 = '(?P<時>minute|hour|day|week)'
    問的 = re.search('(?i)\\bhow many (?:total )?(?P<物>[a-z]+)|\\bnumber of (?P<物二>[a-z]+)|\\b(?:pay|earnings?|wage|income|earn|make|get paid)(?:\\s+[a-z]+){0,3}\\s+in\\s+(?P<物三>dollars?|cents?)\\b', 問)
    if not 句 or not 問的 or re.search('\\d', 問) or (len(_誰們(身)) > 1) or re.search('(?i)\\b(?:not|never|unless|than|double|half|twice|extra)\\b', 身):
        return 題
    物 = (問的['物'] or 問的['物二'] or 問的['物三']).lower()
    率 = [*re.finditer(f"(?i)(?P<幾>\\d+) (?P<物>{re.escape(物)})\\b[^.,\\d]*?\\b(?:per|a|an|{字式('每一個')}) {單}\\b", 身)] or [*re.finditer(f"(?i)\\b(?:{字式('每一個')}) {單}, (?P<幾>\\d+) (?P<物>{re.escape(物)})\\b", 身)]
    時們 = [*re.finditer('(?<![\\w.])(?P<幾>\\d+)[ -](?:(?:paid|unpaid|active|working) )?(?P<時>minute|hour|day|week)s?\\b', 身)]
    if len(率) != 1 or len(時們) != 2 or len(re.findall('(?<![\\w.])\\d', 身)) != 3 or ({m['時'].lower() for m in [*率, *時們]} != {率[0]['時'].lower()}):
        return 題
    界 = [0, *[m.start() for m in re.finditer('(?i)[.;] |,? (?:but|and|then|with|including|includes|except|of which|which|while) |, ', 身)], len(身)]
    片們 = [身[max((x for x in 界 if x <= m.start())):min((x for x in 界 if x >= m.end()))] for m in 時們]
    停嗎 = [bool(re.search('(?i)\\bunpaid\\b', x) or (not re.search('(?i)\\bpaid\\b', x) and (_停在(x) or re.search('(?i)\\b(?:off|absent|sick|closed|except|vacation|holidays?)\\b', x)))) for x in 片們]
    if sum(停嗎) != 1:
        return 題
    停片, 全片 = (片們[停嗎.index(True)], 片們[停嗎.index(False)])
    停, 全 = (時們[停嗎.index(True)], 時們[停嗎.index(False)])
    之間 = 身[min(停.end(), 全.end()):max(停.start(), 全.start())]
    在裡面 = 全.start() < 停.start() and re.search('(?i)\\b(?:in|during|over|out of|of) (?:the (?:last |past )?|a )?$', 身[:全.start()])
    t = 率[0]['時'].lower()
    if not re.search('[.;] ', 之間) and (在裡面 or re.search('(?i)\\b(?:but|with|including|includes|except|of which|which)\\b', 停片)) and (int(停['幾']) < int(全['幾'])):
        return f"The worker makes {率[0]['幾']} {物} every {t}. During a {全['幾']}-{t} period, the worker stops for {停['幾']} {t}s. How many {物} does the worker make?"
    另段 = not 在裡面 and (not re.search('(?i)\\b(?:shift|period|including|includes|but|except|of which)\\b', 全片 + ' ' + 停片)) and (bool(re.search('(?i)\\bunpaid\\b', 停片)) or bool(re.search('(?i)\\b(?:then|after|afterwards?|before|without)\\b', 停片)))
    if 另段:
        return f"The worker makes {率[0]['幾']} {物} every {t}. The worker works for {全['幾']} {t}s. How many {物} does the worker make?"
    return 題
誰們 = _誰們

def _休息說得出(題: str, 句: str) -> str:
    *_, 問 = re.split('(?<=[.?!]) ', 題.strip())
    if re.search('(?i)\\b(?:elapsed?|last|lasted|from start to finish)\\b', 問) and re.search('(?i)\\b(?:includes?|including|with) an? ', 句):
        return '問頭到尾多久，休息在裡面'
    if re.search('(?i)\\b(?:minutes|hours|elapsed time|total time)\\b', 問) and 'average speed' not in 問.lower() and (_去旁枝(句, 問) != re.sub('\\s+', ' ', 句).strip()):
        return '問的是時間，這句裡的數是路過物件數或無關產出率'
    return ''

def _做幾個說得出(題: str, 句: str) -> str:
    if re.search('(?i)\\bunpaid\\b', 句):
        return '無薪時段不計入產出或薪資'
    if re.search('(?i)\\b(?:then|after|afterwards?|before|without)\\b', 句) and _停在(句):
        return '做完後的停機或休息不計入產出或薪資'
    return ''
照題.說得出 = _休息說得出
做幾個.說得出 = _做幾個說得出
