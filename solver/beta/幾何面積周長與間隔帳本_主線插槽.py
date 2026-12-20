# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
_規快: Optional[Dict[str, Any]] = None

def _載規() -> Dict[str, Any]:
    global _規快
    if _規快 is not None:
        return _規快
    檔 = Path(__file__).with_suffix(Path(__file__).suffix.replace('py', 'jsonl'))
    規: Dict[str, Any] = {}
    with 檔.open('r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            名 = o['名']
            if '式' in o:
                規[名] = re.compile(o['式'], re.I)
            else:
                規[名] = o['表']
    _規快 = 規
    return 規

def _解數(s: str, 規: Dict[str, Any]) -> Optional[Fraction]:
    t = 規['倍數詞尾'].sub('', s.strip().lower()).strip()
    if t in 規['英語數詞']:
        return Fraction(規['英語數詞'][t])
    try:
        return Fraction(t)
    except Exception:
        return None

def _取原句列(讀者: Any) -> List[str]:
    原文 = getattr(讀者, '原文', '') or ''
    if 原文.strip():
        句列 = [x.strip() for x in re.split('(?<=[.?!])\\s+', 原文.strip()) if x.strip()]
        if len(句列) >= 2:
            return 句列
    return [x.strip() for x in getattr(讀者, '句們', None) or [] if x and x.strip()]

def _登本句數格(簿: Any, i: int, s: str, 規: Dict[str, Any]) -> None:
    數格 = getattr(簿, '數格', None)
    if not isinstance(數格, dict):
        return
    try:
        import 每句出事實 as _M
        項們 = [(x[0], x[1], x[2], x[3]) for x in _M._數們(s)]
    except Exception:
        項們 = [(m.start(), m.end(), Fraction(m.group(0)), m.group(0)) for m in re.finditer('\\d+(?:\\.\\d+)?', s)]
    for 位, 尾, 值, 文 in 項們:
        if any((si == i and sp == 位 for si, sp in 數格)):
            continue
        角色 = '比較倍' if 規['後接倍'].match(s[尾:]) else '幾何'
        名 = 簿.新量名('q')
        簿.量名[名] = 值
        數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}

def _常(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _未(簿: Any) -> str:
    名 = 簿.新量名('x')
    簿.量名[名] = None
    return 名

def _清帳(讀者: Any) -> None:
    簿 = 讀者.簿
    簿.事實.clear()
    簿.行角色.clear()
    for 欄 in ('帳', '各主物', '物格', '現格', '容器', '率表', '人', '主', '物', '人別名', '主別名', '物別名'):
        v = getattr(簿, 欄, None)
        if isinstance(v, (dict, list, set)):
            v.clear()
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.clear()

def _加和(簿: Any, 總: str, 項們: List[str], 角色: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 序, 0, 總, 項們))
    簿.行角色[序] = 角色

def _加倍(簿: Any, 數號: str, 左: str, 右: str, 倍格: str, 角色: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 序, 0, 左, 右, 數號, '倍', 倍格))
    簿.行角色[序] = 角色

def _解析整題(句列: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句列) < 2:
        return None
    全文 = ' '.join(句列)
    前文 = ' '.join(句列[:-1])
    問句 = 句列[-1]
    if 規['模糊詞'].search(全文):
        return None
    m_sq = 規['正方形邊長'].search(前文)
    m_rc = 規['矩形長寬'].search(前文)
    是比較差 = bool(規['比較差問'].search(問句))
    if m_sq and m_rc and 是比較差 and 規['問面積'].search(問句):
        邊 = _解數(m_sq.group('邊'), 規)
        長 = _解數(m_rc.group('長'), 規)
        寬 = _解數(m_rc.group('寬'), 規)
        if None not in (邊, 長, 寬):
            return {'型': '方矩面差', '邊': 邊, '長': 長, '寬': 寬, '方大': bool(規['方大於矩'].search(問句))}
    if 是比較差:
        return None
    m = m_sq
    if m:
        邊 = _解數(m.group('邊'), 規)
        if 邊 is not None:
            if 規['問周長'].search(問句):
                return {'型': '方周', '邊': 邊}
            if 規['問面積'].search(問句):
                return {'型': '方面', '邊': 邊}
    m = 規['立方體邊長'].search(前文)
    if m and 規['問體積'].search(問句):
        邊 = _解數(m.group('邊'), 規)
        if 邊 is not None:
            return {'型': '立方體積', '邊': 邊}
    m = 規['三角形三邊'].search(前文)
    if m and 規['問周長'].search(問句):
        a, b, c = (_解數(m.group('a'), 規), _解數(m.group('b'), 規), _解數(m.group('c'), 規))
        if None not in (a, b, c):
            return {'型': '三角周', 'a': a, 'b': b, 'c': c}
    m = 規['植樹柱間隔'].search(前文)
    if m and 規['問總長度'].search(問句):
        柱 = _解數(m.group('柱'), 規)
        距 = _解數(m.group('距'), 規)
        if 柱 is not None and 距 is not None and (柱 > Fraction(1)):
            return {'型': '間隔長', '柱': 柱, '距': 距}
    m = 規['雙物長寬比較'].search(前文)
    if m and 規['問總長度'].search(問句):
        甲 = _解數(m.group('甲'), 規)
        差 = _解數(m.group('差'), 規)
        大 = bool(規['正向詞'].match(m.group('向').strip().lower()))
        if 甲 is not None and 差 is not None:
            return {'型': '雙物和', '甲': 甲, '差': 差, '大': 大}
    m = 規['矩形長寬'].search(前文)
    if m:
        長 = _解數(m.group('長'), 規)
        寬 = _解數(m.group('寬'), 規)
        if 長 is not None and 寬 is not None:
            m_in = 規['內嵌挖空矩形'].search(前文)
            if m_in and 規['問面積'].search(問句):
                長2 = _解數(m_in.group('長2'), 規)
                寬2 = _解數(m_in.group('寬2'), 規)
                if 長2 is not None and 寬2 is not None:
                    return {'型': '挖空面積', '長': 長, '寬': 寬, '長2': 長2, '寬2': 寬2}
            m_tile = 規['地磚覆蓋'].search(前文)
            if m_tile and 規['問地磚數'].search(問句):
                磚 = _解數(m_tile.group('磚'), 規)
                if 磚 is not None and 磚 > 0:
                    return {'型': '鋪磚數', '長': 長, '寬': 寬, '磚': 磚}
            m_gate = 規['圍籬扣門'].search(前文)
            if m_gate and 規['問周長'].search(問句):
                門 = _解數(m_gate.group('門'), 規)
                if 門 is not None:
                    return {'型': '矩周減', '長': 長, '寬': 寬, '減': 門}
            m_wall = 規['圍籬三面靠牆'].search(前文)
            if m_wall and 規['問周長'].search(問句):
                牆 = _解數(m_wall.group('牆'), 規)
                if 牆 is not None:
                    return {'型': '矩周減', '長': 長, '寬': 寬, '減': 牆}
            m_path = 規['外圍走道'].search(前文)
            if m_path and 規['問周長'].search(問句):
                道 = _解數(m_path.group('道'), 規)
                if 道 is not None:
                    return {'型': '外走道周', '長': 長, '寬': 寬, '道': 道}
            m_lap = 規['繞圈次數'].search(前文)
            if m_lap and 規['問周長'].search(問句):
                次 = _解數(m_lap.group('次1') or m_lap.group('次2'), 規)
                if 次 is not None:
                    return {'型': '矩周繞圈', '長': 長, '寬': 寬, '次': 次}
            if 規['問周長'].search(問句):
                return {'型': '矩周', '長': 長, '寬': 寬}
            if 規['問面積'].search(問句):
                return {'型': '矩面', '長': 長, '寬': 寬}
    return None

def 幾何周面句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '幾何周面句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 幾何周面問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '幾何周面問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '方周':
        答格 = _未(簿)
        _加倍(簿, 數號, 答格, _常(簿, 案['邊']), _常(簿, Fraction(4)), '正方形周長 = 邊 × 4')
        簿.問 = 答格
        return None
    if 型 == '方矩面差':
        邊格 = _常(簿, 案['邊'])
        長格 = _常(簿, 案['長'])
        寬格 = _常(簿, 案['寬'])
        方面 = _未(簿)
        矩面 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 方面, 邊格, 邊格, '正方形面積 = 邊 × 邊')
        _加倍(簿, 數號, 矩面, 長格, 寬格, '矩形面積 = 長 × 寬')
        if 案['方大']:
            _加和(簿, 方面, [矩面, 答格], '正方形面積減矩形面積')
        else:
            _加和(簿, 矩面, [方面, 答格], '矩形面積減正方形面積')
        簿.問 = 答格
        return None
    if 型 == '方面':
        邊格 = _常(簿, 案['邊'])
        答格 = _未(簿)
        _加倍(簿, 數號, 答格, 邊格, 邊格, '正方形面積 = 邊 × 邊')
        簿.問 = 答格
        return None
    if 型 == '立方體積':
        邊格 = _常(簿, 案['邊'])
        底格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 底格, 邊格, 邊格, '立方體底面積')
        _加倍(簿, 數號, 答格, 底格, 邊格, '立方體體積')
        簿.問 = 答格
        return None
    if 型 == '三角周':
        答格 = _未(簿)
        _加和(簿, 答格, [_常(簿, 案['a']), _常(簿, 案['b']), _常(簿, 案['c'])], '三角形周長')
        簿.問 = 答格
        return None
    if 型 == '間隔長':
        間數 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['柱']), [_常(簿, Fraction(1)), 間數], '植樹間隔數 = 柱數 - 1')
        _加倍(簿, 數號, 答格, 間數, _常(簿, 案['距']), '總長度 = 間隔數 × 單距')
        簿.問 = 答格
        return None
    if 型 == '雙物和':
        甲格 = _常(簿, 案['甲'])
        乙格 = _未(簿)
        答格 = _未(簿)
        if 案['大']:
            _加和(簿, 乙格, [甲格, _常(簿, 案['差'])], '乙較長或寬')
        else:
            _加和(簿, 甲格, [乙格, _常(簿, 案['差'])], '乙較短或窄')
        _加和(簿, 答格, [甲格, 乙格], '兩物總長寬')
        簿.問 = 答格
        return None
    if 型 == '矩面':
        答格 = _未(簿)
        _加倍(簿, 數號, 答格, _常(簿, 案['長']), _常(簿, 案['寬']), '矩形面積 = 長 × 寬')
        簿.問 = 答格
        return None
    if 型 == '挖空面積':
        外格 = _未(簿)
        內格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 外格, _常(簿, 案['長']), _常(簿, 案['寬']), '外部矩形面積')
        _加倍(簿, 數號, 內格, _常(簿, 案['長2']), _常(簿, 案['寬2']), '內部挖空面積')
        _加和(簿, 外格, [內格, 答格], '剩餘面積守恆')
        簿.問 = 答格
        return None
    if 型 == '鋪磚數':
        面格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 面格, _常(簿, 案['長']), _常(簿, 案['寬']), '地板面積')
        _加倍(簿, 數號, 面格, _常(簿, 案['磚']), 答格, '地磚數量')
        簿.問 = 答格
        return None
    if 型 in ('矩周', '矩周減', '矩周繞圈'):
        半周 = _未(簿)
        周格 = _未(簿)
        _加和(簿, 半周, [_常(簿, 案['長']), _常(簿, 案['寬'])], '矩形半周長')
        _加倍(簿, 數號, 周格, 半周, _常(簿, Fraction(2)), '矩形周長')
        if 型 == '矩周':
            簿.問 = 周格
        elif 型 == '矩周減':
            答格 = _未(簿)
            _加和(簿, 周格, [_常(簿, 案['減']), 答格], '圍籬扣除門牆')
            簿.問 = 答格
        else:
            答格 = _未(簿)
            _加倍(簿, 數號, 答格, 周格, _常(簿, 案['次']), '繞圈總距')
            簿.問 = 答格
        return None
    if 型 == '外走道周':
        二道 = _未(簿)
        外長 = _未(簿)
        外寬 = _未(簿)
        半周 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 二道, _常(簿, 案['道']), _常(簿, Fraction(2)), '雙側走道寬')
        _加和(簿, 外長, [_常(簿, 案['長']), 二道], '外框長')
        _加和(簿, 外寬, [_常(簿, 案['寬']), 二道], '外框寬')
        _加和(簿, 半周, [外長, 外寬], '外框半周長')
        _加倍(簿, 數號, 答格, 半周, _常(簿, Fraction(2)), '外框周長')
        簿.問 = 答格
        return None
    return '幾何周面問：未支援子型'
