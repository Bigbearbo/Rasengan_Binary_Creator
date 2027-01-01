# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語

def _讀(句: str) -> dict:
    from 接基本行 import 基本行
    底 = list(基本行(句))
    return {k: [d for d in 語.取欄(底, k) if str(d.get('位', '')).isdigit()] if k != '角' else 語.取欄(底, k) for k in ('詞', '數', '角', '代', '用處', '字', '動', '修')}

def _說過幾個(料: dict, 物: str, 避開: tuple) -> list:
    from 基本.查 import 用處的字
    出, 用過 = ([], set())
    詞 = {d['號']: d for d in 料['詞']}
    代 = {d['號'] for d in 料['代']}
    for n in 料['數']:
        位 = int(n['位'])
        是它 = n['跟'] in 詞 and 詞[n['跟']]['原形'] == 物 or n['跟'] in 代 or ((not n['跟'] or n['怎麼跟'] == '省略') and 位 == 0)
        if 避開[0] <= 位 < 避開[1] or not 是它 or any((r['角色'] == '每' and r['號'] == n['跟'] for r in 料['角'])):
            continue
        if n['原字'].lower() in 用處的字('沒說幾個'):
            return [None]
        if n['值'].isdigit() and (not _一個裡的(料, n)):
            出.append((int(n['值']), 位))
            用過.add(n['跟'])
    每 = {int(u['位']) for u in 料['用處'] if u['哪種'] == '每一個'}
    for d in 料['詞']:
        位 = int(d['位'])
        if d['原形'] == 物 and d['單複'] == '單' and (d['號'] not in 用過) and (not 避開[0] <= 位 < 避開[1]) and (not any((0 < 位 - m < 12 for m in 每))):
            出.append((1, 位))
    return 出

def _一個裡的(料: dict, 數: dict) -> bool:
    動 = [int(d['位']) for d in 料['動']]
    return any((u['哪種'] == '每一個' and (int(u['位']) < (位 := int(數['位'])) and any((int(u['位']) < v < 位 for v in 動)) or (0 < int(u['位']) - 位 - len(數['原字']) < 24 and (not any((位 < v < int(u['位']) for v in 動))))) for u in 料['用處']))

def _哪一段(句: str, 料: dict) -> tuple:
    其餘 = [u for u in 料['用處'] if u['哪種'] == '其餘']
    if not 其餘 and (m := re.search('(?i)\\beach other (?=([a-z]+)\\b)', 句)):
        後 = next((d for d in 料['詞'] if int(d['位']) == m.end() and d['單複'] == '單'), None)
        return (m.start(), m.end() + len(後['原字']), 後['原形'], 'each ') if 後 else ()
    if len(其餘) != 1:
        return ()
    起, 迄 = (int(其餘[0]['位']), int(其餘[0]['位']) + len(其餘[0]['原字']))
    後 = next((d for d in 料['詞'] if int(d['位']) == 迄 + 1 and d['型別'] != '時間'), None)
    if 句[迄:].lower().startswith(' of the '):
        後 = next((d for d in 料['詞'] if int(d['位']) == 迄 + 8), None)
    if 後:
        迄 = int(後['位']) + len(後['原字'])
    if 句[:起].lower().endswith('the '):
        起 -= 4
    if (m := re.search('(?i)\\bevery one of $', 句[:起])):
        return (m.start(), 迄, 後['原形'] if 後 else '', 'each ')
    前字 = (句[:起].split() or [''])[-1].lower()
    return (起, 迄, 後['原形'] if 後 else '', any((u['哪種'] == '每一個' and u['原字'].lower() == 前字 for u in 料['用處'])))

def _誰的(料們: list, i: int, 群們: list, 說快慢: bool=False) -> set:
    主人 = {}
    for k, x in enumerate(料們):
        誰 = {d['原字'] for r in x['角'] if r['角色'] == '主' for d in x['詞'] if d['號'] == r['誰'] and d['型別'] == '人' and d['原字'][:1].isupper()}
        主人[k] = next(iter(誰)) if len(誰) == 1 else 主人.get(k - 1, '')
    if len({主人[g[1]] for g in 群們} - ({''} if 說快慢 else set())) < 2:
        return set()
    return {k for k in 主人 if 主人[k] != 主人[i] and (not (說快慢 and (not 主人[k])))}

def _花幾天(句: str) -> bool:
    from 接基本行 import 基本行
    from 概念.每次一樣多 import 花多久
    return bool(花多久(句, list(基本行(句))))

def _每在這小句(句: str, 料: dict, 段: tuple) -> bool:
    起, 迄 = (段[0], 段[1])
    尾 = re.split('[;.]|, and\\b', 句[迄:])[0]
    return bool(段[3]) or any((u['哪種'] == '每一個' and 起 - 14 <= int(u['位']) < 迄 + len(尾) for u in 料['用處']))

def _說了多快(句: str, 料: dict, 段: tuple) -> bool:
    詞 = {d['號']: d for d in 料['詞']}
    做 = {r['號'] for r in 料['角'] if r['角色'] == '受' and (r['誰'] in 詞 and 段[0] <= int(詞[r['誰']]['位']) < 段[1])}
    有數 = {n['跟'] for n in 料['數'] if n['值'].isdigit()}
    return any((r['號'] in 做 and r['誰'] in 有數 and (r['誰'] in 詞) and (r['角色'] in ('久', '時') and 詞[r['誰']]['型別'] == '時間' or (r['角色'] == '量' and any((x['號'] == r['誰'] and x['角色'] == '每' for x in 料['角'])))) for r in 料['角']))

def _就是要做(句: str, 料: dict) -> str:
    import 文法還原
    if len(料['動']) < 1 or not (段 := _哪一段(句, 料)) or (not _說了多快(句, 料, 段)):
        return 句
    問 = 'How many must he do?'
    return 文法還原.都還沒做(f'{句} {問}').removesuffix(問).strip()

def _做的是哪件(新句: str, 料: dict, 前料: dict, 起: int) -> str:
    from . import 分到兩處, 走一段
    from 基本.查 import 字的用處
    做 = max((d for d in 料['動'] if any((r['號'] == d['號'] and r['角色'] == '受' for r in 料['角'])) and int(d['位']) < 起), key=lambda d: int(d['位']), default=None)
    前 = next((d for d in 前料['動'] if any((r['號'] == d['號'] and r['角色'] == '受' for r in 前料['角']))), None)
    if not 做 or not 前 or (not {'做完', '大家分'} & 字的用處(做['原形'])) or ('大家分' in 字的用處(做['原形']) and 分到兩處.幾處(新句, 只看日子=True) < 2) or ('做完' in 字的用處(前['原形'])) or (not 新句[int(做['位']):].startswith(做['原字'])):
        return 新句
    位 = int(做['位'])
    return 新句[:位] + 走一段.換動詞(做['原字'], 做['原形'], 前['原形']) + 新句[位 + len(做['原字']):]

def _接上名字(料們: list) -> list:
    import 單位換算
    叫 = lambda 字: u.english[0] if (u := 單位換算.單位(字)) and u.english else 字.lower()
    出 = []
    for x in 料們:
        修 = {int(m['位']): 叫(m['修']) for m in x['修']}
        詞, 數 = (list(x['詞']), [])
        for n in x['數']:
            if n['怎麼跟'] == '修' and (名 := 修.get(int(n['位']) + len(n['原字']) + 1)):
                n = {**n, '跟': f"接{n['位']}", '怎麼跟': '緊接'}
                詞.append({'號': n['跟'], '原形': 名, '原字': 名, '型別': '東西', '單複': '單', '位': str(int(n['位']) + len(n['原字']) + 1)})
            數.append(n)
        出.append({**x, '詞': 詞, '數': 數})
    種 = {d['原形'] for x in 出 for d in x['詞'] for n in x['數'] if n['跟'] == d['號'] and d['型別'] != '時間' and n['值'].isdigit() and (int(n['值']) > 1)}
    for x in 出 if len(種) == 1 else ():
        for n in x['數']:
            if n['怎麼跟'] == '省略' and n['值'].isdigit() and any((r['角色'] == '受' and r['誰'] == n['跟'] for r in x['角'])):
                n['怎麼跟'] = '緊接'
                x['詞'].append({'號': n['跟'], '原形': min(種), '原字': min(種), '型別': '東西', '單複': '單', '位': n['位']})
    return 出

def _有數不知道是誰的(句: str, 料: dict, 避開: tuple, 物: str) -> bool:
    詞 = {d['號']: d['原形'] for d in 料['詞']}
    for n in 料['數']:
        位 = int(n['位'])
        if 避開[0] <= 位 < 避開[1] or not n['值'][:1].isdigit():
            continue
        if not n['值'].rstrip('*').isdigit() and 詞.get(n['跟'], 物) == 物 or (n['怎麼跟'] == '省略' and 位 > 0):
            return True
    return any((u['哪種'] == '每一個' and (句[:int(u['位'])].split() or [''])[-1].lower() in ('in', 'of', 'for') and (句[int(u['位']):避開[0]].lower() != f"{u['原字'].lower()} of ") for u in 料['用處']))

def 換(描述們: list) -> tuple:
    return 換含來源(描述們)[:2]

def 換含來源(描述們: list) -> tuple:
    來源 = []
    from 基本.查 import 用處的字
    from . import 分到兩處
    if not any((' each other ' in f' {s.lower()} ' or {*s.lower().replace('.', ' ').replace(',', ' ').split()} & {*用處的字('其餘')} for s in 描述們)):
        return (描述們, [], [])
    料們 = [_讀(s) for s in 描述們]
    描述們 = [_就是要做(s, x) for s, x in zip(描述們, 料們)]
    料們 = [_讀(s) for s in 描述們]
    出, 帳 = (list(描述們), [])
    for i, (句, 料) in enumerate(zip(描述們, 料們)):
        if not (段 := _哪一段(句, 料)):
            continue
        起, 迄, 物, 每 = 段
        說快慢 = not 段[3] and (_說了多快(句, 料, 段) or _花幾天(句) or 分到兩處.幾處(句, 人也算=True) > 1)
        if not 說快慢 and (not _每在這小句(句, 料, 段)):
            continue
        if any((r['角色'] == '每' and d['號'] == r['號'] and (d['型別'] == '度量') and (d['原形'] == 物 or (說快慢 and any((__import__('單位換算').倍(d['原形'], u) for u in ('meter', 'inch'))))) for r in 料['角'] for d in 料['詞'])):
            continue
        if any(((n['值'].isdigit() or (n['值'].lower() in __import__('數詞').整數詞() and n['值'].lower() not in ('a', 'an'))) and 起 - 4 <= int(n['位']) < 迄 + 2 for n in 料['數'])):
            continue
        這們 = _接上名字([{**x, '數': [dict(n) for n in x['數']]} for x in 料們]) if 說快慢 else 料們
        料 = 這們[i]
        群們 = [(int(n['值']), k, d['原形'], d['原字']) for k, x in enumerate(這們) for n in x['數'] if n['值'].isdigit() and (not _一個裡的(x, n)) and (int(n['值']) > 2) for d in x['詞'] if d['號'] == n['跟'] and (d['單複'] == '多' or 說快慢) and (d['原形'] == 物 if 物 else d['型別'] not in (('時間',) if 說快慢 else ('度量', '時間')))]
        if not 物:
            前主 = [d['原形'] for x in (料, *這們[:i][::-1]) for r in x['角'] if r['角色'] == '主' for d in x['詞'] if d['號'] == r['誰']]
            群們 = [g for g in 群們 if g[2] in 前主[:2] or len({g[2] for g in 群們}) == 1]
        不算 = _誰的(這們, i, 群們, 說快慢)
        群們 = [g for g in 群們 if g[1] not in 不算]
        if not 群們:
            continue
        if 說快慢 and len({g[2] for g in 群們}) > 1:
            continue
        全, 哪句, 名, 寫的 = max(群們)
        候選 = [(k, y) for k, x in enumerate(這們) if k != 哪句 and k not in 不算 for y in _說過幾個(x, 名, (起, 迄) if k == i else (-1, -1))]
        過 = [y for _, y in 候選]
        if None in 過 or not 過 or any((_有數不知道是誰的(描述們[k], x, (起, 迄) if k == i else (-1, -1), 名) for k, x in enumerate(這們) if k not in 不算)):
            continue
        剩 = 全 - sum((n for n, _ in 過))
        if 剩 <= 0:
            continue
        if 說快慢 and 剩 > 1 and (寫的 == 名):
            寫的 = next((d['原字'] for x in 這們 for d in x['詞'] if d['原形'] == 名 and d['單複'] == '多'), f'{名}s')
        塊 = f"{(每 if isinstance(每, str) else '')}{('of ' if 每 else '')}{剩} {(寫的 if 剩 > 1 else 名)}"
        出[i] = 句[:起] + (塊 if 起 else 塊[0].upper() + 塊[1:]) + 句[迄:]
        if 說快慢:
            出[i] = _做的是哪件(出[i], 料, 這們[候選[-1][0]], 起)
        帳.append((句, f"{剩}＝{全}－{'－'.join((str(n) for n, _ in 過))}"))
        來源.append((哪句, 名, 全, 剩, 候選, 料們))
    return (出, 帳, 來源)

def 問其餘(問: str, 描述們: list, 帳: list) -> str:
    from . import 走一段
    from 基本.查 import 字式
    if not 帳 or (新 := 走一段.問(問, 描述們)) != 問:
        return 新 if 帳 else 問
    return re.sub(f"(?i),? (?:for|on|during) the {字式('其餘')}(?: of (?:the|his|her|its) [a-z]+)?(?=[ ?])", '', 問)

def 空的不用講(描述們: list, 帳: list, 問: str, 來源=(), 原句們=()) -> tuple:
    from 基本.查 import 字式
    空 = 字式('裡面沒東西', '沒在用')
    if not 帳 or re.search(f'(?i)\\b{空}\\b|\\bnot (?:being )?(?:used|filled)\\b', 問):
        return (描述們, [])
    if len(帳) != 1 or len(來源) != 1:
        return (描述們, [])
    哪句, 名, 全, 剩, 候選, 料們 = 來源[0]
    if len(候選) != 1 or len(描述們) != len(料們) or len(原句們) != len(描述們):
        return (描述們, [])
    哪, (扣, 位) = 候選[0]
    if 位 != 0 or 描述們[哪句] != 原句們[哪句]:
        return (描述們, [])
    if re.search(f'(?i)\\b{re.escape(名)}s?\\b', 問):
        return (描述們, [])
    句 = 描述們[哪]
    m = re.match(f'(?i)^(?:\\d+|[a-z]+)(?: of (?:the |them)?)? ?(?:[a-z]+ )?(?:is|are|was|were|stays?|stayed|remains?|remained) (?:left |kept |still |completely )*(?:{空}|not (?:being )?(?:used|filled))(?P<後>\\.$|(?:,|;)? (?:and|but|while) |; )', 句)
    if not m or not 原句們[哪].startswith(句[:m.end()]):
        return (描述們, [])
    料 = 料們[哪句]
    n = next((x for x in 料['數'] if x['值'] == str(全) and any((d['號'] == x['跟'] and d['原形'] == 名 for d in 料['詞']))), None)
    if not n:
        return (描述們, [])
    改 = list(描述們)
    起 = int(n['位'])
    改[哪句] = 改[哪句][:起] + str(剩) + 改[哪句][起 + len(n['原字']):]
    後 = 句[m.end():]
    改[哪:哪 + 1] = [後[0].upper() + 後[1:]] if 後 else []
    return (改, [句[:m.start('後')]])

def 沒說那幾個有幾個(描述們: list, 帳: list, 問: str, 來源=(), 原句們=()) -> str:
    if len(帳) != 1 or len(來源) != 1:
        return ''
    哪句, 名, 全, 剩, 候選, 料們 = 來源[0]
    if len(候選) != 1 or len(描述們) != len(料們) or len(原句們) != len(描述們):
        return ''
    哪, (扣, 位) = 候選[0]
    if 位 != 0 or 描述們[哪句] != 原句們[哪句]:
        return ''
    if re.search(f'(?i)\\b{re.escape(名)}s?\\b', 問):
        return ''
    m = re.match('(?i)^How many ([a-z]+)', 問)
    if not m:
        return ''
    句 = 描述們[哪]
    料 = _讀(句)
    物們 = {d['原形'] for d in _讀(問)['詞'] if d['原字'].lower() == m[1].lower()}
    if 物們 & {d['原形'] for d in 料['詞']} or len(料['數']) != 1 or (not 料['角']) or any((r['寫的'] not in ('是什麼樣', '那裡有') for r in 料['角'])):
        return ''
    return f'只說了另外 {扣} 個 {名} 的狀態（{句}），沒說那 {扣} 個裡面有幾個 {m[1]}'

def 問那一群(描述們: list, 帳: list, 問: str) -> tuple:
    描述, 新問, _ = 問那一群含依據(描述們, 帳, 問)
    return (描述, 新問)

def _誰對什麼(料: dict, 動: dict) -> tuple:
    名 = {x['號']: x['原形'] for x in 料['詞']}
    配 = {a['角色']: 名[a['誰']] for a in 料['角'] if a['號'] == 動['號'] and a['誰'] in 名}
    return (配.get('主'), 配.get('受'))

def _這群說的動作(段: str, 料: dict, 動: dict, 整料: dict) -> bool:
    主受 = _誰對什麼(料, 動)
    if not all(主受):
        return False
    行 = _讀(段)
    if len(行['動']) != 1:
        return False
    那動 = 行['動'][0]
    if _誰對什麼(行, 那動) != 主受:
        return False
    if 動['原形'] == 那動['原形']:
        return True
    from 基本.查 import 動作類, 動作是一種
    from 詞網帳 import wn
    if 動作類(那動['原形']) != '移動':
        return False
    共同 = [v for v in 整料['動'] if _誰對什麼(整料, v) == 主受 and 動作類(v['原形']) == '移動']
    if len(共同) != 1:
        return False

    def 首義含(字):
        return any((共同[0]['原形'] in s.lemma_names() for s in wn.synsets(字, 'v')[:1]))
    if not 首義含(那動['原形']):
        return False
    if 首義含(動['原形']):
        return True
    if not 動作是一種(動['原形'], {'move.v.02'}, 2):
        return False
    主們 = {a['誰'] for a in 整料['角'] if a['號'] == 共同[0]['號'] and a['角色'] == '主'}
    return any((v.name() == 動['原形'] for r in 整料['修'] if r['號'] in 主們 for s in wn.synsets(r['修'], 'n')[:1] for m in s.lemmas() for v in m.derivationally_related_forms()))

def _同一群的裝量(句: str, 從: int) -> str:
    from 基本.查 import 動作類
    料 = _讀(句)
    if len(料['動']) != 2:
        return 句
    首, 後 = 料['動']
    if not int(首['位']) < 從 < int(後['位']) or 首['原形'] != 後['原形'] or 動作類(首['原形']) != '移動':
        return 句
    兩邊 = _誰對什麼(料, 首)
    if not all(兩邊) or 兩邊 != _誰對什麼(料, 後):
        return 句
    if not any((v['值'] == '1' and int(v['位']) == 0 and (v['跟'] in {r['誰'] for r in 料['角'] if r['號'] == 首['號'] and r['角色'] == '主'}) for v in 料['數'])):
        return 句
    位 = int(首['位'])
    return 句[:位] + 'has' + 句[位 + len(首['原字']):]

def 問那一群含依據(描述們: list, 帳: list, 問: str, 原句們=None) -> tuple:
    if len(帳) != 1 or not (幾 := re.match('(\\d+)＝(\\d+)－', 帳[0][1])):
        return (描述們, 問, [])
    剩, 全 = 幾.groups()
    if 原句們 is not None and len(原句們) != len(描述們):
        return (描述們, 問, [])
    候選 = [(i, m) for i, s in enumerate(描述們) if 原句們 is None or (原句們[i] == 帳[0][0] and s != 原句們[i]) for m in re.finditer(f'(?P<段>\\b[Ee]ach of |\\b){剩} (?P<名>[a-z]+)\\b', s)]
    if len(候選) != 1:
        return (描述們, 問, [])
    哪, 群 = 候選[0]
    import 數詞
    全字 = next((w for w, x in 數詞.整數詞().items() if str(x) == 全), 全)
    整 = 群 and next((m for s in 描述們 if (m := re.search(f"^(?:(?:An?|The) (?P<主>[a-z]+(?: [a-z]+)*?) (?:has|had|contains|consists of|is made of) |There (?:are|were) )?(?:{全}|{全字}) (?:[a-z]+ )?{群['名']}\\b", s, re.I))), None)
    if not 整 or any((re.search('\\d', s) and 群['名'].rstrip('s') not in s for s in 描述們)):
        return (描述們, 問, [])
    原描述 = 描述們
    if 整['主'] and (not any((re.search('(?i)\\b(?:he|she|it|they)\\b', s) for s in (*描述們, 問)))) and (not re.search(f"\\b{整['主']}\\b", 問)) and re.fullmatch(f"(?:An?|The) {整['主']} (?:has|had) {全} {群['名']}\\.", 整.string, re.I):
        描述們 = [f"There are {全} {群['名']}." if s == 整.string else s for s in 描述們]
    讀法 = 問
    if ' by ' in 問 and 群['段'].strip():
        料 = _讀(問)
        整料 = _讀(整.string)
        動們 = {v['原形'] for v in 整料['動']}
        for 角 in 料['角']:
            if 角['角色'] != '主' or 角['寫的'] != '被動' or 角['依據'] != 'by':
                continue
            動 = next((v for v in 料['動'] if v['號'] == 角['號'] and (v['原形'] in 動們 or _這群說的動作(描述們[哪][群.start():], 料, v, 整料))), None)
            if 動:
                讀法 = 問.replace(f"{動['原字']} {角['依據']} ", 'in ', 1)
                break
    原段 = 描述們[哪]
    新段 = _同一群的裝量(原段, 群.start()) if 群['段'].strip() else 原段
    if 新段 != 原段 and 讀法 == 問:
        問料 = _讀(問)
        整群 = len(問料['動']) == 1 and any((x['原字'] == 群['名'] and x['單複'] == '多' and 問[:int(x['位'])].endswith(' the ') and (問[int(x['位']):] == f"{群['名']} {問料['動'][0]['原字']}?") for x in 問料['詞'])) and (not 問料['修']) and all((v['值'] == 'x' for v in 問料['數'])) and (len(問料['詞']) == 2)
        from 基本.查 import 字式
        其餘式, 每式 = (字式('其餘'), 字式('每一個'))
        if len(問料['動']) == 1 and len(問料['詞']) == 2 and (主動 := re.fullmatch(f"How many ([a-z]+) do (the {其餘式} {群['名']}) ([a-z]+)(?: ({每式}))?\\?", 問)):
            動作 = 問料['動'][0]
            if 動作['原字'] == 主動[3] and _這群說的動作(原段[群.start():], 問料, 動作, _讀(整.string)):
                if 主動[4]:
                    段 = 原段[群.start():]
                    單名 = _誰對什麼(問料, 動作)[0]
                    略去 = [句 if i != 哪 else 句[:群.start()].rstrip() for i, 句 in enumerate(原描述)]
                    return ([段[0].upper() + 段[1:]], f'How many {主動[1]} does {主動[4]} {單名} {主動[3]}?', [句 for 句 in 略去 if 句])
                讀法 = f'How many {主動[1]} are there in {主動[2]}?'
        if len(問料['動']) == 1 and (整群 or any((a['角色'] == '共' for a in 問料['角']))):
            段料 = _讀(原段)
            現, 本 = (問料['動'][0], 段料['動'][0])
            主受 = _誰對什麼(問料, 現)
            跟前面一樣 = 主受 == _誰對什麼(段料, 本) and 現['原形'] == 本['原形']
            if 主受[1] == _誰對什麼(段料, 本)[1] and (跟前面一樣 or (not 整群 and (not 主受[0]) and (len(問料['詞']) == 1))):
                描述們 = list(描述們)
                描述們[哪] = 新段
                物字 = next((x for x in 問料['詞'] if x['原形'] == 主受[1]), None)
                if 物字:
                    問頭 = 問[:int(物字['位']) + len(物字['原字'])]
                    return (描述們, f'{問頭} are there in all?', [])
    m = re.match('^How many (?P<物>[a-z]+(?: [a-z]+)?) (?:are|were) (?:there )?(?:in|on|inside|aboard) (?P<哪>.+?)(?: in all| in total| altogether| combined)?\\?$', 讀法)
    if not m:
        if 新段 != 原段 and 讀法 == 問 and (' by ' not in 問):
            描述們 = list(描述們)
            描述們[哪] = 新段
        return (描述們, 問, [])
    新問 = f"How many {m['物']} are there in all?"
    哪群 = m['哪']
    if 全字 != 全:
        哪群 = 哪群.replace(f" {全字} {群['名']}", f" {全} {群['名']}", 1)
    if re.fullmatch(f"all (?:of )?(?:the )?(?:{全} )?{群['名']}|the {全} {群['名']}" + (f"|the (?:entire |whole )?{整['主']}" if 整['主'] else ''), 哪群):
        描述們 = list(描述們)
        描述們[哪] = 新段
        return ([f"There are {全} {群['名']}." if s == 整.string else s for s in 描述們], 新問, [])
    if re.fullmatch(f"(?:all )?the (?:other|remaining|rest of the)(?: {剩})? {群['名']}", m['哪']) and 群['段'].strip():
        段 = 描述們[哪][群.start():]
        from 基本.查 import 用處的字
        if set(re.findall('[a-z]+', 段.lower())) & 用處的字('在跟別的比', '指前面那個'):
            return (描述們, 問, [])
        略去 = [句 if i != 哪 else 句[:群.start()].rstrip() for i, 句 in enumerate(原描述)]
        return ([段[0].upper() + 段[1:]], 新問, [句 for 句 in 略去 if 句])
    return (描述們, 問, [])
_別的 = re.compile('(?P<前>\\b(?:and |[a-z]+ ))(?P<片>(?:all )?(?:of )?(?:the |his |her |their )?(?:other|remaining) (?P<物>[a-z]+)|(?:all )?(?:of )?the others)(?= (?:into|onto|in|on|to|at|for|away|aside|out|off|inside|outside)\\b|[.,])')
_剩 = re.compile('(?:^|(?P<前>(?<! of) ))[Ww]hat(?:ever)? (?:(?:is|was) left(?: over)?|remain(?:s|ed)|(?:he|she|it|they|[A-Z][a-z]+) (?:has|had|have) left(?: over)?)(?! (?:of|in|on|from|after)\\b)(?=[ .,])')

def 就是其餘(題: str) -> str:
    import 題文正規
    import 詞形
    from 基本.查 import 字式
    if not 題.isascii() or not re.search('(?i)\\b(?:other|others|remaining|what|whatever)\\b', 題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    if (新 := [_剩.sub(lambda m: f"{m['前']}the rest" if m['前'] else 'The rest', s) for s in 身]) != 身:
        身, 題 = (新, ' '.join([*新, 問]))
    for i, 句 in enumerate(身):
        m = _別的.search(句)
        if not m or len(_別的.findall(句)) > 1 or re.search(f"\\b(?:{字式('每一個')})\\b", 句):
            continue
        物 = m['物'] or ''
        if 物 and (詞形.單(物) or 物) == 物 or (m['前'] != 'and ' and (not 詞形.查動詞(m['前'].strip()))):
            continue
        先拿 = [x for x in (句[:m.start('片')], 身[i - 1] if i else '') if re.search('\\b\\d+\\b', x)][:1]
        拿的 = [w for 片 in re.findall('\\b\\d+ ([a-z]+(?: [a-z]+)?)\\b', 先拿[0]) for w in 片.split() if (詞形.單(w) or w) != w] if 先拿 else []
        if not 先拿 or (物 and 拿的 and (物 not in 拿的)) or (not re.search(f"\\b\\d+ (?:[a-z]+ )?{物 or '[a-z]+'}\\b", ' '.join(身[:i]))):
            continue
        身[i] = f"{句[:m.start('片')]}the rest{句[m.end('片'):]}"
        return ' '.join([*身, 問])
    return 題
