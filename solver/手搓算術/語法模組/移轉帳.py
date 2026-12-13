# -*- coding: utf-8 -*-
import json
import os
import re
from fractions import Fraction
import 字組 as _字
_HERE = os.path.dirname(os.path.abspath(__file__))
_數詞 = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'both': 2}
_N = '(\\d[\\d,]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'
_性快 = []
_修飾 = '(?:(?:more|different|other|extra|new|old|small|big|large|little|glass|shiny|red|blue|green|yellow|white|black|spare|loose|empty|full|whole|wooden|plastic|paper|colored|colorful)\\s+)*'

def _數(s):
    s = s.lower()
    return Fraction(_數詞[s]) if s in _數詞 else Fraction(s.replace(',', ''))

def _單(w):
    w = w.lower().strip()
    for 尾, 換 in (('ies', 'y'), ('ches', 'ch'), ('shes', 'sh'), ('sses', 'ss'), ('xes', 'x'), ('s', '')):
        if w.endswith(尾) and len(w) > len(尾) + 1:
            return w[:-len(尾)] + 換
    return w

def _串(x):
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'

def _性別表(名):
    if not _性快:
        try:
            d = json.load(open(os.path.join(_HERE, '知識庫', '人名性別.json'), encoding='utf-8'))
            _性快.append(({x: 'f' for x in d.get('女名', [])}, {x: 'm' for x in d.get('男名', [])}))
        except Exception:
            _性快.append(({}, {}))
    f, m = _性快[0]
    n = 名.lower()
    return 'f' if n in f and n not in m else 'm' if n in m and n not in f else None

def _樹字():
    d = os.path.join(_HERE, '造表線')
    if d not in __import__('sys').path:
        __import__('sys').path.append(d)
    import 字表
    try:
        import 動向字典
    except Exception:
        動向字典 = None
    return (字表, 動向字典)

def _方向(v):
    try:
        字表, 動向 = _樹字()
    except Exception:
        return None
    v = v.lower()
    if v in 字表.給 or v in set(_字.字('給動詞')):
        return '給'
    d = 字表.向(v)
    if d:
        return d
    if 動向 is not None:
        try:
            d, _ = 動向.查(字表._原形(v))
            return d
        except Exception:
            return None
    return None

def _持有字():
    try:
        字表, _ = _樹字()
        return [w for w in 字表.起 if w in ('had', 'has', 'have', 'held', 'holds', 'hold', 'owned', 'owns', 'own')] + ['owned', 'owns']
    except Exception:
        return ['had', 'has', 'have', 'owned', 'owns']

class _讀:

    def __init__(s):
        s.人 = []
        s.性 = {}
        s.物 = []
        s.群 = {}
        s.行 = []
        s.t = 0
        s.末主 = None
        s.說 = []

    def 人名(s, w):
        w = w.strip()
        if w not in s.人:
            s.人.append(w)
            g = _性別表(w)
            if g:
                s.性[w] = g
        return w

    def 代(s, p, 排除=None):
        p = p.lower()
        if p in ('they', 'them', 'their'):
            return None
        要 = 'f' if p in ('she', 'her') else 'm' if p in ('he', 'him', 'his') else None
        if 要 is None:
            return None
        候 = [x for x in s.人 if x != 排除 and s.性.get(x) in (要, None) and (not any((s.性.get(y) == 要 for y in s.人 if y != x and y != 排除 and (s.性.get(x) is None))))]
        候 = [x for x in 候 if s.性.get(x) == 要] or 候
        if len(候) == 1:
            s.性.setdefault(候[0], 要)
            return 候[0]
        if p in ('she', 'he') and s.末主 in 候:
            s.性.setdefault(s.末主, 要)
            return s.末主
        return None

    def 主(s, w, 排除=None):
        if w.lower() in ('he', 'she', 'him', 'her'):
            return s.代(w, 排除)
        if re.fullmatch('[A-Z][a-z]+', w) and w.lower() not in ('they', 'then', 'later', 'the'):
            return s.人名(w)
        return None

    def 物名(s, 片, 可空=True):
        片 = (片 or '').strip()
        if 片.lower() in ('more', 'other', 'others', 'extra'):
            片 = ''
        if not 片:
            return s.物[-1] if 可空 and len(s.物) == 1 else None
        片 = re.sub(' of (?:[a-z]+ )?[a-z]+$', '', 片)
        m = re.fullmatch(_修飾 + '([a-z][a-z\\-]*)', 片.lower())
        if not m or m.group(1) in ('more', 'fewer', 'less'):
            return None
        k = _單(m.group(1))
        if k not in s.物:
            s.物.append(k)
        return k

    def 群名(s, 片):
        片 = 片.strip().lower()
        m = re.fullmatch('(?:each of (?:the |her |his |their )?|the )?' + _N + ' ([a-z]+)', 片)
        if m:
            s.群[_單(m.group(2))] = _數(m.group(1))
            return (_單(m.group(2)), _數(m.group(1)))
        m = re.fullmatch('(?:every|each) ([a-z]+)', 片)
        if m and _單(m.group(1)) in s.群:
            return (_單(m.group(1)), s.群[_單(m.group(1))])
        if 片 in ('both of them', 'both'):
            return ('兩人', Fraction(2)) if len(s.人) == 2 else (None, None)
        return (None, None)

    def 寫(s, L):
        s.行.append(L)

    def 子句(s, c):
        c = re.sub('^(?:then|later|afterward|afterwards|after that|next|now)\\s*,?\\s*', '', c.strip(), flags=re.I)
        c = re.sub("\\s+(?:that|which) (?:he|she|they|[A-Z][a-z]+) (?:put|placed|added|dropped|kept|stored) (?:in|into) (?:the|her|his|their|[A-Z][a-z]+'s) [a-z]+$", '', c)
        c = re.sub('\\s+(?:later|then|too|also)$', '', c)
        持 = '(?:' + '|'.join(sorted(_持有字(), key=len, reverse=True)) + ')'
        m = re.fullmatch('(?:There (?:are|were) ' + _N + ' ([a-z]+)\\.?)', c)
        if m:
            s.群[_單(m.group(2))] = _數(m.group(1))
            return True
        m = re.fullmatch('([A-Z][a-z]+|[Hh]e|[Ss]he) ' + 持 + ' ' + _N + ' (' + _修飾 + "[a-z\\-]+(?: of [a-z]+(?: [a-z]+)?)?)(?: in (?:a|an|the|her|his|[A-Z][a-z]+'s) [a-z]+)?", c)
        if m:
            人 = s.主(m.group(1))
            if re.search('\\b(?:more|fewer|less)\\b', m.group(3)):
                return False
            o = s.物名(m.group(3), False)
            if not 人 or not o:
                return False
            s.末主 = 人
            s.寫(f't0 量({{{人}}}, {{{o}}}, {_串(_數(m.group(2)))})')
            s.說.append(f'{人} 有 {_串(_數(m.group(2)))} {o}')
            return True
        r = 讀句(c)
        if not r or r['主'] in ('They', 'they'):
            return False
        n = _數(r['量'])
        if r['型'] == '取自':
            收方 = s.主(r['主'])
            給方 = s.主(r['對'], 排除=收方) if 收方 else None
            o = s.物名(r['物'])
            if not 收方 or not 給方 or (not o) or (收方 == 給方):
                return False
            s.t += 1
            s.寫(f't{s.t} 移轉({{{給方}}} -> {{{收方}}}, {{{o}}}, {_串(n)})')
            s.說.append(f'{給方} → {收方} {_串(n)} {o}（取自）')
            s.末主 = 收方
            return True
        給方 = s.主(r['主'])
        o = s.物名(r['物']) if 給方 else None
        if not 給方 or not o:
            return False
        s.t += 1
        if r['集合']:
            g, k = s.群名(r['對'])
            if not g or k is None:
                return False
            s.寫(f't{s.t} 重複({_串(k)}, 移轉({{{給方}}} -> {{{g}}}, {{{o}}}, {_串(n)}))')
            s.說.append(f'{給方} 給 {g} 每個 {_串(n)} {o}（{_串(k)} 個）')
        else:
            收方 = s.主(r['對'], 排除=給方)
            if not 收方 or 收方 == 給方:
                return False
            s.寫(f't{s.t} 移轉({{{給方}}} -> {{{收方}}}, {{{o}}}, {_串(n)})')
            s.說.append(f'{給方} → {收方} {_串(n)} {o}')
        s.末主 = 給方
        return True

    def 問(s, q):
        q = q.strip()
        m = re.fullmatch('How many (' + _修飾 + "[a-z\\-]+) (?:are|is) (?:there )?(?:now |left |still )?in ([A-Z][a-z]+)'s [a-z]+(?: now| at the end)?\\?", q) or re.fullmatch('How many (' + _修飾 + '[a-z\\-]+) (?:does|did) ([A-Z][a-z]+|he|she) (?:have|have left|end up with)(?: now| left| at the end)?\\?', q)
        if not m:
            return None
        o = s.物名(m.group(1), False)
        人 = s.主(m.group(2)) if m.group(2)[0].isupper() else s.代(m.group(2))
        if not o or not 人 or o not in s.物:
            return None
        if not any((L.startswith(f't0 量({{{人}}}, {{{o}}},') for L in s.行)):
            return None
        return f'問 {{{人}}}.{{{o}}} @ t{s.t}'
_Nn = '(?P<n>\\d[\\d,]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'
_前副 = '(?P<pre>(?:(?:[Tt]hen|[Ll]ater|[Aa]fterwards?|[Aa]fter that|[Nn]ext|[Nn]ow),?\\s+)*)'

def 集合(片):
    片 = 片.strip()
    m = re.fullmatch('each of (?:the |her |his |their )?' + _Nn + ' (?P<y>[a-z]+)', 片, re.I)
    if m:
        return {'名': _單(m.group('y')), '數': _數(m.group('n')), '在': None}
    m = re.fullmatch('(?:each|every) (?P<y>[a-z]+)(?: (?:in|at|on) (?:the|his|her|their) (?P<z>[a-z]+))?', 片, re.I)
    if m:
        return {'名': _單(m.group('y')), '數': None, '在': m.group('z') and _單(m.group('z')), 'Y原': m.group('y'), 'Z原': m.group('z')}
    return None

def 集合主詞RE():
    ws = _字.字('集合主詞')
    return '\\b(?:' + '|'.join(sorted((re.escape(w).replace('^', '') for w in ws), key=len, reverse=True)) + ')' if ws else '(?!)'

def 讀句(c, 寬=False):
    c = c.strip().rstrip('.')
    主 = '(?P<S>.+?)' if 寬 else '(?P<S>(?:Mrs|Mr|Ms|Dr)\\.? [A-Z][a-z]+|[A-Z][a-z]+|[Hh]e|[Ss]he|They|they)'
    物 = '(?: (?P<x>(?!back\\b|to\\b|from\\b)' + _修飾 + '[a-z\\-]+(?: of [a-z]+)?))?'
    for 型, p in (('給', 主 + ' (?P<v>[a-z]+)(?P<b1> back)? ' + _Nn + 物 + '(?P<b2> back)? to (?P<R>.+)'), ('雙', 主 + ' (?P<v>[a-z]+) (?P<R>him|her|them|[A-Z][a-z]+)(?P<b1> back)? ' + _Nn + 物 + '(?P<b2> back)?'), ('取自', 主 + ' (?P<v>[a-z]+)(?P<b1> back)? ' + _Nn + 物 + '(?P<b2> back)? from (?P<R>him|her|them|[A-Z][a-z]+)')):
        m = re.fullmatch(_前副 + p, c)
        if not m:
            continue
        d = _方向(m.group('v'))
        if 型 == '取自' and m.group('v').lower() in set(_字.字('取自動詞')):
            d = '+'
        if 型 == '給' and d not in ('給', '-') or (型 == '雙' and d != '給') or (型 == '取自' and d != '+'):
            continue
        R = m.group('R').strip()
        return {'型': '取自' if 型 == '取自' else '給', 'pre': m.group('pre') or '', '主': m.group('S'), '動': m.group('v'), '量': m.group('n'), '物': m.group('x') or '', '對': R, '還': bool(m.group('b1') or m.group('b2')), '雙': 型 == '雙', '集合': 集合(R) if 型 == '給' else None}
    return None

def _子句們(句):
    句 = 句.strip().rstrip('.')
    return [x for x in re.split(',? and then |, then |; then |, and (?=(?:he|she|[A-Z][a-z]+) )', 句) if x.strip()]

def 事實表(q):
    t = re.sub('\\s+', ' ', q.strip())
    句 = re.split('(?<=[.?!])\\s+', t)
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    if not re.search('\\b(?:to|from)\\b', ' '.join(句[:-1])) and (not any((_方向(w) == '給' for w in re.findall('[a-z]+', ' '.join(句[:-1]))))):
        return None
    w = _讀()
    for s in 句[:-1]:
        for c in _子句們(s):
            if not w.子句(c):
                return None
    if not w.t:
        return None
    問 = w.問(句[-1])
    if not 問:
        return None
    名 = {}
    for L in w.行 + [問]:
        for x in re.findall('\\{([^}]+)\\}', L):
            名.setdefault(x, f'e{len(名) + 1}')
    名行 = [f"名 {k} = {x} ; {('人' if x in w.人 else '群' if x in w.群 or x == '兩人' else '可數 不可分')}" for x, k in 名.items()]
    體 = [re.sub('\\{([^}]+)\\}', lambda m: 名[m.group(1)], L) for L in w.行 + [問]]
    return ('\n'.join(名行 + 體), '；'.join(w.說))

def 解(q):
    r = 事實表(q)
    if not r:
        return None
    表, 說 = r
    import 因果模擬 as CS
    try:
        結 = CS.模擬(表)
    except Exception:
        return None
    if len(結) != 1 or 結[0].get('判') != '答' or 結[0].get('值') is None:
        return None
    值 = Fraction(str(結[0]['值']))
    if 值 < 0:
        return None
    return {'值': 值, '過程': [f'短句：（移轉·概念積木）{說}', '事實表（交 因果模擬 聯立）：' + '｜'.join(表.splitlines()), *[f'推導：{x}' for x in (結[0].get('鏈') or [])[:6]], f'答：{_串(值)}']}
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        r = 事實表(q)
        print(q, '\n →', r and r[0].replace('\n', '｜'), '\n →', (解(q) or {}).get('值'))
