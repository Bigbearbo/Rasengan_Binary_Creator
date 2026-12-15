# -*- coding: utf-8 -*-
import os
import re
from fractions import Fraction as F
import 概念詞 as C
import 數詞 as _數詞表

def 開():
    return os.environ.get('關係列', '1') != '0'

def _正(節):
    return C.正規(節)

def _中(節, 文):
    return re.search(f"(?i)(?<![\\w'])(?:{_正(節)})(?![\\w])", 文)
_數字 = {**_數詞表.一到(19), 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100}

def _分母們():
    out = {}
    for w in C.說法('關係·分母詞'):
        for k, v in _數字.items():
            if w in (k + 'th', {'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth', 'twelve': 'twelfth', 'twenty': 'twentieth', 'thirty': 'thirtieth', 'forty': 'fortieth', 'fifty': 'fiftieth'}.get(k, '')):
                out[w] = v
    out['quarter'] = 4
    return out

def _值(s):
    s = s.lower().replace(',', '').lstrip('$')
    if re.fullmatch('\\d+(?:\\.\\d+)?', s):
        return F(s)
    return F(_數字[s]) if s in _數字 else None

def _量式():
    數字 = '|'.join(sorted(_數字, key=len, reverse=True))
    分母 = '|'.join(sorted(_分母們(), key=len, reverse=True))
    倍K = _正('比較·倍·K')
    比例 = _正('運算·比例')
    return re.compile(f'(?i)(?<![\\w$.])(?:(?P<分>(?:\\d+|{數字}|a)[- ](?:{分母})s?|\\d+/\\d+|\\d+(?:\\.\\d+)?\\s*(?:%|percent\\b)|{比例})(?=\\s+of\\b)|(?P<倍>{倍K})|(?P<數>\\$?\\d[\\d,]*(?:\\.\\d+)?|(?:{數字})(?![\\w-])))')

def _分值(s):
    s = s.lower().strip()
    if (m := re.fullmatch('(\\d+)/(\\d+)', s)):
        return F(int(m.group(1)), int(m.group(2)))
    if (m := re.fullmatch('(\\d+(?:\\.\\d+)?)\\s*(?:%|percent)', s)):
        return F(m.group(1)) / 100
    if (m := re.fullmatch('(\\w+)[- ](\\w+?)s?', s)):
        a = 1 if m.group(1) == 'a' else _值(m.group(1))
        b = _分母們().get(m.group(2))
        if a is not None and b:
            return F(a) / b
    v = C.值表('運算·比例', '比例') if False else {}
    return {'half': F(1, 2), 'a third': F(1, 3), 'one third': F(1, 3), 'a quarter': F(1, 4)}.get(s, v.get(s))

def _倍值(s):
    s = s.lower()
    if (m := re.match('(\\S+) times', s)):
        return _值(m.group(1))
    v = C.值表('運算·倍·字', '倍')
    return F(v[s]) if s in v else None

def _根(w):
    w = w.lower().strip()
    if len(w) > 3 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 4 and w.endswith(('ches', 'shes', 'xes', 'sses', 'oes')):
        return w[:-2]
    return w[:-1] if len(w) > 3 and w.endswith('s') and (not w.endswith('ss')) else w
_虛 = {'the', 'a', 'an', 'of', 'some', 'more', 'fewer', 'less', 'than', 'and', 'or', 'in', 'on', 'at', 'to', 'for', 'each', 'every', 'per', 'with', 'from', 'by', 'into', 'are', 'is', 'was', 'were', 'there', 'do', 'does', 'did', 'have', 'has', 'had', 'will', 'can', 'could', 'would', 'left', 'now', 'total', 'altogether', 'remaining', 'all', 'that', 'be', 'been'}

def _名詞串(文):
    字 = re.findall("[A-Za-z][A-Za-z\\-']*|[,.;?]", 文)
    out = []
    for w in 字:
        if w in ',.;?' or (w.lower() in _虛 and (not (w.lower() == 'of' and out))):
            break
        out.append(w.lower())
        if len(out) >= 4:
            break
    while out and out[-1] == 'of':
        out.pop()
    if not out:
        return ''
    if 'of' in out:
        i = out.index('of')
        return ' '.join(out[:i] + ['of'] + [_根(x) for x in out[i + 1:]]) if i else ''
    return ' '.join(out[:-1] + [_根(out[-1])])

def _頭(物):
    return 物.split(' of ')[-1].split()[-1] if 物 else ''

def _主詞(句):
    import 詞形通用 as G
    R = G.讀句(句)
    i = next((k for k, r in enumerate(R) if r['詞性'] in ('v', '助') and (not (k and R[k - 1]['詞性'] == '數'))), None)
    if not i:
        return (None, False, '')
    片 = ' '.join((r['原字'] for r in R[:i] if r['詞性'] != '符號'))
    字 = [w for w in 片.split() if not re.fullmatch('(?i)the|a|an', w)]
    if not 字:
        return (None, False, 片)
    if 字[0].endswith("'s"):
        return (字[0][:-2], False, 片)
    if len(字) == 1 and _中('關係·代詞', 字[0]):
        return (None, True, 片)
    if _中('關係·代詞', 字[0]):
        字 = 字[1:]
    if 量式快().search(' '.join(字)) or not 字:
        return (None, False, 片)
    return (' '.join(字[-2:]), False, 片)
_量快 = {}

def 量式快():
    k = C.版()
    if _量快.get('k') != k:
        _量快.update(k=k, re=_量式())
    return _量快['re']

def _近方向(前文):
    best = None
    for 節, 向 in (('移轉·方向待定', '?'), ('移轉·不動', '0'), ('移轉·失', '-'), ('移轉·得', '+'), ('關係·持有', '有'), ('關係·每單位量·價格', '有'), ('關係·需求', '有'), ('關係·每單位量·容量', '有'), ('關係·每單位量·換算', '有')):
        for m in re.finditer(f"(?i)(?<![\\w'])(?:{_正(節)})(?![\\w])", 前文):
            k = (m.end(), m.end() - m.start())
            if best is None or k > best[0]:
                best = (k, 向, m.group(0))
    return (best[1], best[2]) if best else (None, None)

class _帳:

    def __init__(s):
        s.人, s.物, s.行, s.關係, s.t = ({}, {}, [], [], 0)
        s.主物 = {}
        s.末物 = None
        s.前主 = None
        s.格起 = {}
        s.率們 = []
        s.部分 = {}

    def 人碼(s, 名):
        k = 名.lower()
        if k not in s.人:
            s.人[k] = (f'人{len(s.人) + 1}', 名)
        return s.人[k][0]

    def 物碼(s, 物):
        if 物 not in s.物:
            s.物[物] = f'物{len(s.物) + 1}'
        return s.物[物]

    def 格(s, 人, 物, t=None):
        s.格起.setdefault((人.lower(), 物), s.t)
        return f'{s.人碼(人)}.{s.物碼(物)}@t{(s.t if t is None else t)}'

    def 用(s, 人, 物):
        s.主物[人.lower()] = 物
        s.末物 = 物

def _動詞(段):
    import 詞形通用 as G
    R = G.讀句(段)
    for i, r in enumerate(R):
        if r['詞性'] in ('v', '助') and (not (i and R[i - 1]['詞性'] == '數')):
            if r['原形'] in ('be', 'have', 'do', 'will', 'can', 'could', 'would') and i + 1 < len(R) and (R[i + 1]['詞性'] == 'v'):
                continue
            片 = r['原形']
            if i + 1 < len(R) and R[i + 1]['原字'].lower() in ('away', 'out', 'up', 'off', 'in', 'with', 'across', 'for', 'aside'):
                片 += ' ' + R[i + 1]['原字'].lower()
            return (片, r['原字'])
    return (None, None)

def _方向(動):
    if not 動:
        return None
    for 節, 向 in (('移轉·方向待定', '?'), ('移轉·不動', '0'), ('移轉·失', '-'), ('移轉·得', '+'), ('關係·持有', '有')):
        if re.fullmatch(f'(?i){_正(節)}', 動):
            return 向
    頭 = 動.split()[0]
    if 頭 != 動:
        return _方向(頭)
    return None

def _切句(題文):
    q = re.sub('\\s+', ' ', str(題文)).strip()
    句們 = [s.strip() for s in re.split('(?<=[.!?;])\\s+', q) if s.strip()]
    if not 句們:
        return ([], None)
    末 = 句們[-1]
    m = re.search('(?i)(?:^|[,;]\\s*)((?:how (?:many|much)|what)\\b.*)$', 末)
    if not m:
        return (句們, None)
    前 = 末[:m.start(1)].strip().rstrip(',;').strip()
    問 = m.group(1)
    陳 = 句們[:-1]
    if 前:
        前 = re.sub(f"(?i)^(?:{_正('句構·問句條件')})\\s+", '', 前)
        陳.append(前 + '.')
    return (陳, 問)

def _子句(句):
    import 子句拆
    try:
        短, _ = 子句拆.拆(句)
    except Exception:
        短 = [句]
    return 短 or [句]

def _排子句(句):
    s = 句.strip().rstrip('.')
    out = []
    m = re.match('(?i)(with\\b[^,]*),\\s*(.+)$', s)
    if m:
        主, _, _ = _主詞(m.group(2))
        out.append((m.group(1), 主))
        s = m.group(2)
    m = re.match(f"(?i)(.+?)\\s+(?:{_正('時點·之後')})\\s+([a-z]+ing\\b.+)$", s)
    if m and (not re.match('(?i)(?:after|before)\\b', s)):
        主, _, _ = _主詞(m.group(1))
        out.append((m.group(2), 主))
        out += [(c, None) for c in _子句(m.group(1))]
        return out
    return out + [(c, None) for c in _子句(s)]

def 量式_有數(句):
    return bool(_量式().search(句)) or bool(re.search('\\d', 句))

def 表(題文):
    if not 開():
        return (None, '關')
    陳, 問 = _切句(題文)
    if not 問:
        return (None, '無問句')
    閘 = _反例閘(陳, 問) if _反例閘開() else None
    if 閘:
        return (None, 閘)
    if _反例閘開():
        for 句 in 陳:
            if 量式_有數(句):
                continue
            向0, 動0 = _近方向(句)
            if 向0 in ('+', '-') or re.search('(?i)\\b(?:refund\\w*|returns?|returned|gives? back|gave back)\\b', 句):
                return (None, f"沒有數的事件句：{動0 or '退還'}")
    if os.environ.get('關係列未實現', '1') != '0':
        import 英文讀解_實現性 as _實
        新陳 = []
        for 句 in 陳:
            不, 標, 後 = _實.不進帳(句, 問)
            if not 不:
                新陳.append(句)
                continue
            前 = _實.前半(句, 標)
            新陳 += [x.rstrip('.') + '.' for x in (前, 後) if x]
        陳 = 新陳
    帳 = _帳()
    量式 = _量式()
    殘 = []
    try:
        for 句 in 陳:
            for c, 強主 in _排子句(句):
                r = _讀子句(帳, c.strip().rstrip('.'), 量式, 強主)
                if r is not None:
                    return (None, r)
                殘.append(帳.殘)
        for (擁, 整), 部們 in 帳.部分.items():
            帳.行.append(f't0 加總({帳.人碼(擁)}.{帳.物碼(整)}@t0, ' + ', '.join((f'{帳.人碼(擁)}.{帳.物碼(o)}@t0' for o in 部們)) + ')')
            帳.關係.append(f"組成({擁}.{整} = {' + '.join(部們)})")
        問表 = _問(帳, 問)
    except _不出 as ex:
        return (None, str(ex))
    if 問表 is None:
        return (None, '問句讀不出')
    import 事實旁路 as FB
    if FB.數集(' '.join(殘) + ' ' + 帳.問殘):
        return (None, '有數沒落在列裡')
    名 = [f'# 來源：關係列（倉鼠自學十八任；拆量列 → 關係列 → 因果模擬）']
    名 += [f'# {x}' for x in 帳.關係]
    名 += [f'名 {碼} = {原} ; 人' for 碼, 原 in 帳.人.values()]
    if _反例閘開():
        閘 = _物對不上(陳, 問, 帳)
        if 閘:
            return (None, 閘)
    整件 = set(re.findall('物\\d+', 問表)) if _反例閘開() and re.search('(?i)\\b(?:full|needed|need|at least|at most|minimum|maximum|fewest)\\b', 問) else set()
    名 += [f'名 {碼} = {物} ; ' + ('可數 不可分' if 碼 in 整件 and 物 != 'dollar' else '可分') + (' 起始0' if 物 == 'dollar' and (not any((f', {碼}, ' in l and ' 量(' in l for l in 帳.行))) else '') for 物, 碼 in 帳.物.items()]
    名 += [f'量 {r} = ?' for r in 帳.率們]
    文 = '\n'.join(名 + 帳.行 + [問表]) + '\n'
    缺 = _沒用到(文)
    if 缺:
        return (None, f'答案沒用到題給的數：{缺[0]}')
    return (文, list(帳.關係))

def _反例閘開():
    return os.environ.get('關係列反例閘', '1') != '0'
_數詞 = '(?:\\d[\\d,]*(?:\\.\\d+)?|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'
_月 = '(?:January|February|March|April|May|June|July|August|September|October|November|December)'
_反例句型 = [(f'(?i)\\beach of\\b|\\b{_數詞}\\s+[a-z]+\\s+each\\b', '每人各（each of N／N 個各）＝乘法分配，關係列不寫'), (f'(?i)\\b{_數詞}\\s+[a-z]+\\s+of\\s+{_數詞}\\b', 'N 組各 M（stacks of 12／packs of 4）＝巢狀倍數，關係列不寫'), (f'(?i)\\bper\\s+{_數詞}\\b|\\bevery\\s+{_數詞}\\s+[a-z]+\\s+(?:is|are|equals?)\\b', 'per N／every N X is ＝反向換算，關係列不寫'), ('(?i)\\btimes\\s+(?:as\\s+)?(?:few|less)\\b|\\bas few\\b', 'times as few／less ＝倍數方向不明'), ("\\bthan\\s+[A-Z][a-z]+'s\\s+[a-z]+|\\bthan\\s+[A-Z][a-z]+\\s+and\\s+[A-Z][a-z]+|(?i:\\bthan\\b[^.?]*\\b(?:together|combined)\\b)", "比較的乙是別人的別物或合計（than X's Y／than A and B）"), ('(?i)\\b(?:remaining|remainder|rest)\\b[^.?]*(?<!of the )(?<!of his )(?<!of her )(?<!of its )(?<!of their )\\boriginal\\b', '同一句 remaining 又有不是基準的 original（分數基準不明）'), (f'\\b{_月}\\s+\\d', '日期裡的數（May 5）不是量'), ('(?i)\\bat\\s+\\$\\s*\\d[\\d.,]*(?!\\s*(?:each|apiece|per|a\\b|an\\b|for each))', 'at $N（單價還是總價不明）＝關係列不寫'), ("(?:^|[.!]\\s+)[A-Z][a-z]+'s\\s+(?:sister|brother|mother|mom|father|dad|friend|son|daughter|wife|husband|aunt|uncle|cousin|grandma|grandpa|grandmother|grandfather|teacher|neighbor|boss|classmate)s?\\b", "主詞是 X's 親友（別人的帳）")]

def _反例閘(陳, 問):
    文 = ' '.join(陳)
    for pat, 因 in _反例句型:
        if re.search(pat, 文):
            return '反例閘：' + 因
    for s in 陳:
        if re.search('\\btotal\\b', s, re.I):
            return '反例閘：陳述句有 total（總價／總量）'
        if re.search(f'(?i)\\b(?:has|have|had)\\s+{_數詞}\\s+(?:more|fewer|less)\\b', s) and (not re.search('(?i)\\bthan\\b', s)):
            return '反例閘：比較沒有 than（乙不明）'
    for i, s in enumerate(陳):
        m = re.match(f'(?i)\\s*(?:after|having|once|when)\\s+[a-z]+(?:ing|ed)?\\s+(?:the\\s+)?({_數詞})\\s+([a-z]+)', s)
        if m and any((re.search(f'(?i)\\b{re.escape(m.group(1))}\\s+{re.escape(m.group(2))}\\b', t) for t in 陳[:i])):
            return '反例閘：前提句重說前面的事件（同一件事會記兩次帳）'
    主們 = set()
    for s in 陳:
        m = re.match('\\s*([A-Z][a-z]+)\\b', s)
        if not m:
            continue
        w = m.group(1)
        if w in ('He', 'She', 'They') and len(主們) >= 2:
            return '反例閘：前面有兩個以上人名主詞＋代名詞主詞（指誰不明）'
        if w not in {'He', 'She', 'They', 'It', 'The', 'A', 'An', 'Each', 'Every', 'Then', 'There', 'After', 'If', 'In', 'On', 'At', 'His', 'Her', 'Their', 'This', 'That', 'One', 'Some', 'All', 'When', 'Now', 'With', 'Last', 'Next', 'On'}:
            主們.add(w)
    return None

def _單(w):
    w = w.lower()
    if w in ('people', 'person'):
        return 'person'
    if os.environ.get('關係列詞形庫', '1') != '0':
        try:
            import 詞形通用
            原 = 詞形通用.名詞原形(w)
        except Exception:
            原 = None
        if 原:
            return 原
        if re.search('(?:us|ss|is)$', w):
            return w
        if re.search('(?:s|x|z|ch|sh)es$', w):
            return w[:-2]
    if w.endswith('ies'):
        return w[:-3] + 'y'
    if w.endswith('lves'):
        return w[:-3] + 'f'
    if re.search('(?:ch|sh|x|ss|o)es$', w):
        return w[:-2]
    return w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w
_量後停 = {'are', 'is', 'were', 'was', 'to', 'from', 'at', 'for', 'on', 'in', 'of', 'each', 'apiece', 'and', 'than', 'as', 'per', 'more', 'fewer', 'less', 'the', 'a', 'an', 'with', 'he', 'she', 'they', 'does', 'do', 'did', 'have', 'has', 'had', 'times', 'every', 'left', 'into', 'out', 'by', 'will', 'can', 'but', 'so', 'then', 'if', 'that', 'this', 'it'}
_量後免 = {'dollar', 'money', 'cent', 'percent', 'minute', 'hour', 'second', 'day', 'week', 'month', 'year', 'time', 'more', 'piece', 'unit', 'total'}

def _物對不上(陳, 問, 帳):
    物頭 = {_單(物.split()[-1]) for 物 in 帳.物} | {_單(物.split(' of ')[0].split()[-1]) for 物 in 帳.物} | {_單(物) for 物 in 帳.物}
    物頭 |= {_單(x.strip().split()[-1]) for r in 帳.關係 for x in re.findall('\\.([^,#@)]+)', r.split('動=')[0]) if x.strip()}
    文 = ' '.join(陳)
    比句 = [s for s in 陳 if re.search('(?i)\\bthan\\b|\\bas (?:many|much)\\b|\\btwice\\b|\\btimes\\b|\\bdouble\\b|\\btriple\\b|\\bhalf as\\b', s)]
    for r in 帳.關係:
        m = re.match('關係\\(([^.]+)\\.([^,#@]+)[^,]*,\\s*(比較|分數)[^,]*,\\s*([^.]+)\\.([^,)#@]+)', r)
        if not m:
            continue
        甲物, 型, 乙物 = (m.group(2).strip(), m.group(3), m.group(5).strip())
        比字 = [{_單(w) for w in re.findall('[A-Za-z]+', s)} for s in 比句]
        if 型 == '比較' and 比句 and (not any((_單(甲物.split()[-1]) in 字 for 字 in 比字))) and any((字 & 物頭 - {'many', 'much'} for 字 in 比字)):
            return f'反例閘：比較的物 {甲物} 不在比較句裡（as many X as 人 的 X 讀錯）'
        if 型 == '分數' and '組成' in r and any((re.match(f'關係\\([^.]+\\.{re.escape(乙物)}\\s*,\\s*分數', x) for x in 帳.關係)) and re.search('(?i)\\b(?:remaining|rest|remainder)\\b', 文):
            return f'反例閘：分數的基準 {乙物} 本身是部分（of the remaining 應是剩下的）'
        if 型 == '分數':
            for mm in re.finditer('(?i)\\b(?:remaining|rest of (?:the|his|her|their))\\s+([a-z]+)', 文):
                w = _單(mm.group(1))
                if w in 物頭 and w not in {_單(x) for x in 甲物.split()} and (w not in _量後免):
                    return f'反例閘：remaining {mm.group(1)} 跟分數的物 {甲物} 不同'
    for s in list(陳):
        for m in re.finditer(f'(?i)\\b(?:{_數詞}|many|much)\\s+((?:[a-z]+\\s+){{0,2}}[a-z]+)', s):
            字 = []
            for w in m.group(1).split():
                if w.lower() in _量後停:
                    break
                字.append(w)
            if not 字:
                continue
            頭 = _單(字[-1])
            if 頭 in 物頭 or 頭 in _量後免:
                continue
            return f'反例閘：「{m.group(0)}」的名詞 {字[-1]} 不是表裡的物'
    return None

def _沒用到(文):
    try:
        import 因果模擬 as CS
        r = CS.模擬(文)[0]
    except Exception:
        return []
    if r.get('值') is None:
        return []

    def 數們(s):
        return set(re.findall('(?<![\\w.])\\d+(?:/\\d+)?(?:\\.\\d+)?(?![\\w])', re.sub('[人物tnqr]\\d+|行\\d+|@t\\d+', '', s)))
    鏈 = '\n'.join((str(x).split('｜')[1] if '｜' in str(x) else str(x) for x in r.get('鏈') or []))
    用 = 數們(鏈)
    全 = '\n'.join((str(x) for x in r.get('鏈') or []))
    用 |= 數們(全)
    return [l for l in 文.splitlines() if re.match('t\\d|量 n\\d+ = ', l) and 數們(l) - 用]

class _不出(Exception):
    pass

def _同物(o, x):
    if not o or not x:
        return False
    return o == x or _頭(o) == _頭(x) or o.split()[0] == x.split()[0] or (o.split()[-1] == x.split()[-1])

def _持有者(帳, 物):
    for p, o in 帳.格起:
        if _同物(o, 物):
            return (帳.人[p][1], o)
    return (None, None)

def _收方(帳, 主, 段):
    m = re.match('(?i)\\s*(him|her|them|[A-Z][a-z]+)\\s*$', 段)
    if m:
        w = m.group(1)
        if _中('關係·代詞', w):
            return 帳.前主 if 帳.前主 and 帳.前主.lower() != 主.lower() else None
        return w
    return None

def _部分(帳, 擁, 整, 形):
    部 = f'{形.lower()} {_頭(整)}'
    帳.部分.setdefault((擁, 整), [])
    if 部 not in 帳.部分[擁, 整]:
        帳.部分[擁, 整].append(部)
    帳.格起.setdefault((擁.lower(), 部), 0)
    帳.物碼(部)
    return 部

def _讀子句(帳, c, 量式, 強主=None):
    帳.殘 = c
    ms = list(量式.finditer(c))
    if not ms:
        m = re.match(f"(?i)\\s*(?:and\\s+)?(?:the\\s+)?(?:{_正('關係·剩餘')})(?:\\s+(?:ones|[a-z]+))?\\s+(?:is|are|was|were)\\s+([a-z]+)\\s*$", c)
        if m and 帳.部分:
            擁, 整 = list(帳.部分)[-1]
            _部分(帳, 擁, 整, m.group(1))
            帳.關係.append(f'關係({擁}.{m.group(1)} {_頭(整)}, 組成 其餘, {擁}.{整})')
        return None
    切 = re.search(f"(?i),?\\s+and\\s+(?=(?:the\\s+)?(?:{_正('關係·剩餘')})\\b)", c)
    if 切:
        r = _讀子句(帳, c[:切.start()], 量式, 強主)
        殘 = 帳.殘
        r = r or _讀子句(帳, c[切.end():], 量式, 強主)
        帳.殘 = 殘 + ' ' + 帳.殘
        return r
    c = re.sub(f"(?i)^(?:{_正('時序·全')}|after that),?\\s+", '', c)
    帳.殘 = c
    主, 代, 主片 = _主詞(c)
    主內數 = bool(主片) and ms[0].start() < len(主片) + 1 and (not re.match('(?i)\\s*with\\b', c))
    ms = list(量式.finditer(c))
    if 主:
        主 = ' '.join((w for w in 主.split() if not (_中('起點', w) or _中('時序·全', w) or _中('關係·非主詞', w) or re.fullmatch('(?i)[a-z]+ly', w)))) or None
    if 代 or not 主 or re.match(f"(?i)(?:after|before|with|{_正('運算·每')})\\b", c):
        主 = 帳.前主 or '帳主'
    if 強主:
        主 = 強主
    原主 = 主
    殘 = c
    用掉 = set()
    for i, m in enumerate(ms):
        if m.start() in 用掉:
            continue
        前文 = c[:m.start()]
        後文 = c[m.end():]
        向, 動 = _近方向(前文)
        if 主內數 and (not 前文.strip()) or (m.group('分') and 向 is None and re.match('(?i)\\s*of\\b', 後文)):
            向, 動 = _近方向(re.sub('^.*?\\b(?:is|are|was|were|be|been)\\b', '', 後文[:60]) if re.search('(?i)\\b(?:is|are|was|were)\\b', 後文[:60]) else 後文[:60])
            被 = True
        else:
            被 = False
        if 主內數 and i == 0 and (向 is None) and _中('均分·平均副詞', c):
            向, 動 = ('有', '（均分句的總量）')
        字 = m.group(0)
        if m.group('數') and (部 := re.match('(?i)\\s*(?:of\\s+(?:the|these|those)\\s+([a-z ]+?)\\s+)?(?:is|are|was|were)\\s+([a-z]+)\\s*(?:,|$|\\band\\b)', 後文)):
            if 部.group(1):
                擁, 整 = _持有者(帳, _名詞串(部.group(1)))
            elif 帳.部分:
                擁, 整 = list(帳.部分)[-1]
            else:
                擁, 整 = (None, None)
            if not 整:
                raise _不出('組成的整體讀不出')
            部物 = _部分(帳, 擁, 整, 部.group(2))
            帳.行.append(f't0 量({帳.人碼(擁)}, {帳.物碼(部物)}, {_值(字)})')
            帳.關係.append(f'關係({擁}.{部物}, 組成 部分 {_值(字)}, {擁}.{整})')
            殘 = 殘.replace(字, ' ', 1)
            continue
        if m.group('分'):
            p = _分值(字)
            後 = re.match('\\s+of\\s+(.{0,60})', 後文)
            if p is None or not 後:
                raise _不出(f'分數讀不出：{字}')
            基 = 後.group(1)
            基物 = _名詞串(re.sub(f"(?i)^(?:the|his|her|their|its|{_正('關係·剩餘')}|{_正('起點')}|original|initial)\\s+", '', 基))
            擁 = 主
            if 被 or 主內數:
                擁, 物 = _持有者(帳, 基物) if 基物 else (None, None)
                擁 = 擁 or 帳.前主 or 主
                物 = 物 or 帳.主物.get(擁.lower()) or 帳.末物
            else:
                物 = (帳.主物.get(主.lower()) if not 基物 or 基物 in ('amount', 'money', 'it', 'them') else next((o for pp, o in 帳.格起 if pp == 主.lower() and _同物(o, 基物)), None)) or 帳.主物.get(主.lower()) or 帳.末物
            if 物 is None:
                raise _不出('分數沒有基準物')
            原量 = bool(_中('比率·分數基準原量', 'the ' + 基) or _中('起點', 基))
            基格 = f'{帳.人碼(擁)}.{帳.物碼(物)}@t{(帳.格起.get((擁.lower(), 物), 0) if 原量 else 帳.t)}'
            if 向 in ('有', None) and (被 or 主內數):
                新 = _名詞串(re.sub('(?i)^.*?\\b(?:is|are|was|were)\\s+', '', 後文[:80]))
                if not 新 or 新 == 物:
                    raise _不出('分數組成讀不出')
                帳.行.append(f't{帳.t} 比較({帳.格(擁, 新)}, {基格}, 量, 倍 {p})   # 關=部分')
                帳.關係.append(f'關係({擁}.{新}, 分數 {p}, {擁}.{物})  組成')
                帳.用(擁, 新)
                殘 = 殘.replace(字, ' ', 1)
                continue
            if 向 not in ('+', '-'):
                raise _不出(f'分數的事件方向不明：{動}')
            帳.t += 1
            方 = f'外 -> {帳.人碼(擁)}' if 向 == '+' else f'{帳.人碼(擁)} -> 外'
            帳.行.append(f't{帳.t} 移轉({方}, {帳.物碼(物)}, {p} * {基格})')
            帳.關係.append(f"關係({擁}.{物}#t{帳.t}, 分數 {p}, {擁}.{物}@{('原量' if 原量 else '現帳')})  動={動}({向})")
            帳.用(擁, 物)
            殘 = 殘.replace(字, ' ', 1)
            continue
        差 = re.match(f"(?i)\\s+((?:[a-z]+\\s+){{0,2}}?)({_正('比較·差')})\\b\\s*((?:[a-z]+\\s+){{0,2}}?)({_正('關係·比較·基準詞')})\\b\\s*(.*)", 後文)
        if m.group('倍') or 差:
            乙文 = 差.group(5) if 差 else 後文
            骨 = f"(?i)^\\s*(?:{_正('關係·比較·基準詞')}|the|large|many|much|amount|number|count|of)\\b\\s*"
            while re.match(骨, 乙文):
                乙文 = re.sub(骨, '', 乙文)
            物文 = ((差.group(1) or '') + ' ' + (差.group(3) or '')).strip() if 差 else ''
            物 = ('dollar' if re.match('(?i)dollars?\\b', 物文) else _名詞串(物文)) if 物文 else ''
            物 = 物 or 帳.主物.get(主.lower()) or 帳.末物
            內倍 = re.match(f"(?i)\\s*({_正('比較·倍·K')})\\b", 乙文) if 差 else None
            if 內倍:
                乙文 = 乙文[內倍.end():]
                while re.match(骨, 乙文):
                    乙文 = re.sub(骨, '', 乙文)
            乙名 = next((w[:-2] if w.endswith("'s") else w for w in re.findall("\\b[A-Z][a-z]+(?:'s)?", 乙文)), None)
            if 乙名 is None:
                x = re.sub(f"(?i)^(?:{_正('關係·代詞')})\\s+", '', 乙文.strip())
                if x != 乙文.strip() and (w := re.match('([a-z]+)\\b', x)) and (not _中('關係·代詞', w.group(1))) and (w.group(1) not in _虛):
                    乙名 = w.group(1)
                elif _中('關係·代詞', 乙文):
                    乙名 = 帳.前主 if 帳.前主 and 帳.前主.lower() != 主.lower() else None
            乙物 = 物
            同人 = re.match('(?i)\\s+as\\s+(?:many|much)\\s+(.+?)\\s+as\\s+(.+)$', 後文) if m.group('倍') else None
            if 同人:
                x, y = (_名詞串(同人.group(1)), _名詞串(同人.group(2)))
                舊 = next((o for pp, o in 帳.格起 if pp == 主.lower() and _同物(o, y)), None) if y else None
                if x and 舊:
                    物, 乙物, 乙名 = (x, 舊, 主)
            if 乙名 is None or 物 is None:
                raise _不出('比較的乙讀不出')
            甲格, 乙格 = (帳.格(主, 物), 帳.格(乙名, 乙物))
            if 差:
                d = _值(字) if not m.group('倍') else None
                if d is None:
                    raise _不出('比較差值讀不出')
                少 = bool(_中('關係·比較·少', 差.group(2)))
                if 內倍:
                    k = _倍值(內倍.group(1))
                    中 = f'q{len(帳.率們) + 1}'
                    帳.率們.append(中)
                    帳.行.append(f't{帳.t} 比較({中}, {乙格}, 量, 倍 {k})   # 關=比較')
                    帳.行.append(f"t{帳.t} 比較({甲格}, {中}, 量, 差 {('-' if 少 else '')}{d})   # 關=比較")
                    帳.關係.append(f"關係({主}.{物}, 比較 {('少' if 少 else '多')} {d} 於 倍 {k}, {乙名}.{物})")
                    for mm in ms[i + 1:]:
                        if mm.group('倍') and mm.group(0) == 內倍.group(1):
                            用掉.add(mm.start())
                            殘 = 殘.replace(mm.group(0), ' ', 1)
                            break
                else:
                    帳.行.append(f"t{帳.t} 比較({甲格}, {乙格}, 量, 差 {('-' if 少 else '')}{d})   # 關=比較")
                    帳.關係.append(f"關係({主}.{物}, 比較 差 {('-' if 少 else '')}{d}, {乙名}.{物})")
            else:
                k = _倍值(字)
                if k is None:
                    raise _不出('倍數讀不出')
                帳.行.append(f't{帳.t} 比較({甲格}, {乙格}, 量, 倍 {k})   # 關=比較')
                帳.關係.append(f'關係({主}.{物}, 比較 倍 {k}, {乙名}.{物})')
            帳.用(主, 物)
            殘 = 殘.replace(字, ' ', 1)
            continue
        v = _值(字)
        if v is None:
            raise _不出(f'數讀不出：{字}')
        錢 = 字.startswith('$') or bool(re.match('(?i)\\s*dollars?\\b', 後文))
        物 = 'dollar' if 錢 else _名詞串(後文)
        if not 物 and re.match('(?i)\\s*(?:of\\s+)?(?:a|an|the)?\\s*$', 後文[:12]) is None and re.match('(?i)\\s+(?:is|are|was|were)\\s+[a-z]+\\s*$', 後文):
            物 = ''
        if not 物:
            物 = (帳.主物.get(主.lower()) if not 主內數 else None) or 帳.末物
            if 物 is None:
                raise _不出(f'量沒有物：{字}')
        if re.match(f"(?i)\\s*(?:[a-z]+\\s+){{0,2}}?(?:{_正('量·面積·乘')})\\s+\\$?\\d", 後文):
            raise _不出('尺寸（N by M）：面積周長這一版不做')
        值式 = str(v)
        率 = re.match(f"(?i)\\s*(?:[A-Za-z]+\\s+){{0,2}}?(?:{_正('率·每')})\\s+([a-z]+)\\s+for\\s+(\\S+)\\s+([a-z]+)", 後文)
        if 率 and _根(率.group(1)) == _根(率.group(3)) and (_值(率.group(2)) is not None):
            值式 = f'{v} * {_值(率.group(2))}'
            for mm in ms[i + 1:]:
                if mm.group(0) == 率.group(2):
                    用掉.add(mm.start())
                    殘 = 殘.replace(mm.group(0), ' ', 1)
                    break
            帳.關係.append(f'關係({主}.{物}#事件, 每單位量 {v}, {主}.{_根(率.group(1))})  期數 {_值(率.group(2))}')
        乙 = None if 率 and 值式 != str(v) else _每單位乙(帳, c, m, 後文, 主片, 動, ms, i)
        if 乙:
            型, 乙物, 乙值 = 乙
            if 物 == 乙物:
                raise _不出('每單位量甲乙同物')
            主2 = 主
            if 物 == 'dollar':
                物 = f'dollar·{乙物}'
            if 乙值 is not None:
                帳.n計 = getattr(帳, 'n計', 0) + 1
                n = f'n{帳.n計}'
                帳.行.insert(0, f'量 {n} = {乙值}')
                乙格 = n
            else:
                乙格 = 帳.格(主2, 乙物)
            帳.格起.setdefault((主2.lower(), 物), 0)
            甲格 = f'{帳.人碼(主2)}.{帳.物碼(物)}@t{帳.格起[主2.lower(), 物]}'
            帳.行.append(f't{帳.格起[主2.lower(), 物]} 比較({甲格}, {乙格}, 量, 倍 {v})   # 關=每份')
            帳.關係.append(f'關係({主2}.{物}, {型} {v}, {主2}.{乙物})')
            帳.用(主2, 乙物)
            殘 = 殘.replace(字, ' ', 1)
            continue
        if any((_中('關係·時間單位', _根(w)) for w in 物.split())) and 值式 == str(v):
            raise _不出(f'時間量（{字} {物}）沒有率／時長關係')
        if re.search('(?i)\\binto\\s*$', 前文) and _中('均分·平均副詞', c):
            擁, 總物 = _持有者(帳, 帳.末物 or '')
            擁 = 擁 or 帳.前主 or 主
            總物 = 總物 or 帳.末物
            r = f'r{len(帳.率們) + 1}'
            帳.率們.append(r)
            帳.行.append(f't{帳.t} 量({帳.人碼(擁)}, {帳.物碼(物)}, {v})')
            帳.格起.setdefault((擁.lower(), 物), 帳.t)
            帳.行.append(f't{帳.t} 比較({帳.格(擁, 總物)}, {帳.格(擁, 物)}, 量, 倍 {r})   # 關=每份')
            帳.關係.append(f'關係({擁}.{總物}, 每單位量 {r}=?, {擁}.{物})  均分')
            帳.均分 = (r, 物)
            殘 = 殘.replace(字, ' ', 1)
            continue
        if 主內數 and i == 0:
            擁, 舊物 = _持有者(帳, 物)
            擁 = 擁 or 帳.前主 or '帳主'
            by = re.search('(?i)\\bby (?:a |an |the )?([A-Za-z]+)', 後文)
            if by and 向 not in ('+', '-'):
                擁 = by.group(1)
            物 = 舊物 or 物
            if 向 in ('+', '-'):
                帳.t += 1
                方 = f'{帳.人碼(擁)} -> 外' if 向 == '-' else f'外 -> {帳.人碼(擁)}'
                帳.行.append(f't{帳.t} 移轉({方}, {帳.物碼(物)}, {v})')
                帳.關係.append(f"移轉({擁}{(' -> 外' if 向 == '-' else ' <- 外')}, {物}, {v})  動={動}(被動)")
            elif 向 == '有':
                帳.行.append(f't{帳.t} 量({帳.人碼(擁)}, {帳.物碼(物)}, {v})')
                帳.格起.setdefault((擁.lower(), 物), 帳.t)
                帳.關係.append(f'量({擁}, {物}, {v})')
            else:
                raise _不出(f'事件方向不明：{動}')
            帳.前主 = 擁
            帳.用(擁, 物)
            殘 = 殘.replace(字, ' ', 1)
            continue
        if 錢 and 向 == '+' and re.search('(?i)\\bfor\\s*\\$?\\s*$', 前文) and (os.environ.get('關係列付錢', '1') != '0'):
            向 = '-'
        if 向 in ('?', None):
            raise _不出(f'事件方向不明：{動}')
        if 向 == '0':
            帳.關係.append(f'不動({主}, {物}, {v})  動={動}')
        elif 向 == '有':
            帳.行.append(f't{帳.t} 量({帳.人碼(主)}, {帳.物碼(物)}, {v})')
            帳.格起.setdefault((主.lower(), 物), 帳.t)
            帳.關係.append(f'量({主}, {物}, {v})')
        else:
            收 = None
            if 向 == '-':
                動尾 = 前文[前文.lower().rfind(動.lower()) + len(動):] if 動 else ''
                收 = _收方(帳, 主, 動尾)
                if 收:
                    主, 收 = (收, 主)
                    帳.t += 1
                    帳.行.append(f't{帳.t} 移轉({帳.人碼(收)} -> {帳.人碼(主)}, {帳.物碼(物)}, {v})')
                    帳.格起.setdefault((主.lower(), 物), 帳.t)
                    帳.關係.append(f'移轉({收} -> {主}, {物}, {v})  動={動}（間接受詞＝收方）')
                    主 = 原主
            if not 收:
                帳.t += 1
                方 = f'外 -> {帳.人碼(主)}' if 向 == '+' else f'{帳.人碼(主)} -> 外'
                帳.行.append(f't{帳.t} 移轉({方}, {帳.物碼(物)}, {值式})')
                帳.格起.setdefault((主.lower(), 物), 帳.t - 1)
                帳.關係.append(f"移轉({('外 -> ' + 主 if 向 == '+' else 主 + ' -> 外')}, {物}, {v})  動={動}({向})")
        帳.用(主, 物)
        殘 = 殘.replace(字, ' ', 1)
    帳.前主 = 原主
    帳.殘 = 殘
    return None

def _每單位乙(帳, c, m, 後文, 主片, 動, ms, i):
    每 = _正('關係·每單位量')
    前物 = 前值 = None
    for j in range(i - 1, -1, -1):
        pm = ms[j]
        if pm.group('數'):
            前物, 前值 = (_名詞串(c[pm.end():]), _值(pm.group(0)))
            break

    def 回(型, x):
        return (型, x, 前值 if x == 前物 else None)
    t = re.match(f"(?i)\\s*(?:[A-Za-z\\-']+\\s+){{0,3}}?(?:{每})\\b\\s*(.*)", 後文)
    if t and (not re.match(f"(?i)\\s*(?:[A-Za-z\\-']+\\s+){{0,3}}?(?:than|as)\\b", 後文)):
        x = _名詞串(t.group(1))
        型 = '需求' if _中('關係·需求', c) else '時長' if _中('關係·時間單位', 後文[:20]) else '每單位量'
        if x and (not re.match('(?i)\\s*(?:and|,)', t.group(1))):
            return (型, x, None)
        if 前物:
            return 回(型, 前物)
    k = re.search(f'(?i)(?:^|,\\s*|and\\s+)(?:{每})\\s+([A-Za-z]+)?\\s*$', c[:m.start()].strip() + ' ')
    k = k or re.search(f'(?i)(?:^|,\\s*|and\\s+)(?:{每})\\s+([a-z]+\\s+)?(?:[a-z]+\\s+){{0,3}}$', c[:m.start()])
    if k:
        x = _根(k.group(1).strip()) if k.group(1) and (not re.fullmatch('(?i)[a-z]+ing', k.group(1).strip())) and (not _方向(k.group(1).strip())) else None
        if x and x not in _虛:
            return ('需求' if _中('關係·需求', c) else '每單位量', x, None)
        if 前物:
            return 回('需求' if _中('關係·需求', c) else '每單位量', 前物)
    if m.group(0).startswith('$') and re.search(f"(?i)\\b(?:{_正('關係·每單位量·價格')})\\s*$", c[:m.start()]):
        if 前物:
            return 回('每單位量', 前物)
        x = _名詞串(re.sub('(?i)^(?:a|an|the|each|every|one)\\s+', '', 主片 or ''))
        if x:
            return ('每單位量', x, None)
    if _中('關係·每單位量·容量', c) or _中('關係·每單位量·換算', c) or (_中('關係·每單位量·組成', c) and re.match(f'(?i)(?:{每})\\b', 主片 or '')):
        x = _名詞串(re.sub(f'(?i)^(?:a|an|the|one|{每})\\s+', '', 主片 or ''))
        if x:
            return ('每單位量', x, None)
    return None

def _問(帳, 問):
    帳.問殘 = ''
    q = 問.rstrip('?').strip()
    合 = bool(_中('關係·合計問', q)) or bool(re.search('(?i)\\b(?:their|together|both)\\b|\\b[A-Z][a-z]+ and [A-Z][a-z]+\\b', q))
    錢 = bool(_中('關係·錢問', q))
    m = re.match('(?i)how (?:many|much)\\s+(.*)', q)
    目 = _名詞串(m.group(1)) if m else ''
    if not m and (n := re.search('(?i)\\b(?:number|amount) of ([a-z][a-z ]*)', q)):
        目 = _名詞串(n.group(1))
    泛 = bool(目) and bool(_中('關係·泛稱', 目.split()[-1]))
    if 目 and (目 in _虛 or _方向(目.split()[0])):
        目 = ''
    if 錢 and (not 目 or 目.split()[0] in ('money', 'dollar')):
        目 = 'dollar'
    每問 = re.search(f"(?i)\\b(?:{_正('關係·每單位量')})\\s+([a-z]+)", q)
    if 每問 and getattr(帳, '均分', None) and (_根(每問.group(1)) == _頭(帳.均分[1])):
        帳.問殘 = re.sub('(?i)\\b(?:how many|how much)\\b', ' ', q)
        return f'問 {帳.均分[0]}'
    if 每問:
        return None
    if re.match('(?i)what\\b', q) and (not 錢) and (not 合) and (not 目):
        return None
    if re.search(f"(?i)\\b(?:{_正('比較·差')})\\b.*\\bthan\\b", q):
        return None
    問向, 問動 = _近方向(q)
    if 問向 == '0' or (問向 in ('+', '-') and (not 錢)):
        return None
    if 問向 in ('+', '-') and 錢 and (os.environ.get('關係列錢事件問', '1') != '0') and (not re.search('(?i)\\b(?:have|has|had|left|remain\\w*|still|now|end up|ends up|after\\w*)\\b', q)):
        return None
    起問 = bool(_中('起點·問句含前', q))
    字們 = {w.lower() for w in re.findall('[A-Za-z]+', q)}
    人們 = [帳.人[k][1] for k in 帳.人 if k.split()[-1] in 字們]
    if len(人們) >= 2:
        合 = True
    elif len(人們) == 1:
        合 = False
    if not 人們 and (not 合):
        代 = re.search(f"(?i)\\b(?:{_正('關係·代詞')})\\b", q)
        if 代 and 帳.前主:
            人們 = [帳.前主]
    候 = [(p, o) for p, o in 帳.格起 if not 人們 or p in [x.lower() for x in 人們]]
    if 目 == 'dollar':
        中 = [(p, o) for p, o in 候 if o == 'dollar'] or [(p, o) for p, o in 候 if o.startswith('dollar·')]
    elif 目:

        def 單(x):
            return _根(x.split(' of ')[0].split()[-1]) if ' of ' in x else None
        中 = [(p, o) for p, o in 候 if o == 目] or [(p, o) for p, o in 候 if (_頭(o) == _頭(目) or o.split()[-1] == 目.split()[-1]) and (單(o) is None or 單(目) is None or 單(o) == 單(目)) and (not any((o in 部 for 部 in 帳.部分.values())))]
        if not 中 and 泛:
            中 = [(p, o) for p, o in 候 if not o.startswith('dollar') and (not any((o in 部 for 部 in 帳.部分.values())))]
    else:
        物 = 帳.主物.get(人們[0].lower()) if len(人們) == 1 else 帳.末物
        中 = [(p, o) for p, o in 候 if o == 物]
    if not 中:
        return None
    if not 合 and len({p for p, _ in 中}) > 1 and (not 人們):
        return None
    中 = list(dict.fromkeys(中))
    帳.問殘 = re.sub('(?i)\\b(?:how many|how much)\\b', ' ', q)
    if 起問:
        帳.問殘 = re.sub(f"(?i)\\b(?:{_正('起點·問句含前')})\\b", ' ', 帳.問殘)
    return '問 ' + ' + '.join((f'{帳.人碼(帳.人[p][1])}.{帳.物碼(o)}@t{(帳.格起.get((p, o), 0) if 起問 else 帳.t)}' for p, o in 中))
