# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F

def 寫(值) -> str:
    值 = F(str(值))
    if 值.denominator == 1:
        return str(值)
    字 = f'{float(值):.6f}'.rstrip('0')
    return 字 if F(字) == 值 else ''

def 問數(問一題, 題: str) -> str:
    果 = 問一題(題) if 題 else {'判': ''}
    try:
        return 寫(果['答']) if 果['判'] == '答' else ''
    except (ValueError, TypeError):
        return ''

def 和(甲: str, 乙: str) -> str:
    return f'Tom has {甲} dollars. Tom finds {乙} dollars. How much money does Tom have now?'

def 差(甲: str, 乙: str) -> str:
    return f'Tom has {甲} dollars. Tom spends {乙} dollars. How much money does Tom have left?' if F(甲) >= F(乙) else ''

def 積(甲: str, 乙: str) -> str:
    幾, 每 = (甲, 乙) if F(甲).denominator == 1 else (乙, 甲)
    if F(幾).denominator != 1 or F(幾) < 1:
        return ''
    return f'Each hat costs {每} dollars. Tom buys {幾} hats. How much does Tom spend?' if F(幾) > 1 else 就是(每)

def 商(全: str, 份: str) -> str:
    if not F(份) or not 寫(F(全) / F(份)):
        return ''
    if (F(全) / F(份)).denominator == 1:
        return f'Each hat costs {份} dollars. Tom spends {全} dollars on hats. How many hats does Tom buy?'
    return f'Tom shares {全} dollars equally among {份} children. How much money does each child get?' if F(份).denominator == 1 else ''

def 就是(數: str) -> str:
    return f'A hat costs {數} dollars. How much does the hat cost?'
_平常 = frozenset('the a an more full whole entire loose single separate individual extra additional identical same such similar equal of these those other exactly just only about'.split())

def 單位名(字: str) -> str:
    import 單位換算
    u = 單位換算.單位(字)
    return u.english[0] if u else ''

def 句們(題: str) -> list:
    import 題文正規
    from 比例的說法 import _寫成數字
    出 = [_寫成數字(x) for x in 題文正規.切句(題)]
    if 出 and (m := re.match('(?i)^(?:if|when|suppose) (.+), ((?:how|what)\\b.+)$', 出[-1])):
        出[-1:] = [m[1][:1].upper() + m[1][1:] + '.', m[2][:1].upper() + m[2][1:]]
    return 出
_每個有 = re.compile('(?i)^(?:each|every) (?P<外>[a-z]+) (?:has|holds|contains) (?P<數>\\d+) (?P<內>[a-z]+)\\.$')

def 先乘(句們: list, 問一題) -> list:
    import 詞形
    for i in range(len(句們) - 1):
        有, 每 = (數們(句們[i]), _每個有.match(句們[i + 1]))
        if 每 and len(有) == 1 and (有[0]['名'] == (詞形.幹(每['外']) or 每['外'])) and (not 有[0]['修']) and (共 := 問數(問一題, 積(有[0]['值'], 每['數']))):
            return [*句們[:i], f"There are {共} {每['內']}.", *句們[i + 2:]]
    return 句們

def 數們(句: str) -> list:
    import 詞形
    出 = []
    for m in re.finditer('(?P<錢>\\$ ?)?(?<![\\w.])(?P<值>\\d+(?:\\.\\d+)?)(?!\\d|:\\d)(?P<後>(?:[- ][a-z]+){0,4})', 句):
        字們 = re.findall('[a-z]+', m['後'])
        if m['錢']:
            出.append({'值': m['值'], '名': 'dollar', '修': frozenset(), '起': m.start(), '迄': m.end('值')})
            continue
        名, 修 = ('', [])
        for w in 字們:
            if (名 := (單位名(w) or (詞形.幹(w) if 詞形.幹(w) not in (None, w) or (m['值'] == '1' and w not in _平常) else ''))):
                break
            修.append(w)
        出.append({'值': m['值'], '名': 名, '修': frozenset(修) - _平常 if 名 else frozenset(), '起': m.start(), '迄': m.end('值')})
    return 出
