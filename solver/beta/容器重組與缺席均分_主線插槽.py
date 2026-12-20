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
        角色 = '比較倍' if 規['後接倍'].match(s[尾:]) else '容重缺'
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
    if 規['每問'].search(問句):
        mt = 規['缺席總'].search(前文)
        ma = 規['缺席數'].search(前文)
        if mt and ma:
            總 = _解數(mt.group('總'), 規)
            原人 = _解數(mt.group('原人'), 規)
            缺 = _解數(ma.group('缺'), 規)
            if None not in (總, 原人, 缺) and 總 > 0 and (原人 > 缺 >= 0):
                return {'型': '缺席均分', '總': 總, '原人': 原人, '缺': 缺}
    if 規['每問'].search(問句):
        mt = 規['扣二總'].search(前文)
        md = 規['扣二句A'].search(前文) or 規['扣二句B'].search(前文)
        mk = 規['扣二均分'].search(前文)
        if mt and md and mk:
            總 = _解數(mt.group('總'), 規)
            甲 = _解數(md.group('甲'), 規)
            乙 = _解數(md.group('乙'), 規)
            組 = _解數(mk.group('組'), 規)
            if None not in (總, 甲, 乙, 組) and 總 > 0 and (甲 >= 0) and (乙 >= 0) and (組 > 0):
                return {'型': '扣兩次均分', '總': 總, '甲': 甲, '乙': 乙, '組': 組}
    if 規['合均問'].search(問句):
        mab = 規['合均雙'].search(前文)
        mk = 規['合均分'].search(前文)
        if mab and mk:
            甲 = _解數(mab.group('甲'), 規)
            乙 = _解數(mab.group('乙'), 規)
            組 = _解數(mk.group('組'), 規)
            if None not in (甲, 乙, 組) and 甲 >= 0 and (乙 >= 0) and (組 > 0):
                return {'型': '合併均分', '甲': 甲, '乙': 乙, '組': 組}
    if 規['目標問'].search(問句):
        mn = 規['目標需'].search(前文)
        mh = 規['目標有'].search(前文)
        if mn and mh:
            目標 = _解數(mn.group('目標'), 規)
            組 = _解數(mh.group('組'), 規)
            每 = _解數(mh.group('每'), 規)
            if None not in (目標, 組, 每) and 目標 > 0 and (組 >= 0) and (每 >= 0):
                return {'型': '目標差額', '目標': 目標, '組': 組, '每': 每}
    if 規['同混問'].search(問句):
        m1 = 規['同混首A'].search(前文) or 規['同混首B'].search(前文)
        m2 = 規['同混增'].search(前文)
        if m1 and m2:
            甲 = _解數(m1.group('甲'), 規)
            乙 = _解數(m1.group('乙'), 規)
            增 = _解數(m2.group('增'), 規)
            if None not in (甲, 乙, 增) and 甲 >= 0 and (乙 >= 0) and (增 >= 0):
                return {'型': '同混裝多箱', '甲': 甲, '乙': 乙, '增': 增}
    if 規['複箱問'].search(問句):
        m1 = 規['複箱每'].search(前文)
        m2 = 規['複箱總'].search(全文)
        if m1 and m2:
            甲 = _解數(m1.group('甲'), 規)
            乙 = _解數(m1.group('乙'), 規)
            總 = _解數(m2.group('總'), 規)
            if None not in (甲, 乙, 總) and 甲 >= 0 and (乙 >= 0) and (總 > 0):
                return {'型': '複箱反推', '甲': 甲, '乙': 乙, '總': 總}
    if 規['重組問'].search(問句):
        m1 = 規['重組原A'].search(前文) or 規['重組原B'].search(前文)
        m2 = 規['重組列'].search(前文)
        if m1 and m2:
            總 = _解數(m1.group('總'), 規)
            列量 = _解數(m2.group('列1') or m2.group('列2'), 規)
            if None not in (總, 列量) and 總 > 0 and (列量 > 0):
                return {'型': '包裝重組', '總': 總, '列量': 列量}
    if 規['按箱問'].search(問句) and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 3:
        mo = 規['按箱原'].search(前文)
        md = 規['按箱減'].search(前文)
        if mo and md:
            組 = _解數(mo.group('組'), 規)
            每 = _解數(mo.group('每1') or mo.group('每2'), 規)
            減 = _解數(md.group('減1') or md.group('減2'), 規)
            if None not in (組, 每, 減) and 組 > 0 and (每 > 0) and (減 >= 0):
                return {'型': '按箱減', '組': 組, '每': 每, '減': 減}
    if 規['每份問'].search(問句) and (not 規['按箱減'].search(前文)) and (not 規['每份禁'].search(前文)) and (len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2):
        mo = 規['每份原'].search(前文)
        if mo:
            組 = _解數(mo.group('組'), 規)
            每 = _解數(mo.group('每1') or mo.group('每2'), 規)
            if None not in (組, 每) and 組 > 0 and (每 > 0):
                return {'型': '每份總', '組': 組, '每': 每}
    if (規['均分整問'].search(問句) or 規['每問'].search(問句)) and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 2:
        me = 規['均分整句'].search(前文)
        if me:
            總 = _解數(me.group('總'), 規)
            組 = _解數(me.group('組'), 規)
            if None not in (總, 組) and 總 >= 0 and (組 > 0):
                return {'型': '均分整', '總': 總, '組': 組}
    if 規['雙規問'].search(問句) and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 4:
        m2 = 規['雙規句'].search(前文)
        if m2:
            大組, 大每 = (_解數(m2.group('大組'), 規), _解數(m2.group('大每'), 規))
            小組, 小每 = (_解數(m2.group('小組'), 規), _解數(m2.group('小每'), 規))
            if None not in (大組, 大每, 小組, 小每) and 大組 >= 0 and (大每 >= 0) and (小組 >= 0) and (小每 >= 0):
                return {'型': '雙規容器', '大組': 大組, '大每': 大每, '小組': 小組, '小每': 小每}
    mq_r = 規['往復問'].search(問句)
    if mq_r and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 3:
        mo_r = 規['往復原'].search(前文)
        md_r = 規['往復動'].search(前文)
        if mo_r and md_r and (mo_r.group('容').lower() == md_r.group('容2').lower() == mq_r.group('容').lower()) and (md_r.group('暫').lower() == md_r.group('暫2').lower()):
            起, 出, 回 = (_解數(mo_r.group('起'), 規), _解數(md_r.group('出'), 規), _解數(md_r.group('回'), 規))
            if None not in (起, 出, 回) and 起 >= 0 and (出 >= 0) and (回 >= 0):
                return {'型': '往復歸還', '起': 起, '出': 出, '回': 回}
    if 規['鋪磚問'].search(問句) and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 3:
        mt_p = 規['鋪磚句'].search(全文)
        if mt_p:
            長, 寬, 磚 = (_解數(mt_p.group('長'), 規), _解數(mt_p.group('寬'), 規), _解數(mt_p.group('磚'), 規))
            if None not in (長, 寬, 磚) and 長 > 0 and (寬 > 0) and (磚 > 0):
                return {'型': '面積鋪磚', '長': 長, '寬': 寬, '磚': 磚}
    mq_rb = 規['容失補問'].search(問句)
    if mq_rb and len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 4:
        mo_rb = 規['容失補原'].search(前文)
        md_rb = 規['容失補動'].search(全文)
        if mo_rb and md_rb and (mo_rb.group('物').lower() == md_rb.group('物').lower() == mq_rb.group('物').lower()):
            組 = _解數(mo_rb.group('組'), 規)
            每 = _解數(mo_rb.group('每'), 規)
            失 = _解數(md_rb.group('失'), 規)
            補 = _解數(md_rb.group('補'), 規)
            if None not in (組, 每, 失, 補) and 組 > 0 and (每 > 0) and (失 >= 0) and (補 >= 0):
                return {'型': '容器失後補', '組': 組, '每': 每, '失': 失, '補': 補}
    if len(re.findall('\\d+(?:\\.\\d+)?', 全文)) == 3:
        mc = 規['長方表句'].search(全文)
        if mc:
            長 = _解數(mc.group('長'), 規)
            寬 = _解數(mc.group('寬'), 規)
            高 = _解數(mc.group('高'), 規)
            if None not in (長, 寬, 高) and 長 > 0 and (寬 > 0) and (高 > 0):
                return {'型': '長方體表面積', '長': 長, '寬': 寬, '高': 高}
    return None

def 容重缺句(讀者: Any, i: int, s: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    if _解析整題(句列, 規) is None:
        return '容重缺句：非本模組題型'
    _清帳(讀者)
    _登本句數格(讀者.簿, i, s, 規)
    return None

def 容重缺問(讀者: Any, 問句: str) -> Optional[str]:
    規 = _載規()
    句列 = _取原句列(讀者)
    案 = _解析整題(句列, 規)
    if 案 is None:
        return '容重缺問：非本模組題型'
    簿 = 讀者.簿
    實句們 = list(getattr(讀者, '句們', None) or 句列)[:-1]
    簿.數格.clear()
    for idx, s in enumerate(實句們):
        _登本句數格(簿, idx, s, 規)
    _清帳(讀者)
    數號 = 簿.物號('數')
    型 = 案['型']
    if 型 == '缺席均分':
        實到 = _未(簿)
        答 = _未(簿)
        _加和(簿, _常(簿, 案['原人']), [實到, _常(簿, 案['缺'])], '實到人數 = 原人數 - 缺席數')
        _加倍(簿, 數號, _常(簿, 案['總']), 答, 實到, '每人份量 = 總量 ÷ 實到人數')
        簿.問 = 答
        return None
    if 型 == '扣兩次均分':
        扣和 = _未(簿)
        餘 = _未(簿)
        答 = _未(簿)
        _加和(簿, 扣和, [_常(簿, 案['甲']), _常(簿, 案['乙'])], '兩批預留總和')
        _加和(簿, _常(簿, 案['總']), [扣和, 餘], '剩餘可分總量')
        _加倍(簿, 數號, 餘, 答, _常(簿, 案['組']), '每份數量 = 剩餘 ÷ 組數')
        簿.問 = 答
        return None
    if 型 == '合併均分':
        合 = _未(簿)
        答 = _未(簿)
        _加和(簿, 合, [_常(簿, 案['甲']), _常(簿, 案['乙'])], '兩集合總和')
        _加倍(簿, 數號, 合, 答, _常(簿, 案['組']), '每組數量 = 總和 ÷ 組數')
        簿.問 = 答
        return None
    if 型 == '目標差額':
        已有 = _未(簿)
        答 = _未(簿)
        _加倍(簿, 數號, 已有, _常(簿, 案['組']), _常(簿, 案['每']), '已有成組總數')
        _加和(簿, _常(簿, 案['目標']), [已有, 答], '尚缺件數 = 目標 - 已有')
        簿.問 = 答
        return None
    if 型 == '同混裝多箱':
        每箱 = _未(簿)
        總箱 = _未(簿)
        答 = _未(簿)
        _加和(簿, 每箱, [_常(簿, 案['甲']), _常(簿, 案['乙'])], '單箱混裝總數')
        _加和(簿, 總箱, [_常(簿, Fraction(1)), _常(簿, 案['增'])], '總箱數 = 1 + 增箱數')
        _加倍(簿, 數號, 答, 總箱, 每箱, '全部物件總數')
        簿.問 = 答
        return None
    if 型 == '複箱反推':
        每箱 = _未(簿)
        答 = _未(簿)
        _加和(簿, 每箱, [_常(簿, 案['甲']), _常(簿, 案['乙'])], '每箱複合數量')
        _加倍(簿, 數號, _常(簿, 案['總']), 答, 每箱, '箱數 = 總量 ÷ 每箱數量')
        簿.問 = 答
        return None
    if 型 == '包裝重組':
        答 = _未(簿)
        _加倍(簿, 數號, _常(簿, 案['總']), 答, _常(簿, 案['列量']), '排列組數 = 總量 ÷ 每列數量')
        簿.問 = 答
        return None
    if 型 == '按箱減':
        餘組 = _未(簿)
        答 = _未(簿)
        _加和(簿, _常(簿, 案['組']), [餘組, _常(簿, 案['減'])], '剩餘箱數 = 原箱數 - 減少箱數')
        _加倍(簿, 數號, 答, 餘組, _常(簿, 案['每']), '剩餘總量 = 剩餘箱數 × 每箱數量')
        簿.問 = 答
        return None
    if 型 == '每份總':
        答 = _未(簿)
        _加倍(簿, 數號, 答, _常(簿, 案['組']), _常(簿, 案['每']), '總量 = 組數 × 每份數量')
        簿.問 = 答
        return None
    if 型 == '均分整':
        商, 餘, 進 = (_未(簿), _常(簿, Fraction(0)), _未(簿))
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('整除', 序, 0, _常(簿, 案['總']), _常(簿, 案['組']), 商, 餘, 進, False))
        簿.行角色[序] = '均分整除（餘數必為0）'
        簿.問 = 商
        return None
    if 型 == '雙規容器':
        大總, 小總, 答 = (_未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, 大總, _常(簿, 案['大組']), _常(簿, 案['大每']), '大容器總量')
        _加倍(簿, 數號, 小總, _常(簿, 案['小組']), _常(簿, 案['小每']), '小容器總量')
        _加和(簿, 答, [大總, 小總], '大小容器合計')
        簿.問 = 答
        return None
    if 型 == '往復歸還':
        暫餘, 外留, 答 = (_未(簿), _未(簿), _未(簿))
        _加和(簿, _常(簿, 案['起']), [暫餘, _常(簿, 案['出'])], '移出後暫餘（守門：出<=起）')
        _加和(簿, _常(簿, 案['出']), [外留, _常(簿, 案['回'])], '移回不超過移出（守門：回<=出）')
        _加和(簿, 答, [暫餘, _常(簿, 案['回'])], '歸還後最終量')
        簿.問 = 答
        return None
    if 型 == '面積鋪磚':
        面積, 商, 餘, 進 = (_未(簿), _未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, 面積, _常(簿, 案['長']), _常(簿, 案['寬']), '地板面積')
        序 = f'S0.{len(簿.事實) + 1}'
        簿.事實.append(('整除', 序, 0, 面積, _常(簿, 案['磚']), 商, 餘, 進, False))
        簿.行角色[序] = '鋪磚所需片數（進位）'
        簿.問 = 進
        return None
    if 型 == '容器失後補':
        總, 餘1, 答 = (_未(簿), _未(簿), _未(簿))
        _加倍(簿, 數號, 總, _常(簿, 案['組']), _常(簿, 案['每']), '容器初始總量')
        _加和(簿, 總, [_常(簿, 案['失']), 餘1], '移除後餘量（守門：失<=總）')
        _加和(簿, 答, [餘1, _常(簿, 案['補'])], '補入後最終量')
        簿.問 = 答
        return None
    if 型 == '長方體表面積':
        簿.物註[數號] = '可分'
        ab, bc, ca, 半, 答 = (_未(簿), _未(簿), _未(簿), _未(簿), _未(簿))
        長, 寬, 高 = (_常(簿, 案['長']), _常(簿, 案['寬']), _常(簿, 案['高']))
        _加倍(簿, 數號, ab, 長, 寬, '長乘寬')
        _加倍(簿, 數號, bc, 寬, 高, '寬乘高')
        _加倍(簿, 數號, ca, 高, 長, '高乘長')
        _加和(簿, 半, [ab, bc, ca], '三面面積和')
        _加倍(簿, 數號, 答, 半, _常(簿, Fraction(2)), '長方體表面積')
        簿.問 = 答
        return None
    return '容重缺問：未支援題型'
