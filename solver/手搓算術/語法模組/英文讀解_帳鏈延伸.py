# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import sys

def 開(名='單帳鏈延伸'):
    if f'--不要讀解_{名}' in sys.argv or os.environ.get(名) == '0':
        return False
    return 名 == '單帳鏈延伸' or 開('單帳鏈延伸')
_動 = '(?:divides|divided|splits|split|shares|shared|distributes|distributed|puts|put|packs|packed|places|placed|gives|gave|sells|sold|uses|used|eats|ate|keeps|kept|donates|donated|saves|saved|spends|spent|arranges|arranged)'
_切RE = re.compile('(?P<l>(?:^|(?<=[.!?] ))(?P<s>(?:[A-Z][a-z]+|The [a-z]+|A [a-z]+|He|She|They|It) )(?P<v1>[a-z]+) \\d+(?:\\.\\d+)? [a-z]+[^.?!,]*?),? and (?P<v2>' + _動 + ') (?P<r>(?:all )?(?:of )?the (?:remaining|rest|remainder)\\b)')

def 入口(q):
    if not q or not 開() or (not 開('單帳鏈延伸_切句')):
        return q

    def 換(m):
        return f"{m.group('l')}. {m.group('s')}{m.group('v2')} {m.group('r')}"
    return _切RE.sub(換, q)
