# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
import 詞形
import 題文正規
from 基本.查 import 用處的字
from 移轉讀者 import 切詞
from 讀者寫行 import 一句
_那裡有 = re.compile('(?:In|At) (?P<處>an? [a-z]+(?: [a-z]+)?) of (?P<幾>\\d[\\d,]*) (?P<物>[a-z]+(?: [a-z]+)?), (?P<後>.+)')
_幾個的一群 = re.compile('^(?:an?|the) [a-z]+(?: [a-z]+)? of (\\d[\\d,]* [a-z]+)$')
_甲或乙 = re.compile('^(?P<前>.+?),? (?:and )?(?:that|which|who|they|all(?: of them)?|every [a-z]+|each [a-z]+)(?: all)? (?:is|are|were|was) (?:all )?(?:only|either) (?P<甲>[a-z]+) or (?P<乙>[a-z]+)\\.$')
_全或沒 = re.compile('^(?:0|100) ?(?:%|percent)$')
_冠 = 用處的字('一個') | {'the'}

def _佔的字() -> list:
    return sorted((x.split() for x in json.loads((Path(__file__).resolve().parents[1] / '字義.json').read_text(encoding='utf-8'))['佔']['字']), key=len, reverse=True)

def _在哪(低: list, 從: int, 詞們: list) -> tuple:
    return next(((i, len(w)) for i in range(從, len(低)) for w in 詞們 if 低[i:i + len(w)] == w), (-1, 0))

def _幾成(字: list, i: int) -> int:
    if i + 1 < len(字) and 字[i].低 == 'all' and (字[i + 1].低 == 'of'):
        return i + 1
    if i >= len(字) or not 字[i].數 or 字[i].數.值 in (None, 'x'):
        return 0
    k = i + 1
    if k < len(字) and 字[k].低 in ('percent', '%'):
        return k + 1
    if _全或沒.match(str(字[i])):
        return k
    值 = F(字[i].數.值)
    return k if 0 < 值 <= 1 and ('%' in 字[i] or 值 < 1) else 0

def _一段(句: str, 字: list) -> str:
    低 = [w.低 for w in 字]
    文 = lambda a, b: 句[字[a].起:字[b - 1].止]
    i, n = _在哪(低, 1, _佔的字())
    被 = i > 0 and 低[i:i + 2] == ['made', 'up'] and (低[i - 1] in ('is', 'are', 'was', 'were'))
    if 被 and 低[i + 2:i + 3] == ['of'] and (k := _幾成(字, i + 3)) and (k < len(字)) and (not any((w.數 or w.低 == 'and' for w in 字[k:]))) and (not any((w.數 for w in 字[:i - 1]))):
        return f'{文(i + 3, k)} of {句[0].lower()}{句[1:字[i - 2].止]} are {文(k, len(字))}.'
    if 被:
        頭起 = int(低[0] in ('exactly', 'about', 'only'))
        k = _幾成(字, 頭起)
        if not k or 低[k] != 'of' or 低[i + 2:i + 3] != ['of'] or (i + 3 >= len(字)) or any((w.數 for w in 字[i + 3:])):
            return ''
        return f'{文(頭起, i - 1)} are {文(i + 3, len(字))}.'
    if i < 1:
        return ''
    k = _幾成(字, i + n)
    if not k or k + 1 >= len(字):
        return ''
    群起 = k + (低[k] == 'of')
    if 低[群起:群起 + 2] in (['all', 'the'], ['all', 'of']):
        群起 += 1 if 低[群起 + 1] == 'the' else 2
    if 低[k] != 'of' and (not (低[k] in _冠 and 低[k - 1] == 'half')) or 群起 >= len(字):
        return ''
    幾個 = 字[0].數 if 字[0].數 and 字[0].數.值 not in (None, 'x') and (F(字[0].數.值).denominator == 1) and (字[0].低 not in _冠) else None
    頭 = int(bool(幾個 or 低[0] in _冠))
    誰 = 字[頭:i]
    if not 誰 or any((w.數 or not w.isalpha() for w in 誰)) or (詞形.單(誰[-1].低) in (None, 誰[-1].低) and 誰[-1].低 not in ('people', 'children', 'men', 'women', 'fish', 'sheep') and (not 幾個)):
        return ''
    同 = len(誰) > 1 and next((w for w in 低[群起:] if w not in _冠 and (not w[:1].isdigit()) and w.isalpha()), '') == 誰[-1].低
    名 = 句[誰[0].起:誰[-2 if 同 else -1].止]
    名 = 名[0].lower() + 名[1:]
    成 = 文(i + n, k)
    群字 = 文(群起, len(字))
    if len(字) == 群起 + 2 and 低[群起] in ('a', 'an'):
        群字 = f'the {字[-1]}'
    成 = '100%' if 成.lower() == 'all' else 成
    if _全或沒.match(成):
        群字 = _幾個的一群.sub('the \\1', 群字)
    換 = f'{成[0].upper()}{成[1:]} of {群字} are {名}.'
    return 換 + (f" There are {幾個.值} {名}{(' ' + 誰[-1].低 if 同 else '')}." if 幾個 else '')

def _只有兩種(句: str) -> str:
    字 = 切詞(一句(句, '佔幾成'))
    低 = [w.低 for w in 字]
    i, _ = _在哪(低, 1, [['consisting', 'only', 'of'], ['consisting', 'of', 'only'], ['made', 'up', 'only', 'of']])
    if i < 0 or len(字) != i + 6 or 低[i + 4] != 'and':
        return 句
    前 = 句[:字[i - 1].止] + '.'
    種 = [低[i + 3], 低[i + 5]]
    別 = [w for w in 種 if w not in 低[:i]]
    換 = _換(前)
    return f'{換} The rest are {別[0]}.' if len(別) == 1 and 換 != 前 else 句

def _換(句: str) -> str:
    if not 句.isascii() or not 句.endswith('.'):
        return 句
    if (m := _那裡有.match(句)):
        後 = m['後'][0].upper() + m['後'][1:]
        換 = _換(後)
        return f"There are {m['幾']} {m['物']} in {m['處']}. {換}" if 換 != 後 else 句
    字 = 切詞(一句(句, '佔幾成'))
    低, 詞們 = ([w.低 for w in 字], _佔的字())
    i, n = _在哪(低, 1, 詞們)
    if i < 0:
        return 句
    j, _ = _在哪(低, i + n, 詞們)
    if j < 0:
        return _一段(句, 字) or 句
    接 = next((k for k in range(j, i, -1) if 低[k] == 'and'), 0)
    if not 接:
        return 句
    前 = 字[:接 - (低[接 - 1] == ',')]
    甲, 乙 = (_一段(句, 前), _一段(句, 字[接 + 1:]))
    return f'{甲} {乙}' if 甲 and 乙 else 句

def _不是甲就是乙(句們: list) -> list:
    *身, 問 = 句們
    兩 = [(i, m) for i, x in enumerate(身) if (m := _甲或乙.match(x))]
    if len(兩) != 1:
        return 句們
    i, m = 兩[0]
    低 = lambda x: re.findall('[a-z]+', x.lower())
    for 說, 別 in ((m['甲'], m['乙']), (m['乙'], m['甲'])):
        提 = [k for k, x in enumerate(身) if k != i and 說 in 低(x)]
        if len(提) == 1 and 別 in 低(問) and (說 not in 低(問)) and (not any((別 in 低(x) for k, x in enumerate(身) if k != i))) and (_換(身[提[0]]) != 身[提[0]]):
            return [*身[:i], m['前'] + '.', *身[i + 1:提[0] + 1], f'The rest are {別}.', *身[提[0] + 1:], 問]
    return 句們

def 照題(題: str) -> str:
    if not any((' '.join(w) in 題.lower() for w in _佔的字())):
        return 題
    return ' '.join((_換(z) if (z := _只有兩種(s)) == s else z for s in _不是甲就是乙(題文正規.切句(題))))
