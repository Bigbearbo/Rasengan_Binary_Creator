# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
中 = []

def 開():
    return os.environ.get('A1八十', '0') != '0' and '--不要A1八十' not in sys.argv
N = '\\d+(?:\\.\\d+)?'

def _單(w):
    w = (w or '').lower().strip()
    if w in ('mb', 'gb', 'kb', 'kg', 'g', 'ml', 'km', 'lb', 'oz', 'cm', 'mm', 'm'):
        return w
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|sses|xes|oes)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def _複(w):
    w = w.lower()
    if w in ('mb', 'gb', 'kb', 'kg', 'g', 'ml', 'km', 'lb', 'oz', 'cm', 'mm', 'm', 'fish', 'sheep', 'deer'):
        return w
    if re.search('(?:ch|sh|ss|x)$', w) or w in ('potato', 'tomato', 'mango', 'hero', 'echo'):
        return w + 'es'
    if re.search('[^aeiou]y$', w):
        return w[:-1] + 'ies'
    if re.match('^[a-z]{3,}$', w):
        try:
            import importlib.util
            K = sys.modules.get('語法模組_語形構詞')
            if K is None:
                spec = importlib.util.spec_from_file_location('語法模組_語形構詞', os.path.join(os.path.dirname(os.path.abspath(__file__)), '語形', '構詞.py'))
                K = importlib.util.module_from_spec(spec)
                sys.modules['語法模組_語形構詞'] = K
                spec.loader.exec_module(K)
            if K.開():
                return K.複數(w)
        except Exception:
            pass
    return w + 's'
from 英文讀解_A1七九 import _正規, _句

def _數們(s):
    import 英文讀解_A1七九 as A79
    return A79._數們(s)
_時 = ('second', 'minute', 'hour', 'day', 'week', 'month', 'year')
_錢問 = re.compile('(?i)\\b(?:money|cost|costs|spend|spent|pay|paid|value|worth|dollars?|earn|earned|make|made|charge|price|budget|owe)\\b')
_合記 = re.compile('(?i)\\b(?:total|altogether|in all|all|together|combined|entire|whole|both|the three|the two)\\b')
_剩記 = re.compile('(?i)\\b(?:remaining|left|rest|remain)\\b')
_形擋 = {'more', 'fewer', 'less', 'additional', 'extra', 'new', 'of', 'than', 'as', 'many', 'the', 'a', 'an', 'same', 'other', 'another'}
_X = '([a-z]+(?: [a-z]+)?)'
_率式 = [re.compile('(?i)^(?:knowing that |if )?each ' + _X + '(?: of [a-z]+)? (?:has|have|had|contains?|contained|holds?|held|takes?|took|costs?|cost|weighs?|weighed|uses?|used|needs?|needed|requires?|is worth|was worth|is|was)(?: a size of| a weight of| a capacity of| a length of)? (\\$?)(' + N + ')(?: ([a-z]+))?\\b'), re.compile('(?i)^(?:knowing that |if )?(?:a|an|one) ' + _X + '(?: of [a-z]+)? (?:has|contains|holds|takes|costs|weighs|uses|needs|requires|is worth|sells for|is sold for) (\\$?)(' + N + ')(?: ([a-z]+))?\\b'), re.compile('(?i)^(?:if |knowing that )?(?:he|she|they|[A-Z][a-z]+) (?:puts?|put|places?|uses?|needs?|adds?) (\\$?)(' + N + ') ([a-z]+) (?:on|in|for|into) each ' + _X + '$')]

def _率(子):
    s = 子.strip().rstrip('.!')
    if len(_數們(s)) != 1:
        return None
    for i, P in enumerate(_率式):
        m = P.match(s)
        if not m:
            continue
        if i < 2:
            X片, 錢, v, U = (m.group(1), m.group(2), m.group(3), m.group(4))
            if i == 0 and m.end() < len(s) and (not re.match('(?i)^(?: of [a-z]+)?(?: to [a-z]+.*| each)?$', s[m.end():])):
                return None
            if i == 1 and m.end() < len(s) and (not re.match('(?i)^(?: of [a-z]+)?(?: to [a-z]+.*| each)?$', s[m.end():])):
                return None
        else:
            錢, v, U, X片 = (m.group(1), m.group(2), m.group(3), m.group(4))
        if 錢:
            U = '$'
        elif not U:
            return None
        X頭 = _單(X片.split()[-1])
        if U != '$' and _單(U) == X頭:
            return None
        return (X頭, X片.lower(), U if U == '$' else _單(U), Fraction(v))
    return None

def _問U(問, U, X):
    q = 問.lower()
    if re.search('\\bhow many ' + re.escape(X) + '|\\bhow many ' + re.escape(_複(X)) + '\\b', q):
        return False
    if U == '$':
        return bool(re.search("\\bhow much\\b|\\bcalculate\\b|\\bwhat is\\b|\\bwhat's\\b|\\bfind\\b", q)) and bool(_錢問.search(q))
    us = {U, _複(U)}
    if U in _時:
        return any((re.search('\\b' + u + '\\b', q) for u in us)) or bool(re.search('\\bhow long\\b|\\btime\\b', q))
    return any((re.search('\\b' + re.escape(u) + '\\b', q) for u in us))

def _守數(文, X):
    xs = {X, _複(X)}
    for m in re.finditer('(?<![\\w.])\\$?(' + N + ')(?![\\w.]*\\d)', 文):
        if 文[max(0, m.start() - 1):m.start()] == '$':
            return False
        後 = re.findall('[A-Za-z]+', 文[m.end():m.end() + 40])[:4]
        後 = [w.lower() for w in 後]
        if 後[:3] == ['times', 'as', 'many'] or 後[:3] == ['times', 'as', 'much']:
            if os.environ.get('A1九七_量句', '1') != '0':
                continue
        ok = False
        for j, w in enumerate(後[:4]):
            if w in xs or _單(w) == X:
                ok = all((z in _形擋 for z in 後[:j]))
                break
        if not ok:
            return False
    return True

def _拆問句(問):
    m = re.match('(?i)^(.*?),\\s*((?:how|what|calculate|find|determine)\\b.*)$', 問)
    if m:
        return (m.group(1).strip(), m.group(2).strip())
    return ('', 問.strip())

def 算(q, 解):
    s = _正規(q)
    句們 = _句(s)
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    前, 問部 = _拆問句(問)
    if not 問.endswith('?') and (not re.match('(?i)^(?:calculate|find|determine|what)\\b', 問部)):
        return None
    陳 = 句們[:-1]
    候 = []
    for i, t in enumerate(陳):
        r = _率(t)
        if r:
            候.append((i, r))
    if 前:
        r = _率(前)
        if r:
            候.append(('前', r))
    if len(候) != 1:
        return None
    位, (X, X片, U, v) = 候[0]
    if not _問U(問部, U, X):
        return None
    if re.search('(?i)\\b(?:average|mean|median|per|each|ratio|rate)\\b', 問部):
        return None
    _子集 = bool(re.search('(?i)\\b(?:on (?:mon|tues|wednes|thurs|fri|satur|sun)day|in the (?:morning|afternoon|evening)|at night|yesterday|today|last (?:week|month|year|night))\\b', 問部))
    留 = [t for i, t in enumerate(陳) if i != 位]
    留前 = '' if 位 == '前' else 前
    if 留前 and _數們(留前) and (not _守數(留前, X)):
        return None
    if not all((_守數(t, X) for t in 留 if _數們(t))):
        return None
    if U != '$' and os.environ.get('英文讀解_六四', '1') != '0':
        _容 = '(?i)\\b(?:' + re.escape(X) + '|' + re.escape(_複(X)) + ') of (?:' + re.escape(U) + '|' + re.escape(_複(U)) + ')\\b'
        _量 = '(?i)\\d|\\b(?:half|third|quarter|fourth|fifth|sixth|eighth|tenth|percent|twice|double|triple)s?\\b'
        if any((re.search(_量, t) and re.search('(?i)\\b(?:' + re.escape(U) + '|' + re.escape(_複(U)) + ')\\b', re.sub(_容, X, t)) for t in 留 + [留前])):
            return None
    if not any((_數們(t) for t in 留 + [留前])):
        return None
    Xs = _複(X)
    剩 = bool(_剩記.search(問部)) or (位 != '前' and bool(_剩記.search(陳[位]))) or (位 == '前' and bool(_剩記.search(前)))
    合 = (bool(_合記.search(問部)) or bool(re.search('(?i)\\bthe (?:new |remaining )?' + re.escape(Xs) + '\\b', 問部))) and (not _子集)
    問們 = []
    if 剩:
        問們.append(f'how many {Xs} are left?')
    elif 合:
        問們.append(f'how many {Xs} are there in total?')
    m = re.match('(?i)^how many ([a-z]+(?: of [a-z]+)?) (.*\\?)$', 問部)
    if m and U != '$' and (_單(m.group(1).split()[0]) == U):
        問們.append(f'how many {Xs} {m.group(2)}')
    if not 問們:
        return None
    文們 = [留]
    _量詞 = '(?i)\\b(?:twice|thrice|double|triple|half|times|as (?:many|much)|same (?:number|amount))\\b'
    無數 = [t for t in 留 if _數們(t) or re.search('(?i)\\b' + re.escape(X) + '|' + re.escape(Xs) + '\\b', t) or (os.environ.get('A1九七_量句', '1') != '0' and re.search(_量詞, t))]
    if 無數 != 留:
        文們.append(無數)
    答們 = set()
    for 文 in 文們:
        for qq in 問們:
            尾 = 留前 + ', ' + qq if 留前 else qq[0].upper() + qq[1:]
            子 = ' '.join(文 + [尾])
            中.append(1)
            try:
                r = 解(子)
            except Exception:
                r = None
            finally:
                中.pop()
            if r and r.get('status') == 'ok' and (not r.get('推測')):
                try:
                    答們.add(Fraction(str(r['value'])))
                except Exception:
                    return None
    if len(答們) != 1:
        return None
    n = 答們.pop()
    if n <= 0 or n.denominator != 1:
        return None
    值 = v * n
    說 = f"率提出：每 {X} {v}{('' if U == '$' else ' ' + U)} × {X} 件數 {n}＝{值}"
    return (值, 說)

def _收(v, 說):
    值 = int(v) if v.denominator == 1 else float(v)
    return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '過程': [f'（A1八十 {說}）', f'答：{值}']}
_分字 = '\\d+/\\d+|half|a half|one half|a third|one third|a quarter|one quarter|a fourth|a fifth|two thirds|three quarters'
_補述式 = re.compile('(?i)\\b(' + _分字 + ') of (his|her|their|its) ([a-z]+) ((?:to|on|for|into) [^,.;?]+?),? and (' + _分字 + ') ((?:to|on|for|into) )')

def 補述開():
    return os.environ.get('A1八十分數補述', '1') != '0' and '--不要A1八十分數補述' not in sys.argv

def 補述(q, 讀):
    s = _正規(q)
    m = _補述式.search(s)
    if not m or len(_補述式.findall(s)) != 1:
        return None
    新 = s[:m.start(5)] + f'{m.group(5)} of {m.group(2)} {m.group(3)} {m.group(6)}' + s[m.end():]
    中.append(1)
    try:
        r = 讀(新)
    except Exception:
        r = None
    finally:
        中.pop()
    if r and r.get('status') == 'ok' and (not r.get('推測')):
        r = dict(r)
        r['過程'] = [f'（A1八十 分數省略補述：{m.group(5)} → {m.group(5)} of {m.group(2)} {m.group(3)}）'] + list(r.get('過程', []))
        return (r, 新)
    return None

def 解(q, 讀):
    if 中:
        return None
    if 補述開():
        try:
            x = 補述(q, 讀)
        except Exception:
            x = None
        if x:
            return x[0]
    try:
        x = 算(q, 讀)
    except Exception:
        return None
    return _收(*x) if x else None
if __name__ == '__main__':
    import 英文讀解
    for q in sys.argv[1:]:
        if not q.startswith('--'):
            print(_正規(q))
            print(解(q, 英文讀解.解))
