# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
from 查詢帳_入口 import 記帳 as _記帳
_佔位 = ('Pat', 'Kim', 'Lee', 'Sam', 'Max')
_功能字 = {'of', 'in', 'on', 'at', 'with', 'and', 'or', 'for', 'to', 'from', 'by', 'that', 'which', 'who', 'is', 'was', 'are', 'were', 'has', 'had', 'have', 'will', 'can', 'could', 'would', 'should', 'did', 'does', 'do', 'be', 'been', 'the', 'a', 'an', 'some', 'total', 'number', 'certain', 'few', 'lot', 'couple', 'group', 'pair', 'dozen', 'set', 'piece', 'bag', 'box', 'jar', 'pack', 'bunch', 'basket', 'crate', 'carton', 'bottle', 'can', 'cup', 'glass', 'bowl', 'plate', 'packet', 'case', 'tank', 'pool'}
_時間字 = {'day', 'week', 'month', 'year', 'hour', 'minute', 'second', 'morning', 'afternoon', 'evening', 'night', 'weekend', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'price', 'cost', 'sum', 'difference', 'average', 'ratio', 'rate', 'speed', 'distance', 'area', 'perimeter', 'length', 'width', 'height', 'weight', 'product', 'answer', 'result', 'question', 'problem', 'first', 'second', 'third', 'last', 'next', 'other', 'same', 'rest', 'remaining'}
_動詞 = {'has', 'had', 'have', 'is', 'was', 'sold', 'sells', 'made', 'makes', 'bought', 'buys', 'gave', 'gives', 'received', 'receives', 'collected', 'collects', 'earned', 'earns', 'charges', 'charged', 'spent', 'spends', 'used', 'uses', 'needs', 'needed', 'produced', 'produces', 'baked', 'bakes', 'ordered', 'orders', 'paid', 'pays', 'lost', 'loses', 'gained', 'gains', 'grew', 'grows', 'planted', 'plants', 'harvested', 'harvests', 'hired', 'hires', 'raised', 'raises', 'donated', 'donates', 'got', 'gets', 'contains', 'contained', 'holds', 'held', 'can', 'will', 'travels', 'traveled', 'travelled', 'drove', 'drives', 'flew', 'flies', 'ran', 'runs', 'ate', 'eats', 'picked', 'picks', 'caught', 'catches', 'laid', 'lays', 'started', 'starts', 'began', 'begins', 'opened', 'opens', 'served', 'serves', 'offers', 'offered', 'consists', 'includes', 'included', 'packed', 'packs', 'shipped', 'ships', 'delivered', 'delivers', 'printed', 'prints', 'built', 'builds', 'wants', 'wanted', 'plans', 'planned', 'decided', 'decides', 'already', 'currently', 'also', 'just', 'only', 'recently', 'usually', 'normally', 'typically', 'originally'}

def _全開():
    return os.environ.get('英文讀解_七六虛化', '0') == '1'

def 概念開():
    return os.environ.get('量概念_主角', '1') != '0'

def 主角詞們():
    try:
        import 規則語言 as _規語
        return set(_規語.說法('主角·非人'))
    except Exception:
        return set()

def 開():
    return _全開() or 概念開()

def _句們(q):
    try:
        import 英文讀解_六三 as Z
        return Z.切句(q)
    except Exception:
        return _句成.切句(q.strip())

def _複數(w):
    return bool(re.search('(?:[^su]s|ies|men|people|children|feet|geese|mice|teeth)$', w)) and w not in {'bus', 'class', 'glass', 'gas'}

@_記帳('七六虛化._是人複數')
def _是人複數(w):
    try:
        from nltk.corpus import wordnet as wn
        單 = wn.morphy(w, 'n')
        if not 單 or 單 == w:
            return False
        人 = set(wn.synsets('person', 'n'))
        return any((人 & set((h for p in s.hypernym_paths() for h in p)) for s in wn.synsets(單, 'n')[:3]))
    except Exception:
        return True

def _they指團體(頭, 後文):
    try:
        import 規則語言 as _規語
        if 頭 not in _規語.說法('主角·團體'):
            return False
    except Exception:
        return False
    m = re.search('\\b(?:[Tt]hey|their)\\b', 後文)
    if not m:
        return False
    前 = 後文[:m.start()]
    if re.search('(?<![.?!] )(?<!^)\\b[A-Z][a-z]+\\b', 前):
        return False
    return not any((_是人複數(w.lower()) for w in re.findall('\\b[a-z]+s\\b', 前)))

def 認主角(q):
    句們 = _句們(q)
    只名單 = not _全開()
    名單 = 主角詞們() if 只名單 else set()
    for i, s in enumerate(句們[:-1] or 句們):
        m = re.match("^(?:A|An|The) ((?:[a-z][a-z'-]* ){0,2}[a-z][a-z'-]*) (\\S+)", s.strip())
        if not m and 只名單:
            m = re.match("^(?:On|In|At|During|Last|This|Every|By) [^,]{1,30}, (?:a|an|the) ((?:[a-z][a-z'-]* ){0,2}[a-z][a-z'-]*) (\\S+)", s.strip())
        if not m:
            continue
        字 = m.group(1).split()
        後字 = m.group(2).lower().strip(',.')
        候 = None
        for k in range(len(字), 0, -1):
            E = ' '.join(字[:k])
            if 只名單 and 字[k - 1] not in 名單:
                continue
            if 只名單 and k < len(字) + 1 and ((字[k] if k < len(字) else 後字) == 'of'):
                continue
            if any((w in _功能字 and (not (只名單 and w in 名單)) or w in _時間字 for w in 字[:k])):
                continue
            if _複數(字[k - 1]):
                continue
            接 = 字[k] if k < len(字) else 後字
            if not (接 in _動詞 or re.search('(?:ed|es|s)$', 接)) or 接 in _功能字 - {'has', 'had', 'have', 'is', 'was', 'can', 'will'}:
                continue
            if re.search('(?i)\\b(?:a|an|the) ' + re.escape(E) + '\\b', ' '.join(句們[:i])):
                continue
            if re.search('(?i)\\bthe ' + re.escape(E) + "\\b(?![-'])", ' '.join(句們[i + 1:])) or re.search('(?i)\\bthe ' + re.escape(E) + "\\b(?![-'])", s[m.end(1) + 1:]):
                候 = (E, False)
                break
            下字 = 字[k] if k < len(字) else 後字
            if k == len(字) and 下字 in _動詞 or (k < len(字) and 下字 in _動詞):
                後文 = ' '.join(句們[i + 1:])
                if 只名單 and _they指團體(字[k - 1], s[m.end(1):] + ' ' + 後文):
                    候 = (E, 'they')
                    break
                if re.search('(?:^|[.?!]\\s+)It\\s', 後文) or re.search('\\b(?:does|did|will|can|would|could|is|was) it\\b', 後文) or re.search('\\bits\\b', 後文):
                    候 = (E, True)
                    break
        if 候:
            return 候
    return None

def 改寫(q):
    主 = 認主角(q)
    if 主 is None:
        return None
    E, 靠it = 主
    名 = next((n for n in _佔位 if not re.search('\\b' + n + '\\b', q)), None)
    if 名 is None:
        return None
    q2 = re.sub('(?i)\\b(?:the|an|a) ' + re.escape(E) + "'s\\b", 名 + "'s", q)
    q2 = re.sub('(?i)\\b(?:the|an|a) ' + re.escape(E) + "\\b(?![-'])", 名, q2)
    頭 = E.split()[-1]
    if 概念開() and 頭 != E and (頭 in 主角詞們()) and (not re.search('(?i)\\b(?:a|an) (?:[a-z]+ ){0,2}' + re.escape(頭) + '\\b', q2)):
        q2 = re.sub('(?i)\\bthe ' + re.escape(頭) + "'s\\b", 名 + "'s", q2)
        q2 = re.sub('(?i)\\bthe ' + re.escape(頭) + "\\b(?![-'])", 名, q2)
    if 靠it == 'they':
        q2 = re.sub('(?:(?<=^)|(?<=[.?!,;] )|(?<=\\bIf )|(?<=\\bif ))[Tt]hey(?= [a-z])', 名, q2)
        q2 = re.sub('\\b(do|does|did|will|can|would|could|should|are|were|have|had) they\\b', '\\1 ' + 名, q2)
        q2 = re.sub('\\b[Tt]heir\\b', 名 + "'s", q2)
        q2 = re.sub('(\\b\\w+ )?\\b' + 名 + ' (are|were|have|do)\\b', lambda m: m.group(0) if (m.group(1) or '').strip().lower() in ('do', 'does', 'did', 'will', 'would', 'can', 'could', 'should') else (m.group(1) or '') + 名 + ' ' + {'are': 'is', 'were': 'was', 'have': 'has', 'do': 'does'}[m.group(2)], q2)
    elif 靠it or not re.search('(?i)\\b(?:a|an|the) (?!' + re.escape(E) + '\\b)[a-z]+ (?:has|had|is|was|sold|made)\\b', q2):
        q2 = re.sub('(?:(?<=^)|(?<=[.?!] ))It(?= [a-z])', 名, q2)
        if not _全開():
            q2 = re.sub('(?:(?<=, )|(?<=\\bif )|(?<=\\bIf ))it(?= (?:had|has|was|is|will|can|[a-z]+ed|[a-z]+s)\\b)', 名, q2)
        q2 = re.sub('\\b(does|did|will|can|would|could|is|was) it\\b', '\\1 ' + 名, q2)
        q2 = re.sub('\\bIts\\b', 名 + "'s", q2)
        q2 = re.sub('\\bits\\b', 名 + "'s", q2)
    if q2 == q or not re.search('\\b' + 名 + '\\b', q2):
        return None
    return (q2, f'名詞虛化 E＝{E} → {名}')
from 英文讀解_七六錢幣 import _乾淨

def 適用(q):
    return bool(re.search('(?:^|[.?!]\\s+)(?:A|An|The) [a-z]', q))

def 解(q, 讀):
    g = 改寫(q)
    if g is None:
        return None
    q2, 說 = g
    r = 讀(q2)
    if not _乾淨(r):
        return None
    return dict(r, 過程=list(r['過程']) + [f'（讀英文七六 {說}｜{q2[-160:]}）'])
