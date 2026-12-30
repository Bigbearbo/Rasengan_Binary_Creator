# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 基本.查 import 字式, 用處的字
_每 = f"(?:{字式('每一個')})"
_壞句 = re.compile(f'^(?P<頭>(?P<幾>[\\w-]+) (?P<物>[a-z]+) (?:in|on|at|from|inside|of) {_每} (?P<盒>[a-z]+)) (?P<動>[a-z]+)(?: (?P<分>[a-z]+))?\\.$')
_幾排 = re.compile('^(?:(?P<存在>There (?:are|were))|(?:An?|The|(?!There )[A-Z][a-z]+) (?:[a-z]+ ){0,3}?(?P<動>[a-z]+)(?: out)?) (?P<幾>[\\w-]+) (?P<盒>[a-z]+) (?:of|with|containing) (?P<裝>[\\w-]+) (?P<物>[a-z]+)(?: each| in each(?: (?P<每盒>[a-z]+))?)?\\.$')
_每個有 = re.compile(f"^{_每.replace('(?:', '(?i:', 1)} (?P<盒>[a-z]+) (?:has|had|contains|contained|includes|included) (?P<幾>[\\w-]+) (?P<物>[a-z]+) (?P<態>[a-z]+)(?P<飾> [A-Za-z ]+)?\\.$")
_每個有樣 = re.compile(f"^{_每.replace('(?:', '(?i:', 1)} (?P<盒>[a-z]+) (?:has|had|contains|contained|includes|included) (?P<幾>[\\w-]+) (?P<態>[a-z]+) (?P<物>[a-z]+)\\.$")
_後飾 = re.compile('(?P<前> (?:is|are|was|were) (?:not )?[a-z]+)(?P<飾> (?:for|by|as|to|in|on|with|at|of) [A-Za-z ]+?)(?P<點>[.?])$')

def _標準(描述們: list, 問: str) -> tuple:
    們 = []
    for s in 描述們:
        甲, 乙 = (_每個有.match(s), _每個有樣.match(s))
        乙 = 乙 if 乙 and re.search(f" (?:not )?{乙['態']}\\?$", 問) else None
        甲 = 甲 if 甲 and (not 乙) and re.search(f" (?:not )?{甲['態']}\\b", 問) else None
        if (m := (乙 or 甲)):
            s = f"{m['幾'][0].upper()}{m['幾'][1:]} {m['物']} in each {m['盒']} {('are' if m['物'].endswith('s') else 'is')} {m['態']}{(甲['飾'] or '' if 甲 else '')}."
        們.append(s)
    尾 = _後飾.search(問)
    同 = [i for i, s in enumerate(們) if 尾 and (n := _後飾.search(s)) and (n['飾'].lower() == 尾['飾'].lower())]
    if len(同) != 1:
        return (們, 問)
    們[同[0]] = _後飾.sub('\\g<前>.', 們[同[0]])
    return (們, _後飾.sub('\\g<前>?', 問))

def _只是其中(描述們: list, 問: str) -> list:
    from 讀者寫行 import 數們
    from 詞形 import 單
    問的 = re.match('^How many (?P<物>[a-z]+) are there(?: in all| in total| altogether)?\\?$', 問)
    有數 = [i for i, s in enumerate(描述們) if 數們(s)]
    if len(有數) == 2 and (not _幾排.match(描述們[有數[0]])):
        有數.reverse()
    if not 問的 or len(描述們) != 2 or len(有數) != 2 or (not (排 := _幾排.match(描述們[有數[0]]))):
        return 描述們
    m = next((m for 式 in (_每個有, _每個有樣) if (m := 式.match(描述們[有數[1]])) and 單(m['物']) == 單(排['物'])), None)
    from 常識.集合 import 換掉了嗎
    if not m or 換掉了嗎(m['態'].lower(), 單(m['物'])) is not False or m['態'].lower() in 字_另外() | 用處的字('收場時還在的') or (m.re is _每個有 and _少掉了(m['態'].lower())) or (not 單(問的['物']) == 單(排['物']) == 單(m['物'])) or (單(排['盒']) != 單(m['盒'])):
        return 描述們
    幾 = [next((int(d.值) for d in 數們(描述們[i]) if d.字.lower() == 字.lower() and str(d.值).isdigit()), None) for i, 字 in ((有數[0], 排['裝']), (有數[1], m['幾']))]
    return [s for i, s in enumerate(描述們) if i != 有數[1]] if None not in 幾 and 幾[1] <= 幾[0] else 描述們

def _少掉了(態: str) -> bool:
    import 概念.動作 as 動作
    from 詞形 import 動詞原形
    from 概念.每_旁枝 import 說好壞
    if 說好壞(態):
        return False
    原 = 動詞原形(態)
    return bool(原) and (看 := 動作.看(原)) is not None and (看.哪種 in ('用錢換出去', '用掉', '移動', '拿到'))

def 字_另外() -> set:
    return {'more', 'extra', 'additional', 'other', 'another', 'new', 'spare', 'added', 'missing'}

def _變成(物: str, 原: str) -> str:
    import 載入
    from 概念.每_旁枝 import 會壞, 說好壞
    if (態 := 載入.表('常識/兩半.json')['變成'].get(原)):
        if 態 == 'broken' and (not 會壞(物, 原)):
            return ''
        return 態 if 態 in ('dead', 'broken') or 說好壞(態) else ''
    return 'broken' if 會壞(物, 原) else ''

def 換(描述們: list, 問: str) -> tuple:
    import 詞形
    from 讀者寫行 import 數們
    原來 = (描述們, 問)
    描述們, 問 = _標準(描述們, 問)
    if (新 := _只是其中(*原來)) != 原來[0]:
        return (新, 問)
    中 = [(i, m) for i, s in enumerate(描述們) if (m := _壞句.match(s))]
    有數 = [i for i, s in enumerate(描述們) if 數們(s)]
    if len(中) != 1 or len(有數) != 2 or 中[0][0] != 有數[1]:
        return 原來
    (i, m), 前 = (中[0], 有數[0])
    物, 同 = (詞形.單(m['物']), lambda w: 詞形.單(w))
    if m['分']:
        if m['動'] not in ('is', 'are', 'was', 'were'):
            return 原來
        態 = m['分']
    else:
        態 = _變成(物, 詞形.動詞原形(m['動']) or '')
    from 概念.每_旁枝 import 是壞態
    if not 是壞態(態) and (not (m['分'] and re.search(f' (?:are|were) (?:not )?{re.escape(態)}\\?$', 問))):
        return 原來
    問的 = re.match(f"^How many(?: (?P<物>(?!are|were|do|did|survive)[a-z]+))? (?:(?P<壞>(?:do )?(?:{m['動']}|{詞形.動詞原形(m['動']) or m['動']})|(?:are|were) (?!not\\b)(?:{態 or '-'}))|(?:are|were) not (?:{態 or '-'})|{字式('收場時還在的')}|survived?|(?:are|were) (?:still )?(?:left|(?P<所問態>alive|good|intact|whole|usable|unbroken)))\\?$", 問)
    if not 態 or not 問的 or (問的['物'] and 同(問的['物']) != 物):
        return 原來
    if 問的['所問態']:
        from 常識.兩半 import 另一半
        if 問的['所問態'] not in 另一半(態):
            return 原來
    新 = list(描述們)
    排 = _幾排.match(描述們[前])
    if not 排 or 同(排['物']) != 物 or 同(排['盒']) != 同(m['盒']):
        return 原來
    if 排['每盒'] and 同(排['每盒']) != 同(排['盒']):
        return 原來
    if not 排['存在']:
        from 基本.共用 import 表
        from 基本.查 import 動作類
        原 = 詞形.動詞原形(排['動']) or 排['動']
        if 原 not in 表()['放滿的動作'] and 動作類(原) not in ('有', '拿到', '用錢換進來', '放'):
            return 原來
    if not 排['存在'] or re.search(f"\\b{排['盒']} of\\b", 描述們[前]):
        新[前] = f"There are {排['幾']} {排['盒']} with {排['裝']} {排['物']} in each."
    新[i] = f"{m['頭']} {('is' if 同(m['物']) == m['物'] else 'are')} {態}."
    名 = 問的['物'] or 排['物']
    return (新, f"How many {名} are {('' if 問的['壞'] else 'not ')}{態}?")
