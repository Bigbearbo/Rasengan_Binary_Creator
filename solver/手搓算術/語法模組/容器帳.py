# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
_空 = json.loads((Path(__file__).resolve().parent / '容器帳.json').read_text(encoding='utf-8'))['空']

def _容器(簿, k, 率):
    if '.' not in str(率[3]):
        主 = next((f[3] for f in 簿.事實 if f[0] == '量' and f[4] == 率[5] and (f[5] == 率[3])), None)
        字 = next((c.get('物') for c in 簿.數格.values() if c.get('格') == 率[4]), None)
        號 = 簿.物.get(字) if 字 else None
        return (主, 號) if 主 and 號 else None
    主 = 率[3].split('.')[0]
    if '.' in str(率[4]):
        甲, 容 = str(率[4]).split('@')[0].split('.')
        return (甲, 容) if 甲 == 主 else None
    值 = 簿.量名.get(率[4])
    for f in reversed(簿.事實[:k]):
        if f[0] == '移轉' and f[2] == 率[2] and (f[4] == 主) and (值 is not None) and (f[6] == 值):
            return (主, f[5])
    return None

def 接(讀者, 句們):
    簿 = 讀者.簿
    名 = {v: k for k, v in 簿.物.items()}
    k = 0
    while k < len(簿.事實):
        率 = 簿.事實[k]
        k += 1
        if 率[0] != '率' or str(率[1]).endswith('內率') or ('.' in str(率[3]) and (not str(率[3]).endswith('.' + str(率[5])))):
            continue
        容 = _容器(簿, k - 1, 率)
        if not 容 or 容[1] == 率[5]:
            continue
        j = k
        while j < len(簿.事實):
            f = 簿.事實[j]
            j += 1
            if f[0] != '移轉' or f[5] != 容[1] or 容[0] not in (f[3], f[4]) or (f[2] <= 率[2]):
                continue
            m = re.search('\\d+', str(f[1]))
            句 = 句們[int(m[0])] if m and int(m[0]) < len(句們) else ''
            容字, 內字 = (名.get(容[1], ''), 名.get(率[5], ''))
            if re.search(f"(?i)\\b(?:{'|'.join(_空)})\\b[a-z ]*\\b{re.escape(容字)}", 句):
                return f'【規則守門】搬的是空的 {容字}，前面說每個都裝了 {內字}'
            裝 = re.search(f'(?i)\\b{re.escape(容字)}(?:e?s)? of (?:the |his |her |their )?([a-z]+)', 句)
            if 裝:
                import 每句出事實
                if 每句出事實._幹(裝[1].lower()) != 每句出事實._幹(內字.split()[-1] if 內字 else ''):
                    continue
            n = f[6]
            if not isinstance(n, str):
                n = 簿.新量名('件')
                簿.量名[n] = f[6]
            g = 簿.新量名('內')
            簿.量名[g] = None
            for 端 in (f[3], f[4]):
                端字 = next((w for w, x in 簿.人.items() if x == 端), 端)
                if 端 != '外' and 端 != 容[0] and (not any((g[0] == '量' and g[3] == 端 and (g[4] == 率[5]) for g in 簿.事實))):
                    x = 簿.新量名('x')
                    簿.量名[x] = None
                    簿.量角色[x] = {'句': int(m[0]) if m else 0, '文': '', '角色': '起始', '由': [], '預設候選': True}
                    簿.事實.insert(j - 1, ('量', f'{f[1]}內始', 0, 端, 率[5], x))
                    讀者.見.add((端字, 內字))
                    j += 1
            簿.事實[j:j] = [('率', f'{f[1]}內率', f[2], g, n, 率[5], 率[6]), ('移轉', f'{f[1]}內', f[2], f[3], f[4], 率[5], g)]
            j += 2
    return None
