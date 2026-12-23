# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
os.chdir(MOD)
sys.path[:0] = [str(MOD), str(MOD / '工具'), str(MOD.parents[1] / '團隊系統')]

def 逐句(q: str):
    import 收貨檢查
    import 每句出事實 as M
    import 問句讀法
    import 指揮
    import 題面改寫
    正題, _, 拒因, _ = 指揮.把題說完整(q)
    if 拒因:
        return []
    題面 = 題面改寫.題面正規化(問句讀法.假設子句入身(題面改寫.題文空白縮成一個(正題)))
    簿, _ = M.讀(題面)
    if 簿 is not None and (not M._讀跡):
        return None
    句們 = M._句們(題面)
    讀者 = M._讀者()
    讀者.子類, 讀者.原文, 讀者.句們 = (M._子類表(句們), 題面, 句們)
    出 = []
    for i, s in enumerate(句們[:-1]):
        因 = M._讀一句(讀者, i, s)
        出.append((s, 因, [] if 因 else 收貨檢查.看(讀者, i, s)))
    if 句們:
        因 = M._讀問(讀者, 句們[-1])
        出.append((句們[-1], 因, {str(x) for x in getattr(讀者, '未接', None) or ()}))
    return 出

def 載(題檔, 果檔):
    import 跑檔 as 跑
    出 = []
    for t, l in zip(json.load(open(題檔, encoding='utf-8')), open(果檔, encoding='utf-8')):
        r = json.loads(l)['r']
        標 = re.sub('(?<=\\d) +[A-Za-z][\\w/ .]*$', '', str(t['標']).strip())
        判 = '拒' if r['判'] != '答' else '錯' if 標 == '拒' else '對' if 跑._同(r['答'], 標) else '錯'
        出.append({'題': t['題'], '標': 標, '判': 判, '答': r['答'], '答者': r.get('答者'), '因': r.get('因') or ''})
    return 出

def 載帳(紋):
    import sqlite3
    c = sqlite3.connect('file:__internal__/Space結果帳.sqlite?mode=ro', uri=True)
    出 = []
    for 題, 結 in c.execute("select 題目, 結果 from 結果 where 版本=? and 版='解題'", (紋,)):
        x = json.loads(結)
        出.append({'題': 題, '標': x.get('gold'), '判': x.get('verdict'), '答': x.get('answer'), '答者': x.get('column'), '因': x.get('reason') or ''})
    c.close()
    return 出
有數 = lambda s: bool(re.search('\\d', s))

def 收貨(題們):
    計, 角 = (collections.Counter(), collections.Counter())
    題計 = {k: collections.Counter() for k in '對錯拒'}
    例 = collections.defaultdict(list)
    for t in 題們:
        句 = 逐句(t['題'])
        if 句 is None:
            計['整題讀者讀的題'] += 1
            continue
        身 = [x for x in 句[:-1] if 有數(x[0])]
        計['有數的句'] += len(身)
        計['沒讀懂的句'] += sum((1 for x in 身 if x[1]))
        計['讀懂、每個數都有主人'] += sum((1 for x in 身 if not x[1] and (not x[2])))
        缺句 = [x for x in 身 if not x[1] and x[2]]
        計['讀懂、但有數缺主人'] += len(缺句)
        for s, _, 缺 in 缺句:
            for _, k, 格名 in 缺:
                if 格名 and (not 句[-1][1]):
                    角[k + '·問句' + ('也沒接上' if 格名 in 句[-1][2] else '才接上')] += 1
                else:
                    角[k + ('·問句也沒讀懂' if 格名 else '')] += 1
                if len(例[k]) < 6:
                    例[k].append((t['判'], s[:90], 缺))
        問停 = bool(句) and 句[-1][1] and (not any((x[1] for x in 句[:-1])))
        格 = ('沒讀懂' if any((x[1] for x in 身)) else '全讀懂') + ('·有缺主人' if 缺句 else '·都有主人') + ('·停在問句' if 問停 else '')
        題計[t['判']][格] += 1
        if t['答者'] == '事實表' and t['判'] != '拒' and 缺句:
            計[f"事實表答{t['判']}、卻有缺主人的句（題）"] += 1
    print('B 收貨檢查', len(題們), '題', dict(計))
    print('缺什麼（按數計）', 角.most_common())
    for k in '對錯拒':
        print('最後', k, 題計[k].most_common())
    for k, v in 例.items():
        print('例', k)
        for x in v:
            print('   ', x)

def 備援(題們, 出檔=None):
    計, 每者 = (collections.Counter(), collections.Counter())
    列 = []
    for t in 題們:
        if t['判'] not in ('對', '錯') or t['答者'] in (None, '', '事實表'):
            continue
        句 = 逐句(t['題'])
        if 句 is None:
            型 = '整題讀者'
        else:
            壞 = [(s, 因) for s, 因, _ in 句[:-1] if 因 and 有數(s)]
            型 = '有數的句沒讀懂' if 壞 else '只有問句沒讀懂' if 句 and 句[-1][1] else '逐句都讀懂'
        計[型, t['判']] += 1
        每者[t['答者'], 型, t['判']] += 1
        列.append(dict(t, 型=型, 壞句=[list(x) for x in 壞] if 型 == '有數的句沒讀懂' else []))
    print('C 備援答的題', len(列), '／全部', len(題們))
    for 型 in ('有數的句沒讀懂', '只有問句沒讀懂', '逐句都讀懂', '整題讀者'):
        print(f"  {型}：對 {計[型, '對']}／錯 {計[型, '錯']}")
    for 者 in sorted({k[0] for k in 每者}):
        print(f'  {者}：' + '；'.join((f"{型} 對 {每者[者, 型, '對']}／錯 {每者[者, 型, '錯']}" for 型 in ('有數的句沒讀懂', '只有問句沒讀懂', '逐句都讀懂') if 每者[者, 型, '對'] + 每者[者, 型, '錯'])))
    if 出檔:
        json.dump(列, open(出檔, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if __name__ == '__main__':
    a = sys.argv[1:]
    出檔 = a.pop(a.index('--出') + 1) if '--出' in a else None
    a = [x for x in a if x != '--出']
    題們 = 載帳(a[2]) if a[1] == '--帳' else 載(a[1], a[2])
    收貨(題們) if a[0] == '收貨' else 備援(題們, 出檔)
