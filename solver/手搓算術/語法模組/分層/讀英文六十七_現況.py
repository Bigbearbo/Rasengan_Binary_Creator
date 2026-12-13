# -*- coding: utf-8 -*-
import json
import re
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
群表 = Path('__internal__/A1八二_群表.jsonl')
清單 = MOD / '英文階梯' / '高級訂正_問句層清單.jsonl'

def 粗分(q):
    t = q.lower()
    if re.search('%|percent|fraction|half|third|quarter|/\\d', t):
        return '比例'
    if re.search('\\$|cost|price|pay|spend|spent|earn|dollar|cents|sell|sold|buy|bought', t):
        return '單價'
    if re.search('per hour|per minute|mph|miles|speed|hour|minute|rate', t):
        return '速率'
    if re.search('times as|more than|less than|fewer|twice', t):
        return '倍數'
    return '其他'

def main():
    a = sys.argv
    出 = a[a.index('--出') + 1]
    題 = {}
    for d in map(json.loads, open(群表, encoding='utf-8')):
        if d['拒因'] == '問句讀不出所求':
            題[d['尺'], d['題號']] = (d['題'], d['標'], '群表')
    for d in map(json.loads, open(清單, encoding='utf-8')):
        k = ('隨機開發', d['題號'])
        if k not in 題:
            題[k] = (d['題'], d['標'], '419')
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    解 = 服.遠端解(服.連線檔(), None, {})
    print(f'服務 {解.程式版[:12]}；{len(題)} 題', flush=True)
    t0 = time.time()
    with open(出, 'w', encoding='utf-8') as f:
        for (尺, 號), (q, g, 源) in 題.items():
            try:
                r = 解(q)
            except Exception as e:
                r = {'答': None, '欄': '拒', '路': f'例外 {e}', '步驟': [], '拒因': None}
            答 = r['答'] if r['欄'] == '主' else None
            j = 倍._判(尺, 答, g, r['步驟'])
            f.write(json.dumps({'尺': 尺, '題號': 號, '源': 源, '粗': 粗分(q), '題': q, '標': g, '判': j, '欄': r['欄'], '路': r['路'], '答': None if r['答'] is None else str(r['答']), '拒因': r.get('拒因')}, ensure_ascii=False, default=str) + '\n')
            f.flush()
    print(f'完成 {time.time() - t0:.0f}s', flush=True)
if __name__ == '__main__':
    main()
