# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from itertools import count
import 螺旋語 as 語
from 事實種類 import 題目沒說
from 基本.查 import 字的用處
from . import 字條
from .傳行 import 清憑
我 = '一起再來'
_走最多 = 100000

def _秒(名: str) -> F | None:
    import 單位換算
    u, 日 = (單位換算.單位(名), 單位換算.單位('second'))
    return F(u.factor) / F(日.factor) if u and u.dim == 日.dim else None

def _隔多久(行們: list) -> list:
    數 = 語.取欄(行們, '數')
    位們 = {d['位'] for d in 語.取欄(行們, '用處') if d['哪種'] == '每一個'}
    出 = []
    for d in 語.取欄(行們, '詞'):
        跟 = [n for n in 數 if n['跟'] == d['號']]
        每, 幾 = ([n for n in 跟 if n['位'] in 位們], [n for n in 跟 if n['怎麼跟'] == '幾個' and re.fullmatch('\\d+(?:\\.\\d+)?', n['值'])])
        if d['型別'] == '時間' and len(每) == len(幾) == 1 and _秒(d['原形']):
            出.append((F(幾[0]['值']), d['原形'], 每[0]['原字'].lower(), 幾[0]['位']))
    return 出

def _一起(行們: list) -> bool:
    時們 = {d['號'] for d in 語.取欄(行們, '詞') if d['型別'] == '時間'}
    return any((n['值'] == 'both' for n in 語.取欄(行們, '數'))) or any((r['角色'] == '共' for r in 語.取欄(行們, '角'))) or any(('一起做' in 字的用處(d['原字'].lower()) for d in 語.取欄(行們, '字'))) or any((d['哪種'] == '全部' and d['號'].startswith('動') for d in 語.取欄(行們, '用處'))) or any((m['號'] in 時們 and '指前面那個' in 字的用處(m['修'].lower()) for m in 語.取欄(行們, '修')))

def _只問一個(隔: list, 底: list, 問: list):

    def 字們(行, 起=-1, 迄=10 ** 6):
        時 = {d['號'] for d in 語.取欄(行, '詞') if d['型別'] == '時間'}
        return {w for 種, 格 in (('詞', '原字'), ('修', '修')) for d in 語.取欄(行, 種) if d['號'] not in 時 and d['位'] and (起 < int(d['位']) < 迄) for w in str(d[格]).lower().split()}
    if any((n['值'] == 'both' for n in 語.取欄(問, '數'))) or any((r['角色'] == '共' for r in 語.取欄(問, '角'))) or any(('一起做' in 字的用處(d['原字'].lower()) for d in 語.取欄(問, '字'))) or any(('一起做' in 字的用處(m['修'].lower()) for m in 語.取欄(問, '修'))):
        return None
    各, 前 = ([], {})
    for _, _, _, 位, k in 隔:
        各.append(字們(底[k - 1], 前.get(k, -1), int(位)))
        前[k] = int(位)
    問字 = 字們(問)
    中 = [i for i, w in enumerate(各) if 問字 & w - set().union(*(v for j, v in enumerate(各) if j != i))]
    排 = [i for i, w in enumerate(('first', 'second', 'third')) if i < len(隔) and w in 問字 and (not any((w in v for v in 各)))]
    選 = 排 or 中
    return 隔[選[0]][:2] if len(選) == 1 else None

def _幾次(句們: list, 起句: str, 隔: F, 回條們) -> tuple:
    from 兩個時刻 import _鐘
    幾點 = lambda s: [m[0].rstrip('.,?') for m in re.finditer(f'(?<![\\d$]){_鐘}(?![\\d%])', s) if ':' in m[0] or not m[0].strip().isdigit()]
    起, 問的 = (幾點(起句), 幾點(句們[-1]))
    if len(起) != 1 or not 問的 or len(問的) > 2 or (len(問的) == 2 and 問的[0] != 起[0]):
        return (None, '從幾點到幾點，沒讀懂')
    夾 = 字條.夾(我, 回條們)
    if (分 := 夾.幾個(f'The event starts at {起[0]} and ends at {問的[-1]}. How many minutes does the event last?')) is None:
        return (None, '從幾點到幾點有多久，算不出來')
    次, 餘 = divmod(分 * 60, 隔)
    字們 = {w for w in re.findall('[a-z]+', 句們[-1].lower())}
    if 'after' not in 字們:
        return (None, 題目沒說('一開始那次算不算，沒說'))
    if not 餘 and (not 字們 & {'including', 'inclusive', 'through', 'by'}):
        return (None, 題目沒說('最後剛好那次算不算，沒說'))
    return (str(次), '')

def 答(題: str, 回條們=()) -> tuple:
    import 基本
    import 描述搬到前面
    import 題文正規
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    句們[-1:] = 描述搬到前面.如果那半句(句們[-1]) if 句們 else []
    底 = [list(基本.讀(x)) for x in 句們]
    隔 = [(*x, k) for k, 行 in enumerate(底[:-1], 1) for x in _隔多久(行)]
    if len(隔) < 2:
        return (None, '不歸它', [])
    問 = 底[-1]
    數 = 語.取欄(問, '數')
    x = [d for d in 語.取欄(問, '詞') if any((n['值'] == 'x' and n['跟'] == d['號'] for n in 數))]
    問次 = len(x) == 1 and x[0]['原形'] == 'time'
    只 = _只問一個(隔, 底, 問) if len(x) == 1 and (not 問次) else None
    if len(x) != 1 or (not _一起(問) and (not 只)) or (not 問次 and (not (單 := _秒(x[0]['原形'])) or any((n['值'][:1].isdigit() for n in 數)))):
        return (None, '問的不是再過多久又一起', [])
    行們 = []
    for 幾, 名, 字, 位, k in 隔:
        誰們 = [d['原字'] for d in 語.取欄(底[k - 1], '詞') if d['型別'] != '時間']
        一們 = [n['位'] for n in 語.取欄(底[k - 1], '數') if n['值'] == '1' and (not n['原字'][:1].isdigit())]
        另 = [d['原字'] for d in 語.取欄(底[k - 1], '字') if {'其餘', '又一份'} & 字的用處(d['原字'].lower())]
        行們.append(語.行('輪', ' '.join([字, *誰們, *另]), 幾, 名, ' '.join([str(幾), *('1' for _ in 一們)]), ' '.join((f'{p}@{k}' for p in [位, *一們]))))
    起句 = next((k for k, 行 in enumerate(底[:-1], 1) if k not in {k for *_, k in 隔} and _一起(行)), 0)
    幾個 = [n for n in 語.取欄(底[起句 - 1], '數') if n['值'] == str(len(隔)) and n['怎麼跟'] == '幾個' or (問次 and ':' in n['原字'])] if 起句 else []
    行們 += [語.行('輪', '一起', len(隔), '', ' '.join((n['值'] for n in 幾個)), ' '.join((f"{n['位']}@{起句}" for n in 幾個)))] if 幾個 else []
    if 問次:
        行們 += [語.行('輪', '幾點', 1, '', n['值'], '') for n in 數 if n['值'][:1].isdigit()]
    用過 = {(k, 位) for *_, 位, k in 隔} | {(起句, n['位']) for n in 幾個}
    認得 = {k: {'', *(d['號'] for 種 in ('詞', '字') for d in 語.取欄(底[k - 1], 種) if 種 == '詞' or {'其餘', '又一份'} & 字的用處(d['原字'].lower()))} for k in {起句, *(k for *_, k in 隔)} - {0}}
    行們 += [x for k, 號們 in 認得.items() for d in 語.取欄(底[k - 1], '疑') if d['號'] in 號們 for x in 清憑(底[k - 1], d, 我)]
    if (漏 := [n['原字'] for k, 行 in enumerate(底[:-1], 1) for n in 語.取欄(行, '數') if n['原字'][:1].isdigit() and (k, n['位']) not in 用過]):
        return (None, f'{漏[0]} 沒用到', 行們)
    if not 起句:
        return (None, 題目沒說('現在是不是一起，沒說'), 行們)
    秒們 = [幾 * _秒(名) for 幾, 名, *_ in 隔]
    if 只:
        return (str(只[0] * _秒(只[1]) / 單), '', 行們)
    步 = min((1 / F(v.denominator) for v in 秒們))
    from math import gcd
    步 *= gcd(*(int(v / 步) for v in 秒們))
    幾步 = next((i for i in count(1) if i > _走最多 or all(((i * 步 / v).denominator == 1 for v in 秒們))), None)
    if 幾步 > _走最多:
        return (None, '走太久還沒一起', 行們)
    if 問次:
        return (*_幾次(句們, 句們[起句 - 1], 幾步 * 步, 回條們), 行們)
    return (str(幾步 * 步 / 單), '', 行們)

def 照中文(題: str) -> str:
    們 = re.findall('每(?:隔)? ?(\\d+) ?個?(天|分鐘|小時|星期|秒)[^\\d，。]{0,8}?一 ?[次班趟圈下]', 題)
    問 = re.split('[，。；！]', 題.strip())[-1]
    if len(們) != 2 or 們[0][1] != 們[1][1] or '每隔' in 題 or (len(re.findall('\\d+', 題)) != 2) or (not re.search(f'(?:幾|多少) ?個?{們[0][1]}', 問)) or (not re.search('同時|一起|再遇', 問)):
        return 題
    單 = {'天': 'days', '分鐘': 'minutes', '小時': 'hours', '星期': 'weeks', '秒': 'seconds'}[們[0][1]]
    return f'A bus comes every {們[0][0]} {單} and a train comes every {們[1][0]} {單}. Both came today. In how many {單} will they both come again?'
