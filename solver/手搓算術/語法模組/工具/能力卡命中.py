# -*- coding: utf-8 -*-
import collections
import importlib.util
import json
import os
import sys
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOD))
os.chdir(MOD)
os.environ.update({'結果沿用': '0', '引擎後備秒': '0', '指揮前置量測': '1'})

def _載(名, 檔):
    s = importlib.util.spec_from_file_location(名, MOD / '工具' / 檔)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

def 合(檔們):
    列 = [json.loads(l) for f in 檔們 for l in open(f, encoding='utf-8')]
    尺計 = collections.defaultdict(collections.Counter)
    for o in 列:
        if not o['命中']:
            continue
        尺計[o['尺']]['命中'] += 1
        尺計[o['尺']][f"{o['無卡']}→{o['有卡']}"] += 1
    for r, c in sorted(尺計.items()):
        print(r, dict(c))
    壞 = [o for o in 列 if o['命中'] and (o['無卡'] == '對' and o['有卡'] != '對' or o['有卡'] == '錯')]
    for o in 壞:
        print(f"  ✗ {o['號']}（{o['尺']}）：{o['無卡']} → {o['有卡']} {o['答']} 標 {o['標']}")
    for o in 列:
        if o['命中'] and o['無卡'] == '拒' and (o['有卡'] == '對'):
            print(f"  ＋ {o['號']}（{o['尺']}）")
    print(f"共 {len(列)} 題｜命中 {sum((o['命中'] for o in 列))}｜壞 {len(壞)}")
    return 1 if 壞 else 0

def main(a):
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return 2
    if a[0] == '--合':
        return 合(a[1:])
    取 = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    卡 = 取('--卡')
    基 = {}
    for l in open(取('--基'), encoding='utf-8'):
        o = json.loads(l)
        基[o['尺'], o['號']] = o['事實表']['判']
    要尺 = [a[i + 1] for i, x in enumerate(a) if x == '--尺'] or sorted({r for r, _ in 基})
    片, 共 = (int(x) for x in 取('--分', '0/1').split('/'))
    量 = _載('指揮前置量測', '指揮前置量測.py')
    跑 = _載('跑檔', '跑檔.py')
    import 每句出事實 as M
    import 指揮前置 as 指
    中 = [False]

    def 包(f):

        def g(*x):
            r = f(*x)
            if r is None:
                中[0] = True
            return r
        return g
    有句 = [(n, 包(f) if n == 卡 else f) for n, f in M._句讀者們()]
    有問 = [(n, 包(f) if n == 卡 else f) for n, f in M._問讀者們()]
    if not any((n == 卡 for n, _ in 有句 + 有問)):
        print(f'卡 {卡} 沒掛上')
        return 2
    無句 = [(n, f) for n, f in 有句 if n != 卡]
    無問 = [(n, f) for n, f in 有問 if n != 卡]

    def 判(t, 句們, 問們):
        M._句讀者快, M._問讀者快 = (句們, 問們)
        r = 指.事實表答(t['文'])
        if r['判'] != '答':
            return ('拒', None)
        return ('對' if 跑._同(r['答'], t['標']) else '錯', r['答'])
    出 = open(取('--出'), 'w', encoding='utf-8')
    i = -1
    for 尺 in 要尺:
        for t in 量.尺題(尺):
            i += 1
            if i % 共 != 片:
                continue
            中[0] = False
            j, 答 = 判(t, 有句, 有問)
            o = {'尺': 尺, '號': t['號'], '命中': 中[0], '有卡': j, '答': str(答), '標': str(t['標']), '基': 基.get((尺, t['號']))}
            if 中[0]:
                o['無卡'], _ = 判(t, 無句, 無問)
            出.write(json.dumps(o, ensure_ascii=False) + '\n')
            出.flush()
    return 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
