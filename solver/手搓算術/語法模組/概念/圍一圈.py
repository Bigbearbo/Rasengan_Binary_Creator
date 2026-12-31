# -*- coding: utf-8 -*-
from __future__ import annotations
import 尺寸句 as 法
import 螺旋語 as 語
from 基本.查 import 用處的字
_四周 = {'side', 'edge', 'border'}

def 看(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    代 = {d['號']: d for d in 語.取欄(行們, '代')}
    角, 修 = (語.取欄(行們, '角'), 語.取欄(行們, '修'))
    字們 = {d['原字'].lower() for 種 in ('字', '詞', '動') for d in 語.取欄(行們, 種)}
    數們 = [d for d in 語.取欄(行們, '數') if d['值'][:1].isdigit() and d['原字'].lower() not in ('a', 'an', 'one')]
    寬們 = [d for d in 數們 if d['跟'] in 詞 and (not (d['值'] == '4' and 詞[d['跟']]['原形'] in _四周))]
    沒說寬 = next((d for d in 詞.values() if d['原形'] == 'width'), None) if not 數們 else None
    if 沒說寬:
        寬們 = [{'跟': 沒說寬['號']}]
    if len(寬們) != 1 or 字們 & {'inside', 'long', 'high', 'tall', 'deep', 'half', 'part'} or any((r['依據'].lower() == 'inside' for r in 角)) or any((d['情形'] not in ('發生', '沒說', '不知道') for d in 語.取欄(行們, '動'))):
        return None
    寬 = 寬們[0]
    誰 = lambda 號, *色: [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] in 色]
    帶它的 = lambda 號, *色: [r['號'] for r in 角 if r['誰'] == 號 and r['角色'] in 色]
    if 詞[寬['跟']]['型別'] == '度量':
        單 = 寬['跟']
        圈們 = [x for v in 帶它的(單, '量') for x in 誰(v, '主', '受') if x in 詞] + [x for x in 帶它的(單, '內') if x in 詞]
        if not 圈們 and 'width' in 字們:
            圈們 = [r['號'] for r in 角 if r['角色'] == '內' and r['號'] in 詞 and (r['誰'] in {d['號'] for d in 語.取欄(行們, '字')})]
    elif 詞[寬['跟']]['原形'] == 'width':
        單 = next((m['修'] for m in 修 if m['號'] == 寬['跟'] and 是長度(m['修'])), '')
        圈們 = [x for x in 帶它的(寬['跟'], '內', '帶', '屬') if x in 詞] or [x for v in 帶它的(寬['跟'], '主') for x in 詞 if v in 誰(x, '內')]
    else:
        單 = next((m['修'] for m in 修 if m['號'] == 寬['跟'] and 是長度(m['修'])), '')
        圈們 = [寬['跟']]
    圈們 = [x for x in dict.fromkeys(圈們) if 詞[x]['型別'] != '度量']
    if len(圈們) != 1 or (not 單 and (not 沒說寬)) or 法.是缺口(詞[圈們[0]]['原形']):
        return None
    圈 = 圈們[0]
    外 = {m['號'] for m in 修 if m['修'].lower() in _外的字}
    幾邊 = {n['跟'] for n in 語.取欄(行們, '數') if n['原字'].lower() in {'all', 'four', *用處的字('每一個')}}
    是邊 = lambda x: x in 詞 and 詞[x]['原形'] in {*_四周, 'outside', 'perimeter'} and (x != 圈)

    def 哪塊(x) -> str:
        看過 = set()
        while 是邊(x) and x not in 看過:
            看過.add(x)
            x = next(iter(誰(x, '內') + 誰(x, '屬')), '')
        return '' if 是邊(x) or (x in 詞 and 詞[x]['原形'] == 'way') else x
    靠 = {x for x in 詞 if 是邊(x) and (詞[x]['原形'] in ('outside', 'perimeter') or x in 外 | 幾邊)}
    四周 = bool(靠)
    if not 四周 and (not 字們 & {'wide', 'width', 'thick'}) and (詞[圈]['原形'] not in {*法.說尺寸的字('環物')} - {*法.說尺寸的字('塊'), *法.說尺寸的字('線')}):
        return None
    的動 = {v['號'] for v in 語.取欄(行們, '動') if 圈 in 誰(v['號'], '主', '受') or set(誰(v['號'], '主')) & set(帶它的(圈, '帶'))}
    圍的 = [r['誰'] for r in 角 if r['依據'].lower() == 'around' and r['角色'] == '處' or (r['號'] in 的動 and r['角色'] == '受' and (next((v['原形'] for v in 語.取欄(行們, '動') if v['號'] == r['號'])) in ('surround', 'enclose', 'border', 'circle', 'encircle')))]
    圍的 = [x for x in 圍的 if x != 圈]
    if not 圍的 and (not 四周):
        return None
    內們 = {y for x in [*圍的, *靠] if (y := 哪塊(x)) and y != 圈 and (y in 代 or (y in 詞 and 詞[y]['型別'] != '度量'))}
    if len(內們) > 1:
        return None
    內們 = list(內們)
    if 沒說寬:
        return (詞[圈], None, None, 詞.get(內們[0]) if 內們 else None)
    單格 = 詞.get(單) or next((m for m in 修 if m['修'] == 單 and m['號'] == 寬['跟']))
    return (詞[圈], 寬, 單格, 詞.get(內們[0]) if 內們 else None)
_外的字 = {'outer', 'outside', 'outermost'}

def 問(行們: list) -> tuple | None:
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    角, 動們 = (語.取欄(行們, '角'), 語.取欄(行們, '動'))
    種們 = [(號, 種) for 號, d in 詞.items() if (種 := 法.說尺寸的字('屬').get(d['原形'])) in ('長', '寬', '周長', '面積')]
    if len(種們) != 1 or [d['值'] for d in 語.取欄(行們, '數') if d['值'][:1].isdigit() or d['值'] == 'x'] != ['x']:
        return None
    號, 種 = 種們[0]
    誰 = lambda 號, *色: [r['誰'] for r in 角 if r['號'] == 號 and r['角色'] in 色]
    物 = lambda 們: [x for x in dict.fromkeys(們) if x in 詞 and x != 號 and (詞[x]['型別'] != '度量') and (詞[x]['原形'] not in ('side', 'edge', 'outside'))]
    外 = {m['號'] for m in 語.取欄(行們, '修') if m['修'].lower() in _外的字}
    if (含 := [v for v in 動們 if v['原形'] == 'include' and v['情形'] in ('發生', '沒說')]):
        圈 = 物(誰(含[0]['號'], '受'))
        return ('外' + 種, [詞[圈[0]]]) if len(圈) == 1 else None
    if 種 == '周長' and (號 in 外 or any((x in 外 and 詞[x]['原形'] in _四周 for x in 誰(號, '內') if x in 詞))):
        圈 = 物([y for x in [號, *誰(號, '內')] for y in 誰(x, '內')])
        return ('外' + 種, [詞[圈[0]]]) if len(圈) == 1 else None
    if 種 != '面積' and 號 in 外:
        圈 = 物(誰(號, '內'))
        return ('外' + 種, [詞[圈[0]]]) if len(圈) == 1 else None
    圈名 = {*法.說尺寸的字('環物')}
    if 種 == '面積' and (裝 := [x for x in 物(誰(號, '內')) if any((m['號'] == x and m['修'].lower().removesuffix('d') in 圈名 or (m['號'] == x and m['修'].lower().removesuffix('ed') in 圈名) for m in 語.取欄(行們, '修')))]):
        return ('外面積', [詞[裝[0]]])
    蓋 = [v for v in 動們 if v['原形'] == 'cover' and v['情形'] in ('發生', '沒說') and (號 in 誰(v['號'], '主', '受'))]
    是 = [v for v in 動們 if v['原形'] == 'be']
    if len(是) == 1 and (蓋 or 誰(是[0]['號'], '共')):
        兩 = 物([*誰(號, '內'), *(x for v in 蓋 for x in 誰(v['號'], '處', '帶')), *誰(是[0]['號'], '主')])
        return ('外' + 種 if 種 != '面積' else '合', [詞[x] for x in 兩]) if len(兩) == 2 else None
    return None

def 是長度(字: str) -> bool:
    import 單位換算
    u = 單位換算.單位(字)
    return bool(u) and u.dim.startswith('長度')
