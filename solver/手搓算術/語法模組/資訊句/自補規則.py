# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
from collections import Counter
import datetime as dt
from fractions import Fraction
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 缺口推薦v2 as G
WHO = 'Claude子代理（#340 自補規則 v0）'
DATE = '20261126'
REG = HERE.parent / '知識庫' / '規則登記.json'
MECH = ('R340-01', 'R340-02')
CAP = []

class _Proxy:

    def __init__(self, real):
        self.__dict__['_real'] = real

    def __getattr__(self, k):
        return getattr(self._real, k)

    def solve(self, objs):
        r = self._real.solve(objs)
        CAP.append(r)
        return r

def judge(v, g):
    try:
        return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def run_all(items, force):
    G.B.rule_force(force)
    res = {}
    for src, pid, sents, reads in items:
        CAP.clear()
        final, bad, out = G.run_problem(src, pid, sents, reads)
        caps = list(CAP)
        rec = {'final': final['status'], '值': final.get('value'), '句': sents, '規則': sorted({x for c in caps for x in c.get('用了規則') or []}), '猜測': [c['猜測'] for c in caps if c.get('猜測')], '無關': [c['與之無關'] for c in caps if c.get('與之無關')], '資訊句': (out[0]['資訊句'] if out else [])[:14]}
        if bad is not None:
            if src != 'v5':
                bad['原ask'] = G.ORIG_ASK.get(pid, [])
            sig = list(G.signatures(bad, sents).keys())
            rec['簽名'], rec['缺'] = (sig, len(sig))
        elif final['status'] != 'ok':
            rec['簽名'], rec['缺'] = (['讀題:' + str(final.get('原因'))], 1)
        else:
            rec['簽名'], rec['缺'] = ([], 0)
        res[f'{src}|{pid}'] = rec
    G.B.rule_force(force)
    return res

def jd(rec, gold, key):
    return judge(rec['值'], gold.get(key.split('|')[1])) if rec['final'] == 'ok' else '拒'
LAB = {('拒', '對'): '救題', ('拒', '錯'): '新錯', ('對', '錯'): '改壞', ('對', '拒'): '改壞', ('錯', '對'): '修正'}

def compare(before, after, gold, base_miss=None):
    T, ch, by_miss = (Counter(), [], Counter())
    for k, a in before.items():
        b = after.get(k)
        if b is None:
            continue
        ja, jb = (jd(a, gold, k), jd(b, gold, k))
        if ja == jb and a['值'] == b['值']:
            continue
        lab = LAB.get((ja, jb), f'{ja}→{jb}')
        T[lab] += 1
        if lab in ('救題', '新錯') and base_miss is not None:
            by_miss[f"{lab}｜原缺{base_miss.get(k, '?')}"] += 1
        ch.append({'鍵': k, '類': lab, '前值': a['值'], '後值': b['值'], '標答': gold.get(k.split('|')[1]), '原文': ' '.join(b['句'])[:300], '資訊句': b['資訊句'][:8], '猜測': (b['猜測'] or [None])[0], '無關': (b['無關'] or [None])[0]})
    st = {'有變': len(ch), '救題': T['救題'], '新錯': T['新錯'], '改壞': T['改壞'], '修正': T['修正'], '其他': {k: v for k, v in T.items() if k not in ('救題', '新錯', '改壞', '修正')}, '依原缺塊數': dict(by_miss)}
    st['淨效益'] = st['救題'] + st['修正'] - st['新錯'] - st['改壞']
    return (st, ch)

def examples(ch, n=3):
    pick = [c for c in ch if c['類'] == '救題'][:2] + [c for c in ch if c['類'] in ('新錯', '改壞')][:1]
    pick = (pick + [c for c in ch if c not in pick])[:n]
    return [{'題': c['鍵'], '原文': c['原文'][:220], '資訊句': c['資訊句'][:6], '答': c['後值'], '標答': c['標答'], '判': {'救題': '對', '修正': '對', '新錯': '錯', '改壞': '錯'}.get(c['類'], c['類']), '猜測': (c['猜測'] or {}).get('候選') and [x['候選'] + f"→{x['值'] or '篩掉：' + str(x['篩掉'])}" for x in c['猜測']['候選'][:4]], '無關': c['無關']} for c in pick]

def miss_hist(res):
    return dict(sorted(Counter((r['缺'] for r in res.values() if r['final'] != 'ok')).items()))

def harvest(res, known):
    C = {}
    for k, r in res.items():
        for g in r['猜測']:
            if g.get('結果') not in ('唯一', '多個同答') or len(g.get('線索') or []) != 1 or len(g.get('選') or []) != 1:
                continue
            w, ids = g['線索'][0]
            _, eid, val, tag = g['選'][0]
            key = (w, tuple(ids))
            C.setdefault(key, Counter())[eid, val if tag else None] += 1
    out = []
    for (w, ids), cnt in C.items():
        (eid, val), n = cnt.most_common(1)[0]
        rid = f"K-{w}-{'+'.join(map(str, ids)) or '無線索'}-選{eid}" + (f'值{val}'.replace('/', '÷') if val else '')
        if rid in known:
            continue
        out.append((rid, w, list(ids), eid, val, n, dict(((f"{a}{('值' + b if b else '')}", c) for (a, b), c in cnt.items()))))
    return out

def load_reg():
    return json.loads(REG.read_text(encoding='utf-8'))

def save_reg(doc, touched=None, path=None):
    path = Path(path) if path else REG
    try:
        disk = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        disk = {'_meta': {}, '規則': []}
    mine = {r['id']: r for r in doc.get('規則', [])}
    ids = set(mine) if touched is None else set(touched) & set(mine)
    out, seen = ([], set())
    for r in disk.get('規則', []):
        rid = r.get('id')
        out.append(mine[rid] if rid in ids else r)
        seen.add(rid)
    out += [mine[rid] for rid in mine if rid in ids and rid not in seen]
    merged = {**disk, '_meta': {**disk.get('_meta', {}), **doc.get('_meta', {})}, '規則': out}
    path.write_text(json.dumps(merged, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['一輪'])
    ap.add_argument('--腦', default='工作區')
    ap.add_argument('--輪', type=int, default=3)
    a = ap.parse_args()
    G.load_brain(a.腦)
    real = G.B
    G.B = _Proxy(real)
    bid = G.brain_id(a.腦)
    now = dt.datetime.now().strftime('%m-%d %H:%M')
    items = list(G.sources(('v5', 'ds')))
    print(f'題 {len(items)}（程式腦 {bid}）', flush=True)
    doc = load_reg()
    R = {r['id']: r for r in doc['規則']}
    base_ids = set(R)
    state = {rid: False for rid in R}
    base = run_all(items, state)
    gold = G.R.load_gold('未解')
    base_miss = {k: r['缺'] for k, r in base.items() if r['final'] != 'ok'}
    summ = {'作者': WHO, '時間': now, '程式腦': bid, '題數': len(items), '資料': 'GSM8K train W70 未解開發題已存讀題（v5 A/B 快取＋視窗 DeepSeek 15 包）；不含 107 保留指紋／固定 300／盲測／test；不叫 API', '基準': {'答': sum((r['final'] == 'ok' for r in base.values())), '對': sum((jd(r, gold, k) == '對' for k, r in base.items())), '錯': sum((jd(r, gold, k) == '錯' for k, r in base.items())), '拒答缺幾塊': miss_hist(base)}, '機制': {}, '輪': []}
    print('基準', summ['基準'], flush=True)
    wrongbank = []
    prev = base
    for m in MECH:
        after = run_all(items, {**state, m: True})
        st, ch = compare(prev, after, gold, base_miss)
        keep = st['淨效益'] > 0
        print(f'機制 {m}：{st}', flush=True)
        r = R[m]
        r['統計'] = {**st, '受影響': len(items), '量測': f'{now}｜程式腦 {bid}｜單條前後對照（其他規則照當時狀態）'}
        r['審查卡']['例'] = examples(ch)
        r['開關'] = '開' if keep else '關'
        summ['機制'][m] = {**st, '開': keep}
        wrongbank += [dict(c, 規則=m, 保留=keep) for c in ch if c['類'] in ('新錯', '改壞')]
        if keep:
            state[m] = True
            prev = after
    for rnd in range(1, a.輪 + 1):
        start = prev
        cands = harvest(prev, set(R))
        info = {'輪': rnd, '候選': len(cands), '登記': [], '丟棄': []}
        print(f'第 {rnd} 輪：候選選義規則 {len(cands)} 條', flush=True)
        for rid, w, ids, eid, val, n, cnt in cands:
            rule = {'id': rid, '類型': '知識', '內容': {'種類': '選義', '詞': w, '線索中': ids, '選': eid, **({'值': val} if val else {})}, '來源': '自動補', '版本': 1, '開關': '開', '依賴': ['R340-02'], '狀態': '依賴未審', '統計': {}, '審查卡': {}, '建立': f'{WHO} {now}（第 {rnd} 輪；猜中 {n} 題：{cnt}）'}
            real._rules()[rid] = rule
            after = run_all(items, {**state, rid: True})
            st, ch = compare(prev, after, gold, base_miss)
            print(f'  {rid}：{st}', flush=True)
            ex = examples(ch)
            rule['統計'] = {**st, '受影響': len(items), '量測': f'{now}｜程式腦 {bid}｜單條前後對照'}
            rule['審查卡'] = {'觸發線索': f"{w} 在題裡，知識庫線索{('中了 ' + str(ids) if ids else '都沒中')}（多義或缺語境）", '反線索': '題目自己寫了換算（題內單位優先）；其他義的線索唯一命中', '例': ex}
            wrongbank += [dict(c, 規則=rid, 保留=st['淨效益'] > 0) for c in ch if c['類'] in ('新錯', '改壞')]
            if st['淨效益'] > 0:
                state[rid] = True
                R[rid] = rule
                doc['規則'].append(rule)
                prev = after
                info['登記'].append({'id': rid, **st})
            else:
                real._rules().pop(rid, None)
                info['丟棄'].append({'id': rid, **st})
        d21 = sum((1 for k, r in prev.items() if r['final'] != 'ok' and r['缺'] == 1 and (start.get(k, {}).get('缺') == 2)))
        d21b = sum((1 for k, r in prev.items() if r['final'] != 'ok' and r['缺'] == 1 and (base_miss.get(k) == 2)))
        info.update({'缺2降成缺1（這輪）': d21, '缺2降成缺1（對基準）': d21b, '拒答缺幾塊': miss_hist(prev)})
        summ['輪'].append(info)
        print(f"  第 {rnd} 輪：登記 {len(info['登記'])}、丟棄 {len(info['丟棄'])}；缺 2→缺 1 這輪 {d21}、對基準 {d21b}", flush=True)
        if not info['登記']:
            info['停'] = '不動點：這輪補不出新規則'
            break
    summ['最終'] = {'答': sum((r['final'] == 'ok' for r in prev.values())), '對': sum((jd(r, gold, k) == '對' for k, r in prev.items())), '錯': sum((jd(r, gold, k) == '錯' for k, r in prev.items())), '拒答缺幾塊': miss_hist(prev), '缺2降成缺1（對基準）': sum((1 for k, r in prev.items() if r['final'] != 'ok' and r['缺'] == 1 and (base_miss.get(k) == 2))), '開的規則': [k for k, v in state.items() if v]}
    st, ch = compare(base, prev, gold, base_miss)
    summ['最終對基準'] = st
    summ['最終變化題'] = ch[:60]
    doc['_meta']['最後一輪'] = f'{now}｜{WHO}｜程式腦 {bid}｜自補規則.py 一輪'
    save_reg(doc, touched=set(MECH) | {r['id'] for r in doc['規則'] if r['id'] not in base_ids})
    (HERE / f'自補規則_一輪_{DATE}.json').write_text(json.dumps(summ, ensure_ascii=False, indent=1), encoding='utf-8')
    (HERE / f'自補規則_錯題庫_{DATE}.json').write_text(json.dumps({'作者': WHO, '說明': '#340 單條前後對照時新錯／改壞的題（保留＝該條規則有沒有登記）；錯題很有價值，不急著解（）', '題': wrongbank}, ensure_ascii=False, indent=1), encoding='utf-8')
    print('最終', summ['最終'], '\n對基準', st, flush=True)
if __name__ == '__main__':
    main()
