# -*- coding: utf-8 -*-
import sys, os, json, re, random, time, threading, collections
from fractions import Fraction as F
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SD = os.path.join(os.path.dirname(HERE), '雙向語法')
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句'), SD]
Q2 = os.path.join(SD, '新題_換說_v2.json')
Q1, R1 = (os.path.join(SD, '新題_換說.json'), os.path.join(SD, '結果_換說驗新題.json'))
OUT = os.path.join(HERE, '結果_換說v2_代跑.json')
SCORE = os.path.join(HERE, '計分_換說v2_代跑.json')
待核 = {'train-228', 'train-4099'}
PROMPT = "Solve this math word problem. Think step by step briefly, then end with a final line exactly of the form 'ANSWER: <number>' (digits only, no units, no commas).\n\n"

def _load(p):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None

class 限速:

    def __init__(self, per_min=20):
        self.lock, self.t, self.n = (threading.Lock(), [], per_min)
        self.last = 0.0

    def wait(self):
        with self.lock:
            while True:
                now = time.time()
                self.t = [x for x in self.t if now - x < 60]
                gap = self.last + random.uniform(3.0, 6.0) - now
                if len(self.t) < self.n and gap <= 0:
                    self.t.append(now)
                    self.last = now
                    return
                time.sleep(max(gap, 0.5) if len(self.t) < self.n else 60 - (now - self.t[0]) + 0.1)

def 問():
    sys.path.insert(0, '__internal__/ai-call')
    sys.path.insert(0, '__internal__/三方討論')
    import 免費AI池 as pool
    import 隱私篩
    from concurrent.futures import ThreadPoolExecutor
    Q = _load(Q2)
    v1q = {x['id']: x for x in _load(Q1)}
    v1r = _load(R1) or {}
    res = _load(OUT) or {}
    for q in Q:
        o = v1q.get(q['id'])
        if q['id'] not in res and o and (o['新題'] == q['新題']) and ((v1r.get(q['id']) or {}).get('值') is not None):
            res[q['id']] = {**v1r[q['id']], '沿用': 'v1 同文'}
    jobs = [{'id': q['id'], '題': q['新題']} for q in Q] + [{'id': q['id'] + '#原', '題': q['原題']} for q in Q]
    todo = [j for j in jobs if (res.get(j['id']) or {}).get('值') is None]
    print('要問', len(todo), '｜沿用', sum((1 for v in res.values() if v.get('沿用'))), flush=True)
    L, lk = (限速(20), threading.Lock())

    def one(j):
        ok, txt, why = 隱私篩.check(PROMPT + j['題'])
        if not ok:
            return (j['id'], {'值': None, '錯': '隱私篩不送：' + str(why)})
        last = ''
        for t in range(4):
            L.wait()
            try:
                out = pool.ask('nvidia', txt, max_tokens=4000, timeout=150)
                m = re.findall('ANSWER:\\s*\\$?(-?[\\d,]*\\.?\\d+)', out or '')
                return (j['id'], {'值': m[-1].replace(',', '') if m else None, '原文尾': (out or '')[-300:], '來源': 'nvidia', '時': time.strftime('%H:%M:%S')})
            except Exception as e:
                last = str(e)[:120]
                time.sleep(random.uniform(5, 12))
        return (j['id'], {'值': None, '錯': last})
    with ThreadPoolExecutor(3) as ex:
        for k, v in ex.map(one, todo):
            with lk:
                res[k] = v
                json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print(k, v.get('值'), v.get('錯', ''), flush=True)
    print('完成', sum((1 for v in res.values() if v.get('值') is not None)), '/', len(jobs))

def _判(v, 標):
    if v is None or 標 is None:
        return '沒答'
    try:
        return '對' if F(str(v)) == F(str(標).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def 覆蓋():
    import 解析 as J, 換說 as H
    from 分層 import 轉換層 as C
    sys.path.insert(0, os.path.join(GM, '資訊句', '程式腦補缺'))
    import 卡重判 as K
    P = {d['id']: d for d in K.載入()[0]}
    R = [json.loads(l) for l in open(os.path.join(GM, '正版卡', '正版卡_共用.jsonl'), encoding='utf-8') if l.strip()]
    關 = collections.defaultdict(list)
    for x in R:
        i = x['題號']
        ps = J.parse(x['卡'])
        r0 = C.答(ps, 開=C.寬)
        if r0['status'] != 'ok':
            關['原卡分層拒'].append(i)
            continue
        鎖 = H.鎖住的數(P[i]['question'])
        數 = sorted((v for v in H.可換的數(ps) if v.replace(',', '') not in 鎖), key=lambda v: -len(v))
        換 = {v: str(int(v.replace(',', '')) * 2) for v in 數 if int(v.replace(',', '')) * 2 not in {int(u.replace(',', '')) for u in 數}}
        if not 換:
            關['沒有可換的數'].append(i)
            continue
        r = H.換說(ps, 換, P[i]['sentences'])
        if r['沒換成']:
            關['換不成（數放不回原句）'].append(i)
            continue
        r1 = C.答(r['卡'], 開=C.寬)
        if r1['status'] != 'ok':
            關['換了之後分層拒'].append((i, str(r1.get('reason'))[:60]))
            continue
        if H.先驗題(P[i]['question'], r['題目']):
            關['先驗題擋掉'].append(i)
            continue
        關['出題'].append(i)
    out = {'正版卡': len(R), **{k: len(v) for k, v in 關.items()}, '題號': dict(關)}
    print(json.dumps({k: v for k, v in out.items() if k != '題號'}, ensure_ascii=False))
    return out

def 計分():
    Q = _load(Q2)
    res = _load(OUT) or {}
    v1q = {x['id']: x for x in _load(Q1)}
    v1r = _load(R1) or {}
    per, c, 控 = ({}, collections.Counter(), collections.Counter())
    for q in Q:
        a = _判((res.get(q['id'] + '#原') or {}).get('值'), q['標'])
        b = _判((res.get(q['id']) or {}).get('值'), q['新分層答'])
        per[q['id']] = {'原': a, '變': b, '原答': (res.get(q['id'] + '#原') or {}).get('值'), '變答': (res.get(q['id']) or {}).get('值'), '標': q['標'], '新分層答': q['新分層答'], '控制': bool(q.get('控制')), '沿用v1': bool((res.get(q['id']) or {}).get('沿用')), '原題分層判': q['原題分層判']}
        if q['id'] in 待核 or q['原題分層判'] != '對':
            continue
        c[a, b] += 1
        if q.get('控制'):
            控[a, b] += 1
    n = sum(c.values())
    s = {'口徑': '原題分層判＝對（%d 題）；待核另列' % n, '配對通過（原對＋變對）': c['對', '對'], '原對、變體答錯': c['對', '錯'], '原對、變體沒答': c['對', '沒答'], '原題答錯': sum((v for (a, _), v in c.items() if a == '錯')), '原題沒答': sum((v for (a, _), v in c.items() if a == '沒答')), '變體答錯（全部）': sum((v for (_, b), v in c.items() if b == '錯')), '變體沒答（全部）': sum((v for (_, b), v in c.items() if b == '沒答')), '變體對（不管原題）': sum((v for (_, b), v in c.items() if b == '對')), '交叉表': {f'原{a}／變{b}': v for (a, b), v in sorted(c.items())}, '不變控制': {'題數': sum(控.values()), **{f'原{a}／變{b}': v for (a, b), v in sorted(控.items())}}, '待核': {k: per[k] for k in sorted(待核) if k in per}, '四題': {k: per.get(k) for k in ('train-714', 'train-1010', 'train-1249', 'train-1809')}, '原對變錯題號': sorted((k for k, r in per.items() if k not in 待核 and r['原'] == '對' and (r['變'] == '錯'))), '原對變沒答題號': sorted((k for k, r in per.items() if k not in 待核 and r['原'] == '對' and (r['變'] == '沒答')))}
    v1 = {k: _判((v1r.get(k) or {}).get('值'), x['新分層答']) for k, x in v1q.items()}
    s['v1'] = {'變體同值': sum((v == '對' for v in v1.values())), '題數': len(v1), '不同值': sorted((k for k, v in v1.items() if v != '對')), '1249_v1': {'新題': v1q.get('train-1249', {}).get('新題'), '分層答': v1q.get('train-1249', {}).get('新分層答'), '模型答': (v1r.get('train-1249') or {}).get('值')}}
    s['出題覆蓋缺口'] = 覆蓋()
    json.dump({'摘要': s, '逐題': per}, open(SCORE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in s.items() if k != '出題覆蓋缺口'}, ensure_ascii=False, indent=1))
{'問': 問, '計分': 計分, '覆蓋': 覆蓋}[sys.argv[1]]()
