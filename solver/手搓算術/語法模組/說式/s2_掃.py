# -*- coding: utf-8 -*-
import os, sys, types
G = '__internal__/語法模組'
團 = '__internal__/團隊系統'
sys.path[:0] = [G, os.path.join(G, '資訊句'), 團]
os.chdir(G)
kv = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in sys.argv[1:] if x.startswith('--') and '=' in x}
我的 = [os.path.join(G, '說式', f) for f in os.listdir(os.path.join(G, '說式')) if f.endswith('.py')] + [os.path.join(G, p) for p in kv.get('--磁碟', '').split(',') if p]
if not os.environ.get('鎖版跑'):
    os.environ['鎖版磁碟'] = os.pathsep.join(我的)
import 鎖版跑
鎖版跑.自動鎖(__file__)
if '--不排程' not in sys.argv:
    from 排程守門 import 守門
    守門(os.environ.get('S線身分', 'Claude子代理-S線第七任'), '開關差掃描（S 線；開發卡帳翻）', mb=500, 分=10)
import importlib
from 分層 import 開關差掃描 as K
模們 = [a for a in sys.argv[1:] if not a.startswith('-')] or ['其餘', '折扣']
答們 = []
for m in 模們:
    m, _, 解 = m.partition('@')
    mod = importlib.import_module('分層.' + m)
    if 解:
        import 解析 as _J
        if m == '轉換層':
            mod = types.SimpleNamespace(答=lambda ls, _m=mod: _m.答(_J.parse(list(ls)), 開=_m.全功能), __name__=mod.__name__ + '@全功能')
        else:
            mod = types.SimpleNamespace(答=lambda ls, _m=mod: _m.答(_J.parse(list(ls))), __name__=mod.__name__ + '@解析')
    elif not hasattr(mod, '答'):
        mod = types.SimpleNamespace(答=mod.解, __name__=mod.__name__)
    答們.append(mod)
關模名, 變數 = kv.get('--關', '說式:開').split(':')
關模 = importlib.import_module(關模名 if 關模名 == '說式' else '分層.' + 關模名)
只 = set(kv['--只題'].split(',')) if '--只題' in kv else None
if '--說計' in sys.argv:
    import collections, 取題
    計, 因, 例 = (collections.Counter(), collections.Counter(), {})
    for d in 取題.開發題():
        for 路 in ('帳', '翻'):
            try:
                ls = K.餵(d['卡'], 路)
            except Exception:
                continue
            for mod in 答們:
                r = K._答(mod, ls)
                if r.get('status') == 'ok':
                    s = str(r.get('說式') or '沒說式欄')
                    計[mod.__name__, s == 'VM'] += 1
                    if s != 'VM':
                        因[s[:50]] += 1
                        例.setdefault(s[:50], (d['題號'], 路, r.get('式')))
    print(dict(計))
    for k, n in 因.most_common(12):
        print(n, k, 例[k])
    sys.exit(0)
統 = K.掃(答們, 關模, 變數, 只題=只)
print(鎖版跑.版資訊())
sys.exit(K.報(統, 0.1))
