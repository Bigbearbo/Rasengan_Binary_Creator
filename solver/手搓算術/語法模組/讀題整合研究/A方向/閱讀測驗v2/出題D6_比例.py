# -*- coding: utf-8 -*-
import collections, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_argv = sys.argv
sys.argv = ['x', '判', '例']
sys.path.insert(0, str(HERE))
import 出題D2_疑句 as M
sys.argv = _argv
V, Q, C, O, AQ = (M.V, M.Q, M.C, M.O, M.AQ)
from 建比例句集D6 import 切句
from 取題 import 是保留
import 取題
OUT = HERE / 'result_D6.json'
臂們 = ('qwen', 'ultra', '全否')

def 誤觸發集(金鍵):
    p = 取題.G / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    rows = []
    pat1 = re.compile('\\b\\d+\\s*:\\s*\\d+\\b')
    pat3 = re.compile('\\b(\\d+) ([a-z ]+?) for every (?:one |a |an |1 )?([a-z ]+?)(?:,|\\.|\\?| and )', re.I)
    for i, l in enumerate(p.read_text(encoding='utf-8').splitlines()):
        if not l.strip():
            continue
        d = json.loads(l)
        k = d.get('id') or f'train-{i}'
        if 是保留(k):
            continue
        句們 = 切句(d['question'])
        for n, s in enumerate(句們, 1):
            if (k, n) in 金鍵:
                continue
            clock = bool(pat1.search(s)) and (not re.search('\\bratio\\b|\\bshare|\\bdivid|\\bsplit', s, re.I))
            fe = bool(pat3.search(s))
            if clock or fe:
                rows.append({'題': k, '句號': n, '原句': s, '整題': d['question'], '全句': 句們, '類': '鐘點' if clock else 'rate型 for every', '卡行': [], '標籤': ['誤觸發檢查']})
    return rows

def 目():
    d = json.loads((HERE / '比例句集.json').read_text(encoding='utf-8'))
    金 = d['rows']
    鍵 = {(r['題'], r['句號']) for r in 金}
    return (金, 誤觸發集(鍵))

def 跑(臂名, 版):
    M.例 = 版 == 'v12'
    M.版標 = 'D6' + 版
    金, 誤 = 目()
    M._目 = lambda: (None, None, None, 金 + 誤)
    M.跑(臂名)

def 命中(物, 答對象):
    n = len(答對象)
    根 = lambda w: Q._根(w)
    中 = sum((1 for a, b in zip(物, 答對象) if 根(a) == 根(b)))
    return (中 == n and len(物) == n, 中)

def 抽比例行(行們):
    for l in 行們:
        m = re.match('ratio\\(\\[(.*?)\\], \\[(.*?)\\]\\)', l)
        if m:
            return ([x.strip() for x in m.group(1).split(',')], [x.strip() for x in m.group(2).split(',')])
    return (None, None)

def 判():
    O.只快取 = True
    金, 誤 = 目()
    sid = lambda p: f"{p['題']}#{p['句號']}"
    表 = {}
    例 = []
    for 名 in 臂們:
        讀 = {}
        for 版 in ('v11', 'v12'):
            f = HERE / f'讀出_D6{版}_{名}.json'
            if f.exists():
                讀[版] = V._讀(f, {})
        if len(讀) < 2:
            continue
        for 類 in ['ab', 'rt', '三', 'fe', '他', '全']:
            rs = [p for p in 金 if (類 == '全' or p['類'] == 類) and all((sid(p) in 讀[v] for v in 讀))]
            if not rs:
                continue
            格 = {'句數': len(rs)}
            for 版 in ('v11', 'v12'):
                取 = lambda p, 版=版: 讀[版][sid(p)]['行']
                嚴, 逐嚴 = V.量讀(rs, 取)
                主, 逐主 = V.量讀(rs, 取, M.判主)
                全中 = 半 = 出行 = 0
                for p in rs:
                    物, 數 = 抽比例行(取(p))
                    if 物 is not None:
                        出行 += 1
                        全, _ = 命中(物, p['標答對象'])
                        全中 += 全
                格[版] = {'嚴判': 嚴['總'], '嚴判＋主人': 主['總'], '出比例行': 出行, '比例對象全中': 全中}
                格[版]['_逐主'] = 逐主
            a, b = (格['v11']['_逐主'], 格['v12']['_逐主'])
            格['淨效益（嚴判＋主人）'] = {'救': sum((1 for p in rs if a.get(sid(p)) != '一致' and b.get(sid(p)) == '一致')), '傷': sum((1 for p in rs if a.get(sid(p)) == '一致' and b.get(sid(p)) != '一致'))}
            if 類 == '全' and 名 != '全否' and (len(例) < 4):
                for p in rs:
                    if a.get(sid(p)) != '一致' and b.get(sid(p)) == '一致' and (len(例) < 4) and (p['類'] in ('rt', 'ab')):
                        例.append({'臂': 名, '題': p['題'], '句': p['原句'], '標答': p['卡行'][0], 'v11 讀成': 讀['v11'][sid(p)]['行'], 'v12 讀成': 讀['v12'][sid(p)]['行'], 'v12 步': [s for s in 讀['v12'][sid(p)]['步'] if s.get('格') == '比例']})
            for v in ('v11', 'v12'):
                格[v].pop('_逐主')
            表[f'{名}｜{類}'] = 格
        誤表 = collections.defaultdict(lambda: collections.Counter())
        for p in 誤:
            for 版 in ('v11', 'v12'):
                r = 讀.get(版, {}).get(sid(p))
                if r is None:
                    continue
                誤表[p['類']][f'{版}_句數'] += 1
                if any((l.startswith('ratio(') for l in r['行'])):
                    誤表[p['類']][f'{版}_寫出ratio行'] += 1
        表[f'{名}｜誤觸發檢查'] = {k: dict(v) for k, v in 誤表.items()}
        if 名 == 'qwen':
            表['_誤觸發例'] = [{'句': p['原句'], 'v12 行': 讀['v12'][sid(p)]['行']} for p in 誤 if sid(p) in 讀['v12'] and any((l.startswith('ratio(') for l in 讀['v12'][sid(p)]['行']))][:8]
    out = {'說明': 'D6 比例句集：v11（D4）對 v12（D5 比例格）；標答對象手寫自 GSM8K 標準解', '表': 表, '例': 例}
    V._存(OUT, out)
    print(json.dumps(out, ensure_ascii=False, indent=1)[:9000])
if __name__ == '__main__':
    if sys.argv[1] == '判':
        判()
    else:
        跑(sys.argv[1], sys.argv[2])
