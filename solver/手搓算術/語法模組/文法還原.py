# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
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
_乙 = f'(?P<乙>{_人}|(?:his|her|the|their) [a-z]+)'
_同尾 = [re.compile(f'^(?P<甲>{_人}|(?:The|His|Her) [a-z]+) (?P<述>[a-z]+ [^,]*?){尾}\\.$') for 尾 in (f',? and {_乙} (?P<助>does|did|do|has|had) too', f',? as (?P<助>does|did|do) {_乙}', f',? just like {_乙}(?: (?P<助>does|did|do))?')]

def _做同做(句們: list[str]) -> list | None:
    for i, s in enumerate(句們[:-1]):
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
_間 = re.compile(f"(?i)^(?:{'|'.join(_表['間接問頭'])}) (?P<問>how (?:many|much) .+?)[.?]$")
_間式 = re.compile(f'^how (?P<多>many|much) (?P<物>{_物}) (?P<主>{_人}|he|she|they|the [a-z]+|there) (?P<動>[a-z]+)(?P<尾>(?: [a-z]+)*)$')

def _做間接問(句們: list[str]) -> list | None:
    if not (m := _間.match(句們[-1])):
        return None
    k = _間式.match(m['問'])
    if not k:
        return [(len(句們) - 1, [_大(m['問']) + '?'], '間接問')] if re.match(f'^how (?:many|much) {_物} (?:are|were|is|was|does|did|do|will)\\b', m['問']) else None
    動, 形 = (k['動'], _形(k['動']))
    頭 = f"How {k['多']} {k['物']}"
    if 動 in ('are', 'were', 'is', 'was', 'will', 'can'):
        新 = f"{頭} {動} {k['主']}{k['尾']}?"
    elif 動 in ('has', 'have') or (形 & {'三', '原'} and '過' not in 形):
        新 = f"{頭} {('do' if _複(k['主']) else 'does')} {k['主']} {_原(動)}{k['尾']}?"
    elif '過' in 形 or 動 == 'had':
        新 = f"{頭} did {k['主']} {_原(動)}{k['尾']}?"
    else:
        return None
    return [(len(句們) - 1, [新], '間接問')]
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
_做們 = (_做省名, _做倍形, _做午前後, _做共用尾, _做插話, _做黏句, _做已有, _做兩時, _做早上, _做比, _做連字號, _做間接問, _做同做, _做倒裝, _做各有, _做條件, _做帶著, _做整體, _做因為, _做放走, _做其餘, _做其中, _做先後)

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
