# -*- coding: utf-8 -*-
import os
import re
import 規則語言
_關 = ('0', 'false', 'False')

def _開():
    return os.environ.get('讀英文十七放入正規', '1') not in _關

def _單頭(x):
    w = x.split()[0]
    return w[:-1] if w.endswith('s') else w

def _開十八():
    return os.environ.get('讀英文十八場存廣', '1') not in _關

def _放入事件問(m, 問):
    from 引擎請求開關 import 取
    from 分層.詞形 import 詞組單數
    from 英文讀解 import _lem
    if 取('讀英文_放入事件問') in (False, '0', 'false'):
        return None
    if m['尾'] and (not re.fullmatch(' before (?:leaving|(?:going|heading|returning) home)', m['尾'])):
        return None
    主 = m['s2'] or m['s']
    if 主.lower() in ('he', 'she', 'they', 'it'):
        return None
    問主 = re.sub('(?i)^(?:a|an|the) ', '', 主)
    if 問主 != 主:
        問主 = 'the ' + 問主
    詞 = _lem(m['v'])
    位 = '(?:on|onto)' if m['p'] == 'on' else '(?:in|into|inside)'
    方位 = m['方位'] or m['內']
    if 方位 and (not re.fullmatch(位, 方位)):
        return None
    目標 = re.fullmatch(f"How many (?P<x>[a-z-]+(?: [a-z-]+)?) (?:did|does) {re.escape(問主)} {re.escape(詞)} {位} (?:the|this|that) {re.escape(m['c'])}\\?", 問, re.I)
    名 = 詞組單數(m['x'])
    同物 = (名, 名.split()[-1])
    if not 目標 or 詞組單數(目標['x']) not in 同物 or (m['x2'] and 詞組單數(m['x2']) not in 同物):
        return None
    return f"How many {m['x']} did {問主} put?"

def _定向放置開():
    from 引擎請求開關 import 取
    return 取('讀英文_定向放置') not in (False, '0', 'false')

def _定向放置同帳(m, 問):
    from 分層.詞形 import 詞組單數
    if not re.fullmatch(規則語言.編譯('量·支撐面場所'), m['c'].split()[-1]):
        return False
    if m['方位'] not in ('on', 'onto') or m['尾'] or (not m['x2']) or re.fullmatch('[A-Z][a-z]+', m['s']):
        return False
    存物, 放物 = (詞組單數(m['x']), 詞組單數(m['x2']))
    if 放物 != 存物 and (not (m['more'] and 放物 == 存物.split()[-1])):
        return False
    所求 = re.fullmatch(f"How many (?P<物>[a-z-]+(?: [a-z-]+)?) (?:are|were) on the {re.escape(m['c'])}(?: now)?\\?", 問, re.I)
    return bool(所求 and 詞組單數(所求['物']) == 存物)

def _場存廣(前, 問):
    存 = 規則語言.編譯('起點·場所存量動詞')
    起 = 規則語言.編譯('起點動詞')
    放 = 規則語言.編譯('移轉·放入動詞') + '|' + 規則語言.編譯('移轉·留置動詞')
    if _定向放置開():
        放 += '|sets?'
    m = re.search(f'(?P<s>\\b(?:[A-Z][a-z]+|An? [a-z]+(?: [a-z]+)?|The [a-z]+(?: [a-z]+)?)) (?:{起}|{存}) (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: [a-z]+)?(?: of [a-z]+)?) (?P<p>in|on|inside) (?P<art>a|an|the|his|her|their|its) (?P<c>[a-z]+(?: [a-z]+)?)(?:,? and|\\. (?P<s2>He|She|They|It|An? [a-z]+|The [a-z]+|[A-Z][a-z]+)) (?P<v>{放}) (?P<m>\\d+(?:\\.\\d+)?) (?P<more>more )?(?:(?P<x2>[a-z]+(?: [a-z]+)?) )??(?:(?P<內>inside)(?: it| the (?P=c))?|there|(?P<方位>into|in|on|onto) (?:it|the (?P=c)))(?P<尾>(?: [a-z]+)*)(?=\\.|$)', 前)
    if not m or (m.start() != 0 and 前[:m.start()].strip()):
        return (前, 問)
    c, x, x2 = (m.group('c'), m.group('x'), m.group('x2'))
    定向放置 = m['v'] in ('set', 'sets')
    if 定向放置 and (not _定向放置同帳(m, 問)):
        return (前, 問)
    事件問 = _放入事件問(m, 問) if not 定向放置 and 前[m.end():] == '.' and (not m.start()) else None
    if not 事件問 and (not re.search(f'\\b(?:in|inside|on) (?:the|that|this) {re.escape(c)}\\b', 問, re.I)):
        return (前, 問)
    if x2 and _單頭(x2.split()[-1]) != _單頭(x.split()[-1]):
        return (前, 問)
    if m.group('尾') and (not re.fullmatch('(?: (?:before|after|when|while) [a-z]+(?: [a-z]+)*)', m.group('尾'))):
        return (前, 問)
    s2 = m['s'] if (m['s2'] or '').lower() in ('he', 'she', 'they') else m['s2'] or m['s']
    v = 'puts' if re.fullmatch(規則語言.編譯('移轉·留置動詞'), m.group('v'), re.I) else m.group('v')
    if 定向放置:
        v = 'put' if m['v'] == 'set' else 'puts'
    return (f"There are {m.group('n')} {x} {m.group('p')} {m.group('art')} {c}. {s2} {v} {m.group('m')} {m.group('more') or ''}{x} into the {c}" + 前[m.end():], 事件問 or 問)

def 正規(q):
    if not _開():
        return q
    from 英文讀解 import _四二容器 as 容
    放 = 規則語言.編譯('移轉·放入動詞')
    起 = 規則語言.編譯('起點動詞')
    句們 = re.split('(?<=[.!?])\\s+', q.strip())
    if len(句們) >= 2:
        問 = 句們[-1]

        def 場存(m):
            c = m.group('c')
            if not re.search(f'\\b(?:in|inside) (?:the|that|this) {re.escape(c)}\\b', 問, re.I):
                return m.group(0)
            x, x2 = (m.group('x'), m.group('x2'))
            if _單頭(x) != _單頭(x2):
                return m.group(0)
            return f"There are {m.group('n')} {x} in {m.group('art')} {c}. {m.group('s')} {m.group('v')} {m.group('m')} {m.group('more') or ''}{x} into the {c}"
        前 = ' '.join(句們[:-1])
        新 = re.sub(f'(?P<s>\\b(?:[A-Z][a-z]+|An? [a-z]+|The [a-z]+)) (?:{起}|has|had) (?P<n>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+(?: of [a-z]+)?) in (?P<art>a|an|the|his|her|their) (?P<c>{容})(?:,? and|\\. (?:He|She|They|(?P=s))) (?P<v>{放}) (?P<m>\\d+(?:\\.\\d+)?) (?P<more>more )?(?P<x2>[a-z]+(?: of [a-z]+)?) (?:into|in) (?:it|the (?P=c))\\b', 場存, 前)
        if 新 == 前 and _開十八():
            新, 問 = _場存廣(前, 問)
        if 新 != 前:
            q = 新 + ' ' + 問
    q = re.sub(f'\\b({放}) (\\d+(?:\\.\\d+)? [a-z]+(?: of [a-z]+)?) (into|in) an? (?:empty|new) ({容})\\b', '\\1 \\2 \\3 a \\4', q)
    return _場所受方(q, 放)

def _場所受方(q, 放):
    if os.environ.get('讀英文二十二場所受方') in _關:
        return q
    句們 = re.split('(?<=[.!?])\\s+', q.strip())
    if len(句們) < 2:
        return q
    問, 前們 = (句們[-1], 句們[:-1])
    if re.search('\\b(?:has|had|have|owns|owned) \\d', ' '.join(前們)):
        return q
    C們 = set(re.findall('(?i)\\bthe ([a-z]+) (?:had|has|have|holds?|held|contains?|contained)\\b', 問)) | set(re.findall('(?i)\\b(?:on|in|inside) the ([a-z]+)\\b', 問))
    if not C們:
        return q
    from 英文讀解 import _lem
    import 英文讀解_六三 as _六三

    def 放動(v):
        if re.fullmatch(放, v, re.I):
            return True
        return any((d.get('概念') == '移轉' and str((d.get('槽位對應') or {}).get('收方', '')).startswith('to 的受詞') and str((d.get('槽位對應') or {}).get('給方', '')).startswith('外界') for d in _六三.查概念(_lem(v))))
    已立, 改 = (set(), False)
    for i, t in enumerate(前們):
        m = re.search('(?P<s>\\b(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|I|[Ww]e))(?: [a-z]+ly)? (?P<v>[a-z]+) (?P<n>\\d+(?:\\.\\d+)?) (?P<more>more )?(?P<x>[a-z]+) (?P<p>on|onto|to|into|in) the (?:same )?(?P<c>[a-z]+)(?P<尾>[.!]?)$', t)
        if not m or m.group('c') not in C們 or (not 放動(m.group('v'))):
            if any((re.search(f'\\bthe {c}\\b', t) for c in C們)):
                已立 |= {c for c in C們 if re.search(f'\\b(?:on|in|into|onto) the {c}\\b', t)}
            continue
        c, 頭 = (m.group('c'), t[:m.start()])
        if c not in 已立:
            p = 'on' if m.group('p') in ('on', 'onto') else 'in'
            be = 'are' if re.fullmatch('[a-z]+s', m.group('v')) else 'were'
            新 = f"{頭}{('there' if 頭.strip() else 'There')} {be} {m.group('n')} {m.group('x')} {p} the {c}."
            已立.add(c)
        else:
            新 = f"{頭}{m.group('n')} more {m.group('x')} were added to the {c}."
        前們[i] = 新[:1].upper() + 新[1:]
        改 = True
    return ' '.join(前們 + [問]) if 改 else q
