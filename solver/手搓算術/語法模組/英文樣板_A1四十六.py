# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
import 規則語言 as _R
import 數詞 as _數詞表
import 題文正規
HERE = os.path.dirname(os.path.abspath(__file__))

def 全關():
    return '--不要A1四十六樣板' in sys.argv or os.environ.get('A1四十六') == '0'

def _A42():
    import 英文樣板_A1四十二 as A42
    return A42

def _拆(q):
    p = _A42().拆(q)
    if not p:
        s = [x for x in 題文正規.切句(q.strip(), '舊前瞻錢數') if x]
        if len(s) >= 2 and '?' not in q and re.match('(?:Find|Determine|Calculate|Compute|Work out) ', s[-1]):
            return ([x.strip() for x in s[:-1]], s[-1].strip())
        return None
    return ([x.strip() for x in p[0]], p[1].strip())

def _ok(v, 過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程) + [f'答：{v}']}

def _單(w):
    return _A42()._單(w.lower())

def _同(a, b):
    if not a or not b:
        return False
    a, b = (_單(a), _單(b))
    return a == b or a.rstrip('s') == b.rstrip('s')

def _名們(t):
    import 英文樣板_A1四十四 as A44
    out = []
    for w, a, b in A44.名位(t):
        if w.endswith('ing') and ' ' not in w:
            continue
        if w not in out:
            out.append(w)
    return out
_詞數 = {**_數詞表.一到(12), 'fifteen': 15, 'twenty': 20}
_數詞RX = '|'.join(_詞數)
_N = '(\\d+(?:\\.\\d+)?)'

def _值(w):
    w = w.lower().replace(',', '').lstrip('$')
    if w in _詞數:
        return Fraction(_詞數[w])
    try:
        return Fraction(w)
    except Exception:
        return None

def _數位(s):
    out = []
    for m in re.finditer(f'(?<![\\w./])\\$?(\\d+(?:,\\d{{3}})*(?:\\.\\d+)?(?:/\\d+)?)%?(?![\\w/])|(?<![\\w-])({_數詞RX})(?![\\w-])(?! (?:night|day|morning|afternoon|evening|weekend|time|years? ago|months? ago|weeks? ago|seasons? ago)\\b)', s, re.I):
        out.append((m.group(1) or m.group(2), m.start(), m.end()))
    return out
_分詞 = {'half': Fraction(1, 2), 'a half': Fraction(1, 2), 'one-half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one-third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one-quarter': Fraction(1, 4), 'one-fourth': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'one-fifth': Fraction(1, 5), 'two-thirds': Fraction(2, 3), 'three-quarters': Fraction(3, 4), 'three-fourths': Fraction(3, 4), 'two-fifths': Fraction(2, 5), 'three-fifths': Fraction(3, 5), 'four-fifths': Fraction(4, 5), 'three-eighths': Fraction(3, 8), 'one-sixth': Fraction(1, 6), 'one-eighth': Fraction(1, 8), 'one-tenth': Fraction(1, 10)}
_倍詞 = _R.值('運算·倍·字', '倍')
_分RX = '\\d+/\\d+|' + '|'.join(sorted(map(re.escape, _分詞), key=len, reverse=True))
_倍RX = f"(?:{_R.編譯('運算·倍·字', 位置='倍數.A1四十六.倍RX')}|(?:\\d+|{_數詞RX}) times|{_分RX})"

def _倍值(w):
    w = w.lower().strip()
    if w in _倍詞:
        return Fraction(_倍詞[w])
    if w in _分詞:
        return _分詞[w]
    m = re.fullmatch(f'(\\d+|{_數詞RX}) times', w)
    if m:
        return _值(m.group(1))
    if re.fullmatch('\\d+/\\d+', w):
        return Fraction(w)
    return None
_總RX = '\\b(?:in total|in all|altogether|total|combined|together|all together|so far|over the (?:two|three|four|both|\\d+) [a-z]+|over the (?:weekend|summer)|across (?:both|the (?:two|three|four|\\d+)) [a-z]+|over both [a-z]+|that day)\\b'
_月們 = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']
_期RX = '\\b(?:(?:on|in|during) )?(?:(?:the|her|his|their|its) )?(?P<L>monday|tuesday|wednesday|thursday|friday|saturday|sunday|' + '|'.join(_月們) + '|morning|afternoon|evening|yesterday|today|before lunch|after lunch|(?:first|second|third|fourth) (?:week|day|month|year)|(?:following|next|previous|prior) (?:week|day|month|year)|(?:week|day|month|year) after(?: that)?|(?:week|day|month|year) before|(?:last|this) (?:year|season|month|week)|(?:a|one|two|three) (?:years?|months?|weeks?|seasons?) ago)\\b'
_序詞 = re.compile('^(?:following|next) |^(?:week|day|month|year) after')
_前詞 = re.compile('^(?:previous|prior) |^(?:week|day|month|year) before')

def _期名(s):
    m = re.search(_期RX, s, re.I)
    return (m.group('L').lower(), m) if m else (None, None)

def _期段合計表(序, 值, 關, 原值):
    import 事實旁路 as 旁
    碼 = {x: f'p{i}' for i, x in enumerate(序, 1)}
    行 = ['# 來源：A1四十六 期段鏈合計（樣板旁路；期段量＋比較＋加總）']
    行 += [f"量 {碼[x]} = {(旁.字(原值[x]) if x in 原值 else '?')} ; 期段 {x}" for x in 序]
    行.append('量 T1 = ? ; 合計')
    for a, b, 種, c in 關:
        行.append(f"t0 比較({碼[a]}, {碼[b]}, 數量, {('差' if 種 == '加' else '倍')} {旁.字(c)})")
    行 += [f"t0 加總(T1, {', '.join((碼[x] for x in 序))})", '問 T1']
    return '\n'.join(行) + '\n'

def 期段鏈合計(q):
    p = _拆(q)
    if not p:
        return None
    陳, 問 = p
    if len(_名們(' '.join(陳) + ' ' + 問)) > 1:
        return None
    段們 = []
    for s in 陳:
        for x in re.split(',? (?:and|but|while) (?=(?:\\$?\\d|' + _數詞RX + ')\\b)', s):
            段們.append(x.strip())
    值 = {}
    關 = []
    序 = []
    匿 = 0
    物 = None
    錢 = None
    基 = None
    基物 = set()
    for s in 段們:
        數 = _數位(s)
        ht = re.split('\\bthan\\b', s, maxsplit=1)
        頭, 尾 = (ht[0], ht[1] if len(ht) > 1 else '')
        mm = re.search(f'\\b({_倍RX}) (?:that (?:amount|many|number|much)|as (?:much|many)|the (?:amount|number))\\b', 頭, re.I)
        if not 數 and (not mm):
            if _期名(s)[0] and re.search('\\d', s):
                return None
            continue
        if '%' in s or re.search('(?i)\\b(?:increased|decreased|rose|fell|grew|dropped|went up|went down) by\\b', s):
            return None
        if mm and re.search('(?i)\\b(?:more|fewer|less|lower|higher)\\b', s):
            return None
        if len(數) == 1 and (not mm) and (not 尾) and re.search('\\b(?:had|owned|offered|kept|held|already had)\\b', s) and re.search('\\bbefore (?!lunch)', s):
            if 基 is not None:
                return None
            基 = _值(數[0][0])
            基物 = set(re.findall('[a-z]+', s[數[0][2]:數[0][2] + 30])[:3])
            continue
        L, mL = _期名(頭)
        if L is None:
            if not 序 and (not mm) and (len(數) == 1):
                L = '起'
            else:
                return None
        前 = 序[-1] if 序 else None
        if _序詞.search(L):
            if 前 in _月們 and L.endswith('month'):
                L = _月們[(_月們.index(前) + 1) % 12]
            else:
                匿 += 1
                L = f'匿{匿}'
        elif _前詞.search(L):
            return None
        if L in 序:
            pass
        else:
            序.append(L)

        def 參照(t):
            R, _ = _期名(t)
            if R is None or _前詞.search(R) or (re.search('\\b(?:previous|prior|before)\\b', t) and R is None):
                return 前
            if R not in 序 or R == L:
                if R != L and 前 and 前.startswith('匿'):
                    return 前
                if R != L and R not in 序:
                    序.append(R)
                    return R
                return None
            return R
        if mm:
            k = _倍值(mm.group(1))
            if k is None:
                return None
            if len(數) != (1 if re.match('\\d|' + _數詞RX, mm.group(1), re.I) else 0):
                return None
            mas = re.search('(?i)\\bas (?:much|many)(?: [a-z]+)? as (.+)$', 頭)
            if mas:
                R = 參照(mas.group(1))
            else:
                R = 參照(尾) if 尾 else 前
            if R is None or R == L:
                return None
            關.append((L, R, '乘', k))
            continue
        if len(數) != 1:
            return None
        n, a, b = 數[0]
        v = _值(n)
        if v is None:
            return None
        後 = s[b:b + 40]
        if 錢 is None:
            錢 = '$' in s[max(0, a - 1):b]
        elif 錢 != ('$' in s[max(0, a - 1):b]):
            return None
        md = re.match('\\s*(?:([a-z]+(?: [a-z]+)?) )?(more|fewer|less|lower|higher|greater|extra)\\b', 後, re.I)
        if 尾:
            if not md:
                return None
            R = 參照(尾)
            if R is None or R == L:
                return None
            sg = -1 if md.group(2).lower() in ('fewer', 'less', 'lower') else 1
            關.append((L, R, '加', sg * v))
            if md.group(1) and (not 錢) and (物 is None):
                物 = md.group(1).split()
            continue
        if md:
            return None
        if L in 值 and 值[L] != v:
            return None
        值[L] = v
        if not 錢 and 物 is None:
            物 = re.findall('[a-z]+', 後)[:3]
    if len(序) < 2 or not 關:
        return None
    原值 = dict(值)
    for _ in range(len(關) + 2):
        for a, b, 種, c in 關:
            if b in 值 and a not in 值:
                值[a] = 值[b] + c if 種 == '加' else 值[b] * c
            elif a in 值 and b not in 值:
                值[b] = 值[a] - c if 種 == '加' else 值[a] / c
    for a, b, 種, c in 關:
        if a not in 值 or b not in 值:
            return None
        if 值[a] != (值[b] + c if 種 == '加' else 值[b] * c):
            return None
    if any((x not in 值 or 值[x] < 0 for x in 序)):
        return None
    ql = 問.lower()
    mq = re.match('(?i)how many ([a-z]+(?: [a-z]+)?) (?:did|does|do|were|was|has|have|had|are|is)\\b', 問) or re.match('(?i)what is the total number of ([a-z]+(?: [a-z]+)?) (?=[A-Z]|he |she |they )', 問)
    if mq:
        if 錢:
            return None
        w = mq.group(1).split()
        if not 物 or not any((_同(a, b) for a in w for b in 物)):
            return None
        if 基 is not None and (not any((_同(a, b) for a in w for b in 基物))):
            return None
    elif re.search('\\b(?:how much|amount|earned|made|taken in|take in|how many dollars)\\b', ql):
        if not 錢:
            return None
    else:
        return None
    if 基 is not None:
        if not re.search('\\bnow\\b', ql) or re.search('\\b(?:more|fewer|less|than)\\b', ql):
            return None
        for s in 段們:
            if re.search('\\bbefore (?!lunch)', s):
                continue
            if re.search('\\b(?:sold|lost|gave|removed|donated|spent|used|ate|broke|threw|retired|discarded)\\b', s):
                return None
            if (_數位(s) or re.search(_倍RX, s)) and (not re.search('\\b(?:added|adds|planted|bought|introduced|got|received|acquired|built|made|collected|displayed|purchased)\\b', s)):
                return None
        v = 基 + sum((值[x] for x in 序))
        return _ok(v, [f'短句：起始 {基}；' + '；'.join((f'{x} 加 {值[x]}' for x in 序)), f"所求：{基}＋{'＋'.join((str(值[x]) for x in 序))}＝{v}"])
    if re.search(_總RX, ql):
        mk = re.search('\\b(?:over|across) (?:the )?(two|three|four|both|\\d+) ', ql)
        if mk:
            k = {'both': 2}.get(mk.group(1)) or _值(mk.group(1))
            if k != len(序):
                return None
        if 'weekend' in ql and len(序) != 2:
            return None
        v = sum((值[x] for x in 序))
        __import__('事實旁路').吐表(q, 'A1四十六:期段鏈合計', lambda: _期段合計表(序, 值, 關, 原值))
        return _ok(v, ['短句：' + '；'.join((f'{x}＝{值[x]}' for x in 序)), '等式：' + '；'.join((f"{a}＝{b}{('＋' if 種 == '加' and c >= 0 else '−' if 種 == '加' else '×')}{(abs(c) if 種 == '加' else c)}" for a, b, 種, c in 關)), f"所求：合計＝{'＋'.join((str(值[x]) for x in 序))}＝{v}"])
    Q, _ = _期名(問)
    if Q and Q in 值 and (not re.search('\\b(?:more|fewer|less|than|difference)\\b', ql)):
        return _ok(值[Q], ['短句：' + '；'.join((f'{x}＝{值[x]}' for x in 序)), f'所求：{Q}＝{值[Q]}'])
    return None
_停 = {'each', 'apiece', 'in', 'per', 'and', 'into', 'inside', 'plus', 'to', 'on', 'at', 'for', 'that', 'which'}
_泛物 = {'item', 'thing', 'object'}
_免RX = '\\b(?:free of charge|for free|complimentary|cost (?:(?:her|him|them|me|us) )?nothing|at no (?:cost|charge)|no charge|free|waives? the fee)\\b'
_減RX = '\\b(?:shorter|reduced|shortened|decrease|decreased|removed|cut (?:down|off)?|trimmed|less)\\b'
_長單 = '(?:inches|inch|feet|foot|yards?|meters?|metres?|centimeters?|millimeters?|kilometers?|miles?|cm|m)'
_入動 = '(?:gave|gives|handed|hands|passed|sent|brought)'
_出動 = '(?:carried off|took|takes|dropped|lost|loses|rolled|wandered off|ran away|ruined|rotten|borrowed|borrow|keep|take|ate|eaten|broke|broken|spoiled|stolen|gave|gives|sold|donated|used|flew away|escaped|went missing|melted|popped|spilled)'
_題物 = {'question', 'problem', 'item', 'exercise', 'word', 'answer'}
_類K = f'(?:twice|double|triple|thrice|half|(?:\\d+|{_數詞RX}) times)'

def _類鍵(np):
    ws = re.sub('(?i)^(?:the|a|an|his|her|its|their)\\s+', '', np.strip()).lower().split()
    if not ws:
        return None
    ws[-1] = _單(ws[-1])
    return ' '.join(ws)
_鏈分 = f'(\\d+/\\d+|\\d+(?:\\.\\d+)?%|{_分RX})'

def _鏈值(w):
    w = w.lower()
    if w.endswith('%'):
        return Fraction(w[:-1]) / 100
    return _倍值(w)

def _幹(w):
    return w.lower().rstrip('s')[:6]
族們 = (('期段鏈合計', 期段鏈合計),)
觸發詞 = {'期段鏈合計': {'than', 'twice', 'times', 'double', 'previous'}, '盒裝合計寬': {'each', 'apiece', 'per', 'single'}, '總量減每份寬': {'equally', 'evenly'}, '部分免費寬二': {'free', 'complimentary', 'nothing', 'no charge', 'waive', 'waives'}, '縮短百分比寬': {'shorter', 'reduced', 'shortened', 'decrease', 'removed', 'cut', 'trimmed'}, '錢分數再花': {'/', 'half', 'third', 'quarter', 'fourth', 'fifth'}, '倍後加': {'years', 'after growing', 'after planting', 'after adding', 'after buying', 'after getting'}, '單人帳模擬': {'half', '/', 'times', 'twice', 'double', 'of them', 'remaining', 'remained', 'left'}, '兩處減賣': {'sold', 'still'}, '倍關係合計': {'twice', 'double', 'times', 'triple'}, '單價加一件': {'each', 'apiece', 'per'}, '速度面積寬': {'mph', 'miles per hour', 'miles an hour'}, '清單加計': {'plan', 'plans', 'intends', 'expects', 'anticipates', 'wants', 'will'}, '免運差額': {'free shipping', 'free delivery', 'minimum', 'delivery fee', 'complimentary delivery', 'threshold', 'at least'}, '正確率反推寬': {'right', 'correctly'}, '比例部分寬': {'%', '/'}, '缺席百分比': {'show up', 'stay away', 'cancel', 'never arrive', "won't"}, '子集分數鏈': {'of', 'who', 'were'}, '多項單價合計': {'each', 'apiece', 'per'}, '多類關係網': {'as many', 'the number of', 'times', 'twice', 'half', 'fewer', 'more'}}
_我 = 'A1線第四十六任'
_NIM = {'誰': _我, '時間': '12-03 22:3x', '依據': 'NIM 第四輪（NIM候選_1203.jsonl 第 439 列起）A1 種子拒答 依族統計', '實作': _我}
族來源 = {名: dict(_NIM) for 名, _ in 族們}
族來源['速度面積寬'] = {'誰': _我, '時間': '12-03 22:5x；12-04 00:0x 加所求單位護欄', '依據': 'NIM 第四輪 速度面積-2／3；護欄＝GPT 面積審查 23:10（急件）', '實作': _我}
族來源['子集分數鏈'] = {'誰': '', '時間': '12-04 01:0x', '依據': '47 手拆 train-791（Of the … 子集分數鏈）', '實作': _我}
族來源['多項單價合計'] = {'誰': _我, '時間': '12-04 02:5x', '依據': 'GSM8K 開發半拒答抽 20 手拆 train-6936', '實作': _我}
族來源['多類關係網'] = {'誰': '', '時間': '12-04 03:5x', '依據': '47 手拆 train-2548、train-783（錯題公開區）；seven times more＝7 倍（ 裁定）', '實作': _我}
族來源['面積所求單位護欄'] = {'誰': '', '時間': '12-04 00:0x', '依據': 'GPT 面積審查 23:10（splorch units／hectares 頂替、map in acres 誤取）；程式在 A1四十五.未知單位／所求單位(目標=)、A1三十九.速度面積', '實作': _我}

def 觸發(名, q):
    t = q.lower()
    return any((w in t if ' ' in w or not w.isalpha() else re.search(f'\\b{w}\\b', t) for w in 觸發詞.get(名, ())))

def 試(q):
    if 全關():
        return None
    多時點 = len({m.lower() for m in re.findall('(?i)\\b(?:last|this|next) (?:year|month|week|season)\\b|\\b(?:yesterday|today|tomorrow)\\b', q)}) >= 2
    p = _拆(q)
    if p:
        陳文 = ' '.join(p[0])
        問名 = [x for w in _名們(p[1]) for x in w.split() if x not in ('What', 'How', 'Find', 'Determine', 'Calculate', 'Compute', 'In')]
        if any((not re.search(f"\\b{re.escape(w[:-1] if w.endswith('s') else w)}", 陳文) for w in 問名)):
            return None
    for 名, f in 族們:
        if f'--不要A1四十六{名}' in sys.argv or not 觸發(名, q):
            continue
        if 多時點 and 名 != '期段鏈合計':
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
