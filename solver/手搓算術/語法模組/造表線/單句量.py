# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
import 英文讀解_省略還原
import 造表2 as Z
哪 = sys.argv[1]
秒 = float(sys.argv[2]) if len(sys.argv) > 2 else 150
舊 = {json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, f'掛接對照_{哪}.jsonl'))}
if 哪 == 'gpt':
    Q = {d['題號']: d['題目'] for d in (json.loads(l) for l in open(os.path.join(HERE, 'GPT開發題.jsonl'), encoding='utf-8') if l.strip())}
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    Q = {k: 全[int(k.split('-')[1])]['question'] for k in 舊}
原 = Z._寫
本 = []

def 寫(T, s, *a, **k):
    try:
        r = 原(T, s, *a, **k)
        本.append((s, None))
        return r
    except Z.Z.放棄 as e:
        本.append((s, str(e)))
        return None
Z._寫 = 寫
句數 = 懂 = 0
全懂 = 0
題 = 0
因 = collections.Counter()
例 = collections.defaultdict(list)
明 = []
t0 = time.time()
前段 = collections.Counter()
for k in 舊:
    if time.time() - t0 > 秒:
        print('沒跑完')
        break
    q = re.sub('\\s+', ' ', Q[k]).strip()
    del 本[:]
    try:
        v, 表 = Z._解一次(q)
    except Exception as e:
        v, 表 = (None, '例外 ' + repr(e)[:50])
    題 += 1
    if not 本:
        前段[re.split('[：(（\\n]', str(表))[0][:22]] += 1
        continue
    句數 += len(本)
    n懂 = sum((1 for _s, e in 本 if e is None))
    懂 += n懂
    if n懂 == len(本):
        全懂 += 1
    for s, e in 本:
        if e:
            m = re.match('有記號沒被格子取走（(.+?)[：）]', e)
            kk = '記號·' + m.group(1)[:10] if m else re.split('[：(（]', e)[0][:22]
            因[kk] += 1
            if len(例[kk]) < 40:
                例[kk].append(s)
    明.append({'題號': k, '句': [[s, e] for s, e in 本], '答': None if v is None else str(v)})
json.dump({'例': 例, '明': 明}, open(os.path.join(HERE, f'單句量_{哪}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(哪, '題', 題, '｜走到逐句讀的題', len(明), '｜句', 句數, '讀懂', 懂, f'({懂 * 100 / max(句數, 1):.1f}%)', '｜每句都懂的題', 全懂)
print('沒走到逐句讀：', 前段.most_common(8))
print('讀不懂的原因：', 因.most_common(25))
