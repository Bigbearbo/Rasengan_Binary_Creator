# -*- coding: utf-8 -*-
import ast
import collections
import os
import sys
from pathlib import Path
_問的 = ('Tom had 5 pens. He bought 3 pens. How many pens does Tom have now?', 'A dozen eggs cost 6 dollars. How much do 3 dozen eggs cost?', 'Half of the 20 birds flew away. How many birds are left?', 'Ann worked at a bank for 2 decades. How many years did she work at the bank?', 'Tom reads 5 pages a day. How many pages does he read in 2 weeks?', 'Ann has twice as many cups as Ben. Ben has 4 cups. How many cups does Ann have?', 'A train leaves at 9:00 and arrives at 11:30. How many minutes does the trip take?')

def 量(根: Path) -> tuple:
    import 守設計 as D
    import 描述入口
    for 題 in _問的:
        描述入口.解(題)
    載了 = {Path(m.__file__).resolve() for m in list(sys.modules.values()) if getattr(m, '__file__', None)}
    新, 全 = (collections.defaultdict(set), collections.defaultdict(set))
    for 相, f in D.檔們(根).items():
        if f.樹 is None or 相.startswith(('測試_', '概念/測試_', '工具/')) or D.略.match(相):
            continue
        for n in ast.walk(f.樹):
            if not isinstance(n, ast.Dict):
                continue
            字 = [k.value for k, v in zip(n.keys, n.values) if isinstance(k, ast.Constant) and isinstance(k.value, str) and (D.數值(v) is not None)]
            if sum((1 for k in 字 if D.數字樣.match(k))) >= 2:
                for k in 字:
                    全[k].add(相)
                    if (根 / 相).resolve() in 載了:
                        新[k].add(相)
    return tuple(({k: s for k, s in 表.items() if len(s) >= 2} for 表 in (新, 全)))
if __name__ == '__main__':
    根 = Path(next((x for x in sys.argv[1:] if not x.startswith('--')), Path(__file__).resolve().parents[1])).resolve()
    sys.path[:0] = [str(根), str(根 / '工具')]
    os.environ['詞類帳寫'] = '0'
    os.chdir(根)
    新, 全 = 量(根)
    print(len(新))
    print(len(全))
    if '--列' in sys.argv:
        for 名, 表 in (('新路', 新), ('全部', 全)):
            數 = collections.Counter((檔 for s in 表.values() for 檔 in s))
            print(f'── {名}：{len(數)} 支')
            for 檔, n in 數.most_common():
                print(f"{n:4d} {檔}\u3000{' '.join((k for k, s in 表.items() if 檔 in s))[:80]}")
