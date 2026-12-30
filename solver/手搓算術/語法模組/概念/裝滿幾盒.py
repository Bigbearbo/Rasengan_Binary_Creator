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

def 換(行們: list, 問行們: list) -> tuple:
    from 基本.查 import 用處的字
    import 詞形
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
        return (_只留一盒幾個(行們, 事, 做), 問行們)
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

def _哪一代(行: str, *種們: str) -> str:
    return next((d['代號'] for 種 in 種們 for d in 語.取欄([行], 種)), '')

def _收尾(出: list, 問行們: list, 事: dict, 源: dict, 填: dict, 主: str, 箱: str, 物: str, 那裡: str) -> tuple:
    沒主 = {f[3] for f in 事.values() if f[0] == '量' and f[4] == 物 and (填.get(f[3]) in ('那裡', 箱)) and (' 剩下 ' in 源.get(f[1], '')) and (not _文(源[f[1]], '主'))}
    出 = [_填成(x, 主) if _哪一代(x, '填') in 沒主 else x for x in 出]
    return (出, _問(出, 問行們, 主, 箱, 物, 那裡))

def _填成(x: str, 誰: str) -> str:
    return 語.行('填', _哪一代(x, '填'), 誰, '他裝剩的', '', '裝滿幾盒')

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
        elif f[:1] in (['裝載'], ['做量']) and f[-1] == 'x' and (f[3] != '外') and ((那樣 := _問哪樣(問行們, f)) in (箱, 物)):
            x = f'(量 {f[1]} {f[2]} {那裡} {箱} x)' if 那樣 == 箱 else f'(移轉 {f[1]} {f[2]} {f[3]} {箱} {物} x)'
        elif f[:1] == ['量'] and f[4:] == [物, 'x'] and 合 and (not 別的) and (填.get(f[3], f[3]) == 主):
            x = f'(量 {f[1]} t0 {f[3]} {物} x)'
        elif f[:1] == ['裝載'] and f[3:] == ['外', 物, 'x']:
            x = f'(量 {f[1]} {f[2]} {主} {物} x)'
        elif f[:1] == ['量'] and f[4:] == [物, 'x'] and any((y.startswith(f'(源 {f[1]} ') and ' 剩下 ' in y and (not _文(y, '主')) for y in 問行們)):
            改填.add(f[3])
        出.append(x)
    return [語.行('填', 代, 主, '她裝剩的', '', '裝滿幾盒') if (代 := _哪一代(y, '填', '未定')) in 改填 else y for y in 出]
