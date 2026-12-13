# -*- coding: utf-8 -*-
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
測 = ['反例全', '雙子反例四', '現在態試', '平分試', '連乘試', '部分試', '屬性試', '取整試', '形試', '平分餘試', '上位試', 'g11試', 'g12試', '通用試', '率試', '給還試', 'g13試', 'g14試', 'g15試', 'g16g17試', 'g18試', '找零留存試', '時刻試', '用掉再平分試', '清單補名試', '識字試', '未來與還回試', '公開來源試', '平均試']
只 = [a[2:].split(',') for a in sys.argv[1:] if a.startswith('只=')]
if 只:
    測 = [f for f in 測 if f in 只[0]]
今 = {}
for f in 測:
    p = os.path.join(HERE, f + '.py')
    if not os.path.exists(p):
        continue
    try:
        o = subprocess.run([sys.executable, '-B', '-X', 'utf8', p], capture_output=True, text=True, timeout=120, cwd=HERE).stdout.strip().splitlines()
        今[f] = o[-1] if o else ''
    except Exception as e:
        今[f] = '跑不起來 ' + repr(e)[:60]
基 = os.path.join(HERE, '小測基準.json')
if len(sys.argv) > 1 and sys.argv[1] == '存':
    if 只 and os.path.exists(基):
        今 = dict(json.load(open(基, encoding='utf-8')), **今)
    json.dump(今, open(基, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('已存基準', len(今))
else:
    舊 = json.load(open(基, encoding='utf-8')) if os.path.exists(基) else {}
    變 = [(f, 舊.get(f), v) for f, v in 今.items() if 舊.get(f) != v]
    for f, a, b in 變:
        print('變了', f, '\n  基準', a, '\n  現在', b)
    print('小測', len(今), '個，', '全部跟基準一樣' if not 變 else f'{len(變)} 個不一樣')
