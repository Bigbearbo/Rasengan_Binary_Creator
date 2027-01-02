# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
from 基本.查 import 字式, 用處的字
from 概念.相隔 import 字
from 補省略 import 段
_每 = 字式('每一個')
_走的樣子 = {'靠近': 'toward each other', '離開': 'in opposite directions', '同向': 'in the same direction'}

@lru_cache(None)
def _會走(w: str) -> bool:
    import 文法部件
    import 詞形
    原 = 詞形.動詞原形(w.lower()) or w.lower()
    return 原 in (*字('出發'), *字('沒走'), *字('追'), *字('也是走')) or (文法部件.走動(原) and '車' not in 文法部件.型別(w.lower()))
_他們 = 'They'

def _走掉了() -> str:
    import 詞形
    return 詞形.動詞變化('leave')['過']

def _數們(句: str) -> list:
    import 數
    import 單位換算
    出 = []
    for n in reversed(數.吃數(句)):
        if 句[n.起:n.迄].lower() in ('a', 'an'):
            continue
        m = re.match(f'[ -](?:an? )?(?P<單>[a-z]+)(?: (?:{_每}|an?) (?P<每>[a-z]+))?', 句[n.迄:])
        單, 每 = (單位換算.單位(m[k]) if m and m[k] else None for k in ('單', '每'))
        長 = 單 is not None and 單.dim.startswith('長度')
        if 句[n.起:n.迄].lower() == 'one' and (not (長 or (單 is not None and 單.dim.startswith('時間')))):
            continue
        if 長 and 每 is not None and 每.dim.startswith('時間'):
            出.append((n.起, n.迄 + m.end(), n.值, '速', m[0][1:]))
        elif 長 or (單 is not None and 單.dim.startswith('時間')):
            出.append((n.起, n.迄 + m.end('單'), n.值, '長' if 長 else '時', m['單']))
        elif 出 and re.fullmatch(',? and ', 句[n.迄:出[-1][0]]) and (出[-1][3] == '速'):
            出.append((n.起, n.迄, n.值, '速', 出[-1][4]))
        else:
            出.append((n.起, n.迄, n.值, '個', m['單'] if m else ''))
    return 出[::-1]

def _是長度(w: str) -> bool:
    import 單位換算
    return bool(w and (u := 單位換算.單位(w)) and u.dim.startswith('長度'))

def _是時間(w: str) -> bool:
    import 單位換算
    return bool(w and (u := 單位換算.單位(w)) and u.dim.startswith('時間'))

def 幾個的(單: str) -> str:
    import 單位換算
    u = 單位換算.單位(單)
    return u.english[1] if u else 單

def _找(句: str, 類們) -> str:
    return next((k for k, 們 in 類們.items() for x in 們 if re.search(f'(?i)\\b(?:{x})\\b', 句)), '')

def _到動詞(文: str) -> str:
    字們 = 文.split()
    if len(字們) > 1 and 字們[0][:1].isupper() and (字們[0].lower() not in ('a', 'an', 'the', 'two', 'one', 'another', 'his', 'her', 'their', 'my')) and (not 字們[0].endswith('s')):
        return ' '.join(字們[:2 if re.fullmatch('[A-Z]', 字們[1]) else 1])
    k = next((i for i, w in enumerate(字們) if i and (_會走(w) or w[0].isdigit() or w in ('at', 'is', 'are', 'has', 'that'))), None)
    return ' '.join(字們[:k]) if k else ''

def _誰的快慢(句: str, 前迄: int, 起: int) -> str:
    段 = re.split(',? and (?!a |an |the )|,? while |,? but |, ', 句[前迄:起])[-1] if not re.match(',? and (?:a|an|the) ', 句[前迄:起]) else re.sub('^,? and ', '', 句[前迄:起])
    段 = re.sub('(?i)^from that moment,?\\s*', '', 段.strip())
    誰 = _到動詞(段 + ' at') if 段 else ''
    return '' if len(誰.split()) > 4 or re.search('\\d|\\b(?:towards?|apart|away|in|from|along)\\b', 誰) or re.match(f"(?i)(?:two|{字式('做事的代名詞')}|both|their|the two|and|at)\\b", 誰) or (' and ' in 誰) or _會走(誰.split()[0] if 誰 else 'x') else 誰

def _正名(誰: str) -> str:
    m = re.match('(?i)(?P<哪>one(?: of them)?|the other|another|the first|the second)(?: one)?(?: (?P<名>[a-z]+))?$', 誰)
    if m:
        後 = bool(re.search('(?i)other|second', m['哪']))
        return f"The {('second' if 後 else 'first')} {m['名']}" if m['名'] else 'The latter' if 後 else 'The former'
    誰 = re.sub('^(?i:an?|the) ', 'The ', 誰)
    return 誰[:1].upper() + 誰[1:]

def _一個(名: str) -> str:
    import 詞形
    單 = 詞形.幹(名) or 名
    return 單[:-1] if 單 == 名 and 名.endswith('s') else 單

def _哪兩個(句: str) -> tuple:
    首 = re.sub('^(?:(?:At|On|From) [^,]+,|From that moment,?|Starting together,|Then,|Now,)\\s*', '', 句)
    if re.match(f"(?i:{字式('做事的代名詞')}|both) ", 首):
        return (_他們, [])
    m = re.match('(?i)(?:the )?(?:two|2) (?P<群>.+)$', _到動詞(首))
    if m:
        *前, 末 = m['群'].split()
        單 = ' '.join([*前, _一個(末)])
        return (m[0], [f'The first {單}', f'The second {單}'])
    if ' and ' not in 首:
        return None
    甲, 後 = 首.split(' and ', 1)
    if any((_會走(w) for w in 甲.split()[1:])) or len(甲.split()) > 4:
        return None
    冠 = re.match('(?i)(?:an?|the) ', 甲)
    乙 = _到動詞(後)
    if not 乙 or len(乙.split()) > 4 or (not 冠 and (not 乙[0].isupper())):
        return None
    return (f'{甲} and {乙}', [_正名(x) if re.match('(?i)(?:an?|the) ', x) else f'The {x}' if x[0].islower() else x for x in (甲, 乙)])

def _不會動(誰: str) -> bool:
    import 文法部件
    小字 = {'two', 'the', 'and', 'an', *用處的字('做事的代名詞')}
    種 = {x for w in re.findall('[a-z]+', 誰.lower() if not re.fullmatch('[A-Z][a-z]+ and [A-Z][a-z]+', 誰) else '') if len(w) > 1 and w not in 小字 for x in 文法部件.型別(w)}
    return bool(種) and (not 種 & {'人', '動物', '車'})

def _寫(句: str, x) -> str:
    return f"{re.split('[ -]', 句[x[0]:x[1]])[0]} {(x[4] if x[2] == 1 else 幾個的(x[4]))}"

def _誰在前面(句: str, 長) -> tuple:
    頭, 尾 = (句[:長[0]].strip(), 句[長[1]:].strip(' .'))
    甲 = _到動詞(頭) if len(頭.split()) > 1 else ''
    if not 甲 or ' and ' in 甲:
        return ''
    m = re.match(f"(?:{'|'.join((*字('在前面'), *字('在後面'), *字('先走')))})\\b(?: (?:of|on|over))?(?: (?P<乙>(?:the |an? )?[A-Za-z]+(?: [A-Za-z]+)?))?$", 尾)
    if not m:
        return ''
    if (追 := re.search(f"\\b(?:{'|'.join((f'{x}|{x}s|{(x[:-1] if x[-1] == chr(101) else x)}ing' for x in 字('追')))}) (?P<乙>(?:the |an? )?[A-Za-z]+(?: [a-z]+)??)(?: (?:that|who|which))?(?: is)?$", 頭)):
        return _正名(追['乙'])
    if any((尾.startswith(x) for x in 字('在後面'))):
        return _正名(m['乙']) if m['乙'] else ''
    return _正名(甲)

def _說的是鐘面(句: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    行 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    return any((r['角色'] == '主' and 詞.get(r['誰'], {}).get('型別') in ('地方', '時間', '東西', '組織') for r in 語.取欄(行, '角')))

def _都走向對方(句: str, 速: list, 誰們: list) -> bool:
    們 = [re.search('(?i)\\btowards? (?P<往>the [a-z]+|it|him|her|[A-Z][a-z]+)\\b', 句[速[i - 1][1] if i else 0:速[i][0]]) for i in (0, 1)]
    return all(們) and all((m['往'].lower() in ('it', 'him', 'her', 'the other', 'the first', 'the second', 對.lower()) for m, 對 in zip(們, 誰們[::-1])))

def _同一個地方(句: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    行 = 接基本行.基本行(句) if ' one ' in 句 else []
    地 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] == '地方'}
    return [int(n['位']) for n in 語.取欄(行, '數') if n['原字'] == 'one' and n['跟'] in 地 and n['位'].isdigit()]

def 拆(句: str) -> list:
    if not re.search('[a-z]', 句) or re.search('[\\u4e00-\\u9fff]', 句) or 句.rstrip().endswith('?') or re.search('\\bx (?:hours?|minutes?|seconds?)\\b', 句):
        return []
    if __import__('概念.行成事實_水流', fromlist=['拿開']).拿開(句):
        return []
    一處, 文 = (_同一個地方(句), 句)
    for 位 in 一處[::-1]:
        文 = f"{文[:位]}the same{文[位 + len('one'):]}"
    文 = re.sub('\\bback to back\\b', 'side by side', re.sub('\\bone another\\b', 'each other', 文))
    字們 = {*re.findall("[a-z']+", 文.lower())}
    數們 = _數們(句)
    速, 長 = ([x for x in 數們 if x[3] == 種] for 種 in ('速', '長'))
    if [x[3] for x in 數們] == ['時'] and (not 字們 & {*字('看不懂')}) and ("n't" not in 文) and (not 句.rstrip('.').endswith(' ahead')) and (not _說的是鐘面(句)) and (前 := _誰在前面(句, 數們[0])):
        return [(段([(f'{前} is ', None), (_寫(句, 數們[0]), 數們[0][0]), (' ahead.', None)]), [])]
    if 字們 & {*字('看不懂')} or "n't" in 文 or any((x[3] == '時' for x in 數們)) or any((x[3] == '個' and x[2] != 2 for x in 數們)) or (len(速) > 2) or (len(長) > 1):
        return []
    兩 = _哪兩個(文)
    頭 = len(兩[0]) + 文.index(兩[0]) if 兩 and 兩[0] in 文 else 0
    誰們 = [_誰的快慢(句, 速[i - 1][1] if i else 頭, x[0]) for i, x in enumerate(速)]
    方 = [m for w in 字('對面') for m in re.finditer(f'\\b{w}\\b', 文)]
    向 = 方向(文) or (('離開' if 字('對面')[方[0][0]] == 方[1][0] else '同向' if 方[0][0] == 方[1][0] else '?') if len(方) == 2 else '')
    if not 向 and (互 := re.search('\\b([A-Z][a-z]+|the [a-z]+) [^,.]*?\\btowards? ([A-Z][a-z]+|the [a-z]+)\\b[^.]*?,? (?:and|while) \\2 [^,.]*?\\btowards? \\1\\b', 文, re.I)):
        向 = '靠近'
        文 = f'{互[1]} and {互[2]} walk'
        兩 = _哪兩個(文)
    if len(速) == 1 and (各 := re.match(f'{_每}(?: of them)? (?P<動>[a-z]+) towards? the other at ', 句, re.I)) and _會走(各['動']):
        x = 速[0]
        return [(段([(f'{_他們} travel toward each other.', None)]), []), *((段([(f'The {哪} travels at ', None), (句[x[0]:x[1]], x[0]), ('.', None)]), []) for 哪 in ('former', 'latter'))]
    if not 向 and len(速) == 2 and all(誰們) and _都走向對方(句, 速, 誰們):
        向 = '靠近'
    if 向 == '?' or (方 and len(方) != 2) or (向 == '靠近' and (not 速) and (not 長) and re.search('\\b(?:sit|sits|sat|sitting|seated|stand|stands|stood|standing)\\b', 文, re.I)):
        return []
    隔 = bool(長) and bool(re.match(f"(?:-[a-z]+)? ?(?:{'|'.join(字('隔著'))})\\b", 句[長[0][1]:]))
    if 長 and (not 隔) and (not 速) and (not 向) and (前 := _誰在前面(句, 長[0])):
        if (m_b := re.search('(?i)\\bahead of (?:a |the )?(second [a-z]+)\\b', 句[長[0][1]:])):
            首名 = re.sub('(?i)^the ', 'The first ', 前)
            return [(段([(f'{首名} is ', None), (_寫(句, 長[0]), 長[0][0]), (f' ahead of the {m_b[1].lower()}.', None)]), [])]
        return [(段([(f'{前} is ', None), (_寫(句, 長[0]), 長[0][0]), (' ahead.', None)]), [])]
    if 長 and (not 隔) and (len(速) == 1) and (not 向) and (m_a := re.match('(?i)(?:ahead|in front)\\b', 句[長[0][1]:].strip())) and (前 := _到動詞(句[:長[0][0]].strip())):
        前 = _正名(前)
        動 = m[1] if (m := re.search('\\band ([a-z]+) at\\b', 句[長[0][1]:速[0][0]])) and _會走(m[1]) else 'travels'
        x = 速[0]
        return [(段([(f'{前} is ', None), (_寫(句, 長[0]), 長[0][0]), (' ahead.', None)]), []), (段([(f'{前} {動} at ', None), (句[x[0]:x[1]], x[0]), ('.', None)]), [])]
    if 長 and (not 隔) and (向 == '靠近') and re.search('opposite ends', 文):
        隔 = True
    if 長 and (not 隔) or (隔 and (not (兩 or 速))) or (not 向 and (not 速) and 兩 and _不會動(兩[0])):
        return []
    同時 = re.search('\\bsame time\\b', 文)
    出發 = '|'.join((f'{x}s?' for x in (*字('出發'), 'leave', 'take off', 'set (?:out|off)')))
    地 = re.search(f"\\b(?:from|at|leaves?|{_走掉了()}|(?:{出發})(?: [a-z]+ing)? in|out of) the same (?!(?:{'|'.join(字('不是地方'))})\\b)[a-z]+", 文) or _找(文, {'同處': 字('同處')}) or ((向 or 同時 or (not re.search('\\b(?:leave|take|set|depart)', 文))) and re.search(f'\\b(?:{出發})\\b(?: [a-z]+ing)?(?: (?:at|from|in))? (?:the|an?) (?!same|opposite)[a-z]+', 文))
    if not 向 and 地 and _找(文, {'同': 字('同一條路')}):
        向 = '同向'
    if 向 == '靠近' or (any(誰們) and (not re.search('\\bsame\\b', 文))):
        地 = None
    if len(速) == 2 and all(誰們) and (not (向 or 隔 or 地)) and (_正名(誰們[0]) != _正名(誰們[1])):
        向 = '各走'
    if 地 and (not 向) and (not 速) and (not re.search(f"\\b(?:{'|'.join(字('出發'))})ing\\b", 文)) and (not re.match(f'(?:{出發})\\b', 文[文.index(兩[0].split()[-1]) + len(兩[0].split()[-1]):].strip() if 兩 and 兩[0] != _他們 else 文.partition(' ')[2])):
        return []
    if not (向 or 隔 or (地 and 兩)) and (not (速 and (len(誰們) == 2 and (not any(誰們)) and (not (兩 and 兩[1])) or any((_正名(x) in ('The former', 'The latter') or re.match('(?i)(?:one|another|the other) ', x) for x in 誰們 if x))))):
        return []
    if any((x and (not re.match('(?i)(?:(?:an?|the|one|another|his|her|my) )?(?!(?:speed|rate|for|at|in|on|its|their|then|when|if|after)\\b)[a-z]+', x)) or re.search('(?i)\\b(?:speed|rate|pace)\\b', x) for x in 誰們)) or (速 and (not any(誰們)) and (not 兩) and (not re.match('Their ', 句))):
        return []
    if any(誰們) and (not all(誰們)) and (len(速) == 2) or (向 and len(速) == 1 and (not 誰們[0])):
        return []
    if not 兩 and (not any(誰們)) and (向 or 隔):
        return []
    主, 名 = 兩 or (_他們, [])
    名 = [_正名(x) for x in 誰們] if any(誰們) else 名 or ['The former', 'The latter']
    怎麼走 = [m[1] if x and (m := re.search(f'{re.escape(x)} ([a-z]+)\\b', 句[速[i - 1][1] if i else 0:速[i][0]])) and _會走(m[1]) and (not re.match(f'(?:is|are|leaves?|{_走掉了()}|{出發})$', m[1])) else 'travels' for i, x in enumerate(誰們)]
    快們 = [(段([(名[i], None), (f' {怎麼走[i]} at ', None), (句[x[0]:x[1]] if x[1] - x[0] > len(x[4]) else f'{句[x[0]:x[1]]} {x[4]}', x[0]), ('.', None)]), [('值', '1', 句.index(誰們[i]))] if 誰們[i].lower().startswith('one') and 誰們[i] in 句 else []) for i, x in enumerate(速)]
    if len(快們) == 1 and 誰們[0] and (向 != '靠近') and (往 := re.search('\\btowards? (?:[A-Z][a-z]+|it|him|her|the [a-z]+(?: [a-z]+)?)(?= at )', 句[:速[0][0]])):
        x = 速[0]
        快們 = [(段([(名[0], None), (f' {怎麼走[0]} ', None), (往[0], 往.start()), (' at ', None), (句[x[0]:x[1]], x[0]), ('.', None)]), 快們[0][1])]
    向 = 向.replace('各走', '')
    件 = [x for x in (隔 and '隔', not 隔 and 地 and '地', 向 and '向') if x]
    if not 件:
        return 快們
    他們 = bool(兩) and bool(re.match('(?i)(?:an?|the) .* and ', 主)) or bool(any(誰們) and (not 兩))
    塊 = [(_他們 if 他們 else 主[0].upper() + 主[1:], None if 他們 else 0)]
    if 隔:
        塊 += [(' start ' if 向 or 塊[0][0] == _他們 else ' are ', None), (_寫(句, 長[0]), 長[0][0]), (' apart', None)]
    elif 地:
        塊 += [(' start at the same place', None)]
    if 向:
        塊 += [((' and' if len(件) > 1 else '') + f' travel {_走的樣子[向]}', None)]
    關 = (段([*塊, ('.', None)]), [('值', '2', x[0]) for x in 數們 if x[3] == '個' and 'wo' not in 塊[0][0]] + [('值', '1', 位) for 位 in 一處])
    出 = [*快們, 關] if 他們 else [關, *快們]
    return 出 if len(出) > 1 or str(出[0][0]) != 句 else []

def 是哪兩個(句: str, 帳) -> list:
    m = re.match('The (?P<哪>former|latter) (?P<動>[a-z]+)(?P<往> towards? [^.]+?)? at (?=\\d|[a-z]+)', 句)
    if not m:
        return []
    們 = [*dict.fromkeys((帳.填.get(x, x) for f in 帳.事實 if f[0] == '相隔' and f[6] != '走向' for x in f[3:5]))]
    們 = [*dict.fromkeys((y for x in 們 for y in x.split('+') if y in 帳.提過))] or [x for x, d in 帳.提過.items() if d.多 and d.類 != '單位' and any((f[0] in ('移轉', '量', '尺寸') and x in f[3:] for f in 帳.事實))]
    if len(們) not in (1, 2):
        return []
    後 = m['哪'] == 'latter'
    字們 = [帳.提過[x].字 for x in 們]
    if len(們) == 1 and re.match('(?i)^first ', 字們[0]):
        們 = [*們, *[x for x, d in 帳.提過.items() if x != 們[0] and re.match('(?i)^second ', d.字)]]
        字們 = [帳.提過[x].字 for x in 們]
    if len(們) == 2:
        名 = 字們[後] if 字們[後][0].isupper() else f'The {字們[後]}'
    else:
        *前, 末 = 字們[0].split()
        名 = f"The {('second' if 後 else 'first')} {' '.join([*前, _一個(末)])}"
    return [(段([(名, None), (f" {m['動']}{m['往'] or ''} at ", None), (句[m.end():], m.end())]), [])]
是長度 = _是長度
是時間 = _是時間
數們 = _數們
會走 = _會走

def 方向(文):
    return _找(文, 字('方向'))
