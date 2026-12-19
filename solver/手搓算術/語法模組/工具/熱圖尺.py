# -*- coding: utf-8 -*-
import argparse
import json
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
本 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(本))
預設尺 = Path('__internal__/視窗AI(APP)用\\Claude與Neon溝通\\1219_0655_Neon_G1基礎度尺_512題.jsonl')
基礎三格 = {'C0xS0', 'C0xS1', 'C1xS0'}

def _值(v):
    s = str(v).strip().replace(',', '')
    if '/' in s:
        a, b = s.split('/', 1)
        return Fraction(a) / Fraction(b)
    return Fraction(s)

def _同(實, 標):
    if 實 is None:
        return False
    try:
        return _值(實) == _值(標)
    except Exception:
        return str(實).strip() == str(標).strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('尺', nargs='?', default=str(預設尺))
    ap.add_argument('--格', default='', help='只跑這格（例 C1xS0），逗號分隔')
    ap.add_argument('--出', default='')
    a = ap.parse_args()
    import 指揮前置
    只格 = {g.strip() for g in a.格.split(',') if g.strip()}
    題們 = [json.loads(l) for l in open(a.尺, encoding='utf-8') if l.strip()]
    圖 = defaultdict(lambda: {'對': 0, '錯': 0, '拒': 0})
    問題, 缺誤 = ([], [])
    缺拒 = 0
    for d in 題們:
        格 = f"C{d['分級C']}xS{d['分級S']}"
        if 只格 and 格 not in 只格:
            continue
        try:
            r = 指揮前置.事實表答(d['題目'])
        except Exception as e:
            r = {'判': '拒', '答': None, '因': f'例外:{e}'}
        判, 答, 因 = (r.get('判'), r.get('答'), (r.get('因') or '')[:120])
        if d.get('缺條件應拒'):
            if 判 == '答':
                缺誤.append({'id': d['id'], '題目': d['題目'], '實答': str(答)})
            else:
                缺拒 += 1
            continue
        狀 = '拒' if 判 != '答' else '對' if _同(答, d['答案']) else '錯'
        圖[格][狀] += 1
        if 狀 == '錯' or (狀 == '拒' and 格 in 基礎三格):
            問題.append({'格': 格, '狀': 狀, 'id': d['id'], '標答': d['答案'], '實答': str(答), '題目': d['題目'], '因': 因})
    print('| C\\S | S0 | S1 | S2 | S3 |')
    for c in range(4):
        print(f'| C{c} | ' + ' | '.join((f"{圖[f'C{c}xS{s}']['對']}/{圖[f'C{c}xS{s}']['錯']}/{圖[f'C{c}xS{s}']['拒']}" for s in range(4))) + ' |')
    總 = {k: sum((v[k] for v in 圖.values())) for k in ('對', '錯', '拒')}
    print(f"正常題 對 {總['對']}／錯 {總['錯']}／拒 {總['拒']}；缺條件應拒 擋 {缺拒}／誤答 {len(缺誤)}")
    print(f'基礎三格拒＋全部錯：{len(問題)}')
    for p in 問題:
        print(f"  {p['格']} {p['狀']} {p['id']} 標{p['標答']} 得{p['實答']}｜{p['題目'][:110]}｜{p['因'][:90]}")
    for p in 缺誤:
        print(f"  缺條件誤答 {p['id']} 得{p['實答']}｜{p['題目'][:110]}")
    if a.出:
        Path(a.出).write_text(json.dumps({'熱圖': dict(圖), '總': 總, '問題': 問題, '缺條件誤答': 缺誤}, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    main()
