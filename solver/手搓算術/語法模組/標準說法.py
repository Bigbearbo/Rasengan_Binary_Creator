# -*- coding: utf-8 -*-
from __future__ import annotations
import json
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
        if not _代名是主詞(句):
            continue
        另 = _另一人(題, m.groups()) if '{另人}' in r['換'] else None
        if '{另人}' in r['換'] and (not 另):
            continue
        import 詞形

        def 填(x):
            種, 號 = (x[1], x[2])
            字 = 另 if 號 == '另人' else m[int(號)] if 號.isdigit() else 題m[號]
            if 種 == '複':
                return {'foot': 'feet', 'inch': 'inches'}.get(字, 字 if 字.endswith('s') else 字 + 's')
            return 詞形.幹(字) or 字 if 種 == '單' else _三單(字) if 種 == '三單' else 字[:1].upper() + 字[1:] if 種 == '大' else 字
        新 = re.sub('\\{(單|三單|複|大)?(\\d|[^\\d{}]+)\\}', 填, r['換'])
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
    for i in range(0, len(片), 2):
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

def 照題(題: str) -> str:
    if '\n' in 題.strip():
        return 題
    題 = 買賣清單(題)
    _, 行們 = 語.拆信(換(語.組信([語.行('文', 題.strip())])))
    return 語.取(行們, '文')[0] if 語.取(行們, '掛') else 題
