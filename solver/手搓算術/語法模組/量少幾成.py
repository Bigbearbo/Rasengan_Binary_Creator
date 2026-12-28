# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 數詞
_表 = json.loads((Path(__file__).resolve().parent / '量少幾成.json').read_text(encoding='utf-8'))
_現在問, _非現在, _不清 = (re.compile(_表[k], re.I) for k in ('現在問', '不是問現在', '不清'))
_倒敘 = re.compile(_表['倒敘'], re.I)
_英分, _英數 = (數詞.分數值, {**數詞.冠, **數詞.一到(9)})
_幾份 = f'{數詞.串(_英數)}[ -]{數詞.串(_英分)}s?'
_成 = f'(?:\\d+(?:\\.\\d+)?(?: ?%| percent)|\\d+/\\d+|{_幾份}|half)'
_分單 = re.compile(f'\\bby (?:\\d+/\\d+|{_幾份}|half)(?=[.,?!]|$| (?:on|in|at|after|during|over|and|then|because|due|when|by|overnight|today|yesterday|this|last|the next)\\b)', re.I)
_尾 = '(?: (?:on|in|at|after|during|over|for|to|overnight|today|yesterday|this|last|because|due|from)\\b[^.%\\d$]*?)?'
_頭 = '^(?:(?:Then|Later|Next|Afterwards?|After that|First|Overnight|The next day|During the [a-z]+|In the [a-z]+|On [A-Z][a-z]+|(?:That|This) [a-z]+|By [a-z]+),? )?(?:then )?'
_虛 = set('the its his her their this that then later next after during overnight over from into with and but has have had been was were are now also suddenly slowly quickly soon today once when'.split())

def 幾成的值(s: str) -> F:
    return _值(s)

def _值(s: str) -> F:
    s = s.lower().replace('-', ' ').strip()
    if (m := re.match('(\\d+(?:\\.\\d+)?)(?: ?%| percent)', s)):
        return F(m[1]) / 100
    if '/' in s:
        return F(s)
    詞 = s.split()
    return F(1, 2) if 詞 == ['half'] else _英數[詞[0]] * _英分[re.sub('s$', '', 詞[1])]

def _單(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

@lru_cache(maxsize=None)
def _動(*名) -> str:
    import 概念詞
    出 = set()
    for v in (v for k in 名 for v in _表[k]):
        頭, _, 尾 = v.partition(' ')
        不規則 = {'fall': ['fell', 'fallen'], 'grow': ['grew', 'grown'], 'rise': ['rose', 'risen'], 'shrink': ['shrank', 'shrunk'], 'sink': ['sank', 'sunk'], 'go': ['goes', 'went', 'gone'], 'come': ['came'], 'cut': ['cuts'], 'drop': ['dropped'], 'leave': ['left'], 'break': ['broke'], 'run': ['ran'], 'fly': ['flew', 'flies'], 'tear': ['tore']}.get(頭, [])
        for w in {頭, *概念詞.詞形(頭), *不規則}:
            出.add(f'{w} {尾}'.strip())
    return '(?:' + '|'.join(sorted(map(re.escape, 出), key=len, reverse=True)) + ')'

def _起始(s: str):
    數 = list(re.finditer('(?<![\\d./])\\d+(?:\\.\\d+)?(?![\\d/%]|\\.\\d)', s))
    if len(數) != 1 or re.search('-\\d', s) or re.search(_成, s) or (not re.search('\\b(?:is|are|was|were|has|have|had|contains?|contained|holds?|held|costs?|weighs?|weighed|starts? with|started with|begins? with|began with|owns?|owned|there (?:is|are|was|were))\\b', s, re.I)):
        return None
    m = 數[0]
    人 = re.match('([A-Z][a-z]+) ', s)
    人 = 人[1] if 人 and 人[1] not in ('The', 'A', 'An', 'There', 'His', 'Her', 'Their', 'Its', 'My', 'Our', 'In', 'On', 'At', 'It', 'He', 'She', 'They') else None
    return {'N': F(m[0]), '起': m.start(), '訖': m.end(), '錢': s[m.start() - 1:m.start()] == '$' or re.match(' dollars?\\b', s[m.end():]) is not None, '詞': {_單(w) for w in re.findall('[a-z]+', s.lower())}, '後': [_單(w) for w in re.findall('[a-z]+', s[m.end():].lower())[:5]], '人': 人, '句': s}

def _是它(名: str, 起: dict, 曾變: bool) -> bool:
    名 = re.sub('\\b(?:initial|original|starting|total|whole|entire|remaining|rest of the)\\b ?', '', 名.lower()).strip()
    if 名 in ('it', 'them', 'this', 'that'):
        return True
    詞 = [w for w in re.findall('[a-z]+', re.sub(' (?:in|on|at|from) (?:the|his|her|their|its|this|that) [a-z ]+$', '', 名)) if w not in ('the', 'his', 'her', 'their', 'its', 'this', 'that', 'these', 'those', 'of', 'a')]
    if not 詞:
        return False
    if 詞[0] in ('amount', 'volume', 'level', 'quantity', 'number', 'total') and len(詞) > 1:
        詞 = 詞[1:]
    elif len(詞) == 1 and 詞[0] in ('amount', 'volume', 'level', 'quantity', 'number'):
        return True
    類 = _表['量名'].get(詞[-1])
    if 類 == '錢':
        return 起['錢']
    if 起['錢']:
        return False
    if 類 == '人':
        return bool({_單(w) for w in _表['人']} & set(起['後'][:2]))
    if 類 == '長':
        return 'long' in 起['句']
    if 類 == '重':
        return bool(re.search('\\bweigh', 起['句']))
    if 類 == '件':
        return 起['人'] is not None and len(詞) <= 2
    if _單(詞[-1]) in 起['後']:
        return all((_單(w) in 起['詞'] for w in 詞))
    return bool(re.search('\\blong\\b', 起['句'])) and _單(詞[-1]) in 起['詞']

def _讀變(s: str, 起: dict, 曾變: bool):
    身 = s.rstrip('.! ')
    升降 = _動('降', '升')
    身 = re.sub(f"\\b(?:is|was|are|were|has been|gets?|got) (?P<v>{_動('使降', '使升')}) by\\b", lambda m: ('decreases' if re.fullmatch(_動('使降'), m['v']) else 'increases') + ' by', 身)
    段們 = re.split(',? and (?=(?:then )?by )|, then (?=by )', 身)
    if (m := re.match(_頭 + f"(?P<名>[A-Za-z][A-Za-z' ]*?) (?P<動>{升降}) by (?P<q>{_成})(?: of (?:its|the) (?P<基>[a-z ]+?))?{_尾}$", 段們[0])):
        if not _是它(m['名'], 起, 曾變):
            return None
        if m['基'] and (not re.search('\\b(?:original|initial|size|amount|price|value|number|volume|weight|length|total)\\b', m['基'])) and (not _是它('the ' + m['基'], 起, 曾變)):
            return None
        向 = -1 if re.fullmatch(_動('降'), m['動'], re.I) else 1
        出 = [(向, _值(m['q']), '原' if re.search('original|initial', m['基'] or '') else '剩')]
        for p in 段們[1:]:
            k = re.match(f'(?:then )?by (?P<q>{_成}){_尾}$', p)
            if not k:
                return None
            出.append((向, _值(k['q']), '剩'))
        return 出
    if (m := re.match(_頭 + f"(?P<名>[A-Za-z][A-Za-z' ]*?) (?P<動>{升降}) by (?P<元>\\$)?(?P<n>\\d+(?:\\.\\d+)?(?:/\\d+)?)(?: (?P<單>[a-z]+))?{_尾}$", 身)):
        if not _是它(m['名'], 起, 曾變) or not (起['錢'] if m['元'] or m['單'] in ('dollars', 'dollar') else m['單'] and 起['後'] and (_單(m['單']) == 起['後'][0])):
            return None
        return [(-1 if re.fullmatch(_動('降'), m['動'], re.I) else 1, F(m['n']), '個')]
    if (m := re.match(_頭 + f"(?P<誰>[A-Z][a-z]+|[Tt]he [a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Ii]t) (?P<動>{_動('使降', '使升')}) (?P<名>[a-z' ]+?) by (?P<q>{_成}){_尾}$", 身)):
        if not _是它(m['名'], 起, 曾變):
            return None
        return [(-1 if re.fullmatch(_動('使降'), m['動']) else 1, _值(m['q']), '剩')]
    物 = '(?P<{}>(?:the|his|her|their|its|this|that) [a-z ]+?|it|them|the rest|what (?:is|was) left)'
    if (m := re.match(_頭 + f"(?P<q>{_成}) of {物.format('名')} (?:is |are |was |were |has |have )?{_動('自己跑掉', '拿走')}(?: (?:out|away|off))?{_尾}$", 身[0].lower() + 身[1:] if re.match('[A-Z][a-z]+ (?:half|third|quarter|fifth|of)|Half', 身) else 身)):
        return _拿(m['q'], m['名'], 起, 曾變)
    if (m := re.match(_頭 + f"(?P<誰>[A-Z][a-z]+|[Tt]he [a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Ii]t) (?P<動>{_動('拿走')}) (?P<q>{_成}) of {物.format('名')}{_尾}(?:,? and (?:then )?(?:{_動('拿走')} )?(?P<q2>{_成}) of {物.format('名2')}{_尾})?$", 身)):
        誰 = m['誰']
        if 起['人'] and 誰[0].isupper() and (誰 not in ('He', 'She', 'They', 'It', 起['人'])):
            return None
        甲 = _拿(m['q'], m['名'], 起, 曾變)
        if not 甲 or not m['q2']:
            return 甲
        剩 = re.search('\\b(?:remaining|rest|left)\\b', m['名2'])
        if not 剩 and (not _是它(m['名2'], 起, 曾變)):
            return None
        if 剩 and (not re.search('rest|left', m['名2'])) and (not _是它(m['名2'], 起, 曾變)):
            return None
        return 甲 + [(-1, _值(m['q2']), '剩' if 剩 else '原')]
    return None

def _拿(q: str, 名: str, 起: dict, 曾變: bool):
    剩 = re.search('\\b(?:remaining|rest|left)\\b', 名)
    原 = re.search('\\b(?:initial|original|starting)\\b', 名)
    if not re.search('\\brest$|\\bleft$', 名) and (not _是它(名, 起, 曾變)):
        return None
    if 剩 and (not 曾變):
        return None
    if 曾變 and (not 剩) and (not 原):
        return None
    return [(-1, _值(q), '剩' if 剩 else '原')]

def _就地(題: str):
    import 題文正規
    題 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題.strip())
    句們 = [s.strip() for s in 題文正規.切句(題)]
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    for i, s in enumerate(句們[:-2]):
        起 = _起始(s)
        if not 起:
            if re.search('\\d', s):
                return None
            continue
        j, 值, 原, 變了, 說 = (i + 1, 起['N'], 起['N'], False, [])
        跳 = []
        while j < len(句們) - 1:
            if _不清.search(句們[j]) or _倒敘.search(句們[j]):
                break
            變 = _讀變(句們[j], 起, 變了)
            if not 變:
                if not 變了 and (not re.search('\\d', 句們[j])) and (not re.search(_成, 句們[j])):
                    import 每句出事實
                    if any((w in 每句出事實._方向() for w in re.findall('[a-z]+', 句們[j]))):
                        return None
                    跳.append(j)
                    j += 1
                    continue
                break
            if len(re.findall(f'\\b{_成}(?![a-z])|(?<!\\d)\\d+(?:\\.\\d+)?%', 句們[j], re.I)) > sum((x[2] != '個' for x in 變)):
                return None
            for 向, q, 基 in 變:
                if 基 == '個':
                    值 += 向 * q
                    說.append(f"{('少' if 向 < 0 else '多')} {q}")
                    continue
                if not 0 < q or (向 < 0 and q > 1):
                    return None
                值 += 向 * q * (原 if 基 == '原' else 值)
                說.append(f"{('少' if 向 < 0 else '多')} {q}（{('原來' if 基 == '原' else '當時')}的）")
            變了 = True
            j += 1
        if not 變了 or 值 < 0 or any((_倒敘.search(x) for x in 句們[i:])):
            return None
        if any((re.search('\\b(?:original|initial|starting|first)\\b', x) for x in 句們[j:])):
            return None
        if any((re.search(f'\\b{_成}', x) and (not re.search('\\b(?:remaining|rest|left|them)\\b', x)) for x in 句們[j:-1])):
            return None
        import 共用線
        新 = s[:起['起']] + 共用線._寫(值) + s[起['訖']:]
        return (句們[:i] + [新] + [句們[k] for k in 跳] + 句們[j:], 值, 起, '、'.join(說))
    return None
_實 = '(?:the |a |an |its |his |her |their |each |every )?'

def 別的在變(題: str) -> str | None:
    句們 = [s for s in re.split('(?<=[.?!]) ', re.sub('\\s+', ' ', 題.strip())) if s]
    動 = f"(?:(?:is|are|was|were|has been|have been|has|had) )?(?:{_動('降', '升', '使降', '使升')})"
    for i, s in enumerate(句們[:-1]):
        m = re.search(f"(?P<名>[A-Za-z][A-Za-z' -]*?) {動} (?:by )?(?P<q>{_成})(?![\\w/])", s, re.I)
        if not m or not i or len(re.findall(f'\\bby {_成}', s, re.I)) > 1 or re.search('\\bfrom\\b[^.]*\\d', s[m.end():]):
            continue
        別處 = {_單(w) for w in re.findall('[a-z]+', ' '.join(句們[:i] + 句們[i + 1:]).lower())}
        有錢 = re.search('\\$|\\bdollars?\\b|\\bcents?\\b', 題) is not None
        名 = re.sub('^.*?(?:, |\\b(?:and|but|then|while|when|if|after|because) )(?=\\S)', '', re.sub('(?: (?:then|now|also|later|suddenly|soon))+$', '', m['名'].lower()))
        沒提過 = lambda x: not any((_單(w) in 別處 for w in x.split() if w not in _虛))
        if (k := re.fullmatch(f'{_實}(?:[a-z]+ )?(?P<量>[a-z]+) of {_實}(?P<物>[a-z]+(?: [a-z]+)?)(?: (?:that |which )?(?:he|she|they|it|[a-z]+) (?:wants|likes|needs|uses|sells?|buys?))?', 名)):
            if 沒提過(k['物']):
                return s
        elif (k := re.fullmatch(f"{_實}(?P<主>[a-z]+)'s? (?P<量>[a-z]+(?: [a-z]+)?)", 名)):
            if 沒提過(k['主']) and k['主'] not in _表['賣的人'] or (' ' in k['量'] and 沒提過(k['量']) and (k['量'].split()[-1] not in _表['量名'])):
                return s
        類 = _表['量名'].get(名.split(' of ')[0].split()[-1])
        if re.match(_實 + 'number of ', 名) and 有錢 and (not re.search('(?<![$\\d.,])\\d', ' '.join(句們[:i]))):
            return s
        if 類 == '錢' and (not 有錢) or (類 in ('長', '重') and 有錢 and (not re.search('(?<![$\\d.,])\\d', ' '.join(句們[:i])))):
            return s
    return None

def 查(題: str, r: dict, 解) -> str | None:
    if r.get('判') != '答' or not (句 := 別的在變(題)):
        return None
    少 = 解(re.sub('\\s+', ' ', 題.strip()).replace(句, '').replace('  ', ' ')) or {}
    if 少.get('判') == '答' and str(少.get('答')) == str(r.get('答')):
        return None
    return f'【出口】變的是別的東西，不能算到問的量上：{句}'
_長重 = {'meter', 'centimeter', 'millimeter', 'kilometer', 'inch', 'foot', 'feet', 'yard', 'mile', 'liter', 'milliliter', 'gallon', 'gram', 'kilogram', 'pound', 'ounce', 'cup', 'quart', 'ton'}

def 到幾成(題: str) -> str:

    def 換(m):
        成 = _值(m['q'])
        降 = re.fullmatch(_動('降', '使降'), m['動'], re.I)
        if not 成 or 成 == 1 or (成 < 1) != bool(降):
            return m[0]
        差 = abs(1 - 成)
        return f"{m['動']}{m['中']} by {(f'{float(差 * 100):g}%' if re.search('%|percent', m['q']) else 差)}"
    return re.sub(f"(?i)\\b(?P<動>{_動('降', '升', '使降', '使升')})(?P<中>(?: (?:his|her|the|its|their) [a-z ]+?)?) to (?:only |just )?(?P<q>{_成})(?: of (?:that|it|what (?:it|they) (?:was|were)|(?:(?:its|their|the|that) )(?:(?:original|initial|former|previous|starting|old|full) )?(?:amount|number|price|value|size|length|weight|level|cost|total|volume|height)))?(?=[.,])", 換, 題)

def _認字(題: str):
    字 = _表['認字']
    題 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', 題.strip()))
    低 = 題.lower()
    if not 低.endswith('?') or re.search(字['不碰'], 低):
        return None
    成們 = [m for m in re.finditer(f'(?<![\\w./-]){_成}(?![\\w/])', 低) if m[0] != 'half' or re.match(' (?:of|less|off)\\b', 低[m.end():])]
    數們 = [m for m in re.finditer('(?<![\\w./])\\d+(?:\\.\\d+)?(?![\\d/%]|\\.\\d| percent)', 低) if not any((c.start() <= m.start() < c.end() for c in 成們))]
    if len(成們) != 1 or len(數們) != 1:
        return None
    成, 數 = (成們[0], 數們[0])
    if re.search(字['還有別的'] + '|\\d/\\d', 低[:成.start()] + ' ' + 低[成.end():]):
        return None
    if (k := re.match(' ([a-z]+)', 低[成.end():])) and '%' not in 成[0] and ('percent' not in 成[0]) and (_單(k[1]) in _長重):
        return None
    if re.search('^ [a-z]+ (?:deep|tall|high|wide|thick)\\b', 低[數.end():]):
        return None
    問起 = max(低.rfind('. '), 低.rfind(', how '), 低.rfind(', what ')) + 2
    if 低[問起:].startswith('ow ') or 低[問起:].startswith('hat '):
        問起 -= 1
    問 = 低[問起:].strip(' ,')
    問 = re.split('(?=\\b(?:how|what)\\b)', 問)[-1]
    if 數.start() >= 問起 and 'how' not in 低[數.end():] and ('what' not in 低[數.end():]) or not (_現在問.search(問) or re.search('\\b(?:contain|contains|hold|holds|is (?:in|it))\\b', 問)) or _非現在.search(re.sub('\\bused? to\\b', '', 問)):
        return None
    if 數.start() < 成.start():
        if any((re.search(f'\\b{w}\\b', 低[數.end():成.start()].split('. ')[-1]) for w in 字['先後反'])) and '. ' not in 低[數.end():成.start()]:
            return None
        if '. ' in 低[數.end():成.start()] and re.search('\\b(?:now|currently|today)\\b', 低[低.rfind('. ', 0, 數.start()) + 1:數.start()]):
            return None
    elif not re.fullmatch(" of (?:a|an|the|his|her|their|[a-z]+'s) \\$?", 低[成.end():數.start()]):
        return None
    左 = max((低.rfind(x, 0, 成.start()) + len(x) for x in ('. ', '? ', ', but ', ', and ', ' and ', '; '))) if any((低.rfind(x, 0, 成.start()) >= 0 for x in ('. ', '? ', ', but ', ', and ', ' and ', '; '))) else 0
    右 = min([x for x in (低.find('. ', 成.end()), 低.find(', how', 成.end()), 低.find(', what', 成.end())) if x >= 0] or [len(低)])
    if (k := re.match('(?:over|during|in|on|by|after|at|within) [^,.]*, ', 低[左:成.start()])):
        if not re.search('\\d', k[0]):
            左 += k.end()
    段 = 低[左:右]
    if re.search('\\bto (?:only |just )?$', 低[左:成.start()]):
        return None
    if re.search('\\b(?:will|shall)\\b', 段) and re.search('\\bnow\\b|\\bcurrently\\b', 問):
        return None
    少 = re.search(f"\\b{_動('降', '使降', '自己跑掉', '拿走')}\\b", 段) or any((re.search(f'\\b{re.escape(w)}\\b', 段) for w in 字['少']))
    多 = re.search(f"\\b{_動('升', '使升')}\\b", 段) or any((re.search(f'\\b{re.escape(w)}\\b', 段) for w in 字['多']))
    if bool(少) == bool(多):
        return None
    數句 = 低[低.rfind('. ', 0, 數.start()) + 2 if '. ' in 低[:數.start()] else 0:]
    數句詞 = {_單(w) for w in re.findall('[a-z]+', re.split('[.?!] ', 數句)[0])}
    錢數 = 低[數.start() - 1] == '$' or re.match(' dollars?\\b', 低[數.end():]) is not None
    if (k := re.search(f"\\b{_動('降', '升')}\\b", 低[左:成.start()])) and '%' not in 低[左:左 + k.start()]:
        前詞 = [w for w in re.findall('[a-z]+', 低[左:左 + k.start()]) if len(w) > 2 and w not in _虛 and (w not in 字['可當背景']) and (w not in _表['量名'])]
        if any((_單(w) not in 數句詞 and (not set(_表['換個名字'].get(w, [])) & 數句詞) for w in 前詞)):
            return None
    if any((_單(w) not in 數句詞 for w in re.findall('\\b(?:amount|volume|level|quantity|number|price|cost|weight|length|value|supply) of (?:the |its |his |her |their )?([a-z]+)', 低[左:成.start()]))):
        return None
    if not 錢數 and any((_表['量名'].get(w) == '錢' for w in re.findall('\\b([a-z]+) (?:of [a-z ]+)?(?=' + _動('降', '升', '使降', '使升') + '\\b)', 低[左:成.start()]))):
        return None
    if re.search('\\b(?:second|third|other|another|different)\\b', 段):
        return None
    if (k := re.match('(?: ?%| percent)? of (?:the |this |that )?([a-z]+)', 低[成.end():])) and re.match(' [a-z]+(?:[.,;?!]| (?!of\\b))', 低[數.end():]) and _單位([_單(w) for w in re.findall('[a-z]+', 低[數.end():])[:1]]) and (_單(k[1]) not in 數句詞) and (k[1] not in _表['量名']) and (k[1] not in ('it', 'this', 'that', 'total', 'amount')) and (k[1] not in _表['裝在裡面的']):
        return None
    if (k := re.search('\\b(?:does|do|did|will) (?:the |a )?([a-z]+) (?:still |now )?(?:have|own|keep)\\b', 問)) and k[1] not in ('he', 'she', 'they', 'it', 'we', 'you', 'i') and (_單(k[1]) not in 數句詞):
        return None
    拿 = re.search(f"\\b{_動('拿走')} $", 低[左:成.start()]) and (not re.search(f"\\b{_動('降', '升')} by", 段))
    if 拿 and (k := re.match("(?: ?%| percent)? of (his|her|their|its|[a-z]+'s) ([a-z]+)", 低[成.end():])) and (_單(k[2]) not in 數句詞) and (k[2] not in _表['量名']):
        return None
    for 名 in [] if 拿 else re.findall("\\b(?:the|an?|his|her|its|their|[a-z]+'s) (?:[a-z]+'s )?([a-z]+(?: [a-z]+)?)", 低[左:成.start()]):
        詞 = [w for w in map(_單, 名.split()) if w not in ('cost', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'now', 'be', 'contain', 'hold', 'sell', 'get')]
        量 = next((_表['量名'][w] for w in 名.split() if w in _表['量名']), None)
        實 = [w for w in 詞 if w not in {_單(x) for x in 字['可當背景']} and w not in {_單(x) for x in _表['量名']}]
        if set(詞) & {'second', 'first', 'third', 'other'} or not (set(實) & 數句詞 if 實 else 詞 == [] or 量 is None or (量 == '錢') == 錢數):
            return None
    人 = {w for w in re.findall("\\b([A-Z][a-z]+)(?='s| [a-z]+)", 題) if w.lower() not in ('a', 'an', 'the', 'there', 'how', 'what', 'after', 'it', 'he', 'she', 'they', 'his', 'her', 'its', 'their', 'then', 'if', 'one', 'two', 'three', 'half', 'overnight', 'of', 'in', 'on', 'with', 'when', 'today', 'now') and re.search(f"\\b{w}(?:'s)? (?:has|had|[a-z]+(?:s|ed))\\b|[a-z,] {w}\\b", 題)}
    if len(人) > 1:
        return None
    錢 = 低[數.start() - 1] == '$' or re.match(' dollars?\\b', 低[數.end():]) is not None
    後 = [_單(w) for w in re.findall('[a-z]+', re.split('[.?!,;]', 低[數.end():成.start() if 數.end() < 成.start() < 數.end() + 60 else 數.end() + 60])[0])[:6]]
    if (m := re.match("(?: ?%| percent)? of (?:the |his |her |their |its |this |that |a |an |[a-z]+'s )?(?:total |whole )?([a-z]+)", 低[成.end():])):
        名 = _單(m[1])
        if m[1] in ('the', 'his', 'her', 'their') and 0 <= 數.start() - 成.end() < 25 or (_單位(後) and 'of' not in 後 and (not ((k := re.search('\\bhow (?:many [a-z]+ of|much) ([a-z]+)', 問)) and _單(k[1]) != 名))):
            pass
        elif m[1] not in ('which', 'whom', 'it', 'them', 'this', 'that', 'money', 'amount', 'price', 'length', 'population', 'supply', 'volume') and 名 not in 後 and (not (名 in {_單(w) for w in re.findall('[a-z]+', 低[:數.start()])} and _單位(後))):
            return None
        if 錢 and m[1] not in ('it', 'this', 'that', 'money', 'price', 'amount'):
            return None
    問詞 = [_單(w) for w in re.findall('[a-z]+', 問)]
    if 錢:
        if not re.search('\\b(?:costs?|price|money|dollars?|pay|worth)\\b', 問):
            return None
        if (k := re.search('\\b(?:does|is|did|will) (?:the|a|an|his|her) (?:new |sale )?(?:price of (?:the |a )?)?([a-z]+)', 問)) and k[1] not in ('price', 'cost', 'new') and (_單(k[1]) not in {_單(w) for w in re.findall('[a-z]+', 低[:問起])}):
            return None
        if not re.search('\\b(?:costs?|price|money|dollars?|sells?|marked|worth|off|discount(?:ed)?|spends?|spent|cheaper)\\b', 段):
            return None
    elif _單位(後) and (k := re.search('\\bhow much (?:of the )?([a-z]+)', 問)) and (_單(k[1]) in 後[1:] or (len(後) < 2 and re.search(f' of the {k[1]}\\b', 段))):
        pass
    elif not 後 or not (後[0] in 問詞 or (re.search('\\b(?:how long|what is the (?:new )?length)\\b', 問) and 'long' in 低)):
        return None
    elif (件 := re.search('\\bhow many ([a-z]+) of ([a-z]+)', 問)):
        if _單(件[2]) not in {_單(w) for w in re.findall('[a-z]+', 低[:問起])}:
            return None
    T, q = (F(數[0]), _值(成[0]))
    if not 0 < q or (少 and q >= 1):
        return None
    值 = T * (1 - q if 少 else 1 + q)
    if not 錢 and (not _單位(後)) and (值.denominator != 1):
        return None
    return (T, 值, f"{('少' if 少 else '多')} {q}")

def _單位(後: list) -> bool:
    return bool(後) and 後[0] in _長重

def 漏了幾成(題: str, r: dict):
    if r.get('判') != '答' or not (得 := _認字(題)):
        return None
    try:
        沒動 = F(str(r['答'])) == 得[0]
    except (ValueError, ZeroDivisionError):
        return None
    import 共用線
    註 = f'{共用線._寫(得[0])} {得[2]} → {共用線._寫(得[1])}'
    return 共用線._成({'判': '答', '類': '答', '因': '', '表': 註}, 得[1], '量少幾成', 註) if 沒動 else None

def 接(題: str, 解, 因: str=''):
    倒進 = re.search('(?i)\\binto (?:an?|the|another) (?:(?:empty|new|second|large|small|other) )?([a-z]+)\\b', 題)
    if 倒進 and re.search(f'(?i)\\b(?:in|inside) (?:the|that) (?:\\w+ )?{倒進[1]}\\b', re.split('(?<=[.?!]) ', 題)[-1]):
        return None
    if (r := _逐件(題, 解, 因)):
        return r
    if 因.startswith(('【條件不足】', '【份與整體】', '【規則守門】')) and '拿走的那筆沒接上' not in 因 or not (得 := _認字(題)):
        return None
    import 共用線
    T, 值, 說 = 得
    註 = f'{共用線._寫(T)} {說} → {共用線._寫(值)}'
    return 共用線._成({'判': '答', '類': '答', '因': '', '表': 註}, 值, '量少幾成', 註)

def _逐件(題: str, 解, 因: str=''):
    if 因.startswith(('【條件不足】', '【份與整體】')):
        return None
    import 共用線
    得 = _就地(題)
    if not 得:
        return None
    句們, 值, 起, 說 = 得
    問 = 句們[-1]
    單 = 起['後'][0] if 起['後'] else ''
    if not 起['錢'] and 單 not in _長重 and (值.denominator != 1):
        return None
    直 = not any((re.search('\\d', s) for s in 句們[1:-1])) and len(句們) == 2
    if 直 and (not _現在問.search(問) and (not re.search('\\b(?:is|are) (?:in|there)\\b', 問)) or _非現在.search(問)):
        return None
    if not 直 and (not re.search(_表['後面可問'], 問) or _非現在.search(re.sub('\\b(?:more|used?)\\b', '', 問))):
        return None
    r = 解(' '.join(句們)) or {}
    註 = f"{共用線._寫(起['N'])} {說} → {共用線._寫(值)}"
    if r.get('判') == '答':
        if 直 and F(str(r['答'])) != 值:
            return None
        return dict(r, 來源=f"量少幾成：{註}｜{r.get('來源') or ''}", 表=f"{r.get('表') or ''}\n# 量少幾成：{註}")
    if not 直:
        return None
    問詞 = {_單(w) for w in re.findall('[a-z]+', 問.lower())}
    錢問 = re.search('\\b(?:money|dollars?|cost|price)\\b|^How much (?:does|do|is|did)\\b', 問) is not None
    if 起['錢'] and 錢問 or (not 起['錢'] and 單 in 問詞) or (re.search('\\blong\\b', 起['句']) and re.match('How long\\b|What is the (?:new )?length\\b', 問)):
        return 共用線._成(r, 值, '量少幾成', 註)
    return None

def 先看(題: str, 解):
    句們 = re.split('(?<=[.?!]) ', 題)
    if not any((_分單.search(s) and re.search(f"\\b{_動('降', '升', '使降', '使升')}\\b[^.]*\\bby\\b", s) for s in 句們)):
        return None
    return 接(題, 解) or {'判': '拒', '答': None, '因': '【漏讀】by 幾分之幾沒帶單位，是少（多）幾成，接不上是誰的幾成', '表': '', '類': '漏讀', '來源': '量少幾成'}
自測例 = [('A tank contains 500 liters of water. The amount of water drops by 1/5. How many liters of water are left?', '400'), ('A tank contains 500 liters of water. The amount of water decreases by 10%. Then it decreases by 20%. How many liters of water remain?', '360'), ('A shirt costs $40. The price drops by 1/5. How much does the shirt cost now?', '32'), ('A rope is 48 meters long. Jack uses 3/8 of the rope. How many meters of rope remain?', '30'), ('John has 120 dollars. He spends 25% of his money on food and 30% of his initial money on books. How much money does John have left?', '54'), ('John has 120 dollars. He spends half of his money on food and a third of the remaining money on books. How much money does John have left?', '40'), ('A pond has 60 fish. The number of fish increases by a quarter. How many fish are there now?', '75'), ('A tank contains 500 liters of water. The amount of water drops by 1/5. How much water did the tank lose?', None), ('Ann has 60 stamps. Ben uses 1/4 of the stamps. How many stamps does Ann have left?', None), ('Ann has 60 stamps. She uses 1/4 of the stamps. She uses 1/3 of the stamps. How many stamps are left?', None), ('A bag has 30 apples. 1/4 of the apples rot. How many apples are left?', None), ('The temperature was -6 degrees. The temperature rose by 11 degrees. What is the temperature now?', None)]
自測別的 = [('Lia has $80. The price of milk increases by 10%. How much money does Lia have now?', True), ("A phone costs $200. The phone's battery life drops by 10%. How much does the phone cost now?", True), ("A van holds 12 boxes. The driver's pay drops by 50%. How many boxes does the van hold now?", True), ('A bag of milk costs $5. The price of milk increases by 10%. How much does a bag of milk cost now?', False), ("A town has 500 people. The town's population grows by 10%. How many people are in the town now?", False), ("A bike costs $120. The shop's price drops by 25%. How much does the bike cost now?", False), ("The river rose. The river's water level climbed by 30 percent from 120 centimeters. What was the water level?", False)]
if __name__ == '__main__':
    import 指揮
    壞 = 0
    for q, 期 in 自測別的:
        if bool(別的在變(q)) != 期:
            壞 += 1
            print('✗ 別的在變', 期, q)
    for q, 期 in 自測例:
        r = 接(q, 指揮.讀題)
        if (str(r['答']) if r else None) != 期:
            壞 += 1
            print('✗', 期, r and r['答'], q)
    print(f'量少幾成 {len(自測例) + len(自測別的) - 壞}/{len(自測例) + len(自測別的)}')
    raise SystemExit(1 if 壞 else 0)
