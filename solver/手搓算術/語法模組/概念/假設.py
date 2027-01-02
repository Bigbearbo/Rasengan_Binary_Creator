# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
from 概念 import 閒話
_有 = ('有',)
換了 = '問的是換成另一種做法，這件不算'

class 換不了(Exception):
    pass

def _料(句: str):
    from .行成事實 import _料 as 料
    return 料(句)

def _那筆(料) -> list:
    return [(d['動'], d['值'], 料.詞.get(d['物'], {}).get('原形', '')) for d in 料.桌.取('進出') if d['情形'] in ('發生', '沒說')]

def _同一種(甲: str, 乙: str) -> bool:
    return 甲.split()[0] == 乙.split()[0]

def 一個都沒(料) -> bool:
    return any((d['值'] == 'any' for d in 語.取欄(料.行, '數'))) or any((d['原字'].lower() == 'any' for d in 語.取欄(料.行, '字')))

def 比真的(問句: str) -> tuple | None:
    import 共用線_價目 as 價
    料 = _料(問句)
    問的 = {d['跟'] for d in 語.取欄(料.行, '數') if d['值'] == 'x'}
    比 = [(m, 往) for m in 語.取欄(料.行, '修') if m['號'] in 問的 and (往 := 價._表['和差字']['向'].get(m['修'].lower()))]
    動 = sorted(料.動.values(), key=lambda d: int(d['位']))
    if len(比) != 1 or not 動 or 動[0]['情形'] != '不知道' or (料.類.get(動[0]['號']) not in _有) or any((d['情形'] != '發生' for d in 動[1:])):
        return None
    位 = int(比[0][0]['位'])
    return (當真(問句[:位] + 問句[位 + len(比[0][0]['修']):].lstrip()), 1 if 比[0][1] == 'more' else -1)

def 當真(問句: str) -> str:
    return 問句.replace(' would ', ' will ')

def 換掉那件(描述: list, 搬來: int) -> dict:
    出 = {}
    if not 搬來:
        return 出
    for i in range(len(描述) - 搬來, len(描述)):
        料 = _料(描述[i])
        if (沒 := ([v['原形'] for v in 料.動.values() if v['情形'] == '沒做'] if 一個都沒(料) else [])):
            if all((v['時態'] != '更早' for v in 料.動.values())) and 閒話.沒人做(描述[i]):
                continue
            物們 = {料.詞[r]['原形'] for v in 料.動.values() if v['情形'] == '沒做' for r in 料.誰(v['號'], '受') if r in 料.詞}
            誰們 = {料.詞[r]['原字'].lower() for v in 料.動.values() if v['情形'] == '沒做' for r in 料.誰(v['號'], '主') if r[:1] == '人' and r in 料.詞}
            做過 = {k: _料(s) for k, s in enumerate(描述[:len(描述) - 搬來])}
            別人 = lambda 料甲: 誰們 and (主 := {料甲.詞[r]['原字'].lower() for v in 料甲.動.values() for r in 料甲.誰(v['號'], '主') if r[:1] == '人' and r in 料甲.詞}) and (not 主 & 誰們)
            中 = [k for k, 甲 in 做過.items() if any((_同一種(a, 沒[0]) and (not 物們 or not c or c in 物們) for a, _, c in _那筆(甲))) and (not 別人(甲))]
            if not 中 and 物們 and any((_同一種(a, 沒[0]) for 甲 in 做過.values() for a, _, _ in _那筆(甲))):
                出[i] = 換了
                continue
            if not 中 and all((v['時態'] != '更早' for v in 料.動.values())):
                continue
            if len(沒) != 1 or not 中 or any((len(_那筆(_料(描述[k]))) != 1 for k in 中)):
                raise 換不了('說一個都沒做的是哪一件，前面沒說')
            出.update(dict.fromkeys([*中, i], 換了))
            continue
        寫明 = bool(re.search('(?i)\\b(?:instead|rather than)\\b', 描述[i]))
        if not 寫明 and (not any((v['時態'] == '更早' and v['情形'] in ('發生', '沒說') for v in 料.動.values()))):
            continue
        新, 舊 = (_那筆(料), [(d['動'], d['值']) for d in 料.桌.取('進出') if d['情形'] == '沒做'])
        if not 寫明 and (not 新):
            continue
        if len(新) != 1 or len(舊) > 1:
            raise 換不了('換掉的是哪一件，沒讀清楚')
        動, _, 物 = 新[0]
        動, 值 = 舊[0] if 舊 else (動, None)
        們 = {k: _那筆(_料(s)) for k, s in enumerate(描述[:len(描述) - 搬來])}
        中 = [k for k, 筆 in 們.items() if any((_同一種(a, 動) and (值 is None or b == 值) and (not c or not 物 or c == 物) for a, b, c in 筆))]
        if not 寫明 and (not 中):
            continue
        if len(中) != 1 or len(們[中[0]]) != 1:
            raise 換不了('要換掉的那件事，前面沒說，或說了不只一次')
        出[中[0]] = 換了
    return 出

def _假如有幾個(料, 句: str):
    連 = [d for d in 語.取欄(料.行, '連') if d['怎麼連'] == '若']
    if len(連) != 1 or 料.動.get(連[0]['對誰'], {}).get('情形') != '不知道':
        return None
    果 = 連[0]['對誰']
    if 果 not in 料.動 or 料.類.get(果) not in _有 or len((主 := 料.誰(果, '主'))) != 1 or (len((受 := 料.誰(果, '受'))) != 1) or ((數 := (料.跟的數(受[0]) if 受[0] in 料.詞 else None)) is None):
        return None
    if not re.fullmatch('\\d+(?:/\\d+|\\.\\d+)?', str(數['值'])) or 主[0] not in {**料.詞, **料.代}:
        return None
    誰 = {**料.詞, **料.代}[主[0]]
    前 = 句[:int(誰['位'])].rstrip()
    if not 前.endswith(',') or 連[0]['號'] not in 料.動 or int(料.動[連[0]['號']]['位']) > int(誰['位']):
        return None
    return (f"{前} how many {料.詞[受[0]]['原字']} would {誰['原字']} have?", str(數['值']))

def 多餘的(描述: list, 算) -> dict:
    出 = {}
    for i, 句 in enumerate(描述):
        if (問 := _假如有幾個(_料(句), 句)) is None:
            continue
        得 = 算(' '.join([*(s for k, s in enumerate(描述[:i]) if k not in 出), 問[0]]))
        if 得 is not None and str(得) == 問[1]:
            出[i] = f'假設的，照前面說的算也是 {問[1]}，沒有多說什麼'
    return 出
_現在字 = '(?: (?:now|currently|right now|actually|at the moment|at present|already))*'
_問現有 = re.compile(f'^(?P<頭>How (?:many|much)(?: [a-z]+)*?) (?P<助>do|does|are|is) (?P<誰>[^?]+?){_現在字}(?P<有> have| own)?(?: saved(?: up)?| left)?{_現在字}\\?$')
_問做了 = re.compile(f'^(?P<頭>How (?:many|much)(?: [a-z]+)*?) (?:has|have) (?P<誰>[^?]+?) (?P<做>[a-z]+)(?: so far| already)?{_現在字}\\?$')
_加進拿走 = re.compile('^(?P<怎麼>Adding|Putting|Bringing|Removing|Taking) (?P<n>\\S+?)(?: more)? (?P<x>[a-z ]+?) (?P<往>to|in|into|on|from|out of|off) (?P<處>the [a-z]+) (?:would|will) (?:give|make|bring|leave)(?: (?:it to|a total of|us))? (?P<後>\\S+ [a-z]+)\\b.*$')
_還差寫法 = (re.compile('^With (?P<差>(?:\\S+ (?:more|fewer|less|extra|additional)|(?:another|an additional|an extra) \\S+)(?: [a-z]+)*), (?P<誰>[^,]+?) (?:would|will) (?:have|reach|get to|contain|hold|own) (?P<後>.+)$'), re.compile('^(?P<誰>[^,]+?) needs? (?P<差>\\S+ more(?: [a-z]+)*) to (?:buy|get|afford|pay for) .+? (?:that|which) (?:costs?|is) (?P<後>\\S+(?: dollars)?)$'), re.compile('^(?P<誰>[^,]+?) needs? (?P<差>\\S+ more(?: [a-z]+)*) to (?:buy|get|afford|pay for) an? (?P<後>\\S+[ -]dollar)\\b.*$'), re.compile('^(?P<差>\\S+ more(?: [a-z]+)*) (?:would|will) give (?P<誰>[A-Z][a-z]+|the [a-z]+|him|her|them) (?P<後>(?:a total of )?\\S+ [a-z]+)$'), re.compile('^(?P<誰>[^,]+?) needs? (?P<差>\\S+ more(?: [a-z]+)*) to (?:have|get to|get|reach|make|own) (?P<後>(?:a total of )?\\S*\\d\\S*(?: [a-z]+)*|as many .+)$'), re.compile('^(?P<誰>[^,]+?) (?:is|are) (?P<差>\\S+(?: [a-z]+)?) short of (?:having )?(?P<後>\\S+(?: [a-z]+)?)$'))

def _名詞(段: str) -> str:
    料 = _料(段[:1].upper() + 段[1:] + '.')
    中 = [k for k in 料.詞 if (n := 料.跟的數(k)) is not None and n['怎麼跟'] == '幾個' and (料.詞[k]['型別'] != '時間')]
    if len(中) != 1:
        return ''
    return ' '.join([*(m['修'] for m in 料.修 if m['號'] == 中[0] and m['修'] not in ('more', 'fewer', 'less', 'only')), 料.詞[中[0]]['原字']])

def _拆假如(句: str):
    for 式 in _還差寫法:
        if (m := 式.match(句.rstrip('.'))):
            差 = re.sub('^(\\S+) (?:extra|additional)\\b', '\\1 more', re.sub('^(?:another|an additional|an extra) (?=\\S)', '', m['差']))
            差 = 差 if re.search(' (?:more|fewer|less)\\b', 差) else re.sub('^(\\S+)', '\\1 more', 差)
            差 = 差[:1].lower() + 差[1:]
            誰 = {'him': 'he', 'her': 'she', 'them': 'they'}.get(m['誰'], m['誰'])
            後 = re.sub('[ -]dollar$', ' dollars', re.sub('^\\$(\\d[\\d,.]*)$', '\\1 dollars', m['後']))
            return (f'{誰} had {差}', f'{誰} would have {後}')
    if (m := _加進拿走.match(句.rstrip('.'))) and (m['怎麼'] in ('Removing', 'Taking')) == (m['往'] in ('from', 'out of', 'off')):
        return (f"there were {m['n']} {('fewer' if m['怎麼'] in ('Removing', 'Taking') else 'more')} {m['x']} in {m['處']}", f"there would be {m['後']}")
    料 = _料(句)
    若 = [d for d in 語.取欄(料.行, '連') if d['怎麼連'] == '若']
    if len(若) != 1 or 若[0]['對誰'] not in 料.動 or 若[0]['號'] not in 料.動 or (料.動[若[0]['對誰']]['情形'] not in ('不知道', '還沒')):
        return None
    體, 後位 = (句.rstrip('.'), int(料.動[若[0]['對誰']]['位']))
    if re.match('(?i)if ', 體):
        for m in re.finditer(', (?:then )?', 體):
            if m.end() <= 後位:
                return (體[3:m.start()], 體[m.end():])
        return None
    前, 有, 後 = 體.partition(' if ')
    return (後, 前.rstrip(',')) if 有 and 後位 < len(前) else None

def _成真(後: str) -> str:
    後 = re.sub("\\b(he|she|it|they|there|we|I)'(?:ll|d)\\b", '\\1 would', 後)
    後 = re.sub('\\b(would|will) (?:reach|get to|contain|hold|own)\\b', '\\1 have', 後)
    後 = re.sub(' (?:in total|in all|altogether|on board|inside|in there)$', '', 後)
    m = re.match('^(?P<誰>.+?) (?:will|would) (?:then )?(?P<只>only |just |still )?(?P<動>have|be|remain)\\b(?P<尾>.*)$', 後)
    if not m:
        return ''
    if m['動'] == 'remain':
        return f"{m['誰']} are left{m['尾']}"
    多 = m['誰'].lower() in ('they', 'we', 'i', 'you', 'there') or re.match('(?:only )?\\d|[A-Za-z]+ and ', m['誰']) is not None or m['動'] == 'be'
    return f"{m['誰']} {(('have' if 多 else 'has') if m['動'] == 'have' else 'are')} {('' if m['只'] == 'still ' else m['只'] or '')}{m['尾'].lstrip()}".rstrip()

def _真的做了(若: str, 物: str, 誰後: str) -> str:
    頭 = 若.split()[0]
    if 頭.lower() in ('he', 'she', 'they', 'it') and re.match('[A-Z]|the ', 誰後) and (誰後.lower() not in ('they', 'there')):
        若 = 誰後 + 若[len(頭):]
    若 = re.sub('\\b(\\S+)( more| fewer| less)?(?: of (?:them|his|her|their|the)(?: [a-z]+)?)?$', lambda m: f"{m[1]}{m[2] or ''} {物}" if m[2] or ' of ' in m[0] or m[1].isdigit() else m[0], 若)
    若 = re.sub('(?i)^(?:someone|somebody) (?:gave|gives) ([A-Z][a-z]+) ', '\\1 got ', 若)
    if (m := re.match('^there were (\\S+) (more|fewer|less) (.+?)(?: (?:in|on|at) (the .+))?$', 若, re.I)):
        處 = m[4] or 'the room'
        return f'{m[1]} more {m[3]} were brought into {處}' if m[2] == 'more' else f'{m[1]} {m[3]} were taken out of {處}'
    若 = re.sub('^(.+?) (?:had|has|have) (\\S+) more\\b', '\\1 got \\2 more', 若)
    若 = re.sub('^(.+?) (?:had|has|have) (\\S+) (?:fewer|less)\\b', '\\1 lost \\2', 若)
    for 幾倍, 變 in (('twice', 'doubled'), ('(?:3|three) times', 'tripled'), ('(?:4|four) times', 'quadrupled')):
        若 = re.sub(f'^(.+?) had {幾倍} as many(?: [a-z]+)?$', f'\\1 {變} his {物}', 若)
    return 若
_還差問 = re.compile('^(?P<頭>How (?:many|much) more(?: [a-z]+)*?) (?P<助>do|does|did|would|will) (?P<誰>[^?]+?) need(?: to (?:have|get|reach|make|own|get to))? (?P<幾>(?:a total of )?\\$?\\d[\\d,.]*(?: [a-z]+)*)\\?$')

def _問的換過(身: list, 問: str) -> tuple:
    if (m := _還差問.match(問)) and 身:
        誰 = m['誰']
        要 = 'want' if 誰.lower() in ('they', 'we', 'i', 'you') or ' and ' in 誰 else 'wants'
        幾 = m['幾'] if re.search('[a-z$]', m['幾']) else f"{m['幾']} {m['頭'].split()[-1]}"
        幾 = re.sub('\\$(\\d[\\d,.]*)', '\\1 dollars', 幾)
        頭 = 'How many more dollars' if 幾.endswith('dollars') else m['頭']
        return ([*身, f'{誰[:1].upper()}{誰[1:]} {要} to have {幾}.'], f"{頭} {m['助']} {誰} need?")
    if 身 and re.search('(?i)\\bif\\b', 問) and re.search('\\b(?:would|will)\\b', 問):
        for 字, 改 in (('more', 'got \\1 more'), ('(?:fewer|less)', 'lost \\1')):
            問 = re.sub(f'(?<=\\w )had (\\d\\S*) {字}\\b', 改, 問)
    return (身, 問)

def _有說過(前: list, 後: list, 誰: str) -> bool:
    主 = f"(?:{re.escape(誰)}(?!')|He|She|They|It|There)\\b" if 誰 else ''
    有數 = lambda x: re.search('\\d', x) and (not re.search('\\bwants?\\b', x))
    return any((有數(x) and re.match(主, x) for x in 前)) or (bool(誰) and any((有數(x) and re.match(主 + ' (?:has|have|had)\\b', x) for x in 後)))
現在幾個 = '〔現在幾個〕'
_像假如 = re.compile("\\b(?:would|will|needs?|short of)\\b|'(?:ll|d) ")

def _假如那句(題: str):
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    中 = [(i, 兩) for i, x in enumerate(身) if _像假如.search(x) and (兩 := _拆假如(x))]
    if len(中) != 1:
        return None
    i, 兩 = 中[0]
    若, 後 = (re.sub('^(?:He|She|They|It|There|Someone|Somebody|The|My|His|Her)\\b', lambda m: m[0].lower(), x) for x in 兩)
    收 = re.search(' to ([A-Z][a-z]+)$', 若)
    前的 = {m[1] for x in 身[:i] if (m := re.match('([A-Z][a-z]+) (?:has|had) \\d', x))}
    if 收 and re.match('(?:he|she) ', 若) and (len(前的) == 1) and (收[1] not in 前的) and 後.startswith(收[1] + ' '):
        若 = [*前的][0] + 若[若.index(' '):]
    return (身, 問, i, 若, 後)

def _兩半(若: str, 後: str) -> tuple:
    物 = _名詞(後 if re.match('(?:only )?\\d', 後) else re.sub('^.*?\\b(?:have|be)\\b ', '', 後)) or _名詞(若)
    真, 後的誰 = (_成真(後), re.split(" (?:will|would)\\b|'", 後)[0])
    if ' ' in 物:
        若 = re.sub(f'(?<=more |ewer |less ){物.split()[-1]}$', 物, 若)
    做 = _真的做了(若, 物, 後的誰)
    if not 真 or (not 物 and re.search('\\d+(?: more| fewer)?$', 若)) or re.search('\\btimes as\\b', 做):
        return ('', '', '', '')
    return (做, 真, 物, next((x for x in (後的誰, 若.split()[0]) if x[:1].isupper()), ''))

def _句(x: str) -> str:
    return f'{x[:1].upper()}{x[1:]}.'
_一樣多 = '(?:equal (?:amounts|numbers|shares)|the same (?:number|amount)|an equal (?:number|amount))(?: of [a-z ]+?)?'
_給了一樣 = (re.compile(f'^If (?P<甲>[A-Z][a-z]+|he|she) (?P<動>[a-z]+) (?P<n>\\S+) (?P<x>[a-z]+(?: [a-z]+)?) to (?P<乙>[A-Z][a-z]+), (?:they|both|both of them|the two of them) (?:would|will) (?:both |each )?(?:then )?have {_一樣多}$'), re.compile(f'^If (?P<甲>[A-Z][a-z]+|he|she) (?P<動>[a-z]+) (?P<乙>[A-Z][a-z]+) (?P<n>\\S+) (?P<x>[a-z]+(?: [a-z]+)?), (?:they|both|both of them|the two of them) (?:would|will) (?:both |each )?(?:then )?have {_一樣多}$'), re.compile(f'^(?P<甲>)(?P<動>[A-Z][a-z]+ing) (?P<n>\\S+) (?P<x>[a-z]+(?: [a-z]+)?) to (?P<乙>[A-Z][a-z]+) (?:would|will) (?:leave|give) (?:them|both|them both|both of them|each of them|the two of them)(?: with)? {_一樣多}$'))

def 給了就一樣多(題: str) -> str:
    import 題文正規
    import 詞形
    from 基本.查 import 動作類
    if not _像假如.search(題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    中 = [(i, k) for i, x in enumerate(身) for k in [式.match(x.rstrip('.')) for 式 in _給了一樣] if k]
    q = _問現有.match(問)
    if len(中) != 1 or not q or (not q['有']):
        return 題
    i, m = 中[0]
    原 = 詞形.動詞原形(m['動'].lower()) or ''
    有的 = {k[1]: k[2] for x in 身[:i] for k in re.finditer('\\b([A-Z][a-z]+) (?:has|had) \\S+ ([a-z]+(?: [a-z]+)?)\\.', x)}
    甲 = m['甲'] or next(iter(有的), '') if m['甲'] or (len(有的) == 1 and m['乙'] not in 有的) else ''
    物 = m['x'] if not re.match('(?:of|more)\\b', m['x']) else q['頭'].split()[-1]
    if not 甲 or (動作類(原) != '交出去' and 原 not in ('transfer', 'move', 'pass')) or 物 in ('many', 'much') or (q['誰'] not in (甲, m['乙'], 'he', 'she')):
        return 題
    助 = {'do': 'did', 'does': 'did'}.get(q['助'])
    身[i] = f"After {甲} gives {m['n']} {物} to {m['乙']}, they have the same number of {物}."
    return ' '.join([*身, f"{q['頭']} {助} {q['誰']}{q['有']} at first?"]) if 助 else 題

def 假如成真(題: str) -> str:
    import 題文正規
    if not _像假如.search(題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    身, 問 = _問的換過([re.sub('\\b(?:the same number of|just as many) ([a-z ]+?) as (?=[A-Z])', 'as many \\1 as ', x) for x in 身], 問)
    題 = ' '.join([*身, 問])
    if not (拆 := _假如那句(題)):
        return 題
    _, _, i, 若, 後 = 拆
    別 = 身[:i] + 身[i + 1:]
    if (m := _問做了.match(問)) and (re.search(f"\\bhave {m['做']} (?=\\S*\\d)", 後) or re.match('[^,]+? needs? ', 身[i])):
        後 = 後.replace(f"have {m['做']} ", 'have ')
        若 = re.sub('^(\\S+(?: [a-z]+)?) [a-z]+ (?=\\S+ more\\b)', '\\1 had ', 若)
        問 = f"{m['頭']} does {m['誰']} have?"
    if (m := re.search('\\bas many(?: [a-z]+)? as (?P<誰>[A-Z][a-z]+)\\b', 後)):
        有 = [h for x in 別 if (h := re.fullmatch(f"{m['誰']} (?:has|had) (?P<幾>\\d+ [a-z ]+?)\\.", x))]
        if len(有) != 1 or re.search('\\b(?:times|twice|half)\\s*$', 後[:m.start()]):
            return 題
        後 = 後[:m.start()] + 有[0]['幾'] + 後[m.end():]
        別 = [x for x in 別 if x != 有[0][0]]
    做, 真, _, 誰 = _兩半(若, 後)
    if not 做:
        return 題
    if _有說過(身[:i], [x for x in 身[i + 1:] if x in 別], 誰):
        return ' '.join([f'If {做}, {後}.' if j == i else x for j, x in enumerate(身)] + [問]) if 做 != 若 and ' as many as ' not in 身[i] else 題
    q = _問現有.match(問)
    if q and (別人 := {m[1] for x in 別 if re.search('\\d', x) and (m := re.match('([A-Z][a-z]+) (?:has|had) \\d+ [a-z ]+\\.$', x))}) and (len(別人) == 1) and (q['誰'] not in ' '.join(別)) and (q['誰'] not in 別人) and re.match(f"{re.escape(q['誰'])}\\b", 後):
        別 = [x for x in 別 if not x.startswith(f'{[*別人][0]} ha')]
    if not q or any((re.search('\\d', x) for x in 別)):
        return 題
    if 真.startswith('there are') and (處 := re.search(' (?:in|on|at) the [a-z]+', q['誰'])) and (not re.search(' (?:in|on|at) ', 真)):
        真 += 處[0]
    if q['助'] in ('are', 'is') and (主 := re.match('(.+?) ha(?:s|ve) ', 真)) and (處 := re.search(' (?:in|on|at) the [a-z]+$', 真)) and (處[0].strip() in q['誰']):
        主 = 若.rsplit(' ', 3)[0] if 主[1] in ('it', 'he', 'she') and re.match('the [a-z]+ ', 若) is None else re.match('the [a-z]+', 若)[0] if 主[1] in ('it', 'he', 'she') else 主[1]
        return ' '.join([*別, _句(做), f'Now {真[:-len(處[0])]}.', f"{q['頭']} did {主} have at first?"])
    助 = {'do': 'did', 'does': 'did', 'are': 'were', 'is': 'were'}[q['助']]
    return ' '.join([*別, _句(做), f'Now {真}.', f"{q['頭']} {助} {q['誰']}{q['有'] or ''} at first?"])

def 先算現在有幾個(題: str) -> tuple | None:
    if not _像假如.search(題) or not (拆 := _假如那句(題)):
        return None
    身, 問, i, 若, 後 = 拆
    別, 誰 = (身[:i] + 身[i + 1:], 若.split()[0])
    if (m := re.search('\\bas many(?: [a-z]+)? as (?P<誰>[A-Z][a-z]+)\\b', 後)) and re.search(f"(?:do|does) {m['誰']} have\\b", 問):
        if not (物 := _名詞(若)) or re.search('\\b(?:times|twice|half)\\s*$', 後[:m.start()]):
            return None
        return (' '.join([*別, _句(_真的做了(若, 物, 誰)), f'How many {物} does {誰} have now?']), ' '.join([*別, f"{m['誰']} has {現在幾個} {物}.", 問]))
    做, 真, 物, 誰 = _兩半(若, 後)
    if not 做 or not 物 or (not re.fullmatch('[A-Z][a-z]+', 誰)) or (真.split()[1:2] != ['has']) or _有說過(身[:i], 身[i + 1:], 誰):
        return None
    return (f'{_句(做)} Now {真}. How many {物} did {誰} have at first?', ' '.join([*身[:i], f'{誰} has {現在幾個} {物}.', *身[i + 1:], 問]))
