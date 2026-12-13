# -*- coding: utf-8 -*-
import sys, os, json, collections
這 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 這)
import 逐句閱讀測驗 as X
C = X.C
Q, G = C.官方()
R, 來, 寫 = C.卡們()
from 分層 import 轉換層 as CV
開們 = {'寬': CV.寬, '寬＋事實可不用': dict(CV.寬, 事實可不用=True)}
舊檔 = os.path.join(這, '寬鬆讀_逐題.json')
舊 = json.load(open(舊檔, encoding='utf-8'))
舊逐 = 舊.get('逐題', 舊) if isinstance(舊, dict) else 舊
新逐, 新句判 = X.寬鬆整題(Q, G, R, 寫, 開們)
out = {'說明': 'v2＝寬鬆讀加『每＋時間單位詞→rate』；v1＝原寬鬆讀。只看程式拒的題。', '臂': {}}
for 名 in 開們:
    c1, c2 = (collections.Counter(), collections.Counter())
    修好, 新錯, 新救, 變 = ([], [], [], [])
    for k, v in 新逐.items():
        if v['程式'] != '拒':
            continue
        a = v.get(f'{名}|只程式', {}).get('判')
        b2 = v.get(f'{名}|寬鬆讀', {})
        b1 = 舊逐.get(k, {}).get(f'{名}|寬鬆讀', {})
        c2[f"{a}→{b2.get('判')}"] += 1
        c1[f"{a}→{b1.get('判')}"] += 1
        if b1.get('判') == '錯' and b2.get('判') != '錯':
            修好.append({'題': k, 'v1': b1, 'v2': b2})
        if b2.get('判') == '錯' and b1.get('判') != '錯':
            新錯.append({'題': k, 'v1': b1, 'v2': b2, '行': v.get('寬鬆行', v.get('行'))})
        if b2.get('判') == '對' and b1.get('判') != '對':
            新救.append({'題': k, 'v2': b2})
        if b1.get('判') != b2.get('判'):
            變.append(k)
    out['臂'][名] = {'v1': dict(c1), 'v2': dict(c2), '修好': 修好, '新錯': 新錯, '新救': 新救, '判變題數': len(變)}
    print(名, 'v1', dict(c1))
    print(名, 'v2', dict(c2))
    print('  修好', [x['題'] for x in 修好])
    print('  新錯', [x['題'] for x in 新錯])
    print('  新救', [x['題'] for x in 新救])
c = collections.Counter((x['判'] for x in 新句判)) if isinstance(新句判, list) else 新句判
out['句判_v2'] = dict(c) if isinstance(c, collections.Counter) else str(c)[:500]
print('句判 v2', out['句判_v2'])
json.dump({'總': out, '逐題': 新逐}, open(os.path.join(這, '寬鬆讀v2_逐題.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
