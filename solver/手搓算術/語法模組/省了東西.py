# -*- coding: utf-8 -*-
import re
from functools import lru_cache
import 詞形
from 基本.共用 import 表 as 在的字
import 數詞
import 題文正規
from 基本.查 import 字式
_數 = '\\d[\\d,]*'
_成 = '(?:\\d+/\\d+|\\d+(?:\\.\\d+)?%|half|(?:one|two|three|four|five)[- ](?:thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?))'
_名 = '(?!(?:He|She|They|It|We|You|The|His|Her|Their|This|That|Later|Then|Next|After|Each)\\b)[A-Z][a-z]+'
_不是物 = '(?!(?:in|on|at|from|to|for|and|but|with|before|after|during|of|than|more|fewer|less|back|away|later|yesterday|today|each|every|left|now|altogether)\\b)'
_物 = f'(?P<物>{_不是物}[a-z]+(?: {_不是物}[a-z]+)?)'
_那個 = '[Tt]he [a-z]+ [a-z]+'
_有幾個 = re.compile(f'\\b(?P<誰>{_名}|{_那個}) (?P<做>[a-z]+) {_數} {_物}')
_多幾個 = re.compile(f'^(?P<誰>{_名}|{_那個}) (?P<做>[a-z]+) (?P<數>{_數}) (?P<比>more|fewer|less)\\.$')
_樣 = f'(?:(?:An?|The|His|Her|My|Their) [a-z][a-z ]*?|{_名})'
_值多少 = re.compile(f'^(?P<誰>{_樣}) (?P<做>[a-z]+) (?:\\$ ?{_數}|{_數} (?P<單>[a-z]+))(?: (?:an?|per) [a-z]+)?\\.?$')
_差多少 = re.compile(f'^(?P<誰>{_樣}) (?P<做>[a-z]+) (?P<差>\\$ ?{_數}|{_數} (?P<單>[a-z]+)) (?P<比>more|less|fewer|higher|lower|farther|further)\\.?$')
_又做 = re.compile(f'^(?P<前>(?:(?:Later|Then|Afterwards|After that|Next),? )?(?P<誰>[Hh]e|[Ss]he|[Tt]hey|{_名}) (?:then |later |also )?(?P<動>(?!(?:has|have|had|is|are|was|were)\\b)[a-z]+) )(?P<數>(?:another )?{_數}(?: more)?)(?P<後>(?: (?:later|today|yesterday|(?:in|on|at|after|before|during) [^,.\\d]+))?\\.)$')
_也是 = re.compile(f'^So (?:did|does|do|has) (?P<誰>{_名})\\.$')
_做一樣的 = re.compile(f',? (?:and so (?:did|does|do|has)|as (?:did|does|do)) (?P<誰>{_名})\\.$|,? and (?P<誰二>{_名}) (?:does|has)(?: so)? (?:too|as well)\\.$')
_後面 = '(?: (?:in|out|away|off|on|onto|into|from|to|at|for|back|over|down|up|home|early|later|by|and|during|after|before|yesterday|today)\\b|[.,;])'
_幾個動了 = re.compile(f'(?:^|, and then |, and |, then |, |; | and | but )(?P<數>{_數})(?: more)? (?P<動>left(?= (?:for|the|early|to|after|before)\\b| and \\d)|(?:were|was) (?P<被>[a-z]+)(?={_後面})|{_不是物}[a-z]+(?={_後面}))')
_在的 = '|'.join(在的字()['在的介詞'])
_還有 = re.compile(f'(?P<前>\\d [^.?!]*\\band )(?P<然後>(?:then|later) )?another (?P<數>{_數})(?= (?:{_在的}|during|after|before|yesterday|today|later)\\b|\\.)')

def _同一個動作(甲: str, 乙: str) -> bool:
    return 甲 == 乙 or (詞形.查動詞(甲) or {}).get('原形', 甲) == (詞形.查動詞(乙) or {}).get('原形', 乙)

def _是好幾個(物: str) -> bool:
    末 = 物.split()[-1]
    return 詞形.幹(末) not in (None, 末)

def _前面做的(前: str, 動: str) -> str:
    們 = {m['物'] for m in re.finditer(f'\\b(?P<做>[a-z]+) {_數} {_物}', 前) if _同一個動作(m['做'], 動) and _是好幾個(m['物'])}
    return 們.pop() if len(們) == 1 else ''

def _比誰多(句: str, 前們: list) -> str:
    頭, 接, 尾 = re.split('(, (?:and|but|while) )', 句, maxsplit=1) if re.search('\\d[^,]*, (?:and|but|while) ', 句) else ('', '', 句)
    if not (m := _差多少.match(尾[:1].upper() + 尾[1:])):
        return 句
    有 = {(x['誰'], x['單']) for 前 in [*前們, *([頭] if 頭 else [])] for 段 in re.split(', (?:and|but|while) ', 前.rstrip('.')) if (x := _值多少.match(段[:1].upper() + 段[1:])) and x['做'] == m['做']}
    if len(有) != 1:
        return 句
    (他, 單), = 有
    一樣單 = 單 == m['單'] or {單, m['單']} <= {None, 'dollars', 'dollar'}
    if 他 == m['誰'] or not 一樣單 or (' ' in 他) != (' ' in m['誰']):
        return 句
    多 = {'higher': 'more', 'farther': 'more', 'further': 'more', 'lower': 'less'}.get(m['比'], m['比'])
    他 = 他[0].lower() + 他[1:] if ' ' in 他 else 他
    return f"{頭}{接}{尾[:m.start('比')]}{多} than {他}."

def _補一句(句: str, 前們: list) -> str:
    if (m := _多幾個.match(句)) and len((有 := {(x['誰'], x['物']) for 前 in 前們 for x in _有幾個.finditer(前) if _同一個動作(x['做'], m['做']) and len(re.findall(_數, 前)) == 1 and _是好幾個(x['物'])})) == 1:
        (他, 物), = 有
        說過 = {w for 前 in 前們 for w in re.findall(f'(?<!^)\\b{_名}\\b|^{_名}(?= [a-z])', 前)}
        if m['誰'] not in 說過 and 說過 <= {他}:
            他 = re.sub('^The ', 'the ', 他)
            return f"{m['誰']} {m['做']} {m['數']} {m['比']} {物} than {他}."
    if (m := _又做.match(句)) and 前們 and (物 := _前面做的(前們[-1], m['動'])) and (m['誰'].lower() in ('he', 'she', 'they') or m['誰'] in 前們[-1]):
        return f"{m['前']}{m['數']} {物}{m['後']}"
    return _還有.sub(lambda m: f"{m['前']}{m['然後'] or ''}{m['數']}{(' more' if m['然後'] else '')}", 句)

def _像樣子(字: str) -> bool:
    from 常識.集合 import 說樣子
    return bool(說樣子(字))

def _說的是哪種(前們: list) -> str:
    們 = [m['物'] for 前 in 前們 for m in re.finditer(f'\\b(?:{_數}|(?i:{數詞.串(數詞.整數詞())}))(?: of (?:the|his|her|its|their|these|those))?(?: (?:more|new|fresh|other))? {_物}', 前) if _是好幾個(m['物'].split()[0]) or _是好幾個(m['物'])]
    們 = [物 for 物 in 們 if not re.fullmatch(f"{字式('一段時間')}s", 物.split()[0])]
    們 = [物 if _是好幾個(物) else 物.split()[0] for 物 in 們]
    末 = {x.split()[-1] for x in 們}
    return 們[0] if len({*們}) == 1 else 末.pop() if len(末) == 1 else ''

def _誰動了(句: str, 前們: list) -> str:
    出, 到, 前動 = ('', 0, '')
    for m in _幾個動了.finditer(句):
        動 = 詞形.查動詞(m['被'] or m['動'])
        if 動 is None or 動['形'] == '三' or m['動'] in __import__('常識.結果', fromlist=['對錯字']).對錯字() or (動['形'] == '原' and (m['被'] or m['數'].lower() in ('1', 'one') or _像樣子(m['動']))):
            continue
        物 = _說的是哪種([*前們, 出 + 句[到:m.start('數')]])
        if not 物:
            return 句
        被 = 'were ' if 'were' in 前動 and (not m['被']) and (m['動'] != 'left') else ''
        出, 到, 前動 = (f"{出}{句[到:m.start('動')]}{物} {被}", m.start('動'), m['動'])
    return 出 + 句[到:]

def _幾成的(句: str, 前們: list) -> str:
    句 = re.sub(f'\\b({_成}) of (?:what (?:was|is|were|are) (?:left|remaining)|what (?:remained|remains)|the remainder)\\b', '\\1 of the rest', 句) if ' of it ' not in 句 else 句
    if (物 := _說的是哪種(前們)) in ('', 'dollars') or not re.search('\\b(?:rest|remaining)\\b', 句):
        return 句
    return re.sub(f'(?P<前>\\b(?P<動>[a-z]+) )(?P<成>{_成})(?= (?:to|on|in|at|and|for)\\b|[,.])', lambda m: f"{m['前']}{m['成']} of them" if 詞形.查動詞(m['動']) and m['動'] not in ('is', 'are', 'was', 'were', 'be') else m[0], 句)

def _多出來的(句: str, 前們: list) -> str:
    物 = _說的是哪種(前們)
    return re.sub(f'\\b({_數}) (spare|extra)s\\b', f'\\1 \\2 {物}', 句) if 物 else 句

def _剩幾袋(句: str, 前們: list) -> str:
    if not re.search('\\b(?:left|remain|remains|remained|remaining)\\b', 句):
        return 句
    裝 = {}
    for m in re.finditer(f'\\b{_數} (?:more |new |fresh )?(?P<袋>[a-z]+) of (?P<裡>{_不是物}(?!(?:the|his|her|their|its|them|it|these|those|a|an)\\b)[a-z]+)', ' '.join(前們)):
        裝.setdefault(m['袋'], set()).add(m['裡'])
    return re.sub(f'\\b(?P<數>{_數}) (?P<袋>[a-z]+)\\b(?! of\\b)', lambda m: f"{m[0]} of {next(iter(裝[m['袋']]))}" if len(裝.get(m['袋'], ())) == 1 else m[0], 句)

def _路多長(句: str) -> str:
    import 單位換算
    return re.sub(f'(?<![\\d.])({_數}) more ([a-z]+)\\b(?![^.?!]*? than\\b)', lambda m: f'another {m[1]} {m[2]}' if (u := 單位換算.單位(詞形.幹(m[2]) or m[2])) and u.dim.startswith('長度') else m[0], 句)

def _放回(句: str) -> str:
    return re.sub(f'\\b(put|puts) ({_數} {_不是物}[a-z]+) back\\b(?= in\\b| on\\b|\\.|,)', '\\1 back \\2', 句)

def _第幾個的(句: str, 前們: list) -> str:
    import 補省略
    if not (m := re.match('The (?:second|third|fourth|last|other)(?= (?P<動>[a-z]+) \\d)', 句)) or not 補省略.動詞形(m['動']):
        return 句
    頭們 = {同[0] for 前 in 前們 if (n := re.match('(?:The first|One)(?: [a-z]+)?? (?P<物>[a-z]+)(?= (?P<動>[a-z]+)\\b)', 前)) and 補省略.動詞形(n['動']) and (同 := 補省略.第幾個什麼(m[0], (n[0], 0)))}
    if len(頭們) != 1:
        return 句
    物 = _前面做的(前們[-1], m['動'])
    return re.sub(f"^( {m['動']} {_數})(?=\\.|{_後面})", f'\\1 {物}', 句[m.end():]).join((f'{m[0]} {頭們.pop()}', '')) if 物 else f'{m[0]} {頭們.pop()}{句[m.end():]}'

@lru_cache(maxsize=4096)
def _是樣子(字: str) -> bool:
    from 詞網帳 import wn
    料 = any((h.name() in ('substance.n.01', 'material.n.01', 'color.n.01', 'textile.n.01') for s in wn.synsets(字, 'n')[:1] for p in s.hypernym_paths() for h in p))
    return bool(wn.synsets(字, 'a') or wn.synsets(字, 's')) or 料 or _像樣子(字)

def _那一個(句: str, 前們: list) -> str:

    def 補(m):
        樣 = m['樣'].lower()
        if not _是樣子(樣):
            return m[0]
        對們 = [(a.lower(), b) for 段 in [*前們, 句[:m.start()]] for a, b in re.findall('\\b(?:[Tt]he|[Aa]n?) ([a-z]+) ([a-z]+)\\b', 段) if b not in ('one', 'ones') and _是樣子(a.lower())]
        就是 = {b for a, b in 對們 if a == 樣}
        近 = {b for 段 in [*前們[-1:], 句[:m.start()]] for a, b in re.findall('\\b(?:[Tt]he|[Aa]n?) ([a-z]+) ([a-z]+)\\b', 段) if b not in ('one', 'ones') and _是樣子(a.lower())} if not 就是 else 就是
        return f"{m['冠']} {m['樣']} {近.pop()}" if len(近) == 1 else m[0]
    return re.sub('\\b(?P<冠>[Tt]he|[Aa]n?) (?P<樣>[a-z]+) one\\b(?! of\\b)', 補, 句)

def _誰的什麼(句: str) -> str:
    m = re.match("(?:[A-Z][a-z]+'s|His|Her|The [a-z]+'s) (?P<物>[a-z]+)\\b", 句)
    return re.sub(f"(?P<前>\\b(?:than|as|exceeds|exceeded|beats|beat|trails|trailed) (?:[A-Z][a-z]+'s|the [a-z]+'s))(?=[.,]| by \\d)", f"\\g<前> {m['物']}", 句) if m else 句

def 問什麼(題: str) -> str:
    *前們, 問 = [x.strip() for x in 題文正規.切句(題)] or ['']
    m = re.match('How many (?P<多>more |fewer )?(?=(?:are|is|were|was|did|does|do|has|have|had|can|will|would|should|must)\\b)', 問)
    物 = _說的是哪種(前們) if m else ''
    return ' '.join([*前們, f'{問[:m.end()]}{物} {問[m.end():]}']) if 物 and 物 not in ('dollars', 'cents') and (not re.search(f'\\b{物.split()[-1]}\\b', 問)) else 題

def _每格幾個(句: str, 別句們: list, 問: str) -> str:
    if not re.search(f"\\b(?:{_在的}) (?:{字式('每一個')})\\b", 句, re.I) or 句.endswith('?'):
        return 句
    import 基本
    import 螺旋語 as 語
    行們 = 基本.讀(句)
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    格們 = [詞[d['號']] for d in 語.取欄(行們, '提到') if d['怎麼'] == '每一個' and d['號'] in 詞]
    省 = [d for d in 語.取欄(行們, '數') if d['怎麼跟'] == '省略' and d['值'].isdigit() and (d['跟'] not in 詞)]
    if len(格們) != 1 or len(省) != 1:
        return 句
    格 = 格們[0]['原形'].lower()
    物 = _說的是哪種([x for x in 別句們 if not x.endswith('?')])
    if not 物 or (詞形.幹(物.split()[-1]) or 物.split()[-1]) == 格:
        m = re.match(f'How many {_物}\\b', 問)
        物 = next((w for w in reversed(m['物'].split()) if _是好幾個(w)), '') if m else ''
    if not 物 or 物 in ('dollars', 'cents') or (詞形.幹(物.split()[-1]) or 物.split()[-1]) == 格:
        return 句
    到 = int(省[0]['位']) + len(省[0]['原字'])
    return f'{句[:到]} {物}{句[到:]}'

def 照題(題: str) -> str:
    句們, 出 = ([x.strip() for x in 題文正規.切句(題)], [])
    句們 = [_每格幾個(句, [*句們[:i], *句們[i + 1:]], 句們[-1]) for i, 句 in enumerate(句們)]
    for 句 in 句們:
        if (m := _也是.match(句)) and 出 and re.match(f'{_名} [a-z]+ [^,]*\\d', 出[-1]):
            出[-1] = f"{出[-1].rstrip('.')}, and {m['誰']} did the same."
            continue
        if (m := _做一樣的.search(句)) and re.match(f'{_名} [a-z]+ [^,]*\\d', 句):
            句 = f"{句[:m.start()]}, and {m['誰'] or m['誰二']} did the same."
        出.append(句 if 句.endswith('?') else _放回(_剩幾袋(_路多長(_誰動了(_多出來的(_幾成的(_補一句(_比誰多(_第幾個的(_誰的什麼(_那一個(句, 出)), 出), 出), 出), 出), 出), 出)), 出)))
    return 題 if 出 == [x.strip() for x in 題文正規.切句(題)] else ' '.join(出)
