# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction as _F
import 英文讀解_四八守 as _八

def _開(名=''):
    if os.environ.get('英文讀解_四九無') == '1':
        return False
    return not 名 or f'--不要讀解_四九{名}' not in sys.argv

def _過數(r):
    行 = _八._過程(r)
    return (set().union(*(_八._數們(x) for x in 行)) if 行 else set(), ' '.join(行).lower())

def _根(w):
    w = w.lower()
    for 尾, 換 in (('ies', 'y'), ('ves', 'f'), ('es', ''), ('s', '')):
        if w.endswith(尾) and len(w) - len(尾) >= 3:
            return w[:-len(尾)] + 換
    return w

def _所求非已知(q, r):
    v = r.get('value')
    if v is None:
        return None
    s = _八._句(q)
    陳數 = _八._數們(re.sub('\\$', ' ', ' '.join(s[:-1])))
    if v not in 陳數 or len(陳數) < 2:
        return None
    if v in _八._數們(re.sub('\\$', ' ', s[-1])):
        return None
    文 = ' '.join((str(x) for x in r.get('過程', []) if not str(x).startswith('答：')))
    if re.search('帳不變|沒有任何[^，。]*轉移', 文):
        return None
    if '--不要讀解_五二收窄' not in sys.argv and re.search('lcm\\(|gcd\\(|最小公倍數|最大公因數|已知 [A-Z]=|取 1 個 \\w+ 來推|起點 \\d[\\d.,]* \\w+（[^）]*）|減 \\d|÷\\s*\\d|\\d\\s*÷', 文):
        return None
    if re.search('[+\\-−×÷*/＋Σ]|補集|量和|加總|合計|其餘|→|（[得失]）|→\\s*[得失]|流[出入]', 文):
        求 = next((m.group(1).strip() for x in _八._過程(r) for m in [re.match('所求：([a-z][a-z ]*)$', x)] if m), None)
        if not 求:
            return None
        import 英文讀解_A1七八 as _A78
        if _A78.所求有式(求, _八._過程(r), v):
            return None
    return f'所求非已知：答 {v} 就是題中直接給的數，其他條件都沒用上'
_虛動 = {'be', 'have', 'do', 'get', 'make', 'take', 'go', 'come', 'want', 'need', 'will', 'would', 'can', 'could', 'let', 'say'}

def _動根們(t):
    out = set()
    try:
        from nltk.corpus import wordnet as wn
    except Exception:
        return out
    for w in re.findall('[a-z]+', t.lower()):
        if len(w) < 3:
            continue
        b = wn.morphy(w, wn.VERB)
        前 = t.lower()[:t.lower().find(w)].split()[-1:] if w in t.lower() else []
        if b and b not in _虛動 and (w != b or not wn.synsets(w, wn.NOUN) or 前 in (['to'], ['did'], ['does'], ['do'], ['will'], ['would'], ['can'])):
            out.add(b)
    return out

def _干擾須無關(q, r):
    s = _八._句(q)
    干 = [m.group(1) for x in r.get('過程', []) for m in [re.search('【未用：干擾】\\s*(\\d+(?:\\.\\d+)?)', str(x))] if m]
    if not 干:
        return None
    問動 = _動根們(s[-1])
    for n in 干:
        if re.search(f'(?<![\\d.]){re.escape(n)}(?![\\d.])', s[-1]):
            return f'干擾須無關：{n} 標干擾，但它寫在問句裡（問句的條件）'
        for i, t in enumerate(s[:-1]):
            if not re.search(f'(?<![\\d.]){re.escape(n)}(?![\\d.])', t):
                continue
            同 = 問動 & _動根們(t)
            if 同 and '--不要讀解_五二收窄' not in sys.argv:
                if re.search('\\b(?:initially|at first|originally|in the beginning|to begin with|at the start)\\b', s[-1], re.I) and i > 0:
                    continue
                if re.search('\\bhow many (?:more|fewer|less)\\b.*\\bthan\\b', s[-1], re.I) and re.match('(?:If )?[A-Z][a-z]+ (?:has|had|have) \\d[\\d,.]* [a-z]+\\.?$', t.strip()):
                    continue
            if 同:
                return f"干擾須無關：{n} 標干擾，但那句和問句同一個動作（{'、'.join(sorted(同))}）"
            if i + 1 < len(s) - 1 and re.match('(?:Each|Every)(?: one| of them| of these| of those)?\\b|(?:They|It) ', s[i + 1]):
                return f'干擾須無關：{n} 標干擾，但下一句「{s[i + 1][:30]}」接著講它'
    return None
_否定縮寫 = {'cannot', 'cant', 'wont', 'dont', 'doesnt', 'didnt', 'isnt', 'arent', 'wasnt', 'werent', 'hasnt', 'havent', 'hadnt', 'couldnt', 'wouldnt', 'shouldnt', 'mustnt', 'neednt', 'shant', 'aint', 'doesn', 'didn', 'wasn', 'isn', 'aren', 'weren', 'hasn', 'haven', 'hadn', 'couldn', 'wouldn', 'shouldn', 'mustn', 'needn', 'shan'}
_功能字 = {'everyone', 'everybody', 'everything', 'someone', 'somebody', 'something', 'anyone', 'anybody', 'anything', 'nobody', 'nothing', 'none', 'else', 'whoever', 'whatever', 'yourselves', 'ourself'}
_不規則過去 = {'sat': 'sit', 'sold': 'sell', 'took': 'take', 'gave': 'give', 'made': 'make', 'went': 'go', 'came': 'come', 'bought': 'buy', 'brought': 'bring', 'kept': 'keep', 'left': 'leave', 'lost': 'lose', 'paid': 'pay', 'spent': 'spend', 'sent': 'send', 'wrote': 'write', 'ran': 'run', 'ate': 'eat', 'grew': 'grow', 'drew': 'draw', 'built': 'build', 'caught': 'catch', 'taught': 'teach', 'found': 'find', 'held': 'hold', 'laid': 'lay', 'led': 'lead', 'read': 'read', 'rode': 'ride', 'sang': 'sing', 'swam': 'swim', 'threw': 'throw', 'won': 'win', 'set': 'set', 'cut': 'cut', 'put': 'put'}

def _非生字(w, wn):
    if w in _否定縮寫 or w in _功能字:
        return True
    for 尾, 補 in (('ied', 'y'), ('ies', 'y'), ('ying', 'ie'), ('ed', ''), ('ed', 'e'), ('ing', ''), ('ing', 'e'), ('es', ''), ('s', ''), ('ers', ''), ('ers', 'e'), ('er', ''), ('er', 'e')):
        if w.endswith(尾) and len(w) - len(尾) >= 3:
            幹 = w[:len(w) - len(尾)] + 補
            if wn.synsets(幹, wn.VERB):
                return True
            if len(幹) >= 4 and 幹[-1] == 幹[-2] and wn.synsets(幹[:-1], wn.VERB):
                return True
    for i in range(4, len(w) - 2):
        前, 後 = (w[:i], w[i:])
        if wn.synsets(前) and (wn.morphy(後, wn.VERB) or 後 in _不規則過去) and (len(後) >= 3):
            return True
    return False

def _已學(w):
    import 方向綁定
    return 方向綁定.已學(w)

def _生字動詞(q, r, 認學=True):
    try:
        from nltk.corpus import wordnet as wn
    except Exception:
        return None
    if '結構流向' in ' '.join(map(str, r.get('過程', []) if isinstance(r, dict) else [])):
        return None
    for t in _八._句(q)[:-1]:
        if not re.search('\\d', t):
            continue
        for m in re.finditer('(?:\\b(?!The\\b|A\\b|An\\b|This\\b|That\\b|These\\b|Those\\b|Each\\b|Every\\b|His\\b|Her\\b|Their\\b|Its\\b|My\\b|Our\\b|Your\\b|If\\b|When\\b|After\\b|Then\\b|On\\b|In\\b|At\\b)[A-Z][a-z]*|\\b[Hh]e|\\b[Ss]he|\\b[Tt]hey|\\b[Ww]e|\\b[Ii]t)\\s+([a-z]{3,})\\b', t):
            w = m.group(1)
            if w == 'you':
                continue
            if w in _八._數詞 or wn.synsets(w) or wn.morphy(w):
                continue
            if _非生字(w, wn):
                continue
            if 認學 and _已學(w):
                continue
            if w in {'the', 'and', 'for', 'but', 'with', 'from', 'into', 'onto', 'than', 'then', 'this', 'that', 'these', 'those', 'his', 'her', 'their', 'its', 'our', 'your', 'she', 'him', 'they', 'them', 'who', 'whom', 'which', 'what', 'each', 'every', 'some', 'any', 'all', 'both', 'per', 'off', 'out', 'was', 'were', 'has', 'had', 'does', 'did', 'will', 'would', 'can', 'could', 'should', 'may', 'might', 'must', 'into', 'upon', 'onto', 'about', 'after', 'before', 'while', 'because', 'since', 'until', 'there', 'here', 'where', 'when', 'how', 'many', 'much', 'more', 'less', 'fewer', 'other', 'another', 'own', 'same', 'such', 'only', 'also', 'just', 'yet', 'than', 'of', 'to', 'in', 'on', 'at', 'by', 'an', 'as', 'if', 'or', 'so', 'not', 'too', 'very', 'himself', 'herself', 'themselves', 'itself', 'myself', 'yourself', 'ourselves', 'whose', 'whether', 'though', 'although', 'unless', 'within', 'without', 'between', 'among', 'during', 'against', 'through', 'toward', 'towards', 'across', 'behind', 'beside', 'besides', 'beyond', 'near', 'over', 'under'}:
                continue
            return f'生字動詞：「{t[:50]}」的 {w} 字典查不到，方向是猜的'
    return None
_比問RE = re.compile('\\bhow (?:many|much)(?: [a-z]+){0,3}? (?:more|fewer|less|farther|further|longer|shorter|taller|heavier|older|younger)\\b|\\bhow much (?:more|less)\\b|\\bdifference\\b', re.I)

def _比較問要差(q, r):
    s = _八._句(q)
    if not _比問RE.search(s[-1]):
        return None
    if re.search('\\b(?:more|less|fewer) than\\b', s[-1], re.I) and (not re.search('\\bhow (?:many|much) (?:more|less|fewer)\\b', s[-1], re.I)):
        return None
    if re.search('\\bhow (?:many|much)(?: [a-z]+){0,3}? (?:more|fewer|less)\\b', s[-1], re.I) and (not re.search('\\bthan\\b|\\b(?:have|has|own|owns|hold|holds)\\b', s[-1], re.I)):
        return None
    行 = [str(x) for x in r.get('過程', []) if not str(x).startswith('答：')]
    文 = ' '.join(行)
    if re.search('[−\\-]|差|減|少|比較|剩|補|目標|求 a', 文) or sum((x.startswith('所求：') for x in 行)) >= 2:
        return None
    if not re.search('[+＋Σ]|累加|合計|加總', 文):
        return None
    return '比較問要差：問多幾個／差多少，過程卻是加總、沒有減法'

def _所求是物(q, r):
    for x in _八._過程(r) + [str(y) for y in r.get('過程', []) if str(y).startswith('所求：')]:
        m = re.match('所求：([^＝=]+)[＝=]', str(x))
        if not m:
            continue
        X = m.group(1).strip()
        if re.search('[一-鿿]', X):
            continue
        字 = X.split()
        if re.search('[［「]|\\d\\s*[−\\-+×÷]\\s*\\S', X):
            continue
        問 = re.search('\\bhow many\\s+((?:[A-Za-z\\-]+\\s+){1,3}?)(?:are|is|were|was|did|does|do|has|have|had)\\b', _八._句(q)[-1], re.I)
        if 問 and len(問.group(1).split()) >= 2 and all((w.lower()[:5] in X.lower() for w in 問.group(1).split())):
            continue
        if len(字) > 6 or ',' in X or re.match('(?:of|are|is|were|was|as|have|has)\\b', X):
            return f'所求是物：所求「{X[:40]}」是一段子句，不是物'
    return None
_寬數詞 = {'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12}
_數字詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12}

def _數們句(t):
    return _八._數們(re.sub('\\$', ' ', t))

def _數字詞有出處(q, r):
    過, 文 = _過數(r)
    if not 過:
        return None
    s = _八._句(q)
    條 = re.split('\\b(?:how|what)\\b', s[-1], maxsplit=1, flags=re.I)[0]
    for t in s[:-1] + [條]:
        for m in re.finditer('(?<![-\\w])(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\\b(?!-)(?! (?:thirds?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|halves|quarters?|times|hundred|thousand))', t, re.I):
            w = m.group(1).lower()
            v = _F(_數字詞[w])
            if re.search('\\b(?:the|these|those|both|all)\\s+$', t[:m.start()], re.I):
                continue
            if re.match('\\s+(?:weeks?|days?|hours?|minutes?|months?|years?|seconds?)\\b', t[m.end():], re.I):
                continue
            if re.match('\\s+of (?:his|her|their|my|our|its|the) (?:favorite|best)\\b', t[m.end():], re.I):
                continue
            底 = _八._題數(q) | 過 | {_F(_寬數詞[x]) for x in re.findall('[a-z]+', q.lower()) if x in _寬數詞}
            if v in 過 or v + 1 in 過 or w in 文 or any((b * v in 過 or b / v in 過 for b in 底 if b and b * v != b)):
                continue
            if any((x - v in 底 - {v} or x + v in 底 - {v} for x in 過)):
                continue
            if re.search('\\b(?:first|second|third|the other|one of (?:the|them)|another|both|either)\\b', q[q.find(t) + m.end() if q.find(t) >= 0 else 0:], re.I):
                continue
            if t is not 條 and (not _數們句(t)):
                問實 = _八._實(s[-1])
                別句 = [u for u in s[:-1] if u is not t and _八._數們(u) and _八._數們(u) & 過] + ([條] if _八._數們(條) & 過 else [])
                if 別句 and max((len(問實 & _八._實(u)) for u in 別句)) >= len(問實 & _八._實(t)) + 2:
                    continue
            if re.match('\\s+(?:[a-z\\-]+\\s+){0,3}?(?:more|less|fewer)\\b[^.?!]{0,40}\\bthan\\b', t[m.end():], re.I) and any((x - v in 底 | {b / k for b in 底 for k in (2, 3, 4)} or x + v in 底 | {b / k for b in 底 for k in (2, 3, 4)} for x in 過)):
                continue
            if '--不要讀解_五二收窄' not in sys.argv:
                i = s.index(t) if t in s else -1
                鄰 = _數們句(t) | (_數們句(s[i + 1]) if 0 <= i < len(s) - 2 else set())
                if len(鄰) == int(v) and 鄰 <= 過:
                    continue
                if re.search('\\b(?:between|of) two numbers\\b', t, re.I) and re.search('\\b(?:smaller|larger|bigger|greater|other) number\\b', q, re.I):
                    continue
                if re.search('\\b(?:his|her|their|my|our)\\s+$', t[:m.start()], re.I) and re.match('\\s+favou?rite\\b', t[m.end():], re.I):
                    continue
            return f'數字詞有出處：「{m.group(0)}」＝{v}，過程沒有用到'
    return None

def _比較句有差(q, r):
    過, 文 = _過數(r)
    if not 過:
        return None
    題 = _八._題數(q)
    for t in _八._句(q)[:-1]:
        for m in re.finditer('(?<![\\d.])(\\d+(?:\\.\\d+)?)\\s+(?:[a-z\\-]+\\s+){0,3}?(more|less|fewer)\\b[^.?!]{0,60}?\\bthan\\b', t, re.I):
            n = _F(m.group(1))
            if re.search(f'[+\\-−＋]\\s*{re.escape(m.group(1))}(?![\\d.])', 文):
                continue
            if re.search('\\btimes\\s*$', t[m.start():m.end()].split(m.group(2))[0], re.I):
                continue
            if re.search(f'差\\D{{0,3}}{re.escape(m.group(1))}(?![\\d.])|未用[^】]*】\\s*{re.escape(m.group(1))}(?![\\d.])', 文):
                continue
            if any((b + n in 過 or b - n in 過 for b in (題 | 過) - {n} if b)):
                continue
            後 = t[m.end():m.end() + 30].lower()
            fm = re.match('\\s*(twice|double|triple|half|(\\d+|two|three|four|five|six|seven|eight|nine|ten) times)\\b', 後)
            if fm:
                k = fm.group(1)
                f = {'twice': _F(2), 'double': _F(2), 'triple': _F(3), 'half': _F(1, 2)}.get(k) or (_F(fm.group(2)) if fm.group(2)[0].isdigit() else _F(_數字詞[fm.group(2)]))
                if any((f * b + n in 過 or f * b - n in 過 for b in 題 | 過 if b)):
                    continue
            return f'比較句有差：「{m.group(0)[:40]}」，過程找不到 ±{n} 的那一份'
    return None
_比例RE = re.compile('%|\\bpercent\\b|\\bhalf\\b|\\bthirds?\\b|\\bfourths?\\b|\\bquarters?\\b|\\bfifths?\\b|\\d+/\\d+', re.I)
_功能詞 = {'the', 'a', 'an', 'of', 'on', 'in', 'at', 'her', 'his', 'their', 'its', 'and', 'are', 'is', 'have', 'has', 'had', 'were', 'was', 'located', 'with', 'to'}

def _總非部分(q, r):
    總 = next((m.group(1) for x in r.get('過程', []) for m in [re.match('短句：(?:總|整體)\\s*(\\d+(?:\\.\\d+)?)', str(x))] if m), None)
    if not 總:
        return None
    s = _八._句(q)

    def 二元(t):
        w = [x for x in re.findall('[a-z]+', t.lower()) if x not in _功能詞]
        return {(w[i], w[i + 1]) for i in range(len(w) - 1)}
    for i, t in enumerate(s):
        m = re.search(f'(?<![\\d.]){re.escape(總)}(?![\\d.])\\s+([^,;?]*)', t)
        if not m:
            continue
        尾 = 二元(m.group(1))
        for j, u in enumerate(s):
            if j != i and _比例RE.search(u) and 尾 & 二元(u):
                return f"總非部分：總 {總} 那句的「{' '.join(next(iter(尾 & 二元(u))))}」是比例句裡的一部分，不是總"
    return None
_段RE = re.compile('\\b(\\d+(?:\\.\\d+)?) ([a-z][a-z\\-]*) (?:on|in|at|during) (?:the )?([a-z]+)\\b', re.I)

def _列舉異物(q, r):
    s = _八._句(q)
    問 = s[-1]
    m問 = re.search('\\bhow many ([a-z][a-z\\-]*)\\b', 問, re.I)
    if not m問 or not re.search('\\b(?:in total|altogether|in all|combined)\\b', 問, re.I):
        return None
    x = _根(m問.group(1).lower())
    過 = _過數(r)[0]
    for t in s[:-1]:
        段們 = list(_段RE.finditer(t))
        if len(段們) < 2:
            continue
        物們 = [_根(m.group(2).lower()) for m in 段們]
        if x not in 物們:
            continue
        for m, 物 in zip(段們, 物們):
            if 物 != x and (not re.fullmatch(_量詞RE, m.group(2), re.I)) and (_F(m.group(1)) not in 過):
                return f'列舉異物：「{t[:60]}」的時段列舉夾了 {m.group(1)} {m.group(2)}（問的是 {m問.group(1)}），略過它有歧義'
    return None
_量詞RE = '(?:hours?|minutes?|seconds?|days?|weeks?|months?|years?|dollars?|cents?|miles?|kilometers?|km|meters?|feet|foot|inches?|pounds?|ounces?|kg|kilograms?|grams?|liters?|gallons?|cups?|times|percent)'
來源 = {}
_守們 = (('所求非已知', _所求非已知), ('干擾須無關', _干擾須無關), ('生字動詞', _生字動詞), ('比較問要差', _比較問要差), ('所求是物', _所求是物), ('總非部分', _總非部分), ('數字詞有出處', _數字詞有出處), ('比較句有差', _比較句有差), ('列舉異物', _列舉異物))

def 守(q, r):
    if not isinstance(r, dict) or r.get('status') != 'ok' or (not _開()):
        return r
    for 名, f in _守們:
        if not _開(名):
            continue
        try:
            因 = f(q, r)
        except Exception:
            因 = None
        if 因:
            if _八.題型只通報():
                if _八.省略類(f'四九{名}') != '③':
                    return _八.題型通報(r, f'四九{名}', 因)
                報 = _八.題型通報(r, f'四九{名}', 因)['通報']
                因 = f'讀英文四九守門·③多讀法·{因}'
                return {'status': 'refuse', '路由': r.get('路由', '英文讀解'), 'value': None, '推測': False, '拒因': 因, '通報': 報, '過程': [*[x for x in r.get('過程', []) if not str(x).startswith('答：')], f"沒答：{因}（原答 {r.get('value')}）"]}
            因 = f'讀英文四九守門·{因}'
            return {'status': 'refuse', '路由': r.get('路由', '英文讀解'), 'value': None, '推測': False, '拒因': 因, '過程': [*[x for x in r.get('過程', []) if not str(x).startswith('答：')], f"沒答：{因}（原答 {r.get('value')}）"]}
    return r
