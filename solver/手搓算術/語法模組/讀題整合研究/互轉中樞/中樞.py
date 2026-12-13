# -*- coding: utf-8 -*-
import collections, json, re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '讀題整合研究' / 'A方向', MOD / '分層', HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 逐句量尺 as Q
import 對照正版卡 as C
保留批次 = set(range(25, 33))

def 保留題號():
    out = set()
    for f in (MOD / '正版卡').glob('批次*_寫手*.jsonl'):
        m = re.match('批次(\\d+)_', f.name)
        if m and int(m.group(1)) in 保留批次:
            for l in f.read_text(encoding='utf-8').splitlines():
                if l.strip():
                    out.add(json.loads(l)['題號'])
    return out

def _路(q, n, 路):
    row = Q._多路(q, 路).get(n) or {}
    return list((row.get('路') or {}).get(路[0]) or [])

def 讀_卡(句, q, n, 全句):
    return _路(q, n, ('卡',))

def 讀_構式(句, q, n, 全句):
    return _路(q, n, ('構式',))

def 讀_W109(句, q, n, 全句):
    return _路(q, n, ('W109',))

def _主體(q):
    import 逐句多路 as M
    nm = {x.lower() for x in re.findall('\\b[A-Z][a-z]+\\b', q) if M._人名(x.lower(), q) and (not re.fullmatch(M._句首, x.lower()))}
    return next(iter(nm)) if len(nm) == 1 else None

def 讀_場景(句, q, n, 全句):
    import 場景句 as SC
    r = SC.讀(句, q, _主體(q))
    return list(r or [])
_正快 = {}

def 讀_正規化構式(句, q, n, 全句):
    import 說法正規化 as N, 逐句多路 as M
    k = (q, n)
    if k in _正快:
        return _正快[k]
    out = []
    try:
        s2, log = N.正規化(句)
        if log:
            qs = 全句[-1] if 全句 and 全句[-1].rstrip().endswith('?') else ''
            r = M._讀((s2 + ' ' + qs).strip(), ('卡', '構式'))
            for row in r.get('逐句') or []:
                if row.get('問句前段'):
                    continue
                if row.get('判') == '衝突':
                    out = ['衝突()']
                    break
                m = re.match('用\\s*([^＋\\s]+)', row.get('判', ''))
                if m:
                    out += list((row.get('路') or {}).get(m.group(1)) or [])
    except Exception:
        out = []
    _正快[k] = out
    return out

def 讀_正規句(句, q, n, 全句):
    from 分層 import 正規句 as G, 說 as S
    try:
        r = G.讀一句(句)
    except Exception:
        return []
    if not r:
        return []
    return [S.原樣(x) for x in r if isinstance(x, dict) and x.get('概念') not in ('問題', '未讀')]

def 讀_W109波(句, q, n, 全句):
    import W109波讀 as WB
    return WB.讀句(句, q, n, 全句)
_具快 = {}

def 讀_W109具名分送(句, q, n, 全句):
    if q not in _具快:
        out = {}
        try:
            import 逐句多路 as M, 混合入口_W109事件 as WE
            atoms = M._讀(q, ())['原子']
            r = WE.讀(q, atoms)
            if r and r.get('status') == 'ok':
                rows = (r.get('W109事件') or {}).get('來源') or []
                cards = [c for c in r.get('lines') or [] if not c.startswith('ask(')]
                for row, c in zip(rows, cards):
                    out.setdefault(row['句號'], []).append(c.rstrip('.'))
        except Exception:
            out = {}
        _具快[q] = out
    return list(_具快[q].get(n) or [])
影子 = {'W109 波次泛投影（影子）'}
讀法 = {'卡（#340 轉正表）': 讀_卡, '構式': 讀_構式, 'W109 轉接頭': 讀_W109, 'W109 具名分送': 讀_W109具名分送, 'W109 波次泛投影（影子）': 讀_W109波, '場景句': 讀_場景, '說法正規化＋卡構式': 讀_正規化構式, '正規句': 讀_正規句}

def 讀(名, 英文句, 情境):
    f = 讀法[名]
    try:
        r = f(英文句, 情境.get('整題', 英文句), 情境.get('句號', 1), 情境.get('全句') or [英文句])
    except Exception as e:
        return {'未讀': f'例外 {type(e).__name__}'}
    return r if r else {'未讀': '這支讀法沒讀出'}

def _解(lines):
    from 分層 import 正版卡翻譯 as T
    try:
        return C.解(T.翻(list(lines)))
    except Exception:
        return []

def 說_白話(lines):
    from 分層 import 說 as S
    return [S.句說(o, 'en') for o in _解(lines)]

def 說_正規句列式(lines):
    from 分層 import 說正規句 as V
    try:
        return list(V.列式(_解(lines)))
    except Exception:
        return []

def 說_正規句事件(lines):
    from 分層 import 說正規句 as V
    try:
        return list(V.事件(_解(lines)))
    except Exception:
        return []
說法 = {'白話（說.句說）': 說_白話, '正規句列式': 說_正規句列式, '正規句事件': 說_正規句事件}

def 說(名, 資訊句們):
    try:
        return 說法[名](資訊句們) or []
    except Exception:
        return []

def _正(lines):
    return tuple(sorted((re.sub('\\s+', '', str(x).lower()).rstrip('.') for x in lines)))

def 資料(前=None):
    pairs, _b2, _常, _問 = Q.對照(前)
    hold = 保留題號()
    dev = [p for p in pairs if p['題'] not in hold]
    return (dev, len(pairs) - len(dev))

def _主概(p):
    objs = _解(p['卡行'])
    return objs[0].get('概念') if objs else '?'

def 量全部(前=None):
    t0 = time.time()
    dev, 濾掉 = 資料(前)
    print(f'開發句 {len(dev)}（另濾掉批次 25～32 的 {濾掉} 句）', flush=True)
    讀出 = {nm: [] for nm in 讀法}
    統計 = {}
    for nm, f in 讀法.items():
        c = collections.Counter()
        t1 = time.time()
        for p in dev:
            try:
                out = [str(x) for x in f(p['原句'], p['整題'], p['句號'], p['全句']) or []]
            except Exception:
                out = []
            讀出[nm].append(out)
            r = Q.判句(out, p['卡行'])
            if r:
                c[r] += 1
        統計[nm] = {**Q._比(c), '秒': round(time.time() - t1, 1)}
        print(f'  {nm}: {統計[nm]}', flush=True)

    def 錯率(nm):
        s = 統計[nm]
        出 = s['一致'] + s['部分'] + s['讀錯']
        return (s['讀錯'] / 出 if 出 else 1.0, -s['一致'])
    序 = sorted((nm for nm in 讀法 if nm not in 影子), key=錯率)
    合 = {'優先序合併': collections.Counter(), '兩支以上一致才收': collections.Counter()}
    衝突數 = 0
    全沒讀 = []
    例 = []
    for i, p in enumerate(dev):
        cands = [(nm, 讀出[nm][i]) for nm in 序 if 讀出[nm][i]]
        if not cands:
            全沒讀.append(p)
            for k in 合:
                r = Q.判句([], p['卡行'])
                if r:
                    合[k][r] += 1
            continue
        組 = collections.Counter((_正(v) for _, v in cands))
        if len(組) > 1:
            衝突數 += 1
        pick = cands[0][1]
        r = Q.判句(pick, p['卡行'])
        if r:
            合['優先序合併'][r] += 1
        top, cnt = 組.most_common(1)[0]
        agree = next((v for _, v in cands if _正(v) == top), []) if cnt >= 2 else []
        r2 = Q.判句(agree, p['卡行'])
        if r2:
            合['兩支以上一致才收'][r2] += 1
        if len(cands) >= 2 and len(例) < 5:
            例.append({'題': p['題'], '原句': p['原句'], '各支': {nm: v for nm, v in cands}, '取': pick, '卡行': p['卡行'], '判': r})
    群 = collections.Counter()
    群例 = collections.defaultdict(list)
    for p in 全沒讀:
        k = f"{_主概(p)}｜{'＋'.join(p['標籤'])}"
        群[k] += 1
        if len(群例[k]) < 2:
            群例[k].append({'題': p['題'], '原句': p['原句'], '卡行': p['卡行'][:2]})
    缺口 = [{'群': k, '句數': n, '例': 群例[k]} for k, n in 群.most_common(10)]
    圓回 = 量圓回(dev[:600] if 前 is None else dev)
    return {'開發句': len(dev), '濾掉保留句': 濾掉, '各支': 統計, '優先序': 序, '合併': {k: Q._比(v) for k, v in 合.items()}, '多支衝突句': 衝突數, '全沒讀句': len(全沒讀), '缺口前10': 缺口, '例': 例, '圓回': 圓回, '秒': round(time.time() - t0, 1)}

def 量圓回(dev):
    by題 = collections.defaultdict(list)
    for p in dev:
        by題[p['題']].append(p)
    res = {}
    for snm in 說法:
        c = {rnm: collections.Counter() for rnm in 讀法}
        說不出 = 0
        for k, ps in by題.items():
            句們, 對 = ([], [])
            for p in ps:
                en = 說(snm, p['卡行'])
                if not en:
                    說不出 += 1
                    continue
                s = ' '.join((x.strip().rstrip('.') + '.' for x in en if str(x).strip()))
                句們.append(s)
                對.append(p)
            if not 句們:
                continue
            qs = ps[0]['全句'][-1] if ps[0]['全句'][-1].rstrip().endswith('?') else ''
            整 = ' '.join(句們 + ([qs] if qs else []))
            import 共用前處理 as P
            全 = P.sentences(整)
            for s, p in zip(句們, 對):
                hit = [i + 1 for i, x in enumerate(全) if x.strip().rstrip('.') and s.startswith(x.strip().rstrip('.'))]
                for rnm, f in 讀法.items():
                    out = []
                    for n in hit or []:
                        try:
                            out += [str(x) for x in f(全[n - 1], 整, n, 全) or []]
                        except Exception:
                            pass
                    r = Q.判句(out, p['卡行'])
                    if r:
                        c[rnm][r] += 1
        res[snm] = {'說不出句': 說不出, **{rnm: Q._比(v) for rnm, v in c.items()}}
        print(f'  圓回 {snm}: ' + '；'.join((f"{r} 一致 {v['一致%']}%" for r, v in res[snm].items() if isinstance(v, dict))), flush=True)
    return res

def 寫報告(R, path):
    L = ['# 互轉中樞 v0 量測（正版卡開發，逐句；濾掉批次 2、批次 25～32）', '', f"開發句 {R['開發句']}；濾掉保留句 {R['濾掉保留句']}；總秒 {R['秒']}", '', '## 各支讀法（一致＝每行都中；部分；讀錯；沒讀）', '', '| 讀法 | 覆蓋% | 一致% | 部分% | 讀錯% | 一致 | 讀錯 |', '|---|---|---|---|---|---|---|']
    for nm, s in sorted(R['各支'].items(), key=lambda kv: -kv[1]['一致']):
        L.append(f"| {nm} | {round(100 - s['沒讀%'], 1)} | {s['一致%']} | {s['部分%']} | {s['讀錯%']} | {s['一致']} | {s['讀錯']} |")
    L += ['', f"優先序（錯率低→高）：{' ＞ '.join(R['優先序'])}", '', '## 合併', '', '| 合併法 | 覆蓋% | 一致% | 部分% | 讀錯% |', '|---|---|---|---|---|']
    for k, s in R['合併'].items():
        L.append(f"| {k} | {round(100 - s['沒讀%'], 1)} | {s['一致%']} | {s['部分%']} | {s['讀錯%']} |")
    L += ['', f"多支都讀出但彼此不一致的句：{R['多支衝突句']}；各支都沒讀出：{R['全沒讀句']}", '', '## 各支都讀不出的前 10 群（卡行主概念｜句型標籤）', '']
    for g in R['缺口前10']:
        L.append(f"- {g['群']}：{g['句數']} 句；例 {g['例'][0]['題']}「{g['例'][0]['原句'][:90]}」→ {g['例'][0]['卡行'][:1]}")
    L += ['', '## 說 → 讀 圓回（前 600 句所屬題；每支說法說出英文，各支讀法讀回，對原卡行）', '']
    for snm, v in R['圓回'].items():
        L.append(f"- {snm}（說不出 {v['說不出句']} 句）：" + '；'.join((f"{r} 一致 {s['一致%']}%／錯 {s['讀錯%']}%" for r, s in v.items() if isinstance(s, dict))))
    L += ['', '## 實例（多支讀出）', '']
    for e in R['例'][:3]:
        L.append(f"- {e['題']}「{e['原句']}」")
        for nm, v in e['各支'].items():
            L.append(f'  - {nm}：{v}')
        L.append(f"  - 取：{e['取']}；卡行：{e['卡行']}；判：{e['判']}")
    Path(path).write_text('\n'.join(L) + '\n', encoding='utf-8')

def main():
    前 = None
    if '--前' in sys.argv:
        前 = int(sys.argv[sys.argv.index('--前') + 1])
    R = 量全部(前)
    tag = f'_前{前}' if 前 else ''
    (HERE / f'result_互轉中樞{tag}.json').write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    寫報告(R, HERE / f'RESULT{tag}.md')
    print('完成', R['合併'], R['秒'], flush=True)
if __name__ == '__main__':
    main()
