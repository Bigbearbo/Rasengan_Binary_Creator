# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parents[1]
sys.path.insert(0, str(G / '正版卡' / '老實卡'))
sys.path.insert(0, str(G / '分層'))
sys.path.insert(0, str(G / '讀題整合研究'))
sys.path.insert(0, str(G))
sys.path.insert(0, str(G / '資訊句'))
import 正規化卡 as NC
名 = sys.argv[1] if len(sys.argv) > 1 else 'P三新判句'
rows = [json.loads(l) for l in open(HERE / f'逐句_{名}.jsonl', encoding='utf-8')]
只 = sys.argv[2:]
for r in rows:
    if r['舊判'] != r['判'] and (not 只 or f"{r['舊判']}→{r['判']}" in 只):
        print(f"{r['題']}#{r['句號']} {r['舊判']}→{r['判']} 群={r['群']}\n  句: {r['原句'][:100]}\n  讀: {r['讀出'][:3]}\n  卡: {r['卡行']}\n  正讀: {NC.判句正規(r['讀出'])[:3]}\n  正卡: {NC.判句正規(r['卡行'])}")
