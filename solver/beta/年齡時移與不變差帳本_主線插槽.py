# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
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
        角色 = '比較倍' if 規['後接倍'].match(s[尾:]) else '年齡'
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
    for 欄 in ('帳', '各主物', '物格', '現格', '容器', '率表'):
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

def _整名(s: str) -> str:
    return ' '.join(s.strip().lower().split())

def _解析整題(句列: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句列) < 2:
        return None
    全文 = ' '.join(句列)
    問句 = 句列[-1]
    前文 = ' '.join(句列[:-1])
    if 規['模糊詞'].search(全文):
        return None
    if not (規['年齡標記'].search(前文) and 規['年齡標記'].search(問句)):
        return None
    m = 規['雙人平均年齡'].search(前文)
    if m and 規['問另一人年齡'].search(問句):
        均 = _解數(m.group('均'), 規)
        甲 = _解數(m.group('甲'), 規)
        if 均 is not None and 甲 is not None:
            return {'型': '雙平均', '均': 均, '甲': 甲}
    m = 規['單人昔到來'].search(前文)
    mq = 規['問單人未來歲'].search(問句)
    if m and mq:
        昔 = _解數(m.group('昔'), 規)
        歲 = _解數(m.group('歲'), 規)
        來 = _解數(mq.group('來'), 規)
        if 昔 is not None and 歲 is not None and (來 is not None):
            return {'型': '昔到來', '昔': 昔, '歲': 歲, '來': 來}
    m = 規['雙時點倍數系'].search(前文)
    mq = 規['問現歲名'].search(問句)
    if m and mq:
        倍1 = _解數(m.group('倍1'), 規)
        倍2 = _解數(m.group('倍2'), 規)
        過 = _解數(m.group('過'), 規)
        if 倍1 is not None and 倍2 is not None and (過 is not None) and (倍1 > 倍2 > Fraction(1)):
            大 = _整名(m.group('大'))
            問名 = _整名(mq.group('名'))
            return {'型': '雙倍系', '倍1': 倍1, '倍2': 倍2, '過': 過, '求大': 問名 == 大}
    非名 = set(規['首句非名'])
    現歲們: List[Tuple[str, Fraction]] = []
    for m in 規['現歲列舉'].finditer(前文):
        名 = _整名(m.group('名'))
        if 名 in 非名:
            continue
        歲 = _解數(m.group('歲'), 規)
        if 歲 is not None:
            現歲們.append((名, 歲))
    if len(現歲們) >= 2:
        mq_in = 規['問幾年後成倍'].search(問句)
        mq_ago = 規['問幾年前成倍'].search(問句)
        if (mq_in or mq_ago) and len(現歲們) == 2:
            倍 = _解數((mq_in or mq_ago).group('倍'), 規)
            if 倍 is not None and 倍 > Fraction(1):
                歲1, 歲2 = (現歲們[0][1], 現歲們[1][1])
                大歲, 小歲 = (歲1, 歲2) if 歲1 >= 歲2 else (歲2, 歲1)
                return {'型': '求成倍年', '大歲': 大歲, '小歲': 小歲, '倍': 倍, '昔': bool(mq_ago)}
        if 規['問年齡差'].search(問句) and len(現歲們) == 2:
            歲1, 歲2 = (現歲們[0][1], 現歲們[1][1])
            大歲, 小歲 = (歲1, 歲2) if 歲1 >= 歲2 else (歲2, 歲1)
            return {'型': '年齡差', '大歲': 大歲, '小歲': 小歲}
        if 規['問年齡和'].search(問句):
            來 = 規['問句時移來'].search(問句)
            昔 = 規['問句時移昔'].search(問句)
            移, 向 = (Fraction(0), 0)
            if 來:
                v = _解數(來.group('來'), 規)
                if v is not None:
                    移, 向 = (v, 1)
            elif 昔:
                v = _解數(昔.group('昔'), 規)
                if v is not None:
                    移, 向 = (v, -1)
            return {'型': '多人和', '歲列': [x[1] for x in 現歲們], '移': 移, '向': 向}
    if len(現歲們) == 1:
        甲歲 = 現歲們[0][1]
        m_past = 規['昔時關係倍'].search(前文)
        if m_past and 規['問現歲名'].search(問句):
            昔 = _解數(m_past.group('昔'), 規)
            倍 = _解數(m_past.group('倍'), 規)
            if 昔 is not None and 倍 is not None:
                return {'型': '昔倍求現', '甲': 甲歲, '昔': 昔, '倍': 倍}
        m_fut = 規['來時關係倍'].search(前文)
        if m_fut and 規['問現歲名'].search(問句):
            來 = _解數(m_fut.group('來'), 規)
            倍 = _解數(m_fut.group('倍'), 規)
            if 來 is not None and 倍 is not None:
                return {'型': '來倍求現', '甲': 甲歲, '來': 來, '倍': 倍}
        diffs = list(規['現歲關係差'].finditer(前文))
        muls = list(規['現歲關係倍'].finditer(前文))
        m_diff = diffs[0] if len(diffs) == 1 and (not muls) else None
        m_mul = muls[0] if len(muls) == 1 and (not diffs) else None
        if m_diff or m_mul:
            來 = 規['問句時移來'].search(問句)
            昔 = 規['問句時移昔'].search(問句)
            移, 向 = (Fraction(0), 0)
            if 來:
                v = _解數(來.group('來'), 規)
                if v is not None:
                    移, 向 = (v, 1)
            elif 昔:
                v = _解數(昔.group('昔'), 規)
                if v is not None:
                    移, 向 = (v, -1)
            求合 = bool(規['問年齡和'].search(問句))
            求單 = bool(規['問某人歲'].search(問句))
            if 求合 or 求單:
                if m_diff:
                    差 = _解數(m_diff.group('差'), 規)
                    大 = bool(規['方向大'].match(m_diff.group('向').strip().lower()))
                    if 差 is not None:
                        return {'型': '基準差', '甲': 甲歲, '差': 差, '大': 大, '移': 移, '向': 向, '求合': 求合}
                elif m_mul:
                    倍 = _解數(m_mul.group('倍'), 規)
                    if 倍 is not None:
                        return {'型': '基準倍', '甲': 甲歲, '倍': 倍, '移': 移, '向': 向, '求合': 求合}
    return None

def 年齡時移句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '年齡時移句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 年齡時移問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '年齡時移問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '雙平均':
        總格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 總格, _常(簿, 案['均']), _常(簿, Fraction(2)), '兩人年齡總和 = 平均 × 2')
        _加和(簿, 總格, [_常(簿, 案['甲']), 答格], '總和 = 甲 + 乙')
        簿.問 = 答格
        return None
    if 型 == '昔到來':
        現格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 現格, [_常(簿, 案['歲']), _常(簿, 案['昔'])], '現歲 = 昔歲 + 經年')
        _加和(簿, 答格, [現格, _常(簿, 案['來'])], '未來歲 = 現歲 + 未來年')
        簿.問 = 答格
        return None
    if 型 == '雙倍系':
        倍1格 = _常(簿, 案['倍1'])
        倍2格 = _常(簿, 案['倍2'])
        差倍格 = _未(簿)
        差一格 = _未(簿)
        步數格 = _未(簿)
        小格 = _未(簿)
        _加和(簿, 倍1格, [倍2格, 差倍格], '倍差守恆')
        _加和(簿, 倍2格, [_常(簿, Fraction(1)), 差一格], '倍數減一')
        _加倍(簿, 數號, 步數格, 差一格, _常(簿, 案['過']), '時移補償量')
        _加倍(簿, 數號, 步數格, 差倍格, 小格, '雙時點年齡倍數方程')
        if 案['求大']:
            大格 = _未(簿)
            _加倍(簿, 數號, 大格, 倍1格, 小格, '現齡倍數')
            簿.問 = 大格
        else:
            簿.問 = 小格
        return None
    if 型 == '求成倍年':
        小格 = _常(簿, 案['小歲'])
        差格 = _未(簿)
        差倍格 = _未(簿)
        小目格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['大歲']), [小格, 差格], '年齡差不變')
        _加和(簿, _常(簿, 案['倍']), [_常(簿, Fraction(1)), 差倍格], '目標倍減一')
        _加倍(簿, 數號, 差格, 差倍格, 小目格, '目標時點幼齡')
        if 案['昔']:
            _加和(簿, 小格, [小目格, 答格], '回推年數')
        else:
            _加和(簿, 小目格, [小格, 答格], '前推年數')
        簿.問 = 答格
        return None
    if 型 == '年齡差':
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['大歲']), [_常(簿, 案['小歲']), 答格], '年齡差不變')
        簿.問 = 答格
        return None
    if 型 == '多人和':
        歲格們 = [_常(簿, v) for v in 案['歲列']]
        現和格 = _未(簿)
        _加和(簿, 現和格, 歲格們, '多人現齡總和')
        if 案['向'] == 0:
            簿.問 = 現和格
            return None
        總移格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 總移格, _常(簿, Fraction(len(案['歲列']))), _常(簿, 案['移']), '多人時移總和')
        if 案['向'] > 0:
            _加和(簿, 答格, [現和格, 總移格], '未來年齡總和')
        else:
            _加和(簿, 現和格, [答格, 總移格], '過去年齡總和')
        簿.問 = 答格
        return None
    if 型 == '昔倍求現':
        昔格 = _常(簿, 案['昔'])
        甲昔格 = _未(簿)
        乙昔格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['甲']), [甲昔格, 昔格], '甲昔歲')
        _加倍(簿, 數號, 乙昔格, _常(簿, 案['倍']), 甲昔格, '乙昔歲倍數')
        _加和(簿, 答格, [乙昔格, 昔格], '乙現歲')
        簿.問 = 答格
        return None
    if 型 == '來倍求現':
        來格 = _常(簿, 案['來'])
        甲來格 = _未(簿)
        乙來格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 甲來格, [_常(簿, 案['甲']), 來格], '甲未來歲')
        _加倍(簿, 數號, 乙來格, _常(簿, 案['倍']), 甲來格, '乙未來歲倍數')
        _加和(簿, 乙來格, [答格, 來格], '乙現歲')
        簿.問 = 答格
        return None
    if 型 in ('基準差', '基準倍'):
        甲格 = _常(簿, 案['甲'])
        乙格 = _未(簿)
        if 型 == '基準差':
            差格 = _常(簿, 案['差'])
            if 案['大']:
                _加和(簿, 乙格, [甲格, 差格], '乙比甲大')
            else:
                _加和(簿, 甲格, [乙格, 差格], '乙比甲小')
        else:
            _加倍(簿, 數號, 乙格, _常(簿, 案['倍']), 甲格, '乙為甲之倍')
        if 案['求合']:
            現和格 = _未(簿)
            _加和(簿, 現和格, [甲格, 乙格], '兩人現齡和')
            if 案['向'] == 0:
                簿.問 = 現和格
                return None
            總移格 = _未(簿)
            答格 = _未(簿)
            _加倍(簿, 數號, 總移格, _常(簿, Fraction(2)), _常(簿, 案['移']), '兩人時移量')
            if 案['向'] > 0:
                _加和(簿, 答格, [現和格, 總移格], '未來兩人總齡')
            else:
                _加和(簿, 現和格, [答格, 總移格], '過去兩人總齡')
            簿.問 = 答格
            return None
        if 案['向'] == 0:
            簿.問 = 乙格
            return None
        答格 = _未(簿)
        移格 = _常(簿, 案['移'])
        if 案['向'] > 0:
            _加和(簿, 答格, [乙格, 移格], '乙未來歲')
        else:
            _加和(簿, 乙格, [答格, 移格], '乙過去歲')
        簿.問 = 答格
        return None
    return '年齡時移問：未支援子型'
