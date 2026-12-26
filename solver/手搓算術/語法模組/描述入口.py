# -*- coding: utf-8 -*-
from __future__ import annotations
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
from 事實種類 import 全部, 分不清, 只算到一份, 性質, 拿, 攤, 是性質, 沒做過, 題目沒說
from 看表 import 事實們, 拆, 指揮帳, 提, 那裡, _大類, _帳格, _換, _文們, _是容器, _有編號, _比較早, _源們, _積木, 看來源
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

def _請(f: list, 做, *參):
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

def 讀一句(句: str, 讀者們: list) -> list:
    from 概念 import 交棒, 字條, 配多少
    原來 = None
    if (組 := 字條.收發(lambda 回: 交棒.讀(句, 回), lambda 條, 表: (_讀普通句(條['問什麼'], 讀者們), ''))[0]):
        if 語.取欄(組, '不懂'):
            原來 = _讀普通句(句, 讀者們)
            return 原來 if 原來 and (not any((語.取欄(x, '不懂') for x in 原來))) else [組]
        if all((拿(f[0]).說每一個 for f in 事實們(組))) or (not 接基本行.中文題(句) and 配多少.讀(list(接基本行.基本行(句)))):
            原來 = _讀普通句(句, 讀者們)
            if 原來 and (not any((語.取欄(x, '不懂') for x in 原來))):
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
    if len(交) > 1 and len((整 := [行們 for 行們 in 交 if (事 := 事實們(行們)) and all((拿(f[0]).整句歸我 for f in 事)) and ({d.位 for d in 數} <= _用到(行們))])) == 1:
        交 = [[*整[0], *(語.行('丟', '、'.join(sorted({str(x[2]) for x in _源們(行們).values()}) or ['不懂']) + ' 讀的', '整句由另一支讀完了', 指揮) for 行們 in 交 if 行們 is not 整[0])]]
    壞, 保底 = (_沒讀完(句, 數, 交), [])
    if 壞 and (補 := _叫(接基本行.再讀, 句)) and (not _沒讀完(句, 數, [補])):
        交, 壞 = ([補], [])
        補讀們.append(句)
    if (名 := 字表()['沒人認才叫']) and (壞 or not 交 or all((d.字.lower() == 'one' or d.值 is None for d in 數))):
        保底 = [行們 for 行們 in [_叫(_函式(名), 句)] if 行們 and 語.種類(行們[0]) != '不懂']
        if 壞 and 交 and 保底 and all((f[4] == '的' or 詞形.動詞原形(f[4].lower()) in 字表()['東西沒動的動作'] for f in 事實們(保底[0]))) and (not _沒讀完(句, 數, 交 + 保底)):
            壞 = []
    return [*保底, 壞] if 壞 else sorted(交, key=lambda 行們: min(_用到(行們), default=0)) + 保底
兩支都認 = '同一個數兩支讀者都認'

def _沒讀完(句: str, 數: list, 交們: list) -> list:
    if (壞 := [x for 行們 in 交們 for x in 行們 if 語.種類(x) == '不懂']):
        return 壞
    位們 = {d.位 for d in 數}
    用 = [p for 行們 in 交們 for p in _用到(行們) & 位們]
    if len(用) != len(set(用)):
        return [語.行('不懂', '、'.join(sorted((_源們(行們)['1'][2] for 行們 in 交們))), 兩支都認, 句)]
    編 = {p + len(w) - len(w.split()[-1]) for 行們 in 交們 for 源 in _源們(行們).values() for _, p, w in _文們(源) if _有編號(w)}
    編 |= {_字和位(d['原字'])[1] for 行們 in 交們 for d in 語.取欄(行們, '用') if d['說'] in ('哪一個', '隨便一個', '再一次')}
    漏 = [d.字 for d in 數 if d.位 not in 用 and d.位 not in 編] or (_沒交代(句, 數, 交們) if 交們 else [])
    return [語.行('不懂', 指揮, '、'.join(漏), 句)] if 漏 else []

def _沒交代(句: str, 數: list, 交們: list) -> list:
    表, 蓋, 名頭, 格位 = (字表(), set(), [], set())
    for 行們 in 交們:
        空位 = {_字和位(d['原字'])[1] for d in 語.取欄(行們, '空') if d['原字']}
        for 源 in _源們(行們).values():
            for 格, p, w in _文們(源):
                蓋 |= {*range(p, p + len(w))} - {p + m.start() for m in re.finditer('\\S+', w) if 格 != '依' and m.end() < len(w) and (m[0].lower() in 表['名字裡不能丟的字'])}
                if 格 != '依':
                    格位.add(p)
                    名頭 += [w.split()[0]] if (w[0].isupper() or ' ' not in w) and p not in 空位 and (格 != '值') and (格 not in 語.版本表()['照寫的格']) and (p not in {d.位 for d in 數}) else []
        for 字, p in (_字和位(d['原字']) for d in 語.取欄(行們, '用')):
            蓋 |= {p + m.start() for m in re.finditer('\\S+', 字) if 字 == m[0] or m[0].lower() not in 表['不能當作看過就好的字']}
    if (錯 := [w for w in 名頭 if w.lower() in 表['不當名字的字']]):
        return 錯
    數位 = {i for d in 數 for i in range(d.位, d.位 + len(d.字))}
    沒寫 = [f'{d.字} {m[1]}' for d in 數 if d.值 not in (None, 'x') and d.位 not in 格位 and (m := re.match(f"[ -]?({'|'.join(表['時間的字'])})\\b", 句[d.位 + len(d.字):]))]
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
    from 基本.共用 import 主型
    from 基本.剖 import 剖, 是助當名
    文 = 骨架._剖(re.sub('\\bx\\b', '7', 句))
    if 先綁.合起來的名詞(文) or 先綁.被當成名詞的動詞(文):
        文 = 剖(句)
    全名 = {}
    for t in 文:
        寫全 = t.text.lower() not in 字表()['一群的字'] and any((p <= t.idx and w[t.idx - p:].startswith(f'{t.text} of ') for p, w, *_ in 名們))
        if t.pos_ == 'NOUN' and t.idx not in 數位 and (寫全 or any((c.i < t.i and c.idx in 數位 for c in t.children))):
            for of in (c for c in t.children if c.text == 'of'):
                if (受 := next((c for c in of.children if c.dep_ == 'pobj' and c.pos_ == 'NOUN' and (not any((k.pos_ in ('DET', 'PRON', 'NUM') for k in c.children)))), None)):
                    到 = next((p + len(w) for p, w, *_ in 名們 if p <= t.idx < 受.idx and 受.idx >= p + len(w) > of.idx + 2), None)
                    if 到 and (裡 := [c for c in 受.children if c.dep_ == 'compound' and c.idx < 到]):
                        全名[受.i], 受 = (None, 裡[-1])
                    全名[t.i], 全名[受.i] = (受, None)
        if t.text.lower() in 字表()['一群的字'] and t.i not in 全名 and any((p.dep_ == 'pobj' and p.pos_ == 'NOUN' for c in t.children if c.text == 'of' for p in c.children)):
            全名[t.i] = None
    專 = {t.i for t in 文 if t.pos_ == 'PROPN' or (t.i == 0 and t.pos_ == 'NOUN' and t.text.istitle() and 補空格.是人名(t.text)) or 是助當名(t)}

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
            if not 我 and any((在(c.idx, n) for c in 前 for n in 名們)):
                continue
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
        yield 接基本行.東西(字, 類, 位, t.i not in 專 and (詞形.幹(t.text.lower()) or t.text.lower()) != t.text.lower(), '', 主.text if 主 is not None else '', 我)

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
        return 提(頭 + _第幾個(n), 類, 字, 位)

    def 記(字, 類, 位, 多, 開頭=''):
        if any((p <= 位 < p + 20 and (not 句[p:位].strip(' abcdefghijklmnopqrstuvwxyz-')) and (' ' not in 句[p:位].strip()) for p in 略)):
            return
        if 類 == '容器' and (not 多) and 字.lower().startswith('empty ') and (not any((x.字.lower().split()[-1] == 字.lower().split()[-1] for x in 舊.values()))):
            字, 位 = (字[6:], 位 + 6)
        if (認 := 同名.認(句, 位, 字, 類, 多, 帳, 位 in 有幾個, 有的, 基 or 接基本行.誰是誰(str(句)), 位 in 通稱們, bool(抄的) and 字.split()[-1].lower() in 抄的)):
            if 認[0] == '不清' and any((p <= 位 < p + len(w) for p, w, _ in 名們)):
                raise 認不得(認[1])
            if 認[0] == '同':
                出.append((f'{認[1].號}={認[1].類}={認[1].字}@{位}', 位))
                return
            if 認[0] == '新':
                字 = 認[1]
        if 類 == '人' and 字[0].isupper() and 出 and (m := re.fullmatch('(.+?)=人=([a-z]+(?: [a-z]+)*)@(\\d+)', 出[-1][0])) and (int(m[3]) + len(m[2]) + 1 == 位):
            我 = 舊.get(字.lower()) or (舊[m[2]] if 舊[m[2]].字 == m[2] else 新號(字, 類, 位, 開頭))
            舊[字.lower()] = 我._replace(字=字)
            舊.pop(m[2])
            出[-1] = (f'{我.號}=人={m[2]}@{m[3]}', 出[-1][1])
        if 字 in 稱們:
            有 = 稱們[字]
        elif not (有 := (舊.get(字.lower()) or (舊.get(' '.join([*字.lower().split()[:-1], 詞形.幹(字.lower().split()[-1]) or ''])) if 類 != '人' and 字.isascii() else None))):
            有 = 舊[字.lower()] = 新號(字, 類, 位, 開頭)
        出.append((f"{有.號}={有.類}={有.字}{('·多' if 多 else '')}@{位}", 位))
    沒對上 = list(名們)
    for x in 接基本行.東西們(句, 基, 名們, 數位) if 基 else _剖東西(句, 名們, 數位):
        沒對上 = [n for n in 沒對上 if n != x.名]
        if x.名 and "'s " in x.名[1] and (x.字.split()[-1] in _按期付的()) and x.名[1].split()[-1].lower().startswith(x.字.split()[-1]):
            x = x._replace(字=' '.join([*x.名[1].split()[:-1], x.字.split()[-1]]), 位=x.名[0])
        if 字義.沒有人(x.字):
            continue
        if (編 := next((w for p, w, _ in 名們 if p == x.位 and _有編號(w) and (w.split()[0].lower() == x.字.lower().split()[0])), None)):
            記(編, x.類, x.位, False, x.開頭)
            continue
        if x.字.lower() not in 舊 and x.就是 and 舊.get(x.就是.lower()):
            舊[x.字.lower()] = 舊[x.就是.lower()]._replace(字=x.字)
        記(x.字, '容器' if x.類 == '人' and _是裝東西的(句, x.字, x.位) else x.類, x.位, x.多, x.開頭)
    for p, w, _ in 名們:
        if "'s " in w and w.split()[-1].lower() in _按期付的() and (not any((f'={w}@{p}' in x or f'={w}·多@{p}' in x for x, _ in 出))):
            記(w, '未定', p, False)
    for p, w, 主位 in 沒對上:
        *前, 末 = w.split()
        if any((p <= q < p + len(w) for _, q in 出)) or 末.lower() in {'$', *字表()['不算東西的字'], *字表()['代名詞']} or p in 數位:
            continue
        是人 = 末[0].isupper() and 接基本行.挑成(句, p + len(w) - len(末), 末) == '人'
        專名 = 是人 or (末[0].isupper() and (p > 0 or 補空格.是人名(末)))
        原 = 末 if 專名 else 詞形.幹(末.lower()) or 末.lower()
        原 = 字表()['一樣的字'].get(原, 原)
        記(' '.join([*(x if 專名 else x.lower() for x in 前), 原]), '人' if 是人 else _大類(原, 末, 主位, 專名), p, not 專名 and 原 != 末.lower())
    return 語.行('句', 帳.句號 + 1, '、'.join((x for x, _ in sorted(出, key=lambda x: x[1]))))

def _是裝東西的(句: str, 字: str, 位: int) -> bool:
    if not 字.islower() or not 裝東西的意思(字):
        return False
    if re.search('\\b(?:in|into|from|inside|out of|of) (?:an?|the|his|her|their|this|that) (?:[a-z]+ )?$', 句[:位]):
        return True
    import 換成問的單位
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
    return 中[-1].號

def _先後(件們: list, 早: list) -> list:
    出 = list(件們)
    for 前, 後 in 早 * len(早):
        if 出.index(前) > 出.index(後):
            出.remove(前)
            出.insert(出.index(後), 前)
    return 出

def _組一句(句: str, 交們: list, 行們: list, 前文=(), 同句=0, 抄的=()) -> list:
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
    出 = _補空格(句, 出 + [x for x in 空行 if 語.取欄([x], '空')[0]['代號'] in 用過] + 群行 + 依據, 行們, 前文, 同句, 抄的) + 壞
    if any((not 拿(種).不進帳 for 種, *_ in 事們.values())) or any((x[4] == '沒做' for x in _源們(出).values())) or 語.種類(出[-1]) == '不懂' or _只講人(句, 出, 行們) or _只變快慢(事們):
        return 出
    return 出 + [語.行('不懂', 指揮, 無關, 句)]

def _在哪做的(句: str, 事們: dict, 源們: dict, 句號: int) -> list:
    if not 接基本行.部件們():
        return []
    行 = 接基本行.基本行(str(句))
    from 詞網帳 import wn
    辦的 = lambda d: any((h.name() == 'event.n.01' for x in wn.synsets(d['原形'].lower(), 'n') if x.name().split('.')[0] == d['原形'].lower() for h in x.closure(lambda y: y.hypernyms())))
    詞, 角 = ({d['號']: d for d in 語.取欄(行, '詞') if d['型別'] not in ('時間', '人', '度量', '錢') or (d['型別'] == '時間' and 辦的(d)) or (d['型別'] == '人' and d['原字'].islower())}, 語.取欄(行, '角'))
    動們, 修, 出, 沒 = ({}, {}, [], {d['號'] for d in 語.取欄(行, '沒讀')})
    沒讀位 = {int(d['位']) for d in 語.取欄(行, '字') if d['號'] in 沒 and d['位']}
    for d in 語.取欄(行, '動'):
        動們.setdefault(d['原形'].lower(), []).append(d['號'])
    for d in 語.取欄(行, '修'):
        修.setdefault(d['號'], []).append(d['修'].lower())
    for 件, 源 in 源們.items():
        動 = 拿(事們[件][0]).哪個動作(事們[件][2], str(源[4]))
        號們 = 動們.get(詞形.動詞原形(動.lower()) or 動.lower(), ())
        if len(號們) != 1:
            幾 = {d['跟']: d['值'] for d in 語.取欄(行, '數') if d['怎麼跟'] == '幾個'}
            號們 = [h for h in 號們 if any((r['號'] == h and r['角色'] == '受' and (幾.get(r['誰']) in map(str, 事們[件][2])) for r in 角))]
            同們 = [x for x in 源們 if 事們[x][2] == 事們[件][2] and 源們[x][4] == 源[4]]
            號們 = [號們[同們.index(件)]] if len(號們) == len(同們) else 號們
        if len(號們) != 1:
            continue
        受 = {r['誰'] for r in 角 if r['號'] == 號們[0] and r['角色'] == '受'}
        for h in dict.fromkeys((r['誰'] for r in 角 if r['號'] in {號們[0], *受} and r['角色'] == '處' and (r['誰'] in 詞))):
            if int(詞[h]['位']) + len(詞[h]['原字']) + 1 in 沒讀位:
                continue
            出.append(語.行('歸', f'S{句號}.{件}', '在哪', ' '.join([*修.get(h, []), 詞[h]['原形'].lower()]), f"{詞[h]['原字']}@{詞[h]['位']}", 指揮))
    return 出

def _同一個主詞(空: dict, 行們: list, 帳, 同句: int) -> tuple:
    字 = 空['原字'].rpartition('@')[0].lower()
    起 = next((i for i, x in enumerate(行們) if 語.種類(x) == '句' and 語.取欄([x], '句')[0]['號'] == str(帳.句號 - 同句)), len(行們))
    前 = [d for d in 語.取欄(行們[起:], '空') if d['缺'] == '人' and d['原字'].rpartition('@')[0].lower() == 字 and (d['代號'] in 帳.填)]
    人 = {帳.填[d['代號']] for d in 前}
    return (人.pop(), '同一句前半的主詞') if len(人) == 1 else ()

def _補空格(句: str, 新: list, 行們: list, 前文=(), 同句=0, 抄的=()) -> list:
    新 = list(新)
    旁記 = {x for f in 事實們(新) if 拿(f[0]).不進帳 for x in 攤(f[3:])}
    空們 = sorted(語.取欄(新, '空'), key=lambda d: (d['代號'] not in 旁記, 補的順序.index(d['缺']), not d['原字']))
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
        定 = 拿(f[0]).補(空, f, 看(帳, _源們([*行們, *新]), 句, 空們, 行們, 前文=前文, 同句=同句))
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
        if 空['缺'] == '人' and (空['原字'].split('@')[0].lower() in ('it', 'its') or 字表()['代名詞'].get(空['原字'].split('@')[0], {}).get('指地方')) and (有的 := {h for g in 帳.事實 if g[1] != f[1] for p in [*(p for p, _ in _帳格(g)), *([g[3]] if ['性質', '上限'] in g else [])] for h in 帳.可能是(p)}):
            空 = {**空, '缺': '誰或什麼'}
            候 = [c for c in 補空格.找人(提到們, [帳.填.get(x, x) for x in 旁], 缺=空['缺']) if c[0] in 有的]
        elif 空['缺'] == '人':
            東西 = {o for g in 帳.事實 for p, o in _帳格(g) if 帳.填.get(p, p) != '那裡'}
            候 = 補空格.找人(提到們, [*(帳.填.get(x, x) for x in 旁), *東西, *_動手的(空, 句, 帳)])
        else:
            候 = 補空格.找東西(next((有 for x in 旁 if (有 := 帳.有的(x, f[1]))), []), 提到們)
            if re.match('[\\u4e00-\\u9fff]', 空['原字']):
                數過 = {帳.填.get(o, o) for g in 帳.事實 for _, o in _帳格(g)}
                候 = [c for c in 候 if c[0] in 數過] or 候
        候 = 補空格.分類別({**空, **_動作(句, int(位) if 位 else None, 空['缺'])}, 候, 帳.說過好幾個() if 空['缺'] == '人' and 空['原字'].split('@')[0].lower() in 字表()['代名詞'] and 字表()['代名詞'][空['原字'].split('@')[0].lower()].get('好幾個') else 帳.提過, _前面說的性別([*行們, *新], 帳))
        if not 候 and 空['缺'] in ('人', '誰或什麼') and 位 and 字表()['代名詞'].get(空['原字'].split('@')[0].lower()):
            做過 = {帳.填.get(g[3], g[3]) for g in 帳.事實 if 拿(g[0]).有人在做 and g[1] != f[1]}
            候 = [c for c in 補空格.找人(提到們, [帳.填.get(x, x) for x in 旁], 缺='誰或什麼') if c[0] in 做過]
            if len(候) > 1 and 'they them'.count(空['原字'].split('@')[0].lower()):
                候 = [('+'.join(sorted((c[0] for c in 候))), '前面在做這種事的那幾個')]
        if not 候 and 空['缺'] == '人' and (空['原字'].split('@')[0].lower() == 'they') and ('x' in 攤(f)) and (not any((x.類 in ('人', '動物') for x in 帳.提過.values()))):
            候 = 補空格.有這樣東西的(f, 帳)
        if not 候 and {'x', '-x'} & set(攤(f)):
            return 新 + [語.行('不懂', 指揮, f"{代} 補不上：{空['原字'] or '沒寫'}（{空['缺']}）", 句)]
        候 = 拿(f[0]).挑(空, f, 候, 看(帳, _源們([*行們, *新]), 句, 空們, 行們, 前文=前文, 同句=同句))
        if 空['缺'] == '誰或什麼' and len(候) > 1:
            候 = [c for c in 候 if c[0] not in 帳.提過 or 帳.提過[c[0]].類 != '單位'] or 候
        新.append(_填或未定(代, _先算本人(空, 候, 行們, 新, 帳), 句) if 候 else 語.行('未定', 代, 不明, 指揮, 句))
    return 新

def _前面說的性別(行們: list, 帳) -> dict:
    表 = 字表()['代名詞']
    return {帳.填[d['代號']]: 性 for d in 語.取欄(行們, '空') if d['缺'] == '人' and d['代號'] in 帳.填 and (性 := 表.get(d['原字'].split('@')[0].lower(), {}).get('性別'))}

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
    return {'動': 骨架._原形(動) if '_' not in 動.lemma_ else 動.lemma_, '角': '主' if 主 else '受'}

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

def _拆句(句: str, 第幾句: int) -> list:
    段們 = [一段(句, [], None, '', (), 句, 第幾句)]
    for 名 in 字表()['拆句們']:
        段們 = [y for x in 段們 for y in _再拆(x, _叫拆的(名, x.文), 名.split(':')[0])]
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
            if 甲 == 乙 and 性質(f[3:]) == 性質(g[3:]) and (源[f[1]][4] == 源[g[1]][4] if 是事 else f[2] == g[2] or not 拿(f[0]).說有多少):
                if _什麼時候(句) - _什麼時候(原文):
                    不清.append(f'跟 {g[1]} 是不是同一件，看不出來（哪一天不一樣）')
                else:
                    同.append(g)
            elif 是事 and all((a == b or {str(a), str(b)} & {'外', '沒寫', 不明} or str(a).startswith('空') or str(b).startswith('空') for a, b in zip(甲, 乙))):
                不清.append(f'跟 {g[1]} 是不是同一件，看不出來')
        if len(同) > 1 and 是事:
            return ([], f"{'、'.join((g[1] for g in 同))} 都對得上，說的是哪一件看不出來")
        if 同:
            中.append((f, 同[0]))
        elif 不清:
            return ([], 不清[0])
    if 中 and len(中) < len(本):
        return ([], f'有一部分跟 {中[0][1][1]} 是同一件')
    return ([g for _, g in 中], '')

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

def 收描述(句們: list, 讀者們: list, 行們=(), 順序=None, 搬來=0) -> list:
    from 概念 import 舊話翻新話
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
        段 = 段 if 接基本行.中文題(段.文) else 段._replace(文=__import__('到哪').拿掉時候(段.文))
        句 = 段.文
        try:
            if (變 := next((變 for 名 in 字表()['看表拆句們'] if (變 := _再拆(段, _函式(名)(句, 指揮帳(行們)), 名.split(':')[0])) != [段]), None)):
                排 = 變 + 排
                continue
            同句 = 同句 + 1 if 上 and 上.第幾句 == 段.第幾句 else 0
            句始 = 句始 if 同句 else len(行們)
            if (交們 := 讀(句)) and all((交 and {語.種類(x) for x in 交} == {'用', '丟'} for 交 in 交們)):
                行們 += [x for 交 in 交們 for x in 交 if 語.種類(x) == '丟']
                continue
            抄 = {w.lower() for _, 字, _ in 段.連 for w in str(字).split()} if 同句 else ()
            try:
                新 = _組一句(句, 讀(句), 行們, 前文, 同句, 抄)
            except 認不得 as e:
                留 = [交 for 交 in 讀(句) if 事實們(交) and all((拿(f[0]).不進帳 for f in 事實們(交)))]
                try:
                    新 = [x for x in _組一句(句, 留, 行們, 前文, 同句, 抄) if 語.種類(x) != '不懂']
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
        文本[f"S{語.取欄(新, '句')[0]['號']}"] = 句
        if 上 and 上.第幾句 == 段.第幾句 and (段.標 or 上.標) and 事實們(新) and (前 := [f for f in 事實們(行們[句始:]) if f[0] != '早於']):
            本 = 事實們(新)
            新.append(f"(早於 {本[0][1].split('.')[0]}.{len(本) + 1} {前[-1][2]} {前[-1][1]} {本[0][1]})")
        if 句 != 段.原句:
            新.insert(1, 語.行('拆', 語.取欄(新, '句')[0]['號'], '、'.join((f'{格}={字}@{位}' for 格, 字, 位 in 段.連)), 段.原句))
        行們 = _倒回去講(句, 行們, 新)
        前文.append(句)
        上 = 段
        if 語.取(新, '不懂') and 數們(句) and (not any((拿(f[0]).不進帳 for f in 事實們(新)))):
            break
    if 搬時 and max(搬時) < 指揮帳(行們).t:
        行們.append(語.行('不懂', 指揮, '問的是中間那個時候，後面還有別的事', 句們[-1]))
    import 是誰的
    return 是誰的.那裡是哪裡(行們, {號: x.類 for 號, x in 指揮帳(行們).提過.items()})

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

    def __init__(self, 帳, 源們, 句='', 空們=(), 前=(), 問=False, 前文=(), 同句=0):
        self.帳, self.提過, self.源們, self.句, self.空們, self.前, self.問, self.前文, self.同句 = (帳, 帳.提過, 源們, 句, 空們, 前, 問, 前文, 同句)
        self.有, self.出, self.旁, self.事們, self.現, self.同問, self.問法 = ({}, [], [], [], 0, [], 帳.問法)
        self.當作 = []

    def 記下(self, 什麼, 依據):
        self.當作.append((什麼, 依據))

    def 在哪(self, f) -> set:
        return {d['值'] for d in 語.取欄(self.帳.行們, '歸') if d['代號'] == f[1] and d['哪種'] == '在哪'}

    def 那裡的(self, 要, 中: list) -> tuple:
        from 常識 import 集合
        處 = self.在哪(要)
        if not 處 or not 中:
            return (中, '')

        def 是(甲, 乙) -> bool:
            return 甲 == 乙 or 集合.屬於(甲, 乙, 用候選=False).get('值') == 1
        地 = [self.在哪(f) for f in 中]
        合 = [f for f, d in zip(中, 地) if any((是(x, y) for x in d for y in 處))]
        問 = '、'.join(sorted(處))
        if 合 and (not all(地)):
            return (中, 題目沒說(f'有的沒說在哪裡，不知道算不算 {問} 的'))
        if not 合 and all(地) and (not any((是(y, x) for d in 地 for x in d for y in 處))):
            return (中, 題目沒說(f"問的是在 {問}，說過的在 {'、'.join(sorted(set().union(*地)))}"))
        return (合 or 中, '')

    def 那時(self, 要, 表上: list, 末: int) -> int:
        if not 拿(要[0]).說有多少 or not (日 := self.哪天(要)):
            return 末
        問格 = {(p, o) for p, 物 in _帳格(要) for f in 表上 for q, o in _帳格(f) if q == p and (物 not in self.提過 or o not in self.提過 or self.同類(物, [o]))}
        事 = [(f, self.哪天(f)) for f in 表上 if {*_帳格(f)} & 問格]
        那天 = [k for k, (_, d) in enumerate(事) if 日 & d]
        叫 = '、'.join(sorted(日))
        if not 那天:
            if any((_比較早(x, y) for x in 日 for _, d in 事 for y in d)):
                raise 分不清(f'問的是 {叫}，前面說的都是後來的事')
            return 末
        後 = 事[那天[-1] + 1:]
        if not 後:
            return 末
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
        return bool(self.同類(要, [有]) or _也算那種(要, [有], self.提過))

    def 格們(self, 人, 物) -> list:
        全 = list(dict.fromkeys((g for f in self.事們 for g in _帳格(f))))
        if any((o == 人 for _, o in 全)) and 人 not in self.__dict__.get('乘過幾隻', {}).values():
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
        if 物 not in 有 and (出 or 漏):
            import 是誰的
            if (說不準 := next((o for o in 有 if o not in 出 + 漏 and 是誰的.說不準在不在裡面(o, 物, self.提過)), '')):
                raise 分不清(f'{self.叫(說不準)} 算不算 {self.叫(物)}，說不準')
            有主 = {o for p, o in 全 if p in self.提過 and p != o and (self.提過[p].類 == '人' or not _也算那種(物, [p], self.提過))}
            if (沒接上 := next((x for f in self.事們 if not 拿(f[0]).搬東西 for x in f[3:5] if isinstance(x, str) and x in self.提過 and (self.提過[x].類 != '人') and (x not in 有主) and _也算那種(物, [x], self.提過)), '')):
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

def _攤成事(事們: list, 料: 看) -> list:
    成對 = [(f, _用性質(f, 料.提過)) for f in 事們]
    料.旁 = [f for f, g in 成對 if not g]
    等 = sorted((g for _, g in 成對 if g), key=lambda f: int(f[2][1:]))
    出, 變過 = ([], set())
    料.出 = 出
    while 等:
        f = 等.pop(0)
        料.還沒 = 等
        if (後 := 拿(f[0]).要等誰(f, 等)):
            等.insert(等.index(後) + 1, f)
            continue
        if (變 := _請(f, 拿(f[0]).變成, f, 料)) != [f]:
            if str(f) in 變過:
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
    出 = [o for o in 有們 if o in 提過 and 要 in 提過 and (提過[o].類 not in ('錢', '時間', '單位')) and (是誰的.算在裡面(o, 要, 提過) or 是誰的.詞頭(提過[o].字) in (提過[要].字.lower(), 詞形.幹(提過[要].字.lower())))]
    if (疊 := next(((a, b) for a in 出 for b in (*出, *(x for x in 已有 if x != 要)) if a != b and ' ' not in 提過[b].字 and 是誰的.算在裡面(a, b, 提過)), None)):
        raise 分不清(題目沒說(f'{提過[疊[0]].字} 是不是那些 {提過[疊[1]].字} 裡的，沒說'))
    return 出

def _同類(要: str, 有們, 提過: dict) -> list:
    if (沒 := [x for x in (要, *有們) if x not in 提過]):
        raise 分不清(f'「{沒[0]}」是哪樣東西，沒說')
    import 是誰的
    from 常識 import 集合
    名 = 提過[要].字.lower() if 要 in 有們 else 集合.去掉真的(提過[要].字.lower())
    算 = lambda x: x != 要 and (not 名.isascii()) and (提過[x].類 == 名 or 是誰的.小類(提過[x].字, 名))
    細 = [x for x in 有們 if 算(x) or (提過[x].字.lower().endswith(' ' + 名) and (' of ' in 名 or ' of ' not in 提過[x].字))]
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
        if x.類 == '單位' and ' ' not in x.字 and _是容器(x.字):
            簿.物註[x.號] = '不可分'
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
        if any((x.號 != p and 同名.底名(x.字) == 同名.底名(帳.提過[p].字) for x in 帳.提過.values())):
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
        return [d.值 for 源 in _源們(行).values() for 格, _, w in _文們(源) if 依 or 格 != '依' or w.lower() == 'one' for d in 格裡的數(w)]
    拆的 = [str(F(n)) for d in 語.取欄(行們, '拆') for n in re.findall('\\d+(?:/\\d+|\\.\\d+)?', re.sub('@\\d+', '', d['補的']))]
    丟了 = [x.值 for d in 語.取欄(行們, '丟') for x in 數出(d['丟的'])]
    import 拆價
    丟了 += [str(n) for n in 拆價.換算過的數(題)]
    幾人 = {F(d['填了'].count('+') + 1) for d in 語.取欄(問行們, '填') if '+' in d['填了']}
    幾人 = [d.值 for d in 數出(題) if re.match(' of them\\b[^.]*\\?', 題[d.位 + len(d.字):]) and F(d.值) in 幾人]
    換掉 = [x.值 for d in 語.取欄(問行們, '丟') if d['為什麼'].startswith('換成 ') for x in 數出(d['丟的']) if x.值 not in {y.值 for y in 數出(d['為什麼'].split('（')[0])}]

    def 哪一個(行):
        return [d['值'] for d in 語.取欄(行, '歸') if d['哪種'] == '說一個']
    for 文, 有 in ((題, 寫了([*行們, *問行們], True) + 拆的 + 丟了 + 幾人 + 換掉 + 哪一個([*行們, *問行們])), (問, 寫了(問行們, False) + 換掉 + 哪一個(問行們))):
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
    全 = [*行們, *問行們]
    帳, 源們 = (指揮帳(全), _源們(全))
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
    他的, 不清 = 是誰的.他的地方(找們[0], 表上, 帳)
    if 不清:
        return 拒(不清)
    表上 = [[*f[:3], *(他的.get(x, x) if isinstance(x, str) else x for x in f[3:])] for f in 表上]
    表上 = [f for f in 表上 if not (他的 and 拿(f[0]).搬東西 and (f[3] == f[4]))]
    if any((格 == '物' and w.lower().startswith('dozen ') for f in 找們 for 格, _, w in _文們(源們.get(f[1], [])))):
        return 拒('問的是幾打，還不會換')
    同問 = [_換(f, 帳.填) for f in 事實們(問行們) if f[0] != '早於' and (not {'x', '-x'} & set(攤(f)))]
    過了 = bool(同問) and all((源們[f[1]][4] == '過了' for f in 同問)) and any((拿(f[0]).跟著時間變 for f in 表上))
    if 同問 and (not 過了) and (not 拿(找們[0][0]).看同問) and (not any((拿(f[0]).用得到同問(找們[0], 同問, 看(帳, 源們)) for f in 表上))):
        return 拒(f'問的那句還有「{同問[0][0]}」沒用到')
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

    def 算份(份們, 事們):
        for 份 in 份們:
            r = 主指揮.收事實交模擬(題, _成簿(事們, 帳.提過, 份, 源們))[2]
            少算.update([交模擬算.轉成分數(r['值'])] if r.get('判') == '答' else [])

    def 試(選):
        try:
            料 = 看(帳, 源們)
            料.同問 = [_換(f, 選) for f in 同問]
            事們 = 料.事們 = _攤成事(__import__('總數又說一次').只留一次(切題(題)[0], [d['丟的'] for d in 語.取欄(行們, '丟')], [_換(f, 選) for f in 表上], _換(找們[0], 選), 料), 料)
            要 = next(iter(_攤成事([_換(找們[0], 選)], 看(帳, 源們, 問=True))), None)
            if not 要:
                raise 分不清('問的是號碼或最多裝幾個，還不會')
            for f in {f[0]: f for f in (*事們, 要)}.values():
                事們, 要 = _請(f, 拿(f[0]).整理, 事們, 要, 料)
            if (因 := _兩種單位說一個量(事們, 要, 帳.提過)):
                raise 分不清(因)
            if 到 is not None:
                事們 = __import__('到哪').付錢歸位(事們, (lambda t: t in 到.段) if 問事 else lambda t: t <= 到.點, 要, 料)
            料.事們 = 事們
            料.現 = 末 if 問事 else 到.點 if 到 is not None else 0 if 要[2] == 't0' else 料.那時(要, 表上, 末)
            for f in 表上:
                if _用性質(f, 帳.提過) and (因 := _請(f, 拿(f[0]).沒算到, f, 要, 料)):
                    raise 分不清(題目沒說(f'{因}（{f[1]}）') if isinstance(因, 題目沒說) else f'{因}（{f[1]}）')
            找的 = next((種 for 種 in 全部() if _請(要, 種.接手, 要, 事們, 料)), 拿(要[0]))
            if 問事:
                料.事們 = [f for f in 事們 if not 拿(f[0]).是事件 or int(str(f[2])[1:]) in 到.段]
                料.出, 料.問法 = ([], {*料.問法, '合計'})
            問, 不對 = _請(要, 找的.找, 要, 料.事們, 料)
        except 分不清 as e:
            問, 不對 = (None, e.args[0])
            算不出.append((dict(選), 不對))
        if not 問:
            因們.append(不對)
            if (份們 := getattr(不對, '各份', ())):
                算份(份們, 事們)
            return None
        簿 = _成簿(事們, 帳.提過, 問, 源們)
        簿.拆自 = {int(d['號']): d['原句'] for d in 語.取欄(行們, '拆') if d['號'].isdigit()}
        _, 表, r = 主指揮.收事實交模擬(題, 簿)
        補零.update({f'{f[3]}.{f[4]}': 0 for f in 簿.事實 if f[0] == '量' and f[2] == 0 and ('預設0' in str(簿.量角色.get(f[5], {}).get('角色', '')))} if r.get('判') == '答' else {})
        v = 交模擬算.轉成分數(r.get('值')) if r.get('判') == '答' else None
        算份(getattr(料, '各份', ()), 事們)
        當作.update(dict.fromkeys(料.當作))
        時點.update({str(表): 料.時點} if hasattr(料, '時點') else {})
        return (v, 表, r.get('拒因') or r.get('判'))
    當作, 算不出, 補零, 時點, 少算 = ({}, [], {}, {}, set())
    成 = 補空格.看問句(帳.未定, 試)
    if not 成:
        return {**拒(因們[0]), '少算': 少算 if all((isinstance(因, 只算到一份) for 因 in 因們)) else set(), **({'說了算': str(因們[0]), '題目沒說': True} if all((isinstance(因, 題目沒說) for 因 in 因們)) else {})}
    問東西 = [d['代號'] for d in 語.取欄(問行們, '空') if d['缺'] == '東西' and d['代號'] in 帳.未定]
    if (卡 := next((因 for 選, 因 in 算不出 for 代 in 問東西 if 選[代] not in {x[代] for x, _ in 成}), None)):
        return 拒(f'問的是哪一樣沒說，其中一樣算不出來：{卡}')
    人空 = [d['代號'] for d in 語.取欄(全, '空') if (d['缺'] == '人' or d['代號'] in 不明們) and d['代號'] in 帳.未定]
    問空 = {}
    if 因們 and all((isinstance(因, 沒做過) for 因 in 因們)):
        問空 = {d['代號'] for d in 語.取欄(問行們, '空')}
        人空 = [代 for 代 in 人空 if 代 not in 問空]
    本人們 = 補空格.本人是(全, 帳)
    if (漏 := next((代 for 代 in 人空 if {選[代] for 選, _ in 成} not in (set(帳.未定[代]), {本人們.get(代)})), None)):
        們 = '、'.join(('和'.join((帳.提過[x].字 for x in h.split('+'))) for h in 帳.未定[漏]))
        return 拒(f"分不出是誰（{們}）：{next((d['原句'] for d in 語.取欄(全, '未定') if d['代號'] == 漏))}")
    對不起來 = 字表()['對不起來'][:None if 省們 else 1]
    全成 = 成
    成 = [x for x in 成 if not (any((w in str(x[1][2]) for w in 對不起來)) if x[1][0] is None else 省們 and x[1][0] < 0)] or 成
    成 = 補空格.說的是本人(補空格.他還是前一句的他(成, 全, 帳), 全, 帳)
    可負 = any((看負(f, 帳) for f in 事實們(問行們) if (看負 := getattr(拿(f[0]), '可以負', None))))
    if (壞 := next((r for _, r in 成 if r[0] is None or (r[0] < 0 and (not 可負))), None)):
        if 壞[0] is None and '未定' in str(壞[2]) and (因 := _動了幾個沒說(全, 帳, 問行們)):
            return {**拒(因), '說了算': '' if 語.取欄(全, '不懂') else 因}
        if 壞[0] is not None and (早完 := next((說 for f in 事實們(問行們) if (說 := getattr(拿(f[0]), '算成負的', ''))), '')):
            return {**拒(早完), '說了算': 早完, '題目沒說': True}
        因 = f"表對上了但算不出：{(壞[2] if 壞[0] is None else '少過頭，變成負的')}"
        if 壞[0] is None and re.fullmatch('未定：還缺 段\\d+時', str(壞[2])) and any((拿(f[0]).說多久(f) and (誰 := 帳.提過.get(帳.填.get(f[3], f[3]))) and (誰.類 == '人') for f in 帳.事實)) and (not re.search('(?i)\\b(?:(?:that|same|this) (?:time|amount of time)|meanwhile|while|both|together|too|also)\\b', 題)):
            return {**拒(因), '說了算': f'{因}，說的那段時間是別人的、別件事的'}
        return 拒(因)
    if len({v for _, (v, _, _) in 成}) > 1:
        成 = 補空格.剩的是原來有的(成, 問行們, 帳)
    if len({v for _, (v, _, _) in 成}) > 1:
        return 拒(f"有兩種讀法，答案不同（{'、'.join((str(v) for _, (v, _, _) in 成))}）：{語.取欄(全, '未定')[0]['原句']}")
    if (又 := next((w for 格 in 補零 if (w := _又一次(格.split('.')[0], 表上, 題))), '')):
        return 拒(f'{又}，本來有沒有、有幾個，沒說')
    選行 = [語.行('選', 代, 們.pop(), f"{('只有這一個做過問的事、' if 代 in 問空 else '後面的句子、' if 代 in 省們 else '')}問句：{題文末句(題)}", 指揮) for 代 in 帳.未定 if len((們 := {選[代] for 選, _ in 成})) == 1]
    選行 += [語.行('填', f'{格}@t0', '0', '題目沒說本來有，當作 0', '', 指揮) for 格 in 補零]
    選行 += [語.行('選', '當作', 什麼, 依據, 指揮) for 什麼, 依據 in 當作]
    選行 += [語.行('選', 處, 人, f'{帳.提過[人].字} 的 {帳.提過[處].字} 裡的，沒另外說 {帳.提過[人].字} 有幾個，就算他的', 指揮) for 處, 人 in 他的.items()]
    選行 += [語.行('丟', '、'.join((f'{k}＝{v}' for k, v in 選.items())), f'照這樣選{因}', 指揮) for 選, 因 in [*算不出, *((選, r[2] if r[0] is None else '會少過頭') for 選, r in 全成 if (選, r) not in 成)] if 選]
    選行 += [語.行('丟', d['原句'], f"沒讀懂（{d['詞']}），可是跟問的人和東西都沒關係", 指揮) for d in 語.取欄(行們, '不懂')]
    v, 表, _ = 成[0][1]
    return {'判': '答', '答': v, '因': '', '少算': 少算 - {v}, '選': 選行, '表': 表, **({'時點': 語.行('時點', v, '說了上午下午' if 時點[str(表)] else '沒說上午下午')} if str(表) in 時點 else {})}

def 題文末句(題: str) -> str:
    import 題文正規
    return 題文正規.切句(題)[-1]

def 切題(題: str) -> tuple:
    if 接基本行.中文題(題):
        return 接基本行.中文切題(題)
    import 拔問
    import 描述搬到前面
    身們, 述們, 問 = 描述搬到前面.分開(拔問.找問(題.replace('’', "'")), 全搬=True)
    return (身們 + 述們, 問, len(述們))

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
    好 = {}
    for 種 in 全部():
        if not 種.有得問(行們):
            continue
        for 句 in 種.換問句(問句):
            新 = 收描述([句], 用, 行們)[len(行們):]
            if not 語.取欄(新, '不懂') and len((問 := [f for f in 事實們(新) if {'x', '-x'} & set(攤(f))])) == 1 and (拿(問[0][0]) is 種):
                好.setdefault(str([問[0][0], *問[0][3:]]), (句, 新))
    return next(iter(好.values())) if len(好) == 1 else None

def 讀者們() -> list:
    return [*map(_函式, 字表()['讀者們']), *接基本行.部件們()]

def 解(題: str, 用=None) -> dict:
    if not 接基本行.中文題(題):
        import 換成問的單位
        import 那段幾天
        import 沒寫單位
        import 兩個時刻
        import 還剩幾個要做
        題 = 兩個時刻.照題(還剩幾個要做.照題(那段幾天.照題(換成問的單位.一元換分(換成問的單位.寫全(沒寫單位.補(題文正規.去條列(題)))))))
        import 分開說
        題 = _正在做的拿掉(分開說.上半場(題))
        from 概念 import 算機率
        題 = 分開說.幾盤裡的(算機率.一樣容易(分開說.一群裡各幾個(題)))
        題 = 分開說.一袋多重換成多少(分開說.因果排好(分開說.問還在的有幾個(分開說.問的是幾個人(題))))
        import 看前文補問句
        題 = 看前文補問句.照題(題)
        if (少 := 換成問的單位.拿掉換算(題)) != 題 and (果 := 解(少, 用))['判'] == '答':
            return 果
    果 = _解一次(題, 用)
    if 用 is None and 果['判'] != '答' and (not 果.get('題目沒說')) and (果.get('說了算') != '兩邊答得不一樣') and (新 := 接基本行.新開的()):
        with 接基本行.只用本來開的():
            退 = _解一次(題, 用)
        if 退['判'] == '答':
            return {**退, '退回': {'新開的': 新, '沒接上': 果['因'], '路由': 果.get('路由', [])}}
    return 果

def _動了幾個沒說(行們: list, 帳, 問行們: list) -> str:
    from 基本.查 import 用處的字
    沒說 = {d['代號']: _字和位(d['原字'])[0] for d in 語.取欄(行們, '空') if d['缺'] == '數' and d['原字'] and (_字和位(d['原字'])[0].lower() in 用處的字('沒說幾個'))}
    格們 = lambda f: set(_帳格(_換(f, 帳.填)))
    問的 = set().union(*map(格們, 事實們(問行們)), set())
    問動 = [_換(g, 帳.填) for g in 事實們(問行們) if 拿(g[0]).搬東西]
    return next((f'動了 {沒說[x]}，幾個沒說' for f in 事實們(行們) if 拿(f[0]).搬東西 and f not in 事實們(問行們) for x in map(str, 攤(f)) if x in 沒說 and 格們(f) & 問的 and (not any((g[0] == f[0] and g[3:6] == _換(f, 帳.填)[3:6] for g in 問動)))), '')

def _解一次(題: str, 用=None) -> dict:
    if not 接基本行.中文題(題):
        from 基本 import 挑
        好認, 回 = 挑.好認的名字(題)
        if 回:
            換回 = lambda x: re.sub(f"\\b(?:{'|'.join(回)})\\b", lambda m: 回[m[0]], x) if isinstance(x, str) else [換回(y) for y in x] if isinstance(x, list) else {k: 換回(v) for k, v in x.items()} if isinstance(x, dict) else x
            return 換回(解(好認, 用))
    錯們.clear()
    路由們.clear()
    補讀們.clear()
    import 拔問
    from 概念 import 傳行
    題, 幾位 = 拔問.拿掉吩咐(題)
    if 接基本行.中文題(題):
        from 常識 import 中文數
        題 = 中文數.一個一個數(題)
    try:
        with 傳行.這一題() as 帳:
            果 = _解(題, 用 if 用 is not None else 接基本行.中文部件們() if 接基本行.中文題(題) else 讀者們())
        if 帳.停:
            return {**果, '判': '拒', '答': None, '因': f'超時：一題傳超過 {傳行.一題最多} 行', '選': [], '表': '', '出錯': [], '最後幾行': list(帳.最後)}
        if 果['判'] == '答' and (沒用 := _補讀的數沒用到(題, 果['答'], 用)):
            果 = 擋下.擋(果, f'{沒用}，讀懂了可是沒有算進去')
        果 = _照要答(題, 果)
        if 幾位 is not None and 果['判'] == '答' and ((F(str(果['答'])) * 10 ** 幾位).denominator != 1):
            果 = 擋下.擋(果, f'要取到小數第 {幾位} 位，還不會')
        if 果['判'] == '答' and (漏 := _共用擋法(題, 果)):
            果 = 擋下.擋(果, f'出口檢查：{漏}')
    except Exception as e:
        _記錯(e, 題)
        果 = {'行們': [], '問行們': []}
    import 是誰的
    from 概念 import 整題零件
    開, 只 = 整題零件.開著的()
    if 用 is None and 開:
        旁 = 整題零件.答(題, 只, 回字條)
        if 旁['答'] is not None and (not 接基本行.中文題(題)) and any((re.fullmatch('x/\\d+|裝滿幾組', d['要']) for d in 語.取欄(接基本行.基本行(切題(題)[1]), '要'))):
            旁 = {**旁, '答': (值 := _換成要的(題, 旁['答'])[0]) and str(值)}
        果 = {**果, '旁答': 旁}
        if 開 == '交' and 旁.get('題目沒說') and (果['判'] != '答') and (not 果.get('說了算')):
            果 = {**果, '因': 旁['題目沒說'], '說了算': 旁['題目沒說'], '題目沒說': True}
        elif 開 == '交' and 旁.get('題目沒說') and (果['判'] == '答'):
            果 = {**擋下.擋(果, 旁['題目沒說']), '說了算': 旁['題目沒說'], '題目沒說': True}
        if 開 == '交' and 旁['答'] is not None and (not 錯們):
            全 = set(切題(題)[0]) if '集合帳' in 旁['誰'] else None
            漏 = 果.get('說了算') or (果['因'] if 果['判'] != '答' and 是誰的.看帳也是猜(果['因']) else '') or next((果['因'] for x in 果.get('少算') or () if 果['判'] != '答' and 答案整理.一樣(x, 旁['答'])), '') or _共用擋法(題, {**果, '判': '答', '答': 旁['答'], '行們': 旁['行們'], '問行們': []}, 全) if 果['判'] != '答' else ''
            if 漏:
                果 = {**果, '因': 果['因'] or f'出口檢查：{漏}'}
            elif 果['判'] != '答':
                果 = {**果, '判': '答', '答': 旁['答'], '因': '整題零件：' + '、'.join(旁['誰']), '行們': list(dict.fromkeys(旁['行們'])), '問行們': [], '選': [], '表': '', '說了算': '', '別支沒懂的': 果['行們']}
            elif 果.get('不看時候') and 答案整理.漏看時候(果, 旁):
                pass
            elif not 答案整理.一樣(果['答'], 旁['答']) and (多 := _誰讀得多(題, 果, 旁, 只)):
                果 = {**果, '兩邊': f"{果['答']}、{旁['答']}：聽{('整題零件' if 多 == '乙' else '前面')}的", **({'答': 旁['答'], '因': '整題零件：' + '、'.join(旁['誰']), '行們': list(dict.fromkeys(旁['行們'])), '問行們': [], '選': [], '表': '', '說了算': '', '別支沒懂的': 果['行們']} if 多 == '乙' else {})}
            elif not 答案整理.一樣(果['答'], 旁['答']):
                果 = {**擋下.擋(果, f"兩邊答得不一樣：{果['答']}、{旁['答']}"), '說了算': '兩邊答得不一樣'}
    if 果.get('判') == '答' and (點 := 果.get('時點')):
        import 事實_時間點
        果 = {**果, '答': 事實_時間點.寫成幾點(果['答'], 語.拆(點)[1]['說了沒'] == '說了上午下午')}
    錯 = list(dict.fromkeys(錯們))
    return {**果, '路由': list(路由們), '出錯': 錯, **({'判': '拒', '答': None, '因': f'程式出錯：{錯[0]}', '選': [], '表': ''} if 錯 else {})}

def _誰讀得多(題: str, 果: dict, 旁: dict, 只) -> str:
    if 接基本行.中文題(題):
        return ''
    import 讀得多
    from 概念 import 整題零件
    留 = (list(路由們), list(錯們), list(補讀們))
    字 = lambda x: None if x is None else str(x)
    甲 = {'答': 字(果['答']), '表': '\n'.join([*果['行們'], *果['問行們'], str(果['表'])]), '丟': [段[1] for x in 果.get('選') or () if (段 := str(x).split('｜'))[0] == '丟' and len(段) > 2 and 段[2].startswith('沒讀懂')]}
    try:
        return 讀得多.誰讀得多(題, 甲, {'答': 字(旁['答'])}, lambda q: 字(解(q, 用=讀者們())['答']), lambda q: 字(整題零件.答(q, 只, 回字條)['答']))
    finally:
        路由們[:], 錯們[:], 補讀們[:] = 留

def 回字條(條: dict, 用表=None) -> tuple:
    if 條['線索'] != '有幾個':
        return (None, f"不知道誰會答「{條['線索']}」")
    from 概念 import 整題零件, 行成事實
    留 = (list(路由們), list(錯們), list(補讀們))
    果, 旁 = (解(條['問什麼'], 用=[行成事實.讀]), 整題零件.答(條['問什麼']))
    路由們[:], 錯們[:], 補讀們[:] = 留
    們 = {str(F(str(x))) for x in (果['答'], 旁['答']) if x is not None}
    if len(們) > 1:
        return (None, f"兩邊數得不一樣：{'、'.join(sorted(們))}")
    return (們.pop(), '') if 們 else (None, 果['因'] or 旁['因'])

def _共用擋法(題: str, 果: dict, 算過=None) -> str:
    import 出口檢查
    import 寫了沒讀進去
    import 寫明沒照算
    return (出口檢查.問句沒用到_照基本行(*切題(題)[:2]) if 接基本行.中文題(題) else 出口檢查.問句沒用到(題, '', _記成進出的句(題, [*果['行們'], *果['問行們']]) if 算過 is None else 算過)) or 寫了沒讀進去.問的地方沒說過(題, 切題(題)[1], '', 果) or 寫明沒照算.新版不會換說法(題, '到' in 果) or 寫了沒讀進去.原本答成後來的(題, 切題(題)[1], '', 果) or 寫了沒讀進去.還沒到卻先算了(題, 切題(題)[1], '', 果)

def _補讀的數沒用到(題: str, 答, 用) -> str:
    from 概念 import 傳行
    路 = list(路由們)
    for 句 in dict.fromkeys(補讀們):
        for m in re.finditer('\\d+', 句) if 句 in 題 else ():

            def 改成(n) -> dict:
                with 傳行.這一題():
                    return _解(題.replace(句, 句[:m.start()] + str(n) + 句[m.end():], 1), 用 if 用 is not None else 讀者們())
            if all(((新 := 改成(n))['判'] == '答' and F(str(新['答'])) == F(str(答)) for n in (int(m[0]) + 1, int(m[0]) * 2 + 3))):
                路由們[:] = 路
                return m[0]
    路由們[:] = 路
    return ''

def _照要答(題: str, 果: dict) -> dict:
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
    帳 = 指揮帳(行們)
    物們 = lambda f: {o for _, o in _帳格(_換(f, 帳.填))}
    問物 = {o for f in 帳.事實 if {'x', '-x'} & set(攤(f)) and 拿(f[0]).說有多少 for o in 物們(f)}
    是那種 = lambda 物: any((物 == q or ({物, q} <= {*帳.提過} and 是誰的.小類(帳.提過[物].字, 帳.提過[q].字)) or 是誰的.算在裡面(物, q, 帳.提過) for q in 問物))
    幾句 = {int(re.match('S(\\d+)', f[1])[1]) for f in 帳.事實 if 拿(f[0]).搬東西 and any(map(是那種, 物們(f)))}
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
    if (拆 := 只算幾邊.拆問(描述, 問句)) and (not 搬來):
        return _幾邊(題, 用, *拆)
    from 概念 import 假設
    try:
        換 = {} if 接基本行.中文題(題) else 假設.換掉那件(描述, 搬來)
    except 假設.換不了 as e:
        return {'判': '拒', '答': None, '因': str(e), '行們': [], '問行們': [], '選': [], '表': ''}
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
    if not (點 := 到哪.指((問 := 題文末句(題.replace('’', "'"))))):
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
    return 果 if 點.名 in 字表()['哪天的字'] else None
排過 = '說的不是一開始，排到'

def _收排好(描述: list, 用: list, 搬來: int=0, 問一開始=True, 照寫的=False) -> tuple:
    if 照寫的:
        return (收描述(描述, 用, 搬來=搬來), '')
    import 到哪
    行們 = 收描述(描述, 用, 搬來=搬來)
    帳 = 指揮帳(行們)
    排, 因 = 到哪.排時候(描述, 看(帳, _源們(行們)), [_換(f, 帳.填) for f in 事實們(行們)], 問一開始, 搬來)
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
    果 = {'判': '拒', '答': None, '因': '', '行們': [], '問行們': [], '選': [], '表': '', **({} if 到 is None else {'到': 到})}
    if any((s.endswith(('?', '？')) for s in 描述)) or not 問句.endswith(('?', '？')):
        return {**果, '因': '要剛好一個問句，放在最後'}
    描述, 以後們 = _還沒到的先放著(描述, 問句)
    新行, 因 = _收排好(描述, 用, 搬來, 問一開始 or 到 is not None, 照寫的)
    果['行們'] = [*丟們, *以後們, *新行]
    if 因:
        return {**果, '因': 因}
    if (壞 := _要緊的不懂(果['行們'], [])):
        沒說 = all((d['詞'].startswith(_沒說) for d in 語.取欄(果['行們'], '不懂')))
        return {**果, '因': f"描述沒讀懂（{壞['詞']}）：{壞['原句']}", **({'說了算': 壞['詞'], '題目沒說': True} if 沒說 else {})}
    for 支 in 字表()['看問句決定問哪本帳的'] if 到 is None else ():
        if (出 := _叫問帳的(支, 題, 描述, 問句, 果, 用)) is not None:
            return {**果, **出}
    出 = _答(題, 描述, 問句, 果, 用)
    if 到 is None and (not 照寫的) and (not 問一開始) and any((x.startswith('(源') and ' 起初 ' in x for x in 出['問行們'])) and (_收排好(描述, 用, 搬來) != (新行, 因)):
        return _解句們(題, 描述, 問句, 搬來, 用, 丟們, None, True)
    if 出['判'] != '答' and 到 is None and (not 出.get('說了算')) and ((兩樣 := _叫問帳的('問兩樣', 題, 描述, 問句, 果, 用)) is not None):
        出 = {**果, **兩樣}
    if 照寫的:
        return 出
    if 到 is None and 出['判'] == '答' and any((排過 in x for x in 新行)):
        import 到哪
        末 = max((int(f[2][1:]) for f in 事實們(新行)))
        平們 = [_解句們(題, 描述, 問句, 搬來, 用, 丟們, 看, 問一開始, True) for 看 in (None, 到哪.看到(末, frozenset(range(1, 末 + 1))))]
        出 = {**出, '看了時候': '先後', '不看時候': [平['答'] for 平 in 平們 if 平['判'] == '答'] or None}
    return 出

def _叫問帳的(支: str, 題: str, 描述: list, 問句: str, 果: dict, 用: list):
    from 概念 import 字條
    查過 = []

    def 回(條, 用表):
        句, 表 = (條['問什麼'], 果['行們'] if 用表 is None else 用表)
        if 條['線索'] == '原來那句':
            r = _答(題, 描述, 句, {**果, '行們': 表}, 用)
        else:
            新, 問, 換問 = (收描述([句], 用, 表)[len(表):], 句[:-1] + '?', 條['線索'] == '換問這句')
            空 = {'判': '拒', '答': None, '因': '', '行們': 表, '問行們': [], '選': [], '表': ''} if 換問 else {**果, '行們': 表}
            r = _問(' '.join([*描述, 問]) if 換問 else 題, 問, 句, 空, 新) if 新 else {'判': '拒', '因': '沒有一支讀得懂' if 換問 else '問不出來'}
        查過.append(r)
        return (str(r['答']), '') if r['判'] == '答' else (None, r['因'])
    try:
        出 = 字條.收發(lambda 回條們: __import__(支).答(描述, 問句, 果['行們'], 回條們), 回)[0]
    except ValueError as e:
        if '張字條' not in str(e):
            raise
        return {'因': f'{支}：{e}'}
    if 出 and 出.pop('附上問的', False):
        出 = {**出, '表': '\n'.join((r['表'] for r in 查過)), '問行們': [*出['問行們'], *(x for r in 查過 for x in r['問行們'])]}
    return 出
_沒寫什麼 = re.compile('How many (?:(?:are|were) there )?(?P<尾>in total|in all|altogether)\\?')

def _補問什麼(問句: str, 行們: list) -> str:
    if not (m := _沒寫什麼.fullmatch(問句.strip())):
        return 問句
    物們 = {w.lower() for 源 in _源們(行們).values() for 格, _, w in _文們(源) if 格 == '物'}
    return f"How many {物們.pop()} are there {m['尾']}?" if len(物們) == 1 and (not 語.取欄(行們, '不懂')) else 問句

def _答(題: str, 描述: list, 問句: str, 果: dict, 用: list) -> dict:
    if 果.get('到') is None and (均 := _叫問帳的('問平均', 題, 描述, 問句, 果, 用)) is not None:
        return {**果, **均}
    import 問句換說法
    from 概念 import 交棒
    try:
        原問, 問句 = (問句, 交棒.那幾樣(交棒.那幾次(交棒.那幾個(問句, 描述), 描述), 描述))
    except 分不清 as e:
        return {**果, '因': str(e)}
    吃了 = [語.行('丟', 原問, f'換成 {問句}（說的就是前面那幾個）', 指揮)] if 問句 != 原問 else []
    if (全 := _補問什麼(問句, 果['行們'])) != 問句:
        吃了.append(語.行('丟', 問句, f'換成 {全}（前面只說過這一種東西）', 指揮))
        問句 = 全
    空句 = 問句轉換(問句, ' '.join(描述))
    if 空句 and (not 接基本行.中文題(題)) and (沒走 := next(iter(問句換說法._沒走的(空句, 描述)), None)):
        吃了.append(語.行('丟', 空句, f'換成 {沒走[0]}（{沒走[1]}）', 指揮))
        空句 = 沒走[0]
    問行們 = 收描述([空句], 用, 果['行們'])[len(果['行們']):] if 空句 else []
    if (都認 := [d for d in 語.取欄(問行們, '不懂') if d['詞'] == 兩支都認]):
        果們 = [r for 讀 in 用 if not 語.取欄((新 := 收描述([空句], [讀], 果['行們'])[len(果['行們']):]), '不懂') and 事實們(新) for r in [_問(題, 問句, 空句, 果, [*新, *吃了])] if r['判'] == '答']
        if 果們 and len({r['答'] for r in 果們}) == 1:
            return 果們[0]
    if 空句 and 語.取欄(問行們, '不懂'):
        for 新句, 為 in 問句換說法.換們(空句, 描述):
            新 = 收描述([新句], 用, 果['行們'])[len(果['行們']):]
            if not 語.取欄(新, '不懂') and 事實們(新):
                空句, 問行們 = (新句, [*新, 語.行('丟', 空句, f'換成 {新句}（{為}）', 指揮)])
                break
    if not 空句 or 都認 or 語.取欄(問行們, '不懂'):
        空句, 問行們 = _各種換問句(問句, 果['行們'], 用) or (空句, 問行們)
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
    人們 = list(dict.fromkeys((f[格] for f in 同)))
    if len(人們) < 2 or any((h not in 帳.提過 for h in 人們)):
        return 問行們
    舊 = lambda x: 語.種類(x) in ('未定', '填') and 語.取欄([x], 語.種類(x))[0]['代號'] == 問[格]
    return [語.行('填', 問[格], '+'.join(人們), '問合計，沒說是誰做的', ' '.join(人們), 指揮) if 舊(x) else x for x in 問行們]

def _全部加起來(行們: list, 問行們: list) -> list:
    帳 = 指揮帳([*行們, *問行們])
    if '合計' in 帳.問法 and len((問 := 事實們(問行們))) == 1 and 拿(問[0][0]).搬東西:
        return _做過的都算(帳, 行們, 問行們)
    if '合計' not in 帳.問法 or len((問 := [f for f in 事實們(問行們) if f[0] == '量'])) != 1:
        return 問行們
    空 = next((d for d in 語.取欄(問行們, '空') if d['代號'] == 問[0][3] and (not d['原字'])), None)
    if not 空 or '剩下' in 帳.問法:
        return 問行們
    載 = 補空格.載著的地方(行們, 帳, 問[0][4])
    有 = lambda h: h in 載 or 問[0][4] in {o for o, _ in 帳.有的(h, 問[0][1])}
    候 = 帳.未定.get(空['代號'], [])
    if not 候:
        候 = [h for h in 帳.提過 if 有(h)]
        候 = 候 if 帳.填.get(空['代號']) in 候 else []
    if len(候) < 2 or any(('+' in h or h not in 帳.提過 or (not 有(h)) for h in 候)):
        return 問行們
    舊 = lambda x: 語.種類(x) in ('未定', '填') and 語.取欄([x], 語.種類(x))[0]['代號'] == 空['代號']
    return [語.行('填', 空['代號'], '+'.join(候), '問合計，沒說是誰的', ' '.join(候), 指揮) if 舊(x) else x for x in 問行們]

def _問(題: str, 問句: str, 空句: str, 果: dict, 問行們: list) -> dict:
    果 = {**果, '問行們': _全部加起來(果['行們'], [_問法行(問句), *問行們])}
    if (壞 := 語.取欄(果['問行們'], '不懂')):
        return {**果, '因': f"問的那句沒讀懂（{壞[0]['詞']}）：{空句}"}
    for 源 in _源們(問行們).values():
        位 = {格: p for 格, p, _ in _文們(源)}
        if (漏 := ('物' in 位 and '值' in 位 and {*空句[位['值']:位['物']].lower().split()} & {*字表()['名字裡不能丟的字']})):
            return {**果, '因': f'問的那句沒讀懂（{min(漏)}）：{空句}'}
    if (壞 := _要緊的不懂(果['行們'], 果['問行們'])):
        return {**果, '因': f"描述有一句沒讀懂，講的正是問的人或東西：{壞['原句']}"}
    try:
        return {**果, **查(果['行們'], 果['問行們'], 題, 果.get('到'))}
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
