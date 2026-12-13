# -*- coding: utf-8 -*-
import collections, json, sys, tempfile, time
from pathlib import Path
G = Path('__internal__/語法模組')
sys.path[:0] = [str(G), str(G / '資訊句')]
from 分層 import 快驗 as Q
from 分層 import 全卡補驗 as B
基準 = '3f392aa1'
開關們 = {'關': [], 'R8I合後鏈': ['--R8I合後鏈'], '假設情境': ['--假設情境'], 'R8K': ['--R8K'], '全開': ['--R8I合後鏈', '--假設情境', '--R8K']}
夾 = Path(tempfile.mkdtemp(prefix='補驗1_'))
臂們 = []
for 路 in ('方言', '翻譯'):
    臂們.append((f'基準_{路}', 基準, Q.路們[路] + [f'--標籤=補驗1基{路}'], 路, '基準'))
    for n, f in 開關們.items():
        臂們.append((f'HEAD_{n}_{路}', None, Q.路們[路] + f + [f'--標籤=補驗1{n}{路}'], 路, n))
開 = set(Q.開發題())
結果 = {}
t0 = time.time()
並 = 4
for s in range(0, len(臂們), 並):
    批 = 臂們[s:s + 並]
    ps = [(x, *Q.開臂(x[0], x[1], None, None, x[2], 夾)) for x in 批]
    for x, p, o in ps:
        R, 主, mb = Q.讀臂(p, o)
        f = max(o.glob('result_*.json'), key=lambda q: q.stat().st_mtime)
        結果[x[0]] = {'開發': {k: v for k, v in R.items() if k in 開}, '保留': B._保留總數(f), '峰': mb, '主欄': 主}
        print(f'{time.time() - t0:7.0f}s 完 {x[0]} 峰 {mb} MB', flush=True)
報 = {'基準': 基準, '時間': time.strftime('%Y-%m-%d %H:%M'), '秒': round(time.time() - t0), '比': {}}
for 路 in ('方言', '翻譯'):
    for 舊, 新 in [(f'基準_{路}', f'HEAD_關_{路}')] + [(f'HEAD_關_{路}', f'HEAD_{n}_{路}') for n in 開關們 if n != '關']:
        A, Bn = (結果[舊]['開發'], 結果[新]['開發'])
        轉, 例 = Q.比(A, Bn)
        報['比'][f'{舊} → {新}'] = {'開發計': {'舊': dict(collections.Counter((v['判'] for v in A.values()))), '新': dict(collections.Counter((v['判'] for v in Bn.values())))}, '變動': dict(轉), '例': {k: v for k, v in 例.items()}, '保留總數': {'舊': 結果[舊]['保留'], '新': 結果[新]['保留']}}
out = G / '分層' / '全卡補驗1_結果.json'
out.write_text(json.dumps(報, ensure_ascii=False, indent=1), encoding='utf-8')
for k, v in 報['比'].items():
    print(k, '開發', v['開發計']['舊'], '→', v['開發計']['新'], '變動', v['變動'] or '無', '保留', v['保留總數']['舊'], '→', v['保留總數']['新'])
print('總秒', 報['秒'])
