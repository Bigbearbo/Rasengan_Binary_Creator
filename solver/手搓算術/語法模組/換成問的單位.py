# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 文法部件
import 單位換算
from 事實種類 import 分不清, 攤, 拿, 是性質
_物數 = {'量': (4, 5), '移轉': (5, 6), '率': (5, 6)}

def _單位(字: str):
    return next((u for w in (字, 單位換算.數後單位(字), 字.lower(), 單位換算.數後單位(字.upper())) if (u := 單位換算.單位(w))), None)

def 倍(從: str, 到: str):
    a, b = (_單位(從), _單位(到))
    return F(a.factor) / F(b.factor) if a and b and (a.dim == b.dim) else None

def 是硬幣(w: str) -> bool:
    from 概念.每個帶幾 import _硬幣
    import 詞形
    return _硬幣(詞形.幹(w.lower()) or w.lower())
_不是東西 = '(?:of|and|or|in|on|at|to|by|from|per|for|with|than|is|was|are|were|more|less|each|every|away|ago|long|wide|tall|high|deep|old|apart|left|later|a|an|the|portion|part)\\b'

def 寫全(文: str) -> str:

    def 全(m):
        u = _單位(m[2])
        if not u or not u.english[1].isascii():
            return m[0]
        單數 = m[1].endswith('-') or re.search('(?i)(?:^|[^\\d./])1 ?$|\\b(?:per|a|an|each|every|one) $', 文[:m.start(2)])
        return f"{m[1]}{('' if m[1].endswith(('-', ' ')) else ' ')}{u.english[0 if 單數 else 1]}"

    def 連(m):
        u = _單位(m[2])
        import 數詞
        前 = re.search('([A-Za-z]+|\\d+) $', 文[:m.start()])
        前 = 前 and (前[1].isdigit() or 前[1].lower() in ('a', 'an', 'the', 'each', 'every', 'one', 'his', 'her', 'their', 'this', 'that') or 前[1].lower() in 數詞.一到(20))
        return f'{m[1]}-{u.english[0]}' if 前 and u and u.english[0].isascii() and ('貨幣' not in u.dim) and (u.dim != '個數') and ({'容器', '東西', '食物'} & {*文法部件.型別(m[3])}) and (m[2] not in u.english[1:] or m[2] == u.english[0]) and (m[1] != '1') else m[0]
    文 = 單位換算.速率全名(文)
    文 = re.sub('\\bRs\\.? ?(\\d[\\d,]*(?:\\.\\d+)?)', lambda m: f"{m[1]} rupee{('' if m[1] == '1' else 's')}", 文)
    文 = re.sub('(\\d[ -]?)(in|ft|yds?|hrs?|mins?|secs?)\\.(?= [a-z])', 全, 文)
    文 = re.sub('((?:\\d[ -]?|\\b(?:[Hh]ow many|[Ee]ach|[Ee]very|[Pp]er|[Oo]ne|[Aa]) )(?:mL|ml|L|kg|g|mg|cm|mm|km|m|oz|lb|lbs))\\.(?= [a-z])', '\\1', 文)
    標 = {m[1].lower() for m in re.finditer('\\bdegrees? (Celsius|Fahrenheit)\\b', 文)}
    if len(標) == 1:
        文 = re.sub('\\b(degrees?) (?:Celsius|Fahrenheit)\\b', '\\1', 文)
    if (尾 := re.search('(?i)\\bwhat (?:is|was|will)\\b[^.?!]*?(,? in ([a-z]+))\\?$', 文)) and (尾[2] == 'degrees' or _單位(尾[2])) and re.search(f'\\d {尾[2]}\\b', 文[:尾.start()]) and (not any(((u := _單位(w)) and 尾[2] != 'degrees' and (u.dim == _單位(尾[2]).dim) and (u.canon != _單位(尾[2]).canon) for w in re.findall('\\d ([a-z]+)', 文)))):
        文 = 文[:尾.start(1)] + '?'
    文 = re.sub('(?<![\\w.-])(\\d+(?:\\.\\d+)?) (degrees?) below zero\\b', '-\\1 \\2', 文)
    文 = re.sub('(\\d ?)(km|m)/(h|hr|s)\\b', lambda m: f"{m[1].rstrip()} {_單位(m[2]).english[1]} per {_單位({'h': 'hr', 's': 'sec'}.get(m[3], m[3])).english[0]}", 文)
    文 = re.sub(f'(?<![\\d./])(\\d+(?:\\.\\d+)?) ([A-Za-z]+)(?= (?!{_不是東西})([a-z]+))', 連, 文)
    文 = re.sub('(\\d[ -]?)(mL|ml|L|kg|g|mg|cm|mm|km|m|oz|lb|lbs)\\b(?!\\.\\d)', 全, 文)
    文 = re.sub('\\b((?:\\d[\\d.,/]*|[Hh]ow many) ([a-z]+) of) the ([a-z]+)\\b(?! (?:in|on|from|that)\\b)', lambda m: f'{m[1]} {m[3]}' if 單和質(f'{m[2]} of {m[3]}')[1] else m[0], 文)
    文 = re.sub('(?i); (how)(?= (?:many|much|long|far|old)\\b[^.;?]*\\?)', '. How', 文)
    return 併兩段(re.sub('(?i)(\\b(?:how many|per|a|an|each|every|one|of|in|more|fewer|less) )(ml|kg|mg|cm|mm|km|oz|lbs|lb)\\b', 全, 文))

def 一元換分(題: str) -> str:
    import 題文正規
    元 = '(?i)\\b(?:a|an|one|1)[ -]dollar(?: bill| coin)?\\b'
    問 = 題文正規.切句(題)[-1].lower()
    if not re.search('(?i)\\b\\d+ cents?\\b', 題) or '$' in 題 or 'dollar' in 問 or re.search(f'{元},? (?:and )?\\d+ cents?\\b', 題) or re.search('(?i)\\bdollars?\\b', re.sub(元, '', 題)):
        return 題
    return re.sub(元, f"{倍('dollar', 'cent')} cents", 題)

def 併兩段(文: str) -> str:
    if not 單位換算._複合.search(文):
        return 文
    import 題文正規
    句們 = 題文正規.切句(文)
    問 = 句們[-1] if 句們 else ''

    def 合(m):
        a, b = (_單位(m['u1']), _單位(m['u2']))
        if not a or not b or a.dim != b.dim or ('貨幣' in a.dim) or (a.dim == '個數') or (not b.english[0].isascii()):
            return m[0]
        大, 小 = (F(m[k].replace(',', '')) for k in ('n1', 'n2'))
        句頭 = max((文.rfind(x, 0, m.start()) for x in ('. ', '? ', '! ')), default=-1) + 1
        句 = 文[句頭:next((i for i in (文.find('. ', m.end()), 文.find('? ', m.end())) if i > 0), len(文))]
        if 小 * F(b.factor) >= F(a.factor) or re.search('(?i)\\b(?:respectively|both|two)\\b', 句) or {m['u1'].lower(), m['u2'].lower()} <= {w.lower() for w in re.findall('[A-Za-z]+', 問)}:
            return m[0]
        共 = 大 * F(a.factor) / F(b.factor) + 小
        if 共.denominator != 1 and 共 * 100 % 1:
            return m[0]
        return f'{(共 if 共.denominator == 1 else float(共))} {b.english[0 if 共 == 1 else 1]}'
    return 單位換算._複合.sub(合, 文)
_幾 = '(?P<n{0}>\\d[\\d,]*(?:\\.\\d+)?|an?|one)'
_換算說法 = [re.compile(f'(?i)(?:\\(|(?:use|using|remember|note|recall|hint|assume)(?: that| the fact that|:|,)? )?{x}[.)]*') for x in (f'{_幾.format(1)} (?P<u1>[a-z]+(?: [a-z]+)?) ?(?:=|equals?|is|are|is equal to|are equal to|is the same as|has|contains) ?{_幾.format(2)} (?P<u2>[a-z]+(?: [a-z]+)?)', f'there (?:are|is) {_幾.format(1)} (?P<u1>[a-z]+(?: [a-z]+)?) (?:in|to) (?P<n2>an?|one|1|each|every) (?P<u2>[a-z]+(?: [a-z]+)?)')]

def _大小倍(從: str, 到: str):
    import 尺寸句
    a, b = (尺寸句._單位(w.split()[-1].lower(), w.split()[0].lower() if ' ' in w else '') for w in (從, 到))
    return a[1] ** a[3] / b[1] ** b[3] if a and b and (a[3] == b[3]) else None

def 說的是換算(句: str) -> bool:
    m = next((m for r in _換算說法 if (m := r.fullmatch(句.strip()))), None)
    if not m:
        return False
    a, b = (F(1) if not n[0].isdigit() else F(n.replace(',', '')) for n in (m['n1'], m['n2']))
    幾 = 倍(m['u1'], m['u2']) or _大小倍(m['u1'], m['u2'])
    return 幾 is not None and a * 幾 == b

def 拿掉換算(題: str) -> str:
    import 題文正規
    題二 = re.sub('(?<=[.?!]) \\(([^()?]+)\\)\\.?(?= |$)', lambda m: '' if 說的是換算(m[1]) else m[0], 題.strip())
    句們 = 題文正規.切句(題二, '縮寫合併')
    留 = [s for s in 句們 if not 說的是換算(s)]
    return ' '.join(留) if len(留) > 1 and (len(留) < len(句們) or 題二 != 題.strip()) else 題

def 單和質(名: str) -> tuple:
    單, _, 質 = 名.lower().partition(' of ')
    u = _單位(單)
    return (u.english[0], 質) if u and u.dim != '個數' and ('貨幣' not in u.dim) and (質 or '容器' not in 文法部件.型別(單)) else ('', '')

def 說的就是那些(事們, 提過, 帳格) -> dict:
    量過 = {}
    for h, x in 提過.items():
        if (質 := 單和質(x.字)[1]):
            量過.setdefault(質, set()).add(h)
    數過 = {o for f in 事們 if f[0] != '取分' and re.fullmatch('[\\d./]+|x', str(f[-1] if not isinstance(f[-1], list) else f[-2])) for _, o in 帳格(f)} | {f[3] for f in 事們 if f[0].startswith('做')}
    return {h: next(iter(量過[x.字.lower()])) for h, x in 提過.items() if len(量過.get(x.字.lower(), ())) == 1 and h not in 數過}

def _問那種東西(事們, 物們, 要, 提過) -> dict:
    有 = {h for f in 事們 for h in 物們(f)}
    們 = {(h, w) for w in 物們(要) - 有 for h in 有 if 單和質(提過[h].字)[1] == 提過[w].字.lower()}
    if len(們) != 1 or any((f[0].startswith('做') for f in 事們)):
        return {}
    (這, 問), = 們
    return {h: 問 for h in 有 if h == 這 or 單和質(提過[h].字) == (單和質(提過[這].字)[0], '')}

def 整批的價(行們, 事們, 提過, 源們, 那些, 哪一句) -> list:
    from 基本.查 import 用處的字
    換 = {}
    for f in 事們:
        if f[0] != '率' or f[4] not in 那些 or 提過.get(f[5]) is None or (提過[f[5]].類 != '錢') or (f[1] not in 源們) or (源們[f[1]][4] != '每一個'):
            continue
        底 = 提過[f[4]].字.lower()
        if not re.search(f"(?i)\\b(?:{'|'.join(map(re.escape, 用處的字('指前面那個')))}) {re.escape(底)}\\b", 哪一句(f)):
            raise 分不清(f'{底} 的價錢是一{單和質(提過[那些[f[4]]].字)[0]}的還是全部的，沒說')
        換[f'(率 {f[1]} '], 換[f'(源 {f[1]} '] = ('率', '源')

    def 改(x):
        種 = next((v for k, v in 換.items() if x.startswith(k)), '')
        if 種 == '率':
            格 = x[1:-1].split(' ')
            return '(' + ' '.join([*格[:3], 格[6], *格[4:6], 格[3], *格[7:]]) + ')'
        return x.replace(' 每一個 ', ' 合起來 ', 1).replace('(文 每@', '(文 總@') if 種 else x
    return [改(x) for x in 行們]

def 照問的(事們, 要, 提過) -> list:

    def 物們(f):
        return {h for x in map(str, 攤(f[3:])) for h in [x.split('@')[0].split('.')[-1]] if h in 提過}
    問 = next((h for h in 物們(要) if 單和質(提過[h].字)[0]), None)
    if not 問:
        問 = _問那種東西(事們, 物們, 要, 提過)
        return [[問.get(x, x) if isinstance(x, str) else x for x in f] for f in 事們] if 問 else 事們
    問單, 問質 = 單和質(提過[問].字)
    同類 = {h: (n, 質) for h in {h for f in 事們 if not 拿(f[0]).不進帳 for h in 物們(f)} - {問} for 單, 質 in [單和質(提過[h].字)] if 單 and (n := 倍(單, 問單))}
    幾種 = len({問質, *(質 for _, 質 in 同類.values())} - {''})
    同 = {h: x for h, x in 同類.items() if x[1] == 問質 or 幾種 == 1}

    def 裝這個(底):
        底 = 提過[底].字.lower() if 底 in 提過 else ''
        種 = {x.字.lower().partition(' of ')[2] for x in 提過.values() if x.字.lower().startswith(底 + ' of ')} if 底 else set()
        return 種 == {問質} or (not 種 and bool(問質) and 底.startswith(問質 + ' '))
    if not 同 or any((f[0] == '率' and 同.get(h, (0, 問質))[1] != 問質 and (not 裝這個(f[4] if f[4] in 提過 or len(f) < 8 or 是性質(f[7]) else f[7])) for f in 事們 for h in 物們(f))):
        return 事們
    出 = []
    for f in 事們:
        中 = 物們(f) & {*同}
        if not 中 or 拿(f[0]).不進帳:
            出.append(f)
            continue
        if f[0] == '取分' and 中 == {f[5]}:
            出.append([*f[:5], 問, *f[6:]])
            continue
        物, 數 = _物數.get(f[0], (None, None))
        try:
            if 中 != {f[物]} or any((h in str(攤([*f[3:物], *f[數 + 1:]])) for h in 中)):
                return 事們
            出.append([*f[:物], 問, *f[物 + 1:數], str(F(str(f[數])) * 同[f[物]][0]), *f[數 + 1:]])
        except (TypeError, ValueError):
            return 事們
    return 出

def 先換好(事們, 要, 看) -> list:
    出 = 照問的(事們, 要, 看.提過)
    f = 出[-1]
    物 = _物數[f[0]][0]
    乙單, 乙質 = 單和質(看.叫(f[物]))
    for 人, 問 in 看.帳格(要):
        甲單, 甲質 = 單和質(看.叫(問)) if 問 in 看.提過 else ('', '')
        if 人 not in f[3:物] or 問 == f[物] or (not 甲單) or (not 乙單):
            continue
        if 甲單 != 乙單 and (甲質 == 乙質 or not 甲質 or (not 乙質)) and (_單位(甲單).dim[:2] == _單位(乙單).dim[:2]) and (not 倍(乙單, 甲單)):
            raise 分不清(f'{看.叫(問)} 和 {看.叫(f[物])} 單位不同，還不會換')
        if bool(甲質) != bool(乙質) and 倍(乙單, 甲單):
            raise 分不清(f'{看.叫(f[物])} 是哪一種，沒說')
    return 出

def 換(事們, 要, 看):
    if (出 := 照問的(事們, 要, 看.提過)) is not 事們:
        新 = {f[1]: f for f in 出}
        看.出 = [新.get(f[1], f) for f in 看.出]
    return 出
