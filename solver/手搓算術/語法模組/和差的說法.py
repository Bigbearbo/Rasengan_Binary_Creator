# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
import 載入
import 詞形
from 基本.查 import 字式
_n = '\\$?\\d+(?:\\.\\d+)?'
_每 = 字式('每一個')
_共 = '\\b(?:together|altogether|combined|in all|in total|total|between them|both)\\b'
_不算名 = {'the', 'a', 'an', 'of', 'one', 'other', 'his', 'her', 'their', 'its', 'on', 'in', 'at', 'for', 'than', 'with', 'two', '2', 'and', 'piece', 'it', 'he', 'she', 'they', 'did', 'does', 'do', 'had', 'have', 'has', 'is', 'are', 'was', 'were', 'that', 'there', 'away', 'back', 'out', 'up', 'down'}

@lru_cache(1)
def _向() -> dict:
    出 = {}
    for d in _找(json.loads(載入.檔('英文階梯/高層詞碼.json').read_text(encoding='utf-8'))):
        出.update({w: '多' if d['名'] == '比·多' else '少' for w in d['說法'] if w.isalpha() and w.endswith(('er', 'more', 'less'))})
    價 = json.loads(載入.檔('共用線_價目.json').read_text(encoding='utf-8'))['和差字']['向']
    出.update({k: '多' if v == 'more' else '少' for k, v in 價.items()})
    return 出

def _找(o):
    if isinstance(o, dict):
        if o.get('名') in ('比·多', '比·少'):
            yield o
        for v in o.values():
            yield from _找(v)
    elif isinstance(o, list):
        for v in o:
            yield from _找(v)

@lru_cache(1)
def _式們() -> list:
    比 = '|'.join(sorted(_向(), key=len, reverse=True))
    單 = '(?: (?P<單>[a-z]+))?'
    return [re.compile(f'(?P<甲>.*?)(?<![\\w.$])(?P<差>{_n}){單} (?P<比>{比})(?: expensive)?(?: (?P<甲二>(?:[a-z]+ )*?[a-z]+))?? than (?P<乙>.+)$', re.I), re.compile(f'(?P<甲>.*?)\\b(?P<動>out[a-z]+) (?P<乙>.+?) by (?P<差>{_n}){單}$', re.I), re.compile(f'(?P<甲>.*?)\\bdiffer(?:s|ing)?(?: in [a-z]+)? by (?P<差>{_n}){單}$', re.I)]
from 詞形 import 單 as _單

def _字(s: str) -> set:
    return {_單(w) for w in re.findall('[A-Za-z]+|\\d+', s)} - _不算名

def _切主詞(甲: str) -> tuple:
    from 基本.查 import 動作類
    詞們 = 甲.split()
    是動 = lambda w: (原 := 詞形.動詞原形(w.lower())) and (原 in ('be', 'have', 'do') or (原 != w.lower() and bool(動作類(原))))
    k = next((i for i, w in enumerate(詞們) if 是動(w) and (i or w.lower().endswith('ing'))), None)
    if k is None and re.fullmatch('[A-Z][a-z]+ [a-z]+', 甲.strip()) and (詞形.動詞原形(詞們[1]) == 詞們[1]):
        return (詞們[0], '')
    if k is None:
        return (甲, '')
    return (' '.join(詞們[:k]), ' '.join((w for w in 詞們[k + 1:] if not 是動(w) and w.lower() not in ('only', 'just', 'exactly'))))

def _分兩邊(甲: str, 乙: str) -> tuple:
    a, b = (_字(甲), _字(乙))
    return (a - b, b - a)

def _拆(句們: list) -> list:
    出 = []
    for s in 句們:
        s = s.rstrip('.')
        if (m := re.match('(.*\\d.*), and ((?:there|the|an?|[A-Z][a-z]+|one)\\b.*\\d.*)$', s)):
            出 += _拆([m[1], m[2]])
            continue
        出 += [x.strip() for x in re.split('(?:, | )(?=with (?:the |one |1 |[A-Z]|\\d))|, (?=(?:one|1) \\d|(?:one|1) [a-z]+ \\d|[a-z]+ing \\S*\\d|there are \\S*\\d)| (?=differing by)', s) if x.strip()]
    return 出

def _比那段(s: str):
    return next((m for 式 in _式們() if (m := 式.match(re.sub('^with ', '', s)))), None)

def 照題(題: str) -> str:
    import 和差的認字
    return 新 if (新 := _照句型(題)) != 題 else 和差的認字.換(題) or 題

def _照句型(題: str) -> str:
    import 和差的認字
    if not re.search(f"\\b(?:{'|'.join(_向())}|out[a-z]+|differ[a-z]*)\\b", 題, re.I) or re.search(f'\\b(?:{_每}|times|twice|half|if|after|then|average)\\b|%', 題, re.I):
        return 題
    import 題文正規
    from 比例的說法 import _寫成數字
    句們 = [re.sub('^(?:Together|Altogether|Combined|In all|Between them),? (?=[A-Z])', 'Together ', _寫成數字(x.strip())) for x in 題文正規.切句(題) if x.strip()]
    句們 = [re.sub('\\b(?!(?:The|These|Those|His|Her|Their|My|Its|All|On|In|At|Of|For|Over|How|What)\\b)[A-Z][a-z]+ ([A-Z]|\\d+)\\b(?!-)', lambda m: 'Label' + 'abcdefghij'[int(m[1]) % 10] if m[1].isdigit() else 'Label' + m[1].lower() * 2, x) if re.search('\\b([A-Z][a-z]+) (?:[A-Z]|\\d+)\\b.*\\b\\1 (?:[A-Z]|\\d+)\\b', x) or k else x for k, x in enumerate(句們)]
    if len(句們) not in (2, 3) or 和差的認字.做的不同件事(句們[:-1]):
        return 題
    問 = re.sub('^Find the (.+)\\.$', 'What is the \\1?', 句們[-1])
    if not re.match('(?:How|What) ', 問) or re.search('\\bhow (?:much|many) (?:more|less|fewer|longer|heavier)\\b', 問, re.I) or re.search('\\bthan\\b|\\b(?:altogether|in all|in total|they|both|total|difference)\\b', 問):
        return 題
    段們 = _拆(句們[:-1])
    比段 = [(i, m) for i, s in enumerate(段們) if (m := _比那段(s))]
    if len(比段) != 1:
        return 題
    i, m = 比段[0]
    d = m.groupdict()
    共段 = ' '.join((s for j, s in enumerate(段們) if j != i))
    if re.match('(?:Of|Among) [^,]+, [A-Z][a-z]+ (?:[A-Z] |\\d+ )?[a-z]+ \\$?\\d', 共段):
        return 題
    幾個數 = lambda s: [x for x in re.findall(f'(?<![\\w.])({_n})', s) if x not in ('1', '2')]
    數 = 幾個數(共段)
    if len(數) != 1 or 幾個數(d['甲'] + ' ' + (d.get('甲二') or '') + ' ' + (d.get('乙') or '')):
        return 題
    全, 差 = (數[0], d['差'])
    if '$' in 全 + 差:
        物 = 'dollars'
    else:
        u = re.search(f'{re.escape(全)}[- ]([a-z]+)', 共段)
        後們 = re.findall('[a-z]+', (re.search(f'{re.escape(全)}((?: [a-z]+){{1,3}})', 共段) or [''])[0])
        多 = next((w for w in 後們 if _單(w) != w), '')
        物 = d.get('單') if d.get('單') and d['單'].lower() not in _向() else ''
        後 = (d.get('甲二') or '').split()
        import 句子成分
        from 大類小類 import _是一種
        if len(後) == 1 and _單(後[0]) != 後[0] and 多 and (_單(多) != _單(後[0])) and 句子成分.是人名((d.get('乙') or '').strip()) and (not _是一種(_單(後[0]), _單(多))) and (not _是一種(_單(多), _單(後[0]))):
            return 題
        物 = 物 or (後[0] if len(後) == 1 and _單(後[0]) != 後[0] and (not u) else '') or 多 or (u[1] if u else '')
        if not 物 or (d.get('單') == 物 and _單(物) not in {'year' if _單(w) == 'age' else _單(w) for w in re.findall('[a-z]+', 共段)}):
            return 題
    import 文法部件
    import 詞形通用
    物 = 詞形通用.生(_單(物), 'n', '複')
    if float(全.lstrip('$')) <= float(差.lstrip('$')):
        return 題
    if d.get('比'):
        d['甲'], 夾 = _切主詞(d['甲'])
        if 夾:
            return 題
    甲, 乙 = (' '.join((x for x in (d['甲'], d.get('甲二') or '') if x)), d.get('乙') or '')
    無名 = '動' not in d and '比' not in d or (re.search('\\bone\\b|\\b1\\b', d['甲'] or m['甲'], re.I) is not None and re.match('the other\\b', 乙) is not None)
    if '動' in d and d['動']:
        向 = '多'
    else:
        向 = '多' if '比' not in d else _向()[d['比'].lower()]
    兩份 = re.search('\\b(?:2|two) (?:[a-z]+ )*[a-z]+\\b', 共段, re.I) is not None
    問字 = _字(問)
    大小 = {w: v for w, v in _向().items() if re.search(f'\\b{w}\\b', 問, re.I) and w not in 字式('比多少')}
    if 無名:
        if not 兩份 or len(set(大小.values())) != 1:
            return 題
        求 = 大小.popitem()[1]
    else:
        a, b = _分兩邊(甲, 乙)
        from 基本.查 import 動作類
        尾 = d['甲'].split()
        動字 = {_單(尾[-1])} if len(尾) > 1 and _單(尾[-2]) != 尾[-2].lower() and 動作類(詞形.動詞原形(尾[-1].lower()) or '') else set()
        a, b = (a - _字(物) - 動字, b - _字(物) - 動字)
        if not a or not b:
            return 題
        共字 = _字(共段)
        一起 = re.search(_共, 共段, re.I) is not None
        if not (a & 共字 and b & 共字):
            a, b = (a - 共字, b - 共字)
            if not a or not b:
                return 題
        兩邊都在 = bool(a & 共字) and bool(b & 共字) and (一起 or 兩份 or re.search('\\band\\b', 共段) is not None)
        三邊 = re.search('[A-Za-z]+, (?:[a-z]+ )*[A-Za-z]+, and |\\b(?:3|4|5)\\b', 共段) is not None
        一群 = not (a | b) & 共字 and (兩份 or (re.match('(?:In an? [a-z]+ of|An? [a-z]+ has|There are)\\b', 共段) is not None and re.search('\\bthere (?:are|were)$|\\bwith$', m['甲'].strip() or 'with') is not None) or re.match('(?:Together|Over (?:2|two) days)', 共段) is not None or (re.match('Together', 共段) is not None))
        他們 = re.search('\\bthey\\b|\\bthe (?:2|two)\\b', 共段, re.I) is not None and 一起
        if 三邊 or not (兩邊都在 or 一群 or 他們):
            return 題
        中a, 中b = (bool(a & 問字), bool(b & 問字))
        if 中a == 中b:
            return 題
        求 = 向 if 中a else '少' if 向 == '多' else '多'
        if 大小.keys() - a - b:
            return 題
    全, 差 = (全.lstrip('$'), 差.lstrip('$'))
    物 = 'dollars' if {'度量', '時間', '單位'} & {*文法部件.型別(_單(物))} else 物
    import 句子成分
    import 題文正規
    人 = [w for w in dict.fromkeys(re.findall('\\b[A-Z][a-z]+\\b', 題)) if 句子成分.是人名(w)]
    問的 = [w for w in 人 if re.search(f'\\b{w}\\b', 題文正規.切句(題)[-1])]
    甲, 乙 = ('Ann', 'Ben')
    if len(人) == 2 and len(問的) == 1:
        別 = next((w for w in 人 if w != 問的[0]))
        甲, 乙 = (問的[0], 別) if 求 == '多' else (別, 問的[0])
    return f"{甲} and {乙} have {全} {物} in all. {甲} has {差} more {物} than {乙}. How many {物} does {(甲 if 求 == '多' else 乙)} have?"
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(照題(q))
