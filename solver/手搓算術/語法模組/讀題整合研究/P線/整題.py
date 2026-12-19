# -*- coding: utf-8 -*-
import json, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究'):
    sys.path.insert(0, str(p))

def 判(r, g):
    if r.get('status') != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(r['value'])) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def 跑(臂):
    import 取題, 共用前處理 as P, 句卡模板 as SK, 逐句多路 as M
    import 考v2_程式讀題 as X
    M.句卡模板強制 = 臂 != '關'
    out = {}
    t0 = time.time()
    if 臂 in ('新表', '舊表'):
        表們 = [json.loads((MOD / n).read_text(encoding='utf-8'))['模板'] for n in ('句卡模板表.json', '句卡模板表_P三.json')]

        def 選(q):
            ss = 題文正規.切句(q, '縮寫合併')
            return any((SK.讀詳(s, ss, i + 1, t) for i, s in enumerate(ss) for t in 表們))
    else:

        def 選(q):
            ss = 題文正規.切句(q, '縮寫合併')
            return any((SK.讀(s, ss, i + 1) for i, s in enumerate(ss)))
    for d in 取題.開發題(標答=True):
        q = d['題目']
        if not q or not 選(q):
            continue
        try:
            r = X.主線(q)
        except Exception as e:
            r = {'status': 'error', 'value': None, '拒因': str(e)[:200]}
        out[d['題號']] = {'判': 判(r, d['標答']), '值': r.get('value'), '標答': d['標答'], '路由': r.get('路由')}
    sys.path.insert(0, '__internal__/團隊系統')
    import 鎖版跑
    (HERE / f'result_整題_{臂}.json').write_text(json.dumps({'臂': 臂, '版': 鎖版跑.版資訊(), '秒': round(time.time() - t0, 1), '題': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    import collections
    print(臂, len(out), dict(collections.Counter((v['判'] for v in out.values()))), round(time.time() - t0), flush=True)

def 比():
    甲 = next((x.split('=', 1)[1] for x in sys.argv if x.startswith('--甲=')), '開')
    乙 = next((x.split('=', 1)[1] for x in sys.argv if x.startswith('--乙=')), '關')
    a = json.loads((HERE / f'result_整題_{甲}.json').read_text(encoding='utf-8'))['題']
    b = json.loads((HERE / f'result_整題_{乙}.json').read_text(encoding='utf-8'))['題']
    import collections
    c = collections.Counter((f"{b[k]['判']}→{a[k]['判']}" for k in a if k in b))
    ch = {k: (b[k], a[k]) for k in a if k in b and (b[k]['判'] != a[k]['判'] or str(b[k]['值']) != str(a[k]['值']))}
    res = {'題數': len(a), '關→開': dict(c), '有變的題': ch}
    (HERE / 'result_整題_比.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in res.items() if k != '有變的題'}, ensure_ascii=False))
    for k, (x, y) in ch.items():
        print(k, x['判'], x['值'], '→', y['判'], y['值'], '標', y['標答'])
if __name__ == '__main__':
    if '--比' in sys.argv:
        比()
    else:
        臂 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--臂=')))
        跑(臂)
