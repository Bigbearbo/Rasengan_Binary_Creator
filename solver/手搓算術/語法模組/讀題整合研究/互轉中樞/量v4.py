# -*- coding: utf-8 -*-
import collections, hashlib, json, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 中樞 as H
import v4讀 as V
Q = H.Q
V4名 = 'v4 讀題器（Kaggle 1.5B）'
V4無守 = 'v4 讀題器（無外來數守門）'

def 句型(p):
    return (p.get('標籤') or ['單純'])[0]

def 半(pid):
    return int(hashlib.md5(pid.encode()).hexdigest(), 16) % 2

def main():
    前 = int(sys.argv[sys.argv.index('--前') + 1]) if '--前' in sys.argv else None
    t0 = time.time()
    dev, 濾掉 = H.資料()
    tr = V.訓練題號()
    un = [p for p in dev if p['題'] not in tr]
    if 前:
        un = un[:前]
    print(f"開發句 {len(dev)}；v4 沒看過 {len(un)} 句／{len({p['題'] for p in un})} 題", flush=True)
    讀法 = {nm: f for nm, f in H.讀法.items() if nm not in H.影子}
    讀出 = {}
    for nm, f in 讀法.items():
        t1 = time.time()
        L = []
        for p in un:
            try:
                L.append([str(x) for x in f(p['原句'], p['整題'], p['句號'], p['全句']) or []])
            except Exception:
                L.append([])
        讀出[nm] = L
        print(f'  {nm} {time.time() - t1:.0f}s', flush=True)
    讀出[V4無守] = [V.讀_v4(p['原句'], p['整題'], p['句號'], p['全句'], 題號=p['題'], 守門=False) for p in un]
    讀出[V4名] = [V.讀_v4(p['原句'], p['整題'], p['句號'], p['全句'], 題號=p['題'], 守門=True) for p in un]
    判 = {nm: [Q.判句(L[i], un[i]['卡行']) for i in range(len(un))] for nm, L in 讀出.items()}
    各支 = {nm: Q._比(collections.Counter((x for x in J if x))) for nm, J in 判.items()}

    def 錯率序(名們, idx):

        def k(nm):
            c = collections.Counter((判[nm][i] for i in idx if 判[nm][i]))
            出 = c['一致'] + c['部分'] + c['讀錯']
            return (c['讀錯'] / 出 if 出 else 1.0, -c['一致'])
        return sorted(名們, key=k)
    全 = list(range(len(un)))
    v0名 = [nm for nm in 讀法]
    v1名 = v0名 + [V4名]

    def 優先合併(名們, idx, 序):
        c = collections.Counter()
        for i in idx:
            pick = next((nm for nm in 序 if 讀出[nm][i]), None)
            r = 判[pick][i] if pick else Q.判句([], un[i]['卡行'])
            if r:
                c[r] += 1
        return c
    合 = {}
    合['A v0 讀法（優先序）'] = Q._比(優先合併(v0名, 全, 錯率序(v0名, 全)))
    合['A v0＋v4（優先序）'] = Q._比(優先合併(v1名, 全, 錯率序(v1名, 全)))
    挑表 = {}
    cB = {'v0': collections.Counter(), 'v0＋v4': collections.Counter()}
    for 名組, 名們 in (('v0', v0名), ('v0＋v4', v1名)):
        for 選半 in (0, 1):
            選 = [i for i in 全 if 半(un[i]['題']) == 選半]
            量 = [i for i in 全 if 半(un[i]['題']) != 選半]
            後備 = 錯率序(名們, 選)
            表 = {}
            for t in {句型(un[i]) for i in 全}:
                ii = [i for i in 選 if 句型(un[i]) == t]
                if len(ii) < 5:
                    表[t] = 後備
                    continue

                def 分(nm):
                    c = collections.Counter((判[nm][i] for i in ii if 判[nm][i]))
                    return c['一致'] - 2 * c['讀錯']
                好 = sorted(名們, key=lambda nm: -分(nm))
                表[t] = [nm for nm in 好 if 分(nm) > 0] + [nm for nm in 後備 if 分(nm) > 0 and nm not in 好[:0]]
                表[t] = list(dict.fromkeys(表[t]))
            for i in 量:
                序 = 表.get(句型(un[i]), 後備)
                pick = next((nm for nm in 序 if 讀出[nm][i]), None)
                r = 判[pick][i] if pick else Q.判句([], un[i]['卡行'])
                if r:
                    cB[名組][r] += 1
            挑表[f'{名組}｜選半{選半}'] = {t: v[:3] for t, v in 表.items()}
    合['B v0 讀法（依句型，交叉）'] = Q._比(cB['v0'])
    合['B v0＋v4（依句型，交叉）'] = Q._比(cB['v0＋v4'])
    守 = {'無守門': 各支[V4無守], '有守門': 各支[V4名]}
    例 = []
    for i, p in enumerate(un):
        if 判[V4無守][i] == '讀錯' and (not 讀出[V4名][i]) and (len(例) < 2):
            例.append({'類': '外來數守門擋下', '題': p['題'], '原句': p['原句'], 'v4': 讀出[V4無守][i], '外來數': V.外來數(p['原句'], 讀出[V4無守][i]), '卡行': p['卡行']})
    for i, p in enumerate(un):
        if 判[V4名][i] == '一致' and all((判[nm][i] != '一致' for nm in v0名)) and (len(例) < 4):
            例.append({'類': '只有 v4 讀對', '題': p['題'], '原句': p['原句'], 'v4': 讀出[V4名][i], '卡行': p['卡行']})
    R = {'開發句': len(dev), 'v4沒看過句': len(un), '題數': len({p['題'] for p in un}), '濾掉保留句': 濾掉, '各支': 各支, 'v4守門前後': 守, '合併': 合, '依句型挑表': 挑表, '例': 例, '秒': round(time.time() - t0, 1)}
    out = HERE / ('result_互轉中樞_v4.json' if not 前 else f'result_互轉中樞_v4_前{前}.json')
    out.write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: R[k] for k in ('v4沒看過句', '各支', 'v4守門前後', '合併')}, ensure_ascii=False, indent=1))
    return R
if __name__ == '__main__':
    main()
