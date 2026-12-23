# -*- coding: utf-8 -*-
import re
import 題文正規
from fractions import Fraction
import 概念詞
import 尺寸
_數 = '(\\d[\\d,]*(?:\\.\\d+)?|\\d+/\\d+)'

def _分(s):
    return Fraction(s.replace(',', ''))

def _單位(w):
    import 單位換算
    return 單位換算.單位(單位換算.數後單位((w or '').lower().rstrip('.')))

def _長度mm(w):
    u = _單位(w)
    if u is None or not str(u.dim).startswith('長度'):
        return None
    return (Fraction(u.factor), u.dim)

def _圖形們():
    點 = 概念詞.節點們()
    出 = {}
    for n, d in 點.items():
        if n.startswith('量·圖形·') and '維' in (d.get('槽位對應') or {}):
            for w in 概念詞.說法(n):
                出[w.lower()] = n
    return (出, 點)

def _字式(ws):
    return '(?:' + '|'.join(sorted((re.escape(w) for w in ws), key=len, reverse=True)) + ')'

def _綁(身, 屬性表):
    名詞 = [w for w, (_, 形) in 屬性表.items() if 形 == '名詞']
    形容 = [w for w, (_, 形) in 屬性表.items() if 形 == '形容詞']
    U = '(?:\\s*-?\\s*(?P<u>[A-Za-z]+\\.?))?'
    出, 吃 = ([], [])

    def 疊(sp):
        return any((not (sp[1] <= a or sp[0] >= b) for a, b in 吃))
    for m in re.finditer('(?i)\\b(?P<w>' + _字式([w for w in 名詞 if ',' in 屬性表[w][0]]) + ')\\s+(?:of|are|measure|measuring|=)\\s+' + _數 + '(?:\\s*(?P<u1>[A-Za-z]+\\.?))?\\s+and\\s+' + _數 + '(?:\\s*(?P<u2>[A-Za-z]+\\.?))?', 身):
        if 疊(m.span()):
            continue
        a, b = 屬性表[m.group('w').lower()][0].split(',')
        u = m.group('u2') or m.group('u1')
        出 += [(a, _分(m.group(2)), m.group('u1') or u, m.span()), (b, _分(m.group(4)), u, m.span())]
        吃.append(m.span())
    單值名 = [w for w in 名詞 if ',' not in 屬性表[w][0]]
    式們 = ['(?i)\\b(?P<w>' + _字式(單值名) + ')(?:\\s+of\\s+(?:a|an|the|its|this|that)\\s+[a-z\\- ]+?)?\\s+(?:is|was|of|measures|measuring|equals|=|:)\\s+(?:about\\s+|exactly\\s+)?' + _數 + U, '(?i)' + _數 + U + '\\s*-?\\s*(?:in\\s+)?(?P<w>' + _字式(形容 + 單值名) + ')\\b']
    for 式 in 式們:
        for m in re.finditer(式, 身):
            if 疊(m.span()):
                continue
            n = next((g for g in m.groups() if g and re.fullmatch('\\d[\\d,]*(?:\\.\\d+)?|\\d+/\\d+', g)))
            w = m.group('w').lower()
            if w not in 屬性表:
                continue
            出.append((屬性表[w][0], _分(n), m.group('u'), m.span()))
            吃.append(m.span())
    return (出, 吃)

def _滿度(句):
    if not re.search('(?i)\\b(?:fill|filled|full)\\b', 句):
        return None
    m = re.search('(?i)\\b(\\d+(?:\\.\\d+)?)\\s*(?:percent|%)', 句)
    if m:
        return _分(m.group(1)) / 100
    m = re.search('(?<![\\d/])(\\d+)/(\\d+)(?![\\d/])', 句)
    if m:
        return Fraction(int(m.group(1)), int(m.group(2)))
    值 = 概念詞.值表('量·圖形·滿度', '比')
    for w in sorted(值, key=len, reverse=True):
        if re.search('(?i)\\b' + re.escape(w) + '\\b', 句):
            v = 值[w]
            return Fraction(str(v)) if not isinstance(v, Fraction) else v
    return None

def _圓周率(句):
    ws = 概念詞.說法('量·圖形·圓周率')
    if not re.search('(?i)(?:\\b(?:pi)\\b|π)', 句) or not any((w.lower() in 句.lower() for w in ws)):
        return None
    m = re.search('(\\d+/\\d+|\\d+\\.\\d+|\\d+)', 句)
    return (_分(m.group(1)), m.span()) if m else None

def _算式(式, 值):
    名們 = re.findall('[^\\s+\\-*/()\\d.]+', 式)
    if any((n not in 值 for n in 名們)):
        return None
    py = 式
    for n in sorted(set(名們), key=len, reverse=True):
        py = py.replace(n, f'_v[{n!r}]')
    py = re.sub("(?<![\\w\\]'])(\\d+)(?![\\w'])", '_F(\\1)', py)
    return eval(py, {'__builtins__': {}}, {'_v': 值, '_F': Fraction})

def _問(q):
    所 = 概念詞.值表('量·圖形所求', '所求')
    求 = None
    for w in sorted(所, key=len, reverse=True):
        if re.search('(?i)\\b' + re.escape(w) + '\\b', q):
            求 = 所[w]
            break
    單, 冪 = (None, None)
    m = re.search('(?i)\\b(?:in|how many|how much)\\s+(?:(square|cubic)\\s+)?([a-z]+)\\b', q)
    if m and _單位(m.group(2)) is not None:
        單 = m.group(2)
        冪 = {'square': 2, 'cubic': 3}.get((m.group(1) or '').lower(), 1)
    液 = bool(re.search('(?i)\\b(?:water|juice|milk|oil|liquid|sand|soil)\\b', q)) and 求 != '體積' or (求 is None and 單 is not None and str(_單位(單).dim).startswith('容量'))
    if 求 is None and 單 is not None and str(_單位(單).dim).startswith('容量'):
        求 = '體積'
    return (求, 單, 冪, 液)

def 讀(讀者, q):
    import 具名圖形
    因 = 具名圖形.讀(讀者, q)
    if 因 != '不歸':
        return 因
    if 具名圖形.幾個(q) > 1 and _問(題文正規.切句(q.strip(), '舊前瞻大寫括號')[-1])[0]:
        return '【規則守門】好幾個具名圖形，有句子讀不懂，分不清尺寸是誰的'
    if _多件(q):
        return '不歸'
    記 = _圖形記(q)
    if 記 is None:
        return '不歸'
    return None if _交_圖形(讀者.簿, 記, None) else '不歸'

def 認領(讀者, 句們):
    import 子表
    import 每句出事實 as M
    設 = 句們[:-1]
    if len(設) < 2:
        return set()
    所 = 概念詞.值表('量·圖形所求', '所求')
    圖詞, _ = _圖形們()
    物名 = 圖形物名(設)
    名式 = _字式(set(圖詞) | 物名)
    要屬 = {}
    for i, s in enumerate(設):
        for w, 求 in 所.items():
            if re.search('(?i)\\b(?:its|(?:the|this|that)\\s+' + 名式 + "'s)\\s+" + re.escape(w) + '\\b', s):
                要屬.setdefault(求, w)
        if re.search('(?i)\\bof\\s+(?:the\\s+' + 名式 + "|it)\\b(?!')", s) and (not re.search('(?i)\\b(?:area|perimeter|side|length|width|radius)\\s+of\\s+(?:the|it)\\b', s)):
            要屬.setdefault('面積', 'area')
    if not 要屬:
        return set()
    w0 = next(iter(要屬.values()))
    圖句 = [i for i, s in enumerate(設) if _圖形記(f'{s} What is its {w0}?') is not None]
    if not 圖句 or len(圖句) == len(設):
        return set()
    底 = ' '.join((設[i] for i in 圖句))
    單們 = {x[5] for i in 圖句 for x in M._數們(設[i]) if x[5] and _長度mm(x[5])}
    if len(單們) != 1:
        return set()
    u = 單們.pop()
    簿 = 讀者.簿
    表 = 子表.取(簿)
    for 求, w in 要屬.items():
        記 = _圖形記(f'{底} What is its {w}?')
        if 記 is None or 記.get('反'):
            return set()
        舊問 = 簿.問
        if not _交_圖形(簿, 記, None):
            return set()
        形 = 記['形']
        冪 = {'面積': 2, '表面積': 2, '體積': 3}.get(求, 1)
        表.記('圖形', ('形', 形), 求, 簿.問, min(圖句), 物號=簿.物號('長'), 註={1: '', 2: 'square ', 3: 'cubic '}[冪] + u)
        for n in 物名:
            表.記('圖形', ('形', 形), '物名', None, min(圖句), 註=n)
        簿.問 = 舊問
    for i in 圖句:
        for x in M._數們(設[i]):
            簿.數格[i, x[0]] = {'格': '幾何', '值': x[2], '文': x[3], '主': '圖形', '物': x[5] or '', '角色': '幾何'}
    return set(圖句)

def 圖形物名(句們) -> set:
    圖詞, _ = _圖形們()
    出 = set()
    for s in 句們:
        if not re.search('(?i)\\b' + _字式(圖詞) + '\\b', s):
            continue
        m = re.match('(?i)^\\s*(?:a|an|the)\\s+(?:[a-z-]+\\s+)*?([a-z]+)\\s+(?:has|have|is|was|measures|with)\\b', s)
        if m:
            出.add(m[1].lower())
        for m in re.finditer('(?i)\\b(?:a|an)\\s+' + _字式(圖詞) + '(?:\\s+([a-z]+))?\\b', s):
            w = (m[1] or '').lower()
            if w and w not in ('has', 'have', 'is', 'was', 'with', 'of', 'that', 'which', 'and', 'measures', 'shaped'):
                出.add(w)
    return 出

def 圖形解(q):
    記 = _圖形記(q)
    if 記 is None or 記.get('反') or 記.get('附'):
        return None
    式, 值們, π, 後倍 = (記['式'], 記['值'], 記['π'], 記['後倍'])
    頭, 關係 = (記.pop('頭'), 記.pop('關係'))
    值答 = None
    try:
        import 吸附
        值答 = 吸附._表路('圖形', _交_圖形, 記)
    except Exception:
        值答 = None
    if 值答 is not None:
        return {'值': 值答, '過程': [頭, 關係 + '；事實表（積／比較 倍／加總）交因果模擬算', f'答：{值答}'], '答們': [值答]}
    v_mm = _算式(式, {**值們, 'π': π})
    if v_mm is None:
        return None
    值答 = v_mm * 後倍
    return {'值': 值答, '過程': [頭, 關係 + '；樣板後備', f'答：{值答}'], '答們': [值答]}

def _圖形記(q):
    句們 = [s for s in 題文正規.切句(q.strip(), '舊前瞻大寫括號') if s.strip()]
    是問 = lambda s: s.rstrip().endswith('?') or re.match('(?i)\\s*(?:find|calculate|determine|compute)\\b', s)
    if not 句們 or not 是問(句們[-1]) or any((是問(s) for s in 句們[:-1])):
        return None
    問句, 設 = (句們[-1], 句們[:-1])
    if not 設:
        return None
    圖詞, 點 = _圖形們()
    屬性表 = {}
    for d in 概念詞._說法行('量·圖形屬性'):
        槽 = d.get('槽位對應') or {}
        屬性表[d['詞'].lower()] = (槽.get('屬性'), 槽.get('形'))
    去單 = lambda s: re.sub('(?i)\\b(?:square|cubic)\\s+(?=[a-z]+)', lambda m: '' if _單位(s[m.end():].split()[0].strip('.,?')) else m.group(0), s)
    形們, 值, 滿, π, 已知 = ([], {}, None, None, [])
    多部件 = [d['詞'] for d in 概念詞._說法行('量·圖形多部件')]
    邊和 = None
    for i, s in enumerate(設):
        r = _邊和句(s, 圖詞, 點, 多部件)
        if r is None:
            continue
        if r == '拒' or 邊和 is not None:
            return None
        邊和 = r
        設 = 設[:i] + [f"A {r['詞']}."] + 設[i + 1:]
    if 多部件 and any((re.search('(?i)\\b(?:' + '|'.join(map(re.escape, 多部件)) + ')\\b', s) for s in 設)):
        return None
    for s in 設:
        s2 = 去單(s)
        找 = [(m.start(), 圖詞[m.group(0).lower()]) for m in re.finditer('(?i)\\b' + _字式(圖詞) + '\\b', s2)]
        形們 += [n for _, n in 找]
        綁, 吃 = _綁(s2, 屬性表)
        知們 = _已知所求(s2, 吃)
        已知 += 知們
        p = _圓周率(s2)
        if p:
            π = p[0]
            吃.append(p[1])
        f = None if 綁 else _滿度(s2)
        f字 = _滿度(s2) if 綁 and (not re.search('(?i)percent|%|(?<![\\d/])\\d+/\\d+', s2)) else None
        for m in re.finditer('(?<![\\w.,/])\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?(?![\\w,/])', s2):
            if any((a <= m.start() < b for a, b in 吃)):
                continue
            if f is not None:
                continue
            return None
        if f is None and f字 is not None:
            f = f字
        if f is not None:
            if 滿 is not None:
                return None
            滿 = f
        if not 綁 and f is None and (not p) and (not 找) and (not 知們):
            return None
        for 屬, v, u, _ in 綁:
            if 屬 in 值:
                return None
            值[屬] = (v, u)
    if len(set(形們)) > 1 or (len(形們) > 1 and len(值) and (形們.count(形們[0]) > 1)):
        return None
    形 = 形們[0] if 形們 else None
    if 形 is None:
        return None
    槽 = 點[形].get('槽位對應') or {}
    if '高' in 值 and 槽.get('加高') and ('長' in 值):
        形 = 槽['加高']
        槽 = 點[形].get('槽位對應') or {}
    if 形.endswith('正方形') and '邊' not in 值 and (len(值) == 1) and ('長' in 值 or '寬' in 值):
        值['邊'] = 值.pop('長', None) or 值.pop('寬')
    if 邊和 is not None:
        if 形 != 邊和['形'] or 值 or 已知 or (滿 is not None) or (π is not None):
            return None
        值['邊'] = (None, 邊和['u'])
    if 已知:
        return _反記(q, 問句, 形, 點, 值, 已知, 滿, π, 屬性表, 去單)
    求, 答單, 冪, 液 = _問(去單(問句) if not re.search('(?i)\\b(?:square|cubic)\\s+[a-z]+', 問句) else 問句)
    if 求 is None and 邊和 is not None and any((屬 == '邊' and re.search('(?i)\\b' + re.escape(w) + '\\b', 問句) for w, (屬, _) in 屬性表.items())):
        求 = '邊'
    if 求 == '邊' and 邊和 is not None:
        槽 = {**槽, '邊': '邊'}
    if 求 is None or 求 not in 槽:
        return None
    制們, 基 = (set(), {})
    for 屬, (v, u) in 值.items():
        r = _長度mm(u) if u else None
        if u and r is None:
            return None
        if r:
            制們.add(r[1])
        基[屬] = (v, r[0] if r else None)
    有單 = {k for k, (_, f) in 基.items() if f is not None}
    if 有單 and len(有單) != len(基):
        前 = next((f for _, f in 基.values() if f is not None))
        基 = {k: (v, f if f is not None else 前) for k, (v, f) in 基.items()}
    if len(制們) > 1:
        return None
    if 槽.get('換'):
        a, b = 槽['換'].split('=')
        if a not in 基 and all((n in 基 for n in re.findall('[^\\s+\\-*/()\\d.]+', b))):
            f0 = next(iter(基.values()))[1]
            基[a] = (_算式(b, {k: v for k, (v, _) in 基.items()}), f0)
            for n in re.findall('[^\\s+\\-*/()\\d.]+', b):
                基.pop(n, None)
    式 = 槽[求]
    if not 式:
        return None
    要 = set(re.findall('[^\\s+\\-*/()\\d.]+', 式)) - {'π'}
    if set(基) != 要:
        return None
    if 'π' in 式:
        if π is None:
            return None
    elif π is not None:
        return None
    冪本 = {'面積': 2, '表面積': 2, '周長': 1, '體積': 3, '邊': 1}[求]
    fs = {f for _, f in 基.values()}
    if None in fs:
        return None
    單一 = len(fs) == 1
    if 答單:
        uu = _單位(答單)
        if str(uu.dim).startswith('容量'):
            if 求 != '體積' or '公制' not in next(iter(制們)) or '公制' not in str(uu.dim):
                return None
            後倍 = Fraction(1, 1000) / Fraction(uu.factor)
        else:
            if (冪 or 1) != 冪本 and (not (冪 == 1 and 冪本 == 1)):
                return None
            if not str(uu.dim).startswith('長度') or uu.dim not in 制們:
                return None
            後倍 = 1 / Fraction(uu.factor) ** 冪本
    else:
        if not 單一:
            return None
        後倍 = 1 / next(iter(fs)) ** 冪本
    if 滿 is not None:
        if not (求 == '體積' and 液):
            return None
        現問 = 點['量·圖形·現量問']['槽位對應']
        if not re.search('(?i)' + 現問['式'], 問句) or re.search('(?i)' + 現問['排式'], 問句):
            return None
        後倍 = 後倍 * 滿
    elif 液 and 求 == '體積':
        return None
    值們 = {k: v * f for k, (v, f) in 基.items() if v is not None}
    記 = {'式': 式, '值': 值們, 'π': π, '後倍': 後倍, '求': 求, '題': q}
    if 邊和 is not None:
        記['未知'] = ['邊']
        記['附'] = [(f"邊*{邊和['K']}", 邊和['N'] * 基['邊'][1])]
    名 = 形.split('·')[-1]
    敘 = '、'.join((f'{k} {v}' for k, (v, _) in 基.items())) + (f"；{邊和['K']} 條邊合起來 {邊和['N']}" if 邊和 is not None else '')
    頭 = f'短句：（圖形概念）{名}：{敘}' + (f'；π＝{π}' if π is not None else '') + (f'；裝到容量的 {滿}' if 滿 is not None else '')
    關係 = f'關係：{求}＝{式}（概念表 {形}）' + (f'；答案單位 {答單}' if 答單 else '')
    記['頭'], 記['關係'], 記['形'] = (頭, 關係, 名)
    return 記

def _邊和句(s, 圖詞, 點, 多部件):
    數表 = 概念詞.值表('量·圖形邊數', '邊數')
    K式, 形式 = (_字式(數表), _字式(圖詞))
    m = re.search('(?i)\\b(?P<k>' + K式 + ')\\s+(?:of\\s+(?:the|its)\\s+)?sides\\s+of\\s+(?:a|an|the|this|that|its)\\s+(?P<形>' + 形式 + ')\\b', s) or re.search('(?i)\\bin\\s+(?:a|an|the|this|that)\\s+(?P<形>' + 形式 + '),?\\s+(?P<k>' + K式 + ')\\s+(?:of\\s+(?:the|its)\\s+)?sides\\b', s)
    if not m:
        return None
    合 = list(概念詞.說法('量·圖形邊和')) + list(多部件)
    if not re.search('(?i)\\b(?:' + '|'.join(map(re.escape, 合)) + ')\\b', s):
        return None
    形 = 圖詞[m['形'].lower()]
    槽 = 點[形].get('槽位對應') or {}
    式們 = [槽[k] for k in ('面積', '周長', '體積', '表面積') if 槽.get(k)]
    if not 式們 or any((set(re.findall('[^\\s+\\-*/()\\d.]+', 式)) - {'邊'} for 式 in 式們)):
        return '拒'
    數們 = [x for x in re.finditer('(?<![\\w.,/])(\\d[\\d,]*(?:\\.\\d+)?)(?:\\s*-?\\s*(?P<u>[A-Za-z]+))?', s) if not m.start('k') <= x.start() < m.end('k')]
    if len(數們) != 1 or not 數們[0]['u'] or _長度mm(數們[0]['u']) is None:
        return '拒'
    return {'形': 形, '詞': m['形'], 'K': int(數表[m['k'].lower()]), 'N': _分(數們[0][1]), 'u': 數們[0]['u']}

def _已知所求(s, 吃):
    所 = 概念詞.值表('量·圖形所求', '所求')
    出 = []
    式們 = ['(?i)\\b(?:an?|the|its)\\s+(?P<w>' + _字式(所) + ')\\s+(?:of|is|was|equals|=)\\s+' + _數 + '\\s*(?P<u>[A-Za-z]+)', '(?i)\\b(?P<w>contains|holds)\\s+' + _數 + '\\s*(?P<u>[A-Za-z]+)']
    for 式 in 式們:
        for m in re.finditer(式, s):
            if any((not (m.end() <= a or m.start() >= b) for a, b in 吃)):
                continue
            w = m.group('w').lower()
            u = _單位(m.group('u'))
            if u is None:
                continue
            if w in ('contains', 'holds'):
                if not str(u.dim).startswith('容量'):
                    continue
                求 = '體積'
            else:
                求 = 所.get(w) or next((v for k, v in 所.items() if k.lower() == w), None)
            if 求 is None:
                continue
            n = next((g for g in m.groups() if g and re.fullmatch('\\d[\\d,]*(?:\\.\\d+)?|\\d+/\\d+', g)))
            出.append((求, _分(n), m.group('u')))
            吃.append(m.span())
    return 出

def _反記(q, 問句, 形, 點, 值, 已知, 滿, π, 屬性表, 去單):
    if len(已知) != 1 or 滿 is not None:
        return None
    求所, v0, u0 = 已知[0]
    槽 = 點[形].get('槽位對應') or {}
    if 求所 not in 槽 and 槽.get('加高'):
        形 = 槽['加高']
        槽 = 點[形].get('槽位對應') or {}
    式 = 槽.get(求所)
    if not 式:
        return None
    要 = set(re.findall('[^\\s+\\-*/()\\d.]+', 式)) - {'π'}
    缺 = 要 - set(值)
    if len(缺) != 1 or not set(值) <= 要:
        return None
    問屬 = set()
    for w, (屬, _) in 屬性表.items():
        if re.search('(?i)\\b' + re.escape(w) + '\\b', 問句):
            問屬 |= set(屬.split(','))
    問屬 &= 要
    if 問屬 - set(值) != 缺:
        return None
    if any((re.search('(?i)\\b' + re.escape(w) + '\\b', 問句) for w in [*概念詞.說法('量·圖形邊和'), *(d['詞'] for d in 概念詞._說法行('量·圖形多部件'))])):
        return None
    if ('π' in 式) != (π is not None):
        return None
    冪本 = {'面積': 2, '表面積': 2, '周長': 1, '體積': 3}[求所]
    制們, 基 = (set(), {})
    for 屬, (v, u) in 值.items():
        r = _長度mm(u) if u else None
        if r is None:
            return None
        制們.add(r[1])
        基[屬] = v * r[0]
    uu = _單位(u0)
    if str(uu.dim).startswith('容量'):
        if 求所 != '體積' or not 制們 or '公制' not in next(iter(制們)):
            return None
        知mm = v0 * 1000 * Fraction(uu.factor)
    else:
        r = _長度mm(u0)
        if r is None:
            return None
        制們.add(r[1])
        知mm = v0 * r[0] ** 冪本
    if len(制們) != 1:
        return None
    _, 答單, 冪, _ = _問(去單(問句))
    if 答單:
        r = _長度mm(答單)
        if r is None or (冪 or 1) != 1 or r[1] not in 制們:
            return None
        後倍 = 1 / r[0]
    else:
        fs = {f for f in [(_長度mm(u) or (None,))[0] for _, u in 值.values()] + [(_長度mm(u0) or (None,))[0]] if f is not None}
        if len(fs) != 1:
            return None
        後倍 = 1 / next(iter(fs))
    x = next(iter(缺))
    名 = 形.split('·')[-1]
    記 = {'式': 式, '值': 基, 'π': π, '後倍': 後倍, '求': x, '反': (x, 知mm), '題': q}
    記['頭'] = f'短句：（圖形概念·反解）{名}：{求所} {v0}、' + '、'.join((f'{k} {v}' for k, (v, _) in 值.items()))
    記['關係'] = f'關係：{求所}＝{式}（概念表 {形}），已知{求所}求{x}' + (f'；答案單位 {答單}' if 答單 else '')
    return 記

def _交_圖形(簿, 記, 答):
    import ast
    物 = 簿.物號('長')
    名表 = 記['量表'] if '量表' in 記 else {}

    def 量(v=None, 前='g'):
        n = 簿.新量名(前)
        簿.量名[n] = None if v is None else Fraction(v)
        return n

    def 常數(node):
        try:
            return Fraction(str(eval(compile(ast.Expression(node), '式', 'eval'), {'__builtins__': {}}, {})))
        except Exception:
            return None

    def 走(node):
        if isinstance(node, ast.Name):
            if node.id not in 名表:
                v = 記['π'] if node.id == 'π' else 記['值'].get(node.id)
                if v is None and (not (記.get('反') and node.id == 記['反'][0])) and (node.id not in (記.get('未知') or ())):
                    raise ValueError(f'缺屬性 {node.id}')
                名表[node.id] = 量(v, '屬')
            return 名表[node.id]
        c = 常數(node)
        if c is not None:
            return 量(c, 'c')
        if not isinstance(node, ast.BinOp):
            raise ValueError('關係式有不認得的寫法')
        a, b = (node.left, node.right)
        總 = 量()
        if isinstance(node.op, ast.Mult):
            ca, cb = (常數(a), 常數(b))
            if cb is not None:
                簿.事實.append(('比較', f'G{len(簿.事實)}', 0, 總, 走(a), 物, '倍', cb))
            elif ca is not None:
                簿.事實.append(('比較', f'G{len(簿.事實)}', 0, 總, 走(b), 物, '倍', ca))
            else:
                簿.事實.append(('比較', f'G{len(簿.事實)}', 0, 總, 走(a), 物, '倍', 走(b)))
        elif isinstance(node.op, ast.Div):
            cb = 常數(b)
            if cb is not None:
                簿.事實.append(('比較', f'G{len(簿.事實)}', 0, 總, 走(a), 物, '倍', 1 / cb))
            else:
                簿.事實.append(('比較', f'G{len(簿.事實)}', 0, 走(a), 總, 物, '倍', 走(b)))
        elif isinstance(node.op, ast.Add):
            簿.事實.append(('加總', f'G{len(簿.事實)}', 0, 總, [走(a), 走(b)]))
        elif isinstance(node.op, ast.Sub):
            簿.事實.append(('加總', f'G{len(簿.事實)}', 0, 走(a), [總, 走(b)]))
        else:
            raise ValueError('關係式有不認得的運算')
        return 總
    try:
        式值 = 走(ast.parse(記['式'], mode='eval').body)
    except (ValueError, SyntaxError) as e:
        簿.未交.append(('圖形', str(e)))
        return False
    for 附式, 附值 in 記.get('附') or ():
        try:
            n = 走(ast.parse(附式, mode='eval').body)
        except (ValueError, SyntaxError) as e:
            簿.未交.append(('圖形', str(e)))
            return False
        簿.量名[n] = Fraction(附值)
    記['量'] = 名表
    答 = 量(None, 記['求'])
    if 記.get('反'):
        簿.量名[式值] = Fraction(記['反'][1])
        簿.事實.append(('比較', f'G{len(簿.事實)}', 0, 答, 名表[記['反'][0]], 物, '倍', Fraction(記['後倍'])))
        簿.問 = 答
        return True
    簿.事實.append(('比較', f'G{len(簿.事實)}', 0, 答, 式值, 物, '倍', Fraction(記['後倍'])))
    簿.問 = 答
    return True

def 解(q):
    if _多件(q):
        return None
    return 尺寸.解(q) or 圖形解(q)
_件數詞 = '(?:two|three|four|five|six|seven|eight|nine|ten|twelve|\\d+)'

def _多件(q):
    t = q.lower()
    if re.search(f'\\b{_件數詞} (?:identical |equal |same |congruent |matching |similar )?[a-z]+(?: [a-z]+)? (?:each|that each|which each)\\b', t):
        return True
    問 = 題文正規.切句(t.strip(), '舊無問號')[-1]
    return bool(re.search('\\b(?:combined|altogether|in all|both|all the|of the (?:two|three|four|five|\\d+))\\b', 問))
