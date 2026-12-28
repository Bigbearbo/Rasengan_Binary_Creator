# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字()[項]}', 文)

def _數們(句: str) -> list:
    import 基本
    import 螺旋語 as 語
    from 基本.查 import 數是
    出 = []
    for d in 語.取欄(基本.讀(句), '數'):
        if d['值'] == 'x' or d['位'] == '' or 數是(d, '一個') or (not re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', d['值'])):
            continue
        起 = int(d['位'])
        出.append((F(d['值']), 起, 起 + len(d['原字']), '%' in d['原字'] or '/' in d['值']))
    return 出

def _段們(句: str) -> list:
    點 = [0, *(m.end() for m in re.finditer(f"(?i){字()['界']}", 句)), len(句)]
    return [(a, b) for a, b in zip(點, 點[1:]) if b > a]

def _認(句們: list, 量: str, 往哪: int=0) -> tuple | None:
    裝滿, 事, 快, 久 = (None, [], [], {})
    for 句 in 句們:
        數 = _數們(句)
        for a, b in _段們(句):
            段, 這 = (句[a:b], [k for k in 數 if a <= k[1] < b])
            for 值, 起, 迄, 幾成 in 這:
                後, 前 = (句[迄:b], 句[a:起])
                if 幾成:
                    空 = re.match('(?i)(?:%| percent)?(?: of [^,.;]{1,40}?(?: is| was| remains| still)?)?(?: still| [a-z]+ly)? empty\\b', 後)
                    滿 = re.match('(?i)(?:%| percent)?(?: of [^,.;]{1,40}?(?: is| was))?(?: [a-z]+ly)? (?:full|filled)\\b', 後) or _有('幾成是滿的', 前)
                    if not 0 < 值 < 1 or bool(空) == bool(滿):
                        return None
                    事.append(('成', 1 - 值 if 空 else 值))
                elif (m := re.match(f"(?i)[ -]({字()['時間單位']})s?\\b", 後)):
                    if not re.search('(?i)\\b(?:for|takes?|took) $', 前) or 久:
                        return None
                    久 = {'單': m[1].lower(), '值': 值}
                elif not re.match(f'[ -](?:more )?(?:{量})\\b', 後):
                    return None
                elif (m := re.match(f"[ -](?:{量})(?: of [a-z]+)? (?:per|each|every|an?) ({字()['時間單位']})\\b", 後)):
                    向 = _向(段) or 往哪
                    if not 向 or (快 and 快[0][1] != m[1]):
                        return None
                    快.append((值 * 向, m[1]))
                elif re.match(f"-(?:{量}) (?:[a-z]+ ){{0,3}}?(?:{字()['桶']}|capacity)\\b", 後) or re.search('(?i)\\bcapacity of $', 前) or re.search('(?i)\\bholds? (?:up to |at most |exactly )?$', 前) or re.match(f'[ -](?:{量})(?: of [a-z ]+)? (?:when|at most|in all when)\\b', 後):
                    if 裝滿 is not None:
                        return None
                    裝滿 = 值
                elif (向 := _向(段)):
                    事.append(('變', 向 * 值))
                elif re.search('(?i)\\b(?:there (?:is|are)|contains?|has|have) (?:only |exactly |still )?$', 前) and 裝滿 is None and ([k for k, _ in 事] == ['成']):
                    裝滿 = 值 / 事[0][1]
                    事.append(('裡面', F(0)))
                else:
                    return None
            if not 這 and _有('減', 段) and re.search('(?i)\\b(?:leaks?|drains?|evaporates?|flows? out)\\b', 段):
                return None
            if 久 and 快:
                if 快[0][1] != 久['單']:
                    return None
                事.append(('變', sum((k for k, _ in 快)) * 久['值']))
                快, 久 = ([], {})
            if _有('全滿', 段) and (not any((k[3] for k in 這))) and 事 and (事[-1][0] == '變') and ('how' not in 段.lower()):
                事.append(('成', F(1)))
    return None if 久 else (裝滿, 事, (sum((k for k, _ in 快)), 快[0][1]) if 快 else None)

def _向(段: str) -> int:
    加, 減 = (bool(_有('加', 段)), bool(_有('減', 段)))
    return 0 if 加 == 減 else 1 if 加 else -1

def 答(題: str) -> tuple:
    if not 題.isascii() or _有('不碰', 題):
        return (None, '')
    import 題文正規
    題 = re.sub('(?i)\\bat \\d+(?::\\d+)? ?[ap]\\.?m\\.?,? ', '', 題)
    *身, 問 = 題文正規.切句(題) or ['']
    if (m := re.match('(?i)(.+?), ((?:and |so )?(?:how|what)\\b.+)', 問)):
        身, 問 = ([*身, m[1] + '.'], m[2])
    說過 = {k[0] for x in 身 for k in _數們(x)}
    身文, 質 = (' '.join(身).lower(), re.search('(?i)\\b[a-z]+ of ([a-z]+)\\b(?=[^?]*(?:\\?|$))', 問))
    單們 = {{'l': 'liter', 'ml': 'milliliter', 'litre': 'liter'}.get((w := x.lower().rstrip('s')), w) for x in re.findall(f"(?i)\\d[ -]({字()['量']})\\b", 題)}
    if len(單們) > 1 or (質 and 質[1].lower() not in ('space', 'room', 'the', 'water', 'liquid', 'its', 'this', 'that', 'each') and (not re.search(f'\\b{質[1].lower()}\\b', 身文))):
        return (None, '')
    if not 身 or any((k[0] not in 說過 for k in _數們(問))) or (not (認 := _認(身, 字()['量'], 0 if not _有('問多久', 問) else -1 if re.search('(?i)\\b(?:empty|dry|drain)\\b', 問) else 1 if re.search('(?i)\\b(?:full|fill)\\b', 問) else 0))) or (not any((k == '成' for k, _ in 認[1]))):
        return (None, '')
    裝滿, 事, 快 = 認
    if any((k == '裡面' for k, _ in 事)):
        return (str(裝滿), f'裡面有的是滿 {事[0][1]}') if len(事) == 2 and _有('問裝滿', 問) else (None, '')
    前 = f"裝滿 {裝滿 or '?'}、" + '、'.join((f'滿 {v}' if k == '成' else f"{('加' if v > 0 else '少')} {abs(v)}" for k, v in 事))
    if (m := re.search("(?i)\\bwhat (percent|percentage|fraction) of (?:the|its|this) [a-z' ]+? (?:is|are|remains?) (?:still |now )?(empty|not full|full|filled)\\b", 問)):
        變 = sum((v for _, v in 事[1:]))
        if 快 or 事[0][0] != '成' or any((k == '成' for k, _ in 事[1:])) or (len(事) > 1 and 裝滿 is None) or (裝滿 and (not 0 <= 裝滿 * 事[0][1] + 變 <= 裝滿)):
            return (None, '')
        滿了 = 事[0][1] + (變 / 裝滿 if len(事) > 1 else 0)
        值 = 滿了 if m[2].lower() in ('full', 'filled') else 1 - 滿了
        return (str(值 if m[1].lower() == 'fraction' else 值 * 100), 前)
    if 裝滿 is None:
        if 快 or not _有('問裝滿', 問) or [k for k, _ in 事] not in (['成', '變', '成'], ['成', '變', '變', '成']):
            return (None, '')
        差, 變 = (事[-1][1] - 事[0][1], sum((v for k, v in 事 if k == '變')))
        return (str(變 / 差), 前) if 差 and 變 / 差 > 0 else (None, '')
    if 事[0][0] != '成' or any((k == '成' for k, _ in 事[1:])):
        return (None, '')
    有 = 裝滿 * 事[0][1] + sum((v for k, v in 事[1:]))
    if not 0 <= 有 <= 裝滿:
        return (None, '')
    空, 滿 = (bool(re.search(f'(?i)\\b(?:{w})\\b', 問)) for w in ('empty|drain|run out|gone|dry|space|room', 'full|fill|filled|filling|top'))
    if _有('問多久', 問):
        if not 快 or 空 == 滿 or 滿 != (快[0] > 0) or (not 快[0]) or ((單 := re.search(f"(?i)\\bhow many ({字()['時間單位']})s\\b", 問)) and 單[1].lower() != 快[1]):
            return (None, '')
        return (str((裝滿 - 有 if 滿 else 有) / abs(快[0])), f"{前}、每 {快[1]} {('進' if 滿 else '出')} {abs(快[0])}")
    if 快 or (_有('問裝滿', 問) and (not _有('問還要多少', 問))):
        return (None, '')
    if _有('問還要多少', 問) or 空 or (質 and 質[1].lower() in ('space', 'room')):
        return (str(裝滿 - 有), 前)
    return (str(有), 前) if _有('問有多少', 問) else (None, '')
