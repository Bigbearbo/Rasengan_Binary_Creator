# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
from fractions import Fraction
from typing import Any, Dict, List, Optional
_快取: Optional[Dict[str, Any]] = None
_檔名 = '買賣利潤差額與雙日銷售帳本_主線插槽.jsonl'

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

def _解析整題(句列: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    全文 = ' '.join(句列).strip()
    if not 全文 or 規['模糊詞'].search(全文):
        return None
    問段 = 全文.split('?')[-2] if '?' in 全文 else 全文
    if '.' in 問段:
        問段 = 問段.split('.')[-1]
    問段 = 問段.strip()
    if 規['問利潤詞'].search(問段):
        for 名 in ('製作賣出', '買賣分量', '買賣同量'):
            mm = 規[名].search(全文)
            if mm:
                買量 = Fraction(mm.group('買量'))
                買價 = Fraction(mm.group('買價'))
                賣價 = Fraction(mm.group('賣價'))
                if 名 == '買賣同量':
                    賣量 = Fraction(mm.group('全量')) if mm.group('全量') else 買量
                else:
                    賣量 = Fraction(mm.group('賣量'))
                return {'型': '利潤', '買量': 買量, '買價': 買價, '賣量': 賣量, '賣價': 賣價}
    m_bg = 規['半價促銷'].search(全文)
    if m_bg and 規['問兩件價'].search(問段):
        return {'型': '半價兩件', '價': Fraction(m_bg.group('價'))}
    if 規['問還缺錢'].search(問段):
        m_sv = 規['存錢缺額'].search(全文)
        if m_sv:
            return {'型': '存錢缺額', '標': Fraction(m_sv.group('標')), '率': Fraction(m_sv.group('率')), '期': Fraction(m_sv.group('期'))}
        m_mb = 規['多件缺錢'].search(全文)
        if m_mb:
            return {'型': '多件缺錢', '有': Fraction(m_mb.group('有')), '量': Fraction(m_mb.group('量')), '價': Fraction(m_mb.group('價'))}
        m_2p = 規['雙品缺錢'].search(全文)
        if m_2p:
            return {'型': '雙品缺錢', '價1': Fraction(m_2p.group('價1')), '價2': Fraction(m_2p.group('價2')), '有': Fraction(m_2p.group('有'))}
        m_1p = 規['單品缺錢'].search(全文)
        if m_1p:
            return {'型': '單品缺錢', '價': Fraction(m_1p.group('價')), '有': Fraction(m_1p.group('有'))}
    m_init = 規['雙日起手'].search(全文)
    if m_init:
        初 = Fraction(m_init.group('初'))
        m_pct = 規['週一賣百分'].search(全文)
        if m_pct and 規['問剩餘'].search(問段):
            return {'型': '週一百分進貨', '初': 初, '率': Fraction(m_pct.group('率')), '進': Fraction(m_pct.group('進'))}
        m_mul = 規['週二倍週一'].search(全文)
        if m_mul:
            倍詞 = ' '.join(m_mul.group('倍').lower().split())
            if 倍詞 in 規['倍數詞']:
                目標 = None
                if 規['問賣比剩多'].search(問段):
                    目標 = '賣剩差'
                elif 規['問總賣出'].search(問段):
                    目標 = '總賣'
                elif 規['問剩餘'].search(問段):
                    目標 = '剩'
                if 目標:
                    return {'型': '雙日倍賣', '初': 初, '一': Fraction(m_mul.group('一')), '倍': Fraction(規['倍數詞'][倍詞]), '目標': 目標}
        m_dir = 規['週一二直賣'].search(全文)
        if m_dir:
            目標 = None
            if 規['問賣比剩多'].search(問段):
                目標 = '賣剩差'
            elif 規['問總賣出'].search(問段):
                目標 = '總賣'
            elif 規['問剩餘'].search(問段):
                目標 = '剩'
            if 目標:
                return {'型': '雙日直賣', '初': 初, '一': Fraction(m_dir.group('一')), '二': Fraction(m_dir.group('二')), '目標': 目標}
    return None

def 利潤雙銷句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '利潤雙銷句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 利潤雙銷問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '利潤雙銷問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    型 = 案['型']
    數號 = '量'
    常 = 規['常識表']
    if 型 == '利潤':
        成本 = _未(簿)
        收入 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 成本, _常(簿, 案['買量']), _常(簿, 案['買價']), '總進貨成本')
        _加倍(簿, 數號, 收入, _常(簿, 案['賣量']), _常(簿, 案['賣價']), '總銷售收入')
        _加和(簿, 收入, [成本, 答格], '銷售利潤')
        簿.問 = 答格
        return None
    if 型 == '半價兩件':
        半價 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['價']), 半價, _常(簿, Fraction(常['二'])), '第二件半價')
        _加和(簿, 答格, [_常(簿, 案['價']), 半價], '兩件總價')
        簿.問 = 答格
        return None
    if 型 == '存錢缺額':
        已存 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 已存, _常(簿, 案['率']), _常(簿, 案['期']), '已存總額')
        _加和(簿, _常(簿, 案['標']), [已存, 答格], '儲蓄目標差額')
        簿.問 = 答格
        return None
    if 型 == '多件缺錢':
        總價 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 總價, _常(簿, 案['量']), _常(簿, 案['價']), '多件總價')
        _加和(簿, 總價, [_常(簿, 案['有']), 答格], '購買差額')
        簿.問 = 答格
        return None
    if 型 == '雙品缺錢':
        總價 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 總價, [_常(簿, 案['價1']), _常(簿, 案['價2'])], '雙品總價')
        _加和(簿, 總價, [_常(簿, 案['有']), 答格], '購買差額')
        簿.問 = 答格
        return None
    if 型 == '單品缺錢':
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['價']), [_常(簿, 案['有']), 答格], '單品購買差額')
        簿.問 = 答格
        return None
    if 型 == '週一百分進貨':
        百積 = _未(簿)
        賣出 = _未(簿)
        剩餘 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 百積, _常(簿, 案['初']), _常(簿, 案['率']), '百分分子積')
        _加倍(簿, 數號, 百積, 賣出, _常(簿, Fraction(常['百分基'])), '週一售出')
        _加和(簿, _常(簿, 案['初']), [賣出, 剩餘], '週一剩餘')
        _加和(簿, 答格, [剩餘, _常(簿, 案['進'])], '週二進貨後總量')
        簿.問 = 答格
        return None
    if 型 in ('雙日倍賣', '雙日直賣'):
        一格 = _常(簿, 案['一'])
        if 型 == '雙日倍賣':
            二格 = _未(簿)
            _加倍(簿, 數號, 二格, 一格, _常(簿, 案['倍']), '週二銷售量')
        else:
            二格 = _常(簿, 案['二'])
        總賣 = _未(簿)
        _加和(簿, 總賣, [一格, 二格], '兩日總銷量')
        目標 = 案['目標']
        if 目標 == '總賣':
            簿.問 = 總賣
            return None
        剩格 = _未(簿)
        _加和(簿, _常(簿, 案['初']), [總賣, 剩格], '兩日後剩餘')
        if 目標 == '剩':
            簿.問 = 剩格
            return None
        答格 = _未(簿)
        _加和(簿, 總賣, [剩格, 答格], '總賣與剩餘差額')
        簿.問 = 答格
        return None
    return '利潤雙銷問：未支援子型'
