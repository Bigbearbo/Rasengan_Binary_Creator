# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
_快取規則: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    起點 = Path(__file__).resolve().parent
    for 目錄 in (起點, 起點.parent, Path.cwd()):
        p = 目錄 / 檔名
        if p.is_file():
            return p
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    p = _找檔案('單價查詢與倍比平分_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '數詞表': {}, '同類組': [], '價子句': [], '價干擾': None, '切分切': None, '平分句': [], '倍比句': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '尾規':
                規['尾規'] = 項.get('規則') or []
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '數詞表':
                規['數詞表'] = {k.lower(): int(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '同類組':
                規['同類組'] = [{w.lower() for w in g} for g in 項.get('表') or []]
            elif 組 == '價子句':
                規['價子句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '價干擾':
                規['價干擾'] = re.compile(項['正則'])
            elif 組 == '切分切':
                規['切分切'] = re.compile(項['正則'])
            elif 組 == '平分句':
                規['平分句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '倍比句':
                規['倍比句'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = ' '.join((w or '').strip().lower().split())
    if w in 規['不規則']:
        return 規['不規則'][w]
    for 尾, 切, 補 in 規['尾規']:
        if len(w) > 切 + 1 and w.endswith(尾):
            if 尾 == 's' and len(w) >= 2 and (w[-2] == 's'):
                continue
            return w[:-切] + 補
    return w

def _可比類(a: str, b: str, 規: Dict[str, Any]) -> bool:
    if a == b:
        return True
    ta, tb = (a.split(), b.split())
    if len(ta) >= 2 and len(tb) >= 2 and (_幹(ta[-1], 規) == _幹(tb[-1], 規)):
        return True
    for g in 規['同類組']:
        if a in g and b in g:
            return True
    return False

def _數值(s: str, 規: Dict[str, Any]) -> Optional[Fraction]:
    sc = (s or '').strip().lower()
    if sc in 規['數詞表']:
        return Fraction(規['數詞表'][sc])
    try:
        return Fraction(sc)
    except Exception:
        return None

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _清帳(讀者: Any) -> None:
    簿 = 讀者.簿
    簿.事實.clear()
    if hasattr(簿, '率量') and isinstance(簿.率量, dict):
        簿.率量.clear()
    if hasattr(讀者, '未接'):
        讀者.未接 = set()

def _寫乘(簿: Any, t: int, 甲格: str, 乙格: str, 物號: str) -> str:
    積格 = _新未知(簿)
    編 = f'M.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 積格, 甲格, 物號, '倍', 乙格))
    return 積格

def _寫除(簿: Any, t: int, 總格: str, 除格: str, 物號: str) -> str:
    商格 = _新未知(簿)
    編 = f'D.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 總格, 商格, 物號, '倍', 除格))
    return 商格

def _寫減(簿: Any, t: int, 總格: str, 減格: str) -> str:
    餘格 = _新未知(簿)
    編 = f'S.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 總格, [減格, 餘格]))
    return 餘格

def _寫加(簿: Any, t: int, 格列: List[str]) -> str:
    和格 = _新未知(簿)
    編 = f'A.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 和格, 格列))
    return 和格

def 單價倍分句(讀者: Any, i: int, 句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '單價倍分句：句數不足'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '單價倍分句：問句不屬本模組'
    sc = (句 or '').strip()
    if not sc or (規['模糊式'] and 規['模糊式'].search(sc)):
        return '單價倍分句：跳過'
    命中 = any((式.match(sc) for _, 式 in 規['平分句'] + 規['倍比句']))
    if not 命中 and 規['價干擾'] and 規['價干擾'].match(sc):
        命中 = True
    if not 命中 and 規['切分切']:
        段們 = [x.strip().rstrip('.') for x in 規['切分切'].split(sc.rstrip('.')) if x.strip()]
        if 段們 and all((any((式.match(d) for _, 式 in 規['價子句'])) for d in 段們)):
            命中 = True
    if not 命中:
        return '單價倍分句：不符'
    簿 = 讀者.簿
    有數 = False
    for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', sc):
        有數 = True
        位 = nm.start(1)
        if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
            continue
        名 = 簿.新量名('q')
        值 = Fraction(nm.group(1))
        簿.量名[名] = 值
        while (i, 位) in 簿.數格:
            位 += 1
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '價倍'}
        if hasattr(讀者, '未接'):
            讀者.未接.add(名)
    if not 有數 and hasattr(讀者, '未接'):
        名 = _新未知(簿)
        讀者.未接.add(名)
    return None

def _解單價(讀者: Any, 身們: List[str], 問型: str, m_問: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    價表: Dict[str, tuple] = {}
    for s in 身們:
        if 規['價干擾'] and 規['價干擾'].match(s):
            m_buy = next((式.match(s.rstrip('.')) for 型, 式 in 規['價子句'] if 型 == '買多總價'), None)
            if not m_buy:
                continue
        段們 = [x.strip().rstrip('.') for x in 規['切分切'].split(s.rstrip('.')) if x.strip()] if 規['切分切'] else [s.rstrip('.')]
        for d in 段們:
            對上 = False
            for 型, 式 in 規['價子句']:
                m = 式.match(d)
                if not m:
                    continue
                對上 = True
                if 型 == '單件價':
                    價表[_幹(m.group(1), 規)] = (Fraction(m.group(2)), Fraction(1))
                elif 型 == '一打價':
                    價表[_幹(m.group(1), 規)] = (Fraction(m.group(2)), Fraction(12))
                elif 型 == '多件價':
                    if _幹(m.group(1), 規) != _幹(m.group(4), 規):
                        return '單價倍分問：多件價品名不符'
                    價表[_幹(m.group(1), 規)] = (Fraction(m.group(2)), Fraction(m.group(3)))
                elif 型 == '買多總價':
                    價表[_幹(m.group(2), 規)] = (Fraction(m.group(3)), Fraction(m.group(1)))
                break
            if not 對上:
                return '單價倍分問：含非支援單價句型'
    if not 價表:
        return '單價倍分問：無單價資訊'
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')

    def _取單價格(物幹: str) -> Optional[str]:
        if 物幹 not in 價表:
            return None
        總價, 件數 = 價表[物幹]
        if 件數 == 1:
            return _寫加(簿, t, [_新常數(簿, 總價), _新常數(簿, Fraction(0))])
        return _寫除(簿, t, _新常數(簿, 總價), _新常數(簿, 件數), 物號)
    if 問型 == '問單價':
        問物 = _幹(m_問.group(1), 規)
        if 問物 not in 價表:
            return '單價倍分問：所問物品不在價目表中'
        _清帳(讀者)
        格 = _取單價格(問物)
        if m_問.group(2):
            格 = _寫乘(簿, t, 格, _新常數(簿, Fraction(100)), 物號)
        簿.問 = 格
    elif 問型 == '問多件價':
        件數 = Fraction(m_問.group(1))
        問物 = _幹(m_問.group(2), 規)
        if 問物 not in 價表:
            return '單價倍分問：所問物品不在價目表中'
        _清帳(讀者)
        單格 = _取單價格(問物)
        簿.問 = _寫乘(簿, t, 單格, _新常數(簿, 件數), 物號)
    elif 問型 == '問價差':
        物1, 物2 = (_幹(m_問.group(1), 規), _幹(m_問.group(2), 規))
        if 物1 not in 價表 or 物2 not in 價表:
            return '單價倍分問：價差物品不在價目表中'
        _清帳(讀者)
        簿.問 = _寫減(簿, t, _取單價格(物1), _取單價格(物2))
    else:
        return '單價倍分問：單價問型不符'
    return None

def _解平分(讀者: Any, 身們: List[str], 問型: str, m_問: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')
    if 問型 == '問每杯量' and len(身們) == 2:
        m1 = 規['平分句'][1][1].match(身們[0])
        m2 = 規['平分句'][2][1].match(身們[1])
        if m1 and m2 and (_幹(m2.group(2), 規) == _幹(m_問.group(2), 規)):
            _清帳(讀者)
            簿.問 = _寫除(簿, t, _新常數(簿, Fraction(m1.group(1))), _新常數(簿, Fraction(m2.group(1))), 物號)
            return None
        return '單價倍分問：倒平分句型不符'
    if 問型 == '問份分數':
        m1 = 規['平分句'][0][1].match(身們[0])
        if not m1 or _幹(m1.group(1), 規) != _幹(m_問.group(1), 規):
            return '單價倍分問：整平分句型不符'
        人數 = _數值(m1.group(2), 規)
        原角 = _幹(m1.group(3), 規)
        if not 人數 or 人數 <= 0:
            return '單價倍分問：人數無效'
        if len(身們) == 1:
            問每角 = m_問.group(2)
            if not 問每角 or _幹(問每角, 規) != 原角:
                return '單價倍分問：平分角色不符'
            _清帳(讀者)
            簿.問 = _寫除(簿, t, _新常數(簿, Fraction(1)), _新常數(簿, 人數), 物號)
            return None
        if len(身們) == 2:
            m_多 = 規['平分句'][3][1].match(身們[1])
            if m_多:
                份數 = _數值(m_多.group(1), 規)
                收角 = _幹(m_多.group(3), 規)
                問收角 = _幹(m_問.group(3) or '', 規)
                if not 份數 or 份數 <= 0 or 份數 > 人數 or (問收角 != 收角):
                    return '單價倍分問：給份人數或角色無效'
                _清帳(讀者)
                每份 = _寫除(簿, t, _新常數(簿, Fraction(1)), _新常數(簿, 人數), 物號)
                簿.問 = _寫乘(簿, t, 每份, _新常數(簿, 份數), 物號)
                return None
            m_半 = 規['平分句'][4][1].match(身們[1])
            if m_半:
                收角 = _幹(m_半.group(1), 規)
                問收角 = _幹(m_問.group(3) or '', 規)
                if 問收角 != 收角:
                    return '單價倍分問：給半角色不符'
                _清帳(讀者)
                每份 = _寫除(簿, t, _新常數(簿, Fraction(1)), _新常數(簿, 人數), 物號)
                簿.問 = _寫乘(簿, t, 每份, _新常數(簿, Fraction(1, 2)), 物號)
                return None
            m_吃 = 規['平分句'][5][1].match(身們[1])
            if m_吃 and m_問.group(4):
                分, 母 = (int(m_吃.group(1)), int(m_吃.group(2)))
                if 母 <= 0 or 分 <= 0 or 分 > 母:
                    return '單價倍分問：吃分無效'
                _清帳(讀者)
                每份 = _寫除(簿, t, _新常數(簿, Fraction(1)), _新常數(簿, 人數), 物號)
                每人吃 = _寫乘(簿, t, 每份, _新常數(簿, Fraction(分, 母)), 物號)
                簿.問 = _寫乘(簿, t, 每人吃, _新常數(簿, 人數), 物號)
                return None
    return '單價倍分問：平分結構不符'

def _解倍比(讀者: Any, 身們: List[str], m_問: re.Match, 規: Dict[str, Any]) -> Optional[str]:
    簿 = 讀者.簿
    t = 1
    物號 = 簿.物號('ml')
    類表: Dict[str, Fraction] = {}
    人表: Dict[tuple, Fraction] = {}
    for sc in 身們:
        對上 = False
        for 型, 式 in 規['倍比句']:
            m = 式.match(sc)
            if not m:
                continue
            對上 = True
            if 型 == '有兩類':
                類表[_幹(m.group(2), 規)] = Fraction(m.group(1))
                類表[_幹(m.group(4), 規)] = Fraction(m.group(3))
            elif 型 == '兩人有':
                人表[m.group(1).lower(), _幹(m.group(3), 規)] = Fraction(m.group(2))
                人表[m.group(4).lower(), _幹(m.group(6), 規)] = Fraction(m.group(5))
            elif 型 == '單類有':
                類表[_幹(m.group(2), 規)] = Fraction(m.group(1))
            elif 型 == '單人有':
                人表[m.group(1).lower(), _幹(m.group(3), 規)] = Fraction(m.group(2))
            break
        if not 對上:
            return '單價倍分問：含非支援倍比句型'
    if m_問.group(2) and 類表:
        問1, 問2 = (_幹(m_問.group(1), 規), _幹(m_問.group(2), 規))
        if 問1 in 類表 and 問2 in 類表 and (類表[問2] > 0) and _可比類(問1, 問2, 規):
            _清帳(讀者)
            簿.問 = _寫除(簿, t, _新常數(簿, 類表[問1]), _新常數(簿, 類表[問2]), 物號)
            return None
    if m_問.group(3) and m_問.group(4) and 人表:
        問物, 問1, 問2 = (_幹(m_問.group(1), 規), m_問.group(3).lower(), m_問.group(4).lower())
        k1, k2 = ((問1, 問物), (問2, 問物))
        if k1 in 人表 and k2 in 人表 and (人表[k2] > 0):
            _清帳(讀者)
            簿.問 = _寫除(簿, t, _新常數(簿, 人表[k1]), _新常數(簿, 人表[k2]), 物號)
            return None
    return '單價倍分問：倍比對象不符'

def 單價倍分問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if len(句們) < 2:
        return '單價倍分問：句數不足'
    問 = (問句 or '').strip()
    身們 = [(s or '').strip() for s in 句們[:-1] if (s or '').strip()]
    if not 身們 or any((規['模糊式'] and 規['模糊式'].search(s) for s in 身們)):
        return '單價倍分問：含模糊量詞'
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if not m:
            continue
        if 型 in ('問單價', '問多件價', '問價差'):
            return _解單價(讀者, 身們, 型, m, 規)
        if 型 in ('問份分數', '問每杯量'):
            return _解平分(讀者, 身們, 型, m, 規)
        if 型 == '問幾倍':
            return _解倍比(讀者, 身們, m, 規)
    return '單價倍分問：問句不符'
