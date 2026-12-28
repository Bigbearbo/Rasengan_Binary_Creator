# -*- coding: utf-8 -*-
import re
from 讀者寫行 import 名字

def 記(寫) -> set:
    from 常識 import 結果
    料, 出 = (寫.料, set())
    for m in [m for m in 料.修 if m['位'] and 結果.原字(m['修']) in 結果.對錯字() and (料.動.get(m['號'], {}).get('原形') in 結果.表()['對錯動'])]:
        v, 主 = (料.動[m['號']], 料.誰(m['號'], '主'))
        if re.match(' (?!(?:and|but|on|in|out)\\b)\\w', 料.句[int(m['位']) + len(m['修']):]):
            continue
        數們 = [n for n in 料.數 if int(v['位']) < int(n['位']) < int(m['位']) and int(n['位']) not in 寫.用過]
        if len(主) != 1 or 主[0] == '空' or len(數們) != 1 or (v['情形'] not in ('發生', '沒說')) or (not re.fullmatch('\\d+|x', 數們[0]['值'])):
            continue
        數, 樣 = (數們[0], 名字(int(m['位']), 料.句[int(m['位']):int(m['位']) + len(m['修'])]))
        頭 = 料.起迄(數['跟'])[0] if 數['跟'] in 料.詞 and 料.詞[數['跟']]['位'] != m['位'] else 樣.位
        樣 = 名字(頭, 料.句[頭:樣.位 + len(樣.字)])
        寫.筆.寫('做量', 寫.人(主[0]), v['原字'], 樣.字.replace(' ', '·'), 寫.數(數), 角色='做', 依=(名字(int(v['位']), v['原字']), 樣))
        寫.用過.add(int(數['位']))
        寫.說過的動.add(m['號'])
        寫.筆.用到('樣子', int(數['位']) + len(數['原字']) + 1, 樣.位 + len(樣.字))
        已 = getattr(寫, '對錯', (set(), set()))
        寫.對錯 = ({*已[0], m['號']}, {*已[1], 數['位']})
        出 |= {數['跟'], m['號'], *(k for k, c in {**料.字, **料.詞}.items() if int(v['位']) < int(c['位']) <= int(m['位']))}
    return 出

def 變成哪一半(料, v: str) -> str:
    from 常識 import 兩半
    變 = 料.誰(v, '變成')
    return 變[0] if len(變) == 1 and isinstance(變[0], str) and (變[0] not in 兩半.姿勢()) and 兩半.另一半(變[0]) else ''
