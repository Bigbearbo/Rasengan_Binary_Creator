# -*- coding: utf-8 -*-
from . import 對應

@對應.接('守門', '容器層')
def 空容器守門(parsed):
    from .轉換層 import 概, _單位名, 轉
    import re as _r
    from .容器層 import 空的詞

    def 頭(x):
        return _單位名(str(x).split()[-1]).rstrip('s') if isinstance(x, str) and x.strip() else ''
    有內容率 = set()
    for s in parsed:
        p = s.get('參數', [])
        if 概(s) == '速率' and len(p) >= 3:
            有內容率.add(頭(轉.拆分母(p[-1])[0]))
        elif 概(s) in ('每組', '分配') and p:
            有內容率.add(頭(p[0]))
    詞 = '|'.join(sorted(map(_r.escape, 空的詞), key=len, reverse=True))

    def f(s):
        if 概(s) not in ('擁有', '變化', '移轉'):
            return None
        p = s.get('參數', [])
        物 = p[2] if 概(s) == '移轉' and len(p) > 2 else p[1] if len(p) > 1 else None
        src = (s.get('原文') or '').lower()
        h = 頭(物)
        if not h or h not in 有內容率 or (not src) or (not isinstance(物, str)):
            return None
        if any((q in 物.lower().split() for q in 空的詞)) or any((isinstance(x, str) and any((q in x.lower().split() for q in 空的詞)) for x in p[:1])):
            return None
        m = _r.search('\\b(' + 詞 + ')\\s+(?:[a-z-]+\\s+)?' + _r.escape(h) + '(?:s|es)?\\b', src)
        if not m and any(('一' <= ch <= '鿿' for ch in h)):
            from .容器層 import 空的詞_中
            if not 物.startswith(空的詞_中):
                m = _r.search('(?:' + '|'.join(map(_r.escape, 空的詞_中)) + ')的?(?:[一-鿿]{0,2})?' + _r.escape(h), src)
        return f'空的容器被當成滿的：原文「{m.group(0)}」，卡上寫成 {物}，而 {h} 另有每個裝多少的率' if m else None
    return f

@對應.接('出題', '容器層')
def 空容器題(parsed, 語):
    g = 空容器守門(parsed)
    題 = []
    for k, s in enumerate(parsed):
        if g is None or s.get('略過') or s.get('已確認') or (not g(s)):
            continue
        原, 句, p = (s.get('原文') or '', s.get('句號'), s.get('參數', []))
        物 = p[2] if s.get('概念') == '移轉' and len(p) > 2 else p[1]
        from .閱讀測驗 import 原文寫法
        物 = 原文寫法(parsed, 物)
        if 語 == 'en':
            問 = f'Sentence #{句}: "{原}"\nDo the {物} mentioned in this sentence have anything inside them?'
            選 = {'A': ('No, they are empty, so they add no contents.', ('略過', [k])), 'B': ('Yes, they are full like the others.', ('確認', [k]))}
        else:
            問 = f'第 {句} 句：「{原}」\n這一句說的{物}裡面有裝東西嗎？'
            選 = {'A': ('沒有，是空的，不會增加內容。', ('略過', [k])), 'B': ('有，和其他的一樣是滿的。', ('確認', [k]))}
        題.append({'來源': '容器層', '句號': 句, '行': [k], '問': 問, '選項': 選})
    return 題
