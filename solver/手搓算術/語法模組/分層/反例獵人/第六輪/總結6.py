# -*- coding: utf-8 -*-
import json, os, sys
from collections import Counter, defaultdict
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, '__internal__/語法模組')
import 取題
標 = {x['題號']: x['標答'] for x in 取題.開發題(標答=True)}

def 載(f):
    p = os.path.join(HERE, f)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None

def 主表(d):
    ks = [k for k in d['結果'] if '拆不了' not in k]
    return d['結果'][ks[-1]]['逐題（不含批次2）']

def 卡表(f):
    p = os.path.join(HERE, f)
    return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()] if os.path.exists(p) else []

def 同(x, y):
    try:
        return F(str(x)) == F(str(y))
    except Exception:
        return False

def 判(r, 期):
    if r is None:
        return '無'
    if r.get('判') == '拒':
        return '拒'
    return '對' if 同(r.get('值'), 期) else '錯'
集 = [('變形', '變形卡_6.jsonl', '主鏈結果_6.json', '倉鼠結果_6老實.json'), ('複本', '複本卡_6.jsonl', '主鏈結果_6複.json', '倉鼠結果_6複.json'), ('模型', '模型卡_6.jsonl', '主鏈結果_6模.json', '倉鼠結果_6模.json')]
R = {'主': {}, '鼠': {}}
卡們 = []
for 名, cf, mf, hf in 集:
    cs = 卡表(cf)
    dm, dh = (載(mf), 載(hf))
    if not cs or not dm or (not dh):
        continue
    M, H = (主表(dm), dh['結果'])
    for 臂, T in (('主', M), ('鼠', H)):
        for k, v in T.items():
            R[臂][k] = v
    卡們 += cs
列 = []
for c in 卡們:
    o = c['原題']
    row = {'題號': c['題號'], '原題': o, '種': c['種'], '型': c['型'], '期望': c['期望'], '題': c.get('題')}
    for 臂 in ('主', '鼠'):
        ro, rv = (R[臂].get(o), R[臂].get(c['題號']))
        row[臂 + '原'] = 判(ro, 標[o])
        row[臂 + '變'] = 判(rv, c['期望'])
        row[臂 + '值'] = None if rv is None else rv.get('值')
        row[臂 + '因'] = None if rv is None else str(rv.get('拒因') or rv.get('規劃拒') or rv.get('回話') or '')[:120]
        row[臂 + '原路'] = None if ro is None else ro.get('路') or ''
    列.append(row)
複 = {r['原題']: r for r in 列 if r['種'] == '複本'}
for r in 列:
    for 臂 in ('主', '鼠'):
        c = 複.get(r['原題'])
        r[臂 + '複'] = c[臂 + '變'] if c else '無'
json.dump(列, open(os.path.join(HERE, '判卷_6總.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('卡', len(列), Counter((r['種'] for r in 列)))
for 臂, 名 in (('主', '主鏈'), ('鼠', '倉鼠')):
    print('=====', 名)
    原對 = {r['原題'] for r in 列 if r[臂 + '原'] == '對'}
    複對 = {o for o in 原對 if 複.get(o) and 複[o][臂 + '變'] == '對'}
    print(f'原題對 {len(原對)} 題；其中複本（原卡當外部卡）也對 {len(複對)} 題；複本失敗 {len(原對) - len(複對)} 題＝外部卡路徑／出卡（{名}）')
    print('複本失敗的原題路徑', Counter((複[o][臂 + '原路'] for o in 原對 - 複對 if o in 複)))
    for 集名, 條 in (('可比（原對＋複本對）', lambda r: r['原題'] in 複對), ('未校正（原對）', lambda r: r['原題'] in 原對)):
        rs = [r for r in 列 if r['種'] != '複本' and r[臂 + '原'] == '對' and 條(r)]
        c = Counter((r[臂 + '變'] for r in rs))
        n = len(rs)
        print(f"  [{集名}] 變形卡 {n} 張（{len({r['原題'] for r in rs})} 題）：真會 {c['對']}（{c['對'] / n:.1%}）｜脆 {c['拒']}｜錯 {c['錯']}" if n else '  無')
        for 種 in ('數', '名物', '名物+數', '換說法', '反轉'):
            cc = Counter((r[臂 + '變'] for r in rs if r['種'] == 種))
            if cc:
                print('     ', 種, dict(cc))
        if 集名.startswith('可比'):
            for 結 in ('拒', '錯'):
                d = Counter((r['型'] for r in rs if r[臂 + '變'] == 結))
                print(f'    {結}的題型', dict(d))
            allt = Counter((r['型'] for r in rs))
            print('    各型張數', dict(allt))
