# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本 import 查

def 可能是(句: str) -> bool:
    import 接基本行
    import 螺旋語 as 語
    動 = 語.取欄(接基本行.基本行(句), '動')
    if len(動) == 1 and _幾個被怎樣了(接基本行.基本行(句)):
        return True
    return len(動) == 1 and 動[0]['原形'] in {'finish', 'complete', 'answer', 'solve', *查.用處的字('做完'), *_變成別的().values()}

def _幾個被怎樣了(行們: list) -> bool:
    import 螺旋語 as 語
    動們, 角 = (語.取欄(行們, '動'), 語.取欄(行們, '角'))
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or 語.取欄(行們, '疑') or ('說要幾個' in 查.字的用處(動們[0]['原字'].lower())):
        return False
    import 移轉字
    原 = ' '.join([動們[0]['原形'], *(m['修'] for m in 語.取欄(行們, '修') if m['號'] == 動們[0]['號'])])
    if any((x in 移轉字.動詞表() or any((x in 移轉字.地方字(k) for k in ('拿出去', '放進來', '自己走', '自己來', '壞了少了'))) or x in 移轉字.字['新的才是進來'] for x in {原, 動們[0]['原形']})):
        return False
    號, 詞 = (動們[0]['號'], {d['號']: d for d in 語.取欄(行們, '詞')})
    受 = [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] == '受' and (r['寫的'] == '被動')]
    數, 色 = (語.取欄(行們, '數'), {r['角色'] for r in 角 if r['號'] == 號})
    類 = [d['類'] for d in 語.取欄(行們, '類') if d['號'] == 號]
    return bool(受) and all((x in 詞 and 詞[x]['型別'] not in ('錢', '度量', '時間') for x in 受)) and (類 == ['做'] or ('變成' in 色 and 類 == ['移動'])) and ([d['跟'] for d in 數] == 受) and all((d['怎麼跟'] == '幾個' and (not 查.數是(d, '一個')) for d in 數)) and ({'主', '受'} <= 色 <= {'主', '受', '變成'}) and ([r['誰'] for r in 角 if r['號'] == 號 and r['角色'] == '主'] == ['空'])

def _變成別的() -> dict:
    import 字義
    return 字義.變成別的表()

def _自己變了(寫) -> bool:
    料 = 寫.料
    號, v = next(iter(料.動.items()))
    主, n = ([x for x in 料.誰(號, '主') if x in 料.詞], 料.數[0])
    if len(主) != 1 or v['情形'] not in ('發生', '沒說') or _變成別的().get(料.詞[主[0]]['原形']) != v['原形'] or (n['跟'] != 主[0]) or (n['怎麼跟'] != '幾個') or any((r['號'] == 號 and r['角色'] != '主' for r in 料.角)) or 料.修:
        return False
    寫.筆.寫('份', 寫.筆.空('人'), 寫.物(主[0]), 寫.筆.名(int(v['位']), int(v['位']) + len(v['原字'])), 寫.數(n), 角色='佔一份')
    寫.筆.用到('自己變了', 0, len(料.句))
    寫.用過.add(int(n['位']))
    寫.說過的動.add(號)
    return True

def _寫幾個被怎樣了(寫) -> bool:
    料 = 寫.料
    號, v = next(iter(料.動.items()))
    起 = int(v['位'])
    尾 = next((int(m['位']) + len(m['修']) for m in 料.修 if m['號'] == 號 and m['位'] and (int(m['位']) == 起 + len(v['原字']) + 1)), 起 + len(v['原字']))
    for n in 料.數:
        寫.筆.寫('份', 寫.筆.空('人'), 寫.物(n['跟']), 寫.筆.名(起, 尾), 寫.數(n), 角色='佔一份')
        寫.用過.add(int(n['位']))
    寫.筆.用到('幾個被怎樣了', 0, len(料.句))
    寫.說過的動.add(號)
    return True

def 讀(寫) -> bool:
    from .還有多少工作 import 是工作
    料 = 寫.料
    if len(料.動) == 1 and _幾個被怎樣了(料.行):
        return _寫幾個被怎樣了(寫)
    if len(料.動) != 1 or len(料.數) != 1:
        return False
    if _自己變了(寫):
        return True
    號, v = next(iter(料.動.items()))
    受, n = ([x for x in 料.誰(號, '受') if x in 料.詞], 料.數[0])
    from 讀者寫行 import 字表
    if v['原形'] not in {*字表()['做完就少一件']['動'], *查.用處的字('做完')} or v['情形'] != '發生' or len(受) != 1 or (料.誰(號, '主') not in ([], ['空'])) or (n['跟'] != 受[0]) or (n['怎麼跟'] != '幾個') or (not 是工作(料.詞[受[0]]['原形'])) or any((r['號'] == 號 and r['角色'] not in ('主', '受') for r in 料.角)):
        return False
    動 = 寫.筆.名(int(v['位']), int(v['位']) + len(v['原字']))
    寫.筆.寫('份', 寫.筆.空('人'), 寫.物(受[0]), 動, 寫.數(n), 角色='佔一份')
    寫.筆.用到('做完幾件', 0, len(料.句))
    寫.用過.add(int(n['位']))
    寫.說過的動.add(號)
    return True
