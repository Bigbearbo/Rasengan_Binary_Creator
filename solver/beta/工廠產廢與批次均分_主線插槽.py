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
    p = _找檔案('工廠產廢與批次均分_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '不規則': {}, '陰代': set(), '陽代': set(), '複代': set(), '倍詞': {}, '初量們': [], '事件們': [], '問殼們': [], '問指名式': None}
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
            elif 組 in ('陰代', '陽代', '複代'):
                規[組] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '倍詞':
                規['倍詞'] = {k.lower(): int(v) for k, v in (項.get('對照') or {}).items()}
            elif 組 == '初量句':
                規['初量們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '事件句':
                規['事件們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問指名':
                規['問指名式'] = re.compile(項['正則'])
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
    return {'主物': None, '主鍵': None, '初量': {}, '初序': [], '各收': None, '事件': [], '有專有句': False, '歧義': False, '複代多主': False, '通報': [], '已讀句序': set(), '已用格': set()}

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '工廠批次', None)
    if st is None:
        st = _建空狀態()
        讀者.工廠批次 = st
    return st

def _讀一敘述(讀者: Any, i: int, s: str, 規: Dict[str, Any]) -> bool:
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
        if 型 == '各收初':
            n文, 人幹, m文, 物幹 = (m.group(1), _幹(m.group(2), 規), m.group(3), _幹(m.group(4), 規))
            gn = _登數格(簿, i, m.start(1), n文, Fraction(n文), '人數', st['已用格'])
            gm = _登數格(簿, i, m.start(3), m文, Fraction(m文), '每人初量', st['已用格'])
            st['各收'] = (gn, 人幹, gm, 物幹)
            st['主物'] = st['主物'] or 物幹
            st['主鍵'] = '總體'
            st['有專有句'] = True
            st['已讀句序'].add(i)
            return True
        if 型 == '他隊初':
            鍵 = '他隊'
            數文, 數位, 物幹 = (m.group(2), m.start(2), _幹(m.group(3), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '他隊初量', st['已用格'])
            st['初量'][鍵] = (格, 物幹)
            st['通報'].append(f'句{i + 1}他隊初量干擾未用（{數文}）')
            st['有專有句'] = True
            st['已讀句序'].add(i)
            return True
        鍵 = _幹(m.group(1), 規) if 型 == '機構初' else m.group(1).strip().lower()
        if 鍵 in 規['陰代'] or 鍵 in 規['陽代'] or 鍵 in 規['複代']:
            continue
        數文, 數位, 物幹 = (m.group(2), m.start(2), _幹(m.group(3), 規))
        格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '初量', st['已用格'])
        st['初量'][鍵] = (格, 物幹)
        if 鍵 not in st['初序']:
            st['初序'].append(鍵)
        if st['主鍵'] is None:
            st['主鍵'] = 鍵
        st['主物'] = st['主物'] or 物幹
        st['已讀句序'].add(i)
        return True
    for 型, 式 in 規['事件們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 == '含後歧義':
            _登數格(簿, i, m.start(1), m.group(1), Fraction(m.group(1)), '歧義數', st['已用格'])
            st['歧義'] = True
            st['有專有句'] = True
            st['已讀句序'].add(i)
            return True
        if 型 == '未來計畫':
            數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            _登數格(簿, i, 數位, 數文, Fraction(數文), '未來計畫數', st['已用格'])
            st['通報'].append(f'句{i + 1}下月計畫尚未發生（{數文}）')
            st['有專有句'] = True
            st['已讀句序'].add(i)
            return True
        if 型 == '挑出移去':
            數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '挑出移去數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('減', st['主鍵'], 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '用料製物':
            數1, 位1, 物1 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            數2, 位2 = (m.group(3), m.start(3))
            格1 = _登數格(簿, i, 位1, 數1, Fraction(數1), '用料數', st['已用格'])
            _登數格(簿, i, 位2, 數2, Fraction(數2), '產物干擾數', st['已用格'])
            st['通報'].append(f'句{i + 1}產物數干擾未用（{數2}）')
            st['有專有句'] = True
            st['事件'].append(('減', st['主鍵'], 格1, 物1))
            st['已讀句序'].add(i)
            return True
        if 型 == '借並收捐':
            數1, 位1, 物1 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            數2, 位2, 物2 = (m.group(3), m.start(3), _幹(m.group(4), 規))
            格1 = _登數格(簿, i, 位1, 數1, Fraction(數1), '借出數', st['已用格'])
            格2 = _登數格(簿, i, 位2, 數2, Fraction(數2), '受贈數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('減', st['主鍵'], 格1, 物1))
            st['事件'].append(('增', st['主鍵'], 格2, 物2))
            st['已讀句序'].add(i)
            return True
        if 型 == '分數失':
            分子, 分母 = (int(m.group(1)), int(m.group(2)))
            受 = m.group(3).strip().lower() if m.group(3) else '外'
            _登數格(簿, i, m.start(1), f'{分子}/{分母}', Fraction(分子, 分母), '分數比例', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('分數轉', st['主鍵'], 受, Fraction(分子, 分母), st['主物']))
            st['已讀句序'].add(i)
            return True
        if 型 == '產增':
            首詞 = t.split()[0].strip().lower()
            if 首詞 in 規['複代'] and len(st['初序']) >= 2:
                st['複代多主'] = True
            數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '產增數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('增', st['主鍵'], 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '廢減':
            數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '廢減數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('減', st['主鍵'], 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '物自減':
            數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '損耗數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('減', st['主鍵'], 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '親屬給他':
            數文, 數位 = (m.group(1), m.start(1))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '增數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('增', st['主鍵'], 格, st['主物']))
            st['已讀句序'].add(i)
            return True
        if 型 == '給出無物':
            數文, 數位 = (m.group(1), m.start(1))
            物幹 = _幹(m.group(2), 規) if m.group(2) else st['主物']
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '給出數', st['已用格'])
            st['事件'].append(('減', st['主鍵'], 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '吃掉無物':
            數文, 數位, 物幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '吃掉數', st['已用格'])
            st['事件'].append(('減', st['主鍵'], 格, 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '倍增':
            主 = m.group(1).strip().lower()
            主 = st['主鍵'] if 主 in 規['陰代'] or 主 in 規['陽代'] else 主
            倍 = 規['倍詞'].get(m.group(2).strip().lower(), 2)
            物幹 = _幹(m.group(3), 規) if m.group(3) else st['主物']
            st['有專有句'] = True
            st['事件'].append(('倍增', 主, Fraction(倍), 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '折半':
            主 = m.group(1).strip().lower()
            主 = st['主鍵'] if 主 in 規['陰代'] or 主 in 規['陽代'] else 主
            物幹 = _幹(m.group(2), 規) if m.group(2) else st['主物']
            st['有專有句'] = True
            st['事件'].append(('折半', 主, Fraction(2), 物幹))
            st['已讀句序'].add(i)
            return True
        if 型 == '清空':
            主 = m.group(1).strip().lower()
            主 = st['主鍵'] if 主 in 規['陰代'] or 主 in 規['陽代'] else 主
            st['有專有句'] = True
            st['事件'].append(('清空', 主, st['主物']))
            st['已讀句序'].add(i)
            return True
        if 型 == '棄後均分':
            數1, 位1, 物1 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            數2, 位2, 人幹 = (m.group(3), m.start(3), _幹(m.group(4), 規))
            格1 = _登數格(簿, i, 位1, 數1, Fraction(數1), '丟棄數', st['已用格'])
            格2 = _登數格(簿, i, 位2, 數2, Fraction(數2), '均分人數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('減', '總體', 格1, 物1))
            st['事件'].append(('均分', '總體', 格2, 人幹, 物1))
            st['已讀句序'].add(i)
            return True
        if 型 == '只棄':
            數1, 位1, 物1 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            格1 = _登數格(簿, i, 位1, 數1, Fraction(數1), '丟棄數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('減', st['主鍵'], 格1, 物1))
            st['已讀句序'].add(i)
            return True
        if 型 == '分餘均分':
            數2, 位2, 人幹 = (m.group(1), m.start(1), _幹(m.group(2), 規))
            格2 = _登數格(簿, i, 位2, 數2, Fraction(數2), '均分人數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('均分', st['主鍵'], 格2, 人幹, st['主物']))
            st['已讀句序'].add(i)
            return True
        if 型 == '合均分':
            物幹, 數文, 數位, 人幹 = (_幹(m.group(1), 規), m.group(2), m.start(2), _幹(m.group(3), 規))
            格 = _登數格(簿, i, 數位, 數文, Fraction(數文), '均分人數', st['已用格'])
            st['有專有句'] = True
            st['事件'].append(('合均分', 格, 人幹, 物幹))
            st['已讀句序'].add(i)
            return True
    return False

def 工廠產廢與批次均分句(讀者: Any, i: int, s: str) -> Optional[str]:
    _orig = getattr(讀者, '原文', '') or ''
    if ',' in _orig and (' gave ' in _orig.lower() or ' gives ' in _orig.lower()):
        return '工廠產廢：多人逗號移轉交其他模組'
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '工廠產廢與批次均分句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '工廠產廢與批次均分句：含模糊量詞'
    前句們 = (getattr(讀者, '句們', None) or [])[:i]
    for idx, ps in enumerate(前句們):
        if idx not in _取狀態(讀者)['已讀句序']:
            _讀一敘述(讀者, idx, ps, 規)
    st = _取狀態(讀者)
    舊數 = len(st['事件'])
    if _讀一敘述(讀者, i, s, 規):
        if st['歧義']:
            return '工廠產廢與批次均分句：含未來歧義，拒答'
        if len(st['事件']) > 舊數:
            簿 = 讀者.簿

            def _找主(鍵: Optional[str]) -> Optional[str]:
                if 鍵:
                    for k, v in 簿.人.items():
                        if k.lower() == 鍵:
                            return v
                for f in 簿.事實:
                    if isinstance(f, tuple) and len(f) >= 6 and (f[0] == '量'):
                        return f[3]
                return None

            def _找物(w: Optional[str]) -> Optional[str]:
                if w:
                    for k, v in 簿.物.items():
                        if k.lower() == w:
                            return v
                for f in 簿.事實:
                    if isinstance(f, tuple) and len(f) >= 6 and (f[0] == '量'):
                        return f[4]
                return None
            for ev in st['事件'][舊數:]:
                類 = ev[0]
                if 類 == '增':
                    主號, 物號 = (_找主(ev[1]), _找物(ev[3]))
                    if 主號 and 物號:
                        讀者.t += 1
                        簿.事實.append(('移轉', f'S{i}.1', 讀者.t, '外', 主號, 物號, ev[2]))
                elif 類 == '減':
                    主號, 物號 = (_找主(ev[1]), _找物(ev[3]))
                    if 主號 and 物號:
                        讀者.t += 1
                        簿.事實.append(('移轉', f'S{i}.1', 讀者.t, 主號, '外', 物號, ev[2]))
                elif 類 == '倍增':
                    主號, 物號 = (_找主(ev[1]), _找物(ev[3]))
                    if 主號 and 物號:
                        現格 = _新未知(簿)
                        讀者.t += 1
                        簿.事實.append(('量', f'S{i}.1', 讀者.t, 主號, 物號, 現格))
                        增倍 = _新常數(簿, ev[2] - 1)
                        增格 = _新未知(簿)
                        讀者.t += 1
                        簿.事實.append(('比較', f'S{i}.2', 讀者.t, 增格, 現格, 物號, '倍', 增倍))
                        讀者.t += 1
                        簿.事實.append(('移轉', f'S{i}.3', 讀者.t, '外', 主號, 物號, 增格))
                elif 類 == '折半':
                    主號, 物號 = (_找主(ev[1]), _找物(ev[3]))
                    if 主號 and 物號:
                        現格 = _新未知(簿)
                        讀者.t += 1
                        簿.事實.append(('量', f'S{i}.1', 讀者.t, 主號, 物號, 現格))
                        半格 = _新未知(簿)
                        二格 = _新常數(簿, ev[2])
                        讀者.t += 1
                        簿.事實.append(('比較', f'S{i}.2', 讀者.t, 現格, 半格, 物號, '倍', 二格))
                        讀者.t += 1
                        簿.事實.append(('移轉', f'S{i}.3', 讀者.t, 主號, '外', 物號, 半格))
                elif 類 == '清空':
                    主號, 物號 = (_找主(ev[1]), _找物(ev[2]))
                    if 主號 and 物號:
                        現格 = _新未知(簿)
                        讀者.t += 1
                        簿.事實.append(('量', f'S{i}.1', 讀者.t, 主號, 物號, 現格))
                        讀者.t += 1
                        簿.事實.append(('移轉', f'S{i}.2', 讀者.t, 主號, '外', 物號, 現格))
                elif 類 == '分數轉':
                    主號, 物號 = (_找主(ev[1]), _找物(ev[4]))
                    if 主號 and 物號:
                        受號 = '外' if ev[2] == '外' else 簿.人號(ev[2])
                        現格 = _新未知(簿)
                        讀者.t += 1
                        簿.事實.append(('量', f'S{i}.1', 讀者.t, 主號, 物號, 現格))
                        份格 = _新未知(簿)
                        比格 = _新常數(簿, ev[3])
                        讀者.t += 1
                        簿.事實.append(('比較', f'S{i}.2', 讀者.t, 份格, 現格, 物號, '倍', 比格))
                        讀者.t += 1
                        簿.事實.append(('移轉', f'S{i}.3', 讀者.t, 主號, 受號, 物號, 份格))
        return None
    return '工廠產廢與批次均分句：非工廠產廢或批次均分句型'

def 工廠產廢與批次均分問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '工廠產廢與批次均分問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '工廠產廢與批次均分問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '工廠產廢與批次均分問：非工廠產廢或批次均分問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '工廠產廢與批次均分問：缺少前置敘述'
    讀者.工廠批次 = _建空狀態()
    for idx, s in enumerate(前句們):
        _讀一敘述(讀者, idx, s, 規)
    st = _取狀態(讀者)
    if st['歧義'] or st['複代多主']:
        return '工廠產廢與批次均分問：語意或主語歧義，拒答'
    if not st['有專有句']:
        return '工廠產廢與批次均分問：無專有事件，不搶主線'
    if st['各收'] is None and (not st['初量']):
        return '工廠產廢與批次均分問：缺少初量'
    for idx, s in enumerate(前句們):
        if re.search('\\d', s or '') and idx not in st['已讀句序']:
            return '工廠產廢與批次均分問：有未處理含數句，不猜'
    目標物 = _幹(命中.group(1), 規)
    if st['主物'] and 目標物 != st['主物']:
        return '工廠產廢與批次均分問：問句物品不符'
    for _, (_, w) in st['初量'].items():
        if w != 目標物:
            return '工廠產廢與批次均分問：初量物品不符'
    for ev in st['事件']:
        if ev[-1] and ev[-1] != 目標物:
            return '工廠產廢與批次均分問：事件物品不符'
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
    if st['各收'] is not None:
        人數格, _, 每人格, _ = st['各收']
        總初格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 總初格, 每人格, 物號, '倍', 人數格))
        讀者.t += 1
        簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主('總體'), 物號, 總初格))
        已初始化.add('總體')
    else:
        for 鍵 in st['初序']:
            格, _ = st['初量'][鍵]
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(鍵), 物號, 格))
            已初始化.add(鍵)
    每人結果格: Optional[str] = None
    for ev in st['事件']:
        類 = ev[0]
        if 類 == '增':
            _, 主鍵, 格, _ = ev
            if 主鍵 not in 已初始化:
                return '工廠產廢與批次均分問：增事件主體未初始化'
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 外部, 取主(主鍵), 物號, 格))
        elif 類 == '減':
            _, 主鍵, 格, _ = ev
            if 主鍵 not in 已初始化:
                return '工廠產廢與批次均分問：減事件主體未初始化'
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(主鍵), 外部, 物號, 格))
        elif 類 == '分數轉':
            _, 源鍵, 受鍵, 比例, _ = ev
            if 源鍵 not in 已初始化:
                return '工廠產廢與批次均分問：分數轉主體未初始化'
            if 受鍵 != '外' and 受鍵 not in 已初始化:
                零格 = _新常數(簿, Fraction(0))
                讀者.t += 1
                簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(受鍵), 物號, 零格))
                已初始化.add(受鍵)
            源現 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(源鍵), 物號, 源現))
            份格 = _新未知(簿)
            比格 = _新常數(簿, 比例)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 份格, 源現, 物號, '倍', 比格))
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(源鍵), 取主(受鍵), 物號, 份格))
        elif 類 == '倍增':
            _, 主鍵, 倍值, _ = ev
            if 主鍵 not in 已初始化:
                return '工廠產廢與批次均分問：倍增主體未初始化'
            現格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(主鍵), 物號, 現格))
            增倍格 = _新常數(簿, 倍值 - 1)
            增格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 增格, 現格, 物號, '倍', 增倍格))
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 外部, 取主(主鍵), 物號, 增格))
        elif 類 == '折半':
            _, 主鍵, 除值, _ = ev
            if 主鍵 not in 已初始化:
                return '工廠產廢與批次均分問：折半主體未初始化'
            現格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(主鍵), 物號, 現格))
            半格 = _新未知(簿)
            二格 = _新常數(簿, 除值)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 現格, 半格, 物號, '倍', 二格))
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(主鍵), 外部, 物號, 半格))
        elif 類 == '清空':
            _, 主鍵, _ = ev
            if 主鍵 not in 已初始化:
                return '工廠產廢與批次均分問：清空主體未初始化'
            現格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(主鍵), 物號, 現格))
            讀者.t += 1
            簿.事實.append(('移轉', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(主鍵), 外部, 物號, 現格))
        elif 類 == '均分':
            _, 主鍵, 人數格, _, _ = ev
            餘格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(主鍵), 物號, 餘格))
            每人格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 餘格, 每人格, 物號, '倍', 人數格))
            每人結果格 = 每人格
        elif 類 == '合均分':
            _, 人數格, _, _ = ev
            if len(st['初序']) < 2:
                return '工廠產廢與批次均分問：合均分少於兩人'
            各格 = [st['初量'][k][0] for k in st['初序']]
            總格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, 各格))
            每人格 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 總格, 每人格, 物號, '倍', 人數格))
            每人結果格 = 每人格
    if 問型 == '問每人':
        if not 每人結果格:
            return '工廠產廢與批次均分問：問每人但無均分事件'
        簿.問 = 每人結果格
        return None
    if 問型 == '問受者':
        受鍵 = 命中.group(2).strip().lower()
        if 受鍵 not in 已初始化:
            return '工廠產廢與批次均分問：受者未在帳本'
        終格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(受鍵), 物號, 終格))
        簿.問 = 終格
        return None
    問鍵 = st['主鍵']
    if 問型 == '問餘':
        mq = 規['問指名式'].search(問句) if 規['問指名式'] else None
        if mq:
            指 = mq.group(1).strip().lower()
            if 指 in 已初始化:
                問鍵 = 指
    if 問鍵 not in 已初始化:
        return '工廠產廢與批次均分問：問句主體未初始化'
    終格 = _新未知(簿)
    讀者.t += 1
    簿.事實.append(('量', f'S0.{len(簿.事實) + 1}', 讀者.t, 取主(問鍵), 物號, 終格))
    簿.問 = 終格
    return None
