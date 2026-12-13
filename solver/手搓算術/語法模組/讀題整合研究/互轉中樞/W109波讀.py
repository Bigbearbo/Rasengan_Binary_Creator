# -*- coding: utf-8 -*-
import importlib, re, sys
from fractions import Fraction
import 混合入口_守門 as G
import 共用前處理 as P
_NUM = re.compile('-?\\d+(?:\\.\\d+)?(?:/\\d+)?')
_mods = None
_快 = {}
_非事實 = re.compile('target|goal|plan|want|need|require|query|question|condition|hypo|horizon|schedule|context|location|purpose|capacity|scope', re.I)

def _載():
    global _mods
    if _mods is None:
        根 = G.預設規則根
        G._載入(None)
        _mods = {}
        with G._換入():
            if str(根) not in sys.path:
                sys.path.insert(0, str(根))
            for d in sorted(根.iterdir()):
                if d.is_dir() and d.name.startswith('wave') and (d / 'candidate.py').exists():
                    try:
                        _mods[d.name] = importlib.import_module(d.name + '.candidate')
                    except Exception:
                        pass
    return _mods

def _sing(w):
    w = str(w or '').strip().lower()
    w = re.sub('^(?:a|an|the)\\s+', '', w)
    last = w.split()[-1] if w else w
    if last.endswith('ies') and len(last) > 4:
        last = last[:-3] + 'y'
    elif last.endswith(('ses', 'xes', 'ches', 'shes')):
        last = last[:-2]
    elif last.endswith('s') and (not last.endswith('ss')) and (len(last) > 3):
        last = last[:-1]
    return ' '.join(w.split()[:-1] + [last]) if w else w

def _名(e, *ks):
    for k in ks:
        v = e.get(k)
        if isinstance(v, str) and v.strip() and (not _NUM.fullmatch(v.strip())):
            return v.strip().lower()
    return None

def _數(e, *ks):
    for k in ks:
        v = e.get(k)
        if v is not None and _NUM.fullmatch(str(v).strip()):
            return str(v).strip()
    return None
_靜 = re.compile('\\b(has|have|had|owns?|owned|contains?|contained|holds?|held|there (?:is|are|was|were))\\b', re.I)
_動 = re.compile('\\b(buy|buys|bought|sell|sells|sold|add|adds|added|give|gives|gave|lose|loses|lost|spend|spends|spent|eat|eats|ate|went|goes|go|get|gets|got|receive|receives|received|use|uses|used|make|makes|made|earn|earns|earned|pay|pays|paid)\\b', re.I)
_意圖 = re.compile('\\b(wants?|wanted|needs?|needed|plans?|planned|hopes?|goal|would like|going to|will)\\b', re.I)

def _在原文(v, src):
    v = str(v)
    if '/' in v:
        return v in src
    try:
        f = Fraction(v)
    except (ValueError, ZeroDivisionError):
        return False
    nums = {Fraction(x.replace(',', '')) for x in re.findall('\\d[\\d,]*(?:\\.\\d+)?', src)}
    words = {'half': Fraction(1, 2), 'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3, 'quarter': Fraction(1, 4), 'third': Fraction(1, 3)}
    nums |= {w for k, w in words.items() if re.search(f'\\b{k}\\b', src, re.I)}
    nums |= {Fraction(n, 100) for n in list(nums) if '%' in src}
    return f in nums

def 投影(e):
    rel = str(e.get('relation') or e.get('kind') or e.get('type') or '')
    src = str(e.get('raw_source') or e.get('source') or '')
    主 = _名(e, 'owner', 'actor', 'subject', 'role', 'target', 'person', 'buyer', 'agent')
    物 = _名(e, 'unit', 'item', 'product', 'commodity', 'noun')
    if 物 and isinstance(e.get('category'), str) and e['category'].strip():
        物 = f"{e['category'].strip().lower()} {物}"
    ratio, off = (_數(e, 'ratio', 'multiplier', 'coefficient', 'factor'), _數(e, 'offset', 'difference', 'delta'))
    基 = _名(e, 'base_owner', 'reference', 'base', 'compared_to', 'other')
    if _意圖.search(src) or e.get('phase') in ('planned', 'hypothetical') or e.get('conditional'):
        return None
    if (ratio or off) and 主 and 基 and 物:
        if any((x and (not _在原文(x, src)) for x in (ratio, off))):
            return None
        u = _sing(物)
        ref = f'have({基}, {u}, ?, -)'
        if ratio and Fraction(ratio) != 1 and (not (off and Fraction(off) != 0)):
            return [f'have({主}, {u}, mul({ratio}, {ref}), -)']
        if off and (not ratio or Fraction(ratio) == 1):
            return [f'have({主}, {u}, add({ref}, {off}), -)']
        if ratio and off:
            return [f'have({主}, {u}, add(mul({ratio}, {ref}), {off}), -)']
        return None
    if _意圖.search(src) or e.get('phase') in ('planned', 'hypothetical') or e.get('conditional'):
        return None
    量 = _數(e, 'amount', 'quantity', 'count', 'value', 'rate')
    if 量 and (not _在原文(量, src)):
        return None
    每 = _名(e, 'active_unit', 'per_unit', 'basis_unit', 'per', 'denominator_unit', 'clock')
    if 量 and 每 and 物 and re.search('rate|speed|per|yield|wage|pay', rel + ' ' + ' '.join(map(str, e.keys())), re.I):
        if e.get('active_time') not in (None, '1', 1):
            return None
        return [f"rate({主 or '-'}, {_sing(物)}, {量}, {_sing(每)})"]
    價 = _數(e, 'price', 'unit_price', 'cost')
    if 價 and 物 and re.search('price|cost|catalog', rel, re.I) and _在原文(價, src):
        return [f'price({_sing(物)}, {價})']
    if 量 and 物 and ('/' in 物) and re.fullmatch('(?:usd|dollars?|\\$)/.+', 物):
        return [f"price({_sing(物.split('/', 1)[1])}, {量})"]
    if 量 and 主 and 物 and (not _非事實.search(rel)) and (not ratio) and (not off) and (not e.get('activity')) and _靜.search(src) and (not _動.search(src)):
        return [f'have({主}, {_sing(物)}, {量}, -)']
    return None

def _走(x, out, depth=0):
    if depth > 6:
        return
    if isinstance(x, dict):
        if 'raw_source' in x or 'source' in x:
            out.append(x)
        for v in x.values():
            _走(v, out, depth + 1)
    elif isinstance(x, (list, tuple)):
        for v in x:
            _走(v, out, depth + 1)

def 讀題(q):
    if q in _快:
        return _快[q]
    mods = _載()
    sents = P.sentences(q)
    by = {}
    bad = set()
    with G._換入():
        for f, m in mods.items():
            fn = getattr(m, 'parse', None)
            if fn is None:
                continue
            try:
                r = fn(q)
            except Exception:
                continue
            if not r or (isinstance(r, dict) and ('refusal' in r or r.get('status') in ('refused', 'unsupported'))):
                continue
            ev = []
            _走(r, ev)
            per = {}
            for e in ev:
                s0 = re.sub('\\s+', ' ', str(e.get('raw_source') or e.get('source') or '')).strip().lower().rstrip('.')
                hits = [n for n, s in enumerate(sents, 1) if s0 and s0 in re.sub('\\s+', ' ', s).lower()]
                if len(hits) != 1:
                    continue
                g = 投影(e)
                if g:
                    per.setdefault(hits[0], [])
                    for x in g:
                        if x not in per[hits[0]]:
                            per[hits[0]].append(x)
            for n, v in per.items():
                key = tuple(sorted(v))
                if n in by and tuple(sorted(by[n])) != key:
                    bad.add(n)
                else:
                    by[n] = v
    out = {n: v for n, v in by.items() if n not in bad}
    _快[q] = out
    return out

def 讀句(句, q, n, 全句):
    return list(讀題(q).get(n) or [])
