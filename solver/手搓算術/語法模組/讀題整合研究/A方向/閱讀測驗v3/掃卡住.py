# -*- coding: utf-8 -*-
import json, random, sys, io, contextlib
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[2]
for p in (MOD, MOD / '資訊句', MOD / '句法讀題'):
    sys.path.insert(0, str(p))
from 取題 import 開發題
import 逐句多路 as M

def 判(st, v, g):
    if st != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    起 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    輸出 = sys.argv[3] if len(sys.argv) > 3 else '卡住.json'
    ps = list(開發題(標答=True))
    random.Random(370).shuffle(ps)
    out = []
    for i, p in enumerate(ps[起:起 + N], 1):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                r = M._讀(p['題目'])
        except Exception as e:
            out.append({'題': p['題號'], '例外': repr(e)[:200]})
            continue
        j = 判(r['status'], r.get('value'), p.get('標答'))
        卡 = [{'句號': x['句號'], '原句': x['原句'], '判': x.get('判'), '路': x.get('路')} for x in r['逐句'] if x.get('判') in ('沒讀出', '衝突')]
        out.append({'題': p['題號'], '判': j, '值': r.get('value'), '標答': p.get('標答'), '拒因': r.get('拒因'), 'ask': r.get('ask'), '卡住句': 卡, 'lines': r.get('lines')})
        if i % 25 == 0:
            print(i, flush=True)
    (HERE / 輸出).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    from collections import Counter
    print(Counter((x.get('判', '例外') for x in out)))
    print('有卡住句的題：', sum((1 for x in out if x.get('卡住句'))), Counter((c['判'] for x in out for c in x.get('卡住句', []))))
if __name__ == '__main__':
    main()
