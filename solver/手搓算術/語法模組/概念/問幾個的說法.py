# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 詞形
import 螺旋語 as 語

def _數的東西(句: str) -> str:
    import 接基本行
    行 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    們 = {詞[n['跟']]['原字'] for n in 語.取欄(行, '數') if n['跟'] in 詞 and n['值'].replace('.', '', 1).replace('/', '', 1).isdigit() and (詞[n['跟']]['單複'] == '多') and (n['怎麼跟'] == '幾個')}
    return 們.pop() if len(們) == 1 else ''

def _原動(句: str, 主: str) -> str:
    import 接基本行
    動 = [d['原形'] for d in 語.取欄(接基本行.基本行(句), '動') if d['情形'] == '發生']
    return 主 if 動 == [主] else ''

def _沒寫什麼東西(問: str, 身: str) -> str:
    if (如 := re.fullmatch('If ([^,]+), (how many [^,]+\\?)', 問)) and (新 := _沒寫什麼東西(如[2], f'{身} {如[1]}.')):
        return f'{如[1][0].upper()}{如[1][1:]}. {新}'
    if (光 := re.fullmatch('(How many(?: [a-z]+)? are) [a-z]+ly ((?:in|on|at) .+)', 問)):
        return f'{光[1]} {光[2]}'
    m = re.fullmatch('[Hh]ow many ([a-z]+) (in|into|on|onto|inside) (each|one|(?:the|that) other)(?: ([a-z]+))?\\?', 問)
    if not m or (not 詞形.查動詞(m[1]) and m[1] != 'are') or m[1] in ('do', 'does', 'did'):
        return ''
    import 題文正規
    器 = m[4] or next(iter(們), '') if (們 := {x for x in re.findall('\\b(?:one|1) ([a-z]+)\\b', 身)}) is not None and (m[4] or len(們) == 1) else ''
    物們 = {物 for 句 in 題文正規.切句(身) if (物 := _數的東西(句)) and 詞形.幹(物) != 詞形.幹(器)} | {n for _, n in re.findall('\\b(\\d+) ([a-z]+s|people|fish|children)\\b', 身) if 詞形.幹(n) != 詞形.幹(器)}
    if not 器 or len(物們) != 1:
        return ''
    return f"How many {物們.pop()} are {dict(into='in', onto='on', inside='in').get(m[2], m[2])} {m[3]} {器}?"

def _說法換掉(問: str, 身: str) -> str:
    if (m := re.fullmatch('(How many [a-z]+(?: [a-z]+)?) result(?:ed)?\\?', 問)):
        return f'{m[1]} are there?'
    if (m := re.fullmatch('(How many [a-z]+(?: [a-z]+)?) (?:remain|are left) between them\\?', 問)):
        return f'{m[1]} do they have left in total?'
    if (m := re.fullmatch('(How many [a-z]+(?: [a-z]+)?) (do|did) both [a-z]+ (have .+)', 問)):
        return f'{m[1]} {m[2]} they {m[3]}'
    if (m := re.fullmatch('(How many(?: [a-z]+)?) are (?:of )?(?:another|a different|some other) colou?r\\?', 問)):
        from .前面說過的 import 是顏色
        色 = {w for w in re.findall('\\b(?:is|are|were) ([a-z]+)\\b', 身) if 是顏色(w)}
        return f'{m[1]} are not {色.pop()}?' if len(色) == 1 else ''
    if (m := re.fullmatch('How many ([a-z]+) (?:attended|came|arrived|showed up)\\?', 問)) and re.search(f'\\bs(?:ends?|ent) [a-z0-9]+ {m[1]}\\b', 身) and (len(re.findall(f'\\b{m[1]}\\b', 身)) == 1):
        return f'How many {m[1]} were sent?'
    if (m := re.fullmatch('(How many [a-z]+ (?:are|were)) distributed (to [a-z ]+\\?)', 問)) and 'distribut' not in 身 and re.search('\\bg(?:ives?|ave)\\b', 身):
        return f'{m[1]} given {m[2]}'
    if (m := re.fullmatch('(How much [a-z]+ is) (?:present|there)(?: now)?\\?', 問)) and len((桶 := {x[1] for x in re.finditer('\\b(?:[Aa]n?|[Tt]he) ([a-z]+) (?:originally |now )?(?:contains|contained|holds|has|had)\\b', 身)})) == 1:
        return f'{m[1]} in the {桶.pop()} now?'
    return ''

def _換(問: str, 前: str) -> str:
    字 = 問.rstrip('?.').split()
    低 = [w.lower() for w in 字]
    from 基本.共用 import 表
    在 = 表()['在的介詞']
    for 頭 in (['find', 'the', 'number'], ['what', 'is', 'the', 'number'], ['determine', 'the', 'number'], ['give', 'the', 'number']):
        if 低[:len(頭)] == 頭 and len(低) > len(頭) + 1 and (低[len(頭)] in 在) and (物 := _數的東西(前)):
            return f"How many {物} are {' '.join(字[len(頭):])}?"
    if 低[:2] == ['what', 'is'] and len(低) >= 6 and (低[-2] == 'total') and 低[-3].endswith("'s") and (物 := _數的東西(前)) and _原動(前, 低[-1]):
        return f"How many {物} does {' '.join(字[2:-2])[:-2]} {低[-1]} in total?"
    if 低[:2] in (['how', 'far'], ['how', 'long']) and len(低) > 5 and (低[-2] == 'in') and (低[2] in ('does', 'did', 'do')) and 詞形.幹(低[-1]):
        import 單位換算
        u = 單位換算.單位(低[-1])
        if u and u.dim.startswith('長' if 低[1] == 'far' else '時'):
            return f"How many {低[-1]} {' '.join(字[2:-2])}?"
    return ''
_是誰的 = {'her': 'she', 'his': 'he', 'their': 'they'}

def _說過的那兩個(身: str, 裝的: str) -> str:
    import 題文正規
    import 接基本行
    行們 = [接基本行.基本行(句) for 句 in 題文正規.切句(身)]
    if any((d['型別'] in ('人', '一群人', '動物') and d['單複'] == '多' or d['型別'] == '人' for 行 in 行們 for d in 語.取欄(行, '詞') if d['原字'].lower() != 裝的)):
        return ''
    們 = {d['原字'] for 行 in 行們 for d in 語.取欄(行, '詞') for n in 語.取欄(行, '數') if n['跟'] == d['號'] and n['值'] == '2' and (n['怎麼跟'] == '幾個') and (d['單複'] == '多')}
    return 們.pop() if len(們) == 1 else ''

def _最後的箱子(身: str) -> str:
    import 題文正規
    import 接基本行
    箱們 = {d['原形'] for 句 in 題文正規.切句(身) for d in 語.取欄(接基本行.基本行(句), '詞') if d['型別'] == '容器' and d['單複'] == '單'}
    return 箱們.pop() if len(箱們) == 1 else ''
_現在的 = {'final', 'new', 'current', 'resulting', 'updated'}
_人數 = {('enrollment',): 'students', ('class', 'size'): 'students', ('size', 'of', 'the', 'class'): 'students', ('attendance',): 'people', ('headcount',): 'people'}

def _現在幾個(原: list, 低: list, 身: str) -> str:
    身字 = {*re.findall('[a-z]+', 身.lower())}
    if 低[:2] in (['what', 'is'], ['what', 'was'], ['find', 'the'], ['determine', 'the']):
        餘 = [w for w in 低[2 if 低[0] == 'what' else 1:] if w not in ('now', 'the')]
        if 餘[:1] and 餘[0] in _現在的:
            if 餘[1:3] == ['number', 'of'] and len(餘) == 4 and (詞形.單(餘[3]) != 餘[3]):
                return f'How many {餘[3]} are there now?'
            if (人 := (_人數.get(tuple(餘[1:])) or _人數.get(tuple((w for w in 低[-5:] if w in ('size', 'of', 'the', 'class'))), ''))):
                哪 = next((w for w in ('classroom', 'class', 'school') if re.search(f'(?i)\\b(?:an?|the|one) {w}\\b[^.]*\\.(?= )', 身)), '')
                return f'How many {人} are in the {哪} now?' if 哪 else f'How many {人} are there now?'
    if 低[-4:] == ['now', 'in', 'the', 'class'] and 'classroom' in 身字 and ('class' not in 身字):
        return ' '.join([*原[:-1], 'classroom']) + '?'
    低, 原 = ([w for w in 低 if w != 'now'], [w for w in 原 if w.lower() != 'now']) if {'enrolled', 'present'} & {*低[-3:]} else (低, 原)
    k = next((i for i in range(len(低) - 1) if 低[i:i + 2] == ['how', 'many']), -1)
    if k >= 0 and 低[-2] in ('are', 'were') and (低[-1] in ('enrolled', 'present')) and (低[-1] not in 身字) and (not {'absent', 'missing'} & 身字):
        現 = ' now' if 低[-1] == 'enrolled' else ''
        return f"{' '.join(原[:k])} {' '.join(原[k:-2])} are there{現}?".strip()
    return ''

def _換名目(問: str, 身: str) -> str:
    字 = 問.rstrip('?.').split()
    低 = [w.lower() for w in 字]
    if (新 := _現在幾個(字, 低, 身)):
        return 新
    if 低[:2] == ['without', 'counting'] and ',' in 問 and (後 := 問.split(',', 1)[1].strip()).startswith('how many ') and ((物 := 後.split()[2]) not in 身.lower().replace('.', ' ').split()):
        return 後[0].upper() + 後[1:]
    k = next((i for i, w in enumerate(低) if w.startswith('non-') and len(w) > 5), -1)
    if k > 0 and 低[:k] in (['how', 'many'], ['count', 'the'], ['find', 'the', 'number', 'of']) and (len(低) > k + 1) and (詞形.單(低[k + 1]) != 低[k + 1]) and (低[k][4:] in 身.lower()):
        return f'How many {低[k + 1]} are not {低[k][4:]}?'
    if 低[:2] == ['how', 'many'] and 'exist' in 低[3:5] and (not {'do', 'does', 'did'} & {*低}) and ('exist' not in 身.lower()):
        k = 低.index('exist')
        return ' '.join([*字[:k], 'are there', *字[k + 1:]]) + '?'
    if len(低) == 4 and 低[:3] == ['how', 'many', 'are'] and (詞形.單(低[3]) != 低[3]) and (not re.search(f'\\b(?:are|were) {re.escape(低[3])}\\b(?! and)', 身.lower())) and (低[3] in 身.lower().replace('.', ' ').replace(',', ' ').split()):
        return f'How many {低[3]} are there?'
    if 低[:2] == ['how', 'many'] and 'neither' in 低 and ('nor' in 低) and (低[低.index('neither') - 1] in ('are', 'were')):
        n, r = (低.index('neither'), 低.index('nor'))
        if r == n + 3 and len(低) == r + 3 and (低[n + 2] == 低[r + 2]) and (詞形.單(低[n + 2]) != 低[n + 2]):
            return ' '.join([*(字[:n] if 低[2] == 低[n + 2] else [*字[:2], 低[n + 2], *字[2:n]]), 'neither', 字[n + 1], 'nor', 字[r + 1]]) + '?'
    物 = 低[2] if 低[:2] == ['how', 'many'] else 低[低.index('of') + 1] if 低[:2] == ['what', 'is'] and 'number' in 低[:5] and ('of' in 低[:6]) else ''
    if not 物 or 詞形.單(物) == 物:
        return ''
    if 'they' in 低[3:5] and any((w in 低 for w in ('hold', 'contain', 'seat', 'store'))) and (們 := _說過的那兩個(身, 物)):
        k = 低.index('they')
        return ' '.join([*字[:k], 'the two', 們, *字[k + 1:]]) + '?'
    if 低[-1] == 'inside' and 'are' in 低[2:5] and (箱 := _最後的箱子(身)):
        每箱 = re.search(f'(?i)\\b(?:each|every|per) (?:[a-z]+ )?{箱}\\b', 身)
        return ' '.join([*字[:-1], *(['there'] if 每箱 else ['in the', 箱])]) + '?'
    if 'collection' in (低[-1], 低[-2] if 低[-1] == 'now' else '') and (j := (len(低) - 1 - (低[-1] == 'now'))) > 2 and (低[j - 2] == 'in') and ('collection' not in 身.lower()):
        誰 = 字[j - 1]
        if 誰.endswith("'s"):
            return f'How many {物} does {誰[:-2]} have?'
        if 誰.lower() in _是誰的:
            return f"How many {物} {('do' if 誰.lower() == 'their' else 'does')} {_是誰的[誰.lower()]} have?"
    if 低[3:6] == ['are', 'on', 'display'] and 'display' not in 身.lower():
        return f'How many {物} are there?'
    return ''

def _一共有(問: str) -> str:
    字 = 問.rstrip('?.').split()
    低 = [w.lower() for w in 字]
    if 低[:3] in (['what', 'is', 'the'], ['what', 'was', 'the']) and 低[3:5] in (['combined', 'total'], ['combined', 'number'], ['total', 'number']) and (低[5:6] == ['of']) and ([w for w in 低 if w not in ('now', 'together', 'altogether')][-1] in ('have', 'had', 'own', 'owned')):
        餘 = [w for w in 字[6:] if w.lower() not in ('now', 'that', 'together', 'altogether')][:-1]
        起 = next((i for i, w in enumerate(餘) if w[:1].isupper() or w in ('they', 'the')), 0)
        if 起 and 餘[起:] and ('and' in 餘[起:] or 餘[起] == 'they' or 詞形.單(餘[-1]) != 餘[-1]):
            return f"How many {' '.join(餘[:起])} {('do' if 低[1] == 'is' else 'did')} {' '.join(餘[起:])} have altogether?"
    if 低[:2] == ['how', 'many'] and (k := next((i for i in range(3, len(低) - 2) if 低[i:i + 2] in (['in', 'total'], ['in', 'all']) and 低[i + 2] in ('does', 'do', 'did', 'will')), 0)):
        return f"{' '.join([*字[:k], *字[k + 2:], *字[k:k + 2]])}?"
    return ''
_最少幾個 = [(re.compile('^(?:What is|[A-Z][a-z]+) the (?P<少>minimum|smallest|least|fewest|lowest)(?: possible)? number of (?P<物>[a-z]+) (?:needed|required), allowing the (?:final|last) one to be (?:partly|partially) (?:filled|full)[.?]$'), 'What is the \\g<少> number of \\g<物> needed?'), (re.compile('^If as few (?P<物>[a-z]+) as possible are used, how many (?:will be|are) used\\?$'), 'What is the smallest number of \\g<物> needed?'), (re.compile('^What is the (?:minimum|smallest|least|fewest) number of (?P<物>[a-z]+) that (?:can|will|could) (?P<做>(?:carry|hold|seat|transport|take) all(?: of)? the [a-z]+)\\?$'), 'How many \\g<物> are needed to \\g<做>?'), (re.compile('^(?P<前>How many) (?:completely|entirely|fully) (?P<後>(?:full|filled) .+)$'), '\\g<前> \\g<後>'), (re.compile('^(?P<前>How many full [a-z]+ can) now (?P<後>be .+)$'), '\\g<前> \\g<後>')]
_每裝幾個 = [re.compile('^(?P<前>How many full (?P<箱>[a-z]+s)) of (?P<幾>\\d+) (?P<後>can (?:now )?be [a-z]+) with the (?:remaining|other|rest of the) (?P<物>[a-z]+)\\?$'), re.compile('^(?P<前>How many (?P<物>[a-z]+) (?:are|will be) left over) after (?:making|packing|filling|forming) as many (?:full )?(?P<箱>[a-z]+s) of (?P<幾>\\d+) as possible(?P<後>)\\?$')]

def _最少的說法(問: str, 身: str) -> str:
    for 式, 成 in _最少幾個:
        if 式.match(問):
            return 式.sub(成, 問)
    for 式 in _每裝幾個:
        if (m := 式.match(問)) and 詞形.單(m['箱']) != m['箱']:
            箱, 幾, 物 = (詞形.單(m['箱']), m['幾'], m['物'])
            說過 = re.search(f'(?i)\\b{箱}(?:e?s of| holds| can hold) {幾}\\b', 身)
            先 = '' if 說過 else f'Each {箱} holds {幾} {物}. '
            return f"{先}{' '.join([m['前'], *m['後'].split()])}?"
    return ''
_兩色 = re.compile('^(?P<頭>How many) (?P<甲>[a-z]+) or (?P<乙>[a-z]+) (?P<物>[a-z]+)(?P<後> .+\\?)$')
_是兩色 = re.compile('^How many (?P<物>[a-z]+) (?P<是>are|were) (?:either )?(?P<甲>[a-z]+) or (?P<乙>[a-z]+)\\?$')
_兩人 = re.compile('(?:(?<= to )|(?<= from )|(?<= for ))[A-Z][a-z]+ or [A-Z][a-z]+(?=\\?$)')
_兩件事 = re.compile('^How (?:many|much) [^?]*?\\b(?:did|does|do|will|would) (?:the )?[A-Za-z]+(?: [a-z]+)?? (?P<一>[a-z]+)\\b[^?]*? or (?P<二>[a-z]+)\\b[^?]*\\?$')

def _這樣或那樣(問: str, 身: str='') -> str:
    if ' or ' not in 問:
        return ''
    from 明示二分 import 是顏色 as _是顏色
    if (m := _兩色.match(問)) and _是顏色(m['甲']) and _是顏色(m['乙']):
        return f"{m['頭']} {m['甲']} and {m['乙']} {m['物']}{m['後']}"
    if (m := _是兩色.match(問)) and _是顏色(m['甲']) and _是顏色(m['乙']):
        return f"How many {m['甲']} and {m['乙']} {m['物']} {m['是']} there?"
    if re.match('How many ', 問) and (m := _兩人.search(問)):
        return 問[:m.start()] + m[0].replace(' or ', ' and ') + '?'
    import 詞形
    if (m := _兩件事.match(問)) and all((詞形.動詞原形(m[k]) == m[k] and (詞形.查動詞(m[k]) or {}).get('原形') == m[k] for k in ('一', '二'))):
        from 事實_做量 import 同動作
        from 基本.查 import 動作類
        說過 = [k for k in ('一', '二') if any((詞形.動詞原形(w) == m[k] for w in re.findall('[a-z]+', 身)))]
        if len(說過) == 1 and 同動作({m['一']}, {m['二']}) and (動作類(m['一']) == 動作類(m['二'])):
            另 = m['二' if 說過 == ['一'] else '一']
            return re.sub(f' or {另}\\b|\\b{另} or ', '', 問, count=1)
        from 事實種類 import 分不清
        raise 分不清(f"問的是 {m['一']} 的和 {m['二']} 的合起來，還不會加")
    return ''

def 照題(題: str) -> str:
    import 題文正規
    if not 題.isascii():
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    問 = (或 := _這樣或那樣(問, ' '.join(身))) or 問
    題 = ' '.join([*身, 問]) if 或 else 題
    return ' '.join([*身, 新]) if 身 and (新 := (_說法換掉(問, ' '.join(身)) or _沒寫什麼東西(問, ' '.join(身)) or _最少的說法(問, ' '.join(身)) or _一共有(問) or _換(問, 身[-1]) or _換名目(問, ' '.join(身)))) else 題
