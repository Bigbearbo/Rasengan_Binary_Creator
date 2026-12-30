# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _是幾(w: str) -> bool:
    import 數詞
    return w.isdigit() or (w.lower() in 數詞.整數詞() and w.lower() not in ('a', 'an'))

def _寫數字(w: str) -> str:
    import 數詞
    return w if w.isdigit() else str(數詞.整數詞()[w.lower()])

def _哪種(前們: list, 句: str) -> str:
    import 接基本行
    import 螺旋語 as 語
    import 詞形通用
    數過 = {}
    for s in 前們:
        行 = 接基本行.基本行(s)
        詞 = {d['號']: d for d in 語.取欄(行, '詞')}
        for n in 語.取欄(行, '數'):
            if n['跟'] in 詞 and _是幾(n['值']) and (n['原字'].lower() not in ('a', 'an')) and (詞[n['跟']]['型別'] not in ('時間', '錢', '度量')):
                原 = 詞[n['跟']]['原形'].lower().split()[-1]
                數過[原] = 詞形通用.生(原, 'n', '複')
    說到 = [複 for 原, 複 in 數過.items() if re.search(f'\\b(?:{原}|{複})\\b', 句)]
    return 說到[0] if len(說到) == 1 else next(iter(數過.values())) if len(數過) == 1 else ''

def _多的動詞(文: str) -> str:
    import 詞形
    頭, 空, 尾 = 文.partition(' ')
    改 = {'is': 'are', 'was': 'were', 'has': 'have', 'does': 'do'}.get(頭)
    if not 改:
        原 = 詞形.動詞原形(頭)
        改 = 原 if 原 and (詞形.動詞變化(原) or {}).get('三') == 頭 != 原 else 頭
    return 改 + 空 + 尾

def _一句(句: str, 前們: list, 問: str) -> str:
    物 = _哪種(前們, 句)
    if not 物:
        return 句
    import 詞形
    單 = 詞形.單(物) or 物
    群 = lambda 項: '|'.join((x.replace('X', f'(?:{物}|{單})') for x in 字()[項]))
    除 = f",? (?:{'|'.join(字()['除了'])}) (?:for )?(?P<幾>[\\w-]+)(?: (?:of (?:them|the {物})|(?:[a-z]+ )?(?:{物}|{單})))?"
    for 項 in ('全部', '一個也沒有'):
        m = re.fullmatch(f'(?:Then )?(?:{群(項)}) (?P<做>(?!but\\b|except\\b)[a-z][^,]*?){除}\\.', 句) or re.fullmatch(f'(?:Then )?(?:{群(項)}){除} (?P<做>[a-z][^,]*)\\.', 句)
        if m and _是幾(m['幾']):
            return f"{('All but ' if 項 == '全部' else '')}{_寫數字(m['幾'])} of the {物} {_多的動詞(m['做'])}."
    if not re.search(f'(?i)\\bhow many (?:[a-z]+ )?(?:{物}|{單})\\b', 問):
        return 句
    if (m := re.fullmatch(f"(?:{群('一個也沒有')}) (?P<做>[a-z][^,]*)\\.", 句)):
        return f"0 of the {物} {_多的動詞(m['做'])}."
    return 句

def _那種幾個(前們: list, 字們: set) -> str:
    import 接基本行
    import 螺旋語 as 語
    for 句 in reversed(前們):
        行 = 接基本行.基本行(句)
        位 = max((int(d['位']) for 種 in ('字', '詞') for d in 語.取欄(行, 種) if d['原字'].lower() in 字們), default=-1)
        if (數們 := [n for n in 語.取欄(行, '數') if int(n['位']) < 位 and _是幾(n['值'])]):
            return max(數們, key=lambda n: int(n['位']))['值']
    return ''

def _先拿開(句: str, 前們: list) -> list:
    from 詞網帳 import wn
    import 詞形
    from 事實種類 import 分不清, 題目沒說
    頭 = '|'.join(字()['不算'])
    式 = '(?:the )?(?:(?P<幾>(?!the\\b|his\\b|her\\b|their\\b)[\\w-]+) (?=[a-z]+ ))??(?:of )?(?:the |his |her |their )?(?P<樣>(?!of\\b|the\\b|his\\b|her\\b|their\\b)[\\w-]+)(?: (?P<物>(?!of\\b)[a-z]+))?'
    m = re.match(f'(?:{頭}) {式}, (?P<問>how many .+)\\?$', 句, re.I) or re.match(f'(?P<問>How many .+?),? (?:{頭}) {式}\\?$', 句, re.I)
    k = m and re.match('(?i)how many (?P<物>(?:[a-z]+ )??[a-z]+) (?:(?P<有>(?:do|does|did) (?P<誰>.+?) have)(?: left| in all)?|(?P<在>are|were) (?:there|left)(?P<處> (?:in|on|at) .+)?|(?P<在二>are|were)(?P<處二> (?:in|on|at) .+))$', m['問'])
    if not k:
        return []
    幾, 樣, 物 = (m['幾'], m['樣'], m['物'])
    if 幾 and (not _是幾(幾)):
        return []
    if not 幾 and _是幾(樣):
        幾, 樣, 物 = (樣, 物, None)
    if not 樣:
        return []
    if 物 in ('one', 'ones'):
        物 = k['物']
    前有 = _那種幾個(前們, {樣, 詞形.單(樣) or 樣})
    數 = _寫數字(幾) if 幾 else 前有
    if not 數:
        return []
    if 前有.isdigit() and 樣 != k['物'] and (int(數) > int(前有)):
        raise 分不清(題目沒說(f'{樣} 只有 {前有} 個，不算的卻有 {數} 個'))
    什麼 = f'{樣} {物}' if 物 else 樣
    人 = (n := wn.synsets(物 or 樣, 'n')) and n[0].lexname() == 'noun.person'
    的 = f" of {k['誰']}'s" if re.fullmatch('[A-Z][a-z]+', k['誰'] or '') and 數 != '1' else ''
    走 = f"{數}{的} {什麼} {('leave' if 人 else 'is taken away' if 數 == '1' and (not 什麼.endswith('s')) else 'are taken away')}."
    return [走, f"How many {k['物']} {(k['有'] + ' left' if k['有'] else 'are left' + (k['處'] or k['處二'] or ''))}?"]

def _不算的(句: str, 前們: list, 是問: bool, 問: str) -> list:
    if 是問 and (換 := _先拿開(句, 前們)):
        return 換
    m = re.match(f"(?:{'|'.join(字()['不算'])}) (?:the )?(?P<幾>[\\w-]+) (?P<樣>[a-z]+) (?P<物>[a-z]+), (?P<後>.+)$", 句)
    if not m or not _是幾(m['幾']):
        return []
    物 = m['物'] if m['物'] != 'ones' else _哪種(前們, m['後'])
    if not 物:
        return []
    if not 是問:
        全 = re.fullmatch(f'(?P<群>all of (?P<的>his|her|the|their)(?P<全> \\d+)? {物}|all (?:the )?{物}) (?P<做>[a-z][^,]*)\\.', m['後'])
        if not 全 or re.search(f"\\b{m['樣']}\\b", 問):
            return []
        return [f"All but {m['幾']} of {全['的']}{全['全']} {物} {全['做']}." if 全['全'] else f"All but {m['幾']} {物} {全['做']}."]
    出 = [f"{m['幾']} of the {物} are {m['樣']}."]
    問 = m['後']
    if (整 := re.search(f'\\bof the (?P<全>[\\w-]+) {物}\\b', 問)):
        if not _是幾(整['全']):
            return []
        出 = ([f"There are {整['全']} {物}."] if not any((re.search(f"\\b{整['全']} {物}\\b", x) for x in 前們)) else []) + 出
        問 = 問[:整.start()] + 物 + 問[整.end():]
    return [*出, 問[0].upper() + 問[1:]]

def _不是全部(句們: list) -> list:
    import 接基本行
    import 螺旋語 as 語
    出 = []
    for k, 句 in enumerate(句們):
        m = re.fullmatch(字()['不是全部'] + '\\.', 句)
        if not m or not any((_是幾(n['值']) for x in 句們[k + 1:-1] for n in 語.取欄(接基本行.基本行(x), '數'))):
            出.append(句)
        elif m['幾']:
            出.append(f"There are {m['幾']} {m['物']}.")
    return 出

def _只留下(句們: list) -> list:
    import 接基本行
    import 螺旋語 as 語
    from 基本.查 import 用處的字
    出 = list(句們)
    for k, 句 in enumerate(句們[1:-1], 1):
        行 = 接基本行.基本行(句)
        動們, 數們 = (語.取欄(行, '動'), [n for n in 語.取欄(行, '數') if n['怎麼跟'] == '其中' and _是幾(n['值'])])
        if len(動們) != 1 or 動們[0]['原形'] not in 用處的字('留著') or 動們[0]['情形'] != '發生' or (len(數們) != 1) or any((r['角色'] in ('處', '到') for r in 語.取欄(行, '角'))) or any(({*re.findall('[a-z]+', x.lower())} & 用處的字('其餘') for x in 句們[k:])):
            continue
        物 = _哪種(句們[:k], 句)
        if 物:
            出[k] = f"{句[:int(動們[0]['位']) + len(動們[0]['原字'])]} {數們[0]['原字']} {物}."
    return 出

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    詞 = [w for 項 in ('一個也沒有', '除了', '不算') for w in 字()[項]]
    if 接基本行.中文題(題) or not re.search(f"(?i)\\b(?:{'|'.join((x.replace('X', '[a-z]+') for x in 詞))}|not only|not all|not every|(?:only |just )?\\d+ of (?:them|the|his|her|their))\\b", 題):
        return 題
    句們, 出 = (題文正規.切句(題), [])
    原們, 句們 = (句們, _只留下(_不是全部(句們)))
    for k, 句 in enumerate(句們):
        for 假, 真 in 字()['假的']:
            句 = re.sub(假, 真, 句)
        if (換 := _不算的(句, 出, k == len(句們) - 1, 句們[-1])):
            出 += 換
        else:
            出.append(_一句(句, 出, 句們[-1]) if k and k < len(句們) - 1 else 句)
    return ' '.join(出) if 出 != 原們 else 題
照題.說得出 = lambda 題, 句: '只說不是全部，幾個寫在後面' if re.fullmatch(字()['不是全部'] + '\\.', 句) else ''
