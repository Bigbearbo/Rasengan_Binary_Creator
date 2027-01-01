# -*- coding: utf-8 -*-
import json
import os
import re
import 題文正規
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '問句殼.jsonl')
_表 = None

def 載():
    global _表
    if _表 is None:
        殼們, 詞 = ([], {})
        with open(_檔, encoding='utf-8') as f:
            for L in f:
                if not L.strip():
                    continue
                d = json.loads(L)
                if '殼' in d:
                    殼們.append((d['殼'], d['運算']))
                for k in ('泛詞', '份詞', '合計詞', '末詞', '起詞', '物同', '量詞', '群數寫法', '量綱殼', '命令詞', '幾何組合', '問句換說', '多日詞', '日數詞', '時長合計詞', '時長相對詞', '並列散量', '鐘點句', '擁有保管', '物件集合', '移轉句', '率主限', '留原處', '多價買全', '異主詞動帳', '均分組', '樹讀者守門', '持鈔', '模糊量詞', '不定持有', '錢向', '率時長', '不及物得失', '材料耗用', '比率平均', '量材問', '全但', '句尾起詞', '反比施事上位', '取自一容器', '另外有', '原地動作', '量測形容', '數謎', '時長之間', '來源日', '動作族', '總稱'):
                    if k in d:
                        詞[k] = d[k]
        殼們.sort(key=lambda x: -len(x[0]))
        _表 = {'殼們': 殼們, **詞}
    return _表
_虛 = {'are', 'is', 'were', 'was', 'be', 'there', 'in', 'of', 'the', 'a', 'an', 'does', 'do', 'did', 'have', 'has', 'had', 'own', 'owns', 'hold', 'holds', 'keep', 'keeps', 'get', 'gets', 'contain', 'contains', 'with', 'by', 'on', 'at', 'for', 'to', 'that', 'which', 'will', 'would', 'can', 'could', 'they', 'he', 'she', 'his', 'her', 'their', 'its', 'it', 'them', 'all', 'both', 'and', 'much', 'many', 'end', 'up', 'belonging', 'owned', 'held'}

def 來源日不唯一(q: str):
    設 = 載().get('來源日') or {}
    m = re.search('(?:^|(?<=[.!?])\\s+)([^.!?]*\\?)\\s*$', q)
    if not 設 or not m or (not re.search(設['問式'], m.group(1), re.I)):
        return None
    身 = q[:m.start(1)]
    錨們 = {re.sub('\\s+', ' ', x.group(0).lower()) for 式 in 設['錨式'] for x in re.finditer(式, 身, re.I)}
    錨們 = {re.sub('^(?:on|the) ', '', a) for a in 錨們}
    if len(錨們) >= 2:
        return f'【關係讀錯】問句限定來源日，題身有多個日子 {sorted(錨們)}：要分批帳（還沒做），不猜'
    return None

def 多幾個變得失(c: str, 問: str) -> str:
    m = re.match('^(?P<s>[A-Z][a-z]+|he|she|they|we|I|He|She|They|We) (?:had|has|have) (?P<錢>\\$)?(?P<n>\\d[\\d,]*(?:\\.\\d+)?) (?:(?P<x1>[a-z]+) )?(?P<向>more|fewer|less|extra|additional)(?: (?P<x2>[a-z]+(?: [a-z]+)?))?$', c)
    if not m or 'than' in c.split():
        return c
    人 = re.search('\\b(?:would|will|does|do|did|can|could) ([A-Z][a-z]+|he|she|they|we|I)\\b', 問)
    if not 人 or (人[1].lower() != m['s'].lower() and (人[1].lower() in _代詞) == (m['s'].lower() in _代詞)):
        return c
    物 = m['x2'] or m['x1']
    if not 物 and (not m['錢']):
        q = re.match('(?i)how many (?P<x>[a-z]+(?: [a-z]+)?) (?:would|will|does|do|did|can|could)\\b', 問)
        物 = q['x'] if q else 'dollars' if re.match('(?i)how much money\\b', 問) else ''
        if not 物:
            return c
    得 = m['向'] not in ('fewer', 'less')
    單 = m['s'][:1].isupper() and m['s'].lower() not in ('i', 'we', 'they') or m['s'].lower() in ('he', 'she')
    return f"{m['s']} {('get' if 得 else 'lose') + ('s' if 單 else '')} {m['錢'] or ''}{m['n']}{(' ' + 物 if 物 else '')}"
_代詞 = {'he', 'she', 'they', 'we', 'i'}

def 假設沒接上(q: str) -> str | None:
    m = re.search('(?:^|(?<=[.!?])\\s+)([^.!?]*\\?)\\s*$', q)
    if not m or not (子 := re.search('\\b[Ii]f ([^,?]*)', m.group(1))):
        return None
    if re.search('\\b(?:had|has|have) \\$?\\d[\\d,.]* (?:[a-z]+ )?(?:more|fewer|less)\\b(?!.*\\bthan\\b)', 子.group(1)) or (re.search('\\bwould\\b', m.group(1)) and re.search('\\d.*\\b(?:more|fewer|less)\\b.*\\bthan\\b', 子.group(1))) or (re.search('\\bwould\\b', m.group(1)) and re.search("\\b(?:not|never|no)\\b|n't\\b", 子.group(1))):
        return f'【不支援】問句的假設沒接上：if {子.group(1).strip()}'
    return None
_一份 = '(?:(?:the )?(?:length|weight|amount|size) of )?(?:one|a|an|each|every) (?:of the )?(?P<物>[a-z]+)'

def 問一份(q: str) -> str:
    import 單位換算
    m = re.search('(?:^|(?<=[.!?])\\s+)([^.!?]*[.?])\\s*$', q)
    if not m:
        return q
    問 = re.sub(',? if (?:every|each) [a-z]+ (?:takes|gets|has|holds|weighs|is) the same(?: time| length| amount| weight| size)?\\?$', '?', m.group(1))
    單 = '(?P<單>[a-z]+)'
    for 式 in (f'(?:Express|Give|State|Report|Write) {_一份} in {單}\\.', f'In {單}, how (?:long|much|heavy|tall|wide) (?:is|does) {_一份}(?: weigh)?\\?', f'What is {_一份} in {單}\\?', f'(?:What|How much) does {_一份} weigh in {單}\\?'):
        g = re.fullmatch(式, 問)
        if g and 單位換算.單位(g['單']):
            問 = f"How many {g['單']} is each {g['物']}?"
            break
    else:
        import 拔問
        命 = '|'.join(拔問.命令詞())
        g = re.fullmatch(f'(?:(?i:{命}|report|write) the amount (?:of [a-z]+ )?in (?:each|one) (?P<物>[a-z]+) in {單}\\.)', 問)
        if g and 單位換算.單位(g['單']):
            問 = f"How many {g['單']} are in each {g['物']}?"
    if (g := re.fullmatch(f'How many {單} (?P<v>is|does) (?:one|a|an) (?P<物>[a-z]+)(?P<尾> weigh)?\\?', 問)):
        if (量 := 單位換算.單位(g['單'])) and 量.dim != 單位換算.單位('dollar').dim:
            問 = f"How many {g['單']} {g['v']} each {g['物']}{g['尾'] or ''}?"
    return q[:m.start(1)] + 問 if 問 != m.group(1) else q

def 假設子句入身(q: str) -> str:
    q = re.sub('\\b([Hh]ow (?:many|much)(?: [a-z]+)?) (?:is|are) (?:that|this) (?=(?:per|each|every) [a-z]+\\?\\s*$)', '\\1 ', q)
    m = re.search('(?:^|(?<=[.!?])\\s+)([^.!?]*\\?)\\s*$', q)
    if not m:
        return q
    問 = m.group(1)
    分 = '[^,?]*\\d[^,?]* (?:is|are) (?:split|divided|shared|cut|broken)'
    主 = '(?:[A-Z][a-z]+|he|she|they|we|I|He|She|They|We)'
    g = re.match(f'^If (?P<c>{主} [^,?]*\\d[^,?]*|{分}\\b[^,?]*), (?P<q>(?:how|what) [^?]*\\?)$', 問) or re.match(f'^(?P<q>(?:How|What) [^?]*?),? if (?P<c>{主} [^?]*\\d[^?]*)\\?$', 問)
    if not g:
        return q
    c = 多幾個變得失(g.group('c'), g.group('q'))
    if re.search('^\\S+(?:,? (?:and )?[A-Z][a-z]+)* (?i:had|has|have|is|are|was|were|would|could|should|will|wants?|needs?|plans?)\\b|\\b(?:more than|less than|fewer than|at least|at most|instead)\\b', c):
        return q
    import 每句出事實 as M

    def _字(s):
        return re.findall('[a-z]+|\\d+', s.lower())
    if any((_字(s) == _字(c) for s in M._句們(q[:m.start(1)]))):
        return q
    c = c[0].upper() + c[1:]
    qq = g.group('q')
    qq = qq[0].upper() + qq[1:]
    return q[:m.start(1)] + c + '. ' + qq.rstrip('?') + '?'

def 問動不符率(q: str):
    族們 = 載().get('動作族') or {}
    m = re.search('(?:^|(?<=[.!?])\\s+)([^.!?]*\\?)\\s*$', q)
    if not 族們 or not m:
        return None
    身 = q[:m.start(1)].lower()
    if not re.search('\\b(?:per|an|each|every|a) (?:hour|minute|day|week|second)\\b', 身):
        return None
    問字 = set(re.findall('[a-z]+', m.group(1).lower()))
    身字 = set(re.findall('[a-z]+', 身))
    for 族, 字 in 族們.items():
        if 問字 & set(字) and (not 身字 & set(字)):
            別 = [k for k, v in 族們.items() if k != 族 and 身字 & set(v)]
            if 別:
                return f'【關係讀錯】問句問的動作（{族}）題身沒給，題身的率是 {別} 的'
    return None

def 外人買無來源(q: str):
    顧 = (載().get('異主詞動帳') or {}).get('顧客買') or {}
    if not 顧:
        return None
    import 每句出事實 as M
    句們 = M._句們(q or '')
    動 = '|'.join(map(re.escape, 顧.get('動', [])))
    for i, s in enumerate(句們[:-1]):
        m = re.match(f'^(?:The|A|An) (?P<h>[a-z]+) (?:{動}) (?P<n>\\d+) (?:more |additional |extra )?(?P<o>[a-z]+)(?P<尾>[^.]*)\\.?$', s)
        if not m or m['h'] in 顧.get('顧客', []):
            continue
        o = M._幹(m['o'])
        持們 = [t for t in 句們[:i] if not re.match(f"(?i)^(?:the |a |an )?(?:[a-z]+ )?{re.escape(m['h'])}\\b", t) and re.search(f"\\b(?:has|had|have|owns|owned|holds|held|sells|sold|stocks|stocked)\\b \\d+ {re.escape(m['o'])}\\b", t)]
        if not 持們:
            continue
        mf = re.search('\\bfrom (?:the |a |an )?([a-z]+)', m['尾'])
        if mf and any((re.match(f'^(?:The |A |An )?{re.escape(mf.group(1))}\\b', t, re.I) for t in 持們)):
            continue
        return f"【關係讀錯】{m['h']} 買 {o} 沒寫是跟題身的持有者買（主詞不是顧客類），不猜：{s}"
    return None

def 問後事件非末(q: str):
    m = re.search('(?:^|(?<=[.!?])\\s+)([^.!?]*\\?)\\s*$', q)
    if not m:
        return None
    mc = re.search('(?i)\\bafter ([^?,]*\\d[^?,]*)\\?\\s*$', m.group(1)) or re.search('(?i)^after ([^?,]*\\d[^?,]*),', m.group(1))
    if not mc:
        return None
    import 每句出事實 as M
    身們 = M._句們(q[:m.start(1)])
    虛 = {'the', 'a', 'an', 'to', 'of', 'on', 'in', 'at', 'for', 'from', 'with', 'and', 'his', 'her', 'their', 'its', 'he', 'she', 'they', 'it', 'had', 'has', 'have'}
    字 = [w for w in re.findall('[a-z]+|\\d+(?:\\.\\d+)?', mc.group(1).lower()) if w not in 虛]
    if len(字) < 3:
        return None
    中 = [i for i, s in enumerate(身們) if all((re.search('\\b' + re.escape(w) + '\\b', s.lower()) for w in 字))]
    if not 中:
        錨 = (載().get('來源日') or {}).get('錨式')
        錨 = '|'.join((f'(?:{x})' for x in 錨)) if isinstance(錨, list) else 錨
        時 = re.findall(錨, mc.group(1), re.I) if 錨 else []
        if 時:
            剩 = re.sub(錨, ' ', mc.group(1), flags=re.I)
            字2 = [w for w in re.findall('[a-z]+|\\d+(?:\\.\\d+)?', 剩.lower()) if w not in 虛]
            if len(字2) >= 3 and any((all((re.search('\\b' + re.escape(w) + '\\b', s.lower()) for w in 字2)) for s in 身們)):
                return f'【關係讀錯】問句 after 子句的時間（{mc.group(1)}）題身沒有那一次'
        return None
    if 中 == [len(身們) - 1]:
        return None
    if len(中) > 1:
        return f'【關係讀錯】問句 after 子句指到題身兩句以上（哪一次之後不明）：{mc.group(1)}'
    return f'【關係讀錯】問句問的是中間時點（after 子句指到題身第 {中[0] + 1} 句，不是最後）：{mc.group(1)}'

def 問後事件切題(q: str) -> list:
    m = re.search('(?:^|(?<=[.!?])\\s+)([^.!?]*\\?)\\s*$', q)
    if not m:
        return []
    問 = m.group(1)
    mc = re.search('(?i)\\s+after ([^?,]*\\d[^?,]*)\\?\\s*$', 問)
    if mc:
        新問 = 問[:mc.start()] + '?'
    else:
        mc = re.search('(?i)^after ([^?,]*\\d[^?,]*),\\s*', 問)
        if not mc:
            return []
        新問 = 問[mc.end():]
        新問 = 新問[:1].upper() + 新問[1:]
    import 每句出事實 as M
    身們 = M._句們(q[:m.start(1)])
    虛 = {'the', 'a', 'an', 'to', 'of', 'on', 'in', 'at', 'for', 'from', 'with', 'and', 'his', 'her', 'their', 'its', 'he', 'she', 'they', 'it', 'had', 'has', 'have'}
    字 = [w for w in re.findall('[a-z]+|\\d+(?:\\.\\d+)?', mc.group(1).lower()) if w not in 虛]
    if len(字) < 3:
        return []
    中 = [i for i, s in enumerate(身們) if all((re.search('\\b' + re.escape(w) + '\\b', s.lower()) for w in 字))]
    return [' '.join(身們[:i + 1]) + ' ' + 新問 for i in 中]

def 問句換說(q: str) -> str:
    表 = 載()
    規們 = 表.get('問句換說') or []
    m = re.search('(?:^|(?<=[.!?])\\s+)([^.!?]*\\?)\\s*$', q)
    if not m:
        命 = '|'.join((re.escape(w) for w in sorted(表.get('命令詞') or [], key=len, reverse=True)))
        m = 命 and re.search(f'(?:^|(?<=[.!?])\\s+)((?:[A-Z][^.!?]*?,\\s+)?(?i:{命})\\b[^.!?]*\\.)\\s*$', q)
    if not 規們 or not m:
        return q
    問, 身 = (m.group(1), q[:m.start(1)])
    多日 = any((re.search('\\b' + re.escape(w) + '\\b', 身, re.I) for w in 表.get('多日詞', [])))
    import 事實行說話 as S
    新 = 問
    命式 = '(?i:' + '|'.join((re.escape(w) for w in sorted(表.get('命令詞') or [], key=len, reverse=True))) + ')'
    前子句 = ''
    if (mq := re.match(f'^([^.!?]*?,\\s+)(?={命式}\\b)', 新)):
        前子句, 新 = (mq.group(1), 新[mq.end(1):])
        新 = 新[0].upper() + 新[1:]
        問 = 新
    for 規 in 規們:
        if 規.get('守') == '單日' and 多日:
            continue
        式 = 規['式'].replace('{命}', 命式)
        規 = dict(規, 式=式)
        g = re.search(式, 新)
        if not g:
            continue
        if 規.get('守') == '日數合':
            import 思考迴圈_方程 as _方
            n = 2 if g.group('n') == 'both' else _方._值(g.group('n'))
            日們 = {w for w in 表.get('日數詞', []) if re.search('\\b' + re.escape(w) + '\\b', 身, re.I)}
            if len(日們) != n:
                continue
            新 = 新[:g.start()] + 規['換'] + 新[g.end():]
            continue
        if not g.groupdict():
            新 = re.sub(式, 規['換'], 新)
            continue
        d = {k: v for k, v in g.groupdict().items() if v is not None}
        if '物' in d:
            d['物複'] = S.複(d['物'])
        新 = 新[:g.start()] + 規['換'].format(**d) + 新[g.end():]
    if 新 != 問 and 新.endswith('.') and re.match('(?i)how\\b', 新):
        新 = 新[:-1] + '?'
    if 新 == 問:
        return q
    if 前子句:
        新 = 前子句 + 新[0].lower() + 新[1:]
    return 身 + 新

def 拆殼(問):
    表 = 載()
    q = re.sub('\\s+', ' ', 問.strip().rstrip('?').strip())
    for 殼, 運 in 表['殼們']:
        if q.lower().startswith(殼 + ' '):
            return (運, q[len(殼) + 1:])
    return (None, None)

def 讀描述(描述, 帳主們=(), 平均=False):
    表 = 載()
    d = ' ' + 描述 + ' '
    屬 = None
    if 帳主們:
        m = re.search("\\b(?:[A-Z][a-z]+'s?|[Hh]is|[Hh]er|[Tt]heir) (" + '|'.join(map(re.escape, sorted(帳主們, key=len, reverse=True))) + ')\\b', d)
        if m:
            屬, d = (m.group(1), d[:m.start()] + ' ' + d[m.end():])
    量詞 = 表.get('量詞', [])
    if 量詞:
        d = re.sub('\\b(?:' + '|'.join(map(re.escape, 量詞)) + ') of\\b', ' ', d)
    群數 = None
    import 思考迴圈_方程 as _方
    群 = 表.get('群數寫法', {})
    介, 每人, 關 = (群.get('介詞', []), 群.get('每人', []), 群.get('關係代詞', []))
    數式 = '(\\d+|[a-z]+)'
    m = None
    if 介:
        for m0 in re.finditer('\\b(?:' + '|'.join(map(re.escape, 介)) + ') (?:all )?(?:the )?' + 數式 + ' ([a-z]+)\\b', d):
            n = _方._值(m0.group(1))
            if n is not None and n >= 2 and (n == int(n)):
                m, 群數 = (m0, int(n))
                break
    if m is None and 平均 and 每人:
        m = re.search('\\b(?:(?:' + '|'.join(map(re.escape, 關)) + ') )?(?:each|every) (?:' + '|'.join(map(re.escape, 每人)) + ')\\b', d) if 關 else None
        if m:
            群數 = '每'
    if m:
        d = d[:m.start()] + ' ' + d[m.end():]
    import 每句出事實 as M
    動 = [w for w in re.findall('[a-z]+', d) if M._方向().get(w) in ('得', '失')]
    for w in 動:
        d = re.sub('\\b' + re.escape(w) + '\\b', ' ', d)
    if 關:
        d = re.sub('\\b(?:' + '|'.join(map(re.escape, 關)) + ')\\b', ' ', d)
    合計 = any((re.search('\\b' + re.escape(w) + '\\b', d, re.I) for w in 表.get('合計詞', [])))
    for w in 表.get('合計詞', []):
        d = re.sub('\\b' + re.escape(w) + '\\b', ' ', d, flags=re.I)
    時 = '末'
    if any((re.search('\\b' + re.escape(w) + '\\b', d, re.I) for w in 表.get('起詞', []))):
        時 = '起'
    for w in 表.get('起詞', []) + 表.get('末詞', []):
        d = re.sub('\\b' + re.escape(w) + '\\b', ' ', d, flags=re.I)
    每 = None
    份 = '|'.join(map(re.escape, 表.get('份詞', [])))
    m = re.search("\\b(?:1|one|a|an|each|every) ([a-z]+)'s (?:" + 份 + ')\\b', d) if 份 else None
    if m:
        每, d = (m.group(1), d[:m.start()] + ' ' + d[m.end():])
    m = re.search('\\b(?:in|on|for|into) (?:each|every) ([a-z]+)\\b|\\beach ([a-z]+) (?:get|gets|receive|receives|have|has|hold|holds)\\b', d)
    if m and (not 每):
        每, d = (m.group(1) or m.group(2), d[:m.start()] + ' ' + d[m.end():])
    持 = None
    m = re.search("\\b([A-Z][a-z]+)'s\\b", d)
    if m:
        持, d = (m.group(1), d[:m.start()] + ' ' + d[m.end():])
    多字 = sorted((p for p in 帳主們 if ' ' in p), key=len, reverse=True)
    if not 持 and 多字:
        m = re.search('\\b(?:does|do|did|of|in|on|at|inside|for) the (' + '|'.join(map(re.escape, 多字)) + ')\\b', d)
        if m:
            持, d = ('the ' + m.group(1), d[:m.start()] + ' ' + d[m.end():])
    if not 持 and 帳主們:
        m = re.search('\\b(?:in|on|at|inside) the [a-z]+ (' + '|'.join(map(re.escape, sorted(帳主們, key=len, reverse=True))) + ')\\b', d)
        if m:
            持, d = ('the ' + m.group(1), d[:m.start()] + ' ' + d[m.end():])
    if not 持:
        m = re.search('\\b(?:of|in|with|belonging to|owned by|held by) ([A-Z][a-z]+|the [a-z]+)\\b', d) or re.search('\\b(?:does|do|did|will|would) ([A-Z][a-z]+|the [a-z]+|he|she|they)\\b', d)
        if m:
            持, d = (m.group(1), d[:m.start()] + ' ' + d[m.end():])
    if not 持:
        m = re.search('\\b(he|she|[A-Z][a-z]+|the [a-z]+) (?:has|had|owns|owned|keeps|kept|holds|held|(?:will|would|is going to) (?:have|own|keep|hold))\\b|\\b(they) (?:have|had|own|owned|keep|kept|hold|held|(?:will|would|are going to) (?:have|own|keep|hold))\\b', d)
        if m and (m.group(1) or '').lower() not in ('there', 'it', 'this', 'that', 'what', 'which', 'who'):
            持, d = (m.group(1) or m.group(2), d[:m.start()] + ' ' + d[m.end():])
    if not 持:
        m = re.search('(?:^|\\s)(his|her|their)\\b', d, re.I)
        if m:
            持 = m.group(1).lower()
    詞們 = [w for w in re.findall('[A-Za-z]+', d) if w.lower() not in _虛 and w[:1].islower()]
    人名剩 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', d) if w.lower() not in _虛] if not 持 else []
    泛 = set(表.get('泛詞', []))
    實 = [w for w in 詞們 if w not in 泛 and (not re.fullmatch('(?:have|own|hold|keep|get|spend|cover|covers|need|needs|sell|sold|buy|bought)', w))]
    物 = 實[-1] if 實 else None
    修 = 實[-2] if len(實) >= 2 else None
    if 屬:
        持 = 屬
    物 = 表.get('物同', {}).get(物.lower(), 物) if 物 else 物
    return {'物': 物, '修': 修, '持': 持, '每': 每, '合計': 合計, '時': 時, '餘': 實[:-2] + 人名剩, '動': 動, '群數': 群數}

def _幹(w):
    import 每句出事實 as M
    return M._幹(w)

def 簿帳們(簿):
    人反 = {v: k for k, v in 簿.人.items()}
    物反 = {v: k for k, v in 簿.物.items()}
    out = set()

    def _加(人, 物):
        if 人 in 人反 and 物 in 物反 and (人反[人] not in ('*', '外')):
            out.add((人反[人], 物反[物]))
    for f in 簿.事實:
        if f[0] == '量' and len(f) > 4:
            _加(f[3], f[4])
        elif f[0] == '移轉' and len(f) > 5:
            _加(f[3], f[5])
            _加(f[4], f[5])
        elif f[0] == '比較' and len(f) > 5:
            for x in (f[3], f[4]):
                m = re.fullmatch('([^.@]+)\\.([^.@]+)(?:@.*)?', str(x))
                if m:
                    _加(m.group(1), m.group(2))
                else:
                    _加(str(x), f[5])
    return out

def 改寫(問, 讀):
    import 事實行說話 as S
    運, 描述 = 拆殼(問)
    if 運 is None:
        return (None, None)
    見 = sorted((p for p in set(讀.見) | 簿帳們(讀.簿) if None not in p))
    g = 讀描述(描述, {p for p, _ in 見 if p[:1].islower()}, 平均=運 == '平均')
    if g['餘']:
        return ('拒', f"【不支援】所求描述有沒對上簿的詞：{g['餘']}（不猜）")
    if g['動'] and 運 != '平均' and (len(g['動']) == 1) and (not getattr(讀, '_問改寫中', False)) and (m動 := re.fullmatch('([a-z]+(?: [a-z]+)?) (he|she|they|[A-Z][a-z]+) ' + re.escape(g['動'][0]), 描述.strip())):
        import 共用前處理
        return ('改', f"How many {m動[1]} did {m動[2]} {共用前處理.原形(g['動'][0])}?")
    if g['動'] and 運 != '平均':
        return ('拒', f"【不支援】所求描述有事件動詞 {g['動']}（問的是事件量，不當持有改寫）")
    if 運 == '平均':
        return _平均(g, 見, 讀)
    合計 = g['合計'] or 運 == '合計'
    物 = _幹(g['物']) if g['物'] else None

    def _同物(o):
        return 物 is None or o == 物 or o.endswith(' ' + 物)
    if g['每']:
        份們 = [(y, o) for y, o in getattr(讀, '平分份', {}) if (_幹(g['每']) == y or 物 is None) and _同物(o)]
        if len(份們) != 1:
            return ('拒', f"【關係讀錯】問每份，簿上平分的格不唯一：{份們 or '沒有'}")
        y, o = 份們[0]
        import 每句出事實 as M
        if M._平分後有事(讀, (y, o)):
            return ('拒', '【不支援】平分之後每份又有事件這版不接')
        return ('改', f'How many {S.複(o)} are in each {y}?')
    持 = g['持']
    複數持 = 持 in ('they', 'their')
    if 複數持:
        持, 合計 = (None, True)
    人們 = sorted({p for p, o in 見 if _同物(o)})
    if 複數持 and len(人們) < 2:
        return ('拒', f'【關係讀錯】問句說 they／their（多人），簿上這個物只有 {人們} 有帳（不猜）')
    if 持 in ('he', 'she', 'his', 'her'):
        具 = [p for p in 人們 if p[:1].isupper()] or 人們
        if not 具 and hasattr(讀, '_唯一人物'):
            u = 讀._唯一人物({'his': 'he', 'her': 'she'}.get(持, 持))
            具 = [u] if u else []
        if len(具) > 1:
            from 句子成分 import _中性名
            import 事件框架
            代性 = 'm' if 持 in ('he', 'his') else 'f'
            性們 = [None if p.lower() in _中性名 else 事件框架._性別(p) for p in 具]
            具2 = [p for p, g in zip(具, 性們) if g == 代性] if None not in 性們 else 具
            if len(具2) == 1:
                具 = 具2
        if len(具) != 1:
            return ('拒', f'【關係讀錯】問句代名詞 {持} 指誰不唯一：{具}')
        持 = 具[0]
    elif 持:
        持 = re.sub('^the ', '', 持)
        尾 = sorted({p for p, _ in 見 if p.endswith(' ' + 持)}) if ' ' not in 持 else []
        if 持 not in 人們 and (not any((p == 持 for p, _ in 見))) and (len(尾) == 1):
            持 = 尾[0]
        if 持 not in 人們 and (not any((p == 持 for p, _ in 見))):
            return ('拒', f'【關係讀錯】問的持有者 {持} 簿上沒有帳')
    if not 持:
        if not 人們:
            return ('拒', f'【關係讀錯】問的物 {物} 簿上沒有帳')
        if len(人們) == 1:
            持 = 人們[0]
        else:
            頭們 = {o.split()[-1] for p, o in 見 if _同物(o)}
            if len(頭們) != 1:
                return ('拒', f'【關係讀錯】合計的物不唯一：{sorted(頭們)}')
            if isinstance(g['群數'], int) and g['群數'] != len(人們):
                return ('拒', f"【關係讀錯】問句說 {g['群數']} 個，簿上這個物有帳的是 {人們}")
            return ('改', f'How many {S.複(頭們.pop())} are there in total?')
    物們 = sorted({o for p, o in 見 if p == 持 and _同物(o)})
    頭們 = {o.split()[-1] for o in 物們}
    if not 物們 and 物 and (not g['修']):
        from 常識 import 集合 as _集
        全 = sorted({o for p, o in 見 if p == 持})
        if len(全) >= 2 and all((物 in {w for w, _ in _集.上位鏈(o.split()[-1])} for o in 全)):
            if g['時'] == '起':
                return ('拒', '【不支援】上位詞合計問起始')
            return ('綁', [(持, o) for o in 全])
    if not 物們:
        return ('拒', f'【關係讀錯】{持} 在簿上沒有 {物} 的帳')
    if 物 is None and len(頭們) != 1:
        return ('拒', f'【關係讀錯】{持} 有多種物（{sorted(物們)}），問句沒指定')
    頭 = 物 if 物 else 頭們.pop()
    修 = g['修'] if g['修'] and f"{g['修']} {頭}" in 物們 else None
    if g['修'] and (not 修):
        return ('拒', f"【關係讀錯】{持} 沒有 {g['修']} {頭} 這個子類帳（不猜）")
    名 = 持 if 持[:1].isupper() else 'the ' + 持
    return ('改', f"How many {(修 + ' ' if 修 else '')}{S.複(頭)} does {名} have {('at first' if g['時'] == '起' else 'now')}?")

def _平均(g, 見, 讀):
    物 = _幹(g['物']) if g['物'] else None
    if not 物 or g['持'] or g['修']:
        return ('拒', '【不支援】平均問句要沒有持有者、沒有子類（這版）')
    人們 = sorted({p for p, o in 見 if o == 物})
    if len(人們) < 2 or (isinstance(g['群數'], int) and g['群數'] != len(人們)):
        return ('拒', f"【關係讀錯】平均的人數對不上：問句 {g['群數']}，簿上 {人們}")
    本文 = 題文正規.切句(讀.原文 or '', '舊問句前')[0]
    if not g['動'] or not all((re.search('\\b' + re.escape(w) + '\\b', 本文) for w in g['動'])):
        return ('拒', f"【關係讀錯】平均問的動詞 {g['動']} 題身沒用過")
    簿 = 讀.簿
    for p in 人們:
        行 = [f for f in 簿.事實 if f[0] == '量' and f[3] == 簿.人號(p) and (f[4] == 簿.物號(物)) or (f[0] != '量' and 簿.人號(p) in f[3:5] and (len(f) > 5) and (f[5] == 簿.物號(物)))]
        if not all((f[0] == '量' and isinstance(f[5], str) and (簿.量名.get(f[5], 0) is None) or (f[0] == '移轉' and f[3] == '外') for f in 行)):
            return ('拒', f"【關係讀錯】{p} 的 {物} 不只是 {g['動']} 來的（有起始量或別的事件）")
        句們 = 題文正規.切句(本文, '舊無問號')
        for f in 行:
            if f[0] != '移轉':
                continue
            mi = re.search('句(\\d+)', str(簿.行角色.get(f[1], '')))
            s = 句們[int(mi.group(1))] if mi and int(mi.group(1)) < len(句們) else ''
            if s and (not all((re.search('\\b' + re.escape(w) + '\\b', s) for w in g['動']))):
                return ('拒', f"【關係讀錯】{p} 的 {物} 有不是 {g['動']} 得來的事件（{s or f[1]}）")
    return ('均', [(p, 物) for p in 人們])
if __name__ == '__main__':
    for q in sys.argv[1:]:
        print(拆殼(q), 讀描述(拆殼(q)[1] or ''))
