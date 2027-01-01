# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 數詞
import 螺旋語 as 語
from 常識 import 問值
from 基本.查 import 字的用處, 查行, 用處的字, 看不懂
_不全 = {'not', 'almost', 'nearly', 'hardly', 'practically'}

def _是每(字: str) -> bool:
    return '每一個' in 字的用處(字)

def _換號(行: str, 舊: str, 新: str) -> str:
    return re.sub(f'(?<![^\\W\\d_]){re.escape(舊)}(?!\\d)', 新, 行)

def _管誰(料: 查行, 行: list):
    詞 = {d['號']: d for d in 料.全部('詞')}
    數 = 料.全部('數')
    修 = 料.全部('修')
    if any((d['修'] == 'each other' for d in 修)):
        return None
    們 = sorted((d for d in 數 if _是每(d['原字'])), key=lambda d: int(d['位']))
    for d in 們:
        底 = d['跟']
        if d['怎麼跟'] != '其中' and any((x['號'] == 底 and x['修'] == 'other' for x in 修)):
            continue
        if 底 not in 詞:
            raise 看不懂(f"{d['原字']} 後面省了是哪一個")
        幾 = [n for n in 數 if n['跟'] == 底 and n['怎麼跟'] == '幾個' and (not _是每(n['原字']))]
        if d['怎麼跟'] != '其中' and 幾:
            raise 看不懂(f"每 {幾[0]['原字']} 個一組，還不會")
        if len(幾) > 1:
            raise 看不懂(f"{詞[底]['原字']} 有兩個數")
        return (底, {int(d['位'])}, 幾[0] if 幾 else None)
    角們 = 料.全部('角')
    for r in 角們:
        if r['角色'] != '每' or not (字 := next((f for f in 料.全部('字') if f['號'] == r['誰'] and (_是每(f['原字']) or f['級'] == '各')), None)):
            continue
        主 = [x['誰'] for x in 角們 if x['號'] == r['號'] and x['角色'] == '主']
        if len(主) != 1:
            raise 看不懂('好幾個人各自一份，還不會換成一個代表')
        好幾個 = [x for x in dict.fromkeys((x['誰'] for x in 角們 if x['號'] == r['號'] and x['角色'] in ('主', '到', '受'))) if x in 詞 and (詞[x]['單複'] == '多' or any((n['跟'] == x and n['怎麼跟'] == '幾個' and n['值'].isdigit() and (int(n['值']) > 1) for n in 數)))]
        配的 = max((n for n in 數 if n['位'].isdigit() and int(n['位']) < int(字['位']) and n['原字'][:1] and (n['怎麼跟'] in ('幾個', '省略'))), key=lambda n: int(n['位']), default=None)
        動 = next((v for v in 料.動們 if v['號'] == r['號']), None)
        在前 = 動 is not None and int(字['位']) < int(動['位'])
        受們 = [x['誰'] for x in 角們 if x['號'] == r['號'] and x['角色'] == '受']
        底們 = [x for x in 主 if x in 好幾個] if 在前 else [x for x in 好幾個 if (配的 is None or x != 配的['跟']) and (not (x in 受們 and len(受們) > 1))]
        if 字['級'] in ('每', '各'):
            底們 = [x for x in 好幾個 if 配的 and x == 配的['跟']] or [x for x in 主 if x in 好幾個 and (not 配的)]
        if 主[0] in 底們 and len(底們) > 1 or len(底們) != 1:
            raise 看不懂(f"{字['原字']} 說的是哪一種，看不準")
        底 = 底們[0]
        幾 = [n for n in 數 if n['跟'] == 底]
        別的 = [n for n in 數 if n['跟'] != 底 and n['怎麼跟'] in ('幾個', '省略')]
        一串 = 底 not in 受們 and len(別的) > 1 and ({n['跟'] for n in 別的} <= {*受們})
        if len(幾) > 1 or (len(別的) != 1 and (not 一串)):
            raise 看不懂(f"{字['原字']} 說的是哪一種，看不準")
        return (底, {int(字['位'])}, 幾[0] if 幾 else None)
    用處 = [u for u in 料.全部('用處') if u['哪種'] == '每一個']
    掛 = [r for r in 角們 if r['角色'] == '每' and r['號'] in 詞 and (r['誰'] in 詞) and (詞[r['誰']]['單複'] == '多') and (詞[r['誰']]['型別'] != '時間')]
    if len(掛) == 1 and len(用處) == 1 and (not 們):
        底 = 掛[0]['誰']
        幾 = [n for n in 數 if n['跟'] == 底 and n['怎麼跟'] == '幾個']
        if any((r['角色'] == '內' and r['誰'] == 底 for r in 角們)):
            raise 看不懂(f"{用處[0]['原字']} 說的是哪一層，看不準")
        if len(幾) <= 1:
            return (底, {int(用處[0]['位'])}, 幾[0] if 幾 else None)
    隔 = {d['位'] for d in 們}
    if (剩 := [u['原字'] for u in 料.全部('用處') if u['哪種'] == '每一個' and u['位'] not in 隔]):
        raise 看不懂(f'{剩[0]} 說的是誰，沒讀到')
    return None

def _同一件事(料: 查行, 底: str, 已吃) -> None:
    角們 = 料.全部('角')
    我 = [r for r in 角們 if r['誰'] == 底]
    if any((r['角色'] == '每' and (not 料.一個('詞', 號=r['號'])) for r in 我)):
        raise 看不懂('每做一次多少，還不會')
    if any((r['號'] == 底 and r['角色'] == '除外' for r in 角們)):
        raise 看不懂('除了誰以外的每一個，還不會')
    if any((r['角色'] == '比' for r in 我)):
        raise 看不懂('跟每一個比，看不準是哪一個跟哪一個')
    for r in 我:
        if r['角色'] == '主' and [x for x in 角們 if x['號'] == r['號'] and x['角色'] == '主' and (x['誰'] != 底)]:
            raise 看不懂('不只每一個，還有別人一起做')
        if (兩 := [x['誰'] for x in 角們 if x['號'] == r['號'] and x['誰'] in 已吃]):
            raise 看不懂(f"一件事裡有兩個每：{'、'.join(兩)}")
_跟每有關 = {'數': lambda g, 底, 位, 字: g['位'] in 位, '字': lambda g, 底, 位, 字: g['號'] in 字, '用處': lambda g, 底, 位, 字: g['位'] in 位, '角': lambda g, 底, 位, 字: g['角色'] == '每' and g['誰'] in 字, '提到': lambda g, 底, 位, 字: g['號'] == 底, '群': lambda g, 底, 位, 字: g['誰'] == 底}

def 吃(行們: list, 第幾個: int=1, 已吃=()):
    行 = [str(x) for x in 行們]
    料 = 查行(行)
    if (誰 := _管誰(料, 行)) is None:
        return None
    底, 位, 幾 = 誰
    詞 = {d['號']: d for d in 料.全部('詞')}
    d = 詞[底]
    if 幾 and (雙 := 數詞.單位的字(幾['原字'], 數詞.一組當一件)) and (問值.問(雙[1].rstrip('s'), '一組幾個', d['原形']) != 1):
        return None
    if any((f['原字'].lower() in _不全 and f['位'].isdigit() and (int(f['位']) < min(位)) for f in 料.全部('字'))) or any((m['修'].lower() in _不全 and m['號'] == 底 for m in 料.全部('修'))):
        raise 看不懂('不是每一個都這樣')
    if d['型別'] == '時間':
        raise 看不懂(f"每 {d['原形']} 是時間，還不會")
    _同一件事(料, 底, 已吃)
    號 = re.sub('\\d+$', '', 底) + str(90 + 第幾個)
    吃的 = 位 | ({int(幾['位'])} if 幾 else set())
    字號 = {f['號'] for f in 料.全部('字') if f['位'].isdigit() and int(f['位']) in 吃的}
    出 = []
    for x in 行:
        種 = 語.種類(x)
        g = 語.拆(x)[1] if 種 in ('詞', *_跟每有關) else {}
        if 種 in _跟每有關 and _跟每有關[種](g, 底, {str(p) for p in 吃的}, 字號):
            continue
        出.append(_換號(語.改(x, 單複='單', 原字=d['原形']) if 種 == '詞' and g['號'] == 底 else x, 底, 號))
    用 = min(位)
    出 += [語.行('數', '1', 'one', str(用), 號, '幾個', '每'), 語.行('提到', 號, '新的', 'one', str(用), '每')]
    群 = [n for n in 料.全部('詞') if n['號'] != 底 and n['原形'] == d['原形'] and (int(n['位']) < int(d['位']))]
    return (出, {'誰': '每', '代表': 號, '底': 底, '名': d['原形'], '幾個': 幾['值'] if 幾 else '', '哪一批': 群[-1]['號'] if 群 else '', '字': next(iter(sorted(位))), '吃': 吃的, '原': 行})

def 換句(句: str, 記: dict) -> str:
    原 = 記['原']
    詞 = next((d for d in 語.取欄(原, '詞') if d['號'] == 記['底']))
    每們 = [u for u in 語.取欄(原, '用處') if u['哪種'] == '每一個' and int(u['位']) == 記['字']]
    if len(每們) != 1:
        return ''
    每位, 名起 = (記['字'], int(詞['位']))
    名迄 = 名起 + len(詞['原字'])
    每迄 = 每位 + len(每們[0]['原字'])
    if 每位 < 名起:
        中 = 句[每迄:名起] if 詞['單複'] == '單' else ' '
        起, 迄, 名 = (每位, 名迄, (中 + 詞['原形']).strip())
        尾 = 句[迄:]
    else:
        幾 = min([p for p in 記['吃'] if p < 名起], default=名起)
        多說 = 用處的字('又一份') | 用處的字('其餘') if 幾 < 名起 else set()
        修們 = [m for m in 語.取欄(原, '修') if m['號'] == 記['底'] and m['修'].lower() not in 多說]
        修 = [int(m['位']) for m in 修們]
        另們 = [int(m['位']) for m in 語.取欄(原, '修') if m['號'] == 記['底'] and m['修'].lower() in 多說 and (int(m['位']) < 幾)]
        定 = next((int(m['位']) for m in 語.取欄(原, '提到') if m['號'] == 記['底'] and m['怎麼'] == '前面的' and m['位'].isdigit() and (int(m['位']) < 幾)), 幾)
        if 另們 and min(另們) < 定:
            定 = min(另們)
            定 = 定 - 4 if 句[:定].lower().endswith('the ') else 定
        前文 = 句[:定]
        if 修 and (min(修) < 幾 or 幾 == 名起 or {m['修'] for m in 修們} & (用處的字('又一份') | 用處的字('其餘'))):
            return ''
        詞 = {**詞, '原形': 句[min(修):名起] + 詞['原形']} if 修 else 詞
        誰的 = [r['依據'] for r in 語.取欄(原, '角') if r['號'] == 記['底'] and r['角色'] == '屬']
        if 誰的 and (not (len(誰的) == 1 and 幾 < 名起 and (前文.strip() == 誰的[0]))):
            return ''
        if 前文.strip() and (not 誰的):
            return '' if 記['底'] in {r['誰'] for r in 語.取欄(原, '角') if r['角色'] == '主'} else 前文 + ('an ' if 詞['原形'][:1].lower() in 'aeio' else 'a ') + 詞['原形'] + 句[名迄:每位].rstrip() + 句[每迄:]
        起, 名, 尾 = (0, 詞['原形'], 句[名迄:每位].rstrip() + 句[每迄:])
        動 = next((v for v in 語.取欄(原, '動') if int(v['位']) > 名起), None)
        if 動 and 動['時態'] == '現在':
            import 詞形
            三 = 'has' if 動['原形'] == 'have' else 'is' if 動['原形'] == 'be' else 詞形.動詞變化(動['原形']).get('三')
            if not 三 or not 尾.lstrip().startswith(動['原字']):
                return ''
            尾 = 尾.replace(動['原字'], 三, 1)
        if 誰的:
            return 前文 + 名 + 尾
    冠 = 'an' if 名[:1].lower() in 'aeio' else 'a'
    return 句[:起] + (冠.capitalize() if 起 == 0 else 冠) + ' ' + 名 + 尾
_代號 = {'人': '人物', '一群人': '人物', '動物': '動物', '容器': '容器', '家具': '容器', '地方': '容器', '植物': '容器', '車': '容器', '組織': '組織', '店': '組織'}

def 換中文句(句: str, 記: dict) -> tuple:
    原 = 記['原']
    底 = next((d for d in 語.取欄(原, '詞') if d['號'] == 記['底']))
    if not (類 := _代號.get(底['型別'])):
        return ()
    名 = next((類 + x for x in 'ABCDEFG' if 類 + x not in 句))
    底起 = int(底['位'])
    丟 = {*range(min([p for p in 記['吃'] if p < 底起], default=底起), 底起)}
    又提到 = {m['位'] for m in 語.取欄(原, '修') if m['修'] == '同前面的人'}
    接著 = False
    for d in sorted((d for d in 語.取欄(原, '字') if d['位'].isdigit()), key=lambda d: int(d['位'])):
        接著, 拿掉 = (d['級'] == '每', d['位'] in 又提到 or d['級'] in ('各', '每') or (接著 and d['原字'] in ('人', '位', '個')))
        if 拿掉 and int(d['位']) != 底起:
            丟 |= {*range(int(d['位']), int(d['位']) + len(d['原字']))}
    新, 位 = ('', [])
    for i, c in enumerate(句):
        if i == 底起:
            新, 位 = (新 + 名, 位 + [底起] * len(名))
        if i not in 丟 and (not 底起 <= i < 底起 + len(底['原字'])):
            新, 位 = (新 + c, 位 + [i])
    return (新, 位, 名)

def _用到(行: str, 原: list, 名: dict) -> set:
    from . import 傳行
    值們 = 傳行._認領的(行)
    字 = set(re.split('[｜ @]+', 行))
    數 = [d for d in 語.取欄(原, '數') if not _是每(d['原字'])]
    出 = set()
    for d in 數:
        v = 傳行._值(d['值'])
        if v is None or v not in 值們:
            continue
        if sum((傳行._值(n['值']) == v for n in 數)) == 1 or 字 & {d['位'], d['跟'], *名.get(d['跟'], ())}:
            出.add(int(d['位']))
    return 出

def 組(行們: list, 記: dict, 第幾句: int=1) -> list:
    名 = {d['號']: (d['原字'], d['原形']) for d in 語.取欄(記['原'], '詞')}
    出 = []
    for x in 行們:
        行, 位 = x if isinstance(x, tuple) else (str(x), set())
        if 語.種類(行) == '有' and 語.拆(行)[1]['號'].split('@')[0] == 記['代表']:
            continue
        換 = _換號(行, 記['代表'], 記['底'])
        出.append((換, 位 | _用到(換, 記['原'], 名)))
    if not 出:
        return []
    return 出 + [(語.行('代表', f"{記['底']}@{第幾句}", 記['名'], 記['幾個'], '一個', 記['哪一批'], '', f"{記['字']}@{第幾句}"), set(記['吃']))]

def 全吃(行們: list, 最多: int=4):
    行, 記們 = (list(行們), [])
    while (r := 吃(行, len(記們) + 1, {m['代表'] for m in 記們})) is not None:
        行, 記 = r
        記們.append(記)
        if len(記們) > 最多:
            raise 看不懂('一句吃了太多次「每」')
    return (行, 記們)

def 全組(行們: list, 記們: list, 第幾句: int=1) -> list:
    for 記 in reversed(記們):
        行們 = 組(行們, 記, 第幾句)
    return [x if isinstance(x, tuple) else (str(x), set()) for x in 行們]
