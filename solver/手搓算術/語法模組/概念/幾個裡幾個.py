# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 數詞
import 螺旋語 as 語
from 事實種類 import 分不清, 題目沒說
from 基本.查 import 用處的字
_倍數 = {'multiple'}
_除得盡 = {'divisible'}
_開頭 = {'begin', 'start'}

class _句:

    def __init__(self, 文: str):
        from 基本 import 讀
        self.文, self.行 = (文, 讀(文))
        取 = lambda 種: 語.取欄(self.行, 種)
        self.詞 = {d['號']: d for d in 取('詞')}
        self.字 = {d['號']: d for d in 取('字')}
        self.角, self.修, self.用, self.動 = (取('角'), 取('修'), 取('用處'), 取('動'))
        self.類 = {d['號']: d['類'] for d in 取('類')}
        self.數 = [d for d in 取('數') if d['位'].isdigit()]

    def 誰(self, 動: str, *角) -> list:
        return [d['誰'] for d in self.角 if d['號'] == 動 and d['角色'] in 角]

    def 裡(self, 號: str) -> list:
        return [d['誰'] for d in self.角 if d['號'] == 號 and d['角色'] == '內']

    def 幾(self, 號: str) -> list:
        return [d for d in self.數 if d['跟'] == 號 and d['值'].isdigit() and (d['原字'].lower() not in 數詞.冠)]

    def 每一(self, 號: str) -> bool:
        位 = {self.字[u['號']]['位'] for u in self.用 if u['哪種'] == '每一個' and u['號'] in self.字}
        return any((d['跟'] == 號 and d['位'] in 位 for d in self.數))

    def 其餘(self, 號: str) -> bool:
        餘 = {u['號'] for u in self.用 if u['哪種'] == '其餘'}
        位 = {self.字[h]['位'] for h in 餘 if h in self.字}
        return 號 in 餘 or any((d['號'] == 號 and d['位'] in 位 for d in self.修))

    def 樣(self, 號: str) -> set:
        return {d['修'].lower() for d in self.修 if d['號'] == 號}

def _號碼的(句: _句) -> tuple | None:
    倍 = [h for h, d in 句.詞.items() if d['原形'].lower() in _倍數 for x in 句.裡(h) if 句.幾(x)]
    除 = [h for h, d in 句.字.items() if d['原形'].lower() in _除得盡]
    if not (倍 or 除) or not any((d['原形'].lower() == 'number' for d in 句.詞.values())):
        return None
    數們 = [d for d in 句.數 if d['值'].isdigit() and d['原字'].lower() not in 數詞.冠]
    物們 = [h for h, d in 句.詞.items() if d['原形'].lower() not in (*_倍數, 'number') and (not 句.其餘(h))]
    return (句.詞[物們[0]]['原形'], int(數們[0]['值']), 數們) if len(數們) == len(物們) == 1 else None

def _分組(句: _句) -> tuple:
    中 = []
    for h, d in 句.詞.items():
        if not 句.每一(h):
            continue
        容們 = [x for x in 句.裡(h) if x in 句.詞 and 句.幾(x)] or ([h] if 句.幾(h) else [])
        中 += [(句.詞[x]['原形'], int(數[0]['值']), 數[0], '' if x == h else d['原形']) for x in 容們 if len((數 := 句.幾(x))) == 1]
    return 中[0] if len(中) == 1 else ()

def _一排排(句們: list) -> tuple:
    排 = [(i, d['原形'], h, x) for i, 句 in enumerate(句們) for h, d in 句.詞.items() if d['單複'] == '多' and (not 句.每一(h)) for x in 句.裡(h) if x in 句.字 and len(句.幾(x)) == 1]
    if len(排) != 1:
        return ([], [])
    i, 組, _, x = 排[0]
    物們 = [d['原形'] for h, d in 句們[i].詞.items() if d['單複'] == '多' and 句們[i].幾(h) and (not 句們[i].樣(h))]
    if len(物們) != 1 or 物們[0] == 組:
        return ([], [])
    整, 輪, 餘 = (句們[i].幾(x)[0], [], [])
    for k, 句 in enumerate(句們):
        if not any((d['原形'] == 組 and 句.每一(h) for h, d in 句.詞.items())):
            continue
        for h, d in 句.詞.items():
            樣 = 句.樣(h) - 用處的字('其餘')
            if d['原形'] != 物們[0]:
                continue
            if 句.其餘(h):
                後 = [z['原字'].lower() for z in 句.字.values() if int(z['位']) == int(d['位']) + len(d['原字']) + 1]
                餘 += [(k, w, False) for w in 後[:1]]
            elif len(樣) == 1 and len((數 := 句.幾(h))) == 1 and (int(數[0]['值']) < int(整['值'])):
                輪.append((k, next(iter(樣)), False, 物們[0], int(整['值']), int(數[0]['值']), [數[0], 整], False, ''))
    return (輪, 餘)

def _什麼樣(句: _句, 動: dict) -> tuple | None:
    if 動['情形'] != '發生':
        return None
    if 句.類.get(動['號']) == '是':
        主 = 句.誰(動['號'], '主')
        樣 = [(句.字[x]['原字'].lower(), False) for x in 句.誰(動['號'], '樣') if x in 句.字] + [(句.詞[x]['原字'].lower(), True) for x in 句.誰(動['號'], '樣') if x in 句.詞 and 句.詞[x]['單複'] == '多' and (句.詞[x]['原形'] not in _倍數)]
        return (主[0] if 主 else '', *樣[0]) if len(主) < 2 and len(樣) == 1 else None
    受 = [d['誰'] for d in 句.角 if d['號'] == 動['號'] and d['依據'] == '被動的主詞']
    成 = sorted(句.樣(動['號']))
    return (受[0], 成[0] if 成 else 動['原字'].lower(), False) if len(受) == 1 and len(成) < 2 and (not 句.誰(動['號'], '到', '給')) else None

def _編號(句: _句, 物: str, 總: int) -> tuple:
    別 = [d for d in 句.數 if d['值'].isdigit() and d['原字'].lower() not in 數詞.冠 and (d['跟'] not in 句.詞 or 句.詞[d['跟']]['原形'] != 物)]
    if not any(('number' in (d['原形'].lower(), d['原字'].lower().removesuffix('ed')) for d in [*句.字.values(), *句.詞.values(), *句.動])):
        return (0, 0, [])
    值 = [int(d['值']) for d in 別]
    if len(值) == 1 and any((d['原形'].lower() in _開頭 for d in 句.動)):
        return (值[0], 值[0] + 總 - 1, 別)
    return (值[0], 值[1], 別) if len(值) == 2 and 值[1] - 值[0] + 1 == 總 else (0, 0, [])

def 照題(題: str) -> str:
    if not any((w in 題 for w in ('very ', 'ach ', 'umber'))) or not any((c.isdigit() for c in 題)):
        return 題
    import 接基本行
    import 題文正規
    from 詞形通用 import 生
    if 接基本行.中文題(題):
        return 題
    *原句, 問 = 題文正規.切句(題)
    句們 = [_句(x) for x in 原句]
    from .每第幾個 import 找
    輪, 餘 = ([], [])
    for i, 句 in enumerate(句們):
        組, 號碼 = (_分組(句), _號碼的(句))
        for 動 in 句.動:
            if not (中 := _什麼樣(句, 動)):
                continue
            誰, 叫, 名 = 中
            if 句.其餘(誰):
                餘.append((i, 叫, 名))
            elif (第 := [x for x in 找(句.行) if x[0] == 誰]):
                輪.append((i, 叫, 名, 句.詞[誰]['原形'], 第[0][1], 1, [], False, ''))
            elif 號碼 and (not 名):
                輪.append((i, 叫, 名, 號碼[0], 號碼[1], 1, 號碼[2], True, ''))
            elif 組 and len((幾 := 句.幾(誰))) == 1 and (幾[0] is not 組[2]) and (int(幾[0]['值']) < 組[1]):
                輪.append((i, 叫, 名, 組[0], 組[1], int(幾[0]['值']), [幾[0], 組[2]], False, 組[3]))
    一排 = False
    if not 輪:
        輪, 另餘 = _一排排(句們)
        一排, 餘 = (bool(輪), 餘 + 另餘)
    if not 輪 and (not 餘) and any((w in 問 for w in ('multiple', 'divisible'))) and (中 := _號碼的(_句(問))):
        多 = 生(中[0], 'n', '複')
        if any((re.match(f'(?i)(?:the |all )*{多}\\b[a-z ]* (?:are|were) numbered\\b', x) for x in 原句)):
            return 題
        換 = ' '.join([*原句, f'{多.capitalize()} whose numbers are multiples of {中[1]} are red.', f'How many {多} are red?'])
        return 新 if (新 := 照題(換)) != 換 else 題
    if not 輪 or len(餘) > 1 or (len(輪) > 1 and (len({(x[0], *x[3:5]) for x in 輪}) > 1 or not all((x[6] and (not x[7]) for x in 輪)))) or (sum((x[5] for x in 輪)) > 輪[0][4]):
        return 題
    if not 餘 and len(輪) == 1 and (not 輪[0][2]) and any((d['修'].lower() == f'un{輪[0][1]}' for x in (*原句[輪[0][0] + 1:], 問) for d in _句(x).修)):
        餘 = [(輪[0][0], f'un{輪[0][1]}', False)]
    i, _, _, 物, 一輪, _, _, 看號, 組名 = 輪[0]
    用到 = [d for x in 輪 for d in x[6]]
    總們 = [(j, d, h, 1) for j, 句 in enumerate(句們) for h, x in 句.詞.items() if x['原形'] == 物 and x['單複'] == '多' and (not 句.每一(h)) and (not 句.樣(h) - {'numbered'}) for d in 句.幾(h) if d not in 用到]
    if not 總們 and 組名:
        總們 = [(j, d, h, 一輪) for j, 句 in enumerate(句們) for h, x in 句.詞.items() if x['原形'] == 組名 and x['單複'] == '多' for d in 句.幾(h)]
    if len(總們) != 1 or 總們[0][0] > i:
        return 題
    j, 總數, 總號, 乘 = 總們[0]
    總 = int(總數['值']) * 乘
    從, 到, 號數 = _編號(句們[j], 物, 總)
    if 看號 and (not 從):
        return 題
    前句 = {j, i, *(x[0] for x in 餘)}
    寫的 = [d for k in 前句 for d in 句們[k].數 if d['值'].isdigit() and d['原字'].lower() not in 數詞.冠 and ('第' not in d['怎麼跟'])]
    if any((d not in (*用到, 總數, *號數) for d in 寫的)) or any((k not in 前句 for k in range(j, max(前句)))):
        return 題
    from . import 好幾個一樣的
    if 好幾個一樣的.管得到(題):
        return 題
    if 用到 and (not 看號) and 總 % 一輪:
        raise 分不清(題目沒說(f'{總} 個分成 {一輪} 個一組分不完，多的那幾個是什麼樣'))
    for x in {x[1] for x in (*輪, *餘)}:
        漆 = next((d['原字'].lower() for k in 前句 for d in 句們[k].動 if x in 句們[k].樣(d['號'])), '')
        問, 後文 = (t.replace(f'{漆} {x}', x) if 漆 else t for t in (問, '\n'.join(原句[max(前句) + 1:])))
        原句[max(前句) + 1:] = 後文.split('\n') if 後文 else []
    件們 = [(到 // 一輪 - (從 - 1) // 一輪 if 看號 else 總 // 一輪 * x[5], x[1], x[2]) for x in 輪]
    多 = 生(物, 'n', '複')
    叫 = lambda n, w, 名: f'{n} {w}' if 名 else f'{n} {w} {多}'
    後們 = 原句[max(前句) + 1:]
    迄 = int(句們[j].詞[總號]['位']) + len(句們[j].詞[總號]['原字'])
    尾 = '.' if any((int(d['位']) == 迄 + 1 and d['情形'] == '發生' for d in 句們[j].動 if d['位'].isdigit())) else 原句[j][迄:]
    頭 = lambda 文: f'There are {文}.' if j == i or 號數 or 一排 or 句們[j].樣(總號) or (乘 > 1) else 原句[j][:int(總數['位'])] + 文 + 尾
    if 餘:
        件們.append((總 - sum((n for n, *_ in 件們)), *餘[0][1:]))
        if any((問.endswith(f' rather than {x[1]}?') for x in 件們)):
            問 = 問[:問.index(' rather than ')] + '?'
        問的 = _句(問)
        沒 = {x[1] for d in 問的.動 if d['情形'] == '沒做' for x in [_什麼樣(問的, {**d, '情形': '發生'})] if x}
        if len(件們) == 2 and (not 後們) and {x[1] for x in 件們} & 沒:
            問 = 'How many ' + next((叫('', *x[1:]).strip() for x in 件們 if x[1] not in 沒)) + ' are there?'
        if 件們[-1][1] == f'un{件們[0][1]}' and all((件們[-1][1] in x.樣(h) for x in map(_句, (*後們, 問)) for h, d in x.詞.items() if d['原形'] == 物)):
            件們 = 件們[-1:]
        文 = [頭(叫(*件們[0]))] if len(件們) == 1 else [頭(', '.join((叫(*x) for x in 件們[:-1])) + (', and ' if len(件們) > 2 else ' and ') + 叫(*件們[-1]))]
    else:
        後 = [_句(x) for x in (*後們, 問)]
        只說它 = len(件們) == 1 and (not 件們[0][2]) and 後們 and all((件們[0][1] in s.樣(h) for s in 後 for h, x in s.詞.items() if x['原形'] == 物)) and (' not ' not in 問)
        文 = [f'There are {叫(*件們[0])}.'] if 只說它 else [頭(f'{總} {多}'), *(f'{n} of the {多} are {w}.' for n, w, _ in 件們)]
    return ' '.join([*原句[:j], *文, *後們, 問])

def _從幾號說得出(題: str, 句: str) -> str:
    return '從幾號開始已經看過' if re.search('(?i)\\bnumbered\\b.*\\b(?:beginning|starting) (?:at|from|with) \\d+\\.$', 句) else ''
照題.說得出 = _從幾號說得出
