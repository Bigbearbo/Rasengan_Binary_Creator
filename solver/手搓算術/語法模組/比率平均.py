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
    if not 表 or not any((re.search('(?i)\\b(?:ratio|average|mean)\\b', s) for s in 句們)):
        return '不歸'
    句們 = _切(句們)
    身, 問 = (句們[:-1], 句們[-1].rstrip('?').strip())
    比們 = []
    總 = None
    給 = {}
    平均 = None
    數集合 = False
    和知 = None
    均人 = False
    總名 = None
    總詞 = '|'.join(map(re.escape, 表.get('總數詞') or []))
    均詞 = '|'.join(map(re.escape, 表.get('平均詞') or []))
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
        m = re.fullmatch(f'(?i)the (?:sum|total) of (?:the |these |those |all )?(?P<k>\\d+) (?P<adj>[a-z]+ )?(?P<n>[a-z]+) is (?P<v>{_數})', t)
        if m and 和知 is None and (int(m.group('k')) > 0):
            和知 = (int(m.group('k')), F(m.group('v')), _幹(m.group('n')))
            continue
        m = re.fullmatch(f'(?i)the (?:(?:sum|total) of (?:the|their) (?P<a>[a-z]+)|total (?P<a2>[a-z]+)) of (?:the |these |those |all |his |her |their )?(?P<k>\\d+) (?:[a-z]+ )?(?P<項>[a-z]+) (?:is|are) (?P<v>{_數})(?: [a-z]+){{0,2}}', t)
        if m and 和知 is None and (int(m.group('k')) > 0):
            和知 = (int(m.group('k')), F(m.group('v')), _幹(m.group('a') or m.group('a2')), m.group('項').lower())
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
        m = re.fullmatch(f'(?i)the (?:{均詞}) of (?:the |these |those )?(?P<k>\\d+) (?P<adj>[a-z]+ )?(?P<n>[a-z]+) is (?P<v>{_數})', t)
        if m and 均詞 and (平均 is None):
            平均 = (int(m.group('k')), F(m.group('v')), _幹(m.group('n')))
            continue
        m = re.fullmatch(f'(?i)(?:[A-Z][a-z]+|he|she|they|(?:a|an|the) [a-z]+) (?:scored|scores|got|gets|has|had|earned|earns) an? (?:{均詞})(?: [a-z]+)? of (?P<v>{_數})(?: [a-z]+)? (?:on|in|over|across|for) (?:his |her |their |the |all )?(?P<k>\\d+) (?P<adj>[a-z]+ )?(?P<n>[a-z]+)', t)
        if m and 均詞 and (平均 is None):
            平均 = (int(m.group('k')), F(m.group('v')), _幹(m.group('n')))
            均人 = True
            continue
        return '不歸'
    if 和知 is None and 總 is not None and 數集合 and (not (比們 or 平均 or 給)):
        和知 = (2, 總[1], 'number')
        總 = None
    if 和知 is not None and (比們 or 平均 or 總 or 給):
        return '不歸'
    if 和知 is not None:
        k, v, n = 和知[:3]
        from 分層 import 詞形
        項 = re.escape(和知[3]) + '|' + re.escape(詞形.詞組單數(和知[3])) if len(和知) > 3 else re.escape(n) + 's?|' + re.escape(n) + 'es|numbers'
        q = 問.lower()
        if not re.fullmatch(f'what is (?:the|their) (?:{均詞})(?:(?: [a-z]+)? {re.escape(n)}s?| number)?(?: of (?:the |these |those |all |a |an |each )?(?:(?:{k}|all) )?(?:[a-z]+ )?(?:{項}))?|find (?:the|their) (?:{均詞})(?: [a-z]+)?', q):
            if re.search(f'\\b(?:{均詞})\\b', q):
                return f'【規則守門】比率平均：sum of {k} {n} 的 {k} 是個數不是資料值，問平均的問句沒認得，不猜：{問[:60]}'
            return '【不支援】比率平均：知和題只收問平均'
        簿 = 讀者.簿
        物 = 簿.物號('數' if n in (表.get('數詞') or []) else n)
        簿.物註[物] = '可分'
        和 = 簿.新量名('s')
        簿.量名[和] = v
        均 = 簿.新量名('m')
        簿.量名[均] = None
        簿.事實.append(('比較', 'W平均', 0, 和, 均, 物, '倍', F(k)))
        簿.問 = 均
        return None
    if not (比們 or 平均) or (比們 and 平均) or len(比們) > 1:
        return '不歸'
    簿 = 讀者.簿
    是數 = 數集合 or bool(平均 and 平均[2] in (表.get('數詞') or []))
    物 = 簿.物號('數' if 是數 else 總名 or (比們[0][0][0] if 比們 else 平均[2]))
    if 是數:
        簿.物註[物] = '可分'
    行們 = []

    def 開(值, 前):
        名 = 簿.新量名(前)
        簿.量名[名] = 值
        return 名
    q = 問.lower()
    if 平均:
        k, v, n = 平均
        人問 = '|what (?:is|was) (?:his|her|their|the) total(?: score| points| marks)?(?: on (?:the |all |his |her |their )?(?:[a-z]+ )?[a-z]+)?|how many (?:total )?(?:points|marks) did (?:he|she|they|[a-z]+) (?:score|get|earn)(?: in total| altogether| in all)?' if 均人 else ''
        if not re.fullmatch(f'what is the (?:sum|total) of (?:the |these |those |all )?(?:(?:{k}|all|five|four|three|six|ten) )?(?:[a-z]+ )?(?:{re.escape(n)}s?|{re.escape(n)}es|numbers)|what is their (?:sum|total)' + 人問, q):
            return '【不支援】比率平均：平均題只收問總和'
        和, 均 = (開(None, 's'), 開(v, 'm'))
        行們.append(('比較', 'W平均', 0, 和, 均, 物, '倍', F(k)))
        答 = 和
    else:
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
