# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
_規則檔名 = '平均速度_主線插槽.jsonl'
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
    距對照: Dict[str, str] = {}
    時對照: Dict[str, str] = {}
    速對照: Dict[str, Tuple[str, str]] = {}
    距換表: Dict[str, Tuple[str, Fraction]] = {}
    時換表: Dict[str, Fraction] = {}
    順流詞: set = set()
    逆流詞: set = set()
    敘述式們: List[Tuple[str, re.Pattern]] = []
    問殼們: List[Tuple[str, re.Pattern]] = []
    相對敘述式們: List[Tuple[str, re.Pattern]] = []
    相對問殼們: List[Tuple[str, re.Pattern]] = []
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
            elif g == '距離單位對照':
                距對照.update({k.lower(): v for k, v in d['對照'].items()})
            elif g == '時間單位對照':
                時對照.update({k.lower(): v for k, v in d['對照'].items()})
            elif g == '速度複合對照':
                for k, pair in d['對照'].items():
                    速對照[k.lower()] = (pair[0], pair[1])
            elif g == '敘述式':
                敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '問殼':
                問殼們.append((d['型'], re.compile(d['正則'])))
            elif g == '距離換算表':
                for k, pair in d['對照'].items():
                    距換表[k] = (pair[0], Fraction(pair[1]))
            elif g == '時間換算表':
                for k, v in d['對照'].items():
                    時換表[k] = Fraction(v)
            elif g == '順流詞':
                順流詞 = {w.lower() for w in d['詞形']}
            elif g == '逆流詞':
                逆流詞 = {w.lower() for w in d['詞形']}
            elif g == '相對敘述式':
                相對敘述式們.append((d['型'], re.compile(d['正則'])))
            elif g == '相對問殼':
                相對問殼們.append((d['型'], re.compile(d['正則'])))
    _快取規則 = {'模糊式': 模糊式, '數值式': 數值式, '距對照': 距對照, '時對照': 時對照, '速對照': 速對照, '距換表': 距換表, '時換表': 時換表, '順流詞': 順流詞, '逆流詞': 逆流詞, '敘述式們': 敘述式們, '問殼們': 問殼們, '相對敘述式們': 相對敘述式們, '相對問殼們': 相對問殼們}
    return _快取規則

def _轉非負數(字: str) -> Optional[Fraction]:
    try:
        v = Fraction(字.replace(',', ''))
        return v if v >= 0 else None
    except Exception:
        return None

def _轉正數(s: str) -> Optional[Fraction]:
    try:
        v = Fraction(s.replace(',', '').strip())
        return v if v > 0 else None
    except Exception:
        return None

def _規距(u: str, 規: Dict[str, Any]) -> Optional[str]:
    return 規['距對照'].get(' '.join(u.lower().split()))

def _規時(u: str, 規: Dict[str, Any]) -> Optional[str]:
    return 規['時對照'].get(' '.join(u.lower().split()))

def _規速(u: str, 規: Dict[str, Any]) -> Optional[Tuple[str, str]]:
    return 規['速對照'].get(' '.join(u.lower().split()))

def _登數格(簿: Any, i: int, 位: int, 文: str, 值: Fraction, 角色: str) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    return 名

def _補量(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _鏈加總(簿: Any, 讀者: Any, 格們: List[str], 數號: str) -> str:
    if len(格們) == 1:
        return 格們[0]
    前 = 格們[0]
    for 格 in 格們[1:]:
        和 = _補量(簿)
        編 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('加總', 編, 讀者.t, 和, [前, 格]))
        前 = 和
    return 前

def _解析句段(s: str, 規: Dict[str, Any]) -> Optional[Tuple[str, List[Dict[str, Any]]]]:
    for 型, 式 in 規['敘述式們']:
        m = 式.match(s)
        if not m:
            continue
        if 型 == '雙段距時':
            d1, du1, t1, tu1, d2, du2, t2, tu2 = m.groups()
            段們 = [{'型': '距時', 'd': d1, 'd位': m.start(1), '距單': _規距(du1, 規), 't': t1, 't位': m.start(3), '時單': _規時(tu1, 規)}, {'型': '距時', 'd': d2, 'd位': m.start(5), '距單': _規距(du2, 規), 't': t2, 't位': m.start(7), '時單': _規時(tu2, 規)}]
            return (型, 段們)
        if 型 == '單段距時':
            d1, du1, t1, tu1 = m.groups()
            段們 = [{'型': '距時', 'd': d1, 'd位': m.start(1), '距單': _規距(du1, 規), 't': t1, 't位': m.start(3), '時單': _規時(tu1, 規)}]
            return (型, 段們)
        if 型 == '雙段距速':
            d1, du1, v1, vu1, d2, du2, v2, vu2 = m.groups()
            sv1 = _規速(vu1, 規)
            sv2 = _規速(vu2, 規)
            if not sv1 or not sv2:
                return None
            段們 = [{'型': '距速', 'd': d1, 'd位': m.start(1), '距單': _規距(du1, 規), 'v': v1, 'v位': m.start(3), '速距單': sv1[0], '速時單': sv1[1]}, {'型': '距速', 'd': d2, 'd位': m.start(5), '距單': _規距(du2, 規), 'v': v2, 'v位': m.start(7), '速距單': sv2[0], '速時單': sv2[1]}]
            return (型, 段們)
        if 型 == '單段距速':
            d1, du1, v1, vu1 = m.groups()
            sv1 = _規速(vu1, 規)
            if not sv1:
                return None
            段們 = [{'型': '距速', 'd': d1, 'd位': m.start(1), '距單': _規距(du1, 規), 'v': v1, 'v位': m.start(3), '速距單': sv1[0], '速時單': sv1[1]}]
            return (型, 段們)
        if 型 == '雙段時速':
            v1, vu1, t1, tu1, v2, vu2, t2, tu2 = m.groups()
            sv1 = _規速(vu1, 規)
            sv2 = _規速(vu2, 規)
            if not sv1 or not sv2:
                return None
            段們 = [{'型': '時速', 'v': v1, 'v位': m.start(1), '速距單': sv1[0], '速時單': sv1[1], 't': t1, 't位': m.start(3), '時單': _規時(tu1, 規)}, {'型': '時速', 'v': v2, 'v位': m.start(5), '速距單': sv2[0], '速時單': sv2[1], 't': t2, 't位': m.start(7), '時單': _規時(tu2, 規)}]
            return (型, 段們)
        if 型 == '單段時速':
            v1, vu1, t1, tu1 = m.groups()
            sv1 = _規速(vu1, 規)
            if not sv1:
                return None
            段們 = [{'型': '時速', 'v': v1, 'v位': m.start(1), '速距單': sv1[0], '速時單': sv1[1], 't': t1, 't位': m.start(3), '時單': _規時(tu1, 規)}]
            return (型, 段們)
    return None

def _找已登格(簿: Any, 值: Fraction, 已用: set) -> Optional[str]:
    for k, c in 簿.數格.items():
        if k[0] >= 0 and c.get('值') == 值 and c.get('格') and (c['格'] not in 已用):
            格 = c['格']
            if 簿.量名.get(格) is None:
                簿.量名[格] = 值
            return 格
    return None

def _常數格(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _加倍(簿: Any, t: int, 號: str, 左: str, 右: str, 倍格: str) -> None:
    簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', t, 左, 右, 號, '倍', 倍格))

def _加總(簿: Any, t: int, 總格: str, 項們: List[str]) -> None:
    簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', t, 總格, 項們))

def _格已由換算(簿: Any, 格: str) -> bool:
    for f in getattr(簿, '事實', []) or []:
        if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '加總') and (f[3] == 格):
            return True
    return False

def _登或找相對格(簿: Any, 相狀: Dict[str, Any], i: Optional[int], 位: int, 文: str, 值: Fraction, 角色: str) -> Tuple[str, bool]:
    if i is not None and i >= 0:
        for (句序, _位), c in 簿.數格.items():
            if 句序 != i:
                continue
            格 = c.get('格')
            if not 格 or 格 in 相狀['已收格']:
                continue
            if 簿.量名.get(格) == 值 or c.get('值') == 值:
                已換 = _格已由換算(簿, 格)
                if 簿.量名.get(格) is None and (not 已換):
                    簿.量名[格] = 值
                c['角色'] = 角色
                相狀['已收格'].add(格)
                return (格, 已換)
        名 = _登數格(簿, i, 位, 文, 值, 角色)
        相狀['已收格'].add(名)
        return (名, False)
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    相狀['已收格'].add(名)
    return (名, False)

def _取相對狀態(讀者: Any) -> Dict[str, Any]:
    相狀 = getattr(讀者, '相對運動', None)
    if 相狀 is None:
        簿 = 讀者.簿
        號 = 簿.物號('數')
        簿.物註[號] = '可分'
        相狀 = {'數號': 號, '維度': None, '相向': None, '初距': None, '先出發時': None, '主體速': {}, '靜水': None, '已讀句': set(), '已收格': set()}
        讀者.相對運動 = 相狀
    return 相狀

def _轉距基(簿: Any, t: int, 號: str, 原格: str, 距單: str, 已換: bool, 規: Dict[str, Any]) -> Optional[Tuple[str, str]]:
    info = 規['距換表'].get(距單)
    if not info:
        return None
    維度, 倍 = info
    if 已換 and 維度 == '公長':
        倍 = Fraction(1, 1000)
    if 倍 == 1:
        return (維度, 原格)
    倍格 = _常數格(簿, 倍)
    基格 = _補量(簿)
    _加倍(簿, t, 號, 基格, 原格, 倍格)
    return (維度, 基格)

def _轉時基(簿: Any, t: int, 號: str, 原格: str, 時單: str, 規: Dict[str, Any]) -> Optional[str]:
    倍 = 規['時換表'].get(時單)
    if 倍 is None:
        return None
    if 倍 == 1:
        return 原格
    倍格 = _常數格(簿, 倍)
    基格 = _補量(簿)
    _加倍(簿, t, 號, 基格, 原格, 倍格)
    return 基格

def _轉速基(簿: Any, t: int, 號: str, 原格: str, 速單: Tuple[str, str], 規: Dict[str, Any]) -> Optional[Tuple[str, str]]:
    dinfo = 規['距換表'].get(速單[0])
    t倍 = 規['時換表'].get(速單[1])
    if not dinfo or t倍 is None:
        return None
    維度, d倍 = dinfo
    cur = 原格
    if d倍 != 1:
        d倍格 = _常數格(簿, d倍)
        中 = _補量(簿)
        _加倍(簿, t, 號, 中, cur, d倍格)
        cur = 中
    if t倍 != 1:
        t倍格 = _常數格(簿, t倍)
        基 = _補量(簿)
        _加倍(簿, t, 號, cur, 基, t倍格)
        cur = 基
    return (維度, cur)

def _讀相對句(讀者: Any, i: int, s: str, 規: Dict[str, Any]) -> Optional[str]:
    相狀 = _取相對狀態(讀者)
    if i >= 0 and i in 相狀['已讀句']:
        return None
    簿 = 讀者.簿
    t = 讀者.t
    號 = 相狀['數號']
    s清 = s.strip()

    def 核維度(維度: str) -> bool:
        if 相狀['維度'] is None:
            相狀['維度'] = 維度
            return True
        return 相狀['維度'] == 維度
    for 型, 式 in 規['相對敘述式們']:
        m = 式.match(s清)
        if not m:
            continue
        if 型 == '相向相遇':
            if m.group(1):
                _登或找相對格(簿, 相狀, i, m.start(1), m.group(1), Fraction(2), '相對主體數')
            dv, v1v, v2v = (_轉非負數(m.group(2)), _轉正數(m.group(4)), _轉正數(m.group(6)))
            du, su1, su2 = (_規距(m.group(3), 規), _規速(m.group(5), 規), _規速(m.group(7), 規))
            if dv is None or not (v1v and v2v and du and su1 and su2):
                return '相對運動句：相向數值或單位無效'
            dg, d換 = _登或找相對格(簿, 相狀, i, m.start(2), m.group(2), dv, '相對距離')
            v1g, _ = _登或找相對格(簿, 相狀, i, m.start(4), m.group(4), v1v, '相對速率')
            v2g, _ = _登或找相對格(簿, 相狀, i, m.start(6), m.group(6), v2v, '相對速率')
            rd = _轉距基(簿, t, 號, dg, du, d換, 規)
            rv1 = _轉速基(簿, t, 號, v1g, su1, 規)
            rv2 = _轉速基(簿, t, 號, v2g, su2, 規)
            if not (rd and rv1 and rv2) or not (核維度(rd[0]) and 核維度(rv1[0]) and 核維度(rv2[0])):
                return '相對運動句：相向維度不相容'
            相狀['相向'] = {'距基': rd[1], 'v1基': rv1[1], 'v2基': rv2[1]}
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '相向距':
            if m.group(1):
                _登或找相對格(簿, 相狀, i, m.start(1), m.group(1), Fraction(2), '相對主體數')
            dv, du = (_轉非負數(m.group(2)), _規距(m.group(3), 規))
            if dv is None or not du:
                return '相對運動句：相向距無效'
            dg, d換 = _登或找相對格(簿, 相狀, i, m.start(2), m.group(2), dv, '相對距離')
            rd = _轉距基(簿, t, 號, dg, du, d換, 規)
            if not rd or not 核維度(rd[0]):
                return '相對運動句：相向距維度不相容'
            相狀.setdefault('相向分', {})['距基'] = rd[1]
            if 'v1基' in 相狀['相向分'] and 'v2基' in 相狀['相向分']:
                相狀['相向'] = {'距基': rd[1], 'v1基': 相狀['相向分']['v1基'], 'v2基': 相狀['相向分']['v2基']}
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '相向雙速':
            if m.group(1):
                _登或找相對格(簿, 相狀, i, m.start(1), m.group(1), Fraction(1), '相對主體數')
            v1v, v2v = (_轉正數(m.group(2)), _轉正數(m.group(4)))
            su1, su2 = (_規速(m.group(3), 規), _規速(m.group(5), 規))
            if not (v1v and v2v and su1 and su2):
                return '相對運動句：相向雙速無效'
            v1g, _ = _登或找相對格(簿, 相狀, i, m.start(2), m.group(2), v1v, '相對速率')
            v2g, _ = _登或找相對格(簿, 相狀, i, m.start(4), m.group(4), v2v, '相對速率')
            rv1 = _轉速基(簿, t, 號, v1g, su1, 規)
            rv2 = _轉速基(簿, t, 號, v2g, su2, 規)
            if not (rv1 and rv2) or not (核維度(rv1[0]) and 核維度(rv2[0])):
                return '相對運動句：相向雙速維度不相容'
            相狀.setdefault('相向分', {})['v1基'] = rv1[1]
            相狀['相向分']['v2基'] = rv2[1]
            if '距基' in 相狀['相向分']:
                相狀['相向'] = {'距基': 相狀['相向分']['距基'], 'v1基': rv1[1], 'v2基': rv2[1]}
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '單句追及':
            前名, 後名 = (m.group(1).strip().lower(), m.group(6).strip().lower())
            dv, du = (_轉非負數(m.group(2)), _規距(m.group(3), 規))
            v1v, su1 = (_轉正數(m.group(4)), _規速(m.group(5), 規))
            v2v, su2 = (_轉正數(m.group(7)), _規速(m.group(8), 規))
            if dv is None or not (du and v1v and su1 and v2v and su2):
                return '相對運動句：單句追及無效'
            dg, d換 = _登或找相對格(簿, 相狀, i, m.start(2), m.group(2), dv, '相對距離')
            v1g, _ = _登或找相對格(簿, 相狀, i, m.start(4), m.group(4), v1v, '相對速率')
            v2g, _ = _登或找相對格(簿, 相狀, i, m.start(7), m.group(7), v2v, '相對速率')
            rd = _轉距基(簿, t, 號, dg, du, d換, 規)
            rv1 = _轉速基(簿, t, 號, v1g, su1, 規)
            rv2 = _轉速基(簿, t, 號, v2g, su2, 規)
            if not (rd and rv1 and rv2) or not (核維度(rd[0]) and 核維度(rv1[0]) and 核維度(rv2[0])):
                return '相對運動句：單句追及維度不相容'
            相狀['初距'] = {'前': 前名, '後': 後名, '距基': rd[1]}
            相狀['主體速'][前名] = rv1[1]
            相狀['主體速'][後名] = rv2[1]
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '追及前句':
            前名 = m.group(1).strip().lower()
            dv, du = (_轉非負數(m.group(2)), _規距(m.group(3), 規))
            v1v, su1 = (_轉正數(m.group(4)), _規速(m.group(5), 規))
            if dv is None or not (du and v1v and su1):
                return '相對運動句：追及前句無效'
            dg, d換 = _登或找相對格(簿, 相狀, i, m.start(2), m.group(2), dv, '相對距離')
            v1g, _ = _登或找相對格(簿, 相狀, i, m.start(4), m.group(4), v1v, '相對速率')
            rd = _轉距基(簿, t, 號, dg, du, d換, 規)
            rv1 = _轉速基(簿, t, 號, v1g, su1, 規)
            if not (rd and rv1) or not (核維度(rd[0]) and 核維度(rv1[0])):
                return '相對運動句：追及前句維度不相容'
            相狀['主體速'][前名] = rv1[1]
            相狀['前追待配'] = {'前': 前名, '距基': rd[1]}
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '追及後句':
            if '前追待配' not in 相狀:
                continue
            後名 = m.group(1).strip().lower()
            v2v, su2 = (_轉正數(m.group(2)), _規速(m.group(3), 規))
            if not (v2v and su2):
                return '相對運動句：追及後句無效'
            v2g, _ = _登或找相對格(簿, 相狀, i, m.start(2), m.group(2), v2v, '相對速率')
            rv2 = _轉速基(簿, t, 號, v2g, su2, 規)
            if not rv2 or not 核維度(rv2[0]):
                return '相對運動句：追及後句維度不相容'
            相狀['主體速'][後名] = rv2[1]
            相狀['初距'] = {'前': 相狀['前追待配']['前'], '後': 後名, '距基': 相狀['前追待配']['距基']}
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '相距追及距':
            前名, 後名 = (m.group(1).strip().lower(), m.group(4).strip().lower())
            dv, du = (_轉正數(m.group(2)), _規距(m.group(3), 規))
            if not (dv and du):
                return '相對運動句：追及距無效'
            dg, d換 = _登或找相對格(簿, 相狀, i, m.start(2), m.group(2), dv, '相對距離')
            rd = _轉距基(簿, t, 號, dg, du, d換, 規)
            if not rd or not 核維度(rd[0]):
                return '相對運動句：追及距維度不相容'
            相狀['初距'] = {'前': 前名, '後': 後名, '距基': rd[1]}
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '雙者同向速':
            n1, n2 = (m.group(1).strip().lower(), m.group(4).strip().lower())
            v1v, v2v = (_轉正數(m.group(2)), _轉正數(m.group(5)))
            su1, su2 = (_規速(m.group(3), 規), _規速(m.group(6), 規))
            if not (v1v and v2v and su1 and su2):
                return '相對運動句：雙者速率無效'
            v1g, _ = _登或找相對格(簿, 相狀, i, m.start(2), m.group(2), v1v, '相對速率')
            v2g, _ = _登或找相對格(簿, 相狀, i, m.start(5), m.group(5), v2v, '相對速率')
            rv1 = _轉速基(簿, t, 號, v1g, su1, 規)
            rv2 = _轉速基(簿, t, 號, v2g, su2, 規)
            if not (rv1 and rv2) or not (核維度(rv1[0]) and 核維度(rv2[0])):
                return '相對運動句：雙者速率維度不相容'
            相狀['主體速'][n1] = rv1[1]
            相狀['主體速'][n2] = rv2[1]
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '先出發速':
            n1 = m.group(1).strip().lower()
            v1v, su1 = (_轉正數(m.group(2)), _規速(m.group(3), 規))
            if not (v1v and su1):
                return '相對運動句：先出發速率無效'
            v1g, _ = _登或找相對格(簿, 相狀, i, m.start(2), m.group(2), v1v, '相對速率')
            rv1 = _轉速基(簿, t, 號, v1g, su1, 規)
            if not rv1 or not 核維度(rv1[0]):
                return '相對運動句：先出發維度不相容'
            相狀['主體速'][n1] = rv1[1]
            相狀['先出發主'] = n1
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '後出發追趕':
            tv, tu = (_轉正數(m.group(1)), _規時(m.group(2), 規))
            n2 = m.group(3).strip().lower()
            v2v, su2 = (_轉正數(m.group(4)), _規速(m.group(5), 規))
            if not (tv and tu and v2v and su2):
                return '相對運動句：後出發追趕無效'
            tg, _ = _登或找相對格(簿, 相狀, i, m.start(1), m.group(1), tv, '相對時間')
            v2g, _ = _登或找相對格(簿, 相狀, i, m.start(4), m.group(4), v2v, '相對速率')
            t基 = _轉時基(簿, t, 號, tg, tu, 規)
            rv2 = _轉速基(簿, t, 號, v2g, su2, 規)
            if not (t基 and rv2) or not 核維度(rv2[0]):
                return '相對運動句：後出發維度不相容'
            相狀['主體速'][n2] = rv2[1]
            相狀['先出發時'] = {'後': n2, '時基': t基}
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '靜水與水流':
            vbv, vcv = (_轉正數(m.group(1)), _轉正數(m.group(3)))
            sub, suc = (_規速(m.group(2), 規), _規速(m.group(4), 規))
            if not (vbv and vcv and sub and suc):
                return '相對運動句：靜水或水流速率無效'
            vbg, _ = _登或找相對格(簿, 相狀, i, m.start(1), m.group(1), vbv, '相對速率')
            vcg, _ = _登或找相對格(簿, 相狀, i, m.start(3), m.group(3), vcv, '相對速率')
            rvb = _轉速基(簿, t, 號, vbg, sub, 規)
            rvc = _轉速基(簿, t, 號, vcg, suc, 規)
            if not (rvb and rvc) or not (核維度(rvb[0]) and 核維度(rvc[0])):
                return '相對運動句：靜水與水流維度不相容'
            相狀['靜水'] = {'船基': rvb[1], '水基': rvc[1]}
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '靜水船速':
            vbv, sub = (_轉正數(m.group(1)), _規速(m.group(2), 規))
            if not (vbv and sub):
                return '相對運動句：靜水船速無效'
            vbg, _ = _登或找相對格(簿, 相狀, i, m.start(1), m.group(1), vbv, '相對速率')
            rvb = _轉速基(簿, t, 號, vbg, sub, 規)
            if not rvb or not 核維度(rvb[0]):
                return '相對運動句：靜水船速維度不相容'
            相狀['靜水'] = dict(相狀['靜水'] or {}, 船基=rvb[1])
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
        if 型 == '水流風速':
            vcv, suc = (_轉正數(m.group(1)), _規速(m.group(2), 規))
            if not (vcv and suc):
                return '相對運動句：水流風速無效'
            vcg, _ = _登或找相對格(簿, 相狀, i, m.start(1), m.group(1), vcv, '相對速率')
            rvc = _轉速基(簿, t, 號, vcg, suc, 規)
            if not rvc or not 核維度(rvc[0]):
                return '相對運動句：水流風速維度不相容'
            相狀['靜水'] = dict(相狀['靜水'] or {}, 水基=rvc[1])
            if i >= 0:
                相狀['已讀句'].add(i)
            return None
    return '相對運動句：非相對運動句型'

def _解相對問(讀者: Any, 問句: str, 規: Dict[str, Any]) -> Optional[str]:
    q清 = 問句.strip()
    問型 = ''
    m = None
    for 型, 式 in 規['相對問殼們']:
        mm = 式.match(q清)
        if mm:
            問型, m = (型, mm)
            break
    if not 問型 or m is None:
        return '相對運動問：非相對運動問句'
    句們 = getattr(讀者, '句們', []) or []
    相狀 = _取相對狀態(讀者)
    for idx, 句 in enumerate(句們[:-1]):
        if idx not in 相狀['已讀句']:
            _讀相對句(讀者, idx, 句, 規)
    未接 = getattr(讀者, '未接', None)
    if isinstance(未接, set):
        未接.difference_update(相狀['已收格'])
        if len(句們) >= 2 and len(相狀['已讀句']) == len(句們) - 1:
            未接.clear()
    簿 = 讀者.簿
    t = 讀者.t
    號 = 相狀['數號']

    def 轉輸出時(時基: str, 目標時單: str) -> Optional[str]:
        倍 = 規['時換表'].get(目標時單)
        if 倍 is None:
            return None
        if 倍 == 1:
            return 時基
        倍格 = _常數格(簿, 倍)
        答 = _補量(簿)
        _加倍(簿, t, 號, 時基, 答, 倍格)
        return 答
    if 問型 == '相遇問':
        if not 相狀['相向']:
            return '相對運動問：缺少相向條件'
        tu = _規時(m.group(1) or m.group(2), 規)
        if not tu:
            return '相對運動問：目標時間單位無效'
        合速 = _補量(簿)
        _加總(簿, t, 合速, [相狀['相向']['v1基'], 相狀['相向']['v2基']])
        時基 = _補量(簿)
        _加倍(簿, t, 號, 相狀['相向']['距基'], 合速, 時基)
        答 = 轉輸出時(時基, tu)
        if not 答:
            return '相對運動問：目標時間單位無效'
        簿.問 = 答
        return None
    if 問型 == '追及問':
        tu = _規時(m.group(1) or m.group(4), 規)
        追者 = (m.group(2) or m.group(5) or '').strip().lower()
        if not tu or 追者 not in 相狀['主體速']:
            return '相對運動問：缺少追及者速率或時間單位'
        v追 = 相狀['主體速'][追者]
        初距基 = None
        被追 = None
        if 相狀['初距'] and 相狀['初距']['後'] == 追者:
            被追 = 相狀['初距']['前']
            初距基 = 相狀['初距']['距基']
        elif 相狀['先出發時'] and 相狀['先出發時']['後'] == 追者 and 相狀.get('先出發主'):
            被追 = 相狀['先出發主']
            if 被追 in 相狀['主體速']:
                初距基 = _補量(簿)
                _加倍(簿, t, 號, 初距基, 相狀['主體速'][被追], 相狀['先出發時']['時基'])
        if not 被追 or 被追 not in 相狀['主體速'] or (not 初距基):
            return '相對運動問：缺少被追者或初始差條件'
        v慢 = 相狀['主體速'][被追]
        v差 = _補量(簿)
        _加總(簿, t, v追, [v慢, v差])
        時基 = _補量(簿)
        _加倍(簿, t, 號, 初距基, v差, 時基)
        答 = 轉輸出時(時基, tu)
        if not 答:
            return '相對運動問：目標時間單位無效'
        簿.問 = 答
        return None
    if 問型 == '順逆流問':
        if not 相狀['靜水'] or '船基' not in 相狀['靜水'] or '水基' not in 相狀['靜水']:
            return '相對運動問：缺少靜水與水流條件'
        tu = _規時(m.group(1), 規)
        dv = _轉正數(m.group(2))
        du = _規距(m.group(3), 規)
        方向詞 = ' '.join(m.group(4).lower().split())
        if not (tu and dv and du):
            return '相對運動問：順逆流距離或單位無效'
        dg, d換 = _登或找相對格(簿, 相狀, None, m.start(2), m.group(2), dv, '相對距離')
        rd = _轉距基(簿, t, 號, dg, du, d換, 規)
        if not rd or (相狀['維度'] and rd[0] != 相狀['維度']):
            return '相對運動問：順逆流距離維度不相容'
        v船, v水 = (相狀['靜水']['船基'], 相狀['靜水']['水基'])
        合速 = _補量(簿)
        if 方向詞 in 規['順流詞']:
            _加總(簿, t, 合速, [v船, v水])
        elif 方向詞 in 規['逆流詞']:
            _加總(簿, t, v船, [合速, v水])
        else:
            return '相對運動問：未知順逆方向'
        時基 = _補量(簿)
        _加倍(簿, t, 號, rd[1], 合速, 時基)
        答 = 轉輸出時(時基, tu)
        if not 答:
            return '相對運動問：目標時間單位無效'
        簿.問 = 答
        return None
    return '相對運動問：非相對運動問句'

def 平均速度句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '平均速度句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '平均速度句：含模糊量詞'
    句列 = [句.strip() for 句 in re.split('(?<=[.?!])\\s+', 原文) if 句.strip()]
    if any((式.match(句) for 句 in 句列 for _, 式 in 規['相對問殼們'])):
        return _讀相對句(讀者, i, s, 規)
    if not any((式.search(句) for 句 in 句列 for _, 式 in 規['問殼們'])):
        return '平均速度句：非平均速度題'
    解析 = _解析句段(s, 規)
    if 解析 is None:
        return '平均速度句：非行程段句型'
    _, 段們 = 解析
    簿 = 讀者.簿
    狀態 = getattr(讀者, '平均速度', None)
    if 狀態 is None:
        數號 = 簿.物號('數')
        簿.物註[數號] = '可分'
        狀態 = {'數號': 數號, '距單位': None, '時單位': None, '距格們': [], '時格們': [], '來源': '插槽'}
    數號 = 狀態['數號']
    for 段 in 段們:
        if 段['型'] == '距時':
            dv = _轉正數(段['d'])
            tv = _轉正數(段['t'])
            du, tu = (段['距單'], 段['時單'])
            if dv is None or tv is None or (not du) or (not tu):
                return '平均速度句：數值或單位無效'
            if 狀態['距單位'] and 狀態['距單位'] != du:
                return '平均速度句：距離單位不一致'
            if 狀態['時單位'] and 狀態['時單位'] != tu:
                return '平均速度句：時間單位不一致'
            狀態['距單位'] = du
            狀態['時單位'] = tu
            d格 = _登數格(簿, i, 段['d位'], 段['d'], dv, '均速距離')
            t格 = _登數格(簿, i, 段['t位'], 段['t'], tv, '均速時間')
            狀態['距格們'].append(d格)
            狀態['時格們'].append(t格)
        elif 段['型'] == '距速':
            dv = _轉正數(段['d'])
            vv = _轉正數(段['v'])
            du, vdu, vtu = (段['距單'], 段['速距單'], 段['速時單'])
            if dv is None or vv is None or (not du) or (du != vdu):
                return '平均速度句：距離與速率單位不一致'
            if 狀態['距單位'] and 狀態['距單位'] != du:
                return '平均速度句：距離單位不一致'
            if 狀態['時單位'] and 狀態['時單位'] != vtu:
                return '平均速度句：時間單位不一致'
            狀態['距單位'] = du
            狀態['時單位'] = vtu
            d格 = _登數格(簿, i, 段['d位'], 段['d'], dv, '均速距離')
            v格 = _登數格(簿, i, 段['v位'], 段['v'], vv, '均速速率')
            t格 = _補量(簿)
            編 = f'S0.{len(簿.事實) + 1}'
            簿.事實.append(('比較', 編, 讀者.t, d格, v格, 數號, '倍', t格))
            狀態['距格們'].append(d格)
            狀態['時格們'].append(t格)
        elif 段['型'] == '時速':
            vv = _轉正數(段['v'])
            tv = _轉正數(段['t'])
            vdu, vtu, tu = (段['速距單'], 段['速時單'], 段['時單'])
            if vv is None or tv is None or (not tu) or (tu != vtu):
                return '平均速度句：時間與速率單位不一致'
            if 狀態['距單位'] and 狀態['距單位'] != vdu:
                return '平均速度句：距離單位不一致'
            if 狀態['時單位'] and 狀態['時單位'] != tu:
                return '平均速度句：時間單位不一致'
            狀態['距單位'] = vdu
            狀態['時單位'] = tu
            v格 = _登數格(簿, i, 段['v位'], 段['v'], vv, '均速速率')
            t格 = _登數格(簿, i, 段['t位'], 段['t'], tv, '均速時間')
            d格 = _補量(簿)
            編 = f'S0.{len(簿.事實) + 1}'
            簿.事實.append(('比較', 編, 讀者.t, d格, v格, 數號, '倍', t格))
            狀態['距格們'].append(d格)
            狀態['時格們'].append(t格)
    讀者.平均速度 = 狀態
    return None

def _從主線已登數格補行程(讀者: Any, 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    原文 = getattr(讀者, '原文', '') or ''
    if not 原文 or (規['模糊式'] and 規['模糊式'].search(原文)):
        return None
    簿 = 讀者.簿
    未接 = getattr(讀者, '未接', None)
    已用: set = set()
    數號 = 簿.物號('數')
    簿.物註[數號] = '可分'
    狀態: Dict[str, Any] = {'數號': 數號, '距單位': None, '時單位': None, '距格們': [], '時格們': [], '來源': '主線'}
    句們 = [j.strip() for j in re.split('(?<=[.?!])\\s+', 原文) if j.strip()]
    for 句 in 句們:
        if any((式.match(句) for _, 式 in 規['問殼們'])):
            continue
        解析 = _解析句段(句, 規)
        if 解析 is None:
            if 規['數值式'] and 規['數值式'].search(句):
                return None
            continue
        _, 段們 = 解析
        for 段 in 段們:
            if 段['型'] != '距時':
                return None
            dv = _轉正數(段['d'])
            tv = _轉正數(段['t'])
            du, tu = (段['距單'], 段['時單'])
            if dv is None or tv is None or (not du) or (not tu):
                return None
            if 狀態['距單位'] and 狀態['距單位'] != du:
                return None
            if 狀態['時單位'] and 狀態['時單位'] != tu:
                return None
            狀態['距單位'] = du
            狀態['時單位'] = tu
            d格 = _找已登格(簿, dv, 已用)
            if not d格:
                return None
            已用.add(d格)
            t格 = _找已登格(簿, tv, 已用)
            if not t格:
                return None
            已用.add(t格)
            if isinstance(未接, set):
                未接.discard(d格)
                未接.discard(t格)
            狀態['距格們'].append(d格)
            狀態['時格們'].append(t格)
    if len(狀態['距格們']) < 2:
        return None
    for k, c in 簿.數格.items():
        if k[0] >= 0 and c.get('格') and (c['格'] not in 已用):
            return None
    讀者.平均速度 = 狀態
    return 狀態

def _通報未用數格(讀者: Any, 簿: Any, 檢查函式: Any, 模組名: str) -> None:
    通報 = getattr(簿, '通報', None)
    if not isinstance(通報, list):
        通報 = []
        簿.通報 = 通報
    讀者報 = getattr(讀者, '未用數格通報', None)
    if not isinstance(讀者報, list):
        讀者報 = []
        讀者.未用數格通報 = 讀者報
    未接 = getattr(讀者, '未接', None)
    for k, c in 簿.數格.items():
        if k[0] < 0 or 檢查函式(k, c):
            continue
        格 = c.get('格')
        文 = c.get('文') or str(c.get('值', ''))
        訊 = f"【未用數格通報】{模組名}：第 {k[0] + 1} 句數字 {文}（角色：{c.get('角色') or '未分類'}）未參與計算，已通報略過"
        if 訊 not in 通報:
            通報.append(訊)
        if 訊 not in 讀者報:
            讀者報.append(訊)
        if isinstance(未接, set) and 格:
            未接.discard(格)
            for f in list(簿.事實):
                if isinstance(f, tuple) and len(f) >= 5 and (f[0] == '率') and (f[3] == 格 or f[4] == 格):
                    未接.discard(f[3])
                    未接.discard(f[4])

def 平均速度問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '平均速度問：空問句'
    if any((式.match(問句.strip()) for _, 式 in 規['相對問殼們'])):
        原文 = getattr(讀者, '原文', '') or ''
        if 規['模糊式'] and 規['模糊式'].search(原文):
            return '平均速度問：含模糊量詞'
        return _解相對問(讀者, 問句, 規)
    命中問型 = ''
    for 型, 式 in 規['問殼們']:
        if 式.match(問句.strip()):
            命中問型 = 型
            break
    if not 命中問型:
        return '平均速度問：非平均速度問句'
    原文 = getattr(讀者, '原文', '') or ''
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '平均速度問：含模糊量詞'
    狀態 = getattr(讀者, '平均速度', None)
    if 狀態 is None:
        狀態 = _從主線已登數格補行程(讀者, 規)
    if 狀態 is None:
        return '平均速度問：無平均速度狀態'
    簿 = 讀者.簿
    if 狀態.get('來源') == '插槽':
        允許角色 = {'均速距離', '均速時間', '均速速率'}
        _通報未用數格(讀者, 簿, lambda k, c: c.get('角色') in 允許角色, '平均速度問')
    if 命中問型 == '求路程問':
        if len(狀態['距格們']) != 1:
            return '平均速度問：求路程行程段不為一段'
        數號 = 狀態['數號']
        答名 = _補量(簿)
        一格 = _補量(簿, Fraction(1))
        編 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('比較', 編, 讀者.t, 狀態['距格們'][0], 答名, 數號, '倍', 一格))
        簿.問 = 答名
        return None
    if len(狀態['距格們']) < 2 or len(狀態['距格們']) != len(狀態['時格們']):
        return '平均速度問：行程段不足兩段'
    數號 = 狀態['數號']
    總距 = _鏈加總(簿, 讀者, 狀態['距格們'], 數號)
    總時 = _鏈加總(簿, 讀者, 狀態['時格們'], 數號)
    答名 = _補量(簿)
    編 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 編, 讀者.t, 總距, 答名, 數號, '倍', 總時))
    簿.問 = 答名
    return None
