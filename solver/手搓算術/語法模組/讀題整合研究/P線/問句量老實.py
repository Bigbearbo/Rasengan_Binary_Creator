# -*- coding: utf-8 -*-
import collections, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
G = HERE.parents[1]
sys.path.insert(0, str(G))
sys.path.insert(0, str(G / '讀題整合研究' / '問句量尺'))
import 判分 as J
from 取題 import 是保留
_ASK = re.compile('\\s*ask\\((have|rate)\\((.*?), (.*?), \\?, ?(.*?)\\)\\)\\.\\s*"([^"]+)"')

def 載標準(折=None):
    out = []
    卡檔 = next((x.split('=', 1)[1] for x in sys.argv if x.startswith('--卡檔=')), '老實卡_v2.jsonl')
    for l in open(G / '正版卡' / '老實卡' / 卡檔, encoding='utf-8'):
        r = json.loads(l)
        if 是保留(r['題號']):
            continue
        a = [x for x in r.get('卡') or [] if x.lstrip().startswith('ask(')]
        if len(a) != 1:
            continue
        m = _ASK.match(a[0])
        if not m:
            continue
        k = int(r['題號'].split('-')[1])
        if 折 is not None and k % 2 != 折:
            continue
        out.append({'題號': r['題號'], '種': m.group(1), '主': m.group(2).strip(), '物': m.group(3).strip(), '時': m.group(4).strip(), '問句': m.group(5)})
    return out

def 量(讀, D, 名='', 例=40):
    c = collections.Counter()
    格讀, 格錯 = (collections.Counter(), collections.Counter())
    錯法 = collections.Counter()
    細 = []
    for x in D:
        try:
            r = 讀(x['問句'])
        except Exception:
            r = None
        j = J.判(x, r)
        c[j['結果']] += 1
        if j['格']:
            for k, v in j['格'].items():
                格讀[k] += 1
                格錯[k] += not v
            if j['結果'] == '錯':
                錯法['＋'.join((k for k, v in j['格'].items() if not v))] += 1
        細.append({'題號': x['題號'], '問句': x['問句'], '讀': r, '標準': [x['主'], x['物'], x['時']], '結果': j['結果']})
    n = len(D)
    return {'名': 名, '題數': n, '對': c['對'], '錯': c['錯'], '讀不出': c['讀不出'], '對%': round(100 * c['對'] / max(1, n), 1), '錯%': round(100 * c['錯'] / max(1, n), 1), '有讀出的題各格錯': {k: f'{格錯[k]}/{格讀[k]}' for k in 格讀}, '錯法': dict(錯法.most_common()), '細': 細}
if __name__ == '__main__':
    a = sys.argv
    法 = a[a.index('--讀法') + 1] if '--讀法' in a else 'a'
    if '--標準=300' in a:
        D = json.loads((HERE.parent / '問句量尺' / '標準_300.json').read_text(encoding='utf-8'))
    else:
        D = 載標準()
    D = [x for x in D if not (x['主'] == '名值' or any((ch in x['物'] for ch in '·,()')))]
    折 = next((int(x.split('=')[1]) for x in a if x.startswith('--折=')), None)
    if 折 is not None:
        D = [x for x in D if int(x['題號'].split('-')[1]) % 2 == 折]
    print('題數', len(D))
    import 讀法_主線 as A
    sys.path.insert(0, str(G))
    import 問句規則 as QR
    快 = {}

    def 主線(q):
        if q not in 快:
            快[q] = A.讀(q)
        return 快[q]
    讀法們 = {'a': 主線, 'R': QR.讀, 'a再R': lambda q: 主線(q) or QR.讀(q), 'R再a': lambda q: QR.讀(q) or 主線(q), 'a補': lambda q: QR.補(主線(q), q), 'R處': lambda q: QR.讀(q, True), 'R處再a': lambda q: QR.讀(q, True) or 主線(q), 'a補處': lambda q: QR.補(主線(q), q, True), 'a補僅改': lambda q: QR.補(主線(q), q) if 主線(q) else None}
    全 = {}
    for 名, f in 讀法們.items():
        if 法 != '全' and 名 != 法:
            continue
        r = 量(f, D, 名)
        全[名] = r
        print(名, {k: v for k, v in r.items() if k != '細'}, flush=True)
    out = next((x.split('=', 1)[1] for x in a if x.startswith('--輸出=')), 'result_問句量老實.json')
    (HERE / out).write_text(json.dumps(全, ensure_ascii=False, indent=1), encoding='utf-8')
