# -*- coding: utf-8 -*-
import collections
import hashlib
import json
import re
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
TEAM = '__internal__/團隊系統'
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '分層'):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
if '--old' in sys.argv:
    sys.path.insert(0, str(HERE / '舊版'))

def _參(名, 預=None):
    for a in sys.argv[1:]:
        if a.startswith(名 + '='):
            return a.split('=', 1)[1]
    return 預

def e_主線(q):
    import 考v2_程式讀題 as K
    a = K.主線(q)
    if a['status'] == 'ok':
        return ('讀出', [f"答={a['value']}"], a.get('路由'))
    return ('拒', [], f"{a.get('路由')}｜{a.get('逐句多路拒因')}")

def e_逐句多路(q):
    import 逐句多路 as M
    r = M.讀(q)
    rows = [x for x in r.get('逐句', []) if not x.get('問句前段')]
    lines = [f"[{x['判']}] {x['原句']}" for x in rows]
    if r['status'] == 'ok':
        return ('讀出', r.get('lines') or lines, None)
    return ('拒', [x for x in lines if x.startswith('[用')], r.get('拒因'))

def e_構式(q):
    import 逐句多路 as M
    import 共用前處理 as P
    K, R = M._K()
    A = K.A
    sents = P.sentences(q)
    if not sents:
        return ('拒', [], '沒有句子')
    qn_o = next((k for k in range(len(sents), 0, -1) if K.is_q(sents[k - 1])), len(sents))
    atoms = []
    for s in sents:
        atoms += K.atomize(s) if not K.is_q(s) else [s]
    names = A.problem_names(sents)
    rp = K.read_problem(atoms, names, R)
    qn = rp['qn']
    讀 = [x for x in rp['逐句'] if not x.get('問句前段')]
    lines = [ln for x in 讀 if x['讀'] for ln in x['讀']]
    if not 讀:
        return ('空', [], f"唯一一句被當成問句跳過（qn={qn}）；ask={rp['ask']}")
    if rp['缺口']:
        return ('拒', lines, f"事實句缺 {rp['缺口']} 句")
    return ('讀出', lines, f"ask={rp['ask']}")

def e_正規句(q):
    import importlib
    Z = importlib.import_module('分層.正規句')
    try:
        r = Z.讀一句(q)
    except Exception as e:
        return ('拒', [], f'例外 {type(e).__name__}: {str(e)[:60]}')
    if r is None:
        return ('拒', [], '讀一句＝None（不是 14 種固定句型）')
    return ('讀出' if r else '空', [json.dumps(x, ensure_ascii=False)[:80] for x in r], None)

def e_規則先答(q):
    import 混合入口_守門 as G
    r = G.規則先答(q)
    if r and r['通過']:
        return ('讀出', [f"答={r['value']}"], None)
    return ('拒', [], (r or {}).get('理由') or '未通過')

def e_逐句讀(q):
    import 逐句讀 as J
    rows = J.讀(q)
    st = [x['狀態'] for x in rows]
    lines = [ln for x in rows for ln in x['事實行']]
    rep = [f"{x['狀態']}｜{r}" for x in rows for r in x['報告']]
    if not rows:
        return ('拒', [], '回空列表（沒有任何一句）')
    if any((s in ('讀出', '空清單', '矛盾') for s in st)):
        if all((s in ('讀出', '空清單') for s in st)):
            return ('讀出', lines, '；'.join(rep))
        return ('讀出', lines, '部分：' + '/'.join(st) + '；' + '；'.join(rep))
    return ('空' if all((s == '空' for s in st)) else '拒', lines, '/'.join(st) + '；' + '；'.join(rep))
ENTRIES = {'主線': e_主線, '逐句多路': e_逐句多路, '構式': e_構式, '正規句': e_正規句, '規則先答': e_規則先答, '逐句讀': e_逐句讀}

def 逐句讀判(p):
    import 逐句讀 as J
    try:
        rows = J.讀(p['句'])
    except Exception as e:
        return (False, [f'例外 {type(e).__name__}: {e}'], [])
    st = [x['狀態'] for x in rows]
    facts = [ln for x in rows for ln in x['事實行']]
    rep = [r for x in rows for r in x['報告']]
    壞 = []
    if not rows:
        壞.append('回空列表')
    agg = '空' if st and all((s == '空' for s in st)) else None
    ok狀 = set(st) <= set(p['期望狀態']) | {'讀出'} and any((s in p['期望狀態'] for s in st)) or agg in p['期望狀態']
    if not ok狀:
        壞.append(f"狀態 {st} 不在期望 {p['期望狀態']}")
    if '拒' in st:
        壞.append('出現『拒』類狀態')
    if p.get('語義'):
        joined = ' ¦ '.join(facts)
        if not (any((re.search(p['語義'], f) for f in facts)) or re.search(p['語義'], joined, re.S)):
            壞.append(f"語義不符 /{p['語義']}/ ← {facts}")
    if p.get('報告含') and (not re.search(p['報告含'], '；'.join(rep))):
        壞.append(f"報告缺 /{p['報告含']}/ ← {rep}")
    if any((s == '讀不出' for s in st)) and (not rep):
        壞.append('讀不出但沒有報告')
    if p.get('標答') is not None and rows:
        答 = rows[0].get('答')
        if 答 is None or str(答) != str(p['標答']):
            壞.append(f"（答案，不計入通過）主線答 {答}，標答 {p['標答']}")
    內 = [b for b in 壞 if not b.startswith('（答案')]
    return (not 內, 壞, [{'句': x['句'], '狀態': x['狀態'], '事實行': x['事實行'], '報告': x['報告'], '答': x.get('答'), '拆': x.get('拆')} for x in rows])

def 比探針(舊, 新, 探針們, *, 探針雜湊=None):
    ids = {p['id'] for p in 探針們}
    if len(ids) != len(探針們):
        raise ValueError('探針 id 重複')
    入口們 = set(ENTRIES)
    狀態 = {'讀出', '空', '拒'}
    有雜湊 = 探針雜湊 is not None and all((r.get('探針雜湊') for r in (舊, 新)))
    for r in (舊, 新):
        if 探針雜湊 is not None and r.get('探針雜湊', 探針雜湊) != 探針雜湊:
            raise ValueError('結果使用不同探針內容')
        if r['探針數'] != len(ids) or set(r['明細']) != 入口們:
            raise ValueError('探針數或入口覆蓋與規格不符')
        for 入口, rows in r['明細'].items():
            if set(rows) != ids or any((v.get('狀態') not in 狀態 for v in rows.values())):
                raise ValueError(f'{入口} 探針 id 或狀態不完整')
            if 入口 == '逐句讀' and any((type(v.get('過')) is not bool for v in rows.values())):
                raise ValueError('逐句讀探針缺判分')

    def 答(row):
        列 = row.get('列') or []
        return 列[0].get('答') if 列 else None
    退步, 答變 = ([], [])
    for p in 探針們:
        id_ = p['id']
        for 入口 in ENTRIES:
            a, b = (r['明細'][入口][id_] for r in (舊, 新))
            原因 = []
            if a['狀態'] == '讀出' and b['狀態'] != '讀出':
                原因.append(f"讀出→{b['狀態']}")
            if 入口 == '逐句讀':
                if a['過'] and (not b['過']):
                    原因.append('逐句讀語義或狀態由過轉未過')
                if p.get('標答') is not None:
                    if str(答(a)) == str(p['標答']) and str(答(b)) != str(p['標答']):
                        原因.append('有標答的單句由對轉未對')
            if 原因:
                退步.append({'id': id_, '入口': 入口, '原因': 原因})
            if 入口 in ('主線', '規則先答') and all((row['狀態'] == '讀出' for row in (a, b))):
                if a['內容'] != b['內容']:
                    答變.append({'id': id_, '入口': 入口, '舊': a['內容'], '新': b['內容']})
    return {'探針數': len(ids), '入口數': len(入口們), '探針雜湊已核': 有雜湊, '退步': 退步, '答案變動': 答變}

def main():
    探針檔 = Path(_參('--探針', str(HERE / '探針.jsonl')))
    raw = 探針檔.read_bytes()
    探針雜湊 = hashlib.sha256(raw).hexdigest()
    probes = [json.loads(x) for x in raw.decode('utf-8').splitlines() if x.strip()]
    舊, 新 = (_參('--比修前'), _參('--比修後'))
    if 舊 or 新:
        if not 舊 or not 新:
            raise SystemExit('請同時指定 --比修前 與 --比修後')
        receipts = [json.loads(Path(p).read_text(encoding='utf-8')) for p in (舊, 新)]
        print(json.dumps(比探針(*receipts, probes, 探針雜湊=探針雜湊), ensure_ascii=False, indent=1))
        return
    sys.path.insert(0, TEAM)
    from 排程守門 import 守門
    if '--不排程' not in sys.argv:
        守門('入口體檢', '讀英文入口×探針（載 spaCy＋構式學習集）', mb=900, 分=20)
    sel = (_參('--入口') or ','.join(ENTRIES)).split(',')
    標 = _參('--標', '修後')
    if _參('--從'):
        probes = [p for p in probes if int(p['id'][1:]) >= int(_參('--從'))]
    t0 = time.time()
    out = {}
    for name in sel:
        fn = ENTRIES[name]
        res = {}
        for p in probes:
            try:
                st, lines, why = fn(p['句'])
            except Exception as e:
                st, lines, why = ('拒', [], f'例外 {type(e).__name__}: {str(e)[:100]}')
            res[p['id']] = {'狀態': st, '內容': lines[:6], '原因': why}
        out[name] = res
        print(name, collections.Counter((r['狀態'] for r in res.values())), round(time.time() - t0), 's', flush=True)
    if '逐句讀' in sel:
        for p in probes:
            ok, 壞, rows = 逐句讀判(p)
            out['逐句讀'][p['id']].update({'過': ok, '壞': 壞, '列': rows})
    cats = list(dict.fromkeys((p['類'] for p in probes)))
    byc = {c: [p['id'] for p in probes if p['類'] == c] for c in cats}
    表 = {n: {c: dict(collections.Counter((out[n][i]['狀態'] for i in ids))) for c, ids in byc.items()} for n in sel}
    過 = None
    if '逐句讀' in sel:
        過 = {'過': sum((1 for r in out['逐句讀'].values() if r.get('過'))), '共': len(probes), '壞': {i: r['壞'] for i, r in out['逐句讀'].items() if not r.get('過')}}
        答 = [(p['id'], out['逐句讀'][p['id']]['列'][0].get('答') if out['逐句讀'][p['id']]['列'] else None, p['標答']) for p in probes if p.get('標答') is not None]
        過['單句題答對'] = f'{sum((1 for _, a, g in 答 if a is not None and str(a) == str(g)))}/{len(答)}'
        過['單句題答拒'] = f'{sum((1 for _, a, g in 答 if a is None))}/{len(答)}'
        過['單句題答錯'] = [(i, a, g) for i, a, g in 答 if a is not None and str(a) != str(g)]
        print('逐句讀 探針成績', 過['過'], '/', 過['共'], '單句題 答對', 過['單句題答對'], '答拒', 過['單句題答拒'], '答錯', 過['單句題答錯'])
        for i, b in 過['壞'].items():
            print('  ✗', i, [p['句'] for p in probes if p['id'] == i][0][:50], '→', b)
    out_path = Path(_參('--輸出', str(HERE / f'result_{標}.json')))
    out_path.write_text(json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M:%S'), '探針數': len(probes), '探針雜湊': 探針雜湊, '表': 表, '逐句讀成績': 過, '明細': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(表, ensure_ascii=False)[:100], '...', round(time.time() - t0), '秒')
if __name__ == '__main__':
    main()
