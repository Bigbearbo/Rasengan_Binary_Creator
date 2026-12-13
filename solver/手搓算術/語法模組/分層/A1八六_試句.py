# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

def 主():
    import A1倍數表_量 as 倍
    import 服務量測 as 服
    候 = json.load(open(sys.argv[1], encoding='utf-8'))
    底 = {(r['尺'], r['題號']): r for r in (json.loads(l) for l in open('__internal__/A1八五_修後_逐題.jsonl', encoding='utf-8') if l.strip())}
    解 = 服.遠端解(服.連線檔(), None, {})
    import 題身卡點分群 as 分
    from 引擎服務 import 呼叫 as 呼
    連線 = 分.連線
    狀 = 呼(連線, '/status', {}, timeout=15)
    題庫 = {}
    for c in 候:
        尺, 號 = (c['尺'], c['題號'])
        if 尺 not in 題庫:
            題庫[尺] = {x[0]: x for x in 倍.題們(尺)}
        x = 題庫[尺].get(號)
        r = 底.get((尺, 號))
        if not x or not r:
            print('找不到', 尺, 號)
            continue
        q, g = (x[1], x[2])
        舊 = c.get('舊') or r['讀不出句'][0]
        if 舊 not in q:
            print('舊句不在題文', 尺, 號, 舊[:40])
            continue
        q2 = q.replace(舊, c['新'], 1)
        try:
            a = 解(q2)
            回 = 呼(連線, '/er', {'question': q2, 'rules': 狀['rules']})['result']['r']
        except Exception as e:
            print(f'服務失敗（停手）最後一題 {尺} {號}：{e}')
            return
        答 = a['答'] if a['欄'] == '主' else None
        j = 倍._判(尺, 答, g, a['步驟'])
        全 = 分.全卡點(回.get('過程') or [], 回.get('通報') or [])
        print(f"{尺}:{號} 判={j} 答={答} 標={g}｜讀不出 {len(全)} 拒因={(回.get('拒因') or '')[:40]}｜{舊[:40]} → {c['新'][:50]}", flush=True)
if __name__ == '__main__':
    主()
