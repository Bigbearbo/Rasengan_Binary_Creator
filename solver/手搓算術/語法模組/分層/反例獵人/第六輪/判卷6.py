# -*- coding: utf-8 -*-
import json, os, sys
from collections import Counter, defaultdict
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[1:]
卡檔 = a[0] if len(a) > 0 else '變形卡_6.jsonl'
語法 = '__internal__/語法模組'
sys.path.insert(0, 語法)
import 取題
標 = {x['題號']: x['標答'] for x in 取題.開發題(標答=True)}
卡 = [json.loads(l) for l in open(os.path.join(HERE, 卡檔), encoding='utf-8') if l.strip()]
d主 = json.load(open(os.path.join(HERE, a[1] if len(a) > 1 else '主鏈結果_6.json'), encoding='utf-8'))
d鼠 = json.load(open(os.path.join(HERE, a[2] if len(a) > 2 else '倉鼠結果_6.json'), encoding='utf-8'))
ks = [k for k in d主['結果'] if '拆不了' not in k]
主 = d主['結果'][ks[-1]]['逐題（不含批次2）']
鼠 = d鼠['結果']

def 同(x, y):
    try:
        return F(str(x)) == F(str(y))
    except Exception:
        return False

def 判(r, 期):
    if r is None:
        return '無'
    j = r.get('判')
    if j == '拒':
        return '拒'
    v = r.get('值')
    return '對' if 同(v, 期) else '錯'

def 取(臂, k):
    return (主 if 臂 == '主' else 鼠).get(k)
out = []
for c in 卡:
    o = c['原題']
    row = {'題號': c['題號'], '原題': o, '種': c['種'], '型': c['型'], '期望': c['期望'], '題': c['題']}
    for 臂 in ('主', '鼠'):
        ro, rv = (取(臂, o), 取(臂, c['題號']))
        row[臂 + '原'] = 判(ro, 標[o])
        row[臂 + '變'] = 判(rv, c['期望'])
        row[臂 + '值'] = None if rv is None else rv.get('值')
        row[臂 + '路'] = None if rv is None else rv.get('路') or rv.get('拒因') or rv.get('回話')
        row[臂 + '拒因'] = None if rv is None else rv.get('拒因') or rv.get('規劃拒') or rv.get('回話')
    out.append(row)
json.dump(out, open(os.path.join(HERE, '判卷_6.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for 臂, 名 in (('主', '主鏈'), ('鼠', '倉鼠')):
    原對 = [r for r in out if r[臂 + '原'] == '對']
    n原 = len({r['原題'] for r in 原對})
    c = Counter((r[臂 + '變'] for r in 原對))
    t = len(原對)
    print(f"{名}：原題對 {n原} 題（變形卡 {t} 張）→ 真會（變形也對）{c['對']} ｜脆（拒）{c['拒']} ｜最嚴重（錯）{c['錯']} ｜無結果 {c['無']}  真會率 {c['對'] / t:.1%}" if t else 名 + ' 無')
    for 種 in ('數', '名物', '名物+數'):
        cc = Counter((r[臂 + '變'] for r in 原對 if r['種'] == 種))
        print('   ', 種, dict(cc))
    型 = defaultdict(Counter)
    for r in 原對:
        型[r['型']][r[臂 + '變']] += 1
    for k, v in sorted(型.items()):
        print('   型', k, dict(v))
    不 = [r for r in out if r[臂 + '原'] != '對']
    print('   （原題非對 ', Counter((r[臂 + '原'] for r in 不)), '張，不入真會率）')
