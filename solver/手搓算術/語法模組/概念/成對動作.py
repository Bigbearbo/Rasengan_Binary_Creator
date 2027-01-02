# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import namedtuple
from fractions import Fraction
import 螺旋語 as 語
import 詞形
from 基本.查 import 動作類, 字的用處, 用處的字
名 = '成對動作'
事 = namedtuple('事', '動 從 到 物 數 段 原字')
_說不準 = frozenset(用處的字('沒說幾個') - {'any'}) | {'couple'}
_代 = {'he', 'she', 'they', 'him', 'her', 'them', 'it'}
_那些 = ('them', 'these', 'those')
_收放 = ('add', 'keep', 'save', 'drop', 'set', 'stick', 'hang', 'tape', 'pin', 'glue')

def 前面的事(行們: list) -> tuple:
    行們 = [x for x in 行們 if isinstance(x, str)]
    填 = {d['代號']: d['填了'] for d in 語.取欄(行們, '填')}
    字, 動, 原, 事們, 價 = ({}, {}, {}, [], {})
    for x in 行們:
        if x.startswith('句｜'):
            for m in re.finditer('([^、｜=]+)=([^=、]+)=([^@、]+)@\\d+', x):
                字.setdefault(m[1], m[3].split('·')[0])
        elif (m := re.match('\\(源 (\\S+) \\S+ \\S+ (\\S+) ', x)):
            動[m[1]] = m[2]
            原[m[1]] = next(iter(re.findall('\\(文 物@\\d+ "([^"]*)"\\)', x)), '')
    for x in 行們:
        if (m := (re.match('\\((移轉|率) (\\S+) \\S+ (\\S+) (\\S+) (\\S+) (\\S+?)\\)?(?: \\(性質 .*\\))?$', x) or re.match('\\((率) (\\S+) \\S+ (\\S+) (\\S+) (\\S+) (\\S+)\\)$', x))):
            甲, 乙, 丙, 丁 = (填.get(w, w) for w in m.groups()[2:])
            if m[1] == '移轉' and re.fullmatch('\\d+(?:[./]\\d+)?', 丁):
                事們.append(事(動.get(m[2], ''), 甲, 乙, 丙, Fraction(丁), m[2], 原.get(m[2], '')))
            elif m[1] == '率' and re.fullmatch('\\d+(?:[./]\\d+)?', 丁) and 丙.startswith('錢'):
                價[乙] = Fraction(丁)
    from 移轉字 import 字 as 表
    for i, e in enumerate(事們):
        if e.到 == '外' and e.動 in 表['借'] and (前 := next((x for x in 事們[:i] if x.段.split('.')[0] == e.段.split('.')[0] and x.從 == e.從 and (x.物 == e.物) and (x.到 != '外')), None)):
            事們[i] = e._replace(到=前.到)
    return (事們, 價, 字)

def 後來才放進去(行們: list) -> bool:
    事們, _, 字 = 前面的事(行們)
    有 = {(m[1], m[2]) for x in 行們 if isinstance(x, str) and (m := re.match('\\((?:量|裝載) \\S+ \\S+ (\\S+) (\\S+) \\d+\\)$', x))}
    return any((甲.到 == 乙.從 and 甲.物 == 乙.物 and (甲.從 in 字) and ((乙.到, 乙.物) in 有) and (甲.從 != 乙.到) for i, 甲 in enumerate(事們) for 乙 in 事們[i + 1:]))

def _手上有(行們: list, 同物, 是主) -> str:
    填 = {d['代號']: d['填了'] for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '填')}
    有 = [(填.get(m[1], m[1]), 填.get(m[2], m[2]), m[3]) for x in 行們 if isinstance(x, str) and (m := re.match('\\(量 \\S+ \\S+ (\\S+) (\\S+) (\\d+)\\)$', x))]
    return next((人 for 人, 東西, 數 in reversed(有) if int(數) > 1 and 同物(東西) and 是主(人)), '')

def _盒子有(行們: list) -> list:
    出 = [(m[1], m[2]) for x in 行們 if isinstance(x, str) and (m := re.match('\\(量 \\S+ \\S+ (容器[A-Z]) (\\S+) \\d+\\)$', x))]
    return 出 if len({k for k, _ in 出}) == 1 else []

def _還剩(事們: list, 那: 事) -> Fraction:
    剩 = {}
    for i, e in enumerate(事們):
        還 = e.數
        for k in [k for k in 剩 if 事們[k].物 == e.物 and e.從 == 事們[k].到 and (e.到 in (事們[k].從, '外') or e.到.startswith('空'))]:
            扣 = min(還, 剩[k])
            剩[k], 還 = (剩[k] - 扣, 還 - 扣)
        剩[i] = e.數
    return 剩[next((i for i, e in enumerate(事們) if e is 那))]

def _一共還剩(事們: list, 那: 事) -> Fraction:
    借 = [e for e in 事們 if (e.從, e.到, e.物) == (那.從, 那.到, 那.物)]
    後 = 事們[事們.index(借[0]) + 1:]
    return sum((e.數 for e in 借), Fraction(0)) - sum((e.數 for e in 後 if e.物 == 那.物 and e.從 == 那.到 and (e.到 in (那.從, '外') or e.到.startswith('空'))))

def _說(從: str, 到: str, 數, 那: 事, 字: dict) -> str:
    人 = lambda k: 字[k] if 字[k][:1].isupper() else f'the {字[k]}'
    頭 = lambda k: 人(k)[0].upper() + 人(k)[1:]
    東西 = f'{數} {(字[那.物] if 數 == 1 or not 那.原字 else 那.原字)}'
    if 從 == '外':
        return f'{頭(到)} gets {東西}.'
    return f'{頭(從)} gives {東西} to {人(到)}.' if 到 != '外' else f'{頭(從)} gives away {東西}.'

def _哪一種(動: dict, 修: set) -> str:
    from 移轉字 import 字
    原 = 動['原形']
    if 原 in 字['還'] or ('back' in 修 and (f'{原} back' in 字['還'] or 動作類(原) == '交出去')):
        return '還'
    if 原 in 字['找到'] or (原 == 'pick' and 'up' in 修):
        return '找到'
    if 原 in 字['弄丟'] or (動作類(原) == '交出去' and 原 in 字['帶收方'] and ('back' not in 修)):
        return '交出'
    return '拿回來' if 'back' in 修 and 動作類(原) == '拿到' else ''

def _大家拿了一些(句: str, 底: list, 行們: list) -> str:
    from 基本.查 import 動作類
    字們 = {d['號']: d['原字'].lower() for d in 語.取欄(底, '字')}
    動們 = 語.取欄(底, '動')
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or 動作類(動們[0]['原形']) not in ('拿到', '用掉', '交出去'):
        return ''
    角 = {r['角色']: 字們.get(r['誰'], '') for r in 語.取欄(底, '角') if r['號'] == 動們[0]['號']}
    有 = [(m[1], m[2]) for x in 行們 if isinstance(x, str) and (m := re.match('\\(量 \\S+ \\S+ (\\S+) (\\S+) \\d+\\)$', x))]
    _, _, 字 = 前面的事(行們)
    每人 = 角.get('主') in ('everyone', 'everybody', 'someone', 'somebody')
    if not 每人 and 'each' not in 字們.values() or 角.get('受') not in (*_說不準 - {'couple'}, *(('one', 'two') if 每人 else ())) or len({o for _, o in 有}) != 1 or any((o.startswith('人') for _, o in 有)):
        return ''
    return f"{('Someone' if 每人 else 句[:int(動們[0]['位'])].replace(' each ', ' ').strip())} {動們[0]['原字']} some {(詞形.複數(字[有[0][1]]) if hasattr(詞形, '複數') else 字[有[0][1]] + 's')}." if 有[0][1] in 字 else ''

def _受段(句: str, 底: list, 號: str) -> dict:
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(底, 種)}
    角 = 語.取欄(底, '角')
    受 = next((r['誰'] for r in 角 if r['號'] == 號 and r['角色'] == '受' and (r['誰'] in 詞)), '')
    if not 受:
        return {}
    d = 詞[受]
    起, 迄 = (int(d['位']), int(d['位']) + len(d['原字']))
    if (內 := next((詞[r['誰']] for r in 角 if r['號'] == 受 and r['角色'] == '內' and (r['誰'] in 詞)), None)):
        迄 = max(迄, int(內['位']) + len(內['原字']))
    數 = next(iter(sorted((n for n in 語.取欄(底, '數') if n['跟'] == 受 and n['位']), key=lambda n: not n['值'][:1].isdigit())), None)
    用 = [(u['哪種'], int(u['位'])) for u in 語.取欄(底, '用處') if u['位']]
    提 = next((t for t in 語.取欄(底, '提到') if t['號'] == 受 and t['位']), None)
    餘 = next((位 for 哪, 位 in 用 if 哪 == '其餘' and (數 and int(數['位']) or 0) <= 位 <= 起), None)
    起 = min([起, *([int(數['位'])] if 數 else []), *([int(提['位'])] if 提 else []), *([餘] if 餘 is not None else []), *(位 for 哪, 位 in 用 if 哪 == '只有' and 數 and (0 < int(數['位']) - 位 < 6))])
    起 -= 4 * (句[max(起 - 4, 0):起].lower() == 'the ')
    前面的 = 提 is not None and 提['怎麼'] == '前面的'
    全 = next((位 for 哪, 位 in 用 if 哪 == '全部' and 數 and (0 < int(數['位']) - 位 < 5)), None)
    每一個 = next((位 for 哪, 位 in 用 if 哪 == '每一個' and 數 and (0 <= int(數['位']) - 位 < 7)), None)
    起 = min((x for x in (起, 全, 每一個) if x is not None))
    全數 = Fraction(數['值']) if 全 is not None and 數['值'].isdigit() else None
    幾成 = Fraction(數['值'].rstrip('*')) if 數 and 數['怎麼跟'] == '其中' and ('/' in 數['值']) else None
    return {'起': 起, '迄': 迄, '餘': 餘 is not None, '幾個': Fraction(數['值']) if 數 and 每一個 is None and (數['怎麼跟'] == '其中') and 數['值'].isdigit() else Fraction(0) if 數 and 數['值'] == 'none' else None, '叫': d['原字'] if 受 in {x['號'] for x in 語.取欄(底, '詞')} and 餘 is None else '', '整批': 餘 is not None or 受 not in {x['號'] for x in 語.取欄(底, '詞')} or 前面的 or (全數 is not None), '全數': 全數, '幾成': 幾成, '單複': d.get('單複', '多')} | ({'別種': True} if 數 and 數['怎麼跟'] != '其中' and (全數 is None) else {})

def _那一批(行們: list) -> tuple:
    事們, _, 字 = 前面的事(行們)
    if len(事們) < 2:
        return ()
    末 = 事們[-1]
    句們 = [x for x in 行們 if isinstance(x, str)]
    選 = [d for d in 語.取欄(句們, '選') if d['代號'] == '成對的那一件']
    指回 = any((f' {末.段} ' in x and '(文 依@' in x and any((f'"{w}")' in x for w in _那些)) for x in 句們)) or (bool(選) and any((f'of {w}' in 選[-1]['根據'] for w in _那些)))
    批 = next((e for e in reversed(事們[:-1]) if e.到 == 末.從 and e.物 == 末.物), None)
    if not 指回 or 批 is None or (not any((re.match(f'\\(量 \\S+ \\S+ {re.escape(末.從)} {re.escape(末.物)} \\d+\\)$', x) for x in 句們))):
        return ()
    剩 = 批.數 - sum((e.數 for e in 事們[事們.index(批) + 1:] if e.從 == 批.到 and e.物 == 批.物))
    return (剩, 批.原字 if 批.原字 and 批.原字.lower() not in _代 else 字[批.物], f'剛拿到的那 {批.數} 個（{批.段}）裡的其餘') if 剩 > 0 else ()
_留 = '留在手上：'

def _留在手上(底: list) -> str:
    動們 = 語.取欄(底, '動')
    if len(動們) != 1 or 動們[0]['情形'] != '發生' or 動們[0]['原形'] != 'keep' or any((r['號'] == 動們[0]['號'] and r['角色'] in ('處', '到') for r in 語.取欄(底, '角'))):
        return ''
    數們 = [n for n in 語.取欄(底, '數') if n['怎麼跟'] == '其中' and n['值'].isdigit()]
    return 數們[0]['值'] if len(數們) == 1 else ''

def _其餘沒動(底: list) -> str:
    動們 = 語.取欄(底, '動')
    角 = {r['角色']: r['誰'] for r in 語.取欄(底, '角') if 動們 and r['號'] == 動們[0]['號']}
    餘 = [d for d in 語.取欄(底, '詞') if d['號'] == 角.get('受') and d['原形'].lower() in 用處的字('其餘')]
    return '其餘的留在原來那裡，沒有動' if len(動們) == 1 and 動們[0]['情形'] == '發生' and (動們[0]['原形'] == 'leave') and 餘 and ('到' not in 角) and (not 語.取欄(底, '數')) else ''

def _其餘是他弄來的(句: str, 底: list, 行們: list) -> str:
    動們, 詞 = (語.取欄(底, '動'), {d['號']: d for d in 語.取欄(底, '詞')})
    if 句.endswith('?') or len(動們) != 1 or 動們[0]['情形'] != '發生' or 語.取欄(底, '數'):
        return ''
    角 = {r['角色']: r['誰'] for r in 語.取欄(底, '角') if r['號'] == 動們[0]['號']}
    餘 = 詞.get(角.get('受'), {})
    if 餘.get('原形', '').lower() not in 用處的字('其餘') or {'從', '到'} & {*角} or 角.get('主') not in 詞:
        return ''
    事們, _, _ = 前面的事(行們)
    if not 事們 or any((e.從 != '外' or e.到 == '外' or (詞形.動詞原形(e.動) != 動們[0]['原形'] and e.動 != 動們[0]['原形']) for e in 事們)) or len({e.物 for e in 事們}) != 1 or (not 事們[-1].原字):
        return ''
    if any((isinstance(x, str) and re.match(f'\\((?:量 \\S+ \\S+ \\S+ {re.escape(事們[-1].物)}|加總) ', x) for x in 行們)):
        return ''
    起 = int(餘['位'])
    前 = 句[:起].rstrip()
    return f"{(前[:-4] if 前.lower().endswith(' the') else 前)} some {事們[-1].原字}{句[起 + len(餘['原字']):]}"

def _放進去(句: str, 底: list, 行們: list) -> tuple:
    動們 = 語.取欄(底, '動')
    if 句.endswith('?') or len(動們) != 1 or 動們[0]['情形'] != '發生' or (動們[0]['原形'] not in _收放 and (not any((d['號'] == 動們[0]['號'] and '放' in d.values() for d in 語.取欄(底, '類'))))):
        return ([], '')
    號 = 動們[0]['號']
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(底, 種)}
    角 = {r['角色']: 詞[r['誰']] for r in reversed(語.取欄(底, '角')) if r['號'] == 號 and r['誰'] in 詞}
    那, 處 = (_受段(句, 底, 號), 角.get('到') or 角.get('處'))
    字們 = {d['原字'].lower() for d in 語.取欄(底, '字')} | {n['原字'].lower() for n in 語.取欄(底, '數')} | {m['修'].lower() for m in 語.取欄(底, '修')}
    if '主' not in 角 or not 處 or 處.get('型別') == '人' or (not 那) or (not 那['整批'] and 那['幾個'] is None) or 那.get('別種') or (那['單複'] == '單' and (not 那['餘'])) or (字們 & {*_說不準, 'back'}):
        return ([], '')
    事們, _, 字 = 前面的事(行們)
    主 = 角['主']['原字'].lower()
    到手 = [k for k, e in enumerate(事們) if e.到 in 字 and (not e.物.startswith('錢') or 字.get(e.物, '').lower() in ('coin', 'coins')) and (主 in _代 or 字[e.到].lower() == 主) and 字[e.到][:1].isupper()]
    if not 到手 and 主 in _代 and (len((只 := {e.到 for e in 事們 if e.到 in 字 and e.到.startswith('未分類')})) == 1):
        到手 = [k for k, e in enumerate(事們) if e.到 in 只]
    少了 = lambda k: sum((e.數 for e in 事們[k + 1:] if e.物 == 事們[k].物 and e.從 == 事們[k].到), Fraction(0))
    留著 = Fraction(sum((int(d['為什麼'].removeprefix(_留)) for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '丟') if d.get('為什麼', '').startswith(_留))))
    哪批 = next((k for k in reversed(到手) if not 那['餘'] or 少了(k) or 留著), None)
    if 哪批 is None:
        return ([], '')
    批, 出去 = (事們[哪批], 少了(哪批) + 留著)
    if __import__('概念.容量', fromlist=['x']).加在原來上(動們[0]['原形']) and any((re.match(f'\\(量 \\S+ \\S+ {re.escape(批.到)} {re.escape(批.物)} \\d', x) for x in 行們 if isinstance(x, str))):
        return ([], '')
    if 那['叫'] and 詞形.幹(那['叫']) != 詞形.幹(字[批.物]):
        return ([], '')
    數 = 批.數 * 那['幾成'] if 那['幾成'] is not None else 批.數 - 出去 if 那['幾個'] is None else 那['幾個']
    if 數 > 批.數 - 出去 or 數 < 0 or 數.denominator != 1 or (那['餘'] and (not 出去)) or (那['幾個'] and 主 not in _代 and (動們[0]['原形'] not in _收放)) or (那['全數'] not in (None, 批.數)):
        return ([], '')
    起, 迄, 新 = (那['起'], 那['迄'], 句)
    動起, 動迄 = (int(動們[0]['位']), int(動們[0]['位']) + len(動們[0]['原字']))
    叫 = 批.原字 if 批.原字.lower() not in _代 and 批.原字 else 字[批.物]
    if 批.數 == 1 and (多 := [w for x in 行們 if isinstance(x, str) and x.startswith('(源 ') and (f'{叫}s' in x) for w in (叫 + 's',)]):
        叫 = 多[0]
    新 = 新[:起] + f'{數} {叫}' + 新[迄:]
    if 動們[0]['原形'] in _收放:
        新 = f'{新[:動起]}puts{新[動迄:]}'
    if 主 in _代:
        主起 = int(角['主']['位'])
        新 = f'{新[:主起]}{字[批.到]}{新[主起 + len(主):]}'
    return ([新], f"剛拿到的那 {批.數} 個（{批.段}）{(f'，出去了 {出去} 個' if 出去 else '')}")

def _誰給的(行們: list) -> str:
    事們, _, 字 = 前面的事(行們)
    誰們 = {e.從 for e in 事們}
    return ('' if 字[誰][:1].isupper() else 'the ') + 字[誰] if len(誰們) == 1 and (誰 := next(iter(誰們))) in 字 and 字[誰] else ''

def _後面沒有了(句: str, 底: list) -> tuple:
    動們 = 語.取欄(底, '動')
    無 = next((d for d in 語.取欄(底, '字') if d['原字'].lower() == 'none'), None)
    有 = next((d for d in 動們 if d['原形'] == 'have'), None)
    if 句.endswith('?') or 無 is None or 有 is None or (有 is 動們[0]) or (not 0 < int(無['位']) - int(有['位']) < 6) or (句[int(無['位']) + 4:].strip(' .') not in ('', 'left')):
        return ([], '')
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(底, 種)}
    主 = next((詞[r['誰']] for r in 語.取欄(底, '角') if r['號'] == 動們[0]['號'] and r['角色'] == '主' and (r['誰'] in 詞)), None)
    前 = 句[:int(有['位'])].rstrip(' ,')
    if 主 is None or not 前.endswith(' and'):
        return ([], '')
    return ([前[:-4].rstrip(' ,') + '.', f"{句[int(主['位']):int(主['位']) + len(主['原字'])]} {句[int(有['位']):]}"], '後半說的是給完以後')

def _用在那一個(句: str, 底: list, 行們: list) -> tuple:
    from 基本.查 import 動作類
    動們 = [d for d in 語.取欄(底, '動') if d['情形'] == '發生' and d['時態'] == '過去' and (d['原形'] == 'use' or 動作類(d['原形']) == '用掉')]
    if 句.endswith('?') or not 動們 or len(動們) != len(語.取欄(底, '動')):
        return ([], '')
    號們 = {d['號'] for d in 動們}
    為 = {r['誰'] for r in 語.取欄(底, '角') if r['號'] in 號們 and r['角色'] == '為' and (r['依據'] == 'for')}
    一 = sorted({int(n['位']): n['原字'] for n in 語.取欄(底, '數') if n['跟'] in 為 and n['原字'].lower() in ('a', 'an', 'one') and n['位']}.items(), reverse=True)
    物 = {詞形.幹(d['原字'].lower()) or d['原字'].lower() for d in 語.取欄(底, '詞') for r in 語.取欄(底, '角') if r['號'] in 號們 and r['角色'] == '受' and (r['誰'] == d['號'])}
    有過 = {詞形.幹(m[1].lower()) or m[1].lower() for x in 行們 if isinstance(x, str) and x.startswith('(源 ') and (' 持有 ' in x) and (m := re.search('\\(文 物@\\d+ "([^"]*)"\\)', x))}
    if not 一 or not 有過 or (物 and (not 物 & 有過)):
        return ([], '')
    for 位, 字 in 一:
        句 = f'{句[:位]}the{句[位 + len(字):]}'
    return ([句], '真的用掉了，不是一個要用幾個')

def _是還錢(句: str, 底: list) -> tuple:
    動們 = 語.取欄(底, '動')
    角 = [r for r in 語.取欄(底, '角') if len(動們) == 1 and r['號'] == 動們[0]['號']]
    if 句.endswith('?') or not 角 or 動們[0]['情形'] != '發生' or (動們[0]['原形'] not in ('pay', 'repay')) or any((r['角色'] == '每' for r in 角)):
        return ()
    if 動們[0]['原形'] == 'pay' and (not any((m['修'].lower() == 'back' for m in 語.取欄(底, '修')))):
        return ()
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(底, 種)}
    if any((r['角色'] == '受' and r['誰'] not in 詞 for r in 角)):
        return ()
    主, 到, 受 = (next((詞[r['誰']] for r in 角 if r['角色'] == 哪 and r['誰'] in 詞), None) for 哪 in ('主', '到', '受'))
    數 = next((n for n in 語.取欄(底, '數') if 受 and n['跟'] == 受['號'] and n['位']), None)
    if (數 is None or 受.get('型別') != '錢') and (錢 := [(詞[n['跟']], n) for n in 語.取欄(底, '數') if n['跟'] in 詞 and 詞[n['跟']].get('型別') == '錢' and n['位']]):
        (受, 數), 到 = (錢[0], 到 or (受 if 受 and 受 is not 錢[0][0] else None))
    if 受 and (not 到) and (not 數) and (受.get('型別') == '人' or 受['原字'].lower() in _男女):
        到, 受 = (受, None)
    return (主, 到, 受, 數) if 主 and (數 or not 受) else ()

def _還錢(句: str, 底: list, 行們: list) -> str:
    if not (件 := _是還錢(句, 底)):
        return ''
    主, 到, 受, 數 = 件
    前句 = list(dict.fromkeys((d['詞'] if '詞' in d else d['丟的'] for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '丟') if d.get('為什麼') == _欠著呢)))
    事們, _, 字 = 前面的事(行們)
    from 移轉字 import 字 as 表
    物 = 受['原形'] if 受 and 受.get('型別') not in ('錢', None) and 數 and 數['值'].isdigit() else ''
    同物 = lambda e: 字.get(e.物) == 物 if 物 else e.物.startswith('錢')
    借們 = [e for e in 事們 if e.動.replace('·', ' ') in 表['借'] and 同物(e) and (e.從 in 字) and (e.到 in 字)]
    if 借們:
        欠, 主們 = (字[借們[-1].到], [字[e.從] for e in 借們])
        餘 = {字[k]: sum((e.數 for e in 借們 if e.從 == k), Fraction(0)) - sum((e.數 for e in 事們 if e.到 == k and e not in 借們 and 同物(e)), Fraction(0)) for k in {e.從 for e in 借們}}
        全 = {字[k]: sum((e.數 for e in 借們 if e.從 == k), Fraction(0)) for k in {e.從 for e in 借們}}
    elif not 物 and 前句 and (記 := _欠帳(前句, [w for w in dict.fromkeys(字.values()) if w[:1].isupper()])):
        欠, 主們 = (記[0], list(記[1]))
        全 = {k: v[0] for k, v in 記[1].items()}
        餘 = {k: v - sum((e.數 for e in 事們 if e.到 in 字 and 字[e.到] == k and e.物.startswith('錢')), Fraction(0)) for k, v in 全.items()}
    else:
        return ''
    主們 = [k for k in dict.fromkeys(主們) if k and _合(到['原字'] if 到 else '', k)]
    if len(主們) != 1 or not _合(主['原字'], 欠):
        return ''
    誰 = 主們[0]
    if 數 is None:
        幾 = 餘[誰]
    elif 受.get('型別') == '錢' and 數['值'] == 'some':
        return f'{欠} returned some dollars to {誰}.'
    elif (物 or 受.get('型別') == '錢') and 數['值'].isdigit():
        幾 = Fraction(數['值'])
    elif 數['怎麼跟'] == '其中' and 受['原字'].lower() in _代:
        幾 = 全[誰] * Fraction(數['值'].rstrip('*')) if '/' in 數['值'] else 餘[誰] if 數['值'] == 'all' else None
    else:
        幾 = None
    return f"{欠} returned {幾} {(受['原字'] if 物 else 'dollars')} to {誰}." if 幾 is not None and 幾.denominator == 1 and (0 <= 幾 <= 餘[誰]) else ''
_問欠 = (('還欠', re.compile('(?i)^how (?:much(?: money)?|many dollars) (?:does|do|did|will) (?P<誰>[A-Za-z ]+?) (?:still |now )?(?:owe|owes)(?: (?P<主人>(?!now\\b|in\\b|altogether\\b)[A-Za-z]+))?(?: now| in the end| in all| in total| altogether)?\\?$')), ('還欠', re.compile('(?i)^how (?:much(?: more)?(?: money)?|many(?: more)? dollars) (?:(?:does|do|did) (?P<誰>[A-Za-z ]+?) (?:still )?(?:have|need) (?:left )?to|(?:must|should) (?P<誰二>[A-Za-z]+)(?: still)?) (?:pay|repay|give|return)(?: back)?(?: (?:to )?(?P<主人>(?!back\\b)[A-Za-z]+))?(?: back)?\\?$')), ('還了', re.compile('(?i)^how (?:much(?: money)?|many dollars) (?:did|has|have) (?P<誰>[A-Za-z ]+?) (?:pay|paid|repay|repaid|give|given)(?: (?P<主人>(?!back\\b|in\\b|so\\b)[A-Za-z]+))?(?: back)?(?: in all| altogether| in total| so far)?\\?$')))
_男女 = {'he': 'm', 'him': 'm', 'she': 'f', 'her': 'f'}

def _合(字: str, 名: str) -> bool:
    from 補空格 import 性別
    return not 字 or 字.lower() == 名.lower() or (字.lower() in _男女 and 性別(名) in (_男女[字.lower()], None))

def _欠帳(描述: list, 人們=()) -> tuple:
    import 接基本行
    import 拆兩句
    欠, 帳, 人們 = ('', {}, [*人們])
    for 句 in (x for s in 描述 for x in 拆兩句.拆(s)):
        底 = list(接基本行.基本行(句))
        詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(底, 種)}
        人們 += [d['原字'] for d in 語.取欄(底, '詞') if d['型別'] == '人' and d['原字'][:1].isupper() and (d['原字'] not in 人們)]
        for v in 語.取欄(底, '動'):
            if v['原形'] not in ('owe', 'lend', 'loan', 'borrow', 'pay', 'repay', 'return', 'give'):
                continue
            角 = {r['角色']: 詞[r['誰']] for r in 語.取欄(底, '角') if r['號'] == v['號'] and r['誰'] in 詞}
            名 = {k: d['原字'] for k, d in 角.items()}
            受 = 角.get('受')
            數 = next((n for n in 語.取欄(底, '數') if 受 and n['跟'] == 受['號']), None)
            if (數 is None or 受.get('型別') != '錢') and (錢的 := [(詞[n['跟']], n) for n in 語.取欄(底, '數') if n['跟'] in 詞 and 詞[n['跟']].get('型別') == '錢']) and (len(錢的) == 1):
                名.setdefault('到', 受['原字'] if 受 and 受 is not 錢的[0][0] else '')
                受, 數 = 錢的[0]
            回 = any((m['修'].lower() == 'back' for m in 語.取欄(底, '修'))) or v['原形'] in ('repay', 'return')
            是錢 = bool(受) and 受.get('型別') == '錢'
            if v['情形'] != '發生' or '每' in 角 or any((r['角色'] == '每' for r in 語.取欄(底, '角'))) or any((n['值'] in ('each', 'every') or '%' in n['原字'] for n in 語.取欄(底, '數'))):
                return ()
            if v['原形'] in ('owe', 'lend', 'loan', 'borrow'):
                if not 是錢 or not 數 or (not 數['值'].isdigit()):
                    return ()
                甲, 乙 = (名.get('主', ''), 名.get('到', '')) if v['原形'] == 'owe' else (名.get('到', ''), 名.get('主', '')) if v['原形'] != 'borrow' else (名.get('主', ''), 名.get('從', ''))
                if not 欠 and 甲.lower() in _男女 and (len((可 := [x for x in 人們 if _合(甲, x) and x != 乙])) == 1):
                    甲 = 可[0]
                if not 欠 and (甲.lower() in _代 or not 甲) or (欠 and (not _合(甲, 欠))):
                    return ()
                欠 = 欠 or 甲
                誰們 = [k for k in 帳 if _合(乙, k)]
                if 乙.lower() in _代 or (not 乙 and 帳):
                    if len(誰們) != 1:
                        return ()
                    乙 = 誰們[0]
                有 = 帳.setdefault(乙, [Fraction(0), [], None])
                if 有[2] is not None:
                    return ()
                if v['原形'] == 'owe' and (有[0] or 有[1]):
                    有[2] = Fraction(數['值'])
                else:
                    有[0] += Fraction(數['值'])
                continue
            if not 欠 or not _合(名.get('主', ''), 欠) or (not 回 and '到' not in 角):
                continue
            誰們 = [k for k in 帳 if _合(名.get('到', ''), k)]
            if not 誰們 and (not 回):
                continue
            if len(誰們) != 1 or 帳[誰們[0]][2] is not None:
                return ()
            有 = 帳[誰們[0]]
            餘 = lambda: 有[0] - sum((x for x in 有[1] if x is not None))
            if not 受 or 數 is None:
                if 受 and (not 是錢) and (受['原字'].lower() not in _代) or not 回:
                    return ()
                有[1].append(餘())
            elif 數['怎麼跟'] == '其中' or 受['原字'].lower() in _代:
                有[1].append(有[0] * Fraction(數['值'].rstrip('*')) if '/' in 數['值'] else 餘() if 數['值'] == 'all' else None)
            elif 是錢:
                有[1].append(Fraction(數['值']) if 數['值'].isdigit() else None)
    return (欠, 帳) if 欠 else ()

def _答欠(描述: list, 問句: str):
    if not (中 := next(((種, m) for 種, 式 in _問欠 if (m := 式.match(問句))), None)) or not (記 := _欠帳(描述)):
        return None
    from 事實種類 import 題目沒說
    種, m = 中
    欠, 帳 = 記
    誰, 主人 = (m['誰'] or m.groupdict().get('誰二') or '', m['主人'] or '')
    們 = [k for k in 帳 if _合(主人, k)]
    if not _合(誰, 欠) or not 們 or (主人 and len(們) != 1):
        return None
    借, 還 = (Fraction(0), Fraction(0))
    for k in 們:
        借了, 還了, 還有 = 帳[k]
        知 = sum((x for x in 還了 if x is not None), Fraction(0))
        if 還有 is not None and (還了.count(None) == 1 or not 還了):
            知 = 借了 - 還有
        elif None in 還了:
            因 = '還了多少沒說'
            return {'判': '拒', '答': None, '因': 題目沒說(因), '說了算': 因, '題目沒說': True, '選': [], '表': '', '問行們': []}
        elif 還有 is not None and 還有 != 借了 - 知:
            return None
        if 知 > 借了 or 知 < 0:
            return None
        借, 還 = (借 + 借了, 還 + 知)
    if 種 == '還了' and (not any((帳[k][1] or 帳[k][2] is not None for k in 們))):
        return None
    return {'判': '答', '答': 借 - 還 if 種 == '還欠' else 還, '因': '', '選': [語.行('選', 種, f'＋{借} －{還}', '借的減掉還的', 名)], '表': f'還欠 ＝ {借} － {還}', '問行們': []}

def _送到這裡(句: str, 底: list, 行們: list) -> str:
    from 移轉字 import 字 as 表
    動們 = 語.取欄(底, '動')
    角 = [r for r in 語.取欄(底, '角') if len(動們) == 1 and r['號'] == 動們[0]['號']]
    if 句.endswith('?') or not 角 or 動們[0]['原形'] not in 表['新的才是進來'] or (動們[0]['情形'] != '發生') or (not any((r['角色'] == '主' and r['誰'] == '空' for r in 角))) or any((r['角色'] in ('到', '從', '處') for r in 角)):
        return ''
    物 = next((d for d in 語.取欄(底, '詞') for r in 角 if r['角色'] == '受' and r['誰'] == d['號']), None)
    行 = [x for x in 行們 if isinstance(x, str)]
    這裡 = {d['代號'] for d in 語.取欄(行, '填') if d.get('填了') == '那裡'}
    叫 = lambda w: 詞形.幹(w.lower()) or w.lower()
    量們 = {m[1] for x in 行 if (m := re.match('\\(量 (\\S+) \\S+ (\\S+) ', x)) and m[2] in 這裡 | {'那裡'}}
    if 物 is None or not any((x.startswith('(源 ') and x.split()[1] in 量們 and (m := re.search('\\(文 物@\\d+ "([^"]*)"\\)', x)) and (叫(m[1]) == 叫(物['原字'])) for x in 行)):
        return ''
    return f"{句[:int(物['位']) + len(物['原字'])]} {('arrived' if 動們[0]['時態'] == '過去' else 'arrive')}."

def _退了多少錢(句: str, 底: list) -> list:
    動們 = 語.取欄(底, '動')
    角 = [r for r in 語.取欄(底, '角') if len(動們) == 1 and r['號'] == 動們[0]['號']]
    if 句.endswith('?') or not 角 or 動們[0]['原形'] != 'return' or (動們[0]['情形'] != '發生'):
        return []
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(底, 種)}
    主, 受, 價 = (next((詞[r['誰']] for r in 角 if r['角色'] == 哪 and r['誰'] in 詞), None) for 哪 in ('主', '受', '價'))
    數 = {n['跟']: n for n in 語.取欄(底, '數') if n['位']}
    if None in (主, 受, 價) or 價['號'] not in 數 or 受['號'] not in 數 or (not 數[價['號']]['值'].replace('.', '', 1).isdigit()):
        return []
    每 = any((r['角色'] == '每' for r in 角))
    if 每 and (not 數[受['號']]['值'].isdigit()):
        return []
    錢數 = Fraction(數[價['號']]['值']) * (int(數[受['號']]['值']) if 每 else 1)
    錢數 = str(錢數) if 錢數.denominator == 1 else f'{float(錢數):.2f}'
    誰 = 句[int(主['位']):int(主['位']) + len(主['原字'])]
    return [句[:int(受['位']) + len(受['原字'])] + '.', f'{誰} got {錢數} dollars back.'] if 價['原形'] in ('dollar', '$') else []

def _每個退多少(句: str, 底: list, 行們: list) -> str:
    動們 = 語.取欄(底, '動')
    詞 = {d['號']: d for d in 語.取欄(底, '詞')}
    角 = [r for r in 語.取欄(底, '角') if len(動們) == 1 and r['號'] == 動們[0]['號']]
    if 句.endswith('?') or not 角 or 動們[0]['原形'] not in ('get', 'receive', 'give', 'pay', 'refund') or (動們[0]['情形'] != '發生'):
        return ''
    數 = {n['跟']: n for n in 語.取欄(底, '數') if n['位'] and n['值'].isdigit()}
    錢 = next((詞[r['誰']] for r in 角 if r['角色'] in ('受', '量') and r['誰'] in 數 and (詞.get(r['誰'], {}).get('型別') == '錢')), None)
    每 = next((詞.get(n['跟']) or {'原字': '', '位': str(len(句.rstrip('.')))} for n in 語.取欄(底, '數') if n['值'] in ('each', 'every') and int(n['位']) > int((錢 or {'位': 0})['位']) and (n['跟'] in 詞 or 句[int(n['位']) + len(n['原字']):].strip(' .') in ('', 'one'))), None)
    事們, _, 字 = 前面的事(行們)
    if 每 is None and any((r['角色'] == '為' and r['依據'].lower() == 'for' and (d['原字'].lower() == 'each') for r in 角 for d in 語.取欄(底, '字') if d['號'] == r['誰'])):
        每 = {'原字': '', '位': str(len(句.rstrip('.')))}
    if 錢 is None or 每 is None or (not 事們) or (事們[-1].動 not in ('return', 'take·back')) or (每['原字'] and 詞形.幹(字.get(事們[-1].物, '').lower()) != 詞形.幹(每['原字'].lower()) and (字.get(事們[-1].物, '').lower() != 每['原字'].lower())):
        return ''
    位 = int(數[錢['號']]['位'])
    迄 = int(每['位']) + len(每['原字'])
    中 = 句[int(錢['位']) + len(錢['原字']):迄]
    return f"{句[:位]}{int(數[錢['號']]['值']) * 事們[-1].數} dollars{(' back' if ' back' in 中 else '')}{句[迄:]}"

def _加到那裡(句: str, 底: list, 行們: list) -> str:
    動們 = 語.取欄(底, '動')
    角 = [r for r in 語.取欄(底, '角') if 動們 and r['號'] == 動們[0]['號']]
    if 句.endswith('?') or len(動們) != 1 or 動們[0]['原形'] != 'add' or (動們[0]['情形'] != '發生') or ('每' not in {r['角色'] for r in 角}) or any((r['角色'] in ('到', '處') for r in 角)):
        return ''
    物 = next((d for d in 語.取欄(底, '詞') for r in 角 if r['角色'] == '受' and r['誰'] == d['號']), None)
    if 物 is None or (物['型別'] in ('度量', '錢', '時間') and (not any((r['角色'] == '久' for r in 角)))):
        return ''
    叫 = lambda w: 詞形.幹(w.lower()) or w.lower()
    有的 = {m[1] for x in 行們 if isinstance(x, str) and x.startswith('(源 ') and (' 持有 ' in x) and (m := re.search('\\(文 主@\\d+ "([^"]*)"\\)', x)) and (件 := re.search('\\(文 物@\\d+ "([^"]*)"\\)', x)) and (叫(件[1]) == 叫(物['原字']))}
    if len(有的) != 1 or (處 := next(iter(有的)))[:1].isupper():
        return ''
    迄 = int(物['位']) + len(物['原字'])
    return f'{句[:迄]} to the {處}{句[迄:]}'

def _多出來的(句: str, 底: list, 行們: list, 值: str) -> tuple:
    動們 = 語.取欄(底, '動')
    數 = [n for n in 語.取欄(底, '數') if n['值'].isdigit()]
    if 句.endswith('?') or len(數) != 1 or 數[0]['值'] != 值 or (not 動們) or (動們[0]['原形'] not in ('have', 'be')):
        return ([], '')
    物 = next((d for d in 語.取欄(底, '詞') if d['號'] == 數[0]['跟']), None)
    行 = [x for x in 行們 if isinstance(x, str)]
    量們 = [m for x in 行 if (m := re.match('\\(量 (\\S+) (\\S+) (\\S+) (\\S+) (\\d+)\\)$', x))]
    源字 = {m[1]: dict(re.findall('\\(文 (\\S+)@\\d+ "([^"]*)"\\)', x)) for x in 行 if (m := re.match('\\(源 (\\S+) ', x))}
    from 大類小類 import 是一種
    if 物 is None or not 量們:
        return ([], '')
    前 = 量們[-1]
    if (詞形.幹(源字.get(前[1], {}).get('物', '').lower()) or '') != (詞形.幹(物['原字'].lower()) or 物['原字'].lower()):
        return ([], '')
    填 = {d['代號']: d['填了'] for d in 語.取欄(行, '填') if '填了' in d}
    搬們 = [m for x in 行[行.index(前[0]):] if (m := re.match('\\(移轉 (\\S+) (\\S+) (\\S+) (\\S+) (\\S+) (\\S+)\\)$', x))]
    if not 搬們 or any((not m[5].startswith('容器') and (not 是一種(詞形.幹(源字.get(m[1], {}).get('物', '').lower()) or 源字.get(m[1], {}).get('物', '').lower(), 'container')) for m in 搬們)) or any((x.startswith(('(率 ', '(裝載 ')) for x in 行)):
        return ([], '')
    向 = {1 if 填.get(m[4], m[4]) == 前[3] else -1 if 填.get(m[3], m[3]) == 前[3] else 0 for m in 搬們}
    差 = int(數[0]['值']) - int(前[5])
    if len(向) != 1 or 差 * next(iter(向)) <= 0:
        return ([], '')
    誰 = 源字.get(前[1], {}).get('主', '')
    if not 誰:
        return ([], '')
    誰 = 誰 if 誰[:1].isupper() else f'The {誰}'
    return ([f"{誰} {('got' if 差 > 0 else 'lost')} some {物['原字']}.", 句], f"裝在裡面的 {物['原字']} 幾個沒說，可是現在有幾個說了")

def 兜攏(題: str, 行們: list) -> tuple:
    import 接基本行
    import 題文正規
    句們 = 題文正規.切句(題)
    行 = [x for x in 行們 if isinstance(x, str)]
    for k, 句 in enumerate(句們[:-1]):
        for i, x in enumerate(行):
            if k and re.match('\\(量 \\S+ \\S+ \\S+ \\S+ \\d+\\)$', x) and (補了 := _多出來的(句, 接基本行.基本行(句), 行[:i], x[:-1].split()[-1]))[0]:
                return (' '.join([*句們[:k], *補了[0], *句們[k + 1:]]), 補了[1])
    return ('', '')
_給完 = '：全部，給完就沒有了'

def 全給掉的(行們: list) -> str:
    return next((d['根據'].partition(_給完)[0] for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '選') if _給完 in d['根據']), '')

def _全給掉(句: str, 底: list, 行們: list) -> tuple:
    from 基本.查 import 動作類
    動們 = 語.取欄(底, '動')
    if 句.endswith('?') or not 動們 or 動們[0]['情形'] != '發生' or any((d['情形'] == '發生' for d in 動們[1:])) or (動作類(動們[0]['原形']) not in ('交出去', '用掉', '用錢換出去') and _哪一種(動們[0], {x['修'].lower() for x in 語.取欄(底, '修') if x['號'] == 動們[0]['號']}) != '交出'):
        return ([], '')
    號 = 動們[0]['號']
    角 = 語.取欄(底, '角')
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(底, 種)}
    受 = next((詞[r['誰']] for r in 角 if r['號'] == 號 and r['角色'] == '受' and (r['誰'] in 詞)), None)
    主 = next((詞[r['誰']] for r in 角 if r['號'] == 號 and r['角色'] == '主' and (r['誰'] in 詞)), None)
    if 受 is None or 主 is None or 受.get('單複') != '多' or (受.get('型別') == '錢'):
        return ([], '')
    迄 = int(受['位']) + len(受['原字'])
    數 = next((n for n in 語.取欄(底, '數') if n['跟'] == 受['號'] and n['值'].isdigit() and (int(n['值']) > 0) and n['位']), None)
    屬 = next((詞[r['誰']] for r in 角 if r['號'] == 受['號'] and r['角色'] == '屬' and (r['誰'] in 詞)), None)
    全 = [int(u['位']) for u in 語.取欄(底, '用處') if u['哪種'] in ('全部', '每一個') and u['位'] and (int(動們[0]['位']) < int(u['位']) < int(受['位']))]
    最後 = [int(m['位']) for m in 語.取欄(底, '修') if m['號'] == 受['號'] and m['位'] and (m['修'].lower() in ('last', 'remaining'))]
    if 數 is not None and 數['怎麼跟'] == '其中' and 最後 and (not 全):
        return ([], '')
    if 數 is None or not (全 and (屬 or 最後) or 最後) or (屬 and (not 屬['號'].startswith('代'))):
        return ([], '')
    起 = min([*全, *最後, int(數['位']), *([int(屬['位'])] if 屬 else [])])
    名起 = max([int(數['位']) + len(數['原字']), *([int(屬['位']) + len(屬['原字'])] if 屬 else []), *(p + len('remaining' if 句[p:p + 9].lower() == 'remaining' else 'last') for p in 最後)])
    名 = 句[名起:迄].strip()
    前 = 句[:起].rstrip()
    if 前.lower().endswith(' the'):
        前 = 前[:-4].rstrip()
    誰 = 句[int(主['位']) - (4 if 句[max(int(主['位']) - 4, 0):int(主['位'])].lower() == 'the ' else 2 if 句[max(int(主['位']) - 2, 0):int(主['位'])].lower() == 'a ' else 0):int(主['位']) + len(主['原字'])]
    誰 = _誰給的(行們) or 誰 if 主['號'].startswith('代') else 誰
    誰 = 'The' + 誰[1:] if 誰.lower().startswith('a ') else 誰[0].upper() + 誰[1:]
    if not 名 or re.search('\\d', 名):
        return ([], '')
    return ([f"{前} {數['值']} {名}{句[迄:]}", f"Now {(誰 if 誰[:4] != 'The ' else 'the ' + 誰[4:])} has 0 {名}."], f'{句[起:迄]}{_給完}')

def _一個也沒有(句: str, 底: list, 行們: list) -> str:
    動們 = 語.取欄(底, '動')
    無 = next((d for d in 語.取欄(底, '字') if d['原字'].lower() == 'none'), None)
    沒剩 = 無 is not None and 句[int(無['位']):].strip(' .').lower() in ('none left', 'none were left', 'none was left', 'none are left')
    沒有 = [d for d in 動們 if d['原形'] in ('have', 'be') and d['情形'] == '沒做' and any((n['值'] == 'any' for n in 語.取欄(底, '數'))) and any((r['角色'] == '剩' and r['號'] == d['號'] for r in 語.取欄(底, '角'))) and 句.rstrip(' .').lower().endswith('any left')]
    if 沒有 and len(動們) == 1:
        無 = {'位': str(句.lower().rindex('any left'))}
    if not 句.endswith('?') and (沒剩 or 沒有) and ({d['原形'] for d in 動們} <= {'have', 'leave', 'be'}):
        物 = next((m[1] for x in reversed(行們) if isinstance(x, str) and x.startswith('(源 ') and (m := re.search('\\(文 物@\\d+ "([^"]*)"\\)', x))), '')
        事們, _, _ = 前面的事(行們)
        主 = next((d for d in 語.取欄(底, '詞') for r in 語.取欄(底, '角') if r['角色'] == '主' and r['誰'] == d['號'] and (d.get('型別') == '人')), None)
        名 = 主['原字'] if 主 else _誰給的(行們)
        return f'Now {名} has 0 {物}.' if 物 and 名 else f"{句[:int(無['位'])]}0 {物}." if 物 and 沒剩 and 句[:int(無['位'])].strip() else ''
    if 句.endswith('?') or len(動們) != 1 or 動們[0]['原形'] != 'have' or (無 is None) or (句[int(無['位']) + 4:].strip(' .') not in ('', 'left', 'remaining', 'now', 'left now')) or (not any((r['號'] == 動們[0]['號'] and r['角色'] == '受' and (r['誰'] == 無['號']) for r in 語.取欄(底, '角')))):
        return ''
    物 = next((m[1] for x in reversed(行們) if isinstance(x, str) and x.startswith('(源 ') and (m := re.search('\\(文 物@\\d+ "([^"]*)"\\)', x))), '')
    return f"{句[:int(無['位'])]}0 {物}." if 物 else ''

def _那一批的幾成(句: str, 底: list, 行們: list) -> tuple:
    動們 = 語.取欄(底, '動')
    if 句.endswith('?') or len(動們) != 1 or 動們[0]['情形'] != '發生' or (_哪一種(動們[0], {x['修'].lower() for x in 語.取欄(底, '修') if x['號'] == 動們[0]['號']}) != '交出'):
        return ([], '')
    那 = _受段(句, 底, 動們[0]['號'])
    if any((d['哪種'] == '其餘' for d in 語.取欄(底, '用處'))):
        return ([], '')
    if not 那 or (那['幾成'] is None and 那['幾個'] is None) or 那['叫']:
        return ([], '')
    事們, _, 字 = 前面的事(行們)
    到手 = [e for e in 事們 if e.到 in 字 and 字[e.到][:1].isupper()]
    if not 到手 or 到手[-1] is not 事們[-1] or any((re.match(f'\\(量 \\S+ \\S+ {re.escape(到手[-1].到)} {re.escape(到手[-1].物)} \\d+\\)$', x) for x in 行們 if isinstance(x, str))):
        return ([], '')
    批 = 到手[-1]
    數 = 批.數 * 那['幾成'] if 那['幾成'] is not None else 那['幾個']
    主 = next((d for d in 語.取欄(底, '代') for r in 語.取欄(底, '角') if r['號'] == 動們[0]['號'] and r['角色'] == '主' and (r['誰'] == d['號'])), None)
    if 數.denominator != 1 or 數 > 批.數 or (那['幾成'] is None and (主 is None or 批.從 not in 字)):
        return ([], '')
    新 = f"{句[:那['起']]}{數} {(批.原字 if 批.原字.lower() not in _代 and 批.原字 else 字[批.物])}{句[那['迄']:]}"
    if 主:
        新 = f"{新[:int(主['位'])]}{字[批.到]}{新[int(主['位']) + len(主['原字']):]}"
    return ([新], f"剛拿到的那 {批.數} 個（{批.段}）的 {那['幾成'] or 數}")

def 補(句: str, 底: list, 行們: list) -> tuple:
    from 移轉字 import 字 as 表
    小 = re.findall('[a-z]+', 句.lower())
    動們 = 語.取欄(底, '動')
    其餘 = next((w for w in 小 if '其餘' in 字的用處(w)), '')
    一半 = 'half' in 小 and 'money' in 小 and ('back' in 小)
    還半 = not 一半 and 'half' in 小 and (not 其餘) and ([k for _, k in _種們(底)] == ['還'])
    if (誰拿了 := _大家拿了一些(句, 底, 行們)):
        return ([誰拿了], '每個人拿了幾個沒說')
    少 = next((d for d in 語.取欄(底, '字') if d['原字'].lower() in _說不準 - {'some', 'couple'} and d['位'] and (句[:int(d['位'])].lower().split()[-1:] not in (['as'], ['how'], ['so'], ['too'], ['the'], ['very'], ['not']))), None)
    if (加 := _加到那裡(句, 底, 行們)):
        return ([加], '加到前面數過那種東西的地方')
    if (動二 := 語.取欄(底, '動')) and len(動二) == 2 and (動二[0]['原形'] == 'owe') and 句[:int(動二[1]['位'])].rstrip().endswith(' and') and (主句 := next((d for 種 in ('詞', '代') for d in 語.取欄(底, 種) for r in 語.取欄(底, '角') if r['號'] == 動二[0]['號'] and r['角色'] == '主' and (r['誰'] == d['號'])), None)):
        return ([句[:int(動二[1]['位'])].rstrip()[:-4].rstrip(' ,') + '.', f"{句[int(主句['位']):int(主句['位']) + len(主句['原字'])]} {句[int(動二[1]['位']):]}"], '欠多少、付了多少，兩件事')
    if (還 := _還錢(句, 底, 行們)):
        return ([還], '還給借他錢的那個人')
    if (送 := _送到這裡(句, 底, 行們)):
        return ([送], '送到這裡來')
    if (個 := _每個退多少(句, 底, 行們)):
        return ([個], '剛退的那幾個，一個退這麼多')
    if (退 := _退了多少錢(句, 底)):
        return (退, '退貨，那是拿回來的錢')
    if (用 := _用在那一個(句, 底, 行們))[0]:
        return 用
    if (拆 := _後面沒有了(句, 底))[0]:
        return 拆
    if (完 := _全給掉(句, 底, 行們))[0]:
        return 完
    if (弄 := _其餘是他弄來的(句, 底, 行們)):
        return ([弄], '其餘的是他弄來的，幾個要看總數')
    if (無 := _一個也沒有(句, 底, 行們)):
        return ([無], '說的是前面那種東西，0 個')
    if (分 := __import__('概念.合起來平分', fromlist=['補']).補(句, 底, 行們))[0]:
        return 分
    if (放 := _放進去(句, 底, 行們))[0]:
        return 放
    if (拿 := _那一批的幾成(句, 底, 行們))[0]:
        return 拿
    if 少 and (not 句.endswith('?')) and any((k for _, k in _種們(底)[:1])):
        起 = int(少['位'])
        return ([句[:起 - 2 * (句[max(起 - 2, 0):起] == 'a ')] + 'some' + 句[起 + len(少['原字']):]], '還了（找到）幾個沒說')
    if 動們 and 動們[0]['情形'] == '發生' and _寫了幾個(底) and (動們[0]['原形'] in ('bring', 'take')) and any((d['修'].lower() == 'back' and d['號'] == 動們[0]['號'] for d in 語.取欄(底, '修'))):
        事們, _, _ = 前面的事(行們)
        回 = next((int(d['位']) for d in 語.取欄(底, '修') if d['修'].lower() == 'back' and d['號'] == 動們[0]['號'] and d['位']), -1)
        起, 迄 = (int(動們[0]['位']), int(動們[0]['位']) + len(動們[0]['原字']))
        if 回 > 0 and any((e.動.replace('·', ' ') in 表['借'] for e in 事們)):
            改 = f'{句[:起]}returned{句[迄:回].rstrip()}{句[回 + 4:]}'
            return ([改], '借來的帶回去：還了')
    if 句.endswith('?') or re.search('\\d', 句) or (not 動們) or (動們[0]['情形'] != '發生') or {'每一個', '比多少', '又一份'} & {u for w in 小 for u in 字的用處(w)} or {*_說不準, 'part', 'none', 'not', 'never', 'nothing', 'nobody', *(() if 一半 or 還半 else ('half',))} & {*小}:
        return ([], '')
    if any((n['原字'].lower() not in ('a', 'an', 'the', 'all', *(('half',) if 一半 or 還半 else ()), 其餘) for n in 語.取欄(底, '數'))):
        return ([], '')
    詞 = {d['號']: d for 種 in ('詞', '代') for d in 語.取欄(底, 種)}
    動 = 動們[0]
    角 = {}
    for r in 語.取欄(底, '角'):
        if r['號'] == 動['號'] and r['誰'] in 詞:
            角.setdefault(r['角色'], 詞[r['誰']])
    修 = {d['修'].lower() for d in 語.取欄(底, '修') if d['號'] == 動['號']}
    退 = next((w for w in 小 if w in 表['退錢']), '') or ('money back' if 'back' in 小 and 'money' in 小 else '')
    種 = _哪一種(動, 修)
    if 其餘 and 種 == '交出' and (not _寫了幾個(底)) and (批 := _那一批(行們)) and (那 := _受段(句, 底, 動['號'])) and 那['餘']:
        return ([f"{句[:那['起']]}{批[0]} {批[1]}{句[那['迄']:]}"], 批[2])
    if 其餘 and 種 != '還':
        return ([], '')
    if '主' not in 角 or not (種 or 退):
        return ([], '')
    事們, 價, 字 = 前面的事(行們)
    主 = 角['主']['原字']
    是主 = lambda k: 主.lower() in _代 or 字.get(k, '').lower() == 主.lower()
    物 = 角.get('受')
    幹 = lambda w: 詞形.幹(w.lower().split()[-1])
    同物 = lambda k: 其餘 and (not k.startswith('錢')) or (k.startswith('錢') if not 物 or 物.get('型別') == '錢' else 物['原字'].lower() in _代 or (k in 字 and 幹(字[k]) == 幹(物['原形'])))
    出, 因, 這次 = ([], '', None)
    if 種 and (not (退 and 動['原形'] not in 表['還'])):
        候 = [e for e in reversed(事們) if 同物(e.物) and _還剩(事們, e) > 0 and (種 == '還' and e.到 != '外' and 是主(e.到) or (種 == '找到' and e.從 != '外' and 是主(e.從) and (e.動 in 表['弄丟'])) or (種 == '拿回來' and e.從 != '外' and 是主(e.從)))]
        if 種 == '找到' and (not 候) and 物 and (主.lower() not in _代) and (丟的 := next((e for e in reversed(事們) if e.從 != '外' and e.動 in 表['弄丟'] and 同物(e.物) and (_還剩(事們, e) > 0)), None)):
            頭 = 句[:int(動['位'])].strip()
            return ([f'{頭} gets {_還剩(事們, 丟的)} {(丟的.原字 if 丟的.原字.lower() not in _代 and 丟的.原字 else 字[丟的.物])}.'], f'撿到的是前面丟的那 {丟的.數} 個（{丟的.段}）')
        if 種 == '還' and any((e.動 in 表['借'] for e in 候)):
            候 = [e for e in 候 if e.動 in 表['借']]
        if 種 == '還':
            收方 = 角['到']['原字'].lower() if '到' in 角 and 角['到']['原字'].lower() not in _代 else ''
            收方 = 收方 or next((詞[r['誰']]['原字'].lower() for r in 語.取欄(底, '角') if r['角色'] == '屬' and 物 and (r['號'] == 物['號']) and (r['誰'] in 詞) and any((字.get(e.從, '').lower() == 詞[r['誰']]['原字'].lower() for e in 候))), '')
            有名 = [e for e in 候 if 字.get(e.從, '').lower() == 收方] if 收方 else []
            if 收方 and (not 有名) and (收方 not in _代) and (拿錯 := [e for e in 候 if e.從 != '外' and (not e.從.startswith('空'))]) and 角['到']['原字'][:1].isupper():
                那 = 拿錯[0]
                到 = next((k for k, w in 字.items() if w.lower() == 收方), '')
                return ([_說(那.到, 到, _還剩(事們, 那), 那, 字) if 到 else _說(那.到, '外', _還剩(事們, 那), 那, 字)[:-1].replace('gives away', 'gives') + f" to {角['到']['原字']}."], f'前面 {那.動} 的那 {_還剩(事們, 那)} 個（{那.段}），還到別人那裡去了')
            候 = 有名 or [e for e in 候 if e.從 == '外' or e.從.startswith('空')] if 收方 else 候 if len({e.從 for e in 候}) <= 1 or 'all' in 小 else []
        if 種 == '交出':
            收 = 角.get('到')
            到 = next((k for k, w in 字.items() if 收 and w.lower() == 收['原字'].lower()), '')
            候 = [e for e in reversed(事們) if e.從 != '外' and e.到 != '外' and 同物(e.物) and 是主(e.到) and (_還剩(事們, e) > 0)] if 物 and (not 物['原字'].lower() == 'it') else []
            if not 候 or (收 and (not 到) and (收['原字'].lower() in _代)):
                return ([], '')
            那, 數 = (候[0], _還剩(事們, 候[0]) if 物.get('單複') != '單' else Fraction(1))
            給 = _說(那.到, 到, 數, 那, 字) if 到 else _說(那.到, '外', 數, 那, 字) if not 收 else _說(那.到, '外', 數, 那, 字)[:-1].replace('gives away', 'gives') + f" to {收['原字']}."
            return ([給], f'前面 {那.動} 來的那 {數} 個（{那.段}）')
        if 候:
            if 種 == '還' and (not 還半) and (len(候) > 1) and (其餘 or not 物 or 物.get('單複') != '單') and (not 退) and ('all' in 小 or all((e.從 not in ('外',) and (not e.從.startswith('空')) for e in 候))):
                return ([_說(e.到, e.從, _還剩(事們, e), e, 字) for e in 候[::-1]], '前面借的每一筆：' + '、'.join((e.段 for e in 候[::-1])))
            那 = 候[0]
            數 = _一共還剩(事們, 那) if 還半 and 那.從 != '外' else _還剩(事們, 那) if 其餘 or not 物 or 物.get('單複') != '單' or 那.物.startswith('錢') else Fraction(1)
            if 種 == '還' and 那.從 == '外' and (丟的 := next((e for e in reversed(事們) if e.從 not in ('外', 那.到) and e.動 in 表['弄丟'] and (e.物 == 那.物) and (e.數 == 那.數)), None)):
                那 = 那._replace(從=丟的.從)
            上筆 = next((x for x in reversed(行們) if isinstance(x, str) and x.startswith('(') and (not x.startswith('(源 '))), '')
            if 種 == '還' and 物 and (物['原字'].lower() == 'them') and (壞 := re.match('\\(份 \\S+ \\S+ \\S+ (\\S+) \\S+ (\\d+)\\)$', 上筆)) and (next((d['填了'] for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '填') if d['代號'] == 壞[1]), 壞[1]) == 那.物) and (int(壞[2]) <= 數):
                數 = Fraction(壞[2])
            if 還半:
                數 /= 2
                if 數.denominator != 1:
                    return ([], '')
            放回 = next((k for k, 東西 in _盒子有(行們) if 東西 == 那.物 and k in 字), '') if 那.從 == '外' and 動['原形'] == 'put' else ''
            出.append(_說(那.到, 那.從, 數, 那, 字) if not 放回 else f'{字[那.到]} puts {數} {那.原字 or 字[那.物]} in the {字[放回]}.')
            這次 = 數 if 種 == '還' else None
            因 = f'前面 {那.動} 了 {那.數} 個（{那.段}），這裡說的就是那一筆'
        elif 種 == '還' and 物 and (物.get('單複') == '單') and (物['原字'].lower() not in _代) and (主人 := _手上有(行們, 同物, 是主)):
            出.append(f"{字[主人]} gives away 1 {物['原形']}.")
            因 = 'the 一個東西，就是 1 個'
    if 退 and (not {'partial', 'part'} & {*小}):
        買 = [e for e in reversed(事們) if e.動 in 表['買'] and 是主(e.到) and (e.物 in 價 or e.物.startswith('錢'))]
        全退 = 物 and (物.get('原形') in ('item', 'thing', 'purchase') or 'both' in 小)
        if 物 and 物.get('型別') != '錢' and (物['原字'].lower() not in _代) and (not 全退):
            買 = [e for e in 買 if 幹(字.get(e.物, 'x')) == 幹(物['原形'])]
        elif (不全 := next((e.物 for e in reversed(事們) if e.到 == '外' and e.從 != '外' and 是主(e.從) and any((b.物 == e.物 for b in 買))), '')) and (not 全退):
            買 = [e for e in 買 if e.物 == 不全]
        if 全退 and len(買) > 1 and (not 一半):
            共 = sum((e.數 * 價[e.物] for e in 買 if e.物 in 價))
            return ([*出, f'{字[買[0].到]} gets {(共 if 共.denominator == 1 else round(float(共), 2))} dollars.'], '買的都退了')
        if not 買:
            return ([], '')
        還的 = [e.數 for e in 事們 if e.物 == 買[0].物 and (e.到 == '外' or e.到.startswith('空')) and 是主(e.從) and (e.動.replace('·', ' ') in 表['還'])]
        幾個 = min(還的[-1], 買[0].數) if 還的 else min(這次, 買[0].數) if 這次 and 買[0].物 == 那.物 else 買[0].數
        回 = 幾個 * 價[買[0].物] / (2 if 一半 else 1)
        出.append(f'{字[買[0].到]} gets {(回 if 回.denominator == 1 else round(float(回), 2))} dollars.')
        因 = '；'.join(filter(None, [因, f"退{('一半' if 一半 else '錢')}＝當初付的 {幾個 * 價[買[0].物]}（{買[0].段}）{('的一半' if 一半 else '')}"]))
    return (出, 因)

def _寫了幾個(底: list) -> bool:
    return any((d['值'][:1].isdigit() and d['原字'].lower() not in ('a', 'an') for d in 語.取欄(底, '數')))

def _種們(底: list) -> list:
    return [(d, _哪一種(d, {x['修'].lower() for x in 語.取欄(底, '修') if x['號'] == d['號']})) for d in 語.取欄(底, '動')]
_欠著呢 = '欠著，錢還沒有動'

def _欠著(句: str, 底: list) -> bool:
    動們 = 語.取欄(底, '動')
    if 句.endswith('?') or len(動們) != 1 or 動們[0]['原形'] != 'owe' or (動們[0]['情形'] != '發生'):
        return False
    錢 = {d['號'] for d in 語.取欄(底, '詞') if d['型別'] == '錢'}
    角 = {r['角色']: r['誰'] for r in 語.取欄(底, '角') if r['號'] == 動們[0]['號']}
    return 角.get('受') in 錢 and '主' in 角 and any((n['跟'] == 角['受'] and n['值'].isdigit() for n in 語.取欄(底, '數')))

def 沒成(句: str, 整句: str, 底: list) -> str:
    import 接基本行
    from 大類小類 import 是一種
    詞 = {d['號']: d for d in 語.取欄(底, '詞')}
    代 = {d['號'] for d in 語.取欄(底, '代')}
    if (合 := __import__('概念.合起來平分', fromlist=['沒動']).沒動(底)):
        return 合
    if (留 := _留在手上(底)) and any(((w0 := (詞形.動詞原形(w.strip(',.').lower()) or '')) in _收放 and w0 != 'keep' or (w0 and 動作類(w0) == '放') for w in 整句.split())):
        return f'{_留}{留}'
    if (留 := _其餘沒動(底)):
        return 留
    if _欠著(句, 底):
        return _欠著呢
    if 句.endswith('?') or _寫了幾個(底):
        return ''
    for r in 語.取欄(底, '角'):
        if r['角色'] == '內' and r['依據'] == 'of' and (r['誰'] in 代) and (r['號'] in 詞) and 是一種(詞[r['號']]['原形'], 'representation'):
            return f"{詞[r['號']]['原字']} 是照著做出來的，原來那些沒有動"
    種們 = _種們(底)
    字們 = {d['原字'].lower() for d in 語.取欄(底, '字')}
    if not any((k in ('還', '找到', '拿回來') for _, k in 種們)) or 字們 & {*_說不準, 'half', 'all', 'until', 'except'}:
        return ''
    if any((k in ('還', '找到', '拿回來') and d['情形'] in ('沒做', '不能', '還沒') for d, k in 種們)) or 'none' in 字們 | {d['原字'].lower() for d in 語.取欄(底, '數')}:
        return '沒做成，東西沒有換手'
    後 = 語.取欄(接基本行.基本行(整句.partition(' but ')[2]), '動') if ' but ' in 整句 and any((d['原形'] in ('try', 'want', 'attempt') for d, _ in 種們)) else []
    return '試了沒成，東西沒有換手' if any((d['情形'] in ('沒做', '不能') or d['原形'] in ('refuse', 'close', 'fail', 'decline') for d in 後)) else ''
_問 = (('還欠', re.compile('(?i)^how many (?P<物>[a-z ]+?) (?:does|do|did|will) (?P<誰>[A-Za-z ]+?) (?:still |now )?(?:owe|owes) (?P<主人>[A-Za-z ]+?)(?: now)?\\?$')), ('還欠', re.compile('(?i)^how many (?P<物>[a-z ]+?) (?:(?:does|do|did) (?P<誰>[A-Za-z ]+?) (?:still )?(?:have to|need to)|(?:must|should) (?P<誰二>[A-Za-z ]+?)(?: still)?) (?:give back|return|hand back|bring back)(?: to (?P<主人>[A-Za-z ]+?))?(?: now)?\\?$')), ('還欠', re.compile("(?i)^how many of (?P<主人>[A-Za-z]+)'s (?P<物>[a-z ]+?) (?:does|do|did) (?P<誰>[A-Za-z ]+?) (?:still )?have(?: left| now)?\\?$")), ('還欠', re.compile('(?i)^how many (?P<物>[a-z ]+?) (?:does|do|did) (?P<誰>[A-Za-z ]+?) (?:still )?have (?:out|checked out|on loan|borrowed)(?: now)?\\?$')), ('還了', re.compile('(?i)^how many (?P<物>[a-z ]+?) did (?P<誰>[A-Za-z ]+?) (?:return|give back)(?: to (?P<主人>[A-Za-z ]+?))?(?: in all| altogether| in total)?\\?$')), ('淨花', re.compile('(?i)^how (?:much(?: money)?|many dollars) did (?P<誰>[A-Za-z ]+?) (?:spend|pay)(?: on [a-z ]+?)? (?:in the end|after the refund|after all)\\?$')), ('淨花', re.compile('(?i)^how (?:much|many dollars) did the [a-z ]+? (?:end up costing|cost)(?: (?P<誰>him|her|them|[A-Z][a-z]+))? ?(?:in the end|after the refund)?\\?$')), ('淨花退', re.compile('(?i)^how (?:much(?: money)?|many dollars) did (?P<誰>[A-Za-z ]+?) (?:spend|pay)(?: in all| in total| altogether)?\\?$')), ('沒找到', re.compile('(?i)^how many (?P<物>[a-z ]+?) (?:are|were) (?:still )?(?:missing|lost)(?: now)?\\?$')))

def 答(描述: list, 問句: str, 行們: list, 回條們=()):
    if (欠的 := _答欠(描述, 問句)):
        return 欠的
    if not (中 := next(((種, m) for 種, 式 in _問 if (m := 式.match(問句))), None)) or 語.取欄(行們, '不懂'):
        return None
    import 接基本行
    from 事實種類 import 題目沒說
    from 移轉字 import 字 as 表
    種, m = 中
    不說 = lambda 因: {'判': '拒', '答': None, '因': 題目沒說(因), '說了算': 因, '題目沒說': True, '選': [], '表': '', '問行們': []}
    事們, 價, 字 = 前面的事(行們)
    幹 = lambda w: 詞形.幹(w.lower().split()[-1]) or w.lower().split()[-1]
    有誰 = {k: v for k in ('誰', '主人') if (v := (m.groupdict().get(k) or (k == '誰' and m.groupdict().get('誰二')) or '').lower().removeprefix('the ')) and v not in _代}
    if len(事們) != sum((x.startswith('(移轉 ') for x in 行們 if isinstance(x, str))):
        if 種 == '沒找到' and (not 事們) and (sum((x.startswith('(移轉 ') for x in 行們 if isinstance(x, str))) == 1):
            return None
        return 不說('有一次動了幾個，沒說') if 種 not in ('還了', '淨花退') else None
    是 = lambda 號, 格: 格 not in 有誰 or 字.get(號, '').lower() == 有誰[格]
    只看退錢, 種 = (種 == '淨花退', 種.removesuffix('退'))
    if 種 == '淨花':
        付 = [e.數 * 價[e.物] for e in 事們 if e.物 in 價 and e.到 != '外' and 是(e.到, '誰')] + [e.數 for e in 事們 if e.物.startswith('錢') and e.從 != '外' and (e.到 == '外') and 是(e.從, '誰') and 字.get(e.從, '')[:1].isupper()]
        退 = [e.數 for e in 事們 if e.物.startswith('錢') and (e.動.replace('·', ' ') in (*表['還'], *表['退錢']) or any((w in 表['退錢'] for w in re.findall('[a-z]+', ' '.join(描述).lower().replace('money back', 'refund')) if e.到 != '外' or e.從 not in ('外',)))) and (not (e.到 == '外' and 字.get(e.從, '')[:1].isupper()))]
        if not 退 and (not 只看退錢):
            買了 = {e.物 for e in 事們 if e.物 in 價 and e.到 != '外' and (e.動.replace('·', ' ') in 表['買'])}
            原句 = {d['號']: {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', d['原句'].lower())} for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '拆')}
            退 = [e.數 * 價[e.物] for e in 事們 if e.物 in 買了 and (e.到 == '外' or e.到.startswith('空')) and ({e.動.replace('·', ' ')} | 原句.get(e.段.split('.')[0][1:], set())) & {*表['還']}]
        if 付 and 退 and (len({e.到 for e in 事們 if e.物 in 價 and e.到 != '外' and (not e.到.startswith('空'))}) > 1):
            return 不說('好幾個人都買了，退的是誰的，還分不出來')
        if not 付 or not 退 or sum(退) > sum(付):
            return None
        return {'判': '答', '答': sum(付) - sum(退), '因': '', '選': [語.行('選', 種, ' '.join([f'＋{x}' for x in 付] + [f'－{x}' for x in 退]), '付的減掉退回來的', 名)], '表': f'淨花 ＝ {sum(付)} － {sum(退)}', '問行們': []}
    件 = [e for e in 事們 if e.物 in 字 and 幹(字[e.物]) == 幹(m['物'])]
    if 種 == '沒找到':
        起 = [e for e in 件 if e.動 in 表['弄丟'] and e.從 != '外']
        回 = [e for e in 件 if e.動 in 表['找到'] and 起 and (e.到 == 起[0].從)]
        if len({e.從 for e in 起}) != 1:
            return None
    else:
        起 = [e for e in 件 if e.動.replace('·', ' ') in 表['借'] and e.到 != '外' and 是(e.到, '誰') and 是(e.從, '主人')]
        if not 起 and (送 := [e for e in 件 if e.動 in ('give', 'gift', 'donate') and e.到 != '外' and 是(e.到, '誰')]) and (len(送) == len([e for e in 件 if e.到 == 送[0].到])):
            return 不說('那些是給的，沒說要還')
        if not 起 or len({e.到 for e in 起}) != 1 or ('主人' in 有誰 and any((e.從 == '外' for e in 起))):
            return None
        家 = {e.從 for e in 起}
        是還 = lambda e: e.動.replace('·', ' ') in 表['還'] or e.到 in 家
        回 = [e for e in 件 if e not in 起 and (e.從 == 起[0].到 or e.從.startswith('空')) and 是還(e) and (e.到 in 家 or e.到 == '外' or e.到.startswith('空'))]
        if 種 != '還了' and any((e for e in 件 if e not in 起 and e not in 回 and (起[0].到 in (e.從, e.到)) and (e.動 not in (*表['買'], *表['借'], *表['弄丟'], *表['找到'])))):
            return 不說('借來的又給了別人或跟別人換過，要還的是哪幾個沒說')
    回幾次 = 0
    for 句 in 描述:
        底 = 接基本行.基本行(句)
        做了 = any((k in (('找到',) if 種 == '沒找到' else ('還',)) for _, k in _種們(底)))
        回幾次 += 做了 and (not 沒成(句, 句, 底))
    分們 = [m[1] for x in 行們 if isinstance(x, str) and (m := re.match('\\(取分 \\S+ \\S+ \\S+ \\S+ \\S+ (\\d+/\\d+) \\S+\\)$', x))]
    if 種 == '還欠' and len(分們) == 1 and (not 回) and (回幾次 == 1):
        回 = [起[0]._replace(數=sum((e.數 for e in 起)) * Fraction(分們[0]))]
    if 種 != '還了' and 回幾次 > len(回):
        return 不說('找到的（還的）是哪幾個，沒說清楚')
    if 種 == '還了':
        總 = sum((e.數 for e in 回))
        if len(回) < 2:
            return None
        if 總 > sum((e.數 for e in 起)):
            return 不說('還的比記到的借還多，有一次借了幾個沒記到')
        return {'判': '答', '答': 總, '因': '', '選': [語.行('選', 種, ' '.join((f'＋{e.數}' for e in 回)), '每次還的加起來', 名)], '表': f'還了 ＝ {總}', '問行們': []}
    值 = sum((e.數 for e in 起)) - sum((e.數 for e in 回))
    if 值 < 0:
        return None
    式 = ' '.join([f'＋{e.數}' for e in 起] + [f'－{e.數}' for e in 回])
    return {'判': '答', '答': 值, '因': '', '選': [語.行('選', 種, 式, '借來（弄丟）的減掉還了（找到）的', 名)], '表': f'{種} ＝ {式}', '問行們': []}

def 換進(題: str, 行們: list) -> str:
    import 題文正規
    from . import 買單
    for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '選'):
        if d['代號'] == '成對的那一件' and (原 := d['根據'].split('：', 1)[-1]) in 題:
            if 語.取欄(買單.讀(原), '單退') and 語.取欄([x for 句 in 題文正規.切句(題) for x in 買單.讀(句)], '單價'):
                continue
            題 = 題.replace(原, d['選了'], 1)
    return 題
