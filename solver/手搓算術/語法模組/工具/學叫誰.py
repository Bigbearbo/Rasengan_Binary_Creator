# -*- coding: utf-8 -*-
import collections
import json
import math
import random
import re
import sys
from pathlib import Path
根 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(根))
不算 = ('疑', '不懂', '沒用', '沒乘')
最少 = 60

def 部件們() -> dict:
    return {k: p for k, p in json.loads((根 / '部件登記.json').read_text(encoding='utf-8'))['部件'].items() if '輪' in p and p['收'] == '一句'}

def 記(題檔, 出):
    from 概念 import 傳行
    import 題文正規
    n = 0
    with open(出, 'a', encoding='utf-8') as f:
        for l in open(題檔, encoding='utf-8'):
            d = json.loads(l)
            句 = [s for s in 題文正規.切句(d.get('題目') or d['題'], '縮寫合併') if not s.strip().endswith('?')]
            if not 句:
                continue
            try:
                b = 傳行.傳(句)
            except Exception:
                continue
            f.write(json.dumps({'句': [sorted(傳行.記號們(x)) for x in b.基本], '用': sorted({(p, k) for p, k, r in b.行 if r.split('｜', 1)[0] not in 不算})}, ensure_ascii=False) + '\n')
            n += 1
    print('記了 %d 題' % n)

def 例們(列, 名, 收):
    for d in 列:
        用 = {k for p, k in d['用'] if p == 名}
        if 收 == '一句':
            yield from ((x, i in 用) for i, x in enumerate(d['句'], 1))
        else:
            yield (sorted(set().union(*d['句'])), bool(用))

def 學一支(例: list):
    正 = sum((y for _, y in 例))
    if 正 < 最少:
        return None
    分, 底, r = (collections.defaultdict(float), 0.0, random.Random(0))
    重, 例 = (min(20, max(1, (len(例) - 正) / 正)), list(例))
    for 輪 in range(12):
        r.shuffle(例)
        步 = 0.1 / (1 + 輪 / 3)
        for x, y in 例:
            s = 底 + sum((分[f] for f in x))
            g = (1 / (1 + math.exp(-max(-30, min(30, s)))) - y) * (重 if y else 1) * 步
            底 -= g
            for f in x:
                分[f] -= g + 步 * 0.001 * 分[f]
    s們 = sorted((底 + sum((分[f] for f in x)) for x, y in 例 if y))
    return {'門': round(s們[len(s們) // 200] - 4.0, 3), '底': round(底, 3), '分': {k: round(v, 3) for k, v in sorted(分.items()) if abs(v) >= 0.02}, '見過': 正}

def 該問(t, x) -> bool:
    return t is None or t['底'] + sum((t['分'].get(f, 0) for f in x)) >= t['門']

def 學(檔們, 出):
    列 = [json.loads(l) for p in 檔們 for l in open(p, encoding='utf-8')]
    驗 = [d for i, d in enumerate(列) if i % 5 == 4]
    練 = [d for i, d in enumerate(列) if i % 5 != 4]
    表 = {}
    for 名, p in 部件們().items():
        試 = list(例們(驗, 名, p['收']))
        t = 學一支(list(例們(練, 名, p['收'])))
        print('%s：叫 %d／%d，漏 %d／%d' % (名, sum((該問(t, x) for x, _ in 試)), len(試), sum((y and (not 該問(t, x)) for x, y in 試)), sum((y for _, y in 試))) + ('' if t else '（經驗不夠，每次都問）'))
        if t:
            表[名] = 學一支(list(例們(列, 名, p['收'])))
    Path(出).write_text(json.dumps({'說明': '工具/學叫誰.py 從執行紀錄學的，不要手改；重學就好。記號只有種類，沒有英文字。', '題數': len(列), '部件': 表}, ensure_ascii=False, indent=1), encoding='utf-8')
    print('%d 題 → %s' % (len(列), 出))
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['記'] and len(a) == 3:
        記(a[1], a[2])
    elif a[:1] == ['學'] and len(a) > 1:
        出 = a[a.index('--出') + 1] if '--出' in a else str(根 / '叫誰.json')
        學([x for x in a[1:] if x not in ('--出', 出)], 出)
    else:
        sys.exit(__doc__)
