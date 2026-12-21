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
                for k in ('泛詞', '份詞', '合計詞', '末詞', '起詞', '物同', '量詞', '群數寫法', '量綱殼', '命令詞', '幾何組合', '問句換說', '多日詞', '日數詞', '時長合計詞', '時長相對詞', '並列散量', '鐘點句', '擁有保管', '物件集合', '移轉句', '率主限', '留原處', '多價買全', '異主詞動帳', '均分組', '樹讀者守門', '持鈔', '模糊量詞', '不定持有', '錢向', '率時長', '不及物得失', '材料耗用', '比率平均', '量材問', '全但', '句尾起詞', '反比施事上位', '取自一容器', '另外有', '原地動作', '量測形容', '數謎', '時長之間'):
                    if k in d:
                        詞[k] = d[k]
        殼們.sort(key=lambda x: -len(x[0]))
        _表 = {'殼們': 殼們, **詞}
    return _表
_虛 = {'are', 'is', 'were', 'was', 'be', 'there', 'in', 'of', 'the', 'a', 'an', 'does', 'do', 'did', 'have', 'has', 'had', 'own', 'owns', 'hold', 'holds', 'keep', 'keeps', 'get', 'gets', 'contain', 'contains', 'with', 'by', 'on', 'at', 'for', 'to', 'that', 'which', 'will', 'would', 'can', 'could', 'they', 'he', 'she', 'his', 'her', 'their', 'its', 'it', 'them', 'all', 'both', 'and', 'much', 'many', 'end', 'up', 'belonging', 'owned', 'held'}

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
            新 = re.sub(規['式'], 規['換'], 新)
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
        m = re.search('\\b(?:of|in|with|belonging to|owned by|held by) ([A-Z][a-z]+|the [a-z]+)\\b', d) or re.search('\\b(?:does|do|did) ([A-Z][a-z]+|the [a-z]+|he|she|they)\\b', d)
        if m:
            持, d = (m.group(1), d[:m.start()] + ' ' + d[m.end():])
    if not 持:
        m = re.search('(?:^|\\s)(his|her|their)\\b', d, re.I)
        if m:
            持 = m.group(1).lower()
    詞們 = [w for w in re.findall('[A-Za-z]+', d) if w.lower() not in _虛 and w[:1].islower()]
    泛 = set(表.get('泛詞', []))
    實 = [w for w in 詞們 if w not in 泛 and (not re.fullmatch('(?:have|own|hold|keep|get|spend|cover|covers|need|needs|sell|sold|buy|bought)', w))]
    物 = 實[-1] if 實 else None
    修 = 實[-2] if len(實) >= 2 else None
    if 屬:
        持 = 屬
    物 = 表.get('物同', {}).get(物.lower(), 物) if 物 else 物
    return {'物': 物, '修': 修, '持': 持, '每': 每, '合計': 合計, '時': 時, '餘': 實[:-2], '動': 動, '群數': 群數}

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
    return ('均', [(p, 物) for p in 人們])
if __name__ == '__main__':
    for q in sys.argv[1:]:
        print(拆殼(q), 讀描述(拆殼(q)[1] or ''))
