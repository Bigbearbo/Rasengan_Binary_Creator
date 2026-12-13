# -*- coding: utf-8 -*-
import sys, os, json, collections, time
sys.dont_write_bytecode = True
import 反向說 as S
import 解析 as J
題 = json.load(open(sys.argv[1], encoding='utf-8'))
行數 = collections.Counter()
有候 = collections.Counter()
全有 = []
for d in 題:
    try:
        ps = J.parse((d.get('reads', {}).get('A', {}) or {}).get('lines') or d.get('卡') or d.get('lines') or [])
    except Exception:
        continue
    ps = [s for s in ps if s.get('概念') != '未讀']
    ok = bool(ps)
    for s in ps:
        c = s.get('概念')
        行數[c] += 1
        if S.候選句(s):
            有候[c] += 1
        else:
            ok = False
    if ok and ps[-1].get('概念') == '問題':
        全有.append((d.get('id') or d.get('題號'), ps))
print('題數', len(題), '｜行數', sum(行數.values()), '｜有葉子能說的行', sum(有候.values()))
print('各概念（能說／全部）：', {c: f'{有候[c]}/{n}' for c, n in 行數.most_common(12)})
print('整題每一行都有候選：', len(全有))
N = int(sys.argv[2]) if len(sys.argv) > 2 else 60
t0 = time.time()
過 = []
樣 = []
for k, ps in 全有[:N]:
    if time.time() - t0 > 100:
        break
    r = S.說卡([{a: b for a, b in s.items() if a in ('概念', '參數', '句號')} for s in ps])
    樣.append((k, r['題目'], r['全說得出']))
    過.append(r['全說得出'])
print('抽驗讀回：', len(過), '題裡每行都讀回同一行的', sum(過))
for k, 文, ok in [x for x in 樣 if x[2]][:4]:
    print(' ', k, '→', 文)
json.dump({'題數': len(題), '行數': dict(行數), '有候選': dict(有候), '整題都有候選': [k for k, _ in 全有], '抽驗': 樣}, open('result_反向說_舊卡.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
