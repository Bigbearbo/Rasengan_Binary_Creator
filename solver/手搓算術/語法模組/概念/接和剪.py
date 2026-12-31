# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from 單位換算 import 數後單位
from 基本.查 import _動的上層, 變哪邊
_剪 = {'separate.v.02', 'remove.v.01', 'cut.v.01'}
_接 = {'attach.v.01', 'connect.v.01', 'add.v.01', 'join.v.04'}
_離開 = {'off', 'away', '掉', '走', '去'}
_變小的 = {'shorter', 'narrower'}

def 是在剪(原形: str) -> bool:
    return bool(_動的上層(原形, 4)[0] & {'cut.v.01', 'separate.v.02'})

def _是(查, 動, 類們: set) -> bool:
    return bool(_動的上層(動['原形'], 4)[0] & 類們)

def _那樣(查, 號):
    們 = 查.誰(號, '內') if 查.型別(號) == '地方' else [號]
    return 們[0] if len(們) == 1 and 查.型別(們[0]) not in ('人', '地方', '動物', '時間', '度量') and all((查.數是(n, '一個') for n in 查.數.get(們[0], []))) else ''

def _變長變短的(查, 號) -> str:
    return _那樣(查, 號) or (號 if 號 in 查.卡 and 查.型別(號) == '地方' and (查.卡[號].get('單複') != '多') and all((查.數是(n, '一個') for n in 查.數.get(號, []))) else '')

def _說的是哪邊(查, 們: list) -> list:
    from 尺寸句 import 說尺寸的字
    if len(們) != 1 or 們[0] not in 查.卡 or 說尺寸的字('屬').get(查.卡[們[0]].get('原形')) not in ('長', '寬', '高'):
        return 們
    return (查.誰(們[0], '屬') + 查.誰(們[0], '內'))[:1]

def _長度的(查, 號) -> bool:
    return 查.型別(號) == '度量' and 查.量什麼(數後單位(查.卡[號]['原形'])) == '長度'
_部分 = {'part.n.01', 'part.n.02', 'part.n.03', 'piece.n.01', 'piece.n.08', 'portion.n.01', 'fragment.n.01'}

def _是部分(查, 號) -> bool:
    from 詞網帳 import wn
    w = (查.卡.get(號, {}).get('原形') or '').lower()
    if not w:
        return False
    ss = wn.synsets(w, 'n')[:3]
    return any((y.name() in _部分 for s in ss for p in s.hypernym_paths() for y in p))

def 剪掉一段(底: list) -> bool:
    from types import SimpleNamespace
    查 = SimpleNamespace(卡={d['號']: d for d in 語.取欄(底, '詞')})
    角 = 語.取欄(底, '角')
    走 = {m['號'] for m in 語.取欄(底, '修') if m['修'].lower() in _離開} | {r['號'] for r in 角 if r['角色'] == '從' and (r['依據'] or '').lower() in _離開}
    動們 = {v['號'] for v in 語.取欄(底, '動') if v['號'] in 走 and v['情形'] == '發生'}
    有內 = {r['號'] for r in 角 if r['角色'] == '內'}
    return any((r['號'] in 動們 and (r['角色'] in ('受', '量') and r['誰'] not in 有內 and _是部分(查, r['誰']) or (r['角色'] == '從' and r['誰'] in 有內 and (查.卡.get(r['誰'], {}).get('原形') in ('end', 'tip', 'top')))) for r in 角))

def _剩(查, 動) -> str:
    主, 受 = (查.誰(動['號'], '主'), 查.誰(動['號'], '受'))
    if 動['原形'] == 'remain' and 動['情形'] == '發生' and (len(主) == 1) and (not 受) and _長度的(查, 主[0]):
        數 = [n for n in 查.數.get(主[0], []) if n['值'][:1].isdigit() or n['值'] == 'x']
        內 = [x for x in 查.誰(主[0], '內') if 查.是代(x) or _那樣(查, x)]
        if len(數) == 1 and len(內) <= 1:
            量 = _那樣(查, 內[0]) if len(內) == 1 else ''
            return 語.行('量值', 量, '', '', 數[0]['值'], 主[0], '現在', 動['號'], 數[0]['位'], '升降')
    if 動['原形'] == 'be' and 動['情形'] == '發生' and (len(主) == 1) and (查.是代(主[0]) or _那樣(查, 主[0])):
        量們 = [x for x in 查.誰(動['號'], '量') if _長度的(查, x)]
        事後 = [r['誰'] for r in 查.角.get(動['號'], []) if r['角色'] == '時' and (r['依據'] or '').lower() == 'after' and (r['誰'] in 查.卡) and (查.型別(r['誰']) != '時間')]
        比較的 = any((d['號'] == x and d['級'] == '比較' for x in 查.誰(動['號'], '樣') for d in 查.全部('字')))
        if len(量們) == 1 and 事後 and (not 比較的):
            數 = [n for n in 查.數.get(量們[0], []) if n['值'][:1].isdigit() or n['值'] == 'x']
            if len(數) == 1:
                from 尺寸句 import 說尺寸的字
                哪邊 = next((k for x in 查.誰(動['號'], '樣') if (k := 說尺寸的字('形').get(查.字(x).lower())) in ('寬', '高')), '長')
                return 語.行('量值', 主[0] if 查.是代(主[0]) else _那樣(查, 主[0]), '', 哪邊, 數[0]['值'], 量們[0], '現在', 動['號'], 數[0]['位'], '升降')
    if not 查.誰(動['號'], '剩') or len(主) != 1 or len(受) != 1 or (not _長度的(查, 受[0])) or 查.誰(受[0], '內') or (not _那樣(查, 主[0])):
        return ''
    數 = [n for n in 查.數.get(受[0], []) if n['值'][:1].isdigit() or n['值'] == 'x']
    return 語.行('量值', _那樣(查, 主[0]), '', '', 數[0]['值'], 受[0], '現在', 動['號'], 數[0]['位'], '升降') if len(數) == 1 else ''

def _弄長了(查, 動) -> list:
    from 尺寸句 import 說尺寸的字
    if 動['原形'] != 'make' or 動['情形'] != '發生' or len(查.動們) != 1:
        return []
    比 = [d for d in 查.全部('字') if 說尺寸的字('比大小').get(d['原字'].lower()) in ('length', 'width', 'height', 'depth')]
    量 = [d for d in 查.全部('詞') if _長度的(查, d['號'])]
    物 = [d['號'] for 種 in ('詞', '代') for d in 查.全部(種) if 量 and int(動['位']) < int(d['位'] or 0) < int(量[0]['位'])]
    if not 量 or len(比) != len(量) or len(物) != 1 or (not (查.是代(物[0]) or _變長變短的(查, 物[0]))) or any((len(查.數.get(g['號'], [])) != 1 for g in 量)):
        return []
    位們 = [int(d['位']) for 對 in zip(量, 比) for d in 對]
    if 位們 != sorted(位們):
        return []
    return [語.行('升降', 物[0], '', '長', '降' if b['原字'].lower() in _變小的 else '升', '差', 查.數[g['號']][0]['值'], g['號'], '', 動['號'], 查.數[g['號']][0]['位'], '升降') for g, b in zip(量, 比)]

def _剪一段(查, 動) -> str:
    號 = 動['號']
    if 動['情形'] != '發生' or not _是(查, 動, _剪) or 查.誰(號, '到'):
        return ''
    從, 受 = (查.誰(號, '從'), 查.誰(號, '受'))
    離 = any((m['修'].lower() in _離開 for m in 查.修.get(號, [])))
    if not (離 or 從) or len(受) != 1 or 受[0] not in 查.卡:
        return ''
    物 = 受[0]
    if _長度的(查, 物):
        數們 = 查.數.get(物, [])
        if len(數們) == 1 and (not (數們[0]['值'][:1].isdigit() or 數們[0]['值'] == 'x')):
            內 = [x for x in 查.誰(物, '內') if 查.是代(x) or _那樣(查, x)]
            們 = 從 or 內
            量 = _那樣(查, 們[0]) if len(們) == 1 else ''
            return 語.行('升降', 量, '', '長', '降', '沒說', '', 物, '', 號, 數們[0]['位'], '升降')
        return ''
    段們 = [x for x in 查.誰(物, '內') if _長度的(查, x)]
    段們 += [x for r in 查.全部('連') if r['怎麼連'] == '形容' and r['對誰'] == 物 and (r['號'] in 查.動的) and (查.動的[r['號']]['原形'] == 'measure') for x in 查.誰(r['號'], '受') if _長度的(查, x)]
    if len(段們) == 1:
        數 = [n for n in 查.數.get(段們[0], []) if n['值'][:1].isdigit() or n['值'] == 'x']
        if len(數) == 1:
            量 = _那樣(查, 從[0]) if len(從) == 1 else ''
            return 語.行('升降', 量, '', '長', '降', '差', 數[0]['值'], 段們[0], '', 號, 數[0]['位'], '升降')
    if 離 and (not 段們) and (not 查.誰(物, '內')) and _是部分(查, 物) and all((查.數是(n, '一個') for n in 查.數.get(物, []))):
        量 = _那樣(查, 從[0]) if len(從) == 1 else ''
        return 語.行('升降', 量, '', '長', '降', '沒說', '', '', '', 號, 動['位'], '升降')
    return ''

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
        if (長了 := _弄長了(查, 動)):
            出 += 長了
            continue
        if (幾成 := (_剪掉幾成(查, 動) or _長度變成(查, 動) or _剪一段(查, 動))):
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
            向, 們 = ({'變多': '升', '變少': '降'}.get(變哪邊(動['原形']), '降' if 動['原形'] + 'er' in _變小的 else ''), 受)
        elif 查.類.get(號) == '用掉' and (not 動['原字'].isascii()) and (not 查.誰(段, '內')) and (not 從):
            向, 們 = ('降', [])
        elif 從 or 離:
            從 = 從 or [x for x in 查.誰(段, '內') if 查.是代(x) or _那樣(查, x)] if 離 else 從
            向, 們 = ('降' if 離 and (not 到) or _是(查, 動, _剪) or 變哪邊(動['原形']) == '變少' else '', 從)
        else:
            向, 們 = ('升' if 到 and _是(查, 動, _接) and (查.型別(到[0]) == '地方' or not 查.誰(段, '內') or _是(查, 動, {'add.v.01'})) else '', 到)
        們 = _說的是哪邊(查, 們)
        量 = 們[0] if len(們) == 1 and 查.是代(們[0]) else (_變長變短的 if 色 == '量' else _那樣)(查, 們[0]) if len(們) == 1 else ''
        if 向 and (量 or not 們):
            出.append(語.行('升降', 量, '', '長', 向, '差', 數[0]['值'], 段, '', 號, 數[0]['位'], '升降'))
    return 出
