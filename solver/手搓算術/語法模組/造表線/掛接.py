# -*- coding: utf-8 -*-
import os
import importlib
還原枝 = [('句面正規', '英文讀解_句面正規', '正規', '改寫', True), ('不動帳', '英文讀解_不動帳', '落地', '改寫', False), ('問合計', '英文讀解_問合計', '改寫', '改寫', True), ('倒裝·問句已知', '英文讀解_倒裝', '問句已知', '改寫', False), ('倒裝·正規', '英文讀解_倒裝', '正規', '改寫', True), ('放入正規', '英文讀解_放入正規', '正規', '改寫', False), ('比較正規', '英文讀解_比較正規', '整題', '改寫', True), ('同義·改寫', '英文讀解_同義', '改寫', '改寫', False), ('同義·對齊', '英文讀解_同義', '對齊', '改寫', False), ('上位', '英文讀解_上位', '改寫', '改寫', True), ('子句解壓', '英文讀解_子句解壓', '改寫', '改寫', True), ('句面還原·前置', '英文讀解_句面還原', '前置', '改寫', False), ('事件句正規', '英文讀解_事件句正規', '正規', '改寫', True), ('正規化六二', '英文讀解_正規化六二', '改寫', '改寫', False), ('背景', '英文讀解_背景', '改寫', '改寫', False), ('說法正規化', '說法正規化', '正規化', '改寫', True), ('拆解前處理', '拆解前處理', '改寫', '改寫', False), ('降解', '英文讀解_降解', '降解', '改寫', False), ('相對量', '英文讀解_相對量', '落地', '算帳', False), ('問句改寫', '英文讀解_問句', '改寫', '改寫', False), ('所求·條件拆', '掛_所求', '條件拆', '問句', False), ('所求·正規問', '掛_所求', '正規問', '問句', False), ('每份', '英文讀解_每份', '改寫', '改寫', False), ('均分隱含', '英文讀解_均分隱含', '改寫', '改寫', False), ('單純句', '英文讀解_A1八五', '改寫', '改寫', True), ('率定義句', '英文讀解_A1九三', '改寫', '改寫', True), ('六三', '英文讀解_六三', '改寫', '改寫', False), ('虛化', '英文讀解_七六虛化', '改寫', '改寫', True), ('錢幣', '英文讀解_七六錢幣', '改寫', '改寫', True), ('後備吸收', '英文讀解_後備吸收', '改寫', '改寫', False), ('合計反求', '英文讀解_七五合計', '改寫', '算帳', False), ('關係量', '英文讀解_A1八八', '改寫', '算帳', False), ('反推', '英文讀解_七一反推', '改寫', '算帳', False), ('百分', '英文讀解_七二百分', '改寫', '算帳', False), ('單位換算', '單位換算', '改寫', '算帳', False), ('平分轉每份', '平分轉每份', '改寫', '算帳', False)]
_載 = {}
if os.environ.get('造表線_概念表掃一次') == '1':
    try:
        import 概念詞 as _概
        _掃一次 = _概._掃()
        _概._掃 = lambda: _掃一次
    except Exception:
        pass

def 開著(名):
    預設 = next((d for n, _m, _f, _k, d in 還原枝 if n == 名), False)
    v = os.environ.get('造表線_掛_' + 名)
    return 預設 if v is None else v not in ('0', 'False', 'false')

def _取文(r):
    if isinstance(r, str):
        return r
    if isinstance(r, (tuple, list)):
        return next((x for x in r if isinstance(x, str)), None)
    return None

def 改寫(名, q):
    條 = next((d for d in 還原枝 if d[0] == 名), None)
    if not 條:
        return None
    _n, 模, 函, _k, _d = 條
    try:
        if 模 not in _載:
            _載[模] = importlib.import_module(模)
        q2 = _取文(getattr(_載[模], 函)(q))
    except Exception:
        return None
    if not q2 or ' '.join(q2.split()) == ' '.join(q.split()):
        return None
    return q2

def 改寫們(q, 全部=False):
    for 名, _m, _f, _k, _d in 還原枝:
        if 全部 or 開著(名):
            q2 = 改寫(名, q)
            if q2:
                yield (名, q2)
守門枝 = [('帳守恆', '帳守恆守門', '守主答', '引擎', False), ('事件所求守恆', '事件所求守恆', '守主答', '引擎', False), ('四八守', '英文讀解_四八守', '守', '讀解', False), ('四九守', '英文讀解_四九守', '守', '讀解', False), ('五二守', '英文讀解_五二守', '守', '讀解', False), ('七二容器', '英文讀解_七二容器', '守', '讀解', False)]

def 守門開著(名):
    預設 = next((d for n, _m, _f, _k, d in 守門枝 if n == 名), False)
    v = os.environ.get('造表線_守_' + 名)
    return 預設 if v is None else v not in ('0', 'False', 'false')

def 守一支(名, q, 值, 表=''):
    from fractions import Fraction
    條 = next((d for d in 守門枝 if d[0] == 名), None)
    if not 條:
        return None
    _n, 模, 函, 樣, _d = 條
    行 = [L for L in str(表 or '').splitlines() if L.strip()]
    try:
        if 模 not in _載:
            _載[模] = importlib.import_module(模)
        f = getattr(_載[模], 函)
        if 樣 == '引擎':
            r = {'欄': '主', '答': Fraction(str(值)), '路': '造表線', '步驟': list(行), '標記': [], '各路': {}, '拒因': ''}
            r2 = f(q, r, 解器=lambda x: {'欄': '拒', '答': None}) if 名 == '事件所求守恆' else f(q, r)
            if isinstance(r2, dict) and (r2.get('欄') != '主' or r2.get('答') is None or Fraction(str(r2.get('答'))) != Fraction(str(值))):
                return str(r2.get('拒因') or '改了欄或答')[:120]
        else:
            r = {'status': 'ok', '路由': '造表線', 'value': str(值), '推測': False, '過程': list(行), '拒因': ''}
            r2 = f(q, r)
            if isinstance(r2, dict) and r2.get('status') != 'ok':
                return str(r2.get('拒因') or '改成拒')[:120]
    except Exception:
        return None
    return None

def 守(q, 值, 表='', 全部=False):
    out = []
    for 名, _m, _f, _k, _d in 守門枝:
        if 全部 or 守門開著(名):
            因 = 守一支(名, q, 值, 表)
            if 因:
                out.append((名, 因))
    return out
