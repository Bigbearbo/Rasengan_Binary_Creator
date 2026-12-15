# -*- coding: utf-8 -*-
import os
import re
from fractions import Fraction
_會轉 = ('擁有', '裝', '得', '失', '移轉', '放入', '取出')

def 開():
    return os.environ.get('借吸附讀句', '1') not in ('0', 'false', 'False')

def _吸():
    import 吸附
    return 吸附

def 借讀(前文句們, 句):
    句 = (句 or '').strip()
    if not 句:
        return (None, '空句')
    if re.search('(?i)\\b(?:half|halves|third|thirds|quarter|quarters|fourth|fourths|fifths?|sixths?|eighths?|tenths?|percent|twice|times|each|every|per|double|triple)\\b|%|\\d/\\d', 句):
        return (None, '句裡有分數／倍數／每份：簡單句轉不出，照原本')
    if re.search('(?i)\\bfor (?!\\$|\\d|each\\b|every\\b|a total\\b|sale\\b|free\\b|later\\b|now\\b)(?:her|his|their|my|our|the|a|an|[A-Z])\\w*', 句):
        return (None, '替人做（for her mother）：持有歸誰不定，照原本')
    if re.search('(?i)\\b(?:is|are|was|were|been|being)\\s+\\w+(?:ed|en)\\b(?:\\s+(?:up|out|off|away|down|back))?\\s+by\\b', 句):
        return (None, '被動帶 by 施事（picked up by couriers）：方向不定，照原本')
    if re.search('(?i)\\b(?:fewer|less|than)\\b|\\bas (?:many|much)\\b', 句):
        return (None, '比較句（fewer／than）：簡單句轉不出，照原本')
    吸 = _吸()
    前文 = ' '.join((s.strip() for s in 前文句們 if s and s.strip()))
    try:
        前 = 吸.讀(前文) if 前文 else {'句們': []}
        r = 吸.讀((前文 + ' ' + 句).strip())
    except Exception as e:
        return (None, f'吸附例外 {type(e).__name__}')
    n0 = len(前.get('句們') or [])
    目標號 = set(range(n0, len(r.get('句們') or [])))
    if not 目標號:
        return (None, '吸附沒切出目標句')
    if set(r.get('讀不出的句號') or []) & 目標號:
        return (None, '吸附也讀不出')
    if r.get('指代未定'):
        return (None, '指代未定')
    事件們 = []
    for g in r.get('關係') or []:
        m = re.fullmatch('句(\\d+)', str(g.get('來源') or ''))
        if not m or int(m.group(1)) not in 目標號 or g.get('問'):
            continue
        if g.get('剩數') and (not g.get('未實現')):
            return (None, '吸附有數沒進事件')
        if g.get('概念') in ('擁有', '裝') and re.search('(?i)\\bmore\\b', 句):
            return (None, '持有句帶 more（比較，不是持有）')
        if g.get('概念') in ('擁有', '裝') and str(g.get('動') or '').lower() in ('is', 'are', 'was', 'were', 'be', 'been', 'am'):
            return (None, 'be 動詞描述（The driver is 42 years old）不是持有')
        if re.search('(?i)\\b(?:old|tall|long|wide|high|deep|away|far|heavy)\\b', str((g.get('槽') or {}).get('物') or '')):
            return (None, '量詞是年齡／尺寸描述，不是物品')
        if g.get('借出') or g.get('借入') or '交易物不明' in str(g.get('修飾') or ''):
            return (None, '借還／只有錢的交易：方向交事實表（轉移基底），不在這裡轉成加減')
        事件們.append({'概念': g.get('概念'), '槽': dict(g.get('槽') or {}), '實現': not g.get('未實現'), '證據': 句, '動': g.get('動')})
    if not 事件們:
        return (None, '目標句沒有事件')
    原數 = {Fraction(x.replace(',', '')) for x in re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?', 句)}
    原數 |= {Fraction(_數詞[w.lower()]) for w in re.findall('[A-Za-z]+', 句) if w.lower() in _數詞}
    for e in 事件們:
        try:
            if e['實現'] and Fraction(e['槽'].get('量')) not in 原數:
                return (None, '事件的量不在這句原文裡')
        except (TypeError, ValueError):
            return (None, '事件沒有量')
    動們 = {_原形(str(e.get('動') or '')) for e in 事件們}
    for v in _動詞們(句):
        if v not in 動們:
            return (None, f'動詞 {v} 沒進事件（只讀一半）')
    return (事件們, r)
_虛動 = {'is', 'are', 'was', 'were', 'be', 'been', 'being', 'am', 'has', 'have', 'had', 'do', 'does', 'did', 'will', 'would', 'can', 'could', 'should', 'may', 'might', 'must', 'shall', 'let', 'lets'}
_nlp = [None]

def _動詞們(句):
    try:
        if _nlp[0] is None:
            import spacy
            _nlp[0] = spacy.load('en_core_web_sm')
        doc = _nlp[0](句)
    except Exception:
        return {'?'} if re.search(',\\s*(?:and\\s+)?[a-z]+(?:s|ed)\\b', 句) else set()
    return {t.lemma_.lower() for t in doc if t.pos_ == 'VERB' and t.text.lower() not in _虛動 and (t.dep_ not in ('amod', 'acomp'))}

def _原形(w):
    w = w.lower().strip()
    if not w:
        return w
    try:
        if _nlp[0] is None:
            _動詞們('x')
        return _nlp[0](w)[0].lemma_.lower()
    except Exception:
        return w
_數詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_數詞.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'a dozen': 12, 'dozen': 12})

def _名(x, 全文, 人們):
    x = str(x)
    if '的' in x:
        a, b = x.split('的', 1)
        return f"{_名(a, 全文, 人們)}'s {b}"
    m = re.search(f'\\b({re.escape(x)})\\b', 全文, re.I)
    if x in 人們 or (m and m.group(1)[:1].isupper() and (not re.search(f'(?i)\\b(?:the|a|an) {re.escape(x)}\\b', 全文))):
        return m.group(1) if m and m.group(1)[:1].isupper() else x.capitalize()
    return f'the {x}'

def _物(x, n, 全文):
    x = str(x)
    if n == 1:
        return x
    詞 = x.split()
    頭 = 詞[-1]
    for 形 in (頭 + 'es', 頭 + 's', 頭[:-1] + 'ies' if 頭.endswith('y') else None):
        if 形 and re.search(f"\\b{re.escape(' '.join(詞[:-1] + [形]))}\\b", 全文, re.I):
            return ' '.join(詞[:-1] + [形])
    if re.search(f'\\b{re.escape(x)}\\b', 全文, re.I):
        return x
    return ' '.join(詞[:-1] + [頭 + ('es' if re.search('(?:s|x|z|ch|sh)$', 頭) else 's')])

def _數(v):
    try:
        f = Fraction(v)
    except (TypeError, ValueError):
        return None
    return str(int(f)) if f.denominator == 1 and f > 0 else None

def 成句(事件們, 全文, 人們=()):
    人們 = set(人們 or ())
    out = []
    for e in 事件們:
        if not e['實現']:
            continue
        c, s = (e['概念'], e['槽'])
        if c not in _會轉:
            return None
        n = _數(s.get('量'))
        if n is None or not s.get('物'):
            return None
        X = _物(s['物'], Fraction(n), 全文)
        N = lambda k: _名(s[k], 全文, 人們) if s.get(k) else None
        P = N('主')
        if c == '擁有' and P:
            out.append(f'{P} had {n} {X}.')
        elif c == '裝' and P:
            out.append(f'There were {n} {X} in {P}.')
        elif c == '得' and P:
            out.append(f'{P} got {n} more {X}.')
        elif c == '失' and P:
            out.append(f'{P} lost {n} {X}.')
        elif c == '移轉':
            G, R = (N('給者'), N('收者'))
            if G and R:
                out.append(f'{G} gave {n} {X} to {R}.')
            elif R:
                return None
            elif G:
                out.append(f'{G} lost {n} {X}.')
            else:
                return None
        elif c == '放入':
            C = N('終點')
            if not (P and C) or P == C:
                return None
            out.append(f'{P} put {n} {X} into {C}.')
        elif c == '取出':
            C = N('起點')
            if P and C and (P != C):
                out.append(f'{P} took {n} {X} out of {C}.')
            elif P and P.startswith('the '):
                out.append(f'{P[0].upper() + P[1:]} lost {n} {X}.')
            else:
                return None
        else:
            return None
    return [s[0].upper() + s[1:] for s in out]
_分數字 = {'half': Fraction(1, 2), 'a half': Fraction(1, 2), 'one half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), 'two thirds': Fraction(2, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'one fourth': Fraction(1, 4), 'three quarters': Fraction(3, 4), 'three fourths': Fraction(3, 4), 'a fifth': Fraction(1, 5), 'one fifth': Fraction(1, 5), 'two fifths': Fraction(2, 5), 'one sixth': Fraction(1, 6), 'one eighth': Fraction(1, 8), 'three eighths': Fraction(3, 8), 'one tenth': Fraction(1, 10)}

def _前文帳(前句們):
    try:
        r = _吸().讀(' '.join(前句們)) if 前句們 else {'關係': []}
    except Exception:
        return {}
    帳, 動過 = ({}, set())
    for g in r.get('關係') or []:
        s = g.get('槽') or {}
        if g.get('問') or g.get('未實現'):
            continue
        if g.get('概念') in ('擁有', '裝') and s.get('物') and (s.get('量') is not None):
            帳.setdefault(s['物'], []).append((s.get('主'), Fraction(s['量'])))
        elif s.get('物'):
            動過.add(s['物'])
    return {k: v for k, v in 帳.items() if k not in 動過}

def _補物(句, 物們, 全文):
    if len(物們) != 1:
        return None
    物 = next(iter(物們))

    def 填(m):
        n = m.group('n')
        X = _物(物, Fraction(_數(n) or 2), 全文)
        return f"{m.group('pre')}{n} {m.group('more') or ''}{X}"
    新 = re.sub('(?P<pre>\\b(?:all |another )?)(?P<n>\\d+) ?(?P<more>(?:more |fewer |less )?)(?:of (?:them|those|these)\\b ?)?(?=$|[.,;]| (?:and|but|to|from|on|in|at|for|with|by|than|after|before|during)\\b)', lambda m: 填(m).rstrip() + ' ', 句)
    新 = re.sub('\\s{2,}', ' ', 新).replace(' .', '.').replace(' ,', ',').strip()
    return 新 if 新 != 句 else None

def _分數換量(句, 帳):
    m = re.search('(?i)\\b(' + '|'.join(sorted(map(re.escape, _分數字), key=len, reverse=True)) + ') of (?:them|those|these)\\b', 句)
    if not m or len(帳) != 1:
        return None
    物, 值們 = next(iter(帳.items()))
    if len({v for _, v in 值們}) != 1 or len(值們) != 1:
        return None
    n = 值們[0][1] * _分數字[m.group(1).lower()]
    if n.denominator != 1 or n <= 0:
        return None
    return 句[:m.start()] + f"{int(n)} {_物(物, n, 句 + ' ' + 物 + 's')}" + 句[m.end():]

def 借成句(前句們, 句, 全文, 呼叫物們=()):
    試們 = [(句, '')]
    if re.search('(?i)\\bof (?:them|those|these)\\b', 句) and os.environ.get('借讀_分數換量', '1') != '0':
        新 = _分數換量(句, _前文帳(前句們))
        if 新:
            試們.append((新, f'〔分數換量〕{新}'))
    if os.environ.get('借讀_補物', '1') != '0':
        物們 = set(呼叫物們 or ()) or set(_前文帳(前句們))
        新 = _補物(句, 物們, 全文)
        if 新:
            試們.append((新, f'〔補物〕{新}'))
    因 = '吸附讀不出'
    for t, 說 in 試們:
        事件們, r = 借讀(前句們, t)
        if not 事件們:
            因 = r if isinstance(r, str) else 因
            continue
        新句們 = 成句(事件們, 全文 + ' ' + t, r.get('人們') or ())
        if 新句們 is None:
            因 = '有不會轉的概念'
            continue
        return (新句們, 說)
    return (None, 因)
_讀不懂 = re.compile('^(?:第 ?\\d+ ?句讀不出|沒有可讀的句子|問句讀不出所求|問句的條件讀不出|問句尾巴看不懂|所求動詞沒有同單位的量)')
_要有丟失 = re.compile('^(?:資訊丟失（交付檢查）|.+ 沒有 .+ 的帳$|沒有 .+ 的帳$)')
_出口中 = []

def _讀不懂類(r):
    因 = str(r.get('拒因') or '')
    if _讀不懂.match(因):
        return True
    過 = ' '.join(map(str, r.get('過程') or []))
    return bool(_要有丟失.match(因) and re.search('句讀不出', 因 + ' ' + 過))

def _問句(問句, 全文, 前句們):
    if re.search('(?i)\\b(?:if|when|after|before|would|will|could)\\b', 問句):
        return None
    if not re.match("(?i)^how many [a-z ]+? (?:(?:does|do|did) [A-Za-z' ]+? (?:have|has|keep|hold)|(?:are|were) (?:there )?(?:in|on|inside) [a-z' ]+?)(?: now| left)?\\s*\\?$", 問句.strip()):
        return None
    if re.search('(?i)\\bfor (?:her|his|their|my|our)\\b|\\b(?:of )?(?:her|his|their) own\\b|\\bown(?:s|ed)?\\b', ' '.join(前句們)):
        return None
    try:
        r = _吸().讀(' '.join(前句們 + [問句]))
    except Exception:
        return None
    問們 = [g for g in r.get('關係') or [] if g.get('問')]
    if len(問們) != 1 or 問們[0].get('概念') not in ('擁有', '裝'):
        return None
    s = 問們[0].get('槽') or {}
    if not (s.get('主') and s.get('物')):
        return None
    人們 = set(r.get('人們') or ())
    P, X = (_名(s['主'], 全文, 人們), _物(s['物'], Fraction(2), 全文))
    if 問們[0]['概念'] == '裝':
        return f'How many {X} are there in {P} now?'
    return f'How many {X} does {P} have now?'

def 讀解出口(q, r, 解):
    if not 開() or _出口中 or (not isinstance(r, dict)) or (r.get('status') == 'ok') or (not _讀不懂類(r)):
        return r
    import 英文讀解 as ER
    try:
        句們 = list(ER._前切(q)[1])
    except Exception:
        return r
    if len(句們) < 2:
        return r
    身, 問 = (句們[:-1], 句們[-1])
    因 = str(r.get('拒因') or '')
    過 = [str(x) for x in r.get('過程') or []] + [因]
    壞 = {m.group(1).strip().rstrip('.') for x in 過 for m in re.finditer('句讀不出[^：]*：(.+?)(?:$|（)', x)}
    if 因.startswith('沒有可讀的句子'):
        壞 = {t.strip().rstrip('.') for t in 身}
    w = ER._末w[0]
    呼叫物們 = {k[1] for k in getattr(getattr(w, '帳', None), '帳', {}) or {}} if w is not None else set()
    全文 = ' '.join(句們)
    新身, 說 = ([], [])
    for t in 身:
        if t.strip().rstrip('.') in 壞:
            新句們, s = 借成句(新身, t, 全文, 呼叫物們)
            if 新句們 is not None:
                新身 += 新句們
                說.append(f"{t.rstrip('.')} → {' '.join(新句們) or '（未實現，不動帳）'}{('；' + s if s else '')}")
                continue
        新身.append(t)
    新問 = 問
    if re.match('^(?:問句讀不出所求|問句的條件讀不出|問句尾巴看不懂|所求動詞沒有同單位的量)', 因) and (not re.search('(?i)\\b(?:fewer|more|less|than|times|twice|half|each|per|every|as many|as much)\\b', ' '.join(身))):
        q2 = _問句(問, 全文, 身)
        if q2:
            新問 = q2
            說.append(f"問句 {問.rstrip('?')} → {q2}")
    if not 說:
        return r
    _出口中.append(1)
    try:
        r2 = 解(' '.join(新身 + [新問]))
    finally:
        _出口中.pop()
    if not (isinstance(r2, dict) and r2.get('status') == 'ok'):
        return r
    r2 = dict(r2)
    r2['借讀'] = '；'.join(說)
    r2['過程'] = [f"（吸附借讀出口：原拒「{因[:60]}」→ {r2['借讀']}）"] + list(r2.get('過程') or [])
    return r2

def 樹改寫(題文, 缺句們, 表=''):
    if not 開() or not 缺句們:
        return (None, '無缺句')
    呼叫物們 = set(re.findall('名 物\\d+ = ([^;]+?) ;', 表 or ''))
    新題 = 題文
    說 = []
    for c in 缺句們:
        子, 整 = (str(c.get('子句') or '').strip(), str(c.get('句') or '').strip())
        if not 子 or 子 != 整 or 子 not in 新題 or 子.endswith('?'):
            return (None, '缺的是子句不是整句')
        前文 = 新題[:新題.index(子)]
        前句們 = re.split('(?<=[.!?])\\s+', 前文.strip()) if 前文.strip() else []
        新句們, s = 借成句(前句們, 子, 題文, 呼叫物們)
        if not 新句們:
            return (None, s if 新句們 is None else '吸附只讀到未實現')
        新題 = 新題.replace(子, ' '.join(新句們), 1)
        說.append(f"{子} → {' '.join(新句們)}{('；' + s if s else '')}")
    return (新題, '；'.join(說))
