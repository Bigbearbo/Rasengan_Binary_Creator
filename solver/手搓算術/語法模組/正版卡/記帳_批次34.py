# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, '__internal__/團隊系統')
import 算力帳 as L
import 驗收_批次34 as V
稿 = {k: d for k, d in V.載原稿().items() if k[0] in V.題們}
批 = V.批
任務名 = f'寫正版卡({V.來源.upper()}批次{批})'
n = 0
for (題, 家), d in sorted(稿.items()):
    r = V.驗(題, d['原稿'])
    L.add({'任務': 任務名, '執行者': {'groq': 'groq', 'openrouter': '輝達(OpenRouter免費)', 'zerogpu': 'ZeroGPU'}[家], '模型': d['模型'], '驗證': '程式', '美元': 0.0, '用量%': 0.0, '通過': bool(V.過(r)), '秒': d['秒']})
    n += 1
import json
from pathlib import Path
for l in (V.這裡 / f'批次{批}_Sonnet補寫.jsonl').read_text(encoding='utf-8').splitlines():
    x = json.loads(l)
    r = V.驗(x['題號'], '\n'.join(x['卡']))
    L.add({'任務': 任務名, '執行者': 'Claude', '模型': 'sonnet', '驗證': '程式', '美元': None, '用量%': None, '通過': bool(V.過(r)), '秒': None})
    n += 1
print('記', n, '筆')
