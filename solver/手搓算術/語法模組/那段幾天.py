# -*- coding: utf-8 -*-
import re
import 休息日
from 基本.查 import 字式, 用處的字
from 讀者寫行 import 字表
_月 = '|'.join((m.capitalize() for m in 字表()['先後的月份']))
_段 = f'(?P<段>(?:the month of )?(?P<月>{_月})|(?P<週>weekend|school week|work ?week)(?P<多>s?)|quarter(?= of (?:the|a) year\\b|[?.,]|$)(?: of (?:the|a) year)?)'
_問段 = re.compile(f',? (?:in|over|during|for|within) (?:(?P<n>\\d+|an?|one|the|this|that) )?(?:(?:whole|full|entire) )?{_段}(?=[ ?,.])')
_身段 = re.compile(f',? (?:in|over|during|for|throughout) (?:(?:the|a|an|one|this|that) )?(?:(?:whole|full|entire) )?{_段}(?=[ ?,.])')
_哪種 = '|'.join((f'{re.escape(w)} ' for w in sorted(字表()['也是一天的日子'], key=len, reverse=True)))
_時段 = '|'.join(sorted(用處的字('一天裡的時段') - {'noon'}, key=len, reverse=True))
_每 = re.compile(f"\\b(?P<每>{字式('每一個', '一個')}) (?P<哪種>{_哪種})?(?P<單>day|month)\\b")
_閏 = re.compile('\\b[Ii]n a (?P<不>non-)?leap year,? ')
_從到 = re.compile(f',? (?:from )?(?P<日>{休息日._日} (?:to|through) {休息日._日})(?=[ .,]|$)')
_辦幾天 = re.compile('^(?:.+?) (?:runs|lasts|goes on|is held|takes place)$')

def _幾(字: str, 單: str, 閏年: bool):
    from 常識 import 問值
    return 問值.問('leap february' if 閏年 and 字 == 'february' else 字, '換成', 單)

def _大寫(s: str) -> str:
    return s[:1].upper() + s[1:]

def 照題(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return 題
    身們, 問 = (句們[:-1], 句們[-1])
    每們 = [m for s in 身們 for m in _每.finditer(s)]
    if len(每們) != 1 or _每.search(問):
        return 題
    單, 哪種 = (每們[0]['單'], (每們[0]['哪種'] or '').strip())
    問們 = list(_問段.finditer(問))
    if len(問們) == 1:
        return _問一段(題, 身們, 問, 問們[0], 單, 哪種)
    if not 問們 and 單 == 'day' and (not 哪種) and (not re.search('\\b(?:day|week|month|year|hour|minute)s?\\b(?! of)', re.sub('^How many (?:hours|minutes)\\b', '', 問))):
        return _從哪天到哪天(題, 身們, 問)
    return 題

def _問一段(題, 身們, 問, 段, 單, 哪種) -> str:
    名 = (段['月'] or 段['週'] or 'quarter').lower().replace('workweek', 'work week')
    if 哪種 and 名.split()[0] not in 哪種 and (not (名 == 'work week' and 哪種 != 'school')):
        return 題
    閏 = [m for s in (*身們, 問) for m in _閏.finditer(s)]
    幾 = _幾(名, 單, bool(閏) and (not any((m['不'] for m in 閏))))
    if 幾 is None:
        return 題
    新 = []
    for s in 身們:
        for m in reversed(list(_身段.finditer(s))):
            if (m['月'] or m['週'] or 'quarter').lower() != 名 or not _每.search(s):
                return 題
            s = s[:m.start()] + s[m.end():]
        s = _大寫(_閏.sub('', s))
        新.append(_每.sub(lambda m: f"{m['每']} {m['單']}", s))
    if re.search(f'\\b(?:{_月}|{休息日._日}|weekends?|weekdays?|weeks?)\\b', ' '.join(新)):
        return 題
    n = int(幾 * (int(段['n']) if (段['n'] or '').isdigit() else 1))
    問 = _大寫(_閏.sub('', 問[:段.start()] + f" in {n} {單}{('s' if n > 1 else '')}" + 問[段.end():]))
    return ' '.join([*新, 問])
_問那天 = re.compile(f',? on ({休息日.日名})\\?$')

def 在那幾天裡(句: str, 問: str) -> bool:
    段, 那天 = (_從到.search(句), _問那天.search(問))
    return bool(段 and 那天) and 休息日.幾天(段['日']) >= 休息日.幾天(re.split(' (?:to|through) ', 段['日'])[0] + ' to ' + 那天[1])

def _從哪天到哪天(題, 身們, 問) -> str:
    中 = [(i, m) for i, s in enumerate(身們) for m in _從到.finditer(s)]
    if len(中) != 1:
        return 題
    i, m = 中[0]
    句, n = (身們[i], 休息日._幾天(m['日']))
    前, 後 = (句[:m.start()], 句[m.end():])
    if _辦幾天.match(前) and (有 := re.match(',? (?:with|and has|offering) (.+)$', 後)):
        新句 = f'There are {有[1]}'
    elif _每.search(前 + 後):
        新句 = _大寫((前 + 後).strip(' ,'))
    else:
        return 題
    新 = [*身們[:i], 新句, *身們[i + 1:]]
    if 在那幾天裡(句, 問) and (那天 := _問那天.search(問)):
        問, n = (問[:那天.start()] + '?', 1)
    if re.search(f'\\b(?:{_月}|{休息日._日}|weekends?|weekdays?|weeks?)\\b', ' '.join(新) + 問) or not _每.search(新句):
        return 題
    問, 一共 = re.subn(',? (in all|in total|altogether)\\?$', '?', 問)
    return ' '.join([*新, 問[:-1].rstrip() + f" in {n} day{('s' if n != 1 else '')}{(' in all' if 一共 else '')}?"])
自測例 = [('Maya reads 10 pages every day in March. How many pages does she read in March?', 'Maya reads 10 pages every day. How many pages does she read in 31 days?'), ('Ben walks 3 kilometers each school day. How many kilometers does he walk in 1 school week?', 'Ben walks 3 kilometers each day. How many kilometers does he walk in 5 days?'), ('In a leap year, Anna drinks 3 cups of water every day in February. How many cups does she drink in February?', 'Anna drinks 3 cups of water every day. How many cups does she drink in 29 days?'), ('A cafe sells 25 muffins each day during the weekend. How many muffins does it sell over the weekend?', 'A cafe sells 25 muffins each day. How many muffins does it sell in 2 days?'), ('Leo saves 40 dollars each month. How much does he save in one quarter?', 'Leo saves 40 dollars each month. How much does he save in 3 months?'), ('Tom reads 10 pages each day from Monday to Thursday. How many pages does he read?', 'Tom reads 10 pages each day. How many pages does he read in 4 days?'), ('Mia reads 8 pages every day in May. How many pages does she read in June?', None), ('Tom bought 5 books in March and 3 books in April. How many books did he buy in March?', None), ('A shop sells 12 cakes a day from Monday to Friday. How many cakes does it sell in 2 weeks?', None), ('Tom reads 25 pages on Saturday and 30 pages on Sunday. How many pages does he read over the weekend?', None), ('A bakery sells 20 loaves a day every day except Monday. How many loaves does it sell in 2 weeks?', None), ('Ben walks 3 kilometers each school day. How many kilometers does he walk in March?', None)]
if __name__ == '__main__':
    壞 = [(q, 照題(q)) for q, 要 in 自測例 if 照題(q) != (要 or q)]
    print(f'那段幾天 {len(自測例) - len(壞)}/{len(自測例)}', *壞, sep='\n')
    raise SystemExit(1 if 壞 else 0)

def 前幾天(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題)
    題 = re.sub('(?:^|(?<=[.!?] ))(?:On|Over|During) (the (?:first|second|third|next|last|remaining|past|final|other) \\d+ (?:second|minute|hour|day|week|month|year)s?\\b)', 'In \\1', 題)
    段 = re.compile(',? (?:in|over|during|for) the first (\\d+ (?:day|week|month|year|hour)s)\\b')
    甲 = [m[1] for s in 身 for m in 段.finditer(s)]
    if len(甲) != 1 or [m[1] for m in 段.finditer(問)] != 甲 or (not _每.search(問)) or re.search('(?i)\\b(?:next|last|other|remaining|rest|then|after)\\b', 題):
        return 題
    身, 問 = ([段.sub(' in \\1', s) for s in 身], 段.sub('', 問))
    誰 = re.search(f" (?:does|did|do) (the [a-z ]+) [a-z]+ (?:{字式('每一個')} )", 問)
    if len(身) == 1 and 誰 and 身[0].lower().startswith(誰[1] + ' '):
        身, 問 = (['Tom' + 身[0][len(誰[1]):]], 問.replace(誰[1], 'Tom'))
    return ' '.join([*身, 問])

def _前面說得出(題: str, 句: str) -> str:
    return '只問前面那一段，整趟多久用不到' if re.search('\\bin the first \\d|\\bin the first (?:hour|minute|day|week)|\\b(?:during|over|for) the first\\b', 題) else ''

def 只問前面(題: str) -> str:
    import 數詞
    import 長方水箱
    import 題文正規
    *身, 問 = 題文正規.切句(題)
    if len(身) != 1 or not (q := re.search(' (?:in|during|over|for) the first (?:(\\d+|[a-z]+) )?(hour|minute|day|week)s?\\?$', 問)):
        return 題
    文 = 長方水箱.寫成數(re.sub('(?i)\\bfor an hour\\b', 'for 1 hour', 身[0]))
    久 = re.findall('\\bfor (\\d+(?:\\.\\d+)?) (hour|minute|day|week)s?\\b', 文)
    幾 = 1 if not q[1] else int(q[1]) if q[1].isdigit() else 數詞.一到(20).get(q[1].lower()) if isinstance(數詞.一到(20), dict) else None
    if 幾 is None or len(久) != 1 or 久[0][1] != q[2] or (not 幾 <= float(久[0][0])) or (not re.search('\\b(?:per|an?|each|every) [a-z]+\\b|\\bmph\\b|km/h', 文)) or re.search('(?i)\\b(?:then|but|rests?|stops?|first|next)\\b', 文):
        return 題
    return re.sub('\\bfor \\d+(?:\\.\\d+)? (hour|minute|day|week)s?\\b', f"for {幾} {q[2]}{('' if 幾 == 1 else 's')}", 文) + ' ' + 問[:q.start()] + '?'

def 每天早上(題: str) -> str:
    import 題文正規
    每段 = re.compile(f'\\b({_每式()}) ({_時段})\\b(?! (?:shift|class|session|show|train|bus))', re.I)
    段們 = {w.lower() for w in re.findall(f'(?i)\\b(?:{_時段}|noon)s?\\b', 題)}
    if len(段們) != 1 or not 每段.search(題) or re.search(f'(?i)\\b(?:{_時段})', 題文正規.切句(題)[-1]):
        return 題
    return 每段.sub('\\1 day', 題)

def 早晚各一次(題: str) -> str:
    段 = f'({_時段})'
    return re.sub(f'\\b(\\d+ [a-z]+(?: of [a-z]+)?) {_每式()} {段},? and (\\d+ [a-z]+(?: of [a-z]+)?) {_每式()} {段}\\b', lambda m: f"{m[1]} {('at night' if m[2] == 'night' else 'in the ' + m[2])} and {m[3]} {('at night' if m[4] == 'night' else 'in the ' + m[4])} every day", 題) if re.search(f'(?i)\\b(?:{_時段})\\b', 題) else 題

def _每式() -> str:
    return 字式('每一個')
只問前面.說得出 = _前面說得出
