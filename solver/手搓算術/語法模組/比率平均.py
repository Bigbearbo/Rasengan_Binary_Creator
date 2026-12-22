# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
_數 = '\\d+(?:\\.\\d+)?'
_處 = '(?: (?:in|at|on) (?:a|an|the) [a-z]+(?: [a-z]+)?)?'

def _表():
    import 問句讀法
    return 問句讀法.載().get('比率平均') or {}

def _幹(w: str) -> str:
    import 每句出事實 as M
    return M._幹(w.strip().lower())

def _切(句們: list[str]) -> list[str]:
    out = []
    for s in 句們:
        if re.fullmatch('(?i)(?:in|at|on) (?:the|a|an) [a-z]+(?: [a-z]+)?\\s*[.,]?', s.strip()) and s is not 句們[-1]:
            continue
        s = re.sub('^(?:In|At|On) (?:the|a|an) [a-z]+(?: [a-z]+)?, (?=[a-z])', '', s)
        m = re.fullmatch('(?i)(.+?\\bratio (?:of )?\\d+\\s*:\\s*\\d+(?:\\s*:\\s*\\d+)*)\\s+(?:among|out of) (?:a total of )?(\\d+) ([a-z]+)\\s*[.!]?', s)
        if m:
            out += [m.group(1) + '.', f'There are {m.group(2)} {m.group(3)} in total.']
            continue
        out += [x.strip() for x in re.split(',?\\s+and\\s+(?=(?:their|the) (?:ratio|sum|total|average|mean)\\b)', s) if x.strip()]
    return out

def _份們(r: str) -> list[int]:
    return [int(x) for x in re.split('\\s*:\\s*', r)]

def 讀(讀者, 句們: list[str]):
    if not 句們 or not 句們[-1].endswith('?'):
        return '不歸'
    表 = _表()
    if not 表 or not any((re.search('(?i)\\b(?:ratio)\\b', s) for s in 句們)):
        return '不歸'
    句們 = _切(句們)
    身, 問 = (句們[:-1], 句們[-1].rstrip('?').strip())
    比們 = []
    總 = None
    給 = {}
    數集合 = False
    總名 = None
    總詞 = '|'.join(map(re.escape, 表.get('總數詞') or []))
    for s in 身:
        t = s.rstrip('.!').strip()
        m = re.fullmatch(f'(?i)the ratio of (?:the )?(?P<a>[a-z]+(?: [a-z]+)?) to (?:the )?(?P<b>[a-z]+(?: [a-z]+)?)(?: to (?:the )?(?P<c>[a-z]+(?: [a-z]+)?))?{_處} is (?P<r>\\d+(?:\\s*:\\s*\\d+)+)', t)
        m2 = re.fullmatch(f'(?i)(?:the )?(?P<a>[a-z]+(?: [a-z]+)?) and (?:the )?(?P<b>[a-z]+(?: [a-z]+)?){_處} are in (?:the|a) ratio (?:of )?(?P<r>\\d+\\s*:\\s*\\d+)', t)
        m3 = re.fullmatch('(?i)(?:their ratio|the ratio of (?:the|these|those) (?:(?:two|2) )?numbers) is (?P<r>\\d+\\s*:\\s*\\d+)|(?:the )?(?:two|2) numbers are in (?:the|a) ratio (?:of )?(?P<r2>\\d+\\s*:\\s*\\d+)', t)
        if m or m2:
            mm = m or m2
            成員 = [mm.group(k) for k in ('a', 'b', 'c') if mm.groupdict().get(k)]
            份 = _份們(mm.group('r'))
            if len(份) != len(成員) or 0 in 份 or len({_幹(x) for x in 成員}) != len(成員):
                return '不歸'
            比們.append(([_幹(x) for x in 成員], 份))
            continue
        if m3:
            份 = _份們(m3.group('r') or m3.group('r2'))
            if 0 in 份:
                return '不歸'
            數集合 = True
            比們.append((['first', 'second'], 份))
            continue
        m = re.fullmatch(f'(?i)the (?:sum|total) of (?:the |these |those )?(?:two|2) numbers is (?P<v>{_數})|their (?:sum|total) is (?P<v2>{_數})', t)
        if m and 總 is None:
            數集合 = True
            總 = (None, F(m.group('v') or m.group('v2')))
            continue
        m = re.fullmatch(f'(?i)(?:there are|(?:a|an|the) [a-z]+(?: [a-z]+)? has) (?P<v>\\d+) (?P<n>[a-z]+)(?: (?:{總詞}))?{_處}(?: (?:{總詞}))?', t)
        if m:
            名 = _幹(m.group('n'))
            if any((名 in 成 for 成, _ in 比們)):
                給[名] = F(m.group('v'))
            elif 總 is None:
                總名 = 名
                總 = (名, F(m.group('v')))
            else:
                return '不歸'
            continue
        return '不歸'
    if len(比們) != 1:
        return '不歸'
    簿 = 讀者.簿
    是數 = 數集合
    物 = 簿.物號('數' if 是數 else 總名 or 比們[0][0][0])
    if 是數:
        簿.物註[物] = '可分'
    行們 = []

    def 開(值, 前):
        名 = 簿.新量名(前)
        簿.量名[名] = 值
        return 名
    q = 問.lower()
    成員, 份 = 比們[0]
    量們 = {c: 開(給.get(c), 'a') for c in 成員}
    u = 開(None, 'u')
    for c, p in zip(成員, 份):
        行們.append(('比較', 'W比率', 0, 量們[c], u, 物, '倍', F(p)))
    t = None
    if 總:
        if 總[0] and 總[0] in 成員:
            return '不歸'
        t = 開(總[1], 't')
        行們.append(('加總', 'W比率', 0, t, list(量們.values())))
    elif not 給:
        return '【漏讀】比率平均：只有比率，沒有總數也沒有任一份'
    大小 = 表.get('大小詞') or {}
    詞 = '[a-z]+(?: [a-z]+)?'
    m差 = re.fullmatch(f'how many more (?P<x>{詞}?) than (?P<y>{詞}?) are there{_處}|how many more (?P<x2>{詞}?) (?:are there )?than (?P<y2>{詞}?)(?: are there)?{_處}', q)
    m = re.fullmatch(f'how many (?P<x>{詞}?) are (?:there{_處}|(?:in|at|on) (?:the|a|an) [a-z]+)|how many (?P<y>{詞})|(?:find|what is|determine) the number of (?P<z>{詞})', q)
    m大 = re.fullmatch('what is the (?P<w>[a-z]+) (?:number|one|of the (?:two )?numbers)|which is the (?P<w2>[a-z]+) number', q)
    m合 = re.fullmatch(f'how many [a-z]+ are there (?:in total|altogether|in all){_處}|how many [a-z]+ are there{_處} (?:in total|altogether|in all)|what is the total(?: number of [a-z]+)?', q)
    if m差:
        x, y = (_幹(m差.group('x') or m差.group('x2')), _幹(m差.group('y') or m差.group('y2')))
        if x not in 量們 or y not in 量們:
            return '不歸'
        答 = 開(None, 'd')
        行們.append(('加總', 'W比率', 0, 量們[x], [答, 量們[y]]))
    elif m大 and 數集合:
        w = (m大.group('w') or m大.group('w2')).lower()
        if w not in 大小 or len(set(份)) != len(份):
            return '不歸'
        挑 = (min if 大小[w] == '小' else max)(range(len(份)), key=lambda i: 份[i])
        答 = 量們[成員[挑]]
    elif m合 and t is None:
        t = 開(None, 't')
        行們.append(('加總', 'W比率', 0, t, list(量們.values())))
        答 = t
    elif m:
        x = _幹(m.group('x') or m.group('y') or m.group('z'))
        if x in 量們:
            答 = 量們[x]
        else:
            return '不歸'
    else:
        return '【不支援】比率平均：問句沒認得：' + 問[:60]
    if 答 in [量們[c] for c in 給]:
        return '不歸'
    簿.事實.extend(行們)
    簿.問 = 答
    return None
