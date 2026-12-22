# -*- coding: utf-8 -*-
import re
from fractions import Fraction

def _表():
    import 題文正規
    return 題文正規.載().get('活動時長') or {}

def _式(詞們):
    return '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True))) or '(?!)'

def _原(動: str) -> str:
    import 共用前處理
    字 = 動.lower().split()
    return ' '.join([共用前處理.原形(字[0])] + 字[1:])

def _分(段: str, 表: dict):
    import 單位換算
    段 = 段.strip().lower()
    片 = {k.lower(): v for k, v in (表.get('時長片語') or {}).items()}
    if 段 in 片:
        return Fraction(片[段])
    m = re.fullmatch('(\\d+(?:\\.\\d+)?) ([a-z]+)', 段)
    if not m or m[2] not in (表.get('時長單位') or []):
        return None
    倍 = 單位換算.倍(m[2], 'minute')
    return None if 倍 is None else Fraction(m[1]) * 倍

def 讀(讀者, q: str) -> str | None:
    import 題文正規
    表 = _表()
    if not 表:
        return '不歸'
    句們 = 題文正規.切句(re.sub('\\s+', ' ', (q or '').strip()))
    if len(句們) < 2:
        return '不歸'
    單式 = _式(表.get('時長單位') or [])
    時 = f"(?:\\d+(?:\\.\\d+)? (?:{單式})|{_式(表.get('時長片語') or {})})"
    再 = _式(表.get('再段詞') or [])
    名 = '(?P<名>[A-Z][a-z]+|he|she)'
    動 = '(?P<動>[a-z]+(?: [a-z]+)?)'
    段二 = f'(?:(?:{再}) (?P<d2>{時})|(?P<n2>\\d+(?:\\.\\d+)?) (?:{再}) (?P<u2>{單式})|(?P<d3>{時}) (?:{再}))'
    頭 = '(?:(?:Then|Next|After that|Later),? )?'
    式們 = [re.compile(f'{頭}{名} {動} for (?P<d1>{時})(?: and then (?:for )?{段二})?'), re.compile(f'{頭}{名} {動} for {段二}'), re.compile(f'After (?P<ing>[a-z]+ing(?: [a-z]+)?) for (?P<d0>{時}), {名} {動} for (?:{段二}|(?P<d1>{時}))')]
    帳 = {}
    分句們 = []
    for s in 句們[:-1]:
        分句們 += re.split(',? and (?=[A-Z][a-z]+ [a-z])', s.strip().rstrip('.'))
    for s in 分句們:
        m = next((x.fullmatch(s) for x in 式們 if x.fullmatch(s)), None)
        if not m:
            return '不歸'
        g = m.groupdict()
        if g['名'].lower() in ('he', 'she'):
            from 句子成分 import _中性名
            import 事件框架
            性 = 'm' if g['名'].lower() == 'he' else 'f'
            候 = list(dict.fromkeys((k[0] for k in 帳)))
            候 = [n for n in 候 if (None if n.lower() in _中性名 else 事件框架._性別(n)) in (性, None)]
            if len(候) != 1:
                return '不歸'
            g['名'] = 候[0]
        elif not 題文正規_人名(g['名'], q):
            return '不歸'
        鍵 = (g['名'], _原(g['動']))
        if 鍵[1].split()[0] in ('be', 'have', 'do', 'spend', 'take', 'get', 'need', 'want', 'plan'):
            return '不歸'
        段們 = []
        if g.get('ing'):
            if _原(g['ing']) != 鍵[1]:
                return '不歸'
            段們.append(g['d0'])
        if g.get('d1'):
            段們.append(g['d1'])
        if g.get('d2') or g.get('d3'):
            段們.append(g.get('d2') or g.get('d3'))
        if g.get('n2'):
            段們.append(f"{g['n2']} {g['u2']}")
        for 段 in 段們:
            v = _分(段, 表)
            if v is None:
                return '不歸'
            帳.setdefault(鍵, []).append(v)
    if not 帳:
        return '不歸'
    問 = 句們[-1].strip().rstrip('?.').strip()
    總 = _式(表.get('總詞') or [])
    q式們 = [f'(?:How many|(?:Find|Determine|Calculate) how many) (?P<單>{單式}) (?:did (?P<名>[A-Z][a-z]+) (?P<動>[a-z]+(?: [a-z]+)?)|(?P<名b>[A-Z][a-z]+) (?P<動b>[a-z]+(?: [a-z]+)?))', f'(?:What is|What was|Find|Calculate|Determine) the total (?:number of (?P<單>{單式})|(?P<單b>{單式})|time,? in (?P<單c>{單式}),?)(?: that)? {名} (?P<動>[a-z]+(?: [a-z]+)?)']
    問 = re.sub(f',? (?:{總})$', '', 問)
    qm = None
    for x in q式們:
        qm = re.fullmatch(x, 問)
        if qm:
            break
    if not qm:
        return '不歸'
    g = qm.groupdict()
    單 = (g.get('單') or g.get('單b') or g.get('單c') or '').lower()
    問動 = g.get('動') or g.get('動b')
    if not 單 or not 問動:
        return '不歸'
    鍵 = (g.get('名') or g.get('名b'), _原(問動))
    if 鍵 not in 帳:
        return '不歸'
    import 單位換算
    倍 = 單位換算.倍('minute', 單)
    if 倍 is None:
        return '不歸'
    簿 = 讀者.簿
    簿.物註[簿.物號(單.rstrip('s'))] = '可分'
    所求 = 簿.新量名('總')
    簿.量名[所求] = None
    段名們 = []
    for v in 帳[鍵]:
        n = 簿.新量名('段')
        簿.量名[n] = v * 倍
        段名們.append(n)
    簿.事實.append(('加總', 'W活動時長', 0, 所求, 段名們))
    簿.問 = 所求
    return None

def 題文正規_人名(n: str, q: str) -> bool:
    from 句子成分 import 是人名
    return bool(是人名(n, q))
