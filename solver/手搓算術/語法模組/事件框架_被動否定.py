# -*- coding: utf-8 -*-
import os
import re
import 規則語言 as 規語
節點 = '運算·否定·事件'

def 開():
    try:
        import 引擎請求開關 as 請求
        v = 請求.取('事件框架_被動否定')
    except Exception:
        v = None
    if v is None:
        v = os.environ.get('事件框架_被動否定')
    return str(v) not in ('0', 'False', 'false')
_列快 = {}

def 情態列():
    try:
        import 概念詞
        版 = (概念詞.版(), 開())
        if _列快.get('版') != 版:
            值 = 規語.值(節點, '屬性')
            預設 = (概念詞.節點們()[節點].get('槽位對應') or {}).get('屬性', '否定')
            rows = []
            for d in 概念詞._說法行(節點):
                if not 版[1] and d.get('細類') == 節點 and ('副詞情態表' not in (d.get('來源') or '')):
                    continue
                rows.append({'詞': d['詞'], '類': 值.get(d['詞'], 預設), '處理': '不進帳', '說明': f"{d['詞']} => 概念表 {節點}"})
            _列快.update(版=版, rows=rows)
        return list(_列快['rows'])
    except Exception:
        return []

def _句們(q):
    return [s for s in re.split('(?<=[.?!])\\s+(?=[A-Z$\\d])', q.strip()) if s.strip()]

def _原形(v):
    import 事件框架 as 框
    return 框._分詞原形(v) or v

def 替代否定(s):
    替 = 規語.編譯('運算·否定·替代')
    m = re.fullmatch(f'(?P<s>[A-Z][a-z]+|He|She|They) (?P<v>[a-z]+) (?P<x>[^,]+?),? (?:{替}) (?:(?P<g>[a-z]+ing) )?(?P<y>[^,.]+)\\.', s)
    if m:
        import 說法正規化 as 說
        v = (說._詞(m['g']) or {}).get('原形') or m['g'][:-3] if m['g'] else _原形(m['v'])
        return [f"{m['s']} {m['v']} {m['x']}.", f"{m['s']} did not {v} {m['y']}."]
    m = re.fullmatch(f"(?:{規語.編譯('運算·否定·替代', 不分大小寫=True)}) (?P<g>[a-z]+ing) (?P<y>[^,]+), (?P<s>he|she|they|[A-Z][a-z]+) (?P<r>.+)\\.", s)
    if m:
        import 說法正規化 as 說
        v = (說._詞(m['g']) or {}).get('原形') or m['g'][:-3]
        主 = m['s'][:1].upper() + m['s'][1:]
        return [f"{主} did not {v} {m['y']}.", f"{主} {m['r']}."]
    return [s]

def 被動施事(s, 人們):
    if len(人們) != 1 or re.search('\\bby\\b', s):
        return s
    m = re.fullmatch('(?P<d>A|An|The) (?P<n>[a-z]+(?: [a-z]+)?) (?:was|were) (?P<v>[a-z]+) (?P<r>(?:for|at|from|to|on) [^.]+)\\.', s)
    if not m or re.search(f'\\b(?:{規語.編譯(節點)})\\b', s):
        return s
    import 事件框架 as 框
    import 英文讀解_六三 as 六三
    原 = 框._分詞原形(m['v'])
    if not 原 or 六三.被動方向(框.動詞概念(原)[0]) is None:
        return s
    return f"{next(iter(人們))} {m['v']} {m['d'].lower()} {m['n']} {m['r']}."

def 正規(q):
    if not 開() or not q:
        return q
    句們 = _句們(q)
    if len(句們) < 2:
        return q
    import 事件框架 as 框
    out, 人們 = ([], set())
    for i, s in enumerate(句們):
        if i < len(句們) - 1:
            try:
                import 英文讀解_不動帳 as 不
                if 不.未開() and 不.未實現(s) == '拿':
                    continue
            except Exception:
                pass
            s = 被動施事(s, 人們)
            out += 替代否定(s)
        else:
            out.append(s)
        人們 |= {w for w in re.findall('\\b[A-Z][a-z]+\\b', s) if w not in 框._停名}
    return ' '.join(out)
