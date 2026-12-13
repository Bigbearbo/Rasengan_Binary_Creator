# -*- coding: utf-8 -*-
import re
import sys as _sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句共用 as QC
from 分層 import 份量算 as 份量
from 分層 import 方程反推 as EQ
from 分層 import 詞表 as _W
from 說式 import 數 as _說數
螺旋宣告 = {'名': '加班反解', '檔': '分層\\加班反解.py', '階': 5, '吃': ['門檻', '速率', '擁有', '式乘', '式減', '式除', '式加'], '禁': ['移轉', '增加', '減少', '購買'], '寫': ['交卷'], '來源洞': ['train-470'], '前綴': '分段·加班反解', '開關': '--不要A3加班反解', '算': ['份量算.積', '份量算.差', '份量算.除', '份量算.合計', {'式': 'T ＋ (P − T × r1) ÷ r2'}], '守': ['原句說到 overtime', '問句 how many hours／how long', '門檻、時薪、總薪各剛好一筆', '加班時薪剛好一種來源', '別的有數行 → 拒', 'P > T × r1'], '入口': '量_正版卡全部 鏈尾（時段推算合計 之後）', '註': 'A3 第二十四任；加班分段 的反解（兄弟：加班分段 正算）；小積木'}
開 = '--不要A3加班反解' not in _sys.argv
呼 = Z.呼
_錢 = set(_W.錢核心 | _W.錢複數)
_時 = {'hour', 'hours', 'hr', 'hrs'}
_問時 = re.compile('\\bhow (many hours|long)\\b', re.I)
_問別 = re.compile('\\b(more|less|fewer|difference|left|overtime hours|extra)\\b', re.I)

class 拒(Exception):
    pass

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '加班反解：開關關'}
    try:
        return _答(list(lines))
    except 拒 as e:
        return {'status': '拒', 'reason': '加班反解：' + str(e)}
    except (ZeroDivisionError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        return {'status': '拒', 'reason': '加班反解：不適用'}

def _s(w):
    return QC.單數小寫(str(w).replace('_', ' '))

def _答(lines):
    原 = _說數.源卡([str(l) for l in lines])
    原句 = ' '.join((QC.取問句(尾) for _, 尾 in 原)).lower()
    if 'overtime' not in 原句:
        raise 拒('原句沒說到 overtime')
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1:
        raise 拒('問句不是剛好一個')
    句 = ' '.join(QC.問句段(QC.取問句(asks[0][1])).split())
    if not _問時.search(句):
        raise 拒('問句不是問幾小時')
    if (m := _問別.search(句)):
        raise 拒(f'問句是別的形狀（{m.group(1)}）')
    門, 倍, 時薪, 加, 總 = ([], [], [], [], [])
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法') or QC.常識行(尾):
            continue
        if t.名 == 'threshold' and len(t) >= 3 and (_s(t[1]) in _時) and Z.是數(t[2]):
            門.append(_說數.數值(t[2]))
            if len(t) >= 4 and Z.是數(t[3]):
                倍.append(_說數.數值(t[3]))
        elif t.名 == 'rate' and len(t) >= 4 and (_s(t[1]) in _錢) and Z.是數(t[2]):
            單 = _s(t[3])
            if _s(t[0]) == 'overtime' or 單 == 'overtime hour':
                加.append(_說數.數值(t[2]))
            elif 單 in ('hour', 'regular hour'):
                時薪.append(_說數.數值(t[2]))
            else:
                raise 拒(f'錢的率讀不懂（{Z._印(t)[:40]}）')
        elif t.名 == 'have' and len(t) >= 3 and Z.是數(t[2]) and (not isinstance(t[0], 呼)):
            主, 物 = (_s(t[0]), _s(t[1]))
            if 物 in _時 and 主 in ('shift', 'week', 'day', 'workday', 'regular'):
                門.append(_說數.數值(t[2]))
            elif 物 in _錢:
                總.append(_說數.數值(t[2]))
            else:
                raise 拒(f'有數的行不是門檻／總薪（{Z._印(t)[:40]}）')
        elif any((Z.是數(x) or isinstance(x, 呼) for x in t)):
            raise 拒(f'有別的有數行（{Z._印(t)[:40]}）')
    if len(門) != 1 or len(時薪) != 1 or len(總) != 1:
        raise 拒(f'門檻／時薪／總薪不是各一筆（{len(門)}／{len(時薪)}／{len(總)}）')
    if len(加) + len(倍) != 1:
        raise 拒('加班時薪不是剛好一種來源')
    T, r1, P = (門[0], 時薪[0], 總[0])
    if 加:
        r2, r2式 = (加[0], EQ._分(加[0]))
    else:
        r2, r2式 = 份量.積([倍[0], r1])
    if T <= 0 or r1 <= 0 or r2 <= 0:
        raise 拒('門檻／時薪不是正數')
    底, 底式 = 份量.積([T, r1])
    超錢, _ = 份量.差(P, 底)
    if 超錢 <= 0:
        raise 拒('總薪沒超過門檻內的薪水（沒加班）')
    超時, _ = 份量.除(超錢, r2)
    h, _ = 份量.合計([T, 超時])
    式 = f'add({EQ._分(T)}, div(sub({EQ._分(P)}, {底式}), {r2式}))'
    r = {'status': 'ok', 'value': EQ._分(h), '式': 式, '積木': '加班反解', '依據': f'門檻 {EQ._分(T)} 小時、加班 {EQ._分(超時)} 小時'}
    return _說數.交(r, [str(l) for l in lines], h, 格式=EQ._分)
