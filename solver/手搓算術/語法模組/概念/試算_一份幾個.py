# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 基本.查 import 字的用處, 查行
from .試算_連乘 import _真的, 不乘, 切成
_每 = {'each', 'every'}
_需要 = {'需要', '用', 'need', 'use', 'take', 'require'}
_不分哪種 = {'又', '再', 'total', 'all', 'the'}
_平分的字 = {'平均', 'equally', 'evenly'}
_動到 = {'用掉', '交出去', '拿到', '用錢換出去', '用錢換進來', '移動', '放'}

def _名(料, 號) -> str:
    卡 = 料.卡.get(號, {})
    return 卡.get('原形') or 卡.get('原字', '')

def _數們(料們, 句們) -> list:
    出 = []
    放回 = lambda 料, 號: any(('放回東西' in d.values() for d in 料.全部('詞', 號=號)))
    重 = any((放回(料, a['跟']) and a['值'] in _每 and (b['值'] not in _每) and (_名(料, a['跟']) == _名(料, b['跟'])) for 料 in 料們 for a in 料.全部('數') for b in 料.全部('數')))
    for k, 料 in enumerate(料們):
        for n in 料.全部('數'):
            if n['跟'] in 料.卡 and (not (n['值'] == '1' and (not n['原字'].isdigit()))):
                出.append((k, n, 句們[k][int(料.卡[n['跟']]['位'])] if 重 and 放回(料, n['跟']) else _名(料, n['跟']), {r['號'] for r in 料.全部('角', 誰=n['跟']) if r['號'] in 料.類}))
    return 出

def _一樣(料, 份名) -> bool:
    每們 = {n['跟'] for n in 料.全部('數') if n['值'] in _每 and _名(料, n['跟']) == 份名}
    if any((r['寫的'] == '每份一樣多' for r in 料.全部('角', 角色='樣'))) and 每們:
        return True
    if any((m['修'].endswith('樣多') and any((r['誰'] in 每們 for r in 料.角.get(m['號'], []))) for m in 料.全部('修'))):
        return True
    return bool(每們) and any((m['修'].lower() == 'same' for m in 料.全部('修')))

def _平均(料, 動們) -> bool:
    return any((m['修'].lower() in _平分的字 for v in 動們 for m in 料.修.get(v, [])))

def 答(題: str) -> tuple:
    from . import 傳行
    句, 底 = 切成(題)
    try:
        if len(句) < 2:
            raise 不乘('只有一句')
        料們 = [查行(x) for x in 底]
        問料 = 料們[-1]
        問們 = 問料.全部('問')
        if len(問們) != 1 or 問們[0]['算什麼'] not in ('幾個', '總共') or 問們[0]['什麼'] not in 問料.卡:
            raise 不乘('問的不是幾個')
        from .認角色 import 問的樣沒說過
        if (樣 := 問的樣沒說過(句[:-1], 句[-1], 受詞也看=True)):
            raise 不乘(f'{樣} 的有幾個，前面沒說')
        for i, 料 in enumerate(料們, 1):
            if 料.全部('沒讀') or 料.全部('疑') or 料.全部('不懂'):
                raise 不乘(f'第 {i} 句有字沒讀到')
            if any(('其餘' in 字的用處(m['修']) for m in 料.全部('修'))):
                raise 不乘('分的是剩下的，前面走掉幾個還沒算')
            if any((r['角色'] in ('比', '倍', '除外', '剩') for r in 料.全部('角'))) or 料.全部('代', 線索='其餘'):
                raise 不乘('在比多少')
        問名 = _名(問料, 問們[0]['什麼'])
        數 = [x for x in _數們(料們, 句) if x[1]['值'] != 'number']
        每的 = [(k, n, 名, 事) for k, n, 名, 事 in 數 if n['值'] in _每]
        定 = [(k, n, 名, 事) for k, n, 名, 事 in 數 if n['值'].isdigit()]
        if any((n['值'] not in _每 | {'x'} and (not n['值'].isdigit()) or n['怎麼跟'] not in ('幾個', '每一份', '其中') for _, n, _, _ in 數)) or any((n['怎麼跟'] == '其中' for _, n, _, _ in 定)):
            raise 不乘('有的數不是剛好幾個')
        問每 = [(n, 名) for k, n, 名, _ in 每的 if k == len(句) - 1]
        率 = [(k, n, 名, 每名) for k, n, 名, 事 in 定 for k2, _, 每名, 事2 in 每的 if k == k2 and 事 & 事2]
        率數 = {id(n) for _, n, _, _ in 率}
        光 = [x for x in 定 if id(x[1]) not in 率數]
        總 = [x for x in 光 if x[2] == 問名] if 問每 else []
        乘 = False
        if 問每:
            份名 = 問每[0][1]
            份 = [x for x in 光 if x[2] == 份名]
            if any((r['角色'] in ('每', '時') and 問料.型別(r['誰']) == '時間' and (_名(問料, r['誰']) != 份名) for r in 問料.全部('角'))):
                raise 不乘('還要再分一次')
            if len(問每) != 1 or 份名 == 問名 or 率 or (len(份) != 1) or (len(總) != 1):
                raise 不乘('一共幾個、分成幾份，不是剛好各說一次')
            from 尺寸句 import 圖形是哪種
            if 圖形是哪種(份名):
                raise 不乘('切的是圖形，邊長不能直接除')
            if any((r['誰'] == 份[0][1]['跟'] and r['依據'].lower() == 'with' and (料們[份[0][0]].型別(r['誰']) == '人') for r in 料們[份[0][0]].全部('角'))):
                raise 不乘('分的人自己也算一份，歸 平分')
            包們 = {r['號'] for r in 料們[總[0][0]].全部('角', 誰=總[0][1]['跟'], 角色='內')}
            if any((n['跟'] in 包們 and k == 總[0][0] and (n['值'] != '1') for k, n, _, _ in 光)):
                raise 不乘('那個數是一包幾個，還有好幾包')
            證 = any((_一樣(料, 份名) for 料 in 料們)) or any((_平均(料們[x[0]], x[3]) for x in (*份, *總))) or (any((料們[份[0][0]].類[v] == '做出' for v in 份[0][3])) and all((料們[總[0][0]].類[v] == '有' for v in 總[0][3])) and any((v['原形'] in _需要 for v in 問料.動們)))
            if any((料們[總[0][0]].類[v] in ('用掉', '交出去', '用錢換出去', '移動') and (not _平均(料們[總[0][0]], [v])) for v in 總[0][3])):
                raise 不乘('那幾個是走掉的，不是全部')
            if not 證:
                raise 不乘('每一份是不是一樣多，沒說')
            if not any((_一樣(料, 份名) for 料 in 料們)) and any((k < len(句) - 1 for k, _, _, _ in 每的)):
                raise 不乘('前面說的可能本來就是一份的')
            if not any((_一樣(料, 份名) for 料 in 料們)) and re.search('(?i)\\b(?:each|per|apiece)\\b', ' '.join(句[:-1])):
                raise 不乘('前面說的可能本來就是一份的')
            上, 下 = (總[0], 份[0])
        elif len(率) == 1 and 率[0][2] == 問名 and (率[0][3] != 問名):
            k, n, _, 每名 = 率[0]
            份 = [x for x in 光 if x[2] == 每名]
            if len(份) != 1 or any((x[2] == 問名 for x in 光)) or 份[0][1]['怎麼跟'] != '幾個':
                raise 不乘('有幾份，沒有剛好說一次')
            率類 = {料們[k].類.get(v['號']) for v in 料們[k].動們 if v['號'] in {r['號'] for r in 料們[k].全部('角', 誰=n['跟'])}}
            份類 = {料們[份[0][0]].類[v] for v in 份[0][3]}
            要用 = any((v['原形'] in _需要 for v in 料們[k].動們))
            if not (率類 <= {'有', '是'} and 份類 <= {'有', '是'} or (要用 and 份類 <= {'做出', '有', '是'})):
                raise 不乘('有幾份和一份幾個，不是同一件事')
            問動 = {r['號'] for r in 問料.全部('角', 誰=問們[0]['什麼']) if r['號'] in 問料.類}
            if not (要用 or {問料.類[v] for v in 問動} <= {'有', '是'}):
                raise 不乘('問的跟說的不是同一件事')
            上, 下, 乘 = (份[0], (k, n, '', set()), True)
        else:
            if len(率) != 1 or 率[0][3] != 問名:
                raise 不乘('一份幾個，沒有剛好說一次')
            總 = [x for x in 光 if x[2] == 率[0][2]]
            if len(總) != 1 or any((x[2] == 問名 for x in 光)):
                raise 不乘('一共幾個，沒有剛好說一次')
            k, n, _, _ = 率[0]
            率動 = {v['原形'] for v in 料們[k].動們 if v['號'] in {r['號'] for r in 料們[k].全部('角', 誰=n['跟'])}}
            率類 = {料們[k].類.get(v['號']) for v in 料們[k].動們 if v['號'] in {r['號'] for r in 料們[k].全部('角', 誰=n['跟'])}}
            問類 = {問料.類.get(r['號']) for r in 問料.全部('角', 誰=問們[0]['什麼'])}
            總類 = {料們[總[0][0]].類[v] for v in 總[0][3]}
            靜 = {'有', '是'}
            問的物 = {_名(問料, r['誰']) for r in 問料.全部('角') if r['角色'] == '受' and r['號'] in 問料.類 and (r['誰'] != 問們[0]['什麼'])}
            拿到的 = 總類 <= 靜 and 率類 <= {'交出去', '拿到', '放'} and (問類 <= {'拿到', '有'}) and (問的物 == {率[0][2]}) and all((v['情形'] in _真的 for v in 問料.動們)) and (not any((字的用處(m['修']) & {'又一份', '比多少', '其餘'} for m in 問料.全部('修'))))
            進來 = 總類 <= {'移動'} and any((r['角色'] in ('處', '到') and r['依據'].lower() == 'into' and (r['號'] in 總[0][3]) for r in 料們[總[0][0]].全部('角')))
            要用的 = (總類 <= 靜 or 進來) and 率類 <= {'交出去', '拿到', '放'} and bool(問料.動們) and all((v['原形'] in _需要 and v['情形'] in (*_真的, '還沒') for v in 問料.動們)) and (not 問的物)
            if not (拿到的 or 要用的 or (率類 <= 靜 and 問類 & 靜 and (總類 <= 靜)) or (總類 <= 靜 and 率類 <= {'用掉', '交出去'} and 率動 & {v['原形'] for v in 問料.動們})):
                raise 不乘('問的跟說的不是同一件事')
            上, 下 = (總[0], (k, n, '', set()))
        樣 = lambda 料, 號: {m['修'].lower() for m in 料.修.get(號, []) if m['修'] not in _不分哪種}
        for 名 in {上[2], 問名, 份名 if 問每 else 每名 if 乘 else 問名}:
            if len({frozenset(樣(料們[k], n['跟'])) for k, n, 名2, _ in 數 if 名2 == 名}) > 1:
                raise 不乘(f'{名} 說了不同的樣子')
        if any((v['情形'] in ('能', '不能') for 料 in 料們[:-1] for v in 料.動們)) and (乘 or not 問每):
            raise 不乘('裝得下，不是裝了')
        if 乘 and (any((n['值'] != 'x' and n['值'] not in _每 for n in 問料.全部('數'))) or len(光) > 1 or any((r['角色'] == '樣' for r in 問料.全部('角')))):
            raise 不乘('問的是其中幾份，或還有別的事')
        for 料 in 料們:
            if any((_名(料, r['號']) == (份名 if 問每 else 每名 if 乘 else 問名) and r['誰'] in 料.卡 and (料.卡[r['誰']].get('原形') != (問名 if 乘 else 上[2])) and (料.型別(r['號']) == '容器') for r in 料.全部('角', 角色='內'))):
                raise 不乘('裡面裝的不是同一種')
        用 = {id(上[1]), id(下[1])}
        名們 = {上[2], 問名} | ({下[2]} if 下[2] else set())
        for k, 料 in enumerate(料們[:-1]):
            for v in 料.動們:
                碰 = {料.卡[x].get('原形', '') for r in 料.角.get(v['號'], []) if (x := r['誰']) in 料.卡}
                if 碰 & 名們 and (v['情形'] not in _真的 or (料.類.get(v['號']) in _動到 and (not any((id(n) in 用 and n['跟'] in {r['誰'] for r in 料.角.get(v['號'], [])} for n in 料.全部('數')))))) and (not any((n['值'] in _每 and n['跟'] in {r['誰'] for r in 料.角.get(v['號'], [])} for n in 料.全部('數')))):
                    raise 不乘('又有進出，或還沒做的')
        for k, n, 名, 事 in 光:
            if 問每 and id(n) not in 用 and (k == 下[0]) and 事 & 下[3] and (料們[k].型別(n['跟']) not in ('時間', '錢')):
                raise 不乘(f"還分給了 {n['原字']} {名}")
            if id(n) not in 用 and (名 in 名們 or 料們[k].型別(n['跟']) == 料們[上[0]].型別(上[1]['跟']) == '錢'):
                raise 不乘(f"還有一個 {n['原字']}")
        from .群和份 import _什麼人都可能是
        if 上[2] in {*_什麼人都可能是(), 'animal', '動物', '人', 'people', 'person'} and any((id(n) not in 用 and 料們[k].型別(n['跟']) == 料們[上[0]].型別(上[1]['跟']) for k, n, _, _ in 光)):
            raise 不乘('還有別的數也是同一群')
        只問一份 = 乘 and any((_名(問料, x) == 每名 and 問料.詞[x]['單複'] == '單' for x in 問料.詞))
        值 = F(int(下[1]['值'])) if 只問一份 else F(int(上[1]['值']) * int(下[1]['值'])) if 乘 else F(int(上[1]['值']), int(下[1]['值']) or 1)
        if 值.denominator != 1 or 下[1]['值'] == '0':
            raise 不乘('除不盡，最後那一份怎麼算沒說')
        行們 = [r for _, _, r in 傳行.傳(句, 基本們=底).行 if 語.種類(r) in ('有', '每份')]
        for k, n, *_ in (上, 下):
            if not any((r.endswith(f"｜{n['位']}@{k + 1}") for r in 行們)):
                行們.append(語.行('有', f"{n['跟']}@{k + 1}", _名(料們[k], n['跟']), n['值'], '', '每' if 乘 and n is 下[1] else '有', k + 1, '', f"{n['位']}@{k + 1}"))
    except 不乘 as e:
        return (None, str(e), [])
    return (str(值), '', 行們)
