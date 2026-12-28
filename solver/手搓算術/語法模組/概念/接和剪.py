# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from 單位換算 import 數後單位
from 基本.查 import _動的上層, 變哪邊
_剪 = {'separate.v.02', 'remove.v.01', 'cut.v.01'}
_接 = {'attach.v.01', 'connect.v.01', 'add.v.01', 'join.v.04'}
_離開 = {'off', 'away', '掉', '走', '去'}

def _是(查, 動, 類們: set) -> bool:
    return bool(_動的上層(動['原形'], 4)[0] & 類們)

def _那樣(查, 號):
    們 = 查.誰(號, '內') if 查.型別(號) == '地方' else [號]
    return 們[0] if len(們) == 1 and 查.型別(們[0]) not in ('人', '地方', '動物', '時間', '度量') and all((查.數是(n, '一個') for n in 查.數.get(們[0], []))) else ''

def _長度的(查, 號) -> bool:
    return 查.型別(號) == '度量' and 查.量什麼(數後單位(查.卡[號]['原形'])) == '長度'

def _剩(查, 動) -> str:
    主, 受 = (查.誰(動['號'], '主'), 查.誰(動['號'], '受'))
    if not 查.誰(動['號'], '剩') or len(主) != 1 or len(受) != 1 or (not _長度的(查, 受[0])) or 查.誰(受[0], '內') or (not _那樣(查, 主[0])):
        return ''
    數 = [n for n in 查.數.get(受[0], []) if n['值'][:1].isdigit() or n['值'] == 'x']
    return 語.行('量值', _那樣(查, 主[0]), '', '', 數[0]['值'], 受[0], '現在', 動['號'], 數[0]['位'], '升降') if len(數) == 1 else ''

def _剪掉幾成(查, 動) -> str:
    受 = 查.誰(動['號'], '受')
    數 = [n for x in 受 for n in 查.數.get(x, []) if '/' in n['值']]
    離 = any((m['修'].lower() in _離開 for m in 查.修.get(動['號'], [])))
    if len(受) != 1 or len(數) != 1 or (not 離) or (動['情形'] != '發生') or (not _是(查, 動, _剪)) or 查.誰(動['號'], '到'):
        return ''
    整 = '' if 受[0].startswith('字') else 受[0] if 查.是代(受[0]) or (查.卡.get(受[0], {}).get('單複') == '單' and _那樣們(查, 受[0])) else None
    return '' if 整 is None else 語.行('升降', 整, '', '長', '降', '成', 數[0]['值'], '', '', 動['號'], 數[0]['位'], '升降')

def _那樣們(查, 號) -> bool:
    return 查.型別(號) not in ('人', '地方', '動物', '時間', '度量')

def _長度變成(查, 動) -> str:
    們 = [x for 色 in ('受', '主') for x in 查.誰(動['號'], 色) if x in 查.卡 and (查.卡[x].get('原形') or '').lower() in ('length', 'height')]
    到 = [x for x in 查.誰(動['號'], '到') if _長度的(查, x) and len(查.數.get(x, [])) == 1]
    主人 = [x for x in 查.誰(們[0], '屬') + 查.誰(們[0], '內')] if len(們) == 1 else []
    向 = {'變多': '升', '變少': '降'}.get(變哪邊(動['原形']), '')
    if len(到) != 1 or len(主人) > 1 or (not 向) or (動['情形'] != '發生'):
        return ''
    數 = 查.數[到[0]][0]
    return 語.行('升降', 主人[0] if 主人 else '', '', '長', 向, '到', 數['值'], 到[0], '', 動['號'], 數['位'], '升降')

def 讀(查) -> list:
    出 = []
    for 動 in 查.動們:
        號 = 動['號']
        if (剩 := _剩(查, 動)):
            出.append(剩)
            continue
        if (幾成 := (_剪掉幾成(查, 動) or _長度變成(查, 動))):
            出.append(幾成)
            continue
        長 = [(r['角色'], r['誰']) for r in 查.角.get(號, []) if r['角色'] in ('受', '量', '主') and _長度的(查, r['誰'])]
        被剪 = [r['誰'] for r in 查.角.get(號, []) if r['角色'] == '到' and r['依據'] == '被動的主詞' and _長度的(查, r['誰'])]
        if len(被剪) == 1 and (not 長) and _是(查, 動, _剪) and any((m['修'].lower() in _離開 for m in 查.修.get(號, []))) and (動['情形'] == '發生') and (len((受 := 查.誰(號, '受'))) == 1) and _那樣(查, 受[0]) and (len((數 := 查.數.get(被剪[0], []))) == 1):
            出.append(語.行('升降', _那樣(查, 受[0]), '', '長', '降', '差', 數[0]['值'], 被剪[0], '', 號, 數[0]['位'], '升降'))
            continue
        if len(長) != 1 or 動['情形'] not in ('發生', '沒說') or 查.類.get(號) in ('移動', '是', '有') or any((查.角.get(號, []) and r['角色'] in ('每', '比', '倍') for r in 查.角.get(號, []))) or 查.誰(長[0][1], '每'):
            continue
        色, 段 = 長[0]
        數 = [n for n in 查.數.get(段, []) if n['值'][:1].isdigit() or n['值'] == 'x']
        if len(數) != 1:
            continue
        從, 到, 受 = (查.誰(號, k) for k in ('從', '到', '受'))
        離 = any((m['修'].lower() in _離開 for m in 查.修.get(號, [])))
        if 色 == '量':
            向, 們 = ({'變多': '升', '變少': '降'}.get(變哪邊(動['原形']), ''), 受)
        elif 查.類.get(號) == '用掉' and (not 動['原字'].isascii()) and (not 查.誰(段, '內')) and (not 從):
            向, 們 = ('降', [])
        elif 從 or 離:
            從 = 從 or [x for x in 查.誰(段, '內') if 查.是代(x) or _那樣(查, x)] if 離 else 從
            向, 們 = ('降' if 離 and (not 到) or _是(查, 動, _剪) or 變哪邊(動['原形']) == '變少' else '', 從)
        else:
            向, 們 = ('升' if 到 and _是(查, 動, _接) and (查.型別(到[0]) == '地方' or not 查.誰(段, '內') or _是(查, 動, {'add.v.01'})) else '', 到)
        量 = _那樣(查, 們[0]) if len(們) == 1 else ''
        if 向 and (量 or not 們):
            出.append(語.行('升降', 量, '', '長', 向, '差', 數[0]['值'], 段, '', 號, 數[0]['位'], '升降'))
    return 出
