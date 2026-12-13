# -*- coding: utf-8 -*-
import json, os, sys, re, time, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組')
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
版, 集 = (sys.argv[1], sys.argv[2])
p = os.path.join(HERE, '英文讀解_省略還原_原.py' if 版 == '原' else '英文讀解_省略還原.py')
if not os.path.exists(p):
    p = os.path.join(M, '英文讀解_省略還原.py')
sp = importlib.util.spec_from_file_location('英文讀解_省略還原', p)
md = importlib.util.module_from_spec(sp)
sys.modules['英文讀解_省略還原'] = md
sp.loader.exec_module(md)
import 英文讀解 as E
if 集 == '卡':
    Q = [(d['id'], d['question'], d.get('answer')) for d in json.load(open(os.path.join(M, '工具', '合併回歸卡_題.json'), encoding='utf-8'))['cards']]
else:
    Q = [(d['題號'], d['題目'], d['標答']) for d in (json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf-8') if l.strip())][int(sys.argv[3]):int(sys.argv[4])]
出 = f'主補_{版}_{集}.jsonl'
做 = {json.loads(l)['id'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()
for k, q, a in Q:
    if k in 做:
        continue
    if time.time() - t0 > float(os.environ.get('秒', '150')):
        break
    try:
        r = E.解(re.sub('\\s+', ' ', q).strip())
        v = r.get('value') if r.get('status') == 'ok' else None
        因 = (r.get('拒因') or '')[:80]
    except Exception as e:
        v, 因 = (None, '例外 ' + repr(e)[:60])
    f.write(json.dumps({'id': k, '答': str(v), '標': str(a), '因': 因}, ensure_ascii=False) + '\n')
    f.flush()
f.close()
print(版, 集, sum((1 for _ in open(出))), '/', len(Q))
