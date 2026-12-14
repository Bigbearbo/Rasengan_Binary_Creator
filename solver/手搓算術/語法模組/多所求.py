# -*- coding: utf-8 -*-
import os
import re
_問頭 = re.compile('(?i)^\\s*(?:what|how|which|find|calculate|determine|compute)\\b')
_祈使問頭 = re.compile('(?i)^\\s*(?:find|calculate|determine|compute)\\b')
_接問 = re.compile('(?i)\\s*,?\\s+and\\s+(?=how\\s+(?:many|much|long|far|old)\\b)')

def 問句們(q):
    句們 = [s.strip() for s in re.split('(?<=[.?!])\\s+', q.strip()) if s.strip()]
    return [s for s in 句們 if s.endswith('?') and _問頭.match(s) or _祈使問頭.match(s)]

def 所求們(q):
    出 = []
    for s in 問句們(q):
        m = re.match('(?i)^\\s*what\\s+(?:are|were)\\s+(?:the\\s+|its\\s+|their\\s+)?(?P<並>[a-z\\- ]+?\\s+and\\s+[a-z\\- ]+?)(?:\\s+of\\s+[^?]+)?\\s*\\?$', s)
        if m and (not re.search('(?i)\\b(?:how|many|much|number)\\b', m.group('並'))):
            出 += [x.strip() for x in re.split('\\s*,\\s*|\\s+and\\s+', m.group('並')) if x.strip()]
            continue
        段們 = [p.strip() for p in _接問.split(s) if p.strip()]
        出 += 段們 if len(段們) >= 2 else [s]
    return 出

def 所求名(求):
    m = re.search('(?i)\\bhow\\s+(?:many|much)\\s+(?:more\\s+|fewer\\s+|less\\s+)?([a-z][a-z\\-]*)', 求) or re.search('(?i)\\b(?:number|amount|total|cost|price|value)\\s+of\\s+(?:the\\s+)?([a-z][a-z\\-]*)', 求)
    if m and m.group(1).lower() not in ('does', 'do', 'did', 'is', 'are', 'was', 'were', 'will', 'can', 'in', 'the'):
        return m.group(1).lower()
    return 求.strip(' ?.').lower()

def 交付檢查(q, r):
    if os.environ.get('多所求檢查', '1') == '0' or r.get('欄') != '主':
        return r
    求 = 所求們(q)
    if len(求) < 2:
        return r
    答們 = r.get('答們') or []
    if len(答們) >= len(求):
        r['所求對應'] = [{'所求': s, '名': 所求名(s), '答': str(a)} for s, a in zip(求, 答們)]
        return r
    缺 = 求[len(答們) if 答們 else 1:]
    因 = f"一問多所求沒答齊：問了 {len(求)} 個（{'、'.join(求)}），只答 {max(len(答們), 1)} 個；缺 {'、'.join(缺)}"
    r2 = dict(r, 欄='通報', 拒因=因)
    r2['步驟'] = list(r.get('步驟') or []) + [f"［多所求交付檢查］{因} → 主答欄不交（答 {r.get('答')} 進通報欄）"]
    return r2
_例 = [('A rectangle is 20 by 18. What are its area and perimeter?', 2, ['area', 'perimeter']), ('Tom has 5 apples and 3 oranges. How many apples and how many oranges does he have?', 2, ['apples', 'oranges']), ('Sue has 4 pens and 6 pencils. How many pens, and how many pencils does she have?', 2, ['pens', 'pencils']), ('Tom has 5 apples and 3 oranges. Find the number of apples. Calculate the number of oranges.', 2, ['apples', 'oranges']), ('A box has 8 red and 4 blue balls. Determine the number of red balls. How many blue balls are there?', 2, ['red', 'blue']), ('A shirt costs $12. How much do 3 shirts cost and how much change from $50?', 2, None), ('Tom has 5 apples. He buys 3 more. How many apples does he have now?', 1, None), ('Tom has 5 apples and 3 oranges. How many apples and oranges does he have in total?', 1, None), ('Find how many apples Tom has if he had 5 and bought 3.', 1, None), ('Amy bought 3 pens and 2 books. What is the total cost?', 1, None)]

def 測():
    好 = 0
    for q, 數, 名們 in _例:
        求 = 所求們(q)
        ok = len(求) == 數 and (名們 is None or [所求名(s) for s in 求] == 名們)
        好 += ok
        print(f"[{('對' if ok else '不對')}] {len(求)}（期望 {數}）{[所求名(s) for s in 求]}｜{q[:80]}")
    r = 交付檢查(_例[1][0], {'欄': '主', '答': 5, '答們': [5, 3]})
    ok = [x['名'] for x in r.get('所求對應') or []] == ['apples', 'oranges'] and [x['答'] for x in r['所求對應']] == ['5', '3']
    好 += ok
    print(f"[{('對' if ok else '不對')}] 具名對應 {r.get('所求對應')}")
    r = 交付檢查(_例[3][0], {'欄': '主', '答': 5})
    ok = r.get('欄') == '通報'
    好 += ok
    print(f"[{('對' if ok else '不對')}] 只答一個 → {r.get('欄')}｜{r.get('拒因')}")
    print(f'多所求 {好}/{len(_例) + 2}')
    return 好 == len(_例) + 2
if __name__ == '__main__':
    import sys
    if '--測' in sys.argv:
        sys.exit(0 if 測() else 1)
    q = ' '.join(sys.argv[1:])
    print([(s, 所求名(s)) for s in 所求們(q)])
