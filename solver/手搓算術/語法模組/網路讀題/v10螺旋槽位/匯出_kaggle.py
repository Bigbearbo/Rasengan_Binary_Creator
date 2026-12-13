# -*- coding: utf-8 -*-
import json
import shutil
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 槽位 as S
OUT = HERE / 'kaggle資料'

def 列(r, 表):
    inp = S.輸入(r['prompt'])
    b, _ = S.編(r['gold'], inp, 表, 'B')
    c, _ = S.編(r['gold'], inp, 表, 'C')
    return {'set': r['set'], 'pid': r['pid'], 'n': r['n'], 'kind': r.get('kind', ''), 'prompt': r['prompt'], 'gold': r['gold'], '程式': r['程式'], 'toks': inp['toks'], '段': inp['段'], '碼': inp['碼'], '表': inp['表'], '起迄': inp['起迄'], 'text': inp['text'], 'B動': b, 'C動': c}

def main():
    OUT.mkdir(exist_ok=True)
    表 = S.載碼表()
    tr, _, 全, n池 = S.取資料(n_train=10 ** 9)
    for name, rows in (('train', tr), ('eval', 全)):
        with open(OUT / f'{name}.jsonl', 'w', encoding='utf-8') as f:
            for r in rows:
                f.write(json.dumps(列(r, 表), ensure_ascii=False) + '\n')
        print(name, len(rows))
    _, ev, _, _ = S.取資料(n_train=0)
    收 = S.寫隔離收據(tr, ev)
    shutil.copy(S.HERE / '結果_整題隔離.json', OUT / '結果_整題隔離.json')
    print('整題隔離', json.dumps(收['整題隔離'], ensure_ascii=False))
    shutil.copy(S.碼表檔, OUT / S.碼表檔.name)
    (OUT / 'dataset-metadata.json').write_text(json.dumps({'title': 'reader354-v10', 'id': 'linhuijang/reader354-v10', 'licenses': [{'name': 'CC0-1.0'}]}, indent=1), encoding='utf-8')
if __name__ == '__main__':
    main()
