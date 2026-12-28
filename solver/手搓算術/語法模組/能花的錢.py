# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 題文正規
_錢 = '(?P<錢>\\$ ?\\d[\\d,]*(?:\\.\\d+)?|\\d[\\d,]*(?:\\.\\d+)? dollars)'

@lru_cache(1)
def _表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

@lru_cache(8)
def _式(格: str) -> tuple:
    表 = _表()
    修 = f"(?:(?:{'|'.join(表['修飾'])}) )*"
    換 = {'{主}': "(?P<誰>(?:An?|The|His|Her|My|[A-Z][a-z]+)(?: [A-Za-z']+){0,4}?)", '{錢}': _錢, '{修}': 修, '{字}': f"(?:{'|'.join(表['預算的字'])})", '{給}': '(?P<給> (?:for|on|to spend on) [a-z][^.,\\d$]*?)?', '{給二}': '(?: (?P<給>for [a-z][a-z ]*?))?', '{給三}': '(?P<給>(?:for|to spend on) [a-z][^.,\\d$]*?)'}
    出 = []
    for s in 表[格]:
        for k, v in 換.items():
            s = s.replace(k, v)
        出.append(re.compile(s + '(?P<尾> costing [^.]*)?\\.'))
    return tuple(出)

def _中(格: str, 句: str):
    return next((m for s in _式(格) if (m := s.fullmatch(句))), None)

def _主人(身: list, 問: str) -> str:
    m = re.search('\\b(?:can|could|does|do|did|will) (it|he|she|they|the [a-z]+|[A-Z][a-z]+)\\b|\\b(the [a-z]+|[A-Z][a-z]+) (?:can|could)\\b', 問)
    誰 = m[1] or m[2] if m else ''
    if 誰 not in ('it', 'he', 'she', 'they'):
        return 誰
    頭 = re.match('(?:(?:An?|The) ([a-z]+)|([A-Z][a-z]+)) (?:must|wants?|needs?|plans?|has|have|is|buys?|orders?)\\b', 身[0])
    return '' if not 頭 or 頭[2] in ('It', 'He', 'She', 'They', 'There', 'Each') else 頭[2] or f'the {頭[1]}'

def _大(字: str) -> str:
    return 字[:1].upper() + 字[1:]

def 照題(題: str) -> str:
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or not re.search(f"\\b(?:{'|'.join(_表()['預算的字'])})\\b|\\baside\\b|\\bavailable\\b|\\bspend \\$|\\bgiven \\$|\\bpay \\$|\\b(?:fee|charge)\\b|\\b(?:Delivery|Shipping) costs|\\ballocate|\\bspend(?: now)?\\?$|\\bThere (?:is|was) \\$|\\b(?:pays?|paid|charged|fined) an? \\$", 題):
        return 題
    有們 = [(i, m, 有主) for i, 句 in enumerate(身) for 格, 有主 in (('有這些錢', True), ('沒說是誰的', False)) if (m := _中(格, 句))]
    if len(有們) > 1 and (not all((有主 for _, _, 有主 in 有們))):
        return 題
    新 = list(身)
    for i, m, 有主 in 有們:
        誰 = m['誰'] if 有主 else _大(_主人(身, 問))
        if not 誰:
            return 題
        們 = bool(re.search('\\b(?:and|each)\\b', 誰))
        給 = m['給'] or ''
        給 = re.sub('^ (?:to spend on|on|for) ', ' for ', 給 if 給[:1] in ('', ' ') else f' {給}')
        新[i] = f"{誰} {('have' if 們 else 'has')} {m['錢']}{給}{m['尾'] or ''}."
    if (m := re.fullmatch(_表()['還能花多少'] + '\\?', 問)) and (not re.search(_表()['還有別的限制'], ' '.join(身))):
        問 = f"How much money {('do' if m['誰'] == 'they' else 'does')} {m['誰']} have left?"
    if re.search(_表()['問買得起幾個'], 問) and len(re.findall('\\$ ?\\d|\\d dollars', ' '.join(身))) > 2 and any((re.search(_表()['要買幾個'], 句) for 句 in 身)):
        return 題
    if re.search(_表()['問買得起幾個'], 問):
        for i, 句 in enumerate(新):
            if (m := _中('先付掉的', 句)):
                誰 = m.groupdict().get('誰') or _大(_主人(身, 問)) or ''
                if not 誰:
                    return 題
                新[i] = f"{誰} pays {m['錢']} for {m['物'].lower()}."
                問 = re.sub('\\b(?:order|purchase|afford|get)\\b', 'buy', 問, count=1)
    elif re.search('(?i)' + _表()['問剩多少錢'], 問):
        新 = [f"{m['誰']} pays {m['錢']} for the {m['物']}." if (m := _中('付了一筆什麼', 句)) else 句 for 句 in 新]
    elif re.search('(?i)' + _表()['還差多少才夠'], 問):
        新 = [f"{m['誰']} needs {m['錢']}." if (m := _中('要付的', 句)) else 句 for 句 in 新]
    if len(有們) == 1 and (m := next((m for s in _表()['超過預算'] if (m := re.fullmatch(s + '\\?', 問))), None)):
        (i, 有, 有主), 多 = (有們[0], (m['向'] or m.groupdict().get('向二')) in ('over', 'above', 'more', 'exceed', 'overspend'))
        主, 花們 = (有['誰'] if 有主 else _大(m['誰']), [(k, 花) for k, 句 in enumerate(新) if (花 := _中('花了', 句))])
        if len(花們) != 1 or len(新) != 2:
            return 題
        新[i], 新[花們[0][0]] = (f"{主} has {有['錢']}.", f"{主} {('needs' if 多 else 'spent')} {花們[0][1]['錢']}.")
        問 = f"How much {('more money does ' + 主 + ' need' if 多 else 'money does ' + 主 + ' have left')}?"
    return ' '.join([*新, 問]) if [*新, 問] != [*身, 題文正規.切句(題)[-1]] else 題
