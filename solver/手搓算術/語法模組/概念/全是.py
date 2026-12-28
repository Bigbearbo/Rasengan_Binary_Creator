# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
_整群 = frozenset({'全部', '每一個'})

def 讀(句: str) -> list:
    import 載入
    import 集合讀者
    import 接基本行
    from 基本.查 import 字的用處
    底 = 接基本行.基本行(句)
    取 = lambda 種: 語.取欄(底, 種)
    動們, 角 = ([d for d in 取('動') if d['位'] != ''], 取('角'))
    if len(動們) != 1 or 動們[0]['情形'] not in ('發生', '沒做') or 句.rstrip().endswith('?'):
        return []
    動 = 動們[0]
    做 = 動['原形'] != 'be'
    if {r['角色'] for r in 角 if r['號'] == 動['號']} != {'主', '受' if 做 else '樣'}:
        return []
    字, 詞, 代 = ({d['號']: d for d in 取(種) if d['位'] != ''} for 種 in ('字', '詞', '代'))
    樣們 = [r['誰'] for r in 角 if r['號'] == 動['號'] and r['角色'] == ('受' if 做 else '樣')]
    修 = {}
    for m in 取('修'):
        修.setdefault(m['號'], []).append(m)
    數們 = [n['原字'].lower() for n in 取('數')]
    全 = lambda w: bool(_整群 & 字的用處(w)) or w in ('both', 'each', 'every')
    都不 = [w for w in ('neither', 'none') if any((d['原字'].lower() == w for d in 字.values()))]
    if len(樣們) != 1 or not (做 and 樣們[0] in 詞 or (not 做 and 樣們[0] in 字 and (樣們[0] not in 修))) or (not all((全(w) or w in 都不 for w in 數們))) or any((not 全(m['修'].lower()) and m['修'].lower() != 'not' for m in 修.get(動['號'], ()))):
        return []
    樣 = f"{動['原形']} {句[int(動['位']) + len(動['原字']):].strip(' .').lower()}" if 做 else 字[樣們[0]]['原字'].lower()
    if 樣 in {*集合讀者.字表()['壞了的'], *集合讀者.字表()['走掉的詞'], *載入.表('占位讀者.json')['空的'], *載入.表('占位讀者.json')['佔了']} or 全(樣):
        return []
    非 = 動['情形'] == '沒做'
    說了全 = any((全(w) for w in 數們)) or any((全(d['原字'].lower()) for d in 字.values()))
    沒讀 = {字[d['號']]['原字'].lower() if d['號'] in 字 else '' for d in 取('沒讀') if d['號'] not in 代}
    if any((w != 'not' and (not 全(w)) and (w not in 都不) for w in 沒讀)):
        return []
    不定 = (非 or 'not' in 沒讀) and (not 都不) and 說了全
    兩 = any((d['原字'].lower() in ('both', 'neither') for d in 字.values())) or 'both' in 數們
    出 = []
    for 號 in dict.fromkeys((r['誰'] for r in 角 if r['號'] == 動['號'] and r['角色'] == '主')):
        共 = {'樣': 樣, '做': 做, '非': 非, '不定': 不定, '兩個': 兩, '句': 句}
        if 號 in 字 and 字[號]['原字'].lower() in 都不 or (號 in 代 and 代[號]['原字'].lower() == 'them'):
            出.append({**共, '說': '它們', '位': 0, '字': 句[:next((int(d['位']) + 4 for d in 代.values() if d['原字'].lower() == 'them'), 0)]})
        elif 號 in 代 and 代[號]['原字'].lower() == 'they':
            出.append({**共, '說': '他們', '位': int(代[號]['位']), '字': 'they'})
        elif 號 in 詞 and {r['角色'] for r in 角 if r['號'] == 號} <= {'屬'} and (not (詞[號]['單複'] == '單' and (not 說了全) and ('其餘' not in 字的用處(詞[號]['原形'].lower())))):
            名 = [*(m['修'].lower() for m in sorted(修.get(號, ()), key=lambda m: int(m['位'] or 0)) if not 全(m['修'].lower())), 詞[號]['原形'].lower()]
            出.append({**共, '說': '其餘' if '其餘' in 字的用處(名[-1]) else '叫名字', '位': int(詞[號]['位']), '字': ' '.join(名), '屬': [r['誰'] for r in 角 if r['號'] == 號]})
        else:
            return []
    return 出
