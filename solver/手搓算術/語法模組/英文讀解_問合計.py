# -*- coding: utf-8 -*-
import re
_群 = '(?:the (?:\\d+|two|three|four|five|six) (?:[a-z]+ )?[a-z]+|the (?:two|three|four|five)|they|both(?: [a-z]+)?|all (?:of )?(?:the )?[a-z]+|[A-Z][a-z]+ and [A-Z][a-z]+|[A-Z][a-z]+, [A-Z][a-z]+,? and [A-Z][a-z]+|the (?:siblings|friends|children|kids|boys|girls|brothers|sisters|students|group|team|family))'
_記 = '(?:in total|in all|altogether|all together|together|combined|total)'

def 開():
    return __import__('引擎請求開關').取('讀英文四十問合計') in (None, True, 1, '1', 'true')

def 正規(問):
    q = 問.strip()
    m = re.match('^(?:In (?:total|all), )?How many ([a-z][a-z\\- ]*?),? (?:' + _記 + ',? )?(?:did|do|does|will|would|have|has|had|can|could) (' + _群 + ') [a-z]+(?: [a-z]+)?(?: ' + _記 + ')?(?: ' + _記 + ')?\\?$', q)
    if m and re.search('\\b' + _記 + '\\b', q):
        return (f'How many {m.group(1)} are there in total?', '問合計（一群＋合計記號）')
    m = re.match('^How many ([a-z][a-z\\- ]*?) (?:did|do|does|will|would) (?:[A-Z][a-z]+|he|she|they|the [a-z]+(?: [a-z]+)?) [a-z]+ (?:in|on|during|for) ((?:[A-Z][a-z]+|the [a-z]+ [a-z]+) and (?:[A-Z][a-z]+|the [a-z]+ [a-z]+))(?: ' + _記 + ')?\\?$', q)
    if m:
        return (f'How many {m.group(1)} are there in total?', '問合計（兩個時段／地點）')
    return (問, None)

def _點名外有帳(句):
    m = re.search('(?:did|do|does|will|would|have|has|had|can|could) ((?:[A-Z][a-z]+, )*[A-Z][a-z]+,? and [A-Z][a-z]+) ', 句[-1])
    if not m:
        return False
    點名 = set(re.findall('[A-Z][a-z]+', m.group(1)))
    身 = ' '.join(句[:-1])
    if re.search('\\bThere (?:is|are|was|were) \\d', 身):
        return True
    持 = set(re.findall('\\b([A-Z][a-z]+)(?: [a-z]+ (?:the )?[a-z]+| next door)? (?:has|have|had|owns|holds) \\d', 身))
    return bool(持 - 點名)

def 改寫(題):
    import 英文讀解_比較正規 as B
    句 = re.split('(?<=[.?!]) (?=[A-Z$\\d])', re.sub('\\s+', ' ', 題).strip())
    報 = []
    if 開() and 句 and 句[-1].endswith('?'):
        問2, r = 正規(句[-1])
        if r and _點名外有帳(句):
            r = None
        if r:
            句[-1] = 問2
            報.append(r)
    q2 = ' '.join(句)
    if B.開():
        q2, r2 = B.整題(q2)
        報 += r2
    return (q2, 報) if 報 else (題, [])
