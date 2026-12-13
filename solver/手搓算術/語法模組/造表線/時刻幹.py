# -*- coding: utf-8 -*-
import re
_刻 = re.compile('\\b(\\d{1,2}):(\\d{2}) ?([ap])\\.?m\\b\\.?', re.I)

def 寫(句們):
    if len(句們) < 2 or not 句們[-1].rstrip().endswith('?'):
        return None
    身, 問 = (' '.join(句們[:-1]), 句們[-1].strip())
    刻 = list(_刻.finditer(身))
    if len(刻) != 2 or _刻.search(問) or re.search('\\d', 問):
        return None
    if re.search('\\d', _刻.sub(' ', 身)):
        return None
    if re.search('\\b(?:break|breaks|pause|late|early|earlier|later|before|until|delay|delayed|twice|half|each|every|again)\\b', (身 + ' ' + 問).lower()):
        return None
    if not re.match('^How many minutes\\b', 問) or re.search('\\b(?:hours?|left|remain|more|less|longer|shorter)\\b', 問.lower()):
        return None
    (h1, m1, a1), (h2, m2, a2) = [(int(x.group(1)), int(x.group(2)), x.group(3).lower()) for x in 刻]
    if not (1 <= h1 <= 11 and 1 <= h2 <= 11 and (m1 < 60) and (m2 < 60)):
        return None
    if (a1, a2) == ('p', 'a'):
        return None
    if (h2 + (12 if a2 == 'p' else 0)) * 60 + m2 <= (h1 + (12 if a1 == 'p' else 0)) * 60 + m1:
        return None
    行 = [f"量 q1 = {h1} ; 開始的鐘點（{('下午' if a1 == 'p' else '上午')}）", f'量 q2 = {m1} ; 開始的分', f"量 q3 = {h2} ; 結束的鐘點（{('下午' if a2 == 'p' else '上午')}）", f'量 q4 = {m2} ; 結束的分', '量 k1 = 60 ; 60 minute/hour（常識）']
    起, 終 = ('q1', 'q3')
    if a1 != a2:
        行.append('量 k2 = 12 ; 下午的鐘點加 12 小時（常識）')
        終 = '( q3 + k2 )'
    行 += ['# 所求單位：minute', f'問 ( {終} * k1 + q4 ) - ( {起} * k1 + q2 )']
    return ('\n'.join(行), '時刻：結束 − 開始（鐘點×60＋分）')
