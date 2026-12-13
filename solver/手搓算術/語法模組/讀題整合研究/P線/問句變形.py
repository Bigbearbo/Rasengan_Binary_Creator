# -*- coding: utf-8 -*-
import json, random, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parents[1]
sys.path.insert(0, str(G))
sys.path.insert(0, str(HERE))
import 問句規則 as QR
名們 = ['Zoya', 'Priya', 'Omar', 'Lena', 'Mateo', 'Ingrid', 'Tobias', 'Nadia']
物們 = [('marbles', 'marble'), ('stickers', 'sticker'), ('rulers', 'ruler'), ('candles', 'candle'), ('cookies', 'cookie')]
合成 = [('How many cups of lemonade did Hazel make?', 'hazel', 'cup of lemonade', '-'), ('How many cups of lemonade did Zoya make?', 'zoya', 'cup of lemonade', '-'), ('How many bags of rice did Omar make?', 'omar', 'bag of rice', '-'), ('How many marbles does Priya have left?', 'priya', 'marble', 'left'), ('How many marbles does Priya have remaining?', 'priya', 'marble', 'left'), ('How many stickers are left for Lena?', 'lena', 'sticker', 'left'), ('How many eggs did Trevor have left?', 'trevor', 'egg', 'left'), ("How many women work at Sarah's company?", 'sarah', 'woman', '-'), ("How many women work at Ingrid's company?", 'ingrid', 'woman', '-'), ("What is Madeline's score?", 'madeline', 'score', '-'), ("What is Tobias's score?", 'tobias', 'score', '-'), ("How many of Dennis's rocks are left?", 'dennis', 'rock', 'left'), ("How many of Nadia's rocks are left?", 'nadia', 'rock', 'left'), ('How many nail polishes does Karen and Heidi have together?', 'karen and heidi', 'nail polish', '-'), ('How many marbles did Mateo have at first?', 'mateo', 'marble', 'start'), ('How much money does Penny have left?', 'penny', 'usd', 'left'), ('How many pets does he have left?', '-', 'pet', 'left'), ('How many pets does she have left?', '-', 'pet', 'left'), ('How many pregnant female cows does Terez have?', 'terez', 'cow', '-')]
反例 = ['Find the answer.', 'What time is it?', 'Is Hazel happy?']

def 判(q, 期):
    r = QR.讀(q)
    if r is None:
        return (False, r)
    主, 物, 時 = r
    ok = (期[0] == '-' and 主 == '-' or (期[0] != '-' and 期[0] == 主)) and 期[1].split()[-1] in 物 and (期[2] == 時)
    return (ok, r)

def main():
    out = {'合成': [], '反例': [], '老實卡變形': {}}
    ok = 0
    for q, *e in 合成:
        g, r = 判(q, e)
        ok += g
        out['合成'].append({'問句': q, '期望': e, '讀': r, '對': g})
    out['合成_對'] = f'{ok}/{len(合成)}'
    bad = 0
    for q in 反例:
        r = QR.讀(q)
        out['反例'].append({'問句': q, '讀': r})
        bad += r is not None
    out['反例_亂讀'] = bad
    import 問句量老實 as M
    D = M.載標準()
    rng = random.Random(1202)
    種 = []
    for x in D:
        try:
            r = QR.讀(x['問句'])
        except Exception:
            continue
        if r and r[0] != '-' and r[0].isalpha() and (r[0] == x['主'].lower()) and (x['主'].lower() in x['問句'].lower()):
            種.append((x, r))
    out['種子_人名題'] = len(種)
    n1 = ok1 = 0
    例 = []
    for x, r in 種:
        m = re.search('\\b' + re.escape(r[0].capitalize()) + '\\b', x['問句'])
        if not m:
            continue
        新 = rng.choice(名們)
        q2 = re.sub('\\b' + re.escape(r[0].capitalize()) + '\\b', 新, x['問句'])
        r2 = QR.讀(q2)
        n1 += 1
        g = bool(r2) and r2[0] == 新.lower() and (r2[1] == r[1]) and (r2[2] == r[2])
        ok1 += g
        if not g and len(例) < 5:
            例.append({'原': x['問句'], '換後': q2, '讀': r2, '原讀': r})
    out['老實卡變形']['換人名'] = {'試': n1, '仍對': ok1, '錯例': 例}
    n2 = ok2 = 0
    例 = []
    for x, r in 種:
        if not re.search('\\d', x['問句']):
            continue
        q2 = re.sub('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w])', lambda m: str(rng.choice([13, 17, 29, 31, 37, 41])), x['問句'])
        r2 = QR.讀(q2)
        n2 += 1
        g = r2 == r
        ok2 += g
        if not g and len(例) < 5:
            例.append({'原': x['問句'], '換後': q2, '讀': r2, '原讀': r})
    out['老實卡變形']['換數字'] = {'試': n2, '仍對': ok2, '錯例': 例}
    n3 = ok3 = 0
    例 = []
    for x, r in 種:
        頭 = r[1].split(' of ')[-1].split()[-1]
        m = re.search('\\b' + re.escape(頭) + '(?:s|es)?\\b', x['問句'], re.I)
        if not m or ' of ' in r[1]:
            continue
        新複, 新單 = rng.choice(物們)
        q2 = re.sub('\\b' + re.escape(頭) + '(?:s|es)?\\b', 新複, x['問句'], flags=re.I)
        r2 = QR.讀(q2)
        n3 += 1
        g = bool(r2) and r2[0] == r[0] and (r2[1].split()[-1] == 新單) and (r2[2] == r[2])
        ok3 += g
        if not g and len(例) < 5:
            例.append({'原': x['問句'], '換後': q2, '讀': r2, '原讀': r})
    out['老實卡變形']['換物'] = {'試': n3, '仍對': ok3, '錯例': 例}
    n4 = ok4 = 0
    for x, r in 種:
        m = re.search('\\b' + re.escape(r[0].capitalize()) + '\\b', x['問句'])
        if not m or "'" in x['問句'][m.end():m.end() + 2]:
            continue
        q2 = x['問句'][:m.start()] + 'he' + x['問句'][m.end():]
        r2 = QR.讀(q2)
        n4 += 1
        ok4 += r2 is None or r2[0] == '-'
    out['老實卡變形']['名字換he_不再讀出主'] = {'試': n4, '仍對': ok4}
    (HERE / 'result_問句變形.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k not in ('合成', '反例')}, ensure_ascii=False)[:1500])
    for x in out['合成']:
        if not x['對']:
            print('合成錯', x)
    print('反例', out['反例'])
if __name__ == '__main__':
    main()
