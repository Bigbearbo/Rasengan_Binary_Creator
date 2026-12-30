# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_問來回 = '(?i)^(?:how (?:many (?P<單>[a-z]+)|long|far) (?:is|was|does|will) (?:the|a|one|it) (?:entire |whole |full )?round[ -]trip(?: be)?|what (?:is|was) the (?:total )?distance (?:of|for|covered (?:on|during|in)) (?:the|a) round[ -]trip|what (?:total )?distance (?:is|was) covered (?:on|during|in) (?:the|a) round[ -]trip)(?: in (?P<單二>[a-z]+))?\\??$'

def 是長度(字: str) -> bool:
    import 單位換算
    from 基本.查 import 字的用處
    單 = 單位換算.單位(字)
    return '街上量路的' in 字的用處(字) or (bool(單) and 單.dim.startswith('長度'))

def _長度的(題: str) -> str:
    們 = {w for w in re.findall('(?:\\d|\\b[a-z]+)[ -]([a-z]+)\\b', 題) if 是長度(w)}
    return '(?:' + '|'.join(sorted({x for w in 們 for x in (w, w.rstrip('s'))}, key=len, reverse=True)) + ')' if 們 else '(?!)'

def _有回來(句們: list) -> bool:
    from 基本.查 import 字的用處
    return any(({'回來', '自己就是回來'} & 字的用處(w) for s in 句們 for w in re.findall('[a-z]+', s.lower()) for w in (w, w.rstrip('s'), w.removesuffix('ed'))))

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or not re.search('(?i)\\bback\\b|\\bround[ -]trip|\\bhome\\b|\\breturn(?:s|ed)?\\b|\\bretraced?s?\\b|\\beach way\\b|\\bthere and back\\b|\\b(?:outward|out|one way) and\\b|\\bfrom .+ to ', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if not 身 or (not 問.endswith('?') and (not re.search('(?i)\\b(?:makes?|made) a return (?:journey|trip) of (?:equal|the same) (?:length|distance)\\b', ' '.join(身)))):
        return 題
    長 = _長度的(題)
    身 = [re.sub('\\bretrace(?P<尾>[sd]?) (?:the|his|her|its|their) (?:(?:entire|whole|exact|same|full) )*(?:path|route|way|road|steps|trail|journey|trip)(?=\\.$)', lambda m: {'s': 'returns', 'd': 'returned', '': 'return'}[m['尾']] + ' along the same route', s) for s in 身]
    身 = [re.sub(f'(?i)(\\d {長}) (?:outward|out|one way)(?=,? (?:and|then) )', '\\1', s) for s in 身]
    身 = [re.sub(f'\\b(?:takes|took|uses|used) an? (\\d[\\d.]*)-({長}) (?:road|route|path|trail|way) back(?: home)?\\b', lambda m: f"travels {m[1]} {m[2].rstrip('s')}s back", s) for s in 身]
    身 = [re.sub('^((?P<主>(?:An?|The|His|Her) [a-z]+|[A-Z][a-z]+|He|She|It) .*\\d [^,]*?),? and (?:then )?(?:makes?|made) a return (?:journey|trip) of (?:equal|the same) (?:length|distance)\\.$', lambda m: f"{m[1]}. {re.sub('^An? ', 'The ', m['主'])} returns along the same route.", s) for s in 身]
    身 = [re.sub('(?i)\\b(?:makes?|made) a return (?:journey|trip) of (?:equal|the same) (?:length|distance)\\b', 'returns along the same route', s) for s in 身]
    身 = [re.sub('^(?!From |Out of |Of |In |On |At |After )((?P<主>(?:An?|The|His|Her) [a-z]+|[A-Z][a-z]+|He|She|It) .*\\d [^,]*?)(?:,? and (?:then )?|, then )(return(?:s|ed)?\\b[^,]*\\.|[a-z]+ the same (?:distance|way) back\\.)$', lambda m: f"{m[1]}. {re.sub('^An? ', 'The ', m['主'])} {m[3]}", s) for s in 身]
    身 = _同一段再走一次(身, 問)
    身 = [f"{m['乙'][0].upper()}{m['乙'][1:]} is {m['多']} from {m['甲']}." if (m := re.fullmatch(f'(?i:it) is (?P<多>\\S+ {長}) from (?P<甲>[^,]+?) to (?P<乙>[^,]+)\\.', s)) else s for s in 身]
    離 = [m for s in 身 if (m := re.fullmatch(f'(?P<甲>[^,]+?) (?:is|was) \\S+ (?P<單>{長}) (?:away )?from (?P<乙>[^,]+)\\.', s))]
    if len(離) == 1:
        地 = 離[0]['甲'][0].lower() + 離[0]['甲'][1:] if 離[0]['甲'].startswith('The ') else 離[0]['甲']
        身 = [re.sub('\\bthere and back\\b', f'to {地} and back', s) for s in 身]
    要來回 = bool(re.search('(?i)\\bround[ -]trip|\\bin all\\b|\\bin total\\b|\\baltogether\\b|\\btotal distance\\b', 問))
    單程 = [i for i, s in enumerate(身) if re.search(f'\\d {長} each way\\.$', s)]
    if 要來回 and len(單程) == 1 and (not re.search('(?i)round[ -]trips?\\b', ' '.join(身))) and (m := re.fullmatch('(?P<主>(?:An?|The|His|Her) [a-z]+|[A-Z][a-z]+|He|She|It) (?P<動>[a-z]+) (?P<多>.+?) each way\\.', 身[單程[0]])):
        身[單程[0]:單程[0] + 1] = [f"{m['主']} {m['動']} {m['多']}.", f"{re.sub('^An? ', 'The ', m['主'])} {m['動']} back."]
        問 = re.sub('(?i) (?:on|in|during|for) (?:the|a|one|each) round[ -]trip(?=\\?)', ' in all', 問)
    if (n := re.match(_問來回, 問)):
        單們 = {x for s in 身 for x in re.findall(f'\\d ({長})\\b', s)}
        單 = n['單'] or n['單二'] or (單們.pop() if len(單們) == 1 else '')
        主 = re.match('(?:An?|The) (?P<誰>[a-z]+) |(?P<名>[A-Z][a-z]+) ', 身[0])
        if 單 and _有回來(身) and 主:
            問 = f"How many {(單 if 單.endswith('s') else 單 + 's')} does {('the ' + 主['誰'] if 主['誰'] else 主['名'])} travel in all?"
        elif 單 and len(離) == 1:
            身.append(f"The driver makes a round trip from {離[0]['乙']} to {地}.")
            問 = f"How many {(單 if 單.endswith('s') else 單 + 's')} does the driver travel in total?"
    return ' '.join(_換車回來(身, 問))

def _同一段再走一次(身: list, 問: str) -> list:
    import 題文正規
    from 幾段路 import 走一樣遠
    問字 = set(re.findall('[a-z]+', 問.lower()))
    if 問字 & {'speed', 'rate', 'fast', 'per', 'long', 'time', 'hours', 'minutes', 'return', 'returning', 'back', 'way', 'farther', 'further', 'more', 'home', 'apart'}:
        return 身
    身 = 題文正規.切句(' '.join(身))
    去回 = '(?i)^(?:then )?(?:the [a-z]+|[a-z]+) (?:returns?|returned|makes? a return\\b|made a return\\b|retraces?|retraced|[a-z]+ (?:the same distance )?back\\b)[^\\d]*\\.$'
    們 = [i for i, s in enumerate(身) if i and re.match(去回, s) and 走一樣遠(s) and (not re.search('(?i)\\b(?:not|never|different|half|part)\\b', s))]
    if len(們) != 1:
        return 身
    i = 們[0]
    前 = 身[i - 1]
    if not re.search('(?i)\\b(?:per hour|an hour|per minute|a minute|per second|a second|km/h|mph|m/s)\\b', 前) or not re.search('(?i)\\bfor \\d[\\d.]* (?:hours?|minutes?|seconds?)\\b', 前) or len(re.findall('\\d[\\d.]*', 前)) != 2:
        return 身
    return [*身[:i], re.sub('^An? ', 'The ', 前), *身[i + 1:]]

def _換車回來(身: list, 問: str) -> list:
    import 接基本行
    import 文法部件
    import 螺旋語 as 語
    import 詞形
    from 基本 import 查
    from 基本.查 import 動作類
    回 = [(i, m) for i, s in enumerate(身) if (m := re.fullmatch('(?P<前>.*?)(?P<接>,? and (?:then )?|^(?:Then |Later )?(?P<主>[A-Z][a-z]+|he|she|it|they|(?:[Tt]he|An?) [a-z]+) )(?P<動>[a-z]+) (?:an?|the|his|her) (?P<車>[a-z]+) (?:back(?: home)?|home)(?P<後>[^,\\d]*)\\.', s)) and '車' in 文法部件.型別(m['車'])]
    問的 = re.fullmatch('(?i)how (?:far|many [a-z]+) (?:does|did) (?P<誰>(?:the )?[a-z]+) (?P<動>[a-z]+)(?P<尾>[^?]*)\\?', 問)
    if len(回) != 1 or not 問的:
        return [*身, 問]
    i, m = 回[0]
    原 = lambda w: 詞形.動詞原形(w.lower()) or w.lower()
    類 = 動作類(原(m['動']))
    if 類 != '拿到' and (not (類 == '移動' and 查.動作是一種(原(m['動']), {'travel.v.05', 'operate.v.03'}))):
        return [*身, 問]
    去的 = [s for s in (*身[:i], m['前'] and m['前'] + '.') if s]
    誰 = re.match('(?:(?:The|A|An) )?([A-Z]?[a-z]+)', ' '.join(去的))
    同 = lambda x: not x or x.lower() in 查.用處的字('做事的代名詞') or (bool(誰) and x.split()[-1].lower() == 誰[1].lower())
    if not 同(m['主']) or not 同(問的['誰']):
        return [*身, 問]
    去動 = {d['原形'].lower() for s in 去的 for d in 語.取欄(接基本行.基本行(s), '動')}
    問動 = 原(問的['動'])
    回家 = lambda 動: [*身[:i], f"{m['前']}{m['接']}{動} home{m['後']}.", *身[i + 1:], 問]
    if 原(m['車']) in 去動:
        return 回家(m['車'] + 's')
    if 問動 in 去動 and 問動 != 原(m['動']) and (not 問的['尾'].strip()):
        return [*身[:i], *([m['前'] + '.'] if m['前'] else []), *身[i + 1:], 問]
    if 問動 == 'travel':
        return 回家('travels' if 詞形.動詞變化(原(m['動'])).get('三') == m['動'] else 'traveled')
    return [*身, 問]

def 走完全程(題: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 詞形
    from 基本.查 import 動作類
    import 題文正規
    if 接基本行.中文題(題) or not re.search('(?i)\\bstop|\\bnon-?stop\\b|\\b(?:must|has to|have to|needs? to)\\b', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if not re.match('(?i)how (?:long|many [a-z]+) (?:will|does|did|would) ', 問) or not re.search('(?i) (?:take|last)\\b', 問):
        return 題
    長 = _長度的(題)
    走的 = {d['原形'] for s in 身 for d in 語.取欄(接基本行.基本行(s), '動') if 動作類(d['原形']) == '移動'}
    問 = re.sub('\\bthe ([a-z]+)(?= (?:take|last)\\b)', lambda m: 'the trip' if m[1] in 走的 else m[0], 問)
    新 = [re.sub('(?i),? (?:without (?:any |a |making (?:any |a )?)?(?:stops?|stopping|breaks?)|non-?stop)\\b', '', s) for s in 身]
    新 = [s for s in 新 if not re.fullmatch("(?i)(?:it|he|she|they|the [a-z]+) (?:does not|doesn't|did not|didn't|never|do not|don't) (?:make any )?stops?\\.", s)]
    if not 新 or re.search('(?i)\\b(?:stop|rest|break|wait)', ' '.join(新)):
        return 題

    def 平白(m):
        return f"{m['誰']} {詞形.動詞變化(m['動'].lower()).get('三') or m['動']} {m['多']}"
    新 = [re.sub(f'^(?P<誰>(?:An?|The|His|Her) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+|He|She|It) (?:must|has to|needs to) (?P<動>[a-z]+) (?P<多>\\S+ {長}\\b)', 平白, s) for s in 新]
    return ' '.join([*新, 問]) if len(re.findall(f'\\d {長}(?!\\w|/| (?:per|an|each) )', ' '.join(新))) == 1 else 題

def 這趟多久(題: str) -> str:
    import 接基本行
    import 題文正規
    import 拔問
    from 事實_做量 import 是一趟
    if 接基本行.中文題(題) or 'duration' not in 題:
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if not 拔問.是問(問):
        return 題
    頭 = '(?i:what (?:is|was|will be) |[a-z]+ )(?:the |its |their |his |her )?(?:total |entire |whole |full )?'
    m = re.fullmatch(f"{頭}(?P<趟>[a-z]+)(?:'s)? duration,? in (?P<單>minutes|hours)[.?]", 問) or re.fullmatch(f'{頭}duration of the (?P<趟>[a-z]+),? in (?P<單>minutes|hours)[.?]', 問)
    return ' '.join([*身, f"How many {m['單']} does the {m['趟']} take?"]) if m and 是一趟(m['趟']) else 題
