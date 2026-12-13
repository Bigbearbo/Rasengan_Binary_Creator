# -*- coding: utf-8 -*-
import sys, os, json, collections, glob, re
sys.dont_write_bytecode = True
from fractions import Fraction as F
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path[:0] = [G, G + '/資訊句']
import 解析 as J
from 分層 import 轉換層 as C, 方言 as D
方 = '方言' in sys.argv
包 = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '包3120題號.json'), encoding='utf-8')))
官 = {}
for i, l in enumerate(open(G + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8')):
    官[f'train-{i}'] = json.loads(l)['answer'].split('####')[-1].strip()
題 = {}
for f in glob.glob(G + '/正版卡/批次*_題目.jsonl'):
    for l in open(f, encoding='utf-8'):
        if l.strip():
            d = json.loads(l)
            題[d['題號']] = d
out = []
總 = collections.Counter()
因 = collections.Counter()
每批 = {}
for n in range(1, 16):
    f = G + f'/正版卡/批次{n}_寫手A.jsonl'
    c = collections.Counter()
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        k = x['題號']
        if not k.startswith('train-'):
            c['非train'] += 1
            continue
        try:
            ps = None
            ps = (D.讀卡 if 方 else J.parse)(x['卡'])
            r = C.答(ps, 開=C.全功能, 行守門=C.層守門(ps))
        except Exception as e:
            r = {'status': '炸', 'reason': repr(e)[:60]}
        標 = 官.get(k)
        if r['status'] != 'ok':
            v = '拒'
            因[re.sub('[：（].*', '', str(r.get('reason')))[:14]] += 1
        elif 標 is None:
            v = '無標答'
        else:
            try:
                v = '對' if F(r['value']) == F(str(標).replace(',', '')) else '錯'
            except Exception:
                v = '錯'
        c[v] += 1
        總[v] += 1
        out.append({'題號': k, '批次': n, '判': v, '答': r.get('value'), '標答': None if 標 is None else str(標), '拒因': str(r.get('reason') or ''), '在3120包裡': k in 包, '暫定': [u['編號'] for u in r.get('暫定') or []] or [u['編號'] for u in (ps[0].get('方言暫定') if 方 and ps else None) or []]})
    每批[n] = dict(c)
for n, c in 每批.items():
    print('批次', n, c)
暫計 = collections.defaultdict(collections.Counter)
for o in out:
    for u in o['暫定']:
        暫計[u][o['判']] += 1
for u, c in sorted(暫計.items()):
    print('暫定規則', u, dict(c), [o['題號'] for o in out if u in o['暫定']])
print('合計', dict(總))
print('拒因', 因.most_common(14))
print('在3120包裡的：', collections.Counter((o['判'] for o in out if o['在3120包裡'])), '｜不在包裡的：', collections.Counter((o['判'] for o in out if not o['在3120包裡'])))
json.dump({'每批': 每批, '合計': dict(總), '拒因': 因.most_common(), '逐題': out}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'result_方言.json' if 方 else 'result_直接讀.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
import time
try:
    版 = re.search('版本 = "([^"]+)"', open(os.path.join(G, '積木架構', '插件', '分層核心.py'), encoding='utf-8').read()).group(1)
except Exception:
    版 = '未知'
台 = time.gmtime(time.time() + 8 * 3600)
留 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '逐版')
os.makedirs(留, exist_ok=True)
json.dump({'分層版本': 版, '暫定規則': {u: dict(c) for u, c in 暫計.items()}, '時間': time.strftime('%Y-%m-%d %H:%M', 台), '讀法': '方言' if 方 else '直接讀', '每批': 每批, '合計': dict(總), '拒因': 因.most_common(), '逐題': out}, open(os.path.join(留, f"result_{('方言' if 方 else '直接讀')}_v{版}_{time.strftime('%Y%m%d_%H%M', 台)}.json"), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('另存：逐版/', '分層', 版)
