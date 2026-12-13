# -*- coding: utf-8 -*-
import json
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from 取題 import 是保留
from 抽題 import 載帳本

def 讀逐題(d):
    出 = {}
    for 臂, r in d['結果'].items():
        for k, v in r.get('逐題（不含批次2）', {}).items():
            if k not in 出 or 出[k]['判'] != '對':
                出[k] = v
    return 出

def 主(路徑, 批=None, 鼠路徑=None, 出=None):
    d = json.loads(Path(路徑).read_text(encoding='utf-8'))
    逐 = 讀逐題(d)
    鼠 = {}
    if 鼠路徑 and Path(鼠路徑).exists():
        鼠 = json.loads(Path(鼠路徑).read_text(encoding='utf-8')).get('結果', {})
    批題 = None
    if 批:
        批題 = {k for 名, 資料 in 載帳本()['塊'].items() if 名.startswith(批) for k in 資料['題號']}
    行 = []
    籠統 = 0
    for k, v in sorted(逐.items(), key=lambda kv: int(re.sub('\\D', '', kv[0]) or 0)):
        if 批題 is not None and k not in 批題:
            continue
        if 是保留(k):
            continue
        if v['判'] == '拒':
            因 = str(v.get('拒因') or '')
            if 因 == '解不出（資料不足）':
                籠統 += 1
            s = 因
            h = 鼠.get(k)
            if h and h.get('判') == '拒':
                s += '｜倉鼠：' + str(h.get('規劃拒') or h.get('回話') or '')[:160]
            行.append(f"{k}｜標答 {v.get('標')}｜拒｜{s}")
        elif v['判'] == '對':
            行.append(f"{k}｜標答 {v.get('標')}｜對 {v.get('值')}" + (f"｜{v['推測']}" if v.get('推測') else ''))
        else:
            行.append(f"{k}｜標答 {v.get('標')}｜錯 {v.get('值')}" + (f"｜{v['推測']}" if v.get('推測') else ''))
    文 = '\n'.join(行) + '\n'
    if 出:
        Path(出).write_text(文, encoding='utf-8')
    n拒 = sum((1 for l in 行 if '｜拒｜' in l))
    print(f'列 {len(行)} 題（拒 {n拒}）；仍只寫「解不出（資料不足）」籠統拒因：{籠統} 題')
    return 文
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        raise SystemExit(__doc__)
    g = lambda f: a[a.index(f) + 1] if f in a else None
    主(a[0], g('--批'), g('--倉鼠'), g('--出'))
