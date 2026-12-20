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
    p = _找檔案('多品詞數實購延伸_主線插槽.jsonl')
    規: Dict[str, Any] = {'模糊式': None, '不規則': {}, '詞數對照': {}, '男代詞': set(), '女代詞': set(), '男名': set(), '女名': set(), '單代詞': set(), '複代詞': set(), '付詞': set(), '買動詞': set(), '模糊量字': set(), '容器量詞': set(), '並價切': None, '並買切': None, '單價子式': None, '主句們': [], '項式們': [], '問殼們': []}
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
            elif 組 == '詞數對照':
                規['詞數對照'] = {k.lower(): Fraction(str(v)) for k, v in (項.get('對照') or {}).items()}
            elif 組 in ('男代詞', '女代詞', '男名', '女名', '單代詞', '複代詞', '付詞', '買動詞', '模糊量字', '容器量詞'):
                規[組] = {x.lower() for x in 項.get('表') or []}
            elif 組 == '切句式':
                規[項['型']] = re.compile(項['正則'])
            elif 組 == '單價子式':
                規['單價子式'] = re.compile(項['正則'])
            elif 組 == '主句':
                規['主句們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '項式':
                規['項式們'].append((項['型'], re.compile(項['正則'])))
            elif 組 == '問殼':
                規['問殼們'].append((項['型'], re.compile(項['正則'])))
    _快取規則 = 規
    return 規

def _幹(w: str, 規: Dict[str, Any]) -> str:
    w = ' '.join((w or '').strip().lower().split())
    if w in 規['不規則']:
        return 規['不規則'][w]
    if ' ' in w:
        部 = w.split(' ')
        部[-1] = _幹(部[-1], 規)
        return ' '.join(部)
    if len(w) > 3 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 3 and (w.endswith('ches') or w.endswith('shes') or w.endswith('xes') or w.endswith('ses')):
        return w[:-2]
    if len(w) > 2 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _解數(文: str, 規: Dict[str, Any]) -> Optional[Fraction]:
    s = ' '.join((文 or '').strip().lower().split())
    if s in 規['詞數對照']:
        return 規['詞數對照'][s]
    if re.fullmatch('\\d+', s):
        return Fraction(s)
    return None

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
    while (i, 位) in 簿.數格:
        位 += 1
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    簿.數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}
    已用格.add(名)
    return 名

def _新常數(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _新未知(簿: Any) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = None
    return 名

def _建空狀態() -> Dict[str, Any]:
    return {'單價': {}, '品序': [], '買帳': {}, '想買': {}, '持有': {}, '帶錢': {}, '付鈔': {}, '找零': {}, '壞帳人': set(), '性別衝突': False, '最近人': '', '已讀句序': set(), '已用格': set()}

def _取狀態(讀者: Any) -> Dict[str, Any]:
    st = getattr(讀者, '實購延伸', None)
    if st is None:
        st = _建空狀態()
        讀者.實購延伸 = st
    return st

def _定人(原主: str, st: Dict[str, Any], 規: Dict[str, Any]) -> Optional[str]:
    k = ' '.join((原主 or '').strip().lower().split())
    if k in 規['單代詞']:
        近 = st['最近人']
        if not 近:
            return None
        if k in 規['男代詞'] and 近 in 規['女名']:
            st['性別衝突'] = True
            return None
        if k in 規['女代詞'] and 近 in 規['男名']:
            st['性別衝突'] = True
            return None
        return 近
    st['最近人'] = k
    return k

def _解品項列(簿: Any, i: int, 短語: str, st: Dict[str, Any], 規: Dict[str, Any], 符號: int=1) -> Tuple[List[Tuple[str, str, int]], bool]:
    結果: List[Tuple[str, str, int]] = []
    異 = False
    段們 = 規['並買切'].split(短語.strip()) if 規['並買切'] else [短語.strip()]
    pos_cursor = 0
    for 段 in 段們:
        seg = 段.strip()
        if not seg:
            continue
        配 = False
        for 型, 式 in 規['項式們']:
            m = 式.match(seg)
            if not m:
                continue
            配 = True
            if 型 == '兩者':
                if len(st['品序']) < 2:
                    異 = True
                else:
                    for w in st['品序'][:2]:
                        結果.append((w, _新常數(簿, Fraction(1)), 符號))
            elif 型 == '再一':
                w = _幹(m.group(1), 規)
                if w not in st['單價']:
                    異 = True
                else:
                    結果.append((w, _新常數(簿, Fraction(1)), 符號))
            elif 型 == '各幾':
                nv = _解數(m.group(1), 規)
                if nv is None or not st['品序']:
                    異 = True
                else:
                    for w in st['品序']:
                        結果.append((w, _新常數(簿, nv), 符號))
            elif 型 == '半之':
                異 = True
            elif 型 == '半打':
                nv = _解數(m.group(1), 規)
                w = _幹(m.group(2), 規)
                if nv is None or w not in st['單價']:
                    異 = True
                else:
                    結果.append((w, _新常數(簿, nv), 符號))
            elif 型 == '容器裝':
                異 = True
            elif 型 == '量物':
                qraw = m.group(1).strip().lower()
                w = _幹(m.group(2), 規)
                if qraw in 規['模糊量字']:
                    異 = True
                else:
                    nv = _解數(qraw, 規)
                    if nv is None or w not in st['單價']:
                        異 = True
                    else:
                        g = _登數格(簿, i, pos_cursor, qraw, nv, '購量', st['已用格']) if re.fullmatch('\\d+', qraw) else _新常數(簿, nv)
                        pos_cursor += 10
                        結果.append((w, g, 符號))
            break
        if not 配:
            異 = True
    return (結果, 異)

def _預掃前句(讀者: Any, 當前序: int, 規: Dict[str, Any]) -> None:
    st = _取狀態(讀者)
    句們 = getattr(讀者, '句們', None) or []
    for k in range(當前序):
        if k not in st['已讀句序'] and k < len(句們):
            _讀一敘述(讀者, k, 句們[k], 規, 僅同步=True)

def _讀一敘述(讀者: Any, i: int, s: str, 規: Dict[str, Any], 僅同步: bool=False) -> bool:
    st = _取狀態(讀者)
    if i in st['已讀句序']:
        return True
    t = (s or '').strip()
    if not t:
        return False
    簿 = 讀者.簿
    if 規['並價切'] and 規['單價子式']:
        段們 = [x.strip() for x in 規['並價切'].split(t.rstrip('.')) if x.strip()]
        if 段們 and all((規['單價子式'].match(x) for x in 段們)):
            游標 = 0
            for x in 段們:
                m = 規['單價子式'].match(x)
                w = _幹(m.group(1), 規)
                p = m.group(2)
                找位 = t.find(p, 游標)
                位 = 找位 if 找位 >= 0 else 游標
                游標 = 位 + len(p)
                g = _登數格(簿, i, 位, p, Fraction(p), '單價', st['已用格'])
                st['單價'][w] = g
                if w not in st['品序']:
                    st['品序'].append(w)
            st['已讀句序'].add(i)
            return True
    if not 僅同步 and (not st['單價']):
        _預掃前句(讀者, i, 規)
    for 型, 式 in 規['主句們']:
        m = 式.match(t)
        if not m:
            continue
        if 型 != '帶錢' and 型 != '原有物' and (not st['單價']):
            return False
        if 型 == '帶錢':
            人 = _定人(m.group(1), st, 規)
            if not 人:
                return False
            g = _登數格(簿, i, m.start(2), m.group(2), Fraction(m.group(2)), '帶錢', st['已用格'])
            st['帶錢'][人] = g
            st['已讀句序'].add(i)
            return True
        if 型 == '原有物':
            if not st['單價']:
                return False
            人 = _定人(m.group(1), st, 規)
            if not 人:
                return False
            g = _登數格(簿, i, m.start(2), m.group(2), Fraction(m.group(2)), '原有物', st['已用格'])
            w = _幹(m.group(3), 規)
            st['持有'].setdefault(人, []).append((w, g))
            st['已讀句序'].add(i)
            return True
        if 型 == '想買但買':
            人 = _定人(m.group(1), st, 規)
            if not 人:
                return False
            項們, 異 = _解品項列(簿, i, m.group(2), st, 規, 1)
            if 異:
                st['壞帳人'].add(人)
                return False
            st['買帳'].setdefault(人, []).extend(項們)
            st['已讀句序'].add(i)
            return True
        if 型 == '想買':
            人 = _定人(m.group(1), st, 規)
            if not 人:
                return False
            項們, 異 = _解品項列(簿, i, m.group(2), st, 規, 1)
            if 異:
                st['壞帳人'].add(人)
                return False
            st['想買'].setdefault(人, []).extend([(w, g) for w, g, _ in 項們])
            st['已讀句序'].add(i)
            return True
        if 型 == '買且找零':
            人 = _定人(m.group(1), st, 規)
            if not 人:
                return False
            項們, 異 = _解品項列(簿, i, m.group(2), st, 規, 1)
            if 異:
                st['壞帳人'].add(人)
                return False
            st['買帳'].setdefault(人, []).extend(項們)
            cg = _登數格(簿, i, m.start(3), m.group(3), Fraction(m.group(3)), '找零', st['已用格'])
            st['找零'][人] = cg
            st['已讀句序'].add(i)
            return True
        if 型 == '被動買':
            人 = _定人(m.group(2), st, 規)
            if not 人:
                return False
            項們, 異 = _解品項列(簿, i, m.group(1), st, 規, 1)
            if 異:
                st['壞帳人'].add(人)
                return False
            st['買帳'].setdefault(人, []).extend(項們)
            st['已讀句序'].add(i)
            return True
        if 型 == '買句':
            人 = _定人(m.group(1), st, 規)
            if not 人:
                return False
            項們, 異 = _解品項列(簿, i, m.group(2), st, 規, 1)
            if 異:
                st['壞帳人'].add(人)
                return False
            st['買帳'].setdefault(人, []).extend(項們)
            st['已讀句序'].add(i)
            return True
        if 型 == '退貨':
            人 = _定人(m.group(1), st, 規)
            if not 人:
                return False
            項們, 異 = _解品項列(簿, i, m.group(2), st, 規, -1)
            if 異:
                st['壞帳人'].add(人)
                return False
            st['買帳'].setdefault(人, []).extend(項們)
            st['已讀句序'].add(i)
            return True
        if 型 == '轉送':
            w = _幹(m.group(3) or m.group(5) or '', 規)
            if w not in st['單價']:
                return False
            st['已讀句序'].add(i)
            return True
        if 型 == '付鈔':
            人 = _定人(m.group(1), st, 規)
            if not 人:
                return False
            g = _登數格(簿, i, m.start(2), m.group(2), Fraction(m.group(2)), '付鈔', st['已用格'])
            st['付鈔'][人] = g
            st['已讀句序'].add(i)
            return True
        if 型 == '找零':
            人 = _定人(m.group(1), st, 規)
            if not 人:
                return False
            g = _登數格(簿, i, m.start(2), m.group(2), Fraction(m.group(2)), '找零', st['已用格'])
            st['找零'][人] = g
            st['已讀句序'].add(i)
            return True
    return False

def 多品詞數實購句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載入規則()
    if not s or not isinstance(s, str):
        return '多品實購句：空句'
    原文 = getattr(讀者, '原文', '') or s
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '多品實購句：含模糊量詞'
    if _讀一敘述(讀者, i, s, 規):
        讀者.簿.事實.clear()
        return None
    return '多品實購句：非實購句型'

def 多品詞數實購問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載入規則()
    if not 問句 or not isinstance(問句, str):
        return '多品實購問：空問句'
    原文 = getattr(讀者, '原文', '') or 問句
    if 規['模糊式'] and 規['模糊式'].search(原文):
        return '多品實購問：含模糊量詞'
    問型, 命中 = ('', None)
    for 型, 式 in 規['問殼們']:
        m = 式.match(問句.strip())
        if m:
            問型, 命中 = (型, m)
            break
    if 命中 is None:
        return '多品實購問：非實購問句'
    前句們 = (getattr(讀者, '句們', None) or [])[:-1]
    if not 前句們:
        return '多品實購問：缺少前置敘述'
    讀者.實購延伸 = _建空狀態()
    for idx, s in enumerate(前句們):
        if not _讀一敘述(讀者, idx, s, 規, 僅同步=True):
            if re.search('\\d', s or ''):
                return '多品實購問：有未處理含數句，不猜'
    st = _取狀態(讀者)
    if not st['單價'] or st['性別衝突']:
        return '多品實購問：無單價表或性別衝突'
    簿 = 讀者.簿

    def _備簿() -> str:
        簿.事實.clear()
        讀者.t = 0
        if isinstance(getattr(讀者, '未接', None), set):
            讀者.未接.clear()
        物號 = 簿.物號('數')
        簿.物註[物號] = '可分'
        return 物號

    def _解問人(原問主: str) -> List[str]:
        k = ' '.join((原問主 or '').strip().lower().split())
        if k in 規['複代詞']:
            return list(dict.fromkeys(list(st['買帳'].keys()) + list(st['想買'].keys())))
        if k in 規['單代詞']:
            近 = st['最近人']
            if not 近:
                return []
            if k in 規['男代詞'] and 近 in 規['女名']:
                return []
            if k in 規['女代詞'] and 近 in 規['男名']:
                return []
            return [近]
        return [k]

    def _建花費格(人列: List[str], 物號: str, 限品: Optional[str]=None) -> Optional[str]:
        正項: List[str] = []
        負項: List[str] = []
        for 人 in 人列:
            if 人 in st['壞帳人']:
                return None
            明細 = st['買帳'].get(人)
            if not 明細 and 人 in st['想買']:
                明細 = [(w, g, 1) for w, g in st['想買'][人]]
            if not 明細:
                return None
            for w, qg, sgn in 明細:
                if 限品 is not None and w != 限品:
                    continue
                pg = st['單價'].get(w)
                if not pg:
                    return None
                額 = _新未知(簿)
                讀者.t += 1
                簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 額, pg, 物號, '倍', qg))
                if sgn > 0:
                    正項.append(額)
                else:
                    負項.append(額)
        if not 正項:
            return None
        if len(正項) == 1:
            總正 = 正項[0]
        else:
            總正 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總正, 正項))
        if not 負項:
            return 總正
        淨額 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總正, [淨額] + 負項))
        return 淨額
    if 問型 == '問單價':
        w = _幹(命中.group(1), 規)
        if w not in st['單價']:
            return '多品實購問：缺該品單價'
        _備簿()
        簿.問 = st['單價'][w]
        return None
    if 問型 == '問價差':
        w1, w2 = (_幹(命中.group(1), 規), _幹(命中.group(2), 規))
        if w1 not in st['單價'] or w2 not in st['單價']:
            return '多品實購問：缺比較品單價'
        _備簿()
        差格 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, st['單價'][w1], [st['單價'][w2], 差格]))
        簿.問 = 差格
        return None
    if 問型 == '問假設價':
        項們, 異 = _解品項列(簿, len(前句們), 命中.group(1), st, 規, 1)
        if 異 or not 項們:
            return '多品實購問：假設品項不明'
        物號 = _備簿()
        額們: List[str] = []
        for w, qg, _ in 項們:
            pg = st['單價'][w]
            額 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('比較', f'S0.{len(簿.事實) + 1}', 讀者.t, 額, pg, 物號, '倍', qg))
            額們.append(額)
        if len(額們) == 1:
            簿.問 = 額們[0]
        else:
            總額 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總額, 額們))
            簿.問 = 總額
        return None
    if 問型 == '問單品花費':
        人列 = _解問人(命中.group(1))
        w = _幹(命中.group(2), 規)
        if not 人列:
            return '多品實購問：缺買家'
        物號 = _備簿()
        花 = _建花費格(人列, 物號, 限品=w)
        if not 花:
            return '多品實購問：未購該品或帳異常'
        簿.問 = 花
        return None
    if 問型 == '問花費':
        人列 = _解問人(命中.group(1))
        動 = 命中.group(2).strip().lower()
        if not 人列:
            return '多品實購問：缺買家'
        物號 = _備簿()
        花 = _建花費格(人列, 物號)
        if not 花:
            return '多品實購問：帳異常或無購'
        if 動 in 規['付詞'] and len(人列) == 1 and (人列[0] in st['找零']):
            實付 = _新未知(簿)
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 實付, [花, st['找零'][人列[0]]]))
            簿.問 = 實付
            return None
        簿.問 = 花
        return None
    if 問型 == '問找零':
        人列 = _解問人(命中.group(1))
        if len(人列) != 1 or 人列[0] not in st['付鈔']:
            return '多品實購問：缺付鈔金額'
        物號 = _備簿()
        花 = _建花費格(人列, 物號)
        if not 花:
            return '多品實購問：帳異常或無購'
        零 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, st['付鈔'][人列[0]], [花, 零]))
        簿.問 = 零
        return None
    if 問型 == '問餘錢':
        人列 = _解問人(命中.group(1))
        if len(人列) != 1 or 人列[0] not in st['帶錢']:
            return '多品實購問：缺原有金額'
        物號 = _備簿()
        花 = _建花費格(人列, 物號)
        if not 花:
            return '多品實購問：帳異常或無購'
        餘 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, st['帶錢'][人列[0]], [花, 餘]))
        簿.問 = 餘
        return None
    if 問型 == '問有幾物':
        w = _幹(命中.group(1), 規)
        人列 = _解問人(命中.group(2))
        動 = 命中.group(3).strip().lower()
        if len(人列) != 1 or 人列[0] in st['壞帳人']:
            return '多品實購問：缺人或帳異常'
        人 = 人列[0]
        正數 = [g for ww, g, sgn in st['買帳'].get(人, []) if ww == w and sgn > 0]
        負數 = [g for ww, g, sgn in st['買帳'].get(人, []) if ww == w and sgn < 0]
        if 動 not in 規['買動詞']:
            正數 = [g for ww, g in st['持有'].get(人, []) if ww == w] + 正數
        if not 正數:
            return '多品實購問：無該物購買或持有紀錄'
        _備簿()
        總正 = 正數[0] if len(正數) == 1 else _新未知(簿)
        if len(正數) > 1:
            讀者.t += 1
            簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總正, 正數))
        if not 負數:
            簿.問 = 總正
            return None
        淨數 = _新未知(簿)
        讀者.t += 1
        簿.事實.append(('加總', f'S0.{len(簿.事實) + 1}', 讀者.t, 總正, [淨數] + 負數))
        簿.問 = 淨數
        return None
    return '多品實購問：未支援問型'
