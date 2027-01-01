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

def _問另一半(態: str, 問: str) -> bool:
    from 常識 import un
    from 常識.兩半 import 另一半
    字們 = {*re.findall('[a-z-]+', 問)}
    return bool(字們 & 另一半(態)) or any((un.正面(w) == 態 for w in 字們))

def _先說幾個是(描述們: list, 問: str) -> list:
    出 = []
    for s in 描述們:
        m = _每個有樣.match(s)
        出.append(f"{m['幾'][0].upper()}{m['幾'][1:]} {m['物']} in each {m['盒']} {('are' if m['物'].endswith('s') else 'is')} {m['態']}." if m and _問另一半(m['態'], 問) else s)
    return 出
_兩件 = re.compile(f'^(?P<n>[\\w-]+) (?P<盒們>[a-z]+) each (?:hold|held|have|had|contain|contained) (?P<裝>[\\w-]+) (?P<物>[a-z]+),? (?:and|but) (?P<後>[\\w-]+ [a-z]+ (?:in|on|at) {_每} [a-z]+ [^,]+)\\.$')

def _拆開(句: str) -> list:
    m = _兩件.match(句)
    return [f"There are {m['n'].lower()} {m['盒們']} with {m['裝']} {m['物']} in each.", m['後'][0].upper() + m['後'][1:] + '.'] if m else [句]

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
    if not 問的 or len(有數) != 2 or any((_會變(s) for i, s in enumerate(描述們) if i not in 有數)) or (not (排 := _幾排.match(描述們[有數[0]]))):
        return 描述們
    m = next((m for 式 in (_每個有, _每個有樣) if (m := 式.match(描述們[有數[1]])) and 單(m['物']) == 單(排['物'])), None)
    from 常識.集合 import 換掉了嗎
    if not m or 換掉了嗎(m['態'].lower(), 單(m['物'])) is not False or m['態'].lower() in 字_另外() | 用處的字('收場時還在的') or (m.re is _每個有 and _少掉了(m['態'].lower())) or (not 單(問的['物']) == 單(排['物']) == 單(m['物'])) or (單(排['盒']) != 單(m['盒'])):
        return 描述們
    幾 = [next((int(d.值) for d in 數們(描述們[i]) if d.字.lower() == 字.lower() and str(d.值).isdigit()), None) for i, 字 in ((有數[0], 排['裝']), (有數[1], m['幾']))]
    return [s for i, s in enumerate(描述們) if i != 有數[1]] if None not in 幾 and 幾[1] <= 幾[0] else 描述們

def _會變(句: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    from 基本.查 import 動作類
    底 = 接基本行.基本行(句)
    動們 = 語.取欄(底, '動')
    字們 = {d[欄].lower() for 種, 欄 in (('字', '原字'), ('修', '修'), ('數', '原字')) for d in 語.取欄(底, 種)}
    return not 動們 or any((動作類(v['原形']) not in ('做', '是', '有', '') for v in 動們)) or bool(字們 & 字_另外())
_其中句 = re.compile(f'^(?P<幾>[\\w-]+) (?P<物>[a-z]+) (?:in|on|at) {_每} (?P<盒>[a-z]+) (?P<動>[a-z]+)(?P<後> [A-Za-z ]+)?\\.$')

def _還在裡面(動: str, 後: str, 物: str='') -> bool:
    import 載入
    import 概念.動作 as 動作
    from 詞形 import 動詞原形
    原 = 動詞原形(動) or ''
    if 原 == 'be':
        字們 = 後.split()
        from 占位讀者 import 有人坐了
        if 字們 and 有人坐了(物, 字們[0]):
            return True
        return bool(字們) and (not _少掉了(字們[0])) and (not {*字們} & 字_另外())
    看 = 動作.看(原) if 原 else None
    return bool(看) and 看.哪種 in ('做', '有') and (看.手上 in ('', '不動')) and (not (看.東西 or 看.自己)) and (原 not in 載入.表('常識/兩半.json')['變成'])

def 說其中(身: list, 問: str) -> list:
    from 詞形 import 單
    return [] if _是其中幾個(身, 問) != 身 else [s for s in 身 if (m := _其中句.match(s)) and _還在裡面(m['動'].lower(), (m['後'] or '').lower(), 單(m['物']))]

def _是其中幾個(描述們: list, 問: str) -> list:
    from 讀者寫行 import 數們
    from 詞形 import 單
    問的 = re.match('^How [a-z]+ (?P<物>[a-z]+) are (?:there|(?:in|on|at) (?:all )?(?:of )?the (?P<盒>[a-z]+))(?: in all| in total| altogether)?\\?$', 問)
    if not 問的:
        return 描述們
    物 = 單(問的['物'])
    說 = {i: m for i, s in enumerate(描述們) if (m := _其中句.match(s)) and 單(m['物']) == 物 and _還在裡面(m['動'].lower(), (m['後'] or '').lower(), 單(m['物']))}
    盒 = {單(m['盒']) for m in 說.values()}
    if 問的['盒'] and 單(問的['盒']) not in 盒:
        return 描述們
    另 = [(d, s) for i, s in enumerate(描述們) if i not in 說 for d in 數們(s) if 單((re.findall('[a-z]+', s[d.位 + len(d.字):].lower()) or [''])[0]) == 物]
    幾 = [next((int(d.值) for d in 數們(描述們[i]) if d.位 == 0 and str(d.值).isdigit()), None) for i in 說]
    if len(說) != 1 or len(另) != 1 or None in 幾 or (not str(另[0][0].值).isdigit()) or (幾[0] > int(另[0][0].值)) or (not any((單(w) in 盒 for w in re.findall('[a-z]+', 另[0][1].lower())))):
        return 描述們
    return [s for i, s in enumerate(描述們) if i not in 說]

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
        return 態 if 態 in ('dead', 'broken') or 說好壞(態) else 'broken' if 會壞(物, 原) else ''
    return 'broken' if 會壞(物, 原) else ''

def 換(描述們: list, 問: str) -> tuple:
    import 詞形
    from 讀者寫行 import 數們
    描述們 = _先說幾個是(描述們, 問)
    描述們 = [y for x in 描述們 for y in _拆開(x)]
    原來 = (描述們, 問)
    描述們, 問 = _標準(描述們, 問)
    if (新 := _是其中幾個(*原來)) != 原來[0]:
        return (新, 原來[1])
    if (新 := _只是其中(*原來)) != 原來[0]:
        return (新, 問)
    中 = [(i, m) for i, s in enumerate(描述們) if (m := _壞句.match(s))]
    有數 = [i for i, s in enumerate(描述們) if 數們(s)]
    if len(中) != 1 or len(有數) != 2 or 中[0][0] not in 有數:
        return 原來
    (i, m), 前 = (中[0], next((k for k in 有數 if k != 中[0][0])))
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
    排 = _幾排.match(re.sub('^([\\w-]+) ([a-z]+) each (?:contain|hold|have|had|held|contained) ([\\w-]+) ([a-z]+)\\.$', lambda x: f'There are {x[1].lower()} {x[2]} of {x[3]} {x[4]}.', 描述們[前]))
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
