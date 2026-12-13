# -*- coding: utf-8 -*-
import sys, os, json
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import 經驗庫 as E
說明 = 'You convert a math word problem into "information sentences". Do NOT solve it. Output only the lines.\n\nFormat: one fact per line, each line ends with the quoted source sentence and its number:\n  have(owner, thing, value, -). "source sentence" #n\nConcepts (use only these):\n  have(owner, thing, value, -)        owner has that many things. Use `start` / `now` instead of `-` only when the amount changes over time.\n  change(owner, thing, +/-value, -)   the amount goes up or down (after a have(..., start)).\n  rate(owner_or_-, thing, value, per_unit)    value things per one per_unit (e.g. rate(-, page, 80, book)).\n  price(thing, value, unit)           money for one unit.\n  ratio([a, b], [3, 4], thing)        a:b = 3:4.\n  equation(left, right)               when a relation cannot be written as one have(...).\n  ask(expression).                    exactly one, for the question.\nValues can be expressions: add(a, b, ...), sub(a, b), mul(a, b), div(a, b), and references to other facts written with `?`:\n  have(owner, thing, ?, -)   rate(owner, thing, ?, unit)   price(thing, ?, unit)\nRules: percentages as 20/100; fractions as 1/3; skip sentences that give no quantity; ignore where/why details;\nevery number you write must come from the text (or be common knowledge like 12 months in a year).\n\nExample:\nProblem:\n#1 Sam has 12 boxes.\n#2 Each box holds 8 pens, and he gives away a quarter of all the pens.\n#3 How many pens does he have left?\nOutput:\nhave(sam, box, 12, -). "Sam has 12 boxes." #1\nrate(-, pen, 8, box). "Each box holds 8 pens, and he gives away a quarter of all the pens." #2\nhave(sam, pen, mul(have(sam, box, ?, -), rate(-, pen, ?, box)), -). "Each box holds 8 pens, and he gives away a quarter of all the pens." #2\nask(mul(sub(1, 1/4), have(sam, pen, ?, -))). "How many pens does he have left?" #3\n'

def main(G, out, zp):
    G = Path(G)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    庫 = E.建(E.讀卡檔(G / '正版卡' / '正版卡_共用.jsonl'))
    題 = E.讀卡檔(G / '讀題統合v2_視窗Claude' / '盲寫25' / '正版卡_視窗Claude_盲寫25.jsonl')
    import zipfile
    全 = {d['id']: d['sentences'] for d in (json.loads(l) for l in zipfile.ZipFile(zp).open('problems.jsonl'))}
    rows = []
    for x in 題:
        句 = dict(enumerate(全[x['題號']], 1))
        prob = '\n'.join((f'#{n} {s}' for n, s in sorted(句.items())))
        rows.append({'key': f"{x['題號']}|無經驗", 'id': x['題號'], '臂': '無經驗', 'max_tokens': 500, 'prompt': 說明 + '\nProblem:\n' + prob + '\nOutput:\n'})
        ex, seen = ([], set())
        for n, s in sorted(句.items()):
            if s.strip().endswith('?') and len(句) > 1 and (n != max(句)):
                continue
            for r in 庫.查(s, k=1):
                if r['分'] >= 0.2 and r['原句'] not in seen:
                    seen.add(r['原句'])
                    ex.append('Sentence: ' + r['原句'] + '\n' + '\n'.join((f'''{l}. "{r['原句']}" #k''' for l in r['讀法'])))
        hint = '\nSimilar sentences that were read correctly before (for the notation only; do not copy their numbers):\n\n' + '\n\n'.join(ex[:6]) + '\n' if ex else ''
        rows.append({'key': f"{x['題號']}|有經驗", 'id': x['題號'], '臂': '有經驗', 'max_tokens': 500, 'prompt': 說明 + hint + '\nProblem:\n' + prob + '\nOutput:\n', '附例數': len(ex[:6])})
    (out / '讀題包_盲寫25.jsonl').write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in rows)), encoding='utf-8')
    print('列', len(rows), '有附例的題', sum((1 for r in rows if r.get('附例數'))))
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
