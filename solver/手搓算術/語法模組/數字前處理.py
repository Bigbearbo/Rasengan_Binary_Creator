# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import json
import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
import 共用前處理 as 共用

@dataclass(frozen=True)
class 葉:
    上位: str
    名: str
    式: re.Pattern
    例: tuple[str, ...]

def _葉(上位, 名, 式, *例):
    return 葉(上位, 名, re.compile(式, re.I), 例)

def _詞式(詞們):
    return '(?:' + '|'.join((re.escape(w) for w in sorted(詞們, key=lambda w: (-len(w), w)))) + ')'
_基數 = _詞式(共用.基數)
_詞隔 = '(?:[ \\t]+|[-‑])'
_十位 = _詞式((w for w, n in 共用.基數.items() if n >= 20 and n % 10 == 0))
_一位 = _詞式((w for w, n in 共用.基數.items() if 1 <= n <= 9))
_數組 = f'(?:{_十位}{_詞隔}{_一位}|{_基數})'
_百 = f'(?:a|{_基數}){_詞隔}hundred(?:{_詞隔}(?:and{_詞隔})?{_數組})?'
_小數組 = f'(?:{_百}|{_數組})'
_大 = _詞式((w for w in 共用.大數 if w != 'hundred'))
_數詞 = f'(?:(?:a|{_小數組}){_詞隔}{_大}(?:{_詞隔}(?:and{_詞隔})?{_小數組})?|{_小數組})'
_倍數 = {**共用.倍數, 'once': 1, 'two-fold': 2, 'four-fold': 4, 'eightfold': 8, 'eight-fold': 8, 'tenfold': 10, 'ten-fold': 10}
_序數 = dict(zip('first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth'.split(), range(1, 13)))
_量詞 = {**共用.量詞數, 'pair': 2, 'pairs': 2, 'score': 20}
_前綴 = {'kilo': 3, 'centi': -2, 'milli': -3, 'mega': 6}
_單位尾 = '(?:grams?|met(?:er|re)s?|lit(?:er|re)s?|seconds?|watts?|volts?|joules?|hertz|pascals?|amperes?|amps?|newtons?|ohms?)'
_數字 = '[0-9]+(?:\\.[0-9]+)?'
_數頭 = '(?<![\\w.,:/+\\-])'
_符 = '(?P<sign>[+-]?)'
_數尾 = '(?![\\__internal__/]|[,.][0-9])'
_整組逗號 = re.compile('[1-9][0-9]{0,2}(?:,[0-9]{3})+(?:\\.[0-9]+)?\\Z')
分類樹 = {'數字': {'寫法': (_葉('寫法', '混合數', f'{_數頭}{_符}(?P<v>[0-9]+[ \\t]+[0-9]+/[0-9]+){_數尾}', '1 1/2'), _葉('寫法', '百分比', f'{_數頭}{_符}(?P<v>{_數字})[ \\t]*%{_數尾}', '12.5%'), _葉('寫法', '分數', f'{_數頭}{_符}(?P<v>[0-9]+/[0-9]+){_數尾}', '3/4'), _葉('寫法', '千分位', f'{_數頭}{_符}(?P<v>[0-9]+(?:,[0-9]+)+(?:\\.[0-9]+)?){_數尾}', '3,750', '12,345.67'), _葉('寫法', '十進位', f'{_數頭}{_符}(?P<v>{_數字}){_數尾}', '42', '0.25')), '數字詞': (_葉('數字詞', '量詞', f'\\b(?:(?P<n>a|{_數詞}|[0-9]+){_詞隔})?(?P<v>{_詞式(_量詞)})\\b', 'a dozen', 'two pairs', 'a score'), _葉('數字詞', '大數', f'\\b(?P<v>(?:a|{_小數組}){_詞隔}{_大}(?:{_詞隔}(?:and{_詞隔})?{_小數組})?|{_百})\\b', 'a hundred', 'two thousand'), _葉('數字詞', '基數', f'\\b(?P<v>{_數組})\\b', 'twelve', 'twenty-four'), _葉('數字詞', '序數', f'\\b(?:the[ \\t]+)?(?P<v>{_詞式(_序數)}|[0-9]+(?:st|nd|rd|th))\\b', 'the third', '21st')), '倍與份': (_葉('倍與份', '連乘分份', '\\b(?P<v>half(?:[ \\t]+of[ \\t]+(?:a[ \\t]+)?half)+)\\b', 'half of half'), _葉('倍與份', '次方', '(?<![\\w./,:])(?P<v>10|[248])\\^(?P<exp>[+-]?[0-9]{1,2})(?![\\w./:])', '2^3', '10^-3'), _葉('倍與份', '分份', f'\\b(?:(?P<n>a|{_數詞}|[0-9]+){_詞隔})?(?P<v>{_詞式(共用.分母)})\\b', 'half', 'three-fourths'), _葉('倍與份', '幾倍', f'\\b(?P<v>{_數詞}|[0-9]+){_詞隔}times\\b', 'ten times', 'eight times'), _葉('倍與份', '倍數詞', f'\\b(?P<v>{_詞式(_倍數)})\\b', 'twice', 'double', 'quadruple', 'eightfold')), '單位詞根': (_葉('單位詞根', '十進前綴', f'\\b(?P<v>{_詞式(_前綴)})(?P<base>{_單位尾})\\b', 'kilograms', 'centimeter', 'milliliters', 'megawatts'),)}}

def _讀詞(字):
    字 = 字.lower()
    if 字.isascii() and 字.isdecimal():
        return int(字)
    詞 = re.split(_詞隔, 字)
    if 詞 == ['a']:
        return 1
    階們 = [(共用.大數[w], i) for i, w in enumerate(詞) if w in 共用.大數]
    if 階們:
        階, i = max(階們)
        左 = _讀詞(' '.join(詞[:i]))
        右詞 = 詞[i + 1:]
        if 右詞[:1] == ['and']:
            右詞 = 右詞[1:]
        右 = _讀詞(' '.join(右詞)) if 右詞 else 0
        if 左 is not None and 0 < 左 < 階 and (右 is not None) and (0 <= 右 < 階):
            return 左 * 階 + 右
        return None
    if len(詞) == 1:
        return 共用.基數.get(詞[0])
    if len(詞) == 2 and all((w in 共用.基數 for w in 詞)):
        x, y = (共用.基數[w] for w in 詞)
        if 20 <= x <= 90 and x % 10 == 0 and (1 <= y <= 9):
            return x + y
    return None

def _解值(名, m):
    字 = m['v'].lower()
    if 名 == '千分位':
        return Fraction(字.replace(',', '')) if _整組逗號.fullmatch(字) else None
    if 名 == '十進位' or 名 == '分數':
        return Fraction(字)
    if 名 == '混合數':
        整, 分 = 字.split()
        return int(整) + Fraction(分)
    if 名 == '百分比':
        return Fraction(字) / 100
    if 名 == '量詞':
        return _量詞[字] * _讀詞(m['n'] or 'a')
    if 名 == '序數':
        if 字 in _序數:
            return _序數[字]
        n = int(字[:-2])
        尾 = 'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
        return n if 字[-2:] == 尾 else None
    if 名 == '分份':
        return Fraction(_讀詞(m['n'] or 'a'), 共用.分母[字])
    if 名 == '連乘分份':
        return Fraction(1, 2) ** 字.count('half')
    if 名 == '次方':
        return Fraction(int(字)) ** int(m['exp'])
    if 名 == '倍數詞':
        return _倍數[字]
    if 名 == '十進前綴':
        return Fraction(10) ** _前綴[字]
    return _讀詞(字)

def 處理(原文: str):
    葉們 = [葉 for 片 in 分類樹['數字'].values() for 葉 in 片]
    匹配 = []
    for 葉 in 葉們:
        for m in 葉.式.finditer(原文):
            匹配.append((m.start(), -m.end(), 葉, m))
    匹配.sort(key=lambda 項: 項[:2])
    片段, 線索, 位置 = ([], [], [])
    原尾 = 新尾 = 0
    for 起, _, 葉, m in 匹配:
        if 起 < 原尾:
            continue
        try:
            值 = _解值(葉.名, m)
            if 值 is not None and m.groupdict().get('sign') == '-':
                值 = -值
        except (ValueError, ZeroDivisionError, TypeError):
            值 = None
        迄 = m.end()
        舊 = m[0]
        新 = 舊.replace(',', '') if 葉.名 == '千分位' and 值 is not None else 舊
        空檔 = 原文[原尾:起]
        if 空檔:
            位置.append({'原': [原尾, 起], '新': [新尾, 新尾 + len(空檔)], '改': False})
        新起 = 新尾 + len(空檔)
        新尾 = 新起 + len(新)
        對 = {'原': [起, 迄], '新': [新起, 新尾], '改': 新 != 舊}
        位置.append(對)
        線 = dict(對, 上位=葉.上位, 類=葉.名, 詞=舊, 值=str(值) if 值 is not None else None)
        if 葉.名 == '幾倍':
            線['可讀'] = ['倍數', '次數']
        if 葉.名 == '十進前綴':
            線.update(指數=_前綴[m['v'].lower()], 基本單位=m['base'].lower())
        線索.append(線)
        片段.extend((空檔, 新))
        原尾 = 迄
    if 原尾 < len(原文):
        位置.append({'原': [原尾, len(原文)], '新': [新尾, 新尾 + len(原文) - 原尾], '改': False})
    片段.append(原文[原尾:])
    return {'題文': ''.join(片段), '識字': 線索, '位置': 位置}
_查樣 = re.compile('(?<!\\w)[0-9][0-9,]*[‑-]fold\\b|\\b(?:[a-z]+[‑-]?fold|quintuple|sextuple|gross|myriad)\\b|(?<!\\w)[+-]?(?:[0-9][0-9.,:/]*[0-9]|[0-9])(?:[eE][+-]?[0-9]+|%|[⁰¹²³⁴⁵⁶⁷⁸⁹]+)?(?!\\w)', re.I)

def 看漏(題們):
    葉們 = [葉 for 片 in 分類樹['數字'].values() for 葉 in 片]
    缺葉 = [葉.名 for 葉 in 葉們 if not 葉.式 or not 葉.例]
    待看 = {}
    for 題 in 題們:
        線索 = 處理(題)['識字']
        for m in _查樣.finditer(題):
            a, b = m.span()
            if not any((x['值'] is not None and x['原'][0] <= a and (b <= x['原'][1]) for x in 線索)):
                待看[m[0]] = 待看.get(m[0], 0) + 1
    return {'缺規則或例的葉': 缺葉, '待看寫法': dict(sorted(待看.items(), key=lambda x: (-x[1], x[0])))}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('命令', choices=('看漏',))
    p.add_argument('題檔', type=Path, help='UTF-8 JSONL，題／題目／question 欄')
    args = p.parse_args()
    rows = (json.loads(line) for line in args.題檔.read_text(encoding='utf-8-sig').splitlines() if line.strip())
    print(json.dumps(看漏((next((row[k] for k in ('題', '題目', 'question') if k in row)) for row in rows)), ensure_ascii=False, indent=2))
if __name__ == '__main__':
    main()
