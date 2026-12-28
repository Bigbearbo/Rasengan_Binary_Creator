# -*- coding: utf-8 -*-
import 尺寸句 as 法
import 接基本行
import 螺旋語 as 語
_說 = 法._詞['哪幾邊的說法']

class 不清(Exception):
    pass

def _讀(句: str) -> tuple:
    分: dict = {}
    for x in 接基本行.基本行(句):
        種, 格 = 語.拆(x)
        分.setdefault(種, []).append(格)
    本 = {g['原字']: g['原形'] for g in 分.get('字', [])}
    邊 = []
    for w in 分.get('詞', []):
        if w['原形'] not in _說['邊']:
            continue
        幾 = [g['值'] for g in 分.get('數', []) if g['跟'] == w['號']]
        修 = {本.get(g['修'], g['修']) for g in 分.get('修', []) if g['號'] == w['號']}
        邊.append((next((x for x in ('長邊', '短邊') if 修 & {*_說[x]}), ''), '全部' if {*幾} & {*_說['全部']} else '2' if {*幾} & {*_說['兩個']} else next(iter(幾), ''), bool(修 & {*_說['其餘']})))
    return (邊, [w for w in 分.get('詞', []) if w['原形'] not in _說['邊']], 分)

def 靠著的(句: str):
    邊, 東西, _ = _讀(句)
    if len(邊) != 1 or not 邊[0][1].isdigit() or any((w['型別'] == '度量' for w in 東西)):
        return None
    return (邊[0][0], int(邊[0][1])) if any(({*w['屬於'].split()} & {*法._詞['擋著的類']} and w['原形'] not in 法._詞['圍物'] for w in 東西)) else None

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
    留, 丟 = ([s for i, s in enumerate(描述們) if i not in 靠], [描述們[i] for i in 靠])
    if not 要:
        return (留, 丟, [問句], lambda 答: (答[0], '靠著東西不影響多大')) if not 圍 and _問多大(問句) else None
    單 = [w['原字'] for w in _讀(問句)[1] if w['型別'] == '度量']
    尾 = f' in {單[0]}' if 單 else ''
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
