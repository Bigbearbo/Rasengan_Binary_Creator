# -*- coding: utf-8 -*-
import json
from fractions import Fraction as F
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
import 抽題
這裡 = Path(__file__).parent
批 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--批=')), '34')
夾 = 這裡 / f'批次{批}_免費起草'
_來源 = json.loads((這裡 / f'批次{批}_題目.jsonl').read_text(encoding='utf-8').splitlines()[0]).get('來源', 'svamp')
標 = {k: str(v) for k, v in 抽題.來源標答(_來源).items() if v is not None}
每題 = {}
for l in (夾 / f'批次{批}_寫手A.jsonl').read_text(encoding='utf-8').splitlines():
    if l.strip():
        x = json.loads(l)
        每題.setdefault(x['題號'], []).append(x)
主, 副 = ([], [])
for k, v in 每題.items():
    for i, x in enumerate(v[:2]):
        (主 if i == 0 else 副).append({'題號': '變形-' + k, '卡': x['卡'], '期望': 標[k], '來源卡': x['寫卡人']})
(夾 / '卡檔_主.jsonl').write_text('\n'.join((json.dumps(x, ensure_ascii=False) for x in 主)) + '\n', encoding='utf-8')
(夾 / '卡檔_副.jsonl').write_text('\n'.join((json.dumps(x, ensure_ascii=False) for x in 副)) + '\n', encoding='utf-8')
print('主', len(主), '副', len(副))
