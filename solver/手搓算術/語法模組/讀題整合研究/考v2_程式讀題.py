# -*- coding: utf-8 -*-
import collections, json, re, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題'):
    sys.path.insert(0, str(p))
import 逐句多路 as M
import 混合入口 as H
import 混合入口_守門 as G
import 填表讀題 as T
import 填表_G1影子 as F

def judge(st, v, g):
    if st != 'ok':
        return '拒'
    try:
        return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'
放行 = None

def 主線(q, 放行檔=None):
    with H.積木主線.暫停():
        rf = G.規則先答(q)
        if rf and rf['通過']:
            return {'status': 'ok', 'value': rf['value'], '路由': '規則先答', '證書': rf.get('證書')}
        H.逐句多路強制 = True
        ml = H._逐句多路(q)
        if ml is not None:
            c = G.現金基準守門(q)
            if c:
                return {'status': 'refused', 'value': None, '路由': '逐句多路＋現金守門擋下', '守門': c['守門']}
            return {'status': 'ok', 'value': ml['value'], '路由': '逐句多路', 'lines': ml.get('lines')}
        rf2 = H._規則先答_正規化(q)
        if rf2:
            return {'status': 'ok', 'value': rf2['value'], '路由': '規則先答（說法正規化）', '證書': rf2.get('證書')}
        r = M.讀(q)
    out = {'status': 'refused', 'value': None, '路由': '拒（混合段不跑）', '規則先答證書': rf.get('證書') if rf else None, '逐句多路拒因': r.get('拒因'), 'lines': r.get('lines')}
    res = _積木補答(q, r, 放行檔 or 放行) or out
    if res.get('status') != 'ok':
        res = _英文讀解補答(q) or res
    return res

def _英文讀解補答(q):
    try:
        import 英文讀解 as ER
        if not ER.開():
            return None
        r = ER.解(q)
    except Exception:
        return None
    if r.get('status') != 'ok':
        return None
    v = r['value']
    return {'status': 'ok', 'value': str(v.numerator) if v.denominator == 1 else str(float(v)), '路由': '英文讀解' + ('（推測）' if r.get('推測') else ''), '過程': r['過程'], '推測': r.get('推測')}

def _積木補答(q, r, lv):
    K = H.積木主線
    if not K.合併器(H.程式腦):
        return None
    lv = lv or H.R.放行預設
    if lv not in K.檔位():
        return None
    lines = r.get('lines') or []
    if not any((re.match('\\s*(?:\\d+\\.\\s*)?ask\\(', x) for x in lines)):
        return None
    try:
        s = H.程式腦.solve(H.解析.parse(lines))
    except Exception:
        return None
    名 = K.採用名(s)
    if not 名:
        return None
    try:
        v = Fraction(str(s['value']))
    except Exception:
        return None
    if v.denominator != 1 or G.現金基準守門(q):
        return None
    return {'status': 'ok', 'value': str(v.numerator), '路由': f'逐句多路＋積木補答（{名}，放行 {lv}）', 'lines': lines, '積木採用': 名, '積木證書': K.證書(s)}

def main():
    t0 = time.time()
    exam = json.loads((HERE / '考卷v2.json').read_text(encoding='utf-8'))
    used = sorted({x['原'] for x in exam['題']}, key=lambda s: int(s.split('-')[1]))
    moth = {m['id']: m for m in exam['母題']}
    rows = [(p, '原', moth[p]['原題'], moth[p]['標答'], p) for p in used] + [(x['id'], '改', x['改寫'], x['標答'], x['原']) for x in exam['題']]
    texts = {rid: q for rid, _, q, _, _ in rows}
    cands = F.算候選(texts, cache_path=HERE / '考卷v2_G1候選.json')
    print('G1 候選算完', round(time.time() - t0), flush=True)
    per = {}
    for rid, typ, q, g, mo in rows:
        a = 主線(q)
        tab = T.出表(q)
        b = F.套用(tab, {'status': 'refused', 'value': None, '拒答原因': '無表（只看 G1）'}, cands[rid])
        per[rid] = {'型': typ, '母': mo, '標答': g, '主線': {**a, '判': judge(a['status'], a['value'], g)}, 'G1': {'status': b['status'], 'value': b.get('value'), '判': judge(b['status'], b.get('value'), g), '狀態': b['G1影子'].get('狀態'), '候選': b['G1影子'].get('候選')}}
    print('讀完', round(time.time() - t0), flush=True)
    out = {'作者': 'Claude子代理-改寫考卷v2', '日期': time.strftime('%Y-%m-%d'), '說明': __doc__.strip().split('\n')[1:4], '母題數（考卷裡有改寫的）': len(used), '改寫數': len(exam['題'])}
    for ent in ('主線', 'G1'):
        c = {'原': collections.Counter(), '改': collections.Counter()}
        for r in per.values():
            c[r['型']][r[ent]['判']] += 1
        keep = [r for r in per.values() if r['型'] == '改' and per[r['母']][ent]['判'] == '對']
        still = sum((r[ent]['判'] == '對' for r in keep))
        trans = collections.Counter((f"{per[r['母']][ent]['判']}→{r[ent]['判']}" for r in per.values() if r['型'] == '改'))
        out[ent] = {'原題': dict(c['原']), '改寫': dict(c['改']), '原題對→改寫仍對': f'{still}/{len(keep)}' + (f'（{still / len(keep):.0%}）' if keep else ''), '原→改 交叉': dict(trans), '錯題': [{'題': k, '值': r[ent]['value'], '標答': r['標答'], **({'路由': r[ent].get('路由')} if ent == '主線' else {'狀態': r[ent]['狀態']})} for k, r in per.items() if r[ent]['判'] == '錯'], '路由／狀態': dict(collections.Counter(((r[ent].get('路由') if ent == '主線' else r[ent]['狀態']) or '?' for r in per.values())))}
    out['逐題'] = per
    (HERE / 'result_考v2_程式讀題.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: out[k] for k in ('主線', 'G1')}, ensure_ascii=False, default=str)[:3000])
if __name__ == '__main__':
    main()
