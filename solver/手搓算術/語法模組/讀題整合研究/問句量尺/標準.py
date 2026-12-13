# -*- coding: utf-8 -*-
import sys, re, json, random, collections
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(G)]
from 取題 import 開發題
from 分層 import 拆所求 as S, 正版卡翻譯 as T

def 解(ask):
    m = re.match('\\s*ask\\((have|rate)\\((.*?), (.*?), \\?, ?(.*?)\\)\\)\\.?', ask)
    if m:
        return (m.group(1), m.group(2).strip(), m.group(3).strip(), m.group(4).strip())
    return None
if __name__ == '__main__':
    全 = []
    計 = collections.Counter()
    for t in 開發題():
        try:
            新, 參, 狀 = S.拆卡(T.翻(list(t['卡'])))
        except Exception:
            狀 = '例外'
            新 = []
        if 狀 not in ('拆好', '已是求什麼'):
            計['拆不了'] += 1
            continue
        a = [l for l in 新 if l.lstrip().startswith('ask(')]
        if len(a) != 1:
            計['ask 不是一行'] += 1
            continue
        m = re.search('"([^"]+)"', a[0])
        g = 解(a[0])
        if not m or not g:
            計['問句或形狀不明'] += 1
            continue
        全.append({'題號': t['題號'], '問句': m.group(1), '種': g[0], '主': g[1], '物': g[2], '時': g[3]})
        計['可用'] += 1
    random.Random(1202).shuffle(全)
    out = 全[:300]
    Path(__file__).with_name('標準_300.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(dict(計), '抽', len(out))
    print('時', collections.Counter((x['時'] for x in out)).most_common(12))
    print('主 -／所求', sum((x['主'] in ('-', '所求') for x in out)), '種', collections.Counter((x['種'] for x in out)))
