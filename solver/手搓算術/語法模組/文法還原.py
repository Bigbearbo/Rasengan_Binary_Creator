# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
import 問句讀法
import 答案規格
import 題文正規
_表 = json.loads((Path(__file__).resolve().parent / '文法還原.json').read_text(encoding='utf-8'))
_或 = lambda k: '(?:' + '|'.join(sorted(_表[k], key=len, reverse=True)) + ')'
_人 = '[A-Z][a-z]+'
_代 = '(?:he|she|they|it)'
_誰 = f'(?:{_人}|(?i:the|a|an|his|her|their) [a-z]+(?: [a-z]+)?|(?i:{_代}))'
_物 = '(?:[a-z-]+ ){0,2}?[a-z-]+'

def _形(w: str) -> set:
    from 文法核心 import 動形
    return 動形(w.lower()) if w else set()

def _原(w: str) -> str:
    from 文法核心 import 動詞原形
    return 動詞原形(w.lower()) or w.lower()

def _變(原: str, 要: str) -> str:
    import 詞形
    表 = 詞形.動詞變化(原) or {}
    if 要 == '三':
        return 表.get('三') or 詞形._取預設庫().第三稱(原)
    return 表.get(要) or 表.get('過') or 原 + ('d' if 原.endswith('e') else 'ed')

def _複(主: str) -> bool:
    import 詞形
    尾 = 主.split()[-1]
    return 主.lower() in ('they', 'we', 'you', 'i') or ' and ' in 主 or ((主[:1].islower() or ' ' in 主) and (詞形.幹(尾.lower()) or 尾) != 尾.lower())

def _大(s: str) -> str:
    return s[:1].upper() + s[1:]
大寫開頭 = _大

def _小(主: str) -> str:
    return 主 if re.fullmatch(_人, 主) and 主.lower() not in ('he', 'she', 'they', 'it') else 主[:1].lower() + 主[1:]

def _定(主: str) -> str:
    return re.sub('^(?:An?|an?) ', 'The ', 主)

def _性(人: str):
    import 每句出事實
    return 每句出事實._人性別(人)

def _句主(句: str) -> str | None:
    m = re.match(f'^((?:The|A|An|His|Her|Their) [a-z]+|{_人}) ([a-z]+)\\b', 句)
    if not m or not (_形(m[2]) or m[2] in ('has', 'had', 'have', 'is', 'was', 'will', 'did', 'does', 'also', 'just', 'already', 'then')):
        return None
    if m[1] in ('There', 'Then', 'Each', 'Every', 'Both', 'Neither', 'Some', 'How', 'What', 'If', 'When', 'After', 'Before', 'Yesterday', 'Today', 'Now', 'Because', 'Although', 'Despite', 'Not', 'Never', 'Under', 'Having'):
        return None
    return m[1]

def _前句指誰(代: str, 句: str) -> str | None:
    import 句子成分
    人們 = [w for w in dict.fromkeys(re.findall(_人, 句)) if 句子成分.是人名(w)]
    主 = _句主(句)
    if 代.lower() in ('he', 'she'):
        要 = 'm' if 代.lower() == 'he' else 'f'
        準 = [p for p in 人們 if _性(p) == 要]
        候 = 準 or [p for p in 人們 if not _性(p)] or ([主] if 主 and (not 人們) else [])
        return 候[0] if len(候) == 1 else None
    if 代.lower() == 'it':
        return 主 if 主 and (not re.fullmatch(_人, 主)) and (len(re.findall('\\b(?:the|The|a|A|an|An) [a-z]+', 句)) == 1) else None
    return 主 if 主 and _複(主) else None

def _合(代: str, 主: str | None, 前: list[str]) -> str | None:
    代 = 代.lower()
    if not 主:
        return None
    if 主.lower() in ('he', 'she', 'they', 'it'):
        return 主 if {'his': 'he', 'her': 'she', 'their': 'they', 'its': 'it'}.get(代, 代) == 主.lower() else None
    if 代 in ('they', 'their'):
        return 主 if _複(主) else None
    if 代 in ('it', 'its'):
        return None if re.fullmatch(_人, 主) else 主
    性 = _性(主) if re.fullmatch(_人, 主) else None
    要 = 'm' if 代 in ('he', 'his') else 'f'
    return 主 if 性 in (要, None) else None
_整體 = re.compile(f"(?<![\\d./$])(?P<n>\\d+) of (?P<主>the|his|her|its|their|{_人}'s) (?P<m>\\d+) (?P<x>(?:[a-z-]+ )??[a-z-]+s|[a-z]*fish|people|children|sheep|deer)(?P<關>(?: (?:that|which))? (?P<誰>he|she|it|they|{_人}) (?:(?P<助>had|has|have) )?(?P<動>[a-z]+))?\\b")
_剩K = re.compile(f'^(?P<s>{_人}) (?P<v>[a-z]+(?: away)?) so many of (?:his|her) (?P<m>\\d+) (?P<x>[a-z]+s) that only (?P<k>\\d+) (?:were|was|are|is) left\\.$')

def _做整體(句們: list[str]) -> list | None:
    身 = ' '.join(句們[:-1])
    for i, s in enumerate(句們[:-1]):
        if (m := _剩K.match(s)):
            return [(i, [f"{m['s']} had {m['m']} {m['x']}.", f"{m['s']} has {m['k']} {m['x']} left."], '整體')]
        ms = [] if s.startswith('Both ') else list(_整體.finditer(s))
        if len(ms) != 1:
            continue
        m = ms[0]
        if len(re.findall(f"(?<![\\d.$]){m['m']}(?![\\d.]*\\d)", 身)) != 1 or int(m['n']) > int(m['m']) or m['x'].split()[-1] in _表['不當物']:
            continue
        頭 = re.sub(f'^(?:When|While|After|By the time|Before|As|Because|Since|Although|Today|Yesterday|Then|Later)\\b[^,\\d]*?(?:, |(?= \\d))', '', s) if not _句主(s) else s
        主 = _句主(_大(頭.strip())) if 頭 else None
        if m['主'].endswith("'s") and m['主'][:-2] != 主:
            return None
        關 = m['關'] or ''
        有者 = None
        if 關:
            if not m['動'] or (m['動'] not in _表['有'] and (not ('分' in _形(m['動']) and m['助']))):
                關 = ''
            else:
                有者 = _合(m['誰'], 主, 句們[:i]) if m['誰'].lower() in ('he', 'she', 'it', 'they') else m['誰']
                if not 有者 or (主 and 有者 != 主):
                    return None
        if not 關 and re.match(f' (?:that|which|who|whom|his|her|their|the|{_人})\\b', s[m.start('關') if m['關'] else m.end():]):
            return None
        if not 關 and m['主'] != 'the':
            有者 = m['主'][:-2] if m['主'].endswith("'s") else _合(m['主'], 主, 句們[:i])
            if not 有者 and re.match('(?:Because|With|After|When)\\b', s):
                return None
            if not 有者:
                return None
        尾 = s[m.end():] if 關 else s[m.start('關') if m['關'] else m.end():]
        本 = s[:m.start()] + f"{m['n']} {m['x']}" + 尾
        頭句 = f"{_大(有者)} had {m['m']} {m['x']}." if 有者 else f"There were {m['m']} {m['x']}."
        本 = re.sub('\\bis going to\\b', 'will', 本)
        if 有者 and 主 and re.match('(?:When|While|By the time|As)\\b', s):
            本 = _大(頭.strip()).replace(m[0], f"{m['n']} {m['x']}")
        elif not 有者 and re.match('(?:When|While|By the time|As)\\b[^,\\d]*, ', s):
            本 = _大(re.sub('^[^,]*, ', '', 本))
        return [(i, [頭句, 本], '整體')]
    return None
_帶後 = re.compile(f"^(?P<前>(?:[A-Z][a-z]+, )?)(?P<主>(?:An?|The) (?:[a-z]+ )?[a-z]+) {_或('帶著')} (?P<量>\\d+ {_物}) (?P<動>[a-z]+)\\b(?P<尾>.*)$")
_帶前 = re.compile(f"^{_或('帶著').replace('(?:', '(?i:', 1)} (?P<量>\\d+ {_物}), (?P<主>{_人}|(?:the|he|she) ?[a-z]*) (?P<尾>[a-z]+ .+)$")
_誰的 = re.compile(f'^(?P<主>{_人}), whose (?P<親>[a-z]+) (?P<一>[^,]*\\d[^,]*), (?P<二>.+)$')
_伴 = re.compile(f'^With (?P<n>\\d+) of (?P<代>his|her|its|their) (?P<m>\\d+) (?P<x>[a-z]+s) (?P<分>[a-z]+), (?P<主句>.+)$')

def _做帶著(句們: list[str]) -> list | None:
    for i, s in enumerate(句們):
        if (m := _伴.match(s)):
            if '分' not in _形(m['分']) and m['分'] not in ('lit', 'empty', 'gone', 'missing', 'broken'):
                continue
            主 = re.search(f'\\b(?:does|do|did|of|on) ({_人}|the [a-z]+)\\b', m['主句']) if i == len(句們) - 1 else re.match(f'({_人}|the [a-z]+)\\b', m['主句'])
            if not 主:
                continue
            誰 = _大(主[1])
            return [(i, [f"{誰} had {m['m']} {m['x']}.", f"{m['n']} {m['x']} were {m['分']}."] + ([_大(m['主句'])] if i == len(句們) - 1 or re.search('\\d', m['主句']) else []), '帶著')]
        if i == len(句們) - 1:
            break
        if (m := _帶後.match(s)):
            if not {'三', '過', '原'} & _形(m['動']) and m['動'] not in ('is', 'was', 'are', 'were', 'has', 'had'):
                continue
            頭 = m['主'].split()[-1]
            if len(re.findall(f'\\b{頭}\\b', ' '.join(句們[:-1]))) > 1 and re.search(f'\\b(?:an?|another|the other) (?:[a-z]+ )?{頭}\\b', ' '.join(句們[:-1])[len(m['主']):]):
                return None
            後 = m['動'] + m['尾']
            段 = re.split(',? and (?=.*\\d)', 後, maxsplit=1)
            出 = [f"{m['主']} has {m['量']}."]
            if len(段) == 2 and (not re.search('\\d', 段[0])):
                後段 = 段[1]
                首 = 後段.split()[0]
                出.append(_大(後段) if not {'三', '過'} & _形(首) or 首.isdigit() else f"{_定(m['主'])} {後段}")
            else:
                出.append(f"{_定(m['主'])} {後}")
            return [(i, 出, '帶著')]
        if (m := _帶前.match(s)) and m['主'].split()[0] in ('the', 'he', 'she') or (m and re.fullmatch(_人, m['主'])):
            return [(i, [f"{_大(m['主'])} had {m['量']}.", f"{_大(m['主'])} {m['尾']}"], '帶著')]
        if (m := _誰的.match(s)):
            return [(i, [f"{m['主']} {_去本來(m['二'])}", f"{m['主']}'s {m['親']} {m['一']}."] if re.match(f"(?:{_或('本來有')} )?{_或('有')} ", m['二']) else [f"{m['主']}'s {m['親']} {m['一']}.", f"{m['主']} {m['二']}"], '帶著')]
    return None

def _去本來(s: str) -> str:
    return re.sub(f"\\b{_或('本來有')} (?={_或('有')}\\b)", '', s)
_同 = re.compile(f'^(?P<甲>{_人}|(?:The|His|Her) [a-z]+) (?P<述>[a-z]+ [^,]*?),? and so (?P<助>does|did|do|has|had|is|was) (?P<乙>{_人}|(?:his|her|the|their) [a-z]+)\\.$')
_同獨 = re.compile('^So (?P<助>does|did|do) (?P<乙>[A-Z][a-z]+|(?:his|her|the|their) [a-z]+)\\.$')
_獨後 = re.compile(f'^(?P<乙>{_人}|(?:His|Her|The|Their) [a-z]+) (?P<助>does|did|do) (?:too|also|as well|likewise|the same(?: thing)?)\\.$')
_乙 = f'(?P<乙>{_人}|(?:his|her|the|their) [a-z]+)'
_同尾 = [re.compile(f'^(?P<甲>{_人}|(?:The|His|Her) [a-z]+) (?P<述>[a-z]+ [^,]*?){尾}\\.$') for 尾 in (f',? and {_乙} (?P<助>does|did|do|has|had) too', f',? as (?P<助>does|did|do) {_乙}', f',? just like {_乙}(?: (?P<助>does|did|do))?')]

def _做同做(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
        if (m := _獨後.match(s)):
            s = f"So {m['助']} {_小(m['乙'])}."
        if (m := next((x for 式 in _同尾 if (x := 式.match(s))), None)):
            助 = m['助'] or ('did' if '過' in _形(m['述'].split()[0]) else 'does')
            s = f"{m['甲']} {m['述']}, and so {助} {m['乙']}."
        if (m := _同.match(s)):
            甲, 述, 乙 = (m['甲'], m['述'], m['乙'])
        elif (m := _同獨.match(s)) and i and (k := re.match(f'^({_人}|(?:The|His|Her) [a-z]+) ([a-z]+ [^,.]*)\\.$', 句們[i - 1])):
            甲, 述, 乙 = (k[1], k[2], m['乙'])
        else:
            continue
        動, _, 餘 = 述.partition(' ')
        if re.search('\\b(?:his|her)\\b', 餘):
            新代 = {'m': 'his', 'f': 'her'}.get(_性(乙) if re.fullmatch(_人, 乙) else None)
            if not 新代:
                return None
            餘 = re.sub('\\b(?:his|her)\\b', 新代, 餘)
        形 = _形(動)
        if not (形 & ({'三'} if m['助'] == 'does' else {'過'} if m['助'] == 'did' else {'原', '三', '過'}) or 動 in ('has', 'had')):
            return None
        乙句 = f"{_大(乙)} {(_變(_原(動), '三') if m['助'] in ('do', 'does') and (not _複(乙)) else 動)} {餘}."
        return [(i, ([f'{甲} {述}.'] if _同.match(s) else []) + [乙句], '同做')]
    return None
_不只 = re.compile(f'^Not only (?P<助>did|does|do) (?P<主>{_人}|(?:he|she|they)|the [a-z]+) (?P<動>[a-z]+) (?P<餘>[^,]+), but (?:(?P<主二>{_人}|he|she|they|the [a-z]+) )?(?:also )?(?P<二>[a-z]+ .+)$')
_地 = re.compile(f"^(?P<地>{_或('地點介詞').replace('(?:', '(?i:', 1)} (?:the|a|an|his|her|their) (?:[a-z]+ )?[a-z]+),? (?P<動>[a-z]+) (?P<量>\\d+ {_物})\\.$")

def 待在那裡(原: str, 介: str) -> bool:
    return 原 in _表['在著動詞'] and 介 in _表['地點介詞']

def 早就有的字() -> tuple:
    return (frozenset(_表['本來有']), frozenset(_表['之前尾']))

def 地點的小字() -> frozenset:
    return frozenset(_表['地點介詞'])

def 佔著哪裡(原: str) -> str:
    return _表['佔著動詞'].get(原, '')

def _做倒裝(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
        if (m := _不只.match(s)):
            if '原' not in _形(m['動']):
                continue
            動 = _變(m['動'], '過') if m['助'] == 'did' else _變(m['動'], '三') if m['助'] == 'does' else m['動']
            return [(i, [f"{_大(m['主'])} {動} {m['餘']}.", f"{_大(m['主二'] or m['主'])} {m['二']}"], '倒裝')]
        if (m := _地.match(s)):
            if _原(m['動']) in _表['在著動詞'] or m['動'] in ('lay', 'lie', 'sat', 'stood', 'hung', 'are', 'were'):
                地 = m['地'][0].lower() + m['地'][1:]
                return [(i, [f"There {('were' if '過' in _形(m['動']) or m['動'] in ('lay', 'were') else 'are')} {m['量']} {地}."], '倒裝')]
    return None
_件 = f'(?P<動>[a-z]+(?: away)?) (?P<n>\\d+)(?P<更> more)?(?P<x> {_物})?'
_果 = f"(?P<乙>{_人}|he|she|they|the [a-z]+) (?P<將>will|would|'ll) have (?:(?P<完>[a-z]+) )?(?P<m>\\d+) (?P<y>[a-z]+s|fish|money|dollars)(?: (?:left|in total|in all|altogether))?"
_條 = [re.compile(x) for x in (f'^If (?P<甲>{_人}|the [a-z]+) {_件}, {_果}\\.$', f'^(?P<乙>{_人}|The [a-z]+) (?P<將>will|would) have (?:(?P<完>[a-z]+) )?(?P<m>\\d+) (?P<y>[a-z]+s|fish|dollars)(?: left)? if (?P<甲>{_人}|he|she|they) {_件}\\.$', f'^Were (?P<甲>{_人}|the [a-z]+) to {_件}, {_果}\\.$', f'^Had (?P<甲>{_人}|the [a-z]+) {_件}, {_果}\\.$')]

def _做條件(句們: list[str]) -> list | None:
    if len(句們) != 2:
        return None
    s, 問 = 句們
    m = next((x for 式 in _條 if (x := 式.match(s))), None)
    if not m or not m['n']:
        return None
    甲, 乙 = (m['甲'], m['乙'])
    主 = 乙 if 甲.lower() in ('he', 'she', 'they') else 甲
    if 甲 != 乙 and (not (乙.lower() in ('he', 'she', 'they') and _合(乙, 甲, []))) and (not (甲.lower() in ('he', 'she', 'they') and _合(甲, 乙, []))):
        return None
    動頭, _, 動尾 = m['動'].partition(' ')
    原 = (_原(動頭) + (' ' + 動尾 if 動尾 else '')).strip()
    物 = m['y']
    if m['x'] and m['x'].strip().split()[0] != 物 and (m['x'].strip() != 物) and (not m['x'].strip().startswith(物 + ' ')):
        return None
    if m['完']:
        if _原(m['完']) != 原 or not m['更']:
            return None
        事 = f"{_大(主)} gets {m['n']} more {物}."
    elif 原 == 'have' and m['更']:
        事 = f"{_大(主)} gets {m['n']} more {物}."
    elif 原 in _表['得到']:
        事 = f"{_大(主)} gets {m['n']} more {物}."
    elif 原 in _表['失去']:
        事 = f"{_大(主)} loses {m['n']} {物}."
    else:
        return None
    q = re.match(f"^How many {物} (?P<助>does|did|do) (?P<誰>{_人}|he|she|they|the [a-z]+) (?P<動>[a-z]+)(?: {_或('條件問今')})?\\?$", 問) or (re.match(f"^How much money (?P<助>does|did|do) (?P<誰>{_人}|he|she|they|the [a-z]+) (?P<動>[a-z]+)(?: {_或('條件問今')})?\\?$", 問) if 物 == 'dollars' else None)
    if not q or q['誰'].lower() not in (主.lower(), 'he', 'she', 'they'):
        return None
    if q['助'] != 'did' or _原(q['動']) != 原 if m['完'] else q['助'] == 'did' or q['動'] not in ('have', 'own'):
        return None
    return [(0, [事, f"{_大(主)} has {m['m']} {物} now."], '條件'), (1, [f'How many {物} did {_小(主)} have at first?'], '條件')]
_前頭 = re.compile(f"^{_或('之前頭')}, (?P<主>{_誰}) had (?P<量>\\d+ [^,.?]+)\\.$")
_前尾 = re.compile(f"^(?P<主>{_誰}) (?:{_或('本來有')} )?had (?:had )?(?P<量>\\d+ [^,.?]+?) {_或('之前尾')}\\.$")
_原有 = re.compile(f'^(?P<主>{_人}|He|She|The [a-z]+) had (?P<量>\\d+ (?:[a-z-]+ )?[a-z]+(?: of [a-z]+)?)\\.$')
_前副 = re.compile(f"^(?P<主>{_誰}) (?:{_或('本來有')} had|had {_或('本來有')}|had had) (?P<量>\\d+ [^,.?]+)\\.$")

def _有編號(句: str) -> bool:
    import 句子成分
    return any((not 句子成分.是人名(w) for w in re.findall('(?<!^)\\b([A-Z][a-z]+) \\d+\\b', 句)))

def _做先後(句們: list[str]) -> list | None:
    import 詞形
    問今 = bool(re.search('\\b(?:does|do) [^?]*\\bhave (?:now|left)\\?$|^How many [a-z ]+ are left\\?$', 句們[-1]))
    for i, s in enumerate(句們[1:-1], 1):
        m = _前頭.match(s) or _前尾.match(s) or _前副.match(s) or (_原有.match(s) if 問今 and i == len(句們) - 2 else None)
        if not m or any((re.search('\\d', x) for x in 句們[:i - 1])):
            continue
        前 = 句們[i - 1]
        if re.search(_表['互相'], 前) or _有編號(前):
            continue
        if not re.search('\\d', 前) or re.search(f"\\b{_或('有')} \\d", 前):
            continue
        主 = m['主']
        if 主.lower() in ('he', 'she', 'they', 'it'):
            主 = _前句指誰(主, re.sub('^(?:Yesterday|Today|Then|This morning|Last week),? ', '', 前))
            if not 主:
                continue
        事 = re.sub('\\b(?:has|have|had) (?:just |recently |already )?([a-z]+)\\b', lambda x: _變(_原(x[1]), '過') if '分' in _形(x[1]) else x[0], 前)
        if 事.startswith(主 + ' '):
            事 = _定(主) + 事[len(主):]
        return [(i - 1, [f"{_大(主)} had {m['量']}.", 事], '先後'), (i, [], '先後')]
    return None
_現有 = re.compile(f'^(?P<主>{_人}) (?:now has|has now|currently has) (?P<m>\\d+) (?P<x>[a-z]+s)\\.$|^(?:Now|Today),? (?P<主二>{_人}) has (?P<m二>\\d+) (?P<x二>[a-z]+s)\\.$')

def _做其中(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-2]):
        m = _現有.match(s)
        if not m:
            continue
        主, 物 = (m['主'] or m['主二'], m['x'] or m['x二'])
        k = re.match(f'^({_人}|He|She) ([a-z]+) (\\d+) of (?:them|those|these)\\b([^,.?\\d]*)\\.$', 句們[i + 1])
        if not k or (k[1] != 主 and (not _合(k[1], 主, []))) or _原(k[2]) not in _表['得到']:
            continue
        問 = re.sub('\\b(?:yesterday|before(?: today| that| this)?)\\?$', 'at first?', 句們[-1])
        return [(i, [f'{主} {k[2]} {k[3]} {物}.'], '先後'), (i + 1, [s], '先後'), (len(句們) - 1, [問], '先後')]
    return None
_間 = re.compile(f"(?i)^(?:{'|'.join(_表['間接問頭'])}) (?P<問>how .+?)[.?]$")
_問主 = f"(?:(?:{_人}(?:'s [a-z]+)?|{_誰})(?: and (?:{_人}|{_誰}))?|(?:each|every|this|that|these|those|its|one)(?: [a-z]+){{1,2}}|we|you|I|there|[a-z]+'s [a-z]+)"
_間式 = re.compile(f"^how (?P<多>[a-z]+)(?P<物>(?: (?!(?:he|she|it|they|the|a|an|his|her|their|its|each|every|this|that|there)\\b)[a-z-]+){{0,4}}?) (?P<主>{_問主}) (?P<副>(?:still|now|also|then) )?(?P<動>[a-z]+)(?P<尾>(?: [A-Za-z0-9$.,'-]+)*)$")
_先放 = ('is', 'are', 'was', 'were', 'will', 'can', 'could', 'would', 'should', 'must')

def _直問(問: str) -> str:
    if re.match('^how [a-z]+(?: [a-z-]+){0,4}? (?:does|did|do)\\b', 問) or (re.match(f"^how (?:many|much)(?: [a-z-]+){{0,3}}? (?:{'|'.join(_先放)}|remain|remains)\\b", 問) and (not re.match(f"^how [a-z]+(?: [a-z-]+){{0,3}}? {_問主} (?:{'|'.join(_先放)})\\b", 問))):
        return _大(問) + '?'
    if re.match(f"^how many of (?:the|his|her|their|these|those) [a-z]+(?: [a-z]+)? (?:{'|'.join(_先放)}|do|does|did)\\b", 問):
        return _大(問) + '?'
    if not (k := _間式.match(問)):
        return ''
    k, 字們 = (k.groupdict(), f"{k['主']} {k['副'] or ''}{k['動']}{k['尾']}".split())
    if k['主'].split()[0][:1].islower() and ' and ' not in k['主']:
        for i in range(2, len(k['主'].split()) + 1):
            if 字們[i] in _先放 or _形(字們[i]) & ({'原', '過'} if _複(' '.join(字們[:i])) else {'三', '過'}):
                k.update(主=' '.join(字們[:i]), 副='', 動=字們[i], 尾=''.join((f' {w}' for w in 字們[i + 1:])))
                break
    動, 副, 形 = (k['動'], (k['副'] or '').strip(), _形(k['動']))
    頭, 主, 尾 = (f"How {k['多']}{k['物']}", k['主'], k['尾'])
    中 = f' {副}' if 副 and 副 != 'now' else ''
    尾 += ' now' if 副 == 'now' else ''
    if 動 in _先放:
        return f'{頭} {動} {主}{中}{尾}?'
    次 = 尾.split()[0] if 尾 else ''
    if 動 in ('has', 'have', 'had') and 次 and (次 not in ('left', 'remaining')) and ('分' in _形(次)):
        return f'{頭} {動} {主}{中}{尾}?'
    if 動 in ('has', 'have') or (形 & {'三', '原'} and '過' not in 形):
        return f"{頭} {('do' if _複(主) or 動 == 'have' else 'does')} {主}{中} {_原(動)}{尾}?"
    if '過' in 形 or 動 == 'had':
        return f'{頭} did {主}{中} {_原(動)}{尾}?'
    return ''
_數目的 = re.compile(f"(?i)^(?:what (?:is|was|will be)|give|count|{'|'.join(_表['間接問頭'])}) the (?:total |combined |overall )?number of (?P<餘>[a-z].*?)[.?]$")

def _數目問(餘: str) -> str:
    if (m := re.match('^(?P<物>[a-z][a-z -]*?(?: \\d+)?(?: to \\d+(?: inclusive)?)?),? (?:that|who|which) (?P<後>.+)$', 餘)):
        主 = re.match(f'^{_問主} [a-z]+', m['後']) and (not re.match(f"^(?:{'|'.join(_先放)}|has|have|had|do|does|did|not)\\b", m['後']))
        return _直問(f"how many {m['物']} {m['後']}") if 主 else f"How many {m['物']} {m['後']}?"
    if (m := re.match('^(?P<物>[a-z][a-z -]*?) there (?P<是>are|were)(?P<後> .+)?$', 餘)):
        return f"How many {m['物']} {m['是']} there{m['後'] or ''}?"
    if (直 := _直問(f'how many {餘}')):
        return 直
    if (m := re.match('^(?P<樣>[a-z]+) ones$', 餘)):
        return f"How many are {m['樣']}?"
    if (m := re.match('^(?P<物>[a-z][a-z -]*?) (?:in all|in total|altogether)$', 餘)):
        return f"How many {m['物']} are there in all?"
    if (m := re.match('^(?P<物>[a-z][a-z -]*?) (?P<樣>left|remaining|needed|required)(?P<後> .+)?$', 餘)):
        return f"How many {m['物']} are {m['樣'].replace('remaining', 'left')}{m['後'] or ''}?"
    return ''

def _做間接問(句們: list[str]) -> list | None:
    m = _間.match(句們[-1])
    新 = _直問(m['問'][:1].lower() + m['問'][1:]) if m else _數目問(m['餘']) if (m := _數目的.match(句們[-1])) else ''
    return [(len(句們) - 1, [新], '間接問')] if 新 else None
_幾個的 = re.compile(f"(?i)^(?:(?:what (?:is|was)|give|{'|'.join(_表['間接問頭'])}) )?the (?:total )?number of (?P<名>[a-z][a-z -]*?)(?P<今> now)?[.?]$")

def _做過的(w: str) -> str:
    w = w.lower()
    return _原(w) if '分' in _形(w) or (w.endswith('ed') and _原(w) != w) else ''
_外層 = '\\b(?:(?:was|were) able to|managed to|had to) ([a-z]+)\\b'

def 做成了(題: str) -> str:
    import 詞形
    *身, 問 = 題文正規.切句(題.strip()) or ['']

    def 換(m):
        過 = (詞形.動詞變化(m[1]) or {}).get('過') if 詞形.動詞原形(m[1]) == m[1] else ''
        return 過 or m[0]
    新 = [s if re.search("(?i)\\b(?:if|unless|not|never|almost|nearly)\\b|n't\\b|\\?$", s) else re.sub(_外層, 換, s) for s in 身]
    if 新 == 身 or re.search('\\b(?:did|does|do) \\w+ have\\?$', 問):
        return 題
    return ' '.join([*新, re.sub('\\bdid (\\w+(?: \\w+)?) (?:have to|manage to) ', 'did \\1 ', 問)])
_要做 = '\\b(?:(?P<助>can|could|will|would|must|should|shall)|(?P<單>has|needs|plans|wants|hopes|intends|is going|was going)(?: to)|(?P<複>have|need|plan|want|hope|intend|are going|were going|would like|wanted|needed|planned|hoped)(?: to)) (?P<動>[a-z]+)\\b'
_問要做 = '(?i)\\b(?:can|could|will|would|must|should|shall)\\b|\\b(?:need|have to|want|plan|hope|going to)\\b'

def 都還沒做(題: str) -> str:
    import 接基本行
    import 文法部件
    import 詞形
    import 螺旋語 as 語
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    if 接基本行.中文題(題):
        return 題
    from 概念 import 走一段
    剩的 = {s for s in 身 if 走一段.說剩下(接基本行.基本行(s))}
    if not 身 or (not 剩的 and (not re.search(_問要做, 問))) or re.search('(?i)\\b(?:now|already|so far|if)\\b', 問):
        return 題
    還差 = bool(re.search('(?i)\\bmore\\b', 問))
    from 常識 import 結果
    if 還差 and any((結果.原字(w.strip('?.,')) in 結果.對錯字() for w in 問.split())):
        return 題
    要做的 = {m['動'] for s in 身 for m in re.finditer(_要做, s)}
    if not 剩的 and any((d['原形'] in 要做的 and d['時態'] == '過去' and (d['情形'] == '發生') for s in 身 if not re.search(_要做, s) for d in 語.取欄(接基本行.基本行(s), '動'))):
        return 題

    def 一句(s):
        m = re.search(_要做, s)
        if not m or len(re.findall(_要做, s)) > 1 or re.search("(?i)\\b(?:if|unless|not|never|than|at a time|at once|per trip|each trip|at most|up to|only)\\b|n't\\b", s) or ((詞形.動詞原形(m['動']) or m['動']) != m['動']) or (m['動'] in ('be', 'have', 'need', 'take')) or (還差 and 文法部件.動型(m['動'])[0] == '用錢換進來'):
            return s
        行 = 接基本行.基本行(s)
        動 = next((d for d in 語.取欄(行, '動') if d['原字'] == m['動'] and int(d['位']) == m.start('動')), None)
        字 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行, 種)}
        主 = [字[r['誰']] for r in 語.取欄(行, '角') if 動 and r['號'] == 動['號'] and (r['角色'] == '主') and (r['誰'] in 字)]
        if not 主 or any((d.get('型別') not in (None, '人', '一群人', '動物', '組織') for d in 主)) or (any((d['原字'].lower() in ('it', 'they', 'that', 'which', 'this') and '型別' not in d for d in 主[:1])) and m['助'] and (s not in 剩的)):
            return s
        單 = m['單'] or (not m['複'] and len(主) == 1 and (主[0].get('單複') == '單' or 主[0]['原字'].lower() in ('he', 'she')))
        return s[:m.start()] + (詞形.動詞變化(m['動'])['三'] if 單 else m['動']) + s[m.end():]
    新 = [一句(s) if s in 剩的 or not 剩的 else s for s in 身]
    if 新 == 身:
        return 題
    問 = re.sub('\\b(do|does|did) (\\w+(?: \\w+)?) (?:have|need|want|plan|hope) to ', '\\1 \\2 ', 問)
    問 = re.sub('(?i)^(how many (?:minutes|hours|days|weeks|months|years)) (?:will|does|do|would) \\w+(?: \\w+)? need\\?$', '\\1 will it take?', 問)
    return ' '.join([*新, 問])

def 每做一個(題: str) -> str:
    import 接基本行
    import 詞形
    import 螺旋語 as 語
    句 = 題文正規.切句(題.strip())
    if len(句) < 2 or not (物 := re.search('(?i)\\bhow (?:many|much) (.+?) (?:do|does|did|will|would|are|is|were|was|can|must|should)\\b.* (?:use|need|used|needed)\\b', 句[-1])):
        return 題
    做詞 = set((問句讀法.載().get('材料耗用') or {}).get('製作動詞') or []) | {'make'}
    誰們 = lambda s: set(re.findall('\\b[A-Z][a-z]+\\b', s)) - {'The', 'She', 'He', 'They', 'It', 'If', 'A', 'An', 'Each', 'Then', 'How', 'I', 'We'}
    用的人 = {w for s in 句[:-1] if re.search('\\b(?:in|into|on|onto|for|to make) (?:an? )?[a-z]+\\b', s) for w in re.findall('^[A-Z][a-z]+', s)}
    做了 = {}
    for s in 句:
        if not re.search('\\d', s) or 誰們(s) - 用的人:
            continue
        行 = 接基本行.基本行(s)
        字 = {d['號']: d for d in 語.取欄(行, '詞')}
        動們 = sorted(((int(d['位']), d.get('原形', '')) for d in 語.取欄(行, '動')))
        for n in 語.取欄(行, '數'):
            前 = [v for 位, v in 動們 if 位 < int(n['位'])]
            if n['跟'] in 字 and re.match('\\d', n['原字']) and 前 and (前[-1] in 做詞):
                做了[字[n['跟']]['原字'].lower() if ' ' in n['原字'] else 字[n['跟']]['原形']] = f"{n['原字'].split(' ', 1)[1]} of " if ' ' in n['原字'] else ''
    if not 做了:
        return 題

    def 一個(m):
        名 = m['名'].lower()
        原 = 名 if 名 in 做了 else 詞形.幹(名)
        if 原 not in 做了 or 詞形.幹(m['物'].lower()) != 詞形.幹(物[1].split()[0].lower()):
            return m[0]
        return f"{m['前']} for each {做了[原]}{(名 if 做了[原] else 原)}"
    新 = [re.sub('(?P<前>\\b\\d+ (?P<物>[a-z]+)(?: of [a-z]+)?) (?:in|into|on|onto|for|to make) (?:an? )?(?P<名>[a-z]+)\\b(?! (?:of|\\d))', 一個, s) for s in 句[:-1]]
    if 新 == 句[:-1]:
        return 題
    新 = [re.sub('^((?:The |the )?[A-Za-z]+(?: [a-z]+)?) (?:puts|sews|glues|sticks|places) (?=.* for each )', '\\1 uses ', s) if s != t else s for s, t in zip(新, 句)]
    return ' '.join([*新, 句[-1]])

def 各群分開(題: str) -> str:
    *身, 問 = 題文正規.切句(題.strip()) or ['']

    def 一句(s):
        頭 = re.match('(?:[A-Z][a-z]+ [a-z ]+, |On [A-Z][a-z]+, |In the [a-z]+, )?(?=\\d)', s)
        if not 頭 or ' and ' not in s:
            return s
        import 接基本行
        import 螺旋語 as 語
        行 = 接基本行.基本行(s)
        主們 = {r['誰'] for r in 語.取欄(行, '角') if r['角色'] == '主'}
        詞 = {d['號']: d for d in 語.取欄(行, '詞')}
        數們 = sorted((n for n in 語.取欄(行, '數') if re.match('\\d', n['原字'])), key=lambda n: int(n['位']))
        if len(數們) < 2 or any((n['跟'] not in 主們 or n['跟'] not in 詞 for n in 數們)) or any((d['原形'] == 'be' for d in 語.取欄(行, '動'))):
            return s
        段 = [(int(n['位']), int(詞[n['跟']]['位']) + len(詞[n['跟']]['原字'])) for n in 數們]
        if 段[0][0] != 頭.end() or any((not re.fullmatch(',? and |, ', s[a[1]:b[0]]) for a, b in zip(段, 段[1:]))):
            return s
        做 = s[段[-1][1]:].strip().rstrip('.')
        if not re.match('[a-z]+(?: |$)', 做) or re.search('\\d', 做) or (re.search('(?i)\\b(?:each|every|together|both|all|altogether|in total|a|an|one|two|three|four|five|six|seven|eight|nine|ten)\\b(?= )', 做 + ' ') and (not re.search('(?i)\\b(?:a|an)\\b', 做))):
            return s
        又 = re.sub('\\b(to|into|at|in|on|from) an? ', '\\1 the ', 做, count=1)
        if any((r['角色'] == '受' and 詞.get(r['誰'], {}).get('型別') in ('地方', '一群人') for r in 語.取欄(行, '角'))):
            又 = re.sub('^([a-z]+) an? ', '\\1 the ', 又)
        return ' '.join((f'{頭[0]}{s[a:b]} {(做 if k == 0 else 又)}.' for k, (a, b) in enumerate(段)))
    return ' '.join([*map(一句, 身), 問])

def 平白問(題: str) -> str:
    import 文法部件
    import 詞形
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    import 接基本行
    import 螺旋語 as 語
    if (光 := re.fullmatch('(How many (?:[a-z]+ )?[a-z]+)( in all| in total| altogether)?\\?', 問)) and (not 語.取欄(接基本行.基本行(問), '動')):
        return ' '.join([*身, f"{光[1]} are there{光[2] or ''}?"])
    m = re.search('(?i)\\bhow (?:many|much|long|far|old)\\b.*?\\b(?P<助>would|should|must|will|can|could|might) (?P<後>.+)\\?$', 問)
    if not m or re.search("(?i)\\bnot\\b|n't\\b", 問[m.start():]):
        return _補省略的than(題)
    前, 後 = (問[:m.start('助')], m['後'])
    if re.match('there be\\b', 後):
        return ' '.join([*身, f"{前}are {後.replace('there be', 'there', 1)}?"])
    if re.match('be\\b', 後):
        單 = re.search('(?i)\\bhow much\\b', 前)
        return ' '.join([*身, f"{前}{('is' if 單 else 'are')} {後[3:]}?"])
    文 = 文法部件.剖(問)
    助 = next((t for t in 文 if t.idx == m.start('助')), None)
    動 = 助.head if 助 is not None else None
    if 動 is None or 助.dep_ != 'aux' or 動.i <= 助.i:
        return 題
    完 = next((t for t in 動.children if t.i > 助.i and t.lower_ in ('have', 'be') and (t.dep_ in ('aux', 'auxpass'))), None)
    if 完 is not None and 完.lower_ != 'have':
        return 題
    if 助.lower_ in ('can', 'could') and 完 is None and (動.lower_ == 'spend') and (問[動.idx + 5:] in ('?', ' at most?')):
        return 題
    if 助.lower_ in ('can', 'could') and 完 is None and (動.lower_ == 'hold'):
        return 題
    中 = 問[助.idx + len(助.text) + 1:(完 or 動).idx].strip()
    尾 = 問[動.idx + len(動.text):]
    if not 中:
        return ' '.join([*身, f'{前}{動.text}{尾}']) if 完 is None else 題
    原 = 詞形.動詞原形(動.text.lower()) or 動.text
    末 = 中.split()[-1]
    單 = 中.lower() in ('he', 'she', 'it') or (not re.search('(?i)\\band\\b|^(?:i|you|we|they|these|those|both)\\b', 中) and (末[0].isupper() or (詞形.幹(末.lower()) == 末.lower() and 末.lower() != 'people')))
    if 完 is not None and 動.lower_ == 'left':
        return ' '.join([*身, f"{前}{('does' if 單 else 'do')} {中} have left{尾}"])
    if 原 == 'be':
        return 題 if 中.lower() in ('it', 'that', 'this', 'they') else ' '.join([*身, f"{前}{('is' if 單 else 'are')} {中}{尾}"])
    return ' '.join([*身, f"{前}{('did' if 完 is not None else 'does' if 單 else 'do')} {中} {原}{尾}"])

def 如果提到前面(題: str) -> str:
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    m = re.fullmatch('If (?P<條>[^,?]+(?:, and [^,?]+)?), (?P<問>(?:how|what|which) [^?]+\\?)', 問)
    if not m or not 身 or re.search("(?i)\\b(?:not|no|never|had|were|would|could|instead|only)\\b|n't\\b", m['條']) or re.search('(?i)\\bwould have\\b', m['問']):
        return 題
    return ' '.join([*身, f"{m['條'][0].upper()}{m['條'][1:]}.", m['問'][0].upper() + m['問'][1:]])
_非動作分詞 = frozenset({'left', 'remaining', 'needed', 'required', 'empty', 'full', 'open', 'closed', 'broken', 'missing', 'born', 'present', 'absent'})

def _被動問轉主動(問: str, 身: list) -> str:
    import 換成問的單位
    import 詞形
    m = re.fullmatch('(?i)how many (?P<物>[a-z]+(?: of [a-z]+)?) (?P<是>are|were) (?P<樣>[a-z]+)(?P<尾> in total| altogether| in all)?(?: (?P<向>[a-z]+))?\\?', 問.strip())
    from 基本.查 import 字的用處
    if not m or (m['向'] and '東南西北' not in 字的用處(m['向'].lower())):
        return 問
    樣 = m['樣'].lower()
    if 樣.startswith('un') or 樣 in _非動作分詞:
        return 問
    原 = _做過的(樣)
    if not 原:
        return 問
    問頭 = m['物'].split()[0].lower()
    問幹 = 詞形.幹(問頭) or 問頭
    量頭 = '(?:\\d[\\d,]*(?:\\.\\d+)?|\\d+/\\d+|(?:an? )?(?:half|quarter|three[- ]quarters)(?: of)?(?: an?)?)'
    文 = ' '.join(身)
    誰們, 動們 = (set(), [])
    for k in re.finditer(f'(?:^|[.,;] (?:and |but |then )?|\\b(?:and|while|whereas|then) )(?P<誰>{_誰}) (?P<動>[a-z]+) (?:another |an additional )?{量頭} (?P<物>[a-z]+)\\b', 文):
        if _原(k['動'].lower()) != 原:
            continue
        身物 = k['物'].lower()
        身幹 = 詞形.幹(身物) or 身物
        if 身幹 != 問幹 and 換成問的單位.倍(身物, 問頭) is None:
            continue
        誰們.add(_小(_定(k['誰'])))
        動們.append(k['動'].lower())
    if len(誰們) != 1 or sum((_原(w.lower()) == 原 for w in re.findall('[A-Za-z]+', 文))) != len(動們):
        return 問
    誰 = 誰們.pop()
    助 = 'did' if m['是'].lower() == 'were' or all(('過' in _形(w) for w in 動們)) else 'do' if _複(誰) else 'does'
    向 = f" {m['向'].lower().removesuffix('ward')}" if m['向'] else ''
    return f"How many {m['物']} {助} {誰} {原}{向}?"
_不併followed = frozenset({'percent', 'discount', 'tax', 'fee', 'fees', 'increase', 'decrease', 'markup', 'drop', 'rise'})

def _接著又做(題: str) -> str:
    import 換成問的單位
    import 詞形
    量 = '(?:\\d[\\d,]*(?:\\.\\d+)?|\\d+/\\d+|(?:an? )?(?:half|quarter|three[- ]quarters)(?: of)?(?: an?)?)'
    式 = re.compile(f'(?i)(?P<前>(?<!% )\\b{量} (?P<u1>[a-z]+)(?: of (?P<質1>[a-z]+))?) followed by (?:another |an additional )?(?P<後>{量} (?P<u2>[a-z]+)(?: of (?P<質2>[a-z]+))?)')

    def 換(m):
        u1, u2 = (m['u1'].lower(), m['u2'].lower())
        if u1 in _不併followed or u2 in _不併followed:
            return m[0]
        if m['質1'] and m['質2'] and (m['質1'].lower() != m['質2'].lower()):
            return m[0]
        if 換成問的單位.倍(u1, u2) is None and (詞形.幹(u1) or u1) != (詞形.幹(u2) or u2):
            return m[0]
        return f"{m['前']} and {m['後']}"
    return 式.sub(換, 題)

def 分詞問(題: str) -> str:
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    if not 身:
        return 題
    低 = 問[:1].lower() + 問[1:]
    m = _幾個的.match(低)
    名 = m['名'] if m else ''
    if m and (k := re.fullmatch('(?!.*\\b(?:he|she|they|it|has|have|had|did|does)\\b)(?P<物>[a-z -]+?) (?:that (?:are|were) |which are |)(?P<樣>(?:still )?un[a-z]+|not (?:yet )?(?:been )?[a-z]+(?: yet)?)', 名)) and _做過的(re.sub('^un', '', k['樣'].split()[-1] if k['樣'].split()[-1] != 'yet' else k['樣'].split()[-2])):
        問 = f"How many {k['物']} are {k['樣']}?"
    elif m and (k := re.fullmatch('(?P<樣>un[a-z]+) (?P<物>[a-z -]+)', 名)) and _做過的(k['樣'][2:]):
        問 = f"How many {k['物']} are {k['樣']}?"
    k = re.fullmatch('(?P<樣>[a-z]+) (?P<物>[a-z]+)', 名) or re.match('how many (?P<樣>[a-z]+) (?P<物>[a-z]+) (?:are there|does (?:he|she|it|the [a-z]+|[A-Za-z]+) have)(?P<今> now)?\\?$', 低)
    if (後 := re.fullmatch('(?P<物>[a-z]+s) (?P<樣>[a-z]+)', 名)):
        k = 後 if _做過的(後['樣']) else k
    原 = _做過的(k['樣']) if k and (not k['樣'].startswith('un')) else ''
    if 原:
        文, 樣, 物 = (' '.join(身), k['樣'], k['物'])
        做 = [w for w in re.findall(f'(?i)\\b([a-z]+) \\d+\\b(?: (?:more )?(?:[a-z]+ )?{物}\\b| of them\\b| more\\b)', 文) if _做過的(w) == 原 or (_原(w) == 原 and '過' in _形(w))]
        本來 = re.search(f'(?i)\\b\\d+ {樣} {物}\\b', 文)
        if 做 and (not 本來):
            誰們 = set(re.findall(f"(?:^|[.,] (?:and |but |then )?)((?:The |the )?[A-Za-z]+) (?:{'|'.join(set(做))}) \\d+\\b", 文))
            誰 = 誰們.pop() if len(誰們) == 1 else ''
            誰 = 誰.lower() if 誰.lower() in ('he', 'she', 'they', 'it') else 誰 if re.fullmatch(_人, 誰) and (not _複(誰.lower())) and (誰.lower() not in ('staff', 'people')) else ('' if 誰.lower().startswith('the ') else 'the ') + 誰.lower() if 誰 else ''
            問 = f'How many {物} did {誰} {原}?' if 誰 else f'How many {物} were {樣}?'
        elif 做 and 本來:
            身 = [re.sub(f"\\b(?:{'|'.join(set(做))}) (\\d+) more(?: {物}\\b)?", f'got \\1 more {樣} {物}', s) for s in 身]
    if not 原:
        問 = _被動問轉主動(問, 身)
    return ' '.join([*身, 問]) if (身, 問) != (題文正規.切句(題.strip())[:-1], 題文正規.切句(題.strip())[-1]) else 題

def _有數(s: str) -> bool:
    import 數詞
    return bool(re.search('\\d', s)) or any((w.lower() in 數詞.整數詞() or w.lower() in ('half', 'twice', 'double', 'each', 'every', 'all', 'both', 'dozen', 'third', 'quarter') for w in re.findall('[A-Za-z]+', s)))

def _成了(m) -> str:
    import 詞形
    變 = 詞形.動詞變化(m['做'].lower())
    return 變['過'] if 變 and 變['原'] == m['做'].lower() else m[0]

def _去場合(題: str) -> str:
    句們 = 題文正規.切句(題)
    問 = 句們[-1].lower() if 句們 else ''
    詞 = f"(?:(?:the|a|an|his|her|their|its|this|that|some) )?(?:(?!of\\b|and\\b|to\\b|in\\b|for\\b)[a-z']+ ){{0,3}}?{_或('場合')}(?: (?:tomorrow|today|next week))?"
    自 = '(?:himself|herself|themselves|her|him|them)(?: and (?:his|her|their) (?:friends?|family|siblings|classmates|brothers?|sisters?|mom|dad|parents))|(?:his|her|their) (?:friends|family|classmates|siblings)'
    頭 = re.compile(f"(?:(?<=[.!?] )|^)(?:(?i:for) {詞}|(?i:at|in) (?:the|a|an) (?:[a-z]+ )?{_或('句首的地方')}|(?i:over|during) (?:the |his |her |their )?{_或('一段日子')}|(?i:for) (?:Halloween|Christmas|Thanksgiving|Easter)),? (?=(?:[A-Z][a-z]+|he|she|they|it|the|a|an|each|every) (?!are\\b|is\\b|was\\b|were\\b|there\\b)[a-z])(?!there )", re.M)
    尾 = re.compile(f" for (?:{詞}|{自})(?=[.,?!]| and (?:he|she|they|[a-z]+ed)\\b)|(?<=[a-z]) (?:over|during) (?:the |his |her |their )?{_或('一段日子')}(?=[.,?!])")
    片們 = [m for 式 in (頭, 尾) for m in 式.finditer(題)]
    為 = len(re.findall('(?i)\\bfor (?!(?:\\$?\\d|each|every|a total|\\w+ (?:dollars|cents|hours|minutes|days|weeks|months|years)))', 題))
    for m in sorted(片們, key=lambda m: -m.start()):
        片 = m[0].strip(' ,')
        名 = re.findall('[A-Za-z]+', 片)[-1].lower()
        if _有數(片) or re.search(f'\\b{名}\\b', 問) or (片.lower().startswith('for') and 為 > 1) or (片.lower().startswith(('at', 'in')) and len(re.findall('\\b(?:at|in|from) (?:the|a|an) ', 題)) > 1):
            continue
        後 = 題[m.end():]
        題 = 題[:m.start()] + (後[:1].upper() + 後[1:] if m.start() == 0 or 題[:m.start()].rstrip()[-1:] in '.!?' else 後)
    return 題

def _只是背景(句: str, 別句: str) -> bool:
    if 句.endswith('?') or _有數(句) or {w.lower() for w in re.findall('[A-Za-z]+', 句)} & {*_表['會影響幾個的字']} or ("n't" in 句) or re.match('(?i)(?:if|when|after|before|then|by)\\b', 句):
        return False
    if any((re.search(f'\\b{re.escape(m[1])}', 別句, re.I) for m in re.finditer('\\b(?:the|this|that|these|those|his|her|their|its) (?:[a-z]+ )?([a-z]{3,}?)(?:e?s)?\\b(?= |\\.)', 句))) or re.search('\\b(?:them|it|him)\\b', 句):
        return False
    import 詞形
    m = re.match('(?:(?:[A-Z][a-z]+|(?:A|An|The|His|Her|Their|My) [a-z]+(?: [a-z]+)?|He|She|They)(?:(?:, [A-Z][a-z]+)*,? and (?:[A-Z][a-z]+|(?:his|her|their) [a-z]+(?: [A-Z][a-z]+)?))?) (?P<動>[a-z]+)(?: (?P<後>[a-z]+))?', 句)
    if not m:
        return False
    return m['動'] in ('is', 'are', 'was', 'were') and bool(m['後']) and m['後'].endswith('ing') or (詞形.動詞原形(m['動']) or m['動']) in _表['只是背景的動作']

def _去背景(題: str) -> str:
    句們, 出, 欠 = (題文正規.切句(題), [], '')
    if len(句們) < 3 or (not re.search('\\d', 題) and (not _有數(題))):
        return 題
    for i, 句 in enumerate(句們):
        別句 = ' '.join((x for j, x in enumerate(句們) if j != i))
        主 = re.match('(?P<名>[A-Z][a-z]+(?:(?:, [A-Z][a-z]+)*,? and (?:[A-Z][a-z]+|(?:his|her|their) [a-z]+))?) ', 句)
        代 = re.search('(?<![A-Za-z])(?:[Hh]e|[Ss]he|[Tt]hey|[Hh]is|[Hh]er|[Tt]heir)\\b', 句們[i + 1]) if i + 1 < len(句們) else None
        if i < len(句們) - 1 and (not 欠) and _只是背景(句, 別句) and (sum((_有數(x) for x in 句們)) > 1 - (not _有數(句們[-1]))):
            名 = 主['名'] if 主 and 主['名'].lower() not in ('he', 'she', 'they', 'the', 'his', 'her', 'their', 'my') else ''
            if not 代 or (re.match('(?:He|She|They)\\b', 句) and i):
                continue
            if 名 and 代[0].lower() in ('he', 'she', 'they') and (not re.search('\\b[A-Z][a-z]+\\b', 句們[i + 1][1:代.start()])) and ((代[0].lower() == 'they') == (' and ' in 名)):
                欠 = 名
                句們[i + 1] = 句們[i + 1][:代.start()] + 名 + 句們[i + 1][代.end():]
                欠 = ''
                continue
        出.append(句)
    return ' '.join(出) if len(出) < len(句們) else 題

def _數字式() -> str:
    import 數詞
    字 = '|'.join(sorted((w for w in 數詞.整數詞() if w not in ('a', 'an', 'one')), key=len, reverse=True))
    return f'(?:\\d[\\d,]*(?:\\.\\d+)?|(?:{字})(?:[- ](?:{字}|and))*)'

def _幾個賣多少(題: str) -> str:
    數 = _數字式()
    if len(re.findall(f'\\$?\\b{數}\\b', 題)) != 3 or len((句們 := 題文正規.切句(題))) != 2:
        return 題
    頭, 尾 = 句們
    物 = '(?P<物>[a-z]+(?: of [a-z]+| [a-z]+)?)'
    for 式 in (f'(?P<幾>{數}) {物} (?:for|were|was|cost) (?P<錢>\\$[\\d.,]*\\d)', f'(?:the price (?:for|of) (?P<什麼>[a-z]+) (?:is|was)|charged|charges|sold them at) (?P<錢>\\$[\\d.,]*\\d) for (?P<幾>{數}) {物}'):
        if (m := re.search(式 + '\\.$', 頭)):
            break
    else:
        return 題
    類 = m['物'] if not m.groupdict().get('什麼') or ' of ' in m['物'] else f"{m['物']} of {m['什麼']}"
    份 = 類.split()[0]
    if not (買 := re.search(f'\\b(?:buy|bought|purchased?|get|wanted) (?P<幾>{數}) {份}(?P<種> of [a-z]+)?\\b', 尾)) or (買['種'] and 買['種'].split()[-1] != 類.split()[-1]) or (not re.search('(?i)how much (?:money )?(?:would|will|did|do|does|should)\\b[^?]*\\b(?:cost|need|pay|spend)', 尾)):
        return 題
    return f"{m['幾']} {類} cost {m['錢']}. How much do {買['幾']} {類} cost?"

def _出去的(原: str) -> bool:
    import 文法部件
    from 字義 import 進出方向
    return 文法部件.動型(原)[0] in ('交出去', '用掉', '用錢換出去') or bool(進出方向(原))

def _尾巴的話(句: str, 問: str) -> str:
    數 = _數字式()

    def 拿(m):
        做 = m['做'].lower()
        import 詞形
        原 = 詞形.動詞原形(做) or 做
        字 = m['前'].split()
        if 做 != 原 and (not 做.endswith('ing')) or 做 in ('the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'our', 'each', 'every', 'one'):
            return m[0]
        if re.search('\\b(?:left|remain|still)\\b', 問) and _出去的(原):
            return m[0]
        return m[0] if 字[-2].endswith('s') and (not 字[-1].endswith('s')) or re.search('\\d\\.\\d+ [a-z]+$|\\b(?:going|out|go|over|love|like)$', m['前']) or _有數(m['尾']) or re.search(f'\\b{原[:4]}', 問.lower()) or (原 in ('have', 'get', 'be', 'each')) else m['前'] + '.'
    if re.search('\\b(?:needs?|needed|wants?|wanted|takes?|took|costs?|has to|have to|had to|if)\\b', 句, re.I):
        return 句
    句 = re.sub(f'^(?P<前>There (?:are|were|is|was) {數} (?:[a-z]+ )?[a-z]+)(?P<尾> (?P<做>[a-z]+ing)\\b[^.]*)\\.$', 拿, 句)
    if (m := re.match(f'^(?P<幾>{數}) (?P<誰>(?:[a-z]+ )?[a-z]+) (?:are|were) (?P<做>[a-z]+ing)\\b(?P<尾>[^.]*)\\.$', 句)) and (not _有數(m['尾'])) and (m['做'] not in ('missing', 'leaving', 'hiding', 'remaining')) and (not re.search(f"\\b{m['做'][:4]}", 問.lower())):
        return f"There are {m['幾']} {m['誰']}."
    return re.sub(f'^(?P<前>[^,]*\\b{數} (?:[a-z]+ )?[a-z]+(?: of [a-z]+)?)(?P<尾> to (?P<做>[a-z]+)\\b[^.]*)\\.$', 拿, 句)

def _之後那半句(句: str) -> str:
    主 = '(?:[A-Z][a-z]+|he|she|they|it|there|the [a-z]+)'
    if (m := re.match(f'(?:After|When|Once) (?P<那>(?:the|a|an|his|her|their|[A-Z][a-z]+|he|she|they)\\b[^,]*?),? (?P<主>{主} (?:had|has|have|was|were|is|are|returned|got|gave|saw|counted|found)\\b.*)$', 句)):
        if not _有數(m['那']) and _有數(m['主']) and (not re.search('\\b(?:first|last|next|second|another|more|rest)\\b', m['那'])):
            人 = re.match('([A-Z][a-z]+) [a-z]', m['那'])
            return _大(re.sub('^there (?:was|were) (.*) left', lambda k: f'{人[1]} had {k[1]} left', m['主']) if 人 else m['主'])
    if (m := re.match('(?P<主>.*\\b(?:left|remaining)\\b(?: with (?:him|her|them))?) (?:after|when) (?P<那>(?:he|she|they|[A-Z][a-z]+) [^,]*)\\.$', 句)):
        if not _有數(m['那']) and _有數(m['主']):
            return re.sub(' with (?:him|her|them)$', '', m['主']) + '.'
    return 句

def _每格放幾個(題: str) -> str:
    數 = _數字式()
    m = re.search(f'(?P<整>(?:(?:[Ii]f )?[^.?!]*\\b(?:holds?|held|puts?|with|has|have|fit|fits)) (?P<幾>{數}) (?:[a-z]+ )?(?:on|in) each (?P<格>[a-z]+)),? (?:about )?(?P<問>how many (?P<格們>[a-z]+) (?:would|will|did|does|do|could|can) (?P<誰>[a-z]+|[A-Z][a-z]+) (?:fill up|fill|need|use|have))\\?$', 題, re.I)
    if not m or _單詞(m['格們']) != m['格']:
        return 題
    前 = 題[:m.start()].strip()
    物們 = {x[-1] for x in re.findall(f'\\b({數}) (?:[a-z-]+ )?([a-z]+s)\\b', 前)}
    if len(物們) != 1 or _有數(m['整'].replace(m['幾'], '').replace('each', '')):
        return 題
    return f"{前} Each {m['格']} holds {m['幾']} {物們.pop()}. How many {m['格們']} {('do' if m['誰'].lower() in ('they', 'we', 'i', 'you') else 'does')} {m['誰']} need?"

def _單詞(w: str) -> str:
    import 詞形
    return 詞形.幹(w) or w

def _分成幾堆(題: str) -> str:
    數 = _數字式()
    m = re.search(f'(?:If )?(?P<物>(?:the )?[a-z]+(?: [a-z]+)?) (?:are|were) (?:organized|arranged|sorted|separated|divided|split|put) into (?P<幾>{數}) (?P<堆>groups|piles|stacks|sets|rows|bundles|boxes|bags)(?:,| and)[^?]*?how big is each (?P<一>[a-z]+)(?: of (?P<問物>[a-z ]+))?\\?$', 題, re.I)
    if not m:
        return 題
    物 = re.sub('(?i)^the ', '', m['物'])
    if m['問物'] and m['問物'].split()[-1] != 物.split()[-1]:
        return 題
    return f"{題[:m.start()]}The {物} are divided equally into {m['幾']} {m['堆']}. How many {物} are in each {m['一']}?"

def _每個做幾個(句: str) -> str:
    數 = _數字式()
    m = re.match(f'(?:(?:There (?:are|were) )?(?P<幾>{數}) (?:other )?(?P<誰>[a-z]+s|people|children|men|women) (?:(?:who )?(?:are|were) )?)(?P<做>[a-z]+ing) (?P<多>{數}) (?P<物>[a-z]+(?: [a-z]+)?) each\\b(?P<尾>[^.\\d]*)\\.$', 句)
    if not m or _有數(m['尾']):
        return 句
    import 詞形
    原 = 詞形.動詞原形(m['做'])
    return f"{m['幾']} {m['誰']} each {原} {m['多']} {m['物']}." if 原 else 句

def _那時有多少(句: str, 後: str='') -> str:
    誰 = {'his': 'he', 'her': 'she', 'their': 'they'}
    數 = _數字式()
    句 = re.sub(f'(?P<頭>^|\\b)[Tt]here (?:were|was|are|is) (?P<幾>\\$?{數}(?: [a-z]+)?) in (?P<的>his|her|their) (?:wallet|purse|pocket|pockets|account|bank account|piggy bank)\\b', lambda m: f"{誰[m['的']]} had {m['幾']}", 句)
    return re.sub('(?<= )initially(?=[.,?])', 'at first', 句)

def _問來的人(題: str) -> str:
    import 詞形
    m = re.search('(?<=[.!?] )How many (?P<動>[a-z]+ed) (?P<尾>(?:on|in|during|last|this) [^?,]+)\\?$', 題)
    原 = 詞形.動詞原形(m['動']) or '' if m else ''
    名 = 原 and re.search(f'\\b(?:had|has) \\d+ (?P<名>{原}(?:{原[-1]})?[eo]rs)\\b', 題[:m.start()])
    return f"{題[:m.start()]}How many {名['名']} did it have {m['尾']}?" if 名 else 題

def 平常話(題: str) -> str:
    if not re.search('[a-z]', 題):
        return 題
    新 = re.sub(f"(?<!not )(?<!never )\\b{_或('成了')} (?P<做>[a-z]+)\\b", _成了, 題)
    新 = re.sub(f"\\b{_或('一開始有的說法')}\\b(?= )", lambda m: 'has' if m[0].startswith('starts') else 'had', 新)
    新 = re.sub('\\$ (?=\\d)', '$', 新)
    新 = re.sub('(?<=[a-z\\d]),? so (?=(?:he|she|they) [a-z]+ (?:\\d|two|three|four|five|six|seven|eight|nine|ten|the rest))', '. ', 新)
    新 = re.sub('\\bshould (?P<做>have|get|receive)(?= (?:\\d|the same|an equal))', lambda m: {'have': 'has', 'get': 'gets', 'receive': 'receives'}[m['做']], 新) if re.search('\\b(?:[Ee]ach|[Ee]very) [a-z]+ should', 新) else 新
    新 = re.sub('\\b[Hh]ow many extras? (?:did|does|do|will|would) (?P<誰>[A-Za-z]+) (?:have|end up with|have left)\\?$', lambda m: f"{('H' if m[0][0] == 'H' else 'h')}ow many {('do' if m['誰'].lower() == 'they' else 'does')} {m['誰']} have left?", 新)
    新 = re.sub('\\b(each|every) ([a-z]+) (?:that )?(?:he|she|they) ([a-z]+ed|bought|made|sold|ate|got)(?=,| and |\\.)', '\\1 \\2', 新)
    if len((全 := re.findall(f'\\ba total of ({_數字式()}) ([a-z]+)', 新))) == 1 and len(re.findall(f'\\b{_數字式()} (?:[a-z]+ )?{全[0][1]}\\b|\\b(?:more|other|rest)\\b', 新)) == 1:
        新 = 新.replace('a total of ', '', 1)
    新 = re.sub('(?<=\\d )such (?=[a-z]+s\\b)|(?<=many )such (?=[a-z]+s\\b)', '', 新)
    新 = re.sub('(?<=[a-z])(?<! did)(?<! does)(?<! do)(?<! is)(?<! are)(?<! has)(?<! have)(?<! was),? though(?=[.,?])', '', 新)
    新 = re.sub('(?<=[Hh]ow many )total (?=[a-z]+)([^?]*)\\?', lambda m: m[1] + ' in total?' if not re.search('\\b(?:total|altogether|all)\\b', m[1]) else m[1] + '?', 新)
    新 = re.sub('(?<=[a-z]) total\\?$', ' in total?', 新) if not re.search('\\b(?:in|the|a|his|her|their) total\\?$', 新) else 新
    新 = re.sub('\\ball together(?=[?.])', 'altogether', 新)
    新 = re.sub(' \\((combined|total|in total|altogether)\\)(?=[?.])', ' in total', 新)
    新 = re.sub('(?:^|(?<=[.!?] )|(?<=[a-z] and ))(?:[Uu]nfortunately|[Ll]uckily|[Ll]astly|[Ff]irst|[Nn]ext|[Ff]inally), (?=(?:[A-Z]|he|she|they|the|a|\\d))', '', 新)
    新 = re.sub('(?<![a-z] )\\bonly (?=\\d)|(?<=[a-z] )only (?=(?:\\d+|[a-z]+ed \\d+|had \\d+|has \\d+|drank \\d+|ate \\d+) )', '', 新)
    新 = re.sub('\\bwould (?:only |just )?hold (?=\\d|[a-z]+ (?:on|in) each)', 'holds ', 新)
    新 = re.sub('\\b([Vv]isitors) to (?:an?|the) ([a-z]+)(?= (?:[a-z]+ed|rose|fell|grew|was|were|is|are|went)\\b)', lambda m: f'{m[2]} {m[1].lower()}' if m[1][0] == 'v' else f'{m[2].capitalize()} visitors', 新)
    新 = _問來的人(新)
    新 = ' '.join((_只留後面那句(x) for x in 題文正規.切句(新)))
    新 = re.sub('(?<=[a-z]) (?:at )?the (?=(?:first|second|third|fourth|last) (?:week|day|month|year|hour)\\b(?! of)(?:[.,]| and ))', lambda m: ' in the ' if 'week' in 新[m.end():m.end() + 14] or 'month' in 新[m.end():m.end() + 14] or 'year' in 新[m.end():m.end() + 14] else ' on the ' if 'day' in 新[m.end():m.end() + 14] else m[0], 新)
    新 = re.sub(f'\\b(?P<冠>[Aa]n?) (?P<n>\\d+)[ -]page (?P<物>[a-z]+)(?= (?:about|on|of) |[.,])', lambda m: f"{m['冠'][0]} {m['物']} with {m['n']} pages", 新)
    新 = re.sub(f'\\b(more|fewer|less) (?P<x>[a-z]+) than the (?:number|amount) of (?P=x) (?:that )?(?P<誰>{_人}) (?:[a-z]+)(?=[.,])', '\\1 \\2 than \\3', 新)
    新 = re.sub(f'\\b(?P<前>an? [a-z]+) has the same value as (?=\\d)', '\\g<前> is worth ', 新, flags=re.I)
    新 = re.sub('(?P<頭>[Hh]ow many [^?]*?) (?:are|were) (?:present|in stock|on display|available) ?(?P<尾>(?:in|at|on) [^?]+)?\\?$', lambda m: f"{m['頭']} {('were' if ' were ' in m[0] else 'are')} there" + (f" {m['尾']}" if m['尾'] else '') + '?', 新) if not re.search('\\b(?:absent|missing|sick|late|away)\\b', 新) else 新
    新 = re.sub('(?P<頭>[Hh]ow many more [a-z ]+? than [a-z ]+?) (?P<動>are|were) (?P<尾>(?:in|on|at) the [a-z]+)\\?$', '\\g<頭> \\g<動> there \\g<尾>?', 新)
    新 = re.sub('(?P<頭>[Hh]ow many [a-z ]+? (?:did|do|does) (?:he|she|they|[A-Z][a-z]+) (?:[a-z]+))(?: from (?:her|his|their) [a-z]+)? still (?P<做>have)\\?$', '\\g<頭> \\g<做> left?', 新)
    新 = _分成幾堆(_每格放幾個(_幾個賣多少(_去背景(_去場合(新)))))
    if len((句們 := 題文正規.切句(新))) > 1:
        句們 = [_每個做幾個(_那時有多少(_之後那半句(_尾巴的話(句, 句們[-1])))) if not 句.endswith('?') else 句 for 句 in 句們]
        新 = ' '.join(句們) if 句們 != 題文正規.切句(新) else 新
    return re.sub('(?<=[.!?] )([a-z])', lambda m: m[1].upper(), 新) if 新 != 題 else 題

def 他們每個(題: str) -> str:
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or not (前 := re.fullmatch(f'(?P<誰>(?:{_人}, )*{_人},? and {_人}) (?P<做>[a-z]+ \\d+ [a-z]+(?: [a-z]+)?)\\.', 句們[0])) or re.search(' (?:each|apiece|more|fewer)$', 前['做']):
        return 題
    們 = [y for x in 句們[1:-1] for y in 題文正規.切句(re.sub('^(They [a-z]+ \\d+ [a-z]+ each),? and (?=[a-z]+ (?:away )?\\d)', '\\1. They ', re.sub('^(?:Each of them|They each) ([a-z]+ \\d+ [a-z]+)\\.$', 'They \\1 each.', x)))]
    們 = [re.sub('^They (?=[a-z]+ \\d+ [a-z]+ each\\b)', f"{前['誰']} ", x) for x in 們]
    各 = [m[1] for x in 們 if (m := re.match(f"{re.escape(前['誰'])} ([a-z]+) \\d+ [a-z]+ each\\b", x))]
    if not 各:
        return 題
    頭, 根 = (前['做'], lambda w: _原(w) or w)
    問 = re.sub('\\bare (?:left|there left)\\?$', 'do they have left?', 句們[-1])
    問 = re.sub('\\bdid they ([a-z]+)\\?$', lambda m: f'did they {m[1]} in all?' if m[1] in map(根, 各) else m[0], 問)
    問的 = re.search('\\b(?:did|do) they ([a-z]+)', 問)
    if 問的 and 問的[1] != 根(頭.split()[0]) and (__import__('文法部件').動型(根(頭.split()[0]))[0] in ('拿到', '做出', '用錢換進來')):
        頭 = 'had ' + 頭.split(' ', 1)[1]
    return ' '.join([f"{前['誰']} {頭} in all.", *們, 問])

def _只留後面那句(句: str) -> str:
    import 句子成分
    import 英文拆接
    有數 = lambda x: re.search('\\d', 英文拆接.大數字(x, 1)) is not None
    忌 = lambda x: _表['會影響幾個的字'] and {*re.findall('[a-z]+', x.lower())} & {*_表['會影響幾個的字']} - {'as', 'discount', 'sale', 'free', 'first', 'last', 'one', 'same'}
    if 句.endswith('?'):
        return 句
    if (m := re.match('(?P<前>[^,;]*?),? where (?P<後>(?:he|she|each|every|the|a|an|one|\\$?\\d)\\b.*\\.)$', 句)) and (not 有數(m['前'])) and 有數(m['後']) and (not 忌(m['前'])):
        後 = m['後']
        if (代 := re.match('(?:he|she) ', 後)):
            名 = [w for w in re.findall(_人, m['前']) if 句子成分.是人名(w)]
            if len(set(名)) != 1:
                return 句
            後 = 名[0] + 後[代.end() - 1:]
        return _大(後)
    if (m := re.match('(?:After|When) (?P<前>[^,\\d]*?),? (?P<後>there (?:were|was) [^,]*\\bleft\\b[^,]*\\.)$', 句)) and (not 有數(m['前'])) and 有數(m['後']) and (not 忌(m['前'])):
        名 = {w for w in re.findall(_人, m['前']) if 句子成分.是人名(w)}
        return re.sub('^there (?:were|was)', f'{名.pop()} had', m['後']) if len(名) == 1 else _大(m['後'])
    return 句

def 收的幾個人(題: str) -> str:
    名 = f'{_人}(?:, {_人})*,? and {_人}'
    m = re.search(f'(?P<頭>[Hh]ow many [a-z ]+? (?P<助>did|does|do|will|were|are) (?:(?P<誰>{_人}|he|she|they|the [a-z]+) )?)(?P<做>[a-z]+) (?P<到>to )?(?P<收>{名})(?: in all| in total| altogether)?\\?\\s*$', 題)
    if not m or re.search('\\b(?:each|both|more|fewer|less|every)\\b', m['頭']) or bool(m['誰']) == (m['助'] in ('were', 'are')):
        return 題
    原 = _原(m['做']) or m['做']
    import 文法部件
    if 原 not in 文法部件.字表()['雙賓動詞'] and 文法部件.動型(原)[0] not in ('交出去', '用錢換出去') or (not m['誰'] and (not m['到'])):
        return 題
    身 = 題[:m.start()]
    if 原 == 'give' and re.fullmatch(_人, m['誰'] or ''):
        句們 = 題文正規.切句(身)
        留 = [x for x in 句們 if not ((k := re.match(f'({_人}) g(?:ave|ives) [^,.]+\\.$', x)) and k[1] not in (m['誰'], 'He', 'She', 'They'))]
        身 = ' '.join(留) + ' ' if len(留) < len(句們) and (not re.search('(?:^| )(?:He|She|They) ', ' '.join(留))) else 身
    if 原 == 'give' and m['誰'] and (not re.search('\\b(?:got|gets?|received?s?|bought|buys?|found|has|had|have)\\b', 身)) and (len({*re.findall(f'({_人}) g(?:ave|ives)\\b', 身)} - {'He', 'She'}) == 1) and (m['誰'] in (*re.findall(f'({_人}) g(?:ave|ives)\\b', 身), 'he', 'she')):
        return f"{身}How many {re.sub('^[Hh]ow many ', '', m['頭']).rsplit(' ' + m['助'], 1)[0]} did {m['收']} get in all?"
    return f"{身}{m['頭']}{m['做']} to {m['收']} altogether?"
_問給誰 = re.compile(f'(?P<頭>\\b[Hh]ow (?:many|much) [a-z ]*?(?:did|does|do|will) (?:{_人}|he|she|they|the [a-z]+|his [a-z]+|her [a-z]+) (?P<做>[a-z]+)) (?P<收>{_人}|(?:the|his|her|their) [a-z]+)(?P<尾>(?: in all| in total| altogether)?\\?)\\s*$')

def 問給誰(題: str) -> str:
    if not (m := _問給誰.search(題)):
        return 題
    原 = _原(m['做']) or m['做']
    import 文法部件
    收 = m['收'].split()[-1].lower()
    if 文法部件.動型(原)[0] not in ('交出去',) or 原 not in 文法部件.字表()['雙賓動詞'] or (not m['收'][0].isupper() and (not {'人', '動物', '組織', '一群人'} & {*文法部件.型別(收), *文法部件.型別(re.sub('s$', '', 收))})):
        return 題
    return f"{題[:m.start()]}{m['頭']} to {m['收']}{m['尾']}"
_幾倍 = '(?P<倍>twice|half|thrice|(?:two|three|four|five|six|seven|eight|nine|ten|\\d+) times)'
_一個 = '(?:an?|the|each|one|every) (?!of\\b)[a-z]+(?: (?!of\\b|costs?\\b|is\\b|and\\b)[a-z]+)?'
_價倍 = re.compile(f'(?P<頭>^|(?<=[.!?] )|(?<=, ))(?P<甲>{_一個}) (?P<動>costs?|is|sells for) (?P<價>\\$\\d[\\d,]*(?:\\.\\d+)?|\\d+(?:\\.\\d+)? (?:dollars?|cents?))(?: each)?(?:,? (?:and|but|while) |\\. )(?P<乙>{_一個})(?: (?:costs?|is|sells for))? {_幾倍} (?:as much|that much|that|that amount|the price)(?=[.,])', re.I)
_價錢倍 = re.compile(f"\\b[Tt]he (?:price|cost) of (?P<甲>(?:an?|the|each|one) [a-z'’]+(?: [a-z]+)?) (?:is|was) {_幾倍} (?:that|the (?:price|cost)) of (?P<乙>(?:an?|the|each|one) [a-z'’]+(?: [a-z]+)?)(?=[.,])")
_就是倍 = re.compile(f'(?P<前>(?P<誰>{_人}) (?P<動>[a-z]+) \\d[\\d.]* [a-z]+), which (?:is|was) (?P<倍>{_幾倍[6:-1]} as (?:far|much|many [a-z]+|long) as {_人})(?: [a-z]+)?(?=\\.)')
_又給 = re.compile(f'(?P<前>\\b(?:[Hh]e|[Ss]he|[Tt]hey|{_人}) (?P<動>[a-z]+) [^.?!]*?\\b(?:as (?:many|much)|more|fewer|less)\\b[^.?!]*?) (?:as|than) (?:he|she|they) (?P=動) (?:to )?(?P<尾>(?:{_人}|(?:the|his|her|their|an?) [a-z]+)(?=[.,?]))')
_串價 = re.compile('(?P<頭>(?:^|(?<=[.!?] ))[A-Z][a-z]+(?: [a-z]+)? (?P<動>cost|are|sell for) \\$\\d[\\d.]*)(?P<串>(?:,? (?:and )?(?!and\\b)[a-z]+s (?:are )?\\$\\d[\\d.]*)+)(?= each\\.|\\.(?= |$))')

def 還的是借的(題: str) -> str:
    句們 = 題文正規.切句(題)
    for i in range(1, len(句們) - 1):
        借 = re.search(f'\\b(?:borrow(?:ed|s)) (?P<n>\\d+) (?P<物>[a-z]+) from (?P<誰>{_人}|(?:the|his|her) [a-z]+)', 句們[i - 1])
        出 = re.search(f'^(?P<主>{_人}|He|She) (?:lent|lends|gave) (?:(?P<誰>{_人}) (?P<n>\\d+) (?P<物>[a-z]+)|(?P<n二>\\d+) (?P<物二>[a-z]+) to (?P<誰二>{_人}))', 句們[i - 1])
        if i > 1 and re.search('\\b(?:borrow(?:ed|s)?|lent|lends|gave|gives) (?:[A-Z][a-z]+ )?\\d', ' '.join(句們[:i - 1])):
            continue
        if not (件 := (借 or 出)) or len(re.findall('\\d+', 句們[i - 1])) != 1:
            continue
        幾, 物 = (件['n'], 件['物']) if 借 or 件['n'] else (件['n二'], 件['物二'])
        還 = re.fullmatch('(?P<頭>.*?\\b(?P<動>returned|returns|gave|gives))(?P<回> back)? (?:(?P<半>half) (?:of )?(?:them|the [a-z]+)|all of them|them all|them|all (?:the|of the) [a-z]+)(?P<回二> back)?(?: to (?:him|her|them|[A-Z][a-z]+))?(?P<尾>[^.\\d]*)\\.', 句們[i])
        原主 = 件['誰'] if 借 else 件['主'] if 件['主'] not in ('He', 'She') else next(iter(re.findall(_人, ' '.join(句們[:i - 1]))[-1:]), '')
        if 還 and (給 := re.search(' to ([A-Z][a-z]+)', 句們[i])) and 原主 and (給[1] != 原主):
            continue
        if not 還 or (還['動'].startswith('g') and (not (還['回'] or 還['回二']))):
            continue
        if 還['半']:
            if int(幾) % 2:
                continue
            幾 = str(int(幾) // 2)
        人 = f" to {件['誰']}" if 借 else ''
        句們[i] = f"{還['頭']}{(' back' if 還['動'].startswith('g') else '')} {幾} {物}{人}{還['尾']}."
        return ' '.join(句們)
    return 題

def 一部分的說法(題: str) -> str:
    題 = re.sub('\\b([Hh]ow many [a-z ]+?) is (?:that|this)(?: (in all|in total|altogether|together))\\?$', '\\1 are there \\2?', 題)
    題 = re.sub('(?:^|(?<=[.!?] ))Only (?=\\d+ of )', '', 題)
    題 = re.sub('(?:^|(?<=[.!?] ))Except for (?P<n>\\d+)(?: of them)?, all (?:of )?the (?P<物>[a-z]+) (?=[a-z]+)', 'All but \\g<n> of the \\g<物> ', 題)
    題 = re.sub('(?:^|(?<=[.!?] ))All (?:of )?the (?P<物>[a-z]+) (?:except|but) (?:for )?(?P<n>\\d+)(?: of them)? (?=[a-z]+)', 'All but \\g<n> of the \\g<物> ', 題)
    if (問 := re.search('\\bHow many of them (?:stayed|remained|stay|remain)\\?$', 題)) and len((物 := {*re.findall('\\bThere (?:are|were) \\d+ (?:[a-z]+ )??([a-z]+s|people|children|fish|geese|sheep)\\b', 題)})) == 1:
        題 = f'{題[:問.start()]}How many {物.pop()} are left?'
    return 題

def 先做後做(題: str) -> str:
    題 = _接著又做(題)
    題 = re.sub(f'(?:^|(?<=[.!?] ))(?:Once|As soon as|When) (?=(?:{_人}|he|she|they) [a-z]+ [^.]*?, (?:{_人}|he|she|they) will (?:still )?have \\d)', 'If ', 題)
    句們 = 題文正規.切句(題)
    原們 = [*句們]
    for i, 句 in enumerate(句們[:-1]):
        if (m := re.fullmatch(f'After (?P<做>[a-z]+ing) (?P<n>\\d+) (?P<物>[a-z]+)(?P<後>[^,\\d]*), (?P<誰>{_人}|he|she|they) (?P<動>[a-z]+) (?P<尾>(?:another )?\\d+ (?:more |other )?(?P=物)[^\\d]*\\.)', 句)) and _原(m['做']) and (_原(m['做']) == _原(m['動'])):
            句們[i] = f"{_大(m['誰'])} {m['動']} {m['n']} {m['物']}{m['後']}. Then {m['誰']} {m['動']} {m['尾']}"
        elif i and (m := re.fullmatch('After (?P<做>[a-z]+ing)(?P<中>[^,]*\\d[^,]*), (?P<剩>(?:only )?\\d+ [a-z]+ (?:remain(?:s|ed)?|(?:is|are|was|were) left)[^,]*\\.)', 句)) and _原(m['做']) and (前 := re.match(f'(?P<誰>{_人}|The [a-z]+) (?:had|has|have|bought|got|made)\\b', 句們[i - 1])) and (前['誰'] not in ('There', 'Each', 'Every')):
            句們[i] = f"{前['誰']} {__import__('詞形').動詞變化(_原(m['做']))['過']}{m['中']}. {_大(m['剩'])}"
        elif i and (m := re.fullmatch(f'(?P<頭>(?:{_人}|He|She|They) (?P<動>[a-z]+) \\d+) of them(?P<時>(?: just)? (?:today|this [a-z]+))\\.', 句)) and (前 := re.fullmatch('[A-Za-z ]+ ha(?:s|ve) \\d+ (?P<物>[a-z]+)(?: now)?\\.', 句們[i - 1])) and re.search('\\b(?:yesterday|at first|before (?:that|today)|last [a-z]+)\\?$', 句們[-1]) and (__import__('文法部件').動型(_原(m['動']) or m['動'])[0] in ('拿到', '做出', '用錢換進來')):
            句們[i] = f"{m['頭']} {前['物']}{m['時']}."
    句們 = 題文正規.切句(' '.join(句們))
    if len(句們) == 3 and (先 := re.fullmatch(f'(?P<誰>{_人}) (?P<動>[a-z]+) (?P<n>\\d+) (?P<物>[a-z]+)\\.', 句們[0])) and (後 := re.fullmatch(f"(?:Then|After that,|Later,?|Later that day,?) (?:{先['誰']}|he|she|they) {先['動']} (?:another )?(?P<n>\\d+) (?:more )?{先['物']}\\.", 句們[1])) and re.fullmatch(f"How many (?:(?:more|additional|extra) {先['物']} did (?:{先['誰']}|he|she|they) {_原(先['動'])}|{先['物']} did (?:{先['誰']}|he|she|they) {_原(先['動'])} (?:after that|later|the second time))\\?", 句們[2]):
        return f"{先['誰']} {先['動']} {先['n']} {先['物']} on Monday. {先['誰']} {先['動']} {後['n']} {先['物']} on Tuesday. How many {先['物']} did {先['誰']} {_原(先['動'])} on Tuesday?"
    return ' '.join(句們) if len(句們) != len(原們) or 句們 != 原們 else 題
_說倍 = {'double': 'twice', 'triple': '3 times'}

def _再給另一個(m) -> str:
    頭 = _大(m['頭'])
    多 = f"{m['差']} {m['物']} {m['介']} {m['乙']} than {m['介']} {m['甲']}" if ' ' in m['差'] and m['差'][0].isdigit() and ('times' not in m['差']) else f"{m['差']} as many {m['物']} {m['介']} {m['乙']} as {m['介']} {m['甲']}"
    return f"{頭} {m['n']} {m['物']} {m['介']} {m['甲']}. {頭} {多}."

def 指前一句那個(題: str) -> str:
    題 = re.sub('(?<=\\bcosts) the same as (?=(?:an?|the) )', ' as much as ', 題)
    題 = re.sub('\\b(half|twice|(?:\\w+) times) that many (?=[a-z]+ ones\\b)', '\\1 as many ', 題)
    題 = re.sub('(?P<甲>The [a-z]+ [a-z]+) is (?P<n>\\d+ [a-z]+) (?P<長>long|tall|wide|high)\\. (?P<乙>The [a-z]+ [a-z]+) is (?P<倍>half|twice|double|triple|\\d+ times) that (?:length|height|width)\\.', lambda m: f"{m['甲']} is {m['n']} {m['長']}. {m['乙']} is {_說倍.get(m['倍'], m['倍'])} as {m['長']} as t{m['甲'][1:]}.", 題)
    題 = re.sub(f'(?P<頭>(?:{_人}|[Hh]e|[Ss]he) [a-z]+) (?P<n>\\d+) (?P<物>[a-z]+) (?P<介>to|for) (?P<甲>(?:his|her|their|the) [a-z]+|{_人}),? and (?P<差>\\d+ (?:more|fewer)|half|twice|\\w+ times) (?:than that|that many|as many) (?P=介) (?P<乙>(?:his|her|their|the) [a-z]+|{_人})\\.', _再給另一個, 題)
    句們 = 題文正規.切句(題)
    for i in range(1, len(句們) - 1):
        前 = re.fullmatch(f'(?P<誰>{_人}) (?P<做>[a-z]+) \\$?\\d[\\d.]*(?: (?P<物>[a-z]+))?[^,\\d]*\\.', 句們[i - 1])
        後 = re.match(f'(?P<誰>{_人}) (?P<做>[a-z]+) (?P<尾>.+)\\.$', 句們[i])
        if not 前 or not 後 or 前['誰'] == 後['誰'] or (前['做'] != 後['做']):
            continue
        尾 = 後['尾']
        倍 = '(?P<倍>half|twice|double|triple|(?:two|three|four|five|six|ten|\\d+) times)'
        一樣 = f"as many {前['物']} as {前['誰']}" if 前['物'] and '$' not in 句們[i - 1] else f"as much as {前['誰']}"
        尾 = re.sub(f'(?P<前>^|^\\d+ (?:more|fewer|less)(?: [a-z]+)? than ){倍} (?:that|this)(?: (?:distance|length|time))$', lambda m: f"{m['前']}{_說倍.get(m['倍'], m['倍'])} {一樣}", 尾)
        尾 = re.sub(f"^(double|twice|triple) the {前['物']}$", lambda m: f'{_說倍.get(m[1], m[1])} {一樣}', 尾) if 前['物'] else 尾
        尾 = re.sub('^(?:the|that) same distance$|^that distance$', f"as far as {前['誰']}", 尾)
        if 尾 != 後['尾']:
            句們[i] = f"{後['誰']} {後['做']} {尾}."
            題 = ' '.join(句們)
    return 題

def 省略的比較(題: str) -> str:
    小 = lambda w: re.sub('^(?:the|each|one|every) ', lambda m: m[0].lower() if m[0].lower() == 'the ' else 'an ' if w[m.end()] in 'aeiou' else 'a ', w[0].lower() + w[1:], flags=re.I)
    from 概念.一格比一格 import 量什麼
    新 = _價倍.sub(lambda m: m[0] if m['甲'].lower().split()[1:] == m['乙'].lower().split()[1:] or 量什麼(m['乙'].split()[-1:]) else f"{m['甲']} costs {m['價']}. {_大(m['乙'])} costs {m['倍']} as much as {小(m['甲'])}", 題)
    新 = _價錢倍.sub(lambda m: f"{(_大(m['甲']) if m[0][0] == 'T' else m['甲'])} costs {m['倍']} as much as {m['乙']}", 新)
    新 = _又給.sub(lambda m: f"{m['前']} {m[0][len(m['前']) + 1:].split()[0]} {m['尾']}" if __import__('文法部件').動型(_原(m['動']) or m['動'])[0] in ('交出去', '用錢換出去') else m[0], 新)
    新 = re.sub('(?<!\\btimes )(?<!\\btwice )(?<!\\bhalf )(?<!\\bthrice )(?<!\\d )\\bas many (?P<物>[a-z]+) as (?=(?:[A-Z][a-z]+|(?:the|his|her|their) [a-z]+)\\.)', 'the same number of \\g<物> as ', 新) if re.search('\\b(?:gave|sold|sent|lent|gives|sells|sends|lends)\\b', 新) else 新
    新 = _串價.sub(lambda m: m['頭'] + re.sub('(?<=[a-z]) (?=\\$)', f" {m['動']} ", m['串']) if ' are $' not in m['串'] else m[0], 新)
    新 = re.sub(f'(?P<前>\\b(?:as (?:many|much|[a-z]+) (?:[a-z]+ )?as|(?:more|fewer|less) (?:[a-z]+ )?than) {_人}),? and (?=(?:{_人}) [a-z]+ (?:half|twice|double|\\d+|[a-z]+ times) (?:times |more |fewer |less |as )*)', '\\g<前>. ', 新)
    新 = _就是倍.sub(lambda m: f"{m['前']}. {m['誰']} {m['動']} {m['倍']}", 新)
    return _補省略的than(新)
_省than問 = re.compile('(?i)^how many (?:more|fewer) [a-z]+ (?:are|were) (?P<介>on|in|at) (?P<甲>the [a-z]+ (?P<名>[a-z]+))\\?$')

def _補省略的than(題: str) -> str:
    句們 = 題文正規.切句(題)
    if len(句們) != 3 or not (q := _省than問.match(句們[-1])):
        return 題
    甲, 名 = (q['甲'].lower(), q['名'].lower())
    們 = list(dict.fromkeys((m[0].lower() for s in 句們[:-1] for m in re.finditer(f'(?i)\\bthe [a-z]+ {re.escape(名)}\\b', s))))
    if len(們) != 2 or 甲 not in 們:
        return 題
    乙 = next((x for x in 們 if x != 甲))
    return ' '.join([*句們[:-1], f"{句們[-1][:-1]} than {q['介'].lower()} {乙}?"])
_均量 = '(?:(?:new|updated|resulting|overall) )?(?:average|mean)(?: (?:weight|mass|age|score|height|length|price|number of [a-z]+|mark|grade))?'
_幾個均 = [re.compile(f'(?i)\\b{_均量} (?:of|for|over) (?:the |an initial )?(?P<個>\\d+|[a-z]+) (?P<物>[a-z]+) (?:is|was) '), re.compile(f'(?i)^(?:A group of )?(?P<個>\\d+|[a-z]+) (?P<物>[a-z]+) (?:have|has|had|contain|weigh) an? {_均量} ')]
_說動 = {'weighing': 'weighs', 'containing': 'contains', 'holding': 'holds', 'scoring': 'scored', 'with': 'has', 'aged': 'is'}
_多來 = re.compile('^(?:An?|Another|One more) (?:(?P<哪>[a-z]+) )?(?P<物>[a-z]+) (?:(?:that|who) (?P<動>weighs|is|contains|holds|has|scored) |(?P<動二>weighing|containing|holding|scoring|with|aged) )(?P<量>[^.,]*?\\d[^.,]*?) (?:is|was) added\\.$|^(?:An?|Another|One more) (?:(?P<哪二>[a-z]+) )?(?P<物二>[a-z]+) (?:that|who) (?P<動三>weighs|is|contains|holds|has|scored) (?P<量二>[^.,]*?\\d[^.,]*?),? (?:joins?|joined)(?: them| the group)?\\.$')
_新的 = re.compile('^(?:A new|Another|One more) (?P<物>[a-z]+) (?P<動>weighs|is|contains|holds|has|scored) (?P<量>[^.,]*?\\d[^.,]*?)\\.$')
_幾個列 = '\\d+(?:\\.\\d+)?(?:, \\d+(?:\\.\\d+)?)*,? and \\d+(?:\\.\\d+)?'
_少去 = re.compile('^(?:One|An?) (?P<物>[a-z]+) (?:(?:that|who) (?P<動>weighs|is|contains|holds|has|scored) |(?P<動二>weighing|containing|holding|scoring|with|aged) )(?P<量>[^.,]*?\\d[^.,]*?) (?:(?:is|was) (?:removed|taken (?:away|out))|leaves|left)\\.$')
_加了以後 = re.compile(f'(?i)^(?:(?:Including|With) (?:a|the|another) (?P<哪>[a-z]+ )?(?P<物>[a-z]+)|(?:After|When) (?:a|the|another) (?P<哪二>[a-z]+ )?(?P<物二>[a-z]+) (?:is added|joins|joined|was added)), (?P<什麼>the {_均量})(?: of the \\d+ [a-z]+)? (?:is|was|becomes|became|rises to|drops to) (?P<均>[^.]+)\\.$')

def 平均那幾個(題: str) -> str:
    import 拔問
    import 數詞
    import 詞形
    命 = '|'.join(拔問.命令詞())
    字 = 數詞.整數詞(百=False, 打=False)
    幾 = lambda w: int(w) if w.isdigit() else 字.get(w.lower(), 0)
    有幾個 = lambda 列: len(re.findall('\\d+(?:\\.\\d+)?', 列))
    if (m := re.fullmatch(f'(?i)(?:{命}|What is) the (?P<均>average|mean) of (?P<幾>\\d+|[a-z]+) [a-z ]+: (?P<列>{_幾個列})[.?]', 題.strip())):
        return f"What is the {m['均']} of {m['列']}?" if 幾(m['幾']) == 有幾個(m['列']) else 題
    題 = re.sub('(?i)\\b((?:average|mean) of )an initial (?=[a-z]+ [a-z]+ (?:is|was) )', '\\1', 題)
    題 = re.sub(f'(?i)\\bInclude the value (\\d+(?:\\.\\d+)?) as an? ([a-z]+) (?:observation|value|number),? and (?:{命}) the (?:updated|new) (mean|average)\\.$', 'A \\2 number is \\1. What is the new \\3?', 題)
    if (m := re.search('(?i)\\bthe (?P<均>mean|average) over (?P<幾>\\d+|[a-z]+) (?P<物>[a-z]+s) (?P<是>is|was) (?P<甲>\\d+(?:\\.\\d+)?),? (?:but|and|while) the (?:mean|average) over the first (?P<前>\\d+|[a-z]+)(?: (?P=物))?(?: alone)? (?:is|was) (?P<乙>\\d+(?:\\.\\d+)?)\\.', 題)):
        題 = f"{題[:m.start()]}The {m['均']} of {m['幾']} {m['物']} {m['是']} {m['甲']}. The {m['均']} of the first {m['前']} {m['物']} {m['是']} {m['乙']}.{題[m.end():]}"
        一 = 詞形.幹(m['物']) or m['物']
        題 = re.sub(f"(?i)\\b(?:{命}|what (?:is|was)) (?:the|his|her|[A-Z][a-z]+'s)(?: student's)? score on {一} (\\d+|[a-z]+)[.?]", lambda k: f'What is the score of the {數詞.第幾字[幾(k[1])]} {一}?' if 0 < 幾(k[1]) < 20 else k[0], 題)
    題 = re.sub(f'\\bTwo (?:equally sized |equal )?(?P<群>[a-z]+) of (?P<個>\\d+) (?P<物>[a-z]+)(?: each)? have (?P<均>average|mean) (?P<量>[a-z]+)s of (?P<甲>\\d+(?:\\.\\d+)?) and (?P<乙>\\d+(?:\\.\\d+)?)(?:,? respectively)?\\. What is the (?:average|mean)(?: (?P=量))? (?:across|of|for) (?:both|the two) (?P=群)(?: combined)?\\?', lambda m: f"The {m['均']} {m['量']} of {m['個']} {m['物']} is {m['甲']}. The {m['均']} {m['量']} of another {m['個']} {m['物']} is {m['乙']}. What is the {m['均']} {m['量']} of all {2 * int(m['個'])} {m['物']}?", 題)
    if (列 := re.findall(_幾個列, 題)) and len(列) == 1 and (m := re.search('(?i)\\b(?:average|mean) of (?:the|these|those|all|all the|all of the) (?P<幾>\\d+|[a-z]+) (?P<物>[a-z]+)\\?$', 題)) and (幾(m['幾']) == 有幾個(列[0])):
        題 = 題[:m.start('幾')] + 題[m.end('幾') + 1:]
        題 = re.sub(f"(?:[A-Z][a-z]+|(?:A|The) [a-z]+) (?:receives?|received|gets|got|has|had|earns|earned) {m['物']} of (?={re.escape(列[0])})", f"The {m['物']} are ", 題)
    return 題

def 平均多一個(題: str) -> str:
    import 數詞
    from 語形.構詞 import 複數
    if not re.search('(?i)\\b(?:average|mean)\\b', 題):
        return 題
    *前們, 問 = 題文正規.切句(題) or ['']
    有 = [(k, m) for k, s in enumerate(前們) for 式 in _幾個均 if (m := 式.search(s))]
    字 = 數詞.整數詞(百=False, 打=False)
    if not 有 or not (個 := (int(有[0][1]['個']) if 有[0][1]['個'].isdigit() else 字.get(有[0][1]['個'].lower(), 0))) or 個 + 1 >= len(數詞.第幾字):
        return 題
    k, 物 = (有[0][0], 有[0][1]['物'].lower())
    序, 是它 = (數詞.第幾字[個 + 1], lambda x: 複數(x.lower()) == 物 or x.lower() == 物)
    哪個對 = lambda w: not w or w.strip().lower() in (序, 'new', 'another', 'further')
    出 = list(前們)
    前們 = [re.sub('^(An?|Another) ([a-z]+ )?([a-z]+) (joins|joined),? and the ', 'When a \\2\\3 joins, the ', x) for x in 前們]
    for i in range(k + 1, len(前們)):
        if (m := _多來.match(前們[i])) and 是它(m['物'] or m['物二']) and 哪個對(m['哪'] or m['哪二']):
            動 = m['動'] or m['動三'] or _說動[m['動二']]
            出[i] = f"{('An' if 序[0] in 'aeiou' else 'A')} {序} {m['物'] or m['物二']} {動} {m['量'] or m['量二']}."
            問 = re.sub(f'(?i)\\bthe new ({_均量})(?= of the \\d| \\?|\\?)', f'the \\1 of the {個 + 1} {物}', 問) if ' of ' not in 問 else re.sub(f'(?i)\\ball (?:\\d+|[a-z]+) {物}', f'the {個 + 1} {物}', 問)
        elif (m := _新的.match(前們[i])) and 是它(m['物']):
            出[i] = f"{('An' if 序[0] in 'aeiou' else 'A')} {序} {m['物']} {m['動']} {m['量']}."
            問 = re.sub(f'(?i)\\ball (?:\\d+|[a-z]+) {物}', f'the {個 + 1} {物}', 問)
        elif (m := _加了以後.match(前們[i])) and 是它(m['物'] or m['物二']) and 哪個對(m['哪'] or m['哪二']):
            出[i] = f"With {('an' if 序[0] in 'aeiou' else 'a')} {序} {m['物'] or m['物二']}, {m['什麼']} becomes {m['均']}."
            問 = re.sub(f"(?i)\\bthe new (?={m['物'] or m['物二']}\\b)", f'the {序} ', 問)
        elif 個 > 2 and (m := _少去.match(前們[i])) and 是它(m['物']):
            出[i] = f"One {m['物']} {m['動'] or _說動[m['動二']]} {m['量']}."
            問 = re.sub(f"(?i)\\bper remaining {m['物']}", f'of the other {個 - 1} {物}', re.sub(f'(?i)\\bthe (?:remaining|other|{個 - 1}|remaining {個 - 1}) {物}', f'the other {個 - 1} {物}', 問))
        else:
            return 題
    return ' '.join([*出, 問]) if 出 != 前們 else 題
_格式句 = re.compile('(?i)^(?:Give|Write|Express|State|Report|Round|Show|Enter|Put)\\b[^.?]*\\b(?:answer|result|work|number|percentage|decimal|fraction|percent|digits|steps)\\b[^?]*\\.$')
_格式尾 = re.compile('(?i),? (?:(?:expressed|written|given|rounded|stated) (?:as|to|in)|as) (?:an? |the )?(?:whole number|decimal|fraction|nearest [a-z]+|simplest form|lowest terms|(?:one|two|three|\\d) decimal places?)(?: (?:rounded )?to (?:the nearest [a-z]+|(?:one|two|three|\\d) decimal places?))?(?=[.?]$)')

def 作答格式(題: str) -> str:
    *前們, 末 = 題文正規.切句(題) or ['']
    幾趴 = lambda x: re.search('(?i)\\bpercent', x)
    while 前們 and 前們[-1].endswith('?') and _格式句.match(末) and (not 幾趴(末) or 幾趴(前們[-1])):
        末 = 前們.pop()
    if 前們 and 前們[-1].endswith('?') and _格式句.match(末) and 幾趴(末):
        末 = 前們.pop()[:-1] + ', expressed as a percentage?'
    去尾 = _格式尾.sub('', 末)
    if 去尾 != 末 and (答案規格.反推取捨(末) or re.fullmatch('(?i)what (?:is|are) (?:\\$?\\d[\\d,.]*|(?:this|that|the) number)\\?', 去尾)):
        return ' '.join([*前們, 末])
    return ' '.join([*前們, 去尾])

def 剩的那幾個是什麼(題: str) -> str:
    import 詞形
    *前們, 問 = 題文正規.切句(題) or ['']
    if (m := re.match("(What (?:percentage|percent|fraction)) (?=(?:do not |did not |don't |didn't )?[a-z]+)(?!of |is |was |are |were |does |did |do (?!not))", 問)) and (們 := re.findall('\\b\\d+ (?:out )?of (?:the )?\\d+ ([a-z]+)\\b', ' '.join(前們))) and (len(們) == 1):
        return ' '.join([*前們, f'{m[1]} of the {們[0]} {問[m.end():]}'])
    if len(前們) < 2:
        return 題
    首 = re.match('(?:There (?:are|were)|[A-Z][A-Za-z ]*? (?:has|had|have)) (?:\\d[\\d,]*) ([a-z]+s|people|children|fish|sheep)(?: available| in (?:the|a) [a-z]+| (?:for|on) sale)?\\.$', 前們[0])
    if not 首:
        return 題
    物, 份 = (首[1], '(?:[Hh]alf|\\d+/\\d+|\\d+(?:\\.\\d+)?(?:%| percent)|\\d+|(?:[Aa]|[Oo]ne|[Tt]wo|[Tt]hree) (?:thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?))')
    是動 = lambda w: (d := 詞形.查動詞(w)) and d.get('原形') != w and (w not in ('left',))
    式 = re.compile(f'(?:(?<=^)|(?<=, and )|(?<= and )|(?<=, ))({份}) ((?:are|were) ([a-z]+))(?= (?:online|at|in|on|by|to|from|during|before|after)\\b)')
    新 = [前們[0], *(式.sub(lambda m: f'{m[1]} of the {物} {m[2]}' if 是動(m[3]) else m[0], x) for x in 前們[1:])]
    return ' '.join([*新, 問]) if 新 != 前們 else 題
_掙 = re.compile(f'^(?P<誰>{_誰}) (?:earns?|makes|is paid|earned) (?P<錢>\\$?\\d[\\d,]*(?:\\.\\d+)?(?: dollars?)?) (?:per|a|an|each|every) (?P<期>hour|day|week|month|year)(?P<又>(?:, and|,| and) (?:then )?.+)?\\.$')
_調薪 = re.compile('^(?:(?P<誰>[A-Za-z]+(?: [a-z]+)?) )?(?:then )?(?:receives?|received|gets?|got|is given|was given|takes?|took) an? (?P<成>\\d+(?:\\.\\d+)?(?:%| percent)) (?:(?:pay|salary|wage) )?(?P<向>raise|increase|cut|decrease|reduction)\\.$')

def 加薪(題: str) -> str:
    *前們, 問 = 題文正規.切句(題) or ['']
    if not 前們 or not (甲 := _掙.match(前們[0])):
        return 題
    後們 = [*([re.sub('^(?:, and|,| and) ', '', 甲['又']) + '.'] if 甲['又'] else []), *前們[1:]]
    if len(後們) != 1 or not (乙 := _調薪.match(後們[0])) or (not re.match(f"(?i)(?:what (?:is|will be|was) (?:(?:the|his|her|their) |the [a-z]+'s |[A-Z][a-z]+'s )new (?:{甲['期']}ly |daily )?(?:salary|pay|wage|earnings|rate)|how much (?:does|will|do) (?:he|she|they|the [a-z]+|[A-Z][a-z]+) (?:now )?(?:earn|make)\\b.*\\b(?:now|after|{甲['期']}))", 問)) or re.search('\\d|\\b(?:more|extra|total)\\b', 問):
        return 題
    return f"The salary is {甲['錢']}. The salary {('increases' if 乙['向'] in ('raise', 'increase') else 'decreases')} by {乙['成']}. What is the new salary?"

def 值幾個那麼多(題: str) -> str:
    import 單位換算
    import 文法部件
    換過份量 = False

    def 換(m):
        if m['物'].lower() in ('dollars', 'dollar'):
            return f"${m['幾']} worth of {m['什麼']}"
        一個 = m['物'].rstrip('s')
        nonlocal 換過份量
        if 單位換算.單位(m['物']) or '時間' in 文法部件.型別(一個) or '錢' in 文法部件.型別(一個):
            return m[0]
        換過份量 = True
        return f"{m['幾']} {m['物']}"
    新 = re.sub("\\b(?P<幾>\\d[\\d,.]*) (?P<物>[a-z]+s)['’] worth of (?P<什麼>(?:[a-z]+ (?:tools|supplies|goods|materials|items|equipment|products|wax|dough|clay|paint|paper|cloth|fabric|wood)\\b)|[a-z]+)", 換, 題)
    if not 換過份量:
        return 新
    *前們, 問 = 題文正規.切句(新) or ['']
    問 = re.sub('^(?:What is the (?:total )?number of|How many) ([a-z]+) (?:that )?can be [a-z]+(?: (?:from|with|out of|using) [a-z ]+?)?(?: (?:altogether|in all|in total|together))?\\?$', 'How many \\1 are there in total?', 問)
    return ' '.join([*前們, 問])

def 一個多重(題: str) -> str:
    import 單位換算
    import 詞形
    *前們, 問 = 題文正規.切句(題) or ['']
    m = re.match('How many (?P<幾>\\d+(?:\\.\\d+)?)-(?P<單>[a-z]+) (?P<物>[a-z]+s)\\b(?P<後>.*)$', 問)
    u = 單位換算.單位(m['單']) if m else None
    if not u or not u.dim.startswith('重') or f"-{m['單']} {m['物']}" in ' '.join(前們) or re.search(f"\\b(?:each|every) {詞形.幹(m['物']) or m['物']}\\b", ' '.join(前們), re.I):
        return 題
    return ' '.join([*前們, f"Each {詞形.幹(m['物']) or m['物']} weighs {m['幾']} {m['單']}s.", f"How many {m['物']}{m['後']}"])

def 剪下一串(題: str) -> str:
    import 單位換算
    句們 = 題文正規.切句(題) or ['']
    量 = '\\d+(?:\\.\\d+)? [a-z]+'
    出 = []
    for 句 in 句們:
        m = re.match(f'(?P<頭>.*?\\b(?:cuts?|saws?|sawed|snips?|snipped|trims?|trimmed) off )(?:(?:lengths|pieces|strips|sections|segments) of )?(?P<列>{量}(?:, {量})*,? and {量})\\.$', 句) or re.match(f'(?P<列>{量}(?:, {量})*,? and {量})(?P<尾> (?:are|were) (?:cut|sawed|snipped|trimmed) off)\\.$', re.sub('^(?:Lengths|Pieces|Strips|Sections|Segments) of ', '', 句))
        們 = re.findall(量, m['列']) if m else []
        if not 們 or len({x.split()[1].rstrip('s') for x in 們}) != 1 or (not 單位換算.單位(們[0].split()[1])):
            出.append(句)
            continue
        if (有 := re.match(f'(?P<誰>{_誰}) (?:has|had) an? (?P<長>\\d+(?:\\.\\d+)?)-(?P<單>[a-z]+) (?P<物>[a-z]+) and (?P<剪>[a-z]+ off )$', m['頭'] if '頭' in m.re.groupindex else '')):
            出.append(f"A {有['物']} is {有['長']} {有['單']}s long.".replace(' foots ', ' feet '))
            出 += [f"{有['誰']} {有['剪']}{x}." if i == 0 else f"He {有['剪']}{x}." for i, x in enumerate(們)]
            continue
        頭, 尾 = (m['頭'], '') if '頭' in m.re.groupindex else ('', m['尾'])
        後 = re.sub('^.* and (?=[a-z]+ off $)', 'She ' if re.match('She\\b', 頭) else 'He ', 頭) if 頭 else ''
        出 += [f'{(頭 if i == 0 else 後)}{x}{尾}.' for i, x in enumerate(們)]
    return ' '.join(出)

def 幾分寫數字(題: str) -> str:
    import 數詞
    子 = {w: n for w, n in 數詞.個.items() if 0 < n < 10}
    式 = f"\\b({'|'.join(子)})[ -]({'|'.join(sorted(數詞.分母字, key=len, reverse=True))})(?= of (?:the|his|her|its|their|them|it|these|those|an?)\\b)"
    題 = re.sub('(?<![\\d.$])0?\\.(\\d\\d?)(?= of (?:the|his|her|its|their|an?) )', lambda m: f"{int(m[1].ljust(2, '0'))}%", 題)
    題 = re.sub(式, lambda m: f'{子[m[1].lower()]}/{數詞.分母字[m[2].lower()]}', 題, flags=re.I)
    if re.search('(?i)\\b(?:coins?|dimes?|nickels?|penn(?:y|ies)|cents?|dollars?|money|change)\\b|\\$', 題):
        return 題
    return re.sub(f"(?i)(?<=[a-z] )(?<!\\band )({'|'.join(子)})[ -]({'|'.join(sorted((w for w in 數詞.分母字 if w.endswith('s')), key=len, reverse=True))})(?=\\.)", lambda m: f'{子[m[1].lower()]}/{數詞.分母字[m[2].lower()]} of them' if 子[m[1].lower()] < 數詞.分母字[m[2].lower()] and len(re.findall(f'(?i)\\b{m[2][:-1]}', 題)) == 1 else m[0], 題)

def 找回來(題: str) -> str:
    import 題文正規
    import 詞形
    from 移轉字 import 字
    原 = lambda w: 詞形.動詞原形(w) or w
    題 = re.sub('\\b(?:Of|Out of) the (?P<多>\\d+(?: [a-z]+)?) that (?P<怎>(?:are|were|go|went) [a-z]+), (?P<少>\\d+) (?=are|were|have)', '\\g<多> \\g<怎>. \\g<少> of them ', 題)
    *身, 問 = 題文正規.切句(題) or ['']
    出, 丟過 = ([], False)
    if any((原(w) in 對[0] for w in re.findall('[a-z]+', 問) for 對 in _丟找對())) or ' missing' in 問:
        return 題
    for 句 in 身:
        if 丟過:
            句 = re.sub('(?<=\\d) of (?:the|those|these) (?:lost|missing|stolen|misplaced)(?: [a-z]+)?(?= (?:are|is|was|were|have|has|turn|come|came)\\b)', ' of them', 句)
        m = re.fullmatch('(?P<前>(?:[A-Z][a-z]+,? )?\\d+(?: of (?:them|those|the [a-z]+)| [a-z]+)? (?:are|were|is|was)) (?P<動>[a-z]+)(?: again| later| and (?:put|brought|given|returned) back)?\\.', 句)
        if m and 丟過 and (原(m['動']) in 字['找到']):
            句 = f"{m['前']} brought back."
        elif 丟過 and (回 := re.fullmatch('(?P<前>(?:[A-Z][a-z]+,? )?\\d+(?: of (?:them|those|the [a-z]+)| [a-z]+)?) (?:have |had )?(?:come|came) back(?: again| later)?\\.', 句)):
            句 = f"{回['前']} are brought back."
        丟過 = 丟過 or (bool(m) and any((原(m['動']) in 對[0] for 對 in _丟找對()))) or bool(re.search('\\b(?:missing|stolen)\\b', 句)) or any((原(w) in 對[0] for w in re.findall('\\b([a-z]+) (?=\\d)', 句) for 對 in _丟找對()))
        出.append(句)
    return ' '.join([*出, 問]) if 出 != 身 else 題

def _丟找對() -> list:
    from 移轉字 import 字
    return [對 for v in 字.values() if isinstance(v, list) for 對 in v if isinstance(對, list) and len(對) == 2 and set(對[1]) & set(字['找到'])]

def 做事的人(題: str) -> str:
    import 題文正規
    import 詞形
    from 詞網帳 import wn
    *身, 問 = 題文正規.切句(題) or ['']
    if not (m := re.fullmatch('How many (?P<物>[a-z]+) (?P<是>are|were) (?P<不>not )?(?P<人>[a-z]+s)\\?', 問)):
        return 題
    人, 字們 = (詞形.單(m['人']), [w for 句 in 身 for w in re.findall('[a-z]+', 句)])
    if 人 == m['人'] or {人, m['人']} & {*字們}:
        return 題
    來自 = {r.name().lower() for x in wn.synsets(人, 'n') if any((h.name() == 'person.n.01' for 路 in x.hypernym_paths() for h in 路)) for l in x.lemmas() if l.name().lower() == 人 for r in l.derivationally_related_forms() if r.synset().pos() == 'v'}
    動們 = {原 for w in 字們 if (原 := (詞形.動詞原形(w) or w)) in 來自}
    if len(動們) != 1:
        return 題
    做, 動 = ('did' if m['是'] == 'were' else 'do', 動們.pop())
    尾 = next((k[2] for 句 in 身 for k in re.finditer('\\b([a-z]+)((?: (?:in|at|on|to|for) (?:an?|the) [a-z]+)?)\\.$', 句) if (詞形.動詞原形(k[1]) or k[1]) == 動), '')
    return ' '.join([*身, f"How many {m['物']} {做} not {動}{尾}?" if m['不'] else f"How many {m['物']} {動}{尾}?"])

def 比較的另一邊(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    if 接基本行.中文題(題) or not re.search('(?i)\\b(?:more|fewer|less)\\b', 題):
        return 題
    句們 = 題文正規.切句(題)
    新 = list(句們)

    def 看(句: str):
        行 = list(接基本行.基本行(句))
        動們, 詞 = (語.取欄(行, '動'), {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(行, 種)})
        if len(動們) != 1 or 動們[0]['情形'] == '沒做':
            return None
        動, 角 = (動們[0], [r for r in 語.取欄(行, '角') if r['號'] == 動們[0]['號']])
        位 = {色: [詞[r['誰']] for r in 角 if r['角色'] == 色 and r['誰'] in 詞] for 色 in ('主', '受')}
        數 = {n['跟']: n for n in 語.取欄(行, '數') if n['值'].isdigit()}
        return {'動': 動['原形'], '後': 句[int(動['位']) + len(動['原字']):].strip(' .'), '主': 位['主'], '受': 位['受'], '數': 數, '修': 語.取欄(行, '修'), '比': any((r['角色'] == '比' for r in 角))}
    for i, 句 in enumerate(句們[:-1]):
        if ' than ' in 句:
            頭, _, 尾 = 句.rstrip('.').partition(' than ')
            m = re.fullmatch('(?P<誰>[A-Z][a-z]+|she|he|they) (?P<動>[a-z]+) (?P<物>[a-z]+(?: [a-z]+)?)|(?:the )?(?:number of )?(?P<物二>[a-z]+(?: [a-z]+)?) (?P<誰二>[A-Z][a-z]+|she|he|they) (?P<動二>[a-z]+)', 尾)
            if m:
                誰, 動, 物 = (m[k] or m[k + '二'] for k in ('誰', '動', '物'))
                主 = 頭.split()[0]
                if re.search(f' {動} ', f' {頭} ') and (誰 == 主 or 誰 == 主.lower() or (誰[:1].islower() and 主[:1].isupper() and (len(re.findall('\\b[A-Z][a-z]+\\b', 頭)) == 1))):
                    新[i] = f'{頭} than {物}.'
            continue
        if not re.search('\\b(?:fewer|less)\\b', 句) or not (這 := 看(句)) or 這['比']:
            continue
        少 = {r['號'] for r in 這['修'] if r['修'].lower() in ('fewer', 'less')}
        是主 = [d for d in 這['主'] if d['號'] in 少 and d['號'] in 這['數']]
        是受 = [d for d in 這['受'] if d['號'] in 少 and d['號'] in 這['數']]
        候 = []
        for 前 in filter(None, map(看, 句們[:i])):
            if 前['動'] != 這['動']:
                continue
            if 是主 and any((d['原形'] == 是主[0]['原形'] and d['號'] in 前['數'] for d in 前['主'])) and 前['後'] and (前['後'] != 這['後']):
                候.append(前['後'])
            elif 是受 and (另 := [d for d in 前['受'] if d['號'] in 前['數']]) and (另[0]['原形'] != 是受[0]['原形']):
                候.append(另[0]['原字'])
        if len(候) == 1 and (not re.search('\\d', 候[0])):
            新[i] = f"{句.rstrip('.')} than {候[0]}."
    return ' '.join(新) if 新 != 句們 else 題

def 昨天就是一開始(題: str) -> str:
    import 英文拆接
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or not re.search('(?i)^how many .*\\bhave (?:left )?yesterday\\?$', 句們[-1]) or re.search('(?i)\\byesterday\\b', ' '.join(句們[:-1])):
        return 題
    有數 = [s for s in 句們[:-1] if re.search('\\d', 英文拆接.大數字(s, 1))]
    現在 = [s for s in 有數 if re.search('(?i)\\bnow\\b', s)]
    if len(現在) != 1 or len(有數) < 2 or (not all((re.search('(?i)\\b(?:today|this morning|this afternoon|this evening)\\b', s) for s in 句們[:-1] if s not in 現在))):
        return 題
    return ' '.join([*句們[:-1], re.sub('(?i) yesterday\\?$', ' at first?', 句們[-1])])
_星期 = ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday')
_隔天 = re.compile(f"(?P<星>\\b(?:{'|'.join(_星期)})\\b)|(?P<前>\\b(?:the day before|the previous day)\\b)|(?P<後>\\b(?:the next day|the following day)\\b)", re.I)

def 前一天是星期幾(題: str) -> str:
    出, 尾, 今 = ([], 0, None)
    for m in _隔天.finditer(題):
        if m['星']:
            今 = _星期.index(m['星'].capitalize())
            continue
        if 今 is None or re.match(" (?!he\\b|she\\b|they\\b|it\\b)(?:the|a|an|his|her|their|[A-Z][a-z]+'s) ", 題[m.end():]):
            continue
        if m['後'] and re.search('^[^.?!]*\\b\\d+ more\\b(?![^.?!]*\\bthan\\b)', 題[m.end():]):
            continue
        if re.search('(?i)\\b(?:each|every) (?:[a-z]+ )?day\\b[^.?!]*$', 題[:m.start()]):
            continue
        天 = _星期[(今 + (1 if m['後'] else -1)) % 7]
        前文 = 題[尾:m.start()]
        前文 = re.sub('(?<= than) (?:he|she|it|they|[A-Z][a-z]+) [a-z]+(?: on)? $', ' ', 前文)
        出.append(re.sub('\\bon $', '', 前文) + ('On ' if m[0][0] == 'T' else 'on ') + 天)
        尾 = m.end()
        今 = _星期.index(天) if m['後'] else 今
    return ''.join(出) + 題[尾:] if 出 else 題
_一共有 = re.compile('^(?:There (?:are|were) (?P<n>\\d[\\d,]*) (?P<物>[a-z]+)(?P<處> (?:in|at|on) [^,.]*?)?(?: in (?:all|total)| altogether)?|The total number of (?P<物二>[a-z]+)(?P<處二> (?:in|at|on|from) [^,.]*?)? (?:is|was) (?P<n二>\\d[\\d,]*)|(?:The )?(?P<處三>[A-Z]?[a-z]+(?: [a-z]+)?) (?:has|had) (?P<n三>\\d[\\d,]*) (?P<物三>[a-z]+)(?: in (?:all|total)| altogether)?)\\.$')

def 一共放前面(題: str) -> str:
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or not (餘 := re.match('^(?P<頭>.*?)(?P<n>\\d[\\d,]*) (?P<物>[a-z]+)\\b(?P<來> (?:from|in|of) (?:the )?[A-Z][a-z]+(?: [a-z]+)?)?(?P<後>.* and the (?:rest|others?)\\b[^\\d]*)$', 句們[0])):
        return 題
    中 = [(i, m) for i, s in enumerate(句們[1:-1], 1) if (m := _一共有.match(s))]
    if len(中) != 1 or len(句們) != 3 or (中[0][1]['物'] or 中[0][1]['物二'] or 中[0][1]['物三']) != 餘['物']:
        return 題
    m, 來, 問 = (中[0][1], 餘['來'] or '', 句們[-1])
    頭 = '' if re.fullmatch('(?:During|Over|In) [a-z ]+?,? ', 餘['頭']) and 餘['頭'].split()[-1].strip(',') not in ' '.join(句們[1:]) else 餘['頭']
    處 = m['處'] or m['處二'] or (m['處三'] and f" in {(m['處三'] if m['處三'][0].isupper() else 'the ' + m['處三'])}") or ''
    if 來 and 來.split()[-1] in 處 and (來.split(None, 1)[1] in 處):
        身, 問, 處 = (f"{頭}{餘['n']} {餘['物']}{餘['後']}", re.sub(f' (?:from|in|of) {re.escape(來.split(None, 1)[1])}(?= )', '', 問), '')
    else:
        身 = 頭 + 句們[0][len(餘['頭']):]
    return f"There are {m['n'] or m['n二'] or m['n三']} {餘['物']}{處}. {身} {re.sub('^About how many', 'How many', 問)}"

def 句首的逗號(題: str) -> str:
    import 句子成分
    題 = re.sub('(?:^|(?<=[.!?] ))(?:At|In|On|During) (?:the|an?|his|her|their) (?:(?:first|second|third|next|last) )?(?!(?:first|second|third|fourth|fifth|next|last|final|previous|following|past|remaining)\\b)[a-z]+(?= \\d+ (?!more\\b)[a-z]+ [a-z]+)', lambda m: m[0] + ',', 題)
    return re.sub(f'(?P<頭>(?:^|(?<=[.!?] ))(?:For|At|In|On|During|After|Before) (?:the|an?|his|her|their) [a-z]+(?: [a-z]+)?) (?P<誰>{_人})(?= (?P<動>[a-z]+))', lambda m: f"{m['頭']}, {m['誰']}" if 句子成分.是人名(m['誰']) and _形(m['動']) else m[0], 題)

def 那幾個人(題: str) -> str:
    import 句子成分
    import 數詞
    import 英文拆接
    題 = re.sub('\\b([Hh]ow much (?:would|will|does|do)) cost ((?!to\\b|if\\b|you\\b|him\\b|her\\b|them\\b)[^?]+)\\?$', '\\1 \\2 cost?', 題)
    句們 = 題文正規.切句(題)
    if (各 := re.search('\\beach (?:of them|one|person|child|friend)\\b', 句們[-1])) and len(句們) == 2 and (身 := re.fullmatch(f'({_人})(?:, {_人})*,? and {_人} each (?:have|has|had) \\d+ [a-z ]+\\.', 句們[0])):
        return ' '.join([句們[0], 句們[-1][:各.start()] + 身[1] + 句們[-1][各.end():]])
    if len(句們) > 2 and (群 := re.search('\\b(?P<助>did|do|will) the (?P<誰>children|kids|friends|siblings) (?P<後>[a-z]+ [^?]*?(?:in all|altogether|in total|together)\\?)$', 句們[-1])) and (not re.search(f"(?i)\\b(?:{群['誰']}|adults?|men|women|parents?|teachers?|mother|father|mom|dad)\\b", ' '.join(句們[:-1]))):
        return ' '.join([*句們[:-1], f"{句們[-1][:群.start()]}{群['助']} they {群['後']}"])
    if len(句們) < 2 or not (m := re.search('(?P<助>\\b(?:did|do|does|will|have|can)) (?:(?:the|all) (?P<n>two|three|four|five|[2-5])|both)(?: (?P<誰>girls|boys|friends|children|kids|people|men|women|brothers|sisters|siblings|students|of them))? (?P<後>[a-z]+[^?]*\\?)$', 句們[-1])):
        return 題
    if not m['誰'] and _原(m['後'].split()[0].rstrip('?')) != m['後'].split()[0].rstrip('?'):
        return 題
    n = 2 if not m['n'] else int(m['n']) if m['n'].isdigit() else 數詞.一到(5)[m['n']]
    人 = {w for s in 句們[:-1] if re.search('\\d', 英文拆接.大數字(s, 1)) for w in re.findall('(?<!\\bMr\\. )\\b[A-Z][a-z]+\\b', s) if 句子成分.是人名(w)}
    if len(人) != n or re.search('\\b(?:each|both)\\b', m['後']):
        return 題
    return ' '.join([*句們[:-1], f"{句們[-1][:m.start('助')]}{('do' if m['助'] == 'does' else m['助'])} they {m['後']}"])

def 直接問(題: str) -> str:
    句們 = 題文正規.切句(題.strip())
    if not 句們 or not (做 := _做間接問(句們)):
        return 題
    新 = [*做[0][1]]
    if re.search('\\btotal number of\\b', 句們[-1]) and 新 and (m := re.fullmatch('(How many .+? (?:did|do|have) they [a-z]+) to [a-z]+\\?', 新[-1])):
        新[-1] = f'{m[1]} in all?'
    return ' '.join([*句們[:-1], *新])

def 條件搬前面(題: str) -> str:
    *身, 問 = 題文正規.切句(題.strip()) or ['']
    m = re.match('^(?P<問>[^,?]+?),? if (?P<若>[^,?]+)\\?$', 問) or re.match('^If (?P<若>[^,?]+), (?P<問>how [^?]+)\\?$', 問)
    if not m or not re.match('(?i)how many\\b', m['問']) or re.search('\\b(?:would|could|should|might|had|were to|any|only|even)\\b', f"{m['若']} {m['問']}") or (' if ' in m['問']) or (not re.search('\\d|\\b(?:one|half|a third|a quarter|all but|they all|twice|as many|the same number)\\b', m['若'])):
        return 題
    若 = m['若']
    if re.match('(?:he|she|it|they)\\b', 若) and (名 := re.search('\\b(?:does|do|did|will|can) ([A-Z][a-z]+)\\b', m['問'])) and (名[1] not in ' '.join(身)):
        若 = 名[1] + re.sub('^[a-z]+', '', 若)
    return ' '.join([*身, _大(若) + '.', _大(m['問']) + '?'])

def 最多幾個(題: str) -> str:
    if not 題.isascii() or not (句們 := 題文正規.切句(題.strip())):
        return 題
    from 基本.查 import 字式, 用處的字
    import 文法部件
    import 詞形
    *身, 問 = 句們
    新 = 問
    if (m := re.match(f"^(?:What is|What's|Find) the {字式('最大的數')} (?:possible )?(?:number of )?(?P<物>[a-z]+) (?:who|that) (?:can|could|may|might) (?P<餘>[^?.]+)[?.]$", 新)):
        新 = f"At most, how many {m['物']} can {m['餘']}?"
    份 = {w for w in re.findall('\\b(?:in|into) (?:[a-z]+ )?([a-z]+s) of \\d+\\b', ' '.join(身))}
    if len(份) == 1 and (m := re.match('^How many (?P<人>[a-z]+) can (?:be (?P<被>[a-z]+)|(?P<動>[a-z]+) (?:a|one) (?P<一>[a-z]+))\\?$', 新)):
        容 = 份.pop()
        單 = lambda w: 詞形.幹(w) or w
        拿 = 詞形.動詞原形(m['被']) in 用處的字('分到一份') if m['被'] else m['動'] in 用處的字('分到一份') and m['一'] == 單(容)
        if 拿 and '人' in 文法部件.型別(單(m['人'])) and (單(m['人']) not in {單(w.lower()) for w in re.findall('[A-Za-z]+', ' '.join(身))}):
            新 = f'How many {容} can be made?'
    身, 新 = _可以幾個(身, 新)
    return 題 if 新 == 問 else ' '.join([*身, 新])

def _照做幾份(倍, 物: str, 身: list) -> str:
    from 基本.查 import 字式
    名 = next((m[0].lower() for m in [re.search(f"(?i)\\b(?:{字式('照著做的')})\\b", ' '.join((x for x in 身 if re.search('(?i)\\b(?:one|a|each|every) batch\\b', x))).replace('recipe', ''))] if m), 物)
    return f'{倍} {名}' if 倍 <= 1 else f"{倍} {名}{('es' if 名.endswith('ch') else 's')}"

def _可以幾個(身: list, 問: str) -> tuple:
    import 接基本行
    import 螺旋語 as 語
    from 基本.查 import 動作類, 字的用處, 字式 as 查字式
    from 讀者寫行 import 字表
    新 = re.sub('^(How many [a-z ]+?) at (?:the )?most (?=(?:can|could)\\b)', '\\1 ', re.sub('^At (?:the )?most,? how (?=many [a-z ]+? (?:can|could)\\b)', 'How ', 問))
    import 數詞
    新 = re.sub(f"(?<=\\bmake )(?P<倍>{'|'.join(數詞.倍數詞)}) (?:an? |the )?(?P<物>{查字式('照著做的')})\\b", lambda m: _照做幾份(數詞.倍數詞[m['倍']], m['物'], 身), 新)
    if (m := re.fullmatch('(?P<頭>|.+, )(?i:how) many (?P<多>more )?(?P<時>[a-z]+) (?:(?:does|do|did|will|would) (?P<誰>[A-Za-z]+|the [a-z]+) need|(?:does|did|will|would) it take (?P<受>[A-Za-z]+|the [a-z]+))(?P<後> to [a-z ]+)?\\?', 新)):
        import 問句換說法
        for 句, _ in 問句換說法.還要多久((f"{m['誰'][0].upper()}{m['誰'][1:]} needs" if m['誰'] else f"It takes {m['受']}") + f" x {m['多'] or ''}{m['時']}{m['後'] or ''}.", 身):
            誰, 尾 = re.fullmatch('It takes (.+?) x [a-z]+( .+)\\.', 句).groups()
            新 = f"{m['頭']}{('how' if m['頭'] else 'How')} many {m['時']} does it take {誰}{尾}?"
    行 = list(接基本行.基本行(新)) if re.search('\\bcan\\b', 新) else []
    動, 角, 詞 = ([d for d in 語.取欄(行, '動') if d['位'].isdigit() and d['原形'] != 'be'], 語.取欄(行, '角'), {d['號']: d for d in 語.取欄(行, '詞')})
    if len(動) != 1 or 動[0]['情形'] != '能':
        return (身, 新)
    if 動作類(動[0]['原形']) == '用錢換進來' and (m := re.fullmatch('(?:At most, h|H)(?P<頭>ow many [a-z ]+?) can (?:be [a-z]+|(?P<誰>you|[A-Z][a-z]+|he|she|they) [a-z]+) (?:with|for) (?P<錢>\\$\\d[\\d,]*(?:\\.\\d+)?|\\d+(?:\\.\\d+)? (?:dollars|cents))(?: at most)?\\?', 新)):
        全 = ' '.join(身)
        叫 = 字表()['沒有名字的叫']
        名 = m['誰'] if m['誰'] and m['誰'][0].isupper() else next((x for x in (叫['m'], *叫['備用']) if not re.search(f'\\b{x}\\b', 全)), '')
        if 名 and m['誰'] not in ('he', 'she', 'they'):
            return ([*身, f"{名} has {m['錢']}."], f"H{m['頭']} can {名} {動[0]['原形']}?")
    數 = [n for n in 語.取欄(行, '數') if n['值'] == 'x']
    修 = {d['修'].lower() for d in 語.取欄(行, '修') if 數 and d['號'] == 數[0]['跟']}
    可能 = re.fullmatch('(?:What is the (?:total )?number of|(?:At most, h|H)ow many) (?P<修>(?:(?:possible|individual) )+)(?P<物>[a-z]+) (?:that )?can be (?P<動>[a-z]+)\\?', 新)
    if 可能 and ('possible' in 可能['修'] or 修 & {'possible'}) and (動作類(動[0]['原形']) in ('移動', '拿到', '做')) and re.search(f"\\b{可能['物']}\\b", ' '.join(身)):
        return (身, f"How many {可能['物']} are there in total?")
    return (身, 新)
_兩 = re.compile(f'^Both (?P<a>{_人}) and (?P<b>{_人}) (?P<動>[a-z]+) (?P<餘>\\d+ [^,?]+)\\.$')
_兩個 = re.compile('^Both (?:of the |of his |of her |the )?(?P<x>[a-z]+s) (?P<動>[a-z]+) (?P<餘>\\d+ [^,?]+)\\.$')
_全都 = re.compile(f'^(?P<頭>[^,]*?\\b\\d+ (?P<x>[a-z]+s)\\b[^,\\d]*), (?:all of them|each of them|each|all) (?:with|holding|containing) (?P<量>\\d+ {_物}?)(?: inside| in it| in them)?\\.$')
_每一 = re.compile('^(?:Every|Each) (?:single )?one of the (?P<n>\\d+) (?P<x>[a-z]+) (?P<餘>[a-z]+ .+)$')
_都沒 = re.compile(f'^Neither {_人} nor {_人} [a-z]+ any of the (?P<n>\\d+) (?P<x>[a-z]+)\\.$')

def _做各有(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
        if re.search(_表['不是各有'], s):
            continue
        if (m := _兩.match(s)):
            if not _形(m['動']) and m['動'] != 'have':
                continue
            動 = m['動'] if '過' in _形(m['動']) and '原' not in _形(m['動']) else _變(_原(m['動']), '三')
            return [(i, [f"{m['a']} {動} {m['餘']}.", f"{m['b']} {動} {m['餘']}."], '各有')]
        if (m := _全都.match(s)):
            import 詞形
            return [(i, [f"{m['頭']}.", f"Each {詞形.幹(m['x']) or m['x'][:-1]} has {m['量']}."], '各有')]
        if (m := _兩個.match(s)):
            import 詞形
            動 = m['動'] if '過' in _形(m['動']) and '原' not in _形(m['動']) else _變(_原(m['動']), '三')
            return [(i, [f"There are 2 {m['x']}.", f"Each {詞形.幹(m['x']) or m['x'][:-1]} {動} {m['餘']}."], '各有')]
        if (m := _每一.match(s)):
            import 詞形
            return [(i, [f"There are {m['n']} {m['x']}.", f"Each {詞形.幹(m['x']) or m['x']} {m['餘']}"], '各有')]
        if (m := _都沒.match(s)):
            return [(i, [f"There were {m['n']} {m['x']}."], '各有')]
    return None
_因 = re.compile('^Because (?!of\\b)(?P<a>[^,]+), (?P<b>.+)\\.$')
_因後 = re.compile(f'^(?P<主>{_人}|(?:The|His|Her) [a-z]+) (?P<b>[^,]+?),? because (?!of\\b)(?P<代>he|she|they|{_人}) (?P<a>[^,]*\\d[^,]*)\\.$')

def _做因為(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
        if s.endswith('?'):
            continue
        if (m := _因.match(s)):
            return [(i, [f"{_大(m['a'])}.", f"{_大(m['b'])}."], '因為')]
        if (m := _因後.match(s)):
            主 = m['主']
            別人 = [w for w in re.findall(_人, m['b']) if w != 主]
            if 別人 or (m['代'] != 主 and (not _合(m['代'], 主, []))) or re.search('\\b(?:had|has) (?:[a-z]+ )?[a-z]+ed\\b|\\bhad lost\\b', m['a']):
                return None
            return [(i, [f"{主} {m['a']}.", f"{主} {m['b']}."], '因為')]
    return None
_放 = [re.compile(f"\\b(?P<v>lets?) (?P<量>\\d+ {_物}) {_或('放走尾')}(?=[.,]| and )"), re.compile(f"\\b(?P<v>sets?) (?P<量>\\d+ {_物}) {_或('放生尾')}(?=[.,]| and )")]

def _做放走(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
        for 式 in _放:
            if (m := 式.search(s)):
                前詞 = (s[:m.start()].split() or [''])[-1].lower()
                if 前詞 in ('not', 'to', 'never'):
                    return None
                動 = _表['放走動'] if 前詞 in ('will', 'would', 'can') else _變(_表['放走動'], '三' if m['v'].endswith('s') else '過')
                return [(i, [f"{s[:m.start()]}{動} {m['量']}{s[m.end():]}"], '放走')]
    return None
_其餘給 = re.compile('^(?P<前>.*\\d.* to [^,]+?,? and )(?:all )?the (?:others|other ones) (?P<後>to .+)$')

def _做其餘(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
        if (m := _其餘給.match(s)):
            return [(i, [f"{m['前']}the rest {m['後']}"], '其餘')]
    return None
_大小 = re.compile('\\b(?P<冠>an?|each|every|one) (?P<n>\\d+(?:\\.\\d+)?|[a-z]+)(?P<接>[- ])(?P<單>[A-Za-z]+)(?: (?!of\\b)(?P<物>[a-z]+))?(?P<裝> of [a-z]+(?: [a-z]+)?)?(?= (?:costs?|sells? for|sold for|is (?:on sale|sold|selling) for|(?:is|are|was) priced at)\\b)', re.I)
_怎麼說 = {'重量': 'weighs {} {}', '長度': 'is {} {} long', '時間': 'lasts {} {}', '曆時間': 'lasts {} {}', '容量': 'holds {} {}'}

def 大小說出來(題: str) -> str:
    import 數詞
    import 詞形
    import 事實行說話
    import 換成問的單位
    數 = 數詞.一到(20)
    單數 = lambda w: (詞形.幹(w) or w) == w
    們 = [m for m in _大小.finditer(題) if (m['n'][0].isdigit() or m['n'].lower() in 數) and m['n'].lower() not in ('1', 'one')]
    們 = [m for m in 們 if m['單'].lower() not in _表['不是大小'] and m['物'] not in _表['不是大小'] and 單數(m['物'] or m['單']) and (換成問的單位._單位(m['單']) or 單數(m['單']))]
    們 = [m for m in 們 if not re.search('(?i)\\b(?:how|what)\\b[^.?!]*$', 題[:m.start()])]
    if not 們:
        return 題
    全名 = lambda w: u.english[0] if (u := 換成問的單位._單位(w)) else w
    連 = 題
    for m in reversed(們):
        連 = f"{連[:m.start('接')]}-{全名(m['單'])}{連[m.end('單'):]}"
    m, u, 物 = (們[0], 換成問的單位._單位(們[0]['單']), 們[0]['物'])
    if len(們) == 1 and (not 物) and m['裝'] and (not u):
        物, 裡 = (m['單'].lower(), m['裝'][4:].split())
        if re.search(f"(?i)\\b(?:[\\d./]+|one|an?|per|each|every) (?:{' '.join(裡[:-1] + [''])})?{詞形.幹(裡[-1]) or 裡[-1]}(?:e?s)?\\b[^.?!]*\\?", 題):
            尾 = re.sub('^( (?:cost|sell))s', '\\1', 題[m.end():])
            return f"{題[:m.start('冠')]}{m['n']} {' '.join([*裡[:-1], 事實行說話.複(詞形.幹(裡[-1]) or 裡[-1])])}{尾}"
        如何 = f"has {m['n']} {' '.join([*裡[:-1], 事實行說話.複(詞形.幹(裡[-1]) or 裡[-1])])}"
        短 = 題[:m.start('n')] + 題[m.start('單'):]
        頭 = max([0, *(k.end() for k in re.finditer('[.?!] +(?=[A-Z])', 短) if k.end() <= m.start('冠'))])
        return f"{短[:頭]}Each {物}{m['裝']} {如何}. {短[頭:]}"
    if len(們) > 1 or not 物 or m['單'].lower() in _表['只補連字號']:
        return 連
    單們 = '|'.join({re.escape(w) for w in (m['單'], *(u.english if u else ()))})
    if any((全名(k[1].lower()) in (全名(m['單']), m['單'].lower()) for k in re.finditer('(?i)\\b(?:\\d+(?:\\.\\d+)?|[a-z]+) ([a-z]+)\\b(?=[^.?!]*\\?)', 題) if (字 := k[0].split()[0].lower())[0].isdigit() or 字 in 數 or 字 in ('one', 'a', 'an', 'per', 'each', 'every'))):
        return 連
    短 = re.sub(f"(?i)\\b{re.escape(m['n'])}[- ](?:{單們}) ([a-z]+)", lambda k: k[1] if (詞形.幹(k[1].lower()) or k[1].lower()) == 物 else k[0], 題)
    if any(((詞形.幹(k[2]) or k[2]) == 物 and (not (k[1][0].isdigit() or k[1].lower() in 數 or k[1].lower() in _表['東西前面的小字'])) for k in re.finditer('([A-Za-z\\d$.]+)[ -](?=([a-z]+))', 短))):
        return 連
    如何 = next((v for k, v in _怎麼說.items() if u and u.dim.startswith(k)), 'has {} {}').format(m['n'], u.english[1] if u else 事實行說話.複(m['單'].lower()))
    短 = re.sub(f'\\b([Aa])n?(?= {物}\\b)', lambda k: k[1] + 'n' * (物[0] in 'aeiou'), 短)
    頭 = max([0, *(k.end() for k in re.finditer('[.?!] +(?=[A-Z])', 短) if k.end() <= m.start('冠'))])
    return f"{短[:頭]}Each {物}{m['裝'] or ''} {如何}. {短[頭:]}"
_大小別的 = re.compile('\\b(?P<冠>an?|the|his|her|their|each|every|one|\\d+|[a-z]+) (?P<n>\\d+(?:\\.\\d+)?|[a-z]+)(?P<接>[- ])(?P<單>[A-Za-z]+) (?P<物>[a-z]+)(?P<裝> of (?!the\\b|his\\b|her\\b|their\\b)[a-z]+)?(?=[ .,])', re.I)

def 大小都說出來(題: str) -> str:
    import 數詞
    import 詞形
    import 事實行說話
    import 換成問的單位
    數 = 數詞.一到(20)
    是數 = lambda w: w[0].isdigit() or w.lower() in 數
    們 = []
    for m in _大小別的.finditer(題):
        u, 物 = (換成問的單位._單位(m['單']), 詞形.幹(m['物'].lower()) or m['物'].lower())
        幾 = 是數(m['冠']) and m['冠'].lower() not in ('1', 'one')
        if not (是數(m['n']) and m['n'].lower() not in ('1', 'one') and (幾 or m['冠'].lower() in _表['東西前面的小字'] or m['冠'].lower() == 'one')):
            continue
        if m['單'].lower() in _表['不是大小'] + _表['只補連字號'] or 物 in _表['不是大小'] or (m['物'].lower() != 物) != bool(幾) or (m['單'] in u.english[1:] and m['單'] != u.english[0] if u else (詞形.幹(m['單'].lower()) or m['單'].lower()) != m['單'].lower()):
            continue
        if not {'容器', '東西', '食物'} & {*__import__('文法部件').型別(物)}:
            continue
        們.append((m, u, 物))
    if len(們) != 1:
        return 題
    m, u, 物 = 們[0]
    if '?' in 題[m.end():] and (not re.search('[.!]', 題[m.end():])):
        return 題
    短 = 題[:m.start('n')] + 題[m.start('物'):]
    if re.search(f"(?i)\\b{re.escape(m['n'])}[- ]{re.escape(m['單'])}", 短) or any(((詞形.幹(k[2].lower()) or k[2].lower()) == 物 and (not (是數(k[1]) or k[1].lower() in _表['東西前面的小字'])) for k in re.finditer('([A-Za-z\\d$.]+)[ -](?=([A-Za-z]+))', 短))):
        return 題
    短 = re.sub(f'\\b([Aa])n?(?= {物}\\b)', lambda k: k[1] + 'n' * (物[0] in 'aeiou'), 短)
    如何 = next((v for k, v in _怎麼說.items() if u and u.dim.startswith(k)), 'has {} {}').format(m['n'], u.english[1] if u else 事實行說話.複(m['單'].lower()))
    頭 = max([0, *(k.end() for k in re.finditer('[.?!] +(?=[A-Z])', 短) if k.end() <= m.start('冠'))])
    return f"{短[:頭]}Each {物}{m['裝'] or ''} {如何}. {短[頭:]}"
_頁 = re.compile('\\b(?P<冠>[Aa]n?|[Tt]he|[Hh]is|[Hh]er) (?P<n>\\d+)-(?P<單>page) (?P<物>[a-z]+)\\b')

def _做連字號(句們: list[str]) -> list | None:
    import 數詞
    數 = {k: v for k, v in 數詞.一到(12).items() if v > 1}
    價 = re.compile(f"\\b(?P<k>\\d+|{'|'.join(數)}) (?P<n>\\d+(?:\\.\\d+)?)-(?P<單>dollar|cent) (?P<物>(?:[a-z]+ )??[a-z]+s)\\b(?! (?:each|at|for)\\b)")
    頁們 = [(i, m) for i, s in enumerate(句們) for m in _頁.finditer(s)]
    if len(頁們) == 1 and 頁們[0][0] < len(句們) - 1:
        i, m = 頁們[0]
        s = 句們[i]
        if re.search('\\b(?:every|each|per|daily)\\b', s, re.I):
            return None
        冠 = m['冠'] if m['冠'].lower() in ('his', 'her') else 'The' if m['冠'][0].isupper() else 'the'
        return [(i, [f"{('A' if m['冠'].lower() in ('a', 'an') else 'The')} {m['物']} has {m['n']} {m['單']}s.", f"{s[:m.start()]}{冠} {m['物']}{s[m.end():]}"], '連字號')]
    for i, s in enumerate(句們[:-1]):
        if not any((_原(w) in _表['買賣'] for w in re.findall('[a-z]+', s))):
            continue
        新 = 價.sub(lambda m: m[0] if m['物'].split()[-1] in _表['錢本身'] else f"{數.get(m['k'], m['k'])} {m['物']} at {m['n']} {m['單']}s each", s)
        if 新 != s:
            return [(i, [新], '連字號')]
    return None
_比 = re.compile(f'^Compared (?:with|to) (?P<乙>{_人}|(?:his|her|the) [a-z]+)(?:, who (?P<子>[^,]+))?, (?P<甲>{_人}|(?:he|she|the [a-z]+)) (?P<述>[a-z]+ \\d+ (?:more|fewer|less) [a-z-]+(?: [a-z]+)?)\\.$')

def _做比(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
        if (m := _比.match(s)) and ' than' not in s:
            return [(i, ([f"{_大(m['乙'])} {m['子']}."] if m['子'] else []) + [f"{_大(m['甲'])} {m['述']} than {m['乙']}."], '比')]
    return None
_時 = f"(?:{_或('以前')}|{_或('現在')}|{_或('以後')}|(?:on|in) [A-Z][a-z]+|[a-z]+ (?:years|months|weeks|days) ago|\\d+ (?:years|months|weeks|days) ago)"
_有句 = re.compile(f'^(?:(?P<時頭>(?i:{_時})),? )?(?P<主>{_人}|(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er) [a-z]+|(?i:he|she|it|they)) (?:(?P<副>now|currently) )?(?P<有>had|has|have|owned|owns|own|will have)(?: now)? (?P<n>\\d+)(?P<差> (?:more|fewer|less))? (?P<物>[a-z-]+(?: [a-z-]+)??)(?P<差尾> (?:more|less|fewer))?(?: than [a-z ]+)?(?: (?P<時尾>{_時}))?\\.$')
_問有 = re.compile(f'^How (?:many (?P<差>more |fewer )?(?P<物>[a-z-]+(?: [a-z-]+)?)|much (?P<差錢>more )?money) (?P<助>did|does|do|will|has|have) (?P<主>{_人}|he|she|it|they|the [a-z]+) (?P<動>[a-z]+)(?: (?P<時>{_時}))?(?: than (?P<比>{_時}))?\\?$')
_問加入 = re.compile('^How many (?P<物>[a-z-]+) (?P<動>joined|left) the [a-z]+\\?$')

def _早晚(時: str, 有: str) -> int:
    時 = (時 or '').lower()
    if 有 == 'will have' or re.fullmatch(_或('以後'), 時):
        return 2
    if re.fullmatch(_或('現在'), 時) or (not 時 and 有 in ('has', 'have', 'own', 'owns')):
        return 1
    return 0 if 有 in ('had', 'owned') else 1

def _做兩時(句們: list[str]) -> list | None:
    if len(句們) != 3:
        return None
    甲, 乙 = (_有句.match(s) for s in 句們[:2])
    問 = _問有.match(句們[2]) or _問加入.match(句們[2])
    if not (甲 and 乙 and 問):
        return None
    主 = _定(甲['主'])
    if _小(_定(乙['主'])) != _小(主) and (not (乙['主'].lower() in ('he', 'she', 'it', 'they') and _合(乙['主'], 主, []))):
        return None
    問主 = 問.groupdict().get('主')
    if 問主 and _小(問主) != _小(主) and (not (問主 in ('he', 'she', 'it', 'they') and _合(問主, 主, []))):
        return None
    問物 = 問.groupdict().get('物') or 'dollars'
    物 = 甲['物']
    if 乙['物'] != 物 or 問物 != 物 or 甲['差'] or 甲['差尾']:
        return None
    早, 晚 = (_早晚(x['時頭'] or x['時尾'] or x['副'], x['有']) for x in (甲, 乙))
    差 = (乙['差'] or 乙['差尾'] or '').strip()
    if not 差 and 早 == 晚:
        if not (甲['時頭'] or 甲['時尾']) or not (乙['時頭'] or 乙['時尾']):
            return None
        早, 晚 = (早, 早 + 0.5)
    if 差 and 早 != 0:
        return None
    if 早 > 晚:
        甲, 乙 = (乙, 甲)
    a, b = (int(甲['n']), int(乙['n']))
    頭 = f'{_大(主)} had {a} {物}.'
    問差 = 問.groupdict().get('差') or 問.groupdict().get('差錢')
    動 = 問['動']
    if 差:
        if 動 in ('have', 'own') and (not 問差) and ((問['時'] or 'now').lower() not in [x.lower() for x in _表['以前']]):
            return [(0, [頭], '兩時'), (1, [f"{_大(主)} {('got ' + str(b) + ' more' if 差 == 'more' else 'lost ' + str(b))} {物}."], '兩時'), (2, [f'How many {物} does {_小(主)} have now?'], '兩時')]
        return None
    if 動 in ('have', 'own') and (not 問差):
        問時 = (問['時'] or '').lower()
        中 = [x for x in (甲, 乙) if 問時 and 問時 == (x['時頭'] or x['時尾'] or x['副'] or '').lower()]
        if not 中 and 問['助'] in ('does', 'do') and (not 問時 or re.fullmatch(_或('現在'), 問時)) and (max(早, 晚) == 1):
            中 = [乙]
        if not 中 and 問['助'] == 'did' and (問時 in ('before', 'at first', 'originally')):
            中 = [甲]
        return [(0, [f"{_大(主)} has {中[0]['n']} {物}."], '兩時'), (1, [], '兩時'), (2, [f'How many {物} does {_小(主)} have?'], '兩時')] if len(中) == 1 else None
    if 問差:
        得 = 問差.strip() == 'more' and b > a and (動 in ('have', 'own') or _原(動) in _表['得到'])
        失 = 問差.strip() == 'fewer' and b < a and (動 in ('have', 'own'))
        動 = 'get' if 得 and 動 in ('have', 'own') else 'lose' if 失 else 動
    else:
        得 = b > a and (_原(動) in _表['得到'] or 動 == 'joined')
        失 = b < a and (_原(動) in _表['失去'] or 動 == 'left')
    if not (得 or 失):
        return None
    原 = 'get' if 動 == 'joined' else 'lose' if 動 == 'left' else _原(動)
    return [(0, [頭], '兩時'), (1, [f"{_大(主)} {_變(原, '過')} some{(' more' if 得 else '')} {物}.", f'{_大(主)} has {b} {物} now.'], '兩時'), (2, [f'How many {物} did {_小(主)} {原}?'], '兩時')]
_事今 = re.compile(f'^(?P<主>{_人}|The [a-z]+) (?P<動>[a-z]+) (?P<n>\\d+) (?P<物>[a-z]+s|fish)(?: (?P<時>{_時}))?\\.$')
_收 = re.compile(f'^(?P<主>{_人}|The [a-z]+) (?:was|were|has been|have been) (?:given|handed|sent|awarded) (?P<量>\\d+ {_物})(?P<尾> (?:today|yesterday|this [a-z]+))?\\.$')

def _做早上(句們: list[str]) -> list | None:
    if (m := _收.match(句們[0])):
        return [(0, [f"{m['主']} got {m['量']}{m['尾'] or ''}."], '早上')]
    if len(句們) != 3 or not (e := _事今.match(句們[0])) or _原(e['動']) not in _表['得到'] + _表['失去']:
        return None
    m, q = (_有句.match(句們[1]), _問有.match(句們[2]))
    if not (m and q) or m['差'] or m['差尾'] or (_早晚(m['時頭'] or m['時尾'] or m['副'], m['有']) != 1) or (q['助'] != 'did') or (q['動'] not in ('have', 'own')) or (not q['時']):
        return None
    問時, 事時 = (q['時'].lower(), (e['時'] or '').lower())
    if 問時 == 'at first' or 問時 == 事時 or (not re.fullmatch(_或('以前'), 問時)) or (事時 and re.fullmatch(_或('以前'), 事時) and (事時 not in ('this afternoon', 'this evening'))):
        return None
    return [(2, [re.sub(f" {re.escape(q['時'])}\\?$", ' at first?', 句們[2])], '早上')]
_冠名 = '(?<![A-Za-z])(?P<冠>[Tt]he|[Aa]n?|[Hh]is|[Hh]er) (?P<名>(?:[a-z]+ )?[a-z]+)'
_帶有 = re.compile(f'{_冠名} with (?P<n>\\d+) (?P<物>[a-z]+)(?! of\\b)\\b')
_裝有 = re.compile(f"{_冠名} (?:that|which) (?:already )?{_或('裝有')} (?P<n>\\d+) (?P<物>[a-z]+(?: of [a-z]+)?)")
_誰有 = re.compile(f",? \\b(?P<前>)who (?:already )?{_或('有')} (?P<n>\\d+) (?P<物>[a-z]+)(?: before(?: that)?)?(?=[,.])(?P<尾>,?)")
_從中 = re.compile(f"^{_冠名} (?P<介>from|out of|into) which (?P<事>(?:{_人}|he|she) [a-z]+ \\d+ (?P<物>[a-z]+)) {_或('裝有')} (?P<n>\\d+) (?P=物)\\.$")

def _做黏句(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
        if (m := _從中.match(s)):
            return [(i, [f"The {m['名']} had {m['n']} {m['物']}.", f"{_大(m['事'])} {m['介']} the {m['名']}."], '黏句')]
        if ' instead of ' in s:
            continue
        頭, 本 = ([], s)
        for 式 in (_帶有, _裝有):
            for m in list(式.finditer(s)):
                餘 = s[:m.start()] + ' ' + s[m.end():]
                if _原((s[:m.start()].split() or [''])[-1].lower()) in _表['得到']:
                    continue
                動 = [w for w in re.findall('[a-z]+', 餘) if _原(w) in _表['得到'] + _表['失去'] + _表['放進拿出']]
                if not 動 or not re.search(f"\\d+ {re.escape(m['物'])}\\b", 餘):
                    continue
                頭.append(f"The {m['名']} had {m['n']} {m['物']}.")
                本 = 本.replace(m[0], f"{('The' if m['冠'][0].isupper() else 'the')} {m['名']}", 1)
        for m in list(_誰有.finditer(s)):
            前人 = re.search(f'({_人})$', s[:m.start()])
            if not 前人 or not re.search(f"\\d+ {re.escape(m['物'])}\\b", s[:m.start()] + ' ' + s[m.end():]):
                continue
            頭.append(f"{前人[1]} had {m['n']} {m['物']}.")
            本 = 本.replace(m[0], m['尾'] if ',' in s[:m.start()] else '', 1)
        if 頭 and re.search('\\d', 本):
            return [(i, 頭 + [re.sub('\\s+', ' ', 本).replace(' .', '.')], '黏句')]
    return None
_已有 = re.compile(f'^(?P<主>{_人}|He|She|They|The [a-z]+) already (?P<有>has|have) (?P<量>\\d+ [^,.?]+)\\.$')
_全有 = re.compile('^The (?P<名>[a-z]+) (?:has|had|contains) (?P<量>\\d+ [a-z]+)\\.$')
_幾個他的 = re.compile('(?<![\\d./$])(?P<n>\\d+) of (?:his|her|their|its) (?P<物>[a-z]+s)\\b')

def _做已有(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[1:-1], 1):
        前 = 句們[i - 1]
        if not re.search('\\d', 前) or any((re.search('\\d', x) for x in 句們[:i - 1])):
            continue
        if (m := _已有.match(s)):
            主 = m['主']
            if 主.lower() in ('he', 'she', 'they'):
                主 = _前句指誰(主, 前)
            if 主:
                return [(i - 1, [f"{_大(主)} {m['有']} {m['量']}.", 前], '已有'), (i, [], '已有')]
        if (m := _全有.match(s)) and (k := re.search(f"\\d+ ([a-z]+) of an? {m['名']}\\b", 前)) and m['量'].endswith(' ' + k[1]) and re.search('\\bread\\b', 前):
            return [(i - 1, [f"The {m['名']} has {m['量']}.", re.sub(f" of an? {m['名']}\\b", '', 前)], '已有'), (i, [], '已有')]
        if (k := _幾個他的.search(前)) and re.match(f"^(?:{_人}|He|She|They) had \\d+ {k['物']}\\.$", s):
            return [(i - 1, [前.replace(k[0], f"{k['n']} {k['物']}")], '已有')]
    return None
_同位 = re.compile(f"(?P<人>{_人}), (?:his|her|{_人}'s) (?P<親>{_或('親友')}),(?! and\\b)")
_想 = re.compile(f"^(?:{_人}|He|She) {_或('想')} (?:that )?(?P<一>[^,]*\\d[^,]*), but (?P<二>[^,]*\\d[^,]*)\\.$")

def _做插話(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
        if (m := _同位.search(s)) and (not re.search(f"\\b{m['親']}\\b", ' '.join(句們).replace(m[0], '', 1))):
            return [(i, [s.replace(m[0], m['人'], 1)], '插話')]
        if (m := re.search(f'(?P<人>{_人}), unlike {_人}, (?!who\\b)', s)):
            return [(i, [s.replace(m[0], m['人'] + ' ', 1)], '插話')]
        if (m := _想.match(s)) and (not re.search(f"\\b(?:{'|'.join(_原形們('想'))})\\b", 句們[-1])):
            二 = m['二']
            if (k := re.match('(he|she|they) ', 二)):
                主 = re.match(f'({_人}) ', m['一'])
                if not 主:
                    return None
                二 = 主[1] + 二[len(k[1]):]
            if re.match('there (?:was|were|is|are) \\d+ [a-z]+$', 二) and (k := re.search(' (?:in|on|at) (?:the|his|her) [a-z]+$', m['一'])):
                二 += k[0]
            return [(i, [_大(二) + '.'], '插話')]
    return None

def _原形們(鍵: str) -> list[str]:
    return sorted({_原(w) for w in _表[鍵]} | set(_表[鍵]))
_一樣 = '(?:\\d+|an?) (?:more )?(?:[a-z-]+ ){0,2}?[a-z-]+'
_共尾 = re.compile(f'^(?P<頭>(?:[A-Z][a-z]+(?: [a-z]+)*, )?(?:Then |Later )?(?:{_人}|[Hh]e|[Ss]he|[Tt]hey|(?:The|His|Her|Their) [a-z]+)) (?P<動>[a-z]+) (?P<列>{_一樣}(?:, {_一樣})*,? and {_一樣}) (?P<尾>(?:to|from) (?:{_人}|him|her|them|(?:the|his|her|their|a|an) [a-z]+(?: [a-z]+)?))(?P<時> (?:today|yesterday|on [A-Z][a-z]+))?\\.$')

def _做共用尾(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
        m = _共尾.match(s)
        if not m or _原(m['動']) not in _表['得到'] + _表['失去']:
            continue
        樣 = re.split(',? and |, ', m['列'])
        if any((re.search('\\b(?:to|from|of|for|each|dollars?|cents?)\\b', x) for x in 樣)):
            continue
        return [(i, [f"{m['頭']} {m['動']} {x} {m['尾']}{m['時'] or ''}." for x in 樣], '共用尾')]
    return None
_兩場 = re.compile('\\b(in|on|during) the ([a-z]+) ([a-z]+) than \\1 the ([a-z]+)([.?])$')

def _做省名(句們: list[str]) -> list | None:
    from 看表 import _挑哪一段
    for i, s in enumerate(句們):
        if (m := _兩場.search(s)) and _挑哪一段(m[2]) and _挑哪一段(m[4]):
            return [(i, [f'{s[:m.end(4)]} {m[3]}{m[5]}'], '省名')]
    return None
_倍形 = (re.compile('^(How many times) more ([a-z]+) (is|are|was|were) (.+?) than (.+)\\?$'), re.compile('\\b(is|are|was|were) (\\d+ times|twice|three times|four times|five times) more ([a-z]+) than\\b'))

def _做倍形(句們: list[str]) -> list | None:
    for i, s in enumerate(句們):
        新 = _倍形[1].sub('\\1 \\2 as \\3 as', _倍形[0].sub('\\1 as \\2 \\3 \\4 as \\5?', s))
        if 新 != s:
            return [(i, [新], '倍形')]
    return None

def _做午前後(句們: list[str]) -> list | None:
    全 = ' '.join(句們)
    前, 後 = (re.compile('\\b([Bb])efore (?:lunch|noon)\\b'), re.compile('\\b([Aa])fter (?:lunch|noon)\\b'))
    if not 前.search(全) or not 後.search(全) or re.search('(?i)\\b(?:morning|afternoon|evening|night|breakfast|dinner|supper)\\b', 全):
        return None
    大 = lambda m, 小: 'In the ' + 小 if m[1].isupper() else 'in the ' + 小
    出 = [(i, [後.sub(lambda m: 大(m, 'afternoon'), 前.sub(lambda m: 大(m, 'morning'), s))], '午前後') for i, s in enumerate(句們) if 前.search(s) or 後.search(s)]
    return 出

def _做同時分詞(句們: list[str]) -> list | None:
    import 詞形
    式 = re.compile(',?\\s+\\bwhile\\s+([a-z]{3,}ing)\\b')
    for i, s in enumerate(句們):
        if s.endswith('?') or not (m := 式.search(s)):
            continue
        ing = m.group(1)
        原 = 詞形.動詞原形(ing) or ''
        if not 原 or 原 == ing:
            continue
        if 原.endswith(('s', 'sh', 'ch', 'x', 'z', 'o')):
            單 = 原 + 'es'
        elif 原.endswith('y') and len(原) > 1 and (原[-2] not in 'aeiou'):
            單 = 原[:-1] + 'ies'
        else:
            單 = 原 + 's'
        新 = s[:m.start()] + f' and {單}' + s[m.end():]
        return [(i, [新], '同時分詞')]
    return None
_做們 = (_做同時分詞, _做省名, _做倍形, _做午前後, _做共用尾, _做插話, _做黏句, _做已有, _做兩時, _做早上, _做比, _做連字號, _做間接問, _做同做, _做倒裝, _做各有, _做條件, _做帶著, _做整體, _做因為, _做放走, _做其餘, _做其中, _做先後)

def 還原(題: str) -> tuple[str, list[tuple[str, str, str]]]:
    if '\n' in 題.strip() or not re.search('\\d', 題):
        return (題, [])
    句們 = 題文正規.切句(題.strip())
    if len(句們) < 2 and (not (句們 and 句們[0].startswith('With '))):
        return (題, [])
    記 = []
    for _ in range(3):
        for 做 in _做們:
            改 = 做(句們)
            if not 改:
                continue
            新 = {i: 出 for i, 出, _ in 改}
            記 += [(句們[i], ' '.join(出), 名) for i, 出, 名 in 改]
            句們 = [y for i, s in enumerate(句們) for y in 新.get(i, [s])]
            break
        else:
            break
    return (' '.join(句們), 記) if 記 else (題, [])
_幾份 = '(?:[Hh]alf|\\d+/\\d+|\\d+(?:\\.\\d+)?(?:%| percent)|\\d+)'
_一種 = re.compile(f'(?P<幾>{_幾份}|[Tt]he (?:rest|others?|remaining(?: \\d+| ones| [a-z]+)?|other \\d+)|[Aa]ll the others)(?: of (?:them|these|those|the (?P<群>[a-z]+))| (?P<同>[a-z]+)(?= (?:are|were|is|was) ))? (?:(?:are|were|is|was) )?(?P<樣>(?:for )?[a-z]+(?: [a-z]+)?)$')

def _那幾種(句: str, 物: str, 總: int) -> list:
    import 數
    import 詞形
    from fractions import Fraction
    出 = []
    for 段 in re.split(',? and |, ', 句.rstrip('.')):
        m = _一種.match(段)
        if not m or (m['群'] or m['同'] or 物) != 物 or (not re.search('\\b(?:are|were|is|was)\\b', 段) and (not 出)):
            return []
        幾 = 數.取值(m['幾'].replace(' percent', '%').lower(), 相對=True) if re.match('\\d|[Hh]alf', m['幾']) else None
        幾 = 幾 * 總 if 幾 is not None and (not m['幾'].isdigit()) else 幾
        if 幾 is None and 出 and (明 := re.search('\\d+', m['幾'])) and (int(明[0]) != 總 - sum((x for x, _ in 出))):
            return []
        樣 = m['樣'] if not m['樣'].startswith('for ') else f"{詞形.幹(m['樣'][4:]) or m['樣'][4:]} {物}"
        出.append((總 - sum((x for x, _ in 出)) if 幾 is None else 幾, 樣 if 樣.split()[-1] == 物 or (詞形.幹(樣.split()[-1]) or 樣.split()[-1]) != 樣.split()[-1] else f'{樣} {物}'))
    return [(int(n), 樣) for n, 樣 in 出] if all((n > 0 and Fraction(n).denominator == 1 for n, _ in 出)) and sum((n for n, _ in 出)) <= 總 else []

def 那一種有幾個(題: str) -> str:
    import 詞形
    *前們, 問 = 題文正規.切句(題) or ['']
    for i, 句 in enumerate(前們[:-1]):
        m = re.match('(?P<頭>(?:.*? )?)(?P<總>\\d+) (?P<物>[a-z]+s|people|children)\\b(?P<尾>[^\\d]*)\\.$', 句)
        們 = _那幾種(前們[i + 1], m['物'], int(m['總'])) if m and re.search('\\b(?:are|were|is|was)\\b', 前們[i + 1]) else []
        for n, 樣 in 們:
            修 = re.escape(樣.removesuffix(' ' + m['物']))
            賣 = re.compile(f"(?P<前>\\b[a-z]+) the {修}(?: (?:{m['物']}|ones))?(?= (?:for|at) \\$?\\d[\\d.]*(?: (?:dollars?|cents?))? (?:each|apiece|per)\\b)")
            新 = [賣.sub(lambda x: f"{x['前']} {n} {樣}", x) if k > i + 1 else x for k, x in enumerate(前們)]
            if 新 != 前們:
                return ' '.join([*新, 問])
    return 題

def 沒有別的費用(題: str) -> str:
    m = re.search(',? (?:excluding|not including|before|ignoring|not counting) (?:any |all |the )?(?:other |additional |extra )?(?P<什>tax(?:es)?|sales tax|fees|charges|tips?|other costs|costs|shipping)(?=\\?|,)', 題)
    if not m or re.search(f"(?i)\\b{re.escape(m['什'].rstrip('s').removesuffix('xe'))}", 題[:m.start()]) or re.search('(?i)\\b(?:tax|fee|surcharge)', 題[:m.start()]):
        return 題
    return 題[:m.start()] + 題[m.end():]

def 本來有幾個放前面(題: str) -> str:
    文 = re.sub('(?<=[.?]) (?:If )?[Tt]here were (\\d+) ([a-z]+) (?:initially|at first|originally|to begin with|at the start|in the beginning)(?:, ([Hh]ow )|\\. (How ))', lambda m: f"\n{m[1]} {m[2]}\n{'How '}", 題)
    頭, *中 = 文.split('\n')
    if len(中) != 2:
        return 題
    物 = 中[0].split()[1]
    m = re.match(f'(?P<誰>{_誰}) [a-z]+ (?:\\d+/\\d+|\\d+%|half|\\d+ percent|one [a-z]+) of (?:its|his|her|their|the) {物}\\b', 頭)
    if not m or re.search(f'\\b\\d+ {物}\\b', 頭):
        return 題
    後的 = re.sub('^An? ', 'The ', 頭)
    問 = re.sub(f'^How many (?!{物}\\b)(?=(?:remain|are|were|does|did|is)\\b)', f'How many {物} ', 中[1])
    return f"{m['誰']} had {中[0]}. {後的} {問}"
