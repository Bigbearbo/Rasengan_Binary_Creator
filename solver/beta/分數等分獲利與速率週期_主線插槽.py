# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional
_規快: Optional[Dict[str, Any]] = None

def _載規() -> Dict[str, Any]:
    global _規快
    if _規快 is not None:
        return _規快
    檔 = Path(__file__).with_suffix(Path(__file__).suffix.replace('py', 'jsonl'))
    規: Dict[str, Any] = {}
    with 檔.open('r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            名 = o['名']
            if '式' in o:
                規[名] = re.compile(o['式'], re.I)
            else:
                規[名] = o['表']
    _規快 = 規
    return 規

def _解數(s: Optional[str], 規: Dict[str, Any]) -> Optional[Fraction]:
    if not s:
        return None
    t = s.strip().lower()
    if t in 規['英語數詞']:
        return Fraction(規['英語數詞'][t])
    try:
        return Fraction(t)
    except Exception:
        return None

def _取原句列(讀者: Any) -> List[str]:
    原文 = getattr(讀者, '原文', '') or ''
    if 原文.strip():
        句列 = [x.strip() for x in re.split('(?<=[.?!])\\s+', 原文.strip()) if x.strip()]
        if 句列:
            return 句列
    return [x.strip() for x in getattr(讀者, '句們', None) or [] if x and x.strip()]

def _登本句數格(簿: Any, i: int, s: str, 規: Dict[str, Any]) -> None:
    數格 = getattr(簿, '數格', None)
    if not isinstance(數格, dict):
        return
    try:
        import 每句出事實 as _M
        項們 = [(x[0], x[1], x[2], x[3]) for x in _M._數們(s)]
    except Exception:
        項們 = [(m.start(), m.end(), Fraction(m.group(0)), m.group(0)) for m in re.finditer('\\d+(?:\\.\\d+)?', s)]
    for 位, 尾, 值, 文 in 項們:
        if any((si == i and sp == 位 for si, sp in 數格)):
            continue
        角色 = '比較倍' if 規['後接倍'].match(s[尾:]) else '分獲速'
        名 = 簿.新量名('q')
        簿.量名[名] = 值
        數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': 角色}

def _常(簿: Any, 值: Fraction) -> str:
    名 = 簿.新量名('q')
    簿.量名[名] = 值
    return 名

def _未(簿: Any) -> str:
    名 = 簿.新量名('x')
    簿.量名[名] = None
    return 名

def _清帳(讀者: Any) -> None:
    簿 = 讀者.簿
    簿.事實.clear()
    簿.行角色.clear()
    for 欄 in ('帳', '各主物', '物格', '現格', '容器', '率表', '人', '主', '物', '人別名', '主別名', '物別名'):
        v = getattr(簿, 欄, None)
        if isinstance(v, (dict, list, set)):
            v.clear()
    if hasattr(讀者, '未接') and isinstance(讀者.未接, set):
        讀者.未接.clear()

def _加和(簿: Any, 總: str, 項們: List[str], 角色: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('加總', 序, 0, 總, 項們))
    簿.行角色[序] = 角色

def _加倍(簿: Any, 數號: str, 左: str, 右: str, 倍格: str, 角色: str) -> None:
    序 = f'S0.{len(簿.事實) + 1}'
    簿.事實.append(('比較', 序, 0, 左, 右, 數號, '倍', 倍格))
    簿.行角色[序] = 角色

def _解析整題(句列: List[str], 規: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if not 句列:
        return None
    全文 = ' '.join(句列)
    問句 = 句列[-1]
    前文 = ' '.join(句列[:-1])
    if 規['通禁詞'].search(全文):
        return None
    if 規['利潤問'].search(問句):
        m = 規['利潤句'].search(前文)
        if m:
            數 = _解數(m.group('數'), 規)
            進 = _解數(m.group('進'), 規)
            賣 = _解數(m.group('賣'), 規)
            if None not in (數, 進, 賣) and 數 > 0 and (賣 >= 進 >= 0):
                return {'型': '買賣獲利', '數': 數, '進': 進, '賣': 賣}
    mq = 規['雙車問'].search(問句)
    if mq:
        ms = 規['雙車速'].search(前文)
        md = 規['雙車距'].search(前文)
        if ms and md:
            速 = _解數(ms.group('速'), 規)
            距2 = _解數(md.group('距2'), 規)
            時 = _解數(md.group('時'), 規)
            問時 = _解數(mq.group('問時1') or mq.group('問時2'), 規)
            if None not in (速, 距2, 時, 問時) and 速 > 0 and (距2 >= 0) and (時 > 0) and (問時 == 時):
                return {'型': '雙車距差', '速': 速, '距2': 距2, '時': 時}
    if 規['分數問'].search(問句):
        mn = 規['等分母'].search(前文)
        ms = 規['等分子'].search(前文)
        if mn and ms:
            分母 = _解數(mn.group('分母'), 規)
            子 = _解數(ms.group('子'), 規)
            母 = _解數(ms.group('母'), 規)
            if None not in (分母, 子, 母) and 分母 > 0 and (母 > 0) and (0 <= 子 <= 母):
                return {'型': '等分取子', '分母': 分母, '子': 子, '母': 母}
    if 規['分數問'].search(問句):
        mn = 規['等分母'].search(前文)
        mk = 規['等分匯'].search(前文)
        if mn and mk:
            分母 = _解數(mn.group('分母'), 規)
            分子 = _解數(mk.group('分子'), 規)
            if None not in (分母, 分子) and 分母 > 0 and (0 < 分子 <= 分母):
                return {'型': '等分匯集', '分母': 分母, '分子': 分子}
    if 規['分數問'].search(問句):
        ma = 規['異分加'].search(前文)
        if ma:
            子1 = _解數(ma.group('子1'), 規)
            母1 = _解數(ma.group('母1'), 規)
            子2 = _解數(ma.group('子2'), 規)
            母2 = _解數(ma.group('母2'), 規)
            if None not in (子1, 母1, 子2, 母2) and 母1 > 0 and (母2 > 0) and (0 < 子1 < 母1) and (0 < 子2 < 母2):
                return {'型': '異分累加', '子1': 子1, '母1': 母1, '子2': 子2, '母2': 母2}
    if 規['雙分剩問'].search(問句) and len(re.findall('\\d+', 全文)) == 5:
        mt = 規['雙分剩總'].search(前文)
        me = 規['雙分剩吃'].search(前文)
        if mt and me:
            總 = _解數(mt.group('總'), 規)
            子1, 母1 = (_解數(me.group('子1'), 規), _解數(me.group('母1'), 規))
            子2, 母2 = (_解數(me.group('子2'), 規), _解數(me.group('母2'), 規))
            if None not in (總, 子1, 母1, 子2, 母2) and 總 > 0 and (母1 > 0) and (母2 > 0) and (0 <= 子1 <= 母1) and (0 <= 子2 <= 母2):
                return {'型': '雙分剩塊', '總': 總, '子1': 子1, '母1': 母1, '子2': 子2, '母2': 母2}
    if 規['金收問'].search(問句) and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 4:
        mo_m = 規['金收原'].search(前文)
        mb_m = 規['金收買A'].search(前文) or 規['金收買B'].search(前文)
        mg_m = 規['金收得'].search(前文)
        if mo_m and mb_m and mg_m:
            起 = _解數(mo_m.group('起'), 規)
            件 = _解數(mb_m.group('件'), 規)
            價 = _解數(mb_m.group('價'), 規)
            收 = _解數(mg_m.group('收1') or mg_m.group('收2') or mg_m.group('收3'), 規)
            if None not in (起, 件, 價, 收) and 起 >= 0 and (件 >= 0) and (價 >= 0) and (收 >= 0):
                return {'型': '金消費收', '起': 起, '件': 件, '價': 價, '收': 收}
    if 規['率時問'].search(問句) and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        ms_t = 規['率時句'].search(前文)
        if ms_t:
            速, 時 = (_解數(ms_t.group('速'), 規), _解數(ms_t.group('時'), 規))
            if None not in (速, 時) and 速 > 0 and (時 > 0):
                return {'型': '率乘時', '速': 速, '時': 時}
    if 規['晨時問'].search(問句) and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        mt_m = 規['晨時句'].search(前文)
        if mt_m:
            起 = _解數(mt_m.group('起'), 規)
            終 = _解數(mt_m.group('終'), 規)
            if None not in (起, 終) and 0 <= 起 <= 12 and (0 <= 終 <= 12):
                return {'型': '時間差', '起': 起, '終': 終}
    if 規['數謎問'].search(問句) and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 3:
        m_p = 規['數謎句'].search(前文)
        if m_p:
            倍 = _解數(m_p.group('倍'), 規)
            減 = _解數(m_p.group('減'), 規)
            果 = _解數(m_p.group('果'), 規)
            if None not in (倍, 減, 果) and 倍 > 0 and (減 >= 0) and (果 >= 0):
                return {'型': '數謎乘減', '倍': 倍, '減': 減, '果': 果}
    return None

def 分獲速句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '分獲速句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 分獲速問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '分獲速問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '買賣獲利':
        單利 = _未(簿)
        答 = _未(簿)
        _加和(簿, _常(簿, 案['賣']), [_常(簿, 案['進']), 單利], '單件毛利 = 售價 - 進價')
        _加倍(簿, 數號, 答, _常(簿, 案['數']), 單利, '總獲利 = 件數 × 單件毛利')
        簿.問 = 答
        return None
    if 型 == '雙車距差':
        距1 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, 距1, _常(簿, 案['速']), _常(簿, 案['時']), '車一行駛距離')
        _加和(簿, 距1, [_常(簿, 案['距2']), 答], '同時間距離差')
        簿.問 = 答
        return None
    if 型 == '等分匯集':
        簿.物註[數號] = '可分'
        答 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['分子']), 答, _常(簿, 案['分母']), '匯集份數占整體比例')
        簿.問 = 答
        return None
    if 型 == '等分取子':
        簿.物註[數號] = '可分'
        份 = _未(簿)
        積 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, _常(簿, Fraction(1)), 份, _常(簿, 案['分母']), '單人平分占比')
        _加倍(簿, 數號, 積, 份, _常(簿, 案['子']), '取子分數分子')
        _加倍(簿, 數號, 積, 答, _常(簿, 案['母']), '占整體比例')
        簿.問 = 答
        return None
    if 型 == '異分累加':
        簿.物註[數號] = '可分'
        段1 = _未(簿)
        段2 = _未(簿)
        答 = _未(簿)
        餘 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['子1']), 段1, _常(簿, 案['母1']), '第一段占比')
        _加倍(簿, 數號, _常(簿, 案['子2']), 段2, _常(簿, 案['母2']), '第二段占比')
        _加和(簿, 答, [段1, 段2], '兩段占比總和')
        _加和(簿, _常(簿, Fraction(1)), [答, 餘], '累計不超過整體守門')
        簿.問 = 答
        return None
    if 型 == '雙分剩塊':
        總 = _常(簿, 案['總'])
        積1, 吃1, 積2, 吃2, 合吃, 答 = (_未(簿), _未(簿), _未(簿), _未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, 積1, 總, _常(簿, 案['子1']), '第一份分數分子積')
        _加倍(簿, 數號, 積1, 吃1, _常(簿, 案['母1']), '第一份吃掉塊數')
        _加倍(簿, 數號, 積2, 總, _常(簿, 案['子2']), '第二份分數分子積')
        _加倍(簿, 數號, 積2, 吃2, _常(簿, 案['母2']), '第二份吃掉塊數')
        _加和(簿, 合吃, [吃1, 吃2], '兩人合計吃掉塊數')
        _加和(簿, 總, [合吃, 答], '剩餘塊數')
        簿.問 = 答
        return None
    if 型 == '金消費收':
        花, 餘1, 答 = (_未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, 花, _常(簿, 案['件']), _常(簿, 案['價']), '多件消費總額')
        _加和(簿, _常(簿, 案['起']), [花, 餘1], '消費後餘額（守門：花<=起）')
        _加和(簿, 答, [餘1, _常(簿, 案['收'])], '加上收入後總額')
        簿.問 = 答
        return None
    if 型 == '率乘時':
        簿.物註[數號] = '可分'
        答 = _未(簿)
        _加倍(簿, 數號, 答, _常(簿, 案['速']), _常(簿, 案['時']), '距離 = 速率 × 時間')
        簿.問 = 答
        return None
    if 型 == '時間差':
        答 = _未(簿)
        _加和(簿, _常(簿, 案['終']), [_常(簿, 案['起']), 答], '結束時間 = 開始時間 + 經過時長（守門：起<=終）')
        簿.問 = 答
        return None
    if 型 == '數謎乘減':
        簿.物註[數號] = '可分'
        積, 答 = (_未(簿), _未(簿))
        _加和(簿, 積, [_常(簿, 案['減']), _常(簿, 案['果'])], '減去前乘積')
        _加倍(簿, 數號, 積, 答, _常(簿, 案['倍']), '原數乘倍數等於乘積')
        簿.問 = 答
        return None
    return '分獲速問：未支援題型'
