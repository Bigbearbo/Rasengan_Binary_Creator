# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
_規則檔名 = '簡單機率_主線插槽.jsonl'
_快取規則: Optional[Dict[str, Any]] = None
_靜態事實類 = frozenset({'量', '初始', '等於', '加總'})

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
    停用: Set[str] = set()
    代物詞: Set[str] = set()
    量後式 = None
    抽樣句式 = None
    容器庫存式 = None
    庫存項式 = None
    複抽原文式 = None
    問殼們: List[Tuple[str, re.Pattern]] = []
    禁詞式 = None
    模糊式 = None
    屬性軸表: Dict[str, str] = {}
    with 徑.open('r', encoding='utf-8') as f:
        for 行 in f:
            行 = 行.strip()
            if not 行:
                continue
            d = json.loads(行)
            g = d.get('組別')
            if g == '尾詞停用':
                停用.update((c.lower() for c in d['詞形']))
            elif g == '代物詞':
                代物詞.update((c.lower() for c in d['詞形']))
            elif g == '量後名詞式':
                量後式 = re.compile(d['正則'], re.I)
            elif g == '抽樣事件句式':
                抽樣句式 = re.compile(d['正則'])
            elif g == '容器庫存句式':
                容器庫存式 = re.compile(d['正則'])
            elif g == '庫存項式':
                庫存項式 = re.compile(d['正則'])
            elif g == '複次抽樣原文禁式':
                複抽原文式 = re.compile(d['正則'])
            elif g == '機率問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
            elif g == '禁詞守門':
                禁詞式 = re.compile(d['正則'])
            elif g == '模糊量詞':
                模糊式 = re.compile(d['正則'])
            elif g == '屬性軸':
                軸名 = d['軸']
                for c in d['詞形']:
                    屬性軸表[c.lower()] = 軸名
    _快取規則 = {'停用': 停用, '代物詞': 代物詞, '量後式': 量後式, '抽樣句式': 抽樣句式, '容器庫存式': 容器庫存式, '庫存項式': 庫存項式, '複抽原文式': 複抽原文式, '問殼們': 問殼們, '禁詞式': 禁詞式, '模糊式': 模糊式, '屬性軸表': 屬性軸表}
    return _快取規則

def _正規物名(原片語: str) -> str:
    詞們 = (原片語 or '').strip().lower().split()
    if not 詞們:
        return ''
    末 = 詞們[-1]
    if len(末) > 2 and 末[-1] == 's' and (末[-2] != 's'):
        末 = 末[:-1]
    return ' '.join(詞們[:-1] + [末])

def _題身有動態演變(讀者: Any) -> bool:
    if getattr(讀者, 't', 0) > 0:
        return True
    簿 = getattr(讀者, '簿', None)
    for 事 in getattr(簿, '事實', []) or []:
        if isinstance(事, tuple) and 事 and (事[0] not in _靜態事實類):
            return True
    return False

def 機率句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '機率句：空句'
    句們 = getattr(讀者, '句們', []) or []
    if not 句們:
        return '機率句：無問句'
    問 = (句們[-1] or '').strip()
    if not any((式.search(問) for _, 式 in 規['問殼們'])):
        return '機率句：問句非簡單機率'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['複抽原文式'] and 規['複抽原文式'].search(原文):
        return '機率句：命中複次抽樣禁詞'
    if 規['模糊式'] and 規['模糊式'].search(s):
        return '機率句：含模糊量詞'
    簿 = 讀者.簿
    抽樣式 = 規.get('抽樣句式')
    if 抽樣式 and 抽樣式.search(s):
        數們 = list(re.finditer('\\b(\\d+(?:\\.\\d+)?)\\b', s))
        if not 數們:
            return None
        if len(數們) != 1 or Fraction(數們[0].group(1)) != Fraction(1):
            return '機率句：抽樣數不為 1'
        m = 數們[0]
        名 = 簿.新量名('q')
        簿.量名[名] = Fraction(m.group(1))
        位 = m.start(1)
        while (i, 位) in 簿.數格:
            位 += 1
        簿.數格[i, 位] = {'格': 名, '值': Fraction(m.group(1)), '文': m.group(1), '主': '', '物': '數', '角色': '抽樣事件數'}
        return None
    容器式 = 規.get('容器庫存式')
    項式 = 規.get('庫存項式')
    if 容器式 and 項式:
        mc = 容器式.match(s.strip())
        if mc:
            主 = (mc.group(1) or mc.group(2) or '').strip().lower()
            右 = mc.group(3)
            右起 = mc.start(3)
            項們 = list(項式.finditer(右))
            if len(項們) >= 2:
                人號 = 簿.人號(主)
                for km in 項們:
                    數文 = km.group(1)
                    詞們 = km.group(2).strip().lower().split()
                    while len(詞們) > 1 and 詞們[-1] in 規['停用']:
                        詞們.pop()
                    if not 詞們:
                        return '機率句：庫存項物名為空'
                    物 = _正規物名(' '.join(詞們))
                    物號 = 簿.物號(物)
                    格名 = f'{人號}.{物號}@t{讀者.t}'
                    值 = Fraction(數文)
                    簿.量名[格名] = 值
                    編 = f'P.{len(簿.事實) + 1}'
                    簿.事實.append(('量', 編, 讀者.t, 人號, 物號, 值))
                    if hasattr(讀者, '見'):
                        讀者.見.add((主, 物))
                    位 = 右起 + km.start(1)
                    while (i, 位) in 簿.數格:
                        位 += 1
                    簿.數格[i, 位] = {'格': 格名, '值': 值, '文': 數文, '主': 主, '物': 物, '角色': '容器庫存'}
                return None
    return '機率句：非抽樣或容器庫存句'

def _分類句序與抽樣檢查(讀者: Any, 規: Dict[str, Any]) -> Tuple[Set[int], Optional[str]]:
    抽樣句序: Set[int] = set()
    句們 = getattr(讀者, '句們', []) or []
    抽樣式 = 規.get('抽樣句式')
    if not 抽樣式:
        return (抽樣句序, None)
    for idx, s in enumerate(句們[:-1]):
        if 抽樣式.search(s or ''):
            抽樣句序.add(idx)
    if not 抽樣句序:
        return (抽樣句序, None)
    簿 = 讀者.簿
    for (句號, _), 資 in getattr(簿, '數格', {}).items():
        if 句號 in 抽樣句序 or 資.get('角色') == '抽樣事件數':
            值 = 資.get('值')
            if 值 is None:
                值 = getattr(簿, '量名', {}).get(資.get('格'))
            if 值 is not None and Fraction(值) != Fraction(1):
                return (抽樣句序, '機率問：抽樣事件數不為 1（複次抽樣未支援）')
    return (抽樣句序, None)

def _抽主線簿條目(讀者: Any, 抽樣句序: Set[int]) -> Tuple[List[Dict[str, Any]], List[str]]:
    規 = _載入規則()
    簿 = 讀者.簿
    條目們: List[Dict[str, Any]] = []
    抽樣格們: List[str] = []
    已收格: Set[str] = set()
    見主集: Set[str] = set()
    for 主, 物 in sorted(getattr(讀者, '見', set())):
        if 主 is None or 物 is None:
            continue
        物低 = str(物).strip().lower()
        格名 = f'{簿.人號(主)}.{簿.物號(物)}@t{讀者.t}'
        if 格名 not in 已收格:
            已收格.add(格名)
            見主集.add(str(主))
            正規 = _正規物名(物低)
            詞列 = 正規.split()
            條目們.append({'格名': 格名, '物名': 正規, '頭詞': 詞列[-1] if 詞列 else '', '修飾': ' '.join(詞列[:-1]), '擁有者': str(主), '來源': '見'})
    句們 = getattr(讀者, '句們', []) or []
    for (句號, 位), 資 in sorted(getattr(簿, '數格', {}).items()):
        格 = str(資.get('格') or '').strip()
        if not 格 or 格 in 已收格:
            continue
        if 句號 in 抽樣句序 or 資.get('角色') == '抽樣事件數':
            抽樣格們.append(格)
            continue
        if 格 not in getattr(簿, '量名', {}):
            continue
        主 = str(資.get('主') or '')
        if 見主集 and (not 主 or 主 not in 見主集):
            continue
        物名 = str(資.get('物') or '').strip().lower()
        if isinstance(句號, int) and 0 <= 句號 < len(句們) and isinstance(位, int) and 規['量後式']:
            句文 = 句們[句號]
            m = 規['量後式'].match(句文[位:])
            if not m and 資.get('文'):
                數文 = str(資.get('文'))
                for km in re.finditer(f'(?<!\\d){re.escape(數文)}(?!\\d)', 句文):
                    m_try = 規['量後式'].match(句文[km.start():])
                    if m_try:
                        m = m_try
                        break
            if m:
                詞們 = m.group(1).strip().lower().split()
                while len(詞們) > 1 and 詞們[-1] in 規['停用']:
                    詞們.pop()
                if 詞們:
                    物名 = ' '.join(詞們)
        if not 物名:
            continue
        已收格.add(格)
        正規 = _正規物名(物名)
        詞列 = 正規.split()
        條目們.append({'格名': 格, '物名': 正規, '頭詞': 詞列[-1] if 詞列 else '', '修飾': ' '.join(詞列[:-1]), '擁有者': 主, '來源': '數格'})
    有修頭們 = {x['頭詞'] for x in 條目們 if x['修飾'] and x['頭詞']}
    if len(有修頭們) == 1:
        共頭 = next(iter(有修頭們))
        for x in 條目們:
            if not x['修飾'] and x['物名'] and (x['物名'] != 共頭):
                原詞低 = x['物名']
                if not re.search(f'\\b{re.escape(原詞低)}s\\b', ' '.join(句們[:-1]).lower()):
                    x['修飾'] = 原詞低
                    x['頭詞'] = 共頭
                    x['物名'] = f'{原詞低} {共頭}'
    return (條目們, 抽樣格們)

def _匹配目標條目(條目們: List[Dict[str, Any]], 目標片語: str, 規: Dict[str, Any]) -> List[Dict[str, Any]]:
    規名 = _正規物名(目標片語)
    if not 規名:
        return []
    詞們 = 規名.split()
    頭詞集 = {x['頭詞'] for x in 條目們 if x['頭詞']}
    if len(詞們) >= 2 and 詞們[-1] in 規['代物詞'] and (len(頭詞集) == 1):
        唯一頭 = next(iter(頭詞集))
        規名 = ' '.join(詞們[:-1] + [唯一頭])
        詞們 = 規名.split()
    精確 = [x for x in 條目們 if x['物名'] == 規名]
    if 精確:
        return 精確
    if len(詞們) == 1:
        修配 = [x for x in 條目們 if x['修飾'] == 規名]
        if 修配:
            return 修配
    return []

def _修飾詞互斥檢查(條目們: List[Dict[str, Any]], 規: Dict[str, Any]) -> Optional[str]:
    軸表: Dict[str, str] = 規.get('屬性軸表') or {}
    有空 = any((not (x.get('修飾') or '').strip() for x in 條目們))
    有修 = any((bool((x.get('修飾') or '').strip()) for x in 條目們))
    if 有空 and 有修:
        return '機率問：混合無修飾總稱與修飾子類，無法確認互斥分割'
    各軸們: List[Set[str]] = []
    for x in 條目們:
        詞們 = (x.get('修飾') or '').strip().lower().split()
        軸集 = {軸表[w] for w in 詞們 if w in 軸表}
        各軸們.append(軸集)
    非空軸們 = [s for s in 各軸們 if s]
    if 非空軸們:
        首 = 非空軸們[0]
        if any((s != 首 for s in 非空軸們[1:])):
            return '機率問：修飾詞跨不同屬性軸，無法確認互斥分割'
    return None

def _寫加總(讀者: Any, 格們: List[str]) -> str:
    if len(格們) == 1:
        return 格們[0]
    簿 = 讀者.簿
    總名 = 簿.新量名('q')
    簿.量名[總名] = None
    編 = f'Q.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 編, 讀者.t, 總名, 格們))
    return 總名

def 機率問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '機率問：空問句'
    if 規['禁詞式'] and 規['禁詞式'].search(問句):
        return '機率問：命中複次抽樣或條件機率禁詞'
    if _題身有動態演變(讀者):
        return '機率問：動態演變題身不走靜態機率'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['複抽原文式'] and 規['複抽原文式'].search(原文):
        return '機率問：題身命中複次抽樣禁詞'
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '機率問：題身含模糊量詞'
    命中型 = None
    目標們: List[str] = []
    for 型, 式 in 規['問殼們']:
        m = 式.search(問句.strip())
        if m:
            命中型 = 型
            目標們 = [g.strip() for g in m.groups() if g and g.strip()]
            break
    if not 命中型 or not 目標們:
        return '機率問：非支援機率問句'
    抽樣句序, 抽錯 = _分類句序與抽樣檢查(讀者, 規)
    if 抽錯:
        return 抽錯
    條目們, 抽樣格們 = _抽主線簿條目(讀者, 抽樣句序)
    if len(條目們) < 2:
        return '機率問：主線簿集合不足兩項'
    主集 = {x['擁有者'] for x in 條目們 if x['擁有者']}
    if len(主集) > 1:
        return '機率問：樣本空間跨容器不單一'
    if len({x['物名'] for x in 條目們}) != len(條目們):
        return '機率問：主線簿有重複物名'
    頭詞集 = {x['頭詞'] for x in 條目們 if x['頭詞']}
    if len(頭詞集) != 1:
        return '機率問：樣本空間跨類不單一'
    互斥錯 = _修飾詞互斥檢查(條目們, 規)
    if 互斥錯:
        return 互斥錯
    if 命中型 == '聯' and len(目標們) == 2:
        a_詞 = _正規物名(目標們[0]).split()
        b_詞 = _正規物名(目標們[1]).split()
        if len(a_詞) == 1 and len(b_詞) >= 2:
            目標們[0] = f'{a_詞[0]} {b_詞[-1]}'
    選中格們: List[str] = []
    for 目 in 目標們:
        配 = _匹配目標條目(條目們, 目, 規)
        if len(配) != 1:
            return '機率問：找不到唯一目標子集'
        if 配[0]['格名'] not in 選中格們:
            選中格們.append(配[0]['格名'])
    全格們 = [x['格名'] for x in 條目們]
    if 命中型 == '補':
        分子格們 = [g for g in 全格們 if g not in 選中格們]
        if not 分子格們:
            return '機率問：補集為空'
    else:
        分子格們 = 選中格們
    分子格 = _寫加總(讀者, 分子格們)
    總格 = _寫加總(讀者, 全格們)
    簿 = 讀者.簿
    比號 = 簿.物號('比率')
    簿.物註[比號] = '可分'
    答名 = 簿.新量名('q')
    簿.量名[答名] = None
    編 = f'Q.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, 讀者.t, 分子格, 總格, 比號, '倍', 答名))
    簿.問 = 答名
    if 抽樣格們:
        通報 = getattr(簿, '通報', None)
        if not isinstance(通報, list):
            通報 = []
            簿.通報 = 通報
        for g in 抽樣格們:
            通報.append(f'【抽樣事件數】簡單機率：格 {g} 屬單次抽樣事件參數，不納入樣本空間分母')
    if hasattr(讀者, '未接'):
        讀者.未接 = set()
    return None
