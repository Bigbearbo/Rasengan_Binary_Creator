# -*- coding: utf-8 -*-
import sys, os, json, collections
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import 經驗庫 as E
G = os.path.expanduser('~/mnt/Agent共用/專案/手搓算術/語法模組')
卡 = E.讀卡檔(G + '/正版卡/正版卡_共用.jsonl', G + '/讀題統合v2_視窗Claude/盲寫25/正版卡_視窗Claude_盲寫25.jsonl')
K = E.建(卡)
print('卡', len(卡), '句子經驗', len(K.條), '其中問句', sum((e['問句'] for e in K.條)))
頭 = lambda c: tuple(sorted((k for k, _ in c)))
hit1 = hit3 = n = 0
ex = []
miss = []
for e in K.條:
    if e['問句']:
        continue
    r = K.查(e['原句'], k=3, 排除題號=e['題號'], 只要問句=False)
    if not r:
        continue
    n += 1
    a = 頭(e['概念'])
    h1 = 頭(tuple(r[0]['概念'])) == a
    h3 = any((頭(tuple(x['概念'])) == a for x in r))
    hit1 += h1
    hit3 += h3
    if h1 and len(ex) < 4 and (r[0]['分'] > 0.5):
        ex.append((e['原句'], e['讀法'], r[0]['原句'], r[0]['讀法'], r[0]['分']))
    if not h3 and len(miss) < 3:
        miss.append((e['原句'], e['讀法'], r[0]['原句'], r[0]['讀法']))
print(f'留一題法：敘述句 {n}；最像的 1 句概念組合相同 {hit1}（{hit1 / n:.0%}）；前 3 句裡有相同的 {hit3}（{hit3 / n:.0%}）')
c = collections.Counter((頭(e['概念']) for e in K.條 if not e['問句']))
print('最常見的概念組合', c.most_common(6))
base = c.most_common(1)[0][1] / n
print(f'瞎猜最常見那一種的命中率 {base:.0%}')
for x in ex:
    print('\n新句:', x[0])
    print('  正解:', x[1])
    print('  找到:', x[2], '分', x[4])
    print('  它的讀法:', x[3])
print('\n--找不到的例')
for x in miss:
    print('新句:', x[0])
    print('  正解:', x[1])
    print('  找到:', x[2])
    print('  它的讀法:', x[3])
json.dump({'敘述句': n, 'top1': hit1, 'top3': hit3, '瞎猜基準': base}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'result_經驗庫_留一題.json'), 'w'), ensure_ascii=False)
import re
KW = {'have', 'rate', 'price', 'change', 'transfer', 'equation', 'ratio', 'each', 'buy', 'sell', 'cost', 'differ', 'times', 'partof', 'share', 'subset', 'convert', 'default', 'goal', 'count', 'add', 'sub', 'mul', 'div', 'neg', 'ask', 'lost', 'duration', 'quantity', 'start', 'now'}

def 形(lines):
    out = []
    for l in lines:
        t = re.sub('\\d+(?:\\.\\d+)?(?:/\\d+)?', 'N', l)
        t = re.sub("[A-Za-z][A-Za-z' .-]*", lambda m: m.group(0).strip() if m.group(0).strip() in KW else '_', t)
        out.append(re.sub('\\s+', '', t))
    return tuple(sorted(out))
h1 = h3 = n = 0
c = collections.Counter()
for e in K.條:
    if e['問句']:
        continue
    r = K.查(e['原句'], k=3, 排除題號=e['題號'], 只要問句=False)
    if not r:
        continue
    n += 1
    a = 形(e['讀法'])
    c[a] += 1
    h1 += 形(r[0]['讀法']) == a
    h3 += any((形(x['讀法']) == a for x in r))
b = c.most_common(1)[0]
print(f'\n形狀量法：敘述句 {n}；最像 1 句形狀相同 {h1}（{h1 / n:.0%}）；前 3 句有相同 {h3}（{h3 / n:.0%}）；瞎猜最常見形狀 {b[1] / n:.0%}（{b[0]}）；不同形狀共 {len(c)} 種')
json.dump({'敘述句': n, '概念組合': {'top1': hit1, 'top3': hit3, '瞎猜基準': base}, '形狀': {'top1': h1, 'top3': h3, '瞎猜基準': b[1] / n, '形狀種數': len(c)}}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'result_經驗庫_留一題.json'), 'w'), ensure_ascii=False)
