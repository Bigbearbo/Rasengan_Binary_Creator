# -*- coding: utf-8 -*-
from fractions import Fraction
import re
import 答案單位
import 答句
import 問什麼
import 描述搬到前面
import 集合類型

def _問物(題, 單位):
    if not 單位:
        return None
    基, 每, 分母 = 單位.partition(' per ')
    首, 分隔, 尾 = 基.partition(' all ')
    if 分隔 and 尾 and (答案單位._單(首.split()[-1]) != 首.split()[-1]):
        基 = 首
    修飾 = 集合類型._取預設().屬性修飾詞
    if 基 in 修飾:
        問 = 答案單位._問句(題).lower()
        m = re.search('\\b' + re.escape(基) + '\\s+and\\s+([a-z-]+)\\s+([a-z-]+)\\b', 問)
        if m and m[1] in 修飾 and (答案單位._單(m[2]) != m[2]):
            基 = m[2]
    return 基 + 每 + 分母

def _多問同單位(題):
    import 題文正規
    句 = 題文正規.切句(題, '縮寫合併')
    身 = ' '.join((s for s in 句 if '?' not in s))
    標 = [答案單位.問句單位(f'{身} {s}') for s in 句 if '?' in s]
    return bool(標) and all((x['狀態'] == '定' and 答案單位.同(x['單位'], 標[0]['單位']) for x in 標))

def 加顯示(題, 原):
    if 原.get('判') != '答' or 原.get('答') is None or (not 答案單位.開()):
        return 原
    值 = str(原['答'])
    r = dict(原, 單位=None, 答顯示=值, 答句=None)
    try:
        數 = Fraction(值)
    except (ValueError, ZeroDivisionError):
        return r
    if 題.count('?') > 1 and (not _多問同單位(題)):
        return r
    原題, 題 = (題, 描述搬到前面.照題(題))
    u, 源 = 答案單位.答單位(題, 原)
    if 源 == '問句':
        u = _問物(題, u)
    if not u and 原.get('量單位'):
        u, 源 = (原['量單位'], '圖量')
    if not u and (補 := 問什麼.單位(題)):
        u, 源 = (補, '問什麼')
    r.update(單位=u, 單位來源=源)
    短 = (u or '').replace('square centimeters', 'cm²').replace('square meters', 'm²').replace('cubic centimeters', 'cm³').replace('cubic meters', 'm³')
    if 短.startswith(('liters of ', 'litres of ')) and ' per ' not in 短:
        短 = 短.split()[0]
    if 數.denominator == 1 or abs(數) <= 10 ** 300:
        簡 = 答案單位.合成(數, None)
        if Fraction(簡) == 數:
            r['答顯示'] = 答案單位.合成(數, 短)
        else:
            r['答顯示'] = 值 + (' ' + 短 if 短 else '')
            return r
    else:
        r['答顯示'] = 值 + (' ' + 短 if 短 else '')
        return r
    句 = 答句.加(原題, r.copy(), 重讀=False)
    for k in ('答句', '答句自檢', '答句自檢說明'):
        if k in 句:
            r[k] = 句[k]
    if r.get('餘'):
        r['額外'] = f"餘 {r['餘']}" + (f' {u}' if u else '')
        if r.get('答句'):
            r['答句'] = r['答句'].rstrip('.') + f", with {r['餘']} left over."
    return r
