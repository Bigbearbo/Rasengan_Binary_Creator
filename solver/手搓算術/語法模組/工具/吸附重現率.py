# -*- coding: utf-8 -*-
import sys, os, json, collections
from multiprocessing import Pool
from fractions import Fraction
M = '__internal__/語法模組'
這 = os.path.join(M, '分層', '比賽')
sys.path.insert(0, M)
os.chdir(M)
os.environ.setdefault('結果沿用', '0')
os.environ.setdefault('讀不懂自動報', '0')

def _載():
    import importlib.util
    spec = importlib.util.spec_from_file_location('全掃', M + '/工具/吸附層全掃.py')
    T = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(T)
    return T

def 跑片(arg):
    片, 共 = arg
    T = _載()
    import 吸附 as 吸
    import 概念觸發
    import 吸附寫表 as W
    out = []
    i = -1
    for 名, 列 in T.預設題():
        for d in 列:
            i += 1
            if i % 共 != 片:
                continue
            正 = 概念觸發.整題正規(d['題'])
            try:
                r = 吸.解(正)
            except Exception:
                continue
            if not r or r.get('值') is None:
                continue
            v = Fraction(str(r['值']))
            vs = str(int(v)) if v == int(v) else str(float(v))
            標們 = d.get('可接受') or [d['標']]
            if not any((T.判(vs, t) == '對' for t in 標們)):
                continue
            try:
                o = W.模擬(正)
            except Exception as e:
                o = {'表': None, '缺': [f'寫表例外:{type(e).__name__}'], '判': None, '值': None, '拒因': str(e)[:100], '草表': ''}
            重 = o['判'] == '答' and o['值'] is not None and (Fraction(str(o['值'])) == v)
            out.append({'集': 名, '題': d['題'], '吸附答': vs, '重現': 重, '缺': o['缺'], '判': o['判'], '值': str(o['值']) if o['值'] is not None else None, '拒因': o.get('拒因'), '表': o.get('草表')})
    return out
if __name__ == '__main__':
    共 = min(2, int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    with Pool(共) as p:
        全 = [x for 片 in p.map(跑片, [(k, 共) for k in range(共)]) for x in 片]
    json.dump(全, open(os.path.join(這, '重現率.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    n, 重 = (len(全), sum((x['重現'] for x in 全)))
    print(f'重現率 {重}/{n}')
    分 = collections.Counter()
    例 = {}
    for x in 全:
        if x['重現']:
            continue
        if x['缺']:
            k = '缺:' + x['缺'][0]
        elif x['判'] == '答':
            k = '值不同'
        else:
            k = f"因果模擬{x['判']}:" + str(x['拒因'] or '')[:40]
        分[k] += 1
        例.setdefault(k, x)
    for k, c in 分.most_common():
        e = 例[k]
        print(f"{c:4d}  {k}  | 例：{e['題'][:150]}（吸附 {e['吸附答']}，模擬 {e['值']}）")
