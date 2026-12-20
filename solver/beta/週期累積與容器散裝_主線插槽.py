# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
規則檔名 = '週期累積與容器散裝_主線插槽.jsonl'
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
    規: Dict[str, Any] = {'詞數表': {}, '增動詞': set(), '減動詞': set(), '正則': {}}
    for 行 in 路徑.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        筆 = json.loads(行)
        類 = 筆.get('類')
        if 類 == '詞數表':
            規[類] = 筆.get('表', {})
        elif 類 in ('增動詞', '減動詞'):
            規[類] = {x.lower() for x in 筆.get('詞', [])}
        elif 類 == '正則':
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

def _轉數(t: str, 規: Dict[str, Any]) -> Optional[str]:
    k = ' '.join(t.strip().lower().split())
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
        數格[i, 位] = {'角色': '量', '值': 文}

def _解析整題(句們: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句們) < 3:
        return None
    正 = 規['正則']
    問 = 句們[-1].strip()
    身 = [x.strip() for x in 句們[:-1] if x.strip()]
    if len(身) == 2:
        m起 = 正['起始有物'].match(身[0])
        m率 = 正['週期率句'].match(身[1])
        m問 = 正['問餘現量'].match(問)
        if m起 and m率 and m問:
            o1, o2, oa = (_詞幹(m起.group('o1')), _詞幹(m率.group('o2')), _詞幹(m問.group('oa')))
            u1, u2 = (_詞幹(m率.group('u1')), _詞幹(m率.group('u2')))
            if o1 == o2 == oa and u1 == u2:
                動 = ' '.join(m率.group('v1').lower().split())
                if 動 in 規['增動詞']:
                    return {'型': '週期增', '起': m起.group('q0'), '率': m率.group('r1'), '時': m率.group('d1')}
                if 動 in 規['減動詞']:
                    return {'型': '週期減', '起': m起.group('q0'), '率': m率.group('r1'), '時': m率.group('d1')}
    if len(身) in (2, 3):
        m容 = 正['容加散句'].match(身[0])
        m每 = 正['每容容量句'].match(身[1])
        m問 = 正['問餘現量'].match(問)
        if m容 and m每 and m問:
            k1, k2 = (_詞幹(m容.group('k1')), _詞幹(m每.group('k2')))
            o1, o3 = (_詞幹(m容.group('o1')), _詞幹(m每.group('o3')))
            oa = _詞幹(m問.group('oa'))
            每量 = _轉數(m每.group('p1'), 規)
            if k1 == k2 and o1 == o3 and 每量:
                散 = m容.group('l1')
                if 散 and _詞幹(m容.group('o2')) != o1:
                    return None
                if len(身) == 3:
                    m散 = 正['另散句'].match(身[2])
                    if not m散 or _詞幹(m散.group('o4')) != o1:
                        return None
                    散 = m散.group('l2')
                if oa == k1:
                    return {'型': '直值', '值': m容.group('c1')}
                if oa == o1:
                    return {'型': '容加散', '容數': m容.group('c1'), '每量': 每量, '散量': 散 or '0'}
    m剩錢 = 正['問剩錢'].match(問)
    if m剩錢 and len(身) >= 3:
        價表: Dict[str, str] = {}
        序物: List[str] = []
        idx = 0
        while idx < len(身):
            mp = 正['單品價句'].match(身[idx])
            if not mp:
                break
            物 = _詞幹(mp.group('o1'))
            價表[物] = mp.group('p1')
            序物.append(物)
            idx += 1
        if 價表 and idx + 2 == len(身):
            m錢 = 正['持錢句'].match(身[idx])
            if m錢 and m錢.group('p1').lower() == m剩錢.group('pa').lower():
                買句 = 身[idx + 1]
                項們: List[tuple[str, str]] = []
                m全 = 正['買全或各句'].match(買句)
                m雙 = 正['買兩項句'].match(買句)
                m單 = 正['買單項句'].match(買句)
                if m全 and len(序物) >= 2:
                    數 = '1' if m全.group('k1') else _轉數(m全.group('n1'), 規)
                    if 數:
                        項們 = [(價表[w], 數) for w in 序物]
                elif m雙:
                    w1, w2 = (_詞幹(m雙.group('o1')), _詞幹(m雙.group('o2')))
                    n1, n2 = (_轉數(m雙.group('n1'), 規), _轉數(m雙.group('n2'), 規))
                    if w1 in 價表 and w2 in 價表 and n1 and n2:
                        項們 = [(價表[w1], n1), (價表[w2], n2)]
                elif m單:
                    w1 = _詞幹(m單.group('o1'))
                    n1 = _轉數(m單.group('n1'), 規)
                    if w1 in 價表 and n1:
                        項們 = [(價表[w1], n1)]
                if 項們:
                    return {'型': '報價買餘', '原錢': m錢.group('m1'), '項們': 項們}
    return None

def 週容句(讀者: Any, i: int, s: str) -> Optional[str]:
    if not getattr(讀者, '_二段回退', False):
        return '週容句：交二段回退處理'
    規 = _載入規則()
    模 = _解析整題(_取原句列(讀者, 規), 規)
    if not 模:
        return '週容句：非週期累積或容器散裝題'
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 週容問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    模 = _解析整題(_取原句列(讀者, 規), 規)
    if not 模:
        return '週容問：非週期累積或容器散裝題'
    _補全數格(讀者, 規)
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.clear()
    if hasattr(讀者, '容器') and isinstance(讀者.容器, dict):
        讀者.容器.clear()
    簿 = 讀者.簿
    拍 = getattr(讀者, 't', 0)
    簿.事實.clear()
    簿.量名.clear()
    簿.行角色.clear()
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    型 = 模['型']
    if 型 in ('週期增', '週期減'):
        起格, 率格, 時格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        變格, 答格 = (簿.新量名('q'), 簿.新量名('q'))
        簿.量名[起格], 簿.量名[率格], 簿.量名[時格] = (Fraction(模['起']), Fraction(模['率']), Fraction(模['時']))
        簿.量名[變格], 簿.量名[答格] = (None, None)
        簿.事實.append(('比較', 'S0.1', 拍, 變格, 率格, 數號, '倍', 時格))
        簿.行角色['S0.1'] = '週期總變動：總變動 = 單位週期量 × 週期數'
        if 型 == '週期增':
            簿.事實.append(('加總', 'S0.2', 拍, 答格, [起格, 變格]))
            簿.行角色['S0.2'] = '累積守恆：最終量 = 起始量 + 總增量'
        else:
            簿.事實.append(('加總', 'S0.2', 拍, 起格, [變格, 答格]))
            簿.行角色['S0.2'] = '消耗守恆：起始量 = 總減量 + 剩餘量'
        簿.問 = 答格
        return None
    if 型 == '直值':
        零格, 值格, 答格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        簿.量名[零格], 簿.量名[值格], 簿.量名[答格] = (Fraction(0), Fraction(模['值']), None)
        簿.事實.append(('加總', 'S0.1', 拍, 答格, [值格, 零格]))
        簿.行角色['S0.1'] = '直接查詢容器數'
        簿.問 = 答格
        return None
    if 型 == '容加散':
        容格, 每格, 散格 = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
        箱總格, 答格 = (簿.新量名('q'), 簿.新量名('q'))
        簿.量名[容格], 簿.量名[每格], 簿.量名[散格] = (Fraction(模['容數']), Fraction(模['每量']), Fraction(模['散量']))
        簿.量名[箱總格], 簿.量名[答格] = (None, None)
        簿.事實.append(('比較', 'S0.1', 拍, 箱總格, 容格, 數號, '倍', 每格))
        簿.行角色['S0.1'] = '容器裝載總量：箱裝總數 = 容器數 × 每容器容量'
        簿.事實.append(('加總', 'S0.2', 拍, 答格, [箱總格, 散格]))
        簿.行角色['S0.2'] = '容器加散裝守恆：總量 = 箱裝總數 + 散裝數'
        簿.問 = 答格
        return None
    if 型 == '報價買餘':
        原格 = 簿.新量名('q')
        簿.量名[原格] = Fraction(模['原錢'])
        花格們: List[str] = []
        for idx_i, (價, 數) in enumerate(模['項們'], 1):
            價g, 數g, 費g = (簿.新量名('q'), 簿.新量名('q'), 簿.新量名('q'))
            簿.量名[價g], 簿.量名[數g], 簿.量名[費g] = (Fraction(價), Fraction(數), None)
            行 = f'S0.{idx_i}'
            簿.事實.append(('比較', 行, 拍, 費g, 價g, 數號, '倍', 數g))
            簿.行角色[行] = '單品採買費用：小計 = 單價 × 數量'
            花格們.append(費g)
        答格 = 簿.新量名('q')
        簿.量名[答格] = None
        末行 = f'S0.{len(花格們) + 1}'
        簿.事實.append(('加總', 末行, 拍, 原格, 花格們 + [答格]))
        簿.行角色[末行] = '採買餘額守恆：原持有金額 = 各項花費 + 剩餘金額'
        簿.問 = 答格
        return None
    return '週容問：未匹配'
