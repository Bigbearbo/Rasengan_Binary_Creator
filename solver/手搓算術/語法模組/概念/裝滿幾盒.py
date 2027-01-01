# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語

def _格(x: str) -> list:
    return re.findall('\\([^()]*\\)|\\"[^\\"]*\\"|[^\\s()]+', x[1:-1])

def _文(源: str, 格: str) -> list:
    return [(int(p), w) for p, w in re.findall(f'\\(文 {格}@(\\d+) "([^"]*)"\\)', 源)]

def _盒子的(行們: list, 句: str, 位: int) -> str:
    for d in 語.取欄([x for x in 行們 if x.startswith('句｜')], '句'):
        if d['號'] == 句:
            return next((m[1] for m in re.finditer('([^、=｜]+)=[^、]*?@(\\d+)', d['提到']) if int(m[2]) == 位), '')
    return ''

def _分之前有多少(行們: list, 問行們: list) -> tuple:
    import 換成問的單位
    是事實 = lambda x: x.startswith('(') and (not x.startswith(('(源', '(早於')))
    源 = {m[1]: x for x in 行們 if (m := re.match('\\(源 (S[\\d.]+) ', x))}
    填 = {d['代號']: d['填了'] for d in 語.取欄([*行們, *問行們], '填')}
    沒數 = lambda x: 填.get(x, x) == x and x.startswith('空') or re.fullmatch('k\\d+', 填.get(x, x)) is not None
    全 = {i: _格(x) for i, x in enumerate(行們) if 是事實(x)}
    分字 = {w: f[4] for f in 全.values() if ' 分成幾份 ' in 源.get(f[1], '') for _, w in _文(源[f[1]], '物')}
    for i, f in 全.items():
        if f[0] == '率' and 填.get(f[4], f[4]).startswith('空') and (份 := next((分字[w] for _, w in _文(源[f[1]], '底') if w in 分字), '')):
            行們 = [y for y in [x.replace(f' {f[4]} ', f' {份} ') if j == i else x for j, x in enumerate(行們)]]
            行們 = [x for x in 行們 if not (語.種類(x) in ('空', '未定') and 語.拆(x)[1]['代號'] == f[4])]
            return _分之前有多少(行們, 問行們)
    問 = [(i, f) for i, f in ((i, _格(x)) for i, x in enumerate(問行們) if 是事實(x)) if 'x' in f]
    分的 = {i for i, f in 全.items() if ' 分成幾份 ' in 源.get(f[1], '')}
    率 = [f for f in 全.values() if f[0] == '率' and f[6].isdigit()]
    if len(問) != 1 or len(率) != 1:
        return _沒配到(行們, 問行們, 全, 分的, 問)
    份, 單位物 = 率[0][4:6]
    k, 要 = 問[0]
    長 = 要[0] in ('量值', '尺寸')
    叫 = lambda 號: _叫什麼([*行們, *問行們], 號)
    有過 = lambda f: (長 or 分的) and f[0] == '量' and (f[4] != 份) and (f[4] == 要[3] or (叫(f[4]) and 叫(f[4]) == 叫(要[3]))) and (填.get(f[-1], f[-1]) == '1')
    空的 = lambda f: 分的 and f[1][1:].split('.')[0] == 率[0][1][1:].split('.')[0] and 沒數(f[-1]) and (f[0] in ('裝載', '量'))
    事 = {i: f for i, f in 全.items() if not 有過(f) and (not 空的(f))}
    段們 = [(i, f) for i, f in 事.items() if (f[0] == '切' and f[5] == '等分' and f[6].isdigit() or (f[0] == '量' and f[-1].isdigit())) and f[4] == 份]
    剩們 = [(i, f) for i, f in 事.items() if 分的 and (f[0] == '量' and f[4] == 單位物 and f[-1].isdigit() and (' 剩下 ' in 源.get(f[1], '')) or (f[0] == '量值' and f[4:6] == ['無', '自己'] and f[7].isdigit()))]
    if len(段們) != 1 or len(剩們) > 1 or len(事) != 2 + len(剩們):
        return _沒配到(行們, 問行們, 全, 分的, 問)
    j, 段 = 段們[0]
    (型, 名), 誰的 = (叫(單位物) or ('', ''), 填.get(要[3], 要[3]))
    if 長:
        性, 單位, 誰 = (要[5], 要[6], 要[3]) if 要[0] == '量值' else (要[4], 要[5], 要[3])
        對 = 性 == '長' and (not (段[0] == '切' and 段[3] != 誰)) and (換成問的單位.倍(單位.strip('"'), 名) == 1)
    else:
        對 = bool(分的) and (not any((x.startswith(f'(源 {要[1]} ') and ' 剩下 ' in x for x in 問行們))) and (要[0] == '量') and (要[4] == 單位物 or (要[3] == 單位物 and 填.get(要[4], 要[4]).startswith(('空', 單位物))) or (型 == 名 == '人' and (叫(要[4]) or ' ')[0] == 型)) and (not (誰的.startswith('人') and _提到的人(行們) - {誰的, 單位物}))
    if not 對 or (剩們 and 剩們[0][1][0] == '量值' and (換成問的單位.倍(剩們[0][1][6].strip('"'), 名) != 1)):
        return _沒配到(行們, 問行們, 全, 分的, 問)
    空號 = max((int(n) for x in [*行們, *問行們] for n in re.findall('空(\\d+)', x)), default=0) + 1
    那裡 = lambda 空, 依: [語.行('空', 空, '人', '', '行成事實'), 語.行('填', 空, '那裡', 依, '', '裝滿幾盒')]
    新 = {j: [f"(量 {段[1]} {段[2]} 空{空號} {份} {(段[-1] if 段[0] == '量' else 段[6])})", *那裡(f'空{空號}', '分成的那幾份')]} if 段[0] == '切' or 分的 else {}
    後 = max((f[2] for f in 事.values()), key=lambda t: int(t[1:]))
    次 = f't{int(後[1:]) + 1}'
    時 = 次 if 剩們 and (not 長) else 後 if 要[2] == 't0' else 要[2]
    for i, f in 剩們:
        新[i] = [f"(量 {f[1]} {f[2]} 空{空號 + 1} {單位物} {(f[7] if f[0] == '量值' else f[-1])})" if 長 else f'(移轉 {f[1]} {次} 外 空{空號 + 1} {單位物} {f[-1]})', *那裡(f'空{空號 + 1}', '沒分進去的也在一起')]
    收 = lambda x: re.sub(' (?:切成幾份|分成幾份) ', ' 持有 ', re.sub(' 剩下 現在 | 持有 (?:現在|_) ', ' 留著 _ ', x) if 剩們 and x == 源.get(剩們[0][1][1]) else x)
    一包 = {i for i, f in 全.items() if not 長 and 有過(f)}
    掉 = {i for i, f in 全.items() if 空的(f)} | 一包
    掉源 = {全[i][1] for i in 掉}
    新行 = [y for i, x in enumerate(行們) if i not in 掉 and (not any((x.startswith(f'(源 {n} ') for n in 掉源))) for y in 新.get(i, [收(x)])]
    新問 = [y for i, x in enumerate(問行們) for y in ([f'(量 {要[1]} {時} 空{空號 + 2} {單位物} x)', *那裡(f'空{空號 + 2}', '那幾份合起來')] if i == k else [x.replace(' 起初 ', ' _ ') if x.startswith(f'(源 {要[1]} ') else x])]
    return ([*新行, *(_丟掉的(全[i], '就是分的那一包') for i in 一包)], 新問)

def _丟掉的(f: list, 為什麼: str) -> str:
    return 語.行('丟', f'{f[-1]} {f[4]}', 為什麼, '裝滿幾盒')

def _叫什麼(行們: list, 號: str) -> tuple:
    return next(((m[1], m[2].split(' of ')[0]) for x in 行們 if x.startswith('句｜') for m in re.finditer(f'[、｜]{re.escape(號)}=([^=、｜]*)=([^@、·｜]+)', x)), ())

def _提到的人(行們: list) -> set:
    return {m[1] for x in 行們 if x.startswith('句｜') for m in re.finditer('[、｜](人[^=、｜]*)=', x)}

def _數值(字: str) -> str:
    from 常識 import 中文數
    return 中文數.值(字) or ''

def _沒配到(行們: list, 問行們: list, 全: dict, 分的: set, 問: list) -> tuple:
    if not 分的:
        return (行們, 問行們)
    k, 要 = 問[0] if len(問) == 1 else (-1, [''])
    問剩 = any((x.startswith(f'(源 {要[1]} ') and ' 剩下 ' in x for x in 問行們)) if k >= 0 else False
    說了 = [i for i, f in 全.items() if 要[0] in ('量', '裝載') and f[0] == '量' and (f[4] == 要[4]) and f[-1].isdigit() and ((i in 分的) != 問剩)]
    if len(說了) == 1 and {f[0] for f in 全.values()} <= {'量', '率', '裝載'}:
        i, f = (說了[0], 全[說了[0]])
        空號 = max((int(n) for x in [*行們, *問行們] for n in re.findall('空(\\d+)', x)), default=0) + 1
        那裡 = [語.行('空', f'空{空號}', '人', '', '行成事實'), 語.行('填', f'空{空號}', '那裡', '題目直接說了', '', '裝滿幾盒')]
        掉 = {g[1] for g in 全.values() if g[1] != f[1]}
        留 = [f'(量 {f[1]} {f[2]} 空{空號} {f[4]} {f[-1]})' if j == i else re.sub(' 分成幾份 | 剩下 現在 ', lambda m: ' 持有 ' if '分' in m[0] else ' 持有 _ ', x) for j, x in enumerate(行們) if not (j in 全 and j != i or any((x.startswith(f'(源 {n} ') for n in 掉)))]
        return ([*留, *那裡, *(_丟掉的(g, '問的那個數題目直接說了') for g in 全.values() if g[1] in 掉 and g[-1].isdigit()), *(語.行('丟', '1', '一份的一', '裝滿幾盒') for g in 全.values() if g[0] == '率' for p, w in _文(next((x for x in 行們 if x.startswith(f'(源 {g[1]} ')), ''), '依') if _數值(w) == '1')], [f'(量 {要[1]} {f[2]} 空{空號} {f[4]} x)' if j == k else re.sub('^(\\(源 \\S+ \\S+ \\S+) \\S+ \\S+ ', '\\1 持有 _ ', x) if x.startswith(f'(源 {要[1]} ') else x for j, x in enumerate(問行們)])
    return ([*行們, 語.行('不懂', '裝滿幾盒', '分成幾份，這樣問還不會', '')], 問行們)

def 換(行們: list, 問行們: list) -> tuple:
    from 基本.查 import 用處的字
    import 詞形
    行們, 問行們 = _分之前有多少(行們, 問行們)
    填 = {d['代號']: d['填了'] for d in 語.取欄([*行們, *問行們], '填')}
    源 = {m[1]: x for x in 行們 if (m := re.match('\\(源 (S[\\d.]+) ', x))}
    事 = {i: _格(x) for i, x in enumerate(行們) if x.startswith('(') and (not x.startswith(('(源', '(早於')))}
    做們 = [(i, f) for i, f in 事.items() if f[0] == '做量' and 填.get(f[-1], f[-1]).isdigit() and ((詞形.動詞原形(f[4].lower()) or f[4].lower()) in 用處的字('把容器裝滿'))]
    if not 做們 and (放 := _放好的(行們, 事, 源, 填)):
        return _收尾(行們, 問行們, 事, 源, 填, *放)
    if len(做們) != 1:
        return (行們, 問行們)
    i, 做 = 做們[0]
    做 = [*做[:-1], 填.get(做[-1], 做[-1])]
    主 = 填.get(做[3], 做[3])
    if any((x.startswith('(率') and 'x)' in x.replace(' (性質', ')') for x in 問行們)):
        return (_只留一盒幾個(行們, 事, 做) if any(('(性質 上限)' in f for f in 事.values())) else 行們, 問行們)
    句 = 做[1][1:].split('.')[0]
    字 = [(p, w) for p, w in _文(源[做[1]], '依') if w == 做[5]]
    箱 = _盒子的(行們, 句, 字[0][0]) if 字 else ''
    率們 = [(j, f) for j, f in 事.items() if f[0] == '率' and 箱 and (箱 in ((f[3],) if '(性質 上限)' in f else (f[4],)))]
    if not 率們 and 箱 and (len((剩的 := {f[4] for f in 事.values() if f[0] == '量' and f[4] != 箱 and (' 剩下 ' in 源.get(f[1], ''))})) == 1):
        率們 = [(-1, ['率', 'S0.0', 做[2], '空0', 箱, next(iter(剩的)), '?'])]
    if len(率們) != 1:
        return (行們, 問行們)
    j, 率 = 率們[0]
    率句 = 率[1][1:].split('.')[0] if j >= 0 else ''
    物, 每 = (率[5], 率[6])
    沒數 = lambda x: 填.get(x, x) == x and x.startswith('空') or re.fullmatch('k\\d+', 填.get(x, x)) is not None
    if not (每.isdigit() or 每 == '?') or ('(性質 上限)' not in 率 and (not 沒數(率[3])) and (每 != '?')):
        return (行們, 問行們)
    手上 = [k for k, f in 事.items() if f[0] == '量' and f[4] == 物 and (k < i or re.search(' 剩下 | 持有 現在 ', 源.get(f[1], '')))]
    if not 手上 and any((f[:1] == ['量'] and f[4:] == [物, 'x'] for f in map(_格, (x for x in 問行們 if x.startswith('(') and (not x.startswith('(源')))))):
        return (行們, 問行們)
    也是 = [k for k, f in 事.items() if f[0] in ('裝載', '量') and f[1][1:].split('.')[0] == 率句 and (f[-1] == 每 and f[3:5] == [箱, 物] or (沒數(f[-1]) and (f[4] == 箱 or (f[4] == 物 and f[0] == '裝載'))))]
    也是 += [k for k, f in 事.items() if f[0] == '量' and f[4] == 箱 and (f[-1] == 做[-1]) and (k not in 也是)]
    if any((f[0] == '量' and f[4] == 箱 and (k not in 也是) for k, f in 事.items())):
        return (行們, 問行們)
    誰 = _文(源[做[1]], '主')
    值 = _文(源[做[1]], '值')
    if not 誰 or not 值:
        return (行們, 問行們)
    空號 = max((int(n) for x in [*行們, *問行們] for n in re.findall('空(\\d+)', x)), default=0) + 1
    數號 = max((int(n) for x in [*行們, *問行們] for n in re.findall('\\bk(\\d+)', x)), default=0) + 1
    號, 次 = (做[1], f"S{句}.{1 + max((int(f[1].split('.')[1]) for f in 事.values() if f[1].startswith(f'S{句}.')))}")
    裝的 = _文(源.get(率[1], ''), '物')
    動 = 詞形.動詞原形(做[4].lower()) or 做[4].lower()
    沒說幾個 = [語.行('空', f'空{空號 + 2}', '數', '', '行成事實'), 語.行('填', f'空{空號 + 2}', f'k{數號 + 1}', '沒寫多少，設成未知數', '', '裝滿幾盒')] if 每 == '?' else []
    每, 每文 = (f'空{空號 + 2}', '') if 沒說幾個 else (每, f'(文 每@{值[0][0]} "{每}") ')
    底文, 物文 = (f'(文 底@{字[0][0]} "{字[0][1]}")', ''.join((f'(文 物@{p} "{w}") ' for p, w in 裝的[:1])))
    時 = max(做[2], 率[2], 't1', key=lambda t: int(t[1:]))
    新 = [f'(量 {號} {時} 空{空號} {箱} {做[-1]})', f'(源 {號} 行成事實 句{句} 持有 _ (文 物@{字[0][0]} "{字[0][1]}") (文 值@{值[0][0]} "{值[0][1]}"))', f'(率 {次} {時} 空{空號 + 1} {箱} {物} {每})', f'(源 {次} 行成事實 句{句} 每一個·{動}·放進 _ {底文} {物文}{每文}(文 依@{誰[0][0]} "{誰[0][1]}"))', 語.行('空', f'空{空號}', '人', '', '行成事實'), 語.行('空', f'空{空號 + 1}', '數', '', '行成事實'), 語.行('填', f'空{空號}', '那裡', '裝滿的那幾盒放在那裡', '', '裝滿幾盒'), 語.行('填', f'空{空號 + 1}', f'k{數號}', '沒寫多少，設成未知數', '', '裝滿幾盒'), *沒說幾個]
    掉 = {j, i, *也是}
    掉源 = {事[k][1] for k in 掉 if k in 事}
    差 = int(時[1:]) - int(做[2][1:])
    晚 = lambda x: re.sub('^(\\(\\S+ S[\\d.]+ t)(\\d+)', lambda m: f'{m[1]}{max(int(m[2]), int(做[2][1:]) + 差)}', x) if 差 and (not x.startswith('(源')) else x
    起初 = {m[1] for x in 問行們 if ' 起初 ' in x and (m := re.match('\\(源 (S[\\d.]+) ', x))}
    問行們 = [x if any((x.split(' ')[1:2] == [n] for n in 起初)) else 晚(x) for x in 問行們]
    出 = []
    for k, x in enumerate(行們):
        x = 晚(x) if k > i else x
        if k == i:
            出 += 新
        elif k not in 掉 and (not ((m := re.match('\\(源 (S[\\d.]+) ', x)) and m[1] in 掉源)):
            出.append(x)
    return _收尾(出, 問行們, 事, 源, 填, 主, 箱, 物, f'空{空號}')

def _只留一盒幾個(行們: list, 事: dict, 做: list) -> list:
    空號 = max((int(n) for x in 行們 for n in re.findall('空(\\d+)', x)), default=0) + 101
    上限 = {f[1]: f for f in 事.values() if f[0] == '率' and f[-1] == '(性質 上限)'}
    滿的 = {f[1] for f in 事.values() if f[0] == '裝載' and any((f[3:5] == [g[3], g[5]] for g in 上限.values()))}
    出 = []
    for x in 行們:
        號 = (x.split(' ') + ['', ''])[1] if x.startswith('(') else ''
        if 號 == 做[1] or 號 in 滿的:
            if x.startswith('(做量'):
                出.append(語.行('丟', f'{做[4]} {做[6]} {做[5]}', '問一盒幾個，裝了幾盒不影響', '裝滿幾盒'))
        elif 號 in 上限:
            f = 上限[號]
            出 += [f'(率 {號} {f[2]} 空{空號} {f[3]} {f[5]} {f[6]})', 語.行('空', f'空{空號}', '數', '', '行成事實'), 語.行('填', f'空{空號}', f'k{空號}', '沒寫多少，設成未知數', '', '裝滿幾盒')] if x.startswith('(率') else [x.replace(' 裝得下 ', ' 每一個 ').replace('(文 總@', '(文 底@')]
        else:
            出.append(x)
    return 出

def _放好的(行們: list, 事: dict, 源: dict, 填: dict) -> tuple:
    from 基本.查 import 動作類, 用處的字
    出 = []
    for f in 事.values():
        做 = re.search(' 每一個·([^·\\s]+)', 源.get(f[1], '')) if f[0] == '率' and f[6].isdigit() else None
        有 = [g for g in 事.values() if g[0] == '量' and g[4] == f[4] and g[-1].isdigit()] if 做 else []
        if 做 and (動作類(做[1]) == '放' or 做[1] in 用處的字('把容器裝滿')) and (len(有) == 1):
            誰 = next((x for p, w in _文(源[f[1]], '依') if (x := _盒子的(行們, f[1][1:].split('.')[0], p)) and p < min([q for q, _ in _文(源[f[1]], '物')] or [0])), '')
            誰們 = {誰} if 誰 else {v for v in 填.values() if v.startswith('人')}
            出.append((next(iter(誰們)), f[4], f[5], 有[0][3]) if len(誰們) == 1 else ())
    return 出[0] if len(出) == 1 else ()

def _收尾(出: list, 問行們: list, 事: dict, 源: dict, 填: dict, 主: str, 箱: str, 物: str, 那裡: str) -> tuple:
    沒主 = {f[3] for f in 事.values() if f[0] == '量' and f[4] == 物 and (填.get(f[3]) in ('那裡', 箱)) and (' 剩下 ' in 源.get(f[1], '')) and (not _文(源[f[1]], '主'))}
    出 = [_填成(x, 主) if 語.種類(x) == '填' and 語.拆(x)[1]['代號'] in 沒主 else x for x in 出]
    return (出, _問(出, 問行們, 主, 箱, 物, 那裡))

def _填成(x: str, 誰: str) -> str:
    return 語.行('填', 語.拆(x)[1]['代號'], 誰, '他裝剩的', '', '裝滿幾盒')

def _問哪樣(問行們: list, f: list) -> str:
    if f[0] == '裝載':
        return f[4]
    依 = [p for p, w in _文(next((y for y in 問行們 if y.startswith(f'(源 {f[1]} ')), ''), '依') if w == f[5]]
    return _盒子的(問行們, f[1][1:].split('.')[0], 依[0]) if 依 else ''

def _問(行們: list, 問行們: list, 主: str, 箱: str, 物: str, 那裡: str) -> list:
    from 基本.查 import 動作類, 用處的字
    import 詞形
    填 = {d['代號']: d['填了'] for d in 語.取欄(問行們, '填')}
    出, 改填 = ([], set())
    合 = any(('合計' in d['字'].split() for d in 語.取欄(問行們, '問法')))
    別的 = [x for x in 行們 if x.startswith(('(移轉', '(取分')) and 物 in _格(x)]
    for x in 問行們:
        f = _格(x) if x.startswith('(') and (not x.startswith('(源')) else []
        if f[:1] == ['移轉'] and f[5:7] == [物, 'x']:
            源 = next((y for y in 問行們 if y.startswith(f'(源 {f[1]} ')), '')
            動 = (源.split(' ') + [''] * 5)[4]
            動 = 詞形.動詞原形(動.lower()) or 動.lower()
            if f[4] == '外' and 動 in {*用處的字('把容器裝滿'), *用處的字('用了幾個')}:
                x = f'(移轉 {f[1]} {f[2]} {f[3]} {箱} {物} x)'
            elif f[3] == '外' and 動作類(動) in ('做出', '拿到', '用錢換進來') and (not 別的):
                x = f'(量 {f[1]} t0 {f[4]} {物} x)'
        elif f[:1] in (['裝載'], ['做量']) and f[-1] == 'x' and any((y.startswith('(比做量') and _格(y)[3] == 填.get(f[3], f[3]) for y in 行們)):
            pass
        elif f[:1] in (['裝載'], ['做量']) and f[-1] == 'x' and (f[3] != '外') and ((那樣 := _問哪樣(問行們, f)) in (箱, 物)):
            x = f'(量 {f[1]} {f[2]} {那裡} {箱} x)' if 那樣 == 箱 else f'(移轉 {f[1]} {f[2]} {f[3]} {箱} {物} x)'
        elif f[:1] == ['量'] and f[4:] == [物, 'x'] and 合 and (not 別的) and (填.get(f[3], f[3]) == 主):
            x = f'(量 {f[1]} t0 {f[3]} {物} x)'
        elif f[:1] == ['裝載'] and f[3:] == ['外', 物, 'x']:
            x = f'(量 {f[1]} {f[2]} {主} {物} x)'
        elif f[:1] == ['量'] and f[4:] == [物, 'x'] and any((y.startswith(f'(源 {f[1]} ') and ' 剩下 ' in y and (not _文(y, '主')) for y in 問行們)):
            改填.add(f[3])
        出.append(x)
    return [語.行('填', 語.拆(y)[1]['代號'], 主, '她裝剩的', '', '裝滿幾盒') if 語.種類(y) in ('填', '未定') and 語.拆(y)[1]['代號'] in 改填 else y for y in 出]
