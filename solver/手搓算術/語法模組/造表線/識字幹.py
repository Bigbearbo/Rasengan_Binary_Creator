# -*- coding: utf-8 -*-
import re
from 字表 import 進, 出, 起, 終, 虛, 片語, 擋, 分離, 兩頭, 給, 得, _名詞前
_表 = {}
for w in 進:
    _表[w] = '進'
for w in 出:
    _表[w] = '出'
for w in 起:
    _表.setdefault(w, '起')
for w in 終:
    _表.setdefault(w, '終')
for w in 虛:
    _表.setdefault(w, '虛')
_主線快 = {}

def _主線(w):
    if w not in _主線快:
        try:
            import 英文讀解 as ER
            r = ER._動類(w) if ER._lem(w) != w or w.endswith(('ed', 's')) or ER._動類(w) else None
        except Exception:
            r = None
        _主線快[w] = '進' if r == '+' else '出' if r == '-' else None
    return _主線快[w]
主線得 = set()

def 認(w):
    w = w.lower()
    k = _表.get(w)
    if k is None and w not in 分離 and (w not in 兩頭) and (w not in 給) and (w not in 擋) and (len(w) > 2):
        k = _主線(w)
        if k == '進':
            主線得.add(w)
    return k

def _段(s):
    return [x.strip() for x in re.split('[,;:]| and | then | but ', s) if x.strip()]

def _讀段(段, 物字):
    字 = re.findall("[A-Za-z]+(?:'s)?|\\d+(?:\\.\\d+)?", 段)
    類, 數, 不認, 名 = ([], [], [], [])
    i = 0
    前名詞位 = False
    名額 = 0
    while i < len(字):
        w = 字[i]
        低 = w.lower().replace("'s", '')
        if re.fullmatch('\\d+(?:\\.\\d+)?', w):
            數.append(w)
            前名詞位 = True
            名額 = 2
            i += 1
            continue
        if i + 1 < len(字) and (低, 字[i + 1].lower()) in 片語:
            k = 片語[低, 字[i + 1].lower()]
            if k is None:
                不認.append(低 + ' ' + 字[i + 1].lower())
            else:
                類.append(k)
            i += 2
            前名詞位 = False
            continue
        if 低 in 擋:
            不認.append('擋:' + 低)
            i += 1
            continue
        if 低 in 分離 and (not (i + 1 < len(字) and (低, 字[i + 1].lower()) in 片語)):
            後 = [x.lower() for x in 字[i + 1:]]
            向們 = {v for k_, v in 分離[低].items() if k_ in 後}
            if len(向們) == 1 and (not ('from' in 後 and {'to', 'into', 'onto'} & set(後))):
                類.append(next(iter(向們)))
            elif 低 in 兩頭:
                類.append('兩頭')
            else:
                不認.append(低)
            前名詞位 = False
            i += 1
            continue
        if 低 in 兩頭 and 認(低) is None:
            類.append('兩頭')
            前名詞位 = False
            i += 1
            continue
        if 低 in 給 and 認(低) is None:
            類.append('給')
            前名詞位 = False
            i += 1
            continue
        if w[0].isupper() and i > 0 or (w[0].isupper() and 認(低) is None):
            前名詞位 = w.endswith("'s")
            名額 = 2 if 前名詞位 else 0
            i += 1
            continue
        k = 認(低)
        if i > 0 and 字[i - 1].lower() == 'to' and (k in ('進', '出')):
            i += 1
            前名詞位 = True
            名額 = 2
            continue
        if 低 in 物字:
            名.append(低)
            前名詞位 = True
        elif k in ('進', '出', '起', '終'):
            類.append(k)
            前名詞位 = False
        elif k == '虛':
            if 低 in _名詞前 or w.endswith("'s"):
                前名詞位 = True
                名額 = max(名額, 2)
            elif not (前名詞位 and 低 in ('more',)):
                前名詞位 = False
        elif 前名詞位 and 名額 > 0 and (not (i + 1 < len(字) and re.fullmatch('\\d+(?:\\.\\d+)?', 字[i + 1]))):
            名.append(低)
            名額 -= 1
        else:
            不認.append(低)
        i += 1
    向 = None
    if '給' in 類 and (not ('進' in 類 or '出' in 類 or '兩頭' in 類)):
        向 = '給'
    elif '兩頭' in 類 and (not ('進' in 類 or '出' in 類)):
        向 = '兩頭'
    elif '進' in 類 and '出' in 類:
        向 = '衝'
    elif '進' in 類:
        向 = '進'
    elif '出' in 類:
        向 = '出'
    elif '起' in 類:
        向 = '起'
    elif '終' in 類:
        向 = '終'
    return (數, 向, 不認, 名)
末因 = ['']
問寬 = [False]

def _拒(因, 字=None):
    末因[0] = 因 + ('：' + ' '.join(字) if 字 else '')
    return None

def 寫(句們):
    if len(句們) < 2 or not 句們[-1].rstrip().endswith('?'):
        return _拒('if len(句們) < 2 or not 句們[-1].rstrip().endswith("?"')
    身, 問 = (句們[:-1], 句們[-1].strip())
    if re.search('\\d', 問) or re.search('\\$|%|/|\\d:\\d|\\b(?:each|every|per|times|twice|half|percent|average|equally|dollars?|cents?)\\b', ' '.join(句們)):
        return _拒('這一版只讀「一本帳進進出出」；有錢、每、倍、分數、平均的題不是這個幹的')
    問數, 問向, 問不認, 問名 = _讀段(re.sub('\\?$', '', 問), ())
    問字 = [w.lower() for w in re.findall('[A-Za-z]+', 問)]
    if 問向 in ('進', '出', '衝') or not (問寬[0] or set(問字) & (set(終) | {'after'}) or re.search('\\b(?:are|were|is|was) (?:in|on|inside)\\b', 問.lower())):
        return _拒('if 問向 in ("進", "出", "衝") or not (set(問字) & set(終) ')
    if not re.match('^(?:How many|What (?:was|is) the (?:final|new|total)? ?(?:count|number|total))\\b', 問):
        return _拒('if not re.match(r"^(?:How many|What (?:was|is) the')
    m問物 = re.match('^How many ((?:[a-z]+ ){0,2}?[a-z]+?)(?= (?:are|were|is|was|remained|remain|stayed|stay|did|does|do|will|would|can|could|has|have|had)\\b)', 問)
    物字 = set(m問物.group(1).split()) if m問物 else set()
    主線得.clear()
    事 = []
    帳地 = set()
    帳主 = set()
    見名 = set()
    物頭們 = set()
    前向 = None
    for s in 身:
        for 段 in _段(s.rstrip('.')):
            數, 向, 不認, 名 = _讀段(段, 物字)
            段名 = set(re.findall('\\b[A-Z][a-z]+\\b', re.sub('^[A-Z][a-z]+ ', lambda m_: m_.group(0) if 認(m_.group(0).strip()) is None else '', 段))) - {'The', 'A', 'An', 'He', 'She', 'They', 'It', 'Another', 'Then', 'Later', 'There'}
            見名 |= 段名
            if 不認:
                return _拒('有不認得的字 → 不讀（要讀就把那個字加進字表）', 不認)
            if 數 and (向 == '兩頭' or (re.search('\\bfrom\\b', 段) and re.search('\\b(?:into|to|onto)\\b', 段))):
                _頭 = lambda rx: [m_.group(1).split()[-1].rstrip('s') for m_ in re.finditer(rx + " (?:the |a |an |his |her |their |[A-Z][a-z]+'s )?((?:[a-z]+ )?[a-z]+?)(?= (?:to|into|onto|from|back|and|then|in|on|at)\\b|$)", 段)]
                來, 去 = (_頭('\\b(?:from|out of)'), _頭('\\b(?:to|into|onto|back into|back in)'))
                來帳, 去帳 = (any((w in 帳地 for w in 來)), any((w in 帳地 for w in 去)))
                if not 事 or 來帳 == 去帳:
                    return _拒('兩頭的字：看不出哪一頭是這本帳')
                向 = '出' if 來帳 else '進'
            if 事 and 數 and 帳地 and (not (來帳_判 := (re.search('\\bfrom\\b|\\bout of\\b', 段) and re.search('\\b(?:into|to|onto)\\b', 段)))):
                for m地 in re.finditer("\\b(?:in|into|inside|from|out of|onto|on) (?:the |a |an |his |her |their |[A-Z][a-z]+'s )?((?:[a-z]+ )?[a-z]+)(?= |$)", 段):
                    w地 = m地.group(1).split()[-1]
                    if 認(w地) is None and w地 not in 帳地 and (w地.rstrip('s') not in 帳地):
                        return _拒('if 認(w地) is None and w地 not in 帳地 and w地.rstrip("s')
            if 向 == '給':
                m給 = re.match('^(?:then |later |and )*(?P<S>[A-Z][a-z]+|[Hh]e|[Ss]he|[Hh]is [a-z]+|[Hh]er [a-z]+|[Aa] [a-z]+|[Tt]he [a-z]+)? ?(?:also |then |later )?(?:gave|gives|give|handed|hands|sent|sends|lent|lends) (?P<O>him|her|them|[A-Z][a-z]+)?', 段)
                m到 = re.search('\\bto (?P<R>him|her|them|[A-Z][a-z]+|(?:a|an|the|his|her) [a-z]+(?: [a-z]+)?)\\b', 段)
                主_ = m給.group('S') or '' if m給 else ''
                收_ = (m給.group('O') if m給 else None) or (m到.group('R') if m到 else None) or ''
                主是帳主 = 主_ in 帳主 or (主_.lower() in ('he', 'she', '') and len(帳主) == 1 and (len(見名) <= 1))
                收是帳主 = 收_ in 帳主 or (收_ in ('him', 'her', 'them') and len(帳主) == 1 and (not 主是帳主))
                if not 事 or 主是帳主 == 收是帳主:
                    return _拒('給：看不出是帳主給出去、還是別人給帳主')
                向 = '出' if 主是帳主 else '進'
            if 向 == '進' and 數 and set((w.lower() for w in re.findall('[A-Za-z]+', 段))) & (得 | 主線得):
                m主 = re.match('^(?:then |later |and |also )*([A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey)\\b', 段)
                主_ = m主.group(1) if m主 else ''
                if 事 and (not (帳主 and (主_ in 帳主 or 主_.lower() in ('he', 'she', 'they', '')) and (len(見名 - 帳主) == 0))):
                    return _拒('得到的字：帳不是做動作的人的')
            if 向 == '出' and 數 and 事 and 帳主:
                m主 = re.match('^(?:then |later |and |also )*([A-Z][a-z]+)\\b', 段)
                if m主 and m主.group(1) not in 帳主 and (m主.group(1) not in ('The', 'A', 'An', 'He', 'She', 'They', 'It', 'Then', 'Later', 'There', 'This', 'That', 'Each', 'Every', 'All', 'Some')):
                    return _拒('出去的字：做動作的是帳主以外的人（主體綁定）')
            if 向 == '衝' or len(數) > 1:
                return _拒('if 向 == "衝" or len(數) > 1:')
            if not 數:
                if 向 in ('進', '出'):
                    return _拒('有動作沒有數（used every square）')
                continue
            if 向 == '終':
                return _拒('末量句（N X remained／were left）是狀態不是事件，這一版不讀')
            m後 = re.search('(?<![\\w.])' + re.escape(數[0]) + ' (?:more |of the |of those |of them )?((?:[a-z]+ ){0,2}?[a-z]+?)(?= (?:in|on|at|from|to|into|out|by|for|near|were|was|are|is|that|this|later|first)\\b|$)', 段)
            if m後 and all((認(w) is None and w not in 分離 and (w not in 兩頭) and (w not in 給) for w in m後.group(1).split())):
                物頭們.add(m後.group(1).split()[-1].rstrip('s'))
            if 向 is None:
                向 = 前向 if 前向 in ('進', '出') else '起' if not 事 else None
            if 向 is None:
                return _拒('if 向 is None:')
            if 向 == '起' and 事:
                return _拒('「一開始有」只能有一段，而且要是第一個數（兩本帳的題不是這個幹的）')
            if not 事:
                帳地 = {w for w in 名} | {w.rstrip('s') for w in 名}
                帳主 = set(段名)
            事.append((向, 數[0]))
            前向 = 向
    if len(事) < 2 or 事[0][0] != '起' or len(物頭們) > 1:
        return _拒('if len(事) < 2 or 事[0][0] != "起" or len(物頭們) > 1:')
    if 物字 and 物頭們 and (not 物頭們 & {w.rstrip('s') for w in 物字}):
        return _拒('問的東西跟帳上的東西不是同一種')
    物名 = m問物.group(1).split()[-1].rstrip('s') if m問物 else next(iter(物頭們)) if 物頭們 else 'item'
    for m地 in re.finditer("\\b(?:in|on|inside|at) (?:the |a |an |his |her |their |[A-Z][a-z]+'s )?((?:[a-z]+ )?[a-z]+)(?= |\\?|$)", 問):
        w地 = m地.group(1).split()[-1].rstrip('s')
        if 認(w地) is None and 帳地 and (w地 not in 帳地):
            return _拒('問的地方不是這本帳的地方')
    問名字 = set(re.findall('\\b[A-Z][a-z]+\\b', 問)) - {'How', 'What', 'The', 'A', 'An'}
    if 帳主 and 問名字 - 帳主 or (not 帳主 and 問名字 and 見名 - 問名字):
        return _拒('問的人不是這本帳的人')
    if any((w.startswith('擋:') for w in 問不認)):
        return _拒('問句有擋字', 問不認)
    行 = ['名 處1 = ledger ; 位置', f'名 物1 = {物名} ; 可數 不可分', f't0 量(處1, 物1, x1={事[0][1]})']
    for k, (向, n) in enumerate(事[1:], 1):
        行.append(f"t{k} 移動({('外 -> 處1' if 向 == '進' else '處1 -> 外')}, 物1, x{k + 1}={n})")
    行.append(f'問 處1.物1 @ t{len(事) - 1}')
    return ('\n'.join(行), '識字：一本帳，一開始 ' + 事[0][1] + '，' + '、'.join((('進 ' if a == '進' else '出 ') + n for a, n in 事[1:])))
