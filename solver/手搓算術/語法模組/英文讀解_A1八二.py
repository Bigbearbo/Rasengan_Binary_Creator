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
    return os.environ.get('A1八二', '0') != '0' and '--不要A1八二' not in sys.argv
N = '\\d+'
_字數 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'twelve': 12}
_數式 = N + '|' + '|'.join(_字數)
_一 = '(?:a|an|one|1)'
_動 = '(?:will |would |can |could |may )?(?:produce|produces|produced|make|makes|made|yield|yields|yielded|fill|fills|filled|weigh|weighs|weighed|equal|equals|equaled)'
_X = '(?P<X>[a-z]+(?: [a-z]+)?)'
_Y = '(?P<Y>[a-z]+)'
_率式 = [re.compile(f'(?i)^(?:(?:about|roughly|approximately|around) )?every (?P<n>{_數式}) {_X} {_動} {_一} {_Y}(?: of [a-z]+)?$'), re.compile(f"(?i)^(?:(?:[A-Za-z']+) (?:found|noticed|knew|learned|realized|knows|found out) that )?(?P<n>{_數式}) {_X} {_動} {_一} {_Y}(?: of [a-z]+)?$")]
_問擋 = re.compile('(?i)\\b(?:left|remain(?:s|ing)?|rest|each|per|average|mean|than|if|more|fewer|less|extra|only|first|last|most|least|percent)\\b|%|\\d')
_問式 = re.compile('(?i)^how many (?P<Y>[a-z]+)(?: of [a-z]+)? (?:will|would|does|did|can|could|do|are|is|were|was|has|have)\\b[^,?]*\\?$')

def _單(w):
    import 英文讀解_A1八十 as A
    return A._單(w)

def _複(w):
    import 英文讀解_A1八十 as A
    return A._複(w)

def _數值(s):
    s = s.lower()
    return int(s) if s.isdigit() else _字數.get(s)

def 算(q, 解):
    import 英文讀解_A1八十 as A
    s = A._正規(q)
    句們 = A._句(s)
    if len(句們) < 3:
        return None
    問 = 句們[-1].strip()
    陳 = 句們[:-1]
    候 = []
    for i, t in enumerate(陳):
        t = t.strip().rstrip('.!')
        for P in _率式:
            m = P.match(t)
            if m:
                候.append((i, m))
                break
    if len(候) != 1:
        return None
    位, m = 候[0]
    n率 = _數值(m.group('n'))
    X片 = m.group('X').lower()
    X頭 = _單(X片.split()[-1])
    Y = _單(m.group('Y'))
    if not n率 or n率 < 2 or Y == X頭 or (Y in X片.split()):
        return None
    if len(A._數們(陳[位])) != 1 and (not re.search('(?i)\\b(?:one|a|an|1)\\b', 陳[位])):
        return None
    mq = _問式.match(問)
    if not mq or _單(mq.group('Y')) != Y or _問擋.search(問):
        return None
    留 = [t for i, t in enumerate(陳) if i != 位]
    if any((re.search('(?i)\\b(?:' + re.escape(Y) + '|' + re.escape(_複(Y)) + ')\\b', t) for t in 留)):
        return None
    if not any((A._數們(t) for t in 留)):
        return None
    Xs = ' '.join(X片.split()[:-1] + [_複(X頭)]) if X片.split()[-1] == X頭 or _單(X片.split()[-1]) == X頭 else X片
    答們 = set()
    for 尾 in (f'How many {Xs} are there in total?', f'How many {Xs} are there in all?'):
        中.append(1)
        try:
            r = 解(' '.join(留 + [尾]))
        except Exception:
            r = None
        finally:
            中.pop()
        if r and r.get('status') == 'ok' and (not r.get('推測')):
            try:
                答們.add(Fraction(str(r['value'])))
            except Exception:
                return None
        else:
            return None
    if len(答們) != 1:
        return None
    n = 答們.pop()
    if n <= 0 or n.denominator != 1 or n % n率:
        return None
    值 = n / n率
    return (值, f'反向率提出：{n率} {X片}＝1 {Y}；{X片} 件數 {n} ÷ {n率}＝{值}')

def 解(q, 讀):
    if 中:
        return None
    try:
        x = 算(q, 讀)
    except Exception:
        return None
    if not x:
        return None
    v, 說 = x
    值 = int(v)
    return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '過程': [f'（A1八二 {說}）', f'答：{值}']}
if __name__ == '__main__':
    import 英文讀解
    for q in sys.argv[1:]:
        if not q.startswith('--'):
            print(解(q, 英文讀解.解))
