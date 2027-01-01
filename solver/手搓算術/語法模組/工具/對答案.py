# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import sys
import unicodedata
from fractions import Fraction as F
from pathlib import Path
_組 = Path(__file__).resolve().parent.parent
_時刻 = re.compile('\\b(\\d{1,2}):(\\d\\d)\\b\\s*([ap])?', re.I)
_次方 = re.compile('(?<=[A-Za-z])\\s?(?:\\^|\\*\\*)\\s?\\{?[23]\\}?(?!\\d)|(?<=[A-Za-z])[23²³](?![\\d.])')
_一數 = re.compile('(?<![\\d.])(-?)(?:(\\d+)\\s+(\\d+)/(\\d+)|(\\d+)/(\\d+)|(\\d+(?:\\.\\d+)?|\\.\\d+))\\s*(%|percent\\b)?', re.I)
_時長 = re.compile('(\\d+(?:\\.\\d+)?)\\s*(?:h|hr|hrs|hours?|小時)\\s*(?:and\\s*)?(\\d+(?:\\.\\d+)?)\\s*(?:m|min|mins|minutes?|分鐘?)', re.I)

def _洗(x) -> str:
    s = str(x).strip()
    s = re.sub('\\\\[dt]?frac\\s*\\{([^{}]*)\\}\\s*\\{([^{}]*)\\}', ' \\1/\\2', s)
    s = re.sub('\\\\(?:boxed|text|mathrm)\\s*', '', s).replace('{', '').replace('}', '') if '\\' in s else s
    s = _次方.sub('', s)
    s = ''.join((' ' + unicodedata.normalize('NFKC', c).replace('⁄', '/') if unicodedata.category(c) == 'No' and '⁄' in unicodedata.normalize('NFKC', c) else c for c in s))
    s = unicodedata.normalize('NFKC', s)
    s = re.sub('(?<![\\w.)])\\s?[−–](?=\\s?[\\d$.])', '-', s)
    s = re.sub('\\$\\s?-\\s?', '-', s).replace('-$', '-').replace('$', ' ')
    s = re.sub('(?<=\\d),(?=\\d{3}(?!\\d))', '', s)
    if '=' in s:
        s = s.rsplit('=', 1)[1]
    return s.strip(' .*')

def 數們(x) -> list[tuple[F, bool, int]]:
    if isinstance(x, (int, F)):
        return [(F(x), False, 0)]
    s = _洗(x)
    出 = []
    for m in _一數.finditer(s):
        負, 整, 帶子, 帶母, 子, 母, 數字, 百 = m.groups()
        if (帶母 or 母) and int(帶母 or 母) == 0:
            return []
        值 = int(整) + F(int(帶子), int(帶母)) if 整 else F(int(子), int(母)) if 子 else F(數字)
        出.append((-值 if 負 else 值, bool(百), len(數字.partition('.')[2]) if 數字 else 0))
    if not 出 and re.search('[A-Za-z]', s):
        if str(_組) not in sys.path:
            sys.path.append(str(_組))
        import 數
        出 = [(F(n.值), False, 0) for n in 數.吃數(s.lower())]
    return 出

def 該拒(標) -> bool:
    字 = str(標).strip(' .*').lower()
    return 字 in ('拒', 'x', 'none', '沒說', '沒有說') or bool(re.match("(?:the answer )?(?:should |must )?(?:be )?(?:refuse|refusal|can ?not be (?:determined|answered|solved)|can't be (?:determined|answered|solved)|cannot determine|not enough info|insufficient info|not (?:determinable|answerable)|undetermined|unanswerable|unknown\\b)|拒答|應拒|該拒|不該答|不能答|無法(?:計算|判斷|確定|作答|回答)|(?:條件|資料|資訊)不足|題目沒說", 字))

def _除得盡(v: F) -> bool:
    d = v.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1

def _一樣(甲, 乙) -> bool:
    (a, a百, a位), (b, b百, b位) = (甲, 乙)
    if abs(a - b) < F(1, 10 ** 6):
        return True
    if a百 != b百:
        a, b = (a / 100 if a百 else a, b / 100 if b百 else b)
        return abs(a - b) < F(1, 10 ** 6)
    for 全, 捨, 位 in ((a, b, b位), (b, a, a位)):
        if 位 >= 2 and (not _除得盡(全)) and (abs(全 - 捨) <= F(1, 2 * 10 ** 位)):
            return True
    return False

def 同(答, 標) -> bool:
    if 答 is None or 標 is None:
        return False
    a, b = (str(答).strip(), str(標).strip())
    if '&' in b and '&' not in a:
        return any((同(答, x) for x in b.split('&')))
    時 = [_時刻.search(x) for x in (a, b)]
    if all(時):
        return [int(x) for x in 時[0].groups()[:2]] == [int(x) for x in 時[1].groups()[:2]] and (not (時[0][3] and 時[1][3]) or 時[0][3].lower() == 時[1][3].lower())
    if any(時):
        return False
    if a.lower() == b.lower():
        return True
    甲, 乙 = (數們(答), 數們(標))
    if not 甲 or not 乙:
        return False
    if len(甲) != len(乙):
        長 = [_時長.search(_洗(x)) for x in (答, 標)]
        if bool(長[0]) != bool(長[1]):
            m, 單 = (長[0], 乙) if 長[0] else (長[1], 甲)
            分 = F(m[1]) * 60 + F(m[2])
            return len(單) == 1 and any((_一樣(單[0], (v, False, 0)) for v in (分, 分 / 60)))
        return False
    return all((_一樣(x, y) for x, y in zip(甲, 乙)))
_例 = [('50 m2', '50', 1), ('50 m²', '50', 1), ('50m^2', '50', 1), ('50 m**2', '50', 1), ('5 cm3', '5', 1), ('12 m2', '2', 0), ('50 m2', '502', 0), ('1,200', '1200', 1), ('$1,200', 1200, 1), ('1,200', '1', 0), ('$45.00', '45', 1), ('45 dollars', '$45', 1), ('-$5', '-5', 1), ('−5', '-5', 1), ('−5', '5', 0), ('3/4', '0.75', 1), ('0.75', '3/4', 1), ('1/2', '1/3', 0), ('1 1/2', '3/2', 1), ('1½', '3/2', 1), ('½', '0.5', 1), ('1 1/2', '1', 0), ('1½', '1', 0), ('11/2', '3/2', 0), ('75%', '75', 1), ('75%', '3/4', 1), ('75%', '0.75', 1), ('0.75', '75', 0), ('75%', '7.5', 0), ('20 %', '20', 1), ('0.5%', '0.5', 1), ('x = 12', '12', 1), ('3 * 4 = 12', '12', 1), ('3 * 4 = 12', '3', 0), ('**12**', '12', 1), ('12.', '12', 1), ('12.0', '12', 1), ('Answer: 12 apples', '12', 1), ('12 個', '12', 1), ('twelve', '12', 1), ('twenty-four apples', '24', 1), ('twelve', '2', 0), ('one half', '1/2', 1), ('3.33', '10/3', 1), ('3.33', '3.34', 0), ('3.33', '3', 0), ('2.35', '2.345', 0), ('3.3', '10/3', 0), ('10/3', '3.33', 1), ('0.67', '2/3', 1), ('0.66', '2/3', 0), ('\\frac{3}{4}', '3/4', 1), ('\\boxed{12}', '12', 1), ('$\\frac{3}{4}$', '4', 0), ('３０', '30', 1), ('23, 12', '23', 0), ('23, 12', '23, 12', 1), ('23, 12', '12, 23', 0), ('5 和 3', '5', 0), ('12 cm by 5 cm', '12', 0), ('5 remainder 2', '5', 0), ('2 h 30 min', '150', 1), ('2 hours 30 minutes', '2.5', 1), ('2 h 30 min', '2', 0), ('2 h 30 min', '30', 0), ('150', '2 h 30 min', 1), ('10:30 a.m.', '10:30', 1), ('9:45', '9:30', 0), ('9:30 am', '9:30 pm', 0), ('9:30', '9', 0), ('80&81', '81', 1), ('80&81', '82', 0), ('3&拒', '3', 1), ('拒', '3', 0), ('yes', 'Yes', 1), ('yes', 'no', 0), ('12', None, 0)]
if __name__ == '__main__':
    敗 = [(標, 答, 同(答, 標), bool(該)) for 標, 答, 該 in _例 if 同(答, 標) != bool(該)]
    敗 += [('該拒', x) for x, 該 in (('refuse', True), ('拒', True), ('Cannot be determined.', True), ('x = 12', False), ('Cannot be determined (price is missing)', True), ('Not enough information', True), ('資訊不足，無法判斷', True), ('unknown', True), ('5 unknown coins', False), ('12 refused orders', False), ('0', False), ('none of them', False)) if 該拒(x) != 該]
    print(f'對答案 自測 過 {len(_例) - len(敗)}／敗 {len(敗)}')
    for x in 敗:
        print('敗（標答、答、得、該）', x)
    sys.exit(bool(敗))
