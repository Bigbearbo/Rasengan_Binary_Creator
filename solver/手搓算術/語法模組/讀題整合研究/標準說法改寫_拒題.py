# -*- coding: utf-8 -*-
import collections, json, random, sys, threading, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / '資訊句'))
import 標準說法改寫 as S
import 建考卷v2 as B
import 範圍守門
OUT = HERE / 'result_標準說法改寫_拒題.jsonl'

def 彙總():
    rows = [json.loads(x) for x in open(OUT, encoding='utf-8')] if OUT.exists() else []
    c = collections.Counter((r['接後']['判'] for r in rows))
    why = collections.Counter((t['拒因'].split('：')[0] for r in rows for t in r.get('改寫器', {}).get('試', [])))
    wrong = [{'題': r['id'], '值': r['接後']['value'], '標答': r['標答'], '改寫': r['改寫器'].get('改寫')} for r in rows if r['接後']['判'] == '錯']
    out = {'題數': len(rows), '接後': dict(c), '改寫器拒因': dict(why), '錯題': wrong, '新對': [r['id'] for r in rows if r['接後']['判'] == '對']}
    (HERE / 'result_標準說法改寫_拒題_彙總.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k not in ('新對',)}, ensure_ascii=False)[:3000])

def main():
    if len(sys.argv) > 1 and sys.argv[1] == '彙總':
        return 彙總()
    cap = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6
    S.X.M.說法正規化強制 = True
    off = B.官方()
    pool = json.loads((HERE / '考卷v3_母題池.json').read_text(encoding='utf-8'))
    exam = {m['id'] for f in ('考卷v2.json', '考卷v3_保留C.json') for m in json.loads((HERE / f).read_text(encoding='utf-8'))['母題']}
    ids = [p for p, v in pool.items() if v['關'][0] == '拒' and v['開'][0] == '拒' and (p not in exam) and 範圍守門.可用(p, off[p][0])]
    random.Random(355).shuffle(ids)
    done = {json.loads(x)['id'] for x in open(OUT, encoding='utf-8')} if OUT.exists() else set()
    todo = [p for p in ids if p not in done][:cap]
    print('候選', len(ids), '已做', len(done), '這次', len(todo), flush=True)
    cache = S.快取()
    lock, sem, t0 = (threading.Lock(), threading.Semaphore(6), time.time())
    n = [0]

    def one(p):
        if True:
            q, g = off[p]
            a = S.X.主線(q)
            r = {'id': p, '標答': g, '主線': {'判': S.X.judge(a['status'], a['value'], g), 'value': a['value'], '路由': a['路由']}}
            if a['status'] == 'ok':
                r['接後'] = dict(r['主線'])
            else:
                b = S.改寫解(q, cache, '', None)
                r['接後'] = {'判': S.X.judge(b['status'], b['value'], g), 'value': b['value'], '路由': b['路由']}
                r['改寫器'] = b
            with lock:
                with open(OUT, 'a', encoding='utf-8') as f:
                    f.write(json.dumps(r, ensure_ascii=False, default=str) + '\n')
                n[0] += 1
                if n[0] % 20 == 0:
                    print(n[0], '/', len(todo), round(time.time() - t0), flush=True)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(one, todo))
    彙總()
if __name__ == '__main__':
    main()
