# -*- coding: utf-8 -*-
import json
import sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 回饋修正 as F
import 讀法修補 as M

def main():
    F.setup()
    S = F.S
    OFF = {k: 0 for k in M.順序}
    開法 = {'原樣': OFF, 'R6': dict(OFF, R6=1), 'R1+R3': dict(OFF, R1=1, R3=1), 'R1+R3+R6': dict(OFF, R1=1, R3=1, R6=1)}
    batches = {'B': F._載B(), 'A': F._載A(300)}
    frozen = {}
    trig = Counter()
    for b, items in batches.items():
        for p, it in items.items():
            sents, lines = (it[0], it[1])
            base = M.評(sents, lines)
            res = {}
            for m, sw in 開法.items():
                r = M.修補(sents, lines, sw, base) if m != '原樣' else {'status': base['status'], 'value': base.get('value')}
                st = 'ok' if r['status'] in ('ok', '未修') else 'refused'
                res[m] = {'status': st, 'value': r.get('value') if st == 'ok' else None, '修補': r.get('修補'), '拒答原因': r.get('拒答原因')}
            if base['status'] != 'ok' and M.gen_R6(sents, lines):
                trig[b] += 1
            frozen[b, p] = res
    gold = S.X.load_gold()
    out = {'說明': 'R6＝被擋「數字無出處」的行，無出處的數全都只在同題另一句 m 原文（唯一）、主體／物名在 m 或前後句 → 句號 #n 改 #m，內容不動，重跑全部守門。同批單讀；凍結後判分。', 'R6有候選的讀': dict(trig), '批': {}}
    resc, ex = ([], None)
    for b in batches:
        tab = {m: Counter() for m in 開法}
        ch = {'R6': {}, 'R1+R3+R6': {}}
        for p in batches[b]:
            res = frozen[b, p]
            j = {m: S.judge(res[m]['value'], gold[p]) if res[m]['status'] == 'ok' else '拒' for m in 開法}
            for m in 開法:
                tab[m][j[m]] += 1
            for m, ref in (('R6', '原樣'), ('R1+R3+R6', 'R1+R3')):
                if j[m] != j[ref]:
                    k = {('拒', '對'): '救', ('拒', '錯'): '新錯', ('對', '錯'): '變錯', ('對', '拒'): '變拒'}.get((j[ref], j[m]), f'{j[ref]}→{j[m]}')
                    ch[m].setdefault(k, []).append(p)
                    if k == '救' and m == 'R1+R3+R6':
                        resc.append(f'{b}|{p}')
                        if ex is None:
                            fx = res[m]['修補']
                            ex = {'批': b, '題號': p, '原文': batches[b][p][2], '模型資訊句': [x for _, x in batches[b][p][1]], '拒因': res['R1+R3']['拒答原因'], '修補動作': fx.get('動作'), '證據': fx.get('證據'), '修補後資訊句': fx.get('資訊句'), '程式腦答': res[m]['value'], '標答': gold[p], '判': '對'}
        out['批'][b] = {'題數': len(batches[b]), '表': {m: dict(c) for m, c in tab.items()}, '變化': {m: {k: sorted(v) for k, v in d.items()} for m, d in ch.items()}}
    tot = Counter()
    for b in out['批']:
        for k, v in out['批'][b]['變化']['R1+R3+R6'].items():
            tot[k] += len(v)
    out['合計（R1+R3→R1+R3+R6）'] = dict(tot)
    out['救回題（換數字待 NIM 恢復）'] = resc
    out['例'] = ex
    (F.OUTD / 'result_R6.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    res = json.loads((F.OUTD / 'result.json').read_text(encoding='utf-8'))
    res['R6 跨句歸位'] = out
    (F.OUTD / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k != '例'}, ensure_ascii=False, default=str))
    print(json.dumps(ex, ensure_ascii=False, default=str)[:2500])
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
