# -*- coding: utf-8 -*-
import datetime as dt
import json
import os
import subprocess
import sys
import 題文正規
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
帳 = os.path.join(HERE, '分層', '句子吃得下_帳.jsonl')
題欄 = ('題', '文', '題文', 'question', '英')

def 量檔(p, 列=False):
    import 吸附 as J
    句數 = 吃 = 全 = 題數 = 0
    for l in open(p, encoding='utf-8-sig'):
        if not l.strip():
            continue
        d = json.loads(l)
        q = next((d[k] for k in 題欄 if d.get(k)), None)
        if not q:
            continue
        題數 += 1
        n = len(題文正規.切句(q.strip(), '舊'))
        try:
            r = J.讀(q)
            來源 = {g.get('來源') for g in r['關係']}
        except Exception:
            來源 = set()
        k = min(len(來源), n)
        句數 += n
        吃 += k
        全 += k == n
        if 列 and k < n:
            讀到 = sorted((int(x[1:]) for x in 來源 if isinstance(x, str) and x[1:].isdigit()))
            for i, s in enumerate(題文正規.切句(q.strip(), '舊')):
                if i not in 讀到:
                    print('   沒吃下：', s)
    return {'題': 題數, '句': 句數, '吃下句': 吃, '整題全吃下': 全}

def _詞(x):
    w = str(x or '').split('（')[0].strip().lower().split()
    w = w[-1] if w else ''
    w = w[:-1] if w.endswith('s') and len(w) > 3 else w
    return w[:-1] + 'ie' if w.endswith('ky') else w

def _數(x):
    from fractions import Fraction
    try:
        return Fraction(str(x).strip())
    except Exception:
        return None

def _成員(主, 集合):
    s = 集合.get(主) if isinstance(主, str) else None
    if s:
        return frozenset((_詞(m) for m in s['成員'])) or frozenset([_詞(s.get('頭'))])
    return frozenset([_詞(主)])

def _預測事實(g, 集合):
    c, s = (g['概念'], g['槽'])
    if g.get('問'):
        return None
    if c in ('擁有', '裝'):
        if g.get('合計'):
            return ('合計', (_成員(s['主'], 集合), _詞(s['物']), _數(s['量'])))
        if g.get('每'):
            return ('各', (_成員(s['主'], 集合), _詞(s['物']), _數(s['量'])))
        return ('持有', (_詞(s['主']), _詞(s['物']), _數(s['量'])))
    if c == '移轉':
        return ('移轉', (_詞(s['給者']), _詞(s['收者']), _詞(s['物']), _數(s['量'])))
    if c == '得':
        return ('移轉', ('', _詞(s['主']), _詞(s['物']), _數(s['量'])))
    if c == '失':
        return ('移轉', (_詞(s['主']), '', _詞(s['物']), _數(s['量'])))
    if c in ('放入', '取出') and isinstance(s['主'], str) and (s['主'] in 集合):
        s = dict(s, 主=集合[s['主']].get('頭') or s['主'])
    if c == '放入':
        return ('放入', (_詞(s['主']), _詞(s['終點']), _詞(s['物']), _數(s['量'])))
    if c == '取出':
        return ('取出', (_詞(s['主']), _詞(s['起點']), _詞(s['物']), _數(s['量'])))
    if c == '比':
        return ('比較', (_詞(s['主']), _詞(s['基']), _詞(s['物']), _數(s['差'])))
    if c == '買':
        return ('買', (_詞(s['主']), _詞(s['物']), _數(s['量']), _數(s['單價'])))
    return None

def _標準事實(f):
    型, _, 內 = f.partition('(')
    a = [x.strip() for x in 內.rstrip(')').split(',')]
    if 型 in ('合計', '各'):
        成 = frozenset((_詞(m) for m in a[0].split('+'))) if '+' in a[0] else frozenset([_詞(a[0])])
        return (型, (成, _詞(a[1]), _數(a[2])))
    if 型 == '持有':
        return (型, (_詞(a[0]), _詞(a[1]), _數(a[2])))
    if 型 == '移轉':
        return (型, (_詞(a[0]), _詞(a[1]), _詞(a[2]), _數(a[3])))
    if 型 in ('放入', '取出', '比較'):
        return (型, (_詞(a[0]), _詞(a[1]), _詞(a[2]), _數(a[3])))
    if 型 == '買':
        return (型, (_詞(a[0]), _詞(a[1]), _數(a[2]), _數(a[3])))
    return None

def 量事實(題檔, 事實檔):
    import collections
    import 吸附 as J
    題們 = [json.loads(l) for l in open(題檔, encoding='utf-8-sig') if l.strip()]
    標 = {}
    for l in open(事實檔, encoding='utf-8-sig'):
        if l.strip():
            d = json.loads(l)
            標[d['對應']] = d['句']
    總 = 對 = 句總 = 句對 = 0
    錯型 = collections.Counter()
    for i, d in enumerate(題們, 1):
        金 = 標.get(d.get('對應', i)) or 標.get(i)
        if not 金:
            continue
        try:
            r = J.讀(next((d[k] for k in 題欄 if d.get(k))))
            預 = collections.defaultdict(list)
            for g in r['關係']:
                f = _預測事實(g, r['集合'])
                if f and isinstance(g.get('來源'), str) and g['來源'][1:].isdigit():
                    預[int(g['來源'][1:])].append(f)
        except Exception:
            預 = {}
        for k, 句 in enumerate(金):
            標們 = [x for x in (_標準事實(f) for f in 句) if x]
            if not 標們:
                continue
            句總 += 1
            全對 = True
            for x in 標們:
                總 += 1
                if x in 預.get(k, []):
                    對 += 1
                else:
                    全對 = False
                    同型 = [p for p in 預.get(k, []) if p[0] == x[0]]
                    錯型[f'{x[0]}：' + ('沒讀出' if not 預.get(k) else '讀成別型' if not 同型 else '槽填錯')] += 1
            句對 += 全對
    return {'事實': 總, '讀對事實': 對, '句': 句總, '整句讀對': 句對, '錯型': dict(錯型.most_common())}

def main(a):
    if '--事實' in a:
        i = a.index('--事實')
        r = 量事實(a[i + 1], a[i + 2])
        print(f"事實級：{r['讀對事實']}/{r['事實']} 條讀對；整句讀對 {r['整句讀對']}/{r['句']}")
        for k, v in r['錯型'].items():
            print(f'   {v:>3} {k}')
        sha = subprocess.run(['git', '-C', HERE, 'rev-parse', '--short=9', 'HEAD'], capture_output=True).stdout.decode().strip()
        with open(帳, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'時': dt.datetime.now().strftime('%m-%d %H:%M'), 'commit': sha, '名': a[a.index('--名') + 1] if '--名' in a else '', '事實級': {os.path.basename(a[i + 1]): r}}, ensure_ascii=False) + '\n')
        return
    名 = a[a.index('--名') + 1] if '--名' in a else ''
    列檔 = a[a.index('--列') + 1] if '--列' in a else None
    檔們 = [x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] not in ('--名', '--列'))]
    sha = subprocess.run(['git', '-C', HERE, 'rev-parse', '--short=9', 'HEAD'], capture_output=True).stdout.decode().strip()
    髒 = bool(subprocess.run(['git', '-C', HERE, 'status', '--porcelain', '--', '吸附.py', '概念詞.py', '集合表.py'], capture_output=True).stdout.strip())
    結 = {}
    for p in 檔們:
        結[os.path.basename(p)] = r = 量檔(p, 列=列檔 and os.path.basename(p) == 列檔)
        print(f"{os.path.basename(p)}：句 {r['句']} 吃下 {r['吃下句']}（{r['吃下句'] / max(r['句'], 1):.0%}）；整題全吃下 {r['整題全吃下']}/{r['題']}")
    with open(帳, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'時': dt.datetime.now().strftime('%m-%d %H:%M'), 'commit': sha, '吸附未提交': 髒, '名': 名, '結果': 結}, ensure_ascii=False) + '\n')
if __name__ == '__main__':
    main(sys.argv[1:])
