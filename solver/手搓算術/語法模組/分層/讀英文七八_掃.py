# -*- coding: utf-8 -*-
import json
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import 讀英文七六_掃 as 掃

def _題們():
    入 = 掃._參('--入')
    if 入:
        for d in map(json.loads, open(入, encoding='utf-8')):
            yield (d['尺'], d['題號'], d['題'], d['標'])
        return
    import 引擎
    for 號, q, g, _ in [] if '--只orca' in sys.argv else 引擎.題集('隨機開發'):
        if 號 != 'train-373':
            yield ('隨機開發', 號, q, g)
    池 = json.load(open(MOD / '英文階梯' / 'orca池.json', encoding='utf-8'))
    標 = {r[0]: r[1] for r in 池['列'] if not r[2]}
    n, 上 = (0, int(掃._參('--orca', '1000')))
    for l in open(池['原始檔'], encoding='utf-8'):
        d = json.loads(l)
        if d['id'] not in 標:
            continue
        n += 1
        if n > 上:
            return
        yield ('Orca', d['id'], d['question'], str(標[d['id']]))

def main():
    import 服務量測 as 服
    出 = 掃._參('--出') or sys.exit('要 --出')
    開關 = {}
    a = sys.argv
    for i, x in enumerate(a):
        if x == '--開關':
            名, _, 值 = a[i + 1].partition('=')
            開關[名] = 值 == '1'
    解 = 服.遠端解(服.連線檔(), None, 開關)
    print(f'服務 程式 {解.程式版[:12]}／規則 {解.規則版[:12]}；開關 {開關}', flush=True)
    t0 = time.time()
    n = 0
    with open(出, 'w', encoding='utf-8') as f:
        for 尺, 號, q, g in _題們():
            try:
                r = 解(q)
            except Exception as e:
                print(f'服務失敗（停手）{尺} {號}：{type(e).__name__} {e}', flush=True)
                return 1
            答 = r.get('答') if r.get('欄') == '主' else None
            判 = '拒' if 答 is None else '對' if 掃._同(答, g) else '錯'
            f.write(json.dumps({'尺': 尺, '題號': 號, '題': q, '標': g, '判': 判, '答': None if 答 is None else str(答), '拒因': r.get('拒因'), '路': r.get('路')}, ensure_ascii=False, default=str) + '\n')
            f.flush()
            n += 1
            if n % 200 == 0:
                print(f'  {n} 題 {time.time() - t0:.0f}s', flush=True)
    print(f'完成 {n} 題 {time.time() - t0:.0f}s；程式 {解.程式版[:12]}', flush=True)
    return 0
if __name__ == '__main__':
    sys.exit(main())
