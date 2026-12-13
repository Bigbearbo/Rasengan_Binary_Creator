# -*- coding: utf-8 -*-
import json
import os
import random
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (MOD, HERE, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究'):
    sys.path.insert(0, str(p))
TEAM = '__internal__/團隊系統'

def _參(名, 預=None):
    a = sys.argv[1:]
    return a[a.index(名) + 1] if 名 in a else 預

def _判(a, g):
    if a.get('status') != 'ok':
        return '拒'
    try:
        v = Fraction(str(a['value']))
        if '.' in str(a['value']):
            v = v.limit_denominator(10000)
        return '對' if v == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def main():
    sys.path.insert(0, TEAM)
    import 排程守門
    排程守門.守門('讀英文四', '英文讀解兩臂（K.主線 關／開）', mb=1100, 分=45)
    import 取題
    import 抽題
    驗收 = 抽題.劃分()['驗收']
    import 量階梯
    題 = {}
    for x in 取題.開發題(標答=True):
        題[x['題號']] = (x['題目'], x['標答'], '開發1581')
    for 名, L in 量階梯.階們():
        for 號, q, g in L:
            題.setdefault(號, (q, g, 名))
    os.environ['英文讀解'] = '1'
    import 英文讀解 as ER
    答了 = [k for k, (q, g, _) in 題.items() if ER.解(q)['status'] == 'ok']
    拒了 = sorted(set(題) - set(答了))
    抽 = random.Random(20261203).sample(拒了, min(int(_參('--抽', '120')), len(拒了)))
    import 考v2_程式讀題 as K
    計 = {}
    變 = []
    五 = '--比五任' in sys.argv
    六 = '--比六任' in sys.argv
    七 = '--比七任' in sys.argv
    七關 = ['--不要讀解_速率時段', '--不要讀解_子集分割', '--不要讀解_消耗持續', '--不要讀解_容量需幾個', '--不要讀解_問目標']
    for 類, ids in (('ER答', 答了), ('ER拒抽樣', 抽)):
        for k in ids:
            q, g, 集 = 題[k]
            原argv = list(sys.argv)
            if 七:
                os.environ['英文讀解_七任'] = '0'
                sys.argv = sys.argv + 七關
            elif 六:
                os.environ['英文讀解_六任'] = '0'
            elif 五:
                os.environ['英文讀解_五任'] = '0'
            else:
                os.environ['英文讀解'] = '0'
            a0 = K.主線(q)
            sys.argv = 原argv
            os.environ['英文讀解'] = '1'
            os.environ['英文讀解_五任'] = '1'
            os.environ['英文讀解_六任'] = '1'
            os.environ['英文讀解_七任'] = '1'
            a1 = K.主線(q)
            j0, j1 = (_判(a0, g), _判(a1, g))
            鍵 = (類, '驗收' if k in 驗收 else '非驗收', 集 if 集 == '開發1581' else '階梯', f'{j0}→{j1}')
            計[鍵] = 計.get(鍵, 0) + 1
            if j0 != j1 and k not in 驗收:
                變.append(f"{k}｜{j0}→{j1}｜關 {a0.get('value')}（{a0.get('路由')}）→ 開 {a1.get('value')}（{a1.get('路由')}）")
    for 鍵 in sorted(計):
        print('\u3000'.join(鍵), 計[鍵])
    print('\n非驗收題 有變的（逐題）：')
    for x in 變:
        print(' ', x)
    壞 = sum((v for k, v in 計.items() if k[3] in ('對→錯', '對→拒', '拒→錯', '錯→錯') and k[3] != '錯→錯'))
    print(f'\n對→錯／對→拒／拒→錯 合計：{壞}')
if __name__ == '__main__':
    main()
