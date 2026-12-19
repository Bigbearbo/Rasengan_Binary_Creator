# -*- coding: utf-8 -*-
import os
import re
import 題文正規
_我 = 'A1線第七十八任'

def 開(名=''):
    if os.environ.get('A1七八') == '0':
        return False
    return not 名 or os.environ.get(f'A1七八{名}') != '0'

def _ER():
    import 英文讀解 as ER
    return ER

def _原題():
    import sys
    f, q = (sys._getframe(1), None)
    while f is not None:
        if f.f_code.co_name == '解' and f.f_globals.get('__name__') == '英文讀解' and isinstance(f.f_locals.get('q'), str):
            q = f.f_locals['q']
        f = f.f_back
    return q or ''
_段 = ('morning', 'afternoon', 'evening', 'night', 'noon')
_日 = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'weekend')
_時詞 = '|'.join(_段 + _日) + '|tonight'
_尾RX = re.compile(f'(?:(?:in|during) the |this |that |on |at |last |on the )?(?P<k>{_時詞})s?')
_時RX = re.compile(f'(?i)\\b(?P<k>{_時詞})s?\\b')
_數RX = re.compile('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?![\\d])')

def _類(k):
    k = 'night' if k == 'tonight' else k
    return (k, '段' if k in _段 else '日')

def _事時(身, 數, 類):
    位 = [m for m in _數RX.finditer(身) if m.group(0).replace(',', '') == 數]
    if len(位) != 1:
        return '?'
    m = 位[0]
    全數 = list(_數RX.finditer(身))
    後 = 身[m.end():]
    切 = re.search('[,;.!?]| and |(?<![\\w.])\\d', 後)
    後 = 後[:切.start()] if 切 else 後
    前界 = max([0] + [x.end() for x in 全數 if x.end() <= m.start()] + [i + 1 for i, c in enumerate(身[:m.start()]) if c in '.!?'])
    前 = 身[前界:m.start()]
    for 段 in (後,):
        ts = [_類(t.group('k').lower()) for t in _時RX.finditer(段)]
        ts = [k for k, c in ts if c == 類]
        if ts:
            return ts[0]
    ts = [k for k, c in (_類(t.group('k').lower()) for t in _時RX.finditer(前)) if c == 類]
    return ts[-1] if ts else None

def 時段挑(w, 篩, 尾):
    if not 開('時段') or len(篩) < 2:
        return (篩, None)
    m = _尾RX.fullmatch(尾.strip().lower())
    if not m:
        return (篩, None)
    鍵, 類 = _類(m.group('k'))
    q = _原題()
    句 = [x for x in 題文正規.切句(q.strip(), '舊') if x]
    if len(句) < 2:
        return (篩, None)
    身 = ' '.join(句[:-1])
    字 = getattr(w, '字', {})
    時們 = []
    for e in 篩:
        數們 = [str(字[k]).replace(',', '') for k in e.get('量', {}) if k != 1 and k in 字]
        if len(數們) != 1:
            return (篩, None)
        時們.append(_事時(身, 數們[0], 類))
    if '?' in 時們:
        return (篩, None)
    if all((t is None for t in 時們)) or all((t == 鍵 for t in 時們)):
        return (篩, None)
    留 = [e for e, t in zip(篩, 時們) if t == 鍵]
    if 留 and all((t is not None for t in 時們)):
        if getattr(w, '時段字', None):
            w.時段字 = set()
        略 = {k for e, t in zip(篩, 時們) if t != 鍵 for k in e.get('量', {}) if k != 1}
        w.承諾字 = getattr(w, '承諾字', set()) | 略
        for k in sorted(略, key=str):
            w.寫(f'短句：（A1七八 時段挑：{字.get(k, k)} 是別的時段的量，問 {鍵} 用不到）')
        return (留, f"（A1七八 時段挑：問句尾巴「{尾.strip()}」挑時段 {鍵}，只加這 {len(留)} 筆；其他筆是 {'、'.join(sorted({t for t in 時們 if t != 鍵}))}）")
    raise _ER().拒(f'A1七八 時段挑：問句尾巴「{尾.strip()}」挑時段，但各筆的時段 {時們} 對不清')

def 問時段不合(問, 陳文):
    if not 開('時段'):
        return False
    m = _時RX.search(問)
    if not m:
        return False
    鍵, 類 = _類(m.group('k').lower())
    if 類 != '段':
        return False
    陳 = {_類(t.group('k').lower()) for t in _時RX.finditer(陳文)}
    同類 = {k for k, c in 陳 if c == 類}
    return bool(同類) and 鍵 not in 同類
_不均RX = re.compile('(?i)\\b(?:gives?|giving|gave|hands?|handed|saves?|saved|keeps?|kept)\\s+(?:the\\s+)?(?:most|more|less|fewer|least|extra|biggest|largest|smallest)\\s+(?:to|for)\\b|\\b(?:unequally|unevenly|not equally|not evenly|different (?:amounts|numbers))\\b')

def 不均分(q):
    if not 開('不均'):
        return False
    句 = [x for x in 題文正規.切句((q or '').strip(), '舊') if x]
    return len(句) >= 2 and bool(_不均RX.search(' '.join(句[:-1]))) and bool(re.search('(?i)\\beach\\b|\\bper\\b', 句[-1]))

def 守(q, r):
    if not isinstance(r, dict) or r.get('status') != 'ok':
        return r
    句 = [x for x in 題文正規.切句((q or '').strip(), '舊') if x]
    if 不均分(q) or 不均分(_原題()):
        因 = 'A1七八 不均：題中說分得不平均（gives the most／more to／unequally），不能用平分答 each'
    elif 開('時段') and len(句) >= 2 and 問時段不合(句[-1], ' '.join(句[:-1])):
        因 = 'A1七八 時段：問句問的時段，陳述裡沒有（陳述只有別的時段）'
    else:
        return r
    return {'status': 'refuse', '路由': r.get('路由', '英文讀解'), 'value': None, '推測': False, '拒因': 因, '過程': [*[x for x in r.get('過程', []) if not str(x).startswith('答：')], f"沒答：{因}（原答 {r.get('value')}）"]}
_歸屬RX = re.compile('(?i)^how much (?:money )?did (?:they|he|she|we|you|[A-Z][a-z]+) (?P<v>earn|make|get) (?:by|from) (?P<g>[a-z]+?)ing\\b[^?]*\\?$')
_前比RX = re.compile('(?i)^how many more (?P<x>[a-z]+) (?:are|were|is|was) (?P<loc>[a-z ]+?) now than (?:there (?:were|was) |they were )?before (?P<e>(?:the |that |this )?[a-z ]+?)\\?$')
_名RX = re.compile('\\b([A-Z][a-z]+)\\b')
_非名 = {'Last', 'The', 'Then', 'At', 'After', 'Now', 'On', 'In', 'He', 'She', 'They', 'If', 'How', 'This', 'That', 'A', 'An', 'Each', 'Every', 'When'}

def _乾淨(r):
    return isinstance(r, dict) and r.get('status') == 'ok' and (not r.get('推測')) and (r.get('value') is not None) and (r['value'] > 0) and (not any(('【推測】' in str(x) for x in r.get('過程', ()))))

def _改歸屬(身, 問):
    m = _歸屬RX.match(問)
    if not m:
        return None
    g = m.group('g').lower()
    候 = {g, g + 'e'} | ({g[:-1]} if len(g) > 3 and g[-1] == g[-2] else set())
    人 = set()
    for 句 in 題文正規.切句(身, '舊無問號'):
        for n in _名RX.finditer(句):
            if n.group(1) in _非名:
                continue
            後 = 句[n.end():]
            if re.match('\\s+(?:' + '|'.join((re.escape(c) for c in 候)) + ')(?:ed|d|s|es)\\b', 後):
                人.add(n.group(1))
    if len(人) != 1:
        return None
    return f"How much money did {人.pop()} {m.group('v').lower()}?"

def _改前比(身, 問):
    m = _前比RX.match(問)
    if not m:
        return None
    x, e = (m.group('x').lower(), m.group('e').strip())
    幹 = x[:-3] if x.endswith('ren') else x[:-1] if x.endswith('s') else x
    中 = []
    for 句 in 題文正規.切句(身, '舊無問號'):
        if not re.search(f'(?i)\\b(?:at|after|during) {re.escape(e)}\\b', 句):
            continue
        for v in re.finditer(f'(?i)\\b(?:some|a few|several)(?: more)? {re.escape(幹)}\\w* (?P<vp>[a-z]+(?: (?:onto|into|on|off|in|out|up|down|away|back|aboard)\\b)?(?: (?:the|a) [a-z]+)?)', 句):
            中.append(v.group('vp'))
    if len(中) != 1:
        return None
    return f'How many {x} {中[0]} at {e}?'

def 救(q, 讀):
    if not 開():
        return None
    句 = [x for x in 題文正規.切句((q or '').strip(), '舊') if x]
    if len(句) < 2:
        return None
    身, 問 = (' '.join(句[:-1]), 句[-1])
    for 名, f, 說 in (('歸屬', _改歸屬, '歸屬改寫'), ('前比', _改前比, '事件前比改寫')):
        if not 開(名):
            continue
        q問 = f(身, 問)
        if not q問:
            continue
        r = 讀(身 + ' ' + q問)
        if _乾淨(r):
            return dict(r, 過程=list(r['過程']) + [f'（A1七八 {說}：{問} → {q問}）'])
    return None
_等給RX = re.compile('\\bneeds? to (?:give|pay|lend|hand|transfer|send|pass|move)\\b[^?]*\\b(?:so (?:that )?|to make |for )[^?]*\\b(?:same|equal|as many|as much)\\b')

def 等給守門(qs, ask_norm):
    if not 開('等給'):
        return None
    if _等給RX.search(qs.lower()) and re.match('\\s*have\\(', ask_norm) and (not re.search('sub\\(|add\\(|div\\(|mul\\(|give|transfer|change', ask_norm)):
        return '所求守門（A1七八 等給）：問要給多少才相等，所求卻是某人現有量'
    return None

def 所求有式(求, 行們, v):
    if not 開('式解') or not 求:
        return False
    if not any((str(x).startswith('等式：') for x in 行們)):
        return False
    for x in 行們:
        m = re.match(f'短句：{re.escape(求)} = (?P<r>[^（]+)', str(x))
        if m:
            r = m.group('r')
            return bool(re.search('(?<![A-Za-z])(?!A\\b|I\\b)[A-Z](?![A-Za-z])', r)) and (not re.search(f'(?<![\\d.]){re.escape(str(v))}(?![\\d.])', r))
    return False
