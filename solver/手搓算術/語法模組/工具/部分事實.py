# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import 每句出事實 as M

def 讀(q: str) -> dict:
    建們 = []
    原 = M._讀者

    def 記(*a, **k):
        r = 原(*a, **k)
        建們.append(r)
        return r
    M._讀者 = 記
    try:
        b, 因 = M.讀(q)
    finally:
        M._讀者 = 原
    簿 = b if b is not None else 建們[-1].簿 if 建們 else None
    if 簿 is None:
        return {'因': 因, '事實': [], '數格': {}, '物': {}, '整題讀': None}
    return {'因': 因, '事實': list(簿.事實), '數格': dict(簿.數格), '物': dict(簿.物), '整題讀': getattr(簿, '整題讀', None)}

def 印(q: str):
    r = 讀(q)
    print('==', q)
    print('  因:', r['因'] or '（答）', '｜整題讀:', r['整題讀'])
    print('  物:', r['物'])
    for k, c in r['數格'].items():
        print('  數格', k, c.get('格'), c.get('值'), c.get('物'), c.get('角色'))
    for f in r['事實']:
        print('  ', f)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--檔']:
        for l in open(a[1], encoding='utf-8'):
            if '?' in l:
                印(re.sub('^\\d+[.)]\\s*', '', l.strip()))
    else:
        印(' '.join(a))
