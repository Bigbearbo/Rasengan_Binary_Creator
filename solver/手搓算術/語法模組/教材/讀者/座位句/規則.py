# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名, _域, _鍵 = ('座位句', '座位', ('場', 'main'))
_選 = lambda k: '(?:' + '|'.join((re.escape(w) for w in sorted(_表[k], key=len, reverse=True))) + ')'
_有 = {k: re.compile(f'(?i)\\b{_選(k)}\\b') for k in ('佔', '空', '不佔', '站', '坐著', '坐下', '離開', '變空', '載客', '容量')}
_比 = re.compile('(?i)^(?:(?P<p>\\d+(?:\\.\\d+)?)\\s*(?:%|percent)|(?P<f>\\d+/\\d+)|(?P<w>half|(?:an?|one|two|three|\\d)[ -](?:half|third|quarter|fourth|fifth)s?)) (?:of )?(?:all )?(?:the |its )')
_分母 = {'half': 2, 'third': 3, 'quarter': 4, 'fourth': 4, 'fifth': 5}
_拿走 = re.compile('\\b(?:[Tt]aken|[Tt]ook|[Tt]akes?) (?:away|out|off|home|from|to|down|inside|outside|by [A-Z])')
_否, _別時 = (re.compile(_表['否定']), re.compile(_表['別的時點']))

def _子(簿):
    import 子表
    return 子表.取(簿)

def _幹(w):
    import 每句出事實 as M
    return M._幹(w.lower())

def _位子(簿, 段: str, 要有帳=True):
    for w in re.findall('[A-Za-z]+', 段):
        d = _幹(w)
        if d in _表['位子'] and (not 要有帳 or any((_幹(k.split()[-1]) == d for k in 簿.物))):
            return d
    return None

def _記(讀者, 句號, x, 屬性, 註=None, 值=None, 場=None):
    簿 = 讀者.簿
    v = 簿.新量名('位')
    簿.量名[v] = x[2] if x else 值
    _子(簿).記(_域, _鍵, 屬性, v, 句號, 註=註)
    _子(簿).記('座位場', _鍵, v, None, 句號, 註=場)
    if x:
        讀者.登記(句號, x, v, '', '', '座位' + 屬性, f'S{句號}.{屬性}')

def _比值(m):
    if m['p']:
        return F(m['p']) / 100
    if m['f']:
        return F(m['f'])
    字 = re.split('[ -]', m['w'].lower())
    子 = (int(字[0]) if 字[0].isdigit() else {'two': 2, 'three': 3}.get(字[0], 1)) if len(字) == 2 else 1
    return F(子, _分母[字[-1].rstrip('s') if 字[-1] != 'half' else 'half'])
_場 = re.compile('(?i)\\b(?:in|on|at|inside|aboard) (?:the|a|an|this|that) (?:[a-z]+ )?(?P<w>[a-z]+)\\b')
_不是場 = {'moment', 'beginning', 'start', 'end', 'noon', 'stop', 'front', 'back', 'morning', 'afternoon', 'evening', 'night', 'time', 'day', 'station', 'total'}

def _說到場(段: str):
    for m in _場.finditer(段):
        w = _幹(m['w'])
        if w not in _不是場 and w not in _表['位子']:
            return w
    return None

def _主們(簿, 詞):
    號們 = {v for k, v in 簿.物.items() if _幹(k.split()[-1]) == 詞}
    名 = {v: k for k, v in 簿.人.items()}
    return {_幹(str(名[f[3]]).split()[-1]): str(名[f[3]]) for f in 簿.事實 if f[0] == '量' and f[4] in 號們 and (f[3] in 名)}

def _有帳(簿, 詞):
    號 = 簿.物.get(詞)
    return 號 is not None and any((f[0] in ('量', '移轉') and 號 in f for f in 簿.事實))

def 讀(讀者, 句號: int, 句: str):
    import 每句出事實 as M
    簿, 表 = (讀者.簿, _子(讀者.簿))
    數們 = M._數們(句)
    if _拿走.search(句):
        return '不歸'
    全滿 = re.match('(?i)^(?:all|every|each)\\b', 句)
    if not 數們 and (not 全滿) and (not _比.match(句)):
        return '不歸'
    點 = [0] + [m.end() for m in re.finditer('(?i),?\\s+and\\s+(?=(?:all|every)\\b)|,?\\s+and\\s+|,\\s+|;\\s*', 句) if any((m.end() <= x[0] <= m.end() + 12 for x in 數們)) or re.match('(?i)(?:all|every)\\b|carr', 句[m.end():])] + [len(句)]
    段們 = [(a, b) for a, b in zip(點, 點[1:]) if b > a]
    while len(段們) > 1 and (not any((段們[0][0] <= x[0] < 段們[0][1] for x in 數們))) and (not 全滿):
        段們[:2] = [(段們[0][0], 段們[1][1])]
    動 = 0
    for a, b in 段們:
        段 = re.sub('(?i),?\\s+and$', '', 句[a:b].strip(' .,'))
        在 = [x for x in 數們 if a <= x[0] < b]
        r = _讀段(讀者, 句號, 句, 段, 在, 表, M)
        if r == '不歸':
            return '不歸'
        if r:
            return r
        動 += 1
    return None if 動 else '不歸'

def _比值(m):
    if m['p']:
        return F(m['p']) / 100
    if m['f']:
        return F(m['f'])
    字 = re.split('[ -]', m['w'].lower())
    子 = (int(字[0]) if 字[0].isdigit() else {'two': 2, 'three': 3}.get(字[0], 1)) if len(字) == 2 else 1
    return F(子, _分母[字[-1].rstrip('s') if 字[-1] != 'half' else 'half'])
_場 = re.compile('(?i)\\b(?:in|on|at|inside|aboard) (?:the|a|an|this|that) (?:[a-z]+ )?(?P<w>[a-z]+)\\b')
_不是場 = {'moment', 'beginning', 'start', 'end', 'noon', 'stop', 'front', 'back', 'morning', 'afternoon', 'evening', 'night', 'time', 'day', 'station', 'total'}

def _說到場(段: str):
    for m in _場.finditer(段):
        w = _幹(m['w'])
        if w not in _不是場 and w not in _表['位子']:
            return w
    return None

def _主們(簿, 詞):
    號們 = {v for k, v in 簿.物.items() if _幹(k.split()[-1]) == 詞}
    名 = {v: k for k, v in 簿.人.items()}
    return {_幹(str(名[f[3]]).split()[-1]): str(名[f[3]]) for f in 簿.事實 if f[0] == '量' and f[4] in 號們 and (f[3] in 名)}

def _有帳(簿, 詞):
    號 = 簿.物.get(詞)
    return 號 is not None and any((f[0] in ('量', '移轉') and 號 in f for f in 簿.事實))

def 讀(讀者, 句號: int, 句: str):
    import 每句出事實 as M
    簿, 表 = (讀者.簿, _子(讀者.簿))
    數們 = M._數們(句)
    if _拿走.search(句):
        return '不歸'
    全滿 = re.match('(?i)^(?:all|every|each)\\b', 句)
    if not 數們 and (not 全滿) and (not _比.match(句)):
        return '不歸'
    點 = [0] + [m.end() for m in re.finditer('(?i),?\\s+and\\s+(?=(?:all|every)\\b)|,?\\s+and\\s+|,\\s+|;\\s*', 句) if any((m.end() <= x[0] <= m.end() + 12 for x in 數們)) or re.match('(?i)(?:all|every)\\b|carr', 句[m.end():])] + [len(句)]
    段們 = [(a, b) for a, b in zip(點, 點[1:]) if b > a]
    while len(段們) > 1 and (not any((段們[0][0] <= x[0] < 段們[0][1] for x in 數們))) and (not 全滿):
        段們[:2] = [(段們[0][0], 段們[1][1])]
    動 = 0
    for a, b in 段們:
        段 = re.sub('(?i),?\\s+and$', '', 句[a:b].strip(' .,'))
        在 = [x for x in 數們 if a <= x[0] < b]
        r = _讀段(讀者, 句號, 句, 段, 在, 表, M)
        if r == '不歸':
            return '不歸'
        if r:
            return r
        動 += 1
    return None if 動 else '不歸'

def _讀段(讀者, 句號, 句, 段, 在, 表, M):
    簿 = 讀者.簿
    位 = _位子(簿, 段)
    if not 位 and re.search(f"(?i)\\b\\d+ {_選('佔')} [a-z]+$", 段) or 表.查(_域):
        位 = _位子(簿, 段, 要有帳=False)
    場 = _說到場(段)
    在場 = bool(re.search('(?i)\\b(?:are|were) (?:in|on|at|aboard) ', 段) and (位 or (場 and any((場 in _主們(簿, d) for d in _表['位子'])))))
    全 = re.match('(?i)^(?:all|every|each)\\b', 段)
    m = re.match(f"(?i)^(?:each|every|one|an?) (?P<d>[a-z]+) {_選('容量')} \\d+(?:\\.\\d+)? (?P<u>[a-z]+)$", 段)
    if m and _幹(m['d']) in _表['位子'] and (len(在) == 1) and 位 and (_幹(m['u']) not in _表['位子']):
        if 表.末(_域, _鍵, '容'):
            return '【規則守門】座位句：一個位子坐幾人說了兩次'
        _記(讀者, 句號, 在[0], '容', 註=位)
        return None
    if not 在場 and (not any((_有[k].search(段) for k in ('佔', '空', '不佔', '站', '坐著', '坐下', '離開', '變空', '載客')))):
        if _位子(簿, 段, 要有帳=False) and len(在) == 1 and (段 != 句.strip(' .')) and re.search('(?i)\\b(?:has|have|had|there (?:is|are|were)|contains?)\\b', 段):
            return '不歸' if M._敘(讀者, 句號, 句[:句.index(段)] + 段 + '.') else None
        return '不歸'
    if not 位 and (not any((_幹(k.split()[-1]) in _表['位子'] for k in 簿.物))):
        return '不歸'
    if len(在) > 1:
        return '不歸'
    if (位 or _有['坐著'].search(段)) and (_否.search(段) or _別時.search(段)):
        return f'【規則守門】座位句：說的不是現在佔著的位子：{段[:60]}'
    if 場 and (not (_有['站'].search(段) or _有['不佔'].search(段))) and (not any((re.search(f"(?i)\\b{re.escape(場[:-1] if 場.endswith('y') else 場)}", t) for t in list(getattr(讀者, '句們', [])[:句號]) + [句[:句.index(段)]]))):
        return f'【規則守門】座位句：前面沒說過 {場}，位子是不是同一個地方的不知道'
    x = 在[0] if 在 else None
    if _有['變空'].search(段) and 位 and x:
        _記(讀者, 句號, x, '離', 註=位, 場=場)
        return None
    比 = _比.match(段)
    if 比 and 位 and (_有['佔'].search(段) or _有['空'].search(段)):
        種 = '空比' if _有['空'].search(段) else '佔比'
        _記(讀者, 句號, None, 種, 註=位, 值=_比值(比), 場=場)
        if x:
            讀者.登記(句號, x, _子(簿).末(_域, _鍵, 種)['量號'], '', '', '座位' + 種, f'S{句號}.{種}')
        return None
    if re.match('\\s*(?:%|percent)|/', 句[x[1]:] if x else ''):
        return '不歸'
    數後 = re.findall('[A-Za-z]+', 句[x[1]:])[:3] if x else []
    數位 = next((_幹(w) for w in 數後 if _幹(w) in _表['位子']), None)
    數人 = next((w.lower() for w in 數後 if w.lower() not in ('more', 'new', 'seated', 'standing', 'other', 'of', 'the', 'them', 'additional')), '')
    if x and (not 位) and re.match(f"(?i)\\s*(?:of them )?(?:are|were) (?:already )?{_選('佔')}$", 句[x[1]:].split('.')[0].strip()):
        種們 = {_幹(k.split()[-1]) for k in 簿.物} & set(_表['位子'])
        if len(種們) == 1:
            _記(讀者, 句號, x, '佔', 註=種們.pop(), 場=場)
            return None
    if 全 and 位 and x and _有['佔'].search(段) and re.search('(?i)\\bby $', 句[:x[0]]):
        if x[2] != 1:
            return '【規則守門】座位句：一個位子坐好幾人'
        _記(讀者, 句號, None, '滿', 註=位, 場=場)
        讀者.登記(句號, x, 表.末(_域, _鍵, '滿')['量號'], '', '', '座位滿', f'S{句號}.滿')
        return None
    if 全 and 位 and _有['佔'].search(段) and (x is None or 數位 == 位):
        _記(讀者, 句號, x, '滿', 註=位, 場=場)
        return None
    if x is None:
        return '不歸'
    if 數位 and (not re.search('(?i)\\btakes?\\b|\\btook\\b', 句[x[1]:x[1] + 25])):
        if _有['空'].search(段):
            _記(讀者, 句號, x, '空', 註=數位, 場=場)
            return None
        if _有['佔'].search(段):
            _記(讀者, 句號, x, '佔', 註=數位, 場=場)
            return None
        return '不歸'
    if not 數人 or 數位:
        return '不歸'
    人 = _幹(數人)
    if _有['站'].search(段):
        _記(讀者, 句號, x, '站', 註=人, 場=場)
        return None
    if _有['不佔'].search(段):
        _記(讀者, 句號, x, '場外', 註=人, 場=場)
        return None
    if _有['載客'].search(段):
        _記(讀者, 句號, x, '總人', 註=人, 場=場)
        return None
    if _有帳(簿, 人) and (not _有['坐著'].search(段)):
        return '不歸'
    if _有['離開'].search(段):
        _記(讀者, 句號, x, '離', 註=人 if 位 or _有['坐著'].search(段) else '沒說坐站', 場=場)
        return None
    if _有['坐著'].search(段) or _有['坐下'].search(段) or 在場:
        if re.search('(?i)\\bpark', 段) and (not any((_幹(k.split()[-1]) in ('space', 'spot', 'stall', 'place', 'bay', 'slot') for k in 簿.物))):
            return '【規則守門】座位句：停車不佔座位'
        _記(讀者, 句號, x, '佔', 註=人, 場=場)
        return None
    return '不歸'

def _問現成(讀者, 詞: str, 場名=None):
    import 每句出事實 as M
    簿 = 讀者.簿
    號們 = {k: v for k, v in 簿.物.items() if _幹(k.split()[-1]) == 詞}
    主們 = {f[3] for f in 簿.事實 if f[0] == '量' and f[4] in 號們.values()}
    if len(主們) > 1 and (not 場名):
        return (None, f'【規則守門】座位句：不只一個地方有 {詞}，不知道問哪一個')
    名 = next(iter(號們), 詞)
    舊, _問中[0] = (簿.問, True)
    藏 = {k: c for k, c in 簿.數格.items() if str(c.get('角色', '')).startswith('座位')}
    for k in 藏:
        del 簿.數格[k]
    try:
        因 = M._讀問(讀者, f'How many {_複(名)} does the {場名} have?' if 場名 else f'How many {_複(名)} are there in total?')
    finally:
        _問中[0] = False
        簿.數格.update(藏)
    總, 簿.問 = (簿.問, 舊)
    return (None, 因) if 因 or not 總 else (總, None)
_問中 = [False]

def _複(詞):
    return 詞 + ('es' if re.search('(?:s|x|ch|sh)$', 詞) else 's')

def 讀問(讀者, 問句: str):
    if _問中[0]:
        return '不歸'
    簿, 表 = (讀者.簿, _子(讀者.簿))
    錄 = 表.查(_域)
    q = re.sub('(?i)\\s+(?:now|right now|today|currently)(?=[ ?])', '', 問句.strip())
    m = re.match('(?i)^how many (?P<更>more |other )?(?P<餘>.+)\\?$', q)
    if not m:
        return '不歸'
    餘 = m['餘']
    if re.search('(?i)\\b(?:each|every|per|one)\\b', 餘):
        return '不歸' if not 錄 else '【規則守門】座位句：問的是每一個裡有幾個，這裡只算一共'
    if 錄 and re.search('(?i)\\b(?:at first|originally|initially|(?:in|at) the (?:beginning|start)|to (?:begin|start) with|before)\\b', 餘):
        return '【規則守門】座位句：問的是一開始，這裡只算最後'
    位 = _位子(簿, 餘)
    空問 = bool(位 and (_有['空'].search(餘) or re.search('(?i)\\b(?:left|remain|remaining)\\b', 餘) or (_有['佔'].search(餘) and _否.search(餘))))
    if not 錄 and (not (空問 and _有['空'].search(餘))):
        return '不歸'
    取 = lambda k: [r['量號'] for r in 表.查(_域, _鍵, k)]
    佔, 離, 空, 站, 滿, 總人, 容 = (取(k) for k in ('佔', '離', '空', '站', '滿', '總人', '容'))
    頭 = re.findall('[A-Za-z]+', 餘)
    人問 = 頭 and _幹(頭[0]) not in _表['位子'] and (not _有['空'].match(餘))
    場 = _說到場(餘)
    if 場 and (not any((re.search(f"(?i)\\b{re.escape(場[:-1] if 場.endswith('y') else 場)}", t) for t in getattr(讀者, '句們', [])[:-1]))):
        return '不歸' if not 錄 else f'【規則守門】座位句：前面沒說過 {場}'
    if 空問:
        種 = '空'
    elif 位 and _幹(頭[0]) in _表['位子'] and _有['佔'].search(餘) and (not m['更']):
        種 = '佔'
    elif 位 and (not m['更']) and re.fullmatch('(?i)[a-z]+(?: [a-z]+)? (?:(?:are|were)(?: there)?|does [a-z ]+ have)(?: (?:in total|altogether|in all|(?:in|on|at) (?:the )?[a-z ]+))?', 餘):
        種 = '總'
    elif 人問 and m['更'] and re.search('(?i)\\bcan\\b', 餘):
        種 = '空人'
    elif 人問 and _有['站'].search(餘):
        種 = '站'
    elif 人問 and _有['坐著'].search(餘):
        種 = '佔'
    elif 人問 and (not m['更']) and re.search('(?i)^[a-z]+ (?:are|were)(?: there)? (?:on|in|aboard)\\b', 餘):
        種 = '上'
    else:
        return '【不支援】座位句：題目在說有沒有人坐，這個問法還不會' if any((r['屬性'] != '滿' for r in 錄)) else '不歸'
    單 = next((r['註'] for r in 錄 if r['註'] in _表['位子']), None) or 位 or next((_幹(k.split()[-1]) for k in 簿.物 if _幹(k.split()[-1]) in _表['位子']), None)
    if 位 and 單 != 位:
        return '【規則守門】座位句：問的位子跟前面說的不是同一種'

    def 開(前):
        v = 簿.新量名(前)
        簿.量名[v] = None
        return v

    def 加(總, 部):
        import 教材
        ID = f'座{len(簿.事實) + 1}'
        簿.事實.append(('加總', ID, 讀者.t, 總, 部))
        教材.註(簿, ID, _名)
    if 容 and (種 != '空人' or 滿 or any((r['註'] in _表['位子'] for r in 錄 if r['屬性'] in ('佔', '離', '空')))):
        return '【規則守門】座位句：一個位子坐好幾人，佔幾個位子不明'
    主 = _主們(簿, 單)
    場名 = None
    if len(主) > 1:
        場名 = 主.get(場)
        錄場 = {r['屬性']: r['註'] for r in 表.查('座位場')}
        if not 場名 or any((錄場.get(r['量號']) is None for r in 錄)):
            return '【規則守門】座位句：不只一個地方有位子，沒說是哪一個'
        佔, 離, 空, 站, 滿, 總人, 容 = ([v for v in k if 錄場.get(v) == 場] for k in (佔, 離, 空, 站, 滿, 總人, 容))
    elif 主 and 場 and (場 not in 主) and (場 not in {_幹(str(k).split()[-1]) for k in list(簿.物) + list(簿.人)}):
        return '【規則守門】座位句：問的地方不是有位子的那個地方'
    if 種 == '空' and 空 and (not (佔 or 離 or 滿 or 站)):
        if len(空) == 1:
            簿.問 = 空[0]
            return None
    if 種 == '總' and (not _主們(簿, 單)) and 佔 and 空:
        求 = 開('總位')
        加(求, 佔 + 空)
        簿.問 = 求
        return None
    總位, 因 = _問現成(讀者, 單, 場名)
    if 因:
        return 因 if 因.startswith('【規則守門】') else '【規則守門】座位句：不知道一共有幾個位子' if 錄 else '不歸'
    if 種 == '總':
        簿.問 = 總位
        return None
    if 站 and any((r['註'] == '沒說坐站' for r in 表.查(_域, _鍵, '離'))):
        return '【規則守門】座位句：下車的是坐著的還是站著的沒說'
    if 容:
        import 教材
        大 = 開('容')
        ID = f'座{len(簿.事實) + 1}'
        簿.事實.append(('比較', ID, 讀者.t, 大, 總位, 簿.物號(單), '倍', 簿.量名[容[0]]))
        教材.註(簿, ID, _名)
        總位 = 大
    for v in 滿:
        加(總位, [v])
        佔 = 佔 + [v]
    for k, 收 in (('佔比', 佔), ('空比', 空)):
        for v in 取(k):
            import 教材
            w = 開('位')
            ID = f'座{len(簿.事實) + 1}'
            簿.事實.append(('比較', ID, 讀者.t, w, 總位, 簿.物號(單), '倍', 簿.量名[v]))
            教材.註(簿, ID, _名)
            收.append(w)
    人帳 = None
    人詞 = _幹(頭[0]) if 人問 else next((k for k in 簿.物 if k in ('passenger', 'people', 'person', 'patient', 'guest', 'student', 'car', 'customer') and _有帳(簿, k)), None)
    if 人詞 and _有帳(簿, 人詞):
        人帳, 因 = _問現成(讀者, 人詞)
        if 因:
            return '【規則守門】座位句：有幾個人讀不準'
    elif len(總人) == 1:
        人帳 = 總人[0]
    if len(總人) > 1 or (總人 and 人詞 and _有帳(簿, 人詞)):
        return '【規則守門】座位句：總共幾個人說了兩次'
    if 種 == '站':
        if not 人帳 or 站 or (not 佔) or 離 or 空:
            return '【規則守門】座位句：站著幾個，缺總人數或坐著的人數'
        求 = 開('站')
        加(人帳, 佔 + [求])
        加(總位, 佔 + [開('空')])
        簿.問 = 求
        return None
    if 種 == '上' and 人帳:
        return '不歸'
    if not 佔 and (not 空):
        if not 人帳 or 站:
            return '【規則守門】座位句：沒說有幾個位子有人' if 錄 else '不歸'
        佔 = [人帳]
    elif 人帳 and 種 != '上' and (not 站):
        return '【規則守門】座位句：有總人數又有坐著的人數，站著的沒說'
    if 空 and (佔 or len(空) > 1):
        if len(空) > 1:
            return '【規則守門】座位句：空位說了兩次'
    佔末 = 開('佔末')
    if 佔:
        加((開後 := 開('佔全')), 佔)
        加(開後, 離 + [佔末])
    elif 離:
        return '【規則守門】座位句：只說空了幾個又有人離開，先後不明'
    空末 = 空[0] if 空 else 開('空')
    if 空 and 離:
        return '【規則守門】座位句：給了空位又有人離開，先後不明'
    加(總位, [佔末, 空末])
    if 種 == '上':
        求 = 開('在場')
        加(求, [佔末] + 站)
        簿.問 = 求
    else:
        簿.問 = 佔末 if 種 == '佔' else 空末
    return None
