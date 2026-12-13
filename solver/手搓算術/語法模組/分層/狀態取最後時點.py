# -*- coding: utf-8 -*-
import re
import sys as _sys
from fractions import Fraction as F
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 問句共用 as QC
from 分層 import 份量算 as 份量
from 分層 import 時段推算合計 as QSD
from 分層 import 時點加總守門 as TG
螺旋宣告 = {'名': '狀態取最後時點', '檔': '分層\\狀態取最後時點.py', '階': 4, '吃': ['擁有', '增加', '倍數'], '禁': ['移轉', '減少', '購買'], '寫': ['交卷'], '來源洞': ['變形-a1十一時反a', '變形-a1十二時反c'], '前綴': '狀態·時點·狀態取最後時點', '開關': '--不要A3狀態取最後時點', '算': ['時段推算合計._段（引用代回）', '份量算.合計', '份量算.差', '份量算.積', '份量算.除', {'式': '值(最後時點)'}], '守': ['謂詞 have', '問句 now／currently／left、沒有合計字', '最後一行原句是狀態說法（had／has）', '家族外沒有別的有數行', '值 > 0、可數就要整數'], '入口': '量_正版卡全部 鏈尾（加班反解 之後）', '註': 'A3 第二十五任；時點加總守門 A 情形的補塊（守門擋相加、這塊給正答）；兄弟：家族合計（相加）、時段推算合計（事件量合計）'}
開 = '--不要A3狀態取最後時點' not in _sys.argv
_狀態句 = re.compile('\\b(had|has|have|owned|owns|own|now|still|there (?:were|was|are|is))\\b')
_問時 = {'-', '', 'now', 'currently', 'today', '所求'}

class 拒(Exception):
    pass

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '狀態取最後時點：開關關'}
    try:
        return _答(list(lines))
    except 拒 as e:
        return {'status': '拒', 'reason': '狀態取最後時點：' + str(e)}
    except (ZeroDivisionError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        return {'status': '拒', 'reason': '狀態取最後時點：不適用'}

def _答(lines):
    g = TG._家族(lines)
    if g is None:
        raise 拒('沒有同主同物多時點的家族')
    Q, 句, 家 = g
    if Q.名 != 'have':
        raise 拒('所求不是 have（不是問持有狀態）')
    句 = ' '.join(QC.問句段(句).split()) or 句
    if not TG._狀態字.search(句) or QSD._合計字.search(句):
        raise 拒('問句不是問現在的狀態（或有合計字）')
    if QSD._正規(Q[3]) not in _問時:
        raise 拒(f'所求時點不是現在（{Q[3]}）')
    家行 = {Z._印(t) for _, t in 家}
    行們 = Z.讀行(lines)
    原句 = {}
    for _, t, raw in 行們:
        if Z._印(t) in 家行:
            原句[Z._印(t)] = QSD._句(raw)
            continue
        if t.名 in ('ask', '參考算法') or QC.常識行(raw):
            continue
        if any((Z.是數(x) or isinstance(x, EQ.呼) for x in t)):
            raise 拒(f'家族外還有有數行（{Z._印(t)[:40]}）')
    T末, t末 = 家[-1]
    末句 = 原句.get(Z._印(t末), '')
    if not _狀態句.search(末句):
        raise 拒(f'最後時點的原句不是狀態說法（{末句[:40]}）')
    家鍵 = (t末.名, EQ._格(t末[0]), QSD._物(t末[1]))
    值 = {}
    for T, t in 家:
        if T in 值:
            raise 拒(f'時點重複（{T}）')
        值[T] = Z.數值(t[2]) if Z.是數(t[2]) else t[2]
    v = QSD._段(T末, 家鍵, 值, frozenset())
    if v is None:
        raise 拒('最後時點的值代不回（引用指到家族外或式子讀不懂）')
    v = F(v)
    if v <= 0 or Z.非整數不行(v, QSD._物(t末[1])):
        raise 拒(f'最後時點的值不合理（{EQ._分(v)}）')
    式 = Z._印(t末[2]) if isinstance(t末[2], EQ.呼) else EQ._分(v)
    return 份量.成((v, 式), 積木='狀態取最後時點', 依據=f'最後時點 {T末}（共 {len(家)} 個時點，不相加）')
