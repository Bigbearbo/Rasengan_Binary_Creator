# -*- coding: utf-8 -*-
from __future__ import annotations
import functools
import itertools
import json
import re
from fractions import Fraction as F
from pathlib import Path
import 數詞
import 題文正規
from 基本 import 查
from 事實_做量 import _是一趟

@functools.lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _或(鍵: str) -> str:
    return '(?:' + '|'.join(sorted(_字()[鍵], key=len, reverse=True)) + ')'

def _根(w: str) -> str:
    import 份與整體
    return 份與整體.根(w)

def _同種(小: str, 大: str) -> bool:
    from 大類小類 import _是一種
    a, b = (_根(小), _根(大))
    return a == b or (len(b) > 3 and a.endswith(b)) or _是一種(小, 大)

def _身(q: str, 問: str) -> list:
    import 數詞
    字數 = 數詞.整數詞(百=False, 打=False)
    if 問 not in q:
        問 = (題文正規.切句(q.strip()) or [''])[-1]
    身 = re.sub('[A-Za-z]+', lambda m: str(字數[m[0].lower()]) if m[0].lower() in 字數 and m[0].lower() != 'one' else m[0], q[:q.rfind(問)])
    return [s for s in 題文正規.切句(身.strip()) if s.strip()]
_數樣 = '(?<![\\w.,/-])\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?(?![\\w%]|[.,/]\\d)'

def _值(s: str) -> F:
    return F(s.replace(',', ''))

def _數們(s: str) -> set:
    return {_值(x) for x in re.findall(_數樣, s)}

def _問物(問: str) -> str:
    m = re.search('(?i)\\bhow (?:many|much) (?:(?:more|fewer|less|other|total) )?(?:of (?:the |his |her |their )?)?((?:[a-z-]+ ){0,3}?[a-z-]+)(?= (?:are|is|was|were|do|does|did|has|have|had|will|would|can|could|should|in|on|at|remain|remained|left|get|got|stay|still)\\b|\\?)', 問)
    import 詞形
    字 = m[1].lower().split() if m else []
    if len(字) > 1 and 詞形.查動詞(字[-1]) and (詞形.幹(字[-1]) in (字[-1], None)) and (詞形.幹(字[-2]) not in (字[-2], None)):
        字 = 字[:-1]
    return ' '.join(字)

def 連到(表: str) -> tuple:
    return _走一遍(表)[:2]

def 用幾次(表: str) -> dict:
    return _走一遍(表)[2]

def _走一遍(表: str) -> tuple:
    from collections import Counter
    行們 = [l.split('#')[0].strip() for l in 表.splitlines()]
    物們 = {m[1] for l in 行們 if (m := re.match('名 (\\S+) =', l))}
    量們 = {m[1]: m[2].strip() for l in 行們 if (m := re.match('量 (\\S+) = (.+)$', l))}
    裸數 = lambda s: {F(x) for x in re.findall('(?<![\\w.·@])\\d+(?:/[1-9]\\d*|\\.\\d+)?(?![\\w./·])', s)}

    def 格(文, 物=''):
        出 = set()
        for x in re.findall("[^\\W\\d][\\w·]*(?:\\.[^\\W\\d][\\w·']*)?(?=@|[^\\w·]|$)", 文):
            if '.' in x or x in 量們:
                出.add(x)
            elif 物 and x not in ('倍', '差', '外') and (x not in 物們 - {物}) or (物 and x in 物們 and (x != 物)):
                出.add(f'{x}.{物}')
        return 出
    邊 = []
    for l in 行們:
        if (m := re.match('t\\d+ (\\S+?)\\((.*)\\)$', l)):
            參 = [x.strip() for x in m[2].split(',')]
            物 = 參[2] if m[1] == '比較' and len(參) == 4 else next((x for x in 參[1:] if x in 物們 or re.fullmatch('o\\d+|物\\d*', x)), '')
            if m[1] in ('量', '移轉', '移動'):
                邊.append((格(參[0], 物) | 格(' '.join(參[2:])), 裸數(' '.join(參[2:]))))
            else:
                邊.append((格(' '.join((x for x in 參 if x != 物)), 物), 裸數(' '.join(參))))
    for v, s in 量們.items():
        邊.append(({v} | 格(s) & set(量們), 裸數(s)))
    問 = next((l[2:] for l in reversed(行們) if l.startswith('問 ')), '')
    到, 用 = (格(問), 裸數((問句 := re.sub('@ ?t?\\d+', '', 問))))
    次 = Counter((F(x) for x in re.findall('(?<![\\w.·@/])\\d+(?:/[1-9]\\d*|\\.\\d+)?(?![\\w./·])', 問句)))
    if (單 := 問.split('@')[0].strip()) and (not 到):
        到 = {x for e, _ in 邊 for x in e if x.startswith(單 + '.')} or {單}
    餘 = 邊
    while True:
        中 = [e for e in 餘 if e[0] & 到]
        if not 中:
            break
        餘 = [e for e in 餘 if not e[0] & 到]
        for a, b in 中:
            到 |= a
            用 |= b
            次.update(b)
    return (用, set().union(*(b for _, b in 餘)) - 用 if 餘 else set(), 次)

@functools.lru_cache(4096)
def _是時候(名: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('time_period.n.01', 'time_unit.n.01', 'clock_time.n.01', 'beginning.n.02') for s in wn.synsets(名, 'n')[:2] for p in s.hypernym_paths() for h in p))

def _時候們(句: str) -> set:
    from 讀者寫行 import 字表
    天 = {d for 排 in 字表()['先後的日子'] for d in 排}
    出 = {frozenset([w]) for w in re.findall('[a-z]+', 句.lower()) if w in 天}
    for m in re.finditer('(?i)\\b(?=(?:in|on|at|during) (?:the |that |his |her )?((?:(?!of\\b|to\\b)[a-z]+ )?(?!of\\b|to\\b|home\\b)[a-z]+)((?: of| to) (?:the |his |her )?[a-z]+| home)?)', 句):
        頭 = m[1].lower().split()
        if len(頭) == 2 and 頭[-1] in ('and', 'or', 'but') and _是時候(頭[0]):
            頭 = 頭[:1]
        if 頭[-1] in _字()['路上'] and m[2] or (not 頭[-1].endswith('s') and _是時候(頭[-1])):
            出.add(frozenset(頭) | frozenset((w for w in (m[2] or '').lower().split() if w not in ('of', 'to', 'the', 'his', 'her'))))
    return {x for x in 出 if not any((x < y for y in 出))}

def _問那時是多少(問: str) -> bool:
    return bool(re.search('(?i)\\bhow (?:much|many [a-z]+) (?:did|does|do) .+ (?:cost|weigh)\\b', 問) or ((m := re.search("(?i)\\bwhat (?:was|is) the ([a-z' ]+?)(?: (?:in|on|at|by|after|before|during) .*)?\\?", 問)) and (not re.search('(?i)\\b(?:total|sum|number|amount|[a-z]+(?:sold|made|ed))\\b', m[1]))))

def _時候不同(身, 問, 表, r) -> str:
    if r.get('看了時候') or re.search(f"(?i)\\b{_或('不只那個時候')}\\b", 問) or (not (問時 := _時候們(問))):
        return ''
    import 看表
    if re.search('(?i)\\b(?:this|today)\\b', 問) and __import__('描述入口').問現在(問, re.findall('(?i)\\b(?:this [a-z]+|today)\\b', 問)):
        return ''
    截 = re.search('(?m)^問 [^\\n]*@ ?t(\\d+)', 表)
    if 截 and any((int(x) > int(截[1]) for x in re.findall('(?m)^t(\\d+) ', 表))):
        return ''
    import 寫了沒讀進去
    if 寫了沒讀進去._從現在推回去(身) == str(r.get('答')):
        return ''
    同 = [i for i, x in enumerate(身) if any((a <= b or b <= a for a in 問時 for b in _時候們(x)))]
    if any((F(n) in _數們(身[i]) for i in 同 for n in re.findall('^\\d+(?:/\\d+)?$', str(r.get('答'))))) or any((re.search(f"(?i)\\b{_或('跟別的比')}\\b", 身[i]) for i in 同)):
        return ''
    from 概念 import 兩天
    if any((len(兩天.日子們(身[i])) == 2 and len((共 := _數們(身[i]))) == 1 and (str(r.get('答')) == str(next(iter(共)) - n)) for i in 同 for k, y in enumerate(身) if k not in 同 for n in _數們(y))):
        return ''
    有 = re.search('(?i)\\b(?:have|has|had|there|(?:are|were|is|was) (?:in|on|at))\\b', 問) or _問那時是多少(問)
    if 有 and 同:
        前 = [F(n) for x in 身[:同[-1] + 1] for n in _數們(x)]
        if 1 < len(前) <= 8 and re.fullmatch('-?\\d+(?:/\\d+)?', str(r.get('答'))) and any((F(str(r['答'])) == sum((k * n for k, n in zip(加減, 前))) for 加減 in itertools.product((1, -1), repeat=len(前)))):
            return ''
    用 = 連到(表)[0]
    for i, x in enumerate(身):
        if i in 同 or not _數們(x) & 用:
            continue
        時 = _時候們(x)
        晚 = any((看表._比較早(甲, 乙) for a in 問時 for b in 時 for 甲 in a for 乙 in b))
        if not 同 and 時 and (not 有) and (not any((re.search(f"(?i)\\b{_或('跟別的比')}\\b", y) for y in 身))) and (len((全 := [n for y in 身 for n in _數們(y)])) >= 2) and (str(sum(全)) == str(r.get('答'))):
            return f"問的是 {' '.join(sorted(min(問時, key=sorted)))} 的，把別的時候的也加進去"
        if not 有 and (not any((_數們(身[k]) for k in 同))):
            continue
        if 晚 or (同 and (i > 同[0] and (時 or 有) if 有 else 時)):
            return f"問的是 {' '.join(sorted(min(問時, key=sorted)))} 的時候，「{x[:50]}」是別的時候"
    return ''

def _地方不同(身, 問, 表, r) -> str:
    if re.search('(?i)\\b(?:left|remain|remains|remaining)\\b|\\d', 問):
        return ''
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    外面 = re.search('(?i)\\b(?:out of|outside(?: of)?|not in|not on) (?:the|his|her|their|its) (?:[a-z]+ )?([a-z]+)\\?$', 問)
    if 帳 and 外面 and (not re.search('(?m)^問 \\S*·(?:非|別的)@', 表)) and (裡 := re.search(f'(?m)^t0 量\\({re.escape(帳[1])}, [^,]+, ([^,)\\s]+)\\)', 表)):
        量 = re.search(f'(?m)^量 {re.escape(裡[1])} = (\\d+)', 表)
        數 = 量[1] if 量 else 裡[1]
        if any((re.search(f'(?i)\\b{外面[1]}\\b', s) and (not re.search(f'(?i)\\boutside (?:of )?(?:[a-z]+ ){{0,2}}{外面[1]}\\b', s)) and re.search(f'(?<!\\d){數}(?!\\d)', s) for s in 身)):
            return f"問的是 {外面[0].rstrip('?')}，算的是裡面的"
    if (m := re.search('(?i)\\b(?:in|inside|on|at) the other ([a-z]+)\\b', 問)):
        另 = [s for s in 身 if re.search(f'(?i)\\b(?:another|other|second) {m[1]}\\b', s)]
        if 另 and (not any((re.search('\\d', s) or any((d['怎麼跟'] == '倍' or d['乘'] for d in __import__('螺旋語').取欄(__import__('接基本行').基本行(s), '數'))) for s in 另))):
            return f'另一個 {m[1]} 有多少，題目沒說'
    return ''

def _空加裡面(r, 說的, 問的) -> bool:
    from 概念.重 import _表
    return ('說的是空的時候多重' in str(r.get('表')) or bool(re.search('(?m)^問 [\\d./]+ \\+ [\\d./]+ \\* [\\d./]+', str(r.get('表'))))) and 問的.lower() in _表()['裝滿的'] and ({w.lower() for w in 說的} <= {*_表()['空的']})

def _兩個裡剩下那個(說的: str, 問的: str, 後: str, 身: list) -> bool:
    import 詞形
    from 常識.兩半 import 兩個裡另一個, 另一種
    幾個 = {詞形.單(w.lower()) or w.lower(): int(數詞.整數詞().get(n.lower(), n)) for s in 身 for n, w in re.findall(f'(?i)\\b(\\d+|{數詞.串(數詞.整數詞())}) ([a-z]+)\\b', s)}
    兩個 = {w for w, n in 幾個.items() if n == 2}
    if 後.lower() in 幾個 and 問的.lower() in {*數詞.第幾, 'last'}:
        return 數詞.第幾.get(問的.lower(), 1) <= 幾個[後.lower()]
    return 後.lower() in 兩個 and 問的.lower() in 兩個裡另一個(說的) or any((另一種(說的.lower(), 群) == 問的.lower() for 群 in 兩個))

def _誰不同(身, 問, 表, r) -> str:
    m = re.match('(?i)^how many ([a-z-]+) ([a-z]+) (?:does|do|did) ([A-Z][a-z]+) (?:have|has|own)\\b', 問)
    有 = [s for s in 身 if m and re.search(f'(?i)\\b{re.escape(m[1])}\\b', s)]
    if 有 and all(((主 := re.search("\\bof ([A-Z][a-z]+)'s?\\b", s)) and 主[1] != m[3] and (not re.search(f'\\b{m[3]}\\b', s)) for s in 有)):
        return f'{m[1]} {m[2]} 說的是別人的，{m[3]} 有幾個沒說'
    問人 = re.search('\\b(?:does|do|did|has|will) (he|she|[A-Z][a-z]+) (?:have|has|own|get|now)\\b', 問)
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    名 = 帳 and re.search(f'(?m)^名 {re.escape(帳[1])} = ([^;\\n]+?) ;', 表)
    那格 = re.search('(?m)^問 (?:[^.\\s@]+)\\.([^\\s@]+)@', 表)
    if 問人 and 那格 and re.search(f'(?mi)^名 {re.escape(那格[1])} = {re.escape(問人[1])} ', 表):
        return ''
    if 問人 and 名 and ((甲 := 問人[1].lower()) != (乙 := 名[1].strip().lower())) and (甲 in ('he', 'she') and 乙 in ('he', 'she') or (甲 not in ('he', 'she') and re.search(f"\\b{re.escape(乙.capitalize())}\\b(?!'s)", ' '.join(身)) and (' ' not in 乙))):
        if not (re.search('(?i)\\bget\\?$', 問) and any((re.search(f'\\b{問人[1]}\\b', s) and re.search(f"(?<![\\d.]){re.escape(str(r.get('答')))}(?![\\d.])", s) for s in 身))):
            return f'問的是 {問人[1]}，算的是 {名[1].strip()} 的'
    from 概念.行成事實 import 說哪時候
    m = re.search('(?i)\\b(?:does|did|can|will|would) (?:an?|the|each|every|one|1) ([a-z]+) ([a-z]+)\\b', 問)
    if m and m[1].lower() not in {**數詞.第幾, **數詞.個} and (not 說哪時候([m[1]])) and ('其餘' not in 查.字的用處(m[1])) and (not any((_同種(w, m[1]) or _同種(m[1], w) for s in 身 for w in re.findall('[a-z]+', s.lower())))):
        for s in 身:
            x = re.match('(?i)^(?:an?|the|each|every|one|1) ([a-z]+) ([a-z]+)\\b.*\\d', s)
            if x and _根(x[2]) == _根(m[2]) and (_根(x[1]) != _根(m[1])) and (not (re.search(f'(?i)\\b{re.escape(x[2])} off\\b', s) and _是一趟(m[1]))) and (not _空加裡面(r, [x[1]], m[1])) and (not _兩個裡剩下那個(x[1], m[1], m[2], 身)):
                return f'題目說的是 {x[1]}，沒說 {m[1]}'
    return ''

def _全部減那一半(身, 答) -> bool:
    from fractions import Fraction
    數 = lambda 要: [Fraction(w) for s in 身 if ('half' in s.lower().split(' ') or 'half' in re.findall('[a-z]+', s.lower())) == 要 for w in re.findall('(?<![\\d.,])\\d+(?:\\.\\d+)?(?![\\d,])', s)]
    try:
        return any((全 - 半 == Fraction(str(答)) for 全 in 數(False) for 半 in 數(True)))
    except ValueError:
        return False

def _哪種不同(身, 問, 表, r) -> str:
    import 份與整體
    from 大類小類 import _是一種
    根 = 份與整體.根
    文 = ' '.join(身)
    字 = [w.lower() for w in re.findall("[A-Za-z][A-Za-z'-]*|\\d[\\d.,]*|[^\\sA-Za-z\\d]", 文)]
    有 = {根(w) for w in 字}
    問字 = re.findall("[A-Za-z][A-Za-z'-]*|[^\\sA-Za-z]", 問)
    序列 = re.search('(?i)\\b(?:each|every|next|following|previous|than|then|consecutive|and so on|pattern continues|continues)\\b', 文)
    for a, n in zip(問字, 問字[1:]):
        if not a.islower() or not n.islower() or 根(a) in 有 or (a in ('last',)):
            continue
        if re.search(f'\\d (?:of (?:the )?)?{a} {n}\\b', 問):
            continue
        前 = [字[i - 1] if i else '' for i, w in enumerate(字) if 根(w) == 根(n)]
        修 = [p for p in 前 if p.isalpha() and p not in ('the', 'this', 'that')]
        if 修 and len([p for p in 前 if p in ('the', 'this', 'that')]) + len(修) == len(前) and all((份與整體.互斥(a, p) for p in 修)):
            if _空加裡面(r, 修, a):
                continue
            if (a, n) == ('third', 'side') and {'triangle', 'perimeter'} <= 有:
                continue
            if n == 'half' and _全部減那一半(身, r.get('答')):
                continue
            if 序列 and any(({a, p} <= set(g) for p in 修 for g in 份與整體._詞['互斥_點名'].values())):
                continue
            from 概念.行成事實_相似 import 集 as 相似字
            if a in 相似字['大的'] | 相似字['小的'] and {*字} & (相似字['形狀一樣'] | 相似字['放大'] | 相似字['縮小']):
                continue
            from 概念 import 一列數第幾個
            if 一列數第幾個.說得出那格(' '.join([*身, 問])) == str(r.get('答')):
                continue
            return f'問 {a} {n}，題目說的是 {修[0]} 的'
        if 前 and (not 修) and any((a in 份與整體._詞['互斥組'][g] for g in ('色', '大小'))) and (n not in 份與整體._詞['名停']) and (not any((份與整體.互斥(a, w) for w in 有))):
            return f'{a} {n} 題目沒說過'
    for 名, 號 in re.findall('\\b([A-Z][a-z]+) ([A-Z]|\\d+)\\b', 問):
        別個 = {*re.findall(f'\\b{名} ([A-Z]|\\d+)\\b', ' '.join(身))}
        if 別個 and 號 not in 別個 and (not re.search(f'\\b{名}s\\b', ' '.join(身))):
            return f'問的是 {名} {號}，題目說的是 {名} {min(別個)}'
    m = re.search('(?i)\\b(?:area|volume|perimeter|circumference) of (?:the|a|an) (?:[a-z]+ )?([a-z]+)\\?$', 問)
    主 = [x[1].lower() for s in 身 if (x := re.match('(?:A|An|The) (?:[a-z]+ )*?([a-z]+) (?:is|has|measures|was)\\b[^.]*\\d', s))]
    import 尺寸句
    圖字 = 尺寸句._詞
    if m and 主 and (根(m[1].lower()) not in 有) and (m[1].lower() in {*圖字['體'], *圖字['面'], *圖字['塊']} - set(圖字['泛稱'])) and (not any((_是一種(x, m[1]) or _是一種(m[1], x) for x in 主))):
        return f'the {m[1]} 有多大，題目沒說'
    名們 = ' '.join(re.findall('(?m)^名 \\S+ = ([^;\\n]+)', 表)).lower()
    物 = _問物(問).split()
    if 名們 and len(物) >= 2 and (not re.search('(?i)\\b(?:than|each|every)\\b', 問)):
        修, 頭 = (物[-2], 根(物[-1]))
        if (x := re.match('non-?([a-z]+)$', 物[0])) and re.search(f'\\b\\d+ (?:of (?:them|these|those|which) )?(?:[a-z]+ )?{x[1][:4]}', 文) and (not re.search('non|not|other|rest|別的|餘', 表)):
            return f'問的是不要 {x[1]} 的，算的沒有分開'
        from 基本.並排的 import _能當樣子
        from 基本.查 import 用處的字
        種們 = {}
        for x in re.finditer('(?i)(?<![\\w.])(\\d+)((?: [a-z]+){2,5})', 文):
            們 = x[2].lower().split()
            尾 = next((i for i, w in enumerate(們) if i and 根(w) == 頭), 0)
            樣們 = 們[:尾] if 尾 and all((_能當樣子(w) for w in 們[:尾])) else 們[尾 - 1:尾] if 0 < 尾 < 3 else []
            for w in 樣們:
                種們.setdefault(w, set()).add(_值(x[1]))
        別 = {k: v for k, v in 種們.items() if k not in 問.lower().split() and k not in 份與整體._詞['名停'] + ['of', 'the', 'more', 'other', 'new', 'total', 'additional', 'extra', *用處的字('不是在分哪一種')]}
        名表 = dict(re.findall('(?m)^名 (\\S+) = ([^;\\n]+?) ;', 表.lower()))
        加的 = [名表.get(x.rsplit('.', 1)[-1].strip(), '').split() for l in re.findall('加總\\([^,]+, ([^)]+)\\)', 表.lower()) for x in l.split(',')]
        混 = any((n and 根(n[-1]) == 頭 and (修 not in n) for n in 加的))
        if 修 in 種們 and 別 and (修 not in 名們 or 混) and (not re.search(f"(?i)\\b(?:{_或('跟別的比')}|ratio)\\b", 文)):
            用, 要 = (連到(表)[0], set.intersection(*(種們[w] for w in 物[:-1] if w in 種們)))
            for k, v in 別.items():
                if v <= 用 and (not v & 要) and (str(r.get('答')) not in {str(x) for x in 要}):
                    return f'問的是 {修} {物[-1]}，把 {k} 的也算進去'
    return ''

def 問的跟算的不是同一個(q, 問, 表, r) -> str:
    身 = _身(q, 問)
    if not 身:
        return ''
    for 看 in (_地方不同, _哪種不同, _誰不同, _時候不同):
        if (因 := 看(身, 問, 表, r)):
            return f"{因}（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 問一部分卻答整群(q, 問, 表, r) -> str:
    import 份與整體
    import 時態
    import 題文正規
    if (新 := 時態.到時候(q)) != q:
        q, 問 = (新, 題文正規.切句(新)[-1])
    if re.search(f"(?i)\\b{_或('問整群')}\\b", 問) or not re.fullmatch('\\d+(?:/\\d+)?', (答 := str(r.get('答')))):
        return ''
    身, 物 = (_身(q, 問), _問物(問).split())
    if not 物:
        return ''
    根 = _根
    整 = [i for i, s in enumerate(身) if F(答) in _數們(s)]
    if len(整) != 1 or (F(答) not in _單位的數(身[整[0]], 物[-1]) and (not re.search(f'(?<![\\w.]){答} of (?:them|these|those|the)\\b', 身[整[0]]))):
        return ''
    份 = [s for s in 身[整[0]:] if re.search(f'(?i)(?:{_數樣}|\\bhalf) (?:of (?:the|them|these|those|his|her|their|which|whom)\\b|[a-z]+ (?:are|were|is|was)\\b)', s) and (_數們(s) - {F(答)} or 'half' in s.lower())]
    份 = [s for s in 份 if s != 身[整[0]] or re.search(f'(?i)\\bof (?:which|whom|them)\\b', s)]
    if not 份:
        return ''
    整字 = {根(w) for w in re.findall('[A-Za-z-]+', 身[整[0]])}
    尾 = re.search('(?i)\\b(on|off|in|out|up|down|(?:his|her|their) own)\\s*\\?\\s*$', 問)
    動 = re.search('(?i)\\b(?:does|do|did) (?:[A-Z][a-z]+|he|she|they|it|the [a-z]+) ([a-z]+)', 問)
    多 = [w.lower() for w in re.findall('[A-Za-z-]+', 問) if w.islower() and 根(w) not in 整字 and (w not in 份與整體._詞['名停']) and (w not in _字()['問句的虛字']) and (not (動 and w == 動[1]))] + ([尾[1]] if 尾 else [])
    多 = [w for w in 多 if not _同種(物[-1], w) and (not _同種(w, 物[-1]))]
    if 多 and re.search(f'(?i)\\b{re.escape(多[0])}\\b', 份[0]) and _數們(份[0]) & {F(答)}:
        return ''
    問行 = next((l for l in reversed(表.splitlines()) if l.startswith('問 ')), '')
    問的 = re.findall('[\\w·]+(?=@)', 問行)
    if ' + ' in 問行:
        return ''
    if 問的 and all(('·' in x for x in 問的)):
        return ''
    if 多 and (連到(表)[1] or not re.search('(?m)^t[1-9]', 表)):
        return f'問的是「{多[0]}」的，答的是全部，「{份[0][:50]}」沒用到（原答 {答}）：{問[:80]}'
    return ''

def _單位的數(句: str, 物: str) -> set:
    出 = set()
    for m in re.finditer(f'(\\$ ?)?({_數樣})((?: [a-z-]+){{0,3}})', 句):
        詞 = [w for w in m[3].split() if w not in ('more', 'of', 'the', 'his', 'her', 'those', 'these')]
        名 = 'dollar' if m[1] else next((w for w in 詞 if _同種(w, 物)), '')
        if 名 and (m[1] is None or _同種('dollar', 物) or 物 == 'money'):
            if m[1] or (詞.index(名) <= 1 and (not re.search('\\b(?:per|a|an|each|every|is|are|was|were|in|on|at|and|to|from|for|with)\\b', ' '.join(詞[:詞.index(名)])))):
                出.add(_值(m[2]))
    return 出

def 所問的率沒接上(q, 問, 表, r) -> str:
    物 = 'money' if re.search('(?i)\\bhow much (?:money|does|did|do|will|is|are)\\b', 問) else (_問物(問).split(' of ')[0].split() or [''])[-1]
    if not 物:
        return ''
    用, 漏 = 連到(表)
    單 = set().union(*(_單位的數(s, 物) for s in _身(q, 問)), set())
    if 物 == 'money':
        單 = {_值(x) for s in _身(q, 問) for x in re.findall('\\$ ?(\\d[\\d,]*(?:\\.\\d+)?)(?![\\d.])', s)} | set().union(*(_單位的數(s, 'dollar') for s in _身(q, 問)), set())
    if 單 and 單 <= 漏 and (not 用 & {F(x) for x in re.findall('^\\d+(?:/\\d+)?$', str(r.get('答')))}) and (F(str(r.get('答')) if re.fullmatch('-?\\d+(?:/\\d+)?', str(r.get('答'))) else 0) not in 單) and re.search('(?m)^t\\d+ 率\\(', 表):
        return f"題目裡說到 {物} 的數（{'、'.join(map(str, sorted(單)))}）沒有接到答案（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 分不清是誰做的(q, 問, 表, r) -> str:
    問人 = re.search('\\b(?:does|do|did|has|have|will|can) ((?!How)[A-Z][a-z]+)\\b', 問)
    if not 問人:
        return ''
    from 每句出事實 import _人性別
    前 = None
    for s in _身(q, 問):
        if 前 and (m := re.match('(He|She) [a-z]+ ', s)) and _數們(s) and (問人[1] in 前):
            性 = {x: _人性別(x) for x in 前}
            if len({v for v in 性.values()}) == 1 and None not in 性.values():
                return f"「{s[:50]}」的 {m[1]} 是 {前[0]} 還是 {前[1]} 沒說（原答 {r.get('答')}）：{問[:80]}"
        並 = re.match('([A-Z][a-z]+) and ([A-Z][a-z]+) (?!is\\b)[a-z]+', s)
        if 並:
            前 = (並[1], 並[2])
        elif re.match('(?!He |She |They |Each |Both )[A-Z][a-z]+ ', s):
            前 = None
    return ''

def 放進來卻扣掉(q, 問, 表, r) -> str:
    處 = re.search('(?i)\\b(?:in|on|at|inside) (?:the |his |her |their )?((?:[a-z]+ )??[a-z]+?)(?: now)?\\?', 問)
    物 = (_問物(問).split() or [''])[-1]
    if not (處 and 物 and re.fullmatch('\\d+', str(r.get('答')))):
        return ''
    身, 答 = (_身(q, 問), F(r['答']))
    for i, s in enumerate(身[1:], 1):
        m = re.search(f"(?i)\\b{_或('放進')} ({_數樣})\\b.*\\b(?:in|on|into|onto|to|inside) (?:the |his |her |their )?{re.escape(處[1])}\\b", s)
        if m and _值(m[1]) in _單位的數(s, 物) and any((答 + _值(m[1]) == n for x in 身[:i] for n in _單位的數(x, 物))):
            return f'「{s[:60]}」是放進 {處[1]}，卻扣掉（原答 {答}）：{問[:80]}'
    return ''

def 裝著的當成沒有(q, 問, 表, r) -> str:
    處 = re.search('(?i)\\b(?:in|on|inside) (?:the |his |her |their )([a-z]+)\\s*(?:now)?\\?', 問)
    誰 = re.search('(?m)^問 ([^.\\s@]+)\\.(\\S+?)\\s*(?:@|$)', 表)
    物 = (_問物(問).split() or [''])[-1]
    if 誰 and 物 and (not 處) and (not re.search(f"(?i)\\b{_或('問原來')}\\b", 問)):
        漏 = 連到(表)[1]
        for s in _身(q, 問):
            m = re.search(f'(?i)\\b(?:gave|gives|bought|buys|got|gets|received|receives) (?:[a-z]+ )?(?:a|an|another) (?:[a-z]+ )?[a-z]+ (?:with|of|containing) ({_數樣}) (?:[a-z]+ )?([a-z]+)', s)
            if m and _同種(m[2], 物) and (_值(m[1]) in 漏):
                return f"「{m[0]}」裡的 {m[1]} 個沒有算給拿到的人（原答 {r.get('答')}）：{問[:80]}"
    if not (處 and 誰 and 物 and re.search(f'(?m)^t0 量\\({re.escape(誰[1])}, {re.escape(誰[2])}, 0\\)', 表)):
        return ''
    for s in _身(q, 問):
        m = re.search(f'(?i)\\b(?:a|an|the|his|her|their) (?:[a-z]+ )?{處[1]}\\b(?: (?:in|on|at) the [a-z]+)? (?:with|containing|that has|holding) (\\d+) (?:[a-z]+ )?([a-z]+)', s)
        if m and _同種(m[2], 物):
            return f"{處[1]} 裡本來有 {m[1]} 個，卻從 0 開始算（原答 {r.get('答')}）：{問[:80]}"
    return ''

def _都是別的那個(所問: str, 句: str, 身: str) -> bool:
    修, _, 名 = 所問.lower().rpartition(' ')
    if not 修 or not re.search(f'(?i)\\b{re.escape(所問)}\\b', 身):
        return False
    們 = re.findall(f'\\b(?:the|an?|his|her|their) (?:([a-z]+) )?{re.escape(名)}\\b', 句.lower())
    return bool(們) and all((x and x != 修 for x in 們))

def _同一處(甲: str, 乙: str) -> bool:
    甲, 乙 = (甲.lower().split(), 乙.lower().split())
    return 甲[-1] == 乙[-1] and (len(甲) == 1 or len(乙) == 1 or 甲 == 乙)

def 動到所問卻沒接上(q, 問, 表, r) -> str:
    物 = (_問物(問).split() or [''])[-1].replace('people', 'person')
    剩 = re.search('(?i)\\b(?:left|remain\\w*|still)\\b', 問)
    if not 物 or not (剩 or re.search('(?i)\\b(?:now|(?:are|is) (?:there )?(?:in|on|at)|altogether)\\b', 問)) or re.search(f"(?i)\\b{_或('問原來')}\\b", 問):
        return ''
    問人 = re.search('\\b(?:does|do|did|has|have|will|can) ((?!How)[A-Z][a-z]+)\\b', 問)
    處 = re.search('(?i)\\b(?:in|on|at|inside) (?:the |his |her |their )?((?:[a-z]+ )??[a-z]+?)(?: now)?\\?', 問)
    身 = _身(q, 問)
    用, 漏 = 連到(表)
    誰帳 = re.search('(?m)^問 ([^.\\s@]+)\\.', 表)
    if 誰帳 and len(_問物(問).split()) == 1 and re.search('(?i)\\b(?:altogether|in total|in all)\\b', 問):
        for n in 漏 & set().union(*(_單位的數(s, 物) for s in 身), set()):
            if re.search(f'(?m)^t\\d+ 移轉\\(外 -> {re.escape(誰帳[1])}, [^,\\n]+, {n}\\)', 表):
                return f"{n} 個也是 {物}，沒有算進去（原答 {r.get('答')}）：{問[:80]}"
    if re.search('(?i)\\bhow many [a-z]+ (?:does|do) [A-Za-z]+ (?:[a-z]+ )?have (?:now|left)\\b', 問):
        for s in 身[1:]:
            m = re.search(f'(?i)\\b(?!(?:he|she|they)\\b)[a-z]+ (?:returned|gave back) ({_數樣})', s)
            if m and (問人 is None or not m[0].startswith(問人[1])) and (_值(m[1]) in _單位的數(s, 物)) and (_值(m[1]) not in 用 | 漏):
                return f"「{m[0]}」沒有加回來（原答 {r.get('答')}）：{問[:80]}"
    if not re.fullmatch('\\d+', str(r.get('答'))) or not any((F(r['答']) in _數們(s) | {sum(_數們(s))} for s in 身)):
        return ''
    import 每句出事實
    for s in 身[1:] if len(身) > 1 else 身:
        數 = {n for n in _單位的數(s, 物) if n not in 用}
        if not 數 or re.search(f"(?i)\\b{_或('沒發生')}\\b", s):
            continue
        if re.search('(?i)\\b(?:each|every)\\b', s) and any((n * k in 用 for n in 數 for k in _數們(' '.join(身)) if k > 1)):
            continue
        if 處 and _都是別的那個(處[1], s, ' '.join(身)):
            continue
        別處 = re.search('(?i)\\b(?:leaves?|left|off|from|out of|in|at|on) the ((?:[a-z]+ )?[a-z]+)', s)
        if 處 and 別處 and (not _同一處(別處[1], 處[1])) and (len(re.findall(f'(?i)\\b{別處[1]}\\b', ' '.join(身))) > 1):
            continue
        走 = re.search(f"(?i)(?:{_數樣}) (?:[a-z]+ )?{_或('離開')}\\b|\\b{_或('離開的樣子')}\\b", s)
        在 = 處 and (拿 := re.search(f'(?i)\\b(?:from|out of|off) (?:the |his |her |their )?((?:[a-z]+ )?{re.escape(處[1].split()[-1])})\\b', s)) and _同一處(拿[1], 處[1])
        動 = '失' in (每句出事實._句向(s) or '') if 剩 and (not 問人) else False
        if 在 or (走 and (物 == 'person' or 剩) and (not 問人)) or (動 and 處 and (len(re.findall(f'(?i)\\b(?:in|on|at) (?:the|a|an) [a-z]+', ' '.join(身))) == 1)):
            return f"「{s[:60]}」的 {min(數)} 沒有算進去（原答 {r.get('答')}）：{問[:80]}"
    if re.search('(?i)\\bhow many (?:more )?[a-z ]+ (?:are |is )?left to [a-z]+\\b', 問) and len(身) >= 1:
        for s in 身:
            if (數 := _單位的數(s, 物)) and (not 數 & (用 | 漏)):
                return f"「{s[:60]}」的 {min(數)} 沒有算進去（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 沒發生卻算了(q, 問, 表, r) -> str:
    用 = 連到(表)[0]
    for s in _身(q, 問):
        m = re.search(f'(?i)\\b(?:almost|nearly) ([a-z]+) ({_數樣})', s)
        import 詞形
        if m and 詞形.動詞原形(m[1].lower()) and (_值(m[2]) in 用) and (len(re.findall(f'(?<![\\w.]){re.escape(m[2])}(?![\\w.])', q)) == 1):
            return f"「{m[0]}」沒有真的做，卻算進去（原答 {r.get('答')}）：{s[:80]}"
        m = re.search(f"(?i)\\b{_或('忘了')} to ([a-z]+) ({_數樣})", s)
        import 每句出事實
        if m and 詞形.動詞原形(m[1].lower()) in re.findall('[a-z]+', 問) and (_值(m[2]) not in 用 or str(r.get('答')) == m[2]) and (not re.search(f"(?i)\\b(?:{_或('忘了')}|not|forget)\\b", 問)):
            return f"「{m[0]}」沒有扣掉（原答 {r.get('答')}）：{s[:80]}"
        if m and 每句出事實._方向().get(詞形.動詞原形(m[1].lower())) == '得' and (str(r.get('答')) == str(_值(m[2]))) and (not re.search(f"(?i)\\b(?:{_或('忘了')}|not|forget)\\b", 問)):
            return f"「{m[0]}」沒有拿到，卻當成有（原答 {r.get('答')}）：{s[:80]}"
        m = re.search(f"(?i)\\b{_或('空出來')}(?: up)? ({_數樣})", s)
        if m and (量 := re.search(f'(?m)^量 (\\S+) = {re.escape(m[1])}\\s*$', 表)) and re.search(f'(?m)^t\\d+ 加總\\((?:佔全|散)\\d+, [^)]*(?<!\\w){re.escape(量[1])}(?!\\w)', 表):
            return f"「{m[0]}」是空出來的，卻當成有人坐（原答 {r.get('答')}）：{s[:80]}"
    return ''

def 不是東西的字當成東西(q, 問, 表, r) -> str:
    from 詞網帳 import wn
    for 號, 字 in re.findall('(?m)^名 (\\S+) = ([a-z]+) ;', 表):
        if re.search(f'(?m)^t\\d+ (?:量|移轉)\\([^\\n]*, {re.escape(號)}, (?!0\\))', 表) and 字 not in _字()['早就做完'] and (not wn.synsets(字, 'n')) and wn.synsets(字, 'r'):
            return f"把「{字}」當成一種東西（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 問多幾個卻只抄一個(q, 問, 表, r) -> str:
    if re.match('(?i)^how many more [a-z]+ (?:are|were) (?:there )?(?:in|on|at) (?:the )?[a-z ]+\\?$', 問.strip()) and re.search(f"(?<![\\d.]){re.escape(str(r.get('答')))}(?![\\d.])", q[:len(q) - len(問)]):
        return f"問多幾個，答的卻是其中一個地方有幾個（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 例外的套到每一個(q, 問, 表, r) -> str:
    m = re.search('(?i)\\b(\\d+) [a-z]+ (?:on|in|for|per) (?:each|every)\\b[^.]*\\bexcept\\b[^.]*?\\b(\\d+) (extra|more|additional|fewer|less)\\b', q)
    if m and re.fullmatch('\\d+', (答 := str(r.get('答')))):
        每 = int(m[1]) + int(m[2]) * (-1 if m[3].lower() in ('fewer', 'less') else 1)
        if any((n * 每 == int(答) for n in _數們(q[:m.start()]))):
            return f'「{m[0][-50:]}」只有那一個，卻每個都算（原答 {答}）：{問[:80]}'
    文, 答 = (' '.join(_身(q, 問)), str(r.get('答')))
    每 = re.search(f'(?i)\\beach ([a-z]+) (?:has|have|had|holds?|contains?|gets?|got|receives?|needs?|costs?) (?:exactly )?({_數樣})', 文)
    一 = 每 and re.search(f"(?i)\\b(?:one|1)(?: of the)? ({re.escape(每[1])})s? (?:(?:has|holds?|contains?|gets?|got|had) (?:only |just )?({_數樣})|(?:is|was) {_或('不在場')})\\b", 文[每.end():])
    if 一 and re.fullmatch('\\d+', 答) and (not re.search('(?i)\\b(?:left|remain\\w*|more|than)\\b', 問)):
        群 = [_值(x[1]) for x in re.finditer(f'({_數樣}) ([a-z]+)(?: ([a-z]+))?', 文[:每.start()]) if _根(每[1].lower()) in (_根(x[2].lower()), _根((x[3] or '').lower()))]
        if 群 and F(答) not in (群[-1], (群[-1] - 1) * _值(每[2]) + (_值(一[2]) if 一[2] else 0)):
            return f'「{一[0]}」是裡面的一個，沒有分開算（原答 {答}）：{問[:80]}'
    return ''

def 沒說多少的進出(q, 問, 表, r) -> str:
    if not re.search('(?i)\\b(?:now|left|remain\\w*|still)\\b', 問) or re.search('\\d', 問) or (not re.fullmatch('\\d+', str(r.get('答')))):
        return ''
    import 每句出事實
    物 = (_問物(問).split() or [''])[-1]
    身 = _身(q, 問)
    末 = max((i for i, s in enumerate(身) if re.search('\\d', s)), default=-1)
    for s in 身[末 + 1:]:
        m = re.search(f"(?i)(?<!as )\\b{_或('不知多少')}(?: of (?:them|these|those|it|(?:the|his|her|their) ([a-z]+))| (?:more )?([a-z]+))", s)
        名 = m and (m[1] or m[2])
        if m and (not 名 or (物 and _同種(名, 物))) and (每句出事實._句向(s) or re.search(f"(?i)\\b{_或('離開')}\\b|\\b{_或('進來')}\\b", s)) and (not re.search(f"(?i)\\b{_或('沒發生')}\\b", s)):
            if __import__('概念.多少沒說', fromlist=['在自己人中間']).在自己人中間(身, 問, s):
                continue
            return f"「{s[:60]}」沒說幾個（原答 {r.get('答')}）：{問[:80]}"
    return ''
_份字 = {'half': F(1, 2), 'a third': F(1, 3), 'one third': F(1, 3), 'a quarter': F(1, 4), 'one quarter': F(1, 4)}

def 剩下的一份拿全部來分(q, 問, 表, r) -> str:
    身 = _身(q, 問)
    用 = _全部數(表)
    for i, s in enumerate(身[1:], 1):
        for m in re.finditer(f"(?i)({_數樣}|\\b(?:half|(?:a|one) (?:third|quarter))\\b) of (?:the |his |her |their )?(?:{_或('剩的')})\\b", s):
            份 = _份字.get(m[1].lower()) or _值(m[1])
            前 = [n for x in 身[:i] for n in _數們(x)]
            if not 份 < 1 or not 前 or (not any((n < 1 for n in 前)) and len(前) < 2):
                continue
            全 = 前[0] if 前[0] >= 1 else max(前)
            if _是別人的數(身[:i], s, 全):
                continue
            if 份 * 全 in 用 and 全 - 份 * 全 not in 前 and (not any((份 * 全 == n for x in 身 for n in _數們(x)))) or (re.search(f'(?m)^t\\d+ 比較\\(\\S+, (\\S+), [^,\\n]+, 倍 {份}\\)', 表) and _底是全部(表, 份, 全)):
                return f"「{m[0]}」拿全部 {全} 來分（原答 {r.get('答')}）：{s[:80]}"
    return ''

def _是別人的數(前面: list, 這句: str, 全) -> bool:
    import 句子成分

    def 誰(x):
        m = re.match('(?:(?:Then|Later|Next|Afterwards?|After that|Finally|Now),? )?([A-Z][a-z]+)\\b', x)
        return m[1] if m and 句子成分.是人名(m[1], x) else None
    他 = 誰(這句)
    有名 = [(誰(x), 全 in _數們(x)) for x in 前面]
    return bool(他) and any((n == 他 for n, _ in 有名)) and any((有 and n and (n != 他) for n, 有 in 有名)) and (not any((有 and n == 他 for n, 有 in 有名)))

def _全部數(表: str) -> set:
    return {F(x) for x in re.findall('(?<![\\w.·@])\\d+(?:/[1-9]\\d*)?(?![\\w./·])', '\n'.join((l for l in 表.splitlines() if re.match('t\\d+ |量 ', l))))}

def _底是全部(表: str, 份, 全) -> bool:
    m = re.search(f'(?m)^t\\d+ 比較\\(\\S+, (\\w+)(?:\\.[^\\s,@]+)?(@t\\d+)?, [^,\\n]+, 倍 {份}\\)', 表)
    return bool(m and m[2] in (None, '@t0') and re.search(f'(?m)^t0 量\\({m[1]}, [^,\\n]+, {全}\\)', 表))

def 每一份當成全部(q, 問, 表, r) -> str:
    身, 答 = (_身(q, 問), str(r.get('答')))
    if not re.fullmatch('\\d+(?:/\\d+)?', 答):
        return ''
    文, 答 = (' '.join(身), F(答))
    m = re.search('(?i)\\b(?:do(?= .* )|(?:can|will|would|did)(?= [^?]*s\\b)) (?:(?:(?:the|these|those|all) )+(\\d+ )?|(\\d+) )([a-z]+)\\b', 問)
    if m and (m[1] or m[2] or '2').strip() != '1' and re.search(f"(?i)\\b(?:one|1|each|every{('|an?' if m[1] or m[2] else '')}) [a-z]+ [a-z]+ {答}\\b", 文) and (not re.search('(?i)\\b(?:each|every|one|1|an?|per)\\b', 問)):
        return f'{答} 是一個的，問的是那些 {m[3]} 一共：{問[:80]}'
    if re.search('(?i)\\b(?:total|altogether|in all|combined)\\b', 問) and (m := re.search(f'(?i)\\b(\\d+) [a-z]+\\b[^.]*(?:\\baverage of {答}\\b|(?<![\\d.]){答}(?: [a-z]+)? each on average\\b)', 文)) and (int(m[1]) > 1) and (not re.search('(?i)\\baverage\\b', 問)):
        return f'平均 {答} 是一個人的，問的是一共：{問[:80]}'
    if (m := re.search('(?i)\\baverage\\b.* in ([a-z]+)\\?', 問)) and (n := re.search('(?i)^(\\d+) ([a-z]+) [a-z]+ \\d+ [a-z]+ and \\d+ [a-z]+$', 文.strip('. '))) and re.search(f'(?m)^量 \\w+ = {n[1]} ; 第 \\d+ 個數', 表):
        return f"{n[1]} 是幾{('根' if n[2] == 'sticks' else '個')}，不是 {m[1]}，卻拿去平均（原答 {答}）：{問[:80]}"
    if re.search('(?i)\\b(?:in|per) (?:an|one|1|each|a single) hour\\b|\\bper hour\\b', 問) and (m := re.search(f'(?i)\\b{答} [a-z]+ in (\\d+) hours?\\b', 文)) and (int(m[1]) != 1 or re.search('(?i)\\bhours? and \\d+ minutes?\\b', 文)):
        return f'{答} 是 {m[1]} 小時多的，問的是一小時：{問[:80]}'
    均 = re.findall('(?i)\\baverag\\w* (?:[a-z]+ ){0,4}?(?:is |was |of )?(\\d+)\\b', 文)
    if len(均) == 2 and len(_數們(文)) == 2 and re.search('(?i)\\baverage\\b[^?]*\\b(?:both|all|combined|two|together|overall)\\b|\\b(?:combined|overall) average\\b', 問) and (答 == (_值(均[0]) + _值(均[1])) / 2) and (not re.search('(?i)\\bsame number\\b|\\bequal\\b', 文)):
        return f'兩群各有幾個沒說，不能把平均再平均（原答 {答}）：{問[:80]}'
    return ''

def 兩種錢只算一種(q, 問, 表, r) -> str:
    m = re.search('(?i)(?:\\$ ?(\\d+)|\\b(\\d+) dollars?) and (\\d+) cents?\\b', ' '.join(_身(q, 問)))
    if m and re.search('(?i)\\bhow (?:many (?:cents|dollars)|much)\\b', 問) and (元 := int(m[1] or m[2])) and (str(r.get('答')) in (m[3], str(元))):
        return f"「{m[0]}」只算了一半（原答 {r.get('答')}）：{問[:80]}"
    import 共用線_同一堆
    幣 = 共用線_同一堆._表['硬幣']
    if re.search('(?i)\\bhow (?:much (?:money|does|do|did)|many cents)\\b', 問):
        for n, w in re.findall(f"(?i)({_數樣}) ({'|'.join(幣)})s?\\b", ' '.join(_身(q, 問))):
            if re.search(f'(?m)^t\\d+ [^\\n]*, 物品\\w*, {re.escape(n)}\\)', 表):
                return f"{n} 個 {w} 沒有換成錢（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 部分又加回全部(q, 問, 表, r) -> str:
    m = re.search('(?i)\\bonly (?:the )?([a-z]+) (?:ones|[a-z]+s)\\b', ' '.join((身 := _身(q, 問))))
    if not m or not re.fullmatch('\\d+(?:/\\d+)?', str(r.get('答'))) or (not (n := re.search(f'(?i)(?<![\\w.])(\\d+) {m[1]} [a-z]+', ' '.join(身)))):
        return ''
    用, 份 = (連到(表)[0] | {F(str(r['答']))}, _值(n[1]))
    全 = next((x for s in 身 for x in re.findall(f'(?i)(?<![\\w.])(\\d+) (?!{m[1]}\\b)[a-z]+', s) if _值(x) > 份), '')
    if 全 and F(str(r['答'])) in (_值(全) + 份, _值(全)) or (全 and 份 not in 用 and (_值(全) in 用)):
        return f"「{m[0]}」有 {n[1]} 個，卻算到全部的 {全}（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 進出的方向反了(q, 問, 表, r) -> str:
    身 = _身(q, 問)
    帳 = re.search('(?m)^問 ([^.\\s@]+)\\.([^.\\s@]+)', 表)
    量名 = dict(re.findall('(?m)^量 (\\S+) = (\\d+(?:/\\d+)?)\\s*$', 表))
    動 = [(a, b, o, F(x)) for a, b, o, n in re.findall('(?m)^t\\d+ 移[轉動]\\((\\S+) -> (\\S+), ([^,\\s]+), ([^,)\\s]+)\\)', 表) if re.fullmatch('\\d+(?:/\\d+)?', (x := 量名.get(n, n)))]
    名 = dict(re.findall('(?m)^名 (\\S+) = [^;\\n]+; (人|位置|物)', 表))
    if 帳:
        誰, 物 = 帳.groups()
        for s in 身:
            m = re.search(f'(?i)\\b(?:puts?|putting) (?:away ({_數樣})|({_數樣})(?: [a-z]+){{0,3}} away)\\b', s)
            if m and any((a == '外' and b == 誰 and (n == _值(m[1] or m[2])) for a, b, _, n in 動)):
                return f"「{m[0]}」是收起來，卻加上去（原答 {r.get('答')}）：{問[:80]}"
        for s in 身[1:]:
            m = re.search(f'(?i)\\b(?:returned|returns|gave back|gives back|brought back|put back|(?:placed|put|brought|given) back)\\b', s)
            數 = _數們(s) if m else set()
            if 數 and any((a == 誰 and n in 數 for a, b, _, n in 動)) and (名.get(誰) in ('位置', '物')) and any((a == 誰 and n not in 數 for a, b, _, n in 動)):
                return f"「{s[:60]}」是放回來，卻又扣掉（原答 {r.get('答')}）：{問[:80]}"
        for n in {n for a, b, o, n in 動 if a == '外' and b == 誰 and (sum((x == (a, b, o, n) for x in 動)) == 2)}:
            if len([x for x in re.findall(_數樣, ' '.join(身)) if _值(x) == n]) == 1 and (not re.search('(?i)\\b(?:twice|again|same|each|every|times|both|another|per|daily|also|too|as many|double)\\b', q)):
                return f"{n} 只說了一次，卻加了兩次（原答 {r.get('答')}）：{問[:80]}"
        if re.search('(?i)\\b(?:left|remain\\w*|still)\\b', 問):
            原 = {量名.get(n, n) for n in re.findall(f'(?m)^t0 量\\({re.escape(誰)}, {re.escape(物)}, ([^,)\\s]+)\\)', 表)}
            if str(r.get('答')) in 原 and re.search('(?i)\\b(?:in|on|at) (?:the|his|her|their) [a-z ]+\\?', 問) and any((a == '外' and b != 誰 and (o == 物) for a, b, o, _ in 動)) and (not any((誰 in (a, b) for a, b, *_ in 動))):
                return f"別人拿走的沒從所問的地方扣（原答 {r.get('答')}）：{問[:80]}"
            for a, b, _, n in 動:
                if a == '外' and b == 誰 and (名.get(誰) == '位置') and any((n in _數們(段) and (not re.search(f"(?i)\\b(?:{_或('進來')}|{_或('放進')}|more|another|new|into|onto|to)\\b", 段)) for s in 身 for 段 in re.split(',|\\bthen\\b|\\band\\b', s))):
                    return f"{n} 個沒說放進來，卻加上去（原答 {r.get('答')}）：{問[:80]}"
                if a == 誰 and 名.get(b) == '物' and any((c == b and d != 誰 for c, d, *_ in 動)):
                    return f"放進東西裡的 {n} 個當成沒了，後來被拿走的卻沒扣（原答 {r.get('答')}）：{問[:80]}"
    問量 = re.search('(?m)^問 (\\S+)\\s*$', 表)
    加 = 問量 and re.search(f'(?m)^t\\d+ 加總\\({re.escape(問量[1])}, ([^)]*)\\)', 表)
    if 加 and re.search('(?i)\\b(?:left|remain\\w*)\\b', 問):
        員 = {x.strip().split('.')[0] for x in 加[1].split(',')}
        for a, b, o, n in 動:
            if a in 員 and b in 員 and re.search(f'(?m)^t0 量\\({re.escape(b)}, {re.escape(o)}, 0\\)', 表):
                return f"給出去的 {n} 個又加回來（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 合計又加一次(q, 問, 表, r) -> str:
    身, 答 = (' '.join(_身(q, 問)), str(r.get('答')))
    if re.search('(?i)\\b(?:total|altogether|in all|combined)\\b', 問) and re.fullmatch('\\d+', 答):
        m = re.search('(?i)\\band (?:then )?(?:[a-z]+ ){0,3}?the same (?:amount|number)\\b', (文 := (' '.join(_身(q, 問)) + ' ' + 問)))
        時 = re.search('(?i)\\b(\\d+) hours? and (\\d+) minutes?\\b', 文)
        if m and F(答) in _數們(文) | ({F(時[1]) * 60 + F(時[2])} if 時 else set()):
            return f'「{m[0]}」那一份沒有加（原答 {答}）：{問[:80]}'
    for m in re.finditer(f'(?i)({_數樣}) (?:[a-z]+ ){{0,3}}?(?:total|in total|in all|altogether)\\b|\\btotal of ({_數樣})', 身):
        n = _值(m[1] or m[2])
        前 = [_值(x) for x in re.findall(_數樣, 身[:m.start()])]
        if len(前) >= 2 and sum(前) == n and re.fullmatch('\\d+', 答) and (F(答) == 2 * n):
            return f'「{m[0]}」是合計，又加了一次（原答 {答}）：{問[:80]}'
    return ''

def 問句說的數沒用到(q, 問, 表, r) -> str:
    m = re.search('(?i)\\bif ([^,?]+),? how (?:many|much)\\b', (題文正規.切句(q.strip()) or [''])[-1])
    名 = (_問物(問).split() or [''])[-1]
    人 = m and re.search('\\b(?!If\\b)[A-Z][a-z]+\\b', m[1])
    if re.search('(?i)\\bhow (?:many|much) (?:more|fewer|less)\\b|\\bdifference\\b', 問):
        return ''
    if not 人 or not re.search(f'\\b(?:does|did|do|will|has|have) {人[0]}\\b', 問) or re.search(f"(?i)\\b{_或('跟別的比')}\\b", m[1]):
        return ''
    說 = _單位的數(m[1], 名) if 名 else set()
    if str(r.get('答')) in {str(x) for x in 說} and re.search('(?m)^t\\d+ 移[轉動]\\(', 表):
        return f"答的就是問句自己說的 {r['答']}，前面的進出沒算（原答 {r['答']}）：{m[0][:80]}"
    for n in 說 & 連到(表)[1]:
        return f"問句說了 {n} 個 {名}，卻沒用到（原答 {r.get('答')}）：{m[0][:80]}"
    return ''

def _沒買卻算花了(身: str, 問: str, r) -> str:
    import 文法部件
    import 每句出事實
    import 詞形
    from 基本 import 查
    from 大類小類 import _是一種
    from 詞網帳 import wn
    問句 = re.search("(?i)\\bhow (?:much|many [a-z]+)(?: money| in all| in total)? (?:does|did|do|has|have) (?:[a-z']+ ){1,3}(?:(spend|spent|pay|paid)|earn|earned)\\b", 問)
    if not 問句:
        return ''
    全 = {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', (身 + ' ' + 問[:問.lower().rfind('how')]).lower())}
    if 全 & {'pay', 'spend'} or any((w in 查.動作是('買' if 問句[1] else '賣') for w in 全)) or (not 問句[1] and 'earn' in 全):
        return ''
    if 問句[1] and re.search('(?i)\\b(?:chooses?|chose|selects?|selected|picks? out|picked out) \\d+ [^.;?]*?(?:\\$ ?\\d|\\d dollars?)', 身):
        return ''
    if 問句[1] and re.search('(?i)\\b(?:sells|charges|offers|prices|is selling|are selling)\\b[^.]*(?:\\$ ?\\d|\\d dollars?)', 身) or (問句[1] and re.search('(?i)\\b(?:collect(?:s|ed)?|grab(?:s|bed)?|picks?|picked|gather(?:s|ed)?) \\d+ [^.;?]*?\\bat (?:\\$ ?\\d|\\d+ dollars?)', 身)):
        return ''
    價 = re.search('(?i)\\b(?:each|every|an?|one|the)(?: of (?:them|the [a-z]+)| ([a-z]+(?: [a-z]+)?))? (?:costs?|is|are|was|were|sells? for|priced at)\\s(?:about )?(?:\\$ ?)?\\d|\\b(?:for|at) (?:\\$ ?)?\\d[\\d./]*(?: [a-z]+)? (?:each|apiece)\\b', 身)
    買的上層 = {h for s in wn.synsets('buy', 'v')[:1] for h in s.hypernyms()}
    問人 = re.search('\\b(?:does|did|has|have) ([A-Z][a-z]+)\\b', 問)
    for 誰, v, n, 物 in re.findall('((?:\\b[A-Z][a-z]+ )?)\\b([a-z]+) (?:at |home |back )?(\\d+) ((?:[a-z]+ ){0,2}?[a-z]+)(?= [a-z]+ing\\b| (?:in|on|at|from|of|and|for|with|to)\\b|[.,;!]|$)', 身) if 價 else ():
        if 問人 and 誰.strip() not in ('', 問人[1], 'He', 'She', 'They', 'It', 'Then'):
            continue
        原, 名 = (詞形.動詞原形(v), 物.split()[-1])
        if 名 in ('back', 'them', 'those'):
            continue
        if not 原 or (價[1] and _根(價[1].split()[-1].lower()) not in (_根(名.lower()), 'one') and (not _是一種(名, 價[1].split()[-1]))):
            continue
        型, 依 = 文法部件.動型(原)
        活動 = any((x.name() in ('event.n.01', 'act.n.02') for s in wn.synsets(名, 'n')[:1] for p in s.hypernym_paths() for x in p))
        看想 = any((s.lexname() in ('verb.perception', 'verb.cognition', 'verb.emotion') for s in wn.synsets(原, 'v')[:1]))
        if not 問句[1]:
            if not (型 in ('用錢換進來', '拿到') or 看想):
                continue
        elif 活動 or '看情況' in 依 or 型 in ('不明', '是') or 買的上層 & set(wn.synsets(原, 'v')[:1]):
            continue
        elif 型 == '用掉' and (not any((s.lexname() == 'verb.possession' for s in wn.synsets(原, 'v')[:1]))) or (型 == '交出去' and 每句出事實._方向().get(原) != '失'):
            continue
        if re.fullmatch('\\d+(?:/\\d+)?', str(r.get('答'))) and F(str(r['答'])) % int(n) == 0:
            return f"{n} 個 {名} 是 {v} 的，題目沒有人{('買' if 問句[1] else '賣')}（原答 {r.get('答')}）：{問[:80]}"
    return ''

def 問的動作沒人做(q, 問, 表, r) -> str:
    import 每句出事實
    import 詞形
    if (沒買 := _沒買卻算花了(q[:q.rfind(問)] if 問 in q else ' '.join(題文正規.切句(q)[:-1]), 問, r)):
        return 沒買
    m = re.match('(?i)^How many [a-z ]+? (?:are|were|is|was) ([a-z]+)(?: (?:in total|in all|altogether))\\?$', 問.strip())
    v = m and 詞形.動詞原形(m[1].lower())
    身 = [s for s in 題文正規.切句(q[:len(q) - len(問)].strip()) if re.search('\\d', s)]
    if not v or not 身 or 每句出事實._方向().get(v) != '失' or any((詞形.動詞原形(w) == v for w in re.findall('[a-z]+', q[:len(q) - len(問)].lower()))):
        return ''
    return f'問 {v} 幾個，題目沒有人 {v}' if all((每句出事實._句向(s) - {None} == {'得'} for s in 身)) else ''
不看表的 = (問的跟算的不是同一個, 問多幾個卻只抄一個, 例外的套到每一個, 沒說多少的進出, 每一份當成全部, 兩種錢只算一種, 合計又加一次, 問的動作沒人做)
檢查們 = 不看表的 + (問一部分卻答整群, 所問的率沒接上, 沒發生卻算了, 不是東西的字當成東西, 動到所問卻沒接上, 剩下的一份拿全部來分, 部分又加回全部, 分不清是誰做的, 裝著的當成沒有, 放進來卻扣掉, 進出的方向反了, 問句說的數沒用到)
