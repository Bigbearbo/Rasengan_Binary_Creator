# -*- coding: utf-8 -*-
import re
import 尺寸句 as 法
import 接基本行
import 螺旋語 as 語
from 概念.來回 import 是長度
_說 = 法._詞['哪幾邊的說法']

class 不清(Exception):
    pass

def _讀(句: str) -> tuple:
    分: dict = {}
    for x in 接基本行.基本行(句):
        種, 格 = 語.拆(x)
        分.setdefault(種, []).append(格)
    本 = {g['原字']: g['原形'] for g in 分.get('字', [])}
    貼 = {int(g['位']) + len(g['原字']) + 1: g['原字'] for g in 分.get('字', []) if g['位']}
    邊 = []
    for w in 分.get('詞', []):
        if w['原形'] not in _說['邊']:
            continue
        幾 = [g['值'] for g in 分.get('數', []) if g['跟'] == w['號'] and g['怎麼跟'] != '修']
        修 = {本.get(g['修'], g['修']) for g in 分.get('修', []) if g['號'] == w['號']} | {本.get((x := 貼.get(int(w['位'] or -1), '')), x)}
        邊.append((next((x for x in ('長邊', '短邊') if 修 & {*_說[x]}), ''), '全部' if {*幾} & {*_說['全部']} else '2' if {*幾} & {*_說['兩個']} else next(iter(幾), ''), bool(修 & {*_說['其餘']})))
    return (邊, [w for w in 分.get('詞', []) if w['原形'] not in _說['邊']], 分)

def 靠著的(句: str):
    邊, 東西, 分 = _讀(句)
    if len(邊) == 2 and 分['詞']:
        們 = [w['號'] for w in 分['詞'] if w['原形'] in _說['邊']]
        又 = {g['號'] for g in 分.get('修', []) if g['修'].lower() in _說['那一邊']} | {g['號'] for g in 分.get('提到', []) if g['憑'].lower() in _說['那一邊']}
        邊 = 邊[:1] if 們[1] in 又 and 們[0] not in 又 else 邊
    if len(邊) == 1 and (not 邊[0][1]):
        這 = next((g for g in 分.get('提到', []) for w in 分['詞'] if g['號'] == w['號'] and w['原形'] in _說['邊'] and (w['單複'] == '單') and (g['怎麼'] == '前面的')), None)
        說了 = 這 and (邊[0][0] or any((g['跟'] == 這['號'] for g in 分.get('數', []))))
        if 這 and (說了 or 這['憑'].lower() in _說['那一邊']):
            邊 = [(邊[0][0], '1' if 說了 else '0', False)]
    if len(邊) != 1 or not 邊[0][1].isdigit() or any((w['型別'] == '度量' for w in 東西)):
        return None
    角, 沒 = (分.get('角', []), {g['號'] for g in 分.get('動', []) if g['情形'] == '沒做'})
    擋 = {w['號'] for w in 東西 if {*w['屬於'].split()} & {*法._詞['擋著的類']} and (not 法.是圍物(w['原形'])) and (not 法.是缺口(w['原形']))}
    靠 = {g['號'] for g in 分.get('動', []) if g['原形'] in _說['靠']}
    擋 |= {g['誰'] for g in 角 if g['號'] in 靠 and g['角色'] == '受' and (g['誰'] in {w['號'] for w in 東西 if not 法.是圍物(w['原形'])})}
    邊動 = {g['號'] for g in 角 if g['角色'] in ('主', '受') and g['誰'] in {w['號'] for w in 分.get('詞', []) if w['原形'] in _說['邊']}}
    擋 |= {g['誰'] for g in 角 if g['號'] in 邊動 and g['角色'] == '處' and (g['依據'] in _說['沿著'])}
    if any((g['誰'] in 擋 and g['號'] in 沒 for g in 角)):
        return None
    籬, 零 = ({w['號'] for w in 東西 if 法.是圍物(w['原形'])}, {g['跟'] for g in 分.get('數', []) if g['值'] == 'no'})
    要 = {g['號'] for g in 分.get('動', []) if g['原形'] in _說['要']}
    是邊 = {w['號'] for w in 分.get('詞', []) if w['原形'] in _說['邊']}
    要 &= {g['號'] for g in 角 if g['角色'] == '主' and g['誰'] in 是邊}
    不用 = any((g['號'] in 要 and g['誰'] in 籬 and ((g['誰'] in 零) != (g['號'] in 沒)) for g in 角))
    圍起 = {g['號'] for g in 分.get('動', []) if 法.是圍物(g['原形'])}
    不用 = 不用 or (bool(圍起) and any((g['號'] in 沒 & (要 | 圍起) and g['誰'] in 是邊 and (g['角色'] in ('主', '受')) for g in 角)))
    return (邊[0][0], int(邊[0][1])) if 擋 or 不用 else None

def 門們(句: str) -> list:
    return 各多長(句, 法.是缺口)

def 各多長(句: str, 是那種) -> list:
    _, 東西, 分 = _讀(句)
    門 = [w for w in 東西 if 是那種(w['原形'])]
    if not 門:
        return []
    數, 量 = ([g for g in 分.get('數', []) if g['值'] != 'x' and g['位']], {w['號']: w for w in 東西 if w['型別'] == '度量'})
    幾個 = {w['號']: int(next((g['值'] for g in 數 if g['跟'] == w['號'] and g['怎麼跟'] != '修' and g['值'].isdigit()), '1')) for w in 門}
    修 = {g['跟']: g for g in 數 if g['怎麼跟'] == '修' and g['跟'] in 幾個}
    出, 空 = ([], [])
    for w in 門:
        if (g := 修.get(w['號'])):
            單 = next((m for m in 分.get('修', []) if m['號'] == w['號'] and m['位'] and (int(m['位']) > int(g['位'])) and 是長度(m['修'])), None)
            if not 單:
                return []
            出.append((幾個[w['號']], int(g['位']), int(單['位'])))
        else:
            空.append(w)
    每個 = {g['跟'] for g in 數 if g['值'] in _說['每']}
    if len(空) > 1 and len((後 := [w for w in 空 if w['號'] not in 每個])) < len(空):
        空 = 後
    if 量:
        跟 = [g for g in 數 if g['跟'] in 量 and g['值'][:1].isdigit() and (int(g['位']) + len(g['原字']) + 1 == int(量[g['跟']]['位']))]
        if len(量) != 1 or len(跟) != 1 or len(空) != 1 or (not 是長度(next(iter(量.values()))['原形'])) or {g['原形'] for g in 分.get('字', [])} & {*_說['不是寬']}:
            return []
        出.append((幾個[空.pop()['號']], int(跟[0]['位']), int(next(iter(量.values()))['位'])))
    為了 = {g['誰'] for g in 分.get('角', []) if g['依據'] == 'for'}
    空 = [w for w in 空 if w['號'] not in 為了 or not 出]
    if 空 and (len(空) != 1 or 幾個[空[0]['號']] != sum((x[0] for x in 出))):
        return []
    邊號 = {w['號'] for w in 分.get('詞', []) if w['原形'] in _說['邊']}
    認了 = {*(x[1] for x in 出), *(int(g['位']) for g in 數 if g['跟'] in 幾個 or g['跟'] in 邊號)}
    return 出 if all((int(g['位']) in 認了 for g in 數 if re.fullmatch('[\\d./]+', g['值']) and (句[int(g['位'])].isdigit() or g['值'] != '1'))) else []

def 圍了誰(句: str):
    _, 東西, 分 = _讀(句)
    動們 = 分.get('動', [])
    if len(動們) != 1 or 動們[0]['情形'] in ('沒做', '不能') or any((g['值'] not in ('1', *_說['全部']) and g['怎麼跟'] != '編號' and (g['值'] != '4') for g in 分.get('數', []))):
        return None
    詞 = {w['號']: w for w in 分.get('詞', [])}
    四邊 = {g['跟'] for g in 分.get('數', []) if g['值'] == '4'}
    if any((詞[h]['原形'] not in _說['邊'] for h in 四邊 if h in 詞)):
        return None
    角 = {(g['角色'], g['依據'] if g['角色'] == '處' else ''): 詞.get(g['誰']) for g in 分.get('角', []) if g['號'] == 動們[0]['號']}
    受, 圈 = (角.get(('受', '')), 角.get(('處', 'around')))
    if 圈 and (圈['原形'] in _說['外緣'] or 圈['號'] in 四邊):
        圈 = next((詞.get(g['誰']) for g in 分.get('角', []) if g['號'] == 圈['號'] and g['依據'] == 'of'), None)
    if (主 := 角.get(('主', ''))) and 主['原形'] in _說['邊']:
        return None
    if 動們[0]['原形'] in 法.說尺寸的字('圍的說法') and 受 and (受['單複'] == '單') and (not 法.是圍物(受['原形'])) and (受['原形'] not in _說['邊']):
        return (int(動們[0]['位']), int(受['位']))
    if 受 and 圈 and 法.是圍物(受['原形']) and (圈['單複'] == '單') and (圈['原形'] not in _說['邊']):
        return (int(受['位']), int(圈['位']))
    return None

def 每邊多長(句: str):
    邊, 東西, 分 = _讀(句)
    數, 動們 = ([g for g in 分.get('數', []) if g['怎麼跟'] != '編號'], 分.get('動', []))
    是邊 = {w['號'] for w in 分.get('詞', []) if w['原形'] in _說['邊']}
    主 = [w for w in 東西 if any((g['號'] in 是邊 and g['誰'] == w['號'] and (g['依據'] == 'of') for g in 分.get('角', [])))]
    量 = [w for w in 東西 if w['型別'] == '度量' and 是長度(w['原形'])]
    長 = [g for g in 數 if 量 and g['跟'] == 量[0]['號'] and g['值'][:1].isdigit()]
    if len(邊) != 1 or 邊[0][1] not in _說['每'] or len(主) > 1 or (len(東西) != 1 + len(主)) or (len(量) != 1) or (len(長) != 1) or (len(數) != 2) or (len(動們) != 1) or (動們[0]['原形'] not in ('be', 'measure')) or (動們[0]['情形'] != '發生'):
        return None
    return (int(主[0]['位']) if 主 else None, int(長[0]['位']), int(量[0]['位']))

def 少圍的(句: str) -> bool:
    return bool(靠著的(句) or 門們(句))

def 圍的問句(問: str) -> bool:
    _, 東西, 分 = _讀(問)
    所問 = {g['什麼'] for g in 分.get('問', [])}
    所問 |= {g['誰'] for g in 分.get('角', []) if g['號'] in 所問 and g['角色'] == '內'}
    return any((w['號'] in 所問 and w['原形'] in 法._詞['圍物'] for w in 東西))

def 要哪幾條(問: str):
    邊 = _讀(問)[0]
    if not 邊 or any((幾 == '全部' for _, 幾, _ in 邊)):
        return None
    條 = [(哪, int(幾) if 幾.isdigit() else 0) for 哪, 幾, _ in 邊]
    return ('其餘', 條[0][1]) if 邊[0][2] else 條

def _問多大(問: str) -> bool:
    _, 東西, 分 = _讀(問)
    return bool({*_說['問多大']} & {g['原形'] for g in [*東西, *分.get('字', [])]})

def 拆問(描述們: list, 問句: str):
    from 圍鋪的說法 import 裡面一圈, 門算在一圈裡
    if (換 := (門算在一圈裡(描述們, 問句) or 裡面一圈(描述們, 問句, 不清))):
        return 換
    靠 = {i: x for i, s in enumerate(描述們) if (x := 靠著的(s))}
    圍 = 圍的問句(問句)
    要 = 要哪幾條(問句) if 圍 else None
    if not 要 and (not 靠) or len(靠) > 1:
        return None
    if 靠 and 要 == [('', 4 - next(iter(靠.values()))[1])]:
        要 = ('其餘', 要[0][1])
    留, 丟 = ([s for i, s in enumerate(描述們) if i not in 靠], [描述們[i] for i in 靠])
    if not 要:
        return (留, 丟, [問句], lambda 答: (答[0], '靠著東西不影響多大')) if not 圍 and _問多大(問句) else None
    單 = [w['原字'] for w in _讀(問句)[1] if w['型別'] == '度量' or 是長度(w['原形'])]
    尾 = f' in {單[0]}' if 單 else ''
    if 要[0] == '其餘' and 靠 and 單 and (要[1] in (0, 4 - next(iter(靠.values()))[1])):
        籬 = next((w['原字'] for w in _讀(問句)[1] if 法.是圍物(w['原形'])))
        return (描述們, [], [f'How many {單[0]} of {籬} are needed?'], lambda 答: (答[0], '其餘的邊'))
    問們 = [f'What is its {x}{尾}?' for x in ('length', 'width', 'side length')]

    def 一條(哪, 長, 寬, 邊):
        if 邊 is not None:
            return 邊
        if 長 is None or 寬 is None:
            raise 不清('長和寬沒有都說')
        if not 哪 and 長 != 寬:
            raise 不清('沒說是長邊還是短邊')
        return max(長, 寬) if 哪 != '短邊' else min(長, 寬)

    def 算(答):
        長, 寬, 邊 = 答
        一圈 = 4 * 邊 if 邊 is not None else 2 * (長 + 寬) if None not in (長, 寬) else None
        if 要[0] == '其餘':
            if not 靠 or 一圈 is None:
                raise 不清('其餘的是哪幾邊，沒說')
            (哪, 幾), = 靠.values()
            if 要[1] and 要[1] != 4 - 幾:
                raise 不清(f'靠著的有 {幾} 邊，問的是另外 {要[1]} 邊')
            d = 一條(哪, 長, 寬, 邊)
            return (一圈 - 幾 * d, f"一圈 {一圈} － {哪 or '一邊'} {d}×{幾}")
        if 靠:
            raise 不清('有一邊靠著東西，問的又是哪幾邊，說不清')
        if any((not 幾 or (幾 > 2 and 邊 is None) or 幾 > 4 for _, 幾 in 要)):
            raise 不清('長方形圍三邊，沒說是哪三邊')
        加 = [(哪, 幾, 一條(哪, 長, 寬, 邊)) for 哪, 幾 in 要]
        return (sum((幾 * d for _, 幾, d in 加)), '＋'.join((f"{哪 or '一邊'} {d}×{幾}" for 哪, 幾, d in 加)))
    return (留, 丟, 問們, 算)
