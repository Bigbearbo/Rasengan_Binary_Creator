# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 標準問 as 標
_用 = '(?:needs?|takes?|uses?|requires?)'
_率們 = (re.compile('(?i)^(?:it takes|you need|(?:[a-z]+ )?uses?) (?P<數>\\d+) (?P<材>[a-z]+) (?:to (?:make|build|bake|knit|sew|decorate|mail|fill|cook|wrap)|for) (?:an?|each|1|every) (?P<品>[a-z]+(?: [a-z]+)?)$'), re.compile(f'(?i)^(?:an?|each|every|1) (?P<品>[a-z]+(?: [a-z]+)?) {_用} (?P<數>\\d+) (?P<材>[a-z]+)$'), re.compile(f'(?i)^(?:she|he|they|[A-Z][a-z]+) {_用} (?P<數>\\d+) (?P<材>[a-z]+) (?:for|on|in|to (?:make|build|bake)) (?:an?|each|every|1) (?P<品>[a-z]+(?: [a-z]+)?)$'))
_問剩 = re.compile('(?i)\\b(?:left|left over|leftover|remain|remains|remaining)\\b')
_不碰 = re.compile('(?i)\\b(?:another|more|fewer|less|then|again|breaks?|broke|gives?|gave|buys?|bought|sells?|sold|wants?|half|twice|percent|dollars?|if|plans?|some)\\b|[%$/]')
_不改意思 = {'exactly', 'just', 'only', 'such', 'same', 'identical', 'equal'}

def _看(句: str) -> tuple:
    import 接基本行
    import 螺旋語 as 語
    底 = 接基本行.基本行(句[0].upper() + 句[1:] + ('' if 句[-1] in '.?' else '.'))
    修 = {}
    for d in 語.取欄(底, '修'):
        修.setdefault(d['號'], set()).add(d['修'].lower())
    return ({d['號']: d for d in 語.取欄(底, '詞')}, 語.取欄(底, '動'), 語.取欄(底, '角'), 修, 語.取欄(底, '數'))

def _誰(詞: dict, 角: list) -> str | None:
    return next((詞[a['誰']]['原形'] for a in 角 if a['角色'] == '主' and a['誰'] in 詞 and (詞[a['誰']]['型別'] in ('人', '一群人', '地方', '組織', '未分類'))), '')

def 不是在做(動: str) -> bool:
    import 文法部件
    from 基本.查 import 動作類
    return 文法部件.只是看想(動) or 動作類(動) in ('用掉', '有', '拿到', '用錢換進來', '用錢換出去')

def 真的做了(段: str, 前主: str, 品們: list, 率動: str) -> str | None:
    from 基本.查 import 動作類
    if not re.match('(?i)(?:she|he|they|it|the|an?|[A-Z][a-z]+|\\d)\\b', 段) or (re.match('[a-z]', 段) and 段.split()[0].endswith(('s', 'e', 't', 'd')) and (not re.match('(?:she|he|they|it|the)\\b', 段))):
        段 = f"{前主 or 'She'} {段}"
    詞, 動, 角, 修, _ = _看(段)
    if len(動) != 1 or 動[0]['情形'] != '發生' or 不是在做(動[0]['原形']) or (動作類(動[0]['原形']) != '做出' and 動[0]['原形'] != 率動):
        return None
    受 = [a['誰'] for a in 角 if a['角色'] == '受' and a['誰'] in 詞]
    if len(受) != 1 or 詞[受[0]]['原形'].lower() != 品們[-1] or 修.get(受[0], set()) - _不改意思 != set(品們[:-1]):
        return None
    return _誰(詞, 角)

def _沒用到料(段: str, 前主: str, 品: str) -> bool:
    段 = 段 if re.match('(?:She|He|They|The|she|he|they|the|[A-Z][a-z]+)\\b', 段) else f"{前主 or 'She'} {段}"
    詞, 動, 角, _, _ = _看(段)
    if any((d['原形'].lower() == 品 and d['型別'] in ('人', '一群人', '動物') for d in 詞.values())):
        return False
    return len(動) == 1 and (動[0]['情形'] == '沒做' or (動[0]['情形'] == '發生' and 動[0]['原形'] != 'have' and (動[0]['原形'] not in __import__('基本.查', fromlist=['用處的字']).用處的字('做完')) and 不是在做(動[0]['原形']))) and ([詞[a['誰']]['原形'].lower() for a in 角 if a['角色'] == '受' and a['誰'] in 詞] == [品])

def 說了料可是沒做(題: str) -> bool:
    import 題文正規
    *身, 問 = 題文正規.切句(題) if 題.isascii() else ['']
    段們 = [x.strip(' .?') for x in 身]
    率 = next((m for x in 段們 for 式 in _率們 if (m := 式.match(x))), None)
    import 詞形
    if not 率 or not {詞形.幹(率['材'].lower()) or 率['材'].lower()} & {詞形.幹(w) or w for w in re.findall('[a-z]+', 問.lower())}:
        return False
    品 = 率['品'].split()[-1].lower()
    品 = 詞形.幹(品) or 品
    return any((_沒用到料(x, '', 品) for x in 段們 if x != 率.string and re.search(f'\\d (?:[a-z]+ )?{品}', x)))

def _問的是(問: str, 材: str) -> str | None:
    詞, _, 角, 修, 數 = _看(問)
    x = [d['跟'] for d in 數 if d['值'] == 'x' and d['跟'] in 詞]
    if len(x) != 1 or 詞[x[0]]['原形'].lower() != 材 or 修.get(x[0], set()) - _不改意思 or any((d['原字'].lower() in ('each', 'every') for d in 數)):
        return None
    return _誰(詞, 角)

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not _問剩.search(題) or _不碰.search(題):
        return ''
    import 詞形
    from 事實種類 import 分不清
    句們 = 標.句們(題)
    if not 2 <= len(句們) <= 4 or not _問剩.search(句們[-1]):
        return ''
    段們 = [y.strip(' .?') for x in 句們 for y in re.split(' and (?=(?:has|makes|made|bakes|builds?|built|then)\\b)| after (?=(?:she|he|they) )', x)]
    率, 餘 = (None, [])
    for x in 段們:
        m = next((m for 式 in _率們 if (m := 式.match(x))), None)
        if m and 率:
            return ''
        if m:
            率 = m
        else:
            餘.append(x)
    if not 率:
        return ''
    原 = lambda w: 詞形.幹(w.lower()) or w.lower()
    材, 品 = (原(率['材']), 原(率['品'].split()[-1]))
    數 = [{**d, '段': x} for x in 餘 for d in 標.數們(x)]
    if len(數) != 2 or 材 == 品 or 材 in ('minute', 'hour', 'day', 'second'):
        return ''
    有, 做 = (next((d for d in 數 if d['名'] == 材), None), next((d for d in 數 if d['名'] == 品), None))
    if not 有 or not 做 or 有 is 做 or (not re.search('(?i)\\b(?:has|have|had|there (?:is|are|was|were)|with|starts?|started)\\b', 有['段'])):
        return ''
    主人 = _誰(*(_看(有['段'])[i] for i in (0, 2)))
    率動 = m[1] if (m := re.search(' to ([a-z]+) (?:an?|each|1|every) ', 率[0])) else ''
    做的人, 問誰 = (真的做了(做['段'], 主人, [w.lower() for w in 率['品'].split()[:-1]] + [品], 率動), _問的是(句們[-1], 材))
    if 做的人 is None and 問誰 is not None and (len({x for x in (主人, 問誰) if x}) < 2) and _沒用到料(做['段'], 主人, 品):
        return f"Tom has {有['值']} cards. How many cards does Tom have now?"
    if 做的人 is None or 問誰 is None or len({x for x in (主人, 做的人, 問誰) if x}) > 1:
        return ''
    用掉 = 標.問數(問一題, 標.積(做['值'], 率['數']))
    if not 用掉:
        return ''
    if F(用掉) > F(有['值']):
        raise 分不清(f"做 {做['值']} 個要 {用掉}，只有 {有['值']}，不夠")
    return 標.差(有['值'], 用掉)
