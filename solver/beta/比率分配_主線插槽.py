# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '比率分配_主線插槽.jsonl'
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
    數值式 = None
    敘述式們: List[Tuple[str, re.Pattern]] = []
    問殼們: List[Tuple[str, re.Pattern]] = []
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '數值位式':
                數值式 = re.compile(d['正則'])
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '數值式': 數值式, '敘述式們': 敘述式們, '問殼們': 問殼們}
    return _快取規則

def _轉精確數(s: str) -> Optional[Fraction]:
    try:
        return Fraction(s.replace(',', '').strip())
    except Exception:
        return None

def _規詞(s: str) -> str:
    return re.sub('\\s+', ' ', s.strip().lower())

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    return 名

def _立比率模型(讀者: Any, i: int, 項們: List[Tuple[str, str, Fraction]], 可分: bool, 已有總格: Optional[str]=None) -> Dict[str, Any]:
    簿 = 讀者.簿
    物號 = 簿.物號('比率數' if 可分 else '比率量')
    if 可分:
        簿.物註[物號] = '可分'
    份號 = 簿.物號('比率份')
    簿.物註[份號] = '可分'
    單位名 = 簿.新量名('q')
    簿.量名[單位名] = None
    份總名 = 簿.新量名('q')
    簿.量名[份總名] = None
    編份 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編份, 讀者.t, 份總名, [b for _, b, _ in 項們]))
    項表: Dict[str, str] = {}
    項序: List[Tuple[str, str, Fraction]] = []
    for 名, 比格, 比值 in 項們:
        量名 = 簿.新量名('q')
        簿.量名[量名] = None
        編 = f'S{i}.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, 讀者.t, 量名, 單位名, 物號, '倍', 比格))
        項表[名] = 量名
        項序.append((名, 量名, 比值))
    if 已有總格 is not None:
        總名 = 已有總格
        已錨 = True
    else:
        總名 = 簿.新量名('q')
        簿.量名[總名] = None
        已錨 = False
    編總 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編總, 讀者.t, 總名, 單位名, 物號, '倍', 份總名))
    狀態 = {'物號': 物號, '可分': 可分, '單位': 單位名, '份總': 份總名, '份總值': sum((v for _, _, v in 項們), Fraction(0)), '總': 總名, '項表': 項表, '項序': 項序, '已錨': 已錨, '已給項': None, '待比': False, '數格數': len(簿.數格)}
    讀者.比率分配 = 狀態
    return 狀態

def _錨定總量或單項(讀者: Any, 狀態: Dict[str, Any], i: int, 量名格: str, 量值: Fraction, 物名: Optional[str]) -> Optional[str]:
    簿 = 讀者.簿
    if 狀態['已錨']:
        return '比率分配：重複錨定數值'
    命中項 = None
    if 物名:
        規物 = _規詞(物名)
        if 規物 in 狀態['項表']:
            命中項 = 規物
    if 命中項 is not None:
        if not 狀態['可分']:
            比值 = next((v for n, _, v in 狀態['項序'] if n == 命中項))
            if (量值 / 比值).denominator != 1:
                return '比率分配：離散實體單項無法整除份數'
        目標量名 = 狀態['項表'][命中項]
        if 簿.量名.get(目標量名) is None:
            比格 = next((b for b in _找比格們(簿, 狀態, 目標量名)))
            編 = f'S{i}.{len(簿.事實) + 1}'
            簿.事實.append(('比較', 編, 讀者.t, 量名格, 狀態['單位'], 狀態['物號'], '倍', 比格))
            狀態['項表'][命中項] = 量名格
        狀態['已錨'] = True
        狀態['已給項'] = 命中項
        return None
    if not 狀態['可分']:
        if (量值 / 狀態['份總值']).denominator != 1:
            return '比率分配：離散實體總量無法被比率份數總和整除'
    編 = f'S{i}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, 讀者.t, 量名格, 狀態['單位'], 狀態['物號'], '倍', 狀態['份總']))
    狀態['總'] = 量名格
    狀態['已錨'] = True
    return None

def _找比格們(簿: Any, 狀態: Dict[str, Any], 目標量名: str) -> List[str]:
    out = []
    for f in 簿.事實:
        if f[0] == '比較' and f[3] == 目標量名 and (f[4] == 狀態['單位']):
            out.append(f[7])
    return out

def _從主線已登數格錨定(讀者: Any, 狀態: Dict[str, Any], 規: Dict[str, Any]) -> Optional[str]:
    if 狀態['已錨']:
        return None
    原文 = getattr(讀者, '原文', '') or ''
    總續式 = None
    for 型, 式 in 規['敘述式們']:
        if 型 == '總量續':
            總續式 = 式
            break
    if 總續式 is None:
        return '比率分配：無總量續式'
    簿 = 讀者.簿
    未接 = getattr(讀者, '未接', None)
    for 句 in re.split('[.?!]+', 原文):
        句 = 句.strip()
        if not 句:
            continue
        m = 總續式.match(句)
        if not m:
            continue
        值 = _轉精確數(m.group(1))
        物 = m.group(2)
        if 值 is None or 值 <= 0:
            return '比率分配：數值非正'
        候選格 = [c['格'] for k, c in 簿.數格.items() if k[0] >= 0 and c.get('值') == 值 and c.get('格')]
        if not 候選格:
            continue
        格 = 候選格[-1]
        if isinstance(未接, set):
            未接.discard(格)
        return _錨定總量或單項(讀者, 狀態, 1, 格, 值, 物)
    return '比率分配：前文缺少總量或單項已知數'

def 比率分配句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '比率分配句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '比率分配句：含模糊量詞'
    現狀態 = getattr(讀者, '比率分配', None)
    命中型 = ''
    命中 = None
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s)
        if m:
            命中型 = 型
            命中 = m
            break
    if 命中 is None:
        return '比率分配句：非比率分配句型'
    簿 = 讀者.簿
    數值式 = 規['數值式']
    if 命中型 == '兩數比併和':
        if 現狀態 is not None:
            return '比率分配句：重複開啟比率狀態'
        if 數值式 and len(數值式.findall(s)) != 4:
            return '比率分配句：句中數字個數不符'
        r1 = _轉精確數(命中.group(1))
        r2 = _轉精確數(命中.group(2))
        總值 = _轉精確數(命中.group(3))
        if r1 is None or r2 is None or 總值 is None or (r1 <= 0) or (r2 <= 0):
            return '比率分配句：比率或總和不合法'
        _登數格(簿, i, 0, '2', Fraction(2), '兩數個數')
        g1 = _登數格(簿, i, 命中.start(1), 命中.group(1), r1, '比項一')
        g2 = _登數格(簿, i, 命中.start(2), 命中.group(2), r2, '比項二')
        g總 = _登數格(簿, i, 命中.start(3), 命中.group(3), 總值, '兩數總和')
        _立比率模型(讀者, i, [('甲', g1, r1), ('乙', g2, r2)], 可分=True, 已有總格=g總)
        return None
    if 命中型 == '兩數比起':
        if 現狀態 is not None:
            return '比率分配句：重複開啟比率狀態'
        if 數值式 and len(數值式.findall(s)) != 3:
            return '比率分配句：句中數字個數不符'
        r1 = _轉精確數(命中.group(1))
        r2 = _轉精確數(命中.group(2))
        if r1 is None or r2 is None or r1 <= 0 or (r2 <= 0):
            return '比率分配句：比率不合法'
        _登數格(簿, i, 0, '2', Fraction(2), '兩數個數')
        g1 = _登數格(簿, i, 命中.start(1), 命中.group(1), r1, '比項一')
        g2 = _登數格(簿, i, 命中.start(2), 命中.group(2), r2, '比項二')
        _立比率模型(讀者, i, [('甲', g1, r1), ('乙', g2, r2)], 可分=True)
        return None
    if 命中型 == '兩數和起':
        if 現狀態 is not None:
            return '比率分配句：重複開啟比率狀態'
        if 數值式 and len(數值式.findall(s)) != 2:
            return '比率分配句：句中數字個數不符'
        總值 = _轉精確數(命中.group(1))
        if 總值 is None:
            return '比率分配句：總和不合法'
        二配 = 數值式.search(s) if 數值式 else None
        _登數格(簿, i, 二配.start() if 二配 else 0, '2', Fraction(2), '兩數個數')
        g總 = _登數格(簿, i, 命中.start(1), 命中.group(1), 總值, '兩數總和')
        讀者.比率分配 = {'待比': True, '已有總格': g總, '已錨': False}
        return None
    if 命中型 == '其比續':
        if not isinstance(現狀態, dict) or not 現狀態.get('待比'):
            return '比率分配句：無前文兩數和狀態'
        if 數值式 and len(數值式.findall(s)) != 2:
            return '比率分配句：句中數字個數不符'
        r1 = _轉精確數(命中.group(1))
        r2 = _轉精確數(命中.group(2))
        if r1 is None or r2 is None or r1 <= 0 or (r2 <= 0):
            return '比率分配句：比率不合法'
        g1 = _登數格(簿, i, 命中.start(1), 命中.group(1), r1, '比項一')
        g2 = _登數格(簿, i, 命中.start(2), 命中.group(2), r2, '比項二')
        _立比率模型(讀者, i, [('甲', g1, r1), ('乙', g2, r2)], 可分=True, 已有總格=現狀態['已有總格'])
        return None
    if 命中型 == '其和續':
        if not isinstance(現狀態, dict) or 現狀態.get('待比') or 現狀態.get('已錨'):
            return '比率分配句：無待錨定比率狀態'
        if 數值式 and len(數值式.findall(s)) != 1:
            return '比率分配句：句中數字個數不符'
        總值 = _轉精確數(命中.group(1))
        if 總值 is None:
            return '比率分配句：總和不合法'
        g總 = _登數格(簿, i, 命中.start(1), 命中.group(1), 總值, '兩數總和')
        return _錨定總量或單項(讀者, 現狀態, i, g總, 總值, None)
    if 命中型 == '三項比起':
        if 現狀態 is not None:
            return '比率分配句：重複開啟比率狀態'
        if 數值式 and len(數值式.findall(s)) != 3:
            return '比率分配句：句中數字個數不符'
        n1, n2, n3 = (_規詞(命中.group(1)), _規詞(命中.group(2)), _規詞(命中.group(3)))
        r1, r2, r3 = (_轉精確數(命中.group(4)), _轉精確數(命中.group(5)), _轉精確數(命中.group(6)))
        if not r1 or not r2 or (not r3) or (r1 <= 0) or (r2 <= 0) or (r3 <= 0):
            return '比率分配句：三項比率不合法'
        g1 = _登數格(簿, i, 命中.start(4), 命中.group(4), r1, '比項一')
        g2 = _登數格(簿, i, 命中.start(5), 命中.group(5), r2, '比項二')
        g3 = _登數格(簿, i, 命中.start(6), 命中.group(6), r3, '比項三')
        _立比率模型(讀者, i, [(n1, g1, r1), (n2, g2, r2), (n3, g3, r3)], 可分=False)
        return None
    if 命中型 in ('兩項比起A', '兩項比起B'):
        if 現狀態 is not None:
            return '比率分配句：重複開啟比率狀態'
        if 數值式 and len(數值式.findall(s)) != 2:
            return '比率分配句：句中數字個數不符'
        n1, n2 = (_規詞(命中.group(1)), _規詞(命中.group(2)))
        r1, r2 = (_轉精確數(命中.group(3)), _轉精確數(命中.group(4)))
        if not r1 or not r2 or r1 <= 0 or (r2 <= 0):
            return '比率分配句：兩項比率不合法'
        g1 = _登數格(簿, i, 命中.start(3), 命中.group(3), r1, '比項一')
        g2 = _登數格(簿, i, 命中.start(4), 命中.group(4), r2, '比項二')
        _立比率模型(讀者, i, [(n1, g1, r1), (n2, g2, r2)], 可分=False)
        return None
    if 命中型 == '總量續':
        if not isinstance(現狀態, dict) or 現狀態.get('待比') or 現狀態.get('已錨'):
            return '比率分配句：無待錨定比率狀態'
        if 數值式 and len(數值式.findall(s)) != 1:
            return '比率分配句：句中數字個數不符'
        值 = _轉精確數(命中.group(1))
        if 值 is None or 值 <= 0:
            return '比率分配句：數量非正'
        g = _登數格(簿, i, 命中.start(1), 命中.group(1), 值, '比率錨定數')
        return _錨定總量或單項(讀者, 現狀態, i, g, 值, 命中.group(2))
    return '比率分配句：未知句型'

def 比率分配問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    狀態 = getattr(讀者, '比率分配', None)
    if not isinstance(狀態, dict) or 狀態.get('待比'):
        return '比率分配問：前文無完整比率分配記錄'
    if not 問句 or not isinstance(問句, str):
        return '比率分配問：空問句'
    if 規['模糊式'] and 規['模糊式'].search(問句):
        return '比率分配問：問句含模糊量詞'
    簿 = 讀者.簿
    if any((f[0] == '移轉' for f in 簿.事實)):
        return '比率分配問：題身含額外移轉事件'
    if not 狀態.get('已錨'):
        因 = _從主線已登數格錨定(讀者, 狀態, 規)
        if 因:
            return 因
    命中型 = ''
    命中 = None
    for 型, 式 in 規['問殼們']:
        m = 式.search(問句.strip())
        if m:
            命中型 = 型
            命中 = m
            break
    if not 命中型 or 命中 is None:
        return '比率分配問：非支援比率分配問句'
    if 命中型 in ('較大數', '較小數'):
        項序 = 狀態['項序']
        if len(項序) != 2:
            return '比率分配問：大小比較僅支援兩數'
        (n1, g1, r1), (n2, g2, r2) = 項序
        if r1 == r2:
            return '比率分配問：兩數比率相等無大小之分'
        if 命中型 == '較大數':
            簿.問 = g1 if r1 > r2 else g2
        else:
            簿.問 = g1 if r1 < r2 else g2
        return None
    if 命中型 == '差量':
        a = _規詞(命中.group(1))
        b = _規詞(命中.group(2))
        if a not in 狀態['項表'] or b not in 狀態['項表'] or a == b:
            return '比率分配問：差量實體不在比率項中'
        ra = next((v for n, _, v in 狀態['項序'] if n == a))
        rb = next((v for n, _, v in 狀態['項序'] if n == b))
        if ra < rb:
            return '比率分配問：差量方向為負'
        差名 = 簿.新量名('q')
        簿.量名[差名] = None
        編 = f'Q.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編, 讀者.t, 狀態['項表'][a], [狀態['項表'][b], 差名]))
        簿.問 = 差名
        return None
    if 命中型 == '總量':
        if 狀態.get('已給項') is None:
            return '比率分配問：總量為已知數不應重問'
        簿.問 = 狀態['總']
        return None
    if 命中型 == '單項':
        目標 = _規詞(命中.group(1))
        if 目標 not in 狀態['項表']:
            return '比率分配問：問句實體不在比率項中'
        if 狀態.get('已給項') == 目標:
            return '比率分配問：問句重問已給項'
        簿.問 = 狀態['項表'][目標]
        return None
    return '比率分配問：未知問型'
