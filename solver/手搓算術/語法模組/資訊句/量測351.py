# -*- coding: utf-8 -*-
import concurrent.futures as cf
import json
import pickle
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 回饋修正 as F
import 讀法修補 as M
因子 = [60, 24, 7, 12, 100, 1000, 3600, 52, 365, 30, 16, 36, 1440, 168, 5280]
OFF = {k: 0 for k in M.順序}
開法 = {'原樣': OFF, 'R5': dict(OFF, R5=1), 'R1+R3': dict(OFF, R1=1, R3=1), 'R1+R3+R5': dict(OFF, R1=1, R3=1, R5=1)}

def _num(s):
    try:
        return Fraction(s.replace(',', ''))
    except Exception:
        return None

def 分類(v, sents, n, R):
    mine = {x for x in R.allowed_numbers(sents[n - 1]) if x > 0}
    allp = {x for s in sents for x in R.allowed_numbers(s) if x > 0}
    for x in sorted(mine):
        for f in 因子:
            if v == x * f or v == x / f:
                return ('單位換算', f'{x}×{f}' if v == x * f else f'{x}÷{f}')
    if v in allp:
        return ('跨句搬數', f'{v} 在別句原文')
    big = sorted((x for x in allp if x.denominator == 1 or x < 1))[:25]
    for a in big:
        for b in big:
            for op, r in (('+', a + b), ('-', a - b), ('×', a * b), ('÷', a / b if b else None)):
                if r is not None and r == v:
                    return ('自算式', f'{a}{op}{b}')
    for a in big:
        for b in big + [Fraction(f) for f in 因子]:
            for r in (a * b, a / b if b else None):
                if r and r != v and (abs(r - v) / abs(r) < Fraction(2, 100)):
                    return ('四捨五入', f'≈{float(r):g}')
    sv = str(float(v)).rstrip('0').rstrip('.')
    for a in allp:
        sa = str(float(a)).rstrip('0').rstrip('.')
        if len(sa) == len(sv) and sum((c1 != c2 for c1, c2 in zip(sa, sv))) == 1 or (sorted(sa) == sorted(sv) and sa != sv):
            return ('抄錯', f'像 {sa}')
    return ('其他', '')

def main(a):
    F.setup()
    S, R = (F.S, F.R)
    F.呼叫['上限'] = a.上限
    gold = None
    batches = {'B': F._載B(), 'A': F._載A(300)}
    out = {}
    det = {}
    tab = {b: {m: Counter() for m in 開法} for b in batches}
    ids = {b: {m: {} for m in 開法} for b in batches}
    cls, cls_ex, unit_any = (Counter(), {}, Counter())
    r5_hit = []
    res_by = {}
    for b, items in batches.items():
        for p, it in items.items():
            sents, lines = (it[0], it[1])
            base = M.評(sents, lines)
            res = {}
            for m, sw in 開法.items():
                r = M.修補(sents, lines, sw, base) if m != '原樣' else {'status': base['status'], 'value': base.get('value')}
                st = 'ok' if r['status'] in ('ok', '未修') else 'refused'
                res[m] = (st, r.get('value') if st == 'ok' else None, r.get('修補'))
            res_by[b, p] = res
            if res['R5'][2] and 'R5' in (res['R5'][2].get('動作') or []):
                r5_hit.append((b, p))
            objs, rows = R.build(sents, '\n'.join((f'#{n}: {x}' for n, x in lines)))
            for row in rows:
                g = str(row.get('守門') or '')
                if not g.startswith('數字無出處'):
                    continue
                for t in re.split('[,，]\\s*', g.split('：', 1)[-1]):
                    v = _num(t.strip())
                    if v is None:
                        continue
                    c, why = 分類(v, sents, row['n'], R)
                    cls[c] += 1
                    if any((v == x * f or v == x / f for x in R.allowed_numbers(sents[row['n'] - 1]) if x > 0 for f in 因子)):
                        unit_any['可用單位換算解釋'] += 1
                    unit_any['總數'] += 1
                    cls_ex.setdefault(c, {'批': b, '題號': p, '句': sents[row['n'] - 1], '行': row['行'], '數': str(v), '說明': why})
    gold = S.X.load_gold()
    for (b, p), res in res_by.items():
        for m in 開法:
            st, v, _ = res[m]
            tab[b][m]['對' if st == 'ok' and S.judge(v, gold[p]) == '對' else '錯' if st == 'ok' else '拒'] += 1
        for m, ref in (('R5', '原樣'), ('R1+R3+R5', 'R1+R3')):
            j0 = S.judge(res[ref][1], gold[p]) if res[ref][0] == 'ok' else '拒'
            j1 = S.judge(res[m][1], gold[p]) if res[m][0] == 'ok' else '拒'
            if j0 != j1:
                ids[b][m].setdefault(f'{j0}→{j1}', []).append(p)
    conf = []
    M.R5確認 = lambda prompt: F.叫模型(prompt, max_tokens=300)
    import 團隊參數 as TP
    old = M._r5_問
    M._r5_問 = lambda: True
    for b, p in r5_hit:
        it = batches[b][p]
        r = M.修補(it[0], it[1], dict(OFF, R1=1, R3=1, R5=1))
        st = 'ok' if r['status'] in ('ok', '未修') else 'refused'
        conf.append({'批': b, '題號': p, '確認後': S.judge(r['value'], gold[p]) if st == 'ok' else '拒', '未確認': S.judge(res_by[b, p]['R1+R3+R5'][1], gold[p]) if res_by[b, p]['R1+R3+R5'][0] == 'ok' else '拒'})
    M._r5_問 = old
    M.R5確認 = None
    PR = pickle.loads(S.PKL.read_bytes())
    rng = random.Random(20261127)
    var5 = []
    lim = F.呼叫['次'] + 150
    resc5 = [(b, p) for b in batches for p in ids[b]['R1+R3+R5'].get('拒→對', []) + ids[b]['R5'].get('拒→對', [])]
    resc5 = list(dict.fromkeys(resc5))
    for b, p in resc5:
        fx = res_by[b, p]['R1+R3+R5'][2] or res_by[b, p]['R5'][2]
        ref = (fx or {}).get('資訊句') or []
        for i in range(3):
            if F.呼叫['次'] >= lim:
                var5.append({'批': b, '題號': p, '判': '額度用完'})
                break
            v = F.變形(PR[p]['q'], ref, rng) if ref else {'失敗': '沒有參考讀法'}
            if '失敗' in v:
                var5.append({'批': b, '題號': p, '判': '換不出', '原因': v['失敗']})
                continue
            s2 = R.sentences(v['q'])
            try:
                l2, _ = F.模型讀題(s2)
            except F.超過上限:
                break
            r2 = M.修補(s2, l2, dict(OFF, R1=1, R3=1, R5=1))
            st = 'ok' if r2['status'] in ('ok', '未修') else 'refused'
            var5.append({'批': b, '題號': p, 'q': v['q'], '標答': v['標答'], '新答': r2['value'], 'R5有動': bool(r2.get('修補') and 'R5' in r2['修補'].get('動作', [])), '判': S.judge(r2['value'], v['標答']) if st == 'ok' else '拒'})
    vv = [x for x in var5 if 'q' in x]
    ex5 = None
    for b, p in resc5[:1]:
        fx = res_by[b, p]['R1+R3+R5'][2] or res_by[b, p]['R5'][2]
        ex5 = {'批': b, '題號': p, '原文': PR[p]['q'], '模型資訊句': [x for _, x in batches[b][p][1]], '拒因': M.評(batches[b][p][0], batches[b][p][1]).get('拒答原因'), '修補': fx.get('證據'), '修補後資訊句': fx.get('資訊句'), '程式腦答': fx.get('value') or res_by[b, p]['R1+R3+R5'][1], '標答': gold[p]}
    out['R5 單位猜測'] = {'說明': 'R5＝數字無出處時，值＝同句原文數×／÷換算因子（單位模組換算表；槽有單位用槽的，沒有就試原文出現的單位）→ convert(原數, 原單位, 目標單位)。同批單讀，比 原樣→R5、R1+R3→R1+R3+R5。', '表': {b: {m: dict(c) for m, c in t.items()} for b, t in tab.items()}, '變化題號': {b: {m: {k: sorted(v) for k, v in d.items()} for m, d in t.items() if m in ('R5', 'R1+R3+R5')} for b, t in ids.items()}, '數字無出處分類': {'共': unit_any['總數'], '依序分類': dict(cls.most_common()), '可用單位換算解釋（不論順序）': f"{unit_any['可用單位換算解釋']}/{unit_any['總數']}", '各類例': cls_ex, '因子表': 因子}, '問小模型確認': {'件數': len(conf), '題': conf, '紀錄': M.R5確認紀錄[:40]}, '換數字': {'救回題': [f'{b}|{p}' for b, p in resc5], '統計': dict(Counter((x['判'] for x in var5))), '換數字還對': f"{sum((x['判'] == '對' for x in vv))}/{len(vv)}", '題': var5}, '例': ex5}
    print(json.dumps({k: v for k, v in out['R5 單位猜測'].items() if k in ('表', '變化題號', '數字無出處分類')}, ensure_ascii=False, default=str)[:3000], flush=True)
    print('呼叫', F.呼叫['次'], flush=True)
    glm = json.loads((F.OUTD / '逐題.json').read_text(encoding='utf-8'))
    todo = []
    for b, items in batches.items():
        for p, it in items.items():
            e, rows, fix = F._評全(it[0], it[1])
            if e['status'] != 'ok':
                todo.append((b, p))
    lim_b = a.上限 - 200
    F.呼叫['上限'] = lim_b

    def run(k):
        b, p = k
        it = batches[b][p]
        try:
            return (k, F.回饋修正(it[0], it[1], 來回次數=1, 模式='聚焦'))
        except F.超過上限:
            return (k, None)
    with cf.ThreadPoolExecutor(a.並行) as ex:
        resB = dict(ex.map(run, todo))
    F.呼叫['上限'] = a.上限
    tb = {}
    resc = []
    for b in batches:
        cf_, cz = (Counter(), Counter())
        dz = {'聚焦救': set(), '指正救': set(), '聚焦新錯': set(), '指正新錯': set()}
        chars_z, chars_g = ([], [])
        for p in batches[b]:
            r = resB.get((b, p))
            if (b, p) not in resB:
                cz['N=0已答'] += 1
                cf_['N=0已答'] += 1
                continue
            jz = '未跑' if r is None else S.judge(r['value'], gold[p]) if r['status'] == 'ok' else '拒'
            hs = [x for x in glm.get(f'{b}|{p}', []) if x['回合'] <= 1]
            hg = next((x for x in reversed(hs) if x.get('status') == 'ok'), None)
            jg = S.judge(hg['value'], gold[p]) if hg else '拒'
            cz[jz] += 1
            cf_[jg] += 1
            if r and len(r['回合']) > 1 and r['回合'][1].get('提示字數'):
                chars_z.append(r['回合'][1]['提示字數'])
            h1 = next((x for x in hs if x['回合'] == 1), None)
            if h1 and h1.get('提示字數'):
                chars_g.append(h1['提示字數'])
            for j, key in ((jz, '聚焦'), (jg, '指正')):
                if j == '對':
                    dz[key + '救'].add(p)
                if j == '錯':
                    dz[key + '新錯'].add(p)
            if jz == '對':
                resc.append((b, p, r))
            if r and len(r['回合']) > 1 and r['回合'][1].get('用到句型問題'):
                cz['用到句型問題_' + jz] += 1
            if r and len(r['回合']) > 1 and (not r['回合'][1].get('回覆')):
                cz['模型沒回（429 等）'] += 1
        tb[b] = {'N=0仍拒題數': sum((1 for k in resB if k[0] == b)), '聚焦_N=1': dict(cz), '指正_N=1（主量測）': dict(cf_), '平均提示字數': {'聚焦': round(sum(chars_z) / len(chars_z)) if chars_z else None, '指正': round(sum(chars_g) / len(chars_g)) if chars_g else None}, '救_只聚焦': sorted(dz['聚焦救'] - dz['指正救']), '救_只指正': sorted(dz['指正救'] - dz['聚焦救']), '救_兩者': sorted(dz['聚焦救'] & dz['指正救']), '新錯_聚焦': sorted(dz['聚焦新錯']), '新錯_指正': sorted(dz['指正新錯'])}
    varB = []
    for b, p, r in resc:
        h = next((x for x in reversed(r['回合']) if x.get('status') == 'ok'))
        ref = F._評全(PR[p]['句'], h['lines'])[0].get('lines') or []
        for i in range(3):
            v = F.變形(PR[p]['q'], ref, rng) if ref else {'失敗': '沒有參考讀法'}
            if '失敗' in v:
                varB.append({'批': b, '題號': p, '判': '換不出', '原因': v['失敗']})
                continue
            try:
                s2 = R.sentences(v['q'])
                l2, _ = F.模型讀題(s2)
                r2 = F.回饋修正(s2, l2, 來回次數=1, 模式='聚焦')
            except F.超過上限:
                varB.append({'批': b, '題號': p, '判': '額度用完'})
                continue
            per = {}
            for kk in (0, 1):
                st, val = F.第k回合(r2, kk)
                per[f'N={kk}'] = S.judge(val, v['標答']) if st == 'ok' else '拒'
            varB.append({'批': b, '題號': p, 'q': v['q'], '標答': v['標答'], '新答': r2['value'], '每回合': per, '判': per['N=1']})
    vb = [x for x in varB if '每回合' in x]
    exB = None
    for b, p, r in resc[:1]:
        h = r['回合'][1]
        exB = {'批': b, '題號': p, '原文': PR[p]['q'], '原讀法': [x for _, x in batches[b][p][1]], '第0回合拒因': r['回合'][0]['拒答原因'], '提示': h.get('提示'), 'glm回覆': h.get('回覆'), '程式腦答': h.get('value'), '標答': gold[p], '判': S.judge(h.get('value'), gold[p])}
    out['聚焦提問'] = {'說明': '鎖住過守門的事實行（白話＋原行給模型看），從拒因推缺口、問問題；模型只能回缺口句號的行（鎖住的行回了也丟）。來回 1、glm（429 換 NIM nemotron-3.5-lightning）。指正欄＝主量測同題 N=1。', '批': tb, '備援次數': F.呼叫.get('備援', 0), '換數字': {'救回題數': len(resc), '統計': dict(Counter((x['判'] for x in varB))), '每回合': {f'N={k}': dict(Counter((x['每回合'][f'N={k}'] for x in vb))) for k in (0, 1)}, '換數字還對': f"{sum((x['判'] == '對' for x in vb))}/{len(vb)}", '題': varB}, '例': exB}
    out['呼叫'] = {'總': F.呼叫['次'], '失敗': F.呼叫['失敗'], '依模型': dict(F.呼叫['依模型']), '備援': F.呼叫.get('備援', 0)}
    (F.OUTD / 'result_351.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    res = json.loads((F.OUTD / 'result.json').read_text(encoding='utf-8'))
    res.update(out)
    (F.OUTD / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    (F.OUTD / '逐題_351.json').write_text(json.dumps({f'{b}|{p}': r['回合'] if r else None for (b, p), r in resB.items()}, ensure_ascii=False, default=str), encoding='utf-8')
    print(json.dumps({'聚焦': tb, '呼叫': out['呼叫'], 'R5換數字': out['R5 單位猜測']['換數字']['換數字還對'], '聚焦換數字': out['聚焦提問']['換數字']['換數字還對']}, ensure_ascii=False, default=str)[:4000])
GPT_DIR = Path('__internal__/視窗AI(APP)用')
GPT_STEM = '20261127_給視窗GPT_351聚焦提問_題目'
SIDE = F.OUTD / '351_GPT匯出.json'
R6救回 = ['train-2094', 'train-3488', 'train-4154', 'train-4288', 'train-5533', 'train-5603', 'train-5752']
每份上限 = 400000

def _去格式(prompt):
    t = prompt.replace(F._概念表(), '(formats: see top)')
    t = re.sub('\\n\\nProblem sentences:\\n.*?\\n\\nAll your current lines:', '\n\nAll your current lines:', t, flags=re.S)
    t = t.replace('A program is solving a math word problem from small fact lines. Most facts are already confirmed and locked:', 'Locked facts:')
    t = re.sub('\\n\\nFormats you may use:\\n\\(formats: see top\\)', '', t)
    return t

def 匯出():
    F.setup()
    R = F.R
    batches = {'B': F._載B(), 'A': F._載A(300)}
    seen, secs, side = (set(), [], {'題': {}, '變形': {}})
    for b, items in batches.items():
        for p, it in items.items():
            sents, lines = (it[0], it[1])
            e, rows, fix = F._評全(sents, lines)
            if e['status'] == 'ok':
                continue
            gaps = F.缺口(sents, lines, e, rows)
            items_ = F.指正(sents, lines, e, rows)
            if not gaps or not items_:
                continue
            key = p if p not in seen else f'{b}-{p}'
            seen.add(p)
            pz = F.聚焦文字(sents, lines, gaps)
            pg = F.指正文字(sents, lines, items_)
            side['題'][key] = {'批': b, '題號': p, 'lines': lines, '聚焦字數': len(pz), '指正字數': len(pg), '用到句型問題': any((g.get('句型') for g in gaps))}
            ctx = '\n'.join((f'#{k}: {s}' for k, s in enumerate(sents, 1)))
            secs.append(f'## {key}\nProblem sentences:\n{ctx}\n\n### {key} 聚焦（題目）\n{_去格式(pz)}\n\n### {key} 指正（題目）\n{_去格式(pg)}\n')
    import pickle
    import random
    PR = pickle.loads(F.S.PKL.read_bytes())
    rng = random.Random(20261127)
    var = []
    for p in R6救回:
        sents, lines, q = batches['B'][p]
        r = M.修補(sents, lines, {k: 0 for k in M.順序} | {'R1': 1, 'R3': 1, 'R6': 1})
        ref = (r.get('修補') or {}).get('資訊句') or []
        for i in range(3):
            v = F.變形(q, ref, rng) if ref else {'失敗': '沒有參考讀法'}
            if '失敗' in v:
                continue
            vid = f'{p}-v{i + 1}'
            side['變形'][vid] = {'原題': p, 'q': v['q'], '標答': v['標答'], '對位': v['map']}
            var.append(f'### {vid} 換數字（題目）\n' + R.user_msg(R.sentences(v['q'])) + '\n')
    head = f"# 給視窗GPT：#351 聚焦提問 vs 指正（Claude 主持，你當讀者）\n\nEach problem below has TWO prompts for the same refused reading: 聚焦 (locked facts + questions about gaps) and 指正 (the program points out errors). Answer BOTH, independently, following each prompt. At the end there is a section of number-changed problems to read from scratch in the v7 format.\n\n## Reply format (strict)\nFor every problem key K write exactly:\n```\n### K 聚焦\n#n: line\n### K 指正\n#n: line\n```\nand for every number-changed problem V:\n```\n### V 換數字\n#1: line\n#2: line\n...\n```\nOnly info-sentence lines under each header, no explanations, no other text. Put the whole reply in one .md file named {GPT_STEM.replace('題目', '回覆')}.md (or _回覆1／_回覆2 per part).\n\n## Formats (shared by all prompts)\n" + F._概念表() + '\n\n'
    tail = '\n## 換數字讀題（from scratch, v7 format）\nRead each problem below exactly as the following instructions say (they include the format and worked examples), then reply under ### V 換數字.\n\n```\n' + R.PROMPTS['A'] + '\n```\n\n' + '\n'.join(var) if var else ''
    parts, cur = ([], head)
    for s in secs:
        if len((cur + s).encode('utf-8')) > 每份上限 and cur != head:
            parts.append(cur)
            cur = head + s
        else:
            cur += s
    if len((cur + tail).encode('utf-8')) > 每份上限:
        parts += [cur, head + tail]
    else:
        parts.append(cur + tail)
    names = []
    for i, t in enumerate(parts, 1):
        nm = GPT_DIR / (f'{GPT_STEM}.md' if len(parts) == 1 else f'{GPT_STEM}_{i}of{len(parts)}.md')
        nm.write_text(t, encoding='utf-8')
        names.append((nm.name, len(t.encode('utf-8'))))
    side['檔'] = names
    SIDE.write_text(json.dumps(side, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({'題數': len(side['題']), '變形': len(side['變形']), '檔': names}, ensure_ascii=False))
_HDR = re.compile('^###\\s+(\\S+)\\s+(聚焦|指正|換數字)\\s*$')

def _解析回覆(text):
    out, key = ({}, None)
    for line in text.splitlines():
        m = _HDR.match(line.strip())
        if m:
            key = (m.group(1), m.group(2))
            out.setdefault(key, [])
            continue
        if key and re.match('^\\s*#\\s*\\d+\\s*[:：]', line):
            out[key].append(line.strip().strip('`'))
    return out

def 匯入(paths):
    F.setup()
    S, R = (F.S, F.R)
    side = json.loads(SIDE.read_text(encoding='utf-8'))
    text = '\n'.join((Path(p).read_text(encoding='utf-8') for p in paths))
    rep = _解析回覆(text)
    batches = {'B': F._載B(), 'A': F._載A(300)}
    frozen = {}
    for key, info in side['題'].items():
        b, p = (info['批'], info['題號'])
        sents, lines = (batches[b][p][0], [tuple(x) for x in info['lines']])
        e, rows, fix = F._評全(sents, lines)
        r = {}
        for mode in ('聚焦', '指正'):
            ans = '\n'.join(rep.get((key, mode), []))
            if not ans:
                r[mode] = {'status': '沒回'}
                continue
            if mode == '聚焦':
                new, extra = F.套回聚焦(lines, ans, F.缺口(sents, lines, e, rows))
            else:
                new, extra = F.套回(lines, ans, {d['n'] for d in F.指正(sents, lines, e, rows)})
            if new is None:
                r[mode] = {'status': 'refused', '拒答原因': '沒有可用的行', '越界行': extra}
                continue
            e2, _, fx = F._評全(sents, new)
            r[mode] = {'status': e2['status'], 'value': e2.get('value'), '拒答原因': e2.get('拒答原因'), '越界行': extra, '回覆': ans, 'lines': new}
        frozen[key] = r
    vres = {}
    for vid, v in side['變形'].items():
        ans = rep.get((vid, '換數字'), [])
        if not ans:
            vres[vid] = {'status': '沒回'}
            continue
        s2 = R.sentences(v['q'])
        l2 = [(int(R.LINE_RE.match(x).group(1)), R.LINE_RE.match(x).group(2).strip().strip('`')) for x in ans if R.LINE_RE.match(x)]
        r2 = M.修補(s2, l2, {k: 0 for k in M.順序} | {'R1': 1, 'R3': 1, 'R6': 1})
        st = 'ok' if r2['status'] in ('ok', '未修') else 'refused'
        vres[vid] = {'status': st, 'value': r2['value'] if st == 'ok' else None, '拒答原因': r2.get('拒答原因')}
    gold = S.X.load_gold()
    tab = {m: {'B': Counter(), 'A': Counter()} for m in ('聚焦', '指正')}
    ids = {m: {'救': [], '新錯': []} for m in ('聚焦', '指正')}
    chars = {'聚焦': [], '指正': []}
    sx = {'聚焦': Counter(), '指正': Counter()}
    ex = None
    for key, r in frozen.items():
        info = side['題'][key]
        p = info['題號']
        chars['聚焦'].append(info['聚焦字數'])
        chars['指正'].append(info['指正字數'])
        for m in ('聚焦', '指正'):
            x = r[m]
            j = '沒回' if x['status'] == '沒回' else S.judge(x['value'], gold[p]) if x['status'] == 'ok' else '拒'
            tab[m][info['批']][j] += 1
            if j == '對':
                ids[m]['救'].append(key)
            if j == '錯':
                ids[m]['新錯'].append(key)
            if info['用到句型問題']:
                sx[m][j] += 1
            if ex is None and m == '聚焦' and (j == '對'):
                ex = {'題號': p, '批': info['批'], '原讀法': [l for _, l in info['lines']], 'GPT回覆': x['回覆'], '程式腦答': x['value'], '標答': gold[p], '判': j}
    vt = Counter()
    for vid, x in vres.items():
        v = side['變形'][vid]
        vt['沒回' if x['status'] == '沒回' else S.judge(x['value'], v['標答']) if x['status'] == 'ok' else '拒'] += 1
    out = {'說明': '視窗GPT 當讀者：同題兩種提示（聚焦／指正），回覆套回後重跑全部守門＋程式腦，凍結後判分；換數字＝R6 救回 7 題的程式換數字變形，GPT 從零照 v7 讀，走 R1+R3+R6。', '題數': len(frozen), '表': {m: {b: dict(c) for b, c in t.items()} for m, t in tab.items()}, '救': {m: sorted(v['救']) for m, v in ids.items()}, '新錯': {m: sorted(v['新錯']) for m, v in ids.items()}, '救_只聚焦': sorted(set(ids['聚焦']['救']) - set(ids['指正']['救'])), '救_只指正': sorted(set(ids['指正']['救']) - set(ids['聚焦']['救'])), '平均提示字數（照送模型的完整提示算）': {m: round(sum(v) / len(v)) if v else None for m, v in chars.items()}, '用到句型問題的題': {m: dict(c) for m, c in sx.items()}, '換數字': {'件數': len(vres), '統計': dict(vt)}, '例': ex, '逐題': frozen, '變形逐題': vres}
    (F.OUTD / 'result_351_gpt.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k not in ('逐題', '變形逐題')}, ensure_ascii=False, default=str)[:4000])
if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--上限', type=int, default=1000)
    ap.add_argument('--並行', type=int, default=3)
    ap.add_argument('--匯出GPT', action='store_true')
    ap.add_argument('--匯入GPT', nargs='+')
    a = ap.parse_args()
    if a.匯出GPT:
        匯出()
    elif a.匯入GPT:
        匯入(a.匯入GPT)
    else:
        main(a)
