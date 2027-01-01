# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
import 詞形
from 基本.查 import 動作類
from 看表 import 指揮帳, 那裡, 換空格, 拆, 源們
from 事實種類 import 性質
我 = '整理_桶裡的'

def _原(字: str) -> str:
    return 詞形.動詞原形(str(字).lower()) or str(字).lower()

def _哪個桶(帳, 表: list) -> str:
    if any((g[0] == '率' and 性質(g).get('上限') is None for g in 表)) and (not any((g[0] == '裝載' and g[4] == '外' for g in 表))):
        return ''
    桶們 = {g[3] for g in 表 if g[0] == '率' and g[4] == '外' and (性質(g).get('上限') is not None) or (g[0] == '裝載' and g[4] == '外')}
    桶們 = {h for h in 桶們 if h in 帳.提過}
    容器們 = {h for h, x in 帳.提過.items() if x.類 in ('容器', '組織')}
    桶們 = 桶們 or {g[3] for g in 表 if g[0] == '量' and g[3] in 容器們 and (g[4] in 帳.提過) and (帳.提過[g[4]].類 == '單位')}
    return 桶們.pop() if len(桶們) == 1 and (not 容器們 - 桶們) else ''

def _容量是誰的(行們: list) -> list:
    帳 = 指揮帳(行們)
    容器們 = [h for h, x in 帳.提過.items() if x.類 == '容器']
    錯的 = {h for h, x in 帳.提過.items() if x.字.lower().split()[-1:] == ['capacity']}
    return [_寫回(行, {3: 容器們[0]}) if 行.startswith(('(率 ', '(裝載 ')) and 行[1:-1].split(' ')[3] in 錯的 else 行 for 行 in 行們] if 錯的 and len(容器們) == 1 else 行們

def _寫回(行: str, 格們: dict, 種: str='') -> str:
    字 = 行[1:-1].split(' ')
    for i, 值 in 格們.items():
        字[i] = 值
    return f"({' '.join([種 or 字[0], *字[1:]])})"

def _是裡面的(物: str, 帳, 單位: set) -> bool:
    x = 帳.提過.get(物)
    return 物 in 單位 or (bool(x) and (x.類 == '單位' and any((帳.提過[u].字.split(' of ')[0] == x.字.split(' of ')[0] for u in 單位)) or (x.類 == '物品' and (not x.多))))

def _改一筆(行: str, g: list, 桶: str, 帳, 單位: set, 動: str, 提的: bool, 自己有: set) -> str:
    if g[0] == '整份':
        動 = _原(str(g[5]).strip('"'))
    if g[0] == '量' and (str(g[3]).startswith('空') or g[3] == 那裡) and (g[4] in 單位):
        return _寫回(行, {3: 桶})
    if g[0] == '裝載' and g[4] == '外' and str(g[3]).startswith('空'):
        return _寫回(行, {3: 桶})
    if g[0] == '移轉' and 行[1:-1].split(' ')[6].startswith('空'):
        return 行
    沒填 = [i for i in (3, 4) if str(g[i]).startswith('空') or g[i] == 那裡]
    if g[0] in ('移轉', '取分') and len(沒填) == 1 and ('外' in g[3:5]) and _是裡面的(g[5], 帳, 單位):
        return _寫回(行, {沒填[0]: 桶})
    是人 = lambda h: h in 帳.提過 and 帳.提過[h].類 in ('人', '一群人') and (h not in 自己有)
    if g[0] in ('移轉', '取分') and _是裡面的(g[5], 帳, 單位):
        if 是人(g[3]) and g[4] == '外':
            return _寫回(行, {3: 桶})
        if 是人(g[3]) and g[4] == 桶 or (是人(g[4]) and g[3] == 桶):
            return _寫回(行, {3 if g[4] == 桶 else 4: '外'})
        if g[0] == '移轉' and g[3] == '外' and 是人(g[4]) and 提的:
            return _寫回(行, {3: 桶, 4: '外'})
    if g[0] == '整份' and g[4] == 桶 and (g[3] == '外'):
        號, 時 = 行[1:-1].split(' ')[1:3]
        return f'(裝載 {號} {時} {桶} 外 {g[6]})' if 動 in ('fill', 'have', 'full') else 行
    if g[0] == '整份' and (g[3] == '外' or 是人(g[3])) and _是裡面的(g[4], 帳, 單位) and (g[4] != 桶) and (動作類(動) in ('用掉', '移動', '放', '做')):
        號, 時 = 行[1:-1].split(' ')[1:3]
        return f'(取分 {號} {時} {桶} 外 {g[4]} {g[6]} 現在)'
    return 行

def _同一種水(行們: list) -> list:
    帳 = 指揮帳(行們)
    表 = [換空格(g, 帳.填) for g in 帳.事實]
    單們 = {h: x.字.lower().split(' of ') for h, x in 帳.提過.items() if x.類 == '單位'}
    光的 = [h for h, 字 in 單們.items() if len(字) == 1]
    if not _哪個桶(帳, 表) or len(光的) != 1 or len({字[0].rstrip('s') for 字 in 單們.values()}) != 1 or (len({字[1].split()[-1] for 字 in 單們.values() if len(字) > 1}) != 1):
        return 行們
    換的 = [語.行('歸', 光的[0], '也叫', 帳.提過[h].字.lower(), f'原來＝{h[:-1]}・{h[-1]}', 我) for h, 字 in 單們.items() if len(字) > 1]
    出 = []
    for 行 in 行們:
        if 語.種類(行) == '句':
            for h in 單們:
                行 = 行.replace(f'{h}=', f'{光的[0]}=')
        elif 行.startswith('(') and (not 行.startswith('(源')):
            行 = ' '.join((光的[0] + w[len(w.rstrip(')')):] if w.rstrip(')') in 單們 else w for w in 行.split(' ')))
        出.append(行)
    return 出 + 換的

def _前面說過裝得下(行們: list) -> list:
    帳 = 指揮帳(行們)
    表, 源, 句 = (帳.事實, 源們(行們), lambda g: int(g[1][1:].split('.')[0]))
    說過 = [(句(g), h, 帳.提過[g[5]].字.split(' of ')[0], str(g[6])) for g in 表 if g[0] == '率' and str(g[6]).isdigit() and (g[5] in 帳.提過) for h in g[3:5] if h in 帳.提過 and 帳.提過[h].類 == '容器']
    from 基本.查 import 用處的字
    from 看表 import 原字們
    沒滿 = {g[3] for g in 表 if g[0] == '裝載' and g[4] == '外' and re.fullmatch('\\d+/\\d+', str(g[5]))} | {g[4] for g in 表 if g[0] == '份' and g[5] == 'full'}
    動過 = {x for g in 表 if g[0] in ('移轉', '取分') for x in g[3:5]}
    改 = {}
    for g in 表:
        if g[0] == '裝載' and g[1] in 源 and (源[g[1]][4] == '也許滿') and (g[3] in 沒滿 - 動過) and any((格 == '依' and 詞形.動詞原形(字.lower()) in 用處的字('裡面現在有') for 格, _, 字 in 原字們(源[g[1]]))):
            改[g[1]] = '量'
            改.update({f[1]: '' for f in 表 if f[0] == '率' and f[3] == g[3] and (f[4] == '外') and (句(f) == 句(g)) and (str(f[6]) == str(g[5]))})
            continue
        if g[0] == '裝載' and g[1] in 源 and (源[g[1]][4] == '也許滿') and (g[4] in 帳.提過) and any((h == g[3] and k < 句(g) and (w == 帳.提過[g[4]].字.split(' of ')[0]) and (v != str(g[5])) for k, h, w, v in 說過)):
            改[g[1]] = '量'
            改.update({f[1]: '' for f in 表 if f[0] == '率' and f[3] == g[3] and (f[4] == '外') and (句(f) == 句(g)) and (str(f[6]) == str(g[5]))})
    出 = []
    for 行 in 行們:
        種 = 改.get(拆(行)[1]) if 行.startswith('(') else None
        if 種:
            行 = 行.replace(' 也許滿 _ ', ' 持有 _ ', 1).replace('(文 處@', '(文 主@', 1) if 行.startswith('(源') else _寫回(行, {}, 種)
        if 種 != '':
            出.append(行)
    return 出

def 補(行們: list) -> list:
    行們 = _同一種水(_前面說過裝得下(_容量是誰的(行們)))
    帳 = 指揮帳(行們)
    表 = [換空格(g, 帳.填) for g in 帳.事實]
    if not (桶 := _哪個桶(帳, 表)):
        return 行們
    單位 = {g[5] for g in 表 if g[0] == '率' and g[3] == 桶} | {g[4] for g in 表 if g[0] in ('量', '裝載') and g[3] in (桶, 那裡) and (g[4] != '外') and (g[4] in 帳.提過) and (帳.提過[g[4]].類 == '單位')}
    源 = 源們(行們)
    第幾句 = lambda g: int(g[1][1:].split('.')[0])
    說桶 = min((第幾句(g) for g in 表 if 桶 in g[3:5]), default=0)
    自己有 = {g[3] for g in 表 if g[0] in ('量', '裝載') if not str(g[3]).startswith('空')} - {桶, 那裡}
    動 = {號: _原(s[4].split('·')[0]) for 號, s in 源.items()}
    by號 = {g[1]: g for g in 表}
    出 = []
    別處 = {g[1] for g in 表 if g[0] == '量' and g[3] == 那裡 and (第幾句(g) < 說桶)}
    數 = lambda x: float(x) if str(x).replace('.', '', 1).isdigit() else None
    裝得下 = [數(g[6]) for g in 表 if g[0] == '率' and g[3] == 桶 and (g[4] == '外') and (數(g[6]) is not None)]
    裝不下 = len(裝得下) == 1 and any((g[0] == '量' and g[3] == 那裡 and (數(g[5]) is not None) and (數(g[5]) > 裝得下[0]) for g in 表))
    if 別處 or 裝不下:
        return 行們
    for 行 in 行們:
        g = by號.get(拆(行)[1]) if 行.startswith('(') and (not 行.startswith('(源')) else None
        出.append(_改一筆(行, g, 桶, 帳, 單位, 動.get(g[1], ''), '·提' in str(源.get(g[1], [''] * 5)[4]), 自己有) if g else 行)
    種 = {拆(新)[1]: 拆(新)[0] for 舊, 新 in zip(行們, 出) if 新 != 舊}
    又說 = _又說滿了幾成([拆(x) for x in 出 if x.startswith('(') and (not x.startswith('(源'))], 桶)
    return _往後推([_源跟著改(行, 種) for 行 in 出], [*[號 for 號, k in 種.items() if k == '取分' and by號[號][0] == '整份'], *又說])

def _又說滿了幾成(表: list, 桶: str) -> list:
    的 = [g for g in 表 if 桶 in g[3:5] and (g[0] == '量' or (g[0] == '裝載' and g[4] == '外'))]
    return [b[1] for a, b in zip(的, 的[1:]) if a[0] == '量' and b[0] == '裝載' and (a[2] == b[2])] if len(的) == 2 else []

def _源跟著改(行: str, 種: dict) -> str:
    if not 行.startswith('(源') or (號 := 拆(行)[1]) not in 種:
        return 行
    return 行.replace('·提 _ ', ' _ ', 1).replace('·存 _ ', ' _ ', 1).replace(' 整個的幾成 _ ', ' 幾成滿 _ ' if 種[號] == '裝載' else ' leak·那堆 _ ', 1)

def _往後推(行們: list, 新的事: list) -> list:
    出, 推 = ([], 0)
    for 行 in 行們:
        if 行.startswith('(') and (not 行.startswith('(源')):
            _, 號, 時 = 行[1:-1].split(' ')[:3]
            推 += 號 in 新的事
            if 推 and 時[1:].isdigit():
                行 = _寫回(行, {2: f't{int(時[1:]) + 推}'})
        出.append(行)
    return 出
