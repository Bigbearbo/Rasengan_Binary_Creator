# -*- coding: utf-8 -*-
import contextlib
import re
_停 = [False]
_數 = '\\d+(?:,\\d{3})*(?:\\.\\d+)?'
_序 = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth']
_字數 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}
_字式 = '(?:one|two|three|four|five|six|seven|eight|nine|ten)'
_介 = '(?:on|in|at|during|by|after|before|to|from|for|yesterday|today|last|this|the next|the day before)\\b'
_列 = f'(?P<列>{_數}(?:, {_數})*,? and {_數})'

def _幾(w):
    return _字數.get(w.lower()) or int(w)

def _數們(s):
    return re.findall(_數, re.sub('(?<=\\d), ', ' ', s))

def _單(w):
    import 詞形
    if w in ('people', 'children', 'men', 'women'):
        return {'people': 'person', 'children': 'child', 'men': 'man', 'women': 'woman'}[w]
    return 詞形.幹(w) or w

def _第三(v):
    import 詞形
    if v in ('are', 'were', 'have'):
        return {'are': 'is', 'were': 'was', 'have': 'has'}[v]
    r = 詞形.動詞還原(v)
    if not r or r[1] in ('進', '三'):
        return None
    if r[1] in ('過', '分') and r[0] != v:
        return v
    return 詞形.動詞變化(r[0]).get('三')

def _分給(s: str) -> list | None:
    m = re.match(f"^(?P<頭>On|In|During|For|Over) the (?P<哪>first|last|next) (?P<k>\\d|two|three|four|five|six) (?P<時>days|weeks|months|years|hours|games|tests|rounds|trips),? (?P<前>[A-Za-z][A-Za-z' ]*?) {_列} (?P<物>[a-z]+(?: [a-z]+)?)(?P<尾>(?: {_介}.*)?)$", s)
    if m and len((數 := _數們(m['列']))) == _幾(m['k']) == 2 and (not re.search('\\b(?:each|every|total|average|between|and)\\b', m['前'] + m['尾'])):
        if m['哪'] != 'first':
            return None
        return [f"{(m['頭'] if m['頭'] != 'Over' else 'On')} the {_序[i]} {_單(m['時'])} {m['前']} {n} {m['物']}{m['尾']}" for i, n in enumerate(數)]
    m = re.match(f'(?i:^(?:The )?(?P<k>\\d|two|three|four|five|six)) (?P<誰>[a-z]+(?: [a-z]+)?) (?P<v>[a-z]+)(?P<中>(?: (?:up|out|in|off))?) {_列}(?P<餘>(?: [a-z][^,]*)?)$', s)
    if m and m['v'] not in ('are', 'were') and (len((數 := _數們(m['列']))) == _幾(m['k']) == 2) and (v := _第三(m['v'])) and (not re.search('\\b(?:each|every|total|altogether|together|combined|respectively|and|average)\\b', m['餘'] + ' ' + m['誰'])):
        誰 = m['誰'].split()
        誰[-1] = _單(誰[-1])
        return [f"The {_序[i]} {' '.join(誰)} {v}{m['中']} {n}{m['餘']}" for i, n in enumerate(數)]
    m = re.match(f"^(?P<前>[A-Z][A-Za-z' ]*?) {_列} (?P<物>[a-z]+(?: [a-z]+)?) on (?P<時>[A-Z][a-z]+day(?:, [A-Z][a-z]+day)*,? and [A-Z][a-z]+day)(?:,? respectively)?$", s)
    if m and len((數 := _數們(m['列']))) == len((時 := re.findall('[A-Z][a-z]+day', m['時']))):
        return [f"{m['前']} {n} {m['物']} on {t}" for n, t in zip(數, 時)]
    return None

def _補名詞(s: str) -> list:
    import 詞形
    from 每句出事實 import _方向, _不及物向
    for 幾字 in ('', ' [a-z]+'):
        m = re.match(f'^(?P<頭>(?:[A-Z][^\\d,]*, )?)(?P<n>{_數}) (?P<物>[a-z]+{幾字}) (?P<v>[a-z]+)(?P<餘>[^\\d]*?),? (?:and|but|while) (?:then )?(?P<n2>{_數}) (?P<v2>[a-z]+)(?P<餘2>[^\\d]*)$', s)
        if not m or not m['物'].endswith(('s', 'people', 'children', 'men', 'women')):
            continue
        r, r2 = (詞形.動詞還原(m['v']), 詞形.動詞還原(m['v2']))
        動 = lambda r, v, 餘: r and r[1] in ('原', '過', '分') and (v in _方向() or _不及物向(f"{m['物'].split()[-1]} {v}{餘}") or r[0] in ('get', 'stay', 'leave', 'join'))
        if 動(r, m['v'], m['餘']) and 動(r2, m['v2'], m['餘2']):
            return [f"{m['頭']}{m['n']} {m['物']} {m['v']}{m['餘']}", f"{m['n2']} {m['物']} {m['v2']}{m['餘2']}"]
    m = re.match(f'^(?P<甲>[A-Z][a-z]+) (?P<v>[a-z]+) (?P<n>{_數}),? (?:and|but|while) (?P<乙>[A-Z][a-z]+) (?P<v2>[a-z]+) (?P<n2>{_數}) (?P<物>[a-z]+(?: [a-z]+)?)$', s)
    if m and m['v'] == m['v2'] and m['物'].endswith('s') and (not re.match('(?:more|fewer|less|times|years?|of)\\b', m['物'])):
        return [f"{m['甲']} {m['v']} {m['n']} {m['物']}", f"{m['乙']} {m['v2']} {m['n2']} {m['物']}"]

    def 換(k):
        return f"{k[0][:k.end('接') - k.start()]}{k['n2']} {k['物']} "
    新 = re.sub(f'(?<!between )(?<!from )(?<![\\d:/.])(?P<n>{_數}) (?P<物>(?!{_介}|dollars?\\b|percent\\b|more\\b|times\\b|of\\b)[a-z]+(?: (?!{_介}|each\\b|of\\b|and\\b)[a-z]+)?)(?P<接> {_介}[^\\d,.;]*?,? and )(?P<n2>{_數}) (?={_介}(?! \\d))', 換, s)
    return [新]
_一位 = '(?:[A-Z][a-z]+|(?:[Aa]n?|[Tt]he|[Mm]y|[Oo]ur|[Hh]is|[Hh]er|[Tt]heir) [a-z]+)'

def _我的(題: str) -> str:
    if re.search('\\b(?:I|me|mine|we|us|ours)\\b', 題):
        return 題
    return re.sub('\\b([Mm]y|[Oo]ur) (?=[a-z]+\\b(?! [A-Z]))(?!own\\b)', lambda m: 'The ' if m[1][0].isupper() else 'the ', 題)

def _兩人各做(s: str) -> list | None:
    m = re.match(f'^(?P<甲>{_一位}) (?P<v>[a-z]+) (?P<量>{_數} (?!more\\b|fewer\\b|less\\b|times\\b)[a-z]+(?: [a-z]+)?) and (?P<乙>{_一位}) (?P<v2>[a-z]+) (?P<量2>{_數} [^,;\\d]+)$', s)
    if not m or m['v'] != m['v2'] or m['甲'].lower() == m['乙'].lower() or (m['甲'] in ('There', 'They', 'It', 'He', 'She')) or re.search('\\b(?:each|every|total|altogether|together|combined|respectively|and|per)\\b', m['量'] + ' ' + m['量2']):
        return None
    return [f"{m['甲']} {m['v']} {m['量']}", f"{m['乙'][0].upper()}{m['乙'][1:]} {m['v2']} {m['量2']}"]

def _補人(s: str, 前們: list) -> str:
    if not re.match(f'^(?:[A-Z][^\\d,]*, )?(?:{_數}|{_字式}) (?:get|got|climb|climbed|step|stepped|board|boarded) (?:on|off|in|out|aboard)\\b', s, re.I):
        return s
    for p in reversed(前們):
        for m in reversed(list(re.finditer(f'(?:{_數}) (passengers|people|riders|children|students|kids|tourists|workers|travelers|commuters|guests|visitors|shoppers|customers|members|players|runners|hikers|employees|staff|teachers|parents|adults|boys|girls|men|women|friends|fans|attendees|swimmers|skiers|cyclists|campers|patrons)\\b', p))):
            return re.sub(f'(?<![\\d,.])\\b({_數}|{_字式}) (?=(?:get|got|climb|climbed|step|stepped|board|boarded) (?:on|off|in|out|aboard)\\b)', f'\\1 {m[1]} ', s, flags=re.I)
    return s

def _列舉(s: str) -> str:
    s = re.sub(f'({_數}(?:, {_數})+) and (?={_數}\\b)', '\\1, and ', s)
    m = re.search(f'(?P<列>{_數}(?:, {_數})+, and {_數}) (?P<物>[a-z]+) (?:on|in|over) (?P<k>\\d|{_字式}) (?:tests|quizzes|exams|games|rounds)$', s)
    if m and len(_數們(m['列'])) == _幾(m['k']):
        s = s[:m.end('物')]
    return s

@contextlib.contextmanager
def 先不補():
    _停[0] = True
    try:
        yield
    finally:
        _停[0] = False

def 照題(題: str) -> str:
    import 題文正規
    if _停[0]:
        return 題
    題 = _我的(題)
    出 = []
    for s in 題文正規.切句(題):
        if not s.endswith('.') or not re.search(f'\\d|\\b{_字式}\\b', s, re.I):
            出.append(s)
            continue
        t = re.sub('^((?:At|In|On|By) the (?:next|first|second|third|last) [a-z]+)(?= \\d)', '\\1,', s[:-1])
        t = _列舉(_補人(t, 出))
        們 = _分給(t) or _兩人各做(t) or _補名詞(t)
        出 += [x + '.' for x in 們]
    return ' '.join(出)
自測例 = [('At the next stop 5 passengers get on and 3 get off.', 'At the next stop, 5 passengers get on. 3 passengers get off.'), ('On the first 2 days she reads 15 and 21 pages.', 'On the first day she reads 15 pages. On the second day she reads 21 pages.'), ('2 machines fill 30 and 6 bottles per minute.', 'The first machine fills 30 bottles per minute. The second machine fills 6 bottles per minute.'), ('Two shelves hold 18 and 25 books.', 'The first shelf holds 18 books. The second shelf holds 25 books.'), ('2 scores are 14 and 24.', None), ('Three of the numbers are 10, 12, and 18.', None), ('Three jars contain 1,200, 15 and 31 beads.', 'Three jars contain 1,200, 15, and 31 beads.'), ('A student reads 14 pages on Monday and 26 on Tuesday.', 'A student reads 14 pages on Monday and 26 pages on Tuesday.'), ('Ann baked 12 and 15 cakes on Monday and Tuesday.', 'Ann baked 12 cakes on Monday. Ann baked 15 cakes on Tuesday.'), ('6 blue cars arrive and 2 leave.', '6 blue cars arrive. 2 blue cars leave.'), ('3 machines fill 30 and 6 bottles per minute.', None), ('On the last 2 days she reads 15 and 21 pages.', None), ('2 friends have 30 and 6 books altogether.', None), ('The number is between 14 and 26 on Tuesday.', None), ('A bus carries 14 passengers. Five get on and two get off.', 'A bus carries 14 passengers. Five passengers get on and two passengers get off.'), ('A box has 14 pens. Five get on and two get off.', None), ('A student scores 14, 18 and 22 points on three tests.', 'A student scores 14, 18, and 22 points.'), ('A student scores 14, 18 and 22 points on four tests.', 'A student scores 14, 18, and 22 points on four tests.'), ('Tom has 14 and Ann has 26 books.', 'Tom has 14 books. Ann has 26 books.'), ('Tom is 14 and Ann is 26 years old.', None), ('A pelican caught 13 fish and a kingfisher caught 7 more fish than the pelican.', 'A pelican caught 13 fish. A kingfisher caught 7 more fish than the pelican.'), ('A pelican caught 13 fish and a kingfisher ate 7 fish.', None), ('A pelican caught 13 fish and a kingfisher caught 7 fish altogether.', None), ('Tom has 14 and Ann has 26 more books.', None), ('There are 12 red cups and 5 blue cups.', None), ('She reads 14 pages on Monday and 26 poems on Tuesday.', None), ('The shop is open from 9 to 5 on Monday and 10 to 4 on Tuesday.', None)]
if __name__ == '__main__':
    壞 = [(q, 照題(q)) for q, 期 in 自測例 if 照題(q) != (期 or q)]
    print(f'補成整句 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n  ')
    raise SystemExit(1 if 壞 else 0)
