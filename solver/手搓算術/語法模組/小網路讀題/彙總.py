# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 前端 as FE

def main():
    stage = int(sys.argv[sys.argv.index('--階') + 1]) if '--階' in sys.argv else 5
    d = json.loads((HERE / '資料.json').read_text(encoding='utf-8'))
    probs = {p['id']: p for p in d['題']}
    ev = [p for p in d['題'] if p['切'] == '驗收']
    st = json.loads((HERE / '階段成績.json').read_text(encoding='utf-8'))
    whole = json.loads((HERE / f'結果_整題_階{stage}.json').read_text(encoding='utf-8'))
    A = json.loads((HERE / '結果_規則A_驗收.json').read_text(encoding='utf-8'))
    a_c = {}
    a_judge = collections.Counter()
    for t in A['題']:
        for cl in t['子句']:
            isask = any((l.startswith('ask(') for l in cl['資訊句']))
            a_c[t['id'], cl['n'], cl['k']] = 'ask:' + cl['概念'] if isask else cl['概念']
        g = probs[t['id']]['gold']
        if t['status'] != 'ok':
            a_judge['拒'] += 1
        else:
            a_judge['對' if Fraction(str(t['value'])) == Fraction(str(g)) else '錯'] += 1
    n = ok = n2 = ok2 = 0
    for p in ev:
        for s in p['樣本']:
            c = a_c.get((p['id'], s['n'], s['k']), 'none')
            n += 1
            ok += c == s['概念']
            if s['概念'] not in ('none', 'unread'):
                n2 += 1
                ok2 += c == s['概念']
    last = st['階段'][stage - 1]['驗收']
    table = {'規則A（spaCy）': {'概念準確率': round(ok / n, 4), '概念準確率_有內容子句': round(ok2 / n2, 4), '槽位非無token': None, '槽位整句全對': None, **dict(a_judge)}, 'DeepSeek（快取，收割挑過）': {'概念準確率': 1.0, '概念準確率_有內容子句': 1.0, '對': len(ev), '錯': 0, '拒': 0, '註': '收割只收作答值＝標答的版本，所以必然全對；概念標籤本身就是它的讀法'}}
    for m, r in whole['方法'].items():
        table[m] = dict(r)
        table[m]['槽位非無token'] = round(last['槽位非無token'], 4) if not m.startswith('金概念金槽') else 1.0
        table[m]['槽位整句全對'] = round(last['槽位整句全對'], 4) if not m.startswith('金概念金槽') else 1.0
        table[m]['槽位逐token'] = round(last['槽位逐token'], 4) if not m.startswith('金概念金槽') else 1.0
    curve = [{'階': s['階'], '詞表詞數': s['詞表詞數'], '認得比例': s['驗收句非槽位詞認得比例'], '概念': round(s['驗收']['概念準確率'], 4), '概念_有內容': round(s['驗收']['概念準確率_有內容子句'], 4), '槽位非無': round(s['驗收']['槽位非無token'], 4), '槽位整句': round(s['驗收']['槽位整句全對'], 4), '參數': s['參數'], '輪': len(s['訓練紀錄'])} for s in st['階段']]
    out = {'表': table, '加詞曲線': curve, '對照_從頭訓': st.get('對照_全詞表從頭訓'), '特徵重要度': st.get('特徵重要度_最後一階'), '混合門檻': whole.get('混合門檻'), '門檻曲線': whole.get('門檻曲線_調參'), '樣本數': st['樣本'], 'GPU最大MB': st.get('GPU最大MB'), '資料統計': d['meta']['統計']}
    qf = HERE / '小千問選擇.json'
    pr = json.loads((HERE / f'預測_階{stage}.json').read_text(encoding='utf-8'))
    netp = {(x['id'], x['n'], x['k']): x for x in pr['驗收']}
    if qf.exists():
        q = {(x['id'], x['n'], x['k']): x for x in json.loads(qf.read_text(encoding='utf-8'))['選擇']}
        dis = collections.Counter()
        for k, x in netp.items():
            if k in q and q[k]['概念'] != x['概念']:
                dis['不同意'] += 1
                dis['網路對'] += x['概念'] == x['金概念']
                dis['小千問對'] += q[k]['概念'] == x['金概念']
        qc = collections.Counter((x['概念'] for x in q.values() if x.get('來源') == '小千問'))
        out['小千問vs網路不同意'] = dict(dis)
        out['小千問選擇分布'] = dict(qc.most_common())
    conf = collections.Counter(((x['金概念'], x['概念']) for x in netp.values() if x['金概念'] != x['概念']))
    out['網路常錯'] = [[a, b, c] for (a, b), c in conf.most_common(12)]
    (HERE / '彙總.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    W = whole['題']
    good = [pid for pid in W if W[pid]['網路']['判'] == '對']
    other = [pid for pid in W if W[pid]['網路']['判'] != '對' and W[pid].get('金概念金槽（組句上限）', {}).get('判') == '對']
    rest = [pid for pid in W if pid not in good and pid not in other]
    pick = (good[:2] + other[:1] + rest[:1])[:4]
    txt = []
    for pid in pick:
        P = probs[pid]
        txt.append(f"## {pid}（標答 {P['gold']}）\n原題：{P['q']}")
        for row in P['列']:
            txt.append(f"#{row['n']} 前端：{FE.show(row)}")
            for s in P['樣本']:
                if s['n'] != row['n']:
                    continue
                x = netp.get((pid, s['n'], s['k']))
                if not x:
                    continue
                sl = ' '.join((f"{t['原字']}/{l}" for t, l in zip(row['tok'], x['槽']) if l != '無'))
                att = sorted(zip(x['注意力'], [t['原字'] for t in row['tok']]), reverse=True)[:3]
                txt.append(f"   子句{s['k']}：網路 {x['概念']}（信心 {x['信心']}；金 {s['概念']}）槽：{sl}｜注意力前三 {att}")
        for m in ('網路', '小千問', '混合', '金概念金槽（組句上限）'):
            if m in W[pid]:
                r = W[pid][m]
                txt.append(f"[{m}] {r['判']} 值={r['值']} 前綴={r['前綴']} 拒={r['拒答原因']}\n{r['reply']}")
        txt.append('DeepSeek：' + json.dumps(P['收割行'], ensure_ascii=False))
        txt.append('')
    (HERE / '例子.txt').write_text('\n'.join(txt), encoding='utf-8')
    print(json.dumps(table, ensure_ascii=False, indent=1))
    print(json.dumps(curve, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main()
