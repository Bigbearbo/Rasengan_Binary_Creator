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
import 題文正規
import A1八七_量 as 量87
import 事件句正規_量 as 量6
開關們 = ['英文讀解_事件時點', '英文讀解_分別投影', '英文讀解_單份指涉', '英文讀解_均分範圍', '讀英文十六倒裝場', '讀英文十六部分of總', '讀英文十六問句件數']

def _設(關):
    for k in 開關們:
        if 關:
            os.environ[k] = '0'
        else:
            os.environ.pop(k, None)

def _試(f, q):
    try:
        return f(q)
    except Exception:
        return '例外'

def 觸發(q):
    import 英文讀解_事件時點 as A, 英文讀解_分別投影 as B, 英文讀解_單份指涉 as C, 英文讀解_句面還原 as D, 英文讀解_A1九五 as F
    中 = []
    for 名, f in (('事件時點', A.解), ('分別投影', B.解), ('單份指涉', C.解), ('部分of總', D.部分of總)):
        r = _試(f, q)
        if r not in (None, '例外'):
            中.append(名)
    if re.search('(?i)\\b(?:out of|from|into|to|onto|in) (?:a|an|the) ', q):
        _設(True)
        a = _試(D.場存正規, q)
        _設(False)
        if _試(D.場存正規, q) != a:
            中.append('倒裝場')
    問 = 題文正規.切句(q.strip(), '舊無問號')[-1]
    if re.search('(?<![\\w.$])\\d+(?:\\.\\d+)? [a-z]+', 問):
        _設(True)
        a = _試(F.算, q)
        _設(False)
        if str(_試(F.算, q)) != str(a):
            中.append('問句件數')
    return 中

def main():
    sys.path.insert(0, '__internal__/團隊系統')
    import 排程守門
    排程守門.守門('讀英文架構線第十六任', '十六任新零件兩臂（函式級 外池＋train 觸發）', mb=900, 分=40)
    import 英文讀解 as ER
    尺們 = (量87._參('--尺') or '外池,train').split(',')
    出 = 量87._參('--出')
    fo = open(出, 'w', encoding='utf-8') if 出 else None

    def _跑(q, 關):
        _設(關)
        try:
            return ER.解(q)
        except Exception as e:
            return {'status': 'refuse', '拒因': f'例外 {e}'}
        finally:
            _設(False)
    for 名 in 尺們:
        題們 = 量6._train() if 名 == 'train' else [(x[0], x[1], x[2]) for x in 量87.題們(名)]
        計 = Counter()
        t0 = time.time()
        for 號, q, g in 題們:
            if (名, 號) in 量87.排除:
                continue
            中 = 觸發(q)
            if not 中:
                continue
            a = _跑(q, True)
            b = _跑(q, False)
            ja, jb = (量6._判(a, g), 量6._判(b, g))
            計[ja, jb] += 1
            if fo:
                fo.write(json.dumps({'尺': 名, '號': 號, '觸': 中, '關': ja, '關答': str(a.get('value')), '開': jb, '開答': str(b.get('value')), '標': g, '題': q}, ensure_ascii=False, default=str) + '\n')
                fo.flush()
            if ja != jb or a.get('value') != b.get('value'):
                print(f"  {名} {號} {'/'.join(中)} 關={ja}({a.get('value')}) 開={jb}({b.get('value')}) 標={g}｜{q[:150]}", flush=True)
        關 = [sum((v for k, v in 計.items() if k[0] == j)) for j in ('對', '錯', '拒')]
        開 = [sum((v for k, v in 計.items() if k[1] == j)) for j in ('對', '錯', '拒')]
        轉 = '、'.join((f'{k[0]}→{k[1]} {v}' for k, v in 計.items() if k[0] != k[1])) or '無'
        print(f'== {名}（題 {len(題們)}、觸發 {sum(計.values())}，{time.time() - t0:.0f}s）對/錯/拒：關 {關[0]}/{關[1]}/{關[2]}｜開 {開[0]}/{開[1]}/{開[2]}｜{轉}', flush=True)
    if fo:
        fo.close()
if __name__ == '__main__':
    main()
