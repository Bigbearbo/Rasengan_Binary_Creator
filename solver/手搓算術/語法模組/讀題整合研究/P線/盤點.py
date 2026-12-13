# -*- coding: utf-8 -*-
import collections, importlib, json, re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '讀題整合研究' / 'A方向', MOD / '分層', HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 逐句量尺 as Q
import 取題
_頭 = re.compile('\\s*(?:\\d+\\.\\s*)?([a-zA-Z_]+)\\(')
_買賣 = {'buy', 'sell', 'spend', 'pay', 'order', 'earn', 'cost'}
_移轉 = {'give', 'transfer', 'take', 'donate', 'send', 'receive', 'lose', 'eat', 'use'}
_比例 = {'subset', 'rest', 'percent', 'discount', 'ratio', 'cut', 'share', 'split'}

def 群(句, 卡行):
    s = 句.lower()
    heads = [_頭.match(l).group(1) if _頭.match(l) else '?' for l in 卡行]
    body = ' '.join((re.sub('"(?:[^"\\\\]|\\\\.)*".*$', '', l) for l in 卡行))
    if re.match('\\s*(if|when|after|before|since|once|while)\\b', s) or re.search(',\\s*(if|when)\\b', s):
        return '條件'
    if re.search('mul\\((?:[\\d/.]+|\\w+), *(?:have|price|rate|age|speed|[a-z_]+)\\(', body) and re.search('\\b(twice|thrice|double|triple|half|times|as (many|much)|third|quarter|fourth|fifth|percent|%)\\b', s) and ('than' not in s):
        return '倍數'
    if re.search('\\bthan\\b|\\bas (many|much|long|old)\\b', s) or re.search('(add|sub)\\((?:have|price|rate|age|speed)\\(', body):
        return '比較'
    h = heads[0]
    if h == 'equation':
        return '方程'
    if h in ('rate',) or (re.search('\\b(per|each|every|a day|a week|an hour|a month|a year)\\b', s) and h in ('have', 'rate')):
        return 'rate'
    if h == 'price':
        return 'price'
    if h in _買賣:
        return 'buy'
    if h in _移轉 or h == 'change':
        return 'change／移轉'
    if h in _比例:
        return '比例'
    if h == 'have':
        if re.search('\\b(yesterday|today|tomorrow|ago|initially|originally|at first|now|last|next|monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|then|later)\\b', s):
            return '時點'
        return 'have'
    return '其他動詞（' + h + '）' if h != '?' else '其他'

def 大群(g):
    return '其他動詞' if g.startswith('其他動詞') else g

def main():
    a = sys.argv[1:]
    名 = next((x.split('=', 1)[1] for x in a if x.startswith('--名=')), '主線現況')
    前 = next((int(x.split('=', 1)[1]) for x in a if x.startswith('--前=')), None)
    spec = next((a[i + 1] for i, x in enumerate(a) if x == '--讀題器'), None)
    sys.path.insert(0, '__internal__/團隊系統')
    from 排程守門 import 守門
    who = next((x.split('=', 1)[1] for x in a if x.startswith('--who=')), 'P線第一任')
    守門(who, f'P線 盤點 逐句讀出率（{名}）', mb=900, 分=15)
    判 = Q.判句
    if '--判句=正規' in a:
        sys.path.insert(0, str(MOD / '正版卡' / '老實卡'))
        import 正規化卡 as NC
        判 = NC.判句
    fn = Q.共用程式讀題
    if spec:
        m, f = spec.split(':')
        fn = getattr(importlib.import_module(m), f)
    t0 = time.time()
    pairs, b2, 常識, 問 = Q.對照(前)
    dev = [p for p in pairs if not 取題.是保留(p['題'])]
    hold = [p for p in pairs if 取題.是保留(p['題'])] + b2
    tot, by = (collections.Counter(), collections.defaultdict(collections.Counter))
    out = []
    for i, p in enumerate(dev, 1):
        try:
            pred = [str(x) for x in fn(p['原句'], p['整題'], p['句號'], p['全句']) or []]
        except Exception as e:
            pred = []
        r = 判(pred, p['卡行'])
        if r is None:
            continue
        g = 群(p['原句'], p['卡行'])
        tot[r] += 1
        by[大群(g)][r] += 1
        out.append({'題': p['題'], '句號': p['句號'], '原句': p['原句'], '卡行': p['卡行'], '群': g, '讀出': pred[:6], '判': r, '舊判': Q.判句(pred, p['卡行']), '判無時點': NC.判句(pred, p['卡行'], 比時點=False) if '--判句=正規' in a else None})
        if i % 500 == 0:
            print(f'  {i}/{len(dev)} {time.time() - t0:.0f}s {dict(tot)}', flush=True)
    htot = collections.Counter()
    for p in hold:
        try:
            pred = [str(x) for x in fn(p['原句'], p['整題'], p['句號'], p['全句']) or []]
        except Exception:
            pred = []
        r = 判(pred, p['卡行'])
        if r:
            htot[r] += 1
    res = {'名': 名, '讀題器': spec or '逐句量尺.共用程式讀題（逐句多路.讀）', '秒': round(time.time() - t0, 1), '開發': {'題': len({p['題'] for p in dev}), '對齊句': len(dev), '可判句': sum(tot.values()), '一句一行': sum((1 for p in dev if len(p['卡行']) == 1))}, '統計': Q._比(tot), '依群': {g: Q._比(c) for g, c in sorted(by.items(), key=lambda kv: -sum(kv[1].values()))}, '保留（只報總數）': Q._比(htot), '常識行（另計）': 常識, 'ask 行（另計）': 問}
    (HERE / f'逐句_{名}.jsonl').write_text('\n'.join((json.dumps(x, ensure_ascii=False) for x in out)), encoding='utf-8')
    old = {}
    f = HERE / 'result_盤點.json'
    if f.exists():
        old = json.loads(f.read_text(encoding='utf-8'))
    old[名] = res
    f.write_text(json.dumps(old, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: res[k] for k in ('開發', '統計', '保留（只報總數）')}, ensure_ascii=False))
    for g, v in res['依群'].items():
        print(f"  {g:12s} {v['句數']:5d} 一致 {v['一致%']:5.1f}% 部分 {v['部分%']:5.1f}% 讀錯 {v['讀錯%']:5.1f}% 沒讀 {v['沒讀%']:5.1f}%")
if __name__ == '__main__':
    main()
