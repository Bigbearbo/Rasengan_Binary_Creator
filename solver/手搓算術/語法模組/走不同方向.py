# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(類: str, 文: str):
    return re.search(f"(?i)\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))})\\b", 文)

def _哪邊(片: str) -> tuple | None:
    有 = {(線, 號) for 線, 字們 in _字()['線'].items() for 字, 號 in 字們.items() if re.search(f'(?i)\\b{字}\\b', 片)}
    return 有.pop() if len(有) == 1 else None

def _幾段(身: str) -> list | None:
    import 單位換算
    出, 誰 = ([], '')
    for 片 in re.split('(?i)[.;] |,? (?:and|but|while|then) (?:then )?(?=[^.;]*\\d)|, (?=[^.;]*\\d)', 身.rstrip(' .')):
        數們 = re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?', 片)
        頭 = re.match('(?i)(?:then |next |after that |finally |first ),? ?', 片)
        主 = re.match('(?i)(?P<誰>one|the other|the (?:first|second)|he|she|it|(?:the |a |an )?[a-z]+)\\b(?: [a-z]+)?? (?:then )?[a-z]+(?: another| for| about)? \\d', 片[頭.end() if 頭 else 0:])
        if not 數們:
            continue
        m = re.search('(?<![\\w.])(?P<數>\\d[\\d,]*(?:\\.\\d+)?) (?P<單>[a-z]+)', 片)
        u = m and 單位換算.單位(m['單'])
        if len(數們) == 1 and re.match('2 [a-z]+ [a-z]+', 片) and (not u) and (not _哪邊(片)):
            continue
        if len(數們) != 1 or (not u and (not re.fullmatch('blocks?|steps?|paces?|squares?', m['單'] if m else ''))) or (u and (not u.dim.startswith('長'))):
            return None
        名 = 主['誰'].lower() if 主 else 誰
        if 名 in ('he', 'she', 'it', 'they'):
            名 = 誰
        誰 = 名
        邊 = _哪邊(片)
        if 出 and (not 邊) and (反 := (_有('相反', 片) or _有('相同', 片))):
            邊 = (出[-1][3], 出[-1][4] * (-1 if _有('相反', 片) else 1))
        elif not 出 and (not 邊) and re.search('(?i)\\bin (?:one|a) direction\\b', 片):
            邊 = ('一條線', 1)
        if not 邊:
            return None
        出.append((名, m['數'].replace(',', ''), u.english[1] if u else re.sub('s?$', 's', m['單'], count=1), *邊))
    return 出

def 方向的字() -> frozenset:
    return frozenset((w for 邊 in _字()['線'].values() for w in 邊))

def 照題(題: str) -> str:
    if re.search('[\\u4e00-\\u9fff%:$]', 題) or not re.search('(?i)\\bhow (?:far|many|much)\\b', 題):
        return 題
    import 長方水箱
    import 題文正規
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    身 = 長方水箱.寫成數(re.sub('\\bOne(?= (?:train |car |bus |boy |girl |boat |bird |person |of them )?[a-z]+ )', 'The first', ' '.join((x if x.endswith('.') else x + '.' for x in 句))))
    if not 句 or not 問.endswith('?') or re.search('\\d|\\b(?:before|after|until)\\b', 問) or _有('看不懂', 身) or _有('看不懂', 問):
        return 題
    段 = _幾段(身)
    if 段 and len(段) > 1 and (len({(x[0], x[2]) for x in 段}) == 1) and re.search('(?i)\\bhow (?:far|many [a-z]+) (?:did|does|do) (?:he|she|it|they|the [a-z]+|[A-Z][a-z]+) [a-z]+ (?:to the )?[a-z]+(?: in all| in total| altogether)?\\?$', 問) and (邊 := _哪邊(問)) and (邊[0] not in ('前後',)):
        們 = [x[1] for x in 段 if x[3:] == 邊]
        return ' '.join((f'Tom walks {n} {段[0][2]}.' for n in 們)) + f' How many {段[0][2]} does Tom walk in all?' if 們 else 題
    if 段 and len(段) > 1 and (len({(x[0], x[2]) for x in 段}) == 1) and (not _哪邊(問)) and re.search('(?i)\\bhow (?:far|many [a-z]+) (?:did|does|do|has) (?:he|she|it|they|the [a-z]+|[A-Z][a-z]+) [a-z]+(?: in all| in total| altogether)?\\?$', 問) and re.search('(?i)\\b(?:in all|in total|altogether)\\b', 問):
        return ' '.join((f'Tom walks {x[1]} {x[2]}.' for x in 段)) + f' How many {段[0][2]} does Tom walk in all?'
    if not 段 or len(段) < 2 or len({x[2] for x in 段}) != 1 or (len({x[3] for x in 段}) != 1):
        return 題
    if (早 := re.search('\\bbefore\\b(.*)', 問)):
        if len(段) < 3 or not re.match(' (?:the|his|her|its) last (?:[a-z]+ )?(?:leg|part|stretch|section|walk|run|move)\\?', 早[1]):
            return 題
        段 = 段[:-1]
    人 = list(dict.fromkeys((x[0] for x in 段)))
    單 = 段[0][2]
    if len(人) == 2 and re.search('(?i)\\b(?:apart|between them|from each other|away from [A-Z]|from [A-Z][a-z]+)\\b', 問) and re.search('(?i)\\b(?:start|starts|started|leave|leaves|left|from|at|begin|began|depart|departed)\\b[^.]*\\bsame (?!time\\b(?! and)|direction|way|speed|distance)[a-z]+', 身):
        淨 = {誰: sum((x[4] * float(x[1]) for x in 段 if x[0] == 誰)) for 誰 in 人}
        乙 = [(x[1], x[4] * (1 if x[0] == 人[0] else -1)) for x in 段]
        合 = 淨[人[0]] - 淨[人[1]]
    elif len(人) == 1 and re.search('(?i)\\bfrom\\b', 問) and _有('問離起點', 問) or (len(人) == 1 and _有('問離起點', 問) and re.search('(?i)\\baway\\b', 問)):
        乙 = [(x[1], x[4]) for x in 段]
        合 = sum((號 * float(n) for n, 號 in 乙))
    else:
        return 題
    if 合 < 0:
        乙 = [(n, -號) for n, 號 in 乙]
    乙.sort(key=lambda x: -x[1])
    if 合 == 0 or 乙[0][1] < 0:
        return 題
    移 = ' '.join((f"The distance {('rises' if 號 > 0 else 'falls')} {n} {單}." for n, 號 in 乙[1:]))
    return f'The distance is {乙[0][0]} {單}. {移} What is the distance now?'

def 照中文(題: str) -> str:
    中 = _字()['中文']
    們 = lambda k: '|'.join(sorted(map(re.escape, 中[k]), key=len, reverse=True))
    段們 = [x.strip() for x in re.split('[，。；！？]', 題) if x.strip()]
    路 = [m for x in 段們[:-1] for m in re.finditer(f"([往向朝])([{'|'.join(中['方向'])}])(?:方|邊|面)?[^\\d，往向朝]{{0,3}}? ?(\\d+) ?({們('單位')})", x)]
    if len(路) < 2 or len(路) != len(re.findall('\\d+', 題)) or len({m[4] for m in 路}) != 1 or (not re.search(f'(?:幾|多少) ?{路[0][4]}', 段們[-1])):
        return 題
    單, 走 = (中['單位'][路[0][4]], [(m[3], 中['方向'][m[2]]) for m in 路])
    兩個 = re.search(們('另一個'), 題)
    if not 兩個 and re.search(們('問離起點'), 段們[-1]):
        return ' Then he walks '.join((f'{n} {單} {向}.' if i else f'Tom walks {n} {單} {向}.' for i, (n, 向) in enumerate(走))) + ' How far is he from his starting point?'
    if 兩個 and len(走) == 2 and re.search(們('同一個地方'), 題) and re.search(們('問兩個離多遠'), 段們[-1]):
        return f'Two trains leave from the same place. One goes {走[0][0]} {單} {走[0][1]} and the other goes {走[1][0]} {單} {走[1][1]}. How far apart are they?'
    return 題
