# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
_名們 = ('公倍', '重述', '價目', '總分差', '乘除', '關係量', '並列', '打', '比率', '店價', '均價', '總稱主語')

def 開(名=None):
    if os.environ.get('A1九六', '1') == '0' or '--不要A1九六' in sys.argv:
        return False
    if 名 is None:
        return True
    return os.environ.get('A1九六_' + 名, '1') != '0' and '--不要A1九六_' + 名 not in sys.argv
_工作身 = re.compile('(?i)\\b(?:pipes?|taps?|cisterns?|piece of work|(?:the|a|this|that|same) (?:work|job|task)|alone|can (?:do|complete|finish|fill|empty) (?:it|a|an|the|this|that)\\b)')
_工作問 = re.compile('(?i)\\b(?:complete|completes|finish|finishes|fill|fills|empty|empties|do it|do the|working)\\b(?=.*\\b(?:how long|hours?|days?|minutes?|weeks?)\\b)|\\b(?:how long|hours?|days?|minutes?)\\b.*\\b(?:complete|finish|fill|empty|do it|do the|working)\\b')
_缺口問 = re.compile('(?i)\\b(?:additional|extra|more)\\b|\\bneeded\\b')

def 擋公倍(全, 問):
    if not 開('公倍'):
        return None
    if _工作身.search(全) or _工作問.search(問):
        return '工作率（做完／注滿／水管）不是週期公倍'
    if _缺口問.search(問):
        return '問 additional／more needed（缺口）不是公倍'
    return None

def 去重述(主, 身):
    if not 開('重述'):
        return 主

    def _幹(w):
        w = w.lower()
        for s in ('ies', 'es', 's'):
            if w.endswith(s) and len(w) > len(s) + 2:
                return w[:-len(s)]
        return w

    def 換(m):
        n, w = (m.group(1), m.group(2))
        if re.search('(?i)(?<![\\w.$])' + re.escape(n) + ' (?:[a-z-]+ ){0,2}?' + re.escape(_幹(w)) + '[a-z]*\\b', 身):
            return w
        return m.group(0)
    新 = re.sub('(?<![\\w.$])(\\d+(?:\\.\\d+)?) ([a-z][a-z-]*)', 換, 主)
    return re.sub('\\s{2,}', ' ', 新)
總稱主語 = {'purchases', 'purchase', 'groceries', 'items', 'shopping', 'order', 'orders', 'bill', 'things', 'stuff', 'supplies'}
_店項 = "(?:one|a|an|1) ([a-z][a-z' -]*?) (?:at|for) \\$(\\d+(?:\\.\\d+)?)(?: (?:each|apiece))?"

def 店價改寫(s):
    if not 開('店價'):
        return s
    out = []
    for 句 in _句成.切句(s):
        m = re.match("(?i)^((?:a|an|the|this|that|[A-Z][a-z]+'s) (?:[a-z]+ ){0,2}?[a-z]+) (?:sells|offers|sold|offered) (.+?)\\.$", 句)
        if m:
            項 = re.split(',? and |, ', m.group(2))
            讀 = [re.fullmatch('(?i)' + _店項, x.strip()) for x in 項]
            if 讀 and all(讀):
                句 = ' and '.join((f"{('Each' if i == 0 else 'each')} {r.group(1)} costs ${r.group(2)}" for i, r in enumerate(讀))) + '.'
        out.append(句)
    return ' '.join(out)

def 全部合計(問, 身):
    if not 開('價目'):
        return False
    m = re.search('(?i)\\ball (?:of )?(?:the |her |his |their |these |those )?([a-z]+)\\b', 問)
    if not m:
        return False
    w = m.group(1).lower().rstrip('s')
    if len(w) < 3:
        return False
    return bool(re.search('(?i)\\b(?:(?:types?|kinds?|sorts?|varieties|variety|flavou?rs?) of|different|various|assorted) (?:[a-z]+ )?' + re.escape(w) + 's?\\b', 身))

def 擋總分差(問, 陳文=''):
    if not 開('總分差'):
        return None
    if re.search('(?i)\\bhow many (?:times|trips|rounds|visits)\\b', 問) and (not re.search('(?i)\\d+ (?:times|trips|rounds|visits)\\b', 陳文)):
        return '問次數（how many times），不是總減份'
    return None

def 擋乘除(背陳, 名們):
    if not 開('乘除'):
        return None
    for 名 in 名們:
        if not 名:
            continue
        h = 名.lower().rstrip('s')
        if len(h) >= 3 and re.search('(?i)\\bsome (?:[a-z]+ )?' + re.escape(h) + 's?\\b', 背陳) and (len(re.findall('(?i)\\b' + re.escape(h) + 's?\\b', 背陳)) >= 2):
            return f'背景句 some {名}（另有未知的一份）'
    return None

def 擋關係量(陳文, 問):
    if not 開('關係量'):
        return None
    if re.search('(?i)\\b(?:left with|is left|are left|was left|were left|has left|have left|had left|remains?|remained|remaining)\\b', 陳文):
        return '題身有事件結果（left with／remain），是帳本'
    if re.search('(?i)\\b(?:initially|originally|at first|to begin with|in the beginning|at the start|at the beginning)\\b', 問):
        return '問起始量（initially），是反推'
    return None

def 擋並列(全, 問):
    if not 開('並列'):
        return None
    for m in re.finditer('(?i)\\bsome (?:[a-z]+ of )?([A-Za-z0-9]+)', 全):
        w = m.group(1)
        if len(w) >= 2 and re.search('(?<![\\w])' + re.escape(w) + '(?![\\w])', 問, re.I if w.islower() else 0):
            return f'問的是未知的那一份（some … {w}）'
    return None

def 擋打(全):
    if not 開('打'):
        return None
    if re.search('(?i)\\bdozens?\\b', 全):
        return '打數換算另族'
    return None
_失 = re.compile('(?i)\\b(?:lose|loses|lost|losing|tears? out|tore out|torn out|rips? out|ripped out|gives? away|gave away|given away|throws? away|threw away|thrown away|discards?|discarded|removes?|removed|breaks?|broke|broken|damages?|damaged|ruins?|ruined|misplaces?|misplaced|drops?|dropped|spills?|spilled)\\b')
_部分 = '(?:one|a|an|two|three|four|five|six|seven|eight|nine|ten|some|half|\\d+)'

def 擋比率(q):
    if not 開('比率'):
        return None
    身 = re.sub('(?i),?\\s*(?:then )?\\b(?:how|what)\\b[^.?!]*\\?\\s*$', '', q.strip())
    m = _失.search(身)
    if m and re.match('(?i)\\s+' + _部分 + ' of (?:the|his|her|their|them|these|those|its|my|our)\\b', 身[m.end():]):
        return '題身有失去／拿走事件，骨架不讀減項'
    return None
