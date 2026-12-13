# -*- coding: utf-8 -*-
import json
import os
HERE = os.path.dirname(os.path.abspath(__file__))

def 讀(檔):
    p = os.path.join(HERE, 檔)
    return [json.loads(l) for l in open(p, encoding='utf-8')] if os.path.exists(p) else []

def main():
    n = 0
    with open(os.path.join(HERE, '小助手訓練.jsonl'), 'w', encoding='utf-8') as f:
        for 來源, rs in (('v1積木', 讀('組題_卡.jsonl')), ('高階積木', 讀('高階卡.jsonl'))):
            for r in rs:
                if not r.get('可算'):
                    continue
                f.write(json.dumps({'id': r['編號'], '來源': 來源, '樣板': r.get('樣板'), '卡': r['卡'], '積木序列': r['積木序列'], '倉鼠詞序列': r.get('詞序列'), '實際階': r.get('能力階梯'), '答案': r['倉鼠']['值'], '英文': r.get('英文'), '讀回': bool(r.get('讀回') or r.get('讀得回')), '開發卡沒有的結構': r.get('新結構')}, ensure_ascii=False) + '\n')
                n += 1
    print('寫入 小助手訓練.jsonl：', n, '行')
if __name__ == '__main__':
    main()
