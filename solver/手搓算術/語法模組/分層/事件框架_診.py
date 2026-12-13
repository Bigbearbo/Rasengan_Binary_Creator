# -*- coding: utf-8 -*-
import json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
sys.path.insert(0, str(HERE))
os.chdir(MOD)
import 引擎
檔 = sys.argv[1] if len(sys.argv) > 1 else str(HERE / 'GPT事件題_1208b.jsonl')
for l in open(檔, encoding='utf-8'):
    if not l.strip():
        continue
    d = json.loads(l)
    r = 引擎.解(d['question'])
    print(d['id'], '標', d['answer'], '答', r.get('答'), '欄', r.get('欄'), '|', str(r.get('拒因') or r.get('理由') or '')[:200])
    if '-v' in sys.argv:
        for s in (r.get('步驟') or [])[-6:]:
            print('   ', str(s)[:200])
