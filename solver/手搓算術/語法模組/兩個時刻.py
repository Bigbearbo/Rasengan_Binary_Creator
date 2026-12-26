# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式
_鐘 = '(?:\\d{1,2}(?::\\d\\d)?(?: ?[ap]\\.?m\\.?)?|noon|midnight)'
_一對 = {'進去': '出來', '睡了': '醒了', '開門': '關門'}

@lru_cache(None)
def _字() -> dict:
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
        for 說法, 向 in sorted(((x, 向) for 向 in (*_一對, *_一對.values()) for x in _字()[向]), key=lambda x: -len(x[0])):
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
    問, 單 = (re.sub('^How many (?:minutes|hours) ', 'How long ', 問), lambda m, 說=單 and 單[1]: 說 or _幾分(m['起'], m['止']))
    if len(身) == 1 and (m := re.fullmatch(f'(?P<誰>\\D+?) from (?P<起>{_鐘}) (?:to|until|till) (?P<止>{_鐘})\\.', 文)):
        詞, q = (m['誰'].split(), re.fullmatch('How long (does|did|do) (?P<誰>(?:the |a )?\\w+) (?P<動>[a-z]+)(?P<後>(?: [a-z]+)*)\\?', 問))
        if q and (i := next((i for i, w in enumerate(詞) if i and _原(w, True) == _原(q['動'])), None)) and _同(' '.join(詞[:i]), q['誰']) and _同(' '.join(詞[i + 1:]), q['後']):
            return f"The event starts at {m['起']} and ends at {m['止']}. How many {單(m)} does the event last?"
        q = re.fullmatch('How long (is|was|are|were) (?P<誰>(?:the )?\\w+)(?P<後>(?: [a-z]+)*)\\?', 問)
        if q and (i := next((i for i, w in enumerate(詞) if i and w in ('is', 'was', 'are', 'were')), None)) and _同(' '.join(詞[:i]), q['誰']) and q['後'] and _同(' '.join(詞[i + 1:]), q['後']):
            return f"The event starts at {m['起']} and ends at {m['止']}. How many {單(m)} does the event last?"
    if (m := re.fullmatch(f'(?:The|An?) (?P<誰>[a-z]+) (?:starts|started|begins|began) at (?P<起>{_鐘})(?:\\.| and| and then) (?:(?:it|the (?P<誰二>[a-z]+)) )?(?:ends|ended|finishes|finished|is over|was over) at (?P<止>{_鐘})\\.', 文, re.I)) and m['誰二'] in (None, m['誰']):
        if (q := re.fullmatch('How long (?:(?:is|was) (?P<甲>it|the [a-z]+)|(?:does|did) (?P<乙>it|the [a-z]+) (?:last|go on|run))\\?', 問)) and (q['甲'] or q['乙']) in ('it', f"the {m['誰']}"):
            return f"How many {單(m)} does the {m['誰']} last?"
    return ''

def _差幾分(鐘: str, 久: str, 後: bool) -> str:
    久 = re.sub('^(?:an?|one) ', '1 ', re.sub('^half an hour$', '30 minutes', 久))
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
    m = re.fullmatch(f'(?P<誰>.+?) (?P<頭>starts|started|begins|began|ends|ended|finishes|finished) at (?P<鐘>{_鐘})\\.?(?: | and )(?:(?P<誰二>it|the [a-z]+) )?(?:lasts|lasted|is|was|takes|took) (?P<久>(?:\\d+|an?|one) (?:minute|hour)s?)(?: long)?\\.', ' '.join(身), re.I)
    q = re.fullmatch('(?:What time|When) (?:does|did|will) (?P<誰>it|the [a-z]+) (?P<動>start|begin|end|finish)\\?', 問)
    if not m or not q or (not _同(m['誰'], m['誰二'] or '')) or (not _同(m['誰'], q['誰'])):
        return ''
    頭 = _原(m['頭'], True) in ('start', 'begin')
    if 頭 == (q['動'] in ('start', 'begin')):
        return ''
    return _差幾分(m['鐘'], m['久'], 頭)

def 照題(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if 問.startswith(('What time ', 'When ')) and (新 := (_早晚幾分(身, 問) or _多久到幾點(身, 問))):
        return 新
    if not 問.startswith('How ') or not 1 <= len(身) <= 2:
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
