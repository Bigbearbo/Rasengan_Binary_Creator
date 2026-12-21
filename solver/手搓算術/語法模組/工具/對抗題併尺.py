# -*- coding: utf-8 -*-
import json
import os
import sys
from pathlib import Path
MOD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOD))
os.chdir(MOD)
尺檔 = MOD / '分層' / '對抗尺_1218.jsonl'

def _同(a, 標):
    if str(標).strip().startswith('爭議'):
        sys.path.insert(0, str(MOD / '工具'))
        import 跑檔
        return 跑檔._同(a, 標)
    try:
        from fractions import Fraction
        return Fraction(str(a)) == Fraction(str(標))
    except (ValueError, ZeroDivisionError):
        return str(a).strip() == str(標).strip()

def 跑(題們):
    import 指揮前置 as 指
    錯 = 0
    for 號, q, 標 in 題們:
        r = 指.事實表答(q)
        判 = '拒' if r.get('判') != '答' else '對' if _同(r.get('答'), 標) else '錯'
        錯 += 判 == '錯'
        print(號, 判, r.get('答'), '標', 標, (r.get('因') or '')[:90], r.get('來源', ''))
    print('錯', 錯, '/', len(題們))
    return 錯

def main(a):
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    if a[0] == '--尺':
        題們 = [(d['題號'], d['題目'], d['標答']) for d in map(json.loads, 尺檔.read_text(encoding='utf-8').splitlines()) if d]
        return 1 if 跑(題們) else 0
    if a[0].endswith('.jsonl'):
        題們 = [(d['題號'], d['題目'], '拒' if d.get('應拒') else d['標答']) for d in map(json.loads, Path(a[0]).read_text(encoding='utf-8').splitlines()) if d]
    elif a[0].endswith('.txt'):
        前綴 = a[a.index('--前綴') + 1] if '--前綴' in a else Path(a[0]).stem
        略 = {int(x) for x in a[a.index('--略') + 1].split(',')} if '--略' in a else set()
        題們 = []
        for i, 塊 in enumerate(Path(a[0]).read_text(encoding='utf-8').strip().split('\n\n'), 1):
            行 = 塊.strip().splitlines()
            if i in 略 or not 行 or (not 行[-1].startswith('Answer:')):
                continue
            題們.append((f'{前綴}-{i:03d}', ' '.join(行[:-1]).strip(), 行[-1].split(':', 1)[1].strip()))
    else:
        題們 = json.loads(Path(a[0]).read_text(encoding='utf-8'))
    錯 = 跑(題們)
    if '--寫' in a:
        if 錯:
            print('有錯，不寫')
            return 1
        來源 = a[a.index('--來源') + 1] if '--來源' in a else '對抗題（標答手算）'
        已 = {(d := json.loads(l))['題號']: d['題目'] for l in 尺檔.read_text(encoding='utf-8').splitlines() if l.strip()}
        撞 = [t[0] for t in 題們 if t[0] in 已 and 已[t[0]] != t[1]]
        if 撞:
            print('題號已被別的題目用過，換號再寫：', 撞[:5])
            return 1
        新 = [t for t in 題們 if t[0] not in 已]
        with open(尺檔, 'a', encoding='utf-8', newline='') as f:
            for 號, q, 標 in 新:
                f.write(json.dumps({'題號': 號, '題目': q, '標答': str(標), '來源': 來源, '應拒': 標 == '拒', '該拒答': 標 == '拒'}, ensure_ascii=False) + '\n')
        print('寫入', len(新))
    return 1 if 錯 else 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
