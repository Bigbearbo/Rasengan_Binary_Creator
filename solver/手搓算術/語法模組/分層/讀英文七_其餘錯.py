# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import 事件句正規_量 as 量6

def main():
    sys.path.insert(0, '__internal__/團隊系統')
    import 排程守門
    排程守門.守門('讀英文架構線第七任', 'train 其餘母觸發 現行錯題清單（函式級）', mb=900, 分=15)
    import 英文讀解 as ER
    import 英文讀解_事件句正規 as EV
    from collections import Counter
    計 = Counter()
    for 號, q, g in 量6._train():
        if not EV.觸發其餘母(q):
            continue
        try:
            r = ER.解(q)
        except Exception as e:
            r = {'status': 'refuse', '拒因': str(e)}
        j = 量6._判(r, g)
        計[j] += 1
        if j == '錯':
            print(f"錯 {號} 答={r.get('value')} 標={g}｜{q}", flush=True)
    print('==', dict(計), flush=True)
if __name__ == '__main__':
    main()
