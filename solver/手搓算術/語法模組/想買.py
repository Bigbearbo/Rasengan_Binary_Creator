# -*- coding: utf-8 -*-
import re
import 詞形
import 題文正規
from 基本.查 import 用處的字
_想 = '(?:(?:wants?|wanted|plans?|planned|hopes?|hoped|needs?|needed|intends?|intended|wishes|wished|decides?|decided|would like|would love|is going|was going|is planning|has|had) to (?:buy|get|purchase|order)|wants?|wanted|needs?|needed)'
_錢 = '(?:\\$(?P<{0}>\\d+(?:\\.\\d+)?)|(?P<{0}二>\\d+(?:\\.\\d+)?) dollars?)'
_價 = f"(?:(?:at|for|that costs?|which costs?|costing|priced at|worth) {_錢.format('價')}(?: (?:each|apiece|per [a-z]+|for each(?: [a-z]+)?|for one))?)"
_沒說 = frozenset(用處的字('沒說幾個')) | {'a few'}
_沒說式 = '|'.join(sorted(map(re.escape, _沒說), key=len, reverse=True))
_買 = re.compile(f'(?P<誰>[A-Z][a-z]+|The [a-z]+) {_想} (?P<幾>\\d+|{_沒說式}|an?|one) (?:new |more )?(?P<物>[a-z]+(?: [a-z]+){{0,2}}?)(?: {_價})?(?: (?:for|from|at) (?:the|his|her|a|an) [a-z ]+)?\\.')
_帶價 = re.compile(f'(?P<誰>[A-Z][a-z]+|The [a-z]+) {_想} (?P<幾>an?) (?:(?P<價>\\d+)-dollar|\\$(?P<價二>\\d+)) (?P<物>[a-z]+(?: [a-z]+)?)\\.')
_單價 = re.compile(f"(?:Each|Every|One|A|An|The) (?P<物>[a-z]+(?: [a-z]+){{0,2}}?) (?:costs?|is|sells for|is sold for|is priced at) {_錢.format('價')}(?: each)?\\.")
_各價 = re.compile(f"(?:The |They |These )?(?P<物>[A-Za-z]+(?: [a-z]+)?)? ?(?:cost|are|sell for) {_錢.format('價')} (?:each|apiece)\\.")
_有 = re.compile(f"(?P<誰>[A-Z][a-z]+|The [a-z]+) (?:currently |only |already |now )?(?:has|had) (?:only |already |just )?(?:saved (?:up )?|earned )?{_錢.format('有')}(?: (?:saved|so far|now|already|in (?:the|his|her) [a-z ]+|with (?:him|her)))*\\.")

def _值(m, 名: str) -> str:
    return m[名] or (m[名 + '二'] if 名 + '二' in m.re.groupindex else '') or ''

def 照題(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if not 1 <= len(身) <= 3 or not re.search('(?i)\\b(?:want|plan|hope|need|intend|wish|like|love|going|has|had|decide)', 題) or (not re.search('\\$|dollar', 題)):
        return 題
    買 = 價 = 有 = ''
    物 = 誰 = ''
    for s in 身:
        if (m := (_帶價.fullmatch(s) or _買.fullmatch(s))) and (not 買):
            買, 物, 誰 = (m['幾'], m['物'], m['誰'])
            價 = 價 or _值(m, '價')
        elif (m := _有.fullmatch(s)) and (not 有):
            有 = _值(m, '有')
        elif (m := (_單價.fullmatch(s) or _各價.fullmatch(s))) and (not 價):
            價 = _值(m, '價')
            價物 = (m['物'] or '').lower()
            if 物 and 價物 not in ('', 'they', 'these', 'one') and (詞形.幹(價物.split()[-1]) != 詞形.幹(物.split()[-1])):
                return 題
        else:
            return 題
    if not 買 or re.search('\\d', re.sub(f'\\b{買}\\b', '', 問)):
        return 題
    還差 = re.match('How (?:much|many) (?:more|additional|extra)(?: money| dollars)?\\b.*\\b(?:need|save|earn|short)\\b', 問) or re.match('How (?:much|many dollars) (?:short|does [A-Za-z]+ still need)\\b', 問)
    if 還差 and 有 and (買 in _沒說):
        from 事實種類 import 分不清, 題目沒說
        raise 分不清(題目沒說(f'要買幾個 {物} 沒說'))
    if not 價 or 買 in _沒說:
        return 題
    買 = '1' if 買 in ('a', 'an', 'one') else 買
    筆 = 'pen' if 買 == '1' else 'pens'
    if 還差:
        return f'A pen costs {價} dollars. Tom has {有} dollars. How many more dollars does Tom need to buy {買} {筆}?' if 有 else 題
    if 有 and re.match('How (?:much|many)\\b.*\\b(?:left|remain|remaining)\\b', 問):
        return f"Tom has {有} dollars. Tom buys {買} {筆} for {價} dollars{('' if 買 == '1' else ' each')}. How many dollars does Tom have left?"
    if re.match('(?:What (?:is|will be|would be) the total (?:cost|price)|How (?:much|many dollars)\\b.*\\b(?:cost|spend|pay|need)\\b)', 問) and 'more' not in 問 and (not re.search('\\beach\\b|\\bone\\b', 問)):
        return f"Tom buys {買} {筆} for {價} dollars{('' if 買 == '1' else ' each')}. How many dollars does Tom spend?"
    return 題

def 該做幾個(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) != 2:
        return 題
    m = re.fullmatch('(?P<誰>[A-Z][a-z]+|(?:The|An?) [a-z]+) (?P<情>should|must|can|is supposed to|is able to|has to|ought to) (?P<動>[a-z]+) (?P<全>\\d+) (?P<物>[a-z]+)(?: [^\\d.]*)?\\.', 身[0])
    k = m and re.fullmatch(f"(?:He|She|They|It|{re.escape(m['誰'])}) (?:has |is |already |had |have )*(?P<動>[a-z]+) (?:only |already )?(?P<做>\\d+)(?: (?P<物>[a-z]+)| of them)?(?: (?:so far|already|now))?\\.", 身[1])
    q = m and re.fullmatch(f"How many (?:more |other ){m['物']} (?:should|must|can|does|do) (?:he|she|they|it|{re.escape(m['誰'])}) (?:still )?(?:have to |need to )?(?P<動>[a-z]+)\\?", 問)
    if not m or not k or (not q) or (k['物'] and k['物'] != m['物']) or (len({詞形.動詞原形(x) or x for x in (m['動'], k['動'], q['動'])}) != 1):
        return 題
    return f"Tom needs {m['全']} {m['物']}. Tom has {k['做']} {m['物']}. How many more {m['物']} does Tom need?"
