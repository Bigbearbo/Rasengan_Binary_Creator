# -*- coding: utf-8 -*-
import collections
import json
import random
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 槽位 as S
池, 評, 全, n池 = S.取資料(seed=354, n_train=10 ** 9)
表 = S.載碼表()
for r in 池 + 評:
    r['inp'] = S.輸入(r['prompt'])

def 類最多(inp):
    c = collections.Counter((k[0] for k in inp['表']))
    return max(c.values()) if c else 0
合格 = [r for r in 池 if 類最多(r['inp']) <= S.輸入容量 and (not r['inp']['不夠'])]
本句超 = collections.Counter((k for r in 池 for k in r['inp']['不夠']))
print(f'訓練池 {n池} 句 → 合格 {len(合格)}（舊規則 1487）；本句超過 {S.輸入容量} 的類別：{dict(本句超)}')

def 跨句(r):
    inp = r['inp']
    出 = []
    for l in r['gold']:
        for a in S.原子們(S.樹(l)):
            if a in S.原子固定 or S.是數(a) or a.startswith('-') or (a == ''):
                continue
            sp = S.找span(inp, a)
            if sp and (not any((inp['段'][i] for i in range(sp[0], sp[1] + 1)))):
                出.append((a, sp[0], any((inp['碼'][i] for i in range(sp[0], sp[1] + 1)))))
    return 出

def E還原(r):
    inp = r['inp']
    動, 缺 = S.編(r['gold'], inp, 表, 'B')
    角s = S.角色們(動)
    tg = S.標目標(動, 角s, len(inp['low']))
    ch = S.通道們(動, 角s)
    新 = []
    for a, c in zip(動, ch):
        if a[0] in ('指', '數') and c >= 0:
            st = [j for j in range(len(tg)) if tg[j][c] == 1]
            if len(st) != 1:
                return None
            j = st[0]
            e = j
            while e + 1 < len(tg) and tg[e + 1][c] == 2:
                e += 1
            新.append(('數', j) if a[0] == '數' else ('指', j, e, a[3]))
        else:
            新.append(a)
    return (S.解(新, inp), S.解(動, inp), 缺)
有跨 = [r for r in 池 + 評 if 跨句(r)]
print(f'含跨句引用的句子：{len(有跨)}（池＋eval）')
來回同 = 格標同 = 缺數 = 0
版面外 = 0
for r in 有跨:
    x = E還原(r)
    if x is None:
        版面外 += 1
        continue
    解E, 解B, 缺 = x
    來回同 += 解B == r['gold']
    格標同 += 解E == 解B
    缺數 += bool(缺)
print(f'  B 來回字串全同 {來回同}／{len(有跨) - 版面外}；E 格標還原＝B {格標同}；金卡有缺（表示不了）{缺數}；超出 3 行×4 格版面 {版面外}')
被截 = [r for r in 有跨 if any((not 有 for _, _, 有 in 跨句(r)))]
print(f'  其中跨句指到的詞在新規則下沒有代號（上文被截）：{len(被截)} 句')
rng = random.Random(3)
優先 = [r for r in 被截 if r['set'] != 'train'] + [r for r in 被截 if r['set'] == 'train']
樣 = rng.sample(被截, min(6, len(被截))) if len(被截) >= 6 else 被截
樣 += rng.sample([r for r in 有跨 if r not in 樣], 10 - len(樣))
for i, r in enumerate(樣, 1):
    inp = r['inp']
    x = E還原(r)
    print(f"\n── {i}. [{r['set']}] {r['pid']}#{r['n']}")
    print('句：', S.拆題(r['prompt'])[1])
    print('網路看到：', S.顯示輸入(inp)[:260])
    print('金卡：', r['gold'])
    print('跨句引用（原字、上文位置、有代號？）：', 跨句(r))
    狀 = '同金卡' if x and x[0] == r['gold'] else '與 B 來回相同（金卡有格表示不了＝既有表示上限，非本次改動）' if x and x[0] == x[1] else '不同'
    print('E 格標還原：', x[0] if x else '版面外', '｜' + 狀)
