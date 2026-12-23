# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import 題文正規
from fractions import Fraction as F
from pathlib import Path
_MOD = Path(__file__).resolve().parent
_方向快: dict | None = None
_代名 = {'he', 'she', 'they', 'it', 'him', 'her', 'them'}

def _起詞表() -> str:
    import 問句讀法
    詞們 = sorted(問句讀法.載().get('起詞', []), key=len, reverse=True)
    return '(?:' + '|'.join((re.escape(w).replace('\\ ', '\\s+') + '\\b' for w in 詞們)) + ')'
_起詞 = _起詞表()

def _句尾起詞表() -> str:
    import 問句讀法
    詞們 = sorted(問句讀法.載().get('句尾起詞', []), key=len, reverse=True)
    return '(?:' + '|'.join((re.escape(w) for w in 詞們)) + ')' if 詞們 else '(?!)'
_句尾起 = _句尾起詞表()
_末詞 = '(?:now|left|remain(?:s|ing)?|still|in all|in total|altogether|at the end|end up|ended up)'

def _方向() -> dict:
    global _方向快
    if _方向快 is None:
        out = {}
        try:
            import 概念詞
            for l in open(_MOD / '英文階梯' / '概念表_分' / '移轉_得失.jsonl', encoding='utf-8'):
                d = json.loads(l)
                向 = {'移轉·得': '得', '移轉·失': '失'}.get(d.get('細類') or '')
                if not 向 or not re.fullmatch('[a-z]+(?: [a-z]+)?', d.get('詞') or ''):
                    continue
                for w in [d['詞']] + list(概念詞.詞形(d['詞']) if ' ' not in d['詞'] else []):
                    out.setdefault(w, 向)
        except Exception:
            pass
        for w in ('picked', 'folded', 'packed', 'planted', 'gathered', 'harvested', 'knitted', 'painted'):
            out.setdefault(w, '得')
        _方向快 = out
    return _方向快
_泛收快 = None

def _泛收動詞() -> set:
    global _泛收快
    if _泛收快 is None:
        out = set()
        try:
            import 概念詞
            for l in open(_MOD / '英文階梯' / '概念表_分' / '移轉_得失.jsonl', encoding='utf-8'):
                d = json.loads(l)
                if d.get('泛收'):
                    out |= {d['詞']} | set(概念詞.詞形(d['詞']))
        except Exception:
            pass
        _泛收快 = out
    return _泛收快
_從他得快: dict = {}

def _從他得(詞形: str) -> bool:
    w = 詞形.lower()
    if w not in _從他得快:
        ok = False
        try:
            import 概念詞
            import 事件框架
            原們 = [x for x in {w, w[:-1], w[:-2], w[:-3]} | set(_詞原形候(w)) if x and w in 概念詞.詞形(x)]
            for d in [d for x in 原們 for d in 事件框架._分檔動詞(x)]:
                槽 = d.get('槽位對應') or {}
                if str(槽.get('給方', '')).startswith('from 的受詞') and str(槽.get('收方', '')).startswith('主詞'):
                    ok = True
        except Exception:
            return False
        _從他得快[w] = ok
    return _從他得快[w]

def _詞原形候(w: str) -> list:
    try:
        from 詞網帳 import wn
        return [x for x in {wn.morphy(w, wn.VERB)} if x]
    except Exception:
        return []
_角色名詞 = '(?:carpenter|apprentice|assistant|niece|nephew|cousin|uncle|aunt|grandson|granddaughter|grandfather|grandmother|grandpa|grandma|teacher|boy|girl|son|daughter|swimmer|player|trainee|sister|brother|friend|neighbor|student|goalkeeper|meteorologists?|carpenters?|ranger|veterinarian|chef|nurse|coach|principal|doctor|baker|farmer|captain)'
_序數 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11, 'twelfth': 12, 'thirteenth': 13, 'fourteenth': 14, 'fifteenth': 15, 'sixteenth': 16, 'seventeenth': 17, 'eighteenth': 18, 'nineteenth': 19, 'twentieth': 20, 'thirtieth': 30, 'fortieth': 40, 'fiftieth': 50, 'sixtieth': 60, 'seventieth': 70, 'eightieth': 80, 'ninetieth': 90}
_十 = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}

def _序數值(w):
    w = w.lower()
    if w in _序數:
        return _序數[w]
    m = re.fullmatch('(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth)', w)
    if m:
        return _十[m.group(1)] + _序數[m.group(2)]
    m = re.fullmatch('(\\d+)(?:st|nd|rd|th)', w)
    return int(m.group(1)) if m else None

def _年齡敘事(s: str) -> str:
    if not re.search('(?i)years? old|older|younger|as old as|\\bages?\\b|birthday', s):
        return s
    s = re.sub('(?i)\\b(?:exactly|just) (?=twice|half|\\d+ times|three times|four times|\\d+ years (?:older|younger))', '', s)
    s = re.sub("(?:\\b[A-Z][a-z]+['’]s )?(?<!['’])\\b(?:(?:[Hh]is|[Hh]er|[Tt]heir|[Tt]he) )?(?:(?!(?:of|as|than|to|with|and|by|for|at|in|on)\\b)[a-z-]+ ){0,2}?" + _角色名詞 + ' (?=(?:Uncle |Aunt |Coach |Dr\\. |Mr\\. |Ms\\. |Mrs\\. )?[A-Z][a-z]+\\b)', '', s)
    s = re.sub('\\b(?:his|her|their) (?=(?:Uncle|Aunt) [A-Z])', '', s)
    s = re.sub('(?i)\\b(?:celebrated|celebrates|turned|turns) (?:his|her|their) ([a-z]+(?:-[a-z]+)?|\\d+(?:st|nd|rd|th)) birthday(?: (?:this morning|today|yesterday|this week))?', lambda m: f'is {_序數值(m.group(1))} years old' if _序數值(m.group(1)) else m.group(0), s)
    s = re.sub('(?:^|(?<=[.!?]\\s))(?:Having|Living|Every|While|During|Before|After|At|On|In|Inside|Along|Wrapped|Walking|Sitting)\\b[^,]*?,\\s+(?=[A-Z])', lambda m: '' if not re.search('\\d', m.group(0)) or (re.search('\\b(?:more than|over|nearly|almost|about|for)\\s+\\d+\\s+years\\b', m.group(0)) and len(re.findall('\\d+', m.group(0))) == 1) else m.group(0), s)
    s = re.sub('\\b([A-Z][a-z]+(?: [A-Z][a-z]+)?), who (?:is|happens to be|was) ((?:exactly |just )?[^,.]*?(?:older|younger|as old as)[^,.]*?)(,|\\.)', lambda m: f"{m.group(1)}. {m.group(1)} is {m.group(2)}{('.' if m.group(3) == '.' else '. ' + m.group(1))}", s)
    s = re.sub('\\. ([A-Z][a-z]+(?: [A-Z][a-z]+)?) (celebrated|shares|is|has)\\b', '. \\1 \\2', s)
    s = re.sub(',? with ([A-Z][a-z]+(?: [A-Z][a-z]+)?) being ', '. \\1 is ', s)
    s = re.sub('\\b([A-Z][a-z]+(?: [A-Z][a-z]+)?), who is (\\d+)(?= ?[.,])', '\\1. \\1 is \\2 years old', s)
    s = re.sub('\\b(is|was) (\\d+)(?=\\s*(?:[.,]|and\\b))', '\\1 \\2 years old', s)
    s = re.sub('(years old),? and (?=(?:[A-Z][a-z]+|her [a-z]+|his [a-z]+|the [a-z]+)(?: [a-z]+)? is \\d)', '\\1. ', s)
    s = re.sub('\\b([A-Z][a-z]+(?: [A-Z][a-z]+)?) shares a (combined|total) age of (\\d+)(?: years)? with ([A-Z][a-z]+(?: [A-Z][a-z]+)?|the [a-z ]+?)(?= today| now|\\.)', '\\1 and \\4 have a \\2 age of \\3', s)
    名們 = [w for w in dict.fromkeys(re.findall('\\b(?:(?:Uncle|Aunt|Coach) )?[A-Z][a-z]+\\b', s)) if w not in ('The', 'In', 'How', 'What', 'Together', 'Every', 'His', 'Her', 'Their', 'When', 'If', 'After', 'Before', 'At', 'On', 'With')]
    名們 = [w for w in 名們 if not any((w != v and w in v.split() for v in 名們))]
    if len(名們) == 2:

        def _換(m):
            句頭 = s[:m.start()].rsplit('.', 1)[-1]
            主 = next((w for w in 名們 if w in 句頭), None)
            return next((w for w in 名們 if w != 主), m.group(0)) if 主 else m.group(0)
        s = re.sub('\\bthe (?:young |little |older |elder )?(?:boy|girl|child|kid|man|woman|lady)\\b', _換, s)
    return s

def 並列展開(s: str) -> str:

    def _並列(m):
        頭 = m.group('h')
        項 = re.findall('(\\d+(?:\\.\\d+)?) ([a-z]+)', m.group(0)[:m.start('h') - m.start(0)])
        if any((w in _非修飾 or (w.endswith('s') and (not w.endswith('ss'))) for _, w in 項)):
            return m.group(0)
        字 = [f'{n} {w} {頭}' for n, w in 項]
        return ', '.join(字[:-1]) + (',' if len(字) > 2 else '') + ' and ' + 字[-1]
    s = re.sub('(?:^|(?<=[.!]\\s))(To|From) ([A-Z][a-z]+), ([A-Z][a-z]+|He|She|They) ([^.!?]+?)\\s*([.!])', lambda m: f'{m.group(3)} {m.group(4)} {m.group(1).lower()} {m.group(2)}{m.group(5)}', s)
    s = re.sub('(?:^|(?<=[.!]\\s))([A-Z][a-z]+|He|She|They) (gave|sold|sent|handed|passed|lent|donated) (\\d+(?:\\.\\d+)? [a-z]+) to ([A-Z][a-z]+|(?:his|her|their|the) [a-z]+) and the rest to ([A-Z][a-z]+|(?:his|her|their|the) [a-z]+)\\s*([.!])', lambda m: f'{m.group(1)} {m.group(2)} {m.group(3)} to {m.group(4)}. {m.group(1)} {m.group(2)} the rest to {m.group(5)}{m.group(6)}', s)
    return re.sub('\\b\\d+(?:\\.\\d+)? [a-z]+(?:, \\d+(?:\\.\\d+)? [a-z]+)*,? and \\d+(?:\\.\\d+)? [a-z]+ (?P<h>(?:[a-z]*[a-rt-z] )?[a-z]+s)\\b', _並列, s)
_前置快 = None

def _前置表() -> dict:
    global _前置快
    if _前置快 is None:
        _前置快 = {}
        for l in open(_MOD / '英文階梯' / '概念表_分' / '前置時序.jsonl', encoding='utf-8'):
            if l.strip():
                d = json.loads(l)
                _前置快[d['表']] = re.compile(d['式'])
    return _前置快

def _容器事件(讀, 句: int, s: str, 數):
    if not getattr(讀, '容器組', None) or len(數) != 1:
        return False
    簿 = 讀.簿
    m1 = re.match('^(?P<s>' + _主片 + '|Workers|Staff) (?:then |also |later )?(?P<v>[a-z]+) (?P<k>\\d+(?:\\.\\d+)?) (?:more |extra |additional |new )?(?P<x>[a-z]+) (?P<p>to|into|in|on|onto|inside|from|out of|off) each (?P<c>[a-z]+)\\s*[.!]?$', s)
    if m1:
        c = _幹(m1['c'])
        候 = [(k, v) for k, v in 讀.容器組.items() if (k[1] == c or (k[1].endswith('ve') and c in (k[1][:-2] + 'f', k[1][:-2] + 'fe'))) and v['物'] == _幹(m1['x'])]
        if len(候) != 1:
            return '【漏讀】每個容器各加／各拿：對不上唯一一組「N 容器 with M 物」'
        (主, _c), 組 = 候[0]
        向 = '失' if m1['p'] in ('from', 'out of', 'off') else '得'
        動向 = _方向().get(m1['v'])
        if 動向 in ('得', '失') and 動向 != 向 and (m1['v'] not in ('puts', 'put', 'places', 'placed')):
            return '【漏讀】每個容器各加／各拿：動詞方向跟介詞不合'
        人, 物號 = (簿.人號(主), 簿.物號(組['物']))
        g = 簿.新量名('g')
        簿.量名[g] = None
        ID = f'S{句}.{len(簿.事實) + 1}'
        簿.事實.append(('率', ID, 讀.t, g, 組['數'], 物號, 數[0][2]))
        讀.t += 1
        簿.事實.append(('移轉', f'{ID}m', 讀.t, '外', 人, 物號, g) if 向 == '得' else ('移轉', f'{ID}m', 讀.t, 人, '外', 物號, g))
        簿.數格[句, 數[0][0]] = {'格': f'率@t{讀.t}', '值': 數[0][2], '文': 數[0][3], '主': 主, '物': 組['物'], '角色': '每容器件數'}
        組['每'] = 組['每'] + 數[0][2] if 向 == '得' else 組['每'] - 數[0][2]
        讀.物最近 = 組['物']
        return None
    m2 = re.match('^(?P<s>' + _主片 + ') (?:then |also |later )?(?P<v>[a-z]+(?: away| out| off)?) (?P<k>\\d+(?:\\.\\d+)?) (?:more |extra |additional |new |other )?(?P<c>[a-z]+)(?: of (?:the )?same (?:size|kind|type)| like (?:these|those|that|this|them))?\\s*[.!]?$', s)
    if not m2:
        return False
    主 = 讀.主(m2['s'])
    組 = 讀.容器組.get((主, _幹(m2['c']))) if 主 else None
    if not 組:
        return False
    向 = _方向().get(m2['v']) or _方向().get(m2['v'].split()[0])
    if 向 not in ('得', '失'):
        return '【漏讀】容器進出：動詞方向查不到'
    人, 物號 = (簿.人號(主), 簿.物號(組['物']))
    d, g, 新數 = (簿.新量名('n'), 簿.新量名('g'), 簿.新量名('n'))
    簿.量名[d], 簿.量名[g], 簿.量名[新數] = (數[0][2], None, None)
    ID = f'S{句}.{len(簿.事實) + 1}'
    簿.事實.append(('率', ID, 讀.t, g, d, 物號, 組['每']))
    簿.事實.append(('加總', f'{ID}n', 讀.t, 新數, [組['數'], d]) if 向 == '得' else ('加總', f'{ID}n', 讀.t, 組['數'], [d, 新數]))
    讀.t += 1
    簿.事實.append(('移轉', f'{ID}m', 讀.t, '外', 人, 物號, g) if 向 == '得' else ('移轉', f'{ID}m', 讀.t, 人, '外', 物號, g))
    簿.數格[句, 數[0][0]] = {'格': d, '值': 數[0][2], '文': 數[0][3], '主': 主, '物': m2['c'], '角色': '容器數'}
    組['數'] = 新數
    讀.物最近 = 組['物']
    return None

def _材料耗用(v: str, 物: str) -> bool:
    import 問句讀法
    d = 問句讀法.載().get('材料耗用') or {}
    return v.lower() in set(d.get('製作動詞') or []) and bool(物) and (物 in set(d.get('材料名詞') or []) or 物.split()[-1] in set(d.get('材料名詞') or []))
_工作動快: set | None = None

def _工作動() -> set:
    global _工作動快
    if _工作動快 is None:
        out = set()
        try:
            import 概念詞
            for l in open(_MOD / '英文階梯' / '概念表_分' / '移轉_動詞列.jsonl', encoding='utf-8'):
                d = json.loads(l) if l.strip() else {}
                if d.get('細類') == '消耗' and re.fullmatch('[a-z]+', d.get('詞') or ''):
                    out |= {d['詞']} | set(概念詞.詞形(d['詞']))
        except Exception:
            pass
        _工作動快 = out
    return _工作動快

def _工作剩問(問: str, 寬: bool=False) -> bool:
    import 問句讀法
    詞 = (問句讀法.載().get('樹讀者守門') or {}).get('剩工作問') or []
    if any((re.search(f'(?i)\\b{re.escape(w)} [a-z]+', 問) for w in 詞)):
        return True
    return 寬 and bool(re.search('(?i)\\b(?:left|remain|remains|remaining)\\b', 問))

def _工作耗用(讀, 句: int, s: str, m, x):
    v = m['v'].lower().split()[0]
    if v not in _工作動() or m['io'] or m['p']:
        return None
    問 = (_句們(getattr(讀, '原文', '') or '') or [''])[-1]
    if not 問.rstrip().endswith('?') or not _工作剩問(問, 寬=True):
        return None
    主 = 讀.主(m['s'])
    if 主 is None:
        return '【漏讀】代名詞沒有指向'
    o = (m['o'] or '').strip()
    物 = 讀.物名(o) if o else 讀.物最近 or ''
    if not 物:
        return '【漏讀】工作剩：做掉的量沒寫物'
    if (主, 物) in 讀.見:
        持 = 主
    else:
        持們 = sorted({p for p, ob in 讀.見 if ob == 物 and p})
        if len(持們) != 1:
            return f'【漏讀】工作剩：{物} 的總量帳不唯一（{持們}）'
        持 = 持們[0]
    if 持 == 主 and (not _工作剩問(問)):
        return None
    舊 = getattr(讀, '工作帳', None)
    if 舊 and (舊[1], 舊[2]) != (持, 物):
        return '【漏讀】工作剩：兩份不同的工作總量'
    讀.移轉(句, x, 持, '外', 物, '給出')
    讀.工作帳 = 讀.簿.工作帳 = (主, 持, 物)
    return ''

def _材料耗用句(s: str) -> bool:
    import 問句讀法
    d = 問句讀法.載().get('材料耗用') or {}
    動, 材 = (set(d.get('製作動詞') or []), set(d.get('材料名詞') or []))
    if not 動 or not 材:
        return False
    return bool(re.search('(?i)\\b(?:' + '|'.join(map(re.escape, 動)) + ') \\d[\\d,./]*(?: \\d+/\\d+)?(?: [a-z-]+){0,2}? (?:' + '|'.join(map(re.escape, 材)) + ')s?\\b', s))

def _問尾時段(c: str) -> bool:
    import 問句讀法
    詞 = (問句讀法.載().get('率時長') or {}).get('問尾時段') or []
    if not 詞:
        return False
    return bool(re.fullmatch('(?i)(?:the|these|those|that|this|all the|its|his|her|their) (?:(?:\\d+|one|two|three|four|five|six|seven|eight|nine|ten|first|second|third|last|next) )?(?:' + '|'.join((re.escape(w) for w in 詞)) + ')s?', c.strip()))

def _重複事件(c: str, 前們: list[str]) -> bool:

    def 鍵(x):
        主 = re.match('^\\s*([A-Za-z]+)', x)
        數 = sorted(re.findall('\\d+(?:\\.\\d+)?', x.replace(',', '')))
        物 = re.search('\\d+(?:\\.\\d+)? ([a-z]+)', x)
        return (主.group(1).lower() if 主 else '', tuple(數), _幹(物.group(1)) if 物 else '')
    k = 鍵(c)
    return bool(k[1]) and any((鍵(y) == k and (not 題文正規.另有所指(c, y)) for y in 前們))

def _前置時序(s: str) -> str:
    import 句法解壓 as _解
    表 = _前置表()
    片 = 題文正規.切句(s, '舊留空白')
    句們, 隔 = (片[0::2], 片[1::2] + [''])
    前們, 出, 改 = ([], [], False)
    for x, g in zip(句們, 隔):
        r = _前置一句(x.strip(), 前們, 表, _解) if x.strip() else None
        if r is None:
            出.append(x + g)
            前們.append(x.strip())
        else:
            出.append(' '.join(r) + g)
            前們 += r
            改 = True
    return ''.join(出) if 改 else s

def _前置一句(x: str, 前們: list[str], 表, _解) -> list[str] | None:
    m = re.match('^(' + 表['條件連接詞'].pattern + ')\\s+([^?]+?),\\s+(' + 表['問句頭'].pattern + '.*)$', x, re.I)
    if m:
        c = m.group(2)[0].upper() + m.group(2)[1:]
        return ([] if _重複事件(c, 前們) else [c + '.']) + [m.group(3)[0].upper() + m.group(3)[1:]]
    r = _動名前置(x, 前們, 表)
    if r is not None:
        return r
    m = re.match('^' + 表['時序連接詞'].pattern + '\\s+([^,?]+?),\\s+(.+[.!?])$', x)
    if m and (not (x.endswith('?') and (not re.match(表['問句頭'].pattern, m.group(2), re.I)))):
        s1, s2 = (m.group(1), m.group(2))
        if _解._定動.search(s1) and (not 表['時序排除'].search(x)) and (not 表['狀態子句'].search(s1)) and re.match('^[A-Za-z]', s2):
            c = s1[0].upper() + s1[1:]
            return ([] if _重複事件(c, 前們) else [c + '.']) + [s2[0].upper() + s2[1:]]
    return None

def 動名前置攤開(q: str) -> str:
    表 = _前置表()
    句們 = [x for x in 題文正規.切句(q) if x]
    前們, 出, 改 = ([], [], False)
    for x in 句們:
        r = _動名前置(x, 前們, 表)
        併前 = False
        if r is None and 出 and (mt := re.match('^Then ([a-z]+ing\\b[^,]+?[.!])$', x)) and re.search('[.!]$', 出[-1]):
            x, 併前 = (出[-1][:-1] + ' before ' + mt.group(1), True)
        if r is None and (mm := re.match('^(?P<S>(?:[Hh]e|[Ss]he|[A-Z][a-z]+) (?!(?:had|has|have|was|were|is|are)\\b)[a-z].*?),? (?P<c>after|before) (?P<g>[a-z]+ing\\b[^,]+?)([.!])$', x)):
            g = mm['g']
            他們 = [w for w in dict.fromkeys(re.findall('\\b[A-Z][a-z]+\\b', mm['S'])[1:]) if w not in ('He', 'She')]
            for 代, 性 in (('him', 'm'), ('her', 'f')):
                pat = '\\b' + 代 + '\\b(?=\\s+\\d|\\s+back\\b|\\s*$)'
                if re.search(pat, g):
                    候 = [w for w in 他們 if _人性別(w) in (性, None)]
                    if len(候) != 1:
                        g = None
                        break
                    g = re.sub(pat, 候[0], g)
            if g:
                r = _動名前置(f"{mm['c'].capitalize()} {g}, {(mm['S'][0].lower() + mm['S'][1:] if mm['S'].split()[0] in ('He', 'She') else mm['S'])}{mm.group(4)}", 前們, 表)
        if r is None:
            出.append(x if not 併前 else 'Then ' + mt.group(1))
        else:
            if 併前:
                出.pop()
                前們 = 前們[:-1]
            出 += r
            改 = True
        前們 = 前們 + (r or [出[-1]])
    return ' '.join(出) if 改 else q

def _動名前置(x: str, 前們: list[str], 表) -> list[str] | None:
    m = re.match('^(' + 表['動名前置'].pattern + ')\\s+([a-z]+ing\\b.+?),\\s+((?:[Hh]e|[Ss]he|[A-Z][a-z]+)\\s+[a-z].*[.!])$', x)
    問主 = None
    if not m and (m := re.match('^(After)\\s+([a-z]+ing\\b.+?),\\s+((?:what|how|find|calculate|determine|compute)\\b.*[?.!])$', x)):
        名們 = list(dict.fromkeys((w for w in re.findall('\\b[A-Z][a-z]+\\b', m.group(3)) if w not in ('He', 'She', 'What', 'How', 'Find', 'Calculate', 'Determine', 'Compute'))))
        if len(名們) != 1:
            return None
        問主 = 名們[0]
    if not m:
        return None
    頭們 = re.split(表['動名並列'].pattern, m.group(2))
    if not all((re.match('^[a-z]+ing\\b', h) and (not 表['時序排除'].search(h)) for h in 頭們)):
        return None
    if not all((re.search('\\d|\\b(?:half|thirds?|quarters?|fourths?|fifths?|all|twice|double|triple)\\b', h) for h in 頭們)):
        return None
    for k in range(1, len(頭們)):
        mm = re.search('\\b(\\d+(?:\\.\\d+)?)(?=\\s+(?:from|to|back|more)\\b|\\s*$)', 頭們[k])
        物 = re.search('\\b\\d+(?:\\.\\d+)?\\s+([a-z]+)\\b', 頭們[k - 1])
        if mm and (not re.search('\\b\\d+(?:\\.\\d+)?\\s+(?!from\\b|to\\b|back\\b|more\\b)[a-z]+', 頭們[k])):
            if not 物:
                return None
            頭們[k] = 頭們[k][:mm.end()] + ' ' + 物.group(1) + 頭們[k][mm.end():]
    主句 = m.group(3)
    主 = 問主 or 主句.split()[0]
    import 句子成分 as _成
    if 問主:
        pass
    elif 主.lower() in ('he', 'she'):
        性 = 'm' if 主.lower() == 'he' else 'f'
        全 = ' '.join(前們)
        頭字 = set(re.findall('\\b[A-Z][a-z]+\\b', m.group(2)))
        候 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', 全) if w not in 頭字 and _成.是人名(w, 全) and (_人性別(w) in (性, None))]
        if not 候:
            return None
        候 = 候[-1:]
        主句 = 候[0] + 主句[len(主):]
        主 = 候[0]
    elif not _成.是人名(主):
        return None
    import 概念詞
    出 = []
    for h in 頭們:
        v, 餘 = (h.split(None, 1) + [''])[:2]
        原 = _成._動詞根(v)
        形 = 概念詞.詞形(原) if 原 else []
        if len(形) < 2 or not 形[1].endswith('s'):
            return None
        出.append(f'{主} {形[1]} {餘.strip()}.')
    主句 = 主句[0].upper() + 主句[1:]
    if not 問主 and m.group(1) == 'After' and re.match('^\\S+\\s+(?:(?:had|has|have)\\s+(?:an? [a-z ]+ of )?|weigh(?:s|ed)\\s+)\\$?\\d', 主句):
        主句 = 'After that, ' + 主句
    return 出 + [主句] if m.group(1) == 'After' else [主句] + 出

def _動名問前置(s: str) -> str:
    m = re.search('(?:^|(?<=[.!]\\s))After (?P<v>[a-z]+ing) (?P<x>[^,?]*\\d[^,?]*), (?P<q>how (?:many|much) [a-z ]+? (?:does|did|do) (?P<s>[A-Z][a-z]+|he|she|they) have\\b[^?]*\\?)\\s*$', s)
    if not m:
        return s
    import 句子成分 as _成
    根 = _成._動詞根(m['v'])
    if not 根 or not _方向().get(根):
        return s
    主 = m['s'][0].upper() + m['s'][1:]
    x = re.sub('\\b(and (?:then )?)([a-z]+ing)\\b', lambda k: k[1] + 題文正規.過去式(_成._動詞根(k[2]) or k[2]), m['x'])
    return s[:m.start()] + f"{主} {題文正規.過去式(根)} {x}. {m['q'][0].upper()}{m['q'][1:]}"

def _序數帳主(s: str) -> str:
    mt = re.search('\\b[Aa] third ([a-z]+)\\b', s)
    if not mt:
        return s
    Y = mt[1]
    if re.search('\\bsecond ' + Y + '\\b', s):
        return re.sub('\\b([Aa]) third ' + Y + '\\b', lambda m: ('The' if m[1] == 'A' else 'the') + ' third ' + Y, s)
    if len(re.findall('\\b[Aa]nother ' + Y + '\\b', s)) == 1 and len(re.findall('(?:^|(?<=[.!?]\\s))An? ' + Y + '\\b', s)) == 1:
        s = re.sub('(?:^|(?<=[.!?]\\s))An? ' + Y + '\\b', 'The first ' + Y, s, count=1)
        s = re.sub('\\b[Aa]nother ' + Y + '\\b', 'The second ' + Y, s)
        s = re.sub('\\b[Aa] third ' + Y + '\\b', 'The third ' + Y, s)
    return s
_串持有 = {'has', 'had', 'have', 'starts', 'started', 'begins', 'began', 'keeps', 'kept', 'owns', 'owned', 'holds', 'held'}

def _動詞串列(s: str) -> str:
    方 = _方向()
    出 = []
    s = re.sub('(?<=\\d/\\d) of what (?:was|is) (?:left|remaining)\\b|(?<=\\d) of what (?:was|is) (?:left|remaining)\\b', ' of the rest', s)
    for x in re.split('(?<=[.!])\\s+(?=[A-Z])', s):
        m = re.match('^(?P<s>[A-Z][a-z]+|He|She|They)\\s+(?P<r>[^?]+?)(?P<e>[.!])$', x)
        if not m:
            出.append(x)
            continue
        段們 = re.split(',\\s+(?:and\\s+)?(?:then\\s+)?|\\s+and\\s+then\\s+|\\s+and\\s+(?=\\d+(?:\\.\\d+)? more\\b)', m['r'])
        if len(段們) < 2:
            出.append(x)
            continue
        新, 前v, 可 = ([], None, True)
        for p in 段們:
            w = p.split()[0]
            if re.match('^(?:\\d+(?:\\.\\d+)? more\\b|\\d+/\\d+ of\\b|\\d+(?:\\.\\d+)?(?:%| percent) of\\b)', p) and 前v:
                p, w = (f'{前v} {p}', 前v)
            if not (方.get(w) or (w in _串持有 and 新 == [])) or not re.search('\\d', p):
                可 = False
                break
            前v = w
            新.append(f"{m['s']} {p}{m['e']}")
        出.append(' '.join(新) if 可 else x)
    return ' '.join(出)

def _場所片(s: str) -> str:
    import 字組
    時 = set(_時詞) | {w.lower() for w in 字組.字('句首時間名')}

    def 一次(p):
        頭 = p.split()[-1].lower()
        return 頭 not in 時 and len(re.findall('(?i)\\b' + re.escape(頭) + '\\b', s)) == 1
    s = re.sub('(?:^|(?<=[.!?]\\s))(?P<pp>(?:In|On|At|Inside) the (?P<p>[a-z]+(?: [a-z]+)?)), there (?P<v>are|were|is|was) (?P<r>\\d[^.?!]*?)(?=[.!])', lambda m: f"There {m['v']} {m['r']} {m['pp'][0].lower() + m['pp'][1:]}" if m['p'].split()[-1] not in 時 else m.group(0), s)
    s = re.sub('(?:^|(?<=[.!?]\\s))(?:In|On|At|Inside) the (?P<p>[a-z]+(?: [a-z]+)?), (?P<n>[A-Z][a-z]+ |A |An |The |the |a |an )', lambda m: m['n'][0].upper() + m['n'][1:] if 一次(m['p']) else m.group(0), s)
    s = re.sub('(?:^|(?<=[.!?]\\s))(?P<h>(?:A|An|The) [a-z]+) (?:at|in|on) the (?P<p>[a-z]+(?: [a-z]+)?) (?=(?:holds|has|had|contains|contained|starts|started|keeps|kept|stores|stored)\\b)', lambda m: m['h'] + ' ' if 一次(m['p']) else m.group(0), s)
    方 = _方向()
    s = re.sub('(?:^|(?<=[.!?]\\s))(?P<h>(?:[A-Z][a-z]+|He|She|They) (?P<v>[a-z]+) \\d+(?:\\.\\d+)? [a-z]+) (?:at|in|on) the (?P<p>[a-z]+)(?=\\.)', lambda m: m['h'] if 方.get(m['v']) and 一次(m['p']) else m.group(0), s)
    return _多主詞串列(s)
_串持有式 = '(?:holds|has|had|have|contains|contained|keeps|kept|owns|owned|stores|stored)'

def _多主詞串列(s: str) -> str:
    出 = []
    for x in re.split('(?<=[.!])\\s+(?=[A-Z])', s):
        段們 = re.split(',\\s+(?:and\\s+)?', x.rstrip('.!'))
        if len(段們) >= 2 and all((re.match('^(?:[Tt]he|[Aa]n?|[A-Z][a-z]+)(?: [a-z]+){0,2} ' + _串持有式 + ' \\d', p) for p in 段們)):
            出.append(' '.join((p[0].upper() + p[1:] + '.' for p in 段們)))
        else:
            出.append(x)
    return ' '.join(出)

def _末量改寫(s: str) -> str:

    def 一(m):
        if m['o'] != m['o2']:
            return m.group(0)
        得 = re.fullmatch(_被得, m['v']) is not None
        return f"The {m['p']} {('got' if 得 else 'lost')} some {('more ' if 得 else '')}{m['o']}. Now the {m['p']} has {m['n']} {m['o']}."
    s = re.sub('(?:^|(?<=[.!]\\s))After (?:some )?(?:more )?(?P<o>[a-z]+) (?:were|was|had been|have been) (?P<v>' + _被得 + '|' + _被失 + '), there (?:are|were|is|was) (?:now )?(?P<n>\\d+) (?P<o2>[a-z]+) (?:in|on|inside) the (?P<p>[a-z]+)\\.', 一, s)

    def 二(m):
        if m['o'] != m['o2'] or not _方向().get(m['v']):
            return m.group(0)
        主 = m['s'].lower() if m['s'] in ('He', 'She', 'They', 'he', 'she', 'they') else m['s']
        有 = 'have' if 主 == 'they' else 'has'
        return f"{m['s']} {m['v']}{m['a'] or ''} some {('more ' if _方向()[m['v']] == '得' else '')}{m['o']}. Now {主} {有} {m['n']} {m['o']}."
    return re.sub('\\b(?P<s>[Hh]e|[Ss]he|[Tt]hey|[A-Z][a-z]+) (?P<v>[a-z]+)(?P<a> away)? (?:some )?more (?P<o>[a-z]+) and (?:ended up with|now (?:has|have)) (?P<n>\\d+) (?P<o2>[a-z]+)\\.', 二, s)

def _起始持有(s: str) -> str:
    import 字組
    詞 = 字組.選('起始持有動詞')
    for m in re.finditer('(?:^|(?<=[.!]\\s))[^.!?]*\\d[^.!?]*[.!?]', s):
        句 = m.group(0)
        句2 = re.sub('^((?:(?:In|On|At|Inside) the [a-z]+(?: [a-z]+)?, )?(?:[Aa]|[Aa]n|[Tt]he) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+) (' + 詞 + ') (?=\\d)', lambda k: f"{k[1]} {('has' if k[2].endswith('s') and (not k[2].endswith('ed')) else 'had')} ", 句)
        return s[:m.start()] + 句2 + s[m.end():]
    return s

def _百分被動補物(s: str) -> str:
    事件 = '(?=(?:then |later |also )?(?:' + _被得 + '|' + _被失 + ')\\b)'

    def 物(m, 前綴):
        名們 = {w for w in re.findall('\\b\\d+(?:\\.\\d+)? ([a-z]+s)\\b', s[:m.start()]) if w not in ('percent', 'dollars', 'cents')}
        return f'{m[1]} of the {前綴}{名們.pop()} {m[2]} ' if len(名們) == 1 else m.group(0)
    s = re.sub('(?:^|(?<=[.!]\\s))First,? (?=\\d+(?:\\.\\d+)?(?:%| percent) (?:of [a-z ]+ )?(?:were|was) ' + 事件 + ')', '', s)
    s = re.sub('(\\d+(?:\\.\\d+)?(?:%| percent)|\\d+/\\d+) of the rest (were|was|are|is) ' + 事件, lambda m: 物(m, 'remaining '), s)
    return re.sub('(?:^|(?<=[.!]\\s)|(?<=First )|(?<=first )|(?<=Then )|(?<=then )|(?<=, ))(\\d+(?:\\.\\d+)?(?:%| percent))(?: of them)? (were|was|are|is) ' + 事件, lambda m: 物(m, ''), s)

def _速率縮寫問(q: str) -> str:
    if not re.search(' in \\S+\\?\\s*$', q):
        return q
    import 單位換算
    return re.sub('(?<= in )(\\S+)(?=\\?\\s*$)', lambda m: 單位換算.速率全名(m[1]), q)

def _句們(q: str) -> list[str]:
    import 思考迴圈_題面 as 面
    import 思考迴圈_方程 as 方
    q = _速率縮寫問(q)
    q = re.sub('\\b(lbs?|oz|hrs?|mins?|secs?|yds?|gals?|qts?|pts?)\\.(?=\\s+[a-z])', '\\1', q)
    s = 方._數正規(面.正規(q))
    s = re.sub('(?<=[.!?])[ \\t]{2,}(?=(?:If|Given that|Suppose)\\b)', ' ', s)
    s = _年齡敘事(s)
    s = 並列展開(s)
    s = _起始持有(_百分被動補物(_末量改寫(_序數帳主(_動詞串列(_動名問前置(s))))))
    部 = [x for x in 題文正規.切句(s) if x]
    if len(部) > 1 and 部[0].endswith('?') and (not any((x.endswith('?') for x in 部[1:]))):
        名們 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 部[0]) if w not in ('How', 'What', 'If', 'When')}
        if len(名們) == 1 and re.match('^(?:He|She) ', 部[1]):
            部[1] = 名們.pop() + 部[1][部[1].index(' '):]
        s = ' '.join(部[1:] + 部[:1])
    s = re.sub(';\\s+(?:and\\s+)?', '. ', s)
    s = re.sub('(?:^|(?<=[.!?]\\s)|(?<=,\\s))((?:[Cc]alculate|[Ff]ind|[Dd]etermine|[Cc]ompute|[Ww]ork out)\\b[^.?!]*)[.!]?\\s*$', lambda m: m.group(1) + '?', s.strip())
    s = _前置時序(s)
    s = re.sub('(?:^|(?<=[.!?]\\s))(In (?:\\d+|one|two|three|four|five|six|seven|eight|nine|ten) years?|(?:\\d+|one|two|three|four|five) years? from now|(?:\\d+|one|two|three|four|five) years? ago|Next year|Last year),\\s+how old (will|would|was|were) ([^?]+?)\\s+be\\?$', lambda m: f'How old {m[2]} {m[3]} be {m[1][0].lower() + m[1][1:]}?', s)
    s = re.sub('(?:^|(?<=[.!?]\\s))((?:\\d+|one|two|three|four|five) years? ago|Last year),\\s+how old (was|were) ([^?]+?)\\?$', lambda m: f'How old {m[2]} {m[3]} {m[1][0].lower() + m[1][1:]}?', s)
    s = re.sub(',\\s+(how (?:many|much)\\b[^?]*\\?|what (?:remained|remains|was|is|volume|amount)\\b[^?,]*\\?)$', lambda m: '. ' + m.group(1)[0].upper() + m.group(1)[1:], s)
    s = re.sub('(?:^|(?<=[.!]\\s))([A-Z][a-z]+(?: [A-Z][a-z]+)?|He|She)\\s+(?:has|had)\\s+how many\\s+([a-z]+(?: [a-z]+)?)(\\s+now|\\s+left)?(?=\\s+if\\b|\\?$)', lambda m: f"How many {m.group(2)} does {m.group(1)} have{m.group(3) or ''}", s)
    s = re.sub('(?:^|(?<=[.!]\\s))(How (?:many|much)\\b[^?]*?),?\\s+(?:if|given that|when|after)\\s+(?![^?]*\\bas many [a-z]+ as (?:she|he|they|it) can\\b)([^?]+)\\?$', lambda m: f'{m.group(1)}?' if _重複事件(m.group(2), 題文正規.切句(s[:m.start()])) or _問尾時段(m.group(2)) else f'{m.group(2)[0].upper()}{m.group(2)[1:]}. {m.group(1)}?', s)
    s = _被動正規(s)
    s = re.sub('(?<=[.!?]) {2,}', ' ', s)
    s = re.sub(',? and now (she|he|they|[A-Z][a-z]+) (has|have|had)\\b', lambda m: f'. Now {m.group(1)} {m.group(2)}', s)
    s = _分數正規(s)
    s = _切份成有(s)
    s = _量測成有(s)
    s = _場所片(s)
    import 吸附句讀者 as _吸
    import 單位換算 as _U
    if not _吸._剩到時問.search((題文正規.切句(s) or [''])[-1].strip()):
        _U = None

    def _縮全(m):
        全 = _U.數後單位(m['u'])
        if 全 == m['u']:
            return m.group(0)
        單 = re.search('(?<![\\d.])1$', s[:m.start()])
        return ' ' + 全 + ('' if 單 else 's')
    if _U is not None:
        s = re.sub("(?<=\\d)(?P<sp> ?)(?P<u>[A-Za-z])\\b(?![.'’-])", _縮全, s)
    mv = re.search('\\b(?:needs|has|wants|plans) to ([a-z]+)\\b', s)
    if mv and re.search('\\b(?:does|did) (?:she|he|they|[A-Z][a-z]+) ' + mv.group(1) + '\\?\\s*$', s):
        v = mv.group(1)
        s = re.sub('\\b(?:needs|has|wants|plans) to ' + v + '\\b', 'has', s)
        s = re.sub('\\b(does|did) (she|he|they|[A-Z][a-z]+) ' + v + '\\?\\s*$', '\\1 \\2 have?', s)
    _量位 = '(?:square (?:feet|meters|miles|yards|inches)|feet|meters|inches|miles|pounds|kilograms|gallons|liters)'
    s = re.sub("\\b([A-Z][a-z]+)'s ([a-z]+) is (\\d+(?:\\.\\d+)?) (" + _量位 + ") (?:larger|bigger|longer|taller|more|heavier) than (twice|thrice|\\d+ times|three times|four times|five times) ([A-Z][a-z]+)'s \\2\\b", '\\1 has \\3 more than \\5 as many \\4 as \\6', s)
    s = re.sub("(?:^|(?<=[.!?]\\s)|(?<=^If ))([A-Z][a-z]+)'s ([a-z]+) is (\\d+(?:\\.\\d+)?) (" + _量位 + ')(?=[.,])', '\\1 has \\3 \\4', s)
    s = re.sub('(?:^|(?<=[.!?]\\s)|(?<=, ))[Hh]ow many (' + _量位 + ") is ([A-Z][a-z]+)'s [a-z]+\\?", 'How many \\1 does \\2 have?', s)
    s = re.sub('(?:^|(?<=[.!?]\\s))(?P<s>[A-Z][a-z]+|He|She|They) (?P<v>has|have|had) (?P<a>[^.?!]*?\\b(?:more|fewer|less|as many)\\b[^.?!]*?) (?:and|but) (?:currently |now |also )?(?P<b>(?:has|have|had) \\d[^.?!]*|(?:twice|half|thrice|\\d+ times|three times|four times) as many [^.?!]*)\\.', lambda m: f"{m['s']} {m['v']} {m['a']}. {m['s']} {(m['b'] if m['b'][:3] in ('has', 'hav', 'had') else m['v'] + ' ' + m['b'])}.", s)
    s = re.sub('\\b(has|had|have|owns|owned) (half|twice|thrice|\\d+ times|three times|four times|five times) the number of ([a-z]+(?: (?!that\\b)[a-z]+)?) (?:that )?([A-Z][a-z]+) (?:has|had|have|owns|owned)\\b', '\\1 \\2 as many \\3 as \\4', s)
    s = re.sub(', (?=\\d+(?:\\.\\d+)? (?:[a-z-]+ ){0,2}?[a-z]+ (?:remained|remain|remains|were left|are left|was left)\\b)', '. ', s)
    不及 = _不及物式()
    if 不及:
        s = re.sub('(?<=[a-z\\d]),?\\s+(?:' + 不及[1] + ')\\s+(?=\\d+(?:\\.\\d+)? (?:[a-z-]+ ){0,3}?(?:' + 不及[0] + ')\\b)', 題文正規.全但不切, s)
    s = re.sub(',\\s+and\\s+(?=(?:his|her|their) [a-z]+ [A-Z][a-z]+ [a-z]+s?\\b)', '. ', s)
    s = re.sub(',?\\s+(?:while|whereas)\\s+(?=(?:(?:his|her|their) [a-z]+ )?[A-Z][a-z]+\\s+[a-z]+|(?:he|she|they)\\s+[a-z]+\\s+\\d|(?:a|an|the) [a-z]+ [a-z]+ (?:costs?|is|was|has|had) )', '. ', s)
    句們 = [x.strip() for x in 題文正規.切句(s) if x.strip()]
    句們 = [x[0].upper() + x[1:] for x in 句們]
    句們 = [y for x in 句們[:-1] for y in _主詞分配(x)] + 句們[-1:]
    if 句們:
        句們[-1] = re.sub('\\b(does|did|do) ([A-Z][a-z]+|he|she|they) (?:now|currently|still) (have|own)\\b', '\\1 \\2 \\3 now', 句們[-1])
    if len(句們) > 1 and re.match('^(?:He|She) ', 句們[0]):
        名們 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 句們[-1]) if w not in ('How', 'What', 'If', 'When', 'In', 'By')}
        if len(名們) == 1:
            句們[0] = 名們.pop() + 句們[0][句們[0].index(' '):]
    out = []
    for x in 句們[:-1]:
        out += _拆子句(x, 方)
    for i, x in enumerate(out):
        m = re.match('^(?:Then |Later )?(\\d+(?:\\.\\d+)?) of (?:those|them|these|the) ((?:[a-z-]+ ){0,2}?[a-z]+) (?:was|were) (?:later |then )?(?:given|handed|sent|returned|passed)(?: back)?(?: to ([A-Z][a-z]+))?(?: (?:before|after|during|on|at|in) [a-z ]+?)?\\.?$', x)
        if not m:
            continue
        前 = next((re.match('^([A-Z][a-z]+) (?:gave|lent|handed|sent|passed) \\d+(?:\\.\\d+)? (?:[a-z-]+ ){0,2}?[a-z]+ to ([A-Z][a-z]+)\\.?$', y) for y in reversed(out[:i]) if re.match('^([A-Z][a-z]+) (?:gave|lent|handed|sent|passed) \\d', y)), None)
        if 前 and (m.group(3) is None or m.group(3) == 前.group(1)):
            out[i] = f'{前.group(2)} gave {m.group(1)} {m.group(2)} to {前.group(1)}.'
    return out + 句們[-1:]

def _切份成有(s: str) -> str:
    動 = '|'.join(map(re.escape, (__import__('問句讀法').載().get('並列散量') or {}).get('切份動') or []))
    if not 動:
        return s
    式 = '(?:^|(?<=[.!?]\\s))(?P<a>A|An|The) (?P<x>[a-z]+) (?:is|was) (?:' + 動 + ') into (?P<n>\\d+) (?:equal |equal-sized |even )?(?P<y>[a-z]+)(?=\\.)'
    ms = list(re.finditer(式, s))
    if len(ms) != 1:
        return s
    m = ms[0]
    x = _幹(m['x'])
    餘 = s[:m.start()] + s[m.end():]
    for w in re.findall('(?i)\\b(\\d+|each|every|per|another|other|all|both) ([a-z]+)\\b', 餘):
        if _幹(w[1]) == x:
            return s
    if re.search('(?i)\\bfraction\\b|\\bpercent', 餘) or not re.search('(?i)\\bof (?:the|that|this) ' + re.escape(m['x']) + '\\b', 餘):
        return s
    return s[:m.start()] + f"{m['a']} {m['x']} has {m['n']} {m['y']}" + s[m.end():]

def _量測成有(s: str) -> str:
    形 = __import__('問句讀法').載().get('量測形容') or []
    if not 形:
        return s
    形式 = '|'.join(map(re.escape, 形))
    句們 = 題文正規.切句(s)
    if len(句們) < 2:
        return s
    mq = re.match('^How (?P<a>' + 形式 + ') (?:is|was|will) (?P<x>the (?:[a-z]+ )?[a-z]+|it|[A-Z][a-z]+) (?:be )?(?P<w>now|then|at the end|in the end|after that|after all that|at first|originally|in the beginning)?\\s*\\?$', 句們[-1])
    if not mq:
        return s
    式 = '^(?:A|An|The) (?P<x>(?:[a-z]+ )?[a-z]+) (?:is|was) (?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+) ' + mq['a'] + '\\.$'
    if mq['x'][0].isupper() and mq['x'] != 'It':
        式 = '^(?P<x>' + re.escape(mq['x']) + ') (?:is|was) (?P<n>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+) ' + mq['a'] + '\\.$'
    中 = [(i, m) for i, x in enumerate(句們[:-1]) if (m := re.match(式, x))]
    if len(中) != 1 or re.search('\\b(?:' + 形式 + ')\\b', ' '.join((x for j, x in enumerate(句們[:-1]) if j != 中[0][0]))):
        return s
    i, m = 中[0]
    名 = m['x'] if m['x'][0].isupper() else f"the {m['x']}"
    if mq['x'] != 'it' and mq['x'] != 名:
        return s
    if mq['x'] == 'it' and (not 名.startswith('the ')):
        return s
    原名 = 名
    名 = 名 if 名[0].isupper() else f"the {m['x'].split()[-1]}"
    主 = '(?:It|it|' + '|'.join((re.escape(w) for n in {原名, 名} for w in (n, n[0].upper() + n[1:]))) + '|He|She|he|she)'
    if any((not re.match('^(?:(?:Then|Later|After that|Next|Finally|Every [a-z]+|Each [a-z]+),? )?' + 主 + ' [a-z]+', x) for j, x in enumerate(句們[:-1]) if j != i)):
        return s
    if re.search('\\b(?:He|She|he|she)\\b', ' '.join(句們[:-1])) and 名.startswith('the '):
        return s
    out = list(句們)
    out[i] = f"{名[0].upper()}{名[1:]} has {m['n']} {m['u']}."
    for j in range(len(out) - 1):
        if j != i and 名.startswith('the '):
            out[j] = re.sub('^(?:(?P<p>(?:Then|Later|After that|Next|Finally),? )[Ii]t|It)\\b', lambda k: (k['p'] or '') + (名 if k['p'] else 名[0].upper() + 名[1:]), out[j])
            out[j] = re.sub('(?<=, and then )it\\b|(?<=, then )it\\b|(?<= and )it(?= [a-z]+s\\b)', 名, out[j])
    起 = mq['w'] in ('at first', 'originally', 'in the beginning')
    out[-1] = f"How many {m['u']} did {名} have at first?" if 起 else f"How many {m['u']} does {名} have now?"
    return ' '.join(out)
_物片 = '(?:[a-z-]+ ){0,2}?[a-z]+'
_人片 = '(?:[A-Z][a-z]+|him|her|them|(?:his|her|their|the) [a-z]+(?: [a-z]+)?)'
_收方片 = '(?:[A-Z][a-z]+|(?:his|her|their) [a-z]+)'

def _雙收各(s: str) -> str:
    import 字組
    V = 字組.選('給動詞')
    數物 = '(?P<n>\\$?\\d+(?:\\.\\d+)?) (?P<x>(?:[a-z-]+ ){0,2}?[a-z]+)'
    頭 = '(?:^|(?<=[.!?]\\s))(?P<S>[A-Z][^.!?]*?) (?P<V>' + V + ') '
    樣們 = (頭 + '(?:each of )?(?P<a>' + _收方片 + ') and (?P<b>' + _收方片 + ') ' + 數物 + '(?: each)?(?=\\s*[.!?])', 頭 + 數物 + '(?: each)? to (?:each of )?(?P<a>' + _收方片 + ') and (?P<b>' + _收方片 + ')(?: each)?(?=\\s*[.!?])')
    for 樣 in 樣們:

        def 換(m):
            if 'each' not in m.group(0).split(m['V'], 1)[1]:
                return m.group(0)
            return f"{m['S']} {m['V']} {m['a']} {m['n']} {m['x']}. {m['S']} {m['V']} {m['b']} {m['n']} {m['x']}"
        s = re.sub(樣, 換, s)
    return s

def _被動正規(s: str) -> str:
    s = re.sub('\\b(?:Chef|Coach|Officer|Captain|Uncle|Aunt|Grandma|Grandpa) (?=[A-Z][a-z]+)', '', s)
    s = re.sub("\\b(in|on|from|to|into|onto|off) ([A-Z][a-z]+)'s(?: [a-z]+)?\\b", '\\1 \\2', s)
    s = re.sub(',? (?:after which|yet) (?=\\d|[A-Z])', '. Then ', s)
    s = re.sub('\\b([A-Z][a-z]+), (?:who|whose) [^,.\\d$]+, (?=[a-z])', '\\1 ', s)
    import 概念詞
    序 = 概念詞.正規('量·順位·序詞')
    s = re.sub('(?:^|(?<=[.!?]\\s))(?P<h>The ' + 序 + ' (?P<o>[a-z]+) [^.!?]*? than the (?:' + 序 + '|last|other))(?=\\s*[.!?])', lambda m: f"{m['h']} {m['o']}", s)
    s = re.sub('(?:[,;] (?:and |but |then |and then |and later )?| (?:and|but|before) (?:then |later )?)(?=(?:\\$?\\d+(?:\\.\\d+)?|[Ss]everal|[Ss]ome) (?:of (?:those|them|these) )?(?:[a-z-]+ ){0,3}?(?:was|were) )', 題文正規.全但不切, s)
    s = re.sub('(?:^|(?<=[.!?]\\s))(?P<p>(?:(?:Then|Later|After that),?\\s+)?\\$?\\d+(?:\\.\\d+)? (?:more )?(?:[a-z-]+ ){0,3}?(?:are|were|is|was) [a-z]+\\b[^.!?,;]*?)(?:,\\s*(?:and\\s+)?(?:then\\s+|later\\s+|after that\\s+)?(?P<s>(?:he|she|they|[A-Z][a-z]+)\\s+[a-z]+)|\\s+and\\s+(?:then\\s+|later\\s+)?(?P<s2>(?:he|she|they)\\s+[a-z]+))', lambda m: f"{m['p']}. {(m['s'] or m['s2'])[0].upper()}{(m['s'] or m['s2'])[1:]}", s)
    s = _雙收各(s)
    s = re.sub('\\b(had|has|began with|started with|starts with|begins with|had only) \\$(\\d+(?:\\.\\d+)?)(?=\\s*(?:[.,;](?!\\d)|and\\b|$))', '\\1 \\2 dollars', s)
    並 = __import__('問句讀法').載().get('並列散量') or {}
    持動 = '|'.join(map(re.escape, 並.get('另一持有動') or ['has']))
    多個 = '|'.join(map(re.escape, 並.get('另一多個詞') or ['third']))
    if not re.search('(?i)\\b(?:' + 多個 + ')\\b', s) and len(re.findall('(?i)\\banother\\b', s)) == 1:
        s = re.sub('(?:^|(?<=[.!?]\\s)|(?<=, ))(?P<a>[Oo]ne|1) (?P<n>[a-z]+) (?P<v>' + 持動 + ') (?P<x>[^.!?]+?)(?:,? and |[.!?]\\s+)[Aa]nother(?: (?P=n))? (?P<v2>' + 持動 + ') ', lambda m: f"{('The' if m['a'][0] == 'O' or m.start() == 0 or s[m.start() - 2:m.start()] in ('. ', '! ', '? ') else 'the')} first {m['n']} {m['v']} {m['x']}. The second {m['n']} {m['v2']} ", s)
    s = re.sub('(?i)\\b(there (?:are|were) \\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?),? compared (?:with|to) (?=\\d)', '\\1 and ', s)
    s = re.sub('(?<=\\d )((?:[a-z-]+ ){0,2}?[a-z]+ (?:are|were|is|was) )([a-z]+) and (?=' + _被失 + '\\b)', lambda m: m.group(1) if not re.fullmatch(_被失 + '|' + _被得, m.group(2)) else m.group(0), s)
    for _ in range(3):
        s2 = re.sub('(\\b(?P<v>had|has|owned|owns|kept|keeps|held|holds|started with|began with|starts with) \\d+(?:\\.\\d+)? (?P<o>' + _物片 + ')\\b(?: (?:in|on) (?:her|his|their|the) [a-z]+)?(?:,? and |, )(?P<s>[A-Z][a-z]+) )(?P<v2>(?:had|has|owned|owns|kept|keeps|held|holds) )?(?:with )?(?P<n>\\d+(?:\\.\\d+)?)(?=\\s*(?:[.,;]|and\\b|$))', lambda m: f"{m.group(1)}{m['v2'] or m['v'] + ' '}{m['n']} {m['o']}", s)
        if s2 == s:
            break
        s = s2
    return s

def _分數正規(s: str) -> str:
    分 = _分片.replace('(?P<f>', '(?:')
    s = s.replace('‑', '-').replace('‐', '-')
    s = re.sub('(?:^|(?<=[.!?]\\s))(?P<h>(?:[A-Z][a-z]+|He|She|They) (?:then |also |first )?[a-z]+ )(?P<f>\\d+/\\d+|(?:one|two|three)[ -](?:half|thirds?|fourths?|quarters?|fifths?|sixths?|eighths?|tenths?)|half) (?=(?:on|to|for|at|in|during) )', lambda m: f"{m['h']}{m['f']} of them ", s)

    def _所有分(m):
        前句們 = 題文正規.切句(s[:m.start()].strip())
        if not 前句們 or not re.match('^(?:[A-Z][a-z]+|He|She|They) (?:has|had|have|owns|owned|starts with|started with|begins with|began with)\\b', 前句們[-1]) or [_幹(x) for x in re.findall('\\b\\d+ ([a-z]+)\\b', ' '.join(前句們))] != [_幹(m['x'])]:
            return m.group(0)
        return f"{m['h']}{m['f']} of them"
    s = re.sub('(?:^|(?<=[.!?]\\s))(?P<h>(?:[A-Z][a-z]+|He|She|They) (?:then |also |first )?[a-z]+ )(?P<f>\\d+/\\d+|(?:one|two|three)[ -](?:half|thirds?|fourths?|quarters?|fifths?|sixths?|eighths?|tenths?)|half) of (?:his|her|their) (?P<x>[a-z]+)(?= (?:to|for) )', _所有分, s)
    s = re.sub('(?<=\\bof them )(on|in|at|during) (\\w+(?: \\w+)?) and (?P<f>\\d+/\\d+|(?:one|two|three)[ -](?:half|thirds?|fourths?|quarters?|fifths?|sixths?|eighths?|tenths?)|half) (?=(?:on|to|for|at|in|during) )', lambda m: f"{m[1]} {m[2]} and {m['f']} of them ", s)
    s = re.sub('(?:^|(?<=[.!?]\\s))(\\d+(?:\\.\\d+)?(?:%| percent)|\\d+/\\d+|(?:One|Two|Three|one|two|three)[ -](?:half|thirds?|fourths?|quarters?|fifths?|sixths?|eighths?|tenths?)|Half) (?=(?:are|were) [a-z]+\\.)', lambda m: f'{m[1][0].upper()}{m[1][1:]} of them ', s)
    s = re.sub('\\blet (' + 分 + ') of (them|it|(?:the|his|her) [a-z]+) go\\b', 'lost \\1 of \\2', s)
    s = re.sub('\\b(\\d+/\\d+)(?:rd|th|nd|st)\\b', '\\1', s)
    s = re.sub('(?:^|(?<=[.!?]\\s))On the (?:first|second|third|fourth|fifth|last|next) (?:night|day|morning|evening|week|month|year),? (?=(?i:' + 分 + ') of )', '', s)
    s = re.sub(',? and on the (?:first|second|third|fourth|fifth|last|next) (?:night|day|morning|evening|week|month|year),? (' + 分 + ') (are|were|get|got) ', '. \\1 of them \\2 ', s)
    s = re.sub('(?:^|(?<=[.!?]\\s))([A-Z][a-z]+) ([a-z]+ \\d+(?:\\.\\d+)? [a-z]+),? (?:and )?then ([a-z]+ ' + 分 + ' of )', '\\1 \\2. \\1 \\3', s)
    s = re.sub('(?:^|(?<=[.!?]\\s))Of the (\\d+) ([a-z]+) (in|on|inside) (a|an|the) ([a-z]+), (?=\\d)', 'There are \\1 \\2 \\3 \\4 \\5. Of these, ', s)
    s = re.sub('(?:^|(?<=[.!?]\\s))(?P<h>(?:[A-Z][a-z]+|The [a-z]+) (?:then |also |first )?[a-z]+ )(?P<a>' + 分 + ' of [^.,;]+?),? and (?:then )?(?P<b>' + 分 + ' of [^.]+?)\\.', lambda m: f"{m['h']}{m['a']}. {m['h']}{m['b']}.", s)
    s = re.sub(',? and (?:then )?(?=(?i:' + 分 + ') of (?:the |her |his |its |their )?(?:remaining |leftover )?[a-z]+ (?:was|were|is|are) )', '. ', s)
    s = re.sub('(?:^|(?<=[.!?]\\s))Out of (?:her|his|their) (\\d+(?:\\.\\d+)?) dollars, ([A-Z][a-z]+) (first |then )?([a-z]+) (' + 分 + ') on ', lambda m: f"{m[2]} has {m[1]} dollars. {m[2]} {m[3] or ''}{m[4]} {m[5]} of her money on ", s)
    return s
_比片頭 = '(?:\\d+(?:\\.\\d+)? (?:more|fewer|less) |the same number of |(?:twice|half|three times|four times|\\d+ times) as many )'

def _主詞分配(x: str) -> list[str]:
    m = re.match('^(?P<s>(?:(?:His|Her|Their) [a-z]+ )?[A-Z][a-z]+|He|She|They) (?P<v>[a-z]+) (?P<a>' + _比片頭 + '[a-z ]+?(?: than| as) [A-Z][a-z]+|' + _比片頭 + '[a-z ]+?) and (?P<b>' + _比片頭 + '[a-z ]+?(?:(?: than| as) [A-Z][a-z]+)?)\\s*\\.?$', x)
    if not m:
        x = re.sub('^(?:In|On|At|Inside) (?:a|an|the|her|his|their) [a-z]+(?: [a-z]+)?, (?=[A-Z])', '', x)
        m = re.match('^(?P<s>(?:(?:His|Her|Their) [a-z]+ )?[A-Z][a-z]+|He|She|They) (?P<v>[a-z]+) (?P<l>\\d+(?:\\.\\d+)? [a-z ]+?(?:, \\d+(?:\\.\\d+)? [a-z ]+?)+,? and \\d+(?:\\.\\d+)? [a-z ]+?)\\s*\\.?$', x)
        if not m:
            return [x]
        return [f"{m['s']} {m['v']} {p}." for p in re.split(',? and |, ', m['l'])]
    return [f"{m['s']} {m['v']} {m['a']}.", f"{m['s']} {m['v']} {m['b']}."]
_名 = '(?:[A-Z][a-z]+|him|her|them|(?:his|her|their) [a-z]+)'
_給被 = '(?:given|handed|sent|passed|lent|mailed|paid)'
_被動事件 = re.compile('\\b(?:was|were|got|have been|had been)\\s+(?:then |later |also )?(?:taken|stolen|moved|transferred|delivered|returned|borrowed|passed|added|brought|awarded|given|handed|sent|removed|eaten|dropped|lent|collected|picked up|used|sold|lost)\\b', re.I)
_被給 = '(?:given|handed|sent|passed|lent|mailed|transferred|moved|returned|awarded|brought|delivered|carried|shipped)(?: back| over)?'
_時詞 = {'morning', 'afternoon', 'evening', 'night', 'day', 'week', 'month', 'year', 'weekend', 'meantime', 'end', 'beginning', 'start', 'meanwhile', 'past', 'future', 'first', 'second', 'first place'}
_受格主 = {'him': 'He', 'her': 'She', 'them': 'They'}

def _被動主動(x: str) -> str:
    x = re.sub('^(?:Then|Later|Next|After that|Finally|When|After|Once|As soon as),?\\s+(?=\\$?\\d)', '', x)
    n = '(?:(?P<n>\\$?\\d+(?:\\.\\d+)?) (?P<o>(?:new |more |other )?' + _物片 + '|of (?:those|them|these) ' + _物片 + ')|(?P<n2>\\$\\d+(?:\\.\\d+)?)(?P<o2>))'
    尾 = '(?: (?:for|during|on|at|in|before|after|while) [a-z ]+?| today| yesterday| later| again)?\\s*[.!]?$'

    def 物(m):
        if m['n2']:
            return f"{m['n2'][1:]} dollars"
        o = re.sub('^(?:new|more|other|of (?:those|them|these)) ', '', m['o'])
        return f"{m['n']} {o}" if not m['n'].startswith('$') else f"{m['n'][1:]} dollars"

    def 人(w):
        return w[0].upper() + w[1:] if w.split()[0] in ('his', 'her', 'their', 'the') else w
    m = re.match('^' + n + ' (?:was|were|got|is|are) (?:then |later )?' + _被給 + ' (?:from (?P<a>' + _人片 + ') to (?P<b>' + _人片 + ')|to (?P<b2>' + _人片 + ') (?:from|by) (?P<a2>' + _人片 + ')|by (?P<a3>' + _人片 + ') to (?P<b3>' + _人片 + '))' + 尾, x)
    if m:
        A, B = (m['a'] or m['a2'] or m['a3'], m['b'] or m['b2'] or m['b3'])
        return f'{人(A)} gave {物(m)} to {B}'
    m = re.match('^' + n + ' (?:was|were) (?:then |later )?(?:borrowed|taken|collected) by (?P<b>' + _人片 + ') from (?P<a>' + _人片 + ')' + 尾, x)
    if m:
        return f"{人(m['a'])} gave {物(m)} to {m['b']}"
    m = re.match('^' + n + ' (?:(?:was|were) (?:then |later )?' + _被給 + ' to (?P<b>[A-Z][a-z]+|him|her|them)|(?:is|are) (?:then |later )?' + _被給 + ' to (?P<b2>him|her|them))' + 尾, x)
    if m and m['b2']:
        m = {**m.groupdict(), 'b': m['b2']}
    if m and (not (m['o'] or '').startswith('of ')):
        return f"{_受格主.get(m['b'], m['b'])} received {物(m)}"
    m = re.match('^(?P<b>[A-Z][a-z]+|He|She|They) (?:is|was|are|were|gets|got) (?:then |later |also )?(?:given|handed|sent|lent|awarded) ' + n + 尾, x)
    if m and (not (m['o'] or '').startswith('of ')):
        return f"{m['b']} received {物(m)}"
    m = re.match('^' + n + ' (?:was|were) (?:then |later )?(?:taken|collected|removed|borrowed|stolen) (?:away )?from (?P<a>[A-Z][a-z]+)' + 尾, x)
    if m:
        return f"{m['a']} lost {物(m)}"
    m = re.match('^' + n + ' (?:was|were) (?:then |later )?(?:taken|removed|eaten|used|picked up|collected)(?: away| out)? from (?:the|a) (?P<y>[a-z]+)(?: by ' + _人片 + ')?' + 尾, x)
    if m and m['y'] not in _時詞:
        return f"The {m['y']} lost {物(m)}"
    m = re.match('^(' + n + ' (?:was|were) (?:then |later )?(?:eaten|used|taken|removed|picked up)) by ' + _人片 + 尾, x)
    if m:
        return m.group(1)
    m = re.match('^' + n + ' (?:was|were|sat|lay|stood) (?:stacked |sitting |placed |kept )?(?:on|in) (?P<b>[A-Z][a-z]+)(?: (?:at|in|on) [a-z ]+?)?\\s*[.!]?$', x)
    if m:
        return f"{m['b']} had {物(m)}"
    m = re.match('^' + n + ' (?:was|were|sat|lay|stood) (?:stacked |sitting |placed |kept |piled )?(?:on|in|inside) (?:a|an|the) (?P<y>[a-z]+)(?: (?:before|at|in|on|during) [a-z ]+?)?\\s*[.!]?$', x)
    if m and m['y'] not in _時詞:
        return f"The {m['y']} had {物(m)}"
    m = re.match('^' + n + ' (?:was|were) (?:then |later )?(?P<v>delivered|sent|shipped|mailed|carried|transferred|moved) to (?:a|an|another) (?P<y>[a-z]+)' + 尾, x)
    if m and m['y'] not in _時詞:
        return f'{物(m)} were sent out'
    m = re.match('^' + n + ' (?:was|were) (?:then |later )?(?:dropped|added|put|placed|brought|delivered|returned|poured) (?:in|into|to|onto|on) (?:the|a) (?P<y>[a-z]+)(?: by (?:' + _人片 + '))?' + 尾, x)
    if m and m['y'] not in _時詞:
        return f"The {m['y']} received {物(m)}"
    return x

def _主動化(x):
    x = _被動主動(x)
    x = re.sub('^(\\d+(?:\\.\\d+)?(?: more)? [a-z]+(?: [a-z]+)?) (?:are|were|is|was) ' + _給被 + ' to (' + _名 + ') by (' + _名 + ')(?=[.,]|$)', lambda m: f'{m.group(3)[0].upper()}{m.group(3)[1:]} gave {m.group(1)} to {m.group(2)}', x)
    x = re.sub('^(' + _名 + ') (?:is|was|gets|got) ' + _給被 + ' (\\d+(?:\\.\\d+)?(?: more)? [a-z]+(?: [a-z]+)?) by (' + _名 + ')(?=[.,]|$)', lambda m: f'{m.group(3)[0].upper()}{m.group(3)[1:]} gave {m.group(2)} to {m.group(1)}', x)
    前句 = []

    def _關(m):
        前句.append(f'{m.group(1)} {m.group(2)} {m.group(3)}.')
        return m.group(1)
    x = re.sub('\\b([A-Z][a-z]+|(?:his|her|their) [a-z]+), who (has|had|owns|owned|scored) (\\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?)(,|(?=\\.?$))', _關, x)
    if 前句:
        x = ' '.join(前句) + ' ' + x
    _倍 = '(twice|half|three times|four times|five times|\\d+ times|thrice|double|triple)'
    x = re.sub("^([A-Z][a-z]+)'s (?:collection|pile|stack|stash|supply|box|jar|bag|count|total) (has|had|contains|contained|holds|held|is|was) ", '\\1 \\2 ', x)
    x = re.sub("\\bthan ([A-Z][a-z]+)'s(?: (?:collection|pile|stack|stash|supply|count|total))?(?=\\s*(?:does|did|has|had)?\\s*[.!]?$)", 'than \\1', x)
    x = re.sub('\\b(\\d+(?:\\.\\d+)?) ([a-z]+) (more|fewer|less) than\\b', '\\1 \\3 \\2 than', x)
    x = re.sub('^The number of ([a-z]+) (?:that )?([A-Z][a-z]+) (?:has|had|owns|owned|collected) is ' + _倍 + ' (?:the number|that)(?: of \\1)? (?:that )?([A-Z][a-z]+) (?:has|had|owns|owned|collected)\\.?$', lambda m: f"{m.group(2)} has {m.group(3).replace('double', 'twice')} as many {m.group(1)} as {m.group(4)}.", x)
    x = re.sub('^The number of ([a-z]+) (?:that )?([A-Z][a-z]+) (?:has|had|owns|owned|collected) is (\\d+) (more|fewer|less) than (?:the number|that)(?: of \\1)? (?:that )?([A-Z][a-z]+) (?:has|had|owns|owned|collected)\\.?$', '\\2 has \\3 \\4 \\1 than \\5.', x)
    x = re.sub(', who (has|had|owns|owned) ((?:\\d+(?:\\.\\d+)? (?:more|fewer|less)|twice as many|\\d+ times as many|three times as many|half as many) [a-z]+ (?:than|as) [A-Z][a-z]+)\\.?$', lambda m: f". {(re.search('([A-Z][a-z]+)(?=[^A-Z]*, who)', x).group(1) if re.search('([A-Z][a-z]+)(?=[^A-Z]*, who)', x) else 'He')} {m.group(1)} {m.group(2)}.", x)
    x = re.sub('^([A-Z][a-z]+) (?:has|had|possesses|possessed|owns|owned) ' + _倍 + ' (?:the amount of money|as much money) (?:that |as )?([A-Z][a-z]+)(?: (?:has|had|does|did))?\\.?$', lambda m: f"{m.group(1)} has {m.group(2).replace('double', 'twice')} as many dollars as {m.group(3)}.", x)
    x = re.sub('\\b(\\d+ times|twice|three times|four times) more ((?:[a-z-]+ ){0,2}?[a-z]+) than\\b', '\\1 as many \\2 as', x)
    x = re.sub('^(?:Altogether|Together|In total|Combined), ([A-Z][a-z]+ and [A-Z][a-z]+ have \\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?)\\.?$', '\\1 altogether.', x)
    m = re.match('^(' + _主片 + ') (has|had|have|owns|possesses|started with|starts with|bought|buys|got|gets) (.+?)\\.?$', x)
    if m:
        import 教材
        段 = [d for d in 教材.規則('並列集合').段們(m.group(3)) if d['種'] == '數物' and d['起'] == 0 and (d['訖'] == len(m.group(3)))]
        if 段:
            x = ' '.join((f'{m.group(1)} {m.group(2)} {n} {w}.' for n, w in zip(段[0]['數'], 段[0]['成員']))).rstrip('.')
    m = re.match('^(' + _主片 + ') ([a-z]+ [^,]*?(?:\\d|half|third|fourth|quarter|fifth)[^,]*?) and ([a-z]+) (.+?)\\.?$', x)
    if m and (_方向().get(m.group(3)) or m.group(3) in ('receives', 'received', 'buys', 'bought')):
        主1, 述1 = (m.group(1), m.group(2))
        w1, _, 餘1 = 述1.partition(' ')
        if re.match('(?:The|An?|His|Her|Their) [a-z]+$', 主1) and (not _方向().get(w1)) and _方向().get(餘1.split(' ', 1)[0]):
            主1, 述1 = (f'{主1} {w1}', 餘1)
        x = f'{主1} {述1}. {主1} {m.group(3)} {m.group(4)}'
    m = re.match('^(' + _主片 + ') ([a-z]+) (\\d+(?:\\.\\d+)? [a-z]+[^,]*?) and (\\d+(?:\\.\\d+)? [a-z]+.*?)\\.?$', x)
    if m and _方向().get(m.group(2)) and (not re.search('\\bwith (?:his|her|their|its|[A-Z])[^,]*$', m.group(3))):
        x = f'{m.group(1)} {m.group(2)} {m.group(3)}. {m.group(1)} {m.group(2)} {m.group(4)}'
    m = re.match('^(' + _主片 + ') ([a-z]+) (.+? of (?:his|her|their) (?:money|[a-z]+)(?: on [a-z ]+?)?) and ((?:half|one|a|two|three|1|\\d)[ -]?[a-z]* of (?:his|her|their) (?:remaining |leftover )?(?:money|[a-z]+)(?: on [a-z ]+?)?)\\.?$', x)
    if m:
        x = f'{m.group(1)} {m.group(2)} {m.group(3)}. {m.group(1)} {m.group(2)} {m.group(4)}'
    return x
_ing過去 = {'giving': 'gave', 'receiving': 'received', 'buying': 'bought', 'selling': 'sold', 'eating': 'ate', 'spending': 'spent', 'losing': 'lost', 'getting': 'got', 'finding': 'found', 'taking': 'took', 'making': 'made', 'lending': 'lent', 'sending': 'sent', 'winning': 'won', 'paying': 'paid', 'putting': 'put', 'throwing': 'threw', 'baking': 'baked'}
_名單段 = re.compile('^[A-Z][a-z]+(?:, [A-Z][a-z]+)+\\.?$')
_助動 = re.compile("\\b(?:have|do|does|did|will|would|can|could|should|must|may|might|am)\\b|\\b(?:it|he|she|that|there)['’]s\\b|\\w['’](?:re|ve|ll)\\b", re.I)
_多久段 = re.compile('(?:Over|In|During|For|After|Within|Every) (?:the )?(?:(?:last|next|past|first) )?\\d+ (?:second|minute|hour|day|week|month|year)s?\\.?$')

def _碎段(c: str) -> bool:
    if _名單段.match(c):
        return True
    if not re.search('\\d', c) or _助動.search(c):
        return False
    if _多久段.match(c) or re.match('[A-Z][a-z]+ing ', c):
        return False
    import 詞形
    if re.match('(?:The|An?) [a-z]+s \\d', c) and (r := 詞形.動詞還原(c.split()[1])) and (r[1] == '三'):
        return False
    字 = re.findall("[A-Za-z']+|\\d[\\d.,/]*", c)
    for i, w in enumerate(字):
        前 = 字[i - 1].lower() if i else ''
        if 前 in ('a', 'an', 'the', 'his', 'her', 'their', 'its', 'of', 'in', 'on', 'at', 'with', 'for', 'from', 'by', 'each', 'every') or 前[:1].isdigit():
            continue
        r = 詞形.動詞還原(w.lower()) if w.isalpha() else None
        if r and r[1] != '進':
            return False
    return True

def _拆子句(x, 方):
    out = _拆子句本(x, 方)
    if len(out) > 1 and any((_碎段(c) for c in out)) and (not _碎段(x)):
        return [x]
    return out

def _拆子句本(x, 方):
    mz = re.match('^(?:Before|After|During|At|By)\\s+((?:the |her |his |their |a )?[a-z]+(?: [a-z]+)?),\\s+(?=[A-Z])', x)
    if mz and (not re.match('^Before\\s+(?:that|this|then),', x)) and (not re.search('\\d', mz.group(1))) and (not any((_方向().get(w) for w in mz.group(1).split()))) and (not re.search('(?:ing|ed)\\b', mz.group(1))):
        x = x[mz.end():]
    x = re.sub('^After (?:the|this|that) [a-z]+, (?=[A-Za-z])', '', x)
    x = re.sub('^(?:Then|Later(?: on)?|Next|After that|Afterwards?|Finally|Soon after),?\\s+(?=[A-Za-z])', lambda m: '', x)
    x = re.sub('\\b(among|between) ((?:[A-Z][a-z]+, )+[A-Z][a-z]+), and (?=[A-Z][a-z]+\\b)', '\\1 \\2 and ', x)
    x = x[:1].upper() + x[1:]
    x = _主動化(x)
    try:
        子們 = 方._序排(x)
    except Exception:
        return [x]
    子們 = [c.strip().rstrip('.') for c in 子們 if c.strip()]
    if len(子們) == 2 and re.match('After an? \\d', x) and (not re.match('(?i)after\\b', 子們[0])) and re.match("(?:[A-Z][A-Za-z']*|the|his|her|it)\\b[^,]*? (?:is|are|was|were|became|has|had|weighs|weighed|reached) (?:an? [a-z ]+ of )?\\$?\\d", 子們[1]):
        子們[1] = 'After that, ' + 子們[1]
    細 = []
    for c in 子們:
        if re.match('^(?:Before\\s+(?:that|this|then)|Previously|Earlier),\\s+', c, re.I) and (not re.search('\\d.*,', c)):
            細.append(c)
        else:
            細 += [y.strip() for y in re.split(',\\s*(?:and\\s+)?(?:then\\s+)?(?=(?:[A-Z][a-z]+|he|she|they|it|his [a-z]+|her [a-z]+)\\s+[a-z]+(?:ed|ought|ave|ot|old|ent|ew|ook|ade|ate|ost|ound|on|ut|ays|as|ad)\\b)|\\s+and\\s+(?=(?:receiving|giving|buying|selling|eating|spending|losing|getting|finding|taking)\\b)', c) if y.strip()]
    import 問句讀法
    列動 = (問句讀法.載().get('多價買全') or {}).get('列價動') or []
    if 列動:
        列RE = '(?:' + '|'.join(map(re.escape, 列動)) + ') \\$?\\d'
        細 = [y.strip() for c in 細 for y in (re.split(',\\s+(?=(?:(?:a|an|the) )?[a-z]+ ' + 列RE + ')', c) if re.match('^(?:(?:A|An|The) )?[A-Za-z]+ ' + 列RE, c) else [c]) if y.strip()]
    細2 = []
    for c in 細:
        m = re.search('\\s+and\\s+(?=[A-Z][a-z]+\\s+(?:has|had|owns|owned|is|was|gets|got|buys|bought|gives|gave|kept|keeps|held|holds|started with|began with)\\b)', c)
        if m and re.search('\\d', c[:m.start()]):
            細2 += [c[:m.start()], c[m.end():]]
        else:
            細2.append(c)
    細 = 細2
    主 = next((m.group(1) for c in 細 if (m := re.match('^((?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey))\\s+[a-z]', c)) and (not c.lower().startswith(tuple(_ing過去)))), None)
    for i in range(1, len(細)):
        前 = re.match('^((?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey) [a-z]+) \\d', 細[i - 1])
        if 前 and re.match('^\\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?\\.?$', 細[i]):
            細[i] = f'{前.group(1)} {細[i]}'
    if len(細) > 1 and any((re.match('^(?:\\$?\\d|[a-z]+ (?:of|are|is)\\b)', c) for c in 細)):
        return [x]
    out = []
    for c in 細:
        m = re.match('^([a-z]+ing)\\b(.*)$', c)
        if m:
            if m.group(1) not in _ing過去 or 主 is None:
                return [x]
            c = f'{主} {_ing過去[m.group(1)]}{m.group(2)}'
        c = re.sub('^(?:and\\s+)?(?:then|later|afterwards?|also|finally|soon after)\\s+', '', c)
        if 主 and re.match('^[a-z]+(?:ed|s|ought|ave|ot|old|ent|ew|ook|ade|ate|ost|ound|on|ut|ays)\\b', c) and _方向().get(c.split()[0]):
            c = f'{主} {c}'
        c = re.sub('^(?:After|Once|When|As soon as|Then)\\s+(?=[A-Z][a-z]+\\s+[a-z])', '', c)
        mz = re.match('^(?:Before|During|While|On|At|By|In|For|To get ready for|Because)\\b[^,\\d]*,\\s+(?=[A-Z])', c)
        if mz and (not re.match('^Before\\s+(?:that|this|then),', c)) and (not any((_方向().get(w.lower()) for w in re.findall('[A-Za-z]+', mz.group(0))))):
            c = c[mz.end():]
        c = re.sub('^(?:(?:On|In|During|By|At|Last|This|Early|Later)\\s+(?:the\\s+)?(?:[A-Z][a-z]+day|morning|afternoon|evening|night|weekend|week|month|year|first day|second day|next day|end of the day)(?:\\s+(?:morning|afternoon|evening|night))?|Yesterday|Today|Afterwards?|Later(?: that day)?|The next day|Next),\\s*', '', c)
        out.append(c[0].upper() + c[1:] + '.')
    return out

def _數們(s: str):
    import 思考迴圈_方程 as 方
    return 方._數(s)
_語形名詞 = None

def _幹本(w: str) -> str:
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|xes|sses)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def _幹(w: str) -> str:
    global _語形名詞
    w = w.lower()
    r = _幹本(w)
    if r == w:
        if w.endswith('ie') and len(w) > 4:
            return w[:-2] + 'y'
        return r
    if _語形名詞 is None:
        try:
            import json
            d = json.loads((Path(__file__).resolve().parent / '語形' / '語形表.json').read_text(encoding='utf-8'))
            _語形名詞 = (set(d.get('名詞原形') or []), d.get('名詞例外') or {})
        except (OSError, ValueError):
            _語形名詞 = (set(), {})
    原形 = _語形名詞[0]
    if not 原形 or r in 原形:
        return r
    if w in 原形 and w.endswith('us'):
        return w
    if w.endswith('uses') and w[:-2] in 原形:
        return w[:-2]
    return r

def _人性別(p: str) -> str | None:
    try:
        import 吸附
        return 吸附._性別(p.split()[-1].lower())
    except Exception:
        return None
_功能詞快 = []

def _句首功能詞() -> set:
    if not _功能詞快:
        try:
            _功能詞快.append(set(json.load(open(_MOD / '知識庫' / '非人名.json', encoding='utf-8')).get('句首副詞與功能詞', [])))
        except Exception:
            _功能詞快.append(set())
    return _功能詞快[0]

class _讀者:

    def __init__(self):
        import 思考迴圈 as T
        import 思考迴圈_翻成交換格式 as 翻
        self.簿 = 翻._簿(T)
        self.t = 0
        self.題性 = {}
        self.末名 = None
        self.次名 = None
        self.容器 = {}
        self.容器組 = {}
        self.見 = set()
        self.物最近 = None
        self.年齡 = False
        self.原文 = ''
        self.未來經過 = None
        self.過去經過 = None
        self.問年 = False
        self.分割 = {}
        self.子類 = {}

    def 物名(self, o: str) -> str:
        詞 = (o or '').split(' of ')[0].split()
        if not 詞:
            return ''
        頭 = _幹(詞[-1])
        修 = [w.lower() for w in 詞[-3:-1] if w.lower() in self.子類.get(頭, ())]
        if 修:
            return f'{修[-1]} {頭}'
        父 = sorted((P for P, 類 in self.子類.items() if 頭 in 類 and P != 頭))
        if len(詞) == 1 and len(父) == 1 and (not any((o == 頭 for _, o in self.見))):
            return f'{頭} {父[0]}'
        return 頭

    def 子帳(self, 主, 物) -> list[str]:
        return sorted((o for p, o in self.見 if p == 主 and o.endswith(' ' + 物) and (o.split()[0] in self.子類.get(物, ()))))

    def 具名人們(self) -> set:
        return {p for p, _ in self.見 if p and p not in ('外', '*')} | {k for k in self.簿.人 if k and k not in ('外', '*')}

    def 性別(self, p) -> str | None:
        別 = _人性別(p) or self.題性.get(p)
        if 別 or not _真名(p) or any((q != p and _真名(q) for q in self.具名人們())):
            return 別
        所 = {x.lower() for x in re.findall('(?i)\\b(his|her) (?=[a-z]+\\b)', ' '.join(getattr(self, '句們', None) or []))} if any((_人性別(q) for q in self.具名人們())) else set()
        return {'his': 'm', 'her': 'f'}[所.pop()] if len(所) == 1 else None

    def _代指(self, w: str, 受: bool, 排: str | None) -> str | None:
        lw = w.lower()
        if lw in ('they', 'them') and len(self.具名人們()) >= 2:
            return None
        前受 = getattr(self, '末受代', None)
        if 受 and 前受 and (前受[0] == lw) and (前受[1] != 排) and (前受[1] in self.具名人們()):
            return 前受[1]
        if 受 and 排 is not None and (self.末名 == 排):
            c = self.次名
        else:
            c = self.末名 if self.末名 is not None else self._唯一人物(w, 受, 排)
        性 = {'he': 'm', 'him': 'm', 'she': 'f', 'her': 'f'}.get(lw)
        if 性 and c and (self.性別(c) not in (性, None)):
            候 = [p for p in self.具名人們() if p != c and (not (受 and p == 排)) and (self.性別(p) in (性, None))]
            c = 候[0] if len(候) == 1 else None
        elif 性 and c is None and 受 and (排 is not None):
            候 = {p for p, _ in self.見 if p and p != 排 and any((lw in d['代名'] and re.search('(?:^|[\\s_s])(?:' + '|'.join(map(re.escape, d['字們'])) + ')$', p.lower()) for d in _性別表().values()))}
            c = 候.pop() if len(候) == 1 else None
        elif 性 and c and (not 受) and (self.性別(c) is None) and _真名(c) and any((p != c and _真名(p) and (self.性別(p) in (性, None)) for p in self.具名人們())):
            _代名歧義旗.append(f'{w} 可能是 {c} 或 {[p for p in self.具名人們() if p != c and _真名(p) and (self.性別(p) in (性, None))]}（{c} 性別不明）')
            c = None
        elif 性 and c and (not 受) and (self.性別(c) is None) and _真名(c) and re.search('\\b' + re.escape(c) + "'s (?:" + '|'.join((re.escape(x) for d in _性別表().values() if lw in d['代名'] for x in d['字們'])) + ')\\b', ' '.join(getattr(self, '句們', None) or [])):
            _代名歧義旗.append(f'{w} 可能是 {c} 或 {c} 的家人（{c} 性別不明）')
            c = None
        if 性 and c and (_人性別(c) is None):
            self.題性[c] = 性
        if 受 and c:
            self.末受代 = (lw, c)
        return c

    def 主(self, w: str, 受: bool=False, 排: str | None=None) -> str | None:
        w = w.strip()
        if w.lower() in _代名:
            return self._代指(w, 受, 排)
        w = re.sub('^(?:Now|Then|Later|Finally|Today|Yesterday|Next|So|And|But|After|Once|When|If|Before|Since|Because|While|Until|Afterwards)\\s+', '', w)
        if w.lower() in _代名:
            return self._代指(w, 受, 排)
        w = re.sub('^(?:the|a|an|his|her|their)\\s+', '', w, flags=re.I)
        if not w:
            return None
        if w.lower() in _句首功能詞():
            return None
        if re.fullmatch('[A-Z][a-z]+', w) and (not any((p == w for p, _ in self.見))):
            長 = {p for p, _ in self.見 if p.endswith(' ' + w)}
            if len(長) == 1:
                w = 長.pop()
        if w[0].isupper() and (not 受):
            if self.末名 != w:
                self.次名 = self.末名
            self.末名 = w
        return w

    def _唯一人物(self, 代: str, 受: bool=False, 排: str | None=None) -> str | None:
        人們 = {p for p, _ in self.見 if p} | {k for k in self.簿.人 if k and k not in ('外', '*')}
        if len(人們) != 1:
            return None
        p = next(iter(人們))
        if 受 and 排 is not None and (p == 排):
            return None
        頭 = _幹(p.split()[-1].lower())
        for 別, d in _性別表().items():
            if 代.lower() not in d['代名']:
                for 別2, d2 in _性別表().items():
                    if 別2 != 別 and 代.lower() in d2['代名'] and (頭 in {_幹(x) for x in d['字們']}):
                        return None
        return p

    def 登記(self, 句: int, x, 格: str, 主: str, 物: str, 角色: str, ID: str):
        if x[0] is not None:
            self.簿.數格[句, x[0]] = {'格': 格, '值': x[2], '文': x[3], '主': 主, '物': 物, '角色': 角色}
        self.簿.行角色[ID] = f'角色={角色} 句{句} "{x[3]}"'

    def 量(self, 句, x, 主, 物, 角色='持有', t=None):
        實, 物號 = (self.簿.人號(主), self.簿.物號(物))
        ID = f'S{句}.{len(self.簿.事實) + 1}'
        self.簿.事實.append(('量', ID, self.t if t is None else t, 實, 物號, x[2]))
        self.登記(句, x, f'{實}.{物號}@t{(self.t if t is None else t)}', 主, 物, 角色, ID)
        self.見.add((主, 物))
        self.物最近 = 物

    def 移轉(self, 句, x, 甲, 乙, 物, 角色):
        for 端 in (甲, 乙):
            if 端 != '外' and (端, 物) not in self.見:
                self.見.add((端, 物))
                提過 = re.search('\\b' + re.escape(端) + "\\b(?:'s [a-z]+)? (?:has|had|have|owns|owned|keeps|kept|holds|held|saved|starts? with|started with)\\b", re.sub('[^.!?]*\\?', '', getattr(self, '原文', '') or ''))
                名 = self.簿.新量名('x')
                self.簿.量名[名] = None
                self.簿.事實.append(('量', f'S{句}.0', 0, self.簿.人號(端), self.簿.物號(物), 名))
                self.簿.量角色[名] = {'句': 句, '文': '', '角色': '起始', '由': [], '預設候選': not 提過}
        self.t += 1
        物號 = self.簿.物號(物)
        a = '外' if 甲 == '外' else self.簿.人號(甲)
        b = '外' if 乙 == '外' else self.簿.人號(乙)
        ID = f'S{句}.{len(self.簿.事實) + 1}'
        self.簿.事實.append(('移轉', ID, self.t, a, b, 物號, x[2]))
        給 = 角色 in ('給出', '外人取走')
        self.登記(句, x, f'移轉@t{self.t}', 甲 if 給 else 乙, 物, 角色, ID)
        self.物最近 = 物
        主事 = 甲 if 給 else 乙
        if 主事 != '外':
            self.末事件 = getattr(self, '末事件', {}) | {主事: {'物': 物, '值': x[2], '句': 句, '向': '失' if 給 else '得'}}

    def 比較(self, 句, x, A, B, 物, 型, 角色):
        if 物 == '年齡':
            self.年齡 = True
        ID = f'S{句}.{len(self.簿.事實) + 1}'
        self.簿.事實.append(('比較', ID, self.t, self.簿.人號(A), self.簿.人號(B), self.簿.物號(物), 型, x[2]))
        self.登記(句, x, f'比較@t{self.t}', A, 物, 角色, ID)
_主片 = '(?:(?!(?:The|An?|His|Her|Their) [a-z])[A-Z][a-z]+(?: [A-Z][a-z]+)?|[Hh]e|[Ss]he|[Tt]hey|[Ii]t|(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er|[Tt]heir) [a-z]+(?: [a-z]+)??)'
_持動 = '(?:has|have|had|owns|owned|own|scored|scores|possesses|possessed|kept|keeps|contains|contained|holds|held|is holding|was holding|(?:starts|started|start|began|begins)(?: out| off)? with)'
_量數 = '(?:\\d+ \\d+/\\d+(?!\\s+of\\b)|\\d+/\\d+(?!\\s+of\\b)|\\d+(?:\\.\\d+)?)'
_持 = re.compile('^(?:(?:Now|Then|Later|Finally|In the end|At the end|At first|Initially|Originally|Before that|Before this|Before then|Previously|Earlier),?\\s+)?(?P<s>' + _主片 + ')\\s+(?:originally\\s+|initially\\s+|now\\s+|still\\s+|already\\s+|first\\s+|then\\s+|actually\\s+|currently\\s+)?' + _持動 + '\\s+(?:only\\s+|exactly\\s+)?(?P<n>\\$?' + _量數 + ')\\s+(?P<o>(?:(?!and\\b|or\\b)[a-z-]+\\s+){0,3}?[a-z]+?(?: of [a-z]+(?: [a-z]+)?)?)(?:\\s+(?:left|now|in (?:all|total)|at first|originally|initially|in (?:it|the [a-z]+)|at the same time|' + _句尾起 + "(?=\\s*[.!?]?$)))?(?:,?\\s+(?:neatly |carefully |still |all )?(?:arranged |resting |sitting |stacked |stored |kept |placed |lined up |piled |packed )?(?:in|inside|on|at|beside|under|near) (?:the |her |his |their |a |an |[A-Z][a-z]+'s )?[a-z -]+?)?\\s*[.!]?$")
_持尾禁 = re.compile('\\b(?:altogether|together|combined|in total|in all)\\s*[.!]?$')
_合持 = re.compile('^(?P<t>(?:Together|Combined|Between them),?\\s+)?(?P<a>[A-Z][a-z]+)\\s+and\\s+(?P<b>[A-Z][a-z]+|(?:his|her) [a-z]+)\\s+(?:have|had|own|owned|collected|together have)\\s+(?P<n>\\d+(?:\\.\\d+)?)\\s+(?P<o>(?:[a-z-]+\\s+){0,2}?[a-z]+?)(?P<w>\\s+(?:altogether|in total|in all|combined|together))?\\s*[.!]?$')
_齡 = re.compile('^(?P<s>' + _主片 + ')\\s+is\\s+(?P<n>\\d+)\\s+years?\\s+old\\s*[.!]?$')
_那有 = re.compile('^There\\s+(?:are|were|is|was)\\s+(?P<n>\\d+(?:\\.\\d+)?)\\s+(?P<o>(?:[a-z-]+\\s+){0,2}?[a-z]+?)\\s+(?:in|at|on|inside)\\s+(?:the|a|an|his|her|their)\\s+(?:(?P<飾>[a-z]+)\\s+)?(?P<s>(?!now\\b)[a-z]+)(?P<末>\\s+now)?\\s*[.!]?$')
_移 = re.compile('^(?:Then\\s+|Later\\s+|Next\\s+|After that,\\s+)?(?P<s>' + _主片 + ')\\s+(?:then\\s+|later\\s+|also\\s+|now\\s+|finally\\s+)?(?P<v>[a-z]+(?: (?:away|up|out|back))?)\\s+(?:back\\s+)?(?:(?P<io>[A-Z][a-z]+|him|her|them|(?:his|her|their) (?!more\\b|own\\b|extra\\b)[a-z]+)\\s+)?(?:another\\s+)?(?P<n>\\$?' + _量數 + ')(?:\\s+(?:more\\s+|of (?:his|her|their|the|them)\\s+)?(?P<o>(?!to\\b|from\\b)(?:[a-z-]+\\s+){0,2}?[a-z]+?)?)?(?:\\s+(?P<p>to|from)\\s+(?P<y>[A-Z][a-z]+|him|her|them|(?:his|her|their|the) [a-z]+))?(?:\\s+(?:today|yesterday|later|again|herself|himself|themselves|(?:in|on|at|during) (?:the )?(?:morning|afternoon|evening|night|[A-Z][a-z]+day)|(?:on|this|last|that) [A-Z]?[a-z]+))?(?:\\s+(?:to|in order to) (?:make|build|bake|decorate|fill|feed|plant|share|give away) [a-z ]+?)?\\s*[.!]?$')
_比主 = '(?:[Tt]he (?:first|second|third|other) [a-z]+|[A-Z][a-z]+(?: [A-Z][a-z]+)?|[Hh]e|[Ss]he|(?:[Hh]is|[Hh]er|[Tt]he) [a-z]+(?: [A-Z][a-z]+)?)'
_比方 = '(?:the (?:first|second|third|other) [a-z]+|[A-Z][a-z]+(?: [A-Z][a-z]+)?|him|her|he|she|(?:his|her|the) [a-z]+(?: [A-Z][a-z]+)?)'
_倍差齡 = re.compile('^(?P<a>' + _比主 + ') (?:is|was) (?P<n>\\d+(?:\\.\\d+)?) years? (?P<w>older|younger) than (?P<k>twice|thrice|\\d+ times|three times|four times|five times) (?:as old as (?P<b>' + _比方 + ")|(?P<b2>[A-Z][a-z]+(?: [A-Z][a-z]+)?|(?:his|her|the) [a-z]+)'s age)\\s*[.!]?$")
_比動 = '(?:has|had|have|is|was|owns|owned|own|possesses|possessed|possess|collected|collects|got|gets|scored|scores|keeps|kept|picked|folded|baked|caught|packed|planted|made|won|gathered|found|bought)'
_比差 = re.compile('^(?P<a>' + _比主 + ')\\s+(?P<adv>(?:initially|originally|at first)\\s+)?' + _比動 + '\\s+(?P<n>\\d+(?:\\.\\d+)?)\\s+(?P<w>more|fewer|less|years older|years younger)\\s+(?P<o>(?:[a-z-]+\\s+){0,2}?[a-z]+?\\s+)?than\\s+(?P<b>' + _比方 + ')\\s*(?:does|did|has|have|had|is|owns|do)?\\s*[.!]?$')
_比倍 = re.compile('^(?P<a>' + _比主 + ')\\s+' + _比動 + '\\s+(?P<k>twice|three times|four times|half|\\d+ times)\\s+as\\s+(?P<w>many|much|old)\\s+(?P<o>(?:[a-z-]+\\s+){0,2}?[a-z]+?\\s+)?as\\s+(?P<b>' + _比方 + ')\\s*(?:does|did|has|have|had|is|owns|do)?\\s*[.!]?$')
_比是 = re.compile('^(?P<a>' + _比主 + ')\\s+' + _比動 + '\\s+(?P<n1>\\d+(?:\\.\\d+)?)\\s+(?P<o>(?:[a-z-]+\\s+){0,2}?[a-z]+?),\\s+which is\\s+(?P<n2>\\d+(?:\\.\\d+)?)\\s+(?P<w>more|fewer|less)\\s+than\\s+(?P<b>' + _比方 + ')\\s*(?:does|did|has|have|had|owns)?\\s*[.!]?$')
_倍值 = {'twice': F(2), 'three times': F(3), 'four times': F(4), 'half': F(1, 2)}
_倍名快 = None

def _倍字們() -> dict:
    import 規則語言 as 規語
    d = {str(k).lower(): F(str(v)) for k, v in 規語.值('運算·倍·字', '倍').items()}
    d.setdefault('half', _倍值['half'])
    return d

def _倍名表() -> dict:
    global _倍名快
    if _倍名快 is None:
        _倍名快 = {}
        try:
            for l in open(_MOD / '英文階梯' / '概念表_分' / '比較.jsonl', encoding='utf-8'):
                if '比較·倍·名片' in l:
                    d = json.loads(l)
                    if d.get('詞') == '比較·倍·名片':
                        _倍名快 = {k: [w.lower() for w in d.get(k) or []] for k in ('頭名', '量名', '數名', '形容')}
        except (OSError, ValueError):
            pass
    return _倍名快

def _同主倍(讀, 句, 人, X, Y, k, 文):
    號X, 號Y = (讀.簿.物號(X), 讀.簿.物號(Y))
    ID = f'S{句}.{len(讀.簿.事實) + 1}'
    讀.簿.事實.append(('比較', ID, 讀.t, f'{人}.{號X}', f'{人}.{號Y}', 號X, '倍', k))
    讀.簿.行角色[ID] = f'角色=比較倍 句{句} "{文}"'

def _倍名比(讀, 句, s):
    表 = _倍名表()
    if not 表:
        return False
    倍 = _倍字們()
    K = '|'.join(sorted(map(re.escape, 倍), key=len, reverse=True))
    頭, 量, 數名, 形 = ('|'.join(map(re.escape, 表[x])) for x in ('頭名', '量名', '數名', '形容'))
    m = re.match("^(?:(?P<a>[A-Z][a-z]+)(?:['’]s(?: (?P<ao>[a-z]+))? (?:" + 頭 + '))?|[Tt]he (?:' + 數名 + ') of (?P<ax>[a-z]+(?: [a-z]+)?)) (?:is|was|are|were|scored|scores|has|had|have|possessed|possesses|owns|owned|earned|earns|contains|contained|made|makes) (?:exactly )?(?P<k>' + K + ') (?:the (?:' + 量 + ')(?: of (?P<bx>[a-z]+(?: [a-z]+)?))?(?: (?:of|that))?|as (?:' + 形 + ")(?: (?P<ox>[a-z]+))? as)(?: (?P<b>[A-Z][a-z]+)(?:['’]s)?(?: (?:has|had|have|does|did|is|was|owns|owned))?)?\\s*[.!]?$", s)
    if not m:
        return False
    k, 文 = (倍[m['k'].lower()], m['k'])
    if m['ax']:
        if m['a'] or m['b'] or (not m['bx']):
            return '【漏讀】倍數名片比較：帳主讀不出'
        X, Y = (讀.物名(m['ax']), 讀.物名(m['bx']))
        主們 = {p for p, o in 讀.見 if o == Y}
        if len(主們) != 1:
            return f'【漏讀】倍數名片比較：{Y} 的帳主不唯一（{len(主們)} 個）'
        主 = 主們.pop()
        _同主倍(讀, 句, 讀.簿.人號(主), X, Y, k, 文)
        讀.見.update({(主, X), (主, Y)})
        讀.物最近 = X
        return None
    if not m['a'] or not m['b']:
        return '【漏讀】倍數名片比較：兩邊的人讀不出'
    A, B = (讀.主(m['a']), 讀.主(m['b'], 受=True))
    if not A or not B or A == B:
        return '【漏讀】倍數名片比較：兩邊的人讀不出'
    寫 = [x for x in (m['ao'], m['bx'], m['ox']) if x]
    if 寫:
        物們 = {讀.物名(x) for x in 寫}
        if len(物們) != 1:
            return '【漏讀】倍數名片比較：片語寫了兩種物'
        物 = 物們.pop()
    else:
        物們 = {o for p, o in 讀.見 if p == B}
        if len(物們) != 1:
            return f'【漏讀】倍數名片比較：沒寫物，{B} 簿上的物不唯一（{len(物們)} 個）'
        物 = 物們.pop()
    讀.比較(句, (None, None, k, 文), A, B, 物, '倍', '比較倍')
    讀.見.update({(A, 物), (B, 物)})
    讀.物最近 = 物
    return None

def _倍省略(讀, 句, s):
    倍 = _倍字們()
    K = '|'.join(sorted(map(re.escape, 倍), key=len, reverse=True))
    介 = '(?:in|on|at|during|over|for|this|last|next|the|as|than)\\b'
    m = re.match('^(?:' + _時片頭() + ',?\\s+)?(?:(?P<s>' + _主片 + ') (?:then |also )?(?P<v>[a-z]+) )?(?P<k>(?i:' + K + ')) as (?:many|much)(?: (?!' + 介 + ')(?P<o>[a-z]+(?: (?!' + 介 + ')[a-z]+)?))?(?: as (?:(?:' + _主代() + '|[A-Z][a-z]+) (?:did|had(?: [a-z]+)?) )?(?P<t2>' + _時比() + ')|(?: as (?P<y>[a-z]+(?: [a-z]+)?)))?(?P<t> (?:in|on|at|during|over|for|this|last|next) [A-Za-z ]+?)?\\s*[.!]?$', s)
    if not m:
        return False
    if m['v'] and (not _方向().get(m['v'])):
        return False
    if 句 == 0:
        return '【漏讀】省略比較：前面沒有句子可接'
    k, 文 = (倍[m['k'].lower()], m['k'])
    原 = getattr(讀, '原文', '') or ''
    子 = s.rstrip('.! ')
    i = 原.lower().find(子.lower())
    if i < 0:
        return '【漏讀】省略比較：原文找不到這個子句'
    前 = 原[:i].rstrip()
    if not 前:
        return '【漏讀】省略比較：前面沒有句子可接'
    段 = 題文正規.切句(前)[-1]
    if len(re.findall('\\d+(?:\\.\\d+)?', 段)) != 1:
        return '【漏讀】省略比較：上一句不是恰好一個數（接哪一筆不唯一）'
    前事 = [f for f in 讀.簿.事實 if str(f[1]).startswith(f'S{句 - 1}.') and (not str(f[1]).endswith('.0'))]
    if len(前事) != 1 or 前事[0][0] not in ('量', '移轉'):
        return '【漏讀】省略比較：上一句不是恰好一筆事件／持有'
    f = 前事[0]
    if f[0] == '量':
        if not (m['o'] and m['y']) or m['t']:
            return '【漏讀】省略比較：上一句是持有，要寫 as many X as Y'
        X, Y = (讀.物名(m['o']), 讀.物名(m['y']))
        if 讀.簿.物號(Y) != f[4] or X == Y:
            return '【漏讀】省略比較：as 後面的物不是上一句的物'
        主們 = {p for p, o in 讀.見 if o == Y and 讀.簿.人號(p) == f[3]}
        if len(主們) != 1:
            return '【漏讀】省略比較：上一句的帳主讀不出'
        主 = 主們.pop()
        if m['s'] and 讀.主(m['s']) != 主:
            return '【漏讀】省略比較：主詞跟上一句不同'
        _同主倍(讀, 句, f[3], X, Y, k, 文)
        讀.見.update({(主, X), (主, Y)})
        讀.物最近 = X
        return None
    if m['y']:
        return '【漏讀】省略比較：上一句是事件，as 後面另寫物不收'
    if m['t2']:
        因, _ = _時對上前段(讀, 句, m['t2'])
        if 因:
            return 因
    候 = [(p, e) for p, e in (getattr(讀, '末事件', {}) or {}).items() if e['句'] == 句 - 1]
    if len(候) != 1:
        return '【漏讀】省略比較：上一句的事件主詞不唯一'
    主, e = 候[0]
    if m['s'] and 讀.主(m['s']) != 主:
        return '【漏讀】省略比較：主詞跟上一句不同'
    if m['v'] and _方向().get(m['v']) != e['向']:
        return '【漏讀】省略比較：動詞方向跟上一句不同'
    if m['o']:
        xa, ea = ([_幹(w) for w in m['o'].split()], [_幹(w) for w in e['物'].split()])
        if not (xa[-len(ea):] == ea or ea[-len(xa):] == xa):
            return '【漏讀】省略比較：物跟上一句不同'
    物 = e['物']
    m名, g名 = (_事件基量(讀, e), 讀.簿.新量名('g'))
    讀.簿.量名[g名] = None
    ID = f'S{句}.{len(讀.簿.事實) + 1}'
    讀.簿.事實.append(('比較', ID, 讀.t, g名, m名, 讀.簿.物號(物), '倍', k))
    讀.簿.行角色[ID] = f'角色=比較倍 句{句} "{文}"'
    if e['向'] == '得':
        讀.移轉(句, (None, None, g名, ''), '外', 主, 物, '收到')
    else:
        讀.移轉(句, (None, None, g名, ''), 主, '外', 物, '給出')
    return None
_時片快 = {}

def _主代() -> str:
    if '代' not in _時片快:
        import 規則語言 as 規語
        _時片快['代'] = 規語.編譯('吸附·代·主格')
    return _時片快['代']

def _主代們() -> set:
    if '代們' not in _時片快:
        import 規則語言 as 規語
        _時片快['代們'] = set(規語.說法('吸附·代·主格'))
    return _時片快['代們']

def _時片頭() -> str:
    if '頭' not in _時片快:
        import 規則語言 as 規語
        _時片快['頭'] = 規語.編譯('時序·片段')
    return _時片快['頭']

def _時比() -> str:
    if '比' not in _時片快:
        import 規則語言 as 規語
        _時片快['比'] = 規語.編譯('時序·比較對方')
    return _時片快['比']

def _差詞() -> tuple:
    if '差' not in _時片快:
        import 規則語言 as 規語
        _時片快['差'] = ('(?:' + 規語.編譯('吸附·較多') + '|' + 規語.編譯('吸附·較少') + ')', set(規語.說法('吸附·較少')))
    return _時片快['差']

def _時片(句: str):
    if 're' not in _時片快:
        import 規則語言 as 規語
        _時片快['re'] = re.compile('^' + 規語.編譯('時序·片段') + '\\s*[.,!]?$')
    return _時片快['re'].match(句)

def _前段不查() -> set:
    if '不查' not in _時片快:
        import 規則語言 as 規語
        _時片快['不查'] = set(規語.說法('時序·前段不查'))
    return _時片快['不查']

def _時對上前段(讀, 句, 時):
    們 = getattr(讀, '句們', None) or []
    前 = 句 - 1
    while 0 <= 前 < len(們) and _時片(們[前]):
        前 -= 1
    if 前 < 0 or 前 >= len(們):
        return ('【漏讀】時間省略比較：前面沒有句子可接', None)
    段 = 們[前] + (' ' + 們[前 - 1] if 前 >= 1 and _時片(們[前 - 1]) else '')
    if len(_數們(們[前])) != 1:
        return ('【漏讀】時間省略比較：上一句不是恰好一個數（接哪一筆不唯一）', None)
    尾 = 時.split()[-1].lower()
    if 尾 not in _前段不查() and (not re.search('\\b' + re.escape(尾) + '\\b', 段, re.I)):
        return ('【漏讀】時間省略比較：比的時間不在上一句', None)
    return (None, 前)

def _差省略(讀, 句, s, 數):
    m = re.match('^(?:' + _時片頭() + ',?\\s+)?(?P<s>' + _主片 + ') (?:also |then )?(?P<v>[a-z]+) (?P<n>\\d+(?:\\.\\d+)?) (?P<w>' + _差詞()[0] + ')(?P<o>(?: (?!(?:in|on|at|during|than)\\b)[a-z]+){1,4}?)?(?: (?:in|on|at|during) [A-Za-z ]+?)? than (?:(?:' + _主代() + '|[A-Z][a-z]+) (?:did|had(?: [a-z]+)?|[a-z]+ed) )?(?P<t>' + _時比() + ')\\s*[.!]?$', s)
    if not m or len(數) != 1:
        return False
    if not _方向().get(m['v']):
        return '【漏讀】時間省略比較：動詞方向查不到'
    if 句 == 0:
        return '【漏讀】時間省略比較：前面沒有句子可接'
    因, 前 = _時對上前段(讀, 句, m['t'])
    if 因:
        return 因
    候 = [(p, e) for p, e in (getattr(讀, '末事件', {}) or {}).items() if e['句'] == 前]
    if len(候) != 1:
        return '【漏讀】時間省略比較：上一句的事件不是恰好一筆'
    主, e = 候[0]
    S = 讀.主(m['s'])
    if S != 主 and (not (S is None and m['s'].lower() in _主代們())):
        return '【漏讀】時間省略比較：主詞跟上一句不同'
    if _方向()[m['v']] != e['向']:
        return '【漏讀】時間省略比較：動詞方向跟上一句不同'
    if m['o']:
        xa, ea = ([_幹(w) for w in m['o'].split()], [_幹(w) for w in e['物'].split()])
        if not (xa[-len(ea):] == ea or ea[-len(xa):] == xa or _幹(m['o'].split()[0]) in ea):
            return '【漏讀】時間省略比較：物跟上一句不同'
    物 = e['物']
    m名, g名 = (_事件基量(讀, e), 讀.簿.新量名('g'))
    讀.簿.量名[g名] = None
    號 = -1 if m['w'] in _差詞()[1] else 1
    ID = f'S{句}.{len(讀.簿.事實) + 1}'
    讀.簿.事實.append(('比較', ID, 讀.t, g名, m名, 讀.簿.物號(物), '差', 號 * 數[0][2]))
    讀.登記(句, 數[0], f'比較@t{讀.t}', 主, 物, '比較差', ID)
    if e['向'] == '得':
        讀.移轉(句, (None, None, g名, ''), '外', 主, 物, '收到')
    else:
        讀.移轉(句, (None, None, g名, ''), 主, '外', 物, '給出')
    return None

def _事件基量(讀, e):
    v = e['值']
    if isinstance(v, str) and v in 讀.簿.量名:
        return v
    m名 = 讀.簿.新量名('m')
    讀.簿.量名[m名] = v
    return m名
_母 = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'fourth': 4, 'fourths': 4, 'quarter': 4, 'quarters': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8, 'ninth': 9, 'ninths': 9, 'tenth': 10, 'tenths': 10}
_分片 = '(?P<f>half|(?:a|one|1|\\d+|two|three|four)[ -](?:half|halves|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)|\\d+/\\d+|\\d+(?:\\.\\d+)?(?:%| percent))'
_分句 = re.compile('^(?P<s>' + '(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?|[Hh]e|[Ss]he|[Tt]hey|(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er|[Tt]heir) [a-z]+)' + ')\\s+(?:then\\s+|also\\s+|first\\s+)?(?P<v>[a-z]+(?: away)?)\\s+' + _分片 + '\\s+of\\s+(?:(?:his|her|their|its|the)\\s+(?:remaining\\s+|leftover\\s+)?(?P<o>[a-z]+)|(?P<w>what (?:he|she|they|it) (?:now |still )?(?:has|have|had)(?: left)?|them|it))(?:\\s+(?:on|for|to|at)\\s+(?:the |her |his |their |a |an )?[a-z]+(?: [a-z]+)?)?\\s*[.!]?$')
_分詞 = '(?i:' + _分片.replace('(?P<f>', '(?:') + ')'
_分被 = re.compile('^(?P<f>' + _分詞 + ") of (?:the |its |his |her |their |that |this |(?:a |the )?(?P<p>[a-z]+)'s )?(?P<a>original |remaining |leftover )?(?P<o>[a-z]+)(?: (?:in|at|from) (?:the |a |an )?(?P<c>[a-z]+))? (?:(?:was|were|is|are|got|get|gets|has been|have been) (?:then |later )?(?P<v>(?:poured out|taken away|taken out|given away|lent out|thrown away|[a-z]+ed|sold|lost|eaten|taken|drunk|spent|stolen))|(?P<v2>fly away|flies away|flew away|die|dies|died|run away|ran away|escape|escaped|wander off|wandered off))(?: (?:in|on|at|during|by|over) (?:the |a )?[a-z]+(?: [a-z]+)?)?\\s*[.!]?$")
_分主 = re.compile('^(?P<s>It|[A-Z][a-z]+|The [a-z]+) (?:then |also |first )?(?P<v>[a-z]+) (?P<f>' + _分詞 + ') of (?:the |its |that |this )?(?P<a>original |remaining |leftover )?(?P<o>[a-z]+)(?P<t> (?:into|in|on|at|to|for|during) [A-Za-z ]+?)?\\s*[.!]?$')
_分送 = re.compile('(?P<s>[A-Z][a-z]+) (?:then |also )?(?:gives?|gave) ' + _分片 + ' of (?:(?P<w>them|it|what (?:she|he|they) received)|(?P<屬>the|his|her|their) (?P<o>[a-z]+)(?P<r> (?:she|he|they) received)?) to (?P<b>[A-Z][a-z]+)[.!]?')
_分送雙 = re.compile('(?P<h>(?P<s>[A-Z][a-z]+) (?:then |also )?(?:gives?|gave) )(?P<b>[A-Z][a-z]+) (?P<x>' + _分片.replace('(?P<f>', '(?:') + ' of (?:his|her|their) [a-z]+)(?P<e>[.!]?)$')

def _持物們(讀, 主) -> set:
    人 = 讀.簿.人.get(主)
    名 = {號: w for w, 號 in 讀.簿.物.items()}
    return {x for p, x in 讀.見 if p == 主} | {名.get(f[4]) for f in 讀.簿.事實 if f[0] == '量' and 人 and (f[3] == 人) and 名.get(f[4])}

def _收量們(讀, 主, 物):
    人, 號 = (讀.簿.人號(主), 讀.簿.物號(物))
    return [行[6] for 行 in 讀.簿.事實 if 行[0] == '移轉' and 行[4:6] == (人, 號)]

def _分送指稱相符(主, 指):
    性別 = _人性別(主)
    return not (性別 == 'm' and 指 & {'her', 'she'} or (性別 == 'f' and 指 & {'his', 'he'}))

def _分送入帳(讀, 句, m, 數):
    主, 收 = (讀.主(m['s']), 讀.主(m['b'], 受=True))
    物 = _幹(m['o']) if m['o'] else 讀.物最近
    持 = _持物們(讀, 主) if 主 else set()
    if m['o'] and 物 not in 持 and (m['o'] != 'money') and (物 not in 讀.簿.物):
        if len(持) != 1:
            return f"【規則守門】「{m['屬']} {m['o']}」可指 {len(持)} 種持有物，指誰不明"
        物 = next(iter(持))
    elif m['o'] == 'money' and 'dollar' in 持:
        物 = 'dollar'
    if not 主 or not 收 or 主 == 收 or (物 not in 持):
        return '【漏讀】分送的兩端或來源帳不明'
    if not m['o'] and len({x for p, x in 讀.見 if p == 主}) != 1:
        return '【漏讀】分送的代詞有多種物'
    指 = set((m['屬'] or '', *(m['r'] or m['w'] or '').split()))
    if not _分送指稱相符(主, 指):
        return '【漏讀】分送的代詞與供方不合'
    if m['r'] or (m['w'] or '').startswith('what '):
        收量 = _收量們(讀, 主, 物)
        if len(收量) != 1:
            return '【漏讀】轉送所指的收量不唯一'
        基 = None
    else:
        基 = f'{讀.簿.人號(主)}.{讀.簿.物號(物)}'
    try:
        比 = _分值(m['f'])
    except (ZeroDivisionError, ValueError):
        return '【漏讀】分送比例無效'
    if not 0 < 比 <= 1 or any((not m.start('f') <= x[0] < m.end('f') for x in 數)):
        return '【漏讀】分送比例或數量不明'
    if 基 is None:
        基 = _事件基量(讀, {'值': 收量[0]})
    g = 讀.簿.新量名('g')
    讀.簿.量名[g] = None
    讀.簿.量角色[g] = {'句': 句, '文': m['f'], '角色': '分送', '由': [基]}
    ID = f'S{句}.{len(讀.簿.事實) + 1}'
    讀.簿.事實.append(('比較', ID, 讀.t, g, 基, 讀.簿.物號(物), '倍', 比))
    讀.簿.行角色[ID] = f'''角色=比較倍 句{句} "{m['f']}"'''
    for x in 數:
        讀.登記(句, x, g, 主, 物, '比例', ID)
    讀.移轉(句, (None, None, g, m['f']), 主, 收, 物, '給出')
    return None

def _分給收方另有帳(讀, s: str) -> str | None:
    if not re.search(_分片.replace('(?P<f>', '(?:') + '\\s+(?:of\\b|(?:to|for)\\b)', s, re.I):
        return None
    m = re.search('\\b(?:to|for) (?:the |his |her |their |my |our )?([A-Za-z]+)\\s*[.!]?$', s)
    if not m:
        return None
    w = m.group(1)
    if w.lower() in ('him', 'her', 'them'):
        return '【漏讀】分數給出的收方是代名詞，收方的帳接不上（取分只記給外）'
    原 = getattr(讀, '原文', '') or ''
    名 = 讀.主(w, 受=True) if w[0].isupper() else w
    有帳 = any((p and (p == 名 or p.split()[-1] == w) for p, _ in 讀.見))
    if 有帳 or len(re.findall('\\b' + re.escape(w) + "(?:'s)?\\b", 原)) > 1:
        return f'【漏讀】分數給出的收方（{w}）另有帳或後面再提到，取分只記給外（不猜收方帳）'
    return None

def _分歸主(讀, s: str) -> str | None:
    m, 被 = (_分被.match(s), True)
    if not m:
        m, 被 = (_分主.match(s), False)
        if not m:
            return s
    o = m['o'].lower()
    if o in ('amount', 'it', 'them', 'total'):
        物 = 讀.物最近
    else:
        物 = _幹(o)
        量詞們 = {c for (_, c), x in 讀.容器.items() if x == 物}
        if not any((x == 物 for _, x in 讀.見)) and len(量詞們) == 1:
            物 = 量詞們.pop()
    if 物 and (not any((x == 物 for _, x in 讀.見))):
        整 = sorted({(p, x) for p, x in 讀.見 if p and (not p[0].isupper()) and (_幹(p.split()[-1].lower()) == 物)})
        if len(整) == 1:
            物 = 整[0][1]
    if not 物 or ' ' in 物:
        return None
    if m['a'] and m['a'].startswith('original') and 讀.t:
        return None
    帳主們 = sorted({p for p, x in 讀.見 if x == 物 and p})
    if 被:
        主 = m['p'] or m['c'] or (帳主們[0] if len(帳主們) == 1 else None)
        if 主 and (not any((p == 主 for p, _ in 讀.見))) and re.search(' (?:is|are) ', s):
            return None
        if m['v2']:
            m_v = 'lost'
        else:
            m_v = m['v']
        v = m_v.split()[0]
        if not (re.fullmatch(_被失, m_v) or _方向().get(v) == '失' or m_v in ('stolen', 'lost')):
            return s if m['v'] in ('added',) else None
    else:
        主 = m['s']
        v = m['v'].lower()
        if 主 == 'It':
            主 = 帳主們[0] if len(帳主們) == 1 else None
        elif not any((p == 讀.主(主) and x == 物 for p, x in 讀.見)) and len(帳主們) == 1 and (帳主們[0] != 讀.主(主)) and (not 帳主們[0][0].isupper()):
            主 = 帳主們[0]
            if v in _工作動():
                v = 'lost'
        if v.startswith('pour') and m['t'] and re.match(' (?:into|in) (?:another|a different|a second|a new|a separate)\\b', m['t']):
            v = 'lost'
        elif _方向().get(v) != '失':
            return s
    if not 主 or ' ' in 主:
        return None
    主 = 主 if 主[0].isupper() else 'The ' + 主
    v = v if _方向().get(v) == '失' else 'lost'
    return f"{主} {v} {m['f'].lower()} of the {物}."

def _百分式(讀, f):
    mp = re.fullmatch('(\\d+(?:\\.\\d+)?)\\s*(?:%| percent)', f.strip().lower())
    if not mp:
        return None
    import 世界事實 as W
    return f"{mp.group(1)}*{W._k(讀, 'percent')}"

def _分值(f):
    f = f.lower().replace('-', ' ')
    mp = re.fullmatch('(\\d+(?:\\.\\d+)?)(?:%| percent)', f)
    if mp:
        return F(mp.group(1)) / 100
    if '/' in f:
        a, b = f.split('/')
        return F(int(a), int(b))
    if f == 'half':
        return F(1, 2)
    a, b = f.split(' ', 1)
    子 = {'a': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4}.get(a) or int(a)
    return F(子, _母[b])

def _分原換算(讀, 主, 物, f, 句: str, 百: bool=False):
    if re.search('\\b(?:remaining|leftover|rest|remainder|left|what (?:he|she|they|it) (?:now |still )?(?:has|have|had))\\b', 句, re.I) or (主, 物) not in 讀.見:
        return f
    人號, 物號 = (讀.簿.人號(主), 讀.簿.物號(物))
    倍行 = {g[3]: g for g in 讀.簿.事實 if g[0] == '比較' and str(g[1]).startswith('FL') and (g[6] == '倍') and (str(g[4]).split('@')[0] == f'{人號}.{物號}')}
    原 = getattr(讀, '原文', '') or ''
    mf = re.search('(\\S+(?: percent)?) of (?:them|it|his|her|their|its)\\b', 句)
    if 原 and mf and (mf.group(0) not in 原) and (not re.search('(?<![\\w/])' + re.escape(mf.group(1)) + ' (?:on|to|for|at|in|during) ', 原)):
        return f
    前 = [g for g in 讀.簿.事實 if g[0] in ('取分', '移轉', '取走') and len(g) > 5 and (g[5] == 物號) and (人號 in (g[3], g[4]))]
    if 前 and 前[0][0] == '移轉' and (前[0][4] == 人號) and (not any((g[0] == '量' and g[3] == 人號 and (g[4] == 物號) and (not isinstance(g[5], str)) and (g[5] != 0) for g in 讀.簿.事實))):
        前 = 前[1:]
    if not 前:
        return f
    前 = [('取分', g[1], g[2], g[3], '外', g[5], 倍行[g[6]][7]) if g[0] == '移轉' and g[3] == 人號 and (g[6] in 倍行) else g for g in 前]
    if not all((g[0] == '取分' and g[3] == 人號 and (g[4] == '外') for g in 前)):
        if getattr(讀.簿, '候選組們', None) or not re.search('(?i)\\bof them\\b', 句):
            return _分原兩讀拒
        return ('兩候選', f, 前[0][2] - 1)
    try:
        for g in 前:
            f = f / (1 - F(g[6]))
    except (TypeError, ValueError, ZeroDivisionError):
        return _分原兩讀拒
    if not 0 < f < 1 or 百:
        return '【關係讀錯】分數 of them 換算成現量超過剩下的（或百分比，這版不換算）'
    return f
_分原兩讀源 = ('them＝剩下的', 'them＝原來的')
_分原兩讀拒 = '【關係讀錯】分數 of them 前面已有增減，them 指原量還是剩下的分不清（不猜）'

def _分原兩組(讀, 候) -> None:
    基時 = 候[2]
    行 = 讀.簿.事實.pop()
    _, ID, t, 實, 外, 物號, _r = 行
    g = 讀.簿.新量名('x')
    原 = [('比較', ID + 'a', t, g, f'{實}.{物號}@t{基時}', 物號, '倍', _r), ('移轉', ID + 'b', t, 實, 外, 物號, g)]
    讀.簿.候選組們 = [{'事實': [行], '量名': {}, '答範圍': None, '來源': _分原兩讀源[0]}, {'事實': 原, '量名': {g: None}, '答範圍': None, '來源': _分原兩讀源[1]}]
_被得 = '(?:added|poured in|put in|placed in|(?:put|placed) back(?: in)?|brought in|delivered|returned|donated|stocked|filled in)'
_被失 = '(?:sent out|taken away|taken out|picked up|removed|poured out|drained|sold|used|eaten|lost|taken|given away|borrowed|lent out|thrown away|spilled|drunk)'
_樣被 = '^(?P<n>\\d+(?:\\.\\d+)?) (?P<o>(?:[a-z-]+ ){0,2}?[a-z]+) (?:are|were|is|was|have been|had been|got) (?:then |later |also )?(?:(?P<g>' + _被得 + ')|(?P<l>' + _被失 + '))(?: (?:in|on|at|during|by|from|into|to|for) (?:the |a |an )?[a-z ]+?)?$'

def _被動段們(讀, s: str) -> list:
    import 字組
    前綴 = '^(?:(?:' + 字組.選('被動段時序前綴', 首大寫=True) + ')\\b,?\\s+)+'
    片們 = [p.strip() for p in re.split(',?\\s+(?:and|then)\\s+(?:later\\s+|then\\s+)?|,\\s+', s.strip().rstrip('.')) if p.strip()]
    段們, 欠 = ([], '')
    for p in 片們:
        p = (欠 + ' ' + p).strip() if 欠 else p
        if not re.search('\\d', p):
            欠 = p
            continue
        欠 = ''
        段們.append(re.sub(前綴, '', p))
    if 欠:
        return []
    return 段們

def _不及物式():
    import 問句讀法
    d = 問句讀法.載().get('不及物得失') or {}
    向 = {w: '失' for w in d.get('失') or []} | {w: '得' for w in d.get('得') or []}
    if not 向:
        return None
    動 = '|'.join((re.escape(w) for w in sorted(向, key=len, reverse=True)))
    接 = '|'.join((re.escape(w) for w in d.get('接詞') or ['and']))
    return (動, 接, 向)

def _不及物句(讀, 句: int, s: str, 數):
    式 = _不及物式()
    if not 式 or len(數) != 1:
        return False
    m = re.match('^(?:Then |Later |Suddenly |Finally |Overnight,? )?(?P<n>\\d+(?:\\.\\d+)?) (?:(?:more|new|extra|additional|other) )?(?P<of>of (?:the|them|its|his|her|their|these|those) )?(?P<o>(?:[a-z-]+ ){0,2}?[a-z]+ )?(?:then |later |also |suddenly |soon )?(?P<v>' + 式[0] + '|(?:were|was) ' + _被失 + ')(?: (?:from|in|on|at|into|out of|during|overnight|by|off|out|away)\\b[a-z ]*)?\\s*[.!]?$', s)
    if not m or 數[0][2] != F(m['n']) or (m['v'] not in 式[2] and (not m['of'])):
        return False
    o = (m['o'] or '').strip()
    物 = 讀.物名(o) if o and o not in ('of them', 'them') else 讀.物最近
    if not 物 or not any((x == 物 for _, x in 讀.見)):
        物2 = 讀.物最近
        if o and 物2 and (_幹(o.split()[-1]) not in (物2, _幹(物2.split()[-1]))):
            return '【漏讀】不及物得失句的物題身沒有帳'
        物 = 物2
    主們 = sorted({a for a, x in 讀.見 if x == 物 and a}) if 物 else []
    if len(主們) != 1:
        return '【漏讀】不及物得失句沒寫是誰的帳，這個物的帳主不唯一'
    向 = 式[2].get(m['v'], '失')
    if 向 == '得':
        讀.移轉(句, 數[0], '外', 主們[0], 物, '收到')
    else:
        讀.移轉(句, 數[0], 主們[0], '外', 物, '給出')
    讀.物最近 = 物
    return None

def _分數被動失(讀, 句: int, s: str):
    m = re.match('^(?:(?:Then|Later|Next|Finally|After that),? |(?:In|On|During) the (?:morning|afternoon|evening|night|first day|second day),? )?(?P<f>(?i:' + _分片.replace('(?P<f>', '(?:') + ')) of (?:the|its|his|her|their) (?:(?:original|remaining|leftover) )?(?P<o>(?:[a-z-]+ ){0,2}?[a-z]+) (?:are|were|is|was|got|have been|had been) (?:then |later |also )?(?:' + _被失 + '|poured(?= (?:into|out)))(?: (?:in|on|at|during|into|to|from|for|by) (?:the |a |an |another )?[a-z ]+?)?\\s*[.!]?$', s)
    if not m:
        return False
    物 = 讀.物名(m['o'])
    if m['o'] in ('amount', 'total', 'stock') or not any((o == 物 for _, o in 讀.見)):
        if m['o'] not in ('amount', 'total', 'stock') and len(re.findall('\\b' + re.escape(_幹(m['o'].split()[-1])), 讀.原文 or '', re.I)) < 2:
            return '【漏讀】分數被動事件的物名在題身別處沒出現（不是哪個帳的物）'
        物 = 讀.物最近
    主們 = sorted({a for a, o in 讀.見 if o == 物 and a}) if 物 else []
    if len(主們) != 1:
        return '【漏讀】分數被動事件沒寫是誰的帳，帳主或物定不了'
    f = _分值(m['f'])
    if not 0 <= f <= 1:
        return '【漏讀】分數不在 0～1'
    主 = 主們[0]
    讀.t += 1
    ID = f'S{句}.{len(讀.簿.事實) + 1}'
    讀.簿.事實.append(('取分', ID, 讀.t, 讀.簿.人號(主), '外', 讀.簿.物號(物), _百分式(讀, m['f']) or f))
    讀.簿.行角色[ID] = f'角色=分數被動失 句{句}'
    for x in _數們(s):
        if not m.start('f') <= x[0] < m.end('f'):
            return '【漏讀】分數句裡還有別的數'
        讀.簿.數格[句, x[0]] = {'格': f'取分@t{讀.t}', '值': x[2], '文': x[3], '主': 主, '物': 物, '角色': '分子'}
    讀.物最近 = 物
    return None

def _從容器拿出(讀, s: str) -> str:

    def 換(m):
        return 'from  ' + m.group(1) if any((p == m.group(2).lower() for p, _ in 讀.見)) else m.group(0)
    return re.sub('\\bout of ((?:the|his|her|their|a) ([a-z]+))(?=\\s*[.!]?$)', 換, s)

def _散群(讀, 字: str):
    import 世界事實 as W
    們 = [d for d in W._率狀(讀) if d.get('散') and d.get('知') and (not d.get('主')) and (_幹(str(d.get('單位') or '')) == _幹(字 or ''))]
    return 們[0]['名'] if len(們) == 1 else None

def _部分各(讀, 句: int, s: str, 數):
    import 吸附
    帶 = (吸附._節點們().get('吸附·份量') or {}).get('各動詞') or []
    if not 帶 or len(數) != 2:
        return False
    m = re.match('^(?P<n>\\d+(?:\\.\\d+)?) of (?:(?:the|his|her|their) (?P<x>[a-z]+)|them) (?:' + '|'.join(map(re.escape, 帶)) + ') (?P<k>\\d+(?:\\.\\d+)?) (?P<o>(?:[a-z-]+ )?[a-z]+) (?:each|apiece)\\s*[.!]?$', s, re.I)
    if not m:
        return False
    群 = _幹(m['x']) if m['x'] else 讀.物最近
    物 = 讀.物名(m['o'])
    散 = None if not 群 or any((o == 群 for _, o in 讀.見)) else _散群(讀, 群)
    if not 群 or not 物 or (散 is None and (not any((o == 群 for _, o in 讀.見)))):
        return False
    if 散:
        getattr(讀, '未接', set()).discard(散)
    簿 = 讀.簿
    n, z = (簿.新量名('x'), 簿.新量名('z'))
    簿.量名[n], 簿.量名[z] = (數[0][2], None)
    簿.量角色[z] = {'句': 句, '文': s, '角色': '部分各（N × 每人）', '由': []}
    ID = f'S{句}.{len(簿.事實) + 1}'
    簿.事實.append(('比較', ID, 讀.t, z, n, 簿.物號(物), '倍', 數[1][2]))
    讀.登記(句, 數[0], n, 群, 群, '人數', ID)
    讀.登記(句, 數[1], z, 群, 物, '每人', ID)
    讀.移轉(句, (None, None, z, f"{m['k']} each"), '外', 群, 物, '收到')
    return None
_未成 = re.compile('\\b(?:(?:is|are|was|were) (?:[a-z]+ly |also |still |now )?[a-z]+ing|(?:wants?|wanted|plans?|planned|hopes?|hoped|needs?|needed|tr(?:y|ies|ied)|would like|(?:is|are|was|were) (?:going|trying|planning|hoping|wanting)) to [a-z]+)\\b', re.I)
_有量意 = re.compile('\\b(?:some|rest|remain(?:s|ing|der)?|leftovers?|left|every|all|any|more|another|several|few|many|both|other|half|part|away|out|then|after|if)\\b', re.I)

def _還沒做(讀, s: str) -> str:
    if not _未成.search(s) or _有量意.search(s):
        return s
    詞們 = {_幹(w) for w in re.findall('[a-z]+', s)}
    if 詞們 & {_幹(str(x[1]).split()[-1]) for x in 讀.見 if isinstance(x, tuple) and len(x) > 1 and x[1]}:
        return s
    問 = ((getattr(讀, '句們', None) or [''])[-1] or '').lower()
    if {_幹(w) for w in re.findall('\\ban? (?:[a-z]+ ){0,2}?([a-z]+)\\b', s)} & {_幹(w) for w in re.findall('[a-z]+', re.split('\\b(?:does|do|did|is|are|will|has|have|were|was)\\b', 問)[0])}:
        return s
    return _未成.sub(' ', s)

def _敘(讀: _讀者, 句: int, s: str) -> str | None:
    s = re.sub('^((?:[A-Z][a-z]+|He|She|They|The [a-z]+) (?:has|had|have|owns|owned|got|bought) \\$?\\d+(?:\\.\\d+)? (?:[a-z-]+ )?[a-z]+) to [a-z]+(?: (?:away|out|off|up))?(?=\\s*[.!]?$)', '\\1', s)
    mpur = re.match('^((?:[A-Z][a-z]+|He|She|They|(?:The|A|An) [a-z]+) (?:made|baked|cooked|prepared|bought|picked|got) \\$?\\d+(?:\\.\\d+)? (?:[a-z-]+ )?([a-z]+)) to ([a-z]+)(?: (?:during|for|at|before|in) (?:the )?[a-z]+)?\\s*[.!]?$', s)
    if mpur:
        讀.目的 = getattr(讀, '目的', {}) | {_幹(mpur.group(2)): mpur.group(3)}
        s = mpur.group(1) + '.'
    monly = re.match('^(?:Only |Just )?(\\d+(?:\\.\\d+)?) (?:were|was) (?:actually |then |later )?([a-z]+)\\s*[.!]?$', s)
    if monly and getattr(讀, '目的', None):
        try:
            import 概念詞
            for 物o, v in 讀.目的.items():
                if monly.group(2) in set(概念詞.詞形(v)) | {v + 'ed', v + 'd', v + v[-1] + 'ed'}:
                    主們o = sorted({p for p, o in 讀.見 if o == 物o})
                    if len(主們o) == 1:
                        讀.移轉(句, _數們(s)[0], 主們o[0], '外', 物o, '目的用掉')
                        return None
        except Exception:
            pass
    if 句 == 0:
        s = re.sub('^((?:[A-Z][a-z]+|He|She|They)) (?:put|placed|kept|stored) (\\d+(?:\\.\\d+)? (?:[a-z-]+ )?[a-z]+) (?:in|into|inside) (?:her|his|their) [a-z]+(?=\\s*[.!]?$)', '\\1 has \\2', s)
    製 = (__import__('問句讀法').載().get('材料耗用') or {}).get('製作動詞') or []
    if 製:
        s = re.sub('^(' + _主片 + ' (?:' + '|'.join(map(re.escape, 製)) + ') \\d+(?:\\.\\d+)? (?:[a-z-]+ ){0,2}[a-z]+) into (?:a |an |\\d+ )?[a-z]+(?=\\s*[.!]?$)', '\\1', s)
    s = _從容器拿出(讀, s)
    數 = _數們(s)
    r = _部分各(讀, 句, s, 數)
    if r is not False:
        return r
    r = _容器事件(讀, 句, s, 數)
    if r is not False:
        return r
    r = _平分(讀, 句, s, 數)
    if r is not False:
        return r
    if re.search('\\$?\\d+(?:\\.\\d+)?\\s+(?:(?!and\\b)[a-z-]+\\s+)?(?:per|every|an?)\\s+(?:second|minute|hour|day|week|month|year|mile|kilometer|meter|foot|feet|pound|kilogram|gallon|liter|page|person|student)s?\\b', s, re.I) or re.search('\\$\\d+(?:\\.\\d+)?\\s+(?:per|an?)\\s+[a-z]+', s, re.I) or re.search('\\$?\\d+(?:\\.\\d+)?\\s+(?:(?!and\\b)[a-z-]+\\s+)?(?:per|every)\\s+(?!other\\b)[a-z]+', s, re.I):
        return '【讓位】率片語（N X per 單位）交句讀者卡'
    mc = re.match('^(?:A|An|Each|One|Every) (?:[a-z-]+ )?(?P<c>[a-z]+) (?:holds|contains|can hold|can fit|fits|carries|can carry|has room for|seats|can seat) \\$?\\d+(?:\\.\\d+)? [a-z]+(?: [a-z]+)?\\s*[.!]?$', s)
    if mc and re.search('\\b' + re.escape(mc['c']) + 'e?s\\b', getattr(讀, '原文', '') or ''):
        return '【讓位】每個容器的容量（A crate holds 24 bottles）交句讀者卡'
    m1 = re.match('^(?:If )?(?P<q>\\d+(?:\\.\\d+)?(?:%| percent)?|(?i:' + _分片.replace('(?P<f>', '(?:') + ')) of (?:the|them|these|those)(?: (?P<o>[a-z]+))? (?:are|is|were|was) (?P<a>[a-z]+)(?: (?P<o2>[a-z]+))?\\s*[.!]?$', s)
    if m1 and (not re.fullmatch('\\d+(?:\\.\\d+)?', m1['q'])) and re.fullmatch(_被失 + '|poured', m1['a']):
        m1 = None
    if m1 and re.fullmatch('\\d+(?:\\.\\d+)?', m1['q']) and (not m1['o2']) and ((_不及物式() or ('', '', {}))[2].get(re.search('\\b(?:are|is|were|was) ' + m1['a'] + '\\b', s).group(0), '') == '失' or re.fullmatch(_被失, m1['a'])):
        m1 = None
    if m1 and m1['o2']:
        if m1['o'] and _幹(m1['o2']) == _幹(m1['o']):
            s = s[:m1.start('a')] + m1['a'] + s[m1.end('o2'):]
            m1 = re.match('^(?:If )?(?P<q>\\d+(?:\\.\\d+)?(?:%| percent)?|(?i:' + _分片.replace('(?P<f>', '(?:') + ')) of (?:the|them|these|those)(?: (?P<o>[a-z]+))? (?:are|is|were|was) (?P<a>[a-z]+)\\s*[.!]?$', s)
        else:
            m1 = None
    if m1 and (not re.search('\\b(?:rest|remaining|others|remainder)\\b', s)) and (not any((f[0] in ('取分', '移轉', '取走') for f in 讀.簿.事實))):
        s = s.rstrip('.!') + f" and the rest are not{m1['a']}."
        讀.隱補 = True
    m3 = re.match('^(?P<q>\\d+(?:\\.\\d+)?(?:%| percent)|' + _分片.replace('(?P<f>', '(?:') + ') of the (?P<o>[a-z]+) in (?:a|an|the) (?P<y>[a-z]+) (?:are|is|were|was) (?P<a>[a-z]+)\\s*[.!]?$', s)
    if m3 and (not 讀.見) and (not re.fullmatch(_被失 + '|poured', m3['a'])):
        Y, 頭3 = (m3['y'], _幹(m3['o']))
        x名 = 讀.簿.新量名('x')
        讀.簿.量名[x名] = None
        讀.簿.事實.append(('量', f'S{句}.0', 讀.t, 讀.簿.人號(Y), 讀.簿.物號(頭3), x名))
        讀.簿.量角色[x名] = {'句': 句, '文': '', '角色': '整體未知（分類反推）', '由': []}
        讀.見.add((Y, 頭3))
        讀.物最近 = 頭3
        s = f"{m3['q']} of the {m3['o']} are {m3['a']} and the rest are not{m3['a']}."
        讀.隱補 = True
    m2 = re.match('^(?:In|At|On) (?:a|an|the) (?P<y>[a-z]+), (?P<b>(?P<q>\\d+(?:\\.\\d+)?(?:%| percent)|' + _分片.replace('(?P<f>', '(?:') + ') of the (?P<o>[a-z]+) (?:are|is|were) [a-z]+ and \\d+ (?:are|is|were) [a-z]+)\\s*[.!]?$', s)
    if m2 and (not 讀.見):
        Y, 頭2 = (m2['y'], _幹(m2['o']))
        x名 = 讀.簿.新量名('x')
        讀.簿.量名[x名] = None
        讀.簿.事實.append(('量', f'S{句}.0', 讀.t, 讀.簿.人號(Y), 讀.簿.物號(頭2), x名))
        讀.簿.量角色[x名] = {'句': 句, '文': '', '角色': '整體未知（分類反推）', '由': []}
        讀.見.add((Y, 頭2))
        讀.物最近 = 頭2
        s = m2['b']
        讀.兩類列全 = True
    m0 = re.match('^(?P<q>\\d+(?:\\.\\d+)?(?:%| percent)|' + _分片.replace('(?P<f>', '(?:') + ') of the (?P<o>[a-z]+) (?:are|is|were) [a-z]+,? and the (?:rest|remainder|others) (?:are|were) [a-z]+\\s*[.!]?$', s)
    if m0 and 句 == 0 and (not 讀.見):
        頭0 = _幹(m0['o'])
        x名 = 讀.簿.新量名('x')
        讀.簿.量名[x名] = None
        讀.簿.事實.append(('量', f'S{句}.0', 讀.t, 讀.簿.人號('group'), 讀.簿.物號(頭0), x名))
        讀.簿.量角色[x名] = {'句': 句, '文': '', '角色': '整體未知（分類反推）', '由': []}
        讀.見.add(('group', 頭0))
        讀.物最近 = 頭0
    mR = re.match('^(?P<s>[A-Z][a-z]+) (?:got|answered|had) (?P<q>\\d+(?:\\.\\d+)?(?:%| percent)|' + _分片.replace('(?P<f>', '(?:') + ') of (?:the|her|his|their) (?P<o>[a-z]+) (?:right|correct|correctly)\\s*[.!]?$', s)
    if mR and len(數) == 1 and (not any((o == _幹(mR['o']) for p, o in 讀.見 if p == mR['s']))):
        主, 頭 = (mR['s'], _幹(mR['o']))
        x名 = 讀.簿.新量名('x')
        讀.簿.量名[x名] = None
        人 = 讀.簿.人號(主)
        讀.簿.事實.append(('量', f'S{句}.0', 讀.t, 人, 讀.簿.物號(頭), x名))
        讀.簿.量角色[x名] = {'句': 句, '文': '', '角色': '整體未知（對錯反推）', '由': []}
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('比較', ID, 讀.t, f"{人}.{讀.簿.物號(f'right {頭}')}", f'{人}.{讀.簿.物號(頭)}', 讀.簿.物號(頭), '倍', _分值(mR['q'].lower())))
        讀.簿.行角色[ID] = f'角色=分類比例 句{句}'
        讀.簿.數格[句, 數[0][0]] = {'格': f'比較@t{讀.t}', '值': 數[0][2], '文': 數[0][3], '主': 主, '物': f'right {頭}', '角色': '分子'}
        讀.見.update({(主, 頭), (主, f'right {頭}')})
        讀.物最近, 讀.對錯待 = (頭, (主, 頭))
        return None
    mW = re.match('^(?P<s>[A-Z][a-z]+) (?:got|answered|had|missed) (?P<n>\\d+)(?: (?P<o>[a-z]+))? (?:wrong|incorrect|incorrectly)\\s*[.!]?$', s)
    if mW and len(數) == 1 and getattr(讀, '對錯待', None) and (讀.對錯待[0] == mW['s']) and (not mW['o'] or _幹(mW['o']) == 讀.對錯待[1]):
        主, 頭 = 讀.對錯待
        讀.對錯待 = None
        讀.量(句, 數[0], 主, f'wrong {頭}', '持有', t=讀.t)
        人 = 讀.簿.人號(主)
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('加總', ID, 讀.t, f'{人}.{讀.簿.物號(頭)}', [f"{人}.{讀.簿.物號(f'right {頭}')}", f"{人}.{讀.簿.物號(f'wrong {頭}')}"]))
        讀.簿.行角色[ID] = f'角色=對錯加總 句{句}'
        讀.子類.setdefault(頭, set()).update({'right', 'wrong'})
        讀.分類主 = getattr(讀, '分類主', {}) | {頭: 主}
        讀.物最近 = 頭
        return None
    m = re.match('^Of (?:these|them|those|the (?:[a-z]+ )?[a-z]+),\\s+(?P<b>.+?)\\s*[.!]?$', s) or re.match('^(?:If )?(?P<b>(?:\\d|(?i:' + _分片.replace('(?P<f>', '(?:') + ') of ).+?\\bthe (?:rest|remaining ones|others|remainder|(?<!of the )(?:remaining|other) [a-z]+(?= (?:are|were|have|has)\\b))\\b.+?)\\s*[.!]?$', s)
    if not m and getattr(讀, '兩類列全', False):
        m = re.match('^(?P<b>.+?)\\s*[.!]?$', s)
    _否段 = "(?P<n>\\d+) (?:(?:do|does|did|are|were) not|don't|doesn't|didn't|aren't|weren't)(?: [a-z]+)?"
    if m and (re.search('\\bthe (?:rest|remaining ones|others|remainder|(?<!of the )(?:remaining|other) [a-z]+(?= (?:are|were|have|has)\\b))\\b', m['b']) or getattr(讀, '兩類列全', False) or re.search('(?:,\\s+|\\s+and\\s+)' + _否段 + '$', m['b'])):
        讀.兩類列全 = False
        段 = [p for p in re.split(',\\s+(?:and\\s+)?|\\s+and\\s+', m['b']) if p]
        頭, 類們, 餘 = (None, [], None)
        數序 = list(數)
        for p in 段:
            mp = re.match('^(?:if )?(?P<q>\\d+(?:\\.\\d+)?(?:%| percent)?|' + _分片.replace('(?P<f>', '(?:') + ') (?:of (?:the|them|these|those)(?: (?P<o>[a-z]+))? |(?P<o2>(?!are\\b|is\\b|were\\b|was\\b|have\\b|has\\b|of\\b|percent\\b)[a-z]+) )?(?:are|is|were|was|(?P<h>have|has)) (?(h)(?:an? )?)(?P<a>[a-z]+)(?: [a-z]+)?(?(h)(?: [a-z]+)?)$', p, re.I)
            mn = re.match('^' + _否段 + '$', p)
            if mn and 類們 and (類們[-1][2] is not None) and (餘 is None) and (p is 段[-1]):
                x = 數序.pop(0) if 數序 else None
                if x is None or x[2] != F(mn['n']):
                    return '【漏讀】分類句的數對不上'
                類們.append(('not' + 類們[-1][0], x, None))
                continue
            mr = re.match('^(?:while |but |whereas )?(?:all )?the (?:rest|remaining ones|others|remainder|remaining (?P<ro>[a-z]+)|other (?P<ro2>[a-z]+)) (?:are|were|have|has) (?P<a>[a-z]+)(?: [a-z]+)?$', p)
            if mp:
                if mp['o']:
                    頭 = _幹(mp['o'])
                if mp['o2']:
                    if 頭 and 頭 != _幹(mp['o2']):
                        return '【漏讀】分類句各段的群名不一致'
                    頭 = _幹(mp['o2'])
                q = mp['q'].lower()
                有數 = bool(re.match('\\d', q))
                if not 有數 and 數序 and (str(數序[0][3]).lower() == re.split('[ -]', q)[0]):
                    y = 數序.pop(0)
                    讀.簿.數格[句, y[0]] = {'格': f'比較@t{讀.t}', '值': y[2], '文': y[3], '主': '', '物': _幹(mp['a'].lower()), '角色': '分子'}
                x = 數序.pop(0) if 有數 and 數序 else None
                if 有數 and (x is None or x[2] != F(re.match('[\\d.]+', q).group(0))):
                    return '【漏讀】分類句的數對不上'
                分 = None if re.fullmatch('\\d+(?:\\.\\d+)?', q) else _分值(q)
                類們.append((_幹(mp['a'].lower()), x, 分))
            elif mr and 餘 is None:
                ro = mr['ro'] or mr['ro2']
                if ro and ro != 'ones':
                    if 頭 and 頭 != _幹(ro):
                        return '【漏讀】分類句其餘一段的群名跟前段不一致'
                    頭 = _幹(ro)
                餘 = _幹(mr['a'].lower())
            else:
                return '【漏讀】分類句有一段讀不出'
        if not 頭 and (not re.match('^Of the ', s)) and (len({o for _, o in 讀.見 if ' ' not in o and o != 'dollar'}) > 1):
            return '【關係讀錯】分類句 of them 前面有兩群以上，指哪一群不明'
        頭 = 頭 or 讀.物最近
        mOf = re.match('^Of the ([a-z]+)(?: [a-z]+)?,', s)
        if mOf and (not any((o == 頭 for _, o in 讀.見))):
            子 = sorted({o for _, o in 讀.見 if o.startswith(_幹(mOf.group(1)) + ' ')})
            if len(子) == 1:
                頭 = 子[0]
        elif mOf and _幹(mOf.group(1)) != 頭:
            子 = sorted({o for _, o in 讀.見 if o == f'{_幹(mOf.group(1))} {頭}'})
            if len(子) == 1:
                頭 = 子[0]
        主們 = sorted({p for p, o in 讀.見 if o == 頭})
        兩全 = 餘 is None and len(類們) == 2 and (len(段) == 2) and (sum((1 for _, _, 分 in 類們 if 分 is not None)) == 1)
        if not 頭 or len(主們) != 1 or (not 類們) or (餘 is None and (not 兩全)) or 數序 or (len({a for a, _, _ in 類們} | ({餘} if 餘 else set())) != len(類們) + (1 if 餘 else 0)):
            return '【漏讀】分類句的帳主／物定不了'
        主 = 主們[0]
        讀.子類.setdefault(頭, set()).update([a for a, _, _ in 類們] + ([餘] if 餘 else []))
        if getattr(讀, '隱補', False):
            讀.隱補頭, 讀.隱補 = (getattr(讀, '隱補頭', set()) | {頭}, False)
        讀.分類主 = getattr(讀, '分類主', {}) | {頭: 主}
        人 = 讀.簿.人號(主)
        for a, x, 分 in 類們:
            if 分 is None:
                讀.量(句, x, 主, f'{a} {頭}', '持有', t=讀.t)
            else:
                ID = f'S{句}.{len(讀.簿.事實) + 1}'
                讀.簿.事實.append(('比較', ID, 讀.t, f"{人}.{讀.簿.物號(f'{a} {頭}')}", f'{人}.{讀.簿.物號(頭)}', 讀.簿.物號(頭), '倍', 分))
                讀.簿.行角色[ID] = f'角色=分類比例 句{句}'
                if x is not None:
                    讀.簿.數格[句, x[0]] = {'格': f'比較@t{讀.t}', '值': x[2], '文': x[3], '主': 主, '物': f'{a} {頭}', '角色': '分子'}
                讀.見.add((主, f'{a} {頭}'))
        if 餘:
            讀.見.add((主, f'{餘} {頭}'))
        物號 = 讀.簿.物號(頭)
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('加總', ID, 讀.t, f'{人}.{物號}', [f"{人}.{讀.簿.物號(f'{a} {頭}')}" for a in [c[0] for c in 類們] + ([餘] if 餘 else [])]))
        讀.簿.行角色[ID] = f'角色=分類加總 句{句}'
        讀.物最近 = 頭
        return None
    m = re.match('^There (?:are|were) (?P<n>\\d+) (?P<o>[a-z]+)\\s*[.!]?$', s)
    if m and len(數) == 1 and re.search('\\bthe (?:first|second|third|other) ' + re.escape(_幹(m['o'])) + '\\b', 讀.原文 or '', re.I):
        讀.簿.數格[句, 數[0][0]] = {'格': '場景', '值': 數[0][2], '文': 數[0][3], '主': '', '物': _幹(m['o']), '角色': '場景件數'}
        return None
    m = re.match('^(?:Then |Finally |In the end,? )?(?P<n>\\d+(?:\\.\\d+)?) (?P<o>(?:[a-z-]+ ){0,2}?[a-z]+) (?:(?:were|was|are|is) (?:still )?left(?: over)?|remained|remain|remains)(?: (?:on|in|at|inside) (?:the|a|an) [a-z]+)?\\s*[.!]?$', s)
    if m and len(數) == 1 and (讀.t > 0):
        物 = 讀.物名(m['o'])
        主們 = sorted({p for p, o in 讀.見 if o == 物})
        if len(主們) != 1:
            return '【漏讀】剩下的量沒寫是誰的，這個物的帳主不唯一'
        讀.量(句, 數[0], 主們[0], 物, '末量', t=讀.t)
        return None
    r = _不及物句(讀, 句, s, 數)
    if r is not False:
        return r
    段們 = _被動段們(讀, s)
    樣被 = _樣被
    if 數 and 段們 and all((re.match(樣被, p) for p in 段們)):
        前物 = None
        for p in 段們:
            mp = re.match(樣被, p)
            o = mp['o']
            if o == 'more' or re.fullmatch('of (?:them|those|these)', o):
                物們 = {x for _, x in 讀.見}
                o = 前物 or (getattr(讀, '物最近', None) if len(物們) == 1 else None)
                if not o:
                    return '【漏讀】被動事件的物指不出'
            elif o.startswith(('of those ', 'of these ', 'of the ')):
                o = o.split(' ', 2)[2]
            elif o.startswith('more '):
                o = o[5:]
            物 = 讀.物名(o)
            前物 = 物
            主們 = sorted({a for a, o in 讀.見 if o == 物 and a})
            if len(主們) != 1:
                return '【漏讀】被動事件沒寫是誰的帳，題身這個物的帳主不唯一'
            x = next((y for y in 數 if y[2] == F(mp['n'])), None)
            if x is None:
                return '【漏讀】被動事件的數對不上'
            數 = [y for y in 數 if y is not x]
            import 字組
            if mp['g'] and re.fullmatch(字組.選('方向兩讀被動'), mp['g']) and re.search('(?i)\\b(?:left|remain(?:s|ing)?)\\b', (getattr(讀, '句們', None) or [''])[-1]):
                return '【漏讀】被動 donated 沒寫給誰、又問剩下：捐進來／捐出去兩讀'
            if mp['g']:
                讀.移轉(句, x, '外', 主們[0], 物, '收到')
            else:
                讀.移轉(句, x, 主們[0], '外', 物, '給出')
        return None
    r = _分數被動失(讀, 句, s)
    if r is not False:
        return r
    s原 = s
    m雙 = _分送雙.fullmatch(s)
    m送 = _分送.fullmatch(f"{m雙['h']}{m雙['x']} to {m雙['b']}{m雙['e']}" if m雙 else s)
    if m送:
        收方再給 = re.search('\\b' + m送['b'] + ' (?:then |also )?(?:gives?|gave)\\b', 讀.原文)
        主號 = 讀.簿.人.get(讀.主(m送['s']))
        已收分送 = any((x[0] == '移轉' and x[4] == 主號 and (讀.簿.量角色.get(x[6], {}).get('角色') == '分送') for x in 讀.簿.事實))
        收有帳 = (lambda 收: bool(收) and bool(_持物們(讀, 收)))(讀.主(m送['b'], 受=True))
        if 收方再給 or 已收分送 or 收有帳 or m送['r'] or (m送['w'] or '').startswith('what '):
            if m送['w'] in ('them', 'it') and any((x[0] == '移轉' and 主號 in x[3:5] for x in 讀.簿.事實)):
                return '【漏讀】轉送代詞的基量可能已改變'
            return _分送入帳(讀, 句, m送, _數們(m送.string) if m雙 else 數)
    r = _分給收方另有帳(讀, s)
    if r:
        return r
    s分 = _分歸主(讀, s)
    if s分 is None:
        return '【漏讀】分數取走沒寫帳主，帳主或物定不了'
    if s分 != s:
        s, 數 = (s分, _數們(s分))
    m = _分句.match(s)
    if m:
        v = m['v'].lower()
        向 = _方向().get(v) or _方向().get(v.split()[0])
        if 向 != '失':
            return f'【漏讀】分數句的動詞不是失類（{v}）'
        主 = 讀.主(m['s'])
        物 = 'dollar' if (m['o'] or '') == 'money' else _幹(m['o']) if m['o'] and m['o'] not in ('remaining', 'stuff', 'rest', 'remainder', 'leftovers') else 讀.物最近
        if not 主 or not 物:
            return '【漏讀】分數句的主體／物讀不出'
        f = _分值(m['f'])
        if not 0 < f <= 1:
            return '【漏讀】分數不在 0～1'
        f = _分原換算(讀, 主, 物, f, s原, 百=bool(_百分式(讀, m['f'])))
        if isinstance(f, str):
            return f
        候 = f if isinstance(f, tuple) else None
        if 候:
            f = 候[1]
        if (主, 物) not in 讀.見:
            前文 = ' '.join((getattr(讀, '句們', None) or [])[:句])
            if 物 == 'time' and re.search('(?i)\\b(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?)\\b', 前文):
                return '【漏讀】the time 指前面說的那段時間，還接不回去'
            讀.見.add((主, 物))
            名 = 讀.簿.新量名('x')
            讀.簿.量名[名] = None
            讀.簿.事實.append(('量', f'S{句}.0', 0, 讀.簿.人號(主), 讀.簿.物號(物), 名))
            讀.簿.量角色[名] = {'句': 句, '文': '', '角色': '起始', '由': [], '預設候選': True}
        讀.t += 1
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('取分', ID, 讀.t, 讀.簿.人號(主), '外', 讀.簿.物號(物), _百分式(讀, m['f']) or f))
        for x in 數:
            if not m.start('f') <= x[0] < m.end('f'):
                return '【漏讀】分數句裡還有別的數'
            讀.簿.數格[句, x[0]] = {'格': f'取分@t{讀.t}', '值': x[2], '文': x[3], '主': 主, '物': 物, '角色': '分子'}
        讀.簿.行角色[ID] = f'''角色=取分 句{句} "{m['f']}"'''
        讀.物最近 = 物
        if 候:
            _分原兩組(讀, 候)
        return None
    m = re.match('^(?P<a>' + _比主 + ')\\s+' + _比動 + '\\s+(?:(?P<k>twice|three times|four times|half|\\d+ times) as many|the same number)\\s+of each (?:kind|type|color|colour|sort)\\s*[.!]?$', s)
    if m and all((re.match('\\s*times\\b', s[x[1]:]) for x in 數)):
        A = 讀.主(m['a'])
        他 = sorted({p for p, o in 讀.見 if p != A and ' ' in o and (o.split()[0] in 讀.子類.get(o.split(' ', 1)[1], ()))})
        if len(他) != 1:
            return '【漏讀】of each kind 的比較對象不唯一'
        B = 他[0]
        k = F(1) if not m['k'] else _倍值.get(m['k'].lower()) or F(m['k'].split()[0])
        for o in sorted((o for p, o in 讀.見 if p == B and ' ' in o and (o.split()[0] in 讀.子類.get(o.split(' ', 1)[1], ())))):
            讀.比較(句, (None, None, k, m['k'] or 'same'), A, B, o, '倍', '比較倍')
            讀.見.add((A, o))
        return None
    m = re.match('^(?P<a>' + _比主 + ')\\s+' + _比動 + '\\s+(?:(?P<same>the same (?:number|amount) of)|(?P<k>twice|three times|four times|half|\\d+ times) as many)\\s+(?P<o>(?:[a-z-]+\\s+){0,2}?[a-z]+?)(?:\\s+as\\s+(?P<b>' + _比方 + '))?\\s*(?:does|did|has|have|had|is|owns|do)?\\s*[.!]?$', s)
    if m and (not 數) and (m['same'] or not m['b']):
        A = 讀.主(m['a'])
        物 = 讀.物名(m['o'])
        if m['b']:
            B = 讀.主(m['b'], 受=True)
        else:
            他 = sorted({p for p, o in 讀.見 if o == 物 and p != A})
            if len(他) != 1:
                return '【漏讀】省略比較對象（as …），題身這個物的另一個帳主不唯一'
            B = 他[0]
        k = F(1) if m['same'] else _倍值.get(m['k'].lower()) or F(m['k'].split()[0])
        讀.比較(句, (None, None, k, m['k'] or 'same'), A, B, 物, '倍', '比較倍')
        讀.見.update({(A, 物), (B, 物)})
        讀.物最近 = 物
        return None
    m = re.match('^(?:An?|The) (?P<h>[a-z]+) (?:contains|holds|has|is filled with) (?:only )?(?P<a>[a-z]+) and (?P<b>[a-z]+) (?P<z>[a-z]+)\\s*[.!]?$', s)
    if m and (not 數) and (_幹(m['z']) != m['z']):
        z = _幹(m['z'])
        讀.子類.setdefault(z, set()).update({m['a'], m['b']})
        讀.分割[z] = (m['h'], [m['a'], m['b']])
        讀.物最近 = z
        return None
    m = re.match('^There (?:are|were) (?P<n>\\d+(?:\\.\\d+)?) (?P<o>[a-z]+) (?:altogether|in total|in all)(?: in the [a-z]+)?\\s*[.!]?$', s)
    if m and len(數) == 1 and (_幹(m['o']) in 讀.分割):
        讀.量(句, 數[0], 讀.分割[_幹(m['o'])][0], _幹(m['o']), '持有', t=讀.t)
        return None
    m = re.match('^(?:There (?:are|were) )?(?P<k>twice|half|three times|four times|five times|\\d+ times|thrice) as many (?P<x>[a-z]+) (?P<z>[a-z]+) as (?P<y>[a-z]+)(?: (?P<z2>[a-z]+))?(?: (?:are present|there are))?\\s*[.!]?$', s)
    if m and _幹(m['z']) in 讀.分割 and (m['z2'] is None or _幹(m['z2']) == _幹(m['z'])) and all((re.match('\\s*times\\b', s[x[1]:]) for x in 數)):
        z = _幹(m['z'])
        主, 類 = 讀.分割[z]
        if {m['x'], m['y']} != set(類):
            return '【漏讀】比較的兩類跟題身宣告的分類對不上'
        k = {'twice': F(2), 'half': F(1, 2), 'thrice': F(3)}.get(m['k']) or F({'three': 3, 'four': 4, 'five': 5}.get(m['k'].split()[0]) or m['k'].split()[0])
        人, 號X, 號Y, 號z = (讀.簿.人號(主), 讀.簿.物號(f"{m['x']} {z}"), 讀.簿.物號(f"{m['y']} {z}"), 讀.簿.物號(z))
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('比較', ID, 讀.t, f'{人}.{號X}', f'{人}.{號Y}', 號X, '倍', k))
        讀.簿.行角色[ID] = f'''角色=比較倍 句{句} "{m['k']}"'''
        for x in 數:
            讀.簿.數格[句, x[0]] = {'格': f'比較@t{讀.t}', '值': x[2], '文': x[3], '主': 主, '物': f"{m['x']} {z}", '角色': '比較倍'}
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('加總', ID, 讀.t, f'{人}.{號z}', [f'{人}.{號X}', f'{人}.{號Y}']))
        讀.簿.行角色[ID] = f'角色=分類加總 句{句}'
        讀.見.update({(主, f"{m['x']} {z}"), (主, f"{m['y']} {z}")})
        return None
    mk = re.match('^(?:There (?:are|were) |(?:He|She|They|It|The [a-z]+|[A-Z][a-z]+) (?:has|have|had|owns|keeps|kept|raises) )?(?P<k>twice|half|three times|four times|five times|\\d+ times|thrice) as many (?P<x>[a-z]+) as (?:there are )?(?:his |her |their |the )?(?P<y>[a-z]+)(?: (?:are present|there are|do|does))?\\s*[.!]?$', s) or re.match('^The number of (?P<x>[a-z]+) is (?P<k>twice|half|three times|four times|five times|\\d+ times|thrice) the number of (?P<y>[a-z]+)\\s*[.!]?$', s) or re.match('^(?:His|Her|Their|The) (?P<x>[a-z]+) (?:number|are|were) (?P<k>twice|half|three times|four times|five times|\\d+ times|thrice) as many as (?:his|her|their|the) (?P<y>[a-z]+)\\s*[.!]?$', s)
    if mk and (not any((o == _幹(mk['y']) for _, o in 讀.見))) and (re.search('\\bas (?:his|her|their) [a-z]+\\s*[.!]?$', s) or not any((o == _幹(mk['x']) for _, o in 讀.見))):
        mk = None
    if mk:
        X, Y = (_幹(mk['x']), _幹(mk['y']))
        if X == Y:
            return '【漏讀】同頭名詞的子類比較（red balls vs blue balls）這一版不讀'
        主們 = sorted({p for p, o in 讀.見 if o == Y})
        if len(主們) != 1:
            return '【漏讀】比較的基準物沒有唯一帳主'
        主 = 主們[0]
        k = {'twice': F(2), 'half': F(1, 2), 'thrice': F(3)}.get(mk['k'], None) or F(mk['k'].split()[0]) if mk['k'] not in ('three times', 'four times', 'five times') else F({'three': 3, 'four': 4, 'five': 5}[mk['k'].split()[0]])
        人, 號X, 號Y = (讀.簿.人號(主), 讀.簿.物號(X), 讀.簿.物號(Y))
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('比較', ID, 讀.t, f'{人}.{號X}', f'{人}.{號Y}', 號X, '倍', k))
        讀.簿.行角色[ID] = f'''角色=比較倍 句{句} "{mk['k']}"'''
        for x in 數:
            讀.簿.數格[句, x[0]] = {'格': f'比較@t{讀.t}', '值': x[2], '文': x[3], '主': 主, '物': X, '角色': '比較倍'}
        讀.見.add((主, X))
        讀.物最近 = X
        return None
    組樣 = '(?P<n>\\d+) (?P<c>[a-z]+) (?:of|with|containing|holding) (?P<m>\\d+) (?P<x>[a-z]+)(?: each| (?:in|on|inside) each [a-z]+| apiece)?'
    mh = re.match('^(?P<s>' + _主片 + ') (?P<v>has|have|had|owns|owned|[a-z]+ed|bought|made|got|caught|brought|grew|built|won) (?P<b>.+?)\\s*[.!]?$', s)
    if mh and len(數) >= 2:
        組們 = [g for g in re.split(',\\s+(?:and\\s+)?|\\s+and\\s+', mh['b']) if g]
        ms = [re.fullmatch(組樣, g) for g in 組們]
        if len(組們) >= 1 and all(ms) and (len({_幹(m['x']) for m in ms}) == 1) and (len(數) == 2 * len(ms)):
            v = mh['v']
            持 = v in ('has', 'have', 'had', 'owns', 'owned')
            if not 持 and _方向().get(v) != '得':
                return '【漏讀】容器列舉句的動詞不是持有也不是得'
            主, 物 = (讀.主(mh['s']), _幹(ms[0]['x']))
            if not 主:
                return '【漏讀】容器列舉句的主詞讀不出'
            物號, 人 = (讀.簿.物號(物), 讀.簿.人號(主))
            部 = []
            for i, m in enumerate(ms):
                xn, xm = (數[2 * i], 數[2 * i + 1])
                n名, g名 = (讀.簿.新量名('n'), 讀.簿.新量名('g'))
                讀.簿.量名[n名], 讀.簿.量名[g名] = (xn[2], None)
                ID = f'S{句}.{len(讀.簿.事實) + 1}'
                讀.簿.事實.append(('率', ID, 讀.t, g名, n名, 物號, xm[2]))
                讀.簿.數格[句, xn[0]] = {'格': n名, '值': xn[2], '文': xn[3], '主': 主, '物': m['c'], '角色': '容器數'}
                讀.簿.數格[句, xm[0]] = {'格': f'率@t{讀.t}', '值': xm[2], '文': xm[3], '主': 主, '物': 物, '角色': '每容器件數'}
                部.append(g名)
            if len(ms) == 1:
                讀.容器組[主, _幹(ms[0]['c'])] = {'物': 物, '每': 數[1][2], '數': n名}
            if 持 and (主, 物) not in 讀.見:
                ID = f'S{句}.{len(讀.簿.事實) + 1}'
                讀.簿.事實.append(('加總', ID, 讀.t, f'{人}.{物號}', 部))
            else:
                G = 讀.簿.新量名('g')
                讀.簿.量名[G] = None
                ID = f'S{句}.{len(讀.簿.事實) + 1}'
                讀.簿.事實.append(('加總', ID, 讀.t, G, 部))
                if 持:
                    return '【漏讀】容器列舉的持有句出現在帳開了之後'
                if (主, 物) not in 讀.見:
                    x名 = 讀.簿.新量名('x')
                    讀.簿.量名[x名] = None
                    讀.簿.事實.append(('量', f'S{句}.0', 0, 人, 物號, x名))
                    讀.簿.量角色[x名] = {'句': 句, '文': '', '角色': '起始', '由': [], '預設候選': True}
                讀.t += 1
                ID = f'S{句}.{len(讀.簿.事實) + 1}'
                讀.簿.事實.append(('移轉', ID, 讀.t, '外', 人, 物號, G))
            讀.見.add((主, 物))
            讀.物最近 = 物
            return None
    m = re.match('^(?P<s>[A-Z][a-z]+) (?P<v>[a-z]+) (?P<n>\\d+(?:\\.\\d+)?) (?P<o>(?:[a-z]+ )?[a-z]+)\\s*[.!]?$', s)
    if m and len(數) == 1 and (讀.t == 0) and (_方向().get(m['v']) is None) and ((m['s'], 讀.物名(m['o'])) in 讀.見) and any((f[0] == '比較' for f in 讀.簿.事實)) and (not any((f[0] == '量' and f[3] == 讀.簿.人號(m['s']) and (f[4] == 讀.簿.物號(讀.物名(m['o']))) for f in 讀.簿.事實))):
        讀.量(句, 數[0], 讀.主(m['s']), 讀.物名(m['o']), '持有', t=0)
        return None
    m = re.match('^(?P<a>' + _比主 + ') (?P<v>[a-z]+) (?P<n>\\d+(?:\\.\\d+)?) (?P<w>more|less|fewer)(?: [a-z]+)? than (?P<k>twice|thrice|\\d+ times|three times|four times|five times) (?:as many (?P<o>(?:[a-z]+ )?[a-z]+) as (?P<b>' + _比方 + ')|the (?:number of )?(?P<o2>[a-z]+) (?:that )?(?P<b2>[A-Z][a-z]+) [a-z]+)\\s*[.!]?$', s)
    齡 = None if m else _倍差齡.match(s)
    m = m or 齡
    if m and len([x for x in 數 if not re.match('\\s*times\\b', s[x[1]:])]) == 1:
        A, B = (讀.主(m['a']), 讀.主(m['b'] or m['b2'], 受=True))
        物 = '年齡' if 齡 else 讀.物名(m['o'] or m['o2'])
        if 齡:
            讀.年齡 = True
            讀.簿.物註[讀.簿.物號(物)] = '可分'
        if not A or not B or A == B:
            return '【漏讀】倍再加減的兩個主體讀不出'
        k = {'twice': F(2), 'thrice': F(3)}.get(m['k']) or F({'three': 3, 'four': 4, 'five': 5}.get(m['k'].split()[0]) or m['k'].split()[0])
        x = next((y for y in 數 if not re.match('\\s*times\\b', s[y[1]:])))
        g = 讀.簿.新量名('g')
        讀.簿.量名[g] = None
        物號 = 讀.簿.物號(物)
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('比較', ID, 讀.t, g, f'{讀.簿.人號(B)}.{物號}', 物號, '倍', k))
        讀.簿.行角色[ID] = f'''角色=比較倍 句{句} "{m['k']}"'''
        for y in 數:
            if y is not x:
                讀.簿.數格[句, y[0]] = {'格': f'比較@t{讀.t}', '值': y[2], '文': y[3], '主': B, '物': 物, '角色': '比較倍'}
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('比較', ID, 讀.t, f'{讀.簿.人號(A)}.{物號}', g, 物號, '差', x[2] * (-1 if m['w'] in ('less', 'fewer', 'younger') else 1)))
        讀.登記(句, x, f'比較@t{讀.t}', A, 物, '比較差', ID)
        讀.見.update({(A, 物), (B, 物)})
        讀.物最近 = 物
        return None
    m = re.match('^(?P<s>' + _主片 + ') (?:has|have|had|owns|keeps) (?P<n>\\d+(?:\\.\\d+)?) (?P<w>more|less|fewer) than (?P<k>twice|thrice|\\d+ times|three times|four times|five times) as many (?P<x>(?:[a-z]+ )?[a-z]+?)(?: (?:waiting for|in|on) (?:him|her|them|his [a-z]+|her [a-z]+|their [a-z]+))? as (?P<y>(?:[a-z]+ )?[a-z]+)\\s*[.!]?$', s)
    if m and (not re.match('(?:his|her|their|the|him|them)\\b', m['y'])):
        主 = 讀.主(m['s'])
        x = next((y for y in 數 if not re.match('\\s*times\\b', s[y[1]:])), None)
        X, Y = (讀.物名(m['x']), 讀.物名(m['y']))
        if not 主 or x is None or X == Y:
            return '【漏讀】同主倍再加減讀不出'
        k = {'twice': F(2), 'thrice': F(3)}.get(m['k']) or F({'three': 3, 'four': 4, 'five': 5}.get(m['k'].split()[0]) or m['k'].split()[0])
        人, 號X, 號Y = (讀.簿.人號(主), 讀.簿.物號(X), 讀.簿.物號(Y))
        g = 讀.簿.新量名('g')
        讀.簿.量名[g] = None
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('比較', ID, 讀.t, g, f'{人}.{號Y}', 號Y, '倍', k))
        讀.簿.行角色[ID] = f'''角色=比較倍 句{句} "{m['k']}"'''
        for y in 數:
            if y is not x:
                讀.簿.數格[句, y[0]] = {'格': f'比較@t{讀.t}', '值': y[2], '文': y[3], '主': 主, '物': Y, '角色': '比較倍'}
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('比較', ID, 讀.t, f'{人}.{號X}', g, 號X, '差', x[2] * (-1 if m['w'] in ('less', 'fewer') else 1)))
        讀.登記(句, x, f'比較@t{讀.t}', 主, X, '比較差', ID)
        讀.見.update({(主, X), (主, Y)})
        return None
    m = re.match('^(?P<s>' + _主片 + ') (?:has|have|had) (?:a total of )?(?P<n>\\d+(?:\\.\\d+)?) (?P<x>(?:[a-z]+ )?[a-z]+?) and (?P<y>(?:(?!combined|altogether|together)[a-z]+ )?(?!combined|altogether|together)[a-z]+?)(?P<w> combined| altogether| in total| together)?\\s*[.!]?$', s)
    if m and len(數) == 1 and (m['w'] or 'a total of' in s) and ((讀.主(m['s']), 讀.物名(m['x'])) in 讀.見) and ((讀.主(m['s']), 讀.物名(m['y'])) in 讀.見):
        主 = 讀.主(m['s'])
        X, Y = (讀.物名(m['x']), 讀.物名(m['y']))
        名 = 讀.簿.新量名('g')
        讀.簿.量名[名] = 數[0][2]
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('加總', ID, 讀.t, 名, [f'{讀.簿.人號(主)}.{讀.簿.物號(X)}', f'{讀.簿.人號(主)}.{讀.簿.物號(Y)}']))
        讀.登記(句, 數[0], 名, 主, X, '合計', ID)
        return None
    m = re.match('^(?P<s>' + _主片 + ') (?:has|have|had|owns|owned|keeps|kept|collected|bought) (?:(?P<n>\\d+(?:\\.\\d+)?) (?P<w>more|fewer|less)|(?P<k>twice|half|thrice|three times|four times|five times|\\d+ times) as many) (?P<x>(?:[a-z]+ )?[a-z]+?)(?: in (?:his|her|their|the) [a-z]+)? (?:than|as) (?P<y>(?:[a-z]+ )?[a-z]+)\\s*[.!]?$', s)
    if m and (not re.match('(?:his|her|their|the|him|them)\\b', m['y'])) and (m['n'] and len(數) == 1 or (m['k'] and all((re.match('\\s*times\\b', s[x[1]:]) for x in 數)))):
        主 = 讀.主(m['s'])
        xs, ys = (m['x'].split(), m['y'].split())
        if not 主 or ys[-1] in ('does', 'did', 'has'):
            return '【漏讀】同主比較的帳主／物讀不出'
        if len(xs) == 2 and len(ys) == 2 and (_幹(xs[1]) == _幹(ys[1])):
            讀.子類.setdefault(_幹(xs[1]), set()).update({xs[0], ys[0]})
        elif len(xs) == 2 or len(ys) == 2:
            return '【漏讀】同主比較的兩種物說法對不上'
        X, Y = (讀.物名(m['x']), 讀.物名(m['y']))
        if X == Y:
            return '【漏讀】同主比較兩邊是同一種物'
        人, 號X, 號Y = (讀.簿.人號(主), 讀.簿.物號(X), 讀.簿.物號(Y))
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        if m['n']:
            號 = -1 if m['w'] in ('fewer', 'less') else 1
            讀.簿.事實.append(('比較', ID, 讀.t, f'{人}.{號X}', f'{人}.{號Y}', 號X, '差', 號 * 數[0][2]))
            讀.登記(句, 數[0], f'比較@t{讀.t}', 主, X, '比較差', ID)
        else:
            k = {'twice': F(2), 'half': F(1, 2), 'thrice': F(3)}.get(m['k']) or F({'three': 3, 'four': 4, 'five': 5}.get(m['k'].split()[0]) or m['k'].split()[0])
            讀.簿.事實.append(('比較', ID, 讀.t, f'{人}.{號X}', f'{人}.{號Y}', 號X, '倍', k))
            讀.簿.行角色[ID] = f'''角色=比較倍 句{句} "{m['k']}"'''
            for x in 數:
                讀.簿.數格[句, x[0]] = {'格': f'比較@t{讀.t}', '值': x[2], '文': x[3], '主': 主, '物': X, '角色': '比較倍'}
        讀.見.update({(主, X), (主, Y)})
        讀.物最近 = X
        return None
    r = _差省略(讀, 句, s, 數)
    if r is not False:
        return r
    me = re.match('^(?P<s>' + _主片 + ') (?P<v>[a-z]+) (?:(?P<k>twice|half|three times|four times|\\d+ times) as (?:much|many)(?: (?P<x1>[a-z]+(?: [a-z]+)?))? as|(?P<n>\\d+(?:\\.\\d+)?) (?P<w>more|fewer|less)(?: (?P<x2>[a-z]+(?: [a-z]+)?))? than) (?P<b>' + _主片 + ')(?: did)?\\s*[.!]?$', s)
    末 = getattr(讀, '末事件', {})
    if me and _方向().get(me['v']):
        B = 讀.主(me['b'], 排=None) if hasattr(讀, '主') else me['b']
        e = 末.get(B) or 末.get(me['b'])
        x物 = me['x1'] or me['x2']
        xa, ea = ([_幹(w) for w in (x物 or '').split()], [_幹(w) for w in e['物'].split()] if e else [])
        if e and x物 and (not (xa[-len(ea):] == ea or ea[-len(xa):] == xa)):
            e = None
        if e and e['句'] == 句 - 1 and (_方向().get(me['v']) == e['向']):
            物 = e['物']
            S = 讀.主(me['s'])
            m名, g名 = (_事件基量(讀, e), 讀.簿.新量名('g'))
            讀.簿.量名[g名] = None
            ID = f'S{句}.{len(讀.簿.事實) + 1}'
            if me['k']:
                k = _倍值.get(me['k']) or F(int(me['k'].split()[0]))
                讀.簿.事實.append(('比較', ID, 讀.t, g名, m名, 讀.簿.物號(物), '倍', k))
                if len(數) == 1:
                    讀.登記(句, 數[0], '比較倍', S, 物, '比較倍', ID)
            else:
                if len(數) != 1:
                    return '【漏讀】事件差比較句數不是一個'
                號 = -1 if me['w'] in ('fewer', 'less') else 1
                讀.簿.事實.append(('比較', ID, 讀.t, g名, m名, 讀.簿.物號(物), '差', 號 * 數[0][2]))
                讀.登記(句, 數[0], f'比較@t{讀.t}', S, 物, '比較差', ID)
            if e['向'] == '得':
                讀.移轉(句, (None, None, g名, ''), '外', S, 物, '收到')
            else:
                讀.移轉(句, (None, None, g名, ''), S, '外', 物, '給出')
            return None
    mu = re.match('^(?P<s>' + _主片 + ') (?P<v>[a-z]+)(?: away)? (?:some|a few|several)(?: more)? (?P<o>[a-z]+(?: [a-z]+)?)(?: (?:on|for|at|in|during) (?:a|an|the|his|her|their) [a-z]+(?: [a-z]+)?)?\\s*[.!]?$', s)
    後文 = (getattr(讀, '原文', '') or '').split(s[:30])[-1] + ' ' + ' '.join(getattr(讀, '句們', None) or []).split(s[:30])[-1]
    if not 數 and mu and _方向().get(mu['v']) and re.search('\\b(?:[Nn]ow|[Tt]hen|[Ii]n the end)\\b[^.?!]*\\b(?:has|have|had)\\s+\\d', 後文):
        S, 物 = (讀.主(mu['s']), _幹(mu['o'].split()[-1]))
        if S and (S, 物) in 讀.見:
            y = 讀.簿.新量名('y')
            讀.簿.量名[y] = None
            讀.簿.量角色[y] = {'句': 句, '文': mu.group(0), '角色': '事件量未知（末量解）', '由': []}
            if _方向()[mu['v']] == '得':
                讀.移轉(句, (None, None, y, ''), '外', S, 物, '收到')
            else:
                讀.移轉(句, (None, None, y, ''), S, '外', 物, '給出')
            讀.未知事件 = {'量': y, '動': mu['v'], '主': S, '物': 物}
            return None
    if not 數 and (not _比倍.match(s)):
        m = re.match('^(?P<s>[A-Z][a-z]+(?: [A-Z][a-z]+)?|He|She|They)\\s+(?:had|has|have)\\s+(?:some|a few|several|a number of)\\s+(?P<o>[a-z]+)\\s*[.!]?$', s)
        if m:
            主, 物 = (讀.主(m['s']), _幹(m['o']))
            名 = 讀.簿.新量名('x')
            讀.簿.量名[名] = None
            讀.簿.無起始0.add(讀.簿.物號(物))
            讀.簿.事實.append(('量', f'S{句}.0', 0, 讀.簿.人號(主), 讀.簿.物號(物), 名))
            讀.簿.量角色[名] = {'句': 句, '文': m.group(0), '角色': '起始', '由': []}
            讀.見.add((主, 物))
            讀.物最近 = 物
            return None
        for 讀法 in (_倍名比, _倍省略):
            r = 讀法(讀, 句, s)
            if r is not False:
                return r
        首 = re.match('^([A-Z][a-z]+)\\b', s)
        if 首 and 首[1] not in ('The', 'There', 'Then', 'It', 'This', 'That', 'On', 'In', 'At', 'After', 'Before') and (not _時片(s)):
            讀.主(首[1])
        if re.search('\\b(?:twice|half|times|as many|as much|double|triple|more than|fewer than|less than|the same (?:number|amount))\\b', s, re.I):
            return '【漏讀】沒數的比較句（倍數／差）這一版不讀'
        if 句 == 0 and re.match('^[A-Z][a-z]+ and [A-Z][a-z]+ [a-z]+ [a-z]+\\s*[.!]?$', s) and (not re.search('\\b(?:some|more|a few|several|many|much)\\b', s)):
            return None
        r = _全部給(讀, 句, s, [])
        if r is not False:
            return r
        m_uk = re.match('^(?:(?:Later|Then|Afterwards|Next|After),?\\s+)?(?P<施>[A-Z][a-z]+)\\s+(?:gives?|gave|hands?|handed|passes?|passed|transfers?|transferred)\\s+some(?:\\s+of\\s+(?:his|her|their))?\\s+(?P<物>[a-z]+)\\s+to\\s+(?P<受>[A-Z][a-z]+)\\s*[.!,]?$', s.strip())
        if m_uk and m_uk['施'] != m_uk['受']:
            甲, 乙 = (讀.主(m_uk['施']), 讀.主(m_uk['受'], 受=True))
            物根 = _幹(m_uk['物'])
            u = 讀.簿.新量名('u')
            讀.簿.量名[u] = None
            讀.簿.量角色[u] = {'句': 句, '文': s, '角色': '未知內部移轉量', '由': []}
            讀.移轉(句, (None, None, u, f"some {m_uk['物']}"), 甲, 乙, 物根, '給出')
            return None
        餘 = _還沒做(讀, s)
        if (any((_方向().get(w.lower()) for w in re.findall('[A-Za-z]+', 餘))) or _被動事件.search(餘)) and (not 讀.問年):
            return '【漏讀】有得失事件但沒有數（未知量不猜）'
        return None
    m = re.match('^(?:Together,?\\s+)?(?:(?P<a>' + _主片 + ') and (?:his |her )?(?P<b>' + _主片 + ') (?:have|share) a (?:combined|total) age of (?P<n>\\d+)(?: years)?|(?:the )?(?:combined |total )?(?:sum of the )?ages of (?P<a2>' + _主片 + ') and (?:his |her )?(?P<b2>' + _主片 + ') (?:add up to|total|is|are|sum to|equal|come to) (?P<n2>\\d+)(?: years)?)(?: (?:today|now|this year))?\\s*[.!]?$', s, re.I)
    if m and len(數) == 1:
        A, B = (讀.主(m['a'] or m['a2']), 讀.主(m['b'] or m['b2'], 受=True))
        讀.年齡 = True
        名 = 讀.簿.新量名('g')
        讀.簿.量名[名] = 數[0][2]
        號 = 讀.簿.物號('年齡')
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('加總', ID, 讀.t, 名, [f'{讀.簿.人號(A)}.{號}', f'{讀.簿.人號(B)}.{號}']))
        讀.登記(句, 數[0], 名, f'{A}+{B}', '年齡', '合計', ID)
        讀.見.update({(A, '年齡'), (B, '年齡')})
        return None
    m = re.match('^In (?P<n>\\d+) (?:more )?years?,? (?P<s>' + _主片 + ') will be (?P<m>\\d+)(?: years old)?\\s*[.!]?$', s)
    if m and len(數) == 2 and (讀.未來經過 is None):
        主 = 讀.主(m['s'])
        讀.年齡 = True
        號 = 讀.簿.物號('年齡')
        讀.未來經過 = 數[0][2]
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('經過', ID, 1, 數[0][2], 號))
        讀.登記(句, 數[0], '經過@t1', '*', '年齡', '時距', ID)
        讀.簿.事實.append(('量', ID + 'b', 1, 讀.簿.人號(主), 號, 數[1][2]))
        讀.登記(句, 數[1], f'{讀.簿.人號(主)}.{號}@t1', 主, '年齡', '年齡', ID + 'b')
        讀.見.add((主, '年齡'))
        return None
    m = re.match('^(?P<a>' + _主片 + ') was (?P<n>\\d+)(?: years old)? when (?P<b>' + _主片 + ') was (?P<m>\\d+)(?: years old)?\\s*[.!]?$', s)
    if m and len(數) == 2:
        A, B = (讀.主(m['a']), 讀.主(m['b'], 受=True))
        讀.年齡 = True
        讀.量(句, 數[0], A, '年齡', '年齡')
        讀.量(句, 數[1], B, '年齡', '年齡')
        return None
    m = re.match('^(?P<s>' + _主片 + ') was (?P<n>\\d+)(?: years? old)? (?P<m>\\d+) years? ago\\s*[.!]?$', s) or re.match('^(?P<m>\\d+) years? ago,? (?P<s>' + _主片 + ') was (?P<n>\\d+)(?: years? old)?\\s*[.!]?$', s)
    if m and len(數) == 2 and (讀.未來經過 is None) and (讀.過去經過 is None):
        主 = 讀.主(m['s'])
        讀.年齡 = True
        xn, xm = (數[0], 數[1]) if 數[0][0] == m.start('n') else (數[1], 數[0])
        讀.量(句, xn, 主, '年齡', '年齡', t=0)
        讀.過去經過 = xm[2]
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('經過', ID, 1, xm[2], 讀.簿.物號('年齡')))
        讀.登記(句, xm, '經過@t1', '*', '年齡', '時距', ID)
        return None
    m = _齡.match(s)
    if m:
        主 = 讀.主(m['s'])
        讀.年齡 = True
        讀.量(句, 數[0], 主, '年齡', '年齡')
        return None
    m = _合持.match(s)
    if m and (not (m['t'] or m['w'])):
        m = None
    if m and len(數) == 1:
        A, B = (讀.主(m['a']), 讀.主(m['b'], 受=True))
        物 = 讀.物名(m['o'])
        名 = 讀.簿.新量名('g')
        讀.簿.量名[名] = 數[0][2]
        物號 = 讀.簿.物號(物)
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('加總', ID, 讀.t, 名, [f'{讀.簿.人號(A)}.{物號}', f'{讀.簿.人號(B)}.{物號}']))
        讀.登記(句, 數[0], 名, f'{A}+{B}', 物, '合計', ID)
        讀.見.update({(A, 物), (B, 物)})
        讀.物最近 = 物
        return None
    m = _持.match(s)
    if m and _持尾禁.search(s):
        m = None
    if m and re.search('\\bthan\\b', m['o']):
        m = None
    if m and len(數) == 1:
        o = m['o'].split(' of ')[0]
        主, 物 = (讀.主(m['s']), 讀.物名(o))
        if ' of ' in m['o']:
            因 = _記容器(讀, (主, 物), _幹(m['o'].split(' of ')[1].split()[-1]))
            if 因:
                return 因
        if 主 is None:
            return '【漏讀】代名詞沒有指向'
        if (re.search('\\balready\\s+had\\b', s) or re.search('^(?:Before\\s+(?:that|this|then)|Previously|Earlier),?\\s+', s, re.I) or re.search('\\b' + _句尾起 + '\\s*[.!?]?$', s, re.I) or (re.search('\\b' + _起詞, s, re.I) and (not re.search('\\b' + _末詞 + '\\b', s, re.I)))) and 讀.t > 0 and (not any((f[0] == '量' and f[2] == 0 and (f[3] == 讀.簿.人號(主)) and (f[4] == 讀.簿.物號(物)) and (not (isinstance(f[5], str) and (讀.簿.量角色.get(f[5], {}).get('預設候選') or (讀.簿.量角色.get(f[5], {}).get('角色') == '起始' and 讀.簿.量名.get(f[5]) is None)))) for f in 讀.簿.事實))):
            讀.量(句, 數[0], 主, 物, '持有', t=0)
            return None
        if (主, 物) in 讀.見 or 讀.t > 0:
            角色 = '末量' if re.search('\\b' + _末詞 + '\\b', s, re.I) or 讀.t > 0 else '持有'
            讀.量(句, 數[0], 主, 物, 角色, t=讀.t)
        else:
            讀.量(句, 數[0], 主, 物, '持有', t=0)
        return None
    m = _那有.match(s)
    if m and len(數) == 1:
        物 = 讀.物名(re.sub('(?<=[a-z]) [a-z]+ing$', '', m['o']))
        if m['飾'] and len({x.lower() for x in re.findall('\\b(?:the|a|an|his|her|their) ([a-z]+) ' + re.escape(m['s']) + '\\b', getattr(讀, '原文', '') or s, re.I)}) > 1:
            return '【漏讀】同中心詞的地點不只一個（big tank／small tank），帳主取中心詞會混'
        if m['末'] or (讀.t > 0 and (m['s'], 物) in 讀.見):
            讀.量(句, 數[0], m['s'], 物, '末量', t=讀.t)
            return None
        讀.量(句, 數[0], m['s'], 物, '持有')
        return None
    m = _比是.match(s)
    if m and len(數) == 2:
        A, B = (讀.主(m['a']), 讀.主(m['b'], 受=True))
        物 = 讀.物名(m['o'])
        if (A, 物) in 讀.見 or 讀.t > 0:
            return '【不支援】比較句帶的持有量不是起始（這一版不讀）'
        讀.量(句, 數[0], A, 物, '持有', t=0)
        號 = -1 if m['w'] in ('fewer', 'less') else 1
        讀.比較(句, (數[1][0], 數[1][1], 號 * 數[1][2], 數[1][3]), A, B, 物, '差', '比較差')
        讀.見.add((B, 物))
        return None
    if re.search('\\bcosts? \\$?\\d+(?:\\.\\d+)? (?:more|less|dollars (?:more|less)|more dollars|fewer dollars)\\b', 讀.原文 or ''):
        價主 = '^(?:[Aa]n?|[Tt]he|[Oo]ne) (?P<s>(?:[a-z]+ )?[a-z]+) '
        m = re.match(價主 + '(?:costs|cost|is priced at|sells for|is sold for) \\$?(?P<n>\\d+(?:\\.\\d+)?)(?: dollars)?\\s*[.!]?$', s)
        if m and len(數) == 1:
            讀.量(句, 數[0], m['s'], 'dollar', '持有', t=0)
            return None
        m = re.match(價主 + '(?:costs|cost|is priced at) \\$?(?P<n>\\d+(?:\\.\\d+)?) (?:(?P<w>more|less|fewer) dollars|dollars (?P<w2>more|less)|(?P<w3>more|less))(?: than (?:the |a |an )?(?P<b>(?:[a-z]+ )?[a-z]+?)(?: does| is| costs)?)?\\s*[.!]?$', s)
        if m and len(數) == 1:
            if m['b']:
                B = m['b']
            else:
                他 = sorted({p for p, o in 讀.見 if o == 'dollar' and p != m['s']})
                if len(他) != 1:
                    return '【漏讀】價錢比較沒寫跟誰比，對象不唯一'
                B = 他[0]
            if (B, 'dollar') not in 讀.見:
                return '【漏讀】價錢比較的對象題身沒有價錢'
            號 = -1 if (m['w'] or m['w2'] or m['w3']) in ('less', 'fewer') else 1
            讀.比較(句, (數[0][0], 數[0][1], 號 * 數[0][2], 數[0][3]), m['s'], B, 'dollar', '差', '比較差')
            讀.見.add((m['s'], 'dollar'))
            return None
    m = re.match("^(?:The number of (?P<o>[a-z]+)|The (?P<p>population)|(?:The |His |Her |Their |[A-Z][a-z]+'s )(?P<o2>[a-z]+)) (?:increases|increased|rises|rose|grows|grew|goes up|went up) by (?P<n>\\d+(?:\\.\\d+)?)(?:%| percent)\\s*[.!]?$", s)
    if m and len(數) == 1:
        物 = 讀.物最近 if m['p'] else _幹(m['o'] or m['o2'])
        主們 = sorted({p for p, o in 讀.見 if o == 物})
        if not 物 or len(主們) != 1:
            return '【漏讀】百分比增加的帳主／物定不了'
        讀.t += 1
        ID = f'S{句}.{len(讀.簿.事實) + 1}'
        讀.簿.事實.append(('取分', ID, 讀.t, '外', 讀.簿.人號(主們[0]), 讀.簿.物號(物), _百分式(讀, m['n'] + ' percent')))
        讀.簿.數格[句, 數[0][0]] = {'格': f'取分@t{讀.t}', '值': 數[0][2], '文': 數[0][3], '主': 主們[0], '物': 物, '角色': '分子'}
        讀.簿.行角色[ID] = f'''角色=取分 句{句} "{m['n']}%"'''
        return None
    m = re.match('^(?P<a>' + _比主 + ')\\s+' + _比動 + '\\s+(?P<n>\\d+(?:\\.\\d+)?)(?:%| percent)\\s+(?P<w>more|fewer|less)\\s+(?P<o>(?:[a-z-]+\\s+){0,2}?[a-z]+?\\s+)?than\\s+(?P<b>' + _比方 + ')\\s*(?:does|did|has|have|had|is|owns|do)?\\s*[.!]?$', s)
    if m and len(數) == 1:
        A, B = (讀.主(m['a']), 讀.主(m['b'], 受=True))
        物 = 讀.物名(m['o'].strip()) if m['o'] else 讀.物最近 or ''
        if not 物 or not A or (not B):
            return '【漏讀】百分比比較的主體／物讀不出'
        k = 1 + F(m['n']) / 100 * (-1 if m['w'] != 'more' else 1)
        讀.比較(句, (數[0][0], 數[0][1], k, 數[0][3]), A, B, 物, '倍', '比較倍')
        讀.簿.數格[句, 數[0][0]]['角色'] = '比較百分'
        讀.見.update({(A, 物), (B, 物)})
        讀.物最近 = 物
        return None
    m = _比差.match(s)
    if m and len(數) == 1:
        A = 讀.主(m['a'])
        B = 讀.主(m['b'], 受=True, 排=A)
        if not A or not B or A == B:
            return '【漏讀】比較句兩邊的人讀不出'
        物 = '年齡' if 'years' in m['w'] else 讀.物名(m['o'].strip()) if m['o'] else 讀.物最近 or ''
        if not 物:
            return '【漏讀】比較句沒寫物'
        號 = -1 if m['w'] in ('fewer', 'less', 'years younger') else 1
        原t = 讀.t
        if m['adv']:
            讀.t = 0
        讀.比較(句, (數[0][0], 數[0][1], 號 * 數[0][2], 數[0][3]), A, B, 物, '差', '比較差')
        讀.t = 原t
        讀.見.add((A, 物))
        讀.見.add((B, 物))
        return None
    m = _比倍.match(s)
    if m:
        A = 讀.主(m['a'])
        B = 讀.主(m['b'], 受=True, 排=A)
        if not A or not B or A == B:
            return '【漏讀】比較句兩邊的人讀不出'
        k = _倍值.get(m['k'].lower()) or F(m['k'].split()[0])
        物 = '年齡' if m['w'] == 'old' else 讀.物名(m['o'].strip()) if m['o'] else 讀.物最近 or ''
        if not 物:
            return '【漏讀】比較句沒寫物'
        x = 數[0] if 數 else (None, None, k, m['k'])
        讀.比較(句, (x[0], x[1], k, m['k']), A, B, 物, '倍', '比較倍')
        讀.見.add((A, 物))
        讀.見.add((B, 物))
        return None
    if len(數) == 1 and _自變(讀, 句, s, 數[0]):
        return None
    m = _移.match(s)
    if m and len(數) == 1 and (not m['io']) and (not m['p']):
        r外 = _外人動(讀, 句, s, m, 數[0])
        if isinstance(r外, str):
            return r外
        if r外:
            return None
    if len(數) == 1:
        s受 = re.sub('\\s+for (?:his|her|their|its) [a-z]+\\s*([.!]?)$', '\\1', s)
        方 = re.search('\\s+(to|from) the ([a-z]+)\\s*[.!]?$', s受)
        if 方:
            s受 = s受[:方.start()] + '.'
        m受 = _移.match(s受) if s受 != s else None
        r外 = _外人動(讀, 句, s受, m受, 數[0], 方=(方.group(1), 方.group(2)) if 方 else None) if m受 and (not m受['io']) and (not m受['p']) else None
        if isinstance(r外, str):
            return r外
        if r外:
            return None
    if m and len([x for x in 數 if not re.match('\\s*times\\b', s[x[1]:])]) == 1:
        工 = _工作耗用(讀, 句, s, m, [x for x in 數 if not re.match('\\s*times\\b', s[x[1]:])][0])
        if 工 is not None:
            return 工 or None
        v = m['v'].lower()
        向 = _方向().get(v) or _方向().get(v.split()[0])
        從方 = m['y'] if m['p'] == 'from' else m['o'].split(' ', 1)[1] if m['o'] and re.fullmatch('from (?:[A-Z][a-z]+|him|her|them)', m['o']) else None
        框得 = 向 is None and bool(從方) and _從他得(v.split()[0])
        if 框得:
            向 = '得'
        if 向 is None and v.split()[0] in set((__import__('問句讀法').載().get('材料耗用') or {}).get('製作動詞') or []):
            向 = '得'
        if 向 is None:
            return f'【漏讀】動詞方向查不到（{v}）'
        主 = 讀.主(m['s'])
        if 主 is None:
            return '【漏讀】代名詞沒有指向'
        if m['o'] and m['o'].endswith(' back'):
            o0 = m['o'][:-5]
        else:
            o0 = m['o']
        o = o0 if o0 and o0.split()[-1] not in ('more', 'less', 'fewer', 'each', 'apiece', 'extra', 'additional', 'hers', 'his', 'theirs', 'them', 'it', 'mine', 'ours', 'yours', 'back') else None
        if o0 and re.match('of each\\b', o0) and (not set(s.lower().split()) & set((__import__('問句讀法').載().get('多價買全') or {}).get('買動') or [])):
            return '【漏讀】移轉 N of each（每樣各 N）這版不讀'
        if o0 and o0.split()[0] in ('of', 'to', 'from', 'for', 'with'):
            o = None
        物 = 讀.物名(o) if o else 讀.物最近 or ''
        if o and ' of ' in o:
            因 = _記容器(讀, (讀.主(m['s']) if m['s'].lower() not in _代名 else 讀.末名, 物), _幹(o.split(' of ')[1].split()[-1]))
            if 因:
                return 因
        已知物 = {x for _, x in 讀.見}
        if o and 已知物 and (物 not in 已知物) and (' ' not in 物):
            中 = [_幹(w) for w in o.split() if _幹(w) in 已知物]
            if 中:
                物 = 中[-1]
            elif len(o.split()) > 1:
                return f'【漏讀】移轉的物對不上前文的帳（{o}）'
        if not 物:
            return '【漏讀】移轉句沒寫物、前文也沒有'
        if 物 in ('them', 'it'):
            物 = 讀.物最近 or 物
        對方 = 讀.主(m['io'], 受=True, 排=主) if m['io'] else 讀.主(m['y'], 受=True, 排=主) if m['y'] else 讀.主(從方, 受=True, 排=主) if 框得 else '外'
        還對方 = False
        if 對方 == '外' and (not 框得) and re.search('\\bback\\b', s) and (向 in ('得', '失')):
            主號, 物號 = (讀.簿.人號(主), 讀.簿.物號(物))
            號名 = {v_: k_ for k_, v_ in 讀.簿.人.items()}
            前 = next((f for f in reversed(讀.簿.事實) if f[0] == '移轉' and f[5] == 物號 and (f[4] == 主號 and f[3] != '外' if 向 == '失' else f[3] == 主號 and f[4] != '外')), None)
            if 前 is None or 號名.get(前[3] if 向 == '失' else 前[4]) is None:
                return '【漏讀】還回去（back）的對象不明'
            對方 = 號名[前[3] if 向 == '失' else 前[4]]
            還對方 = True
        if 對方 is None or 對方 == 主:
            return '【關係讀錯】移轉的對方指回主詞自己（受詞代名詞）'
        主有帳 = (主, 物) in 讀.見
        if 向 == '得' and 主有帳 and (對方 == '外') and (_材料耗用(v.split()[0], 物) or _材料耗用(v.split()[0], 讀.容器.get((主, 物)) or '')):
            向 = '失'
        if (主, 物) not in 讀.見 and (讀.t == 0 or (' ' in 物 and (not any((o == 物 for _, o in 讀.見))))) and (not (對方 != '外' and (對方, 物) in 讀.見)):
            讀.見.add((主, 物))
            名 = 讀.簿.新量名('x')
            讀.簿.量名[名] = None
            讀.簿.無起始0.add(讀.簿.物號(物))
            讀.簿.事實.append(('量', f'S{句}.0', 0, 讀.簿.人號(主), 讀.簿.物號(物), 名))
            讀.簿.量角色[名] = {'句': 句, '文': '', '角色': '起始', '由': [], '預設候選': True}
        if 向 == '得' and m['p'] == 'to' and m['y'] and (not 框得) and (對方 != '外'):
            if 主有帳:
                讀.移轉(句, 數[0], 主, 對方, 物, '給出')
            else:
                讀.移轉(句, 數[0], '外', 對方, 物, '收到')
        elif 向 == '得' and m['io'] and (not 框得) and (m['p'] != 'from') and (對方 != '外'):
            自帳動 = set((__import__('問句讀法').載().get('移轉句') or {}).get('受益得自帳動') or [])
            if 主有帳 and (v in 自帳動 or v.split()[0] in 自帳動):
                讀.移轉(句, 數[0], 主, 對方, 物, '收到')
            else:
                讀.移轉(句, 數[0], '外', 對方, 物, '收到')
        elif 向 == '得' and (not 主有帳) and (對方 == '外') and re.search('\\b\\d+(?:\\.\\d+)? more\\b(?! [a-z]+ than\\b)(?! than\\b)', s) and any((p != 主 and o == 物 for p, o in 讀.見)):
            return '【關係讀錯】N more 的主詞沒有這物的帳，加進誰的帳不明'
        elif 向 == '得':
            讀.移轉(句, 數[0], 對方 if m['p'] == 'from' or (m['io'] is None and m['y']) or 框得 or 還對方 else '外', 主, 物, '收到')
        else:
            讀.移轉(句, 數[0], 主, 對方, 物, '給出')
        return None
    r = _全部給(讀, 句, s, 數)
    if r is not False:
        return r
    r = _骨架分配(讀, 句, s, 數)
    if r is not False:
        return r
    return '【漏讀】這句有數，沒有句型對上'
_向表快: dict = {}

def _向表(鍵: str='外人動向') -> dict:
    if 鍵 not in _向表快:
        import 概念詞
        import 問句讀法 as Q
        表 = (Q.載().get('異主詞動帳') or {}).get(鍵) or {}
        out = {}
        for 向 in ('得', '失'):
            for w in 表.get(向) or []:
                for f in [w] + list(概念詞.詞形(w)):
                    out.setdefault(f, 向)
        _向表快[鍵] = out
    return _向表快[鍵]

def _外人向() -> dict:
    return _向表('外人動向')
_自變句 = re.compile('^(?:(?:Later|Then|Next|After that|Finally|Soon|Overnight),?\\s+)?(?:another\\s+)?(?P<n>\\d+)\\s+(?:more\\s+)?(?P<o>[a-z]+)\\s+(?P<v>[a-z]+)(?:\\s+(?:away|out|off))?\\s*[.!]?$')

def _自變(讀, 句, s, x) -> bool:
    m = _自變句.match(s)
    if not m:
        return False
    向 = _向表('自變動向').get(m['v'].lower())
    if not 向 or x[2] != F(m['n']):
        return False
    物 = 讀.物名(m['o'])
    持 = sorted({p for p, o in 讀.見 if o == 物 and p})
    if len(持) != 1:
        return False
    if 向 == '得':
        讀.移轉(句, x, '外', 持[0], 物, '外人送入')
    else:
        讀.移轉(句, x, 持[0], '外', 物, '外人取走')
    讀.物最近 = 物
    return True

def 外人當持有(q: str, 表) -> str:
    名們 = {v.strip() for v in re.findall('(?m)^名 \\S+ = ([^;\\n]+?)\\s*(?:;|$)', str(表)) if v.strip().islower()}
    句們 = _句們(q)
    if len(句們) < 2 or not 名們:
        return ''
    問 = 句們[-1].lower()
    向 = _外人向()
    import 問句讀法 as Q
    集體 = set((Q.載().get('異主詞動帳') or {}).get('集體主詞') or [])
    for s in 句們[:-1]:
        for m in re.finditer('(?i)(?:^|,\\s*|\\b(?:then|later|next|also)\\s+)(?:the\\s+|some\\s+|many\\s+)?([a-z]+)\\s+(?:also\\s+|then\\s+|later\\s+)?([a-z]+)\\s+\\d', s):
            w, v = (m.group(1).lower(), m.group(2).lower())
            if 向.get(v) and w in 名們 and (w not in _代名) and (w.endswith('s') or w in 集體) and (not re.search(f'\\b{re.escape(w)}\\b', 問)):
                return f'外人句（{s.strip()[:50]}）的 {w} 被開成帳，持有者沒動'
    return ''

def _外人動(讀, 句, s, m, x, 方=None) -> bool:
    主文 = m['s']
    v = m['v'].lower()
    向 = _外人向().get(v)
    if re.search('\\b(?:to|from|for|with)\\b', s[m.end('v'):]):
        return None
    if not 向 and (not (_方向().get(v) or _方向().get(v.split()[0]))):
        return None
    詞 = 主文.split()
    前外 = getattr(讀, '外人最近', None)
    if 詞 == [詞[0]] and 詞[0].lower() == 'they' and 前外 and (前外[0] == 句 - 1):
        頭 = 前外[1]
    elif 詞[0].lower() in _代名 or 詞[0].lower() in ('his', 'her', 'their', 'its', 'my', 'our'):
        return None
    elif not (詞[0].lower() in ('the', 'a', 'an') and len(詞) == 2 or (len(詞) == 1 and re.fullmatch('[A-Z][a-z]+[^s]s', 主文))):
        return None
    else:
        頭 = 詞[-1].lower()
    if any(((p or '').lower() == 頭 for p, _ in 讀.見)) or any(((p or '').lower() == 頭 for p in 讀.簿.人)):
        return None
    o = (m['o'] or '').strip()
    if not o or o.split()[-1] in ('more', 'of', 'them', 'it'):
        return None
    物 = 讀.物名(o)
    持 = sorted({p for p, x in 讀.見 if x == 物 and p})
    if len(持) != 1 or 持[0].lower() == 頭:
        return None
    if 詞[0].lower() == 'they' and (re.search('s$', 持[0].lower()) or ' and ' in 持[0]):
        return None
    if not 向:
        問 = (_句們(讀.原文 or '') or [''])[-1].lower()
        if re.search(f'\\b{re.escape(_幹(頭))}', 問):
            return None
        return f'【不支援】異主詞事件（{s.strip()}）：外人 {頭} 做 {v}，從持有者 {持[0]} 看是得是失讀不出（外人動向 表沒有）'
    if 方 and (_幹(方[1]) != _幹(持[0].lower().split()[-1]) or (方[0] == 'to') != (向 == '得')):
        return None
    if 向 == '得':
        讀.移轉(句, x, '外', 持[0], 物, '外人送入')
    else:
        讀.移轉(句, x, 持[0], '外', 物, '外人取走')
    讀.物最近 = 物
    讀.外人最近 = (句, 頭)
    return True
_平分動 = '(?:shares?|shared|divides?|divided|splits?|distributes?|distributed|puts?|packs?|packed|places?|placed|arranges?|arranged|packages?|packaged|bags?|bagged|sorts?|sorted)'
_平分句 = re.compile('^(?:(?P<s>[A-Z][a-z]+|He|She|They|(?:The|A|An) [a-z]+) ' + _平分動 + ' (?P<q>all (?:of )?(?:the |her |his |their |its |these |those )?|the (?:remaining |rest of the )?|(?:her|his|their|its|these|those) )?(?:(?P<n>\\d+(?:\\.\\d+)?) )?(?P<o>[a-z]+)|(?P<q2>The remaining|The rest of the|All the|All of the|The|These|Those) (?P<o2>[a-z]+) (?:are|were|is|was) ' + _平分動 + ') (?:equally |evenly )?(?:among|between|into|in|to|across) (?:the |her |his |their )?(?P<k>\\d+) (?P<y>[a-z]+)(?: (?:equally|evenly))?\\s*[.!]?$')

def _平分後有事(讀, 鍵):
    句 = getattr(讀, '平分句', {}).get(鍵)
    if 句 is None:
        return False
    y = 鍵[0]
    return any((re.search('(?i)\\b(?:each|every|per) ' + re.escape(y), x) for x in _句們(讀.原文 or '')[句 + 1:-1]))

def _平分(讀, 句, s, 數):
    m = _平分句.match(s)
    if not m:
        return False
    物 = _幹(m['o'] or m['o2'])
    k = next((x for x in 數 if x[2] == int(m['k']) and s[x[1]:].lstrip().startswith(m['y'])), None)
    if k is None or k[2] <= 0:
        return False
    if m['n']:
        x = next((x for x in 數 if x is not k and str(x[3]) == m['n']), None)
        主 = 讀.主(m['s']) if m['s'] else None
        if x is None or not 主:
            return False
        讀.量(句, x, 主, 物)
    elif m['s'] and m['s'].lower() in ('he', 'she', 'they') or (m['s'] and (not m['s'].startswith(('The ', 'A ', 'An ')))) or m['q'] or m['q2']:
        主 = 讀.主(m['s']) if m['s'] else None
        持 = sorted({p for p, o in 讀.見 if o == 物})
        if not 持:
            子 = sorted({p for p, o in 讀.見 if o.endswith(' ' + 物)})
            if len(子) != 1 or (主 and 主 != 子[0]):
                return False
            主 = 子[0]
            部 = [f'{讀.簿.人號(主)}.{讀.簿.物號(o)}' for p, o in sorted(讀.見) if p == 主 and o.endswith(' ' + 物)]
            if len(部) < 2:
                return False
            讀.簿.事實.append(('加總', f'S{句}.{len(讀.簿.事實) + 1}', 讀.t, f'{讀.簿.人號(主)}.{讀.簿.物號(物)}', 部))
            讀.見.add((主, 物))
        elif 主 is None and m['s'] and (m['s'].lower() == 'they') and (len(持) >= 2) and re.search('\\btheir\\b', m['q'] or ''):
            G = 讀.簿.新量名('g')
            讀.簿.量名[G] = None
            讀.簿.事實.append(('加總', f'S{句}.{len(讀.簿.事實) + 1}', 讀.t, G, [f'{讀.簿.人號(p)}.{讀.簿.物號(物)}' for p in 持]))
            主 = G
        elif 主 is None or 主 not in 持:
            if len(持) != 1:
                return False
            主 = 持[0]
    else:
        return False
    y = 讀.簿.新量名('y')
    讀.簿.量名[y] = None
    讀.簿.量角色[y] = {'句': 句, '文': s, '角色': f"平分每份（每 {m['y']}）", '由': []}
    if not 讀.簿.可分(物):
        讀.簿.量註[y] = '可數不可分'
    ID = f'S{句}.{len(讀.簿.事實) + 1}'
    帳 = 主 if 主 in 讀.簿.量名 else f'{讀.簿.人號(主)}.{讀.簿.物號(物)}@t{讀.t}'
    讀.簿.事實.append(('比較', ID, 讀.t, 帳, y, 讀.簿.物號(物), '倍', k[2]))
    讀.登記(句, k, f'平分@t{讀.t}', 主, 物, '平分份數', ID)
    讀.平分份 = getattr(讀, '平分份', {}) | {(_幹(m['y']), 物): y}
    讀.平分句 = getattr(讀, '平分句', {}) | {(_幹(m['y']), 物): 句}
    讀.物最近 = 物
    return None

def _全部給(讀, 句, s, 數):
    m = re.match('^(?P<s>[A-Z][a-z]+|He|She|They) (?P<v>gave|gives|give|sold|sells|sent|sends|handed|hands|passed|passes|donated|donates|lent) (?:the rest(?: of (?:the|her|his|their) (?P<o>[a-z]+))?|(?:all )?(?:the|her|his|their) (?P<c>[a-z]+) (?P<o2>[a-z]+)|(?:all (?:of )?)?(?P<poss>her|his|their) (?P<o3>[a-z]+)|all (?:of )?the (?P<o4>[a-z]+)|(?P<them>all of them|them all)) to (?P<b>[A-Z][a-z]+|(?:his|her|their|the) [a-z]+)\\s*[.!]?$', s)
    mg = re.match('^(?P<s>[A-Z][a-z]+|He|She) (?:gets|got|receives|received|takes|took|collects|collected) all (?:of )?(?P<poss>his|her) (?P<o>[a-z]+)\\s*[.!]?$', s)
    if mg and (not 數):
        主 = 讀.主(mg['s'])
        物 = _幹(mg['o'])
        性 = 'm' if mg['poss'] == 'his' else 'f'
        候 = [p for p in 讀.具名人們() if p != 主 and (p, 物) in 讀.見 and (_人性別(p) in (性, None))] if 主 else []
        if len(候) != 1:
            return False
        原 = 候[0]
        y = 讀.簿.新量名('y')
        讀.簿.量名[y] = None
        讀.簿.量角色[y] = {'句': 句, '文': s, '角色': '全部給（得到所有格整帳）', '由': []}
        讀.簿.事實.append(('比較', f'S{句}.{len(讀.簿.事實) + 1}', 讀.t, y, f'{讀.簿.人號(原)}.{讀.簿.物號(物)}@t{讀.t}', 讀.簿.物號(物), '倍', 1))
        讀.移轉(句, (None, None, y, f"all {mg['poss']} {mg['o']}"), 原, 主, 物, '收到')
        return None
    if 數:
        return False
    if not m:
        return _剩全移出(讀, 句, s)
    收 = m['b'] if m['b'][:1].isupper() else re.sub('^(?:his|her|their|the) ', '', m['b'])
    if m['s'] == 'They' and (m['o3'] or m['o4']):
        物 = _幹(m['o3'] or m['o4'])
        群 = sorted((p for p in 讀.具名人們() if p != 收))
        if len(群) < 2 or any(((p, 物) not in 讀.見 for p in 群)):
            return False
        for p in 群:
            y = 讀.簿.新量名('y')
            讀.簿.量名[y] = None
            讀.簿.量角色[y] = {'句': 句, '文': s, '角色': '全部給（They 各自整帳）', '由': []}
            讀.簿.事實.append(('比較', f'S{句}.{len(讀.簿.事實) + 1}', 讀.t, y, f'{讀.簿.人號(p)}.{讀.簿.物號(物)}@t{讀.t}', 讀.簿.物號(物), '倍', 1))
            讀.移轉(句, (None, None, y, f"all their {m['o3'] or m['o4']}"), p, 收, 物, '給出')
        return None
    主 = 讀.主(m['s'])
    if not 主:
        return False
    if m['o3'] or m['o4'] or m['them']:
        物 = _幹(m['o3'] or m['o4']) if not m['them'] else 讀.物最近
        if not 物 or (主, 物) not in 讀.見:
            return False
        基 = f'{讀.簿.人號(主)}.{讀.簿.物號(物)}@t{讀.t}'
    elif m['c']:
        頭 = _幹(m['o2'])
        c = m['c'].lower()
        if c not in (讀.子類.get(頭) or set()) or (主, f'{c} {頭}') not in 讀.見:
            return _剩全移出(讀, 句, s)
        基 = f"{讀.簿.人號(主)}.{讀.簿.物號(f'{c} {頭}')}@t{讀.t}"
        物 = 頭
    else:
        物 = _幹(m['o']) if m['o'] else 讀.物最近
        if not 物 or (主, 物) not in 讀.見:
            return False
        基 = f'{讀.簿.人號(主)}.{讀.簿.物號(物)}@t{讀.t}'
    y = 讀.簿.新量名('y')
    讀.簿.量名[y] = None
    讀.簿.量角色[y] = {'句': 句, '文': s, '角色': '全部給（the rest／子類全部）', '由': []}
    ID = f'S{句}.{len(讀.簿.事實) + 1}'
    讀.簿.事實.append(('比較', ID, 讀.t, y, 基, 讀.簿.物號(物), '倍', 1))
    讀.移轉(句, (None, None, y, 'the rest' if not m['c'] else f"the {m['c']} {m['o2']}"), 主, 收, 物, '給出')
    return None

def _剩全移出(讀, 句, s):
    表 = _剩全表()
    m = re.match(表['句型'].replace('{主}', _主片).replace('{動}', '|'.join((re.escape(w) for w in sorted(表['動詞'], key=len, reverse=True)))), s.strip())
    m被 = None if m else re.match(表['被動'].replace('{被失}', _被失), s.strip())
    if not m and (not m被):
        return False
    if re.search(表['問剩'], (getattr(讀, '句們', None) or [''])[-1]):
        _剩全旗.append(s)
    字 = m['o'] or m['o2'] if m else m被['o'] or m被['o2']
    if m:
        主 = 讀.主(m['s'])
    else:
        持 = {p for p, _ in 讀.見 if p and p not in ('外', '*')}
        主 = next(iter(持)) if len(持) == 1 else None
    if not 主:
        return False
    帳物 = {o for p, o in 讀.見 if p == 主}
    物 = None if not 字 else 'dollar' if 字 == 'money' and 'dollar' in 帳物 else 讀.物名(字)
    if 字 and 物 not in 帳物:
        單 = {_幹(x[1]) for x in re.finditer('\\d+(?:\\.\\d+)? ([a-z]+) of (?:[a-z]+ )?' + re.escape(字) + '\\b', 讀.原文 or '')} & 帳物
        物 = next(iter(單)) if len(單) == 1 else None
    elif not 字:
        物 = 讀.物最近 if 讀.物最近 in 帳物 else None
    if not 物:
        return False
    收 = '外'
    if m and m['b']:
        收 = 讀.主(m['b'], 受=True, 排=主)
        if not 收 or 收 == 主:
            return False
    y = 讀.簿.新量名('y')
    讀.簿.量名[y] = None
    讀.簿.量角色[y] = {'句': 句, '文': s, '角色': '剩下全部移出', '由': []}
    讀.簿.事實.append(('比較', f'S{句}.{len(讀.簿.事實) + 1}', 讀.t, y, f'{讀.簿.人號(主)}.{讀.簿.物號(物)}@t{讀.t}', 讀.簿.物號(物), '倍', 1))
    讀.移轉(句, (None, None, y, 'the rest'), 主, 收, 物, '給出')
    return None
_剩全快 = None

def _剩全表():
    global _剩全快
    if _剩全快 is None:
        _剩全快 = json.loads((_MOD / '英文階梯' / '概念表_分' / '剩全移出.json').read_text(encoding='utf-8'))
    return _剩全快

def _骨架分配(讀, 句, s, 數):
    try:
        import 骨架 as _骨
        g = _骨.骨架(s, getattr(讀, '骨編號', None) if hasattr(讀, '骨編號') else 讀.__dict__.setdefault('骨編號', {}))
    except Exception:
        return False
    if not g or g['方法'].get('分配') != '每元素' or g['動向'] not in ('得', '失'):
        return False
    主, 受們, 對 = (g.get('主體') or {}, [r for r in g.get('受體') or [] if r.get('數') is not None and r.get('數基') == '每元素'], g.get('對象'))
    if len(受們) != 1 or 主.get('標籤') != '人':
        return False
    受 = 受們[0]
    x = next((y for y in 數 if y[2] == 受['數']), None)
    if x is None:
        return False
    T = 讀.骨編號.get('集合表')
    元素名們 = [T.節點[e]['名'] for e in 主.get('元素') or []] if T else []
    m並 = re.match('^(?:Both )?([A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) (?:both |all |each )?[a-z]', s)
    if m並 and len(re.findall('[A-Z][a-z]+', m並.group(1))) != len(元素名們):
        return False
    if not 對 and re.search('\\b(?:to|from) (?!each\\b)[A-Za-z]', s):
        return False
    對方 = 對['名'] if 對 and 對.get('標籤') == '人' and (對.get('數') == 1) else '外'
    物 = 讀.物名(受['名']) if hasattr(讀, '物名') else 受['名']
    if len(元素名們) >= 2:
        for e in 元素名們:
            讀.移轉(句, x, e, 對方, 物, '給出') if g['動向'] == '失' else 讀.移轉(句, x, 對方, e, 物, '收到')
        return None
    n = 主.get('數')
    if not n or 主.get('元素') or n == 1 or re.search('(?i)\\b(?:to|for|among) each\\b', s):
        return False
    nx = next((y for y in 數 if y[2] == n and y is not x), None)
    群 = 主.get('名') or 'group'
    總 = (x[0], x[1], x[2] * n, f'{x[3]}×{n}')
    讀.移轉(句, 總, 群, 對方, 物, '給出') if g['動向'] == '失' else 讀.移轉(句, 總, 對方, 群, 物, '收到')
    if nx is not None:
        讀.簿.數格[句, nx[0]] = {'格': '集合基數', '值': nx[2], '文': nx[3], '主': 群, '物': '人', '角色': '集合基數'}
    return None
_位置詞 = '(?:in|on|inside|at|under|near)'

def _是單位(w: str) -> bool:
    import 單位換算
    return 單位換算.單位(w) is not None

def 問子集未證(本文: str, o: str, 尾: str='', 有帳=()) -> str | None:
    詞 = (o or '').lower().split()
    if not 詞:
        return None
    頭 = _幹(詞[-1])
    import 問句讀法
    量詞 = set(問句讀法.載().get('量詞', []))
    for j, w in enumerate(詞[:-1]):
        if w in _非修飾 or w in ('many', 'much', 'total', 'remaining', 'left', 'of', 'the', 'his', 'her', 'their', 'dollars'):
            continue
        if w in 量詞 and 詞[j + 1] == 'of':
            continue
        if 詞[j + 1] == 'of' and _是單位(w) and (頭 not in 有帳) and (not re.search('(?i)\\b' + re.escape(_幹(w)) + '(?:e?s)? of\\b', 本文)):
            continue
        if not re.search('(?i)\\b' + re.escape(w) + '\\s+(?:[a-z-]+\\s+)?' + re.escape(詞[-1][:max(3, len(頭) - 1)]), 本文):
            return f'【關係讀錯】問的是 {w} {頭}，題身沒說有多少是 {w} 的（不能拿總數答）'
    mp = re.search('(?i)\\b' + _位置詞 + "\\s+(?:his|her|their|its|the|a|an|[A-Z][a-z]+'s)\\s+(?:[a-z-]+\\s+)?([a-z]+)\\b", 尾 or '')
    if mp and re.match('(?i)' + _起詞 + '\\s*\\??\\s*$', (尾 or '')[mp.start():]):
        mp = None
    if mp and (not re.search('(?i)\\b' + re.escape(mp.group(1)[:max(3, len(mp.group(1)) - 1)]), 本文)):
        return f'【關係讀錯】問的是在 {mp.group(1)} 裡的，題身沒提過 {mp.group(1)}（不能拿總數答）'
    return None

def _帳格(讀, 主, 物) -> list[str]:
    簿 = 讀.簿
    子 = 讀.子帳(主, 物)
    全 = bool(子) and {o.split()[0] for o in 子} == set(讀.子類.get(物, ()))
    if (主, 物) in 讀.見:
        if not 子:
            return [f'{簿.人號(主)}.{簿.物號(物)}']
        if not 全:
            return []
        頭格 = f'{簿.人號(主)}.{簿.物號(物)}'
        if 頭格 not in getattr(讀, '子類已接', set()):
            讀.子類已接 = getattr(讀, '子類已接', set()) | {頭格}
            簿.事實.append(('加總', f'Q.{len(簿.事實) + 1}', 讀.t, 頭格, [f'{簿.人號(主)}.{簿.物號(o)}' for o in 子]))
        return [頭格]
    if not 全:
        return []
    return [f'{簿.人號(主)}.{簿.物號(o)}' for o in 子]

def _合計名(讀, 格們: list[str]) -> str:
    if len(格們) == 1:
        return 格們[0]
    名 = 讀.簿.新量名('g')
    讀.簿.量名[名] = None
    讀.簿.事實.append(('加總', f'Q.{len(讀.簿.事實) + 1}', 讀.t, 名, list(格們)))
    讀.簿.量角色[名] = {'句': -1, '文': '子類合計', '角色': '子類合計', '由': []}
    return 名
_不規則過去 = {'catch': 'caught', 'make': 'made', 'find': 'found', 'win': 'won', 'buy': 'bought', 'grow': 'grew', 'draw': 'drew', 'get': 'got', 'take': 'took'}

def _過去式(v: str) -> str:
    if v in _不規則過去:
        return _不規則過去[v]
    if v.endswith('e'):
        return v + 'd'
    if re.search('[^aeiou]y$', v):
        return v[:-1] + 'ied'
    return v + 'ed'

def _問(讀: _讀者, s: str) -> str | None:
    簿 = 讀.簿
    mt = re.fullmatch('How many of those ([a-z]+) does ([A-Z][a-z]+) have left[?]?', s)
    if mt and (mt[2], _幹(mt[1])) in 讀.見:
        人, 物 = (簿.人號(mt[2]), 簿.物號(_幹(mt[1])))
        起 = [行[5] for 行 in 簿.事實 if 行[0] == '量' and 行[3:5] == (人, 物)]
        入 = _收量們(讀, mt[2], _幹(mt[1]))
        出 = [行 for 行 in 簿.事實 if 行[0] == '移轉' and 行[3] == 人 and (行[5] == 物)]
        if len(起) == len(入) == len(出) == 1 and 簿.量角色.get(起[0], {}).get('預設候選') and (簿.量角色.get(入[0], {}).get('角色') == '分送') and (出[0][4] == '外') and (耗 := re.search('\\b' + mt[2] + ' (?:eats?|ate|uses?|used) \\d+ of the ' + mt[1] + ' (she|he|they) received[.!]', 讀.原文)) and _分送指稱相符(mt[2], {耗[1]}):
            s = f'How many {mt[1]} does {mt[2]} have left?'
    mq = re.fullmatch('How many ([a-z]+) (?:does|did) ([A-Z][a-z]+) receive[?]?', s)
    if mq and (mq[2], _幹(mq[1])) in 讀.見 and any((簿.量角色.get(值, {}).get('角色') == '分送' for 值 in _收量們(讀, mq[2], _幹(mq[1])))):
        收量 = _收量們(讀, 讀.主(mq[2]), _幹(mq[1]))
        if len(收量) != 1:
            return '【漏讀】問句的收量不唯一'
        簿.問 = _事件基量(讀, {'值': 收量[0]})
        return None
    s = _總數被動問(讀, s)
    mq = re.match('^How many ([a-z ]+?) are (?:there )?in (?:all )?(?:the |all the )?(\\d+|two|three|four|five|both) ([a-z]+s)(?: together| in all| altogether| in total| combined)?\\?$', s) or re.match('^How many ([a-z ]+?) do (?:the |all the |all )?(\\d+|two|three|four|five|both) ([a-z]+s) (?:hold|have|contain|store)(?: together| in all| altogether| in total| combined)?\\?$', s) or re.match('^What is the total number of ([a-z]+)()()\\?$', s)
    if mq:
        主全 = {p for p, _ in 讀.見 if p}
        N = len(主全) if not mq[2] else int(mq[2]) if mq[2].isdigit() else {'both': 2, 'two': 2, 'three': 3, 'four': 4, 'five': 5}[mq[2]]
        頭 = _幹(mq[3]) if mq[3] else None
        序主 = {p for p in 主全 if len(p.split()) == 2 and (頭 is None or p.split()[1] == 頭) and _序數值(p.split()[0])}
        if len(序主) == N == len(主全) and N >= 2:
            s = f'How many {mq[1]} are there in all?'
    s原 = s
    if ' if ' not in s and (mw := re.match('^What (?:will|would) be (the (?:number|amount) of [a-z].*\\?)$', s.strip())):
        s = 'What is ' + mw.group(1)
    if not getattr(讀, '_問改寫中', False) and re.match('(?i)^(?:what is|find|calculate|determine)\\b', s.strip()):
        快 = _簿快照(讀)
        r = _通用問(讀, s)
        if r is None:
            return r
        _簿還原(讀, 快)
    ue = getattr(讀, '未知事件', None)
    if ue:
        mq = re.match('(?i)^how many (?:more )?(?:(?P<o>[a-z]+(?: [a-z]+)?) )?(?:did|does|do) (?P<s>[a-z]+) (?P<v>[a-z]+)(?: away| up| out)?\\??$', s.strip())
        if mq:
            v原 = mq['v'].lower()
            try:
                import 概念詞
                同動 = v原 == ue['動'] or ue['動'] in set(概念詞.詞形(v原))
            except Exception:
                同動 = v原 == ue['動']
            if 同動 and (not mq['o'] or _幹(mq['o'].split()[-1]) == ue['物']):
                簿.問 = ue['量']
                return None
            return '【關係讀錯】問的事件跟題身那筆未知量事件不同'
        mq = re.match('(?i)^how many (?:more )?(?P<o>[a-z]+(?: [a-z]+)?) (?:were|was|have been|had been) (?P<v>[a-z]+(?: [a-z]+)?)(?: (?:to|into|in|from|by) (?:the |him|her|them)[a-z ]*)?\\??$', s.strip())
        if mq:
            v = mq['v'].lower()
            向 = '得' if re.fullmatch(_被得, v) else '失' if re.fullmatch(_被失, v) else _方向().get(v)
            if 向 and 向 == _方向().get(ue['動']) and (_幹(mq['o'].split()[-1]) == ue['物']):
                簿.問 = ue['量']
                return None
            return '【關係讀錯】被動問的事件跟題身那筆未知量事件不同'
    mp = re.match('(?i)^how many (?P<o>[a-z]+(?: [a-z]+)?) (?:are|were|will be|is|would be) (?:there )?(?:in|on|for) each (?P<y>[a-z]+)\\??$|^how many (?P<o2>[a-z]+(?: [a-z]+)?) (?:does|did|will|would|can) each (?P<y2>[a-z]+) (?:get|receive|have|hold|contain|end up with)\\??$', s.strip())
    if mp and getattr(讀, '平分份', None):
        鍵 = (_幹(mp['y'] or mp['y2']), _幹((mp['o'] or mp['o2']).split()[-1]))
        k = 讀.平分份.get(鍵)
        if k and _平分後有事(讀, 鍵):
            return '【不支援】平分之後每份又有事件（Each student then receives 3 more）這版不接'
        if k:
            簿.問 = k
            return None
    mt = re.match('(?i)^how many (?P<o>[a-z]+) (?:are|were) there(?: (?:in total|altogether|in all|now))?\\??$', s.strip())
    if mt:
        o = _幹(mt['o'])
        持 = sorted({p for p, x in 讀.見 if x == o and p})
        if len(持) >= 2:
            和 = 簿.新量名('s')
            簿.量名[和] = None
            簿.事實.append(('加總', 'S問和', 讀.t, 和, [f'{簿.人號(p)}.{簿.物號(o)}@t{讀.t}' for p in 持]))
            簿.問 = 和
            return None
    工 = getattr(讀, '工作帳', None)
    if 工:
        mw = re.match('(?i)^how many (?:more )?(?P<o>[a-z]+(?: [a-z]+)?) (?:(?:does|do|did|will|would|has|have) (?P<s>[A-Za-z]+(?: (?!still\\b)[a-z]+)?) (?:still )?(?:need to|have to|has to|have left to|has left to|need to finish|still need to) [a-z]+|(?:are|is|were) (?:still )?(?:left|remaining)(?: (?:for (?P<s2>[A-Za-z]+(?: [a-z]+)?) )?to [a-z]+)?(?: (?:in|of) (?:the|his|her|their) [a-z]+)?|(?:remain|remains)(?: (?:in|of) (?:the|his|her|their) [a-z]+)?(?: to be [a-z]+)?)\\??$', s.strip())
        if not mw:
            return '【不支援】工作剩：問句說法沒對上（題身有做工作句）'
        if _幹(mw['o'].split()[-1]) != 工[2]:
            return '【關係讀錯】工作剩：問的物跟做掉的物不同'
        誰 = mw['s'] or mw['s2']
        if 誰 and 讀.主(誰) not in (工[0], 工[1]):
            return '【關係讀錯】工作剩：問句主詞不是做工作的人'
        if not _工作剩問(s, 寬=工[0] != 工[1]):
            return '【不支援】工作剩：問句不是問剩多少'
        簿.問 = f'{簿.人號(工[1])}.{簿.物號(工[2])}'
        return None
    if getattr(讀, '未接', None) and re.search('(?i)\\b(?:left over|leftover|left|remain(?:s|ing)?)\\b', s):
        return '【不支援】有懸空率量的剩餘問句交率問卡'
    import 思考迴圈_方程 as _方
    s = re.sub('\\b([a-z]+(?:-[a-z]+)?)(?=\\?$)', lambda mm: _方._串(_方._值(mm.group(1))) if _方._值(mm.group(1)) is not None else mm.group(1), s)
    if 讀.年齡:
        年人 = sorted({p for p, o in 讀.見 if o == '年齡'})

        def _年指(w):
            w0 = re.sub('^(?:the|his|her|their)\\s+(?:own\\s+)?', '', w.strip(), flags=re.I)
            if w0.lower() in ('he', 'she', 'him', 'her', 'age', 'own age') or re.fullmatch('(?:he|she|his|her)(?: own)? age', w.strip(), re.I):
                return None
            for p in 年人:
                if w0 == p or w0 in p.split() or any((x.lower() == w0.lower() for x in p.split())):
                    return p
            if w0[:1].isupper():
                return '〔缺〕'
            頭 = w0.split()[-1]
            for p in 年人:
                if re.search('\\b' + re.escape(頭) + 's?\\b(?:\\s+[a-z-]+){0,2}\\s+' + re.escape(p.split()[-1]) + '\\b', 讀.原文 or ''):
                    return p
            值 = {f[3]: f[5] for f in 簿.事實 if f[0] == '量' and f[4] == 簿.物號('年齡') and (not isinstance(f[5], str))}
            人值 = {p: 值.get(簿.人號(p)) for p in 年人}
            if len(年人) == 2 and all((v is not None for v in 人值.values())) and (len(set(人值.values())) == 2):
                if re.search('\\b(?:young|younger|little|youngest)\\b', w0):
                    return min(年人, key=lambda p: 人值[p])
                if re.search('\\b(?:old|older|elder|oldest)\\b', w0):
                    return max(年人, key=lambda p: 人值[p])
            return '〔缺〕'
        _人樣 = '(?:[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|him|her|(?:the|his|her) (?:own )?[a-z]+(?: [a-z]+)??)'
        mg = re.match('^(?:In )?[Hh]ow many years (?P<d>ago|from (?:now|today)|must pass until|will it take until|until|later)? ?(?:(?:was|were|had|did|will|would|is) )?(?P<a>' + _人樣 + ")(?:'s(?: own)? age| own age| age)? (?:have been |had been |been |be equal to |be |become |becomes |will be |equal |equals |is |was )?(?:exactly |just )?(?P<k>twice|half|triple|three times|four times|five times|\\d+ times) (?:as old as (?P<b>" + _人樣 + ')|(?P<b2>' + _人樣 + ")'s age)\\?$", s)
        if mg and len(年人) == 2:
            A, B = (_年指(mg['a']), _年指(mg['b'] or mg['b2']))
            if A and (not B):
                B = next((p for p in 年人 if p != A))
            elif B and (not A):
                A = next((p for p in 年人 if p != B))
            if A and B and (A != B) and ('〔缺〕' not in (A, B)):
                k = {'triple': 'three times'}.get(mg['k'], mg['k'])
                A, B = (x if x[:1].isupper() else 'the ' + x for x in (A, B))
                s = f'How many years ago was {A} {k} as old as {B}?' if mg['d'] == 'ago' else f'In how many years will {A} be {k} as old as {B}?'
        mg = re.match('^How many years (?P<d>ago|from (?:now|today))? ?(?:did|had|will|would) (?:the sum of )?(?:their|the) (?:2 |two |combined |total )?ages? (?:add up to|stood at|stand at|total|be|equal|reach|have stood at) (?P<n>\\d+)\\?$', s)
        if mg:
            s = f"How many years ago did their combined ages total {mg['n']}?" if mg['d'] == 'ago' else f"In how many years will their combined ages total {mg['n']}?"
    s = re.sub('\\s+(?:at the end of the (?:day|week|game|trip)|by the end)\\?$', ' now?', s)
    s = re.sub('^How many ([a-z ]+?) did ([A-Z][a-z]+|he|she) end up with\\?$', 'How many \\1 does \\2 have now?', s)
    s = re.sub('\\s+\\?$', '?', s)
    s = re.sub('^How many ([a-z ]+?) (?:were|are|was|is) (?:left )?over(?: from (?:the )?[a-z]+)?\\?$', 'How many \\1 are left?', s)
    s = re.sub('^How many ([a-z ]+?) (?:are|is|were) (?:with|in|on) ([A-Z][a-z]+)(?: right now| now| at the moment)?\\?$', 'How many \\1 does \\2 have now?', s)
    mh = re.match('^How many ([a-z ]+?) (?:are|is|were) (?:on|in) (her|his) [a-z]+(?: right now| now)?\\?$', s)
    if mh and 讀.末名:
        s = f'How many {mh.group(1)} does {讀.末名} have now?'
    s = re.sub('^How many ([a-z ]+?) (?:remain|remained|are left|were left|are still) (?:in|on|inside) the (?:first |original )?([a-z]+)(?: now)?\\?$', 'How many \\1 are in the \\2 now?', s)
    if getattr(讀, '分類主', None):
        mb = re.match('^How many (?P<b>[a-z]+)(?: are not (?P<n>[a-z]+))?(?: (?:does|do) (?:the |a )?[a-z]+ have| (?:are|is|were|work|live) (?:there|(?:at|in|on) (?:the|a|this) [a-z]+))?\\??$', s)
        if mb:
            for 頭0, 主0 in 讀.分類主.items():
                類集 = 讀.子類.get(頭0, set())
                b = _幹(mb['b'])
                a0 = None
                if mb['n'] and 'not' + _幹(mb['n']) in 類集 and (b == 頭0):
                    a0 = 'not' + _幹(mb['n'])
                elif b in 類集:
                    a0 = b
                elif b != 頭0 and 頭0 in getattr(讀, '隱補頭', set()) and _同名類(b, [c for c in 類集 if not c.startswith('not')]) and (len([c for c in 類集 if c.startswith('not')]) == 1) and (not re.search('\\b' + re.escape(b[:max(3, len(b) - 1)]), (getattr(讀, '原文', '') or '').rsplit('.', 1)[0], re.I)):
                    a0 = next((c for c in 類集 if c.startswith('not')))
                    讀.簿.推測 = getattr(讀.簿, '推測', []) + [f"【推測】{mb['b']}＝{頭0} 裡不是 {a0[3:]} 的（補集）"]
                if a0:
                    s = f"How many {a0} {頭0}s does {(主0 if 主0[:1].isupper() else 'the ' + 主0)} have?"
                    break
    mT = re.match('^How many (?P<h>[a-z]+) (?:were|are|was|is) (?:there |on (?:the|that|this) (?:test|exam|quiz)|in (?:the|that|this) (?:test|exam|quiz))\\??$', s)
    if mT and _幹(mT['h']) in getattr(讀, '分類主', {}) and ({'right', 'wrong'} <= 讀.子類.get(_幹(mT['h']), set())):
        s = f"How many {mT['h']} does {讀.分類主[_幹(mT['h'])]} have?"
    mT = re.match('^How many (?P<h>[a-z]+) did (?:[A-Z][a-z]+|he|she|they) (?:get|answer) (?P<a>right|wrong|correct|correctly|incorrectly)\\?$', s)
    if mT and _幹(mT['h']) in getattr(讀, '分類主', {}) and ({'right', 'wrong'} <= 讀.子類.get(_幹(mT['h']), set())):
        a = 'right' if mT['a'] in ('right', 'correct', 'correctly') else 'wrong'
        s = f"How many {a} {mT['h']} does {讀.分類主[_幹(mT['h'])]} have?"
    mg = re.match('^How many (?:of (?:them|these|those)|(?P<h>[a-z]+)) (?:have|has|are|were) (?P<a>[a-z]+)(?: [a-z]+)?\\?$', s)
    if mg and getattr(讀, '分類主', None):
        頭 = _幹(mg['h']) if mg['h'] else next(iter(讀.分類主)) if len(讀.分類主) == 1 else None
        if 頭 in 讀.分類主 and (mg['a'] in 讀.子類.get(頭, ()) or _幹(mg['a']) in 讀.子類.get(頭, ())):
            主g = 讀.分類主[頭]
            a = mg['a'] if mg['a'] in 讀.子類.get(頭, ()) else _幹(mg['a'])
            s = f"How many {a} {頭}s does {(主g if 主g[:1].isupper() else 'the ' + 主g)} have?"
        elif 頭 in 讀.分類主 and mg['h'] and (not re.fullmatch(_末詞 + '|there|here|together|needed|required|remaining', mg['a'])):
            主g = 讀.分類主[頭]
            s = f"How many {mg['a']} {頭}s does {(主g if 主g[:1].isupper() else 'the ' + 主g)} have?"
    s = re.sub('^How many ([a-z ]+?) are there (?:in|at) (?:both|the two|the 2) ([a-z]+?)s? (?:combined|altogether|in total|together)?\\s*\\?$', 'How many \\1 do the 2 \\2s have altogether?', s)
    s = re.sub('^How many ([a-z ]+?) (?:live|lived|stay|are living) (?:in|on|at) the ([a-z]+)(?: now)?\\?$', 'How many \\1 are in the \\2 now?', s)
    s = re.sub('^How many (?:([a-z ]+?) )?did ([A-Z][a-z]+|he|she|they) (?:keep|end up keeping)\\?$', lambda m: f"How many {(m.group(1) + ' ' if m.group(1) else '')}does {m.group(2)} have now?", s)
    s = re.sub('^How many ([a-z ]+?) (?:were|was) (?:on|in|with) ([A-Z][a-z]+) (?:before|at first|originally|to begin with)\\?$', 'How many \\1 did \\2 have at first?', s)
    s = re.sub('^How many ([a-z ]+?) (?:belong|belongs) to ([A-Z][a-z]+)\\?$', 'How many \\1 does \\2 have?', s)
    s = re.sub('^How many ([a-z ]+?) (?:remain|are left|stay) with ([A-Z][a-z]+|him|her|them)(?: now)?\\?$', lambda m: f"How many {m[1]} {('do' if m[2] == 'them' else 'does')} { {'him': 'he', 'her': 'she', 'them': 'they'}.get(m[2], m[2])} have left?", s)
    s = re.sub('^How many ([a-z ]+?) ([A-Z][a-z]+) had (' + _起詞 + ')\\s*\\?$', 'How many \\1 did \\2 have \\3?', s)
    s = re.sub('^(?:Together|Altogether|In total|Combined),\\s+how (many|much)\\b(.*?)\\?$', 'How \\1\\2 altogether?', s)
    s = re.sub('^What is the (?:combined|total) number of ([a-z ]+?) (?:that )?(?:all )?(?:the )?(\\d+|two|three|four) (?:friends|children|kids|people|students|of them|siblings|brothers|sisters) (?:own|have|has|had|owned)\\?$', 'How many \\1 do the \\2 of them have altogether?', s)
    s = re.sub('^How many total ([a-z ]+?) do (they|the \\w+(?: of them)?)(?: all)? (?:own|have)(?: put together| combined| altogether)?\\?$', 'How many \\1 do \\2 have altogether?', s)
    s = re.sub('^What is the total number of ([a-z ]+?) (?:that )?(they|the \\w+ of them|[A-Z][a-z]+ and [A-Z][a-z]+) (?:have|own)(?: altogether| in total| combined)?\\?$', 'How many \\1 do \\2 have altogether?', s)
    s = re.sub('^How many ([a-z ]+?) are (?:held|owned) by (they|the \\w+ of them|[A-Z][a-z]+ and [A-Z][a-z]+)(?: altogether| in total| combined)?\\?$', 'How many \\1 do \\2 have altogether?', s)
    s = re.sub('^How much money do (they|[A-Z][a-z]+ and [A-Z][a-z]+) have (altogether|in total|together|combined)(?: now)?\\?$', 'How many dollars do \\1 have \\2?', s)
    s = re.sub('^How much money (does|did) ', 'How many dollars \\1 ', s)
    s = re.sub('^How many ([a-z ]+?) did (they|[A-Z][a-z]+ and [A-Z][a-z]+|(?:all )?the (?:two|three|four|\\d+) [a-z]+|all (?:two|three|four|\\d+) [a-z]+) score (in total|altogether|combined|together)\\?$', lambda m: f"How many {m.group(1)} do {('the ' + m.group(2)[4:] if m.group(2).startswith('all ') and (not m.group(2).startswith('all the ')) else re.sub('^all ', '', m.group(2)))} have altogether?", s)
    s = re.sub('^How many ([a-z ]+?) did ([A-Z][a-z]+|he|she) score\\?$', 'How many \\1 does \\2 have?', s)
    mw = re.match("^What (?:remained with (?P<s>[A-Z][a-z]+|him|her)|(?:was|is) (?P<s2>his|her|[A-Z][a-z]+'s) remaining balance|(?:was|is) the current number of (?P<o>[a-z]+)(?: (?:on|in|at) the [a-z]+)?|(?:volume|amount|number) (?:remains|is left|was left))\\?$", s)
    if mw:
        帳主們 = sorted({p for p, o in 讀.見})
        物們 = sorted({o for p, o in 讀.見})
        if mw['o']:
            物們 = [o for o in 物們 if o == _幹(mw['o'])]
        if mw['s'] and mw['s'][0].isupper():
            帳主們 = [p for p in 帳主們 if p == mw['s']]
        if len(帳主們) == 1 and len(物們) == 1:
            主w = 帳主們[0]
            s = f"How many {物們[0]}s does {(主w if 主w[0].isupper() else 'the ' + 主w)} have now?"
    mt = re.match('^How many (?P<o>[a-z]+) (?:are|were) there(?: (?:in|on|at) (?:the|his|her|their) [a-z]+)?(?: now| in all| in total)?\\?$', s)
    if mt:
        主們 = sorted({p for p, o in 讀.見 if o == _幹(mt['o'])})
        if len(主們) == 1:
            s = f"How many {mt['o']} does {(主們[0] if 主們[0][:1].isupper() else 'the ' + 主們[0])} have?"
    ml = re.match('^How many (?P<o>(?:[a-z-]+ ){0,2}?[a-z]+(?: of [a-z]+)?) (?:(?:are|is|were|was) (?:still )?(?:left|remaining)|remain|remains|remained)(?: now| over| after (?:the|all) (?:\\d+|two|three|four|five) [a-z]+)?\\?$', s)
    if ml:
        主們 = sorted({p for p, o in 讀.見 if o == 讀.物名(ml['o'])})
        if len(主們) > 1 and 讀.物名(ml['o']) in 簿.物:
            號 = 簿.物號(讀.物名(ml['o']))
            移們 = [f for f in 簿.事實 if f[0] == '移轉' and f[5] == 號]
            給 = {f[3] for f in 移們 if f[3] != '外'}
            有數 = {f[3] for f in 簿.事實 if f[0] == '量' and f[4] == 號 and (not isinstance(f[5], str))}
            號主 = {簿.人號(p): p for p in 主們}
            if len(給) == 1 and (g := next(iter(給))) in 號主 and (有數 == {g}) and all((f[4] in 號主 for f in 移們 if f[3] == g)):
                主們 = [號主[g]]
        if len(主們) == 1:
            s = f"How many {ml['o']} does {(主們[0] if 主們[0][:1].isupper() else 'the ' + 主們[0])} have now?"
    mc = re.match('^How many (?P<o>(?:[a-z-]+ ){0,2}?[a-z]+) (?:are|is) (?:there |still |left )?(?:in|on|inside) the (?P<y>[a-z]+)(?: now| left)?\\?$', s)
    if mc and any((p == mc['y'] for p, o in 讀.見)):
        s = f"How many {mc['o']} does the {mc['y']} have now?"
    m = re.match('^How (?:many|much) (does|did|do) ([A-Z][a-z]+|he|she|they) (have|own)\\b(.*)$', s)
    if m:
        物們 = {o for p, o in 讀.見 if p == 讀.主(m.group(2))}
        if len(物們) == 1:
            s = f'How many {物們.pop()}s {m.group(1)} {m.group(2)} {m.group(3)}{m.group(4)}'
    s = re.sub('^(How many [a-z ]+? (?:does|did) (?:[A-Z][a-z]+|he|she) (?:have|own))\\s+(?:in total|altogether|in all)\\b', '\\1', s)
    m = re.match('^How old (?:is|was) (?P<s>[A-Z][a-z]+|he|she|(?:the|his|her) [a-z]+)(?: now)?\\?$', s)
    if m and 讀.年齡:
        主 = 讀.主(m['s'])
        if 讀.過去經過 is not None:
            if sum((1 for f in 簿.事實 if f[0] in ('量', '比較', '加總'))) != 1 or m.group(0).startswith('How old was'):
                return '【不支援】過去年齡句之外還有別的年齡帳（時點不明），還沒做'
            簿.問 = f"{簿.人號(主)}.{簿.物號('年齡')}@t1"
            return None
        簿.問 = f"{簿.人號(主)}.{簿.物號('年齡')}@t0"
        return None
    m = re.match('^How old will (?P<s>[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|(?:the|his|her) [a-z]+) be when (?P<b>[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|(?:the|his|her) [a-z]+) (?:turns|is|becomes) (?P<n>\\d+)(?: years old)?\\?$', s)
    if m and 讀.年齡 and (讀.未來經過 is None):
        A, B = (讀.主(m['s']), 讀.主(m['b'], 受=True))
        if (B, '年齡') not in 讀.見 or (A, '年齡') not in 讀.見:
            return '【關係讀錯】問的人題身沒有年齡帳'
        號 = 簿.物號('年齡')
        名 = 簿.新量名('d')
        簿.量名[名] = None
        x = _數們(s)[-1]
        簿.事實.append(('經過', 'Q.1', 1, 名, 號))
        簿.事實.append(('量', 'Q.2', 1, 簿.人號(B), 號, x[2]))
        簿.數格[-1, x[0]] = {'格': f'{簿.人號(B)}.{號}@t1', '值': x[2], '文': x[3], '主': B, '物': '年齡', '角色': '年齡'}
        簿.問 = f'{簿.人號(A)}.{號}@t1'
        return None
    m = re.match('^How old will (?P<s>[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|(?:the|his|her) [a-z]+) be (?:in (?P<n>\\d+) years?|(?P<n2>\\d+) years? from now|(?P<one>next year|in a year|a year from now))\\?$', s)
    if m and 讀.年齡:
        主 = 讀.主(m['s'])
        x = None if m['one'] else _數們(s)[0]
        年 = F(1) if x is None else x[2]
        if 讀.未來經過 is not None and 讀.未來經過 != 年:
            return '【關係讀錯】題身的未來時點跟問的年數不同'
        if 讀.未來經過 is None:
            簿.事實.append(('經過', 'Q.1', 1, 年, 簿.物號('年齡')))
        if x is not None:
            簿.數格[-1, x[0]] = {'格': '經過@t1', '值': x[2], '文': x[3], '主': '*', '物': '年齡', '角色': '時距'}
        簿.問 = f"{簿.人號(主)}.{簿.物號('年齡')}@t1"
        return None
    m = re.match('^How old (?:was|were) (?P<s>[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|(?:the|his|her) [a-z]+) (?:(?P<n>\\d+) years? ago|(?P<one>last year|a year ago))\\?$', s)
    if m and 讀.年齡:
        if 讀.未來經過 is not None or any((f[0] == '經過' or (f[0] in ('量', '比較', '加總') and f[2] != 0) for f in 簿.事實)):
            return '【不支援】題身已有別的時點，過去年齡問句還沒做'
        主 = 讀.主(m['s'])
        if (主, '年齡') not in 讀.見:
            return '【關係讀錯】問的人題身沒有年齡帳'
        x = None if m['one'] else _數們(s)[0]
        年 = F(1) if x is None else x[2]
        號 = 簿.物號('年齡')
        簿.事實[:] = [f[:2] + (1,) + f[3:] if f[0] in ('量', '比較', '加總') and f[2] == 0 else f for f in 簿.事實]
        for kk, c in 簿.數格.items():
            c['格'] = c['格'].replace('@t0', '@t1')
        簿.事實.append(('經過', 'Q.1', 1, 年, 號))
        if x is not None:
            簿.數格[-1, x[0]] = {'格': '經過@t1', '值': x[2], '文': x[3], '主': '*', '物': '年齡', '角色': '時距'}
        簿.問 = f'{簿.人號(主)}.{號}@t0'
        return None
    m = re.match('^In how many years will (?P<a>[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|(?:the|his|her) [a-z]+(?: [a-z]+)?) be (?P<k>twice|three times|four times|\\d+ times|half) as old as (?P<b>[A-Z][a-z]+(?: [A-Z][a-z]+)?|him|her|(?:the|his|her) [a-z]+(?: [a-z]+)?)\\?$', s)
    if m and 讀.年齡:
        A, B = (讀.主(m['a']), 讀.主(m['b'], 受=True))
        k = _倍值.get(m['k'].lower()) or F(m['k'].split()[0])
        名 = 簿.新量名('d')
        簿.量名[名] = None
        簿.事實.append(('經過', 'Q.1', 1, 名, 簿.物號('年齡')))
        簿.事實.append(('比較', 'Q.2', 1, 簿.人號(A), 簿.人號(B), 簿.物號('年齡'), '倍', k))
        簿.量角色[名] = {'句': -1, '文': m.group(0), '角色': '所求·時距', '由': []}
        簿.問 = 名
        return None
    m = re.match('^How many years ago (?:was|had|were) (?P<a>[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|(?:the|his|her) [a-z]+(?: [a-z]+)?) (?:been )?(?:exactly |just )?(?P<k>twice|three times|four times|five times|\\d+ times|half) as old as (?P<b>[A-Z][a-z]+(?: [A-Z][a-z]+)?|him|her|(?:the|his|her) [a-z]+(?: [a-z]+)?)\\?$', s)
    if m and 讀.年齡:
        A, B = (讀.主(m['a']), 讀.主(m['b'], 受=True))
        if A not in {p for p, o in 讀.見 if o == '年齡'} or B not in {p for p, o in 讀.見 if o == '年齡'}:
            return '【關係讀錯】問的人題身沒有年齡帳'
        k = F(1, 2) if m['k'] == 'half' else _倍值.get(m['k'].lower()) or F(m['k'].split()[0])
        號 = 簿.物號('年齡')
        簿.事實[:] = [f[:2] + (1,) + f[3:] if f[0] in ('量', '比較', '加總') and f[2] == 0 else f for f in 簿.事實]
        for kk, c in 簿.數格.items():
            c['格'] = c['格'].replace('@t0', '@t1')
        名 = 簿.新量名('d')
        簿.量名[名] = None
        簿.事實.append(('經過', 'Q.1', 1, 名, 號))
        簿.事實.append(('比較', 'Q.2', 0, 簿.人號(A), 簿.人號(B), 號, '倍', k))
        簿.量角色[名] = {'句': -1, '文': m.group(0), '角色': '所求·時距', '由': []}
        簿.問 = 名
        return None
    m = re.match('^(?:In )?[Hh]ow many years (?:from (?:now|today) )?will (?:their|the) (?:combined|total) ages? (?:total|be|equal|reach|add up to) (?P<n>\\d+)\\?$', s) or re.match('^How many years (?P<ago>ago) did their combined ages total (?P<n>\\d+)\\?$', s)
    if m and 讀.年齡 and m.groupdict().get('ago'):
        們 = sorted({p for p, o in 讀.見 if o == '年齡'})
        if len(們) < 2:
            return '【關係讀錯】合計年齡的人不到兩個'
        號 = 簿.物號('年齡')
        簿.事實[:] = [f[:2] + (1,) + f[3:] if f[0] in ('量', '加總', '比較') and f[2] == 0 else f for f in 簿.事實]
        for kk, c in 簿.數格.items():
            c['格'] = c['格'].replace('@t0', '@t1')
        名 = 簿.新量名('d')
        簿.量名[名] = None
        簿.事實.append(('經過', 'Q.1', 1, 名, 號))
        x = _數們(s)[-1]
        總 = 簿.新量名('g')
        簿.量名[總] = x[2]
        簿.事實.append(('加總', 'Q.2', 0, 總, [f'{簿.人號(p)}.{號}' for p in 們]))
        簿.數格[-1, x[0]] = {'格': 總, '值': x[2], '文': x[3], '主': '*', '物': '年齡', '角色': '合計'}
        簿.量角色[名] = {'句': -1, '文': m.group(0), '角色': '所求·時距', '由': []}
        簿.問 = 名
        return None
    if m and 讀.年齡:
        們 = sorted({p for p, o in 讀.見 if o == '年齡'})
        if len(們) < 2:
            return '【關係讀錯】合計年齡的人不到兩個'
        號 = 簿.物號('年齡')
        名 = 簿.新量名('d')
        簿.量名[名] = None
        簿.事實.append(('經過', 'Q.1', 1, 名, 號))
        x = _數們(s)[-1]
        總 = 簿.新量名('g')
        簿.量名[總] = x[2]
        簿.事實.append(('加總', 'Q.2', 1, 總, [f'{簿.人號(p)}.{號}' for p in 們]))
        簿.數格[-1, x[0]] = {'格': 總, '值': x[2], '文': x[3], '主': '*', '物': '年齡', '角色': '合計'}
        簿.量角色[名] = {'句': -1, '文': m.group(0), '角色': '所求·時距', '由': []}
        簿.問 = 名
        return None
    s = re.sub('^How many (more|fewer) ([a-z ]+?) than ([A-Z][a-z]+) (does|did) ([A-Z][a-z]+) (have|own)\\?$', 'How many \\1 \\2 \\4 \\5 have than \\3?', s)
    s = re.sub('^(How many (?:more|fewer) [a-z ]+? (?:does|did) (?:[A-Z][a-z]+|he|she) have) now (than (?:[A-Z][a-z]+|him|her))\\?$', '\\1 \\2 now?', s)
    mm = re.match('^How many (?P<w>more|fewer) (?P<o>[a-z ]+?) did (?P<a>[A-Z][a-z]+) (?:[a-z]+)(?: (?:than|compared to) (?P<b>[A-Z][a-z]+))?\\?$', s)
    if mm:
        物 = 讀.物名(mm['o'])
        他 = [mm['b']] if mm['b'] else sorted({p for p, o in 讀.見 if o == 物 and p != mm['a']})
        if len(他) == 1 and (mm['a'], 物) in 讀.見:
            s = f"How many {mm['w']} {mm['o']} does {mm['a']} have than {他[0]}?"
    mv = re.match('^How many (?P<o>[a-z ]+?) did (?P<s>[A-Z][a-z]+(?: and [A-Z][a-z]+)?|he|she|they|the (?:two|three|\\d+) of them|(?:her|his) [a-z]+(?: [A-Z][a-z]+)?) (?P<v>[a-z]+)(?P<r> in total| altogether| combined| together| in all)?\\?$', s)
    if mv and _方向().get(_過去式(mv['v'])) == '得' and (mv['v'] not in set((__import__('問句讀法').載().get('移轉句') or {}).get('問得非採集') or [])) and (not any((f[0] == '量' and f[2] == 0 and (f[4] == 簿.物號(讀.物名(mv['o']))) and (not (isinstance(f[5], str) and 簿.量名.get(f[5], 0) is None)) and (f[5] != 0) for f in 簿.事實))):
        外得 = {(f[4], f[5]) for f in 簿.事實 if f[0] == '移轉' and f[3] == '外'}
        別動 = {(f[3], f[5]) for f in 簿.事實 if f[0] == '移轉' and f[3] != '外'} | {(f[4], f[5]) for f in 簿.事實 if f[0] == '移轉' and f[3] != '外'}
        for f in 簿.事實:
            if f[0] == '量' and f[2] == 0 and isinstance(f[5], str) and (簿.量名.get(f[5], 0) is None) and ((f[3], f[4]) in 外得) and ((f[3], f[4]) not in 別動):
                簿.量名[f[5]] = F(0)
        群 = ' and ' in mv['s'] or mv['s'] in ('they',) or mv['s'].startswith('the ')
        s = f"How many {mv['o']} {('do' if 群 else 'does')} {mv['s']} have{(' altogether' if 群 else '')}?"
    m = re.match('^How many (?P<w>more|fewer) (?P<x>[a-z]+) (?P<h>[a-z]+) than (?P<y>[a-z]+) (?P<h2>[a-z]+) (?:are|were) there(?: altogether| in total| in all| combined)?\\?$', s)
    if m and _幹(m['h']) == _幹(m['h2']):
        頭 = _幹(m['h'])
        子 = {w: [f'{簿.人號(p)}.{簿.物號(o)}' for p, o in sorted(讀.見) if o == f'{w} {頭}'] for w in (m['x'], m['y'])}
        if not all((w in 讀.子類.get(頭, ()) for w in (m['x'], m['y']))) or not all(子.values()):
            return '【關係讀錯】問的子類題身沒有帳'
        主們 = {p for p, o in 讀.見 if o.endswith(' ' + 頭) or o == 頭}
        if any(((p, f'{w} {頭}') not in 讀.見 for p in 主們 for w in (m['x'], m['y']))):
            return '【關係讀錯】有帳主缺其中一個子類的帳'
        gX, gY = (_合計名(讀, 子[m['x']]), _合計名(讀, 子[m['y']]))
        名 = 簿.新量名('d')
        簿.量名[名] = None
        大, 小 = (gX, gY) if m['w'] == 'more' else (gY, gX)
        簿.事實.append(('加總', 'Q.1', 讀.t, 大, [小, 名]))
        簿.量角色[名] = {'句': -1, '文': m.group(0), '角色': '所求·差', '由': []}
        簿.問 = 名
        return None
    m = re.match('^How many (?P<w>more|fewer) (?P<o>(?:[a-z-]+\\s+){0,2}?[a-z]+) (?:does|did) (?P<a>[A-Z][a-z]+|he|she) have than (?P<b>[A-Z][a-z]+|him|her)(?: (?:now|does|did|has))?\\?$', s)
    if m:
        A, B, 物 = (讀.主(m['a']), 讀.主(m['b'], 受=True), 讀.物名(m['o']))
        格A, 格B = (_帳格(讀, A, 物), _帳格(讀, B, 物))
        if not 格A or not 格B:
            return '【關係讀錯】問的主體／物題身沒有帳'
        名 = 簿.新量名('d')
        簿.量名[名] = None
        if len(格A) > 1 or len(格B) > 1:
            gA, gB = (_合計名(讀, 格) for 格 in (格A, 格B))
            大, 小 = (gA, gB) if m['w'] == 'more' else (gB, gA)
            簿.事實.append(('加總', 'Q.1', 讀.t, 大, [小, 名]))
            簿.量角色[名] = {'句': -1, '文': m.group(0), '角色': '所求·差', '由': []}
            簿.問 = 名
            return None
        號 = 簿.物號(物)
        簿.事實.append(('比較', 'Q.1', 讀.t, 簿.人號(A) if m['w'] == 'more' else 簿.人號(B), 簿.人號(B) if m['w'] == 'more' else 簿.人號(A), 號, '差', 名))
        簿.量角色[名] = {'句': -1, '文': m.group(0), '角色': '所求·差', '由': []}
        簿.問 = 名
        return None
    import 教材
    並列集合 = 教材.規則('並列集合')
    集 = 並列集合.物集合(s)
    m差 = re.match('^How many (?P<w>more|fewer) (?P<x>(?:[a-z-]+ )?[a-z]+) than (?P<y>(?:[a-z-]+ )?[a-z]+) (?:does|do|did) (?P<s>' + _主片 + ') (?:have|own|keep|hold)(?: now| left)?\\?$', s)
    if m差 and 讀.物名(m差['x']) != 讀.物名(m差['y']):
        主 = 讀.主(m差['s'])
        格X = _帳格(讀, 主, 讀.物名(m差['x'])) if 主 else []
        格Y = _帳格(讀, 主, 讀.物名(m差['y'])) if 主 else []
        if not 格X or not 格Y:
            return f"【關係讀錯】比差的兩個物要都綁到 {m差['s']} 的帳"
        gX, gY = (_合計名(讀, 格X), _合計名(讀, 格Y))
        名 = 簿.新量名('d')
        簿.量名[名] = None
        大, 小 = (gX, gY) if m差['w'] == 'more' else (gY, gX)
        簿.事實.append(('加總', 'Q.1', 讀.t, 大, [小, 名]))
        簿.量角色[名] = {'句': -1, '文': s, '角色': '所求·差', '由': []}
        簿.問 = 名
        return None
    if re.match('^How (?:many|much) .+? (?:do|did|will) both [A-Z][a-z]+ and [A-Z][a-z]+ ', s) and (not 並列集合.合計(s原)):
        return '【不支援】問 both A and B 沒寫合計詞（both 不算合計）：合計或各自分不清'
    if 集:
        mS = re.match('^How many .+? (?:do|does|did) (?P<s>' + _主片 + ') (?:have|own|keep|hold)(?: .*)?\\?$', s) or re.match('^How many .+? (?:are|were) (?:there )?(?:in|on|at) (?P<s>' + _主片 + ')(?: .*)?\\?$', s)
        if not mS:
            return _通用後備(讀, s原, '【不支援】所求是物的集合，持有者讀不出')
        if not 並列集合.合計(s原) and (not 並列集合.共頭(s)):
            return '【不支援】問多個物沒寫合計詞：合計或各自分不清'
        主 = 讀.主(mS['s'])
        格們 = []
        for w in 集:
            格 = _帳格(讀, 主, 讀.物名(w)) if 主 else []
            if not 格:
                return f"【關係讀錯】所求集合成員「{w}」綁不到 {mS['s']} 的帳"
            格們 += 格
        名 = 簿.新量名('g')
        簿.量名[名] = None
        簿.事實.append(('加總', 'Q.1', 讀.t, 名, 格們))
        簿.量角色[名] = {'句': -1, '文': s, '角色': '所求·集合合計', '由': []}
        簿.問 = 名
        return None
    m = re.match('^How (?:many (?P<o>(?:[a-z-]+\\s+){0,2}?[a-z]+)|much money) do (?P<g>they|the (?:two|three|\\d+)(?: of them| [a-z]+)?|(?P<ab>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+)) have(?: (?:altogether|in total|in all|combined|together))(?: now)?\\?$', s)
    if m:
        物 = 讀.物名(m['o']) if m['o'] else 'dollar'
        if m['ab']:
            人集 = next((d['成員'] for d in 並列集合.段們(s) if d['種'] == '人'), [])
            們 = [讀.主(w, 受=i > 0) for i, w in enumerate(人集)]
        else:
            們 = sorted({p for p, o in 讀.見 if o == 物 or (o.endswith(' ' + 物) and o.split()[0] in 讀.子類.get(物, ()))})
            n = re.search('\\b(two|three|\\d+)\\b', m['g'])
            if n and len(們) != {'two': 2, 'three': 3}.get(n.group(1), int(n.group(1)) if n.group(1).isdigit() else 0):
                return '【關係讀錯】問的人數跟題身有帳的人數對不上'
        格們 = [_帳格(讀, p, 物) or ([f'{簿.人號(p)}.{簿.物號(o)}' for o in 讀.子帳(p, 物)] if (p, 物) not in 讀.見 else []) for p in 們]
        if len(們) < 2 or not all(格們):
            return '【關係讀錯】問合計的成員題身沒有帳'
        名 = 簿.新量名('g')
        簿.量名[名] = None
        簿.事實.append(('加總', 'Q.1', 讀.t, 名, [c for 格 in 格們 for c in 格]))
        簿.量角色[名] = {'句': -1, '文': m.group(0), '角色': '所求·合計', '由': []}
        簿.問 = 名
        return None
    if re.match('^How (?:many [a-z -]+?|much(?: money)?) (?:do|did|will) [A-Z][a-z]+ and [A-Z][a-z]+ (?:have|own|get|need)(?: now| left)?\\?$', s):
        return '【不支援】問兩個人（A and B）沒寫合計詞：合計或各自分不清'
    m = re.match('^(?:How much do (?:the |both |all )?(?P<n>\\d+|two|three|both)? ?(?P<h>[a-z]+) cost (?:altogether|in total|together|combined)|What is the (?:combined|total) (?:cost|price) of (?:the |both |all )?(?P<n2>\\d+|two|three)? ?(?P<h2>[a-z]+))\\?$', s)
    if m:
        頭 = _幹(m['h'] or m['h2'])
        n = {'two': 2, 'both': 2, 'three': 3}.get(m['n'] or m['n2'] or '', None) or (int(m['n'] or m['n2']) if (m['n'] or m['n2'] or '').isdigit() else None)
        主們 = sorted({p for p, o in 讀.見 if o == 'dollar' and (p == 頭 or p.endswith(' ' + 頭))})
        if not 主們 or (n is not None and len(主們) != n):
            return '【關係讀錯】問的幾樣東西跟題身有價錢的對不上'
        簿.問 = _合計名(讀, [f"{簿.人號(p)}.{簿.物號('dollar')}" for p in 主們])
        return None
    if not getattr(讀, '_問改寫中', False) and (r := _問差兩問(讀, s)) != '不歸':
        return r
    if re.search('\\b(?:altogether|in total|in all|combined|together|both|than)\\b|^How many more\\b|^How many fewer\\b|\\bdo (?:they|the two|both)\\b', s, re.I):
        return _通用後備(讀, s原, '【不支援】問合計／比較差（這個說法還沒做）')
    m = re.match('^How many (?P<x>[a-z]+) and (?P<y>[a-z]+) (?P<h>[a-z]+) (?:does|did) (?P<s>[A-Z][a-z]+|he|she) (?:have|own)(?: (?:combined|altogether|in total|together))?\\?$', s)
    if m:
        主, 頭 = (讀.主(m['s']), _幹(m['h']))
        子 = [f'{w} {頭}' for w in (m['x'], m['y'])]
        if not all((w in 讀.子類.get(頭, ()) for w in (m['x'], m['y']))) or any(((主, o) not in 讀.見 for o in 子)):
            return '【關係讀錯】問的子類題身沒有帳'
        簿.問 = _合計名(讀, [f'{簿.人號(主)}.{簿.物號(o)}' for o in 子])
        return None
    m = re.match('^How many (?P<o>(?:[a-z-]+\\s+){0,2}?[a-z]+) (?:does|did|do) (?P<s>[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|they|(?:the|his|her) [a-z]+(?: (?!(?:originally|initially|first|have|own|keep|hold|contain)\\b)[a-z]+)?) (?:originally |initially |first )?(?:have|own|keep|hold|contain)(?P<r>.*)\\?$', s)
    if m and ' ' in m['s'].split(' ', 1)[-1] and (讀.主(m['s']) not in {p for p, _ in 讀.見}):
        m = None
    if m:
        主, 物 = (讀.主(m['s']), 讀.物名(m['o']))
        if 主 is None and m['s'].lower() in ('he', 'she', 'they'):
            帳主們 = sorted({p for p, o in 讀.見 if o == 物})
            主 = 帳主們[0] if len(帳主們) == 1 else None
        if ' ' not in 物 and (因 := 問子集未證(題文正規.切句(讀.原文 or '', '舊問句前')[0], m['o'], m['r'], {o for _, o in 讀.見})):
            return 因
        if (主, 物) not in 讀.見:
            格 = _帳格(讀, 主, 物)
            if not 格:
                return _通用後備(讀, s原, '【關係讀錯】問的主體／物題身沒有帳')
            if re.search('\\b' + _起詞, m['r'] + ' ' + s, re.I) or (re.search('\\b(?:before|after|on|at|by)\\b', m['r'], re.I) and (not re.search('\\b' + _末詞 + '\\b', m['r'], re.I))):
                return '【不支援】子類合計問起始／中間時點'
            簿.問 = _合計名(讀, 格)
            return None
        起 = re.search('\\b' + _起詞, m['r'] + ' ' + s, re.I) or re.fullmatch('\\s*' + _句尾起 + '\\s*', m['r'], re.I)
        if 起:
            起名 = next((f[5] for f in 簿.事實 if f[0] == '量' and f[2] == 0 and (f[3] == 簿.人號(主)) and (f[4] == 簿.物號(物)) and isinstance(f[5], str)), None)
            if 起名 is None:
                return '【關係讀錯】問起始，但起始量題目已給'
            簿.問 = 起名
        else:
            if re.search('\\b(?:before|after|on|at|by)\\b', m['r'], re.I) and (not re.search('\\b' + _末詞 + '\\b', m['r'], re.I)):
                return '【不支援】問中間時點'
            簿.問 = f'{簿.人號(主)}.{簿.物號(物)}'
        return None
    r = _問移出量(讀, s)
    if r != '不歸':
        return r
    if not getattr(讀, '_問改寫中', False):
        r = _通用問(讀, s)
        if r != '不歸':
            return r
    return '【不支援】問句型還沒做'

def _問差兩問(讀, s):
    m = re.match('^How (?P<殼>many|much) more (?P<o>[a-z]+(?: [a-z]+)?) (?P<c1>(?:did|does|do|will) .+?) than (?P<c2>.+?)\\?$', s.strip())
    if not m:
        return '不歸'
    主代 = '(?P<s>[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|it|they|the [a-z]+)'
    c2 = m['c2']
    c1 = m['c1']
    m1 = re.match('(?:did|does|do|will) (?P<s1>[A-Z][a-z]+(?: [A-Z][a-z]+)?|he|she|it|they|the [a-z]+) ', c1)
    if m1 and m1['s1'] in ('he', 'she', 'it', 'they') and (名 := 讀.主(m1['s1'])) and 名[:1].isupper():
        c1 = c1[:m1.start('s1')] + 名 + c1[m1.end('s1'):]
        m1 = re.match('(?:did|does|do|will) (?P<s1>[A-Z][a-z]+(?: [A-Z][a-z]+)?) ', c1)
    if m1 and re.match('(?:he|she|it|they) ', c2):
        c2 = m1['s1'] + c2[c2.index(' '):]
    if (mm := re.fullmatch(主代 + ' (?:has|have|had) (?P<r>left|now|remaining|left over|right now)', c2)):
        q2 = f"How {m['殼']} {m['o']} does {mm['s']} have {mm['r']}?"
    elif (mm := re.fullmatch(主代 + ' (?:had|did) (?P<r>originally|at first|initially|at the start|in the beginning)', c2)):
        q2 = f"How {m['殼']} {m['o']} did {mm['s']} have {mm['r']}?"
    elif (mm := re.fullmatch(主代 + ' (?:did )?(?P<v>[a-z]+)(?P<r>(?: away| out| off)?(?: to [A-Z][a-z]+(?: [A-Z][a-z]+)?)?)', c2)) and _方向().get(mm['v']) == '失':
        v = mm['v']
        try:
            import 概念詞
            原 = sorted((w for w in _方向() if ' ' not in w and w != v and (v in set(概念詞.詞形(w))) and (_方向().get(w) == '失')), key=len)
            v = 原[0] if 原 else v
        except Exception:
            pass
        q2 = f"How {m['殼']} {m['o']} did {mm['s']} {v}{mm['r']}?"
    else:
        return '不歸'
    q1 = f"How {m['殼']} {m['o']} {c1}?"
    簿 = 讀.簿
    快 = _簿快照(讀)

    def _單(q):
        簿.問 = None
        if _問(讀, q) is None and 簿.問:
            return 簿.問
        if re.match('^How (?:many|much) [a-z ]+ did ', q) and (not re.search('\\bto [A-Z]|\\bhave\\b', q)):
            簿.問 = None
            if _問(讀, q[:-1] + ' in total?') is None and 簿.問:
                return 簿.問
        return None
    e1 = _單(q1)
    if not e1:
        _簿還原(讀, 快)
        return '不歸'
    if not _單(q2):
        _簿還原(讀, 快)
        return '不歸'
    簿.問 = f'({e1}) - ({簿.問})'
    return None

def _通用後備(讀, s, 因):
    if getattr(讀, '_問改寫中', False):
        return 因
    快 = _簿快照(讀)
    移 = _問移出量(讀, s)
    if 移 is None:
        return None
    _簿還原(讀, 快)
    if '（有起始量）' in str(移):
        return 移
    if _通用問(讀, s) is None:
        return None
    _簿還原(讀, 快)
    return 因

def _通用問(讀, s):
    import 問句讀法
    判, 文 = 問句讀法.改寫(s, 讀)
    if 判 is None:
        return '不歸'
    if 判 == '拒':
        return 文
    if 判 in ('綁', '均'):
        簿 = 讀.簿
        總 = _合計名(讀, [f'{簿.人號(p)}.{簿.物號(o)}' for p, o in 文])
        if 判 == '均':
            y = 簿.新量名('y')
            簿.量名[y] = None
            簿.量角色[y] = {'句': -1, '文': s, '角色': f'所求·平均（{len(文)} 份）', '由': []}
            簿.事實.append(('比較', f'Q.{len(簿.事實) + 1}', 讀.t, 總, y, 簿.物號(文[0][1]), '倍', F(len(文))))
            總 = y
        簿.問 = 總
        簿.推測 = getattr(簿, '推測', []) + [f"【問句讀法】{s} → {('平均' if 判 == '均' else '合計')} {文}"]
        return None
    讀._問改寫中 = True
    try:
        r = _問(讀, 文)
    finally:
        讀._問改寫中 = False
    if r is None:
        讀.簿.推測 = getattr(讀.簿, '推測', []) + [f'【問句讀法】{s} → {文}']
    return r

def _總數被動問(讀, s):
    m = re.match('^What (?:is|was) the total number of (?P<o>[a-z]+(?: [a-z]+)?) (?:that (?:were|was) |that (?:he|she|they|it) )?(?P<v>[a-z]+)(?: altogether| in total| in all)?\\?$', s)
    m = m or re.match('^How many (?P<o>[a-z]+(?: [a-z]+)?) (?:were|was|have been|had been) (?P<v>[a-z]+)(?: away| out| off)?(?: altogether| in total| in all| combined)\\?$', s)
    if m and m['v'].lower() in ('left', 'remaining', 'over', 'there'):
        return s
    if not m:
        return s
    v = m['v'].lower()
    try:
        import 概念詞
        候 = [w for w in _方向() if v in set(概念詞.詞形(w)) and 概念詞.詞形(w)[:1] == [w]]
        原們 = sorted((w for w in 候 if set(候) <= set(概念詞.詞形(w))))
    except Exception:
        return s
    if len(原們) != 1:
        return s
    物 = 讀.物名(m['o'])
    主們 = sorted({p for p, o in 讀.見 if o == 物 and p != '外'})
    if len(主們) != 1 or 讀.主(主們[0]) != 主們[0]:
        return s
    return f"How many {m['o']} did {主們[0]} {原們[0]} in total?"

def _問移出量(讀, s):
    簿 = 讀.簿
    m = re.match('(?i)^how many (?P<o>[a-z]+(?: [a-z]+)?) (?:does|did|do|will) (?P<s>[a-z]+(?: [a-z]+){0,2}?) (?P<v>[a-z]+)(?: away| out| off)?(?: to (?P<給>[A-Z][a-z]+(?: [A-Z][a-z]+)?))?(?P<總> in total| altogether| in all| combined)?\\??$', s.strip())
    if not m or _方向().get(m['v'].lower()) not in ('失', '得') or m['v'].lower() in ('have', 'own', 'keep', 'hold', 'contain'):
        return '不歸'
    得 = _方向().get(m['v'].lower()) == '得'
    if 得 and m['給']:
        return '不歸'
    物 = 讀.物名(m['o'])
    主 = 讀.主(m['s'])
    if 主 is None and m['s'].lower() in _主代們():
        帳主們 = sorted({p for p, o in 讀.見 if o == 物})
        主 = 帳主們[0] if len(帳主們) == 1 else None
    if (主 is None or (主, 物) not in 讀.見) and m['s'].lower().startswith('the '):
        頭 = m['s'].lower().split()[-1]
        帳主們 = sorted({p for p, o in 讀.見 if o == 物 and str(p).lower().split()[-1:] == [頭]})
        主 = 帳主們[0] if len(帳主們) == 1 else None
    if 主 is None or (主, 物) not in 讀.見:
        return '【關係讀錯】問移出量的主體／物題身沒有帳'
    人, 物號 = (簿.人號(主), 簿.物號(物))
    出 = [f for f in 簿.事實 if f[0] == '取分' and f[3] == 人 and (f[4] == '外') and (f[5] == 物號) or (f[0] == '移轉' and f[3] == 人 and (f[5] == 物號))]
    if 得:
        return _問移入量(讀, m, 主, 人, 物號)
    if m['總'] and len(出) >= 2:
        try:
            import 概念詞
            形 = {m['v'].lower()} | set(概念詞.詞形(m['v'].lower())) | {w for w in _方向() if m['v'].lower() in set(概念詞.詞形(w))}
        except Exception:
            形 = {m['v'].lower()}
        句們 = _句們(讀.原文 or '')
        本帳 = [f for f in 簿.事實 if f[0] != '量' and len(f) > 5 and (f[5] == 物號) and (人 in f[3:5])]

        def _句有動(f):
            mi = re.match('S(\\d+)\\.', str(f[1]))
            return bool(mi) and int(mi.group(1)) < len(句們) and any((re.search('\\b' + re.escape(w) + '\\b', 句們[int(mi.group(1))], re.I) for w in 形))
        if len(本帳) == len(出) and all((_句有動(f) for f in 出)):
            t首, t末 = (min((f[2] for f in 出)), max((f[2] for f in 出)))
            簿.問 = f'{人}.{物號}@t{t首 - 1} - {人}.{物號}@t{t末}'
            return None
        用 = [f for f in 出 if _句有動(f)]
        句號 = lambda f: re.match('S(\\d+)\\.', str(f[1])).group(1) if re.match('S(\\d+)\\.', str(f[1])) else None
        if len(用) < 2 or any((_句有動(f) and f not in 出 for f in 本帳)) or any((句號(g) == 句號(f) for f in 用 for g in 本帳 if g not in 用)) or (len({f[2] for f in 用}) != len(用)):
            return f"【關係讀錯】{主} 的 {物} 合計移出：帳上有別的事件或有一筆不是 {m['v']}，問的是哪幾筆讀不出"
        簿.問 = ' + '.join((f'({人}.{物號}@t{f[2] - 1} - {人}.{物號}@t{f[2]})' for f in sorted(用, key=lambda f: f[2])))
        return None
    if len(出) != 1 or m['給']:
        try:
            import 概念詞
            形 = {m['v'].lower()} | set(概念詞.詞形(m['v'].lower())) | {w for w in _方向() if m['v'].lower() in set(概念詞.詞形(w))}
        except Exception:
            形 = {m['v'].lower()}
        句們 = _句們(讀.原文 or '')

        def _句有動1(f):
            mi = re.match('S(\\d+)\\.', str(f[1]))
            return bool(mi) and int(mi.group(1)) < len(句們) and any((re.search('\\b' + re.escape(w) + '\\b', 句們[int(mi.group(1))], re.I) for w in 形))
        收 = 簿.人號(讀.主(m['給'])) if m['給'] and 讀.主(m['給']) else None
        if m['給'] and 收 is None:
            return f"【關係讀錯】問給 {m['給']} 的量，{m['給']} 題身沒有帳"
        出 = [f for f in 出 if _句有動1(f) and (收 is None or (f[0] == '移轉' and f[4] == 收))]
    if len(出) != 1:
        return f'【關係讀錯】{主} 的 {物} 移出不是恰好一筆（{len(出)}），問的是哪一筆讀不出'
    t = 出[0][2]
    簿.問 = f'{人}.{物號}@t{t - 1} - {人}.{物號}@t{t}'
    return None

def _問移入量(讀, m, 主, 人, 物號):
    簿 = 讀.簿
    try:
        import 概念詞
        形 = {m['v'].lower()} | set(概念詞.詞形(m['v'].lower())) | {w for w in _方向() if m['v'].lower() in set(概念詞.詞形(w))}
    except Exception:
        形 = {m['v'].lower()}
    句們 = _句們(讀.原文 or '')

    def _句號(f):
        mi = re.match('S(\\d+)\\.', str(f[1]))
        return int(mi.group(1)) if mi else None
    泛收 = m['v'].lower() in _泛收動詞()

    def _句有動(f):
        i = _句號(f)
        return i is not None and i < len(句們) and (泛收 or any((re.search('\\b' + re.escape(w) + '\\b', 句們[i], re.I) for w in 形)))
    本帳 = [f for f in 簿.事實 if f[0] != '量' and len(f) > 5 and (f[5] == 物號) and (人 in f[3:5])]
    入 = [f for f in 本帳 if f[0] == '移轉' and f[4] == 人 and _句有動(f)]

    def _有值(v):
        if not isinstance(v, str):
            return v != 0
        return 簿.量名.get(v, 0) is not None or any((v in g[3:] for g in 簿.事實 if g[0] != '量'))
    起 = any((f[0] == '量' and f[2] == 0 and (f[3] == 人) and (f[4] == 物號) and _有值(f[5]) for f in 簿.事實))
    尾 = '（有起始量）' if 起 else ''
    if not 入 or (len(入) >= 2 and (not m['總'])):
        return f"【關係讀錯】{主} 的 {m['o']} 移入（{m['v']}）不是恰好一筆（{len(入)}），問的是哪一筆讀不出{尾}"
    if any((_句號(g) == _句號(f) for f in 入 for g in 本帳 if g not in 入)) or len({f[2] for f in 入}) != len(入):
        return f"【關係讀錯】{主} 的 {m['o']} 移入那句還有別的事件，分不出 {m['v']} 的量{尾}"
    簿.問 = ' + '.join((f'({人}.{物號}@t{f[2]} - {人}.{物號}@t{f[2] - 1})' for f in sorted(入, key=lambda f: f[2])))
    return None
_被動前 = {'was', 'were', 'is', 'are', 'be', 'been', 'being', 'got', 'get', 'gets', 'getting'}

def _逐筆方向(s: str, c: dict, 角: str) -> str | None:
    文 = str(c.get('文') or '').strip()
    if not 文:
        return None
    處們 = [m.start() for m in re.finditer('(?<![\\w.])' + re.escape(文) + '(?![\\w])', s)]
    if not 處們:
        return None
    錯 = None
    for p in 處們:
        詞們 = list(re.finditer('[A-Za-z]+', s[:p]))
        向 = None
        for i in range(len(詞們) - 1, -1, -1):
            w = 詞們[i].group(0).lower()
            if _方向().get(w) in ('得', '失') or _從他得(w):
                前 = 詞們[i - 1].group(0).lower() if i > 0 else ''
                if 前 in _被動前:
                    向 = '?'
                elif _方向().get(w) in ('得', '失'):
                    向 = (_方向()[w], w)
                else:
                    向 = ('得' if re.search('\\bfrom\\b', s[詞們[i].end():]) else '?', w)
                break
        if 向 is None or 向 == '?' or 向[0] == '?':
            return None
        if 向[0] == {'給出': '失', '收到': '得'}[角]:
            return None
        錯 = 向[1]
    return f'【關係讀錯】{文} 標成{角}，這筆最近的動詞 {錯} 方向不同（逐筆核對）'

def _不及物向(s: str) -> set:
    式 = _不及物式()
    if not 式:
        return set()
    return {式[2][m.group(0).lower()] for m in re.finditer('(?i)\\b(?:' + 式[0] + ')\\b', s) if m.group(0).lower() in 式[2]}

def _指回帳主核對(簿, 句們: list[str]) -> str | None:
    起 = {(f[3], f[4]) for f in 簿.事實 if f[0] == '量' and isinstance(f[5], str) and ((簿.量角色.get(f[5]) or {}).get('角色') == '起始')}
    有帳 = {(f[3], f[4]) for f in 簿.事實 if f[0] == '量'} - 起 | {(f[4], f[5]) for f in 簿.事實 if f[0] == '移轉' and f[4] != '外'}
    for f in 簿.事實:
        if f[0] not in ('移轉', '取分') or f[4] != '外' or (f[3], f[5]) not in 起:
            continue
        try:
            句 = int(str(f[1])[1:].split('.')[0])
        except ValueError:
            continue
        s = 句們[句] if 0 <= 句 < len(句們) else ''
        if re.search('(?i)\\bof (?:them|it|his|her|their)\\b', s) and any((o == f[5] and p != f[3] for p, o in 有帳)):
            return f'【關係讀錯】{s[:60]}：of them 的帳主不是事件主體（帳主另有其人），不記在主體帳上'
    return None

def _孤立事件核對(簿, 句們=()) -> str | None:
    事 = list(簿.事實)
    問文 = str(簿.問)
    for f in 事:
        if f[0] != '量' or not isinstance(f[-1], str):
            continue
        h, x = (f[3], f[-1])
        if re.search('\\b' + re.escape(h) + '\\b', 問文):
            continue
        動們 = [g for g in 事 if g[0] == '移轉' and h in g[3:5]]
        if not 動們 or any(({g[3], g[4]} - {h} - {'外'} for g in 動們)):
            continue
        if any((g is not f and (x in map(str, g[3:]) or any((isinstance(v, str) and re.search('\\b' + re.escape(h) + '\\b', v) for v in g[3:]))) for g in 事 if g[0] != '移轉')):
            continue
        名 = {v: k for k, v in 簿.人.items()}
        try:
            from 吸附 import _性別
            n = str(名.get(h, ''))
            性 = _性別(n.lower())
            if 句們 and (not re.search('\\b[Tt]he ' + re.escape(n.lower()) + '\\b', ' '.join(句們))):
                continue
            if not 性 or n[:1].isupper() or (not any((g[0] == '量' and g[3] != h and (not isinstance(g[-1], str)) for g in 事))):
                continue
            問人 = [str(k).lower() for k, v in 簿.人.items() if v != h and re.search('\\b' + re.escape(v) + '\\b', 問文)]
            if 性 and 問人 and all((_性別(p) not in (性, None) for p in 問人)):
                continue
        except Exception:
            pass
        return f'【漏讀】事件主詞沒接到帳（{h} 起始未知、事件只跟外人來往、所求跟它無關）'
    return None

def 角色核對(簿, 句們: list[str]) -> str | None:
    for (句, _), c in 簿.數格.items():
        s = 句們[句] if 0 <= 句 < len(句們) else 句們[-1] if 句們 else ''
        角 = c.get('角色')
        if 角 == '給出' and _材料耗用句(s):
            continue
        if 角 == '給出' and getattr(簿, '工作帳', None) and set(re.findall('[a-z]+', s.lower())) & _工作動():
            continue
        if 角 in ('給出', '收到') and (因 := _逐筆方向(s, c, 角)):
            return 因
        if 角 == '給出' and (not any((_方向().get(w.lower()) == '失' for w in re.findall('[a-z]+', s)))) and ('失' not in _不及物向(s)) and (not re.search('\\b(?:are|were|is|was|have been|had been|got) (?:then |later |also )?' + _被失 + '\\b', s)):
            return f"【關係讀錯】{c['文']} 標成給出，句中沒有失類動詞"
        if 角 == '收到' and (not any((_方向().get(w.lower()) == '得' for w in re.findall('[a-z]+', s)))) and ('得' not in _不及物向(s)) and (not set((w.lower() for w in re.findall('[a-z]+', s))) & set((__import__('問句讀法').載().get('材料耗用') or {}).get('製作動詞') or [])) and (not (re.search('\\bfrom\\b', s) and any((_從他得(w) for w in re.findall('[a-z]+', s))))) and (not re.search('\\b(?:are|were|is|was|have been|had been|got) (?:then |later |also )?' + _被得 + '\\b', s)):
            return f"【關係讀錯】{c['文']} 標成收到，句中沒有得類動詞"
        if 角 in _角色詞() and (not _有角色詞(角, s)):
            return f"【關係讀錯】{c['文']} 標成{角}，句中沒有對應的詞（角色詞.jsonl）"
    問 = 句們[-1] if 句們 else ''
    if isinstance(簿.問, str) and 簿.問 in 簿.量角色 and (簿.量角色[簿.問].get('角色') == '起始') and (not _有角色詞('起始', 問)) and (not re.search('\\b' + _起詞, 問, re.I)):
        return '【關係讀錯】所求標成起始，問句沒有起始詞'
    return None
_角色快 = None

def _角色詞() -> dict:
    global _角色快
    if _角色快 is None:
        _角色快 = {}
        try:
            for l in open(_MOD / '英文階梯' / '概念表_分' / '角色詞.jsonl', encoding='utf-8'):
                d = json.loads(l)
                _角色快[d['詞'].split('·', 1)[1]] = d.get('字們') or []
        except Exception:
            pass
    return _角色快
_性別快 = None

def _性別表() -> dict:
    global _性別快
    if _性別快 is None:
        _性別快 = {}
        try:
            for l in open(_MOD / '英文階梯' / '概念表_分' / '角色詞.jsonl', encoding='utf-8'):
                d = json.loads(l)
                if d.get('概念') == '性別':
                    _性別快[d['詞']] = {'代名': d.get('代名') or [], '字們': d.get('字們') or []}
        except Exception:
            pass
    return _性別快

def _有角色詞(角, s) -> bool:
    return any((re.search('\\b' + re.escape(w) + '\\b', s, re.I) for w in _角色詞().get(角, [])))
_句讀者快 = None
_問讀者快 = None

def _卡序(p):
    import json
    try:
        return (json.loads(p.read_text(encoding='utf-8')).get('序', 100), str(p))
    except Exception:
        return (100, str(p))

def _問讀者們():
    global _問讀者快
    if _問讀者快 is None:
        import json
        import importlib
        from pathlib import Path
        夾 = Path(__file__).resolve().parent / '宣告' / '能力卡'
        out = []
        for p in sorted(list(夾.glob('*.json')) + list((夾 / '待切換').glob('*.json')), key=_卡序):
            try:
                c = json.loads(p.read_text(encoding='utf-8'))
                if c.get('讀問函式'):
                    模, 函 = c['讀問函式'].split(':')
                    out.append((c.get('名', p.stem), getattr(importlib.import_module(模), 函)))
            except Exception:
                continue
        _問讀者快 = out
    return _問讀者快

def _簿快照(讀者):
    import 子表
    簿 = 讀者.簿
    return (list(簿.事實), dict(簿.數格), dict(簿.量名), dict(簿.量角色), 簿.問, set(讀者.見), 讀者.t, set(getattr(讀者, '未接', set())), 子表.取(簿).快照(), list(getattr(讀者, '教材問標', None) or []), dict(簿.行角色))

def _簿還原(讀者, 快):
    簿 = 讀者.簿
    簿.事實[:] = 快[0]
    簿.數格.clear()
    簿.數格.update(快[1])
    簿.量名.clear()
    簿.量名.update(快[2])
    簿.量角色.clear()
    簿.量角色.update(快[3])
    簿.問, 讀者.見, 讀者.t = (快[4], set(快[5]), 快[6])
    讀者.未接 = set(快[7])
    if len(快) > 8:
        import 子表
        子表.取(簿).還原(快[8])
        if getattr(讀者, '教材問標', None) is not None or 快[9]:
            讀者.教材問標 = list(快[9])
        簿.行角色.clear()
        簿.行角色.update(快[10])

def _同名類(b: str, 類們: list) -> bool:
    try:
        import 骨架
        import 英文讀解_代指段
        對 = {_幹(w): {_幹(x) for x in 另} for w, (_, 另) in 英文讀解_代指段._二分名詞對().items()}
        return bool(類們) and all((b in 對.get(c, ()) and 骨架.名類(b) == 骨架.名類(c) != '未知' for c in 類們))
    except Exception:
        return False

def _記容器(讀, 鍵, 材: str) -> str | None:
    舊 = 讀.容器.get(鍵)
    if 舊 is not None and 舊 != 材:
        讀.容器雜 = getattr(讀, '容器雜', set()) | {鍵}
    讀.容器[鍵] = 材
    return None

def _量材問(讀者, 問句: str) -> str:
    if not getattr(讀者, '容器', None):
        return 問句
    雜單 = {u for _, u in getattr(讀者, '容器雜', set())}
    if 雜單:
        return 問句
    同 = {}
    for 正, 們 in ((__import__('問句讀法').載().get('量材問') or {}).get('單位同義') or {}).items():
        for w in [正] + list(們):
            同[w.lower()] = 正
    mu = re.match('^How many (?P<w>[A-Za-z]+) of (?P<x>[a-z]+)\\b', 問句)
    if mu and 同.get(mu['w'].lower()):
        x = _幹(mu['x'])
        單們 = {u for (p, u), c in 讀者.容器.items() if c == x and 同.get(u.lower()) == 同[mu['w'].lower()]}
        if len(單們) == 1:
            u = 單們.pop()
            if u != _幹(mu['w']):
                if re.search('\\b' + re.escape(u) + 's\\b', getattr(讀者, '原文', '') or ''):
                    u += 's'
                return 問句[:mu.start('w')] + u + 問句[mu.end('w'):]
    m = re.match('^How much (?P<x>[a-z]+)\\b(?P<r>.*)$', 問句)
    if not m:
        return 問句
    x = _幹(m['x'])
    單們 = {u for (p, u), c in 讀者.容器.items() if c == x and 讀者.簿.可分(u)}
    if len(單們) != 1:
        return 問句
    u = 單們.pop()
    if re.search('\\b' + re.escape(u) + 's\\b', getattr(讀者, '原文', '') or ''):
        u += 's'
    return f"How many {u} of {m['x']}{m['r']}"

def _讀問(讀者, 問句):
    問句 = _量材問(讀者, 問句)
    if _缺問 and _問缺量(問句):
        存 = dict(_缺問)
        _缺問.clear()
        try:
            _讀問(讀者, 問句)
        finally:
            _缺問.update(存)
        讀者.簿.問 = _缺問標
        return None
    快 = _簿快照(讀者)
    if any((x.get('優先') for x in getattr(讀者, '教材問標', None) or [])):
        import 教材問句讀者
        r = 教材問句讀者.讀問(讀者, 問句, 只優先=True)
        if r is None:
            讀者.讀問源 = '教材問句·優先'
            return None
        _簿還原(讀者, 快)
        if r != '不歸':
            return r
    import 教材
    for 名, f in 教材.問優先讀者們():
        try:
            r = f(讀者, 問句)
        except Exception as e:
            r = f'{名} 例外 {type(e).__name__}'
        if r is None:
            讀者.讀問源 = f'教材·{名}·優先'
            return None
        _簿還原(讀者, 快)
        if r != '不歸':
            return r
    因 = _問(讀者, 問句)
    if not 因 and getattr(讀者, '未接', None):
        快問 = _簿快照(讀者)
        for 名, f in _問讀者們():
            _簿還原(讀者, 快)
            try:
                r = f(讀者, 問句)
            except Exception:
                r = '例外'
            if r is None and (not getattr(讀者, '未接', None)):
                讀者.讀問源 = 名
                return None
        _簿還原(讀者, 快問)
        return None
    if not 因:
        return None
    for 名, f in _問讀者們():
        _簿還原(讀者, 快)
        try:
            r = f(讀者, 問句)
        except Exception as e:
            r = f'{名} 例外 {type(e).__name__}'
        if r is None:
            讀者.讀問源 = 名
            return None
        if isinstance(r, str) and r.startswith('【錢單位混用】'):
            因 = r
            continue
        if 因.startswith('【不支援】') and isinstance(r, str) and (r.startswith('【關係讀錯】') or '沒交代' in r or '【矛盾' in r):
            因 = r if r.startswith('【') else re.search('【矛盾.*', r).group(0) if '【矛盾' in r else f'【關係讀錯】{r}'
    _簿還原(讀者, 快)
    return 因

def _句讀者們():
    global _句讀者快
    if _句讀者快 is None:
        import json
        import importlib
        from pathlib import Path
        夾 = Path(__file__).resolve().parent / '宣告' / '能力卡'
        out = []
        for p in sorted(list(夾.glob('*.json')) + list((夾 / '待切換').glob('*.json')), key=_卡序):
            try:
                c = json.loads(p.read_text(encoding='utf-8'))
                if c.get('讀句函式'):
                    模, 函 = c['讀句函式'].split(':')
                    out.append((c.get('名', p.stem), getattr(importlib.import_module(模), 函)))
            except Exception:
                continue
        _句讀者快 = out
    return _句讀者快

def _率時長段(s: str):
    import 率時長
    d = 率時長._表()
    時, 連 = (d.get('時單位') or [], d.get('率連') or [])
    if not 時 or not 連:
        return None
    時式 = '|'.join(map(re.escape, 時))
    m = re.search('(?P<n>\\$?\\d+(?:\\.\\d+)?)(?: [A-Za-z-]+){0,3}? (?P<rp>(?:' + '|'.join(map(re.escape, 連)) + ') (?P<t>' + 時式 + ') for (?P<m>\\d+|' + '|'.join(率時長._字) + ') (?P<t2>' + 時式 + ')s?)\\b(?! (?:a|an|each|every|per)\\b)', s)
    if not m or m['t'].lower() != m['t2'].lower() or len(_數們(s)) != 2:
        return None
    if not any((_方向().get(w.lower()) for w in re.findall('[A-Za-z]+', s[:m.start('n')]))):
        return None
    別 = d.get('別主詞') or []
    if 別 and re.match('(?i)^(?:(?:then|later|now),?\\s+)?(?:' + '|'.join(map(re.escape, 別)) + ')\\b', s.strip()):
        return None
    return m
_份哨 = F(104723)

def _讀份量句(讀者, i, s):
    import 吸附
    掛 = 吸附.掛份量(s, str(_份哨))
    if 掛 is None:
        return '不歸'
    淨, 份 = 掛
    if 份['代']:
        物 = 讀者.物最近
        前 = (getattr(讀者, '句們', None) or [])[:i][-2:]
        主前 = [re.match('^(\\S+(?: \\S+)?) (?:has|had|have|bought|buys|owns) \\d+(?:\\.\\d+)? ([a-z]+(?: [a-z]+)?)[.]?$', x) for x in 前]
        if len(主前) == 2 and all(主前) and (主前[0][1] == 主前[1][1]) and (主前[0][2] != 主前[1][2]) and re.search(re.escape(主前[0][2]) + ',? and \\d+(?:\\.\\d+)? ' + re.escape(主前[1][2]), getattr(讀者, '原文', '') or ''):
            return f"【規則守門】「{份['文']} them」：前一句同時有 {主前[0][2]} 和 {主前[1][2]}，them 指哪些不明（不猜）"
    else:
        詞 = 份['物'].split()
        物 = next((o for o in ([讀者.物名(份['物'])] if len(詞) == 2 and (讀者.物名(份['物']) or '').startswith(詞[0] + ' ') else []) + [讀者.物名(詞[0])] if 詞 and any((x == o for _, x in 讀者.見))), None) if 詞 else None
    散 = _散群(讀者, 詞[0]) if not 物 and (not 份['代']) and 詞 else None
    if 散:
        物 = 讀者.物名(詞[0])
    if not 物 and (not 份['代']) and 詞 and (詞[0] == 'money') and any((x == 'dollar' for _, x in 讀者.見)):
        物 = 'dollar'
    if not 物:
        return '不歸'
    if 物 == 'dollar':
        淨 = re.sub(str(_份哨) + ' of (?:it\\b|them\\b|(?:the|his|her|their|its|my|our) money\\b)', f'{_份哨} dollars', 淨)
        淨 = re.sub('(dollars) on (?:a |an |the |some |his |her |their )?[a-z ]+(?=[.]?$)', '\\1', 淨)
    簿, t0 = (讀者.簿, 讀者.t)
    持 = {p for p, o in 讀者.見 if o == 物 and p not in (None, '外', '*')}
    物號 = 簿.物號(物)
    人號 = {簿.人號(p): p for p in 持}
    快 = _簿快照(讀者)
    n事 = len(簿.事實)
    末 = dict(getattr(讀者, '末事件', {}) or {})

    def 退():
        _簿還原(讀者, 快)
        讀者.末事件 = 末
        return '不歸'
    分首 = 份['值'] is not None and 份['起'] == 0 and (0 < 份['值'] < 1) and (not re.search('(?i)\\b(?:each|apiece)\\b', s))
    if 份['除'] is not None or 分首:
        if not _讀一句本(讀者, i, s) and (分首 or getattr(讀者, '讀句源', {}).get(i) == '留下句'):
            return None
        退()
    因 = _讀一句本(讀者, i, 淨)
    if 因:
        return 退()
    是哨 = lambda v: isinstance(v, (F, int)) and (not isinstance(v, bool)) and (F(v) == _份哨)
    髒 = lambda v: isinstance(v, (F, int)) and (not isinstance(v, bool)) and (F(v) != _份哨) and (abs(F(v)) >= 50000 or F(v).denominator % 104723 == 0) or (isinstance(v, str) and str(_份哨) in v) or (isinstance(v, (list, tuple)) and any((髒(x) or 是哨(x) for x in v)))
    新 = 簿.事實[n事:]
    if any((髒(v) for f in 新 for v in f[3:])) or any((髒(v) for k, v in 簿.量名.items() if k not in 快[2])):
        return 退()
    _讀跡[i] = (s, f"份量「{份['文']}」＋{(_讀跡.get(i) or (0, '內建句型'))[1]}", [])
    if 份['代'] and 份['值'] == 1 and any((f[0] == '移轉' and f[3] == '外' for f in 新)):
        return 退()
    if len(持) == 1 and any((f[0] == '移轉' and f[3] == '外' and (f[4] in 人號) and 是哨(f[6]) for f in 新)):
        _簿還原(讀者, 快)
        讀者.末事件 = 末
        return f"【規則守門】「{份['文']}」：帳主自己得到自己那批的幾份（bought half of the shells），是說來源還是再多一批，分不清（不猜）"
    出方 = {f[3] for f in 新 if f[0] in ('移轉', '取分') and any((是哨(v) for v in f[5:]))}
    if len(出方) == 1 and '外' not in 出方 and (not 出方 <= set(人號)) and re.search('\\b(?:from|out of) ', 淨):
        誰 = next((k for k, v in 簿.人.items() if v in 出方), '')
        _簿還原(讀者, 快)
        讀者.末事件 = 末
        return f"【規則守門】「{份['文']}」：從 {誰} 拿幾份，{誰} 裡有多少沒寫，算不出是多少（不猜）"
    if 出方 and re.match('(?i)(?:one|1|another|each|every) [a-z]+ ', s):
        return 退()
    if len(出方) > 1 or (出方 and (not 出方 <= set(人號))) or (not 出方 and len(持) != 1 and (not 散)):
        return 退()
    if not 出方 and re.search('\\w', s[:份['起']]) and (not any((f[0] == '移轉' for f in 新))):
        return 退()
    源 = re.search('\\b(?:from|out of) (?:the|a|an|his|her|their|its) ([a-z]+)', 淨)
    if 源 and 出方 and (_幹(源.group(1)) not in {_幹(w) for w in str(人號[next(iter(出方))]).lower().split()}):
        _簿還原(讀者, 快)
        讀者.末事件 = 末
        return f"【規則守門】「{份['文']}」：句裡寫從 {源.group(1)} 拿，讀到的來源卻是 {人號[next(iter(出方))]}（{源.group(1)} 裡有多少沒接上，不猜）"
    主號 = 散 or next(iter(出方 or set(人號)))
    if 份['值'] is not None and 0 < 份['值'] < 1 and any((f[0] in ('移轉', '取分') and len(f) > 5 and (f[5] == 物號) and (主號 in (f[3], f[4])) for f in 簿.事實[:n事])):
        return 退()
    y = 簿.新量名('y')
    簿.量名[y] = None
    簿.量角色[y] = {'句': i, '文': s, '角色': f"份量（{份['文']}）", '由': []}
    簿.事實[n事:] = [tuple((y if j >= 3 and 是哨(v) else v for j, v in enumerate(f))) for f in 新]
    for k, v in list(簿.量名.items()):
        if 是哨(v):
            簿.量名[k] = None
            簿.事實.append(('比較', f'FL{i}.{k}', t0, k, y, 物號, '倍', 1))
    原, ID = (散 or f'{主號}.{物號}@t{t0}', f'FL{i}')
    人號.setdefault(主號, 物)
    if 份['除'] is not None:
        n = 簿.新量名('x')
        簿.量名[n] = 份['除']
        簿.事實.insert(n事, ('加總', ID, t0, 原, [n, y]))
    else:
        簿.事實.insert(n事, ('比較', ID, t0, y, 原, 物號, '倍', _百分式(讀者, 份['文'].rsplit(' ', 1)[0]) or 份['值']))
    簿.行角色[ID] = f'''角色=份量 句{i} "{份['文']}"'''
    移 = len(s) - len(淨)
    for k in [k for k in 簿.數格 if k[0] == i and k not in 快[1]]:
        c = 簿.數格.pop(k)
        if not 是哨(c.get('值')):
            簿.數格[i, k[1] + (移 if k[1] > 份['起'] else 0)] = c
    for x in _數們(s):
        if 份['起'] <= x[0] < 份['迄']:
            簿.數格[i, x[0]] = {'格': n if 份['除'] is not None else y, '值': x[2], '文': x[3], '主': 人號[主號], '物': 物, '角色': '份量'}
    for e in (getattr(讀者, '末事件', None) or {}).values():
        if 是哨(e.get('值')):
            e['值'] = y
    return None

def _讀一句(讀者, i, s):
    r = _讀份量句(讀者, i, s)
    if r != '不歸':
        return r
    mr = _率時長段(s)
    if mr and (not any((f[0] == '量' for f in 讀者.簿.事實))):
        mr = None
    if mr:
        import 率時長
        快 = _簿快照(讀者)
        n事 = len(讀者.簿.事實)
        s2 = s[:mr.start('rp')].rstrip() + s[mr.end('rp'):]
        if not _讀一句本(讀者, i, s2):
            新 = [k for k in range(n事, len(讀者.簿.事實)) if 讀者.簿.事實[k][0] != '量']
            if len(新) == 1 and 讀者.簿.事實[新[0]][0] == '移轉' and isinstance(讀者.簿.事實[新[0]][6], F):
                k = 新[0]
                mw = mr['m'].lower()
                M = F(率時長._字[mw]) if mw in 率時長._字 else F(mw)
                f = 讀者.簿.事實[k]
                讀者.簿.事實[k] = f[:6] + (f[6] * M,)
                讀者.簿.數格[i, mr.start('m')] = {'格': f'重複@{f[1]}', '值': M, '文': mr['m'], '主': '', '物': mr['t'], '角色': '次數'}
                if f[1] in 讀者.簿.行角色:
                    讀者.簿.行角色[f[1]] += f"×{mr['m']}"
                return None
        _簿還原(讀者, 快)
    return _讀一句本(讀者, i, s)
讀跡表: dict = {}
_讀跡: dict = {}

def _讀一句本(讀者, i, s):
    試: list = []
    因 = _讀一句試(讀者, i, s, 試)
    _讀跡[i] = (s, None if 因 else getattr(讀者, '讀句源', {}).get(i) or '內建句型', 試)
    return 因

def _讀一句試(讀者, i, s, 試: list):
    快 = _簿快照(讀者)
    import 教材
    for 名, f in 教材.先讀們():
        try:
            r = f(讀者, i, s)
        except Exception as e:
            r = f'{名} 例外 {type(e).__name__}'
        if r is None:
            讀者.讀句源 = getattr(讀者, '讀句源', {}) | {i: 名}
            return None
        _簿還原(讀者, 快)
        試.append((名, r))
        if isinstance(r, str) and r.startswith('【規則守門】'):
            return r
    因 = _敘(讀者, i, s)
    if not 因:
        return None
    試.append(('內建句型', 因))
    for 名, f in _句讀者們() + 教材.讀者們():
        _簿還原(讀者, 快)
        try:
            r = f(讀者, i, s)
        except Exception as e:
            r = f'{名} 例外 {type(e).__name__}'
        if r is None:
            讀者.讀句源 = getattr(讀者, '讀句源', {}) | {i: 名}
            return None
        試.append((名, r))
    _簿還原(讀者, 快)
    return 因
_非修飾 = {'more', 'fewer', 'less', 'extra', 'additional', 'other', 'of', 'and', 'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'many', 'much', 'times', 'each', 'every', 'per', 'same', 'total', 'whole', 'full', 'new', 'old', 'dozen', 'hundred', 'thousand', 'years', 'year', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'more', 'remaining', 'left', 'different', 'kinds', 'types'}

def _子類表(句們: list[str]) -> dict:
    表 = {}
    for s in 句們:
        for m in re.finditer('\\b\\d+(?:\\.\\d+)?\\s+([a-z]+)\\s+(?:[a-z]+\\s+(?=[a-z]+s\\b))?([a-z]+)\\b', s):
            修, 頭 = (m.group(1), m.group(2))
            if 修 in _非修飾 or 頭 in _非修飾 or (not re.search('s$', 頭)) or (修.endswith('s') and (not 修.endswith('ss'))):
                continue
            表.setdefault(_幹(頭), set()).add(修)
        for m in re.finditer('\\b(?:more|fewer|less|as many) ([a-z]+) ([a-z]+s)\\b[^.?!]*?\\b(?:than|as) (?:(?:he|she|they|it) (?:has|have|had|does|did) )?([a-z]+) ([a-z]+s)\\b', s):
            if _幹(m[2]) == _幹(m[4]) and m[1] != m[3] and (not {m[1], m[3]} & set(_非修飾)):
                表.setdefault(_幹(m[2]), set()).update((m[1], m[3]))
    return {k: v for k, v in 表.items() if len(v) >= 2}
_代名歧義旗: list = []
_剩全旗: list = []

def _真名(p) -> bool:
    import 句子成分 as _成
    p = str(p or '')
    return bool(p) and p[:1].isupper() and _成.是人名(p)

def 讀(q: str):
    _代名歧義旗.clear()
    _剩全旗.clear()
    _讀跡.clear()
    簿, 因 = _讀本(q)
    跡 = dict(_讀跡)
    if 簿 is None and _剩全旗 and (not str(因 or '').startswith('【規則守門】')):
        因 = f'【規則守門】「{_剩全旗[0][:60]}」＝剩下的全移走，整題讀不全就不猜；（讀不出：{因}）'
    if 簿 is None and _代名歧義旗 and (not str(因 or '').startswith('【規則守門】')):
        因 = f'【規則守門】代名詞指誰不明：{_代名歧義旗[0]}；（讀不出：{因}）'
    if 簿 is None:
        讀跡表[str(因 or '')] = 跡
    return (簿, 因)

def _分類延續(讀者):
    簿, T = (讀者.簿, getattr(讀者, 't', 0))
    if not T:
        return
    for f in list(簿.事實):
        if f[0] != '加總' or f[2] >= T or (not str(簿.行角色.get(f[1], '')).startswith('角色=分類加總')):
            continue
        全, 部們 = (f[3], f[4])
        if not isinstance(全, str) or '@' in 全 or '.' not in 全 or any(('@' in str(p) or '.' not in str(p) for p in 部們)):
            continue
        人, 全物 = 全.split('.', 1)
        部物 = {str(p).split('.', 1)[1] for p in 部們 if str(p).split('.', 1)[0] == 人}
        if len(部物) != len(部們):
            continue
        動物 = {g[5] for g in 簿.事實 if g[0] in ('移轉', '取分') and g[2] > f[2] and (人 in (g[3], g[4]))}
        if 全物 in 動物 and 動物 & 部物:
            return '【規則守門】分類後全類跟子類都有變動（全類的變動屬哪一類不知道），子類比例算不定（不猜）'
        if not 動物 or 全物 in 動物 or (not 動物 <= 部物):
            continue
        for g in [g for g in 簿.事實 if g[0] in ('移轉', '取分') and g[2] > f[2] and (人 in (g[3], g[4])) and (g[5] in 部物)]:
            ID = f'{g[1]}全'
            if any((h[1] == ID for h in 簿.事實)):
                continue
            量 = g[6]
            if g[0] == '取分':
                量 = 簿.新量名('子類取量')
                簿.量名[量] = None
                簿.事實.append(('比較', ID + 'q', g[2], 量, f'{人}.{g[5]}@t{g[2] - 1}', g[5], '倍', g[6]))
                簿.行角色[ID + 'q'] = f'角色=子類取分量 t{g[2]}'
            簿.事實.append(('移轉', ID, g[2], g[3], g[4], 全物, 量))
            簿.行角色[ID] = f'角色=分類全類跟著變 t{g[2]}'

def _讀本(q: str):
    q = _速率縮寫問(q)
    簿, 因 = _逐句讀(q)
    if 簿 is not None:
        return (簿, 因)
    整簿, 整因 = _整題讀(q)
    return (整簿, 整因) if 整簿 is not None or 整因 != '不歸' else (簿, 因)

def _整題讀(q: str):
    句們 = _句們(q)
    import 數謎
    讀者 = _讀者()
    因 = 數謎.讀(讀者, 題文正規.切句(q.strip()))
    if 因 is None:
        讀者.簿.整題讀 = '數謎'
        return (讀者.簿, None)
    if 因 != '不歸':
        return (None, 因)
    import 生產時段
    讀者 = _讀者()
    if 生產時段.讀(讀者.簿, q):
        return (讀者.簿, None)
    import 時刻帳
    讀者 = _讀者()
    因 = 時刻帳.讀(讀者, q)
    if 因 is None:
        讀者.簿.整題讀 = '時刻帳'
        return (讀者.簿, None)
    import 活動時長
    讀者 = _讀者()
    因 = 活動時長.讀(讀者, q)
    if 因 is None:
        讀者.簿.整題讀 = '活動時長'
        return (讀者.簿, None)
    if 因.startswith('【規則守門】'):
        return (None, 因)
    import 圖形
    讀者 = _讀者()
    因 = 圖形.讀(讀者, q)
    if 因 is None:
        讀者.簿.整題讀 = '圖形'
        return (讀者.簿, None)
    if 因.startswith('【規則守門】'):
        return (None, 因)
    import 比率平均
    讀者 = _讀者()
    因 = 比率平均.讀(讀者, 句們)
    if 因 is None:
        return (讀者.簿, None)
    if 因 != '不歸':
        return (None, 因)
    import 整體部分
    讀者 = _讀者()
    因 = 整體部分.讀(讀者, 句們)
    if 因 is None:
        讀者.簿.整題讀 = '整體部分'
        return (讀者.簿, None)
    if 因 != '不歸':
        return (None, 因)
    return (None, '不歸')

def _逐句讀(q: str):
    句們 = _句們(q)
    if len(句們) == 1:
        import 問句操作
        讀者 = _讀者()
        因 = 問句操作.讀算式(讀者, 句們[0])
        if 因 is None:
            return (讀者.簿, None)
        if 因 != '不歸':
            return (None, f'{因}：{句們[0][:80]}')
    _祈使問 = bool(句們 and re.match('(?i)^(?:find|calculate|compute|determine)\\b', 句們[-1].strip()))
    if not 句們 or (not 句們[-1].endswith('?') and (not _祈使問)) or (len(句們) < 2 and (not _祈使問)):
        return (None, '【不支援】沒有問句')
    import 圖形關係
    讀者 = _讀者()
    因 = 圖形關係.讀(讀者, 句們)
    if 因 is None:
        讀者.簿.整題讀 = '圖形關係'
        return (讀者.簿, None)
    if 因 != '不歸':
        return (None, 因)
    import 槽位模擬
    讀者 = _讀者()
    因 = 槽位模擬.讀(讀者, 句們)
    if 因 is None:
        return (讀者.簿, None)
    if 因 != '不歸':
        return (None, 因)
    讀者 = _讀者()
    讀者.子類 = _子類表(句們)
    讀者.原文 = q
    讀者.句們 = 句們
    讀者.問年 = bool(re.search('(?i)\\bhow old\\b|\\bhow many years\\b[^?]*\\b(?:old|ages?|age)\\b', 句們[-1]))
    import 圖形
    圖句 = 圖形關係.認領(讀者, 句們)
    if isinstance(圖句, str):
        return (None, 圖句)
    圖句 = 圖句 or 圖形.認領(讀者, 句們)
    for i, s in enumerate(句們[:-1]):
        if i in 圖句:
            continue
        因 = _讀一句(讀者, i, s)
        if 因:
            return (None, f'{因}：{s[:80]}')
    import 世界事實 as _世
    _世.末量接帳(讀者)
    _世.懸空接起始(讀者)
    import 容器帳
    因 = 容器帳.接(讀者, 句們)
    if 因:
        return (None, 因)
    因 = _讀問(讀者, 句們[-1])
    if 因:
        return (None, f'{因}：{句們[-1][:80]}')
    import 教材
    因 = 教材.收尾(讀者)
    if 因:
        return (None, 因)
    因 = _分類延續(讀者)
    if 因:
        return (None, 因)
    mq = re.search('(?i)\\bhow many (?:[a-z-]+ ){0,2}?([a-z]+)\\b', 句們[-1])
    if mq and 讀者.容器:
        問物 = _幹(mq.group(1))
        率號 = {str(x) for f in 讀者.簿.事實 if f[0] == '率' for x in f[3:]}
        for (p0, c), x in 讀者.容器.items():
            號c = 讀者.簿.物號(c)
            if x == 問物 and (not any((r == 號c or r.endswith('.' + 號c) for r in 率號))):
                return (None, f'【漏讀】{c} 裝的 {x} 每個幾個沒說（N 容器 of X 沒給每容器件數）')
    給 = sum((len([x for x in _數們(s) if not re.match('\\s*times\\b', s[x[1]:])]) for s in 句們[:-1]))
    登 = len([k for k, c in 讀者.簿.數格.items() if k[0] >= 0 and c.get('角色') != '比較倍'])
    if 給 != 登:
        return (None, f'【漏讀】題給數 {給} 個，只登記 {登} 個')
    if getattr(讀者, '未接', None):
        return (None, f'【漏讀】率量沒接到帳或問句：{sorted(讀者.未接)[:4]}')
    讀者.簿.無起始0 = set(讀者.簿.物.values())
    因 = _指回帳主核對(讀者.簿, 句們) or 角色核對(讀者.簿, 句們) or _孤立事件核對(讀者.簿, 句們)
    if 因:
        return (None, 因)
    return (讀者.簿, None)
_缺哨 = F(104729)
_缺問: dict = {}
_缺問標 = '缺問'

def _詞形們(w: str) -> set:
    w = w.lower()
    try:
        import 概念詞
        return {w} | set(概念詞.詞形(w)) | {x for x in _方向() if w in set(概念詞.詞形(x))}
    except Exception:
        return {w}

def _問缺量(問句: str) -> bool:
    m = re.match('(?i)^how many (?:[a-z-]+ ){0,3}?[a-z]+ (?P<r>.+?)\\s*\\?$', 問句.strip())
    if not m:
        return False
    r, 句 = (m['r'], _缺問['句'])
    if _缺問['起']:
        if re.search('\\b' + _起詞, r, re.I) or re.search('\\b' + _句尾起 + '\\s*$', r, re.I):
            return True
        mb = re.search('(?i)\\bbefore (?:the|that|this) (?:[a-z]+ )?(?P<n>[a-z]+)$', r)
        return bool(mb) and re.search('(?i)\\b' + re.escape(mb['n']) + '\\b', _缺問.get('後', '')) is not None
    句詞 = {w.lower() for w in re.findall('[A-Za-z]+', 句)}
    向 = {w: v for w, v in (_不及物式() or ('', '', {}))[2].items() if ' ' not in w} | _方向()
    句動 = {w for w in 句詞 if 向.get(w) in ('得', '失')}
    詞們 = re.findall('[A-Za-z]+', r)
    for i, w in enumerate(詞們):
        if 向.get(w.lower()) in ('得', '失') and _詞形們(w) & set().union(*(_詞形們(x) for x in 句動 or {''})):
            尾 = ' '.join(詞們[i + 1:]).lower()
            片 = re.search('\\b(?:in|on|at|during|after|before|by) (?:the )?[a-z]+(?: [a-z]+)?$', 尾)
            return not 片 or 片.group(0) in ' '.join(re.findall('[a-z]+', 句.lower()))
    句小, r小 = (' '.join(re.findall('[a-z]+', 句.lower())), ' '.join((w.lower() for w in 詞們)))
    片語 = [w for w in (_不及物式() or ('', '', {}))[2] if ' ' in w]
    for p in 片語:
        mp = re.search('\\b' + re.escape(p) + '\\b', r小)
        if mp and any((q.split(' ', 1)[1] == p.split(' ', 1)[1] and _詞形們(q.split()[0]) & _詞形們(p.split()[0]) and re.search('\\b' + re.escape(q) + '\\b', 句小) for q in 片語)):
            片 = re.search('\\b(?:in|on|at|during|after|before|by) (?:the )?[a-z]+(?: [a-z]+)?$', r小[mp.end():].strip())
            return not 片 or 片.group(0) in 句小
    return False

def 讀缺量(q: str, 原: str | None=None):
    import 問句讀法
    不定 = (問句讀法.載().get('模糊量詞') or {}).get('不定量') or []
    句們 = _句們(q)
    if not 不定 or len(句們) < 2 or str(_缺哨) in q:
        return (None, '不歸')
    _不定核 = '|'.join(map(re.escape, sorted(不定, key=len, reverse=True)))
    樣 = re.compile('(?i)\\b(?:' + _不定核 + ')(?:(?=\\s+(?:of\\s+(?:his|her|their|its|my|our|the|those|these|them)\\b|(?!of\\b|other\\b)(?:[a-z-]+\\s+)?[a-z]+s\\b))|(?=\\s*[.,;!?]|\\s+(?:away|back|to)\\b))')
    改, 次 = ([], 0)
    for s in 句們[:-1]:
        s2, n = 樣.subn(f'{_缺哨}', s)
        改.append(s2)
        次 += n
    if not 次:
        return (None, '不歸')
    if 原 is not None and sum((len(樣.findall(s)) for s in _句們(原)[:-1])) != 次:
        return (None, '不歸')
    缺句 = [i for i, (a, b) in enumerate(zip(改, 句們)) if a != b]
    if 次 == 1:
        _缺問.update({'句': 改[缺句[0]], '後': ' '.join(改[缺句[0] + 1:]), '起': 缺句[0] == 0 and (not any((_方向().get(w.lower()) in ('得', '失') for w in re.findall('[A-Za-z]+', 改[0]))))})
    try:
        簿, 因 = 讀(' '.join(改 + 句們[-1:]))
    finally:
        _缺問.clear()
    if 簿 is None:
        return (None, 因)
    問缺 = 簿.問 == _缺問標
    if getattr(簿, '候選組們', None):
        return (None, '【不支援】缺量題讀出多組候選')

    def _衍生(v):
        return isinstance(v, (F, int)) and F(v) != _缺哨 and (abs(F(v)) >= 10000 or F(v).denominator % 104729 == 0)
    換, 事們, 缺名們 = (0, [], [])
    for f in 簿.事實:
        新 = list(f)
        for i, v in enumerate(f):
            if i < 3 or not isinstance(v, (F, int)) or isinstance(v, bool):
                continue
            if F(v) == _缺哨:
                名 = 簿.新量名('x')
                簿.量名[名] = None
                簿.量角色[名] = {'句': -1, '文': '', '角色': '缺量', '由': []}
                新[i] = 名
                換 += 1
                缺名們.append(名)
            elif _衍生(v):
                return (None, '【不支援】缺量被算進別的數（占位數衍生），讀不準')
        事們.append(tuple(新))
    for n, v in list(簿.量名.items()):
        if isinstance(v, (F, int)) and (not isinstance(v, bool)) and (F(v) == _缺哨):
            簿.量名[n] = None
            簿.量角色[n] = dict(簿.量角色.get(n) or {}, 角色='缺量')
            換 += 1
            缺名們.append(n)
        elif _衍生(v):
            return (None, '【不支援】缺量被算進別的數（占位數衍生），讀不準')
    if 換 != 次:
        return (None, f'【漏讀】缺量片語 {次} 個，帳上接到 {換} 個')
    簿.事實 = 事們
    if 問缺:
        if len(缺名們) != 1:
            return (None, f'【關係讀錯】問缺量那一格，帳上缺量格不是恰好一個（{len(缺名們)}）')
        簿.問 = 缺名們[0]
    for n, 角 in 簿.量角色.items():
        if 角.get('角色') == '缺量' and hasattr(簿, '量註'):
            簿.量註[n] = '缺量'
    for c in 簿.數格.values():
        if c.get('值') == _缺哨:
            c['文'] = '缺量'
    return (簿, None)

def 讀不出的句(q: str) -> list[tuple[str, str]]:
    句們 = _句們(q)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return [(句們[-1] if 句們 else q, '【不支援】沒有問句')]
    讀者, 壞 = (_讀者(), [])
    讀者.子類 = _子類表(句們)
    讀者.原文 = q
    讀者.句們 = 句們
    讀者.問年 = bool(re.search('(?i)\\bhow old\\b|\\bhow many years\\b[^?]*\\b(?:old|ages?|age)\\b', 句們[-1]))
    for i, s in enumerate(句們[:-1]):
        因 = _讀一句(讀者, i, s)
        if 因:
            壞.append((s, 因))
    因 = _讀問(讀者, 句們[-1])
    if 因:
        壞.append((句們[-1], 因))
    return 壞
