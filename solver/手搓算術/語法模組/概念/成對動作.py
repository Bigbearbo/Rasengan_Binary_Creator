# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import namedtuple
from fractions import Fraction
import 螺旋語 as 語
import 詞形
from 基本.查 import 字的用處, 用處的字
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
    from 基本.查 import 動作類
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
    if (拆 := _後面沒有了(句, 底))[0]:
        return 拆
    if (完 := _全給掉(句, 底, 行們))[0]:
        return 完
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
    出, 因 = ([], '')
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
        回 = 買[0].數 * 價[買[0].物] / (2 if 一半 else 1)
        出.append(f'{字[買[0].到]} gets {(回 if 回.denominator == 1 else round(float(回), 2))} dollars.')
        因 = '；'.join(filter(None, [因, f"退{('一半' if 一半 else '錢')}＝當初付的 {買[0].數 * 價[買[0].物]}（{買[0].段}）{('的一半' if 一半 else '')}"]))
    return (出, 因)

def _寫了幾個(底: list) -> bool:
    return any((d['值'][:1].isdigit() and d['原字'].lower() not in ('a', 'an') for d in 語.取欄(底, '數')))

def _種們(底: list) -> list:
    return [(d, _哪一種(d, {x['修'].lower() for x in 語.取欄(底, '修') if x['號'] == d['號']})) for d in 語.取欄(底, '動')]

def 沒成(句: str, 整句: str, 底: list) -> str:
    import 接基本行
    from 大類小類 import 是一種
    詞 = {d['號']: d for d in 語.取欄(底, '詞')}
    代 = {d['號'] for d in 語.取欄(底, '代')}
    if (合 := __import__('概念.合起來平分', fromlist=['沒動']).沒動(底)):
        return 合
    if (留 := _留在手上(底)):
        return f'{_留}{留}'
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
_問 = (('還欠', re.compile('(?i)^how many (?P<物>[a-z ]+?) (?:does|do|did|will) (?P<誰>[A-Za-z ]+?) (?:still |now )?(?:owe|owes) (?P<主人>[A-Za-z ]+?)(?: now)?\\?$')), ('還欠', re.compile('(?i)^how many (?P<物>[a-z ]+?) (?:(?:does|do|did) (?P<誰>[A-Za-z ]+?) (?:still )?(?:have to|need to)|(?:must|should) (?P<誰二>[A-Za-z ]+?)(?: still)?) (?:give back|return|hand back|bring back)(?: to (?P<主人>[A-Za-z ]+?))?(?: now)?\\?$')), ('還欠', re.compile("(?i)^how many of (?P<主人>[A-Za-z]+)'s (?P<物>[a-z ]+?) (?:does|do|did) (?P<誰>[A-Za-z ]+?) (?:still )?have(?: left| now)?\\?$")), ('還欠', re.compile('(?i)^how many (?P<物>[a-z ]+?) (?:does|do|did) (?P<誰>[A-Za-z ]+?) (?:still )?have (?:out|checked out|on loan|borrowed)(?: now)?\\?$')), ('還了', re.compile('(?i)^how many (?P<物>[a-z ]+?) did (?P<誰>[A-Za-z ]+?) (?:return|give back)(?: to (?P<主人>[A-Za-z ]+?))?(?: in all| altogether| in total)?\\?$')), ('淨花', re.compile('(?i)^how (?:much(?: money)?|many dollars) did (?P<誰>[A-Za-z ]+?) (?:spend|pay)(?: on [a-z ]+?)? (?:in the end|after the refund|after all)\\?$')), ('淨花', re.compile('(?i)^how (?:much|many dollars) did the [a-z ]+? (?:end up costing|cost)(?: (?P<誰>him|her|them|[A-Z][a-z]+))? ?(?:in the end|after the refund)?\\?$')), ('沒找到', re.compile('(?i)^how many (?P<物>[a-z ]+?) (?:are|were) (?:still )?(?:missing|lost)(?: now)?\\?$')))

def 答(描述: list, 問句: str, 行們: list, 回條們=()):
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
        return 不說('有一次動了幾個，沒說') if 種 != '還了' else None
    是 = lambda 號, 格: 格 not in 有誰 or 字.get(號, '').lower() == 有誰[格]
    if 種 == '淨花':
        付 = [e.數 * 價[e.物] for e in 事們 if e.物 in 價 and e.到 != '外' and 是(e.到, '誰')] + [e.數 for e in 事們 if e.物.startswith('錢') and e.從 != '外' and (e.到 == '外') and 是(e.從, '誰') and 字.get(e.從, '')[:1].isupper()]
        退 = [e.數 for e in 事們 if e.物.startswith('錢') and (e.動.replace('·', ' ') in (*表['還'], *表['退錢']) or any((w in 表['退錢'] for w in re.findall('[a-z]+', ' '.join(描述).lower()) if e.到 != '外' or e.從 not in ('外',)))) and (not (e.到 == '外' and 字.get(e.從, '')[:1].isupper()))]
        if 付 and 退 and (len({e.到 for e in 事們 if e.物 in 價}) > 1):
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
    for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '選'):
        if d['代號'] == '成對的那一件' and (原 := d['根據'].split('：', 1)[-1]) in 題:
            題 = 題.replace(原, d['選了'], 1)
    return 題
