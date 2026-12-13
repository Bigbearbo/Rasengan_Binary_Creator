# -*- coding: utf-8 -*-
import os
import re
import sys
_表 = [('\\bhanded (?:over )?', 'gave '), ('\\bhands (?:over )?', 'gives '), ('\\bconsumed\\b', 'ate'), ('\\bconsumes\\b', 'eats'), ('\\bdevoured\\b', 'ate'), ('\\bdiscovered\\b', 'found'), ('\\bpurchased\\b', 'bought'), ('\\bacquired\\b', 'got'), ('\\bobtained\\b', 'got'), ('\\bgathered\\b', 'collected'), ('\\bmisplaced\\b', 'lost'), ('\\bowns\\b', 'has'), ('\\b(do|does|did) ((?:[a-z]+ )?)own\\b', '\\1 \\2have'), ('\\bAfterwards?,? ', 'Later '), ('\\bafterwards?\\b', 'later'), ('\\bat (?:this|that) point\\b', 'now'), ('\\bat the moment\\b', 'now'), ('\\b(?:have|has|had) remaining\\b', None), ('\\bremaining\\?', 'left?'), ('\\bpupils\\b', 'students'), ('\\b[Ww]hat number of\\b', None), ('\\bused (?=\\$|a total of \\$|a total \\$)', 'spent '), ('\\bspent a total \\$', 'spent a total of $'), ('\\b(?<!the )every (?=(?:[a-z]+ )?[a-z]+s?\\b)(?!(?:\\d|one|two|three|four|five|six|seven|eight|nine|ten|other|day|week|month|year|hour|minute|morning|night|evening|time)\\b)', 'each ')]
_對齊 = [('\\b(?:consumed|devoured)\\b', 'ate', '\\b(?:eat|eats|ate|eaten)\\b'), ('\\bhanded\\b', 'gave', '\\b(?:give|gives|gave|given)\\b'), ('\\bdiscovered\\b', 'found', '\\b(?:find|finds|found)\\b'), ('\\bpurchased\\b', 'bought', '\\b(?:buy|buys|bought)\\b'), ('\\bgathered\\b', 'collected', '\\b(?:collect|collects|collected)\\b'), ('\\bmisplaced\\b', 'lost', '\\b(?:lose|loses|lost)\\b')]

def 入口開():
    return 開() and os.environ.get('英文讀解_五三對齊', '1') != '0' and ('--不要讀解_五三對齊' not in sys.argv)

def 對齊(q):
    m = re.search('[^.!?]*\\?\\s*$', q)
    if not m:
        return (q, [])
    身, 問 = (q[:m.start()], q[m.start():])
    用 = []
    for 樣, 換, 問樣 in _對齊:
        if re.search(問樣, 問, re.I) and re.search(樣, 身):
            身 = re.sub(樣, 換, 身)
            用.append(re.sub('\\\\b|\\(\\?:|\\)', '', 樣) + '→' + 換)
    return (身 + 問, 用)

def 開():
    return os.environ.get('英文讀解_五三同義', '1') != '0' and '--不要讀解_五三同義' not in sys.argv

def _特(m):
    s = m.group(0)
    if 'remaining' in s:
        return s.replace('remaining', 'left')
    if s.lower().startswith('what number of'):
        return ('How' if s[0] == 'W' else 'how') + ' many'
    return s

def 改寫(q):
    用 = []
    借 = re.search('\\b(?:lend|lends|lent|lending|borrow\\w*|rent\\w*|loan\\w*)\\b', q, re.I)
    for 樣, 換 in _表:
        if 借 and 'own' in 樣:
            continue
        q2 = re.sub(樣, _特 if 換 is None else 換, q)
        if q2 != q:
            用.append(re.sub('\\(\\?[<=!]+[^)]*\\)|\\\\b', '', 樣)[:30] + '→' + (換 or '（特）').replace('\\1 \\2', '').strip())
            q = q2
    return (q, 用)
