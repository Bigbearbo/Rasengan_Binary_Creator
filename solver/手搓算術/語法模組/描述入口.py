# -*- coding: utf-8 -*-
from __future__ import annotations
import contextvars
import functools
import importlib
import math
import re
import traceback
from collections import namedtuple
from fractions import Fraction as F
from pathlib import Path
import 字義
import 同名
import 接基本行
import 擋下
import 答案整理
import 題文正規
import 螺旋語 as 語
import 補空格
import 詞形
from 常識 import 問值
from 事實種類 import 全部, 兩種都通, 分不清, 只算到一份, 缺一格, 性質, 拿, 攤, 是性質, 沒做過, 題目沒說
from 看表 import 鐘點, 事實們, 拆, 指揮帳, 提, 那裡, _大類, _帳格, _換, _文們, _是容器, _有編號, _比較早, _源們, _積木, 看來源
from 讀者寫行 import 字表, 數們, 數字
指揮 = '讀者指揮'
無關 = '沒有讀者認這一句'
不明 = '不明'
最多試幾種 = 200
補的順序 = ['人', '誰或什麼', '東西', '做的事', '後面省了什麼', '數', '底']

def _函式(名: str):
    檔, 名 = 名.split(':')
    return getattr(importlib.import_module(檔), 名)

def _組(x) -> str:
    return '(' + ' '.join(map(_組, x)) + ')' if isinstance(x, (list, tuple)) else str(x)
路由們 = []
補讀們: list = []
錯們 = []

class 出錯(Exception):

    def __init__(self, e, f):
        super().__init__(str(e))
        self.誰, self.說, self.f = (*_哪支錯(e), f)

def _哪支錯(e) -> tuple:
    在 = [(Path(x.filename), x.lineno) for x in traceback.extract_tb(e.__traceback__)]
    檔, 行 = next((x for x in 在 if x[0].name != Path(__file__).name), 在[-1])
    誰 = 指揮 if 檔.name == Path(__file__).name else 檔.stem
    底 = 在[-1]
    return (誰, f'出錯：{type(e).__name__} {e}（{底[0].name} 第 {底[1]} 行）')

def _記錯(e, 句: str) -> str:
    誰, 說 = (e.誰, e.說) if isinstance(e, 出錯) else _哪支錯(e)
    錯們.append(f'{誰} {說}：{句}')
    return 語.行('不懂', 誰, 說, 句)
最多叫幾次 = 10000

class 繞圈了(BaseException):
    pass
_叫的次數: contextvars.ContextVar = contextvars.ContextVar('叫的次數', default=None)

def _算一次(誰: str) -> None:
    if (次 := _叫的次數.get()) is None:
        return
    次[誰] = 次.get(誰, 0) + 1
    if sum(次.values()) > 最多叫幾次:
        raise 繞圈了(f'叫了零件超過 {最多叫幾次} 次還沒完，最多次的是 {max(次, key=次.get)}')

def _數次數(做):

    @functools.wraps(做)
    def 管(題, *參, **名參):
        if _叫的次數.get() is not None:
            return 做(題, *參, **名參)
        記 = _叫的次數.set({})
        from 概念 import 小目標
        小目標.新的一題()
        try:
            return 做(題, *參, **名參)
        except 繞圈了 as e:
            記當掉('繞圈', 題, e)
            return {'判': '拒', '答': None, '因': f'程式繞圈：{e}', '選': [], '表': '', '行們': [], '問行們': [], '路由': []}
        finally:
            _叫的次數.reset(記)
    return 管

def _請(f: list, 做, *參):
    _算一次(f"{f[0]}（{getattr(做, '__name__', '')}）")
    try:
        return 做(*參)
    except (分不清, 出錯):
        raise
    except Exception as e:
        raise 出錯(e, f) from e

def _哪一句(f: list, 行們: list, 題: str) -> str:
    號, 源 = (f[1][1:].split('.')[0], _源們(行們).get(f[1]))
    if (原 := [d['原句'] for d in 語.取欄(行們, '拆') if d['號'] == 號]):
        return 原[0]
    import 題文正規
    return next((s for s in 題文正規.切句(題) if 源 and all((s.startswith(w, p) for _, p, w in _文們(源)))), 題)

def _叫(讀, 句: str) -> list:
    誰 = getattr(讀, '__name__', '讀者')
    _算一次(誰)
    try:
        行們 = list(讀(句))
        因 = _不合(行們, 句)
    except Exception as e:
        return [_記錯(e, 句)]
    return [語.行('不懂', 誰, 因, 句)] if 因 else 行們 if any((語.種類(x) != '用' for x in 行們)) else []

def _不合(行們: list, 句: str) -> str:
    表, 數 = (語.版本表(), {d.位: d for d in 數們(句)})
    if (多 := ({語.種類(x) for x in 行們} - {'事實', '空', '不懂', '用', *表['只當依據的行']})):
        return f"讀者不能寫這種行：{'、'.join(sorted(多))}"
    if (錯 := next((d['原字'] for d in 語.取欄(行們, '用') if not 句.startswith(*_字和位(d['原字']))), None)):
        return f'用到的字位置對不上：{錯}'
    空們 = {d['代號']: d for d in 語.取欄(行們, '空')}
    for d in 空們.values():
        字, _, 位 = d['原字'].rpartition('@')
        if d['缺'] not in 表['缺'] or (位 and (not 句.startswith(字, int(位)))):
            return f"空格寫錯：{d['代號']}"
    源們, 件們, 用過 = (_源們(行們), [], set())
    for f in (x for x in _積木(行們, 留引=True) if x[0] != '源'):
        種, 件, 時, *格們 = f
        if not 語.詞版(種):
            return f'版本表沒有這個詞：{種}'
        if not 件.isdigit() or 件 in 件們:
            return f'編號要由指揮配：{件}'
        件們.append(件)
        if 時 not in 表['時點'] or 時 == '說明':
            return f'時點要由指揮配：{時}'
        if 種 == '早於':
            continue
        質們, 格們 = ([x for x in 格們 if 是性質(x)], [x for x in 格們 if not 是性質(x)])
        if (錯 := next((x for x in 質們 if 種 not in 表['性質'].get(x[1], {}).get('掛在', ())), None)):
            return f'{種} 不能有這種性質：{錯[1]}'
        if len(格們) != len(表['詞'][種]['參']):
            return f"{種} 要 {len(表['詞'][種]['參'])} 格：{'、'.join(表['詞'][種]['參'])}"
        源 = 源們.get(件)
        if not 源 or 源[3] != '本句':
            return f'沒寫來源：{件}'
        if (主人 := 表['詞'][種].get('主人')) and 源[2] not in 主人:
            return f"{種} 只有 {'、'.join(主人)} 能寫，{源[2]} 不能"
        文 = _文們(源)
        if (錯 := [w for _, p, w in 文 if not 句.startswith(w, p)]):
            return f'來源的位置對不上：{錯[0]}'
        if (夾 := next((w for 格, _, w in 文 if 格 not in ('依', '條', '動') and len((ws := w.lower().split())) > 1 and {*ws} & {*字表()['名字裡夾了就看不懂的字']}), None)):
            return f'{夾} 不是一樣東西的名字'
        字們, 值們 = ({f'"{w}"' for _, _, w in 文}, {數[p].值 for _, p, _ in 文 if p in 數} | {'1' for _, _, w in 文 if w.lower() == 'one'})
        值們 |= {str(n) for _, _, w in 文 if (n := 問值.問(w, '一組幾個'))}
        import 數詞
        值們 |= {str(數詞.分母字[w.lower()]) for 格, _, w in 文 if 格 == '依' and w.lower().endswith('s') and (w.lower() in 數詞.分母字)}
        值們 |= {str(F(甲[0]) / F(甲[1])) for 格, _, w in 文 if 格 == '值' and len((甲 := re.findall('\\d+', w))) == 2 and F(甲[1])}
        for _, 名, *帶 in 質們:
            要 = 表['性質'][名].get('帶')
            if 要 == '字' and len(帶) == 1 and (帶[0] in 空們):
                用過.add(帶[0])
                continue
            if len(帶) != bool(要) or (帶 and (帶[0] not in 字們 if 要 == '字' else 帶[0] not in 要)):
                return f"性質寫錯：{_組(['性質', 名, *帶])}"
        for x in 攤(格們):
            if x in 空們:
                用過.add(x)
            elif x.startswith('"') and x not in 字們 or (not x.startswith('"') and x.removeprefix('-') not in 值們 and (x not in {'外', '倍', '差', '部', *拿(種).可寫(文)})):
                return f'{x} 不是這一句寫的，也沒留空格'
    if (剩 := (set(空們) - 用過)):
        return f"空格沒用到：{'、'.join(sorted(剩))}"
    if (錯 := [f for f in 事實們(行們) if f[0] == '早於' and (not {*f[3:]} <= {*件們})]):
        return f'早於 指到沒有的事：{錯[0]}'
    return ''

def _字和位(原: str) -> tuple:
    字, _, 位 = 原.rpartition('@')
    return (字, int(位))

def _用到(行們: list) -> set:
    return {p for 源 in _源們(行們).values() for _, p, _ in _文們(源)}
概念層 = frozenset({'交棒', '行成事實', '行成事實_兩種', '讀者指揮'})

def 讀一句(句: str, 讀者們: list) -> list:
    import 一題內記住
    import 模式

    def 算():
        幾 = (len(路由們), len(錯們), len(補讀們))
        果 = _沒吃掉的不收(句, _讀一句(句, 讀者們))
        return (果, 路由們[幾[0]:], 錯們[幾[1]:], 補讀們[幾[2]:])
    新的 = []
    鍵 = (句, tuple(讀者們), 接基本行.退回了(), __import__('概念.行成事實_隔', fromlist=['整題幾種']).整題幾種.get(), 模式.開了哪些())
    果, 路, 錯, 補 = 一題內記住.取('讀一句', 鍵, lambda: 新的.append(1) or 算())
    if not 新的:
        路由們.extend((x for x in 路 if x not in 路由們))
        錯們.extend(錯)
        補讀們.extend(補)
    return [list(x) for x in 果]

def _沒吃掉的不收(句: str, 果: list) -> list:
    if str(句).rstrip().endswith('?') or 接基本行.中文題(句):
        return 果
    from 基本.查 import 用處的字
    需要 = {m.start(): m[0] for m in re.finditer('[a-z]+', str(句).lower()) if m[0] in 用處的字('每一個')}
    if not 需要:
        return 果
    保留, 漏, 誰 = ([], set(), set())
    for 行們 in 果:
        來源 = _源們(行們)
        讀者 = {str(源[2]) for 源 in 來源.values()} - 概念層 - {'幾何量'}
        if not 讀者 or 語.取欄(行們, '不懂'):
            保留.append(行們)
            continue
        已讀 = set()
        for d in 語.取欄(行們, '用'):
            if d['說'] == '每一個' and d['誰'] == '交棒':
                字, _, 位 = d['原字'].rpartition('@')
                if 位.isdigit() and 需要.get(int(位)) == 字.lower():
                    已讀.add(int(位))
        for f in 事實們(行們):
            if 拿(f[0]).說每一個:
                記的 = {p for _, p, _ in _文們(來源.get(f[1], []))}
                已讀.update((p for p, w in 需要.items() if p in 記的 or ((緊接 := re.match('[^A-Za-z]*(?=[A-Za-z])', 句[p + len(w):])) and p + len(w) + 緊接.end() in 記的)))
        if 需要.keys() <= 已讀:
            保留.append(行們)
        else:
            漏.update(需要.keys() - 已讀)
            誰.update(讀者)
    if not 漏 or 保留:
        return 保留
    return [[語.行('不懂', '交棒', f"{需要[min(漏)]} 還沒吃掉，{'、'.join(sorted(誰))} 不能直接讀", 句)]]

def _讀一句(句: str, 讀者們: list) -> list:
    from 概念 import 交棒, 字條, 行成事實, 行成事實_一群一起做, 行成事實_兩種, 行成事實_隔, 配多少
    if (行們 := 行成事實.照模式讀(句)):
        return [行們]
    原來 = None
    if 行成事實_隔.讀(句):
        return _讀普通句(句, 接基本行.部件們())
    if 行成事實_兩種.一起說(句):
        return _讀普通句(句, 接基本行.部件們())
    if 行成事實_一群一起做.問一個人(句):
        return _讀普通句(句, 接基本行.部件們())
    if 行成事實.在比多快(句):
        return _讀普通句(句, 接基本行.部件們())
    if (組 := 字條.收發(lambda 回: 交棒.讀(句, 回), lambda 條, 表: (_讀普通句(條['問什麼'], 讀者們), ''))[0]):
        if 語.取欄(組, '不懂'):
            if 交棒.說的是其餘(組):
                return [組]
            原來 = _讀普通句(句, 讀者們)
            return 原來 if 原來 and (not any((語.取欄(x, '不懂') for x in 原來))) else [組]
        if all((拿(f[0]).說每一個 for f in 事實們(組))) or (not 接基本行.中文題(句) and 配多少.讀(list(接基本行.基本行(句)))):
            原來 = _讀普通句(句, 讀者們)
            if 原來 and (not any((語.取欄(x, '不懂') for x in 原來))) and ({str(源[2]) for x in 原來 for 源 in _源們(x).values()} <= 概念層):
                return 原來
        if not (錯 := _不合(組, 句)):
            路由們.append({'句': 句, '誰吃': ['每'], '吃的字': [d['原字'] for d in 語.取欄(組, '用') if d['說'] == '每一個'], '也想吃': {}, '結果': '吃掉每、交棒、組回去'})
            return [組]
        路由們.append({'句': 句, '誰吃': [], '吃的字': [], '也想吃': {}, '結果': f'組不回去：{錯}'})
    return 原來 if 原來 is not None else _讀普通句(句, 讀者們)

def _讀普通句(句: str, 讀者們: list) -> list:
    共 = next((r for r in 讀者們 if getattr(r, '__name__', '') == '行成事實'), None)
    if 共 is None:
        return _各讀各的(句, 讀者們)
    if (合 := __import__('一共讀者').整句一起說(句)):
        return [合]
    舊, 先, 數位 = ([r for r in 讀者們 if r is not 共], _叫(共, 句), {d.位: d.字 for d in 數們(句)})
    數位.update((_字和位(d['原字'])[::-1] for d in 語.取欄(先 or [], '空') if d['缺'] == '數' and d['原字']))
    數位.update({位: 字 for 源 in _源們(先 or []).values() for _, 位, 字 in _文們(源) if 字.lower() == 'one'})
    吃, 想吃 = (_用到(先) & {*數位}, {})
    寫的事 = lambda 行們: {(f[0], p) for f in 事實們(行們) for 格, p, _ in _文們(_源們(行們)[f[1]]) if 格 == '物'}

    def 剩下的(讀):

        def 讀剩(句):
            行們 = list(讀(句))
            if (搶 := (_用到(行們) & 吃)):
                想吃[讀剩.__name__] = [數位[p] for p in sorted(搶)]
            重寫 = (事 := 寫的事(行們)) and 事 <= 寫的事(先)
            return [] if 搶 or 重寫 or 語.取欄(行們, '不懂') else 行們
        讀剩.__name__ = getattr(讀, '__name__', '讀者')
        return 讀剩

    def 記(結果: str, 行們們: list) -> list:
        誰 = lambda 們: sorted({str(源[2]) for 行們 in 們 for 源 in _源們(行們).values()})
        筆 = {'句': 句, '誰吃': 誰([先]) if 結果 == '共用先讀' else 誰(行們們), '吃的字': [數位[p] for p in sorted(吃)], '也想吃': dict(想吃), '結果': 結果}
        if 筆 not in 路由們:
            路由們.append(筆)
        return 行們們
    if not 先:
        return 記('共用沒讀，舊的讀', _各讀各的(句, 舊))
    if (不懂 := 語.取欄(先, '不懂')):
        if 不懂[0]['詞'] == importlib.import_module('概念.行成事實').漲價前買的:
            return 記('共用說不懂，舊的讀會讀錯', [先])
        return 記(f"共用說不懂（{不懂[0]['詞']}），舊的讀", _各讀各的(句, 舊))
    果 = _各讀各的(句, [lambda 句: 先, *map(剩下的, 舊)])
    if (漏 := [d['詞'] for 行們 in 果 for d in 語.取欄(行們, '不懂')]):
        return 記(f"共用吃了，剩下沒人讀（{'、'.join(漏)}），還給舊的", _各讀各的(句, 舊))
    return 記('共用先讀', 果)

def _各讀各的(句: str, 讀者們: list) -> list:
    數 = 數們(句)
    交 = [行們 for 讀 in 讀者們 if (行們 := _叫(讀, 句))]
    if (個數 := {d.字 for d in 數 if d.位 in _個數對得上(句, 數)}):
        交 = [行們 for 行們 in 交 if not all((語.種類(x) == '不懂' and x.split('｜')[2] in 個數 for x in 行們))]
    if len(交) > 1 and len((整 := [行們 for 行們 in 交 if (事 := 事實們(行們)) and all((拿(f[0]).整句歸我 for f in 事)) and ({d.位 for d in 數} <= _用到(行們))])) == 1:
        交 = [[*整[0], *(語.行('丟', '、'.join(sorted({str(x[2]) for x in _源們(行們).values()}) or ['不懂']) + ' 讀的', '整句由另一支讀完了', 指揮) for 行們 in 交 if 行們 is not 整[0])]]
    壞, 保底 = (_沒讀完(句, 數, 交), [])
    if 壞 and (補 := _叫(接基本行.再讀, 句)) and (not _沒讀完(句, 數, [補])):
        交, 壞 = ([補], [])
        補讀們.append(句)
    只說整個的 = not 壞 and 交 and all((f[0] in ('配', '整份', '份') for 行們 in 交 for f in 事實們(行們)))
    if (壞 or 只說整個的 or all((f[0] == '做' for 行們 in 交 for f in 事實們(行們)))) and (補 := _叫(_函式('概念.桶裡多少:讀'), 句)) and (not _沒讀完(句, 數, [補])) and (not 只說整個的 or 事實們(補)[0][0] in ('率', '裝載')):
        交, 壞 = ([補], [])
    沒帳 = 交 and all(({語.種類(x) for x in 行們} == {'用', '丟'} for 行們 in 交))
    if (名 := 字表()['沒人認才叫']) and (not 沒帳) and (壞 or not 交 or all((d.字.lower() == 'one' or d.值 is None for d in 數))):
        保底 = [行們 for 行們 in [_叫(_函式(名), 句)] if 行們 and 語.種類(行們[0]) != '不懂']
        if 壞 and 交 and 保底 and all((f[4] == '的' or 詞形.動詞原形(f[4].lower()) in 字表()['東西沒動的動作'] for f in 事實們(保底[0]))) and (not _沒讀完(句, 數, 交 + 保底)):
            壞 = []
    return [*保底, 壞] if 壞 else sorted(交, key=lambda 行們: min(_用到(行們), default=0)) + 保底
兩支都認 = '同一個數兩支讀者都認'

def _個數對得上(句: str, 數: list) -> dict:
    串 = [[]]
    for 前, d in zip([None, *數], 數):
        if 前 is not None and (not re.fullmatch(',? (?:and )?|, ', 句[前.位 + len(前.字):d.位])):
            串.append([])
        串[-1].append(d)
    出 = {}
    for 並 in (x for x in 串 if len(x) >= 3):
        對 = [d for d in 數 if d not in 並 and d.值 == str(len(並))]
        if len(對) == 1 and (m := re.match('\\S+(?: [a-z]+){1,2}?(?= (?:is|are|was|were|has|have|had|in)\\b|[,.;])| ?\\S+ [a-z]+', 句[對[0].位:])):
            前 = re.search('(?:\\b(?:over|on|for|during|in|of|from|the|these|those) )+$', 句[:對[0].位])
            出[對[0].位] = (前.start() if 前 else 對[0].位, 對[0].位 + m.end())
    return 出

def _沒讀完(句: str, 數: list, 交們: list) -> list:
    if (壞 := [x for 行們 in 交們 for x in 行們 if 語.種類(x) == '不懂']):
        return 壞
    位們 = {d.位 for d in 數}
    用 = [p for 行們 in 交們 for p in _用到(行們) & 位們]
    if len(用) != len(set(用)):
        return [語.行('不懂', '、'.join(sorted((_源們(行們)['1'][2] for 行們 in 交們))), 兩支都認, 句)]
    編 = {p + len(w) - len(w.split()[-1]) for 行們 in 交們 for 源 in _源們(行們).values() for _, p, w in _文們(源) if _有編號(w)}
    編 |= {_字和位(d['原字'])[1] for 行們 in 交們 for d in 語.取欄(行們, '用') if d['說'] in ('哪一個', '隨便一個', '再一次')}
    非數 = {d.位 for d in 數 if d.值 is None}
    編 |= {_字和位(d['原字'])[1] for 行們 in 交們 for d in 語.取欄(行們, '用') if d['說'] in ('地方、時候', '不算停著') and _字和位(d['原字'])[1] in 非數}
    編 |= {*_個數對得上(句, 數)}
    漏 = [d.字 for d in 數 if d.位 not in 用 and d.位 not in 編] or (_沒交代(句, 數, 交們) if 交們 else [])
    return [語.行('不懂', 指揮, '、'.join(漏), 句)] if 漏 else []

def _沒交代(句: str, 數: list, 交們: list) -> list:
    from 持有讀者 import 旁邊的
    表, 蓋, 名頭, 格位 = (字表(), set(), [], set())
    for 行們 in 交們:
        空位 = {_字和位(d['原字'])[1] for d in 語.取欄(行們, '空') if d['原字']}
        for 源 in _源們(行們).values():
            for 格, p, w in _文們(源):
                蓋 |= {*range(p, p + len(w))} - {p + m.start() for m in re.finditer('\\S+', w) if 格 != '依' and m.end() < len(w) and (m[0].lower() in 表['名字裡不能丟的字'])}
                if 格 != '依':
                    格位.add(p)
                    名頭 += [w.split()[0]] if w.strip() and (w[0].isupper() or ' ' not in w) and (not 旁邊的(w)) and (p not in 空位) and (格 != '值') and (格 not in 語.版本表()['照寫的格']) and (p not in {d.位 for d in 數}) else []
        for 字, p in (_字和位(d['原字']) for d in 語.取欄(行們, '用')):
            蓋 |= {p + m.start() for m in re.finditer('\\S+', 字) if 字 == m[0] or m[0].lower() not in 表['不能當作看過就好的字']}
    if (錯 := [w for w in 名頭 if w.lower() in 表['不當名字的字']]):
        return 錯
    數位, 個數 = ({i for d in 數 for i in range(d.位, d.位 + len(d.字))}, _個數對得上(句, 數))
    蓋 |= {i for 起, 迄 in 個數.values() for i in range(起, 迄)}
    哪刻 = {_字和位(d['原字'])[1] for 行們 in 交們 for d in 語.取欄(行們, '用') if d['說'] == '哪一刻'}
    沒寫 = [f'{d.字} {m[1]}' for d in 數 if d.值 not in (None, 'x') and d.位 not in 格位 and (d.位 not in 個數) and (d.位 not in 哪刻) and (m := re.match(f"[ -]?({'|'.join(表['時間的字'])})\\b", 句[d.位 + len(d.字):]))]
    return 沒寫 or [m[0] for m in re.finditer("[A-Za-z]+(?:[-'][A-Za-z]+)*", 句) if m.start() not in 蓋 | 數位 and m[0].lower() not in 表['虛字']]

def _當名詞(t) -> bool:
    前 = t.doc[t.i - 1] if t.i else None
    後 = t.doc[t.i + 1] if t.i + 1 < len(t.doc) else None
    return t.pos_ == 'ADJ' and 前 is not None and (前.pos_ == 'DET') and (後 is None or 後.pos_ in ('CCONJ', 'PUNCT'))

def _寫的名字(交們: list) -> list:
    出 = []
    for 交 in 交們:
        空位 = {_字和位(d['原字'])[1] for d in 語.取欄(交, '空') if d['原字']}
        源們 = _源們(交)
        for f in (x for x in _積木(交, 留引=True) if x[0] not in ('源', '早於')):
            格 = [x for x in f[3:] if not 是性質(x)]
            主格 = next((x for x in 格 if x != '外'), 格[0])
            出 += [(p, w, f'"{w}"' == 主格) for 名, p, w in _文們(源們[f[1]]) if f'"{w}"' in 攤(格) and p not in 空位 and (名 not in 語.版本表()['照寫的格'])]
    return sorted(set(出))

def _稱呼是誰(句: str, 帳) -> dict:
    人們, 出 = ([x for x in 帳.提過.values() if x.類 == '人' and x.字[0].isupper()], {})
    if len(人們) == 2:
        for 我, 主 in (人們, 人們[::-1]):
            if 我.稱 and 我.稱 != 主.稱 and (m := re.search(f"\\b([Hh]is|[Hh]er|{re.escape(主.字)}'s) {re.escape(我.稱)}\\b(?! [A-Z])", 句)) and (not re.search(f'\\b{re.escape(我.字)}\\b', 句)):
                性 = 補空格._性別(主.字)
                if m[1] not in ('his', 'His', 'her', 'Her') or 性 in (None, {'his': 'm', 'her': 'f'}[m[1].lower()]):
                    出[我.稱] = 我
    return 出

def _剖東西(句: str, 名們, 數位: set):
    import 骨架
    import 換成問的單位
    from 基本 import 先綁, 多義的
    from 答案單位 import 只寫複數
    from 基本.共用 import 主型
    from 基本.剖 import 剖, 是助當名
    文 = 骨架._剖(re.sub('\\bx\\b', '7', 句))
    if 先綁.合起來的名詞(文) or 先綁.被當成名詞的動詞(文) or (not any((t.pos_ in ('VERB', 'AUX') for t in 文))) or any((t.text == 'can' and t.pos_ == 'AUX' and (文[t.i + 1:t.i + 2].text == 'of') for t in 文)):
        文 = 剖(句)
    全名 = {}
    for t in 文:
        寫全 = t.text.lower() not in 字表()['一群的字'] and any((p <= t.idx and w[t.idx - p:].startswith(f'{t.text} of ') for p, w, *_ in 名們))
        if t.pos_ == 'NOUN' and t.idx not in 數位 and (寫全 or any((c.i < t.i and c.idx in 數位 for c in t.children))):
            for of in (c for c in t.children if c.text == 'of'):
                if (受 := next((c for c in of.children if c.dep_ == 'pobj' and (c.pos_ == 'NOUN' or (c.pos_ == 'PROPN' and c.text.islower())) and (not any((k.pos_ in ('DET', 'PRON', 'NUM') for k in c.children)))), None)):
                    到 = next((p + len(w) for p, w, *_ in 名們 if p <= t.idx < 受.idx and 受.idx >= p + len(w) > of.idx + 2), None)
                    if 到 and (裡 := [c for c in 受.children if c.dep_ == 'compound' and c.idx < 到]):
                        全名[受.i], 受 = (None, 裡[-1])
                    全名[t.i], 全名[受.i] = (受, None)
        if t.text.lower() in 字表()['一群的字'] and t.i not in 全名 and any((p.dep_ == 'pobj' and p.pos_ == 'NOUN' for c in t.children if c.text == 'of' for p in c.children)):
            全名[t.i] = None
    from 基本.名詞的 import 是專名
    專 = {t.i for t in 文 if 是專名(t) or (t.i == 0 and t.pos_ == 'NOUN' and t.text.istitle() and (補空格.是人名(t.text) or 接基本行.叫名字的人(句, t.idx, t.text))) or 是助當名(t)}

    def 在(p, 名):
        return 名[0] <= p < 名[0] + len(名[1])
    for t in 文:
        if t.i in 全名 and 全名[t.i] is None:
            continue
        if t.text == '$':
            字, 位, 類, 我 = (字表()['一樣的字']['$'], t.idx, '錢', None)
        elif (t.pos_ in ('NOUN', 'PROPN') or _當名詞(t) or t.i in 專) and t.dep_ != 'compound' and (t.idx not in 數位) and (t.text.lower() not in 字表()['不算東西的字']):
            前 = [c for c in t.children if c.i < t.i and c.idx not in 數位 and (c.dep_ in ('compound', 'amod') and c.text.lower() not in 字表()['不算名字的形容詞'] or (c.text.lower() == 'this' and 主型(t) == '時間'))]
            我 = next((n for n in 名們 if 在(t.idx, n)), None)
            if 我 and ' of ' not in 我[1] and t.text.islower() and (t.idx + len(t.text) < 我[0] + len(我[1])) and (詞形.單(t.text) == t.text) and (詞形.單((末 := 我[1].split()[-1].lower())) != 末):
                continue
            if not 我 and any((在(c.idx, n) for c in 前 for n in 名們)):
                continue
            if 我 and (not 前) and t.i and (t.doc[t.i - 1].idx == 我[0]) and (我[1] == f'{t.doc[t.i - 1].text} {t.text}') and (t.doc[t.i - 1].pos_ not in ('DET', 'PRON', 'NUM')) and (我[1].split()[0].lower() not in 字表()['不算名字的形容詞']):
                前 = [t.doc[t.i - 1]]
            前 = [c for c in 前 if not any((n[:2] != (我 or ())[:2] and 在(c.idx, n) for n in 名們))]
            頭 = t.text if t.i in 專 else 骨架._原形(t)
            if '_' in 頭:
                頭 = 詞形.幹(t.text.lower()) or t.text.lower()
            量起 = [c for c in 前 if c.i and t.doc[c.i - 1].like_num and 換成問的單位.單和質(c.text)[0]]
            前 = [c for c in 前 if c not in 量起 and (not any((c.i < 量.i for 量 in 量起)))]
            if (受 := 全名.get(t.i)):
                頭 = 換成問的單位.單和質(f'{t.text} of x')[0] or 頭
            頭 = 字表()['一樣的字'].get(頭, 頭)
            字, 位 = (' '.join([c.text if t.pos_ == 'PROPN' else c.text.lower() for c in 前] + [頭]), min([c.idx for c in 前] + [t.idx]))
            if (受 := 全名.get(t.i)):
                修 = [c.text.lower() for c in 受.children if c.i < 受.i and c.dep_ in ('compound', 'amod')]
                字 = ' '.join([字, 'of', *修, 骨架._原形(受)])
            成 = '人' if 是助當名(t) else 接基本行.挑成(句, t.idx, t.text) if t.i in 專 else ''
            是人 = 成 == '人'
            if 成 == '時間' and '人' in 多義的.候選(t.text):
                字 += ' 時候'
            if 是人 and 我 and 我[1].endswith(t.text):
                位, 字 = 我[:2]
            類 = '人' if 是人 else 接基本行.登記()['型別對大類']['地方'] if 成 == '地方' else _大類(字.split(' of ')[0], t.text, t.dep_ in ('nsubj', 'nsubjpass', 'dative'), t.i in 專)
        else:
            continue
        主 = next((c for c in t.head.children if c.dep_ == 'nsubj'), None) if t.dep_ == 'attr' and 類 == '人' else None
        if 主 is not None and any((c.dep_ == 'conj' for c in 主.children)):
            continue
        yield 接基本行.東西(字, 類, 位, t.i not in 專 and ((詞形.幹(t.text.lower()) or t.text.lower()) != t.text.lower() or 只寫複數(t.text)), '', 主.text if 主 is not None else '', 我)

def _手上有的(帳) -> set:
    return {h for f in 帳.事實 for 主, _ in _帳格(f) for h in 帳.可能是(主) if h in 帳.提過}

def _說那一群(句: str, 交們: list, 行們: list, 已有: int):
    帳, 出, 加, 位們 = (指揮帳(行們), [], [], set())
    手上 = _手上有的(帳)
    說到 = 手上 | {h for f in 帳.事實 if f[0] != '早於' for h in 帳.可能是(str(f[3])) if h in 帳.提過}
    for 交 in 交們:
        內 = len(語.取欄(交, '空'))
        有 = 說到 if all((拿(f[0]).分單複 for f in _積木(交) if f[0] not in ('源', '早於'))) else 手上
        for p, w, 主 in _寫的名字([交]):
            末 = w.split()[-1].lower()
            認 = 同名.認(句, p, w, '', 詞形.幹(末) not in ('', None, 末), 帳, 主, 有)
            if 認 and 認[0] == '群':
                內 += 1
                交 = [x.replace(f'"{w}"', f'空{內}', 1) if 語.種類(x) == '事實' and (not x.startswith('(源')) else x for x in 交]
                交.append(語.行('空', f'空{內}', '誰或什麼', f'{w}@{p}', 指揮))
                加.append(語.行('填', f"空{已有 + sum((len(語.取欄(y, '空')) for y in 出)) + 內}", '+'.join(認[1]), '同名的這幾個', '+'.join(認[1]), 指揮))
                位們.add(p)
        出.append(交)
    return (出, 加, 位們)

def _講有幾個的(交們: list) -> set:
    return {p for 交 in 交們 for f in _積木(交, 留引=True) if f[0] == '量' and f[5] != 'x' for 名, p, w in _文們(_源們(交)[f[1]]) if f'"{w}"' == f[3]}

def _說每一個的(交們: list) -> set:
    return {p for 交 in 交們 for f in _積木(交, 留引=True) if 拿(f[0]).說每一個 for 名, p, w in _文們(_源們(交)[f[1]]) if f'"{w}"' in 攤(f[3:])}

def _按期付的() -> list:
    from 概念.價錢 import 字表 as 價錢字表
    return 價錢字表()['按期付的']

def 提到(句: str, 行們, 名們=(), 基=(), 略=(), 有幾個=(), 通稱們=(), 抄的=()) -> str:
    from 持有讀者 import 旁邊的
    帳, 表, 出 = (指揮帳(行們), 語.版本表()['運算大類'], [])
    舊 = {x.字.lower(): x for x in 帳.提過.values()}
    數位 = {i for d in 數們(句) for i in range(d.位, d.位 + len(d.字)) if d.字 != '$'}
    稱們 = _稱呼是誰(句, 帳)
    有的 = _手上有的(帳)

    def 新號(字, 類, 位, 開頭):
        頭 = 開頭 or (接基本行.開頭(類) if 基 else 表[類])
        n = 1 + len({x.號 for x in 舊.values() if re.fullmatch(re.escape(頭) + '[A-Z]+', x.號)})
        while any((x.號 == 頭 + _第幾個(n) for x in 舊.values())):
            n += 1
        return 提(頭 + _第幾個(n), 類 or '未定', 字, 位)

    def 記(字, 類, 位, 多, 開頭=''):
        if not 字.strip():
            return
        if (編 := re.match('[A-Z][a-z]+ [A-Z](?=\\.(?:\\s|$))', 句[位:])) and 字.lower() == 編[0].lower() + '.':
            字 = 編[0]
        if any((p <= 位 < p + 20 and (not 句[p:位].strip(' abcdefghijklmnopqrstuvwxyz-')) and (' ' not in 句[p:位].strip()) for p in 略)):
            return
        if 類 == '容器' and (not 多) and 字.lower().startswith('empty ') and (not any((x.字.lower().split()[-1] == 字.lower().split()[-1] for x in 舊.values()))):
            字, 位 = (字[6:], 位 + 6)
        if (認 := 同名.認(句, 位, 字, 類, 多, 帳, 位 in 有幾個, 有的, 基 or 接基本行.誰是誰(str(句)), 位 in 通稱們, 抄的 if 字.split()[-1].lower() in 抄的 else ())):
            if 認[0] == '不清' and any((p <= 位 < p + len(w) for p, w, _ in 名們)):
                raise 認不得(認[1])
            if 認[0] == '同':
                出.append((f'{認[1].號}={認[1].類}={認[1].字}@{位}', 位))
                return
            if 認[0] == '新':
                字 = 認[1]
        if not 多 and ' ' not in 字 and (們 := [q for x, q in 出 if x.split('=')[2].split('@')[0].split()[-1] == 字]) and 同名.換了主人(句, 們, 位):
            字 = 同名.叫(同名.底名(字), len({x.字 for x in 舊.values() if not x.多 and 同名.底名(x.字) == 同名.底名(字)} | {x.split('=')[2].split('@')[0] for x, q in 出 if q in 們}) + 1)
        if 類 == '人' and 字[0].isupper() and 出 and (m := re.fullmatch('(.+?)=人=([a-z]+(?: [a-z]+)*)@(\\d+)', 出[-1][0])) and (int(m[3]) + len(m[2]) + 1 == 位):
            我 = 舊.get(字.lower()) or (舊[m[2]] if 舊[m[2]].字 == m[2] else 新號(字, 類, 位, 開頭))
            舊[字.lower()] = 我._replace(字=字)
            舊.pop(m[2])
            出[-1] = (f'{我.號}=人={m[2]}@{m[3]}', 出[-1][1])
        if 字 in 稱們:
            有 = 稱們[字]
        elif not (有 := (舊.get(字.lower()) or (舊.get('people') if 字.lower() == 'person' and 位 in 通稱們 else None) or (舊.get(' '.join([*字.lower().split()[:-1], 詞形.幹(字.lower().split()[-1]) or ''])) if 類 != '人' and 字.isascii() else None))):
            有 = 舊[字.lower()] = 新號(字, 類, 位, 開頭)
        出.append((f"{有.號}={有.類}={有.字}{('·多' if 多 else '')}@{位}", 位))
    沒對上 = list(名們)
    for x in 接基本行.東西們(句, 基, 名們, 數位) if 基 else _剖東西(句, 名們, 數位):
        沒對上 = [n for n in 沒對上 if n != x.名]
        if x.名 and "'s " in x.名[1] and (x.字.split()[-1] in _按期付的()) and x.名[1].split()[-1].lower().startswith(x.字.split()[-1]):
            x = x._replace(字=' '.join([*x.名[1].split()[:-1], x.字.split()[-1]]), 位=x.名[0])
        if (整名 := re.match('([A-Za-z]+) (?:[A-Z]|\\d+)\\b', 句[x.位:])) and 整名[0].lower() in 舊 and (整名[1].lower() == x.字.lower()):
            x = x._replace(字=舊[整名[0].lower()].字)
        if 字義.沒有人(x.字):
            continue
        if re.fullmatch('[A-Z]\\.?', x.字) and (整 := next(((p, w) for p, w, _ in 名們 if p < x.位 < p + len(w) and _有編號(w) and (w.lower() in 舊)), None)):
            if not any((q == 整[0] for _, q in 出)):
                記(整[1], 舊[整[1].lower()].類, 整[0], False)
            continue
        if (編 := next((w for p, w, _ in 名們 if p == x.位 and _有編號(w) and (w.split()[0].lower() == x.字.lower().split()[0])), None)):
            記(編, x.類, x.位, False, x.開頭)
            continue
        if (旁 := next(((p, 介) for p, w, _ in 名們 if p < x.位 < p + len(w) <= x.位 + len(x.字) + 2 and (介 := 旁邊的(w))), None)):
            記(f'{旁[1]} {x.字}', x.類, 旁[0], x.多, x.開頭)
            continue
        if x.字.lower() not in 舊 and x.就是 and 舊.get(x.就是.lower()):
            舊[x.字.lower()] = 舊[x.就是.lower()]._replace(字=x.字)
        記(x.字, '容器' if x.類 == '人' and _是裝東西的(句, x.字, x.位) else x.類, x.位, x.多, x.開頭)
    for p, w, _ in 名們:
        if "'s " in w and w.split()[-1].lower() in _按期付的() and (not any((f'={w}@{p}' in x or f'={w}·多@{p}' in x for x, _ in 出))):
            記(w, '未定', p, False)
    for p, w, 主位 in 沒對上:
        *前, 末 = w.split()
        if any((p <= q < p + len(w) for _, q in 出)) or (末.lower() != 'times' and 末.lower() in {'$', *字表()['不算東西的字'], *字表()['代名詞']}) or p in {i for d in 數們(句) for i in range(d.位, d.位 + len(d.字)) if d.字 != '$' and d.值 is not None}:
            continue
        是人 = 末[0].isupper() and (接基本行.挑成(句, p + len(w) - len(末), 末) == '人' or 接基本行.叫名字的人(句, p + len(w) - len(末), 末))
        專名 = 是人 or (末[0].isupper() and (p > 0 or 補空格.是人名(末)))
        原 = 末 if 專名 else 詞形.幹(末.lower()) or 末.lower()
        原 = 字表()['一樣的字'].get(原, 原)
        記(' '.join([*(x if 專名 else x.lower() for x in 前), 原]), '人' if 是人 else _大類(原, 末, 主位, 專名), p, not 專名 and 原 != 末.lower())
    return 語.行('句', 帳.句號 + 1, '、'.join((x for x, _ in sorted(出, key=lambda x: x[1]))))

def _是裝東西的(句: str, 字: str, 位: int) -> bool:
    if not 字.islower() or not 裝東西的意思(字):
        return False
    import 換成問的單位
    if (m := re.search('\\b(in|into|from|inside|out of|of) (?:an?|the|his|her|their|this|that) (?:[a-z]+ )?$', 句[:位])):
        import 文法部件
        拿的 = re.findall('[a-z]+', 句[:m.start()].lower())
        return m[1] not in ('from', 'of') or any((w == 'water' or 換成問的單位.單和質(f'{w} of water')[0] or '飲料' in 文法部件.型別(w) for w in 拿的))
    m = re.match(f'{re.escape(字)}s? (?:has|had|have|holds|held|contains|contained) [\\d./ ]+ ?([a-z]+) of ', 句[位:])
    return bool(m and 換成問的單位.單和質(f'{m[1]} of water')[0])

@functools.lru_cache(None)
def 裝東西的意思(字: str) -> bool:
    from 詞網帳 import wn
    return any((x.name() == 'container.n.01' for 義 in wn.synsets(字, 'n') for p in 義.hypernym_paths() for x in p))

def _第幾個(n: int) -> str:
    出 = ''
    while n:
        n, r = divmod(n - 1, 26)
        出 = chr(65 + r) + 出
    return 出

class 認不得(ValueError):
    pass

def _認名字(句: str, 位: int, 字: str, 提到們: list) -> str:

    def 重疊(x):
        長 = 1 if 句[x.位] == '$' else len(x.字)
        return min(位 + len(字), x.位 + 長) - max(位, x.位)
    中 = sorted((x for x in 提到們 if 重疊(x) > 0), key=重疊)
    if not 中:
        raise 認不得(f'不認得這個名字：{字}')
    if (做 := re.match('(?:[a-z-]+ )*?[a-z]+(?= [a-z]+ing )', 字)) and (前面的 := [x for x in 中 if x.位 < 位 + 做.end()]):
        return 前面的[-1].號
    頭 = 位 + 字.rfind("'s ") + 3 if "'s " in 字 else 0
    return next((x.號 for x in reversed(中) if 頭 and x.位 >= 頭), 中[-1].號)

def _先後(件們: list, 早: list) -> list:
    出 = list(件們)
    for 前, 後 in 早 * len(早):
        if 出.index(前) > 出.index(後):
            出.remove(前)
            出.insert(出.index(後), 前)
    return 出

def _組一句(句: str, 交們: list, 行們: list, 同句=0, 抄的=()) -> list:
    壞 = [x for 交 in 交們 for x in 交 if 語.種類(交[0]) == '不懂']
    交們 = [交 for 交 in 交們 if 語.種類(交[0]) != '不懂']
    基 = 接基本行.基本行(str(句)) if 接基本行.照基本行(str(句)) else ()
    交們, 群行, 群位 = _說那一群(句, 交們, 行們, max((int(d['代號'][1:]) for d in 語.取欄(行們, '空')), default=0))
    出 = [提到(句, 行們, _寫的名字(交們), 基, 群位, _講有幾個的(交們), (通稱 := _說每一個的(交們)), 抄的)]
    出 += 接基本行.卡們(出[0], 基, 指揮帳(行們).提過, 指揮) if 基 else []
    出 += 同名.歸行(句, 出[0], 基 or 接基本行.誰是誰(str(句)), 指揮帳(行們), 指揮, {_字和位(d['原字'])[1] for 交 in 交們 for d in 語.取欄(交, '用') if d['說'] == '哪一個'}, 通稱)
    if not 交們:
        return 出 + 壞 if 壞 or _背景(句, 出) else 出 + [語.行('不懂', 指揮, 無關, 句)]
    帳 = 指揮帳([*行們, *出])
    本句 = 帳.提到們[0][1]
    已有 = max((int(d['代號'][1:]) for d in 語.取欄(行們, '空')), default=0)
    事們, 空行, 早, 源們, 依據, 編 = ({}, [], [], {}, [], 0)
    for 交 in 交們:
        移件, 移空 = (編, 已有 + len(空行))

        def 空換(x, 移=移空):
            return re.sub('空(\\d+)', lambda m: f'空{int(m[1]) + 移}', x)
        空行 += [空換(x) for x in 交 if 語.種類(x) == '空']
        依據 += [空換(x) for x in 交 if 語.種類(x) in 語.版本表()['只當依據的行']]
        源 = _源們(交)
        for f in (x for x in _積木(交, 留引=True) if x[0] != '源'):
            件 = 編 = int(f[1]) + 移件
            if f[0] == '早於':
                早.append((件, *(int(x) + 移件 for x in f[3:])))
                continue
            格們 = [x for x in f[3:] if not 是性質(x)]
            try:
                名 = {}
                for 格, p, w in _文們(源[f[1]]):
                    if f'"{w}"' in 攤(格們):
                        號 = f'"{w}"' if 格 in 語.版本表()['照寫的格'] else _認名字(句, p, w, 本句)
                        if 名.setdefault(f'"{w}"', {}).setdefault(格, 號) != 號 and 格 != '依':
                            raise 認不得(f'{w} 在「{格}」寫了兩個，分不出哪個是哪個')
            except 認不得 as e:
                if 拿(f[0]).不進帳:
                    依據.append(語.行('丟', ' '.join([f[0], *(w for _, _, w in _文們(源[f[1]]))]), f'不進帳，{e}', 指揮))
                    continue
                raise

            def 認(x, 格='', 名=名):
                if 是性質(x) or isinstance(x, list):
                    return x if 是性質(x) else [認(y, 格) for y in x]
                if x not in 名:
                    return 空換(x)
                if 格 not in 名[x] and len({*名[x].values()}) > 1:
                    raise 認不得(f'{x} 有兩個，哪一格是哪一個對不起來')
                return 名[x].get(格) or next(iter(名[x].values()))
            格名 = iter(語.版本表()['詞'][f[0]]['參'])
            事們[件] = (f[0], f[2], [x if 是性質(x) else 認(x, next(格名, '')) for x in f[3:]])
            源們[件] = 源[f[1]]
            if (換 := 拿(f[0]).其實是(事們[件][2], 源們[件], 本句, 事實們(行們))):
                事們[件], 源們[件] = ((換[0], f[2], 換[1]), 換[2])
    t, 時 = (帳.t, {})
    位 = {件: min([p for 格, p, _ in _文們(源) if 格 == '值'] or [p for _, p, _ in _文們(源)] or [0]) for 件, 源 in 源們.items()}
    for 件 in _先後(sorted(事們, key=位.get), [x[1:] for x in 早]):
        種, 說 = (拿(事們[件][0]), 事們[件][1])
        t += 種.發生(事們[件][2])
        時[件] = 0 if 說 == '起初' and (not 種.發生(事們[件][2])) else t
    for 件, (種, 說, 參) in 事們.items():
        號, 說 = (f'S{帳.句號}.{件}', '_' if 說 == '沒說' else 說)
        文 = [f'(文 {格}@{p} "{w}")' for 格, p, w in _文們(源們[件])]
        出 += [_組([種, 號, f't{時[件]}', *拿(種).定時刻(參, 時[件])]), f"(源 {號} {源們[件][2]} 句{帳.句號} {源們[件][4]} {說} {' '.join(文)})"]
    出 += _在哪做的(句, 事們, 源們, 帳.句號)
    出 += [f'(早於 S{帳.句號}.{件} t{時[前]} S{帳.句號}.{前} S{帳.句號}.{後})' for 件, 前, 後 in 早]
    用過 = set(re.findall('空\\d+', ' '.join((x for x in 出 if 語.種類(x) == '事實'))))
    出 = _補空格(句, 出 + [x for x in 空行 if 語.取欄([x], '空')[0]['代號'] in 用過] + 群行 + 依據, 行們, 同句, 抄的) + 壞
    if any((not 拿(種).不進帳 for 種, *_ in 事們.values())) or any((x[4] in ('沒做', '停過') for x in _源們(出).values())) or 語.種類(出[-1]) == '不懂' or _只講人(句, 出, 行們) or _只變快慢(事們):
        return 出
    return 出 + [語.行('不懂', 指揮, 無關, 句)]

def _在哪做的(句: str, 事們: dict, 源們: dict, 句號: int) -> list:
    if not 接基本行.部件們():
        return []
    行 = 接基本行.基本行(str(句))
    from 詞網帳 import wn
    辦的 = lambda d: any((h.name() == 'event.n.01' for x in wn.synsets(d['原形'].lower(), 'n') if x.name().split('.')[0] == d['原形'].lower() for h in x.closure(lambda y: y.hypernyms())))
    詞, 角 = ({d['號']: d for d in 語.取欄(行, '詞') if d['型別'] not in ('時間', '人', '度量', '錢') or (d['型別'] == '時間' and 辦的(d)) or (d['型別'] == '人' and d['原字'].islower())}, 語.取欄(行, '角'))
    詞 |= {d['號']: d for d in 語.取欄(行, '字') if any((r['誰'] == d['號'] and r['角色'] == '處' and (r['依據'].lower() in ('at', 'in')) for r in 角))}
    動們, 修, 出, 沒 = ({}, {}, [], {d['號'] for d in 語.取欄(行, '沒讀')})
    沒讀位 = {int(d['位']) for d in 語.取欄(行, '字') if d['號'] in 沒 and d['位']}
    for d in 語.取欄(行, '動'):
        動們.setdefault(d['原形'].lower(), []).append(d['號'])
    for d in 語.取欄(行, '修'):
        修.setdefault(d['號'], []).append(d['修'].lower())
    from 常識.地方的服務 import 服務
    詞 |= {d['號']: d for d in 語.取欄(行, '詞') if d['型別'] == '度量' and d['號'] in 修 and 服務(' '.join([*修[d['號']], d['原形'].lower()]), '')}
    for 件, 源 in 源們.items():
        動 = 拿(事們[件][0]).哪個動作(事們[件][2], str(源[4]))
        號們 = 動們.get('have' if 動 == '持有' else 詞形.動詞原形(動.lower()) or 動.lower(), ())
        if len(號們) != 1:
            幾 = {d['跟']: d['值'] for d in 語.取欄(行, '數') if d['怎麼跟'] == '幾個'}
            號們 = [h for h in 號們 if any((r['號'] == h and r['角色'] == '受' and (幾.get(r['誰']) in map(str, 事們[件][2])) for r in 角))]
            同們 = [x for x in 源們 if 事們[x][2] == 事們[件][2] and 源們[x][4] == 源[4]]
            號們 = [號們[同們.index(件)]] if len(號們) == len(同們) else 號們
        if len(號們) != 1:
            continue
        受 = {r['誰'] for r in 角 if r['號'] == 號們[0] and r['角色'] == '受'}
        for h in dict.fromkeys((r['誰'] for r in 角 if r['號'] == 號們[0] and r['角色'] == '價' and (r['誰'] in 詞))):
            出.append(語.行('歸', f'S{句號}.{件}', '什麼價', ' '.join([*修.get(h, []), 詞[h]['原形'].lower()]), f"{詞[h]['原字']}@{詞[h]['位']}", 指揮))
        for h in dict.fromkeys((r['誰'] for r in 角 if r['號'] in {號們[0], *受} and r['角色'] == '處' and (r['誰'] in 詞))):
            if int(詞[h]['位']) + len(詞[h]['原字']) + 1 in 沒讀位:
                continue
            出.append(語.行('歸', f'S{句號}.{件}', '在哪', ' '.join([*修.get(h, []), 詞[h]['原形'].lower()]), f"{詞[h]['原字']}@{詞[h]['位']}", 指揮))
        for h in dict.fromkeys((r['誰'] for r in 角 if r['號'] in {號們[0], *受} and r['誰'] in 詞 and (r['角色'] in ('到', '為') and r['依據'].lower() == 'for' or (r['依據'].lower() == 'on' and 源[4] == 'spend' and (詞[r['誰']]['型別'] not in ('時間', '地方')))))):
            出.append(語.行('歸', f'S{句號}.{件}', '為了', ' '.join([*修.get(h, []), 詞[h]['原形'].lower()]), f"{詞[h]['原字']}@{詞[h]['位']}", 指揮))
        動卡 = {d['號']: d for d in 語.取欄(行, '動')}
        為做 = [r['號'] for r in 角 if r['角色'] == '主' and r['依據'] == f"跟 {動卡[號們[0]]['原字']} 同一個" and (動卡.get(r['號'], {}).get('情形') == '不知道') and 句[:int(動卡[r['號']]['位'])].lower().endswith(' to ')]
        for h in dict.fromkeys((r['誰'] for r in 角 if len(為做) == 1 and r['號'] == 為做[0] and (r['角色'] == '受') and (r['誰'] in 詞))):
            出.append(語.行('歸', f'S{句號}.{件}', '為了', ' '.join([*修.get(h, []), 詞[h]['原形'].lower()]), f"{詞[h]['原字']}@{詞[h]['位']}", 指揮))
    字位 = lambda 源, 格: next((位 for 名, 位, _ in _文們(源) if 名 == 格), None)
    在格 = lambda h, 位: 位 is not None and h in 全詞 and (位 <= int(全詞[h]['位']) < 位 + 格長[位])
    from 基本.查 import 動作類
    全詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    for 件, 源 in 源們.items():
        if 事們[件][0] != '率' or not str(源[4]).startswith('每一個'):
            continue
        格長 = {位: len(字) for _, 位, 字 in _文們(源)}
        誰做 = {r['號'] for r in 角 if r['角色'] == '主' and 在格(r['誰'], 字位(源, '底'))} & {r['號'] for r in 角 if r['角色'] == '受' and 在格(r['誰'], 字位(源, '物'))}
        做的 = [d for d in 語.取欄(行, '動') if d['號'] in 誰做 and 動作類(d['原形']) not in ('有', '是', '不明', None)]
        if len(做的) == 1:
            出.append(語.行('歸', f'S{句號}.{件}', '怎麼來', 做的[0]['原形'].lower(), f"{做的[0]['原字']}@{做的[0]['位']}", 指揮))
    from 持有讀者 import 旁邊的
    有的, 動 = ([件 for 件 in 源們 if 事們[件][0] == '量' and 源們[件][4] == '持有'], 語.取欄(行, '動'))
    處們 = [r['誰'] for r in 角 if len(動) == 1 and r['號'] == 動[0]['號'] and (r['角色'] == '處') and (not 旁邊的(f"{r['依據']} the x"))]
    if len(有的) == len(事們) == 1 and len(處們) == 1 and (處們[0] in 詞) and any((r['角色'] == '主' for r in 角)):
        h = 處們[0]
        出.append(語.行('歸', f'S{句號}.{有的[0]}', '收在', ' '.join([*修.get(h, []), 詞[h]['原形'].lower()]), f"{詞[h]['原字']}@{詞[h]['位']}", 指揮))
    return 出

def _同一個主詞(空: dict, 行們: list, 帳, 同句: int) -> tuple:
    字 = 空['原字'].rpartition('@')[0].lower()
    起 = next((i for i, x in enumerate(行們) if 語.種類(x) == '句' and 語.取欄([x], '句')[0]['號'] == str(帳.句號 - 同句)), len(行們))
    前 = [d for d in 語.取欄(行們[起:], '空') if d['缺'] == '人' and d['原字'].rpartition('@')[0].lower() == 字 and (d['代號'] in 帳.填)]
    人 = {帳.填[d['代號']] for d in 前}
    return (人.pop(), '同一句前半的主詞') if len(人) == 1 else ()

def _補空格(句: str, 新: list, 行們: list, 同句=0, 抄的=()) -> list:
    新 = list(新)
    旁記 = {x for f in 事實們(新) if 拿(f[0]).不進帳 for x in 攤(f[3:])}
    那處 = {f[3] for f in 事實們(新) if f[0] == '量'}
    空們 = sorted(語.取欄(新, '空'), key=lambda d: (d['代號'] not in 旁記, not (d['原字'] and d['代號'] in 那處 and (d['缺'] != '人')), 補的順序.index(d['缺']), not d['原字']))
    for 空 in 空們:
        帳, 代 = (指揮帳([*行們, *新]), 空['代號'])
        if 代 in 帳.填:
            continue
        f, 旁 = next(((f, 旁) for f in 帳.事實 if (旁 := 拿(f[0]).旁邊的人(f[3:], 代)) is not None))
        if 空['缺'] == '人' and 空['原字'].split('@')[0].lower() in 字表()['指前面那些']:
            前 = [g for g in 帳.事實 if g[1].startswith(f'S{帳.句號 - 1}.')]
            if len(前) != 1 or 前[0][0] != '量':
                return 新 + [語.行('不懂', 指揮, f"{空['原字'].split('@')[0]} 指前面哪個數，說不清", 句)]
            新.append(語.行('填', 代, 前[0][3], '前一句說的那一筆', '', 指揮))
            continue
        if 空['缺'] == '人' and 同句 and (空['原字'].rpartition('@')[2] == '0') and (空['原字'].rpartition('@')[0].lower() in 抄的) and (他 := _同一個主詞(空, 行們, 帳, 同句)):
            新 = _定下(新, 代, [他], 句)
            continue
        定 = 拿(f[0]).補(空, f, 看(帳, _源們([*行們, *新]), 句, 空們, 行們, 同句=同句))
        if isinstance(定, tuple) and (not 定[0]):
            return 新 + [語.行('不懂', 指揮, _沒說 + 定[1] if isinstance(定[1], 題目沒說) else 定[1], 句)]
        if isinstance(定, tuple):
            新.append(語.行('填', 代, *定, '', 指揮))
            continue
        if 定:
            for 代, 候 in 定.items():
                新 = _定下(新, 代, 候, 句)
            continue
        if 空['缺'] == '數':
            新.append(語.行('填', 代, f"k{1 + sum((x.startswith('k') for x in 帳.填.values()))}", '沒寫多少，設成未知數', '', 指揮))
            continue
        位 = 空['原字'].rpartition('@')[2]
        提到們 = [(帳.句號, [x for x in 帳.提到們[0][1] if not 位 or x.位 < int(位)]), *帳.提到們[1:]]
        if 空['缺'] == '人' and 位 and (len((幾人 := sorted((x.號 for x in 帳.提到們[0][1] if int(位) <= x.位 < int(位) + len(空['原字'].rpartition('@')[0]))))) > 1):
            新.append(_填或未定(代, [('+'.join(幾人), '句裡寫的這幾個人')], 句))
            continue
        if 空['缺'] == '人' and (空['原字'].split('@')[0].lower() in ('it', 'its') or 字表()['代名詞'].get(空['原字'].split('@')[0], {}).get('指地方')) and (有的 := {h for g in 帳.事實 if g[1] != f[1] for p in [*(p for p, _ in _帳格(g)), *([g[3]] if ['性質', '上限'] in g else []), *([g[5]] if g[0] == '移轉' and f[0] == '量' and (g[5] in 帳.提過) and (帳.提過[g[5]].類 == '容器') else [])] for h in 帳.可能是(p)}):
            空 = {**空, '缺': '誰或什麼'}
            候 = [c for c in 補空格.找人(提到們, [帳.填.get(x, x) for x in 旁], 缺=空['缺']) if c[0] in 有的]
        elif 空['缺'] == '人':
            東西 = {o for g in 帳.事實 for p, o in _帳格(g) if (h := 帳.填.get(p, p)) != '那裡' and (not (h in 帳.提過 and 帳.提過[h].類 in ('地點', '物品') and (帳.填.get(o, o) in 帳.提過) and (帳.提過[帳.填.get(o, o)].類 == '人')))}
            候 = 補空格.找人(提到們, [*(帳.填.get(x, x) for x in 旁), *東西, *_動手的(空, 句, 帳)])
            if 字表()['代名詞'].get(空['原字'].split('@')[0].lower(), {}).get('好幾個') and (not any((帳.提過[h].多 for h, _ in 候))) and (自己做過 := (東西 & {帳.填.get(p, p) for g in 帳.事實 if g[1] != f[1] and 拿(g[0]).是事件 for p, _ in _帳格(g)})):
                候 = 補空格.找人(提到們, [*(帳.填.get(x, x) for x in 旁), *東西 - 自己做過, *_動手的(空, 句, 帳)])
        else:
            候 = 補空格.找東西(next((有 for x in 旁 if (有 := 帳.有的(x, f[1]))), []), 提到們)
            候 = 補空格.裝在裡面的(_動作(句, int(位) if 位 else None, 空['缺']).get('動'), 候, 帳) or 候
            if f[0] == '量' and (not 空['原字']) and (名們 := {同名.底名(帳.提過[帳.填.get(x, x)].字) for x in 旁 if 帳.填.get(x, x) in 帳.提過}):
                候 = [c for c in 候 if 同名.底名(帳.提過[c[0]].字) not in {*名們, *__import__('基本.查', fromlist=['用處的字']).用處的字('全部')}] or 候
            if f[0] == '移轉' and 代 in f[3:5] and (空['原字'].split('@')[0].lower() == 'it') and (_動作(句, int(位), 空['缺']).get('角') == '主'):
                全 = [c for c in 補空格.找人(提到們, [帳.填.get(x, x) for x in 旁], 缺='誰或什麼') if c[0] != 帳.填.get(f[5], f[5])]
                候 = [c for c in 全 if 帳.提過[c[0]].類 in 語.版本表()['缺']['人']] or 全
            if f[0] == '做量' and 代 == f[3] and (空['原字'].split('@')[0].lower() == 'it'):
                受 = [詞形.單(w) for w in 同名.底名(str(f[5]).replace('·', ' ')).split()[-1:]]
                候 = [c for c in 補空格.找人(提到們, [帳.填.get(x, x) for x in 旁], 缺='誰或什麼') if [詞形.單(w) for w in 同名.底名(帳.提過[c[0]].字).split()[-1:]] != 受] if any(([詞形.單(w) for w in 同名.底名(帳.提過[h].字).split()[-1:]] == 受 for h, _ in 候)) else 候
            if re.match('[\\u4e00-\\u9fff]', 空['原字']):
                數過 = {帳.填.get(o, o) for g in 帳.事實 for _, o in _帳格(g)}
                候 = [c for c in 候 if c[0] in 數過] or 候
        候 = 補空格.分類別({**空, **_動作(句, int(位) if 位 else None, 空['缺'])}, 候, 帳.說過好幾個() if 空['缺'] == '人' and 空['原字'].split('@')[0].lower() in 字表()['代名詞'] and 字表()['代名詞'][空['原字'].split('@')[0].lower()].get('好幾個') else 帳.提過, _前面說的性別([*行們, *新], 帳))
        if len(候) > 1 and 空['缺'] == '人' and (空['原字'].split('@')[0].lower() in ('he', 'she')) and (not any(('性別對得上' in 因 for _, 因 in 候))) and (主 := _一直在做事的人(提到們, {h for h, _ in 候})):
            候 = [(主, '預設：看不出男女，前面每一句都是他在做')]
        if len((一起 := _問他們一共(空, f, 句, 帳))) > 1 and {c[0] for c in 候} <= 一起:
            候 = [('+'.join(sorted(一起)), '做過同一件事的那幾個，問的是一共')]
        候 = importlib.import_module('整理_介紹').剛動過的(候, 空, f, 帳, 旁)
        if len(候) > 1 and 空['原字'].split('@')[0].lower() in ('it', 'its'):
            候 = importlib.import_module('整理_介紹').挑(importlib.import_module('整理_介紹').一個的(候, 帳), 行們)
            if len(候) > 1 and f[0] == '量' and (代 == f[3]):
                候 = importlib.import_module('整理_介紹').裝得下的(候, 帳, f[4])
        if len(候) > 1 and 代 in {'做流': f[6:8], '移轉': f[3:5]}.get(f[0], ()):
            候 = [c for c in 候 if c[0] not in 帳.提過 or 帳.提過[c[0]].類 not in ('單位', '時間')] or 候
        if 空['缺'] == '誰或什麼' and 空['原字'].split('@')[0].lower() in ('it', 'its'):
            候 = [c for c in 候 if c[0] not in 帳.提過 or 帳.提過[c[0]].類 != '單位']
        if not 候 and 空['缺'] == '誰或什麼' and (空['原字'].split('@')[0].lower() in ('it', 'its')) and (len((組 := [c for c in 補空格.找人(提到們, [帳.填.get(x, x) for x in 旁]) if 帳.提過[c[0]].類 == '組織'])) == 1):
            候 = 組
        if not 候 and 空['缺'] != '東西' and (空['原字'].split('@')[0].lower() in ('it', 'its')):
            候 = importlib.import_module('整理_介紹').變過的那個(帳)
        if not 候 and 空['缺'] in ('人', '誰或什麼') and (f[0] in ('移轉', '做量', '比物', '比較', '取分')) and (空['原字'].split('@')[0].lower() == 'it') and (_動作(句, int(位), 空['缺']).get('角') == '主'):
            單個 = [c for c in 補空格.找人(帳.提到們[1:], [帳.填.get(x, x) for x in 旁], 缺='誰或什麼') if not 帳.提過[c[0]].多 and 帳.提過[c[0]].類 not in ('單位', '時間', '錢') and (c[0] not in f) and (not any((g[0] == '標號' and g[4] == c[0] for g in 帳.事實)))]
            候 = 單個 if len(單個) == 1 else []
        if not 候 and 空['缺'] in ('人', '誰或什麼') and 位 and 字表()['代名詞'].get(空['原字'].split('@')[0].lower()):
            做過 = {帳.填.get(g[3], g[3]) for g in 帳.事實 if 拿(g[0]).有人在做 and g[1] != f[1]}
            候 = [c for c in 補空格.找人(提到們, [帳.填.get(x, x) for x in 旁], 缺='誰或什麼') if c[0] in 做過]
            if len(候) > 1 and 'they them'.count(空['原字'].split('@')[0].lower()):
                候 = [('+'.join(sorted((c[0] for c in 候))), '前面在做這種事的那幾個')]
        if not 候 and 空['缺'] == '人' and (空['原字'].split('@')[0].lower() == 'they') and (店 := _只有這一家(f, 帳)):
            候 = [(店, '題目裡做事的只有這一家')]
        if not 候 and 空['缺'] == '人' and (空['原字'].split('@')[0].lower() == 'they') and ('x' in 攤(f)) and (not any((x.類 in ('人', '動物') for x in 帳.提過.values()))):
            候 = 補空格.有這樣東西的(f, 帳)
        if not 候 and 空['缺'] == '人' and (空['原字'].split('@')[0].lower() == 'they') and ('x' in 攤(f)):
            候 = 補空格.每一個都有的(f, 帳)
        if 空['缺'] == '人' and 空['原字'].split('@')[0].lower() == 'they' and ('x' in 攤(f)) and (len(候) == 1) and ('+' not in 候[0][0]) and (幾個 := 補空格.都做過的(f, 候[0][0], 新, 行們, 句, 帳)):
            候 = 幾個
        if 空['缺'] == '人' and 空['原字'].split('@')[0].lower() == 'they' and (len(候) == 1) and (群 := _講過的那一群(候[0][0], f, 帳)):
            候 = [(群, '前面一起講的那幾個')]
        if not 候 and {'x', '-x'} & set(攤(f)):
            return 新 + [語.行('不懂', 指揮, f"{代} 補不上：{空['原字'] or '沒寫'}（{空['缺']}）", 句)]
        候 = 拿(f[0]).挑(空, f, 候, 看(帳, _源們([*行們, *新]), 句, 空們, 行們, 同句=同句))
        if len(候) > 1 and all((因.endswith(裡面裝的) for _, 因 in 候[1:])):
            新.append(語.行('填', 代, *候[0], ' '.join((h for h, _ in 候)), 指揮))
            continue
        if 空['缺'] == '誰或什麼' and len(候) > 1:
            候 = [c for c in 候 if c[0] not in 帳.提過 or 帳.提過[c[0]].類 != '單位'] or 候
        if len(候) > 1 and f[0] == '量' and (空['原字'] == 'It@0') and (他 := _前一句講的(候, 行們, 帳)):
            候 = 他
        if len(候) > 1 and f[0] == '率' and ('x' in 攤(f)) and (空['原字'].split('@')[0].lower() == 'it') and all((h in 帳.提過 and 帳.提過[h].多 for h, _ in 候)):
            return 新 + [語.行('不懂', 指揮, f"{代} 補不上：{空['原字']} 是一個還是那幾個一共，沒讀到", 句)]
        新.append(_填或未定(代, _先算本人(空, 候, 行們, 新, 帳), 句) if 候 else 語.行('未定', 代, 不明, 指揮, 句))
    return 新

def _前一句講的(候: list, 行們: list, 帳) -> list:
    if len(帳.提到們) < 2 or not 帳.提到們[1][1]:
        return []
    號, 們 = 帳.提到們[1]
    先 = min(們, key=lambda x: x.位)
    看到 = {p for 件, 源 in _源們(行們).items() if 件.startswith(f'S{號}.') for 格, p, _ in _文們(源) if 格 in ('主', '物', '誰')}
    收 = [d['丟的'] for d in 語.取欄(行們, '丟')]
    if not 看到 and 收:
        行 = 接基本行.基本行(收[-1])
        詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
        看到 = {int(詞[r['誰']]['位']) for r in 語.取欄(行, '角') if r['角色'] in ('主', '受') and r['誰'] in 詞}
    return [c for c in 候 if c[0] == 先.號][:1] if not 先.多 and any((先.位 <= p < 先.位 + len(先.字) + 1 for p in 看到)) else []

def _一直在做事的人(提到們: list, 們: set) -> str:
    頭 = [min(人, key=lambda x: x.位).號 for _, 提 in 提到們 if (人 := [x for x in 提 if x.號 in 們])]
    return 頭[0] if len(頭) > 1 and len(set(頭)) == 1 else ''

def _後來又放了(題: str) -> str:
    import 接基本行
    import 文法部件
    from 基本.查 import 用處的字
    if 接基本行.中文題(題):
        return ''
    身, 問 = 切題(題)[:2]
    問的 = {d['原形'] for d in 語.取欄(接基本行.基本行(問), '詞')}
    for 句 in 身:
        行們 = 接基本行.基本行(句)
        詞 = {d['號']: d['原形'] for d in 語.取欄(行們, '詞')}
        說了幾個 = {d['跟'] for d in 語.取欄(行們, '數') if d['值'] not in ('1', 'x')}
        新的 = {詞.get(d['號']) for d in 語.取欄(行們, '修') if d['號'] not in 說了幾個 and d['修'].lower() in {'new', *用處的字('又一份')}}
        if 新的 & 問的 and any((文法部件.動型(d['原形'])[0] in ('放', '拿到', '做出') for d in 語.取欄(行們, '動'))) and any(('每一個' in __import__('基本.查', fromlist=['字的用處']).字的用處(w) for w in 句.lower().split())):
            return f"後來又放了新的 {'、'.join(新的 & 問的)}，一共放幾個還不會算"
    return ''

def _問他們一共(空: dict, f, 句: str, 帳) -> set:
    代 = 空['代號']
    if 空['缺'] != '人' or 空['原字'].split('@')[0].lower() != 'they' or 'x' not in 攤(f) or (代 not in f[3:5]) or (not (拿(f[0]).從誰到誰 or f[0] == '量')):
        return set()
    import 文法部件
    格 = f.index(代)
    物 = f[4] if f[0] == '量' else f[5]
    做過 = [g for g in 帳.事實 if g[0] == f[0] and g[1] != f[1] and ('x' not in g) and (物 in g)]
    if not any((re.search(f'\\b(?:{w})(?:\\b|$)', 句, re.I) for w in 字表()['問法的字']['合計'] if w.isascii())) and (not (len(做過) > 1 and len({g[6 if f[0] != '量' else 5] for g in 做過}) == 1 and all(((h := 帳.填.get(g[格], g[格])) in 帳.提過 and 帳.提過[h].多 for g in 做過)))):
        return set()
    return {h for g in 做過 if (h := 帳.填.get(g[格], g[格])) in 帳.提過 and (帳.提過[h].類 in ('人', '組織', '動物') or (帳.提過[h].類 == '未定' and 文法部件.主型(帳.提過[h].字) == '一群人'))}

def _前面說的性別(行們: list, 帳) -> dict:
    表, 歸 = (字表()['代名詞'], 語.取欄(行們, '歸'))
    代 = {d['代號']: 表.get(d['值'], {}).get('性別') for d in 歸 if d['哪種'] == '代詞'}
    主 = {d['值'].lower(): 代[d['代號']] for d in 歸 if d['哪種'] == '誰的' and 代.get(d['代號'])}
    return {h: 主[x.字.lower()] for h, x in 帳.提過.items() if x.字.lower() in 主} | {帳.填[d['代號']]: 性 for d in 語.取欄(行們, '空') if d['缺'] == '人' and d['代號'] in 帳.填 and (性 := 表.get(d['原字'].split('@')[0].lower(), {}).get('性別'))}

def _動手的(空: dict, 句: str, 帳) -> list:
    字, _, 位 = 空['原字'].rpartition('@')
    if 字.lower() not in ('her', 'him'):
        return []
    import 基本
    行 = 基本.讀(句)
    位在 = {d['號']: d['位'] for 種 in ('詞', '代', '字') for d in 語.取欄(行, 種)}
    角 = 語.取欄(行, '角')
    件 = {d['號'] for d in 角 if d['角色'] != '主' and 位在.get(d['誰']) == 位}
    主 = {位在.get(d['誰']) for d in 角 if d['號'] in 件 and d['角色'] == '主'}
    return [x.號 for x in 帳.提到們[0][1] if str(x.位) in 主]

def _先算本人(空: dict, 候: list, 行們: list, 新: list, 帳) -> list:
    表, 誰的 = (字表()['代名詞'], lambda 們: [(d['代號'], d['值'].lower()) for d in 語.取欄(們, '歸') if d['哪種'] == '誰的'])
    性 = 表.get(空['原字'].split('@')[0].lower(), {}).get('性別')
    if 空['缺'] != '人' or len(候) < 2 or (not 性) or (not any((值.startswith('代詞 ') and 表.get(值.split()[1], {}).get('性別') == 性 for _, 值 in 誰的(新)))):
        return 候
    名 = {帳.提過[h].字.lower() for h, _ in 候 if h in 帳.提過}
    是誰的 = {號 for 號, 值 in 誰的(行們) if 值 in 名}
    return [c for c in 候 if c[0] not in 是誰的] or 候

def _寫了些沒寫幾個(行們: list, 帳, 缺: str) -> str:
    from 基本.查 import 字的用處
    缺的 = {*re.findall('[^\\s、，：]+', 缺.partition('還缺')[2])}
    填 = {d['代號']: d['填了'] for d in 語.取欄(行們, '填')}
    寫 = {d['代號']: d['原字'].split('@')[0] for d in 語.取欄(行們, '空') if d['缺'] == '數' and 填.get(d['代號']) in 缺的 and 字的用處(d['原字'].split('@')[0].lower()) & {'沒說幾個'}}
    for f in 帳.事實:
        for x in f:
            if isinstance(x, str) and x in 寫:
                物 = next((帳.提過[y].字 for y in reversed(f) if y in 帳.提過 and 帳.提過[y].類 != '人'), '')
                return f'{寫[x]} {物}：有幾個，題目沒說'
    return ''

def _填或未定(代: str, 候: list, 句: str) -> str:
    們 = ' '.join((h for h, _ in 候))
    return 語.行('填', 代, 候[0][0], 候[0][1], 們, 指揮) if len(候) == 1 else 語.行('未定', 代, 們, 指揮, 句)

def _定下(行們: list, 代: str, 候: list, 句: str) -> list:
    新 = _填或未定(代, 候, 句)
    if not (舊 := [x for x in 行們 if 語.種類(x) == '未定' and 語.取欄([x], '未定')[0]['代號'] == 代]):
        return [*行們, 新]
    return [語.行('填', 代, *候[0], 語.取欄(舊, '未定')[0]['候選'], 指揮) if x == 舊[0] else x for x in 行們]

def _動作(句: str, 位, 缺: str) -> dict:
    import 骨架
    文 = 骨架._剖(re.sub('\\bx\\b', '7', 句))
    字 = next((t for t in 文 if t.idx == 位), None)
    動 = next((t for t in 字.ancestors if t.pos_ in ('VERB', 'AUX')), None) if 字 is not None else next((t for t in reversed(文) if t.pos_ == 'VERB'), None)
    if 動 is None:
        return {}
    主 = 字.dep_ in ('nsubj', 'nsubjpass') if 字 is not None else 缺 == '人'
    return {'動': 骨架._原形(動) if '_' not in 動.lemma_ else 動.lemma_, '角': '主' if 主 else '旁' if 缺 == '人' and 字 is not None and (字.dep_ == 'poss') else '受'}

def _背景(句: str, 本: list) -> bool:
    return not any((x.類 not in ('人', '組織') for x in 指揮帳(本).提過.values())) and (not {w.lower() for w in re.findall('[A-Za-z]+', 句)} & {*字表()['指東西的代名詞'], *字表()['省了東西的量字']})

def _只變快慢(事們: dict) -> bool:
    return bool(事們) and all((拿(f[0]).只變快慢(f[2]) for f in 事們.values()))

def _只講人(句: str, 新: list, 行們: list) -> bool:
    帳 = 指揮帳([*行們, *新])
    補的 = [z for d in 語.取欄(新, '空') for h in 帳.可能是(d['代號']) for z in h.split('+') if d['缺'] == '東西' or (z in 帳.提過 and 帳.提過[z].類 not in ('人', '組織'))]
    return not 補的 and (not any((拿(f[0]).會動到錢(f[3:]) for f in 事實們(新)))) and _背景(句, 新[:1])

def _可能無關(新: list, 句: str, 補了=()) -> bool:
    補位 = {_字和位(x)[1] for x in 補了}
    return [d['詞'] for d in 語.取欄(新, '不懂')] == [無關] and (not 數們(句)) and (not {m[0].lower() for m in re.finditer('[A-Za-z]+', 句) if m.start() not in 補位} & set(字表()['代名詞']))
一段 = namedtuple('一段', '文 連 標 模組 鏈 原句 第幾句')

def _再拆(段, 件們: list, 模組: str) -> list:
    if not 件們 or (len(件們) == 1 and str(件們[0][0]) == 段.文):
        return [段]
    出 = []
    for 小, 連, *標 in 件們:

        def 原位(p):
            for 層 in reversed(段.鏈):
                p = 層.原位(p) if p is not None and hasattr(層, '原位') else None
            return p
        連 = [*段.連, *((格, 字, 原) for 格, 字, 位 in 連 if (原 := 原位(位)) is not None)]
        出.append(段._replace(文=str(小), 連=連, 標=標[0] if 標 else 段.標, 模組=模組 if 標 else 段.模組, 鏈=(*段.鏈, 小)))
    return 出

def _沒讀懂就拆(句: str, 讀) -> list:
    if 接基本行.中文題(句):
        return []
    for 名 in 字表()['沒讀懂才拆']:
        if (件們 := _函式(名)(句)) and all(((交們 := 讀(str(小))) and (not _沒讀完(str(小), 數們(str(小)), 交們)) for 小, *_ in 件們)):
            return 件們
    return []

def _叫拆的(名: str, 句: str) -> list:
    if 名 not in 字表()['拆句會寫字條的']:
        return _函式(名)(句)
    from 概念 import 字條

    def 回(條, 表):
        除, 數位 = (條['線索'].partition('除了 ')[2], {d.位 for d in 數們(條['問什麼'])})
        for 讀 in 讀者們():
            行們 = [] if 讀.__module__ == 除 else 讀(條['問什麼'])
            if 行們 and (not any((x.startswith('不懂') for x in 行們))) and (數位 <= _用到(行們)):
                return (getattr(讀, '__module__', '') or '有', '')
        return ('', '')
    return 字條.收發(lambda 回條們: _函式(名)(句, 回條們), 回)[0]

def 拆開的(句: str) -> list:
    return _拆句(句, 0)

def _拆句(句: str, 第幾句: int) -> list:
    段們 = [一段(句, [], None, '', (), 句, 第幾句)]
    import 一共讀者
    if __import__('概念.行成事實_相似', fromlist=['讀']).讀(句):
        return 段們
    if __import__('概念.行成事實_隔', fromlist=['讀']).讀(句):
        return 段們
    if __import__('概念.行成事實_兩種', fromlist=['一起說']).一起說(句):
        return 段們
    if __import__('概念.行成事實_兩段', fromlist=['一起說']).一起說(句):
        return 段們
    if 一共讀者.整句一起說(句):
        return 段們
    import 形狀的邊
    if 形狀的邊.讀(句):
        return 段們
    看過 = {句}
    for _ in range(2):
        for 名 in 字表()['拆句們']:
            段們 = [y for x in 段們 for y in (_再拆(x, _叫拆的(名, x.文), 名.split(':')[0]) if _ == 0 or x.文 not in 看過 else [x])]
        if len(段們) < 2:
            break
    出, 數們 = ([], lambda 文: re.findall('\\d+(?:\\.\\d+)?', 文))
    for x in 段們:
        同 = [y for y in 出 if y.文 == x.文]
        if not 同 or (數們(x.文) and all((數們(句).count(n) > len(同) for n in 數們(x.文)))):
            出.append(x)
    return 出

def _重講(句: str, 新: list, 行們: list, 文本: dict) -> tuple:
    帳, 源 = (指揮帳([*行們, *新]), _源們([*行們, *新]))
    又 = {w for w in re.findall('[a-z]+', 句.lower()) if w in 字表()['又一次的字']}
    本, 舊 = ([_換(f, 帳.填) for f in 事實們(x) if f[0] != '早於' and (not 拿(f[0]).不進帳)] for x in (新, 行們))
    中 = []
    for f in 本:
        甲, 是事 = ([x for x in f[3:] if not 是性質(x)], 拿(f[0]).發生(f[3:]))
        同, 不清 = ([], [])
        for g in 舊:
            乙, 原文 = ([x for x in g[3:] if not 是性質(x)], 文本.get(g[1].split('.')[0], ''))
            if g[0] != f[0] or len(甲) != len(乙) or 又 - {*re.findall('[a-z]+', 原文.lower())}:
                continue
            花在 = __import__('概念.用在什麼', fromlist=['同一筆嗎']).同一筆嗎(句, 原文) if 是事 and 甲 == 乙 else '同'
            if 花在 == '不同':
                continue
            if 花在 == '疑':
                不清.append(f'跟 {g[1]} 是不是同一筆，看不出來（用在什麼說得不一樣）')
                continue
            if 甲 == 乙 and 性質(f[3:]) == 性質(g[3:]) and (源[f[1]][4] == 源[g[1]][4] if 是事 else f[2] == g[2] or not 拿(f[0]).說有多少):
                if _什麼時候(句) - _什麼時候(原文):
                    不清.append(f'跟 {g[1]} 是不是同一件，看不出來（哪一天不一樣）')
                else:
                    同.append(g)
            elif 是事 and all((a == b or {str(a), str(b)} & {'外', '沒寫', 不明} or str(a).startswith('空') or str(b).startswith('空') for a, b in zip(甲, 乙))):
                不清.append(f'跟 {g[1]} 是不是同一件，看不出來')
        if (是事 or f[0] == '率') and (not 同) and (not 不清) and (not 又):
            同, 疑的 = __import__('概念.用在什麼', fromlist=['同一筆嗎']).買的時候付過(f, 句, 舊, 文本)
            不清 += [f'跟 {g[1]} 是不是同一筆，看不出來（用在什麼說得不一樣）' for g in 疑的]
        if len(同) > 1 and 是事:
            return ([], f"{'、'.join((g[1] for g in 同))} 都對得上，說的是哪一件看不出來")
        if 同:
            中.append((f, 同[0]))
        elif 不清:
            return ([], 不清[0])
    if 中 and len(中) < len(本):
        return ([], f'有一部分跟 {中[0][1][1]} 是同一件')
    return ([g for _, g in 中], '')

def 問現在(問句: str, 時候們) -> bool:
    import 基本
    return any(({'this', 'today'} & {*x.lower().split()} for x in 時候們)) and any((d['時態'] == '現在' for d in 語.取欄(基本.讀(問句), '動')))

def _什麼時候(句: str) -> set:
    import 基本
    天 = {d.lower() for d in 字表()['哪天的字']}
    行 = 基本.讀(句)
    詞 = {d['號']: d['原形'].lower() for d in 語.取欄(行, '詞')}
    修 = {}
    for d in 語.取欄(行, '修'):
        修.setdefault(d['號'], set()).add(d['修'].lower())
    出 = {w for w in re.findall('[a-z]+', 句.lower()) if w in 天}
    for d in 語.取欄(行, '角'):
        if d['角色'] == '時' and d['誰'] in 詞:
            出 |= {詞[d['誰']], *修.get(d['誰'], ())}
    return 出

def _原題第幾句(行們: list, 拆後第幾句: int) -> int:
    原 = {d['號']: d['原句'] for d in 語.取欄(行們, '拆')}
    數, 上 = (0, None)
    for n in range(拆後第幾句):
        這 = 原.get(str(n))
        數 += 這 is None or 這 != 上
        上 = 這
    return 數

def _同樣開頭(句: str, 前: str, 原句: str) -> set:
    同 = []
    for 甲, 乙 in zip(句.split(), 前.split()):
        if 甲.lower() != 乙.lower():
            break
        同.append(甲.lower())
    頭 = ' '.join(同[:2])
    return {*同} if len(同) > 1 and 同[0] in ('a', 'an', 'one') and (原句.lower().count(頭) == 1) else set()

def 收描述(句們: list, 讀者們: list, 行們=(), 順序=None, 搬來=0) -> list:
    if 行們 or 順序:
        return _收描述(句們, 讀者們, 行們, 順序, 搬來)
    import 一題內記住
    from 概念 import 只算幾邊
    帳們 = (錯們, 路由們, 補讀們)

    def 算():
        前 = [len(x) for x in 帳們]
        return (_收描述(句們, 讀者們, (), None, 搬來), [list(x[n:]) for x, n in zip(帳們, 前)])
    前 = [len(x) for x in 帳們]
    行, 多 = 一題內記住.取('收描述', (tuple(句們), tuple(讀者們), 搬來, 接基本行.退回了(), 只算幾邊.前面數過邊.get(), __import__('概念.行成事實_隔', fromlist=['整題幾種']).整題幾種.get()), 算)
    for 帳, n, 加 in zip(帳們, 前, 多):
        if len(帳) == n:
            帳.extend((x for x in 加 if x not in 帳))
    return list(行)

def _收描述(句們: list, 讀者們: list, 行們=(), 順序=None, 搬來=0) -> list:
    from 概念 import 成對動作, 架子, 舊話翻新話, 閒話
    排, 讀過, 文本, 搬時 = ([], {}, {}, [])
    for k, 句 in enumerate(句們):
        try:
            排 += _拆句(句, k)
        except Exception as e:
            _記錯(e, 句)
            排.append(一段(句, [], None, '', (), 句, k))

    def 讀(文):
        if 文 not in 讀過:
            讀過[文] = 讀一句(文, 讀者們)
            if any((語.種類(x) == '不懂' for 交 in 讀過[文] for x in 交)) and (補 := _叫(functools.partial(舊話翻新話.補讀, 前文=list(前文)), 文)) and (not _沒讀完(文, 數們(文), [補])):
                讀過[文] = [補]
                補讀們.append(文)
        return 讀過[文]
    for i in 順序 or ():
        讀(排[i].文)
    行們, 前文, 上, 句始, 同句 = (list(行們), [], None, 0, 0)
    while 排:
        段 = 排.pop(0)
        段 = 段 if 接基本行.中文題(段.文) or __import__('概念.行成事實_兩段', fromlist=['一起說']).一起說(段.文) else 段._replace(文=__import__('到哪').拿掉時候(段.文))
        句 = 段.文
        try:
            if not __import__('概念.行成事實_兩段', fromlist=['一起說']).一起說(句) and (變 := next((變 for 名 in 字表()['看表拆句們'] if (變 := _再拆(段, _函式(名)(句, 指揮帳(行們)), 名.split(':')[0])) != [段]), None)):
                排 = 變 + 排
                continue
            同句 = 同句 + 1 if 上 and 上.第幾句 == 段.第幾句 else 0
            句始 = 句始 if 同句 else len(行們)
            if (交們 := 讀(句)) and any(({語.種類(x) for x in 交} == {'用', '丟'} for 交 in 交們)) and all(({語.種類(x) for x in 交} == {'用', '丟'} or {源[2] for 源 in _源們(交).values()} == {'做了讀者'} for 交 in 交們)):
                行們 += [x for 交 in 交們 for x in 交 if 語.種類(x) == '丟']
                continue
            if (not re.search('\\d', 句) or ' of them' in 句 or re.search('\\bow(?:e|es|ed)\\b', 句)) and (not 接基本行.中文題(句)) and (因 := 成對動作.沒成(句, 段.原句, 接基本行.基本行(句))):
                行們.append(語.行('丟', 句, 因, 指揮))
                continue
            if (not re.search('\\d', 句) or ' back' in 句 or ' of the' in 句 or re.search('(?i)\\b(?:all|last|remaining|his|her|their|its) \\d|\\b(?:share|split|divide).*\\b(?:equally|evenly|fairly|same)\\b|\\bnone\\b|\\bany left\\b|\\bfor (?:an?|one)\\b|\\b(?:each|every|per)\\b|\\breturn|\\bdelivered\\b|\\brepa(?:y|id)|\\bow(?:e|es|ed)\\b', 句)) and (not 接基本行.中文題(句)) and (成 := 成對動作.補(句, 接基本行.基本行(句), 行們))[0]:
                行們.append(語.行('選', '成對的那一件', ' '.join(成[0]), f'{成[1]}：{句}', 指揮))
                排[:0] = [段._replace(文=x) for x in 成[0]]
                continue
            if _沒讀完(句, 數們(句), 交們) and (件們 := _沒讀懂就拆(句, 讀)):
                排[:0] = _再拆(段, 件們, '沒讀懂才拆')
                continue
            if (說 := _動詞沒教過(句, 交們, 行們)) and (not any((語.取(交, '不懂') for 交 in 讀(說)))):
                行們.append(架子.記一筆(句, 接基本行.基本行(句), 說))
                排.insert(0, 段._replace(文=說))
                continue
            if (說們 := _大小另外說(句, 交們)):
                排[:0] = [段._replace(文=x) for x in 說們]
                continue
            if 同句 and _大小說過了(句, 交們, 前文[-1]):
                行們.append(語.行('丟', 句, '在那裡做什麼，不會改變它多大', 指揮))
                continue
            抄 = {w.lower() for _, 字, _ in (*段.連, *上.連) for w in str(字).split()} if 同句 else ()
            抄 = {*抄, *_同樣開頭(句, 前文[-1], 段.原句)} if 同句 and 前文 else 抄
            try:
                新 = _組一句(句, 讀(句), 行們, 同句, 抄)
            except 認不得 as e:
                留 = [交 for 交 in 讀(句) if 事實們(交) and all((拿(f[0]).不進帳 for f in 事實們(交)))]
                try:
                    新 = [x for x in _組一句(句, 留, 行們, 同句, 抄) if 語.種類(x) != '不懂']
                except 認不得:
                    新 = [語.行('句', 指揮帳(行們).句號 + 1, '')]
                新 += [語.行('不懂', 指揮, str(e), 句)]
            if 段.標 and (組後 := getattr(importlib.import_module(段.模組), '組後', None)):
                報數 = any((拿(f[0]).說有多少 for x in _拆句(段.原句, 0) if x.文 != 句 for 交 in 讀(x.文) for f in 事實們(交)))
                新 = 組後(句, 新, 行們[:句始], 行們, 句們[:段.第幾句], 報數)
            重, 疑 = _重講(句, 新, 行們, 文本) if 段.第幾句 >= len(句們) - 搬來 else ([], '')
        except Exception as e:
            return 行們 + [語.行('句', 指揮帳(行們).句號 + 1, ''), _記錯(e, 句)]
        if 段.第幾句 >= len(句們) - 搬來:
            搬時 += [int(f[2][1:]) for f in 重 or 事實們(新) if f[0] != '早於' and 拿(f[0]).發生(f[3:])]
        if 重:
            行們.append(語.行('丟', 句, f"問句裡重講的，跟 {'、'.join((g[1] for g in 重))} 是同一件", 指揮))
            continue
        if 疑:
            新.append(語.行('不懂', 指揮, 疑, 句))
        if 語.取(新, '不懂') and (not 接基本行.中文題(句)) and (not any((not 拿(f[0]).不進帳 for f in 事實們(新)))) and 閒話.是(句, 接基本行.基本行(句)):
            新 = [*(x for x in 新 if 語.種類(x) == '句'), 閒話.記一筆(句)]
        elif 語.取(新, '不懂') and (not 接基本行.中文題(句)) and (not any((not 拿(f[0]).不進帳 for f in 事實們(新)))) and 閒話.沒再變(句, 接基本行.基本行(句)):
            新 = [*(x for x in 新 if 語.種類(x) == '句'), 閒話.記一筆(句, 閒話.因沒再變)]
        elif not 語.取(新, '不懂') and (not 事實們(新)) and 閒話.沒人做(句) and (not 閒話.沒再變(句, 接基本行.基本行(句))):
            新.append(語.行('不懂', 指揮, '說沒人做，可是有例外', 句))
        文本[f"S{語.取欄(新, '句')[0]['號']}"] = 句
        if 上 and 上.第幾句 == 段.第幾句 and (段.標 or 上.標) and 事實們(新) and (前 := [f for f in 事實們(行們[句始:]) if f[0] != '早於']):
            本 = 事實們(新)
            新.append(f"(早於 {本[0][1].split('.')[0]}.{len(本) + 1} {前[-1][2]} {前[-1][1]} {本[0][1]})")
        if 句 != 段.原句:
            新.insert(1, 語.行('拆', 語.取欄(新, '句')[0]['號'], '、'.join((f'{格}={字}@{位}' for 格, 字, 位 in 段.連)), 段.原句))
            新 += [語.行('丟', 字, '後面列出來的剛好就是這幾個', 指揮) for 格, 字, _ in 段.連 if 格 == '列出來的'] + [語.行('丟', 字, '就是每一個的意思，換成 each 寫了', 指揮) for 格, 字, _ in 段.連 if 格 == '就是每一個']
            for 號, 動, 位 in ((*字.split(), 位) for 格, 字, 位 in 段.連 if 格 == '同一件'):
                行們 = [x[:-1] + f' (文 也叫@{位} "{動}"))' if x.startswith(f'(源 {號} ') else x for x in 行們]
        行們 = _倒回去講(句, 行們, _後來又有(句, 行們, _同一群不再數(行們, 新)))
        前文.append(句)
        上 = 段
        if 語.取(新, '不懂') and 數們(句) and (not any((拿(f[0]).不進帳 for f in 事實們(新)))):
            break
    if 搬時 and max(搬時) < 指揮帳(行們).t:
        行們.append(語.行('不懂', 指揮, '問的是中間那個時候，後面還有別的事', 句們[-1]))
    import 是誰的
    return 是誰的.那裡是哪裡(行們, {號: x.類 for 號, x in 指揮帳(行們).提過.items()})

def _問句動詞沒教過(描述: list, 問句: str) -> str:
    if 接基本行.中文題(問句):
        return ''
    from 概念 import 架子
    說過 = (問句, 接基本行.基本行(問句), {d['原形'] for s in 描述 for d in 語.取欄(接基本行.基本行(s), '動')}, {w for s in 描述 for w in re.findall('[a-z]+', s.lower())})
    return 架子.問有幾個(*說過) or 架子.問還在那裡(*說過)

def _做這件事的人(說過的) -> set:
    from 詞網帳 import wn
    return {r.name().lower() for w in {*說過的} for v in wn.synsets(w, 'v')[:3] for l in v.lemmas() if l.name() == w for r in l.derivationally_related_forms() if r.synset().lexname() == 'noun.person'}

def _動詞沒教過(句: str, 交們: list, 行們: list) -> str:
    if 接基本行.中文題(句) or not 數們(句) or (not any((語.取(交, '不懂') for 交 in 交們))) or any((not 拿(f[0]).不進帳 and any((re.search('\\d', x) for x in 攤(f[3:]))) for 交 in 交們 for f in 事實們(交))):
        return ''
    from 概念 import 架子
    帳 = 指揮帳(行們)
    有的 = [帳.提過[o].字 for f in 帳.事實 if not 拿(f[0]).說每一個 and (not 拿(f[0]).不進帳) for _, o in _帳格(f) if o in 帳.提過]
    有的 += [帳.提過[o].字 for f in 帳.事實 if 拿(f[0]).說每一個 for o in 攤(f[4:5]) if o in 帳.提過]
    底 = 接基本行.基本行(句)
    if {d['原形'] for d in 語.取欄(底, '詞')} & _做這件事的人((x.字 for x in 帳.提過.values())):
        return ''
    return 架子.放在那(句, 底, [x.字 for x in 帳.提過.values()]) or 架子.有幾個(句, 底, 有的, 有人坐=any((f[0] == '裝載' for f in 帳.事實)))

def _同一群不再數(行們: list, 新: list) -> list:
    記的 = {m[1] for x in 新 if isinstance(x, str) and (m := re.match('\\(源 (\\S+) 交棒 ', x))}
    前 = {}
    for g in 事實們(行們):
        if g[0] == '量':
            前.setdefault(g[4], []).append(str(g[5]))
    重 = {f[1]: str(f[3]) for f in 事實們(新) if f[0] == '量' and f[1] in 記的 and (前.get(f[4]) == [str(f[5])])}
    if not 重:
        return 新
    空的 = {*重.values()}
    return [x for x in 新 if not (isinstance(x, str) and ((m := re.match('\\((?:量|源) (\\S+) ', x)) and m[1] in 重 or (x.startswith('空｜') and x.split('｜')[1] in 空的)))]

def _後來又有(句: str, 行們: list, 新: list) -> list:
    from 基本.查 import 用處的字
    這們 = [f for f in 事實們(新) if f[0] == '量' and re.fullmatch('\\d+(?:\\.\\d+)?', str(f[5]))]
    if not 這們 or 接基本行.中文題(句):
        return 新
    行 = 接基本行.基本行(句)
    字 = {d['號']: d for 種 in ('詞', '字') for d in 語.取欄(行, 種)}
    時們 = [字[r['誰']] for r in 語.取欄(行, '角') if r['角色'] == '時' and r['誰'] in 字] + [d for d in 字.values() if d.get('型別') == '時間']
    if not 時們 or any((d['原字'].lower() in {*用處的字('一開始'), *用處的字('往前'), *用處的字('以前的日子')} for d in 時們)) or any((r['角色'] == '每' for r in 語.取欄(行, '角'))):
        return 新
    帳 = 指揮帳([*行們, *新])
    格 = lambda f: [帳.填.get(x, x) for x in f[3:5]]
    後 = {f[1] for f in 這們 if [str(g[5]) for g in 事實們(行們) if g[0] == '量' and 格(g) == 格(f)] not in ([], [str(f[5])])}
    return [re.sub('^(\\(源 (\\S+) \\S+ \\S+ \\S+ )_ ', lambda m: m[1] + ('現在 ' if m[2] in 後 else '_ '), x) if isinstance(x, str) else x for x in 新]

def _大小另外說(句: str, 交們: list) -> list:
    if 接基本行.中文題(句) or (交們 and (not any((語.取(交, '不懂') for 交 in 交們)))):
        return []
    from 概念 import 架子_大小
    return [x for x in 架子_大小.拆(句, 接基本行.基本行(句)) if x != 句]

def _大小說過了(句: str, 交們: list, 前句: str) -> bool:
    if 接基本行.中文題(句) or 數們(句) or (交們 and (not any((語.取(交, '不懂') for 交 in 交們)))) or (not re.search(' (?:is|are|was|were) \\d+(?:\\.\\d+)? [a-z]+ (?:long|wide|deep|high|tall|thick)\\b', 前句)):
        return False
    from 概念 import 架子_大小
    return 架子_大小.不影響(句, {d['原字'] for d in 語.取欄(接基本行.基本行(前句), '詞')})

def _倒回去講(句: str, 行們: list, 新: list) -> list:
    這們, 前們 = ([f for f in 事實們(x) if f[0] != '早於'] for x in (新, 行們))
    if not 這們 or not 前們 or (not 接基本行.中文題(句)):
        return [*行們, *新]
    from 基本.查 import 用處的字
    行 = 接基本行.基本行(str(句))
    if not any((d['原字'] in 用處的字('比前面說的早') and (d['位'] == '0' or any((r['誰'] == d['號'] and r['角色'] == '時' for r in 語.取欄(行, '角')))) for 種 in ('詞', '字') for d in 語.取欄(行, 種))):
        return [*行們, *新]
    點 = lambda f: int(f[2][1:])
    底 = max(map(點, 前們))
    挪 = max(1, max(map(點, 這們)) - 底)

    def 改(x, 算):
        return re.sub('^(\\(\\S+ S[\\d.]+ t)(\\d+)', lambda m: m[1] + str(算(int(m[2]))), x) if 語.種類(x) == '事實' else x
    這 = [改(x, lambda t: max(0, t - 底)) for x in 新]
    末 = max(這們, key=點)
    件 = 1 + max((int(f[1].split('.')[1]) for f in 事實們(新)))
    return [*(改(x, lambda t: t + 挪) for x in 行們), *這, f"(早於 {末[1].split('.')[0]}.{件} t{max(0, 點(末) - 底)} {末[1]} {前們[0][1]})"]

def _要緊的不懂(行們: list, 問行們: list):
    import 是誰的
    from 概念 import 跟帳無關
    帳, 問帳 = (指揮帳(行們), 指揮帳(問行們))
    問到 = [x.字.lower() for x in 問帳.提過.values()]
    問物 = {o for f in 問帳.事實 for _, o in _帳格(f)}
    提到們, 補了, 只記, 號們 = ([], set(), [], set())
    for x in 行們:
        種 = 語.種類(x)
        if 種 == '句':
            提到們, 補了, 只記, 號們 = ([y.字.lower() for y in 指揮帳([x]).提過.values()], set(), [], {*指揮帳([x]).提過})
        elif 種 == '事實' and 拿((f := 拆(x))[0]).不進帳:
            只記.append(f)
        elif 種 in ('填', '未定'):
            又 = [z for h in 帳.可能是(語.取欄([x], 種)[0]['代號']) for z in h.split('+') if z in 帳.提過]
            提到們, 號們 = (提到們 + [帳.提過[z].字.lower() for z in 又], 號們 | {*又})
        elif 種 == '空' and (原 := 語.取欄([x], '空')[0]['原字']):
            補了.add(原)
        elif 種 == '不懂':
            d = 語.取欄([x], '不懂')[0]
            要們 = [f for f in 問帳.事實 if {'x', '-x'} & set(攤(f))]
            if 只記 and len(要們) == 1 and (not 數們(d['原句'])) and (拿(要們[0][0]).不受影響(要們[0], 只記) or 拿(要們[0][0]).前後都說了(要們[0], 指揮帳([*行們, *問行們]))):
                continue
            if 只記 and (not 數們(d['原句'])) and any((拿(f[0]).交代了(_換(f, 帳.填), [_換(g, 帳.填) for g in 只記]) for f in 帳.事實)):
                continue
            關 = [拿(f[0]).跟這問有關(f[3:], 問物, 帳.填) for f in 只記]
            if any(關) and (not 數們(d['原句'])):
                return d
            if 關 and None not in 關 and (not 數們(d['原句'])):
                if any(關) or {a.split()[-1] for a in 提到們} & {問帳.提過[o].字.lower().split()[-1] for o in 問物 if o in 問帳.提過} or any((是誰的.算在裡面(h, o, 帳.提過) for h in 號們 for o in 問物)):
                    return d
                continue
            if d['原句'][:1].islower():
                return d
            虛 = {f'it@{m.start()}' for m in re.finditer('\\b[Ii]t\\b', d['原句'])} if any((拿(f[0]).不指什麼(f[3:]) for f in 只記)) else set()
            if any((a.split()[-1] in ('ones', 'one', 'same') or a in ('number', 'count', 'total', 'amount') for a in 提到們)):
                return d
            if not _可能無關([x], d['原句'], 補了 | 虛):
                return d
            if any((a.split()[-1] == b.split()[-1] for a in 提到們 for b in 問到)) and (not (問物 and 跟帳無關.沒動到東西(d['原句'], any((問帳.提過[o].類 not in ('物品', '錢') for o in 問物 if o in 問帳.提過)), {b.split()[-1] for b in 問到}))):
                return d
    return None

class 看(看來源):
    帳格, 換 = (staticmethod(_帳格), staticmethod(_換))
    會寫幾點 = True

    def __init__(self, 帳, 源們, 句='', 空們=(), 前=(), 問=False, 同句=0):
        self.帳, self.提過, self.源們, self.句, self.空們, self.前, self.問, self.同句 = (帳, 帳.提過, 源們, 句, 空們, 前, 問, 同句)
        self.有, self.出, self.旁, self.事們, self.現, self.同問, self.問法 = ({}, [], [], [], 0, [], 帳.問法)
        self.當作 = []

    def 記下(self, 什麼, 依據):
        self.當作.append((什麼, 依據))

    def 在哪(self, f) -> set:
        return {d['值'] for d in 語.取欄(self.帳.行們, '歸') if d['代號'] == f[1] and d['哪種'] == '在哪'}

    def 為了哪個的(self, 要, 中: list) -> tuple:
        為 = lambda f: {d['值'] for d in 語.取欄(self.帳.行們, '歸') if d['代號'] == f[1] and d['哪種'] == '為了'}
        問 = 為(要)
        if 問 and (混 := next((為(f) for f in 中 if 問 < 為(f)), None)):
            return (中, 題目沒說(f"{'、'.join(sorted(混))} 是一起的，{'、'.join(sorted(問))} 占多少沒說"))
        if not 問 or not 中 or (not all(map(為, 中))):
            return (中, '')
        合 = [f for f in 中 if 問 & 為(f)] or [f for f in 中 if any((w.endswith(' ' + q) for q in 問 for w in 為(f)))]
        return (合, '') if 合 else (中, 題目沒說(f"問的是給 {'、'.join(sorted(問))} 的，說過的是給 {'、'.join(sorted(set().union(*map(為, 中))))} 的"))

    def 那裡的(self, 要, 中: list) -> tuple:
        from 常識 import 集合
        處 = self.在哪(要)
        if not 處 or not 中:
            return (中, '')

        def 是(甲, 乙) -> bool:
            return 甲 == 乙 or 集合.屬於(甲, 乙, 用候選=False).get('值') == 1
        地 = [self.在哪(f) for f in 中]
        合 = [f for f, d in zip(中, 地) if d & 處] or [f for f, d in zip(中, 地) if any((是(x, y) for x in d for y in 處))]
        問 = '、'.join(sorted(處))
        if (兩處 := [f for f, d in zip(中, 地) if self.只知道一共(處, self.並著的(d, f))]):
            因 = f'{兩處[0][6]} 是那幾處一共，{問} 幾個沒說'
            return (中, 因 if any((f not in 兩處 for f in 中)) else 題目沒說(因))
        if 合 and (not all(地)):
            return (中, 題目沒說(f'有的沒說在哪裡，不知道算不算 {問} 的'))
        if not 合 and all(地) and (not any((是(y, x) for d in 地 for x in d for y in 處))):
            return (中, 題目沒說(f"問的是在 {問}，說過的在 {'、'.join(sorted(set().union(*地)))}"))
        return (合 or 中, '')

    def 那時(self, 要, 表上: list, 末: int, 問句: str) -> int:
        if not 拿(要[0]).說有多少 or not (日 := self.哪天(要)):
            return 末
        if 問現在(問句, 日):
            return 末
        問格 = {(p, o) for p, 物 in _帳格(要) for f in 表上 for q, o in _帳格(f) if q == p and (物 not in self.提過 or o not in self.提過 or self.同類(物, [o]))}
        事 = [(f, self.哪天(f)) for f in 表上 if {*_帳格(f)} & 問格]
        那天 = [k for k, (_, d) in enumerate(事) if 日 <= d] or [k for k, (_, d) in enumerate(事) if 日 & d]
        叫 = '、'.join(sorted(日))
        if not 那天:
            早 = [k for k, (_, d) in enumerate(事) if d and all((_比較早(y, x) for x in 日 for y in d))]
            if 早 and 事[早[-1] + 1:] and all((d and all((_比較早(x, y) for x in 日 for y in d)) for _, d in 事[早[-1] + 1:])):
                return int(事[早[-1]][0][2][1:])
            頭 = next((k for k, (_, d) in enumerate(事) if d), 0)
            if 頭 and all((拿(f[0]).說有多少 for f, _ in 事[:頭])) and all((d and all((_比較早(x, y) for x in 日 for y in d)) for _, d in 事[頭:])):
                return int(事[頭 - 1][0][2][1:])
            if any((_比較早(x, y) for x in 日 for _, d in 事 for y in d)):
                raise 分不清(f'問的是 {叫}，前面說的都是後來的事')
            if 日 & {*字表()['一天裡的一刻']} and any((d for _, d in 事)) and (not any((d & {*字表()['一天裡的一刻'], *一天} or any((isinstance(x, 鐘點) for x in d)) for 一天 in 字表()['先後的日子'] if 'noon' in 一天 for _, d in 事))):
                raise 分不清(f'{叫}：前面沒說過是哪一天')
            if 早 and 早[-1] == len(事) - 1 and any((isinstance(x, 鐘點) for x in 日)):
                return 末
            if any((isinstance(x, 鐘點) for x in 日)):
                raise 分不清(f'{叫} 是在哪一件之後，沒說清楚')
            if not 早 and any((d for _, d in 事)):
                raise 分不清(f'{叫}：跟前面說的時候比不出先後')
            return 末
        後 = 事[那天[-1] + 1:]
        if not 後:
            return 末
        那筆 = 事[那天[-1]][0]
        if len(那天) == 1 and 拿(那筆[0]).說有多少 and (not 拿(那筆[0]).是事件):
            return int(那筆[2][1:])
        if any((not d for _, d in 後)):
            raise 分不清(f'問的是 {叫}，後面有的事沒說是哪一天')
        if len(那天) > 1:
            raise 分不清(f'{叫} 有好幾件事，不知道問的是哪一件之後')
        return int(事[那天[-1]][0][2][1:])

    def 抄來源(self, 從, 到, 角, 時=''):
        源 = self.源們[從[1]]
        self.源們[到[1]] = [*源[:4], 角, 時 or 源[5], *源[6:]]

    def 搬的們(self) -> list:
        return [f for f in self.出 or self.事們 if 拿(f[0]).搬東西]

    @staticmethod
    def 那筆的數(f) -> str:
        return f'⟨{f[1]}⟩'

    def 同一種(self, 物們) -> bool:

        def 哪種(x):
            有 = self.提過.get(x)
            if not 有 or '·' in 有.字:
                return 有.字.split('·')[1] if 有 else '個'
            量, of, _ = 有.字.partition(' of ')
            return 量 if 有.類 in ('錢', '時間', '單位') and (of or not _是容器(量)) else '個'
        return len({哪種(x) for x in 物們}) <= 1

    def 同類(self, 要: str, 有們) -> list:
        return _同類(要, 有們, self.提過)

    def 算是(self, 要: str, 有: str) -> bool:
        if 要 != 有 and any((拿(f[0]).比兩樣東西(f, 要, 有) for f in self.帳.事實)):
            return False
        if 要 != 有 and self._並排說的(要, 有):
            return False
        return bool(self.同類(要, [有]) or _也算那種(要, [有], self.提過))

    def _並排說的(self, 甲: str, 乙: str) -> bool:
        if 甲 not in self.提過 or 乙 not in self.提過 or self.叫(甲).lower().split()[-1:] == self.叫(乙).lower().split()[-1:]:
            return False
        換 = lambda f: self.換(f, self.帳.填)
        說 = lambda o: {(f[1].split('.')[0], f[0], *換(f)[3:5 if f[0] in ('移轉', '率') else 4], self.動詞(f)) for f in self.帳.事實 if f[0] in ('量', '移轉', '率', '裝載') and f[1] in self.源們 and ('x' not in map(str, f)) and (換(f)[5 if f[0] in ('移轉', '率') else 4] == o)}
        return bool(說(甲) & 說(乙))

    def 格們(self, 人, 物) -> list:
        if 物 not in self.提過:
            raise 分不清('問的是哪一樣東西，沒對上')
        全 = list(dict.fromkeys((g for f in self.事們 for g in _帳格(f))))
        只一個 = all((str(self.帳.填.get(v, v)) == '1' for f in self.事們 for _, o in _帳格(f) if o == 人 for v in [f[6] if f[0] == '移轉' else f[5] if f[0] == '量' else '']))
        if any((o == 人 for _, o in 全)) and (not 只一個) and (人 not in self.__dict__.get('乘過幾隻', {}).values()) and (not __import__('概念.行成事實_各拿自己的', fromlist=['乘好了']).乘好了(人, self.事們, self)) and (not any(([*f[3:5]] == [人, 物] and self.角色(f) == '算的' for f in self.事們))):
            raise 分不清(f'{self.叫(人)} 有好幾個，寫的是每一個還是全部')
        有 = [o for p, o in 全 if p == 人]
        格 = lambda o: f'{人}.{o}@t{self.現}'
        是錢 = self.提過[物].類 == '錢' and (not __import__('換成問的單位').是硬幣(self.提過[物].字))
        if 是錢 and (別種 := [o for o in 有 if o != 物 and self.提過[o].類 == '錢' and (' ' not in self.提過[o].字)]):
            raise 分不清(只算到一份(f'{self.叫(人)} 還有 {self.叫(別種[0])}，要先換算', [格(物)] if 物 in 有 else []))
        if 是錢 and (幣 := [o for o in 有 if self.提過[o].類 != '錢' and __import__('換成問的單位').倍(__import__('是誰的').詞頭(self.提過[o].字), self.提過[物].字)]):
            raise 分不清(只算到一份(f'{self.叫(人)} 還有 {self.叫(幣[0])}，也是錢，要先換算', [格(物)] if 物 in 有 else []))
        if (盒外 := __import__('事實_量').盒外的也算(人, 物, 有, self)):
            return [*map(格, 盒外)]
        出 = self.同類(物, 有)
        進出 = {f[5] for f in self.事們 if 拿(f[0]).搬東西 and 人 in f[3:5]}
        漏 = _也算那種(物, [o for o in 有 if o not in 出 and (物 not in 出 or o in 進出)], self.提過, 出)
        if 物 not in 出 and (出 or 漏) and (因 := self._沒說在哪(人, 物, [*出, *漏])):
            raise 分不清(因)
        import 是誰的
        if 物 not in 有 and (說不準 := next((o for o in 有 if 是誰的.多說了樣子(self.叫(o), self.叫(物)) and 是誰的.說不準在不在裡面(o, 物, self.提過)), '')):
            raise 分不清(題目沒說(f'{self.叫(說不準)} 是不是 {self.叫(物)}，沒說'))
        if 物 not in 有 and (出 or 漏):
            if (說不準 := next((o for o in 有 if o not in 出 + 漏 and (not any((拿(f[0]).說每一個 and f[4] == o and str(f[6]).isdigit() for f in self.帳.事實))) and 是誰的.說不準在不在裡面(o, 物, self.提過)), '')):
                raise 分不清(f'{self.叫(說不準)} 算不算 {self.叫(物)}，說不準')
            from 常識 import 集合
            箱們 = {f[7] for f in self.事們 if f[0] == '率' and len(f) > 7 and (f[5] in {*出, *漏})}
            if (說不準 := next((f[5] for f in self.事們 if f[0] == '率' and len(f) > 7 and (f[7] in 箱們) and (f[5] in self.提過) and (f[5] not in {*出, *漏}) and (集合.總稱怎麼說(self.叫(f[5]), self.叫(物)) == '疑')), '')):
                raise 分不清(f'{self.叫(說不準)} 算不算 {self.叫(物)}，說不準')
            有主 = {o for p, o in 全 if p in self.提過 and p != o and (self.提過[p].類 == '人' or not _也算那種(物, [p], self.提過))}
            if (沒接上 := next((x for f in self.事們 if not 拿(f[0]).搬東西 for x in f[3:5] if isinstance(x, str) and x in self.提過 and (self.提過[x].類 not in ('人', '組織', '地方')) and (x not in 有主) and _也算那種(物, [x], self.提過)), '')):
                raise 分不清(f'{self.叫(沒接上)} 也算 {self.叫(物)}，有幾個沒接上')
        if 漏:
            self.各份 = [*([' + '.join(map(格, 出))] if 出 else []), *map(格, 漏)]
        出 = [*出, *漏]
        return [*map(格, 出)]

    def _沒說在哪(self, 處, 物, 這裡: list) -> str:
        if 處 != 那裡 and self.提過[處].類 in ('人', '動物', '組織'):
            return ''
        格們 = dict.fromkeys((g for f in self.事們 for g in _帳格(f)))
        別 = [f'{p}.{o}@t{self.現}' for p, o in 格們 if (p == 那裡 if 處 != 那裡 else p in self.提過 and p != 那裡 and (self.提過[p].類 not in ('人', '動物', '組織'))) and o != 物 and (o not in 這裡) and self.算是(物, o)]
        return 只算到一份(f'還有別的 {self.叫(物)}，沒說在不在 {self.叫(處)}', [' + '.join((f'{處}.{o}@t{self.現}' for o in 這裡)), ' + '.join(別)]) if 別 else ''

    def 加起來(self, 對: list) -> tuple:
        出 = [self.格們(*x) for x in 對]
        叫法, 全 = (__import__('概念.換個叫法', fromlist=['湊出']), [g for f in self.事們 for g in _帳格(f)])
        出 = [[x] if (x := (叫法.每樣都算(self, *y, 全) or (not g and 叫法.湊出(self, *y, 全)))) else g for y, g in zip(對, 出)]
        if (缺 := next((x for x, g in zip(對, 出) if not g), None)):
            return (None, f'表上沒有 {self.叫(缺[0])} 的 {self.叫(缺[1])}')
        格 = list(dict.fromkeys(sum(出, [])))
        return (格[0] if len(格) == 1 else ' + '.join((f'({g})' for g in 格)), '')

    def 還有幾個(self, 人: str, 物: str) -> tuple:
        import 交模擬算
        import 指揮 as 主指揮
        帳 = 指揮帳(self.前)
        if 帳.未定 or not any(((人, 物) in _帳格(_換(f, 帳.填)) for f in 帳.事實)):
            return (None, False)
        try:
            事們 = _攤成事([_換(f, 帳.填) for f in 帳.事實], 看(帳, _源們(self.前)))
        except 分不清:
            return (None, False)
        r = 主指揮.收事實交模擬('', _成簿(事們, 帳.提過, f'{人}.{物}@t{帳.t}', _源們(self.前)))[2]
        return (交模擬算.轉成分數(r.get('值')) if r.get('判') == '答' else None, any(((人, 物) in 拿(f[0]).少掉(f[3:]) for f in 事們)))

class 寫簿:

    def __init__(self, 簿, 事們=(), 問='', 角色=None):
        self.簿, self.見, self.事們, self.角色, self.記, self.數, self.等 = (簿, set(), 事們, 角色, {}, {}, {})
        self.要的 = set(re.findall('⟨(.+?)⟩', f'{問} {事們}'))

    def 要數(self, 號) -> bool:
        return 號 in self.要的

    def 記數(self, 號, 值):
        if (名 := self.等.pop(號, None)):
            if isinstance(值, str):
                __import__('事實_比較').一樣(self, 名, 值)
            else:
                self.簿.量名[名] = 值
            值 = 名
        if self.要數(號) and (not isinstance(值, str)):
            名 = self.簿.新量名('數')
            self.簿.量名[名], 值 = (值, 名)
        self.數[號] = 值

    def 值(self, v):
        if (m := re.fullmatch('⟨([^⟨⟩]+)⟩', str(v))):
            if m[1] not in self.數:
                self.數[m[1]] = self.等[m[1]] = self.未知('數')
            return self.數[m[1]]
        if re.fullmatch('k\\d+', str(v)):
            self.簿.量名[v] = None
        return F(v) if re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', str(v)) else v

    def 未知(self, 頭: str) -> str:
        名 = self.簿.新量名(頭)
        self.簿.量名[名] = None
        return 名

    def 寫(self, 種, 號, t, *參):
        self.簿.事實.append((種, 號 or f'P{len(self.簿.事實)}', t, *參))

    def 開帳(self, 格們, 可補0=True):
        for 格 in 格們:
            if 格 not in self.見:
                名 = self.未知('起')
                self.簿.量角色[名] = {'預設候選': True} if 可補0 else {}
                self.寫('量', None, 0, *格, 名)
                self.見.add(格)

def _用性質(f: list, 提過: dict):
    表, 質 = (語.版本表()['性質'], 性質(f))
    if any((表[k].get('不進帳') for k in 質)):
        return None
    尾 = '·'.join((詞形.幹(v.lower()) or v.lower() for k, v in 質.items() if 表[k].get('分開記')))
    if not 尾:
        return f
    格們 = [x for x in f if not (是性質(x) and 表[x[1]].get('分開記'))]
    換 = {}
    for _, o in _帳格(格們):
        if o in 提過:
            換[o] = o + 尾.replace('·', '')
            提過[換[o]] = 提過[o]._replace(號=換[o], 字=f'{提過[o].字}·{尾}')

    def 改(x):
        return [改(y) for y in x] if isinstance(x, list) else 換.get(x) or re.sub('(?<=\\.)(.+?)(?=@)', lambda m: 換.get(m[1], m[1]), x)
    return [*格們[:3], *(改(x) for x in 格們[3:])]

def _合起來那群(f: list) -> tuple:
    格們 = 拿(f[0]).帳格(f[3:]) if f[0] == '加總' and isinstance(f[4], list) and all(('.' in str(x) for x in f[4][1:])) else []
    物們 = {o for _, o in 格們}
    return ({p for p, _ in 格們}, 物們.pop()) if len(物們) == 1 and len({p for p, _ in 格們}) == len(格們) > 1 else (set(), '')

def _總是一起的(事們: list, 問: list, 提過: dict) -> dict:
    群 = 問[3] if len(問) > 3 and '+' in str(問[3]) else 問[4] if len(問) > 4 and '+' in str(問[4]) else ''
    們 = 群.split('+') if 群 else []
    if not 們 or any((p not in 提過 or 提過[p].類 not in ('人', '動物') for p in 們)):
        return {}
    單獨 = [f for f in [*事們, 問] if any(({*們} & {*str(x).split('+')} and x != 群 for x in 攤(f[3:]))) and _合起來那群(f)[0] != {*們}]
    if any((not 拿(f[0]).是事件 or f is 問 for f in 單獨)) or any((群 in 攤(f[3:]) and 拿(f[0]).一個配幾個 for f in 事們)) or 拿(問[0]).看幾個人:
        return {}
    if not any((群 in 攤(f[3:]) for f in 事們)) and any((not any((p in str(x).split('+') for f in 事們 for x in 攤(f[3:]))) for p in 們)):
        return {}
    return {群: 們[0], **{p: 們[0] for p in 們 if 單獨}}

def _就是那裡(事們: list, 問: list, 提過: dict) -> dict:
    if len(問) != 6 or not isinstance(問[3], str) or 問[3] not in 提過 or (提過[問[3]].類 in ('人', '一群人', '動物')):
        return {}
    if any((f[0] == '份' and {w for w in 提過[問[3]].字.lower().split() if w.isalpha()} & {*str(f[5]).lower().split()} for f in 事們)):
        return {}
    種 = 提過[問[4]].類 if 問[4] in 提過 else ''
    用到 = {x for f in 事們 for x in 攤(f[3:])}
    if any((k not in 用到 and k not in 問 and (x.字 != 提過[問[3]].字) and (x.類 in ('物品', '地點', '容器', '組織', '地方')) for k, x in 提過.items())):
        return {}
    from 常識 import 集合
    if any((f[0] == '量' and f[4] in 提過 and (f[4] != 問[4]) and (str(f[5]) not in ('1', 'x')) and (提過[f[4]].字.lower() == 提過[問[3]].字.lower().split()[-1] or 集合.屬於(提過[問[3]].字.lower(), 提過[f[4]].字.lower())['值'] == 1) for f in 事們 if len(f) > 5)):
        return {}
    主們 = {p for f in 事們 for p, o in _帳格(f) if o not in 提過 or 提過[o].類 == 種} - {'外'}
    return {'那裡': 問[3]} if 主們 == {'那裡'} else {}

def _比的地方(事們: list, 問: list, 提過: dict) -> dict:
    處 = {f[3] for f in 事們 if f[0] == '比物' and f[3] in 提過 and (提過[f[3]].類 not in ('人', '一群人', '動物', '組織'))}
    別 = {p for f in 事們 if f[0] != '比物' for p, _ in _帳格(f)}
    if 處 <= {'那裡'} and len(別) == 1 and (問[3:4] == ['那裡']) and any((f[0] == '比物' and (f[3] == '那裡' or f[3].startswith('空')) for f in 事們)) and ((在 := 別.copy().pop()) in 提過) and (提過[在].類 not in ('人', '一群人', '動物', '組織')):
        return {'那裡': 在}
    return {'那裡': 處.pop()} if len(處) == 1 and 別 == {'那裡'} and (len(問) > 3) and (問[3] in ('那裡', *處)) else {}

def _那裡就是他的(事們: list, 問: list, 帳, 行們: list):
    提過 = 帳.提過
    if len(問) != 6 or 問[0] != '量' or 問[3] not in 提過 or (提過[問[3]].類 in ('人', '一群人', '動物')) or (問[4] not in 提過):
        return {}
    from 常識 import 集合
    算是 = lambda 甲, 乙: 集合.屬於(甲.lower(), 乙.lower())['值'] == 1
    處, 要的 = (提過[問[3]].字, 提過[問[4]].字)
    在 = {d['代號'] for d in 語.取欄(行們, '歸') if d['哪種'] in ('在哪', '收在') and 算是(d['值'], 處)}
    是它 = lambda o: o == 問[4] or (o in 提過 and 算是(提過[o].字, 要的))
    有的 = [f for f in 事們 if f[0] == '量' and 是它(f[4])]
    if len(有的) != 1 or 有的[0][1] not in 在 or 有的[0][3] not in 提過 or (有的[0][3] == 問[3]):
        return {}
    料, 處們 = (看(帳, _源們(行們)), {d['值'].split()[-1].lower() for d in 語.取欄(行們, '歸') if d['代號'] == 有的[0][1] and d['哪種'] == '在哪'})
    if 料.只知道一共({w for w in 處們 if 算是(w, 處)} or {處.split()[-1].lower()}, 料.並著的(處們, 有的[0])):
        return 題目沒說(f'{有的[0][5]} 是那幾處一共，{處} 裡幾個沒說')
    誰 = 有的[0][3]
    if any((問[3] in 攤(f[3:]) and (not (拿(f[0]).從誰到誰 and {f[3], f[4]} <= {問[3], 誰, '外'} and 是它(f[5]))) for f in 事們)):
        return {}
    if any((f[0] == '做量' and f[3] == 誰 and (f[5] in ('未定', '沒說') or 算是(f[5].split('·')[-1], 要的)) for f in 事們)):
        return {}
    沒寫誰 = {d['代號'] for d in 語.取欄(行們, '空') if d['缺'] == '人' and (not d['原字'])}
    原來 = {f[1]: f for f in 事實們(行們)}
    得到 = [(f, 原來.get(f[1], f)) for f in 事們 if len(f) > 5 and 拿(f[0]).從誰到誰 and (f[4] == 誰) and 是它(f[5])]
    拿出來 = {f[1] for f, 原 in 得到 if 原[3] in 沒寫誰 and 原[4] not in 沒寫誰}
    叫短 = {f[5]: 有的[0][4] for f in 事們 if len(f) > 5 and 拿(f[0]).從誰到誰 and (誰 in (f[3], f[4])) and (f[5] in 提過) and (not 是它(f[5])) and 算是(提過[有的[0][4]].字, 提過[f[5]].字)}
    if any((len({o for g in 事們 for o in 攤(g[3:]) if o != 短 and o in 提過 and 算是(提過[o].字, 提過[短].字)}) > 1 for 短 in 叫短)):
        return {}
    if (提過[誰].類 in ('人', '一群人') or 集合.屬於(提過[誰].字.lower(), 'person')['值'] == 1) and any((原[4] not in 沒寫誰 and f[1] not in 拿出來 for f, 原 in 得到)):
        return 題目沒說(f'{提過[誰].字} 後來多的那些有沒有放進 {提過[問[3]].字}，沒說')
    return {問[3]: 誰, **叫短, **({問[4]: 有的[0][4]} if 有的[0][4] != 問[4] else {}), **({'拿出來': 拿出來} if 拿出來 else {})}
最多變幾次 = 300

def _攤成事(事們: list, 料: 看) -> list:
    成對 = [(f, _用性質(f, 料.提過)) for f in 事們]
    料.旁 = [f for f, g in 成對 if not g]
    等 = sorted((g for _, g in 成對 if g), key=lambda f: int(f[2][1:]))
    出, 變過, 排過 = ([], set(), set())
    料.出 = 出
    while 等:
        f = 等.pop(0)
        料.還沒 = 等
        if (後 := 拿(f[0]).要等誰(f, 等)) and (排 := (str(f), *map(str, 等))) not in 排過:
            排過.add(排)
            等.insert(等.index(後) + 1, f)
            continue
        排過.clear()
        if (變 := _請(f, 拿(f[0]).變成, f, 料)) != [f]:
            if str(f) in 變過 or len(變過) >= 最多變幾次:
                raise 分不清(f'{f[1]} 說的是哪一個，換來換去定不下來')
            變過.add(str(f))
            等 = sorted(變 + 等, key=lambda f: int(f[2][1:]))
            continue
        出.append(f)
        for p, o in _帳格(f):
            料.有.setdefault(p, []).append(o) if o not in 料.有.get(p, ()) else None
    return 出

def _也算那種(要: str, 有們, 提過: dict, 已有=()) -> list:
    import 是誰的
    出 = [o for o in 有們 if o in 提過 and 要 in 提過 and (提過[o].類 not in ('錢', '時間', '單位') or 是誰的.問硬幣也算(提過[o].字, 提過[要].字)) and (是誰的.算在裡面(o, 要, 提過) or 是誰的.裝的是一種(提過[o].字, 提過[要].字) or 是誰的.詞頭(提過[o].字) in (提過[要].字.lower(), 詞形.幹(提過[要].字.lower())))]
    from 常識 import 集合
    漏 = [o for o in 有們 if o in 提過 and 要 in 提過 and (o not in 出) and 集合.怎麼換(提過[o].字.lower()) and 是誰的.算在裡面(o, 要, 提過, True)]
    if {提過[o].字.lower().split()[0] for o in 出} <= {提過[o].字.lower().split()[0] for o in 漏}:
        出 = [*出, *漏]
    出 += [o for o in 有們 if o in 提過 and 要 in 提過 and (o not in 出) and (提過[要].類 == 提過[o].類 == '單位') and (提過[o].字.lower().startswith(提過[要].字.lower() + ' of ') or 是誰的.裝的是一種(提過[o].字, 提過[要].字))]
    if 要 in 提過 and 提過[要].類 == '單位' and (' of ' in 提過[要].字.lower()):
        量, _, _ = 提過[要].字.lower().partition(' of ')
        if (異 := next((o for o in 有們 if o in 提過 and o not in 出 and (提過[o].類 == '單位') and (' of ' in 提過[o].字.lower()) and (提過[o].字.lower().partition(' of ')[0] != 量) and 是誰的.裝的是一種(f"{量} of {提過[o].字.lower().partition(' of ')[2]}", 提過[要].字)), None)):
            raise 分不清(f'還有 {提過[異].字}，單位不同，要先換算')
        if (沒量 := next((o for o in 有們 if o in 提過 and o not in 出 and (提過[o].類 != '單位') and (' of ' not in 提過[o].字) and 是誰的.裝的是一種(f'{量} of {提過[o].字.lower()}', 提過[要].字)), None)):
            raise 分不清(題目沒說(f'{提過[沒量].字} 也算，有多少沒說'))
    if (疊 := next(((a, b) for a in 出 for b in (*出, *(x for x in 已有 if x != 要)) if a != b and ' ' not in 提過[b].字 and 是誰的.算在裡面(a, b, 提過)), None)):
        raise 分不清(題目沒說(f'{提過[疊[0]].字} 是不是那些 {提過[疊[1]].字} 裡的，沒說'))
    from 常識.兩半 import 只說了一種人, 另一種
    if len(出) == 1 and (另 := 另一種(提過[出[0]].字.lower(), 提過[要].字.lower())) and (not any((x.字.lower().split()[-1:] == [另] for x in 提過.values()))):
        raise 分不清(題目沒說(f'只說了 {提過[出[0]].字} 有幾個，{另} 有幾個沒說'))
    if len(出) == 1 and 提過[出[0]].類 == 提過[要].類 == '人' and 只說了一種人(提過[出[0]].字.lower(), 提過[要].字.lower()) and (not any((x.類 == '人' and k not in (要, 出[0]) and x.字.islower() for k, x in 提過.items()))):
        raise 分不清(題目沒說(f'只說了 {提過[出[0]].字} 有幾個，還有沒有別的 {提過[要].字} 沒說'))
    return 出

def _同類(要: str, 有們, 提過: dict) -> list:
    if (沒 := [x for x in (要, *有們) if x not in 提過]):
        raise 分不清(f'「{沒[0]}」是哪樣東西，沒說')
    import 是誰的
    from 常識 import 集合
    名 = 提過[要].字.lower() if 要 in 有們 else 集合.去掉真的(提過[要].字.lower())
    算 = lambda x: x != 要 and (not 名.isascii()) and (提過[x].類 == 名 or 是誰的.小類(提過[x].字, 名))
    細 = [x for x in 有們 if x != f'{要}·非' and (算(x) or (提過[x].字.lower().endswith(' ' + 名) and (' of ' in 名 or ' of ' not in 提過[x].字)))]
    _, 不算, 難說 = 集合.問的是哪些(提過[要].字.lower(), [提過[x].字 for x in {要} & {*有們} | {*細}])
    if 難說:
        raise 分不清(f"{'、'.join(難說)} 算不算 {名}，沒說")
    細 = [x for x in 細 if 提過[x].字 not in 不算]
    if (裝 := ([x for x in 有們 if ' of ' not in 名 and 提過[x].字.lower().endswith(' of ' + 名)] if 要 in 有們 or 細 else [])):
        raise 分不清(f"{'、'.join((提過[x].字 for x in 裝))} 裡有幾個沒說")
    另 = [x for x in 細 if 同名.是另一個(提過[x].字, 名)] if 要 in 有們 else []
    細 = [x for x in 細 if x not in 另]
    if 要 in 有們 and 細:
        raise 分不清(f"{提過[要].字} 和 {'、'.join((提過[x].字 for x in 細))} 是分開的還是包在裡面")
    return [要, *另] if 要 in 有們 else 細

def _成簿(事們: list, 提過: dict, 問: str, 源們: dict):
    import 思考迴圈 as T
    import 思考迴圈_翻成交換格式 as 翻
    簿 = 翻._簿(T)
    for x in 提過.values():
        冊 = 簿.人 if any((x.號 == p for f in 事們 for p, _ in _帳格(f))) else 簿.物
        冊[x.字 if 冊.get(x.字, x.號) == x.號 else f'{x.字}·{x.號}'] = x.號
        if x.類 == '錢' and (not x.字.isascii()):
            簿.物註[x.號] = '可分'
        if x.類 == '單位' and ' ' not in x.字 and _是容器(x.字):
            簿.物註[x.號] = '不可分'
        if x.類 == '單位' and ' of ' in x.字:
            簿.物註[x.號] = '可分'
    寫 = 寫簿(簿, 事們, 問, lambda f: 源們[f[1]][4])
    for f in sorted(事們, key=lambda f: int(f[2][1:])):
        _請(f, 拿(f[0]).入簿, f[1], int(f[2][1:]), f[3:], 寫)
        寫.見 |= set(_帳格(f))
    簿.無起始0 = set(簿.物.values())
    句的 = {}
    for f in 事們:
        句的.setdefault(int(f[1][1:].split('.')[0]), []).append(getattr(拿(f[0]), '只說要的', False))
    簿.只說要的 = {k for k, 們 in 句的.items() if all(們)}
    簿.問 = re.sub('⟨.+?⟩', lambda m: 寫.值(m[0]), 問)
    return 簿

def _兩種單位說一個量(表上: list, 要: list, 提過: dict) -> str:
    from 換成問的單位 import 倍, 是硬幣
    import 是誰的
    單 = lambda h: 是誰的.詞頭(提過[h].字)
    裝 = lambda h: 提過[h].字.partition(' of ')[2]
    句 = lambda f: f[1].split('.')[0]
    問的 = [x for x in 要[3:] if isinstance(x, str) and x in 提過 and (not 是硬幣(單(x)))]
    for f in 表上:
        for g in 表上:
            if f[0] != g[0] or f[1] == g[1] or 句(f) != 句(g) or (len(f) != len(g)):
                continue
            差 = [(a, b) for a, b in zip(f[3:-1], g[3:-1]) if a != b]
            if len(差) == 1 and all((isinstance(x, str) and x in 提過 for x in 差[0])) and (差[0][0] in 問的) and (len({*map(裝, 差[0])} - {''}) < 2) and (倍(單(差[0][1]), 單(差[0][0])) not in (None, 1)):
                return 只算到一份(f'{提過[差[0][1]].字} 也是同一個量，要先換成 {提過[差[0][0]].字}，還不會', [str(f[-1])])
    return ''

def _合好了(帳, 表上: list, 群: str, 要: list) -> bool:
    源們 = _源們(帳.行們)
    時 = None
    if 要[0] == '加總':
        格 = next((str(x) for 部 in 要 if isinstance(部, list) and 部[:1] == ['部'] for x in 部[1:] if str(x).startswith(f'{群}.')), '')
        (誰, _, 量), 時 = (格.partition('@')[0].partition('.'), 格.partition('@t')[2])
        要 = ['量', *要[1:3], 誰, 量]
    單 = 要[5] if 要[0] == '率' else 要[4] if 要[0] == '量' else str(要[6]).strip('"') if 要[0] == '量值' and len(要) > 6 else ''
    單 = 詞形.單((帳.提過[單].字 if 單 in 帳.提過 else 單).lower())
    return any((f[0] == '量' and f[3] == 群 and (f[4] in 帳.提過) and (詞形.單(帳.提過[f[4]].字.lower()) == 單) and (源們.get(f[1], [''] * 5)[4] == '算的') and (not (時 and str(f[2])[1:].isdigit() and (int(f[2][1:]) > int(時)))) for f in 表上))

def _一個還是一群(帳, 表上: list, 要: list, 問句: str) -> str:
    if 接基本行.是中文(問句) and '合計' in 帳.問法:
        return ''
    if not 拿(要[0]).分單複 or 拿(要[0]).自己數幾個(要, 帳.問法) or re.search('(?i)\\b(?:each|every|per)\\b', 問句):
        return ''
    多 = {}
    for k, 們 in 帳.提到們:
        for x in 們:
            多.setdefault((k, x.號), set()).add(x.多)
    主角 = lambda f: {p for p, _ in _帳格(f)} | {x for x in f[3:4] if isinstance(x, str)}
    問句號 = max((k for k, _ in 多), default=0)
    for p in 主角(要) & {*帳.提過}:
        if 帳.提過[p].類 not in ('人', '動物', '容器') or 帳.提過[p].字[0].isupper() or (問句號, p) not in 多:
            continue
        if True in 多[問句號, p] and _合好了(帳, 表上, p, 要):
            continue
        if any((x.號 != p and 同名.底名(x.字) == 同名.底名(帳.提過[p].字) for x in 帳.提過.values())):
            continue
        if re.search('(?i)\\b(?:one|1|a single) [a-z]+', 問句) and any((拿(f[0]).切開 and '等分' in f and (p in f) for f in 表上)):
            continue
        說過 = {v or 同名.底名(性質(f).get('每個', '').strip('"')) == 同名.底名(帳.提過[p].字) or any((是性質(x) and x[1] == '每個' and (同名.底名(x[2].strip('"')) == 同名.底名(帳.提過[p].字)) for x in f)) for f in 表上 if p in 主角(f) for v in 多.get((int(f[1][1:].split('.')[0]), p), ())}
        if 說過 and (not 說過 & 多[問句號, p]):
            return f"題目說的是{('一群' if True in 說過 else '一個')} {帳.提過[p].字}，問的是{('一群' if True in 多[問句號, p] else '一個')}"
    return ''

def _又一次(誰: str, 表上: list, 題: str) -> str:
    from 基本.查 import 字的用處
    進 = next((f for f in 表上 if 拿(f[0]).搬東西 and f[4] == 誰), None)
    句們 = 切題(題)[0] if 進 and 接基本行.中文題(題) else []
    n = int(進[1][1:].split('.')[0]) if 句們 else 0
    if n >= len(句們):
        return ''
    基 = 接基本行.基本行(句們[n])
    數過 = {d['跟'] for d in 語.取欄(基, '數')}
    頭一件 = next((f for f in 表上 if 拿(f[0]).是事件)) is 進
    return next((d['修'] for d in 語.取欄(基, '修') if 頭一件 and '又做一次' in 字的用處(d['修']) or (d['修'] == '多' and d['號'] in 數過)), '')

def _漏的數(題: str, 問: str, 行們: list, 問行們: list, 找們: list) -> str:
    英文題 = not re.search('[一-鿿]', 題)

    def 數出(句):
        if 英文題:
            句 = re.sub('[一-鿿]', ' ', str(句))
        return [d for d in 數們(句) if d.值 not in (None, 'x')]

    def 格裡的數(w):
        if w.lower() in ('no', 'none'):
            return [數字(0, w, '0')]
        if not re.search('[一-鿿]', w) or not 接基本行.是中文(w):
            return [d for d in 數出(題) + 數出(問) if d.字 == w][:1] or 數出(w)
        from 常識 import 中文數
        值 = 中文數.值(w)
        return 數出(w) if 值 is None else [數字(0, w, str(值))]

    def 寫了(行, 依):
        return [d.值 for 源 in _源們(行).values() for 格, _, w in _文們(源) if 依 or 格 != '依' or w.lower() == 'one' or 鐘點(w) for d in 格裡的數(w)]

    def 拆出來(行):
        return [str(F(n)) for d in 語.取欄(行, '拆') for n in re.findall('\\d+(?:/\\d+|\\.\\d+)?', re.sub('@\\d+', '', d['補的']))]
    拆的 = 拆出來([*行們, *問行們])
    丟了 = [x.值 for d in 語.取欄(行們, '丟') for x in 數出(d['丟的'])]
    丟了 += [x.值 for d in 語.取欄(行們, '選') if d['代號'] == '成對的那一件' for x in 數出(d['根據'].split('：', 1)[-1])]
    import 拆價
    丟了 += [str(n) for n in 拆價.換算過的數(題)]
    幾人 = {F(d['填了'].count('+') + 1) for d in 語.取欄(問行們, '填') if '+' in d['填了']}
    幾人 = [d.值 for d in 數出(題) if re.match(' of them\\b[^.]*\\?', 題[d.位 + len(d.字):]) and F(d.值) in 幾人]
    換掉 = [x for d in 語.取欄(問行們, '丟') if d['為什麼'].startswith('換成 ') for x in (__import__('collections').Counter((x.值 for x in 數出(d['丟的']))) - __import__('collections').Counter((y.值 for y in 數出(d['為什麼'].split('（')[0])))).elements()]

    def 哪一個(行):
        return [d['值'] for d in 語.取欄(行, '歸') if d['哪種'] == '說一個']
    for 文, 有 in ((題, 寫了([*行們, *問行們], True) + 拆的 + 丟了 + 幾人 + 換掉 + 哪一個([*行們, *問行們])), (問, 寫了(問行們, False) + 換掉 + 哪一個(問行們) + 拆出來([x for x in 問行們 if x.startswith('拆｜') and '值=' in x]))):
        for d in 數出(文):
            if d.值 in 有:
                有.remove(d.值)
            elif not any((拿(要[0]).算用到(d.字, 問, 要) for 要 in 找們)):
                return d.字
    return ''

def _不明是誰(帳, 全: list) -> set:
    空們 = {d['代號']: d for d in 語.取欄(全, '空')}
    缺 = {代: d['缺'] for 代, d in 空們.items()}
    出 = {代 for 代, 們 in 帳.未定.items() if 不明 in 們}
    人們 = [x for x in 帳.提過.values() if x.類 == '人']
    for 代 in sorted(出):
        格 = [帳.填.get(x, x) for f in 帳.事實 if 代 in 攤(f) for x in 攤(f[3:])]
        if 缺[代] == '人' and 空們[代]['原字'] and (len(人們) == 1) and 人們[0].字[0].isupper() and (人們[0].號 not in 格) and 補空格.分類別(空們[代], [(人們[0].號, '整題只有這個人')], 帳.提過):
            帳.未定[代] = [人們[0].號]
            出 = 出 - {代}
            continue
        if 缺[代] == '東西' and len((後面說 := {h for f in 帳.事實 if 代 in 攤(f) for h in 拿(f[0]).後面才說(f, 代, 帳)})) == 1:
            帳.未定[代] = [*後面說]
            出 = 出 - {代}
            continue
        帳.提過[不明 + 代] = 提(不明 + 代, 語.版本表()['缺'][缺[代]][0], 'someone' if 缺[代] == '人' else 'something', -1)
        數過 = {帳.填.get(o, o) for g in 帳.事實 for _, o in _帳格(g)} if 缺[代] == '東西' else set()
        帳.未定[代] = [不明 + 代] + [x.號 for x in 帳.提過.values() if (x.類 in 語.版本表()['缺'][缺[代]] or x.號 in 數過) and x.號 not in 格 and (not x.號.startswith(不明))]
    return 出

def 查(行們: list, 問行們: list, 題: str, 到=None) -> dict:
    行們, 問行們 = __import__('整理_每次存提').過了多久(行們, 問行們)
    if 語.取欄(行們, '展開'):
        交接 = __import__('交接')
        行們 = 交接.運算投影(交接.問那件事就看原話(行們, 問行們))
    果 = _查(行們, 問行們, 題, 到)
    if 果['判'] == '答' or not any((w in 果['因'] for w in 字表()['對不起來'])):
        return 果
    成 = []
    for i, x in enumerate(行們):
        d = 語.取欄([x], '填')[0] if 語.種類(x) == '填' else {}
        for 另 in str(d.get('候選') or '').split()[1:]:
            又 = _查([*行們[:i], 語.行('填', d['代號'], 另, 裡面裝的, '', 指揮), *行們[i + 1:]], 問行們, 題, 到)
            if 又['判'] == '答':
                成.append({**又, '選': [*又['選'], 語.行('選', d['代號'], 另, f"當成 {d['填了']} 算不通（{果['因']}）", 指揮)]})
    return 成[0] if 成 and len({str(r['答']) for r in 成}) == 1 else 果

def _整理算的(f, 料) -> bool:
    return f[1] in {d['號'] for d in 語.取欄(料.帳.行們, '衍生')}

def _查(行們: list, 問行們: list, 題: str, 到=None) -> dict:
    import 交模擬算
    import 指揮 as 主指揮

    def 拒(因):
        return {'判': '拒', '答': None, '因': 因, '選': [], '表': ''}
    import 換成問的單位
    帳 = 指揮帳([*行們, *問行們])
    if (那些 := 換成問的單位.說的就是那些([_換(f, 帳.填) for f in 帳.事實], 帳.提過, _帳格)):
        try:
            行們, 問行們 = (換成問的單位.整批的價(們, 事實們(們), 帳.提過, _源們(們), 那些, lambda f: _哪一句(f, 行們, 題)) for 們 in (行們, 問行們))
        except 分不清 as e:
            return 拒(str(e))
        行們, 問行們 = ([re.sub('|'.join(map(re.escape, 那些)) + '(?![A-Z0-9])', lambda m: 那些[m[0]], x) if x.startswith(('(', '填｜')) and (not x.startswith('(源 ')) else x for x in 們] for 們 in (行們, 問行們))
    import 那幾個是誰
    if (兩台 := 那幾個是誰.是哪幾個([_換(f, 帳.填) for f in 帳.事實], 帳.提過)):
        行們, 問行們 = (那幾個是誰.換(行們, 兩台), 那幾個是誰.換(問行們, 兩台))
        問行們 = [*問行們, *那幾個是誰.填他們(行們, 問行們, 帳.填, 兩台)]
        帳 = 指揮帳([*行們, *問行們])
    行們, 問行們 = (__import__('事實_一段一段').都記成多了幾個(們, [_換(f, 帳.填) for f in 帳.事實], 帳.提過, 帳.填) for 們 in (行們, 問行們))
    問行們 = __import__('事實_一段一段').問做了幾個(問行們, [_換(f, 帳.填) for f in 帳.事實], 帳.提過, 帳.填)
    全 = [*行們, *問行們]
    帳, 源們 = (指揮帳(全), _源們(全))
    帳.哪一句 = lambda f: _哪一句(f, 全, 題)
    表上 = [_換(f, 帳.填) for f in 事實們(行們)]
    找們 = [_換(f, 帳.填) for f in 事實們(問行們) if {'x', '-x'} & set(攤(f))]
    if (漏 := _漏的數(題, next((q['原問句'] for q in 語.取欄(問行們, '問法')), ''), 行們, 問行們, 找們)):
        return 拒(f'題裡的「{漏}」沒寫進表，也沒說為什麼沒用')
    if len(找們) > 1:
        找們 = next((z for 種 in 全部() if (z := 種.挑問的(找們, 表上))), 找們)
    if len(找們) != 1:
        return 拒('問句讀不出要找哪一格')
    import 是誰的
    找們 = [是誰的.叫短了(找們[0], 表上, 帳.提過)]
    別人做, 留下 = 是誰的.不是他做的(表上, 找們[0], 帳.提過, next((q['原問句'] for q in 語.取欄(問行們, '問法')), ''))
    if 別人做:
        return {**拒(別人做), '說了算': 別人做, '題目沒說': True}
    if 留下 != 表上:
        表上, 帳.事實 = (留下, [*留下, *找們])
    from 常識 import 在那裡的身分
    if (哪種 := 在那裡的身分.是哪一種沒說(表上, 找們[0], 帳.提過)):
        return {**拒(哪種), '說了算': 哪種, '題目沒說': True}
    if isinstance((換好 := 在那裡的身分.換成(表上, 找們[0], 帳.提過, lambda f: str(源們[f[1]][4]) if f[1] in 源們 else '')), str):
        return {**拒(換好), '說了算': 換好, '題目沒說': True}
    if (走進來的 := (換好 != (表上, 找們[0]))):
        表上, 找們 = (換好[0], [換好[1]])
        帳.事實 = [*表上, *找們]
    import 事實_移轉
    import 放在別處
    發的, 剩表 = 事實_移轉.問發了幾個(找們[0], 表上, 看(帳, 源們))
    if 發的 is not 找們[0]:
        找們, 表上 = ([發的], 剩表)
        帳.事實 = [*表上, *找們]
    放好的 = 放在別處.重排(表上, 找們[0], 帳, 行們, 問行們, 源們, 題)
    if isinstance(放好的, 題目沒說):
        return {**拒(放好的), '說了算': 放好的, '題目沒說': True}
    if isinstance(放好的, str):
        return 拒(放好的)
    能負 = set()
    if 放好的:
        表上, 問的, 能負, _ = 放好的
        找們, 帳.事實, 帳.放好了 = ([問的], [*表上, 問的], True)
    elif (那裡的 := __import__('概念.帶到哪裡', fromlist=['']).只看那裡(表上, 找們[0], 看(帳, 源們))) != (表上, 找們[0]):
        表上, 找們 = (那裡的[0], [那裡的[1]])
        帳.事實 = [*表上, *找們]
    if (做的 := __import__('事實_做量').問做出幾個(表上, 找們[0], 看(帳, 源們))) is not 找們[0]:
        帳.事實, 找們 = ([*(f for f in 帳.事實 if f[1] != 做的[1]), 做的], [做的])
    他的, 不清 = 是誰的.他的地方(找們[0], 表上, 帳)
    if 不清:
        return 拒(不清)
    表上 = [[*f[:3], *(他的.get(x, x) if isinstance(x, str) else x for x in f[3:])] for f in 表上]
    表上 = [f for f in 表上 if not (他的 and 拿(f[0]).搬東西 and (f[3] == f[4]))]
    if any((格 == '物' and w.lower().startswith('dozen ') for f in 找們 for 格, _, w in _文們(源們.get(f[1], [])))):
        return 拒('問的是幾打，還不會換')
    同問 = [_換(f, 帳.填) for f in 事實們(問行們) if f[0] != '早於' and (not {'x', '-x'} & set(攤(f)))]
    同問 = [f for f in 同問 if len(找們[0]) < 5 or 源們.get(找們[0][1], [''] * 5)[4] == '一起做' or f[1].split('.')[0] != 找們[0][1].split('.')[0] or (f[3] != 找們[0][-2]) or (sum((g[0] == '做量' and g[3] == f[3] for g in 同問)) > 1)]
    if any(('整件' in 源們[f[1]][4].split('·') for f in 同問)):
        from 概念 import 整件做完
        同問 = 整件做完.說過多大(找們[0], 同問, 表上, 看(帳, 源們), __import__('事實_做量')._單位)
    過了 = bool(同問) and all((源們[f[1]][4] == '過了' for f in 同問)) and any((拿(f[0]).跟著時間變 for f in 表上))
    from 概念 import 兩種混著
    沒用到 = f'問的那句還有「{同問[0][0]}」沒用到' if 同問 else ''
    只湊 = bool(同問) and (not 過了) and (not 拿(找們[0][0]).看同問) and (not any((拿(f[0]).用得到同問(找們[0], 同問, 看(帳, 源們)) for f in 表上)))
    只湊 = 只湊 and (not __import__('概念.幾個人做', fromlist=['問那幾個']).問那幾個(找們[0], 表上, 同問, 看(帳, 源們)))
    if 只湊 and (not 兩種混著.用得到(同問)):
        return 拒(沒用到)
    問事 = 到 is not None and 拿(找們[0][0]).可以只算一段
    if 到 is not None and (not 問事) and (到.點 is None or not 拿(找們[0][0]).說有多少):
        return 拒(到.因 or '問的是中間那個時候，不是問有幾個，還不會')
    末, 因們 = (指揮帳(行們).t, [])
    if (因 := _一個還是一群(帳, 表上, 找們[0], next((q['原問句'] for q in 語.取欄(問行們, '問法')), ''))):
        return 拒(因)
    沒主 = {d['代號'] for d in 語.取欄(全, '空') if d['缺'] == '人' and (not d['原字']) and (len(帳.未定.get(d['代號'], ())) > 1)}
    if 拿(找們[0][0]).是事件 and 找們[0][3] in 沒主 and any((f[0] == 找們[0][0] and f[3] in 沒主 and (f[4:-1] == 找們[0][4:-1]) for f in 表上)):
        return 拒('少掉的是誰的，沒說')
    只記 = {x for f in 帳.事實 if 拿(f[0]).不進帳 for x in 攤(f[3:])} - {x for f in 帳.事實 if not 拿(f[0]).不進帳 for x in 攤(f[3:])}
    帳.未定 = {k: v for k, v in 帳.未定.items() if k not in 只記}
    不明們 = _不明是誰(帳, 全)
    if (沒 := next((d for d in 語.取欄(全, '空') if d['缺'] == '東西' and 帳.未定.get(d['代號']) == [不明 + d['代號']]), None)):
        return 拒(f"動到的是什麼東西，沒說：{next((d['原句'] for d in 語.取欄(全, '未定') if d['代號'] == 沒['代號']))}")
    if math.prod(map(len, 帳.未定.values())) > 最多試幾種:
        return 拒(f"分不出是誰的太多，試不完：{語.取欄(全, '未定')[0]['原句']}")
    省們 = {d['代號'] for d in 語.取欄(行們, '空') if d['缺'] == '後面省了什麼'} & {*帳.未定}
    if not 同問:
        try:
            新表, 新問 = 是誰的.箱子們就是那裡([_換(f, 帳.填) for f in 表上], _換(找們[0], 帳.填), 帳)
        except 分不清 as e:
            return 拒(str(e))
        if 新問 != _換(找們[0], 帳.填) or 新表 != [_換(f, 帳.填) for f in 表上]:
            表上, 找們 = (新表, [新問])
            帳.事實 = [*表上, 新問]
    放 = {} if 同問 else _那裡就是他的([_換(f, 帳.填) for f in 表上], 找們[0], 帳, 全)
    if isinstance(放, 題目沒說):
        return {**拒(放), '說了算': 放, '題目沒說': True}
    拿出來 = 放.pop('拿出來', ())
    if not 同問 and 找們[0][0] in ('移轉', '做量'):
        if (缺 := 事實_移轉.合問缺日(找們[0], 表上, 看(帳, 源們, 問=True))):
            return {**拒(缺), '說了算': 缺, '題目沒說': True}
    if not 同問 and (併 := (_總是一起的(表上, 找們[0], 帳.提過) or _比的地方([_換(f, 帳.填) for f in 表上], 找們[0], 帳.提過) or _就是那裡([_換(f, 帳.填) for f in 表上], 找們[0], 帳.提過) or 放)):

        def 併起來(x):
            if isinstance(x, list) and x[:1] == ['加總'] and (群物 := _合起來那群(_換(x, 帳.填)))[0] and any(({*k.split('+')} == 群物[0] for k in 併)):
                return ['量', *x[1:3], next((v for k, v in 併.items() if {*k.split('+')} == 群物[0])), 群物[1], x[3], *x[5:]]
            return [併起來(y) for y in x] if isinstance(x, list) else 併.get(x, x)
        帳.填, 帳.未定 = ({k: 併.get(v, v) for k, v in 帳.填.items()}, {k: [併.get(v, v) for v in vs] for k, vs in 帳.未定.items()})
        自己給自己 = lambda f: 拿(f[0]).從誰到誰 and f[3] == f[4]
        if 併 is 放:
            處 = 找們[0][3]
            放好 = lambda f: [*f[:3], 處, '外', *f[5:]] if f[1] in 拿出來 else f if not 拿(f[0]).從誰到誰 or 處 not in (f[3], f[4]) else [*f[:3], *(['外', f[4]] if f[4] == 處 else [f[3], '外']), *f[5:]]
            帳.事實, 表上 = ([放好(f) for f in 帳.事實], [放好(f) for f in 表上])
        帳.事實, 表上, 找們 = ([f for f in 併起來(x) if not 自己給自己(_換(f, 帳.填))] for x in (帳.事實, 表上, 找們))

    def 算份(份們, 事們):
        for 份 in 份們:
            r = 主指揮.收事實交模擬(題, _成簿(事們, 帳.提過, 份, 源們))[2]
            少算.update([交模擬算.轉成分數(r['值'])] if r.get('判') == '答' else [])

    def 試(選):
        try:
            料 = 看(帳, 源們)
            料.同問 = [_換(f, 選) for f in 同問]
            湊好 = 兩種混著.整理(_換(找們[0], 選), 料)
            if 只湊 and (not 湊好):
                raise 分不清(沒用到)
            事們 = 料.事們 = 湊好[0] if 湊好 else _攤成事(__import__('總數又說一次').只留一次(切題(題)[0], [d['丟的'] for d in 語.取欄(行們, '丟')], [_換(f, 選) for f in 表上], _換(找們[0], 選), 料), 料)
            要 = 湊好[1] if 湊好 else next(iter(_攤成事([_換(找們[0], 選)], 看(帳, 源們, 問=True))), None)
            if not 要 and ['性質', '上限'] in 找們[0] and ('x' in 找們[0]):
                要 = _換(找們[0], 選)
            if not 要:
                raise 分不清('問的是號碼或最多裝幾個，還不會')
            要 = 要 if 湊好 else __import__('概念.那幾個在做', fromlist=['問做出來的']).問做出來的(要, 事們, 料)
            事們, 要 = (事們, 要) if 湊好 else __import__('概念.幾個人做', fromlist=['換人數']).換人數(事們, 要, 料)
            事們, 要 = (事們, 要) if 湊好 else __import__('概念.做到哪裡', fromlist=['同一件事']).同一件事(事們, 要, 料)
            事們, 要 = (事們, 要) if 湊好 else __import__('概念.裝袋有零頭', fromlist=['換']).換(事們, 要, 料)
            事們, 要 = (事們, 要) if 湊好 else __import__('概念.還有多少工作', fromlist=['換']).換(事們, 要, 料)
            事們, 要 = (事們, 要) if 湊好 else __import__('弄完的樣子').沒做的就是剩的(事們, 要, 料)
            for f in {f[0]: f for f in (*事們, 要)}.values() if not 湊好 else ():
                事們, 要 = _請(f, 拿(f[0]).整理, 事們, 要, 料)
            if (因 := _兩種單位說一個量(事們, 要, 帳.提過)):
                raise 分不清(因)
            if 到 is not None:
                事們 = __import__('到哪').付錢歸位(事們, (lambda t: t in 到.段) if 問事 else lambda t: t <= 到.點, 要, 料)
            料.事們 = 事們
            料.現 = 末 if 問事 else 到.點 if 到 is not None else 0 if 要[2] == 't0' else 料.那時(要, 表上, 末, next((q['原問句'] for q in 語.取欄(問行們, '問法')), ''))
            截時 = 到 is None and (not 問事) and (要[2] != 't0') and (料.現 < 末)
            料.現 = max(料.現, getattr(料, '後來', 0))
            for f in 表上:
                if f[1] not in getattr(料, '湊完了', ()) and (not _整理算的(f, 料)) and _用性質(f, 帳.提過) and (因 := _請(f, 拿(f[0]).沒算到, f, 要, 料)):
                    raise 分不清(題目沒說(f'{因}（{f[1]}）') if isinstance(因, 題目沒說) else 只算到一份(f'{因}（{f[1]}）', 因.各份) if isinstance(因, 只算到一份) else f'{因}（{f[1]}）')
            找的 = next((種 for 種 in 全部() if _請(要, 種.接手, 要, 事們, 料)), 拿(要[0]))
            if 問事:
                料.事們 = [f for f in 事們 if not 拿(f[0]).是事件 or int(str(f[2])[1:]) in 到.段]
                料.出, 料.問法 = ([], {*料.問法, '合計'})
            問, 不對 = _請(要, 找的.找, 要, 料.事們, 料) if not 湊好 else (str(湊好[0][0][5]), '')
        except 分不清 as e:
            問, 不對 = (None, e.args[0])
            算不出.append((dict(選), 不對))
        if not 問:
            因們.append(不對)
            if (份們 := getattr(不對, '各份', ())):
                算份(份們, 事們)
            return None
        簿 = _成簿(事們, 帳.提過, 問, 源們)
        簿.可負物 = 能負
        簿.拆自 = {int(d['號']): d['原句'] for d in 語.取欄(行們, '拆') if d['號'].isdigit()}
        _, 表, r = 主指揮.收事實交模擬(題, 簿)
        補零.update({f'{f[3]}.{f[4]}': 0 for f in 簿.事實 if f[0] == '量' and f[2] == 0 and ('預設0' in str(簿.量角色.get(f[5], {}).get('角色', '')))} if r.get('判') == '答' else {})
        v = 交模擬算.轉成分數(r.get('值')) if r.get('判') == '答' else None
        算份(getattr(料, '各份', ()), 事們)
        當作.update(dict.fromkeys(料.當作))
        時點.update({str(表): 料.時點} if hasattr(料, '時點') else {})
        if 截時:
            看時.add(str(表))
        return (v, 表, r.get('拒因') or r.get('判'))
    當作, 算不出, 補零, 時點, 少算, 看時 = ({}, [], {}, {}, set(), set())
    成 = 補空格.看問句(帳.未定, 試)
    if not 成:
        return {**拒(因們[0]), '少算': 少算 if all((isinstance(因, 只算到一份) for 因 in 因們)) else set(), **({'說了算': str(因們[0]), '題目沒說': True} if all((isinstance(因, 題目沒說) for 因 in 因們)) else {})}
    問東西 = [d['代號'] for d in 語.取欄(問行們, '空') if d['缺'] == '東西' and d['代號'] in 帳.未定]
    if (卡 := next((因 for 選, 因 in 算不出 for 代 in 問東西 if 選[代] not in {x[代] for x, _ in 成}), None)):
        return 拒(f'問的是哪一樣沒說，其中一樣算不出來：{卡}')
    是主的 = {f[3] for f in 帳.事實 if f[0] == '量'}
    人空 = [d['代號'] for d in 語.取欄(全, '空') if (d['缺'] == '人' or d['代號'] in 不明們 or (d['原字'] and d['代號'] in 是主的)) and d['代號'] in 帳.未定]
    問空 = {}
    if 因們 and all((isinstance(因, 沒做過) for 因 in 因們)):
        問空 = {d['代號'] for d in 語.取欄(問行們, '空')}
        人空 = [代 for 代 in 人空 if 代 not in 問空]
    本人們 = {**補空格.前面的他是(全, 帳), **補空格.本人是(全, 帳)}
    if (漏 := next((代 for 代 in 人空 if {選[代] for 選, _ in 成} not in (set(帳.未定[代]), {本人們.get(代)})), None)):
        們 = '、'.join(('和'.join((帳.提過[x].字 for x in h.split('+'))) for h in 帳.未定[漏]))
        return 拒(f"分不出是誰（{們}）：{next((d['原句'] for d in 語.取欄(全, '未定') if d['代號'] == 漏))}")
    對不起來 = 字表()['對不起來'][:None if 省們 else 1]
    全成 = 成
    成 = [x for x in 成 if not (any((w in str(x[1][2]) for w in 對不起來)) if x[1][0] is None else 省們 and x[1][0] < 0)] or 成
    成 = 補空格.說的是本人(補空格.他還是前一句的他(成, 全, 帳), 全, 帳)
    可負 = bool(能負) or any((看負(f, 帳) for f in 事實們(問行們) if (看負 := getattr(拿('量值' if f[0] == '量' else f[0]), '可以負', None))))
    if (壞 := next((r for _, r in 成 if r[0] is None or (r[0] < 0 and (not 可負))), None)):
        if 壞[0] is None and '未定' in str(壞[2]) and (因 := _動了幾個沒說(全, 帳, 問行們)):
            return {**拒(因), '說了算': '' if 語.取欄(全, '不懂') else 因}
        if 壞[0] is None and '未定' in str(壞[2]) and (not 語.取欄(全, '不懂')) and (因 := (_寫了些沒寫幾個(全, 帳, str(壞[2])) or _各幾個沒說(帳, 問行們) or _一起做的沒說(帳, 問行們) or ('還缺 起' in str(壞[2]) and _原來幾個沒說(帳, 問行們)))):
            return {**拒(因), '說了算': 因, '題目沒說': True}
        if 壞[0] is None and re.search('還缺 起|題目沒說原本', str(壞[2])) and (not 語.取欄(全, '不懂')) and (因 := _問起初可是沒說(帳, 全, 問行們)):
            return {**拒(因), '說了算': 因, '題目沒說': True}
        if 壞[0] is not None and (早完 := next((說 for f in 事實們(問行們) if (說 := getattr(拿(f[0]), '算成負的', ''))), '')):
            return {**拒(早完), '說了算': 早完, '題目沒說': True}
        因 = f"表對上了但算不出：{(壞[2] if 壞[0] is None else '少過頭，變成負的')}"
        if 壞[0] is None and re.fullmatch('未定：還缺 段\\d+時', str(壞[2])) and (not 帳.未定) and (not 語.取欄(全, '不懂')) and (not 語.取欄(全, '丟')) and (因 := _做幾天沒說(帳, 問行們)):
            return {**拒(因), '說了算': 因, '題目沒說': True}
        if 壞[0] is None and re.fullmatch('未定：還缺 段\\d+時', str(壞[2])) and any((拿(f[0]).說多久(f) and 'x' not in f and (誰 := 帳.提過.get(帳.填.get(f[3], f[3]))) and (誰.類 == '人') for f in 帳.事實)) and (not re.search('(?i)\\b(?:(?:that|same|this) (?:time|amount of time)|meanwhile|while|both|together|too|also)\\b', 題)):
            return {**拒(因), '說了算': f'{因}，說的那段時間是別人的、別件事的'}
        if len(成) == 1 and 壞[0] is None and ('是負的' in str(壞[2])) and ('沒標 可負' in str(壞[2])) and (not 帳.未定) and (not 語.取欄(全, '不懂')) and (not 語.取欄(全, '丟')):
            return {**拒(因), '說了算': f'拿走的比原來有的還多，{因}', '題目沒說': True}
        if 壞[0] is None and (not 語.取欄(全, '不懂')) and any((w in str(壞[2]) for w in 字表()['對不起來'])) and (全給 := __import__('概念.成對動作', fromlist=['全給掉的']).全給掉的(全)):
            return {**拒(f'題目前後兜不攏：{全給}，跟別句說的對不起來'), '說了算': f'題目前後兜不攏：{全給}', '題目沒說': True}
        餘 = __import__('概念.分不完', fromlist=['看表']).看表(str(壞[1]), str(壞[2]), 全) if len(成) == 1 and 壞[0] is None else ''
        return {**拒(因), **({'餘行': 餘, '餘表': 壞[1]} if 餘 else {})}
    if len({v for _, (v, _, _) in 成}) > 1:
        成 = 補空格.剩的是原來有的(成, 問行們, 帳)
    if len({v for _, (v, _, _) in 成}) > 1:
        因 = f"有兩種讀法，答案不同（{'、'.join((str(v) for _, (v, _, _) in 成))}）：{語.取欄(全, '未定')[0]['原句']}"
        問空 = {d['代號'] for d in 語.取欄(問行們, '空')}
        東西們 = [x for 們 in 帳.未定.values() for h in 們 for x in h.split('+') if x in 帳.提過]
        分不出 = bool(東西們) and (not {*帳.未定} & 問空) and all((帳.提過[x].類 != '人' for x in 東西們)) and (not 語.取欄(全, '不懂'))
        分不出 = 分不出 or (bool(帳.未定) and {*帳.未定} <= 沒主 and (not {*帳.未定} & 問空) and (not 語.取欄(全, '不懂')))
        return {**拒(因), **({'說了算': 因, '題目沒說': True} if 分不出 else {})}
    if (群 := next((f for 格 in 補零 for f in 帳.事實 if f[0] == '量' and str(f[4]) == 格.split('.', 1)[1] and ('x' not in f) and ({'每個', '共幾個'} <= {x[1] for x in f if isinstance(x, list) and x[:1] == ['性質']}) and 帳.提過.get(f[3]) and (帳.提過[f[3]].類 == '人')), None)):
        因 = f'每人本來有 {群[5]} 個的那幾個是誰，沒說'
        return {**拒(因), '說了算': 因, '題目沒說': True}
    if (又 := next((w for 格 in 補零 if (w := _又一次(格.split('.')[0], 表上, 題))), '')):
        return 拒(f'{又}，本來有沒有、有幾個，沒說')
    選行 = [語.行('選', 代, 們.pop(), f"{('只有這一個做過問的事、' if 代 in 問空 else '後面的句子、' if 代 in 省們 else '')}問句：{題文末句(題)}", 指揮) for 代 in 帳.未定 if len((們 := {選[代] for 選, _ in 成})) == 1]
    選行 += [語.行('填', f'{格}@t0', '0', '題目沒說本來有，當作 0', '', 指揮) for 格 in 補零]
    選行 += [語.行('選', '當作', 什麼, 依據, 指揮) for 什麼, 依據 in 當作]
    選行 += [語.行('選', 處, 人, f'{帳.提過[人].字} 的 {帳.提過[處].字} 裡的，沒另外說 {帳.提過[人].字} 有幾個，就算他的', 指揮) for 處, 人 in 他的.items()]
    選行 += [語.行('丟', '、'.join((f'{k}＝{v}' for k, v in 選.items())), f'照這樣選{因}', 指揮) for 選, 因 in [*算不出, *((選, r[2] if r[0] is None else '會少過頭') for 選, r in 全成 if (選, r) not in 成)] if 選]
    選行 += [語.行('丟', d['原句'], f"沒讀懂（{d['詞']}），可是跟問的人和東西都沒關係", 指揮) for d in 語.取欄(行們, '不懂')]
    v, 表, _ = 成[0][1]
    return {'判': '答', '答': v, **({'放在別處': True} if 放好的 else {}), **({'走進來的也算': True} if 走進來的 else {}), **({'看了時候': '那時', '不看時候': None} if str(表) in 看時 else {}), '因': '', '少算': 少算 - {v}, '選': 選行, '表': 表, **({'時點': 語.行('時點', v, '說了上午下午' if 時點[str(表)] else '沒說上午下午')} if str(表) in 時點 else {})}

def 題文末句(題: str) -> str:
    import 題文正規
    return 題文正規.切句(題)[-1]

def 切題(題: str) -> tuple:
    if 接基本行.中文題(題):
        return 接基本行.中文切題(題)
    import 拔問
    import 描述搬到前面
    身們, 述們, 問 = 描述搬到前面.分開(拔問.找問(題.replace('’', "'")), 全搬=True)
    身們, 述們 = ([y for x in 們 for y in _分號也是句點(x)] for 們 in (身們, 述們))
    return (身們 + 述們, 問, len(述們))

def _分號也是句點(句: str) -> list:
    段們 = [x.strip() for x in 句.rstrip('.').split('; ')]
    段們 = [段們[0], *(x[3:] if x.lower().startswith('if ') else x for x in 段們[1:])]
    if len(段們) < 2 or not 句.endswith('.') or any((not x or ' ' not in x or (not 語.取欄(接基本行.基本行(x[0].upper() + x[1:] + '.'), '動')) for x in 段們)):
        return [句]
    return [x[0].upper() + x[1:] + '.' for x in 段們]

def 問句轉換(問句: str, 前文: str='') -> str:
    if 接基本行.中文題(問句):
        return 問句
    import 問句還原
    import 換成問的單位
    還 = 問句還原.還原(問句, 換成問的單位.寫全(前文) if re.match('(?i)how much\\b', 問句) else 前文, 省物=True)
    return re.sub(' +(?=[ .])', '', 還[0].replace(問句還原.占, 'x')) if 還 else ''

def _問法行(問句: str) -> str:
    return 語.行('問法', ' '.join((k for k, 們 in 字表()['問法的字'].items() if re.search(f"(?i)(?<![a-z])(?:{'|'.join(們)})(?![a-z])", 問句))), 問句)

def _各種換問句(問句: str, 行們: list, 用: list):
    好, 讀過 = ({}, {})
    for 種 in 全部():
        if not 種.有得問(行們):
            continue
        for 句 in 種.換問句(問句):
            if 句 not in 讀過:
                讀過[句] = 收描述([句], 用, 行們)[len(行們):]
            新 = 讀過[句]
            if not 語.取欄(新, '不懂') and len((問 := [f for f in 事實們(新) if {'x', '-x'} & set(攤(f))])) == 1 and (拿(問[0][0]) is 種 or 問[0][0] in getattr(種, '也問', ())):
                好.setdefault(str([問[0][0], *問[0][3:]]), (句, 新))
    return next(iter(好.values())) if len(好) == 1 else None

def 讀者們() -> list:
    return [*map(_函式, 字表()['讀者們']), *接基本行.部件們()]
_先不換 = contextvars.ContextVar('先不換', default=frozenset())
_看到幾句 = contextvars.ContextVar('看到幾句', default=())
_先問的 = contextvars.ContextVar('先問的', default=False)
_再試中 = contextvars.ContextVar('再試中', default=False)

def 記當掉(名: str, 題: str, e: Exception) -> None:
    import os
    import json
    if os.environ.get('當掉就停') == '1':
        raise e
    鍵 = (名, type(e).__name__, str(e)[:60])
    if 鍵 in _當掉過:
        return
    _當掉過.add(鍵)
    try:
        import 走新入口
        走新入口.追加(str(走新入口.清單.with_name('換說法當掉.jsonl')), json.dumps({'哪一支': 名, '題': 題, '錯': f'{type(e).__name__} {e}'}, ensure_ascii=False))
    except Exception:
        pass
_當掉過 = set()

def 零件們答(題: str, 用=None) -> list:
    們 = []
    for 名 in 字表()['中文讀不懂再試']:
        if (換 := _函式(名 if ':' in 名 else f'{名}:照中文')(題)) == 題:
            continue
        記 = _再試中.set(True)
        try:
            答們: list = []
            for 一步 in 換 if isinstance(換, list) else [換]:
                退 = 解(一步.format(*答們) if 答們 else 一步, 用)
                if 退['判'] != '答':
                    break
                答們.append(退['答'])
        finally:
            _再試中.reset(記)
        if 退['判'] == '答':
            們.append((名, 換, 退))
    return 們

def _先放旁邊(題: str) -> str:
    from 概念 import 跟帳無關, 閒話
    return 閒話.不看名字句(跟帳無關.只留選的價(題))

@_數次數
def _先問的那支(名: str):
    if 名 not in 字表()['先求再用']:
        return _函式(名)

    def 先問(題: str, 問) -> str:
        import 標準問 as 標
        條 = _函式(名)(題)
        值 = 條.get('已知') or (條.get('問什麼') and 標.問數(問, 條['問什麼']))
        if not 值:
            return ''
        子, _, 母 = 條['乘'].partition('/')
        if not 母:
            return 標.積(子, 值)
        全 = 標.問數(問, 標.積(值, 子)) if 子 != '1' else 值
        return 標.商(全, 母) if 全 else ''
    return 先問

def _記著問(問了: list):

    def 問(題, *餘):
        果 = 解(題, *餘)
        if (題, str(果['答'])) not in 問了:
            問了.append((題, str(果['答']) if 果['判'] == '答' else '不會'))
        return 果
    return 問

def _換了東西(原: str, 新: str) -> list:
    from 讀者寫行 import 數們
    import 單位換算
    import 詞形
    幹 = lambda w: 詞形.幹(w) or w
    後 = lambda 文: [(d.值, m[1]) for d in 數們(文) if d.值 is not None and (m := re.match('(?: of)? ([a-z]+)', 文[d.位 + len(d.字):]))]
    有, 甲 = ({幹(w) for 文 in (原.lower(), 原.lower().replace('-', '')) for w in re.findall('[a-z]+', 文)}, dict(後(原)))
    return list(dict.fromkeys((f'{k} {甲[k]}→{k} {字}' if k in 甲 else f'多了 {k} {字}' for k, 字 in 後(新) if 幹(字) not in 有 and 字 != 'times' and (詞形.單(字) != 字) and (not 單位換算.單位(字)))))

def 換過行(名: str, 原: str, 新: str, 問了: list) -> list:
    換了 = _換了東西(原, 新)
    字 = '、'.join(換了)
    return [語.行('選', '這張表算的不是原題' if 換了 else '換了說法再算', 新, '換成同樣算法的題' + (f'（{字}）' if 字 else ''), 名), *(語.行('選', '換之前先算', 答, 問, 名) for 問, 答 in 問了 if 答 != '不會' and 問 != 新)]

def 解(題: str, 用=None) -> dict:
    if 用 is not None:
        return _解本(題, 用)
    import 一題內記住
    果 = 一題內記住.取('描述入口.解', (題, _先不換.get(), _先問的.get(), _再試中.get(), _看到幾句.get()), lambda: __import__('概念.閒話', fromlist=['記放旁邊的']).記放旁邊的(題, _解本(題)))
    return {k: list(v) if isinstance(v, list) else v for k, v in 果.items()}

def _解本(題: str, 用=None) -> dict:
    if not 接基本行.中文題(題):
        import 換成問的單位
        import 換了還分得出
        if not _先問的.get() and (別 := (換了還分得出.問別的東西(題) or 換了還分得出.問的哪一種沒提過(題) or 換了還分得出.問的人沒提過(題))):
            因 = f'題目沒說 {別}'
            return {'判': '拒', '答': None, '因': 因, '選': [], '表': '', '行們': [], '問行們': [], '路由': [], '說了算': 因, '題目沒說': True}
        if not _先問的.get() and (又 := __import__('概念.閒話', fromlist=['又做一次沒說多少']).又做一次沒說多少(題)):
            return {'判': '拒', '答': None, '選': [], '表': '', '行們': [], '問行們': [], '路由': [], **又}
        題 = _先放旁邊(題)
        for 名 in ('概念.一群的一份:剩的占原來', '概念.佔幾成:照題', '比例的說法:就是那幾成', '概念.另外那幾個:又是不同的', '概念.空白的紙:照題', '概念.切成幾段再用:一條就是有幾吋'):
            try:
                題 = _函式(名)(題)
            except Exception as e:
                記當掉(名, 題, e)
        if (少 := 換成問的單位.拿掉換算(題)) != 題 and (果 := 解(少, 用))['判'] == '答':
            return 果
        題, 換記 = _其餘先換(題)
        候 = []
        for 名 in () if _先問的.get() or 用 is not None else [x for x in (*字表()['先問一題'], *字表()['先求再用']) if x not in _先不換.get()]:
            if 名 in 字表()['問的要提過'] and 換了還分得出.問的沒提過(題):
                continue
            記 = _先問的.set(True)
            try:
                問了: list = []
                if (新 := _先問的那支(名)(題, _記著問(問了))) and 新 != 題 and (not 換了還分得出.掉了字(題, 新, lambda x: _先問的那支(名)(x, 解))) and (not 換了還分得出.丟了(lambda x: _先問的那支(名)(x, 解), 題, 新, False)) and (not 換了還分得出.漏了句(lambda x: _先問的那支(名)(x, 解), 題, 新)) and ((果 := 解(新, 用))['判'] == '答' or 果.get('題目沒說')):
                    if 果['判'] != '答':
                        return _帶換記(換記, 果)
                    候.append((名, {**果, '換過': 換過行(名, 題, 新, 問了)}))
            except 分不清 as e:
                return _帶換記(換記, {'判': '拒', '答': None, '因': str(e), '選': [], '表': '', '行們': [], '問行們': [], '路由': [], '說了算': str(e), '題目沒說': True})
            except 兩種都通 as e:
                return _帶換記(換記, {'判': '拒', '答': None, '因': str(e), '選': [語.行('選', '兩種都通', 答, 讀, 指揮) for 讀, 答 in e.們], '表': '', '行們': [], '問行們': [], '路由': [], '說了算': str(e), '題目沒說': True, '兩種': [list(x) for x in e.們]})
            except Exception as e:
                記當掉(名, 題, e)
            finally:
                _先問的.reset(記)
        if 候:
            return _帶換記(換記, _能照原就照原(題, 用, (), _指揮挑(題, 候)))
        return _讀已換(題, 換記, 用)
    return _照原句(題, 用)

def _讀完的(果: dict) -> bool:
    return 果['判'] == '答' and (not 語.取欄([*果['行們'], *果['問行們']], '不懂'))

def _讀者算(題: str):
    果 = 讀者自己(題)
    return str(果['答']) if 果['判'] == '答' else None

def _講過的那一群(全: str, f: list, 帳) -> str:
    群們 = {h for h in 帳.填.values() if '+' in h and {*h.split('+')} < {*全.split('+')}}
    if len(群們) != 1:
        return ''
    群 = next(iter(群們))
    事們 = [_換(g, 帳.填) for g in 帳.事實 if g[1] != f[1]]
    別人 = {*全.split('+')} - {*群.split('+')}
    只收 = all((any((p in 攤(g[3:]) for g in 事們)) and all((拿(g[0]).從誰到誰 and g[4] == p and ({*g[3].split('+')} <= {*群.split('+')}) for g in 事們 if p in 攤(g[3:]))) for p in 別人))
    return 群 if 只收 else ''

def _只有這一家(f: list, 帳) -> str:
    import 機構主人
    有的 = {帳.填.get(p, p) for g in 帳.事實 if g[1] != f[1] and (not 拿(g[0]).一個配幾個) for p, _ in _帳格(g)} & set(帳.提過)
    養的 = {帳.填.get(o, o) for g in 帳.事實 for _, o in _帳格(g)}
    if len(有的) != 1 or any(((x.類 == '人' or (x.類 == '動物' and h not in 養的)) and h not in 有的 for h, x in 帳.提過.items() if h not in {p for p in 帳.提過 if f[4:5] == [p]})):
        return ''
    家 = next(iter(有的))
    return 家 if 帳.提過[家].類 == '組織' or 機構主人.是店(帳.提過[家].字) else ''

def _有數說不出理由(題: str, 直: dict) -> str:
    import 讀得多
    漏 = 讀得多.漏了(題, str(直['答']), _讀者算, str(直.get('表') or ''))
    說了 = {d['丟的'] for d in 語.取欄(直['行們'], '丟') if d['誰'] == '買單'} if str(直['因']).startswith('整題零件') else set()
    說了 |= {d['選了'] for d in 語.取欄(直['選'], '選') if d['根據'].startswith('問的是另一段')}
    漏 = [x for x in 漏 or () if str(x) not in 說了]
    return f"沒用到 {'、'.join(map(str, 漏))}，也說不出為什麼" if 漏 else 讀得多.分數沒用到(題, str(直['答']), _讀者算)

def _指揮挑(題: str, 候: list) -> dict:
    import 讀得多
    照 = '照原句'

    def 試(名):
        if 名 == 照:
            return _讀者算

        def 算(q):
            記 = _先問的.set(True)
            try:
                新 = (換 := _先問的那支(名)(q, 解)) and 換 != q and 解(換)
                return str(新['答']) if 新 and 新['判'] == '答' else None
            except Exception:
                return None
            finally:
                _先問的.reset(記)
        return 算
    記 = _先問的.set(True)
    try:
        直 = _照原句本(題, None)
    finally:
        _先問的.reset(記)
    if 直['判'] == '答' and __import__('出口檢查').除外的沒算(題, 直):
        直 = __import__('擋下').擋(直, '問句說除了幾個，沒算到')
    if _讀完的(直):
        不同的 = [(名, 果) for 名, 果 in 候 if not 答案整理.一樣(str(果['答']), str(直['答']))]
        漏 = '' if 直.get('看了時候') else _有數說不出理由(題, 直) if 不同的 else ''
        for 名, 果 in 不同的 if 漏 else ():
            if 讀得多.誰讀得多(題, {'答': str(直['答']), '表': 直.get('表')}, {'答': str(果['答']), '表': 果.get('表')}, _讀者算, 試(名), 倒也算=False) == '乙':
                return {**果, '選': [*果.get('選', []), 語.行('選', '指揮挑', 果['答'], f"照原句 {直['答']}：{漏}；{名} {果['答']}", 指揮)]}
        不同 = [語.行('選', '指揮挑', 直['答'], f"照原句 {直['答']}、{名} {果['答']}：{(漏 + '，可是零件也沒有比較完整' if 漏 else '讀者整題讀懂了')}", 指揮) for 名, 果 in 不同的]
        return {**直, '選': [*直.get('選', []), *不同]} if 不同 else 直
    if 直['判'] != '答' and (not 語.取欄([*直['行們'], *直['問行們']], '不懂')):
        import 擋下
        if (缺 := (擋下.標態({'判': '拒', '答': None, '因': 直['因'], '新路': 直}, 題)['缺什麼'] or (直.get('題目沒說') and 直['因']))) and (not _說過是幾成(直['因'], 直)):
            return {**直, '選': [*直.get('選', []), 語.行('選', '指揮挑', '拒', f"照原句說題目缺：{缺}；{候[0][0]} 答 {候[0][1]['答']}", 指揮)]}
    if 直['判'] == '答' and str(直['因']).startswith('整題零件') and (直.get('旁答', {}).get('誰') == ['買單']):
        候 = [(照, 直), *候]
    好名, 好 = 候[0]
    比過 = []
    for 名, 果 in 候[1:]:
        if 答案整理.一樣(str(果['答']), str(好['答'])):
            continue
        誰 = 讀得多.誰讀得多(題, {'答': str(好['答']), '表': 好.get('表')}, {'答': str(果['答']), '表': 果.get('表')}, 試(好名), 試(名), 倒也算=False)
        比過.append(語.行('選', '指揮挑', 果['答'] if 誰 == '乙' else 好['答'], f"{好名} {好['答']}、{名} {果['答']}：{('聽後面的' if 誰 == '乙' else '聽前面的' if 誰 == '甲' else '分不出')}", 指揮))
        if 誰 == '乙':
            好名, 好 = (名, 果)
    return {**好, '選': [*好.get('選', []), *比過]} if 比過 else 好

def _說過是幾成(缺: str, 直: dict) -> bool:
    m = re.search('沒說過 (?P<誰>[a-z]+)', str(缺))
    占的 = {f[3] for f in 事實們(直['行們']) if f[0] == '份' and '/' in str(f[6])}
    return bool(m) and any((x.partition('=')[0] in 占的 and re.search(f"=(?:[a-z]+ )*{re.escape(m['誰'])}(?:·多)?@", x) for d in 語.取欄(直['行們'], '句') for x in str(d['提到']).split('、')))

def _解小題(題: str) -> dict:
    記 = _先問的.set(True)
    try:
        return 解(題)
    finally:
        _先問的.reset(記)

def _問幾個(題: str) -> bool:
    import 題文正規
    行們 = list(接基本行.基本行(題文正規.切句(題)[-1]))
    return any((d['值'] == 'x' and d['怎麼跟'] == '幾個' for d in 語.取欄(行們, '數'))) and (not re.search('(?i)\\bhow many times\\b', 題))

def _不能分的(果: dict) -> str:
    表 = str(果.get('表') or '').split('\n')
    問 = [x.strip()[2:] for x in 表 if x.strip().startswith('問 ')]
    if len(問) != 1 or re.search('/|平均|per', 問[0]):
        return ''
    格 = set(re.findall('\\.([^\\s.@()]+)@', 問[0]))
    名們 = {m[1]: m[2] for x in 表 if (m := re.match('\\s*名 (\\S+) = ([^;]+?) ;.*不可分', x))}
    return '、'.join((名們[g] for g in sorted(格))) if 格 and 格 <= 名們.keys() else ''

def _照要的取整(題: str, 果: dict) -> dict:
    if 果['判'] != '答' or 接基本行.中文題(題) or (not re.fullmatch('\\d+/\\d+', str(果['答']))) or (not _問幾個(題)):
        return 果
    import 題文正規
    from 概念 import 照要答
    問 = 題文正規.切句(題)[-1]
    量的 = any((d['依據'] == 'of' and d['角色'] in ('內', '屬') for d in 語.取欄(list(接基本行.基本行(問)), '角')))
    出 = [] if 量的 else 照要答.答(問, 果['答'], '沒有')
    if len(出) != 1 or 出[0][0] is None or 出[0][0].denominator != 1:
        return 果
    return {**果, '答': str(出[0][0]), '選': [*果.get('選', []), 語.行('選', '照要的取整', str(出[0][0]), f"{果['答']}：{出[0][1]}", 指揮)]}

def 交卷看餘數(題: str, 果: dict) -> dict:
    題 = next((d['根據'] for d in 語.取欄(果.get('選') or [], '選') if d['代號'] == '問句的格'), 題)
    果 = _照要的取整(題, 果)
    if 果['判'] == '答' and '/' in str(果['答']) and _問幾個(題) and (名 := _不能分的(果)):
        import 擋下
        因 = f'{名} 是一個一個數的，算出來不是整數'
        return {**擋下.擋(果, 因, '規則守門', '描述入口'), '說了算': 因, '題目沒說': True}
    from 概念 import 裝滿幾份
    滿 = 裝滿幾份.只數滿的(題)
    if 滿[0] is None and 果['判'] == '答' and (not 接基本行.中文題(題)) and 裝滿幾份.問滿的裡面(題):
        from 概念 import 還能裝幾箱
        滿 = 裝滿幾份.只數滿的(還能裝幾箱.先換(題, _解小題) or 題)
    if 果['判'] == '答' and 滿[0] is not None and (str(果['答']) != 滿[0]):
        果 = {**果, '判': '答', '答': 滿[0], '因': '', '選': [*果.get('選', []), 語.行('選', '只數裝滿的', 滿[0], 滿[1], 指揮)]}
    if 果['判'] == '答' or not 果.get('餘行') or 語.取欄([*果['行們'], *果['問行們']], '不懂'):
        return 果
    from 概念 import 分不完
    每, 剩, 因 = 分不完.怎麼答(題, 果['餘行'])
    if 每 is None:
        return {**果, '因': 因, '說了算': 因, '題目沒說': True}
    if (沒 := 分不完.沒算進去(題, 果, lambda q: _照原句(q))):
        return {**果, '因': f"{果['因']}；{沒} 沒算進去"}
    return {**果, '判': '答', '答': 每, '餘': 剩, '表': 果['餘表'], '因': ''}

@_數次數
def 讀者自己(題: str) -> dict:
    import 答案規格
    記 = _先問的.set(True)
    try:
        return __import__('概念.閒話', fromlist=['記放旁邊的']).記放旁邊的(題, 答案規格.照題目取(題, 交卷看餘數(題, _照原句(_先放旁邊(題), None))))
    except Exception as e:
        return {'判': '拒', '答': None, '因': f'當掉：{type(e).__name__}'}
    finally:
        _先問的.reset(記)
_換了可退 = ('文法還原:都還沒做', '文法還原:做成了')

def _其餘先換(題: str) -> tuple:
    import 文法還原
    import 題文正規
    from 概念 import 一句講幾件, 其餘幾個, 哪一批, 容量, 平分給誰, 每一個裡面壞幾個, 裡面外面, 整盒沒了, 每段多幾個, 那幾個拿走, 那種東西
    換記 = []
    try:
        if (新題 := 文法還原.句首的逗號(題)) != 題:
            換記.append(語.行('選', '句首的逗號', 新題, 題, 指揮))
            題 = 新題
    except Exception as e:
        記當掉('文法還原:句首的逗號', 題, e)
    try:
        if (新題 := __import__('概念.問幾個的說法', fromlist=['照題']).照題(題)) != 題:
            換記.append(語.行('選', '問幾個的說法', 新題, 題, 指揮))
            題 = 新題
    except Exception as e:
        記當掉('概念.問幾個的說法:照題', 題, e)
    try:
        題 = __import__('子句分開').說了等於沒說(題)
        if (新題 := __import__('概念.語序放正', fromlist=['先補好']).先補好(題)) != 題:
            換記.append(語.行('選', '語序放正', 新題, 題, 指揮))
            題 = 新題
    except Exception as e:
        記當掉('概念.語序放正:先補好', 題, e)
    句們 = 題文正規.切句(題)
    if 接基本行.中文題(題) or len(句們) < 2:
        return (題, 換記)
    try:
        if (名 := 那種東西.換成名字(題)) != 題:
            換記.append(語.行('選', '那種東西', 名, 題, 指揮))
            題, 句們 = (名, 題文正規.切句(名))
    except Exception as e:
        記當掉('概念.那種東西:換成名字', 題, e)
    try:
        新 = [*(y for s in 句們[:-1] for y in 一句講幾件.先換(s)), 句們[-1] if 'non-' in ' '.join(句們[:-1]) else 一句講幾件.問先換(句們[-1])]
        要 = set()
        for i, s in enumerate(新[:-1]):
            if len(要) == 1 and 'them' in s:
                新[i] = 一句講幾件.那些換成(s, next(iter(要)))
            elif 'of them' in ' '.join(新[i + 1:-1]):
                要的, 有的 = 一句講幾件.說要的(s)
                要 = 要的 or (set() if 要 & 有的 else 要)
        if 新 != 句們:
            句們 = 新
            換記.append(語.行('選', '一句講幾件', ' '.join(句們), 題, 指揮))
            題 = ' '.join(句們)
    except Exception as e:
        記當掉('概念.一句講幾件:先換', 題, e)
    try:
        if (新題 := 容量.照題(題)) != 題:
            換記.append(語.行('選', '裝得下幾個', 新題, 題, 指揮))
            題, 句們 = (新題, 題文正規.切句(新題))
    except Exception as e:
        記當掉('概念.容量:照題', 題, e)
    try:
        if (新題 := 平分給誰.照題(題)) != 題:
            換記.append(語.行('選', '平分給誰', 新題, 題, 指揮))
            題, 句們 = (新題, 題文正規.切句(新題))
    except 分不清 as e:
        return (題, [*換記, 語.行('選', '其餘幾個缺量', str(e), 題, 指揮)])
    except Exception as e:
        記當掉('概念.平分給誰:照題', 題, e)
    try:
        新, 新問, 缺 = 裡面外面.換(句們[:-1], 句們[-1])
        缺 = 缺 or __import__('概念.缺條件拒答', fromlist=['沒說比例尺']).沒說比例尺(句們[:-1], 句們[-1])
        if 缺:
            return (題, [*換記, 語.行('選', '其餘幾個缺量', 缺, 題, 指揮)])
        if [*新, 新問] != 句們:
            句們 = [*新, 新問]
            換記.append(語.行('選', '裡面外面', ' '.join(句們), 題, 指揮))
            題 = ' '.join(句們)
    except Exception as e:
        記當掉('概念.裡面外面:換', 題, e)
    try:
        新, 新問 = 每段多幾個.換(句們[:-1], 句們[-1])
        if [*新, 新問] != 句們:
            句們 = [*新, 新問]
            換記.append(語.行('選', '每段多幾個', ' '.join(句們), 題, 指揮))
            題 = ' '.join(句們)
    except Exception as e:
        記當掉('概念.每段多幾個:換', 題, e)
    try:
        新, 新問 = 整盒沒了.換(句們[:-1], 句們[-1])
        if [*新, 新問] != 句們:
            句們 = [*新, 新問]
            換記.append(語.行('選', '整盒沒了', ' '.join(句們), 題, 指揮))
            題 = ' '.join(句們)
    except Exception as e:
        記當掉('概念.整盒沒了:換', 題, e)
    try:
        if (新題 := 哪一批.換(題)) != 題:
            換記.append(語.行('選', '哪一批', 新題, 題, 指揮))
            題, 句們 = (新題, 題文正規.切句(新題))
    except Exception as e:
        記當掉('概念.哪一批:換', 題, e)
    try:
        if (缺 := 那幾個拿走.沒說那幾個(句們[:-1], 句們[-1])):
            return (題, [*換記, 語.行('選', '其餘幾個缺量', 缺, 題, 指揮)])
        新, 新問 = 那幾個拿走.換(*那幾個拿走.每個少幾個(句們[:-1], 句們[-1]))
        if [*新, 新問] != 句們:
            句們 = [*新, 新問]
            換記.append(語.行('選', '那幾個拿走', ' '.join(句們), 題, 指揮))
            題 = ' '.join(句們)
    except Exception as e:
        記當掉('概念.那幾個拿走:換', 題, e)
    try:
        新, 新問 = 每一個裡面壞幾個.換(句們[:-1], 句們[-1])
        if [*新, 新問] != 句們:
            句們 = [*新, 新問]
            換記.append(語.行('選', '每一個裡面壞幾個', ' '.join(句們), 題, 指揮))
            題 = ' '.join(句們)
    except Exception as e:
        記當掉('概念.每一個裡面壞幾個:換', 題, e)
    try:
        描述, 帳, 來源 = 其餘幾個.換含來源(句們[:-1])
        描述, 問, 略去 = 其餘幾個.問那一群含依據(描述, 帳, 句們[-1], 句們[:-1]) if 帳 else (描述, 句們[-1], [])
        問 = 其餘幾個.問其餘(問, 句們[:-1], 帳)
        描述, 空的 = 其餘幾個.空的不用講(描述, 帳, 句們[-1], 來源, 句們[:-1])
    except Exception as e:
        記當掉('概念.其餘幾個:換', 題, e)
        return (題, 換記)
    丟 = [語.行('丟', s, '問的是其餘那幾個，這一段不算', 指揮) for s in 略去] + [語.行('丟', s, '空的，算其餘幾個的時候已經扣掉了', 指揮) for s in 空的]
    缺 = 其餘幾個.沒說那幾個有幾個(描述, 帳, 句們[-1], 來源, 句們[:-1]) if 帳 and (not 空的) and (not 略去) else ''
    if 缺:
        return (' '.join([*描述, 問]), [*換記, *(語.行('選', '其餘幾個', 幾, 原, 指揮) for 原, 幾 in 帳), 語.行('選', '其餘幾個缺量', 缺, 題, 指揮)])
    try:
        坐滿與其餘種 = __import__('載入').模組('概念.坐滿與其餘種')
        描述二, 問二, 記名 = 坐滿與其餘種.換(描述, 問)
        if 記名:
            描述, 問 = (描述二, 問二)
            換記.append(語.行('選', 記名, ' '.join([*描述, 問]), 題, 指揮))
    except Exception as e:
        記當掉('概念.坐滿與其餘種:換', 題, e)
    return (' '.join([*描述, 問]), [*換記, *(語.行('選', '其餘幾個', 幾, 原, 指揮) for 原, 幾 in 帳), *丟]) if 帳 else (' '.join([*描述, 問]) if 換記 else 題, 換記)

def _照原句(題: str, 用=None) -> dict:
    return _讀已換(*_其餘先換(題), 用)

def _帶換記(記: list, 果: dict) -> dict:
    return {**果, '選': [*記, *果.get('選', [])]} if 記 else 果

def _讀已換(新: str, 記: list, 用) -> dict:
    if (缺 := next((d['選了'] for d in 語.取欄(記, '選') if d.get('代號') == '其餘幾個缺量'), '')):
        return {'判': '拒', '答': None, '因': 缺, '說了算': 缺, '題目沒說': True, '選': 記, '表': '', '行們': [], '問行們': [], '路由': []}
    果 = _照原句本(新, 用)
    if 果['判'] == '答' and any((x.startswith('丟') for x in 記)):
        果 = {**果, '每個數都用到了': True}
    return _帶換記(記, 果)

class _晚點換(tuple):
    輪得到 = False

def _換得動(名: str, 題: str) -> bool:
    try:
        return _函式(名)(題) != 題
    except Exception:
        return True

def _照原句本(題: str, 用=None) -> dict:
    if __import__('圍鋪的說法').拆合(題) and (合 := _各問再減(題, 用)):
        return 合
    後換 = () if 接基本行.中文題(題) else _晚點換(字表()['讀不懂才換'])
    果 = _換完讀(題, 用, 後換)
    if 後換 and 果['判'] != '答' and 後換.輪得到:
        果 = 後 if (後 := _換完讀(題, 用, ()))['判'] == '答' else 果
    if 果['判'] == '答' or 接基本行.中文題(題):
        return 果
    if (沒說 := __import__('概念.佔全部幾成', fromlist=['有一種沒說']).有一種沒說(題)):
        return {**果, '因': f'題目沒說：{沒說}', '說了算': 沒說, '題目沒說': True}
    if not any((_函式(名)(題) != 題 for 名 in _換了可退)):
        return _換個問法(題, 用, 果) or 果
    再 = _換完讀(題, 用, _換了可退)
    return 再 if 再['判'] == '答' else _換個問法(題, 用, 果) or 果

def _敘述卡住(題: str, 果: dict) -> object:
    import 題文正規
    import 文法還原
    if not str(果.get('因') or '').startswith('描述沒讀懂（') or 文法還原.都還沒做(題) != 題:
        return lambda 新: False
    身 = 題文正規.切句(題)[:-1]
    return lambda 新: 題文正規.切句(新)[:-1] == 身
_正在換 = []

def _換個問法(題: str, 用, 果: dict={}) -> dict | None:
    if 題 in _正在換:
        return None
    _正在換.append(題)
    try:
        return _換個問法本(題, 用, 果)
    finally:
        _正在換.pop()

def _換個問法本(題: str, 用, 果: dict) -> dict | None:
    import 幾個配幾個
    import 文法還原
    import 問它的量
    import 問句的格
    import 掛著的每個
    from 概念 import 切成幾段再用, 另外那幾個, 照抄的樣子, 跟帳無關
    白做 = _敘述卡住(題, 果)
    for 名, 換法 in (('平白的問法', 文法還原.平白問), ('條件寫成一句', 文法還原.如果提到前面), ('放進去的就在那裡', 幾個配幾個.在那裡問), ('合起來平分', 幾個配幾個.全部平分), ('什麼時候不影響', 跟帳無關.拿掉早晚), ('各群分開說', 文法還原.各群分開), ('每個多少分開寫', lambda 題: 題 if (拆 := 掛著的每個.分開寫(題)) == 題 else 問它的量.最少最多(拆)), ('問它的某個量', 問它的量.問某個量), ('最少最多', 問它的量.最少最多), ('另外那幾個', 另外那幾個.當成一種), ('問句的格', 問句的格.平常問), ('對半切', 切成幾段再用.對半切), ('切好有幾塊', 切成幾段再用.切好有幾塊), ('兩邊照抄的樣子', 照抄的樣子.照題)):
        if not 接基本行.中文題(題) and (平 := 換法(題)) != 題 and (平 not in _正在換) and (not 白做(平)) and ((再 := _照原句(平, 用))['判'] == '答'):
            return {**再, '選': [*再.get('選', []), 語.行('選', 名, 再['答'], 平, 指揮)]}
    return _先問那一份(題, 用) or _各問再減(題, 用)

def _先問那一份(題: str, 用) -> dict | None:
    import 幾個配幾個
    from 概念 import 切成幾段再用
    量 = ()
    if 接基本行.中文題(題) or not (拆 := (幾個配幾個.分掉的那一份(題) or (量 := 切成幾段再用.先問一段(題)))):
        return None
    小 = _照原句(拆[0], 用)
    try:
        得 = F(str(小['答'])) if 小['判'] == '答' else None
    except ValueError:
        return None
    if 得 is None or 得.denominator not in ((1, 2, 4, 5, 10, 20, 25, 50, 100) if 拆 is 量 else (1,)):
        return None
    果 = _照原句(f'{拆[1]}{(得.numerator if 得.denominator == 1 else float(得))}{拆[2]}', 用)
    return {**果, '選': [*小.get('選', []), *果.get('選', []), 語.行('選', '先問那一份', 小['答'], 拆[0], 指揮)]} if 果['判'] == '答' else None

def _各問再減(題: str, 用) -> dict | None:
    from 概念 import 兩邊各問
    if 接基本行.中文題(題):
        return None
    if (幾成 := _各問再除(題, 用)):
        return 幾成
    加, 小問 = (False, 兩邊各問.兩個差(題))
    只問差 = bool(小問)
    小問 = 小問 or 兩邊各問.拆問(題)
    if not 小問:
        加, 小問 = (True, 兩邊各問.拆合(題))
    if not 小問:
        return None
    兩 = []
    for q in 小問:
        兩.append(_照原句(q, 用))
        if 兩[-1]['判'] != '答':
            return None
    try:
        差 = F(str(兩[0]['答'])) + (1 if 加 else -1) * F(str(兩[1]['答']))
    except ValueError:
        return None
    if 只問差 and 差 < 0:
        兩, 差 = (兩[::-1], -差)
    選 = [*兩[0].get('選', []), *兩[1].get('選', []), 語.行('選', '各問再加' if 加 else '各問再減', f"{兩[0]['答']}{('＋' if 加 else '−')}{兩[1]['答']}", '兩個小問各問一次', 指揮)]
    果 = {**兩[0], '答': str(差), '行們': [*兩[0]['行們'], *[x for x in 兩[1]['行們'] if x not in 兩[0]['行們']]], '選': 選}
    return 擋下.擋(果, f"兩邊是 {兩[0]['答']} 和 {兩[1]['答']}，跟問的相反") if 差 < 0 else 果

def _換問法再除(題: str, 用) -> dict | None:
    from 概念 import 佔全部幾成
    if not (問們 := 佔全部幾成.別的問法(題)):
        return None

    def 問到(q):
        果 = _照原句(q, 用)
        return 果 if 果['判'] == '答' else 解(q)
    import 題文正規
    問 = 題文正規.切句(題)[-1]
    份們 = [問到(q) for q in 問們[0]]
    份 = next((x for x in 份們 if x['判'] == '答'), None) or next(({**x, '判': '答', '答': str(n), '因': ''} for x in 份們 if (n := 佔全部幾成.表上的那一份(x['行們'], 問)) is not None), None)
    問過 = [問到(q) for q in 問們[1]] if 份 else []
    全們 = [x for x in 問過 if x['判'] == '答']
    if 份 and (全 := next((n for x in [*份們, *問過] if x['行們'] and (n := 佔全部幾成.表上的全部(x['行們'], 問, str(份['答'])))), None)):
        全們 = [{**份, '答': str(全), '行們': [], '選': []}]
    try:
        if not 全們 or len({F(str(x['答'])) for x in 全們}) != 1 or ((和 := 佔全部幾成.列出來的和(題)) is not None and 和 != F(str(全們[0]['答']))) or (not 0 <= (份數 := F(str(份['答']))) <= (全數 := F(str(全們[0]['答'])))) or (not 全數):
            return None
    except ValueError:
        return None
    選 = [*份.get('選', []), *全們[0].get('選', []), 語.行('選', '各問再除', f'{份數}÷{全數}', '兩個小問各問一次', 指揮)]
    return {**份, '答': str(份數 / 全數 * 問們[2]), '行們': [*份['行們'], *[x for x in 全們[0]['行們'] if x not in 份['行們']]], '選': 選}

def _各問再除(題: str, 用) -> dict | None:
    from 概念 import 佔全部幾成
    if (各 := 佔全部幾成.各種現在(題)):
        們 = [_照原句(q, 用) for q in 各[0]]
        數 = [int(x['答']) if x['判'] == '答' and str(x['答']).isdigit() else None for x in 們]
        if None not in 數 and sum(數) and (sum(數) in 各[3]):
            選 = [*(y for x in 們 for y in x.get('選', [])), 語.行('選', '各問再除', f'{數[各[1]]}÷{sum(數)}', '每一樣現在幾個，各問一次', 指揮)]
            return {**們[0], '答': str(F(數[各[1]], sum(數)) * 各[2]), '行們': [*們[0]['行們'], *[y for x in 們[1:] for y in x['行們'] if y not in 們[0]['行們']]], '選': 選}
    題 = 佔全部幾成.補那群(題)
    if not (拆 := 佔全部幾成.拆問(題)):
        return _換問法再除(題, 用)
    份 = _照原句(拆[0], 用)
    if '答' == 份['判'] and any((f[0] == '份' for f in 事實們(份['行們']))) and (整 := 佔全部幾成.表上的全部(份['行們'], 題文正規.切句(題)[-1], str(份['答']))) and re.fullmatch('\\d+', str(份['答'])) and (int(份['答']) <= 整):
        return {**份, '答': str(F(int(份['答']), 整) * 拆[3]), '選': [*份.get('選', []), 語.行('選', '各問再除', f"{份['答']}÷{整}", '全部是表上那一筆', 指揮)]}
    全 = _照原句(拆[1], 用)
    if 全['判'] == '答' != 份['判'] and str(份.get('因') or '').endswith('是哪一種，沒說'):
        return None
    if '答' != 份['判'] or '答' != 全['判']:
        return _換問法再除(題, 用)
    try:
        份數, 全數 = (F(str(份['答'])), F(str(全['答'])))
        if (塊 := 佔全部幾成.切成幾塊(題)):
            全數, 拆 = (F(塊), (*拆[:2], [], *拆[3:]))
        if 全數 <= 0 or not 0 <= 份數 <= 全數:
            return None
        一路 = [_照原句(q, 用) for q in 拆[2]]
        if any((x['判'] != '答' for x in 一路)):
            return _換問法再除(題, 用)
        if any((F(str(x['答'])) > 全數 or (not 拆[4] and x is not 一路[-1] and (F(str(x['答'])) != 全數)) for x in 一路)):
            return None
    except ValueError:
        return None
    得 = 份數 / 全數 * 拆[3]
    選 = [*份.get('選', []), *全.get('選', []), 語.行('選', '各問再除', f'{份數}÷{全數}', '兩個小問各問一次', 指揮)]
    return {**份, '答': str(得), '行們': [*份['行們'], *[x for x in 全['行們'] if x not in 份['行們']]], '選': 選}

def _東西不換再讀(題: str, 用, 不換: tuple) -> dict | None:
    import 換了還分得出
    原題 = 題
    for 名 in (x for x in 字表()['進門換說法'] if x not in 不換):
        try:
            換完 = _函式(名)(題)
            if 換完 != 題 and (not _換了東西(題, 換完)) and (not 換了還分得出.丟了(_函式(名), 題, 換完)) and (not 換了還分得出.變成真的(題, 換完)):
                題 = 換完
        except 分不清:
            return None
        except Exception:
            continue
    return None if _換了東西(原題, 題) else _解一次(題, 用)

def _能照原就照原(題: str, 用, 不換: tuple, 果: dict) -> dict:
    if 果['判'] != '答' or not 果.get('換過') or 接基本行.中文題(題):
        return 果
    照原 = _東西不換再讀(題, 用, 不換)
    return 照原 if 照原 is not None and 照原['判'] == '答' and (照原['答'] == 果['答']) else 果

def _換完讀(題: str, 用, 不換: tuple) -> dict:
    原題 = 題
    if not 接基本行.中文題(題):
        import 換成問的單位
        import 換了還分得出
        from 概念 import 每一種
        換東西的 = ''
        for 名 in (x for x in 字表()['進門換說法'] if not 每一種.都認得(題)):
            if 名 in 不換:
                if isinstance(不換, _晚點換) and (not 不換.輪得到) and _換得動(名, 題):
                    不換.輪得到 = True
                continue
            try:
                換完 = _函式(名)(題)
                新題 = 題 if 換了還分得出.丟了(_函式(名), 題, 換完) or 換了還分得出.變成真的(題, 換完) else 換完
                if 新題 != 題 and (not 換東西的) and _換了東西(題, 新題):
                    換東西的 = 名
                題 = 新題
            except 分不清 as e:
                return {'判': '拒', '答': None, '因': str(e), '選': [], '表': '', '行們': [], '問行們': [], '路由': [], '說了算': str(e), '題目沒說': True}
            except Exception as e:
                記當掉(名, 題, e)
        if not _看到幾句.get() and (站 := _問到哪一站(題, 用)) is not None:
            return 站
        from 概念 import 假設
        if (先 := 假設.先算現在有幾個(題)) and (現在 := 解(先[0], 用))['判'] == '答':
            果 = 解(先[1].replace(假設.現在幾個, str(現在['答'])), 用)
            return {**果, '選': [*果.get('選', []), 語.行('選', '先算現在有幾個', 現在['答'], 先[0], 指揮)]}
        from 概念 import 問的就是那句
        if (少 := 問的就是那句.只留那句(原題)) != 原題 and (果 := 解(少, 用))['判'] == '答':
            return {**果, '選': [*果.get('選', []), 語.行('選', '問的就是那句', 果['答'], 少, 指揮)]}
        if (少 := 換成問的單位.拿掉換算(題)) != 題 and (果 := 解(少, 用))['判'] == '答':
            return 果
    else:
        for 名 in 字表()['中文進門換說法']:
            題 = _函式(名)(題)
        from 概念 import 沒說清楚
        if (缺 := 沒說清楚.照中文(題)):
            return {'判': '拒', '答': None, '因': 缺, '選': [], '表': '', '行們': [], '問行們': [], '路由': [], '說了算': 缺, '題目沒說': True}
    果 = _解一次(題, 用)
    if 果['判'] == '答' and 題 != 原題 and (not 接基本行.中文題(題)) and _換了東西(原題, 題):
        果 = {**果, '換過': 換過行(換東西的 or '好幾支接著換', 原題, 題, [])}
        果 = _能照原就照原(原題, 用, 不換, 果)
    if 用 is None and 果['判'] != '答' and (not 接基本行.中文題(題)):
        import 省了東西
        from 概念 import 平分給誰, 每_只看一個, 每_旁枝, 跟帳無關
        if '矛盾' in str(果['因']) and (not 果.get('題目沒說')):
            全, 為 = __import__('概念.成對動作', fromlist=['兜攏']).兜攏(題, 果['行們'])
            if 全 and (新 := _照原句(全, 用))['判'] == '答':
                return {**新, '選': [*新.get('選', []), 語.行('選', '兜攏', 新['答'], 為, 指揮)]}
        少, 掉 = 跟帳無關.拿掉給誰(原題)
        if 掉 and (新 := _照原句(少, 用))['判'] == '答':
            return {**新, '選': [*新.get('選', []), *(語.行('丟', s, '只說是要給誰的', 指揮) for s in 掉)]}
        少, 掉 = 跟帳無關.拿掉尾巴(原題)
        if 掉 and (not 果.get('題目沒說')) and ((新 := _照原句(少, 用))['判'] == '答'):
            return {**新, '選': [*新.get('選', []), *(語.行('丟', s, '沒有數的尾巴，後面沒再提', 指揮) for s in 掉)]}
        if not 果.get('題目沒說') and 0 < len({d['原句'] for d in 語.取欄(果.get('行們') or [], '不懂')}) <= 2:
            少, 掉 = 跟帳無關.拿掉旁枝(原題, lambda 句: any(map(事實們, (讀過 := 讀一句(句, 讀者們())))) and (not any((語.取(x, '不懂') for x in 讀過))))
            if 掉 and (新 := _照原句(少, 用))['判'] == '答':
                return {**新, '選': [*新.get('選', []), *(語.行('丟', s, '旁枝：沒有數，別句沒再提', 指揮) for s in 掉)]}
        if not 果.get('題目沒說'):
            if (件 := 平分給誰.先問一份(原題)) and (一 := _照原句(件['問什麼'], 用))['判'] == '答' and re.fullmatch('\\d+', str(一['答'])):
                值 = int(str(一['答'])) * 件['乘'] if '乘' in 件 else (件['補滿'] - int(str(一['答']))) % 件['補滿']
                return {**一, '答': str(值), '選': [*一.get('選', []), 語.行('選', '先問一份', 一['答'], f"先問：{件['問什麼']}，再{('乘 ' + str(件['乘']) if '乘' in 件 else '補滿 ' + str(件['補滿']))}", 指揮)]}
            瘦, 掉 = 每_旁枝.照題(原題)
            丟 = [語.行('丟', s, '「每」那句旁邊的話：沒有數，別處沒再提', 指揮) for s in 掉]
            if (件 := 每_只看一個.要先求(瘦)):
                一 = _照原句(件['問什麼'], 用)
                if 一['判'] != '答' and (not 一.get('題目沒說')) and 件.get('退'):
                    件, 一 = ({**件, '問什麼': 件['退']}, _照原句(件['退'], 用))
                if 一['判'] == '答' and re.fullmatch('-?\\d+(?:[./]\\d+)?', str(一['答'])) and (件['問做過的'] or not _有數說不出理由(件['問什麼'], 一)):
                    from fractions import Fraction
                    值 = Fraction(str(一['答'])) * int(件['乘'])
                    return {**一, '答': str(值), '選': [*一.get('選', []), *丟, 語.行('選', '只看一個', 一['答'], f"每一個都一樣：先讀一個（{件['問什麼']}），再乘 {件['乘']}", 指揮)]}
            if 瘦 != 原題 and (新 := _照原句(瘦, 用))['判'] == '答' and ('集合帳' not in str(新.get('因'))):
                return {**新, '選': [*新.get('選', []), *丟]}
        if (全 := 省了東西.問什麼(原題)) != 原題 and (新 := _照原句(全, 用))['判'] == '答':
            return {**新, '選': [*新.get('選', []), 語.行('選', '問的東西省掉了', 新['答'], 全, 指揮)]}
    if 果['判'] != '答' and (not 果.get('題目沒說')) and 接基本行.中文題(題) and ((少 := 接基本行.先放一邊(題)) != 題):
        退 = 解(少, 用)
        if 退['判'] == '答':
            return {**退, '選': [*退.get('選', []), 語.行('選', '先放一邊', 退['答'], 少, 指揮)]}
    if 果['判'] != '答' and (not 果.get('題目沒說')) and 接基本行.中文題(題) and ((少 := 接基本行.只說場面(題)) != 題):
        退 = 解(少, 用)
        if 退['判'] == '答':
            return {**退, '選': [*退.get('選', []), 語.行('選', '只說場面', 退['答'], 少, 指揮)]}
    if 果['判'] != '答' and (not 果.get('題目沒說')) and 接基本行.中文題(題) and (not _再試中.get()):
        們 = 零件們答(接基本行.只說場面(接基本行.先放一邊(題)), 用)
        if 們 and len({str(退['答']) for _, _, 退 in 們}) == 1:
            _, _, 退 = 們[0]
            return {**退, '選': [*退.get('選', []), *(語.行('選', 名, r['答'], 換, 指揮) for 名, 換, r in 們)]}
        if 們:
            因 = '幾支零件答得不一樣：' + '、'.join((f"{名} {r['答']}" for 名, _, r in 們))
            return {**果, '因': 因, '選': [*果.get('選', []), *(語.行('選', 名, r['答'], 換, 指揮) for 名, 換, r in 們)]}
    if 用 is None and 果['判'] != '答' and (not 果.get('題目沒說')) and (果.get('說了算') != '兩邊答得不一樣') and (新 := 接基本行.新開的()):
        with 接基本行.只用本來開的():
            退 = _解一次(題, 用)
        少讀 = {f[0] for f in 事實們(果['行們'])} - {f[0] for f in 事實們(退['行們'])}
        if 退['判'] == '答' and (not any((拿(名).退回不能少 for 名 in 少讀))):
            return {**退, '退回': {'新開的': 新, '沒接上': 果['因'], '路由': 果.get('路由', [])}}
    return 果

def _動了幾個沒說(行們: list, 帳, 問行們: list) -> str:
    from 基本.查 import 用處的字
    沒說 = {d['代號']: _字和位(d['原字'])[0] for d in 語.取欄(行們, '空') if d['缺'] == '數' and d['原字'] and (_字和位(d['原字'])[0].lower() in 用處的字('沒說幾個'))}
    格們 = lambda f: set(_帳格(_換(f, 帳.填)))
    問的 = set().union(*map(格們, 事實們(問行們)), set())
    問動 = [_換(g, 帳.填) for g in 事實們(問行們) if 拿(g[0]).搬東西]
    return next((f'動了 {沒說[x]}，幾個沒說' for f in 事實們(行們) if 拿(f[0]).搬東西 and f not in 事實們(問行們) for x in map(str, 攤(f)) if x in 沒說 and 格們(f) & 問的 and (not any((g[0] == f[0] and g[3:6] == _換(f, 帳.填)[3:6] for g in 問動)))), '')

def _問的那格(帳, 問行們: list) -> tuple:
    問們 = [_換(f, 帳.填) for f in 事實們(問行們)]
    return (問們[0][3], 問們[0][4]) if len(問們) == 1 and 問們[0][0] == '量' and (str(問們[0][5]) == 'x') else ()

def _一起做的沒說(帳, 問行們: list) -> str:
    if not (格 := _問的那格(帳, 問行們)) or any((d['缺'] == '人' and (not d['原字']) for d in 語.取欄(問行們, '空'))):
        return ''
    誰, 物 = 格
    全 = [g for g in (_換(f, 帳.填) for f in 帳.事實) if 物 in {y for x in 攤(g[3:]) for y in re.split('[.@]', str(x))} and 'x' not in g]
    一起 = [g for g in 全 if g[0] == '移轉' and any((誰 in (人們 := str(x).split('+')) and len(人們) > 1 for x in g[3:5]))]
    if len(一起) != 1 or any((g is not 一起[0] and (g[0] not in ('量', '移轉') or not {str(x) for x in g[3:5]} <= {誰, '外', 物}) for g in 全)):
        return ''
    return f"{'、'.join((帳.提過[x].字 for y in 一起[0][3:5] if '+' in str(y) for x in str(y).split('+') if x in 帳.提過))} 一起 {一起[0][6]} 個，各幾個沒說"

def _做幾天沒說(帳, 問行們: list) -> str:
    問 = [_換(f, 帳.填) for f in 事實們(問行們)]
    身 = [_換(f, 帳.填) for f in 帳.事實 if f not in 事實們(問行們)]
    if len(問) != 1 or 問[0][0] != '做量' or str(問[0][6]) != 'x' or (not 身) or any((f[0] != '做率' or f[3] != 問[0][3] for f in 身)):
        return ''
    return f'只說了每個 {(帳.提過[身[0][6]].字 if 身[0][6] in 帳.提過 else str(身[0][6]))} 做多少，做了幾個沒說'

def _原來幾個沒說(帳, 問行們: list) -> str:
    if not (格 := _問的那格(帳, 問行們)):
        return ''
    全 = sorted((g for g in (_換(f, 帳.填) for f in 帳.事實) if g[0] in ('量', '移轉') and 'x' not in g and (格[1] in (g[4] if g[0] == '量' else g[5],))), key=lambda g: int(g[2][1:]))
    if len((他的 := [g for g in 全 if 格[0] in g[3:5]])) == 1 and 他的[0][0] == '移轉' and (他的[0][3] == '外') and (格[0] in 帳.提過) and (帳.提過[格[0]].類 == '人') and any((格名 == '依' and '又一份' in __import__('基本.查', fromlist=['x']).字的用處(字.lower()) for 格名, _, 字 in _文們(_源們(帳.行們)[他的[0][1]]))):
        return f'{帳.提過[格[0]].字} 又多了 {他的[0][6]} 個，本來有幾個沒說'
    if len(全) < 2 or any((g[0] == '量' for g in 全)) or 全[0][4] != '外' or any((int(g[2][1:]) == int(全[0][2][1:]) for g in 全[1:])):
        return ''
    return f'最早是少了 {全[0][6]} 個，那之前有幾個沒說'

def _問起初可是沒說(帳, 行們: list, 問行們: list) -> str:
    from 基本.查 import 字的用處
    if not (格 := _問的那格(帳, 問行們)) or 事實們(問行們)[0][2] != 't0':
        return ''
    別的 = [g for g in (_換(f, 帳.填) for f in 帳.事實) if 'x' not in map(str, g) and 格[1] in {y for x in 攤(g[3:]) for y in re.split('[.@+]', str(x))}]
    光了 = any(('全部' in 字的用處(w.lower()) for r in 行們 for w in re.findall('\\(文 依@\\d+ "([A-Za-z]+)"\\)', str(r))))
    if not 別的 or 光了 or any((g[0] != '移轉' or not str(g[6]).isdigit() or g[2] == 't0' for g in 別的)):
        return ''
    return '題目沒說原本有幾個，只說了後來動了幾個'

def _各幾個沒說(帳, 問行們: list) -> str:
    問們 = 事實們(問行們)
    問的 = {tuple(格) for f in 問們 for 人, *物 in _帳格(_換(f, 帳.填)) for 格 in ((p, *物) for p in str(人).split('+'))}
    全 = [_換(f, 帳.填) for f in 帳.事實 if f not in 問們]
    for f in 全:
        格們 = [tuple(x.partition('@')[0].split('.', 1)) for x in f[4][1:]] if f[0] == '加總' and str(f[3]).isdigit() and isinstance(f[4], list) and (f[4][:1] == ['部']) else []
        知 = {(str(g[3]), str(g[4])) for g in 全 if g[0] == '量' and str(g[5]).isdigit()}
        別的事 = [g for g in 全 if g is not f and {o for _, *os in 格們 for o in os} & {str(x) for x in 攤(g)}]
        if len(格們) > 2 and all((len(x) == 2 for x in 格們)) and {*格們} & 問的 and (len({*格們} & 知) < len(格們) - 1) and (len({*格們} & 問的) == 1) and (not {*格們} & 問的 & 知) and all((g[0] == '量' and str(g[5]).isdigit() for g in 別的事)):
            return '只說了合起來（或平均）多少，' + '、'.join((帳.提過[p].字 if p in 帳.提過 else p for p, o in 格們 if (p, o) not in 知)) + ' 各幾個沒說'
        if 1 < len(格們) and all((len(x) == 2 for x in 格們)) and (0 < len({*格們} & 問的) < len(格們)) and (not any((g is not f and {o for _, o in 格們} & {str(x) for x in 攤(g)} and (not (g[0] == '量' and str(g[3]) not in {p for p, _ in 格們})) for g in 全))):
            誰們 = [x[len({o for _, o in 格們}) > 1] for x in 格們]
            return '只說了 ' + '、'.join((帳.提過[k].字 if k in 帳.提過 else k for k in 誰們)) + f' 合起來 {f[3]}，各幾個沒說'
    return ''

def 只照句子讀(題: str) -> dict:
    留 = (list(路由們), list(錯們), list(補讀們))
    try:
        return _解一次(題, 讀者們())
    finally:
        路由們[:], 錯們[:], 補讀們[:] = 留
__import__('放在別處').交給我(只照句子讀)

def _解一次(題: str, 用=None) -> dict:
    if not 接基本行.中文題(題):
        from 基本 import 挑
        for 名 in 字表()['先換名字']:
            好認, 回 = _函式(名)(題)
            if 回:
                break
        else:
            好認, 回 = 挑.好認的名字(題)
        if 回:
            換回 = lambda x: re.sub(f"\\b(?:{'|'.join(回)})\\b", lambda m: 回[m[0]], x) if isinstance(x, str) else [換回(y) for y in x] if isinstance(x, list) else {k: 換回(v) for k, v in x.items()} if isinstance(x, dict) else x
            return 換回(解(好認, 用))
    import copy
    import 一題內記住

    def 算():
        果 = _解一次算(題, 用)
        return (果, list(錯們), list(路由們), list(補讀們))
    鍵 = (題, None if 用 is None else tuple(用), 接基本行.退回了(), _看到幾句.get())
    果, 錯, 路, 補 = 一題內記住.取('解一次', 鍵, 算)
    錯們[:], 路由們[:], 補讀們[:] = (錯, 路, 補)
    return copy.deepcopy(果)

def _查字典再讀(題: str, 果: dict) -> dict:
    import 整理_字典
    描述, 問句, *_ = 切題(題)
    if any((x.startswith('缺｜') for x in 果['行們'])):
        return 果
    if not (查們 := 整理_字典.補(果['行們'], 接基本行.基本行(問句))):
        return 果
    新 = _解(' '.join([*描述, *整理_字典.說成描述(查們), 問句]), 讀者們())
    return {**新, '行們': [*新['行們'], *查們]} if 新['判'] == '答' else 果

def _解一次算(題: str, 用=None) -> dict:
    錯們.clear()
    路由們.clear()
    補讀們.clear()
    import 拔問
    from 概念 import 傳行, 後面多一段
    題, 幾位 = 拔問.拿掉吩咐(題)
    if 接基本行.中文題(題):
        from 常識 import 中文數
        題 = 中文數.一個一個數(題)
    try:
        with 傳行.這一題() as 帳:
            果 = _解(題, 用 if 用 is not None else 接基本行.中文部件們() if 接基本行.中文題(題) else 讀者們())
        if 果['判'] != '答' and (not 帳.停) and (用 is None) and (not 接基本行.中文題(題)):
            果 = _查字典再讀(題, 果)
        if 帳.停:
            return {**果, '判': '拒', '答': None, '因': f'超時：一題傳超過 {傳行.一題最多} 行', '選': [], '表': '', '出錯': [], '最後幾行': list(帳.最後)}
        if 果['判'] == '答' and (沒用 := _補讀的數沒用到(題, 果['答'], 用)):
            果 = 擋下.擋(果, f'{沒用}，讀懂了可是沒有算進去')
        if 果['判'] == '答' and (漏了 := 後面多一段.還沒算的不變(題)):
            果 = 擋下.擋(果, 漏了)
        果 = _照要答(題, 果)
        if 幾位 is not None and 果['判'] == '答' and ((F(str(果['答'])) * 10 ** 幾位).denominator != 1):
            果 = 擋下.擋(果, f'要取到小數第 {幾位} 位，還不會')
        if 果['判'] == '答' and (漏 := (_共用擋法(題, 果) or __import__('出口檢查').除外的沒算(題, 果))):
            果 = 擋下.擋(果, f'出口檢查：{漏}')
    except Exception as e:
        _記錯(e, 題)
        果 = {'判': '拒', '答': None, '因': f'當掉：{type(e).__name__}', '行們': [], '問行們': []}
    import 是誰的
    from 概念 import 整題零件
    開, 只 = 整題零件.開著的()
    if 用 is None and 開:
        旁 = 整題零件.答(__import__('概念.成對動作', fromlist=['換進']).換進(題, 果.get('行們') or []), 只, 回字條)
        if 旁['答'] is None and (not 旁.get('題目沒說')) and (not 接基本行.中文題(題)) and ((搬 := __import__('描述搬到前面').照題(題)) != 題):
            旁 = 整題零件.答(搬, 只, 回字條)
        if 旁['答'] is not None and 旁['誰'] != ['買單'] and (not 接基本行.中文題(題)) and any((re.fullmatch('x/\\d+|裝滿幾組', d['要']) for d in 語.取欄(接基本行.基本行(切題(題)[1]), '要'))):
            旁 = {**旁, '答': (值 := _換成要的(題, 旁['答'])[0]) and str(值)}
        果 = {**果, '旁答': 旁}
        if 開 == '交' and 旁.get('題目沒說') and (果['判'] != '答') and (not 果.get('說了算')):
            果 = {**果, '因': 旁['題目沒說'], '說了算': 旁['題目沒說'], '題目沒說': True}
        elif 開 == '交' and 旁.get('題目沒說') and (果['判'] == '答') and any((d['代號'] == '問句去表上拿' for d in 語.取欄(果.get('問行們') or [], '選'))):
            pass
        elif 開 == '交' and 旁.get('題目沒說') and (果['判'] == '答'):
            果 = {**擋下.擋(果, 旁['題目沒說']), '說了算': 旁['題目沒說'], '題目沒說': True}
        if 旁['答'] is None and 果['判'] != '答' and (not 果.get('說了算')) and str(果.get('因') or '').endswith('多少錢沒說') and (not 語.取欄(果['行們'], '不懂')):
            果 = {**果, '說了算': str(果['因']), '題目沒說': True}
        if 開 == '交' and 旁['答'] is not None and 整題零件.其實說了(旁, str(果.get('說了算') or '')):
            果 = {**果, '說了算': '', '題目沒說': False}
        if 開 == '交' and 旁['答'] is not None and (not 錯們):
            全 = set(切題(題)[0]) if '集合帳' in 旁['誰'] else None
            漏 = _後來又放了(題) or 果.get('說了算') or (果['因'] if 果['判'] != '答' and (是誰的.看帳也是猜(果['因']) or '沒說變了多少' in str(果['因'] or '')) else '') or next((果['因'] for x in 果.get('少算') or () if 果['判'] != '答' and 答案整理.一樣(x, 旁['答'])), '') or _共用擋法(題, {**果, '判': '答', '答': 旁['答'], '行們': 旁['行們'], '問行們': []}, 全) if 果['判'] != '答' else ''
            if 漏:
                果 = {**果, '因': 果['因'] or f'出口檢查：{漏}', **({'說了算': str(漏), '題目沒說': True} if '沒說變了多少' in str(漏) else {})}
            elif 果['判'] != '答' and _多幾個說不準(果['行們']):
                果 = {**果, '因': '多的那幾個是比前面那個多，還是又有這幾個，沒說', '說了算': '兩種讀法答得不一樣'}
            elif 果['判'] != '答':
                果 = {**果, '判': '答', '答': 旁['答'], '因': '整題零件：' + '、'.join(旁['誰']), '行們': list(dict.fromkeys(旁['行們'])), '問行們': [], '選': [], '表': '', '說了算': '', '別支沒懂的': 果['行們']}
            elif 果.get('不看時候') and 答案整理.漏看時候(果, 旁):
                pass
            elif 答案整理.只差元和分(題, 果['答'], 旁['答']):
                pass
            elif not 答案整理.一樣(果['答'], 旁['答']) and _只又說裡面有幾個(果):
                果 = {**果, '兩邊': f"{果['答']}、{旁['答']}：聽前面的"}
            elif not 答案整理.一樣(果['答'], 旁['答']) and (not _多幾個說不準(果['行們'])) and (多 := ('乙' if 整題零件.多讀到一件(旁) and (not 跟自己那天比(果['行們'])) else _誰讀得多(題, 果, 旁, 只))):
                果 = {**果, '兩邊': f"{果['答']}、{旁['答']}：聽{('整題零件' if 多 == '乙' else '前面')}的", **({'答': 旁['答'], '因': '整題零件：' + '、'.join(旁['誰']), '行們': list(dict.fromkeys(旁['行們'])), '問行們': [], '選': [], '表': '', '說了算': '', '別支沒懂的': 果['行們']} if 多 == '乙' else {})}
            elif not 答案整理.一樣(果['答'], 旁['答']):
                果 = {**擋下.擋(果, f"兩邊答得不一樣：{果['答']}、{旁['答']}"), '說了算': '兩邊答得不一樣'}
    if 果.get('判') == '答' and (點 := 果.get('時點')):
        import 事實_時間點
        果 = {**果, '答': 事實_時間點.寫成幾點(果['答'], 語.拆(點)[1]['說了沒'] == '說了上午下午')}
    錯 = list(dict.fromkeys(錯們))
    return {**果, '路由': list(路由們), '出錯': 錯, **({'判': '拒', '答': None, '因': f'程式出錯：{錯[0]}', '選': [], '表': ''} if 錯 else {})}

def _只又說裡面有幾個(果: dict) -> bool:
    帳 = 指揮帳([*果['行們'], *(果.get('問行們') or [])])
    事, 問 = ([_換(f, 帳.填) for f in 事實們(果['行們'])], [_換(f, 帳.填) for f in 事實們(果.get('問行們') or [])])
    if len(問) != 1 or 問[0][0] != '量' or 問[0][5:] != ['x']:
        return False
    說了 = [f for f in 事 if f[0] == '量' and f[3:5] == 問[0][3:5] and str(f[5]).isdigit()]
    return len(說了) == 1 and len(事) > 1 and all((f is 說了[0] or (f[0] == '份' and f[3:5] == 問[0][3:5]) for f in 事))

def _多幾個說不準(行們: list) -> bool:
    return any((re.match('\\(比較 \\S+ \\S+ 容器\\S+ 空\\d+ \\S+ 差 ', x) for x in 行們))

def 跟自己那天比(行們: list) -> bool:
    return any((f[0] == '比做量' and f[3] == f[5] for f in 事實們(行們)))

def _誰讀得多(題: str, 果: dict, 旁: dict, 只) -> str:
    if 接基本行.中文題(題):
        return ''
    import 讀得多
    from 概念 import 整題零件
    if any((d['代號'] == '問句去表上拿' for d in 語.取欄(果.get('問行們') or [], '選'))):
        return '甲'
    if 果.get('走進來的也算'):
        return '甲'
    if __import__('概念.成對動作', fromlist=['後來才放進去']).後來才放進去(果['行們']):
        return '甲'
    if str(果.get('表')).startswith('還了'):
        return '甲'
    if 旁['誰'] == ['哪天幾個'] and 跟自己那天比(果['行們']):
        return '甲'
    if 旁['誰'] == ['買單'] and __import__('概念.買單', fromlist=['退了錢']).退了錢(旁['行們']):
        return '乙'
    if 果.get('放在別處'):
        return '甲'
    留 = (list(路由們), list(錯們), list(補讀們))
    字 = lambda x: None if x is None else str(x)
    甲 = {'答': 字(果['答']), '表': '\n'.join([*果['行們'], *果['問行們'], str(果['表'])]), '丟': [段[1] for x in 果.get('選') or () if (段 := str(x).split('｜'))[0] == '丟' and len(段) > 2 and 段[2].startswith('沒讀懂')]}
    try:
        if 旁['誰'] and all((getattr(__import__('importlib').import_module(整題零件.們[x]), '自己交代完', lambda _: False)(旁['行們']) for x in 旁['誰'])) and 讀得多.乙全用到(題, 甲['答'], 字(旁['答']), lambda q: 字(解(q, 用=讀者們())['答']), lambda q: 字(整題零件.答(q, 只, 回字條)['答'])):
            return '乙'
        return 讀得多.誰讀得多(題, 甲, {'答': 字(旁['答'])}, lambda q: 字(解(q, 用=讀者們())['答']), lambda q: 字(整題零件.答(q, 只, 回字條)['答']))
    finally:
        路由們[:], 錯們[:], 補讀們[:] = 留

def _買價只看買的(描述: list, 小問: str) -> list:
    if not re.search('\\bcost\\?$', 小問):
        return 描述
    誰 = lambda 句, 動: m[1] if (m := re.match(f'([A-Z][a-z]+) (?:{動})\\b', str(句))) else ''
    買的 = {誰(句, 'buys|bought') for 句 in 描述} - {''}
    return [句 for 句 in 描述 if 誰(句, 'sells|sold') not in 買的 or not 誰(句, 'sells|sold')]

def 回字條(條: dict, 用表=None) -> tuple:
    if 條['線索'] == '讀者答':
        留 = (list(路由們), list(錯們), list(補讀們))
        果 = 讀者自己(條['問什麼'])
        果 = 解(條['問什麼']) if 果['判'] != '答' and (not _先問的.get()) else 果
        路由們[:], 錯們[:], 補讀們[:] = 留
        怎 = next((d['怎麼算'] for d in 語.取欄((果.get('旁答') or {}).get('行們') or [], '補好') if str(果['答']) == str(d['值'])), '')
        return (str(F(str(果['答']))), 怎) if 果['判'] == '答' and re.fullmatch('-?\\d+(?:[./]\\d+)?', str(果['答'])) else (None, str(果['因']))
    if 條['線索'] != '有幾個':
        return (None, f"不知道誰會答「{條['線索']}」")
    from 概念 import 整題零件, 行成事實
    留 = (list(路由們), list(錯們), list(補讀們))
    果, 旁 = (解(條['問什麼'], 用=[行成事實.讀]), 整題零件.答(條['問什麼']))
    if 果['判'] != '答' and 旁['答'] is None:
        果 = 解(條['問什麼'], 用=讀者們())
    路由們[:], 錯們[:], 補讀們[:] = 留
    們 = {str(F(str(x))) for x in (果['答'], 旁['答']) if x is not None}
    if len(們) > 1:
        return (None, f"兩邊數得不一樣：{'、'.join(sorted(們))}")
    if 們:
        沒答 = 果['因'] if 果['答'] is None else 旁['因'] if 旁['答'] is None else ''
        return (們.pop(), f'另一邊沒答：{沒答}' if 沒答 and 沒答 != '都說不歸它' else '')
    return (None, 果['因'] or 旁['因'])

def _共用擋法(題: str, 果: dict, 算過=None) -> str:
    import 出口檢查
    import 寫了沒讀進去
    import 寫明沒照算
    return (出口檢查.問句沒用到_照基本行(*切題(題)[:2]) if 接基本行.中文題(題) else 出口檢查.問句沒用到(題, '', _記成進出的句(題, [*果['行們'], *果['問行們']]) if 算過 is None else 算過)) or 寫了沒讀進去.問的地方沒說過(題, 切題(題)[1], '', 果) or 寫明沒照算.新版不會換說法(題, '到' in 果, any((isinstance(x, str) and x.startswith('補好｜求日量｜') for x in 果['行們']))) or 寫了沒讀進去.原本答成後來的(題, 切題(題)[1], '', 果) or 寫了沒讀進去.還沒到卻先算了(題, 切題(題)[1], '', 果) or __import__('概念.跟帳無關', fromlist=['跟帳無關']).做了沒說幾個(*切題(題)[:2]) or ('那幾個不是這時候做的，用不到料' if not 接基本行.中文題(題) and str(果.get('答')) not in re.findall('\\d+', 題) and __import__('做幾個用掉多少').說了料可是沒做(題) else '')

def _補讀的數沒用到(題: str, 答, 用) -> str:
    from 概念 import 傳行
    for 句 in dict.fromkeys(補讀們):
        for m in re.finditer('\\d+', 句) if 句 in 題 else ():

            def 改成(n) -> dict:
                留 = (list(路由們), list(錯們), list(補讀們))
                try:
                    with 傳行.這一題():
                        return _解(題.replace(句, 句[:m.start()] + str(n) + 句[m.end():], 1), 用 if 用 is not None else 讀者們())
                finally:
                    路由們[:], 錯們[:], 補讀們[:] = 留
            if all(((新 := 改成(n))['判'] == '答' and F(str(新['答'])) == F(str(答)) for n in (int(m[0]) + 1, int(m[0]) * 2 + 3))):
                return m[0]
    return ''

def _照要答(題: str, 果: dict) -> dict:
    if 果['判'] == '答' and any((f[-1] == 'x' and any((x in ('成', '多成', '少成') for x in f[3:])) for f in 事實們(果['問行們']))):
        值 = F(str(果['答'])) * 100
        return {**果, '答': str(值), '選': [*果['選'], 語.行('選', '照要答', str(值), f'x*100：{切題(題)[1]}', 指揮)]}
    if 果['判'] != '答' or not any((re.match('(?i)x [a-z]', w) for 源 in _源們(果['問行們']).values() for _, _, w in _文們(源))):
        return 果
    值, 因 = _換成要的(題, 果['答'])
    if 值 is None:
        return 擋下.擋(果, f'照問句換成要的樣子：{因}')
    return {**果, '答': 值, '選': [*果['選'], 語.行('選', '照要答', str(值), f'{因}：{切題(題)[1]}', 指揮)]}

def _換成要的(題: str, 幾個) -> tuple:
    from 概念 import 照要答
    try:
        (值, 因), *多 = 照要答.答(切題(題)[1], [F(str(幾個))])
    except ValueError:
        return (None, '不是一個數')
    return (None, '問了好幾件') if 多 else (值, 因)

def _記成進出的句(題: str, 行們: list) -> set:
    描述 = 切題(題)[0]
    import 是誰的
    from 常識 import 在那裡的身分
    帳 = 指揮帳(行們)
    物們 = lambda f: {o for _, o in _帳格(_換(f, 帳.填))}
    問物 = {o for f in 帳.事實 if {'x', '-x'} & set(攤(f)) and 拿(f[0]).說有多少 for o in 物們(f)}
    裡的 = {(帳.填.get(f[4], f[4]), str(f[5])) for f in 帳.事實 if f[0] == '份'}
    是那種 = lambda 物: any((物 == q or (物 in 帳.提過 and any((群 == q and 詞形.幹(樣) == 詞形.幹(帳.提過[物].字) for 群, 樣 in 裡的))) or ({物, q} <= {*帳.提過} and 是誰的.小類(帳.提過[物].字, 帳.提過[q].字)) or 是誰的.算在裡面(物, q, 帳.提過) or ({物, q} <= {*帳.提過} and 在那裡的身分.看過(帳.提過[物].字, 帳.提過[q].字)) for q in 問物))
    裝著的 = {_換(f, 帳.填)[4] for f in 帳.事實 if 拿(f[0]).一個配幾個 and _換(f, 帳.填)[5] in 問物}
    幾句 = {int(re.match('S(\\d+)', f[1])[1]) for f in 帳.事實 if 拿(f[0]).搬東西 and any((是那種(o) or o in 裝著的 for o in 物們(f)))}
    幾句 |= {int(re.match('S(\\d+)', f[1])[1]) for f in 帳.事實 if f[0] in ('份', '做量') and __import__('概念.還有多少工作', fromlist=['做完的']).做完的(_換(f, 帳.填), 帳.提過)}
    幾句 |= {int(re.match('S(\\d+)', f[1])[1]) for f in 帳.事實 if f[0] in ('份', '做量') and __import__('概念.還有多少工作', fromlist=['做完的']).做完的(_換(f, 帳.填), 帳.提過)}
    原, 第, i, 上 = ({int(d['號']): d['原句'] for d in 語.取欄(行們, '拆')}, {}, -1, None)
    for n in sorted((int(d['號']) for d in 語.取欄(行們, '句'))):
        i += 原.get(n) is None or 原[n] != 上
        第[n], 上 = (i, 原.get(n))
    return {描述[第[n]] for n in 幾句 if 第.get(n, n) < len(描述) and n in 第}

def _解(題: str, 用: list, 切好=None) -> dict:
    描述, 問句, 搬來 = 切好 or 切題(題)
    from 概念 import 值多少, 只算幾邊, 留下其餘, 相距, 跟帳無關
    兩果 = [_解(題, 用, (描述, 問, 搬來)) for 問 in 值多少.拆問(描述, 問句) or ()]
    if 兩果 and all((r['判'] == '答' for r in 兩果)):
        幾, 價 = 兩果
        return {**幾, '答': F(str(幾['答'])) * F(str(價['答'])), '行們': [*價['行們'], *[x for x in 幾['行們'] if x not in 價['行們']]], '選': [*幾['選'], *價['選'], 語.行('選', '值多少', f"{幾['答']}×{價['答']}", '有幾個 × 一個多少錢', 指揮)]}
    if 兩果:
        return {**next((r for r in 兩果 if r['判'] != '答')), '因': f"值多少＝幾個 × 一個多少錢；{next((r['因'] for r in 兩果 if r['判'] != '答'))}"}
    if not 接基本行.中文題(題) and (近 := 相距.走近了(描述, 問句)):
        值, 行們, 式 = 近
        return {'判': '答', '答': 值, '因': '', '行們': 行們, '問行們': [], '選': [語.行('選', '相距', 式, 問句, 指揮)], '表': ''}
    if (拆 := 只算幾邊.拆問(描述, 問句)) and (not (搬來 and 拆[1])):
        return _幾邊(題, 用, *拆)
    from 概念 import 假設
    try:
        換 = {} if 接基本行.中文題(題) else 假設.換掉那件(描述, 搬來)
    except 假設.換不了 as e:
        return {'判': '拒', '答': None, '因': str(e), '說了算': str(e), '行們': [], '問行們': [], '選': [], '表': ''}
    if _看到幾句.get():
        return _那幾句為止(題, 描述, 問句, 用)
    if not 換 and (果 := _問到哪(題, 描述[:len(描述) - 搬來], 用)):
        return 果
    if not 換 and (not 接基本行.中文題(題)) and (not 搬來) and (留 := 留下其餘.換(描述, 問句)) and ((果 := _解(題, 用, (*留, 搬來)))['判'] == '答'):
        return {**果, '選': [*果['選'], 語.行('選', '留下其餘', 留[1], 問句, 指揮)]}
    if not 接基本行.中文題(題) and (沒說 := 留下其餘.沒說哪些(描述)):
        return {'判': '拒', '答': None, '因': 沒說, '說了算': 沒說, '題目沒說': True, '路由': [], '行們': [], '問行們': [], '選': [], '表': ''}
    if 換 and (比 := 假設.比真的(問句)):
        兩 = [_解(題, 用, (描述, 比[0], 搬來)), _解(' '.join([*(真 := 描述[:len(描述) - 搬來]), 比[0]]), 用, (真, 比[0], 0))]
        if (不會 := next((r for r in 兩 if r['判'] != '答'), None)):
            return 不會
        if (差 := ((F(str(兩[0]['答'])) - F(str(兩[1]['答']))) * 比[1])) < 0:
            return 擋下.擋(兩[0], f"換了以後 {兩[0]['答']}、真的 {兩[1]['答']}，多還是少跟問的相反")
        return {**兩[0], '答': 差, '行們': [*兩[0]['行們'], *[x for x in 兩[1]['行們'] if x not in 兩[0]['行們']]], '選': [*兩[0]['選'], 語.行('選', '跟真的比', f"{兩[0]['答']}、{兩[1]['答']}", '換過的和真的相減', 指揮)]}
    if any((i in 換 for i in range(len(描述) - 搬來, len(描述)))):
        問句 = 假設.當真(問句)
    丟 = dict(換)
    重讀 = lambda 丟: _解句們(題, [s for i, s in enumerate(描述) if i not in 丟], 問句, sum((i not in 丟 for i in range(len(描述) - 搬來, len(描述)))), 用, [語.行('丟', 描述[i], 因, 指揮) for i, 因 in sorted(丟.items())])
    果 = 重讀(丟)
    if 果['判'] == '答' and (not 接基本行.中文題(題)):
        return _看了那時候(題, 描述, 問句, 用, 果)
    if 果['判'] == '答' or 錯們 or (not 問句.endswith(('?', '？'))):
        return 果
    丟.update(跟帳無關.哪幾句(描述, 問句))
    if not 接基本行.中文題(題) and any((re.match('(?i)if\\b', s) for s in 描述)):
        丟.update(假設.多餘的(描述, lambda 小題: _解(小題, 用)['答']))
    if len(丟) == len(換):
        return 果
    新 = 重讀(丟)
    return 新 if 新['判'] == '答' else 果

def _看了那時候(題: str, 描述: list, 問句: str, 用: list, 果: dict) -> dict:
    import 到哪
    那時, 剩 = 到哪.那時候做的(問句.replace('’', "'"))
    if not 那時:
        return 果
    帳 = 指揮帳([*果['行們'], *果['問行們']])
    問們 = [f for f in 帳.事實 if {'x', '-x'} & set(攤(f))]
    料 = 看(帳, _源們([*果['行們'], *果['問行們']]))
    if len(問們) != 1 or not (料.哪天(問們[0]) or 料.在哪(問們[0])):
        return 果
    末 = 指揮帳(果['行們']).t
    平 = _解句們(題, 描述, 剩, 0, 用, (), 到哪.看到(末, frozenset(range(1, 末 + 1))))
    return {**果, '看了時候': 那時, '不看時候': 平['答'] if 平['判'] == '答' else None}

def _幾邊(題: str, 用: list, 留: list, 丟: list, 問們: list, 算) -> dict:
    from 概念 import 只算幾邊
    果們 = [_解句們(' '.join([*留, 問]), 留, 問, 0, 用) for 問 in 問們]
    好 = next((r for r in 果們 if r['判'] == '答'), None)
    if not 好:
        return 果們[0]
    try:
        值, 怎麼 = 算([F(str(r['答'])) if r['判'] == '答' else None for r in 果們])
    except 只算幾邊.不清 as e:
        return 擋下.擋(好, f'只算幾邊：{e}')
    return {**好, '答': 值, '行們': [*[語.行('丟', s, 怎麼, 指揮) for s in 丟], *好['行們']], '選': [語.行('選', '只算幾邊', 怎麼, ' '.join(問們), 指揮)]}

def _那幾句為止(題: str, 描述: list, 問句: str, 用: list):
    import 到哪
    幾句, 共 = _看到幾句.get()
    (全行, 因), (前行, 因二) = (_收排好(描述, 用), _收排好(描述[:幾句], 用))
    甲, 乙 = ([f[1:] for f in 事實們(x)] for x in (全行, 前行))
    if len(描述) != 共 or 因 or 因二 or 語.取欄(全行, '不懂') or (not 乙) or (甲[:len(乙)] != 乙):
        return {'判': '拒', '答': None, '因': f"問的是中間那個時候，看不出是第幾個時點（{因 or 因二 or '有句沒讀懂'}）", '行們': 全行, '問行們': [], '選': [], '表': ''}
    到 = 指揮帳(前行).t
    return _解句們(題, 描述, 問句, 0, 用, [語.行('選', '看到哪一站', f'看到 t{到} 為止', 問句, 指揮)], 到哪.看到(到, frozenset(range(1, 到 + 1))))

def _問到哪一站(題: str, 用) -> dict | None:
    import 哪一站
    描述, 問, _ = 切題(題)
    分好 = 哪一站.分(描述, 問)
    if not 分好:
        前, 剩 = _問到哪一次(描述, 問)
        分好 = (描述, len(前), 剩) if 剩 != 問 else ()
    if not 分好:
        return None
    全, 幾句, 剩 = 分好
    記 = _看到幾句.set((幾句, len(全)))
    try:
        果 = 解(' '.join([*全, 剩]), 用 or 讀者們())
    finally:
        _看到幾句.reset(記)
    return {**果, '看了時候': '哪一站', '不看時候': None} if 果['判'] == '答' else None
_比一開始 = re.compile('(?i)^(?P<頭>how (?:many|much)) (?P<向>more|fewer|less) (?P<中>.+?)(?: now| at the end| in the end)? (?:than|compared (?:to|with)) (?:(?:what )?(?:he|she|it|they|there) (?:had|did|was|were|started with|began with),? ?)?(?:at (?:the |his |her )?(?:very )?(?:start|beginning|first)|in the beginning|originally|initially|to (?:start|begin) with|(?<=started with)|(?<=began with))\\?$')
_變了多少 = re.compile('(?i)^by how (?:much|many(?: [a-z]+)?) (?:has|have|had|did|does|is|was) (?!.*(?:percent|%|\\bper\\b|\\beach\\b|\\bthan\\b))[^?]*?\\b(?P<向>[a-z]+(?: (?:up|down))?) (?:overall|in total|in all|altogether|from start to finish|since the (?:start|beginning))\\?$')

def _往哪邊(字: str) -> str:
    import 詞形
    from 基本.換寫 import 會變的
    from 基本.查 import 變哪邊
    from 概念.價錢 import 向
    from 概念.比較 import 字表 as 比較字
    頭, _, 尾 = 字.lower().partition(' ')
    if 頭 in (*比較字()['多'], *比較字()['少']):
        return '變多' if 頭 in 比較字()['多'] else '變少'
    原 = 詞形.動詞原形(頭) or 頭
    return ('變多' if 尾 == 'up' else '變少') if 尾 and 會變的(頭) else {'漲': '變多', '跌': '變少'}.get(向(原, True), '') or 變哪邊(原) or ('變了' if 會變的(頭) else '')

def _那一堆(行們: list) -> str:
    帳 = 指揮帳(行們)
    料 = 看(帳, _源們(行們))
    初 = [f for f in (_換(g, 帳.填) for g in 事實們(行們)) if f[0] == '量' and f[2] == 't0' and re.fullmatch('\\d+(?:[./]\\d+)?', str(f[5]))]
    if len(初) != 1 or 初[0][3] not in 帳.提過:
        return ''
    主, 物 = (料.叫(初[0][3]), 料.叫(初[0][4]))
    return f'How many {物} does {主} have?' if 帳.提過[初[0][3]].類 == '人' else f'How many {物} are in the {主}?'

def _跟一開始比(題: str, 描述: list, 問: str, 用: list):
    import 到哪
    m, 變 = (_比一開始.match(問), _變了多少.match(問))
    if not m and (not 變):
        return None
    哪邊 = _往哪邊((m or 變)['向'])
    if not 哪邊:
        return None
    行們, 因 = _收排好(描述, 用)
    if 因 or 語.取欄(行們, '不懂') or (末 := 指揮帳(行們).t) < 1:
        return None
    小問 = f"{m['頭']} {m['中']}?" if m else _那一堆(行們)
    if not 小問:
        return None
    果們 = [_解句們(題, 描述, 小問, 0, 用, [語.行('選', '跟一開始比', f'看到 t{t}', 問, 指揮)], 到哪.看到(t, frozenset(range(1, t + 1)))) for t in (末, 0)]
    if any((x['判'] != '答' for x in 果們)):
        return None
    差 = F(str(果們[0]['答'])) - F(str(果們[1]['答']))
    差 = {'變多': 差, '變少': -差}.get(哪邊, abs(差))
    return {**果們[0], '答': 差, '問行們': [*果們[0]['問行們'], *(x for x in 果們[1]['問行們'] if x not in 果們[0]['問行們'])], '看了時候': 問, '不看時候': None} if 差 > 0 else None

def _問到哪(題: str, 描述: list, 用: list):
    import 到哪
    import 切先後
    if 接基本行.中文題(題):
        return None

    def 沒說過():
        if not (那時 := 到哪.沒說過的時候(問, 描述)):
            return None
        行 = 收描述(描述, 用)
        return {'判': '拒', '答': None, '因': (因 := f'{那時}，前面沒提過'), '行們': 行, '問行們': [], '選': [], '表': '', '說了算': '' if 語.取欄(行, '不懂') else 因}
    問 = 題文末句(題.replace('’', "'"))
    if (比 := _跟一開始比(題, 描述, 問, 用)) is not None:
        return 比
    if (中間 := re.search(' between (?P<甲>(?:the|his|her|their|its) [a-z]+) and (?P<乙>(?:the|his|her|their|its) [a-z]+)\\?$', 問)):
        頭 = 題[:題.rfind(中間[0])] if 中間[0] in 題 else ''
        兩 = [_問到哪(f'{頭} {x}?', 描述, 用) for x in (f"after {中間['甲']}", f"before {中間['乙']}")] if 頭 else []
        return 兩[0] if 兩 and all((x and x['判'] == '答' for x in 兩)) and (兩[0]['答'] == 兩[1]['答']) else None
    if not (點 := 到哪.指(問)):
        return 沒說過()
    拒 = lambda 因: {'判': '拒', '答': None, '因': 因, '行們': 行們, '問行們': [], '選': [], '表': ''}
    行們, 因 = _收排好(描述, 用)
    if 因:
        return 拒(因)
    幾行 = sum((not x.startswith('丟｜S') for x in 行們))
    末, 分好 = (指揮帳(行們).t, False)

    def 說了算(因: str) -> dict:
        return {**拒(因), '說了算': '' if 語.取欄(行們, '不懂') else 因}

    def 都一樣(到們: list, 因: str):
        果們 = [_解句們(題, 描述, 點.剩, 0, 用, [語.行('丟', 點.原文, f"問的是{('之前' if 點.向 == '往前' else '之後')}，看到 t{t} 為止；{因}，答案都一樣", 指揮)], 到哪.照點分(點, t, 事實們(行們))) for t in 到們]
        return 果們[0] if 果們 and all((x['判'] == '答' and x['答'] == 果們[0]['答'] for x in 果們)) else None
    那件 = next((str(x.段) for x in 切先後.切(問句轉換(題文末句(題), ' '.join(描述)) or '?') if x.從句), '') if 點.動 else ''
    if 那件:
        又 = 收描述([*描述, 那件], 用, 搬來=1)[幾行:]
        丟 = [x for x in 又 if 語.種類(x) == '丟']
        if not 丟:
            因 = next((d['詞'] for d in 語.取欄(又, '不懂') if '看不出來' in d['詞']), '')
            if '都對得上' in 因 and (同 := 都一樣([到哪._哪個時點(點, [int(f[2][1:])]) for f in 事實們(行們) if f[1] in re.findall('S\\d+\\.\\d+', 因)], 因)):
                return 同
            if 點.數 and (not 到哪.有沒提過的(點, 描述)) and isinstance((到 := 到哪.找(點, *(料 := (看((帳 := 指揮帳(行們)), _源們(行們)), [_換(f, 帳.填) for f in 事實們(行們)])))[0]), int):
                果 = _解句們(題, 描述, 點.剩, 0, 用, [語.行('丟', 點.原文, f'動作和幾個都對得上，看到 t{到} 為止', 指揮)], 到哪.照點分(點, 到, 料[1]))
                return {**果, '看了時候': 點.原文, '不看時候': None} if 果['判'] == '答' else None
            return 說了算(f'{點.原文}：{因}') if 因 else None
        那們 = [f for f in 事實們(行們) if f[1] in re.findall('S\\d+\\.\\d+', 丟[0])]
        時們 = [int(f[2][1:]) for f in 那們]
        帳 = 指揮帳(行們)
        點 = 到哪.同一個他(點, 看(帳, _源們(行們)), [_換(f, 帳.填) for f in 那們])
        到 = min(時們) - 1 if 點.向 == '往前' else max(時們)
        丟 = 丟 if 到 == 末 else [*丟, 語.行('丟', 點.原文, f"問的是那件事{('之前' if 點.向 == '往前' else '之後')}，看到 t{到} 為止", 指揮)]
        到 = 到哪.照點分(點, 到, 事實們(行們))
    else:
        帳 = 指揮帳(行們)
        料, 表上 = (看(帳, _源們(行們)), [_換(f, 帳.填) for f in 事實們(行們)])
        因, 分好 = (點.原文, True)
        if (到 := 到哪.分邊(點, 描述, 料, 表上)) is None:
            分好 = False
            if 點.剛好:
                return 沒說過()
            到, 因 = 到哪.找(點, 料, 表上) if not 點.去 else (到哪.去之前(點, 描述, 料, 表上), 點.原文)
            因 = '' if 點.去 and 到 is None else 因
            if isinstance(到, list):
                return 都一樣(到, 因) or 說了算(因)
            if 到 is None and 末 == 0 and any((到哪.是這個動作(點.名, v['原形']) for d in 語.取欄(行們, '丟') if d['為什麼'].startswith('沒有數、') for v in 語.取欄(接基本行.基本行(d['丟的']), '動') if v['情形'] == '發生')):
                到 = 0
            if 到 is None:
                因 = 因 or (f'{點.原文}，前面沒提過' if 到哪.沒提過(點, 描述, 題) else '')
                return 說了算(因) if 因 else None
            到 = 到哪.照點分(點, 到, 表上)
        elif not 到.段 and 到.點 is None:
            return 說了算(到.因)
        丟 = [語.行('丟', 點.原文, f"問的是 {因} {('之前' if 點.向 == '往前' else '之後')}，看到 t{到.點} 為止", 指揮)]
    果 = _解句們(題, 描述, 點.剩, 0, 用, 丟, 到)
    if 果['判'] == '答':
        平 = _解句們(題, 描述, 點.剩, 0, 用, (), 到哪.看到(末, frozenset(range(1, 末 + 1))))
        return {**果, '看了時候': 點.原文, '不看時候': 平['答'] if 平['判'] == '答' else None}
    if (到.因 or 分好) and (not 語.取欄([*果['行們'], *果['問行們']], '不懂')):
        return 說了算(到.因 or 果['因'])
    return 果 if 點.名 in 字表()['哪天的字'] or isinstance(點.名, 鐘點) else None
排過 = '說的不是一開始，排到'
裡面裝的 = '裡面裝的'

def _收排好(描述: list, 用: list, 搬來: int=0, 問一開始=True, 照寫的=False, 問剩=False) -> tuple:
    if 照寫的:
        return (收描述(描述, 用, 搬來=搬來), '')
    import 到哪
    行們 = 收描述(描述, 用, 搬來=搬來)
    帳 = 指揮帳(行們)
    料, 表上 = (看(帳, _源們(行們)), [_換(f, 帳.填) for f in 事實們(行們)])
    排, 因 = 到哪.排時候(描述, 料, 表上, 問一開始, 搬來, 問剩)
    行們 = 到哪.寫上以後(行們, 描述, 料, 表上)
    return ([*到哪.換時點(行們, 排), *(語.行('丟', 號, f'{排過} t{t}', 指揮) for 號, t in 排.items())], 因)

def _還沒到的先放著(描述: list, 問句: str) -> tuple:
    from 基本.查 import 用處的字
    if 接基本行.是中文(問句) or not 用處的字('現在') & {*re.findall('[a-z]+', 問句.lower())} or (not 描述):
        return (描述, [])

    def 以後(句):
        動們 = 語.取欄(接基本行.誰是誰(句), '動')
        return bool(動們) and all((d['情形'] == '還沒' for d in 動們)) and any((r['角色'] == '時' for r in 語.取欄(接基本行.誰是誰(句), '角')))
    if 以後(問句) or any((d['情形'] == '還沒' for d in 語.取欄(接基本行.誰是誰(問句), '動'))):
        return (描述, [])
    丟 = [x for x in 描述[1:] if 以後(x)]
    return ([x for x in 描述 if x not in 丟], [語.行('丟', x, '還沒發生，問的是現在', 指揮) for x in 丟])

def _問到哪一次(描述: list, 問句: str) -> tuple:
    序 = '(?:first|second|third|fourth|fifth|last|next)'
    m = re.search(f',? (?:right |just )?(after|before) (the (?:{序} )?[a-z]+|[A-Z][a-z]+(?: [A-Z][a-z]+)*)\\?$', 問句)
    有序 = bool(m and re.match(f'the {序} ', m[2]))
    if 有序:
        import 補省略
        分 = lambda x: [str(y) for y, _ in 補省略.補(x)] if len(re.findall(f'\\bthe {序} ', x)) > 1 else [x]
        分好 = [y for x in 描述 for y in 分(x)]
        描述 = 分好 if all((len(re.findall(f'\\bthe {序} ', y)) < 2 for y in 分好)) else 描述
    們 = [i for i, x in enumerate(描述) if m and re.search(f"(?i)\\b{('' if 有序 else 'at ')}{m[2]}\\b", x)]
    if not 們 or any((re.search(f'(?i)\\b(?:after|before) {m[2]}\\b', 描述[i]) for i in 們)) or len({*re.findall(f'\\b{序}\\b', 描述[們[-1]].lower())}) > 1 or (not 有序 and len(們) > 1):
        return (描述, 問句)
    切 = 們[-1] + 1 if m[1] == 'after' else 們[0]
    if not 切 or (切 < len(描述) and (not all((re.search('\\d', x) for x in 描述[切:])))):
        return (描述, 問句)
    return (描述[:切], 問句[:m.start()] + '?')

def _哪件事(字串: str, 前: str='') -> tuple:
    from 文法部件 import 型別
    from 移轉讀者 import 字 as 移轉字
    限 = 移轉字['限']
    字 = 字串.rstrip('.?').split()
    if not 字 or not 字[0].endswith('ing') or '時間' in 型別(字[0]):
        return ()
    動 = (詞形.查動詞(字[0]) or {}).get('原形') or 字[0]
    if 動 == 字[0] and (not re.search('(?:\\d|dollars?|make|earn|spend|get|by|from) $', 前)):
        return ()
    物 = [w for i, w in enumerate(字[1:], 1) if w not in 限 and '時間' not in 型別(w) and (not (w in ('on', 'in', 'at', 'this', 'last', 'for') and i + 1 < len(字) and ('時間' in 型別(字[i + 1]))))]
    return (動, [詞形.幹(w.lower()) or w.lower() for w in 物])

def _問做哪件事(描述: list, 問句: str) -> tuple:
    import 文法部件
    from 大類小類 import 是一種
    尾 = '\\b(?P<事>[a-z]+ing(?: [A-Za-z]+){0,4})[.?]$'
    m = re.search(' (?P<錢>make|earn|spend|get) (?:.* )?' + 尾, 問句)
    問 = m and _哪件事(m['事'], 問句[:m.start('事')])
    if not 問:
        return (描述, [])
    import 分開說
    描述 = [y for x in 描述 for y in [str(k[0]) for k in 分開說.各做各賺(x)] or [x]]
    動們 = lambda 文: [文法部件.動型(詞形.動詞原形(w) or w)[0] for w in re.findall('[a-z]+', 文) if 詞形.動詞原形(w)]
    賺花 = {x: 動們(k[1]) for x in 描述 if (k := re.match('([^\\d]*)(?:\\$\\d|\\d+ dollars?\\b)', x))}
    要的 = 文法部件.是送出去(m['錢'])
    同錢 = [x for x, 類 in 賺花.items() if 類 and (類[-1] in ('交出去', '用錢換進來', '用掉')) == 要的]
    做的 = {x: 事 for x in 賺花 if (k := re.search(尾, x)) and re.search('\\d', x[:k.start()]) and (事 := _哪件事(k['事'], x[:k.start('事')]))}
    同物 = lambda 甲, 乙: 甲 == 乙 or 是一種(甲, 乙)
    是那件 = lambda 事: 事[0] == 問[0] and (not 問[1] or (bool(事[1]) and 同物(事[1][-1], 問[1][-1]) and ({*問[1][:-1]} <= {*事[1]})))
    不同 = lambda 事: 事[0] != 問[0] or (bool(事[1] and 問[1]) and (not 同物(事[1][-1], 問[1][-1])) and (not 同物(問[1][-1], 事[1][-1])))
    沒說是哪件 = [x for x in 同錢 if x not in 做的]
    if not any((是那件(事) for x, 事 in 做的.items() if x in 同錢)):
        if 做的 and (not 沒說是哪件) and ({*做的} <= {*同錢}) and all(map(不同, 做的.values())):
            return (描述, [語.行('不懂', 指揮, f"{_沒說}{m['事']} 是多少錢，沒說", next(iter(做的)))])
        return (描述, [])
    if 沒說是哪件:
        return (描述, [語.行('不懂', 指揮, f"{_沒說}這筆是不是 {m['事']} 的，沒說", 沒說是哪件[0])])
    丟 = [x for x, 事 in 做的.items() if x not in 同錢 or 不同(事)]
    return ([x for x in 描述 if x not in 丟], [語.行('丟', x, f"問的是 {m['事']}", 指揮) for x in 丟])
_為了 = re.compile('(?P<前>.*\\b(?P<動>[a-z]+) \\d+ [a-z ]+?) for (?P<誰>everyone|everybody|(?:the|a|an|her|his|their) (?:[a-z]+ )?(?P<事>[a-z]+))(?P<後> and [A-Z].*)?\\.')

def _為了什麼(句: str, 問句: str) -> str:
    import 文法部件
    from 大類小類 import 是一種
    m = _為了.fullmatch(句)
    if m and m['事'] and (m['事'].split()[-1] in __import__('基本.查', fromlist=['用處的字']).用處的字('沒寫多久的一段')):
        return 句
    if not m or 文法部件.動型(詞形.動詞原形(m['動']) or m['動'])[0] != '做出' or ' for ' in 問句 or (m['事'] and (m['事'] in 問句 or m['事'].endswith('s') or (not 是一種(m['事'], 'event') and 'event' not in 文法部件.屬於(m['事'])))):
        return 句
    return f"{m['前']}{m['後'] or ''}."
_離多遠 = re.compile('(?i)\\b(?:apart|(?:their|the) (?:separation|gap)|the distance between (?:them|the [a-z ]+?))\\b')
_走多久 = re.compile(' for (?P<久>(?:\\d+|[a-z]+) (?:hours?|minutes?|seconds?|days?))(?= at \\d| at [a-z]+(?: [a-z]+ (?:per|an?) [a-z]+)? and |\\.$)')

def _離多遠的時候(描述: list, 問句: str) -> tuple:
    if not _離多遠.search(問句):
        return (描述, 問句)
    問句 = re.sub('(?i)\\b(?:their|the) (?:separation|gap)\\b(?: between them)?', 'the distance between them', 問句)
    久 = [(i, m) for i, x in enumerate(描述) for m in _走多久.finditer(x)]
    if len(久) != 1 or 數們(問句) or re.search('\\b(?:after|when|by)\\b', 問句):
        return (描述, 問句)
    i, m = 久[0]
    return ([*描述[:i], 描述[i][:m.start()] + 描述[i][m.end():], *描述[i + 1:]], f"{問句.rstrip('? ')} after {m['久']}?")

def _兩件一共(描述: list, 問句: str) -> str:
    from 基本.查 import 字式
    問 = re.search(' (?:did|does|do|has|have) (?:[A-Za-z]+ )+?(?P<動>[a-z]+)(?: (?:on|in|at|last|this) [A-Za-z ]+)?\\?$', 問句)
    問動 = 問 and (詞形.動詞原形(問['動']) or 問['動'])
    for 句 in 描述 if 問動 and ' and ' not in 問句 else ():
        兩 = re.search(f"(?:^| )(?P<甲>[a-z]+) and (?P<乙>[a-z]+) (?:a total of )?\\d[^,;]*\\b{字式('全部', '合起來')}\\b|(?:^| )(?P<丙>[a-z]+) and (?P<丁>[a-z]+) a total of \\d", 句)
        動們 = [詞形.動詞原形(x) for x in 兩.groupdict().values() if x] if 兩 else []
        if len(動們) == 2 and all(動們) and (動們[0] != 動們[1]) and (問動 in 動們) and (not any((問動 == (詞形.動詞原形(w) or w) for x in 描述 if x != 句 for w in re.findall('[a-z]+', x)))):
            return f'{動們[0]}、{動們[1]} 一共多少，各多少沒說'
    return ''

def _問裝進去幾個(描述: list, 問句: str) -> str:
    在做 = re.match('(?P<前>How many [a-z ]+?) (?:were|are) (?P<動>[a-z]+ing)\\b[^?]*\\?$', 問句)
    if 在做 and all((len(數們(x)) == len(re.findall(f"\\d+ [a-z]+ {在做['動']}\\b", x)) for x in 描述)) and any(map(數們, 描述)):
        return f"{在做['前']} are there in all?"
    問 = re.match('(?P<前>How many [a-z ]+?) (?:were|was|are) (?P<動>[a-z]+)(?: in (?:all|total)| altogether)?\\?$', 問句)
    有數 = [x for x in 描述 if 數們(x)]
    裝的 = [x for x in 有數 if 問 and re.search(f"\\b(?:is|are|was|were) {問['動']} with \\d", x)]
    if len(裝的) != 1 or any((not re.search(f"\\d+ (?:more )?[a-z]+ were {問['動']}\\.$", x) for x in 有數 if x not in 裝的)):
        return ''
    return f"{問['前']} are there in all?"

def _新做出來的(描述: list, 問句: str) -> tuple:
    import 文法部件
    import 是誰的
    import 詞形
    from 移轉字 import 字
    if __import__('常識.結果', fromlist=['在說']).在說(' '.join([*描述, 問句])):
        return (描述, [])
    幹 = lambda w: 詞形.幹(w.lower()) or w.lower()
    問過 = {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', 問句.lower())}
    出, 換 = ([], [])
    for i, 句 in enumerate(描述):
        出.append(句)
        m = re.match('(?:[A-Z][a-z]+|(?:The|A) [a-z]+) (?P<動>[a-z]+ed) (?=\\d)', 句)
        原 = m and (詞形.動詞原形(m['動']) or next((w for w in (m['動'][:-1], m['動'][:-2]) if 文法部件.動型(w)[0] != '不明'), ''))
        if not 原 or 原 in 問過:
            continue
        底 = 接基本行.誰是誰(句)
        動 = next((d['號'] for d in 語.取欄(底, '動') if d['原字'] == m['動']), '')
        物 = next((w for r in 語.取欄(底, '角') if r['號'] == 動 and r['角色'] == '受' for w in 語.取欄(底, '詞') if w['號'] == r['誰']), None)
        物字 = 物['原形'] if 物 else next((幹(w) for w in re.findall('\\d+ (?:[a-z]+ )?([a-z]+s)\\b', 句)[:1]), '')
        if not 物字 or (幹(物字) in {幹(w) for x in 描述[:i] for w in re.findall('[A-Za-z]+', x)} and (not re.match('\\d+ more\\b', 句[m.end():]))):
            continue
        後面 = ' '.join([句[m.end():], *描述[i + 1:]])
        送掉 = any((文法部件.是送出去(詞形.動詞原形(v) or v) and (幹(o) == 幹(物字) or o in ('', 'in', 'on', 'to', 'at', 'of')) for v, o in re.findall('\\b([a-z]+) \\d+(?: ([a-z]+))?', 後面)))
        紙做的 = 原 == 'fold' and ({'動物', '車'} & {*文法部件.型別(物字)} or ' paper ' in 句)
        if 原 in 字['拿原來的去做'] and 原 != 'cook' or 文法部件.是煮(原) or 紙做的 or (送掉 and 原 != 'fold' and (文法部件.動型(原)[0] == '做') and (not 是誰的.只是弄一弄(原, 物字))):
            出[-1] = 句[:m.start('動')] + 'made' + 句[m.end('動'):]
            換.append(語.行('選', '新做出來的', f"{m['動']}＝made", f'前面沒提過 {物字}', 指揮))
        elif 送掉 and any((d['號'] == 動 and 'count.v.01' in d['依據'] for d in 語.取欄(底, '類'))):
            出[-1] = 句[:m.start('動')] + 'had' + 句[m.end('動'):]
            換.append(語.行('選', '數過的就是手上有的', f"{m['動']}＝had", f'前面沒提過 {物字}', 指揮))
    return (出, 換)
_沒說 = '題目沒說：'

def _正在做的拿掉(題: str) -> str:
    if not re.search('\\b(?:is|are) [a-z]+ing\\b', 題):
        return 題
    *描述, 問句 = 題文正規.切句(題)
    動們 = lambda 句: 語.取欄(接基本行.誰是誰(句), '動')
    做完 = lambda 句, 動: any((d['原形'] == 動 and d['時態'] == '過去' for d in 動們(句)))

    def 正在(句):
        們, 數 = (動們(句), 語.取欄(接基本行.誰是誰(句), '數'))
        return 們[0]['原形'] if len(們) == 1 and 們[0]['時態'] == '現在' and 們[0]['原字'].endswith('ing') and all((n['原字'].lower() in ('a', 'an', 'another') for n in 數)) else ''
    if len(描述) < 2 or not re.search('(?i)^how many\\b', 問句):
        return 題
    出 = list(描述)
    for i, x in enumerate(描述):
        if (動 := 正在(x)) and 做完(問句, 動) and any((做完(y, 動) and re.search('\\d', y) for y in 描述 if y != x)):
            出[i] = ''
            主 = re.match('([A-Z][a-z]+) (?:is|are) ', x)
            if 主 and i + 1 < len(出) and (主[1].lower() not in 字表()['代名詞']):
                出[i + 1] = re.sub('^(?:He|She|They)\\b', 主[1], 出[i + 1])
    return ' '.join([*(x for x in 出 if x), 問句])

def _解句們(題: str, 描述: list, 問句: str, 搬來: int, 用: list, 丟們=(), 到=None, 問一開始=False, 照寫的=False) -> dict:
    果 = {'判': '拒', '答': None, '因': '', '行們': [], '問行們': [], '選': [], '表': '', '問過': [], **({} if 到 is None else {'到': 到})}
    if any((s.endswith(('?', '？')) for s in 描述)) or not 問句.endswith(('?', '？')):
        return {**果, '因': '要剛好一個問句，放在最後'}
    from 概念 import 只算幾邊
    只算幾邊.前面數過邊.set(只算幾邊.數過邊(描述))
    __import__('概念.行成事實_隔', fromlist=['記整題']).記整題(描述)
    描述, 別件們 = _問做哪件事(描述, 問句)
    描述 = [_為了什麼(x, 問句) for x in 描述]
    描述, 問句 = _離多遠的時候(描述, 問句)
    if (沒 := __import__('概念.多少沒說', fromlist=['哪一句']).哪一句(描述, 問句))[0] and 到 is None:
        因 = f'{沒[1]}：{沒[0][:80]}'
        return {**果, '行們': [語.行('不懂', 指揮, _沒說 + 沒[1], 沒[0])], '因': 因, '說了算': 因, '題目沒說': True}
    if (因 := _兩件一共(描述, 問句)):
        return {**果, '行們': [語.行('不懂', 指揮, _沒說 + 因, 描述[0])], '因': 因, '說了算': 因, '題目沒說': True}
    描述, 做的們 = _新做出來的(描述, 問句)
    描述, 以後們 = _還沒到的先放著(描述, 問句)
    以後們 = [*別件們, *做的們, *以後們]
    新行, 因 = _收排好(描述, 用, 搬來, 問一開始 or 到 is not None, 照寫的, any(('剩下來' in __import__('基本.查', fromlist=['字的用處']).字的用處(w.strip('?.,')) for w in 問句.lower().split())))
    if not 接基本行.中文題(問句):
        新行 = __import__('事實_全是').請回來(新行, 描述, 問句)
    果['行們'] = [*丟們, *以後們, *新行]
    if 因:
        return {**果, '因': 因}
    if (句 := __import__('概念.閒話', fromlist=['另外還在變']).另外還在變(果['行們'], 接基本行.基本行(問句), 描述)):
        因 = f'還有一條也在變，變多快沒說：{句[:80]}'
        return {**果, '因': 因, '說了算': 因, '題目沒說': True}
    if (句 := __import__('概念.閒話', fromlist=['人在動沒說幾個']).人在動沒說幾個(果['行們'], 接基本行.基本行(問句), 描述)):
        因 = f'有人進來或離開，幾個人沒說：{句[:80]}'
        return {**果, '因': 因, '說了算': 因, '題目沒說': True}
    if not 接基本行.中文題(問句) and (又 := __import__('概念.閒話', fromlist=['又做一次沒說多少']).又做一次沒說多少(' '.join([*描述, 問句]))):
        return {**果, **又}
    if not 接基本行.中文題(問句) and (哪種 := __import__('概念.換個叫法', fromlist=['兩個都參加沒說']).兩個都參加沒說(接基本行.基本行(問句), [接基本行.基本行(x) for x in 描述])):
        因 = f'有沒有人兩個 {哪種} 都參加，沒說'
        return {**果, '因': 因, '說了算': 因, '題目沒說': True}
    if not 接基本行.中文題(問句) and (句 := __import__('問句換說法').另一個沒說多快(問句, 描述)):
        因 = f'另一個做多快沒說：{句[:80]}'
        return {**果, '因': 因, '說了算': 因, '題目沒說': True}
    if 到 is None and 語.取欄(果['行們'], '不懂') and (not 接基本行.中文題(問句)):
        果['行們'] = (群 := __import__('整理_群和份')).收([群.基本(x) for x in 描述], 果['行們'])
    if (壞 := _要緊的不懂(果['行們'], [])):
        沒說 = all((d['詞'].startswith(_沒說) for d in 語.取欄(果['行們'], '不懂')))
        return {**果, '因': f"描述沒讀懂（{壞['詞']}）：{壞['原句']}", **({'說了算': 壞['詞'], '題目沒說': True} if 沒說 else {})}
    if 到 is None and (上 := _去表上拿(題, 問句, 果)) is not None:
        return {**果, **上}
    for 支 in 字表()['看問句決定問哪本帳的'] if 到 is None else ():
        if (出 := _叫問帳的(支, 題, 描述, 問句, 果, 用)) is not None:
            return {**果, **出}
    出 = _答(題, 描述, 問句, 果, 用)
    if (缺 := 果.pop('表上說沒說', '')) and 出['判'] != '答' and (not 出.get('說了算')):
        出 = {**出, '因': 缺, '說了算': 缺, '題目沒說': True, '行們': [*(出.get('行們') or 果['行們']), f"缺｜{缺.removesuffix('，沒說')}｜題目沒說"]}
    if 到 is None and (not 照寫的) and (not 問一開始) and any((x.startswith('(源') and ' 起初 ' in x for x in 出['問行們'])) and (_收排好(描述, 用, 搬來, 問剩=any(('剩下來' in __import__('基本.查', fromlist=['字的用處']).字的用處(w.strip('?.,')) for w in 問句.lower().split()))) != (新行, 因)):
        return _解句們(題, 描述, 問句, 搬來, 用, 丟們, None, True)
    if 出['判'] == '答' and 到 is None and (not 照寫的) and (not 問一開始) and _問的是之前(出.get('行們') or 果['行們'], 出['問行們'], 出['答'], 問句):
        換 = 問句[:-1] + ' at first?'
        又 = 解(' '.join([*描述, 換]))
        return {**又, '選': [*又['選'], 語.行('選', '問句', 換, f'現在幾個已經說了，問的是之前：{問句}', 指揮)]} if 又['判'] == '答' else 擋下.擋(出, f'{問句} 問的是之前有幾個，還不會倒推')
    if 出['判'] != '答' and 果.get('跟他比') and (not 出.get('說了算')):
        return {**出, '說了算': 出.get('因') or '跟另一個比，還不會'}
    if 出['判'] == '答' and (因 := __import__('概念.架子', fromlist=['只是重複']).只是重複(果['行們'], 出['答'], 接基本行.基本行(問句))):
        return 擋下.擋(出, 因)
    if 出['判'] == '答' and (句 := __import__('概念.閒話', fromlist=['回來沒算到']).回來沒算到(果['行們'], 接基本行.基本行(問句), 描述)):
        因 = f'回來那一段多遠，沒說清楚：{句[:80]}'
        return {**擋下.擋(出, 因), '說了算': 因}
    if 出['判'] == '答' and (句 := __import__('概念.閒話', fromlist=['可能動到']).可能動到(果['行們'], 接基本行.基本行(問句), 描述)):
        因 = f'這句可能動到問的東西，沒讀懂：{句[:80]}'
        還 = any((類 in ('還回去', '倍數') for _, 類 in __import__('概念.能丟嗎', fromlist=['哪幾個']).哪幾個(句, 接基本行.基本行(句)))) or __import__('一次拿幾成').弄掉那個樣子(句, 接基本行.基本行(問句))
        還 = 還 or (any((x.startswith('(尺寸') for x in 果['行們'])) and (__import__('概念.接和剪', fromlist=['剪掉一段']).剪掉一段(接基本行.基本行(句)) or any((__import__('基本.查', fromlist=['變哪邊']).變哪邊(d['原形']) for d in 語.取欄(接基本行.基本行(句), '動')))))
        return {**擋下.擋(出, 因), **({'說了算': 因} if 還 else {})}
    if 出['判'] == '答' and (因 := __import__('概念.點名', fromlist=['沒接上']).沒接上([*(出.get('行們') or 果['行們']), *出.get('選', [])], 出['問行們'], 出.get('表') or '')):
        return 擋下.擋(出, 因)
    if 出['判'] == '答' and (因 := _本來就是現在(果['行們'], 出['問行們'], 出['答'])):
        return 擋下.擋(出, 因)
    if 出['判'] != '答' and 到 is None and (not 出.get('說了算')) and ((兩樣 := _叫問帳的('問兩樣', 題, 描述, 問句, 果, 用)) is not None):
        出 = {**果, **兩樣}
    if 到 is None and (not 照寫的) and (not 出.get('題目沒說')) and (換 := _問裝進去幾個(描述, 問句)):
        又 = _解句們(題, 描述, 換, 搬來, 用, 丟們, 到, 問一開始, 照寫的)
        if 又['判'] == '答':
            return {**又, '選': [*又['選'], 語.行('選', '問句', 換, f'裝進去、種下去的就是裡面那些：{問句}', 指揮)]}
        if 出['判'] == '答':
            return 擋下.擋(出, f'{問句} 前面那些算不算，沒接上')
    if 出['判'] != '答' and 到 is None and (not 照寫的) and (not 出.get('題目沒說')) and (換 := _問句動詞沒教過(描述, 問句)):
        又 = _解句們(題, 描述, 換, 搬來, 用, 丟們, 到, 問一開始, 照寫的)
        if 又['判'] == '答' and (not any((str(d.值) == str(又['答']) for s in 描述 for d in 數們(s)))):
            return {**又, '選': [*又['選'], 語.行('選', '問句', 換, f'問的動作前面沒說過：{問句}', 指揮)]}
    if 照寫的:
        return 出
    if 出['判'] != '答' and 到 is None and (not 問一開始) and (not 出.get('題目沒說')) and (not 出.get('說了算')) and (not 出.get('少算')) and 出['問行們']:
        from 概念 import 反過來補
        from 概念 import 小目標
        還缺 = []
        問的沒用 = (m := re.match('題裡的「(.+)」沒寫進表', str(出['因']))) and (not any((d.字 == m[1] for x in 描述 for d in 數們(x))))
        if not 問的沒用 and (補了 := 反過來補.補(題, 出, 查, 還缺, 小目標.正在問())):
            return {**出, **補了}
        for 缺 in {x.問: x for x in [*([出['因']] if isinstance(出['因'], 缺一格) else []), *還缺]}.values():
            再 = lambda 句們, 問: _解句們(' '.join([*句們, 問]), 句們, 問, 搬來, 用, 丟們)
            if (補了 := 小目標.補(缺, lambda 小問, 再=再, 後=_原題第幾句(出['行們'], 缺.說完): 再(_買價只看買的(描述[:後] or 描述, 小問), 小問), lambda 句, 再=再, 後=_原題第幾句(出['行們'], 缺.說完): 再([*描述[:後], 句, *描述[後:]], 問句))):
                return 補了
            if len(_買價只看買的(描述, 缺.問)) < len(描述):
                return {**出, '因': str(出['因']), '說了算': str(出['因']), '題目沒說': True}
        from 概念 import 做到這裡
        if (補了 := 做到這裡.補(描述, 問句, lambda 句們, 問: _解句們(' '.join([*句們, 問]), 句們, 問, 搬來, 用, 丟們))):
            return 補了
    if 到 is None and 出['判'] == '答' and any((排過 in x for x in 新行)):
        import 到哪
        末 = max((int(f[2][1:]) for f in 事實們(新行)))
        平們 = [_解句們(題, 描述, 問句, 搬來, 用, 丟們, 看, 問一開始, True) for 看 in (None, 到哪.看到(末, frozenset(range(1, 末 + 1))))]
        出 = {**出, '看了時候': '先後', '不看時候': [平['答'] for 平 in 平們 if 平['判'] == '答'] or None}
    if 出['判'] != '答' and 到 is None and (not 問一開始) and (not 出.get('說了算')) and (not 接基本行.中文題(問句)):
        群 = __import__('整理_群和份')
        for 寫 in (lambda: 群.收([群.基本(x) for x in 描述], 果['行們'], True), lambda: __import__('整理_分完').另寫(果['行們'])):
            if (另 := 寫()) is 果['行們']:
                continue
            試 = {**果, '行們': 另, '選': []}
            if (又 := _去表上拿(題, 問句, 試)):
                return {**果, **又}
            出 = {**出, '選': [*(出.get('選') or []), *試['選']]}
    return 出

def _本來就是現在(行們: list, 問行們: list, 答) -> str:
    那時 = lambda 行們, 說, 尾: {(f[2], f[4], *f[5:尾]) for f in 事實們(行們) if f[0] == '量' and f[1] in (源 := _源們(行們)) and (源[f[1]][5] == 說)}
    if any((拿(f[0]).發生(f[3:]) for f in 事實們(行們))):
        return ''
    問的, 現在 = (那時(問行們, '起初', 5), 那時(行們, '現在', 6))
    return '問本來有幾個，可是中間變了多少沒讀懂' if any((x[:2] in 問的 and x[2] == str(答) for x in 現在)) else ''

def _問的是之前(行們: list, 問行們: list, 答, 問句: str) -> bool:
    源, 問源 = (_源們(行們), _源們(問行們))
    問的 = [f for f in 事實們(問行們) if f[1] in 問源]
    if len(問的) != 1 or not 拿(問的[0][0]).說有多少 or 拿(問的[0][0]).是事件 or (問源[問的[0][1]][5] != '_') or (問源[問的[0][1]][4] != '持有'):
        return False
    物, 有們 = (問的[0][4], [f for f in 事實們(行們) if len(f) > 5 and 拿(f[0]).說有多少 and (not 拿(f[0]).是事件) and (f[1] in 源)])
    有們 = [f for f in 有們 if 物 in f[3:] and str(f[5])[:1].isdigit()]
    if len(有們) != 1 or 源[有們[0][1]][5] != '現在' or str(有們[0][5]) != str(答) or (not any((拿(f[0]).發生(f[3:]) and 物 in f[3:] for f in 事實們(行們)))):
        return False
    基 = 接基本行.基本行(問句)
    動們 = 語.取欄(基, '動')
    return bool(動們) and all((d['時態'] == '過去' for d in 動們)) and (not any((d['角色'] == '時' for d in 語.取欄(基, '角'))))

def _叫問帳的(支: str, 題: str, 描述: list, 問句: str, 果: dict, 用: list):
    from 概念 import 字條
    查過, 下層 = ([], [])

    def 回(條, 用表):
        句, 表 = (條['問什麼'], 果['行們'] if 用表 is None else 用表)
        if 條['線索'] == '原來那句':
            r = _答(題, 描述, 句, {**果, '行們': 表, '問過': []}, 用)
        else:
            新, 問, 換問 = (收描述([句], 用, 表)[len(表):], 句[:-1] + '?', 條['線索'] == '換問這句')
            空 = {'判': '拒', '答': None, '因': '', '行們': 表, '問行們': [], '選': [], '表': '', '問過': []} if 換問 else {**果, '行們': 表, '問過': []}
            r = _問(' '.join([*描述, 問]) if 換問 else 題, 問, 句, 空, 新) if 新 else {'判': '拒', '因': '沒有一支讀得懂' if 換問 else '問不出來'}
        查過.append(r)
        下層.extend((語.改(x, 號=f"{條['號']}.{語.拆(x)[1]['號']}") for x in [*r.get('問過', []), *r.get('來往', [])]))
        return (str(r['答']), '') if r['判'] == '答' else (None, r['因'])
    try:
        出, 來往 = 字條.收發(lambda 回條們: __import__(支, fromlist=['答']).答(描述, 問句, 果['行們'], 回條們), 回)
        來往 = [*來往, *下層]
        if 出 and 來往:
            出 = {**出, '來往': 來往}
        else:
            果.get('問過', []).extend(來往)
    except ValueError as e:
        if '張字條' not in str(e):
            raise
        return {'因': f'{支}：{e}'}
    if 出 and 出.pop('附上問的', False):
        出 = {**出, '表': '\n'.join((r['表'] for r in 查過)), '問行們': [*出['問行們'], *(x for r in 查過 for x in r['問行們'])]}
    return 出
_沒寫什麼 = re.compile('How many (?:(?:are|were) there )?(?P<尾>in total|in all|altogether)\\?')
_剩幾個 = re.compile('How many (?:(?:are|were) (?:left(?: over)?|remaining)|remain(?:ed)?)\\?')
_沒寫誰做 = re.compile("How many (?P<動>[a-z]+ed|got|hit|went|won|lost|fell|broke)(?P<後>(?: (?!(?:are|were|is|was|do|does|did|has|have|had|can|will)\\b)[a-z']+)*)\\?")

def _補問什麼(問句: str, 行們: list) -> str:
    剩 = _剩幾個.fullmatch(問句.strip())
    做 = _沒寫誰做.fullmatch(問句.strip())
    if not (m := _沒寫什麼.fullmatch(問句.strip())) and (not 剩) and (not 做):
        return 問句
    物們 = {詞形.幹(w.lower()) or w.lower(): w.lower() for 源 in _源們(行們).values() for 格, _, w in _文們(源) if 格 == '物' and w.lower() not in 字表()['代名詞']}
    if 剩 and len(物們) > 1:
        動過 = {f[5] for f in 事實們(行們) if 拿(f[0]).搬東西 and f[3] != '外'}
        裝的 = {詞形.幹(w.lower()) or w.lower() for f in 事實們(行們) if f[0] == '率' and f[4] not in 動過 for 格, _, w in _文們(_源們(行們)[f[1]]) if 格 == '底'}
        物們 = {k: w for k, w in 物們.items() if k not in 裝的}
    if len(物們) != 1 or 語.取欄(行們, '不懂'):
        return 問句
    物 = 物們.popitem()[1]
    if 做:
        return f"How many {物} {做['動']}{做['後']}?"
    return f'How many {物} are left?' if 剩 else f"How many {物} are there {m['尾']}?"

def _問第幾個時點(問句: str, 行們: list, 到) -> int | None:
    import 載入
    if 到 is not None:
        return 到.點
    句 = ' ' + 問句.lower().rstrip('?. ') + ' '
    if any((f' {w} ' in 句 for w in 載入.表('前後帳.json')['起先'])):
        return 0
    們 = [(f[0], int(f[2][1:])) for f in 事實們(行們) if str(f[2])[1:].isdigit()]
    return max([t for 種, t in 們 if 種 not in ('做', '做量')] or [t for _, t in 們], default=0)

def _那一行的單位(行們: list, 問行們: list) -> str | None:
    import 看表
    import 詞形通用
    帳 = 看表.指揮帳([*行們, *問行們])
    找 = next(((f[i - 2], f[i - 1]) for f in 帳.事實 for i, v in enumerate(f) if str(v) == 'x' and i > 1), None)
    if 找 is None:
        return None
    是數 = lambda v: bool(re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', str(v)))
    值行 = {str(f[i + 3]) for f in 帳.事實 for i in range(len(f) - 3) if (f[i], f[i + 1]) == 找 and 是數(f[i + 2])}
    格 = next(iter(值行)) if len(值行) == 1 else 找[1]
    名 = 帳.提過.get(格)
    字 = str(名.字 if 名 else 格).replace('·', ' ').strip('"').lower()
    if not 字 or not 字.isascii():
        return None
    return 'dollars' if 名 and 名.類 == '錢' else 詞形通用.生(字, 'n', '複') if ' ' not in 字 and 字 == (詞形.單(字) or 字) else 字

def _去表上拿(題: str, 問句: str, 果: dict) -> dict | None:
    import 整理_問
    if not 整理_問.支們() or 語.取欄(果['行們'], '不懂') or 接基本行.中文題(題):
        return None
    try:
        行們 = importlib.import_module('整理').整理(果['行們'])
        問的 = 接基本行.基本行(問句)
        if (點 := _問第幾個時點(問句, importlib.import_module('交接').運算投影(行們), 果.get('到'))) is None:
            return None
        問行們, 誰, 撞 = 整理_問.讀([*問的, _問法行(問句), 語.行('問法', f'看到t{點}', 問句)], 行們)
        if 撞:
            果['選'] = [*果.get('選', []), 語.行('選', '問句去表上拿撞到', '；'.join(撞), 問句, 指揮)]
        出 = {'行們': 行們, '問行們': [*問行們, 語.行('選', '問句去表上拿', 誰, 問句, 指揮)], **查(行們, 問行們, 題, 果.get('到'))} if 問行們 else {}
        if 出.get('判') == '答' and (not 出.get('量單位')):
            出['量單位'] = _那一行的單位(行們, 問行們)
        if 出.get('題目沒說'):
            果['表上說沒說'] = 出['因']
        if 出 and 出.get('判') != '答':
            果['選'] = [*果.get('選', []), 語.行('選', '問句去表上拿沒成', f"{誰}：{出.get('因')}", 問句, 指揮)]
        return 出 if 出.get('判') == '答' else None
    except Exception as e:
        _記錯(e, 題)
        return None

def _答(題: str, 描述: list, 問句: str, 果: dict, 用: list) -> dict:
    if (上 := _去表上拿(題, 問句, 果)) is not None:
        return {**果, **上}
    if 果.get('到') is None and (均 := _叫問帳的('問平均', 題, 描述, 問句, 果, 用)) is not None:
        return {**果, **均}
    import 問句換說法
    from 概念 import 交棒, 成了什麼樣
    try:
        原問, 問句 = (問句, 交棒.那幾樣(交棒.那裡就是(交棒.做多久(交棒.那幾次(交棒.那幾個(交棒.比另一天(問句, 描述), 描述), 描述), 描述), 描述), 描述))
    except 分不清 as e:
        return {**果, '因': str(e)}
    吃了 = [語.行('丟', 原問, f'換成 {問句}（說的就是前面那幾個）', 指揮)] if 問句 != 原問 else []
    if 接基本行.中文題(題):
        吃了 += [語.行('丟', 舊, f"換成 {新 or '說過的那幾天'}（剛好就是前面說過的那幾個）", 指揮) for 舊, 新 in 接基本行.問句換掉的(題)]
    if (全 := _補問什麼(問句, 果['行們'])) != 問句:
        吃了.append(語.行('丟', 問句, f'換成 {全}（前面只說過這一種東西）', 指揮))
        問句 = 全
    問句 = 問句換說法.裝滿放後面(問句)
    import 問句還原
    if (平常 := 問句還原.問一起做(問句還原.問多重(問句, ' '.join(描述)), 果['行們'])) != 問句:
        吃了.append(語.行('丟', 問句, f'換成 {平常}（同一個意思，平常的問法）', 指揮))
        問句 = 平常
    if (好的 := 成了什麼樣.問好的(問句, ' '.join(描述))):
        吃了.append(語.行('丟', 問句, f'換成 {好的}（壞的以外就是好的）', 指揮))
        問句 = 好的
    if (短 := 問句換說法.變之前(問句, 描述)) != 問句:
        吃了.append(語.行('丟', 問句, f'換成 {短}（只變過那一次）', 指揮))
        問句 = 短
    from 概念 import 多久到幾公升
    if (幾成 := 多久到幾公升.問到幾成(問句, 果['行們'])) != 問句:
        吃了.append(語.行('丟', 問句, f'換成 {幾成}（幾成乘上最多裝多少）', 指揮))
        問句 = 幾成
    問句 = 多久到幾公升.問(問句, 描述)
    if any(('其餘' in 源[4].split('·') for 源 in _源們(果['行們']).values())):
        from 概念 import 走一段
        問句 = 走一段.問(問句, 描述)
    一先一後 = []
    if any((f[0] == '相隔' for f in 事實們(果['行們']))):
        from 概念 import 相隔
        一先一後 = any((f[0] == '相隔' and f[6] == '落後' for f in 事實們(果['行們']))) and 拿('相隔').有得問(果['行們']) and 拿('相隔').換問句(問句)
        問句 = 問句 if 一先一後 else 相隔.問碰面(問句)
    空句 = 一先一後[0] if 一先一後 else 問句轉換(問句, ' '.join(描述))
    if 空句 and (not 接基本行.中文題(題)) and (沒走 := next(iter(問句換說法._沒走的(空句, 描述)), None)):
        吃了.append(語.行('丟', 空句, f'換成 {沒走[0]}（{沒走[1]}）', 指揮))
        空句 = 沒走[0]
    if 空句 and 空句.startswith('There ') and (滿 := next(iter(問句換說法.裝滿幾個(空句, 描述)), None)):
        吃了.append(語.行('丟', 空句, f'換成 {滿[0]}（{滿[1]}）', 指揮))
        空句 = 滿[0]
    if 空句 and (載 := 問句換說法.載著的(空句, 描述)):
        吃了.append(語.行('丟', 空句, f'換成 {載}（載著＝有）', 指揮))
        空句 = 載
    跟他比 = False
    if 空句 and (not 接基本行.中文題(題)) and ((比他 := 問句換說法.多做幾個(空句, 問句, 指揮帳(果['行們']))) != 問句):
        吃了.append(語.行('丟', 問句, f'換成 {比他}（另外只有這一個也在做）', 指揮))
        果['跟他比'] = True
        問句, 空句, 跟他比 = (比他, 問句轉換(比他, ' '.join(描述)), True)
    身字 = ' '.join(描述).lower()
    if 空句 and re.search('\\bx dollars?\\b', 空句) and re.search('\\bcents?\\b', 身字) and (not re.search('\\$|\\b(?:dollars?|nickels?|dimes?|quarters?|penn(?:y|ies)|coins?|bills?)\\b', f'{身字} {原問.lower()}')):
        空句 = re.sub('\\bx dollars?\\b', 'x cents', 空句)
    問行們 = 收描述([空句], 用, 果['行們'])[len(果['行們']):] if 空句 else []
    if 問行們 and (新句 := __import__('概念.換個叫法', fromlist=['問句改叫']).問句改叫(空句, 指揮帳(果['行們']), 指揮帳([*果['行們'], *問行們]))) != 空句 and (not re.search('\\bweighs? x [a-z]+ of ', 新句)):
        新 = 收描述([新句], 用, 果['行們'])[len(果['行們']):]
        if not 語.取欄(新, '不懂') and 事實們(新):
            吃了.append(語.行('丟', 空句, f'換成 {新句}（前面這樣叫）', 指揮))
            空句, 問行們 = (新句, 新)
    if (都認 := [d for d in 語.取欄(問行們, '不懂') if d['詞'] == 兩支都認]):
        果們 = [r for 讀 in 用 if not 語.取欄((新 := 收描述([空句], [讀], 果['行們'])[len(果['行們']):]), '不懂') and 事實們(新) for r in [_問(題, 問句, 空句, 果, [*新, *吃了])] if r['判'] == '答']
        if 果們 and len({r['答'] for r in 果們}) == 1:
            return 果們[0]
    if 空句 and 語.取欄(問行們, '不懂') and (次 := re.search(' (?:first|second|third|last)\\.$', 空句)) and ('次' in 語.取欄([_問法行(問句)], '問法')[0]['字']):
        新句 = 空句[:次.start()] + '.'
        新 = 收描述([新句], 用, 果['行們'])[len(果['行們']):]
        if not 語.取欄(新, '不懂') and (問的 := 事實們(新)) and all((拿(f[0]).搬東西 for f in 問的)):
            空句, 問行們 = (新句, [*新, 語.行('丟', 次[0].strip('. '), '問的是哪一次，記在問法', 指揮)])
    if 空句 and 語.取欄(問行們, '不懂'):
        for 新句, 為 in 問句換說法.換們(空句, 描述):
            新 = 收描述([新句], 用, 果['行們'])[len(果['行們']):]
            if not 語.取欄(新, '不懂') and 事實們(新):
                空句, 問行們 = (新句, [*新, 語.行('丟', 空句, f'換成 {新句}（{為}）', 指揮)])
                if 新句.endswith(' altogether.') and 'altogether' not in 問句:
                    問句 = 問句.rstrip('? ') + ' altogether?'
                break
    if 空句 and any((f[0] == '做率' for f in 事實們(果['行們']))) and any((f[0] in ('量', '量值') for f in 事實們(問行們))):
        import 事實_水流
        看題 = 看(指揮帳(果['行們']), _源們(果['行們']))
        問表 = 看(指揮帳([*果['行們'], *問行們]), _源們(問行們))
        if 事實_水流.待問流速(看題, 看題.帳.事實, 問表, 事實們(問行們)):
            候選 = _各種換問句(問句, 果['行們'], 用)
            if 候選:
                新表 = 看(指揮帳([*果['行們'], *候選[1]]), _源們(候選[1]))
                if 事實_水流.問流速(新表, 事實們(候選[1])):
                    空句, 問行們 = 候選
    if not 空句 or 都認 or 語.取欄(問行們, '不懂'):
        空句, 問行們 = _各種換問句(問句, 果['行們'], 用) or (空句, 問行們)
    if 跟他比 and (not 空句 or 語.取欄(問行們, '不懂')) and (減 := _各問再減(f"{' '.join(描述)} {問句}", 用)):
        return {**減, '行們': [*減.get('行們', []), *吃了]}
    if not 空句:
        return {**果, '因': f'問句換不成描述：{問句}'}
    return _問(題, 問句, 空句, 果, [*問行們, *吃了])

def _做過的都算(帳, 行們: list, 問行們: list) -> list:
    源們 = _源們([*行們, *問行們])
    問, = 事實們(問行們)
    空們 = {d['代號'] for d in 語.取欄(問行們, '空') if d['缺'] == '人' and (not d['原字'])}
    格 = next((i for i in (3, 4) if 問[i] in 空們), None)
    if 格 is None:
        return 問行們
    同 = [f for f in (_換(f, 帳.填) for f in 事實們(行們)) if 拿(f[0]).搬東西 and 源們[f[1]][4] == 源們[問[1]][4] and (問[5] in 帳.提過) and _同類(問[5], [f[5]], 帳.提過)]
    比 = [f for f in (_換(f, 帳.填) for f in 事實們(行們)) if 拿(f[0]).兩邊比 and 補空格.動詞原形(str(性質(f).get('事', '')).strip('"')) == 源們[問[1]][4] and (問[5] in 帳.提過) and _同類(問[5], [f[5]], 帳.提過)]
    人們 = list(dict.fromkeys([f[格] for f in 同] + [f[3] for f in 比]))
    if len(人們) < 2 or any((h not in 帳.提過 for h in 人們)):
        return 問行們
    舊 = lambda x: 語.種類(x) in ('未定', '填') and 語.取欄([x], 語.種類(x))[0]['代號'] == 問[格]
    return [語.行('填', 問[格], '+'.join(人們), '問合計，沒說是誰做的', ' '.join(人們), 指揮) if 舊(x) else x for x in 問行們]

def _放到的地方(帳, 行們: list, 物: str) -> list:
    事們 = [_換(f, 帳.填) for f in 事實們(行們)]
    return list(dict.fromkeys((f[4] for f in 事們 if f[0] == '移轉' and 物 in 帳.提過 and _同類(物, [f[5]], 帳.提過) and (f[3] != '外') and (f[4] in 帳.提過) and (帳.提過[f[4]].類 != '人'))))

def _只是動手的(帳, 行們: list, 物: str) -> set:
    事們 = [_換(f, 帳.填) for f in 事實們(行們)]
    那種 = [f for f in 事們 if f[0] in ('量', '移轉') and 物 in 帳.提過 and _同類(物, [f[4 if f[0] == '量' else 5]], 帳.提過)]
    說過有 = {f[3] for f in 那種 if f[0] == '量'}
    對方 = {}
    for f in 那種:
        if f[0] == '移轉':
            for 甲, 乙 in ((f[3], f[4]), (f[4], f[3])):
                對方.setdefault(甲, set()).add(乙)
    return {h for h, 們 in 對方.items() if h in 帳.提過 and 帳.提過[h].類 == '人' and (h not in 說過有) and all((x == '那裡' or (x in 帳.提過 and 帳.提過[x].類 != '人') for x in 們))}

def _那兩處(帳, 問行們: list) -> list:
    問 = [f for f in 事實們(問行們) if f[0] == '量']
    if len(問) != 1 or 問[0][3] not in 帳.提過 or (not 帳.提過[問[0][3]].多):
        return []
    if '合計' not in 帳.問法 and 問[0][4] in 帳.提過 and (帳.提過[問[0][4]].類 in ('人', '一群人')):
        return []
    群 = 帳.提過[問[0][3]].字.lower()
    單 = 詞形.單(群.split()[-1]) or 群.split()[-1]
    說了 = lambda 式: any(((詞形.單(m[1]) or m[1]) == 單 for d in 語.取欄(問行們, '問法') for m in re.finditer(式, d['原問句'].lower())))
    if 說了('\\bboth (?:the |of the )?([a-z]+)'):
        們 = [h for h, x in 帳.提過.items() if not x.多 and x.字.lower().split()[-1] == 單 or (not x.多 and x.字.lower().split()[0] == 單 and (len(x.字.split()) == 2))]
        因 = 'both：前面說過的那兩個'
        if len(們) != 2:
            return []
    else:
        們 = [h for h, x in 帳.提過.items() if x.多 and h != 問[0][3] and (len(x.字.split()) > 1) and ((詞形.單(x.字.lower().split()[-1]) or x.字.lower().split()[-1]) == 單)]
        因 = '沒說哪一種，每一種都算'
        if len(們) < 2 or len(群.split()) > 1 or any(('x' not in f and 問[0][3] in f[3:5] for f in 帳.事實)):
            return []
    表 = [_換(f, 帳.填) for f in 帳.事實]
    if 因.startswith('沒說') and all((any((f[0] == '率' and f[4] == h and (f[5] == 問[0][4]) for f in 表)) and any((f[0] == '量' and f[3:5] == ['那裡', h] for f in 表)) for h in 們)):
        們 = ['那裡']
    空 = f"空{max([int(n) for x in [*帳.行們, *問行們] for n in re.findall('空([0-9]+)', x)], default=0) + 1}"
    return [x.replace(f'({問[0][0]} {問[0][1]} {問[0][2]} {問[0][3]} ', f'({問[0][0]} {問[0][1]} {問[0][2]} {空} ') for x in 問行們] + [語.行('空', 空, '人', '', 指揮), 語.行('填', 空, '+'.join(們), 因, ' '.join(們), 指揮)]

def _全部加起來(行們: list, 問行們: list) -> list:
    帳 = 指揮帳([*行們, *問行們])
    if len((問 := [f for f in 事實們(問行們) if f[0] == '量'])) == 1 and any((d['代號'] == 問[0][3] and (not d['原字']) for d in 語.取欄(問行們, '空'))) and (群 := __import__('事實_各群').只說了一個(帳.填.get(問[0][3], ''), 帳)):
        raise 分不清(題目沒說(f'只說了一個 {群} 有幾個，別的 {群} 沒說'))
    if (兩處 := _那兩處(帳, 問行們)):
        return 兩處
    if '合計' in 帳.問法 and len((問 := 事實們(問行們))) == 1 and 拿(問[0][0]).搬東西:
        return _做過的都算(帳, 行們, 問行們)
    if len((問 := [f for f in 事實們(問行們) if f[0] == '量'])) != 1:
        return 問行們
    if '合計' not in 帳.問法 and (not ((幾處 := 帳.未定.get(問[0][3], [])) and all((h in 帳.提過 and 帳.提過[h].類 != '人' for h in 幾處)))):
        return 問行們
    空 = next((d for d in 語.取欄(問行們, '空') if d['代號'] == 問[0][3] and (not d['原字'])), None)
    本來有 = {帳.填.get(f[3], f[3]) for f in 帳.事實 if f[0] == '量' and 'x' not in f}
    剩的 = [h for h in 帳.未定.get(空['代號'], []) if h in 本來有] if 空 and {'剩下', '合計'} <= {*帳.問法} else []
    if not 空 or ('剩下' in 帳.問法 and len(剩的) < 2):
        return 問行們
    載 = 補空格.載著的地方(行們, 帳, 問[0][4])

    def 有(h) -> bool:
        他的 = [o for o, _ in 帳.有的(h, 問[0][1])]
        return h in 載 or 問[0][4] in 他的 or (問[0][4] in 帳.提過 and 帳.提過[問[0][4]].類 != '錢' and bool(_也算那種(問[0][4], [o for o in 他的 if o in 帳.提過], 帳.提過)))
    候 = 剩的 or 帳.未定.get(空['代號'], [])
    if not 候:
        候 = [h for h in 帳.提過 if 有(h)]
        候 = 候 if 帳.填.get(空['代號']) in 候 else []
    放到 = [h for h in _放到的地方(帳, 行們, 問[0][4]) if h not in 候]
    候 = [*(候 or [帳.填.get(空['代號'], '')]), *放到] if 放到 else 候
    if len(候) < 2 or any(('+' in h or h not in 帳.提過 or (h not in 放到 and (not 有(h))) for h in 候)):
        return 問行們
    舊 = lambda x: 語.種類(x) in ('未定', '填') and 語.取欄([x], 語.種類(x))[0]['代號'] == 空['代號']
    if (經手 := ({*候} & _只是動手的(帳, 行們, 問[0][4]))):
        候 = [h for h in 候 if h not in 經手]
        return [語.行('填', 空['代號'], '+'.join(候), '問合計，拿的人自己沒有，不算他', ' '.join(候), 指揮) if 舊(x) else x for x in 問行們]
    if '合計' not in 帳.問法 and '那裡' in 候 and (地 := {d['值'].lower() for d in 語.取欄(問行們, '歸') if d['哪種'] == '在哪'}):
        那句 = {f[1] for f in 帳.事實 if f[0] == '量' and 帳.填.get(f[3], f[3]) == '那裡'}
        說在那 = any((f'"{x}"' in 行.lower() for 行 in 行們 if 行.startswith('(源 ') and 行.split()[1] in 那句 for x in 地))
        return [語.行('填', 空['代號'], '那裡', '問句寫了在哪', '那裡', 指揮) if 舊(x) else x for x in 問行們] if 說在那 else 問行們
    return [語.行('填', 空['代號'], '+'.join(候), '問合計，沒說是誰的', ' '.join(候), 指揮) if 舊(x) else x for x in 問行們]

def _只有一個人(行們: list, 描述: str) -> str:
    人們 = [x for x in 指揮帳(行們).提過.values() if x.類 in ('人', '一群人', '動物', '組織', '地方')]
    if len(人們) != 1 or 人們[0].類 != '人' or 人們[0].多 or (not 人們[0].字[:1].isupper()) or re.search('(?i)\\b(?:they|their|them|both|together|we|our)\\b', 描述):
        return ''
    return 人們[0].字

def _同名同號(行們: list, 問行們: list) -> list:
    前, 後 = (指揮帳(行們).提過, 指揮帳(問行們).提過)
    換 = {h: g for h, x in 後.items() if h not in 前 for g, y in 前.items() if (y.類, y.字.lower()) == (x.類, x.字.lower()) and any((d['代號'] == g and d['哪種'] == '叫' for d in 語.取欄(行們, '歸')))}
    也叫 = {d['依據'].removeprefix('原來＝').replace('・', ''): d['代號'] for d in 語.取欄(行們, '歸') if d['哪種'] == '也叫'}
    if (短 := {h: g for h, g in 也叫.items() if h not in 前}):
        換, 主 = ({**換, **短}, {f[4]: f[3] for f in 事實們(行們) if f[0] == '量' and f[4] in 短.values()})
        問的 = {f[3]: 主[換.get(d['填了'], d['填了'])] for f in 事實們(問行們) if f[0] == '份' for d in 語.取欄(問行們, '填') if d['代號'] == f[4] and 換.get(d['填了'], d['填了']) in 主}
        問行們 = [語.行('填', d['代號'], 問的[d['代號']], '跟前面說過有幾個的同一群', '', 指揮) if x.startswith('填｜') and (d := 語.取欄([x], '填')[0])['代號'] in 問的 and (d['填了'] == '那裡') else x for x in 問行們]
    return [re.sub('|'.join(map(re.escape, 換)) + '(?![A-Z0-9])', lambda m: 換[m[0]], x) for x in 問行們] if 換 else 問行們

def _問(題: str, 問句: str, 空句: str, 果: dict, 問行們: list) -> dict:
    try:
        果 = {**果, '問行們': _全部加起來(果['行們'], [_問法行(問句), *問行們])}
    except 分不清 as e:
        return {**果, '問行們': [_問法行(問句), *問行們], '因': str(e), '說了算': str(e), '題目沒說': isinstance(e.args[0], 題目沒說)}
    if (壞 := 語.取欄(果['問行們'], '不懂')):
        因 = f"問的那句沒讀懂（{壞[0]['詞']}）：{空句}"
        if not 語.取欄(果['行們'], '不懂') and (代 := re.search('補不上：(He|She)@|補不上：(His|Her)@', 壞[0]['詞'])) and (not re.search('(?i)\\b(?:he|his|him)\\b' if (代[1] or 代[2]) in ('He', 'His') else '(?i)\\b(?:she|her)\\b', 題.removesuffix(問句))):
            return {**果, '因': 因, '說了算': 因, '題目沒說': True}
        if not 語.取欄(果['行們'], '不懂') and '補不上：They@' in 壞[0]['詞'] and (人 := _只有一個人(果['行們'], 題.removesuffix(問句))) and any((d['字'] == '合計' for d in 語.取欄(果['問行們'], '問法'))):
            因 = f'問的是他們一共，題目只說了 {人}，還有誰沒說'
            return {**果, '因': 因, '說了算': 因, '題目沒說': True}
        return {**果, '因': 因}
    for 源 in _源們(問行們).values():
        位 = {格: p for 格, p, _ in _文們(源)}
        if (漏 := ('物' in 位 and '值' in 位 and {*空句[位['值']:位['物']].lower().split()} & {*字表()['名字裡不能丟的字']})):
            return {**果, '因': f'問的那句沒讀懂（{min(漏)}）：{空句}'}
    多的 = {w for 源 in _源們(問行們).values() for 格, _, 字 in _文們(源) if 格 == '物' for w in 字.lower().split()} & {*字表()['多出來的']}
    if 多的 and (not 多的 & {*re.findall('[a-z]+', 題.removesuffix(問句).lower())}):
        return {**果, '因': f'問的那句沒讀懂（{min(多的)}）：{空句}'}
    if (壞 := _要緊的不懂(果['行們'], 果['問行們'])):
        return {**果, '因': f"描述有一句沒讀懂，講的正是問的人或東西：{壞['原句']}"}
    from 概念 import 大類合起來
    try:
        果 = {**果, **dict(zip(('行們', '問行們'), 大類合起來.記(果['行們'], 果['問行們'])))}
        if (沒說 := next((d['詞'] for d in 語.取欄(果['行們'], '不懂') if d['誰'] == 大類合起來.我), '')):
            return {**果, '因': 沒說, '說了算': 沒說, '題目沒說': True}
        行們, 問行們 = __import__('概念.裝滿幾盒', fromlist=['換']).換(果['行們'], 果['問行們'])
        if (沒 := [d for d in 語.取欄(行們, '不懂') if d['誰'] == '裝滿幾盒']):
            return {**果, '因': f"還不會：{沒[0]['詞']}"}
        行們 = importlib.import_module('整理').整理(行們)
        if (沒說 := next((d['詞'] for d in 語.取欄(行們, '不懂') if d['誰'].startswith('整理_')), '')):
            return {**果, '行們': 行們, '因': 沒說, '說了算': 沒說, '題目沒說': True}
        問行們 = _同名同號(行們, 問行們)
        行們 = __import__('概念.換個叫法', fromlist=['都是那一種']).都是那一種(行們, 問行們)
        if (缺 := __import__('事實_做量').只有停著沒說做多久(事實們(行們), 事實們(問行們), {d['代號']: d['填了'] for d in 語.取欄([*行們, *問行們], '填')}, _源們(行們))):
            return {**果, '行們': 行們, '問行們': 問行們, '因': 缺, '說了算': 缺, '題目沒說': True}
        return {**果, '行們': 行們, '問行們': 問行們, **查(行們, 問行們, 題, 果.get('到'))}
    except Exception as e:
        _記錯(e, _哪一句(e.f, [*果['行們'], *果['問行們']], 題) if isinstance(e, 出錯) else 題)
        return 果

def 重播用原表(行們: list) -> dict:
    原 = {'名': {}, '事件': {}, '源': {}, '順序': [], '附行': []}
    for x in 行們:
        種 = 語.種類(x)
        if 種 != '事實':
            原['附行'].append([種, *語.取欄([x], 種)[0].values()])
            原['順序'].append([種, len(原['附行']) - 1])
            continue
        種, 號, *參 = 拆(x)
        if 種 == '源':
            原['源'][號] = 參
        else:
            欄 = 拿(種).重播欄 or 語.版本表()['詞'][種]['參']
            格們, 質 = ([x for x in 參[1:] if not 是性質(x)], [f'{k}:{v}' if v else k for k, v in 性質(參).items()])
            if len(格們) != len(欄):
                raise ValueError(f'{種} 有 {len(格們)} 格，欄名有 {len(欄)} 個：{x}')
            原['事件'][號] = {'種類': 種, '時間': 參[0], **dict(zip(欄, 格們)), **({'性質': 質} if 質 else {})}
        原['順序'].append([種, 號])
    return 原
if __name__ == '__main__':
    import sys
    r = 解(' '.join(sys.argv[1:]))
    print('\n'.join([*r['行們'], '── 要找的', *r['問行們'], *r['選'], f"{r['判']} {r['答']} {r['因']}"]))
