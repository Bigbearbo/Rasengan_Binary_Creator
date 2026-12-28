# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
_有的 = {'have', 'be', 'hold', 'contain', 'own', 'keep', 'house'}

def _讀(句: str) -> tuple:
    import 基本
    import 詞形
    行 = 基本.讀(句)
    詞們 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行, 種)}
    動們 = {d['號']: d for d in 語.取欄(行, '動')}
    角們 = 語.取欄(行, '角')
    件, 漏 = ([], [])
    for d in 語.取欄(行, '數'):
        if d['原字'].lower() in ('a', 'an', 'one', 'the'):
            continue
        if d['位'] and any((w['位'] and int(w['位']) + len(w['原字']) + 1 == int(d['位']) and (w.get('單複') == '單') for w in 詞們.values())):
            continue
        物 = 詞們.get(d['跟'])
        受 = next((r for r in 角們 if r['誰'] == d['跟'] and r['角色'] == '受'), None) if 物 else None
        if 受:
            動 = 動們[受['號']]
            主 = next((詞們[r['誰']] for r in 角們 if r['號'] == 受['號'] and r['角色'] == '主' and (r['誰'] in 詞們)), {})
            件.append((動['原形'], 主.get('原形') or 主.get('原字', ''), 物.get('原形', ''), d['值'], int(d['位'])))
        elif 物 and d['位'] and (前 := re.search('([a-z]+) $', 句[:int(d['位'])])) and 詞形.動詞還原(前[1]):
            件.append((詞形.動詞原形(前[1]), '', 物.get('原形', ''), d['值'], int(d['位'])))
        else:
            漏.append(d['原字'])
    return (件, 漏, [r for r in 角們 if r['角色'] == '時'] or [w for w in 詞們.values() if w.get('型別') == '時間'])

def 答(題: str) -> tuple:
    import 機構主人
    import 詞形
    import 題文正規
    *身, 問 = 題文正規.切句(機構主人.補東西(題)) or ['']
    if not 身 or len(身) > 3 or (not 題.isascii()) or (not (m := re.fullmatch("(?i)how many ([a-z][a-z -]*?) (?:(?:did|do|does) ([a-z' ]+?) ([a-z]+(?: (?:up|out|in|for|on))?)|(?:were|was) ([a-z]+(?: (?:up|out|in|for|on))?))(?: (?:in all|in total|altogether|(?:across|on|over|in) (?:both|the two|those two) [a-z]+))?\\?", 問))):
        return (None, '')
    if re.search('(?i)\\b(?:and|or)\\b|^(?:more|fewer|less|different|other)\\b', m[1]) or re.search('(?i)\\b(?:or|instead|except|together|in total|altogether|times|twice|half|plan(?:s|ned)?|wants?|wanted|aim(?:s|ed)?|hopes?|hoped|goal|others?|rest|both|all|only|average|left|dozen|pairs?|longer|shorter)\\b|\\bif\\b|\\d-[a-z]', ' '.join(身)):
        return (None, '')
    問動 = 詞形.動詞原形((m[3] or m[4]).split()[0]) or (m[3] or m[4]).split()[0]
    件, 漏, 時 = ([], [], [])
    for s in 身:
        a, b, c = _讀(s)
        件, 漏, 時 = (件 + a, 漏 + b, 時 + c)
    if len(件) < 2 or 漏 or {x[0] for x in 件} != {問動} or (問動 in _有的 and (時 or len(身) > 1 or (not re.search('\\d+ [a-z ]+? (?:in|on|at|facing) .*\\band \\d+ [a-z ]+? (?:in|on|at|facing|upstairs|downstairs|indoors|outdoors)\\b', 身[0])))) or re.search('(?i)\\b(?:more|fewer|less|than|of them|not|never|each|every|per|another|other|again|if|will|would)\\b', ' '.join(身)):
        return (None, '')
    if ' ' in m[1] and ' '.join(身).lower().count(m[1].lower()) != len(件):
        return (None, '')
    主們 = {x[1].lower() for x in 件 if x[1]}
    問的 = [詞形.幹(w) or w for w in re.findall('[a-z]+', m[1].lower())]
    if len(主們) > 1 or {x[2] for x in 件} - {問的[-1], 問的[0], *([問的[問的.index('of') - 1]] if 'of' in 問的[1:] else [])} or len({x[2] for x in 件}) != 1:
        return (None, '')
    if m[2] and (not re.fullmatch('(?i)it|they|he|she', m[2])) and 主們 and (not 主們 & {詞形.幹(w) or w for w in re.findall('[a-z]+', m[2].lower())}):
        return (None, '')
    和 = sum((int(x[3]) for x in 件 if x[3].isdigit()))
    return (str(和), f"同一件事：{' ＋ '.join((x[3] for x in 件))}") if all((x[3].isdigit() for x in 件)) else (None, '')
