# -*- coding: utf-8 -*-
import functools
import json
import re
from pathlib import Path
import 字義
import 移轉字
import 詞形
from 基本.查 import 查行, 字式
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _或(詞們) -> str:
    return '(?:' + '|'.join(sorted(map(re.escape, 詞們), key=len, reverse=True)) + ')'
_冠 = '(?:the|a|an|this|that|his|her|their|its|our|my|one)'
_旁介 = ('beside', 'near', 'behind', 'under', 'along')
_地 = f"(?P<介>in|on|at|inside|aboard|{'|'.join(_旁介)}) (?:{_冠} (?P<處修>(?:[a-z]+ ){{0,2}}?)(?P<處>[a-z]+)|(?P<名>[A-Z][a-z]+(?: [A-Z][a-z]*)*))"
_物 = '(?P<物>(?:(?!of )[a-z]+ ){0,2}?(?!of\\b)(?:[a-z]+|[A-Z]{2,}s))(?<!ing)(?: of (?P<的>[a-z]+))?'
_放在那裡 = f"(?: (?:in stock|in inventory|at opening|on display|on hand|(?:on|in|at|inside) (?:its|the) (?P<裡>[a-z]+)|{_或(_表['放著'])}(?: inside)?))?"
_在這裡 = {*_表['本來在'], *(x.replace('were ', 'are ', 1) for x in _表['本來在'])}
_起 = (re.compile(f'^There (?:were|are) (?P<n>\\d+) {_物}(?: [a-z]+ing)? {_地}\\.$'), re.compile(f'^(?P<n>\\d+) {_物} {_或(_在這裡)} {_地}\\.$'), re.compile(f"^(?P<名>[A-Z][a-z]+(?: [A-Z][a-z]*)+) (?:now )?{_或(_表['本來有'])} (?P<n>\\d+) {_物}{_放在那裡}\\.$"), re.compile(f"^(?P<誰有>(?:The |A |An )?[A-Za-z]+|My [a-z]+) (?:{_或(_表['本來有'])}) (?P<n>\\d+) {_物} (?P<介>in|on|at) {_冠} (?P<處修>(?:[a-z]+ ){{0,2}}?)(?P<處>[a-z]+)\\.$"), re.compile(f"^(?:The|A|An|One|Our|My|His|Her|Their|[A-Z][a-z]+'s) (?P<處修>(?:[a-z]+ ){{0,3}}?)(?P<處>[a-z]+) (?:[a-z]+ly |now |already )?{_或(_表['本來有'])} (?P<n>\\d+) {_物}{_放在那裡}\\.$"), re.compile(f"^It (?:{_或(_表['本來有'])}|(?:left|set out|started|sailed)(?: [a-z]+)? with) (?P<n>\\d+) {_物}\\.$"))

def _單(字: str) -> str:
    if 字[:1].isupper() and ' ' in 字:
        return 字.lower()
    return 詞形.幹(字.lower()) or 字.lower()

def _原形(片: str) -> str:
    頭, *尾 = 片.lower().split()
    return ' '.join([詞形.動詞原形(頭) or 頭, *尾])

@functools.lru_cache(None)
def _是人(物: str) -> bool:
    from 大類小類 import _是一種
    return 物.lower() == 'people' or _單(物) == 'people' or _是一種(_單(物), 'person')

@functools.lru_cache(None)
def _是一群(字: str) -> bool:
    from 世界事實 import _上位含
    return bool(_上位含(字, 'group')) or bool(_上位含(字, 'organization'))

@functools.lru_cache(None)
def _會自己動(物: str) -> bool:
    from 大類小類 import _是一種
    from 文法部件 import 型別
    return '度量' not in 型別(_單(物)) and (_是人(物) or any((_是一種(_單(物), 類) for 類 in ('animal', 'vehicle'))))

@functools.lru_cache(None)
def _是地方名(名: str) -> bool:
    from 大類小類 import _是一種
    from 文法部件 import 型別
    return len(名.split()[-1]) == 1 or any(('地方' in 型別(w) or any((_是一種(w, 類) for 類 in ('facility', 'structure', 'area', 'body_of_water', 'geological_formation'))) for w in 名.lower().split() if len(w) > 1))
_別名 = {}

def _起頭(句: str, 前句: str):
    前, 有, 後 = 句.partition(', ')
    句 = _去時候((後 if 有 and 前.split()[0] in ('At', 'In', 'On', 'By', 'During') and (not _有數(前)) else 句).rstrip('.')) + '.'
    裝著 = bool(re.search(' (?:held|contained|stored|housed|stocked) \\d', 句))
    for 式 in _起:
        if (m := 式.match(句)):
            d = m.groupdict()
            名, 處 = (d.get('名'), d.get('處'))
            if 名:
                _別名[名] = {d['裡']} if d.get('裡') else set()
                return (d['n'], d['物'], d.get('介') or 'at', 名) if _是地方名(名) else None
            if '處' not in d:
                前 = re.match(f'^(?:The|A|An) (?:[a-z]+ ){{0,2}}?(?P<處>[a-z]+) (?:is|was|sits|stands|sat|stood|hangs)\\b[^\\d]*\\.$', 前句)
                if not 前:
                    return None
                處 = 前['處']
            if (有 := d.get('誰有')) and (not (_是人(有.split()[-1].lower()) or (有[0].isupper() and ' ' not in 有 and (有 not in ('There', 'It', 'They', 'She', 'He'))))) and (not re.search(' (?:the|its) [a-z ]+\\.$', 句)):
                continue
            _別名[處] = {*([有.split()[-1].lower()] if 有 else []), *(d.get('處修') or '').split(), *([d['裡']] if d.get('裡') else []), *([d['的']] if d.get('的') else [])}
            return (d['n'], d['物'], {'aboard': 'on', 'inside': 'in'}.get(d.get('介'), d.get('介')) or 'in', 處) if 處 and (not 處.endswith('ly')) and (not _是人(處) or _是一群(處) or 裝著) and (處 != d['物']) else None
    return None

def _同樣(字: str, 物: str) -> bool:
    return not 字 or 字 == 'ones' or _單(字) == _單(物.split()[-1]) or (字 == 'people' and _是人(物.split()[-1]))

def _去哪(尾: str, 處: str) -> str:
    尾 = re.sub('\\bwith .*$', '', 尾).strip()
    if (名們 := dict(((介, 名) for 介, 名 in re.findall('\\b(from|to|into|out of|off|onto) (?:the |a |an )?([A-Z][a-z]+(?: [A-Z][a-z]*)*|[a-z]+)(?= |$)', 尾) if 介 not in ('off',)))):
        從 = {_單(x) for 介, x in 名們.items() if 介 in ('from', 'out of')}
        到 = {_單(x) for 介, x in 名們.items() if 介 not in ('from', 'out of')}
        if _單(處) in 從:
            return '從這裡'
        if _單(處) in 到:
            return '這裡'
        if len(從) and len(到):
            return '不清'
    m = re.search(f'\\b(?:to|into|onto|on|in|for|inside)(?: (?:{_冠}|another|the other))? (?:[a-z]+ )?([a-z]+)$', 尾)
    if re.search('\\b(?:to|into|onto|in|on) (?:another|the other|a different) ', 尾):
        return '別處' if re.search(f'(?:another|the other|a different) (?:[a-z]+ )?{re.escape(_單(處))}$', 尾) else '不清'
    if re.search('\\b(?:from|off|out of)\\b', 尾):
        從 = re.search(f'\\b(?:from|off|out of) (?:{_冠} )?(?:[a-z]+ )?([a-z]+)$', 尾)
        if not 從:
            return '這裡' if m and _單(m[1]) == _單(處) else ''
        return '從這裡' if _單(從[1]) == _單(處) and (not re.search('\\b(?:another|different|other)\\b', 尾)) else '從別處'
    if (m := (m or re.search('\\b(?:at|in|on)(?: [a-z]+){0,2} ([a-z]+)$', 尾))):
        if _單(m[1]) != _單(處) and re.search('\\b(?:at|in|on) ', 尾):
            if _是地方名(m[1]):
                return '在別處'
            if re.search('\\bat ', 尾):
                return '在那裡'
    return '' if not m else '這裡' if _單(m[1]) == _單(處) else '別處' if re.search('\\b(?:to|into|onto|for)\\b', 尾) else ''

def _自己(片們: list, 尾: str, 處: str) -> str:
    from 文法部件 import 自己走
    哪 = _去哪(尾, 處)
    if any((re.search(f"\\b{字式('經過')} (?:{_冠}|this|that) ", f'{x} {尾} ') for x in 片們)):
        return ''
    if 哪 == '不清':
        return ''
    if 哪 in ('別處', '從這裡'):
        return '出'
    if (受 := re.search(f'^(?:[a-z]+ )*?{_冠} (?:[a-z]+ )?([a-z]+)$', 尾)) and 哪 in ('', '在別處') and (not any((_原形(片) in _表['在哪裡上車都一樣'][:7] for 片 in 片們))) and (_單(受[1]) != _單(處)) and (not re.search('\\b(?:at|by|with|after|before) |.\\b(?:in|on) ', 尾)):
        向 = _自己(片們, re.sub(f'{_冠} (?:[a-z]+ )?[a-z]+$', '', 尾).strip(), 處)
        return '出' if 向 == '進' else ''
    在別處 = 哪 in ('在別處', '在那裡') and (not any((_原形(片) in _表['在哪裡上車都一樣'] for 片 in 片們)))
    if 在別處:
        return ''
    for 片 in 片們:
        原 = _原形(片)
        if 原 in 移轉字.地方字('自己走'):
            return '出' if 哪 not in ('這裡', '從別處') else ''
        if 原 in 移轉字.地方字('自己來'):
            return '進' if 哪 in ('這裡', '從別處') or not 原.endswith('into') else ''
        if (向 := 自己走(片.split()[0], 片.split()[1:])[1]):
            return {'離開': '出', '進來': '進'}[向] if not (向 == '離開' and 哪 in ('這裡', '從別處')) else ''
    import 文法部件
    if 哪 == '這裡' and 片們 and 文法部件.走動(文法部件._原(片們[0].split()[0])):
        return '進'
    頭, *後 = 片們[0].split() if 片們 else ['']
    if 後 and 文法部件.走動(文法部件._原(頭)):
        後 = ' '.join(後)
        return '出' if 後 in _表['往外'] and 哪 != '這裡' else '進' if 後 in _表['往裡'] else ''
    return ''

def _別人做(片們: list, 尾: str, 誰: str, 處: str, 物: str, 多: bool=False) -> str:
    from 大類小類 import _是一種
    原尾, 尾 = (尾, re.sub('\\bfor .*$', '', 尾).strip())
    哪, 人 = (_去哪(尾, 處), 誰.split()[-1].lower() if 誰 else '')
    主人 = 人 == 'it' or _單(人) == _單(處) or (人 in _別名.get(處, ()) and (not _是人(人)))
    if 尾 in ('outside', 'inside', 'back') and any((_原形(片) in 移轉字.地方字('搬') for 片 in 片們)):
        return '出' if 尾 == 'outside' else '進'
    from 大類小類 import _是一種 as 是
    from 文法部件 import 動型, 走動
    運 = next((原 for 片 in 片們 if (原 := _原形(片)) in ('drop off', 'deliver', 'pick up')), '')
    if 運 and 哪 != '這裡' and 是(處, 'vehicle') and (人 not in 移轉字.字['來拿的人']) and (not (誰 and _是人(物))):
        return '進' if 運 == 'pick up' else '出'
    if 運 == 'pick up' and 人 and 是(人, 'vehicle') and (not 是(處, 'vehicle')):
        return '出'
    if 哪 == '不清':
        return ''
    if re.fullmatch(f'for the (?:[a-z]+ )?{re.escape(處)}', 原尾) and 誰 and (_原形(片們[-1]) in 移轉字.地方字('放進來') or 動型(_原形(片們[-1]))[0] in ('做出', '用錢換進來')):
        return '進'
    if 尾 in _表['往外'] and (主人 or not 誰 or 人 in _表['自己人']) and any((_原形(片).split()[0] in 移轉字.地方字('搬') for 片 in 片們)):
        return '出'
    if not 誰 and _原形(片們[-1]) == 'send' and re.match('for [a-z]+$', 原尾):
        return '出'
    if _原形(片們[-1]) in ('catch', 'trap') and 誰 and (not 主人) and (not 是(處, 'container')):
        return '出'
    if _原形(片們[-1]) in ('put', 'place', 'pack', 'deposit') and 誰 and (哪 != '這裡') and ('back' not in 片們[0]) and (not 尾.endswith(' it')) and re.search('(?:^| )(?:in|on|into|onto) [a-z ]+$', 尾):
        return '出'
    if 誰 and (not 主人) and (人 not in _表['自己人']) and (哪 != '從這裡') and (_原形(片們[-1]).split()[0] in _表['弄掉自己的']):
        return ''
    for 片 in 片們:
        原 = _原形(片)
        from 概念.動作 import 做出來的, 是一組的成員
        if not 尾 and 原 == 'draw' and 是一組的成員(_單(物), _單(處)):
            return '出'
        if not 尾 and 做出來的(原, _單(物)):
            return '進'
        拿, 放 = (原 in 移轉字.地方字('拿出去'), 原 in 移轉字.地方字('放進來'))
        if 哪 == '從別處' and 拿 or (哪 == '在別處' and (放 or (原 in 移轉字.地方字('看誰做') and 誰 and (not 主人)))):
            return ''
        if 哪 in ('別處', '從這裡') and (拿 or 放 or 原.split()[0] in 移轉字.地方字('搬')):
            return '出' if 哪 == '從這裡' or not 誰 or 主人 or 拿 or (原.split()[0] in 移轉字.地方字('搬') and (not 放)) else ''
        if 原 in 移轉字.地方字('要說是誰') and 誰 and (not 主人) and (人 not in _表['自己人']):
            return ''
        if 原 in 移轉字.地方字('要說去哪') and (not 誰):
            return ''
        if 詞形.動詞原形(原.split()[0]) in ('buy', 'purchase') and (not 誰):
            return '出' if any((_是一種(處, 類) for 類 in _表['賣東西的地方'])) else '進' if any((處 == 類 or _是一種(處, 類) for 類 in ('farm', 'institution'))) else ''
        到手 = 動型(原)[0] == '拿到' and (not 走動(原)) and ((移轉字.動詞表().get(原) or ('', ''))[1] == '得') and (not 主人) and (人 not in _表['自己人'])
        if 到手 and 誰 and (_單(人) in 移轉字.字['來拿的人']) and (哪 in ('', '從這裡', '從別處', '在別處')):
            return '出' if 哪 == '從這裡' or (not 哪 and (not (多 and 放))) else ''
        if 到手 and 放 and (not 多) and (哪 != '這裡'):
            return ''
        if 原 in 移轉字.地方字('看誰做') and 誰:
            if 主人:
                return '進'
            if 人 in _表['自己人'] and (not 多) or 哪 == '這裡':
                return ''
            買 = 詞形.動詞原形(原.split()[0]) in ('buy', 'purchase')
            if 買 and 多 and (_單(人) not in 移轉字.字['來拿的人']):
                return '進'
            return '出' if not 買 or _單(人) in 移轉字.字['來拿的人'] or any((_是一種(處, 類) for 類 in _表['賣東西的地方'])) else ''
        if 原 == 'drop off' and _是人(物):
            return '出'
        if 拿:
            return '出' if 哪 != '這裡' else '進' if 原 in ('pack', 'drop', 'take') or re.search('\\b(?:into|onto|to) ', 尾) else ''
        if 放:
            return '' if 主人 and 原 in ('return', 'donate', 'deliver') else '進'
    頭, _, 小 = 片們[0].partition(' ')
    if 小 and (not 哪) and (誰 and _原形(頭) not in 移轉字.地方字('要說是誰') or (not 誰 and _原形(頭) in 移轉字.地方字('搬'))):
        return '出' if 小 in _表['往外'] else '進' if 小 in _表['往裡'] else ''
    return ''
_幾個 = f"(?P<n>\\d+)(?P<修>(?: {_或(_表['多的那幾個'])})*)"

@functools.lru_cache(None)
def _是時候(字: str) -> bool:
    import 到哪
    from 大類小類 import _是一種
    from 文法部件 import 型別
    return 字.lower() in _表['什麼時候的字'] or '時間' in 型別(字) or 到哪._是時間(字) or _是一種(字, 'meal')

def _去時候(句: str) -> str:
    import 到哪
    句 = re.sub(" (?:at|by|before|after|around) (?:(?:[a-z]+|\\d+) o'clock|\\d+:\\d\\d(?: [ap]\\.?m\\.?)?|(?:[a-z]+|\\d+) [ap]\\.?m\\.?)$", '', 句)
    if (m := re.search(' (?:(?:in|during|by|at|on|before|after|last|this|that) )(?:the |his |her |their |first )?((?!(?:at|in|on|by|during|after|before) )(?:[A-Za-z]+ )?[A-Za-z]+)$', 句)):
        return 句[:m.start()] if any(map(_是時候, m[1].split())) else 句
    尾 = 句.split()[-1] if 句 and (not re.search('(?:\\d|\\bof) [A-Za-z]+$', 句)) else ''
    if not 尾:
        return 句
    return 句[:-len(尾)].rstrip() if 尾.lower() in _表['什麼時候的字'] or (尾 != 'back' and 尾.lower() not in 移轉字.地方字('自己走') and _是時候(尾)) else 句

def 只介紹(尾: str) -> bool:
    return 尾.split()[:1] not in (['into'], ['back'], ['away'], ['out'])

def _一件(段: str, 物: str, 處: str, 前誰: str, 前被: bool=False, 資料=None):
    from 大類小類 import 是小的
    from 文法部件 import 動型
    from 概念.動作 import 做出來的
    from 文法部件 import 型別
    段 = re.sub(f"^(?:and |but )?(?:(?:{_或(_表['接在前面的字'])}),? )*", '', 段.strip().rstrip('.'), flags=re.I)
    段 = re.sub('^(?:At|In|On|During|By|After) (?!\\d)[^,\\d]*, ', '', 段)
    段 = re.sub(f"^(?:{_或(_表['接在前面的字'])},? )*", '', 段, flags=re.I)
    段 = _去時候(re.sub(f'\\b({re.escape(物.split()[-1])}) of ([a-z]+)\\b', lambda m: m[1] if m[2] in _別名.get(處, ()) else m[0], 段))
    段 = re.sub('\\b(?:had|have|has) (?=[a-z]+(?:ed|t|ne|wn|en|me)\\b)(?!been\\b)', '', 段)
    段 = re.sub('\\ban?(?:other)? (?=\\d+ )', '', 段)
    if _有主(段) and 處 in _表['存錢的地方'] or 物 == 'dollars':
        段 = re.sub('(?<= dollars) (?:donation|gift|deposit|refund|in [a-z]+|on (?:an? )?[a-z]+|for (?:an? )?[a-z]+)$', '', 段)
        if 物 == 'dollars' and (付 := re.match('^(?:A|The|An)? ?([a-z]+?)s? (?:paid|pays|pay) (\\d+) dollars$', 段, re.I)) and (付[1].lower() in 移轉字.字['來拿的人']):
            return ('進', 付[2], '')
    頭 = re.escape(物.split()[-1])
    if (m := re.match(f'^(?P<n>\\d+ )(?P<修>(?:(?!of |the )[a-z]+ ){{1,2}}?)(?={頭} )', 段)):
        修 = [w for w in m['修'].split() if w not in 物.split() and w not in _表['多的那幾個']]
        if 修 and (len(物.split()) == 1 or all((w.endswith(('ed', 'en')) for w in 修))):
            段 = m['n'] + 段[m.end():]
    if (m := re.match(f"^(?:(?P<誰>[A-Za-z]+) )?(?:open|opens|opened|get|got|receive|received|bring|brought|add|added) an? [a-z]+ of (?P<n>\\d+) (?:{_或(_表['又一筆'])})(?: {re.escape(物.split()[-1])})?$", 段)):
        return ('進', m['n'], m['誰'] or 前誰)
    段 = re.sub('(?<=\\bcame) to join (?:them|it|him|her|the others|in)$', '', 段)
    段 = re.sub('\\bcanceled (?:their|his|her) memberships?$', 'quit', 段)
    段 = re.sub(' and (?:placed|put|set) (?=(?:in|on) the [a-z]+$)', ' ', 段)
    段 = re.sub('\\b(at|from) the next (?=[a-z]+$)', '\\1 the ', 段)
    if re.search('\\d+ of the (?!m\\b)', 段) and (not re.search(f'\\d+ of the {物字}\\b', 段)) if (物字 := re.escape(物.split()[-1])) else False:
        return None
    if len(re.findall('\\d+', 段)) != 1 or re.search(f"(?i)\\b{_或(_表['一定是別的事'])}\\b", 段):
        return None
    物字 = re.escape(物.split()[-1])
    if (生 := re.match(f"^(\\d+ (?:[a-z]+ )?)([a-z]+)( {_或(_表['生出來'])})$", 段)) and _單(生[2]) != _單(物.split()[-1]) and 是小的(_單(生[2]), _單(物.split()[-1])):
        段 = f'{生[1]}{物.split()[-1]}{生[3]}'
    類 = '|(?:new )?(?:[a-z]+s|people)' if 物字 in ('members', 'people', 'staff', 'employees') and re.search(f"\\b{_或(_表['加入退出'])}\\b", 段) or 物字 in ('members', 'people') else ''
    別的樣 = f'|(?!(?:of|in|on|at|to|from|a|the) )[a-z]+ {物字}' if ' ' not in 物 else ''
    東 = f'(?: (?:(?P<其中>of (?:them|the {物字}\\b))|of the [a-z]+|{re.escape(物)}|{物字}|{re.escape(_單(物字))}{別的樣}|ones|people|spares{類}))?'
    if (m := re.match(f'^{_幾個}(?P<東>{東}) (?P<被>(?:were|was|are|is|(?:got|get)(?! (?:on|off|in|out|into|back|away)\\b)) )?(?P<動>[a-z]+)(?P<小>(?: [A-Za-z]+)*)$', 段)):
        if not m['東'] and (not m['被']) and (m['n'] != '1') and (m['動'].endswith('s') and m['動'] != 'was' or 字義._是人的說法(m['動']) or re.fullmatch(字義._名, m['動'])):
            return None
        if 類 and m['東'].strip() not in ('', 'of them', 'members', 'people') and (not _是人(m['東'].strip())):
            return None
        尾 = m['小'].strip()
        if ' of the ' in m['東'] + ' ' and any((_原形(f"{m['動']} {' '.join(尾.split()[:k])}".strip()) in 移轉字.地方字('自己來') for k in (0, 1))):
            return None
        if ' and ' in f' {尾} ' and _原形(f"{m['動']} {尾}") not in 移轉字.地方字('放進來'):
            return None
        片們 = [f"{m['動']} {' '.join(尾.split()[:k])}".strip() for k in range(min(3, len(尾.split())), -1, -1)]
        做的 = ''
        if m['被'] and (由 := re.search('(?:^| )by ((?:the |a )?[a-z]+)(?= |$)', 尾)):
            做的, 尾 = (由[1], (尾[:由.start()] + 尾[由.end():]).strip())
            片們 = [x for x in 片們 if ' by' not in x]
        被 = m['被'] and m['被'].strip() not in ('got', 'get')
        if 片們[-1].startswith('hatch') and _單(物.split()[-1]) == 'egg':
            return None
        if 片們[-1].startswith('leak') and '度量' not in 型別(_單(物.split()[0])):
            return None
        if 被 and m['其中'] and (_原形(m['動']) not in 移轉字.字['從別人手上']) and 只介紹(尾) and (做出來的(_原形(m['動']), _單(物字)) or 動型(_原形(m['動']))[0] == '做出'):
            if 資料 is not None:
                資料.update(製作=True, 其中=True)
            return ('不變', m['n'], 前誰)
        向 = _別人做(片們, 尾, 做的, 處, 物.split()[-1]) if 被 else _自己(片們, 尾, 處) or (_別人做(片們, 尾, '', 處, 物.split()[-1]) if 前被 else '')
        向 = 向 or ('不變' if _原形(m['動']) in 移轉字.地方字('不變') and (not (片們[0].split()[1:2] and 片們[0].split()[1] in (*_表['往外'], *_表['往裡']))) else '')
        return (向, m['n'], 前誰) if 向 else None
    if (m := re.match(f"^(?:(?P<誰>(?:(?:The|the|A|a|His|Her) )?[A-Za-z]+(?: [a-z]+)??) )??(?P<動>[a-z]+)(?P<小>(?: (?:in|out|back|up|off|away|on|down|home))?) {_幾個}(?P<東>{東}|)(?P<尾>(?: [A-Za-z']+)*)$", 段)):
        誰 = 前誰 if m['誰'] and m['誰'].lower() in ('they', 'he', 'she') and 前誰 else m['誰'] or 前誰
        if m['誰'] is None and (not 前誰) or not 詞形.查動詞(m['動']):
            return None
        尾 = m['尾'].strip()
        if ' and ' in f' {尾} ':
            return None
        首 = 尾.split()[0] if 尾 else ''
        if 首 and 首 not in ('in', 'on', 'to', 'into', 'onto', 'from', 'for', 'back', 'away', 'out', 'off', 'at', 'up', 'during', 'by', 'with', 'inside', 'outside', 'home'):
            return None
        接 = [首] if 首 in ('back', 'away', 'out', 'off', 'up', 'in', 'home') and len(尾.split()) == 1 else []
        片 = f"{m['動']}{m['小']}".strip()
        製作 = (只介紹(尾) if m['其中'] else 資料 is not None and (not 尾)) and (做出來的(_原形(片), _單(物字)) or (bool(m['其中']) and 動型(_原形(片))[0] == '做出'))
        if 資料 is not None:
            資料.update(製作=製作, 其中=bool(m['其中']))
        if m['其中'] and 製作:
            return ('不變', m['n'], 誰)
        向 = _別人做([*(f"{m['動']} {x}" for x in 接), 片, m['動']] if not m['小'] else [片], 尾, 誰, 處, 物.split()[-1], ' more' in m['修'] or (bool(m['修']) and bool(誰) and _是一群(誰.split()[-1].lower())))
        if _原形(m['動']) == 'bake' and 誰[:1].isupper() and (not m['修']) and (誰.split()[-1].lower() not in _表['自己人']):
            return None
        向 = 向 or ('不變' if 片 in (m['動'],) and _原形(片) in 移轉字.地方字('不變') and (not 首) else '')
        return (向, m['n'], 誰) if 向 else None
    return None

def _有數(句: str) -> bool:
    from 讀者寫行 import 數們
    return any((d.值 for d in 數們(句)))

def _分段(句: str) -> list:
    出 = []
    for 段 in re.split('; |, | (?=and |but )', 句.rstrip('.')):
        段 = re.sub('^(?:and|but) ', '', 段)
        if _有數(段):
            if not re.fullmatch("(?:[Bb]y|[Aa]t|[Bb]efore|[Aa]fter) \\d+ o'clock", 段):
                出.append(段)
        elif not re.match('(?i)(?:at|in|on|during|by|after) |(?:later|then|next)$', 段):
            出[-1:] = [f'{出[-1]} and {段}' if 出 else 段]
    return 出

def _問什麼(問: str, 前文: str, 物: str, 處: str='') -> bool:
    import 問句還原
    from 常識.兩半 import 只說了一種人
    if 物 in _表['說的就是'] and re.match(f"What (?:is|was) (?:his|her|their|its|the|[A-Z][a-z]+'s) (?:(?:new|final|current|ending|remaining) )?{_或(_表['說的就是'][物])}(?: total)?(?: now)?\\?$", 問):
        return True
    問 = re.sub('\\bwere\\b(?=.*\\b(?:left|remaining|still)\\b)', 'are', 問)
    還 = 問句還原.還原(問, 前文, 省物=True)
    句 = re.sub('[.,]', '', 還[0].replace(問句還原.占, 'x') if 還 else '').lower().split()
    的 = {*(['them'] if not 句 else []), *物.lower().split(), _單(物.split()[-1]), *處.lower().split(), *_別名.get(處, ()), *(w for w in 句 if len(w) > 3 and 處.lower().endswith(w)), *(['people'] if _是人(物.split()[-1]) and (not 只說了一種人(_單(物.split()[-1]), 'person')) else []), *_表['說的就是'].get(物.split()[-1], ()), *(_表['說的就是幾個'] if {'current', 'final', 'remaining', 'new'} & {*re.findall('[a-z]+', 問.lower())} else ())}
    return 'x' in 句 and bool({*句} & {*_表['問有幾個的動詞']}) and bool({*句} & 的 or 'x' in 句[-1:]) and (not {*句} - 的 - {*_表['問有幾個的字']}) and (not ('total' in 句 and (not {'now', 'current'} & {*句})))
_人起 = re.compile(f"^(?P<主>(?:(?:The|A|An) )?(?:[a-z]+(?:'s)? )?[A-Za-z]+) (?:had|has|owned|owns|showed|started with|starts with|began with) (?P<n>\\d+) {_物}(?: (?:in|on|at) {_冠} (?P<處>[a-z]+))?\\.$")

def 自己的(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    接 = len(_第一句(身[0])) > 1 if 身 else False
    身 = [*_第一句(身[0]), *身[1:]] if 身 else 身
    起 = _人起.match(身[0]) if len(身) > 1 else None
    主 = 起 and 起['主'].split()[-1]
    if not 起 or (not _是人(主.lower()) and (not 主[0].isupper()) and (起['物'] != 'points')) or (not _問什麼(re.sub(f'\\b(?:[Tt]he )?{主}\\b', 'she', 問), ' '.join(身), 起['物'], 起['處'] or '')):
        return 題
    物, 出, 代, 要換 = (起['物'], [], re.sub('^An? ', 'The ', 起['主']) if 接 else '', 起['物'] == 'points')
    得分的 = re.sub("'s [a-z]+$", '', re.sub('^An? ', 'The ', 起['主']))
    for 句 in 身[1:]:
        for 段 in _分段(句):
            段 = re.sub(f"^(?:{_或(_表['接在前面的字'])},? )*", '', 段, flags=re.I)
            m = re.match(f'^(?:(?P<誰>She|He|They|{主}|[Tt]he {主}) )?(?P<動>[a-z]+)(?P<小>(?: (?:up|out|away))?) {_幾個}(?: (?:of them|spares|ones|{re.escape(物.split()[-1])}))?(?P<尾>(?: [a-z]+)*)$', _去時候(段))
            if not m or not (m['誰'] or 代) or re.search(f"\\b{_或(_表['一定是別的事'])}\\b", 段.replace('of them', '')) or re.match(' (?!on\\b|in\\b|from\\b|for\\b|back\\b|to\\b|away\\b|up\\b|at\\b)', m['尾']):
                return 題
            代 = m['誰'] or 代
            叫 = 得分的 if 物 == 'points' else f'{代[:1].upper()}{代[1:]}'
            片 = _原形(f"{m['動']}{m['小']}")
            片 = f'{片} back up' if m['尾'].endswith('back up') else f'{片} away' if m['尾'] == ' away' else 片
            if 片 in ('deposit', 'withdraw') and (not (起['處'] or '') in _表['存錢的地方']):
                return 題
            得 = 移轉字.動詞表().get(片, ('', ''))[1]
            向 = '多' if 片 in _表['手上多'] else '少' if 片 in _表['手上少'] else {'得': '多', '失': '少'}.get(得, '')
            if not 向:
                return 題
            if 片 == 'plant' and (' more' in m['修'] or not re.search('\\b(?:still|left|remain)\\b', 問)):
                return 題
            要換 |= 片 in _表['本來的讀不好'] or ' spares' in 段
            出.append(f"{叫} {('got' if 向 == '多' else 'lost' if 物 == 'points' else 'used')} {m['n']} {('more ' if 向 == '多' else '')}{物}.")
    if not 要換:
        return 題
    if 物 == 'points':
        return ' '.join([f"{得分的} had {起['n']} points.", *出, f"How many points does {(叫[0].lower() + 叫[1:] if 叫.startswith('The ') else 叫)} have now?"])
    return ' '.join([身[0], *出, f"How many {物} does {(代.lower() if 代 in ('He', 'She') else 代)} have now?" if 代 != 'They' else 問])

def _數字(句: str) -> str:
    from 讀者寫行 import 數們
    for d in reversed(數們(句)):
        if d.值 and d.值.isdigit() and (int(d.值) > 1) and re.fullmatch('[A-Za-z]+(?:-[a-z]+)?', d.字) and (d.字.lower() not in _表['說的是幾倍']):
            句 = f'{句[:d.位]}{d.值}{句[d.位 + len(d.字):]}'
    return 句

def _架上就是店裡(題: str) -> str:
    import 題文正規
    首, *後 = 題文正規.切句(題)
    if not 後 or not (主 := re.match('(?:A|An|The|One) (?:[a-z]+ )*?([a-z]+) (?:has|had|holds|held|owns|owned|stocks|stocked) (?P<有>.*\\d.*)$', 首)) or _是人(主[1]):
        return 題
    出, 換 = ([首], False)
    for 句 in 後:
        m = re.search(f'(?<=[a-z]) from (?:the|its) ([a-z]+)(?=[.,?]| and | to )(?! (?:to|into|onto) (?:the|its) {主[1]}\\b)', 句)
        架 = m and _單(m[1])
        if 架 in _表['屋裡擺東西的'] and _有數(句[:m.start()]) and (not any((re.search(f'\\b(?:{架}|{m[1]})\\b', x) for x in 後 if x is not 句))) and (not re.search(f'\\b(?:{架}|{m[1]})\\b', 主['有']) or re.search(f'\\d+ {m[1]} with \\d+ [a-z]+ each', 主['有'])):
            句, 換 = (f'{句[:m.start()]} from the {主[1]}{句[m.end():]}', True)
        出.append(句)
    return ' '.join(出) if 換 else 題

def _名冊就是有幾個(題: str) -> str:
    import 量的說法
    m = re.match('The (?:original |initial |starting |current )?([a-z]+) (is|was) (\\d+ [a-z]+ and \\d+ [a-z]+)\\. ', 題)
    處 = m and m[1] in 量的說法._有幾個的名字() and re.search('\\bin the ([a-z]+)(?: now)?\\?$', 題)
    if not 處:
        return 題
    return f"There {('are' if m[2] == 'is' else 'were')} {m[3]} in the {處[1]}. " + re.sub(f'(?i)\\b(?:the )?{m[1]} (?:changes|changed) when (\\w)', lambda x: x[1].upper(), 題[m.end():])

def _壞了還在(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題)
    if len(身) < 2 or re.search('(?i)\\b(?:left|remain\\w*|not|still|good|usable|whole|unbroken)\\b', 問) or (not re.search('(?:\\b(?:in|on|at) (?:the|his|her|their|its) [a-z ]+?|\\bare there)(?: now| altogether| in all)?\\?$', 問)):
        return 題
    壞 = _或(_表['壞了還在'])
    if re.search(f'\\b{壞}\\b', 問):
        return 題
    物 = re.match('How many (?:[a-z]+ )??([a-z]+) (?:are|is|were|does|do|did|has|have)\\b', 問)
    if not 物 or re.search('(?i)\\b(?:others?|rest|remaining)\\b', ' '.join(身[1:])):
        return 題
    壞的 = lambda x: (k := re.match('(?i)(?:but |however, )?\\d+ ([a-z ]+?) (?:are|is) ', x)) and ('of them' in k[1] or _單(物[1]) in {_單(w) for w in k[1].split()})
    留 = [身[0], *(x for x in 身[1:] if not 壞的(x) or not re.match(f'(?i)(?:but |however, )?\\d+ (?:of (?:them|the [a-z]+) |[a-z]+ ){{0,2}}(?:are|is) {壞}\\.$', x))]
    return ' '.join([*留, 問]) if len(留) < len(身) else 題

def 還沒到手就少的(題: str) -> str:
    import 文法部件
    import 題文正規
    from 讀者寫行 import 字表
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or not (m := re.fullmatch('\\d+ (?P<物>[a-z]+) (?:were |are |was )?(?P<動>[a-z]+)\\.', 句們[0])) or (not (後 := re.match('(?P<序>[A-Z][a-z]+),? (?:[a-z]+ )*?(?P<誰>[A-Z][a-z]+) (?P<動>[a-z]+) ', 句們[1]))):
        return 題
    import 詞形
    得 = 文法部件.動向(詞形.動詞原形(後['動']) or 後['動']) == '得'
    return ' '.join(句們[1:]) if 得 and 後['序'].lower() in 字表()['隔開先後的字'] and re.search(f"\\b{m['物']}\\b.*\\b{後['誰']}\\b", 句們[-1]) and (m['動'] not in 句們[-1]) else 題

def _那時候還沒有(題: str, 句: str) -> str:
    return '破掉的是買來以前的，不是他的' if 句 not in 還沒到手就少的(題) else ''
還沒到手就少的.說得出 = _那時候還沒有

def 另外的又沒了(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) < 2 or (' more ' not in 題 and ' other ' not in 題 and (' another ' not in 題)):
        return 題
    from 接基本行 import 基本行
    行 = [查行(list(基本行(s))) for s in (*身, 問)]
    if {v['原形'] for v in 行[-1].動們} - {'be', 'have'}:
        return 題
    留 = [s for k, s in enumerate(身) if not (k and _另外的全沒了(行[k], 行[:k], 行[-1]))]
    return ' '.join([*留, 問]) if len(留) < len(身) else 題

def _另外的全沒了(料, 前們: list, 問) -> bool:
    from 基本.查 import 動作類
    from 讀者寫行 import 字表
    動們 = sorted((v for v in 料.動們 if v['情形'] == '發生'), key=lambda v: int(v['位'] or 0))
    if len(動們) != len(料.動們):
        return False
    物的 = lambda x: _單(料.卡[x]['原形']) if x in 料.卡 else ''
    只說過有 = not any((v['原形'] not in ('be', 'have', 'hold', 'contain') for x in 前們 for v in x.動們))
    說過 = lambda 物: bool(物) and 只說過有 and all((any((_單(d['原形']) == 物 for d in x.全部('詞'))) for x in (問, 前們[0])))
    if len(動們) == 1:
        受 = 料.誰(動們[0]['號'], '受')
        return len(受) == 1 and 動作類(動們[0]['原形']) == '用掉' and any((m['修'].lower() == 'other' for m in 料.修.get(受[0], []))) and any((n['值'].isdigit() for n in 料.數.get(受[0], []))) and 說過(物的(受[0]))
    if len(動們) != 2:
        return False
    先, 後 = 動們
    物們, 代們 = (料.誰(先['號'], '受'), 料.誰(後['號'], '受'))
    if len(物們) != 1 or len(代們) != 1 or (not 料.是代(代們[0])) or 料.數.get(代們[0]) or ('又一份' not in 料.用處(物們[0])) or (not any((n['值'].isdigit() for n in 料.數.get(物們[0], [])))):
        return False
    沒了 = 動作類(後['原形']) in ('用掉', '交出去', '用錢換出去') or 後['原形'] in 字表()['還的動作']
    從那裡拿 = 先['原形'] in 字表()['從地方拿的動作'] or 動作類(先['原形']) in ('用掉', '交出去', '用錢換出去', '放', '移動') or 先['原形'] == 'take'
    return 沒了 and (not 從那裡拿) and 說過(物的(物們[0]))

def _那堆沒有動(題: str, 句: str) -> str:
    return '說的是另外的，做完全沒了，原來那堆沒有動' if 句 not in 另外的又沒了(題) else ''
另外的又沒了.說得出 = _那堆沒有動

def 還在同一間(題: str) -> str:
    import 題文正規
    首, *身, 問 = 題文正規.切句(題) if len(題文正規.切句(題)) > 3 else ('', '')
    if not 身 or not (主 := re.match('(?:A|An|The|One) (?:[a-z]+ )*?([a-z]+) (?:has|had|holds|held|stocks|stocked) .*\\d', 首)) or _是人(主[1]):
        return 題
    首 = re.sub('^((?:A|An|The|One) .*\\d+ [a-z]+ with \\d+ [a-z]+ each) and (\\d+) ([a-z]+)\\.$', '\\1. There are \\2 \\3.', 首)
    for i, 句 in enumerate(身[1:], 1):
        放 = re.match('(?:Then |Later,? )?(?:They|He|She) (?:then )?(?:puts?|places?|leaves?|sets?|moves?|moved|placed) (?:them|the ([a-z]+)) (?:on|in|to|onto) (?:the|a) ([a-z]+)(?: (?:in|of|inside) the (?:same )?([a-z]+))?\\.$', 句)
        拿 = re.search('\\b(?:takes?|took|moves?|moved|removes?|removed) \\d+ ([a-z]+) (?:from|off) the ([a-z]+)\\.$', 身[i - 1])
        if not 放 or not 拿 or _單(放[2]) not in _表['屋裡擺東西的'] or (放[1] not in (None, 拿[1])) or (放[3] not in (None, 主[1])) or (_單(拿[2]) not in _表['屋裡擺東西的']) or (_單(放[2]) == _單(拿[2])):
            continue
        if re.search(f'\\b(?:in|at) the {主[1]}(?: now| in all| altogether)?\\?$', 問):
            return ' '.join([首, *身[:i - 1], *身[i + 1:], 問])
        if re.search(f'\\bon the {拿[2]}(?: now)?\\?$', 問):
            return ' '.join([首, *身[:i], *身[i + 1:], 問])
    return 題

def 先算架上有幾個(題: str, 問一題) -> str:
    import 題文正規
    首, *後 = 題文正規.切句(還在同一間(' '.join(map(_數字, 題文正規.切句(題))))) or ['']
    m = re.match('(?:There (?:are|were)|(?:A|An|The|One) (?:[a-z]+ )*?[a-z]+ (?:has|had)) (\\d+) (?:[a-z]+ )?([a-z]+) with (\\d+) ((?:[a-z]+ )?[a-z]+) (?:each|(?:on|in) each(?: [a-z]+)?)( and \\d+ [a-z]+)?\\.$', 首)
    if not m or len(後) < 2 or (not re.search(f'\\b(?:on|in|from) the {m[2]}(?: now)?\\?$', 後[-1])) or (not re.match(f'How many {m[4].split()[-1]}\\b', 後[-1])) or (not re.search('\\d', ' '.join(後[:-1]))) or re.search(f'\\b(?:each|every|one|another|\\d+) (?:[a-z]+ )?{_單(m[2])}', ' '.join(後)):
        return ''
    果 = 問一題(f'There are {m[1]} boxes. Each box has {m[3]} marbles. How many marbles are there in all?')
    if 果['判'] != '答':
        return ''
    介 = 'on' if re.search(f'\\bon the {m[2]}\\b', 後[-1]) else 'in'
    人 = re.match(' and (\\d+) ([a-z]+)$', m[5] or '')
    if 人 and (每 := re.match(f'Each {_單(人[2])} ([a-z]+?)s (?=\\d)', 後[0])):
        後[0] = f'{人[1]} {人[2]} each {每[1]} {後[0][每.end():]}'
    elif 人:
        return ''
    return ' '.join([f"There are {果['答']} {m[4]} {介} the {m[2]}.", *後])

def _人回家了(題: str) -> str:
    頭 = re.match('(?:There (?:are|were) )?\\d+ ([a-z]+) (?:are|were|in|at|on) ', 題)
    if not 頭 or not re.search('How many [a-z ]+? (?:are|were|remain|stay|is)\\b[^?]*\\?$', 題):
        return 題
    return re.sub('(?<=[.!] )(?:Then |Later,? |After that,? )?[A-Z][a-z]+ (?:goes|went|heads|headed|walks|walked) home(?= early\\.|\\.)', lambda m: f"1 {_單(頭[1])} {('left' if m[0].split()[-2] in ('went', 'headed', 'walked') else 'leaves')}", 題)

def _旁邊不再提(題: str) -> str:
    m = re.match('(There (?:are|were) \\d+ [a-z]+(?: [a-z]+)?)( (?:near|by|beside|outside|behind|next to|in front of) the ([a-z]+))\\. ', 題)
    if not m or re.search('\\b(?:near|by|beside|outside|inside|behind|next|front|between|under|other|another|some|half)\\b', (後 := 題[m.end():].replace(m[2], ''))) or m[3] in 後:
        return 題
    後 = re.sub('\\b(How many [a-z ]+? (?:are|were))((?: now)?\\?)$', '\\1 there\\2', 後)
    return f'{m[1]}. {後}'
_不用冠詞 = re.compile(f"\\b(?P<介>in|into|out of|from|at|on) (?P<處>{_或(_表['不用冠詞的地方'])})(?P<為>(?<=line) for (?:the |a )?[a-z]+(?: [a-z]+)?)?(?=[ .,?])")

def _補冠詞(題: str) -> str:
    return _不用冠詞.sub('\\g<介> the \\g<處>', 題)

def 照題(題: str) -> str:
    import 子句分開
    import 題文正規
    import 問什麼
    if 子句分開.兩家戶頭(題):
        return 題
    from 換成問的單位 import 量了哪幾種
    if len(量了哪幾種(題)) > 1:
        return 題
    if re.search(f"[.!?] {_或(['Calculate', 'Compute', 'Find', 'Determine'])} (?:his|her|their|its|the) (?:[a-z]+ ){{0,2}}(?:balance|score)[^.?]*\\.$", 題):
        題 = 問什麼.照題(re.sub('([.!?]) [A-Z][a-z]+ ((?:his|her|their|its|the) [^.?]*)\\.$', '\\1 What is \\2?', 題))
    if (末 := re.search('(?<=\\bscore) on ([A-Z][a-z]+day)\\?$', 題)) and [w for w in re.findall('\\b[A-Z][a-z]+day\\b', 題)][-2:-1] == [末[1]]:
        題 = 題[:末.start()] + ' now?'
    本, 題 = (題, ' '.join(map(_數字, 題文正規.切句(re.sub('\\$(\\d+)(?![\\d.,]*\\d*\\.\\d)( more)?', lambda m: f"{m[1]}{m[2] or ''} dollars", 題) if re.search('(?i)\\b(?:money|balance|fund|dollars)\\b[^.]*[?.]$', 題) else 題))))
    原 = 題
    中 = _架上就是店裡(_補冠詞(還在同一間(_壞了還在(_名冊就是有幾個(_旁邊不再提(_人回家了(題)))))))
    新 = _換(中)
    if 新 != 原 and __import__('常識.在那裡的身分', fromlist=['x']).不是加入的(題文正規.切句(原)):
        return 本
    return 本 if 新 in (原, 中) and 中 in (原, _補冠詞(原)) else 新
_沒說幾個 = '(?:[Ss]ome|[Ss]everal|[Aa] few)'
_現在有 = re.compile(f'^(?:Now,? |In the end,? |Afterwards?,? )?(?:[Tt]here|[Ii]t|[Tt]he [a-z]+) (?:are|were|is|has|had)(?: now)? (?:a total of )?(?P<n>\\\\d+) (?P<後>[a-z][A-Za-z ]*?)(?: in total| in all| altogether)?\\\\.$'.replace('\\\\', '\\'))

def _只留(句: str, 物: str) -> str:
    頭 = re.escape(_單(物))
    句 = re.sub(f'(\\d+ (?:[a-z]+ )?{頭}(?:s|es)?) and \\d+ [a-z]+(?: (?!(?:in|on|at|from|to|now|left)\\b)[a-z]+)?', '\\1', 句)
    句 = re.sub(f'\\d+ (?:[a-z]+ )?[a-z]+ and (\\d+ (?:[a-z]+ )?{頭}(?:s|es)?)\\b', '\\1', 句)
    句 = re.sub(f'({_沒說幾個}(?: more)? {頭}(?:s|es)?) and [a-z]+(?= [a-z]+ |\\.)', '\\1', 句)
    return re.sub(f'({_沒說幾個}(?: more)?) [a-z]+ and ({頭}(?:s|es)?)\\b', '\\1 \\2', 句)

def _寫成那個(文: str) -> str:
    from 基本.查 import 用處的字
    字們 = 文.split()
    return ' '.join(('the' if i and w in 用處的字('一個') and (w != 'one') else w for i, w in enumerate(字們)))

def 有一件沒說幾個(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if len(身) < 3 or not (m := re.match('How many (?:more )?(?P<物>[a-z]+(?: [a-z]+)?) (?P<動>.+)\\?$', 問)):
        return 題
    物 = m['物'] if m['動'].split()[0] in ('did', 'had', 'have', 'were', 'was') else m['物'].split()[0]
    餘 = 問[len('How many '):-1].removeprefix('more ').removeprefix(物).strip()
    身 = [_只留(_數字(re.sub('^If (?=[^,]+\\.$)', '', x)), 物) for x in 身]
    身 = [x[:1].upper() + x[1:] for x in 身]
    起, 件們, 末 = (_起頭(身[0], ''), 身[1:-1], _現在有.match(身[-1]))
    沒 = [x for x in 件們 if re.search(f'\\b{_沒說幾個}\\b', x)]
    if not 起 or not 末 or len(沒) != 1 or (_單(起[1].split()[-1]) != _單(物.split()[-1])) or (_單(物.split()[-1]) not in map(_單, 末['後'].split())):
        return 題
    n, 東, 介, 處 = 起
    if (哪 := re.search('\\b(?:in|on|at) the ((?:[a-z]+ )*)([a-z]+)$', _寫成那個(末['後'].removesuffix(' now')))) and (哪[2] != 處 or any((w not in 身[0].split() for w in 哪[1].split()))) or not _沒說的物(沒[0], 物):
        return 題
    假 = re.sub(f'\\b{_沒說幾個}\\b', '987', 沒[0], count=1)
    問動 = 詞形.動詞原形(次[2]) if (次 := re.match('did ((?:the )?[A-Za-z]+) ([a-z]+)', 餘)) else next((v for w in 餘.split() if w not in ('had', 'have', 'were', 'was') and (v := 詞形.動詞原形(w))), '')
    if not 問動 or 問動 not in {詞形.動詞原形(w) for w in re.findall('[a-z]+', 沒[0])}:
        return 題
    小 = 餘.split()[-1]
    if any((x != 沒[0] and 問動 in {詞形.動詞原形(w) for w in re.findall('[a-z]+', x)} and (小 not in 沒[0] or 小 in x.rstrip('.').split()) for x in 件們)):
        return 題
    出 = []
    for x in 件們:
        件 = _一件(假 if x == 沒[0] else x, 東, 處, '')
        if not 件 and x == 沒[0] and re.search(f'{_沒說幾個} more ', x):
            件 = ('進', '987', '')
        if not 件 or 件[0] == '不變':
            return 題
        幾 = 'Some' if 件[1] == '987' else 件[1]
        出.append((x == 沒[0], f"{幾} {('more ' if 件[0] == '進' and 幾 != 'Some' else '')}{東} were {('added' if 件[0] == '進' else 'removed')}."))
    那 = f'{介} {處}' if 處[0].isupper() else f'{介} the {處}'
    向 = next((y for 是, y in 出 if 是)).split()[-1]
    return ' '.join([f'There were {n} {東} {那}.', *(y for _, y in 出), f"There are {末['n']} {東} {那} now.", f'How many {東} were {向[:-1]}?'])

def _沒說的物(句: str, 物: str) -> bool:
    m = re.search(f'\\b{_沒說幾個} (?:more |other |of the )?((?:[a-z]+ ){{0,1}}?)([a-z]+)', 句)
    return bool(m) and _單(物.split()[-1]) in (_單(m[1].strip() or m[2]), _單(m[2]))

def _拿了再用(前: str, 後: str) -> bool:
    from 文法部件 import 動型
    頭 = 後.split()[0] if 後 else ''
    if not 頭 or not (動 := 詞形.動詞原形(頭)) or 動 == 頭 or (詞形.查動詞(頭) is None) or (not 前) or (前.split()[0].lower() == 'it'):
        return False
    return any((_原形(w) in 移轉字.地方字('看誰做') for w in 前.split()[:3])) and 動型(動)[0] in ('用掉', '交出去') and (動 not in ('return', 'lose'))

def _第一句(句: str) -> list:
    段們 = _分段(句)
    return [段們[0].rstrip('.') + '.', ', '.join(段們[1:]).rstrip('.') + '.'] if len(段們) > 1 and _有數(段們[0]) else [句]

def _有主(段: str) -> bool:
    return bool(re.match('[A-Za-z]+ [a-z]+ \\d|[a-z]+ \\d', 段))

def _只放了一部分(句: str, 物: str, 處: str) -> str:
    段們 = _分段(句)
    if len(段們) != 2:
        return ''
    前, 後 = 段們
    原件, 放入 = ({}, {})
    先 = _一件(前, 物, 處, '', 資料=原件)
    if not 先 or 先[0] != '進' or (not 先[2]) or (_單(先[2].lower()) == _單(處)) or (not 原件.get('製作')):
        return ''
    再 = _一件(後, 物, 處, 先[2], 資料=放入)
    if not 放入.get('其中') or _去哪(後, 處) != '這裡':
        return ''
    if not 再 or 再[0] != '進' or (not (先[1].isdigit() and 再[1].isdigit())) or (int(再[1]) > int(先[1])):
        return ''
    return 前

def _只是介紹(段: str, 物: str, 處: str) -> bool:
    資料 = {}
    件 = _一件(段, 物, 處, '', 資料=資料)
    return bool(件) and 件[0] == '不變' and bool(資料.get('製作') and 資料.get('其中'))

def _作品的去處(題: str, 句: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or not (起 := _起頭(句們[0], '')):
        return ''
    if _只是介紹(句.rstrip('.'), 起[1], 起[3]):
        return '其中幾個只在介紹，已經算在原來的量裡'
    if _只放了一部分(句, 起[1], 起[3]):
        return '做出來的總數在製作者手上，問的地方只收到後來放進的部分'
    return ''
照題.說得出 = _作品的去處

def _它是這裡(身: list, 起: int, 處: str) -> list:
    import 接基本行
    import 螺旋語 as 語
    出 = 身[:起 + 1]
    for 句 in 身[起 + 1:]:
        行們 = 接基本行.基本行(句)
        它 = {d['號']: d for d in 語.取欄(行們, '代') if d['原字'].lower() == 'it' and d['位'] != ''}
        去 = [它[r['誰']] for r in 語.取欄(行們, '角') if r['角色'] in ('到', '處') and r['誰'] in 它]
        別的 = [d for x in 出[起 + 1:] for d in 語.取欄(接基本行.基本行(x), '詞') if d['單複'] == '單' and d['型別'] not in ('人', '時間', '時候') and (_單(d['原形']) != _單(處))]
        if len(去) == 1 and (not 別的) and 處.islower():
            p = int(去[0]['位'])
            句 = f"{句[:p]}the {處}{句[p + len('it'):]}"
        出.append(句)
    return 出

def _換(題: str) -> str:
    import 題文正規
    from 文法部件 import 型別
    題 = 自己的(題)
    if not re.search('\\d', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    起 = next(((i, x) for i, 句 in enumerate(身) if (x := _起頭(_第一句(句)[0], 身[i - 1] if i else ''))), None)
    if not 起 or any((_有數(x) for x in 身[:起[0]])):
        return 題
    i, (n, 物, 介, 處) = 起
    if 介 in _旁介 and (re.search(f'\\b{處}\\b', 問) and (not re.search(f'\\b{介} (?:[a-z]+ ){{1,3}}{處}\\b', 問)) or any((re.search(f'\\b(?!{介}\\b)[a-z]+ (?:the |a |an )?{處}\\b', x) and (not re.search(f'\\b{介} (?:[a-z]+ ){{1,3}}{處}\\b', x)) for x in 身[i + 1:]))):
        return 題
    接著們 = _第一句(身[i])[1:]
    身 = [*身[:i], *_第一句(身[i]), *身[i + 1:]]
    if {物.split()[-1], _單(物.split()[-1])} & {*_表['說的是幾倍']}:
        return 題
    if not _問什麼(問, ' '.join(身), 物, 處):
        return 題
    身 = _它是這裡(身, i, 處)
    早就 = set()
    出, 誰, 被, 前段 = ([], 'it' if len(身) > i + 1 and 身[i + 1] in 接著們 else '', False, '')
    介紹過 = False
    for 句 in 身[i + 1:]:
        if not _有數(句):
            return 題
        手上 = _只放了一部分(句, 物, 處)
        for 段 in _分段(句):
            件 = _一件(段, 物, 處, 誰, 被) or (出 and re.fullmatch('\\d+', _去時候(段)) and (向, re.match('\\d+', 段)[0], 誰))
            if 件 and re.search('\\bhad [a-z]+', 段):
                if 件[0] in 早就:
                    return 題
                早就.add(件[0])
            if _拿了再用('' if 件 and str(件[2]).lower() == 'it' else 前段, 段):
                return 題
            前段 = 段
            被 = 被 or bool(re.search('\\d+ (?:[a-z]+ ){0,2}?(?:were|was) ', 段))
            if not 件:
                return 題
            向, 幾, 誰 = 件
            if 向 == '不變' and _只是介紹(段, 物, 處):
                介紹過 = True
            if 向 == '不變' or 段 == 手上:
                continue
            if '度量' in 型別(_單(物.split()[-1])):
                出.append(f"{幾} {物} were {('put' if 向 == '進' else 'taken')} {(介 if 向 == '進' else 'off' if 介 == 'on' else 'out of')} {('' if 處[0].isupper() else 'the ')}{處}.")
                continue
            名 = 物 if 幾 != '1' else ' '.join([*物.split()[:-1], _單(物.split()[-1])])
            出.append(f"{幾} {('more ' if 向 == '進' else '')}{名} {(('came in' if 向 == '進' else 'left') if _會自己動(物.split()[-1]) else ('was ' if 幾 == '1' else 'were ') + ('added' if 向 == '進' else 'removed'))}.")
    if not (出 or 介紹過) or (re.search('\\b(?:left|remain|remaining)\\b', 問) and (not any((x.endswith(('left.', 'removed.')) or ' were taken ' in x for x in 出)))):
        return 題
    那 = f'{介} {處}' if 處[0].isupper() else f'{介} the {處}'
    return ' '.join([f'There were {n} {物} {那}.', *出, f'How many {物} are {那} now?'])
一件 = _一件
寫成數字 = _數字
是人 = _是人

def 待著的樣子(字: str) -> bool:
    return f'are {字.lower()}' in _在這裡
