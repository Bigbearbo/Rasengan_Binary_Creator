# -*- coding: utf-8 -*-
import collections
import json
import os
import sys
from pathlib import Path
MOD = Path(__file__).resolve().parent.parent
os.chdir(MOD)
sys.path[:0] = [str(MOD), str(MOD / '工具')]

def 主(題檔, 幾=None):
    import 問句讀法
    import 指揮
    import 每句出事實 as M
    import 教材
    import 題面改寫
    成, 敗, 種, 例 = ([], [], collections.defaultdict(collections.Counter), {})
    問源, 問敗 = (collections.Counter(), 0)
    for t in json.load(open(題檔, encoding='utf-8'))[:幾]:
        正題, _, 拒因, _ = 指揮.把題說完整(t['題'])
        if 拒因:
            continue
        題面 = 題面改寫.題面正規化(問句讀法.假設子句入身(題面改寫.題文空白縮成一個(正題)))
        句們 = M._句們(題面)
        if len(句們) < 2:
            continue
        讀者 = M._讀者()
        讀者.子類, 讀者.原文, 讀者.句們 = (M._子類表(句們), 題面, 句們)
        M._讀跡.clear()
        for i, s in enumerate(句們[:-1]):
            前 = len(讀者.簿.事實)
            M._讀一句(讀者, i, s)
            _, 名, 試 = M._讀跡[i]
            if not any((c.isdigit() for c in s)):
                continue
            (成 if 名 else 敗).append(len(試) + bool(名))
            if 名:
                種[名].update({f[0] for f in 讀者.簿.事實[前:]} or {'只記量、沒寫事實'})
                種[名]['句'] += 1
                例.setdefault(名, s[:80])
        讀者.讀問源 = None
        if M._讀問(讀者, 句們[-1]):
            問敗 += 1
        else:
            問源[讀者.讀問源 or '內建問句'] += 1
    全 = 成 + 敗
    print(f'上線：先讀 {len(教材.先讀們())}、內建句型 1、後讀 {len(M._句讀者們() + 教材.讀者們())}')
    print(f'有數的句 {len(全)}：讀懂 {len(成)}（平均問 {sum(成) / max(1, len(成)):.1f} 個讀者）、沒讀懂 {len(敗)}（平均問 {sum(敗) / max(1, len(敗)):.1f}）、合計平均 {sum(全) / max(1, len(全)):.1f}')
    for 名, c in sorted(種.items(), key=lambda x: -x[1]['句']):
        print(f"{名}｜{c['句']} 句｜" + '、'.join((f'{k} {v}' for k, v in c.most_common() if k != '句')) + f'｜例 {例[名]}')
    沒 = [n for n, _ in 教材.先讀們() + [('內建句型', None)] + M._句讀者們() + 教材.讀者們() if n not in 種]
    print('一句都沒讀成的：', '、'.join(沒) or '無')
    print('問句：沒讀懂', 問敗, 問源.most_common())
if __name__ == '__main__':
    主(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None)
