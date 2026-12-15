# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction
import 英文樣板_A1三十一 as _A31
import 規則語言 as _R
_NUM = _A31._NUM
_數字 = _A31._數字
_K = _A31._K
_值 = _A31._值
_k = _A31._k
_句們 = _A31._句們
_數們 = _A31._數們
_單數 = _A31._單數
_ok = _A31._ok

def _全數(s):
    return re.findall(f'(?i)(?<![\\w./])(?:\\d+/\\d+|{_數字})(?![\\w/])', s)

def _開(x):
    return '--不要A1三十二樣板' not in sys.argv and f'--不要A1三十二{x}' not in sys.argv
_順序標記 = '\\b(?:had (?:been |already )?[a-z]+(?:ed|en|t)|before|after|now|earlier|previously|originally|at first|initially|beforehand|first|then|later)\\b'

def _原形(w):
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '語形')
    if p not in sys.path:
        sys.path.insert(0, p)
    import 還原
    r = 還原.還原(w)
    return r[0]['原形'] if r else w.lower()
_起動 = '(?:is|was|are|were|has|had|have|brought|brings|starts? with|started with|weighs|weighed|measures|measured|saved|saves|earned|earns|received|receives|got|gets|collected|collects|bought|buys|owns|owned|is given|was given|stands?|stood)'
_減動 = '(?:spent|spends|spend|gave|gives|give|gave away|gives away|used|uses|use|lost|loses|lose|ate|eats|eat|sold|sells|sell|donated|donates|paid|pays|pay|threw away|throws away|cut off|cuts off|removed|removes|drank|drinks|took|takes|withdrew|withdraws|shared|shares|put|puts)'
_增動 = '(?:got|gets|received|receives|earned|earns|found|finds|added|adds|bought|buys|saved|saves|won|wins|gained|gains|collected|collects|picked|picks|grew|grows|deposited|deposits|made|makes)'
_長詞 = {'shorter': -1, 'less': -1, 'smaller': -1, 'lighter': -1, 'lower': -1, 'cheaper': -1, 'fewer': -1, 'longer': 1, 'more': 1, 'bigger': 1, 'larger': 1, 'heavier': 1, 'higher': 1, 'taller': 1}
_倍變 = {'doubled': 2, 'doubles': 2, 'tripled': 3, 'triples': 3, 'quadrupled': 4, 'halved': Fraction(1, 2), 'halves': Fraction(1, 2)}

def _事件(子, x):
    子 = 子.strip().rstrip('.').strip()
    子 = re.sub('^(?:and |then |so |but )', '', 子, flags=re.I)
    子 = re.sub('^(?:(?:he|she|they|it|[A-Z][a-z]+)(?: also)? )', '', 子)
    m = re.search(f"(?i)\\b(?:cut|trimmed|shrank|shrunk|reduced|decreased|increased|grew|raised|left|leaving|making|made|became|becomes|got|was|is)\\b.*?\\b(?P<p>{_NUM})% (?P<d>{'|'.join(_長詞)})$", 子)
    if m and len(_數們(子)) == 1:
        p = _值(m.group('p')) / 100
        k = 1 + _長詞[m.group('d').lower()] * p
        return (x * k, 1, f"×(1{('+' if k > 1 else '−')}{p})", k < 1)
    m = re.search('(?i)\\b(?P<w>doubled|doubles|tripled|triples|quadrupled|halved|halves)\\b', 子) or re.search('(?i)\\b(?:cut|split|broke|broken) (?:it |them )?in(?:to)? (?P<h>half|halves)\\b', 子)
    if m and (not _數們(子)):
        k = _倍變[m.group('w').lower()] if m.groupdict().get('w') else Fraction(1, 2)
        return (x * k, 0, f'×{k}', k < 1)
    m = re.search(f'(?i)\\b{_減動}\\b (?P<k>{_K}|{_NUM}%) of (?:it|them|that|this|the (?:money|rest|remaining(?: [a-z]+)?|amount|remainder)|(?:his|her|their) (?:money|savings|allowance|[a-z]+)|what (?:was |is )?left)\\b', 子)
    if m:
        kk = m.group('k')
        k = _值(kk[:-1]) / 100 if kk.endswith('%') else _k(kk)
        if k is None:
            return None
        用 = len(_數們(子))
        if 用 != (1 if re.match('\\d', kk) or kk.endswith('%') or re.search('\\d|(?:two|three|four|five|six|seven|eight|nine|ten) times', kk) else 0):
            return None
        return (x - k * x, 用, f'−{k}×現況', True)
    m = re.search(f'(?i)\\b(?P<v>{_減動}|{_增動})\\b (?:another |an additional |a further |an extra |a total of )?\\$?(?P<n>{_NUM})\\b', 子)
    if m and len(_數們(子)) == 1:
        v = m.group('v').lower()
        n = _值(m.group('n'))
        減 = re.fullmatch(_減動, v) is not None
        增 = re.fullmatch(_增動, v) is not None
        if 減 == 增:
            return None
        return (x - n if 減 else x + n, 1, f"{('−' if 減 else '＋')}{n}", 減)
    return None

def _容器問(s, 問, x0=None):
    mc = re.search('(?i)\\b(?:in|inside) (?:the|that|this|his|her|their|its) ([a-z]+)\\b', 問)
    if not mc:
        return None
    器 = _單數(mc.group(1).lower())
    器RX = f'(?:{re.escape(器)}|{re.escape(mc.group(1).lower())})'
    if re.search(f'(?i)\\b{器RX}\\b', s[0]) or not any((re.search(f'(?i)\\b{器RX}\\b', st) for st in s[1:-1])):
        return None
    mq = re.match('(?i)how many ([a-z]+)', 問)
    問物 = _單數(mq.group(1).lower()) if mq else ''
    v = None
    步 = []
    for st in s[1:-1]:
        for 子 in re.split(',? and (?:then )?|, then |, ', st.rstrip('.')):
            子 = 子.strip()
            if not 子:
                continue
            m入 = re.search(f'(?i)\\b(?:puts?|placed|places|drops?|dropped|adds?|added)\\s+(?P<n>{_NUM})(?: more)?(?: (?P<w>[a-z]+))? (?:into|in|inside) (?P<e>an empty |the empty |a |an |the |that |her |his |their |its )?{器RX}\\b', 子)
            m出 = re.search(f'(?i)\\b(?:takes?|took|removes?|removed|pulls?|pulled)\\s+(?:out )?(?P<n>{_NUM})(?: (?P<w>[a-z]+))?(?: out)? (?:of|from) (?:the|that|her|his|their|its) {器RX}\\b', 子)
            if m入 or m出:
                m = m入 or m出
                if m.group('w') and 問物 and (_單數(m.group('w').lower()) != 問物):
                    return {}
                if v is None:
                    if not (m入 and m入.group('e') and ('empty' in m入.group('e').lower())):
                        return {}
                    v = Fraction(0)
                n = _值(m.group('n'))
                v = v + n if m入 else v - n
                步.append(f"{器}：{('＋' if m入 else '−')}{n}（{子}）")
                continue
            if re.search(f'(?i)\\b{器RX}\\b', 子):
                return {}
            if v is not None and re.search('(?i)\\b(?:takes?|took|removes?|removed|pulls?|pulled) (?:out )?\\d', 子):
                return {}
    if v is None or v < 0 or (x0 is not None and v > x0):
        return {}
    起行 = [f'核對：x0＝{x0}（{s[0]}）是起點那人自己的帳，{器} 帳不變、不入帳；只核對放入量 {v} ≤ {x0}'] if x0 is not None else []
    return _ok(v, f'短句：問句問 {器} 裡的量；{器} 不是起點那句的帳主，是放入的目的地（起點 empty＝0）', *步, *起行, f'所求解析：{器} 的帳＝{v}')

def 時序帳(q):
    if not _開('時序帳'):
        return None
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith('?'):
        return None
    問 = s[-1]
    if '--不要A1三十八樣板' not in sys.argv and re.search('(?i)\\b(?:subtracted|added|multiplied|divided|taken away)\\?$', 問) and (not re.search('(?i)\\b(?:now|left|in all|altogether)\\b', 問)):
        return None
    if '--不要A1四十一時序帳收窄' not in sys.argv and (re.search('(?i)\\bhow many more\\b.*\\bthan\\b', 問) or re.search('(?i)\\bsome (?:more|other)\\b|\\ba total of\\b', q)):
        return None
    查順 = q
    if __import__('os').environ.get('A1六十二') != '0':
        查順 = ' '.join(s[:-1]) + ' ' + re.sub('(?i)\\b(?:initially|originally|at first)\\b', ' ', 問)
    if re.search(_順序標記, 查順, flags=re.I):
        return None
    if __import__('os').environ.get('時序帳倍數讓位', '1') != '0' and re.search('(?i)\\b(?:twice|half|(?:two|three|four|five|six|seven|eight|nine|ten|\\d+) times) as (?:many|much)\\b', ' '.join(s[:-1])):
        return None
    if __import__('os').environ.get('時序帳分數讓位', '1') != '0' and re.search('(?i)\\d+\\s*/\\s*\\d+|\\d+(?:\\.\\d+)?\\s*%|\\bpercent\\b|\\b(?:half|third|thirds|fourth|fourths|quarter|quarters|fifth|fifths)\\b', ' '.join(s[:-1])):
        return None
    m0 = re.match(f'^(?P<subj>(?:A|An|The|His|Her|Their)? ?[A-Za-z][a-z]+(?: [a-z]+)?|[A-Z][a-z]+) {_起動} (?P<d>\\$)?(?P<n>{_NUM})(?: (?P<u>[a-z]+))?(?: (?:long|tall|high|wide|deep|heavy|worth of [a-z ]+|in (?:the bank|savings|[a-z ]+)))?(?: (?:to|at|in|for) the [a-z ]+)?\\.?$', s[0])
    if not m0 or len(_數們(s[0])) != 1:
        return None
    x0 = _值(m0.group('n'))
    x = x0
    步 = [f"x0＝{x0}{m0.group('u') or ('$' if m0.group('d') else '')}（{s[0]}）"]
    用數 = 1
    減和 = Fraction(0)
    事件數 = 0
    前動 = None
    起錢 = bool(m0.group('d'))
    起單 = _單數(m0.group('u') or '')
    主名 = m0.group('subj').split()[-1]
    if __import__('os').environ.get('A1六十二') != '0':
        mr = re.match('(?i)how many ([a-z]+ )?(?:did|does|will) ([A-Z][a-z]+) (?:receive|get|got)\\??$', 問)
        if mr and mr.group(2) != 主名 and (not re.search('(?i)\\b(?:have|has|had|now|left|in all|total|altogether)\\b', 問)):
            收 = mr.group(2)
            給 = [m for st in s[1:-1] for m in re.finditer(f'(?i)\\b(?:she|he|they|{主名}) (?:gives|gave|sends|sent|hands|handed|donates|donated|lends|lent) ({_NUM}) ([a-z]+ )?to {收}\\b', st)]
            提 = sum((len(re.findall(f'\\b{收}\\b', st)) for st in s[:-1]))
            if len(給) == 1 and 提 == 1:
                物 = (mr.group(1) or '').strip()
                給物 = (給[0].group(2) or '').strip()
                if 物 and 給物 and (_單數(物) != _單數(給物)):
                    return None
                n = _值(給[0].group(1))
                return _ok(n, f'短句：{主名} 給 {收} {n}（{給[0].group(0)}）', f'所求解析：問 {收} 收到 ＝ 事件量 {n}')
    if any((w != 主名 and w not in ('How', 'What', 'In', 'If') for w in re.findall('\\b[A-Z][a-z]+\\b', 問))):
        return None
    if __import__('os').environ.get('A1六十一') != '0':
        mq主 = re.search('(?i)\\b(?:did|does|do|will|would|can|could|should|has|have|had|is|was|were|are)\\s+((?:the|his|her|their|my|your|a|an)\\s+[a-z]+|[a-z]+)\\b', 問)
        if mq主:
            主詞 = mq主.group(1)
            if re.match('(?i)(?:the|his|her|their|my|your|a|an)\\s', 主詞) and 主詞.split()[-1].lower() != m0.group('subj').split()[-1].lower():
                return None
        if re.search('(?i)\\b(?:receive[sd]?|get|gets|got|gotten|accept(?:ed|s)?)\\b', 問) and re.search('(?i)\\b(?:gave|gives|give|donated|donates|sent|sends|handed|lent|sold|sells)\\b', ' '.join(s[1:-1])):
            return None
    if __import__('os').environ.get('時序帳容器問', '1') not in ('0', 'false', 'False'):
        r容 = _容器問(s, 問, x0)
        if r容 is not None:
            return r容 or None
    for st in s[1:-1]:
        for 子 in re.split(',? and (?=(?:another|then|an additional|a further|[a-z]+ (?:another|\\$?\\d)))|, ', st.rstrip('.')):
            if not 子.strip():
                continue
            if re.fullmatch('(?i)(?:on|for|at|in) [a-z ]+', 子.strip()):
                continue
            子 = 子.strip()
            if 前動 and re.match('(?i)(?:another|an additional|a further|an extra) ', 子):
                子 = 前動 + ' ' + 子
            mv = re.search(f'(?i)\\b({_減動}|{_增動})\\b', 子)
            if mv and '--不要讀解_三二他人給' not in sys.argv:
                主e = re.sub('(?i)^(?:' + _R.編譯('時序·全', 位置='時序.A1三十二.時序帳主詞') + '|also),? ', '', 子[:mv.start()].strip()).strip()
                if 主e and (re.fullmatch('(?i)(?:his|her|their|a|an|the) [a-z]+(?: [a-z]+)?', 主e) and (not re.search(f'(?i)\\b{re.escape(主e.split()[-1])}\\b', s[0])) or (re.fullmatch('[A-Z][a-z]+', 主e) and 主e != 主名 and (主e.lower() not in ('he', 'she', 'they', 'it')))):
                    return None
            if mv and __import__('os').environ.get('逐份受領舊帳守門', '1') != '0':
                from 英文讀解 import 逐份受領尾
                if 逐份受領尾(子[mv.end():]):
                    return None
            前動 = mv.group(1) if mv else 前動
            mu = re.search(f'(?i)(?P<d>\\$)?\\b(?:{_NUM})(?!%)(?: (?P<w>[a-z]+))?', 子)
            if mu and (not re.search(f'(?i)\\b{_K} of\\b', 子)):
                w = (mu.group('w') or '').lower()
                if 起錢 and (not mu.group('d')):
                    return None
                if not 起錢 and w and (w not in ('on', 'to', 'for', 'at', 'in', 'from', 'of', 'and', 'with', 'into')) and (_單數(w) != 起單):
                    return None
            if len(re.findall(f'(?i)\\b(?:{_K}|{_NUM}%) of\\b', 子)) > 1:
                return None
            mk = re.search(f'(?i)\\b(?:{_K}|{_NUM}%) of (?:his|her|their|its|the) (?:remaining |original |initial )?([a-z]+)', 子)
            if mk and (not 起錢) and (mk.group(1).lower() not in ('money', 'savings', 'allowance', 'rest', 'remainder', 'amount')) and (_單數(mk.group(1).lower()) != 起單):
                return None
            r = _事件(子, x)
            if r is None:
                return None
            nx, n, 說, 減 = r
            if 減:
                減和 += x - nx
            x = nx
            用數 += n
            事件數 += 1
            步.append(f'x{事件數}＝x{事件數 - 1}{說}＝{x}（{子.strip()}）')
    if 事件數 == 0 or 用數 != len(_數們(q)) - len(_數們(問)) or _數們(問):
        return None
    ql = 問.lower()
    if not re.match('how (?:much|many|long|tall|heavy|high|big)\\b', ql):
        return None
    if __import__('os').environ.get('A1六十一') != '0':
        import 概念詞
        mt = re.search('\\b' + 概念詞.正規('起點·時序問', 位置='A1三十二.時序帳問起點') + '\\b', ql)
        if mt and (not re.search(f'\\b(?:{_減動}|{_增動})\\b', ql)):
            if re.match('\\s*of\\b', ql[mt.end():]):
                return None
            mq = re.match('how (?:many|much) ([a-z]+)', ql)
            問物 = _單數(mq.group(1)) if mq and mq.group(1) not in ('did', 'does', 'do', 'is', 'was', 'were', 'are', 'had', 'has', 'money') else ''
            if 問物 and 起單 and (問物 != 起單):
                return None
            if mq and mq.group(1) == 'money' and (not 起錢):
                return None
            if x0 < 0:
                return None
            return _ok(x0, '短句：句子順序＝時間順序（）', *步, f'所求解析：問句時點＝起點（事件前快照，存量／同物已綁）：x0＝{x0}')
    if re.search(f'\\b(?:{_減動})\\b', ql):
        所求, 結構 = (x0 - x, '花掉：x0−x末')
        if 減和 != 所求:
            return None
    elif re.search('\\b(?:left|remain\\w*|is|are|does|do|did|have|has|now)\\b', ql):
        所求, 結構 = (x, f'所有事件之後：x{事件數}')
    else:
        return None
    if 所求 < 0:
        return None
    if __import__('os').environ.get('A1五十九') != '0' and (not 起錢) and re.search('\\bhow much money\\b|\\bin dollars\\b|\\bin cents\\b|\\bworth\\b', ql):
        幣 = {'quarter': Fraction(1, 4), 'dime': Fraction(1, 10), 'nickel': Fraction(1, 20), 'penny': Fraction(1, 100), 'pennie': Fraction(1, 100)}.get(起單)
        if 幣 is None:
            return None
        所求 = 所求 * 幣 * (100 if 'in cents' in ql else 1)
        步.append(f"換錢：×{幣}{('×100' if 'in cents' in ql else '')}")
    return _ok(所求, '短句：句子順序＝時間順序（）', *步, f'所求解析：{結構}＝{所求}')
_時長 = '(?:hours?|minutes?|seconds?|days?|weeks?|months?|years?)'
_問總程 = 'how (?:long|many (?:hours|minutes|days)|much time) (?:was|is|will be|did|does|do|will)\\b.*?\\b(?:(?:the|his|her|their|whole|entire|total) (?:trip|journey|commute|drive|process|day|outing|vacation|errand|project|ride|flight|visit)|in total|altogether|total|combined|in all)\\b'

def _段鍵(片):
    片 = 片.strip().lower()
    片 = re.sub('^(?:was |were |is |are |been |be |got |gets |spent |spends |spend )', '', 片)
    m = re.match('^(stuck|waiting|waited|wait|in line|in traffic)\\b(.*)$', 片)
    if m:
        return 片.strip()
    w = 片.split()[0] if 片 else ''
    return _原形(w) if w else None

def 段加總(q):
    if not _開('段加總'):
        return None
    if not re.search('(?i)\\bhow long\\b|\\bhow many (?:hours|minutes|days)\\b|\\bhow much (?:total )?time\\b|\\bwhat (?:is|was) the total\\b', q):
        return None
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith('?'):
        return None
    問 = s[-1]
    寬 = '--不要A1四十三段加總寬' not in sys.argv and __import__('os').environ.get('A1四十三') != '0'
    問段 = None
    if _數們(問):
        return None
    if not re.search(_問總程, 問, flags=re.I):
        if not 寬:
            return None
        if re.search('(?i)^(?:what (?:is|was) the total (?:time|duration|length of time)|how much total time|how long (?:in total|altogether))\\b', 問):
            pass
        else:
            mq = re.fullmatch('(?i)how long was (?:he|she|they|[A-Z][a-z]+) ((?:stuck in traffic|waiting in line|stuck|waiting|[a-z]+ing)(?: [a-z]+)?)\\?', 問)
            if not mq:
                return None
            問段 = mq.group(1)
    段 = {}
    單位 = set()
    用數 = 0
    主們 = set()
    for st in s[:-1]:
        st = st.strip().rstrip('.')
        if 寬:
            st = re.sub('(?i)^then,? ', '', st)
            mn = re.match("^([A-Z][a-z]+)(?:'s [a-z]+)? ", st)
            if mn and mn.group(1) not in ('He', 'She', 'They', 'The', 'A', 'An', 'It', 'Then'):
                主們.add(mn.group(1))
            st = re.sub('^((?:[A-Z][a-z]+|He|She|They) )then ', '\\1', st)
            mk = re.match(f'(?i)^(?:[A-Z][a-z]+|he|she|they) (?:spent|spends) (?P<k>{_K}) as (?:many {_時長}|long) (?P<a>[a-z]+(?: [a-z]+){{0,2}}?) as (?:he|she|they) did (?P<r>[a-z]+)(?: [a-z]+){{0,2}}$', st)
            if mk:
                k = _k(mk.group('k'))
                a, r = (_段鍵(mk.group('a')), _段鍵(mk.group('r')))
                if k is None or not a or (not r) or (a == r) or (a in 段):
                    return None
                段[a] = ('倍', k, r)
                用數 += 1 if re.match('\\d|(?:two|three|four|five|six|seven|eight|nine|ten) times', mk.group('k')) else 0
                continue
        st = re.sub('^(?:[A-Z][a-z]+|He|She|They) ', '', st)
        m = re.match(f'(?i)^(?P<a>.+?) for (?P<k>{_K}) as long as (?:he|she|they|it|[A-Z][a-z]+)(?: (?:was|were|is|did|does|spent))? (?P<r>[a-z]+)$', st) or (寬 and re.match(f'(?i)^(?P<a>.+?) for (?P<k>{_K}) as long as (?P<r>[a-z]+ing)$', st))
        if m:
            k = _k(m.group('k'))
            a, r = (_段鍵(m.group('a')), _段鍵(m.group('r')))
            if k is None or not a or (not r) or (a == r) or (a in 段):
                return None
            段[a] = ('倍', k, r)
            用數 += 1 if re.match('\\d|(?:two|three|four|five|six|seven|eight|nine|ten) times', m.group('k')) else 0
            continue
        m = re.match(f'(?i)^(?:spent|spends|spend) (?P<n>{_數字}) (?P<u>{_時長}) (?P<a>[a-z]+(?: [a-z]+)?)$', st) or re.match(f'(?i)^(?P<a>[a-z]+(?: [a-z]+){{0,2}}?) (?:for )?(?P<n>{_數字}) (?P<u>{_時長})(?: [a-z]+){{0,3}}$', st)
        if m and len(_數們(st)) == 1:
            a = _段鍵(m.group('a'))
            if not a or a in 段:
                return None
            段[a] = _值(m.group('n'))
            單位.add(_單數(m.group('u')))
            用數 += 1
            continue
        return None
    if len(段) < 2 or len(單位) != 1 or 用數 != len(_數們(q)):
        return None
    值 = {}
    for _ in range(len(段)):
        for a, v in 段.items():
            if isinstance(v, Fraction):
                值[a] = v
            elif v[2] in 值:
                值[a] = v[1] * 值[v[2]]
    if len(值) != len(段):
        return None
    u = next(iter(單位))
    if 寬:
        問名 = {n for n in re.findall('\\b[A-Z][a-z]+\\b', 問[3:]) if n not in ('He', 'She', 'They')}
        if len(主們 | 問名) > 1:
            return None
    if 問段 is not None:
        鍵 = _段鍵(問段)
        if 鍵 not in 值:
            return None
        return _ok(值[鍵], '短句：各活動段＝具名變數（：塞車和開車是分開的兩段）', *[f'{a}＝{值[a]} {u}' for a in 段], f'所求：{鍵}＝{值[鍵]} {u}')
    總 = sum(值.values())
    return _ok(總, '短句：總行程＝各活動段相加（：塞車和開車是分開的兩段）', *[f'{a}＝{值[a]} {u}' + (f'（＝{段[a][1]}×{段[a][2]}；省略單位＝時長，沿用 {段[a][2]}）' if not isinstance(段[a], Fraction) else '') for a in 段], f"所求解析：trip＝{'＋'.join(段)}＝{總} {u}")

def 每份(q):
    if not _開('每份'):
        return None
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith('?'):
        return None
    問 = s[-1]
    m = re.match(f'(?i)^how many (?P<n>{_NUM})[- ]?(?P<u>[a-z]+) (?P<x>[a-z]+)\\b[^?]*\\?$', 問)
    if not m or len(_數們(問)) != 1:
        return None
    u = _單數(m.group('u'))
    份 = _值(m.group('n'))
    總 = Fraction(0)
    項 = []
    用數 = 0
    for st in s[:-1]:
        for mm in re.finditer(f'(?i)(?:(?P<c>{_NUM}|an?) )?(?P<k>{_NUM})[- ]?(?P<u>[a-z]+)\\b', st):
            if _單數(mm.group('u')) != u:
                continue
            c = mm.group('c')
            cv = Fraction(1) if c is None or c.lower() in ('a', 'an') else _值(c)
            v = cv * _值(mm.group('k'))
            總 += v
            項.append(f"{('' if c is None or c.lower() in ('a', 'an') else c + '×')}{mm.group('k')}")
            用數 += (0 if c is None or c.lower() in ('a', 'an') else 1) + 1
    if not 項 or 用數 != len(_全數(q)) - 1:
        return None
    v = 總 / 份
    步 = [f"短句：總量＝{'＋'.join(項)}＝{總} {u}；一份＝{份} {u}", f'所求解析：每份 → 份數＝總量÷一份＝{總}÷{份}']
    if v.denominator != 1:
        return None
    return _ok(v, *步, f'＝{v}')
_屬詞 = '(?:share|age|money|weight|savings|salary|portion|part|amount|allowance|earnings|height|score)'
_合句 = f'^(?P<a>[A-Z][a-z]+) and (?P<b>[A-Z][a-z]+) (?:(?:have|has|had) a (?:combined|total) (?:age|total|weight|amount|sum)(?: of [a-z ]+)? of|(?:together|combined) (?:own|owns|have|has|had|earn|earned|weigh|weighed|are)|(?:have|had|own|earned|weigh) a total of|shared|share|split) (?P<d>\\$)?(?P<n>{_NUM})(?: [a-z]+){{0,3}}?$'

def 和約束(q):
    if not _開('和約束'):
        return None
    if not re.search('(?i)\\b(?:combined|total|together|shared|share|split|sum)\\b', q):
        return None
    try:
        B = _A31._帳()
    except Exception:
        return None
    sp = B.sp
    q2 = re.sub(f"\\b([A-Z][a-z]+)['’]s {_屬詞}\\b", '\\1', q)
    q2 = re.sub("\\b([A-Z][a-z]+)['’]s(?=[.?,]|\\s*$)", '\\1', q2)
    s = _句們(q2)
    if len(s) < 2:
        return None
    問 = s[-1]
    mi = re.match('(?i)^(?:if|given that) (?:you know that )?(?P<c>[^,]+), (?:then )?(?P<q>.*)$', 問)
    陳述 = s[:-1] + ([mi.group('c')] if mi else [])
    if mi:
        問 = mi.group('q')
    if not re.match('(?i)(?:how|what|calculate|find)\\b', 問):
        return None
    合 = 0
    for st in 陳述:
        st = re.sub('(?i)^(?:if )?(?:you know that |we know that )', '', st.strip().rstrip('.'))
        m = re.match(_合句, st)
        if m and len(_數們(st)) == 1:
            a, b = (m.group('a'), m.group('b'))
            B.eqs.append(sp.Eq(B.變(a) + B.變(b), _值(m.group('n'))))
            合 += 1
            continue
        m = re.match(f"(?i)^the (?:sum|total) of (?:the ages of )?(?P<L>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+)(?:['’]s?)?(?: ages?)? (?:is|was|are) (?P<n>{_NUM})(?: years(?: old)?)?$", st)
        if m and len(_數們(st)) == 1:
            名 = re.findall('[A-Z][a-z]+', m.group('L'))
            B.eqs.append(sp.Eq(sum((B.變(x) for x in 名)), _值(m.group('n'))))
            合 += 1
            continue
        st = re.sub(f'(?i)\\b({_K}) as old as\\b', '\\1 as many as', st)
        for 子 in _A31._子句們(st):
            ms = re.match('^(?P<s>[A-Z][a-z]+)\\b(?P<rest>.*)$', 子.strip())
            if not ms or ms.group('s') not in B.名:
                return None
            鍵 = ms.group('s')
            if 鍵 in B.有值:
                return None
            if not _A31._讀關係(B, 鍵, ms.group('rest').strip()):
                return None
            B.有值.add(鍵)
            B.前 = 鍵
    if 合 != 1 or not 2 <= len(B.名) <= 4 or len(B.eqs) != len(B.名):
        return None
    if B.用數 + 合 != len(_數們(q2)) - len(_數們(問)) or _數們(問):
        return None
    名們 = [k for k in B.序 if re.search(f'\\b{k}\\b', 問)]
    if len(名們) != 1:
        return None
    sol = sp.solve(B.eqs, list(B.名.values()), dict=True)
    if len(sol) != 1:
        return None
    v = sp.nsimplify(B.名[名們[0]].subs(sol[0]))
    if v.free_symbols:
        return None
    v = Fraction(str(v))
    if v <= 0 or (v.denominator != 1 and '$' not in q):
        return None
    式 = '；'.join((f'{k}＝{sp.nsimplify(B.名[k].subs(sol[0]))}' for k in B.序))
    return _ok(v, f"短句：具名變數 {'、'.join(B.序)}；合計等式＋關係等式 {len(B.eqs)} 條", f'解：{式}', f'所求解析：具名量 {名們[0]}＝{v}')
_量單 = '(?:minutes?|hours?|seconds?|days?|ounces?|oz|quarts?|gallons?|liters?|litres?|cups?|pints?|pounds?|grams?|kilograms?|kg|inch(?:es)?|feet|foot|yards?|meters?|miles?|pages?|calories?)'
_單正 = {'oz': 'ounce', 'feet': 'foot', 'inches': 'inch', 'kg': 'kilogram', 'litre': 'liter'}

def _單(u):
    u = u.lower()
    u = _單正.get(u, u)
    return _單正.get(_單數(u), _單數(u)) if u not in ('inch',) else u

def _換(u, 目):
    if u == 目:
        return Fraction(1)
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '分層')
    if p not in sys.path:
        sys.path.insert(0, p)
    import 常識工具
    r = 常識工具.查(u, 目)
    return Fraction(r[0]) if r else None

def 件量和(q):
    if not _開('件量和'):
        return None
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith('?'):
        return None
    問 = s[-1]
    if _全數(問):
        return None
    m = re.match(f'(?i)^how (?:many (?P<u>{_量單})|long|much time)\\b(?:(?! each| per| left| more| less| remain).)*\\?$', 問)
    if not m:
        return None
    項 = []
    用 = 0
    for st in s[:-1]:
        for mm in re.finditer(f'(?i)\\b(?P<c>{_NUM}|an?|one|two|three|four|five|six|seven|eight|nine|ten)[ ,]+(?P<k>{_NUM})[- ](?P<u>{_量單})\\b(?P<x> [a-z]+)?', st):
            c = mm.group('c').lower()
            cv = Fraction(1) if c in ('a', 'an') else _值(c)
            項.append((cv, _值(mm.group('k')), _單(mm.group('u'))))
            用 += (0 if c in ('a', 'an') else 1) + 1
    if len(項) < 2 or 用 != len(_全數(q)):
        return None
    if m.group('u'):
        目 = _單(m.group('u'))
    else:
        目 = 項[0][2]
        if 目 not in ('minute', 'hour', 'second', 'day'):
            return None
    總 = Fraction(0)
    步 = []
    for c, k, u in 項:
        f = _換(u, 目)
        if f is None:
            return None
        總 += c * k * f
        步.append(f'{c}×{k} {u}' + (f'（×{f} → {目}）' if f != 1 else ''))
    return _ok(總, f"短句：{'；'.join(步)}", f'所求解析：總量＝Σ 件數×每件量＝{總} {目}')

def 百分比佔比(q):
    if not _開('百分比佔比'):
        return None
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith('?'):
        return None
    問 = s[-1]
    m = re.match('(?i)^what (?:percent|percentage) of (?:the |all (?:the )?)?(?P<w>[a-z ]+?) (?:are|were|is|was|do|did|does|prefer|prefers|like|likes|chose|have|has)(?P<not> not)? (?P<x>[a-z ]+)\\?$', 問)
    if not m or _全數(問):
        return None
    if re.search('(?i)\\b(?:total|in all|altogether|each|per|more|less|than|percent|%)\\b', ' '.join(s[:-1])):
        return None
    項 = []
    for st in s[:-1]:
        for mm in re.finditer(f'(?i)\\b(?P<n>{_NUM})(?P<t>(?: [a-z]+)+)', st):
            項.append((_值(mm.group('n')), mm.group('t').strip().lower()))
    if len(項) < 2 or len(項) != len(_全數(q)):
        return None
    x = _單數(m.group('x').split()[-1])
    中 = [(n, t) for n, t in 項 if x in {_單數(w) for w in t.split()}]
    if len(中) != 1:
        return None
    總 = sum((n for n, _ in 項))
    部 = 中[0][0] if not m.group('not') else 總 - 中[0][0]
    v = 部 * 100 / 總
    return _ok(v, f"短句：{'；'.join((f'{t}＝{n}' for n, t in 項))}；全部＝各類相加＝{總}", f"所求解析：{('not ' if m.group('not') else '')}{x} 的佔比＝100×{部}÷{總}" + (f'（補集＝全部−{x}）' if m.group('not') else ''), f'＝{v}%')
族們 = (('時序帳', 時序帳), ('段加總', 段加總), ('每份', 每份), ('和約束', 和約束), ('件量和', 件量和), ('百分比佔比', 百分比佔比))
觸發詞 = {'百分比佔比': {'what percent'}, '和約束': {'combined', 'share', 'shared', 'split', 'sum', 'together', 'total'}, '段加總': {' the total', 'days', 'hours', 'how long', 'minutes', 'time'}}

def 試(q):
    return __import__('英文樣板_A1二九').試(q, 族們)
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
