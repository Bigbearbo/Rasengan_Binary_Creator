# -*- coding: utf-8 -*-
import json
import os
import re
import sys
_HERE = os.path.dirname(os.path.abspath(__file__))
_已報 = set()

def _讀():
    p = os.path.join(_HERE, '介面')
    if p not in sys.path:
        sys.path.insert(0, p)
    import 提供_讀不懂 as R
    return R

def _單(w):
    w = w.lower().strip()
    for 尾, 換 in (('ies', 'y'), ('ches', 'ch'), ('shes', 'sh'), ('xes', 'x'), ('s', '')):
        if w.endswith(尾) and len(w) > len(尾) + 2:
            return w[:-len(尾)] + 換
    return w

def 併表(樹表, 表列):
    行們 = [l for l in (樹表 or '').splitlines() if l.strip()]
    名 = {}
    問文 = ' '.join((l for l in 行們 if l.startswith('問')))
    問名 = {}
    for l in 行們:
        m = re.match('名 (\\S+) = ([^;]+?)\\s*(?:;|$)', l)
        if m:
            名[_單(m.group(2))] = m.group(1)
            if re.search('\\b' + re.escape(m.group(1)) + '\\b', 問文) and ' ' in m.group(2).strip():
                問名[_單(m.group(2).split()[-1])] = m.group(1)
    名.update(問名)
    時們 = [int(m.group(1)) for l in 行們 for m in [re.match('t(\\d+)\\b', l)] if m]
    下拍 = max(時們) + 1 if 時們 else 1
    新名, 新列, 有問 = ([], [], False)
    n = 0

    def 代(m):
        nonlocal n
        w = m.group(1).strip()
        k = _單(w)
        if k not in 名:
            n += 1
            名[k] = f'幫{n}'
            類 = '人' if w[:1].isupper() else '可數 不可分'
            新名.append(f'名 幫{n} = {k} ; {類}')
        return 名[k]
    for l in 表列:
        l2 = re.sub('\\{([^}]+)\\}', 代, l)
        l2 = re.sub('^t\\+', f't{下拍}', l2)
        if l2.startswith('問'):
            有問 = True
        新列.append(l2)
    if 有問:
        行們 = [l for l in 行們 if not l.startswith('問')]
    名行 = [l for l in 行們 if l.startswith('名 ')]
    其他 = [l for l in 行們 if not l.startswith('名 ') and (not l.startswith('問'))]
    問行 = [l for l in 行們 if l.startswith('問')] + [l for l in 新列 if l.startswith('問')]
    return '\n'.join(名行 + 新名 + 其他 + [l for l in 新列 if not l.startswith('問')] + 問行)

def 主線表列(q):
    try:
        import 關係網

        def 正(s):
            return re.sub('[^a-z0-9]+', ' ', str(s).lower()).strip()
        全 = 正(q)
        們 = 關係網.句表列()
        if not 們 or sum((正(x['句']) in 全 for x in 們)) * 2 < len(們):
            return []
        return [{'句': x['句'], '線': '主線·關係網', '表列': x['表列']} for x in 們 if x['表列']]
    except Exception:
        return []

def 併表解(q, r=None):
    R = _讀()
    回們 = list(R.表列們(q) or [])
    回們 += 主線表列(q)
    if not 回們:
        return None
    try:
        import 三線_造表線 as Z
        z = Z.造表(q, [], 部分=True)
    except Exception:
        return None
    部 = z.get('部分') or {}
    樹表, 缺們 = (部.get('表'), 部.get('缺句') or [])
    if not isinstance(樹表, str) or not 缺們 or 部.get('守'):
        return None

    def 正(s):
        return re.sub('[^a-z0-9]+', ' ', str(s).lower()).strip()
    用回 = []
    for c in 缺們:
        句c, 子c = (正(c.get('句')), 正(c.get('子句')))
        x = next((x for x in 回們 if 正(x['句']) and (正(x['句']) == 句c or (子c and 子c in 正(x['句'])))), None)
        if x is None:
            return None
        if x not in 用回:
            用回.append(x)
    回們 = 用回
    列 = [l for x in 回們 for l in x['表列']]
    表 = 併表(樹表, 列)
    if not any((l.startswith('問') for l in 表.splitlines())):
        return None
    try:
        import 因果模擬 as CS
        結 = CS.模擬(表)
    except Exception:
        return None
    if len(結) != 1 or 結[0].get('判') != '答' or 結[0].get('值') is None:
        return None
    if 列 and (not any(('幫' in str(x) or any((k in str(x) for k in ('重複', '移轉', '比較', '加總', '移動'))) for x in 結[0].get('鏈') or []))):
        return None
    from fractions import Fraction
    v = Fraction(str(結[0]['值']))
    步 = [f"［讀不懂併表］{len(回們)} 句由幫手填表（{'、'.join(sorted({x['線'] for x in 回們}))}），其餘由造表線樹造表，併表交 因果模擬", *[f'表：{l}' for l in 表.splitlines()], *[f'推導：{x}' for x in (結[0].get('鏈') or [])[:6]], f'答：{v}']
    return {'欄': '主', '答': v, '路': '讀不懂併表', '步驟': 步, '標記': ['【讀不懂併表】'], '拒因': ''}

def 自動報(q, r):
    文 = '\n'.join([str(r.get('拒因') or '')] + [str(s) for s in r.get('步驟') or []])
    號們 = sorted({int(x) for x in re.findall('第 (\\d+) 句(?:讀不出|（讀了但數字沒進帳）)', 文)})
    if not 號們:
        return 0
    try:
        from 句子成分 import 切句
        句們 = 切句(q.strip())
    except Exception:
        句們 = re.split('(?<=[.?!])\\s+', q.strip())
    R = _讀()
    if not _已報:
        try:
            for l in open(R.帳檔, encoding='utf-8'):
                x = json.loads(l)
                _已報.add((x.get('對象句') or x.get('句') or '').strip())
        except Exception:
            pass
    卡詞 = ('each', 'that', 'every', 'same', 'total', 'set', 'fill', 'per', 'rate', 'rest', 'remaining', 'times', 'half', 'twice', 'average')
    n = 0
    for k in 號們:
        if not 1 <= k <= len(句們):
            continue
        s = 句們[k - 1].strip()
        if s in _已報:
            continue
        _已報.add(s)
        卡 = next((w for w in re.findall('[a-z]+', s.lower()) if w in 卡詞), '')
        R.報({'句': s, '線': '主線·拆解層', '卡點': 卡, '原因': str(r.get('拒因') or '')[:160], '權': 1})
        n += 1
    return n

def 拒後(q, r):
    try:
        import 拆句積木
        if not 拆句積木.大修開():
            return None
    except Exception:
        return None
    r2 = 併表解(q, r) if os.environ.get('讀不懂併表', '0') == '1' else None
    if r2:
        return r2
    if os.environ.get('讀不懂自動報', '1') != '0':
        try:
            自動報(q, r)
        except Exception:
            pass
    return None
