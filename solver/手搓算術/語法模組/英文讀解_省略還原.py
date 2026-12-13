# -*- coding: utf-8 -*-
import os
import re
功能詞 = {'to', 'for', 'in', 'on', 'at', 'from', 'with', 'by', 'and', 'or', 'but', 'than', 'as', 'of', 'into', 'onto', 'off', 'out', 'away', 'back', 'up', 'down', 'over', 'more', 'less', 'fewer', 'each', 'per', 'every', 'a', 'an', 'the', 'is', 'are', 'was', 'were', 'that', 'which', 'who', 'when', 'while', 'after', 'before', 'so', 'because', 'if', 'then', 'now', 'today', 'yesterday', 'tomorrow', 'there', 'here', 'also', 'too', 'only', 'left', 'total', 'altogether', 'together', 'apiece', 'already', 'still', 'again', 'later', 'ago', 'last', 'next', 'this', 'these', 'those', 'his', 'her', 'their', 'its', 'he', 'she', 'they', 'it', 'him', 'them', 'times', 'percent', 'dozen', 'hundred', 'thousand', 'million', 'am', 'pm', 'not', 'just', 'both', 'all', 'some', 'any', 'no', 'without', 'during', 'until', 'since', 'about', 'around', 'through', 'across', 'within', 'between', 'among', 'against', 'toward', 'towards', 'under', 'above', 'below', 'near', 'behind', 'beside', 'along', 'other', 'others', 'another', 'one', 'ones', 'st', 'nd', 'rd', 'th', 'will', 'can', 'could', 'would', 'should', 'may', 'might', 'must', 'do', 'does', 'did', 'has', 'have', 'had', 'be', 'been', 'being'}
功能詞 |= {'afterward', 'afterwards', 'alongside', 'beforehand', 'besides', 'inside', 'outside', 'respectively', 'throughout', 'underneath'}
時間詞 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'night', 'morning', 'time', 'seconds', 'minutes', 'hours', 'days', 'weeks', 'months', 'years', 'nights', 'mornings', 'times', 'am', 'pm', "o'clock"}
單位詞 = {'pounds', 'pound', 'ounces', 'ounce', 'kg', 'grams', 'gram', 'liters', 'liter', 'gallons', 'gallon', 'feet', 'foot', 'inches', 'inch', 'meters', 'meter', 'miles', 'mile', 'km', 'cm', 'mm', 'yards', 'yard', 'dollars', 'dollar', 'cents', 'cent', 'degrees', 'percent', 'points', 'lbs', 'lb', 'oz', 'ml', 'tons', 'ton', 'acres', 'mph'}
帶修飾 = os.environ.get('英文讀解_補物帶修飾', '0') not in ('0', 'False', 'false')

def 開():
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('英文讀解_省略補物')
    except Exception:
        v = None
    return str(os.environ.get('英文讀解_省略補物', '1') if v is None else v) not in ('0', 'False', 'false')
from 查詢帳_入口 import 記帳 as _記帳

@_記帳('省略還原主線._詞根')
def _詞根(w):
    from nltk.corpus import wordnet as wn
    return wn.morphy(w, 'n') or w

@_記帳('省略還原主線._有形讀')
def _有形讀(w):
    from nltk.corpus import wordnet as wn
    return bool(wn.synsets(w, 'a') or wn.synsets(w, 's'))

@_記帳('省略還原主線._純形')
def _純形(w):
    from nltk.corpus import wordnet as wn
    return bool(wn.synsets(w, 'a') or wn.synsets(w, 's')) and (not wn.synsets(w, 'n'))

@_記帳('省略還原主線._複數')
def _複數(w):
    from nltk.corpus import wordnet as wn
    import 還原 as _H
    名 = wn.synsets(w, 'n')
    if w in 單位詞 or (wn.morphy(w, 'n') or w) != w or w in _H.表()['名詞例外'] or (bool(名) and 名[0].lexname() == 'noun.animal'):
        return True
    return len(w) > 3 and w.endswith('s') and (not w.endswith(('ss', 'us', 'is', 'as', 'os'))) and bool(wn.synsets(w[:-1], 'n'))

def _是數(r):
    return bool(re.fullmatch('\\d[\\d,]*(?:\\.\\d+)?', r['原字']))

def _像名(r, 下一個=None):
    w = r['原字']
    if not re.fullmatch("[A-Za-z][A-Za-z\\-']*", w) or w.lower() in 功能詞:
        return False
    if r['詞性'] in ('n', '形'):
        return True
    if r['詞性'] == '其他' and w[:1].islower():
        return True
    if r['詞性'] != 'v' or not re.search('(?:ed|ing)$', w) or 下一個 is None:
        return False
    if 下一個['詞性'] == 'n':
        return True
    return 下一個['原字'].lower() in ('and', 'or', ',') and _有形讀(w.lower())

def 補物(句, 上文物=None, _跨句=None, 帶修飾=None):
    帶修飾 = globals()['帶修飾'] if 帶修飾 is None else 帶修飾
    import 詞形通用 as G
    try:
        R = G.讀句(句)
    except Exception:
        return (句, 上文物, [])
    n = len(R)
    W = [r['原字'] for r in R]
    低 = [w.lower() for w in W]

    def _位(idx):
        k = idx - 1
        while k >= 0 and W[k] not in (',', ';') and (低[k] not in ('but', 'while', 'because', 'so')):
            if R[k]['詞性'] in ('v', '助') and (not (k > 0 and 低[k - 1] in ('a', 'an', 'the', 'to'))):
                return '受'
            k -= 1
        前 = idx - 1
        if 前 >= 0 and 低[前] in ('and', 'or'):
            前 -= 1
        if 前 < 0 or W[前] in (',', ';'):
            return '承'
        if re.fullmatch('[A-Z][a-z]+', W[idx - 1]) and idx - 1 > 0:
            return '受'
        return '主'
    數修頭 = {k for k in range(n - 2) if _是數(R[k]) and _像名(R[k + 1]) and _像名(R[k + 2]) and _複數(低[k + 2])}

    def _修(x, i0):
        if 低[x] in 時間詞 or _複數(低[x]):
            return False
        if W[i0] == '1':
            return _純形(低[x])
        return bool(數修頭 - {i0}) or R[x]['詞性'] == '形' or _有形讀(低[x])

    def _同列後面的名(j0):
        k = j0
        while k < n and (W[k] in (',',) or 低[k] in ('and', 'or') or _是數(R[k]) or (_像名(R[k]) and W[k][:1].islower())):
            if _是數(R[k]):
                m_ = k + 1
                while m_ + 1 < n and _像名(R[m_]) and _像名(R[m_ + 1]) and (not _複數(低[m_])):
                    m_ += 1
                if m_ < n and _像名(R[m_]) and (低[m_] not in 功能詞) and (_複數(低[m_]) or R[m_]['詞性'] == 'n'):
                    if m_ + 1 < n and R[m_ + 1]['詞性'] in ('v', '助'):
                        return None
                    return W[m_]
            k += 1
        return None
    出, 記, 末物 = ([], [], None)
    各位 = {}
    已登 = []

    def _頭集():
        return {_詞根(d['頭'].lower()) for d in 已登}
    短省略 = bool(re.match('^(?:[A-Z][a-z]+|He|She|They|It) (?:also |then |only |just )?[a-z]+ (?:another |an additional |only )?\\d[\\d,.]*(?: more| fewer| less)?(?: (?:to|for|from|on|in|at) [A-Za-z ]+)?\\.?$', 句.strip())) or bool(re.match('^\\d[\\d,.]* (?:are|were|is|was) ', 句.strip()))
    if _跨句 is None and (not 短省略) and (上文物 is not None):
        試新, 試末, 試記 = 補物(句, 上文物, _跨句=False, 帶修飾=帶修飾)

        def _己(k):
            if R[k]['詞性'] != 'n' or not W[k][:1].islower() or 低[k] in 功能詞 or (低[k] in 時間詞) or (_位(k) != '受'):
                return False
            h = k - 1
            import 數詞 as _數詞表
            字數 = _數詞表.整數詞()
            while h >= 0 and (_像名(R[h]) and W[h][:1].islower() and (低[h] not in 字數) or 低[h] in ("'s", "'", '-')) and (not _是數(R[h])):
                h -= 1
            if h < 0 or (低[h] not in ('a', 'an', 'the', 'some', 'his', 'her', 'their', 'my', 'our', 'its') and (not _是數(R[h])) and (低[h] not in 字數)):
                return False
            while h >= 0 and (低[h] in ('a', 'an', 'the', 'some', 'his', 'her', 'their', 'my', 'our', 'its', "'s", "'", 'another', 'each', 'every') or _是數(R[h]) or 低[h] in 字數) or (h >= 0 and re.fullmatch('[A-Z][a-z]+', W[h]) and (h + 1 < n) and (低[h + 1] in ("'s", "'"))):
                h -= 1
            return not (h >= 0 and 低[h] in ('to', 'for', 'from', 'in', 'on', 'at', 'with', 'into', 'of', 'during', 'before', 'after', 'until', 'by', 'than', 'as', 'throughout', 'over', 'across', 'through', 'around', 'near', 'under', 'behind', 'beside', 'inside', 'outside', 'onto', 'per'))
        己名 = any((_己(k) for k in range(n)))
        if 試末 is 上文物 and (not [x for x in 試記 if x[0] != '未補']) and (not 己名):
            return 補物(句, 上文物, _跨句=True, 帶修飾=帶修飾)
        return (試新, 試末, 試記)
    if 短省略 or _跨句:
        末物 = dict(上文物, 同句=False) if 上文物 else None
    i = 0
    while i < n:
        r = R[i]
        出.append(W[i])
        if _是數(r) and i > 0 and (W[i - 1] == '$'):
            末物 = {'頭': 'dollars', '尾': [], '位': _位(i), '同句': True}
            各位[末物['位']] = 末物
            已登.append(末物)
        if not _是數(r) or (i > 0 and W[i - 1] in ('$', '#', '€', '£', '¥', 'a', 'an', 'A', 'An')) or (i + 1 < n and (W[i + 1] in ('%', ':', '/', '-') or 低[i + 1] in ('st', 'nd', 'rd', 'th', 'percent'))) or (i > 0 and W[i - 1] in ('/', ':', '-')):
            i += 1
            continue
        j = i + 1
        if j < n and 低[j] in ('more', 'fewer', 'less', 'additional', 'extra', 'other', 'new', 'another', 'dozen', 'hundred', 'thousand', 'million'):
            j += 1
        if re.fullmatch('(?:19|20)\\d\\d', W[i]) and i > 0 and (低[i - 1] in ('in', 'by', 'since', 'of', 'year', 'until', 'during', 'from')):
            i += 1
            continue
        形們 = []
        while j < n and _像名(R[j], R[j + 1] if j + 1 < n else None) and (低[j] not in 時間詞):
            形們.append(j)
            j += 1
            if 低[j - 1] in 單位詞:
                break
        複前 = [x for x in 形們[:-1] if _複數(低[x])]
        if 複前 and (not _複數(低[形們[-1]])):
            形們 = 形們[:形們.index(複前[-1]) + 1]
            j = 形們[-1] + 1
        有名 = bool(形們) and (R[形們[-1]]['詞性'] in ('n', '其他') or len(形們) >= 2)
        if 形們 and _修(形們[-1], i):
            有名 = False
        if 形們 and 低[形們[-1]] in 單位詞 | 時間詞 or (j < n and 低[j] in 時間詞 | 單位詞):
            有名 = True
        屬性 = i > 0 and 低[i - 1] in ('for', 'at', 'cost', 'costs', 'costing', 'per', 'of') and 形們 and (低[形們[-1]] in 單位詞) or (j < n and 低[j] in ('each', 'apiece', 'per'))
        if 有名:
            if 形們 and 低[形們[-1]] not in 時間詞 and (not 屬性):
                尾 = []
                if j + 1 < n and 低[j] == 'of' and _像名(R[j + 1]):
                    k = j + 1
                    while k < n and _像名(R[k], R[k + 1] if k + 1 < n else None):
                        尾.append(W[k])
                        k += 1
                末物 = {'頭': W[形們[-1]], '尾': ['of'] + 尾 if 尾 else [], '位': _位(i), '同句': True, '修': [W[x] for x in 形們[:-1] if 低[x] not in ('more', 'extra', 'additional', 'other', 'new', 'such', 'fewer', 'less')]}
                if j < n and R[j]['詞性'] in ('v', '助') and (not _純形(低[j])):
                    末物['位'] = '主'
                if 末物['位'] == '承' and 各位:
                    末物['位'] = list(各位.values())[-1]['位']
                各位[末物['位']] = 末物
                已登.append(末物)
            elif 形們 and 屬性:
                已登.append({'頭': W[形們[-1]]})
            出 += W[i + 1:j]
            i = j
            continue
        後 = 低[j] if j < n else '.'
        if 後 == 'of' and j + 2 < n and (低[j + 1] in ('the', 'her', 'his', 'their', 'its', 'these', 'those', 'my', 'our')) and _像名(R[j + 2]):
            k = j + 2
            while k + 1 < n and _像名(R[k + 1]):
                k += 1
            末物 = {'頭': W[k], '尾': [], '位': _位(i), '同句': True}
            各位[末物['位']] = 末物
            已登.append(末物)
        可補 = 末物 is not None and (j >= n or 後 in ('.', ',', '?', '!', ';', 'to', 'for', 'from', 'in', 'on', 'at', 'into', 'and', 'or', 'but', 'than', 'each', 'apiece', 'away', 'back', 'left', 'with', 'while', 'before', 'after', 'of', 'throughout', 'during') or (後 in ('are', 'were', 'is', 'was') and (i == 0 or W[i - 1] == ',')))
        if 可補 and (後 == 'of' or (i + 1 < n and 低[i + 1] in ('am', 'pm'))):
            可補 = False
        if 可補 and i > 0 and (低[i - 1] in ('is', 'was', 'are', 'were', 'be', 'turned', 'turns', 'to', 'of', 'age', 'aged', 'number', 'than', 'athlete', 'player', 'team', 'group', 'day', 'week', 'grade', 'level', 'room', 'page', 'chapter', 'step', 'bag', 'box')):
            可補 = False
        if 可補 and i > 0 and (低[i - 1] in ('buy', 'buys', 'bought')) and (後 in (',', '.')) and (not 短省略) and (not (i + 1 < n and 低[i + 1] in ('more', 'additional', 'extra'))):
            可補 = False
        值位 = i > 0 and 低[i - 1] in ('is', 'was', 'are', 'were', 'be', 'turned', 'turns', 'age', 'aged')
        後名 = _同列後面的名(j) if j < n and (W[j] == ',' or 低[j] in ('and', 'or')) and (not 值位) else None
        歧 = None
        if 後名:
            後頭 = _詞根(後名.split()[-1])
            前頭 = _頭集() | ({_詞根(上文物['頭'].lower())} if 上文物 and 上文物.get('頭') else set())
            k0, 數們 = (i, 1)
            while k0 >= 2 and W[k0 - 1] == ',' and _是數(R[k0 - 2]):
                k0 -= 2
            k1 = i + 1
            while k1 < n and (W[k1] == ',' or 低[k1] in ('and', 'or') or _是數(R[k1])):
                數們 += 1 if _是數(R[k1]) else 0
                k1 += 1
            純列 = (k0 == 0 or W[k0 - 1] != ',') and (i - k0) // 2 + 數們 >= 3 and (j == i + 1)
            if 前頭 - {後頭} and (not 純列):
                後名 = None
                歧 = ('未補', ' '.join(W[i:j]), '／'.join(sorted(前頭 | {後頭})), '不唯一')
        if 後名 is None and j < n and (低[j] == 'than'):
            mt = re.search('\\b(?:as many|as much|the number of|the amount of) ((?!as\\b)[a-z\\-]+)(?: ([a-z\\-]+))?', ' '.join(低[j:j + 14]))
            if mt and mt.group(1) not in 功能詞:
                後名 = mt.group(1)
                if mt.group(2) and mt.group(2) not in 功能詞 and _複數(mt.group(2)):
                    後名 += ' ' + mt.group(2)
        if 後名:
            出 += W[i + 1:j] + [後名]
            記.append(('物·清單共用後面的名詞', ' '.join(W[i:j]), 後名, '同句後面'))
            i = j
            continue
        if 可補 and (len(_頭集()) >= 2 if 末物.get('同句') else 末物.get('多')):
            可補 = False
            記.append(('未補', ' '.join(W[i:j]), '／'.join(sorted(_頭集())) if 末物.get('同句') else f"上句多種物（{末物['頭']}…）", '不唯一'))
        if 可補 and 末物.get('同句'):
            這位 = _位(i)
            if 這位 != '承' and 末物.get('位') not in (這位, '承'):
                if 各位.get(這位):
                    末物 = 各位[這位]
                else:
                    可補 = False
        if 可補:
            同頭修 = {tuple(d.get('修') or []) for d in 已登 if d.get('頭', '').lower() == 末物['頭'].lower()} if 末物.get('同句') else set()
            修歧 = len(同頭修) >= 2 or bool(末物.get('修歧'))
            補 = [末物['頭']] if 形們 else (list(末物.get('修') or []) if 帶修飾 and (not 修歧) else []) + [末物['頭']] + 末物['尾']
            出 += W[i + 1:j] + 補
            記.append(('物', ' '.join(W[i:j]), ' '.join(補), '同句' if 末物.get('同句') else '上句'))
            i = j
            continue
        if 歧:
            記.append(歧)
        i += 1
    if 末物 is not None and 末物.get('同句'):
        末物['多'] = len(_頭集()) >= 2
        末物['修歧'] = len({tuple(d.get('修') or []) for d in 已登 if d.get('頭', '').lower() == 末物['頭'].lower()}) >= 2
    if not [x for x in 記 if x[0] != '未補']:
        return (句, 末物 if 末物 is not None else 上文物, 記)
    新 = re.sub('(?<=\\w) - (?=\\w)', '-', re.sub(' ([.,?!;:%])', '\\1', ' '.join(出)))
    新 = re.sub(" (n't|'s|'re|'ve|'ll|'d|'m)\\b", '\\1', re.sub('\\$ ', '$', 新))
    新 = re.sub(' \\)', ')', re.sub('\\( ', '(', 新))
    return (新, 末物 if 末物 is not None else 上文物, 記)

def 還原題(q):
    import 句子成分 as _句成
    句們 = [s.strip() for s in _句成.切句(q.strip()) if s.strip()]
    句們, 行 = 補源(句們)
    出, 上 = ([], None)
    for k, s in enumerate(句們):
        m字 = re.search('(?i)\\b(?:two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty)\\b(?: [a-z]+)?? ([a-z]+s)\\b', s)
        if s.endswith('?'):
            出.append(s)
            _, 末, _ = 補物(s, 上, _跨句=False)
            if 末 is not 上 and 末 and 上 and (末.get('頭', '').lower() != 上.get('頭', '').lower()):
                上 = dict(上, 多=True)
            continue
        前上 = 上
        新, 上, 記 = 補物(s, 上)
        if m字 and 上 is 前上:
            上 = {'頭': m字.group(1), '尾': [], '位': '受', '同句': False}
        出.append(新)
        行 += [f'【還原·未補】第{k + 1}句 {原} 後面省略了名詞，先行詞{指}（{補}）' if 類 == '未補' else f'【還原·補物】第{k + 1}句 {原} → {原} {補}（指回{指}）' for 類, 原, 補, 指 in 記]
    return (' '.join(出), 行) if 行 else (q, [])
_拿 = '(?:took|takes|grabbed|grabs|borrowed|borrows|stole|steals|picked up|picks up|removed|removes)'

def 補源(句們):
    行, 新 = ([], list(句們))
    問 = 句們[-1] if 句們 and 句們[-1].endswith('?') else ''
    for k, s in enumerate(句們):
        m = re.search(f'\\b([A-Z][a-z]+) {_拿} (\\d+) ([a-z]+)\\b', s)
        源 = re.search('\\bfrom ([A-Z][a-z]+)\\b', s[m.end():]) if m and (not s.endswith('?')) else None
        if 源 and re.search('(?i)\\b(?:they|in total|altogether|together|combined|in all|both)\\b', 問) and any((re.search(f'\\b{源.group(1)} (?:has|had|have|owns|owned) \\d+ {re.escape(m.group(3))}\\b', t) for t in 句們)):
            行.append(f'【還原·拒】第{k + 1}句 {m.group(0)} from {源.group(1)}＝人對人移轉，問合計時這 {m.group(2)} 不是新的一筆（合計不變）')
            continue
        if s.endswith('?') or not m or re.search('(?i)\\b(?:from|out of|off|of (?:his|her|their|the))\\b', s[m.start():]):
            continue
        施, x = (m.group(1), m.group(3).lower())
        人們 = {n for t in 句們 if t is not s for n in re.findall(f'\\b([A-Z][a-z]+) (?:has|had|have|owns|owned|keeps|kept) \\d+ {re.escape(x)}\\b', t) if n != 施}
        場們 = {c for t in 句們 if t is not s for c in re.findall(f'(?i)\\bthere (?:are|were|is|was) \\d+ {re.escape(x)} (?:in|on|at|inside) (?:the|a|an) ([a-z]+)\\b', t)}
        if len(人們) + len(場們) != 1:
            continue
        if 場們:
            c = next(iter(場們))
            新[k] = s[:m.end()] + f' from the {c}' + s[m.end():]
            行.append(f'【還原·補源】第{k + 1}句 {m.group(0)} → {m.group(0)} from the {c}（指回題中唯一的 {x} 來源）')
            continue
        問人 = set(re.findall('\\b([A-Z][a-z]+)\\b', 問)) - {'How', 'What', 'If', 'After', 'Before', 'When'}
        if 問人 == {施} and (not re.search('(?i)\\b(?:they|in total|altogether|together|combined|in all|both)\\b', 問)):
            continue
        行.append(f'【還原·未補】第{k + 1}句 {m.group(0)} 沒寫從哪拿、題中持有者是 {next(iter(人們))}（人拿人的東西沒明說就不從他的帳扣）')
    return (新, 行)
