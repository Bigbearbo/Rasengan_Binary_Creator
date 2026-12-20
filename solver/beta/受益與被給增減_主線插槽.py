# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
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
    p = _找檔案('受益與被給增減_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '不規則': {}, '女名': set(), '男名': set(), '陰代': set(), '陽代': set(), '複代': set(), '關代式': None, '年齡式': None, '無數式': None, '初量們': [], '事件們': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 in ('女名', '男名', '陰代', '陽代', '複代'):
                規[組] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '關代去殼':
                規['關代式'] = re.compile(項['正則'])
            elif 組 == '年齡干擾':
                規['年齡式'] = re.compile(項['正則'])
            elif 組 == '無數閒句':
                規['無數式'] = re.compile(項['正則'])
            elif 組 == '初量句':
                規['初量們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '事件句':
                規['事件們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = (w or '').strip().lower()
    if w in 規['不規則']:
        return 規['不規則'][w]
    if len(w) > 3 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 3 and (w.endswith('ches') or w.endswith('shes') or w.endswith('xes') or w.endswith('ses')):
        return w[:-2]
    if len(w) > 2 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str, 已用格: Set[str]) -> str:
    候選: List[Tuple[int, str]] = []
    for (si, sp), c in 簿.數格.items():
        g0 = c.get('格')
        if si == i and c.get('值') == 值 and g0 and (g0 not in 已用格):
            候選.append((abs(sp - 位), g0))
    if 候選:
        候選.sort(key=lambda x: x[0])
        格名 = 候選[0][1]
        已用格.add(格名)
        if '@' in 格名 or 格名 not in 簿.量名 or 簿.量名.get(格名) != 值:
            名 = 簿.新量名('q')
            簿.量名[名] = 值
            return 名
        return 格名
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    已用格.add(名)
    return 名

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _建空狀態() -> Dict[str, Any]:
    return {'主物': None, '初量': {}, '人序': [], '複數主': None, '事件': [], '有專有句': False, '歧義': False, '通報': [], '已讀句序': set(), '已用格': set()}

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '受益被給', None)
    if st is None:
        st = _建空狀態()
        讀者.受益被給 = st
    return st

def _解代詞(詞: str, st: Dict[str, Any], 規: Dict[str, Any]) -> Optional[str]:
    k = (詞 or '').strip().lower()
    if k in 規['陰代']:
        候 = [p for p in reversed(st['人序']) if p in 規['女名']]
        if len(候) == 1:
            return 候[0]
        if 候:
            return 候[0]
        return st['人序'][-1] if len(st['人序']) == 1 else None
    if k in 規['陽代']:
        候 = [p for p in reversed(st['人序']) if p in 規['男名']]
        if len(候) == 1:
            return 候[0]
        if 候:
            return 候[0]
        return st['人序'][-1] if len(st['人序']) == 1 else None
    if k in 規['複代']:
        if st['複數主'] and len(st['人序']) == 1:
            return st['複數主']
        st['歧義'] = True
        return None
    return k

def _讀一敘述(讀者: Any, i: int, s: str, 規: Dict[str, Any]) -> bool:
    st = _取狀態(讀者)
    if i in st['已讀句序']:
        return True
    t = (s or '').strip()
    if not t:
        return False
    簿 = 讀者.簿
    if 規['關代式']:
        mg = 規['關代式'].match(t)
        if mg:
            主, 插句, 尾 = (mg.group(1), mg.group(2), mg.group(3))
            if 規['年齡式']:
                ma = 規['年齡式'].search(插句)
                if ma:
                    _登數格(簿, i, mg.start(2) + ma.start(1), ma.group(1), Fraction(ma.group(1)), '干擾年齡', st['已用格'])
                    st['通報'].append(f'句{i + 1}年齡干擾未用（{ma.group(1)}）')
            t = f'{主} {尾}'
            st['有專有句'] = True
    for 型, 式 in 規['初量們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '複數主':
            鍵, 數文, 數位, 物幹 = (m.group(1).strip().lower(), m.group(2), m.start(2), _幹(m.group(3), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '初量', st['已用格'])
            st['初量'][鍵] = (格, 物幹)
            st['複數主'] = 鍵
            st['主物'] = st['主物'] or 物幹
            if 鍵 not in st['人序']:
                st['人序'].append(鍵)
            st['已讀句序'].add(i)
            return True
        鍵, 數文, 數位, 物幹 = (m.group(1).strip().lower(), m.group(2), m.start(2), _幹(m.group(3), 規))
        if 鍵 in 規['陰代'] or 鍵 in 規['陽代'] or 鍵 in 規['複代']:
            continue
        格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '初量', st['已用格'])
        st['初量'][鍵] = (格, 物幹)
        st['主物'] = st['主物'] or 物幹
        if 鍵 not in st['人序']:
            st['人序'].append(鍵)
        st['已讀句序'].add(i)
        return True
    for 型, 式 in 規['事件們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '親屬外購':
            受 = _解代詞(m.group(1), st, 規)
            數文, 數位, 物幹 = (m.group(2), m.start(2), _幹(m.group(3), 規))
            if not 受:
                continue
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '受益數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('移轉', '外', 受, 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '親屬給他親':
            受 = m.group(1).strip().lower()
            數文, 數位, 物幹 = (m.group(2), m.start(2), _幹(m.group(3), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '他親受益數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('移轉', '外', 受, 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '主購予他':
            受 = (m.group(2) or m.group(3)).strip().lower()
            數文, 數位, 物幹 = (m.group(4), m.start(4), _幹(m.group(5), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '代購受益數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('移轉', '外', 受, 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '主帶給他':
            主 = _解代詞(m.group(1), st, 規)
            受 = (m.group(2) or m.group(3)).strip().lower()
            數文, 數位, 物幹 = (m.group(4), m.start(4), _幹(m.group(5), 規))
            if not 主:
                continue
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '轉贈數', st['已用格'])
            源 = 主 if 主 in st['初量'] else '外'
            st['有專有句'] = True
            st['事件'].append(('移轉', 源, 受, 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '主給向':
            主 = _解代詞(m.group(1), st, 規)
            數文, 數位, 物幹 = (m.group(2), m.start(2), _幹(m.group(3), 規))
            受 = m.group(4).strip().lower()
            if not 主:
                continue
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '給出數', st['已用格'])
            st['事件'].append(('移轉', 主, 受, 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '親屬拿走':
            數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            失主 = _解代詞(m.group(3), st, 規)
            if not 失主:
                continue
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '拿走數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('移轉', 失主, '外', 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '被給物主':
            數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            受 = _解代詞(m.group(3), st, 規)
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '被給數', st['已用格'])
            st['有專有句'] = True
            if not 受:
                st['已讀句序'].add(i)
                return True
            if len(st['初量']) == 1 and 受 not in st['初量']:
                唯一主 = next(iter(st['初量'].keys()))
                st['事件'].append(('移轉', 唯一主, 受, 格, 物幹))
            else:
                st['事件'].append(('移轉', '外', 受, 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '人被給':
            受 = _解代詞(m.group(1), st, 規)
            數文, 數位, 物幹 = (m.group(2), m.start(2), _幹(m.group(3), 規))
            if not 受:
                continue
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '被給數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('移轉', '外', 受, 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '半數被給':
            物幹, 受 = (_幹(m.group(1), 規), m.group(2).strip().lower())
            if len(st['人序']) != 1:
                continue
            st['有專有句'] = True
            st['事件'].append(('半數轉', st['人序'][0], 受, 物幹))
            st['已讀句序'].add(i)
            return True
    if 規['無數式'] and 規['無數式'].match(t) and (not re.search('\\d', t)):
        st['已讀句序'].add(i)
        return True
    return False

def 受益與被給句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '受益與被給句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '受益與被給句：含模糊量詞'
    前句們 = (getattr(讀者, '句們', None) or [])[:i]
    for idx, ps in enumerate(前句們):
        if idx not in _取狀態(讀者)['已讀句序']:
            _讀一敘述(讀者, idx, ps, 規)
    st = _取狀態(讀者)
    舊事件數 = len(st['事件'])
    if _讀一敘述(讀者, i, s, 規):
        if len(st['事件']) > 舊事件數:
            簿 = 讀者.簿
            ev = st['事件'][-1]

            def _對主(鍵: str) -> str:
                if 鍵 == '外':
                    return '外'
                for k, v in 簿.人.items():
                    if k.lower() == 鍵:
                        return v
                return 簿.人號(鍵)

            def _對物(w: str) -> str:
                for k, v in 簿.物.items():
                    if k.lower() == w:
                        return v
                return 簿.物號(w)
            if ev[0] == '半數轉':
                _, 源鍵, 標鍵, w = ev
                物號 = _對物(w)
                源號, 標號 = (_對主(源鍵), _對主(標鍵))
                現格 = _新未知(簿)
                讀者.t += 1
                簿.事實.append(('量', f'S{i}.1', 讀者.t, 源號, 物號, 現格))
                半格 = _新未知(簿)
                二格 = _新常數(簿, Fraction(2))
                讀者.t += 1
                簿.事實.append(('比較', f'S{i}.2', 讀者.t, 現格, 半格, 物號, '倍', 二格))
                讀者.t += 1
                簿.事實.append(('移轉', f'S{i}.3', 讀者.t, 源號, 標號, 物號, 半格))
            else:
                _, 源鍵, 標鍵, 格, w = ev
                物號 = _對物(w)
                讀者.t += 1
                簿.事實.append(('移轉', f'S{i}.1', 讀者.t, _對主(源鍵), _對主(標鍵), 物號, 格))
        return None
    return '受益與被給句：非受益與被給句型'

def 受益與被給問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '受益與被給問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '受益與被給問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '受益與被給問：非受益與被給問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '受益與被給問：缺少前置敘述'
    讀者.受益被給 = _建空狀態()
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規)
    st = _取狀態(讀者)
    if st['歧義']:
        return '受益與被給問：代詞指向歧義，拒答'
    if not st['有專有句'] or not st['初量']:
        return '受益與被給問：非受益或被給情境，不搶主線'
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '受益與被給問：有未處理含數句，不猜'
    目標物 = _幹(命中.group(1), 規)
    目標鍵 = 命中.group(2).strip().lower()
    if st['主物'] and 目標物 != st['主物']:
        return '受益與被給問：問句物品不符'
    for _, (_, w) in st['初量'].items():
        if w != 目標物:
            return '受益與被給問：初量物品不符'
    for ev in st['事件']:
        if ev[-1] != 目標物:
            return '受益與被給問：事件物品不符'
    if 目標鍵 not in st['初量']:
        return '受益與被給問：問句人物無初量'
    簿 = 讀者.簿
    簿.事實.clear()
    讀者.t = 0
    if isinstance(getattr(讀者, '未接', None), set):
        讀者.未接.clear()
    for 訊 in st['通報']:
        if hasattr(簿, '通報') and isinstance(簿.通報, list):
            簿.通報.append(訊)
    物號 = 簿.物號(目標物)
    外部 = 簿.人號('外')
    擁有者號: Dict[str, str] = {'外': 外部}
    已初始化: Set[str] = set()

    def 取主(鍵: str) -> str:
        if 鍵 not in 擁有者號:
            擁有者號[鍵] = 簿.人號(鍵)
        return 擁有者號[鍵]
    for 鍵, (格, _) in st['初量'].items():
        讀者.t += 1
        簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(鍵), 物號, 格))
        已初始化.add(鍵)
    for ev in st['事件']:
        if ev[0] == '半數轉':
            _, 源鍵, 標鍵, _ = ev
            if 標鍵 not in 已初始化:
                零格 = _新常數(簿, Fraction(0))
                讀者.t += 1
                簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(標鍵), 物號, 零格))
                已初始化.add(標鍵)
            源現 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(源鍵), 物號, 源現))
            半格 = _新未知(簿)
            二格 = _新常數(簿, Fraction(2))
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 源現, 半格, 物號, '倍', 二格))
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(源鍵), 取主(標鍵), 物號, 半格))
        else:
            _, 源鍵, 標鍵, 格, _ = ev
            if 標鍵 != '外' and 標鍵 not in 已初始化:
                零格 = _新常數(簿, Fraction(0))
                讀者.t += 1
                簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(標鍵), 物號, 零格))
                已初始化.add(標鍵)
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(源鍵), 取主(標鍵), 物號, 格))
    終格 = _新未知(簿)
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(目標鍵), 物號, 終格))
    簿.問 = 終格
    return None
