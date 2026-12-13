# -*- coding: utf-8 -*-
from . import 對應

@對應.接('事實', '底層', 開關名='翻譯')
def 常識數事實(t, s):
    from .轉換層 import 概, 未知
    c, p = (概(s), s['參數'])
    if t.開.get('翻譯') and c == '預設值' and (len(p) == 2) and isinstance(p[0], str) and (p[0] not in 未知) and isinstance(p[1], str):
        t.w.記('常識數', p[1].strip().lower(), t.E(p[0]), s.get('句號'), 要用到=False)
        return True
    return None

@對應.接('所求', '底層', 開關名='翻譯')
def 底層所求(t, c, p, 率可):
    from .轉換層 import 未知, 拒
    w = t.w
    if t.開.get('翻譯') and c == '預設值' and (len(p) == 2) and (p[0] in 未知) and isinstance(p[1], str):
        if not w.有記('常識數', p[1].strip().lower()):
            raise 拒(f'沒有這個常識數：{p[1]}')
        return w.取('常識數', p[1].strip().lower())
    if t.開.get('翻譯鏈') and c == '還差' and (len(p) >= 2) and ((p[0], p[1]) in t.目標) and ((p[0], p[1]) in w.階段):
        return t.目標[p[0], p[1]] - w.量(p[0], p[1])
    return None

@對應.接('收尾', '底層', 開關名='翻譯鏈')
def 備忘都要用到(t):
    from .轉換層 import 拒
    if t.開.get('事實可不用'):
        return
    for 種, 鍵, 句號 in t.w.沒用到的備忘():
        raise 拒(f'有事實沒用到：{種}（第 {句號} 句）')
代名詞 = {'誰': ('she', 'he', 'they', 'her', 'his', 'their', 'him', 'them', 'it', 'its'), '物': ('them', 'it', 'these', 'those', 'ones', 'one', 'some', 'more', 'rest')}

@對應.接('候選格', '底層')
def 誰和物(parsed, k, s, 人, 物):
    from .原句 import 找詞
    p, 原 = (s.get('參數', []), s.get('原文') or '')
    out = []
    if not 找詞(原, p[0]) and len(人) >= 2:
        out.append(('誰', 0, 人))
    if not 找詞(原, p[1]) and len(物) >= 2:
        out.append(('物', 1, 物))
    return out

@對應.接('問法', '底層')
def 誰和物怎麼問(種, 境):
    import re
    from .閱讀測驗 import 原文寫法, L
    if 種 not in ('誰', '物'):
        return None
    parsed, p, 原, 可, 語, 題目 = (境[k] for k in ('parsed', 'p', '原', '可', '語', '題目'))
    代 = next((w for w in re.findall('[A-Za-z]+', 原) if w.lower() in 代名詞[種]), None)
    寫 = lambda x: 原文寫法(parsed, x, 題目)
    if 種 == '誰':
        問 = L(語, f'who does "{代}" refer to?', f'「{代}」指的是誰？') if 代 else L(語, f'whose {寫(p[1])} is the sentence about?', f'說的是誰的{p[1]}？')
        return (問, {x: L(語, f'"{代}" refers to {寫(x)}.', f'「{代}」指的是{x}。') if 代 else L(語, f'It is about {寫(x)}.', f'說的是{x}的。') for x in 可})
    問 = L(語, f'what does "{代}" refer to?', f'「{代}」指的是什麼？') if 代 else L(語, 'what is being counted?', '數的是什麼？')
    return (問, {x: L(語, f'"{代}" refers to the {寫(x)}.', f'「{代}」指的是{x}。') if 代 else L(語, f'The {寫(x)} are being counted.', f'數的是{x}。') for x in 可})

@對應.接('拒因題', '底層')
def 底層拒因題(parsed, why, 語='en', 題目=None):
    import re, copy
    from .閱讀測驗 import 算, 活, 模擬算, 原文寫法, L, 字母
    import re
    if '沒有這個帳' in why or '解不出' in why:
        有 = set(_帳們(parsed))

        def 參照(x):
            if isinstance(x, dict):
                p = x.get('參數', [])
                if x.get('概念') in ('擁有', '指代') and len(p) >= 2 and all((isinstance(q, str) for q in p[:2])):
                    yield (p[0], p[1])
                for q in p:
                    yield from 參照(q)
            elif isinstance(x, list):
                for q in x:
                    yield from 參照(q)
        缺 = [a for x in 活(parsed) if x.get('概念') == '問題' for a in 參照(x) if a not in 有]
        m = re.search('沒有這個帳：(.+)／(.+)$', why)
        if m or 缺:
            return _問到沒有的帳(parsed, (m.group(1).strip(), m.group(2).strip()) if m else 缺[0], 語, 題目)
        return _沒有起始(parsed, 語, 題目)
    m = re.search('同帳兩個起始：(.+)／(.+)$', why)
    if not m:
        return []
    o, i = (m.group(1).strip(), m.group(2).strip())
    行 = [k for k, x in enumerate(parsed) if x.get('概念') == '擁有' and (not x.get('略過')) and (len(x.get('參數', [])) >= 3) and (str(x['參數'][0]) == o) and (str(x['參數'][1]) == i) and ((x['參數'] + ['—'])[3] in ('起', '—', '-', None))]
    if len(行) < 2:
        return []
    k = 行[1]
    原, v = (parsed[k].get('原文') or '', parsed[k]['參數'][2])
    補 = {'總': dict(parsed[k], 參數=[o, i, v, '現在']), '加': dict(parsed[k], 概念='變化', 參數=[o, i, v, '—'])}
    果 = {}
    for 名, 行新 in 補.items():
        卡 = copy.deepcopy(parsed)
        卡[k] = copy.deepcopy(行新)
        果[名] = 模擬算(卡)[0]
    可 = [x for x in ('總', '加') if 果[x] is not None]
    if not 可:
        return []
    O, I = (原文寫法(parsed, o, 題目), 原文寫法(parsed, i, 題目))
    字 = {'總': L(語, f'It is how many {I} {O} has at that point.', f'那是{O}到那時候一共有的{I}。'), '加': L(語, f'They are extra {I} that {O} gets on top of the earlier ones.', f'那是{O}另外多出來的{I}。')}
    問 = L(語, f'In the sentence "{原}", is the number how many {I} {O} has at that point, or extra {I} added to what {O} already had?', f'在「{原}」這一句裡，那個數是{O}到那時候一共有的{I}，還是另外多出來的？')
    選 = [(字[x], ('換行', k, 補[x])) for x in 可] + [(L(語, 'Something else.', '都不是。'), ('不改',))]
    return [{'來源': '測驗', '句號': parsed[k].get('句號'), '行': [k], '型': '選', '種': '兩個數', '問': 問, '選項': dict(zip(字母, 選)), '期望': None, '模擬': 果}]

def _帳們(parsed):
    import re, copy
    from .閱讀測驗 import 算, 活, 模擬算, 原文寫法, L, 字母
    out = []
    for x in 活(parsed):
        p = x.get('參數', [])
        for 對 in [(p[0], p[1])] if x.get('概念') in ('擁有', '變化') and len(p) >= 2 else [(p[0], p[2]), (p[1], p[2])] if x.get('概念') == '移轉' and len(p) >= 3 else []:
            if all((isinstance(q, str) for q in 對)) and 對 not in out:
                out.append(對)
    return out

def _問到沒有的帳(parsed, 帳, 語, 題目):
    import re, copy
    from .閱讀測驗 import 算, 活, 模擬算, 原文寫法, L, 字母
    ki = next((k for k, x in enumerate(parsed) if x.get('概念') == '問題'), None)
    if ki is None:
        return []
    o, i = 帳

    def 換(x, 新):
        if isinstance(x, dict):
            p = x.get('參數', [])
            if x.get('概念') in ('擁有', '指代') and len(p) >= 2 and (str(p[0]) == o) and (str(p[1]) == i):
                return dict(x, 參數=[新[0], 新[1]] + list(p[2:]))
            return dict(x, 參數=[換(q, 新) for q in p])
        return [換(q, 新) for q in x] if isinstance(x, list) else x
    候 = sorted(_帳們(parsed), key=lambda a: (a[1] != i, a[0] != o))
    果, 可 = ({}, [])
    for a in 候[:8]:
        卡 = copy.deepcopy(parsed)
        卡[ki] = 換(卡[ki], a)
        v = 模擬算(卡)[0]
        果[f'{a[0]}／{a[1]}'] = v
        if v is not None and v not in [w for _, w, _ in 可]:
            可.append((a, v, 卡[ki]))
    if not 可:
        return []
    原 = parsed[ki].get('原文') or ''
    字 = lambda a: L(語, f"It asks about {原文寫法(parsed, a[0], 題目)}'s {原文寫法(parsed, a[1], 題目)}.", f'問的是{a[0]}的{a[1]}。')
    選 = [(字(a), ('換行', ki, 行)) for a, _, 行 in 可[:2]] + [(L(語, 'Something else.', '都不是。'), ('不改',))]
    問 = L(語, f'In the question "{原}", whose amount is being asked about?', f'「{原}」這個問題，問的是誰的什麼？')
    return [{'來源': '測驗', '句號': parsed[ki].get('句號'), '行': [ki], '型': '選', '種': '問誰的', '問': 問, '選項': dict(zip(字母, 選)), '期望': None, '模擬': 果}]

def _沒有起始(parsed, 語, 題目):
    import re, copy
    from .閱讀測驗 import 算, 活, 模擬算, 原文寫法, L, 字母
    有起 = {(str(x['參數'][0]), str(x['參數'][1])) for x in 活(parsed) if x.get('概念') == '擁有' and len(x.get('參數', [])) >= 3 and (x['參數'][2] not in ('？', '?'))}
    缺 = [a for a in _帳們(parsed) if a not in 有起 and any((x.get('概念') in ('變化', '移轉') and a[0] in map(str, x['參數'][:2]) and (a[1] in map(str, x['參數'][1:3])) for x in 活(parsed)))]
    ki = next((k for k, x in enumerate(parsed) if x.get('概念') == '問題'), len(parsed))
    for 組 in [[a] for a in 缺] + ([缺] if len(缺) > 1 else []):
        加 = [dict(概念='擁有', 參數=[a[0], a[1], '0', '起'], 句號=0, 原文='', 出處='問答') for a in 組]
        卡 = copy.deepcopy(parsed)
        卡[ki:ki] = 加
        v = 模擬算(卡)[0]
        if v is None:
            continue
        首 = next((x for x in 活(parsed) if x.get('概念') in ('變化', '移轉') and 組[0][0] in map(str, x['參數'][:2])), {})
        誰 = L(語, ' and '.join((原文寫法(parsed, a[0], 題目) for a in 組)), '和'.join((a[0] for a in 組)))
        I = 原文寫法(parsed, 組[0][1], 題目)
        問 = L(語, f'''Before what happens in the sentence "{首.get('原文') or ''}", did {誰} already have any {I}?''', f"在「{首.get('原文') or ''}」之前，{誰}原本有{組[0][1]}嗎？")
        選 = {'A': (L(語, f'No, {誰} had no {I} before that.', f'沒有，{誰}原本沒有。'), ('加行', ki, 加)), 'B': (L(語, f'Yes, {誰} had some {I}, but the passage does not say how many.', f'有，但是短文沒說有多少。'), ('不改',)), 'C': (L(語, 'Something else.', '都不是。'), ('不改',))}
        return [{'來源': '測驗', '句號': 首.get('句號'), '行': [], '型': '選', '種': '之前有沒有', '問': 問, '選項': 選, '期望': None, '模擬': {'一開始是 0': v}}]
    return []

@對應.接('所求', '底層')
def 極值式(t, c, p, 率可):
    if c in ('最大', '最小') and len(p) >= 2:
        from .轉換層 import 拒
        from .底層 import 式
        v = t.w.取極值([t.E(x) for x in p], '大' if c == '最大' else '小')
        if v is None:
            raise 拒(f'{c}：有一個量還算不出來，比不了')
        return 式.常(v)
    return None
