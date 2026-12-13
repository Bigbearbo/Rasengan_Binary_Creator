# -*- coding: utf-8 -*-
import collections
import glob
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD / '語形'))
import 還原 as R
SRC = MOD / '資訊句'
GOLD_FILE = Path('__internal__/視窗AI(APP)用\\TRAIN未解_答案_離線驗收用_W70_20261125.jsonl')
PATTERNS = ['讀題_LLM_結果_*_v1.json', '讀題_LLM_結果_已答對_seed33?.json', '讀題_LLM_結果_未解_seed33?.json', '讀題_LLM_結果_中央24_v2_B7.json', '讀題_LLM_結果_中央24_v3_B7.json', '讀題_LLM_結果_*接線前重放.json', '讀題_LLM_結果_317缺常識_v3_B8.json', '讀題_LLM_結果_知識庫詞60_v3_B8.json', '讀題_LLM_結果_知識庫詞挑12_v3_B8.json', '探索模式_正式_結果_W70_1000_20261125.json', '探索模式_探索_結果_W70_1000_20261125.json', '探索模式全量_探索_W70全量_20261125.json', '探索模式全量_規則樹_W70全量_20261125.json', '探索模式全量_探索_W70前1000_v3_無起始0_20261125.json', '探索模式全量_探索_W70前1000_v4_無起始0_20261125.json', '探索模式全量_探索_W70前1000_v5_無起始0_B10_20261125.json', '探索模式全量_探索_W70全量_v5_B10語意守門_20261126.json']
sys.path.append(str(MOD))
import 共用前處理 as P
NUMW = P.數字詞表(大=P.大數_舊['收割'], 量詞=P.量詞_舊['收割'])
TIMEW = set('january february march april may june july august september october november december monday tuesday wednesday thursday friday saturday sunday today yesterday tomorrow tonight morning afternoon evening night weekend'.split())
RESERVED = {'?', '-', '—', 'start', 'now', 'previous', 'original', 'all', 'item', 'later', 'end', 'before', 'after', 'percent', 'each', 'otherwise', 'below', 'above', 'every', 'rest', 'remaining', 'total', 't1', 't2', 't3', 't4', 'none', 'true', 'false', 'usd', '每人', '餘量'}
LINE_RE = re.compile('^(.+\\))\\.?\\s+"(.*)"\\s+#(\\d+)\\s*$')
ATOM_SPLIT = re.compile('[(),\\[\\]]')
CONCEPT_RE = re.compile('([a-z_\\u4e00-\\u9fff]+)\\(')

def frac(x):
    if x is None:
        return None
    s = str(x).strip().replace(',', '').replace('$', '')
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        try:
            return Fraction(float(s)).limit_denominator(10000)
        except (ValueError, OverflowError):
            return None
lem = P.原形_語形

def load_gold():
    g = {}
    for line in GOLD_FILE.read_text(encoding='utf-8').splitlines():
        if line.strip():
            d = json.loads(line)
            g[d['id']] = frac(d['answer'])
    return g

def records():
    seen_files = []
    for pat in PATTERNS:
        for f in sorted(glob.glob(str(SRC / pat))):
            if f in seen_files:
                continue
            seen_files.append(f)
            d = json.loads(Path(f).read_text(encoding='utf-8'))

            def walk(x, rid, gold, q):
                if isinstance(x, dict):
                    rid = x.get('id', rid)
                    gold = x.get('gold', gold)
                    q = x.get('q', q)
                    if isinstance(x.get('lines'), list) and 'value' in x:
                        yield (rid, gold, q, x)
                    for k, v in x.items():
                        if k in ('lines', 'rows'):
                            continue
                        yield from walk(v, rid, gold, q)
                elif isinstance(x, list):
                    for v in x:
                        yield from walk(v, rid, gold, q)
            for rid, gold, q, x in walk(d, None, None, None):
                yield (Path(f).name, rid, gold, q, x)

def parse_lines(lines):
    out = []
    for ln in lines:
        m = LINE_RE.match(ln.strip())
        if not m:
            continue
        info, src, n = (m.group(1) + '.', m.group(2), int(m.group(3)))
        out.append({'資訊句': info, '原句': src, '號': n})
    return out

def toks(sentence):
    recs = R.還原(sentence)
    out = []
    i = 0
    while i < len(recs):
        r = recs[i]
        w = r['原字']
        if r['詞性'] == '數' and i + 2 < len(recs) and (recs[i + 1]['原字'] == '/') and (recs[i + 2]['詞性'] == '數'):
            out.append({'w': w + '/' + recs[i + 2]['原字'], 'l': w + '/' + recs[i + 2]['原字'], 'pos': '數', 'r': r})
            i += 3
            continue
        out.append({'w': w, 'l': (r['原形'] or w).lower(), 'pos': r['詞性'], 'r': r})
        i += 1
    for k, t in enumerate(out):
        v = None
        if t['pos'] == '數':
            v = frac(t['w'])
        elif t['l'] in NUMW and t['l'] not in ('dozen',):
            v = Fraction(NUMW[t['l']])
        t['val'] = v
    return out

def atoms(info):
    labels = re.findall('"([^"]*)"', info)
    body = re.sub('"[^"]*"', '"§"', info)
    heads = CONCEPT_RE.findall(body)
    parts = [p.strip() for p in ATOM_SPLIT.split(re.sub('[a-z_\\u4e00-\\u9fff]+\\(', '(', body))]
    parts = [p for p in parts if p and p != '.']
    return (heads, parts, labels)

def build(rec_lines, unitset, problem_names, problem_objs):
    sent = rec_lines[0]['原句']
    T = toks(sent)
    slots = {}
    cnt = collections.Counter()
    tokslot = [None] * len(T)

    def new(kind):
        cnt[kind] += 1
        return f'〈{kind}{cnt[kind]}〉'
    for i, t in enumerate(T):
        if t['val'] is not None:
            tokslot[i] = new('數')
            slots['數', i] = tokslot[i]
    infos_t = []
    used_all = []
    mapping = {}
    for L in rec_lines:
        heads, parts, labels = atoms(L['資訊句'])
        s = L['資訊句']
        s = re.sub('"[^"]*"', '〈標籤〉', s)
        reps = []
        used = set()
        for a in sorted(set(parts), key=len, reverse=True):
            if a in RESERVED or a == '"§"' or a.startswith('〈'):
                continue
            v = frac(a)
            if v is not None and re.fullmatch('[-+]?\\$?[\\d.,/]+', a):
                hit = [i for i, t in enumerate(T) if t['val'] == v or (t['val'] is not None and a.startswith('-') and (t['val'] == -v))]
                if hit:
                    used.add(hit[0])
                    reps.append((a, tokslot[hit[0]]))
                    mapping[tokslot[hit[0]]] = '數'
                continue
            words = a.lower().split()
            lw = [lem(w) for w in words]
            found = None
            for i in range(len(T) - len(lw) + 1):
                if [T[i + k]['l'] for k in range(len(lw))] == lw or [T[i + k]['w'].lower() for k in range(len(lw))] == words:
                    found = i
                    break
            if found is not None:
                span = range(found, found + len(lw))
                used.update(span)
                if tokslot[found] == '':
                    k = found
                    while k > 0 and tokslot[k] == '':
                        k -= 1
                    reps.append((a, tokslot[k][:-1] + '·頭〉'))
                    continue
                if tokslot[found] is not None and (not tokslot[found].startswith('〈數')):
                    reps.append((a, tokslot[found]))
                    continue
                first = T[found]
                if len(lw) == 1 and lw[0] in TIMEW:
                    kind = '時'
                elif len(lw) == 1 and lw[0] in unitset:
                    kind = '單位'
                elif first['w'][:1].isupper() and (found > 0 or lw[0] in problem_names):
                    kind = '人'
                else:
                    kind = '物'
                lab = new(kind)
                for k in span:
                    tokslot[k] = lab if k == found else ''
                mapping[lab] = kind
                reps.append((a, lab))
            else:
                al = ' '.join(lw)
                if a.lower() in problem_names:
                    reps.append((a, '〈前文人〉'))
                elif al in problem_objs or a.lower() in problem_objs:
                    reps.append((a, '〈前文物〉'))
        for a, lab in reps:
            s = re.sub('(?<=[(,\\[]) *' + re.escape(a) + ' *(?=[),\\]])', lab, s)
        s = re.sub('\\( +', '(', re.sub(', *', ', ', s))
        infos_t.append(s)
        used_all.append(sorted(used))
    per = []
    for i, t in enumerate(T):
        if tokslot[i] == '':
            per.append(None)
        elif tokslot[i]:
            if per and per[-1] == '$':
                per[-1] = None
            per.append(tokslot[i])
        elif t['w'][:1].isupper() and i > 0 and (t['pos'] in ('其他', 'n')):
            per.append('〈人?〉')
        else:
            per.append(t['l'])
    out = [w for w in per if w is not None]
    eng = ' '.join(out)
    eng = re.sub(' ([,.?!;:])', '\\1', eng)
    eng = re.sub('(〈數\\d+〉) %', '\\1%', eng)
    return (eng, infos_t, mapping, (T, per, used_all))
DET = {'a', 'an', 'the', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'some', 'all', 'just', 'also', 'then', 'only', 'still', 'already', 'now'}
PRON = {'he', 'she', 'they', 'it', 'him', 'them', 'i', 'we', 'you'}
SLOT_RE = re.compile('〈(數|人|物|單位|時)(\\d+)(·頭)?〉')

def coarse(eng, infos):
    ws = [w for w in eng.replace(',', ' ,').replace('.', ' .').replace('?', ' ?').split() if w not in DET]
    ws = ['〈代〉' if w in PRON else w for w in ws]
    ws = [w for w in ws if w != '〈人?〉']
    ren = {}
    cnt = collections.Counter()
    for w in ws:
        for m in SLOT_RE.finditer(w):
            k = (m.group(1), m.group(2))
            if k not in ren:
                cnt[m.group(1)] += 1
                ren[k] = str(cnt[m.group(1)])

    def sub(t):
        return SLOT_RE.sub(lambda m: '〈' + m.group(1) + ren.get((m.group(1), m.group(2)), m.group(2) + '*') + (m.group(3) or '') + '〉', t)
    e = re.sub(' ([,.?])', lambda m: m.group(1), ' '.join((sub(w) for w in ws)))
    inf = []
    for x in infos:
        x = sub(x)
        if not x.startswith('ask('):
            x = re.sub(', (start|-|now)\\)', ', 〈時點〉)', x)
        inf.append(x)
    return (e, ' '.join(inf))
BOUND = {',', ';', 'and', 'but', 'while', 'so', 'then', 'which', 'who', 'if', 'when', 'after', 'before', 'because', 'since', 'until', 'whereas', 'although', 'though', ':'}
cl_span = [0, 0]

def clause(T, per, used):
    lo, hi = (min(used), max(used))
    while lo > 0 and T[lo - 1]['l'] not in BOUND:
        lo -= 1
    while hi < len(T) - 1 and T[hi + 1]['l'] not in BOUND and (T[hi + 1]['w'] not in ('.', '?', '!')):
        hi += 1
    cl_span[0], cl_span[1] = (lo, hi)
    ws = [per[i] for i in range(lo, hi + 1) if per[i] is not None]
    return ' '.join(ws)

def merge_words(cout):
    buckets = collections.defaultdict(list)
    for d in cout:
        ws = d['子句模板'].split()
        for i, w in enumerate(ws):
            if '〈' in w or w in (',', '.'):
                continue
            key = (' '.join(ws[:i] + ['〈詞〉'] + ws[i + 1:]), d['資訊句模板'])
            buckets[key].append((w, d))
    res = []
    used = set()
    for (pat, info), lst in sorted(buckets.items(), key=lambda kv: -sum((len(d['來源題號']) for _, d in kv[1]))):
        lst = [(w, d) for w, d in lst if id(d) not in used]
        if len(lst) < 2:
            continue
        ids = sorted({r for _, d in lst for r in d['來源題號']}, key=lambda s: int(s.split('-')[1]))
        if len(ids) < 3:
            continue
        for _, d in lst:
            used.add(id(d))
        words = sorted({w for w, _ in lst})
        ex = [e for _, d in lst for e in d['範例'][:2]][:6]
        res.append({'子句模板': pat.replace('〈詞〉', '〈詞:' + '|'.join(words) + '〉'), '資訊句模板': info, '主概念': lst[0][1]['主概念'], '次數': sum((d['次數'] for _, d in lst)), '題數': len(ids), '來源題號': ids, '合併自': [d['子句模板'] for _, d in lst], '範例': ex})
    res.sort(key=lambda d: -d['題數'])
    return res

def write_examples(detail):
    by = collections.defaultdict(list)
    for d in detail:
        if len(d['資訊句']) != 1:
            continue
        info = d['資訊句'][0]
        heads = CONCEPT_RE.findall(re.sub('"[^"]*"', '', info))
        if not heads:
            continue
        concept = heads[1] if heads[0] == 'ask' and len(heads) > 1 else heads[0]
        key = 'ask:' + concept if heads[0] == 'ask' else concept
        by[key].append((len(d['原句']) + 15 * len(heads), d))
    n = 0
    with (HERE / '提示例句.jsonl').open('w', encoding='utf-8') as f:
        for key in sorted(by, key=lambda k: -len(by[k])):
            seen = set()
            for _, d in sorted(by[key], key=lambda x: x[0]):
                if d['題號'] in seen or len(seen) >= 3:
                    continue
                seen.add(d['題號'])
                f.write(json.dumps({'概念': key, '原句': d['原句'], '資訊句': d['資訊句'][0], '題號': d['題號'], '可用句數': len(by[key]), '來源': '讀法收割（DeepSeek 讀對＋程式腦算對＋符合標答）'}, ensure_ascii=False) + '\n')
                n += 1
    print('提示例句', n, '概念', len(by))

def main():
    gold = load_gold()
    unitset = set()
    kb = json.loads((MOD / '知識庫' / '換算.json').read_text(encoding='utf-8'))
    for e in kb['換算']:
        for w in e.get('詞', []):
            if re.fullmatch('[a-z]+', w or ''):
                unitset.add(lem(w))
        un = (e.get('換算') or {}).get('單位')
        if un and re.fullmatch('[a-z]+', un):
            unitset.add(lem(un))
    unitset |= {'dollar', 'cent', 'hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'mile', 'meter', 'foot', 'inch', 'pound', 'ounce', 'gallon', 'liter'}
    cand = {}
    stat = collections.Counter()
    for fname, rid, g, q, x in records():
        stat['讀過子物件'] += 1
        if not rid or not str(rid).startswith('train-'):
            stat['非train跳過'] += 1
            continue
        gv = frac(g) if g is not None else gold.get(rid)
        v = frac(x.get('value'))
        if gv is None or v is None or v != gv:
            continue
        if x.get('猜'):
            stat['探索猜數排除'] += 1
            continue
        pl = parse_lines(x['lines'])
        if not pl:
            continue
        unread = sum((1 for p in pl if p['資訊句'].startswith(('unread(', '未讀（'))))
        key = (unread, -len(pl))
        stat['值等於標答'] += 1
        prev = cand.get(rid)
        if prev is None or unread <= prev['未讀']:
            cand[rid] = {'id': rid, '檔': fname, '未讀': unread, '行': pl, 'q': q, '值': str(v)}
    stat['收割題數'] = len(cand)
    cgroups = collections.defaultdict(lambda: {'次數': 0, '題號': [], '範例': [], '概念': collections.Counter()})
    groups = collections.defaultdict(lambda: {'次數': 0, '題號': [], '範例': [], '概念': collections.Counter(), '時態': collections.Counter()})
    detail = []
    for rid, c in sorted(cand.items(), key=lambda kv: int(kv[0].split('-')[1])):
        by = collections.OrderedDict()
        for p in c['行']:
            by.setdefault((p['號'], p['原句']), []).append(p)
        names, objs = (set(), set())
        for (n, src), ps in by.items():
            for i, t in enumerate(toks(src)):
                if t['w'][:1].isupper() and i > 0 and (t['pos'] in ('其他', 'n')):
                    names.add(t['l'])
            for p in ps:
                for a in atoms(p['資訊句'])[1]:
                    if re.fullmatch('[a-z][a-z ]*', a) and a not in RESERVED:
                        objs.add(a)
        for i, t in enumerate(toks(c['q'] or '')):
            if t['w'][:1].isupper() and i > 0:
                names.add(t['l'])
        for (n, src), ps in by.items():
            T0 = toks(src)
            if T0 and T0[0]['w'][:1].isupper() and (T0[0]['w'].lower() in objs) and (T0[0]['pos'] in ('其他', 'n')):
                names.add(T0[0]['w'].lower())
        objs -= names
        for (n, src), ps in by.items():
            ps = [p for p in ps if not p['資訊句'].startswith(('unread(', 'skip'))]
            if not ps:
                continue
            eng, infos, mp, (T, per, used_all) = build(ps, unitset, names, objs)
            for inf, used in zip(infos, used_all):
                if inf.startswith('ask(') or not used:
                    continue
                cl = clause(T, per, used)
                ce, ci = coarse(cl, [inf])
                if not ce or '〈' not in ce:
                    continue
                CG = cgroups[ce, ci]
                CG['次數'] += 1
                CG['題號'].append(rid)
                CG['概念'][CONCEPT_RE.findall(inf)[0] if CONCEPT_RE.findall(inf) else '?'] += 1
                if len(CG['範例']) < 5:
                    i0 = [p for p in ps if True]
                    CG['範例'].append({'題號': rid, '原句': src, '子句': ' '.join((T[i]['w'] for i in range(len(T)) if cl_span[0] <= i <= cl_span[1])), '資訊句': ps[infos.index(inf)]['資訊句']})
            tense = R.句時態(src)['時態']
            info_key = ' '.join(infos)
            heads = []
            for p in ps:
                heads += CONCEPT_RE.findall(re.sub('"[^"]*"', '', p['資訊句']))
            ce, ci = coarse(eng, infos)
            gk = (ce, ci)
            G = groups[gk]
            G.setdefault('細', collections.Counter())[eng + '  =>  ' + info_key] += 1
            G['次數'] += 1
            G['題號'].append(rid)
            G['時態'][tense] += 1
            for h in heads:
                G['概念'][h] += 1
            if len(G['範例']) < 3:
                G['範例'].append({'題號': rid, '原句': src, '資訊句': [p['資訊句'] for p in ps], '檔': c['檔']})
            G['槽'] = mp
            detail.append({'題號': rid, '號': n, '原句': src, '資訊句': [p['資訊句'] for p in ps], '英文模板': eng, '資訊句模板': infos, '時態': tense, '檔': c['檔']})
    stat['對齊句數'] = len(detail)
    out = []
    for (eng, info), G in groups.items():
        top = G['概念'].most_common()
        out.append({'英文模板': eng, '資訊句模板': info, '主概念': top[0][0] if top else None, '概念': dict(top), '槽': G.get('槽', {}), '次數': G['次數'], '細模板': dict(G['細'].most_common(8)), '題數': len(set(G['題號'])), '來源題號': sorted(set(G['題號']), key=lambda s: int(s.split('-')[1])), '時態': dict(G['時態']), '範例': G['範例']})
    out.sort(key=lambda d: (-d['次數'], d['英文模板']))
    eng_only = collections.Counter()
    for d in detail:
        eng_only[d['英文模板']] += 1
    meta = {'說明': '讀法收割：DeepSeek 讀題結果中「作答值＝標答」的讀法（：讀錯又算對的機率很低，所以算對的讀法可信）。原句↔資訊句逐句對齊，用 語形/還原.py 正規化成原形，數字／人名／物名／單位／時間換槽位，合併相同模板。', '作者': 'Claude 子代理（讀法收割）', '建立': '2026-11-25', '依據': '', '槽位': {'〈數i〉': '句中第 i 個數字（資訊句裡值相同的參數）', '〈人i〉': '句中大寫專名、資訊句的主體', '〈物i〉': '資訊句參數對到句中名詞（原形）', '〈單位i〉': '知識庫有的單位詞', '〈時i〉': '月份／星期／today 這類時點詞', '〈前文人〉／〈前文物〉': '資訊句參數沒出現在這句、出現在同題別句（代名詞解析）', '〈人?〉': '句中大寫專名但資訊句沒用到', '〈標籤〉': '資訊句裡引號說明文字'}, '統計': dict(stat), '模板數': len(out), '模板層級': '粗模板（去冠詞副詞、代名詞〈代〉、事實時點〈時點〉）為鍵；細模板列在各筆', '英文模板數（不分資訊句）': len(eng_only), '來源檔': PATTERNS, '標答': str(GOLD_FILE) + '＋各結果檔 gold 欄'}
    cout = []
    for (ce, ci), G in cgroups.items():
        top = G['概念'].most_common()
        cout.append({'子句模板': ce, '資訊句模板': ci, '主概念': top[0][0] if top else None, '次數': G['次數'], '題數': len(set(G['題號'])), '來源題號': sorted(set(G['題號']), key=lambda s: int(s.split('-')[1])), '範例': G['範例']})
    cout.sort(key=lambda d: (-d['題數'], -d['次數'], d['子句模板']))
    meta['子句模板數'] = len(cout)
    merged = merge_words(cout)
    meta['詞類合併模板數'] = len(merged)
    meta['詞類合併說明'] = '同一個資訊句模板、子句模板只差一個非槽位詞（多半是動詞）的，合成〈詞:甲|乙|…〉；合併後題數≥3 的才列。'
    meta['子句模板說明'] = '每行資訊句對到「包住它用到的詞的最小子句」（逗號、and、if、which… 為界），槽重編號；一句多個事實時各自成一筆。候選葉從這層挑（題數≥3）。'
    (HERE / '句型對照.json').write_text(json.dumps({'_meta': meta, '詞類合併': merged, '子句模板': cout, '模板': out}, ensure_ascii=False, indent=1), encoding='utf-8')
    with (HERE / '收割_明細.jsonl').open('w', encoding='utf-8') as f:
        for d in detail:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    print(json.dumps(meta['統計'], ensure_ascii=False), '模板', len(out), '英文模板', len(eng_only))
    write_examples(detail)
    print('詞類合併', len(merged))
    for d in merged[:15]:
        print(' ', d['題數'], d['子句模板'], '=>', d['資訊句模板'])
    print('子句模板', len(cout), '題數>=3:', sum((1 for d in cout if d['題數'] >= 3)))
    for d in cout[:30]:
        print(d['次數'], d['題數'], '|', d['子句模板'], '=>', d['資訊句模板'])
if __name__ == '__main__':
    main()
