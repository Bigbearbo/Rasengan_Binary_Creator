# -*- coding: utf-8 -*-
import re
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 時段推算合計 as QSD
螺旋宣告 = {'名': '時點加總守門', '檔': '分層\\時點加總守門.py', '階': 4, '吃': ['擁有', '增加', '倍數'], '禁': [], '寫': ['拒（查錯：時點加總）'], '來源洞': ['變形-a1十一時反a', '變形-a1十一時反b'], '前綴': '合計·時段·時點加總守門', '開關': '--不要A1時點加總守門', '守': ['問狀態（now／left）＋家族有相對前時點的推算行 → 不加總', '問句 N 段≠卡上段數 → 拒（缺資訊）'], '入口': '量_正版卡全部（家族合計欄、中間量展開 重走的家族合計）／時點加總守門.守', '註': 'A1 第十二任；外層守門，不動 家族合計／中間量展開 本體；A 情形之後該補「狀態取最後時點」積木'}
開 = '--不要A1時點加總守門' not in _sys.argv
_狀態字 = re.compile('\\b(now|left|currently|still|remain|remaining)\\b')
_多段字 = re.compile('\\b(two|three|four|five|six|seven|next|last|\\d+)\\b')

def _家族(lines):
    行們 = Z.讀行(lines)
    asks = [(t, raw) for _, t, raw in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], EQ.呼)):
        return None
    Q, 句 = (asks[0][0][0], QSD._句(asks[0][1]))
    if len(Q) != 4 or str(Q[2]).strip() != '?' or (not all((EQ._平(Q[i]) for i in (0, 1)))):
        return None
    主q, 物q = (EQ._格(Q[0]), QSD._物(Q[1]))
    家 = []
    for _, t, _r in 行們:
        if t.名 in ('ask', '參考算法') or t.名 != Q.名 or len(t) != 4:
            continue
        if not all((EQ._平(t[i]) for i in (0, 1, 3))) or QSD._物(t[1]) != 物q:
            continue
        if 主q not in ('-', '所求') and EQ._格(t[0]) != 主q:
            continue
        T = QSD._正規(t[3])
        if T in ('-', '') or not QSD._時段字.search(T):
            continue
        家.append((T, t))
    if len({T for T, _ in 家}) < 2 or len({EQ._格(t[0]) for _, t in 家}) != 1:
        return None
    return (Q, 句, 家)

def 查(lines):
    try:
        g = _家族(lines)
    except Exception:
        return None
    if g is None:
        return None
    Q, 句, 家 = g
    段 = {T for T, _ in 家}
    if Q.名 == 'have' and _狀態字.search(句) and (not QSD._合計字.search(句)):
        return f"時點加總守門：問狀態（{_狀態字.search(句).group(1)}）卻把不同時點相加（{'、'.join(sorted(段))}）［缺積木：狀態取最後時點］"
    m = QSD._N段.search(句)
    if m and (not any((_多段字.search(T) for T in 段))):
        n = QSD._數字.get(m.group(1)) or int(m.group(1))
        if n != len(段):
            return f"時點加總守門：問句 {n} 段（{m.group(0)}），卡上只有 {len(段)} 段（{'、'.join(sorted(段))}）［缺資訊］"
    return None

def _記(值, 因):
    from 分層 import 守門只報告 as _只報
    return _只報.放('時點加總', 值, 因, 積木='家族合計')

def 守(f):

    def g(lines, *a, **k):
        r = f(lines, *a, **k)
        if not 開 or not isinstance(r, dict) or r.get('status') != 'ok':
            return r
        因 = 查(list(lines))
        if 因 is None:
            return r
        if _記(r.get('value'), 因):
            from 分層 import 守門只報告 as _只報
            return _只報.附(r, [_只報.一筆('時點加總', r.get('value'), 因)])
        return {'status': '拒', 'reason': 因, '被擋值': r.get('value')}
    return g

def 答(lines):
    return 守(Z.答)(lines)

class 包模組:

    def __init__(self, m):
        self._m = m
        self.答 = 守(m.答)

    def __getattr__(self, k):
        return getattr(self._m, k)
