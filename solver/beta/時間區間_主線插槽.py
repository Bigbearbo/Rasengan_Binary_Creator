# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '時間區間_主線插槽.jsonl'
_快取規則: Optional[Dict[str, Any]] = None

def _找檔案(檔名: str) -> Optional[Path]:
    目前 = Path(__file__).resolve().parent
    候選 = [目前 / 檔名, 目前 / '英文階梯' / '概念表_分' / 檔名]
    for 上 in 目前.parents:
        候選.append(上 / '英文階梯' / '概念表_分' / 檔名)
    for p in 候選:
        if p.is_file():
            return p
    return None

def _載入規則() -> Dict[str, Any]:
    global _快取規則
    if _快取規則 is not None:
        return _快取規則
    徑 = _找檔案(_規則檔名)
    if 徑 is None:
        raise FileNotFoundError(f'找不到 {_規則檔名}')
    模糊式 = None
    時刻式 = None
    隔日式 = None
    敘述式們: List[Tuple[str, re.Pattern]] = []
    問殼們: List[Tuple[str, re.Pattern]] = []
    上午集: set = set()
    下午集: set = set()
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '時刻式':
                時刻式 = re.compile(d['正則'])
            elif g == '隔日式':
                隔日式 = re.compile(d['正則'])
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
            elif g == '時段對照':
                上午集.update((x.lower() for x in d.get('上午', [])))
                下午集.update((x.lower() for x in d.get('下午', [])))
    _快取規則 = {'模糊式': 模糊式, '時刻式': 時刻式, '隔日式': 隔日式, '敘述式們': 敘述式們, '問殼們': 問殼們, '上午集': 上午集, '下午集': 下午集}
    return _快取規則

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str, 已收: Optional[set]=None) -> str:
    if i < 0:
        for k, c in 簿.數格.items():
            if k[0] < 0 or not c.get('格'):
                continue
            格 = c['格']
            if 已收 is not None and 格 in 已收:
                continue
            if 簿.量名.get(格) == 值 or c.get('值') == 值:
                if 簿.量名.get(格) is None:
                    簿.量名[格] = 值
                if 已收 is not None:
                    已收.add(格)
                return 格
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    if i >= 0:
        簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    if 已收 is not None:
        已收.add(名)
    return 名

def _常數格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _編時刻總分(簿: Any, 讀者: Any, i: int, 時文: str, 時位: int, 分文: Optional[str], 分位: int, 時段: str, 規: Dict[str, Any], 數號: str, 六十格: str, 十二格: str, 已收: Optional[set]=None) -> Optional[Tuple[str, int]]:
    h = int(時文)
    m = int(分文) if 分文 is not None else 0
    if not 1 <= h <= 12 or not 0 <= m <= 59:
        return None
    低段 = 時段.lower().strip()
    是上午 = 低段 in 規['上午集']
    是下午 = 低段 in 規['下午集']
    if not (是上午 or 是下午):
        return None
    時格 = _登數格(簿, i, 時位, 時文, Fraction(h), '時刻時', 已收)
    if 分文 is not None:
        分格 = _登數格(簿, i, 分位, 分文, Fraction(m), '時刻分', 已收)
    else:
        分格 = _常數格(簿, Fraction(0))
    if 是上午 and h == 12:
        時24格 = _常數格(簿, Fraction(0))
        時24檢 = 0
    elif 是下午 and h < 12:
        時24格 = _補量(簿)
        編 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編, 讀者.t, 時24格, [時格, 十二格]))
        時24檢 = h + 12
    else:
        時24格 = 時格
        時24檢 = h
    時轉分 = _補量(簿)
    編1 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編1, 讀者.t, 時轉分, 時24格, 數號, '倍', 六十格))
    總分格 = _補量(簿)
    編2 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編2, 讀者.t, 總分格, [時轉分, 分格]))
    return (總分格, 時24檢 * 60 + m)

def 時間區間句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '時間區間句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '時間區間句：含模糊量詞'
    命中型 = ''
    命中 = None
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s)
        if m:
            命中型 = 型
            命中 = m
            break
    if 命中 is None:
        return '時間區間句：非鐘面時刻句型'
    簿 = 讀者.簿
    狀態 = getattr(讀者, '時間區間', None)
    if 狀態 is None:
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        狀態 = {'數號': 數號, '六十': _常數格(簿, Fraction(60)), '十二': _常數格(簿, Fraction(12)), '起格': None, '起檢': None, '終格': None, '終檢': None, '隔日': bool(規['隔日式'] and 規['隔日式'].search(原文)), '收編格': set(), '時長分格': None, '時長分值': None}
    if 命中型 == '單句雙時':
        if 狀態['起格'] is not None or 狀態['終格'] is not None:
            return '時間區間句：重複起訖時刻'
        起果 = _編時刻總分(簿, 讀者, i, 命中.group(1), 命中.start(1), 命中.group(2), 命中.start(2), 命中.group(3), 規, 狀態['數號'], 狀態['六十'], 狀態['十二'], 狀態['收編格'])
        終果 = _編時刻總分(簿, 讀者, i, 命中.group(4), 命中.start(4), 命中.group(5), 命中.start(5), 命中.group(6), 規, 狀態['數號'], 狀態['六十'], 狀態['十二'], 狀態['收編格'])
        if 起果 is None or 終果 is None:
            return '時間區間句：時刻數值無效'
        狀態['起格'], 狀態['起檢'] = 起果
        狀態['終格'], 狀態['終檢'] = 終果
        _確保時長分格(簿, 讀者, 狀態)
        讀者.時間區間 = 狀態
        return None
    if 命中型 == '起時句':
        if 狀態['起格'] is not None:
            return '時間區間句：重複起點時刻'
        起果 = _編時刻總分(簿, 讀者, i, 命中.group(1), 命中.start(1), 命中.group(2), 命中.start(2), 命中.group(3), 規, 狀態['數號'], 狀態['六十'], 狀態['十二'], 狀態['收編格'])
        if 起果 is None:
            return '時間區間句：起點時刻無效'
        狀態['起格'], 狀態['起檢'] = 起果
        讀者.時間區間 = 狀態
        return None
    if 命中型 == '終時句':
        if 狀態['起格'] is None or 狀態['終格'] is not None:
            return '時間區間句：缺少起點或重複終點'
        終果 = _編時刻總分(簿, 讀者, i, 命中.group(1), 命中.start(1), 命中.group(2), 命中.start(2), 命中.group(3), 規, 狀態['數號'], 狀態['六十'], 狀態['十二'], 狀態['收編格'])
        if 終果 is None:
            return '時間區間句：終點時刻無效'
        狀態['終格'], 狀態['終檢'] = 終果
        _確保時長分格(簿, 讀者, 狀態)
        讀者.時間區間 = 狀態
        return None
    return '時間區間句：未支援句型'

def _確保時長分格(簿: Any, 讀者: Any, 狀態: Dict[str, Any]) -> Optional[str]:
    if 狀態.get('時長分格') is not None:
        return None
    起格, 起檢 = (狀態['起格'], 狀態['起檢'])
    終格, 終檢 = (狀態['終格'], 狀態['終檢'])
    隔日 = 狀態['隔日']
    if 起格 is None or 終格 is None:
        return '時間區間：缺少起訖時刻'
    if 終檢 <= 起檢:
        if not 隔日:
            return '時間區間問：終點早於或等於起點且未言隔日'
        一日分 = _常數格(簿, Fraction(1440))
        調整終 = _補量(簿)
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 調整終, [終格, 一日分]))
        終格 = 調整終
        差值 = Fraction(終檢 + 1440 - 起檢)
    elif 隔日:
        return '時間區間問：隔日時段超過 24 小時語意不清'
    else:
        差值 = Fraction(終檢 - 起檢)
    差分鐘 = _補量(簿)
    簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 終格, [起格, 差分鐘]))
    狀態['時長分格'] = 差分鐘
    狀態['時長分值'] = 差值
    return None

def 時間區間問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '時間區間問：空問句'
    狀態 = getattr(讀者, '時間區間', None)
    if 狀態 is None or 狀態['起格'] is None or 狀態['終格'] is None:
        return '時間區間問：缺少起訖時刻'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '時間區間問：含模糊量詞'
    簿 = 讀者.簿
    允許角色 = {'時刻時', '時刻分'}
    for k, c in 簿.數格.items():
        if k[0] >= 0 and c.get('角色') not in 允許角色:
            return '時間區間問：含無關干擾數格'
    問型 = ''
    for 型, 式 in 規['問殼們']:
        if 式.match(問句.strip()):
            問型 = 型
            break
    if not 問型:
        return '時間區間問：非時長問句'
    錯 = _確保時長分格(簿, 讀者, 狀態)
    if 錯 is not None:
        return 錯
    差分鐘 = 狀態['時長分格']
    if 問型 == '問分鐘':
        簿.問 = 差分鐘
        return None
    if 問型 == '問小時':
        答小時 = _補量(簿)
        編2 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編2, 讀者.t, 差分鐘, 答小時, 狀態['數號'], '倍', 狀態['六十']))
        簿.問 = 答小時
        return None
    return '時間區間問：未支援問型'
