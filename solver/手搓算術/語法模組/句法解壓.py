# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
import 題文正規

def _載表():
    檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '句法解壓.jsonl')
    表 = {}
    for l in open(檔, encoding='utf-8'):
        if l.strip():
            o = json.loads(l)
            表[o['表']] = re.compile(o['式']) if '式' in o else o['片'] if '片' in o else set(o['詞'])
    return 表
_表 = _載表()
_合計, _混單, _幾何, _補集 = (_表['合計守門'], _表['混合單位'], _表['幾何守門'], _表['剩餘補集'])
_數量, _定動, _不拆 = (_表['數量詞'], _表['定式動詞'], _表['不拆句'])
_裸動首, _前副, _非主首 = (_表['裸動詞首'], _表['前導副詞'], _表['非主詞首'])
_主詞 = '(?:(?:The|A|An)\\s+[a-zA-Z]+|[A-Z][a-z]+|He|She|They)'
_R2 = re.compile(f"^({_主詞})\\s+(?:also\\s+|originally\\s+|initially\\s+)?({_表['單主詞受詞動詞']})\\s+((?:\\$?\\d+(?:\\.\\d+)?)\\s+[^,;.?!]+?)\\s+and\\s+((?:\\$?\\d+(?:\\.\\d+)?)\\s+[^,;.?!]+?)[.?!]?$")
_R3 = re.compile(f"^({_主詞})\\s+([a-zA-Z]+\\s+[^,;.?!]*?\\d+[^,;.?!]*?)\\s+and\\s+(?:then\\s+)?({_表['雙動詞後段']}\\s+[^,;.?!]+?)[.?!]?$")
_N子 = f"(\\d+(?:\\.\\d+)?\\s+[a-zA-Z]+(?:\\s+[a-zA-Z]+)?\\s+{_表['無逗號子句動詞']}\\b[^,;.?!]*?)"
_R8 = re.compile(f'^(?:((?:At|In|On|During)\\s+[^,;.?!]+?),\\s+)?{_N子}\\s+and\\s+{_N子}[.?!]?$', re.I)
_R9 = re.compile('\\b(a|an)\\s+([a-z]+(?:\\s+[a-z]+)?)\\s+(?:that|which)\\s+(has|have|had|holds?|held|contains?|contained)\\s+(\\d+(?:\\.\\d+)?\\s+[a-zA-Z\\s]+?)(?=[.,?!]|$)', re.I)

def _首大(s):
    s = s.strip()
    return s[:1].upper() + s[1:] if s else s

def _句點(s, 號='.'):
    s = s.strip().rstrip(',;:')
    return s + 號 if s and s[-1] not in '.?!' else s

def _單數(w):
    wl = w.lower()
    if wl.endswith(('boxes', 'buses', 'classes', 'glasses', 'dishes', 'benches')):
        return w[:-2]
    if wl.endswith('ies') and len(wl) > 4:
        return w[:-3] + 'y'
    if wl.endswith('s') and (not wl.endswith('ss')):
        return w[:-1]
    return w

def _句首主詞(子句):
    m = re.match(f'^({_主詞})\\b', 子句.strip())
    return None if not m or m.group(1) in _非主首 else m.group(1)

def _拆一次(s: str):
    s = s.strip()
    if not s or _不拆.search(s):
        return (False, [s], '')
    if ';' in s:
        p = [x.strip() for x in s.split(';') if x.strip()]
        if len(p) == 2 and _定動.search(p[0]):
            c2 = _首大(p[1])
            if c2[-1] not in '.?!':
                c2 += '?' if s.endswith('?') else '.'
            return (True, [_句點(p[0]), c2], 'R0分號')
    m = _R9.search(s)
    if m and (not _幾何.search(s)) and (not re.search('\\b(?:left|remaining)\\b', m.group(4), re.I)):
        冠, 器, 動, 量 = m.groups()
        主 = re.sub('\\s{2,}', ' ', s[:m.start()] + f'the {器}' + s[m.end():]).strip()
        return (True, [_句點(f'{_首大(冠)} {器} {動} {量.strip()}'), 主], 'R9容器起始量')
    if s.endswith('?') or re.match('^(?:How|What|Which|Who|Where|When|At what time)\\b', s, re.I):
        return (False, [s], '')
    if _合計.search(s) or _混單.search(s) or _幾何.search(s) or _補集.search(s):
        return (False, [s], '')
    m = re.match('^Each of the (\\d+)\\s+([a-zA-Z]+)\\s+(has|have|had|contains?|holds?)\\s+(.+?)[.?!]?$', s, re.I)
    if m:
        n, 器們, 動, 餘 = m.groups()
        動單 = 'has' if 動.lower() in ('has', 'have') else 動.lower()
        be = 'were' if 動.lower() == 'had' else 'are'
        return (True, [f'There {be} {n} {器們}.', f'Each {_單數(器們)} {動單} {餘}.'], 'R5a每個容器')
    m = re.match('^([A-Z][a-z]+)\\s+and\\s+([A-Z][a-z]+)\\s+each\\s+(have|had|got|bought|received|spent)\\s+(.+?)[.?!]?$', s)
    if m:
        a, b, 動, 餘 = m.groups()
        動 = 'has' if 動 == 'have' else 動
        return (True, [f'{a} {動} {餘}.', f'{b} {動} {餘}.'], 'R5b各自')
    m = re.match('^(There\\s+(?:is|are|was|were))\\s+((?:a|an|\\d+(?:\\.\\d+)?)\\s+[^,;.?!]+?)\\s+and\\s+((?:a|an|\\d+(?:\\.\\d+)?)\\s+[^,;.?!]+?)[.?!]?$', s, re.I)
    if m:
        頭, p1, p2 = m.groups()
        位 = re.search('\\s+((?:in|on|at)\\s+(?:the|a|an)\\s+[a-zA-Z\\s]+)$', p2, re.I)
        if 位 and (not re.search('\\b(?:in|on|at)\\s+(?:the|a|an|one|each)\\b', p1, re.I)):
            return (True, [f'{頭} {p1} {位.group(1)}.', f'{頭} {p2}.'], 'R1存在句並列')
        return (True, [f'{頭} {p1}.', f'{頭} {p2}.'], 'R1存在句並列')
    m = re.match('^([^;?!]+?),\\s+and\\s+([^;?!]+?)[.?!]?$', s, re.I)
    if m:
        c1, c2 = (m.group(1).strip(), m.group(2).strip())
        if _定動.search(c1) and _定動.search(c2) and _數量.search(c1) and _數量.search(c2) and (not re.match('^(?:who|which|that|where|when)\\b', c2, re.I)) and (len(c2.split()) >= 3):
            t = c2.split()
            w0, w1 = (t[0].lower(), t[1].lower() if len(t) > 1 else '')
            if w0 in _裸動首 or (w0 in _前副 and w1 in _裸動首):
                主 = _句首主詞(c1)
                if 主:
                    return (True, [_句點(c1), _句點(f'{主} {c2}')], 'R4並列補主詞')
            else:
                return (True, [_句點(c1), _句點(_首大(re.sub('^then\\s+', '', c2, flags=re.I)))], 'R4並列')
    m = _R8.match(s)
    if m:
        前, c1, c2 = m.groups()
        return (True, [_句點(f'{前}, {c1}' if 前 else _首大(c1)), _句點(_首大(c2))], 'R8無逗號並列')
    m = _R3.match(s)
    if m:
        主, v1, v2 = m.groups()
        if ' and ' not in 主.lower() and _數量.search(v2):
            return (True, [f'{主} {v1}.', f'{主} {v2}.'], 'R3同主詞雙動詞')
    m = _R2.match(s)
    if m:
        主, 動, o1, o2 = m.groups()
        if ' and ' not in 主.lower() and (not _定動.search(o2)):
            return (True, [f'{主} {動} {o1}.', f'{主} {動} {o2}.'], 'R2同主詞雙受詞')
    return (False, [s], '')

def 切句(題: str) -> list[str]:
    護 = re.sub('\\b(Mr|Mrs|Ms|Dr)\\.', '\\1\x00', re.sub('\\b(a|p)\\.m\\.', '\\1\x01', re.sub('\\s+', ' ', 題.strip()), flags=re.I))
    return [x.replace('\x01', '.m.').replace('\x00', '.').strip() for x in 題文正規.切句(護, '舊') if x.strip()]

def 攤平(題: str) -> tuple[str, list[str]]:
    出, 規 = ([], [])
    import 每句出事實
    p = 每句出事實._前置時序(題)
    剩 = re.compile('^(?:' + 每句出事實._前置表()['時序連接詞'].pattern + '|' + 每句出事實._前置表()['條件連接詞'].pattern + ')\\b', re.I)
    if re.sub('\\s+', ' ', p) != re.sub('\\s+', ' ', 題.strip()) and (not any((剩.match(s) for s in 切句(p)))):
        題, 規 = (p, ['前置時序（每句出事實）'])
    if not any((' who ' in s and _不拆.search(s) for s in 切句(題))):
        import 世界事實
        w = 世界事實.指錢與who子句(題)
        if w != 題:
            題, 規 = (w, 規 + ['who子句（世界事實）'])
    for 句 in 切句(題):
        cur = [句]
        for _ in range(3):
            下, 動 = ([], False)
            for seg in cur:
                ok, out, r = _拆一次(seg)
                下.extend(out)
                if ok:
                    動 = True
                    規.append(r)
            cur = 下
            if not 動:
                break
        出.extend(cur)
    if not 規:
        return (題, [])
    return (' '.join(出), list(dict.fromkeys(規)))
_數字 = '\\d+(?:\\.\\d+)?'
_單元 = {'dollar', 'cent', 'hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'mile', 'meter', 'kilometer', 'foot', 'inch', 'pound', 'gram', 'kilogram', 'page'}
_修飾快 = None

def _修飾詞() -> str:
    global _修飾快
    if _修飾快 is None:
        檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '集合類型.jsonl')
        詞 = [w for l in open(檔, encoding='utf-8') if l.strip() and (d := json.loads(l)).get('組別') == '屬性修飾詞' for w in d['詞形']]
        _修飾快 = '(?:' + '|'.join(sorted(map(re.escape, 詞), key=len, reverse=True)) + ')'
    return _修飾快

def _數物們(句們: list[str]) -> list[str]:
    import 每句出事實
    出 = []
    for s in 句們:
        for m in re.finditer(f'(?<![\\d.$]){_數字} (?:{_修飾詞()} )?([a-z]+s)\\b', s):
            if 每句出事實._幹(m[1]) not in _單元 and m[1] not in 出:
                出.append(m[1])
    return 出

def _補一句(s: str, 前: list[str], 題: str):
    修 = _修飾詞()
    物 = _數物們(前)
    m = re.match(f'^(They|These|Each|Each one|Each of them) (costs?|cost|weighs?|is worth|are worth|sells? for|sold for) (?:only )?(\\$?{_數字}[^.?!]*?)(?: each| apiece)?([.!])$', s)
    if m and len(物) == 1 and (m[1].startswith('Each') or re.search('\\b(?:each|apiece)[.!]$', s)):
        動 = {'costs': 'cost', 'weighs': 'weigh', 'is worth': 'are worth', 'sells for': 'sell for'}.get(m[2], m[2])
        return ([f'The {物[0]} {動} {m[3]} each{m[4]}'], f'{m[1]}＝{物[0]}')
    m = re.search(f'\\b({_數字}) ({修}) ([a-z]+s),? and ({_數字}) ({修})(?=[.,!?]|$)', s)
    if m:
        return ([s[:m.end()] + ' ' + m[3] + s[m.end():]], f'{m[5]}＝{m[5]} {m[3]}')
    m = re.match(f'^({_數字}) (?:of them )?(are|were) ({修})([.!])$', s)
    if m and len(物) == 1:
        return ([f'{m[1]} {物[0]} {m[2]} {m[3]}{m[4]}'], f'{m[1]}＝{m[1]} {物[0]}')
    m = re.match(f'^((?:An?|The) [a-z]+) (costs|weighs|is worth) (\\$?)({_數字})( [a-z]+)?,? and ((?:an?|the) [a-z]+) (\\$?)({_數字})([.!])$', s)
    if m and (m[3] or m[5]):
        單 = m[5] or ''
        return ([f'{m[1]} {m[2]} {m[3]}{m[4]}{單}.', f'{_首大(m[6])} {m[2]} {m[3]}{m[8]}{單}{m[9]}'], f'{m[6]}＝{m[6]} {m[2]}…{單.strip() or m[3]}')
    m = re.match(f'^((?:On|In) [A-Z][a-z]+), ({_數字})([.!])$', s)
    if m and 前 and (k := re.match(f'^([A-Z][a-z]+ [a-z]+) {_數字} ([a-z]+(?: [a-z]+)?) ((?:on|in) [A-Z][a-z]+)[.!]$', 前[-1])):
        return ([f'{k[1]} {m[2]} {k[2]} {m[1][0].lower()}{m[1][1:]}{m[3]}'], f'{m[2]}＝{k[1]} {m[2]} {k[2]}')
    m = re.match(f'^([A-Z][a-z]+) (worked|works) ({_數字})( (?:on|in|last|this|yesterday|today)\\b[^.?!]*)?([.!])$', s)
    率 = {x.lower() for x in re.findall('(?i)(?:dollars?|\\$\\d+(?:\\.\\d+)?) (?:an?|per|each|every) (hour|day|week)\\b', 題)}
    if m and len(率) == 1:
        單 = next(iter(率))
        return ([f"{m[1]} {m[2]} {m[3]} {單}{('' if m[3] == '1' else 's')}{m[4] or ''}{m[5]}"], f'{m[3]}＝{m[3]} {單}s')
    return None

def 補完整(題: str) -> tuple[str, list[tuple[str, str, str]]]:
    出, 記 = ([], [])
    for s in 切句(題):
        r = _補一句(s, 出, 題)
        if r:
            記.append((s, ' '.join(r[0]), r[1]))
            出 += r[0]
        else:
            出.append(s)
    if 記 and (m := re.match(f'^How many are (not )?({_修飾詞()})\\?$', 出[-1])) and (len((物 := _數物們(出[:1]))) == 1):
        記.append((出[-1], f"How many {物[0]} are {m[1] or ''}{m[2]}?", f'How many＝How many {物[0]}'))
        出[-1] = 記[-1][1]
    return (' '.join(出), 記) if 記 else (題, [])
