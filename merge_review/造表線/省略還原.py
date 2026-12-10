# -*- coding: utf-8 -*-
import re
import 詞形通用 as G
from 英文讀解_省略還原 import 功能詞, 時間詞, 單位詞, _是數
形容詞 = {'red', 'blue', 'green', 'yellow', 'pink', 'black', 'white', 'purple', 'orange', 'brown', 'gray', 'grey', 'large', 'small', 'big', 'little', 'medium', 'tiny', 'huge', 'new', 'old', 'young', 'tall', 'short', 'long', 'wide', 'heavy', 'light', 'male', 'female', 'ripe', 'rotten', 'broken', 'good', 'bad', 'full', 'empty', 'different', 'same', 'extra', 'whole', 'wooden', 'plastic', 'golden', 'silver', 'striped', 'plain', 'fresh', 'regular', 'special'}

def _像名(r, 下一個=None):
    w = r['原字']
    if not re.fullmatch("[A-Za-z][A-Za-z\\-']*", w) or w.lower() in 功能詞:
        return False
    if r['詞性'] in ('n', '形'):
        return True
    if r['詞性'] == '其他' and w[:1].islower():
        return True
    if r['詞性'] == 'v' and re.search('(?:ed|ing)$', w) and (下一個 is not None) and (下一個['詞性'] == 'n'):
        return True
    return False
補物版 = __import__('os').environ.get('造表線_補物版', '主線')

def 補物(句, 上文物=None, _跨句=None):
    if 補物版 != '主線':
        return 補物_樹(句, 上文物, _跨句)
    import 英文讀解_省略還原 as _主省
    新, 末, 記 = _主省.補物(句, 上文物, _跨句, 帶修飾=True)
    return (新, 末, [tuple(r_[:3]) for r_ in 記])

def 補物_樹(句, 上文物=None, _跨句=None):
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

    def _同列後面的名(j0):
        k = j0
        while k < n and (W[k] in (',',) or 低[k] in ('and', 'or') or _是數(R[k]) or (低[k] in 形容詞)):
            if _是數(R[k]):
                m_ = k + 1
                while m_ < n and 低[m_] in 形容詞:
                    m_ += 1
                if m_ < n and _像名(R[m_]) and (低[m_] not in 形容詞) and (低[m_] not in 功能詞):
                    if m_ + 1 < n and R[m_ + 1]['詞性'] in ('v', '助'):
                        return None
                    return W[m_]
            k += 1
        return None
    出, 記, 末物 = ([], [], None)
    各位 = {}
    短省略 = bool(re.match('^(?:[A-Z][a-z]+|He|She|They|It) (?:also |then |only |just )?[a-z]+ (?:another |an additional |only )?\\d[\\d,.]*(?: more| fewer| less)?(?: (?:to|for|from|on|in|at) [A-Za-z ]+)?\\.?$', 句.strip())) or bool(re.match('^\\d[\\d,.]* (?:are|were|is|was) ', 句.strip()))
    if _跨句 is None and (not 短省略) and (上文物 is not None):
        試新, 試末, 試記 = 補物_樹(句, 上文物, _跨句=False)
        if 試末 is 上文物 and (not 試記):
            return 補物_樹(句, 上文物, _跨句=True)
        return (試新, 試末, 試記)
    if 短省略 or _跨句:
        末物 = dict(上文物, 同句=False) if 上文物 else None
    i = 0
    while i < n:
        r = R[i]
        出.append(W[i])
        if not _是數(r) or (i > 0 and W[i - 1] in ('$', '#', '€', '£', '¥', 'a', 'an', 'A', 'An')) or (i + 1 < n and (W[i + 1] in ('%', ':', '/', '-') or 低[i + 1] in ('st', 'nd', 'rd', 'th', 'percent'))) or (i > 0 and W[i - 1] in ('/', ':', '-')):
            i += 1
            continue
        j = i + 1
        修 = []
        if j < n and 低[j] in ('more', 'fewer', 'less', 'additional', 'extra', 'other', 'new', 'another'):
            修.append(W[j])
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
        有名 = bool(形們) and (R[形們[-1]]['詞性'] in ('n', '其他') or len(形們) >= 2)
        if 形們 and all((低[x] in 形容詞 for x in 形們)) and (not (len(形們) == 1 and 低[形們[0]] in ('orange', 'gold', 'silver', 'cherry', 'chocolate', 'peach', 'plum', 'lemon', 'olive', 'rose', 'violet', 'cream', 'vanilla', 'lime', 'mint', 'salmon', 'coral'))):
            有名 = False
        if 形們 and 低[形們[-1]] in 單位詞 | 時間詞:
            有名 = True
        if j < n and 低[j] in 時間詞 | 單位詞:
            有名 = True
        if 有名:
            頭 = [W[x] for x in 形們] if 形們 else None
            if 頭 and 低[形們[-1]] not in 時間詞:
                尾 = []
                if j + 1 < n and 低[j] == 'of' and _像名(R[j + 1]):
                    k = j + 1
                    while k < n and _像名(R[k], R[k + 1] if k + 1 < n else None):
                        尾.append(W[k])
                        k += 1
                末物 = {'頭': W[形們[-1]], '尾': ['of'] + 尾 if 尾 else [], '位': _位(i), '同句': True, '修': [W[x] for x in 形們[:-1] if 低[x] not in ('more', 'extra', 'additional', 'other', 'new', 'such', 'fewer', 'less')]}
                if j < n and R[j]['詞性'] in ('v', '助') and (低[j] not in 形容詞):
                    末物['位'] = '主'
                if 末物['位'] == '承' and 各位:
                    末物['位'] = list(各位.values())[-1]['位']
                各位[末物['位']] = 末物
            for x in range(i + 1, j):
                出.append(W[x])
            i = j
            continue
        後 = 低[j] if j < n else '.'
        可補 = 末物 is not None and (j >= n or 後 in ('.', ',', '?', '!', ';', 'to', 'for', 'from', 'in', 'on', 'at', 'into', 'and', 'or', 'but', 'than', 'each', 'apiece', 'away', 'back', 'left', 'with', 'while', 'before', 'after', 'of', 'throughout', 'during', 'over', 'by', 'until', 'within', 'around', 'altogether', 'today', 'yesterday', 'later', 'then', 'there', 'here', 'too', 'also') or (後 in ('are', 'were', 'is', 'was') and (i == 0 or W[i - 1] == ',')))
        if 可補 and 後 == 'of' and (j + 1 < n) and (低[j + 1] in ('the', 'them', 'his', 'her', 'their', 'those', 'these', 'it', 'which')):
            可補 = False
        if 可補 and i + 1 < n and (低[i + 1] in ('am', 'pm')):
            可補 = False
        if 可補 and 後 == 'of':
            可補 = False
        if 可補 and i > 0 and (低[i - 1] in ('is', 'was', 'are', 'were', 'be', 'turned', 'turns', 'to', 'of', 'age', 'aged', 'number', 'than', 'athlete', 'player', 'team', 'group', 'day', 'week', 'grade', 'level', 'room', 'page', 'chapter', 'step', 'bag', 'box')):
            可補 = False
        if 可補 and i > 0 and (低[i - 1] in ('buy', 'buys', 'bought')) and (後 in (',', '.')) and (not 短省略):
            可補 = False
        後名 = _同列後面的名(j) if j < n and (W[j] == ',' or 低[j] in ('and', 'or')) else None
        if 後名 is None and j < n and (低[j] == 'than'):
            尾串 = ' '.join(低[j:j + 14])
            mt = re.search('\\b(?:as many|as much|the number of|the amount of) ((?!as\\b)[a-z\\-]+)', 尾串)
            if mt and mt.group(1) not in 功能詞:
                後名 = mt.group(1)
        if 後名:
            for x in range(i + 1, j):
                出.append(W[x])
            出.append(後名)
            記.append(('物·清單共用後面的名詞', W[i] + (' ' + ' '.join(W[i + 1:j]) if j > i + 1 else ''), 後名))
            i = j
            continue
        if 可補 and 末物.get('同句'):
            這位 = _位(i)
            if 這位 != '承' and 末物.get('位') not in (這位, '承'):
                if 各位.get(這位):
                    末物 = 各位[這位]
                else:
                    可補 = False
        if 可補:
            for x in range(i + 1, j):
                出.append(W[x])
            if 形們:
                補 = [末物['頭']]
            else:
                補 = list(末物.get('修') or []) + [末物['頭']] + 末物['尾']
            出 += 補
            記.append(('物', W[i] + (' ' + ' '.join(W[i + 1:j]) if j > i + 1 else ''), ' '.join(補)))
            i = j
            continue
        i += 1
    新 = ' '.join(出)
    新 = re.sub(' ([.,?!;:%])', '\\1', 新)
    新 = re.sub('\\$ ', '$', 新)
    新 = re.sub(" (n't|'s|'re|'ve|'ll|'d|'m)\\b", '\\1', 新)
    新 = re.sub('\\( ', '(', 新)
    新 = re.sub(' \\)', ')', 新)
    if not 記:
        return (句, 末物 if 末物 is not None else 上文物, [])
    return (新, 末物 if 末物 is not None else 上文物, 記)
_主式 = '(?P<S>[A-Z][a-z]+)'

def 補比較(短句們):
    out, 記 = ([], [])
    前主, 前動, 前物 = (None, None, None)
    for t in 短句們:
        身 = t.rstrip('.')
        m = re.match(f'^{_主式} (?P<V>[a-z]+)\\b', 身)
        主, 動 = (m.group('S'), m.group('V')) if m else (None, None)
        try:
            import 英文讀解 as ER
            動原 = ER._lem(動) if 動 else None
        except Exception:
            動原 = 動
        if 主 and 前主 and (主 != 前主) and (動原 == 前動):
            if re.search('\\b\\d[\\d,.]* (?:more|fewer|less) [a-z][a-z ]*$', 身) and ' than ' not in 身:
                t = 身 + f' than {前主}.'
                記.append(('比較對象', 身, f'than {前主}'))
            elif re.search('\\b(?:\\d[\\d,.]* times|twice|thrice|half) as (?:many|much)(?: [a-z]+){0,2}$', 身) and (not re.search(' as [A-Za-z ]+$', 身.split(' as many', 1)[-1].split(' as much', 1)[-1])):
                有物 = bool(re.search(' as (?:many|much) [a-z]+', 身))
                補 = ('' if 有物 or not 前物 else f' {前物}') + f' as {前主}'
                t = 身 + 補 + '.'
                記.append(('比較對象', 身, 補.strip()))
        if 主:
            前主, 前動 = (主, 動原)
            mo = re.search('\\b\\d[\\d,.]* (?:[a-z\\-]+ ){0,2}?([a-z\\-]+)(?= (?:to|for|in|on|at|from|than|and)\\b|\\.?$)', 身)
            if mo and mo.group(1) not in 功能詞:
                前物 = mo.group(1)
        out.append(t)
    return (out, 記)
if __name__ == '__main__':
    import sys
    末 = None
    for s in sys.argv[1:]:
        新, 末, 記 = 補物(s, 末)
        print(新, 記)
_非人名 = {'There', 'The', 'Each', 'Every', 'On', 'In', 'Then', 'Later', 'If', 'It', 'This', 'That', 'After', 'A', 'An', 'He', 'She', 'They', 'His', 'Her', 'Their', 'How', 'What', 'When', 'Now', 'Next', 'Last', 'Yesterday', 'Today', 'Finally', 'Also', 'But', 'And', 'So', 'One', 'Over', 'Some', 'All', 'Both', 'Half', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'I', 'We', 'You', 'At', 'For', 'During', 'Before', 'Since', 'With', 'Of', 'From', 'To', 'By', 'Once', 'While'}

def 補受代(短句們):
    out, 記 = ([], [])
    前主, 前受 = (None, None)
    人史 = []

    def _另一人(主_):
        他 = [p for p in dict.fromkeys(人史) if p != 主_]
        return 他[0] if len(他) == 1 else None
    for t in 短句們:
        身 = t.rstrip('.')
        m = re.match('^([A-Z][a-z]+)\\b', 身)
        主 = m.group(1) if m and m.group(1) not in _非人名 else None
        if 主 is None and re.match('^(?:His|Her|Their|The|A|An|My) [a-z]+', 身):
            主 = '\x00所有格主詞'
        名們 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', 身[len(主):] if 主 and 主[0] != '\x00' else 身[1:]) if w not in _非人名 and w != 主]
        mi = re.search('\\b(gave|gives|give|sent|sends|send|handed|hands|lent|lends|brought|brings|bought|buys|paid|pays|sold|sells|passed|passes|owes|owed|offered|offers|left|leaves) (him|her|them|[A-Z][a-z]+) ((?:another |an additional )?\\$?\\d[\\d,.]*(?: [a-z\\-]+){0,3}?)(?=$| (?:and|for|in|on|at|from|with|each|every|per)\\b|[,;])', 身)
        if mi and (mi.group(2) in ('him', 'her') or mi.group(2) not in _非人名):
            收 = mi.group(2)
            if 收 in ('him', 'her'):
                收 = 前受 if 前受 and 前受 != 主 else _另一人(主) or (前主 if 前主 and 前主 != 主 and (len([p for p in dict.fromkeys(人史) if p != 主]) <= 1) else None)
            if 收 and mi.group(2) != 'them':
                身 = 身[:mi.start()] + f'{mi.group(1)} {mi.group(3)} to {收}' + 身[mi.end():]
                t = 身 + '.'
                記.append(('間接受詞', mi.group(0), f'… to {收}'))
                名們 = [收]
        mp = re.search('(?<= )(him|her|them)(?=$| (?:and|or|to|for|in|on|at|from|with|by|than|as|is|was|has|had|does|did|now|today|back)\\b|[,;])', 身)
        if mp and (not 名們):
            指 = 前受 if 前受 and 前受 != 主 else _另一人(主) or (前主 if 前主 and 前主 != 主 and (len([p for p in dict.fromkeys(人史) if p != 主]) <= 1) else None)
            if 指 and mp.group(1) != 'them':
                t = 身[:mp.start()] + 指 + 身[mp.end():] + '.'
                記.append(('受詞代名詞', 身, f'{mp.group(1)} → {指}'))
                名們 = [指]
        if 主 and 主[0] != '\x00':
            人史.append(主)
            前主 = 主
            前受 = 名們[-1] if 名們 else None
        elif 名們:
            前受 = 名們[-1]
        out.append(t)
    return (out, 記)
_常動 = {'gets', 'got', 'gives', 'gave', 'buys', 'bought', 'takes', 'took', 'puts', 'adds', 'added', 'brings', 'brought', 'loses', 'lost', 'finds', 'found', 'sells', 'sold', 'uses', 'used', 'eats', 'ate', 'makes', 'made', 'hands', 'handed', 'sends', 'sent', 'receives', 'received', 'returns', 'returned', 'picks', 'picked', 'collects', 'collected', 'donates', 'donated', 'keeps', 'kept', 'moves', 'moved', 'packs', 'packed', 'mails', 'mailed', 'plants', 'planted'}
_副詞 = {'then', 'also', 'later', 'only', 'just', 'still', 'already', 'finally', 'now', 'even', 'soon', 'again', 'next'}
_非動 = {'left', 'total', 'combined', 'together', 'altogether', 'remaining', 'each', 'more', 'less', 'fewer', 'half', 'twice', 'double', 'one', 'two', 'three', 'back', 'can', 'second', 'third', 'last', 'like', 'pink', 'orange'}

def 補主動(句):
    try:
        R = G.讀句(句)
    except Exception:
        return (句, [])
    n = len(R)
    W = [r['原字'] for r in R]
    低 = [w.lower() for w in W]

    def _是動(k):
        if 低[k] in _常動 and k > 0 and (低[k - 1] in ('and', 'but', 'then', 'later', 'also', 'next', 'finally', 'soon') or W[k - 1] == ',') and (k + 1 < n) and (_是數(R[k + 1]) or 低[k + 1] in ('another', 'back', 'in', 'out', 'away', 'a', 'an', 'the', 'some', 'half', 'all')):
            return True
        return R[k]['詞性'] in ('v', '助') and 低[k] not in _非動 and (低[k] not in 形容詞) and (not _是數(R[k])) and (not (k > 0 and 低[k - 1] in ('a', 'an', 'the', 'to', 'of')))

    def _子句頭(a):
        k = a
        while k < n and (低[k] in _副詞 or 低[k] in ('since', 'after', 'before', 'when', 'while', 'once', 'if', 'because', 'although', 'though', 'as', 'so', 'every', 'each', 'time') or W[k] in (',',)):
            k += 1
        st = k
        if k >= n or not (W[k][:1].isupper() or 低[k] in ('he', 'she', 'they', 'it', 'we', 'the', 'his', 'her', 'their', 'a', 'an', 'one')):
            return None
        while k < n and k - st < 5 and (not _是動(k)):
            if W[k] in (',', ';') or 低[k] in ('and', 'but') or _是數(R[k]):
                return None
            k += 1
        if k >= n or k == st or (not _是動(k)):
            return None
        主 = [w for w in W[st:k] if w.lower() not in _副詞 and (not w.lower().endswith('ly'))]
        if not 主:
            return None
        ve = k
        while ve + 1 < n and (R[ve + 1]['詞性'] == '助' or 低[ve + 1] in _副詞 or (R[ve]['詞性'] == '助' and R[ve + 1]['詞性'] == 'v')):
            ve += 1
        return (' '.join(主), 主, k, ve)
    頭 = _子句頭(0)
    if not 頭:
        return (句, [])
    主字, 主, v0, 動尾 = 頭
    動字 = ' '.join((w for w in W[v0:動尾 + 1] if w.lower() not in _副詞))
    動是實 = R[v0]['詞性'] == 'v' or 低[v0] in ('has', 'have', 'had')
    出, 記 = (list(W[:動尾 + 1]), [])
    i = 動尾 + 1
    while i < n:
        if W[i] in (',', ';') or 低[i] in ('and', 'but', 'when', 'while', 'because', 'so'):
            j = i
            有連 = False
            while j < n and (W[j] in (',', ';') or 低[j] in ('and', 'but', 'when', 'while', 'because', 'so') or 低[j] in _副詞):
                有連 = 有連 or 低[j] in ('and', 'but')
                j += 1
            if j < n:
                新頭 = _子句頭(j)
                if 新頭:
                    主字, 主, _v, _ve = 新頭
                    動字 = ' '.join((w for w in W[_v:_ve + 1] if w.lower() not in _副詞))
                    動是實 = R[_v]['詞性'] == 'v' or 低[_v] in ('has', 'have', 'had')
                    出 += W[i:_ve + 1]
                    i = _ve + 1
                    continue
                if not 有連:
                    後面 = ' '.join(低[j:])
                    有連 = bool(re.search('(?:,| ) (?:and|but) (?:then |also )?[a-z]+', 後面)) and _是動(j) and any((_是動(k2) and 低[k2 - 1] in ('and', 'but', 'then', 'also') for k2 in range(j + 1, n)))
                if 有連 and _是動(j) and (not 低[j].endswith('ing')) and (R[j].get('形') not in ('進行',)):
                    出 += W[i:j] + 主
                    記.append(('主詞', ' '.join(W[j:j + 4]), 主字))
                    i = j
                    continue
                if re.fullmatch('[A-Z][a-z]+', W[j]) and W[j] not in _非人名 and (j + 1 < n) and _是數(R[j + 1]) and 動是實:
                    出 += W[i:j + 1] + [動字]
                    記.append(('動詞', ' '.join(W[j:j + 3]), 動字))
                    i = j + 1
                    continue
        出.append(W[i])
        i += 1
    if not 記:
        return (句, [])
    新 = ' '.join(出)
    新 = re.sub(' ([.,?!;:%])', '\\1', 新)
    新 = re.sub('\\$ ', '$', 新)
    新 = re.sub(" (n't|'s|'re|'ve|'ll|'d|'m)\\b", '\\1', 新)
    新 = re.sub('\\( ', '(', 新)
    新 = re.sub(' \\)', ')', 新)
    return (新, 記)
_述詞式 = '(?:is|was|are|were|has|had|have|will|can|could|would|weighs?|weighed|costs?|grew|grows|gained|gains|lost|loses|[a-z]+ed|[a-z]{3,}s|bought|ate|gave|took|found|sold|made|got|read|ran|went|saw|won|sent|spent|paid|put|kept|drank|wrote|drew|built|caught|threw|rode|drove|swam|flew|began|brought|chose|did|fell|felt|held|knew|left|met|said|told|thought|wore|also|then|only|now|still|already)'
_句首副詞 = '(?:(?:Then|Later|Next|Now|After that|Afterwards|Finally|Also|But|And|So|Yesterday|Today|Tomorrow|Last (?:year|week|month|night|summer|winter)|This (?:year|week|month|morning|summer|winter)|Next (?:year|week|month)|The next (?:day|week|year|month)|On [A-Z][a-z]+|In the (?:morning|afternoon|evening)|In [A-Z][a-z]+|One day|Over the (?:summer|winter|year)),? )'

def 補主代(短句們):
    out, 記 = ([], [])
    末人, 末物, 末群 = (None, None, None)
    人們 = []
    for t in 短句們:
        m前 = re.match(f'^(?P<pre>{_句首副詞}*)', t)
        pre, 身 = (m前.group('pre'), t[m前.end():])
        原身 = 身
        m = re.match('^(He|She|he|she)\\b', 身)
        if m and (末人 or 末物):
            身 = (末人 or 末物) + 身[m.end():]
            記.append(('主詞代名詞', 原身[:60], f'{m.group(1)} → {末人 or 末物}'))
        m = re.match('^(They|they)\\b(?! (?:cost|sell|are|were|come|weigh|each)\\b)', 身)
        指群 = 末群 or (f'{人們[-2]} and {人們[-1]}' if len(人們) >= 2 else None)
        if m and 指群 and (not 人們[2:]):
            身 = 指群 + 身[m.end():]
            記.append(('主詞代名詞', 原身[:60], f'{m.group(1)} → {指群}'))
        m = re.match('^(It|it)\\b(?= (?:is|was|has|had|weighs?|weighed|grew|grows|gained|gains|lost|loses|costs?|will|sold|sells|added|adds|bought|buys|received|receives|got|gets|gave|gives|sent|sends|made|makes|used|uses|kept|keeps|put|puts|took|takes|ordered|orders|shipped|ships|delivered|delivers|returned|returns|donated|donates|packed|packs|stocked|stocks|then|also|later)\\b)', 身)
        if m and 末物:
            身 = 末物 + 身[m.end():]
            記.append(('主詞代名詞', 原身[:60], f'{m.group(1)} → {末物}'))
        t = pre + 身
        mg = re.match(f'^([A-Z][a-z]+ and [A-Z][a-z]+)\\b(?= {_述詞式}\\b)', 身)
        mm = re.match(f'^([A-Z][a-z]+)\\b(?= {_述詞式}\\b)', 身)
        if mg and (not any((w in _非人名 for w in mg.group(1).split(' and ')))):
            末群 = mg.group(1)
        elif mm and mm.group(1) not in _非人名:
            末人 = mm.group(1)
            if 末人 not in 人們:
                人們.append(末人)
        else:
            mo = re.match(f'^((?:The|A|An|My|the|a|an|my) [a-z]+(?: (?!is\\b|was\\b|are\\b|were\\b|has\\b|had\\b|have\\b|will\\b|can\\b)[a-z]+)?)\\b(?= {_述詞式}\\b)', 身)
            if mo:
                末物 = 'The ' + mo.group(1).split(' ', 1)[1] if mo.group(1).split()[0].lower() in ('a', 'an', 'the') else mo.group(1)
        out.append(t)
    return (out, 記)

def 補量指(句):
    t = 句.rstrip('.')
    記 = []
    t2 = re.sub('\\bthe same (?:number|amount) of (?=[a-z])', '1 times as many ', t)
    同數 = t2 != t
    m = re.search('\\b(?P<K>twice|thrice|half|double|triple|\\d+(?:\\.\\d+)?(?:/\\d+)? times) as (?:many|much) (?P<X>(?:(?!as\\b)[a-z\\-]+ ){0,2}?(?!as\\b)[a-z\\-]+?)(?= (?:in|on|at|for|from|to|and|but|than|as)\\b|[,.;]|$)', t2)
    if not m:
        return (句, [])
    後 = t2[m.end():]
    if re.match('^\\s+as\\b', 後) or re.search('^[^,;]*\\bas\\b', 後):
        return (句, [])
    前 = t2[:m.start()]
    if re.search('\\b(?:each|every) (?:with|has|have|of)?\\s*$', 前) or re.search('\\b(?:some|a couple of|a few|several|many) [a-z]+,? (?:and )?$', 前):
        return (句, [])
    前物們 = re.findall('\\b\\d[\\d,.]* ((?:[a-z\\-]+ ){0,2}?[a-z\\-]+?)(?= (?:in|on|at|for|from|to|and|but|than|with)\\b|[,.;]| $|$)', 前)
    if not 前物們:
        return (句, [])
    前物 = 前物們[-1].strip()
    X = m.group('X').strip()
    if not X or X.split()[-1] in 功能詞 or 前物.split()[-1] in 功能詞 | 時間詞 or (X.split()[-1] in 時間詞):
        return (句, [])
    if X.split()[-1].rstrip('s') == 前物.split()[-1].rstrip('s') and X == 前物:
        return (句, [])
    if 同數 and re.search('\\b(?:and|but) (?:has|have|had|owns?|gets?|got)\\s*$', 前):
        return (句, [])
    新 = t2[:m.end()] + f' as {前物}' + 後 + '.'
    記.append(('數量指回', m.group(0), f'as {前物}' + ('（the same number → 1 times）' if 同數 else '')))
    return (新, 記)

def 補代名詞ones(句):
    記 = []

    def 換(m):
        前 = 句[:m.start()]
        找 = re.findall('\\b\\d[\\d,.]* (?:[A-Za-z\\-]+ ){0,3}?([a-z]+s)\\b(?= ?[,.;]| and| or| in| on| at| to| for| from| with|$)', 前)
        找 = [w for w in 找 if w not in ('ones', 'times', 'is', 'has', 'was')]
        if not 找:
            return m.group(0)
        記.append(('ones', m.group(0), 找[-1]))
        return m.group(1) + 找[-1]
    新 = re.sub('\\b(\\d[\\d,.]* (?:[a-z\\-]+ ){1,2})ones\\b', 換, 句)

    def 換比(m):
        記.append(('ones', m.group(0), f'{m.group(4)} {m.group(3)}'))
        return f'{m.group(1)}{m.group(2)} {m.group(3)} than {m.group(4)} {m.group(3)}'
    新 = re.sub('(\\b\\d[\\d,.]* (?:more|fewer|less) )([a-z\\-]+) ((?:[a-z\\-]+ )*[a-z\\-]+s) than ([a-z\\-]+) ones\\b', 換比, 新)
    return (新, 記)
_比屬 = {'older': 'years? old|\\bolder\\b|\\byounger\\b|\\bage\\b', 'younger': 'years? old|\\bolder\\b|\\byounger\\b|\\bage\\b', 'taller': '\\btall\\b|\\btaller\\b|\\bshorter\\b|\\bheight\\b', 'shorter': '\\btall\\b|\\btaller\\b|\\bshorter\\b|\\bheight\\b', 'heavier': '\\bweighs?\\b|\\bheavier\\b|\\blighter\\b|\\bpounds\\b|\\bkg\\b', 'lighter': '\\bweighs?\\b|\\bheavier\\b|\\blighter\\b|\\bpounds\\b|\\bkg\\b'}

def 補比對象(句, 前句們):
    m = re.match('^(.+?) (is|was) (\\d[\\d.]*) ([a-z]+ )?(older|younger|taller|shorter|heavier|lighter)\\.?$', 句.strip())
    if not m or not 前句們:
        return (句, [])
    樣 = _比屬[m.group(5)]
    有 = [i for i, s in enumerate(前句們) if re.search(樣, s)]
    if len(有) != 1 or 有[0] != len(前句們) - 1:
        return (句, [])
    前 = 前句們[-1]
    m2 = re.match('^([A-Z][a-z]+) (?:is|was|weighs)\\b', 前)
    if not m2 or m2.group(1) in ('The', 'A', 'An', 'He', 'She', 'It', 'They', 'His', 'Her', 'Their', 'There', 'This', 'That') or m2.group(1) == m.group(1):
        return (句, [])
    if re.search('\\b(?:than|and|as)\\b', 前):
        return (句, [])
    新 = 句.strip().rstrip('.') + ' than ' + m2.group(1) + '.'
    return (新, [('比較對象', m.group(5), m2.group(1))])
_過去不規則 = {'had', 'got', 'bought', 'ate', 'gave', 'took', 'made', 'sold', 'found', 'lost', 'ran', 'read', 'saw', 'sent', 'spent', 'won', 'wrote', 'drank', 'caught', 'paid', 'brought', 'kept', 'left', 'built', 'grew', 'drew', 'threw', 'rode', 'drove', 'swam', 'sang', 'wore', 'broke', 'chose', 'cost', 'put', 'cut', 'hit', 'laid', 'held', 'told', 'taught', 'thought', 'came', 'went', 'did', 'was', 'were', 'weighed'}

def _單動(v):
    if v in _過去不規則 and v != 'cost' or v.endswith('ed'):
        return v
    return {'have': 'has', 'are': 'is', 'do': 'does', 'go': 'goes'}.get(v, v + ('es' if re.search('(?:s|x|ch|sh|o)$', v) else 's'))

def _單名(w):
    if w in ('pies', 'cookies', 'movies', 'brownies', 'ties', 'smoothies', 'selfies', 'calories', 'zombies', 'hoodies', 'cities'[:0] or 'pies'):
        return w[:-1]
    if w.endswith('ies'):
        return w[:-3] + 'y'
    if re.search('(?:x|ch|sh|ss)es$', w):
        return w[:-2]
    return {'children': 'child', 'men': 'man', 'women': 'woman', 'people': 'person', 'shelves': 'shelf', 'loaves': 'loaf', 'boxes': 'box'}.get(w, w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w)

def _乘(a, b):
    x = float(a) * float(b)
    return str(int(x)) if x == int(x) else str(x)

def 補each(句, 前句們):
    t = 句.strip()
    尾 = '.' if t.endswith('.') else ''
    t = t.rstrip('.')
    if not re.search('\\b(?:each|Each|Every)\\b', t):
        return ([句], [])
    m = re.match('^(Each|Every) ([a-z]+) (?:only|usually|always|just|also|typically|normally|now|still|generally) (.+)$', t)
    if m:
        新 = f'{m.group(1)} {m.group(2)} {m.group(3)}.'
        return ([新], [('each·副詞', 句, 新)])
    if len(re.findall('\\b(?:each|every)\\b', t, flags=re.I)) == 1 and '$' not in t and (not re.search('\\b(?:if|than|as many|as much|average|except|while|but|rest|other|dollars?|cents?)\\b', t)):
        m = re.match("^(?P<pre>.*?)\\b(?P<M>\\d[\\d.,]*) (?P<B>[a-z][a-z \\-]*?)(?: and (?P<M2>\\d[\\d.,]*) (?P<B2>[a-z][a-z \\-]*?))? (?:in|into|on|onto|inside|at) (?:each|every)(?: one)?(?: of (?:the |his |her |their |these |those |[A-Z][a-z]+'s )?(?P<N>\\d+))? (?P<A>(?:(?!on |in |at |of |by |for |from |with )[a-z]+ )?[a-z]+?)(?P<post>(?: (?:on|in|at|for|from|of|by|with|inside|under|near) .*)?)$", t)
        if m and m.group('A').split()[-1] not in ('day', 'week', 'month', 'year', 'hour', 'minute', 'night', 'morning', 'time', 'trip', 'side', 'end', 'way', 'person', 'child', 'student', 'friend', 'kid', 'guest', 'member', 'player') and (not re.search('\\d|\\b(?:and|then|but|after|before|until)\\b', m.group('post'))) and (len(m.group('post').split()) <= 6):
            pre = m.group('pre').strip()
            A複 = m.group('A')
            詞 = A複.split()
            A單 = ' '.join(詞[:-1] + [_單名(詞[-1])])
            if m.group('N') and 詞[-1] == _單名(詞[-1]):
                A複 = ' '.join(詞[:-1] + [詞[-1] + ('es' if re.search('(?:s|x|ch|sh)$', 詞[-1]) else 's')])
            新 = []
            pre有數 = bool(re.search('\\d', pre))
            if pre有數:
                新.append(re.sub(',?\\s*(?:with|and|putting|placing|packing|using|having)?$', '', pre).rstrip(' ,') + '.')
            elif not re.fullmatch("(?:(?:[A-Z][A-Za-z']*|[a-z]+)\\s?){0,6}", pre):
                新 = None
            if 新 is not None and (not (pre有數 and m.group('N'))):
                if m.group('N'):
                    新.append(f"There are {m.group('N')} {A複}.")
                新.append(f"Each {A單} has {m.group('M')} {m.group('B')}.")
                if m.group('M2'):
                    新.append(f"Each {A單} has {m.group('M2')} {m.group('B2')}.")
                return (新, [('each·一群裡每個有', 句, ' '.join(新), '通式')])
    if len(re.findall('\\beach\\b', t)) == 1 and (not re.search('\\$|\\b(?:if|per|every|than|as many|as much|average|except|while|but|rest|other|first|second|last)\\b', t)):
        m = re.match('^(.*?\\b(\\d+) ([a-z]+(?: [a-z]+)?)),? with (\\d[\\d.,]* [a-z][a-z \\-]*?) (?:in|on|inside|per) each(?: (?:[a-z]+ )?([a-z]+))?$', t)
        if m and (not m.group(5) or _單名(m.group(3).split()[-1]) == m.group(5)):
            單 = _單名(m.group(3).split()[-1])
            新 = [m.group(1) + '.', f'Each {單} has {m.group(4)}.']
            return (新, [('each·一群裡每個有', 句, ' '.join(新))])
        m = re.match('^(.*?\\b(\\d+) ([a-z]+(?: [a-z]+)?)),? (?:that|which|each of which)(?: each)? (are|is|have|has|had|contain|contains|hold|holds|weigh|weighs|will have|will hold) (\\d[\\d.,]* [a-z][a-z \\-]*?)(?: each)?$', t)
        if m and re.search('\\beach\\b', t[len(m.group(1)):]):
            單 = _單名(m.group(3).split()[-1])
            動 = {'are': 'has', 'is': 'has', 'have': 'has', 'contain': 'contains', 'hold': 'holds', 'weigh': 'weighs', 'will have': 'has', 'will hold': 'holds'}.get(m.group(4), m.group(4))
            新 = [m.group(1) + '.', f'Each {單} {動} {m.group(5)}.']
            return (新, [('each·一群裡每個有', 句, ' '.join(新))])
        m = re.match('^There (?:are|were|is|was) (\\d[\\d.,]* [a-z][a-z \\-]*?) (?:in|on|inside) each ([a-z]+)$', t)
        if m:
            新 = [f'Each {m.group(2)} has {m.group(1)}.']
            return (新, [('each·每個裡有（存在句）', 句, 新[0])])
        m = re.match('^(.*?\\b\\d+ [a-z]+(?: [a-z]+)?(?: [a-z ]{0,20})?)(?:;|,? and) each ([a-z]+ (?:has|have|had|holds|contains|weighs|costs|can hold|makes|lays|gives|produces) .*\\d.*)$', t)
        if m:
            新 = [m.group(1) + '.', 'Each ' + re.sub(' in it$', '', m.group(2)) + '.']
            return (新, [('each·拆成自己一句', 句, ' '.join(新))])
    if len(re.findall('\\beach\\b', t)) != 1 or re.search('\\b(?:if|per|every|than|as many|as much|average)\\b', t):
        return ([句], [])
    m = re.match('^(.+? \\d[\\d.,]* [a-z][a-z \\-]*?) each to ([A-Z][a-z]+) and ([A-Z][a-z]+)$', t)
    if m:
        新 = [f'{m.group(1)} to {m.group(2)}.', f'{m.group(1)} to {m.group(3)}.']
        return (新, [('each·分給列出的人', 句, ' '.join(新))])
    m = re.match('^(.+?) (\\d[\\d.]*) ([a-z][a-z \\-]*?) (?:each to|to each of) (his|her|their|the|its|my) (\\d+) ([a-z][a-z ]*)$', t)
    if m:
        新 = f'{m.group(1)} {_乘(m.group(2), m.group(5))} {m.group(3)} to {m.group(4)} {m.group(6)}.'
        return ([新], [('each·乘人數', 句, 新, f'{m.group(2)}×{m.group(5)}')])
    m = re.match('^(.+?) each of (his|her|their|the|its|my) (\\d+) ([a-z]+) (\\d[\\d.]*) ([a-z][a-z \\-]*)$', t)
    if m:
        新 = f'{m.group(1)} {_乘(m.group(5), m.group(3))} {m.group(6)} to {m.group(2)} {m.group(4)}.'
        return ([新], [('each·乘人數', 句, 新, f'{m.group(5)}×{m.group(3)}')])
    m = re.match('^(.+?) (\\d[\\d.]*) ([a-z][a-z \\-]*?) to each of them$', t)
    if m and 前句們:
        import 主詞類
        前 = 前句們[-1]
        群 = [(a, b) for a, b in re.findall('\\b(\\d+) ([a-z]+s|children|people)\\b', 前) if 主詞類.判('The ' + b)['類'] == '人']
        if len(群) == 1 and len(re.findall('\\d[\\d.]*', 前)) == 1:
            新 = f'{m.group(1)} {_乘(m.group(2), 群[0][0])} {m.group(3)} to them.'
            return ([新], [('each·乘人數（them 指回前一句）', 句, 新, f'{m.group(2)}×{群[0][0]}')])
        return ([句], [])
    m = re.match('^((?:[A-Z][a-z]+, )*[A-Z][a-z]+,? and [A-Z][a-z]+) (each )?([a-z]+) (.*?\\d.*?)( each)?$', t)
    if m and bool(m.group(2)) != bool(m.group(5)) and (not re.search('\\b(?:to|with|from|together|total)\\b', m.group(4))):
        名們 = re.findall('[A-Z][a-z]+', m.group(1))
        新 = [f'{n_} {_單動(m.group(3))} {m.group(4)}.' for n_ in 名們]
        return (新, [('each·列出的人各一句', 句, ' '.join(新))])
    m = re.match('^(?:The |Her |His |Their |These |Those )?(\\d+) ([a-z]+(?: [a-z]+)?) (each )?([a-z]+) (.*?\\d.*?)( each)?$', t)
    if m and bool(m.group(3)) != bool(m.group(6)) and m.group(2).split()[-1].endswith(('s', 'children', 'people', 'men')) and (not re.search('\\b(?:to|from|together|total)\\b', m.group(5))):
        詞 = m.group(2).split()
        單 = ' '.join(詞[:-1] + [_單名(詞[-1])])
        新 = [f'There are {m.group(1)} {m.group(2)}.', f'Each {單} {_單動(m.group(4))} {m.group(5)}.']
        return (新, [('each·一群各有', 句, ' '.join(新))])
    return ([句], [])

def 合時(句):
    記 = []

    def 換(m, k, 小):
        a, b = (float(m.group(1)), float(m.group(2)))
        if b >= k:
            return m.group(0)
        x = a * k + b
        新 = f'{(int(x) if x == int(x) else x)} {小}'
        記.append(('複合時間', m.group(0), 新))
        return 新
    新 = re.sub('\\b(\\d+(?:\\.\\d+)?) hours?,? (?:and )?(\\d+) minutes?\\b', lambda m: 換(m, 60, 'minutes'), 句)
    新 = re.sub('\\b(\\d+(?:\\.\\d+)?) minutes?,? (?:and )?(\\d+) seconds?\\b', lambda m: 換(m, 60, 'seconds'), 新)
    return (新, 記)
_人群 = '(?:friends|children|kids|students|neighbors|siblings|sisters|brothers|classmates|cousins|girls|boys|people|players|campers|scouts|teammates|volunteers|helpers|workers|artists|members)'

def 問句還原(句們):
    句們 = list(句們)
    記 = []
    if not 句們:
        return (句們, 記)
    while len(句們) >= 2 and re.match('^(?:Give|Write|Express|State|Report|Answer|Round) (?:your |the )?(?:answer|result|it)\\b', 句們[-1]) and 句們[-2].endswith('?'):
        記.append(('問句·作答格式交代', 句們[-1], ''))
        句們.pop()
    if len(句們) >= 2 and 句們[0].endswith('?') and (not 句們[-1].endswith('?')) and (not any((s.endswith('?') for s in 句們[1:]))) and re.match('^(?:How|What)\\b', 句們[0]) and (not re.search('\\b(?:if|after|before|when|once)\\b', 句們[0])):
        記.append(('問句·搬到最後', 句們[0], ''))
        句們 = 句們[1:] + [句們[0]]
    q = 句們[-1].strip()
    原 = q
    if re.search('\\$\\d|\\bdollars?\\b', ' '.join(句們[:-1])):
        q = re.sub(',? in dollars,?(?= |\\?)', '', q)
        q = re.sub('^How many dollars (do|does|did|would|will) ', 'How much \\1 ', q)
        q = re.sub('^What (?:is|was) the total (?:price|cost)(?: of (?:the|her|his|their) [a-z ]+)?\\?$', 'What is the total cost?', q)
    m = re.match('^What (?:is|was) the (?:price|cost) (?:of|for|per) (?:one |1 |a single |each |a |an )?([a-z][a-z \\-]*?)\\?$', q) or re.match('^How much (?:does|did|do|would|will) (?:one|1|each|a single) ([a-z][a-z \\-]*?) cost\\?$', q)
    if m:
        q = f'How much do 1 {m.group(1)} cost?'
    m假 = re.match('^(?:At (?:the same|this|that) (?:price|rate)(?: per [a-z]+)?, )?[Hh]ow much (?:do|does|would|will|did) (\\d+) (?:of (?:these|those|the) |such |more )?([a-z][a-z \\-]*?) cost\\?$', q)
    if m假:
        頭問 = _單名(m假.group(2).split()[-1])
        中 = []
        for i_, s_ in enumerate(句們[:-1]):
            m1 = re.search('\\b(\\d+) (?:identical |matching |equal |same-size )?([a-z][a-z \\-]*?) costs? \\$(\\d[\\d.]*)\\b', s_) or re.search('\\b(?:buys?|bought|orders?|ordered|gets?|got) (?:a (?:bag|box|pack|set|bundle|case|crate|tray) of )?(\\d+) (?:identical |matching )?([a-z][a-z \\-]*?) for \\$(\\d[\\d.]*)\\b', s_)
            m2 = re.search('\\b(?:pays?|paid|spends?|spent) \\$(\\d[\\d.]*) (?:for|on) (?:a (?:bag|box|pack|set|bundle|case) of )?(\\d+) (?:identical |matching )?([a-z][a-z \\-]*?)(?=[,.]| altogether| in total|$)', s_)
            if m1 and (not re.search('\\beach\\b|\\bapiece\\b|\\bper\\b', s_)):
                中.append((i_, int(m1.group(1)), m1.group(2), m1.group(3)))
            elif m2 and (not re.search('\\beach\\b|\\bapiece\\b|\\bper\\b', s_)):
                中.append((i_, int(m2.group(2)), m2.group(3), m2.group(1)))
        中 = [(i_, n_, re.sub(' of .*$', '', X_), T_) for i_, n_, X_, T_ in 中]
        同 = [x for x in 中 if _單名(x[2].split()[-1]) == 頭問]
        if len(中) == 1 and len(同) == 1 and (同[0][1] > 0):
            i_, n_, X_, T_ = 同[0]
            新句 = f'{n_} {X_} cost ${T_} in total.'
            記.append(('總價和個數寫成一句事實（單價留給表去算）', 句們[i_], 新句, ''))
            句們[i_] = 新句
    for i_, s_ in enumerate(句們[:-1]):
        mt = re.match('^(?:At [^,]+, )?(?:A |One )?(?:pack|box|bag|set|bundle|case|crate|tray|carton) of (\\d+) (?:identical |matching |equal |same-size )?([a-z][a-z \\-]*?) costs? \\$(\\d[\\d.]*)(?: altogether| in total| in all| total)?\\.?$', s_) or re.match('^(?:At [^,]+, )?(\\d+) (?:identical |matching |equal |same-size )?([a-z][a-z \\-]*?) costs? \\$(\\d[\\d.]*)(?: altogether| in total| in all| total)?\\.?$', s_)
        if mt and int(mt.group(1)) > 1 and (not re.search('\\beach\\b|\\bapiece\\b|\\bper\\b', s_)):
            新句 = f"{mt.group(1)} {re.sub(' of .*$', '', mt.group(2))} cost ${mt.group(3)} in total."
            if 新句 != s_:
                記.append(('總價和個數寫成一句事實（單價留給表去算）', s_, 新句, ''))
                句們[i_] = 新句
    m = re.match('^(?:At (?:the same|this|that) (?:price|rate)(?: per [a-z]+)?, )?[Hh]ow much (?:do|does|would|will|did) (\\d+) (?:of (?:these|those|the) |such |more )?([a-z][a-z \\-]*?) cost\\?$', q) or re.match('^How much (?:does|would|will|did) it cost to buy (\\d+) (?:of (?:these|those|the) |such |more )?([a-z][a-z \\-]*?)\\?$', q)
    if m and (not any((s.endswith('?') for s in 句們[:-1]))):
        句們[-1:] = [f'Zzbuyer buys {m.group(1)} {m.group(2)}.', '']
        q = 'How much did Zzbuyer spend?'
        記.append(('問句·假設的購買拆成事件句', 原, 句們[-2]))
    m = re.match('^How many dollars (?:in|of) change (?:should|does|did|will|would) (she|he|they|[A-Z][a-z]+) (?:get|receive|have)(?: back)?\\?$', q) or re.match('^How many dollars (?:should|does|did|will|would) (she|he|they|[A-Z][a-z]+) (?:get|receive) back(?: in change)?\\?$', q) or re.match('^How much (?:change|money) (?:should|does|did|will|would) (she|he|they|[A-Z][a-z]+) (?:get|receive) back\\?$', q)
    if m:
        q = f'How much change will {m.group(1)} get?'
    m = re.match('^(?:Add|Combine|Total|Sum) [a-z ]+? to find how many ([a-z][a-z \\-]*?) (they|she|he|[A-Z][a-z]+) ([a-z]+)( altogether| in total| in all)?\\.$', q)
    if m:
        q = f"How many {m.group(1)} did {m.group(2)} {_原動(m.group(3))}{m.group(4) or ' altogether'}?"
    m = re.match('^(?:Find|Give|Count|Calculate|Determine|Work out|State|Write) (?:the )?(?:total )?(?:number|amount) of ([a-z][a-z \\-]*?)(?: that)? (she|he|they|it|[A-Z][a-z]+) ([a-z]+)( .*)?\\.$', q)
    if m:
        動, 尾 = (m.group(3), m.group(4) or '')
        if 動 in ('has', 'had', 'have'):
            q = f'How many {m.group(1)} does {m.group(2)} have{尾}?'
        elif 動.endswith('ed') or 動 in _過去不規則:
            q = f'How many {m.group(1)} did {m.group(2)} {_原動(動)}{尾}?'
        else:
            q = f'How many {m.group(1)} does {m.group(2)} {_原動(動)}{尾}?'
    m = re.match('^What (?:is|was) the (?:total )?number of ([a-z][a-z \\-]*?)(?: that)? (she|he|they|it|[A-Z][a-z]+) (has|have|had)( left| now)?\\?$', q)
    if m:
        q = f"How many {m.group(1)} does {m.group(2)} have{m.group(4) or ''}?"
    m = re.match('^What (?:is|was) the (?:total )?number of ([a-z][a-z \\-]*?)( (?:in|on|at) .*| left| altogether| in total| in all)?\\?$', q)
    if m:
        q = f"How many {m.group(1)} are there{m.group(2) or ''}?"
    m = re.match('^(?:After|Once|When) (.+?\\d.+?), (how (?:many|much) .+\\?)$', q)
    if m and (not re.search('\\b(?:if|each|every|per)\\b', m.group(1))):
        事 = m.group(1)[0].upper() + m.group(1)[1:] + '.'
        句們[-1:] = [事, '']
        q = m.group(2)[0].upper() + m.group(2)[1:]
    q2 = re.sub('\\b(?:the|all) (?:two|three|four|five|six|\\d+) ' + _人群 + '\\b', 'they', q)
    q2 = re.sub('\\b(?:do|did) both ' + _人群 + '\\b', lambda m_: m_.group(0).split()[0] + ' they', q2)
    q = q2
    m多 = re.match('^How much ([a-z]+) (is|are|was|were|does|did|will|remains?|is left)\\b(.*)$', q)
    if m多:
        單們 = {u_.rstrip('s') for s_ in 句們[:-1] for u_ in re.findall('\\d[\\d,.]* ([a-z]+) of ' + re.escape(m多.group(1)) + '\\b', s_)}
        if len(單們) == 1:
            u_ = 單們.pop()
            助 = {'is': 'are', 'was': 'were'}.get(m多.group(2), m多.group(2))
            新q = f'How many {u_}s of {m多.group(1)} {助}{m多.group(3)}'
            記.append(('問句·How much X → How many 單位 of X', q, 新q))
            q = 新q
    q = re.sub('^What (?:is|was) the (?:total|combined) number of ([a-z][a-z \\-]*?) ([a-z]+(?:ed|en|t|wn|de|ld)) by ([A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+)\\?$', 'How many \\1 were \\2 by \\3 in total?', q)
    q = re.sub('^(How many [a-z][a-z \\-]*? (?:are|were|is|was) (?:left|remaining|still) (?:in|on|at|inside) (?:the |all (?:of )?the |all )?(?:\\d+ |two |three |four |five |six )?[a-z]+(?: [a-z]+)?) (?:altogether|in total|in all|combined)\\?$', '\\1?', q)
    q = re.sub('^(How many [a-z][a-z \\-]*?) (?:are|were) (?:there )?(?:in|on|at) (?:the |both |all (?:of )?the )?(?:two|three|2|3|both) [a-z]+ (?:in all|in total|altogether|combined|together)\\?$', '\\1 are there in total?', q)
    q = re.sub('^(How (?:many|much) [a-z][a-z \\-]*?) (?:are|is|were|was) still (in|on|at|inside)\\b', '\\1 are left \\2', q)
    q = re.sub('^(How (?:many|much) [a-z][a-z \\-]*? (?:does|did|do|will) .+?) (?:keep|still have|have left over|end up with|have remaining)\\?$', '\\1 have left?', q)
    q = re.sub('^(How (?:many|much) [a-z][a-z \\-]*?) (?:remain|remains|will remain|are remaining)( altogether| in total| in all)?( (?:in|on|at|inside) .*)?\\?$', lambda m_: f"{m_.group(1)} are left{m_.group(3) or ''}{m_.group(2) or ''}?", q)
    if q != 原 or (len(句們) and 句們[-1] == ''):
        記.append(('問句·換成 How many 的說法', 原, q))
    句們[-1] = q
    return (句們, 記)

def _原動(v):
    不 = {'had': 'have', 'got': 'get', 'bought': 'buy', 'ate': 'eat', 'gave': 'give', 'took': 'take', 'made': 'make', 'sold': 'sell', 'found': 'find', 'lost': 'lose', 'ran': 'run', 'saw': 'see', 'sent': 'send', 'spent': 'spend', 'won': 'win', 'wrote': 'write', 'drank': 'drink', 'caught': 'catch', 'paid': 'pay', 'brought': 'bring', 'kept': 'keep', 'left': 'leave', 'built': 'build', 'grew': 'grow', 'drew': 'draw', 'threw': 'throw', 'put': 'put', 'read': 'read', 'has': 'have', 'does': 'do', 'uses': 'use', 'goes': 'go'}
    if v in 不:
        return 不[v]
    if v.endswith('ied'):
        return v[:-3] + 'y'
    if v.endswith('ed'):
        基 = v[:-2]
        if len(基) > 2 and 基[-1] == 基[-2] and (基[-1] not in 'ls'):
            return 基[:-1]
        return 基 + ('e' if re.search('(?:[^aeiou][aeiou][^aeiouwxy]|[vc]|[^aeiou]l|us|iz|at|ut|ag|ir|ak|ar)$', 基) and (not re.search('(?:er|en|on|it|ow|ay|ck|nt|rt|st|nd|ld|ss|sh|ch|ll|mp|lk|sk|ct|pt|ft|xt|ain|eal|oad|ook|ool|eep|eed)$', 基)) else '')
    if v.endswith('ies'):
        return v[:-3] + 'y'
    if re.search('(?:s|x|ch|sh|o)es$', v):
        return v[:-2]
    return v[:-1] if v.endswith('s') and (not v.endswith('ss')) else v

def 補雙賓(句):
    記 = []

    def 換(m):
        if m.group(2) in ('The', 'A', 'An', 'His', 'Her', 'Their', 'Each', 'Every', 'Then', 'Some', 'All', 'Both'):
            return m.group(0)
        記.append(('雙賓語', m.group(0), f'{m.group(1)} {m.group(3)} to {m.group(2)}'))
        return f'{m.group(1)} {m.group(3)} to {m.group(2)}{m.group(4)}'
    新 = re.sub('\\b(gives?|gave|sends?|sent|hands?|handed|lends?|lent|passes|passed|brings?|brought|mails?|mailed|offers?|offered|tosses|tossed|throws?|threw) ([A-Z][a-z]+) (\\d[\\d.,]* (?:more |extra )?[a-z][a-z \\-]*?)(?=(?:[,.;]| and | on | for | in | at |$))()', 換, 句)
    return (新, 記)
_單位對 = [('liters?|litres?', 1000, 'milliliters', 'milliliters?|ml'), ('kilograms?|kg', 1000, 'grams', 'grams?'), ('kilometers?|km', 1000, 'meters', 'meters?'), ('meters?', 100, 'centimeters', 'centimeters?|cm'), ('feet|foot', 12, 'inches', 'inch(?:es)?'), ('pounds?', 16, 'ounces', 'ounces?|oz'), ('hours?', 60, 'minutes', 'minutes?'), ('minutes?', 60, 'seconds', 'seconds?')]

def 單位歸一(句們):
    全 = ' '.join(句們)
    記 = []
    新 = list(句們)
    for 大, k, 小名, 小 in _單位對:
        if not (re.search('\\b\\d[\\d,.]* (?:' + 大 + ')\\b', 全) and re.search('\\b(?:' + 小 + ')\\b', 句們[-1])):
            continue
        if re.search('\\b(?:per|a|an|each|every) (?:' + 大 + ')\\b', 全) or (not re.search('\\b(?:' + 小 + ')\\b', 句們[-1]) and re.search('\\b(?:' + 大 + ')\\b', 句們[-1])):
            continue
        if 小名 in ('meters',) and re.search('\\b(?:centimeters?|cm|kilometers?|km)\\b', 全) and (大.startswith('kilo') is False) and (not re.search('\\b(?:centimeters?|cm)\\b', 全)):
            continue

        def 換(m):
            x = float(m.group(1).replace(',', '')) * k
            if x != int(x):
                return m.group(0)
            記.append(('單位歸一', m.group(0), f'{int(x)} {小名}'))
            return f'{int(x)} {小名}'
        for i_ in range(len(新) - 1):

            def 合(m):
                x = float(m.group(1).replace(',', '')) * k + float(m.group(2).replace(',', ''))
                if x != int(x):
                    return m.group(0)
                記.append(('單位歸一·合成', m.group(0), f'{int(x)} {小名}'))
                return f'{int(x)} {小名}'
            新[i_] = re.sub('\\b(\\d[\\d,.]*) (?:' + 大 + '),? (?:and )?(\\d[\\d,.]*) (?:' + 小 + ')\\b', 合, 新[i_])
            新[i_] = re.sub('\\b(\\d[\\d,.]*) (?:' + 大 + ')\\b(?!-)', 換, 新[i_])
    return (新, 記)
_倍K = '(?:twice|thrice|double|triple|half|\\\\d+(?:\\\\.\\\\d+)?(?:/\\\\d+)? times|(?:two|three|four|five|six|seven|eight|nine|ten) times)'

def 補倍數(句們):
    K = _倍K.replace('\\\\', '\\')
    記 = []
    出 = []

    def 末名(前文):
        ms = re.findall('(?<![\\w$.])\\d[\\d,]*(?:\\.\\d+)? ((?:[a-z\\-]+ ){0,3}?[a-z\\-]+?)(?=[,.?]|$| (?:in|on|at|for|from|to|than|and|were|was|are|is|as|across|by|each|per|into|altogether|together|combined)\\b)', 前文)
        for x in reversed(ms):
            x = re.sub('^(?:more|fewer|less|additional|extra|other|new) ', '', x).strip()
            if x and x.split()[-1] not in ('times', 'percent', 'more', 'fewer', 'less', 'of', 'total'):
                return x
        return None
    名們 = []
    for i_, s in enumerate(句們[:-1]):
        原 = s
        t = s.rstrip('.')
        前文 = ' '.join(出)
        if not re.search('\\d', t) and re.search('\\b(?:no|not|never|none|without)\\b[^.]*\\btwice\\b|\\btwice\\b[^.]*\\b(?:no|not|never)\\b', t, flags=re.I) and (not re.search('\\btwice as\\b', t)):
            記.append(('twice＝兩次（說沒有重複算），不是倍數：拿掉這句', 原, ''))
            continue
        片 = None
        m = re.match('^(?P<頭>.+? (?P<V>[a-z]+) ' + K + ' as (?:many|much)(?P<X> [a-z][a-z \\-]*?)? as (?P<B>[A-Z][a-z]+)), who (?P<V2>[a-z]+) (?P<N>\\d[\\d,]*)(?P<X2> [a-z][a-z \\-]*?)?$', t)
        if m:
            物 = (m.group('X2') or m.group('X') or '').strip() or 末名(前文) or ''
            片 = [f"{m.group('B')} {m.group('V2')} {m.group('N')} {物}".strip() + '.', m.group('頭') + '.']
        if 片 is None:
            m = re.match('^(?P<K>' + K + ') as (?:many|much)(?P<X> [a-z][a-z \\-]*?)? (?:were|was|are|is) (?P<V>[a-z]+) by (?P<B>[A-Z][a-z]+) as by (?P<A>[A-Z][a-z]+)$', t, flags=re.I)
            if m:
                片 = [f"{m.group('B')} {m.group('V')} {m.group('K').lower()} as many{m.group('X') or ''} as {m.group('A')}."]
        if 片 is None:
            m = re.match("^In (?P<B>[A-Z][a-z]+)'s (?P<P>[a-z]+),? there (?:are|were|is|was) (?P<K>" + K + ") as (?:many|much) (?P<X>[a-z][a-z \\-]*?) as in (?P<A>[A-Z][a-z]+)'s(?: (?P=P))?$", t)
            if m:
                片 = [f"{m.group('B')}'s {m.group('P')} has {m.group('K')} as many {m.group('X')} as {m.group('A')}'s {m.group('P')}."]
        if 片 is None:
            m = re.match('^The (?:entry|count|number|amount|total|value|figure|tally|quantity) (?:for|of|in|at|on) (?P<B>(?:the )?[A-Za-z]+(?: [A-Z][a-z]+)?) is (?P<K>' + K + ')(?: as (?:many|much|large|big) as)? (?:the (?:entry|count|number|amount|total|value|figure|tally|quantity) (?:for|of|in|at|on)|that (?:for|of|in|at|on)) (?P<A>(?:the )?[A-Za-z]+(?: [A-Z][a-z]+)?)$', t)
            if m:
                片 = [f"{m.group('B')} has {m.group('K')} as many as {m.group('A')}."]
        if 片 is None:
            m = re.match('^(?P<頭>(?P<A>(?:At [^,]+, )?(?:[A-Z][a-z]+|(?:the|a|an) [a-z]+(?: [a-z]+)?)) (?P<V>[a-z]+) (?P<N>\\d[\\d,]*) (?P<X>[a-z][a-z \\-]*?)), which (?:is|was|are|were) (?P<D>\\d[\\d,]*) (?P<向>more|fewer|less) than (?P<B>[A-Z][a-z]+|(?:the |a |an )[a-z]+(?: (?!has\\b|have\\b|had\\b|does\\b|did\\b|is\\b|was\\b)[a-z]+)?)(?: [a-z]+)?$', t)
            if m:
                主_ = re.sub('^At [^,]+, ', '', m.group('A'))
                主_ = 主_[:1].upper() + 主_[1:]
                片 = [m.group('頭') + '.', f"{主_} {m.group('V')} {m.group('D')} {m.group('向')} {m.group('X')} than {m.group('B')}."]
        if 片 is None:
            片 = [s]
        新片 = []
        for p in 片:
            mp = re.search('\\b(' + K + ') as (many|much) as\\b', p)
            if mp:
                物 = 末名(前文 + ' ' + p[:mp.start()])
                if 物:
                    p = p[:mp.start()] + f'{mp.group(1)} as {mp.group(2)} {物} as' + p[mp.end():]
            p = re.sub("\\b(as|than) ([A-Z][a-z]+)'s ([a-z]+)\\b(?=\\.?$)", '\\1 the \\3 of \\2', p)
            新片.append(p)
        片 = 新片
        if len(片) == 1:
            m = re.match('^(?:Together,? (?P<S>they|[A-Z][a-z]+(?: [A-Z][a-z]+)? and [A-Z][a-z]+(?: [A-Z][a-z]+)?)|(?P<S2>They|[A-Z][a-z]+(?: [A-Z][a-z]+)? and [A-Z][a-z]+(?: [A-Z][a-z]+)?) together) (?P<V>have|had|own|owned|hold|held) (?:a total of )?(?P<N>\\d[\\d,]*) (?P<X>[a-z][a-z \\-]*?)(?: in total| altogether| in all| combined)?\\.?$', 片[0])
            if m:
                主 = m.group('S') or m.group('S2')
                if 主.lower() == 'they':
                    主 = f'{名們[-2]} and {名們[-1]}' if len(名們) >= 2 and len(set(名們)) == 2 else None
                if 主:
                    片 = [f"{主} {m.group('V')} {m.group('N')} {m.group('X')} in total."]
        for p in 片:
            mm = re.match('^(?P<A>[A-Z][a-z]+(?: [A-Z][a-z]+)?) [a-z]+ ' + K + ' as (?:many|much) .*? as (?:the )?(?P<B>[A-Z][a-z]+(?: [A-Z][a-z]+)?)\\.?$', p)
            if mm:
                名們 = [x for x in 名們 if x not in (mm.group('A'), mm.group('B'))] + [mm.group('A'), mm.group('B')]
        if 片 != [原]:
            記.append(('倍數比較的說法還原', 原, ' '.join(片)))
        出 += 片
    return (出 + [句們[-1]], 記) if 記 else (句們, [])
屬性比式 = re.compile('^(?P<頭>(?:Each|Every) (?P<B>[a-z]+) (?:has|have|had)) (?:(?P<K>twice|double|thrice|triple|\\d+ times) as many (?P<E>[a-z]+) as|(?P<D>\\d[\\d,]*) (?P<向>more|fewer|less) (?P<E2>[a-z]+) than) (?:a|an|each|every|one) (?P<A>[a-z]+)\\.?$')

def 補屬性(句們):
    記 = []
    新 = list(句們)
    類 = {}

    def 單(w):
        return w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w
    for i_, s in enumerate(新[:-1]):
        原 = s

        def 叫(m):
            類[單(m.group('X').lower())] = 單(m.group('C').lower())
            return f"{m.group('N')} {m.group('X')}"
        s = re.sub('\\b(?P<N>\\d[\\d,]*|[Ee]ach|[Ee]very) (?P<C>[a-z]+) (?:called|named|known as) (?:an? )?(?P<X>[a-z]+)\\b', 叫, s)
        if s != 原:
            記.append(('叫做 X 的某類＝X', 原, s))
            新[i_] = s
    屬 = {}
    for s in 新[:-1]:
        for m in re.finditer('\\b(?:Each|Every|each|every) ([a-z]+) (?:has|have|had) (\\d[\\d,]*(?:\\.\\d+)?) ([a-z]+)\\b(?! (?:more|fewer|less|times)\\b)', s):
            屬[單(m.group(1)), 單(m.group(3))] = m.group(2).replace(',', '')
    for i_, s in enumerate(新[:-1]):
        m = 屬性比式.match(s)
        if not m:
            continue
        E = 單(m.group('E') or m.group('E2'))
        if 屬.get((單(m.group('A')), E)) is None:
            continue
        屬[單(m.group('B')), E] = '?'
    q = 新[-1]
    群 = {a for a, _e in 屬} | set(類.values())
    m = re.match('^How many (?P<E>[a-z]+) do (?:all (?:of )?)?(?:the |these |those )?(?P<G>[a-z]+)(?: have| have altogether| have in total| have in all| have combined| have together)(?: altogether| in total| in all| combined)?\\?$', q)
    if m and 屬 and (單(m.group('G')) in 群) and any((單(m.group('E')) == e for _a, e in 屬)):
        問的 = 單(m.group('G'))
        個體們 = {a for a, e in 屬 if e == 單(m.group('E'))}
        if 問的 in 類.values() and all((類.get(a) == 問的 for a in 個體們)) or (問的 in 個體們 and len(個體們) == 1):
            新[-1] = f"How many {m.group('E')} are there in total?"
            記.append(('問全部個體的屬性合計', q, 新[-1]))
    return (新, 記) if 記 else (句們, [])

def _單頭(w):
    w = w.lower()
    return w[:-2] if w.endswith(('ches', 'shes', 'xes', 'sses')) else w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w

def _數名們(文):
    out = []
    for m in re.finditer('(?<![\\w$.])\\d[\\d,]*(?:\\.\\d+)? ((?:[a-z\\-]+ ){0,3}?[a-z\\-]+?)(?=[,.?;]|$| (?:in|on|at|for|from|to|than|and|or|then|but|into|with|while|who|that|each|per)\\b)', 文):
        ws = [w for w in m.group(1).split() if w not in ('more', 'fewer', 'less', 'additional', 'extra', 'other', 'new', 'of')]
        if not ws or ws[-1] in ('times', 'percent', 'more', 'left', 'total') or any((w in 功能詞 or w in 時間詞 for w in ws)):
            continue
        try:
            if G.讀句('They ' + ws[-1])[1]['詞性'] == 'v' and (not ws[-1].endswith('s')):
                continue
        except Exception:
            pass
        out.append((ws[:-1], ws[-1]))
    return out

def _是吃的(頭):
    try:
        from nltk.corpus import wordnet as wn
        return any((x.lexname() in ('noun.food', 'noun.plant') for x in wn.synsets(_單頭(頭), 'n')[:3]))
    except Exception:
        return False

def 核補物(原句, 新句, 記, 前句=None):
    核 = []
    新記 = []
    for r in 記:
        類, 填, 名 = (r[0], r[1], r[2])
        if 類.startswith('物·清單共用後面'):
            有修 = len(填.split()) >= 2
            位 = 新句.find(f'{填} {名}')
            後 = 新句[位 + len(填) + len(名) + 1:] if 位 >= 0 else ''
            m捐 = re.search('(\\d[\\d,]*) ((?:[a-z\\-]+ )*)' + re.escape(名.split()[-1]) + '\\b(?=[,.;?]|$| and\\b| or\\b| for\\b| to\\b| from\\b| in\\b| on\\b| at\\b)', 後)
            if not m捐 and (not 有修):
                新句 = 新句.replace(f'{填} {名}', 填, 1) if 位 >= 0 else 新句
                核.append(('清單往後借到的不是名詞，不補', 填, 名))
                continue
            對稱 = bool(m捐 and m捐.group(2).strip()) if 有修 else bool(re.match('^ (?:and|or) \\d', 後) or (m捐 and (not m捐.group(2).strip())))
            if 對稱:
                新記.append(r)
                continue
            新句 = 新句.replace(f'{填} {名}', 填, 1) if 位 >= 0 else 新句
            if 有修:
                前段 = 新句[:位] if 位 >= 0 else ''
                候 = [c for c in _數名們(前段) if c[0]] or [c for c in _數名們(前句 or '') if c[0]]
                頭們 = {_單頭(h) for _m, h in 候}
                if len(頭們) == 1:
                    頭 = 候[-1][1]
                    新句 = 新句.replace(填, f'{填} {頭}', 1)
                    新記.append(('物·修飾後面省略的名詞（往前找同樣有修飾的）', 填, 頭))
                    核.append(('清單往後借不對稱，改往前', 填, 頭))
                    continue
            核.append(('清單往後借不對稱，不補', 填, 名))
            continue
        if 類 == '未補':
            m位 = re.search('(?<![\\w$.])' + re.escape(填) + '(?!\\w)', 新句)
            if not m位:
                continue
            前段 = 新句[:m位.start()]
            帶修 = len(填.split()) >= 2 and 填.split()[-1] not in ('more', 'fewer', 'less', 'additional', 'extra', 'other', 'new')
            新名 = None
            if 帶修:
                候 = [c for c in _數名們(前段) if c[0]] or [c for c in _數名們(前句 or '') if c[0]]
                if len({_單頭(h) for _m, h in 候}) == 1:
                    新名 = 候[-1][1]
            else:
                候 = _數名們(前段) or _數名們(前句 or '')
                頭們 = []
                for _m, h in 候:
                    if _單頭(h) not in [_單頭(x) for x in 頭們]:
                        頭們.append(h)
                其餘 = 新句[m位.end():].lower()
                提到 = [h for h in 頭們 if re.search('\\b' + re.escape(_單頭(h)) + 's?\\b', 其餘)]
                選 = 提到[0] if len(提到) == 1 else None
                if 選 is None and re.search('\\b(?:ate|eats?|eaten|drank|drinks?|drunk|chew(?:s|ed)?|swallow(?:s|ed)?|tast(?:es|ed)|baked?|cook(?:s|ed)?)\\b', 原句.lower()):
                    吃 = [h for h in 頭們 if _是吃的(h)]
                    選 = 吃[0] if len(吃) == 1 else None
                if 選 is not None:
                    新名 = ' '.join(list(next((m_ for m_, h in reversed(候) if h == 選), [])) + [選])
            if 新名 is None:
                核.append(('先行詞有兩個以上、挑不出來，不補', 填, 名))
                continue
            新句 = 新句[:m位.end()] + ' ' + 新名 + 新句[m位.end():]
            新記.append(('物', 填, 新名))
            核.append(('先行詞有兩個以上，照修飾／動詞／句裡提到的挑', 填, 新名))
            continue
        if 類 == '物':
            數 = 填.split()[0]
            m位 = re.search('(?<![\\w$.])' + re.escape(填) + '\\b', 原句)
            前段 = 原句[:m位.start()] if m位 else ''
            同句候 = _數名們(前段)
            候 = 同句候 or _數名們(前句 or '')
            頭們 = []
            for _m, h in 候:
                if _單頭(h) not in [_單頭(x) for x in 頭們]:
                    頭們.append(h)
            if len(頭們) <= 1:
                新記.append(r)
                continue
            其餘 = (原句[m位.end():] if m位 else 原句).lower()
            提到 = [h for h in 頭們 if re.search('\\b' + re.escape(_單頭(h)) + 's?\\b', 其餘)]
            選 = None
            if len(提到) == 1:
                選 = 提到[0]
            elif re.search('\\b(?:ate|eats?|eaten|drank|drinks?|drunk|chew(?:s|ed)?|swallow(?:s|ed)?|tast(?:es|ed)|baked?|cook(?:s|ed)?)\\b', 原句.lower()):
                吃 = [h for h in 頭們 if _是吃的(h)]
                if len(吃) == 1:
                    選 = 吃[0]
            if 選 is None:
                新句 = 新句.replace(f'{填} {名}', 填, 1)
                核.append(('先行詞有兩個以上、挑不出來，不補', 填, ' / '.join(頭們)))
                continue
            if _單頭(選) == _單頭(名.split()[-1]):
                新記.append(r)
                continue
            修 = next((m_ for m_, h in reversed(候) if h == 選), [])
            新名 = ' '.join(list(修) + [選])
            新句 = 新句.replace(f'{填} {名}', f'{填} {新名}', 1)
            新記.append(('物', 填, 新名))
            核.append(('先行詞有兩個以上，照動詞／句裡提到的挑', 填, 新名))
            continue
        新記.append(r)
    m = re.search('\\b(\\d[\\d,]*) ([a-z\\-]+) ([a-z\\-]+s)\\b(,? and|,) (\\d[\\d,]*) ([a-z\\-]+)(?=[.,;]|$)', 新句)
    if m and m.group(5) not in ('1', 'one') and (not m.group(6).endswith('s')) and (m.group(6) not in ('more', 'fewer', 'less', 'left', 'each', 'total', 'extra', 'dozen', 'percent', 'times')):
        新句 = 新句[:m.end()] + ' ' + m.group(3) + 新句[m.end():]
        新記.append(('物·修飾後面省略的名詞（前一項是修飾＋名詞）', f'{m.group(5)} {m.group(6)}', m.group(3)))
        核.append(('單數的字當修飾，補上前一項的名詞', f'{m.group(5)} {m.group(6)}', m.group(3)))
    return (新句, 新記, 核)
_關係人 = '(?:friends?|brothers?|sisters?|mom|mum|mother|dad|father|parents?|cousins?|uncle|aunt|grandmother|grandma|grandfather|grandpa|grandparents?|sons?|daughters?|children|kids?|wife|husband|neighbou?rs?|teachers?|classmates?|family|siblings?|roommates?|boss|coworkers?|nephews?|nieces?|students?|teammates?|partner|coach|babysitter|twin|girlfriend|boyfriend|buddy|buddies|colleagues?)'
_關係修 = '(?:(?:best|little|big|older|younger|oldest|youngest|new|old|own|other|twin|elder|dear|good|close|next-door) )*'
所有格名 = {}

def 補所有格人(短, 問句=None):
    非人 = {'The', 'A', 'An', 'There', 'Each', 'Every', 'On', 'In', 'At', 'After', 'Before', 'Then', 'Later', 'If', 'When', 'It', 'They', 'He', 'She', 'We', 'Together', 'All', 'Some', 'Both', 'One', 'Two', 'Three', 'How', 'What', 'During', 'For', 'From', 'With', 'By', 'This', 'That', 'These', 'Those', 'Now', 'Yesterday', 'Today', 'Tomorrow', 'Last', 'Next', 'Half', 'Twice'}
    記 = []
    出 = []
    人們 = []
    上主 = None
    別名 = {}

    def 記號(主人, 關係):
        關係 = 關係.lower()
        if (關係, 主人) in 別名:
            return 別名[關係, 主人]
        t = 主人 + 's' + re.sub('[^a-z]', '', 關係)
        所有格名[t] = (關係, 主人)
        return t

    def 換(句, 主人, 起=0):

        def f(m):
            if 主人 is None:
                return m.group(0)
            if m.group('名'):
                別名[m.group('R').lower(), 主人] = m.group('名').strip()
                return m.group('名').strip()
            return 記號(主人, m.group('R'))
        return 句[:起] + re.sub('\\b(?:his|her|their) ' + _關係修 + '(?P<R>' + _關係人 + ")\\b(?P<名> [A-Z][a-z]+)?(?!'s)", f, 句[起:])

    def 明說(句):

        def f(m):
            if m.group('O') in 非人:
                return m.group(0)
            return 記號(m.group('O'), m.group('R'))
        return re.sub("\\b(?P<O>[A-Z][a-z]+)'s " + _關係修 + '(?P<R>' + _關係人 + ")\\b(?!'s)", f, 句)
    for s in 短:
        原 = s
        s = 明說(s)
        m首 = re.match('^(?:His|Her|Their) ' + _關係修 + '(?P<R>' + _關係人 + ")\\b(?P<名> [A-Z][a-z]+)?(?!'s)", s)
        if m首:
            if 上主 is not None and len(set(人們)) <= 1:
                if m首.group('名'):
                    別名[m首.group('R').lower(), 上主] = m首.group('名').strip()
                    頭 = m首.group('名').strip()
                else:
                    頭 = 記號(上主, m首.group('R'))
                s = 頭 + s[m首.end():]
                子主 = 頭
                s = 換(s, 上主, len(頭))
            else:
                子主 = None
        else:
            m主 = re.match('^([A-Z][a-z]+)\\b', s)
            子主 = m主.group(1) if m主 and m主.group(1) not in 非人 else None
            s = 換(s, 子主 if 子主 else 上主, len(子主) if 子主 else 0)
            if 子主 and 子主 not in 所有格名:
                上主 = 子主
                人們.append(子主)
        if s != 原:
            記.append(('所有格的人（his／her＋關係）換成專屬的名字', 原, s))
        出.append(s)
    新問 = 問句
    if 問句:
        q = 明說(問句)

        def fq(m):
            R = m.group('R').lower()
            有 = sorted({t for t, (r_, o_) in 所有格名.items() if re.sub('[^a-z]', '', r_) == re.sub('[^a-z]', '', R) and any((t in x for x in 出))}) + [v for (r_, o_), v in 別名.items() if r_ == R]
            有 = list(dict.fromkeys(有))
            if len(有) == 1:
                return 有[0]
            return m.group(0)
        q = re.sub('\\b(?:his|her|their) ' + _關係修 + '(?P<R>' + _關係人 + ")\\b(?!'s)", fq, q)
        if q != 問句:
            記.append(('所有格的人（his／her＋關係）換成專屬的名字', 問句, q))
            新問 = q
    return (出, 新問, 記)

def 補them(句, 上文物):
    if not 上文物 or not isinstance(上文物, dict) or (not 上文物.get('頭')):
        return (句, [])
    名 = ' '.join(list(上文物.get('修') or []) + [上文物['頭']] + list(上文物.get('尾') or []))
    記 = []

    def 換(m):
        記.append(('them 指回上文的數量名詞', m.group(0), f'{m.group(1)} {名}'))
        return f'{m.group(1)} {名}'
    新 = re.sub('(?<![\\w$.])(\\d[\\d,]*(?:\\.\\d+)?) of (?:them|those|these)\\b(?! [a-z]+s?\\b(?<!\\band)(?<!\\bto)(?<!\\bin)(?<!\\bon)(?<!\\bat)(?<!\\bfor)(?<!\\blater)(?<!\\bthen))', 換, 句)
    return (新, 記) if 記 else (句, [])

def 補物質(句們):
    記 = []
    新 = list(句們)
    單 = '(?:milliliters?|liters?|litres?|grams?|kilograms?|ounces?|pounds?|gallons?|cups?|quarts?|pints?|teaspoons?|tablespoons?)'
    for i_ in range(len(新)):
        if i_ == len(新) - 1 and (not re.search('\\d', 新[i_])):
            m問 = re.match('^(How many (' + 單 + ')) ((?:are|is|were|was|remain|remains|does|did|do|will)\\b.*)$', 新[i_])
            質問 = {m_.group(2) for s_ in 新[:i_] for m_ in re.finditer('\\b(' + 單 + ') of ((?:[a-z]+ )?[a-z]+?)(?= (?:in|into|from|to|on|at|and|for)\\b|[,.;]|$)', s_) if re.sub('s$', '', m_.group(1)) == re.sub('s$', '', m問.group(2))} if m問 else set()
            if m問 and len(質問) == 1:
                新[i_] = f'{m問.group(1)} of {list(質問)[0]} {m問.group(3)}'
                記.append(('單位後面省略的物質', 句們[i_], 新[i_]))
            continue

        def 換(m):
            u = re.sub('s$', '', m.group(2))
            質 = {m_.group(2) for s_ in 新[:i_ + 1] for m_ in re.finditer('\\b(' + 單 + ') of ((?:[a-z]+ )?[a-z]+?)(?= (?:in|into|from|to|on|at|and|for)\\b|[,.;]|$)', s_) if re.sub('s$', '', m_.group(1)) == u}
            if len(質) != 1:
                return m.group(0)
            記.append(('單位後面省略的物質', m.group(0), list(質)[0]))
            return f'{m.group(1)} {m.group(2)} of {list(質)[0]}'
        新[i_] = re.sub('\\b(\\d[\\d,.]*(?: more| extra)?) (' + 單 + ')\\b(?! of\\b)(?=[ ,.;]|$)', 換, 新[i_])
    return (新, 記)

def 補修飾(句們):
    記 = []
    體 = ' '.join(句們[:-1])
    配 = {}
    for m in re.finditer('\\b\\d[\\d,.]* (?:more |fewer |extra |additional )?((?:[a-z\\-]+ ){1,2})([a-z\\-]+s)\\b', 體):
        修 = m.group(1).strip()
        if any((w in 形容詞 or w in 功能詞 or w.endswith('ed') or w.endswith('ing') or (w in ('more', 'fewer', 'less', 'times', 'as', 'many', 'much', 'of', 'than', 'and', 'or', 'in', 'on', 'to', 'for', 'each', 'every')) for w in 修.split())):
            continue
        配.setdefault(m.group(2), set()).add(修)
    新 = list(句們)
    for 頭, 修們 in 配.items():
        if len(修們) != 1:
            continue
        修 = list(修們)[0]
        for i_ in range(len(新) - 1):

            def 換(m):
                記.append(('後面省掉的修飾', m.group(0), f'{修} {頭}'))
                return f'{m.group(1)}{修} {頭}'
            新[i_] = re.sub('(\\b\\d[\\d,.]* (?:more |fewer |extra |additional )?)' + re.escape(頭) + '\\b(?! of\\b)', 換, 新[i_])
    of配 = {}
    for m in re.finditer('\\b\\d[\\d,.]* (?:more |extra )?([a-z\\-]+s) of ([a-z\\-]+(?: [a-z\\-]+)?)(?= (?:in|on|at|to|into|from|for|and|with)\\b|[,.;]|$)', 體):
        if m.group(2).split()[0] not in ('the', 'his', 'her', 'their', 'them', 'those', 'these', 'it', 'which', 'a', 'an'):
            of配.setdefault(m.group(1), set()).add(m.group(2))
    for X, Y們 in of配.items():
        if len(Y們) != 1 or X in ('pieces', 'kinds', 'types', 'pairs'):
            continue
        Y = list(Y們)[0]
        for i_ in range(len(新) - 1):

            def 換of(m):
                記.append(('後面省掉的 of …', m.group(0), f'{X} of {Y}'))
                return f'{m.group(1)}{X} of {Y}'
            新[i_] = re.sub('(\\b\\d[\\d,.]* (?:more |extra |additional )?)' + re.escape(X) + '\\b(?! of\\b)', 換of, 新[i_])
    return (新, 記)

def 補respectively(句):
    m = re.match('^((?:[A-Z][a-z]+, )+(?:and )?[A-Z][a-z]+|[A-Z][a-z]+ and [A-Z][a-z]+) ([a-z]+) ((?:\\d[\\d.,]*, )+(?:and )?\\d[\\d.,]*|\\d[\\d.,]* and \\d[\\d.,]*) ([a-z][a-z \\-]*?),? respectively\\.?$', 句.strip())
    if not m:
        return ([句], [])
    名 = re.findall('[A-Z][a-z]+', m.group(1))
    數 = re.findall('\\d[\\d.]*', re.sub('(?<=\\d),(?=\\d{3})', '', m.group(3)))
    if len(名) != len(數) or len(名) < 2:
        return ([句], [])
    新 = [f'{n_} {_單動(m.group(2))} {x_} {m.group(4)}.' for n_, x_ in zip(名, 數)]
    return (新, [('respectively·一對一', 句, ' '.join(新))])

def 補說法(句們):
    記 = []
    新 = []
    for i_, s in enumerate(句們):
        if i_ == len(句們) - 1:
            新.append(s)
            continue
        原 = s

        def 乘(m):
            x = float(m.group(1)) * float(m.group(3))
            return f'{(int(x) if x == int(x) else x)} {m.group(4)}'
        s = re.sub('\\b(\\d+) ([a-z]+) of (\\d+) ([a-z][a-z \\-]*?) (?:apiece|each)\\b', 乘, s)
        s = re.sub('\\b(\\d[\\d,.]*) of (?:those|these) ((?:[a-z\\-]+ ){0,2}[a-z\\-]+s)\\b(?! (?:are|were|is|was|have|had)\\b)', '\\1 \\2', s)
        m = re.match('^(?:At [^,]+, )?(?:you|customers|people|shoppers|buyers) pay \\$(\\d[\\d.]*) for (?:one|a|an|each|every) ([a-z][a-z \\-]*?)\\.?$', s)
        if m:
            s = f'Each {m.group(2)} costs ${m.group(1)}.'
        s = re.sub('\\b(?:gets|got|picks up|picked up|takes|took) (\\d[\\d,.]* [a-z][a-z \\-]*?) at (?:that|this|the same) price\\b', 'buys \\1', s)
        全_ = ' '.join(句們)
        for 性 in ('female', 'male'):
            if re.search('\\b' + 性 + 's\\b', 全_):
                s = re.sub('\\b' + 性 + ' (?:members|students|people|employees|workers|participants|players)\\b', 性 + 's', s)
        片 = [s]
        m = re.match('^(.*?\\b\\d+ [a-z]+(?: of [a-z]+(?: [a-z]+)?)?), (?:with )?(\\d[\\d,.]*) ([a-z][a-z \\-]*?) (?:to|in|per) (?:a|an|each|every) ([a-z]+)\\.?$', s)
        if m:
            片 = [m.group(1).rstrip(' ,') + '.', f'Each {m.group(4)} has {m.group(2)} {m.group(3)}.']
        if 片 != [原]:
            記.append(('換個說法的事實句', 原, ' '.join(片)))
        新 += 片
    return (新, 記)
