# -*- coding: utf-8 -*-
import json, os, sys, runpy, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
import 造表2 as Z
記 = json.load(open(os.path.join(HERE, '枝記.json'), encoding='utf-8')) if os.path.exists(os.path.join(HERE, '枝記.json')) else {}
原 = Z._枝

def 枝(a, b, *k, **kw):
    記[f'{a}/{b}'] = 記.get(f'{a}/{b}', 0) + 1
    return 原(a, b, *k, **kw)
Z._枝 = 枝
for 名 in sys.argv[1:]:
    argv = sys.argv
    sys.argv = [名 + '.py']
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(os.path.join(HERE, 名 + '.py'), run_name='__main__')
    except SystemExit:
        pass
    except Exception as e:
        print('跑不起來', 名, repr(e)[:80])
    sys.argv = argv
    json.dump(記, open(os.path.join(HERE, '枝記.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('好', 名, len(記), flush=True)
