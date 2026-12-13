# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import A1八七_量 as 量87
import A1九四_比對 as 比
尺們 = (量87._參('--尺') or '隨機開發,尺二,開發,外池,變形卡,NIM').split(',')

def _句(q):
    return re.split('(?<=[.?!])\\s+(?=[A-Z])', q.strip())

def _舊前置(qq, 寬):
    mm = re.match('^(If [^,]+),\\s*(How .*|how .*)$', qq)
    if not mm and 寬:
        mm = re.match('^(If .+?),\\s*(?:then )?((?:[Hh]ow|[Ww]hat|[Cc]alculate|[Ff]ind) [^,]*)$', qq)
    return (mm.group(1), mm.group(2)) if mm else None

def _判(v, g):
    return '拒' if v is None else '對' if 量87._同(v, g) else '錯'

def _全(f):
    for 名 in 尺們:
        if 名 in 量87.保留:
            continue
        for x in 量87.題們(名):
            if (名, x[0]) in 量87.排除:
                continue
            f(名, x)

def 共用():
    import 所求
    import 英文讀解_A1八七 as z87
    import 英文讀解_A1八九 as z89
    os.environ['所求新說法'] = '0'
    計 = Counter()

    def 一(名, x):
        q = x[1]
        句 = _句(q)
        問, 身 = (句[-1], ' '.join(句[:-1]))
        out = {}
        for k in ('0', '1'):
            os.environ['所求共用'] = k
            r = {}
            for 寬 in (True, False):
                r['前置', 寬] = _舊前置(問.rstrip(), 寬) if k == '0' else 所求.前置條件(問, 寬)
            r['求'] = z87._所求(問)
            r['補'] = z87._所求補(問, 身)
            r['切'] = z89._切問(問)
            r['DP'] = 比.DP(q)
            out[k] = r
        計['題'] += 1
        for kk in out['0']:
            if out['0'][kk] != out['1'][kk]:
                計['差', str(kk)] += 1
                print('差', 名, x[0], kk, out['0'][kk], '|', out['1'][kk], flush=True)
    _全(一)
    os.environ.pop('所求共用', None)
    print(dict(計))

def 新():
    os.environ['所求共用'] = '1'
    計 = Counter()
    出 = 量87._參('--出')
    f = open(出, 'w', encoding='utf-8') if 出 else None

    def 一(名, x):
        q, g = (x[1], x[2])
        os.environ['所求新說法'] = '0'
        a = 比.DP(q)
        os.environ['所求新說法'] = '1'
        b = 比.DP(q)
        ja, jb = (_判(a[0], g), _判(b[0], g))
        計[名, ja + '→' + jb] += 1 if a[0] != b[0] or a[1] != b[1] else 0
        if a[0] != b[0]:
            print(f"[{ja}→{jb}] {名} {x[0]} {a[0]}→{b[0]} 標={(g if not isinstance(g, dict) else g.get('期望'))}｜{b[2][:150]}｜{q[-160:]}", flush=True)
            if f:
                f.write(json.dumps({'尺': 名, '題號': x[0], 't': ja + '→' + jb, '關': str(a[0]), '開': str(b[0]), '說': b[2], '題': q}, ensure_ascii=False) + '\n')
    _全(一)
    for k in sorted(計):
        if 計[k]:
            print(k, 計[k])
if __name__ == '__main__':
    新() if '--新' in sys.argv else 共用()
