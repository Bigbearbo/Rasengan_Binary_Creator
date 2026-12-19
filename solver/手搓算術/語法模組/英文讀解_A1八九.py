# -*- coding: utf-8 -*-
import itertools
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import 英文讀解_A1八七 as A87
import 英文讀解_分數基準 as _基
import 數詞 as _數詞表
import 題文正規
中 = []

def 開():
    return os.environ.get('A1八九', '1') != '0' and '--不要A1八九' not in sys.argv

def _子(k):
    return 開() and os.environ.get(f'A1八九_{k}', '1') != '0'

class _拒(Exception):
    pass
_移詞 = 'ate|eat|eats|eaten|drank|drink|drinks|drunk|consumed?|consumes|gave|give|gives|given|donated?|donates|lost|lose|loses|broke|break|breaks|broken|used|use|uses|threw|throw|throws|thrown|removed?|removes|sent|send|sends|mailed|lent|lend|lends|spent|spend|spends|(?:flew|ran|walked|swam|hopped|drove|went|got) away|popped|burst|melted|wasted|shared|handed out|passed out|dropped|discarded|left the|leave the|leaves the|quit|lent out|gave out|cut off|crossed off|delivered|planted|fed|feeds|feed|paid|pay|pays|bought|buy|buys|purchased?|purchases|sold|sell|sells|returned'
_存詞 = 'has|have|had|owns?|owned|got|gets|get|received?|receives|found|finds?|picked|picks?|collected|collects?|caught|catches|catch|made|makes?|baked|bakes?|earned|earns?|saved|saves?|won|wins?|grew|grows?|starts? with|started with|began with|begins? with|brought|brings?|gathered|harvested|contains?|contained|holds?|held|was given|were given|is given|are given|filled|stocked|there (?:is|are|was|were)|starts? out with|started out with|had saved|has saved|keeps?|kept|withdrew|withdraws?'
_錢出 = {'paid', 'pay', 'pays', 'bought', 'buy', 'buys', 'purchased', 'purchase', 'purchases'}
_物出 = {'sold', 'sell', 'sells'}
_擋 = re.compile('(?i)%|\\bpercent|\\btwice\\b|\\bhalf\\b|\\bhalves\\b|\\bdouble[ds]?\\b|\\btriple[ds]?\\b|\\btimes (?:as|more|less|the)\\b|\\bthan\\b|\\baverage\\b|\\bfraction\\b|\\bratio\\b|\\bquarter\\b|\\bthird\\b|\\bfourth\\b|\\bfifth\\b|\\bevery other\\b|\\bthe rest\\b|\\bthe others?\\b|\\bthe remaining\\b|\\bremainder\\b|\\bsplit\\b|\\bequally\\b|\\bevenly\\b|\\bshared? (?:equally|evenly)\\b|\\bprofit|\\bdiscount|\\btax\\b|\\binterest\\b|\\bolder\\b|\\byounger\\b|\\bage\\b|\\byears? old\\b|\\bincrease|\\bdecrease|\\bprobab|\\bchance\\b|\\bper ?cent\\b|\\bor \\$|\\bat least\\b|\\bat most\\b|\\bmore (?:than|money)\\b|\\bfewer\\b|\\bless\\b|\\banother\\b|\\bthe other\\b|\\beach of\\b|\\bfirst\\b|\\bsecond\\b|\\blast\\b|\\bnext\\b|\\bof (?:the|his|her|their|its) [a-z]+(?: [a-z]+)? (?:are|were|is|was)\\b|\\bthe same\\b|\\bas (?:much|many)\\b|\\bplanned?\\b|\\bplans?\\b|\\bwants? to\\b|\\bwanted to\\b|\\bhopes?\\b|\\bintend|\\bsupposed\\b|\\bgoing to\\b|\\bif (?!.*\\?)')
_剩問 = re.compile('(?i)\\b(?:left|remain(?:s|ed|ing)?|still)\\b')
_非名 = set('He She They It We I You The A An This That These Those There Then If When After Before Each Every His Her Their Its In On At For\nBut And So How What Which Who Of To By With From As Also Only Some All Both Last Next First Today Yesterday Later Now Finally Afterwards\nMr Mrs Ms Dr Monday Tuesday Wednesday Thursday Friday Saturday Sunday My Our Your Once One Two Three Four Five Six Seven Eight Nine Ten'.split())
_代 = {'he', 'she', 'they', 'it', 'i', 'we'}
_前綴 = re.compile('(?i)^(?:(?:then|later|afterwards|after that|next|finally|now|today|yesterday|so|and|but|also|later on|in (?:the )?(?:morning|afternoon|evening)|on (?:mon|tues|wednes|thurs|fri|satur|sun)day|at (?:lunch|dinner|night|school|home)|that (?:day|week|evening|morning|afternoon)|the next day|over the weekend|during (?:the )?[a-z]+)\\b,?\\s*)+')

def _主詞(子):
    s = _前綴.sub('', 子.strip())
    if not s:
        return None
    if re.match('(?i)^there (?:is|are|was|were|will be)\\b', s):
        return ('有',)
    if re.match('^\\$?\\d', s):
        return ('數',)
    m = re.match('(?i)^(he|she|they|it|i|we)\\b', s)
    if m:
        return ('代',)
    m = re.match("^(?:(?:Mr|Mrs|Ms|Dr)\\.? )?([A-Z][a-z]+)('s)?\\b", s)
    if m and (not _句成.不是人名(m.group(1), _非名, s, m.start(1))):
        return ('他',) if m.group(2) else ('名', m.group(1))
    m = re.match('(?i)^(?:his|her|their|its|my|our|your)\\b', s)
    if m:
        return ('他',)
    m = re.match('(?i)^(?:the|a|an|this|that) ((?:[a-z]+ ){0,2}?)([a-z]+)\\b(?= (?:' + _存詞 + '|' + _移詞 + '|is|are|was|were|will|can|could|would)\\b)', s)
    if m:
        return ('NP', A87._單(m.group(2)))
    if re.match('(?i)^(?:' + _存詞 + '|' + _移詞 + ')\\b', s):
        return ('承',)
    return None

def _角色(子, 求錢):
    s = 子.lower()
    s = re.sub('\\b(?:to|in order to) (?:' + _移詞 + ')\\b', ' ', s)
    s = re.sub('\\bstart(?:s|ed)? (?:out )?(?:the [a-z]+ )?with\\b', 'started with', s)
    存 = re.search('\\b(?:' + _存詞 + ')\\b', s)
    移 = re.search('\\b(?:' + _移詞 + ')\\b', s)
    if re.search('\\b(?:was|were|is|are) given\\b(?! away)', s):
        移 = None
    if 移:
        w = 移.group(0).split()[0]
        if w in _錢出:
            r = '移' if 求錢 else '存'
        elif w in _物出:
            r = '存' if 求錢 else '移'
        else:
            r = '移'
        if r == '移' and os.environ.get('逐份受領舊帳守門', '1') != '0':
            from 英文讀解 import 逐份受領尾
            if 逐份受領尾(s[移.end():]):
                raise _拒('逐份受領不能記成單筆流出')
        if 存 and 存.start() < 移.start() and (not re.match('(?:had|has|have) (?:' + _移詞 + ')\\b', s[存.start():])):
            raise _拒(f'子句同時有存詞 {存.group(0)} 和移詞 {移.group(0)}')
        return r
    if 存:
        if 求錢 and re.search('\\b(?:bought|buys?|purchased?)\\b', s):
            return '移'
        return '存'
    return None

def _them改寫(s):

    def 換(m):
        if m.group(2):
            return f'{m.group(1)} {m.group(2)}'
        前 = s[:m.start()]
        mm = list(re.finditer('\\d+ (?:[a-z]+ )?([a-z]+s)\\b', 前))
        if not mm:
            raise _拒('of them 找不到指涉')
        return f'{m.group(1)} {mm[-1].group(1)}'
    return re.sub('\\b(\\d+) of (?:them|these|those|the ([a-z]+s))\\b', 換, s)

def _拆(句):
    out = []
    for 子 in re.split('\\s*[,;:]\\s*|\\s+(?=\\band (?:if |then |each |every ))|\\s+(?=\\band (?!the |a |an |his |her |their |its )[a-z]+ \\$?\\d)', 句.rstrip('.!?')):
        while True:
            m = re.search('\\s+and (?=(?:he|she|they|[A-Z][a-z]+|(?:his|her|their|its|my) [a-z]+) [a-z]+\\b)', 子)
            if not m or not re.search('\\d', 子[:m.start()]) or 子[m.end():].split()[0] in _非名 - {'He', 'She', 'They'}:
                break
            out.append(子[:m.start()])
            子 = 子[m.end():]
        out.append(子)
    return out

def _帳本(段們, 求錢, 條起, 承主=None):
    量們 = []
    主體 = 承主
    for 句號, 句 in enumerate(段們):
        前物 = []
        句首每 = None
        句主 = None
        前角 = None
        for 子 in _拆(句):
            子 = re.sub('(?i)^(?:and |then |if |so |but )+', '', 子.strip())
            if not 子:
                continue
            m = re.match("(?i)^(?:each|every) ([a-z][a-z'-]*(?: [a-z][a-z'-]*){0,2}?)\\b(?= (?:of|is|are|was|were|has|had|have|costs?|weighs?|holds?|contains?|gives?|takes?|makes?|needs?|uses?|sells?|will|can|would|requires?|produces?|lays?|yields?|earns?|pays?|charges?|eats?)\\b)", 子)
            if m:
                頭, _ = A87._片語(m.group(1).split(), 0)
                句首每 = 頭
            elif 句首每 and re.match('(?i)^(?:if )?(?:each|every)\\b', 子):
                句首每 = None
            try:
                qs = A87._讀子句(子, 前物, 句首每 if m or 句首每 else None)
            except A87._拒 as e:
                raise _拒(f'帳本：{e}')
            if not m:
                句首每 = None
            主 = _主詞(子)
            if 主 and 主[0] != '承':
                if 句主 is None:
                    句主 = 主
            else:
                主 = 句主 or 主
            角 = _角色(子, 求錢)
            if 角 is None and 前角 and (_主詞(子) in (None, ('數',))) and (not re.search('(?i)(?<!that )(?<!which )\\b(?:is|are|was|were|will|would|can|costs?)\\b', 子)):
                角 = 前角
            if 角:
                前角 = 角
            if not qs:
                去目 = re.sub('(?i)\\b(?:to|in order to) (?:' + _移詞 + ')\\b', ' ', 子)
                if re.search('(?i)\\b(?:' + _移詞 + ')\\b', 去目) and (not re.match('(?i)^(?:how|what)\\b', 子.strip())):
                    raise _拒(f'有移出動作沒寫數量（{子[:40]}）')
                if re.search('(?i)\\b(?:' + _存詞 + ') (?:some|a few|several|many|a lot of|lots of|an unknown|a number of|a bunch of)\\b', 子):
                    raise _拒(f'存量沒寫數（{子[:40]}）')
                continue
            for q in qs:
                q.append(句號)
                u = q[1]
                有母 = any((v < 0 for _, v in u))
                單時 = len(u) == 1 and next(iter(u))[0] in A87._時
                if 有母 and m:
                    q.append('率')
                elif 有母:
                    q.append(角 or '率')
                elif 角:
                    q.append(角)
                elif 單時:
                    q.append('率')
                else:
                    raise _拒(f'量 {q[2]} 的子句沒有認得的動詞（{子[:40]}）')
                q.append(主)
                量們.append(q)
    for q in 量們:
        主, 角 = (q[-1], q[-2])
        if 主 is None and 承主:
            q[-1] = 主 = ('代',)
        if 主 is None:
            if 角 == '率':
                continue
            raise _拒(f'量 {q[2]} 的子句讀不出主詞')
        if 主[0] in ('名', 'NP', '有') and 主體 is None and (角 != '率'):
            主體 = 主
    if 主體 is None and 段們:
        首主 = _主詞(段們[0])
        if 首主 and 首主[0] in ('名', 'NP'):
            主體 = 首主
    if 主體 is None and 量們 and all((q[-2] == '率' for q in 量們)):
        名們 = [w for t in 段們 for w in re.findall('\\b([A-Z][a-z]+)\\b', t) if w not in _非名]
        主體 = ('名', 名們[0]) if 名們 else ('有',)
    if 主體 is None:
        raise _拒('讀不出主體')
    for q in 量們:
        主, 角 = (q[-1], q[-2])
        if 角 == '率' or 主 is None or 主[0] in ('代', '數', '承'):
            continue
        if 主 == 主體:
            continue
        if 主體[0] in ('有', 'NP') and 角 == '移' and (主[0] in ('名', '代')):
            continue
        if 主[0] == '有' and 主體[0] == 'NP':
            continue
        raise _拒(f'量 {q[2]} 的主詞 {主} 不是主體 {主體}（消耗的可能是別人的）')
    return (量們, 主體)

def _角乘(a, b):
    if a == '率':
        return b
    if b == '率' or a == b:
        return a
    return None

def _對位(量們, 選們, 目標, 准減, 收角=('存',), 要減=True):
    全 = 量們 + [list(x) + [None, '率', None] for x in 選們]
    n, k = (len(量們), len(選們))
    if n + k > 9:
        raise _拒('量太多')
    表 = {}
    for i, x in enumerate(全):
        表[1 << i] = {(x[1], x[0], x[-2]): (x[2], False)}
    for mask in range(1, 1 << n + k):
        if mask in 表:
            continue
        結 = {}
        sub = mask - 1 & mask
        while sub:
            a, b = (sub, mask ^ sub)
            if 表.get(a) and 表.get(b):
                for (u1, v1, r1), (s1, d1) in 表[a].items():
                    for (u2, v2, r2), (s2, d2) in 表[b].items():
                        if a < b and u1 == u2 and (r1 == r2) and (r1 in ('存', '移')) and all((v >= 0 for _, v in u1)):
                            結.setdefault((u1, v1 + v2, r1), (f'({s1}+{s2})', d1 or d2))
                        if 准減 and u1 == u2 and (r1 == '存') and (r2 == '移') and all((v >= 0 for _, v in u1)):
                            結.setdefault((u1, v1 - v2, '存'), (f'({s1}−{s2})', True))
                        rr = _角乘(r1, r2)
                        if rr is None:
                            continue
                        if a < b and A87._可乘(u1, u2):
                            uu = A87._乘(u1, u2)
                            if A87._合理(uu):
                                if rr == '率' and all((v >= 0 for _, v in uu)):
                                    rr2 = '存'
                                else:
                                    rr2 = rr
                                結.setdefault((uu, v1 * v2, rr2), (f'{s1}×{s2}', d1 or d2))
                        if v2 and A87._可乘(u1, A87._乘(frozenset(), u2, -1)):
                            uu = A87._乘(u1, u2, -1)
                            if A87._合理(uu):
                                rr2 = '存' if rr == '率' and all((v >= 0 for _, v in uu)) else rr
                                結.setdefault((uu, v1 / v2, rr2), (f'{s1}÷({s2})', d1 or d2))
                        if len(結) > A87._上限:
                            raise _拒('組合太多')
            sub = sub - 1 & mask
        表[mask] = 結
    滿 = (1 << n) - 1
    答 = {}
    for r in range(k + 1):
        for 選 in itertools.combinations(range(k), r):
            mask = 滿 | sum((1 << n + j for j in 選))
            for (u, v, rr), (s, d) in 表.get(mask, {}).items():
                if rr in 收角 and (d or not 要減) and (u == 目標 or A87._正名(u) == A87._正名(目標)):
                    答.setdefault(-v if rr == '移' else v, []).append(s)
    return 答

def _切問(問):
    import 所求 as _求
    if _求.共用():
        return _求.拆條件(問, 式='八九')
    條, 主 = ([], 問)
    m = re.match("(?i)^(?:if|after|when) (.+), (?:then )?((?:how|what)\\b(?!'s)(?:(?!, (?:how|what)\\b).)*)$", 主) or re.match("(?i)^(?:if|after|when) (.+?),? (?:then )?((?:how|what)\\b(?!'s).*)$", 主)
    if m:
        條.append(m.group(1))
        主 = m.group(2)
    m = re.match('(?i)^(.*?\\b(?:how|what)\\b.*?)(?:,)? (?:if|after|when) (.+?)\\??$', 主)
    if m:
        條.append(m.group(2))
        主 = m.group(1)
    m = re.match('(?i)^(.+?), ((?:how|what)\\b.*)$', 主)
    if m and re.search('\\d', m.group(1)):
        條.append(m.group(1))
        主 = m.group(2)
    return (條, 主)

def _問主(主):
    m = re.search("(?i)\\b(?:does|did|do|will|would|can|could|should|is|are|was|were|has|have)\\s+(?:(?:mr|mrs|ms|dr)\\.? )?((?:the|his|her|their|its|my) [a-z]+|he|she|they|it|i|we|(?-i:[A-Z][a-z]+)(?:'s)?)\\b", 主)
    if not m:
        return None
    w = m.group(1)
    if w.lower() in _代:
        return ('代',)
    if w.endswith("'s") or re.match('(?i)^(?:his|her|their|its|my) ', w):
        return ('他',)
    if re.match('(?i)^the ', w):
        return ('NP', A87._單(w.split()[1]))
    if w in _非名:
        return None
    return ('名', w)

def 算剩(q, 詳=False):
    s = A87._正規(q)
    s = _them改寫(s)
    s = re.sub('(?i)\\bfor (\\$\\d+(?:\\.\\d+)?) (?:each|apiece)\\b', 'at \\1 each', s)
    s = re.sub('(?i)\\b(in|on|inside) (?:a|an) (?!(?:day|week|month|year|hour|minute|second|row)\\b)([a-z]+)\\b', '\\1 the \\2', s)
    if _擋.search(re.sub('(?i)\\bif\\b(?=[^.?!]*\\?)', '', s)):
        raise _拒(f"題中有本件不處理的詞（{(_擋.search(s).group(0) if _擋.search(s) else 'if')}）")
    句們 = A87._句(s)
    if len(句們) < 2:
        raise _拒('句數不足')
    問 = 句們[-1]
    if not 問.endswith('?'):
        raise _拒('最後一句不是問句')
    陳 = 句們[:-1]
    條, 主 = _切問(問)
    if not _剩問.search(主):
        raise _拒('問句沒有 left／remaining（不是剩下題；問原本多少不收）')
    if re.search('(?i)\\b(?:\\d+(?: [a-z]+){0,3} (?:left|remaining|remain)\\b|remaining [a-z]+ (?:is|are|was|were))', ' '.join(陳 + 條)):
        raise _拒('題身已有剩量（反推原本，本件不做）')
    if re.search('(?i)\\b(?:more|fewer|less|than|each|per|every|in all|total|altogether|after|before|change)\\b', 主):
        raise _拒('問句還有 more／each／total… 提示')
    主2 = _剩問.sub(' ', 主)
    主2 = re.sub('(?i)\\b(?:now|over|unused|uneaten|unsold|in (?:his|her|their|the) [a-z]+)\\b', ' ', 主2)
    主2 = re.sub('\\s+', ' ', 主2).strip()
    求 = A87._所求(主2)
    目標 = None
    if 求 and 求[0] is not None:
        目標, 吃, _ = 求
        if any((v < 0 for _, v in 目標)):
            raise _拒('所求帶分母')
    elif re.search('(?i)\\bhow much\\b', 主2):
        目標 = A87._U('dollar') if '$' in s else None
    餘 = 主2
    if 求 and 求[1]:
        for x in 求[1].split('|'):
            if x:
                餘 = 餘.replace(x, ' ', 1)
    if re.search('\\d', 餘):
        raise _拒('問句裡有數字')
    求錢 = 目標 == A87._U('dollar')
    量們, 主體 = _帳本(陳 + 條, 求錢, len(陳))
    if 目標 is None:
        存單 = {x[1] for x in 量們 if x[-2] == '存' and all((v > 0 for _, v in x[1]))}
        if len(存單) != 1:
            raise _拒('問句沒寫單位、存量單位不唯一')
        目標 = 存單.pop()
        求錢 = 目標 == A87._U('dollar')
        量們, 主體 = _帳本(陳 + 條, 求錢, len(陳))
    qs = _問主(主2)
    if qs and qs[0] in ('名', 'NP') and (qs != 主體) and (not (主體[0] == '有' and qs[0] == 'NP')):
        raise _拒(f'問句主詞 {qs} 不是主體 {主體}')
    if qs and qs[0] == '他':
        raise _拒("問句主詞是別人的所有格（his sister／Tom's）")
    if 主體[0] == '有' and qs and (qs[0] == '名'):
        raise _拒('主體是公共那堆、問句卻點名人')
    for t in 陳 + 條:
        for w in re.findall("\\b([A-Z][a-z]+)'s\\b", t):
            if 主體 != ('名', w):
                raise _拒(f"題中有 {w}'s（別人的那堆）")
    for 頭 in {k for x in 量們 for k, v in x[1] if v > 0 and k not in ('dollar', 'cent')}:
        修 = {a.lower() for a, b in re.findall('(?i)\\b([a-z]+) (?=([a-z]+)\\b)', ' '.join(陳 + 條 + [主])) if A87._單(b) == 頭} - A87._名停 - {'many', 'much', 'the', 'some', 'these', 'those', 'his', 'her', 'their', 'remaining', 'more', 'total', 'all'}
        if os.environ.get('讀英文三十三物名') not in ('0', 'false', 'False') and 修 & {w.lower() for w in 主.split()} and re.search(f'(?i)\\b\\d+ {re.escape(頭)}', ' '.join(陳 + 條)):
            修.add('（整堆）')
        if len(修) >= 2:
            raise _拒(f'{頭} 有修飾 {sorted(修)}（分堆，本件不分）')
    if not any((x[-2] == '移' for x in 量們)):
        raise _拒('沒有移出量（不是剩下題）')
    if len(量們) > 7:
        raise _拒('量太多')
    數總 = len(re.findall('(?<![\\w.])\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w.]*\\d)', ' '.join(陳 + 條)))
    n吃 = sum((2 if ' for ' in x[2] and re.search('\\d.* for .*\\d', x[2]) else 1 for x in 量們 if not x[2].startswith(('for a', 'in a'))))
    if n吃 != 數總:
        raise _拒(f'有數字沒讀成量（{數總} 個數、讀成 {n吃}）')
    有星期 = bool(re.search('(?i)\\b(?:mon|tues|wednes|thurs|fri|satur|sun)days?\\b|\\bweekdays?\\b|\\bweekends?\\b|\\bschool (?:week|day)s?\\b', s))
    選們 = A87._換算們(量們, 目標, 有星期)
    答 = _對位(量們, 選們, 目標, 准減=True)
    if 詳:
        print('所求：', A87._印(目標), '｜主體：', 主體, '｜條件：', 條)
        for x in 量們:
            print('  量：', x[2], '=', x[0], A87._印(x[1]), x[-2], x[-1])
        print('  可選換算：', [x[2] for x in 選們])
        for v, ss in 答.items():
            print('  路：', v, ss[:3])
    if not 答:
        raise _拒(f'湊不出 存−移 的 {A87._印(目標)}')
    if len(答) > 1:
        raise _拒(f'多條路徑值不同 {sorted((float(x) for x in 答))[:4]}')
    值, 式們 = next(iter(答.items()))
    if 值 < 0:
        raise _拒('答為負')
    錢時 = {'dollar', 'cent'} | A87._時 | A87._長度 | {'pound', 'ounce', 'gallon', 'cup', 'mile', 'liter', 'kilogram', 'gram'}
    if not {k for k, v in 目標 if v > 0} & 錢時 and 值.denominator != 1:
        raise _拒('物件數不是整數')
    if (值 * 100).denominator != 1:
        raise _拒('答不是兩位小數')
    return (值, f'剩下 {A87._印(目標)}（主體 {主體[-1]}）；{式們[0]} = {值}')
_原形 = {'found': 'find', 'finds': 'find', 'bought': 'buy', 'buys': 'buy', 'caught': 'catch', 'catches': 'catch', 'made': 'make', 'makes': 'make', 'picked': 'pick', 'picks': 'pick', 'collected': 'collect', 'collects': 'collect', 'got': 'get', 'gets': 'get', 'grew': 'grow', 'grows': 'grow', 'won': 'win', 'wins': 'win', 'baked': 'bake', 'bakes': 'bake', 'earned': 'earn', 'earns': 'earn', 'saved': 'save', 'saves': 'save', 'sold': 'sell', 'sells': 'sell', 'brought': 'bring', 'brings': 'bring', 'read': 'read', 'reads': 'read', 'wrote': 'write', 'writes': 'write', 'drew': 'draw', 'draws': 'draw', 'scored': 'score', 'scores': 'score', 'ran': 'run', 'runs': 'run', 'swam': 'swim', 'swims': 'swim', 'spent': 'spend', 'spends': 'spend', 'has': 'have', 'had': 'have', 'owns': 'own', 'owned': 'own', 'gathered': 'gather', 'gathers': 'gather', 'harvested': 'harvest', 'received': 'receive', 'receives': 'receive', 'sees': 'see', 'saw': 'see', 'ate': 'eat', 'eats': 'eat'}
_差問 = re.compile('(?i)^how (?:many|much) (?P<向>more|fewer|less) (?P<物>(?:[a-z]+ ){0,3}?)(?:(?:than (?P<物2>(?:[a-z]+ ){0,2}[a-z]+) )?(?:does|did|do|will|would|is|are|was|were|has|have|can|could) )(?P<主>(?:(?:mr|mrs|ms|dr)\\.? )?(?-i:[A-Z][a-z]+)|there)(?P<中>(?: [a-z]+){0,4}?)(?: than (?P<他>(?:(?:mr|mrs|ms|dr)\\.? )?(?-i:[A-Z][a-z]+)|(?:[a-z]+ ){0,2}[a-z]+)(?P<尾>(?: [a-z]+){0,3}))?\\??$')

def 算差(q, 詳=False):
    s = A87._正規(q)
    s = _them改寫(s)
    s = re.sub('(?i)\\bfor (\\$\\d+(?:\\.\\d+)?) (?:each|apiece)\\b', 'at \\1 each', s)
    句們 = A87._句(s)
    if len(句們) < 2:
        raise _拒('句數不足')
    問, 陳 = (句們[-1], 句們[:-1])
    m = _差問.match(問.strip())
    if not m:
        raise _拒('不是 how many more／fewer … than 問句')
    if _擋.search(' '.join(陳)):
        raise _拒(f"題身有本件不處理的詞（{_擋.search(' '.join(陳)).group(0)}）")
    if re.search('(?i)\\b(?:more|fewer|less)\\b', ' '.join(陳)):
        raise _拒('題身有 more／fewer（關係量或追加，本件不做）')
    物 = (m.group('物') or '').strip()
    物2 = (m.group('物2') or '').strip()
    A = m.group('主')
    B = (m.group('他') or '').strip()
    if m.group('尾') and m.group('尾').strip():
        raise _拒('than 後面還有字（than on Monday／than he did …）')
    if A.lower() == 'there':
        raise _拒('主詞是 there')
    if 物 in ('', 'money') and re.match('(?i)^how much', 問):
        目標 = A87._U('dollar')
    else:
        頭, _ = A87._片語(物.split(), 0) if 物 else (None, 0)
        if not 頭:
            raise _拒('問句讀不出物')
        目標 = A87._U(頭)
    兩物 = None
    if 物2:
        頭2, _ = A87._片語(物2.split(), 0)
        if not 頭2 or B:
            raise _拒('than 後的物讀不出')
        兩物 = (next(iter(目標))[0], 頭2)
    elif not B or not re.match('^(?:(?:Mr|Mrs|Ms|Dr)\\.? )?[A-Z][a-z]+$', B) or B in _非名:
        if B and A87._單(B.split()[-1]) not in ('', None):
            兩物 = (next(iter(目標))[0], A87._單(B.split()[-1]))
            B = ''
        else:
            raise _拒('than 後不是人名')
    A = A.split()[-1]
    B = B.split()[-1] if B else ''
    動w = (m.group('中') or '').split()
    問動 = _原形.get(動w[0].lower(), A87._幹(動w[0].lower())) if 動w else None
    if 問動 in ('have', 'has', 'hav', 'own', 'ow'):
        問動 = None
    量們 = []
    最近人 = None
    for 句號, 句 in enumerate(陳):
        前物 = []
        句首每 = None
        句主 = None
        前動 = None
        for 子 in _拆(句):
            子 = re.sub('(?i)^(?:and |then |so |but )+', '', 子.strip())
            if not 子:
                continue
            mm = re.match("(?i)^(?:each|every) ([a-z][a-z'-]*(?: [a-z][a-z'-]*){0,2}?)\\b(?= (?:of|is|are|was|were|has|had|have|costs?|weighs?|holds?|contains?|gives?|makes?|uses?|sells?|will|can|would|produces?|lays?|yields?|earns?|pays?|charges?)\\b)", 子)
            if mm:
                句首每, _ = A87._片語(mm.group(1).split(), 0)
            elif 句首每 and re.match('(?i)^(?:each|every)\\b', 子):
                句首每 = None
            try:
                qs = A87._讀子句(子, 前物, 句首每 if mm or 句首每 else None)
            except A87._拒 as e:
                raise _拒(f'帳本：{e}')
            if not mm:
                句首每 = None
            主 = _主詞(子)
            if 主 and 主[0] == '名':
                最近人 = 主[1]
            elif 主 and 主[0] == '代':
                主 = ('名', 最近人) if 最近人 else None
            if 主 and 主[0] != '承':
                句主 = 句主 or 主
            else:
                主 = 句主
            if not qs:
                continue
            if re.search('(?i)\\b(?:' + _移詞 + ')\\b', 子) and (not re.search('(?i)\\b(?:bought|buys?|purchased?|paid|pays?)\\b', 子)):
                raise _拒(f'子句有移出動詞（{子[:40]}），本件差值不做')
            有動 = re.search('(?i)\\b(?:' + _存詞 + '|bought|buys?|purchased?|paid|pays?)\\b', 子)
            if qs and (not 有動) and (not all((any((v < 0 for _, v in x[1])) for x in qs))) and (前動 is None):
                raise _拒(f'量的子句沒有 has／picked／bought… 動詞（{子[:40]}）')
            if 有動:
                前動 = 有動.group(0)
            if 問動 and qs and (not all((any((v < 0 for _, v in x[1])) for x in qs))):
                子動 = {_原形.get(w.lower(), A87._幹(w.lower())) for w in re.findall('[A-Za-z]+', 子)}
                if 問動 not in 子動:
                    raise _拒(f'問句動詞 {問動} 和子句動詞不同（{子[:40]}）')
            for x in qs:
                x.append(句號)
                有母 = any((v < 0 for _, v in x[1]))
                x.append(主)
                x.append(有母)
                量們.append(x)
    if not 量們 or len(量們) > 7:
        raise _拒('量數不合')
    for x in 量們:
        主, 有母 = (x[-2], x[-1])
        u = x[1]
        單 = next(iter(u))[0] if len(u) == 1 and next(iter(u))[1] == 1 else None
        if 有母 or 單 in A87._時:
            角 = '率'
        elif 兩物:
            if 主 is None or 主 != ('名', A):
                raise _拒(f'兩物比較但量 {x[2]} 的主詞不是 {A}')
            角 = '存' if 單 == 兩物[0] else '移' if 單 == 兩物[1] else None
            if 角 == '移':
                x[1] = 目標
        else:
            角 = '存' if 主 == ('名', A) else '移' if 主 == ('名', B) else None
        if 角 is None:
            if 有母 or 主 is None:
                raise _拒(f'量 {x[2]} 歸不到 {A} 或 {B}')
            raise _拒(f'量 {x[2]} 的主詞 {主} 不是 {A}／{B}')
        x[-1] = 角
        x[-2] = 主
    量們 = [[x[0], x[1], x[2], x[3], x[4], x[-1], x[-2]] for x in 量們]
    if m.group('向').lower() != 'more':
        for x in 量們:
            x[5] = {'存': '移', '移': '存'}.get(x[5], x[5])
    if not any((x[5] == '存' for x in 量們)) or not any((x[5] == '移' for x in 量們)):
        raise _拒('兩邊有一邊沒有量')
    數總 = len(re.findall('(?<![\\w.])\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w.]*\\d)', ' '.join(陳)))
    n吃 = sum((2 if ' for ' in x[2] and re.search('\\d.* for .*\\d', x[2]) else 1 for x in 量們 if not x[2].startswith(('for a', 'in a'))))
    if n吃 != 數總:
        raise _拒(f'有數字沒讀成量（{數總} 個數、讀成 {n吃}）')
    有星期 = bool(re.search('(?i)\\b(?:mon|tues|wednes|thurs|fri|satur|sun)days?\\b|\\bweekdays?\\b|\\bweekends?\\b', s))
    選們 = A87._換算們(量們, 目標, 有星期)
    答 = _對位(量們, 選們, 目標, 准減=True)
    if 詳:
        print('所求：', A87._印(目標), m.group('向'), A, 'vs', B or 兩物)
        for x in 量們:
            print('  量：', x[2], '=', x[0], A87._印(x[1]), x[5], x[6])
        for v, ss in 答.items():
            print('  路：', v, ss[:3])
    if not 答:
        raise _拒('湊不出差值')
    if len(答) > 1:
        raise _拒(f'多條路徑值不同 {sorted((float(x) for x in 答))[:4]}')
    值, 式們 = next(iter(答.items()))
    if 值 <= 0:
        raise _拒('差值不為正（問反了）')
    if (值 * 100).denominator != 1:
        raise _拒('答不是兩位小數')
    return (值, f"差值 {A87._印(目標)}（{m.group('向')}：{A} vs {B or 兩物[1]}）；{式們[0]} = {值}")
_分字 = {'half': Fraction(1, 2), 'third': Fraction(1, 3), 'quarter': Fraction(1, 4), 'fourth': Fraction(1, 4), 'fifth': Fraction(1, 5), 'sixth': Fraction(1, 6), 'eighth': Fraction(1, 8), 'tenth': Fraction(1, 10)}
_數字 = {**_數詞表.冠, **_數詞表.一到(4)}
_分 = '(?P<f>half|(?:a|an|one|two|three|four)[- ](?:third|quarter|fourth|fifth|sixth|eighth|tenth)s?|\\d+/\\d+(?:ths?|rds?|nds?)?|\\d+(?:\\.\\d+)?(?:%| percent))'
_分事 = re.compile('(?i)\\b(?P<v>' + _移詞 + '|invest(?:s|ed)?|put)\\b(?: away| out)?(?: only| exactly| just)? ' + _分 + '(?: (?:of )?(?P<r>' + _基.片語() + ')\\b)?|\\band (?P<f2>half|(?:a|an|one|two|three|four)[- ](?:third|quarter|fourth|fifth|sixth|eighth|tenth)s?|\\d+/\\d+|\\d+(?:\\.\\d+)?%) of (?P<r2>' + _基.片語(('現', '原')) + ')')

def _分值(f):
    f = f.lower()
    m = re.fullmatch('(\\d+)/(\\d+)(?:ths?|rds?|nds?)?', f)
    if m:
        return Fraction(int(m.group(1)), int(m.group(2)))
    m = re.fullmatch('(\\d+(?:\\.\\d+)?)(?:%| percent)', f)
    if m:
        return Fraction(m.group(1)) / 100
    if f == 'half':
        return Fraction(1, 2)
    m = re.fullmatch('(a|an|one|two|three|four)[- ]([a-z]+?)s?', f)
    if m and m.group(2) in _分字:
        return _數字[m.group(1)] * _分字[m.group(2)]
    raise _拒(f'分數讀不出 {f}')

def _段值(段文, 目標, 求錢, 主體, 首段, 承主):
    for t in A87._句(段文):
        for 子 in _拆(t):
            if not re.search('\\d', 子) and re.search('(?i)\\b(?:' + _移詞 + ')\\b', re.sub('(?i)\\bto (?:' + _移詞 + ')\\b', ' ', 子)):
                raise _拒(f'有移出動作沒寫數量（{子.strip()[:40]}）')
    句們 = [t for t in A87._句(段文) if re.search('\\d', t)]
    if not 句們:
        if 首段:
            raise _拒('分數之前沒有存量')
        return (Fraction(0), '0', 主體)
    量們, 主2 = _帳本(句們, 求錢, len(句們), 承主=承主)
    數總 = len(re.findall('(?<![\\w.])\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w.]*\\d)', ' '.join(句們)))
    n吃 = sum((2 if ' for ' in x[2] and re.search('\\d.* for .*\\d', x[2]) else 1 for x in 量們 if not x[2].startswith(('for a', 'in a'))))
    if n吃 != 數總:
        raise _拒(f'有數字沒讀成量（{數總} 個數、讀成 {n吃}）')
    選們 = A87._換算們(量們, 目標)
    答 = _對位(量們, 選們, 目標, 准減=True, 收角=('存',) if 首段 else ('存', '移'), 要減=False)
    if not 答:
        raise _拒(f'段湊不出 {A87._印(目標)}')
    if len(答) > 1:
        raise _拒(f'段多值 {sorted((float(x) for x in 答))[:4]}')
    v, ss = next(iter(答.items()))
    return (v, ss[0], 主體 or 主2)

def 算分(q, 詳=False):
    s = A87._正規(q)
    s = re.sub('(?i)\\bfor (\\$\\d+(?:\\.\\d+)?) (?:each|apiece)\\b', 'at \\1 each', s)
    s = re.sub('(?i)\\bone and a half\\b', '1.5', s)
    s = re.sub('(?i)\\b(\\d+) cents? each\\b', lambda m: f'${Fraction(int(m.group(1)), 100).__float__():g} each', s)
    句們 = A87._句(s)
    if len(句們) < 2:
        raise _拒('句數不足')
    問, 陳 = (句們[-1], 句們[:-1])
    if not 問.endswith('?'):
        raise _拒('最後一句不是問句')
    條, 主 = _切問(問)
    if not _剩問.search(主):
        raise _拒('問句沒有 left／remaining')
    if re.search('(?i)\\b(?:more|fewer|less|than|each|per|every|in all|total|altogether|percent|%|fraction)\\b', 主):
        raise _拒('問句還有 more／each／total／% 提示')
    身 = ' '.join(陳 + [c[0].upper() + c[1:] + '.' for c in 條])
    事們 = list(_分事.finditer(身))
    if not 事們:
        raise _拒('沒有分數移出')
    主2 = re.sub('\\s+', ' ', re.sub('(?i)\\b(?:now|over|in (?:his|her|their|the) [a-z]+)\\b', ' ', _剩問.sub(' ', 主))).strip()
    求 = A87._所求(主2)
    if 求 and 求[0] is not None:
        目標 = 求[0]
    elif re.search('(?i)\\bhow much\\b', 主2) and re.search('\\$|\\bdollars?\\b', s):
        目標 = A87._U('dollar')
    else:
        raise _拒('問句讀不出單位')
    if any((v < 0 for _, v in 目標)):
        raise _拒('所求帶分母')
    求錢 = 目標 == A87._U('dollar')
    段們, 前 = ([], 0)
    for e in 事們:
        段們.append(身[前:e.start()])
        前 = e.end()
    段們.append(身[前:])
    段們 = [段們[0]] + [re.sub('(?i)\\b(?:with|from|of|out of|using)? ?' + _基.片語(('現',)) + '\\b', ' ', 段) for 段 in 段們[1:]]
    for 段 in 段們:
        if _擋.search(段):
            raise _拒(f'段裡有本件不處理的詞（{_擋.search(段).group(0)}）')
    v, 說0, 主體 = _段值(段們[0], 目標, 求錢, None, True, None)
    起值 = v
    說們 = [說0]
    有絕對移 = bool(re.search('(?i)\\b(?:' + _移詞 + ')\\b', re.sub('(?i)\\bto (?:' + _移詞 + ')\\b', ' ', 段們[0])))
    for i, e in enumerate(事們):
        f = _分值(e.group('f') or e.group('f2'))
        if not 0 < f < 1:
            raise _拒('分數不在 0～1')
        r = (e.group('r') or e.group('r2') or '').lower()
        if e.group('f2'):
            前文 = 身[:e.start()]
            mv = list(re.finditer('(?i)\\b(?:' + _移詞 + '|invest(?:s|ed)?)\\b', 前文[max(0, 前文.rfind('.')):]))
            if not mv:
                raise _拒('and N of what is left 前面沒有移出動詞')
        類 = _基.判(r)
        當前 = 類 == '現'
        if not 當前 and 類 != '原' and (i > 0 or 有絕對移):
            raise _拒(f'第 {i + 1} 個分數「{e.group(0)}」沒寫 of what is left，基準不定（原本還是剩下）')
        if 類 == '整' and r not in ('that', 'it', 'them', 'those', 'these') and (not re.search('money|amount|total|savings|allowance|paycheck|salary|earnings', r)):
            頭 = A87._單(r.split()[-1])
            if 頭 not in {k for k, _ in 目標}:
                raise _拒(f'分數的基準 {r} 不是所求的物')
        句起 = max(身.rfind('. ', 0, e.start()), 身.rfind('? ', 0, e.start()), 身.rfind('! ', 0, e.start()))
        句頭 = 身[句起 + 2 if 句起 >= 0 else 0:e.start()]
        末 = re.split(',\\s*|\\s+and\\s+|\\s+then\\s+', 句頭.strip())[-1].strip()
        事主 = _主詞(末) if 末 else ('承',)
        if 事主 is None or 事主[0] == '承':
            事主 = _主詞(句頭) if 句頭.strip() and (not re.match('(?i)^(?:' + _移詞 + '|invest)', 句頭.strip())) else ('承',)
        if 事主 is None or 事主[0] in ('他', '有', '數') or (事主[0] in ('名', 'NP') and 事主 != 主體):
            if not (事主 and 事主[0] == '承'):
                raise _拒(f'分數事件的主詞 {事主} 不是主體 {主體}')
        w = (e.group('v') or mv[-1].group(0)).lower().split()[0]
        if w in _錢出 and (not 求錢) or (w in _物出 and 求錢):
            raise _拒('分數事件方向和所求不合（買物問物／賣物問錢）')
        if 類 == '原' and (i > 0 or 有絕對移):
            v = v - f * 起值
            說們.append(f'−{f}×起點({起值})')
        else:
            v = v * (1 - f)
            說們.append(f'×(1−{f})')
        d, 說d, _ = _段值(段們[i + 1], 目標, 求錢, 主體, False, 主體)
        if d:
            有絕對移 = 有絕對移 or d < 0
            v = v + d
            說們.append(f"{('+' if d > 0 else '')}{(說d if d > 0 else '−(' + 說d + ')')}")
    if 詳:
        print('所求：', A87._印(目標), '段：', 段們, '事：', [e.group(0) for e in 事們])
    if v < 0:
        raise _拒('答為負')
    錢時 = {'dollar', 'cent'} | A87._時 | A87._長度 | {'pound', 'ounce', 'gallon', 'cup', 'mile', 'liter', 'kilogram', 'gram', 'mb', 'gb'}
    if not {k for k, x in 目標 if x > 0} & 錢時 and v.denominator != 1:
        raise _拒('物件數不是整數')
    if (v * 100).denominator != 1:
        raise _拒('答不是兩位小數')
    return (v, f"分數移出 {A87._印(目標)}；{' '.join(說們)} = {v}")

def 算(q, 詳=False):
    if _子('分') and _分事.search(q or '') and (not re.search('(?i)\\bhow (?:many|much) (?:more|fewer|less)\\b', q or '')):
        return 算分(q, 詳)
    句們 = 題文正規.切句((q or '').strip(), '舊')
    if 句們 and _差問.match(句們[-1].strip()):
        if _子('差'):
            return 算差(q, 詳)
        raise _拒('差值零件關')
    if _子('剩'):
        return 算剩(q, 詳)
    raise _拒('零件全關')

def 適用(題文):
    try:
        句們 = 題文正規.切句((題文 or '').strip(), '舊')
        if len(句們) < 2:
            return False
        if re.search('(?i)\\bhow (?:many|much) (?:more|fewer|less)\\b.*\\bthan\\b', 句們[-1]):
            return True
        if not _剩問.search(句們[-1]):
            return False
        return bool(re.search('(?i)\\b(?:' + _移詞 + ')\\b', ' '.join(句們[:-1])))
    except Exception:
        return False

def 解(q):
    if 中 or not 開() or (not 適用(q)):
        return None
    try:
        值, 說 = 算(q)
    except (_拒, A87._拒):
        return None
    except Exception:
        return None
    v = int(值) if 值.denominator == 1 else float(值)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f'（A1八九 減法邊：{說}）', f'答：{v}']}
拒因 = A87.拒因法(算, (_拒, A87._拒))
if __name__ == '__main__':
    for q in sys.argv[1:]:
        if not q.startswith('--'):
            try:
                print(算(q, 詳=True))
            except (_拒, A87._拒) as e:
                print('拒：', e)
