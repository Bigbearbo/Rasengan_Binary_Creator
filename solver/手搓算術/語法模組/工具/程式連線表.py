# -*- coding: utf-8 -*-
import ast
import collections
import json
import os
import re
import sys
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
表夾 = os.path.join(MOD, '英文階梯', '概念表_分')
出夾 = os.path.join(MOD, '分層', '程式連線')
略夾 = re.compile('盲|保留|封存|驗收半|_工作|__pycache__|\\.git|test', re.I)
不規則 = {'gave': 'give', 'given': 'give', 'sold': 'sell', 'bought': 'buy', 'lent': 'lend', 'took': 'take', 'taken': 'take', 'ate': 'eat', 'eaten': 'eat', 'lost': 'lose', 'found': 'find', 'got': 'get', 'gotten': 'get', 'sent': 'send', 'spent': 'spend', 'paid': 'pay', 'made': 'make', 'left': 'leave', 'brought': 'bring', 'kept': 'keep', 'won': 'win', 'threw': 'throw', 'thrown': 'throw', 'went': 'go', 'gone': 'go', 'ran': 'run', 'had': 'have', 'has': 'have', 'did': 'do', 'does': 'do', 'drew': 'draw', 'drawn': 'draw', 'grew': 'grow', 'grown': 'grow', 'stole': 'steal', 'stolen': 'steal', 'dug': 'dig', 'caught': 'catch', 'taught': 'teach', 'held': 'hold', 'fed': 'feed', 'split': 'split', 'cut': 'cut', 'put': 'put', 'shared': 'share', 'earned': 'earn', 'received': 'receive', 'gained': 'gain'}

def 原形們(w):
    w = w.lower()
    out = {w}
    if w in 不規則:
        out.add(不規則[w])
    for 尾, 換 in (('ies', 'y'), ('ied', 'y'), ('es', ''), ('s', ''), ('ed', ''), ('ed', 'e'), ('ing', ''), ('ing', 'e')):
        if w.endswith(尾) and len(w) - len(尾) >= 2:
            out.add(w[:-len(尾)] + 換)
    if re.search('([bdgmnprt])\\1(ed|ing)$', w):
        out.add(re.sub('([bdgmnprt])\\1(ed|ing)$', '\\1', w))
    return out

def 讀概念表():
    詞概 = collections.defaultdict(set)
    for fn in sorted(os.listdir(表夾)):
        if not fn.endswith('.jsonl'):
            continue
        for l in open(os.path.join(表夾, fn), encoding='utf-8-sig'):
            l = l.strip()
            if not l:
                continue
            try:
                d = json.loads(l)
            except ValueError:
                continue
            詞, 概 = (d.get('詞'), d.get('概念'))
            if isinstance(詞, str) and isinstance(概, str) and 詞 and 概 and re.fullmatch("[A-Za-z][A-Za-z' -]*", 詞):
                詞概[詞.lower()].add(概)
    return 詞概

def 函式們(path):
    try:
        樹 = ast.parse(open(path, encoding='utf-8-sig').read())
    except (SyntaxError, UnicodeDecodeError, ValueError):
        return
    for 節 in ast.walk(樹):
        if isinstance(節, (ast.FunctionDef, ast.AsyncFunctionDef)):
            字串 = []
            for 子 in ast.walk(節):
                if isinstance(子, ast.Constant) and isinstance(子.value, str) and (子 is not getattr(節.body[0], 'value', None)):
                    字串.append(子.value)
            yield (節.name, 節.lineno, 字串)
像正規 = re.compile('\\\\b|\\(\\?|\\|')

def 掃(通用上限=300):
    詞概 = 讀概念表()
    列們 = []
    for 根, 夾們, 檔們 in os.walk(MOD):
        夾們[:] = [x for x in 夾們 if not 略夾.search(x)]
        for fn in 檔們:
            if not fn.endswith('.py') or fn.startswith('測試_'):
                continue
            p = os.path.join(根, fn)
            相對 = os.path.relpath(p, MOD)
            for 名, 行, 字串 in 函式們(p):
                概計 = collections.Counter()
                詞們 = set()
                for s in 字串:
                    if not 像正規.search(s):
                        continue
                    for w in re.findall('[A-Za-z]{3,}', s):
                        for f in 原形們(w):
                            if f in 詞概:
                                詞們.add(f)
                                for 概 in 詞概[f]:
                                    概計[概] += 1
                                break
                if 詞們:
                    列們.append({'檔': 相對, '行': 行, '函式': 名, '詞們': sorted(詞們)})
    詞頻 = collections.Counter((w for r in 列們 for w in r['詞們']))
    通用 = {w for w, n in 詞頻.items() if n > 通用上限}
    留 = []
    for r in 列們:
        詞們 = [w for w in r['詞們'] if w not in 通用]
        if not 詞們:
            continue
        概計 = collections.Counter((概 for w in 詞們 for 概 in 詞概[w]))
        留.append({**r, '詞們': 詞們, '概念': dict(概計)})
    print(f'通用字（出現在 >{通用上限} 支函式，不算連線）：{len(通用)} 個，例 {sorted(通用)[:15]}')
    return (留, 詞概)
操作字 = (('流出', re.compile('流出|出動|失|減|扣|取出|拿走|消耗|丟|賣|送出|用掉')), ('流入', re.compile('流入|入動|得|加|收|放入|進帳|買|增')), ('不動帳', re.compile('不動|不算|濾|略|干擾|帳外|非移轉')))

def 衝突():
    詞操作 = collections.defaultdict(lambda: collections.defaultdict(list))
    for 根, 夾們, 檔們 in os.walk(MOD):
        夾們[:] = [x for x in 夾們 if not 略夾.search(x)]
        for fn in 檔們:
            if not fn.endswith('.py') or fn.startswith('測試_'):
                continue
            p = os.path.join(根, fn)
            try:
                樹 = ast.parse(open(p, encoding='utf-8-sig').read())
            except (SyntaxError, UnicodeDecodeError, ValueError):
                continue
            相對 = os.path.relpath(p, MOD)
            for 節 in ast.walk(樹):
                if not isinstance(節, ast.Assign):
                    continue
                名們 = [t.id for t in 節.targets if isinstance(t, ast.Name)]
                if not 名們:
                    continue
                類 = next((k for k, rx in 操作字 if any((rx.search(n) for n in 名們))), None)
                if not 類:
                    continue
                for 子 in ast.walk(節.value):
                    if isinstance(子, ast.Constant) and isinstance(子.value, str) and ('|' in 子.value):
                        for w in set(re.findall('(?<![A-Za-z])([a-z]{3,})(?![A-Za-z])', 子.value)):
                            詞操作[w][類].append(f'{相對}:{節.lineno} {名們[0]}')
    衝 = {w: d for w, d in 詞操作.items() if len(d) >= 2}
    print(f'有操作清單的詞 {len(詞操作)}；落在相反清單的詞 {len(衝)}')
    for w, d in sorted(衝.items(), key=lambda kv: -sum((len(v) for v in kv[1].values())))[:40]:
        print(f'  {w}: ' + '；'.join((f'{k}×{len(v)}（{v[0]}）' for k, v in d.items())))
    return 衝

def main(a):
    if a[:1] == ['衝突']:
        衝突()
        return
    列們, 詞概 = 掃()
    os.makedirs(出夾, exist_ok=True)
    with open(os.path.join(出夾, '連線表.jsonl'), 'w', encoding='utf-8') as f:
        for r in 列們:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    區 = collections.defaultdict(list)
    for r in 列們:
        for 概 in r['概念']:
            區[概].append(r)
    if a[:1] == ['區'] and len(a) > 1:
        rs = sorted(區.get(a[1], []), key=lambda r: -r['概念'][a[1]])
        print(f'〔{a[1]}〕區：{len(rs)} 支函式')
        for r in rs:
            print(f"  {r['檔']}:{r['行']}  {r['函式']}  詞={','.join(r['詞們'][:12])}")
        return
    print(f'概念表詞數 {len(詞概)}；有連線的函式 {len(列們)}；概念區 {len(區)}')
    for 概, rs in sorted(區.items(), key=lambda kv: -len(kv[1]))[:25]:
        檔數 = len({r['檔'] for r in rs})
        同詞 = collections.Counter((tuple(r['詞們']) for r in rs))
        重複 = sum((n for n in 同詞.values() if n > 1))
        print(f'  〔{概}〕 函式 {len(rs)}／檔 {檔數}／認同一組詞的重複寫法 {重複}')
if __name__ == '__main__':
    main(sys.argv[1:])
