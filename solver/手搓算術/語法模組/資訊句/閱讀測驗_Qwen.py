# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, '__internal__/ZeroGPU')
J = Path('__internal__/視窗AI(APP)用')
H = Path('__internal__/視窗AI(APP)用')
PACK = {'A25': 'G1_A25_閱讀測驗式補讀_20261128_題包.json', 'A27': 'G1_A27_同篇多問與增量吸收_20261128_題包.json', 'A36': 'G1_A36_經驗分級與自主提問_20261128_題包.json'}
OUTNAME = '20261128_G1_{}_Qwen回覆.json'
FIX = Path('__internal__/fixtures.json')
REVIEW = Path(__file__).resolve().parent / '填表讀題' / '閱讀測驗_覆核.json'
MAXTOK = {'A25': 80, 'A27': 220, 'A36': 100}

def cmd_讀():
    import zerogpu
    for name, f in PACK.items():
        items = json.loads((J / f).read_text(encoding='utf-8'))
        prompts = [x['prompt'] for x in items]
        t0 = time.time()
        u0 = zerogpu._today_used()['今天秒數']
        try:
            outs, skipped = zerogpu.ask_batch(prompts, MAXTOK[name], privacy=False)
        except Exception as e:
            print(name, '停：', str(e)[:150])
            break
        secs = time.time() - t0
        gpu = zerogpu._today_used()['今天秒數'] - u0
        recs = []
        for i, (x, o) in enumerate(zip(items, outs)):
            recs.append({'id': x.get('id') or f'{name}-{i + 1:02d}', 'problem': x.get('problem'), '原始輸出': o, '短答': (o or '').strip(), '未知或歧義': bool(re.search('\\b(UNKNOWN|AMBIGUOUS)\\b', o or '')), 'token估計': {'輸入': round(len(x['prompt']) / 4), '輸出': round(len(o or '') / 4)}})
        doc = {'來源': f'視窗AI(APP)用/{f}', '模型': 'Qwen/Qwen3-8B（HF ZeroGPU Space Bigbearbo/free-reader）', '參數': {'enable_thinking': False, 'do_sample': False, 'max_new_tokens': MAXTOK[name], '每題獨立上下文': True}, '呼叫數': len(prompts), '耗時秒（整批牆鐘）': round(secs, 1), 'GPU秒': round(gpu, 1), '每題平均秒': round(secs / max(len(prompts), 1), 2), '寫': 'Claude子代理（#352）2026-11-28', '注意': '只送題包 prompt；沒有讀 fixtures；answer_authorized 一律 False（短答只是提案）。', '回覆': recs}
        for d in (H, J):
            (d / OUTNAME.format(name)).write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
        print(name, len(recs), f'{secs:.0f}s GPU {gpu:.1f}')

def _a27_split(text, n):
    out = {}
    for line in (text or '').splitlines():
        m = re.match('^\\s*\\**\\s*(\\d+)\\s*[:.)]\\**\\s*(.+)$', line)
        if m:
            out[int(m.group(1))] = m.group(2).strip()
    return [out.get(i + 1, '') for i in range(n)]

def _norm(s):
    return re.sub('[^a-z0-9/.$ ]', ' ', (s or '').lower())

def 自動判(reply, fx):
    r = (reply or '').strip()
    abst = fx['span'] is None
    ua = bool(re.search('\\b(UNKNOWN|AMBIGUOUS)\\b', r.upper()))
    if abst:
        return '對（正確保留）' if ua else '待覆核'
    if ua:
        return '錯（該答卻保留）'
    nums = re.findall('\\d+(?:\\.\\d+)?(?:/\\d+)?', fx['example_reply'])
    words = [w for w in _norm(fx['example_reply']).split() if len(w) > 3]
    if nums and all((n in r for n in nums)):
        return '對'
    if not nums and words and all((w in _norm(r) for w in words)):
        return '對'
    return '待覆核'

def cmd_判():
    fx = json.loads(FIX.read_text(encoding='utf-8'))
    rv = json.loads(REVIEW.read_text(encoding='utf-8')) if REVIEW.exists() else {}
    a25 = json.loads((H / OUTNAME.format('A25')).read_text(encoding='utf-8'))
    a27 = json.loads((H / OUTNAME.format('A27')).read_text(encoding='utf-8'))
    p27 = json.loads((J / PACK['A27']).read_text(encoding='utf-8'))
    by_prob = {}
    for f in fx:
        by_prob.setdefault(f['question']['problem'], []).append(f)
    rows = []
    for rec, f in zip(a25['回覆'], fx):
        assert rec['id'] == f['id']
        a = 自動判(rec['短答'], f)
        rows.append({'id': f['id'], 'problem': f['question']['problem'], '問': f['question']['question'], '控制回覆': f['example_reply'], '該保留': f['span'] is None, 'A25短答': rec['短答'], 'A25判': rv.get(f"A25:{f['id']}", a)})
    i = 0
    for rec, p in zip(a27['回覆'], p27):
        qs = by_prob.get(p['problem'], [])
        n = len(re.findall('^\\d+:', p['prompt'], re.M))
        parts = _a27_split(rec['短答'], n)
        for k, f in enumerate(qs[:n]):
            row = next((x for x in rows if x['id'] == f['id']))
            row['A27短答'] = parts[k] if k < len(parts) else ''
            row['A27判'] = rv.get(f"A27:{f['id']}", 自動判(row['A27短答'], f))
            i += 1
    a36 = json.loads((H / OUTNAME.format('A36')).read_text(encoding='utf-8'))
    r36 = [{'id': x['id'], '短答': x['短答'], '判': rv.get(f"A36:{x['id']}", '待覆核')} for x in a36['回覆']]

    def tally(key):
        c = {}
        for x in rows:
            v = x.get(key, '沒對位')
            k = '對' if v.startswith('對') else '錯' if v.startswith('錯') else v
            c[k] = c.get(k, 0) + 1
        return c
    out = {'A25（一題一問，20 次呼叫）': tally('A25判'), 'A27（同篇多問，10 次呼叫）': tally('A27判'), 'A36（13 題，無控制答案，人工覆核）': {k: sum((1 for x in r36 if x['判'].startswith(k))) for k in ('對', '錯', '待覆核')}, '可映射': '短答對＝能對到 fixtures 的 proposal 欄位（target）；保留題（UNKNOWN／AMBIGUOUS）不映射', '用量': {n: {'呼叫數': d['呼叫數'], 'GPU秒': d['GPU秒'], '輸入token估計': sum((x['token估計']['輸入'] for x in d['回覆']))} for n, d in (('A25', a25), ('A27', a27), ('A36', a36))}, '逐題': rows, 'A36逐題': r36}
    p = REVIEW.parent / 'result_閱讀測驗.json'
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if '逐題' not in k}, ensure_ascii=False))
    for x in rows:
        if '待覆核' in x['A25判'] + x.get('A27判', ''):
            print('待覆核', x['id'], '|', x['問'], '| 控制:', x['控制回覆'], '| A25:', x['A25短答'][:80], '| A27:', x.get('A27短答', '')[:80])
    for x in r36:
        if x['判'] == '待覆核':
            print('A36待覆核', x['id'], '|', x['短答'][:120])
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'讀': cmd_讀, '判': cmd_判}[sys.argv[1]]()
