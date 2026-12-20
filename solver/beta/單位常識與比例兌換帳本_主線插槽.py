# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
from fractions import Fraction
from typing import Any, Dict, List, Optional
_快取: Optional[Dict[str, Any]] = None
_檔名 = '單位常識與比例兌換帳本_主線插槽.jsonl'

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

def _解數(s: str, 規: Dict[str, Any]) -> Optional[Fraction]:
    t = s.strip().lower()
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
    全文 = ' '.join(句列).strip()
    if not 全文 or 規['模糊詞'].search(全文):
        return None
    常 = 規['常識表']
    問段 = 全文.split('?')[-2] if '?' in 全文 else 全文
    if '.' in 問段:
        問段 = 問段.split('.')[-1]
    問段 = 問段.strip()
    m_ab = 規['除餘片語'].search(全文)
    if m_ab and (not 規['金錢排除'].search(全文)):
        m_tot = 規['除餘總量'].search(全文)
        if m_tot:
            物1 = m_tot.group('物').lower()
            物2 = (m_ab.group('餘物') or '').lower()
            if 物2 and (not 規['除餘非物詞'].match(物2)) and (物2 != 物1):
                return None
            總 = Fraction(m_tot.group('總'))
            餘 = Fraction(m_ab.group('餘'))
            if 規['問剩餘詞'].search(問段):
                return {'型': '除餘全集', '總': 總, '餘': 餘, '問餘': True}
            if 規['問除餘動作'].search(問段):
                return {'型': '除餘全集', '總': 總, '餘': 餘, '問餘': False}
            return None
    if 規['問盎司詞'].search(問段):
        m_po = 規['磅加盎司'].search(全文)
        if m_po and (not 規['盎司扣減詞'].search(全文)):
            return {'型': '磅加盎司', '磅': Fraction(m_po.group('磅')), '盎': Fraction(m_po.group('盎')), '比': Fraction(常['磅換盎司'])}
        m_p = 規['磅量'].search(全文)
        m_u = 規['盎司用量'].search(全文)
        if m_p and m_u:
            return {'型': '磅減盎司', '磅': Fraction(m_p.group('磅')), '用': Fraction(m_u.group('用')), '比': Fraction(常['磅換盎司'])}
    m_tr = 規['兌換比'].search(全文)
    if m_tr:
        return {'型': '比例兌換', '甲': Fraction(m_tr.group('甲')), '乙': Fraction(m_tr.group('乙')), '新': Fraction(m_tr.group('總'))}
    m_mx = 規['配方混比'].search(全文)
    if m_mx:
        return {'型': '比例兌換', '甲': Fraction(m_mx.group('甲')), '乙': Fraction(m_mx.group('乙')), '新': Fraction(m_mx.group('新'))}
    m_gs = 規['耗油行駛'].search(全文)
    if m_gs:
        return {'型': '比例兌換', '甲': Fraction(m_gs.group('乙')), '乙': Fraction(m_gs.group('甲')), '新': Fraction(m_gs.group('新'))}
    m_ev = 規['每第幾人'].search(全文)
    if m_ev:
        return {'型': '每第幾人', '總': Fraction(m_ev.group('總')), '間': Fraction(m_ev.group('間'))}
    if 規['多打排除'].search(全文):
        return None
    m_pack = 規['裝一打盒'].search(全文)
    if m_pack and 規['問盒數詞'].search(問段):
        打數 = _解數(m_pack.group('打'), 規)
        if 打數 is not None:
            return {'型': '裝打成盒', '總': Fraction(m_pack.group('總')), '打': 打數, '一打': Fraction(常['一打'])}
    m_cart = 規['箱含一打'].search(全文)
    if m_cart:
        減們 = []
        for mm in 規['扣減事件'].finditer(全文):
            v = mm.group('減') or mm.group('減2')
            if v:
                減們.append(Fraction(v))
        if 減們:
            return {'型': '打加減', '打': Fraction(m_cart.group('箱')), '基': Fraction(常['一打']), '加': [], '減': 減們}
    if 規['半打起手'].search(全文):
        加們 = []
        for mm in 規['原有加量'].finditer(全文):
            v = mm.group('加') or mm.group('加2')
            if v:
                加們.append(Fraction(v))
        減們 = []
        for mm in 規['扣減事件'].finditer(全文):
            v = mm.group('減') or mm.group('減2')
            if v:
                減們.append(Fraction(v))
        if 加們 or 減們:
            return {'型': '打加減', '打': Fraction(1), '基': Fraction(常['半打']), '加': 加們, '減': 減們}
    m_dz = 規['幾打量'].search(全文)
    if m_dz:
        打數 = _解數(m_dz.group('打'), 規)
        if 打數 is not None:
            加們 = []
            for mm in 規['原有加量'].finditer(全文):
                v = mm.group('加') or mm.group('加2')
                if v:
                    加們.append(Fraction(v))
            減們 = []
            for mm in 規['扣減事件'].finditer(全文):
                v = mm.group('減') or mm.group('減2')
                if v:
                    減們.append(Fraction(v))
            if 加們 or 減們:
                return {'型': '打加減', '打': 打數, '基': Fraction(常['一打']), '加': 加們, '減': 減們}
    return None

def 常單兌換句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '常單兌換句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 常單兌換問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '常單兌換問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    型 = 案['型']
    數號 = '量'
    if 型 == '除餘全集':
        答格 = _未(簿)
        if 案['問餘']:
            _加和(簿, 答格, [_常(簿, 案['餘'])], '扣除後餘集')
        else:
            _加和(簿, _常(簿, 案['總']), [_常(簿, 案['餘']), 答格], '全集扣餘集')
        簿.問 = 答格
        return None
    if 型 == '磅加盎司':
        換格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 換格, _常(簿, 案['磅']), _常(簿, 案['比']), '磅轉盎司')
        _加和(簿, 答格, [換格, _常(簿, 案['盎'])], '總盎司')
        簿.問 = 答格
        return None
    if 型 == '磅減盎司':
        換格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 換格, _常(簿, 案['磅']), _常(簿, 案['比']), '磅轉盎司')
        _加和(簿, 換格, [_常(簿, 案['用']), 答格], '剩餘盎司')
        簿.問 = 答格
        return None
    if 型 == '比例兌換':
        積格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 積格, _常(簿, 案['新']), _常(簿, 案['乙']), '比例交叉積')
        _加倍(簿, 數號, 積格, 答格, _常(簿, 案['甲']), '比例反解目標')
        簿.問 = 答格
        return None
    if 型 == '每第幾人':
        答格 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['總']), 答格, _常(簿, 案['間']), '等距篩選人數')
        簿.問 = 答格
        return None
    if 型 == '裝打成盒':
        每盒 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 每盒, _常(簿, 案['打']), _常(簿, 案['一打']), '每盒個數')
        _加倍(簿, 數號, _常(簿, 案['總']), 答格, 每盒, '裝滿盒數')
        簿.問 = 答格
        return None
    if 型 == '打加減':
        初格 = _未(簿)
        _加倍(簿, 數號, 初格, _常(簿, 案['打']), _常(簿, 案['基']), '打轉個數')
        總入 = _未(簿)
        入項 = [初格] + [_常(簿, v) for v in 案['加']]
        _加和(簿, 總入, 入項, '總入量')
        答格 = _未(簿)
        if 案['減']:
            _加和(簿, 總入, [_常(簿, v) for v in 案['減']] + [答格], '扣減後剩餘')
        else:
            _加和(簿, 答格, [總入], '總量')
        簿.問 = 答格
        return None
    return '常單兌換問：未支援子型'
