# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 數詞
import 詞形
_詞 = json.loads((Path(__file__).resolve().parent / '字義.json').read_text(encoding='utf-8'))

def _或(詞們) -> str:
    return '(?:' + '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True))) + ')'
_整 = {w: v for w, v in 數詞.整數詞(百=False, 打=False).items() if v}
_序 = {**{w: v for w, v in 數詞.分母值.items() if w != 'half'}, 'second': 2}
_數 = '(?:\\d+|' + _或(_整) + ')\\b'
_名 = '(?:[a-z]+s|people|children|men|women|fish|sheep|deer|mice|geese|teeth)'
_時 = _或(_詞['時間'])
_be = '(?:is|are|was|were)'

def _值(s: str) -> int:
    return int(s) if s.isdigit() else _整[s.lower()]

def _去時間(句: str) -> str:
    s = 句.rstrip('.').strip()
    s = re.sub(f'^{_時},? (?=\\S)', '', s, flags=re.I)
    s = re.sub(f',? {_時}$', '', s, flags=re.I)
    return re.sub(f'\\b({_be}|have|has) {_時} ', '\\1 ', s, flags=re.I)
_量 = f'(?P<n>{_數})(?: (?P<of>of (?:the|his|her|their|these|those) {_名}|of them|{_名}))?'
_從 = '(?: from (?:the|his|her|their|its|this) (?P<處>[a-z]+))?'

def _不在式(格):
    return re.compile(f"^{_量} (?:(?:{_be}|went|go|have gone|has gone|have been|has been) {_或(格['樣子'])}|(?:have |has )?{_或(格['動作'])}){_從}$", re.I)
_不在, _死 = (_不在式(_詞['不在']), _不在式(_詞['死']))
_缺了 = re.compile(f"^(?:it|they|he|she|the [a-z]+|[A-Z][a-z]+) {_或(_詞['不在']['缺了'])} (?P<n>{_數}) (?P<of>of (?:the|his|her|their|its) {_名}|of them|{_名}){_從}$", re.I)

def _讀不在(句: str, 問: str):
    格 = _詞['不在']
    if re.search(格['問不是現在'], 問, re.I) or (re.search(格['以前'], 句, re.I) and re.search('\\b(?:now|today)\\b', 問, re.I)):
        return None
    s = _去時間(句)
    m = re.search(格['問現在'], 問, re.I) and (_不在.match(s) or _缺了.match(s)) or (re.search(_詞['死']['問活'], 問, re.I) and _死.match(s))
    if not m or (m['處'] and (not re.search(f"\\b{m['處']}\\b", 問, re.I))):
        return None
    return f"{_值(m['n'])} {m['of'] or 'of them'} were taken away."

def 來了幾個(題: str) -> str:
    import 題文正規
    格, 句們 = (_詞['不在'], 題文正規.切句(題))
    *身, 問 = 句們 or ['']
    m = re.fullmatch(f"(?i)how many (?P<x>{_名}) (?:{_be} {_或(格['問來了幾個'])}|came to (?:class|school|work))(?P<時> {_時})?\\?", 問.strip())
    出席 = re.fullmatch(f"(?i)how many (?P<x>{_名}) (?:did |do |will )?{_或(格['出席'])}\\?", 問.strip())
    if 出席 and re.search(f"(?i)\\b(?:is|are|was|were) {_或(格['沒來上課'])}\\b", ' '.join(身)) and (not re.search(f"(?i)\\b(?:{_數}|of) (?:[a-z]+ )?{出席['x']} {_或(格['出席'])}\\b", ' '.join(身))):
        return ' '.join([*身, f"How many {出席['x']} are present?"])
    沒來 = re.compile(f"(?i)^(?P<頭>(?P<n>{_數})(?: {_名}| of (?:them|the {_名}))?) (?:{_be} )?{_或(格['沒來上課'])}$")
    中 = [(i, k) for i, x in enumerate(身) if (k := 沒來.match(_去時間(x)))]
    if not m or len(中) != 1 or re.search(格['以前'], 身[中[0][0]], re.I) or (問.lower().split()[-1].startswith('there') and (not m['時'])):
        return 題
    i, k = 中[0]
    return ' '.join([*身[:i], f"{k['頭']} are absent.", *身[i + 1:], f"How many {m['x']} are present?"])

def 沒來的不用算(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 題文正規
    格 = _詞['不在']
    句們 = []
    for x in 題文正規.切句(題):
        m = re.fullmatch(f'(.*\\d.*?),? (?:but|and) ((?:\\d+|{_或(_整)}) .+)', x)
        句們 += [f'{m[1]}.', m[2]] if m else [x]
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return 題
    沒來 = re.compile(f"(?i)^(?P<n>{_數})(?: (?P<x>{_名})| of (?:them|the (?P<y>{_名})))? (?:{_be} (?:(?:sick|ill|injured|hurt|tired|busy) and )?)?{_或([*格['沒來上課'], *格['沒去'], *格['樣子'], *格['動作']])}$")
    也許 = re.compile(f"(?i)^(?P<n>{_數})(?: (?P<x>{_名})| of (?:them|the (?P<y>{_名})))? (?:{_be} )?(?:{'|'.join(格['也許沒去'])})$")
    中 = [(i, m) for i, x in enumerate(句們[:-1]) if (m := (沒來.match(_去時間(x)) or (re.match('The (?:rest|others)\\b', 句們[i + 1]) and 也許.match(_去時間(x)))))]
    if len(中) != 1 or 中[0][0] == 0:
        return 題
    i, m = 中[0]
    要幾個 = re.match('(?i)how many (?:more )?([a-z]+)\\b.*\\b(?:needed|required|need)\\b', 句們[-1])
    if i == len(句們) - 2 and (not (要幾個 and 要幾個[1].lower() != (m['x'] or m['y'] or 要幾個[1]).lower())):
        return ' '.join([*句們[:i], f"{m['n']} {誰} are absent.", f'How many {誰} are present?']) if (誰 := (m['x'] or m['y'])) and re.fullmatch(格['問來了'], 句們[-1]) and (句們[-1].split()[2] == 誰) and (not re.search('(?i)\\b(?:absent|go|went|come)\\b', ' '.join(句們[:i]))) else 題
    誰 = m['x'] or m['y']
    說的 = [k for k in range(i) if 誰 and re.search(f'(?i)\\b\\d+ {誰}\\b', 句們[k])]
    j = 說的[0] if len(說的) == 1 else i - 1
    前 = 接基本行.基本行(句們[j])
    詞 = {d['號']: d for d in 語.取欄(前, '詞')}
    數 = [d for d in 語.取欄(前, '數') if d['值'].isdigit() and d['位'] and (d['原字'].lower() not in ('a', 'an'))]
    if len(數) != 1 or 數[0]['跟'] not in 詞 or 詞[數[0]['跟']]['型別'] not in ('人', '一群人', '動物') or (_值(m['n']) >= int(數[0]['值'])):
        return 題
    群 = 詞[數[0]['跟']]['原字']
    if 誰 and 誰.lower() != 群.lower() or (re.match(f'(?i)how many (?:[a-z]+ )?{群}\\b', 句們[-1]) and (not re.search('\\b(?:each|every|per)\\b', 句們[-1]))):
        return 題
    起 = int(數[0]['位'])
    新 = 句們[j][:起] + str(int(數[0]['值']) - _值(m['n'])) + 句們[j][起 + len(數[0]['原字']):]
    後 = [re.sub(格['後面說的是來的'], '', re.sub('^' + 格['來的那些'], f'The {群}', x)) for x in 句們[i + 1:]]
    return ' '.join([*句們[:j], 新, *句們[j + 1:i], *後])

def 本來有一些(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    m = re.match(f'(?i)how many (?P<x>{_名}) were (?:there )?(?P<哪>(?:in|on|at) the [a-z]+) (?:at first|to start with|in the beginning|originally)\\?$', 問)
    if not m or not 身 or (not re.match(f"(?i){_數}(?: (?:more|new|other|of the))* {m['x']} ", 身[0])) or any((re.search(f'(?i)\\bthere {_be}\\b', x) and (not re.search('(?i)\\bnow\\b', x)) for x in 身)):
        return 題
    return ' '.join([f"There were some {m['x']} {m['哪']}.", *身, 問])
_中 = _詞['其中']
_修 = '[a-z][a-z-]*(?: [a-z][a-z-]*)?'
_整體 = re.compile(f'^(?P<前>(?:.*? )??)(?P<n>{_數}) (?P<修>(?:[a-z-]+ )??)(?P<x>{_名})(?P<後>(?: (?!and\\b|or\\b)[a-z]+)*)$', re.I)

def _那一份(s: str, x: str, 帶: str):
    m = re.match(f'^(?P<n>{_數}) (?P<餘>.+)$', s.strip(), re.I)
    if not m:
        return None
    餘, 明 = (m['餘'], 帶 in ('of which', 'of whom', 'out of which', 'among which'))
    if (t := re.match('^of (?:them|which|whom|those|these) (.+)$', 餘, re.I)):
        餘, 明 = (t[1], True)
    if (t := re.match(f'^(?:that |which |who )?(?:{_be}|being) (.+)$', 餘, re.I)):
        餘, 明 = (t[1], True)
    if (t := re.match(f'^({_修}) (?:{re.escape(x)}|ones)$', 餘, re.I)):
        餘, 明 = (t[1], True)
    elif not re.fullmatch(_名, 餘) and (not (明 and re.fullmatch(_修, 餘))):
        return None
    elif 帶 in ('with', 'and') and (not 明):
        return None
    if 帶 != 'including' and any((詞形.動詞原形(w) not in (None, w) for w in 餘.lower().split() if not re.search('(?i)' + _或(_詞['不在']['樣子']), 餘))):
        return None
    if set(餘.lower().split()) & set(_中['其中不含']) or (帶 == 'and' and (not 明)):
        return None
    return (_值(m['n']), 餘)

def _接其中(整: str, 份: str, 帶: str, 後文: str=''):
    m = _整體.match(整.strip())
    if not m:
        return None
    if re.search('\\b(?:each|per|every)\\b', 整, re.I):
        p = _那一份(份, m['x'], 帶)
        if not p or p[0] >= _值(m['n']) or re.search('\\b(?:not|other|rest|remaining|' + '|'.join(p[1].split()) + ')\\b', 後文, re.I) or (not re.search(f"\\b{m['x']}\\b", 後文, re.I)):
            return None
        return 整.strip() + '.'
    p = _那一份(份, m['x'], 帶)
    if not p or p[0] >= _值(m['n']) or p[1].lower() == m['x'].lower():
        return None
    整 = 整.strip()
    return f"{整[:1].upper()}{整[1:]}. {p[0]} of the {m['x']} are {p[1]}."
_每裝 = re.compile(f"^(?P<整>(?:Each|Every) (?P<c>[a-z]+) (?:has|holds|contains) (?P<n>{_數}) (?P<x>{_名})),? {_或(_中['直接帶出'])} (?P<份>[^,]+)$")

def _讀整種拿走(句們: list):
    import 每句出事實
    for i, 句 in enumerate(句們[:-1]):
        if not (m := _每裝.match(句.rstrip('.'))) or not (p := _那一份(m['份'], m['x'], 'including')) or re.search(f'\\b{re.escape(p[1])}\\b', 句們[-1]):
            continue
        拿 = [(j, t) for j, s in enumerate(句們[:-1]) if j > i and (t := re.match(f"^(?P<誰>{_誰}) (?P<動>[a-z]+)(?: away| out)? (?:all (?:of )?)?(?:the|his|her|their) {re.escape(p[1])} (?:{m['x']}|ones)(?: away| out)?$", _去時間(s))) and (每句出事實._方向().get(t['動']) == '失')]
        有 = [j for j, s in enumerate(句們[:-1]) if re.search(f"\\b{_數} {m['c']}(?:e?s)\\b", s)]
        if len(拿) != 1 or len(有) != 1 or 有[0] == i or (有[0] > 拿[0][0]):
            return None
        j, t = 拿[0]
        出 = {i: m['整'] + '.', j: f"{t['誰']} takes {p[0]} {m['x']} out of each {m['c']}."}
        序 = [有[0], *[k for k in range(len(句們)) if k != 有[0]]] if 有[0] > i else range(len(句們))
        return [出.get(k, 句們[k]) for k in 序]
    return None

def _讀其中(句: str, 前句: str, 後文: str):
    s = re.sub(' \\((including [^()]*)\\)', ', \\1', 句.rstrip('.').strip())
    if (m := re.match(f'^including ([^,]+), (.+)$', s, re.I)):
        return _接其中(m[2], m[1], 'including', 後文)
    if (m := re.match(f"^(?P<整>[^,]+),? {_或(_中['直接帶出'])} (?P<份>[^,]+)$", s, re.I)):
        return _接其中(m['整'], m['份'], 'including', 後文)
    if (m := re.match(f"^(?P<整>[^,]+), (?:and )?(?P<帶>{_或(_中['說明才算'])}) (?P<份>[^,]+)$", s, re.I)):
        return _接其中(m['整'], m['份'], m['帶'].lower(), 後文)
    if (m := re.match(f'^(?P<整>[^,]+), (?:and )?(?P<份>{_數} of (?:them|which|whom) [^,]+)$', s, re.I)):
        return _接其中(m['整'], m['份'], 'of them', 後文)
    if (m := re.match(f"^(?P<主>[A-Z][a-z]+)'s (?P<n>{_數}) (?P<x>{_名}) {_或(_中['包括'])} (?P<份>[^,]+)$", s)):
        return _接其中(f"{m['主']} has {m['n']} {m['x']}", m['份'], 'including', 後文)
    if (m := re.match(f"^{_或(_中['整句帶出'])} (?P<份>[^,]+)$", s, re.I)) and (w := _整體.match(前句.rstrip('.').strip())):
        p = _那一份(m['份'], w['x'], 'including')
        return f"{p[0]} of the {w['x']} are {p[1]}." if p and p[0] < _值(w['n']) else None
    return None
_每 = _詞['每第幾']
_群 = f'(?:1|one) (?:in|out of|of)(?: every| each)? (?P<k>{_數}) (?P<xs>{_名})'
_件 = '(?:a|an|one|1) (?P<件>(?:free )?[a-z]+(?: [a-z]+)?)'
_誰給 = '(?P<誰>(?:the|a|an) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+)'
_每式 = [re.compile(s, re.I) for s in (f"^{_群} {_或(_每['得到'])} {_件}$", f"^{_件} {_或(_每['歸'])} {_群}$", f"^{_誰給} (?P<給>{_或(_每['給'])}) {_件} to {_群}$", f"^{_誰給} (?P<給>{_或(_每['給'])}) {_群} {_件}$")]

def _讀每第幾(句: str):
    s = _去時間(句)
    for 式 in _每式:
        if not (m := 式.match(s)):
            continue
        g = m.groupdict()
        n, x = (_值(g['k']), g['xs'])
        if n < 2 or re.search('\\b(?:to|for|at|of|and|that|with)\\b', g['件']):
            return None
        誰, 給 = (g.get('誰') or 'the place', g.get('給') or 'gives')
        return f"{誰[:1].upper()}{誰[1:]} {給} 1 {g['件']} for every {n} {x}."
    return None
_換, _還, _欠 = (_詞['換'], _詞['還'], _詞['欠'])
_誰 = '(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Tt]he [a-z]+)'
_受 = '(?:[A-Z][a-z]+|him|her|them|the [a-z]+)'
_份量 = f"(?P<{{0}}>{_數}(?: {_或(_換['修飾'])})?(?: [a-z]+)? {_名}|{_數}(?: {_或(_換['修飾'])})?)"
_換式 = [re.compile(x) for x in (f"^(?P<誰>{_誰}) {_或(_換['動作'])} {_份量.format('出')}(?: (?:to|with) {_受})? for {_份量.format('入')}(?: (?:from|with) {_受})?$", f"^(?P<誰>{_誰}) (?:gives|gave) (?:(?P<對>{_受}) )?{_份量.format('出')}(?: to (?P<對2>{_受}))? {_或(_換['換來'])} {_份量.format('入')}$")]

def _讀換(句: str):
    s = _去時間(句)
    for 式 in _換式:
        if not (m := 式.match(s)):
            continue
        出, 入 = (re.sub(f"(?<=\\d) {_或(_換['修飾'])}\\b", '', m[k]) for k in ('出', '入'))
        if ' ' not in 入 and ' ' in 出:
            入 += ' ' + 出.split()[-1]
        入 = re.sub('\\bones$', 出.split()[-1], 入)
        if ' ' not in 出 or ' ' not in 入:
            return None
        誰 = {'him': 'He', 'her': 'She', 'them': 'They'}.get(m['誰'], m['誰'][:1].upper() + m['誰'][1:])
        if (對 := (m.groupdict().get('對') or m.groupdict().get('對2'))):
            主 = {'him': 'He', 'her': 'She', 'them': 'They'}.get(對, 對[:1].upper() + 對[1:])
            受 = {'He': 'him', 'She': 'her', 'They': 'them'}.get(誰, 誰 if not 誰.startswith('The ') else 'the ' + 誰[4:])
            return f'{誰} gives {對} {出}. {主} gives {受} {入}.'
        return f'{誰} gives away {出}. {誰} gets {入}.'
    return None
_還字 = [(re.compile(f'(?<!\\bis )(?<!\\bare )(?<!\\bwas )(?<!\\bwere )(?<!\\bbeen )\\b{a}\\b'), b) for a, b in sorted(_還['字'], key=lambda x: -len(x[0]))]
_帶回 = [(re.compile(f'\\b{a} ({_數}(?: of (?:the|them|his|her|their))?(?: [a-z]+)??(?: {_名})?) back\\b'), b) for a, b in _還['帶回']]
_讓借 = re.compile(f'^(?P<甲>{_誰}) (?:lets|let) (?P<乙>{_受}) borrow (?P<n>.+)$')
_借走 = re.compile(f"\\b(are|were|is|was) (?:out )?{_或(_還['借走了'])}\\b")

def _讀還(句: str, 前文: str):
    s = 句.rstrip('.')
    for 式, b in _還字:
        s = 式.sub(b, s)
    for 式, b in _帶回:
        s = 式.sub(lambda m: f'{b} {m[1]}', s)
    if (m := _讓借.match(s)):
        s = f"{m['甲']} lends {m['n']} to {m['乙']}"
    s = _借走.sub('\\1 checked out', s)
    s = re.sub(f'\\bpays back ({_受}) ', 'pays \\1 back ', s)
    if (m := re.search(f'\\breturn(?:s|ed) ({_數}) of them\\b', s)) and (名 := re.findall(f'\\b(?:lends?|lent|loans?|loaned|borrows?|borrowed)\\b[^.]*?\\d+ ({_名})\\b', 前文)):
        s = s[:m.start(1)] + f'{m[1]} {名[-1]}' + s[m.end():]
    return s + '.' if s != 句.rstrip('.') else None
_錢 = '(?:\\$(?P<d{0}>\\d+(?:\\.\\d+)?)|(?P<n{0}>\\d+(?:\\.\\d+)?) dollars)'
_人名 = '(?:[A-Z][a-z]+|he|she|He|She|his [a-z]+|her [a-z]+|the bank|The bank|him|her)'
_欠句 = re.compile(f"^(?P<甲>{_人名}) (?:(?P<欠>{_或(_欠['欠'])})|(?P<借>{_或(_欠['借'])})|(?P<還>{_或(_欠['還'])})) (?:(?P<乙>{_人名}) (?:back )?)?(?:another )?{_錢.format(1)}(?: more)?(?: back)?(?: (?:to|from) (?P<丙>{_人名}))?$")

def _讀欠(句們: list):
    if not re.search(_欠['問'], 句們[-1], re.I) or not re.match('(?i)^how (?:much|many)\\b', 句們[-1]) or re.search('\\d|\\b(?:each|per|month|week|day|altogether|total)\\b', 句們[-1], re.I):
        return None
    出, 人, 主 = ([], set(), None)
    for k, 句 in enumerate(句們[:-1]):
        m = _欠句.match(_去時間(句))
        if not m or (not k and m['還']):
            return None
        if m['甲'][0].isupper() and m['甲'] not in ('He', 'She', 'The bank'):
            if 主 and m['甲'] != 主:
                return None
            主 = 主 or m['甲']
        人 |= {x for x in (m['乙'], m['丙']) if x and x not in ('he', 'she', 'him', 'her')}
        錢 = m['d1'] or m['n1']
        出.append(f"The debt {('has' if not k else 'loses' if m['還'] else 'gets')} {錢} dollars.")
    問主 = re.findall('\\b(?:does|did|will|must) ([A-Z][a-z]+)\\b', 句們[-1])
    if not 主 or len(人) > 1 or (問主 and 問主[0] != 主) or (len(出) < 2):
        return None
    return [*出, 'How many dollars does the debt have now?']
_還清 = re.compile(f'^(?P<甲>{_誰}) (?:pays|paid|has paid|pays off|paid off|repays|repaid|returns|returned|gives back|gave back|settles|settled) (?:(?P<乙>{_受}) )?(?:(?:back|the money|the debt|his debt|her debt|it|the loan|what (?:he|she) owes|in full) )*(?:to (?P<丙>{_受}) )?$')
_欠多少 = re.compile(f"^(?P<甲>{_人名}) {_或(_欠['欠'])} (?:(?P<乙>{_人名}) )?{_錢.format(1)}(?: to (?P<丙>{_人名}))?$")

def _拆還(句: str):
    m = re.match('^(.+?),? and (?:then )?((?:pays|paid|repays|repaid) .+)$', 句.rstrip('.'))
    d = m and _欠多少.match(m[1])
    return [m[1] + '.', f"{d['甲'][:1].upper() + d['甲'][1:]} {m[2]}."] if d else None

def _讀還清(句們: list):
    句們 = [x for s in 句們 for x in _拆還(s) or [s]]
    欠們 = [(i, m) for i, s in enumerate(句們[:-1]) if (m := _欠多少.match(_去時間(s)))]
    還們 = [(i, m) for i, s in enumerate(句們[:-1]) if not re.search('\\d', s) and re.search('\\b(?:back|debt|loan|owes|full|repa)', s) and (m := _還清.match(_去時間(s) + ' '))]
    if len(欠們) == 1 and (not 還們) and (not re.search(_欠['問'], 句們[-1], re.I)):
        i, 欠 = 欠們[0]
        錢, 誰 = (欠['d1'] or 欠['n1'], 欠['乙'] or 欠['丙'])
        付們 = [s for s in 句們[i + 1:-1] if (m := _欠句.match(_去時間(s))) and m['還'] and ((m['d1'] or m['n1']) == 錢) and ((m['乙'] or m['丙'] or 'her') in (誰, 'her', 'him'))]
        return [s for k, s in enumerate(句們) if k != i] if len(付們) == 1 and 誰 else None
    if len(欠們) != 1 or len(還們) != 1 or 還們[0][0] < 欠們[0][0]:
        return None
    (i, 欠), (j, 還) = (欠們[0], 還們[0])
    代 = {'he', 'she', 'they'}
    if 還['甲'].lower() not in 代 and 欠['甲'].lower() not in 代 and (還['甲'] != 欠['甲']):
        return None
    乙 = 欠['乙'] or 欠['丙']
    if not 乙:
        return None
    付 = f"{欠['甲'][:1].upper() + 欠['甲'][1:]} pays {乙} {欠['d1'] or 欠['n1']} dollars."
    return [付 if k == j else s for k, s in enumerate(句們) if k != i]
_全裝 = re.compile(f"(?P<c>\\b{_數} (?:[a-z-]+ )?{_名}),? all (?={_或(_詞['每']['裝'])} {_數} )", re.I)

def _all是每(句: str) -> str:
    return _全裝.sub('\\g<c>, each ', 句)
_掉 = re.compile(f'^(?P<前>{_誰} (?:(?:accidentally|also|then) )?)drop(?P<時>s|ped) (?P<量>{_數}(?: (?:of (?:the|his|her|their|them)|(?!degrees|points|percent|dollars|feet|pounds|places)[a-z]+))*?)(?P<後>(?: (?:on (?:the|his|her) way(?: (?:home|back|there|to [a-z ]+))?|on the (?:street|road|bus|train)|by accident|along the way))?)\\.$')

def _讀掉了(句: str, 題: str):
    m = _掉.match(句)
    if not m or re.search('\\b(?:off|in|into|inside|onto|to|down)\\b', m['量']) or re.search('\\bdrop\\b|\\bpick(?:s|ed) (?:them|it|the|some|\\w+ of them) |\\bpick(?:s|ed) up (?:them|it|the|\\w+ of them|all)\\b|\\b(?:breaks?|broken?|cracks?|cracked|survive)', 題):
        return None
    return f"{m['前']}{('loses' if m['時'] == 's' else 'lost')} {m['量']}{m['後']}."
_給字 = dict(_詞['帶給']['字'])
_帶給 = re.compile(f'^(?P<前>{_誰} (?:(?:then|also|later) )?)(?P<動>{_或(_給字)}) (?:(?P<乙>[A-Z][a-z]+) (?P<量>{_數} {_名})|(?P<量2>{_數} {_名}) (?:over )?to (?P<乙2>[A-Z][a-z]+))\\.$')

def _讀帶給(句: str, 別句: str):
    m = _帶給.match(句)
    乙 = m and (m['乙'] or m['乙2'])
    if not m or not re.search(f'\\b{乙} (?:has|had|have|owns|owned) \\d', 別句) or 乙 in m['前']:
        return None
    return f"{m['前']}{_給字[m['動']]} {m['量'] or m['量2']} to {乙}."
_沒事 = _詞['沒發生事']
_狀態句 = re.compile(f"^(?:There|{_誰}|(?:A|An|Each|Every) [a-z]+) (?:(?P<現>{_或(_沒事['狀態動詞'])})|(?P<過>{_或(_沒事['過去狀態'])})) [^,;]+\\.$")
_合計現 = re.compile(f"\\b({_或(_沒事['合計'])}) now\\?$", re.I)
_問原來 = re.compile(f"^(How many .+? (?:does|do|did) .+? have) {_或(_沒事['原來'])}\\?$", re.I)

def _去問句時間(句們: list):
    import 每句出事實
    問 = 句們[-1]
    新 = _合計現.sub('\\1?', 問) if _合計現.search(問) else _問原來.sub('\\1?', 問)
    if 新 == 問:
        return None
    時 = set()
    for s in 句們[:-1]:
        m = _狀態句.match(s)
        if not m or 每句出事實._句向(s) & {'得', '失'} or re.search(f"\\b{_或(_沒事['時間詞'])}\\b", s, re.I) or re.search(' (?:and|but|while) (?:he|she|it|they|then)\\b', s):
            return None
        時.add('現' if m['現'] else '過')
    return [*句們[:-1], 新] if len(時) == 1 else None
_序裝 = _詞['第幾個裝著']
_裝字 = dict(_序裝['字'])
_第幾裝 = re.compile(f"\\b(?P<前>the {_或(_序裝['序'])}(?: (?!and\\b)[a-z]+)?) (?P<動>includes|included) (?={_數} )", re.I)
_問第幾裝 = re.compile(f"\\b(?P<前>(?:does|did) the {_或(_序裝['序'])}(?: [a-z]+)?) include\\b", re.I)

def _讀第幾裝(句: str):
    新 = _第幾裝.sub(lambda m: f"{m['前']} {_裝字[m['動'].lower()]} ", 句) if 句.endswith('.') else _問第幾裝.sub('\\g<前> contain', 句)
    return 新 if 新 != 句 else None
_先 = _詞['先做完']
_單人 = '[A-Z][a-z]+'
_堆字 = f"(?:original |entire |whole )?(?:(?P<前物>[a-z]+) )?(?:{_或(_先['整堆'])}|{_或(_先['整筆錢'])})"
_現有 = re.compile(f"^(?:(?:now|currently),? )?(?P<主>{_單人}) (?:now |currently )?(?:{_或(_先['還有'])} (?P<錢>\\$)?(?P<n>\\d[\\d.]*)(?: (?P<x>[a-z]+))?|finds (?:himself|herself) with \\$(?P<n2>\\d[\\d.]*))(?: left| remaining| now)?$")
_問還有 = re.compile(f'^(?P<頭>how (?:much money|many (?P<x>[a-z]+)) (?:does|did) (?P<主>{_單人})) (?:still have|have left|have now|have)$', re.I)
_先式 = [re.compile(f"^(?P<頭>{_或(_先['頭'])}) (?P<v>[a-z]+) (?P<事>[^,]+), (?P<後>.+)(?P<尾>[.?])$", re.I), re.compile(f"^(?P<後>.+?) (?P<頭>{_或(_先['頭'])}) (?P<v>[a-z]+) (?P<事>[^,]+)(?P<尾>[.])$")]
_幾分 = f"(?:\\d+(?:\\.\\d+)?%|\\d+/\\d+|half|(?:a|one|two|three|four|five|six|seven|eight|nine)[- ](?:{'|'.join((w + 's?' for w in 數詞.分母值 if w != 'half'))}))"
_拿幾分 = re.compile(f'^(?:(?P<受>{_單人}) )?(?P<比>{_幾分}) of (?P<代>his|her) (?:\\$(?P<本>\\d[\\d.]*)|{_堆字}|(?P<物>[a-z]+))$')
_拿幾個 = re.compile(f'^(?P<n>{_數})(?: (?:more|additional|extra))? (?P<x>[a-z]+)$')
_問整堆 = re.compile(f"^(?:How (?:large|big) was (?:that|his|her|the)(?: original)? {_或(_先['整堆'])}|(?:Determine|Find|Calculate|What was) the original (?:size|amount) of (?:his|her|the) (?:[a-z]+ )?{_或(_先['整堆'] + _先['整筆錢'])}|(?:Determine|Find|Calculate|What was) the amount (?:he|she|[A-Z][a-z]+) started with)[.?]$")

def _寫幾分(s: str) -> str:
    if s == 'half':
        return '1/2'
    w = re.split('[- ]', s)
    return f"{(1 if w[0] == 'a' else _整[w[0]])}/{數詞.分母值.get(w[1]) or 數詞.分母值[w[1].rstrip('s')]}" if len(w) == 2 else s

def _讀先做(句們: list):
    if len(句們) > 2 or not (m := next((x for 式 in _先式 if (x := 式.match(句們[0]))), None)):
        return None
    有 = _現有.match(m['後']) if m['尾'] == '.' and len(句們) == 2 else None
    問 = _問還有.match(m['後']) if m['尾'] == '?' and len(句們) == 1 else None
    原 = 詞形.動詞還原(m['v'].lower())
    if not (有 or 問) or not 原 or 原[1] not in (('過', '分') if m['頭'].lower() == 'having' else ('進',)):
        return None
    主, x = ((有 or 問)['主'], (有 or 問)['x'])
    錢 = bool(問 and (not x) or (有 and (有['錢'] or 有['n2'] or x == 'dollars')))
    得 = 原[0] in _先['得到']
    做 = 'got' if 得 else 詞形.同形(原[0], '過')
    出 = []
    if (k := _拿幾個.match(m['事'])):
        import 每句出事實
        if 錢 or k['x'] != x or 問:
            return None
        得 = 得 or 每句出事實._方向().get(原[0]) == '得'
        出 = [f"{主} {做} {_值(k['n'])} {x}."]
    elif (k := _拿幾分.match(m['事'])):
        if k['本'] and (not 問) or (問 and (not k['本'])) or 得 or (not 錢 and (not x)) or (k['物'] and k['物'] not in (x, 'money')) or (k['前物'] and 詞形.幹(k['前物']) != 詞形.幹(x or '')):
            return None
        出 = ([f"{主} has ${k['本']}."] if k['本'] else []) + [f"{主} {做} {(k['受'] + ' ' if k['受'] else '')}{_寫幾分(k['比'])} of {k['代']} {('money' if 錢 else x)}."]
    else:
        return None
    if 問:
        return [*出, 問['頭'][0].upper() + 問['頭'][1:] + ' have left?']
    數 = '$' + (有['n'] or 有['n2']) if 錢 else f"{有['n']} {x}"
    出.append(f'{主} now has {數}.' if 得 else f'{主} has {數} left.')
    尾 = 句們[1]
    if _問整堆.match(尾):
        尾 = f"How {('much money' if 錢 else 'many ' + x)} did {主} have at first?"
    return [*出, re.sub(' originally have\\?$', ' have at first?', 尾)]
_佔 = re.compile(f"^(?P<形>[A-Z][a-z]+) (?P<x>[a-z]+) {_或(_詞['佔']['字'])} (?P<比>{_幾分}) of (?:the |all )?(?P<n>\\d+) (?P=x)(?: (?:contained )?(?P<處>(?:in|on|at) (?:the|a|an|his|her) [a-z]+))?\\.$")
_留下 = re.compile(f"^(?P<前>(?P<誰>{_誰}) (?P<v>[a-z]+) (?:some|a few)\\b[^,;\\d]*?),? (?:and|but) {_或(_詞['留下']['字'])} (?P<n>\\d+)(?: (?P<x>{_名}))?(?: for (?:himself|herself))?\\.$")
_先留下 = re.compile(f"^(?P<誰>{_誰}) {_或(_詞['留下']['字'])} (?P<n>\\d+) (?P<x>{_名}) and (?P<v>[a-z]+) (?P<m>\\d+)(?! [a-z]+s\\b)(?P<後>(?: [A-Za-z' ]+)?)\\.$")
_不含 = re.compile(f"^(?P<前>There (?:are|were) \\d+ (?P<x>{_名})[^,;\\d]*?),? {_或(_詞['不含']['字'])} (?:the |his |her )?(?P<n>\\d+) (?P<y>{_名})\\.$")

def _讀佔(句: str, 題: str):
    m = _佔.match(句)
    if m and len(set(re.findall('\\b(?:in|on|at) (?:the|a|an|his|her) ([a-z]+)', 題))) > 1:
        return None
    return f"There are {m['n']} {m['x']}{(' ' + m['處'] if m['處'] else '')}. {_寫幾分(m['比'])} of the {m['x']} are {m['形'].lower()}." if m else None

def _讀留下(句: str, 問: str):
    import 每句出事實
    if (先 := _先留下.match(句)) and 每句出事實._方向().get(詞形.動詞原形(先['v'])) == '失':
        return f"{先['誰']} {先['v']} {先['m']} {先['x']}{先['後']}. {先['誰']} has {先['n']} {先['x']} left."
    m, 物 = (_留下.match(句), re.match('^How many ([a-z]+)\\b', 問))
    if not m or not (m['x'] or 物) or 每句出事實._方向().get(詞形.動詞原形(m['v'])) != '失':
        return None
    return f"{m['前']}. {m['誰']} has {m['n']} {m['x'] or 物[1]} left."

def _也算(y: str, x: str) -> bool:
    import 世界事實
    import 份與整體
    人 = 份與整體._是人(詞形.幹(x) or x)
    if y == x or (人 and y in _詞['不含']['什麼人都可能是']) or (x == 'people' and y in _詞['不含']['也是人']):
        return True
    return 世界事實._上位含(y, x) and (not 人 or 份與整體._是人(詞形.幹(y) or y))

def _不含旁的(題: str, 問: str) -> bool:
    import 題文正規
    q = re.match('(?i)^How many ([a-z]+)\\b', 問)
    return any((q and m['x'] == q[1] and (not _也算(m['y'], m['x'])) for s in 題文正規.切句(題) if (m := _不含.match(s))))

def _讀不含(句: str, 問: str):
    m = _不含.match(句)
    if not m or not re.match(f"^How many {m['x']} .*\\b{_或(_沒事['合計'])}\\?$", 問) or (not _也算(m['y'], m['x'])):
        return None
    return f"{m['前']}. {m['n']} more {m['x']} come."
_單 = _詞['單個進出']
_問在場 = re.compile('\\bhow many (?P<h>[a-z]+) (?:(?:are|were|is|remain|remained|stay|stayed|will be)(?: there)?(?: still)?(?: left| remaining)?(?: (?:in|on|at|inside|aboard) (?:(?:the|a|his|her|their|this) )?(?P<處>[a-z ]+?))?|(?:does|do|did|will) (?:the (?P<處2>[a-z ]+?)|(?P<主人>[A-Z][a-z]+|he|she)) have(?: left)?)(?P<尾>(?: now| left| altogether| in all| in total| after that| then| today| afterwards?)*)\\?$', re.I)
_副 = f"(?: ?{_或(_單['副詞'])})*"

@lru_cache(None)
def _進出詞() -> tuple:
    import 每句出事實
    import 問句讀法
    表 = 問句讀法.載().get('不及物得失') or {}
    去 = {v for w in _單['只說去哪'] for v in 每句出事實._片語變化(w)}
    接 = {v for w in _單['接地方才算進來'] for v in 每句出事實._片語變化(w)}
    變 = {v for w in (*_單['變成別的'].values(), *_單['加入']) for v in 每句出事實._片語變化(w)}
    向 = {**{v: '失' for v in 去}, **{v: '得' for v in 接 | 變}}
    for 格 in ('失', '失原形', '得', '得原形'):
        for w in 表.get(格) or []:
            for v in 每句出事實._片語變化(w) if 格.endswith('原形') else (w,):
                向.setdefault(v, 格[0])
    import 移轉字
    來們, 走們 = (移轉字.地方字('自己來'), 移轉字.地方字('自己走'))
    for w in sorted(來們 ^ 走們):
        for v in 每句出事實._片語變化(w):
            向.setdefault(v, '得' if w in 來們 else '失')
    return (_或(向), 向, 去, 接)

def 沒有人(字: str) -> bool:
    return 字.lower() in _單['沒有人']

def 進出方向(片語: str, 誰: str='') -> str:
    return '' if 誰 and 片語 in _變成別的(誰) else _進出詞()[1].get(片語, '')

def 變成別的表() -> dict:
    return dict(_單['變成別的'])

@lru_cache(None)
def _變成別的(h: str) -> frozenset:
    import 每句出事實
    w = _單['變成別的'].get(詞形.幹(h.lower()))
    return frozenset(每句出事實._片語變化(w) if w else ())

@lru_cache(None)
def _是人的說法(w: str) -> bool:
    from 詞網帳 import wn
    義 = wn.synsets(詞形.幹(w.lower()) or w.lower(), wn.NOUN)
    return w == 'person' or (bool(義) and 義[0].lexname() == 'noun.person')

def _主詞(主: str, h: str, 題: str):
    from 大類小類 import _是一種
    import 世界事實
    import 份與整體
    from 句子成分 import 是人名
    人 = h.lower() in ('people', 'persons')
    頭 = 'person' if 人 else 詞形.幹(h.lower())

    def 是h(w):
        w = 詞形.幹(w.lower()) or w.lower()
        return w == 頭 or (人 and w == 'people') or _是一種(w, 頭)
    低 = 主.lower()
    if 低 in _單['沒有人']:
        return None
    if 低 in _單['不知幾個']:
        return (None, '群') if _是人的說法(頭) or (低.startswith(('they', 'all', 'some', 'most', 'both')) and _是一種(頭, 'animal')) else None
    if re.match('(?:all|some|most|half|several|many|a few|both)\\b', 低) and 是h(低.split()[-1]):
        return (None, '群')
    if re.fullmatch(f'(?:one|1) of (?:them|the [a-z ]+)', 低):
        return (1, '群') if 低.endswith('them') or 是h(低.split()[-1]) else None
    if (m := re.fullmatch(f'(?P<n>an?|another|one more|1 more|{_數})(?: more| other| new)?(?: [a-z-]+)?? (?P<x>[a-z]+)', 主, re.I)):
        n = m['n'].lower()
        if m['x'].lower() != h.lower() and 詞形.幹(m['x'].lower()) != 頭 and 世界事實._上位含(m['x'].lower(), 'group') and (not _是一種(m['x'], 'animal')):
            return (None, '群')
        if 是h(m['x']):
            n = _值(n) if n.isdigit() or n in _整 else 1
            return (n, '一個' if n == 1 else '數')
        x = m['x'].lower()
        if _是人的說法(頭) and _是人的說法(x) and 份與整體._組.get(份與整體.根(x), set()) & {'性別', '長幼'} and (not 份與整體.互斥(x, 頭)):
            return (None, '群')
        return None
    名們 = re.split(',? and |, ', re.sub('\\b(?:Mr|Mrs|Ms|Dr)\\. ?', '', 主))
    if not _是人的說法(頭):
        return None
    if all((re.fullmatch('[A-Z][a-z]+', x) and 是人名(x, 題) or (re.fullmatch('(?i:his|her|their|my|the) [a-z]+', x) and _是人的說法(x.split()[-1])) for x in 名們)):
        if 低.startswith('the ') and (not 人) and (not 是h(低.split()[-1])):
            return None
        return (len(名們) if 人 else None, '名')
    return None

def _問人有幾個(問: str) -> bool:
    from 句子成分 import 是人名
    from 大類小類 import _是一種
    m = re.search('\\b(?:do|does|did) (?:(the|his|her) )?([A-Za-z]+) (?:now |still )?have\\b', 問)
    return bool(m) and (_是一種(詞形.幹(m[2].lower()), 'person') if m[1] else m[2].lower() in ('he', 'she', 'they', 'i', 'we', 'you') or 是人名(m[2], 問))

def 誰進出(句: str, 問: str, 題: str):
    q = _問在場.search(問)
    if not q:
        return None
    s = re.sub(f"^(?:(?:At|After|On|In|During) [^,]+,|(?:{_或(_單['副詞'])}|Next|Finally|When|After|If|Once)\\b,?) (?=\\S)", '', _去時間(句.rstrip('.,!').strip()))
    s = re.sub(f'^{_時},? (?=\\S)', '', s, flags=re.I)
    s, 早 = re.subn(f',? (?:an?|a few|some|{_數}) [a-z]+ (?:ago|earlier)$', '', s)
    式, 向, 去, 接 = _進出詞()
    m = re.fullmatch(f"(?P<主>.+?)(?: (?:has|have|just|{_或(_單['副詞'])}))*? (?P<動>{式})(?P<後>(?: .+)?)", s)
    if not m or re.search('\\b(?:has|have|had|is|are|was|were)\\b', m['主']):
        return None
    動, 後 = (m['動'], re.sub(f'^{_副}|{_副}$', '', m['後']).strip())
    處們 = {(q['處'] or q['處2'] or '').split(' ')[-1]} - {''} or {w.lower() for w in re.findall('\\b(?:in|on|at) (?:an?|the|his|her) (?:[a-z]+ )??([a-z]+)(?=[.,]| and\\b)', 題)}
    帶人 = re.search('(?:^| )with (?!no\\b)', 後)
    while not re.search('\\d', 後) and (旁 := re.search(f"(?:.* |^)(?P<整>(?:{_或(_單['什麼時候在哪發生'])})\\b(?P<地>.*))$", 後)):
        if 旁['整'].startswith('at ') and (向[動] == '得' and ' ' not in 動 or 旁['地'].split(' ')[-1] in 處們):
            break
        if re.search(f"\\b(?:{_或(_單['還沒到的時候'])})\\b", 旁['整']):
            return None
        後 = 後[:旁.start('整')].strip()
    起地 = re.fullmatch('(?:(?:in|into|on|onto|at|from|off|out of|inside) )?(?:the|this|that) (?:[a-z]+ )?([a-z]+)', 後)
    if 帶人 and 向[動] == '得' and (not re.match('with (?:the|them)\\b', 後)):
        後 = 後[:帶人.start()].strip()
    else:
        帶人 = None
    if 後 in _單['跟他們一起']:
        if 向[動] != '得':
            return None
    elif 起地:
        if 起地[1] not in 處們:
            return None
    elif 動 in 接 or (後 and (not (向[動] == '失' and re.match('(?:to|for|at|because|with|by|before|after)\\b', 後)))):
        return None
    幾 = _主詞(m['主'], q['h'], 題)
    原 = 詞形.動詞原形(動.split(' ')[0])
    if not 幾:
        from 句子成分 import 是人名
        from 大類小類 import _是一種
        return (向[動], None) if 原 in _單['開車走']['字'] and 是人名(m['主'], 題) and _是一種(詞形.幹(q['h'].lower()), 'vehicle') else None
    if 動 in _變成別的(q['h']) or 早 or 帶人 or (原 in _單['死了']['字'] and (not re.search('(?i)\\b(?:left|remain\\w*|stay\\w*)\\b', 問)) and (not _問人有幾個(問))):
        return (向[動], None)
    if 幾[1] == '數' and 後 not in _單['跟他們一起']:
        return None
    if re.search('\\d', 後):
        return None
    if q['主人']:
        return None if _是人的說法(詞形.幹(q['h'].lower())) else (向[動], None)
    if len(set(re.findall('\\d [a-z]+ (?:in|on|at) the ([a-z]+)', 題))) > 1:
        return (向[動], None)
    if 幾[1] == '名' and 動 in 去:
        return (向[動], None)
    return (向[動], 幾[0])

def _讀進出(句: str, 問: str, 題: str):
    q = _問在場.search(問)
    if not q:
        return None
    h, 整 = (q['h'], 句.rstrip('.').strip())
    讀 = [誰進出(整, 問, 題)]
    if not 讀[0]:
        讀 = [誰進出(re.sub('^(another|one)(?= (?!more\\b)[a-z]+s\\b)', f'\\1 {詞形.幹(h) or h}', x), 問, 題) for x in re.split(',? and (?:then )?(?=(?:an?|another|one|[A-Z][a-z]+) )', 整)]
    if not all((x and x[1] for x in 讀)):
        return None
    if any((x[1] > 1 for x in 讀)) and (not re.search(f'\\b{_數} (?:[a-z]+ )?{h}\\b', 題.replace(句, ' '), re.I)):
        return None
    return ' '.join((f"{n} {h} {(('comes' if n == 1 else 'come') + ' in' if 向 == '得' else ('gets' if n == 1 else 'get') + ' out')}." for 向, n in 讀))
_份們 = re.compile(f'^(?P<主>There|[A-Z][a-z]+)(?: (?:are|were|has|have|had|holds|contains))+ (?P<份>{_數} .+)$')

def _讀剩下前面(句們: list, i: int):
    if i == 0 or not re.search('\\b(?:the|all the) (?:rest|others|remaining)\\b', ' '.join(句們[i + 1:-1]), re.I):
        return None
    m, 整 = (_份們.match(句們[i].rstrip('.').strip()), _整體.match(句們[i - 1].rstrip('.').strip()))
    if not m or not 整 or 整['修'] or (m['主'] not in ('There', 'He', 'She', 'They', 'It', 'These', 句們[i - 1].split()[0])):
        return None
    x = 整['x'].lower()
    份 = [re.fullmatch(f'({_數}) ([a-z-]+) {x}', s.strip(), re.I) for s in re.split(',? and |, ', re.sub(' (?:in|on) it$', '', m['份']))]
    if not all(份) or sum((_值(p[1]) for p in 份)) >= _值(整['n']) or any((p[2].lower() in _中['其中不含'] for p in 份)):
        return None
    return ' and '.join((f'{_值(p[1])} of the {x} are {p[2]}' for p in 份)) + '.'

def 照題(題: str) -> str:
    句們 = re.split('(?<=[.!?])\\s+', 題.strip())
    if (先 := _讀先做(句們)):
        return ' '.join(先)
    if len(句們) < 2:
        return 題
    if (欠 := _讀欠(句們)):
        return ' '.join(欠)
    if (清 := (_讀還清(句們) or _讀整種拿走(句們))):
        句們 = 清
        題 = ' '.join(清)
    原 = 題
    出, 動 = ([], False)
    句們 = [_讀第幾裝(s) or s for s in map(_all是每, 句們)]
    句們 = _去問句時間(句們) or 句們
    if ' '.join(句們) != ' '.join(題.split()):
        動 = True
    for i, 句 in enumerate(句們):
        新 = None
        if i < len(句們) - 1 and 句.endswith('.'):
            新 = _讀掉了(句, 題) or _讀佔(句, 題) or _讀留下(句, 句們[-1]) or _讀不含(句, 句們[-1]) or _讀帶給(句, ' '.join(句們[:i] + 句們[i + 1:])) or _讀換(句) or _讀還(句, ' '.join(句們[:i])) or _讀不在(句, 句們[-1]) or _讀其中(句, 句們[i - 1] if i else '', ' '.join(句們[i + 1:])) or _讀每第幾(句) or _讀剩下前面(句們, i) or _讀進出(句, 句們[-1], 題)
        if 新 and '. ' in 新 and (' of the ' in 新):
            整, 份 = 新.split('. ', 1)
            新 = f'{整}. {_讀不在(份, 句們[-1]) or 份}'
        動 |= bool(新)
        出.append(新 or 句)
    return ' '.join(出) if 動 else 原
