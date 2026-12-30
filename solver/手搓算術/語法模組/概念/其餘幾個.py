# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語

def _讀(句: str) -> dict:
    from 接基本行 import 基本行
    底 = list(基本行(句))
    return {k: [d for d in 語.取欄(底, k) if str(d.get('位', '')).isdigit()] if k != '角' else 語.取欄(底, k) for k in ('詞', '數', '角', '代', '用處', '字')}

def _說過幾個(料: dict, 物: str, 避開: tuple, 只有它: bool=False) -> list:
    from 基本.查 import 用處的字
    出, 用過 = ([], set())
    詞 = {d['號']: d for d in 料['詞']}
    代 = {d['號'] for d in 料['代']}
    for n in 料['數']:
        位 = int(n['位'])
        是它 = n['跟'] in 詞 and 詞[n['跟']]['原形'] == 物 or n['跟'] in 代 or ((not n['跟'] or n['怎麼跟'] == '省略') and (位 == 0 or 只有它))
        if 避開[0] <= 位 < 避開[1] or not 是它 or any((r['角色'] == '每' and r['號'] == n['跟'] for r in 料['角'])):
            continue
        if n['原字'].lower() in 用處的字('沒說幾個'):
            return [None]
        if n['值'].isdigit():
            出.append((int(n['值']), 位))
            用過.add(n['跟'])
    每 = {int(u['位']) for u in 料['用處'] if u['哪種'] == '每一個'}
    for d in 料['詞']:
        位 = int(d['位'])
        if d['原形'] == 物 and d['單複'] == '單' and (d['號'] not in 用過) and (not 避開[0] <= 位 < 避開[1]) and (not any((0 < 位 - m < 12 for m in 每))):
            出.append((1, 位))
    return 出

def _哪一段(句: str, 料: dict) -> tuple:
    其餘 = [u for u in 料['用處'] if u['哪種'] == '其餘']
    if not 其餘 and (m := re.search('(?i)\\beach other (?=([a-z]+)\\b)', 句)):
        後 = next((d for d in 料['詞'] if int(d['位']) == m.end() and d['單複'] == '單'), None)
        return (m.start(), m.end() + len(後['原字']), 後['原形'], 'each ') if 後 else ()
    if len(其餘) != 1:
        return ()
    起, 迄 = (int(其餘[0]['位']), int(其餘[0]['位']) + len(其餘[0]['原字']))
    後 = next((d for d in 料['詞'] if int(d['位']) == 迄 + 1), None)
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

def _誰的(料們: list, i: int, 群們: list, 只有它: bool=False) -> set:
    主人 = {}
    for k, x in enumerate(料們):
        誰 = {d['原字'] for r in x['角'] if r['角色'] == '主' for d in x['詞'] if d['號'] == r['誰'] and d['型別'] == '人' and d['原字'][:1].isupper()}
        主人[k] = next(iter(誰)) if len(誰) == 1 else 主人.get(k - 1, '')
    if len({主人[g[1]] for g in 群們}) < 2:
        return set()
    return {k for k in 主人 if 主人[k] != 主人[i] and (not (只有它 and (not 主人[k])))}

def _花幾天(句: str) -> bool:
    from 接基本行 import 基本行
    from 概念.每次一樣多 import 花多久
    return bool(花多久(句, list(基本行(句))))

def _只講一種(料們: list) -> str:
    們 = {d['原形'] for x in 料們 for n in x['數'] if n['值'].isdigit() and int(n['值']) > 1 for d in x['詞'] if d['號'] == n['跟'] and d['型別'] != '時間'}
    return next(iter(們)) if len(們) == 1 else ''

def _每在這小句(句: str, 料: dict, 段: tuple) -> bool:
    起, 迄 = (段[0], 段[1])
    尾 = re.split('[;.]|, and\\b', 句[迄:])[0]
    if _花幾天(句):
        return True
    return bool(段[3]) or any((u['哪種'] == '每一個' and 起 - 14 <= int(u['位']) < 迄 + len(尾) for u in 料['用處']))

def _有數不知道是誰的(句: str, 料: dict, 避開: tuple, 物: str) -> bool:
    詞 = {d['號']: d['原形'] for d in 料['詞']}
    for n in 料['數']:
        位 = int(n['位'])
        if 避開[0] <= 位 < 避開[1] or not n['值'][:1].isdigit():
            continue
        if not n['值'].rstrip('*').isdigit() and 詞.get(n['跟'], 物) == 物 or (n['怎麼跟'] == '省略' and 位 > 0):
            return True
    return any((u['哪種'] == '每一個' and (句[:int(u['位'])].split() or [''])[-1].lower() in ('in', 'of', 'for') for u in 料['用處']))

def 換(描述們: list) -> tuple:
    return 換含來源(描述們)[:2]

def 換含來源(描述們: list) -> tuple:
    來源 = []
    from 基本.查 import 用處的字
    if not any((' each other ' in f' {s.lower()} ' or {*s.lower().replace('.', ' ').replace(',', ' ').split()} & {*用處的字('其餘')} for s in 描述們)):
        return (描述們, [], [])
    料們 = [_讀(s) for s in 描述們]
    出, 帳 = (list(描述們), [])
    for i, (句, 料) in enumerate(zip(描述們, 料們)):
        if not (段 := _哪一段(句, 料)):
            continue
        起, 迄, 物, 每 = 段
        if not _每在這小句(句, 料, 段):
            continue
        if any((r['角色'] == '每' and d['號'] == r['號'] and (d['型別'] == '度量') and (d['原形'] == 物) for r in 料['角'] for d in 料['詞'])):
            continue
        if any(((n['值'].isdigit() or (n['值'].lower() in __import__('數詞').整數詞() and n['值'].lower() not in ('a', 'an'))) and 起 - 4 <= int(n['位']) < 迄 + 2 for n in 料['數'])):
            continue
        群們 = [(int(n['值']), k, d['原形'], d['原字']) for k, x in enumerate(料們) for n in x['數'] if n['值'].isdigit() and int(n['值']) > 2 for d in x['詞'] if d['號'] == n['跟'] and d['單複'] == '多' and (d['原形'] == 物 if 物 else d['型別'] not in ('度量', '時間'))]
        只有它 = _花幾天(句) and _只講一種(料們)
        if 只有它:
            群們 = [g for g in 群們 if g[2] == 只有它 and g[1] < i]
        elif not 物:
            前主 = [d['原形'] for x in (料, *料們[:i][::-1]) for r in x['角'] if r['角色'] == '主' for d in x['詞'] if d['號'] == r['誰']]
            群們 = [g for g in 群們 if g[2] in 前主[:2] or len({g[2] for g in 群們}) == 1]
        不算 = _誰的(料們, i, 群們, bool(只有它))
        群們 = [g for g in 群們 if g[1] not in 不算]
        if not 群們:
            continue
        全, 哪句, 名, 寫的 = max(群們)
        候選 = [(k, y) for k, x in enumerate(料們) if k != 哪句 and k not in 不算 for y in _說過幾個(x, 名, (起, 迄) if k == i else (-1, -1), bool(只有它))]
        過 = [y for _, y in 候選]
        if None in 過 or not 過 or (not 只有它 and any((_有數不知道是誰的(描述們[k], x, (起, 迄) if k == i else (-1, -1), 名) for k, x in enumerate(料們) if k not in 不算))):
            continue
        剩 = 全 - sum((n for n, _ in 過))
        if 剩 <= 0:
            continue
        塊 = f"{(每 if isinstance(每, str) else '')}{('of ' if 每 else '')}{剩} {(寫的 if 剩 > 1 else 名)}"
        出[i] = 句[:起] + (塊 if 起 else 塊[0].upper() + 塊[1:]) + 句[迄:]
        帳.append((句, f"{剩}＝{全}－{'－'.join((str(n) for n, _ in 過))}"))
        來源.append((哪句, 名, 全, 剩, 候選, 料們))
    return (出, 帳, 來源)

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
    整 = 群 and next((m for s in 描述們 if (m := re.search(f"^(?:(?:An?|The) (?P<主>[a-z]+(?: [a-z]+)*?) (?:has|had|contains|consists of|is made of) |There (?:are|were) )?{全} {群['名']}\\b", s, re.I))), None)
    if not 整 or any((re.search('\\d', s) and 群['名'].rstrip('s') not in s for s in 描述們)):
        return (描述們, 問, [])
    原描述 = 描述們
    if 整['主'] and (not re.search(f"\\b{整['主']}\\b", 問)) and re.fullmatch(f"(?:An?|The) {整['主']} (?:has|had) {全} {群['名']}\\.", 整.string, re.I):
        描述們 = [f"There are {全} {群['名']}." if s == 整.string else s for s in 描述們]
    m = re.match('^How many (?P<物>[a-z]+(?: [a-z]+)?) (?:are|were) (?:there )?(?:in|on|inside|aboard) (?P<哪>.+?)(?: in all| in total| altogether| combined)?\\?$', 問)
    if not m:
        return (描述們, 問, [])
    新問 = f"How many {m['物']} are there in all?"
    if re.fullmatch(f"all (?:of )?(?:the )?(?:{全} )?{群['名']}|the {全} {群['名']}" + (f"|the (?:entire |whole )?{整['主']}" if 整['主'] else ''), m['哪']):
        return ([f"There are {全} {群['名']}." if s == 整.string else s for s in 描述們], 新問, [])
    if re.fullmatch(f"(?:all )?the (?:other|remaining|rest of the)(?: {剩})? {群['名']}", m['哪']) and 群['段'].strip():
        段 = 描述們[哪][群.start():]
        from 基本.查 import 用處的字
        if set(re.findall('[a-z]+', 段.lower())) & 用處的字('在跟別的比', '指前面那個'):
            return (描述們, 問, [])
        略去 = [句 if i != 哪 else 句[:群.start()].rstrip() for i, 句 in enumerate(原描述)]
        return ([段[0].upper() + 段[1:]], 新問, [句 for 句 in 略去 if 句])
    return (描述們, 問, [])
