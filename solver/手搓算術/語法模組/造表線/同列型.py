# -*- coding: utf-8 -*-
import json, os, sys, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
import 造表2 as Z
哪 = sys.argv[1]
if 哪 == 'gpt':
    Q = [d['題目'] for d in (json.loads(l) for l in open(os.path.join(HERE, 'GPT開發題.jsonl'), encoding='utf-8') if l.strip())]
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    Q = [全[int(json.loads(l)['題號'].split('-')[1])]['question'] for l in open(os.path.join(HERE, '句級結果.jsonl'))]

def 型(L):
    L = L.split('#')[0].strip()
    L = re.sub('^t\\d+ ', 't ', L)
    L = re.sub('@t\\d+', '@t', L)
    L = re.sub('(人|處)\\d+', 'E', L)
    L = re.sub('物\\d+', 'O', L)
    L = re.sub('[xy]\\d+=\\?', 'Y', L)
    L = re.sub('x\\d+=[\\d./]+', 'N', L)
    L = re.sub('\\b[xy]\\d+\\b', 'V', L)
    L = re.sub('倍 [\\d./]+', '倍 n', L)
    return L
帳 = collections.defaultdict(collections.Counter)
原寫 = Z._寫態

def 寫(T, s):
    n0, w0 = (len(T.行), len(Z.走過))
    try:
        return 原寫(T, s)
    finally:
        枝 = [x for x in Z.走過[w0:] if x[0] not in ('還原', '態')]
        列 = tuple(sorted({型(L) for L in T.行[n0:] if not L.startswith('量 ')}))
        if 枝 and 列:
            for b in 枝:
                帳[列][tuple(b)] += 1
Z._寫態 = 寫
for q in Q:
    try:
        Z.造(re.sub('\\s+', ' ', q).strip())
    except Exception:
        pass
print(哪, '列型', len(帳), '｜兩枝以上寫同一型的', sum((1 for c in 帳.values() if len(c) >= 2)))
for 列, c in sorted(帳.items(), key=lambda kv: -len(kv[1])):
    if len(c) < 2:
        continue
    print(' ｜'.join(列)[:150])
    print('     ', [(f'{a}·{b}', n) for (a, b), n in c.most_common(8)])
