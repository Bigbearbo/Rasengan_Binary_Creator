# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
os.chdir(MOD)

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _同(a, g):
    try:
        return abs(float(F(str(a))) - float(F(str(g).replace(',', '').replace('$', '').strip()))) < 1e-06
    except Exception:
        return False

def _純合計差(q):
    句 = re.split('(?<=[.!?])\\s+', q.strip())
    問 = 句[-1].lower() if 句 else ''
    陳 = ' '.join(句[:-1]).lower()
    if re.search('\\b(?:total|in all|altogether|in total|combined)\\b', 問) and (re.search('\\b(?:left|remain|remains|remained|remaining)\\b', 問) or re.search('\\b(?:sells?|selling|eats?|eating|spends?|spending|breaks?|throws?|drops?|donates?|gives? away|giving away|uses? up|loses?|losing)\\b', 陳)):
        return True
    import 英文樣板_使用者規則一 as U
    os.environ['純合計減少動詞'] = '1'
    try:
        a = U.純合計(q)
    except Exception:
        a = None
    os.environ['純合計減少動詞'] = '0'
    try:
        b = U.純合計(q)
    except Exception:
        b = None
    os.environ['純合計減少動詞'] = '1'
    va = a and a.get('value')
    vb = b and b.get('value')
    return va != vb

def _train觸發():
    尺 = json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))
    封 = set(尺['驗收'])
    out = []
    屬 = re.compile('(?i)\\b\\d+ (?:[a-z]+ )?(?:heads?|legs?|wheels?|tails?|eyes?|ears?|wings?|horns?|paws?|hooves|tires?|tyres?|noses?|beaks?|fins?)\\b')
    for i, l in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        h = f'train-{i}'
        if h in 封 or not l.strip():
            continue
        d = json.loads(l)
        q = d['question']
        g = d['answer'].split('####')[-1].strip().replace(',', '')
        句 = re.split('(?<=[.!?])\\s+', q)
        c1 = len(屬.findall(q)) >= 2
        c2 = any((re.match('[A-Z][a-z]+ (?:also |still |already |only )?(?:has|had|have|owns|owned|keeps|kept|holds|held|collects|collected|got|gets)\\b', s) and (not re.search('\\d', s)) for s in 句))
        名 = [m.group(1) for s in 句 for m in [re.match('(?:[A-Z][a-z ,]+, )?([A-Z][a-z]+) (?:has|had|owns|owned) ', s)] if m]
        c3 = len(名) != len(set(名)) or bool(re.search('(?i)\\b(?:more|fewer|less)\\b[^.]*\\bthan\\b', q))
        c4 = _純合計差(q)
        if c1 or c2 or c3 or c4:
            out.append((h, q, g))
    return out

def 題們(名):
    if 名 == 'train觸發':
        return _train觸發()
    if 名 == 'GPT':
        return [(d['題號'], d['題目'], d['標答']) for d in map(json.loads, open(HERE / 'GPT新題_1207.jsonl', encoding='utf-8')) if d]
    import 引擎
    見 = set()
    return [(x[0], x[1], x[2]) for x in 引擎.題集(名) if not (x[0] in 見 or 見.add(x[0]))]

def main():
    import 引擎
    名 = _參('--尺', '外池')
    出 = _參('--出')
    題 = 題們(名)
    print(f'{名}：{len(題)} 題', flush=True)
    計 = {'開對': 0, '開錯': 0, '開拒': 0, '關對': 0, '關錯': 0, '關拒': 0, '觸發': 0}
    fo = open(出, 'w', encoding='utf-8') if 出 else None
    for k, (h, q, g) in enumerate(題):
        r = 引擎.解(q)
        步 = [str(x) for x in r.get('步驟') or []]
        開答 = r.get('答') if r.get('欄') == '主' else None
        關答 = 開答
        觸 = []
        for x in 步:
            m = re.match('［帳守恆守門］原答 (\\S+) 改拒：(.+)', x)
            if m:
                觸.append('守門:' + m.group(2).split('：')[0])
                關答 = None if m.group(1) == 'None' else m.group(1)
        if _純合計差(q):
            os.environ['純合計減少動詞'] = '0'
            try:
                r0 = 引擎.解(q)
            finally:
                os.environ['純合計減少動詞'] = '1'
            關答 = r0.get('答') if r0.get('欄') == '主' else None
            觸.append('純合計減少動詞')

        def 判(a):
            return '拒' if a is None else '對' if _同(a, g) else '錯'
        a, b = (判(開答), 判(關答))
        計['開' + a] += 1
        計['關' + b] += 1
        if 觸:
            計['觸發'] += 1
        if fo and (觸 or a != b):
            fo.write(json.dumps({'題號': h, '觸發': 觸, '開': str(開答), '關': str(關答), '標': str(g), '開判': a, '關判': b, '題': q[:300]}, ensure_ascii=False) + '\n')
            fo.flush()
        if (k + 1) % 200 == 0:
            print(k + 1, 計, flush=True)
    print('完', 計, flush=True)
if __name__ == '__main__':
    main()
