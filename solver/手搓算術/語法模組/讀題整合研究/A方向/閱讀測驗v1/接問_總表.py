# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
_a, sys.argv = (sys.argv, sys.argv[:1])
import 接問閱讀 as J
sys.argv = _a
V = json.loads((HERE / '接問_結果.json').read_text(encoding='utf-8'))['版次']
q1 = json.loads((HERE / 'result_qwen臂.json').read_text(encoding='utf-8'))
v1驗 = json.loads((HERE / '驗收50_v1對照.json').read_text(encoding='utf-8'))
曲線 = [{'版': 'v1（原版：選擇題、一次問完）', '臂': 'qwen', '集': '開發200', '四類': q1['逐句四類'], '對率': round(q1['逐句四類']['對'] / 200, 3), '每句問': q1['平均每句問幾題'], '不叫模型對照': {'對': 91, '錯': 109, '說明': '同問法、每題都選 A'}}]
for k, r in V.items():
    v, 臂, 集 = k.split('|')
    if 臂 != 'qwen' and 臂 != 'nemotron':
        continue
    基 = V.get(f'{v}|全否|{集}') or V.get(f'{v}|先驗|{集}')
    曲線.append({'版': v, '臂': 臂, '集': 集, '提示雜湊': r['提示雜湊'], '四類': r['四類'], '對率': r['對率'], '錯率': r['錯率'], '每句問': r['平均每句問幾題'], '不叫模型對照': 基['四類'] if 基 else None})
for k, c in v1驗.items():
    曲線.append({'版': 'v1', '臂': k.split('|')[1], '集': '驗收50', '四類': c})
best = 'v7'
樣板 = {k: J.版們[best][k] for k in ('頭', '價問', '比問', '變問', '尾')}
樣板['說明'] = '一格一問、短答（yes/no 或一個字），程式驗答案出處。順序：分數／百分比→程式鎖「部」；錢→問「一個的價錢？」；數字自帶 per／each／every／a(n)＋單位（語法排序.鎖定）→程式鎖「率」；有比較字→問 more/less/times；數字旁有減少動詞→問「是不是用掉／失去」；其餘記 have。第 4 個數起繼承同型。驗不過重問一次，再不過拒答。'
例 = None
for x in V[f'{best}|qwen|開發200']['逐句']:
    if x['句'].startswith('Mary bought two pairs of sunglasses'):
        例 = x
重問例 = next((x for x in V['v5|qwen|開發200']['逐句'] if x['句'].startswith('There are enough provisions')), None)
(HERE / '接問_總表.json').write_text(json.dumps({'曲線': 曲線, '最好版': best, '最好版樣板': 樣板, '一問接一問例': 例, '驗不過重問再拒例(v5)': 重問例}, ensure_ascii=False, indent=1), encoding='utf-8')
for c in 曲線:
    print(c['版'], c['臂'], c['集'], c['四類'], c.get('每句問', ''), '對照', c.get('不叫模型對照'))
