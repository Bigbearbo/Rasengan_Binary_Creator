# -*- coding: utf-8 -*-
import collections, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
import 出題D6_比例 as D
M, V, O, Q = (D.M, D.V, D.O, D.Q)
HERE = D.HERE
OUT = HERE / 'result_D7.json'

def 跑(臂名):
    M.例 = True
    M.例3 = True
    M.版標 = 'D7v13'
    金, 誤 = D.目()
    M._目 = lambda: (None, None, None, 金 + 誤)
    M.跑(臂名)

def 判():
    O.只快取 = True
    金, 誤 = D.目()
    sid = lambda p: f"{p['題']}#{p['句號']}"
    表, 例 = ({}, [])
    for 名 in ('qwen', 'ultra', '全否'):
        讀 = {}
        for 版, f in (('v12', f'讀出_D6v12_{名}.json'), ('v13', f'讀出_D7v13_{名}.json')):
            if (HERE / f).exists():
                讀[版] = V._讀(HERE / f, {})
        if len(讀) < 2:
            continue
        for 類 in ['ab', 'rt', '三', 'fe', '他', '全']:
            rs = [p for p in 金 if (類 == '全' or p['類'] == 類) and all((sid(p) in 讀[v] for v in 讀))]
            if not rs:
                continue
            格 = {'句數': len(rs)}
            逐 = {}
            for 版 in ('v12', 'v13'):
                取 = lambda p, 版=版: 讀[版][sid(p)]['行']
                嚴, _ = V.量讀(rs, 取)
                主, 逐主 = V.量讀(rs, 取, M.判主)
                全中 = 出行 = 0
                for p in rs:
                    物, _數 = D.抽比例行(取(p))
                    if 物 is not None:
                        出行 += 1
                        全中 += D.命中(物, p['標答對象'])[0]
                格[版] = {'嚴判': 嚴['總'], '嚴判＋主人': 主['總'], '出比例行': 出行, '比例對象全中': 全中}
                逐[版] = 逐主
            a, b = (逐['v12'], 逐['v13'])
            格['v13對v12（嚴判＋主人）'] = {'救': sum((1 for p in rs if a.get(sid(p)) != '一致' and b.get(sid(p)) == '一致')), '傷': sum((1 for p in rs if a.get(sid(p)) == '一致' and b.get(sid(p)) != '一致'))}
            if 類 == '全' and 名 == 'qwen':
                for p in rs:
                    if a.get(sid(p)) != b.get(sid(p)) and len(例) < 8:
                        例.append({'句': p['原句'], '標答': p['卡行'][0], 'v12': 讀['v12'][sid(p)]['行'], 'v13': 讀['v13'][sid(p)]['行']})
            表[f'{名}｜{類}'] = 格
        誤表 = collections.defaultdict(collections.Counter)
        誤句 = []
        for p in 誤:
            for 版 in ('v12', 'v13'):
                r = 讀.get(版, {}).get(sid(p))
                if r is None:
                    continue
                誤表[p['類']][f'{版}_句數'] += 1
                if any((l.startswith('ratio(') for l in r['行'])):
                    誤表[p['類']][f'{版}_寫出ratio行'] += 1
                    if 版 == 'v13':
                        誤句.append({'句': p['原句'][:120], '行': [l for l in r['行'] if l.startswith('ratio(')]})
        表[f'{名}｜反例集'] = {k: dict(v) for k, v in 誤表.items()}
        表[f'{名}｜v13 仍誤觸發'] = 誤句
    out = {'說明': 'D7：v12（D6 輸出）對 v13；金＝46 比例句、反例集＝D6 重掃的誤觸發句', '表': 表, '例': 例}
    V._存(OUT, out)
    print(json.dumps(out, ensure_ascii=False, indent=1)[:12000])
if __name__ == '__main__':
    if sys.argv[1] == '判':
        判()
    else:
        跑(sys.argv[1])
