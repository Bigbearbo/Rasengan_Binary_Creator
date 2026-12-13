# -*- coding: utf-8 -*-
import os
import re
from functools import lru_cache
_關 = ('0', 'false', 'False')
_母 = set('aeiou')

def _開():
    return os.environ.get('詞形正規', '1') not in _關

def _還原():
    import 共用前處理 as P
    return P._還原()

def _wn():
    try:
        from nltk.corpus import wordnet as wn
        wn.synsets('give', pos='v')
        return wn
    except Exception:
        return None
_WN = []

def wn():
    if not _WN:
        _WN.append(_wn())
    return _WN[0]

def 第三稱(lem):
    if lem in ('have',):
        return 'has'
    if lem in ('be',):
        return 'is'
    if lem in ('do', 'go'):
        return lem + 'es'
    if re.search('[^aeiou]y$', lem):
        return lem[:-1] + 'ies'
    return lem + ('es' if re.search('(?:s|sh|ch|x|z|o)$', lem) else 's')

def _雙寫(lem):
    return len(lem) >= 3 and lem[-1] not in _母 | {'w', 'x', 'y'} and (lem[-2] in _母) and (lem[-3] not in _母) and (len(re.findall('[aeiou]+', lem)) == 1)

@lru_cache(maxsize=1)
def _不規則():
    t = _還原().表()
    out = {}
    for form, xs in t['動詞例外'].items():
        for x in xs:
            d = out.setdefault(x['原形'], {})
            f = x['形']
            if f in ('過去', '過去或過去分詞'):
                d.setdefault('過', form)
            if f in ('過去分詞', '過去或過去分詞'):
                d.setdefault('分', form)
            if f == '現在三單':
                d.setdefault('三', form)
            if f == '進行':
                d.setdefault('進', form)
    return out

def _規則過去(lem):
    if lem.endswith('e'):
        return lem + 'd'
    if re.search('[^aeiou]y$', lem):
        return lem[:-1] + 'ied'
    return lem + (lem[-1] if _雙寫(lem) else '') + 'ed'

def _規則進行(lem):
    if lem.endswith('ie'):
        return lem[:-2] + 'ying'
    if lem.endswith('e') and (not lem.endswith(('ee', 'ye', 'oe'))):
        return lem[:-1] + 'ing'
    return lem + (lem[-1] if _雙寫(lem) else '') + 'ing'

def 動詞變化(lem):
    lem = lem.lower()
    ir = _不規則().get(lem, {})
    同過 = lem in _還原().表()['_同過']
    過 = ir.get('過') or (lem if 同過 else _規則過去(lem))
    return {'原': lem, '三': ir.get('三') or 第三稱(lem), '過': 過, '分': ir.get('分') or 過, '進': ir.get('進') or _規則進行(lem)}

def 同形(lem, 形):
    return 動詞變化(lem).get(形, lem)
_形名 = {'現在三單': '三', '過去': '過', '過去或過去分詞': '過', '過去分詞': '分', '進行': '進', '原形': '原', '過去或原形': '原'}

def _生字候選(w):
    out = []
    if w.endswith('ies') and len(w) > 4:
        out.append((w[:-3] + 'y', '三'))
    if w.endswith('es') and len(w) > 3:
        out.append((w[:-2], '三'))
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        out.append((w[:-1], '三'))
    if w.endswith('ied') and len(w) > 4:
        out.append((w[:-3] + 'y', '過'))
    if w.endswith('ed') and len(w) > 4:
        st = w[:-2]
        if len(st) >= 3 and st[-1] == st[-2]:
            out.append((st[:-1], '過'))
        out += [(st, '過'), (st + 'e', '過')]
    if w.endswith('ing') and len(w) > 5:
        st = w[:-3]
        if len(st) >= 3 and st[-1] == st[-2]:
            out.append((st[:-1], '進'))
        out += [(st, '進'), (st + 'e', '進')]
        if st.endswith('y'):
            out.append((st[:-1] + 'ie', '進'))
    ok = []
    for lem, f in out:
        v = 動詞變化(lem)
        if v[f] == w and (lem, f) not in ok:
            ok.append((lem, f))
    return ok

@lru_cache(maxsize=4096)
def 動詞原形(w):
    w = (w or '').lower().strip()
    if not re.fullmatch('[a-z]+', w):
        return None
    R = _還原()
    vs = [x for x in R._候選(w) if x[0] == 'v']
    if vs:
        變 = [x for x in vs if x[2] not in ('原形', '過去或原形')]
        x = (變 or vs)[0]
        return (x[1], _形名.get(x[2], '原'))
    W = wn()
    if W is not None:
        m = W.morphy(w, 'v')
        if m:
            if m == w:
                return (w, '原')
            v = 動詞變化(m)
            f = next((k for k in ('三', '過', '進', '分') if v[k] == w), '過')
            return (m, f)
        if W.synsets(w):
            return None
    if not _開():
        return None
    c = _生字候選(w)
    if c:
        return c[0]
    return (w, '原') if len(w) >= 3 else None

def 詞形們(w):
    x = 動詞原形(w)
    if not x:
        return {w.lower()}
    return set(動詞變化(x[0]).values())

def 對齊(左, 右):
    a, b = ((左 or '').split(), (右 or '').split())
    if not a or not b:
        return None
    x, y = (動詞原形(a[0]), 動詞原形(b[0]))
    if not x or not y:
        return None
    return (' '.join([x[0]] + a[1:]), ' '.join([y[0]] + b[1:]))
if __name__ == '__main__':
    import sys
    for w in sys.argv[1:] or ['daxes', 'daxed', 'daxing', 'dax', 'gets', 'got', 'getting', 'loses', 'lost', 'receives', 'acquires', 'stopped', 'studies', 'tossed', 'planted', 'zibbed', 'blicks', 'apples']:
        x = 動詞原形(w)
        print(w, '→', x, 動詞變化(x[0]) if x else '')
