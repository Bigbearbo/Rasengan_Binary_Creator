# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import 英文讀解_A1八七 as z87
import 英文讀解_A1八九 as z89
_拒 = z89._拒
_非名 = set('He She They It We I You The A An This That These Those There Then If When After Before Each Every His Her Their Its\nIn On At For But And So How What Which Who Of To By With From As Also Only Some All Both Last Next First Second Third Later Finally\nMr Mrs Ms Dr Monday Tuesday Wednesday Thursday Friday Saturday Sunday January February March April May June July August September\nOctober November December At During While'.split())

def 開():
    return os.environ.get('A1百三', '1') not in ('0', '', 'false', 'False') and '--不要A1百三' not in sys.argv

def 投入集合開():
    return os.environ.get('投入集合', '1') not in ('0', 'false', 'False')
_投入率 = re.compile('(?i)^(?:he|she|they|it|[A-Z][a-z]+|the [a-z]+)\\s+(?P<v>[a-z]+)\\s+(?:exactly\\s+)?(?P<k>\\d+(?:\\.\\d+)?)\\s+(?P<y>[a-z]+)\\s+(?:with|from|in|on|into|for|using)\\s+(?:each|every)\\s+(?:of\\s+the\\s+)?(?:remaining|leftover)\\s+(?P<x>[a-z]+)$')

def 留原處開():
    return os.environ.get('借用留原處', '1') not in ('0', 'false', 'False')
_留原處 = re.compile('(?i)\\b(?:borrows?|borrowed|borrowing)\\b[^.;?]*?\\b(?:but|yet|and)\\s+(?:then\\s+)?(?:leaves?|left|keeps?|kept)\\s+(?:them|it|those|these|the [a-z]+)\\s+(?:in|at|on|inside)\\b')
_NUM = '\\d+(?:\\.\\d+)?'
_FR = '(?:(?P<pc>' + _NUM + ')(?:%| percent)|(?P<fa>\\d+)/(?P<fb>\\d+)|(?P<h>half|one-half)|(?P<wa>a|an|one|two|three|four|five|six|seven|eight|nine)[- ](?P<wb>halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)|(?P<n>\\d+))'
_除 = re.compile("(?i)\\b(?:eaten|eat|eats|ate|die|dies|died|dead|fly away|flies away|flew away|stolen|steal|steals|stole|give away|gives away|gave away|given away|give|gives|gave|given|sell|sells|sold|spend|spends|spent|lose|loses|lost|break|breaks|broke|broken|rot|rots|rotted|rotten|destroyed|killed|wilt|wilted|removed|remove|removes|throw away|throws away|threw away|thrown away|thrown out|damaged|used up|use|uses|used|discard|discards|discarded|run away|ran away|runs away|escaped|escape|escapes|leave|leaves|left the|donate|donates|donated|never grew|never grow|did not grow|didn't grow|don't grow|do not grow|failed|fail|fails|melted|popped|burst|strangled|picked off|washed away|blown away|blow away|blows away|blew away|caught|catch|catches|carried off|taken|take|takes|took)\\b")
_留 = re.compile('(?i)\\b(?:sprout|sprouts|sprouted|grow|grows|grew|survive|survives|survived|hatch|hatches|hatched|germinate|germinates|germinated|bloom|blooms|bloomed|keep|keeps|kept)\\b')
_否 = re.compile("(?i)\\b(?:never|not|n't|no)\\b")
_擋 = re.compile('(?i)\\b(?:more|less|fewer|another|twice|thrice|double|triple|times|than|each|per|every|average|extra|additional|as many|as much|same|again|buy|buys|bought|add|adds|added|find|finds|found|receive|receives|received|gain|gains|gained|returns?|returned|back|instead)\\b|\\$')
_剩詞 = '(?:remaining|remainder|rest|leftover|left|uneaten|surviving)'
_問 = re.compile('(?i)^how many (?P<名>(?:[a-z]+ ){0,3}?[a-z]+)\\b(?P<謂>.*)\\?$')
_問剩 = re.compile('(?i)\\b(?:left|remain|remains|remaining|survive|survives|end up with|ends up with|still)\\b')
_時數 = '(?:nights?|days?|weeks?|months?|years?|hours?|minutes?|rounds?|times?)'
from 英文讀解_A1百二 import _分值

def _名(w):
    return z87._單((w or '').lower())

def _起點(句):
    數們 = list(re.finditer('(?<![\\w./])' + _NUM + '(?![\\w./%])', 句))
    if len(數們) != 1 or re.search('%|\\bpercent\\b|\\d+/\\d+|\\$', 句):
        raise _拒('起點句要剛好一個數')
    m = 數們[0]
    後 = re.match("\\s+([a-zA-Z][a-zA-Z'-]*(?:\\s+[a-z][a-z'-]*){0,2})", 句[m.end():])
    if not 後:
        raise _拒('起點的數後面沒有名詞')
    字 = []
    for w in 後.group(1).split():
        if w.lower() in z87._名停 or w.lower() in ('of', 'in', 'on', 'at', 'to', 'for', 'from', 'with', 'that', 'which', 'each', 'every', 'per', 'and'):
            break
        字.append(w)
    if not 字:
        raise _拒('起點的數後面沒有名詞')
    頭 = _名(字[-1])
    if 頭 in z87._名停 or 頭 in ('more', 'of', 'times', 'each', 'per', 'and'):
        raise _拒('起點的數後面沒有名詞')
    return (Fraction(m.group(0)), 頭, m.group(0))

def _子句們(s):
    out = []
    for p in re.split('\\s*(?:,\\s*and\\s+|;\\s*|,\\s*then\\s+|\\s+and\\s+(?=(?:then\\s+)?(?:on\\s+the\\s+\\w+\\s+\\w+\\s*,?\\s*)?(?:[A-Z][a-z]+\\s+[a-z]+|[Hh]e\\s|[Ss]he\\s|[Tt]hey\\s|\\d|[Hh]alf\\b|a\\s+(?:third|quarter|fourth|fifth)\\b)))', s):
        p = p.strip(' ,.')
        if p:
            out.append(p)
    return out

def 算(q, 詳=False):
    s = z87._正規(q)
    句們 = z87._句(s)
    if len(句們) < 2:
        raise _拒('句太少')
    問 = 句們[-1]
    事件文 = 句們[1:-1]
    mi = re.match('(?i)^(?:if|after|when)\\s+(.*?),\\s*(how many\\b.*)$', 問)
    if mi:
        事件文 = 事件文 + [mi.group(1)]
        問 = mi.group(2)[0].upper() + mi.group(2)[1:]
    率 = None
    if 投入集合開() and 事件文:
        mr = _投入率.match(事件文[-1].strip().rstrip('.'))
        if mr:
            率 = mr
            事件文 = 事件文[:-1]
    mq = _問.match(問)
    if 率 is not None:
        if not mq or _問剩.search(問) or _名(mq.group('名').split()[-1]) != _名(率.group('y')):
            raise _拒('投入集合：問句要問每件量的物（不是剩幾件）')
        if any((re.search('(?i)\\b(?:after|later)\\b', 句) for 句 in 事件文)):
            raise _拒('投入集合：除去事件可能在投入之後')
    elif not mq or not _問剩.search(問):
        raise _拒('問句不是 How many … left／remain')
    起值, 起頭, 起字 = _起點(句們[0])
    mp = re.match('^([A-Z][a-z]+)\\b', 句們[0])
    主人 = mp.group(1) if mp and mp.group(1) not in _非名 else None
    曾剩 = False
    用 = 1
    剩 = 起值
    頭們 = {起頭}
    事件數 = 0
    過程 = [f'起點 {起字} {起頭}']
    for 句 in 事件文:
        上向 = None
        for c in _子句們(句):
            c0 = re.sub('(?i)^(?:on|during|in|by)\\s+the\\s+[a-z]+\\s+(?:night|day|week|month|year|morning|evening)\\s*,?\\s*', '', c)
            c0 = re.sub('(?i)^(?:then|after that|later|finally|next)\\s*,?\\s*', '', c0)
            if 留原處開() and _留原處.search(c0):
                raise _拒(f'借用但物留原處（屬於改變、位置沒變）：{c0}')
            數們 = list(re.finditer('(?<![\\w./])(?:' + _NUM + '(?:%| percent)?|\\d+/\\d+)(?![\\w./])', c0))
            分們 = list(re.finditer('(?i)\\b(?:half|one-half|(?:a|an|one|two|three|four|five|six|seven|eight|nine)[- ](?:halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?))\\b', c0))
            if not 數們 and (not 分們):
                if re.search('\\d', c0):
                    raise _拒('子句的數讀不出')
                if _擋.search(c0) and re.search('(?i)\\b(?:as many|as much|twice|thrice|double|triple|times|more|less|fewer|again|same|another)\\b', c0):
                    raise _拒(f'沒數的子句帶關係詞：{c0}')
                if (_除.search(c0) or _留.search(c0)) and 事件數 > 0 and re.search('(?i)\\b(?:them|all|the rest|remaining|remainder|left|those|these|everything|' + '|'.join(map(re.escape, 頭們)) + ')', c0):
                    raise _拒(f'沒數的子句也在動帳：{c0}')
                continue
            if len(數們) + len(分們) != 1:
                raise _拒(f'子句不只一個量：{c0}')
            if _擋.search(c0):
                raise _拒(f'子句有本件不收的詞：{c0}')
            m = re.search('(?i)(?<![\\w./])' + _FR + '(?![\\w/])', c0)
            if not m:
                raise _拒('子句的量讀不出')
            f, 是個數 = _分值(m)
            後 = c0[m.end():].strip()
            前 = c0[:m.start()].strip()
            基 = 剩
            指 = None
            mo = re.match("(?i)^of\\s+(?:(them|these|those|it|what's left|what is left|what remains|what was left)|the\\s+(starting|original|initial)\\s+(?:number|amount|total)(?:\\s+of\\s+[a-z]+)?|the\\s+((?:[a-z]+\\s+){0,3}?)([a-z]+))\\b(?P<謂>.*)$", 後)
            if mo:
                if mo.group(1):
                    指 = '回'
                elif mo.group(2):
                    指, 基 = ('起', 起值)
                else:
                    修, 名 = (mo.group(3) or '', _名(mo.group(4)))
                    if re.search('(?i)\\b' + _剩詞 + '\\b', 修 + ' ' + mo.group(4)) or mo.group(4).lower() in ('remainder', 'rest', 'leftover'):
                        指 = '回'
                    elif re.fullmatch('(?i)number of\\s+(?:[a-z]+\\s+)?', 修 or '') and re.search('(?i)\\b(?:uneaten|remaining|surviving|left)\\b', 修):
                        指 = '回'
                    elif 名 == 起頭 and 事件數 == 0:
                        指 = '回'
                    elif 名 in 頭們 and 名 != 起頭:
                        指 = '回'
                    elif 名 == 起頭:
                        raise _拒('the X 在事件之後，不知道指起點還是剩下')
                    elif 事件數 > 0 and 名 not in 頭們:
                        頭們.add(名)
                        指 = '回'
                    else:
                        raise _拒(f'the {名} 對不到帳')
                謂 = mo.group('謂')
            else:
                mr = re.match('(?i)^(?:of\\s+)?the\\s+' + _剩詞 + '\\b(?P<謂>.*)$', 後)
                if mr:
                    指, 謂 = ('回', mr.group('謂'))
                elif not 是個數 and 事件數 > 0 and 曾剩 and re.match('(?i)^(?:are|were|is|was|get|got|gets)\\s+[a-z]+', 後) and (not 前):
                    指, 謂 = ('回', 後)
                elif 是個數:
                    mn = re.match("(?i)^((?:[a-z][a-z'-]*\\s+){0,2}?)([a-z][a-z'-]*)\\b(?P<謂>.*)$", 後)
                    if not mn:
                        raise _拒('個數後面沒有名詞')
                    名 = _名(mn.group(2))
                    if 名 not in 頭們 and 投入集合開():
                        mn3 = next((x for k in (1, 2) for x in [re.match("(?i)^((?:[a-z][a-z'-]*\\s+){%d})([a-z][a-z'-]*)\\b(?P<謂>.*)$" % k, 後)] if x and _名(x.group(2)) in 頭們), None)
                        if mn3 and (not any((_名(w) in 頭們 for w in mn3.group(1).split()))):
                            mn, 名 = (mn3, _名(mn3.group(2)))
                        elif len(頭們) == 1 and (not 前) and re.match('(?i)^(?:are|were|is|was|get|got|gets)\\s+[a-z]+', 後):
                            mn, 名 = (None, next(iter(頭們)))
                    if 名 not in 頭們:
                        raise _拒(f'個數的名詞 {名} 對不到帳')
                    指, 謂 = ('回', 前 + ' ' + (mn.group('謂') if mn else 後))
                else:
                    raise _拒(f'分數後面讀不出所指：{c0}')
            if 是個數 and 前 and (not re.search('(?i)\\b(?:he|she|they|it|[A-Z][a-z]+)\\b', 前)):
                pass
            ms = re.match('^(?:(?:[Hh]is|[Hh]er|[Tt]heir)\\s+(?:[a-z]+\\s+)?(?:friend|sister|brother|mom|mother|dad|father|cousin|neighbor|son|daughter|aunt|uncle|wife|husband|classmate|teacher|grandma|grandpa)s?\\b|([A-Z][a-z]+)\\b)', c0)
            if 主人 and ms and (ms.group(1) is None or (ms.group(1) != 主人 and ms.group(1) not in _非名)) and (not re.search('(?i)\\b(?:take|takes|took|taken|takes away|took away|steal|steals|stole|stolen|remove|removes|removed|eat|eats|ate|eaten)\\b', c0)):
                raise _拒(f'事件主詞不是起點的主人：{c0}')
            全 = 前 + ' ' + 謂
            if re.search('(?i)\\b(?:' + _剩詞 + "|what's left|what is left|what remains|what was left)\\b", c0):
                曾剩 = True
            除 = bool(_除.search(全)) or bool(_否.search(全) and _留.search(全))
            留 = bool(_留.search(全)) and (not 除)
            if not (除 or 留) and 上向 is not None and (not re.search('(?i)\\b(?:are|were|is|was|get|gets|got|be)\\b', 全)):
                除, 留 = 上向
            if not (除 or 留):
                raise _拒(f'子句動詞看不出是除去還是留下：{c0}')
            上向 = (除, 留)
            量 = f if 是個數 else f * 基
            if 量.denominator != 1:
                raise _拒('算出非整數')
            if 量 > 剩 or 量 <= 0:
                raise _拒('除去比剩下多')
            用 += 1
            事件數 += 1
            if 除:
                剩 = 剩 - 量
                過程.append(f"{m.group(0)}（{('起點' if 指 == '起' else '目前剩')} {基}）＝{量} 除去 → 剩 {剩}")
            else:
                剩 = 量
                過程.append(f"{m.group(0)}（{('起點' if 指 == '起' else '目前剩')} {基}）＝{量} 留下 → 剩 {剩}")
    if 事件數 == 0:
        raise _拒('沒有事件')
    身 = ' '.join(句們[:-1]) + (' ' + mi.group(1) if mi else '')
    全數 = len(re.findall('(?<![\\w./])(?:' + _NUM + '(?:%| percent)?|\\d+/\\d+)(?![\\w./])', 身)) + len(re.findall('(?i)\\b(?:half|one-half|(?:a|an|one|two|three|four|five|six|seven|eight|nine)[- ](?:halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?))\\b', 身))
    if 率 is not None:
        if _名(率.group('x')) not in 頭們:
            raise _拒(f"投入集合：each remaining {率.group('x')} 對不到帳")
        用 += 1
    if 全數 != 用:
        raise _拒(f'有數沒用到（{全數} 個數、用 {用}）')
    問數 = re.findall('(?<![\\w./])' + _NUM + '(?:\\s+[a-z]+)?', 問)
    if any((not re.search('\\b' + _時數 + '$', x) for x in 問數)):
        raise _拒('問句帶數')
    if 率 is not None:
        k = Fraction(率.group('k'))
        if 剩.denominator != 1 or 剩 < 0:
            raise _拒('投入集合：投入的件數不是非負整數')
        v = 剩 * k
        說 = '剩餘鏈：' + '；'.join(過程) + f"｜投入（剩下那批）{剩} {率.group('x')}｜每件 {率.group('k')} {率.group('y')}｜所求＝{剩}×{率.group('k')}＝{v}"
        if 詳:
            print(說)
        return (v, 說, '剩餘鏈', s)
    問名 = _名(mq.group('名').split()[-1])
    if 問名 not in 頭們 and (not re.search('(?i)\\b' + re.escape(mq.group('名').split()[-1][:-1] if mq.group('名').endswith('s') else mq.group('名').split()[-1]), ' '.join(句們[:-1]))):
        raise _拒(f'問句名詞 {問名} 題中沒有')
    if 剩.denominator != 1 or 剩 <= 0:
        raise _拒('答不是正整數')
    說 = '剩餘鏈：' + '；'.join(過程) + f'｜所求＝{剩}'
    if 詳:
        print(說)
    return (剩, 說, '剩餘鏈', s)

def 解(q):
    if not 開():
        return None
    try:
        v, 說, _, _ = 算(q)
    except Exception:
        return None
    v = int(v)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f'（A1百三 {說}）', f'答：{v}']}
拒因 = z87.拒因法(算, _拒)
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if not a.startswith('--'):
            try:
                print(算(a, 詳=True)[:2])
            except _拒 as e:
                print('拒：', e)
