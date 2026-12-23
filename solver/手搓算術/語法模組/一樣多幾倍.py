# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Tuple
_表檔名 = '一樣多幾倍.json'
_編碼 = 'utf-8'
_快表: Optional[Dict] = None

def _載表() -> Dict:
    global _快表
    if _快表 is None:
        徑 = Path(__file__).resolve().parent / _表檔名
        _快表 = json.loads(徑.read_text(encoding=_編碼))
    return _快表

def _動式(表: Dict) -> str:
    return '|'.join(sorted((re.escape(v) for v in 表['持有動作動詞']), key=len, reverse=True))

def _編式(表: Dict, 名: str) -> re.Pattern:
    原式 = 表['式表'][名].replace('{動}', _動式(表))
    return re.compile(原式)

def _是人(名: str, 表: Dict) -> bool:
    if not 名 or 名 in set(表['非人名首詞']):
        return False
    try:
        import 句子成分
        return bool(句子成分.是人名(名))
    except Exception:
        return True

def _解倍(文: str, 表: Dict) -> Optional[str]:
    詞 = ' '.join(文.strip().lower().split())
    if 詞 in set(表['半詞標記']):
        return '半'
    去尾 = re.sub(表['倍字去尾'], '', 詞).strip()
    if 去尾.isdigit():
        值 = int(去尾)
        return str(值) if 值 >= 1 else None
    try:
        import 數詞
        if 去尾 in 數詞.倍數詞:
            倍值 = 數詞.倍數詞[去尾]
            if 倍值 == Fraction(1, 2):
                return '半'
            if isinstance(倍值, int) and 倍值 >= 1:
                return str(倍值)
        整表 = 數詞.整數詞() if callable(getattr(數詞, '整數詞', None)) else {}
        整 = 整表.get(去尾) if isinstance(整表, dict) else None
        if isinstance(整, int) and 整 >= 1:
            return str(整)
    except Exception:
        pass
    return None

def _掃前文持有(句們: List[str], 止位: int, 表: Dict) -> List[Tuple[str, str, bool]]:
    動 = _動式(表)
    式們 = [re.compile(s.replace('{動}', 動)) for s in 表['前置持有掃描']]
    出: List[Tuple[str, str, bool]] = []
    for s in 句們[:止位]:
        for 式 in 式們:
            m = 式.match(s)
            if not m:
                continue
            主 = m.group('主')
            if not _是人(主, 表):
                continue
            美 = m.group('美')
            if 美 is not None:
                出.append((主, 表['美元詞'], True))
            else:
                物 = m.group('物').strip()
                出.append((主, 物, False))
            break
    return 出

def _組句(甲: str, 動: str, 倍標: str, 物: str, 乙: str, 是錢句: bool, 題身用美元: bool, 表: Dict) -> Optional[str]:
    樣 = 表['輸出樣板']
    if 是錢句:
        if 題身用美元 or 動.lower() not in set(表['持有動詞集合']):
            if 倍標 == '半':
                return 樣['半倍可數'].format(甲=甲, 動=動, 物=表['美元詞'], 乙=乙)
            return 樣['整倍可數'].format(甲=甲, 動=動, 倍=倍標, 物=表['美元詞'], 乙=乙)
        if 倍標 == '半':
            return 樣['半倍金錢'].format(甲=甲, 動=動, 錢=表['錢標準詞'], 乙=乙)
        return 樣['整倍金錢'].format(甲=甲, 動=動, 倍=倍標, 錢=表['錢標準詞'], 乙=乙)
    if 倍標 == '半':
        return 樣['半倍可數'].format(甲=甲, 動=動, 物=物, 乙=乙)
    return 樣['整倍可數'].format(甲=甲, 動=動, 倍=倍標, 物=物, 乙=乙)

def _改單句(句們: List[str], 位: int, 題身用美元: bool, 表: Dict) -> Optional[str]:
    句 = 句們[位]
    if re.search(表['禁換詞'], 句, re.I):
        return None
    if re.search(表['非數量同指排除'], 句, re.I):
        return None
    if re.search(表['平分群組排除'], 句, re.I):
        return None
    if re.search(表['次數頻率排除'], 句, re.I):
        return None
    錢集 = set(表['錢名詞'])
    m = _編式(表, '明指同多').match(句)
    if m and _是人(m.group('甲'), 表) and _是人(m.group('乙'), 表) and (m.group('甲') != m.group('乙')):
        return _組句(m.group('甲'), m.group('動'), 表['一值'], m.group('物'), m.group('乙'), False, 題身用美元, 表)
    m = _編式(表, '明指同錢').match(句)
    if m and _是人(m.group('甲'), 表) and _是人(m.group('乙'), 表) and (m.group('甲') != m.group('乙')):
        return _組句(m.group('甲'), m.group('動'), 表['一值'], m.group('錢'), m.group('乙'), True, 題身用美元, 表)
    m = _編式(表, '明指倍詞多').match(句)
    if m and _是人(m.group('甲'), 表) and _是人(m.group('乙'), 表) and (m.group('甲') != m.group('乙')):
        倍標 = _解倍(m.group('倍'), 表)
        if 倍標:
            return _組句(m.group('甲'), m.group('動'), 倍標, m.group('物'), m.group('乙'), False, 題身用美元, 表)
    m = _編式(表, '明指倍詞錢').match(句)
    if m and _是人(m.group('甲'), 表) and _是人(m.group('乙'), 表) and (m.group('甲') != m.group('乙')):
        倍標 = _解倍(m.group('倍'), 表)
        if 倍標:
            return _組句(m.group('甲'), m.group('動'), 倍標, m.group('錢'), m.group('乙'), True, 題身用美元, 表)
    m = _編式(表, '明指字數倍多').match(句)
    if m and _是人(m.group('甲'), 表) and _是人(m.group('乙'), 表) and (m.group('甲') != m.group('乙')):
        倍標 = _解倍(m.group('倍詞'), 表)
        if 倍標:
            return _組句(m.group('甲'), m.group('動'), 倍標, m.group('物'), m.group('乙'), False, 題身用美元, 表)
    m = _編式(表, '明指字數倍錢').match(句)
    if m and _是人(m.group('甲'), 表) and _是人(m.group('乙'), 表) and (m.group('甲') != m.group('乙')):
        倍標 = _解倍(m.group('倍詞'), 表)
        if 倍標:
            return _組句(m.group('甲'), m.group('動'), 倍標, m.group('錢'), m.group('乙'), True, 題身用美元, 表)
    m = _編式(表, '明指同數同量').match(句)
    if m and _是人(m.group('甲'), 表) and _是人(m.group('乙'), 表) and (m.group('甲') != m.group('乙')):
        物 = m.group('物').strip()
        是錢 = 物.lower() in 錢集
        return _組句(m.group('甲'), m.group('動'), 表['一值'], 物, m.group('乙'), 是錢, 題身用美元, 表)
    m = _編式(表, '明指等於乙').match(句)
    if m and _是人(m.group('甲'), 表) and _是人(m.group('乙'), 表) and (m.group('甲') != m.group('乙')):
        物 = m.group('物').strip()
        是錢 = 物.lower() in 錢集
        return _組句(m.group('甲'), m.group('動'), 表['一值'], 物, m.group('乙'), 是錢, 題身用美元, 表)
    m = _編式(表, '明指倍數之物').match(句)
    if m and _是人(m.group('甲'), 表) and _是人(m.group('乙'), 表) and (m.group('甲') != m.group('乙')):
        倍標 = _解倍(m.group('倍'), 表)
        if 倍標:
            物 = m.group('物').strip()
            是錢 = 物.lower() in 錢集
            return _組句(m.group('甲'), m.group('動'), 倍標, 物, m.group('乙'), 是錢, 題身用美元, 表)
    m = _編式(表, '回指同數同量').match(句)
    if m and _是人(m.group('甲'), 表):
        前們 = [x for x in _掃前文持有(句們, 位, 表) if x[0] != m.group('甲')]
        if len(前們) == 1:
            乙, 前物, 前美金 = 前們[0]
            明物 = (m.group('物') or '').strip()
            物 = 明物 or 前物
            是錢 = 物.lower() in 錢集 or (前美金 and (not 明物))
            if not 明物 or 是錢 or 明物.lower() == 前物.lower():
                return _組句(m.group('甲'), m.group('動'), 表['一值'], 物, 乙, 是錢, 題身用美元, 表)
    m = _編式(表, '回指倍那數').match(句)
    if m and _是人(m.group('甲'), 表):
        倍標 = _解倍(m.group('倍'), 表)
        if 倍標:
            前們 = [x for x in _掃前文持有(句們, 位, 表) if x[0] != m.group('甲')]
            if len(前們) == 1:
                乙, 前物, 前美金 = 前們[0]
                明物 = (m.group('物') or '').strip()
                物 = 明物 or 前物
                是錢 = 物.lower() in 錢集 or (前美金 and (not 明物))
                if not 明物 or 是錢 or 明物.lower() == 前物.lower():
                    return _組句(m.group('甲'), m.group('動'), 倍標, 物, 乙, 是錢, 題身用美元, 表)
    m = _編式(表, '並列同數同量').match(句)
    if m and _是人(m.group('甲'), 表) and _是人(m.group('乙'), 表) and (m.group('甲') != m.group('乙')):
        甲, 乙 = (m.group('甲'), m.group('乙'))
        原動 = m.group('動')
        單動 = 表['複轉三單動詞'].get(原動.lower(), 原動)
        物 = m.group('物').strip()
        是錢 = 物.lower() in 錢集
        return _組句(乙, 單動, 表['一值'], 物, 甲, 是錢, 題身用美元, 表)
    return None

def 照題(題: str) -> str:
    表 = _載表()
    if not 題 or 表['換行符'] in 題.strip():
        return 題
    if not re.search(表['快篩'], 題, re.I):
        return 題
    句們 = [s for s in re.split(表['分句'], 題.strip()) if s]
    if len(句們) < 2 or not 句們[-1].endswith(表['問號尾']):
        return 題
    身文 = 表['句連符'].join(句們[:-1])
    題身用美元 = bool(re.search(表['美元正則'], 身文, re.I)) and 表['美金符號'] not in 身文
    新句們 = list(句們)
    有改 = False
    for 位 in range(len(句們) - 1):
        改 = _改單句(新句們, 位, 題身用美元, 表)
        if 改 and 改 != 新句們[位]:
            新句們[位] = 改
            有改 = True
    if not 有改:
        return 題
    return 表['句連符'].join(新句們)
