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
開關們 = ('單帳問主', '包內全換', '時序帳容器問', '放入不是得')

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _同(a, g):
    try:
        return abs(float(F(str(a))) - float(F(str(g).replace(',', '').replace('$', '').strip()))) < 1e-06
    except Exception:
        return False
_篩 = re.compile('(?i)\\bin each\\b|\\b(?:puts?|placed|places|drops?|dropped|packs?|packed|stores?|stored)\\b|\\bhow many [a-z ]+? (?:are|is|were|was) (?:there |left |now |still )?(?:in|inside) (?:the|that|this|his|her|their|its)\\b|\\b(?:does|did|do|will|would) [A-Z][a-z]+\\b')

def _中(q):
    return bool(_篩.search(q))

def _train觸發():
    尺 = json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))
    封 = set(尺['驗收'])
    out = []
    for i, l in enumerate(open(MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl', encoding='utf-8')):
        h = f'train-{i}'
        if h in 封 or not l.strip():
            continue
        d = json.loads(l)
        q = d['question']
        if _中(q):
            out.append((h, q, d['answer'].split('####')[-1].strip().replace(',', '')))
    return out

def 題們(名):
    if 名 == 'train觸發':
        return _train觸發()
    if 名 == 'GPT':
        return [(d['題號'], d['題目'], d['標答']) for d in map(json.loads, open(HERE / 'GPT新題_1207.jsonl', encoding='utf-8')) if d]
    if 名 == '外部':
        return [(d['題號'], d['題目'], d['標答']) for d in map(json.loads, open(HERE / 'GPT外部回歸_1208.jsonl', encoding='utf-8')) if d]
    if 名 == '題檔':
        out = []
        for k, l in enumerate(open(_參('--檔'), encoding='utf-8')):
            l = l.rstrip('\n')
            if l.strip() and (not l.startswith('#')):
                q, g = (l.split('\t') + ['?'])[:2]
                out.append((f'例-{k}', q, g))
        return out
    import 引擎
    見 = set()
    return [(x[0], x[1], x[2]) for x in 引擎.題集(名) if not (x[0] in 見 or 見.add(x[0]))]

def _答(r):
    return r.get('答') if r.get('欄') == '主' else None

def main():
    import 引擎
    名 = _參('--尺', '外池')
    出 = _參('--出')
    全跑 = '--全跑' in sys.argv
    題 = 題們(名)
    print(f'{名}：{len(題)} 題', flush=True)
    計 = {'開對': 0, '開錯': 0, '開拒': 0, '關對': 0, '關錯': 0, '關拒': 0, '篩中': 0, '不同': 0}
    fo = open(出, 'w', encoding='utf-8') if 出 else None
    for k, (h, q, g) in enumerate(題):
        r = 引擎.解(q)
        開答 = _答(r)
        關答 = 開答
        中 = 全跑 or _中(q)
        if 中:
            計['篩中'] += 1
            for x in 開關們:
                os.environ[x] = '0'
            try:
                關答 = _答(引擎.解(q))
            finally:
                for x in 開關們:
                    os.environ[x] = '1'

        def 判(a):
            if 名 == '外部':
                sys.path.insert(0, str(MOD.parent.parent / '團隊系統'))
                import 外部回歸
                if a is not None:
                    try:
                        v = F(str(a))
                        a = str(v.numerator) if v.denominator == 1 else str(float(v))
                    except Exception:
                        a = str(a)
                return 外部回歸.判(a, g)
            if g == '拒':
                return '對' if a is None else '錯'
            return '拒' if a is None else '對' if _同(a, g) else '錯'
        a, b = (判(開答), 判(關答))
        計['開' + a] += 1
        計['關' + b] += 1
        if a != b or str(開答) != str(關答):
            計['不同'] += 1
        if fo and (str(開答) != str(關答) or 名 in ('題檔',)):
            步 = [str(x) for x in r.get('步驟') or []]
            fo.write(json.dumps({'題號': h, '開': str(開答), '關': str(關答), '標': str(g), '開判': a, '關判': b, '題': q[:300], '因': [x for x in 步 if '帳守恆守門' in x or 'A1三十二' in x or '包內件數' in x or ('不是帳主' in x)][:3]}, ensure_ascii=False) + '\n')
            fo.flush()
        if (k + 1) % 200 == 0:
            print(k + 1, 計, flush=True)
    print('完', 計, flush=True)
if __name__ == '__main__':
    main()
