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

def _不算的(句: str, 前們: list, 是問: bool) -> list:
    m = re.match(f"(?:{'|'.join(字()['不算'])}) (?:the )?(?P<幾>[\\w-]+) (?P<樣>[a-z]+) (?P<物>[a-z]+), (?P<後>.+)$", 句)
    if not m or not _是幾(m['幾']):
        return []
    物 = m['物'] if m['物'] != 'ones' else _哪種(前們, m['後'])
    if not 物:
        return []
    if not 是問:
        全 = re.fullmatch(f'(?P<群>all of (?:his|her|the|their) {物}|all (?:the )?{物}) (?P<做>[a-z][^,]*)\\.', m['後'])
        return [f"All but {m['幾']} {物} {全['做']}."] if 全 else []
    出 = [f"{m['幾']} of the {物} are {m['樣']}."]
    問 = m['後']
    if (整 := re.search(f'\\bof the (?P<全>[\\w-]+) {物}\\b', 問)):
        if not _是幾(整['全']):
            return []
        出 = ([f"There are {整['全']} {物}."] if not any((re.search(f"\\b{整['全']} {物}\\b", x) for x in 前們)) else []) + 出
        問 = 問[:整.start()] + 物 + 問[整.end():]
    問 = re.sub(f'^how many {物} (?:are there|are left|does \\w+ have|do they have)(?: left| in all)?\\?$', f"How many {物} are not {m['樣']}?", 問)
    return [*出, 問[0].upper() + 問[1:]]

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    詞 = [w for 項 in ('一個也沒有', '除了', '不算') for w in 字()[項]]
    if 接基本行.中文題(題) or not re.search(f"(?i)\\b(?:{'|'.join((x.replace('X', '[a-z]+') for x in 詞))}|not only)\\b", 題):
        return 題
    句們, 出 = (題文正規.切句(題), [])
    for k, 句 in enumerate(句們):
        for 假, 真 in 字()['假的']:
            句 = re.sub(假, 真, 句)
        if (換 := _不算的(句, 出, k == len(句們) - 1)):
            出 += 換
        else:
            出.append(_一句(句, 出, 句們[-1]) if k and k < len(句們) - 1 else 句)
    return ' '.join(出) if 出 != 句們 else 題
