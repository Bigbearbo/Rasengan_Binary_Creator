# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
節點 = '時序·全'
_切 = re.compile('(?<=[.!?])\\s+(?=[A-Z$\\d\\"\'(])')

def 開():
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('時序剝除')
    except Exception:
        v = None
    if v is None:
        v = os.environ.get('時序剝除')
    return str(v) not in ('0', 'False', 'false')

def _剝一句(s):
    import 規則語言
    if s.rstrip().endswith('?') or 規則語言.例外(節點, s):
        return None
    m = re.search("(?i)(?<![A-Za-z'])" + 規則語言.編譯(節點) + "(?![A-Za-z'])", s)
    if not m:
        return None
    前, 後 = (s[:m.start()], s[m.end():])
    新 = (前.rstrip() + ' ' + 後.lstrip()).strip()
    新 = re.sub('^\\s*,\\s*', '', 新)
    新 = re.sub('\\s+,', ',', re.sub(',\\s*,', ',', 新))
    新 = re.sub('\\s+([.!])', '\\1', 新)
    新 = re.sub('\\s{2,}', ' ', 新).strip()
    if not 新 or 新 == s:
        return None
    return (新[0].upper() + 新[1:], m.group(0))

def 剝(q):
    if not 開() or not q:
        return None
    片 = _切.split(q.strip())
    新, 註 = ([], [])
    for s in 片:
        for _ in range(3):
            r = _剝一句(s)
            if not r:
                break
            註.append(f'【時序剝除】然後({r[0]})｜拿掉「{r[1]}」：{s}')
            s = r[0]
        新.append(s)
    if not 註:
        return None
    return (' '.join(新), 註)

def 掛(q, r, 解):
    if not 開() or (r.get('status') == 'ok' and r.get('value') is not None):
        return r
    x = 剝(q)
    if not x:
        return r
    r2 = 解(x[0])
    if r2.get('status') == 'ok' and r2.get('value') is not None and (r2['value'] >= 0):
        return dict(r2, 過程=[*x[1], *(r2.get('過程') or [])])
    return r
if __name__ == '__main__':
    for a in sys.argv[1:]:
        print(剝(a))
