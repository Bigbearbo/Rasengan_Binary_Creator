# -*- coding: utf-8 -*-
import collections, importlib.abc, importlib.machinery, importlib.util, json, os, subprocess, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
REPO = Path('__internal__/Agent共用')
鎖 = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--鎖=')), None)

class 鎖版(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    根 = os.path.normcase(str(REPO / '專案' / '手搓算術')) + os.sep

    def __init__(self):
        self.源 = {}

    def find_spec(self, name, path, target=None):
        if name in self.源:
            return importlib.util.spec_from_loader(name, self, origin='git:' + name, is_package=self.源[name][1])
        s = importlib.machinery.PathFinder.find_spec(name, path)
        if s is None or not s.origin or (not s.origin.endswith('.py')):
            return None
        o = os.path.abspath(s.origin)
        if not os.path.normcase(o).startswith(self.根):
            return None
        rel = os.path.relpath(o, REPO).replace(os.sep, '/')
        r = subprocess.run(['git', 'show', f'{鎖}:{rel}'], cwd=REPO, capture_output=True)
        if r.returncode != 0:
            raise ModuleNotFoundError(f'鎖版 {鎖[:8]} 沒有 {rel}', name=name)
        self.源[name] = (r.stdout.decode('utf-8'), s.submodule_search_locations is not None, o)
        return importlib.util.spec_from_loader(name, self, origin='git:' + name, is_package=self.源[name][1])

    def create_module(self, spec):
        return None

    def exec_module(self, m):
        src, pkg, f = self.源[m.__name__]
        m.__file__ = f
        if pkg:
            m.__path__ = [os.path.dirname(f)]
        exec(compile(src, f, 'exec'), m.__dict__)
if 鎖:
    sys.meta_path.insert(0, 鎖版())
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', HERE):
    sys.path.insert(0, str(p))
變形 = [('Nina bought 3 boxes. Each box contains 6 pencils. Each pencil costs $2. How much did Nina spend?', 36), ('Omar buys 7 crates. There are 12 apples in each crate. Each apple costs $3. How much money does Omar pay?', 252), ('Kim buys 4 bags. Each bag has 15 marbles. A marble costs $2. How much does Kim spend?', 120), ('Leo has 4 fewer boxes than Ana. Ana has 10 boxes. Each box has 6 toys. How many toys does Leo have?', 36), ('Ben has twice as many bags as Cal. Ben has 14 bags. Each bag holds 5 apples. How many apples does Cal have?', 35), ('Sara has 8 more trays than Tim. Sara has 20 trays. There are 3 cups on each tray. How many cups does Tim have?', 36), ('There are 5 pens in each box. Jo has 4 boxes. How many pens does Jo have?', 20)]
反例 = [('Quinton buys 5 packets. Each packet has 9 cupcakes. Each cupcake costs $9. How many cupcakes does Quinton buy?', 45, '不錯'), ('Melissa has 3 times as many crates as Stella. Melissa has 45 crates. Each crate has 4 clocks. Stella gives away 2 crates. How many clocks does Stella have?', 52, '不錯'), ('Ann buys 2 bags. Each bag has 10 apples. Each apple weighs 3 ounces. How much money does Ann spend?', None, '拒'), ('Mary buys 2 bundles. Each bundle has 10 stickers. 3/5 of the stickers are green. Each sticker costs $1. How much money does Mary spend?', None, '拒'), ('Quinton buys 5 packets. Each packet costs $9. How much money does Quinton spend?', 45, '不變'), ('Jo has 4 boxes. Jo has 7 pens. There are 5 pens in each box. How many pens does Jo have?', None, '不變'), ('Amelia has 2 cartons. Each carton has 5 apples. Linda has 15 apples. Linda gives Amelia 6 apples. How many apples does Amelia have now?', 16, '不錯'), ('Tom has 3 crates. Each crate has 4 pears. Tom buys 5 pears. How many pears does Tom have?', 17, '不變')]

def judge(z, g):
    if z.get('status') != 'ok':
        return '拒'
    try:
        return '對' if g is not None and Fraction(str(z['value'])) == Fraction(str(g)) else '錯'
    except Exception:
        return '錯'

def main():
    sys.path.insert(0, '__internal__/團隊系統')
    from 排程守門 import 守門
    守門('Claude子代理-#348組題器讀回', '量綱鏈句 關／開 英文入口量測（#348）', mb=700, 分=30)
    import 考v2_程式讀題 as K
    import 逐句多路 as M
    t0 = time.time()
    res = {'作者': 'Claude子代理-#348組題器讀回', '鎖版': 鎖, '日期': time.strftime('%Y-%m-%d %H:%M')}

    def 跑(q, on):
        M.量綱鏈句強制 = on
        try:
            return K.主線(q)
        except Exception as ex:
            return {'status': '例外', 'value': None, '路由': f'{type(ex).__name__}: {ex}'[:120]}

    def 兩臂(q):
        return {False: 跑(q, False), True: 跑(q, True)}
    A = collections.defaultdict(lambda: {'收': 0, '關': 0, '開': 0, '開錯': 0})
    A例 = []
    for l in open(MOD / '組題器' / '高階卡.jsonl', encoding='utf-8'):
        d = json.loads(l)
        if not d.get('說得出'):
            continue
        g = d['主鏈']['值']
        z = 兩臂(d['英文'])
        j0, j1 = (judge(z[False], g), judge(z[True], g))
        a = A[d['樣板']]
        a['收'] += 1
        a['關'] += j0 == '對'
        a['開'] += j1 == '對'
        a['開錯'] += j1 == '錯'
        if (j0, z[False].get('value')) != (j1, z[True].get('value')) or j1 == '錯':
            A例.append({'樣板': d['樣板'], '英文': d['英文'], '卡': d['卡'], '標': g, '關': [j0, z[False].get('value')], '開': [j1, z[True].get('value')], '開lines': z[True].get('lines')})
    res['A高階卡'] = {'樣板': dict(A), '合計': {k: sum((v[k] for v in A.values())) for k in ('收', '關', '開', '開錯')}, '例': A例[:40]}
    print('A', res['A高階卡']['合計'], round(time.time() - t0), flush=True)
    import 取題
    B = {'開發題': 0, '開臂跑': 0, '關': collections.Counter(), '開': collections.Counter(), '改變': []}
    for d in 取題.開發題(標答=True):
        B['開發題'] += 1
        q = d.get('題目') or ''
        g = d.get('標答')
        z0 = 跑(q, False)
        j0 = judge(z0, g)
        if z0.get('status') == 'ok' and z0.get('路由') in ('規則先答', '逐句多路'):
            z1, j1 = (z0, j0)
        else:
            B['開臂跑'] += 1
            z1 = 跑(q, True)
            j1 = judge(z1, g)
        B['關'][j0] += 1
        B['開'][j1] += 1
        if (j0, z0.get('value')) != (j1, z1.get('value')):
            B['改變'].append({'題': d['題號'], '關': j0, '開': j1, '值': [z0.get('value'), z1.get('value')], '標答': g, '開路由': z1.get('路由'), '開lines': z1.get('lines')})
    B['對→錯'] = [x['題'] for x in B['改變'] if x['關'] == '對' and x['開'] == '錯']
    B['拒→錯'] = [x['題'] for x in B['改變'] if x['關'] == '拒' and x['開'] == '錯']
    B['對→拒'] = [x['題'] for x in B['改變'] if x['關'] == '對' and x['開'] == '拒']
    B['新對'] = [x['題'] for x in B['改變'] if x['關'] != '對' and x['開'] == '對']
    B['關'], B['開'] = (dict(B['關']), dict(B['開']))
    res['B開發題'] = B
    print('B', {k: v for k, v in B.items() if k != '改變'}, round(time.time() - t0), flush=True)
    C = []
    for q, g in 變形:
        z = 兩臂(q)
        C.append({'種': '變形', '題': q, '標': g, '關': judge(z[False], g), '開': judge(z[True], g), '值': z[True].get('value'), 'lines': z[True].get('lines')})
    for q, g, 要 in 反例:
        z = 兩臂(q)
        j0, jj = (judge(z[False], g), judge(z[True], g))
        ok = {'不錯': jj != '錯', '拒': jj == '拒', '不變': (j0, z[False].get('value')) == (jj, z[True].get('value'))}[要]
        C.append({'種': '反例', '題': q, '要求': 要, '關': [j0, z[False].get('value')], '開': [jj, z[True].get('value')], '過': ok})
    res['C變形反例'] = C
    print('C', [(x['種'], x['關'], x['開'], x.get('過')) for x in C], round(time.time() - t0), flush=True)
    res['秒'] = round(time.time() - t0)
    (HERE / 'result_量綱鏈句.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
