# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction

def 開():
    return os.environ.get('英文讀解_六二摘取', '1') != '0' and '--不要讀解_六二摘取' not in sys.argv
_數詞 = 'one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty'.split()
_數 = '(?:\\d[\\d,]*|' + '|'.join(_數詞) + ')'
_摘 = {'picked': 'removed', 'picks': 'removes', 'pick': 'remove', 'harvested': 'removed', 'harvests': 'removes', 'harvest': 'remove', 'plucked': 'removed', 'plucks': 'removes', 'pluck': 'remove'}
_場 = '(?:in|on|from) (?:his|her|their|the|its|my|our) (?:[a-z]+ )?(?P<場>garden|tree|trees|farm|field|orchard|bush|bushes|plant|plants|vine|vines|patch|yard|backyard)'
_存 = re.compile('\\b(?:had|has|have|grew|grows|planted|there (?:are|were|was|is)) (?P<n>' + _數 + ') (?:ripe |red |green )?(?P<x>[a-z]+?)(?:es|s)? ' + _場, re.I)
_摘句 = re.compile('\\b(?P<v>picked|picks|pick|harvested|harvests|harvest|plucked|plucks|pluck) (?P<n>' + _數 + '|half|all)(?P<tail>[^.?!]*)', re.I)

def _句們(q):
    return [x for x in _句成.切句(q.strip()) if x]

def 觸發(q):
    s = _句們(q)
    if len(s) < 2 or not s[-1].rstrip().endswith('?'):
        return None
    身, 問 = (s[:-1], s[-1])
    存 = None
    for i, x in enumerate(身):
        m = _存.search(x)
        if m:
            存 = (i, m)
            break
    if not 存:
        return None
    x物 = 存[1].group('x').lower()
    場 = 存[1].group('場').lower()
    改 = False
    新身 = list(身)
    for j in range(存[0], len(身)):
        句 = 身[j]
        for m in list(_摘句.finditer(句)):
            if j == 存[0] and m.start() < 存[1].end():
                continue
            tail = m.group('tail').lower()
            if re.search('\\b(?:more|another|new|extra|additional)\\b', tail) or re.search('\\bfrom\\b(?! (?:it|them|the ' + re.escape(場) + '|his ' + re.escape(場) + '|her ' + re.escape(場) + '|their ' + re.escape(場) + '))', tail):
                return None
            if not re.match('\\s*(?:of them|of the ' + re.escape(x物) + '|' + re.escape(x物) + '|\\s*$|\\s+(?:yesterday|today|on|in|this|last|and)\\b)', tail + ' ') and (not tail.startswith(' ' + x物)):
                continue
            改 = True
        if 改:
            新身[j] = _摘句.sub(lambda k: _摘[k.group('v').lower()] + ' ' + k.group('n') + k.group('tail'), 句)
    if not 改:
        return None
    ql = 問.lower()
    剩 = bool(re.search('\\b(?:left|remain(?:s|ed|ing)?)\\b', ql) or re.search('\\b(?:in|on) (?:his|her|their|the|its) (?:[a-z]+ )?' + re.escape(場), ql))
    if re.search('\\b(?:picked|pick|harvested|harvest|plucked|pluck)\\b', ql):
        return None
    return (' '.join(新身 + [問]), 剩)
_場所歸屬 = re.compile('【推測】@\\S+ 是 \\S+ 的（帳上沒有場所')

def _乾淨(r):
    推 = [x for x in r.get('過程', ()) if '【推測】' in str(x) and (not _場所歸屬.search(str(x)))]
    return r.get('status') == 'ok' and r.get('value') is not None and (Fraction(str(r['value'])) >= 0) and (not 推) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) for x in r.get('過程', ()))))

def 守(q, r, 讀):
    if r.get('status') != 'ok':
        return None
    t = 觸發(q)
    if not t:
        return None
    q2, 剩 = t
    if 剩:
        r2 = 讀(q2)
        if _乾淨(r2):
            if Fraction(str(r2['value'])) == Fraction(str(r['value'])):
                return None
            return dict(r2, 過程=list(r2['過程']) + [f'（讀英文六二 摘取來源：摘取＝從存量移走，改 removed 重讀｜{q2[-200:]}）'])
    why = '讀英文六二守門·摘取來源：摘取的東西來自題目裡的存量' + ('，改寫重讀不乾淨' if 剩 else '，問句沒問剩下，摘下來的歸屬不定')
    return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': why, '過程': list(r.get('過程', ())) + [why], '通報': [why]}
if __name__ == '__main__':
    for q in sys.argv[1:]:
        print(觸發(q))
