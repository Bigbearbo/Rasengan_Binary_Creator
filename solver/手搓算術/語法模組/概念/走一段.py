# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語

def 是路(字: str) -> bool:
    from 事實_做量 import 是一趟
    from 基本.查 import 字的用處
    頭 = 字.lower().split()[-1] if 字 else ''
    return bool(頭) and ('一條路' in 字的用處(頭) or 是一趟(頭))

def _是長度(字: str) -> bool:
    import 單位換算
    return any((單位換算.倍(字, u) for u in ('meter', 'inch')))

def _其餘(字: str) -> bool:
    from 基本.查 import 字的用處
    return '其餘' in 字的用處(字.lower())

def 說剩下(行: list) -> bool:
    詞 = {d['號']: d['原形'] for d in 語.取欄(行, '詞')}
    修 = {m['號'] for m in 語.取欄(行, '修') if _其餘(m['修'])}
    return any((r['角色'] == '受' and (_其餘(詞.get(r['誰'], '')) or r['誰'] in 修) for r in 語.取欄(行, '角')))

def 換動詞(原字: str, 原形: str, 新: str) -> str:
    import 詞形
    形 = next((k for k, w in (詞形.動詞變化(原形) or {}).items() if w == 原字), '')
    return (詞形.動詞變化(新) or {}).get(形) or 新

def _路多長(句: str, 行: list, 詞: dict, 動: dict, 數: dict) -> list:
    from 拆兩句 import 寫
    角 = 語.取欄(行, '角')
    if len(動) != 1 or next(iter(動.values()))['原形'] != 'be':
        return []
    是 = next(iter(動.values()))
    主 = next((詞[r['誰']] for r in 角 if r['號'] == 是['號'] and r['角色'] == '主' and (r['誰'] in 詞)), None)
    長 = next((詞[r['誰']] for r in 角 if r['號'] == 是['號'] and r['角色'] in ('樣', '量') and (r['誰'] in 數) and (r['誰'] in 詞)), None)
    if not 主 or not 長 or (not 是路(主['原形'])) or (not _是長度(長['原形'])):
        return []
    主迄, 長迄 = (int(主['位']) + len(主['原字']), int(長['位']) + len(長['原字']))
    到哪 = [r for r in 角 if r['號'] == 主['號'] and r['角色'] in ('到', '從')]
    if 句[長迄:] not in ('.', ' long.') or (句[主迄:int(是['位'])].strip() and (not 到哪)) or (句[長迄:] == ' long.' and (not 到哪)):
        return []
    return 寫(句, [(0, 主迄), ' ', (int(是['位']), 長迄), ' long.'])

def _有幾哩要走(句: str, 行: list, 詞: dict, 動: dict, 受們: list, 數: dict) -> list:
    from 拆兩句 import 寫
    if len(動) != 2 or len(受們) != 2 or len({x for _, x in 受們}) != 1:
        return []
    有, 做 = sorted(動.values(), key=lambda d: int(d['位']))
    物 = 詞[受們[0][1]]
    迄 = int(物['位']) + len(物['原字'])
    if 有['原形'] != 'have' or 物['號'] not in 數 or (not _是長度(物['原形'])) or (句[迄:] != f" to {做['原字']}."):
        return []
    return 寫(句, [(0, int(有['位'])), f"must {做['原字']} ", (int(數[物['號']]['位']), 迄)])

def _剩下另說(句: str, 詞: dict, 動: dict, 受們: list) -> list:
    from 拆兩句 import 寫
    for v, d in 動.items():
        物們 = sorted((詞[x] for w, x in 受們 if w == v), key=lambda x: int(x['位']))
        縫 = 句.find(', then the ')
        if len(物們) == 2 and all((_是長度(x['原形']) for x in 物們)) and (int(物們[0]['位']) + len(物們[0]['原字']) == 縫) and (縫 < int(物們[1]['位'])) and (len(動) == 1):
            尾 = int(d['位']) + len(d['原字'])
            return 寫(句, [(0, 縫)], [(0, 尾), ' ', (縫 + len(', then '), len(句))])
    return []

def _後面省了動詞(句: str, 詞: dict, 動: dict, 受們: list) -> list:
    from 拆兩句 import 寫
    for v, x in 受們:
        d = 動[v]
        起 = int(詞[x]['位'])
        if _其餘(詞[x]['原形']) and any((w != v and e['位'] == d['位'] for w, e in 動.items())) and 句[:起].endswith(' and the ') and any((_是長度(詞[y]['原形']) for _, y in 受們 if y != x)):
            return 寫(句, [(0, 起 - len(' and the '))], [(0, int(d['位']) + len(d['原字'])), ' ', (起 - len('the '), len(句))])
    return []

def _走到底(行: list, 描述: list) -> bool:
    import 基本
    from 基本.查 import 字的用處
    if not any(('走完' in 字的用處(d['原形']) for d in 語.取欄(行, '動'))):
        return False
    們 = [基本.讀(s) for s in 描述]
    return any((說剩下(x) for x in 們)) and (not any((d['型別'] == '時間' for x in 們 if not 說剩下(x) for d in 語.取欄(x, '詞'))))

def _那之後(行: list, 詞: dict, 描述: list) -> bool:
    import 基本
    from 基本.查 import 字的用處
    後 = {詞[r['誰']]['原形'] for r in 語.取欄(行, '角') if r['角色'] == '時' and r['誰'] in 詞 and ('往後' in 字的用處(r['依據'].lower()))}
    提過 = False
    for s in 描述 if 後 else ():
        各 = 基本.讀(s)
        字 = {d['號']: d['原形'] for d in 語.取欄(各, '詞')}
        角 = 語.取欄(各, '角')
        if 提過 and 說剩下(各):
            return True
        提過 = 提過 or any((字.get(r['誰']) in 後 and (r['角色'] == '受' or (r['角色'] == '時' and '往前' in 字的用處(r['依據'].lower()))) for r in 角))
    return False

def _先走了(句: str, 行: list, 詞: dict, 動: dict, 受們: list, 數: dict) -> list:
    import 詞形
    from 拆兩句 import 寫
    from 基本.查 import 字的用處
    首 = 句.split(' ', 1)[0]
    if '往後' in 字的用處(首.lower()) and len(動) == 1 and (len(受們) == 1):
        做 = next(iter(動.values()))
        先 = next((詞[r['誰']] for r in 語.取欄(行, '角') if r['角色'] == '時' and r['誰'] in 數 and (r['誰'] in 詞)), None)
        主 = next((r['誰'] for r in 語.取欄(行, '角') if r['號'] == 做['號'] and r['角色'] == '主'), '')
        人 = 詞.get(主) or next((d for d in 語.取欄(行, '代') if d['號'] == 主), None)
        if 先 and 人 and _是長度(先['原形']) and _其餘(詞[受們[0][1]]['原形']) and 句[int(先['位']) + len(先['原字']):].startswith(', ') and (句[len(首) + 1:int(先['位'])].strip() == 數[先['號']]['原字']):
            起 = 句.index(', ') + 2
            return 寫(句, [(起, int(做['位']) + len(做['原字'])), ' ', (len(首) + 1, 起 - 2)], [(起, len(句))])
        return []
    if '往後' not in 字的用處(首.lower()) or len(動) != 2 or len(受們) != 2:
        return []
    前, 後 = sorted(動.values(), key=lambda d: int(d['位']))
    主 = next((r['誰'] for r in 語.取欄(行, '角') if r['號'] == 後['號'] and r['角色'] == '主'), '')
    走的 = next((詞[x] for v, x in 受們 if v == 前['號']), None)
    剩的 = next((詞[x] for v, x in 受們 if v == 後['號']), None)
    人 = 詞.get(主) or next((d for d in 語.取欄(行, '代') if d['號'] == 主), None)
    if not 前['原字'].endswith('ing') or not 走的 or 走的['號'] not in 數 or (not _是長度(走的['原形'])) or (not 剩的) or (not _其餘(剩的['原形'])) or (not 人) or (句[int(人['位']) - 2:int(人['位'])] != ', '):
        return []
    形 = next((k for k, w in (詞形.動詞變化(後['原形']) or {}).items() if w == 後['原字']), '')
    動字 = (詞形.動詞變化(前['原形']) or {}).get(形) or (前['原形'] if 形 in ('原', '') else '')
    起, 剩迄 = (int(人['位']), int(剩的['位']) + len(剩的['原字']))
    路 = next((詞[r['誰']] for r in 語.取欄(行, '角') if r['號'] == 剩的['號'] and r['角色'] == '內' and (r['誰'] in 詞)), None)
    尾 = int(路['位']) + len(路['原字']) if 路 and 是路(路['原形']) else 剩迄
    return 寫(句, [句[起].upper(), (起 + 1, 起 + len(人['原字'])), f' {動字} ', (int(數[走的['號']]['位']), int(走的['位']) + len(走的['原字'])), '.'], [句[起].upper(), (起 + 1, 剩迄), (尾, len(句))]) if 動字 else []

def 拆(句: str) -> list:
    import 基本
    from 拆兩句 import 寫
    if not 句.isascii() or not 句.endswith('.'):
        return []
    行 = 基本.讀(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    動 = {d['號']: d for d in 語.取欄(行, '動') if d['位']}
    類 = {d['號']: d['類'] for d in 語.取欄(行, '類')}
    受們 = [(r['號'], r['誰']) for r in 語.取欄(行, '角') if r['角色'] == '受' and r['號'] in 動 and (r['誰'] in 詞)]
    內 = {r['號']: r['誰'] for r in 語.取欄(行, '角') if r['角色'] == '內' and r['依據'] == 'of' and (r['誰'] in 詞)}
    數 = {n['跟']: n for n in 語.取欄(行, '數') if n['位'] and n['值'] != 'x' and (n['原字'].lower() not in ('a', 'an'))}
    迄 = lambda d: int(d['位']) + len(d['原字'])
    角 = 語.取欄(行, '角')
    if (換 := (_先走了(句, 行, 詞, 動, 受們, 數) or _路多長(句, 行, 詞, 動, 數) or _有幾哩要走(句, 行, 詞, 動, 受們, 數) or _剩下另說(句, 詞, 動, 受們) or _後面省了動詞(句, 詞, 動, 受們))):
        return 換
    for v, x in 受們:
        d = 動[v]
        if d['原形'] == 'do' and (_其餘(詞[x]['原形']) or any((m['號'] == x and _其餘(m['修']) for m in 語.取欄(行, '修')))) and any((r['號'] == v and r['角色'] == '量' and _是長度(詞.get(r['誰'], d)['原形']) for r in 角)):
            return 寫(句, [(0, int(d['位'])), 換動詞(d['原字'], 'do', 'go'), (int(d['位']) + len(d['原字']), len(句))])
    for v, x in 受們:
        d, 路 = (詞[x], 詞.get(內.get(x, '')))
        if 路 and _其餘(d['原形']) and 是路(路['原形']):
            return 寫(句, [(0, 迄(d)), (迄(路), len(句))])
        長 = 數.get(內.get(x, ''))
        if 路 and x in 數 and _是長度(d['原形']) and 長 and 是路(路['原形']) and (迄(長) < int(路['位'])) and _是長度((單 := 句[迄(長):int(路['位'])].strip(' -'))):
            return 寫(句, ['The ', (int(路['位']), 迄(路)), ' is ', (int(長['位']), 迄(長)), f' {單} long.'], [(0, 迄(d)), (迄(路), len(句))])
    哪段 = [(m, 數[m['號']]) for m in 語.取欄(行, '修') if m['位'] and m['號'] in 數 and (m['號'] in 詞) and (_其餘(m['修']) or m['修'] in ('first', 'next', 'last', 'final')) and _是長度(詞[m['號']]['原形']) and (int(m['位']) + len(m['修']) + 1 == int(數[m['號']]['位'])) and 數[m['號']]['值'].replace('.', '', 1).isdigit()]
    if 哪段 and '移動' in 類.values() and all((any((x == m['號'] for _, x in 受們)) or 句[:int(m['位'])].endswith(' and the ') for m, _ in 哪段)):
        塊, 到 = ([], 0)
        for m, n in sorted(哪段, key=lambda x: int(x[0]['位'])):
            起 = int(m['位'])
            塊.append((到, 起 - (4 if 句[:起].lower().endswith('the ') else 0)))
            到 = int(n['位'])
        return 寫(句, [*塊, (到, len(句))])
    return []

def 問(問句: str, 描述: list) -> str:
    import 基本
    from .多久到幾公升 import 每多久那種
    from 基本.查 import 字的用處
    if not 問句.isascii() or not 問句.endswith('?') or any((c.isdigit() for c in 問句)):
        return 問句
    行 = 基本.讀(問句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    那段 = [d for d in 詞.values() if _其餘(d['原形']) and '全部' not in 字的用處(d['原形'])] + [詞[m['號']] for m in 語.取欄(行, '修') if _其餘(m['修']) and m['號'] in 詞 and (是路(詞[m['號']]['原形']) or _是長度(詞[m['號']]['原形']) or '一段路' in 字的用處(詞[m['號']]['原形']))]
    幾 = [n for n in 語.取欄(行, '數') if n['值'] == 'x']
    if len(幾) != 1 or (not 那段 and (not _那之後(行, 詞, 描述)) and (not _走到底(行, 描述))):
        return 問句
    時 = {詞[n['跟']]['原形'] for n in 幾 if n['跟'] in 詞 and 詞[n['跟']]['型別'] == '時間'}
    if not 時 and 幾[0]['原字'] == 'How long':
        時 = {t for s in 描述 if any((_其餘(w.strip('.,')) for w in s.split())) for t in 每多久那種(s, _是長度)}
    return f'How many {時.pop()}s does the last part take?' if len(時) == 1 else 問句
