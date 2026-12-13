# -*- coding: utf-8 -*-
import json
import os
import re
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
開關們 = ('格式修復', '量綱代指', '距離趟數', '構詞表')
os.environ['格式修復帳'] = '0'
os.environ['構詞表_寫'] = '0'

def _設(開的):
    for k in 開關們:
        os.environ[k] = '1' if k in 開的 else '0'

def _判(r, g):
    if r.get('status') != 'ok':
        return '拒'
    return '對' if 量87._同(r.get('value'), g) else '錯'

def _解(ER, q):
    try:
        return ER.解(q)
    except Exception as e:
        return {'status': 'refuse', '拒因': f'例外 {e}'}

def _構詞觸發(ER, A80, q):
    字們 = set(re.findall('\\b[a-z]{3,}\\b', q.lower()))
    新, 舊 = ([], [])
    for 臂, 存 in (('1', 新), ('0', 舊)):
        os.environ['構詞表'] = 臂
        存.extend(((ER._s(w), ER._單(w), A80._複(w)) for w in sorted(字們)))
    os.environ['構詞表'] = '0'
    return [w for w, a, b in zip(sorted(字們), 新, 舊) if a != b]

def main():
    sys.path.insert(0, '__internal__/團隊系統')
    import 排程守門
    排程守門.守門('格式修復線第一任', '格式修復／量綱代指／構詞表 兩臂（函式級 外池／開發／隨機開發 觸發子集）', mb=900, 分=60)
    _設(())
    import 英文讀解 as ER
    import 英文讀解_格式修復 as F
    import 英文讀解_代指段 as D
    import 英文讀解_A1八十 as A80
    尺們 = (量87._參('--尺') or '外池,開發,隨機開發').split(',')
    項們 = (量87._參('--項') or '格式修復,量綱代指,構詞表').split(',')
    出 = 量87._參('--出')
    fo = open(出, 'w', encoding='utf-8') if 出 else None
    總 = {k: Counter() for k in 項們}
    for 名 in 尺們:
        if 名 in 量87.保留:
            continue
        t0 = time.time()
        for x in 量87.題們(名):
            號, q, g = (x[0], x[1], x[2])
            if (名, 號) in 量87.排除:
                continue
            觸 = {}
            if '格式修復' in 項們 and F.修(q)[1]:
                觸['格式修復'] = ('格式修復',)
            if '量綱代指' in 項們:
                q2 = F.修(q)[0]
                try:
                    a2 = D.量綱代指(q2)[0]
                    b2 = D.距離趟數(a2)[0]
                except Exception:
                    a2 = b2 = q2
                if b2 != q2:
                    觸['量綱代指'] = ('量綱代指', '距離趟數')
            if '構詞表' in 項們:
                w = _構詞觸發(ER, A80, q)
                if w:
                    觸['構詞表'] = ('構詞表',)
            if not 觸:
                continue
            _設(())
            a = _解(ER, q)
            ja = _判(a, g)
            for 項, 開的 in 觸.items():
                _設(開的)
                b = _解(ER, q)
                _設(())
                jb = _判(b, g)
                總[項][ja, jb] += 1
                if fo:
                    fo.write(json.dumps({'尺': 名, '號': 號, '項': 項, '關': ja, '開': jb, '關答': a.get('value'), '開答': b.get('value'), '標': g, '通報': [s for s in b.get('通報') or [] if str(s).startswith(('修復', '代指', '距離'))], '題': q}, ensure_ascii=False, default=str) + '\n')
                    fo.flush()
                if ja != jb:
                    print(f"  [{項}] {名} {號} 關={ja} 開={jb} 答={b.get('value')} 標={g}｜{q[:150]}", flush=True)
        print(f'{名} 完（{time.time() - t0:.0f} 秒）', flush=True)
    for 項, c in 總.items():
        n = sum(c.values())
        轉 = '、'.join((f'{k[0]}→{k[1]} {v}' for k, v in c.items() if k[0] != k[1])) or '無'
        救 = sum((v for k, v in c.items() if k[1] == '對' and k[0] != '對'))
        壞 = sum((v for k, v in c.items() if k[0] == '對' and k[1] != '對')) + sum((v for k, v in c.items() if k[0] == '拒' and k[1] == '錯'))
        print(f'【{項}】觸發 {n} 題｜轉移：{轉}｜救 {救}｜新錯／退步 {壞}', flush=True)
if __name__ == '__main__':
    main()
