# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
K = HERE.parent / 'Kaggle'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(K / 'v7句到卡'))
sys.argv, _a = (sys.argv[:1] + ['--v9'], sys.argv[1:])
import 評_v8 as E
import 正規化金卡 as N
import 槽位 as S

def 正名(s):
    s = re.sub('\\s+', ' ', s.strip().lower())
    ws = s.split(' ')
    ws[-1] = S.單數(ws[-1])
    return ' '.join(ws)

def 拆行(l):
    t = S.樹(l)
    if isinstance(t, str):
        return None
    ask = t[0] == 'ask' and len(t[1]) == 1 and (not isinstance(t[1][0], str))
    if ask:
        t = t[1][0]
    return (('ask:' if ask else '') + f'{t[0]}/{len(t[1])}', [S.寫(x) for x in t[1]], t[0])

def 逐格(pred, gold, 計):
    P = [x for x in (拆行(l) for l in pred) if x]
    for g in (x for x in (拆行(l) for l in gold) if x):
        計['謂詞'][1] += 1
        計['謂詞:' + g[0]][1] += 1
        cand = [p for p in P if p[0] == g[0]]
        if not cand:
            continue
        p = max(cand, key=lambda p: sum((正名(a) == 正名(b) for a, b in zip(p[1], g[1]))))
        P.remove(p)
        計['謂詞'][0] += 1
        計['謂詞:' + g[0]][0] += 1
        for i, (a, b) in enumerate(zip(p[1], g[1])):
            角 = S.角色名[g[2]][i] if i < len(S.角色名[g[2]]) else '其他'
            組 = {'主體': '人物', '給方': '人物', '收方': '人物', '物': '人物', '值': '數', '時點': '時點'}.get(角, '其他')
            計[組][1] += 1
            計[組][0] += 正名(a) == 正名(b)
            計['角:' + 角][1] += 1
            計['角:' + 角][0] += 正名(a) == 正名(b)

def 角色核對(pred, gold, 計):
    P = [x for x in (拆行(l) for l in pred) if x]
    G = [x for x in (拆行(l) for l in gold) if x]
    N = lambda a: 正名(a)
    for g in G:
        頭 = g[0]
        if 頭 == 'give/4':
            計['移轉:金行'] += 1
            cand = [p for p in P if p[0] == 'give/4']
            if not cand:
                計['移轉:讀出沒有移轉行'] += 1
                if any((p[0].endswith('have/4') or p[0].endswith('change/4') or p[0].endswith('change/3') for p in P)):
                    計['移轉:被讀成擁有／變化'] += 1
                continue
            p = max(cand, key=lambda p: sum((N(a) == N(b) for a, b in zip(p[1], g[1]))))
            P.remove(p)
            ok = [N(p[1][i]) == N(g[1][i]) for i in range(4)]
            計['移轉:給方對'] += ok[0]
            計['移轉:收方對'] += ok[1]
            計['移轉:物對'] += ok[2]
            計['移轉:值對'] += ok[3]
            計['移轉:反向'] += N(p[1][0]) == N(g[1][1]) and N(p[1][1]) == N(g[1][0]) and (not (ok[0] and ok[1]))
            計['移轉:四格全對'] += all(ok)
            計['移轉:給收都對'] += ok[0] and ok[1]
        elif 頭 in ('have/4', 'change/4', 'change/3', 'ask:have/4', 'ask:change/4', 'ask:change/3'):
            組 = '所求' if 頭.startswith('ask') else '擁有變化'
            計[組 + ':金行'] += 1
            cand = [p for p in P if p[0] == 頭]
            if not cand:
                continue
            p = max(cand, key=lambda p: sum((N(a) == N(b) for a, b in zip(p[1], g[1]))))
            P.remove(p)
            計[組 + ':主體對'] += N(p[1][0]) == N(g[1][0])
            計[組 + ':物對'] += N(p[1][1]) == N(g[1][1])
            計[組 + ':主體物都對'] += N(p[1][0]) == N(g[1][0]) and N(p[1][1]) == N(g[1][1])

def 鍵(r):
    return (r['set'], r['pid'], r['n'])

def 核對預測(pf, 臂, 評, 預期表):
    評表 = {(r['set'], r['pid'], r['n']): r for r in 評}
    if '_' in 臂:
        if 臂 not in 預期表:
            raise ValueError(f'{pf.name}：預期題句.json 沒有這一臂的清單')
        預期 = [tuple(k) for k in 預期表[臂]]
        if len(set(預期)) != len(預期):
            raise ValueError(f'{pf.name}：預期清單自己有重複')
        外 = [k for k in 預期 if k not in 評表]
        if 外:
            raise ValueError(f'{pf.name}：預期清單有 {len(外)} 句不在評分集：{外[:3]}')
    else:
        預期 = list(評表)
    預期集 = set(預期)
    P, 問 = ({}, [])
    for no, line in enumerate(pf.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip():
            continue
        x = json.loads(line)
        if type(x.get('n')) is not int:
            問.append(f'第 {no} 行 n 不是整數')
            continue
        k = (x.get('set'), x.get('pid'), x['n'])
        if k in P:
            問.append(f'第 {no} 行重複列 {k}')
            continue
        if k not in 預期集:
            if any(((s, k[1], k[2]) in 預期集 for s in ('dev', 'v2'))):
                問.append(f'第 {no} 行錯分區 {k}（同 pid/n 在別的分區）')
            else:
                問.append(f'第 {no} 行範圍外／不在預期清單 {k}')
            continue
        r = 評表[k]
        if x.get('kind', '') != r.get('kind', ''):
            問.append(f"第 {no} 行 kind 不符 {k}：{x.get('kind')} ≠ {r.get('kind', '')}")
            continue
        if not isinstance(x.get('pred'), str):
            問.append(f'第 {no} 行 pred 不是文字 {k}')
            continue
        P[k] = [l for l in x['pred'].splitlines() if l.strip()]
    缺 = [k for k in 預期 if k not in P]
    if 缺:
        問.append(f'缺 {len(缺)} 列：{缺[:3]}')
    if 問:
        raise ValueError(f'{pf.name}（臂 {臂}）核對不過：' + '；'.join(問[:6]))
    return (P, {'預期': len(預期), '實有': len(P), '缺': 0, '重複': 0, '錯分區': 0, '範圍外': 0, '結果': '通過'})

def main(dirs):
    _, 評, 全, _ = S.取資料(n_train=0)
    v9 = json.loads((K / 'v7句到卡' / '結果_v8_v9_noSyn_v9金卡.json').read_text(encoding='utf-8'))
    v9表 = {(s, x['題'], x['句號']): x for 集, s in (('逐句_v2', 'v2'), ('逐句_dev', 'dev')) for x in v9[集]}
    總 = {}
    for d in map(Path, dirs):
        out = {'eval句數': len(評)}
        vs = [v9表.get(鍵(r)) for r in 評]
        vs = [x for x in vs if x]
        out['v9參考（同批句）'] = {'有結果句數': len(vs), '新嚴對%': round(100 * sum((x['新嚴'] == '一致' for x in vs)) / max(1, len(vs)), 1), '寬判對%': round(100 * sum((x['寬判'] == '一致' for x in vs)) / max(1, len(vs)), 1)}
        try:
            預期表 = json.loads((d / '預期題句.json').read_text(encoding='utf-8'))
        except Exception:
            預期表 = {}
        for pf in sorted(d.glob('pred_*.jsonl')):
            臂 = pf.stem[5:]
            P, 核 = 核對預測(pf, 臂, 評, 預期表)
            out.setdefault('預測清單核對', {})[臂] = 核
            子 = 評 if '_' not in 臂 else [r for r in 評 if 鍵(r) in P]
            寬 = 嚴 = 0
            計 = collections.defaultdict(lambda: [0, 0])
            逐 = []
            對表 = {}
            角計 = collections.Counter()
            for r in 子:
                句 = S.拆題(r['prompt'])[1]
                讀 = N.正規v8(P[鍵(r)], 句)
                a, b = E.判(讀, r['gold'])
                寬 += a == '一致'
                嚴 += b == '一致'
                對表[鍵(r)] = b == '一致'
                逐格(讀, r['gold'], 計)
                角色核對(讀, r['gold'], 角計)
                if len(逐) < 6:
                    逐.append({'句': 句, '金': r['gold'], '讀': 讀, '新嚴': b})
            n = max(1, len(子))
            if 子 is not 評:
                基 = d / f"pred_{臂.split('_')[0]}.jsonl"
                if 基.exists():
                    B, 基核 = 核對預測(基, 臂.split('_')[0], 評, 預期表)
                    out.setdefault('同批原臂預測清單核對', {})[臂] = 基核
                    基嚴 = sum((E.判(N.正規v8(B[鍵(r)], S.拆題(r['prompt'])[1]), r['gold'])[1] == '一致' for r in 子))
                    out.setdefault('同批原臂新嚴對%', {})[臂] = round(100 * 基嚴 / n, 1)
                    舊 = HERE / '小樣本輸出_全池' / '預期題句.json'
                    if 舊.exists():
                        舊鍵 = {tuple(k) for k in json.loads(舊.read_text(encoding='utf-8')).get('D_未見', [])}
                        舊子 = [r for r in 子 if 鍵(r) in 舊鍵]
                        基舊 = sum((E.判(N.正規v8(B[鍵(r)], S.拆題(r['prompt'])[1]), r['gold'])[1] == '一致' for r in 舊子))
                        未舊 = sum((E.判(N.正規v8(P[鍵(r)], S.拆題(r['prompt'])[1]), r['gold'])[1] == '一致' for r in 舊子))
                        out.setdefault('舊122句子集', {})[臂] = {'句數': len(舊子), '原臂新嚴對': 基舊, '未見新嚴對': 未舊, '差(未見-原臂)%': round(100 * (未舊 - 基舊) / max(1, len(舊子)), 1)}
            沒讀列 = [r for r in 全 if r['程式'] == '沒讀']
            錯列 = [r for r in 全 if r['程式'] == '讀錯']
            有狀態 = [r for r in 全 if r['程式'] in ('一致', '部分', '沒讀', '讀錯')]
            程式對 = sum((r['程式'] == '一致' for r in 有狀態))
            網補 = sum((對表.get(鍵(r), False) for r in 沒讀列))
            網補錯 = sum((對表.get(鍵(r), False) for r in 錯列))
            out[臂] = {'判句數': len(子), '寬判對%': round(100 * 寬 / n, 1), '新嚴對%': round(100 * 嚴 / n, 1), '逐格錯率%': {k: {'格數': v[1], '錯率%': round(100 * (1 - v[0] / v[1]), 1) if v[1] else None} for k, v in sorted(計.items())}, '角色逐格核對': {**dict(sorted(角計.items())), **{f'{g}:{c}（占金卡行）%': round(100 * 角計[f'{g}:{c}'] / 角計[f'{g}:金行'], 1) for g, cs in (('移轉', ('給方對', '收方對', '物對', '值對', '反向', '四格全對', '給收都對', '讀出沒有移轉行', '被讀成擁有／變化')), ('擁有變化', ('主體對', '物對', '主體物都對')), ('所求', ('主體對', '物對', '主體物都對'))) for c in cs if 角計[f'{g}:金行']}}, '合併讀出': {'範圍內有程式狀態句數': len(有狀態), '程式單獨對': 程式對, '程式→沒讀交網路 對': 程式對 + 網補, '程式→沒讀交網路 %': round(100 * (程式對 + 網補) / max(1, len(有狀態)), 1), '上限：讀錯也交網路 %': round(100 * (程式對 + 網補 + 網補錯) / max(1, len(有狀態)), 1), '程式單獨 %': round(100 * 程式對 / max(1, len(有狀態)), 1)}, '例': 逐}
        (d / '判分.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
        總[str(d)] = {k: {kk: vv for kk, vv in v.items() if kk != '例'} if isinstance(v, dict) else v for k, v in out.items()}
    print(json.dumps(總, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main(_a)
