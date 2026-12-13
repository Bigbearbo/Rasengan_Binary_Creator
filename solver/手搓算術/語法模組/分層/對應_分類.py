# -*- coding: utf-8 -*-
from . import 對應
from . import 分類層 as T
from .部分 import 字們, 中心詞

@對應.接('收尾', '分類層', 開關名='分類')
def 帶狀態的物品名(t):
    if not t.開.get('分類'):
        return
    w, 堆 = (t.w, {})
    for o, k in list(w.階段):
        if '｜' in k or '＠' in k:
            continue
        詞 = 字們(k)
        if len(詞) >= 2:
            堆.setdefault((o, 中心詞(k)), []).append(k)
        elif any(('一' <= ch <= '鿿' for ch in k)):
            for o2, k2 in list(w.階段):
                if o2 == o and k2 != k and k.endswith(k2) and ('｜' not in k2) and ('＠' not in k2):
                    堆.setdefault((o, k2), []).append(k)
    for (o, 物), ks in 堆.items():
        if (o, 物) in w.階段:
            T.同一堆(w, o, 物, sorted(ks))
