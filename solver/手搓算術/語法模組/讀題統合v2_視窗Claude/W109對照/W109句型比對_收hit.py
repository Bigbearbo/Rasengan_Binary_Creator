# -*- coding: utf-8 -*-
import sys, json, time, re, collections, pickle, signal
pats = pickle.load(open('/tmp/wc/pats.pkl', 'rb'))
C = []
for p, (name, gi, fl) in pats.items():
    try:
        C.append((re.compile(p, fl), name, gi))
    except Exception:
        pass
Q = sys.argv[1]
起, 迄 = (int(sys.argv[2]), int(sys.argv[3]))
句們 = sorted({json.loads(l)['句'] for l in open(Q + '/題庫.jsonl', encoding='utf8')})
out = {}
t = time.time()

class TO(Exception):
    pass

def h(*a):
    raise TO()
signal.signal(signal.SIGALRM, h)
慢 = collections.Counter()
for s in 句們[起:迄]:
    形 = {s.strip(), s.strip().rstrip('.!'), s.strip().lower(), s.strip().rstrip('.!').lower()}
    形 |= {x.replace('’', "'") for x in 形}
    hit = []
    for rx, name, gi in C:
        for x in 形:
            signal.setitimer(signal.ITIMER_REAL, 0.05)
            try:
                m = rx.fullmatch(x)
            except TO:
                慢[rx.pattern] += 1
                m = None
            finally:
                signal.setitimer(signal.ITIMER_REAL, 0)
            if m:
                hit.append((name, {k: v for k, v in m.groupdict().items() if v}))
                break
    out[s] = hit
    if time.time() - t > 150:
        break
print(起, len(out), time.time() - t, '慢', len(慢))
pickle.dump(out, open(f'/tmp/wc/hit_{起}.pkl', 'wb'))
