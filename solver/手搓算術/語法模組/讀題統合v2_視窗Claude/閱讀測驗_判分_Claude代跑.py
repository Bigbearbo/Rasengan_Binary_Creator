# -*- coding: utf-8 -*-
import collections, contextlib, io, json, re, sys, zipfile
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
B = Path('__internal__/資訊句')
sys.path[:0] = [str(HERE), str(B), str(B / '校正卡')]
ZIP = Path('__internal__/視窗AI(APP)用\\20261128_給視窗GPT_世界引擎輸入包_資訊句_校正版.zip')
D = HERE / '代跑_Claude'
OUT = HERE / 'result_閱讀測驗_Claude代跑.json'

def rd(p):
    return [json.loads(l) for l in Path(p).read_text(encoding='utf-8-sig').splitlines() if l.strip()]

def probs():
    z = zipfile.ZipFile(ZIP)
    return [json.loads(l) for l in z.open('problems.jsonl')]

def cmd_收答():
    import 閱讀測驗_收答 as C
    rep, 衝突 = ([], [])
    for f in sorted(D.glob('回覆_*.jsonl')):
        if f.stem.endswith('_原始') or f.stem == '回覆_全':
            continue
        for r in rd(f):
            rep.append(dict(r, _來源=f.stem))
    by = {}
    for r in rep:
        o = by.get(r['key'])
        if o is not None and o.get('answer') != r.get('answer'):
            衝突.append((r['key'], o['_來源'], r['_來源']))
        by[r['key']] = r
    if 衝突:
        print(f'跨來源同 key 不同答 {len(衝突)} 筆（後讀者蓋前）：', 衝突[:5])
    by = {k: {kk: vv for kk, vv in v.items() if kk != '_來源'} for k, v in by.items()}
    (D / '回覆_全.jsonl').write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in by.values())), encoding='utf-8')
    P = probs()
    包 = rd(HERE / '題包_3120.jsonl')
    out, st = C.收答(P, 包, list(by.values()))
    (D / '提醒.jsonl').write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in out)), encoding='utf-8')
    Pd = {d['id']: d for d in P}
    家 = {}
    pts = collections.Counter()
    for r in 包:
        if r['問法'] != 0:
            continue
        k0, k1 = (r['key'], r['key'][:-1] + '1')
        if k0 not in by or k1 not in by:
            continue
        q = Pd[r['id']]['question']
        a0, a1 = (C.判一答(by[k0]['answer'], q), C.判一答(by[k1]['answer'], q))
        f = by[k0]['家']
        家.setdefault(r['id'], f)
        pts[f, r['類'].split('：')[0], a0[0] + '/' + a1[0], C.互核(a0, a1)] += 1
    ok_ids = {r['id'] for r in out}
    題家 = collections.Counter(((家[i], i in ok_ids) for i in 家))
    res = {'收答統計': st, '回覆列': len(by), '依家_題數(全一致?)': {f'{a}|{b}': n for (a, b), n in sorted(題家.items())}, '逐點(家,類,兩答種類,互核)': {'|'.join(k): n for k, n in pts.most_common()}}
    (D / '收答統計.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(res, ensure_ascii=False, indent=1)[:3000])
_PRED = re.compile('^\\s*(?:[-*]\\s*)?`?([a-z_]+\\(.*#\\d+)\\s*`?\\s*$')

def 解析回覆(text):
    import 校正卡 as K
    text = re.sub('<think>.*?</think>', '', text or '', flags=re.S)
    out = []
    for x in text.splitlines():
        m = _PRED.match(x)
        if m:
            b = m.group(1)
            out.append((K.句號(b, 0), K.正規(b) + '.'))
    return out

def cmd_判分():
    import 校正卡 as K
    import v7守門 as V7G
    P = {d['id']: d for d in probs()}
    rem = {r['id']: r for r in rd(D / '提醒.jsonl')}
    rr = {r['key']: r for r in rd(D / '重讀回覆.jsonl')} if (D / '重讀回覆.jsonl').exists() else {}
    res = {}
    for pid, r in rem.items():
        d = P[pid]
        if pid not in rr:
            res[pid] = {'狀態': '沒重讀'}
            continue
        lines = 解析回覆(rr[pid]['answer'])
        if not lines:
            res[pid] = {'狀態': '拒', '原因': '重讀回覆解析不出行'}
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            e, rows, fix = K.評(d['sentences'], lines)
        g = V7G.守門(d['sentences'], [b for _, b in lines]) if e['status'] == 'ok' else []
        if e['status'] == 'ok' and (not g):
            res[pid] = {'狀態': '答', 'value': str(e['value']), '修補': bool(fix)}
        else:
            res[pid] = {'狀態': '拒', '原因': e.get('拒答原因') if e['status'] != 'ok' else 'v7守門：' + '；'.join(g)}
        res[pid]['重讀行'] = [f'#{n}: {b}' for n, b in lines]
    gold = json.load(zipfile.ZipFile(ZIP).open('gold.json'))
    for pid, x in res.items():
        if x['狀態'] == '答':
            try:
                x['判'] = '對' if Fraction(x['value']) == Fraction(str(gold[pid]).replace(',', '')) else '錯'
            except Exception:
                x['判'] = '錯'
            x['標答'] = gold[pid]
    c = collections.Counter((x['狀態'] + ('_' + x['判'] if '判' in x else '') for x in res.values()))
    why = collections.Counter((str(x.get('原因', '')).split('：')[0] for x in res.values() if x['狀態'] == '拒'))
    st = json.loads((D / '收答統計.json').read_text(encoding='utf-8'))
    out = {'說明': __doc__, '輸入包': str(ZIP), '題包': '題包_3120.jsonl（580 題、835 疑點、1,670 列）', '範圍守門': '580 題 0 擋', '隱私篩': '1,670 列全可送、0 遮', **st, '重讀': {'提醒題': len(rem), '已重讀': len(rr), '結果': dict(c), '拒因': dict(why.most_common())}, '救': sorted((p for p, x in res.items() if x.get('判') == '對')), '新錯': sorted((p for p, x in res.items() if x.get('判') == '錯')), '逐題': res}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: out[k] for k in ('收答統計', '重讀', '救', '新錯')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    {'收答': cmd_收答, '判分': cmd_判分}[sys.argv[1]]()
