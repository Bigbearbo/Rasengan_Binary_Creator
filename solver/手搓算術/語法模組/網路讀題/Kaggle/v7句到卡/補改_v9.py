# -*- coding: utf-8 -*-
import argparse, json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 改寫_v8 as R
import 標記_v8 as M
import 建資料_v8 as B
補 = HERE / '改寫快取_補.jsonl'
模型們 = ['moonshotai/kimi-k3.1-pro', 'z-ai/glm-5.3-flash', 'nvidia/nemotron-3.5-lightning-30b-a3b']

def 讀(p):
    d = {}
    if p.exists():
        for l in p.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                d[x['key']] = x
    return d

def 過(句, 舊, x):
    return x is not None and B.檢查(句, 舊, [l.strip().rstrip('.') for l in x['新卡']]) is None

def 問(text):
    for m in 模型們:
        try:
            return (R.pool.ask('nvidia', text, model=m, max_tokens=3000, timeout=150, no_think=True), m)
        except Exception as e:
            print('  ', m, '失敗', str(e)[:100], flush=True)
            time.sleep(5)
    return (None, None)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--批', type=int, default=2)
    ap.add_argument('--上限', type=int, default=0)
    a = ap.parse_args()
    主, 已補 = (讀(R.快取), 讀(補))
    待 = []
    for g, rows in M.組們().items():
        for k, 題, 句, cards in rows:
            f = M.旗(句, cards)
            if not f:
                continue
            key = f'{g}|{k}'
            舊 = M.行們(cards)
            if 過(句, 舊, 主.get(key)) or 過(句, 舊, 已補.get(key)):
                continue
            待.append((key, 題, 句, 舊, sorted(f)))
    if a.上限:
        待 = 待[:a.上限]
    print('待補改', len(待), flush=True)
    ok = bad = 擋 = 0
    with open(補, 'a', encoding='utf-8') as w:
        for i in range(0, len(待), a.批):
            批 = 待[i:i + a.批]
            items = [{'id': str(j), 'problem': 題[:1500], 'sentence': 句, 'old_cards': cards, 'flags': f} for j, (k, 題, 句, cards, f) in enumerate(批)]
            text = R.規則 + '\nIMPORTANT: numbers from OTHER sentences of the problem must never appear in your cards.\n\nItems:\n' + json.dumps(items, ensure_ascii=False)
            可, text2, why = R.隱私篩.check(text, max_len=20000)
            if not 可:
                擋 += len(批)
                continue
            t, who = 問(text2)
            got = R.解(t)
            for j, (k, 題, 句, cards, f) in enumerate(批):
                if isinstance(got.get(str(j)), list):
                    x = {'key': k, '新卡': [str(y) for y in got[str(j)]], '舊卡': cards, '旗': f, '模型': who}
                    w.write(json.dumps(x, ensure_ascii=False) + '\n')
                    ok += 過(句, cards, x)
                else:
                    bad += 1
            w.flush()
            if i // a.批 % 10 == 0:
                print(f'{i + len(批)}/{len(待)} 過檢查 {ok} 缺 {bad} 擋 {擋} ({who})', flush=True)
    print(f'完成 {len(待)}：過檢查 {ok} 缺 {bad} 擋 {擋}', flush=True)
if __name__ == '__main__':
    main()
