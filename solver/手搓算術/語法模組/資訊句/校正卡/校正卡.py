# -*- coding: utf-8 -*-
from __future__ import annotations
import hashlib
import json
import pickle
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
sys.path.insert(0, str(PARENT))
REC = HERE / '校正紀錄.jsonl'
WHO = 'Claude子代理-校正卡'
已驗條件 = '凍結後判對，且換數字變形至少 1 個對、0 個錯（變形由另一次獨立讀題算；人工核對卡直接算已驗）'

def _now():
    return time.strftime('%Y-%m-%d %H:%M')

def 正規(b):
    s = str(b or '').strip().strip('`').strip()
    depth, q, end = (0, False, None)
    for i, ch in enumerate(s):
        if ch == '"':
            q = not q
        elif not q and ch == '(':
            depth += 1
        elif not q and ch == ')':
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end is not None:
        s = s[:end]
    s = s.rstrip('.').strip()
    return re.sub('\\s+', ' ', s)

def 句號(b, default=None):
    m = re.search('#(\\d+)\\s*$', str(b or ''))
    return int(m.group(1)) if m else default
_TIME = {'start', 'now', '-', '起', '現在', '—'}
_UNIT = {'usd', 'dollar', 'cent', 'hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'mile', 'foot', 'feet', 'inch', 'yard', 'meter', 'km', 'kilometer', 'pound', 'ounce', 'kg', 'gram', 'liter', 'gallon', 'dozen', '%', 'percent', 'mb', 'gb', 'cup', 'quart', 'pint', 'ton', 'page', 'unit'}
_NUM = re.compile('(?<![\\w.])-?\\d+(?:/\\d+)?(?:\\.\\d+)?(?![\\w])')

def _tok(b):
    b = 正規(b)
    pred = re.findall('\\b([a-z_]+)\\(', b)
    nums = Counter(_NUM.findall(b))
    words = Counter((w.strip().lower() for w in re.split('[(),]', re.sub('"[^"]*"', '', b)) if w.strip() and (not _NUM.fullmatch(w.strip())) and (w.strip() not in pred)))
    return (pred, nums, words)

def 分類(原行, 新行, 原卡其他句=(), 新卡其他句=()):
    o = [正規(x) for x in 原行 if 正規(x) not in ('', 'skip')]
    n = [正規(x) for x in 新行 if 正規(x) not in ('', 'skip')]
    other = {正規(x) for x in 原卡其他句}
    if n and all((x in other for x in n)):
        return '搬錯句'
    if o and (not n) and all((x in {正規(y) for y in 新卡其他句} for x in o)):
        return '搬錯句'
    if not o or all((x.startswith('unread(') for x in o)):
        return '漏讀'
    if any((x.startswith('ask(') for x in o + n)):
        return '所求'
    if not n:
        return '多讀'

    def agg(xs):
        p, m, w = (Counter(), Counter(), Counter())
        for x in xs:
            a, b, c = _tok(x)
            p.update(a)
            m.update(b)
            w.update(c)
        return (p, m, w)
    po, no, wo = agg(o)
    pn, nn, wn = agg(n)
    if po != pn:
        if 'convert' in pn and 'convert' not in po:
            return '單位'
        return '結構'
    if no != nn:
        return '數值'
    diff = set(wo - wn + (wn - wo))
    if not diff:
        return '結構'
    if diff <= _TIME:
        return '時點'
    if diff & _UNIT:
        return '單位'
    return '物名'

def _load():
    if not REC.exists():
        return []
    return [json.loads(x) for x in REC.read_text(encoding='utf-8').splitlines() if x.strip()]

def _append(rows):
    REC.parent.mkdir(parents=True, exist_ok=True)
    with open(REC, 'a', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

def _可用(題號):
    import 範圍守門
    return 範圍守門.可用(題號)

def _key(*xs):
    return hashlib.sha1(json.dumps(xs, ensure_ascii=False).encode()).hexdigest()[:12]

def 登記(題號, 句號_, 原行, 新行, 分類_, 證據, 原版本='?', 誰抓到='?', 狀態='候選', 組=None):
    if not _可用(題號):
        raise ValueError(f'範圍守門：{題號} 不可用（保留題／固定驗收／指紋）')
    原行 = [原行] if isinstance(原行, str) else list(原行 or [])
    新行 = [新行] if isinstance(新行, str) else list(新行 or [])
    組 = 組 or f'{題號}|{_key(題號, 原版本, 新行)}'
    rid = _key(題號, 組, 句號_, [正規(x) for x in 新行])
    if any((r.get('id') == rid for r in _load())):
        return rid
    _append([{'類': '更正', 'id': rid, '組': 組, '題號': 題號, '句號': 句號_, '原版本': 原版本, '原行': 原行, '新行': 新行, '分類': 分類_, '證據': 證據, '誰抓到': 誰抓到, '狀態': 狀態, '時間': _now(), '登記者': WHO}])
    return rid

def _by_n(card):
    d = defaultdict(list)
    for n, b in card:
        d[int(n)].append(b)
    return d

def 差異(原卡, 新卡):
    o, n = (_by_n(原卡), _by_n(新卡))
    out = []
    for k in sorted(set(o) | set(n)):
        a = sorted((正規(x) for x in o.get(k, []) if 正規(x) != 'skip'))
        b = sorted((正規(x) for x in n.get(k, []) if 正規(x) != 'skip'))
        if a == b:
            continue
        others = [x for m, xs in o.items() if m != k for x in xs]
        others_new = [x for m, xs in n.items() if m != k for x in xs]
        out.append({'句號': k, '原行': o.get(k, []), '新行': n.get(k, []), '分類': 分類(o.get(k, []), n.get(k, []), others, others_new)})
    return out

def 登記卡(題號, 原卡, 新卡, 原版本, 證據, 誰抓到, 狀態='候選', 來源=''):
    if not _可用(題號):
        raise ValueError(f'範圍守門：{題號} 不可用')
    原卡 = [(int(n), b) for n, b in 原卡]
    新卡 = [(int(n), b) for n, b in 新卡]
    組 = f'{題號}|{來源 or 原版本}|{_key(題號, sorted((正規(b) for _, b in 新卡)))}'
    G = 載入()
    if 組 in G:
        if 狀態 == '已驗' and G[組]['狀態'] != '已驗':
            升級(組, '已驗', 證據)
        return 組
    rows = [{'類': '卡', 'id': _key(組), '組': 組, '題號': 題號, '原版本': 原版本, '來源': 來源, '原卡': 原卡, '新卡': 新卡, '證據': 證據, '誰抓到': 誰抓到, '狀態': 狀態, '時間': _now(), '登記者': WHO}]
    for d in 差異(原卡, 新卡):
        rows.append({'類': '更正', 'id': _key(題號, 組, d['句號'], [正規(x) for x in d['新行']]), '組': 組, '題號': 題號, '句號': d['句號'], '原版本': 原版本, '原行': d['原行'], '新行': d['新行'], '分類': d['分類'], '證據': {'同組': 組}, '誰抓到': 誰抓到, '狀態': 狀態, '時間': _now(), '登記者': WHO})
    _append(rows)
    return 組

def 升級(組, 狀態, 證據, 誰=WHO):
    _append([{'類': '狀態', '組': 組, '狀態': 狀態, '證據': 證據, '誰': 誰, '時間': _now()}])

def 載入():
    G = {}
    for r in _load():
        t = r.get('類')
        if t == '卡':
            G[r['組']] = dict(r, 證據=[r['證據']], 更正=[])
        elif t == '更正':
            g = G.setdefault(r['組'], {'組': r['組'], '題號': r['題號'], '原版本': r['原版本'], '狀態': r['狀態'], '證據': [r['證據']], '更正': [], '原卡': None, '新卡': None, '時間': r['時間']})
            g['更正'].append(r)
        elif t == '狀態' and r['組'] in G:
            G[r['組']]['狀態'] = r['狀態']
            G[r['組']]['證據'].append(r['證據'])
    return G

def 參考卡():
    return [r for r in _load() if r.get('類') == '參考卡']

def 自動登記(題號, 原卡, 新卡, 實驗, 誰抓到, 來源, 原版本='?', 變形判=None, 檔=''):
    try:
        if not _可用(題號) or '-v' in str(題號):
            return None
        st = {k: list(變形判 or []).count(k) for k in ('對', '錯', '拒', '換不出')}
        ev = {'實驗': 實驗, '檔': 檔, '凍結後判對': True, '變形': st | {'來源': '呼叫端提供' if 變形判 else '未做'}}
        return 登記卡(題號, 原卡, 新卡, 原版本, ev, 誰抓到, '已驗' if 變形判定(st) else '候選', 來源=來源)
    except Exception as e:
        print('校正卡 自動登記失敗', 題號, type(e).__name__, str(e)[:120])
        return None

def 自動補變形(題號, 新卡, 變形判, 實驗):
    try:
        want = sorted((正規(b) for _, b in 新卡))
        for g in 載入().values():
            if g['題號'] == 題號 and g.get('新卡') and (sorted((正規(b) for _, b in g['新卡'])) == want):
                st = {k: list(變形判).count(k) for k in ('對', '錯', '拒', '換不出')}
                if g['狀態'] != '已驗' and 變形判定(st):
                    升級(g['組'], '已驗', {'實驗': 實驗, '變形': st})
                return g['組']
    except Exception as e:
        print('校正卡 自動補變形失敗', 題號, type(e).__name__, str(e)[:120])
    return None
_PR = {}

def _pr():
    if 'PR' not in _PR:
        import 讀法修補 as M
        S = M.setup()
        _PR['PR'] = pickle.loads(S.PKL.read_bytes())
    return _PR['PR']

def 底卡(題號, 底版='v7', 讀='A'):
    import 讀法修補 as M
    P = _pr().get(題號)
    x = ((P or {}).get('源', {}).get(底版) or {}).get(讀) if P else None
    return M.從rows(x['rows']) if x and x.get('rows') else None

def 取卡(題號, 底版='v7', 讀='A', 含候選=False, 整卡退回=True, base=None):
    lines = list(base) if base is not None else 底卡(題號, 底版, 讀)
    want = {'已驗', '候選'} if 含候選 else {'已驗'}
    gs = sorted((g for g in 載入().values() if g['題號'] == 題號 and g['狀態'] in want), key=lambda g: (g['狀態'] != '已驗', g['時間']))
    out = {'題號': 題號, '底版': f'{底版}/{讀}', 'lines': lines, '套用': [], '略過': []}
    if not gs:
        return out
    cur = list(lines or [])
    touched = set()
    for g in gs:
        ch = g['更正']
        bn = _by_n(cur)
        ok = bool(ch) and lines is not None and all((sorted((正規(x) for x in bn.get(c['句號'], []) if 正規(x) != 'skip')) == sorted((正規(x) for x in c['原行'] if 正規(x) != 'skip')) for c in ch)) and (not {c['句號'] for c in ch} & touched)
        if ok:
            ns = {c['句號']: c['新行'] for c in ch}
            new, done = ([], set())
            for n, b in cur:
                if n in ns:
                    if n not in done:
                        new += [(n, x) for x in ns[n]]
                        done.add(n)
                else:
                    new.append((n, b))
            for n in sorted(set(ns) - done):
                k = next((i for i, (m, _) in enumerate(new) if m > n), len(new))
                new[k:k] = [(n, x) for x in ns[n]]
            cur = new
            touched |= set(ns)
            out['套用'].append({'組': g['組'], '方式': '逐句', '句號': sorted(ns), '狀態': g['狀態']})
        elif 整卡退回 and g.get('新卡') and (not out['套用']):
            cur = [(int(n), b) for n, b in g['新卡']]
            out['套用'].append({'組': g['組'], '方式': '整卡', '原版本': g['原版本'], '狀態': g['狀態']})
            break
        else:
            out['略過'].append({'組': g['組'], '原因': '底版那幾句跟更正的原行對不上' if lines else '沒有底版卡'})
    out['lines'] = cur
    return out
_ENV = {}

def env():
    if not _ENV:
        import 回饋修正 as F
        S = F.setup()
        _ENV.update(F=F, S=S, gold=None)
    return _ENV

def 評(sents, lines):
    F = env()['F']
    e, rows, fix = F._評全(sents, [(int(n), b) for n, b in lines])
    return (e, rows, fix)

def 判(題號, e):
    E = env()
    if E['gold'] is None:
        E['gold'] = E['S'].X.load_gold()
    if e['status'] != 'ok':
        return '拒'
    return E['S'].judge(e['value'], E['gold'][題號])

def 變形判定(stat):
    return stat.get('對', 0) >= 1 and stat.get('錯', 0) == 0

def 統計():
    G = 載入()
    c = Counter(((g.get('來源') or '?', g['狀態']) for g in G.values()))
    cls = Counter((r['分類'] for g in G.values() for r in g['更正']))
    by = defaultdict(lambda: {'組': 0, '已驗': 0, '候選': 0, '題': set()})
    for g in G.values():
        b = by[g.get('來源') or '?']
        b['組'] += 1
        b[g['狀態']] = b.get(g['狀態'], 0) + 1
        b['題'].add(g['題號'])
    ref = 參考卡()
    return {'組': len(G), '題': len({g['題號'] for g in G.values()}), '已驗組': sum((g['狀態'] == '已驗' for g in G.values())), '更正句': sum((len(g['更正']) for g in G.values())), '分類': dict(cls.most_common()), '來源': {k: {'組': v['組'], '已驗': v['已驗'], '候選': v['候選'], '題': len(v['題'])} for k, v in by.items()}, '參考卡（人工核對）': {'張': len(ref), '有衝突或歧義註記': sum((bool(r.get('衝突')) for r in ref))}}

def 查(題號):
    G = [g for g in 載入().values() if g['題號'] == 題號]
    return {'題號': 題號, '組': [{k: g.get(k) for k in ('組', '來源', '原版本', '狀態', '證據', '誰抓到')} | {'更正': [{k: c[k] for k in ('句號', '分類', '原行', '新行')} for c in g['更正']]} for g in G], '參考卡': [r for r in 參考卡() if r['題號'] == 題號], '取卡(v7)': 取卡(題號)}
if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--統計', action='store_true')
    ap.add_argument('--查')
    ap.add_argument('--收', action='store_true')
    ap.add_argument('--量', action='store_true')
    a = ap.parse_args()
    if a.收:
        import 收集
        print(json.dumps(收集.全收(), ensure_ascii=False, indent=1, default=str))
    if a.量:
        import 收集
        print(json.dumps(收集.量(), ensure_ascii=False, indent=1, default=str)[:4000])
    if a.查:
        print(json.dumps(查(a.查), ensure_ascii=False, indent=1, default=str))
    if a.統計 or not (a.查 or a.收 or a.量):
        print(json.dumps(統計(), ensure_ascii=False, indent=1, default=str))
