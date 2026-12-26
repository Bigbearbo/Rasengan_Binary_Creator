# -*- coding: utf-8 -*-
import re
import 數詞
from 基本.查 import 字式
_數 = '(?:\\d[\\d,.]*|' + '|'.join(sorted(數詞.個, key=len, reverse=True)) + ')'
_時 = f"{_數} (?:more )?{字式('一段時間')}s?"
_要 = '(?:(?:still )?(?:needs?|needed|has|have|had|wants?|wanted|plans?|planned|hopes?|is supposed|are supposed) to|must)'
_要做 = re.compile(f"^(?P<誰>[A-Z][\\w' ]*?) {_要} (?P<動>[a-z]+) (?P<數>{_數}) (?P<物>[a-z]+(?: [a-z]+)?)\\b")
_要錢 = re.compile(f"^(?P<誰>[A-Z][\\w' ]*?) (?:still )?(?:needs?|needed|wants?|wanted) (?P<數>{_數}) (?P<物>[a-z]+)\\b")
_幾頁的書 = re.compile(f'\\b(?:an?|the|his|her|A|The|His|Her) (?P<數>{_數})[- ]page (?P<書>[a-z]+)\\b')
_有得做 = re.compile(f"^(?P<誰>[A-Z][\\w' ]*?) (?:still )?(?:has|have|had) (?P<數>{_數}) (?P<物>[a-z]+(?: [a-z]+)?) to (?P<動>[a-z]+)\\b")
_有事做 = re.compile(f'^There (?:are|were) (?P<數>{_數}) (?P<物>[a-z]+(?: [a-z]+)?) to (?P<動>[a-z]+)\\.$')
_路多長 = re.compile(f"^(?:(?i:the|an?) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+'s [a-z]+) is {_數} [a-z]+(?: long| away| (?:away )?from .+)?\\.$")
_走了 = re.compile(f'^(?P<誰>[A-Z][a-z]+|(?i:the|an?) [a-z]+) (?:has |have |had )?(?:already )?(?P<動>[a-z]+) {_數} [a-z]+\\b')
_每天做 = re.compile(f"^(?P<誰>[A-Z][a-z]+) (?:tries to |usually |always )?(?P<動>[a-z]+) (?P<數>{_數}) (?P<物>[a-z]+(?: of [a-z]+| [a-z]+)?) (?:{字式('每一個', '一個')}|per) day\\.$")
_做了 = re.compile(f"^(?:Today,? |So far,? )?(?P<誰>[A-Z][\\w' ]*?) (?:(?:has|have|had) )?(?:already )?(?:only )?(?P<動>[a-z]+) {_數}\\b")
_省了東西 = re.compile(f"^(?:So far,? )?((?:Today,? )?[A-Z][\\w' ]*? (?:(?:has|have|had) )?(?:already )?(?:only )?[a-z]+ {_數})(?: of (?:them|the(?: {_數})? (?P<那些>[a-z]+)))?( so far| already| today)?\\.$")
_先說時 = re.compile(f'^(?:After|At the end of) (?:[a-z]+ing (?:for )?)?(?P<時>{_時}),? (?P<問>how .+)\\?$')
_後說時 = f'(?P<時> (?:after|at the end of) (?:[a-z]+ing (?:for )?)?{_時})?'
_代 = f"(?:{字式('做事的代名詞')}|the [a-z]+|[A-Z][a-z]+)"
_問們 = [re.compile(f'^How many (?:more )?(?P<物>[a-z]+(?: [a-z]+)?) {身}{_後說時}\\?$') for 身 in ('(?:are|will be) (?:still )?left(?: to (?P<動>[a-z]+)| to be [a-z]+)?', '(?:still )?(?:need|have) to be [a-z]+', '(?:still )?remain(?: to be [a-z]+)?', '(?:are|will be) remaining(?: to (?P<動>[a-z]+))?', f'(?:does|do|did|will|would) {_代} (?:still )?(?:have left|have remaining)(?: to (?P<動>[a-z]+))?', f'(?:does|do|did|will|would) {_代} (?:still )?(?:need|have) (?:left )?to (?P<動>[a-z]+)', f'(?:must|should) {_代} (?:still )?(?P<動>[a-z]+)', f'(?:does|do|will) {_代} (?:still )?need(?= (?:after|at the end of) )')]
_還要多少錢 = re.compile(f'^How much more(?: money)? (?:does|do|will) {_代} (?:still )?need(?: to (?P<動>[a-z]+))?{_後說時}\\?$')
_有幾頁 = re.compile(f'\\b(?:an?|the|his|her|A|The|His|Her) (?P<書>[a-z]+) (?P<帶>with|has|that has) (?P<數>{_數}) pages\\b')
_讀了幾頁 = re.compile(f'^How many pages (?:did|does|do|has|have) {_代} read(?: in all| in total| so far)?\\?$')

def _書自己一句(身: list, i: int, m) -> list:
    if m.groupdict().get('帶') == 'has':
        return 身
    後 = 身[i][m.end():] if m.groupdict().get('帶') else 身[i][m.end('書'):]
    return [*身[:i], f"The {m['書']} has {m['數']} pages.", 身[i][:m.start()] + ('The ' if m.start() == 0 else 'the ') + m['書'] + 後, *身[i + 1:]]

def _單數(字: str) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

def _是錢(字: str) -> bool:
    import 文法部件
    return '錢' in 文法部件.型別(字.split()[-1])

def _是長度(字: str) -> bool:
    import 單位換算
    u = 單位換算.單位(_單數(字))
    return bool(u) and u.dim.startswith('長度')

def 時間放後面(問: str) -> str:
    m = _先說時.match(問)
    return f"{m['問'][0].upper()}{m['問'][1:]} after {m['時']}?" if m and (not re.search('\\b(?:after|before|when|if)\\b', m['問'])) else 問

def _同動(甲: str, 乙: str) -> bool:
    import 詞形
    return (詞形.動詞原形(甲) or 甲) == (詞形.動詞原形(乙) or 乙)

def _每天要幾個(身: list, 問: str) -> tuple:
    問今天 = re.sub(' today(?=\\?$)', '', 問)
    q = next((m for 式 in _問們 if (m := 式.match(問今天)) and m.groupdict().get('動')), None)
    每們 = [(i, m) for i, s in enumerate(身) if (m := _每天做.match(s))]
    if not q or len(每們) != 1 or (not re.search('\\bmore\\b', 問)) or q.groupdict().get('時') or (not _同動(每們[0][1]['動'], q['動'])):
        return (身, 問)
    i, m = 每們[0]
    今 = [k for k, s in enumerate(身) if k != i and re.search('\\btoday\\b', s) and (n := _做了.match(s)) and _同動(n['動'], q['動'])]
    if len(今) != 1 or _單數(q['物'].split()[-1]) not in {_單數(w) for w in m['物'].split()} or len(身) != 2:
        return (身, 問)
    return ([f"{m['誰']} needs to {q['動']} {m['數']} {m['物'].split(' of ')[0]}." if k == i else re.sub('(?: so far)? today(?=\\.)|^Today,? ', '', s) for k, s in enumerate(身)], 問今天)

def _誰要做(身: list, 問: str) -> list:
    if any((_要做.match(s) or _有得做.match(s) or _有事做.match(s) for s in 身)):
        身 = [re.sub('^So far,? ([a-z])', lambda m: m[1].upper(), s) for s in 身]
    事 = [(i, m) for i, s in enumerate(身) if (m := _有事做.match(s))]
    if len(事) != 1 or not any((式.match(問) for 式 in _問們)):
        return 身
    i, m = 事[0]
    誰們 = {n['誰'] for s in 身[i + 1:] if (n := _做了.match(s)) and _同動(n['動'], m['動'])}
    if len(誰們) != 1 or not re.fullmatch('[A-Z][a-z]+', (誰 := next(iter(誰們)))) or 誰 in ('He', 'She', 'They', 'It', 'We', 'You', 'There'):
        return 身
    return [f"{誰} needs to {m['動']} {m['數']} {m['物']}." if k == i else s for k, s in enumerate(身)]

def _還剩多少路(身: list, 問: str) -> str:
    import 文法部件
    import 詞形
    q = next((m for 式 in _問們 if (m := 式.match(問))), None)
    if not q or not _是長度(q['物']):
        return ''
    路 = [s for s in 身 if _路多長.match(s)]
    走們 = [m for s in 身 if s not in 路 and (m := _走了.match(s)) and 文法部件.走動(詞形.動詞原形(m['動']) or m['動'])]
    人 = {m['誰'].lower() for m in 走們} - {'he', 'she', 'they', 'it'}
    if len(路) != 1 or not 走們 or len(人) > 1 or (len(走們) != sum((bool(re.search('\\d', s)) for s in 身)) - 1):
        return ''
    動, 誰 = ({詞形.動詞原形(m['動']) or m['動'] for m in 走們}, next((m['誰'] for m in 走們 if m['誰'].lower() in 人), 走們[0]['誰'].lower()))
    return f"How many more {q['物']} does {(誰[0].lower() + 誰[1:] if ' ' in 誰 else 誰)} need to {動.pop()}{q['時'] or ''}?" if len(動) == 1 and (q.groupdict().get('動') or next(iter(動))) in 動 else ''
_還沒 = [re.compile(x) for x in (f'^[A-Z][a-z]+(?: is| out)? the (?:number of (?P<物>[a-z]+(?: (?!that\\b)[a-z]+)?)|(?P<路>distance))(?: that)? (?P<誰>{_代}) (?:has|have|had) (?:not yet|not|yet to) (?P<動>[a-z]+)(?: yet)?[.?]$', f'^How (?:many (?P<物>[a-z]+(?: (?!that\\b)[a-z]+)?)|(?P<路>far|much farther)) (?:has|have|had) (?P<誰>{_代}) (?:not yet|not) (?P<動>[a-z]+)(?: yet)?\\?$', f'^How many (?P<物>[a-z]+(?: (?!that\\b)[a-z]+)?)(?P<路>) (?:does|do) (?P<誰>{_代}) have (?:not yet|not) (?P<動>[a-z]+)(?: yet)?\\?$', f"^How (?:many (?P<物>[a-z]+(?: (?!that\\b)[a-z]+)?)|(?P<路>far)) (?:hasn't|haven't) (?P<誰>{_代}) (?P<動>[a-z]+)(?: yet)?\\?$")]

def _還沒做的(身: list, 問: str) -> str:
    import 詞形
    m = next((m for 式 in _還沒 if (m := 式.match(問))), None)
    if not m or any((re.search("\\bnot\\b|n't\\b|\\byet\\b", s) for s in 身)):
        return ''
    誰, 動, 物 = (m['誰'], 詞形.動詞原形(m['動']) or m['動'], m['物'])
    if m['路'] or _是長度(物):
        import 文法部件
        走 = {v for s in 身 if not _路多長.match(s) and (x := re.match('(?:(?:The|A|An) [a-z]+|[A-Z][a-z]+) (?:has |have |had )?([a-z]+)\\b', s)) and 文法部件.走動((v := (詞形.動詞原形(x[1]) or x[1])))}
        from 時間速度讀者 import _表
        動 = next(iter(走)) if 動 in _表['同一個動作都算'] and len(走) == 1 else 動
    if m['路']:
        return f'How far does {誰} still have to {動}?'
    if 物 == 'pages' and 動 == 'read' and (sum((bool(re.match(f"(?:A|The|His|Her|[A-Z][a-z]+'s) [a-z]+ has {_數} pages\\.$", s)) for s in 身)) == 1):
        return 'How many pages are left to read?'
    if _是長度(物) or any((x.search(s) for s in 身 for x in (_要做, _有得做, _幾頁的書))):
        return f'How many {物} does {誰} still need to {動}?'
    return f"How many {物} has {誰} not {m['動']}?"

def 照題(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    問 = _還沒做的(身, 問) or 問
    換 = 時間放後面(問)
    if re.match('How many more (?:does|do|must|should|will) ', 換) and len((要們 := [m['物'].split(' of ')[0] for s in 身 if (m := (_要做.match(s) or _每天做.match(s)))])) == 1:
        換 = f"How many more {要們[0]} {換[len('How many more '):]}"
    if (m := re.fullmatch(f'How much more money ((?:does|do|will) {_代} (?:still )?need) in ([a-z]+)\\?', 換)) and _是錢(m[2]):
        換 = f'How many more {m[2]} {m[1]}?'
    if len((書們 := [(i, m) for i, s in enumerate(身) for m in [_有幾頁.search(s) or _幾頁的書.search(s)] if m])) == 1 and _讀了幾頁.match(換):
        身 = _書自己一句(身, *書們[0])
    elif 書們 and len(書們) == 1 and (q := next((m for 式 in _問們 if (m := 式.match(換))), None)) and (q['物'] == 'pages') and (q.groupdict().get('動') in (None, 'read')):
        身 = _書自己一句(身, *書們[0])
        i = 書們[0][0]
        if i + 2 < len(身) and (有 := re.match('([A-Z][a-z]+) (?:has|had) the [a-z]+\\.$', 身[i + 1])) and re.match('(?:He|She) ', 身[i + 2]):
            身 = [*身[:i + 1], f"{有[1]} {身[i + 2].split(' ', 1)[1]}", *身[i + 3:]]
        換 = f"How many pages are left to read{q['時'] or ''}?"
    if (走 := _還剩多少路(身, 換)):
        return ' '.join([*身, 走])
    身, 換 = _每天要幾個(身, 換)
    身 = _誰要做(身, 換)
    們 = [m for s in 身 if (m := (_要做.match(s) or _有得做.match(s)))]
    錢們 = [m for s in 身 if (m := (_要做.match(s) or _要錢.match(s))) and _是錢(m['物'])]
    if len(錢們) == 1 and (q := (_還要多少錢.match(換) or next((m for 式 in _問們 if (m := 式.match(換)) and _是錢(m['物'])), None))):
        if (q['動'] if '動' in q.groupdict() else None) in (None, 錢們[0].groupdict().get('動')):
            return ' '.join([*身, f"How many more {錢們[0]['物']} does {錢們[0]['誰']} need{q['時'] or ''}?"])
    if len(們) == 1 and (q := next((m for 式 in _問們 if (m := 式.match(換))), None)):
        要 = 們[0]
        身 = [f"{m[1]} {要['物']}." if (m := _省了東西.match(s)) and (not m['那些'] or _單數(m['那些']) in {_單數(w) for w in 要['物'].split()}) and _同動(_做了.match(s)['動'], 要['動']) else s for s in 身]
        同樣 = _單數(q['物'].split()[-1]) in {_單數(w) for w in 要['物'].split()}
        動 = q.groupdict().get('動') or 要['動']
        手上 = any((re.search(f"\\b(?:has|have|had) (?:already )?{_數} (?:[a-z]+ )?{re.escape(q['物'].split()[-1])}", s) for s in 身))
        if 同樣 and 動 == 要['動'] and (not (手上 and (not q.groupdict().get('動')))):
            換 = f"How many more {q['物']} does {要['誰']} need to {動}{q['時'] or ''}?" if _是長度(q['物']) else f"How many {q['物']} are left to {動}{q['時'] or ''}?"
            身 = [re.sub('(?<=[a-z]) already (?=[a-z]+ed |[a-z]+ )| so far(?=\\.)', lambda m: ' ' if 'already' in m[0] else '', s) for s in 身]
    新 = ' '.join([*身, 換])
    return 新 if 新 != ' '.join(題文正規.切句(題)) else 題
