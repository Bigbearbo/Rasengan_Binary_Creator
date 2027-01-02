# -*- coding: utf-8 -*-
import re
from functools import lru_cache
import 詞形
from 基本.共用 import 表 as 在的字
import 數詞
import 題文正規
from 基本.查 import 字式
_數 = '\\d[\\d,]*'
_成 = '(?:\\d+/\\d+|\\d+(?:\\.\\d+)?(?:%| percent\\b)|half|(?:one|two|three|four|five)[- ](?:thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?))'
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
    return 詞形.幹(末) not in (None, 末) or __import__('詞形通用').生(末, 'n', '複') == 末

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
    if re.match('an? ', 他) and 他.split()[1:] == m['誰'].split()[-1:]:
        他 = f'the first {他.split()[1]}'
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
    if _一群裡.match(句) and (not _兩樣的.search(句)):
        return 句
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
_一群裡 = re.compile(f'(?i)^(?:in|of|among|out of) (?:(?:an?|the) (?P<群>[a-z]+) (?:of|by|with) |the )?(?P<全>{_數}) (?P<物>[a-z]+)(?P<處>(?: [a-z]+ed)?(?: (?:on|in|at) (?:an?|the|his|her|their) [a-z]+(?: [a-z]+)?)?), ')
_沒說幾個 = re.compile('(?i)^(?:of|among|out of) (?:all )?(?:the|his|her|their|its) (?P<物>[a-z]+)(?P<處> (?:in|on|at|inside) [^,]+), ')
_是哪種 = re.compile(f'(?P<幾>{_數}) (?:of them |(?P<物>[a-z]+) )?(?:are|were) (?P<樣>[a-z-]+(?: [a-z-]+)?)', re.I)
_這些裡 = re.compile('(?i)^(?:of|among|out of) (?:these|those|them), ')
_冒號開 = re.compile(f'(?P<頭>[^:]*?\\b(?P<全>{_數}) (?P<物>[a-z]+)(?: [a-z ]+)?): ')
_一份是 = re.compile(f'(?P<幾>{_成}|{_數}|the (?:rest|others)) (?:of them )?(?P<後>(?:are|were) [a-z ]+)', re.I)
_兩樣的 = re.compile('(?i)\\b(?:both|neither|either|only|also|at least|all(?! (?:the )?others\\b))\\b')
_一份做 = re.compile(f'(?P<幾>{_成}|{_數}|(?:the|all) (?:rest|others?)|all the others?|every(?:one|body) else) (?:of (?:them|the (?P<裡>[a-z]+)) )?(?P<動>[a-z]+)\\b(?P<後>[^,;]*)', re.I)
_接著一份 = re.compile(f'(?:, and |, | and |; )(?=(?:{_成}|{_數}|(?:the|all) (?:rest|others)|all the others|every(?:one|body) else) [a-z]+\\b)', re.I)

def _一群裡的(句: str, 前們: list) -> str:
    if (冒 := _冒號開.match(句)) and _是好幾個(冒['物']):
        件們 = [_一份是.fullmatch(x) for x in re.split(', and |, | and ', 句[冒.end():].rstrip('.'))]
        if len(件們) > 1 and all(件們) and (any((re.match('the ', m['幾'], re.I) or re.match(_成, m['幾'], re.I) for m in 件們)) or sum((int(m['幾']) for m in 件們)) == int(冒['全'])):
            return f"{冒['頭']}. " + ' '.join((f"{m['幾'][0].upper()}{m['幾'][1:]} of the {冒['物']} {m['後']}." for m in 件們)).replace('The others of', 'The rest of')
    if (無 := _沒說幾個.match(句)) and _是好幾個(無['物']) and (not 句.endswith('?')) and (len((件們 := [_是哪種.fullmatch(x) for x in re.split(', and |, | and ', 句[無.end():].rstrip('.'))])) > 1) and all((m and m['物'] in (None, 無['物']) for m in 件們)):
        名 = [f"{m['幾']} {m['樣']}" + ('' if _是好幾個(m['樣'].split()[-1]) else f" {無['物']}") for m in 件們]
        return f"There are {', '.join(名[:-1])}{',' * (len(名) > 2)} and {名[-1]}{無['處']}."
    開 = _一群裡.match(句)
    物 = 開['物'] if 開 and _是好幾個(開['物']) else '' if 開 else _說的是哪種(前們)
    if not 物 or 物 in ('dollars', 'cents') or 句.endswith('?'):
        return 句
    if _兩樣的.search(句):
        return 句
    if not 開 and (這 := _這些裡.match(句)) and (一 := _一份做.fullmatch(句[這.end():].rstrip('.'))) and (一['裡'] in (None, 物)):
        return f"{一['幾'][0].upper()}{一['幾'][1:]} of the {物} {一['動']}{一['後']}."
    是動 = lambda w: (v := 詞形.查動詞(w)) and v['形'] in ('原', '過', '過分') and (w not in ('are', 'were', 'be')) and (not _像樣子(w))
    if (m := re.match('(?:Everyone|Everybody) else (?P<動>[a-z]+)\\b', 句)) and (動 := 詞形.查動詞(m['動'])) and ('人' in __import__('文法部件').型別(詞形.幹(物) or 物)):
        return f"The rest of the {物} {(動['原形'] if 動['形'] == '三' else m['動'])}{句[m.end():]}"
    件們 = [_一份做.fullmatch(x) for x in _接著一份.split(句[開.end() if 開 else 0:].rstrip('.'))]
    件們 = [m and (_一份做.fullmatch(f"{m['幾']} {詞形.查動詞(m['動'])['原形']}{m['後']}") if re.match('(?i)every', m['幾']) and (詞形.查動詞(m['動']) or {}).get('形') == '三' else m) for m in 件們]
    件們 = [m and (_一份做.fullmatch(f"{m['幾']} are {m['動']}{m['後']}") if m['動'] not in ('are', 'were') and m['幾'].lower().startswith(('the ', 'all ')) and (not 是動(m['動'])) and 有是 else m) for m in 件們] if (有是 := any((m and m['動'] in ('are', 'were') for m in 件們))) else 件們
    if not all(件們) or any((m['裡'] not in (None, 物) for m in 件們)) or (not all((有是 and m['動'] in ('are', 'were') and (開 or 件們[0]['裡']) or 是動(m['動']) or (m['動'] in ('are', 'were') and re.match(' [a-z]+ing\\b', m['後'])) for m in 件們))) or (len(件們) < 2) or (not 開 and (not 件們[0]['裡']) and (not any((re.match(_成, m['幾'], re.I) for m in 件們)))):
        return 句
    整 = [int(m['幾']) for m in 件們 if m['幾'].isdigit()]
    if 開 and 開['全'].isdigit() and (sum(整) > int(開['全'])):
        return 句
    處 = 開['處'] or '' if 開 else ''
    處 = '' if re.fullmatch(' [a-z]+ed', 處) else 處
    頭 = f"There are {開['全']} {物}{處}{(' in the ' + 開['群'] if 開['群'] and '一群人' in __import__('文法部件').型別(開['群'].lower()) else '')}. " if 開 else ''
    return 頭 + ' '.join((f"{m['幾'][0].upper()}{m['幾'][1:]} of the {物} {m['動']}{m['後']}." for m in 件們)).replace('The others of', 'The rest of').replace('All others of', 'The rest of').replace('All the others of', 'The rest of').replace('Everyone else of', 'The rest of').replace('Everybody else of', 'The rest of')

def _多出來的(句: str, 前們: list, 問: str='') -> str:
    import 數詞
    數 = f'(?:{_數}|{數詞.串(數詞.整數詞())})'
    物 = _說的是哪種(前們)
    if not 物 and (多 := re.search(f'(?i)\\b(?:each|every) (?:[a-z]+ ){{2,4}}{數} (?:spare|extra)s\\b', 句)) and (not re.search('\\b(?:spare|extra)s\\b', 問)):
        數過 = next((們 for x in (句[:多.start()], *前們[-1:]) if (們 := {*re.findall(f'\\b{數} ((?!(?:spare|extra)s?\\b)[a-z]+)\\b', x)})), set())
        物 = 數過.pop() if len(數過) == 1 else ''
    return re.sub(f'\\b({數}) (spare|extra)s\\b', f'\\1 \\2 {物}', 句) if 物 else 句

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
    if not (m := re.match('The (?:second|third|fourth|last|other)(?= (?P<動>[a-z]+) (?:for )?(?:\\d|an? (?:third|quarter|half|fifth|sixth) of ))', 句)) or not 補省略.動詞形(m['動']):
        return 句
    頭們 = {同[0] for 前 in 前們 if (n := re.match("(?:The first|One|(?:The |An? )?[A-Za-z]+'s first)(?: travel(?= [a-z]+ [a-z]+ ))?(?: [a-z]+)?? (?P<物>[a-z]+)(?= (?P<動>[a-z]+)\\b)", 前)) and 補省略.動詞形(n['動']) and (同 := 補省略.第幾個什麼(m[0], (n[0], 0)))}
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
    if (m := re.match('(?P<頭>What (?:percentage|percent|fraction)) (?P<動>[a-z]+)\\b', 問)) and (詞形.查動詞(m['動']) or {}).get('形') in ('原', '過') and (物 := _說的是哪種(前們)) and _是好幾個(物) and (物 not in ('dollars', 'cents')):
        return ' '.join([*前們, f"{m['頭']} of the {物}{問[m.end('頭'):]}"])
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
        出.append(句 if 句.endswith('?') else _放回(_剩幾袋(_路多長(_誰動了(_多出來的(_幾成的(_一群裡的(_補一句(_比誰多(_第幾個的(_誰的什麼(_那一個(句, 出)), 出), 出), 出), 出), 出), 出, 句們[-1]), 出)), 出)))
    return 題 if 出 == [x.strip() for x in 題文正規.切句(題)] else ' '.join(出)

def 另一個什麼(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    *身, 問 = 原 = 題文正規.切句(題) or ['']
    if 接基本行.中文題(題) or not 身 or (not re.search('(?i)\\bone [a-z]+', ' '.join(身))):
        return 題
    出, 說過, 兩個的, 等第二 = ([], [], set(), '')
    for k, 句 in enumerate(身):
        行 = 接基本行.基本行(句)
        if 等第二 and (m := re.match(f'The other (?={等第二}\\b)', 句)):
            句, 等第二 = ('The second ' + 句[m.end():], '')
        詞, 字們 = ({d['號']: d for d in 語.取欄(行, '詞')}, {d['號']: d for d in 語.取欄(行, '字')})
        一們 = [詞[n['跟']] for n in 語.取欄(行, '數') if n['值'] == '1' and n['原字'].lower() == 'one' and (n['怎麼跟'] == '幾個') and (n['跟'] in 詞) and (詞[n['跟']]['型別'] not in ('時間', '錢', '度量'))]
        補們 = [字們[r['誰']] for r in 語.取欄(行, '角') if r['角色'] in ('處', '到', '內', '主') and r['誰'] in 字們 and (字們[r['誰']]['原字'].lower() in ('another', 'other', 'second', 'third', 'fourth'))]
        if len({d['原形'] for d in 一們}) == 1:
            物 = 一們[0]
            for w in sorted(補們, key=lambda w: -int(w['位'])):
                尾 = int(w['位']) + len(w['原字'])
                句 = f"{句[:尾]} {物['原字']}{句[尾:]}"
            分開說了 = 物['原形'] in 兩個的 and any((d['原形'] != 'be' for d in 語.取欄(行, '動'))) and any((re.search(f"(?i)\\bthe other {物['原字']}\\b", 後句) for 後句 in 身[k:k + 2]))
            if 分開說了 and len(re.findall(f"(?i)\\bother {物['原字']}\\b", ' '.join(身))) == 1 and (not re.search(f"(?i)\\b(?:one|another) {物['原字']}\\b", 問)):
                問 = re.sub(f"\\bthe other (?={物['原字']}\\b)", 'the second ', 問)
            if (補們 or 分開說了) and len(一們) == 1 and (物['型別'] not in ('人', '一群人')) and (not re.search(f"(?i)\\b(?:one|other|another) {物['原字']}\\b", 問)):
                序 = iter(['the first', 'the second', 'the third', 'the fourth', 'the fifth'])
                句 = re.sub(f"\\b(?:one|another|the other|a (?:second|third|fourth)) (?={物['原字']}\\b)", lambda m: next(序, m[0][:-1]) + ' ', 句 if 補們 else 句[:1].lower() + 句[1:] if 句.startswith('One ') else 句)
                句, 等第二 = (句[:1].upper() + 句[1:], '' if 'second' in 句 else 物['原字'])
            說過.append((物['原形'], 1 + sum((len(re.findall(f"(?i)\\b(?:{x}) {物['原字']}\\b", 句)) for x in ('another', 'the other', '(?:a|the) (?:second|third|fourth)')))))
        elif 說過 and re.match(f'(?i)(?:the other|another|a (?:second|third)) {說過[-1][0]}\\b', 句):
            說過[-1] = (說過[-1][0], 說過[-1][1] + 1)
        兩個的 |= {詞[n['跟']]['原形'] for n in 語.取欄(行, '數') if n['值'] == '2' and n['怎麼跟'] == '幾個' and (n['跟'] in 詞)}
        出.append(句)
    新問 = 問
    行 = 接基本行.基本行(問)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    問物 = next((詞[n['跟']]['型別'] for n in 語.取欄(行, '數') if n['值'] == 'x' and n['跟'] in 詞), '人')
    for n in 語.取欄(行, '數'):
        if len(說過) == 1 and 問物 not in ('人', '一群人') and (n['值'] in ('2', '3', 'both')) and (n['跟'] in 詞) and (詞[n['跟']]['原形'] == 說過[0][0]) and (not any((r['誰'] == n['跟'] and r['依據'] == 'of' for r in 語.取欄(行, '角')))) and ({'both': 2}.get(n['值']) in (None, 說過[0][1])) and (n['值'] == 'both' or int(n['值']) == 說過[0][1]):
            前 = 問[:int(n['位'])]
            新問 = f"{(前 if 前.endswith('the ') else 前 + 'the ')}{問[int(詞[n['跟']]['位']):]}"
    if len(說過) == 1 and 說過[0][1] == 2 and (' than ' not in 新問) and (m := re.match(f'(How many (?:more|fewer) [a-z ]+ (?:are|were) (?P<介>in|on) the (?P<哪>first|second) (?P<物>[a-z]+))\\?$', 新問)) and ((詞形.單(m['物']) or m['物']) == 說過[0][0]):
        新問 = f"{m[1]} than {m['介']} the {('second' if m['哪'] == 'first' else 'first')} {m['物']}?"
    新 = ' '.join([*出, 新問])
    return 新 if [*出, 新問] != 原 else 題
另一個什麼.說得出 = lambda 題, 句: '前面剛好說了那幾個' if 句.endswith('?') else ''
_得幾 = re.compile('\\b(?P<誰>[A-Z][a-z]+) scored? (?P<n>\\d+|[a-z]+)(?P<多> more| fewer)?(?P<比> (?:points )?than (?P<乙>[A-Z][a-z]+))?(?P<物> points)?(?=,|\\.| and )')

def _多得幾分(題: str) -> str:
    們 = list(_得幾.finditer(題))
    if len(們) < 2 or not all((m['n'].isdigit() or m['n'] in 數詞.個 for m in 們)) or len({m['誰'] for m in 們}) != len(們) or (not any((m['多'] for m in 們)) and ' scores?' not in 題):
        return 題
    出, 到 = ([], 0)
    for 前, m in zip([None, *們], 們):
        if m['多'] and 前:
            出 += [題[到:m.start()], f"{m['誰']} scored {m['n']}{m['多']} points than {m['乙'] or 前['誰']}"]
        else:
            出 += [題[到:m.end()]]
        到 = m.end()
    題 = ''.join([*出, 題[到:]])
    return re.sub('What (?:is|was) the (?:sum|total) of (?:their|the(?: two| three)?|all(?: the| of their)?) scores\\?$', 'How many points did they score in all?', 題)

def 得了幾分(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    題 = _多得幾分(題)
    if 接基本行.中文題(題) or not re.search('\\bscored? \\d+(?: (?:and|on|in)\\b|[.,])', 題):
        return 題
    出 = 題文正規.切句(題)
    行們 = [接基本行.基本行(句) for 句 in 出]
    單 = {d['原字'].lower() for 行 in 行們 for d in 語.取欄(行, '詞') for n in 語.取欄(行, '數') if n['跟'] == d['號'] and n['怎麼跟'] == '幾個' and (n['值'] != '1')}
    if any((d['原形'] == 'score' for d in 語.取欄(行們[-1], '動'))):
        單 = {d['原字'].lower() for d in 語.取欄(行們[-1], '詞') for n in 語.取欄(行們[-1], '數') if n['跟'] == d['號'] and n['值'] == 'x'} or 單
    單 = 單 or {'points'}
    if len(單) != 1:
        return 題
    for i, (句, 行) in enumerate(zip(出, 行們)):
        尾們 = {int(d['位']) + len(d['原字']) + 1 for d in 語.取欄(行, '動') if d['原形'] == 'score'}
        for n in sorted(語.取欄(行, '數'), key=lambda d: -int(d['位'])):
            迄 = int(n['位']) + len(n['原字'])
            if int(n['位']) in 尾們 and n['怎麼跟'] != '幾個' and re.match('\\.|,| (?:and|on|in)\\b', 句[迄:]):
                句 = f'{句[:迄]} {next(iter(單))}{句[迄:]}'
        出[i] = 句
    return ' '.join(出) if 出 != 題文正規.切句(題) else 題

def 隊伍就是他們(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    *身, 問 = 題文正規.切句(題) or ['']
    if 接基本行.中文題(題) or not 身 or (not re.search('(?i)\\bhow many more\\b.*\\b(?:needs?|must|have to)\\b', 問)) or re.search('(?i)\\b(?:other|rest|another|each|every|per)\\b', 題):
        return 題
    行們 = [接基本行.基本行(句) for 句 in [*身, 問]]
    要 = [(k, d) for k, 行 in enumerate(行們[:-1]) for d in 語.取欄(行, '動') if d['原形'] == 'need']
    if len(要) != 1:
        return 題
    k = 要[0][0]
    詞 = {d['號']: d for d in 語.取欄(行們[k], '詞')}
    物 = next((詞[n['跟']]['原字'] for n in 語.取欄(行們[k], '數') if n['跟'] in 詞), '')
    出 = [*身]
    for i, 行 in enumerate(行們[:-1]):
        for 動 in sorted((d for d in 語.取欄(行, '動') if d['原形'] == 'score'), key=lambda d: -int(d['位'])) if 物 else ():
            尾 = int(動['位']) + len(動['原字'])
            光 = next((n for n in 語.取欄(行, '數') if int(n['位']) == 尾 + 1), None)
            if 光:
                出[i] = f"{出[i][:int(動['位'])]}{('gets' if 動['時態'] == '現在' and 動['原字'] != 'score' else 'got')}{出[i][尾:]}"
    人 = {d['原字'] for 行 in 行們[:-1] for d in 語.取欄(行, '詞') if d['型別'] == '人' and d['原字'][:1].isupper()}
    群 = '|'.join(_群字())
    if len(人) > 1:
        他們 = lambda s: re.sub(f'(?i)\\b(?:their|the) (?:{群}) needs?\\b', lambda m: 'They need' if m[0][0].isupper() else 'they need', re.sub(f'(?i)\\bdoes (?:their|the) (?:{群})\\b', 'do they', s))
        出, 問 = ([*map(他們, 出)], 他們(問))
        出 = [s for s in 出 if not re.fullmatch(f'[A-Z][a-z]+ and [A-Z][a-z]+ are on (?:the same|a|one) (?:{群})\\.', s)]
    新 = ' '.join([*出, 問])
    return 新 if [*出, 問] != 題文正規.切句(題) else 題

def _群字() -> tuple:
    return ('team', 'class', 'group', 'club', 'school', 'family')
