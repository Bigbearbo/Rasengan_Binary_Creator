# -*- coding: utf-8 -*-
import sys, json, re, zipfile, collections
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 三臂回話實驗 as X
M, P = (X.M, X.P)
C = P.C
from 分層.原句 import 找數
OUT = HERE / '結果_三臂_字面數出處重判.json'

def 解(txt):
    ls = [l.strip() for l in str(txt or '').splitlines() if re.match('\\s*[a-z_]+\\(', l)]
    return P.J.parse(ls) if ls else []

def 寬判(txt, 題文, 開關):
    ps = 解(txt)
    if not ps:
        return {'status': '拒', 'value': None, 'reason': '沒有可解析的行'}
    開 = dict(C.寬, 字面數出處=開關)
    try:
        a = C.答(ps, 開=開, 題文=題文 if 開關 else None)
    except Exception as ex:
        return {'status': '拒', 'value': None, 'reason': f'例外 {type(ex).__name__}'}
    return {'status': 'ok' if a['status'] == 'ok' else '拒', 'value': a.get('value'), 'reason': a.get('reason') or ''}

def 白名單數(txt, 題文):
    ps = 解(txt)
    文 = re.sub('\\b(third|fourth|quarter|fifth|sixth|eighth|tenth)s?\\b', lambda m: {'third': '3', 'fourth': '4', 'quarter': '4', 'fifth': '5', 'sixth': '6', 'eighth': '8', 'tenth': '10'}[m.group(1).lower()], 題文, flags=re.I)
    out = []

    def 收(x, 出):
        if isinstance(x, dict):
            for y in x.get('參數', []):
                收(y, 出)
        elif isinstance(x, (list, tuple)):
            for y in x:
                收(y, 出)
        elif isinstance(x, str):
            for y in x.strip().lstrip('+-').rstrip('%').split('/'):
                if re.fullmatch('\\d[\\d,]*(?:\\.\\d+)?', y):
                    出.add(y.replace(',', ''))
    常 = set()
    for s in ps:
        if s.get('出處') == '常識' or C.概(s) in ('預設值', '常識'):
            收(s.get('參數', []), 常)
    for s in ps:
        if C.概(s) in ('問題', '方程'):
            ns = set()
            收(s.get('參數', []), ns)
            for v in sorted(ns):
                if float(v) in C._常用數 and v not in 常 and (not 找數(文, v)):
                    out.append({'數': v, '行': next((l.strip() for l in txt.splitlines() if l.strip().startswith(('ask(', 'equation(')) and re.search(f'(?<![\\d.]){re.escape(v)}(?![\\d.])', l.split(' "', 1)[0])), '')[:200]})
    return out

def main():
    X.FB.setup()
    probs = {d['id']: d['sentences'] for d in (json.loads(l) for l in zipfile.ZipFile(M.ZIP).open('problems.jsonl'))}
    R = json.load(open(HERE / '結果_三臂_nemotron.json', encoding='utf-8'))
    第一 = {r['key'].split('|')[0]: r['answer'] for r in M.讀jsonl(M.R1) if r['key'].endswith('|無經驗')}
    卡 = {}
    for p, txt in 第一.items():
        assert p.startswith('train-')
        卡[p, '初讀'] = txt
        for 名 in ('甲', '乙', '丙'):
            卡[p, 名] = R['逐題'][p][名]['最終卡']
    判 = {}
    白 = collections.defaultdict(list)
    for (p, 名), txt in 卡.items():
        文 = ' '.join(probs[p])
        判[p, 名] = {'關': 寬判(txt, 文, False), '開': 寬判(txt, 文, True), '嚴': X.嚴(probs[p], txt)}
        if 名 == '初讀' or R['逐題'][p][名]['觸發']:
            for w in 白名單數(txt, 文):
                白[名].append(dict(w, 題=p))
    gold = json.load(zipfile.ZipFile(M.ZIP).open('gold.json'))
    統 = {}
    for 名 in ('初讀', '甲', '乙', '丙'):
        d = {}
        for k in ('關', '開', '嚴'):
            d[k] = dict(collections.Counter((X.分(判[p, 名][k], gold[p]) for p in 第一)))
        d['開關差'] = [{'題': p, '關': X.分(判[p, 名]['關'], gold[p]), '開': X.分(判[p, 名]['開'], gold[p]), '嚴': X.分(判[p, 名]['嚴'], gold[p]), '開的拒因': 判[p, 名]['開']['reason']} for p in 第一 if X.分(判[p, 名]['關'], gold[p]) != X.分(判[p, 名]['開'], gold[p])]
        d['白名單放行'] = {'個數': len(白[名]), '依數': dict(collections.Counter((w['數'] for w in 白[名]))), '列': 白[名]}
        統[名] = d
    OUT.write_text(json.dumps(統, ensure_ascii=False, indent=1), encoding='utf-8')
    for 名, d in 統.items():
        print(名, '關', d['關'], '開', d['開'], '嚴', d['嚴'])
        for x in d['開關差']:
            print('   差', x)
        print('   白名單', d['白名單放行']['個數'], d['白名單放行']['依數'], d['白名單放行']['列'][:2])
if __name__ == '__main__':
    main()
