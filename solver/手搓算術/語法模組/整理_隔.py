# -*- coding: utf-8 -*-
from __future__ import annotations
import 尺寸句 as 法
import 螺旋語 as 語
from 基本.查 import 字的用處
from 數詞 import 第幾字
from 概念 import 動作
from 概念.行成事實_隔 import 一起, 一起的字, 幾點, 是鐘點, 沒寫, 量什麼
_無 = '無'

def _第幾(字: str) -> int:
    w = 字.lower()
    if w in 第幾字:
        return 第幾字.index(w)
    if w[:-2].isdigit() and w[-2:] in ('st', 'nd', 'rd', 'th'):
        return int(w[:-2])
    return -1 if w in ('last', 'final') else 0

def _問的(行們: list) -> tuple:
    問 = [n for n in 語.取欄(行們, '數') if n['值'] == 'x']
    詞 = {d['號']: d for d in 語.取欄(行們, '詞')}
    return (詞.get(問[0]['跟']), 問[0]) if len(問) == 1 else (None, None)

def _第幾個們(行們: list, 單位們: set) -> list:
    出 = [(k, m['號'], int(m['位'])) for m in 語.取欄(行們, '修') if m['號'] not in 單位們 and (k := _第幾(m['修']))]
    出 += [(int(n['值']), n['跟'], int(n['位'])) for n in 語.取欄(行們, '數') if n['怎麼跟'] in ('第幾', '編號') and n['值'].isdigit()]
    出 += [(-1, m['號'], int(m['位'])) for m in 語.取欄(行們, '修') if m['修'].lower() == 'end']
    位們 = {p for _, _, p in 出}
    return 出 + [(-1, '', int(d['位'])) for d in 語.取欄(行們, '字') if _第幾(d['原字']) == -1 and int(d['位']) not in 位們]

def _不算現在(行們: list) -> bool:
    return any((v['原形'] == 'exclude' or (v['原形'] == 'count' and v['情形'] == '沒做') for v in 語.取欄(行們, '動')))

def _那些的名字(隔: str, 行們: list) -> set:
    誰 = 隔.split()[3]
    return {法.單位單數(y.split('=')[2].split('·')[0].split('@')[0].split()[-1].lower()) for x in 行們 if x.startswith('句｜') for y in x.split('｜')[2].split('、') if y.startswith(f'{誰}=')}

def 讀(問的: list, 行們: list) -> list:
    隔們 = [x for x in 行們 if x.startswith('(隔 ')]
    if not 隔們 or any(('回來' in 字的用處(d['原字'].lower()) for d in 語.取欄(問的, '字'))):
        return []
    原 = next((d['原問句'] for d in 語.取欄(問的, '問法')))
    詞 = {d['號']: d for d in 語.取欄(問的, '詞')}
    單位們 = {k for k, d in 詞.items() if d['位'] and 量什麼(d['原形'])[0]}
    問詞, 問數 = _問的(問的)
    同 = 一起(問的)
    第們 = _第幾個們(問的, 單位們)
    第 = [(k, 誰) for k, 誰, _ in 第們 if k not in (0, 1)]
    名 = lambda 號: f'''"{詞[號]['原字']}"''' if 號 in 詞 else 沒寫
    表的單位 = f'"{隔們[0].split(chr(34))[3]}"' if 隔們[0].count('"') >= 4 else _無
    鐘 = 幾點(問的)
    末 = [x[1:].split()[1:3] for x in 行們 if x.startswith('(') and (not x.startswith('(源 '))][-1]
    號, 時 = (f"S{int(末[0][1:].split('.')[0]) + 1}.1", 末[1])

    def 寫(誰, 單位, 每隔, 幾個, 起, 迄):
        if str(起).startswith('一起') and 問數 and any((p < int(問數['位']) for p in 一起的字(問的))):
            起 = f'現在{起}'
        依 = [n for n in 語.取欄(問的, '數') if n['位'] and (n['值'] in (str(幾個), str(迄)) or 是鐘點(n, 問的) or (n['原字'].lower() == 'one' and n['怎麼跟'] == '省略') or (幾個 == '全' and n['值'] == '2' and (n['跟'] == next((號 for k, 號, _ in 第們 if k == -1), None))))]
        文 = ''.join((f' (文 依@{位} "{字}")' for 位, 字 in dict.fromkeys(((n['位'], n['原字']) for n in 依))))
        return [f'(隔 {號} {時} {誰} 無 {單位} {每隔} {幾個} {起} {迄})', f"(源 {號} 整理_隔 句{號[1:].split('.')[0]} 問 _{文})"]
    if len(鐘) == 2 and 同 and 問數 and (問數['怎麼跟'] == '次數') and any((v['原形'] == 'include' and v['情形'] != '沒做' for v in 語.取欄(問的, '動'))) and any((r['角色'] == '時' and r['依據'] == 'after' for r in 語.取欄(問的, '角'))):
        return 寫(沒寫, _無, 沒寫, 'x', '一起不算', 鐘[1]) if [x for x in 隔們 if f'一起{鐘[0]}' in x] else []
    if len(鐘) > 1:
        return []
    幾點鐘 = 問詞 is None and any((d['原形'] == 'time' for d in 詞.values()))
    if 幾點鐘 and len(第) == 1 and (not 同):
        return 寫(名(第[0][1]), _無, 沒寫, '全' if 第[0][0] == -1 else 第[0][0], 沒寫, 'x')
    if 問數 is None:
        return []
    是遠 = 問詞 is None and 'far' in 問數['原字'].lower() or (問詞 is not None and 問詞['原形'] in ('distance', 'length', 'time') and (問數['怎麼跟'] == '是多少'))
    if 問詞 is not None and 問詞['號'] in 單位們 or 是遠:
        單位 = 表的單位 if 是遠 else f'''"{問詞['原字']}"'''
        if 同:
            return [] if 第 else 寫(沒寫, 單位, 'x', 沒寫, '一起', 沒寫)
        if len(第) != 1:
            return []
        return 寫(名(第[0][1]), 單位, 沒寫, '全' if 第[0][0] == -1 else 第[0][0], 鐘[0] if 鐘 else 0, 'x')
    if 問詞 is None:
        return []
    段 = [n for n in 語.取欄(問的, '數') if n['跟'] in 單位們 and n['值'].replace('.', '', 1).isdigit()]
    路上 = [x for x in 隔們 if x.rstrip(')').split()[-1] in ('尾有', '尾沒有', '路邊', '繞一圈')]
    if len(隔們) == len(路上) == 1 and (not 段) and (not 鐘) and (問詞['原形'].lower() in _那些的名字(路上[0], 行們)):
        return 寫(沒寫, _無, 沒寫, 'x', 沒寫, 沒寫)
    if 問數['怎麼跟'] != '次數' and (not any((動作.看(v['原形']).自己 for v in 語.取欄(問的, '動')))):
        return []
    起 = ('一起' if 同 else '') + ('不算' if _不算現在(問的) else '') or 沒寫
    誰 = next((f'''"{m['修']} {詞[號]['原字']}"''' for k, 號 in 第 if 號 in 詞 for m in 語.取欄(問的, '修') if m['號'] == 號 and _第幾(m['修']) == k), None)
    if 誰 is None:
        誰 = next((f'''"{m['修']} {詞[m['號']]['原字']}"''' for m in 語.取欄(問的, '修') if m['號'] in 詞 and m['號'] not in 單位們 and (_第幾(m['修']) == 1)), 沒寫)
    長 = {n['值']: n for n in 段 if n['位'] != 問數['位']}
    if not 段 and 起 == 沒寫 and (not 鐘) and (not [n for n in 語.取欄(問的, '數') if n is not 問數 and n['值'] not in ('1', 'x')]):
        return 寫(沒寫, _無, 沒寫, 'x', 沒寫, 沒寫)
    if len({n['值'] for n in 長.values()}) != 1:
        return []
    n = next(iter(長.values()))
    return 寫(誰, f'''"{詞[n['跟']]['原字']}"''', 沒寫, 'x', 起, n['值'])
