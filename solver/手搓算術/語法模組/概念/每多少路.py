# -*- coding: utf-8 -*-
import re
import 載入
_幾 = '\\d[\\d,]*(?:\\.\\d+)?'

def _或(項: str) -> str:
    return '(?:' + '|'.join(sorted(載入.表('概念/每多少路.json')[項], key=len, reverse=True)) + ')'

def _量(w: str, 種: str) -> bool:
    import 單位換算
    u = 單位換算.單位(w)
    return bool(u) and u.dim[:2] in 種.split()

def _用掉(w: str) -> bool:
    import 詞形
    from 基本.查 import 動作類
    from .配多少 import _要
    原 = 詞形.動詞原形(w.lower()) or w.lower()
    return 動作類(原) == '用掉' or _要(原)

def _配路(s: str):
    們 = [m for m in re.finditer(f'\\b{_幾} (?P<單>[A-Za-z]+)(?: of (?P<物>[a-z]+))?\\b', s) if _量(m['單'], '容量 重量')]
    路 = any((_量(w, '長度') for w in re.findall(f'(?:{_幾}|\\bper|\\bevery|\\beach)[ -]([A-Za-z]+)', s)))
    return (們[0]['單'], 們[0]['物'] or '') if len(們) == 1 and 路 else None

def _路(寫: str) -> str:
    import 單位換算
    數, 單 = re.split('[ -]', 寫, maxsplit=1)
    return f"{數} {單位換算.單位(單).english[數 != '1']}"

def _描述(s: str) -> str:
    每, 路 = (_或('每'), f'(?P<路>{_幾}[ -][A-Za-z]+)')
    if (m := re.fullmatch(f'(?i){每} {路}(?: (?:he|she|it|they|[a-z]+) [a-z]+)?, (?P<誰>.+?) (?P<動>[a-z]+) (?P<多>{_幾} .+)\\.', s)) and _量(re.split('[ -]', m['路'])[-1], '長度') and _用掉(m['動']):
        return f"{m['誰'][0].upper()}{m['誰'][1:]} {m['動']} {m['多']} per {_路(m['路'])}."
    if (m := re.fullmatch(f"(?P<誰>.+?)(?:'s)? (?:has an? (?:average )?)?{_或('用量')} (?:is|of) (?P<多>{_幾} [A-Za-z]+) {每} {路}\\.", s)) and _量(re.split('[ -]', m['路'])[-1], '長度'):
        物 = 'gas' if re.search('\\bgas\\b', s) else 'fuel'
        return f"{m['誰']} {載入.表('概念/每多少路.json')['用量動詞']} {m['多']} of {物} per {_路(m['路'])}."
    if (m := re.fullmatch(f'(?P<前>.+? {_幾} [A-Za-z]+(?: of [a-z]+)?) {每} {路}\\.', s)) and _量(re.split('[ -]', m['路'])[-1], '長度'):
        return f"{m['前']} per {_路(m['路'])}."
    return s

def _走這麼多(s: str) -> str:
    from 基本.查 import 動作類
    if (m := re.search(f"\\b{_或('走了這麼多')} (?:(?:an?|the|his|her|its) )?(?P<數>{_幾})[ -](?P<單>[A-Za-z]+)(?:[ -](?:long )?{_或('一趟')})?(?=\\?$)", s)):
        if _量(m['單'], '長度'):
            return f"{s[:m.start()]}for {m['數']} {m['單']}{s[m.end():]}"
    if (m := re.search(f'\\bto (?P<動>[a-z]+) (?P<數>{_幾}) (?P<單>[A-Za-z]+)(?=\\?$)', s)) and _量(m['單'], '長度') and (動作類(m['動']) == '移動' or m['動'] == 'cover'):
        return f"{s[:m.start()]}for {m['數']} {m['單']}{s[m.end():]}"
    return s

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if not re.match('(?i)how (?:much|many|far)\\b', 問):
        return 題
    if re.search(f"(?i)\\b{_或('電')}\\b", 題):
        電 = lambda x: re.sub(f"(?i)\\b{_或('電')}\\b(?: of (?:electricity|power|energy))?", 'units', x)
        if any((re.search(f"{_幾} units (?:{_或('每')}) {_幾}[ -][A-Za-z]+", 電(s)) for s in 身)):
            身, 問 = ([*map(電, 身)], _走這麼多(電(問)))
            return ' '.join([*(re.sub(f"\\bunits {_或('每')} (?=\\d)", 'units per ', s) for s in 身), 問])
    換 = [_描述(s) if _配路(s) else s for s in 身]
    配 = next((x for s in 換 if (x := _配路(s))), None)
    if not 配:
        return 題
    單, 物 = 配
    新問 = _走這麼多(問)
    if 物 and (m := re.match(f'(?i)how much {物} ', 新問)):
        新問 = f'How many {單} of {物} {新問[m.end():]}'
    if (m := re.match('(?i)(?P<頭>how many [a-z]+(?: of [a-z]+)?) (?P<助>does|will|did|would) (?P<誰>.+?) (?P<動>[a-z]+)(?P<尾>(?: for .+| in all| altogether| in total)?\\?)$', 新問)) and _用掉(m['動']) and _量(m['頭'].split()[2], '容量 重量'):
        新問 = f"{m['頭']} does {m['誰']} use{m['尾']}" if m['助'] != 'did' else 新問
    句 = next((s for s in 換 if _配路(s)))
    if (m := re.match('(?i)how (?:many|much) .+? (?:does|will|did|would) (?:it|he|she|they|the [a-z]+|[A-Z][a-z]+) (?P<動>[a-z]+)\\b(?P<尾>[^?]*)\\?$', 新問)) and _用掉(m['動']) and (not re.search(f"\\b{_或('每')}\\b", m['尾'])) and (not re.search('\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|half|same|twice|double)\\b', ' '.join([*(s for s in 換 if s is not 句), 新問]))):
        from 事實種類 import 分不清
        raise 分不清('每走多遠用多少說了，這一次走多遠沒說')
    return ' '.join([*換, 新問])

def 先算(題: str, 問一題) -> str:
    import 接基本行
    import 換成問的單位
    import 題文正規
    if 接基本行.中文題(題):
        return ''
    *身, 問 = 題文正規.切句(換成問的單位.寫全(題)) or ['']
    if not 身 or not re.search('(?i)\\bcosts?\\b', 問) or (not re.match('(?i)how (?:much|many dollars)\\b', 問)):
        return ''
    價 = [(i, m) for i, s in enumerate(身) if (m := re.search('(?P<錢>\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? (?:dollars?|cents?)) (?:per|a|an|for each|for every) (?P<單>[a-z]+)\\b', s)) and _量(m['單'], '容量 重量')]
    if len(價) != 1:
        return ''
    餘 = [s for i, s in enumerate(身) if i != 價[0][0]]
    配 = next((x for s in 餘 if (x := _配路(s))), None)
    if not 配 or not _量(配[0], '容量 重量') or len([s for s in 餘 if _配路(s)]) != 1:
        return ''
    誰 = re.match("((?:An?|The|His|Her) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+(?:'s [a-z]+)?) ", next((s for s in 餘 if _配路(s))))
    路 = re.search(f'\\b(?:for|on|to [a-z]+|does) (?:(?:an?|the) )?(?P<數>{_幾})[ -](?P<單>[A-Za-z]+)', 問)
    if not 誰 or (路 and (not _量(路['單'], '長度'))) or (not 路 and re.search('\\d', 問)):
        return ''
    import 單位換算
    單們 = 單位換算.單位(價[0][1]['單']).english[1]
    走 = f" for {_路(路['數'] + ' ' + 路['單'])}" if 路 else ''
    果 = 問一題(' '.join([*餘, f"How many {單們} does {re.sub('^An? ', 'the ', 誰[1])} use{走}?"]))
    return f"Each {單位換算.單位(單們).english[0]} costs {價[0][1]['錢']}. How much do {果['答']} {單們} cost?" if 果['判'] == '答' else ''
