# -*- coding: utf-8 -*-
import os
import sys
from fractions import Fraction
from pathlib import Path
根 = Path(__file__).resolve().parent.parent
檔 = Path(sys.argv[1]).resolve()
os.environ['詞類帳寫'] = '0'
os.chdir(根)
sys.path.insert(0, str(根))
sys.stdout.reconfigure(encoding='utf-8')
import 指揮
import 描述入口
from 概念 import 點名

def 同(甲: str, 乙: str) -> bool:
    if 甲 == 乙:
        return True
    try:
        return Fraction(甲) == Fraction(乙)
    except (ValueError, ZeroDivisionError):
        return False
對 = 錯 = 不會 = 0
繞圈 = []
for 行 in 檔.read_text(encoding='utf-8-sig').splitlines():
    if '|' not in 行 or 行.startswith('#'):
        continue
    標, 題 = 行.strip().split('|', 1)
    r = 描述入口.讀者自己(題)
    答 = str(r['答']) if r['判'] == '答' else '拒'
    好 = any((同(答, x) for x in 標.replace('None', '拒').split('&')))
    對, 錯, 不會 = (對 + 好, 錯 + (not 好 and 答 != '拒'), 不會 + (not 好 and 答 == '拒'))
    if '程式繞圈' in (r['因'] or ''):
        繞圈.append(題)
        對, 不會 = (對 - 好, 不會 - (not 好 and 答 == '拒'))
        continue
    if not 好:
        print('✗ 該', 標, '讀者', 答, '｜', (r['因'] or '')[:90], '｜', 題[:120])
        if 答 != '拒':
            print(''.join((f'      紀錄：{x}\n' for x in 點名.交代([*(r.get('行們') or ())]))), end='')
if 繞圈:
    print(f'★★ 程式繞圈 {len(繞圈)} 題，先修這個：')
    print('\n'.join(('   ' + x[:200] for x in 繞圈)))
print(f'題 {對 + 錯 + 不會 + len(繞圈)}\u3000對 {對}\u3000答錯 {錯}\u3000不會 {不會}' + (f'\u3000程式繞圈 {len(繞圈)}' if 繞圈 else ''))
