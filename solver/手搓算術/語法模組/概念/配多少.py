# -*- coding: utf-8 -*-
from __future__ import annotations
from functools import lru_cache
import 文法部件
import 螺旋語 as 語
from 基本.查 import 數是, 查行, 用處的字
_算數的 = ('發生', '沒說', '能', '必須', '還沒', '打算', '不知道')

@lru_cache(None)
def _要(原形: str) -> bool:
    from .每一個裡面 import _要 as 要
    return 要(原形)

@lru_cache(None)
def 是交換(原形: str) -> bool:
    from 詞網帳 import wn
    return bool({s.name() for s in wn.synsets(原形, 'v')[:4]} & {'trade.v.04', 'exchange.v.01', 'exchange.v.04'})

@lru_cache(None)
def _是賺(原形: str) -> bool:
    from 詞網帳 import wn
    return any((s.name() in ('gain.v.08', 'earn.v.02') for s in wn.synsets(原形, 'v')[:1]))

def _多少(查, 號, 人=False, 錢=False) -> str:
    if 號 not in 查.卡 or 查.型別(號) in (() if 錢 else ('錢',)) + (() if 人 else ('人', '一群人')) or 查.是代(號):
        return ''
    們 = [d for d in 查.數.get(號, []) if d['怎麼跟'] in ('幾個', '修') and d['位'] != '']
    if (修 := [d for d in 們 if d['怎麼跟'] == '修']):
        們 = 修 if 查.型別(號) != '容器' and len(查.修.get(號, [])) == 1 and all((數是(d, '一個') for d in 們 if d not in 修)) else []
    elif len(們) > 1:
        們 = [d for d in 們 if not 數是(d, '每一個')]
    if len(們) != 1:
        return ''
    if 數是(們[0], '每一個'):
        return '1'
    v = 們[0]['值']
    return v if v == 'x' or v.replace('/', '').replace('.', '').isdigit() else ''

@lru_cache(1)
def _做完() -> frozenset:
    from 時間速度讀者 import _表
    return frozenset(_表['結束'])

def _為了做(查, 後) -> bool:
    前 = [int(c['位']) + len(c['原字']) for c in 查.卡.values() if c['位'] and int(c['位']) < int(後['位'])]
    return bool(前) and int(後['位']) == max(前) + len(' to ')

def _賺多久(查, 動) -> list:
    受 = 查.誰(動['號'], '受')
    if not _是賺(動['原形'].lower()) or len(受) != 1 or 查.型別(受[0]) != '錢' or 查.誰(動['號'], '每') or any((數是(d, '每一個') for d in 查.全部('數'))):
        return []
    久 = [r['誰'] for r in 查.角.get(動['號'], []) if r['角色'] == '久' and r['依據'] in ('in', 'for')]
    return 久 if len(久) == 1 else []

def _每幾個(查, 號) -> bool:
    幾 = [int(d['位']) for d in 查.全部('數') if d['跟'] == 號 and str(d['位']).isdigit() and d['值'].isdigit() and (int(d['值']) > 1)]
    每 = [int(d['位']) + len(d['原字']) + 1 for d in 查.全部('用處') if d['哪種'] == '每一個' and str(d['位']).isdigit()]
    return len(幾) == 1 and 幾[0] in 每

def _兩邊(查, 動) -> tuple:
    號, 類 = (動['號'], 查.類.get(動['號'], ''))
    受, 主 = (查.誰(號, '受'), [x for x in 查.誰(號, '主') if x != '空'])
    if 是交換(動['原形'].lower()) and 查.誰(號, '為'):
        return (動, 受, 查.誰(號, '為'), 主)
    if 類 == '用掉' or _要(動['原形'].lower()):
        if (人們 := _給幾個人(查, 動, 主)):
            return (動, 受, 人們, [])
        if len(主) == 1 and _幾份要(查, 主[0]) and (查.類.get(號) != '用掉') and all((_是料(查, x) for x in 受)):
            return (動, 受, 主, [])
        後 = [w for w in 查.動們 if int(w['位'] or 0) > int(動['位']) and any((r['角色'] == '主' and (r['寫的'] == '借主語' or (w['情形'] == '不知道' and [r['誰']] == 受)) for r in 查.角.get(w['號'], [])))]
        後 = 後 if 後 and _為了做(查, 後[0]) else []
        while len(後) > 1 and 後[0]['原形'].lower() in _做完() and (not 查.誰(後[0]['號'], '受')):
            後 = 後[1:]
        if 後:
            給 = 查.誰(號, '到')
            return (後[0], 受, 查.誰(後[0]['號'], '受'), 給 or 主)
        if len(主) == 1 and (類 == '用掉' or _要(動['原形'].lower())) and (查.型別(主[0]) not in ('人', '一群人', *(('動物',) if 類 == '用掉' else ()))) and (any((數是(d, '每一個') for d in 查.數.get(主[0], []))) or (len(受) > 1 and _多少(查, 主[0]) == '1' and (查.型別(主[0]) not in ('地方', '組織', '動物')))):
            return (動, 受, 主, [])
        return (動, 受, 查.誰(號, '為') or [x for x in 查.誰(號, '每')], 主)
    if 類 in ('做出', '移動'):
        料們 = [x for y in (號, *受) for x in 查.誰(y, '帶') + 查.誰(y, '用') + ([r['誰'] for r in 查.角.get(y, []) if r['角色'] == '處' and r['依據'] == 'on' and (查.型別(r['誰']) == '度量')] if 類 == '移動' else [])]
        if 料們:
            return (動, 料們, 受, 主)
        if 動['情形'] == '不知道' and any((r['角色'] == '主' and r['寫的'] == '關係子句' for r in 查.角.get(號, []))):
            return (動, [], [], [])
        if 類 == '做出' and 動['情形'] != '必須' and (len(主) == 1) and (not 查.是代(主[0])) and _多少(查, 主[0]) and (查.型別(主[0]) != '地方') and (not 查.誰(號, '每')) and (not (查.誰(號, '久') and 查.型別(主[0]) not in ('食物', '度量'))):
            return (動, 主, 受, [])
    為們 = 查.誰(號, '為')
    if len(受) == len(為們) == 1 and 文法部件.動向(動['原形']) == '得' and _每幾個(查, 為們[0]):
        return (動, 為們, 受, 主)
    久 = [r['誰'] for r in 查.角.get(號, []) if r['角色'] == '久' and r['依據'] == 'in']
    if _賺多久(查, 動):
        return (動, _賺多久(查, 動), 受, 主)
    if 久 and 類 in ('做', '做出') and (not 查.誰(號, '時')) and (not 查.誰(號, '每')):
        return (動, 久, 受, 主)
    return (動, [], [], [])

@lru_cache(None)
def _吃的(原形: str) -> bool:
    from 詞網帳 import wn
    return any((h.name() in ('food.n.01', 'food.n.02', 'helping.n.01') for s in wn.synsets(原形, 'n')[:3] for 路 in s.hypernym_paths() for h in 路))

def _幾份要(查, 號) -> bool:
    幾 = _多少(查, 號)
    return 幾.isdigit() and int(幾) > 1 and _吃的(查.卡[號]['原形']) and (not any((數是(d, '每一個') for d in 查.全部('數'))))

def _是料(查, 號) -> bool:
    return 查.型別(號) in ('食物', '度量') or (查.型別(號) != '' and _吃的(查.卡[號]['原形'])) or any((x in 查.卡 and _吃的(查.卡[x]['原形']) for x in 查.誰(號, '內')))

def _給幾個人(查, 動, 主) -> list:
    if len(主) > 1 or (主 and (查.是代(主[0]) or 查.型別(主[0]) in ('人', '一群人'))):
        return []
    邊 = [r['誰'] for r in 查.角.get(主[0], []) if r['角色'] == '到' and r['依據'] == 'for'] if 主 else 查.誰(動['號'], '到') + 查.誰(動['號'], '為')
    邊 = 邊 or [x for x in 查.誰(動['號'], '到') if 主 and 查.類.get(動['號']) == '用掉' and (查.型別(x) in ('人', '一群人'))]
    別的 = [w for w in 查.動們 if w['號'] != 動['號']]
    if not 邊 and len(別的) == 1 and (主 and 主[0] in 查.誰(別的[0]['號'], '主') or (not 主 and any((r['寫的'] == '借主語' for r in 查.角.get(別的[0]['號'], []) if r['角色'] == '主')))):
        邊 = 查.誰(別的[0]['號'], '受')
    裝 = not 主 and len(邊) == 1 and 別的 and (查.型別(邊[0]) == '容器') and 查.誰(動['號'], '受') and (查.型別(查.誰(動['號'], '受')[0]) == '度量')
    料們 = [x for x in 查.誰(動['號'], '受') if x in 查.卡]
    return 邊 if 裝 and _多少(查, 邊[0]) or (料們 and all((_是料(查, x) for x in 料們)) and (len(邊) == 1) and (查.型別(邊[0]) in ('人', '一群人') or (主 and 查.卡[邊[0]].get('單複') == '多' and _吃的(查.卡[邊[0]]['原形']))) and _多少(查, 邊[0], 人=True)) else []

def _每幾個配幾個(查) -> list:
    每們 = {n['跟'] for n in 查.全部('數') if n['跟'] in 查.卡 and 數是(n, '每一個')} | {n['跟'] for n in 查.全部('數') if n['跟'] in 查.卡 and _每幾個(查, n['跟'])}
    每們 |= {r['誰'] for 號 in 查.角 for r in 查.角[號] if r['角色'] == '每' and r['誰'] in 查.卡}
    比 = [n for n in 查.全部('數') if n['怎麼跟'] == '比' and n['位'] and (n['跟'] in 查.卡)]
    if not 每們 and len(比) == 2 and any((w['原形'].lower() in 用處的字('每一個') for w in 查.卡.values())):
        每們 = {max(比, key=lambda n: int(n['位']))['跟']}
    if len(每們) != 1 or 查.全部('沒讀'):
        return []
    底, = 每們
    說其中 = any((數是(n, '每一個') and n['怎麼跟'] == '其中' for n in 查.數.get(底, [])))
    幾 = [n for n in 查.數.get(底, []) if n['位'] and (not 數是(n, '每一個')) and (not 數是(n, '一個'))]
    旁 = [n for n in 查.全部('數') if n['位'] and n['跟'] != 底 and (n['跟'] in 查.卡) and (not 數是(n, '一個'))]
    if 說其中 and 幾 or len(幾) > 1 or len(旁) != 1 or (查.型別(底) == '時間') or (查.型別(旁[0]['跟']) in ('時間', '錢')) or any((n['位'] and n['跟'] not in 查.卡 for n in 查.全部('數'))):
        return []
    甲, 乙 = (旁[0]['值'], 幾[0]['值'] if 幾 else '1')
    動 = [v for v in 查.動們 if v['情形'] in _算數的 and v['位'] and (旁[0]['跟'] in 查.誰(v['號'], '受') + 查.誰(v['號'], '主'))]
    數字 = lambda v: v.replace('/', '').replace('.', '').isdigit()
    from .重 import 字 as 重的字
    if 動 and 動[0]['原形'].lower() in 重的字('動'):
        return []
    if not 動 or not 數字(甲) or (not 數字(乙)) or 旁[0]['跟'].startswith('字') or (乙 == '1' and (not 查.誰(底, '內'))):
        return []
    主 = [x for x in 查.誰(動[0]['號'], '主') if x in 查.卡 and x not in (底, 旁[0]['跟']) and (not 查.是代(x)) and (not (查.型別(x) == '人' and any((數是(n, '一個') for n in 查.數.get(x, [])))))]
    return [語.行('配', 主[0] if len(主) == 1 else '', 動[0]['號'], 旁[0]['跟'], 甲, 底, 乙)]

def 讀(行們: list) -> list:
    查 = 查行(行們)
    if (每 := _每幾個配幾個(查)):
        return 每
    for 動 in 查.動們:
        if 動['情形'] not in _算數的 or not 動['位']:
            continue
        做, 用的, 做的, 主 = _兩邊(查, 動)
        if not 用的 or (len(用的) > 1 and 查.型別(做的[0] if 做的 else '') not in ('人', '一群人') and (not (做的 and 做的 == 查.誰(動['號'], '主') and (_多少(查, 做的[0]) == '1')))) or len(做的) != 1 or (用的 == 做的) or (做['情形'] not in _算數的):
            continue
        做幾 = _多少(查, 做的[0], 人=not 主, 錢=用的 == _賺多久(查, 動))
        if len(用的) > 1 and 做幾 not in ('', 'x') and all((_多少(查, x) not in ('', 'x') for x in 用的)) and (not [d for d in 查.全部('數') if d['位'] != '' and d['跟'] not in (*用的, 做的[0]) and (not 數是(d, '一個'))]):
            return [語.行('配', '', 做['號'], x, _多少(查, x), 做的[0], 做幾) for x in 用的]
        if len(用的) > 1:
            continue
        用幾 = _多少(查, 用的[0])
        if 查.類.get(做['號']) == '做出' and 用幾 not in ('', 'x') and (做的[0] in 查.誰(用的[0], '每') or (用的[0] in 查.誰(動['號'], '帶') and any((r['角色'] == '每' and r['誰'] not in 查.卡 or (r['角色'] == '每' and r['誰'].startswith('字')) for r in 查.角.get(動['號'], []))))):
            return [語.行('配', 主[0] if len(主) == 1 else '', 做['號'], 用的[0], 用幾, 做的[0], '1')] if not 查.全部('沒讀') and len(主) < 2 else []
        if not 用幾 or not 做幾 or 用幾 == 做幾 == 'x' or (查.型別(做的[0]) == '時間'):
            continue
        數的 = [d for d in 查.全部('數') if d['位'] != '' and d['跟'] not in (用的[0], 做的[0]) and (not 數是(d, '一個'))]
        主 = [x for x in 主 if not (查.是代(x) and 查.卡[x]['原字'].lower() == 'it' and (動['原形'] == 'take'))]
        if 數的 or len(主) > 1 or 查.全部('沒讀'):
            continue
        return [語.行('配', 主[0] if 主 else '', 做['號'], 用的[0], 用幾, 做的[0], 做幾)]
    return []
