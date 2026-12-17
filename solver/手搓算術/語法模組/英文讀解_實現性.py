# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import sys
_未 = re.compile('\\b(?:plans?|planned|planning|intends?|intended|intending|hopes?|hoped|hoping|wants?|wanted|wanting|aiming|wish(?:es|ed|ing)?|(?:is|are|was|were|am) going|aims?|aimed|expects?|expected' + ('|(?:is|are|was|were|am) supposed' if os.environ.get('實現性supposed', '1') != '0' else '') + ('|meant' if os.environ.get('實現性meant', '1') != '0' else '') + ('|(?:goal|plan|target|aim) (?:is|was|had been)' if os.environ.get('實現性目標句', '1') != '0' else '') + ') to (?P<v>[a-z]+)\\b', re.I)
_否 = re.compile("\\b(?:did not|didn't|does not|doesn't|do not|don't|failed to|forgot to|fails to|forgets to|never) (?P<v>[a-z]+)\\b", re.I)
_反事實 = re.compile('\\b(?:would|could|might|should)(?: not)? have (?P<v>[a-z]+)\\b', re.I)
_能 = re.compile('\\b(?:can|could|is able to|are able to|was able to) (?P<v>[a-z]+)\\b', re.I)
_目標動 = {'have', 'own', 'get', 'keep', 'be', 'make', 'earn', 'save', 'collect', 'reach', 'raise', 'buy', 'purchase', 'spend', 'divide', 'share', 'split', 'distribute', 'dispense', 'put', 'pack', 'arrange', 'organize', 'sort', 'place', 'know', 'find', 'fill', 'give', 'pay', 'send', 'return', 'lend', 'donate', 'repay', 'hand', 'know', 'plant'}
_否排動 = {'have', 'be', 'know', 'need', 'want', 'like', 'show', 'come', 'attend', 'go', 'make', 'turn'}
_問會 = re.compile('\\b(?:will|would|could|can|need|needs|should|must|have to|has to|had to|going to|gonna|shall|might|may|plans?|planned|wants?|wanted|intends?|intended|hopes?|hoped|expects?|expected)\\b', re.I)
_問過 = re.compile('\\b(?:did|was|were|had)\\b', re.I)
_問現錨 = re.compile('\\b(?:now|left|still|currently|remains?|remaining|at the moment|at present)\\b', re.I)
_非動ed = {'need', 'red', 'bed', 'shed', 'seed', 'feed', 'speed', 'weed', 'hundred', 'used', 'related', 'combined', 'needed', 'united', 'limited', 'required', 'added', 'fixed', 'mixed', 'wed', 'fed', 'led', 'sled', 'bled', 'bred', 'hed', 'naked'}

def 開():
    if '--不要讀解_讀句實現性' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('讀句實現性')
    except Exception:
        v = None
    if v is None:
        v = os.environ.get('讀句實現性')
    return str(v) not in ('0', 'False', 'false')

def 分類(t):
    s = t.strip()
    if os.environ.get('實現性假設句', '1') != '0':
        m = re.match('(?i)(?:if|suppose|supposing)\\b[^,]*,\\s*[^.]*?\\b(would|could)\\b(?! you)', s) or re.search('(?i)\\b(would|could)\\b(?: still)? (?:have|be left|remain)\\b[^.]*\\bif\\b', s)
        條件 = re.match('(?i)(?:if|suppose|supposing)\\b([^,]*),', s)
        if m and 條件 and (re.search('(?i)\\b(?:each|every|per|costs?|is|are)\\b', 條件.group(1)) or not re.search('(?i)\\b(?:bought|sold|spent|gave|took|paid|ate|used|lost|got|made|were|was|[a-z]{3,}ed)\\b', 條件.group(1))):
            m = None
        if m and re.search('\\d', s):
            return ('未發生', 'If…would', 'buy')
    if re.match('(?i)(?:if|suppose|when|whenever|unless|as long as)\\b', s):
        return ('已發生', None, None)
    m = _反事實.search(s) if os.environ.get('實現性反事實', '1') != '0' else None
    if m:
        return ('未發生', m.group(0), m.group('v').lower())
    m = re.search('(?i)\\b(?:is|are|was|were) (?:supposed|scheduled|expected|planned|going|meant) to be (?P<v>[a-z]+(?:ed|en|ld|ht|wn|nt))\\b', s) if os.environ.get('實現性被動計畫', '1') != '0' else None
    if not m and os.environ.get('實現性被動計畫', '1') != '0':
        m = re.search("(?i)\\b(?:is|are|was|were) (?P<v>planned|intended|meant|considered|chosen|picked) (?:at|for)\\b(?=[^.]*\\b(?:but|yet)\\b[^.]*\\b(?:not|never|n't)\\b)", s)
    if m:
        return ('未發生', m.group(0), m.group('v').lower())
    m = _未.search(s)
    if m and m.group('v').lower() not in ('be',) and (not re.search("(?:\\bnot|n't|\\bnever) $", s[:m.start()])):
        return ('未發生', m.group(0), m.group('v').lower())
    m = re.search('(?i)\\b(?:had |has |have )?(?:budgeted|budgets|budget|reserved|set aside money) (?:for|on)\\b', s) if os.environ.get('實現性預算', '1') != '0' else None
    if m and re.search('\\b(?:but|yet|though|although|instead)\\b', s[m.end():], re.I):
        return ('未發生', m.group(0), 'buy')
    m = _否.search(s)
    if m and m.group('v').lower() not in _否排動:
        return ('未發生', m.group(0), m.group('v').lower())
    m = _能.search(s)
    if m:
        return ('能力', m.group(0), m.group('v').lower())
    return ('已發生', None, None)

def 問句時態(問):
    q = (問 or '').strip()
    if not q:
        return '現'
    if _問會.search(q):
        return '會'
    if _問過.search(q):
        return '過'
    for w in re.findall('[a-z]+', q):
        if len(w) > 4 and w.endswith('ed') and (w not in _非動ed):
            return '過'
    if _問現錨.search(q):
        return '現錨'
    return '現'
_句界 = re.compile('(?:,? so\\b|;|,? but\\b|\\bwhile\\b|\\bbecause\\b|\\bwhen\\b|,? and then\\b|,? until\\b|,? since\\b|\\bin order\\b)', re.I)
_價片 = re.compile('(?:(?:that|which) (?:regularly |normally |usually |originally )?(?:costs?|was priced|is priced|sells? for)[^,;]*|\\bfor (?:about |only |just )?\\$[\\d.,]+(?: each| apiece)?|\\b(?:costs?|costing|priced at|worth) (?:about |only )?\\$?[\\d.,]+(?: dollars?| cents?)?(?: each| apiece)?)', re.I)

def _語形():
    global _語形快
    if _語形快 is None:
        import json
        from pathlib import Path
        d = json.loads((Path(__file__).resolve().parent / '語形' / '語形表.json').read_text(encoding='utf-8'))
        動 = set(d.get('動詞原形', ()))
        分詞, 過 = ({}, {})
        for 形, 列 in d.get('動詞例外', {}).items():
            for x in 列:
                if x.get('形') in ('過去分詞', '過去或過去分詞'):
                    分詞.setdefault(形, x.get('原形'))
                if x.get('形') in ('過去', '過去或過去分詞'):
                    過.setdefault(x.get('原形'), 形)
        for x in d.get('原形同過去', ()):
            分詞.setdefault(x, x)
            過.setdefault(x, x)
        _語形快 = (動, 分詞, 過, set(d.get('名詞原形', ())))
    return _語形快
_語形快 = None

def _是動詞形(w):
    w = w.lower()
    動, 分詞, 過, 名 = _語形()
    if _過去形(w):
        return True
    if w.endswith('s') and (w[:-1] in 動 or (w.endswith('es') and w[:-2] in 動)) and (w[:-1] not in 名):
        return True
    return False

def 意圖段(t, 標):
    i = t.lower().find((標 or '').lower())
    if i < 0:
        return ''
    段 = t[i:]
    m = _句界.search(段, len(標))
    if m:
        段 = 段[:m.start()]
    for m in re.finditer(',? and (?:then |also )?([a-z]+)\\b', 段):
        if m.start() > len(標) and _是動詞形(m.group(1)):
            段 = 段[:m.start()]
            break
    後 = 後半(t, 標)
    if 後:
        j = 段.find(後.split(' ', 1)[-1])
        if j > 0:
            段 = 段[:j]
    return _價片.sub(' ', 段)

def 不進帳(t, 問):
    類, 標, v = 分類(t)
    if 類 != '未發生':
        return (False, 類, None)
    if 標 == 'If…would':
        return (True, 標, None)
    if os.environ.get('實現性反悔', '1') != '0' and re.search("(?i)\\b(?:but|yet|then|and)\\b[^.]*?\\b(?:decided not to|decided against|chose not to|did not|didn't|never|changed (?:his|her|their|my) mind|gave up)\\b|\\b(?:but|yet)\\b[^.]*\\b(?:was|were) not\\b", t[t.lower().find((標 or '').lower()) + len(標 or ''):] if 標 else t):
        return (True, 標, 轉折已實現(t, 標))
    被動計畫數 = ' to be ' in (標 or '') and re.search('\\d', re.split('[,;]', t[:max(0, t.lower().find((標 or '').lower()))])[-1])
    if not re.search('\\d', 意圖段(t, 標)) and (not 被動計畫數):
        return (False, '意圖段無數', None)
    if os.environ.get('實現性計畫基準', '1') != '0' and re.search('(?i)\\bthan (?:(?:he|she|they|it|we|i|[a-z]+) (?:had )?)?(?:planned|expected|intended|hoped|wanted|aimed|budgeted|meant)\\b|\\b(?:his|her|their|its|the|our|my) (?:aim|goal|target|plan|budget|expectation)\\b', 問 or ''):
        return (False, '計畫當基準', None)
    態 = 問句時態(問)
    否定 = bool(_否.search(標 or ''))
    if 態 in ('會', '現') and (not 否定):
        轉 = 轉折已實現(t, 標)
        if 轉:
            return (True, 標, 轉)
        return (False, '視同會做', None)
    if 態 == '過' and (not 否定) and re.match('(?i)(?:plans?|intends?|hopes?|wants?|aims?|expects?|is going|are going|am going) ', 標):
        return (False, '現在意圖問結果', None)
    if 否定:
        s = t.strip()
        if re.match('(?:\\d|[Ss]ome |[Mm]any |[Oo]ne |[Tt]wo |[Tt]hree |[Hh]alf )', s) or re.search('\\b(?:of them|of the|of those)\\b', s):
            return (False, '否定補集', None)
        if 態 in ('會', '現') and re.search('\\b(?:but|and)\\b', s[:s.lower().find(標.lower())] if 標 else ''):
            return (False, '否定子句', None)
    if not 否定 and v in _目標動 and (態 == '現錨') and re.search('\\b(?:more|left|need|enough|short)\\b', 問 or '', re.I):
        return (False, '目標量', None)
    return (True, 標, 後半(t, 標))

def 轉折已實現(t, 標):
    if os.environ.get('實現性轉折已實現', '1') == '0' or not 標:
        return None
    s = t.strip().rstrip('.')
    i = s.lower().find(標.lower())
    if i < 0:
        return None
    m = re.search(',? (?:but|yet|though|although) (?:then |instead |in the end,? |eventually,? |finally,? |in the end )?(?P<s>(?:[Hh]e|[Ss]he|[Tt]hey|[Ww]e|I|[A-Z][a-z]+|the [a-z]+) )?(?P<r>(?:only |just |actually )?(?P<v>[a-z]+)\\b.*)$', s[i + len(標):])
    if not m or not re.search('\\d', m.group('r')):
        return None
    v = m.group('v')
    if v in ('only', 'just', 'actually'):
        v = m.group('r').split()[1] if len(m.group('r').split()) > 1 else ''
    動 = _語形()[0]
    if not (_過去形(v) or v in 動 or (v.endswith('s') and (v[:-1] in 動 or v[:-2] in 動))) or re.match('(?:not|never|did|does|do|didn|doesn)\\b', v):
        return None
    主 = m.group('s') or (re.match('\\s*(?P<s>[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Ww]e|I)\\b', s) or {'s': ''})['s'] + ' '
    return (主.strip() + ' ' + m.group('r')).strip()

def 前半(t, 標):
    if os.environ.get('實現性前半', '1') == '0' or not 標:
        return None
    s = t.strip()
    i = s.lower().find(標.lower())
    if i <= 0:
        return None
    m = re.search(',? (?:and|but) (?:then )?(?:[Hh]e|[Ss]he|[Tt]hey|[Ww]e|I|[A-Z][a-z]+) (?:also |still )?$', s[:i])
    if not m:
        return None
    前 = s[:m.start()].strip()
    ws = re.findall('[A-Za-z]+', 前)
    動 = _語形()[0]
    主後動 = len(ws) > 1 and re.fullmatch('(?:[Hh]e|[Ss]he|[Tt]hey|[Ww]e|I|[A-Z][a-z]+)', ws[0]) is not None and (ws[1].lower()[:-1] in 動 or ws[1].lower()[:-2] in 動 or ws[1].lower() in 動)
    if not re.search('\\d', 前) or not (主後動 or any((_過去形(w) or _是動詞形(w) for w in ws[1:4]))) or re.match('(?i)(?:if|when|suppose)\\b', 前):
        return None
    return 前.rstrip(',') + '.'
_後半切 = re.compile('(?:,? and then |,? but (?:then |instead )?|,? and |,? while |; |,? so (?:then )?|,? yet |,? (?:though|although) )')

def 後半(t, 標):
    s = t.strip().rstrip('.')
    i = s.lower().find((標 or '').lower())
    if i < 0:
        return None
    rest = s[i + len(標):]
    for m in _後半切.finditer(rest):
        r = rest[m.end():].strip()
        r = re.sub('\\s+instead$', '', r)
        if os.environ.get('實現性後半時間片語', '1') != '0':
            r = re.sub('(?i)^(?:in the end|after that|later|(?:after|before|by|at|on|in) (?:the )?[a-z]+),? (?=(?:he|she|they|we|i|[A-Z][a-z]+) )', '', r)
        if os.environ.get('實現性被動計畫', '1') != '0' and re.match('(?i)^(?:only |just )?\\d+ (?:[a-z\\-]+ ){0,2}(?:was|were|is|are) [a-z]+(?:ed|en|ld|ht|wn|nt)\\b', r):
            return re.sub('(?i)^(?:only|just) ', '', r)
        if os.environ.get('實現性後半不收否定', '1') != '0' and re.match("(?i)^(?:(?:he|she|they|we|i|[a-z]+) )?(?:did not|didn't|does not|doesn't|never|failed to|forgot to)\\b", r):
            continue
        ws = r.split()
        if len(ws) < 2:
            continue
        w0 = ws[0]
        if re.fullmatch('(?:[A-Z][a-z]+|he|she|they|we|I|you|it|[Hh]is [a-z]+|[Hh]er [a-z]+|[Tt]he [a-z]+)', w0) or w0 in ('His', 'Her', 'The'):
            k = 2 if w0.lower() in ('his', 'her', 'the') else 1
            if len(ws) > k and _過去形(ws[k]):
                return r
        if _過去形(w0):
            主 = re.match('\\s*(?P<s>(?:The|A|An|Our|His|Her|Their) [a-z]+)\\b', s) or re.match('\\s*(?:[A-Z][a-z]+,? )?(?P<s>[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Ww]e|I)\\b', s)
            if 主:
                return 主.group('s') + ' ' + r
    return None
_切 = re.compile('(?<=[.!?])\\s+(?=[A-Z\\d$])')

def 正規(q):
    if not 開() or not q or '?' not in q:
        return None
    片 = _切.split(q.strip())
    問們 = [i for i, s in enumerate(片) if s.rstrip().endswith('?')]
    if not 問們:
        return None
    iq = 問們[-1]
    問 = 片[iq]
    新, 註 = ([], [])
    for i, s in enumerate(片):
        if i >= iq or '?' in s or (not re.search('\\d', s)) or s.startswith('Unrealized event:'):
            新.append(s)
            continue
        不, 標, 後 = 不進帳(s, 問)
        if not 不:
            截 = 截時點(s, 問) if 標 == '視同會做' else None
            if 截:
                新.append(截)
                註.append(f'【未用】計畫視同會做，但問句只問到 {截時點.問日(問)}：之後那幾天的量不進帳：{s.strip()} → {截}')
                continue
            新.append(s)
            continue
        前 = 前半(s, 標)
        if 前:
            新.append(前)
            註.append(f'【未用】未發生（{標}）只在後半；前半已實現子句照讀：{前}')
        if 後:
            新.append(後[:1].upper() + 後[1:].rstrip('.') + '.')
            註.append(f'【未用】未發生（{標}；問句{問句時態(問)}）→ 不進帳：{s.strip()}；只讀已實現的後半：{後}')
        else:
            註.append(f'【未用】未發生（{標}；問句{問句時態(問)}）→ 不進帳：{s.strip()}')
    新q = ' '.join(新) if 註 else q.strip()
    x = 截過去時點(新q)
    if x:
        新q = x[0]
        註.append(x[1])
    if not 註:
        return None
    return (新q, 註)

def _截過去開():
    if '--不要讀解_截過去時點' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('讀句截過去時點')
    except Exception:
        v = None
    if v is None:
        v = os.environ.get('讀句截過去時點')
    return str(v) not in ('0', 'False', 'false')
_時序們 = [['yesterday', 'today', 'tomorrow'], ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'], ['the first day', 'the second day', 'the third day', 'the fourth day', 'the fifth day'], ['the first week', 'the second week', 'the third week', 'the fourth week'], ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']]
_時詞 = '(yesterday|today|tomorrow|(?:on )?(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)|(?:in |during )?the (?:first|second|third|fourth|fifth) (?:day|week)|(?:in )?(?:January|February|March|April|June|July|August|September|October|November|December))'

def _時位(詞):
    詞 = re.sub('^(?:on|in|during) ', '', 詞.lower())
    for i, 序 in enumerate(_時序們):
        if 詞 in 序:
            return (i, 序.index(詞))
    return None

def 截過去時點(q):
    if not _截過去開():
        return None
    片 = _切.split(q.strip())
    if len(片) < 2 or not 片[-1].rstrip().endswith('?'):
        return None
    m = re.match('(.*\\b(?:left|remaining|remain|have|has|had)\\b.*?)\\s+after ' + _時詞 + "(?:'s? [a-z]+)?\\s*\\?$", 片[-1].strip(), re.I)
    if not m:
        return None
    位 = _時位(m.group(2))
    if not 位:
        return None
    丟 = []
    新 = []
    for t in 片[:-1]:

        def 刪(mm):
            p = _時位(mm.group(2))
            if p and p[0] == 位[0] and (p[1] > 位[1]):
                丟.append(mm.group(0).strip(' ,'))
                return ''
            return mm.group(0)
        t2 = re.sub(',? and (\\$?\\d[\\d,.]*|[a-z]+) (?:of them |more |[a-z]+ )?' + _時詞 + '\\b', 刪, t, flags=re.I)
        if t2 != t:
            if re.match('If\\s+[a-z]', t2) and ',' not in t2:
                t2 = t2[3].upper() + t2[4:]
            新.append(t2)
            continue
        ts = [_時位(x.group(0)) for x in re.finditer(_時詞, t, re.I)]
        ts = [p for p in ts if p and p[0] == 位[0]]
        if ts and all((p[1] > 位[1] for p in ts)) and re.search('\\d', t):
            丟.append(t.strip())
            continue
        新.append(t)
    if not 丟:
        return None
    return (' '.join(新 + [m.group(1) + '?']), f"【未用】問句只問到 {m.group(2)} 之後：更晚的事件不進帳：{'；'.join(丟)}")
_週 = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')

def 截時點(s, 問):
    日 = 截時點.問日(問)
    if not 日:
        return None
    界 = _週.index(日)
    段們 = re.split('(,? and |, )', s.strip().rstrip('.'))
    留, 丟 = ([], False)
    for p in 段們:
        m = re.search('\\bon (' + '|'.join(_週) + ')s?\\b', p, re.I)
        if m and _週.index(m.group(1).lower()) > 界 and re.search('\\d', p):
            丟 = True
            if 留 and re.fullmatch(',? and |, ', 留[-1]):
                留.pop()
            continue
        if 丟 and re.fullmatch(',? and |, ', p) and (not 留):
            continue
        留.append(p)
    if not 丟:
        return None
    新 = ''.join(留).strip().rstrip(',')
    return 新 + '.' if re.search('\\d', 新) else None

def _問日(問):
    m = re.search('\\b(?:by|until|through|up to) (?:the end of )?(' + '|'.join(_週) + ')\\b', 問 or '', re.I)
    return m.group(1).lower() if m else None
截時點.問日 = _問日
_副留 = {'only', 'nearly', 'almost', 'early', 'approximately', 'roughly', 'exactly', 'precisely', 'initially', 'originally', 'finally', 'previously', 'currently', 'eventually', 'subsequently', 'lastly', 'firstly', 'secondly', 'newly', 'recently', 'lately', 'equally', 'evenly', 'separately', 'individually', 'collectively', 'respectively', 'jointly', 'together', 'additionally', 'partly', 'partially', 'fully', 'completely', 'entirely', 'totally', 'barely', 'hardly', 'merely', 'simply', 'mostly', 'daily', 'weekly', 'monthly', 'yearly', 'hourly', 'nightly', 'annually', 'quarterly', 'biweekly', 'usually', 'normally', 'typically', 'generally', 'regularly', 'frequently', 'occasionally', 'rarely', 'likely', 'probably', 'certainly', 'actually', 'apply', 'supply', 'reply', 'rely', 'fly', 'ally', 'family', 'july', 'italy', 'only', 'twice', 'doubly', 'triply', 'further'}
_主 = "(?:[A-Z][a-z]+(?:'s [a-z]+)?|[Hh]e|[Ss]he|[Tt]hey|[Ww]e|I|[Yy]ou|[Ii]t|(?:[Tt]he|[Hh]is|[Hh]er|[Tt]heir|[Aa]n?) [a-z]+)"
_受主 = {'him': 'he', 'her': 'she', 'them': 'they', 'me': 'I', 'us': 'we'}

def 插入被動開():
    if '--不要讀解_讀帳本插入被動' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('讀帳本插入被動')
    except Exception:
        v = os.environ.get('讀帳本插入被動')
    return str(v) not in ('0', 'False', 'false')

def 插入被動正規(t):
    s = t.strip()
    s2 = re.sub('^((?:Now |Then |Later,? )?' + _主 + '), (?:on|in|at|during|after|before|for|with|by|this|last|that|next)\\b[^,]{1,40}, (?=[a-z])', '\\1 ', s)

    def _副(m):
        a = m.group(2)
        return m.group(1) + ' ' if a.lower() not in _副留 else m.group(0)
    s2 = re.sub('((?:^|, |^(?:Now|Then|Later|This [a-z]+|Last [a-z]+),? )' + _主 + ') ([a-z]{3,}ly) (?=[a-z]+\\b)', _副, s2)
    if os.environ.get('讀英文二十二起點持有') != '0':
        import 規則語言 as _規語
        m0 = re.fullmatch(f"({_主}) ({_規語.編譯('起點·持有')}) ({_規語.編譯('量·持有動詞')}) ([^,]*\\d[^,]*?)([.!]?)", s2)
        if m0:
            動 = 'had' if os.environ.get('讀英文二十三持有改had') != '0' else m0.group(3)
            s2 = f'{m0.group(1)} {動} {m0.group(4)} {m0.group(2)}{m0.group(5)}'
    m = re.fullmatch('(?P<n>\\$?\\d[\\d.,]*|some|all) ?(?P<x>(?:[a-z][a-z\\- ]*?)?) (?P<be>was|were|is|are) (?P<vn>[a-z]+) (?P<to>(?:to|from) (?:him|her|them|[A-Z][a-z]+) )?by (?P<a>[A-Z][a-z]+(?: and [A-Z][a-z]+)?|him|her|them|me|us)(?P<rest>(?: [^.]*)?)(?P<p>[.!]?)', s2)
    if m:
        動, 分詞, 過, _ = _語形()
        vn = m.group('vn')
        lem = 分詞.get(vn)
        if not lem and vn.endswith('ied') and (vn[:-3] + 'y' in 動):
            lem = vn[:-3] + 'y'
        if not lem and vn.endswith('ed'):
            lem = next((c for c in (vn[:-1], vn[:-2]) if c in 動), None)
            if not lem and len(vn) > 4 and (vn[-3] == vn[-4]) and (vn[:-3] in 動):
                lem = vn[:-3]
        if lem:
            a = _受主.get(m.group('a'), m.group('a'))
            if m.group('be') in ('was', 'were'):
                v = 過.get(lem) or (lem + 'd' if lem.endswith('e') else lem[:-1] + 'ied' if lem.endswith('y') and lem[-2] not in 'aeiou' else lem + 'ed')
            else:
                複 = a in ('they', 'we', 'I', 'you') or ' and ' in a
                v = lem if 複 else {'have': 'has', 'do': 'does', 'go': 'goes'}.get(lem) or (lem + 'es' if re.search('(?:s|sh|ch|x|z|o)$', lem) else lem[:-1] + 'ies' if lem.endswith('y') and lem[-2] not in 'aeiou' else lem + 's')
            x = ' ' + m.group('x').strip() if m.group('x').strip() else ''
            to = ' ' + m.group('to').strip() if m.group('to') else ''
            s2 = f"{a} {v} {m.group('n')}{x}{to}{m.group('rest')}{m.group('p')}"
            s2 = s2[:1].upper() + s2[1:]
    return s2

def _過去形(w):
    w = w.lower()
    if w in ('was', 'were', 'had', 'did', 'got', 'gave', 'took', 'bought', 'sold', 'ate', 'lost', 'found', 'made', 'brought', 'put', 'spent', 'paid', 'left', 'kept', 'sent', 'won', 'ran', 'drove', 'read', 'cut', 'grew', 'threw', 'drank', 'broke'):
        return True
    if os.environ.get('實現性不規則過去', '1') != '0' and len(w) > 2 and (w in set(_語形()[2].values()) - {'read', 'put', 'cut', 'set', 'let', 'hit', 'cost', 'shut'}):
        return True
    return len(w) > 3 and w.endswith('ed') and (w not in _非動ed)
if __name__ == '__main__':
    例 = [('Janet planned to pick 4 tulips and 11 roses to make flower bouquets.', 'If she only used 11 of the flowers though, how many extra flowers did Janet pick?', True), ('He planned to cut each orange into 8 slices.', 'How many orange slices did Shayne make?', True), ('Barbara wants to divide 398 Biscuits among 11 friends.', 'How many Biscuits does each friend get?', False), ('Tom wants to buy 5 apples at $2 each.', 'How much change does he get from $20?', False), ('He plans to use 14 blocks to build a tower and 11 blocks to build a house.', 'How many blocks are left?', True), ('Aarav plans to clean 6 apartments in 2.5 hours.', 'If Aarav cleans 30 apartments at this same rate, how long will it take him?', False), ('Allan planned to bring 6 balloons and Jake brought 2 balloons to the park.', 'How many more balloons did Allan have than Jake in the park?', True), ('2 of the 20 kids did not go.', 'How many kids went?', False), ('He was going to buy 6 eggs, but bought 4 instead.', 'How many eggs did he buy?', True), ('A box can hold 12 cans.', 'How many boxes are needed?', False), ('She wanted to make other kids happy so she sent 66 of her gifts to the orphanage downtown.', 'How many gifts were left under their Christmas tree?', False), ('Mrs. Hilt wants to buy a television that regularly costs $600.', 'If the sale price is 20% off the regular price, what was the sale price?', False), ('Megan and her sister, Tara, wanted to buy a scooter for $26.', 'How much money did Tara have?', False), ('Fred washed cars over the weekend and now has 9 dollars and Jason did not work.', 'How much money do they have together now?', False)]
    for t, q, 期 in 例:
        r = 不進帳(t, q)
        print('OK ' if r[0] == 期 else 'XX ', r, '|', t)
    for t, 期 in [('Aaron happily had 188 cherry.', 'Aaron had 188 cherry.'), ('21 were taken by Frank from him.', 'Frank took 21 from him.'), ('12 apples were given to Mary by John.', 'John gave 12 apples to Mary.'), ('Now Patrick happily has 49 Banana.', 'Now Patrick has 49 Banana.'), ('He only had 5 apples.', 'He only had 5 apples.'), ('Sam, on Monday, bought 4 pens.', 'Sam bought 4 pens.'), ('15 cookies are eaten by them.', 'They eat 15 cookies.'), ('He daily eats 3 eggs.', 'He daily eats 3 eggs.')]:
        r = 插入被動正規(t)
        print('OK ' if r == 期 else 'XX ', t, '→', r)
