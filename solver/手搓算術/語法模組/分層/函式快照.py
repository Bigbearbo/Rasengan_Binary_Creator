# -*- coding: utf-8 -*-
import hashlib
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
資料 = os.path.join(根, '資訊句', '自動放積木', '資料', 'gsm8k_train_官方.jsonl')

def 投影(r, 名):
    if not r or r.get('status') != 'ok' or r.get('value') is None:
        return {'欄': '拒', '答': None, '拒因': '' if not r else str(r.get('拒因') or ''), '步驟': [], '標記': [], '路': None}
    return {'欄': '主', '答': str(F(r['value'])), '拒因': '', '步驟': [str(x) for x in r.get('過程') or []], '標記': [], '路': 名, '族': 名}

def main():
    a = sys.argv[1:]
    卡 = 只 = None
    if '--卡' in a:
        i = a.index('--卡')
        卡 = a[i + 1]
        del a[i:i + 2]
    if '--只' in a:
        i = a.index('--只')
        只 = set(a[i + 1].split(','))
        del a[i:i + 2]
    if '--先路' in a:
        i = a.index('--先路')
        sys.path.insert(0, a[i + 1])
        import importlib.util
        for f in sorted(os.listdir(a[i + 1])):
            if f.endswith('.py'):
                名 = f[:-3]
                if 名.startswith('_舊_'):
                    名 = 名[3:]
                else:
                    continue
                spec = importlib.util.spec_from_file_location(名, os.path.join(a[i + 1], f))
                m = importlib.util.module_from_spec(spec)
                sys.modules[名] = m
                spec.loader.exec_module(m)
        del a[i:i + 2]
    模, 函們, 出 = (a[0], a[1].split(','), a[2])
    import 因果模擬轉接 as _TJ
    import 事實旁路 as FB
    mod = __import__(模)
    題 = [(f'train-{i}', json.loads(l)['question']) for i, l in enumerate(open(資料, encoding='utf-8')) if l.strip()]
    if 卡:
        題 += [(d['id'], d['question']) for d in (json.loads(l) for l in open(卡, encoding='utf-8') if l.strip())]
    if 只:
        題 = [x for x in 題 if x[0] in 只]
    rows, 旁表 = ({}, {})
    for 函 in 函們:
        fn = getattr(mod, 函)
        for h, q in 題:
            FB.旁路.clear()
            try:
                r = fn(q)
            except Exception as ex:
                r = {'status': 'refuse', '拒因': f'例外 {type(ex).__name__}'}
            k = f'{函}|{h}'
            rows[k] = {'題面SHA256': hashlib.sha256(q.encode('utf-8')).hexdigest(), **投影(r, 函)}
            if FB.旁路:
                旁表[k] = [(d['來源'], d['表']) for d in FB.旁路]
    口 = hashlib.sha256(('函式快照-v1|' + 模 + '|' + ','.join(函們)).encode('utf-8')).hexdigest()
    json.dump({'格式': '規則對拍-v1', '版': '函式快照', '口徑': 口, '題': rows, '旁表': 旁表}, open(出, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    主 = sum((1 for v in rows.values() if v['欄'] == '主'))
    print(f'{len(rows)} 列，主欄 {主}，吐表 {len(旁表)}')
if __name__ == '__main__':
    main()
