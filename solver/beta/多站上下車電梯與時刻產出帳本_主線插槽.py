# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
from fractions import Fraction
from typing import Any, Dict, List, Optional
_快取: Optional[Dict[str, Any]] = None
_檔名 = '多站上下車電梯與時刻產出帳本_主線插槽.jsonl'

def _載規() -> Dict[str, Any]:
    global _快取
    if _快取 is not None:
        return _快取
    路徑 = os.path.join(os.path.dirname(os.path.abspath(__file__)), _檔名)
    規: Dict[str, Any] = {}
    with open(路徑, encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            名 = 項['名']
            if '表' in 項:
                規[名] = 項['表']
            else:
                規[名] = re.compile(項['式'], re.IGNORECASE)
    _快取 = 規
    return 規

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

def _時刻轉分格(簿: Any, 數號: str, 時: Fraction, 分: Fraction, 下午: bool, 常: Dict[str, str]) -> str:
    時格 = _常(簿, 時)
    實時格 = 時格
    if 時 == Fraction(常['十二時']):
        實時格 = _常(簿, Fraction(0))
    時分格 = _未(簿)
    _加倍(簿, 數號, 時分格, 實時格, _常(簿, Fraction(常['分比'])), '小時轉分')
    項們 = [時分格, _常(簿, 分)]
    if 下午:
        項們.append(_常(簿, Fraction(常['半日分'])))
    總分格 = _未(簿)
    _加和(簿, 總分格, 項們, '時刻總分')
    return 總分格

def _解析整題(句列: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    全文 = ' '.join(句列).strip()
    if not 全文 or 規['模糊詞'].search(全文) or 規['假設排除'].search(全文):
        return None
    問段 = 全文.split('?')[-2] if '?' in 全文 else 全文
    if '.' in 問段:
        問段 = 問段.split('.')[-1]
    問段 = 問段.strip()
    m_tr = 規['內部轉帳'].search(全文)
    if m_tr:
        甲 = Fraction(m_tr.group('甲'))
        乙 = Fraction(m_tr.group('乙'))
        移 = Fraction(m_tr.group('移'))
        處1 = m_tr.group('處1').strip().lower()
        處2 = m_tr.group('處2').strip().lower()
        源 = m_tr.group('源').strip().lower()
        目 = m_tr.group('目').strip().lower()
        if 規['問總計詞'].search(問段):
            return {'型': '轉帳總和', '甲': 甲, '乙': 乙}
        問低 = 問段.lower()
        if 處2 in 問低:
            if 目 == 處2:
                return {'型': '轉帳單處加', '初': 乙, '移': 移}
            if 源 == 處2:
                return {'型': '轉帳單處減', '初': 乙, '移': 移}
        if 處1 in 問低:
            if 目 == 處1:
                return {'型': '轉帳單處加', '初': 甲, '移': 移}
            if 源 == 處1:
                return {'型': '轉帳單處減', '初': 甲, '移': 移}
    m_rt = 規['時刻產出'].search(全文)
    m_tm = 規['時刻起訖'].search(全文)
    if m_rt and m_tm:
        return {'型': '時刻產出', '率': Fraction(m_rt.group('率')), '小時制': bool(規['小時詞'].match(m_rt.group('單'))), '時1': Fraction(m_tm.group('時1')), '分1': Fraction(m_tm.group('分1')), '下1': bool(規['下午詞'].match(m_tm.group('段1'))), '時2': Fraction(m_tm.group('時2')), '分2': Fraction(m_tm.group('分2')), '下2': bool(規['下午詞'].match(m_tm.group('段2')))}
    m_el = 規['電梯起手'].search(全文)
    if m_el:
        上們: List[Fraction] = []
        下們: List[Fraction] = []
        for mm in 規['電梯移動'].finditer(全文):
            if 規['向上詞'].match(mm.group('向')):
                上們.append(Fraction(mm.group('層')))
            else:
                下們.append(Fraction(mm.group('層')))
        if 上們 or 下們:
            return {'型': '電梯', '初': Fraction(m_el.group('初')), '上': 上們, '下': 下們}
    m_bus = 規['公車起手'].search(全文)
    if m_bus:
        初 = Fraction(m_bus.group('初'))
        m_alt = 規['公車改下'].search(全文)
        if m_alt:
            return {'型': '公車改下', '初': 初, '實下': Fraction(m_alt.group('實'))}
        m_rh = 規['公車餘半上'].search(全文)
        if m_rh:
            分詞 = ' '.join(m_rh.group('分').lower().split())
            if 分詞 in 規['分數詞']:
                return {'型': '公車餘分上', '初': 初, '下': Fraction(m_rh.group('下')), '分': Fraction(規['分數詞'][分詞])}
        m_dh = 規['公車下半上'].search(全文)
        if m_dh:
            分詞 = ' '.join(m_dh.group('分').lower().split())
            if 分詞 in 規['分數詞']:
                return {'型': '公車下分上', '初': 初, '下': Fraction(m_dh.group('下')), '分': Fraction(規['分數詞'][分詞])}
        m_fo = 規['公車分數下'].search(全文)
        if m_fo:
            分詞 = ' '.join(m_fo.group('分').lower().split())
            if 分詞 in 規['分數詞']:
                return {'型': '公車分數下', '初': 初, '分': Fraction(規['分數詞'][分詞]), '上': Fraction(m_fo.group('上'))}
        上們 = [Fraction(mm.group('數')) for mm in 規['公車單站上'].finditer(全文)]
        下們 = [Fraction(mm.group('數')) for mm in 規['公車單站下'].finditer(全文)]
        if 上們 or 下們:
            目標 = '現'
            if 規['問總下車'].search(問段):
                目標 = '總下'
            elif 規['問總上車'].search(問段):
                目標 = '總上'
            elif 規['問少於初'].search(問段):
                目標 = '少'
            elif 規['問多於初'].search(問段):
                目標 = '多'
            return {'型': '公車多站', '初': 初, '上': 上們, '下': 下們, '目標': 目標}
    return None

def 多站產出句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '多站產出句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 多站產出問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '多站產出問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    型 = 案['型']
    數號 = '量'
    常 = 規['常識表']
    if 型 == '轉帳總和':
        答格 = _未(簿)
        _加和(簿, 答格, [_常(簿, 案['甲']), _常(簿, 案['乙'])], '內部轉帳總和不變')
        簿.問 = 答格
        return None
    if 型 == '轉帳單處加':
        答格 = _未(簿)
        _加和(簿, 答格, [_常(簿, 案['初']), _常(簿, 案['移'])], '轉入後餘額')
        簿.問 = 答格
        return None
    if 型 == '轉帳單處減':
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['初']), [_常(簿, 案['移']), 答格], '轉出後餘額')
        簿.問 = 答格
        return None
    if 型 == '時刻產出':
        起分 = _時刻轉分格(簿, 數號, 案['時1'], 案['分1'], 案['下1'], 常)
        訖分 = _時刻轉分格(簿, 數號, 案['時2'], 案['分2'], 案['下2'], 常)
        歷分 = _未(簿)
        _加和(簿, 訖分, [起分, 歷分], '經歷分鐘')
        答格 = _未(簿)
        if 案['小時制']:
            歷時 = _未(簿)
            _加倍(簿, 數號, 歷分, 歷時, _常(簿, Fraction(常['分比'])), '分鐘轉小時')
            _加倍(簿, 數號, 答格, 歷時, _常(簿, 案['率']), '每小時產出')
        else:
            _加倍(簿, 數號, 答格, 歷分, _常(簿, 案['率']), '每分鐘產出')
        簿.問 = 答格
        return None
    if 型 == '電梯':
        總上 = _未(簿)
        _加和(簿, 總上, [_常(簿, 案['初'])] + [_常(簿, v) for v in 案['上']], '起始加上升')
        答格 = _未(簿)
        if 案['下']:
            _加和(簿, 總上, [_常(簿, v) for v in 案['下']] + [答格], '扣除下降得現樓層')
        else:
            _加和(簿, 答格, [總上], '現樓層')
        簿.問 = 答格
        return None
    if 型 == '公車改下':
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['初']), [_常(簿, 案['實下']), 答格], '實際下車後剩餘')
        簿.問 = 答格
        return None
    if 型 == '公車餘分上':
        餘格 = _未(簿)
        上格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['初']), [_常(簿, 案['下']), 餘格], '下車後剩餘')
        _加倍(簿, 數號, 上格, 餘格, _常(簿, 案['分']), '剩餘之比例上車')
        _加和(簿, 答格, [餘格, 上格], '上車後人數')
        簿.問 = 答格
        return None
    if 型 == '公車下分上':
        上格 = _未(簿)
        總入 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 上格, _常(簿, 案['下']), _常(簿, 案['分']), '下車數之比例上車')
        _加和(簿, 總入, [_常(簿, 案['初']), 上格], '初加總上')
        _加和(簿, 總入, [_常(簿, 案['下']), 答格], '扣下車得現人數')
        簿.問 = 答格
        return None
    if 型 == '公車分數下':
        下格 = _未(簿)
        餘格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 下格, _常(簿, 案['初']), _常(簿, 案['分']), '比例下車人數')
        _加和(簿, _常(簿, 案['初']), [下格, 餘格], '下車後剩餘')
        _加和(簿, 答格, [餘格, _常(簿, 案['上'])], '加上車得現人數')
        簿.問 = 答格
        return None
    if 型 == '公車多站':
        目標 = 案['目標']
        答格 = _未(簿)
        if 目標 == '總下':
            _加和(簿, 答格, [_常(簿, v) for v in 案['下']], '各站下車總和')
            簿.問 = 答格
            return None
        if 目標 == '總上':
            _加和(簿, 答格, [_常(簿, v) for v in 案['上']], '各站上車總和')
            簿.問 = 答格
            return None
        if 目標 == '少':
            總下 = _未(簿)
            _加和(簿, 總下, [_常(簿, v) for v in 案['下']], '總下車')
            _加和(簿, 總下, [_常(簿, v) for v in 案['上']] + [答格], '淨減少人數')
            簿.問 = 答格
            return None
        if 目標 == '多':
            總上 = _未(簿)
            _加和(簿, 總上, [_常(簿, v) for v in 案['上']], '總上車')
            _加和(簿, 總上, [_常(簿, v) for v in 案['下']] + [答格], '淨增加人數')
            簿.問 = 答格
            return None
        總入 = _未(簿)
        _加和(簿, 總入, [_常(簿, 案['初'])] + [_常(簿, v) for v in 案['上']], '起始加各站上車')
        if 案['下']:
            _加和(簿, 總入, [_常(簿, v) for v in 案['下']] + [答格], '扣各站下車得現人數')
        else:
            _加和(簿, 答格, [總入], '現人數')
        簿.問 = 答格
        return None
    return '多站產出問：未支援子型'
