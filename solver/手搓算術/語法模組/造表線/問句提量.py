# -*- coding: utf-8 -*-
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
_N = '(?:\\$?\\d[\\d,]*(?:\\.\\d+)?%?|one|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|half|twice)'
_問頭 = '(?:how|what|find|calculate|determine|after how|at what|in how)'

def 甲(問):
    m = re.match('^(?:If|Assuming(?: that)?|Given that|Suppose(?: that)?|Knowing that) (.+?),\\s*(?:then )?(' + _問頭 + '\\b.*)$', 問, re.I)
    if not m or not re.search('\\b' + _N + '\\b', m.group(1)):
        return ([], 問)
    子 = [x.strip() for x in re.split(',? and (?=(?:he|she|they|it|each|the|his|her|[A-Z][a-z]+|\\$?\\d)\\b)|, (?=(?:he|she|they|it|each|the|[A-Z][a-z]+)\\b)', m.group(1)) if x and x.strip()]
    q = m.group(2).strip()
    q = q[0].upper() + q[1:]
    if re.match('^(?:Find|Calculate|Determine)\\b', q):
        q = re.sub('^(?:Find|Calculate|Determine)(?: out)? (?:how|the)', lambda mm: 'How' if mm.group(0).endswith('how') else 'What is the', q)
    if not q.endswith('?'):
        q = q.rstrip('.') + '?'
    return ([x[0].upper() + x[1:].rstrip('.') + '.' for x in 子], q)

def 乙(問, 前文=''):
    m = re.search(',? (?:by|after|from|with|when|if|for) (?:[a-z]+ing )?(?:all (?:of )?)?(his|her|their) (' + _N + ' [a-z][a-z\\-]*(?: and ' + _N + ' [a-z][a-z\\-]*)*)\\?$', 問)
    if not m:
        return ([], 問)
    ms = re.search('\\b(?:will|would|does|did|do|can|could) ([A-Z][a-z]+|he|she|they)\\b', 問)
    主 = ms.group(1) if ms else None
    if 主 in ('he', 'she', 'they', None):
        名 = re.findall('\\b([A-Z][a-z]+)\\b(?= (?:has|had|have|is|was|will|wants|needs|goes|went|buys|bought|[a-z]+s)\\b)', 前文)
        if not 名:
            return ([], 問)
        主 = 名[-1]
    句 = [f'{主} has {x}.' for x in re.split(' and ', m.group(2))]
    return (句, 問[:m.start()] + '?')

def 整題(q):
    句 = 題文正規.切句(re.sub('\\s+', ' ', q).strip(), '舊一格前瞻錢數')
    if not 句 or not 句[-1].endswith(('?', '.')):
        return (q, [])
    問 = 句[-1]
    報 = []
    a, 問2 = 甲(問)
    if a:
        報.append('If 子句提成陳述')
    b, 問3 = 乙(問2, ' '.join(句[:-1]))
    if b:
        報.append('問句裡的所有格數量提成陳述')
    if not 報:
        return (q, [])
    return (' '.join(句[:-1] + a + b + [問3]), 報)
if __name__ == '__main__':
    import sys
    for x in sys.argv[1:]:
        print(整題(x))
