# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '共用線.json').read_text(encoding='utf-8'))
_式 = lambda s: re.compile(s.replace('{錢}', _表['錢']))
_計費句 = [_式(s) for s in _表['計費句']]
_計費問, _計費問不含 = (re.compile(_表['計費問'], re.I), re.compile(_表['計費問不含'], re.I))
_幾單位句, _幾單位問 = ([_式(s) for s in _表['幾單位句']], re.compile(_表['幾單位問']))
_單價句, _單價問 = ([_式(s) for s in _表['單價句']], re.compile(_表['單價問']))
_占比問, _切成, _幾分之幾句 = (re.compile(_表['占比問']), re.compile(_表['切成']), re.compile(_表['幾分之幾句']))
_變化率問, _變化句 = (re.compile(_表['變化率問']), [re.compile(s) for s in _表['變化句']])
_圍 = re.compile(_表['圍'], re.I)
_限定, _不算限定 = (re.compile(_表['限定']), re.compile(_表['不算限定']))
_折價句 = [re.compile(x) for x in _表['折價句']]
_計費句.append(_式(_表['計費句方']))
_深 = [0]

def _分(式名: str, i=None):
    import 每句出事實 as M
    式 = _表[式名] if i is None else _表[式名][i]
    return re.compile(式.replace('{分片}', M._分片.replace('(?P<f>', '(?:')))

def _去分(問: str) -> str:
    return _分('部分問').sub(lambda m: m[0][len(m['q']) + 4:], 問)

def _算哪部分(餘: list[str], 問: str, 價句: str):
    import 每句出事實 as M
    比 = F(1)
    if re.search(_表['不只一塊'], 問) or _分('部分問').search(_去分(問)) or any((re.search(_表['部分否定'], s) for s in [*餘, 問])):
        return None
    if (m := _分('部分問').search(問)):
        比 = M._分值(m['q'].lower())
        if 比 is None or not 0 < 比 <= 1:
            return None
    elif re.search(_表['部分沒說'], 問):
        return None
    部們 = [(s, m) for s in 餘 for i in range(len(_表['部分句'])) if (m := _分('部分句', i).match(s))]
    餘句 = [(s, m) for s in 餘 if (m := re.match(_表['其餘句'], s))]
    用 = [s for s, _ in 部們 + 餘句]
    if any((s not in [x for x, _ in 餘句] and re.search(_表['部分沒說'], s) for s in 餘)):
        return None
    if not 部們:
        return None if 餘句 else (比, [])
    字 = lambda s: {_單數(w) for w in re.findall('[a-z]+', s.lower())}
    問字 = 字(價句) if re.search(_表['只問總價'], 問) else 字(問)
    物 = [字(m['做']) & 字(價句) & 問字 - set(_表['部分虛字']) for _, m in 部們 + 餘句]
    中 = [i for i, x in enumerate(物) if x]
    比們 = [M._分值(m['q'].lower()) for _, m in 部們]
    if len(中) != 1 or None in 比們 or (not 0 < sum(比們) <= 1) or (比 != 1) or (len(餘句) > 1):
        return None
    return (比們[中[0]] if 中[0] < len(部們) else 1 - sum(比們), 用)

def _單數(w: str) -> str:
    import 詞形
    return 詞形.幹(w) or w

def _同(a: str, b: str) -> bool:
    return [_單數(x) for x in a.split()] == [_單數(x) for x in b.split()]

def _複(單: str) -> str:
    return {'foot': 'feet', 'inch': 'inches'}.get(單, 單 if 單.endswith('s') else 單 + 's')

def _主詞物(句們: list[str], 式: str) -> list[str]:
    出 = []
    for s in 句們:
        m = re.match('(?:An?|The) ((?:[a-z]+ ){0,2}[a-z]+?) (?:is|has|measures)\\b', s)
        if m and re.search(式, s):
            出.append(m[1])
    return list(dict.fromkeys(出))

def _換(句們: list[str], 物: str, 單: str, 圖形: bool=False) -> F | None:
    import 單位換算
    要 = _單數(單.split()[-1])
    有 = {_單數(m) for s in 句們 if re.search(f'\\b{物.split()[-1]}\\b', s) for m in re.findall('\\d (?:square )?([a-z]+)', s)} & set(_表['長'] + _表['重'])
    if not 有 and 圖形:
        有 = {_單數(m) for s in 句們 for m in re.findall('\\d (?:square )?([a-z]+)', s)} & set(_表['長'])
    if len(有) != 1:
        return None
    有 = 有.pop()
    倍 = F(1) if 有 == 要 else 單位換算.倍(有, 要)
    return None if 倍 is None else F(倍) ** (2 if 單.startswith('square ') else 1)

def _問別樣(單: str, 餘: list[str], 問: str, 價句: str) -> bool:
    字 = lambda s: {_單數(w) for w in re.findall('[a-z]+', s.lower())}
    題身物 = set()
    for s in 餘:
        for a, c, d in re.findall('\\d ([a-z]+)(?: of ([a-z]+)| ([a-z]+))?', s):
            題身物 |= {_單數(w) for w in (a, c, d if not a.endswith('s') else '') if w}
    問到 = 字(問) & 題身物
    return bool(問到) and (not 問到 & (字(價句) | {_單數(單.split()[-1])}))

def _問到的(物們: list[str], 問: str) -> list[str]:
    import 圖形關係
    問形 = {w for w in 圖形關係._詞()['圖詞'] if re.search(f'\\b{w}\\b(?! (?:meter|foot|feet|yard|inch|centimeter|kilometer|mile))', 問)}
    if 問形 and (not any((問形 & set(o.split()) for o in 物們))):
        return []
    return [o for o in 物們 if re.search(f'\\b{o}\\b', 問)] or [o for o in 物們 if re.search(f'\\b{o.split()[-1]}\\b', 問)] or 物們

def _子問們(單: str, 餘: list[str], 問: str, 價句: str) -> list[tuple[str, F]]:
    單 = ' '.join((_單數(w) for w in 單.lower().split()))
    m = _限定.search(問)
    限 = ' ' + m[1] if m and (not _不算限定.match(m[1])) else ''
    if 限 and (單.startswith('square ') or 單 in _表['重'] or (單 in _表['長'] and _圍.search(問 + ' ' + 價句))):
        return []
    if 單.startswith('square '):
        物們 = _主詞物(餘, '\\b(?:long|wide|high|tall|side|area|square|radius|diameter|by|length|width)\\b')
        部 = _算哪部分(餘, 問, 價句)
        if 部 is None:
            return []
        選 = _問到的(物們, 問)
        倍 = _換(餘, 選[0], 單, True) if len(選) == 1 else None
        return [(f'What is the area of the {選[0]}?', 倍 * 部[0], *部[1])] if 倍 else []
    if 單 in _表['長'] and _圍.search(問 + ' ' + 價句):
        物們 = _主詞物(餘, '\\b(?:long|wide|side|square|rectang|by|length|width)')
        物們 = _問到的(物們, 問)
        倍 = _換(餘, 物們[0], 單, True) if len(物們) == 1 and (not _分('部分問').search(問)) else None
        return [(f'What is the perimeter of the {物們[0]}?', 倍)] if 倍 else []
    出 = []
    買 = re.compile('\\b(?:buys?|bought|purchase[sd]?)\\b', re.I)
    只買 = bool(re.search('\\b(?:spend|spent|pay|paid)\\b', 問, re.I) and any((買.search(s) for s in 餘)))
    if 單 in _表['重']:
        物們 = [m[1] for s in 餘 if (m := re.search('\\bweight of (?:the )?\\d+ ([a-z]+s)\\b', s))]
        倍 = _換(餘, 物們[0], 單) if len(物們) == 1 else None
        if 倍:
            return [(f'What is the total weight of the {物們[0]}?', 倍)]
    if _問別樣(單, 餘, 問, 價句):
        return []
    import 詞形
    問人 = [w for w in re.findall('\\b[A-Z][a-z]+', 問)[1:]]
    for s in 餘:
        m = re.match(f'((?:An?|The) [a-z]+|[A-Z][a-z]+|He|She|They) ([a-z]+) \\d[\\d.]* {re.escape(_複(單))}\\b|((?:An?|The) [a-z]+|[A-Z][a-z]+|He|She|They) ([a-z]+) 1 {re.escape(單)}\\b', s)
        if m and (物 := re.search(f'\\b{re.escape(_複(單))} of ([a-z]+) ([a-z]+)\\b', s)) and (價 := re.match('(?:The )?([A-Za-z]+) ([a-z]+) (?:costs?|sells?|is|are)\\b', 價句)) and (物[2].rstrip('s') == 價[2].rstrip('s')) and (物[1] != 價[1].lower()):
            return []
        if m and (not (只買 and (not 買.search(s)))):
            主, 動 = (m[1] or m[3], m[2] or m[4])
            主 = re.sub('^An? ', 'the ', 主)
            主 = 主.lower() if 主.split()[0] in ('The', 'He', 'She', 'They', 'the') else 主
            原 = 詞形.動詞原形(動)
            if 原 and (not (問人 and 主[0].isupper() and (主 not in 問人))):
                出.append(f"How many {_複(單)} {('do' if 主 == 'they' else 'does')} {主} {原}{限}?")
    if any((_幾單位句[0].match(s) and _同(_幾單位句[0].match(s)['物'], 單) for s in 餘)):
        出.append(f'How many {_複(單)} are needed{限}?')
    if 問人 and (not 出):
        return []
    出 = 出 or [f'How many {_複(單)} are there{限}?']
    return [(x, F(1)) for x in dict.fromkeys(出)]

def _往回問(單: str, 餘: list[str], 問: str, 率句: str):
    import 指揮前置
    得 = []
    for 子, 倍, *去 in _子問們(單, 餘, 問, 率句):
        r = 指揮前置._事實表答一(' '.join([*(s for s in 餘 if s not in 去), 子]))
        if r.get('判') == '答':
            得.append((F(str(r['答'])) * 倍, r, 子))
    if not 得 or len({x[0] for x in 得}) != 1 or 得[0][0] <= 0:
        return None
    return 得[0]

def _有東西沒價(句們: list[str], 單: str) -> bool:
    import 句法解壓
    import 標準說法
    from 每句出事實 import _幹
    單幹 = _幹(單.split()[-1].lower())
    if 單幹 in {_幹(w) for w in re.findall('[a-z]+', 句們[-1].lower())}:
        return False
    買 = re.compile('(?i)\\b(?:' + '|'.join(map(re.escape, 標準說法._清.get('動詞') or ['bought'])) + ')\\b')
    買句 = [s for s in 句們[:-1] if 買.search(s)]
    物們 = {_幹(x) for x in 句法解壓._數物們(買句)}
    if 單幹 not in 物們:
        return False
    有價 = {_幹(w) for s in 句們[:-1] if re.search('\\$|\\bdollars?\\b|\\bcents?\\b', s) for w in re.findall('[a-z]+', s.lower())}
    return bool(物們 - {單幹} - 有價)

def _線們(句們: list[str]):
    問 = 句們[-1]
    if _計費問.search(問) and (not _計費問不含.search(_去分(問))):
        for i, s in enumerate(句們[:-1]):
            for 式 in _計費句:
                if (m := 式.match(s)):
                    if _有東西沒價(句們, m['單']):
                        break
                    yield ('計費', F(m['錢甲'] or m['錢乙']), m['單'], i)
                    break
    elif (m0 := _幾單位問.match(問)):
        for i, s in enumerate(句們[:-1]):
            for 式 in _幾單位句:
                m = 式.match(s)
                if m and _同(m['物'], m0['物']):
                    yield ('每份', F(m.groupdict().get('頂') or 1) / F(m['底'] or 1), m['單'], i)
                    break

def _寫(x: F) -> str:
    return str(x.numerator) if x.denominator == 1 else str(x)

def _成(子r: dict, 值: F, 線: str, 說: str) -> dict:
    return dict(子r, 判='答', 答=_寫(值), 因='', 類='答', 來源=f"共用線·{線}：{說}｜{子r.get('來源') or ''}", 表=f"{子r.get('表') or ''}\n# 共用線·{線}：{說} → {_寫(值)}", 單位=None, 共用線=線)

def _單價(句們, i, m):
    import 指揮前置
    子問 = f"How much money does {m['主']} have?"
    _深[0] += 1
    try:
        r = 指揮前置._事實表答一(' '.join([*句們[:i], *句們[i + 1:-1], 子問]))
    finally:
        _深[0] -= 1
    if r.get('判') != '答' or not int(m['數']):
        return None
    return _成(r, F(str(r['答'])) / int(m['數']), '單價', f"{子問} → {r['答']}，÷ {m['數']}")

def _占比(句們: list[str], m) -> dict | None:
    import 指揮前置
    身, 物, 後 = (句們[:-1], re.sub('^(?:original|initial|starting) ', '', m['物']), m['後'])
    文 = ' '.join(身)

    def 問(句們_, 子):
        _深[0] += 1
        try:
            r = 指揮前置._事實表答一(' '.join([*句們_, 子]))
        finally:
            _深[0] -= 1
        return (F(str(r['答'])), r) if r.get('判') == '答' else None
    全 = 部 = 剩 = None
    詞 = lambda s: {_單數(w) for w in re.findall('[a-z]+', s.lower())}
    虛 = {'is', 'are', 'was', 'were', 'do', 'did', 'the', 'a', 'an', 'he', 'she', 'they', 'it', 'his', 'her', 'their', 'be', 'ha', 'have', 'had', 'to', 'in', 'of', 'by', 'total'}
    新詞 = {w for w in re.findall('[a-z]+', 後.lower()) if w not in 虛 and w not in ('does', 'has') and (_單數(w) not in 詞(文))}
    直 = [x for x in _幾分之幾句.finditer(文) if _同(x['物'], 物)]
    切 = _切成.search(文)
    if len(直) == 1 and len(re.findall('\\d+', 文)) == 2 and (not 新詞) and (not re.search('\\b(?:not|wrong|incorrect\\w*|remain\\w*|left|miss\\w*)\\b', 後 + ' ' + 文)):
        部, 全, r = (F(直[0]['部']), F(直[0]['全']), {})
        說 = f"{直[0]['部']} of {直[0]['全']} {物}"
    else:
        if 切 and _同(切['整'], 物.split()[-1]):
            全, 物 = (F(切['數']), 切['份'])
        if re.match('(?:remain|(?:is|are|was|were) (?:left|remaining))', 後) and re.search('\\b(?:add|buy|bought|get|got|receiv|find|found|more|another|refill)', 文):
            return None
        if 全:
            pass
        elif re.match('(?:remain|(?:is|are|was|were) (?:left|remaining))', 後):
            首 = [s for s in 身 if re.search(f'\\d (?:[a-z]+ )?{re.escape(_複(_單數(物.split()[-1])))}\\b', s)]
            得 = 問(首[:1], f'How many {物} are there?') if 首 else None
            全 = 得[0] if 得 else None
        else:
            頭 = re.escape(_複(_單數(物.split()[-1])))
            有 = [s for s in 身 if re.search(f'\\b(?:has|had|have|there (?:is|are|was|were)|contains?|holds?|held)\\b.*\\d (?:[a-z]+ )*{頭}\\b', s, re.I)]
            全問 = lambda 句: 問(句, f'How many {物} are there in total?') or 問(句, f'How many {物} are there?')
            得, 後來 = (全問(有) if 有 else None, 全問(身))
            全 = 得[0] if 得 else None
            剩 = 後來[0] if 後來 and 全 is not None and (後來[0] != 全) else None
            if 全 is not None and 後來 and (後來[0] != 全) and (not (後來[0] < 全 and re.match('(?:did|does|do)\\b', 後))):
                return None
        if not 全 or 全 <= 0:
            return None
        尾 = 'are left' if 後.startswith('remain') or 後.endswith(' remaining') or 後.endswith(' left') else re.sub('^(?:is|was)\\b', 'are', 後)
        子 = f'How many {物} {尾}?'
        得 = 問(身, 子)
        if not 得:
            return None
        部, r = 得
        if 剩 is not None and 全 - 部 != 剩:
            return None
        說 = f'{子} → {_寫(部)}，共 {_寫(全)}'
    if not 0 <= 部 <= 全:
        return None
    值 = 部 / 全 * (1 if m['式'] == 'fraction' else 100)
    出 = _成(r, 值, '占比', 說)
    if m['式'] != 'fraction':
        出['單位'] = '%'
    return 出

def _變化率(句們: list[str], m) -> dict | None:
    文 = ' '.join(句們[:-1])
    們 = [x for 式 in _變化句 for x in 式.finditer(文)]
    數 = re.findall('\\d+(?:\\.\\d+)?', re.sub('\\b(?:in|over|after|during) (?:1|one|a|\\d+) (?:year|month|week|day)s?\\b', '', 文))
    if len(們) != 1 or len(數) != 2:
        return None
    前, 後 = (F(們[0]['前']), F(們[0]['後']))
    升 = (m['向甲'] or m['向乙']).startswith(('inc', 'gr', 'ri'))
    if 前 <= 0 or 前 == 後 or (後 > 前) != 升:
        return None
    出 = _成({}, abs(後 - 前) / 前 * 100, '變化率', f'（{_寫(後)} − {_寫(前)}）÷ {_寫(前)}')
    出['單位'] = '%'
    return 出

def 折價(題: str, 解):
    if not re.search('\\b(?:discount|coupon|voucher)\\b', 題, re.I) or _深[0]:
        return None
    import 題文正規
    句們 = [s.strip() for s in 題文正規.切句(題.strip())]
    中 = [(i, m) for i, s in enumerate(句們[:-1]) for 式 in _折價句 if (m := 式.match(s))]
    if len(中) != 1 or not re.search('\\bdiscount|coupon|voucher\\b', 句們[中[0][0]], re.I):
        return None
    if not _計費問.match(句們[-1]) or _計費問不含.search(句們[-1]) or re.search('\\b(?:earn|make|charge)\\b', 句們[-1]):
        return None
    i, m = 中[0]
    餘 = 句們[:i] + 句們[i + 1:]
    if re.search('\\b(?:discounts?|coupons?|vouchers?)\\b|%|\\bpercent\\b', ' '.join(餘), re.I):
        return None
    _深[0] += 1
    try:
        子r = 解(' '.join(餘)) or {}
    finally:
        _深[0] -= 1
    折 = F(m['折'] or m['折乙'])
    if 子r.get('判') != '答' or not re.fullmatch('-?\\d+(?:[./]\\d+)?', str(子r.get('答'))) or F(str(子r['答'])) < 折:
        return dict(子r, 判='拒', 答=None, 類='漏讀', 因=f'【漏讀】折價 {_寫(折)} 元接不上：不看折價時要付多少，答不出', 來源='共用線·折價')
    return _成(子r, F(str(子r['答'])) - 折, '折價', f"{子r['答']} － {_寫(折)}")

def 接(題: str, 原因: str=''):
    if _深[0] >= 3 or 原因.startswith('【規則守門】'):
        return None
    import 題文正規
    import 共用線_分份
    題 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題.strip())
    if (份 := 共用線_分份.接(題)):
        return 份
    句們 = [s.strip() for s in 題文正規.切句(題)]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    if (m0 := _變化率問.match(句們[-1])):
        return _變化率(句們, m0)
    if (m0 := _占比問.match(句們[-1])):
        return _占比(句們, m0)
    if (m0 := _單價問.match(句們[-1])):
        有 = [(i, m) for i, s in enumerate(句們[:-1]) for 式 in _單價句 if (m := 式.match(s)) and _同(m['物'], m0['物'])]
        return _單價(句們, *有[0]) if len(有) == 1 else None
    線們 = list(_線們(句們))
    if len(線們) > 1:
        名 = [x for x in 線們 if (m := re.match('(?:The )?([A-Z]?[a-z]+) costs? ', 句們[x[3]])) and re.search(f'\\b{m[1]}\\b', 句們[-1], re.I)]
        if len(名) == 1 and len({x[0] for x in 線們}) == 1:
            去 = {x[3] for x in 線們} - {名[0][3]}
            句們 = [s for i, s in enumerate(句們) if i not in 去]
            線們 = list(_線們(句們))
    if len(線們) != 1:
        return None
    線, 率, 單, i = 線們[0]
    _深[0] += 1
    try:
        得 = _往回問(單, 句們[:i] + 句們[i + 1:-1], 句們[-1], 句們[i])
    finally:
        _深[0] -= 1
    if not 得:
        return None
    量, 子r, 子問 = 得
    值 = 量 * 率
    if 線 == '每份' and 值.denominator != 1 and re.search('\\bneeded\\b', 句們[-1]):
        return None
    return _成(子r, 值, 線, f'{子問} → {_寫(量)} {單}，× {_寫(率)}')
