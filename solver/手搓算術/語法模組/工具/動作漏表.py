# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.stdout.reconfigure(encoding='utf-8')
from 概念 import 動作
們 = 動作.漏了哪張()
for 字, 因 in 們:
    print(f'{字}｜{因}')
print(f'共 {len(們)} 個')
