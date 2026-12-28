# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(文: str, 們) -> bool:
    return any((re.search(f'(?i)(?<![\\w-]){re.escape(w)}(?![\\w-])' if w[0].isalpha() and "'" not in w else re.escape(w), 文) for w in 們))

def 照題(題: str) -> str:
    return _認(題)[0] or 題

def 缺什麼(題: str) -> str:
    return _認(題)[1]

def _認(題: str) -> tuple:
    import 接基本行
    import 英文拆接
    import 題文正規
    from 還剩幾個要做 import _單數
    題2 = 英文拆接.大數字(題, 2)
    m = re.search('(?<![\\w.])(?P<幾>\\d+) (?:[a-z]+ ){0,2}out of (?P<每>every |each )?(?:the |his |her |their )?(?P<全>\\d+)(?: (?P<物>[a-z]+(?: [a-z]+)?))?', 題2)
    if not m or 接基本行.中文題(題) or re.search('[%$/:]|\\d\\.\\d', 題2) or _有(題2.replace(m[0], ''), 字()['還有別的算法']):
        return ('', '')
    *_, 問 = 題文正規.切句(題2)
    問 = re.split('(?i)\\bif [^,?]*,', 問)[-1]
    if not re.search('(?i)\\bhow many\\b', 問):
        return ('', '')
    幾, 全, 另 = (int(m['幾']), int(m['全']), re.findall('(?<![\\w.])\\d+(?! ?(?:st|nd|rd|th)\\b)', 題2[:m.start()] + ' ' + 題2[m.end():]))
    物 = {_單數(w) for w in (m['物'] or '').split()}
    if 幾 > 全:
        return ('', f'{全} 個裡不可能有 {幾} 個')
    剩 = 'not ' if _有(問, 字()['不是那幾個']) else ''
    if m['每'] and (not 剩) and (其餘 := re.search('(?i)\\b(?:the rest|the remaining|(?:all )?the others?)\\b([^.?]*)', 題2[m.end():])):
        那段, 餘段 = ({_單數(w) for w in re.findall('[a-z]+', x.lower())} - 物 for x in (題2[m.end():m.end() + 其餘.start()], 其餘[1]))
        問字 = {_單數(w) for w in re.findall('[a-z]+', 問.lower())} - 物 - {'the', 'a', 'in', 'on', 'are', 'is', 'of', 'and', 'how', 'many', 'do', 'does', 'have', 'has', 'all', 'with'}
        if 問字 & 餘段 - 那段 and (not 問字 & 那段 - 餘段):
            剩 = 'not '
        elif 問字 & 餘段 or re.search('\\b(?:un|non)[a-z]+|\\bnot\\b', 問):
            return ('', '')
    if m['每']:
        if not 另:
            return ('', f"題目沒說一共有幾個 {m['物'].split()[0]}" if m['物'] else '')
        if len(另) == 1 and int(另[0]) * 幾 % 全 == 0 and re.search(f"\\b{另[0]} (?:[a-z]+ ){{0,2}}(?:{'|'.join(map(re.escape, (m['物'] or 'x').split()))})\\b", 題2):
            return (f'{幾}/{全} of the marbles are red. There are {另[0]} marbles. How many marbles are {剩}red?', '')
        return ('', '')
    問的 = re.search('(?i)\\bhow many ((?:[a-z]+ )?[a-z]+)', 問)
    if 另 or not 剩 or (物 and (not {_單數(w) for w in 問的[1].lower().split()} & 物)):
        return ('', '')
    return (f'There are {全} marbles. {幾} of the marbles are red. How many marbles are not red?', '')
