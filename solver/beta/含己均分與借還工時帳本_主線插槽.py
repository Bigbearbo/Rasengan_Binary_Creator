# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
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

def _解數(s: str, 規: Dict[str, Any]) -> Optional[Fraction]:
    t = ' '.join(s.strip().lower().split())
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
        if len(句列) >= 2:
            return 句列
    return [x.strip() for x in getattr(讀者, '句們', None) or [] if x and x.strip()]

def _登本句數格(簿: Any, i: int, s: str) -> None:
    數格 = getattr(簿, '數格', None)
    if not isinstance(數格, dict):
        return
    try:
        import 每句出事實 as _M
        項們 = [(x[0], x[2], x[3]) for x in _M._數們(s)]
    except Exception:
        項們 = [(m.start(), Fraction(m.group(0)), m.group(0)) for m in re.finditer('\\d+(?:\\.\\d+)?', s)]
    for 位, 值, 文 in 項們:
        if any((si == i and sp == 位 for si, sp in 數格)):
            continue
        名 = 簿.新量名('q')
        簿.量名[名] = 值
        數格[i, 位] = {'格': 名, '值': 值, '文': 文, '主': '', '物': '數', '角色': '均分借還'}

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
    if len(句列) < 2:
        return None
    全文 = ' '.join(句列)
    前文 = ' '.join(句列[:-1])
    問句 = 句列[-1]
    if 規['模糊詞'].search(全文) or 規['排除題標記'].search(全文):
        return None
    if 規['問每人每袋'].search(問句):
        for 鍵 in ('含己均分_自與友', '含己均分_名與友'):
            m = 規[鍵].search(前文)
            if m:
                總 = _解數(m.group('總'), 規)
                他 = _解數(m.group('他'), 規)
                if 總 is not None and 他 is not None:
                    return {'型': '含己均分', '總': 總, '他': 他}
        m = 規['含己均分_盒裝與友'].search(前文)
        if m:
            盒 = _解數(m.group('盒'), 規)
            每盒 = _解數(m.group('每盒'), 規)
            他 = _解數(m.group('他'), 規)
            if 盒 is not None and 每盒 is not None and (他 is not None):
                return {'型': '含己盒均分', '盒': 盒, '每盒': 每盒, '他': 他}
        m = 規['含己均分_先減再與友'].search(前文)
        if m:
            原 = _解數(m.group('原'), 規)
            減 = _解數(m.group('減'), 規)
            他 = _解數(m.group('他'), 規)
            if 原 is not None and 減 is not None and (他 is not None):
                return {'型': '含己減後分', '原': 原, '減': 減, '他': 他}
        m = 規['排己均分_先留再分'].search(前文)
        if m:
            原 = _解數(m.group('原'), 規)
            減 = _解數(m.group('減'), 規)
            份 = _解數(m.group('份'), 規)
            if 原 is not None and 減 is not None and (份 is not None):
                return {'型': '排己減後分', '原': 原, '減': 減, '份': 份}
        m = 規['兩色合均分'].search(前文)
        if m:
            甲 = _解數(m.group('甲'), 規)
            乙 = _解數(m.group('乙'), 規)
            份 = _解數(m.group('份'), 規)
            if 甲 is not None and 乙 is not None and (份 is not None):
                return {'型': '合後均分', '甲': 甲, '乙': 乙, '份': 份}
        m = 規['合買均分'].search(前文)
        if m:
            人 = _解數(m.group('人'), 規)
            甲 = _解數(m.group('甲'), 規)
            乙 = _解數(m.group('乙'), 規)
            if 人 is not None and 甲 is not None and (乙 is not None):
                return {'型': '合後均分', '甲': 甲, '乙': 乙, '份': 人}
        m = 規['帳單均分加小費'].search(前文)
        if m:
            人 = _解數(m.group('人'), 規)
            總 = _解數(m.group('總'), 規)
            加 = _解數(m.group('加') or m.group('加2'), 規)
            if 人 is not None and 總 is not None and (加 is not None):
                return {'型': '均分後加', '總': 總, '份': 人, '加': 加}
        m = 規['均分後每人再減'].search(前文)
        if m:
            人 = _解數(m.group('人'), 規)
            總 = _解數(m.group('總'), 規)
            減 = _解數(m.group('減'), 規)
            if 人 is not None and 總 is not None and (減 is not None):
                return {'型': '均分後減', '總': 總, '份': 人, '減': 減}
        m = 規['二人均分後一人給'].search(前文)
        if m:
            總 = _解數(m.group('總'), 規)
            減 = _解數(m.group('減'), 規)
            if 總 is not None and 減 is not None:
                return {'型': '均分後減', '總': 總, '份': Fraction(2), '減': 減}
    if 規['問實付'].search(問句):
        m = 規['退貨退款_總價'].search(前文)
        if m:
            買 = _解數(m.group('買'), 規)
            總價 = _解數(m.group('總價'), 規)
            退 = _解數(m.group('退'), 規)
            if 買 is not None and 總價 is not None and (退 is not None) and (買 > 退):
                return {'型': '退貨總價', '買': 買, '總價': 總價, '退': 退}
        m = 規['退貨退款_單價'].search(前文)
        if m:
            買 = _解數(m.group('買'), 規)
            單價 = _解數(m.group('單價'), 規)
            退 = _解數(m.group('退'), 規)
            if 買 is not None and 單價 is not None and (退 is not None) and (買 > 退):
                return {'型': '退貨單價', '買': 買, '單價': 單價, '退': 退}
    m = 規['借錢還錢仍欠'].search(前文)
    if m and 規['問仍欠'].search(問句):
        借 = _解數(m.group('借'), 規)
        還 = _解數(m.group('還'), 規)
        if 借 is not None and 還 is not None:
            return {'型': '單減', '大': 借, '小': 還}
    m = 規['拒絕借出'].search(前文)
    if m and 規['問現餘'].search(問句):
        原 = _解數(m.group('原'), 規)
        if 原 is not None:
            return {'型': '原量不變', '原': 原}
    m = 規['借出還回_個人'].search(前文)
    mq = 規['問現餘'].search(問句)
    if m and mq and (len(規['所有數字'].findall(前文)) == 3):
        問主 = (mq.group('問主') or '').strip().lower()
        原主 = (m.group('主') or '').strip().lower()
        if not 問主 or 問主 == 原主:
            原 = _解數(m.group('原'), 規)
            出 = _解數(m.group('出'), 規)
            回 = _解數(m.group('回'), 規)
            if 原 is not None and 出 is not None and (回 is not None):
                return {'型': '增減流', '原': 原, '事件': [('-', 出), ('+', 回)]}
    m = 規['借入花掉_個人'].search(前文)
    if m and 規['問餘錢'].search(問句):
        原 = _解數(m.group('原'), 規)
        入 = _解數(m.group('入'), 規)
        出 = _解數(m.group('出'), 規)
        if 原 is not None and 入 is not None and (出 is not None):
            return {'型': '增減流', '原': 原, '事件': [('+', 入), ('-', 出)]}
    m0 = 規['庫存起點'].search(前文)
    if m0:
        原 = _解數(m0.group('原'), 規)
        if 原 is not None:
            後段 = 前文[m0.end():]
            m_rate = 規['庫存月率增減'].search(後段)
            if m_rate and 規['問現餘'].search(問句):
                入率 = _解數(m_rate.group('入率'), 規)
                入月 = _解數(m_rate.group('入月'), 規)
                出率 = _解數(m_rate.group('出率'), 規)
                出月 = _解數(m_rate.group('出月'), 規)
                if None not in (入率, 入月, 出率, 出月):
                    return {'型': '庫存月率', '原': 原, '入率': 入率, '入月': 入月, '出率': 出率, '出月': 出月}
            事件: List[Tuple[int, str, Fraction]] = []
            for m in 規['庫存比例減'].finditer(後段):
                v = _解數(m.group('比'), 規)
                if v is not None:
                    事件.append((m.start(), '比減', v))
            for m in 規['庫存增事件'].finditer(後段):
                s_val = m.group('數1') or m.group('數2') or m.group('數3')
                v = _解數(s_val, 規)
                if v is not None:
                    事件.append((m.start(), '+', v))
            for m in 規['庫存減事件'].finditer(後段):
                s_val = m.group('數1') or m.group('數2')
                v = _解數(s_val, 規)
                if v is not None:
                    事件.append((m.start(), '-', v))
            事件.sort(key=lambda x: x[0])
            數事件數 = sum((1 for _, t, _ in 事件 if t in ('+', '-')))
            後段數字數 = len(規['所有數字'].findall(後段))
            if 事件 and (not 規['庫存禁詞'].search(後段)) and (數事件數 == 後段數字數):
                if 規['問共借出'].search(問句):
                    出列 = [v for _, t, v in 事件 if t == '-']
                    if len(出列) >= 2:
                        return {'型': '純加總', '列': 出列}
                elif 規['問現餘'].search(問句):
                    return {'型': '增減流', '原': 原, '事件': [(t, v) for _, t, v in 事件]}
    m = 規['工時日數時薪'].search(前文)
    if m and 規['問總賺'].search(問句):
        時 = _解數(m.group('時'), 規)
        日 = _解數(m.group('日'), 規)
        薪 = _解數(m.group('薪'), 規)
        if None not in (時, 日, 薪):
            return {'型': '三連乘', '甲': 時, '乙': 日, '丙': 薪}
    m = 規['兩段工時扣午休'].search(前文)
    if m and 規['問總賺'].search(問句):
        時1 = _解數(m.group('時1'), 規)
        時2 = _解數(m.group('時2'), 規)
        薪 = _解數(m.group('薪'), 規)
        if None not in (時1, 時2, 薪):
            return {'型': '和後乘', '甲': 時1, '乙': 時2, '乘': 薪}
    m = 規['賺時薪花時薪'].search(前文)
    if m and 規['問餘錢'].search(問句):
        賺率 = _解數(m.group('賺率'), 規)
        賺時 = _解數(m.group('賺時'), 規)
        花率 = _解數(m.group('花率'), 規)
        花時 = _解數(m.group('花時'), 規)
        if None not in (賺率, 賺時, 花率, 花時):
            return {'型': '雙積差', '率1': 賺率, '時1': 賺時, '率2': 花率, '時2': 花時}
    ms = list(規['兩主體速率差'].finditer(前文))
    if len(ms) == 2 and 規['問賺差多'].search(問句):
        時1 = _解數(ms[0].group('時1') or ms[0].group('時1b'), 規)
        率1 = _解數(ms[0].group('率1') or ms[0].group('率1b'), 規)
        時2 = _解數(ms[1].group('時1') or ms[1].group('時1b'), 規)
        率2 = _解數(ms[1].group('率1') or ms[1].group('率1b'), 規)
        if None not in (時1, 率1, 時2, 率2):
            return {'型': '雙積差', '率1': 率1, '時1': 時1, '率2': 率2, '時2': 時2}
    m = 規['總量扣率時'].search(前文)
    if m and 規['問剩餘量'].search(問句):
        總 = _解數(m.group('總1') or m.group('總2'), 規)
        率 = _解數(m.group('率'), 規)
        時 = _解數(m.group('時'), 規)
        if None not in (總, 率, 時):
            return {'型': '總減積', '總': 總, '率': 率, '時': 時}
    return None

def 均分借還句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '均分借還句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s)
    return None

def 均分借還問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '均分借還問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '含己均分':
        人總 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 人總, [_常(簿, 案['他']), _常(簿, Fraction(1))], '含己總人數')
        _加倍(簿, 數號, _常(簿, 案['總']), 人總, 答格, '含己均分')
        簿.問 = 答格
        return None
    if 型 == '含己盒均分':
        總格 = _未(簿)
        人總 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 總格, _常(簿, 案['盒']), _常(簿, 案['每盒']), '盒裝總量')
        _加和(簿, 人總, [_常(簿, 案['他']), _常(簿, Fraction(1))], '含己總人數')
        _加倍(簿, 數號, 總格, 人總, 答格, '含己均分')
        簿.問 = 答格
        return None
    if 型 == '含己減後分':
        餘格 = _未(簿)
        人總 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['原']), [_常(簿, 案['減']), 餘格], '先減餘量')
        _加和(簿, 人總, [_常(簿, 案['他']), _常(簿, Fraction(1))], '含己總人數')
        _加倍(簿, 數號, 餘格, 人總, 答格, '含己均分')
        簿.問 = 答格
        return None
    if 型 == '排己減後分':
        餘格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['原']), [_常(簿, 案['減']), 餘格], '先留餘量')
        _加倍(簿, 數號, 餘格, _常(簿, 案['份']), 答格, '排己均分')
        簿.問 = 答格
        return None
    if 型 == '合後均分':
        總格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 總格, [_常(簿, 案['甲']), _常(簿, 案['乙'])], '兩項合計')
        _加倍(簿, 數號, 總格, _常(簿, 案['份']), 答格, '合計均分')
        簿.問 = 答格
        return None
    if 型 == '均分後加':
        均格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['總']), _常(簿, 案['份']), 均格, '帳單均攤')
        _加和(簿, 答格, [均格, _常(簿, 案['加'])], '均攤加額外')
        簿.問 = 答格
        return None
    if 型 == '均分後減':
        均格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['總']), _常(簿, 案['份']), 均格, '先均分')
        _加和(簿, 均格, [_常(簿, 案['減']), 答格], '均分後減')
        簿.問 = 答格
        return None
    if 型 == '退貨總價':
        買格 = _常(簿, 案['買'])
        單價格 = _未(簿)
        實留格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['總價']), 買格, 單價格, '總價反推單價')
        _加和(簿, 買格, [_常(簿, 案['退']), 實留格], '退貨實留')
        _加倍(簿, 數號, 答格, 實留格, 單價格, '實付金額')
        簿.問 = 答格
        return None
    if 型 == '退貨單價':
        實留格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['買']), [_常(簿, 案['退']), 實留格], '退貨實留')
        _加倍(簿, 數號, 答格, 實留格, _常(簿, 案['單價']), '實付金額')
        簿.問 = 答格
        return None
    if 型 == '單減':
        答格 = _未(簿)
        _加和(簿, _常(簿, 案['大']), [_常(簿, 案['小']), 答格], '借還仍欠')
        簿.問 = 答格
        return None
    if 型 == '原量不變':
        答格 = _未(簿)
        _加和(簿, 答格, [_常(簿, 案['原']), _常(簿, Fraction(0))], '拒借未變')
        簿.問 = 答格
        return None
    if 型 == '純加總':
        答格 = _未(簿)
        _加和(簿, 答格, [_常(簿, v) for v in 案['列']], '累計借出')
        簿.問 = 答格
        return None
    if 型 == '增減流':
        現格 = _常(簿, 案['原'])
        for t, v in 案['事件']:
            if t == '+':
                次格 = _未(簿)
                _加和(簿, 次格, [現格, _常(簿, v)], '庫存增加')
                現格 = 次格
            elif t == '-':
                次格 = _未(簿)
                _加和(簿, 現格, [_常(簿, v), 次格], '庫存減少')
                現格 = 次格
            elif t == '比減':
                減量 = _未(簿)
                次格 = _未(簿)
                _加倍(簿, 數號, 減量, _常(簿, v), 現格, '比例減少量')
                _加和(簿, 現格, [減量, 次格], '比例減少餘量')
                現格 = 次格
        簿.問 = 現格
        return None
    if 型 == '庫存月率':
        入總 = _未(簿)
        出總 = _未(簿)
        中格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 入總, _常(簿, 案['入率']), _常(簿, 案['入月']), '月進總量')
        _加倍(簿, 數號, 出總, _常(簿, 案['出率']), _常(簿, 案['出月']), '月出總量')
        _加和(簿, 中格, [_常(簿, 案['原']), 入總], '進後總量')
        _加和(簿, 中格, [出總, 答格], '出後現量')
        簿.問 = 答格
        return None
    if 型 == '三連乘':
        中格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 中格, _常(簿, 案['甲']), _常(簿, 案['乙']), '總工時')
        _加倍(簿, 數號, 答格, 中格, _常(簿, 案['丙']), '總工資')
        簿.問 = 答格
        return None
    if 型 == '和後乘':
        和格 = _未(簿)
        答格 = _未(簿)
        _加和(簿, 和格, [_常(簿, 案['甲']), _常(簿, 案['乙'])], '有效總工時')
        _加倍(簿, 數號, 答格, 和格, _常(簿, 案['乘']), '總工資')
        簿.問 = 答格
        return None
    if 型 == '雙積差':
        積1 = _未(簿)
        積2 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 積1, _常(簿, 案['率1']), _常(簿, 案['時1']), '甲總量')
        _加倍(簿, 數號, 積2, _常(簿, 案['率2']), _常(簿, 案['時2']), '乙總量')
        _加和(簿, 積1, [積2, 答格], '甲乙差額')
        簿.問 = 答格
        return None
    if 型 == '總減積':
        用格 = _未(簿)
        答格 = _未(簿)
        _加倍(簿, 數號, 用格, _常(簿, 案['率']), _常(簿, 案['時']), '已消耗量')
        _加和(簿, _常(簿, 案['總']), [用格, 答格], '剩餘量')
        簿.問 = 答格
        return None
    return '均分借還問：未支援子型'
