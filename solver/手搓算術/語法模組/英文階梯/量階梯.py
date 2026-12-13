# -*- coding: utf-8 -*-
import collections
import json
import random
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
TEAM = '__internal__/團隊系統'
誰 = '英文階梯'
人 = 'Claude子代理-英文階梯'
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究'):
    sys.path.insert(0, str(p))

def _參(名, 預=None):
    a = sys.argv[1:]
    return a[a.index(名) + 1] if 名 in a else 預

def 階們():
    import 抽題
    d = 抽題.載帳本()
    標 = {s: 抽題.來源標答(s) for s in ('mawps', 'asdiv')}
    題 = {s: dict(抽題._來源題(s)) for s in ('mawps', 'asdiv')}

    def 取(來源, 年級=None):
        bs = [b for b in d['塊'].values() if b['人'] == 人 and b['來源'] == 來源 and (b.get('年級') == 年級)]
        assert len(bs) == 1, (來源, 年級, len(bs))
        return [(t, 題[來源][t], 標[來源][t]) for t in bs[0]['題號']]
    sv = [b for b in d['塊'].values() if b['人'] == 人 and b['來源'] == 'svamp']
    assert len(sv) == 1
    svq, svg = (dict(抽題._來源題('svamp')), 抽題.來源標答('svamp'))
    import 取題
    dev = [(x['題號'], x['題目'], Fraction(str(x['標答']).replace(',', ''))) for x in 取題.開發題(標答=True)]
    gsm = random.Random(20261203).sample(sorted(dev), 200)
    return [('MAWPS', 取('mawps')), ('ASDiv 1-2年級', 取('asdiv', [1, 2])), ('ASDiv 3-4年級', 取('asdiv', [3, 4])), ('SVAMP', [(t, svq[t], svg[t]) for t in sv[0]['題號']]), ('GSM8K 開發', gsm)]

def 量一題(K, M, H, q, g):
    with H.積木主線.暫停():
        H.逐句多路強制 = True
        try:
            r = M.讀(q)
        except Exception as e:
            r = {'逐句': [], 'ask': None, '拒因': f'例外 {type(e).__name__}: {str(e)[:80]}'}
    句 = [{'原句': x['原句'], '判': '讀出' if str(x.get('判', '')).startswith('用') else '衝突' if x.get('判') == '衝突' else '沒讀出', '路': list((x.get('路') or {}).keys())} for x in r.get('逐句', []) if not x.get('問句前段')]
    try:
        a = K.主線(q)
    except Exception as e:
        a = {'status': 'refused', 'value': None, '路由': f'例外 {type(e).__name__}'}
    if a['status'] != 'ok':
        判 = '拒'
    else:
        try:
            判 = '對' if g is not None and Fraction(str(a['value'])) == g else '錯' if g is not None else '無標答'
        except Exception:
            判 = '錯'
    lines = a.get('lines') or r.get('lines')
    return {'句': 句, '問句讀出': r.get('ask') is not None, '拒因': r.get('拒因'), '判': 判, '答': a.get('value'), '路由': a.get('路由'), '讀出行': lines if isinstance(lines, list) else None}

def _原詞(s):
    return re.findall("[A-Za-z]+(?:'[a-z]+)?|\\d[\\d,.]*|[.,?!;:$%]", s)

def 句型們(全句):
    c = collections.Counter()
    for s in 全句:
        c.update({w.lower() for w in re.findall('[A-Za-z]+', s)})
    常 = {w for w, n in c.items() if n >= max(3, 0.01 * len(全句))}

    def f(s):
        out = []
        for i, w in enumerate(_原詞(s)):
            if re.match('\\d', w):
                t = '#'
            elif re.fullmatch("[A-Za-z]+(?:'[a-z]+)?", w):
                lw = w.lower()
                if w[0].isupper() and lw not in 常:
                    t = 'N'
                elif lw in 常:
                    t = lw
                else:
                    t = 'w'
            else:
                t = w
            if t in ('w', 'N') and out and (out[-1] == t):
                continue
            out.append(t)
        return ' '.join(out)
    return f

def 整理(名, 資, 句型):
    n = len(資)
    句總 = sum((len(x['句']) for x in 資))
    讀 = sum((1 for x in 資 for s in x['句'] if s['判'] == '讀出'))
    衝 = sum((1 for x in 資 for s in x['句'] if s['判'] == '衝突'))
    全 = sum((1 for x in 資 if x['句'] and all((s['判'] == '讀出' for s in x['句']))))
    全問 = sum((1 for x in 資 if x['句'] and all((s['判'] == '讀出' for s in x['句'])) and x['問句讀出']))
    問 = sum((1 for x in 資 if x['問句讀出']))
    判 = collections.Counter((x['判'] for x in 資))
    字 = [len(x['題'].split()) for x in 資]
    未 = collections.defaultdict(list)
    for x in 資:
        for s in x['句']:
            if s['判'] != '讀出':
                未[句型(s['原句'])].append(s['原句'])
    top = sorted(未.items(), key=lambda kv: -len(kv[1]))[:10]
    return {'階': 名, '題數': n, '平均字數': round(sum(字) / n, 1), '每題平均句數（不含問句）': round(句總 / n, 2), '逐句讀出': 讀, '逐句總數': 句總, '逐句讀出率%': round(100 * 讀 / 句總, 1), '衝突句': 衝, '整題每句讀出': 全, '整題全讀率%': round(100 * 全 / n, 1), '整題全讀且問句讀出%': round(100 * 全問 / n, 1), '問句讀出%': round(100 * 問 / n, 1), '對': 判['對'], '錯': 判['錯'], '拒': 判['拒'], '無標答': 判['無標答'], '讀不出前10句型': [{'句型': k, '句數': len(v), '例句': v[0]} for k, v in top], '未讀句型總類數': len(未)}

def main():
    sys.path.insert(0, TEAM)
    from 排程守門 import 守門
    守門(誰, '英文難度階梯 讀題率＋主鏈對錯（5 階×200 題）', mb=900, 分=40)
    import 逐句多路 as M
    import 混合入口 as H
    import 考v2_程式讀題 as K
    階 = 階們()
    試 = int(_參('--數')) if _參('--數') else None
    t0 = time.time()
    資階 = {}
    for 名, rows in 階:
        if 試:
            rows = rows[:試]
        資 = []
        for i, (k, q, g) in enumerate(rows):
            x = 量一題(K, M, H, q, g)
            x.update({'題號': k, '題': q, '標答': str(g) if g is not None else None})
            資.append(x)
            if (i + 1) % 50 == 0:
                print(f'  {名} {i + 1}/{len(rows)} {round(time.time() - t0)}s', flush=True)
        資階[名] = 資
        print(名, collections.Counter((x['判'] for x in 資)), round(time.time() - t0), 's', flush=True)
    句型 = 句型們([s['原句'] for 資 in 資階.values() for x in 資 for s in x['句']])
    out = {'說明': __doc__.strip().split('\n')[0], '時間': time.strftime('%Y-%m-%d %H:%M:%S'), '表': [整理(n, 資, 句型) for n, 資 in 資階.items()], '錯題': {n: [{k: x[k] for k in ('題號', '題', '標答', '答', '路由', '讀出行')} for x in 資 if x['判'] == '錯'] for n, 資 in 資階.items()}, '逐題': 資階}
    p = HERE / ('result_階梯.json' if not 試 else f'result_階梯_試{試}.json')
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    for t in out['表']:
        print({k: v for k, v in t.items() if k != '讀不出前10句型'})
    print('寫入', p, round(time.time() - t0), '秒')
if __name__ == '__main__':
    main()
