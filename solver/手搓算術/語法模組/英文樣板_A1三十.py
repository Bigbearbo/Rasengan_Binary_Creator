# -*- coding: utf-8 -*-
import re
import 句子成分 as _句成
import 單位換算
import sys
from fractions import Fraction
import 數詞 as _數詞表
_NUMW = '\\d[\\d,]*(?:\\.\\d+)?'
_詞數 = {**_數詞表.冠, **_數詞表.一到(10), 'twelve': 12, 'half': Fraction(1, 2)}
_分數詞 = {'half': Fraction(1, 2), 'one-third': Fraction(1, 3), 'one-fourth': Fraction(1, 4), 'one-fifth': Fraction(1, 5), 'two-thirds': Fraction(2, 3), 'three-fourths': Fraction(3, 4), 'three-quarters': Fraction(3, 4), 'one-quarter': Fraction(1, 4), 'four-fifths': Fraction(4, 5), 'two-fifths': Fraction(2, 5), 'three-fifths': Fraction(3, 5), 'one-tenth': Fraction(1, 10)}

def _開(x):
    return '--不要A1三十樣板' not in sys.argv and f'--不要A1三十{x}' not in sys.argv

def _F(s):
    return Fraction(s.replace(',', ''))

def _ok(v, *過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程)}

def _句們(q):
    return [x.strip() for x in _句成.切句(q.strip()) if x.strip()]

def _單數(w):
    w = w.lower()
    return w[:-1] if len(w) > 3 and w.endswith('s') and (not w.endswith('ss')) else w

def _量們(s):
    out = []
    for m in re.finditer(f'(\\$)?\\s?({_NUMW})(?:[ -]([A-Za-z]+))?', s):
        v = _F(m.group(2))
        u = '$' if m.group(1) else _單數(m.group(3)) if m.group(3) else ''
        out.append((v, u))
    return out
_人類 = {'worker', 'man', 'men', 'people', 'person', 'machine', 'pump', 'painter', 'student', 'child', 'children', 'woman', 'women', 'friend', 'member', 'builder', 'printer', 'farmer', 'team', 'boy', 'girl', 'cook', 'chef', 'robot', 'truck', 'faucet', 'hose'}

def 正比二量(q):
    if not _開('正比二量'):
        return None
    if not re.search('(?i)\\b(?:in|for|into|over|within)\\b', q):
        return None
    s = _句們(q)
    if len(s) != 2 or not s[1].endswith('?'):
        return None
    st, qq = s
    if re.search('(?i)\\b(?:each|per|every|average|percent|ratio|twice|half|times|more|less|fewer|than|and|total|combined|together)\\b|%|/', st + ' ' + qq):
        return None
    if not re.match('(?i)(?:at this rate,? )?(?:how (?:many|much|far|long)|what)\\b', qq):
        return None
    a = _量們(st)
    b = _量們(re.sub('(?i)^(?:at this rate,?\\s*)', '', qq))
    if len(a) != 2 or len(b) != 1:
        return None
    if re.sub('\\d', '', ''.join(re.findall(_NUMW, q))) != '' and False:
        return None
    (n1, u1), (n2, u2) = a
    n3, u3 = b[0]
    if not u1 or not u2 or u1 == u2 or (u3 not in (u1, u2)):
        return None
    if {u1, u2, u3} & _人類:
        return None
    if not re.search('(?i)\\b(?:in|for|into|over|within)\\b', st):
        return None
    if u3 == u2:
        v = n1 * n3 / n2
        換 = f'每 1 {u2} ＝ {n1}/{n2} {u1}；{n3} {u2} → {v} {u1}'
    else:
        v = n2 * n3 / n1
        換 = f'每 1 {u1} ＝ {n2}/{n1} {u2}；{n3} {u1} → {v} {u2}'
    if n3 == 0 or v <= 0:
        return None
    return _ok(v, f'短句：{n1} {u1} 對 {n2} {u2}（正比）；問 {n3} {u3}', 換, f'答：{v}')
_週數 = {'year': 52, 'decade': 520}
_日段 = {'morning', 'night', 'evening', 'afternoon'}

def _時(k):
    return _週數[k] * 單位換算.倍('week', 'minute') if k in _週數 else 單位換算.倍('day' if k in _日段 else k, 'minute')
_時詞數 = {**_數詞表.冠, **_數詞表.一到(10)}

def _期(s):
    s = re.sub('(?<=[a-z]) [a-z]+$', '', s.lower().strip()) if re.search(f'[\\d a-z.]-(?:minute|hour|day|week|year)\\b', s.lower()) else s
    m = re.fullmatch(f'\\s*(?:an? |the )?({_NUMW}|[a-z]+)?[ -]?(minutes?|hours?|days?|weeks?|years?|decades?)\\s*', s.lower())
    if not m:
        return None
    k = m.group(1)
    if k is None:
        n = Fraction(1)
    elif re.fullmatch(_NUMW, k):
        n = _F(k)
    elif k in _時詞數:
        n = Fraction(_時詞數[k])
    else:
        return None
    return n * _時(_單數(m.group(2)))

def 頻率期間(q):
    if not _開('頻率期間'):
        return None
    s = _句們(q)
    if len(s) != 2 or not s[1].endswith('?'):
        return None
    st, qq = s
    mq = re.match('(?i)how many\\b.*\\b(?:in|during|for|over) (?P<p>(?:an? |the )?[\\w.\\- ]+?)\\s*\\?$', qq)
    if not mq or re.search(_NUMW, qq.replace(mq.group('p'), '')):
        return None
    P = _期(re.sub('(?i)^(?:a|the) (?=\\d)', '', mq.group('p')))
    if P is None:
        return None
    me = re.search('(?i)\\bevery (?:(?P<k>' + _NUMW + '|[a-z]+) )?(?P<u>minutes?|hours?|days?|weeks?|years?|mornings?|nights?|evenings?|afternoons?)\\b', st)
    if not me:
        return None
    k = me.group('k')
    if k is None:
        K = Fraction(1)
    elif re.fullmatch(_NUMW, k):
        K = _F(k)
    elif k.lower() in _時詞數:
        K = Fraction(_時詞數[k.lower()])
    else:
        return None
    週 = K * _時(_單數(me.group('u')))
    其他 = st[:me.start()] + ' ' + st[me.end():]
    數們 = re.findall(f'\\b(?:{_NUMW}|one|two|three|four|five|six|seven|eight|nine|ten)\\b', 其他, flags=re.I)
    if len(數們) > 1:
        return None
    if me.group('k') is None and (not 數們):
        return None
    c = Fraction(1)
    if 數們:
        t = 數們[0].lower()
        c = _F(t) if re.fullmatch(_NUMW, t) else Fraction(_時詞數[t])
    v = c * P / 週
    if v.denominator != 1:
        return None
    if 數們:
        __import__('事實旁路').吐表(q, 'A1三十:頻率期間', lambda: _頻率期間表(mq.group('p'), P, K, me.group('u'), c, v))
    return _ok(v, f'短句：每 {週} 分鐘做 {c} 次／個；期間 {P} 分鐘', f'式：{c}*{P}/{週}', f'答：{v}')

def _頻率期間表(期片, P, K, 週單位, c, v):
    import 事實旁路 as 旁
    import 因果模擬 as CS
    m = re.search('(?i)(minutes?|hours?|days?|weeks?|years?|decades?)', 期片)
    if not m:
        return None
    單 = _單數(m.group(1).lower())
    n = P / _時(單)
    換 = _時(單) / _時(_單數(週單位.lower()))
    式 = 旁.字(n) + ('' if 換 == 1 else f' * {旁.字(換)}') + ('' if K == 1 else f' / {旁.字(K)}')
    表 = '\n'.join(['# 來源：A1三十:頻率期間（樣板旁路）', '名 人1 = 做的人 ; 人', 旁.名行('物1', 單, '可分'), 旁.名行('物2', '件', '可數 不可分'), f't0 量(人1, 物1, {式})', f't0 比較(人1.物2@t0, 人1.物1@t0, 量, 倍 {旁.字(c)})', '問 人1.物2@t0'])
    r = CS.模擬(表)[0]
    return 表 if r.get('判') == '答' and Fraction(r['值']) == Fraction(v) else None

def 單量增減2(q):
    if not _開('單量增減'):
        return None
    s = _句們(q)
    if len(s) == 3 and s[2].endswith('?'):
        基, 變, 問 = s
    elif len(s) == 2 and s[1].endswith('?'):
        基, 問 = s
        變 = None
    else:
        return None
    nb = re.findall(_NUMW, 基)
    if len(nb) != 1 and 變 is not None:
        return None
    if 變 is not None:
        N = _F(re.findall(_NUMW, 基)[0])
        mv = re.fullmatch(f'(?:He|She|They|It) (?:spends|spent|gives|gave|eats|ate|uses|used|loses|lost|sells|sold|donates|donated) (?P<f>[a-z\\-]+|{_NUMW}%|{_NUMW}/{_NUMW}) of (?:that|it|them|his money|her money)\\.?', 變)
        if not mv or not re.search('(?i)\\b(?:left|remain|remaining)\\b', 問) or re.search(_NUMW, 問):
            return None
        f = mv.group('f')
        if f.lower() in _分數詞:
            fr = _分數詞[f.lower()]
        elif f.endswith('%'):
            fr = _F(f[:-1]) / 100
        elif '/' in f:
            a, b = f.split('/')
            fr = Fraction(int(a), int(b))
        else:
            return None
        if not 0 < fr < 1:
            return None
        v = N * (1 - fr)
        return _ok(v, f'短句：基準 {N}；花掉／用掉 {fr}', f'式：{N}*(1-{fr})', f'答：{v}')
    m = re.search(f'(?i)\\b(?:was|were|is|are)\\s+(?:increased|raised|decreased|reduced|lowered)\\s+by\\s+(?P<p>{_NUMW})%', 基)
    if not m or not re.search('(?i)\\bnew\\b', 問) or len(re.findall(_NUMW, 基)) != 2 or re.search(_NUMW, 問):
        return None
    N = None
    for x in re.findall(f'\\$({_NUMW})', 基):
        N = _F(x)
    if N is None:
        return None
    P = _F(m.group('p')) / 100
    sign = 1 if re.search('(?i)increased|raised', m.group(0)) else -1
    v = N * (1 + sign * P)
    return _ok(v, f"短句：基準 {N}；{('增' if sign > 0 else '減')} {P}", f"式：{N}*(1{('+' if sign > 0 else '-')}{P})", f'答：{v}')

def 列平均(q):
    if not _開('列平均'):
        return None
    s = _句們(q)
    if len(s) != 2 or not re.fullmatch('(?i)what is (?:his|her|their|the) (?:average|mean)(?: [a-z]+)?\\?', s[1]):
        return None
    m = re.search(f'\\b((?:{_NUMW}(?:, and |, | and ))+{_NUMW})\\b', s[0])
    if not m:
        return None
    xs = [_F(x) for x in re.findall(_NUMW, m.group(1))]
    if len(re.findall(_NUMW, s[0])) != len(xs) or len(xs) < 3:
        return None
    v = sum(xs) / len(xs)
    if (v * 10).denominator != 1:
        return None
    return _ok(v, f"短句：列出 {len(xs)} 個數 {'、'.join((str(x) for x in xs))}", f'式：總和 {sum(xs)} ÷ {len(xs)}', f'答：{v}')
族們 = (('正比二量', 正比二量), ('頻率期間', 頻率期間), ('單量增減', 單量增減2), ('列平均', 列平均))
觸發詞 = {'列平均': {'average', 'mean'}, '正比二量': {'for', 'in', 'into', 'over', 'within'}}

def 試(q):
    return __import__('英文樣板_A1二九').試(q, 族們)
