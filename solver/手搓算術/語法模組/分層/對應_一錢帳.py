# -*- coding: utf-8 -*-
from . import 對應
from . import 詞表 as _W
_錢字 = _W.錢字_一錢帳
_物欄 = {'擁有': 1, '變化': 1, '移轉': 2, '遺失': 1, '目標': 1}

def _改(t, c, p):
    if not t.開.get('率當量') or c not in _物欄:
        return
    i = _物欄[c]
    if len(p) > i and isinstance(p[i], str) and (p[i].strip().lower() in _錢字):
        from .買賣層 import 錢
        p[i] = 錢

@對應.接('事實', '買賣層（帳名）')
def 錢帳事實(t, s):
    from .轉換層 import 概
    _改(t, 概(s), s.get('參數', []))
    return None

@對應.接('所求', '買賣層（帳名）')
def 錢帳所求(t, c, p, 率可):
    _改(t, c, p)
    return None
