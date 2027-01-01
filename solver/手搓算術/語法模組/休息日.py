# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
_詞 = json.loads((Path(__file__).resolve().parent / '休息日.json').read_text(encoding='utf-8'))

def _或(詞們) -> str:
    return '(?:' + '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True))) + ')'
_日 = f"(?:{_或(_詞['一週'])}s?)"
_日們 = f'(?P<日>(?:the )?weekends?|(?:the )?weekdays?|{_日} (?:to|through) {_日}|{_日}(?:(?:, and |, or |, | and | or ){_日})*)'
_每天 = '(?: every day| each day| daily|(?: a| per) day)'
_除外 = re.compile(f"(?P<留>{_每天}*),? {_或(_詞['除外'])} (?:on )?(?:every )?{_日們}(?P<後>.*)$")
_休息 = re.compile(f"(?:^(?P<主>[A-Z][A-Za-z' ]*?)|,? (?:and|but)(?: (?:it|he|she|they))?) (?:{_或(_詞['休息在前'])} (?:on )?(?:every )?{_日們}|{_或(_詞['休息在後'])} {_日們.replace('?P<日>', '?P<日二>')} off)(?P<後>.*)$")
_只在 = re.compile(f'(?P<留>{_每天}*),?(?: only)? (?:on |from |every )(?:every )?{_日們}(?: only)?(?P<後>.*)$')
日名 = _日

def 幾天(日: str) -> int:
    return _幾天(日)

def 第幾天(字: str) -> int | None:
    return next((k for k, w in enumerate(_詞['一週']) if 字.lower() in (w.lower(), w.lower() + 's')), None)

def 周末們() -> set:
    return {_詞['一週'].index(w) for w in _詞['周末']}

def 要說得出哪幾個(底: list, 日: dict, 天: set | None) -> None:
    import 螺旋語 as 語
    from 事實種類 import 分不清
    from 基本.查 import 字的用處
    數 = [d['原字'].lower() for d in 語.取欄(底, '數') if d['跟'] == 日['號'] and d['怎麼跟'] == '幾個']
    隔 = any((d['號'] == 日['號'] and d['修'].lower() == 'other' for d in 語.取欄(底, '修')))
    if 天 and len(天) < 7 and (隔 or any((w not in ('a', 'an') and '每一個' not in 字的用處(w) for w in 數))):
        raise 分不清(f"{日['原字']} 是哪幾個，沒說")

def 扣掉休息(天們: list, 文: str) -> set:
    休 = [x for x in 天們 if 0 <= 說休息的位(文) < x[0]]
    問的 = [x[1] for x in 天們 if x not in 休]
    return (set().union(*問的) if 問的 else set(range(7))) - set().union(*(x[1] for x in 休))

def 說休息(文: str) -> bool:
    return 說休息的位(文) >= 0

def 說休息的位(文: str) -> int:
    m = re.search(_或(_詞['休息在前']) + '\\b', 文)
    return m.start() if m else -1

def _幾天(日: str) -> int:
    日 = re.sub('^the ', '', 日)
    if 日.startswith('weekend'):
        return len(_詞['周末'])
    if 日.startswith('weekday'):
        return len(_詞['一週']) - len(_詞['周末'])
    名 = [_詞['一週'].index(x) for x in re.findall(_或(_詞['一週']), 日)]
    return (名[1] - 名[0]) % 7 + 1 if re.search(' (?:to|through) ', 日) else len(set(名))

def 照題(題: str) -> tuple[str, str]:
    if not re.search(f'\\b(?:{_日}|weekdays?|weekends?)\\b', 題):
        return (題, '')
    import 每天重複
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return (題, '')
    問 = 句們[-1]
    中, 天, 新 = ([], None, [])
    for s in 句們[:-1]:
        體 = s.rstrip('.! ')
        if (m := _除外.search(體)):
            天 = 7 - _幾天(m['日'])
        elif (m := _休息.search(體)):
            天 = 7 - _幾天(m['日'] or m['日二'])
        elif (m := _只在.search(體)) and re.search(f"\\d.*{_每天}|\\b(?:every|only|weekdays?)\\b|{_日} (?:to|through) |\\b{_或(_詞['一週'])}s\\b", 體) and re.search('\\d', 體[:m.start()]):
            天 = _幾天(m['日'])
        else:
            新.append(s)
            continue
        中.append((s, m['後'].strip(' ,')))
        if '主' in m.groupdict() and m['主']:
            continue
        頭 = 體[:m.start()] + (m.groupdict().get('留') or '')
        頭 = re.sub(f'({_每天}){_每天}+$', '\\1', 頭)
        新.append((頭 if re.search(f'{_每天}\\b', 頭) else 頭 + ' every day') + '.')
    if not 中:
        return (題, '')
    久 = list(每天重複._多久.finditer(問))
    if not 久:
        return (題, '' if not re.search('(?i)\\b(?:day|week|month|year)s?\\b', 問) else '問的是哪幾天說不準')
    久 = 久[0]
    if len(中) > 1 or 中[0][1] or re.search('(?i)\\bweek', ' '.join(新)) or re.search(f'\\b(?:{_日}|weekdays?|weekends?)\\b', ' '.join(新) + 問):
        return (題, '休息那幾天還有別的話')
    if not 久['期'].lower().startswith('week') or not 0 < 天 < 7:
        return (題, '問的不是整週，有做幾天說不準')
    n = 天 * int(久['n'] if (久['n'] or '').isdigit() else 1)
    問 = 問[:久.start()] + f" in {n} day{('s' if n > 1 else '')}" + 問[久.end():]
    return (' '.join(新 + [問]), '')

def 沒算到(題: str, 表: str) -> str:
    return 照題(題)[1]
自測例 = [('A bakery sells 20 loaves a day every day except Monday. How many loaves does it sell in 2 weeks?', 240), ('Mia runs 4 km every day except Friday and Sunday. How many km does she run in 2 weeks?', 40), ('A factory makes 50 toys a day, and is closed on Sundays. How many toys does it make in 2 weeks?', 600), ('A shop sells 12 cakes a day on weekdays only. How many cakes does it sell in 2 weeks?', 120), ('Amy walks 2 km every day on Monday, Wednesday, and Friday. How many km does she walk in 4 weeks?', 24), ('A shop sells 12 cakes a day from Monday to Friday. How many cakes does it sell in 2 weeks?', 120), ('A shop sells 12 cakes a day. It is closed on Sundays. How many cakes does it sell in 2 weeks?', 144), ('A shop sells 12 cakes a day. How many cakes does it sell in 2 weeks?', 168), ('A shop sells 12 cakes a day every day except Sunday. How many cakes does it sell in 10 days?', None), ('A shop sold 12 cakes on Monday and 9 cakes on Tuesday. How many cakes did it sell in total?', 21), ('A shop sells 12 cakes a day, except on Sundays, when it sells 5. How many cakes does it sell in 2 weeks?', 154)]
if __name__ == '__main__':
    import 指揮前置
    壞 = 0
    for 題, 標 in 自測例:
        r = 指揮前置.事實表答(題)
        答 = r.get('答') if r.get('判') == '答' else None
        好 = str(答) == str(標)
        壞 += not 好
        print('過' if 好 else '紅', 答, 標, r.get('因') or '', 照題(題)[0], sep='｜')
    print(f'休息日 {len(自測例) - 壞}/{len(自測例)}')
    raise SystemExit(bool(壞))
