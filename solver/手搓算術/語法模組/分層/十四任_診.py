# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    sys.path.insert(0, str(_p))
sys.stdout.reconfigure(encoding='utf-8')
import 引擎, 思考迴圈
ids = set(sys.argv[1:])
for l in open(HERE / 'GPT外部回歸_1208.jsonl', encoding='utf-8'):
    d = json.loads(l)
    if ids and d['題號'] not in ids:
        continue
    r = 引擎.解(d['題目'])
    if not ids and r.get('欄') == '主':
        continue
    t = 思考迴圈.想(d['題目'])
    print(d['題號'], '標', d['標答'], '| 欄', r.get('欄'), '答', r.get('答'), '路', r.get('路'))
    print('  引擎拒因:', str(r.get('拒因') or r.get('原因') or {k: v for k, v in r.items() if k not in ('步', '過程')})[:300])
    print('  想:', t.get('答'), '|', t.get('拒因'), '| 格', t.get('格'), '目標', t.get('目標'))
