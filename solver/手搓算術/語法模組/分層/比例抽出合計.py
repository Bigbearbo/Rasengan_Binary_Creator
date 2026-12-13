# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '比例抽出合計', '檔': '分層\\比例抽出合計.py', '階': 4, '吃': ['增加', '子集', '式乘', '式加', '式常'], '禁': ['移轉', '購買', '賣出', '減少'], '寫': ['交卷'], '來源洞': ['train-2567'], '前綴': '合計·比例·比例抽出合計', '開關': '--不要C比例抽出合計', '算': ['份量算.積', '份量算.合計', {'式': 'Σ v_T × p_T'}], '守': ['所求 ask(V(主, 錢, ?))；抽出行同動詞同主、按時段 T 跟收入行一對一', '至少 2 組', '有數行沒有別的（常識 percent 行除外）'], '入口': '量_正版卡全部（鏈尾 倍前分項 後）／比例抽出合計.答', '註': 'C 第十四任；前瞻封存洞（d93c930a）；小積木，四則交 份量算'}
開 = '--不要C比例抽出合計' not in _sys.argv
_錢 = {'dollar', 'dollars', '$', 'usd', 'money', 'proceeds'}
_收動 = {'earn', 'make', 'raise', 'collect'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '比例抽出合計：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '比例抽出合計：不適用'}

def _正規(s):
    return ' '.join(str(s).lower().split())

def _數(x):
    if isinstance(x, EQ.呼):
        return None
    try:
        return _說數.數值(x)
    except Exception:
        return None

def _答(lines):
    行們 = [_說數.標行(t, raw) for _, t, raw in Z.讀行(lines)]
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)):
        return None
    Q = asks[0][0]
    if len(Q) not in (3, 4) or str(Q[2]).strip() != '?' or _正規(EQ._格(Q[1])) not in _錢 or (Q.名 in _收動):
        return None
    if len(Q) == 4 and _正規(Q[3]) not in ('total', '-', 'in total', 'altogether'):
        return None
    V, 主 = (Q.名, _正規(EQ._格(Q[0])))
    有 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and EQ._事實位(t) is not None]
    常 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and ([_正規(EQ._格(t[0])), _正規(EQ._格(t[1])), str(t[3]).strip()] == ['percent', 'whole', '-']) and (_數(t[2]) == 100)]
    抽 = {}
    for t in 有:
        if t.名 != V or _正規(EQ._格(t[0])) != 主 or EQ._事實位(t) != 2:
            continue
        x = _數(t[2])
        if x is None:
            return None
        if len(t) == 5 and _正規(t[3]) == 'percent':
            比, T = (x / 100, _正規(t[4]))
        elif len(t) == 4 and 0 < x <= 1:
            比, T = (x, _正規(t[3]))
        else:
            return None
        if not 0 < 比 <= 1 or T in 抽 or T in ('-', ''):
            return None
        抽[T] = 比
    收 = {}
    for t in 有:
        if t.名 in _收動 and len(t) == 4 and (EQ._事實位(t) == 2) and (_正規(EQ._格(t[0])) == 主) and (_正規(EQ._格(t[1])) in _錢):
            v, T = (_數(t[2]), _正規(t[3]))
            if v is None or v <= 0 or T in 收:
                return None
            收[T] = v
    if len(抽) < 2 or set(抽) != set(收):
        return None
    if len(抽) + len(收) + len(常) != len(有):
        return None
    各 = [份量.積([收[T], 抽[T]]) for T in 抽]
    合 = 份量.合計([v for v, _ in 各])
    return 份量.成((合[0], 'add(' + ', '.join((s for _, s in 各)) + ')'), 比例抽出合計=' + '.join((f'{EQ._分(收[T])}×{EQ._分(抽[T])}' for T in 抽)))
