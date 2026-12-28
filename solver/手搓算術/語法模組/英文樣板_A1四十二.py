# -*- coding: utf-8 -*-
import json
import os
import re
import 句子成分 as _句成
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
_政策檔 = HERE / '英文階梯' / '綁定政策.json'
_快 = {}
_非名 = set('If How What When Where Which Who Why The A An In On At After Before During Each Every He She They It His Her Their\nThere This That Then So But And Now Today Yesterday Tomorrow Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February\nMarch April May June July August September October November December Mr Mrs Ms Dr I We You Last Next One Two Three Four Five Six\nSeven Eight Nine Ten Half Twice Assuming Given Since For From To With By Of As All Some Most Both Either Neither Each Every Over\nUnder About Per Only Also Then Than While Because Although However Therefore Including Excluding Altogether Together'.split())
_境介 = {'in', 'for', 'per', 'every', 'each', 'within', 'after', 'over', 'at', 'by', 'on', 'during', 'of', 'before', 'than'}
_數 = '(?:\\d+(?:[.,]\\d+)*(?:/\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|dozen)'
_停 = set('more less fewer than as of the a an and or times time each per every on in at from for to with by during this that\nlast next his her their its my our your total all some only just also about over under into out up down off away most many much\nother another new old same then now if when while so but more taller older longer heavier bigger larger higher farther further\nshorter younger lighter smaller lower cheaper extra additional different whole full half'.split())
_錢 = {'$', 'dollar', 'money', 'cent', 'buck'}
_量綱 = {}
for _g, _ws in (('長度', 'mile kilometer meter foot feet inch centimeter millimeter yard'), ('時間', 'second minute hour day week month year'), ('重量', 'pound kilogram ounce gram ton'), ('容量', 'gallon liter quart pint cup milliliter')):
    for _w in _ws.split():
        _量綱[_w] = _g
_不規則 = {'feet': 'foot', 'geese': 'goose', 'mice': 'mouse', 'children': 'child', 'people': 'person', 'women': 'woman', 'men': 'man', 'teeth': 'tooth', 'clothes': 'clothes', 'series': 'series', 'species': 'species'}
_非物 = set('tall wide long high deep big old young wrong right correct correctly incorrectly yesterday today tomorrow altogether\ntogether respectively ago left remaining percent sq square cubic times total apiece each overall instead later earlier already\nalone again too even still back extra'.split())
_單複54 = {'canvas': 'canvas', 'canvases': 'canvas', 'gas': 'gas', 'gases': 'gas', 'bus': 'bus', 'buses': 'bus', 'cactus': 'cactus', 'cactuses': 'cactus', 'cacti': 'cactus', 'atlas': 'atlas', 'atlases': 'atlas', 'bonus': 'bonus', 'bonuses': 'bonus', 'lens': 'lens', 'lenses': 'lens', 'walrus': 'walrus', 'walruses': 'walrus', 'octopus': 'octopus', 'octopuses': 'octopus', 'circus': 'circus', 'circuses': 'circus', 'iris': 'iris', 'irises': 'iris', 'virus': 'virus', 'viruses': 'virus'}

def _單(w):
    w = w.lower()
    if w in _不規則:
        return _不規則[w]
    if w in _單複54 and __import__('os').environ.get('A1五十四') != '0':
        return _單複54[w]
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|sses|xes|uses|oes)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def 拆(q):
    s = [x for x in 題文正規.切句(q.strip(), '舊前瞻錢數') if x]
    if not s or '?' not in s[-1]:
        return None
    陳, 問 = (s[:-1], s[-1])
    m = re.match('(?i)^((?:if|given that|assuming) [^?]+?),\\s*((?:how|what)\\b.*)$', 問)
    if m:
        陳, 問 = (陳 + [m.group(1)], m.group(2))
    return (陳, 問)

def _詞(s):
    return re.findall("\\$|[A-Za-z]+(?:'s)?|\\d+(?:[.,]\\d+)*(?:/\\d+)?%?|[^\\sA-Za-z\\d$]", s)

def 物們(s, 含境=False):
    W = _詞(s)
    w = [x.lower() for x in W]
    out = []
    for i, x in enumerate(w):
        if x == '$':
            out.append(frozenset({'$'}))
            continue
        是數 = re.fullmatch(_數, x) is not None
        if not (是數 or x in ('more', 'fewer', 'less') or (x in ('many', 'much') and i and (w[i - 1] == 'as'))):
            continue
        if 是數 and i and (w[i - 1] == '$'):
            continue
        if 是數 and (not 含境) and i and (w[i - 1] in _境介 or (i > 1 and w[i - 1] in ('a', 'an', 'the') and (w[i - 2] in _境介))):
            continue
        run, j = ([], i + 1)
        while j < len(w) and j < i + 4:
            y = w[j]
            if not re.fullmatch('[a-z]+', y) or y in _停 or re.fullmatch(_數, y) or W[j][0].isupper():
                break
            run.append(y)
            j += 1
        while len(run) > 1 and re.search('ing$', run[-1]) and (len(run[-1]) > 5) and _四三開():
            run.pop()
        if not run or run[-1] in _非物 or (re.search('(?:ed|ly)$', run[-1]) and len(run[-1]) > 4):
            continue
        if os.environ.get('A1五十一') != '0' and len(run) == 1 and re.fullmatch('(?:half|halves|third|thirds|quarter|quarters|fourth|fourths|fifth|fifths|sixth|sixths|eighth|eighths|tenth|tenths)', run[0]):
            continue
        alt = {_單(run[-1])}
        if j + 1 < len(w) and w[j] == 'of' and re.fullmatch('[a-z]+', w[j + 1]) and (w[j + 1] not in _停):
            k = j + 1
            while k + 1 < len(w) and re.fullmatch('[a-z]+', w[k + 1]) and (w[k + 1] not in _停) and (k < j + 3):
                k += 1
            alt.add(_單(w[k]))
        out.append(frozenset(('$' if a in _錢 else a for a in alt)))
    return out

def 問物(問):
    m = re.search('(?i)\\bhow (?:many|much) ((?:[a-z]+ ){0,3}?)(?:do|does|did|are|were|is|was|will|would|can|could|has|have|had|should|of|in|on|at|for|altogether|together|in total|to)\\b', 問)
    if not m:
        return None
    run = [x for x in m.group(1).lower().split() if x not in _停]
    if not run:
        return None
    x = _單(run[-1])
    return '$' if x in _錢 else x

def _集合():
    if 'S' not in _快:
        sys.path.insert(0, str(HERE))
        from 常識 import 集合 as S
        _快['S'] = S
    return _快['S']

def 同物(x, y):
    if x == y:
        return True
    try:
        b = _集合().屬於(x, y)
        return b.get('種') == '答' and b.get('值') == 1
    except Exception:
        return False

def 人名們(s):
    return {m.group(0) for m in re.finditer('\\b[A-Z][a-z]+\\b', s) if not _句成.不是人名(m.group(0), _非名, s, m.start())}

def 核人(陳, 問, 比較=True):
    陳文 = ' '.join(陳)
    問2 = re.sub('^\\W*[A-Za-z]+', '', 問)
    缺 = sorted((n for n in 人名們(問2) if not re.search(f'\\b{n}\\b', 陳文)))
    if 缺 and __import__('os').environ.get('A1五十二') != '0':
        缺 = [n for n in 缺 if not (n.endswith('s') and re.search(f'\\b{n[:-1]}\\b', 陳文) and (re.search(f'\\bthe {n}\\b', 問2) or re.search(f'\\b{n} \\d+ ?(?:-|–|to|through) ?\\d+\\b', 問2)))]
    if 缺 and __import__('os').environ.get('A1五十九') != '0':
        主 = re.search('\\b(?:will|would|does|did|do|should|must|can)\\s+([A-Z][a-z]+)\\b', 問)
        if 主 and 主.group(1) not in 缺 and re.search(f'\\b{主.group(1)}\\b', 陳文):
            缺 = [n for n in 缺 if not (re.search(f'\\b(?:charge|charges|sell|sells|give|gives|pay|pays|bill|bills)\\b[^?]*?\\b(?:to|for)\\s+{n}\\b', 問2) and (not re.search(f'\\b{n}\\s+(?:has|have|had|get|gets|got|pays?|paid|buys?|bought|own|owns)\\b', 問2)))]
    if 缺:
        return f"人沒綁：問句的 {'、'.join(缺)} 陳述裡沒出現"
    if not 比較:
        return None
    全文 = 陳文 + ' ' + 問
    for n in 人名們(陳文):
        前們 = []
        for m in re.finditer(f'\\b{n}\\b', 全文):
            mp = re.search('(\\w+)([^\\w]*)$', 全文[:m.start()])
            後 = 全文[m.end():m.end() + 8]
            前們.append('' if re.match(',? (?:who|whose)\\b', 後) else mp.group(1).lower() if mp and (not re.search('[.!?;]', mp.group(2))) else '')
        if 前們 and all((p in ('than', 'as') for p in 前們)):
            return f'人沒綁：{n} 只當比較對象，沒給量'
    return None

def 核物(陳, 問):
    陳物 = [x for st in 陳 for x in 物們(st)]
    X = 問物(問)
    if X:
        壞 = sorted({'/'.join(sorted(a)) for a in 陳物 if not any((同物(x, X) for x in a))})
        if 壞 and __import__('os').environ.get('A1五十四') != '0':
            全 = {y for a in 陳物 for y in a}
            壞 = [b for b in 壞 if not (X in 全 and any((X != x and X.endswith(x) and (len(x) >= 4) for x in b.split('/'))))]
            陳文54 = ' '.join(陳)
            壞 = [b for b in 壞 if not all((re.search(f'(?i)\\b(?:before|after) {re.escape(x)}\\b', 陳文54) for x in b.split('/')))]
        return f"物沒綁：所求 {X}，陳述有 {'、'.join(壞)}" if 壞 else None
    if len(set(陳物)) > 1:
        a0 = 陳物[0]
        for a in 陳物[1:]:
            if not any((同物(x, y) or 同物(y, x) for x in a for y in a0)):
                return f"物沒綁：陳述的物 {'/'.join(sorted(a0))}、{'/'.join(sorted(a))} 不一致"
    return None

def 核單位(陳, 問):
    綱 = {}
    for st in 陳 + [問]:
        直 = [_單(w) for w in re.findall(f'(?i)\\b{_數} (?:square |cubic )?([a-z]+)', st)] if _四三開() else []
        for x in [x for a in 物們(st, 含境=True) for x in a] + [_單(w) for w in re.findall('(?i)\\b(?:in|of|how many) ([a-z]+)\\b', st)] + 直:
            x = _不規則.get(x, x) if _四三開() else x
            g = _量綱.get(x)
            if g:
                綱.setdefault(g, set()).add(x)
    for g, us in 綱.items():
        if len(us) > 1:
            return f"單位沒綁：{g} 有 {'、'.join(sorted(us))}"
    return None

def 核主(陳, 問):
    名 = set()
    for st in 陳:
        for 前 in ('', '[^,.]{0,40},\\s*'):
            m = re.match(f"^\\W*{前}(?:(?:[Ii]f|[Ww]hen|[Gg]iven that|[Aa]ssuming|[Aa]fter|[Bb]efore)\\s+)?(?:(?:Mr|Mrs|Ms|Dr)\\.?\\s+)?([A-Z][a-z]+)(?=['’]s\\b|,|\\s+(?:[a-z]+ly\\s+|then\\s+|also\\s+|just\\s+)?(?:[a-z]+(?:s|ed)|has|had|is|was|can|cannot|could|will|would|did|does|do|and|bought|gave|took|made|ate|sold|got|spent|ran|went|saw|read|wrote|drove|rode|paid|left|lost|found|kept|sent|built|grew|drew|threw|caught|won|swam|began|brought|came|chose|cut|dug|fed|flew|forgot|gets|hid|hung|knew|led|lent|met|put|quit|rang|sang|sat|shot|slept|sold|spun|stood|stole|swept|taught|told|thought|tore|understood|wore|wove|wanted|needed)\\b)", st)
            if m and m.group(1) not in _非名:
                名.add(m.group(1))
                break
    問2 = re.sub('^\\W*[A-Za-z]+', '', 問)
    名 |= 人名們(問2)
    return f"主沒綁：帳主有 {'、'.join(sorted(名))}" if len(名) > 1 else None
_同快 = {}

def _同快查(x, y):
    k = (x, y, __import__('os').environ.get('A1五十三'))
    if k not in _同快:
        _同快[k] = 同物(x, y)
    return _同快[k]

def 核孤(陳, 問):
    X = 問物(問)
    if not X:
        return None
    全 = ' '.join(陳) + ' ' + 問
    詞們 = [_單(w) for w in re.findall('[A-Za-z]+', 全) if len(w) > 2 and w.lower() not in _停]
    計 = {}
    for w in 詞們:
        計[w] = 計.get(w, 0) + 1
    名詞 = {x for st in 陳 + [問] for a in 物們(st, 含境=True) for x in a}
    名詞 |= {_單(w) for w in re.findall('(?i)\\b(?:the|his|her|their|a|an|each|every|per|of|some|all|other) ([a-z]{3,})', 全) if w.lower() not in _停}
    for st in 陳:
        st = re.sub('(?i)\\b(?:' + '|'.join(sorted(_非物)) + ')\\b', ' ', st)
        for a in 物們(st):
            if '$' in a or any((_同快查(x, X) or _同快查(X, x) for x in a)):
                continue
            if any((計.get(x, 0) >= 2 for x in a)):
                continue
            if any((_量綱.get(x) for x in a)):
                continue
            別 = {w for w in 名詞 if w not in a and w != X}
            if any((_同快查(x, w) or _同快查(w, x) for x in a for w in 別)):
                continue
            return f"孤物：{'/'.join(sorted(a))} 整題只出現一次、跟所求 {X} 和別的名詞都沒有關係"
    return None
核們 = {'人': 核人, '物': 核物, '單位': 核單位, '主': 核主, '孤': 核孤}
核們['人寬'] = lambda 陳, 問: 核人(陳, 問, 比較=False)

def 政策():
    if 'P' not in _快:
        try:
            _快['P'] = json.load(open(_政策檔, encoding='utf-8'))
        except Exception:
            _快['P'] = {}
    return _快['P']

def 核(q, 項們):
    p = 拆(q)
    if not p:
        return None
    陳, 問 = p
    for k in 項們:
        try:
            why = 核們[k](陳, 問)
        except Exception:
            why = None
        if why:
            return why
    return None

def 綁定核對(q, 族):
    if '--不要A1四十二綁定' in sys.argv:
        return None
    P = 政策()
    d = P.get('族', {}).get(族, P.get('*', {}))
    try:
        import 英文樣板_A1四十四 as _A44
        if not _A44.全關():
            _A44.掛上()
            why = _A44.排核對(q, 族)
            if why:
                return why
            if _A44.已內核(族):
                return None
    except ImportError:
        pass
    項 = [k for k in ('人', '物', '單位', '主', '孤', '名', '認', '零') if d.get(k) and (k not in ('主', '孤') or _四三開()) and (k in 核們)]
    if 族.endswith('關係網通用·關係網通用') and __import__('os').environ.get('A1五十二') != '0':
        項 = ['人寬' if k == '人' else k for k in 項]
    if 族.endswith('時序帳') and __import__('os').environ.get('A1六十二') != '0' and re.search('(?i)how many (?:[a-z]+ )?(?:did|does|will) [A-Z][a-z]+ (?:receive|get|got)\\??\\s*$', q):
        項 = [k for k in 項 if k not in ('主', '名')]
    return 核(q, 項)

def _四三開():
    import os
    return os.environ.get('A1四十三') != '0' and '--不要A1四十三' not in sys.argv
from fractions import Fraction
import 數詞 as _數詞表
import 題文正規

def _F(s):
    s = s.strip()
    if '/' in s:
        a, b = s.split('/')
        return Fraction(int(a), int(b))
    return Fraction(s)
_詞數 = {**_數詞表.一到(12)}
_數RX = '\\d+(?:\\.\\d+)?(?:/\\d+)?'

def _數們(s):
    return re.findall(f'(?<![\\w.]){_數RX}(?![\\w/])', s) + [w for w in re.findall('(?i)\\b[a-z]+\\b', s) if w.lower() in _詞數]

def _ok(v, 過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程) + [f'答：{v}']}

def _開(名):
    return '--不要A1四十二樣板' not in sys.argv and f'--不要A1四十二{名}' not in sys.argv
_月 = 'January|February|March|April|May|June|July|August|September|October|November|December'

def 月份日量(q):
    s = [x for x in 題文正規.切句(q.strip(), '舊') if x]
    if len(s) < 2 or '?' not in s[-1]:
        return None
    ml = re.findall(f'\\b(?:{_月})\\b', ' '.join(s[:-1]))
    if len(ml) < 2 or len(set(ml)) != len(ml):
        return None
    問 = s[-1]
    問k = None
    mq = re.match('(?i)^how many (?P<U>[a-z]+)(?: of [a-z]+)? (?:will|does|did|do|would) (?:he|she|they|[A-Z][a-z]+) (?:need|use|feed|eat|give|drink)\\b.*\\bfor (?:all (?:the )?)?(?P<k>[a-z]+|\\d+) months\\?$', 問)
    if not mq and __import__('os').environ.get('A1五十四') != '0':
        mq = re.match('(?i)^how many (?P<U>[a-z]+)(?: of [a-z]+)? (?:will|does|did|do|would) (?:he|she|they|[A-Z][a-z]+) (?:need|use|feed|eat|give|drink)\\b.*\\bfor (?:(?P<b>both) months|(?:those|these|the) (?P<k>[a-z]+|\\d+) months|the (?:entire |whole )?(?P<k2>[a-z]+|\\d+)-month period)\\?$', 問)
        if mq:
            k = '2' if mq.group('b') else mq.group('k') or mq.group('k2')
            mq = re.match('(?i)^how many (?P<U>[a-z]+)', 問)
            問k = k
    if not mq:
        return None
    k = 問k or mq.group('k')
    k = k.lower()
    if k == 'both' and __import__('os').environ.get('A1五十四') != '0':
        k = '2'
    k = _詞數.get(k, int(k) if k.isdigit() else None)
    if k != len(ml):
        return None
    U = _單(mq.group('U'))
    量句 = [x for x in s[:-1] if _數們(x)]
    if len(量句) != 1:
        return None
    段們 = re.findall(f'(?i)\\b({_數RX}) ([a-z]+) (?:of [a-z]+ )?(?:in the (morning|afternoon|evening)|at (night|noon|lunch|dinner))', 量句[0])
    if len(段們) < 2 and __import__('os').environ.get('A1五十四') != '0':
        段們 = [(n, u, f'{a} {b}', '') for n, u, a, b in re.findall(f'(?i)\\b({_數RX}) ([a-z]+) (?:of [a-z]+ )?(before|after) (school|work|breakfast|lunch|dinner)\\b', 量句[0])]
    if len(段們) < 2 or len(_數們(量句[0])) != len(段們) or len({x[2] or x[3] for x in 段們}) != len(段們):
        return None
    if any((_單(u) != U for _, u, _, _ in 段們)):
        return None
    if re.search('(?i)\\b(?:every|each|per|a) (?:other|week|month|weekend)\\b|\\btimes\\b', 量句[0]):
        return None
    日 = sum((_F(n) for n, _, _, _ in 段們))
    try:
        import 英文樣板_A1三十一 as A31
        天們 = [A31.查天數(m) for m in ml]
    except Exception:
        return None
    if any((t is None for t in 天們)):
        return None
    總天 = sum((t[0] for t in 天們))
    return _ok(日 * 總天, [f"短句：每天＝{'＋'.join((f'{n} {u}（{a or b}）' for n, u, a, b in 段們))}＝{日} {U}（現在式習慣句＝每天一次）", f"短句：月份 {'、'.join(ml)} 天數 {'＋'.join((str(t[0]) for t in 天們))}＝{總天}（{(t[1] if (t := 天們[0]) else '')} 等；2 月預設 28）", f'所求：{日}×{總天}'])
_單位別 = {'km': 'kilometer', 'kms': 'kilometer', 'hr': 'hour', 'hrs': 'hour', 'min': 'minute', 'mins': 'minute', 'mi': 'mile'}

def _正單(w):
    w = w.lower()
    return _單(_單位別.get(w, w))

def 求速率換單位(q):
    s = [x for x in 題文正規.切句(q.strip(), '舊') if x]
    if len(s) != 2:
        return None
    m = re.match(f'(?i)^(?:A|An|The) [a-z]+ (?:runs|ran|walks|walked|swims|swam|drives|drove|rides|rode|cycles|cycled|travels|traveled|travelled|covers|covered) (?P<d>{_數RX}) (?P<U1>[a-z]+) in (?P<t>{_數RX}) (?P<U2>[a-z]+)\\.$', s[0]) or re.match(f'^(?:[A-Z][a-z]+) (?:runs|ran|walks|walked|swims|swam|drives|drove|rides|rode|cycles|cycled|travels|traveled|travelled|covers|covered) (?P<d>{_數RX}) (?P<U1>[a-z]+) in (?P<t>{_數RX}) (?P<U2>[a-z]+)\\.$', s[0])
    mq = re.match('(?i)^what (?:is|was) (?:his|her|its|their|the) (?:average )?speed in (?P<U3>[a-z]+) (?:per|an|a) (?P<U4>[a-z]+)\\?$', s[1])
    if not m or not mq:
        return None
    import 英文樣板_A1四十 as A40
    U1, U2, U3, U4 = (_正單(m.group('U1')), _正單(m.group('U2')), _正單(mq.group('U3')), _正單(mq.group('U4')))
    if not (A40._是時(U2) and A40._是時(U4)) or A40._是時(U1) or A40._是時(U3):
        return None
    距比 = A40._比值(U1, U3)
    時比 = A40._比值(U2, U4)
    if 距比 is None or 時比 is None:
        return None
    d, t = (_F(m.group('d')) * 距比, _F(m.group('t')) * 時比)
    if t == 0:
        return None
    return _ok(d / t, [f"短句：距離＝{m.group('d')} {U1}＝{d} {U3}；時間＝{m.group('t')} {U2}＝{t} {U4}（換算.json）", f'所求：速率＝距離÷時間＝{d}÷{t}（{U3} per {U4}）'])

def 買齊差額(q):
    s = [x for x in 題文正規.切句(q.strip(), '舊') if x]
    if len(s) != 3:
        return None
    m1 = re.match(f'^([A-Z][a-z]+) wants to (?:earn enough money to |save (?:up )?(?:enough )?(?:money )?to )?buy ({_數RX}) (?:new )?([a-z]+)\\.$', s[0])
    m2 = re.match(f'(?i)^Each ([a-z]+) costs \\$({_數RX})\\.$', s[1])
    m3 = re.match(f'^If (?P<a>[A-Z][a-z]+|he|she) already has \\$(?P<h>{_數RX}), how much (?:more )?(?:money )?(?:does|will) (?P<b>[A-Z][a-z]+|he|she) need(?: to save(?: up)?)?\\?$', s[2])
    if not (m1 and m2 and m3):
        return None
    人 = m1.group(1)
    if any((x not in (人, 'he', 'she') for x in (m3.group('a'), m3.group('b')))):
        return None
    if _單(m1.group(3)) != _單(m2.group(1)):
        return None
    n, p, h = (_F(m1.group(2)), _F(m2.group(2)), _F(m3.group('h')))
    v = n * p - h
    if v <= 0:
        return None
    return _ok(v, [f'短句：要買 {n} {m1.group(3)}，每個 ${p} → 總價＝{n * p}', f'短句：已有 ${h}', f'所求：還要存＝{n * p}−{h}'])

def 件數乘長換單位(q):
    s = [x for x in 題文正規.切句(q.strip(), '舊') if x]
    ms = [re.search(f'\\bThere are ({_數RX}) ([a-z]+) that are each ({_數RX}) ([a-z]+) long\\.$', x) for x in s[:-1]]
    ms = [m for m in ms if m]
    mq = re.search('(?i)\\bhow many ([a-z]+) will (?:he|she|they|[A-Z][a-z]+) spend (?:watching|reading|listening to|playing) (?:the|all|them|it)\\b[^?]*\\?$', s[-1])
    if len(ms) != 1 or not mq or len([x for x in _數們(q) if x.lower() != 'one']) != 2:
        return None
    if re.search('(?i)\\b(?:break|pause|minutes? between|twice|again|skip)', s[-1]) and (not re.search('(?i)\\bno breaks\\b', s[-1])):
        return None
    m = ms[0]
    import 英文樣板_A1四十 as A40
    U1, U2 = (_單(m.group(4)), _單(mq.group(1)))
    if not (A40._是時(U1) and A40._是時(U2)):
        return None
    k = A40._比值(U1, U2)
    if k is None:
        return None
    v = _F(m.group(1)) * _F(m.group(3)) * k
    return _ok(v, [f'短句：{m.group(1)} {m.group(2)} × 每個 {m.group(3)} {U1}＝{_F(m.group(1)) * _F(m.group(3))} {U1}', f'短句：1 {U1}＝{k} {U2}（換算.json）', f'所求：{v} {U2}'])
族們 = (('月份日量', 月份日量), ('求速率換單位', 求速率換單位), ('買齊差額', 買齊差額), ('件數乘長換單位', 件數乘長換單位))

def 試(q):
    if '--不要A1四十二樣板' in sys.argv:
        return None
    for 名, f in 族們:
        if f'--不要A1四十二{名}' in sys.argv:
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
