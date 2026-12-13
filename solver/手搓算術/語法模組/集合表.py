# -*- coding: utf-8 -*-
import re
from fractions import Fraction
_人字 = {'dad': ('人', '男'), 'father': ('人', '男'), 'mom': ('人', '女'), 'mother': ('人', '女'), 'brother': ('人', '男'), 'sister': ('人', '女'), 'son': ('人', '男'), 'daughter': ('人', '女'), 'uncle': ('人', '男'), 'aunt': ('人', '女'), 'grandma': ('人', '女'), 'grandpa': ('人', '男'), 'friend': ('人', None), 'kid': ('人', None), 'child': ('人', None), 'boy': ('人', '男'), 'girl': ('人', '女'), 'teacher': ('人', None), 'student': ('人', None), 'cousin': ('人', None), 'neighbor': ('人', None), 'baby': ('人', None)}
_動物 = {'dog', 'cat', 'bird', 'fish', 'hamster', 'rabbit', 'parrot', 'puppy', 'kitten', 'horse', 'pony', 'turtle'}
_店 = {'shop', 'store', 'bakery', 'cafe', 'market', 'stand', 'stall', 'restaurant'}
_集合名詞 = {'family': '人', 'team': '人', 'class': '人', 'group': '人', 'club': '人', 'crew': '人', 'band': '人', 'household': '人'}
_屬性子集 = {'humans': ('類', '人'), 'people': ('類', '人'), 'persons': ('類', '人'), 'animals': ('類', '動物'), 'pets': ('類', '動物'), 'boys': ('性', '男'), 'girls': ('性', '女'), 'men': ('性', '男'), 'women': ('性', '女'), 'adults': ('齡', '大'), 'parents': ('齡', '大'), 'kids': ('齡', '小'), 'children': ('齡', '小')}
_數詞 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'both': 2}

def _數(w):
    w = w.lower()
    return _數詞.get(w) if w in _數詞 else int(w) if w.isdigit() else None

def _單(w):
    w = w.lower()
    for 尾, 換 in (('ies', 'y'), ('ches', 'ch'), ('shes', 'sh'), ('ren', ''), ('s', '')):
        if w.endswith(尾) and len(w) > len(尾) + 2:
            return w[:-len(尾)] + 換
    return w

def _型別(詞):
    w = 詞.strip()
    低 = re.sub('^(?:his|her|their|the|a|an|my|our)\\s+', '', w.lower())
    低 = _單(低)
    if 低 in _人字:
        t, 性 = _人字[低]
        return (t, {'性': 性, '齡': '大' if 低 in ('dad', 'father', 'mom', 'mother', 'uncle', 'aunt', 'grandma', 'grandpa', 'teacher') else '小' if 低 in ('kid', 'child', 'boy', 'girl', 'son', 'daughter', 'baby') else None})
    if 低 in _動物:
        return ('動物', {})
    if 低 in _店:
        return ('店家', {})
    if re.fullmatch('[A-Z][a-z]+', w):
        return ('人', {})
    return ('物品', {})

class 表:

    def __init__(s):
        s.節點 = {}
        s.關係 = []
        s.衝突 = []
        s._n = 0
        s.末集合 = None
        s.末未定 = []

    def 新(s, 型別, 基數, 成員, 來源, 名, 屬=None, 前綴='S'):
        s._n += 1
        i = f'{前綴}{s._n}'
        s.節點[i] = {'ID': i, '型別': 型別, '基數': 基數, '成員': list(成員), '來源': 來源, '名': 名, '屬': 屬 or {}}
        return i

    def 元素(s, 名, 來源):
        k = 名.lower()
        if k not in s.節點:
            t, 屬 = _型別(名)
            s.節點[k] = {'ID': k, '型別': t, '基數': 1, '成員': [], '來源': 來源, '名': 名, '屬': 屬}
        return k

    def 關(s, a, r, b, 條件=None):
        x = (a, r, b, 條件)
        if x not in s.關係:
            s.關係.append(x)

    def 成員(s, i):
        return s.節點[i]['成員']

    def 基數(s, i):
        return s.節點[i]['基數']

    def 是成員(s, 元, i):
        n = s.節點.get(i)
        if not n:
            return None
        if 元 in n['成員']:
            return True
        if n['基數'] is not None and len(n['成員']) == n['基數']:
            return False
        return None

    def 篩(s, 母, 鍵, 值, 來源, 名):
        成 = [m for m in s.節點[母]['成員'] if (s.節點[m]['型別'] if 鍵 == '類' else s.節點[m]['屬'].get(鍵)) == 值]
        定 = len(s.節點[母]['成員']) == s.節點[母]['基數']
        i = s.新(值 if 鍵 == '類' else s.節點[母]['型別'], len(成) if 定 else None, 成 if 定 else [], 來源, 名)
        s.關(i, '篩自', 母, f'{鍵}={值}')
        s.關(i, '子集', 母)
        return i

    def 檢查(s):
        for 母, n in s.節點.items():
            if n['基數'] is None:
                continue
            子們 = [a for a, r, b, _ in s.關係 if r == '子集' and b == 母]
            for i, a in enumerate(子們):
                群 = [a] + [b for b in 子們[i + 1:] if (a, '互斥', b, None) in s.關係 or (b, '互斥', a, None) in s.關係]
                if len(群) > 1 and all((s.節點[x]['基數'] is not None for x in 群)):
                    和 = sum((s.節點[x]['基數'] for x in 群))
                    if 和 > n['基數']:
                        s.衝突.append(f"互斥子集 {'、'.join(群)} 基數和 {和} > {母} 基數 {n['基數']}")
        return s.衝突

    def 輸出(s):
        return {'節點': list(s.節點.values()), '關係': [list(x) for x in s.關係], '衝突': s.衝突}
_名列 = '(?:[A-Z][a-z]+|(?:his|her|their|the)\\s+[a-z]+)'
_列RE = re.compile('\\b(' + _名列 + '(?:,\\s*' + _名列 + ')*,?\\s+and\\s+' + _名列 + ')\\b')
import 字組 as _字
_容字 = '(?:' + '|'.join(sorted(map(re.escape, _字.字('容器名')), key=len, reverse=True)) + ')(?![a-z])'
_容項 = '(?:(?:[Tt]he|[Aa]n?)\\s+(?:[a-z]+\\s+)?' + _容字 + '|[Bb]ox\\s+[A-Z]|[Jj]ar\\s+[A-Z]|[Bb]ag\\s+[A-Z])'
_容列RE = re.compile('\\b(' + _容項 + '(?:,\\s*' + _容項 + ')*,?\\s+and\\s+' + _容項 + ')\\b')
_容主 = '(?P<C>(?:[Tt]he|[Aa]n?)\\s+(?:[a-z]+\\s+)?' + _容字 + '|(?:[Tt]he\\s+)?(?:[Bb]ox|[Jj]ar|[Bb]ag)\\s+[A-Z])'
_種總 = '(?:,?\\s*(?P<n>\\d+)\\s+(?P<z>[a-z]+)\\s+(?:in\\s+all|in\\s+total|altogether))?'
_種類句 = [re.compile('(?i:' + _容主 + ')\\s+(?:holds|has|contains|is\\s+filled\\s+with)\\s+(?P<a>[a-z]+s)\\s+and\\s+(?P<b>[a-z]+s)' + _種總 + '\\.?'), re.compile('(?i:' + _容主 + ')\\s+(?:holds|has|contains|is\\s+filled\\s+with)\\s+(?P<a>[a-z]+)\\s+and\\s+(?P<b>[a-z]+)\\s+(?P<y>[a-z]+s)' + _種總 + '\\.?'), re.compile('(?i:' + _容主 + ')\\s+(?:holds|has|contains)\\s+(?P<n>\\d+)\\s+(?P<y>[a-z]+s),?\\s+(?:some|both)\\s+(?P<a>[a-z]+)\\s+and\\s+(?:some\\s+)?(?P<b>[a-z]+)\\.?')]

def _拆列(片):
    return [x.strip() for x in re.split(',\\s*and\\s+|,\\s*|\\s+and\\s+', 片) if x.strip()]

def 建(q):
    T = 表()
    句們 = [x for x in re.split('(?<=[.?!])\\s+(?=[A-Z0-9])', q.strip()) if x.strip()]
    for i, s in enumerate(句們):
        來 = f'句{i}：{s[:80]}'
        m = re.search("\\b(?:(?P<own>[A-Z][a-z]+)'s\\s+|[Tt]he\\s+|[Aa]\\s+)(?P<n>" + '|'.join(_集合名詞) + ')\\s+(?:has|have|includes?|consists?\\s+of|is\\s+made\\s+up\\s+of|members\\s+are)\\s+(?P<l>[^.?!]+)', s)
        if m:
            成 = []
            for x in _拆列(m.group('l')):
                x = re.sub('\\s+(?:in|at|with|who)\\b.*$', '', x)
                if re.fullmatch(_名列, x):
                    if re.match('(?:his|her|their|the)\\s', x):
                        成.append(T.元素(re.sub('^(?:his|her|their|the)\\s+', '', x), 來))
                    else:
                        成.append(T.元素(x, 來))
            名 = (m.group('own') + "'s " if m.group('own') else 'the ') + m.group('n')
            S = T.新(_集合名詞[m.group('n')], len(成) or None, 成, 來, 名)
            for e in 成:
                T.關(e, '成員', S)
            T.末集合 = S
            continue
        for m in _列RE.finditer(s):
            項 = _拆列(m.group(1))
            if len(項) < 2:
                continue
            型 = {_型別(x)[0] for x in 項}
            if len(型) != 1:
                continue
            成 = [T.元素(re.sub('^(?:his|her|their|the)\\s+', '', x), 來) for x in 項]
            S = T.新(型.pop(), len(成), 成, 來, m.group(1))
            for e in 成:
                T.關(e, '成員', S)
            T.末集合 = S
        for m in _容列RE.finditer(s):
            項 = _拆列(m.group(1))
            成 = [T.元素(re.sub('(?i)^(?:the|a|an|his|her|their)\\s+', '', x).lower(), 來) for x in 項]
            for e in 成:
                T.節點[e]['型別'] = '容器'
            S = T.新('容器', len(成), 成, 來, m.group(1))
            for e in 成:
                T.關(e, '成員', S)
            T.末集合 = S
        m = next((m for R in _種類句 for m in [R.fullmatch(s)] if m), None)
        if m:
            y = _單(m.group('y')) if 'y' in m.groupdict() and m.group('y') else None
            成名 = [f'{m.group(k).lower()} {y}' if y else _單(m.group(k)) for k in ('a', 'b')]
            if len(set(成名)) == 2:
                成 = [T.元素(x, 來) for x in 成名]
                總 = _單(m.group('z')) if 'z' in m.groupdict() and m.group('z') else y or None
                n = int(m.group('n')) if m.group('n') else None
                容 = re.sub('(?i)^(?:the|an?)\\s+', '', m.group('C')).lower()
                S = T.新('物品', 2, 成, 來, ' and '.join(成名), 屬={'容器': 容, '總': 總, '總數': n, '定義句': s})
                for e in 成:
                    T.關(e, '成員', S)
                T.關(S, '裝在', 容)
                T.末集合 = S
                continue
        for m in re.finditer('\\b(?:\\d+\\s+)?(?P<a>[a-z]+s)\\s+and\\s+(?:\\d+\\s+)?(?P<b>[a-z]+s)\\b', s):
            a, b = (_單(m.group('a')), _單(m.group('b')))
            if a != b and _型別(a)[0] == _型別(b)[0] == '物品' and (a not in ('dollar', 'cent')) and (b not in ('dollar', 'cent')):
                成 = [T.元素(a, 來), T.元素(b, 來)]
                S = T.新('物品', 2, 成, 來, f"{m.group('a')} and {m.group('b')}")
                for e in 成:
                    T.關(e, '成員', S)
        m = re.search('\\b(?P<k>\\d+|two|three|four|five|six|seven|eight|nine|ten)\\s+(?P<x>friends|students|kids|children|people|boys|girls|players|workers|classmates)\\b', s)
        m2 = re.search('\\b[Ee]ach\\s+of\\s+(?:the|her|his|their|my|our)\\s+(?P<k>\\d+|two|three|four|five|six|seven|eight|nine|ten)\\s+(?P<x>[a-z]+)\\b', s) or re.search('\\b(?P<k>\\d+|[Tt]wo|[Tt]hree|[Ff]our|[Ff]ive|[Ss]ix|[Ss]even|[Ee]ight|[Nn]ine|[Tt]en)\\s+(?P<x>[a-z]+s)\\s+each\\b', s)
        if m2:
            t, 屬 = _型別(_單(m2.group('x')))
            S = T.新(t, _數(m2.group('k')), [], 來, f"{m2.group('k').lower()} {m2.group('x')}")
            T.末集合 = S
        elif m and (not re.search('\\bof\\s+(?:the\\s+|them|those)', s[:m.start()][-12:])):
            t, 屬 = _型別(m.group('x'))
            S = T.新(t, _數(m.group('k')), [], 來, f"{m.group('k')} {m.group('x')}")
            T.末集合 = S
        for m in re.finditer('\\b(?P<pre>another\\s+|the\\s+other\\s+)?(?P<k>\\d+|two|three|four|five|six|seven|eight|nine|ten|some|several)\\s+(?:of\\s+(?:them|the\\s+\\w+(?:\\s+\\w+)?|those)|more\\s+of\\s+them)\\b|\\b(?P<pre2>another|the\\s+other)\\s+(?P<k2>two|three|four|five|\\d+)\\b(?!\\s+of)', s, re.I):
            k = _數(m.group('k') or m.group('k2') or '')
            母 = T.末集合
            if not 母:
                continue
            S = T.新(T.節點[母]['型別'], k, [], 來, m.group(0))
            T.關(S, '子集', 母)
            if (m.group('pre') or m.group('pre2')) and T.末未定:
                T.關(S, '互斥', T.末未定[-1])
            T.末未定.append(S)
        m = re.search('\\b(?:those|these|the)\\s+(?P<k>two|three|four|five|\\d+)\\b(?!\\s+of)', s, re.I)
        if m and T.末未定 and (not re.search('\\banother\\b', s, re.I)):
            k = _數(m.group('k'))
            指 = next((x for x in reversed(T.末未定) if T.節點[x]['基數'] == k and T.節點[x]['來源'] != 來), None)
            if 指:
                T.關(f'{m.group(0)}@句{i}', '同一', 指)
        for m in re.finditer('\\b[Tt]he\\s+(?P<w>' + '|'.join(_屬性子集) + ')\\b', s):
            if T.末集合:
                鍵, 值 = _屬性子集[m.group('w')]
                T.篩(T.末集合, 鍵, 值, 來, 'the ' + m.group('w'))
        m = re.search('\\b(?:everyone|everybody|all of them|the others?)\\s+(?:except|but|other than)\\s+(?P<x>[A-Z][a-z]+|the\\s+[a-z]+)', s)
        if m and T.末集合:
            x = re.sub('^the\\s+', '', m.group('x')).lower()
            母 = T.末集合
            成 = [e for e in T.節點[母]['成員'] if e != x]
            S = T.新(T.節點[母]['型別'], len(成) if T.節點[母]['基數'] == len(T.節點[母]['成員']) else None, 成, 來, m.group(0))
            T.關(S, '補集', x, 母)
            T.關(S, '子集', 母)
        for m in re.finditer('\\b(?:They|they|Their|their|them|both of them|all of them)\\b', s):
            if T.末集合:
                T.關(f'{m.group(0)}@句{i}', '同一', T.末集合)
    T.檢查()
    return T

def 事實表(q, T=None):
    T = T or 建(q)
    行, 問 = ([], None)
    比 = re.search('\\b(?:ratio|in the ratio(?: of)?)\\s+(?P<r>\\d+(?:\\s*:\\s*\\d+)+)', q)
    總 = re.search('\\$?(?P<n>\\d+)\\s+(?P<u>dollars|apples|[a-z]+)\\s+in\\s+total|total\\s+of\\s+\\$?(?P<n2>\\d+)', q)
    S = T.末集合 if T.末集合 else None
    家 = next((i for i, n in T.節點.items() if n['ID'].startswith('S') and len(n['成員']) >= 2 and (n['基數'] == len(n['成員']))), None)
    if not (比 and 總 and 家):
        return None
    成 = T.節點[家]['成員']
    r = [int(x) for x in re.split('\\s*:\\s*', 比.group('r'))]
    if len(r) != len(成):
        return None
    物 = 'dollar' if 'dollar' in (總.group('u') or 'dollars') or '$' in q else _單(總.group('u') or 'x')
    名 = {}

    def N(x):
        名.setdefault(x, f'e{len(名) + 1}')
        return 名[x]
    for k in range(1, len(成)):
        行.append(f't0 比較({{{成[k]}}}, {{{成[0]}}}, {{{物}}}, 倍 {Fraction(r[k], r[0])})')
    n = 總.group('n') or 總.group('n2')
    行.append(f't0 量({{{家}}}, {{{物}}}, {n})')
    行.append(f't0 加總({{{家}}}.{{{物}}}, ' + ', '.join((f'{{{m}}}.{{{物}}}' for m in 成)) + ')')
    qs = re.split('(?<=[.?!])\\s+', q.strip())[-1]
    m = re.search('how\\s+much\\s+more\\s+[a-z ]*?do\\s+the\\s+(?P<w>\\w+)\\s+have\\s+than\\s+the\\s+(?P<x>\\w+)', qs, re.I)
    if m:
        子 = next((i for i, nn in T.節點.items() if nn['名'] == 'the ' + m.group('w')), None)
        x = _單(m.group('x'))
        if 子 and x in 成:
            問 = '問 ' + ' + '.join((f'{{{e}}}.{{{物}}}' for e in T.節點[子]['成員'])) + f' - {{{x}}}.{{{物}}} @ t0'
    if not 問:
        return None
    全 = 行 + [問]
    for L in 全:
        for x in re.findall('\\{([^}]+)\\}', L):
            N(x)
    頭 = [f"名 {k} = {x} ; {('群' if x in T.節點 and T.節點[x]['ID'].startswith('S') else '人' if x in T.節點 else '可數')}" for x, k in 名.items()]
    體 = [re.sub('\\{([^}]+)\\}', lambda mm: 名[mm.group(1)], L) for L in 全]
    return '\n'.join(頭 + 體)

def 開():
    import os
    return os.environ.get('集合入口', '1') != '0'

def 入口(q):
    if not 開():
        return (q, [])
    try:
        import 吸附 as _吸
        if _吸.解(q) is not None:
            return (q, ['〔集合〕吸附底層讀得懂 → 不改寫'])
    except Exception:
        pass
    try:
        import 拆解並列回寫 as 並
    except Exception:
        return (q, [])
    T = 建(q)
    人集 = [n for i, n in T.節點.items() if i.startswith('S') and n['型別'] == '人' and (len(n['成員']) >= 2) and all((re.fullmatch('[a-z]+', m) and (not m.endswith('ly')) for m in n['成員']))]
    if not 人集:
        return (q, [])
    S = 人集[0]
    標 = f"〔人物集合 {'、'.join(S['成員'])}〕（集合表 {S['ID']}）"
    m = re.search('\\b[Ee]ach of (?:the\\s+)?' + re.escape(S['名']) + '\\s+(?P<rest>[^.?!]+)(?P<end>[.!])', q)
    if m:
        項 = _拆列(S['名'])
        展 = ' '.join((f"{x} {m.group('rest')}{m.group('end')}" for x in 項))
        return (q[:m.start()] + 展 + q[m.end():], [f'{標}查表展開 each of：{len(項)} 個成員各一份'])
    句們 = [x for x in re.split('(?<=[.?!])\\s+', q.strip()) if x.strip()]
    源 = S.get('來源', '').split('：', 1)[-1]
    if re.search('(?i)\\b(?:to|from|with|between|among|for)\\s+' + re.escape(S['名']), 源) or not re.search('\\d|\\b(?:each|together|both|altogether|in total|combined)\\b', 源, re.I):
        return (q, [f'{標}不改寫（長尾 12-13 Kaggle 兩臂：集合在介詞後當收者／定義句沒數量沒 each → 改成 Allisonandbrittney／Careandrick 反而讀不出）'])
    r = 並.並列綁定(句們) if 並.並列開() else None
    if r:
        return (' '.join(r[0]), [f'{標}{r[1]}'])
    m = re.search(re.escape(S['名']) + '\\s+(?:both\\s+)?each\\s+(?P<v>[a-z]+)\\s+(?P<rest>[^.?!]+)(?P<end>[.!])', q)
    if m:
        v = m.group('v')
        單 = {'have': 'has', 'are': 'is', 'were': 'was', 'do': 'does'}.get(v) or (__import__('簡單帳')._現在式(v) if v in ('buy', 'get', 'pay', 'eat', 'give', 'make', 'read', 'collect', 'need', 'want', 'own', 'spend', 'save', 'earn', 'receive', 'take', 'find', 'bake', 'pick', 'sell', 'keep', 'bring') else v)
        項 = _拆列(S['名'])
        展 = ' '.join((f"{x} {單} {m.group('rest')}{m.group('end')}" for x in 項))
        return (q[:m.start()] + 展 + q[m.end():], [f'{標}查表展開 each：{len(項)} 個成員各一份'])
    return (q, [])
if __name__ == '__main__':
    import json
    import sys
    for q in sys.argv[1:]:
        T = 建(q)
        print(q)
        print(json.dumps(T.輸出(), ensure_ascii=False, indent=None)[:1500])
