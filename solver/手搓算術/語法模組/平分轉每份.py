# -*- coding: utf-8 -*-
import re
_動 = '(?:puts|put|divides|divided|splits|split|packs|packed|distributes|distributed|places|placed|arranges|arranged|shares|shared|sorts|sorted|loads|loaded)'
_平分句 = re.compile('^(?P<S>(?:A|An|The)\\s+[A-Za-z]+(?:\\s+[A-Za-z]+)?|[A-Z][a-z]+)\\s+' + _動 + '\\s+(?P<N>\\d+)\\s+(?P<X>[a-z]+(?:\\s[a-z]+)?)\\s+(?:equally|evenly)\\s+(?:into|among|between|across|in)\\s+(?P<K>\\d+)\\s+(?P<Y>[a-z]+)\\s*\\.?$')

def _單數(w):
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ch|sh|x|ss|z)es$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def 改寫(q):
    句們 = re.findall('[^.?!]+[.?!]?', q.strip())
    句們 = [s.strip() for s in 句們 if s.strip()]
    if len(句們) < 3:
        return None
    命 = [(i, _平分句.match(s)) for i, s in enumerate(句們[:-1])]
    命 = [(i, m) for i, m in 命 if m]
    if len(命) != 1:
        return None
    i, m = 命[0]
    N, K = (int(m.group('N')), int(m.group('K')))
    X, Y = (m.group('X'), m.group('Y'))
    if K < 2 or N % K or N // K < 1 or (not Y.endswith('s')):
        return None
    try:
        from 介面 import 介面 as _介面
        回 = _介面.叫('詞.數字名詞', Y, 誰='樹線長', 記帳=False)
        if 回.get('回') == '答' and isinstance(回.get('值'), dict) and (回['值'].get('容器') is False):
            return None
    except Exception:
        pass
    其他 = [s for j, s in enumerate(句們) if j != i]
    if any((re.search('\\b(?:each|every|per)\\b', s, re.I) for s in 其他)):
        return None
    y = _單數(Y)
    if not any((re.search('\\b\\d+\\s+(?:of\\s+the\\s+)?(?:' + re.escape(Y) + '|' + re.escape(y) + ')\\b', s) for s in 其他[:-1])):
        return None
    末 = 句們[-1]
    if not re.search('\\bhow\\s+many\\s+' + re.escape(X.split()[-1]) + '\\b', 末, re.I):
        return None
    新 = f'Each {y} has {N // K} {X}.'
    return ' '.join(句們[:i] + [新] + 句們[i + 1:])
