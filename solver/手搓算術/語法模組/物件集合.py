# -*- coding: utf-8 -*-
import re

def _表():
    import 問句讀法
    return 問句讀法.載().get('物件集合', {})

def _W():
    import 世界事實
    return 世界事實

def 持有者們(句: str, 位: int) -> frozenset:
    表 = _表()
    非名 = set(表.get('非人名首詞', []))
    動 = '|'.join(map(re.escape, 表.get('持有動詞', []))) or 'has'
    前 = 句[:位]
    名 = '[A-Z][a-z]+'
    m = re.search(f"\\b({名})'s?\\s+(?:[a-z]+\\s+){{0,2}}$", 前)
    if m and m.group(1) not in 非名:
        return frozenset([m.group(1)])
    m = re.match(f'^\\s*((?:{名})(?:\\s*,\\s*{名})*(?:,?\\s+and\\s+{名})?)\\s+(?:also\\s+|both\\s+)?(?:{動})\\s+(?:(?:a|an|the|one|their|his|her)\\s+)?(?:[a-z]+\\s+){{0,2}}$', 前)
    if not m:
        return frozenset()
    們 = re.findall(名, m.group(1))
    if not 們 or any((x in 非名 for x in 們)):
        return frozenset()
    return frozenset(們)

def 件持有(讀者) -> dict:
    import 每句出事實 as M
    W = _W()
    _, 句提 = W._形件(讀者)
    句們 = M._句們(讀者.原文 or '')
    out = {}
    for i, 提們 in 句提.items():
        s = 句們[i] if i < len(句們) else ''
        for 位, k in 提們:
            h = 持有者們(s, 位)
            if k > 0 and h:
                out[k] = out.get(k, frozenset()) | h
    return out

def _件們(讀者):
    W = _W()
    件形, _ = W._形件(讀者)
    主 = W._件主們(讀者)
    持 = 件持有(讀者)
    return [{'名': f'件{k}', '件': k, '形': f, '主': 主.get(k, set()), '持': 持.get(k, frozenset())} for k, f in enumerate(件形, 1)]

def _拆指(片: str):
    import 每句出事實 as M
    W = _W()
    表 = _表()
    泛 = set(表.get('泛名詞', []))
    片 = 片.strip().strip(',')
    m = re.fullmatch(f"(?:(?P<人>[A-Z][a-z]+)'s?|(?P<代>their|his|her|its|the|both|all(?: the)?|both the|the two|the 2|these|those))?\\s*(?P<數>two|2|three|3|both)?\\s*(?P<形>{W._形})?\\s*(?P<名>[a-z]+)?", 片, re.I)
    if not m or not (m.group('人') or m.group('形') or m.group('名')):
        return None
    名 = (m.group('名') or '').lower()
    形 = m.group('形')
    if 名 and re.fullmatch(W._形 + 's?', 名):
        形, 名 = (re.sub('s$', '', 名), '')
    代 = (m.group('代') or '').lower()
    數 = (m.group('數') or '').lower() or ('two' if 代 in ('the two', 'the 2') else '')
    群 = bool(數) or 代 in ('their', 'both', 'both the', 'all', 'all the', 'these', 'those') or (名.endswith('s') and M._幹(名) != 名)
    return {'人': m.group('人'), '形': W._形歸.get((形 or '').lower(), (形 or '').lower()) or None, '名': '' if 名 in 泛 or M._幹(名) in 泛 else M._幹(名), '群': 群, '數': {'two': 2, '2': 2, 'both': 2, 'three': 3, '3': 3}.get(數) or (2 if 代.startswith('both') else None)}

def _綁(讀者, 指, 件們):
    約 = []
    if 指['人']:
        約.append({'名': f"持有者 {指['人']}", '種': '硬', '判': lambda e, _c, _p: 指['人'] in e['持']})
    if 指['形']:
        約.append({'名': f"形狀 {指['形']}", '種': '硬', '判': lambda e, _c, _p: e['形'] == 指['形']})
    if 指['名']:
        約.append({'名': f"名詞 {指['名']}", '種': '硬', '判': lambda e, _c, _p: 指['名'] in e['主']})
    if 指['群']:
        留 = [e for e in 件們 if all((c['判'](e, 件們, None) for c in 約))]
        if not 留 or (指['數'] and len(留) != 指['數']):
            return None
        return [e['件'] for e in 留]
    import 吸附
    工具 = 吸附._指稱工具()
    if 工具 is None:
        return None
    結 = 工具.找指稱(指.get('文', ''), {'實體': 件們}, None, 約)
    if 結.get('狀態') != '綁定':
        return None
    實 = 結.get('實體')
    實 = 實[0] if isinstance(實, list) else 實
    return [實['件']] if isinstance(實, dict) else [e['件'] for e in 件們 if e['名'] == 實]

def 物件問(讀者, 問句):
    表 = _表()
    比詞 = 表.get('比大詞', {})
    合詞 = 表.get('合計詞', [])
    q = 問句.strip()
    r = _差問(讀者, 問句)
    if r != '不歸':
        return r
    m = re.search(f"(?i)\\bhow much ({'|'.join(map(re.escape, 比詞))}) (?:is|are) (.+?) than (.+?)\\s*\\??$", q) if 比詞 else None
    if m:
        左, 右 = m.group(2, 3)
        面積 = '(?i)^(?:the )?area of\\s+'
        if re.match(面積, 左) and re.match(面積, 右):
            左, 右 = (re.sub(面積, '', 左), re.sub(面積, '', 右))
        a, b = (_拆指(左), _拆指(右))
        if a and b:
            a['文'], b['文'] = (m.group(2), m.group(3))
        return _比問(讀者, a, b, 比詞[m.group(1).lower()])
    m = re.search(f"(?i)\\b(?:{'|'.join(map(re.escape, 合詞))}) area of (.+?)\\s*\\??$", q) if 合詞 else None
    if m:
        片們 = [x for x in re.split('(?i)\\s*,\\s*(?:and\\s+)?|\\s+and\\s+', m.group(1)) if x.strip()]
        指們 = [_拆指(x) for x in 片們]
        for x, p in zip(指們, 片們):
            if x:
                x['文'] = p
        return _合問(讀者, 指們)
    return '不歸'

def _面積解(讀者, 件號們, 用全=True):
    W = _W()
    件形, _ = W._形件(讀者)
    全 = W._類狀(讀者, '幾何')
    if not 全 or any((d.get('件') not in 件號們 for d in 全)):
        return (None, None, '世界事實·幾何：有不屬於所問物件（或屬哪件不明）的數')
    別 = W._別人的數(讀者, {d['名'] for d in 全})
    if 別:
        return (None, None, f"世界事實·幾何：還有別的讀者讀的數沒接到所求（{'、'.join(別[:3])}）")
    單們 = {W._單(d['項']['單位']) for d in 全 if d['項']['單位']}
    if len(單們) != 1 or str(W.量綱(next(iter(單們)))[0]).endswith('^2'):
        return (None, None, '世界事實·幾何：物件的長度單位不唯一')
    問 = {'單位': f'square {單們.pop()}', '每': None, '詞': ['area'], '剩': False}
    名們 = {}
    for k in 件號們:
        等們 = W._形等們(件形[k - 1])
        if not 等們:
            return (None, None, f'世界事實·幾何：{件形[k - 1]} 沒有等式')
        名們[k], 因 = W._幾何件解(讀者, 等們, [d for d in 全 if d['件'] == k], 問, f'g{k}_')
        if 因:
            return (None, None, 因)
    return (名們, 問, None)

def _登物件(讀者, 名們, 件們):
    簿 = 讀者.簿
    for e in 件們:
        k = e['件']
        if k not in 名們 or not e['持']:
            continue
        名詞 = next(iter(e['主'])) if len(e['主']) == 1 else e['形']
        物 = 簿.物號(' '.join(sorted(e['持']) + [名詞, f'件{k}']))
        for p in sorted(e['持']):
            ID = f'W物件{k}.{p}'
            簿.事實.append(('量', ID, 0, 簿.人號(p), 物, 1))
            簿.行角色[ID] = f"物件 件{k}（{e['形']}；面積 {名們[k]}）持有者 {p}"

def _收尾(讀者, 和名, 問, 名們):
    W = _W()
    簿 = 讀者.簿
    物 = 簿.物號('幾何')
    簿.量名['答'] = None
    W._設(讀者, '換', dict(問, 值=1))
    簿.事實.append(('比較', 'W幾何問', 讀者.t, 和名, '答', 物, '倍', '換'))
    簿.問 = '答'
    讀者.未接 = getattr(讀者, '未接', set()) - {d['名'] for d in W._類狀(讀者, '幾何')}
    return None

def _比問(讀者, a, b, 向):
    if not a or not b or a['群'] or b['群']:
        return '世界事實·幾何：比大小的兩邊要各指一個物件'
    件們 = _件們(讀者)
    ka, kb = (_綁(讀者, a, 件們), _綁(讀者, b, 件們))
    if not ka or not kb or ka == kb:
        return f"世界事實·幾何：比大小的物件指涉不明（{a.get('文')}／{b.get('文')}）"
    ka, kb = (ka[0], kb[0])
    名們, 問, 因 = _面積解(讀者, [ka, kb])
    if 因:
        return 因
    大, 小 = (ka, kb) if 向 == '大' else (kb, ka)
    簿 = 讀者.簿
    差 = 簿.新量名('物件差')
    簿.量名[差] = None
    簿.事實.append(('比較', 'W物件差', 讀者.t, 名們[大], 差, 簿.物號('幾何'), '差', 名們[小]))
    _登物件(讀者, 名們, 件們)
    return _收尾(讀者, 差, 問, 名們)

def _合問(讀者, 指們):
    if len(指們) == 1 and 指們[0] and (not 指們[0]['群']):
        return '不歸'
    if not 指們 or any((x is None for x in 指們)):
        return '世界事實·幾何：合計面積的物件讀不出'
    件們 = _件們(讀者)
    號們 = []
    for x in 指們:
        k = _綁(讀者, x, 件們)
        if not k:
            return f"世界事實·幾何：合計面積的物件指涉不明（{x.get('文')}）"
        號們 += [n for n in k if n not in 號們]
    if len(指們) > 1 and len(號們) != len(指們):
        return '世界事實·幾何：合計的物件有重複指到同一件'
    名們, 問, 因 = _面積解(讀者, 號們)
    if 因:
        return 因
    簿 = 讀者.簿
    if len(號們) == 1:
        和 = 名們[號們[0]]
    else:
        和 = 簿.新量名('物件和')
        簿.量名[和] = None
        簿.事實.append(('加總', 'W物件和', 讀者.t, 和, [名們[k] for k in 號們]))
    _登物件(讀者, 名們, 件們)
    return _收尾(讀者, 和, 問, 名們)

def _差問(讀者, 問句):
    import 每句出事實 as M
    import 問句讀法
    W = _W()
    表 = 問句讀法.載().get('幾何組合', {})
    差詞, 內詞, 含詞 = (表.get('差詞', []), 表.get('內詞', []), 表.get('含詞', []))
    if not 差詞:
        return '不歸'
    s = 問句.lower()
    m = re.search('\\barea of (?:the |its )?([a-z]+),? (?:' + '|'.join(map(re.escape, 差詞)) + ') (?:the |its )?([a-z]+)\\b', s)
    if not m:
        return '不歸'
    a, b = (M._幹(m.group(1)), M._幹(m.group(2)))
    件形, _ = W._形件(讀者)
    主 = W._件主們(讀者)
    if len(件形) != 2 or sorted(主) != [1, 2] or any((len(v) != 1 for v in 主.values())) or (主[1] == 主[2]):
        return f'世界事實·幾何：面積差要兩件圖形各有一個不同的屬主名詞（{主}）'
    ka = [k for k, v in 主.items() if a in v]
    kb = [k for k, v in 主.items() if b in v]
    if len(ka) != 1 or len(kb) != 1 or ka == kb:
        return f'世界事實·幾何：問句的屬主 {a}／{b} 對不上唯一的圖形'
    ka, kb = (ka[0], kb[0])
    A, B = (m.group(1), m.group(2))
    內 = '|'.join(map(re.escape, 內詞))
    含 = '|'.join(map(re.escape, 含詞))
    在內 = False
    for 句 in M._句們(讀者.原文 or '')[:-1]:
        t = 句.lower()
        if not re.search(f'\\b{re.escape(B)}\\b', t):
            continue
        if 內 and re.search(f'\\b(?:{內})\\s+(?:(?:the|a|an|its)\\s+)?(?:(?:{W._形})\\s+)?(?:{re.escape(A)}|it)\\b', t):
            在內 = True
        if 含 and re.search(f'\\b{re.escape(A)}\\b.*\\b(?:{含})\\b.*\\b{re.escape(B)}\\b', t):
            在內 = True
    if not 在內:
        return f'世界事實·幾何：被減的 {B} 沒寫在 {A} 裡面（不猜）'
    if any(('比' in d for d in W._類狀(讀者, '幾何'))):
        return '世界事實·幾何：面積差有屬性比較的數'
    名們, 問, 因 = _面積解(讀者, [1, 2])
    if 因:
        return 因
    簿 = 讀者.簿
    差 = 簿.新量名('幾何差')
    簿.量名[差] = None
    簿.事實.append(('比較', 'W幾何差', 讀者.t, 名們[ka], 差, 簿.物號('幾何'), '差', 名們[kb]))
    _登物件(讀者, 名們, _件們(讀者))
    return _收尾(讀者, 差, 問, 名們)
