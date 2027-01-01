# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    import 規則語言
    return {**json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')), '第幾': {w: int(v) for w, v in 規則語言.值('量·順位·序詞', '序').items()}}

def _們(鍵: str) -> str:
    return '|'.join(sorted(map(re.escape, 字()[鍵]), key=len, reverse=True))

def _第(字串: str) -> int:
    return int(字()['第幾'].get(字串.lower()) or re.sub('\\D', '', 字串))

def 照題(題: str) -> str:
    return _認(題)[0] or 題

def 照中文(題: str) -> str:
    表 = 字()['中文']
    們 = lambda 鍵: '|'.join(sorted(map(re.escape, 表[鍵]), key=len, reverse=True))
    原題, 題 = (題, re.sub('(?<!\\d)1 ?(?=[列排隊行](?!\\d))', '一', 題))
    段們 = [x for x in re.split('[，。；？！?]', 題) if x.strip()]
    if len(段們) < 2 or not re.search(們('排著'), 題) or re.search('\\d[.:/%]\\d|\\d ?時|分鐘', 題):
        return 原題
    *身, 問 = 段們
    誰們, 全, 用, 最近 = ({}, None, 0, '')
    格 = lambda 誰: 誰們.setdefault(誰, {'前': None, '後': None})
    for 段 in 身:
        名 = re.match(f"\\s*(?P<誰>[^\\d第]{{1,4}}?)(?:的)?(?:排在|站在|坐在|排|{們('從前面')}|{們('從後面')}|{們('前面')}|{們('後面')}|是第)", 段)
        名 = re.search(f"(?:{們('從前面')}|{們('從後面')})[^\\d第]{{0,3}}?(?:過來|起來|來|起)(?P<誰>[^\\d第排]{{2,4}}?)(?:排|站|坐|是第)", 段) or 名
        名 = None if 名 and re.match(f"從|{們('從前面')}|{們('從後面')}", 名['誰']) else 名
        誰 = 名['誰'] if 名 and (not re.fullmatch(們('他'), 名['誰'])) else 最近
        if (m := (re.search(f"(?:(?P<前>{們('從前面')})|(?P<後>{們('從後面')}))[^\\d第]{{0,10}}第 ?(?P<數>\\d+) ?[個位名]", 段) or re.search('(?P<前>)(?P<後>)第 ?(?P<數>\\d+) ?[個位名]', 段))):
            最近, 邊, 幾 = (誰, '後' if m['後'] else '前', int(m['數']) - 1)
        elif (m := re.search(f"(?:(?P<前>{們('前面')})|(?P<後>{們('後面')}))[^\\d]{{0,4}}有 ?(?P<數>\\d+) ?[個位名]", 段)):
            最近, 邊, 幾 = (誰, '後' if m['後'] else '前', int(m['數']))
        elif (m := re.search('(?:有|共|^|排了|站了) ?(\\d+) ?[個位名]', 段)):
            if 全 is not None:
                return 原題
            全, 用 = (int(m[1]), 用 + 1)
            continue
        else:
            最近 = 誰 if 名 else 最近
            continue
        if not 誰 or 格(誰)[邊] is not None:
            return 原題
        格(誰)[邊] = 幾
        用 += 1
    if len(誰們) != 1 or 用 != len(re.findall('\\d+', 題)):
        return 原題
    g = _用全部補(誰們, 全)[next(iter(誰們))]
    問前, 問後 = (re.search(們(k), 問) for k in ('前面', '後面'))
    if bool(問前) != bool(問後) and '第' not in 問:
        加 = [g['前' if 問前 else '後']]
    elif not 問前 and (not 問後) and (全 is None) and ('第' not in 問) and re.search(們('問全部'), 問):
        加 = [g['前'], g['後'], 1]
    else:
        return 原題
    if None in 加 or min(加) < 0:
        return 原題
    return ''.join([表['先有'].format(加[0]), *(表['進來'].format(n) for n in 加[1:] if n), 表['問']])

def _用全部補(誰們: dict, 全) -> dict:
    for g in 誰們.values():
        if 全 is not None:
            g['前'], g['後'] = (g['前'] if g['前'] is not None else None if g['後'] is None else 全 - 1 - g['後'], g['後'] if g['後'] is not None else None if g['前'] is None else 全 - 1 - g['前'])
    return 誰們

def 缺什麼(題: str) -> str:
    return _認(題)[1]

def _認(題: str) -> tuple:
    import 接基本行
    import 英文拆接
    import 題文正規
    if 接基本行.中文題(題) or not re.search(f"(?i)\\b(?:{_們('前面')}|{_們('後面')}|{_們('從前面')}|{_們('從後面')}|in line|in the line|place|position|between)\\b", 題):
        return ('', '')
    *身, 問 = 題文正規.切句(英文拆接.大數字(題, 2)) or ['']
    問 = re.sub('(?i)\\bthe (?:2|two)(?: of them)?(?=[ ?])', 'them', 問) if 'between' in 問 else 問
    序 = f"(?P<第>\\d+(?:st|nd|rd|th)|{'|'.join(字()['第幾'])})"
    文, 誰們, 全, 用 = (' '.join(身), {}, None, 0)
    if not 身 or re.search('[%$/]|\\d\\.\\d|\\d:\\d', 題) or (not re.search(f"(?i)\\b(?:{_們('排著')})\\b", 題)):
        return ('', '')
    格 = lambda 誰: 誰們.setdefault(誰, {'前': None, '後': None})
    最近 = ''
    for 段 in re.split('[.;]\\s*|,? and (?=\\d|[A-Z][a-z]+ is)|, (?=\\d|[A-Z])', 文):
        if (名 := re.findall('\\b(?!(?:There|The|In|A|An|If|He|She|His|Her|They|At|On|One|Two|Three)\\b)[A-Z][a-z]+\\b', 段)):
            if len(set(名)) > 1:
                return ('', '')
            最近 = 名[0]
        for m in re.finditer(f"(?i)\\b{序}\\b(?: (?:in line|place|person|one|chair|seat|position|car|spot))*(?: (?P<端>{_們('從前面')}|{_們('從後面')}))?", 段):
            if not 最近 or (m['第'].lower() in ('first', 'second') and re.search('(?i)\\b(?:at|the) (?:first|second) (?:day|week|time|stop)', 段)):
                return ('', '')
            邊 = '後' if m['端'] and re.fullmatch(_們('從後面'), m['端'], re.I) else '前'
            格(最近)[邊] = _第(m['第']) - 1
            用 += bool(re.search('\\d', m['第']))
        for m in re.finditer(f"(?i)\\b(?P<數>\\d+) (?:[a-z]+ ){{0,3}}?(?:(?P<前>{_們('前面')})|(?P<後>{_們('後面')}))\\b", 段):
            if not 最近:
                return ('', '')
            格(最近)['前' if m['前'] else '後'] = int(m['數'])
            用 += 1
        if not re.search(f"(?i)\\b(?:{_們('前面')}|{_們('後面')})\\b", 段) and (m := re.search('(?i)(?:there (?:are|were) |(?:a|the) (?:line|row|queue) (?:of|with|has) |race (?:of|with) |^)(\\d+)(?![a-z\\d])(?: [a-z]+)?', 段)):
            if 全 is not None:
                return ('', '')
            全 = int(m[1])
            用 += 1
    if 用 != len(re.findall('\\d+', 文)) or re.search('\\d', 問) or (not 誰們):
        return ('', '')
    _用全部補(誰們, 全)
    問的人 = [n for n in 誰們 if n in 問] or (list(誰們) if len(誰們) == 1 or (len(誰們) == 2 and re.search('(?i)\\bbetween (?:them|the two|these two|those two|both)\\b', 問)) else [])
    答 = _問(問, 誰們, 問的人, 全)
    if not 答:
        return ('', '')
    if None in 答[0]:
        return ('', '題目沒說一共有幾個在排')
    if any((n < 0 for n in (*答[0], *答[1]))) or sum(答[0]) - sum(答[1]) < 0:
        return ('', '前面、後面加起來比全部還多，數對不起來')
    進, 出 = 答
    return (' '.join([f'There were {進[0]} people in the room.', *(f"{n} more {('person' if n == 1 else 'people')} came into the room." for n in 進[1:] if n), *(f"{n} {('person' if n == 1 else 'people')} left the room." for n in 出 if n), 'How many people are in the room now?']), '')

def _問(問: str, 誰們: dict, 人們: list, 全) -> tuple:
    if re.search('(?i)\\bbetween\\b', 問) and len(人們) == 2:
        甲, 乙 = sorted((誰們[n]['前'] for n in 人們), key=lambda x: (x is None, x))
        return ([乙], [甲, 1]) if None not in (甲, 乙) else ()
    if len(人們) != 1:
        return ()
    g = 誰們[人們[0]]
    if re.search(f"(?i)\\bhow many .*\\b(?:{_們('前面')})\\b", 問):
        if 全 is not None and g['後'] is not None:
            return ([全], [g['後'], 1])
        return ([g['前']], [])
    if re.search(f"(?i)\\bhow many .*\\b(?:{_們('後面')})\\b", 問):
        if 全 is not None and g['前'] is not None:
            return ([全], [g['前'], 1])
        return ([g['後']], [])
    if re.search('(?i)\\bhow many (?:[a-z]+ ){1,2}(?:are|were) (?:there )?(?:in|standing|waiting)\\b', 問) and 全 is None:
        return ([g['前'], g['後'], 1], [])
    return ()
