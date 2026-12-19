# -*- coding: utf-8 -*-
import json, os, sys, time, collections
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '分層', MOD / '正版卡' / '老實卡', Path('__internal__/團隊系統')):
    sys.path.insert(0, str(p))

def 判(r, g):
    if r.get('status') != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(r['value'])) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def 跑(臂):
    from 排程守門 import 守門
    守門('P六', f'整題攤平 臂={臂}', mb=1200, 分=60)
    os.environ['並列攤平'] = '1' if 臂 == '開' else '0'
    import 取題, 共用前處理 as P
    import 構式讀題 as K
    import 考v2_程式讀題 as X
    只 = next((a.split('=', 1)[1].split(',') for a in sys.argv if a.startswith('--題=')), None)
    out, t0 = ({}, time.time())
    for d in 取題.開發題(標答=True):
        q = d['題目']
        if not q or (只 and d['題號'].split('-')[-1] not in 只 and (d['題號'] not in 只)):
            continue
        if not 只:
            os.environ['並列攤平'] = '0'
            try:
                import 並列攤平 as BP
                多 = any((len(K.atomize(s)) > 1 or any((BP.攤(a) for a in K.atomize(s))) for s in 題文正規.切句(q, '縮寫合併') if not K.is_q(s)))
            except Exception:
                多 = True
            os.environ['並列攤平'] = '1' if 臂 == '開' else '0'
            if not 多:
                continue
        try:
            r = X.主線(q)
        except Exception as e:
            r = {'status': 'error', 'value': None, '拒因': str(e)[:200]}
        out[d['題號']] = {'判': 判(r, d['標答']), '值': r.get('value'), '標答': d['標答'], '路由': r.get('路由')}
    (HERE / f'result_整題攤平_{臂}.json').write_text(json.dumps({'臂': 臂, '秒': round(time.time() - t0), '題': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(臂, len(out), dict(collections.Counter((v['判'] for v in out.values()))), round(time.time() - t0), flush=True)

def 比():
    a = json.loads((HERE / 'result_整題攤平_開.json').read_text(encoding='utf-8'))['題']
    b = json.loads((HERE / 'result_整題攤平_關.json').read_text(encoding='utf-8'))['題']
    c = collections.Counter((f"{b[k]['判']}→{a[k]['判']}" for k in a if k in b))
    print(dict(c))
    for k in a:
        if k in b and (b[k]['判'] != a[k]['判'] or str(b[k]['值']) != str(a[k]['值'])):
            print(k, b[k]['判'], b[k]['值'], '→', a[k]['判'], a[k]['值'], '標', a[k]['標答'])
if __name__ == '__main__':
    if '--比' in sys.argv:
        比()
    else:
        跑(next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--臂='))))
