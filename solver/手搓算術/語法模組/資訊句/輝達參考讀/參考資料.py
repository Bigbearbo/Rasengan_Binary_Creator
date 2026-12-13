# -*- coding: utf-8 -*-
import argparse, json, pickle, random, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
INFO = HERE.parent
PKL = INFO / '缺一塊全掃_掃.pkl'
RT = INFO.parent.parent / '規則樹'
sys.path.insert(0, str(INFO))
import 範圍守門
GLOSS = [('數字無出處', 'number not found in that sentence'), ('沒有問題句', 'no ask(...) line'), ('有字面數沒用到', 'a number written in the text was never used'), ('非整數答案', 'answer is not a whole number'), ('數字與單位不符', 'number and unit do not match the text'), ('格式', 'format error (brackets/commas)'), ('角色無出處', 'a name/role is not in that sentence'), ('找不到量', 'asked quantity cannot be built from the facts'), ('資料不足', 'not enough information'), ('未讀', 'a sentence about the asked thing was not read'), ('欠定', 'under-determined'), ('矛盾', 'contradiction'), ('跟所求有關', 'an unread sentence matters for the answer'), ('沒有', 'missing')]

def gloss(why):
    why = (why or '').strip()
    if not why:
        return ''
    for k, e in GLOSS:
        if k in why:
            return f'{why[:120]} ({e})'
    return why[:120]

def read_block(x):
    if not x or str(x.get('拒答原因') or '').startswith('LLM 失敗') or (not x.get('rows')):
        return None
    rows = [(r.get('n'), r.get('行'), r.get('守門')) for r in x['rows'] if r.get('行') or r.get('守門')]
    return {'狀態': x['status'], '拒因': gloss(x.get('拒答原因')), '行': rows}

def rule_block(q):
    sys.path.insert(0, str(RT))
    import 資訊句輸出 as T
    try:
        out = T.read(q)
    except Exception as e:
        return {'錯': f'{type(e).__name__}: {e}'[:100]}
    ok, un = ([], [])
    for s in out.get('資訊句', []):
        if s.get('概念') == '未讀':
            p = s.get('參數') or []
            un.append((s.get('句號'), str(p[0])[:160] if p else '', str(p[1])[:80] if len(p) > 1 else ''))
    for ln in out.get('英文式', []):
        m = re.match('^(.*?\\.)\\s+"(.*)"\\s*#(\\d+)\\s*$', ln, re.S)
        if m and (not m.group(1).startswith('unread')):
            ok.append((m.group(3), m.group(1), m.group(2)[:160]))
    return {'讀懂': out.get('讀懂'), '子句': out.get('子句'), '拒答': out.get('拒答'), '行': ok, '未讀': un}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=300)
    ap.add_argument('--seed', type=int, default=20261127)
    a = ap.parse_args()
    PR = pickle.loads(PKL.read_bytes())
    ids = [p for p, P in PR.items() if P['基準']['寬']['status'] != 'ok' and 範圍守門.可用(p, P['q'])]
    ids.sort(key=lambda s: int(s.split('-')[-1]))
    random.Random(a.seed).shuffle(ids)
    ids = ids[:a.n]
    out = []
    for p in ids:
        P = PR[p]
        src = 'v7' if 'v7' in P['源'] and any((read_block(P['源']['v7'].get(k)) for k in 'AB')) else 'v5'
        reads = [read_block(P['源'][src].get(k)) for k in 'AB']
        out.append({'id': p, 'q': P['q'], '句': P['句'], '讀源': src, '讀': [r for r in reads if r], '規則樹': rule_block(P['q'])})
    (HERE / '參考資料.json').write_text(json.dumps({'種子': a.seed, '題': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    nr = sum((1 for o in out if o['讀']))
    nt = sum((1 for o in out if o['規則樹'].get('行')))
    print(f'選 {len(out)} 題；有別人讀法 {nr}；規則樹讀到部分 {nt}')
if __name__ == '__main__':
    main()
