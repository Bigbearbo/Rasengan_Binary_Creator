# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import 英文讀解_A1八七 as A87
import 英文讀解_A1八九 as A89
中 = []

def 開():
    return os.environ.get('A1九十', '1') != '0' and '--不要A1九十' not in sys.argv

def _子(k):
    return 開() and os.environ.get(f'A1九十_{k}', '1') != '0'

class _拒(Exception):
    pass
_拒們 = (_拒, A89._拒, A87._拒)
_分 = '(?:\\d+(?:\\.\\d+)?%|\\d+/\\d+|half|(?:a|an|one|two|three|four)[- ](?:third|quarter|fourth|fifth|sixth|eighth|tenth)s?)'

def _前處理(q):
    s = A87._正規(q)
    s = re.sub('(?i)(\\d+(?:\\.\\d+)?)\\s*(?:percent|per cent)\\b', '\\1%', s)
    s = re.sub('(?i)\\bthree[- ]fourths\\b', '3/4', s)
    s = re.sub('(?i)\\btwo[- ]thirds\\b', '2/3', s)
    s = re.sub('(?i)\\bthree[- ]fifths\\b', '3/5', s)
    s = re.sub('(?i)\\btwo[- ]fifths\\b', '2/5', s)
    return re.sub('\\s+', ' ', s).strip()

def _分值(f):
    try:
        return A89._分值(f)
    except A89._拒 as e:
        raise _拒(str(e))
_加動 = {'cut': 'removed', 'cuts': 'removed', 'trims': 'removed', 'trimmed': 'removed', 'trim': 'removed', 'strings': 'used', 'strung': 'used', 'moves': 'removed', 'moved': 'removed', 'move': 'removed', 'drops': 'lost', 'dropped': 'lost', 'drop': 'lost', 'takes out': 'removed', 'took out': 'removed', 'take out': 'removed', 'hands out': 'gave away', 'handed out': 'gave away', 'relocates': 'removed', 'relocated': 'removed', 'picks': None}
_被動 = {'sold': 'sold', 'eaten': 'ate', 'used': 'used', 'lost': 'lost', 'stolen': 'lost', 'torn': 'lost', 'broken': 'broke', 'damaged': 'lost', 'destroyed': 'lost', 'ruined': 'lost', 'spoiled': 'lost', 'taken': 'removed', 'taken away': 'removed', 'removed': 'removed', 'given away': 'gave away', 'given': 'gave', 'donated': 'donated', 'thrown away': 'threw away', 'thrown out': 'threw away', 'unloaded': 'removed', 'relocated': 'removed', 'blown away': 'lost', 'spent': 'spent', 'eaten up': 'ate', 'killed': 'lost', 'cut': 'removed', 'picked': 'removed', 'delivered': 'delivered', 'shipped': 'removed', 'consumed': 'consumed', 'wasted': 'wasted', 'rented': 'removed', 'borrowed': 'removed', 'adopted': 'removed', 'harvested': 'removed'}
_被動re = re.compile('(?i)(?:(?<=^)|(?<=[.,;!?] )|(?<=\\band )|(?<=\\bthen )|(?<=\\bif ))(?P<f>' + _分 + ")(?P<of> of (?:them|it|those|these|the remaining(?: (?!(?:were|was|are|is|get|gets|got|have|has|had)\\b)[a-z]+)?|what (?:is|was|'s) left|the rest(?: of (?:the|his|her|their) [a-z]+)?|(?:the|his|her|their|its) (?:[a-z]+ )?[a-z]+))? (?:were|was|are|is|get|gets|got|have been|has been|had been) (?P<v>" + '|'.join(sorted(_被動, key=len, reverse=True)) + ')\\b(?P<by> by (?:a|an|the|his|her|their) [a-z]+)?')

def _改寫百(s):
    n = 0
    句們 = A87._句(s)
    問 = 句們[-1] if 句們 else ''
    身 = s[:len(s) - len(問)] if 問 and s.endswith(問) else s

    def 被(m):
        nonlocal n
        n += 1
        of = m.group('of') or ''
        if not of:
            of = ' of them'
        return f"they {_被動[m.group('v').lower()]} {m.group('f')}{of}"
    身 = _被動re.sub(被, 身)
    身 = re.sub('(?:(?<=^)|(?<=[.!?] ))they ', 'They ', 身)

    def 動(m):
        nonlocal n
        w = m.group(1).lower()
        if _加動.get(w) is None:
            return m.group(0)
        n += 1
        return f'{_加動[w]} {m.group(2)}'
    身 = re.sub('(?i)\\b(cuts?|trims?|trimmed|strings|strung|moves?|moved|drops?|dropped|takes? out|took out|hands? out|handed out|relocate[sd]?)(?: away| off)? (' + _分 + ' of)\\b', 動, 身)

    def 省(m):
        nonlocal n
        n += 1
        return f"{m.group('v')}{m.group('mid')} and {m.group('v')} {m.group('n')}"
    身 = re.sub('(?i)\\b(?P<v>' + A89._移詞 + ')(?P<mid> ' + _分 + ' of [a-z ]+?(?: (?:on|at|in|for|to) [A-Za-z]+(?: [a-z]+)?)?),? and (?:another )?(?P<n>\\$?\\d+(?:\\.\\d+)?)(?![\\d.%/])', 省, 身)
    身 = re.sub('(?i)\\b(?:printed|built|knitted|sewed|cooked|prepared|produced|wrote|drew)\\b(?= \\d)', 'made', 身)
    身 = re.sub('\\s+', ' ', 身)
    return ((身.strip() + ' ' + 問).strip(), n)

def 算百(q, 詳=False):
    s = _前處理(q)
    if not re.search(_分, s):
        raise _拒('沒有百分比／分數')
    s2, n = _改寫百(s)
    if not n:
        raise _拒('沒有本件要改寫的說法（A1八九 已處理或不收）')
    s2 = re.sub('(?i)\\b(?:on|during) the (?:first|second|third|fourth|next|following) (?:day|night|week|month|morning|evening|year)\\b,?\\s*', '', s2)
    s2 = re.sub('(?:(?<=^)|(?<=[.!?] ))([a-z])', lambda m: m.group(1).upper(), s2)
    if 詳:
        print('百 改寫：', s2)
    try:
        值, 說 = A89.算分(s2, 詳)
    except A89._拒 as e:
        raise _拒(f'A1八九.算分 拒：{e}')
    return (值, f'百分比／分數移出（改寫 {n} 處）→ {說}')
_停 = set('are were is was be been being got get gets did do does will would can could should have has had usually typically\nthe a an of from by to in on at for with already also only just still that this these those them they it its their his her\nsome any kind'.split())
_否 = re.compile("(?i)\\bnot\\b|n't\\b|\\bnever\\b|\\bno longer\\b|\\bnon-")

def _實詞(t):
    out = set()
    for w in re.findall('[a-z]+', t.lower().replace('non-', ' ')):
        if w in _停 or w in ('not', 'never', 'no', 'longer', 'n'):
            continue
        out.add(A87._幹(A87._單(w)))
    return out

def _名(片):
    字們 = re.findall("[A-Za-z][A-Za-z'-]*", 片)
    字們 = [w for w in 字們 if w.lower() not in ('the', 'these', 'those', 'his', 'her', 'their', 'its', 'all')]
    if not 字們:
        return (None, set())
    頭 = A87._單(字們[-1])
    return (頭, {w.lower() for w in 字們[:-1]})

def 算補(q, 詳=False):
    s = _前處理(q)
    句們 = A87._句(s)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        raise _拒('最後一句不是問句')
    問 = 句們[-1]
    條, 主 = A89._切問(問)
    身 = ' '.join(句們[:-1] + [c[:1].upper() + c[1:] + '.' for c in 條])
    if re.search('(?i)\\b(?:twice|times|than|more|less|fewer|each|per|every|average|total|altogether|in all|increase|decrease|discount|interest|tax|profit|cost|price|\\$)\\b|\\$', s):
        raise _拒('題中有倍／比較／每／錢詞')
    if re.search('\\d', 主):
        raise _拒('問句有數字')
    總 = {}
    用 = []
    for m in re.finditer('(?<![\\w./])(\\d+(?:\\.\\d+)?)(?![\\w./%])\\s+((?:[a-z][a-z-]* ){0,2}?[a-z][a-z-]*)\\b', 身):
        頭, j = A87._片語(m.group(2).split() + ['.'], 0)
        if not 頭:
            continue
        前 = 身[max(0, m.start() - 12):m.start()]
        if re.search('(?i)\\bof\\s*$', 前) and (not re.search('(?i)\\b(?:out of|class of|group of|total of|team of|set of|box of|bag of|crowd of|population of)\\s*$', 前)):
            continue
        後 = 身[m.end():m.end() + 40]
        if re.match('(?i)^ (?:are|were|is|was|got|get|did|do|have|had)\\b', 後) and re.search('(?i)(?:^|[.,] )\\s*$', 身[:m.start()]):
            continue
        if 頭 in 總:
            raise _拒(f'總堆 {頭} 有兩個')
        總[頭] = Fraction(m.group(1))
        用.append(m.start())
    if not 總:
        raise _拒('讀不出總堆（N U）')
    集 = dict(總)
    別名 = {}
    部 = []
    前基 = [None]
    for 句 in A87._句(身):
        for 子 in re.split('(?i),\\s*(?:and |while |but |so )?|;\\s*|\\s+(?=\\band (?:the rest|\\d|' + _分 + ')\\b)', 句.rstrip('.!')):
            子 = re.sub('(?i)^(?:and|also|but|while|of these|of those|among (?:them|these|those))\\s*,?\\s*', '', 子.strip())
            子 = re.sub('(?i)^(?:in a year|after a [a-z]+|in the end|then|later|if)\\s*,?\\s*', '', 子)
            m = re.match('(?i)^(?:out of|of) (?:the )?(\\d+(?:\\.\\d+)?) ([a-z ]+?)\\s*$', 子)
            if m:
                前基[0] = A87._片語(m.group(2).split() + ['.'], 0)[0]
                continue
            m = re.match('(?i)^(?P<f>' + _分 + '|\\d+)(?: of (?P<x>them|these|those|it|(?:the|these|those|his|her|their) (?:[a-z-]+ ){0,2}?[a-z]+s?|[a-z]+s))? (?P<p>(?:are|were|is|was|got|get|gets|came|have|has|had|did|do|does|usually|typically|own|owns|reported|said|like|likes|liked|prefer|prefers|play|plays|swim|swims|hike|hikes|paint|paints|passed|failed|smelled|smell|smells|voted|chose|chosen|wear|wears|wore|speak|speaks|went|go|goes|ride|rides|walk|walks|take|took|takes|eat|eats|drink|drinks|scored|managed|attended|showed)\\b.*)$', 子)
            mr = re.match('(?i)^the rest(?: of (?P<x>(?:the|them|these|those) ?(?:[a-z]+ ){0,2}?[a-z]*))? (?P<p>(?:are|were|is|was|have|has|had|do|did|does|own|got|get|went|go|play|like|liked|prefer)\\b.*)$', 子)
            if not m and (not mr):
                continue
            mm = m or mr
            x = (mm.group('x') or '').strip()
            if x.lower() in ('them', 'these', 'those', 'it', '') or x.lower() in ('the', ''):
                基 = 前基[0] or (next(iter(總)) if len(總) == 1 else None)
            else:
                頭, 修 = _名(x)
                基 = 別名.get((頭, frozenset(修))) or (頭 if 頭 in 集 else None) or 別名.get((頭, frozenset()))
            if 基 is None or 基 not in 集:
                raise _拒(f'子集句的基準讀不出（{子[:40]}）')
            p = mm.group('p')
            否 = bool(_否.search(p))
            實 = _實詞(p)
            if not 實:
                raise _拒(f'子集謂語沒有實詞（{子[:40]}）')
            if mr:
                部.append((基, None, 實, 否, True, None))
                前基[0] = 基
                continue
            f = m.group('f')
            if re.fullmatch('\\d+', f):
                值 = Fraction(int(f))
                if not m.group('x'):
                    raise _拒('整數子集沒寫 of them／of the X')
            else:
                值 = _分值(f) * 集[基] if 集.get(基) is not None else None
            if 值 is None:
                raise _拒('基準沒有值')
            新 = None
            pm = re.match('(?i)^(?:are|were|is|was)(?: all)? ((?:[a-z]+ ){0,2}?[a-z]+)$', p.strip())
            if pm and (not 否):
                詞們 = pm.group(1).split()
                if len(詞們) == 1 and (not re.search('s$', 詞們[0])) or A87._單(詞們[-1]) == 詞們[-1]:
                    新 = (基, frozenset({詞們[-1].lower()}))
                    名 = f'{詞們[-1].lower()} {基}'
                elif A87._單(詞們[-1]) == 基 or A87._單(詞們[-1]) in 集:
                    修n = frozenset((w.lower() for w in 詞們[:-1]))
                    if not 修n:
                        raise _拒(f'子集謂語和基準同名（{子[:40]}）')
                    新 = (A87._單(詞們[-1]), 修n)
                    名 = ' '.join(sorted(修n)) + ' ' + A87._單(詞們[-1])
                else:
                    頭n = A87._單(詞們[-1])
                    新 = (頭n, frozenset())
                    名 = 頭n
                別名[新] = 名
                if 新[0] == 基:
                    別名[基, frozenset({詞們[-1].lower()})] = 名
                集[名] = 值
            else:
                pm2 = re.match('(?i)^(?:got|get|were|was|are|is|came out|have|has)\\s+([a-z]+)$', p.strip())
                if pm2 and (not 否):
                    名 = f'{pm2.group(1).lower()} {基}'
                    別名[基, frozenset({pm2.group(1).lower()})] = 名
                    集[名] = 值
            部.append((基, 值, 實, 否, False, 新))
            前基[0] = 基
    if not 部:
        raise _拒('沒有子集句')
    數們 = re.findall('(?<![\\w./])\\d+(?:\\.\\d+)?%?(?:/\\d+)?', 身)
    if len(數們) != len(總) + sum((1 for x in 部 if not x[4])):
        raise _拒(f'有數字沒用到（{len(數們)} 個數、總堆 {len(總)}＋子集 {sum((1 for x in 部 if not x[4]))}）')
    mq = re.match('(?i)^how many (?:of (?P<them>them|these|those|the (?P<u1>(?:[a-z-]+ ){0,2}?[a-z]+)) )?(?P<u>(?:[a-z-]+ ){0,3}?[a-z]+s?)??\\s*(?:(?:in|at|on) (?:the|this|that|her|his|their) [a-z]+ )?(?P<p>(?:are|were|is|was|did|do|does|will|would|have|has|had|could|can|got|get)\\b.*?)\\??$', 主.strip())
    if not mq:
        raise _拒('問句不是 How many U … 謂語')
    qp = mq.group('p')
    u = (mq.group('u') or mq.group('u1') or '').strip()
    if u:
        頭, 修 = _名(u)
        非 = {w for w in 修 if w.startswith('non-')}
        修 = 修 - 非
        qb = 別名.get((頭, frozenset(修))) or (頭 if 頭 in 集 and (not 修) else None) or (別名.get((頭, frozenset())) if not 修 else None)
        if qb is None:
            raise _拒(f'問句的物 {u} 對不到總堆或子集')
        if 非:
            qp = qp + ' not ' + ' '.join((w[4:] for w in 非))
    else:
        qb = 前基[0] if mq.group('them') else None
        if qb is None:
            raise _拒('問句沒寫物')
    q否 = bool(_否.search(qp))
    q實 = _實詞(re.sub('(?i)\\b(?:she|he|they|it|i|we|you)\\b', ' ', qp))
    if not q實:
        raise _拒('問句謂語沒有實詞')
    同基 = [x for x in 部 if x[0] == qb]
    剩們 = [x for x in 同基 if x[4]]
    命中 = None
    for x in 剩們:
        if x[2] <= q實 | {'any'} and q實 <= x[2] | {'any'} and (q否 == x[3]):
            命中 = ('剩', x)
    for x in 同基:
        if x[4]:
            continue
        if x[2] & q實 and (x[2] <= q實 or q實 <= x[2]):
            if q否 == x[3]:
                raise _拒('問句和子集句同極性（問的是子集本身，不是補集）')
            if 命中:
                raise _拒('問句對到兩個子集句')
            命中 = ('補', x)
    if not 命中:
        raise _拒('問句沒點到補集謂語')
    if 命中[0] == '補':
        x = 命中[1]
        值 = 集[qb] - x[1]
        說 = f"補集：{qb} {集[qb]} − 子集 {x[1]}（{'/'.join(sorted(x[2]))}）= {值}"
    else:
        和 = sum((x[1] for x in 同基 if not x[4]))
        值 = 集[qb] - 和
        說 = f'其餘：{qb} {集[qb]} − 各子集和 {和} = {值}'
    if 詳:
        print('總：', 總, '集：', 集, '部：', 部, '問：', qb, q實, q否)
    if 值 < 0:
        raise _拒('答為負')
    if 值.denominator != 1:
        raise _拒('人／物數不是整數')
    return (值, 說)

def 算容(q, 詳=False):
    s = _前處理(q)
    s = re.sub('\\([^)]*\\)', ' ', s)
    句們 = A87._句(s)
    if len(句們) < 2:
        raise _拒('句數不足')
    問, 身 = (句們[-1], ' '.join(句們[:-1]))
    if not re.match('(?i)^(?:how many|how much|calculate|find|determine|what is)\\b', 問):
        raise _拒('最後一句不是問句')
    m = re.search('(?i)(?P<f>' + _分 + ')(?: of (?:it|the [a-z]+|its [a-z]+))? (?:is |are |was |were )?(?:already )?(?:used|busy|taken|occupied|full|filled|in use)\\b', 身)
    if not m or not re.search('(?i)\\balready\\b', 身):
        raise _拒('不是容量型（沒有 F already used）')
    if not re.search('(?i)\\b(?:still )?(?:available|free|unused|empty)\\b', 問):
        raise _拒('容量型問句沒問 available／free')
    數們 = re.findall('(?<![\\w./])(\\d+(?:\\.\\d+)?)(?![\\d.%/])\\s*([A-Za-z]+)', 身)
    if len(數們) != 1 or len(re.findall('\\d+(?:\\.\\d+)?%|\\d+/\\d+', 身)) != 1:
        raise _拒('容量型：數字不是剛好一個容量＋一個比例')
    v, u = (Fraction(數們[0][0]), 數們[0][1].lower())
    全 = {'gb': 'gigabyte', 'mb': 'megabyte', 'tb': 'terabyte', 'kb': 'kilobyte'}
    u2 = 全.get(u, A87._單(u))
    qm = re.search('(?i)\\b(?:how many|number of|amount of)\\s+(?:the\\s+)?([a-z]+)', 問)
    if not qm or 全.get(qm.group(1).lower(), A87._單(qm.group(1))) != u2:
        raise _拒('問句單位和容量單位不同')
    f = _分值(m.group('f'))
    值 = v * (1 - f)
    return (值, f'容量補集：{v} {u} ×(1−{f}) = {值}')

def 算同(q, 詳=False):
    s = _前處理(q)
    if not re.search('(?i)\\bthe same (?:amount|number|sum)\\b', s):
        raise _拒('沒有 the same amount')
    if re.search('(?i)\\bthe same (?:amount|number|sum)(?: of [a-z]+)? (?:as|that|each|every|per|in|on|for)\\b|\\beach\\b[^.?!]*\\bthe same\\b|\\bthe same (?:amount|number|sum)[^.?!]*\\b(?:each|every)\\b', s):
        raise _拒('the same amount as／each（均分或另一方的量，本件不做）')
    句們 = A87._句(s)
    新 = []
    n = 0
    for 句 in 句們:
        for m in list(re.finditer('(?i)\\bthe same (?:amount|number|sum)(?: of (?:money|[a-z]+s))?\\b', 句)):
            前 = 句[:m.start()]
            qs = re.findall('(\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? (?:[a-z]+ )?[a-z]+s?)\\b', 前)
            if not qs:
                raise _拒('the same amount 同句前面沒有量')
            ref = qs[-1]
            if len([x for x in qs if x.startswith('$') == ref.startswith('$')]) > 1:
                raise _拒('the same amount 同句前面有多個同類量（指哪一個不定）')
            if not re.search('(?i)\\b(?:' + A89._移詞 + ')\\b', 句[m.start() - 60 if m.start() > 60 else 0:m.start()]):
                raise _拒('the same amount 不在移出動作裡')
            句 = 句[:m.start()] + ref + 句[m.end():]
            n += 1
        新.append(句)
    if not n:
        raise _拒('沒改到')
    s2 = ' '.join(新)
    if 詳:
        print('同 改寫：', s2)
    try:
        值, 說 = A89.算(s2, 詳)
    except (A89._拒, A87._拒) as e:
        raise _拒(f'A1八九 拒：{e}')
    return (值, f'the same amount 寫回 → {說}')

def 算(q, 詳=False):
    錯 = []
    for k, f in (('補', 算補), ('補', 算容), ('百', 算百), ('同', 算同)):
        if not _子(k):
            continue
        try:
            return f(q, 詳)
        except _拒們 as e:
            錯.append(f'{k}：{e}')
    raise _拒('；'.join(錯) or '零件全關')

def 適用(題文):
    try:
        t = 題文 or ''
        句們 = _句成.切句(t.strip())
        if len(句們) < 2:
            return False
        問 = 句們[-1]
        if re.search('(?i)\\bthe same (?:amount|number|sum)\\b', t):
            return True
        有分 = re.search('(?i)\\d\\s*%|\\bpercent\\b|\\d+/\\d+|\\bhalf\\b|\\b(?:third|quarter|fourth|fifth|sixth|eighth|tenth)s?\\b|\\b\\d+ of (?:them|the)\\b', t)
        if not 有分:
            return False
        return bool(re.search("(?i)\\b(?:left|remain(?:s|ed|ing)?|still|not|available|free|unused|rest)\\b|n't\\b|\\bnon-", 問) or re.search('(?i)\\bthe rest\\b', t))
    except Exception:
        return False

def 解(q):
    if 中 or not 開() or (not 適用(q)):
        return None
    try:
        值, 說 = 算(q)
    except _拒們:
        return None
    except Exception:
        return None
    v = int(值) if 值.denominator == 1 else float(值)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f'（A1九十 {說}）', f'答：{v}']}

def 拒因(q):
    try:
        算(q)
        return None
    except _拒們 as e:
        return str(e)
    except Exception as e:
        return f'例外 {type(e).__name__}: {e}'
if __name__ == '__main__':
    for q in sys.argv[1:]:
        if not q.startswith('--'):
            try:
                print(算(q, 詳=True))
            except _拒們 as e:
                print('拒：', e)
