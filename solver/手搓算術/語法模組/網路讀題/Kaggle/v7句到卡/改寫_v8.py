# -*- coding: utf-8 -*-
import argparse, json, re, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ai-call')
sys.path.insert(0, '__internal__/三方討論')
import 標記_v8 as M
import 免費AI池 as pool
import 隱私篩
快取 = HERE / '改寫快取.jsonl'
規則 = 'You rewrite "fact cards" for ONE sentence of a math word problem. Rules:\n1. Write only facts this sentence itself states. DELETE inference lines (quantities computed from other sentences, totals the sentence never states).\n   "gives one X to each of the N students" -> keep have(..., student, N, -) and write each(student, X, 1).\n2. Questions: ask(...) names ONLY the target quantity, never arithmetic. Good: ask(have(barbara, year, ?, later)). Bad: ask(add(have(a,..),have(b,..))).\n   If the sentence is a question and has no ask line, add one ask(...) line for its target.\n3. Proportions: "1/4 of those cards are uncommon" -> subset(card, uncommon, 1/4). "20% down payment" / "half the money" -> share(whole, part, fraction).\n   Never multiply out the whole from other sentences. A comparison between two named subjects ("one-third as long as Amber") stays as is.\n4. buy/bought/purchase -> buy(buyer, item, quantity, unit_price) with exactly 4 fields (unit price "-" if not stated); no extra have line.\n   paid/spent money -> cost(subject, item, amount). price(item, amount, per_unit) only for a stated unit price of an item.\n5. Change nothing else: keep names, units, time tags and all other lines exactly. Every number you write must appear in the sentence\n   (each(...,1) is fine); do not drop any number of the sentence that the old cards used.\n6. Allowed new predicates: buy, cost, subset, share, each, ask. Do not invent others. Comparisons with another quantity named in this\n   sentence (doubled, twice, more than, as many as) are NOT inference: keep those lines unchanged.\nExamples (old -> new):\n- "He gave a cupcake to each of the 18 students in Ms. Delmont\'s class."\n  ["have(ms. delmont\'s class, student, 18, -)", "give(quinton, student, cupcake, mul(count(cupcake), have(ms. delmont\'s class, student, ?, -)))"]\n  -> ["have(ms. delmont\'s class, student, 18, -)", "each(student, cupcake, 1)"]\n- "Each pack has 20 cards and 1/4 of those cards are uncommon."\n  ["rate(-, card, 20, pack)", "have(john, uncommon card, mul(1/4, have(john, pack, ?, -), rate(-, card, ?, pack)), -)"]\n  -> ["rate(-, card, 20, pack)", "subset(card, uncommon, 1/4)"]\n- "John buys 10 packs of magic cards." ["have(john, pack, 10, -)"] -> ["buy(john, pack, 10, -)"]\n- "He paid $5 for it at the store." ["price(dvd, 5, store)"] -> ["cost(mike, dvd, 5)"]\n- "How old is Barbara going to be when Mike is 24 years old?" ["have(mike, year, 24, later)", "ask(add(have(barbara, year, ?, now), sub(have(mike, year, ?, later), have(mike, year, ?, now))))"]\n  -> ["have(mike, year, 24, later)", "ask(have(barbara, year, ?, later))"]\nReturn ONLY a JSON list: [{"id": "...", "cards": ["line", ...]}, ...] — one object per item, same ids.'

def 讀快取():
    d = {}
    if 快取.exists():
        for l in 快取.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                d[x['key']] = x
    return d

def 問(text):
    for name, model in (('groq', None), ('nvidia', None), ('cerebras', None)):
        try:
            return (pool.ask(name, text, model=model, max_tokens=3000, timeout=120, no_think=name == 'nvidia'), name)
        except Exception as e:
            print('  ', name, '失敗', str(e)[:120], flush=True)
            time.sleep(3)
    return (None, None)

def 解(t):
    m = re.search('\\[.*\\]', t or '', re.S)
    try:
        return {str(x['id']): x['cards'] for x in json.loads(m.group(0))} if m else {}
    except Exception:
        return {}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--組', default='v2,dev,train')
    ap.add_argument('--上限', type=int, default=0)
    ap.add_argument('--批', type=int, default=8)
    a = ap.parse_args()
    已 = 讀快取()
    組 = M.組們()
    待 = []
    for g in a.組.split(','):
        for k, 題, 句, cards in 組[g]:
            f = M.旗(句, cards)
            if f and f'{g}|{k}' not in 已:
                待.append((f'{g}|{k}', 題, 句, M.行們(cards), sorted(f)))
    if a.上限:
        待 = 待[:a.上限]
    print('待改寫', len(待), flush=True)
    n_ok = n_bad = 擋 = 0
    with open(快取, 'a', encoding='utf-8') as w:
        for i in range(0, len(待), a.批):
            批 = 待[i:i + a.批]
            items = [{'id': str(j), 'problem': 題[:1500], 'sentence': 句, 'old_cards': cards, 'flags': f} for j, (k, 題, 句, cards, f) in enumerate(批)]
            text = 規則 + '\n\nItems:\n' + json.dumps(items, ensure_ascii=False)
            ok, text2, why = 隱私篩.check(text, max_len=20000)
            if not ok:
                擋 += len(批)
                print('  隱私篩擋下', why, flush=True)
                continue
            t, who = 問(text2)
            got = 解(t)
            for j, (k, 題, 句, cards, f) in enumerate(批):
                if str(j) in got and isinstance(got[str(j)], list):
                    w.write(json.dumps({'key': k, '新卡': [str(x) for x in got[str(j)]], '舊卡': cards, '旗': f, '模型': who}, ensure_ascii=False) + '\n')
                    n_ok += 1
                else:
                    n_bad += 1
            w.flush()
            print(f'{i + len(批)}/{len(待)} ok {n_ok} 缺 {n_bad} 擋 {擋} ({who})', flush=True)
if __name__ == '__main__':
    main()
