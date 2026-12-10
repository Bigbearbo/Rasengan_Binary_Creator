# -*- coding: utf-8 -*-
import os
import sys
from fractions import Fraction as F
檔位們 = ('只樹', '樹先', '主線先', '只主線', '對照')

def _樹(q):
    import 造表2 as Z
    try:
        v, 表 = Z.解(q)
    except Exception as e:
        return {'答': None, '拒因': '樹例外 ' + repr(e)[:60], '表': None, '通報': [], '走過': []}
    return {'答': v, '拒因': '' if v is not None else str(表 or '')[:80], '表': 表 if v is not None else None, '通報': list(Z.通報記), '走過': [list(x) for x in Z.走過], '列源': [(a, list(b)) for a, b in getattr(Z, '列源', [])], '句態': dict(getattr(Z, '句態記', {})), '未實現': list(getattr(Z, '未實現列', [])), '列源號': dict(getattr(Z, '列源號', {})), '原句們': list(getattr(Z, '原句們', []))}

def 事實(q, 樹=None):
    import 事實表
    樹 = 樹 or _樹(q)
    if not 樹.get('表'):
        return []
    try:
        import 三線合併 as T
        句們 = T._句們(q)
    except Exception:
        句們 = []
    源 = 來源(q, 樹['表'], 樹.get('列源'), 句們, 樹.get('列源號'), 樹.get('原句們')) if 句們 else []
    事 = 事實表.自表(樹['表'], 樹.get('列源'), 樹.get('句態'), 樹.get('未實現'), 句們, 源)
    原句們, 列源號 = (樹.get('原句們') or [], 樹.get('列源號') or {})
    if 句們 and len(原句們) == len(句們):
        子號 = {}
        for k, (子句, _行) in enumerate(樹.get('列源') or []):
            if 列源號.get(k) is not None:
                子號.setdefault(子句, 句們[列源號[k] - 1]['句號'])
        for r in 事:
            if r['句號'] is None and r['子句'] in 子號:
                r['句號'] = 子號[r['子句']]
    return 事

def _主(q):
    try:
        import 英文讀解 as E
        r = E.解(q)
    except Exception as e:
        return {'答': None, '拒因': '主線例外 ' + repr(e)[:60]}
    if isinstance(r, dict) and r.get('status') == 'ok' and (r.get('value') is not None):
        return {'答': r['value'], '拒因': '', '路由': r.get('路由'), '推測': r.get('推測')}
    return {'答': None, '拒因': str((r or {}).get('拒因') or (r or {}).get('status') or '')[:80] if isinstance(r, dict) else '主線沒回'}

def _數們(s):
    import re
    return set(re.findall('\\d+(?:\\.\\d+)?', re.sub('(?<=\\d),(?=\\d{3})', '', s)))

def 來源(q, 表, 列源, 句們, 列源號=None, 原句們=None):
    import re
    try:
        import 英文讀解 as E
        數字詞 = E.EJ.數字詞
    except Exception:

        def 數字詞(s):
            return s
    原 = [(r['句號'], 數字詞(r['原文'])) for r in 句們]
    樹到主 = {}
    if 原句們:
        if len(原句們) == len(句們):
            樹到主 = {i + 1: 句們[i]['句號'] for i in range(len(原句們))}
        else:
            for i, t0 in enumerate(原句們, 1):
                w0, n0 = (set(re.findall('[a-z]+', 數字詞(t0).lower())), _數們(數字詞(t0)))
                best, bs = (None, 0)
                for h, t in 原:
                    sc = len(n0 & _數們(t)) * 10 + len(w0 & set(re.findall('[a-z]+', t.lower())))
                    if sc > bs:
                        best, bs = (h, sc)
                樹到主[i] = best
    子句號 = {}
    for k, (子句, _行們) in enumerate(列源 or []):
        號 = (列源號 or {}).get(k)
        if 號 is not None and 樹到主.get(號) is not None:
            子句號.setdefault(子句, 樹到主[號])

    def 對(子句):
        if 子句 in 子句號:
            return 子句號[子句]
        n, w = (_數們(子句), set(re.findall('[a-z]+', 子句.lower())))
        best, bs = (None, 0)
        for h, t in 原:
            sc = len(n & _數們(t)) * 10 + len(w & set(re.findall('[a-z]+', t.lower())))
            if sc > bs:
                best, bs = (h, sc)
        return best
    行源 = {}
    for k, (子句, 行們) in enumerate(列源 or []):
        號 = (列源號 or {}).get(k)
        h = 樹到主.get(號) if 號 is not None and 樹到主.get(號) is not None else 對(子句)
        for L in 行們:
            行源.setdefault(str(L).split('#')[0].strip(), (h, 子句))
    out = []
    for i, L in enumerate((表 or '').splitlines(), 1):
        k = L.split('#')[0].strip()
        if k in 行源 and 行源[k][0] is not None:
            out.append({'line': i, 'origin': {'event_id': 行源[k][0]}, '子句': 行源[k][1]})
            continue
        m = re.search('\\bx\\d+=(\\d[\\d.]*(?:/\\d+)?)\\)', k)
        if m and (not k.startswith(('名 ', '問'))):
            v = m.group(1)
            候 = [子句 for 子句, 行們 in 列源 or [] if v in _數們(子句)]
            候 = [c for c in 候 if not any((c == a and b for a, b in 列源))] or 候
            if 候 and 對(候[0]) is not None:
                out.append({'line': i, 'origin': {'event_id': 對(候[0])}, '子句': 候[0], '晚寫': True})
    有行 = {x['line'] for x in out}
    剩列 = [i for i, L in enumerate((表 or '').splitlines(), 1) if i not in 有行 and re.search('\\bx\\d+=', L) and (not L.startswith(('名 ', '問')))]
    指過 = {x['子句'] for x in out}
    剩句 = [c for c, _b in 列源 or [] if c not in 指過 and _數們(c) and (對(c) is not None)]
    if 剩列 and len(剩列) == len(剩句):
        for i, c in zip(剩列, 剩句):
            out.append({'line': i, 'origin': {'event_id': 對(c)}, '子句': c, '晚寫': True, '配對': '順序'})
    return out

def 主驗(q, 表, 值, 列源=None, 列源號=None, 原句們=None):
    try:
        import 三線合併 as T
        句們 = T._句們(q)
        源 = 來源(q, 表, 列源, 句們, 列源號, 原句們)
        名, 格們 = T._格自表(表, None, 源) if 源 else T._格自表(表, 句們)
        句文 = {r['句號']: r['原文'] for r in 句們}
        for g in 格們:
            if g['角色'] == '問':
                g['句號'] = 句們[-1]['句號'] if 句們 else None
                g['片段'] = str(句文.get(g['句號'], '')).rstrip('?')
            elif 源:
                g['片段'] = T._片段(句文.get(g.get('句號'), ''), None if g.get('量') is None else T.F(g['量']))
            g['來源們'] = ['造表線']
            if 源 and g['角色'] != '問' and (g.get('量') is not None) and (g.get('句號') in 句文):
                try:
                    在 = T._數們(句文[g['句號']])
                    v = T.F(str(g['量']))
                    if v not in 在 and -v not in 在:
                        子 = next((x['子句'] for x in 源 if x['line'] == g.get('行')), '')
                        子數 = {T.F(x) for x in _數們(子)}
                        用 = [str(u) for u in 在 if u not in 子數] or [str(u) for u in 在 if u in 子數]
                        if 用:
                            g['句改寫'], g['用數'] = (True, 用)
                except Exception:
                    pass
        事 = {'句們': 句們, '格們': 格們, '表': 表, '名': 名, '主讀': '造表線', '主讀拒因': ''}
        核 = T._來源核對現役(事, {'格們': 格們})
        if 核.get('狀態') == '來源不符':
            return {'判': '不過', '因': '來源核對不符：' + '；'.join(核.get('問題', [])[:2])}
        有格 = {g.get('句號') for g in 格們 if g['角色'] != '問'}
        有源 = {x['origin']['event_id'] for x in 源}
        缺 = [r['句號'] for r in 句們[:-1] if r['句號'] not in 有格 and r['句號'] not in 有源 and _數們(r['原文'])]
        if 缺:
            return {'判': '不過', '因': '題身有句子沒有任何格：' + '、'.join((f'S{h}' for h in 缺))}
        複 = []
        for o in T.邏輯線(事) + T.RPG線(事):
            if o['角色'] == '約束·取整':
                continue
            if o['角色'] == '矛盾':
                return {'判': '不過', '因': f"{o['誰說']} 說矛盾：{o['主張'][:50]}"}
            if o.get('量') is not None and o['角色'] in ('一致', '執行'):
                if not _同(o['量'], 值):
                    return {'判': '不過', '因': f"{o['誰說']} 複核得 {o['量']} ≠ 樹 {值}"}
                複.append(o['誰說'])
        return {'判': '過', '因': '', '複核': 複}
    except Exception as e:
        return {'判': '沒驗', '因': '主驗例外 ' + repr(e)[:60]}

def _同(a, b):
    try:
        return F(str(a)) == F(str(b))
    except Exception:
        return str(a) == str(b)

def 解(q, 掛接=None, 對照=None):
    檔 = 掛接 or os.environ.get('造表線_掛接', '樹先')
    if 檔 not in 檔位們:
        raise ValueError('造表線_掛接 只能是 ' + '｜'.join(檔位們))
    全跑 = 檔 == '對照' or (os.environ.get('造表線_掛接對照') == '1' if 對照 is None else 對照)
    樹 = 主 = None
    if 檔 in ('只樹', '樹先', '對照') or 全跑:
        樹 = _樹(q)
    if 檔 == '只主線' or 檔 == '主線先' or 全跑 or (檔 == '樹先' and 樹['答'] is None):
        if 檔 != '只樹' or 全跑:
            主 = _主(q)
    if 檔 == '主線先' and 樹 is None and (主['答'] is None):
        樹 = _樹(q)
    驗 = None
    驗檔 = os.environ.get('造表線_驗證', '通報')
    if 樹 and 樹['答'] is not None and (驗檔 != '關'):
        驗 = 主驗(q, 樹['表'], 樹['答'], 樹.get('列源'), 樹.get('列源號'), 樹.get('原句們'))
        if 驗檔 == '擋' and 驗['判'] == '不過':
            樹 = dict(樹, 答=None, 拒因='主驗不過：' + 驗['因'])
            if 主 is None and 檔 in ('樹先', '主線先', '對照'):
                主 = _主(q)
    樹答 = 樹['答'] if 樹 else None
    主答 = 主['答'] if 主 else None
    if 檔 == '只樹':
        答, 誰 = (樹答, '樹')
    elif 檔 == '只主線':
        答, 誰 = (主答, '主線')
    elif 檔 in ('樹先', '對照'):
        答, 誰 = (樹答, '樹') if 樹答 is not None else (主答, '主線')
    else:
        答, 誰 = (主答, '主線') if 主答 is not None else (樹答, '樹')
    衝 = 樹答 is not None and 主答 is not None and (not _同(樹答, 主答))
    return {'答': 答, '誰答': 誰 if 答 is not None else None, '樹答': 樹答, '主答': 主答, '衝突': 衝, '表': 樹['表'] if 樹 else None, '樹拒因': 樹['拒因'] if 樹 else None, '主拒因': 主['拒因'] if 主 else None, '主路由': (主 or {}).get('路由'), '主驗': 驗, '通報': 樹['通報'] if 樹 else [], '走過': 樹['走過'] if 樹 else []}
if __name__ == '__main__':
    HERE = os.path.dirname(os.path.abspath(__file__))
    for p in (HERE, os.environ.get('語法模組') or os.path.dirname(HERE)):
        if p not in sys.path:
            sys.path.insert(0, p)
    r = 解(' '.join(sys.argv[1:]))
    print({k: str(v) if k in ('答', '樹答', '主答') and v is not None else v for k, v in r.items() if k != '表'})
    if r['表']:
        print(r['表'])
