# -*- coding: utf-8 -*-
import functools
import re
from fractions import Fraction as F
import 事實_做量 as 做
import 每句出事實
import 詞形
from 基本.查 import 字的用處
from 概念 import 比較
from 看表 import 指揮帳, 換空格
_數 = re.compile('\\d+(?:\\.\\d+|/\\d+)?')
_比 = ('比較', '比做量', '比倍差', '比物')

def _原(字: str) -> str:
    return 詞形.動詞原形(str(字).lower()) or str(字).lower()

def _做的(們: list) -> tuple:
    率們, 量們 = ([g for g in 們 if g[0] == 種] for 種 in ('做率', '做量'))
    if len(量們) != 1 or len(們) - len(量們) != len(率們) or len(率們) > 1 or (not _數.fullmatch(str(量們[0][6]))) or any((not _數.fullmatch(str(g[7])) for g in 率們)):
        return ()
    (量,), 多少 = (量們, F(str(量們[0][6])))
    if not 率們:
        return (多少, [量[1]], 量[5])
    率 = 率們[0]
    (每種, 每大), (久種, 久大) = (做.是哪種單位(率[6], True), 做.是哪種單位(量[5], True))
    if 每種 != 久種 or 做.是哪種單位(率[5]) == 每種 or _原(率[4]) != _原(量[4]):
        return ()
    return (F(str(率[7])) * 多少 * 久大 / 每大 / 做.每幾(率), [率[1], 量[1]], 率[5])

def _幾個(g: list) -> tuple:
    return (g[3], g[4], g[5]) if g[0] in ('裝載', '量') else (g[4] if g[3] == '外' else g[3], g[5], g[6]) if g[0] == '移轉' else ()

def _裝的(表: list, g: list, 拆: bool) -> tuple:
    _, 包, 個 = _幾個(g)
    每 = [r for r in 表 if r[0] == '率' and r[4] == 包 and (r[5] != 包)]
    if not _數.fullmatch(str(個)) or len(每) > 1 or (拆 and (not 每)) or (每 and (not _數.fullmatch(str(每[0][6])))):
        return ()
    return (F(str(個)) * F(str(每[0][6])), [g[1], 每[0][1]], 每[0][5]) if 每 else (F(str(個)), [g[1]], 包)

def _那個人的(表: list, 乙: str, 動: str, 單: str, 物: str) -> tuple:
    們 = [g for g in 表 if g[0] in ('做量', '做率', '比做量') and g[3] == 乙 and (_原(g[4]) == _原(動))]
    if 動 and 們:
        有 = _做的(們)
        return 有 if 有 and len(有[1]) == 2 and (not 單 or 做.是哪種單位(有[2]) == 做.是哪種單位(單)) else ()
    裡 = [g for g in 表 if 乙 in g[3:6] and g[0] != '率']
    有 = _裝的(表, 裡[0], True) if not 動 and len(裡) == 1 and (裡[0][0] in ('裝載', '量')) else ()
    return 有 if 有 and 有[2] == 物 else ()

def _那幾包的(表: list, 甲: str, 物: str, 包: str) -> tuple:
    有們, 每 = ([g for g in 表 if g[0] != '率' and 包 in g[3:6]], [r for r in 表 if r[0] == '率' and r[4] == 包 and (r[5] == 物)])
    return _裝的(表, 有們[0], True) if len(有們) == 1 and 有們[0][0] == '量' and (甲 not in 有們[0]) and (len(每) == 1) else ()

def _前面那堆(表: list, 全部: bool, 叫, 物: str) -> tuple:
    別 = [g for g in 表 if g[0] != '率']
    有們 = [g for g in 別 if g[0] == '量']
    別 = [g for g in 別 if g[0] != '做量' or not any((x[3] in (g[3], '那裡') and str(x[5]) == str(g[6]) and (x[2] == g[2]) and (做.是哪種單位(g[5]) == 做.是哪種單位(叫(x[4]))) for x in 有們))]
    做們 = [g for g in 別 if g[0] in ('做量', '做率')]
    if 做們 and len({(g[3], _原(g[4])) for g in 做們}) == 1 and all((g in 做們 or g[0] == '做流' for g in 別)):
        有 = _做的(做們)
    else:
        有 = _裝的(表, 別[0], False) if len(別) == 1 and _幾個(別[0]) else _好幾樣(別, 叫) if 全部 else ()
    return 有 if 有 and (全部 or len(有[1]) == 1 or 有[2] == 物) else ()

def _好幾樣(們: list, 叫) -> tuple:
    from 常識 import 集合
    誰們 = [_幾個(g) for g in 們]
    if len(們) < 2 or not all(誰們) or len({(g[0], w[0], g[1].split('.')[0]) for g, w in zip(們, 誰們)}) != 1 or (not all((_數.fullmatch(str(w[2])) for w in 誰們))):
        return ()
    名們 = [叫(w[1]).lower() for w in 誰們]
    尾 = {n.split()[-1] for n in 名們}
    名 = 尾.pop() if len(尾) == 1 else functools.reduce(lambda a, b: 集合.一起叫什麼(a, b) if a else '', 名們) or 'item'
    return (sum((F(str(w[2])) for w in 誰們)), [g[1] for g in 們], f'叫 {名}')

def 用來算(看) -> set:
    return {號 for g in 看.帳.事實 if 看.源們.get(g[1], ())[4:] and any((isinstance(x, list) and x[:2] == ['性質', '底數'] for x in g)) for 格, 位, 字 in 看.文們(g) if 格 == '依' and str(位) == '0' for 號 in 字.split()}

def 補(行們: list) -> list:
    if not any((x.startswith(tuple((f'({種} ' for 種 in _比))) for x in 行們)):
        return 行們
    帳 = 指揮帳(行們)
    表, 出 = ([換空格(g, 帳.填) for g in 帳.事實], list(行們))
    for i, f in enumerate(表):
        質 = {x[1]: x[2] for x in f if isinstance(x, list) and x[:1] == ['性質'] and (len(x) == 3)}
        if f[0] not in _比 or {'底數', '底時', '底事', '底物', '乙事', '給', '哪天'} & {*質} or 'x' in map(str, f):
            continue
        前 = [g for g in 表[:i] if g[1].split('.')[0] != f[1].split('.')[0]]
        if f[0] == '比物':
            if not 質 and (有 := _那幾包的(前, *f[3:6])):
                出 = [_改(x, 帳.事實[i], 有) for x in 出]
            continue
        甲, 乙, 動, 物 = (f[3], f[5], f[4], f[6]) if f[0] == '比做量' else (f[3], f[4], 質.get('事', ''), f[5])
        if f[0] != '比做量' and 動 and (每句出事實.方向().get(動.lower()) not in ('得', '失')):
            continue
        單 = '' if 物 == '同' else 物 if f[0] == '比做量' else 帳.提過[物].字 if 物 in 帳.提過 else ''
        有 = () if '那堆' in 質 and 甲 in {str(x) for g in 前 for x in g} else _前面那堆(前, '那個數' not in 字的用處(質['那堆'].lower()) and (質['那堆'].lower() not in 比較.字表()['量名'] or '全部' in 字的用處(質['那堆'].lower())), lambda 物: 帳.提過[物].字 if 物 in 帳.提過 else '', 物) if '那堆' in 質 else _那個人的(前, 乙, 動, 單, 物) if 甲 != 乙 else ()
        if 有 and 有[2].startswith('叫 '):
            號 = next((h for h, x in 帳.提過.items() if x.字.lower().split()[-1:] == 質['那堆'].lower().split()[-1:]), '')
            if not 號 or f[0] == '比做量':
                continue
            出 = [re.sub(f'({號}=[^=]*=)[^@、]*@', f'\\g<1>{有[2][2:]}·多@', x) if x.startswith('句｜') else x for x in 出]
            有 = (*有[:2], 物 if 物 in 帳.提過 and (not 物.startswith('空')) else 號)
        if 有:
            出 = [_改(x, 帳.事實[i], 有) for x in 出]
    return 出

def _改(行: str, f: list, 有: tuple) -> str:
    多少, 號們, 什麼 = 有
    if 行.startswith(f'({f[0]} {f[1]} '):
        格 = 行[1:-1].split(' ')
        if f[0] == '比倍差':
            倍, 差 = 格[6:8]
            格[0], 格[6:8], 多少 = ('比較', ['差', 差], 多少 * F(倍))
        if f[0] == '比物':
            格[0], 格[4:6] = ('比較', [格[3], 格[4]])
        人, 物 = (5, 6) if f[0] == '比做量' else (4, 5)
        格[人] = 格[3]
        格[物] = 什麼 if 格[物] == '同' or (格[物].startswith('空') and re.search('[A-Z]$', 什麼)) else 格[物]
        return '(' + re.sub(' ?\\(性質 那堆 "[^"]*"\\)', '', ' '.join(格)) + f' (性質 底數 "{多少}"))'
    return 行[:-1] + f''' (文 依@0 "{' '.join(號們)}"))''' if 行.startswith(f'(源 {f[1]} ') else 行
