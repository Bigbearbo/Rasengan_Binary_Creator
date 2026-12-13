# -*- coding: utf-8 -*-
import collections, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
K = HERE.parent
sys.path.insert(0, str(K.parents[1] / '分層'))
sys.path.insert(0, str(K / 'v6句到卡'))
sys.path.insert(0, str(HERE))
import 逐句量尺 as Q
from 評_v6 import 新嚴, 時標
import 正規化金卡 as N
C = Q.C
重 = ['真讀錯', '結構不同', '推論行', '名稱字面', '述詞名', 'rate主詞', '時標']

def _根(ws):
    return {Q._根(w) for w in ws if w}

def 行因(g, pool):
    同數 = [p for p in pool if p['數'] == g['數']]
    if not g['數']:
        return '推論行'
    if not 同數:
        return '真讀錯'
    for p in 同數:
        if p['概'] == g['概']:
            if p['概'] == '速率':
                return 'rate主詞'
            if p['字'] and p['字'][0] == '' or (g['字'] and g['字'][0] == ''):
                return '述詞名'
            return '名稱字面'
    for p in 同數:
        if {p['概'], g['概']} == {'速率', '擁有'}:
            return 'rate主詞'
        if p['字'] and p['字'][0] == '' or (g['字'] and g['字'][0] == '') or '目標' in (p['概'], g['概']):
            return '述詞名'
    return '結構不同'

def 句因(x):
    if x['嚴判'] == '一致':
        return '時標'
    pool = [C.摘(o) for o in Q._物(x['讀出'])]
    因 = []
    for g in (C.摘(o) for o in Q._物(x['卡'])):
        hit = next((j for j, p in enumerate(pool) if p['數'] == g['數'] and p['概'] == g['概'] and (not _根(g['字']) or _根(g['字']) & _根(p['字']))), None)
        if hit is not None:
            pool.pop(hit)
            continue
        因.append(行因(g, pool))
    if not 因:
        return '時標'
    return min(因, key=重.index)

def 判(讀, 卡):
    a = Q.判句(讀, 卡)
    if a == '一致' and 時標(讀) != 時標(卡):
        return (a, '讀錯')
    return (a, a)

def main(f):
    r = json.loads(Path(f).read_text(encoding='utf-8'))
    out = {}
    for 組 in ('逐句_v2', '逐句_dev'):
        z = r[組]
        錯 = [x for x in z if 新嚴(x) != '一致']
        c = collections.Counter()
        例 = collections.defaultdict(list)
        for x in 錯:
            k = 句因(x)
            c[k] += 1
            if len(例[k]) < 2:
                例[k].append({'題': f"{x['題']}#{x['句號']}", '句': x['原句'], '讀出': x['讀出'], '卡': [l.split(' "')[0] for l in x['卡']], '判': x['嚴判']})
        前後 = collections.Counter()
        救 = []
        for x in z:
            a, b = 判(N.正規(x['讀出']), N.正規(x['卡']))
            前後['寬一致'] += a == '一致'
            前後['新嚴一致'] += b == '一致'
            前後['寬讀錯'] += a == '讀錯'
            前後['新嚴讀錯'] += b == '讀錯'
            if b == '一致' and 新嚴(x) != '一致' and (len(救) < 4):
                救.append({'題': f"{x['題']}#{x['句號']}", '句': x['原句'], '讀出': N.正規(x['讀出']), '卡': [l.split(' "')[0] for l in N.正規(x['卡'])]})
        n = len(z)
        原新 = sum((新嚴(x) == '一致' for x in z))
        原寬 = sum((x['嚴判'] == '一致' for x in z))
        out[組] = {'句數': n, '錯句': len(錯), '錯因': dict(c), '寫法不一致（前三類）': c['時標'] + c['rate主詞'] + c['述詞名'], '正規化前': {'寬判對%': round(100 * 原寬 / n, 1), '新嚴對%': round(100 * 原新 / n, 1)}, '正規化後': {'寬判對%': round(100 * 前後['寬一致'] / n, 1), '新嚴對%': round(100 * 前後['新嚴一致'] / n, 1), '寬判錯%': round(100 * 前後['寬讀錯'] / n, 1), '新嚴錯%': round(100 * 前後['新嚴讀錯'] / n, 1)}, '例': 例, '正規化救回例': 救}
    (HERE / '結果_v7_錯因.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    for 組, o in out.items():
        print(組, json.dumps({k: v for k, v in o.items() if k not in ('例', '正規化救回例')}, ensure_ascii=False))
    for k, v in out['逐句_v2']['例'].items():
        for e in v:
            print(k, '|', e['題'], e['句'][:70], '| 讀', e['讀出'][:2], '| 卡', e['卡'][:2], '|', e['判'])
    for e in out['逐句_v2']['正規化救回例']:
        print('救', e)
if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else K / 'v6句到卡' / '結果_v6_noSyn.json')
