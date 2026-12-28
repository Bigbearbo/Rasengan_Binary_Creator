# -*- coding: utf-8 -*-
import json
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads(Path(__file__).with_name('中文數.json').read_text(encoding='utf-8'))
字 = ''.join([*_表['個'], *_表['位'], *_表['段']])

def _整(s):
    if s.replace(',', '').replace('.', '', 1).isdigit():
        return F(s.replace(',', ''))
    總 = 段 = 個 = 0
    for c in s:
        if c in _表['個']:
            個 = _表['個'][c]
        elif c in _表['位']:
            段, 個 = (段 + (個 or 1) * _表['位'][c], 0)
        elif c in _表['段']:
            總, 段, 個 = (總 + (段 + 個) * _表['段'][c], 0, 0)
        else:
            return None
    return F(總 + 段 + 個) if s else None

def _成(s):
    前, 有, 後 = s.partition(_表['幾成'])
    if not 有 or (v := _整(前.strip())) is None or (not 0 < v <= 10):
        return None
    尾 = F(1, 2) if 後 in _表['也是半'][:1] else _整(後) / 10 if 後 else F(0)
    return (v + 尾) / 10

def 幾折(s: str):
    if s == _表['幾折']['對折']:
        return F(1, 2)
    v = F(''.join((str(_表['個'][c]) for c in s))) if s and all((c in _表['個'] for c in s)) else _整(s)
    return None if v is None or not 0 < v < 100 else v / 10 if v < 10 else v / 100

def 是分(s: str) -> bool:
    return _成(s) is not None or '分之' in s or '/' in s or s.endswith('%') or (s in _表['也是半'][1:])

def 值(s: str):
    if s in _表['也是半']:
        return _表['半']
    if (v := _成(s)) is not None:
        return str(v)
    if s in _表['整個字']:
        return str(_表['整個字'][s])
    if s.endswith('%'):
        v = _整(s[:-1])
        return None if v is None else str(v / 100)
    if '分之' in s or '/' in s:
        母, 子 = map(_整, s.split('分之', 1) if '分之' in s else reversed(s.split('/', 1)))
        return str(子 / 母) if 母 and 子 is not None else None
    v = _整(s)
    return None if v is None else str(v)

def _一組說了幾個(行: list, 倍: dict, 個: str):
    代 = {x[1]: x[2] for x in 行 if x[0] == '代' and x[-1] == '認量詞'}
    數 = [x for x in 行 if x[0] == '數']
    有 = {x[1] for x in 行 if x[0] == '類' and x[2] in ('有', '是')}
    主 = [x[3] for x in 行 if x[0] == '角' and x[2] == '主' and (x[1] in 有)]
    受 = [x[3] for x in 行 if x[0] == '角' and x[2] == '受' and (x[1] in 有)]
    if len(數) != 2 or len(主) != 1 or len(受) != 1 or (代.get(主[0]) not in 倍) or (代.get(受[0]) != 個 and (not any((x[0] == '修' and x[1] == 受[0] and (x[2] == 個) and (x[-1] == '量詞') for x in 行)))):
        return None
    一, 幾 = (next((x[1] for x in 數 if x[4] == 號), '') for 號 in (主[0], 受[0]))
    return (代[主[0]], int(幾)) if 一 in ('1', 'each') and 幾.isdigit() else None

def 一個一個數(題: str) -> str:
    if not any((w in 題 for w in _表['一組幾個'])):
        return 題
    import 接基本行
    句們, 問句, _ = 接基本行.中文切題(題)
    新 = _換成一個一個(句們, 問句)
    return 題 if 新 == 句們 else ''.join((s if s[-1] in '。！' else s.rstrip('，,、；') + '。' for s in 新)) + 問句

def _換成一個一個(句們: list, 問句: str) -> list:
    import 接基本行
    倍 = dict(_表['一組幾個'])
    拆 = lambda s: [x.split('｜') for x in 接基本行.基本行(s)]
    問行 = 拆(問句)
    問的 = {x[4] for x in 問行 if x[0] == '數' and x[1] == 'x'}
    量 = {x[2] for x in 問行 if x[0] == '修' and x[1] in 問的 and (x[-1] == '量詞')}
    物 = {x[4] for x in 問行 if x[0] == '詞' and x[1] in 問的}
    if len(量) != 1 or len(物) != 1 or 量 & {*倍}:
        return 句們
    (個,), (東西,), 出 = (量, 物, [])
    for s in 句們[:]:
        if (說 := _一組說了幾個(拆(s), 倍, 個)):
            倍[說[0]] = 說[1]
            句們 = [x for x in 句們 if x is not s]
    for s in 句們:
        行, 換 = (拆(s), [])
        名 = {x[1]: x[4] for x in 行 if x[0] == '詞'}
        組 = {x[1]: x for x in 行 if x[0] == '代' and x[-1] == '認量詞' and (x[2] in 倍)}
        if any((x[0] == '修' and x[-1] == '量詞' and (x[2] in 倍) for x in 行)):
            return 句們
        for 號, 代 in 組.items():
            裝 = next((名.get(x[3]) for x in 行 if x[:3] == ['角', 號, '內']), None)
            數 = [x for x in 行 if x[0] == '數' and x[4] == 號]
            if 裝 not in (東西, None) and 東西 not in 裝:
                continue
            if len(數) != 1 or not 數[0][1].isdigit() or 數[0][5] != '幾個' or any((x[0] == '角' and x[1] == 號 and (x[2] == '主') for x in 行)) or any((x[:3] == ['角', x[1], '主'] and x[3] == 號 for x in 行)):
                return 句們
            起, 迄 = (int(數[0][3]), int(代[4]) + len(代[2]) if 代[4].isdigit() else -1)
            if 迄 <= 起:
                return 句們
            換.append((起, 迄, f'{int(數[0][1]) * 倍[代[2]]} {個}'))
        for 起, 迄, 字 in sorted(換, reverse=True):
            s = s[:起] + 字 + s[迄:]
        出.append(s)
    return 出
