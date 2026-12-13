# -*- coding: utf-8 -*-
import json
import os
import sys
import time
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent.parent
分層 = G / '分層'
卡層 = HERE / '結果' / '讀回卡.jsonl'
螺層 = HERE / '結果' / '讀回卡_螺旋語.jsonl'
跑們 = []
for 路 in (['--方言'], []):
    跑們.append(路 + ['--只問未知', '--標籤=變數句基準'])
    跑們.append(路 + ['--只問未知', f'--卡檔={卡層}', '--標籤=變數句'])
    跑們.append(路 + ['--只問未知', f'--卡檔={螺層}', '--標籤=變數句'])

def 檔名(a):
    方 = '_方言' if '--方言' in a else ''
    卡 = next((x.split('=', 1)[1] for x in a if x.startswith('--卡檔=')), None)
    標 = next((x.split('=', 1)[1] for x in a if x.startswith('--標籤=')))
    return 分層 / (f'result_正版卡全部{方}_只問未知' + (f'_卡檔{Path(卡).stem}' if 卡 else '') + f'_{標}.json')

def 主欄(d):
    ks = [k for k in d['結果'] if not k.endswith('（拆不了另報）')]
    return d['結果'][ks[-1]]['逐題（不含批次2）']

def 讀回卡太舊():
    卡夾 = G / '正版卡'
    來 = [卡夾 / '所求覆寫_v1.jsonl', 卡夾 / '事實補行_v1.jsonl', 卡夾 / '假設情境_v1.jsonl', HERE / '量圓回.py']
    壞 = []
    for 檔, 源 in ((卡層, 來), (螺層, 來 + [HERE / '量螺旋語.py'])):
        if not 檔.exists():
            壞.append(f'{檔.name} 不存在')
            continue
        舊於 = [s.name for s in 源 if s.exists() and s.stat().st_mtime > 檔.stat().st_mtime]
        if 舊於:
            壞.append(f"{檔.name} 比 {'、'.join(舊於)} 舊")
    return 壞

def 比():
    if (壞 := 讀回卡太舊()):
        print('警告：讀回卡可能不是主鏈吃的那張（先重跑 量圓回.py／量螺旋語.py）：', 壞, flush=True)
    out = {}
    for 路名, 路 in (('方言', ['--方言']), ('翻譯', [])):
        基 = 主欄(json.loads(檔名(路 + ['--標籤=變數句基準']).read_text(encoding='utf-8')))
        for 層名, f in (('卡層', 卡層), ('螺旋語層', 螺層)):
            新 = 主欄(json.loads(檔名(路 + [f'--卡檔={f}', '--標籤=變數句']).read_text(encoding='utf-8')))
            開發 = {json.loads(l)['題號'] for l in f.read_text(encoding='utf-8').splitlines() if l.strip()}
            同, 異 = (0, [])
            for k in sorted(開發):
                a, b = (基.get(k), 新.get(k))
                if a is None or b is None:
                    continue
                if a['判'] == b['判'] and str(a.get('值')) == str(b.get('值')):
                    同 += 1
                else:
                    異.append({'題號': k, '原卡': [a['判'], a.get('值'), (a.get('拒因') or '')[:60]], '讀回卡': [b['判'], b.get('值'), (b.get('拒因') or '')[:60]]})
            計 = {'對': sum((1 for k in 開發 if 新.get(k, {}).get('判') == '對')), '基準對': sum((1 for k in 開發 if 基.get(k, {}).get('判') == '對'))}
            out[f'{路名}／{層名}'] = {'比對題數': 同 + len(異), '答案相同': 同, '不同': len(異), '對（讀回卡）': 計['對'], '對（原卡）': 計['基準對'], '不同的題': 異[:60]}
            print(路名, 層名, '比', 同 + len(異), '同', 同, '異', len(異), '對', 計['基準對'], '→', 計['對'])
    json.dump(out, open(HERE / '結果' / '主鏈比對.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    if '--只比' not in sys.argv:
        if (舊 := 讀回卡太舊()):
            raise SystemExit(f'讀回卡比疊加檔／產生程式舊，先重跑 分層\\變數句\\量圓回.py、量螺旋語.py 再比：{舊}')
        sys.path.insert(0, '__internal__/團隊系統')
        import 安全啟動
        from 排程守門 import 守門
        守門('跑主鏈比對', '量_正版卡全部 只問未知 方言＋翻譯：基準／卡層讀回／螺旋語讀回（6 趟）', mb=500, 分=40)
        記夾 = HERE / '結果' / '跑主鏈比對_log'
        壞 = []
        import subprocess
        sha = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=G, capture_output=True, text=True).stdout.strip()
        if not sha:
            raise SystemExit('取不到 HEAD sha，不跑')
        print('六趟同鎖', sha[:8], flush=True)
        for i, a in enumerate(跑們):
            if '--只螺旋語' in sys.argv and '讀回卡_螺旋語' not in ' '.join(a):
                continue
            t = time.time()
            跑號 = f'跑主鏈比對_{sha[:8]}_{i + 1}_{int(t)}'
            try:
                rc, 文 = 安全啟動.跑([sys.executable, '-B', '-X', 'utf8', '__internal__/鎖版跑.py', f'--版={sha}', str(分層 / '量_正版卡全部.py')] + a, 記夾 / f'趟{i + 1}.log', 40 * 60, cwd=G, env=dict(os.environ, PYTHONIOENCODING='utf-8', 量跑號=跑號), 排程=False)
            except 安全啟動.逾時 as e:
                rc, 文 = ('逾時', str(e))
            print(' '.join(a), 'rc', rc, '秒', round(time.time() - t), flush=True)
            if rc:
                print(文[-800:], flush=True)
                壞.append((' '.join(a), f'rc {rc}'))
            elif not 檔名(a).exists() or 檔名(a).stat().st_mtime < t - 1:
                壞.append((' '.join(a), '沒寫出這次的結果檔'))
            else:
                _d = json.loads(檔名(a).read_text(encoding='utf-8'))
                版 = _d.get('版') or {}
                if 版.get('commit') != sha or not 版.get('鎖版'):
                    壞.append((' '.join(a), f"結果檔版 {版.get('commit')}／鎖版 {版.get('鎖版')}，不是 {sha[:8]}"))
                elif _d.get('跑號') != 跑號:
                    壞.append((' '.join(a), f"結果檔跑號 {_d.get('跑號')!r} 不是這趟 {跑號}"))
        if 壞:
            raise SystemExit(f'有 {len(壞)} 趟沒跑成，不比對（免得讀到舊結果）：{壞}')
    比()
