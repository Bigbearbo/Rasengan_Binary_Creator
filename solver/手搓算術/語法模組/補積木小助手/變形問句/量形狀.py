# -*- coding: utf-8 -*-
import json, os, re, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from 分層 import 問句合計 as QS, 問句改所求 as R
HERE = os.path.dirname(os.path.abspath(__file__))

def 舊形狀(q):
    s = q.lower()
    return (QS.問句說法(q)[0], bool(R.剩字.search(s)), bool(R.不收.search(s)))

def 讀():
    out = []
    for l in open(os.path.join(HERE, '候選.jsonl'), encoding='utf-8'):
        if l.strip():
            x = json.loads(l)
            if x.get('判') != '模型問題':
                out.append(x)
    return out

def 量(形):
    同 = [x for x in 讀() if x['類型'] == '同義']
    反 = [x for x in 讀() if x['類型'] == '反例']
    同對 = [x for x in 同 if 形(x['原句']) == 形(x['改寫'])]
    反對 = [x for x in 反 if 形(x['原句']) != 形(x['改寫'])]
    return (同, 反, 同對, 反對)
if __name__ == '__main__':
    for 名, 形 in (('舊（粗形狀）', 舊形狀), ('新（細形狀）', QS.問句形狀)):
        同, 反, 同對, 反對 = 量(形)
        print(f'{名}：同義一致 {len(同對)}/{len(同)}＝{len(同對) / len(同):.1%}；反例分得開 {len(反對)}/{len(反)}＝{len(反對) / len(反):.1%}')
    if '--列錯' in sys.argv:
        同, 反, 同對, 反對 = 量(QS.問句形狀)
        for x in 同:
            if x not in 同對:
                print('同義錯', x['題號'], QS.問句形狀(x['原句']), QS.問句形狀(x['改寫']), '|', x['原句'][-70:], '→', x['改寫'][-70:])
        for x in 反:
            if x not in 反對:
                print('反例錯', x['題號'], QS.問句形狀(x['原句']), '|', x['原句'][-70:], '→', x['改寫'][-70:])
