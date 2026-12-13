# -*- coding: utf-8 -*-
import json
import os
import re
import sys
import time
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
根 = os.path.dirname(HERE)
sys.path.insert(0, 根)
sys.path.insert(0, os.path.join(根, '英文階梯'))
資料 = os.path.join(根, '資訊句', '自動放積木', '資料', 'gsm8k_train_官方.jsonl')

def 標答(a):
    s = a.split('####')[-1].strip().replace(',', '').replace('$', '')
    try:
        return F(s)
    except Exception:
        return None

def 路(過程):
    標 = [str(x) for x in 過程 or [] if str(x).startswith('（')]
    for x in reversed(標):
        if '樣板' in x or x.startswith('（DP：'):
            m = re.match('（(.*?)(?: 樣板)?）', x)
            return (m.group(1) if m else x)[:60]
    if 標:
        return 標[-1][1:].split('：')[0][:30]
    return '主讀法'

def 值等(v, g):
    try:
        return v is not None and g is not None and (F(str(v)) == g)
    except Exception:
        return False

def 一題(TJ, CS, h, d):
    g = 標答(d['answer'])
    r = TJ.讀(d['question'])
    主 = r['主']
    主答 = 主.get('value') if 主.get('status') == 'ok' else None
    rec = {'題號': h, '標答': str(g), '主值': None if 主答 is None else str(主答), '主對': 值等(主答, g), '主拒因': (主.get('拒因') or '')[:80] if 主答 is None else '', '路': 路(主.get('過程')), '來源': r.get('來源'), '吐表': bool(r['表']), '未轉因': (r.get('未轉因') or '')[:80] or None}
    因對 = False
    if r['表'] and (not r.get('丟失')):
        try:
            cs = CS.模擬(r['表'])[0]
            因對 = cs['判'] == '答' and 值等(cs['值'], g)
        except Exception:
            pass
    rec['因對'] = 因對
    rec['丟失'] = bool(r.get('丟失'))
    if rec['主對']:
        s = TJ.讀(d['question'], 停求解=True)
        rec['停解來源'] = s.get('來源')
        rec['停解吐表'] = bool(s['表'])
        rec['停解候選'] = s.get('停解候選')
        rec['停解未轉因'] = (s.get('未轉因') or '')[:80] or None
        判 = 值 = None
        if s['表']:
            try:
                cs = CS.模擬(s['表'])[0]
                判, 值 = (cs['判'], cs['值'])
                rec['停解拒因'] = (cs.get('拒因') or '')[:80] or None
            except Exception as ex:
                判, rec['停解拒因'] = ('拒', f'讀表 {type(ex).__name__}')
        rec['停解判'], rec['停解值'] = (判, None if 值 is None else str(值))
        rec['停解對'] = 判 == '答' and 值等(值, g)
    return rec

def 摘要(檔, 出):
    結 = [json.loads(l) for l in open(檔, encoding='utf-8') if l.strip()]
    對 = [x for x in 結 if x['主對']]
    停 = [x for x in 對 if x.get('停解對')]
    群 = {}
    for x in 對:
        k = x['路']
        g = 群.setdefault(k, {'主對': 0, '停解對': 0, '吐表': 0, '因對': 0, '缺口題': []})
        g['主對'] += 1
        g['停解對'] += bool(x.get('停解對'))
        g['吐表'] += bool(x.get('吐表'))
        g['因對'] += bool(x.get('因對'))
        if not x.get('停解對'):
            g['缺口題'].append(x['題號'])
    for g in 群.values():
        g['缺口'] = g['主對'] - g['停解對']
        g['缺口題'] = g['缺口題'][:12]
    排 = dict(sorted(群.items(), key=lambda kv: -kv[1]['缺口']))
    族 = {}
    for k, g in 群.items():
        f = k.split('·')[0]
        z = 族.setdefault(f, {'主對': 0, '停解對': 0, '缺口': 0, '樣板數': 0})
        z['主對'] += g['主對']
        z['停解對'] += g['停解對']
        z['缺口'] += g['缺口']
        z['樣板數'] += 1
    族 = dict(sorted(族.items(), key=lambda kv: -kv[1]['缺口']))
    摘 = {'題數': len(結), '主對': len(對), '吐表且主對': sum((x['吐表'] for x in 對)), '事實表重算對且主對': sum((x['因對'] for x in 對)), '停求解獨立解對且主對': len(停), '落實比例': f'{len(停)}/{len(對)} = {len(停) / max(len(對), 1):.1%}', '停解答錯': [x['題號'] for x in 對 if x.get('停解判') == '答' and (not x.get('停解對'))], '缺口大族（依缺口排）': 族, '缺口群（依缺口排）': 排}
    json.dump(摘, open(出, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in 摘.items() if not k.startswith('缺口')}, ensure_ascii=False))
    for k, z in list(族.items())[:10]:
        print('族', z['缺口'], z['主對'], z['停解對'], z['樣板數'], k)
    for k, g in list(排.items())[:15]:
        print(g['缺口'], g['主對'], g['停解對'], k)

def main():
    a = sys.argv[1:]
    檔 = os.path.join(HERE, '落實全量.jsonl')
    if '--輸出' in a:
        i = a.index('--輸出')
        檔 = os.path.join(HERE, a[i + 1])
        del a[i:i + 2]
    只 = None
    if '--只主對' in a:
        i = a.index('--只主對')
        只 = {json.loads(l)['題號'] for l in open(os.path.join(HERE, a[i + 1]), encoding='utf-8') if l.strip() and json.loads(l)['主對']}
        del a[i:i + 2]
    出 = 檔[:-len('.jsonl')] + '_摘要.json'
    if '--摘要' in a:
        摘要(檔, 出)
        return
    import 因果模擬轉接 as TJ
    import 因果模擬 as CS
    題 = [json.loads(l) for l in open(資料, encoding='utf-8') if l.strip()]
    起 = int(a[0]) if a else 0
    迄 = int(a[1]) if len(a) > 1 else len(題)
    已 = set()
    if os.path.exists(檔):
        已 = {json.loads(l)['題號'] for l in open(檔, encoding='utf-8') if l.strip()}
    t0 = time.time()
    n = 0
    with open(檔, 'a', encoding='utf-8') as f:
        for i in range(起, 迄):
            h = f'train-{i}'
            if h in 已 or (只 is not None and h not in 只):
                continue
            try:
                rec = 一題(TJ, CS, h, 題[i])
            except Exception as ex:
                rec = {'題號': h, '主對': False, '路': '例外', '吐表': False, '因對': False, '主拒因': f'例外 {type(ex).__name__}'}
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
            f.flush()
            n += 1
            if n % 200 == 0:
                print(i, n, round(time.time() - t0), flush=True)
    摘要(檔, 出)
if __name__ == '__main__':
    main()
