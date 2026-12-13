# -*- coding: utf-8 -*-
import sys, collections
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 底層 import 世界
import 買賣層 as M, 行程層 as T, 產出層 as P

def 報(名, w, v, 標):
    by = collections.defaultdict(list)
    for (誰, 動), n in sorted(collections.Counter(w.紀錄).items()):
        by[誰].append(f'{動}×{n}')
    print(f"\n【{名}】答 {v}（標答 {標}）{('✓' if v == 標 else '✗')}")
    for 誰, xs in by.items():
        print(f"   {誰} → 底層：{'、'.join(xs)}")
    return v == 標
ok = True
w = 世界()
T.速度(w, 'chris', 3)
T.速度(w, 'mark', T.速(w, 'chris'))
T.折返(w, 'mark', 3)
T.行走(w, 'mark', 9)
T.行走(w, 'chris', 9)
ok &= 報('train-2049 折返（行程層）', w, w.解(T.多花時間(w, 'mark', 'chris')), 2)
w = 世界()
單程 = P.組成(w, 'shelves', 'shelf', 4, 'book', 400)
T.往返(w, 'karen', 單程)
ok &= 報('train-5483 往返（產出層→行程層）', w, w.解(T.總距離(w, 'karen')), 3200)
w = 世界()
空閒 = P.重複(w, 8, 2)
頁 = P.產出(w, 'billy', 'page', 60, P.其餘(w, 空閒, '3/4'))
P.每組(w, 'book', 'page', 80)
ok &= 報('train-6589 重複＋其餘（產出層）', w, w.解(P.裝成(w, 頁, 'book', 'page')), 3)
w = 世界()
ok &= 報('train-4 重複（產出層）', w, w.解(P.重複(w, 3, 2, 2, 52)), 624)
w = 世界()
階 = w.和([P.組成(w, 'client', 'ladderA', 10, 'rung', 50), P.組成(w, 'client', 'ladderB', 20, 'rung', 60)])
M.購買(w, 'client', 'rung', 階, 2)
ok &= 報('train-6395 每組→購買（產出層→買賣層）', w, w.解(M.成本(w, 'client')), 3400)
w = 世界()
P.每組(w, 'tea ounce', 'cup ounce', 8)
ok &= 報('train-38 比例（產出層）', w, w.解(P.裝成(w, P.重複(w, 6, 12), 'tea ounce', 'cup ounce')), 9)
print('\n全過' if ok else '\n有錯')
