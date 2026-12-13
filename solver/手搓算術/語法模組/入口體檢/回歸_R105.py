# -*- coding: utf-8 -*-
import importlib.util
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
sys.dont_write_bytecode = True
cases = json.loads(Path('__internal__/RESULT_RPG_R105_英文逐條對照_20261203.json').read_text(encoding='utf-8'))['cases']

def 載(路, 名):
    s = importlib.util.spec_from_file_location(名, 路)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
舊 = 載(HERE / '舊版' / '逐句讀.py', '舊逐句讀')
新 = 載(MOD / '逐句讀.py', '新逐句讀')
差 = []
for c in cases:
    a = 舊.讀(c['text'], c.get('scope') or None, 數學=False)
    b = 新.讀(c['text'], c.get('scope') or None, 數學=False)
    ka = [(x['狀態'], x['事實行']) for x in a]
    kb = [(x['狀態'], x['事實行']) for x in b]
    if ka != kb:
        差.append({'id': c['id'], '句': c['text'], '舊': ka, '新': kb, '新報告': [x['報告'] for x in b]})
print(f'共 {len(cases)} 條，狀態＋事實行不同 {len(差)} 條')
for x in 差:
    print(json.dumps(x, ensure_ascii=False)[:500])
