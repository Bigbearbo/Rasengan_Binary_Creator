# -*- coding: utf-8 -*-
import os
import re
import 規則語言 as _R

def 開():
    return __import__('引擎請求開關').取('讀英文四十不動帳') in (None, True, 1, '1', 'true')

def 句(t):
    if not 開():
        return None
    if _R.例外('移轉·不動帳', t):
        return None
    if _去處觀察(t):
        return None
    m = re.search('(?i)\\b(' + _R.編譯('移轉·不動帳') + ')\\s+(?:only |exactly |about |another |all )?(\\d[\\d,]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty)\\s+(?:[a-z\\-]+ ){0,2}?([a-z\\-]+)\\b', t)
    if not m:
        return None
    return (m.group(1).lower(), m.group(3).lower())

def _去處觀察(t):
    try:
        E = __import__('英文讀解')
        if not E._去處開():
            return False
        m = re.fullmatch('(?:[A-Z][a-z]+|(?:[Tt]he|[Aa]n?|[Hh]er|[Hh]is|[Tt]heir) [a-z]+|[Hh]e|[Ss]he|They) (?:\\w+ )?(?:counted|counts|saw|sees|noticed|notices|spotted|spots|observed|observes) (?P<rest>\\d[\\d,]* .+?)\\.?', t.strip())
        if not m:
            return False
        return bool(E._去處尾.fullmatch(m.group('rest')) and (not re.search('\\b(?:and|or|than|each|per|every)\\b', m.group('rest'))))
    except Exception:
        return False
_未過去 = 'spent|bought|lost|gave|sold|ate|took|paid|sent|threw|broke|left|made|won|got|lent|drank|dropped|gave away|handed|donated|traded|used|wasted|bet|tipped'
_未差點 = '\\b(?:almost|nearly)\\s+(?!doubled|tripled|halved)(?:[a-z]+ed|' + _未過去 + ')\\b'
_未計畫 = '\\b(?:was|were) (?:going|about) to\\b|\\b(?:planned|intended|meant|wanted|hoped|considered|thought about)\\b'
_未否定 = "\\b(?:decided not|chose not|did not|didn't|never|changed (?:his|her|their|my|its) minds?|decided against|forgot|could not|couldn't|was not able|wasn't able|put (?:it|them) back)\\b"

def 未開():
    return __import__('引擎請求開關').取('讀英文四七未實現') not in (False, 0, '0', 'false')

def 未實現(t):
    if not t or t.rstrip().endswith('?'):
        return None
    m = re.search('(?i),?\\s*\\bbut\\b', t)
    前, 後 = (t[:m.start()], t[m.end():]) if m else (t, '')
    差點 = re.search('(?i)' + _未差點, 前)
    計畫 = re.search('(?i)' + _未計畫, 前) and m and re.search('(?i)' + _未否定, 後)
    if not (差點 or 計畫):
        return None
    if not re.search('\\d', 前):
        return None
    if re.search('\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|half|twice)\\b', 後, re.I):
        return '留'
    if 後 and (not 差點) and (not re.search('(?i)' + _未否定, 後)):
        return None
    if 後 and 差點 and (not re.search('(?i)' + _未否定 + '|\\b(?:instead|stopped|kept|held back|walked away)\\b', 後)):
        return '留'
    return '拿'

def 落地(題):
    try:
        __import__('英文讀解_倒裝').入口原題[len(__import__('英文讀解')._引擎層)] = 題
    except Exception:
        pass
    原 = 題
    題, 未報 = _未落地(題)
    if not 開():
        return (_留積木(原, 題), 未報)
    題, 報 = _不動落地(題)
    return (_留積木(原, 題), 未報 + 報)

def _留積木(原, 新):
    if os.environ.get('四七零', '1') == '0':
        return 新
    try:
        import 關係網 as _網
        from 句子成分 import 切句
        _網.未實現記(None)
        拿 = [s for s in 切句(原.strip()) if s and s not in 新]
        if not 拿:
            return 新
        for s in 拿:
            _網.未實現加(s, '未發生（不進帳）' if 未實現(s) == '拿' else '不動帳（看／數／想要：量不進帳）')
        return _網.留標記(原, set(拿))
    except Exception:
        return 新

def _未落地(題):
    if not 未開():
        return (題, [])
    from 句子成分 import 切句
    句們 = 切句(題.strip())
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return (題, [])
    問 = 句們[-1]
    if not re.search('(?i)\\bhow (?:many|much)\\b.*\\b(?:have|has|had|left|now|remain\\w*|still|in total|altogether|end up|ends up)\\b', 問):
        return (題, [])
    留, 報 = ([], [])
    for t in 句們[:-1]:
        if 未實現(t) == '拿':
            報.append(f'未實現（{t[:60]}：沒發生，不進帳）')
            continue
        留.append(t)
    if not 報 or not 留:
        return (題, [])
    return (' '.join(留 + [問]), 報)

def _不動落地(題):
    from 句子成分 import 切句
    句們 = 切句(題.strip())
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return (題, [])
    問 = 句們[-1]
    if not re.search('(?i)\\bhow many\\b.*\\b(?:have|has|had|left|now|remain|still|in total|altogether)\\b', 問):
        return (題, [])
    留, 報 = ([], [])
    for t in 句們[:-1]:
        r = 句(t)
        if r:
            動 = r[0].split()[0]
            根 = re.sub('(?:ing|ed|es|s)$', '', 動)
            if re.search(f'(?i)\\b{re.escape(根)}', 問):
                return (題, [])
            報.append(f'不動帳（{r[0]}：量不進帳）')
            continue
        留.append(t)
    if not 報:
        return (題, [])
    return (' '.join(留 + [問]), 報)
