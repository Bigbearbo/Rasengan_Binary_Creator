# -*- coding: utf-8 -*-
import collections
import hashlib
import json
import os
import sys
from fractions import Fraction as F
from pathlib import Path
MOD = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MOD))
sys.path.insert(0, str(MOD / '工具'))
os.chdir(MOD)
os.environ.setdefault('指揮_記帳', '0')
import 引擎
import 思考迴圈_指揮 as 指揮
import 跑檔
帳檔 = MOD / '分層' / '靠樣板算帳.jsonl'

def _同(a, b):
    try:
        return F(str(a)) == F(str(b))
    except Exception:
        return str(a).strip() == str(b).strip()

def 讀(p):
    p = Path(p)
    if p.suffix == '.txt' and p.read_text(encoding='utf-8').count('|') > 10:
        out = []
        for l in p.read_text(encoding='utf-8').splitlines():
            s = l.split('|')
            if len(s) == 3 and s[0].strip().isdigit():
                out.append({'號': f'{p.stem[:18]}#{s[0]}', '文': s[1], '標': s[2]})
        return out
    if p.suffix == '.jsonl':
        首 = json.loads(p.read_text(encoding='utf-8').splitlines()[0])
        if '題目' in 首 and '題號' in 首:
            return [{'號': d['題號'], '文': d['題目'], '標': '拒' if d.get('應拒') else d.get('標答')} for d in map(json.loads, p.read_text(encoding='utf-8').splitlines()) if d.get('題目')]
    return [{'號': t.get('號') or t.get('類'), '文': t['文'], '標': t.get('標')} for t in 跑檔.讀檔(str(p))]

def 量一題(t):
    q = t['文']
    r = 引擎.解(q)
    引答 = r.get('答') if r.get('欄') == '主' else None
    引路 = 跑檔.路分類(r) if 引答 is not None else '拒'
    try:
        x = 指揮.解(q)
    except Exception as e:
        x = {'答': None, '拒因': f'指揮例外 {type(e).__name__}', '指揮': {}}
    指答 = x.get('答')
    來源 = x.get('來源') or ('拒' if 指答 is None else '?')
    模算 = 來源 == '因果模擬'
    缺 = list((x.get('指揮') or {}).get('缺') or [])
    if 指答 is None:
        缺 = 缺 + [f"思考迴圈：{str(x.get('拒因') or '')[:80]}"]
    列 = {'影子': True, '鍵': '影' + hashlib.md5(q.encode('utf-8')).hexdigest()[:12], '號': t['號'], '題': q[:400], '指揮答': None if 指答 is None else str(指答), '指揮來源': 來源, '因果模擬算': 模算, '同引擎': 指答 is not None and 引答 is not None and _同(指答, 引答), '引擎答': None if 引答 is None else str(引答), '引擎路': 引路, '標': t.get('標'), '引擎對': 引答 is not None and t.get('標') not in (None, '') and _同(引答, t['標']), '派': (x.get('指揮') or {}).get('派'), '缺': 缺[:6], '事實表': (x.get('事實表') or '').splitlines()[:12]}
    return 列

def main():
    a = sys.argv[1:]
    出 = None
    if '--出' in a:
        i = a.index('--出')
        出 = open(a[i + 1], 'w', encoding='utf-8')
        del a[i:i + 2]
    if not a:
        a = sorted((str(p) for p in (MOD.parents[2] / '交換' / '使用者測試').glob('GPT題_1215_*.txt')))
        a += [str(MOD / '分層' / '英文開發換說法_Gemini輝達_1216.jsonl')]
        a += [str(MOD / '分層' / '英文開發換說法3_Gemini輝達_1216.jsonl')]
    題們 = [t for p in a for t in 讀(p)]
    列們 = [量一題(t) for t in 題們]
    舊 = set()
    if 帳檔.exists():
        for l in 帳檔.read_text(encoding='utf-8').splitlines():
            try:
                舊.add(json.loads(l).get('鍵'))
            except Exception:
                pass
    with open(帳檔, 'a', encoding='utf-8') as f:
        for 列 in 列們:
            if 列['鍵'] not in 舊:
                f.write(json.dumps(列, ensure_ascii=False) + '\n')
                舊.add(列['鍵'])
    if 出:
        for 列 in 列們:
            出.write(json.dumps(列, ensure_ascii=False) + '\n')
    n = len(列們)
    引答們 = [x for x in 列們 if x['引擎答'] is not None]
    模 = [x for x in 引答們 if x['因果模擬算'] and x['同引擎']]
    模異 = [x for x in 列們 if x['因果模擬算'] and x['引擎答'] is not None and (not x['同引擎'])]
    靠 = collections.Counter((x['引擎路'] for x in 引答們 if not (x['因果模擬算'] and x['同引擎'])))
    print(f"題數 {n}；引擎有答 {len(引答們)}；其中 指揮＋因果模擬 算出同答 {len(模)}（{len(模) / max(1, len(引答們)):.1%}）；因果模擬答但跟引擎不同 {len(模異)}；指揮靠樣板(思考迴圈舊路)算 {sum((1 for x in 列們 if str(x['指揮來源']).startswith('靠樣板')))}")
    print('靠哪些路線／樣板算（引擎有答、但不是指揮＋因果模擬算出同答）前 10：')
    for k, v in 靠.most_common(10):
        print(f'  {v:4d}  {k}')
    缺計 = collections.Counter((c.split('：')[0] + '：' + c.split('：', 1)[-1][:30] for x in 引答們 if not x['因果模擬算'] for c in x['缺'][:1]))
    print('指揮接不住時最常缺（第一筆）：')
    for k, v in 缺計.most_common(8):
        print(f'  {v:4d}  {k}')
if __name__ == '__main__':
    main()
