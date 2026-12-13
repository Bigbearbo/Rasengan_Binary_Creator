# -*- coding: utf-8 -*-
import re
import 字組 as _字

def _式():
    字們 = sorted(_字.字('數字標籤字'), key=len, reverse=True)
    return re.compile('\\b(?P<標>' + '|'.join(map(re.escape, 字們)) + ')\\s+(?:(?:No\\.|number|#)\\s*)?(?P<n>\\d+)\\b(?![.,]\\d|\\s*%)')

def 換(s):
    return _式().sub(lambda m: f"{m.group('標')}_{m.group('n')}", s)

def 正規(句):
    新 = 換(句)
    return [新] if 新 != 句 else None
