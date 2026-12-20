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
    p = _找檔案('集合比較與意圖轉移_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '尾規': [], '不規則': {}, '上位表': {}, '反子集': {}, '分數詞': {}, '句型們': [], '問殼們': []}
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
            elif 組 == '上位詞表':
                規['上位表'] = {k.lower(): {x.lower() for x in v} for k, v in (項.get('表') or {}).items()}
            elif 組 == '反子集表':
                規['反子集'] = {k.lower(): v.lower() for k, v in (項.get('表') or {}).items()}
            elif 組 == '分數詞表':
                規['分數詞'] = {k.lower(): Fraction(v) for k, v in (項.get('表') or {}).items()}
            elif 組 == '句型':
                規['句型們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = (w or '').strip().lower()
    if w in 規['不規則']:
        return 規['不規則'][w]
    for 尾, 切, 補 in 規['尾規']:
        if len(w) > 切 + 1 and w.endswith(尾):
            if 尾 == 's' and len(w) >= 2 and (w[-2] == 's'):
                continue
            return w[:-切] + 補
    return w

def _規片語(s: str, 規: Dict[str, Any]) -> str:
    詞 = (s or '').strip().lower().split()
    if not 詞:
        return ''
    return ' '.join(詞[:-1] + [_幹(詞[-1], 規)])

def _同類可比(ka: str, kb: str, 規: Dict[str, Any]) -> bool:
    ha, hb = (_頭幹(ka, 規), _頭幹(kb, 規))
    if ha == hb:
        return True
    for 子集 in 規['上位表'].values():
        if ha in 子集 and hb in 子集:
            return True
    return False

def _頭幹(s: str, 規: Dict[str, Any]) -> str:
    詞 = (s or '').strip().lower().split()
    return _幹(詞[-1], 規) if 詞 else ''

def _解析分數(文: str, 規: Dict[str, Any]) -> Fraction:
    w = ' '.join((文 or '').strip().lower().split())
    if w in 規['分數詞']:
        return 規['分數詞'][w]
    return Fraction(w)

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _寫乘(簿: Any, t: int, 甲格: str, 乙格: str, 物號: str) -> str:
    積格 = _新未知(簿)
    編 = f'M.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 積格, 甲格, 物號, '倍', 乙格))
    return 積格

def _寫除(簿: Any, t: int, 被除格: str, 除數格: str, 物號: str) -> str:
    商格 = _新未知(簿)
    編 = f'D.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 被除格, 商格, 物號, '倍', 除數格))
    return 商格

def _寫差(簿: Any, t: int, 大格: str, 小格: str, 物號: str) -> str:
    差格 = _新未知(簿)
    編 = f'S.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, t, 大格, 小格, 物號, '差', 差格))
    return 差格

def _寫和(簿: Any, t: int, 格列: List[str]) -> str:
    if len(格列) == 1:
        return 格列[0]
    和格 = _新未知(簿)
    編 = f'A.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, t, 和格, 格列))
    return 和格

def _補登漏數(讀者: Any) -> None:
    簿 = 讀者.簿
    句們 = getattr(讀者, '句們', []) or []
    for i, s in enumerate(句們[:-1]):
        for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', s or ''):
            位 = nm.start(1)
            if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
                continue
            名 = 簿.新量名('q')
            值 = Fraction(nm.group(1))
            簿.量名[名] = 值
            while (i, 位) in 簿.數格:
                位 += 1
            簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': '集意補登'}

def _題含本模組線索(句們: List[str], 規: Dict[str, Any]) -> bool:
    for s in 句們[:-1]:
        sc = (s or '').strip()
        for 型, 式 in 規['句型們']:
            if 型 in ('雙集初始', '總含子集總', '總含子集分', '欲買賣', '欲烤容', '未來承諾', '計畫目標', '各給'):
                if 式.match(sc):
                    return True
    return False

def 集意轉移句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    句們 = getattr(讀者, '句們', []) or []
    if not 句們:
        return '集意轉移句：無問句'
    問 = (句們[-1] or '').strip()
    if not any((式.match(問) for _, 式 in 規['問殼們'])):
        return '集意轉移句：問句不屬本模組'
    if not _題含本模組線索(句們, 規):
        return '集意轉移句：題身無本模組線索'
    sc = (s or '').strip()
    if 規['模糊式'] and 規['模糊式'].search(sc):
        return '集意轉移句：含模糊量詞'
    for 型, 式 in 規['句型們']:
        if 式.match(sc):
            簿 = 讀者.簿
            for nm in re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', sc):
                位 = nm.start(1)
                if any((si == i and abs(sp - 位) <= 1 for si, sp in 簿.數格)):
                    continue
                名 = 簿.新量名('q')
                值 = Fraction(nm.group(1))
                簿.量名[名] = 值
                while (i, 位) in 簿.數格:
                    位 += 1
                簿.數格[i, 位] = {'格': 名, '值': 值, '文': nm.group(1), '主': '', '物': '數', '角色': 型}
            return None
    return '集意轉移句：未對上句型'

def 集意轉移問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    問 = (問句 or '').strip()
    if not 問:
        return '集意轉移問：空問句'
    句們 = getattr(讀者, '句們', []) or []
    if not _題含本模組線索(句們, 規):
        return '集意轉移問：題身無本模組線索'
    命中型 = None
    m_hit = None
    for 型, 式 in 規['問殼們']:
        m = 式.match(問)
        if m:
            命中型 = 型
            m_hit = m
            break
    if not 命中型 or m_hit is None:
        return '集意轉移問：非支援問殼'
    簿 = 讀者.簿
    t = getattr(讀者, 't', 0)
    物號 = 簿.物號('量')
    簿.物註[物號] = '可分'
    if 命中型 in ('問集倍', '問集百分', '問集差多', '問集差勝', '問集總'):
        集量: Dict[str, str] = {}
        集序: List[str] = []
        總數格: Optional[str] = None
        總類: Optional[str] = None
        地點: Optional[str] = None
        for s in 句們[:-1]:
            sc = (s or '').strip()
            if not sc:
                continue
            if 規['模糊式'] and 規['模糊式'].search(sc):
                return '集意轉移問：含模糊量詞'
            命中 = False
            for 型, 式 in 規['句型們']:
                if 型 not in ('雙集初始', '總含子集總', '總含子集分', '集採減', '無關染色'):
                    continue
                m = 式.match(sc)
                if not m:
                    continue
                命中 = True
                if 型 == '雙集初始':
                    k1 = _規片語(m.group(2), 規)
                    k2 = _規片語(m.group(4), 規)
                    集量[k1] = _新常數(簿, Fraction(m.group(1)))
                    集量[k2] = _新常數(簿, Fraction(m.group(3)))
                    集序.extend([k1, k2])
                    if m.group(5):
                        地點 = _幹(m.group(5), 規)
                elif 型 == '總含子集總':
                    g0 = _新常數(簿, Fraction(m.group(1)))
                    k0 = _規片語(m.group(2), 規)
                    總數格 = g0
                    總類 = _幹(m.group(2), 規)
                    if m.group(3):
                        地點 = _幹(m.group(3), 規)
                    if k0 not in 集量:
                        集量[k0] = g0
                        集序.append(k0)
                elif 型 == '總含子集分' and 總數格:
                    集量.clear()
                    集序.clear()
                    k1 = _規片語(m.group(2), 規)
                    g1 = _新常數(簿, Fraction(m.group(1)))
                    集量[k1] = g1
                    集序.append(k1)
                    反 = 規['反子集'].get(k1)
                    if 反:
                        集量[反] = _寫差(簿, t, 總數格, g1, 物號)
                        集序.append(反)
                elif 型 == '集採減':
                    k = _規片語(m.group(2), 規)
                    if k not in 集量:
                        return '集意轉移問：採減對象不在場上'
                    集量[k] = _寫差(簿, t, 集量[k], _新常數(簿, Fraction(m.group(1))), 物號)
                elif 型 == '無關染色':
                    pass
                break
            if not 命中:
                return '集意轉移問：集合題含非支援句型'
        if len(集量) < 2:
            return '集意轉移問：集合不足兩項'
        if 命中型 == '問集總':
            問物 = _幹(m_hit.group(1), 規)
            頭集 = {_頭幹(k, 規) for k in 集序}
            合上位 = 規['上位表'].get(問物, set())
            if 頭集 != {問物} and (not 頭集.issubset(合上位)):
                return '集意轉移問：問物非所有子集之上位或同類'
            簿.問 = _寫和(簿, t, [集量[k] for k in 集序])
        elif 命中型 in ('問集差多', '問集差勝'):
            ka = _規片語(m_hit.group(1), 規)
            kb = _規片語(m_hit.group(2), 規)
            if ka not in 集量 or kb not in 集量 or (not _同類可比(ka, kb, 規)):
                return '集意轉移問：比較對象不在集合中或跨類不可比'
            簿.問 = _寫差(簿, t, 集量[ka], 集量[kb], 物號)
        elif 命中型 == '問集倍':
            ka = _規片語(m_hit.group(1), 規)
            kb = _規片語(m_hit.group(2), 規)
            if ka not in 集量 or kb not in 集量 or (not _同類可比(ka, kb, 規)):
                return '集意轉移問：倍數比較對象不在集合中或跨類不可比'
            簿.問 = _寫除(簿, t, 集量[ka], 集量[kb], 物號)
        elif 命中型 == '問集百分':
            目標 = _規片語(m_hit.group(2), 規)
            if 目標 not in 集量:
                return '集意轉移問：百分比目標不在集合中'
            總格 = _寫和(簿, t, [集量[k] for k in 集序])
            百格 = _新常數(簿, Fraction(100))
            簿.問 = _寫乘(簿, t, _寫除(簿, t, 集量[目標], 總格, 物號), 百格, 物號)
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        _補登漏數(讀者)
        return None
    if 命中型 in ('問意圖付', '問意圖烤', '問實際讀'):
        欲主: Optional[str] = None
        欲數格: Optional[str] = None
        欲物: Optional[str] = None
        欲容: Optional[str] = None
        單價格: Optional[str] = None
        每容格: Optional[str] = None
        實讀格列: List[str] = []
        for s in 句們[:-1]:
            sc = (s or '').strip()
            if not sc:
                continue
            if 規['模糊式'] and 規['模糊式'].search(sc):
                return '集意轉移問：含模糊量詞'
            命中 = False
            for 型, 式 in 規['句型們']:
                if 型 not in ('欲買賣', '欲烤容', '每件單價', '每容裝量', '無關持有', '計畫目標', '實際雙日讀'):
                    continue
                m = 式.match(sc)
                if not m:
                    continue
                命中 = True
                if 型 == '欲買賣':
                    欲主 = m.group(1).lower()
                    欲數格 = _新常數(簿, Fraction(m.group(2)))
                    欲物 = _幹(m.group(3), 規)
                elif 型 == '欲烤容':
                    欲主 = m.group(1).lower()
                    欲數格 = _新常數(簿, Fraction(m.group(2)))
                    欲容 = _幹(m.group(3), 規)
                    欲物 = _幹(m.group(4), 規)
                elif 型 == '每件單價':
                    if 欲物 and _幹(m.group(1), 規) == 欲物:
                        單價格 = _新常數(簿, Fraction(m.group(2)))
                elif 型 == '每容裝量':
                    if 欲容 and _幹(m.group(1), 規) == 欲容 and (_幹(m.group(3), 規) == 欲物):
                        每容格 = _新常數(簿, Fraction(m.group(2)))
                elif 型 == '計畫目標':
                    欲主 = m.group(1).lower()
                    欲物 = _幹(m.group(3), 規)
                elif 型 == '實際雙日讀':
                    if _幹(m.group(3), 規) == 欲物 and _幹(m.group(5), 規) == 欲物:
                        實讀格列.append(_新常數(簿, Fraction(m.group(2))))
                        實讀格列.append(_新常數(簿, Fraction(m.group(4))))
                elif 型 == '無關持有':
                    pass
                break
            if not 命中:
                return '集意轉移問：意圖題含非支援句型'
        if 命中型 == '問意圖付' and 欲數格 and 單價格 and (m_hit.group(1).lower() == 欲主) and (_幹(m_hit.group(2), 規) == 欲物):
            簿.問 = _寫乘(簿, t, 欲數格, 單價格, 物號)
        elif 命中型 == '問意圖烤' and 欲數格 and 每容格 and (_幹(m_hit.group(1), 規) == 欲物) and (m_hit.group(2).lower() == 欲主):
            簿.問 = _寫乘(簿, t, 欲數格, 每容格, 物號)
        elif 命中型 == '問實際讀' and 實讀格列 and (_幹(m_hit.group(1), 規) == 欲物) and (m_hit.group(2).lower() == 欲主):
            簿.問 = _寫和(簿, t, 實讀格列)
        else:
            return '集意轉移問：意圖題條件不匹配'
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        _補登漏數(讀者)
        return None
    if 命中型 == '問現有':
        問物 = _幹(m_hit.group(1) or m_hit.group(2), 規)
        問主 = m_hit.group(3).lower()
        人量: Dict[str, str] = {}
        人序: List[str] = []
        for s in 句們[:-1]:
            sc = (s or '').strip()
            if not sc:
                continue
            if 規['模糊式'] and 規['模糊式'].search(sc):
                return '集意轉移問：含模糊量詞'
            命中 = False
            for 型, 式 in 規['句型們']:
                if 型 not in ('無關持有', '未來承諾', '今日消耗', '全量給', '分數給', '被動分數給', '分數拿', '各給'):
                    continue
                m = 式.match(sc)
                if not m:
                    continue
                命中 = True
                if 型 == '無關持有':
                    首詞 = sc.split()[0].lower()
                    物 = _幹(m.group(2), 規)
                    if 物 == 問物:
                        人量[首詞] = _新常數(簿, Fraction(m.group(1)))
                        if 首詞 not in 人序:
                            人序.append(首詞)
                elif 型 == '未來承諾':
                    pass
                elif 型 == '今日消耗':
                    if _幹(m.group(2), 規) == 問物 and 人序:
                        主 = sc.split()[0].lower()
                        if 主 not in 人量:
                            主 = 人序[-1]
                        人量[主] = _寫差(簿, t, 人量[主], _新常數(簿, Fraction(m.group(1))), 物號)
                elif 型 == '全量給':
                    給主 = m.group(1).lower()
                    受主 = m.group(2).lower()
                    if _幹(m.group(3), 規) == 問物 and 給主 in 人量 and (受主 in 人量):
                        人量[受主] = _寫和(簿, t, [人量[受主], 人量[給主]])
                        人量[給主] = _新常數(簿, Fraction(0))
                elif 型 == '分數給':
                    給主 = m.group(1).lower()
                    分數 = _解析分數(m.group(2), 規)
                    受主 = m.group(4).lower()
                    if _幹(m.group(3), 規) == 問物 and 給主 in 人量 and (受主 in 人量):
                        移 = _寫乘(簿, t, 人量[給主], _新常數(簿, 分數), 物號)
                        人量[受主] = _寫和(簿, t, [人量[受主], 移])
                        人量[給主] = _寫差(簿, t, 人量[給主], 移, 物號)
                elif 型 == '被動分數給':
                    分數 = _解析分數(m.group(1), 規)
                    給主 = m.group(2).lower()
                    受主 = m.group(4).lower()
                    if _幹(m.group(3), 規) == 問物 and 給主 in 人量 and (受主 in 人量):
                        移 = _寫乘(簿, t, 人量[給主], _新常數(簿, 分數), 物號)
                        人量[受主] = _寫和(簿, t, [人量[受主], 移])
                        人量[給主] = _寫差(簿, t, 人量[給主], 移, 物號)
                elif 型 == '分數拿':
                    受主 = m.group(1).lower()
                    分數 = _解析分數(m.group(2), 規)
                    給主 = m.group(3).lower()
                    if _幹(m.group(4), 規) == 問物 and 給主 in 人量 and (受主 in 人量):
                        移 = _寫乘(簿, t, 人量[給主], _新常數(簿, 分數), 物號)
                        人量[受主] = _寫和(簿, t, [人量[受主], 移])
                        人量[給主] = _寫差(簿, t, 人量[給主], 移, 物號)
                elif 型 == '各給':
                    if _幹(m.group(2), 規) == 問物:
                        量格 = _新常數(簿, Fraction(m.group(1)))
                        for k in list(人序):
                            人量[k] = _寫差(簿, t, 人量[k], 量格, 物號)
                break
            if not 命中:
                return '集意轉移問：轉移題含非支援句型'
        if 問主 not in 人量:
            return '集意轉移問：找不到問主'
        簿.問 = 人量[問主]
        if hasattr(讀者, '未接'):
            讀者.未接 = set()
        _補登漏數(讀者)
        return None
    return '集意轉移問：未處理問型'
