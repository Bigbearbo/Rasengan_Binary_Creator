# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式
_鐘 = '(?:\\d{1,2}(?::\\d\\d)?(?: ?[apAP]\\.?[mM]\\.?)?|noon|midnight)'
_一對 = {'進去': '出來', '睡了': '醒了', '開門': '關門'}

@lru_cache(None)
def 字() -> dict:
    return json.loads((Path(__file__).resolve().parent / '占位讀者.json').read_text(encoding='utf-8'))

@lru_cache(None)
def _原(字: str, 動=False) -> str:
    import 詞形
    return (詞形.動詞原形 if 動 else 詞形.幹)(字.lower()) or 字.lower()

def _頭(片: str) -> str:
    return _原(片.split()[-1]) if 片.split() else ''

def _是代(片: str) -> bool:
    return bool(re.fullmatch(字式('做事的代名詞') + '|them|there', 片.strip(), re.I))

def _同(甲: str, 乙: str) -> bool:
    return not 乙.strip() or _是代(乙) or _頭(甲) == _頭(乙)

def _拆(段: str):
    段 = re.sub(f'^At ({_鐘}),? (.+)$', '\\2 at \\1', 段.strip().rstrip('.'))
    if not (m := re.fullmatch(f'(?P<前>.+) at (?P<鐘>{_鐘})', 段)) or re.search('\\d', m['前']):
        return None
    詞 = m['前'].split()
    for i, w in enumerate(詞):
        for 說法, 向 in sorted(((x, 向) for 向 in (*_一對, *_一對.values()) for x in 字()[向]), key=lambda x: -len(x[0])):
            動, *介 = 說法.split()
            if _原(w, True) != 動:
                continue
            後 = 詞[i + 1:]
            if '…' in 介:
                介 = 介[1:]
                j = next((j for j in range(1, len(後)) if 後[j:j + len(介)] == 介), None)
                if j is not None:
                    return (向, ' '.join(後[:j]), ' '.join(後[j + len(介):]), m['鐘'], ' '.join(詞[:i]))
            elif 後[:len(介)] == 介 and (介 or not 後 or 後[0] in ('the', 'a', 'an', 'it', 'his', 'her', 'home', 'school', 'work')):
                return (向, ' '.join(詞[:i]), ' '.join(後[len(介):]), m['鐘'], '')
    return None

def _待著(字: str) -> bool:
    from 詞網帳 import wn
    return bool({'stay.v.01', 'wait.v.01', 'sit.v.01', 'spend.v.01'} & {s.name() for s in wn.synsets(_原(字, True), 'v')[:2]})

def _是電器(字: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() == 'appliance.n.02' for s in wn.synsets(字, 'n')[:2] for 路 in s.hypernym_paths() for h in 路))

def _問的是在裡面(問: str, 誰: str, 哪: str, 頭: str) -> str:
    m = re.fullmatch(f"How (?:long|many (?P<單>minute|hour)s) (?P<助>is|was|are|were|does|did|do) (?P<誰>{字式('做事的代名詞')}|(?:the |[A-Z])[a-z]+)(?P<後>(?: [a-z']+)*)\\?", 問)
    if not m or not _同(誰, m['誰']):
        return None
    後 = m['後'].split()
    if 頭 != '進去':
        行 = 後 == (['sleep'] if 頭 == '睡了' else ['open'])
    elif m['助'] in ('is', 'was', 'are', 'were'):
        行 = bool(後) and (後[0] == 'there' and len(後) == 1 or (後[0] in ('in', 'on', 'at', 'inside') and _同(哪, ' '.join(後[1:]))))
    else:
        行 = bool(後) and (_待著(後[0]) and _同(哪, ' '.join(後[2:] if 後[1:2] and 後[1] in ('in', 'on', 'at', 'inside') else 後[1:])) or (len(後) == 1 and _是電器(_頭(哪))))
    return m['單'] or '' if 行 else None

def _幾分(起: str, 止: str) -> str:
    return 'hours' if all((':' not in x or ':00' in x for x in (起, 止))) else 'minutes'

def _補單位(身: list, 問: str) -> str:
    文, 單 = (' '.join(身), re.match('How many (minutes|hours) ', 問))
    問, 單 = (re.sub('^How many (?:minutes|hours) ', 'How long ', 問), lambda m, 說=單 and 單[1]: 說 or _幾分(*([x for x in m.group('起', '止') if x] or m.group('起二', '止二'))))
    if len(身) == 1 and (m := re.fullmatch(f'(?P<誰>\\D+?) from (?P<起>{_鐘}) (?:to|until|till) (?P<止>{_鐘})\\.', 文)):
        詞, q = (m['誰'].split(), re.fullmatch('How long (does|did|do) (?P<誰>(?:the |a )?\\w+) (?P<動>[a-z]+)(?P<後>(?: [a-z]+)*)\\?', 問))
        if q and (i := next((i for i, w in enumerate(詞) if i and _原(w, True) == _原(q['動'])), None)) and _同(' '.join(詞[:i]), q['誰']) and _同(' '.join(詞[i + 1:]), q['後']):
            return f"The event starts at {m['起']} and ends at {m['止']}. How many {單(m)} does the event last?"
        q = re.fullmatch('How long (is|was|are|were) (?P<誰>(?:the )?\\w+)(?P<後>(?: [a-z]+)*)\\?', 問)
        if q and (i := next((i for i, w in enumerate(詞) if i and w in ('is', 'was', 'are', 'were')), None)) and _同(' '.join(詞[:i]), q['誰']) and q['後'] and _同(' '.join(詞[i + 1:]), q['後']):
            return f"The event starts at {m['起']} and ends at {m['止']}. How many {單(m)} does the event last?"
    冠 = '(?:(?:the|an?|his|her|their|our|my) )'
    if (m := re.fullmatch(f'(?P<冠>{冠})?(?P<誰>[a-z]+(?: [a-z]+)?) (?:(?:starts|started|begins|began) at (?P<起>{_鐘})(?:\\.| and| and then) (?:(?:it|(?:the )?(?P<誰二>[a-z]+(?: [a-z]+)?)) )?(?:ends|ended|finishes|finished|is over|was over) at (?P<止>{_鐘})|(?:lasts|lasted|runs|ran|goes|went|is|was) from (?P<起二>{_鐘}) (?:to|until|till) (?P<止二>{_鐘}))\\.', 文, re.I)) and (m['誰二'] or m['誰']).lower() in (m['誰'].lower(), 'it'):
        事 = m['誰'].lower()
        if (q := re.fullmatch(f'How long (?:(?:is|was) (?P<甲>it|{冠}?[a-z]+(?: [a-z]+)?)|(?:does|did) (?P<乙>it|{冠}?[a-z]+(?: [a-z]+)?) (?:last|go on|run))\\?', 問, re.I)) and re.sub(f'^{冠}', '', (q['甲'] or q['乙']).lower()) in ('it', 事):
            return f"How many {單(m)} does {('' if ' ' in 事 and (not m['冠']) else 'the ')}{事} last?"
    return ''

def 照中文(題: str) -> str:
    表 = json.loads((Path(__file__).resolve().parent / '基本' / '中文' / '對照表.json').read_text(encoding='utf-8'))['兩個時刻']
    段, 看 = ('|'.join([*表['上午'], *表['下午']]), re.sub('|'.join(表['做完了']), '', 題))
    刻 = list(re.finditer(f'(?:({段}) ?)?(\\d{{1,2}}) ?[時點](?!間|鐘頭)(?: ?(\\d{{1,2}}) ?分(?!鐘)|(半)|整)?', 題))
    問 = re.search('(?:幾|多少) ?個?(分鐘|小時)[^，。]*？$', 題.strip())
    if len(刻) != 2 or not 問 or len(re.findall('\\d+', 題)) != sum((1 + bool(m[3]) for m in 刻)) or any((w in (題.replace('每天', '') if re.search('[一每]天', 題[題.rfind('，'):]) else 看) for w in 表['不算'])):
        return 題
    出, 前段 = ([], '')
    for m in 刻:
        時, 分, 前段 = (int(m[2]), 30 if m[4] else int(m[3] or 0), m[1] or 前段)
        if 時 > 23 or 分 > 59 or (not 前段 and 時 < 13):
            return 題
        出.append((時 + 12 if 時 < 12 and 前段 in 表['下午'] else 時) * 60 + 分)
    if 出[0] >= 出[1]:
        return 題
    起, 止 = (f"{(t // 60 - 1) % 12 + 1}:{t % 60:02d} {('a' if t < 720 else 'p')}.m." for t in 出)
    return f"The event starts at {起} and ends at {止}. How many {('minutes' if 問[1] == '分鐘' else 'hours')} does the event last?"

def _差幾分(鐘: str, 久: str, 後: bool) -> str:
    久 = re.sub('^(?:an?|one) ', '1 ', re.sub('^half an hour$', '30 minutes', 久.strip(), flags=re.I), flags=re.I)
    if (m := re.fullmatch('(\\d+) hours?(?: and)? (\\d+) minutes?', 久, re.I)):
        久 = f'{int(m[1]) * 60 + int(m[2])} minutes'
    return f'The event starts at {鐘} and lasts {久}. What time does the event end?' if 後 else f'The event lasts {久} and ends at {鐘}. What time does the event start?'

def _早晚幾分(身: list, 問: str) -> str:
    q = re.fullmatch("(?:What time|When) (?:does|did|will|is|was) (?P<誰>[A-Z][a-z]+|(?:the )?[a-z]+) (?P<動>[a-z]+(?: up| there| home)?)(?P<旁>(?: (?:at|to|in|for) [a-z' ]+?)?)\\?", 問)
    if not q or len(身) != 2:
        return ''
    久 = '(?P<久>(?:\\d+|an?|one|half an) (?:minute|hour)s?)'
    甲 = re.fullmatch(f'(?P<誰>.+?) (?P<動>(?:is|was) (?:due|(?:scheduled|supposed|expected) to [a-z]+)|[a-z]+) at (?P<鐘>{_鐘})\\.?', 身[0])
    if (前 := re.fullmatch(f"(?P<誰>[A-Z][a-z]+|The [a-z]+) (?P<動>[a-z]+)(?P<旁>[a-z' ]*?) at (?P<鐘>{_鐘})\\.?", 身[0])) and (m := re.fullmatch(f"(?P<誰>[A-Z][a-z]+|The [a-z]+) (?P<動>[a-z]+)(?P<旁>[a-z' ]*?) {久} (?P<向>later|earlier)(?: than (?P<比>.+))?\\.", 身[1])):
        同動 = len({_原(x['動'].split()[0], True) for x in (前, m, q)}) == 1 and 前['旁'] == m['旁'] and ((q['動'].split(' ', 1)[1:] and ' ' + q['動'].split(' ', 1)[1] or '') + q['旁'] in ('', m['旁']))
        if not 同動 or _頭(前['誰']) == _頭(m['誰']) or _頭(q['誰']) != _頭(m['誰']) or (not _同(前['誰'], (m['比'] or '').removesuffix(' does').removesuffix(' did'))):
            return ''
        甲, 後 = (前, m['向'] == 'later')
        return _差幾分(甲['鐘'], m['久'], 後)
    if not 甲:
        return ''
    照 = 'start' if 甲['動'] in ('is', 'was') else _原(甲['動'].split()[-1], True)
    if (m := re.fullmatch(f'(?P<誰>.+?) (?:is|was|is running|was running) {久} (?P<向>late|early)\\.', 身[1])):
        if not re.match('(?:is|was) ', 甲['動']) or not _同(甲['誰'], m['誰']) or (not _同(甲['誰'], q['誰'])) or (_原(q['動'], True) != ('arrive' if 照 == 'due' else 照)):
            return ''
        後 = m['向'] == 'late'
    elif (m := re.fullmatch(f"(?P<誰>.+?) (?P<動>[a-z]+(?: up| there| home)?)(?P<旁>(?: (?:at|to|in|for) [a-z' ]+?)?) {久} (?:(?P<向>late|early)|(?P<前後>before|after) (?P<事>.+?)(?: (?P<事動>starts?|started|begins?|began|ends?|ended|opens?|opened|closes?|closed|leaves?|left|arrives?|arrived))?)\\.", 身[1])):
        問的 = {_原(w, True) for w in (q['動'].split()[0], m['動'].split()[0])}
        if q['旁'] not in ('', m['旁']) or re.match('(?:is|was) ', 甲['動']) or (not _同(m['誰'], q['誰'])) or (_頭(m['誰']) == _頭(甲['誰'])) or _是代(m['誰']) or (len(問的) > 1 and 問的 != {'get', 'arrive'}) or (問的 & {'is', 'be'}):
            return ''
        if m['前後']:
            if not _同(甲['誰'], m['事']) or (m['事動'] and _原(m['事動'], True) != 照) or (not m['事動'] and 照 not in ('start', 'begin', 'open', 'leave')):
                return ''
        elif 照 not in ('start', 'begin', 'open'):
            return ''
        後 = (m['前後'] or {'late': 'after', 'early': 'before'}[m['向']]) == 'after'
    else:
        return ''
    return _差幾分(甲['鐘'], m['久'], 後)

def _多久到幾點(身: list, 問: str) -> str:
    _久式 = '(?:(?:\\d+|an?|one) hours?(?: and)? \\d+ minutes?|(?:\\d+|an?|one) (?:minute|hour)s?|half an hour)'
    _頭式 = f'(?:(?P<誰>.+?) (?P<頭>starts|started|begins|began|ends|ended|finishes|finished) at (?P<鐘>{_鐘})|The (?P<頭名>starting|start|ending|end) time of (?P<誰名>.+?) (?:is|was) (?P<鐘名>{_鐘}))'
    m = re.fullmatch(f'{_頭式}\\.?(?: | and )(?:(?P<誰二>it|the [a-z]+) )?(?:lasts|lasted|is|was|takes|took|runs for|ran for|(?:has|had) a (?:runtime|duration|length) of) (?P<久>{_久式})(?: long)?\\.', ' '.join(身), re.I)
    q = re.fullmatch('(?:(?:At )?what(?: clock)? time|When) (?:(?:does|did|will) (?P<誰>it|the [a-z]+) (?P<動>start|begin|end|finish)|(?:is|was) (?P<誰完>it|the [a-z]+) (?P<動完>over|finished|done))\\?', 問, re.I)
    if not m or not q:
        return ''
    誰 = m['誰'] or m['誰名']
    鐘 = m['鐘'] or m['鐘名']
    if 鐘.endswith('.') and (not re.search('[ap]\\.m\\.$', 鐘, re.I)):
        鐘 = 鐘[:-1]
    問誰 = q['誰'] or q['誰完']
    問動 = (q['動'] or q['動完']).lower()
    if not _同(誰, m['誰二'] or '') or not _同(誰, 問誰):
        return ''
    頭字 = (m['頭'] or m['頭名']).lower()
    頭 = _原(頭字, True) in ('start', 'begin') or 頭字 in ('starting', 'start')
    if 頭 == (問動 in ('start', 'begin')):
        return ''
    return _差幾分(鐘, m['久'], 頭)

def 問離幾點(問: str) -> bool:
    return bool(re.match(f'(?i)how (?:long|many (?:minutes|hours)) (?:after|past|before) {_鐘}', 問))

def 照題(題: str) -> str:
    import 題文正規
    題 = re.sub(f'^At ({_鐘}),? ([a-z][^,.]*?),? and at ({_鐘}),? ([a-z][^,.]*?)(?=\\. [A-Z])', lambda m: f"{m[2][0].upper()}{m[2][1:]} at {m[1]} and {re.sub('^(?:it|he|she) ', '', m[4])} at {m[3]}", 題)
    *身, 問 = 題文正規.切句(題) or ['']
    if 問.startswith(('What time ', 'When ', 'At what time ', 'At what clock time ')) and (新 := (_早晚幾分(身, 問) or _多久到幾點(身, 問))):
        return 新
    if not 問.startswith('How ') or not 1 <= len(身) <= 2 or 問離幾點(問):
        return 題
    if re.match('How (?:long|many (?:minutes|hours)) ', 問) and (新 := _補單位(身, 問)):
        return 新 if 新.startswith('The event') else ' '.join([*身, 新])
    段們 = [x for s in 身 for x in re.split(',? and then |,? then |,? and ', s)]
    if len(段們) != 2 or None in (兩 := [_拆(x) for x in 段們]) or _一對.get(兩[0][0]) != 兩[1][0]:
        return 題
    (頭, 誰, 哪, 起, 手), (_, 誰二, 哪二, 止, 手二) = 兩
    if not _同(誰, 誰二) or not _同(哪, 哪二) or (not _同(手, 手二)) or ((單 := _問的是在裡面(問, 誰, 哪, 頭)) is None):
        return 題
    return f"The event starts at {起} and ends at {止}. How many {(單 + 's' if 單 else _幾分(起, 止))} does the event last?"
_整點後禁 = re.compile('(?i)\\b(?:every|each|intervals?|gains?|loses?|fast|slow|ahead|behind|not|never|except|delay(?:s|ed)?|cancel(?:s|ed|led)?|percent|twice|half|parallel|simultaneous(?:ly)?|overlap(?:ping)?|at the same time|number \\d+|\\d+(?:st|nd|rd|th))\\b|[%$]')

def _轉分鐘(s: str):
    lo = s.strip().rstrip('.').lower()
    if lo == 'noon':
        return 720
    if lo == 'midnight':
        return 0
    m = re.fullmatch('(\\d{1,2})(?::(\\d\\d))? ?([ap])\\.?m\\.?', lo)
    if not m:
        return None
    h, mn = (int(m[1]), int(m[2] or '0'))
    if not (1 <= h <= 12 and 0 <= mn <= 59):
        return None
    return ((0 if h == 12 else h) + (12 if m[3] == 'p' else 0)) * 60 + mn

def _整點後幾分(題: str, 問一題) -> str:
    import 標準問 as 標
    import 題文正規
    if not 題.isascii():
        return ''
    去允許無疊 = re.sub('(?i)\\bwithout overlap\\b', '', 題)
    if _整點後禁.search(去允許無疊):
        return ''
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 5 or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    身, 問 = (' '.join(句們[:-1]), 句們[-1])
    _鐘點 = '(?:\\d{1,2}:\\d\\d(?: ?[ap]\\.?m\\.?)?|\\d{1,2} ?[ap]\\.?m\\.?|noon|midnight)'
    m問 = re.search(f'(?i)\\bminutes?\\s+(?:after|past|since)\\s+({_鐘點})', 問)
    if not m問 or re.search('(?i)\\b(?:before|until)\\b', 問):
        return ''
    基準 = _轉分鐘(m問[1])
    if 基準 is None:
        return ''
    if any((re.search(_鐘點, x, re.I) and re.search('(?i)\\b(?:land|arrive|end|finish|return)(?:s|es|ed|d)?\\b', x) for x in 句們[:-1])) or re.search('(?i)\\b(?:take off|took off)\\b', 問):
        return ''
    去問 = 問[:m問.start(1)] + '◯' + 問[m問.end(1):]
    if re.search('(?<!\\w)\\d+(?:\\.\\d+)?(?!\\w)', 去問):
        return ''
    偏移 = None
    餘 = 身
    if (m偏起 := re.search(f'(?i)\\b(?:starts?|started|begins?|began)\\s+(\\d+)\\s+minutes?\\s+(?:after|past)\\s+({_鐘點})', 身)):
        起鐘 = _轉分鐘(m偏起[2])
        if 起鐘 is None or 起鐘 != 基準:
            return ''
        偏移 = int(m偏起[1])
        餘 = 身[:m偏起.start()] + '◯' + 身[m偏起.end():]
    else:
        身鐘 = list(re.finditer(_鐘點, 身, re.I))
        if len(身鐘) != 1:
            return ''
        起鐘 = _轉分鐘(身鐘[0][0])
        if 起鐘 is None:
            return ''
        差 = 起鐘 - 基準
        if 差 < 0:
            差 += 1440
        if 差 > 720:
            return ''
        偏移 = 差
        餘 = 身[:身鐘[0].start()] + '◯' + 身[身鐘[0].end():]
    時長們 = []
    if (m花 := re.search('(?i)\\bspends?\\s+([^.]+)', 餘)):
        花段 = m花[1]
        if re.search('(?i)\\bminutes?\\b', 花段) and (not re.search('(?i)\\bhours?\\b', 花段)):
            數們 = re.findall('(?<!\\w)(\\d+)(?!\\w)', 花段)
            if 數們:
                時長們.extend((int(x) for x in 數們))
                餘 = 餘[:m花.start()] + '◯' + 餘[m花.end():]
    for m in re.finditer('(?i)\\b(\\d+)\\s+(minute|hour)s?\\b', 餘):
        時長們.append(int(m[1]) * (60 if m[2].lower() == 'hour' else 1))
    餘去時 = re.sub('(?i)\\b\\d+\\s+(?:minute|hour)s?\\b', '◯', 餘)
    if re.search('(?<!\\w)\\d+(?:\\.\\d+)?(?!\\w)', 餘去時):
        return ''
    if not 時長們:
        return ''
    總 = str(偏移)
    if len(時長們) == 1 and 偏移 == 0:
        return 標.和(str(時長們[0]), '0') if 總 == '0' else ''
    for i, d in enumerate(時長們, 1):
        if 總 == '0':
            總 = str(d)
        else:
            總問 = 標.和(總, str(d))
            if i == len(時長們):
                return 總問
            新總 = 標.問數(問一題, 總問)
            if not 新總:
                return ''
            總 = 新總
    return 總

def 提早結束(題: str, 問一題) -> str:
    if (整 := _整點後幾分(題, 問一題)):
        return 整
    if not (兩 := re.fullmatch('(.+[.]) ((?:How|What|When) [^?]*\\?)', re.sub('\\s+', ' ', 題.strip()))):
        return ''
    身, 問 = (兩[1], 兩[2])
    _鐘 = '(?:\\d{1,2}(?::\\d\\d(?: ?[ap]\\.?m\\.?)?| ?[ap]\\.?m\\.?)|noon|midnight)'
    起 = re.findall(f'(?i)\\b(?:starts?|started|begins?|began) at ({_鐘})', 身)
    排 = re.findall('(?i)\\b(?:scheduled|planned|supposed|set|expected) (?:for|to last|to take|to run) (?:for )?(\\d+) (minute|hour)s?\\b', 身)
    差 = re.findall('(?i)\\b(?:ends?|ended|finish(?:es|ed)?) (\\d+) minutes (early|late)\\b|\\b(?:ends?|ended|finish(?:es|ed)?) (?:early|late) by (\\d+) minutes', 身)
    if len(起) != 1 or len(排) != 1 or len(差) != 1 or (not 差[0][0]) or (len(re.findall('(?<![\\w.:])\\d+', re.sub(_鐘, '', 身))) != 2):
        return ''
    久 = int(排[0][0]) * (60 if 排[0][1] == 'hour' else 1) + (-1 if 差[0][1].lower() == 'early' else 1) * int(差[0][0])
    if 久 <= 0:
        return ''
    if re.match('(?i)how (?:long|many minutes) (?:does|did|is|was) (?:the [a-z]+|it)(?: actually)? (?:last|run|take)\\?$', 問):
        果 = 問一題(f'The event starts at {起[0]} and lasts {久} minutes. What time does the event end?')
        return f"The event starts at {起[0]} and ends at {果['答']}. How many minutes does the event last?" if 果['判'] == '答' else ''
    到 = f'The event starts at {起[0]} and lasts {久} minutes. What time does the event end?'
    if re.match('(?i)(?:what time|when) (?:does|did) (?:the [a-z]+|it)(?: actually)? (?:end|finish)\\?$', 問):
        return 到
    if not (m := re.match(f'(?i)how (?:long|many minutes) before ({_鐘}) (?:does|did) (?:the [a-z]+|it)(?: actually)? (?:end|finish)\\?$', 問)):
        return ''
    果 = 問一題(到)
    return f"The event starts at {果['答']} and ends at {m[1]}. How many minutes does the event last?" if 果['判'] == '答' else ''
