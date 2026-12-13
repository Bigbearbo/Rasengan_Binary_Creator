# -*- coding: utf-8 -*-
import collections, importlib.abc, importlib.machinery, importlib.util, json, os, re, subprocess, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
REPO = Path('__internal__/Agent共用')
鎖 = next((a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('--鎖=')), None)
快 = '--快' in sys.argv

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
變形 = [('換說法 to B', 'Javier has 80 cookies. Jillian has 26 cookies. Javier gives half of his cookies to Jillian. Javier loses 4 cookies. How many cookies does Javier have now?', 36), ('換比例詞 one-third＋問收方', 'Mary has 90 stickers. Pauline has 30 stickers. Mary gave Pauline one-third of her stickers. How many stickers does Pauline have now?', 60), ('換比例詞 20%＋非人名收方', 'Tom has 50 marbles. Tom gives 20% of his marbles to his brother. How many marbles does Tom have left?', 40), ('換時序：先吃再給（給出前＝60）', 'Lisa has 64 apples. Ben has 5 apples. Lisa eats 4 apples. Then she gives Ben a quarter of the apples. How many apples does Ben have now?', 20), ('lost 3/4 of them', 'Sam has 120 stickers. He lost 3/4 of them. How many stickers does Sam have now?', 30), ('並列句 and gives half of them away', 'Nina buys 60 pencils and gives half of them away. How many pencils does Nina have now?', 30), ('換數字 2/5＋問收方', 'Carl has 45 cards. Dan has 10 cards. Carl gives Dan 2/5 of the cards. How many cards does Dan have now?', 28), ('整數版 雙賓語＋量綱鏈干擾', 'Lovely has 4 boxes. Each box has 9 books. Kylie has 13 books. Kylie gives Lovely 2 books. How many books does Kylie have now?', 11), ('連兩次（第二次＝剩下的一半）', 'Amy has 100 beads. She gives half of them to Kim. Then she gives half of the beads she has left to Joe. How many beads does Amy have now?', 25)]
反例 = [('Javier has 60 cookies. Half of the cookies are eaten by his dog. How many cookies does Javier have left?', 30, '不認'), ('Javier has 60 cookies. Javier gives Jillian half of the 40 cookies. How many cookies does Javier have now?', None, '不認'), ('Ann has 30 cookies. Beth has 4 cookies. Ann gives her half of the cookies. How many cookies does Beth have now?', None, '不認'), ('Javier has 80 dollars. Javier spends half of his money on a book. How much money does Javier have left?', 40, '不認'), ('Tom walked half of the way to school. The way is 4 miles. How many miles did Tom walk?', 2, '不認'), ('Javier has 60 cookies. Javier gives Jillian half of the cookies he baked yesterday. How many cookies does Javier have now?', 30, '不錯'), ('Ann has 30 cookies. Ann gives each friend 3 cookies. She has 4 friends. How many cookies does Ann have now?', 18, '不認'), ('Kylie has 20 dollars. Kylie gives Lovely 2 dollars. How much money does Kylie have now?', 18, '不認'), ('Amelia has 3 cartons. Each carton has 4 apples. Linda has 15 apples. Linda gives Amelia 6 apples. How many apples does Amelia have now?', 18, '不錯'), ('Amelia has 3 cartons. Each carton has 4 apples. Linda has 16 apples. Linda gives Amelia half of her apples. How many apples does Amelia have now?', 20, '不錯')]
原三題 = [('train-514', 'Clara brings a package of 100 stickers to school. She gives 10 stickers to a boy she likes. She gives half of the stickers which she has left to her best friends. How many stickers does Clara have left?', 45), ('train-3072', 'Martha has 18 crayons. She lost half of them, so she bought a new set of 20 crayons. How many crayons in total does Martha have after the purchase?', 29), ('train-3357', 'James buys 100 tennis balls and gives half of them away.  The other half he puts into 5 large containers.  How many tennis balls go in each container?', 10)]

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
    守門('Claude子代理-#348份額移轉讀題', '份額移轉句 關／開 英文入口量測（#348）', mb=700, 分=10 if 快 else 30)
    import 考v2_程式讀題 as K
    import 逐句多路 as M
    import 份額移轉句 as SH
    t0 = time.time()
    res = {'作者': 'Claude子代理-#348份額移轉讀題', '鎖版': 鎖, '日期': time.strftime('%Y-%m-%d %H:%M')}

    def 兩臂(q):
        out = {}
        for on in (False, True):
            M.份額移轉句強制 = on
            try:
                out[on] = K.主線(q)
            except Exception as ex:
                out[on] = {'status': '例外', 'value': None, '路由': f'{type(ex).__name__}: {ex}'[:120]}
        return out

    def 認(q):
        M.份額移轉句強制 = True
        r = M.讀(q)
        return ([x['原句'] for x in r.get('逐句', []) if '份額' in (x.get('路') or {})], r)
    A = collections.defaultdict(lambda: {'收': 0, '關': 0, '開': 0, '開錯': 0})
    A例 = []
    for l in open(MOD / '組題器' / '高階卡.jsonl', encoding='utf-8'):
        d = json.loads(l)
        if not d.get('說得出'):
            continue
        if 快 and d['樣板'] not in ('帳本＋比例移轉', '量綱鏈＋帳本移轉'):
            continue
        g = d['主鏈']['值']
        z = 兩臂(d['英文'])
        a = A[d['樣板']]
        a['收'] += 1
        j0, j1 = (judge(z[False], g), judge(z[True], g))
        a['關'] += j0 == '對'
        a['開'] += j1 == '對'
        a['開錯'] += j1 == '錯'
        if j0 != j1 or j1 == '錯' or (快 and j1 != '對'):
            ex = {'英文': d['英文'], '樣板': d['樣板'], '卡': d['卡'], '標': g, '關': [j0, z[False].get('value')], '開': [j1, z[True].get('value')], '開lines': z[True].get('lines'), '開拒因': z[True].get('逐句多路拒因')}
            A例.append(ex)
            if 快:
                print(json.dumps(ex, ensure_ascii=False), flush=True)
    res['A高階卡'] = {'樣板': dict(A), '合計': {k: sum((v[k] for v in A.values())) for k in ('收', '關', '開', '開錯')}, '例': A例[:30]}
    print('A', res['A高階卡']['合計'], {k: v for k, v in A.items() if '移轉' in k}, round(time.time() - t0), flush=True)
    if not 快:
        import 取題
        pat = re.compile(f'\\b{SH.RB._FRAC} of |\\b{SH._GIVE}\\b', re.I)
        B = {'開發題': 0, '有比例of': 0, '份額認得': 0, '關': collections.Counter(), '開': collections.Counter(), '改變': []}
        for d in 取題.開發題(標答=True):
            B['開發題'] += 1
            q = d.get('題目') or ''
            if not q or not pat.search(q):
                continue
            B['有比例of'] += 1
            z = 兩臂(q)
            j0, j1 = (judge(z[False], d.get('標答')), judge(z[True], d.get('標答')))
            B['關'][j0] += 1
            B['開'][j1] += 1
            if (j0, z[False].get('value')) != (j1, z[True].get('value')):
                B['改變'].append({'題': d['題號'], '關': j0, '開': j1, '值': [z[False].get('value'), z[True].get('value')], '標答': d.get('標答'), '開lines': z[True].get('lines'), '開拒因': z[True].get('逐句多路拒因')})
        for k, (a, b) in {'對→錯': ('對', '錯'), '拒→錯': ('拒', '錯'), '對→拒': ('對', '拒')}.items():
            B[k] = [x['題'] for x in B['改變'] if x['關'] == a and x['開'] == b]
        B['新對'] = [x['題'] for x in B['改變'] if x['關'] != '對' and x['開'] == '對']
        B['關'], B['開'] = (dict(B['關']), dict(B['開']))
        res['B開發題'] = B
        print('B', {k: v for k, v in B.items() if k != '改變'}, round(time.time() - t0), flush=True)
    C = []
    for 種, q, g in 變形:
        z = 兩臂(q)
        C.append({'種': '變形', '說明': 種, '題': q, '標': g, '關': judge(z[False], g), '開': judge(z[True], g), '值': z[True].get('value'), 'lines': z[True].get('lines'), '開拒因': z[True].get('逐句多路拒因')})
        if C[-1]['開'] != '對':
            C[-1]['逐句'] = [(x['句號'], x.get('判'), x.get('路'), x.get('份額試')) for x in 認(q)[1].get('逐句', [])]
    for q, g, 要 in 反例:
        z = 兩臂(q)
        讀到, _ = 認(q)
        jj = judge(z[True], g)
        ok = {'不認': not 讀到 and jj != '錯', '不錯': jj != '錯'}[要]
        C.append({'種': '反例', '題': q, '要求': 要, '份額讀到': 讀到, '關': judge(z[False], g), '開': jj, '值': z[True].get('value'), '過': ok})
    for pid, q, g in 原三題:
        z = 兩臂(q)
        讀到, r = 認(q)
        C.append({'種': '原題', '題號': pid, '題': q, '標': g, '關': judge(z[False], g), '開': judge(z[True], g), '值': z[True].get('value'), '份額讀到': 讀到, 'lines': r.get('lines'), '拒因': r.get('拒因'), '逐句': [(x['句號'], x.get('判'), x.get('路'), x.get('份額試')) for x in r.get('逐句', [])]})
    res['C變形反例原題'] = C
    for x in C:
        print('C', json.dumps(x, ensure_ascii=False)[:900], flush=True)
    res['秒'] = round(time.time() - t0)
    if not 快:
        (HERE / 'result_份額移轉句.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    main()
