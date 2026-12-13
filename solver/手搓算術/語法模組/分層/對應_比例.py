# -*- coding: utf-8 -*-
import sys as _sys
from . import 對應
比例常數開 = '--不要C比例常數' not in _sys.argv

@對應.接('守門', '比例層')
def 共用守門(parsed):
    from .轉換層 import 概, _單位名, 轉
    import re as _r
    from .比例層 import 共用詞
    詞 = '|'.join(map(_r.escape, 共用詞))
    組 = {}
    for s in parsed:
        p = s.get('參數', [])
        if 概(s) == '擁有' and len(p) >= 3 and isinstance(p[2], str) and isinstance(p[1], str):
            組.setdefault((s.get('句號'), p[1], p[2]), []).append(str(p[0]).lower())
    壞 = {}
    for (句, 物, v), 人 in 組.items():
        if len(人) < 2:
            continue
        src = next((s.get('原文') or '' for s in parsed if s.get('句號') == 句), '').lower()
        for i, a in enumerate(人):
            for b in 人[i + 1:]:
                m = _r.search('\\b(?:%s and %s|%s and %s)\\b[^.;,]*?\\b(?:%s)\\b[^.;,]*?\\b%s\\b' % (_r.escape(a), _r.escape(b), _r.escape(b), _r.escape(a), 詞, _r.escape(v)), src)
                if not m and any(('一' <= ch <= '鿿' for ch in a + b)):
                    from .比例層 import 共用詞_中
                    m = _r.search('(?:%s[和跟與及、]%s|%s[和跟與及、]%s)[^。；，,]*?(?:%s)[^。；，,各每]*?%s' % (_r.escape(a), _r.escape(b), _r.escape(b), _r.escape(a), '|'.join(map(_r.escape, 共用詞_中)), _r.escape(v)), src)
                    if m and _r.search('各|每人|每個人', m.group(0)):
                        m = None
                if m:
                    壞[句, 物, v] = m.group(0)

    def f(s):
        p = s.get('參數', [])
        if 概(s) == '擁有' and len(p) >= 3 and ((s.get('句號'), p[1], p[2]) in 壞):
            return f"共用的一份被記成每人各一份：原文「{壞[s.get('句號'), p[1], p[2]]}」"
        return None
    return f if 壞 else None
from . import 比例層 as R

@對應.接('事實', '比例層')
def 比例事實(t, s):
    from .轉換層 import 概, 未知, 拒
    w, c, p = (t.w, 概(s), s['參數'])
    if c == '部分整體' and len(p) == 3 and isinstance(p[1], list):
        if any((d['參數'][0] == p[0] and d['參數'][2] == p[2] for d in t.延後)):
            raise 拒(f'同一個整體有兩句部分整體：{p[0]}／{p[2]}')
        for x in p[1]:
            if isinstance(x, dict):
                raise 拒('部分整體的部分不是名字')
        if len(set(p[1])) != len(p[1]) or len(p[1]) < 2:
            raise 拒('部分整體的部分重複或不到兩個')
        t.延後.append(s)
        return True
    if c == '比例' and len(p) == 3 and isinstance(p[0], list) and isinstance(p[1], list) and (len(p[0]) == len(p[1]) >= 2):
        if t.開.get('率當量'):
            from .對應_一錢帳 import _錢字
            from .買賣層 import 錢
            p = [p[0] if not s.get('比物') else [錢 if str(x).strip().lower() in _錢字 else x for x in p[0]], p[1], 錢 if not s.get('比物') and str(p[2]).strip().lower() in _錢字 else p[2]]
        if s.get('比物'):
            R.比例(w, [w.量(p[2], x) for x in p[0]], [t.E(r) for r in p[1]])
        else:
            R.比例(w, [w.量(x, p[2]) for x in p[0]], [t.E(r) for r in p[1]])
        return True
    if t.開.get('翻譯') and c == '子集比例' and (len(p) == 3) and (p[2] not in 未知) and all((isinstance(x, str) for x in p[:2])):
        w.記('子集比例', (p[0].strip().lower(), p[1].strip().lower()), t.E(p[2]), s.get('句號'))
        return True
    if 比例常數開 and t.開.get('翻譯') and (c == '比例') and (len(p) == 3) and all((isinstance(x, str) for x in p[:2])) and (p[2] not in 未知) and (not isinstance(p[2], list)):
        w.記('比例常數', (p[0].strip().lower(), p[1].strip().lower()), t.E(p[2]), s.get('句號'), 要用到=False)
        return True
    if c in ('比較差', '比較倍') and len(p) == 4:
        甲, 乙, i, v = p
        if v in 未知:
            w.量(甲, i)
            w.量(乙, i)
        else:
            w.設(w.量(甲, i), w.量(乙, i) + t.E(v) if c == '比較差' else w.乘(t.E(v), w.量(乙, i)))
        return True
    return None

@對應.接('所求', '比例層', 開關名='翻譯')
def 比例所求(t, c, p, 率可):
    from .轉換層 import 未知, 拒
    w = t.w
    if c == '部分整體' and len(p) == 3 and isinstance(p[1], list):
        if len(set(map(str, p[1]))) != len(p[1]) or len(p[1]) < 2:
            raise 拒('部分整體的部分重複或不到兩個')
        return w.和([t.部分帳(p[0], x, p[2]) for x in p[1]])
    空 = ('—', '-', '', None)
    if t.開.get('翻譯'):
        if c == '比較差' and len(p) == 4 and (p[3] in 未知):

            def 邊(x):
                if isinstance(x, dict):
                    return t.E(x)
                if p[2] in 空 or (x, p[2]) not in w.階段:
                    raise 拒(f'沒有這個帳：{x}／{p[2]}')
                return w.量(x, p[2])
            return 邊(p[0]) - 邊(p[1])
        if c == '均分' and len(p) >= 2 and all((isinstance(x, dict) or (isinstance(x, str) and x not in 未知 and (x not in 空)) for x in p[:2])):
            return w.除(t.E(p[0]), t.E(p[1]))
        if c == '子集比例' and len(p) == 3 and (p[2] in 未知) and all((isinstance(x, str) for x in p[:2])):
            k = (p[0].strip().lower(), p[1].strip().lower())
            if not w.有記('子集比例', k):
                raise 拒(f'沒有這個比例：{p[0]}／{p[1]}')
            return w.取('子集比例', k)
        if 比例常數開 and c == '比例' and (len(p) == 3) and (p[2] in 未知) and all((isinstance(x, str) for x in p[:2])):
            k = (p[0].strip().lower(), p[1].strip().lower())
            if not w.有記('比例常數', k):
                raise 拒(f'沒有這個比例：{p[0]}／{p[1]}')
            return w.取('比例常數', k)
    if t.開.get('翻譯鏈') and c == '比例份' and (len(p) == 3) and (p[1] in 未知) and isinstance(p[0], str) and (p[0] not in ('現在', '起')) and (p[0] not in 空):
        帳 = [k for k in w.階段 if k[1] == p[0] and '｜' not in k[1]] or [k for k in w.階段 if k[0] == p[0] and '｜' not in k[1]]
        if len(帳) != 1:
            raise 拒(f'比例份的基準不明：{p[0]}（{len(帳)} 個帳）')
        return w.乘(t.E(p[2]), w.量(*帳[0]))
    if c == '比例份' and t.比例份開 and (len(p) == 3) and (p[1] in 未知) and (p[0] in ('現在', '起')) and t.當前帳:
        o, i = t.當前帳
        if (o, i) not in w.階段:
            raise 拒(f'沒有這個帳：{o}／{i}')
        return R.份(w, w.起(o, i) if p[0] == '起' else w.量(o, i), t.E(p[2]))
    return None

@對應.接('說', '比例層')
def 比例說(s, 語):
    from .說 import 式說, _概
    c, p = (_概(s), s.get('參數', []))
    if c == '比較倍' and len(p) == 4 and (p[3] not in ('？', '?')):
        return f'{p[0]} has {式說(p[3], 語)} times as many {p[2]} as {p[1]}' if 語 == 'en' else f'{p[0]}的{p[2]}是{p[1]}的 {式說(p[3], 語)} 倍'
    if c == '比較差' and len(p) == 4 and (p[3] not in ('？', '?')):
        return f'{p[0]} has {式說(p[3], 語)} more {p[2]} than {p[1]} (negative means fewer)' if 語 == 'en' else f'{p[0]}的{p[2]}比{p[1]}多 {式說(p[3], 語)}（負的就是少）'
    if c == '部分整體' and len(p) == 3 and isinstance(p[1], list):
        return f"{p[0]}'s {p[2]} are made up of: {', '.join(map(str, p[1]))}" if 語 == 'en' else f"{p[0]}的{p[2]}由這幾部分合起來：{'、'.join(map(str, p[1]))}"
    if c == '比例' and len(p) == 3 and isinstance(p[0], list):
        return f"the {p[2]} of {', '.join(map(str, p[0]))} are in the ratio {':'.join(map(str, p[1]))}" if 語 == 'en' else f"{'、'.join(map(str, p[0]))}的{p[2]}比是 {':'.join(map(str, p[1]))}"
    return None

@對應.接('出題', '比例層')
def 共用題(parsed, 語):
    g = 共用守門(parsed)
    if g is None:
        return []
    組 = {}
    for k, s in enumerate(parsed):
        if not s.get('略過') and (not s.get('已確認')) and g(s):
            組.setdefault((s.get('句號'), s['參數'][1], s['參數'][2]), []).append(k)
    題 = []
    for (句, 物, v), 行 in 組.items():
        from .閱讀測驗 import 原文寫法
        人 = [原文寫法(parsed, parsed[k]['參數'][0]) for k in 行]
        物 = 原文寫法(parsed, 物)
        原 = parsed[行[0]].get('原文') or ''
        均 = {k: {'概念': '除', '參數': [v, str(len(行))]} for k in 行}
        if 語 == 'en':
            問 = f'''Sentence #{句}: "{原}"\nIs {v} {物} the amount for {' and '.join(人)} together, or does each of them get {v}?'''
            選 = {'A': (f'Together: {v} in total for all {len(行)} of them.', ('改值', 均)), 'B': (f'Each of them gets {v}.', ('確認', 行))}
        else:
            問 = f"第 {句} 句：「{原}」\n這 {v} {物}是{'和'.join(人)}合起來的，還是每個人各 {v}？"
            選 = {'A': (f'合起來一共 {v}。', ('改值', 均)), 'B': (f'每個人各 {v}。', ('確認', 行))}
        題.append({'來源': '比例層', '句號': 句, '行': 行, '問': 問, '選項': 選})
    return 題
