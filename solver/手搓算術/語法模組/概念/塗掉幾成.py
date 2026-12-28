# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
記號 = '⟨成*⟩'

def 塗(句: str, 底: list | None=None) -> tuple:
    import 基本
    import 螺旋語 as 語
    們 = []
    for d in 語.取欄(基本.讀(句) if 底 is None else 底, '數'):
        起, d = (int(d['位']) if d['位'].isdigit() else -1, {**d, '值': d['值'].rstrip('*')})
        if not re.search('(?i)%|/|[a-z]', d['原字']) or (not re.fullmatch('\\d+/\\d+', d['值']) and '%' not in d['原字']) or 起 < 0 or (句[起:起 + len(d['原字'])] != d['原字']):
            continue
        if re.fullmatch('\\d+(?:/\\d+)?', d['值']):
            們.append((F(d['值']), d['原字'], 起))
    們.sort(key=lambda x: x[2])
    for _, 字, 起 in 們:
        句 = 句[:起] + '⟨' + '成' * (len(字) - 2) + '⟩' + 句[起 + len(字):]
    return (句, 們)
