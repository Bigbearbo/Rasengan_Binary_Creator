# -*- coding: utf-8 -*-
import re
import sys as _sys
from fractions import Fraction as F
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
螺旋宣告 = {'名': '兩單位合併', '檔': '分層\\兩單位合併.py', '階': 2, '吃': ['擁有', '式乘', '式加', '式除'], '禁': ['移轉', '購買', '賣出'], '寫': ['擁有'], '來源洞': ['train-3468', 'train-2398'], '前綴': '換算·兩單位合併', '開關': '--不要A3兩單位合併', '算': ['份量算.積', '份量算.合計', '份量算.除', {'式': 'a×k + b ／ a + b÷k'}], '守': ['同主同時點 大、小 各一行', '一行 have(大, 小, k) 換算', '小 不再被別行用到'], '入口': '量_正版卡全部（卡改寫段 量詞引用 後）／兩單位合併.載入', '註': 'A3 第二十一任；暫解＝單位換算的子集（同形 2 張）'}
開 = '--不要A3兩單位合併' not in _sys.argv
_單位 = {'foot', 'feet', 'inch', 'yard', 'mile', 'meter', 'centimeter', 'kilometer', 'millimeter', 'pound', 'ounce', 'kilogram', 'gram', 'ton', 'gallon', 'quart', 'pint', 'cup', 'liter', 'milliliter', 'hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'dollar', 'cent'}

def _讀(lines):
    行 = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = EQ._切(raw[:k])
        except Exception:
            return None
        行.append((raw, t if isinstance(t, EQ.呼) else None, raw[k:]))
    return 行

def _字們(t, 出):
    if isinstance(t, EQ.呼):
        for a in t:
            _字們(a, 出)
    else:
        出.append(EQ._格(t))
    return 出

def 合併(lines):
    行 = _讀(lines)
    if not 行:
        return None
    asks = [t for _, t, _ in 行 if t is not None and t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)) or (len(asks[0][0]) < 2):
        return None
    問U = EQ._格(asks[0][0][1])
    換 = [(i, t) for i, (_, t, _) in enumerate(行) if t is not None and t.名 == 'have' and (len(t) >= 3) and (EQ._事實位(t) == 2) and re.fullmatch('[a-z]+', EQ._格(t[0])) and re.fullmatch('[a-z]+', EQ._格(t[1]))]
    for ci, c in 換:
        大, 小, k = (EQ._格(c[0]), EQ._格(c[1]), Z.數值(c[2]))
        if k <= 1 or 大 not in _單位 or 小 not in _單位:
            continue
        大行 = [(i, t) for i, (_, t, _) in enumerate(行) if t is not None and t.名 == 'have' and (len(t) == 4) and (EQ._事實位(t) == 2) and (EQ._格(t[1]) == 大) and (i != ci)]
        小行 = [(i, t) for i, (_, t, _) in enumerate(行) if t is not None and t.名 == 'have' and (len(t) == 4) and (EQ._事實位(t) == 2) and (EQ._格(t[1]) == 小)]
        對 = [(a, b) for a in 大行 for b in 小行 if EQ._格(a[1][0]) == EQ._格(b[1][0]) and EQ._格(a[1][3]) == EQ._格(b[1][3])]
        if len(對) != 1:
            continue
        (ai, A), (bi, B) = 對[0]
        X = EQ._格(A[0])
        非目標 = 大 if 問U == 小 else 小
        for i, (_, t, _) in enumerate(行):
            if t is None or i in (ai, bi, ci) or t.名 == 'ask' or (t.名 == '參考算法'):
                continue
            if 非目標 in _字們(t, []):
                return None
        a, b = (Z.數值(A[2]), Z.數值(B[2]))
        if 問U == 小:
            v, 式 = 份量.合計([份量.積([a, k])[0], b])
            目標 = 小
            說 = f'{X}：{EQ._分(a)} {大} × {EQ._分(k)} + {EQ._分(b)} {小} = {EQ._分(v)} {小}'
        else:
            v, _ = 份量.合計([a, 份量.除(b, k)[0]])
            目標 = 大
            說 = f'{X}：{EQ._分(a)} {大} + {EQ._分(b)} {小} ÷ {EQ._分(k)} = {EQ._分(v)} {大}'
        新 = EQ.呼('have', [A[0], 目標, EQ._分(v), A[3]])
        out = []
        for i, (raw, t, 尾) in enumerate(行):
            if i in (bi, ci):
                continue
            out.append(EQ._印(新) + 尾 if i == ai else raw)
        return (out, 說)
    return None

def 載入(R, 是保留):
    out = {}
    if not 開:
        return out
    for k, x in R.items():
        if 是保留(k):
            continue
        try:
            r = 合併([str(l) for l in x['卡']])
        except Exception:
            r = None
        if r:
            out[k] = (r[0], r[1])
    return out
