# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, '__internal__/團隊系統')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 排程守門 import 守門
守門('標準句', '標準句 探針：逐句多路讀標準句型', mb=900, 分=10)
import 工具 as T
前 = ['Mira collects stamps.']
tests = [l for l in open(sys.argv[1], encoding='utf-8').read().splitlines() if l.strip()]
for s in tests:
    全 = (前 if s.startswith('@') else []) + [s.lstrip('@')] + ['How many items are there in total?']
    got, n = T.讀句(全, len(全) - 1)
    print(s, '→', got, flush=True)
