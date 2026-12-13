# -*- coding: utf-8 -*-
import re
嚴 = False
錢 = {'usd', 'dollar', 'money', 'cent', 'bill', 'price', 'cost', 'profit', 'budget'}
無主 = {'-', '所求', '', '?', 'none', None}
時群 = [{'left', 'end', 'remain', 'remaining', 'leftover', '最後', '末'}, {'start', '起', 'initial', 'begin', 'first', 'before'}, {'now', '現在', '-', '', 'none', None, 'total', 'all'}]
時間字 = {'left', 'end', 'start', 'after', '起', 'before', 'remain', 'initial'}

def 單(w):
    w = re.sub('[^a-z ]', '', str(w or '').lower()).strip()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('ses', 'xes', 'ches', 'shes')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def 物對(a, b):
    a, b = (單(a), 單(b))
    if not a or not b:
        return False
    if a == b or a.split()[-1] == b.split()[-1]:
        return True
    if a in 錢 and b in 錢:
        return True
    ta, tb = (set(a.split()), set(b.split()))
    return bool(ta & tb - {'of', 'the', 'a'}) or (len(a) > 4 and (a in b or b in a))

def 主類(標主, 問句):
    s = str(標主).strip().lower()
    if s in 無主:
        return '無主'
    q = ' ' + re.sub("[^a-z' ]", ' ', 問句.lower()) + ' '
    if any((f' {w} ' in q or f" {w}'s " in q for w in re.sub('^(mr|mrs|ms|dr)\\.?\\s+', '', s).split() if len(w) > 2)):
        return '問句有名'
    return '要前文'

def 主對(標主, 讀主, 類):
    r = str(讀主 or '').strip().lower()
    s = re.sub('^(mr|mrs|ms|dr)\\.?\\s+', '', str(標主).strip().lower())
    if 類 == '無主':
        return True
    if 類 == '問句有名':
        r = re.sub('^(mr|mrs|ms|dr)\\.?\\s+', '', r)
        return bool(r) and (r == s or r in s.split() or s in r.split() or r.startswith(s) or s.startswith(r))
    if 嚴:
        return r == s
    return r == s or r in ('', '-', '所求', 'none', '?', 'he', 'she', 'they', 'it', 'we', 'i', 'you')

def 時對(標時, 讀時):
    s = str(標時 or '-').strip().lower()
    r = str(讀時 or '-').strip().lower()
    if s in ('-', '', '現在', 'now'):
        if '--舊時判' in __import__('sys').argv:
            return True
        return not (r in 時群[0] or r in 時群[1] or r in ('after', 'before', 'end'))
    for g in 時群:
        if s in g:
            return r in g
    return True

def 判(標, 讀):
    類 = 主類(標['主'], 標['問句'])
    if not 讀 or not 讀[1]:
        return {'結果': '讀不出', '主類': 類, '格': None}
    格 = {'主': 主對(標['主'], 讀[0], 類), '物': 物對(標['物'], 讀[1]), '時': 時對(標['時'], 讀[2])}
    return {'結果': '對' if all(格.values()) else '錯', '主類': 類, '格': 格}
