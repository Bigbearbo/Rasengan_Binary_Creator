# -*- coding: utf-8 -*-
from 基本 import 查

def 用上幾台(寫) -> set:
    料 = 寫.料
    for 號, v in 料.動.items():
        主, 受 = (料.誰(號, '主'), 料.誰(號, '受'))
        if not v['原形'].isascii() or '要用上幾個' not in 查.字的用處(v['原形']) or len(主) != 1 or (len(受) != 1) or (主[0] not in 料.代) or 料.會做事(主[0]) or (料.詞.get(受[0], {}).get('型別') not in ('車', '容器')):
            continue
        數, 別 = (料.跟的數(受[0]), [k for k in 料.動 if k != 號])
        裝的 = [(x, n) for k in 別 for x in 料.誰(k, '受') if (n := 料.跟的數(x)) is not None]
        if 數 is None or len(別) != len(裝的) or len(別) > 1 or (len(料.數) != 1 + len(裝的)):
            return set()
        for x, n in 裝的:
            寫.筆.寫('裝載', '外', 寫.物(x), 寫.數(n), 角色='要裝')
        寫.筆.寫('裝載', '外', 寫.物(受[0]), 寫.數(數), 角色='要用')
        寫.筆.用到('動作', 0, int(v['位']) + len(v['原字']))
        for k in 別:
            寫.筆.用到('動作', int(料.動[k]['位']), int(料.動[k]['位']) + len(料.動[k]['原字']))
        寫.容量的.add(數['位'])
        寫.說過的動 |= {*料.動}
        return {*料.動}
    return set()
