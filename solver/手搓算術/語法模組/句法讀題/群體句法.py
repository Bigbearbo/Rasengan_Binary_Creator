# -*- coding: utf-8 -*-
from __future__ import annotations
import json, re
from pathlib import Path
from functools import lru_cache
from fractions import Fraction as F
W = '[A-Za-z]+'
NAME = "[A-Za-z][A-Za-z'-]*"
INT = '(?:[0-9]+(?:,[0-9]{3})*|[A-Za-z]+)'
QTY = '(?:[0-9]+(?:,[0-9]{3})*(?:\\.\\d+)?\\s*(?:%|percent)|[0-9]+/[0-9]+|(?:[A-Za-z]+|[0-9]+)\\s+(?:halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?|half)|half|[A-Za-z]+\\s+percent|' + INT + ')'
PRED = f'(?:a\\s+|an\\s+)?{W}'
REF = f"(?:these|those|them|the\\s+{W}|{NAME}['’]s\\s+{W})"
ANCHOR = re.compile(f'(?P<owner>{NAME})\\s+(?P<verb>has|owns)\\s+(?P<num>{INT})\\s+(?P<group>{W})\\.', re.I)
PARTS = [('部分量前置', re.compile(f'(?P<qty>{QTY})\\s+of\\s+(?P<ref>{REF})\\s+(?P<cop>are|is)\\s+(?P<attr>{PRED})\\.', re.I)), ('部分群前置', re.compile(f'of\\s+(?P<ref>{REF})\\s*,\\s*(?P<qty>{QTY})\\s+(?P<cop>are|is)\\s+(?P<attr>{PRED})\\.', re.I))]
REST = re.compile(f'(?P<ref>the rest(?: of (?:{REF}))?|the remaining {W})\\s+are\\s+(?P<attr>{PRED})\\.', re.I)
EACH = re.compile(f"(?P<ref>(?:each|every) {W}|each of (?:the|these|those) {W}|each of them|each of {NAME}['’]s {W})\\s+(?P<verb>has|holds|contains)\\s+(?P<num>{INT})\\s+(?P<item>{W})\\.", re.I)
NONATTR = set('more less fewer most least many much few several enough other same different all none some both each every any only another total remaining left next previous certain possible probable unknown likely'.split())

@lru_cache(maxsize=4)
def tables(root):
    p = Path(root) / '知識庫'
    c = json.loads((p / '概念說法.json').read_text(encoding='utf-8'))['概念']
    return ({x['概念']: x for x in c}, json.loads((p / '基礎詞.json').read_text(encoding='utf-8'))['詞'], json.loads((p / '名詞類別_WordNet.json').read_text(encoding='utf-8'))['詞'])

def integer(raw, P):
    w = raw.lower()
    if re.fullmatch('\\d+(?:,\\d{3})*', w):
        return int(w.replace(',', ''))
    return P.基數.get(w)

def quantity(raw, P):
    w = ' '.join(raw.lower().split())
    if w.endswith('%') or w.endswith(' percent'):
        a = w[:-1].strip() if w.endswith('%') else w[:-8].strip()
        try:
            v = F(a.replace(',', '')) if re.fullmatch('\\d+(?:,\\d{3})*(?:\\.\\d+)?', a) else F(integer(a, P))
        except (TypeError, ValueError, ZeroDivisionError):
            return None
        if not 0 <= v <= 100:
            return None
        surface = a.replace(',', '') if re.fullmatch('\\d[\\d,.]*', a) else str(v)
        return ('ratio', v / 100, f'{surface}/100', v, {'%'})
    if w == 'half':
        return ('ratio', F(1, 2), '1/2', F(1, 2), {'分', '倍'})
    if re.fullmatch('\\d+/\\d+', w):
        try:
            v = F(w)
        except ZeroDivisionError:
            return None
        if not 0 <= v <= 1:
            return None
        return ('ratio', v, w, v, {'分'})
    parts = w.split()
    if len(parts) == 2 and parts[1] in P.分母:
        a = 1 if parts[0] == 'a' else integer(parts[0], P)
        if a is None:
            return None
        b = P.分母[parts[1]]
        v = F(a, b)
        if not 0 <= v <= 1:
            return None
        return ('ratio', v, f'{a}/{b}', v, {'分', '倍'})
    n = integer(w, P)
    if n is None or n < 0:
        return None
    return ('count', F(n), str(n), F(n), {'n'})

def noun(raw, P, base, wn):
    if raw.lower() != raw:
        return None
    choices = {x[1] for x in P._還原()._候選(raw.lower()) if x[0] == 'n'}
    if len(choices) != 1:
        return None
    x = next(iter(choices))
    b = base.get(x, {})
    w = wn.get(x, {})
    if w.get('子類') == '度量單位' or b.get('分類') in ('時間單位', '貨幣單位', '量測單位', '功能詞'):
        return None
    if not (w.get('類別') in {'食物', '植物', '動物', '可數人造物', '人', '其他實體', '物質'} or any((c in {'食物', '植物', '動物', '可數人造物', '人', '其他實體', '物質'} for c in w.get('其他義類別', [])))):
        return None
    return x

def container(noun, base, wn):
    b = base.get(noun, {})
    w = wn.get(noun, {})
    return b.get('分類') == '容器' or 'container.n.01' in [w.get('義'), *w.get('is_a', [])]

def attribute(raw, base, group, P, wn, cop='are'):
    x = raw.lower()
    b = base.get(x, {})
    if x in NONATTR or x == group:
        return None
    if 'adj' in b.get('詞性', []) + b.get('大考詞性', []):
        return x
    det = re.fullmatch('(a|an) ([a-z]+)', x)
    surface = det[2] if det else x
    choices = P._還原()._候選(surface)
    if det and cop == 'is':
        ok = any((t[0] == 'n' and t[2] == '單' for t in choices))
    elif not det and cop == 'are':
        ok = any((t[0] == 'n' and t[2] in ('複', '單複同形') for t in choices))
    else:
        ok = False
    label = noun(surface, P, base, wn) if ok else None
    return label if label and label != group and (label not in NONATTR) else None

def canonical(x):
    return re.sub('\\s+', '', x.lower()).rstrip('.')

def accepted(row):
    if not row or not str(row.get('判', '')).startswith('用 '):
        return None
    routes = row.get('路', {})
    if not routes or any((not v or not all((isinstance(x, str) for x in v)) for v in routes.values())):
        return None
    choices = {tuple(sorted((canonical(x) for x in v))) for v in routes.values()}
    return next(iter(choices)) if len(choices) == 1 else None

def anchor(s, row, names, P, base, wn):
    m = ANCHOR.fullmatch(s)
    if not m:
        return None
    own = m['owner'].lower()
    known = {x.lower() for x in names}
    if not m['owner'][0].isupper() or own not in known:
        return None
    num = integer(m['num'], P)
    group = noun(m['group'], P, base, wn)
    if num is None or num < 2 or (not group):
        return None
    c = accepted(row)
    if c is None or len(c) != 1:
        return None
    if c[0] not in {f'have({own},{group},{num},{t})' for t in ('-', 'now', '—', 'start')} | {f'have({own},{group},{num})'}:
        return None
    if row.get('原句') != s:
        return None
    return {'owner': own, 'group': group, 'total': num, 'surface': m['group'], 'span': list(m.span('group')), 'qty_span': list(m.span('num')), 'owner_span': list(m.span('owner'))}

def binds(ref, a, P, base, wn):
    r = ref.lower().replace('’', "'")
    if r in ('these', 'those', 'them'):
        return True
    for det in ('the ', 'these ', 'those '):
        if r.startswith(det):
            return noun(r[len(det):], P, base, wn) == a['group']
    m = re.fullmatch("([a-z][a-z'-]*)'s ([a-z]+)", r)
    return bool(m and m[1] == a['owner'] and (noun(m[2], P, base, wn) == a['group']))

def numcheck(nums, wanted):
    try:
        return len(nums) == 1 and F(nums[0]['val']) == wanted[3] and (nums[0]['kind'] in wanted[4])
    except (TypeError, ValueError, KeyError, ZeroDivisionError):
        return False

def evidence(a, idx, spans):
    return {'先行群': {'句號': 1, '主體': a['owner'], '群': a['group'], '物跨度': a['span'], '數跨度': a['qty_span'], '主跨度': a['owner_span']}, '本句': {'句號': idx, '跨度': spans}}

def _part(s, a, P, base, wn, nums):
    for rule, pat in PARTS:
        m = pat.fullmatch(s)
        if not m:
            continue
        q = quantity(m['qty'], P)
        attr = attribute(m['attr'], base, a['group'], P, wn, m['cop'].lower())
        if not q or not attr or (not binds(m['ref'], a, P, base, wn)) or (not numcheck(nums, q)):
            return None
        if q[0] == 'count' and (not re.fullmatch('\\d+', m['qty']) or q[1] > a['total'] or (q[1] == 1) != (m['cop'].lower() == 'is')):
            return None
        if q[0] == 'ratio' and m['cop'].lower() != 'are':
            return None
        if q[0] == 'ratio' and (q[1] * a['total']).denominator != 1:
            return None
        group = a['group']
        line = f'subset({group}, {attr}, {q[2]})'
        return {'規則': rule, '型': q[0], '路徑': 'legacy' if q[0] == 'ratio' else 'layered', 'lines': [line], '證據': evidence(a, 2, {k: list(m.span(k)) for k in ('qty', 'ref', 'attr')}), '類': attr}
    return None

def _part_from_accepted(s, row, a, P, base, wn, numeric):
    r = _part(s, a, P, base, wn, numeric(s))
    if not r or row.get('原句') != s:
        return None
    return r if accepted(row) == tuple((canonical(x) for x in r['lines'])) else None

def 分析(句, 整題, 句號, 全句, 逐句, *, names, common, project_root, numeric):
    if not isinstance(句號, int) or 句號 not in (2, 3) or len(全句) not in (3, 4):
        return None
    if common.sentences(整題) != list(全句) or 全句[句號 - 1] != 句 or (not 全句[-1].endswith('?')):
        return None
    if re.search('\\b(if|unless|suppose|assuming|would|could|later|after|before|tomorrow|yesterday)\\b', 全句[-1], re.I):
        return None
    if len(逐句) != 句號 - 1 or any((x.get('句號') != i for i, x in enumerate(逐句, 1))):
        return None
    concepts, base, wn = tables(str(Path(project_root).resolve()))
    if not {'持有', '其餘那一類', '剩下'} <= concepts.keys():
        return None
    a = anchor(全句[0], 逐句[0], names, common, base, wn)
    if a is None:
        return None
    if 句號 == 2 and len(全句) == 4 and (not REST.fullmatch(全句[2])):
        return None
    if 句號 == 2:
        r = _part(句, a, common, base, wn, numeric(句))
        if r:
            return r
        if len(全句) != 3:
            return None
        m = EACH.fullmatch(句)
        if not m:
            return None
        ref = m['ref'].lower().replace('’', "'")
        ref = re.sub('^(?:each|every)\\s+', '', ref)
        if ref.startswith('of '):
            match = binds(ref[3:], a, common, base, wn)
        else:
            match = noun(ref, common, base, wn) == a['group']
        v = integer(m['num'], common)
        item = noun(m['item'], common, base, wn)
        if not (match and container(a['group'], base, wn) and item and (item != a['group']) and (v is not None) and (v >= 0) and numcheck(numeric(句), ('count', F(v), str(v), F(v), {'n'}))):
            return None
        return {'規則': '每個容器', '型': 'rate', '路徑': 'legacy', 'lines': [f"rate({a['owner']}, {item}, {v}, {a['group']})"], '證據': evidence(a, 2, {k: list(m.span(k)) for k in ('ref', 'num', 'item', 'verb')})}
    if len(全句) != 4:
        return None
    m = REST.fullmatch(句)
    if not m or numeric(句):
        return None
    r = _part_from_accepted(全句[1], 逐句[1], a, common, base, wn, numeric)
    if not r:
        return None
    attr = attribute(m['attr'], base, a['group'], common, wn)
    if not attr or attr == r['類']:
        return None
    ref = m['ref'].lower()
    if ref.startswith('the rest of ') and (not binds(ref[12:], a, common, base, wn)):
        return None
    if ref.startswith('the remaining ') and noun(ref[14:], common, base, wn) != a['group']:
        return None
    e = evidence(a, 3, {k: list(m.span(k)) for k in ('ref', 'attr')})
    e['已知部分'] = r['證據']['本句']
    return {'規則': '單一已知部分的其餘', '型': 'rest', '路徑': 'layered', 'lines': [f"rest({a['group']}, {attr})"], '證據': e, '類': attr}

def 讀(句, 整題, 句號, 全句, 逐句, *, names, common, project_root, numeric, 分層可接=False):
    r = 分析(句, 整題, 句號, 全句, 逐句, names=names, common=common, project_root=project_root, numeric=numeric)
    if not r or (r['路徑'] == 'layered' and (not 分層可接)):
        return None
    return r['lines']

def 分層補候選(整題, 全句, 逐句, *, names, common, project_root, numeric):
    if len(逐句) != len(全句) - 1:
        return (list(逐句), [])
    out = []
    added = []
    for i, row in enumerate(逐句, 1):
        row = dict(row)
        if row.get('句號') != i or row.get('原句') != 全句[i - 1]:
            return (list(逐句), [])
        if row.get('判') == '沒讀出' and (not row.get('路')):
            r = 分析(全句[i - 1], 整題, i, 全句, out, names=names, common=common, project_root=project_root, numeric=numeric)
            if r:
                row.update(路={'P02': r['lines']}, 判='用 P02', P02=r)
                added.append({'句號': i, **r})
        out.append(row)
    return (out, added)
