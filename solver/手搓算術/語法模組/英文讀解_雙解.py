# -*- coding: utf-8 -*-
import os
import 引擎請求開關 as _請求
import re
import 句子成分 as _句成
from dataclasses import dataclass
from fractions import Fraction
歧義們 = ('混裝分裝', '起始量', '倍數多', '錢單位', 'and合計各自')

def 開(名=None):
    if _請求.取('雙解', '1') == '0':
        return False
    return 名 is None or os.environ.get(f'雙解_{名}', '1') != '0'

@dataclass(frozen=True)
class Lot:
    id: str
    count: int
    item: str
    source: str

@dataclass(frozen=True)
class Capacity:
    count: int
    item: str
    container: str
    source: str

def preview(lots, capacity, *, container, ask, scope=None, scope_source=None):
    from 分層.底層 import 世界
    if ask not in ('minimum', 'full') or container != capacity.container:
        return {'status': 'refuse', 'reason': 'unsupported_ask'}
    if scope not in (None, 'pooled', 'separate') or bool(scope) != bool(scope_source):
        return {'status': 'refuse', 'reason': 'invalid_scope_evidence'}
    if type(capacity.count) is not int or capacity.count <= 0 or (not all((capacity.item, capacity.container, capacity.source))):
        return {'status': 'refuse', 'reason': 'invalid_capacity'}
    if not 1 <= len(lots) <= 8 or len({lot.id for lot in lots}) != len(lots) or any((type(lot.count) is not int or lot.count < 0 or lot.item != capacity.item or (not lot.id) or (not lot.source) for lot in lots)):
        return {'status': 'refuse', 'reason': 'invalid_lots'}
    world = 世界()
    mode = '進位' if ask == 'minimum' else '捨去'
    alternatives = {}
    groups = {'pooled': (tuple(lots),), 'separate': tuple(((lot,) for lot in lots))}
    for policy in (scope,) if scope else groups:
        steps = []
        for group in groups[policy]:
            total = world.和((lot.count for lot in group)).值()
            quotient = world.除(total, capacity.count).值()
            rounded = world.取整(quotient, mode)
            steps.append({'lots': [lot.id for lot in group], 'inputs': [lot.source for lot in group], 'total': str(total), 'quotient': str(quotient), 'containers': int(rounded)})
        alternatives[policy] = {'value': int(world.和((s['containers'] for s in steps)).值()), 'steps': steps}
    evidence = {'scope_source': scope_source, 'capacity_source': capacity.source, 'unit': container, 'alternatives': alternatives}
    values = {result['value'] for result in alternatives.values()}
    if len(values) != 1:
        return {'status': 'ask', 'reason': 'packing_scope_unknown', 'question': '各批能混裝，還是每個容器只能裝同一批？', **evidence}
    status = 'ok' if scope or len(lots) == 1 else 'invariant'
    return {'status': status, 'value': values.pop(), **evidence}
_容器 = {'box', 'bag', 'baggie', 'crate', 'carton', 'case', 'pack', 'package', 'basket', 'container', 'jar', 'tray', 'bin', 'envelope', 'bundle', 'sack', 'packet', 'bucket', 'shelf', 'tin'}
_減動 = re.compile('\\b(?:ate|eat|eats|eaten|sold|sell|sells|gave|give|gives|given|lost|lose|loses|used|use|uses|broke|broken|took|take|takes|spent|threw|dropped|left|kept|keep|keeps|donated|returned|removed|need|needs|needed|more|fewer|less|than)\\b', re.I)
_禁混 = re.compile("\\b(?:(?:cannot|can't|don't|never|do not|must not|may not|should not|cannot be|can't be|must not be|may not be|should not be|not allowed to|not allowed to be)\\s+(?:mix|mixed|combine|combined)(?:\\s+them)?(?:\\s+together)?|no mixing)\\b", re.I)
_混字 = re.compile('\\b(?:mix(?:es|ed|ing)?|combin(?:e|es|ed|ing))\\b|\\b(?:pack|packs|packed|put|puts|place|placed)\\s+(?:them|both(?:\\s+batches)?|the\\s+batches|all(?:\\s+of\\s+them)?)\\s+together\\b', re.I)
_分字 = re.compile('\\b(?:separately|separate|separated|its own|their own|each kind|each type|each batch|each color|each flavor)\\b', re.I)
_功能 = {'in', 'on', 'at', 'of', 'to', 'for', 'from', 'and', 'or', 'but', 'with', 'into', 'per', 'each', 'every', 'a', 'an', 'the', 'if', 'how', 'she', 'he', 'they', 'it', 'her', 'his', 'their', 'them', 'is', 'are', 'was', 'were', 'had', 'has', 'have', 'more', 'less', 'than', 'this', 'that', 'there', 'then', 'when', 'so', 'as', 'by', 'left', 'total', 'altogether'}
_同容器 = {'baggie': 'bag', 'baggy': 'bag', 'packet': 'pack', 'package': 'pack'}

def _單(w):
    w = w.lower()
    if w in ('baggies', 'baggie'):
        return 'bag'
    if w.endswith('ies') and len(w) > 4:
        w = w[:-3] + 'y'
    elif w.endswith(('xes', 'ches', 'shes', 'sses')):
        w = w[:-2]
    elif w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        w = w[:-1]
    return _同容器.get(w, w)

def _句們(t):
    return [s for s in _句成.切句(t.strip()) if s]
_數 = '(\\d+(?:,\\d{3})*)'

def _容量(t):
    pats = [(f'{_數} ((?:[a-z\\-]+ ){{0,2}}?)([a-z]+) (?:in|into|per|for|to) (?:each|every|a|an|one) ([a-z]+)', 1, 3, 4), (f'\\b(?:each|every|one|a|an) ([a-z]+)(?: of [a-z]+)? (?:can hold|could hold|holds|hold|contains|contain|has|had|gets|fits|can fit|can take|takes) (?:exactly |only |up to )?{_數} ([a-z]+)', 2, 3, 1), (f'\\b(?:in|into|come in|came in) ([a-z]+) (?:of|with) {_數}(?: ([a-z]+))?', 2, 3, 1), (f'{_數} ([a-z]+) (?:per|a|each) ([a-z]+)\\b', 1, 2, 3)]
    for p, ci, ii, ki in pats:
        for m in re.finditer(p, t, re.I):
            k = _單(m.group(ki))
            if k not in _容器:
                continue
            item = m.group(ii)
            item = _單(item) if item else None
            if item in _容器 or item in ('in', 'each', 'it', 'them'):
                item = None
            n = int(m.group(ci).replace(',', ''))
            if n <= 0:
                continue
            return (n, item, k, m.span(ci), m.group(0))
    return None

def _問(t):
    問 = _句們(t)[-1] if _句們(t) else ''
    m = re.search('\\bhow many (full )?(?:[a-z\\-]+ ){0,2}?([a-z]+)\\b', 問, re.I)
    if not m:
        return (None, None, 問)
    k = _單(m.group(2))
    if k not in _容器:
        return (None, None, 問)
    if m.group(1) or (re.search('\\b(?:make|made|fill|filled|have|get|pack|packed)\\b', 問[m.end():], re.I) and (not re.search('\\b(?:need|needed|use|used|required|all of|all the|to hold all|to pack all)\\b', 問, re.I))):
        ask = 'full'
    elif re.search('\\b(?:need|needed|use|used|required|necessary|to hold all|to pack all|to put all)\\b', 問, re.I):
        ask = 'minimum'
    else:
        return (None, None, 問)
    return (k, ask, 問)

def 偵測混裝(t):
    k, ask, 問 = _問(t)
    if not k:
        return None
    cap = _容量(t)
    if not cap or cap[2] != k:
        return None
    n, item, _k, cpos, csrc = cap
    lots, 其他數 = ([], 0)
    for m in re.finditer('(?<![\\w.$])' + _數 + '(?![\\d.,]\\d)', t):
        if m.span(1) == cpos or cpos[0] <= m.start() < cpos[1]:
            continue
        後 = t[m.end():m.end() + 60]
        詞 = []
        for w in re.findall("[A-Za-z'\\-]+|[^\\sA-Za-z'\\-]", 後)[:4]:
            if not re.fullmatch("[A-Za-z'\\-]+", w) or w.lower() in _功能:
                break
            詞.append(_單(w))
        頭 = None
        if 詞:
            頭 = item if item in 詞 else 詞[-1]
        句 = next((s for s in _句們(t) if m.group(0) in s), '')
        if 頭 and (item is None or 頭 == item) and (頭 not in _容器) and (not _減動.search(句)):
            lots.append((m.group(1), 頭, 句))
        else:
            其他數 += 1
    if len(lots) < 2 or 其他數:
        return None
    if len({h for _, h, _ in lots}) != 1:
        return None
    item = item or lots[0][1]
    分 = _禁混.search(t) or _分字.search(t)
    混 = _混字.search(_禁混.sub(' ', t))
    if 分 and 混:
        return None
    scope, src = ('separate', 分.group(0)) if 分 else ('pooled', 混.group(0)) if 混 else (None, None)
    L = [Lot(f'lot{i + 1}', int(c.replace(',', '')), item, f'{c} {h}') for i, (c, h, _s) in enumerate(lots)]
    r = preview(L, Capacity(n, item, k, csrc), container=k, ask=ask, scope=scope, scope_source=src)
    r['lots'] = [x.count for x in L]
    r['capacity'] = n
    r['ask'] = ask
    return r

def _混裝(q, t, r, 解):
    p = 偵測混裝(t)
    if not p:
        return None
    if p['status'] == 'invariant':
        return {'不變': f"混裝／分裝都是 {p['value']}（{'＋'.join(map(str, p['lots']))}，每{p['unit']} {p['capacity']}）"}
    if p['status'] != 'ask':
        return None
    a = p['alternatives']
    lots = '＋'.join(map(str, p['lots']))
    return {'雙解': [{'條件': '各批可混裝', '答': a['pooled']['value'], '依據': f"({lots})÷{p['capacity']} {('進位' if p['ask'] == 'minimum' else '捨去')}"}, {'條件': '各批分開裝', '答': a['separate']['value'], '依據': '＋'.join((f"{s['quotient']}→{s['containers']}" for s in a['separate']['steps']))}], '問': p['question']}
_給 = '(?:gave|gives|give|handed|hands|sent|sends|passed|passes|donated|donates|mailed|lent|lends|gifted|gifts)'
_所 = '(?:his|her|their|the|my|our|a|an)'

def _起始量(q, t, r, 解):
    s們 = _句們(t)
    if not s們:
        return None
    問 = s們[-1]
    mq = re.search(f'\\bhow many\\b[^?]*?\\b(?:does|do|did|will) ({_所} )?([a-z]+) (?:now )?(?:have|own|get|receive)\\b', 問, re.I) or re.search(f'\\bhow many\\b[^?]*?\\b(?:has|have) ({_所} )?([a-z]+)(?: got)? now\\b', 問, re.I)
    if not mq:
        return None
    R = mq.group(2).lower()
    if R in ('he', 'she', 'they', 'it', 'you', 'we', 'i', 'them'):
        return None
    if re.search('\\b(?:receive|receives|received|get|got)\\b', 問, re.I) and (not re.search('\\bnow\\b', 問, re.I)):
        return None
    給量 = []
    for s in s們[:-1]:
        for m in re.finditer(f'\\b{_給} {_數} (?:[a-z\\-]+ ){{0,2}}?(?:to|for) (?:{_所} )?{re.escape(R)}\\b', s, re.I):
            給量.append(int(m.group(1).replace(',', '')))
        for m in re.finditer(f'\\b{_給} (?:{_所} )?{re.escape(R)} {_數}\\b', s, re.I):
            給量.append(int(m.group(1).replace(',', '')))
    if not 給量:
        return None
    for s in s們[:-1]:
        if re.search(f'\\b{re.escape(R)}\\b', s, re.I) and (not re.search(f'\\b{_給}\\b[^.]*\\b{re.escape(R)}\\b', s, re.I)):
            if re.search('\\d', s):
                return None
    if re.search(f'\\b{re.escape(R)}\\b[^.?]*\\b(?:has|had|have|owns|owned|already|started|collected|bought)\\b', ' '.join(s們[:-1]), re.I):
        return None
    人 = (mq.group(1) or '').strip()
    名 = f'{人} {R}'.strip()
    return {'雙解': [{'條件': f'{名} 原本 0 個（只算收到的）', '答': sum(給量), '依據': '＋'.join(map(str, 給量))}, {'條件': f'{名} 的起始量題目沒說', '答': '拒'}]}
_倍 = re.compile('\\b(\\d+(?:\\.\\d+)?) times more\\b((?:(?! than\\b)[^.?!,])*?)\\s*\\bthan\\b', re.I)
_質 = {'money', 'water', 'time', 'milk', 'juice', 'sand', 'flour', 'sugar', 'rice', 'paint', 'food', 'candy', 'salary', 'cash', 'weight', 'gas', 'oil'}

def _倍數多(q, t, r, 解):
    m = _倍.search(t)
    if not m or 解 is None:
        return None
    n = Fraction(m.group(1))
    mid = m.group(2)
    many = 'much' if any((w.lower() in _質 for w in re.findall('[a-z]+', mid, re.I))) else 'many'

    def 改(k):
        kk = str(k.numerator) if k.denominator == 1 else str(float(k))
        return t[:m.start()] + f'{kk} times as {many}{mid} as' + t[m.end():]
    out = []
    for 條, k in ((f'{m.group(1)} times more＝×{n}（預設）', n), (f'{m.group(1)} times more＝×{n + 1}（多出 N 倍）', n + 1)):
        try:
            r2 = 解(改(k))
        except Exception:
            r2 = {}
        if r2.get('status') != 'ok' or r2.get('value') is None:
            return None
        out.append({'條件': 條, '答': r2['value']})
    if Fraction(str(out[0]['答'])) == Fraction(str(out[1]['答'])):
        return None
    return {'雙解': out}
_分字s = re.compile('\\b(?:cents?|¢|penny|pennies|nickels?|dimes?|quarters?)\\b|¢', re.I)
_元字 = re.compile('\\$|\\bdollars?\\b|\\bbills?\\b', re.I)
_硬幣 = re.compile('\\b(?:penny|pennies|nickels?|dimes?|quarters?)\\b', re.I)

def _錢單位(q, t, r, 解):
    s們 = _句們(t)
    if not s們 or r.get('status') != 'ok' or r.get('value') is None:
        return None
    問 = s們[-1]
    if not re.search('\\bhow much (?:money|change|more money|did|does|do|will|is|was)\\b', 問, re.I):
        return None
    if _分字s.search(問) or _元字.search(問) or re.search('\\bin (?:cents|dollars)\\b', 問, re.I):
        return None
    前 = ' '.join(s們[:-1])
    有分 = bool(re.search('\\bcents?\\b|¢', 前, re.I))
    有元 = bool(_元字.search(前))
    if not (有分 and 有元 or (_硬幣.search(前) and (not 有分) and (not 有元))):
        return None
    try:
        v = Fraction(str(r['value']))
    except Exception:
        return None
    元答, 分答 = (v, v * 100)
    if 分答.denominator != 1:
        return None
    return {'雙解': [{'條件': '答案以 dollars 計', '答': 元答}, {'條件': '答案以 cents 計', '答': 分答}]}

def _and合計各自(q, t, r, 解):
    import 英文讀解_事件句正規 as _事正
    d = _事正.雙意讀法(q)
    if not d or 解 is None:
        return None
    題, 各 = d
    try:
        r2 = 解(題)
    except Exception:
        r2 = {}
    if r2.get('status') != 'ok' or r2.get('value') is None:
        return None
    return {'雙解': [{'條件': 'A、B 合計 N（同 a total of）', '答': r2['value']}, {'條件': 'A、B 各 N', '答': Fraction(各)}]}
_偵 = {'混裝分裝': _混裝, '起始量': _起始量, '倍數多': _倍數多, '錢單位': _錢單位, 'and合計各自': _and合計各自}
_選名 = {'混裝分裝': {'混裝': 0, '分裝': 1}, '起始量': {'原本0': 0, '拒': 1}, '倍數多': {'N': 0, 'N+1': 1}, '錢單位': {'dollars': 0, 'cents': 1}, 'and合計各自': {'合計': 0, '各自': 1}}

def _訂正選(q, 歧義, 雙):
    try:
        import sys
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '工具')
        if here not in sys.path:
            sys.path.append(here)
        import 訂正吸收 as _訂
        選, d = _訂.選讀法(q, 歧義)
    except Exception:
        return
    i = _選名.get(歧義, {}).get(選) if 選 else None
    if i is not None and i < len(雙):
        雙[i]['訂正選'] = True
        雙[i]['訂正'] = d.get('id')

def 偵測(q, r, 數字詞=None, 解=None):
    t = 數字詞(q) if 數字詞 else q
    for 名, f in _偵.items():
        if not 開(名):
            continue
        try:
            d = f(q, t, r, 解)
        except Exception:
            d = None
        if d:
            d['歧義'] = 名
            if d.get('雙解'):
                _訂正選(q, 名, d['雙解'])
            return d
    return None

def 掛(q, r, 數字詞=None, 解=None):
    if not 開():
        return r
    d = 偵測(q, r, 數字詞, 解)
    if not d:
        return r
    if d.get('雙解'):
        return dict(r, 雙解=d['雙解'], 雙解歧義=d['歧義'])
    if d.get('不變'):
        return dict(r, 雙解不變=d['不變'])
    return r

def 自測():
    from dataclasses import replace
    capacity = Capacity(9, 'pencil', 'box', 's3: 9 pencils per box')
    first = Lot('first', 37, 'pencil', 's1: 37 pencils')
    second = Lot('second', 55, 'pencil', 's2: 55 pencils')
    pairs = [first, second]
    old = [first, replace(second, count=54, source='s2: 54 pencils')]
    changed = [replace(first, count=13, source='s1: 13 pencils'), replace(second, count=17, source='s2: 17 pencils')]

    def measure(lots=pairs, cap=capacity, *, ask='minimum', container='box', scope=None):
        return preview(lots, cap, ask=ask, container=container, scope=scope, scope_source=f's4: {scope}' if scope else None)
    cases = [(measure(scope='pooled'), 'ok', 11), (measure(scope='separate'), 'ok', 12), (measure(), 'ask', None), (measure(old), 'invariant', 11), (measure(changed, scope='pooled'), 'ok', 4), (measure(changed, scope='separate'), 'ok', 4), (measure(changed, ask='full', scope='pooled'), 'ok', 3), (measure(changed, ask='full', scope='separate'), 'ok', 2), (measure(changed, ask='full'), 'ask', None), (measure(changed, replace(capacity, count=7, source='s3: 7 pencils per box'), scope='separate'), 'ok', 5), (measure([first]), 'ok', 5), (measure([replace(first, count=0), replace(second, count=0)], scope='pooled'), 'ok', 0), (measure([first, replace(second, item='pen')]), 'refuse', None), (measure(container='bag'), 'refuse', None), (measure(cap=replace(capacity, count=0)), 'refuse', None), (measure([first, first]), 'refuse', None), (measure([first, replace(second, source='')]), 'refuse', None), (measure(cap=replace(capacity, source='')), 'refuse', None), (preview(pairs, capacity, container='box', ask='minimum', scope='pooled'), 'refuse', None), (measure(ask='cost'), 'refuse', None)]
    for i, (res, st, v) in enumerate(cases):
        assert (res['status'], res.get('value')) == (st, v), (i, res)
    e = [('A shop has two batches of pencils: 37 pencils and 55 pencils. Each box holds 9 pencils. How many boxes are needed?', '混裝分裝', [11, 12]), ('A shop has 37 pencils and 54 pencils. Each box holds 9 pencils. How many boxes are needed?', None, None), ('Robin was making baggies of cookies with 6 cookies in each bag. If she had 23 chocolate chip cookies and 25 oatmeal cookies, how many baggies could she make?', '混裝分裝', [8, 7]), ('Robin was making baggies of cookies with 6 cookies in each bag. If she had 23 chocolate chip cookies and 25 oatmeal cookies, how many baggies could she make if she mixed them together?', None, None), ('Noah gifted 9 toys to his cousin. How many toys does his cousin have now?', '起始量', [9, '拒']), ('Kate gave the clerk $1.00. Her candy cost 54 cents. How much change should Kate get back?', '錢單位', [Fraction(23, 50), 46])]

    def Q(scope='', first=37, second=55, capacity=9, ask='How many boxes are needed?'):
        return f'A shop has {first} pencils in its first batch and {second} pencils in its second batch. Each box holds {capacity} pencils. {scope} {ask}'
    卡 = [(Q(), 'ask', [11, 12]), (Q(ask='How many boxes are needed altogether?'), 'ask', [11, 12]), (Q(ask='How many boxes are needed for all of them?'), 'ask', [11, 12]), (Q(second=54), 'invariant', [11, 11]), (Q('They may mix them together.'), 'ok', [11]), (Q('They pack both batches together.'), 'ok', [11]), (Q('They pack the two batches separately.'), 'ok', [12]), (Q('They must not mix them together.'), 'ok', [12]), (Q('The batches cannot be mixed.'), 'ok', [12]), (Q('No mixing is allowed.'), 'ok', [12]), (Q('They must not mix them. They may mix them.'), None, []), (Q(first=13, second=17, ask='How many full boxes can they fill?'), 'ask', [3, 2]), (Q('They must not mix them.', first=13, second=17, capacity=7), 'ok', [5]), (Q().replace('55 pencils', '55 pens'), None, [])]
    for q, st, vs in 卡:
        p = 偵測混裝(q) or {}
        got = (p.get('status'), [a['value'] for a in p.get('alternatives', {}).values()])
        assert got == (st, vs), (q, got)
    cases += [None] * len(卡)
    rr = {'status': 'ok', 'value': Fraction(23, 50)}
    for q, 名, 答 in e:
        d = 偵測(q, rr if 名 == '錢單位' else {'status': 'refuse'})
        got = (d or {}).get('雙解')
        assert (d or {}).get('歧義') == 名 if got else 名 is None, (q, d)
        if 答:
            assert [x['答'] for x in got] == 答, (q, got)
    return len(cases) + len(e)
if __name__ == '__main__':
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    print('自測通過', 自測(), '例')
