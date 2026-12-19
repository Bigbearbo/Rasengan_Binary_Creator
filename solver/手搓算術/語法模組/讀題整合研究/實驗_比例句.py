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
變形 = [('A school has 600 students. 3/5 of the students are girls. How many girls are there?', 360), ('Maria has 45 marbles. 40% of the marbles are blue. How many blue marbles does Maria have?', 18), ('Tom has 4 boxes. Each box has 12 crayons. A quarter of the crayons are broken. How many broken crayons does Tom have?', 12), ('Lisa has 60 flowers. 1/3 of the flowers are red. 1/4 of the flowers are yellow. The rest are white. How many flowers are white?', 25), ('Of the 36 cars, 2/3 are red, and the rest are blue. How many cars are blue?', 12)]
反例 = [('Sam walked 3/5 of a mile. Then he walked 2 more miles. How many miles did he walk?', Fraction(13, 5), '不認'), ('Ann has 20 apples. Half of the apples are red. How many apples does Ann have?', 20, '不錯'), ('Ann has 20 apples. Half of the apples are red. How many green apples does Ann have?', None, '拒'), ('Javier has 60 cookies. Half of the cookies are eaten by his dog. How many cookies does Javier have left?', 30, '不認')]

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
    守門('Claude子代理-英文入口比例句', '比例句 關／開 英文入口量測（#348）', mb=700, 分=25)
    import 考v2_程式讀題 as K
    import 逐句多路 as M
    import 比例句 as RB
    import 題文正規
    t0 = time.time()
    res = {'作者': 'Claude子代理-英文入口比例句', '鎖版': 鎖, '日期': time.strftime('%Y-%m-%d %H:%M')}

    def 兩臂(q):
        out = {}
        for on in (False, True):
            M.比例句強制 = on
            try:
                out[on] = K.主線(q)
            except Exception as ex:
                out[on] = {'status': '例外', 'value': None, '路由': f'{type(ex).__name__}: {ex}'[:120]}
        return out
    A = collections.defaultdict(lambda: {'收': 0, '關': 0, '開': 0})
    A例 = []
    for l in open(MOD / '組題器' / '高階卡.jsonl', encoding='utf-8'):
        d = json.loads(l)
        if not d.get('說得出'):
            continue
        g = d['主鏈']['值']
        z = 兩臂(d['英文'])
        a = A[d['樣板']]
        a['收'] += 1
        a['關'] += judge(z[False], g) == '對'
        a['開'] += judge(z[True], g) == '對'
        if judge(z[True], g) == '錯' or judge(z[False], g) == '錯' or (judge(z[True], g) == '對' and len(A例) < 6):
            A例.append({'英文': d['英文'], '卡': d['卡'], '標': g, '關': [judge(z[False], g), z[False].get('value')], '開': [judge(z[True], g), z[True].get('value')], '開lines': z[True].get('lines')})
    res['A高階卡'] = {'樣板': dict(A), '合計': {k: sum((v[k] for v in A.values())) for k in ('收', '關', '開')}, '例': A例[:20]}
    print('A', res['A高階卡']['合計'], round(time.time() - t0), flush=True)
    import 取題
    B = {'開發題': 0, '比例句認得': 0, '關': collections.Counter(), '開': collections.Counter(), '改變': []}
    for d in 取題.開發題(標答=True):
        B['開發題'] += 1
        q = d.get('題目') or ''
        if not q or not any((RB.讀(s) for s in 題文正規.切句(q, '縮寫合併'))):
            continue
        B['比例句認得'] += 1
        z = 兩臂(q)
        j0, j1 = (judge(z[False], d.get('標答')), judge(z[True], d.get('標答')))
        B['關'][j0] += 1
        B['開'][j1] += 1
        if (j0, z[False].get('value')) != (j1, z[True].get('value')):
            B['改變'].append({'題': d['題號'], '關': j0, '開': j1, '值': [z[False].get('value'), z[True].get('value')], '標答': d.get('標答'), '開拒因': z[True].get('逐句多路拒因')})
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
        認 = [s for s in 題文正規.切句(q, '縮寫合併') if RB.讀(s)]
        jj = judge(z[True], g)
        ok = {'不認': not 認 and jj != '錯', '不錯': jj != '錯', '拒': jj == '拒'}[要]
        C.append({'種': '反例', '題': q, '要求': 要, '比例句認出': 認, '關': judge(z[False], g), '開': jj, '值': z[True].get('value'), '過': ok})
    res['C變形反例'] = C
    print('C', [(x['種'], x['關'], x['開'], x.get('過')) for x in C], round(time.time() - t0), flush=True)
    res['秒'] = round(time.time() - t0)
    (HERE / 'result_比例句.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
