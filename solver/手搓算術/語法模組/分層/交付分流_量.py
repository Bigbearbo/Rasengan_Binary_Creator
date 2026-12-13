# -*- coding: utf-8 -*-
import json
import os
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
旗 = '--不要交付檢查干擾放行'

def _判(r, g):
    if r.get('status') != 'ok':
        return '拒'
    return '對' if 量87._同(r.get('value'), g) else '錯'

def main():
    sys.path.insert(0, '__internal__/團隊系統')
    import 排程守門
    排程守門.守門('守門改通報線第二任', '交付分流兩臂（函式級 外池／開發／隨機開發）', mb=900, 分=40)
    import 英文讀解 as ER
    import 英文讀解_交付分流 as 分
    尺們 = (量87._參('--尺') or '外池,開發,隨機開發').split(',')
    出 = 量87._參('--出')
    fo = open(出, 'w', encoding='utf-8') if 出 else None
    for 名 in 尺們:
        if 名 in 量87.保留:
            continue
        計 = Counter()
        種計 = Counter()
        t0 = time.time()
        for x in 量87.題們(名):
            號, q, g = (x[0], x[1], x[2])
            if (名, 號) in 量87.排除:
                continue
            sys.argv.append(旗)
            try:
                a = ER.解(q)
            except Exception as e:
                a = {'status': 'refuse', '拒因': f'例外 {e}'}
            finally:
                sys.argv.remove(旗)
            ja = _判(a, g)
            b, jb = (a, ja)
            交 = str(a.get('拒因', '')).startswith('資訊丟失（交付檢查）')
            if 交:
                try:
                    b = ER.解(q)
                except Exception as e:
                    b = {'status': 'refuse', '拒因': f'例外 {e}'}
                jb = _判(b, g)
                丟 = a.get('通報') or []
                種 = '+'.join(sorted({分.種類(y) for y in 丟})) or '（無清單）'
                估 = '不答' if a.get('通報答') is None else '對' if 量87._同(a.get('通報答'), g) else '錯'
                種計[種, 估] += 1
                if fo:
                    fo.write(json.dumps({'尺': 名, '號': 號, '種': 種, '估': 估, '通報答': a.get('通報答'), '標': g, '開': b.get('value') if b.get('status') == 'ok' else None, '開判': jb, '通報': 丟, '題': q}, ensure_ascii=False, default=str) + '\n')
                    fo.flush()
                if ja != jb:
                    print(f"  {名} {號} 關={ja} 開={jb} 答={b.get('value')} 標={g}｜{種}｜{q[:140]}", flush=True)
            計[ja, jb] += 1
        關 = [sum((v for k, v in 計.items() if k[0] == j)) for j in ('對', '錯', '拒')]
        開 = [sum((v for k, v in 計.items() if k[1] == j)) for j in ('對', '錯', '拒')]
        轉 = '、'.join((f'{k[0]}→{k[1]} {v}' for k, v in 計.items() if k[0] != k[1])) or '無'
        print(f'== {名}（{sum(計.values())} 題，{time.time() - t0:.0f}s）對/錯/拒：關 {關[0]}/{關[1]}/{關[2]}｜開 {開[0]}/{開[1]}/{開[2]}｜{轉}', flush=True)
        for (種, 估), v in sorted(種計.items(), key=lambda z: -z[1]):
            print(f'   交付檢查拒 種={種} 若放行={估}：{v}', flush=True)
    if fo:
        fo.close()
if __name__ == '__main__':
    main()
