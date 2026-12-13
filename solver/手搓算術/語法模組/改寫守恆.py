# -*- coding: utf-8 -*-
import re
from collections import Counter
from fractions import Fraction
import 數詞 as _數詞表
數字字 = {**_數詞表.一到(12), 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100, 'dozen': 12}
_字re = re.compile('\\b(?:' + '|'.join(sorted(數字字, key=len, reverse=True)) + ')\\b', re.I)
_數re = re.compile('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?![\\w])')
_分配re = re.compile('\\b(?:each|every|both|apiece|per|a piece)\\b', re.I)
_可疊 = {'had', 'that', 'very', 'really', 'many', 'much', 'far', 'so', 'bye', 'ha', 'no', 'go'}

def 數們(s):
    out = []
    for m in _數re.finditer(s or ''):
        try:
            out.append(Fraction(m.group(0).replace(',', '')))
        except (ValueError, ZeroDivisionError):
            pass
    out += [Fraction(數字字[m.group(0).lower()]) for m in _字re.finditer(s or '')]
    return out

def 相鄰重複(s, 原=None):

    def 對們(t):
        ws = [(m.group(0).lower(), m.start()) for m in re.finditer('[A-Za-z]+', t or '')]
        return [(a, p) for (a, p), (b, _q) in zip(ws, ws[1:]) if a == b and a not in _可疊]
    新 = 對們(s)
    if 原 is None:
        return 新
    舊 = Counter((w for w, _ in 對們(原)))
    out = []
    for w, p in 新:
        if 舊[w] > 0:
            舊[w] -= 1
        else:
            out.append((w, p))
    return out

def 數字守恆(舊, 新, 用=(), 算出=(), 容乘=None, 容常數=()):
    a, b = (Counter(數們(舊)), Counter(數們(新)))
    用c = Counter((Fraction(x) for x in 用))
    算c = Counter((Fraction(x) for x in 算出)) + Counter((Fraction(x) for x in 容常數))
    if 容乘 is None:
        容乘 = bool(_分配re.search(舊 or ''))
    無源 = [x for x in 用c if a[x] == 0 and 算c[x] == 0]
    if 無源:
        return (False, '算式用了原文沒有的數 ' + '、'.join((str(x) for x in sorted(無源))))
    期 = a.copy()
    for x, n in 用c.items():
        期[x] -= min(n, 期[x])
    缺, 多 = ([], [])
    for x in set(a) | set(b) | set(算c):
        有 = b[x]
        下 = 期[x]
        上 = a[x] + 算c[x]
        if 有 < 下:
            缺.append(x)
        elif 有 > 上 and (not (容乘 and a[x] > 0)):
            多.append(x)
    if 缺 or 多:
        f = lambda xs: '、'.join((str(x) for x in sorted(xs)))
        return (False, ('丟了數 ' + f(缺) if 缺 else '') + ('；' if 缺 and 多 else '') + ('冒出沒出處的數 ' + f(多) if 多 else ''))
    return (True, '')
名詞守恆開 = True
_停名 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'our', 'your', 'of', 'from', 'in', 'on', 'at', 'to', 'for', 'with', 'by', 'and', 'or', 'but', 'then', 'that', 'which', 'who', 'he', 'she', 'they', 'it', 'we', 'i', 'is', 'was', 'were', 'are', 'be', 'has', 'have', 'had', 'each', 'every', 'per', 'as', 'than', 'so', 'if', 'when', 'while', 'after', 'before', 'do', 'does', 'did', 'will', 'can', 'how', 'what', 'many', 'much', 'left', 'away', 'off', 'out', 'up', 'down', 'more', 'less', 'all', 'not', 'also', 'only'}
_虛前 = {'more', 'new', 'extra', 'other', 'additional', 'different', 'total', 'whole', 'full', 'another', 'such'}

def _詞幹(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith('es') and len(w) > 4 and (w[-3] in 'sxz'):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def 數後名詞們(s):
    out = []
    s = s or ''
    for m in list(_數re.finditer(s)) + list(_字re.finditer(s)):
        前 = s[max(0, m.start() - 1):m.start()]
        後 = s[m.end():]
        if 前 == '$' or re.match('\\s*(?:%|percent)', 後):
            continue
        try:
            v = Fraction(m.group(0).replace(',', '')) if m.group(0)[0].isdigit() else Fraction(數字字[m.group(0).lower()])
        except (ValueError, ZeroDivisionError, KeyError):
            continue
        詞 = []
        for w in re.finditer('\\s+([A-Za-z]+)|(.)', 後):
            if not w.group(1):
                break
            x = w.group(1)
            if not 詞 and x.lower() in _虛前:
                continue
            if x.lower() in _停名 or (x[0].isupper() and (not 詞)):
                break
            if 詞 and re.search('(?:ing|ed)$', x.lower()):
                break
            詞.append(x)
            if len(詞) >= 3:
                break
        if 詞:
            out.append((v, _詞幹(詞[-1])))
    return out

def 名詞守恆(舊, 新, 用=()):
    用s = {Fraction(x) for x in 用}
    新詞 = {_詞幹(w) for w in re.findall('[A-Za-z]+', 新 or '')}
    丟 = []
    for v, n in 數後名詞們(舊):
        if v in 用s or n in 新詞 or n in 丟:
            continue
        丟.append(n)
    if 丟:
        return (False, '名詞掉了「' + '、'.join(丟) + '」')
    return (True, '')

def 檢查(舊, 新, 用=(), 算出=(), 容乘=None, 容常數=()):
    重 = 相鄰重複(新, 舊)
    if 重:
        return (False, '相鄰重複詞「' + ' '.join([重[0][0]] * 2) + '」')
    ok, 因 = 數字守恆(舊, 新, 用, 算出, 容乘, 容常數)
    if ok and 名詞守恆開:
        return 名詞守恆(舊, 新, 用)
    return (ok, 因)
if __name__ == '__main__':
    for 舊, 新, 用, 算 in [('He spent his money on 3 toys.', 'He spent his money money on 3 toys.', (), ()), ('Ann and Bo each have 5 apples.', 'Ann has 5 apples. Bo has 5 apples.', (), ()), ('He has 28 marbles in 4 bags. He gives one bag away.', 'He has 28 marbles in 4 bags. He gives 7 marbles away.', (1,), (7,)), ('He has 28 marbles in 4 bags.', 'He has 28 marbles in 5 bags.', (), ())]:
        print(檢查(舊, 新, 用, 算), '｜', 新)
