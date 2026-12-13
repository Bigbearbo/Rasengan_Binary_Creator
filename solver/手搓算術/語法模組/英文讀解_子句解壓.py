# -*- coding: utf-8 -*-
import os
import 引擎請求開關 as _請求
import re
import sys
from fractions import Fraction
from pathlib import Path
_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE / '句法讀題'):
    if str(_p) not in sys.path:
        sys.path.append(str(_p))

def 開():
    if '--不要讀解_子句解壓' in sys.argv:
        return False
    if '--要讀解_子句解壓' in sys.argv:
        return True
    e = _請求.取('子句解壓')
    if e in ('0', '1'):
        return e == '1'
    if _參快取:
        return _參快取[0]
    try:
        sys.path.insert(0, str(_HERE.parent.parent / '團隊系統'))
        import 團隊參數
        v = bool(int(團隊參數.get('子句解壓_開', 0)))
    except Exception:
        v = False
    _參快取.append(v)
    return v
_參快取 = []
_不明代 = {'it', 'its', 'they', 'them', 'their', 'this', 'that', 'these', 'those', 'one', 'ones', 'which', 'who'}
_人代 = {'he', 'she', 'i', 'we', 'you', 'him', 'her'}
_時名 = None

def _句(q):
    import 共用前處理 as P
    return P.sentences(q)

def _拆一句(s, 第一句):
    import 解壓 as Z
    atoms, meta = Z.解壓詳(s)
    if meta.get('退回') or len(atoms) <= 1:
        return ([s], None)
    doc = Z._DOC[1] if Z._DOC[0] == s.strip() else Z.nlp()(s.strip())
    for a in atoms:
        if a.get('cond'):
            return (None, '順序不明：條件子句（when／once）')
        if a.get('rel'):
            if not str(a['rel']).startswith('while'):
                return (None, '順序不明：因果子句（because／since）')
            k = int(str(a['rel']).split('原子')[-1])
            主a = a['text'].split()[0].lower()
            主b = atoms[k]['text'].split()[0].lower()
            if 主a == 主b or {主a, 主b} & (_人代 | _不明代):
                return (None, '順序不明：while 同時、同一主詞（互相依賴）')
    pairs, 先 = ([], [])
    for a in atoms:
        t = a['text']
        m = re.match('^(.+?) Having (?:was |been )?(\\w+)\\b(.*)$', t)
        if m:
            先.append((a, f'{m.group(1)} had {m.group(2)}{m.group(3)}'))
            continue
        if re.search('\\bhaving\\b', t, re.I):
            return (None, '分詞 having 沒補好')
        pairs.append((a, t))
    pairs = 先 + pairs
    atoms = [a for a, _ in pairs]
    texts = [t for _, t in pairs]

    def _連(x):
        return len(re.findall('\\b(?:and|but)\\b', x, re.I))
    if _連(s) - sum((_連(t) for t in texts)) > len(texts) - 1:
        return (None, '連接詞被吃掉卻沒拆開')
    for a, t in zip(atoms, texts):
        補 = [b['字'].lower() for b in a.get('補') or []]
        if re.search('[$\\d][\\d,.]*\\d?\\s+\\$?\\d', t):
            return (None, f'數字緊鄰（清單拆壞）：{t}')
        if re.match('(?:To|In order to|So that)\\b', t):
            return (None, f'目的片語被拆成句：{t}')
        if '關係子句' in (a.get('種類') or []):
            if not any((x.lower_ in ('who', 'which', 'that', 'whom') and x.dep_ in ('nsubj', 'nsubjpass', 'dobj', 'pobj') for x in doc if x.i not in (a.get('來源字') or []) and x.head.i in (a.get('來源字') or []))):
                return (None, f'關係子句沒有關係代名詞：{t}')
        if set(補) & _不明代:
            return (None, f'補進的代名詞回指不明：{t}')
        if 第一句 and set(補) & _人代:
            return (None, f'第一句補代名詞主詞：{t}')
        if '關係子句' in (a.get('種類') or []):
            先 = [b for b in a.get('補') or [] if b.get('補自')]
            for b in 先:
                tok = next((x for x in doc if x.idx == b['補自'][0]), None)
                逗which = tok is not None and tok.i + 2 < len(doc) and (doc[tok.i + 1].text == ',') and (doc[tok.i + 2].lower_ == 'which')
                of片 = tok is not None and tok.dep_ == 'pobj' and (tok.head.lower_ == 'of')
                if tok is not None and (tok.lemma_.lower() in Z.TIME_NOUNS or (tok.dep_ == 'pobj' and 逗which) or of片):
                    return (None, f'關係子句先行詞可疑（{tok.text}）')
        if not t[:1].isupper() and (not t[:1].isdigit()) and (t[:1] != '$'):
            return (None, f'原子句小寫開頭：{t}')
    return (texts, '＋'.join(sorted({k for a in atoms for k in a.get('種類') or []})))
最多輪 = 5
_攤 = [None]

def _並列攤平(t):
    if _攤[0] is None:
        import 並列攤平 as _A
        _攤[0] = _A
    try:
        r = _攤[0].攤(t)
    except Exception:
        return None
    return r if r and len(r) > 1 else None

def 拆迴圈(s, 第一句=False):
    片 = [s]
    型們 = []
    輪 = 0
    while 輪 < 最多輪:
        新, 變 = ([], False)
        for x in 片:
            t, 型 = _拆一句(x, 第一句)
            if t is None:
                return (None, 輪 + 1, 型)
            if 型:
                新 += t
                型們.append(型)
                變 = True
                continue
            a = _並列攤平(x)
            if a:
                新 += a
                型們.append('並列攤平')
                變 = True
            else:
                新.append(x)
        if not 變:
            break
        片 = 新
        輪 += 1
    return (片, 輪, 型們)
輪帳 = {}
_數字詞 = '(?:\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|dozen|half|twice|thrice|double|triple|third|quarter|fourth|fifth|percent)\\b)'
_問首 = re.compile('^(?:how|what|who|whom|whose|which|when|where|why|is|are|was|were|do|does|did|can|could|will|would|should|has|have|had|in total|altogether)\\b', re.I)
_事件動詞 = {'gave', 'give', 'gives', 'bought', 'buy', 'buys', 'sold', 'sell', 'sells', 'ate', 'eat', 'eats', 'lost', 'lose', 'loses', 'spent', 'spend', 'spends', 'received', 'receive', 'receives', 'took', 'take', 'takes', 'got', 'get', 'gets', 'found', 'find', 'finds', 'made', 'make', 'makes', 'baked', 'bake', 'bakes', 'used', 'use', 'uses', 'paid', 'pay', 'pays', 'sent', 'send', 'sends', 'added', 'add', 'adds', 'removed', 'picked', 'collected', 'earned', 'won', 'left', 'put', 'shared', 'split', 'divided', 'donated', 'borrowed', 'lent', 'returned', 'traded', 'kept', 'keeps', 'keep'}
_靜態動詞 = {'has', 'have', 'had', 'is', 'are', 'was', 'were', 'scored', 'scores', 'contains', 'contain', 'weighs', 'weigh', 'owns', 'own'}

def _五二開(名):
    return 開() and f'--不要讀解_五二{名}' not in sys.argv

def _大(s):
    return s[:1].upper() + s[1:] if s else s

def _降一句(s, 前句):
    用 = []
    t = s.strip()
    if t.endswith('?') and (not _問首.match(t)):
        t, _ = (t[:-1] + '.', 用.append('問號改句號'))
    m = re.match('^If ([^,]+)\\.$', t)
    if m and (not re.search('\\b(?:then|what|how)\\b', m.group(1), re.I)):
        t, _ = (_大(m.group(1)) + '.', 用.append('殘句If'))
    m = re.match('^(?:However|But|So|Also|Overall|Anyway|Well),?\\s+(.+)$', t)
    if m and (not re.match('then\\b', m.group(1), re.I)):
        t, _ = (_大(m.group(1)), 用.append('話語詞'))
    m = re.match('^(?:When|Once|During|While|As soon as)\\s+([^,]+),\\s+(.+)$', t)
    if m and (not re.search(_數字詞, m.group(1), re.I)) and re.search('\\d', m.group(2)):
        t, _ = (_大(m.group(2)), 用.append('背景子句'))
    m = re.search(', (?:who|whom) ([^,.]*?)(?=(?: and |, |\\.$))', t)
    if m and (not re.search(_數字詞, m.group(1), re.I)) and (len(m.group(1).split()) <= 6):
        尾 = t[m.end():]
        if 尾.startswith(', '):
            尾 = ' ' + 尾[2:]
        t, _ = (t[:m.start()] + 尾, 用.append('描述關係子句'))
    m = re.search('\\b\\d+ ([a-z]+) (?:got|get|gets|came|went|left|joined|boarded|arrived|entered|exited|walked|jumped|climbed|stepped)\\b', t)
    if m:
        t2 = re.sub('\\band (\\d+) (?=(?:got|get|gets|came|went|left|joined|boarded|arrived|entered|exited|walked|jumped|climbed|stepped)\\b)', lambda x: f'and {x.group(1)} {m.group(1)} ', t)
        if t2 != t:
            t, _ = (t2, 用.append('省略名詞補回'))
    m = re.search('\\b(twice|thrice|half|\\d+ times|(?:two|three|four|five) times) that (tall|long|old|heavy|high|wide|far|big|deep)\\b', t)
    if m:
        前 = re.findall('\\b([A-Z][a-z]+) (?:is|was) \\d[\\d.,]* [a-z]+ ' + m.group(2) + '\\b', (前句 or '') + ' ' + t[:m.start()])
        if len(set(前)) >= 1:
            t, _ = (t[:m.start()] + f'{m.group(1)} as {m.group(2)} as {前[-1]}' + t[m.end():], 用.append('that指代量'))
    t2 = re.sub('\\bas (much|many) ((?:[a-z]+ )?[a-z]+) (?=[A-Z][a-z]+ (?:has|have|had|does|did)\\b)', 'as \\1 \\2 as ', t)
    if t2 != t:
        t, _ = (t2, 用.append('補as'))
    m = re.match('^((?:[A-Z][a-z]+|He|She|They)) (.+?), keeping (the rest|the remaining [a-z]+|the others?)\\b(.*?)\\.$', t)
    if m:
        v = 'keep' if m.group(1) == 'They' else 'keeps'
        return ([f'{m.group(1)} {m.group(2)}.', f'{m.group(1)} {v} {m.group(3)}{m.group(4)}.'], 用 + ['分詞keeping'])
    r = _清單拆(t)
    if r:
        return (r, 用 + ['清單拆句'])
    m = re.match('^(?P<pre>(?:On [A-Z][a-z]+, )?)(?P<s>[A-Z][a-z]+|He|She|They) (?P<v>[a-z]+) (?P<n>\\d+) (?P<x>[a-z]+(?: [a-z]+)?) each to (?P<a>[A-Z][a-z]+) and (?P<b>[A-Z][a-z]+)\\.$', t)
    if m:
        頭 = f"{m.group('pre')}{m.group('s')} {m.group('v')} {m.group('n')} {m.group('x')} to "
        return ([頭 + m.group('a') + '.', 頭 + m.group('b') + '.'], 用 + ['each分配'])
    m = re.match('^(?P<h>.+?) to each of them\\.$', t)
    if m and 前句:
        mm = re.search('\\bto ([A-Z][a-z]+) and ([A-Z][a-z]+)\\b', 前句)
        if mm and re.search('\\d', m.group('h')):
            h = m.group('h')
            主 = re.search('\\b([A-Z][a-z]+) [a-z]+s? \\d', 前句)
            if 主 and 主.group(1) not in (mm.group(1), mm.group(2)):
                h = re.sub('\\b(?:he|she|He|She)\\b', 主.group(1), h, count=1)
            return ([f'{h} to {mm.group(1)}.', f'{h} to {mm.group(2)}.'], 用 + ['each分配'])
    return ([t], 用)
_清單主 = '(?:(?:A|An|The|His|Her|Their) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+|He|She|They|I|We)'
_清單動 = '(?:also )?(?:contains?|has|have|had|spent|spends|spend|bought|buys|owns|collected|picked|sold|sells|ate|eats)'
_項首 = re.compile('^(?:\\$?\\d[\\d,]*(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty)\\b', re.I)

def _清單拆(t):
    m = re.match('^(?P<s>' + _清單主 + ') (?P<v>' + _清單動 + ') (?P<rest>.+)\\.$', t)
    if not m or re.search('\\b(?:each|per|total|than|times|twice|half|together|altogether|in all|respectively|for every|of them|of which)\\b', m.group('rest'), re.I):
        return None
    項 = [re.sub('^(?:and |then |finally |and finally |and then )+', '', p.strip()) for p in re.split(',\\s+(?:and\\s+)?|\\s+and\\s+', m.group('rest'))]
    項 = [p for p in 項 if p]
    if len(項) < 2 or not all((_項首.match(p) for p in 項)) or any((len(p.split()) > 8 for p in 項)):
        return None
    if any((re.search('\\b(?:is|are|was|were|has|have|had)\\b', p) or set(p.lower().split()) & _事件動詞 for p in 項)):
        return None
    if ', ' not in m.group('rest'):
        return None
    return [f"{m.group('s')} {m.group('v')} {p}." for p in 項]

def 降解(q):
    if not _五二開('降解'):
        return (q, [])
    out, 報 = ([], [])
    try:
        import 英文樣板_使用者規則一 as _規一
        import 拆解前處理 as _拆層
        q6 = _拆層.and句展開(q)
        if q6 != q and (not _規一._十三終態合(q6)):
            q6 = q
    except Exception:
        q6 = q
    if q6 != q:
        q, _ = (q6, 報.append('and並列展開（規則一⑥）'))
    句們 = _句(q)
    for k, s in enumerate(句們):
        if k == len(句們) - 1:
            out.append(s)
            continue
        t, 用 = _降一句(s, 句們[k - 1] if k else '')
        out += t
        報 += 用
    return (' '.join(out), 報) if 報 else (q, [])
_比較RE = re.compile('\\b(?:than|as)\\s+(?:his |her |their |the |its |my |our )?([A-Za-z]+)')
_非名 = {'many', 'much', 'a', 'an', 'tall', 'long', 'old', 'heavy', 'big', 'high', 'wide', 'far', 'fast', 'large', 'small', 'short', 'well', 'soon', 'before', 'usual', 'possible', 'good', 'deep', 'twice', 'half', 'she', 'he', 'they', 'it', 'much', 'the'}

def _詞根(w):
    w = w.lower()
    if w.endswith("'s"):
        w = w[:-2]
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def _引(s):
    return {_詞根(x) for x in _比較RE.findall(s) if x.lower() not in _非名 and (not x.isdigit())}

def _定(s):
    if not re.search('\\d|\\b(?:twice|thrice|half|times)\\b', s):
        return set()
    out = set()
    m = re.match('^(?:(?:His|Her|Their|The|My|Our) ([a-z]+)|([A-Z][a-z]+))\\b', s)
    if m:
        out.add(_詞根(m.group(1) or m.group(2)))
    return (out | _物(s)) - _非名

def _物(s):
    out = set()
    for x in re.findall('\\d[\\d,.]* (?:(?:more|less|fewer|[a-z]+) )?([a-z]+)', s):
        out.add(_詞根(x))
    for x in re.findall('\\b(?:as many|as much|more|fewer|less)\\s+([a-z]+)', s):
        out.add(_詞根(x))
    return out - _非名

def _靜態(s):
    字 = re.findall('[a-z]+', s.lower())
    return bool(set(字) & _靜態動詞) and (not set(字) & _事件動詞)

def 依賴重排(句們):
    if not _五二開('重排') or len(句們) < 3:
        return (句們, '')
    體 = [s for s in 句們 if not s.rstrip().endswith('?')]
    尾 = [s for s in 句們 if s.rstrip().endswith('?')]
    n = len(體)
    引 = [_引(s) for s in 體]
    定 = [_定(s) if _靜態(s) else set() for s in 體]
    前置 = {i: set() for i in range(n)}
    for i in range(n):
        for k in 引[i]:
            if any((k in 定[j] for j in range(i))):
                continue
            後 = [j for j in range(i + 1, n) if k in 定[j] and (not 引[j] & {k}) and (k in _物(體[j]) or _物(體[i]) & _物(體[j]))]
            if 後:
                前置[i].add(後[0])
    if not any(前置.values()):
        return (句們, '')
    排, 已 = ([], set())
    while len(排) < n:
        可 = [i for i in range(n) if i not in 已 and 前置[i] <= 已]
        if not 可:
            return (句們, '')
        i = min(可)
        排.append(i)
        已.add(i)
    if 排 == list(range(n)):
        return (句們, '')
    動 = [i for k, i in enumerate(排) if i != k]
    lo, hi = (min(動), max(動))
    if not all((_靜態(體[i]) or not re.search(_數字詞, 體[i], re.I) for i in range(lo, hi + 1))):
        return (句們, '')
    return ([體[i] for i in 排] + 尾, '依賴重排（' + '→'.join((str(i + 1) for i in 排)) + '）')
五二用 = [False]

def 改寫(q):
    q0 = q
    q, 降報 = 降解(q)
    五二用[0] = False
    句們 = _句(q)
    out, 型們 = ([], [])
    if 降報:
        型們.append('降解：' + '＋'.join(dict.fromkeys(降報)))
    輪帳.clear()
    for k, s in enumerate(句們):
        if s.rstrip().endswith('?'):
            out.append(s)
            continue
        if 降報 and re.search('\\b(?:a|an) [a-z]+ (?:containing|holding) \\d', s) and (not re.search(',| and ', s)):
            out.append(s)
            continue
        try:
            t, 輪, 型 = 拆迴圈(s, k == 0)
        except Exception as e:
            return (q0, f'解壓例外 {type(e).__name__}')
        if t is None:
            return (q0, 型)
        if 輪:
            輪帳[k] = 輪
            型們.append('＋'.join(型) + f'（{輪} 輪）')
        out += t
    out, 排報 = 依賴重排(out)
    if 排報:
        型們.append(排報)
    五二用[0] = bool(降報 or 排報)
    if 五二用[0]:
        try:
            import 英文樣板_使用者規則一 as _規一
            if not _規一._十三終態合(' '.join(out)):
                五二用[0] = False
                return (q0, '綁定檢查不過（終態物≠問的物）')
        except Exception:
            pass
    if not 型們:
        return (q0, '沒有可拆的句子')
    return (' '.join(out), '；'.join(型們))
_人名 = [None]

def _人們():
    if _人名[0] is None:
        import json
        try:
            d = json.load(open(_HERE / '知識庫' / '人名性別.json', encoding='utf-8'))
            _人名[0] = {x for k in ('女名', '男名', '女詞', '男詞') for x in d.get(k, [])}
        except Exception:
            _人名[0] = set()
    return _人名[0]

def _生字(v):
    try:
        from nltk.corpus import wordnet as wn
    except Exception:
        return False
    v = v.lower()
    try:
        return not (wn.synsets(v) or wn.morphy(v, wn.VERB))
    except Exception:
        return False
_流向句 = re.compile("^(?P<s>[A-Z][a-z]+|He|She|They|I|We) (?P<v>[a-z]+) (?P<n>\\d+(?:\\.\\d+)?|a|an|one|two|three|four|five|six|seven|eight|nine|ten) (?P<o>[a-z]+(?: [a-z]+)?) (?P<p>to|from|into|onto) (?P<t>[A-Za-z' ]+?)\\.$")

def 生字流向(q):
    out, 報 = ([], [])
    for s in _句(q):
        m = _流向句.match(s.strip())
        if not m or not _生字(m.group('v')):
            out.append(s)
            continue
        p, t = (m.group('p'), m.group('t').strip())
        前 = f"{m.group('s')} "
        尾 = f"{m.group('n')} {m.group('o')}"
        if p in ('to', 'from'):
            if not (t.lower() in _人們() | {'him', 'her', 'them'} and "'" not in t and (' ' not in t)):
                return (q, [f"拒：生字 {m.group('v')}＋{p} {t}（對象不是人，流向不明）"])
            s2 = 前 + (f'gave {尾} to {t}.' if p == 'to' else f'got {尾} from {t}.')
            報.append(f"{m.group('v')}＋{p} 人 → {('給出' if p == 'to' else '收到')}")
        else:
            if not re.fullmatch('(?:a|an|the|his|her|their|my|our) [a-z]+', t):
                return (q, [f"拒：生字 {m.group('v')}＋{p} {t}（容器說不清，流向不明）"])
            容 = re.sub('^(?:his|her|their|my|our|the) ', 'a ', t)
            s2 = 前 + f'put {尾} {p} {容}.'
            報.append(f"{m.group('v')}＋{p} 容器 → 位置變動（所有權不變）")
        out.append(s2)
    if not 報:
        return (q, [])
    return (' '.join(out), 報)

def 生字流向開():
    if '--不要讀解_生字流向' in sys.argv:
        return False
    e = os.environ.get('生字流向')
    if e in ('0', '1'):
        return e == '1'
    return 開()

def 收(q2, r2, 數字詞=None):
    if r2.get('status') != 'ok' or r2.get('推測') or r2.get('value') is None:
        return (False, '沒答')
    v = Fraction(r2['value'])
    if v < 0:
        return (False, '負數')
    程 = [str(x) for x in r2.get('過程', ())]
    if any(('主答欄晉升' in x or '【未用' in x or '【推測】' in x for x in 程)):
        return (False, '過程有晉升／未用／推測')
    if any((x.endswith('樣板）') or '樣板）' in x for x in 程)) and (not (五二用[0] and _五二開('准樣板'))):
        return (False, '過程有樣板')
    if v.denominator != 1 and re.search('\\bhow many\\b', q2.split('.')[-1], re.I):
        return (False, 'how many 答非整數')
    解 = None
    if 五二用[0] and _五二開('擾動'):

        def 解(x):
            import 英文讀解 as _ER
            _ER._子句解壓中.append(1)
            try:
                return _ER._出處擾動解(x)
            finally:
                _ER._子句解壓中.pop()
    try:
        import 英文讀解_數字出處 as _出處
        沒, 錢干 = _出處.缺(q2, r2, 數字詞, 解)
    except Exception as e:
        return (False, f'數字出處例外 {type(e).__name__}')
    if 沒 or 錢干:
        return (False, f'數字沒角色 {沒 + 錢干}')
    return (True, '')
if __name__ == '__main__':
    for q in sys.argv[1:]:
        q2, 報 = 改寫(q)
        print(q)
        print('  →', q2 if q2 != q else '（不改寫）', '｜', 報)
