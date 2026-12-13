# -*- coding: utf-8 -*-
import json
import os
import sys
from fractions import Fraction as F
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
根 = os.path.dirname(HERE)
for _p in (根, os.path.join(根, '英文階梯')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
os.environ.setdefault('英文讀解_不印缺套件', '1')

def 投影(r):
    if not r or r.get('status') != 'ok':
        return ('拒', None)
    return ('主', str(F(r['value'])), tuple((str(x) for x in r.get('過程') or [])))

def main():
    import 英文樣板_A1四十七 as A
    import 事實旁路 as FB
    import 因果模擬 as CS
    題們 = []
    if '--變形' in sys.argv:
        p = sys.argv[sys.argv.index('--變形') + 1]
        題們 = [(d['題號'], d['題']) for d in map(json.loads, open(p, encoding='utf-8')) if d]
    else:
        p = os.path.join(根, '資訊句', '自動放積木', '資料', 'gsm8k_train_官方.jsonl')
        題們 = [(f'train-{i}', json.loads(l)['question']) for i, l in enumerate(open(p, encoding='utf-8')) if l.strip()]
    計 = {}
    for 名, 源 in (('其餘分割', 'A1四十七:其餘分割'), ('量綱鏈54', 'A1四十七:量綱鏈54'), ('價量帳', 'A1四十七:價量帳')):
        f = getattr(A, 名)
        c = {'主欄': 0, '回傳同': 0, '吐表': 0, '表值同': 0, '不一致': []}
        for h, q in 題們:
            os.environ['合計句吐表'] = '0'
            try:
                r0 = f(q)
            except Exception as e:
                r0 = {'status': '例外', '拒因': type(e).__name__}
            os.environ['合計句吐表'] = '1'
            FB.旁路.clear()
            try:
                r1 = f(q)
            except Exception as e:
                r1 = {'status': '例外', '拒因': type(e).__name__}
            同 = 投影(r0) == 投影(r1)
            c['回傳同'] += 同
            if not 同:
                c['不一致'].append(f'{h} 回傳不同')
            if 投影(r1)[0] != '主':
                if any((d['來源'] == 源 for d in FB.旁路)):
                    c['不一致'].append(f'{h} 拒答卻吐表')
                continue
            c['主欄'] += 1
            表們 = [d['表'] for d in FB.旁路 if d['來源'] == 源]
            if not 表們:
                continue
            c['吐表'] += 1
            try:
                s = CS.模擬(表們[-1])[0]
                ok = s['判'] == '答' and F(str(s['值'])) == F(r1['value'])
            except Exception as e:
                ok, s = (False, {'判': f'例外 {type(e).__name__}: {e}', '值': None})
            c['表值同'] += ok
            if not ok:
                c['不一致'].append(f"{h} 表 {s['判']} {s.get('值')}≠{r1['value']}")
        計[名] = c
        print(名, {k: v for k, v in c.items() if k != '不一致'}, '不一致：', c['不一致'][:20], flush=True)
    os.environ.pop('合計句吐表', None)
if __name__ == '__main__':
    main()
