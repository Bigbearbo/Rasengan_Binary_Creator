# -*- coding: utf-8 -*-
from __future__ import annotations
import re

def _誰(前: str) -> str:
    from 讀者寫行 import 字表
    不是名 = {w.capitalize() for w in (*字表()['虛字'], *字表()['代名詞'])}
    詞們 = [w.strip('.,:;').removesuffix("'s") for w in 前.split()]
    for i, w in enumerate(詞們):
        if w[:1].isupper() and w not in 不是名 and w.isalpha():
            return f'{w} {詞們[i + 1]}' if i + 1 < len(詞們) and re.fullmatch('[A-Z][a-z]*', 詞們[i + 1]) else w
    m = re.search('(?i)\\bthe (?:[a-z]+ (?:for|of) the )?([a-z]+)(?: [a-z]+)*$', 前.replace("'", '').strip())
    return m[1].lower() if m else ''

def 分(文: str, 句: list, 串們: list) -> list:
    出 = []
    for m in 串們:
        s = next((s for s in 句[:-1] if m[0] in s), '')
        if not s:
            return []
        段們 = re.split('(?:,|;) (?:and |while |but )?(?=(?:the |[A-Z])[^\\d]*\\d)', s.rstrip('.'))
        段 = next((x for x in 段們 if m[0] in x), '')
        if not 段 or sum((x[0] in 段 for x in 串們)) != 1:
            return []
        出.append((_誰(段[:段.index(m[0])]), 段[0].upper() + 段[1:] + '.', m[0]))
    return 出 if len({x[0] for x in 出}) == 2 and all((x[0] for x in 出)) else []

def _提到(誰: str, 問: str) -> int:
    m = re.search(f'\\b{re.escape(誰)}\\b', 問, 0 if 誰[0].isupper() else re.I)
    return m.start() if m else -1

def 答(文: str, 句: list, 串們: list):
    from . import 一列數 as 列數
    from .一列數的動作 import _認得
    號 = lambda s: re.sub('\\b([A-Z][a-z]+) ([1-9])\\b', lambda m: f"{m[1]} {'ABCDEFGHI'[int(m[2]) - 1]}", s)
    文, 句 = (號(文), [號(s) for s in 句])
    串們 = list(列數._串.finditer(文))
    if len(串們) != 2:
        return None
    兩 = 分(文, 句, 串們)
    問 = 句[-1].replace(' the two ', ' the ')
    if not 兩 or 列數._別的數(問):
        return None
    if any((列數._別的數(s) and (not any((x[2] in s for x in 兩))) for s in 句[:-1])) or any((not any((x[2] in s for x in 兩)) for s in 句[:-1])):
        return None
    位 = {誰: _提到(誰, 問) for 誰, _, _ in 兩}
    有 = [誰 for 誰, p in 位.items() if p >= 0]
    字們 = [w.removesuffix('s') if 列數._哪種([w.removesuffix('s')]) else w for w in 列數._字們(問)]
    差字 = {*字們} & {'difference', 'differ', 'more', 'higher', 'greater', 'larger', 'better', 'less', 'fewer', 'lower', 'smaller'}
    if len(有) == 1 and (not 差字) and (not {'their', 'both', 'they', 'together', 'altogether'} & {*字們}):
        誰, 自己, _ = next((x for x in 兩 if x[0] == 有[0]))
        新句 = [自己, 問]
        新文 = ' '.join(新句)
        值, 行 = 列數._一列(新文, 新句, 列數._串.search(新文))
        return (值, [*行, *(列數.語.行('幾次', '', len((數們 := re.findall(列數._值, 串))), ' '.join((str(列數._數(x)) for x in 數們)), '沒問的那一列', 別.replace(' ', '·'), '') for 別, _, 串 in 兩 if 別 != 誰)])
    誰的比 = 'whose' in 字們
    if not 差字 or len(有) == 1 or (not 有 and (not ({'their', 'both'} & {*字們} or 問 != 句[-1] or 字們 != 列數._字們(問) or 誰的比))) or {'who', 'which', 'times', 'percent'} & {*字們} or (誰的比 and 'by how much' not in 問.lower()):
        return None
    種 = 列數._哪種([w for w in 字們 if w not in 差字 | {'many', 'much'}]) or ('合計' if 'many' in 字們 else '')
    if 種 not in ('合計', '平均', '中位', '全距', '最大', '最小'):
        return None
    名詞 = {w for _, s, _ in 兩 for x in 列數._字們(s) for w in (x, x.removesuffix('s'), 列數._原形(x))}
    用過 = 差字 | {'how', 'many', 'much', 'what', 'than', 'between', 'whose', 'by', 'in', 'all'} | 列數._命令()
    if not _認得([w for w in 字們 if w not in 用過 and (not 列數._哪種([w])) and (列數._原形(w) not in ('earn', 'score', 'get', 'have', 'make'))], 名詞):
        return None
    值, 行們 = ({}, [])
    for 誰, s, 串 in 兩:
        新文 = f'{s} What is the median?'
        列數._一列(新文, [s, 'What is the median?'], 列數._串.search(新文))
        列 = [列數._數(x) for x in re.findall(列數._值, 串)]
        值[誰] = 列數._算(種, 列)
        行們.append(列數.語.行('幾次', next((k for k, x in enumerate(句, 1) if 串 in x)), len(列), ' '.join(map(str, 列)), '先變了再問', 誰.replace(' ', '·'), ' '.join(列數._字們(s))))
    甲, 乙 = sorted(值, key=lambda x: 位[x])
    差 = 值[甲] - 值[乙]
    if 'than' in 字們 and (not 誰的比):
        差 = -差 if 差字 & {'less', 'fewer', 'lower', 'smaller'} else 差
        if 差 < 0:
            raise 列數.不乘('問的方向跟大小相反')
    return (abs(差), [*行們, 列數._問的(f'兩列的{種}差多少')])
