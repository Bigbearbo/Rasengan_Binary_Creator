# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 題文正規

def 題給量擋下(q: str) -> str | None:
    import 率時長
    import 問句讀法
    因 = 模糊量(q) or 混類事件(q) or 率時長.時率跨日缺工時(q) or 率時長.反比工時(q) or 題文正規.泛稱指不明(q) or 題文正規.選一不明(q) or 正在增減沒寫數(q) or 問句讀法.假設沒接上(q)
    if not 因 and isinstance((指 := 題文正規.全指對象(q)), str):
        因 = 指
    return 因
_正在 = re.compile('\\b(?:is|are|was|were) (?:[a-z]+ly |also |still |now )?(?P<動>[a-z]+ing)(?P<粒> (?:away|out|up|off))?(?: (?:his|her|their|the|some|some of|more|some more|of|them))*(?: [a-z]+){0,2}? (?P<物>[a-z]+)\\b', re.I)
_問還有幾個 = re.compile('\\bhow many (?:[a-z]+ ){0,2}?(?P<物>[a-z]+) (?:(?:does|do|did|will) .+ (?:have|has|own|keep)\\b|(?:are|were|is) (?:there|left|remaining)|remain)', re.I)

def 正在增減沒寫數(q: str) -> str | None:
    import 每句出事實
    句們 = [s for s in 題文正規.切句(q) if s.strip()]
    if len(句們) < 3 or not (問 := _問還有幾個.search(句們[-1])):
        return None
    幹, 方 = (每句出事實._幹, 每句出事實._方向())
    物, 有數 = (幹(問['物'].lower()), re.compile('\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|half|all|rest|none|twice)\\b', re.I))
    for i, s in enumerate(句們[:-1]):
        if 有數.search(s) or not any((re.search('\\d', t) and 物 in {幹(w) for w in re.findall('[a-z]+', t.lower())} for t in 句們[:i])):
            continue
        for m in _正在.finditer(s):
            向 = 方.get(m['動'].lower())
            if 向 not in ('得', '失') or 物 not in {幹(w) for w in re.findall('[a-z]+', s[m.start('動') + len(m['動']):].lower())}:
                continue
            後 = 句們[i + 1:-1]
            if any((有數.search(t) and any((方.get(w) == 向 for w in re.findall('[a-z]+', t.lower()))) for t in 後)) or any((re.search('\\b(?:now|left|remain\\w*)\\b.*\\d|\\d.*\\b(?:left|remain\\w*)\\b', t, re.I) for t in 後)):
                continue
            return f"【規則守門】正在{('得到' if 向 == '得' else '失去')}所問的東西，但沒說幾個（未知量）：{s[:60]}"
    return None

def 問法跟題身對不上(q: str) -> str | None:
    import 世界事實
    import 問句讀法
    return 世界事實.率主限題文(q) or 世界事實.問人不在題身(q) or 世界事實.留原處(q) or 世界事實.異主詞動帳(q) or 問句讀法.來源日不唯一(q) or 世界事實.百分鏈守門題文(q) or 問句讀法.問後事件非末(q) or 問句讀法.問動不符率(q) or 問句讀法.外人買無來源(q)

def 問擁有卻只寫借還(q: str) -> tuple | None:
    import 每句出事實
    import 問句讀法 as _問讀
    _管 = _問讀.載().get('擁有保管') or {}
    _原句 = 題文正規.切句(q)
    if not (len(_原句) > 1 and _管):
        return None
    _身詞 = set(re.findall('[a-z]+', ' '.join(_原句[:-1]).lower()))
    _問詞 = set(re.findall('[a-z]+', _原句[-1].lower()))
    if not (_身詞 & set(_管.get('保管動詞', [])) and _問詞 & set(_管.get('擁有問詞', []))):
        return None
    _保 = [w.lower() for w in _管.get('保管動詞', []) + _管.get('歸還詞', [])]

    def _是保管句(s):
        return any((re.search(f'\\b{re.escape(w)}\\b', s.lower()) for w in _保))

    def _有事件(s, 除=()):
        low = re.sub('|'.join((f'\\b{re.escape(w)}\\b' for w in 除)), ' ', s.lower()) if 除 else s.lower()
        return any((每句出事實._方向().get(w) for w in re.findall('[a-z]+', low)))
    _留 = [s for s in _原句[:-1] if not _是保管句(s)]
    _拿 = [s for s in _原句[:-1] if _是保管句(s)]
    if _留 and (not any((_有事件(s, _保) for s in _拿))) and (not any((_有事件(s) for s in _留))):
        return (' '.join(_留 + _原句[-1:]), len(_拿))
    return (None, 0)

def 得失沒寫數(q: str) -> str | None:
    import 每句出事實
    _句s = 每句出事實._句們(q)
    _子s = []
    for _i, 句 in enumerate(_句s[:-1]):
        _分 = [c for c in re.split(',?\\s+(?:and|but|then|while)\\s+|;\\s*', 句) if c.strip()]
        for _j, c in enumerate(_分):
            _子s.append((c, 句, ' '.join(_分[_j + 1:] + _句s[_i + 1:-1])))
    for 句, _整, _後 in _子s:
        if re.search('\\b(?:[Nn]ow|[Tt]hen|[Aa]fterwards?|[Ii]n the end)\\b[^.?!]*\\b(?:has|have|had|are|is|were|was)\\s+\\d', _後):
            continue
        if not 每句出事實._數們(句) and (not re.search('\\b(?:had|has|have)\\s+(?:some|a few|several)\\b', 句)) and (not re.search('\\b(?:twice|half|times|double[ds]?|triple[ds]?|as many|as much|thirds?|quarters?|fifths?|percent|all|rest|remaining|same)\\b|\\d', 句, re.I)) and re.search('\\b(?:some|a few|several|a (?:handful|bunch|pile|packet|batch|load|stack|bag|box|heap|pocketful|number) of|more)\\b', 句, re.I) and (any((每句出事實._方向().get(w.lower()) for w in re.findall('[A-Za-z]+', _整))) or 每句出事實._被動事件.search(_整)):
            return f'【規則守門】有得失事件但沒寫數（未知量）：{句[:60]}'
    return None

def 每人一份沒寫人數(q: str) -> str | None:
    import 每句出事實
    for 句 in 每句出事實._句們(q)[:-1]:
        me = re.search('\\b(?:to|for|among|between|with) each of (?:his|her|their|the|its|my|our) ([a-z]+)\\b', 句)
        if me and (not re.search('\\b\\d+(?:\\.\\d+)? (?:[a-z-]+ ){0,2}?' + re.escape(me.group(1)) + '\\b', q)):
            return f'【規則守門】每人一份但人數沒寫（未知量）：{句[:60]}'
    return None

def 合作完工守門(q: str) -> dict | None:
    import 每句出事實
    表 = 題文正規.載().get('合作完工') or {}
    if not 表:
        return None
    句們 = 每句出事實._句們(q)
    if len(句們) < 3:
        return None
    m問 = re.search('[^.!?]*\\?\\s*$', q)
    問 = m問.group(0) if m問 else 句們[-1]
    一起 = '|'.join((re.escape(w) for w in 表.get('一起詞') or []))
    完 = [s for s in 句們[:-1] if re.search(表['完工句'], s, re.I)]
    if len(完) < 2:
        return None
    import 合作完工
    from 交模擬算 import 算一張表, 轉成分數
    合表 = 合作完工.讀表(q)
    if isinstance(合表, str) and 合表 != '不歸':
        r = 算一張表(合表)
        if r.get('判') == '答' and r.get('值') is not None:
            return {'判': '答', '答': str(轉成分數(r['值'])), '因': '', '表': 合表, '類': '答', '來源': '合作完工'}
    if not (re.search(表['問時間'], 問, re.I) and 一起 and re.search(f'\\b(?:{一起})\\b', 問, re.I)):
        return None
    return {'判': '拒', '答': None, '因': f'【規則守門】各自完工時間＋一起做（合作率 1/N 相加，時數不能直接相加）還沒做：{問[:60]}', '表': '', '類': '規則守門', '來源': '守門'}

def 混類事件(q: str) -> str | None:
    import 每句出事實
    句們 = [s for s in 題文正規.切句(q) if s]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    m = re.search('(?i)\\bhow many ([a-z]+) ([a-z]+)\\b', 句們[-1])
    if not m:
        return None
    修, 頭 = (m.group(1).lower(), m.group(2).lower())
    幹 = re.sub('(?:es|s)$', '', 頭) if len(頭) > 3 else 頭
    頭樣 = re.escape(幹) + '(?:s|es)?'
    本 = 句們[:-1]
    修們 = set()
    for s in 本:
        修們 |= {w.lower() for w in re.findall('(?i)\\b\\d[\\d,]*\\s+([a-z]+)\\s+' + 頭樣 + '\\b', s)}
        if re.search('(?i)\\b' + 頭樣 + '\\b', s):
            for e in re.finditer('(?i)\\beither ([a-z]+) or ([a-z]+)\\b', s):
                修們 |= {e.group(1).lower(), e.group(2).lower()}
    if 修 not in 修們 or len(修們) < 2:
        return None
    方向 = 每句出事實._方向()
    for s in 本:
        if re.search('(?i)\\b\\d[\\d,]*\\s+' + 頭樣 + '\\b', s) and (any((方向.get(w.lower()) for w in re.findall('[A-Za-z]+', s))) or 每句出事實._被動事件.search(s)):
            return f'【規則守門】事件只寫 {頭}（沒說是哪一類），問 {修} {頭} 算不出：{s[:60]}'
    return None

def 整箱移出沒扣(q: str) -> str | None:
    句們 = 題文正規.切句(q)
    if len(句們) < 3:
        return None
    身, 問 = (' '.join(句們[:-1]), 句們[-1].lower())
    層 = re.findall('(?i)\\beach ([a-z]+?)e?s? (?:contains?|has|holds?|is filled with) \\d+ ([a-z]+?)e?s?\\b', 身) + re.findall('(?i)\\b([a-z]+?)e?s?,? each (?:containing|holding|with) \\d+ ([a-z]+?)e?s?\\b', 身) + [(a, b) for a, b, _ in re.findall('(?i)\\b([a-z]+?)e?s?,? each (?:containing|holding|with) \\d+ ([a-z]+?)e?s? of \\d+ ([a-z]+)', 身)] + [(b, c) for _, b, c in re.findall('(?i)\\b([a-z]+?)e?s?,? each (?:containing|holding|with) \\d+ ([a-z]+?)e?s? of \\d+ ([a-z]+?)e?s?\\b', 身)]
    外們 = {a.lower() for a, b in 層} - {b.lower() for a, b in 層}
    內們 = {b.lower() for a, b in 層} & {a.lower() for a, b in 層}
    if not 外們 or not 內們:
        return None
    for 外 in 外們:
        if re.search(f'(?i)\\b(?:sends?|sent|sells?|sold|gives?|gave|ships?|shipped|removes?|removed|donates?|donated|loses?|lost)\\b(?: away| out)? (?:\\d+|all|half) (?:of (?:the|these|its|his|her|their) )?(?:more |unopened |full |sealed |identical )*{外}', 身):
            return f'整個 {外} 移出，兩層裝的底沒接到 {外} 帳'
    return None

def 跨日時刻(q: str) -> str | None:
    d = 題文正規.載().get('跨日時刻') or {}
    句們 = 題文正規.切句(q)
    身 = ' '.join(句們[:-1]) if len(句們) > 1 else q
    if len(re.findall('\\b\\d{1,2}:\\d{2}\\b|\\b\\d{1,2}\\s*(?:a\\.?m\\.?|p\\.?m\\.?)', 身, re.I)) < 2:
        return None
    星 = {w.lower() for w in re.findall('[A-Za-z]+', 身) if w.lower() in {x.lower() for x in d.get('星期詞') or []}}
    if len(星) >= 2:
        return f"時刻掛在不同天（{'／'.join(sorted(星))}）"
    隔 = next((w for w in d.get('隔日詞') or [] if re.search(f'(?i)\\b{re.escape(w)}\\b', 身)), None)
    return f'時刻跨日（{隔}）' if 隔 else None

def 容量未知容器(q: str) -> str | None:
    import 文法部件
    import 數詞
    句們 = [s for s in 題文正規.切句(q) if s.strip()]
    if not 句們 or not 句們[-1].rstrip().endswith('?'):
        return None
    mq = re.search('(?i)\\bhow many (?:[a-z-]+ ){0,2}?([a-z]+)\\b', 句們[-1])
    if not mq:
        return None
    X = re.sub('(?:es|s)$', '', mq.group(1).lower())
    已知 = {w.lower() for w in (*數詞.成組詞, *數詞.倍)}
    for i, s in enumerate(句們[:-1]):
        for m in re.finditer('(?i)\\b\\d+(?:\\.\\d+)?\\s+(?:[a-z-]+\\s+){0,2}?([a-z]+)\\s+of\\s+(?:the\\s+)?([a-z-]+)(?:\\s+([a-z]+))?\\b', s):
            c = m.group(1).lower()
            ys = [y.lower() for y in (m.group(2), m.group(3)) if y]
            if c in 已知 or c.rstrip('s') in 已知 or (not any((y.startswith(X) and len(y) <= len(X) + 2 for y in ys))):
                continue
            c0 = re.sub('(?:es|s)$', '', c)
            if c0 == X or (not re.match('[\\d.]+\\s+[a-z]+\\s+of\\b', m[0].lower()) and '容器' not in 文法部件.型別(c)):
                continue
            有率 = any((re.search('(?i)\\b' + re.escape(c0) + '(?:e?s)?\\b', t) and re.search('\\d|\\b(?:a dozen|dozen)\\b', t) for j, t in enumerate(句們[:-1]) if j != i))
            if not 有率:
                return c0
    return None

def 誰持有不定量(q: str) -> set:
    import 問句讀法
    d = 問句讀法.載().get('不定持有') or {}
    動, 量 = (d.get('動') or [], d.get('量') or [])
    if not 動 or not 量:
        return False
    副 = '|'.join(map(re.escape, d.get('前副') or []))
    樣 = '(?i)\\b(?:(?:' + 副 + ')\\s+)?(?:' + '|'.join(map(re.escape, 動)) + ')\\s+(?:' + '|'.join(map(re.escape, 量)) + ')\\b' if 副 else '(?i)\\b(?:' + '|'.join(map(re.escape, 動)) + ')\\s+(?:' + '|'.join(map(re.escape, 量)) + ')\\b'
    本 = ' '.join((s for s in 題文正規.切句(q) if not s.endswith('?')))
    名們 = set()
    for m in re.finditer(樣, 本):
        mn = re.search('([A-Z][a-z]+)(?:,? who)?\\s+$', 本[:m.start()])
        名們.add(mn.group(1) if mn else '?')
    return 名們

def 是容量(s: str) -> bool:
    import 問句讀法
    d = 問句讀法.載().get('模糊量詞') or {}
    return bool(re.search('\\b(?:' + '|'.join(map(re.escape, [*(d.get('容器容量動詞') or []), *(d.get('容量情態') or [])])) + ')\\b', s))

def 界線有用處(w: str, s: str, 起: int, 迄: int, q: str) -> bool:
    import 問句讀法
    from 概念 import 免運
    if 免運.說門檻(s):
        return True
    d = 問句讀法.載().get('模糊量詞') or {}
    前文, 比較詞 = (s[:起], set(d.get('比較詞') or []))
    合計前 = '|'.join(map(re.escape, d.get('合計前動') or []))
    情態 = '|'.join(map(re.escape, d.get('容量情態') or [])) or '(?!)'

    def _式d(k):
        return '|'.join(map(re.escape, sorted(d.get(k) or [], key=len, reverse=True))) or '(?!)'
    if w == 'up to' and 合計前 and re.search('(?i)\\b(?:' + 合計前 + ')\\s+$', 前文):
        return True
    if w in 比較詞 and re.search('\\d[\\d,]*(?:\\.\\d+)?%?\\s+(?:[a-z]+\\s+)?$', 前文):
        return True
    if re.search('\\b(?:' + 情態 + ')\\b', 前文):
        return True
    if w == 'at most' and re.search('(?i)\\b(?:' + _式d('容器量詞') + ')\\s+[a-z-]+\\s+(?:' + _式d('容器容量動詞') + ')\\s+$', 前文) and re.search('(?i)\\b(?:' + _式d('容量問詞') + ')\\b', (題文正規.切句(q) or [''])[-1]):
        return True
    if w == 'at most' and re.search('(?i)\\b(?:each|every) [a-z]+ (?:has|have|had|gets?|takes?) $', 前文) and re.search('(?i)\\b(?:least|fewest|minimum|smallest) (?:number|amount)\\b|\\bat least how many\\b', (題文正規.切句(q) or [''])[-1]):
        return True
    if w == 'at least' and re.search('(?i)\\b(?:' + _式d('門檻條件前') + ')\\b', 前文) and re.search('(?i)\\b(?:' + _式d('門檻優惠詞') + ')\\b', s):
        return True
    if w == 'up to' and re.search('(?i)\\b(?:room|space|seats) for $', 前文):
        return True
    if w == 'up to' and re.search('(?i)\\b(?:an?|per)\\s+(?:' + _式d('分界率單位') + ')\\b', 前文) and re.search('(?i)\\b(?:' + _式d('分界超出詞') + ')\\b', s[迄:]):
        return True
    return False

def 模糊量(q: str) -> str | None:
    import 問句讀法
    d = 問句讀法.載().get('模糊量詞') or {}
    前 = d.get('前置') or []
    if not 前:
        return None
    錢才 = set(d.get('錢單位才算') or [])
    句們 = [s for s in 題文正規.切句(q) if s and (not s.endswith('?'))]
    for s in 句們:
        for w in sorted(前, key=len, reverse=True):
            for m in re.finditer('(?i)\\b' + re.escape(w) + '\\s+(\\$\\s?)?(\\d[\\d,]*(?:\\.\\d+)?)(?:\\s+(dollars?))?', s):
                if w in 錢才 and (not (m.group(1) or m.group(3))):
                    continue
                if 界線有用處(w, s, m.start(), m.end(), q):
                    continue
                return f'【規則守門】題給量不精確（{w} {m.group(0)[len(w):].strip()}）：{s[:80]}'
    return None

def 有一份沒寫數量(q: str) -> str | None:
    import 問句讀法
    d = 問句讀法.載().get('模糊量詞') or {}
    句們 = [s for s in 題文正規.切句(q) if s and (not s.endswith('?'))]
    不定 = '|'.join(map(re.escape, sorted(d.get('不定量') or [], key=len, reverse=True)))
    問 = ' '.join((s for s in 題文正規.切句(q) if s.endswith('?')))
    if 不定 and 問:
        數片, 虛片 = ('\\d[\\d,]*(?:\\.\\d+)?', '(?i:' + 不定 + ')')
        for s in 句們:
            for m in re.finditer('\\b(?:(?P<n1>' + 數片 + ')|(?P<v1>' + 虛片 + ')) (?P<a1>[a-z-]+) (?P<x1>[a-z]+) and (?:(?P<n2>' + 數片 + ')|(?P<v2>' + 虛片 + ')) (?P<a2>[a-z-]+) (?P<x2>[a-z]+)\\b', s):
                if bool(m['n1']) == bool(m['n2']) or m['x1'].rstrip('s') != m['x2'].rstrip('s'):
                    continue
                已知 = m['a1'] if m['n1'] else m['a2']
                if re.search('(?i)\\b' + re.escape(m['x1'].rstrip('s')), 問) and (not re.search('(?i)\\b' + re.escape(已知) + '\\b', 問)):
                    return f"【規則守門】題給量缺（{m['v1'] or m['v2']} {(m['a2'] if m['v2'] else m['a1'])} {m['x1']}）：問的是全部，缺一份的量：{s[:80]}"
    return None
