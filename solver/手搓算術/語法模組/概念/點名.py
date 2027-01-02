# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
_補的 = '沒說在哪，記在那裡'

def _句們(行們: list) -> dict:
    return {d['號']: d['原句'] for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '拆')}

def _說那裡(句: str) -> bool:
    import 接基本行
    return any((d['原形'] == 'be' for d in 語.取欄(接基本行.基本行(句), '動')))

def _原因裡的(句: str, 物: str, 別行: list) -> bool:
    import 接基本行
    return any((d['怎麼連'].startswith('因為') for d in 語.取欄(接基本行.基本行(句), '連'))) and (not any((isinstance(y, str) and y.startswith('(') and (not y.startswith('(源')) and (物 in y.rstrip(')').split()) for y in 別行)))

def _是補的(行們: list) -> set:
    return {d['代號'] for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '填') if _補的 in d['依據']}

def 沒接上(行們: list, 問行們: list, 表: str='') -> str:
    from fractions import Fraction
    from 問的跟算的 import 用幾次, 連到
    補 = _是補的(行們)
    用 = 連到(表)[0] if 補 and 表 else set()
    次 = 用幾次(表) if 補 and 表 else {}
    問那裡 = any(('那裡' in x for x in 問行們 if isinstance(x, str) and x.startswith('('))) or any((d.get('填了') == '那裡' for d in 語.取欄([x for x in 問行們 if isinstance(x, str)], '填')))
    算了 = {x for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '選') if d['根據'].startswith('算進去 ') for x in d['根據'].split('：')[0].split()} | {x for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '填') if d['依據'].startswith('算進去 ') for x in d['依據'].split('：')[0].split()}
    別筆 = lambda v, 這: 0 < sum((isinstance(y, str) and y != 這 and bool(re.match('\\((?!源)\\S+ S', y)) and (v in y.rstrip(')').split()[3:]) for y in 行們)) >= 次.get(Fraction(v), 0)
    乘過 = lambda 句, v: any((d['原句'] == 句 and f'＝{v}×' in str(d['補的']) for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '拆')))
    就是有幾個 = lambda 號: any((d['號'] == 號 and '就是有幾個=' in str(d['補的']) for d in 語.取欄([x for x in 行們 if isinstance(x, str)], '拆')))
    if 補 and (not 問那裡):
        原 = _句們(行們)
        一共的 = {(r[1], r[2]) for x in 行們 if isinstance(x, str) and (r := re.match('\\(率 S(\\d+)\\.\\S+ t\\d+ \\d[\\d./]* (\\S+) \\S+ (?:空|k)\\d+', x))}
        for x in 行們:
            m = isinstance(x, str) and re.match('\\(量 S(\\d+)\\.\\S+ t\\d+ (\\S+) (\\S+) (\\d[\\d./]*)', x)
            if m and m[2] in 補 and ((m[1], m[3]) not in 一共的) and (x.split()[1] not in 算了) and (句 := 原.get(m[1], '')) and (Fraction(m[4]) not in 用 or 別筆(m[4], x)) and (not _說那裡(句)) and (not 就是有幾個(m[1])) and (not 乘過(句, m[4])) and (not _原因裡的(句, m[3], [y for y in [*行們, *問行們] if y != x])):
                return f'這句的 {m[4]} 沒讀到是誰的，也沒算進去：{句[:90]}'
    return ''

def 交代(行們: list) -> list:
    行們 = [x for x in 行們 if isinstance(x, str)]
    出 = [f"丟掉「{d['丟的'][:70]}」：{(d['為什麼'] if '為什麼' in d else '')}（{d['誰']}）" for d in 語.取欄(行們, '丟') if not re.match('S\\d', d['丟的'])]
    補, 原 = ({d['代號']: d for d in 語.取欄(行們, '填')}, _句們(行們))
    for x in 行們:
        if (m := re.match('\\((\\S+) S(\\d+)\\.\\S+ t\\d+ (.*)\\)$', x)) and (空 := [w for w in m[3].split() if w in 補 and _補的 in 補[w]['依據']]):
            出.append(f"「{原.get(m[2], '')[:70]}」這句的 {m[1]} {m[3]}：{空[0]} 是指揮補的「那裡」")
    return 出
