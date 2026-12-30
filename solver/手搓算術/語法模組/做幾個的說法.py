# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 數詞
import 詞形
from 基本.查 import 字式
_數 = '(?:\\$?\\d+|' + '|'.join(sorted((w for w in 數詞.整數詞() if w != 'one'), key=len, reverse=True)) + ')'
_每 = f"(?:{字式('每一個')})"
_他 = f"(?:{字式('做事的代名詞')}|(?:[Tt]he|[Aa]n?) [a-z]+|[A-Z][a-z]+)"
_物 = f"(?!(?:which|that|as|the|{字式('比多少')})\\b)[a-z]+" + '(?: (?!(?:can|could|does|do|will|are|is|for|with|from|using|to|in|out|per|each|of|as|that)\\b)[a-z]+)?'

def _大(s: str) -> str:
    return s[:1].upper() + s[1:]

def _單(s: str) -> str:
    return ' '.join([*s.split()[:-1], 詞形.幹(s.split()[-1].lower()) or s.split()[-1]])

def _做(字: str) -> str:
    from 基本.查 import 動作類
    原 = 詞形.動詞原形(字.lower()) or 字.lower()
    return 原 if 動作類(原) in ('做出', '用錢換進來') else ''

def _一個用(句: str):
    s = 句.rstrip('.')
    if (m := re.match(f'^(?P<有>(?P<誰>{_他}) (?:has|have|had) {_數} [a-z]+) (?:and|to|, and) (?P<動>[a-z]+) (?P<做>{_物}) (?:with|using|from) (?P<幾>{_數}) (?P<料>[a-z]+) {_每}$', s)):
        if _做(m['動']):
            return (m['做'], m['幾'], m['料'], [m['有'] + '.'])
    if (m := re.match(f'^(?P<有>(?P<誰>{_他}) (?:has|have|had) {_數} (?P<料>[a-z]+)) and (?:uses?|needs?) (?P<幾>{_數}) (?:of them )?(?:for |to make )(?:{_每}|an?|one) (?P<做>{_物})$', s)):
        return (m['做'], m['幾'], m['料'], [m['有'] + '.'])
    if (m := re.match(f'^{_他} (?P<動>[a-z]+) (?P<做>{_物}) (?:with|using|from|by using) (?P<幾>{_數}) (?P<料>[a-z]+) (?:for |in )?{_每}(?: one)?$', s)) and _做(m['動']):
        return (m['做'], m['幾'], m['料'], [])
    if (m := re.match(f'^{_他} (?:needs?|uses?|requires?) (?P<幾>{_數}) (?P<料>[a-z]+) (?:for )?(?:{_每}|an?|one) (?P<做>{_物})(?: (?:that )?{_他} [a-z]+)?$', s)):
        return (m['做'], m['幾'], m['料'], [])
    if (m := re.match(f'^(?:An?|One|{_每}) (?P<做>{_物}) (?:is|are) (?P<動>[a-z]+) (?:with|from|using|out of) (?P<幾>{_數}) (?P<料>[a-z]+)$', s, re.I)) and _做(m['動']):
        return (m['做'], m['幾'], m['料'], [])
    return None

def _問句(問: str) -> tuple:
    前, 後 = ([], '')
    q = re.sub('^At most, (?=how)', '', 問)
    q = _大(re.sub(',? at (?:the )?most\\?$', '?', q))
    q = re.sub('^(How many) (?:full|complete|whole|entire) (?=[a-z])', '\\1 ', q)
    if (m := re.match('^If (.+?), (how|what)\\b(.+)$', q, re.I)):
        前, q = ([_大(m[1]) + '.'], _大(m[2]) + m[3])
    if (m := re.match('^(.+?),? if (.+)\\?$', q)):
        後, q = (_大(m[2]) + '.', m[1] + '?')
        前.append(後)
    q = re.sub(f"^(?:What is|What's|Find) the (?:greatest|largest|maximum|highest|biggest|most) (?:possible )?(?:number of )?({_物}) (?:that )?({_他}) can ([a-z]+)[?.]$", 'How many \\1 can \\2 \\3?', q)
    q = re.sub(f"^(?:What is|What's|Find) the (?:greatest|largest|maximum|highest|biggest) (?:possible )?number of ({_物}) that can be ([a-z]+)\\b(.*)[?.]$", 'How many \\1 can be \\2\\3?', q)
    材 = f'(?: (?:with|from|using|out of) (?P<全>{_數}) (?P<料>[a-z]+))?'
    if (m := re.match(f'^How many (?:(?P<幾>{_數})-(?P<料二>[a-z]+) )?(?P<做>{_物}) can (?P<誰>{_他}) (?P<動>[a-z]+){材}\\?$', q)):
        return (前, '做幾個', m.groupdict())
    if (m := re.match(f'^How many (?:(?P<幾>{_數})-(?P<料二>[a-z]+) )?(?P<做>{_物}) can be (?P<動>[a-z]+){材}\\?$', q)):
        return (前, '做幾個', {**m.groupdict(), '誰': ''})
    if (m := re.match(f'^How many (?P<做>{_物}) (?:will|can|do|would) (?P<全>{_數}) (?P<料>[a-z]+) (?P<動>[a-z]+)\\?$', q)):
        return (前, '做幾個', {**m.groupdict(), '誰': '', '幾': None})
    if (m := re.match(f'^How many (?P<做>{_物}) (?:does|do|did|will) (?P<誰>{_他}) (?P<動>[a-z]+)\\?$', q)):
        return (前, '真的做幾個', {**m.groupdict(), '幾': None, '全': None})
    if (m := re.match(f'^How (?:many|much) (?P<料>[a-z]+) (?:(?:are|were|is) (?:not used|unused|left(?: ?over)?)|(?:will|would) (?:be (?:unused|left ?over|left)|not be used|remain)|(?:does|will|would) {_他} (?:not use|have left(?: over)?))(?P<完> (?:after|when) .*as many .+)?\\?$', q)):
        return (前, '零頭', {**m.groupdict(), '說了': bool(m['完']) or bool(re.search('used|unused|left ?over|not use\\b', q))})
    if (m := re.match(f'^How many more (?P<料>[a-z]+) (?:does|do|will|would) (?P<誰>{_他}) need(?: to (?P<動>[a-z]+)(?: all)? (?P<個>{_數}) (?P<做>{_物}))?\\?$', q)):
        return (前, '還差', m.groupdict())
    return (前, '', {})
_盡量 = re.compile(f'^(?:With (?P<全>{_數}) (?P<料>[a-z]+), )?(?P<誰>{_他}) (?P<動>[a-z]+) as many (?:(?P<幾>{_數})-(?P<料二>[a-z]+) )?(?P<做>{_物}) as (?:(?:{_他}) can|possible)(?: (?:with|from|using) (?P<全二>{_數}) (?P<料三>[a-z]+))?\\.$')

def _值(字: str) -> int:
    return int(字.lstrip('$')) if 字.lstrip('$').isdigit() else int(數詞.整數詞()[字.lower()])

def _同單位(題: str) -> str:
    from fractions import Fraction as F
    import 換成問的單位
    import 題文正規
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) != 3 or not re.match('How many\\b', 句們[2]) or re.search('\\d', 句們[2]):
        return 題
    有 = re.fullmatch(f'(?P<前>(?:{_他}|There) (?:has|have|had|holds|contains|bought|buys|are|is) )(?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+)(?P<後>(?: of [a-z ]+)?)\\.', 句們[0])
    每 = re.fullmatch(f'(?P<前>{_每} [a-z]+(?: [a-z]+)? [a-z]+ )(?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+)(?P<後>(?: of [a-z ]+)?)\\.', 句們[1], re.I)
    if not 有 or not 每 or 有['u'] == 每['u'] or (有['後'] and 每['後'] and (有['後'] != 每['後'])) or re.search(f"\\b(?:{有['u']}|{每['u']})\\b", 句們[2]):
        return 題
    倍 = 換成問的單位.倍(有['u'], 每['u'])
    if 倍 is None or F(倍) <= 1:
        return 題
    新 = F(有['n']) * F(倍)
    return f"{有['前']}{float(新):g} {每['u']}{有['後']}. {句們[1]} {句們[2]}" if 新 < 10 ** 6 else 題

def 照題(題: str) -> str:
    return _同單位(_照句型(題))

def _是人在做(問: str) -> bool:
    import 螺旋語 as 語
    from 接基本行 import 基本行
    行 = list(基本行(問))
    人 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] in ('人', '動物')}
    return any((n['跟'] in 人 and n['值'].isdigit() for n in 語.取欄(行, '數'))) and any((r['誰'] in 人 and r['角色'] == '主' for r in 語.取欄(行, '角')))

def _照句型(題: str) -> str:
    if not re.search('\\b(?:[Hh]ow (?:many|much)|(?:greatest|largest|maximum|highest|biggest|most) )', 題):
        return 題
    if re.search('\\b(?:into|in|onto) [^.?]*\\bof \\d', 題):
        return 題
    import 題文正規
    import 詞形通用
    複 = lambda w: 詞形通用.生(w, 'n', '複')
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    問 = 句們[-1]
    前, 問法, 欄 = _問句(問)
    做完 = 問法 == '做幾個' and 欄['動'] in ('finish', 'complete')
    if not 問法 or (欄.get('動') and (not _做(欄['動'])) and (not 做完)):
        return 題
    if _是人在做(問):
        return 題
    身, 一個, 盡量, 全, 說的人 = ([], None, None, None, '')
    for s in [*句們[:-1], *前]:
        if (中 := _一個用(s)):
            if 一個:
                return 題
            一個 = 中[:3]
            說的人 = (re.match('([A-Z][a-z]+) (?=[a-z]+ )', s) or [None, ''])[1] if not re.match(f"(?:An?|One|The|If|{_每}|{字式('做事的代名詞')})\\b", s, re.I) else ''
            身 += [*中[3], '<一個>']
        elif (m := _盡量.match(s)) and _做(m['動']):
            盡量 = m
            if m['幾']:
                一個 = (m['做'], m['幾'], 複(m['料二']))
                身.append('<一個>')
            if m['全'] or m['全二']:
                身.insert(0, f"{m['誰']} has {m['全'] or m['全二']} {m['料'] or m['料三']}.")
        elif (m := re.match(f'^(?P<全>{_數}) (?P<料>[a-z]+) (?:are|were) (?:used|needed) to (?P<動>[a-z]+) (?P<做>{_物})\\.$|^An? [a-z]+ of (?P<全二>{_數}) (?P<料二>[a-z]+) (?:is|was) used to (?P<動二>[a-z]+) (?P<做二>{_物})\\.$', s)):
            if not _做(m['動'] or m['動二']):
                return 題
            全 = (m['全'] or m['全二'], m['料'] or m['料二'])
            身.append('<全>')
        elif (m := re.match(f'^There are (?P<全>{_數}) (?P<料>[a-z]+)(?: in an? [a-z]+)?\\.$', s)):
            全 = (m['全'], m['料'])
            身.append('<全>')
        elif (m := re.match(f'^(?P<誰>{_他}) (?:has|have|had) (?P<全>{_數}) (?P<料>[a-z]+) to (?P<動>[a-z]+) (?P<做>{_物})\\.$', s)):
            身.append(f"{m['誰']} has {m['全']} {m['料']}." if _做(m['動']) else s)
        else:
            身.append(s)
    if 欄.get('全'):
        if 全:
            return 題
        全 = (欄['全'], 欄['料'])
        身.insert(0, '<全>')
    if 欄.get('幾'):
        if 一個:
            return 題
        一個 = (欄['做'], 欄['幾'], 複(欄['料二']))
        身.append('<一個>')
    if 問法 == '真的做幾個':
        if not 盡量 or _單(盡量['做']) != _單(欄['做']):
            return 題
        問法 = '做幾個'
    if 說的人 and (not any((re.search(f'\\b{說的人}\\b', s) for s in 身))):
        k = next((k for k, s in enumerate(身) if re.match('(?:He|She|They) ', s)), None)
        if k is not None:
            身[k] = 說的人 + 身[k][身[k].index(' '):]
    錢 = 一個 and _單(一個[2]) in ('dollar', 'cent')
    單價 = ' '.join([*(f"{_大('each')} {_單(一個[0])} {('costs' if 錢 else 'needs')} {一個[1]} {一個[2]}." for _ in (0,))]) if 一個 else ''
    誰 = 欄.get('誰') or ''
    名 = next((m[1] for s in 身 if (m := re.match('^([A-Z][a-z]+|(?:An?|The) [a-z]+) (?:has|have|had) ', s)) and m[1] not in ('There', 'Each', 'Every', 'They', 'She', 'He', 'It')), '')
    if 全:
        人 = 誰 if re.match('[A-Z]', 誰) or 誰.startswith(('the ', 'a ')) else ''
        if not 人 and (不是人 := (re.search('^(?:There|\\d)', 身[0]) and '<全>' not in 身)):
            return 題
        人 = 人 or next((m[1] for s in 句們 for m in [re.match('^([A-Z][a-z]+) (?!are\\b|is\\b)[a-z]+', s)] if m and m[1] not in ('There', 'Each', 'Every', 'They', 'She', 'He', 'It', 'How', 'What', 'With', 'Find', 'One', 'If') and (m[1].lower() not in 數詞.整數詞())), '') or 'the worker'
        身 = [f'{_大(人)} has {全[0]} {全[1]}.' if s == '<全>' else s for s in 身]
        誰 = 人
    身 = [單價 if s == '<一個>' else s for s in 身]
    同 = lambda m: _單(m['做']) == _單(欄['做']) if 欄.get('做') else _單(m['料']) == _單(欄['料'])
    身 = [f"Each {m['做']} needs {m['幾']} {m['料']}." if (m := re.match(f'^(?:(?P<每>{_每})|An?|One) (?P<做>{_物}) (?:has|gets|contains|requires|takes) (?P<幾>{_數}) (?P<料>[a-z]+)\\.$', s, re.I)) and 同(m) and (m['每'] or 欄.get('做')) else s for s in 身]
    有用 = any((re.match(f'^(?:{_每}|An?|One) {_物} (?:needs|uses|costs|takes|requires) {_數}(?: [a-z]+)?\\.$|^[A-Z][a-z]+ cost {_數}(?: [a-z]+)? {_每}\\.$|^It takes {_數} [a-z]+ to ', s, re.I) for s in 身))
    if 問法 == '做幾個':
        if 做完 and (not 有用):
            return 題
        動 = _做(欄['動']) or 'make'
        if not 誰:
            誰 = 名 and re.sub('^An?\\b', 'the', 名)
            if not 誰:
                return 題
        新 = [*身, f"How many {欄['做']} can {(誰[0].lower() + 誰[1:] if re.match('(?:The|An?) ', 誰) else 誰)} {動}?"]
    elif 問法 == '零頭':
        if sum((re.match(f'^{_他} (?:has|have|had) {_數} ', s) is not None for s in 身)) > 1:
            return 題
        if not 有用 or not (盡量 or 欄['說了']) or any((re.match(f'^{_他} (?:made|makes|bought|buys) {_數}\\b', s) for s in 身)):
            return 題
        if 問.endswith('left over?') and (not 盡量) and (not 欄['完']) and (not 一個):
            return 題
        料 = 一個[2] if 欄['料'] == 'money' and 一個 else 'dollars' if 欄['料'] == 'money' else 欄['料']
        新 = [*身, f'How many {料} will be left over?']
    else:
        要 = next((m for s in 身 if (m := re.match(f'^{_他} (?:wants?|plans?|needs?|would like|hopes?) to (?P<動>[a-z]+) (?P<個>{_數}) (?P<做>{_物})\\.$', s))), None)
        個, 做 = (欄['個'], 欄['做']) if 欄.get('個') else (要['個'], 要['做']) if 要 else (None, None)
        用 = [(s, m) for s in 身 if (m := re.match(f'^(?:{_每}|An?|One) (?P<做>{_物}) (?:needs|uses|takes|requires|costs) (?P<幾>{_數}) (?P<料>[a-z]+)\\.$', s, re.I))]
        有 = [s for s in 身 if re.match(f"^{_他} (?:already |only )?(?:has|have|had) (?:already |only )?{_數} {欄['料']}\\.$", s)]
        if not 個 or len(用) != 1 or len(有) != 1 or (_單(用[0][1]['做']) != _單(做)) or (_單(用[0][1]['料']) != _單(欄['料'])) or (len(身) != 2 + (要 is not None)):
            return 題
        人 = re.match(f'^({_他})', 有[0])[1]
        if 要 and re.match('(?:He|She|They)$', 人) and ((名二 := re.match('[A-Z][a-z]+(?= )', 要[0])[0]) not in ('He', 'She', 'They')):
            有[0], 人 = (名二 + 有[0][len(人):], 名二)
        新 = [有[0], f"{人} needs {_值(個) * _值(用[0][1]['幾'])} {欄['料']}.", f"How many more {欄['料']} does {人} need?"]
    新 = ' '.join(新)
    return 題 if 新 == ' '.join(句們) else 新
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(照題(q))
