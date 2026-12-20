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
    p = _找檔案('場所庫存借退_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '未讀攔截式': None, '不規則': {}, '單代': set(), '複代': set(), '受代': set(), '外客': set(), '吃動': set(), '初量們': [], '事件們': [], '問殼們': []}
    if p is not None:
        for 行 in p.read_text(encoding='utf-8').splitlines():
            行 = 行.strip()
            if not 行:
                continue
            項 = json.loads(行)
            組 = 項.get('組別')
            if 組 == '模糊量詞':
                規['模糊式'] = re.compile(項['正則'])
            elif 組 == '未讀攔截詞':
                規['未讀攔截式'] = re.compile(項['正則'])
            elif 組 == '不規則複數':
                規['不規則'] = {k.lower(): v.lower() for k, v in (項.get('對照') or {}).items()}
            elif 組 == '單數代詞':
                規['單代'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '複數代詞':
                規['複代'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '受格代詞':
                規['受代'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '外客名':
                規['外客'] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '吃掉動詞':
                規['吃動'] = {x.lower() for x in 項.get('表') or []}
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
    return {'主場': None, '主物': None, '有場所': False, '有借出': False, '初量': {}, '事件': [], '通報': [], '上一人': None, '上一外客': None, '上一借量': None, '已讀句序': set(), '已用格': set()}

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '場所庫存', None)
    if st is None:
        st = _建空狀態()
        讀者.場所庫存 = st
    return st

def _解角色(名: str, st: Dict[str, Any], 規: Dict[str, Any]) -> str:
    k = (名 or '').strip().lower()
    if k in 規['單代']:
        return st['上一人'] or k
    if k in 規['複代']:
        return st['上一外客'] or st['主場'] or k
    if k in 規['外客']:
        st['上一外客'] = k
        return k
    st['上一人'] = k
    return k

def _補入主線補貨(讀者: Any, i: int, 格: str, 值: Fraction, 物幹: str) -> None:
    簿 = 讀者.簿
    物號 = 簿.物.get(物幹)
    if not 物號:
        return
    主號 = None
    for f in 簿.事實:
        if isinstance(f, tuple) and len(f) >= 6 and (f[0] == '量') and (f[4] == 物號):
            主號 = f[3]
            break
    if 主號:
        讀者.t += 1
        簿.事實.append(('移轉', f'S{i}.1', 讀者.t, '外', 主號, 物號, 值))

def _讀一敘述(讀者: Any, i: int, s: str, 規: Dict[str, Any], 同步主線: bool=False) -> bool:
    st = _取狀態(讀者)
    if i in st['已讀句序']:
        return True
    t = (s or '').strip()
    if not t:
        return False
    簿 = 讀者.簿
    for 型, 式 in 規['初量們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '場所在':
            數文, 數位, 物幹, 場幹 = (m.group(1), m.start(1), _幹(m.group(2), 規), _幹(m.group(3), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '場所初量', st['已用格'])
            st['主場'] = 場幹
            st['主物'] = st['主物'] or 物幹
            st['有場所'] = True
            st['初量'][場幹] = (格, 物幹)
            st['已讀句序'].add(i)
            return True
        if 型 == '機構有':
            場幹, 數文, 數位, 物幹 = (_幹(m.group(1), 規), m.group(2), m.start(2), _幹(m.group(3), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '機構初量', st['已用格'])
            st['主場'] = 場幹
            st['主物'] = st['主物'] or 物幹
            st['有場所'] = True
            st['初量'][場幹] = (格, 物幹)
            st['已讀句序'].add(i)
            return True
        if 型 == '人初有':
            人鍵, 數文, 數位, 物幹 = (m.group(1).strip().lower(), m.group(2), m.start(2), _幹(m.group(3), 規))
            if 人鍵 in 規['單代'] or 人鍵 in 規['複代']:
                continue
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '人初量', st['已用格'])
            if st['主場'] is None:
                st['主場'] = 人鍵
            st['主物'] = st['主物'] or 物幹
            st['初量'][人鍵] = (格, 物幹)
            st['上一人'] = 人鍵
            st['已讀句序'].add(i)
            return True
    for 型, 式 in 規['事件們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '留原地':
            人 = _解角色(m.group(1), st, 規)
            數文, 數位, 物幹, 場2 = (m.group(2), m.start(2), _幹(m.group(3), 規), _幹(m.group(4), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '留原地數', st['已用格'])
            if st['主場'] and 場2 == st['主場']:
                st['有借出'] = True
                st['通報'].append(f'句{i + 1}留原地未移出（{數文}）')
                st['事件'].append(('留原地', 人, 格, 物幹))
                st['已讀句序'].add(i)
                return True
            continue
        if 型 == '半數借出':
            人 = _解角色(m.group(1), st, 規)
            物幹 = _幹(m.group(2), 規)
            if not st['主場']:
                continue
            st['有借出'] = True
            st['事件'].append(('半數借出', st['主場'], 人, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '借轉第三人':
            _解角色(m.group(1), st, 規)
            數文, 數位, 物幹, 場2, 受人 = (m.group(2), m.start(2), _幹(m.group(3), 規), _幹(m.group(4), 規), m.group(5).strip().lower())
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '借轉數', st['已用格'])
            來源 = 場2 if 場2 in st['初量'] else st['主場']
            if not 來源:
                continue
            st['有借出'] = True
            st['事件'].append(('移轉', 來源, 受人, 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '轉前數':
            人 = _解角色(m.group(1), st, 規)
            受人 = m.group(2).strip().lower()
            if st['上一借量'] is not None:
                借人, 前格, 前物, 前值 = st['上一借量']
                st['有借出'] = True
                st['事件'].append(('移轉', 借人, 受人, 前格, 前物))
                if 同步主線:
                    物號 = 簿.物.get(前物)
                    受號 = next((v for k, v in 簿.人.items() if k.lower() == 受人), None)
                    if 物號 and 受號:
                        讀者.t += 1
                        簿.事實.append(('移轉', f'S{i}.1', 讀者.t, '外', 受號, 物號, 前值))
                st['已讀句序'].add(i)
                return True
            if 同步主線:
                st['已讀句序'].add(i)
                return True
            continue
        if 型 == '吃前數':
            _解角色(m.group(1), st, 規)
            if st['上一借量'] is not None:
                借人, 前格, 前物, _ = st['上一借量']
                st['有借出'] = True
                st['事件'].append(('移轉', 借人, '外', 前格, 前物))
                st['已讀句序'].add(i)
                return True
            if 同步主線:
                st['已讀句序'].add(i)
                return True
            continue
        if 型 == '人轉人':
            來源 = _解角色(m.group(1), st, 規)
            數文, 數位 = (m.group(2), m.start(2))
            物幹 = _幹(m.group(3), 規) if m.group(3) else st['主物'] or ''
            受人 = m.group(4).strip().lower()
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '人轉人數', st['已用格'])
            st['有借出'] = True
            st['事件'].append(('移轉', 來源, 受人, 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '歸還':
            還人 = _解角色(m.group(1), st, 規)
            數文, 數位, 物幹 = (m.group(2), m.start(2), _幹(m.group(3), 規))
            目標 = _幹(m.group(4), 規) if m.group(4) else st['主場']
            if not 目標:
                continue
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '歸還數', st['已用格'])
            st['有借出'] = True
            st['事件'].append(('歸還', 還人, 目標, 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '補貨':
            if not st['有場所'] and (not m.group(1)):
                continue
            場2 = _幹(m.group(1), 規) if m.group(1) else st['主場']
            數文, 數位, 物幹 = (m.group(3), m.start(3), _幹(m.group(4), 規))
            if not 場2:
                continue
            值 = Fraction(數文)
            格 = _登數格(簿, i, 數位, 數文, 值, '補貨數', st['已用格'])
            st['有借出'] = True
            st['事件'].append(('補貨', 場2, 格, 物幹))
            if 同步主線:
                _補入主線補貨(讀者, i, 格, 值, 物幹)
            st['已讀句序'].add(i)
            return True
        if 型 == '借買出':
            動作人 = _解角色(m.group(1), st, 規)
            數文, 數位, 物幹 = (m.group(2), m.start(2), _幹(m.group(3), 規))
            場2 = _幹(m.group(4), 規) if m.group(4) else None
            源詞 = m.group(5).strip().lower() if m.group(5) else None
            單價文 = m.group(6)
            尾動 = (m.group(7) or '').strip().lower()
            來源 = 場2 if 場2 and 場2 in st['初量'] else st['主場']
            if 源詞 and 源詞 not in 規['受代'] and (源詞 in st['初量']):
                來源 = 源詞
            if not 來源:
                continue
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '借買數', st['已用格'])
            if 單價文:
                _登數格(簿, i, m.start(6), 單價文, Fraction(單價文), '干擾單價', st['已用格'])
                st['通報'].append(f'句{i + 1}單價干擾未用（{單價文}）')
            目標 = '外' if 尾動 in 規['吃動'] else 動作人
            st['有借出'] = True
            st['上一借量'] = (目標, 格, 物幹, Fraction(數文))
            st['事件'].append(('移轉', 來源, 目標, 格, 物幹))
            st['已讀句序'].add(i)
            return True
    return False

def 場所庫存借退句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '場所庫存借退句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '場所庫存借退句：含模糊量詞'
    前句們 = (getattr(讀者, '句們', None) or [])[:i]
    for idx, ps in enumerate(前句們):
        if idx not in _取狀態(讀者)['已讀句序']:
            _讀一敘述(讀者, idx, ps, 規, 同步主線=False)
    if _讀一敘述(讀者, i, s, 規, 同步主線=True):
        return None
    return '場所庫存借退句：非場所庫存借退句型'

def 場所庫存借退問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '場所庫存借退問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '場所庫存借退問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '場所庫存借退問：非場所庫存借退問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '場所庫存借退問：缺少前置敘述'
    讀者.場所庫存 = _建空狀態()
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規, 同步主線=False)
    st = _取狀態(讀者)
    if not st['主場'] or not st['有借出']:
        return '場所庫存借退問：非場所借退情境'
    if not st['有場所'] and len(st['初量']) < 1:
        return '場所庫存借退問：缺少初量'
    for idx, s in enumerate(前句們):
        if idx not in st['已讀句序'] and (re.search('\\d', s or '') or (規['未讀攔截式'] and 規['未讀攔截式'].search(s or ''))):
            return '場所庫存借退問：有未處理含數或事件句，不猜'
    目標物 = _幹(命中.group(1), 規)
    if st['主物'] and 目標物 != st['主物']:
        return '場所庫存借退問：問句物品與庫存不符'
    for _, (_, w) in st['初量'].items():
        if w != 目標物:
            return '場所庫存借退問：初量物品不符'
    for ev in st['事件']:
        if ev[-1] and ev[-1] != 目標物:
            return '場所庫存借退問：事件物品不符'
    if 問型 == '問場所':
        問場 = _幹(命中.group(2), 規) if 命中.group(2) else st['主場']
        if 問場 != st['主場']:
            return '場所庫存借退問：問句場所與主場不符'
        目標鍵 = st['主場']
    elif 問型 == '問機構':
        問場 = _幹(命中.group(2), 規)
        if 問場 != st['主場']:
            return '場所庫存借退問：問句機構與主場不符'
        目標鍵 = st['主場']
    else:
        目標鍵 = 命中.group(2).strip().lower()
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
    已初始化: Set[str] = set()
    擁有者號: Dict[str, str] = {'外': 外部}

    def 取主(鍵: str) -> str:
        if 鍵 not in 擁有者號:
            擁有者號[鍵] = 簿.人號(鍵)
        return 擁有者號[鍵]
    for 鍵, (格, _) in st['初量'].items():
        讀者.t += 1
        簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(鍵), 物號, 格))
        已初始化.add(鍵)
    for ev in st['事件']:
        類 = ev[0]
        if 類 == '留原地':
            continue
        if 類 == '半數借出':
            _, 源鍵, 人鍵, _ = ev
            if 人鍵 not in 已初始化:
                零格 = _新常數(簿, Fraction(0))
                讀者.t += 1
                簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(人鍵), 物號, 零格))
                已初始化.add(人鍵)
            源現 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(源鍵), 物號, 源現))
            半格 = _新未知(簿)
            二格 = _新常數(簿, Fraction(2))
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 源現, 半格, 物號, '倍', 二格))
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(源鍵), 取主(人鍵), 物號, 半格))
            continue
        if 類 == '移轉':
            _, 源鍵, 標鍵, 格, _ = ev
            if 標鍵 != '外' and 標鍵 not in 已初始化:
                零格 = _新常數(簿, Fraction(0))
                讀者.t += 1
                簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(標鍵), 物號, 零格))
                已初始化.add(標鍵)
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(源鍵), 取主(標鍵), 物號, 格))
            continue
        if 類 == '歸還':
            _, 還鍵, 標鍵, 格, _ = ev
            源主 = 取主(還鍵) if 還鍵 in 已初始化 else 外部
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 源主, 取主(標鍵), 物號, 格))
            continue
        if 類 == '補貨':
            _, 場鍵, 格, _ = ev
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 外部, 取主(場鍵), 物號, 格))
            continue
    if 目標鍵 not in 已初始化:
        return '場所庫存借退問：問句對象未出現在帳本'
    終格 = _新未知(簿)
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(目標鍵), 物號, 終格))
    簿.問 = 終格
    return None
