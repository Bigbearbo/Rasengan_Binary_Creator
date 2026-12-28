# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
_教 = ('排容集合句', '集合排容')
_域 = '排容'
_主鍵 = ('集合', 'main')

def _記數(表, 簿, 屬性: str, 值: F | None, 句號: int, 前綴名: str, 物號=None, 註=None, 實體鍵=_主鍵) -> str:
    v = 簿.新量名(前綴名)
    簿.量名[v] = 值
    表.記(_域, 實體鍵, 屬性, v, 句號, 物號=物號, 註=註)
    return v

def _取量(表, 屬性: str, 實體鍵=_主鍵) -> str | None:
    r = 表.末(_域, 實體鍵, 屬性)
    return r['量號'] if r else None

def _查名量(表, 名: str) -> str | None:
    r = 表.末(_域, ('名', 名), '量')
    return r['量號'] if r else None

def _記名量(表, 名: str, 量號: str, 句號: int):
    if 名:
        表.記(_域, ('名', 名), '量', 量號, 句號)

def _註冊問標(讀者, 鍵: str, 問型表: list[str], 量名: str, 優先: bool=True):
    if not 問型表:
        return
    既有 = [m for m in getattr(讀者, '教材問標', None) or [] if m.get('_排容鍵') != 鍵]
    項 = {'_排容鍵': 鍵, '問型': 問型表, '量': 量名}
    讀者.教材問標 = [項] + 既有 if 優先 else 既有 + [項]

def _移除問標(讀者, 鍵: str):
    讀者.教材問標 = [m for m in getattr(讀者, '教材問標', None) or [] if m.get('_排容鍵') != 鍵]

def 建立排容集合(讀者, 句號: int, 句: str, 結構: dict):
    import 子表
    import 教材
    簿 = 讀者.簿
    表 = 子表.取(簿)
    問型 = 結構.get('問型') or {}
    事實們 = 結構.get('事實們') or []
    t = 句號 + 1
    if t > getattr(讀者, 't', 0):
        讀者.t = t
    新增ID = []
    if not any((n == '集合排容' for n, _ in getattr(讀者, '待收尾', None) or [])):
        讀者.待收尾 = list(getattr(讀者, '待收尾', None) or []) + [('集合排容', {})]
    for f in 事實們:
        k = f.get('事實')
        if k == '缺數子集':
            return '【規則守門】子集缺少具體分數或數量，不猜數值'
        elif k == '全集':
            if f['量'] <= 0:
                return '【規則守門】全集數量須大於 0'
            物名 = f['物']
            總 = _記數(表, 簿, '總量', f['量'], 句號, '總人數', 物號=簿.物號(物名), 註=物名)
            _記名量(表, 物名, 總, 句號)
            結構['_登量'], 結構['_登物'] = (總, 物名)
        elif k == '子集數':
            if f['量'] < 0:
                return '【規則守門】子集數量不可為負'
            序 = len(表.查(_域, None, '子集數')) + 1
            鍵 = ('子集數', f"{f['名']}_{序}")
            _記數(表, 簿, '子集數', f['量'], 句號, f"子集_{f['名']}", 註=f"{f['名']}|{f.get('幹名') or ''}", 實體鍵=鍵)
        elif k == '交集數':
            if f['量'] < 0:
                return '【規則守門】交集數量不可為負'
            _記數(表, 簿, '交集', f['量'], 句號, '交集')
        elif k == '子集比例':
            if f['種'] == 'frac' and (f['值'] <= 0 or f['值'] > 1):
                return '【規則守門】子集分數須介於 0 與 1 之間'
            if f['種'] == 'pct' and (f['值'] <= 0 or f['值'] > F(100)):
                return '【規則守門】子集百分比須介於 0 與 100 之間'
            序 = len(表.查(_域, None, '子集比例')) + 1
            鍵 = ('子集比例', f"{f['名']}_{序}")
            註 = f"{f['種']}|{f['名']}|{f.get('幹名') or ''}|{f.get('母名') or ''}"
            _記數(表, 簿, '子集比例', f['值'], 句號, f"比例值_{f['名']}", 註=註, 實體鍵=鍵)
        elif k == '餘類宣告':
            表.記(_域, _主鍵, '餘類名', None, 句號, 註=f['名'])
    總錄 = 表.末(_域, _主鍵, '總量')
    總量名 = 總錄['量號'] if 總錄 else None
    總值 = 簿.量名.get(總量名) if 總量名 else None
    物名 = 總錄['註'] if 總錄 and 總錄.get('註') else 'unit'
    物 = 簿.物號(物名)
    變動 = True
    while 變動:
        變動 = False
        if 總量名 is not None:
            for r in 表.查(_域, None, '子集數'):
                鍵 = r['實體鍵']
                if 表.展開過('建子集數', 鍵):
                    continue
                nm = r['量號']
                val = 簿.量名[nm]
                if 總值 is not None and val > 總值:
                    return '【規則守門】子集數量不可大於總數'
                名, 幹名 = (r['註'] or '|').split('|', 1)
                _記名量(表, 名, nm, 句號)
                if 幹名:
                    _記名量(表, 幹名, nm, 句號)
                表.記(_域, _主鍵, '頂層子集', nm, 句號, 物號=物, 註=名)
                表.標展開('建子集數', 鍵)
                變動 = True
        if 總量名 is not None:
            for r in 表.查(_域, None, '子集比例'):
                鍵 = r['實體鍵']
                if 表.展開過('建子集比例', 鍵):
                    continue
                種, 名, 幹名, 母名 = (r['註'] or '|||').split('|', 3)
                母名 = 母名 or None
                if 母名 is None or 母名 == 物名:
                    母量 = 總量名
                    是頂層 = True
                else:
                    母量 = _查名量(表, 母名)
                    if 母量 is None:
                        continue
                    是頂層 = False
                比值 = 簿.量名[r['量號']]
                子量 = 簿.新量名(f'比例_{名}')
                簿.量名[子量] = None
                idx = len(新增ID)
                if 種 == 'frac':
                    fid = f'IE{句號}f{idx}'
                    簿.事實.append(('比較', fid, t, 子量, 母量, 物, '倍', 比值))
                    新增ID.append(fid)
                else:
                    fid = f'IE{句號}p{idx}'
                    簿.事實.append(('比較', fid, t, 子量, 母量, 物, '倍', 比值 / F(100)))
                    新增ID.append(fid)
                _記名量(表, 名, 子量, 句號)
                if 幹名:
                    _記名量(表, 幹名, 子量, 句號)
                s_esc = re.escape(名)
                if 是頂層:
                    表.記(_域, _主鍵, '頂層子集', 子量, 句號, 物號=物, 註=名)
                    _註冊問標(讀者, f'問頂層_{名}', [f'(?i)(?!.*\\b(?:not[a-z]*|no|without|only|both|neither|at\\s+least|remaining|rest)\\b)\\bhow\\s+many\\b.*\\b{s_esc}s?\\b'], 子量, 優先=False)
                else:
                    補量 = 簿.新量名(f'子集補_{名}')
                    簿.量名[補量] = None
                    fidc = f'IE{句號}fc{idx}'
                    簿.事實.append(('加總', fidc, t, 母量, [子量, 補量]))
                    新增ID.append(fidc)
                    _pat_terms = [f'{s_esc}(?:es|s)?']
                    for _vp in ('wear', 'play', 'study', 'speak', 'take', 'like', 'own', 'have', 'use', 'read', 'join'):
                        if 名.startswith(_vp) and len(名) > len(_vp) + 1:
                            _rest = re.escape(名[len(_vp):])
                            _pat_terms.append(f'{_vp}s?\\s+{_rest}(?:es|s)?')
                    _term_re = '(?:' + '|'.join(_pat_terms) + ')'
                    _註冊問標(讀者, f'問二層補_{名}', [f'(?i)\\bnot{_term_re}\\b', f"(?i)\\b(?:do\\s+not|does\\s+not|don't|doesn't|not|no|without)\\b.*\\b{_term_re}\\b", f"(?i)\\b{_term_re}\\b.*\\b(?:do\\s+not|does\\s+not|don't|doesn't|not|no|without)\\b"], 補量, 優先=True)
                    _註冊問標(讀者, f'問二層正_{名}', [f"(?i)(?!.*\\b(?:do\\s+not|does\\s+not|don't|doesn't|not|no|without)\\b)\\bhow\\s+many\\b.*\\b{_term_re}\\b"], 子量, 優先=True)
                    結構['_登量'], 結構['_登物'] = (子量, 物名)
                表.標展開('建子集比例', 鍵)
                變動 = True
        頂層錄 = 表.查(_域, _主鍵, '頂層子集')
        交量名 = _取量(表, '交集')
        餘名錄 = 表.末(_域, _主鍵, '餘類名')
        餘類名 = 餘名錄['註'] if 餘名錄 else None
        if 總量名 and len(頂層錄) >= 2 and 交量名 and (not 表.展開過('排容', _主鍵)):
            s1, 甲 = (頂層錄[0]['註'], 頂層錄[0]['量號'])
            s2, 乙 = (頂層錄[1]['註'], 頂層錄[1]['量號'])
            v1, v2, ab = (簿.量名.get(甲), 簿.量名.get(乙), 簿.量名.get(交量名))
            if 總值 is not None and ab > 總值 or (v1 is not None and ab > v1) or (v2 is not None and ab > v2):
                return '【規則守門】排容集合數量違反子集大小約束（交集不可大於任一集合或總數）'
            兩項和 = 簿.新量名('兩項和')
            聯集 = 簿.新量名('聯集')
            皆無 = 簿.新量名('皆無')
            僅甲 = 簿.新量名('僅甲')
            僅乙 = 簿.新量名('僅乙')
            for nm in (兩項和, 聯集, 皆無, 僅甲, 僅乙):
                簿.量名[nm] = None
            ids = [f'IE{句號}ab', f'IE{句號}u', f'IE{句號}n', f'IE{句號}oa', f'IE{句號}ob']
            簿.事實.append(('加總', ids[0], t, 兩項和, [甲, 乙]))
            簿.事實.append(('加總', ids[1], t, 兩項和, [聯集, 交量名]))
            簿.事實.append(('加總', ids[2], t, 總量名, [聯集, 皆無]))
            簿.事實.append(('加總', ids[3], t, 甲, [僅甲, 交量名]))
            簿.事實.append(('加總', ids[4], t, 乙, [僅乙, 交量名]))
            新增ID.extend(ids)
            表.標展開('排容', _主鍵)
            結構['_登量'], 結構['_登物'] = (聯集, 物名)
            _註冊問標(讀者, '問聯集', 問型.get('問聯集', []), 聯集, 優先=True)
            _註冊問標(讀者, '問皆無', 問型.get('問皆無', []), 皆無, 優先=True)
            _註冊問標(讀者, '問僅甲', [f'(?i)(?:\\bonly\\s+{re.escape(s1)}\\b|\\b{re.escape(s1)}\\s+but\\s+not\\s+{re.escape(s2)}\\b)'], 僅甲, 優先=True)
            _註冊問標(讀者, '問僅乙', [f'(?i)(?:\\bonly\\s+{re.escape(s2)}\\b|\\b{re.escape(s2)}\\s+but\\s+not\\s+{re.escape(s1)}\\b)'], 僅乙, 優先=True)
            變動 = True
        if 總量名 and 餘類名 and 頂層錄 and (交量名 is None) and (not 表.展開過('餘類', _主鍵)):
            pct_sum = F(0)
            for r in 表.查(_域, None, '子集比例'):
                種, _, _, 母名 = (r['註'] or '|||').split('|', 3)
                if 種 == 'pct' and (not 母名 or 母名 == 物名):
                    pct_sum += 簿.量名[r['量號']]
            if pct_sum >= F(100):
                return '【規則守門】互斥子集百分比總和須小於 100%'
            餘 = _記數(表, 簿, '餘類量', None, 句號, f'餘類_{餘類名}', 物號=物)
            fid = f'IE{句號}rem'
            部們 = [r['量號'] for r in 頂層錄] + [餘]
            簿.事實.append(('加總', fid, t, 總量名, 部們))
            新增ID.append(fid)
            表.標展開('餘類', _主鍵)
            結構['_登量'], 結構['_登物'] = (餘, 物名)
            rem_esc = re.escape(餘類名)
            _註冊問標(讀者, '問餘類', [f'(?i)(?!.*\\bnot\\s+{rem_esc}\\b)\\bhow\\s+many\\b.*\\b{rem_esc}s?\\b', '(?i)\\bhow\\s+many\\b.*\\b(?:remaining|rest|other)\\b'], 餘, 優先=True)
            變動 = True
        if 總量名 and len(頂層錄) == 1 and (交量名 is None) and (not 餘類名) and (not 表.展開過('單補集', _主鍵)):
            s1, 子 = (頂層錄[0]['註'], 頂層錄[0]['量號'])
            補 = _記數(表, 簿, '單補集', None, 句號, f'補集_非{s1}', 物號=物)
            fid = f'IE{句號}comp'
            簿.事實.append(('加總', fid, t, 總量名, [子, 補]))
            新增ID.append(fid)
            表.標展開('單補集', _主鍵)
            結構['_登量'], 結構['_登物'] = (補, 物名)
            s1_esc = re.escape(s1)
            _註冊問標(讀者, '問補集', [f'(?i)\\bhow\\s+many\\s+[a-z]+\\s+(?:are|do|does)\\s+not\\s+{s1_esc}s?\\b', f'(?i)\\bnot\\s+{s1_esc}s?\\b'], 補, 優先=True)
            變動 = True
    if len(表.查(_域, _主鍵, '頂層子集')) >= 2 and _取量(表, '交集') is None and (表.末(_域, _主鍵, '餘類名') is None):
        _移除問標(讀者, '問補集')
    for fid in 新增ID:
        教材.註(簿, fid, *_教)
    return None

def 收尾檢查(讀者, 項: dict):
    import 子表
    表 = 子表.取(讀者.簿)
    if len(表.查(_域, _主鍵, '頂層子集')) >= 2 and _取量(表, '交集') is None and (表.末(_域, _主鍵, '餘類名') is None):
        return '【規則守門】二集合排容題缺少交集（both）或互斥餘類宣告，無法推算聯集或皆無人數'
    return None
