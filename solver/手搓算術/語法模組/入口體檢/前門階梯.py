# -*- coding: utf-8 -*-
import collections
import json
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
TEAM = '__internal__/團隊系統'
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '英文階梯'):
    sys.path.insert(0, str(p))

def main():
    sys.path.insert(0, TEAM)
    if '--不排程' not in sys.argv:
        from 排程守門 import 守門
        守門('入口體檢', '英文階梯五階×逐句讀前門（單句題統計）', mb=900, 分=40)
    import 題文正規
    import 量階梯 as L
    import 逐句讀 as J
    試 = int(sys.argv[sys.argv.index('--數') + 1]) if '--數' in sys.argv else None
    t0 = time.time()
    out, 表 = ({}, [])
    for 名, rows in L.階們():
        if 試:
            rows = rows[:試]
        res = []
        for k, q, g in rows:
            一句 = len(題文正規.切句(q, '縮寫合併')) == 1
            if '--只單句' in sys.argv and (not 一句):
                continue
            try:
                r = J.讀(q, 算答案=一句)
            except Exception as e:
                r = [{'句': q, '狀態': '例外', '事實行': [], '報告': [f'{type(e).__name__}: {e}']}]
            st = [x['狀態'] for x in r]
            答 = next((x.get('答') for x in r if x.get('答') is not None), None) if 一句 else None
            判 = None
            if 一句:
                判 = '拒' if 答 is None else '對' if g is not None and Fraction(str(答)) == g else '錯'
            res.append({'題號': k, '題': q, '句數': len(題文正規.切句(q, '縮寫合併')), '狀態': st, '單句': 一句, '答': 答, '判': 判, '報告': [x for y in r for x in y['報告']][:4], '拆': r[0].get('拆') if 一句 else None, '事實行': [ln for y in r for ln in y['事實行']][:6]})
        out[名] = res
        n = len(res)
        單 = [x for x in res if x['單句']]
        句總 = sum((len(x['狀態']) for x in res))
        讀 = sum((s == '讀出' for x in res for s in x['狀態']))
        表.append({'階': 名, '題數': n, '逐句讀出': 讀, '逐句總數': 句總, '逐句讀出率%': round(100 * 讀 / max(1, 句總), 1), '整題每句讀出': sum((all((s in ('讀出', '空清單') for s in x['狀態'])) for x in res)), '整題只有一句': len(單), '單句讀出': sum((x['狀態'] == ['讀出'] for x in 單)), '單句答對': sum((x['判'] == '對' for x in 單)), '單句答錯': sum((x['判'] == '錯' for x in 單)), '單句答拒': sum((x['判'] == '拒' for x in 單)), '狀態分布': dict(collections.Counter((s for x in res for s in x['狀態'])))})
        print(表[-1], round(time.time() - t0), 's', flush=True)
    名檔 = 'result_前門階梯_單句.json' if '--只單句' in sys.argv else 'result_前門階梯.json'
    (HERE / 名檔).write_text(json.dumps({'時間': time.strftime('%Y-%m-%d %H:%M:%S'), '表': 表, '逐題': out}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('寫入', 名檔, round(time.time() - t0), '秒')
if __name__ == '__main__':
    main()
