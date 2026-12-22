# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 具名實體
_標 = 987654321

def 幾個(q: str) -> int:
    import 圖形
    return len({(c, h) for _, _, c, h in 具名實體.找(q, 圖形._圖形們()[0])})

def _展(p: str, d: dict) -> str:
    for k, v in d.items():
        p = p.replace('{' + k + '}', v)
    return p

def _分句(句們):
    出 = []
    for s in 句們:
        出 += [x.strip() for x in re.split('(?:,? and |, while |; ?|, )(?=[A-Z][a-z]+ ' + 具名實體.表['代號'] + ' (?:has|is|measures|with)\\b)', s) if x.strip()]
    return 出

def _綁句(s, 屬性表, 剩詞, 類們):
    import 圖形
    綁, 吃 = 圖形._綁(s, 屬性表)
    if not 綁:
        return None
    餘 = list(s)
    for a, b in 吃:
        餘[a:b] = ' ' * (b - a)
    字們 = re.findall('[A-Za-z]+|\\d+', ''.join(餘).lower())
    if any((w not in 剩詞 and w not in 類們 for w in 字們)):
        return None
    return [(屬, re.sub('(?i)\\s+of\\s+the\\s+(?:' + '|'.join(map(re.escape, sorted(類們, key=len, reverse=True))) + ')\\b', '', s[a:b])) for 屬, _, _, (a, b) in 綁]

def 讀(讀者, q: str):
    import 圖形
    import 題文正規
    import 概念詞
    import 子表
    import 數 as _數
    圖詞, _ = 圖形._圖形們()
    if not 具名實體.找(q, 圖詞):
        return '不歸'
    d = 具名實體.表['圖形']
    句們 = [s.strip() for s in 題文正規.切句(q.strip(), '舊前瞻大寫括號') if s.strip()]
    if len(句們) < 2:
        return '不歸'
    問, 設 = (句們[-1], _分句(句們[:-1]))
    屬性表 = {}
    for x in 概念詞._說法行('量·圖形屬性'):
        槽 = x.get('槽位對應') or {}
        屬性表[x['詞'].lower()] = (槽.get('屬性'), 槽.get('形'))
    剩詞 = set(d['剩詞'])
    排 = lambda ws: '(?:' + '|'.join((re.escape(w) for w in sorted(ws, key=len, reverse=True))) + ')'
    屬詞 = 排((w for w, (_, 形) in 屬性表.items() if 形 == '名詞'))
    形詞 = 排((w for w, (_, 形) in 屬性表.items() if 形 == '形容詞'))
    倍式 = 排(d['倍']) + '|(?:\\d+(?:\\.\\d+)?|[a-z]+) times|(?:one|a|two|three|\\d+)[ -](?:half|third|quarter|fourth|fifth)s?(?: of)?|\\d+/\\d+(?: of)?'
    實 = lambda n: f"(?P<{n}類>{排(圖詞)}) (?P<{n}號>(?-i:{具名實體.表['代號']}))"
    關係式們 = [_展(p, {'甲': 實('甲'), '乙': 實('乙'), '屬詞': 屬詞, '形詞': 形詞, '倍': 倍式}) for p in d['關係']]
    段: dict = {}
    關係 = []
    for s in 設:
        m = next((m for p in 關係式們 if (m := re.match(p, s))), None)
        if m:
            gd = m.groupdict()
            甲, 乙 = ((gd['甲類'].lower(), gd['甲號']), (gd['乙類'].lower(), gd['乙號']))
            屬 = 屬性表[gd['屬'].lower()][0]
            k = F(1) if gd.get('同') else _倍(gd['倍'], d['倍'], _數)
            if k is None or 甲 == 乙 or 乙 not in 段:
                return '【規則守門】兩個圖形的倍數關係讀不準'
            u = next((t for a, t in 段[乙] if a == 屬), None)
            if u is None:
                return f'【規則守門】{具名實體.名(*乙)} 沒說這個屬性，倍數沒有基準'
            段.setdefault(甲, []).append((屬, re.sub('\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?', str(_標), u, count=1)))
            關係.append((甲, 屬, 乙, k))
            continue
        點們 = 具名實體.找(s, 圖詞)
        誰們 = list(dict.fromkeys(((c, h) for _, _, c, h in 點們)))
        if len(誰們) == 1:
            s2 = s
            for a, b, c, _ in reversed(點們):
                s2 = s2[:a] + 'the ' + c + s2[b:]
        elif 誰們:
            return '不歸'
        else:
            s2 = s
            誰們, 因 = _指誰(s, 段, 圖詞)
            if 因:
                return 因
            if not 誰們:
                return '不歸'
        類們 = {c for c, _ in 誰們} | {c + 's' for c, _ in 誰們} | set(re.findall('[a-z]+', ' '.join(具名實體.表['共同'])) if not 點們 else ())
        片 = _綁句(s2, 屬性表, 剩詞, 類們)
        if 片 is None:
            if re.search('(?i)\\bsame\\b', s):
                return '【規則守門】只說兩個圖形一樣、沒說多少'
            return '不歸'
        for e in 誰們:
            舊 = {a for a, _ in 段.get(e, [])}
            if 舊 & {a for a, _ in 片}:
                return f'【規則守門】{具名實體.名(*e)} 的同一個屬性說了兩次'
            段.setdefault(e, []).extend(片)
    m = re.search('(?i)\\s*,?\\s+in ((?:square |cubic )?[a-z]+)\\s*[?.]?$', 問)
    單 = m[1] if m else None
    身 = (問[:m.start()] if m else 問).strip().rstrip('?.').strip()
    所 = 概念詞.值表('量·圖形所求', '所求')
    求式 = 排(所) + 's?'
    群 = f"(?:(?:both(?: of the)?|the two|the|all(?: the)?) (?P<群類>{排(圖詞)})s|{實('子')} and (?:(?:that|the {求式}) of )?{實('丑')})"
    題型 = m = None
    for 型, 式們 in d['問'].items():
        for p in 式們:
            m = re.match(_展(p, {'甲': 實('甲'), '乙': 實('乙'), '求': 求式, '群': 群}), 身)
            if m:
                題型 = 型
                break
        if m:
            break
    if not m:
        return '不歸'
    gd = m.groupdict()
    求詞 = gd['求'].lower()
    求詞 = 求詞 if 求詞 in 所 else 求詞[:-1]
    取 = lambda n: (gd[n + '類'].lower(), gd[n + '號'])
    if 題型 == '合':
        if gd.get('子類'):
            要 = [取('子'), 取('丑')]
        else:
            類 = gd.get('群類')
            要 = [e for e in 段 if not 類 or e[0] == 類.lower()]
        if len(set(要)) < 2 or len(set(要)) != len(要):
            return '【規則守門】問合計，但圖形不到兩個'
    elif 題型 == '差':
        要 = [取('甲'), 取('乙')]
        比 = gd['比'].lower()
        if 比 in d['小']:
            要.reverse()
        elif 比 not in d['大']:
            return '不歸'
        if 要[0] == 要[1]:
            return '【規則守門】自己跟自己比'
    else:
        要 = [取('甲')]
    for e in 要:
        if e not in 段:
            return f'【規則守門】問的 {具名實體.名(*e)} 題目沒說尺寸'
    全 = list(要)
    while True:
        加 = [乙 for 甲, _, 乙, _ in 關係 if 甲 in 全 and 乙 not in 全]
        if not 加:
            break
        全 += 加
    單們 = set()
    簿, 表 = (讀者.簿, 子表.取(讀者.簿))
    記們 = {}
    for e in 全:
        文 = f'A {e[0]} has ' + ', '.join((t for _, t in 段[e])) + f'. What is its {求詞}' + (f' in {單}' if 單 else '') + '?'
        記 = 圖形._圖形記(文)
        if 記 is None or 記.get('反') or 記.get('附'):
            return f'【規則守門】{具名實體.名(*e)} 的{求詞}算不出（缺屬性或對不上）'
        if not 單:
            for _, t in 段[e]:
                單們 |= {x[2] and str(圖形._長度mm(x[2])) for x in 圖形._綁(t, 屬性表)[0]}
        記['未知'] = [k for k, v in 記['值'].items() if any((甲 == e for 甲, *_ in 關係)) and v % _標 == 0 and v]
        if len(記['未知']) != sum((甲 == e for 甲, *_ in 關係)):
            return '【規則守門】倍數關係的屬性換算對不上'
        for k in 記['未知']:
            del 記['值'][k]
        if not 圖形._交_圖形(簿, 記, None):
            return '不歸'
        記們[e] = 記
        表.記('圖形', ('形', 具名實體.名(*e)), 記['求'], 簿.問, 0, 物號=簿.物號('長'))
    if not 單 and len(單們) != 1:
        return '【規則守門】兩個圖形的單位不同，問句沒說用哪個單位'
    長 = 簿.物號('長')
    for 甲, 屬, 乙, k in 關係:
        if 甲 in 記們:
            a, b = (記們[甲]['量'].get(屬), 記們[乙]['量'].get(屬))
            if not a or not b:
                return '【規則守門】倍數關係的屬性對不上'
            簿.事實.append(('比較', f'G{len(簿.事實)}', 0, a, b, 長, '倍', k))
    答們 = [表.末('圖形', ('形', 具名實體.名(*e)), 記們[e]['求'])['量號'] for e in 要]
    if len(答們) == 1:
        簿.問 = 答們[0]
        return None
    v = 簿.新量名('合' if 題型 == '合' else '差')
    簿.量名[v] = None
    if 題型 == '合':
        簿.事實.append(('加總', f'G{len(簿.事實)}', 0, v, 答們))
    else:
        簿.事實.append(('加總', f'G{len(簿.事實)}', 0, 答們[0], [答們[1], v]))
    簿.問 = v
    return None

def _倍(文, 倍表, _數):
    文 = 文.lower().strip()
    if 文 in 倍表:
        return F(倍表[文])
    m = re.fullmatch('(.+?) times', 文)
    v = _數.取值(m[1], {'英文數詞', '整數', '小數'}) if m else _數.取值(re.sub(' of$', '', 文), {'分數', '分數詞'})
    if v is None and m and re.fullmatch('\\d+(?:\\.\\d+)?', m[1]):
        v = F(m[1])
    return F(v) if v is not None and v > 0 else None

def _指誰(s, 段, 圖詞):
    共 = 具名實體.表['共同']
    排 = '|'.join((re.escape(w) for w in sorted(圖詞, key=len, reverse=True)))
    m = re.match('(?i)^(' + '|'.join(sorted(共, key=len, reverse=True)) + f") ({排})(s?)\\b(?!')", s)
    if m and (m[3] or m[1].lower() in ('each', 'every')):
        類 = m[2].lower()
        群 = [e for e in 段 if e[0] == 類]
        限 = 共[m[1].lower()]
        if len(群) < 2 or (限 and len(群) != 限):
            return ([], f'【規則守門】「{m[0]}」指哪幾個還沒說')
        return (群, None)
    if re.match(f'(?i)^(?:it|its|the (?:{排})|this (?:{排}))\\b', s) or re.search(f'(?i)\\b(?:of|the|its) (?:it|{排})\\b', s):
        m = re.search(f'(?i)\\bthe ({排})\\b', s)
        群 = [e for e in 段 if not m or e[0] == m[1].lower()]
        if len(群) == 1 and (m or len(段) == 1):
            return (群, None)
        return ([], '【規則守門】前面有好幾個圖形，這句沒說是哪一個' if 段 else '不歸')
    return ([], None)
