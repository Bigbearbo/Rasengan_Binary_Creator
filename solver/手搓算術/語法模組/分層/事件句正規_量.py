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

def _判(r, g):
    if r.get('status') != 'ok':
        return '拒'
    return '對' if 量87._同(r.get('value'), g) else '錯'

def _train():
    p = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    import re
    out = []
    for i, l in enumerate(open(p, encoding='utf-8')):
        if l.strip():
            d = json.loads(l)
            m = re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
            out.append((d.get('id') or f'train-{i}', d['question'], m.group(1).replace(',', '') if m else None))
    return out

def main():
    sys.path.insert(0, '__internal__/團隊系統')
    if True:
        import 排程守門
        排程守門.守門('讀英文架構線第六任', '事件句正規兩臂（函式級 外池全量＋train 觸發）', mb=900, 分=40)
    import importlib
    import 英文讀解 as ER
    旗 = 量87._參('--旗') or '--不要讀解_事件句正規'
    觸 = 量87._參('--觸發') or '英文讀解_事件句正規.觸發'
    模, 函 = 觸.rsplit('.', 1)
    觸發 = getattr(importlib.import_module(模), 函)
    尺們 = (量87._參('--尺') or '外池,train').split(',')
    出 = 量87._參('--出')
    fo = open(出, 'w', encoding='utf-8') if 出 else None

    def _跑(q, 關):
        if 關:
            sys.argv.append(旗)
        try:
            return ER.解(q)
        except Exception as e:
            return {'status': 'refuse', '拒因': f'例外 {e}'}
        finally:
            if 關:
                sys.argv.remove(旗)
    for 名 in 尺們:
        題們 = _train() if 名 == 'train' else [(x[0], x[1], x[2]) for x in 量87.題們(名)]
        全 = 名 != 'train'
        計 = Counter()
        t0 = time.time()
        n觸 = 0
        for 號, q, g in 題們:
            if (名, 號) in 量87.排除:
                continue
            中 = 觸發(q)
            if not 中 and (not 全):
                continue
            a = _跑(q, True)
            ja = _判(a, g)
            if fo and str(a.get('拒因', '')).startswith('資訊丟失（交付檢查）'):
                fo.write(json.dumps({'尺': 名, '號': 號, '拒因': a.get('拒因'), '通報答': a.get('通報答'), '標': g, '題': q}, ensure_ascii=False, default=str) + '\n')
                fo.flush()
            b, jb = (a, ja)
            if 中:
                n觸 += 1
                b = _跑(q, False)
                jb = _判(b, g)
                print(f"  觸 {名} {號} 關={ja}({a.get('value')}) 開={jb}({b.get('value')}) 標={g}｜{q[:150]}", flush=True)
            計[ja, jb] += 1
        關 = [sum((v for k, v in 計.items() if k[0] == j)) for j in ('對', '錯', '拒')]
        開 = [sum((v for k, v in 計.items() if k[1] == j)) for j in ('對', '錯', '拒')]
        轉 = '、'.join((f'{k[0]}→{k[1]} {v}' for k, v in 計.items() if k[0] != k[1])) or '無'
        print(f'== {名}（跑 {sum(計.values())} 題、觸發 {n觸}，{time.time() - t0:.0f}s）對/錯/拒：關 {關[0]}/{關[1]}/{關[2]}｜開 {開[0]}/{開[1]}/{開[2]}｜{轉}', flush=True)
    if fo:
        fo.close()
if __name__ == '__main__':
    main()
