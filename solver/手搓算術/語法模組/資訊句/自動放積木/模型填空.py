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
import 模型寫卡 as W
A = W.A
SKEL = {'單率÷': {'說明': 'total amount ÷ one rate (how many packs / days / trips are needed)', '綁定': {'速率': {'至少': 1, '含無主體': True}, '合併': 'add', '問': 'ask(div({目標}, {合併率}))'}}, '合率÷': {'說明': 'total amount ÷ (rate A + rate B) (two people/machines working together)', '綁定': {'速率': {'至少': 2}, '合併': 'add', '問': 'ask(div({目標}, {合併率}))'}}, '淨率÷': {'說明': 'total amount ÷ (filling rate − leaking rate) (net rate)', '綁定': {'速率': {'至少': 2}, '合併': 'sub', '問': 'ask(div({目標}, {合併率}))'}}, '數×率': {'說明': 'count of units × amount per unit (groups × each, hours × pay per hour)', '綁定': {'速率': {'至少': 1, '含無主體': True}, '合併': 'add', '目標對': '分母', '問': 'ask(mul({目標}, {合併率}))'}}}
PICK = {'反向速率': '單率÷', '合併速率': '合率÷', 'sub(率,率)': '淨率÷', '乘積': '數×率', 'mul(率鏈,量)': '數×率', 'add(率鏈,率鏈)': '合率÷'}

def skeleton_for(name):
    for k, v in PICK.items():
        if name.startswith(k):
            return v
    return None

def build(rank, sk, fill, r):
    words = [w for w in fill.get('觸發詞') or [] if isinstance(w, str) and w.strip()][:4]
    anti = [w for w in fill.get('反式詞') or [] if isinstance(w, str) and w.strip()][:3]
    q = '^(?:how|what|calculate|find)\\b.*\\b(?:' + '|'.join((re.escape(w.strip().lower()) for w in words)) + ')' if words else ''
    b = dict(SKEL[sk]['綁定'], 問句式=q)
    c = {'綁定': b}
    if anti:
        c['反式'] = ['\\b' + re.escape(w.strip().lower()) for w in anti]
    return {'id': f'K340F-{rank:02d}-r{r}', '類型': '世界規則組合', '缺口簽名': '', '內容': c}

def prompt(cat, sk, SRC, fb=''):
    ex = []
    for e in cat['例'][:3]:
        v = W.problem_view(e['題'], SRC)
        if v:
            ex.append(f"- {e['題']}:\n{v}")
    return f"""A program already has the rule structure; you only fill two blanks. Output ONLY a JSON object:\n{{"觸發詞": ["1-4 short lowercase phrases that appear in the QUESTION sentence of problems needing this rule"], "反式詞": ["0-3 words that, if present anywhere, mean this rule must NOT be used"]}}\nRule: {SKEL[sk]['說明']}.\nMissing composition: {cat['缺的組合']}.\nPhrases are matched literally (case-insensitive) anywhere after the question word, so keep them short and common (e.g. "need", "take", "together"). Do not use words that appear in almost every question (how, many, much) as 反式詞.\nProblems needing it:\n""" + '\n'.join(ex) + fb

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--前', type=int, default=10)
    a = ap.parse_args()
    sys.path.insert(0, '__internal__/團隊系統')
    import 團隊參數
    rounds = int(團隊參數.get('模型寫卡_回合', 3))
    A.G.load_brain('HEAD')
    brain = A.G.brain_id('HEAD')
    SRC = A.all_sources()
    cats = json.loads(W.HELPER.read_text(encoding='utf-8'))['缺積木卡'][:a.前]
    od, rd = (W.OUT / '填空版', W.RAW / '填空版')
    od.mkdir(parents=True, exist_ok=True)
    rd.mkdir(parents=True, exist_ok=True)
    recs = []
    for k, cat in enumerate(cats, 1):
        sk = skeleton_for(cat['缺的組合'])
        if sk is None:
            recs.append({'名次': k, '缺的組合': cat['缺的組合'], '骨架': None, '回合': [], '判': '無骨架'})
            print(f"{k} {cat['缺的組合']}：無骨架（現有已驗積木沒有這種組合），不叫模型", flush=True)
            continue
        fb, hist = ('', [])
        for r in range(1, rounds + 1):
            time.sleep(random.uniform(3.5, 7))
            model, t = W.ask(prompt(cat, sk, SRC, fb), k + r)
            (rd / f'{k:02d}_r{r}.txt').write_text(f'{model}\n{t}', encoding='utf-8')
            fill = W.parse_card(t or '')
            readable = isinstance(fill, dict) and bool(fill.get('觸發詞'))
            card = None
            if not readable:
                rec = {'判': '退件', '退件原因': ['沒填出可解析的空（要 JSON：觸發詞 清單）'], '放到': None}
            else:
                card = build(k, sk, fill, r)
                card['來源'] = {'誰': model, '依據': f'骨架 {sk}＋模型填空', '缺積木卡': cat['缺的組合'], '回合': r}
                p = od / f'{k:02d}_r{r}.json'
                p.write_text(json.dumps(card, ensure_ascii=False, indent=1), encoding='utf-8')
                rec, _ = A.intake(p)
            st = rec.get('統計') or {}
            hist.append({'回合': r, '模型': model, '可讀': readable, '填': fill if readable else None, '放到': rec.get('放到'), '判': rec['判'], '退件原因': rec.get('退件原因'), '卡': card, '統計': {x: st.get(x) for x in ('受影響', 'HEAD已對', '救題', '新錯', '改壞', '對變拒', '淨效益', '變形')} if st else None})
            print(f"{k} r{r} {model} 可讀={readable} 填={(fill if readable else None)} 放到={rec.get('放到')} {rec['判']} {'；'.join(rec.get('退件原因') or [])[:140]}", flush=True)
            if rec['判'] == '可轉正':
                break
            bad = [x.get('原文', '')[:200] for x in (rec.get('反例') or [])[:3]]
            fb = f"\n\nYour previous blanks {(json.dumps(fill, ensure_ascii=False) if readable else '(unparsable)')} were REJECTED: " + '；'.join(rec.get('退件原因') or []) + (f'\nCounterexamples (rule fired wrongly): {bad}' if bad else '') + '\nQuestions that SHOULD match: ' + json.dumps([e['問句'] for e in cat['例'][:3]], ensure_ascii=False)
        recs.append({'名次': k, '缺的組合': cat['缺的組合'], '骨架': sk, '回合': hist})
    per = []
    for r in range(1, rounds + 1):
        rows = [h for x in recs for h in x['回合'] if h['回合'] == r]
        why = Counter((re.split('[ ：:（(0-9]', w, 1)[0][:16] for h in rows for w in h['退件原因'] or [] if h['判'] != '可轉正'))
        per.append({'回合': r, '送出': len(rows), '可讀': sum((h['可讀'] for h in rows)), '放對層': sum((1 for h in rows if h['放到'])), '可轉正': sum((h['判'] == '可轉正' for h in rows)), '退件原因': dict(why)})
    summ = {'程式腦': brain, '回合上限': rounds, '無骨架': [x['缺的組合'] for x in recs if x.get('判') == '無骨架'], '每回合': per, '最後可轉正': [x['回合'][-1]['卡']['id'] for x in recs if x['回合'] and x['回合'][-1]['判'] == '可轉正'], '改用OpenRouter': W.PROV['改用'] == 'openrouter'}
    (HERE / 'result_模型填空.json').write_text(json.dumps({'作者': A.WHO, '時間': time.strftime('%Y-%m-%d %H:%M'), '摘要': summ, '卡': recs}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(summ, ensure_ascii=False))
if __name__ == '__main__':
    main()
