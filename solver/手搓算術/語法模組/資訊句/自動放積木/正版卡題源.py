# -*- coding: utf-8 -*-
import argparse
import importlib.util
import json
import random
import re
import sys
import time
from collections import Counter, OrderedDict
from pathlib import Path
HERE = Path(__file__).resolve().parent
INFO = HERE.parent
MOD = INFO.parent
OUT = HERE / '正版卡題源_輸出'
GOLDCARDS = MOD / '正版卡' / '正版卡_共用.jsonl'
VERIFY_PY = MOD / '讀題統合v2_視窗Claude' / '正版卡_驗卡.py'
CFG = '+分層核心_寬'
SNAP = OUT / '缺口快照_正版卡.json'
LIST = OUT / '缺口清單_正版卡.json'
SRC_NAME = '正版卡'
for p in (MOD, INFO, HERE, INFO / '程式腦補缺'):
    sys.path.insert(0, str(p))
ST = {}

def setup():
    from 積木架構 import 回歸 as RG
    cfg = RG.解設定(CFG)
    S, st = RG._裝掃描器(cfg, None)
    spec = importlib.util.spec_from_file_location('驗卡', str(VERIFY_PY))
    V = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(V)
    ST.update(S=S, st=st, V=V, K=V.K, G=S.G)
    import 自動放積木 as A
    import 重試受影響題 as RT
    import 範圍守門
    ST.update(A=A, RT=RT, 守門=範圍守門)
    OUT.mkdir(exist_ok=True)
    A.ISO = OUT / '隔離區'
    A.CHECK = OUT / '驗收'
    RT.DEFAULT_SNAP = SNAP
    ST['GOLD'] = {k: str(v) for k, v in ST['V'].gold.items()}
    ST['G'].R.load_gold = lambda name: ST['GOLD']
    orig = ST['G'].run_problem

    def run_problem(src, pid, sents, reads):
        if src != SRC_NAME:
            return orig(src, pid, sents, reads)
        _, reply = reads[0]
        if st.get('合'):
            st['合'].目前題 = pid
        r = ST['K'].判一讀(sents, reply_to_lines(sents, reply))
        ok = r['status'] == 'ok'
        fin = {'status': r['status'], 'value': str(r['value']) if ok else None}
        x = {'拒答原因': r.get('拒答原因'), '資訊句': r['lines'], '讀': '卡'}
        return (fin, None if ok else x, [{'status': r['status'], 'value': fin['value'], '資訊句': r['lines'], '讀': '卡'}])
    ST['G'].run_problem = run_problem
    ST['SRC'] = gold_sources()
    A._SRC = ST['SRC']

def card_to_reply(lines):
    rows = []
    for x in lines:
        x = re.sub('\\s*"[^"]*"\\s*(?=#\\d+\\s*$)', ' ', x).strip()
        m = re.match('(.*?)\\s*#(\\d+)\\s*$', x)
        rows.append((int(m.group(2)), m.group(1).strip()) if m else (0, x))
    rows.sort(key=lambda t: t[0])
    return '\n'.join((f'#{n}: {b}' for n, b in rows))

def reply_to_lines(sents, reply):
    out = []
    for x in ST['G'].R.last_attempt(reply):
        m = ST['G'].R.LINE_RE.match(x)
        if not m:
            continue
        n, body = (int(m.group(1)), m.group(2).strip())
        out.append(ST['V'].補引號(sents, f'{body} #{n}' if n else body))
    return out

def gold_sources():
    P = ST['V'].P
    cards = OrderedDict()
    for l in GOLDCARDS.read_text(encoding='utf-8').splitlines():
        if l.strip():
            r = json.loads(l)
            cards[r['題號']] = r['卡']
    qs = {k: d['question'] for k, d in P.items()}
    src = []
    for pid, lines in cards.items():
        if pid not in P or not ST['守門'].可用(pid, qs.get(pid)):
            continue
        src.append((SRC_NAME, pid, P[pid]['sentences'], [('卡', card_to_reply(lines))]))
    return src

def make_snapshot():
    S, K = (ST['S'], ST['K'])
    P = OrderedDict()
    cnt = Counter()
    for src, pid, sents, reads in ST['SRC']:
        if ST['st'].get('合'):
            ST['st']['合'].目前題 = pid
        r = K.判一讀(sents, reply_to_lines(sents, reads[0][1]))
        g = ST['GOLD'].get(pid)
        key = f'{src}|{pid}'
        rec = {'來源': src, '題號': pid, 'final': r['status'], '值': str(r['value']) if r['status'] == 'ok' else None, '讀': [{'讀': '卡', 'status': r['status']}]}
        if r['status'] == 'ok':
            cnt['對' if K.同(r['value'], g) else '錯'] += 1
            rec['對錯'] = '對' if K.同(r['value'], g) else '錯'
        else:
            cnt['拒'] += 1
            sig = S.gap_info(r, sents)
            rec.update({'拒答類': None, '拒答原因': (r.get('拒答原因') or '')[:300], '讀法': '卡', '簽名': [{'簽名': k, '層': v[0], '句號': v[1].get('句號'), '原文': (v[1].get('原文') or '')[:240], '缺什麼': (v[1].get('缺什麼') or '')[:240]} for k, v in sig.items()], '資訊句': r['lines'][:40]})
            if not rec['簽名']:
                rec['簽名'] = [{'簽名': '未歸類:' + (r.get('拒答原因') or '?')[:24], '層': '核心', '句號': None, '原文': '', '缺什麼': r.get('拒答原因')}]
        P[key] = rec
    doc = {'作者': 'Claude子代理-組合2', '題源': '正版卡', '設定': CFG, '題數': len(P), '統計': dict(cnt), '題': P}
    SNAP.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'快照：{len(P)} 題 {dict(cnt)}（程式腦＋{CFG}）')
    return doc

def make_list(doc):
    C = OrderedDict()
    for key, r in doc['題'].items():
        if r['final'] == 'ok':
            continue
        only = len(r['簽名']) == 1
        for s in r['簽名']:
            e = C.setdefault(s['簽名'], {'簽名': s['簽名'], '層': s['層'], '題數': 0, '只差這一個': 0, '題': [], '例': []})
            e['題數'] += 1
            e['只差這一個'] += only
            e['題'].append(r['題號'])
            e['例'].append({'題號': r['題號'], '句號': s['句號'], '原句': s['原文'], '缺什麼': s['缺什麼'], '拒答原因': r.get('拒答原因'), '只差這一個': only})
    rank = sorted(C.values(), key=lambda e: (-e['只差這一個'], -e['題數'], e['簽名']))
    for i, e in enumerate(rank, 1):
        e['名次'] = i
    LIST.write_text(json.dumps({'題源': '正版卡', '快照': SNAP.name, '類': rank}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"清單：拒答 {sum((1 for r in doc['題'].values() if r['final'] != 'ok'))} 題，簽名 {len(rank)} 種")
    for e in rank[:10]:
        print(f"  {e['名次']:>2} {e['層']:<4} 只差這一個 {e['只差這一個']:>2} 總 {e['題數']:>2} {e['簽名']}  {e['題'][:6]}")
    return rank

def cat_for(e):
    ex = []
    P = ST['V'].P
    for pid in e['題'][:3]:
        lines = card_to_reply(next((x for x in json.loads('[' + ','.join((l for l in GOLDCARDS.read_text(encoding='utf-8').splitlines() if l.strip())) + ']') if x['題號'] == pid))['卡']).splitlines()
        ask = next((re.sub('^#\\d+:\\s*ask\\(', '', x)[:-2] for x in lines if 'ask(' in x), '')
        qs = P[pid]['sentences']
        ex.append({'題': pid, '值': ST['GOLD'].get(pid), 'ask': ask, '問句': qs[-1], 'refusal': None})
    return {'缺的組合': e['簽名'], '世界元件': e['層'], '例': ex, '_e': e}

def problem_view(pid):
    snap = json.loads(SNAP.read_text(encoding='utf-8'))['題'][f'{SRC_NAME}|{pid}']
    sents = ST['V'].P[pid]['sentences']
    why = snap.get('拒答原因')
    return '\n'.join((f'  S{i}: {t}' for i, t in enumerate(sents, 1))) + '\n  current info lines (correct, human-written):\n' + '\n'.join(('    ' + x for x in [l for l in snap.get('資訊句') or []][:14])) + f'\n  solver refusal: {why}'

def prompt_for(cat, M):
    ex = []
    for e in cat['例']:
        ex.append(f"- {e['題']} (answer {e['值']}); a correct composition: ask({e['ask']})\n{problem_view(e['題'])}")
    good = M.examples_cards()
    return M.SPEC + '\nTwo accepted example cards:\n' + '\n'.join(good) + f"\n\nMissing capability to cover (refusal signature): {cat['缺的組合']} (layer: {cat.get('世界元件')}).\nThe info lines below are already CORRECT (hand-verified); the solver still refuses, so the card should rewrite/normalise the matching sentences' lines (or the ask line) into a form the solver accepts, without changing the meaning.\nDevelopment problems that need it:\n" + '\n'.join(ex) + '\n\nWrite the card now (JSON only).'

def ask_model(prompt, k, M):
    for j in range(2):
        try:
            return (f'openrouter:{M.OR_MODEL}', M.ask_or(prompt))
        except Exception as e:
            print(f'  openrouter 失敗：{type(e).__name__} {str(e)[:120]}', flush=True)
            time.sleep(random.uniform(8, 15))
    sys.path.insert(0, '__internal__/ai-call')
    import 免費AI池 as pool
    for j in range(3):
        model = M.NIM[(k + j) % 3]
        try:
            return (model, pool.ask('nvidia', prompt, model=model, max_tokens=2500, timeout=240))
        except Exception as e:
            print(f'  {model} 失敗：{type(e).__name__} {str(e)[:120]}', flush=True)
            time.sleep(random.uniform(10, 20))
    return (None, '')

def write_cards(rank, top):
    import 模型寫卡 as M
    sys.path.insert(0, '__internal__/團隊系統')
    try:
        import 團隊參數
        rounds = int(團隊參數.get('模型寫卡_回合', 3))
    except Exception:
        rounds = 3
    A = ST['A']
    rd = OUT / '模型回覆'
    cd = OUT / '卡_模型'
    rd.mkdir(exist_ok=True)
    cd.mkdir(exist_ok=True)
    recs = []
    for k, e in enumerate(rank[:top], 1):
        cat = cat_for(e)
        base = prompt_for(cat, M)
        prompt, hist = (base, [])
        for r in range(1, rounds + 1):
            time.sleep(random.uniform(2, 4))
            model, t = ask_model(prompt, k + r, M)
            (rd / f'{k:02d}_r{r}.txt').write_text(f'{model}\n{t}', encoding='utf-8')
            card = M.parse_card(t or '')
            if not card or not isinstance(card, dict):
                rec = {'判': '退件', '退件原因': ['沒寫出可解析的 JSON' if model else '模型都沒回（429／逾時）'], '放到': None}
                readable = False
            else:
                readable = True
                card['id'] = f'GOLD-{k:02d}-r{r}'
                src0 = card.get('來源') if isinstance(card.get('來源'), dict) else {}
                card['來源'] = {'誰': f'{model}', '依據': str(src0.get('依據', ''))[:200], '缺口': e['簽名'], '回合': r}
                card['缺口簽名'] = e['簽名']
                p = cd / f'{k:02d}_r{r}.json'
                p.write_text(json.dumps(card, ensure_ascii=False, indent=1), encoding='utf-8')
                try:
                    rec, _ = A.intake(p)
                except Exception as ex:
                    rec = {'判': '退件', '退件原因': [f'驗收例外：{type(ex).__name__}: {str(ex)[:150]}'], '放到': None}
            st = rec.get('統計') or {}
            row = {'回合': r, '模型': model, '可讀': readable, '放到': rec.get('放到'), '判': rec['判'], '退件原因': rec.get('退件原因'), '統計': {x: st.get(x) for x in ('受影響', '其中觸發', '救題', '新錯', '改壞', '對變拒', '淨效益', '變形')} if st else None, '卡': card if readable else None, '例': rec.get('例')}
            hist.append(row)
            print(f"{k} r{r} {model} 可讀={readable} 放到={rec.get('放到')} {rec['判']} {'；'.join(rec.get('退件原因') or [])[:150]} {row['統計']}", flush=True)
            if rec['判'] == '可轉正':
                break
            prompt = base + M.feedback(cat, t, rec, None)
        recs.append({'名次': k, '缺口': e['簽名'], '題數': e['題數'], '題': e['題'], '回合': hist})
    ok = [(x['缺口'], h['卡']['id'], h['統計']) for x in recs for h in x['回合'] if h['判'] == '可轉正']
    summ = {'缺口前幾類': [(x['缺口'], x['題數']) for x in recs], '寫了幾張卡': sum((h['可讀'] for x in recs for h in x['回合'])), '送出': sum((1 for x in recs for h in x['回合'])), '會轉正': ok, '救回題數': sum(((h['統計'] or {}).get('救題', 0) for x in recs for h in x['回合'] if h['判'] == '可轉正')), '新錯題數': sum(((h['統計'] or {}).get('新錯', 0) for x in recs for h in x['回合'] if h['判'] == '可轉正')), '未promote': True}
    (OUT / 'result_正版卡題源.json').write_text(json.dumps({'摘要': summ, '卡': recs}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(summ, ensure_ascii=False, default=str))
    return summ

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('動作', choices=['缺口', '寫卡', '全部'])
    ap.add_argument('--前', type=int, default=3)
    a = ap.parse_args()
    setup()
    doc = make_snapshot()
    rank = make_list(doc)
    if a.動作 in ('寫卡', '全部'):
        write_cards(rank, a.前)
if __name__ == '__main__':
    main()
