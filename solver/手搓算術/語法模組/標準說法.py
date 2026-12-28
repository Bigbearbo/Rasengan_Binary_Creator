# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction
import re
from pathlib import Path
import 螺旋語 as 語
_規則 = [dict(r, 式=re.compile(r['式']), 問不含=re.compile(r['問不含'], re.I) if r.get('問不含') else None, 問含=re.compile(r['問含'], re.I) if r.get('問含') else None, 題式=re.compile(r['題式'], re.M) if r.get('題式') else None) for r in json.loads((Path(__file__).resolve().parent / '標準說法.json').read_text(encoding='utf-8'))['規則']]

def _三單(動: str) -> str:
    import 詞形
    原 = 詞形.動詞原形(動)
    if 原 and 原 != 動:
        return 動
    return 詞形._取預設庫().第三稱(動)

def _代名是主詞(句: str) -> bool:
    代 = re.search('\\b(he|she)\\b', 句)
    人們 = [w for w in dict.fromkeys(re.findall('\\b[A-Z][a-z]+\\b', 句)) if w not in ('Before', 'After')]
    if not 代 or len(人們) < 2:
        return True
    import 每句出事實
    性 = [每句出事實._人性別(p) for p in 人們]
    要 = 'm' if 代[1] == 'he' else 'f'
    return 性[0] == 要 and all((s and s != 要 for s in 性[1:]))

def _另一人(題: str, 甲們) -> str | None:
    import 句子成分
    人 = {w for s in re.split('(?<=[.!?])\\s+', 題)[:-1] if (w := (re.match('[A-Z][a-z]+\\b', s) or [''])[0]) and 句子成分.是人名(w)}
    別 = 人 - set(甲們)
    return 別.pop() if len(人) == 2 and len(別) == 1 else None

def _換一句(句: str, 問: str, 題: str=''):
    for r in _規則:
        m = re.search('(?i)' + r['式'].pattern, 句) if r.get('中') else r['式'].match(句)
        if not m or (r['問不含'] and r['問不含'].search(問)) or (r['問含'] and (not r['問含'].search(問))):
            continue
        題m = r['題式'].search(題) if r['題式'] else None
        if r['題式'] and (not 題m):
            continue
        if not r.get('不看是誰') and (not _代名是主詞(句)):
            continue
        另 = _另一人(題, m.groups()) if '{另人}' in r['換'] else None
        if '{另人}' in r['換'] and (not 另):
            continue
        import 詞形

        def 填(x):
            種, 號 = (x[1], x[2])
            字 = 另 if 號 == '另人' else m[int(號)] if 號.isdigit() else 題m[號]
            if 種 == '要':
                return f' to {字}' if 字 else ''
            if 種 == '主':
                return {'his': 'he', 'her': 'she'}[字.lower()]
            if 種 == '分':
                return str(Fraction(字.rstrip('%')) / (100 if 字.endswith('%') else 1))
            if 種 == '複':
                return {'foot': 'feet', 'inch': 'inches'}.get(字, 字 if 字.endswith('s') else 字 + 's')
            return 詞形.幹(字) or 字 if 種 == '單' else _三單(字) if 種 == '三單' else 字[:1].upper() + 字[1:] if 種 == '大' else 字[:1].lower() + 字[1:] if 種 == '小' else 字
        新 = re.sub('\\{(單|三單|複|大|小|分|主|要)?(\\d|[^\\d{}]+)\\}', 填, r['換'])
        if r.get('中'):
            新 = 句[:m.start()] + (新[:1].upper() + 新[1:] if m[0][:1].isupper() else 新) + 句[m.end():]
            if r['式'].search(新):
                return (_換一句(新, 問, 題)[0], r['狀態'])
        return (新, r['狀態'])
    return (句, None)

def 換(信: str) -> str:
    _, 行們 = 語.拆信(信)
    if 語.取(行們, '不懂'):
        return 信
    句們 = re.split('(?<=[.!?])\\s+', ' '.join(語.取(行們, '文')).strip())
    出, 掛們 = ([], [])
    for i, 句 in enumerate(句們, 1):
        新, 狀 = _換一句(句, 句們[-1], ' '.join(句們))
        for _ in range(2):
            再, 狀2 = _換一句(新, 句們[-1], ' '.join(句們)) if 狀 and 狀.startswith('說法') else (新, None)
            if not 狀2 or 再 == 新:
                break
            新 = 再
        出.append(新)
        if 狀:
            掛們.append(語.行('掛', f'句{i}', 句.split()[0], 狀, 句))
    return 語.組信([語.行('文', ' '.join(出)), *[x for x in 行們 if 語.種類(x) != '文'], *掛們]) if 掛們 else 信
_清 = json.loads((Path(__file__).resolve().parent / '標準說法.json').read_text(encoding='utf-8')).get('買賣清單') or {}

def _清單式():
    或 = lambda k: '|'.join(sorted(map(re.escape, _清[k]), key=len, reverse=True))
    錢 = '(?:\\$ ?(?P<p{0}>\\d[\\d,]*(?:\\.\\d+)?)|(?P<d{0}>\\d+(?:\\.\\d+)?) dollars)'
    每 = '(?:' + 或('每個') + '|(?:per|a|an) (?P<u{0}>[a-z]+))'
    價 = '(?:(?P<前>each|each of which) )?(?:(?:' + 或('價錢引') + ') )?' + 錢.format(1) + '(?P<後> ' + 每.format(1) + ')?'
    return (re.compile("^(?P<n>\\d+|an?|one) (?P<o>(?:[a-z][a-z'-]*\\s)*?[a-z][a-z'-]*),? " + 價 + '$', re.I), re.compile('^(?P<頭>(?:(?![A-Z][a-z]*ing\\b)[A-Z][^,$\\d:]*, )?)(?P<主>(?:[A-Z][a-z]+|(?:The|A|An|His|Her|Their|My) [a-z]+(?: [a-z]+)?|he|she|they|the [a-z]+))(?P<去> (?:went|goes|stopped|walked|drove) [a-z ]+? and)? (?P<動>(?:(?:' + 或('前動') + ') )?(?:' + 或('動詞') + '))(?: [a-z ]+:)? (?P<單>(?:\\d|an? |one ).*?)(?P<尾> (?:at|from|in) (?:the|a|an|his|her|their) [a-z]+(?: [a-z]+)?)?\\.$'))
_項式, _句式 = _清單式() if _清 else (None, None)

def _讀項(段: str):
    m = _項式.match(段.strip())
    if not m or set(m['o'].lower().split()) & set(_清['物不含']):
        return None
    n = 1 if m['n'].lower() in ('a', 'an', 'one') else int(m['n'])
    每 = bool(m['前'] or m['後'])
    if m['u1']:
        import 詞形
        if (詞形.幹(m['u1']) or m['u1']) not in {詞形.幹(w) or w for w in m['o'].lower().split()[:1] + m['o'].lower().split()[-1:]}:
            return None
    if n != 1 and (not 每):
        return None
    單 = f"per {m['u1']}" if m['u1'] and ' ' in m['o'] and _度量(m['u1']) else 'each'
    return (n, m['o'], f"{m['p1'] or m['d1']} {單}", n > 1 and bool(re.search(' (?:at|for) \\$\\d\\S* (?:each|per [a-z]+)$', 段)))

def _度量(w: str) -> bool:
    import 單位換算
    u = 單位換算.單位(w)
    return bool(u) and (not any((k in u.dim for k in ('個數', '貨幣'))))

def _切項(單: str) -> list[str]:
    return [x for x in re.split('(?:,\\s*(?:and|plus|as well as|along with)\\s+|,\\s*|\\s+(?:and|plus|as well as|along with)\\s+)(?=(?:\\d|an? |one )(?!\\d*\\s*dollars))', 單) if x]
_花頭 = re.compile('^(?P<頭>(?:(?![A-Z][a-z]*ing\\b)[A-Z][^,$\\d:]*, )?)(?P<主>[A-Z][a-z]+|he|she|they)(?P<去>)(?: also| then)? (?:' + '|'.join(_清.get('花在') or ['spent']) + ') (?:an (?:extra|additional) )?(?P<單>\\$.*)(?P<尾>)\\.$')
_花項 = re.compile("^\\$(\\d[\\d,]*(?:\\.\\d+)?) (?:on|for) (?:each of (\\d+) |(?:an?|the|some|his|her|their) )?([a-z][a-z' -]*)$")

def _讀花費(句: str, 問: str):
    m = _花頭.match(句)
    if not m or not re.search(_清['花費問'], 問, re.I) or re.search(_清['花費問不含'], 問, re.I):
        return (None, None)
    項 = []
    for x in re.split('(?:,\\s*(?:and\\s+)?|\\s+and\\s+)(?=\\$)', m['單']):
        k = _花項.match(x)
        if not k or set(k[3].split()) & set(_清['物不含']) or re.search(f'\\b{re.escape(k[3].split()[-1])}\\b', 問, re.I):
            return (None, None)
        項.append((int(k[2] or 1), k[3], f'{k[1]} each', False))
    return (m, 項)

def _幹(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def _簡名(o: str, 題: str) -> str:
    前 = o.split(' of ')[0]
    if ' of ' in o and _度量(前.split()[-1]):
        return o
    頭 = 前.split()[-1].split('-')[-1]
    if 頭 == o:
        return o
    餘 = [_幹(w) for w in re.findall('[A-Za-z]+', 題.replace(o, ' ', 1))]
    去 = {_幹(w) for w in re.findall('[a-z]{3,}', o)} - {_幹(頭)}
    return o if _幹(頭) in 餘 or 去 & set(餘) else 頭

def 買賣清單(題: str) -> str:
    if not _清 or not re.search('\\$ ?\\d|\\d dollars', 題):
        return 題
    片 = re.split('((?<=[.!?])\\s+)', 題)
    讀們 = {}
    import 共用線_名目
    for i in range(0, len(片), 2):
        if 共用線_名目.讀句(片[i]):
            continue
        m = _句式.match(片[i])
        項 = m and [_讀項(x) for x in _切項(m['單'])]
        if not m:
            m, 項 = _讀花費(片[i], 片[-1])
        if 項 and all(項):
            讀們[i] = (m, 項)
    總項 = sum((len(項) for _, 項 in 讀們.values()))
    for i, (m, 項) in 讀們.items():
        if 總項 < 2 and 項[0][0] == 1:
            continue
        if '動' in m.re.groupindex and all((n == 1 for _, 項2 in 讀們.values() for n, *_ in 項2)):
            continue
        名們 = [_簡名(o, 題) for _, o, _, _ in 項]
        if all((x[3] for x in 項)) and len(項) <= 2 and (名們 == [x[1] for x in 項]):
            continue
        動 = m['動'] if '動' in m.re.groupindex else 'bought'
        主, 頭 = (m['主'], m['頭'])
        尾 = (m['尾'] or '').strip()
        if 尾 and (not 頭):
            頭 = 尾[0].upper() + 尾[1:] + ', '
        小 = 主 if ' ' not in 主 and 主.lower() not in ('he', 'she', 'they') else 主[0].lower() + 主[1:]
        大 = 主[0].upper() + 主[1:]
        句們 = [f"{大}{m['去'][:-4]}."] if m['去'] else []
        for k, ((n, _, p, _), o) in enumerate(zip(項, 名們)):
            句們.append(f'{(頭 + 小 if 頭 and (not k) else 大)} {動} {n} {o} at ${p}.')
        片[i] = ' '.join(句們)
    return ''.join(片)
_佔 = json.loads((Path(__file__).resolve().parent / '標準說法.json').read_text(encoding='utf-8')).get('佔比') or {}
_份 = '(?:\\d+(?:\\.\\d+)?(?:%| percent)|\\d+/\\d+|(?:an? |one[ -]|two[ -]|three[ -]|four[ -]|five[ -]|seven[ -])(?:half|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)|half)'
_眾 = '(?:[a-z-]+ ){0,2}?(?:[a-z]+s|people|children|men|women|[a-z]*fish|sheep|deer|cattle)'
_前副 = '(?:(?:only|just|about|exactly) )?'
_有 = '(?:' + '|'.join(_佔.get('有') or ['has']) + ')'
_拆整體 = [(re.compile(式), 換) for 式, 換 in ((f'^(?P<f>(?i:{_份})) of (?:the|those|these|its|all|all the) (?P<n>\\d+) (?P<x>{_眾}) (?P<p>(?!of\\b|and\\b|or\\b|per\\b).+)\\.$', 'There are {n} {x}. {F} of the {x} {p}.'), (f'^(?:Of|Out of|Among|From|From among) (?:the |a total of |an? [a-z]+ of |a group of )?(?P<n>\\d+) (?P<x>{_眾}),? {_前副}(?P<f>{_份})(?: of (?:them|the [a-z]+))? (?P<p>(?!of\\b|and\\b|as\\b).+)\\.$', 'There are {n} {x}. {F} of the {x} {p}.'), (f'^In (?:a|the|an) (?P<w>[a-z]+) (?:of|with) (?P<n>\\d+) (?P<x>{_眾}), {_前副}(?P<f>{_份})(?: of (?:them|the [a-z]+))? (?P<p>(?!of\\b|and\\b|as\\b).+)\\.$', 'There are {n} {x}. {F} of the {x} {p}.'), (f'^(?P<s>[A-Z][^,.\\d]*?) (?P<v>{_有}|[Tt]here (?:are|were)) (?:a total of )?(?P<n>\\d+) (?P<x>{_眾})(?P<w> (?:in|at|on) (?:the|a|an|his|her|their) [a-z]+)?,? (?:and |with )?{_前副}(?P<f>{_份}) of (?:whom|which|them) (?P<p>.+)\\.$', '{s} {v} {n} {x}{w}. {F} of the {x} {p}.'), (f'^(?P<h>There (?:are|were)) (?:a total of )?(?P<n>\\d+) (?P<x>{_眾})(?P<w> (?:in|at|on) (?:the|a|an|his|her|their) [a-z]+)?,? (?:and |with )?{_前副}(?P<f>{_份}) of (?:whom|which|them) (?P<p>.+)\\.$', '{h} {n} {x}{w}. {F} of the {x} {p}.'), (f'^(?P<s>[A-Z][a-z]+) (?P<v>[a-z]+(?: away)?) (?P<f>{_份}) of (?:his|her|their|the) (?P<n>\\d+) (?P<x>{_眾})(?P<z> (?:to|for|on|at|in|with) [^,\\d]+)?\\.$', '{s} has {n} {x}. {s} {v} {f} of the {x}{z}.'), (f'^(?P<s>[A-Z][a-z]+) (?P<v>spent|spends|gave|gives|saved|saves|used|uses|lost|loses|donated|donates) (?P<f>{_份}) of (?:his|her|their) \\$(?P<n>\\d+(?:\\.\\d+)?)(?P<z> (?:to|for|on|at|in) [^,\\d]+)?\\.$', '{s} has ${n}. {s} {v} {f} of the money{z}.'))]
_兩份 = re.compile(f'^(?P<f>{_份}) of the (?P<x>{_眾}) (?P<p>(?!of\\b)[^,\\d%$]+?)(?:,? (?:and|while|but)|,) (?P<g>{_份})(?: of (?:them|the (?P=x)))? (?P<r>(?!of\\b)[^,\\d%$]+)\\.$', re.I)
_份句 = re.compile(f'^(?P<f>{_份}) of (?P<t>the|them|these|those)(?: (?P<x>{_眾}))? (?P<p>.+)\\.$', re.I)
_問怎樣 = re.compile(f'^How many (?:of (?:the |these |those )?)?(?P<x>them|{_眾}) (?P<p>.+)\\?$')

def _怎樣(p: str):
    字 = p.lower().split()
    if re.search('[\\d%$,]', p) or set(字) & set(_佔['怎樣不含']):
        return None
    否 = bool(re.search("\\b(?:not|n't|never)\\b|n't\\b", p.lower()))
    import 詞形
    根 = [詞形.動詞原形(w) or 詞形.幹(w) or w for w in 字 if w not in _佔['怎樣虛字'] and (not w.endswith("n't"))]
    return (否, 根) if 根 else None

def 佔比(題: str) -> str:
    if not _佔 or not re.search(f'(?i)\\b{_份}', 題):
        return 題
    句們 = re.split('(?<=[.!?])\\s+', 題.strip())
    if len(句們) < 2:
        return 題
    if not _問得到(句們):
        return 題
    出, 動過 = ([], False)
    for i, s in enumerate(句們[:-1]):
        別句 = ' '.join(句們[:i] + 句們[i + 1:])
        for 式, 換 in _拆整體:
            m = 式.match(s)
            if m and (not re.search(_佔['拆不含'], s, re.I)) and (not re.search(f"(?<![\\d.]){m['n']}(?![\\d.]*\\d)", 別句)):
                g = {k: v or '' for k, v in m.groupdict().items()}
                g['F'] = g['f'][:1].upper() + g['f'][1:]
                if 'p' in g:
                    g['p'] = re.sub('^being ', 'are ', g['p'])
                出 += re.split('(?<=[.])\\s+', 換.format(**g))
                動過 = True
                break
        else:
            出.append(s)
    句 = []
    for s in 出:
        m = _兩份.match(re.sub('^(?:Exactly|Only|About|Just) (?=\\S+ of |half )', '', s, flags=re.I))
        兩 = m and _怎樣(m['p']) and _怎樣(m['r']) and (not re.search(_佔['拆不含'], s, re.I))
        句 += [f"{m['f']} of the {m['x']} {m['p']}.", f"{m['g'][:1].upper() + m['g'][1:]} of the {m['x']} {m['r']}."] if 兩 else [s]
    動過 |= len(句) != len(出)
    出 = 句
    新 = _貼標(出, 句們[-1])
    return 新 or (' '.join(出 + 句們[-1:]) if 動過 else 題)

def _問得到(句們: list[str]) -> bool:
    m = re.match('^How many (?:of the [a-z]+ are )?([a-z]+)(?: are (?:there|in|on|at)\\b[^?]*)?\\?$', 句們[-1])
    if not m:
        return True
    import 英文讀解_代指段
    問, 身 = (m[1], set(re.findall('[a-z]+', ' '.join(句們[:-1]).lower())))
    return 問 in 身 or any((w in 身 for w in 英文讀解_代指段._二分名詞對().get(問, ((), ()))[1]))

def _貼標(身: list[str], 問: str) -> str | None:
    問 = re.sub(f'^What (?:is|was) the number of ({_眾}) (?:who|that|which) ', 'How many \\1 ', 問)
    問 = re.sub('^How many of the ([a-z]+) (are|were) (boys|girls|men|women)\\?$', 'How many \\3 are there?', 問)
    mq = _問怎樣.match(問)
    q = mq and _怎樣(mq['p'])
    類問 = re.match('^How many [a-z]+ are (?:there|in (?:the|this) [a-z]+)\\?$', 問)
    整 = [(i, m) for i, s in enumerate(身) if (m := re.match(f'^(?:There (?:are|were)|[A-Z][^,.\\d]*? {_有}) (?:a total of )?(\\d+) ({_眾})(?: (?:in|at|on) (?:the|a|an|his|her|their) [a-z]+(?: [a-z]+)?)?\\.$', s))]
    if not (q or 類問) or len(整) != 1:
        return None
    i0, m0 = 整[0]
    眾 = m0[2]
    別數 = any((re.search('\\d', s) for j, s in enumerate(身) if j != i0 and (not _份句.match(s))))
    if 類問 and (not (mq and mq['x'] == 眾)):
        類 = [m for s in 身 if (m := _份句.match(s)) and re.fullmatch('(?:are|were) [a-z]+', m['p']) and (m['x'] in (None, 眾))]
        if 別數 or len(類) != 1 or (not 身[i0].startswith('There ')) or (sum((bool(_份句.match(s)) for s in 身)) != 1):
            return None
        return ' '.join([*身[:i0], f'A group has {m0[1]} {眾}.', *身[i0 + 1:], 問])
    if not q:
        return None
    if mq['x'] not in ('them', 眾, 眾.split()[-1]):
        return None
    中, 份們 = ([], [])
    for i, s in enumerate(身):
        m = _份句.match(s)
        if not m:
            continue
        if m['x'] and m['x'] not in (眾, 眾.split()[-1]):
            return None
        k = _怎樣(m['p'])
        if not k:
            return None
        份們.append((i, m, k))
        if k[1] == q[1] or (len(q[1]) > 1 and k[1][:1] == q[1][:1] and (set(q[1]) <= set(k[1]))):
            中.append((i, m, k))
    if len(中) != 1 or 中[0][0] < i0:
        return None
    i, m, k = 中[0]
    if 別數:
        return None
    名 = lambda 根: re.sub('s$', 'sx', 'z' + re.sub('[^a-z]', '', ''.join(根)))
    標, 頭 = (名(q[1]), 眾.split()[-1])
    身 = list(身)
    身[i0] = f'A group has {m0[1]} {頭}.'
    前 = ''
    for j, mj, kj in 份們:
        底 = f'{前} {頭}' if 前 and mj['t'].lower() == 'them' else 頭
        前 = 標 if j == i else ('not' if kj[0] else '') + 名(kj[1])
        身[j] = f"{mj['f'][:1].upper() + mj['f'][1:]} of the {底} are {前}."
    return ' '.join(身 + [f"How many {('not' if q[0] != k[0] else '')}{標} {頭} are there?"])
_差 = json.loads((Path(__file__).resolve().parent / '標準說法.json').read_text(encoding='utf-8')).get('差量') or {}
_差或 = lambda k: '(?:' + '|'.join(sorted(_差.get(k) or ['x'], key=len, reverse=True)) + ')'
_幾 = '(?P<n>\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'
_比 = f"(?P<比>{_差或('多')}|{_差或('少')})"
_量 = _差或('量名')
_過 = _差或('超過')
_是 = '(?:is|was|are|were)'
_人 = '[A-Z][a-z]+'
_甲 = '(?P<a>(?:[a-z-]+ ){0,2}?(?:[a-z]+s|people|children|men|women|[a-z]*fish|sheep|deer|cattle))'
_乙 = _甲.replace('<a>', '<b>')
_擁 = _差或('擁有')
_定 = '(?:the |his |her |their |its )?'
_差式 = [(re.compile(式), 換) for 式, 換 in ((f'^(?:The |His |Her |Their |Its )?(?i:{_量}) of {_定}{_甲} {_是} {_幾} {_比} than (?:(?:the|his|her|their) {_量} of |that of )?{_定}{_乙}\\.$', 'There are {n} {比} {a} than {b}.'), (f'^(?:The |His |Her |Their |Its )?(?i:{_量}) of {_定}{_甲} {_過} (?:(?:the|his|her|their) {_量} of |that of )?{_定}{_乙} by {_幾}\\.$', 'There are {n} more {a} than {b}.'), (f'^(?:The |His |Her |Their )?(?P<a>[A-Za-z][a-z-]*(?: [a-z-]+)?s) {_過} {_定}{_乙} by {_幾}\\.$', 'There are {n} more {a} than {b}.'), (f'^The {_量} of {_甲} (?:that )?(?P<s>{_人}) {_擁} {_是} {_幾} {_比} than (?:the {_量}(?: of (?P=a))? (?:that )?|what )?(?P<t>{_人})(?: {_擁})?\\.$', '{s} has {n} {比} {a} than {t}.'), (f"^The {_量} of {_甲} (?:that )?(?P<s>{_人}) {_擁} {_過} (?:the {_量}(?: of (?P=a))? (?:that )?)?(?P<t>{_人})(?:'s| {_擁})? by {_幾}\\.$", '{s} has {n} more {a} than {t}.'), (f"^(?P<s>{_人})'s (?P<單>[a-z]+) {_量} (?:{_是} {_幾} {_比} than (?P<t>{_人})'s|{_過} (?P<t2>{_人})'s by {_幾.replace('<n>', '<n2>')})(?: (?P=單) {_量}| {_量})?\\.$", '{s} has {n} {比} {複單} than {t}.'), (f"^(?P<s>{_人})'s age {_過} (?P<t>{_人})'s(?: age)? by {_幾}(?: years?)?\\.$", '{s} is {n} years older than {t}.'), (f"^(?P<h>(?P<s>{_人}|He|She|They) {_擁} \\d+ {_甲}),? which {_是} {_幾} {_比} than (?:what )?(?P<t>{_人})(?:'s(?: (?:{_量}|collection|(?P=a)))?| {_擁}| does| did)?\\.$", '{h}. {s} has {n} {比} {a} than {t}.'), (f"^(?P<h>(?P<s>{_人}|He|She|They) {_擁} \\$?\\d+(?:\\.\\d+)?(?: dollars)?),? which {_是} \\$?{_幾}(?: dollars)? {_比}(?: dollars)? than (?:what )?(?P<t>{_人})(?:'s(?: (?:{_量}|money))?| {_擁}| does| did)?\\.$", '{h}. {s} has {n} {比} dollars than {t}.'), (f'^(?P<h>[Tt]here (?:are|were) \\d+ {_甲}),? which {_是} {_幾} {_比} than (?:the {_量} of )?{_定}{_乙}\\.$', '{h}. There are {n} {比} {a} than {b}.'))]
_差切 = re.compile(f',? (?:and|while|but|whereas) (?=(?:the|his|her|their) (?:{_量} of |(?:[a-z-]+ ){{1,3}}{_過} ))')

def _多少(比: str) -> str:
    return 'more' if 比 in _差['多'] else 'fewer'

def 差量(題: str) -> str:
    if not _差:
        return 題
    句們 = re.split('(?<=[.!?])\\s+', 題.strip())
    if len(句們) < 2:
        return 題
    價 = _差價(句們)
    if 價:
        return 價
    出, 動過 = ([], False)
    for s in 句們[:-1]:
        段們 = _差切.split(s) if not re.search(_差['不含'], s, re.I) else [s]
        新 = [_差一句(p if p.endswith('.') else p + '.') for p in (x[0].upper() + x[1:] for x in 段們)]
        if any(新):
            出 += [n or (p[0].upper() + p[1:]).rstrip('.') + '.' for n, p in zip(新, 段們)]
            動過 = True
        else:
            出.append(s)
    主化 = _統一主人(出, 句們[-1])
    return 主化 or (' '.join(出 + 句們[-1:]) if 動過 else 題)
_差句 = re.compile(f'^There (?:are|were) (?P<n>\\d+|[a-z]+) (?P<比>more|fewer|less) {_甲} than {_定}{_乙}\\.$')
_有句 = re.compile(f'^(?P<s>(?:An?|The|His|Her) [a-z]+|{_人}|He|She) (?:{_擁}|contains?|contained|includes?) (?:a total of |only )?(?P<n>\\d+) {_甲}(?: (?:in|on|at) [^,\\d]+)?\\.$')
_在句 = re.compile(f'^There (?:are|were) (?:a total of |only )?(?P<n>\\d+) {_甲}(?: (?:in|on|at) [^,\\d]+)?\\.$')
_問幾 = [re.compile(x) for x in (f'^How many (?:total )?{_甲} (?:are|were) there(?: in total| altogether| in all)?(?: (?:in|on|at) [^,\\d?]+)?\\?$', f'^How many (?:total )?{_甲} (?:does|did|do) (?:{_人}|he|she|they|the [a-z]+) (?:have|own|possess|hold)(?: in total| altogether| in all)?\\?$', f'^How many (?:total )?{_甲} (?:are|were) (?:in|on|at) [^,\\d?]+\\?$', f'^What (?:is|was) the (?:total |combined )*(?:number|count|quantity) of {_甲}(?: (?:that )?(?:{_人}|he|she|they|the [a-z]+) {_擁}| (?:in|on|at) [^,\\d?]+)?\\?$')]

def _統一主人(身: list[str], 問: str) -> str | None:

    def 還(s):
        m = re.match('^(.*\\b(?:more|fewer|less) (?:[a-z-]+ )?)([a-z-]+s)( than (?:the )?[a-z-]+) ones\\.$', s)
        return f'{m[1]}{m[2]}{m[3]} {m[2]}.' if m else s
    身 = [還(s) for s in 身]
    差們 = {i: m for i, s in enumerate(身) if (m := _差句.match(s))}
    if not 差們:
        return None
    有們 = {i: m for i, s in enumerate(身) if i not in 差們 and (m := _有句.match(s))}
    在們 = {i: m for i, s in enumerate(身) if i not in 差們 and (m := _在句.match(s))}
    主們 = {re.sub('^An? ', 'The ', m['s']) for m in 有們.values()}
    名 = {x for x in 主們 if re.fullmatch(_人, x) and x not in ('He', 'She')}
    if len(主們 - {'He', 'She'}) > 1:
        return None
    主 = next(iter(名 or 主們 - {'He', 'She'} or 主們), None)
    自 = tuple((f'{x} {v} ' for x in {主, 'He', 'She'} - {None} for v in _差['擁有'])) if 主 else ()
    if any((re.search(_差['有量'], s, re.I) and (not s.startswith(自)) for i, s in enumerate(身) if i not in {**差們, **有們, **在們})):
        return None
    mq = next((m for 式 in _問幾 if (m := 式.match(問))), None)
    if not mq and (not 名):
        return None
    出, 首 = ([], True)
    for i, s in enumerate(身):
        m = 差們.get(i) or 在們.get(i) or 有們.get(i)
        if not m:
            出.append(s)
            continue
        誰 = 主 or ('A group' if 首 else 'The group')
        if i in 有們 and re.match('An? ', m['s']):
            誰 = m['s']
        首 = False
        出.append(f"{誰} has {m['n']} {('fewer' if m['比'] != 'more' else 'more')} {m['a']} than {m['b']}." if i in 差們 else f"{誰} has {m['n']} {m['a']}.")
    誰問 = 主 if 名 else (主 or 'The group').replace('The ', 'the ').replace('He', 'he').replace('She', 'she')
    return ' '.join(出 + [f"How many {mq['a']} does {誰問} have?" if mq else 問])

def _差一句(s: str) -> str | None:
    if re.search(_差['不含'], s, re.I):
        return None
    s = re.sub(f'^((?:The |His |Her |Their )?(?:[A-Za-z-]+ )?)([a-z-]+s)( {_過} the [a-z-]+) ones( by )', '\\1\\2\\3 \\2\\4', s)
    for 式, 換 in _差式:
        m = 式.match(s)
        if not m:
            continue
        g = {k: v or '' for k, v in m.groupdict().items()}
        g['n'], g['t'] = (g.get('n') or g.get('n2', ''), g.get('t') or g.get('t2', ''))
        g['比'] = _多少(g['比']) if g.get('比') else 'more'
        g['a'] = g.get('a', '')[:1].lower() + g.get('a', '')[1:]
        import 數詞
        g['n'] = str(數詞.一到(12).get(g['n'], g['n']))
        g['複單'] = g.get('單', '') + ('' if g.get('單', '').endswith('s') else 's')
        if g['a'] and g['a'] == g.get('b') or g['a'].split()[:1] == ['number']:
            return None
        return 換.format(**g)
    return None
_品 = '(?:an?|the|each|one) ((?:[a-z-]+ ){0,2}?[a-z-]+)'
_價句 = re.compile(f'^{_品} (?:costs?|is|was|sells for|is priced at|was priced at) \\$(\\d+(?:\\.\\d+)?)\\.$', re.I)
_價句二 = re.compile(f'^The (?:price|cost) of {_品} (?:is|was) \\$(\\d+(?:\\.\\d+)?)\\.$', re.I)
_價差句 = [re.compile(x, re.I) for x in (f"^{_品} (?:costs?|is|was) \\$(\\d+(?:\\.\\d+)?) ({_差或('多')}|{_差或('少')}|cheaper|more expensive) than {_品}(?: does| did| costs?)?\\.$", f"^The (?:price|cost) of {_品} (?:is|was) \\$(\\d+(?:\\.\\d+)?) ({_差或('多')}|{_差或('少')}) than (?:the (?:price|cost) of |that of )?{_品}\\.$")]
_價問 = [re.compile(x, re.I) for x in (f'^How much (?:does|do|did) {_品} cost\\?$', f'^How much (?:is|was) {_品}\\?$', f'^What (?:is|was) the (?:price|cost) of {_品}\\?$')]
_價合 = re.compile(f'^(?:How much (?:do|does|did|would|will) (?P<x>.+?) cost(?: in total| together| altogether| in all)?|What (?:is|was) the (?:total|combined) (?:price|cost) of (?P<y>.+?))\\?$', re.I)

def _差價(句們: list[str]) -> str | None:
    名, 出, 差 = ({}, [], 0)

    def 號(x):
        x = re.sub('[^a-z]', '', x.lower())
        return 名.setdefault(x, x[:1].upper() + x[1:])
    for s in 句們[:-1]:
        段們 = re.split(',? (?:and|while|but) (?=(?:an?|the) [a-z -]+? (?:costs?|is|was) \\$)', s.rstrip('.'))
        for p in 段們:
            p += '.'
            if (m := (_價句.match(p) or _價句二.match(p))):
                出.append(f'{號(m[1])} has {m[2]} dollars.')
            elif (m := next((m for 式 in _價差句 if (m := 式.match(p))), None)):
                出.append(f"{號(m[1])} has {m[2]} {('more' if m[3].lower() in _差['多'] + ['more expensive'] else 'fewer')} dollars than {號(m[4])}.")
                差 += 1
            elif re.search('\\d|\\$', p):
                return None
            else:
                return None
    if not 差:
        return None
    有 = set(名)
    問 = 句們[-1]
    if (m := next((m for 式 in _價問 if (m := 式.match(問))), None)):
        x = re.sub('[^a-z]', '', m[1].lower())
        return ' '.join(出 + [f'How many dollars does {名[x]} have?']) if x in 有 else None
    if (m := _價合.match(問)):
        物 = [re.sub('[^a-z]', '', re.sub('^(?:an?|the|one) ', '', w.strip(), flags=re.I).lower()) for w in re.split(',? and |, ', m['x'] or m['y'])]
        if len(物) >= 2 and set(物) <= 有 and (len(set(物)) == len(物)):
            名們 = [名[w] for w in 物]
            return ' '.join(出 + [f"How many dollars do {', '.join(名們[:-1])}{(',' if len(名們) > 2 else '')} and {名們[-1]} have in total?"])
    return None
_一位 = '(?:(?:[Hh]is|[Hh]er|[Tt]heir|[Tt]he) (?:[a-z]+ )?[a-z]+(?: [A-Z][a-z]+)?|[A-Z][a-z]+)'
_序 = '(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|last)'
_各頭 = re.compile(f'^(?P<前>.*?, (?:and|but|while) |(?:Then|Later|Next|After that|Yesterday|Today|Separately|Finally|Initially|Originally|Recently|Similarly|Eventually|Currently),? |(?:On|In|At|During|Last|This|After) [^,.\\d]+, )?(?:(?P<位>{_一位}(?:, {_一位})*,? and {_一位})|(?P<冠>[Tt]he) (?P<序>{_序}(?:, {_序})*,? and {_序}) (?P<眾>[a-z]+s|children|people|men|women)) (?:(?P<各>each) (?P<動>[a-z]+)|(?P<動2>[a-z]+))(?P<給> (?:him|her|[A-Z][a-z]+))? (?P<數>\\$?\\d+(?:\\.\\d+)?) (?P<尾>[^.?!]*)\\.$')
_各尾不拆 = re.compile('\\b(?:they|them|their|each|every|per|other|together|than|more|less|fewer|of the|of their|times|percent|total|altogether|both|if|who|which|that|when|while|and|but|then)\\b|[%\\d/]')
_都 = re.compile(f'\\b(?:[Bb]oth(?: of)?|[Ee]ach of|[Ee]very one of) (?P<位>{_一位}(?:, {_一位})*,? and {_一位}) (?P<動>[a-z]+) ')
_也 = re.compile(f'^(?P<甲>{_一位}) (?P<事>[a-z]+ (?:[A-Z][a-z]+ |him |her )?\\$?\\d[^,.]*?),? (?:and (?:so|then so) (?:did|does|do|has|had) (?P<乙>{_一位}(?: and {_一位})?)|(?:and|as) (?:did|does) (?P<丙>{_一位})|and (?P<丁>{_一位}) (?:did|does) (?:too|as well|the same|likewise|the same thing))\\.$')
_幾人 = re.compile("^(?P<前>(?:(?:Then|Later|Next|After that|Today|Yesterday),? )?)(?:All (?:of )?)?(?P<冠>(?:[Hh]is|[Hh]er|[Tt]heir|[Tt]he|[A-Z][a-z]+'s) )?(?P<幾>\\d+|[Tt]wo|[Tt]hree|[Ff]our|[Ff]ive|[Ss]ix|[Ss]even|[Ee]ight|[Nn]ine|[Tt]en|[Ee]leven|[Tt]welve)(?: of (?:his|her|their|the))? (?P<眾>(?:(?!each)[a-z]+ )?(?!each)[a-z]+) (?P<各>each )?(?P<動>[a-z]+(?: (?:off|away|up|out|down))?) (?P<數>\\d+) (?P<尾>[^.?!]*)\\.$")
_不是動作 = {'has', 'have', 'had', 'hold', 'holds', 'held', 'contain', 'contains', 'contained', 'cost', 'costs', 'weigh', 'weighs', 'weighed', 'need', 'needs', 'needed', 'want', 'wants', 'wanted', 'more', 'is', 'are', 'was', 'were'}

def _每人一份(s: str, 問剩: bool, 全題: str='') -> str:
    import 數詞
    import 詞形
    s = re.sub(f'({_一位},? and {_一位}) (?:all|both) (?=[a-z]+ [^.]*\\beach\\b)', '\\1 ', s)
    s = re.sub('^(?:[Ee]ach|[Ee]very one|[Aa]ll) of ([Tt]he|[Hh]is|[Hh]er|[Tt]heir) (\\d+|[a-z]+) ([a-z]+s|children|people) (?=[a-z]+ \\d)', lambda m: f'{m[1][0].upper() + m[1][1:]} {m[2]} {m[3]} each ', s) if not s.startswith(('All', 'all')) else s
    s = re.sub('\\bhelped (?:themselves|himself|herself) to\\b', 'took', s)
    if (m := _都.search(s)):
        s = s[:m.start()] + f"{m['位']} each {m['動']} " + s[m.end():]
    elif (m := _也.match(s)):
        s = f"{m['甲']} and {m['乙'] or m['丙'] or m['丁']} each {m['事']}."
    elif (m := re.match(f'(.*?\\b[Tt]he {_序})((?:,? (?:and )?the {_序})+) ([a-z]+) (?=each\\b)', s)):
        s = f"{m[1]}{m[2].replace('the ', '')} {('children' if m[3] == 'child' else m[3] + 's')} " + s[m.end():]
    if 問剩 and (m := _幾人.match(s)) and (m['動'] not in _不是動作):
        尾 = m['尾']
        if not m['各']:
            if not (e := re.fullmatch('(.+?),? (?:each|apiece)', 尾)):
                return s
            尾 = e[1]
        n = int(數詞.一到(12).get(m['幾'].lower(), m['幾']))
        if n >= 2 and (not _各尾不拆.search(尾)) and (len(re.findall(f"\\b{m['眾'].split()[-1]}\\b", 全題)) == 1):
            冠 = m['冠'] or 'The '
            s = f"{m['前']}{(冠[0].lower() + 冠[1:] if m['前'] and 冠[0] in 'THI' and (冠.split()[0] in ('The', 'His', 'Her', 'Their')) else 冠)}{m['眾']} {m['動']} {n * int(m['數'])} {尾}."
    elif 問剩 and (m := _各頭.match(s)) and m['序'] and m['各'] and (not m['前']) and (m['動'] not in _不是動作) and (not _各尾不拆.search(m['尾'])) and ('$' not in m['數']):
        n = len(re.split(',? and |, ', m['序']))
        s = f"The {m['眾']} {m['動']}{m['給'] or ''} {(n * int(m['數']) if m['數'].isdigit() else 0)} {m['尾']}." if m['數'].isdigit() else s
    return s

def 跟著做(題: str) -> str:
    片 = re.split('(?<=[.!?])(\\s+)', 題.strip())
    換了 = False
    for i in range(2, len(片), 2):
        if (m := re.match(f'(?:And )?({_一位}) (?:did|does) (?:too|as well|the same|likewise|the same thing)\\.$|(?:And )?[Ss]o (?:did|does) ({_一位})\\.$', 片[i])) and (前 := re.fullmatch(f'(?:.*, )?{_一位} ([a-z]+ [^.,]*?\\d[^.,]*)\\.', 片[i - 2])):
            片[i] = f'{m[1] or m[2]} {前[1]}.'
            換了 = True
    return ''.join(片) if 換了 else 題

def 剩的放後面(題: str) -> str:
    題 = re.sub('(?i)\\bhow many left-?over ([a-z]+(?: [a-z]+)?) (?:are|were|will|would|do|does|did)\\b(?: (?:there|be|it|he|she|they|[A-Z][a-z]+|the [a-z]+))*(?: be| have| get)?( in (?:all|total))?\\?$', 'How many \\1 are left over?', 題)
    if re.search('(?i)\\b(?:in|into|on|to) (?:each|every one) of (?:the |his |her |their )?(?:\\d+|two|three|four|five|six|seven|eight|nine|ten|twelve) ', 題):
        題 = re.sub('(?i) left over\\?$', ' left?', 題)
    return 題

def 每人拿到(題: str) -> str:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    if not re.search('\\b(?:left|remain(?:s|ing)?)\\b[^?]*\\?$', 問) or len(身) > 4:
        return 題
    中 = [i for i, s in enumerate(身) if re.match('(?:Each|Every) [a-z]+ (?:gets|receives|is given|got|received|was given) \\d+ [a-z ]+\\.$', s)]
    if len(中) != 1:
        return 題
    m = re.match('(Each|Every) ([a-z]+) (gets|receives|is given|got|received|was given) (\\d+) ([a-z ]+)\\.$', 身[中[0]])
    if re.search(f'\\b{m[2]}\\b', 問) or sum((bool(re.search(f'\\b\\d+ (?:[a-z]+ )?{re.escape(m[5].split()[-1])}\\b', s)) for s in 身)) != 2 or re.search('(?i)\\b(?:buys?|bought|gives?|gave|adds?|added|more|another|also|then)\\b', ' '.join(身)):
        return 題
    身[中[0]] = f"{m[1]} {m[2]} {('took' if m[3] in ('got', 'received', 'was given') else 'takes')} {m[4]} {m[5]}."
    return ' '.join([*身, 問])

def 各自(題: str) -> str:
    import 詞形
    片 = re.split('(?<=[.!?])(\\s+)', 跟著做(題.strip()))
    問剩 = bool(re.search('\\b(?:left|remain(?:s|ing)?)\\b[^.?]*\\?$', 題.strip()))
    for i in range(0, len(片) - 1, 2):
        原, 片[i] = (片[i], _每人一份(片[i], 問剩, 題))
        if not (m := _各頭.match(片[i])):
            if not 問剩 or re.search('\\beach\\b', 片[i]):
                片[i] = 原
            continue
        尾 = m['尾']
        if not m['各']:
            if not (e := re.fullmatch('(.+?),? (?:each|apiece)', 尾)):
                continue
            尾 = e[1]
        動 = m['動'] or m['動2']
        if 尾 != 'of them' and _各尾不拆.search(尾) or 動 in ('are', 'were', 'is', 'was', 'do', 'did', 'can', 'will', 'must', 'should', 'of'):
            continue
        if m['位']:
            位們 = re.split(',? and |, ', m['位'])
        else:
            單 = {'children': 'child', 'people': 'person', 'men': 'man', 'women': 'woman'}.get(m['眾']) or 詞形.幹(m['眾']) or m['眾'][:-1]
            位們 = [f"{m['冠']} {x} {單}" for x in re.split(',? and |, ', m['序'])]
        if not all((re.fullmatch(_一位, x) for x in 位們)):
            continue
        前文 = ''.join(片[:i])
        if any((re.search(f'\\b{re.escape(x)} (?:has|had|have|starts? with|started with) [^.?!]*?\\d', 前文) for x in 位們)):
            continue
        動 = 'has' if 動 == 'have' else _三單(動)
        前 = re.sub(', (?:and|but|while) $', '. ', m['前'] or '')
        片[i] = 前 + ' '.join((f"{x[0].upper() + x[1:]} {動}{m['給'] or ''} {m['數']} {尾}." for x in 位們))
    return ''.join(片)
_限制 = re.compile(',? if (?:no|each|every) (?P<裝>[a-z]+) (?:can )?[a-z]+ (?:no more than|more than|at most|up to|only) (?P<數>\\d+)(?: [a-z]+)?(?=\\?)')

def 重說的限制(題: str) -> str:
    if not (m := _限制.search(題)) or not re.search(f"\\b{m['裝']}\\b[^.?]*\\b{m['數']}\\b", 題[:題.rfind('. ', 0, m.start()) + 1]):
        return 題
    return 題[:m.start()] + 題[m.end():]

def 照題(題: str) -> str:
    if '\n' in 題.strip():
        return 題
    import 描述展開
    題 = 重說的限制(題)
    題 = 描述展開.補部位數(描述展開.照題(題))
    import 同義詞
    題 = 同義詞.換(題)
    題 = re.sub('\\bthe ([a-z]+(?: [a-z]+)?) (?:that|which) (?:(?:still )?remain(?:ed|s)?|(?:are|were|is|was) (?:still )?(?:left(?: over)?|remaining)|(?:he|she|they|it) (?:still (?:has|have|had)|(?:has|have|had) left))\\b', 'the remaining \\1', 題)
    題 = 差量(佔比(買賣清單(各自(題))))
    _, 行們 = 語.拆信(換(語.組信([語.行('文', 題.strip())])))
    return 語.取(行們, '文')[0] if 語.取(行們, '掛') else 題
