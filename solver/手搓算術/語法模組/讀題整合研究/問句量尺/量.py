# -*- coding: utf-8 -*-
import sys, re, json, collections
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 判分 as J

def 換名(x):
    q = x['問句']
    m = x['主']
    if J.主類(m, q) == '要前文' and m.isalpha() and m.islower() and (m not in ('they', 'he', 'she', 'we', 'i', 'it', 'you', 'all', 'recipe', 'bill')):
        q = re.sub('\\b(he|she)\\b', m.capitalize(), q, count=1)
    return q

def 讀器(名):
    if 名 == 'a+':
        import 讀法_主線 as A
        return lambda x: A.讀(換名(x))
    if 名 == 'a':
        import 讀法_主線 as A
        return A.讀
    if 名 == 'b':
        import 讀法_W109 as W
        return W.讀
    if 名 == 'b2':
        import 讀法_W109 as W
        return W.讀問句規則
    if 名 == 'c':
        d = json.loads((HERE / '讀法_NIM結果.json').read_text(encoding='utf-8'))
        return lambda q: tuple(d[q]) if d.get(q) else None
    raise SystemExit('沒有這個讀法 ' + 名)

def 錯法(x, r, j):
    g = j['格']
    壞 = [k for k, v in g.items() if not v]
    return '＋'.join(壞)
if __name__ == '__main__':
    a = sys.argv
    J.嚴 = '--嚴' in a
    法們 = (a[a.index('--讀法') + 1] if '--讀法' in a else 'a,b,b2').split(',')
    D0 = json.loads((HERE / '標準_300.json').read_text(encoding='utf-8'))
    D = [x for x in D0 if not (x['主'] == '名值' or any((c in x['物'] for c in '·,()')))]
    print('標準不明（主＝名值、物是式子）剔除', len(D0) - len(D), '，剩', len(D))
    out = {}
    for 法 in 法們:
        f = 讀器(法)
        c = collections.Counter()
        格 = collections.Counter()
        格讀 = collections.Counter()
        錯 = collections.Counter()
        類 = collections.Counter()
        細 = []
        for x in D:
            r = f(x) if 法 == 'a+' else f(x['問句'])
            j = J.判(x, r)
            c[j['結果']] += 1
            類[j['主類'], j['結果']] += 1
            if j['格']:
                for k, v in j['格'].items():
                    格讀[k] += 1
                    格[k] += not v
                if j['結果'] == '錯':
                    錯[錯法(x, r, j)] += 1
            細.append({'題號': x['題號'], '問句': x['問句'], '讀': r, '標準': [x['主'], x['物'], x['時']], '結果': j['結果'], '格': j['格'], '主類': j['主類']})
        out[法] = {'對錯拒': dict(c), '有讀出的題中各格錯': {k: f'{格[k]}/{格讀[k]}' for k in 格讀}, '錯法': dict(錯.most_common()), '主類×結果': {f'{k[0]}/{k[1]}': v for k, v in 類.items()}, '細': 細}
        print(法, dict(c), '各格錯', {k: f'{格[k]}/{格讀[k]}' for k in 格讀}, '錯法', dict(錯.most_common(5)))
    (HERE / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
