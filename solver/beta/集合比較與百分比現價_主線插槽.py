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
        角色 = '比較倍' if 規['後接倍'].match(s[尾:]) else '集比百'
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
    if 規['折問'].search(問句) and (not 規['折禁詞'].search(全文)):
        m = 規['折句'].search(前文)
        if m:
            原 = _解數(m.group('原'), 規)
            百 = _解數(m.group('百1') or m.group('百2'), 規)
            if None not in (原, 百) and 原 > 0 and (0 <= 百 <= 100):
                return {'型': '折扣現價', '原': 原, '百': 百}
    if 規['多少問'].search(問句) and (not 規['百補禁詞'].search(全文)):
        mt = 規['百補總'].search(前文)
        mp = 規['百補句'].search(前文)
        if mt and mp:
            總 = _解數(mt.group('總'), 規)
            百 = _解數(mp.group('百'), 規)
            if None not in (總, 百) and 總 > 0 and (0 <= 百 <= 100):
                停 = set(規['百補停用'])
                前詞 = {w.lower() for w in 規['英詞'].findall(mp.group('前段')) if w.lower() not in 停}
                後詞 = {w.lower() for w in 規['英詞'].findall(mp.group('後段')) if w.lower() not in 停}
                問詞 = {w.lower() for w in 規['英詞'].findall(問句) if w.lower() not in 停}
                if 後詞 - 前詞 & 問詞:
                    return {'型': '百分比補集', '總': 總, '百': 百}
    if 規['比求問'].search(問句):
        mb = 規['比求乙'].search(前文)
        if mb:
            大 = _解數(mb.group('大'), 規)
            差 = _解數(mb.group('差'), 規)
            if None not in (大, 差) and 大 > 差 > 0:
                return {'型': '比較求和', '大': 大, '差': 差}
        ma = 規['比求甲'].search(前文)
        mk = 規['比求知甲'].search(全文)
        if ma and mk and (ma.group('甲').lower() == mk.group('類').lower()):
            大 = _解數(mk.group('大'), 規)
            差 = _解數(ma.group('差'), 規)
            if None not in (大, 差) and 大 > 差 > 0:
                return {'型': '比較求和', '大': 大, '差': 差}
    if 規['多少問'].search(問句) and (not 規['倍反禁問'].search(問句)):
        mr = 規['倍反句'].search(前文)
        if mr:
            大 = _解數(mr.group('大'), 規)
            倍 = _解數(mr.group('倍'), 規)
            if None not in (大, 倍) and 大 > 0 and (倍 > 0):
                return {'型': '倍數反推', '大': 大, '倍': 倍}
    if 規['容斥問'].search(問句) and 規['容斥至少'].search(全文):
        mn = 規['容斥總'].search(全文)
        mab = 規['容斥雙'].search(前文)
        if mn and mab:
            總 = _解數(mn.group('總'), 規)
            甲 = _解數(mab.group('甲'), 規)
            乙 = _解數(mab.group('乙'), 規)
            if None not in (總, 甲, 乙) and 總 > 0 and (0 <= 甲 <= 總) and (0 <= 乙 <= 總):
                return {'型': '容斥交集', '總': 總, '甲': 甲, '乙': 乙}
    if 規['二分干擾詞'].search(前文):
        me = 規['二分或'].search(前文)
        mt = 規['二分總'].search(前文)
        mp = 規['二分分'].search(前文)
        mq = 規['二分問'].search(問句)
        if me and mt and mp and mq:
            甲類 = me.group('甲').lower()
            乙類 = me.group('乙').lower()
            分類 = mp.group('類').lower()
            問類 = mq.group('問類').lower()
            總 = _解數(mt.group('總'), 規)
            分 = _解數(mp.group('分'), 規)
            if None not in (總, 分) and 總 >= 分 >= 0:
                if 分類 == 甲類 and 問類 == 乙類 or (分類 == 乙類 and 問類 == 甲類):
                    return {'型': '二分補集', '總': 總, '分': 分}
    mq_s = 規['集加問'].search(問句)
    if mq_s and (not 規['集加禁'].search(全文)) and (len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2):
        md_s = 規['集加雙'].search(全文)
        if md_s:
            母 = mq_s.group('母').lower()
            對 = 規.get('集加對照', {}).get(母)
            類甲, 類乙 = (md_s.group('類甲').lower(), md_s.group('類乙').lower())
            if 對 and 類甲 != 類乙 and (類甲 in 對) and (類乙 in 對):
                甲 = _解數(md_s.group('甲'), 規)
                乙 = _解數(md_s.group('乙'), 規)
                if None not in (甲, 乙) and 甲 >= 0 and (乙 >= 0):
                    return {'型': '集加總', '甲': 甲, '乙': 乙}
    mq_z = 規['子扣問'].search(問句)
    if mq_z and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 3:
        mo_z = 規['子扣原'].search(前文)
        md_z = 規['子扣減'].search(前文)
        if mo_z and md_z:
            色甲, 色乙 = (mo_z.group('色甲').lower(), mo_z.group('色乙').lower())
            物甲, 物乙, 問物 = (mo_z.group('物甲').lower(), mo_z.group('物乙').lower(), mq_z.group('物').lower())
            扣色 = (md_z.group('色1') or md_z.group('色2')).lower()
            扣數 = _解數(md_z.group('扣1') or md_z.group('扣2'), 規)
            甲 = _解數(mo_z.group('甲'), 規)
            乙 = _解數(mo_z.group('乙'), 規)
            if None not in (甲, 乙, 扣數) and 色甲 != 色乙 and (物甲 == 物乙 == 問物) and (扣色 in (色甲, 色乙)) and (扣數 >= 0):
                if 扣色 == 色甲:
                    return {'型': '子集扣母', '被扣': 甲, '另類': 乙, '扣': 扣數}
                return {'型': '子集扣母', '被扣': 乙, '另類': 甲, '扣': 扣數}
    mq_b = 規['雙比問'].search(問句)
    if mq_b and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        mb = 規['雙比原'].search(前文)
        if mb and mb.group('主1') == mb.group('比') and (mb.group('主2') == mq_b.group('問主')):
            基 = _解數(mb.group('基'), 規)
            差 = _解數(mb.group('差'), 規)
            向 = mb.group('向').lower()
            if None not in (基, 差) and 基 >= 0 and (差 >= 0):
                return {'型': '雙人比加' if 規['雙比加向'].search(向) else '雙人比減', '基': 基, '差': 差}
    if 規['雙百問'].search(問句) and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 3:
        mo_p = 規['雙百原'].search(前文)
        md_p = 規['雙百扣'].search(前文)
        if mo_p and md_p:
            原 = _解數(mo_p.group('原'), 規)
            百1 = _解數(md_p.group('百1'), 規)
            百2 = _解數(md_p.group('百2'), 規)
            if None not in (原, 百1, 百2) and 原 > 0 and (0 <= 百1 <= 100) and (0 <= 百2 <= 100):
                return {'型': '餘額雙百', '原': 原, '百1': 百1, '百2': 百2}
    mq_l = 規['反失問'].search(問句)
    if mq_l and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        mo_l = 規['反失原'].search(前文)
        mr_l = 規['反失餘'].search(前文)
        if mo_l and mr_l:
            物問 = mq_l.group('物').lower()
            物原 = mo_l.group('物').lower()
            物餘 = (mr_l.group('物1') or mr_l.group('物2')).lower()
            起 = _解數(mo_l.group('起'), 規)
            餘 = _解數(mr_l.group('餘1') or mr_l.group('餘2'), 規)
            if None not in (起, 餘) and 物問 == 物原 == 物餘 and (起 >= 0) and (餘 >= 0):
                return {'型': '反求失量', '起': 起, '餘': 餘}
    mq_k = 規['守恆問'].search(問句)
    if mq_k and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        mo_k = 規['守恆原'].search(前文)
        mt_k = 規['守恆移'].search(全文)
        if mo_k and mt_k:
            甲人, 乙人 = (mo_k.group('甲人'), mo_k.group('乙人'))
            施, 受 = (mt_k.group('施'), mt_k.group('受'))
            物問, 物1, 物2 = (mq_k.group('物').lower(), mo_k.group('物1').lower(), mo_k.group('物2').lower())
            if {施, 受} == {甲人, 乙人} and 物問 == 物1 == 物2:
                甲, 乙 = (_解數(mo_k.group('甲'), 規), _解數(mo_k.group('乙'), 規))
                if None not in (甲, 乙) and 甲 >= 0 and (乙 >= 0):
                    return {'型': '集加總', '甲': 甲, '乙': 乙}
    mq_u = 規['無關問'].search(問句)
    if mq_u and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        mo_u = 規['無關原'].search(前文)
        ma_u = 規['無關增'].search(前文)
        if mo_u and ma_u:
            物問 = (mq_u.group('物1') or mq_u.group('物2')).lower()
            物原, 物無, 物增 = (mo_u.group('物').lower(), mo_u.group('無').lower(), ma_u.group('物').lower())
            if 物問 == 物原 == 物增 and 物無 != 物問:
                起, 增 = (_解數(mo_u.group('起'), 規), _解數(ma_u.group('增'), 規))
                if None not in (起, 增) and 起 >= 0 and (增 >= 0):
                    return {'型': '集加總', '甲': 起, '乙': 增}
    mq_rc = 規['關子問'].search(問句)
    if mq_rc and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 3:
        m_rc = 規['關子句'].search(前文)
        問主 = mq_rc.group('主1') or mq_rc.group('主2')
        問物 = (mq_rc.group('物1') or mq_rc.group('物2')).lower()
        if m_rc and m_rc.group('主') == 問主 and (m_rc.group('物').lower() == 問物):
            起 = _解數(m_rc.group('起'), 規)
            出 = _解數(m_rc.group('出'), 規)
            if None not in (起, 出) and 起 >= 0 and (出 >= 0):
                return {'型': '反求失量', '起': 起, '餘': 出}
    mq_gd = 規['群干問'].search(問句)
    if mq_gd and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 3:
        m_gd = 規['群干句'].search(前文)
        if m_gd:
            甲類 = m_gd.group('甲類').lower()
            乙類 = m_gd.group('乙類').lower()
            甲類2 = m_gd.group('甲類2').lower()
            問類 = mq_gd.group('類').lower()
            if 甲類 == 甲類2 and 問類 == 乙類 and (甲類 != 乙類):
                總 = _解數(m_gd.group('總'), 規)
                甲 = _解數(m_gd.group('甲'), 規)
                if None not in (總, 甲) and 總 >= 0 and (甲 >= 0):
                    return {'型': '二分補集', '總': 總, '分': 甲}
    mq_sd = 規['種干問'].search(問句)
    if mq_sd and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 3:
        mo_sd = 規['種干原'].search(前文)
        md_sd = 規['種干減'].search(前文)
        if mo_sd and md_sd:
            問色, 問物 = (mq_sd.group('色').lower(), mq_sd.group('物').lower())
            失色, 失物 = (md_sd.group('色').lower(), md_sd.group('物').lower())
            if 失色 == 問色 and 失物 == 問物:
                起 = None
                if mo_sd.group('色甲').lower() == 問色 and mo_sd.group('物甲').lower() == 問物:
                    起 = _解數(mo_sd.group('甲'), 規)
                elif mo_sd.group('色乙').lower() == 問色 and mo_sd.group('物乙').lower() == 問物:
                    起 = _解數(mo_sd.group('乙'), 規)
                失 = _解數(md_sd.group('失'), 規)
                if 起 is not None and 失 is not None and (起 >= 0) and (失 >= 0):
                    return {'型': '反求失量', '起': 起, '餘': 失}
    if 規['逆起問'].search(問句) and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        m_rs = 規['逆起句'].search(前文)
        if m_rs:
            失 = _解數(m_rs.group('失'), 規)
            剩 = _解數(m_rs.group('剩'), 規)
            if None not in (失, 剩) and 失 >= 0 and (剩 >= 0):
                return {'型': '集加總', '甲': 失, '乙': 剩}
    mq_sl = 規['單失問'].search(問句)
    if mq_sl and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        mo_sl = 規['單失原'].search(前文)
        md_sl = 規['單失動'].search(前文)
        if mo_sl and md_sl and (mo_sl.group('主') == mq_sl.group('主')) and (mo_sl.group('物').lower() == md_sl.group('物').lower() == mq_sl.group('物').lower()):
            起 = _解數(mo_sl.group('起'), 規)
            失 = _解數(md_sl.group('失'), 規)
            if None not in (起, 失) and 起 >= 0 and (失 >= 0):
                return {'型': '反求失量', '起': 起, '餘': 失}
    mq_sr = 規['和倍問'].search(問句)
    if mq_sr and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        m_sr = 規['和倍句'].search(前文)
        if m_sr and mq_sr.group('主') in (m_sr.group('甲'), m_sr.group('乙')):
            倍 = _解數(m_sr.group('倍'), 規)
            總 = _解數(m_sr.group('總'), 規)
            if None not in (倍, 總) and 倍 > 0 and (總 >= 0):
                return {'型': '和倍反推', '倍': 倍, '總': 總, '求大': mq_sr.group('主') == m_sr.group('甲')}
    mq_dt = 規['大差總問'].search(問句)
    if mq_dt and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        m_dt = 規['大差總句'].search(全文)
        if m_dt and m_dt.group('甲').lower() == m_dt.group('甲2').lower() == mq_dt.group('甲').lower() and (m_dt.group('乙').lower() == mq_dt.group('乙').lower()):
            差 = _解數(m_dt.group('差'), 規)
            大 = _解數(m_dt.group('大'), 規)
            if None not in (差, 大) and 差 >= 0 and (大 >= 0):
                return {'型': '大差求總', '大': 大, '差': 差}
    return None

def 集比百句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '集比百句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 集比百問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '集比百問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '折扣現價':
        簿.物註[數號] = '可分'
        原 = _常(簿, 案['原'])
        百 = _常(簿, 案['百'])
        滿 = _常(簿, Fraction(100))
        積 = _未(簿)
        折 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, 積, 原, 百, '原價乘折扣百分比')
        _加倍(簿, 數號, 積, 折, 滿, '折扣額')
        _加和(簿, 原, [折, 答], '現價 = 原價 - 折扣額')
        簿.問 = 答
        return None
    if 型 == '百分比補集':
        總 = _常(簿, 案['總'])
        百 = _常(簿, 案['百'])
        滿 = _常(簿, Fraction(100))
        積 = _未(簿)
        分 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, 積, 總, 百, '總量乘部分百分比')
        _加倍(簿, 數號, 積, 分, 滿, '部分量')
        _加和(簿, 總, [分, 答], '餘量 = 總量 - 部分量')
        簿.問 = 答
        return None
    if 型 == '比較求和':
        大 = _常(簿, 案['大'])
        差 = _常(簿, 案['差'])
        小 = _未(簿)
        答 = _未(簿)
        _加和(簿, 大, [小, 差], '小項 = 大項 - 差額')
        _加和(簿, 答, [大, 小], '總和 = 大項 + 小項')
        簿.問 = 答
        return None
    if 型 == '倍數反推':
        大 = _常(簿, 案['大'])
        倍 = _常(簿, 案['倍'])
        答 = _未(簿)
        _加倍(簿, 數號, 大, 答, 倍, '大數 = 小數 × 倍數')
        簿.問 = 答
        return None
    if 型 == '容斥交集':
        總 = _常(簿, 案['總'])
        甲 = _常(簿, 案['甲'])
        乙 = _常(簿, 案['乙'])
        合 = _未(簿)
        答 = _未(簿)
        _加和(簿, 合, [甲, 乙], '兩集合人數合計')
        _加和(簿, 合, [總, 答], '容斥交集 = 甲 + 乙 - 總數')
        簿.問 = 答
        return None
    if 型 == '二分補集':
        總 = _常(簿, 案['總'])
        分 = _常(簿, 案['分'])
        答 = _未(簿)
        _加和(簿, 總, [分, 答], '補集量 = 總量 - 已知類')
        簿.問 = 答
        return None
    if 型 == '集加總':
        答 = _未(簿)
        _加和(簿, 答, [_常(簿, 案['甲']), _常(簿, 案['乙'])], '互斥子集合計')
        簿.問 = 答
        return None
    if 型 == '子集扣母':
        餘 = _未(簿)
        答 = _未(簿)
        _加和(簿, _常(簿, 案['被扣']), [餘, _常(簿, 案['扣'])], '被扣子集剩餘量')
        _加和(簿, 答, [餘, _常(簿, 案['另類'])], '母集剩餘總量')
        簿.問 = 答
        return None
    if 型 == '雙人比加':
        答 = _未(簿)
        _加和(簿, 答, [_常(簿, 案['基']), _常(簿, 案['差'])], '比較後多出量')
        簿.問 = 答
        return None
    if 型 == '雙人比減':
        答 = _未(簿)
        _加和(簿, _常(簿, 案['基']), [答, _常(簿, 案['差'])], '比較後減少量')
        簿.問 = 答
        return None
    if 型 == '餘額雙百':
        簿.物註[數號] = '可分'
        原 = _常(簿, 案['原'])
        滿 = _常(簿, Fraction(100))
        積1, 扣1, 餘1 = (_未(簿), _未(簿), _未(簿))
        積2, 扣2, 答 = (_未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, 積1, 原, _常(簿, 案['百1']), '第一段百分比積')
        _加倍(簿, 數號, 積1, 扣1, 滿, '第一段扣減量')
        _加和(簿, 原, [扣1, 餘1], '第一段後餘額')
        _加倍(簿, 數號, 積2, 餘1, _常(簿, 案['百2']), '第二段餘額百分比積')
        _加倍(簿, 數號, 積2, 扣2, 滿, '第二段扣減量')
        _加和(簿, 餘1, [扣2, 答], '最終剩餘量')
        簿.問 = 答
        return None
    if 型 == '反求失量':
        答 = _未(簿)
        _加和(簿, _常(簿, 案['起']), [_常(簿, 案['餘']), 答], '失量 = 原有 - 剩餘')
        簿.問 = 答
        return None
    if 型 == '和倍反推':
        大, 小 = (_未(簿), _未(簿))
        _加倍(簿, 數號, 大, 小, _常(簿, 案['倍']), '甲為乙的倍數')
        _加和(簿, _常(簿, 案['總']), [大, 小], '兩人合計總量')
        簿.問 = 大 if 案['求大'] else 小
        return None
    if 型 == '大差求總':
        小, 總 = (_未(簿), _未(簿))
        大 = _常(簿, 案['大'])
        _加和(簿, 大, [小, _常(簿, 案['差'])], '小項 = 大項 - 差（守門：差<=大）')
        _加和(簿, 總, [大, 小], '兩群合計總數')
        簿.問 = 總
        return None
    return '集比百問：未支援題型'
