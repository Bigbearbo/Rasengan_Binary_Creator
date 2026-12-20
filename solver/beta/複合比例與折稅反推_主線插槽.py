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
    規: Dict[str, Any] = {'正則': {}}
    for 行 in 路徑.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        項 = json.loads(行)
        if 項.get('類') == '正則':
            規['正則'][項['鍵']] = re.compile(項['式'])
    _快取規則 = 規
    return 規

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
        數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': '複比'}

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

def _步變(簿: Any, 拍: int, 基準: str, 百分值: Fraction, 方向: str, 百格: str, 數號: str) -> Tuple[str, str]:
    率格 = _新常數(簿, 百分值)
    比格 = _新未知(簿)
    序1 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 序1, 拍, 率格, 比格, 數號, '倍', 百格))
    簿.行角色[序1] = '百分比轉比率'
    變額 = _新未知(簿)
    序2 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 序2, 拍, 變額, 基準, 數號, '倍', 比格))
    簿.行角色[序2] = '變動額 = 基準 × 比率'
    新值 = _新未知(簿)
    序3 = f'S0.{len(簿.事實) + 1}'
    if 方向 == '增':
        簿.事實.append(('加總', 序3, 拍, 新值, [基準, 變額]))
        簿.行角色[序3] = '增幅守恆：新 = 舊 + 增'
    else:
        簿.事實.append(('加總', 序3, 拍, 基準, [變額, 新值]))
        簿.行角色[序3] = '減幅守恆：舊 = 減 + 新'
    return (新值, 變額)

def _方向碼(動詞: str) -> str:
    v = (動詞 or '').lower()
    return '增' if v.startswith('i') or v.startswith('r') or v.startswith('m') else '減'

def _解析整題(句們: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句們) < 2:
        return None
    正 = 規['正則']
    全文 = ' '.join(句們)
    if 正['模糊詞'].search(全文):
        return None
    身 = 句們[:-1]
    問 = 句們[-1].strip()
    if len(身) == 1 and 正['問原價'].match(問):
        m後 = 正['反推原價後置'].match(身[0])
        if m後:
            現價 = Fraction(m後.group(1) or m後.group(2))
            率 = Fraction(m後.group(3))
            方向 = '減' if m後.group(4).lower().startswith('d') else '增'
            if 方向 == '減' and (率 <= 0 or 率 >= 100):
                return None
            if 方向 == '增' and 率 <= 0:
                return None
            return {'型': '反推原價', '現價': 現價, '率': 率, '方向': 方向}
        m前 = 正['反推原價前置'].match(身[0])
        if m前:
            率 = Fraction(m前.group(1))
            方向 = '減' if m前.group(2).lower().startswith('d') else '增'
            現價 = Fraction(m前.group(3) or m前.group(4))
            if 方向 == '減' and (率 <= 0 or 率 >= 100):
                return None
            if 方向 == '增' and 率 <= 0:
                return None
            return {'型': '反推原價', '現價': 現價, '率': 率, '方向': 方向}
    if len(身) == 1 and 正['問最終值'].match(問):
        m合 = 正['多件合折句'].match(身[0])
        if m合:
            率 = Fraction(m合.group(4))
            if 0 < 率 < 100:
                return {'型': '多件合折', '數': Fraction(m合.group(1)), '單價': Fraction(m合.group(2) or m合.group(3)), '率': 率}
    if len(身) == 1 and 正['問最終值'].match(問):
        m鏈 = 正['單句漲跌鏈'].match(身[0])
        if m鏈 and m鏈.group(1):
            return {'型': '連變', '原值': Fraction(m鏈.group(1)), '步': [(_方向碼(m鏈.group(2)), Fraction(m鏈.group(3))), (_方向碼(m鏈.group(4)), Fraction(m鏈.group(5)))]}
    if len(身) == 2 and 正['問最終值'].match(問):
        m1 = 正['先漲後折句1'].match(身[0])
        m2 = 正['先漲後折句2'].match(身[1])
        if m1 and m2:
            return {'型': '連變', '原值': Fraction(m1.group(1)), '步': [('增', Fraction(m1.group(2))), ('減', Fraction(m2.group(1)))]}
    if len(身) == 2 and 正['問最終值'].match(問):
        m分1 = 正['分數相對句1'].match(身[0])
        m分2 = 正['分數相對句2'].match(身[1])
        if m分1 and m分2:
            方向 = '增' if m分2.group(2).lower().startswith('m') else '減'
            return {'型': '連變', '原值': Fraction(m分1.group(1)), '步': [(方向, Fraction(m分2.group(1)))]}
    m原 = 正['原值句'].match(身[0])
    if m原:
        原值 = Fraction(m原.group(1))
        if len(身) == 2:
            m鏈 = 正['單句漲跌鏈'].match(身[1])
            if m鏈 and 正['問最終值'].match(問):
                return {'型': '連變', '原值': 原值, '步': [(_方向碼(m鏈.group(2)), Fraction(m鏈.group(3))), (_方向碼(m鏈.group(4)), Fraction(m鏈.group(5)))]}
            m稅費 = 正['稅加小費句'].match(身[1])
            if m稅費 and 正['問最終值'].match(問):
                return {'型': '同基雙增', '原值': 原值, '率1': Fraction(m稅費.group(1)), '率2': Fraction(m稅費.group(2))}
            m比 = 正['相對百分比較句'].match(身[1])
            if m比 and 正['問最終值'].match(問):
                方向 = '增' if m比.group(2).lower().startswith('m') else '減'
                return {'型': '連變', '原值': 原值, '步': [(方向, Fraction(m比.group(1)))]}
            m問變 = 正['問變動額'].match(問)
            if m問變:
                m增 = 正['單步增句'].match(身[1])
                m減 = 正['單步折句'].match(身[1])
                if m增 and m問變.group(1).lower().startswith('m'):
                    return {'型': '單變額', '原值': 原值, '率': Fraction(m增.group(1)), '方向': '增'}
                if m減 and m問變.group(1).lower().startswith('l'):
                    return {'型': '單變額', '原值': 原值, '率': Fraction(m減.group(1)), '方向': '減'}
        if len(身) == 3:
            m1折 = 正['單步折句'].match(身[1])
            m1增 = 正['單步增句'].match(身[1])
            if m1折:
                r1 = Fraction(m1折.group(1))
                m2折 = 正['單步折句'].match(身[2])
                m2稅 = 正['稅率句'].match(身[2])
                m2付 = 正['付款鈔票句'].match(身[2])
                if m2折 and 正['問最終值'].match(問):
                    return {'型': '連變', '原值': 原值, '步': [('減', r1), ('減', Fraction(m2折.group(1)))]}
                if m2稅 and 正['問最終值'].match(問):
                    return {'型': '連變', '原值': 原值, '步': [('減', r1), ('增', Fraction(m2稅.group(1)))]}
                if m2付 and 正['問找零'].match(問):
                    return {'型': '折後找零', '原值': 原值, '率': r1, '付': Fraction(m2付.group(1) or m2付.group(2))}
            if m1增:
                r1 = Fraction(m1增.group(1))
                m2折 = 正['單步折句'].match(身[2])
                m2增 = 正['單步增句'].match(身[2])
                if m2折 and 正['問最終值'].match(問):
                    return {'型': '連變', '原值': 原值, '步': [('增', r1), ('減', Fraction(m2折.group(1)))]}
                if m2增 and 正['問最終值'].match(問):
                    return {'型': '連變', '原值': 原值, '步': [('增', r1), ('增', Fraction(m2增.group(1)))]}
    return None

def 複比折稅句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    句們 = _取原句列(讀者, 規)
    if _解析整題(句們, 規) is None:
        return '複比折稅句：非本模組題型'
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 複比折稅問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = _取原句列(讀者, 規)
    模 = _解析整題(句們, 規)
    if 模 is None:
        return '複比折稅問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句們)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    百格 = _新常數(簿, Fraction(100))
    拍 = 0
    型 = 模['型']
    if 型 == '連變':
        現 = _新常數(簿, 模['原值'])
        for 方向, 率 in 模['步']:
            if 方向 == '減' and (率 <= 0 or 率 >= 100):
                return '複比折稅問：折扣率越界'
            if 率 <= 0:
                return '複比折稅問：比率非正'
            現, _ = _步變(簿, 拍, 現, 率, 方向, 百格, 數號)
        簿.問 = 現
        return None
    if 型 == '單變額':
        原 = _新常數(簿, 模['原值'])
        _, 變額 = _步變(簿, 拍, 原, 模['率'], 模['方向'], 百格, 數號)
        簿.問 = 變額
        return None
    if 型 == '同基雙增':
        原 = _新常數(簿, 模['原值'])
        _, 增1 = _步變(簿, 拍, 原, 模['率1'], '增', 百格, 數號)
        _, 增2 = _步變(簿, 拍, 原, 模['率2'], '增', 百格, 數號)
        總 = _新未知(簿)
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 序, 拍, 總, [原, 增1, 增2]))
        簿.行角色[序] = '同基稅費總價守恆'
        簿.問 = 總
        return None
    if 型 == '反推原價':
        原價 = _新未知(簿)
        率格 = _新常數(簿, 模['率'])
        留百格 = _新未知(簿)
        序1 = f'S0.{len(簿.事實) + 1}'
        if 模['方向'] == '減':
            簿.事實.append(('加總', 序1, 拍, 百格, [率格, 留百格]))
            簿.行角色[序1] = '折後留存百分：100 = 折扣% + 留存%'
        else:
            簿.事實.append(('加總', 序1, 拍, 留百格, [百格, 率格]))
            簿.行角色[序1] = '漲後倍數百分：漲後% = 100 + 漲幅%'
        留比 = _新未知(簿)
        序2 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序2, 拍, 留百格, 留比, 數號, '倍', 百格))
        簿.行角色[序2] = '留存百分轉比率'
        現格 = _新常數(簿, 模['現價'])
        序3 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序3, 拍, 現格, 原價, 數號, '倍', 留比))
        簿.行角色[序3] = '原價反推守恆：現價 = 原價 × 留存比率'
        簿.問 = 原價
        return None
    if 型 == '折後找零':
        原 = _新常數(簿, 模['原值'])
        折後, _ = _步變(簿, 拍, 原, 模['率'], '減', 百格, 數號)
        找零 = _新未知(簿)
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 序, 拍, _新常數(簿, 模['付']), [折後, 找零]))
        簿.行角色[序] = '折後付款找零守恆：實付 = 折後價 + 找零'
        簿.問 = 找零
        return None
    if 型 == '多件合折':
        原總 = _新未知(簿)
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序, 拍, 原總, _新常數(簿, 模['數']), 數號, '倍', _新常數(簿, 模['單價'])))
        簿.行角色[序] = '多件原總價'
        折後, _ = _步變(簿, 拍, 原總, 模['率'], '減', 百格, 數號)
        簿.問 = 折後
        return None
    return '複比折稅問：未支援子型'
