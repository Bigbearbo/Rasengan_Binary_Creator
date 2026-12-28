# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
from pathlib import Path
根 = Path(__file__).resolve().parent.parent

def 讀題(檔: str) -> list:
    行們 = [x for x in Path(檔).read_text(encoding='utf-8').splitlines() if x.strip()]
    if 檔.endswith('.jsonl'):
        return [str(d.get('題') or d.get('question')) for d in map(json.loads, 行們)]
    return [x.split('|', 1)[1] for x in 行們 if '|' in x]

def 量(題們: list, 概念: str) -> dict:
    import 指揮
    import 描述入口 as 入
    import 螺旋語 as 語
    from 誰自己認 import _式
    式, 記, 原 = (_式(概念), {}, 入.讀一句)

    def 看著讀(句, 讀者們):
        果 = 原(句, 讀者們)
        s = str(句)
        if 式.search(s) and (not s.rstrip().endswith('?')):
            誰 = {str(源[2]) for 行們 in 果 for 源 in 入._源們(行們).values()}
            if any((d['說'] == 概念 and d['誰'] == '交棒' for 行們 in 果 for d in 語.取欄(行們, '用'))):
                誰 = {'交棒'}
            記[s] = ('不懂',) if any((語.取欄(行們, '不懂') for 行們 in 果)) or not 誰 else tuple(sorted(誰))
        return 果
    入.讀一句 = 看著讀
    try:
        for q in 題們:
            if 式.search(q):
                try:
                    入.解(q)
                except Exception as e:
                    記.setdefault(q, ('當掉 ' + type(e).__name__,))
    finally:
        入.讀一句 = 原
    return 記

def main(a: list) -> int:
    取 = lambda 名, 預: a[a.index(名) + 1] if 名 in a else 預
    題 = 讀題(os.path.abspath(a[0]))
    import 指揮
    import 描述入口 as 入
    第, 共 = map(int, 取('--份', '0/1').split('/'))
    記 = 量(題[第::共], 取('--概念', '每一個'))
    類 = {s: '概念層讀完' if set(誰) <= 入.概念層 else '沒人讀懂' if 誰 == ('不懂',) else '漏給 ' + '、'.join((x for x in 誰 if x not in 入.概念層)) for s, 誰 in 記.items()}
    計 = collections.Counter(類.values())
    print(f'交出去 {len(記)} 句：' + '；'.join((f'{k} {v}' for k, v in 計.most_common())))
    for s, k in sorted(類.items(), key=lambda x: x[1]):
        if k != '概念層讀完':
            print(f'  {k}｜{s}')
    return 0
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.path[:0] = [str(根), str(根 / '工具')]
    os.chdir(根)
    sys.exit(main(sys.argv[1:]))
