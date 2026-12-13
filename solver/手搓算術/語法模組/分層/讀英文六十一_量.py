# -*- coding: utf-8 -*-
import os
import random
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
團隊 = Path('__internal__/團隊系統')
保留 = ('驗收半', '隨機驗收')

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def 題們(名):
    import A1倍數表_量 as 倍
    if 名 in 保留:
        import 引擎
        return [(x[0], x[1], x[2]) for x in 引擎.題集(名)]
    return [(x[0], x[1], x[2]) for x in 倍.題們(名)]

def _跑(層, q, 名, g):
    import A1倍數表_量 as 倍
    if 層 == '引擎':
        import 引擎
        try:
            r = 引擎.解(q)
        except Exception as e:
            return ('拒', f'例外 {e}')
        答 = r['答'] if r['欄'] == '主' else None
        return (倍._判(名, 答, g, r['步驟']), 答)
    import 英文讀解 as ER
    r = ER.解(q)
    答 = r.get('value') if r.get('status') == 'ok' else None
    return (倍._判(名, 答, g, r.get('過程', [])), 答)

def main():
    sys.path.insert(0, str(團隊))
    import 排程守門
    排程守門.守門('讀英文線第六十一任', '讀英文六十一 均分隱含 兩臂', mb=700, 分=20, 直跑MB=1300)
    import 英文讀解_均分隱含 as J
    層 = _參('--層', '讀解')
    抽 = int(_參('--抽', '10'))
    尺們 = (_參('--尺') or '隨機開發,尺二,開發,外池,NIM,變形卡,驗收半,隨機驗收').split(',')
    for 名 in 尺們:
        L = 題們(名)
        中 = [x for x in L if J.觸發(x[1])]
        沒 = random.Random(2026120661).sample([x for x in L if x not in 中], min(抽, len(L) - len(中)))
        計 = Counter()
        for 類, xs in (('觸發', 中), ('抽樣', 沒)):
            for 號, q, g in xs:
                os.environ['英文讀解_六一均分'] = '0'
                j0, a0 = _跑(層, q, 名, g)
                os.environ['英文讀解_六一均分'] = '1'
                j1, a1 = _跑(層, q, 名, g)
                簡 = lambda j: j if j in ('對', '拒') else '錯'
                t = f'{簡(j0)}→{簡(j1)}'
                計[類, t] += 1
                if 名 not in 保留 and (t not in ('對→對', '拒→拒') or str(a0) != str(a1)):
                    print(f'  [{名} {類} {t}] {號} 標 {g} 關 {a0} 開 {a1}｜{q[:150]}', flush=True)
        print(f'{名}（{層}）：{len(L)} 題，觸發 {len(中)}，抽 {len(沒)}：' + '、'.join((f'{k[0]} {k[1]} {v}' for k, v in sorted(計.items()))), flush=True)
if __name__ == '__main__':
    main()
