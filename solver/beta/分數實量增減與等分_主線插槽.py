# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
規則檔名 = '分數實量增減與等分_主線插槽.jsonl'
_快取: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    起 = Path(__file__).resolve().parent
    for 候 in (起 / 檔名, Path.cwd() / 檔名):
        if 候.is_file():
            return 候
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取
    if _快取 is not None:
        return _快取
    路徑 = _找檔案(規則檔名)
    if 路徑 is None:
        raise FileNotFoundError(規則檔名)
    規: Dict[str, Any] = {'詞數表': {}, '不規則複數': {}, '單位正規化': {}, '單位換算倍數': {}, '正則': {}, '量名': {}}
    for 行 in 路徑.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        筆 = json.loads(行)
        類 = 筆.get('類')
        if 類 in ('詞數表', '不規則複數', '單位正規化', '單位換算倍數'):
            規[類] = 筆.get('表', {})
        elif 類 == '正則':
            規['正則'][筆['鍵']] = re.compile(筆['式'], re.I)
        elif 類 == '量名':
            規['量名'] = 筆
    _快取 = 規
    return 規

def _詞幹(w: str, 規: Dict[str, Any]) -> str:
    w = w.strip().lower()
    if w in 規['不規則複數']:
        return 規['不規則複數'][w]
    if len(w) > 3 and w.endswith('es') and (w[-3] in ('s', 'x', 'z', 'h')):
        return w[:-2]
    if len(w) > 2 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _轉數詞(t: str, 規: Dict[str, Any]) -> Optional[str]:
    k = t.strip().lower()
    if k in 規['詞數表']:
        return 規['詞數表'][k]
    if k.isdigit():
        return k
    return None

def _取原句列(讀者: Any, 規: Dict[str, Any]) -> List[str]:
    原文 = (getattr(讀者, '原文', '') or '').strip()
    if 原文:
        return [x.strip() for x in 規['正則']['切句'].split(原文) if x.strip()]
    return [x.strip() for x in getattr(讀者, '句們', None) or [] if x.strip()]

def _補全數格(讀者: Any, 規: Dict[str, Any]) -> None:
    數格 = getattr(讀者.簿, '數格', None)
    if not isinstance(數格, dict):
        return
    句們 = list(getattr(讀者, '句們', None) or [])
    for k in [k for k in list(數格.keys()) if isinstance(k, tuple) and len(k) >= 2 and (k[0] >= 0)]:
        del 數格[k]
    for i, 句 in enumerate(句們[:-1]):
        _登本句數格(讀者.簿, i, 句, 規)

def _登本句數格(簿: Any, i: int, s: str, 規: Dict[str, Any]) -> None:
    數格 = getattr(簿, '數格', None)
    if not isinstance(數格, dict):
        return
    try:
        import 每句出事實 as _M
        _項們 = [(x[0], x[3]) for x in _M._數們(s)]
    except Exception:
        _項們 = [(m.start(), m.group(0)) for m in 規['正則']['取數'].finditer(s)]
    for 位, 文 in _項們:
        鍵 = (i, 位)
        if 鍵 not in 數格:
            數格[鍵] = {'角色': '量', '值': 文}

def _解析整題(句們: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句們) < 2:
        return None
    正 = 規['正則']
    正單 = 規['單位正規化']
    問 = 句們[-1].strip()
    身 = [x.strip() for x in 句們[:-1] if x.strip()]
    if not 身:
        return None
    if len(身) == 1:
        m = 正['單句增減'].match(身[0])
        if m and 正['餘量問'].match(問):
            u1 = 正單.get(m.group('u1').lower(), _詞幹(m.group('u1'), 規))
            u2 = 正單.get(m.group('u2').lower(), _詞幹(m.group('u2'), 規))
            if u1 != u2:
                return None
            return {'型': '增減', 'w1': m.group('w1'), 'f1': m.group('f1'), 'w2': m.group('w2'), 'f2': m.group('f2')}
        m等 = 正['分數等分句'].match(身[0])
        m問 = 正['每份問'].match(問)
        if m等 and m問:
            組幹 = _詞幹(m等.group('g1'), 規)
            問人 = m問.group('wh')
            if 問人 and _詞幹(問人, 規) != 組幹:
                return None
            u1 = 正單.get(m等.group('u1').lower(), _詞幹(m等.group('u1'), 規))
            問單原 = m問.group('ua')
            問單 = 正單.get(問單原.lower(), _詞幹(問單原, 規)) if 問單原 else None
            倍 = 規['單位換算倍數'].get(f'{u1}->{問單}') if 問單 and 問單 != u1 else None
            return {'型': '等分', 'w1': m等.group('w1'), 'f1': m等.group('f1'), 'n': m等.group('n1'), '換算倍': 倍}
        m切 = 正['長物切分句'].match(身[0])
        if m切 and m問:
            u1 = 正單.get(m切.group('u1').lower(), _詞幹(m切.group('u1'), 規))
            問單原 = m問.group('ua')
            問單 = 正單.get(問單原.lower(), _詞幹(問單原, 規)) if 問單原 else None
            倍 = 規['單位換算倍數'].get(f'{u1}->{問單}') if 問單 and 問單 != u1 else None
            return {'型': '等分', 'w1': m切.group('w1'), 'f1': m切.group('f1'), 'n': m切.group('n1'), '換算倍': 倍}
    if len(身) == 2:
        m1 = 正['首句有量'].match(身[0])
        m2 = 正['次句消耗'].match(身[1])
        if m1 and m2 and 正['餘量問'].match(問):
            u1 = 正單.get(m1.group('u1').lower(), _詞幹(m1.group('u1'), 規))
            u2 = 正單.get(m2.group('u2').lower(), _詞幹(m2.group('u2'), 規))
            if u1 != u2:
                return None
            return {'型': '增減', 'w1': m1.group('w1'), 'f1': m1.group('f1'), 'w2': m2.group('w2'), 'f2': m2.group('f2')}
        m整 = 正['整物等分句'].match(身[0])
        m佔 = 正['整物佔比問'].match(問)
        if m整 and m佔:
            if _詞幹(m整.group('o1'), 規) != _詞幹(m佔.group('o1'), 規):
                return None
            m轉 = 正['一人轉分句'].match(身[1])
            if m轉 and m佔.group('to'):
                if _詞幹(m轉.group('to'), 規) != _詞幹(m佔.group('to'), 規):
                    return None
                return {'型': '整物單轉', 'n': m整.group('n1'), 'f': m轉.group('f1')}
            m吃 = 正['每人吃份句'].match(身[1])
            if m吃 and (not m佔.group('to')):
                a = _轉數詞(m吃.group('a'), 規)
                b = _轉數詞(m吃.group('b'), 規)
                if a and b:
                    return {'型': '整物全吃', 'n': m整.group('n1'), 'a': a, 'b': b}
    return None

def _建實量格(簿: Any, 拍: int, w: Optional[str], f: str, 行碼: str) -> str:
    if not w:
        格 = 簿.新量名('q')
        簿.量名[格] = Fraction(f)
        return 格
    整格 = 簿.新量名('q')
    簿.量名[整格] = Fraction(w)
    分格 = 簿.新量名('q')
    簿.量名[分格] = Fraction(f)
    合格 = 簿.新量名('q')
    簿.量名[合格] = None
    簿.事實.append(('加總', 行碼, 拍, 合格, [整格, 分格]))
    簿.行角色[行碼] = '帶分數合成：實量 = 整數部 + 分數部'
    return 合格

def 分實句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    模 = _解析整題(_取原句列(讀者, 規), 規)
    if not 模:
        return '分實句：非分數實量增減或等分題'
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 分實問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    模 = _解析整題(_取原句列(讀者, 規), 規)
    if not 模:
        return '分實問：非分數實量增減或等分題'
    _補全數格(讀者, 規)
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()
    簿 = 讀者.簿
    拍 = getattr(讀者, 't', 0)
    簿.事實.clear()
    簿.量名.clear()
    簿.行角色.clear()
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    型 = 模['型']
    if 型 == '增減':
        起格 = _建實量格(簿, 拍, 模['w1'], 模['f1'], 'S0.1')
        減格 = _建實量格(簿, 拍, 模['w2'], 模['f2'], 'S0.2')
        答格 = 簿.新量名('q')
        簿.量名[答格] = None
        簿.事實.append(('加總', 'S0.3', 拍, 起格, [減格, 答格]))
        簿.行角色['S0.3'] = '實量守恆：起始實量 = 消耗實量 + 剩餘實量'
        簿.問 = 答格
        return None
    if 型 == '等分':
        起格 = _建實量格(簿, 拍, 模['w1'], 模['f1'], 'S0.1')
        份數格 = 簿.新量名('q')
        簿.量名[份數格] = Fraction(模['n'])
        每份格 = 簿.新量名('q')
        簿.量名[每份格] = None
        簿.事實.append(('比較', 'S0.2', 拍, 起格, 每份格, 數號, '倍', 份數格))
        簿.行角色['S0.2'] = '等分關係：總實量 = 每份實量 × 份數'
        if 模['換算倍']:
            倍格 = 簿.新量名('q')
            簿.量名[倍格] = Fraction(模['換算倍'])
            換格 = 簿.新量名('q')
            簿.量名[換格] = None
            簿.事實.append(('比較', 'S0.3', 拍, 換格, 每份格, 數號, '倍', 倍格))
            簿.行角色['S0.3'] = '單位換算：目標單位量 = 原單位量 × 換算倍數'
            簿.問 = 換格
        else:
            簿.問 = 每份格
        return None
    if 型 == '整物單轉':
        全格 = 簿.新量名('q')
        簿.量名[全格] = Fraction(1)
        人數格 = 簿.新量名('q')
        簿.量名[人數格] = Fraction(模['n'])
        每份格 = 簿.新量名('q')
        簿.量名[每份格] = None
        轉率格 = 簿.新量名('q')
        簿.量名[轉率格] = Fraction(模['f'])
        答格 = 簿.新量名('q')
        簿.量名[答格] = None
        簿.事實.append(('比較', 'S0.1', 拍, 全格, 每份格, 數號, '倍', 人數格))
        簿.行角色['S0.1'] = '整體等分：1 = 每人份額 × 人數'
        簿.事實.append(('比較', 'S0.2', 拍, 答格, 每份格, 數號, '倍', 轉率格))
        簿.行角色['S0.2'] = '單人轉分：受贈佔比 = 每人份額 × 轉出比例'
        簿.問 = 答格
        return None
    if 型 == '整物全吃':
        全格 = 簿.新量名('q')
        簿.量名[全格] = Fraction(1)
        人數格 = 簿.新量名('q')
        簿.量名[人數格] = Fraction(模['n'])
        每份格 = 簿.新量名('q')
        簿.量名[每份格] = None
        分子格 = 簿.新量名('q')
        簿.量名[分子格] = Fraction(模['a'])
        分母格 = 簿.新量名('q')
        簿.量名[分母格] = Fraction(模['b'])
        單吃格 = 簿.新量名('q')
        簿.量名[單吃格] = None
        中格 = 簿.新量名('q')
        簿.量名[中格] = None
        總吃格 = 簿.新量名('q')
        簿.量名[總吃格] = None
        簿.事實.append(('比較', 'S0.1', 拍, 全格, 每份格, 數號, '倍', 人數格))
        簿.行角色['S0.1'] = '整體等分：1 = 每人份額 × 人數'
        簿.事實.append(('比較', 'S0.2', 拍, 每份格, 中格, 數號, '倍', 分母格))
        簿.行角色['S0.2'] = '子份切分：每人份額 = 單子份 × 子份數'
        簿.事實.append(('比較', 'S0.3', 拍, 單吃格, 中格, 數號, '倍', 分子格))
        簿.行角色['S0.3'] = '每人消耗：每人吃量 = 單子份 × 消耗份數'
        簿.事實.append(('比較', 'S0.4', 拍, 總吃格, 單吃格, 數號, '倍', 人數格))
        簿.行角色['S0.4'] = '全體總吃：總吃佔比 = 每人吃量 × 人數'
        簿.問 = 總吃格
        return None
    return '分實問：未匹配'
