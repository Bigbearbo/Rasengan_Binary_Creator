# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
import 題文正規
from 題文正規 import _式, _數式, 切句, 過去式
_擴充檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '題文正規_擴充.json')
_擴充表 = None

def 載() -> dict:
    global _擴充表
    if _擴充表 is None:
        with open(_擴充檔, encoding='utf-8') as f:
            _擴充表 = json.load(f)
    return _擴充表
_動原表 = None

def _ing還原(w: str, 覆寫表: dict) -> str:
    global _動原表
    wl = w.lower()
    if wl in 覆寫表:
        return 覆寫表[wl]
    if _動原表 is None:
        _動原表 = set()
        try:
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '語形', '語形表.json')
            with open(p, encoding='utf-8') as f:
                _動原表 = set(json.load(f).get('動詞原形') or [])
        except Exception:
            pass
    if not wl.endswith('ing') or len(wl) <= 4:
        return wl
    幹 = wl[:-3]
    候 = []
    if 幹.endswith('y') and len(幹) >= 2:
        候.append(幹[:-1] + 'ie')
    if len(幹) >= 2 and 幹[-1] == 幹[-2]:
        候.append(幹[:-1])
    候.extend([幹 + 'e', 幹])
    for c in 候:
        if c in _動原表:
            return c
    return 幹

def 倒裝時序(q: str) -> str:
    表 = 載().get('倒裝時序') or {}
    前導 = 表.get('前導詞') or []
    覆寫 = 表.get('ing原形') or {}
    if not 前導 or not re.search('\\bdid\\b', q):
        return q
    前式 = _式(前導)
    句們 = 切句(q)
    改 = False
    for i, s in enumerate(句們):
        m1 = re.match(f'^(?:{前式}) (?P<v1>[a-z]+ing) (?P<r1>[^.?!]+?),? did (?P<subj>[A-Z][a-z]+) (?P<v2>[a-z]+) (?P<r2>[^.?!]+?)(?P<p>[.!])$', s)
        if m1:
            v1_past = 過去式(_ing還原(m1['v1'], 覆寫))
            v2_past = 過去式(m1['v2'])
            句們[i] = f"First, {m1['subj']} {v1_past} {m1['r1']}. Then {m1['subj']} {v2_past} {m1['r2']}{m1['p']}"
            改 = True
            continue
        m2 = re.match(f'^(?:{前式}) (?P<s1>[A-Z][a-z]+) (?P<r1>[^.?!]+?),? did (?P<s2>[A-Z][a-z]+) (?P<v2>[a-z]+) (?P<r2>[^.?!]+?)(?P<p>[.!])$', s)
        if m2:
            v2_past = 過去式(m2['v2'])
            句們[i] = f"First, {m2['s1']} {m2['r1']}. Then {m2['s2']} {v2_past} {m2['r2']}{m2['p']}"
            改 = True
            continue
    return ' '.join(句們) if 改 else q

def 倍數加減尾句(q: str) -> str:
    表 = 載().get('倍數加減尾句') or {}
    動, 倍, 加, 減 = (表.get(k) or [] for k in ('動詞', '倍詞', '加詞', '減詞'))
    if not (動 and 倍 and (加 or 減)) or ' as ' not in q:
        return q
    動式 = _式(動)
    倍式 = f'(?:{_式(倍)}|\\d+(?:\\.\\d+)? times)'
    加減式 = _式(加 + 減)
    加集 = {w.lower() for w in 加}
    句們 = 切句(q)
    改 = False
    for i, s in enumerate(句們):
        m = re.match(f'^(?P<s1>[A-Z][a-z]+) (?P<v>{動式}) (?P<m>{倍式}) as (?P<mm>many|much) (?P<x>[a-z]+(?: [a-z]+)?) as (?P<s2>[A-Z][a-z]+),? (?P<op>{加減式}) (?P<d>\\d+(?:\\.\\d+)?)(?: (?:more|fewer|less))?(?P<p>[.!])$', s)
        if m:
            if m['op'].lower() in 加集:
                詞 = 'more'
            else:
                詞 = 'fewer' if m['mm'] == 'many' else 'less'
            句們[i] = f"{m['s1']} {m['v']} {m['d']} {詞} than {m['m']} as {m['mm']} {m['x']} as {m['s2']}{m['p']}"
            改 = True
    return ' '.join(句們) if 改 else q

def 人數列舉展開(q: str) -> str:
    表 = 載().get('人數列舉展開') or {}
    詞對 = 表.get('人數詞對') or {}
    序 = 表.get('序數詞') or []
    動 = 表.get('動詞') or []
    if not (詞對 and 序 and 動) or (', and ' not in q and ' and ' not in q):
        return q
    人式 = _式(list(詞對))
    動式 = _式(動)
    句們 = 切句(q)
    改 = False
    for i, s in enumerate(句們):
        m = re.match(f'^(?P<n>\\d+) (?P<who>{人式}) (?P<v>{動式}) (?P<nums>\\d+(?:\\.\\d+)?(?:,\\s*\\d+(?:\\.\\d+)?)*,?\\s+and\\s+\\d+(?:\\.\\d+)?) (?P<obj>[a-z]+(?: [a-z]+)?)(?P<p>[.!])$', s)
        if not m:
            continue
        n = int(m['n'])
        nums = re.findall('\\d+(?:\\.\\d+)?', m['nums'])
        if n != len(nums) or n < 2 or n > len(序):
            continue
        單 = 詞對.get(m['who'].lower())
        if not 單:
            continue
        句們[i] = ' '.join((f"The {序[k]} {單} {m['v']} {val} {m['obj']}{m['p']}" for k, val in enumerate(nums)))
        改 = True
    return ' '.join(句們) if 改 else q

def _是單複對(單: str, 複: str) -> bool:
    s, p = (單.lower(), 複.lower())
    if p == s + 's' or p == s + 'es':
        return True
    if s.endswith('y') and p == s[:-1] + 'ies':
        return True
    return False

def 單件屬性轉每件(q: str) -> str:
    表 = 載().get('單件屬性轉每件') or {}
    動 = 表.get('動詞') or []
    總 = 表.get('總計詞') or []
    if not (動 and 總):
        return q
    動式 = _式(動)
    總式 = _式(總)
    句們 = 切句(q)
    if len(句們) < 2:
        return q
    改 = False
    if len(句們) == 2:
        m0 = re.match(f'^(?:A|An) (?P<x>[a-z]+) (?P<v>{動式}) (?P<m>\\d+(?:\\.\\d+)?) (?P<y>[a-z]+(?: [a-z]+)?)\\.$', 句們[0])
        m1 = re.match(f'^How many (?P<y>[a-z]+(?: [a-z]+)?) do (?P<n>\\d+) (?P<xs>[a-z]+) have (?:{總式})\\?$', 句們[1])
        if m0 and m1 and (m0['y'].lower() == m1['y'].lower()) and _是單複對(m0['x'], m1['xs']):
            return f"There are {m1['n']} {m1['xs']}. Each {m0['x']} {m0['v']} {m0['m']} {m0['y']}. How many {m0['y']} are there in total?"
    for i in range(len(句們) - 1):
        ma = re.match('^There (?:are|were) (?P<n>\\d+) (?P<xs>[a-z]+)\\.$', 句們[i])
        if not ma:
            continue
        xs = ma['xs']
        nxt = 句們[i + 1]
        mb = re.match(f'^(?:A|An) (?P<x>[a-z]+) (?P<v>{動式}) (?P<m>\\d+(?:\\.\\d+)?) (?P<y>[a-z]+(?: [a-z]+)?)\\.$', nxt)
        if mb and _是單複對(mb['x'], xs):
            句們[i + 1] = f"Each {mb['x']} {mb['v']} {mb['m']} {mb['y']}."
            改 = True
            continue
        mc = re.match(f'^The (?P<xs2>[a-z]+) (?:have|had) (?P<m>\\d+(?:\\.\\d+)?) (?P<y>[a-z]+(?: [a-z]+)?) each\\.$', nxt)
        if mc and mc['xs2'].lower() == xs.lower():
            x_sg = xs[:-2] if xs.endswith('es') and len(xs) > 3 and (xs[-3] in 'sxz') else xs[:-1] if xs.endswith('s') else xs
            if _是單複對(x_sg, xs):
                句們[i + 1] = f"Each {x_sg} has {mc['m']} {mc['y']}."
                改 = True
                continue
    return ' '.join(句們) if 改 else q

def 長寬差正規(q: str) -> str:
    位 = (載().get('長寬差正規') or {}).get('單位') or []
    if not 位 or 'width' not in q.lower() or 'length' not in q.lower():
        return q
    位式 = _式(位)
    句們 = 切句(q)
    改 = False
    for i, s in enumerate(句們):
        m1 = re.match(f'^(?:Its|The) length is (?P<d>\\d+(?:\\.\\d+)?) (?P<u>{位式}) more than (?:its|the) width(?P<p>[.!])$', s)
        if m1:
            句們[i] = f"The length is {m1['d']} {m1['u']} longer than the width{m1['p']}"
            改 = True
            continue
        m2 = re.match(f'^(?:Its|The) width is (?P<d>\\d+(?:\\.\\d+)?) (?P<u>{位式}) less than (?:its|the) length(?P<p>[.!])$', s)
        if m2:
            句們[i] = f"The width is {m2['d']} {m2['u']} shorter than the length{m2['p']}"
            改 = True
            continue
    return ' '.join(句們) if 改 else q

def 載具進出句(q: str) -> str:
    表 = 載().get('載具進出句') or {}
    載具, 客詞, 持動, 下動, 上動 = (表.get(k) or [] for k in ('載具', '客詞', '持有動', '下車動', '上車動'))
    佔動 = 表.get('佔用動') or []
    容詞 = 表.get('容詞') or []
    容式 = _式(容詞) if 容詞 else ''
    if not (載具 and 客詞 and 下動 and 上動):
        return q
    載式 = _式(載具)
    客式 = _式(客詞)
    持式 = _式(持動)
    下式 = _式(下動)
    上式 = _式(上動)
    佔式 = _式(佔動) if 佔動 else ''
    數式 = _數式()
    句們 = 切句(q)
    if len(句們) < 2:
        return q
    找到載 = sorted({m.group(0).lower() for m in re.finditer(f'\\b(?:{載式})\\b', q.lower())})
    if len(找到載) != 1:
        return q
    V = 找到載[0]
    複尾 = 表.get('複合名尾') or []
    if 複尾 and re.search(f'\\b{re.escape(V)} (?:{_式(複尾)})\\b', q, re.I):
        return q
    改 = False
    for i, s in enumerate(句們):
        m0 = re.match(f'^There (?:are|were) (?P<n>{數式}) (?P<p>{客式}|{容式}) on (?:a|an|the) {re.escape(V)}\\.$', s, re.I)
        if m0:
            句們[i] = f"A {V} has {m0['n']} {m0['p']}."
            改 = True
            continue
        m0b = re.match(f'^(?:A|An|The) {re.escape(V)} (?:{持式}) (?P<n>{數式}) (?P<p>{客式})\\.$', s, re.I)
        if m0b:
            句們[i] = f"A {V} has {m0b['n']} {m0b['p']}."
            改 = True
            continue
        if 佔式 and 容式:
            mo = re.match(f'^(?:{客式}) (?:{佔式}) (?P<n>{數式}) (?P<p>{容式})\\.$', s, re.I)
            if mo:
                句們[i] = f"The {V} loses {mo['n']} {mo['p']}."
                改 = True
                continue
        m1 = re.match(f'^(?:[A-Z][a-z]+(?: [a-z]+){{0,3}}, )?(?P<n1>{數式}) (?P<p1>{客式}) (?P<v1>{下式}|{上式})(?: (?:the|a) {re.escape(V)})? and (?P<n2>{數式}) (?P<p2>{客式}) (?P<v2>{下式}|{上式})(?: (?:the|a) {re.escape(V)})?\\.$', s, re.I)
        if m1 and m1['p1'].lower() == m1['p2'].lower():
            d1 = 'loses' if m1['v1'].lower() in {w.lower() for w in 下動} else 'gets'
            d2 = 'loses' if m1['v2'].lower() in {w.lower() for w in 下動} else 'gets'
            句們[i] = f"The {V} {d1} {m1['n1']} {m1['p1']}. The {V} {d2} {m1['n2']} {m1['p2']}."
            改 = True
            continue
        m2 = re.match(f'^(?:[A-Z][a-z]+(?: [a-z]+){{0,3}}, )?(?P<n>{數式}) (?P<p>{客式}) (?P<v>{下式}|{上式})(?: (?:the|a) {re.escape(V)})?\\.$', s, re.I)
        if m2:
            d = 'loses' if m2['v'].lower() in {w.lower() for w in 下動} else 'gets'
            句們[i] = f"The {V} {d} {m2['n']} {m2['p']}."
            改 = True
            continue
        mq = re.match(f'^How many (?P<p>{客式}) are on the {re.escape(V)}(?P<tail> now| left)?\\?$', s, re.I)
        if mq:
            句們[i] = f"How many {mq['p']} does the {V} have{mq['tail'] or ''}?"
            改 = True
            continue
        mq2 = re.match(f'^How many (?P<p>{容式}) are left\\?$', s, re.I) if 容式 else None
        if mq2:
            句們[i] = f"How many {mq2['p']} does the {V} have left?"
            改 = True
            continue
    原們 = 切句(q)
    for a, b in zip(原們[:-1], 句們[:-1]):
        if a == b and re.search('\\d|\\b(?:all|every)\\b', a, re.I) and (not re.match(f'^(?:A|An|The) {re.escape(V)} (?:has|had)\\b', a, re.I)):
            return q
    return ' '.join(句們) if 改 else q

def 時段頻率尾句(q: str) -> str:
    表 = 載().get('時段頻率尾句') or {}
    單位 = 表.get('時段單位') or []
    持續 = 表.get('持續動') or []
    if not (單位 and 持續):
        return q
    位式 = _式(單位)
    持式 = _式(持續)
    句們 = 切句(q)
    if len(句們) < 2:
        return q
    if len(句們) == 2:
        m0 = re.match(f'^Each (?P<item>[a-z]+(?: [a-z]+)?) (?:{持式}) (?P<m>\\d+(?:\\.\\d+)?) (?P<u>{位式})\\.$', 句們[0])
        m1 = re.match(f'^How many (?P<u>{位式}) do (?P<k>\\d+) (?P<items>[a-z]+(?: [a-z]+)?) (?:{持式})(?: in total| altogether)?\\?$', 句們[1])
        if m0 and m1 and (m0['u'].lower() == m1['u'].lower()):
            return f"There are {m1['k']} {m1['items']}. Each {m0['item']} has {m0['m']} {m0['u']}. How many {m0['u']} are there in total?"
    if len(句們) == 2:
        ma = re.match(f'^(?P<head>[A-Z][a-z]+ [a-z]+) for (?P<m>\\d+(?:\\.\\d+)?) (?P<u1>{位式}) every (?P<u2>{位式})\\.$', 句們[0])
        mb = re.match(f'^How many (?P<u1>{位式}) (?P<qmid>does [A-Za-z]+ [a-z]+)(?: in total| altogether)? in (?P<k>\\d+) (?P<u2p>{位式})\\?$', 句們[1])
        if ma and mb and (ma['u1'].lower() == mb['u1'].lower()) and _是單複對(ma['u2'], mb['u2p']):
            return f"{ma['head']} {ma['m']} {ma['u1']} every {ma['u2']} for {mb['k']} {mb['u2p']}. How many {mb['u1']} {mb['qmid']}?"
    if any((re.search(f'\\b{re.escape(w)}\\b', 句們[-1].lower()) for w in 表.get('前量問詞') or 載().get('回退止血守門', {}).get('前量問詞') or [])):
        return q
    改 = False
    for i in range(len(句們) - 1):
        mc = re.match(f'^(?P<s0>[A-Z][a-z]+ [a-z]+ \\d+(?:\\.\\d+)? [a-z]+ every (?P<u2>{位式}))\\.$', 句們[i])
        md = re.match(f'^After (?P<k>\\d+) (?P<u2p>{位式}), (?P<rest>.+)$', 句們[i + 1])
        if mc and md and _是單複對(mc['u2'], md['u2p']):
            句們[i] = f"{mc['s0']} for {md['k']} {md['u2p']}."
            句們[i + 1] = f"Then {md['rest']}"
            改 = True
    return ' '.join(句們) if 改 else q

def 群組子集二元問(q: str) -> str:
    群 = (載().get('群組子集二元問') or {}).get('群組名詞') or []
    if not 群 or ' more ' not in q or ' than ' not in q:
        return q
    群式 = _式(群)
    句們 = 切句(q)
    if len(句們) != 2:
        return q
    m0 = re.match(f'^(?P<det>A|An|The) (?P<g>{群式}) has (?P<n1>\\d+) (?P<a1>[a-z]+) and (?P<n2>\\d+) (?P<a2>[a-z]+)\\.$', 句們[0])
    m1 = re.match(f'^How many more (?P<x>[a-z]+) than (?P<y>[a-z]+) are in the (?P<g>{群式})\\?$', 句們[1])
    if m0 and m1 and (m0['g'].lower() == m1['g'].lower()) and ({m0['a1'].lower(), m0['a2'].lower()} == {m1['x'].lower(), m1['y'].lower()}):
        return f"{m0['det']} {m0['g']} has {m0['n1']} {m0['a1']}. {m0['det']} {m0['g']} has {m0['n2']} {m0['a2']}. How many more {m1['x']} than {m1['y']} does the {m1['g']} have?"
    return q

def 回送同量正規(q: str) -> str:
    動詞 = (載().get('回送同量正規') or {}).get('動詞') or []
    if not 動詞 or 'back' not in q.lower():
        return q
    動式 = _式(動詞)
    return re.sub(f'\\b(?P<v>{動式}) the same (?P<n>\\d+(?:\\.\\d+)?) (?P<obj>[a-z]+(?: [a-z]+)?) back to\\b', lambda m: f"{m['v']} {m['n']} {m['obj']} to", q, flags=re.I)

def 每件雙屬性正規(q: str) -> str:
    句們 = 切句(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return q
    問 = 句們[-1].lower()
    if ' and ' in 問:
        return q
    m_with = re.match('^(?P<head>There (?:are|were) \\d+ [a-z]+) with (?P<n1>\\d+(?:\\.\\d+)?) (?P<a1>[a-z]+) each and (?P<n2>\\d+(?:\\.\\d+)?) (?P<a2>[a-z]+) each\\.$', 句們[0], re.I)
    if m_with:
        a1, a2 = (m_with['a1'].lower(), m_with['a2'].lower())
        has1 = bool(re.search(f'\\b{re.escape(a1)}\\b', 問))
        has2 = bool(re.search(f'\\b{re.escape(a2)}\\b', 問))
        if has1 != has2:
            單名 = m_with['head'].split()[-1].rstrip('s')
            pick = (m_with['n1'], m_with['a1']) if has1 else (m_with['n2'], m_with['a2'])
            return ' '.join([f"{m_with['head']}.", f'Each {單名} has {pick[0]} {pick[1]}.'] + 句們[1:])
    改 = False
    for i in range(len(句們) - 1):
        m = re.match('^(?P<subj>Each [a-z]+ (?:has|have|contains|holds)) (?P<n1>\\d+(?:\\.\\d+)?) (?P<a1>[a-z]+) and (?P<n2>\\d+(?:\\.\\d+)?) (?P<a2>[a-z]+)\\.$', 句們[i], re.I)
        if m:
            a1, a2 = (m['a1'].lower(), m['a2'].lower())
            has1 = bool(re.search(f'\\b{re.escape(a1)}\\b', 問))
            has2 = bool(re.search(f'\\b{re.escape(a2)}\\b', 問))
            if has1 != has2:
                pick = (m['n1'], m['a1']) if has1 else (m['n2'], m['a2'])
                句們[i] = f"{m['subj']} {pick[0]} {pick[1]}."
                改 = True
    if not 改 and len(句們) == 3:
        m1 = re.match('^(?P<subj>Each [a-z]+ has) (?P<n1>\\d+(?:\\.\\d+)?) (?P<a1>[a-z]+)\\.$', 句們[0], re.I)
        m2 = re.match('^(?P<subj>Each [a-z]+ has) (?P<n2>\\d+(?:\\.\\d+)?) (?P<a2>[a-z]+)\\.$', 句們[1], re.I)
        if m1 and m2 and (m1['subj'].lower() == m2['subj'].lower()):
            pass
    elif not 改 and len(句們) >= 4:
        for i in range(len(句們) - 2):
            m1 = re.match('^(?P<subj>Each [a-z]+ has) (?P<n1>\\d+(?:\\.\\d+)?) (?P<a1>[a-z]+)\\.$', 句們[i], re.I)
            m2 = re.match('^(?P<subj>Each [a-z]+ has) (?P<n2>\\d+(?:\\.\\d+)?) (?P<a2>[a-z]+)\\.$', 句們[i + 1], re.I)
            if m1 and m2 and (m1['subj'].lower() == m2['subj'].lower()):
                a1, a2 = (m1['a1'].lower(), m2['a2'].lower())
                has1 = bool(re.search(f'\\b{re.escape(a1)}\\b', 問))
                has2 = bool(re.search(f'\\b{re.escape(a2)}\\b', 問))
                if has1 != has2:
                    drop = i + 1 if has1 else i
                    句們.pop(drop)
                    改 = True
                    break
    return ' '.join(句們) if 改 else q

def 二元補集正規(q: str) -> str:
    表 = 載().get('二元補集正規') or {}
    他名 = 表.get('他類名') or 'other'
    句們 = 切句(q)
    if len(句們) not in (2, 3, 4):
        return q
    問 = 句們[-1]
    mw1 = re.match('^How many (?P<b>[A-Za-z]+) (?P<x>[a-z]+) are there\\?$', 問)
    mw2 = re.match('^How many (?P<x>[a-z]+) are not (?P<a>[A-Za-z]+) (?P<x2>[a-z]+)\\?$', 問, re.I)
    mw3 = re.match('^How many (?P<b>[A-Za-z]+) (?P<x>[a-z]+) does the (?P<c>[a-z]+) have if these are the only two types of (?P<x2>[a-z]+)\\?$', 問)
    if len(句們) == 4 and mw1:
        b, x = (mw1['b'], mw1['x'])
        m0 = re.match(f'^(?:A|An|The) (?P<c>[a-z]+) has (?P<n>\\d+(?:\\.\\d+)?) {re.escape(x)}\\.$', 句們[0])
        m1 = re.match(f'^There are (?P<m>\\d+(?:\\.\\d+)?) (?P<a>[A-Za-z]+) {re.escape(x)}\\.$', 句們[1])
        m2 = re.match(f'^All the other {re.escape(x)} are {re.escape(b)} {re.escape(x)}\\.$', 句們[2])
        if m0 and m1 and m2 and (m1['a'].lower() != b.lower()):
            return f"A {m0['c']} has {m0['n']} {x}. {m1['m']} are {m1['a']} {x} and the rest are {b} {x}. How many {b} {x} does the {m0['c']} have?"
    if len(句們) == 3 and mw1:
        b, x = (mw1['b'], mw1['x'])
        m0 = re.match(f'^(?:A|An|The) (?P<c>[a-z]+) has (?P<n>\\d+(?:\\.\\d+)?) {re.escape(x)}\\.$', 句們[0])
        m1 = re.match(f'^Of these {re.escape(x)}, (?P<m>\\d+(?:\\.\\d+)?) are (?P<a>[A-Za-z]+) {re.escape(x)} and the rest are {re.escape(b)} {re.escape(x)}\\.$', 句們[1])
        if m0 and m1 and (m1['a'].lower() != b.lower()):
            return f"A {m0['c']} has {m0['n']} {x}. {m1['m']} are {m1['a']} {x} and the rest are {b} {x}. How many {b} {x} does the {m0['c']} have?"
    if len(句們) == 3 and mw3 and (mw3['x'].lower() == mw3['x2'].lower()):
        b, x, c = (mw3['b'], mw3['x'], mw3['c'])
        m0 = re.match(f'^(?:A|An|The) {re.escape(c)} has (?P<n>\\d+(?:\\.\\d+)?) {re.escape(x)}\\.$', 句們[0])
        m1 = re.match(f'^(?:It|The {re.escape(c)}) has (?P<m>\\d+(?:\\.\\d+)?) (?P<a>[A-Za-z]+) {re.escape(x)} and some {re.escape(b)} {re.escape(x)}\\.$', 句們[1])
        if m0 and m1 and (m1['a'].lower() != b.lower()):
            return f"A {c} has {m0['n']} {x}. {m1['m']} are {m1['a']} {x} and the rest are {b} {x}. How many {b} {x} does the {c} have?"
    if mw2 and mw2['x'].lower() == mw2['x2'].lower():
        a, x = (mw2['a'], mw2['x'])
        if len(句們) == 2:
            m0 = re.match(f'^(?:A|An|The) (?P<c>[a-z]+) has (?P<n>\\d+(?:\\.\\d+)?) {re.escape(x)}, including (?P<m>\\d+(?:\\.\\d+)?) {re.escape(a)} {re.escape(x)}\\.$', 句們[0], re.I)
            if m0:
                return f"A {m0['c']} has {m0['n']} {x}. {m0['m']} are {a} {x} and the rest are {他名} {x}. How many {他名} {x} does the {m0['c']} have?"
        if len(句們) == 3:
            m0a = re.match(f'^There are (?P<n>\\d+(?:\\.\\d+)?) {re.escape(x)} in (?:a|an|the) (?P<c>[a-z]+)\\.$', 句們[0], re.I)
            m1a = re.match(f'^Of (?:these|them), (?P<m>\\d+(?:\\.\\d+)?) are {re.escape(a)} {re.escape(x)}\\.$', 句們[1], re.I)
            if m0a and m1a:
                return f"A {m0a['c']} has {m0a['n']} {x}. {m1a['m']} are {a} {x} and the rest are {他名} {x}. How many {他名} {x} does the {m0a['c']} have?"
            m0b = re.match(f'^(?:A|An|The) (?P<c>[a-z]+) has (?P<n>\\d+(?:\\.\\d+)?) {re.escape(x)}\\.$', 句們[0], re.I)
            m1b = re.match(f"^(?:It|The {re.escape(m0b['c'])}|There) (?:has|are) (?P<m>\\d+(?:\\.\\d+)?) {re.escape(a)} {re.escape(x)}\\.$", 句們[1], re.I) if m0b else None
            if m0b and m1b:
                return f"A {m0b['c']} has {m0b['n']} {x}. {m1b['m']} are {a} {x} and the rest are {他名} {x}. How many {他名} {x} does the {m0b['c']} have?"
            m0c = re.match(f'^(?:A|An|The) (?P<c>[a-z]+) has (?P<n>\\d+(?:\\.\\d+)?) {re.escape(x)}\\.$', 句們[0], re.I)
            m1c = re.match(f'^(?P<pct>(?:[A-Za-z-]+|\\d+(?:\\.\\d+)?) percent|\\d+(?:\\.\\d+)?%) of the {re.escape(x)} are {re.escape(a)} {re.escape(x)}\\.$', 句們[1], re.I) if m0c else None
            if m0c and m1c:
                return f"A {m0c['c']} has {m0c['n']} {x}. {m1c['pct']} of the {x} are {a} {x} and the rest are {他名} {x}. How many {他名} {x} does the {m0c['c']} have?"
    return q

def 總量附箱去除(q: str) -> str:
    表 = 載().get('總量附箱去除') or {}
    動 = 表.get('動詞') or []
    容 = 表.get('容器') or []
    保 = 表.get('問句保留詞') or []
    if not (動 and 容) or ' in ' not in q.lower():
        return q
    句們 = 切句(q)
    if len(句們) < 2:
        return q
    問小 = 句們[-1].lower()
    if any((re.search(f'\\b{re.escape(w)}\\b', 問小) for w in 保)):
        return q
    動式 = _式(動)
    容式 = _式(容)
    改 = False
    for i in range(len(句們) - 1):
        m = re.match(f'^(?P<head>(?:[A-Z][a-z]+|The [a-z]+) (?:{動式}) \\d+(?:\\.\\d+)? [a-z]+) in \\d+ (?P<box>{容式})(?P<p>[.!])', 句們[i])
        if m and m.group(0) == 句們[i]:
            box_w = m['box'].lower()
            box_stem = box_w[:-2] if box_w.endswith('es') else box_w[:-1] if box_w.endswith('s') else box_w
            if not re.search(f'\\b{re.escape(box_stem)}(?:s|es)?\\b', 問小):
                句們[i] = f"{m['head']}{m['p']}"
                改 = True
    return ' '.join(句們) if 改 else q

def 並列存在問單項正規(q: str) -> str:
    表 = 載().get('並列存在問單項正規') or {}
    連 = 表.get('連接修飾') or []
    if not 連:
        return q
    句們 = 切句(q)
    if len(句們) != 2:
        return q
    連式 = _式(連)
    m0 = re.match(f'^There are (?P<n1>\\d+(?:\\.\\d+)?) (?P<x>[a-z]+) (?:{連式}) [a-z]+ and (?P<n2>\\d+(?:\\.\\d+)?) (?P<z>[a-z]+(?: [a-z]+)?)\\.$', 句們[0])
    m1 = re.match('^How many (?P<z>[a-z]+(?: [a-z]+)?) are there\\?$', 句們[1])
    if m0 and m1 and (m0['z'].lower() == m1['z'].lower()):
        return f"A group has {m0['n1']} {m0['x']} and {m0['n2']} {m0['z']}. How many {m0['z']} does it have?"
    return q

def 均分總分正規(q: str) -> str:
    表 = 載().get('均分總分正規') or {}
    考複 = 表.get('考試名詞') or []
    參動 = 表.get('參加動詞') or []
    得動 = 表.get('得分動詞') or []
    所格 = 表.get('所有格') or []
    if not (考複 and 參動 and 得動 and 所格):
        return q
    句們 = 切句(q)
    if len(句們) not in (2, 3):
        return q
    考式 = _式(考複)
    參式 = _式(參動)
    得式 = _式(得動)
    所式 = _式(所格)
    問 = 句們[-1]
    if not re.match(f"^What is (?:(?:{所式})|[A-Z][a-z]+'s|the) average score\\?$", 問, re.I):
        return q
    if len(句們) == 3:
        m0 = re.match(f'^(?P<name>[A-Z][a-z]+) (?:{參式}) (?P<k>\\d+) (?:[a-z]+ )?(?P<exam>{考式})\\.$', 句們[0])
        m1 = re.match(f"^(?:(?:{所式})|[A-Z][a-z]+'s) total score is (?P<t>\\d+(?:\\.\\d+)?) points\\.$", 句們[1], re.I)
        if m0 and m1:
            return f"The total score of {m0['k']} {m0['exam']} is {m1['t']} points. What is the average score?"
    if len(句們) == 2:
        ma = re.match(f'^(?P<name>[A-Z][a-z]+) (?:{得式}) a total of (?P<t>\\d+(?:\\.\\d+)?) points on (?P<k>\\d+) (?:[a-z]+ )?(?P<exam>{考式})\\.$', 句們[0])
        if ma:
            return f"The total score of {ma['k']} {ma['exam']} is {ma['t']} points. What is the average score?"
    return q

def 附含子集轉移正規(q: str) -> str:
    表 = 載().get('附含子集轉移正規') or {}
    移動 = 表.get('移出動詞') or []
    容形 = 表.get('容器形容詞') or []
    容複 = 表.get('容器複數') or []
    if not (移動 and 容形 and 容複):
        return q
    句們 = 切句(q)
    if len(句們) != 3:
        return q
    移式 = _式(移動)
    形式 = _式(容形)
    複式 = _式(容複)
    m0 = re.match(f'^(?:A|An|The) (?P<owner>[a-z]+) has (?P<n>\\d+(?:\\.\\d+)?) (?P<obj>[a-z]+), including (?P<m>\\d+(?:\\.\\d+)?) (?P<obj2>[a-z]+) in (?:{複式})\\.$', 句們[0])
    if not m0 or m0['obj'].lower() != m0['obj2'].lower():
        return q
    owner, n, obj, m_cnt = (m0['owner'], m0['n'], m0['obj'], m0['m'])
    m1 = re.match(f'^(?:It|The {re.escape(owner)}) (?:{移式}) the {re.escape(m_cnt)} (?:{形式}) {re.escape(obj)} to another {re.escape(owner)}\\.$', 句們[1])
    m2 = re.match(f'^How many {re.escape(obj)} does the first {re.escape(owner)} have left\\?$', 句們[2])
    if not (m1 and m2):
        return q
    return f'A {owner} has {n} {obj}. The {owner} gives away {m_cnt} {obj}. How many {obj} does the {owner} have left?'

def 套用全部(q: str, 只換改到的句) -> str:
    q = 只換改到的句(q, 倒裝時序)
    q = 只換改到的句(q, 倍數加減尾句)
    q = 只換改到的句(q, 人數列舉展開)
    q = 只換改到的句(q, 長寬差正規)
    q = 只換改到的句(q, 載具進出句)
    q = 只換改到的句(q, 時段頻率尾句)
    q = 只換改到的句(q, 群組子集二元問)
    q = 只換改到的句(q, 回送同量正規)
    q = 二元補集正規(q)
    q = 只換改到的句(q, 總量附箱去除)
    q = 並列存在問單項正規(q)
    q = 均分總分正規(q)
    q = 附含子集轉移正規(q)
    return q

def 補集問不可略(底: str, 略句: list) -> bool:
    問句尾 = (切句(底) or [''])[-1].lower()
    止血表 = 載().get('回退止血守門') or {}
    return any((w in 問句尾 for w in 止血表.get('補集問詞') or ())) and any((re.search('\\d', s) for s in 略句))

def 漲跌沒說幾成(q: str) -> str | None:
    表 = 載().get('漲跌沒說幾成') or {}
    句們 = [s.lower().replace(',', ' , ') for s in 切句(q)]
    if not 表 or len(句們) < 2:
        return None
    詞 = lambda k: '(?:' + '|'.join(map(re.escape, sorted(表[k], key=len, reverse=True))) + ')'
    if not re.search('\\b' + 詞('問價') + '\\b', 句們[-1]):
        return None
    段們 = [d for s in 句們[:-1] for d in re.split('\\s*,?\\s+(?:and then|then|and|but)\\s+|\\s,\\s', s) if d.strip()]
    for i, d in enumerate(段們):
        明說不知 = bool(re.search('\\bby (?:some|a certain|an unknown) (?:percent|percentage|amount)\\b', d))
        if not 明說不知 and (re.search('\\d', d) or re.search('\\b' + 詞('說了多少') + '\\b', d)):
            continue
        向 = next((k for k in ('減', '加') if re.search('\\b(?:is|are|was|were|goes|went|put) (?:now |later |then )?' + 詞('狀態' + k) + '\\b', d) or re.search('\\bprices?\\b(?: of [a-z0-9 ]+?)? (?:(?:is|are|was|were) )?' + 詞('動' + k) + '\\b', d) or re.search('\\b' + 詞('動' + k) + ' (?:the|its|his|her|their) (?:[a-z]+ )?prices?\\b', d)), None)
        if not 向:
            continue
        別 = [re.sub('\\bthe [a-z]+(?:ed|er) price\\b', 'the price', x) for x in 段們[:i] + 段們[i + 1:]]
        if not 明說不知 and (not re.search('\\b' + 詞('再一次') + '\\b', d)) and any((re.search('\\d', x) and re.search('\\b' + 詞('補' + 向) + '\\b', x) and (not re.search('\\b' + 詞('再一次') + '\\b', x)) for x in 別)):
            continue
        if any((re.search('\\d(?!\\d*(?:\\.\\d+)? ?(?:%|percent))', re.sub('\\d+(?:\\.\\d+)? ?(?:%|percent)', '', x)) and (not re.search('\\b' + 詞('原價詞') + '\\b', x)) for x in 段們[i + 1:])):
            continue
        return d.strip()
    return None

def 後置止血守門(q: str, r: dict) -> dict:
    if not isinstance(r, dict) or r.get('判') != '答':
        return r
    if (漲 := 漲跌沒說幾成(q)):
        return {'判': '拒', '答': None, '因': f'【規則守門】價格有漲跌但沒說幾成（算不定）：{漲[:60]}', '表': r.get('表') or '', '類': '規則守門', '來源': ''}
    if '教材=' in str(r.get('表') or ''):
        return r
    表 = 載().get('回退止血守門') or {}
    ql = str(q or '').lower()
    問 = (切句(q) or [''])[-1].lower()
    if any((w in 問 for w in 表.get('原價問詞') or ())) and any((w in ql for w in 表.get('後價詞') or ())) and ('percent' in ql or '%' in ql) and _正向套算答(q, r.get('答')):
        return {'判': '拒', '答': None, '因': '【規則守門】反向百分率問原價（未支援反推，不收正向套算）', '表': r.get('表') or '', '類': '規則守門', '來源': ''}
    if re.search('加總', str(r.get('表') or '')) and re.search('率\\(', str(r.get('表') or '')):
        m = re.search('how many ([a-z]+) ([a-z]+)\\b', 問)
        if m:
            mod, head = (m.group(1), m.group(2))
            略 = set(表.get('忽略詞') or ())
            if mod not in 略 and head not in 略:
                各句 = [s.lower() for s in 切句(q)[:-1]]
                有率單名 = any((s.startswith('each ') and f' {head}' in s and (f' {mod} {head}' not in s) for s in 各句))
                有修飾量 = any((re.search(f'\\b\\d+\\s+{re.escape(mod)}\\s+{re.escape(head)}\\b', s) for s in 各句))
                if 有率單名 and 有修飾量:
                    return {'判': '拒', '答': None, '因': f'【規則守門】問修飾子集 {mod} {head}，不收含率總數', '表': r.get('表') or '', '類': '規則守門', '來源': ''}
    return r

def _正向套算答(q: str, 答) -> bool:
    try:
        a = float(答)
    except (TypeError, ValueError):
        return True
    數 = [float(x) for x in re.findall('(?<![\\d.])\\d+(?:\\.\\d+)?(?![\\d.])', q.replace(',', ''))]
    率 = [float(x) for x in re.findall('(\\d+(?:\\.\\d+)?)\\s*(?:%|percent)', q.lower())]
    值 = set(數)
    for _ in range(2):
        值 |= {v * (1 + s * p / 100) for v in 值 for p in 率 for s in (1, -1)}
    return any((abs(a - v) < 1e-06 for v in 值))

def 跨日時刻(q: str) -> bool:
    if not re.search('\\b\\d{1,2}:\\d{2}\\b', q):
        return False
    表 = 載().get('跨日時刻守門') or {}
    ql = q.lower()
    星 = 表.get('星期') or []
    if 星 and len({w for w in 星 if re.search(f'\\b{re.escape(w)}\\b', ql)}) >= 2:
        return True
    月 = 表.get('月份') or []
    if 月:
        月式 = '|'.join((re.escape(m) for m in 月))
        日期 = set(re.findall(f'\\b(?:{月式})\\s+\\d{{1,2}}\\b', ql))
        if len(日期) >= 2:
            return True
    跨 = 表.get('跨日詞') or []
    if 跨 and any((w in ql for w in 跨)):
        return True
    return False

def 容器單量漏進表(q: str, 表文: str) -> str:
    if not 表文:
        return ''
    from fractions import Fraction
    單量式 = '(?i)\\bEach [a-z]+ (?:contains|holds|has) (\\d+(?:\\.\\d+)?) [a-z]+\\b'
    在表 = lambda n: re.search(f'(?<![\\d./]){re.escape(n)}(?![\\d./])', 表文)
    q_chk = 每件雙屬性正規(q)
    原們 = re.findall(單量式, q_chk)
    漏們 = [(i, n) for i, n in enumerate(原們) if not re.search(f'(?<![\\d.]){re.escape(n)}(?![\\d.])', 表文)]
    if not 漏們:
        return ''
    換們 = re.findall(單量式, 每件雙屬性正規(題文正規.單位統一(q)))
    for i, n in 漏們:
        if len(換們) == len(原們) and 換們[i] != n and 在表(str(Fraction(換們[i]))):
            continue
        return n
    return ''

def 樹回退止血(原: str, r: dict) -> str:
    if 跨日時刻(原):
        return '跨日時刻不交單日樹算'
    因 = str(r.get('因') or '')
    表0 = 載().get('回退止血守門') or {}
    if '有得失事件但沒有數' in 因:
        句 = 因.split('：', 1)[-1].lower()
        模糊 = 表0.get('無數句模糊量詞') or []
        if any((re.search(f'\\b{re.escape(w)}\\b', 句) for w in 模糊)):
            return '無數得失事件不猜'
    表 = 載().get('回退止血守門') or {}
    總詞 = 表.get('總和詞') or ['in total']
    if re.search('(?i)\\b(?:' + '|'.join((re.escape(w) for w in 總詞)) + ')\\b', 原) and re.search('(?i)\\b(?:more|fewer|less|twice as many|\\d+ times as many)\\b', 原) and (len(re.findall('\\b[A-Z][a-z]+\\b', 原.split('.')[0])) >= 3):
        return '多人總和比較關係未解不交樹猜'
    if '問合計的成員題身沒有帳' in 因:
        return '問合計但有人沒有帳不交樹猜'
    if '漏讀' in 因 and re.search('(?i)\\b(?:' + '|'.join(map(re.escape, 表.get('平均問詞') or ['average'])) + ')\\b', 原) and any((w in 因.lower() for w in 表.get('已是總數詞') or [])):
        return '句子說的已是總數，不交樹重算平均'
    容動 = 表.get('容器動詞') or []
    if '工具交的事實互相衝突' in 因 and 容動 and re.search('(?i)\\beach\\s+[a-z]+\\s+(?:' + '|'.join((re.escape(w) for w in 容動)) + ')\\s+\\d+', 原):
        return '容器單量衝突不交樹猜'
    return ''
