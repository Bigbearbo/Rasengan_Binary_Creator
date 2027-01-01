# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 題文正規
import 詞形
_第幾 = {w: i for i, 們 in enumerate((('first', 'one'), ('second', 'two'), ('third', 'three'), ('fourth', 'four'), ('fifth', 'five')), 1) for w in 們}
_先後字 = '(?:First|Second|Third|Next|Then|Later|Finally|Last|Afterwards?|After that)(?: of all)?'
_介 = '(?:At|In|On|During|Before|By|After|From|Around|Throughout|Until|Over)'
_數 = '(?<![\\w.])\\$?\\d+(?:\\.\\d+)?(?![\\w:]|\\.\\d)'
_還有 = re.compile('\\b(?:are|is|were|was|remains?|remained|left|have|has|had|contains?|holds?)\\b')

@lru_cache(1)
def _一天() -> dict:
    表 = json.loads(Path(__file__).with_name('描述入口.json').read_text(encoding='utf-8'))
    找 = lambda d, k: d[k] if k in d else next((x for v in d.values() if isinstance(v, dict) and (x := 找(v, k))), None)
    排們 = [*(找(表, '先後的日子') or []), *([月] if (月 := 找(表, '先後的月份')) else [])]
    出 = {w: (i, j) for i, 排 in enumerate(排們) for j, w in enumerate(排)}
    for 假, 真 in (找(表, '時候同義') or {}).items():
        if 真 in 出:
            出[假] = 出[真]
    return 出

@lru_cache(1)
def _時候的字() -> frozenset:
    出 = set(_一天())
    for 檔, 鍵 in (('描述入口.json', '哪天的字'), ('移轉讀者.json', '時間')):
        表 = json.loads(Path(__file__).with_name(檔).read_text(encoding='utf-8'))
        出 |= set(表.get(鍵) or next((v[鍵] for v in 表.values() if isinstance(v, dict) and 鍵 in v), []))
    return frozenset(出 - {'later', 'again', 'day', 'week', 'month', 'year'})

def _字(文: str) -> list:
    return [w for w in re.findall('[a-z]+', 文.lower()) if w not in ('the', 'a', 'an', 'his', 'her', 'its', 'their', 'at', 'of', 'in', 'on', 'end', 'that')]

def _根(w: str) -> str:
    return 詞形.幹(w) or w

def _拆站(句們: list) -> list | None:
    出 = []
    for 第, s in enumerate(句們):
        段 = ''
        片們 = re.split('((?:,|;)? (?:and|but|while)(?: then| later)? |, then |[,;] )', s.rstrip('. '))
        for i in range(0, len(片們), 2):
            片, 隔 = (片們[i], 片們[i - 1] if i else '')
            if 段 and re.search(_數, 段) and re.search(_數, ''.join(片們[i:])):
                出.append((段, 第))
                段 = 片
            else:
                段 = 段 + 隔 + 片 if 段 else 片
        出.append((段, 第))
    return 出 if all((len(re.findall(_數, x)) == 1 for x, _ in 出)) else None

def _去站名(段: str, 前主: str, 前文: str='', 問名: str='') -> tuple:
    站, 原, 在前, 小寫 = ([], 段[:1].upper() + 段[1:], False, 段[:1].islower())
    while (m := (re.match(f'(?i:{_先後字}|{_介} [^,\\d]+), ', 原) or re.match('(?i:Then|Next|Later) ', 原))):
        站.append(m[0])
        在前 = True
        原 = 原[m.end():]
        小寫 = 原[:1].islower()
        原 = 原[:1].upper() + 原[1:]
    if (m := re.search(' (?P<介>at|in|on|during|before|by|after|to) (?P<名>(?!(?:at|in|on|to|by|off|the bus) )(?:the |its |their )?(?:[A-Za-z]+ ){0,2}[A-Za-z]+)$', 原)):
        字 = _字(m['名'])
        第幾個 = any((w in _第幾 or w in ('next', 'last', 'final') for w in 字))
        if 第幾個 or (m['介'] != 'to' and (any((w in _時候的字() for w in 字)) or re.search('[A-Z]', m['名']) or (字 and 字 == _字(問名)))):
            站.append(m[0])
            原 = 原[:m.start()]
    if 前主 and 小寫 and 詞形.查動詞(原.split()[0].lower()) and (not re.match(_數, 原)) and re.match('[A-Za-z]+ (?:\\w+ )?\\$?\\d', 原):
        原 = f'{前主} {原[:1].lower()}{原[1:]}'
    if 前文 and re.fullmatch(f'{_數}(?: more)?(?: [a-z]+)?', 原) and (m := re.match(f'(?P<頭>.*?){_數}', 前文)) and m['頭']:
        原 = f"{m['頭']}{原}"
    return (原, ' '.join(站), 在前)

def _同一站(站們: list) -> list | None:
    有地方 = any((re.search(f'(?i)(?:^| ){_介}\\b', 站) for _, 站, _, _ in 站們))
    號, 出 = (-1, [])
    for i, (_, 站, 在前, 句) in enumerate(站們):
        自己有 = bool(站) and (not 有地方 or bool(re.search(f'(?i)(?:^| ){_介}\\b', 站)))
        if 自己有:
            號 += 1
        elif re.match('(?i)(?:later|after|next|finally|last)', 站):
            return None
        elif i and 站們[i - 1][2]:
            pass
        elif i + 1 < len(站們) and 站們[i + 1][1] and (not 站們[i + 1][2]) and (站們[i + 1][3] == 句):
            出.append(號 + 1)
            continue
        elif not (i and 出 and (not 站們[i - 1][1])):
            return None
        出.append(號)
    return 出

def _是哪一站(名: str, 站們: list) -> tuple:
    字 = [w for w in _字(名) if not (w.endswith('ing') and len(_字(名)) > 1)]
    if not 字:
        return None
    if 字[0] in ('both', 'all', 'every', 'these', 'last', 'final'):
        return None if any((w in _時候的字() for w in 字)) or (字[0] in ('last', 'final') and len(字) > 1 and (not all((_根(w) in {_根(x) for 站 in 站們 for x in _字(站)} | {'stop', 'one', 'step'} for w in 字[1:])))) else len(站們) - 1
    中 = [i for i, 站 in enumerate(站們) if {_根(w) for w in 字} <= {_根(w) for w in _字(站)}]
    if len(中) == 1:
        return 中[0]
    第 = [_第幾[w] for w in 字 if w in _第幾]
    if len(第) == 1 and (not 中) and (字[-1] in ('step', 'event', 'change', 'move')) and (第[0] <= len(站們)) and all((re.match(f'(?i){_先後字}\\b', 站) for 站 in 站們)):
        return 第[0] - 1
    if len(第) == 1 and len(字) == 2 and (not 中) and (第[0] <= len(站們)) and any((_根([w for w in 字 if w not in _第幾][0]) in {_根(x) for x in _字(站)} for 站 in 站們)):
        return 第[0] - 1
    return None

def _照時候(名: str, 站們: list, 嚴: bool=False) -> int | None:
    日 = _一天()
    問 = [日[w] for w in _字(名) if w in 日]
    if len(問) != 1:
        return None
    們 = []
    for 站 in 站們:
        在 = [日[w] for w in _字(站) if w in 日 and 日[w][0] == 問[0][0]]
        if len(在) != 1:
            return None
        前後 = {'before': -0.5, 'after': 0.5}
        們.append(在[0][1] + 前後.get(站.split()[0].lower(), 0))
    if 們 != sorted(們) or not 們:
        return None
    算 = [i for i, x in enumerate(們) if (x < 問[0][1] if 嚴 else x <= 問[0][1])]
    return 算[-1] if 算 else -1

def 一天又一天(題: str) -> str:
    式 = re.compile('\\bone (?P<時>day|week|month|year|morning|afternoon|evening|night)\\b(?P<中>[^.?]*?)(?<!in )(?<!during )\\bthe (?:next|following)(?: (?P=時))?(?=[.,?]|$)')
    return 式.sub(lambda m: f"on the first {m['時']}{m['中']}on the second {m['時']}", 題)

def 一開始有(題: str) -> str:
    m = re.search('(?<=[.] )(?:Starting|Beginning) with (?P<n>\\d+) (?P<物>[a-z]+), how many(?: (?P=物))? (?P<後>[^?]+)\\?$', 題)
    if not m or not (頭 := re.match('(?:(?P<物>(?:A|An|The) )|(?P<人>[A-Z][a-z]+) )', 題)):
        return 題
    誰 = 'It' if 頭['物'] else 頭['人']
    return f"{題[:m.start()]}{誰} starts with {m['n']} {m['物']}. How many {m['物']} {m['後']}?"

def 自己的先說(題: str) -> str:
    句們 = 題文正規.切句(題)
    中 = [(i, m) for i, s in enumerate(句們[:-1]) if (m := re.fullmatch('(?P<誰>[A-Z][a-z]+)(?: already| also)? (?P<有>has|had) (?:already )?(?P<幾>\\d+ [a-z]+(?: [a-z]+)?) of (?:his|her|their) own\\.', s))]
    if len(中) != 1 or re.search('\\bown\\b', 句們[-1]):
        return 題
    i, m = 中[0]
    if i == 0:
        return ' '.join([f"{m['誰']} {m['有']} {m['幾']}.", *句們[1:]])
    頭 = re.match('(?P<名>[A-Z][a-z]+) (?P<事>(?:borrows|borrowed) \\d.*)', 句們[0])
    if i != 1 or not 頭 or m['誰'] not in ('He', 'She', 頭['名']):
        return 題
    代 = m['誰'] if m['誰'] in ('He', 'She') else 頭['名']
    return ' '.join([f"{頭['名']} {m['有']} {m['幾']}.", f"{代} {頭['事']}", *句們[2:]])

def 調查說(題: str) -> str:
    m = re.search('(?:A|The|In a|One) (?:recent |school |class |town )?(?:survey|poll|study|check|inspection|count) of (?P<n>\\d+) (?P<群>[a-z]+(?: [a-z]+)?) (?:finds?|found|shows?|showed|reveals?|revealed|says|said)(?: that)? (?P<說>\\d+ [^.?]*)\\.', 題)
    if not m:
        return 題
    段們 = [x.strip() for x in re.split(',? and (?=\\d|the rest\\b)|, (?=\\d|the rest\\b)', m['說'])]
    有餘 = 段們[-1].startswith('the rest ')
    出 = [f"There are {m['n']} {m['群']}."]
    for i, x in enumerate(段們):
        if x.startswith('the rest '):
            出.append(f'The rest {x[9:]}.')
            continue
        n, _, 後 = x.partition(' ')
        if not n.isdigit() or not 後:
            return 題
        出.append(f"{n} {(('others' if i else 'of them') if 有餘 else m['群'])} {後}.")
    return f"{題[:m.start()]}{' '.join(出)}{題[m.end():]}"
_先後 = '(?:earlier|later)'

def 早先(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    q = re.fullmatch(f'(?P<問>How (?:many|much) .+? (?:did|had) .+?) (?P<哪>{_先後})\\?', 問)
    if not 身 or not q or (not (段們 := _拆站(身))) or (not 2 <= len(段們) <= 4):
        return 題
    站們, 前文, 主 = ([], '', '')
    for x, _ in 段們:
        句 = _去站名(x, 主, 前文)[0]
        主 = m[1] if (m := re.match('((?:They|He|She|It|[A-Z][a-z]+|The [a-z]+)) (?:had )?[a-z]+ \\$?\\d', 句)) else 主
        站們.append((句, x))
        前文 = 句
    中 = [句 for 句, 原 in 站們 if re.search(f"(?i)\\b{q['哪']}\\b", 原)]
    if len(中) != 1:
        return 題
    人 = next((w for x in 身 for w in re.findall('\\b[A-Z][a-z]+\\b', x) if w in q['問']), '')
    句 = re.sub(f"(?i),? ?\\b{q['哪']}\\b,? ?", ' ', 中[0]).strip()
    句 = re.sub('^(?:He|She)\\b', 人, 句) if 人 else 句
    return f"{句[:1].upper()}{句[1:]}. {q['問']}?"

def _早先說得出(題: str, 句: str) -> str:
    q = re.search(f'(?i)\\b({_先後})\\?$', 題.strip())
    return f'問的是 {q[1]} 那一次，這句說的是另一次' if q and (not re.search(f'(?i)\\b{q[1]}\\b', 句) or len({w.lower() for w in re.findall(f'(?i)\\b{_先後}\\b', 句)}) == 2) else ''
早先.說得出 = _早先說得出

def 照題(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) < 2 or not re.match('(?i)(?:how (?:many|much)\\b|(?:after|before|at|by|right|just)\\b.*, how (?:many|much)\\b)', 問):
        return 題
    刻 = '(?:(?:right|just|immediately|directly) )?(?P<刻>after|before|at|by|following)'
    q = re.fullmatch(f'(?P<問>How (?:many|much) .+?),? {刻} (?P<名>[^?]+)\\?', 問) or re.fullmatch(f'(?i:{刻}) (?P<名>[^,?]+), (?P<問>how (?:many|much) [^?]+)\\?', 問)
    if q and q['刻'].lower() == 'by' and (re.fullmatch('(?:him|her|them)', q['名']) or (q['名'][:1].isupper() and __import__('句子成分').是人名(q['名'].split()[0]))):
        return 題
    if not q or not _還有.search(q['問']) or re.search('\\b(?:than|total|altogether|in all|more|each|every)\\b|\\d', 問) or (re.search('\\b(?:did|got|gets?|goes|went)\\b', q['問']) and ' have' not in q['問']):
        return 題
    if len(re.findall(_數, 身[0])) != 1 or not (段們 := _拆站(身[1:])) or (not 2 <= len(段們) <= 6):
        return 題
    段們, 句號 = ([x for x, _ in 段們], [k for _, k in 段們])
    主 = m[1] if (m := re.match('((?:They|He|She|It|[A-Z][a-z]+|The [a-z]+(?: [a-z]+)?)) [a-z]+ \\$?\\d', _去站名(段們[0], '', '', q['名'])[0])) else ''
    站們, 前文 = ([], '')
    for x, k in zip(段們, 句號):
        站們.append((*_去站名(x, 主, 前文, q['名']), k))
        前文 = 站們[-1][0]
    if not (號們 := _同一站(站們)) or max(號們) < 1:
        return 題
    合 = [[i for i, h in enumerate(號們) if h == k] for k in range(max(號們) + 1)]
    名們 = [' '.join((f'{站們[i][1]} {段們[i]}' for i in 組)) for 組 in 合]
    時候 = [' '.join((站們[i][1] for i in 組 if 站們[i][1])) for 組 in 合]
    有前後 = any((re.match('(?i) ?(?:before|after)\\b', x) for x in 時候))
    嚴 = q['刻'].lower() == 'before'
    幾 = _照時候(q['名'], 時候, 嚴) if 有前後 else None
    照時 = 幾 is not None
    if 幾 is None:
        幾 = _是哪一站(q['名'], 名們)
    if 幾 is None:
        幾 = _照時候(q['名'], 時候, 嚴)
        照時 = 幾 is not None
    第 = [_第幾[w] for _, 站, _, _ in 站們 for w in _字(站) if w in _第幾]
    if 幾 is None or 第 != sorted(第):
        return 題
    留 = [站們[i] for i, h in enumerate(號們) if h < 幾 + (1 if 照時 else not 嚴)]
    頭 = re.sub('(?<=\\bstarts) (?:on )?[A-Z][a-z]+day(?= with\\b)| (?:at|in|on|from) (?:the )?(?!\\w* ?\\d)(?:[a-z]+|[A-Z][a-z]+)\\.$', lambda m: '.' if m[0].endswith('.') else '', 身[0])
    頭 = 頭 if re.search(_數, 頭) else 身[0]
    問句 = q['問'][:1].upper() + q['問'][1:]
    尾 = '' if re.search('\\b(?:remain\\w*|left|aboard|on board|now|still)$', 問句) else ' now'
    return ' '.join([頭, *(f'{x[0]}.' for x in 留), f'{問句}{尾}?'])

def _照題說得出(題: str, 句: str) -> str:
    return '問的是其中一站，這句說的是那以後的事' if 照題(題) != 題 and 句 not in 照題(題) else ''
照題.說得出 = _照題說得出
