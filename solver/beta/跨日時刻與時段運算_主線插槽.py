# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_快取規則: Optional[Dict[str, Any]] = None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    路徑 = Path(__file__).resolve().with_suffix('.jsonl')
    規: Dict[str, Any] = {'小時分': 60, '全日分': 1440, '半日分': 720, '星期序': {}, '正則': {}}
    for 行 in 路徑.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        項 = json.loads(行)
        類 = 項.get('類')
        if 類 == '常識_時間換算':
            規['小時分'] = int(項.get('小時分', 60))
            規['全日分'] = int(項.get('全日分', 1440))
            規['半日分'] = int(項.get('半日分', 720))
            規['星期序'] = {k.lower(): int(v) for k, v in 項.get('星期序', {}).items()}
        elif 類 == '正則':
            規['正則'][項['鍵']] = re.compile(項['式'])
    _快取規則 = 規
    return 規

def _詞幹(w: str) -> str:
    s = (w or '').lower().strip()
    if len(s) > 2 and s.endswith('s'):
        return s[:-1]
    return s

def _取原句列(讀者: Any, 規: Dict[str, Any]) -> List[str]:
    原文 = (getattr(讀者, '原文', '') or '').strip()
    if 原文:
        句列 = [x.strip() for x in 規['正則']['切句'].split(原文) if x.strip()]
        if len(句列) >= 2:
            return 句列
    return [x.strip() for x in getattr(讀者, '句們', None) or [] if x and x.strip()]

def _登本句數格(簿: Any, i: int, s: str, 規: Dict[str, Any]) -> None:
    數格 = getattr(簿, '數格', None)
    if not isinstance(數格, dict):
        return
    try:
        import 每句出事實 as _M
        項們 = [(x[0], x[2], x[3]) for x in _M._數們(s)]
    except Exception:
        項們 = [(m.start(), Fraction(m.group(0)), m.group(0)) for m in 規['正則']['取數'].finditer(s)]
    for 位, 值, 文 in 項們:
        if any((si == i and sp == 位 for si, sp in 數格)):
            continue
        名 = 簿.新量名('q')
        簿.量名[名] = 值
        數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': '時段'}

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('x')
    簿.量名[名] = None
    return 名

def _清帳(讀者: Any) -> None:
    簿 = 讀者.簿
    簿.事實.clear()
    簿.行角色.clear()
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.clear()

def _正規時(時: int, 標: Optional[str]) -> Optional[int]:
    if not 標:
        return 時 if 0 <= 時 <= 23 else None
    b = 標.lower().replace('.', '')
    if 時 < 1 or 時 > 12:
        return None
    if b.startswith('a'):
        return 0 if 時 == 12 else 時
    if b.startswith('p'):
        return 12 if 時 == 12 else 時 + 12
    return None

def _時分建格(簿: Any, 拍: int, 時24: int, 分: int, 六十格: str, 數號: str) -> str:
    時分 = _新未知(簿)
    序1 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 序1, 拍, 時分, _新常數(簿, Fraction(時24)), 數號, '倍', 六十格))
    簿.行角色[序1] = '時轉分'
    總分 = _新未知(簿)
    序2 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 序2, 拍, 總分, [時分, _新常數(簿, Fraction(分))]))
    簿.行角色[序2] = '時刻總分鐘'
    return 總分

def _解析整題(句們: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句們) < 2:
        return None
    正 = 規['正則']
    全文 = ' '.join(句們)
    if 正['模糊詞'].search(全文):
        return None
    身 = [s for s in 句們[:-1] if not 正['鐘面干擾句'].match(s)]
    if not 身:
        return None
    問 = 句們[-1].strip()
    m段 = 正['時刻段句'].search(身[0])
    if m段 and (正['問小時'].match(問) or 正['問分鐘'].match(問)):
        h1 = _正規時(int(m段.group(1)), m段.group(3))
        m1 = int(m段.group(2))
        h2 = _正規時(int(m段.group(4)), m段.group(6))
        m2 = int(m段.group(5))
        if h1 is not None and h2 is not None and (0 <= m1 < 60) and (0 <= m2 < 60):
            跨日 = (h2, m2) < (h1, m1)
            扣分: Optional[Tuple[Fraction, str]] = None
            if len(身) == 2:
                m休 = 正['休息扣除句'].match(身[1])
                if not m休:
                    return None
                扣分 = (Fraction(m休.group(1)), '時' if m休.group(2).lower().startswith('h') else '分')
            elif len(身) > 2:
                return None
            return {'型': '時刻段', 'h1': h1, 'm1': m1, 'h2': h2, 'm2': m2, '跨日': 跨日, '扣': 扣分, '問單位': '時' if 正['問小時'].match(問) else '分'}
    if len(身) == 2 and (正['問小時'].match(問) or 正['問分鐘'].match(問)):
        m持 = 正['起時持續句'].match(身[0])
        m延 = 正['延遲句'].match(身[1])
        if m持 and m延:
            return {'型': '持續加延遲', '持時': Fraction(m持.group(4)), '持分': Fraction(m持.group(5) or 0), '延值': Fraction(m延.group(1)), '延單位': '時' if m延.group(2).lower().startswith('h') else '分', '問單位': '時' if 正['問小時'].match(問) else '分'}
    if len(身) == 1 and 正['問總量'].match(問):
        m星 = 正['星期每日句'].match(身[0])
        if m星:
            d1 = 規['星期序'].get(m星.group(2).lower())
            d2 = 規['星期序'].get(m星.group(3).lower())
            if d1 and d2 and (d2 >= d1):
                return {'型': '星期每日', '日量': Fraction(m星.group(1)), 'd1': d1, 'd2': d2}
    if len(身) == 2:
        m進 = 正['進水句'].match(身[0])
        m排 = 正['排水句'].match(身[1])
        m槽 = 正['空槽經過問'].match(問)
        if m進 and m排 and m槽:
            if _詞幹(m進.group(2)) == _詞幹(m排.group(2)) == _詞幹(m槽.group(1)):
                if _詞幹(m進.group(3)) == _詞幹(m排.group(3)) == _詞幹(m槽.group(3)):
                    r進, r排 = (Fraction(m進.group(1)), Fraction(m排.group(1)))
                    if r進 >= r排:
                        return {'型': '進排水', '進': r進, '排': r排, '時': Fraction(m槽.group(2))}
    if len(身) == 3 and 正['問總距'].match(問):
        m速1 = 正['兩段速句'].match(身[0])
        m停 = 正['中途停留句'].match(身[1])
        m速2 = 正['兩段速句'].match(身[2])
        if m速1 and m停 and m速2:
            if _詞幹(m速1.group(3)) == _詞幹(m速1.group(5)) and _詞幹(m速2.group(3)) == _詞幹(m速2.group(5)):
                if _詞幹(m速1.group(2)) == _詞幹(m速2.group(2)):
                    return {'型': '兩段停頓', 'v1': Fraction(m速1.group(1)), 't1': Fraction(m速1.group(4)), 'v2': Fraction(m速2.group(1)), 't2': Fraction(m速2.group(4))}
    return None

def 跨時段句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    句們 = _取原句列(讀者, 規)
    if _解析整題(句們, 規) is None:
        return '跨時段句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 跨時段問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = _取原句列(讀者, 規)
    模 = _解析整題(句們, 規)
    if 模 is None:
        return '跨時段問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句們)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    六十格 = _新常數(簿, Fraction(規['小時分']))
    全日格 = _新常數(簿, Fraction(規['全日分']))
    拍 = 0
    型 = 模['型']
    if 型 == '時刻段':
        起分 = _時分建格(簿, 拍, 模['h1'], 模['m1'], 六十格, 數號)
        終分 = _時分建格(簿, 拍, 模['h2'], 模['m2'], 六十格, 數號)
        if 模['跨日']:
            跨終 = _新未知(簿)
            序 = f'S0.{len(簿.事實) + 1}'
            簿.事實.append(('加總', 序, 拍, 跨終, [終分, 全日格]))
            簿.行角色[序] = '跨午夜加全日1440分'
            實終 = 跨終
        else:
            實終 = 終分
        總長分 = _新未知(簿)
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 序, 拍, 實終, [起分, 總長分]))
        簿.行角色[序] = '時段守恆：終 = 起 + 時長'
        淨分 = 總長分
        if 模['扣']:
            扣值, 扣單 = 模['扣']
            if 扣單 == '時':
                扣格 = _新未知(簿)
                序 = f'S0.{len(簿.事實) + 1}'
                簿.事實.append(('比較', 序, 拍, 扣格, _新常數(簿, 扣值), 數號, '倍', 六十格))
                簿.行角色[序] = '休息時轉分'
            else:
                扣格 = _新常數(簿, 扣值)
            淨分 = _新未知(簿)
            序 = f'S0.{len(簿.事實) + 1}'
            簿.事實.append(('加總', 序, 拍, 總長分, [扣格, 淨分]))
            簿.行角色[序] = '有效時長守恆：總長 = 休息 + 淨長'
        if 模['問單位'] == '分':
            簿.問 = 淨分
            return None
        淨時 = _新未知(簿)
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序, 拍, 淨分, 淨時, 數號, '倍', 六十格))
        簿.行角色[序] = '分轉時：分 = 時 × 60'
        簿.問 = 淨時
        return None
    if 型 == '持續加延遲':
        持時分 = _新未知(簿)
        序1 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序1, 拍, 持時分, _新常數(簿, 模['持時']), 數號, '倍', 六十格))
        簿.行角色[序1] = '持續時轉分'
        if 模['延單位'] == '時':
            延分 = _新未知(簿)
            序2 = f'S0.{len(簿.事實) + 1}'
            簿.事實.append(('比較', 序2, 拍, 延分, _新常數(簿, 模['延值']), 數號, '倍', 六十格))
            簿.行角色[序2] = '延遲時轉分'
        else:
            延分 = _新常數(簿, 模['延值'])
        總分 = _新未知(簿)
        序3 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 序3, 拍, 總分, [持時分, _新常數(簿, 模['持分']), 延分]))
        簿.行角色[序3] = '總耗時 = 持續 + 延遲'
        if 模['問單位'] == '分':
            簿.問 = 總分
            return None
        總時 = _新未知(簿)
        序4 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序4, 拍, 總分, 總時, 數號, '倍', 六十格))
        簿.行角色[序4] = '分轉時'
        簿.問 = 總時
        return None
    if 型 == '星期每日':
        端加一 = _新未知(簿)
        序1 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 序1, 拍, 端加一, [_新常數(簿, Fraction(模['d2'])), _新常數(簿, Fraction(1))]))
        簿.行角色[序1] = '含頭尾計日'
        天數 = _新未知(簿)
        序2 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 序2, 拍, 端加一, [_新常數(簿, Fraction(模['d1'])), 天數]))
        簿.行角色[序2] = '星期天數守恆'
        總量 = _新未知(簿)
        序3 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序3, 拍, 總量, 天數, 數號, '倍', _新常數(簿, 模['日量'])))
        簿.行角色[序3] = '總量 = 天數 × 每日量'
        簿.問 = 總量
        return None
    if 型 == '進排水':
        時格 = _新常數(簿, 模['時'])
        入量 = _新未知(簿)
        序1 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序1, 拍, 入量, _新常數(簿, 模['進']), 數號, '倍', 時格))
        簿.行角色[序1] = '進水總量'
        出量 = _新未知(簿)
        序2 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序2, 拍, 出量, _新常數(簿, 模['排']), 數號, '倍', 時格))
        簿.行角色[序2] = '排水總量'
        存量 = _新未知(簿)
        序3 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 序3, 拍, 入量, [出量, 存量]))
        簿.行角色[序3] = '水槽淨存量守恆：進 = 出 + 存'
        簿.問 = 存量
        return None
    if 型 == '兩段停頓':
        段1 = _新未知(簿)
        序1 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序1, 拍, 段1, _新常數(簿, 模['v1']), 數號, '倍', _新常數(簿, 模['t1'])))
        簿.行角色[序1] = '第一段距離'
        段2 = _新未知(簿)
        序2 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序2, 拍, 段2, _新常數(簿, 模['v2']), 數號, '倍', _新常數(簿, 模['t2'])))
        簿.行角色[序2] = '第二段距離'
        總距 = _新未知(簿)
        序3 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 序3, 拍, 總距, [段1, 段2]))
        簿.行角色[序3] = '總距離守恆（停頓距離為零）'
        簿.問 = 總距
        return None
    return '跨時段問：未支援子型'
