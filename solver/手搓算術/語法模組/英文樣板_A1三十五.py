# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
import 規則語言 as _R
import 數詞 as _數詞表
_個 = {**_數詞表.一到(9)}
_十 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
_單 = {'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'hundred': 100}
_分母詞 = '(?:half|halves|third|thirds|quarter|quarters|fourth|fourths|fifth|fifths)'
N = '(\\d+(?:\\.\\d+)?)'
_月 = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']

def _開(x):
    return '--不要A1三十五樣板' not in sys.argv and f'--不要A1三十五{x}' not in sys.argv

def _ok(v, 過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程) + [f'答：{v}']}
_正規快取 = {}

def 正規(q):
    if isinstance(q, str) and os.environ.get('A1三十五正規快取') != '0':
        s = _正規快取.get(q)
        if s is None:
            if len(_正規快取) > 20000:
                _正規快取.clear()
            s = _正規快取[q] = _正規0(q)
        return s
    return _正規0(q)

def _正規0(q):
    s = re.sub('\\s+', ' ', q.strip()).replace('’', "'").replace('“', '"').replace('”', '"')
    s = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', s)

    def 複(m):
        t, u = (m.group(1).lower(), m.group(2))
        return str(_十[t] + (_個[u.lower()] if u else 0))
    s = re.sub(f"(?i)\\b({'|'.join(_十)})(?:-({'|'.join(_個)}))?\\b(?![- ]{_分母詞})", 複, s)
    s = re.sub('(?i)(?<!\\bin )(?<!\\bfor )(?<!\\bper )(?<!\\bof )(?<!\\bthan )\\bone day\\b', lambda m: m.group(0)[0] + '\x00' + m.group(0)[1:], s)
    s = re.sub(f"(?i)\\b({'|'.join(list(_個) + list(_單))})\\b(?![- ]{_分母詞}|-)", lambda m: str({**_個, **_單}[m.group(1).lower()]), s)
    return s.replace('\x00', '')

def _數(s):
    return re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w.]*\\d)', s)

def _F(x):
    return Fraction(x)
_K詞 = {'half': Fraction(1, 2), 'a half': Fraction(1, 2), 'one-half': Fraction(1, 2), 'one half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one-third': Fraction(1, 3), 'one third': Fraction(1, 3), 'two-thirds': Fraction(2, 3), 'two thirds': Fraction(2, 3), 'a quarter': Fraction(1, 4), 'one-quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'one-fourth': Fraction(1, 4), 'one fourth': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'three-quarters': Fraction(3, 4), 'three quarters': Fraction(3, 4), 'three-fourths': Fraction(3, 4), 'a fifth': Fraction(1, 5), 'one-fifth': Fraction(1, 5), **{w: Fraction(v) for w, v in _R.值('運算·倍·字', '倍', 位置='倍數.A1三十五.K詞').items()}}
_KRX = '(?:' + '|'.join(sorted((re.escape(k) for k in _K詞), key=len, reverse=True)) + '|\\d+/\\d+|\\d+(?:\\.\\d+)? ?(?:%|percent)|\\d+(?:\\.\\d+)? times)'

def _K(s):
    s = s.lower().strip()
    if s in _K詞:
        return _K詞[s]
    m = re.fullmatch('(\\d+)/(\\d+)', s)
    if m:
        return Fraction(int(m.group(1)), int(m.group(2)))
    m = re.fullmatch('(\\d+(?:\\.\\d+)?) ?(?:%|percent)', s)
    if m:
        return Fraction(m.group(1)) / 100
    m = re.fullmatch('(\\d+(?:\\.\\d+)?) times', s)
    if m:
        return Fraction(m.group(1))
    return None

def _K數(s):
    return len(_數(s))
from 英文樣板_A1三十一 import _單數
import 題文正規

def _同(a, b):
    return _單數(a) == _單數(b)

def _句(s):
    return [x.strip() for x in 題文正規.切句(s, '舊稱謂前瞻錢數括號') if x.strip()]

def 單位換算(q):
    if not _開('單位換算'):
        return None
    s = 正規(q)
    m = re.search('(?:\\b[Ii]f |(?:^|[.?!] ))(?:1|[Oo]ne|[Aa]n?) ([a-z]+) (?:is|equals|is equal to) (\\d+(?:\\.\\d+)?) ([a-z]+)\\b', s)
    if not m or re.search('(?i)\\bneed(?:ed|s)?\\b', s):
        return None
    u1, n, u2 = (m.group(1), _F(m.group(2)), m.group(3))
    if n == 0:
        return None
    餘 = s[:m.start()] + ' ' + s[m.end():]
    if len(_數(餘)) != 1:
        return None
    mm = re.search('(?<![\\w.])(\\d+(?:\\.\\d+)?) ([a-z]+)\\b', 餘)
    if not mm:
        return None
    v, u = (_F(mm.group(1)), mm.group(2))
    import 英文樣板_A1四十五 as A45
    uq, _排, _ = A45.所求單位(s, 後='\\b[^?]*\\?$')
    if not uq:
        return None
    if _同(u, u2) and _同(uq, u1):
        r = v / n
    elif _同(u, u1) and _同(uq, u2):
        r = v * n
    else:
        return None
    return _ok(r, [f'短句：1 {u1} ＝ {n} {u2}', f'短句：量 ＝ {v} {u}', f'所求：換成 {uq}'])
_不規則 = {'fell': 'fall', 'got': 'get', 'became': 'become', 'caught': 'catch', 'went': 'go', 'took': 'take', 'ate': 'eat', 'came': 'come', 'left': 'leave', 'won': 'win', 'ran': 'run', 'drank': 'drink', 'bought': 'buy', 'made': 'make'}

def _原形(w):
    w = w.lower()
    if w in _不規則:
        return _不規則[w]
    if w.endswith('ied'):
        return w[:-3] + 'y'
    if w.endswith('ed'):
        return w[:-2] if not w.endswith('eed') else w
    return w
_用 = '(?:spends|spent|gives|gave|uses|used|donates|donated|loses|lost|eats|ate|pays|paid|sends|sent|saves|saved)'
_時長 = {'half-hour': 30, 'half hour': 30, 'hour-long': 60, 'one-hour': 60, '1-hour': 60, 'hour': 60}
_名 = '[A-Z][A-Za-z]+'

def _扣其餘名字(s, 句, 問):
    mT = re.fullmatch('(?i)(\\d+) ([a-z]+) (?:were|was) [a-z]+\\.', 句[0]) or re.fullmatch(f'{_名} (?:has|had) (\\d+) ([a-z]+)\\.', 句[0])
    if not mT:
        return None
    T, X = (_F(mT.group(1)), mT.group(2))
    值 = {}
    rest = None
    k數 = 0
    m1n = 0
    for st in 句[1:-1]:
        m1 = re.fullmatch(f'({_名}) [a-z]+(?: up)? (\\d+) ([a-z]+)\\.', st)
        m2 = re.fullmatch(f'({_名}) [a-z]+(?: up)? ({_KRX}) as many (?:times as many )?(?:([a-z]+) )?as ({_名})\\.', st)
        m3 = re.fullmatch(f'({_名}) [a-z]+(?: up)? the rest(?: of the ([a-z]+))?\\.', st)
        if m1 and _同(m1.group(3), X) and (m1.group(1) not in 值):
            值[m1.group(1)] = _F(m1.group(2))
            m1n += 1
        elif m2 and (not m2.group(3) or _同(m2.group(3), X)) and (m2.group(4) in 值) and (_K(m2.group(2)) is not None) and (m2.group(1) not in 值):
            值[m2.group(1)] = 值[m2.group(4)] * _K(m2.group(2))
            k數 += _K數(m2.group(2))
        elif m3 and (not m3.group(2) or _同(m3.group(2), X)) and (rest is None):
            rest = m3.group(1)
        else:
            return None
    if rest is None or not 值 or rest in 值:
        return None
    mq = re.fullmatch(f'How many ([a-z]+) did {rest} [a-z]+(?: up)?\\?', 問)
    if not mq or not _同(mq.group(1), X):
        return None
    if len(_數(s)) != 1 + m1n + k數:
        return None
    v = T - sum(值.values())
    if v < 0 or v.denominator != 1:
        return None
    return _ok(v, [f'短句：總數＝{T} {X}'] + [f'短句：{k}＝{x}' for k, x in 值.items()] + [f'所求：{rest}＝the rest＝總−Σ'])

def _扣其餘顏色(s, 句, 問):
    mT = re.fullmatch('(?i)(?:[A-Z][a-z]+) (?:has|had|have) (\\d+) ([a-z]+)\\.', 句[0])
    if not mT or len(句) != 3:
        return None
    T, X = (_F(mT.group(1)), mT.group(2))
    m2 = re.fullmatch(f'There (?:are|were) ({_KRX}) as many ([a-z]+) {X} as ([a-z]+),? (?:while|and) the rest (?:are|were) ([a-z]+)\\.', 句[1])
    if not m2:
        return None
    k = _K(m2.group(1))
    A, B, C = (m2.group(2), m2.group(3), m2.group(4))
    mq = re.fullmatch(f'If there (?:are|were) (\\d+) {B} {X}, how many {C} {X} (?:are|were) there\\?', 問)
    if not mq or k is None:
        return None
    if len(_數(s)) != 2 + _K數(m2.group(1)):
        return None
    b = _F(mq.group(1))
    v = T - b - k * b
    if v < 0 or v.denominator != 1:
        return None
    return _ok(v, [f'短句：{X} 總數＝{T}', f'短句：{B}＝{b}', f'短句：{A}＝{k}×{B}＝{k * b}', f'所求：{C}＝the rest＝{T}−{b}−{k * b}'])
_停 = {'the', 'a', 'an', 'of', 'at', 'in', 'that', 'there', 'are', 'is', 'has', 'have', 'had', 'if', 'how', 'many', 'much', 'she', 'he', 'they', 'number', 'amount', 'did', 'does', 'do', 'buy', 'bought', 'were', 'was', 'than', 'more', 'fewer', 'less', 'times'}

def _詞(t):
    return {_單數(w) for w in re.findall('[A-Za-z]+', t) if w.lower() not in _停}

def _常():
    路 = __import__('os').path.dirname(__file__)
    sys.path[:] = [路, *(p for p in sys.path if p != 路)]
    from 常識 import 常識預設 as D
    from 常識 import 集合 as S
    return (D, S)

def 和差(q):
    if not _開('和差'):
        return None
    s = 正規(q)
    mt = re.search('(?i)\\b(?:received|got|has|have|had|took in|adopted|bought|collected)(?: their| its| his| her)?(?: first)? (\\d+) ([a-z]+)\\.', s)
    mr = re.search('(?i)\\b(?:got|have|has|had|received|took in|adopted|bought|collected) (\\d+) (more|fewer) ([a-z]+) than ([a-z]+)\\.', s)
    mq = re.search('(?i)\\bhow many ([a-z]+) did (?:they|he|she|it|[A-Z][a-z]+) [a-z]+(?: in)?\\?$', s)
    if not (mt and mr and mq) or len(_數(s)) != 2:
        return None
    D, S = _常()
    X, A, B = (_單數(mt.group(2)), _單數(mr.group(3)), _單數(mr.group(4)))
    if A == B or not all(((S.屬於(y, X) or {}).get('值') == 1 for y in (A, B))):
        return None
    T, n = (_F(mt.group(1)), _F(mr.group(1)) * (1 if mr.group(2).lower() == 'more' else -1))
    Q = _單數(mq.group(1))
    if Q == A:
        v = (T + n) / 2
    elif Q == B:
        v = (T - n) / 2
    else:
        return None
    if v < 0 or v.denominator != 1:
        return None
    return _ok(v, [f'短句：{A}＋{B}＝{T}（{A}、{B} ⊂ {X}，集合.屬於）', f"短句：{A}＝{B}{('+' if n > 0 else '−')}{abs(n)}", f'所求：{Q}'])
_序數 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5}
族們 = (('單位換算', 單位換算),)
觸發詞 = {'每時賺': {'it takes '}, '兩類移出': {' and '}, '折扣單價': {' discount on e'}, '平分': {'equally', 'evenly', 'split'}}

def 試(q):
    if '--不要A1三十五樣板' in sys.argv:
        return None
    for 名, f in 族們:
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
