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
    規: Dict[str, Any] = {'硬幣分表': {}, '鈔票元表': {}, '元分比': 100, '數詞表': {}, '正則': {}}
    for 行 in 路徑.read_text(encoding='utf-8').splitlines():
        行 = 行.strip()
        if not 行:
            continue
        項 = json.loads(行)
        類 = 項.get('類')
        if 類 == '常識_美元面額':
            規['硬幣分表'] = {k.lower(): int(v) for k, v in 項.get('硬幣分表', {}).items()}
            規['鈔票元表'] = {k.lower(): int(v) for k, v in 項.get('鈔票元表', {}).items()}
            規['元分比'] = int(項.get('元分比', 100))
        elif 類 == '數詞表':
            規['數詞表'] = {k.lower(): int(v) for k, v in 項.get('表', {}).items()}
        elif 類 == '正則':
            規['正則'][項['鍵']] = re.compile(項['式'])
    _快取規則 = 規
    return 規

def _詞幹(w: str) -> str:
    s = (w or '').lower().strip()
    if len(s) > 3 and s.endswith('es') and (s[-3] in ('s', 'x', 'z', 'h')):
        return s[:-2]
    if len(s) > 2 and s.endswith('s'):
        return s[:-1]
    return s

def _取數值(文: Optional[str], 數詞表: Dict[str, int]) -> Optional[Fraction]:
    if not 文:
        return None
    s = 文.strip().lower()
    if s in 數詞表:
        return Fraction(數詞表[s])
    try:
        return Fraction(s)
    except Exception:
        return None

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
        數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': '交易'}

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

def _補全數格(讀者: Any, 句們: List[str], 規: Dict[str, Any]) -> None:
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句們)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)

def _乘(簿: Any, 拍: int, 甲: str, 乙: str, 數號: str, 註: str) -> str:
    積 = _新未知(簿)
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 序, 拍, 積, 甲, 數號, '倍', 乙))
    簿.行角色[序] = 註
    return 積

def _和(簿: Any, 拍: int, 總: str, 項列: List[str], 註: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 序, 拍, 總, 項列))
    簿.行角色[序] = 註

def _解析整題(句們: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if len(句們) < 2:
        return None
    正 = 規['正則']
    全文 = ' '.join(句們)
    if 正['模糊詞'].search(全文):
        return None
    身 = 句們[:-1]
    問 = 句們[-1].strip()
    數詞表 = 規['數詞表']
    if not 正['非硬幣四分'].search(全文):
        身文 = ' '.join(身)
        面項: List[Tuple[Fraction, Fraction, str]] = []
        for m in 正['面額項'].finditer(身文):
            數 = _取數值(m.group(1), 數詞表)
            if 數 is None or 數 <= 0:
                continue
            if m.group(2):
                鍵 = m.group(2).lower().strip()
                率 = 規['硬幣分表'].get(鍵)
                if 率 is not None:
                    面項.append((數, Fraction(率), '分'))
            elif m.group(3):
                鍵 = m.group(3).lower().strip()
                率 = 規['鈔票元表'].get(鍵)
                if 率 is not None:
                    面項.append((數, Fraction(率), '元'))
            elif m.group(4):
                面項.append((數, Fraction(m.group(4)), '元'))
        if 面項 and 正['面額持有首句'].match(身[0]) and (正['面額問分'].match(問) or 正['面額問元'].match(問)):
            問單位 = '分' if 正['面額問分'].match(問) else '元'
            if len(身) == 1 and (not 正['面額持有禁詞'].search(全文)) and (not 正['問剩餘'].search(問)):
                if len(面項) >= len(正['取數'].findall(身[0])):
                    return {'型': '面額總計', '項': 面項, '問單位': 問單位}
    if len(身) == 2:
        m價 = 正['雙品價目句'].match(身[0])
        m買 = 正['雙品購買付句'].match(身[1])
        if m價 and m買:
            p1 = Fraction(m價.group(2) or m價.group(3))
            p2 = Fraction(m價.group(5) or m價.group(6))
            價表 = {_詞幹(m價.group(1)): p1, _詞幹(m價.group(4)): p2}
            w1, w2 = (_詞幹(m買.group(2)), _詞幹(m買.group(4)))
            if w1 in 價表 and w2 in 價表:
                n1, n2 = (Fraction(m買.group(1)), Fraction(m買.group(3)))
                付文 = m買.group(5) or m買.group(6)
                if 付文 and 正['問剩餘'].search(問):
                    return {'型': '雙品找零', 'n1': n1, 'p1': 價表[w1], 'n2': n2, 'p2': 價表[w2], '付': Fraction(付文)}
                if not 付文 and 正['問總價'].match(問):
                    return {'型': '雙品總價', 'n1': n1, 'p1': 價表[w1], 'n2': n2, 'p2': 價表[w2]}
    m票 = 正['門票價句'].match(身[0])
    if m票:
        成人價 = Fraction(m票.group(1) or m票.group(2))
        兒童半價 = bool(m票.group(5))
        兒童價 = None if 兒童半價 else Fraction(m票.group(3) or m票.group(4))
        人數文 = ' '.join(身[1:]) + ' ' + 問
        m人 = 正['門票人數句'].search(人數文)
        if m人 and 正['問總價'].match(問):
            return {'型': '門票合計', '成數': Fraction(m人.group(1)), '童數': Fraction(m人.group(2)), '成價': 成人價, '童價': 兒童價, '童半': 兒童半價}
    if len(身) == 2:
        m反 = 正['門票反推句'].match(身[0])
        m單 = 正['單票價句'].match(身[1])
        m問單 = 正['問門票單價'].match(問)
        if m反 and m單 and m問單:
            已知類 = '成' if m單.group(1).lower().startswith('a') else '童'
            問類 = '成' if m問單.group(1).lower().startswith('a') else '童'
            if 已知類 != 問類:
                return {'型': '門票反推', '成數': Fraction(m反.group(1)), '童數': Fraction(m反.group(2)), '總付': Fraction(m反.group(3) or m反.group(4)), '已知類': 已知類, '已知價': Fraction(m單.group(2) or m單.group(3))}
    m買送 = 正['買送句'].search(' '.join(身))
    m送問 = 正['買送問'].match(問)
    if m買送 and m送問:
        單價 = Fraction(m買送.group(1) or m買送.group(2))
        買數 = _取數值(m買送.group(3), 數詞表)
        送數 = _取數值(m買送.group(4), 數詞表)
        目標數 = Fraction(m送問.group(1))
        if 買數 and 送數 and (買數 > 0) and (送數 > 0) and (目標數 > 0):
            組長 = 買數 + 送數
            if 目標數 % 組長 == 0:
                return {'型': '買送', '單價': 單價, '買數': 買數, '送數': 送數, '目標數': 目標數}
    if len(身) == 2:
        m包 = 正['包裝單件對比'].match(身[0])
        m單 = 正['單件價句'].match(身[1])
        if m包 and m單 and (_詞幹(m包.group(2)) == _詞幹(m單.group(1))) and 正['問省多少'].match(問):
            return {'型': '包裝省額', '包數': Fraction(m包.group(1)), '包價': Fraction(m包.group(3) or m包.group(4)), '單價': Fraction(m單.group(2) or m單.group(3))}
        m店1 = 正['兩店單價句'].match(身[0])
        m店2 = 正['兩店單價句'].match(身[1])
        m店問 = 正['兩店省問'].match(問)
        if m店1 and m店2 and m店問:
            if _詞幹(m店1.group(2)) == _詞幹(m店2.group(2)) == _詞幹(m店問.group(2)):
                店價 = {m店1.group(1).upper(): Fraction(m店1.group(3) or m店1.group(4)), m店2.group(1).upper(): Fraction(m店2.group(3) or m店2.group(4))}
                低店, 高店 = (m店問.group(3).upper(), m店問.group(4).upper())
                if 低店 in 店價 and 高店 in 店價 and (店價[高店] >= 店價[低店]):
                    return {'型': '兩店省額', '數': Fraction(m店問.group(1)), '高價': 店價[高店], '低價': 店價[低店]}
    if len(身) == 2:
        m目 = 正['目標差額句1'].match(身[0])
        m已 = 正['已存句'].match(身[1])
        m週 = 正['週期存句'].match(身[1])
        if m目 and m已 and 正['問還缺存'].match(問):
            目標 = Fraction(m目.group(1) or m目.group(2))
            已有 = Fraction(m已.group(1) or m已.group(2))
            if 目標 >= 已有:
                return {'型': '儲蓄還缺', '目標': 目標, '已有': 已有}
        if m目 and m週 and 正['問還缺存'].match(問):
            if _詞幹(m週.group(3)) == _詞幹(m週.group(5)):
                return {'型': '週期還缺', '目標': Fraction(m目.group(1) or m目.group(2)), '單期': Fraction(m週.group(1) or m週.group(2)), '期數': Fraction(m週.group(4))}
        m現 = 正['已存句'].match(身[0])
        m買目 = 正['現有加買目標'].match(身[1])
        m天問 = 正['問存幾天'].match(問)
        if m現 and m買目 and m天問:
            if _詞幹(m天問.group(3)) == _詞幹(m天問.group(4)):
                目標 = Fraction(m買目.group(1) or m買目.group(2))
                已有 = Fraction(m現.group(1) or m現.group(2))
                單期 = Fraction(m天問.group(1) or m天問.group(2))
                if 目標 >= 已有 and 單期 > 0:
                    return {'型': '存幾天', '目標': 目標, '已有': 已有, '單期': 單期}
    return None

def 交易面額句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    句們 = _取原句列(讀者, 規)
    if _解析整題(句們, 規) is None:
        return '交易面額句：非本模組題型'
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 交易面額問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = _取原句列(讀者, 規)
    模 = _解析整題(句們, 規)
    if 模 is None:
        return '交易面額問：非本模組題型'
    簿 = 讀者.簿
    _補全數格(讀者, 句們, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    拍 = 0
    元分比 = _新常數(簿, Fraction(規['元分比']))
    型 = 模['型']
    if 型 in ('面額總計', '面額消費'):
        分項們: List[str] = []
        元項們: List[str] = []
        for 數, 率, 單位 in 模['項']:
            數格 = _新常數(簿, 數)
            率格 = _新常數(簿, 率)
            小計 = _乘(簿, 拍, 數格, 率格, 數號, '面額展開：數量 × 面額')
            if 單位 == '分':
                分項們.append(小計)
            else:
                元項們.append(小計)
        目標項們: List[str] = []
        if 模['問單位'] == '分':
            目標項們.extend(分項們)
            for 元格 in 元項們:
                目標項們.append(_乘(簿, 拍, 元格, 元分比, 數號, '元轉分：元 × 100'))
        else:
            目標項們.extend(元項們)
            for 分格 in 分項們:
                轉元 = _新未知(簿)
                序 = f'S0.{len(簿.事實) + 1}'
                簿.事實.append(('比較', 序, 拍, 分格, 轉元, 數號, '倍', 元分比))
                簿.行角色[序] = '分轉元：分 = 元 × 100'
                目標項們.append(轉元)
        總值 = 目標項們[0] if len(目標項們) == 1 else _新未知(簿)
        if len(目標項們) > 1:
            _和(簿, 拍, 總值, 目標項們, '面額總值守恆')
        if 型 == '面額總計':
            簿.問 = 總值
            return None
        花值, 花單位 = 模['花費']
        花格 = _新常數(簿, 花值)
        if 花單位 != 模['問單位']:
            if 模['問單位'] == '分':
                花格 = _乘(簿, 拍, 花格, 元分比, 數號, '花費元轉分')
            else:
                轉花 = _新未知(簿)
                序 = f'S0.{len(簿.事實) + 1}'
                簿.事實.append(('比較', 序, 拍, 花格, 轉花, 數號, '倍', 元分比))
                簿.行角色[序] = '花費分轉元'
                花格 = 轉花
        剩餘 = _新未知(簿)
        _和(簿, 拍, 總值, [花格, 剩餘], '交易餘額守恆：總值 = 花費 + 剩餘')
        簿.問 = 剩餘
        return None
    if 型 in ('雙品總價', '雙品找零'):
        小1 = _乘(簿, 拍, _新常數(簿, 模['n1']), _新常數(簿, 模['p1']), 數號, '品1小計')
        小2 = _乘(簿, 拍, _新常數(簿, 模['n2']), _新常數(簿, 模['p2']), 數號, '品2小計')
        總價 = _新未知(簿)
        _和(簿, 拍, 總價, [小1, 小2], '雙品總價守恆')
        if 型 == '雙品總價':
            簿.問 = 總價
            return None
        找零 = _新未知(簿)
        _和(簿, 拍, _新常數(簿, 模['付']), [總價, 找零], '付款找零守恆：實付 = 總價 + 找零')
        簿.問 = 找零
        return None
    if 型 == '門票合計':
        成價格 = _新常數(簿, 模['成價'])
        if 模['童半']:
            童價格 = _新未知(簿)
            序 = f'S0.{len(簿.事實) + 1}'
            簿.事實.append(('比較', 序, 拍, 成價格, 童價格, 數號, '倍', _新常數(簿, Fraction(2))))
            簿.行角色[序] = '兒童半價：成人價 = 兒童價 × 2'
        else:
            童價格 = _新常數(簿, 模['童價'])
        成小 = _乘(簿, 拍, _新常數(簿, 模['成數']), 成價格, 數號, '成人票小計')
        童小 = _乘(簿, 拍, _新常數(簿, 模['童數']), 童價格, 數號, '兒童票小計')
        總價 = _新未知(簿)
        _和(簿, 拍, 總價, [成小, 童小], '門票總價守恆')
        簿.問 = 總價
        return None
    if 型 == '門票反推':
        未知單價 = _新未知(簿)
        已知單價 = _新常數(簿, 模['已知價'])
        if 模['已知類'] == '童':
            成小 = _乘(簿, 拍, _新常數(簿, 模['成數']), 未知單價, 數號, '成人票小計')
            童小 = _乘(簿, 拍, _新常數(簿, 模['童數']), 已知單價, 數號, '兒童票小計')
        else:
            成小 = _乘(簿, 拍, _新常數(簿, 模['成數']), 已知單價, 數號, '成人票小計')
            童小 = _乘(簿, 拍, _新常數(簿, 模['童數']), 未知單價, 數號, '兒童票小計')
        _和(簿, 拍, _新常數(簿, 模['總付']), [成小, 童小], '門票總付守恆')
        簿.問 = 未知單價
        return None
    if 型 == '買送':
        買格 = _新常數(簿, 模['買數'])
        送格 = _新常數(簿, 模['送數'])
        組長 = _新未知(簿)
        _和(簿, 拍, 組長, [買格, 送格], '買送組長 = 買數 + 送數')
        組數 = _新未知(簿)
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序, 拍, _新常數(簿, 模['目標數']), 組數, 數號, '倍', 組長))
        簿.行角色[序] = '組數守恆：目標數 = 組數 × 組長'
        付件 = _乘(簿, 拍, 組數, 買格, 數號, '付費件數 = 組數 × 買數')
        總價 = _乘(簿, 拍, 付件, _新常數(簿, 模['單價']), 數號, '總價 = 付費件數 × 單價')
        簿.問 = 總價
        return None
    if 型 == '包裝省額':
        單買總 = _乘(簿, 拍, _新常數(簿, 模['包數']), _新常數(簿, 模['單價']), 數號, '單買總價')
        省額 = _新未知(簿)
        _和(簿, 拍, 單買總, [_新常數(簿, 模['包價']), 省額], '包裝省額守恆')
        簿.問 = 省額
        return None
    if 型 == '兩店省額':
        高總 = _乘(簿, 拍, _新常數(簿, 模['數']), _新常數(簿, 模['高價']), 數號, '高價店總價')
        低總 = _乘(簿, 拍, _新常數(簿, 模['數']), _新常數(簿, 模['低價']), 數號, '低價店總價')
        省額 = _新未知(簿)
        _和(簿, 拍, 高總, [低總, 省額], '比價省額守恆')
        簿.問 = 省額
        return None
    if 型 == '儲蓄還缺':
        還缺 = _新未知(簿)
        _和(簿, 拍, _新常數(簿, 模['目標']), [_新常數(簿, 模['已有']), 還缺], '儲蓄目標守恆')
        簿.問 = 還缺
        return None
    if 型 == '週期還缺':
        已存 = _乘(簿, 拍, _新常數(簿, 模['期數']), _新常數(簿, 模['單期']), 數號, '週期已存')
        還缺 = _新未知(簿)
        _和(簿, 拍, _新常數(簿, 模['目標']), [已存, 還缺], '週期儲蓄差額守恆')
        簿.問 = 還缺
        return None
    if 型 == '存幾天':
        還缺 = _新未知(簿)
        _和(簿, 拍, _新常數(簿, 模['目標']), [_新常數(簿, 模['已有']), 還缺], '目標差額守恆')
        期數 = _新未知(簿)
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 序, 拍, 還缺, 期數, 數號, '倍', _新常數(簿, 模['單期'])))
        簿.行角色[序] = '需存期數：還缺 = 期數 × 單期儲蓄'
        簿.問 = 期數
        return None
    return '交易面額問：未支援子型'
