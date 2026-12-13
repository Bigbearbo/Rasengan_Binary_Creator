# -*- coding: utf-8 -*-
import collections, json, sys
from pathlib import Path
分層 = Path(__file__).resolve().parent
if str(分層.parent) not in sys.path:
    sys.path.insert(0, str(分層.parent))
from 取題 import 是保留
for 路, 前 in (('方言', 'result_正版卡全部_方言_只問未知'), ('翻譯', 'result_正版卡全部_只問未知')):
    新 = json.loads((分層 / f'{前}_執行器_路由.json').read_text(encoding='utf-8'))
    舊 = json.loads((分層 / f'{前}.json').read_text(encoding='utf-8'))
    欄 = [c for c in 新['結果'] if '拆不了' not in c]
    路欄, 主欄 = (欄[-1], 欄[-2])
    assert 路欄.endswith('＋路由'), 路欄
    舊主 = [c for c in 舊['結果'] if '拆不了' not in c][-1]
    逐鍵 = next((k for k in 新['結果'][主欄] if k.startswith('逐題')))
    A, B, O = (新['結果'][主欄][逐鍵], 新['結果'][路欄][逐鍵], 舊['結果'][舊主][逐鍵])
    差關 = [k for k in set(A) | set(O) if (A.get(k) or {}).get('判') != (O.get(k) or {}).get('判') or str((A.get(k) or {}).get('值')) != str((O.get(k) or {}).get('值'))]
    print(f'== {路}：關（主欄）vs 現行預設檔 逐題不同 {len(差關)}；逐題鍵＝{逐鍵}')
    t = collections.Counter()
    例 = collections.defaultdict(list)
    ex = json.loads((分層 / f'result_執行器_{路}.json').read_text(encoding='utf-8'))['逐題（只開發）']
    dev = collections.Counter()
    保 = collections.Counter()
    for k in A:
        if k not in ex or 是保留(k.removesuffix('#猜')):
            保['關', (A[k] or {}).get('判')] += 1
            保['開', (B.get(k) or {}).get('判')] += 1
            continue
        a, b = ((A[k] or {}).get('判'), (B.get(k) or {}).get('判'))
        t[a, b] += 1
        dev['關', a] += 1
        dev['開', b] += 1
        if a != b and len(例[a, b]) < 2:
            e = ex.get(k, {})
            例[a, b].append({'題': k, '標': e.get('標'), '主': (A[k] or {}).get('值'), '路由': (B[k] or {}).get('值'), '積木': (B[k] or {}).get('積木'), '候選': {n: s.get('value') for n, s in (e.get('各') or {}).items() if s.get('status') == 'ok'}})
    print('  開發 關', {j: dev['關', j] for j in ('對', '錯', '拒')}, '開', {j: dev['開', j] for j in ('對', '錯', '拒')})
    print('  非開發總數（含保留，只報總數）關', {j: 保['關', j] for j in ('對', '錯', '拒')}, '開', {j: 保['開', j] for j in ('對', '錯', '拒')})
    print('  轉移（只開發）', {f'{a}→{b}': n for (a, b), n in t.items() if a != b})
    for kk, v in 例.items():
        for x in v:
            print('   ', f'{kk[0]}→{kk[1]}', json.dumps(x, ensure_ascii=False)[:400])
