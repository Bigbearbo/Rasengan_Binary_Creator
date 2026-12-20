# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
規則檔名 = '編號實體與標籤數字_主線插槽.jsonl'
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
    規: Dict[str, Any] = {'正則': {}}
    for 行 in 路徑.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        筆 = json.loads(行)
        if 筆.get('類') == '正則':
            規['正則'][筆['鍵']] = re.compile(筆['式'], re.I)
    _快取 = 規
    return 規

def _詞幹(w: str) -> str:
    w = w.strip().lower()
    if len(w) > 3 and w.endswith('es') and (w[-3] in ('s', 'x', 'z', 'h')):
        return w[:-2]
    if len(w) > 2 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _名正規(s: Optional[str]) -> str:
    if not s:
        return ''
    return ' '.join(s.strip().lower().split())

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
    問 = 句們[-1].strip()
    身 = [x.strip() for x in 句們[:-1] if x.strip()]
    if not 身:
        return None
    if len(身) == 2:
        m給 = 正['給兩編號體'].match(身[0])
        m原 = 正['原持有句'].match(身[1])
        m問 = 正['問餘量'].match(問)
        if m給 and m原 and m問 and (not m問.group('ea')) and (not m問.group('eb')):
            o1, o2, o0, oa = (_詞幹(m給.group('o1')), _詞幹(m給.group('o2')), _詞幹(m原.group('o0')), _詞幹(m問.group('oa')))
            if o1 == o2 == o0 == oa:
                return {'型': '雙減餘', '總': m原.group('q0'), '減1': m給.group('q1'), '減2': m給.group('q2')}
        m有 = 正['編號體有量句'].match(身[0])
        m移 = 正['被動移出句'].match(身[1])
        if m有 and m移 and m問:
            問體 = _名正規(m問.group('ea') or m問.group('eb'))
            if 問體 and 問體 != _名正規(m有.group('e1')):
                return None
            if _詞幹(m有.group('o1')) == _詞幹(m移.group('o2')) == _詞幹(m問.group('oa')):
                return {'型': '單減餘', '總': m有.group('q0'), '減': m移.group('q1')}
    if len(身) == 1:
        m單 = 正['編號體單句減'].match(身[0])
        m問 = 正['問餘量'].match(問)
        if m單 and m問:
            問體 = _名正規(m問.group('ea') or m問.group('eb'))
            if 問體 and 問體 != _名正規(m單.group('e1')):
                return None
            if _詞幹(m單.group('o1')) == _詞幹(m單.group('o2')) == _詞幹(m問.group('oa')):
                return {'型': '單減餘', '總': m單.group('q0'), '減': m單.group('q1')}
        m並 = 正['兩編號體並立'].match(身[0])
        m多 = 正['問多多少'].match(問)
        if m並 and m多:
            if _詞幹(m並.group('o1')) != _詞幹(m並.group('o2')) or _詞幹(m並.group('o1')) != _詞幹(m多.group('oa')):
                return None
            對照 = {_名正規(m並.group('e1')): m並.group('q1'), _名正規(m並.group('e2')): m並.group('q2')}
            甲 = _名正規(m多.group('ea'))
            乙 = _名正規(m多.group('eb'))
            if 甲 in 對照 and 乙 in 對照 and (甲 != 乙):
                return {'型': '差值', '甲': 對照[甲], '乙': 對照[乙]}
    return None

def 編體句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    模 = _解析整題(_取原句列(讀者, 規), 規)
    if not 模:
        return '編體句：非編號實體題'
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 編體問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    模 = _解析整題(_取原句列(讀者, 規), 規)
    if not 模:
        return '編體問：非編號實體題'
    _補全數格(讀者, 規)
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()
    簿 = 讀者.簿
    拍 = getattr(讀者, 't', 0)
    簿.事實.clear()
    簿.量名.clear()
    簿.行角色.clear()
    型 = 模['型']
    if 型 == '單減餘':
        總格, 減格, 答格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        簿.量名[總格], 簿.量名[減格], 簿.量名[答格] = (Fraction(模['總']), Fraction(模['減']), None)
        簿.事實.append(('加總', 'S0.1', 拍, 總格, [減格, 答格]))
        簿.行角色['S0.1'] = '實體量守恆：起始量 = 移出量 + 剩餘量'
        簿.問 = 答格
        return None
    if 型 == '雙減餘':
        總格, 減1格, 減2格, 答格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        簿.量名[總格], 簿.量名[減1格], 簿.量名[減2格], 簿.量名[答格] = (Fraction(模['總']), Fraction(模['減1']), Fraction(模['減2']), None)
        簿.事實.append(('加總', 'S0.1', 拍, 總格, [減1格, 減2格, 答格]))
        簿.行角色['S0.1'] = '分發守恆：總量 = 兩編號實體分得量 + 剩餘量'
        簿.問 = 答格
        return None
    if 型 == '差值':
        甲格, 乙格, 答格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        簿.量名[甲格], 簿.量名[乙格], 簿.量名[答格] = (Fraction(模['甲']), Fraction(模['乙']), None)
        簿.事實.append(('加總', 'S0.1', 拍, 甲格, [乙格, 答格]))
        簿.行角色['S0.1'] = '實體差值：甲量 = 乙量 + 差值'
        簿.問 = 答格
        return None
    return '編體問：未匹配'
