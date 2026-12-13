# -*- coding: utf-8 -*-
import json
import sys
import time
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import A1八七_量 as 量87
保留 = 量87.保留
_參 = 量87._參
全尺 = '隨機開發,尺二,開發,外池,變形卡,NIM,Orca批8,驗收半,隨機驗收'

def 題們(名):
    if 名 == 'Orca批8':
        import A1九六_量 as 量96
        return 量96.批八()
    return [x for x in 量87.題們(名) if (名, x[0]) not in 量87.排除]

def _判(名, v, g, 步驟):
    if v is None:
        return '拒'
    if 名 == 'Orca批8':
        return '對' if 量87._同(v, g) else '錯'
    import A1倍數表_量 as 倍
    j = 倍._判(名, v, g, 步驟)
    return j if j in ('對', '拒', '差', '壞', '近') else '錯'

def 服務():
    import 服務量測 as 服
    開關 = _參('--開關') or sys.exit('要 --開關 <名>')
    出 = _參('--出') or sys.exit('要 --出 <前綴>')
    尺們 = [x for x in (_參('--尺') or 全尺).split(',') if x]
    前 = int(_參('--前', '0') or 0)
    檔 = 服.連線檔() or sys.exit('沒有服務連線檔')
    A = 服.遠端解(檔, None, {開關: False})
    B = 服.遠端解(檔, A.規則版, {開關: True})
    if A.程式版 != B.程式版:
        sys.exit('兩臂開跑時 code 不同，重來')
    print(f'走服務：程式 {A.程式版[:12]}／規則 {A.規則版[:12]}｜開關 {開關}：A=false B=true', flush=True)
    t0 = time.time()
    計 = Counter()
    摘 = {'開關': 開關, '程式版': A.程式版, '規則版': A.規則版, '尺': {}}
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for 名 in 尺們:
            L = 題們(名)
            if 前:
                L = L[:前]
            ts = time.time()
            print(f'{名}：{len(L)} 題（{ts - t0:.0f} 秒）', flush=True)
            for x in L:
                號, q, g = (x[0], x[1], x[2])
                try:
                    ra = A(q)
                    rb = B(q)
                except Exception as e:
                    print(f"服務失敗（停手，整批重量）最後一題 {名}{('' if 名 in 保留 else ' ' + str(號))}：{type(e).__name__} {e}", flush=True)
                    return 2
                aa = ra.get('答') if ra.get('欄') == '主' else None
                ab = rb.get('答') if rb.get('欄') == '主' else None
                ja, jb = (_判(名, aa, g, ra.get('步驟') or ()), _判(名, ab, g, rb.get('步驟') or ()))
                鍵a = {k: ra.get(k) for k in ('答', '欄', '路', '拒因')}
                鍵b = {k: rb.get(k) for k in ('答', '欄', '路', '拒因')}
                同 = json.dumps(鍵a, ensure_ascii=False, default=str, sort_keys=True) == json.dumps(鍵b, ensure_ascii=False, default=str, sort_keys=True)
                計[名, 'A', ja] += 1
                計[名, 'B', jb] += 1
                計[名, '同' if 同 else '異'] += 1
                if 名 in 保留:
                    continue
                if not 同:
                    print(f"  [異] {名} {號} A={aa}({ja},{ra.get('欄')}) B={ab}({jb},{rb.get('欄')})｜{q[:120]}", flush=True)
                f.write(json.dumps({'尺': 名, '題號': 號, '同': 同, 'A': 鍵a, 'B': 鍵b, 'jA': ja, 'jB': jb}, ensure_ascii=False, default=str) + '\n')
                f.flush()
            摘['尺'][名] = {'題': len(L), '秒': round(time.time() - ts), 'A': {j: 計[名, 'A', j] for j in ('對', '錯', '拒', '差', '壞', '近')}, 'B': {j: 計[名, 'B', j] for j in ('對', '錯', '拒', '差', '壞', '近')}, '同': 計[名, '同'], '異': 計[名, '異']}
            print(f"  {名} 完：{摘['尺'][名]}", flush=True)
    摘['秒'] = round(time.time() - t0)
    Path(出 + '_摘要.json').write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'== 開關 {開關}（程式 {A.程式版[:12]}）==')

    def 欄(d):
        多 = ''.join((f'／{k} {d[k]}' for k in ('差', '壞', '近') if d.get(k)))
        return f"{d['對']}/{d['錯']}/{d['拒']}{多}"
    for 名, s in 摘['尺'].items():
        print(f"{名}：A 對/錯/拒 {欄(s['A'])}｜B {欄(s['B'])}｜逐題同 {s['同']} 異 {s['異']}（差＝捨去體例差、壞＝題壞、近＝四捨五入差，不算錯）")
    print(f"完成 {摘['秒']} 秒")
    return 0
if __name__ == '__main__':
    if '--服務' not in sys.argv:
        sys.exit(__doc__)
    sys.exit(服務())
