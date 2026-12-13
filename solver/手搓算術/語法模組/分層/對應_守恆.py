# -*- coding: utf-8 -*-
from . import 對應
from . import 守恆層 as K

@對應.接('事實', '守恆層', 開關名='去處')
def 減少進去處(t, s):
    from .轉換層 import 概, num, 未知
    if not t.開.get('去處') or 概(s) != '變化':
        return None
    p = s['參數']
    o, i, v = p[:3]
    if v in 未知:
        return None
    減 = t.E(v['參數'][0]) if 概(v) == '負' else -t.E(v) if 概(v) is None and num(v) < 0 else None
    if 減 is None:
        return None
    K.流出(t.w, o, i, 減, K.動詞去處(s.get('原文')) or '減少', 時點=t.時(p, 3))
    t.動過.add((o, i))
    return True

@對應.接('隱含變化', '守恆層', 開關名='去處')
def 沒寫的減少(t, o, i):
    if not t.開.get('去處'):
        return None
    K.流出(t.w, o, i, t.w.未知數(f'隱含變化.{o}.{i}'), '減少')
    return True

@對應.接('所求', '守恆層', 開關名='去處')
def 少掉的總量(t, c, p, 率可):
    if c == '遺失' and len(p) >= 2 and t.開.get('去處') and t.開.get('時點別名') and ((p[0], p[1]) in t.w.階段) and getattr(t.w, '去處表', {}).get((p[0], p[1])):
        return K.總流出(t.w, p[0], p[1])
    return None

@對應.接('候選格', '守恆層')
def 方向(parsed, k, s, 人, 物):
    import re
    from .原句 import 是數
    p, 原 = (s.get('參數', []), s.get('原文') or '')
    if s.get('概念') != '變化' or not (isinstance(p[2], str) and 是數(p[2])):
        return []
    減 = p[2].strip().startswith('-')
    向 = K.動詞去處(原)
    明 = 減 and 向 is not None or (not 減 and any((w in K.來源詞 for w in re.findall('[a-z]+', 原.lower()))) and (向 is None))
    量 = p[2].strip().lstrip('+-')
    return [] if 明 else [('方向', 2, [量, '-' + 量])]

@對應.接('問法', '守恆層')
def 方向怎麼問(種, 境):
    from .閱讀測驗 import 原文寫法, L
    if 種 != '方向':
        return None
    parsed, p, 可, 語, 題目 = (境[k] for k in ('parsed', 'p', '可', '語', '題目'))
    O, I = (原文寫法(parsed, p[0], 題目), 原文寫法(parsed, p[1], 題目))
    return (L(語, f'does {O} end up with more {I} or fewer {I} than before?', f'{O}的{I}比之前多還是少？'), {x: L(語, f"{O} has {('fewer' if x.startswith('-') else 'more')} {I}.", f"{O}的{I}變{('少' if x.startswith('-') else '多')}了。") for x in 可})
