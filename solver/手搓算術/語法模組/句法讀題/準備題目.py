# -*- coding: utf-8 -*-
import json
import random
from pathlib import Path
HERE = Path(__file__).resolve().parent
C24 = Path('__internal__/視窗AI(APP)用\\QUESTIONS_W71未知24_20261125.jsonl')
UNS = Path('__internal__/視窗AI(APP)用\\TRAIN未解_開發題_W70_20261125.jsonl')
EXP = HERE.parent / '資訊句' / '探索模式_正式_結果_W70_1000_20261125.json'

def main():
    c24 = [json.loads(x) for x in C24.read_text(encoding='utf-8').split('\n') if x.strip()]
    (HERE / '中央24.jsonl').write_text(''.join((json.dumps({'id': r['id'], 'question': r['question']}, ensure_ascii=False) + '\n' for r in c24)), encoding='utf-8')
    exp_ids = sorted({t['id'] for t in json.loads(EXP.read_text(encoding='utf-8'))['題']}, key=lambda x: int(x.split('-')[1]))
    uns = {json.loads(x)['id']: json.loads(x)['question'] for x in UNS.read_text(encoding='utf-8').split('\n') if x.strip()}
    pool = [i for i in exp_ids if i in uns and i not in {r['id'] for r in c24}]
    pick = sorted(random.Random(2125).sample(pool, 200), key=lambda x: int(x.split('-')[1]))
    (HERE / '探索200.jsonl').write_text(''.join((json.dumps({'id': i, 'question': uns[i]}, ensure_ascii=False) + '\n' for i in pick)), encoding='utf-8')
    rest = sorted(set(uns) - set(pick) - {r['id'] for r in c24} - set(exp_ids), key=lambda x: int(x.split('-')[1]))
    dev = random.Random(2126).sample(rest, 20)
    (HERE / '開發20.jsonl').write_text(''.join((json.dumps({'id': i, 'question': uns[i]}, ensure_ascii=False) + '\n' for i in dev)), encoding='utf-8')
    print(len(c24), len(pool), len(pick), len(rest))
if __name__ == '__main__':
    main()
