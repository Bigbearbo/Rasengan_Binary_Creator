# -*- coding: utf-8 -*-
import sys, collections
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 底層 import 世界
import 買賣層 as M

def 報(名, w, v, 標):
    c = collections.Counter(w.紀錄)
    by = collections.defaultdict(list)
    for (誰, 動), n in sorted(c.items()):
        by[誰].append(f'{動}×{n}')
    print(f"\n【{名}】答 {v}（標答 {標}）{('✓' if v == 標 else '✗')}")
    for 誰, xs in by.items():
        print(f"   {誰} → 底層：{'、'.join(xs)}")
    return v == 標
ok = True
w = 世界()
w.設(w.起('alexis', M.錢), 200)
for 物, m in [('shirt', 30), ('pants', 46), ('coat', 38), ('socks', 11), ('belt', 18)]:
    M.花費(w, 'alexis', 物, m)
鞋 = M.花費(w, 'alexis', 'shoes')
w.設(w.量('alexis', M.錢), 16)
ok &= 報('train-8 反推未知花費', w, w.解(鞋), 41)
w = 世界()
M.購買(w, 'blake', 'lollipop', 4, 2)
M.單價(w, 'chocolate', w.乘(4, M.價(w, 'lollipop')))
M.購買(w, 'blake', 'chocolate', 6)
ok &= 報('train-6218 找零', w, w.解(M.找零(w, 'blake', w.乘(6, 10))), 4)
w = 世界()
w.設(w.起('harvey', 'steak'), 25)
M.賣出(w, 'harvey', 'steak')
w.設(w.量('harvey', 'steak'), 12)
M.賣出(w, 'harvey', 'steak', 4, 10)
ok &= 報('train-5832 賣出總量', w, w.解(M.賣出總量(w, 'harvey', 'steak')), 17)
w = 世界()
M.購買(w, 'ann', 'cup', 10, 3)
M.賣出(w, 'ann', 'cup', 10, 5)
ok &= 報('自編 利潤', w, w.解(M.利潤(w, 'ann')), 20)
print('\n全過' if ok else '\n有錯')
