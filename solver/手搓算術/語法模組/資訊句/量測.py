# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 轉換
import 解析
import 程式腦
W70 = Path('__internal__/gold-wave70-final18.json')
EXT = Path('__internal__/APP-W70-11-SEMANTIC-CASES.json')
EXT_EXPECTED = Path('__internal__/CURRENT-PROGRAM-BRAIN-AUDIT.json')
OPS = {'加': 2, '減': 2, '乘': 2, '除': 2, '負號': 1}

def literal_prefix(raw):
    r = Fraction(raw)
    if r.denominator == 1:
        return str(r) if r >= 0 else f'負號 {abs(r)}'
    for scale in range(1, 19):
        sh = r * 10 ** scale
        if sh.denominator == 1:
            d = str(sh) if sh >= 0 else f'負號 {abs(sh)}'
            return f'小 {d} {scale}'
    return f'除 {literal_prefix(r.numerator)} {r.denominator}'

def from_steps(plan):
    by = {}

    def res(o):
        if set(o) == {'step'}:
            return by[o['step']]
        return literal_prefix(o['value'])
    for row in plan['steps']:
        by[row['id']] = ' '.join((row['operation'], *(res(x) for x in row['inputs'])))
    return res(plan['result'])

def replay(row):
    p = row['program_plan']
    if p['kind'] == 'control':
        return ('控制程式', None)
    if p['kind'] == 'exact_metric':
        pre = ' '.join(('加', from_steps(p['perimeter_base']['calculation']), p['operation'], from_steps(p['radicand']['calculation'])))
    else:
        pre = from_steps(p)
    return ('逐字相同' if pre == row['expression'] else '拼法不同', pre)

def strip_meta(xs):
    return [{'概念': s['概念'], '參數': s['參數'], '原文': s.get('原文'), '句號': s.get('句號')} for s in xs]

def semantic(rel, q, query=None):
    objs = 轉換.to_spiral(rel, q, query=query)
    zh = 轉換.render(objs, '中')
    en = 轉換.render(objs, '英')
    pz, pe = (解析.parse(zh), 解析.parse(en))
    r = 程式腦.solve(pz)
    re_ = 程式腦.solve(pe)
    base = strip_meta(解析.parse(zh))
    lossless = strip_meta(pe) == base and strip_meta(解析.parse(轉換.render(pz, '中'))) == base and ((r['status'], r['value']) == (re_['status'], re_['value']))
    return (objs, zh, en, r, lossless)
CARD_STATS = Counter()

def card_roundtrip(rel, q, query, objs, r):
    if isinstance(rel, dict):
        return None
    pz = 解析.parse(轉換.render(objs, '中'))
    for s, o in zip(pz, objs):
        if '卡序' in o:
            s['卡序'] = o['卡序']
    n, same = 轉換.restore_stats(rel, pz)
    CARD_STATS['可還原卡'] += n
    CARD_STATS['欄位一致卡'] += same
    back = 轉換.restore_cards(rel, pz)
    if back is None:
        return None
    r2 = 程式腦.solve(解析.parse(轉換.render(轉換.to_spiral(back, q, query=query), '中')))
    return (r2['status'], r2['value']) == (r['status'], r['value'])

def unread_kinds(objs):
    return [s.get('卡') for s in objs if s['概念'] == '未讀']

def concept_of(kind):
    ent = 轉換.MAP.get(kind) or {}
    return (ent.get('概念') or kind or '?').split('＋')[0].split('（')[0] or '?'

def ext_cases():
    data = json.loads(EXT.read_text(encoding='utf-8'))['cases']
    exp = {c['id']: c['expected'] for c in json.loads(EXT_EXPECTED.read_text(encoding='utf-8'))['app_cases']}
    out = []
    for c in data:
        ir = c['ir']
        ents = ir.get('entities') or {}

        def ref(v):
            if v in ents:
                return 轉換.S('擁有', ents[v]['actor'], ents[v]['quantity'], '？', '起')
            if isinstance(v, str) and v.startswith('event_state_'):
                return 轉換.S('擁有', ir.get('entity'), ir.get('unit'), '？', int(v.rsplit('_', 1)[1]))
            raise ValueError(v)

        def ex(e):
            if isinstance(e, list):
                return 轉換.S({'add': '加', 'sub': '減', 'mul': '乘'}[e[0]], ex(e[1]), ex(e[2]))
            if isinstance(e, (int, float)) or (isinstance(e, str) and 轉換.lit(e)):
                return str(e)
            return ref(e)
        ss = []
        for f in ir['facts']:
            k = f['kind']
            if k == 'events.initial_holding':
                s = 轉換.S('擁有', ir['entity'], ir['unit'], str(f['right']), '起')
            elif k == 'events.decrease':
                right = f['right']
                s = 轉換.S('變化', ir['entity'], ir['unit'], 轉換.S('負', ex(right[2])), '—')
            elif k == 'events.increase':
                s = 轉換.S('變化', ir['entity'], ir['unit'], ex(f['right'][2]), '—')
            elif isinstance(f['left'], str) and f['left'] in ents and (k == 'given'):
                s = 轉換.S('擁有', ents[f['left']]['actor'], ents[f['left']]['quantity'], str(f['right']), '起')
            else:
                s = 轉換.S('方程', ex(f['left']), ex(f['right']))
            s.update(轉換.provenance(轉換.Ctx(c['question']), f.get('source')))
            ss.append(s)
        qv = ir['query']
        if isinstance(qv, str) and qv.startswith('event_state_'):
            qs = 轉換.S('問題', 轉換.S('擁有', ir['entity'], ir['unit'], '？', '現在'))
        else:
            qs = 轉換.S('問題', ex(qv) if isinstance(qv, list) else ref(qv))
        qs.update(轉換.provenance(轉換.Ctx(c['question']), ir.get('query_source')))
        ss.append(qs)
        zh, en = (轉換.render(ss, '中'), 轉換.render(ss, '英'))
        r = 程式腦.solve(解析.parse(zh))
        re_ = 程式腦.solve(解析.parse(en))
        out.append({'id': c['id'], 'expected': exp.get(c['id']), '中文式': zh, '英文式': en, '結果': {k: r[k] for k in ('status', 'value', 'prefix', '拒答原因')}, '英文式值': re_['value'], 'passed': r['value'] == exp.get(c['id']) and re_['value'] == r['value']})
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(HERE / '量測結果.json'))
    args = ap.parse_args()
    answered = json.loads(W70.read_text(encoding='utf-8'))['datasets']['GSM8K-train']['answered']
    rows = {k: v for k, v in answered.items() if v['status'] == 'correct'}
    assert len(rows) == 1061, len(rows)
    col1, col2 = (Counter(), Counter())
    reasons, fail_concept, wrong = (Counter(), Counter(), [])
    kinds = Counter()
    rt = 0
    card_rt = Counter()
    per = {}
    for cid, row in rows.items():
        st, pre = replay(row)
        col1[st] += 1
        try:
            objs, zh, en, r, lossless = semantic(row['relations'], row['q'], (row.get('state_table') or {}).get('query'))
        except Exception as e:
            objs, zh, en, lossless = ([], [], [], False)
            r = {'status': 'refused', 'value': None, 'prefix': None, '拒答原因': f'例外：{type(e).__name__}: {e}'}
        rt += lossless
        try:
            crt = card_roundtrip(row['relations'], row['q'], (row.get('state_table') or {}).get('query'), objs, r) if objs else None
        except Exception as e:
            crt = False
        card_rt[{None: '不能還原', True: '同', False: '不同'}[crt]] += 1
        gold = Fraction(row['value'])
        ok = r['status'] == 'ok' and Fraction(r['value']) == gold
        if ok:
            col2['值同'] += 1
            col2['前綴同' if r['prefix'] == row['expression'] else '前綴不同值同'] += 1
        elif r['status'] == 'ok':
            col2['錯答'] += 1
            wrong.append({'id': cid, 'gold': row['value'], 'value': r['value'], 'prefix': r['prefix'], '中文式': zh})
        else:
            col2['拒答'] += 1
            reason = (r['拒答原因'] or '?').split('：')[0]
            reasons[reason] += 1
            kinds[r.get('拒答類') or '（例外）'] += 1
            uk = unread_kinds(objs)
            if uk:
                for c in set((concept_of(k) for k in uk)):
                    fail_concept[c] += 1
            else:
                fail_concept['（已轉換但程式腦拒答）' + reason] += 1
        per[cid] = {'①': st, '②': '值同' if ok else '錯答' if r['status'] == 'ok' else '拒答', 'value': r['value'], 'prefix': r['prefix'], '拒答原因': r['拒答原因'], '往返無損': lossless, '未讀卡': unread_kinds(objs), '拒答類': r.get('拒答類'), '缺口': r.get('缺口') or []}
    neg = rows['train-1272']
    st, pre = replay(neg)
    mut = json.loads(json.dumps(neg['relations']))
    mut['facts'][0]['fields']['n'] = '600'
    mut['facts'][0]['source'] = None
    r_mut = 程式腦.solve(解析.parse(轉換.render(轉換.to_spiral(mut, neg['q']), '中')))
    negctl = {'①': st, '①前綴': pre, '原前綴': neg['expression'], '②': per['train-1272'], '改 600 後': r_mut['value'], '負控通過': st == '拼法不同' and r_mut['value'] not in (None, neg['value'])}
    ext = ext_cases()
    summary = {'題數': len(rows), '①照原計畫重播': dict(col1), '②語義重算': dict(col2), '往返無損': rt, '卡欄位往返（卡→字串→parse→還原卡→重解）': dict(card_rt), '卡欄位還原（逐卡）': dict(CARD_STATS), '拒答原因': dict(reasons.most_common()), '拒答類（B5）': dict(kinds.most_common()), '依概念失敗（題數）': dict(fail_concept.most_common()), '錯答數': len(wrong), '外部測例通過': sum((c['passed'] for c in ext)), '外部測例數': len(ext), '負控': negctl}
    out = {'摘要': summary, '錯答': wrong, '外部測例': ext, '逐題': per}
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main()
