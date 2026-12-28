# -*- coding: utf-8 -*-
import re
from 讀者寫行 import 一句
_停 = '(?!(?:and|or|of|the|a|an|cost|costs|each|every|per|more|less|than|for|with|in|on)\\b)'
_物 = f'{_停}[a-z]+(?:-[a-z]+)*(?: (?:of )?{_停}[a-z]+(?:-[a-z]+)*){{0,2}}'
_尾 = '(?: (?:altogether|in total|in all|together|combined))?'
_買 = '(?:Buying|Purchasing|Ordering|Getting|Paying for)'

def 讀(句: str) -> list:
    筆 = 一句(句, '總價讀者')
    m = re.match(f'(?:The total (?:cost|price) of (?P<列一>.+?) (?:is|was)|(?:{_買} )?(?P<列二>.+?){_尾} (?:costs?|totals?|comes? to)) (?:a total of )?(?P<錢>\\$ ?\\S+|\\S+ (?P<單>dollars?|cents?)){_尾}\\.?$', 句)
    if not m:
        return []
    格 = '列一' if m['列一'] else '列二'
    起, 迄, 件們, 用 = (*m.span(格), [], set())
    for 段 in re.finditer('(.+?)(?:, and |, | and |$)', 句[起:迄]):
        a, b = (起 + 段.start(1), 起 + 段.end(1))
        n = re.match(f'(?P<數>\\S+) (?P<物>{_物})$', 句[a:b])
        if not n:
            return []
        數 = next((d for d in 筆.數 if d.位 == a and len(d.字) == len(n['數'])), None)
        if 數 is None and n['數'].lower() not in ('a', 'an') or (數 is not None and 數.值 in (None, 'x')):
            return []
        用.add(數)
        件們.append((數 if 數 is not None else '1', 筆.名(a + n.start('物'), b)))
    錢數 = next((d for d in 筆.數 if m.start('錢') <= d.位 < m.end('錢')), None)
    if 錢數 is None or 錢數.值 is None or {*筆.數} - 用 - {錢數}:
        return []
    if len(件們) < 2:
        return []
    if len({x.字.lower() for _, x in 件們}) < len(件們):
        return []
    錢 = 筆.名(*m.span('單')) if m['單'] else 筆.名(m.start('錢'), m.start('錢') + 1)
    筆.寫('總價', 件們, 錢, 錢數, 角色='合起來的價錢')
    筆.用到('價錢', 0, 起)
    筆.用到('價錢', 迄, m.start('錢'))
    筆.用到('合計', m.end('錢'), len(句.rstrip('.')))
    return 筆.行們
讀.__name__ = '總價讀者'
