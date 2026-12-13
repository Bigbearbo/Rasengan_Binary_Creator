# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))

def 開():
    return os.environ.get('英文讀解_五六合乘', '1') != '0' and '--不要讀解_五六合乘' not in sys.argv
_數詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_數詞.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90})
_數RE = '(?:\\$?\\d[\\d,]*(?:\\.\\d+)?|(?:' + '|'.join(sorted(_數詞, key=len, reverse=True)) + ')\\b)'
_找數 = re.compile('(?<![\\w.$])(' + _數RE + ')(?![\\w])', re.I)
_比較 = re.compile('\\b(?:than|more|less|fewer|times|twice|thrice|half|double|triple|quarter|percent|each|every other)\\b|%|/', re.I)
_期 = '(?:day|week|month|year|hour|minute|night|morning|weekend)'
_尾期 = re.compile('\\s+((?:per|a|an|each|every)\\s+' + _期 + '|daily|weekly|monthly|yearly|hourly)\\s*$', re.I)
_頭期 = re.compile('^((?:In|For|During)\\s+(?:one|a|an|1)\\s+' + _期 + '|(?:Every|Each|Per)\\s+' + _期 + '|Once a ' + _期 + '),\\s*', re.I)
_問禁 = re.compile('\\b(?:more|less|fewer|than|left|remain\\w*|each|average|difference|times|percent|rest|other|only|just|per person|apiece|alone|ratio|fraction|longer|shorter|change|save|lose|owe)\\b|%', re.I)
_群字 = re.compile('\\b(?:they|them|both|together|altogether|combined|in all|in total|total|all of them|the (?:two|three|four|five|\\d+) \\w+|(?:his|her|their|my|our) (?:two|three|four|five|\\d+) \\w+)\\b', re.I)
_代 = {'he', 'she', 'it', 'they', 'i', 'we', 'you', 'him', 'her', 'them'}

def _句(q):
    return [s for s in _句成.切句(q.strip(), '舊前瞻錢數引號') if s]

def _數們(s):
    return [m for m in _找數.finditer(s)]

def _nlp():
    p = os.path.join(_HERE, '句法讀題')
    if p not in sys.path:
        sys.path.append(p)
    import 解壓 as Z
    return Z.nlp()

def _主動(s):
    doc = _nlp()(s)
    root = next((t for t in doc if t.dep_ == 'ROOT'), None)
    if root is None or root.pos_ not in ('VERB', 'AUX'):
        return None
    sub = next((c for c in root.children if c.dep_ in ('nsubj', 'nsubjpass')), None)
    if sub is None:
        return None
    toks = list(sub.subtree)
    i0, i1 = (toks[0].i, toks[-1].i)
    if i0 != 0 and (not re.match('^(?:On|In|For|During|Every|Each|And on|Then)\\b', s)):
        return None
    m = _找數.search(s)
    if not m:
        return None
    主 = doc[i0:i1 + 1].text
    尾 = doc[i1].idx + len(doc[i1].text)
    if 尾 > m.start():
        return None
    return (主, s[尾:m.start()].strip(), root.lemma_.lower())

def _展開(s):
    t = s.rstrip('.').strip()
    m = re.match('^(?:And |Then )?(?:On |Every )?(' + _日 + '(?:(?:,\\s*|\\s+and\\s+|,\\s*and\\s+)' + _日 + ')+),?\\s+(.+)$', t)
    if m and len(_數們(m.group(2))) >= 1 and (not _比較.search(m.group(2))):
        天們 = re.findall(_日, m.group(1))
        if len(天們) == len(set(天們)) >= 2:
            return [f'On {d}, {m.group(2)}.' for d in 天們]
    if _比較.search(t) or len(_數們(t)) < 2:
        return [s]
    頭 = _頭期.match(t)
    前綴 = ''
    if 頭:
        前綴 = 頭.group(1)
        t = t[頭.end():]
    項 = [x.strip() for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+(?=(?:his|her|their|my|our|the|[A-Z]\\w*)\\b)', t) if x.strip()]
    if len(項) < 2 or any((len(_數們(x)) != 1 for x in 項)):
        return [s]
    a = _主動(項[0])
    if not a or not a[1]:
        return [s]
    主, 動, 原 = a
    全 = []
    for k, x in enumerate(項):
        m = _找數.search(x)
        前 = x[:m.start()].strip()
        if k == 0:
            y, 原k = (x, 原)
        elif not 前:
            y, 原k = (f'{主} {動} {x}', 原)
        elif _有動詞(前):
            b = _主動(x)
            if not b or not b[1]:
                return [s]
            y, 原k = (x, b[2])
            主, 動, 原 = b
        else:
            y, 原k = (f'{前} {動} {x[m.start():]}', 原)
        全.append([y, 原k])
    末期 = _尾期.search(全[-1][0])
    if 末期 and (not any((_尾期.search(y) for y, _ in 全[:-1]))):
        for y in 全[:-1]:
            if y[1] == 全[-1][1]:
                y[0] = f'{y[0]} {末期.group(1)}'
    出 = []
    for y, _ in 全:
        if 前綴:
            y = f'{y} {前綴[0].lower() + 前綴[1:]}'
        出.append(y[0].upper() + y[1:] + '.')
    return 出

def _有動詞(片):
    doc = _nlp()(片)
    return any((t.pos_ in ('VERB', 'AUX') for t in doc))

def _規(x):
    return re.sub('^(?:the|a|an|his|her|their|my|our)\\s+', '', x.strip().lower())

def _值(tok):
    t = tok.lower().lstrip('$').replace(',', '')
    if t in _數詞:
        return Fraction(_數詞[t])
    try:
        return Fraction(t)
    except Exception:
        return None

def 分(q):
    句們 = _句(q)
    if len(句們) < 2:
        return (None, '句子太少')
    問 = 句們[-1]
    前提 = None
    m = re.match('^(?:If|Knowing that|Given that)\\s+(.+?),\\s*((?:how|what|calculate|find)\\b.*)$', 問, re.I)
    if m:
        if re.search("\\b(?:not|n't|never|would|could|wanted|were)\\b", m.group(1), re.I) or _比較.search(m.group(1).replace('each', '')):
            return (None, '問句前的條件不能當事實')
        前提 = m.group(1)[0].upper() + m.group(1)[1:] + '.'
        問 = m.group(2)[0].upper() + m.group(2)[1:]
    if not re.search('\\?\\s*$', 問) and (not re.match('^(?:Calculate|Find|Determine)\\b', 問)):
        return (None, '最後一句不是問句')
    if re.match('^If\\b', 問) or _問禁.search(問) or re.search('\\bif\\b', 問, re.I):
        return (None, '問句有條件或比較／剩餘字')
    if re.search('\\b(?:apart|between|meet|closer|away from each other)\\b', 問, re.I) and (not re.search('\\bopposite directions?\\b', q, re.I)):
        return (None, '問相距但沒寫反方向')
    身 = []
    for s in 句們[:-1] + ([前提] if 前提 else []):
        身 += _展開(s)
    資 = []
    for i, s in enumerate(身):
        ns = _數們(s)
        if not ns:
            資.append((i, s, None))
            continue
        a = _主動(s.rstrip('.'))
        資.append((i, s, (a, len(ns))))
    from collections import defaultdict
    依動 = defaultdict(list)
    for i, s, x in 資:
        if x and x[0] and (not _比較.search(s)):
            主, _, 動 = x[0]
            依動[動].append((i, 主, _時段(s)))
    群 = None
    for 動, 們 in 依動.items():
        主們 = []
        for _, 主, _t in 們:
            if _規(主) not in _代 and _規(主) not in [_規(z) for z in 主們]:
                主們.append(主)
        if len(主們) >= 2:
            if 群:
                return (None, '兩組成員')
            群 = ('主', 動, 主們)
    if not 群:
        for 動, 們 in 依動.items():
            時們 = [t for _, _, t in 們]
            主同 = len({_規(z) for _, z, _t in 們 if _規(z) not in _代}) <= 1
            if len(們) >= 2 and all(時們) and (len(set(時們)) == len(時們)) and 主同 and (動 not in _狀態):
                if 群:
                    return (None, '兩組成員')
                群 = ('時', 動, 時們)
    if not 群:
        return (None, '沒有並列成員')
    型, 動, 主們 = 群
    鍵 = {_規(z) if 型 == '主' else z: z for z in 主們}
    成員 = {z: [] for z in 主們}
    共, 背, 核 = ([], [], [])
    中心 = {_規(z).split()[-1] for z in 主們} if 型 == '主' else set()
    for i, s, x in 資:
        if x is None:
            背.append((i, s))
            continue
        if 型 == '主':
            主 = _規(x[0][0]) if x[0] else None
        else:
            主 = _時段(s) if x[0] and x[0][2] == 動 else None
        if 主 in 鍵:
            成員[鍵[主]].append((i, s))
            continue
        if 型 == '時' and x[0] and (x[0][2] == 動):
            return (None, f'同動詞的數句沒有時段：{s}')
        ns = _數們(s)
        if len(ns) == 1 and _值(ns[0].group(1)) == len(主們):
            後 = s[ns[0].end():].strip().split()
            if any((re.sub('[^a-z]', '', w.lower()).rstrip('s') in {c.rstrip('s') for c in 中心} for w in 後[:3])):
                核.append((i, s))
                continue
        if 主 and 主 not in _代 and (x[0][2] == 動):
            return (None, f'同動詞的數句主詞對不上成員：{s}')
        共.append((i, s))
    if any((len(v) != 1 for v in 成員.values())):
        return (None, '成員句數不是各一句')
    return ((身, 背, 成員, 共, 核, 問, 型), f"成員 {len(主們)}（{('主詞' if 型 == '主' else '時段')}；動詞 {動}）：{'、'.join(主們)}")
_狀態 = {'have', 'be', 'own', 'contain', 'hold', 'weigh', 'cost', 'remain', 'leave', 'keep', 'measure', 'need', 'want', 'know'}
_日 = '(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)s?'
_時段RE = re.compile('\\b(in the (?:morning|afternoon|evening)|at (?:night|noon|lunch|dinner|breakfast)|on ' + _日 + '(?:(?:,\\s*|\\s+and\\s+|,\\s*and\\s+)' + _日 + ')*|(?:last|this|next) (?:week|month|year|weekend|' + _日 + ')|yesterday|today|tomorrow|(?:in|during) (?:January|February|March|April|May|June|July|August|September|October|November|December))\\b', re.I)

def _時段(s):
    m = _時段RE.search(s)
    return m.group(1).lower() if m else None
_全期 = re.compile('\\s*\\b(?:for the whole (?:day|week|month|year)|(?:in|during) the whole (?:day|week)|all day|that day|in all|in total|altogether|together|combined|over the (?:two|three) days)\\b', re.I)
_助單 = {'do': 'does', 'have': 'has', 'are': 'is', 'were': 'was'}

def 成員問(問, 主, 成員們, 核):
    低 = 問.lower()
    並 = re.search('\\b([A-Z][a-z]+) and ([A-Z][a-z]+)\\b', 問)
    並名 = bool(並) and {並.group(1).lower(), 並.group(2).lower()} == {_規(z) for z in 成員們}
    for z in 成員們:
        if re.search('\\b' + re.escape(_規(z)) + '\\b', 低) and (not _群字.search(問)) and (not 並名):
            return None
    m = _群字.search(問) or 並名
    if not m:
        return 問
    n = re.search('\\b(?:the|his|her|their|my|our) (two|three|four|five|\\d+) (\\w+)', 問, re.I)
    if n and _值(n.group(1)) != len(成員們):
        return None
    q = 問
    主詞 = re.compile('\\b(?:[A-Z][a-z]+ and [A-Z][a-z]+|(?:the|his|her|their|my|our) (?:two|three|four|five|\\d+) \\w+|they both|they|both of them|the two of them|all of them)\\b')
    換 = 主詞.search(q)
    if 換:
        前 = q[:換.start()]
        主x = 主 if not 前 else re.sub('^(His|Her|Their|The|My|Our|Its)\\b', lambda k: k.group(1).lower(), 主)
        q = 前 + 主x + q[換.end():]
        主 = 主x
        q = re.sub('\\b(do|have|are|were)(\\s+' + re.escape(主) + ')\\b', lambda k: _助單[k.group(1).lower()] + k.group(2), q, count=1)
    elif re.search('\\bthem\\b', q):
        q = re.sub('\\bthem\\b', 主, q, count=1)
    q = re.sub('\\s+(?:together|altogether|combined|in all|in total|both)(?=\\s|\\?|$)', '', q)
    q = re.sub('\\b(?:a )?total (?:number of )?', '', q)
    q = re.sub('\\s{2,}', ' ', q).strip()
    if q == 問 or _群字.search(q):
        return None
    return q[0].upper() + q[1:]
_換期 = {('day', 'week'): 7, ('week', 'year'): 52, ('month', 'year'): 12, ('day', 'year'): 365, ('minute', 'hour'): 60}
_單 = {'daily': 'day', 'weekly': 'week', 'monthly': 'month', 'yearly': 'year', 'hourly': 'hour'}
_率期RE = re.compile('\\b(?:per|a|an|each|every)\\s+(' + _期 + ')\\b|\\b(daily|weekly|monthly|yearly|hourly)\\b', re.I)
_問期RE = re.compile('\\b(?:(?:per|a|an|each|every)\\s+(' + _期 + ')|(daily|weekly|monthly|yearly|hourly)|(?:in|after|for|over)\\s+(a|an|one|\\d+|' + '|'.join(_數詞) + ')\\s+(' + _期 + ')s?)\\b', re.I)

def 對期(問, 句們):
    率 = set()
    for s in 句們:
        for m in _率期RE.finditer(s):
            率.add((m.group(1) or _單[m.group(2).lower()]).lower())
    m = _問期RE.search(問)
    if not m or not 率:
        return 問
    if len(率) > 1:
        return None
    r = 率.pop()
    if m.group(1) or m.group(2):
        q單, n = ((m.group(1) or _單[m.group(2).lower()]).lower(), Fraction(1))
    else:
        q單, n = (m.group(4).lower(), Fraction(1) if m.group(3).lower() in ('a', 'an', 'one') else _值(m.group(3)))
    if q單 == r:
        return 問
    k = _換期.get((r, q單))
    if not k or n is None:
        return None
    總 = n * k
    return 問[:m.start()] + f'in {總} {r}s' + 問[m.end():]

def 時段問(問, 時們=()):
    if _時段(問):
        return None
    q = _全期.sub('', 問)
    if 時們 and all((re.fullmatch('on ' + _日, t, re.I) for t in 時們)):
        q = re.sub('\\s*\\b(?:in (?:a|one) week|(?:a|per|each|every|that) week|weekly)\\b', '', q, flags=re.I)
    q2 = re.sub('\\b(?:the )?total (?:number of )?', '', q)
    if q == 問 and q2 == q:
        return None
    q2 = re.sub('\\s{2,}', ' ', q2).strip()
    return q2[0].upper() + q2[1:]
from 英文讀解_每份 import _乾淨

def 解(q, 讀):
    x, 說 = 分(q)
    if x is None:
        return None
    身, 背, 成員, 共, 核, 問, 型 = x
    主們 = list(成員)
    總 = Fraction(0)
    行們 = [f'（讀英文五六 先合再乘：{說}；分配到每個成員各自重讀再相加）']
    for 主 in 主們:
        q主 = 成員問(問, 主, 主們, 核) if 型 == '主' else 時段問(問, 主們)
        if q主 is None:
            return None
        q主 = 對期(q主, [s for _, s in 成員[主]] + [s for _, s in 共])
        if q主 is None:
            return None
        句 = sorted(背 + 共 + 成員[主], key=lambda t: t[0])
        子 = ' '.join((s for _, s in 句)) + ' ' + q主
        r = 讀(子)
        if not _乾淨(r):
            return None
        v = Fraction(str(r['value'])).limit_denominator(10000)
        i0, s0 = 成員[主][0]
        m = _找數.search(s0)
        x0 = _值(m.group(1))
        if not x0:
            return None
        新 = ('$' if m.group(1).startswith('$') else '') + str(x0 * 2 if (x0 * 2).denominator == 1 else float(x0 * 2))
        新 = 新.replace('Fraction', '')
        s2 = s0[:m.start()] + 新 + s0[m.end():]
        子2 = ' '.join((s2 if i == i0 else s for i, s in 句)) + ' ' + q主
        r2 = 讀(子2)
        if not _乾淨(r2) or Fraction(str(r2['value'])).limit_denominator(10000) != 2 * v:
            return None
        總 += v
        行們.append(f'  成員 {主}：{子[-200:]} → {v}（數 ×2 重讀 → {2 * v}，成比例）')
    行們.append(f"  合計 {' + '.join(('…' for _ in 主們))} = {總}")
    值 = int(總) if 總.denominator == 1 else float(總)
    return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '過程': 行們}

def 適用(q):
    句們 = _句(q)
    if len(句們) < 2:
        return False
    問 = 句們[-1]
    前提 = None
    m = re.match('^(?:If|Knowing that|Given that)\\s+(.+?),\\s*((?:how|what|calculate|find)\\b.*)$', 問, re.I)
    if m:
        if re.search("\\b(?:not|n't|never|would|could|wanted|were)\\b", m.group(1), re.I) or _比較.search(m.group(1).replace('each', '')):
            return False
        前提 = m.group(1)
        問 = m.group(2)[0].upper() + m.group(2)[1:]
    if not re.search('\\?\\s*$', 問) and (not re.match('^(?:Calculate|Find|Determine)\\b', 問)):
        return False
    if re.match('^If\\b', 問) or _問禁.search(問) or re.search('\\bif\\b', 問, re.I):
        return False
    if re.search('\\b(?:apart|between|meet|closer|away from each other)\\b', 問, re.I) and (not re.search('\\bopposite directions?\\b', q, re.I)):
        return False
    帶數 = [s for s in 句們[:-1] + ([前提] if 前提 else []) if _數們(s)]
    if any((len(_數們(s)) >= 2 or re.search(_日, s) for s in 帶數)):
        return True
    return sum((1 for s in 帶數 if not _比較.search(s))) >= 2
if __name__ == '__main__':
    sys.path.insert(0, _HERE)
    import 英文讀解 as ER
    for q in sys.argv[1:]:
        if q.startswith('--'):
            continue
        x, 說 = 分(q)
        print('分：', 說)
        if x:
            print('  展開：', ' '.join(x[0]))
            for 主 in x[2]:
                print('  ', 主, '→', 成員問(x[5], 主, list(x[2]), x[4]) if x[6] == '主' else 時段問(x[5], list(x[2])))
        r = 解(q, ER.解)
        print('答：', r and r['value'])
        for l in (r or {}).get('過程', []):
            print('  ', l)
