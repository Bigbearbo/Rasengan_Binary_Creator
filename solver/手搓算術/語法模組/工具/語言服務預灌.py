# -*- coding: utf-8 -*-
import json
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
MOD = Path(__file__).resolve().parents[1]
for _p in (MOD, MOD / '分層', MOD / '英文階梯'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import 共用前處理 as P
import 語言客戶 as 客

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _train():
    import 取題
    尺 = json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))
    禁 = set(尺['驗收']) | {'train-373'}
    for i, l in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        if not l.strip():
            continue
        d = json.loads(l)
        號 = d.get('id') or f'train-{i}'
        if 號 in 禁:
            continue
        try:
            if 取題.是保留(號):
                continue
        except Exception:
            continue
        yield d['question']

def _orca(批們):
    import orca池
    for n in 批們:
        for x in orca池.題集(n):
            yield x[1]

def _卡():
    import 卡兩臂
    for d in 卡兩臂.卡們():
        yield d['題']

def _外池():
    import 引擎
    for x in 引擎.題集('外池'):
        yield x[1]

def 文們(q):
    L = [q] + [s for s in P.sentences(q) if s != q]
    return list(dict.fromkeys(L + [s.replace('’', "'") for s in L]))

def 主():
    池們 = (_參('--池') or 'train,orca,變形卡,外池').split(',')
    a, b = (_參('--orca批') or '1-10').split('-')
    前 = int(_參('--前', '0'))
    s0 = 客.剖簽(客.模型名)
    row = 客._查一('SELECT 版 FROM 簽版 WHERE 簽=?', (s0,))
    if row:
        版 = row[0]
    else:
        版 = 客.問服務('/版', {'設': {'名': 客.模型名, 'kw': {}}})['版']
    c = 客.連庫()
    總 = 已 = 送 = 0
    t0 = time.time()
    for 名 in 池們:
        src = {'train': _train, '變形卡': _卡, '外池': _外池}.get(名)
        it = src() if src else _orca(range(int(a), int(b) + 1))
        批 = []
        n題 = 0

        def 送出(批):
            if '--試' in sys.argv or not 批:
                return
            客.問服務('/剖', {'設': {'名': 客.模型名, 'kw': {}}, '文們': 批})
        for q in it:
            n題 += 1
            if 前 and n題 > 前:
                break
            for t in 文們(q):
                總 += 1
                k = 客.剖鍵(版, t)
                if c.execute('SELECT 1 FROM 剖輕 WHERE 鍵=?', (k,)).fetchone() or c.execute('SELECT 1 FROM 剖 WHERE 鍵=?', (k,)).fetchone():
                    已 += 1
                    continue
                批.append(t)
                送 += 1
                if len(批) >= 200:
                    送出(list(dict.fromkeys(批)))
                    批 = []
        送出(list(dict.fromkeys(批)))
        print(f'{名} {n題} 題；累計 句 {總}、已在快取 {已}、送 {送}；{time.time() - t0:.0f} 秒', flush=True)
if __name__ == '__main__':
    主()
