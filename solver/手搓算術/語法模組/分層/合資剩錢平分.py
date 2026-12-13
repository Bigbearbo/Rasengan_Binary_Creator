# -*- coding: utf-8 -*-
import re
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
import 說式 as _說式包
from 說式 import 數 as _說數
螺旋宣告 = {'名': '合資剩錢平分', '檔': '分層\\合資剩錢平分.py', '階': 4, '吃': ['擁有', '購買', '單價', '平分'], '禁': ['子集', '增加'], '寫': ['交卷'], '來源洞': ['train-3023'], '前綴': '購買·合資·合資剩錢平分', '開關': '--不要C合資剩錢平分', '算': ['份量算.合計', '份量算.差', '份量算.除', {'式': '(Σa − c) ÷ u ÷ n'}], '守': ['buy([群], 物1, c) 剛好一筆', '群裡每人 have(人, 錢, a) 剛好一筆', 'price(物2, u) 剛好一筆', 'split([群], …, evenly)', '所求 ask(get(人∈群, 物, ?)) 物中心字＝物2', '其他有數行 → 拒', '件、每人整數'], '入口': '量_正版卡全部（鏈尾 逐層剩餘分配 後）／合資剩錢平分.答', '註': 'C 第十八任；前瞻封存洞；小積木，四則交 份量算；暫解（剩錢全買一種再平分）'}
開 = '--不要C合資剩錢平分' not in _sys.argv
_錢字 = {'dollar', 'usd', 'money', '$'}
_平字 = {'evenly', 'equally', 'even', 'equal'}
_得字 = {'get', 'have', 'receive', 'got'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '合資剩錢平分：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '合資剩錢平分：不適用'}

def _正(s):
    return ' '.join(str(s).lower().split())

def _數(x):
    if isinstance(x, EQ.呼):
        return None
    try:
        return _說數.數值(x)
    except Exception:
        return None

def _群(s):
    s = _正(s)
    if not (s.startswith('[') and s.endswith(']')):
        return None
    人 = [x.strip() for x in s[1:-1].split(',') if x.strip()]
    return 人 if len(人) >= 2 and len(set(人)) == len(人) else None

def _心(s):
    s = _正(s)
    s = s.split(' of ')[-1]
    w = s.split()[-1] if s.split() else ''
    return w[:-1] if len(w) > 3 and w.endswith('s') else w

def _答(lines):
    行們 = [_說數.標行(t, raw) for _, t, raw in Z.讀行(lines)]
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)):
        return None
    Q = asks[0][0]
    if Q.名 not in _得字 or len(Q) != 3 or str(Q[2]).strip() not in ('?', '？'):
        return None
    問人, 問物 = (_正(EQ._格(Q[0])), _正(EQ._格(Q[1])))
    事 = [t for t in 行們 if t.名 not in ('ask', '參考算法')]
    買們 = [t for t in 事 if t.名 == 'buy' and len(t) >= 3 and _群(EQ._格(t[0]))]
    if len(買們) != 1:
        return None
    買 = 買們[0]
    群 = _群(EQ._格(買[0]))
    c = _數(買[2])
    if c is None or c <= 0 or (len(買) >= 4 and _正(EQ._格(買[3])) not in _錢字) or (問人 not in 群):
        return None
    錢們 = {}
    for t in 事:
        if t.名 == 'have' and len(t) >= 3 and (_正(EQ._格(t[0])) in 群) and (_正(EQ._格(t[1])) in _錢字):
            a = _數(t[2])
            if a is None or a <= 0 or _正(EQ._格(t[0])) in 錢們:
                return None
            錢們[_正(EQ._格(t[0]))] = (a, t)
    if set(錢們) != set(群):
        return None
    價們 = []
    for t in 事:
        if t.名 != 'price':
            continue
        if len(t) == 3 and _正(EQ._格(t[1])) in _錢字:
            價們.append((t, _正(EQ._格(t[0])), _數(t[2])))
        elif len(t) in (2, 3) and _數(t[1]) is not None and (len(t) == 2 or _正(EQ._格(t[2])) in _錢字):
            價們.append((t, _正(EQ._格(t[0])), _數(t[1])))
        else:
            return None
    if len(價們) != 1 or 價們[0][2] is None or 價們[0][2] <= 0:
        return None
    價t, 物2, u = 價們[0]
    if _心(物2) != _心(問物) or not _心(物2):
        return None
    分們 = [t for t in 事 if t.名 == 'split']
    if len(分們) != 1 or len(分們[0]) < 2 or _群(EQ._格(分們[0][0])) != 群 or (not any((_正(EQ._格(a)) in _平字 for a in 分們[0][1:]))):
        return None
    已用 = {id(買), id(價t), id(分們[0])} | {id(t) for _, t in 錢們.values()}
    for t in 事:
        if id(t) in 已用 or t.名 == 'count':
            continue
        if EQ._事實位(t) is not None or EQ._式子行位(t) is not None or any((isinstance(a, EQ.呼) for a in t)):
            return None
    湊, _ = 份量.合計([錢們[p][0] for p in 群])
    剩, _ = 份量.差(湊, c)
    if 剩 <= 0:
        return None
    件, _ = 份量.除(剩, u)
    if 件.denominator != 1 or 件 <= 0:
        return None
    n = len(群)
    if _說式包.開:
        from 分層 import 問句共用 as QC
        數行 = [i for i, (t, _) in enumerate(QC.卡行解析([str(l) for l in lines])) if t.名 == 'count' and len(t) >= 2 and (not any((Z.是數(x) or isinstance(x, EQ.呼) for x in t))) and ({_正(EQ._格(x)) for x in t} == set(群))]
        if len(數行) == 1:
            n = _說數.說數(len(群), ('數名', 數行[0], ()))
    每, _ = 份量.除(件, n)
    if 每.denominator != 1 or 每 <= 0:
        return None
    合式 = f"add({', '.join((EQ._分(錢們[p][0]) for p in 群))})"
    式 = f'div(div(sub({合式}, {EQ._分(c)}), {EQ._分(u)}), {len(群)})'
    r = {'status': 'ok', 'value': EQ._分(每), '式': 式, '合資剩錢平分': f"({'+'.join((EQ._分(錢們[p][0]) for p in 群))} − {EQ._分(c)}) ÷ {EQ._分(u)} ÷ {len(群)}"}
    if _說式包.開 and isinstance(每, _說數.說數):
        return _說數.交(r, [str(l) for l in lines], 每, 格式=EQ._分)
    return r
