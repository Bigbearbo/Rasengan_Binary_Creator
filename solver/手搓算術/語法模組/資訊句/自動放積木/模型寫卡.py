# -*- coding: utf-8 -*-
import argparse
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 自動放積木 as A
HELPER = HERE.parent.parent / '補積木小助手' / '建議卡.json'
OUT = HERE / '卡_模型'
RAW = HERE / '模型回覆'
NIM = ['nvidia/nemotron-3.5-lightning-30b-a3b', 'z-ai/glm-5.3-flash', 'moonshotai/kimi-k3.1-pro']
SPEC = 'You write ONE rule card (JSON) that teaches a rule-based math-word-problem solver a missing composition.\nThe solver reads each sentence #n into "info lines" (a small whitelisted language), e.g.\n  #2: rate(-, pouch, 6, pack).      #3: have(roger, member, 13, start).      #4: ask(div(have(pool, gallon, ?), rate(-, gallon, ?, trip))).\nAllowed concept names ONLY: have, change, transfer, differ, times, partof, share, pergroup, rate, price, buy, convert, split, repeat,\ngoal, worth, area, each, ref, ask, add, sub, mul, div  (no Python, no other functions such as ceil/round/max).\nArgument order: have(owner, item, value, time) ; rate(owner, numerator_unit, value, denominator_unit) ; price(item, value, per_item) ;\nbuy(buyer, item, count, price(...)) ; differ(target, base, item, diff) ; times(target, base, item, factor) ; \'?\' = unknown.\n\nA card can do one or both of:\n (A) "句": list of sentence rules {"式": Python regex (case-insensitive, named groups), "槽": {group: 名|名全|物|數|倍}, "動作": [line templates with {group}], "模式": "補" (optional: keep old lines and add)}\n     -> the matched sentence\'s info lines are REPLACED by the filled templates.\n (B) "問": question rule {"式": regex on the question sentence, "槽": {...}, "動作": "ask(...)"} -> replaces the question\'s lines.\n or "綁定": {"問句式": regex, "速率": {"至少": 2}, "合併": "add"|"sub", "問": "ask(div({目標}, {合併率}))"} -> combines existing rate lines with the\n     same units from different owners ({合併率}) and the single have-line whose item is the rate numerator ({目標}).\n Optional "反式": [regex,...] : if any sentence matches, the card does not fire.\nSlot kinds: 名 = first word of a name lower-cased; 名全 = whole name lower-cased; 物 = noun singularized; 數 = number (digits or words); 倍 = twice->2, half->1/2, three times->3.\nKeep regexes general (any names / numbers / items), not tied to one problem. Output ONLY the JSON object, no prose.\nFields: {"id": "...", "類型": "句型→動作" or "世界規則組合", "來源": {"誰": "<your model>", "依據": "<one line: the rule in words>"}, "缺口簽名": "", "內容": {...}}\n'

def examples_cards():
    out = []
    for f in ('b1_A51付錢找零.json', 'a2_合併速率.json'):
        c = json.loads((A.CARDS / f).read_text(encoding='utf-8'))
        out.append(json.dumps(c, ensure_ascii=False))
    return out

def problem_view(pid, SRC):
    for s, p, sents, reads in SRC:
        if p == pid:
            lines = [x for x in A.G.R.last_attempt(reads[0][1]) if A.G.R.LINE_RE.match(x)]
            return '\n'.join((f'  S{i}: {t}' for i, t in enumerate(sents, 1))) + '\n  current info lines:\n' + '\n'.join(('    ' + x for x in lines[:14]))
    return None

def prompt_for(cat, SRC):
    ex = []
    for e in cat['例'][:3]:
        v = problem_view(e['題'], SRC)
        if v:
            ex.append(f"- {e['題']} (answer {e['值']}); a correct composition: ask({e['ask']})\n{v}")
    good = examples_cards()
    return SPEC + '\nTwo accepted example cards:\n' + '\n'.join(good) + f"\n\nMissing composition to cover: {cat['缺的組合']} (world part: {cat.get('世界元件')}).\n" + 'Development problems that need it:\n' + '\n'.join(ex) + '\n\nWrite the card now (JSON only).'

def parse_card(t):
    t = re.sub('<think>.*?</think>', '', t, flags=re.S)
    m = re.search('```(?:json)?\\s*(\\{.*\\})\\s*```', t, re.S) or re.search('(\\{.*\\})', t, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(1), strict=False)
    except Exception:
        return None
PROV = {'nim連續429': 0, '改用': None}
OR_MODEL = 'nvidia/nemotron-3-ultra-550b-a55b:free'

def ask_or(prompt):
    sys.path.insert(0, '__internal__/openrouter-worker')
    import worker
    rec, _ = worker.run({'messages': [{'role': 'user', 'content': prompt}], 'max_tokens': 2500, 'model': OR_MODEL, 'data_classification': 'public_or_synthetic'})
    if not rec.get('success'):
        raise RuntimeError(str(rec.get('error'))[:200])
    ch = (rec.get('response') or {}).get('choices') or [{}]
    return (ch[0].get('message') or {}).get('content') or ''

def ask(prompt, k):
    sys.path.insert(0, '__internal__/ai-call')
    import 免費AI池 as pool
    for j in range(6):
        if PROV['改用'] == 'openrouter':
            try:
                return (f'openrouter:{OR_MODEL}', ask_or(prompt))
            except Exception as e:
                print(f'  openrouter 失敗：{type(e).__name__} {str(e)[:120]}', flush=True)
                time.sleep(random.uniform(20, 40))
                continue
        model = NIM[(k + j) % 3]
        try:
            t = pool.ask('nvidia', prompt, model=model, max_tokens=2500, timeout=240)
            PROV['nim連續429'] = 0
            return (model, t)
        except Exception as e:
            print(f'  {model} 失敗：{type(e).__name__} {str(e)[:120]}', flush=True)
            if getattr(e, 'code', None) == 429:
                PROV['nim連續429'] += 1
                if PROV['nim連續429'] >= 3:
                    PROV['改用'] = 'openrouter'
                    print('  NIM 連續 3 次 429 → 改 OpenRouter 免費模型', flush=True)
            time.sleep(random.uniform(15, 35))
    return (None, '')

def feedback(cat, prev_text, rec, SRC):
    lines = ['\n\nYour previous card was REJECTED by the verifier. Previous output:\n' + (prev_text or '(nothing parsable)')[:2500], '\nRejection reasons:']
    lines += [f'- {x}' for x in rec.get('退件原因') or ['(JSON could not be parsed: output ONE valid JSON object, all strings closed)']]
    for r in (rec.get('反例') or [])[:3]:
        lines.append(f"Counterexample {r.get('鍵')}: text: {r.get('原文', '')[:250]}\n  your card produced value {r.get('後值')} (gold {r.get('標答')}); info lines after your card: {(r.get('後資訊句') or [])[:5]}; refusal: {r.get('後拒答')}")
    qs = [e['問句'] for e in cat['例'][:3]]
    lines.append('Your regexes MUST match sentences like these (questions of the target problems): ' + json.dumps(qs, ensure_ascii=False))
    lines.append('Fix the card. Keep regexes general but make sure they actually match. Output ONLY the corrected JSON object.')
    return '\n'.join(lines)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--前', type=int, default=10)
    a = ap.parse_args()
    sys.path.insert(0, '__internal__/團隊系統')
    import 團隊參數
    rounds = int(團隊參數.get('模型寫卡_回合', 3))
    A.G.load_brain('HEAD')
    SRC = A.all_sources()
    cats = json.loads(HELPER.read_text(encoding='utf-8'))['缺積木卡'][:a.前]
    od, rd = (OUT / '回合版', RAW / '回合版')
    od.mkdir(parents=True, exist_ok=True)
    rd.mkdir(parents=True, exist_ok=True)
    recs = []
    for k, cat in enumerate(cats, 1):
        base = prompt_for(cat, SRC)
        prompt, hist = (base, [])
        for r in range(1, rounds + 1):
            time.sleep(random.uniform(3.5, 7))
            model, t = ask(prompt, k + r)
            (rd / f'{k:02d}_r{r}.txt').write_text(f'{model}\n{t}', encoding='utf-8')
            card = parse_card(t or '')
            if not card or not isinstance(card, dict):
                rec = {'判': '退件', '退件原因': ['沒寫出可解析的 JSON' if model else '模型都沒回（429／逾時）'], '放到': None}
                readable = False
            else:
                readable = True
                card['id'] = f'K340M-{k:02d}-r{r}'
                src0 = card.get('來源') if isinstance(card.get('來源'), dict) else {}
                card['來源'] = {'誰': f'{model}', '依據': str(src0.get('依據', ''))[:200], '缺積木卡': cat['缺的組合'], '回合': r}
                p = od / f'{k:02d}_r{r}.json'
                p.write_text(json.dumps(card, ensure_ascii=False, indent=1), encoding='utf-8')
                try:
                    rec, _ = A.intake(p)
                except Exception as e:
                    rec = {'判': '退件', '退件原因': [f'驗收例外：{type(e).__name__}: {str(e)[:150]}'], '放到': None}
            st = rec.get('統計') or {}
            row = {'回合': r, '模型': model, '可讀': readable, '放到': rec.get('放到'), '判': rec['判'], '退件原因': rec.get('退件原因'), '統計': {x: st.get(x) for x in ('受影響', '救題', '新錯', '改壞', '對變拒', '淨效益', '變形')} if st else None, '卡': card if readable else None}
            hist.append(row)
            print(f"{k} r{r} {model} 可讀={readable} 放到={rec.get('放到')} {rec['判']} {'；'.join(rec.get('退件原因') or [])[:150]}", flush=True)
            if rec['判'] == '可轉正':
                break
            prompt = base + feedback(cat, t, rec, SRC)
        recs.append({'名次': k, '缺的組合': cat['缺的組合'], '回合': hist})
    per = []
    for r in range(1, rounds + 1):
        rows = [h for x in recs for h in x['回合'] if h['回合'] == r]
        why = Counter((re.split('[ ：:（(0-9]', w, 1)[0][:16] for h in rows for w in h['退件原因'] or [] if h['判'] != '可轉正'))
        per.append({'回合': r, '送出': len(rows), '可讀': sum((h['可讀'] for h in rows)), '放對層': sum((1 for h in rows if h['放到'])), '可轉正': sum((h['判'] == '可轉正' for h in rows)), '退件原因': dict(why)})
    summ = {'回合上限': rounds, '每回合': per, '最後可轉正': sum((any((h['判'] == '可轉正' for h in x['回合'])) for x in recs)), '改用OpenRouter': PROV['改用'] == 'openrouter'}
    (HERE / 'result_模型寫卡_回合.json').write_text(json.dumps({'作者': A.WHO, '時間': time.strftime('%Y-%m-%d %H:%M'), '摘要': summ, '卡': recs}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(summ, ensure_ascii=False))
if __name__ == '__main__':
    main()
