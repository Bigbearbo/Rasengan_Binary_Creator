# -*- coding: utf-8 -*-
import re
import sys as _sys
from fractions import Fraction as F
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '導出成員合計', '檔': '分層\\導出成員合計.py', '階': 5, '吃': ['擁有', '速率', '方程', '式乘', '式除'], '禁': ['移轉', '增加', '減少', '購買', '賣出'], '寫': ['交卷'], '來源洞': ['train-136'], '前綴': '合計·導出成員合計', '開關': '--不要A3導出成員合計', '算': ['方程反推.展開', '份量算.積', '份量算.合計', {'式': 'Σ (v_C 或 n_C × r_C)'}], '守': ['≥2 個類別 rate(-, U, r, C)，中心詞相同且問句提到', '每個類別都要有 v_C 或 n_C；兩個都有要一致', '至少一項是導出的（n_C × r_C）', '卡上有數的事實行全部用到', '問句有合計字、沒有 more／left／each／per'], '入口': '量_正版卡全部（鏈尾 倍數合計 後）／導出成員合計.答', '註': 'A3 第二十一任；前瞻封存洞（ca94e2b1）；暫解＝問句合計的子集（各份是導出量）；小積木，四則交 份量算'}
開 = '--不要A3導出成員合計' not in _sys.argv
_合字 = re.compile('\\b(all|total|totals|altogether|combined|in all|all together|together|sum)\\b', re.I)
_群主 = {'-', '所求', '—', 'all', 'they', 'them', 'total'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '導出成員合計：開關關'}
    try:
        return _答(lines) or {'status': '拒', 'reason': '導出成員合計：不適用'}
    except EQ.拒 as e:
        return {'status': '拒', 'reason': f'導出成員合計：{e}'}

def _中心(s):
    w = EQ._格(s).split()
    return w[-1] if w else ''

def _讀(lines, 標=False):
    行 = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = EQ._切(raw[:k])
        except Exception:
            return None
        if isinstance(t, EQ.呼):
            if 標 and t.名 not in ('ask', '參考算法'):
                t = _說數.標行(t, raw)
            行.append((t, raw[k:]))
    return 行

def _答(lines):
    lines = [str(l) for l in lines]
    行0 = _讀(lines)
    if 行0 is None:
        return None
    if any((t.名 == 'equation' for t, _ in 行0)) or any((EQ._式子行位(t) is not None for t, _ in 行0)):
        lines = EQ.展開(lines)['全']
    行 = _讀(lines, 標=True)
    if 行 is None:
        return None
    asks = [(t, 尾) for t, 尾 in 行 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    m = re.search('"([^"]*)"', Q尾)
    句 = m.group(1) if m else ''
    if not isinstance(Q, EQ.呼) or Q.名 != 'have' or len(Q) < 3 or (EQ._引用位(Q) != 2):
        return None
    if not _合字.search(句) or EQ._不合字.search(句):
        return None
    U = EQ._格(Q[1])
    事實 = []
    for t, 尾 in 行:
        if t.名 in ('ask', '參考算法') or '常識' in 尾:
            continue
        fp = EQ._事實位(t)
        if fp is None:
            if any((isinstance(a, EQ.呼) for a in t)) or t.名 == 'equation':
                return None
            continue
        事實.append((t, fp))
    率 = {}
    for t, fp in 事實:
        if t.名 == 'rate' and len(t) == 4 and (fp == 2) and (EQ._格(t[1]) == U):
            C = EQ._格(t[3])
            if C in 率:
                return None
            率[C] = (_說數.數值(t[2]), t)
    if len(率) < 2:
        return None
    中心們 = {_中心(C) for C in 率}
    if len(中心們) != 1:
        return None
    中心 = 中心們.pop()
    形們 = {中心, 中心 + 's', 中心 + 'es'} | ({中心[:-1] + 'ies'} if 中心.endswith('y') else set())
    if not re.search('\\b(' + '|'.join((re.escape(w) for w in 形們)) + ')\\b', 句.lower()):
        return None
    主 = EQ._格(Q[0])
    直, 數, 用 = ({}, {}, set())
    for t, fp in 事實:
        if t.名 != 'have' or len(t) < 3 or fp != 2:
            continue
        a0, a1 = (EQ._格(t[0]), EQ._格(t[1]))
        if a0 in 率 and a1 == U:
            if a0 in 直:
                return None
            直[a0] = _說數.數值(t[2])
            用.add(id(t))
        elif a1 in 率:
            if a1 in 數:
                return None
            數[a1] = _說數.數值(t[2])
            用.add(id(t))
            if 主 not in _群主 and 主 != a0:
                return None
    if 主 not in _群主 and (not 數):
        return None
    用 |= {id(t) for _, t in 率.values()}
    if any((id(t) not in 用 for t, _ in 事實)):
        return None
    份, 式們, 導出 = ([], [], 0)
    for C, (r, _) in 率.items():
        if r <= 0:
            return None
        if C in 數:
            n = 數[C]
            if n < 0 or F(n).denominator != 1:
                return None
            v, s = 份量.積([n, r])
            if C in 直 and 直[C] != v:
                return {'status': '拒', 'reason': f'導出成員合計：{C} 直接寫 {EQ._分(直[C])} 跟 {EQ._分(n)}×{EQ._分(r)} 對不上'}
            if C in 直:
                份.append(直[C])
                式們.append(EQ._分(直[C]))
            else:
                份.append(v)
                式們.append(s)
                導出 += 1
        elif C in 直:
            份.append(直[C])
            式們.append(EQ._分(直[C]))
        else:
            return None
    if not 導出:
        return None
    合, _ = 份量.合計(份)
    式 = f"add({', '.join(式們)})"
    return 份量.成((合, 式), 導出成員合計=f'Σ {中心} 各類 {U}（導出 {導出} 項）')
