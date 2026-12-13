# -*- coding: utf-8 -*-
import collections, json, re, sys, time, importlib
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '讀題整合研究' / 'A方向', HERE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 對照正版卡 as C
import 共用前處理 as P
import 範圍守門 as 守門
from 分層 import 正版卡翻譯 as T
卡夾 = MOD / '正版卡'
保留 = range(157, 291)
_標籤 = [('比較句', '\\b(more|less|fewer|older|younger|longer|shorter|taller|bigger|smaller|cheaper|higher|lower|faster|slower|heavier)\\b[^.]*\\bthan\\b|\\b(twice|thrice|half|\\d+\\s*times|times)\\s+(as|the)\\b|\\bas (many|much|long|old|fast|far)\\b[^.]*\\bas\\b'), ('從句', ',?\\s\\b(who|which|whom|whose|where)\\b|\\bthat (is|are|was|were|has|have|had|costs?)\\b|^\\s*(if|when|after|before|since|once|while)\\b|,\\s*(if|when|after|before|since|once|while)\\b'), ('並列', '\\d[^.;]*\\b(and|but|while)\\b[^.;]*\\d|\\d[^.;]*,\\s*[^.;]*\\d[^.;]*,'), ('per／each', '\\b(each|per|every|apiece|a piece)\\b|\\$?\\d[\\d,.]*\\s*(a|an)\\s+(day|week|hour|month|year|minute|piece|pound|dozen)\\b'), ('時點', '\\b(before|after|then|later|yesterday|today|tomorrow|tonight|ago|initially|originally|at first|now|currently|last|next|previous|following|in \\d+ (years?|months?|weeks?|days?))\\b|\\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening)\\b')]

def 標籤(s):
    t = [n for n, p in _標籤 if re.search(p, s, flags=re.I)]
    return t or ['單純']

def _批次2卡():
    out = {}
    f = 卡夾 / '批次2_寫手A.jsonl'
    if f.exists():
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                out.setdefault(x['題號'], x['卡'])
    return out

def 對照(前=None):
    Q, G = C.官方()
    R, 來, 寫句表 = C.卡們()
    B2 = _批次2卡()

    def 拆(k, lines):
        q = Q.get(k)
        if not q or not 守門.可用(k, q):
            return (None, 0, [])
        程句 = P.sentences(q)
        by = collections.defaultdict(list)
        常 = 0
        asks = []
        for raw in lines:
            if C.是常識(raw):
                常 += 1
                continue
            s = raw.lstrip()
            if s.startswith('參考算法('):
                continue
            if s.startswith('ask('):
                asks.append(raw)
                continue
            n = C.對句(raw, 程句, 寫句表.get(k))
            if n is not None:
                by[n].append(raw)
        ps = [{'題': k, '句號': n, '原句': 程句[n - 1], '卡行': by[n], '標籤': 標籤(程句[n - 1]), '整題': q, '全句': 程句} for n in sorted(by)]
        return (ps, 常, asks)
    ids = sorted(R, key=lambda k: int(k.split('-')[1]))
    if 前:
        ids = ids[:前]
    pairs, 常識, 問 = ([], 0, 0)
    for k in ids:
        if int(k.split('-')[1]) in 保留:
            if k not in B2:
                B2[k] = R[k]
            continue
        ps, c, a = 拆(k, R[k])
        if ps is None:
            continue
        pairs += ps
        常識 += c
        問 += len(a)
    b2 = []
    for k in sorted(B2, key=lambda k: int(k.split('-')[1])):
        ps, _, _ = 拆(k, B2[k])
        if ps:
            b2 += ps
    return (pairs, b2, 常識, 問)

def _根(w):
    return C._詞元(w.split()[-1]) if w.split() else ''

def _物(lines):
    try:
        return C.解(T.翻(list(lines)))
    except Exception:
        return []

def 判句(pred_lines, gold_lines):
    gold = _物(gold_lines)
    if not gold:
        return None
    if not pred_lines:
        return '沒讀'
    pool = [C.摘(o) for o in _物(pred_lines)]
    if not pool:
        return '讀錯'
    全中, 半中 = (0, 0)
    for g in (C.摘(o) for o in gold):
        hit = None
        for j, p in enumerate(pool):
            if p['數'] == g['數'] and p['概'] == g['概']:
                hit = j
                break
        if hit is None:
            continue
        p = pool.pop(hit)
        gr = {_根(w) for w in g['字'] if w}
        pr = {_根(w) for w in p['字'] if w}
        if not gr or gr & pr:
            全中 += 1
        else:
            半中 += 1
    if 全中 == len(gold):
        return '一致'
    if 全中 or 半中:
        return '部分'
    return '讀錯'
_四 = ('一致', '部分', '讀錯', '沒讀')

def _比(c):
    n = sum((c[k] for k in _四))
    return {'句數': n, **{k: c[k] for k in _四}, **{k + '%': round(100 * c[k] / n, 1) if n else 0 for k in _四}}

def 量(讀題函式, 名稱='讀題器', 前=None, 資料=None, 例數=3):
    pairs, b2, 常識, 問 = 資料 or 對照(前)
    tot = collections.Counter()
    tag = collections.defaultdict(collections.Counter)
    例 = collections.defaultdict(list)
    t0 = time.time()

    def 跑(p):
        try:
            out = 讀題函式(p['原句'], p['整題'], p['句號'], p['全句']) or []
        except Exception as e:
            out = []
        return [str(x) for x in out]
    for i, p in enumerate(pairs, 1):
        pred = 跑(p)
        r = 判句(pred, p['卡行'])
        if r is None:
            continue
        tot[r] += 1
        for t in p['標籤']:
            tag[t][r] += 1
        if len(例[r]) < 例數:
            例[r].append({'題': p['題'], '原句': p['原句'], '卡': p['卡行'][:3], '讀出': pred[:4], '判': r, '標籤': p['標籤']})
        if i % 2000 == 0:
            print(f'  {名稱} {i}/{len(pairs)} {time.time() - t0:.0f}s {dict(tot)}', flush=True)
    b2c = collections.Counter()
    for p in b2:
        r = 判句(跑(p), p['卡行'])
        if r:
            b2c[r] += 1
    依 = {t: _比(c) for t, c in sorted(tag.items(), key=lambda kv: -sum(kv[1].values()))}
    return {'名稱': 名稱, '秒': round(time.time() - t0, 1), '統計': _比(tot), '依標籤': 依, '批次2（保留集，只報總數）': _比(b2c), '常識行（另計）': 常識, 'ask 行（另計）': 問, '例': dict(例)}
_快 = {}

def _多路(q, 路):
    k = (q, 路)
    if k not in _快:
        import 逐句多路 as M
        try:
            _快[k] = {row['句號']: row for row in M.讀(q, 路=路).get('逐句') or []}
        except Exception:
            _快[k] = {}
    return _快[k]

def 共用程式讀題(句, 整題, 句號, 全句):
    row = _多路(整題, ('卡', '構式', 'W109')).get(句號)
    if not row or not row.get('路'):
        return []
    if row.get('判') == '衝突':
        return ['衝突()']
    m = re.match('用\\s*([^＋\\s]+)', row.get('判', ''))
    got = (row.get('路') or {}).get(m.group(1)) if m else None
    return got if got else ['讀成沒有事實()']

def W109轉接頭(句, 整題, 句號, 全句):
    row = _多路(整題, ('W109',)).get(句號)
    return ((row or {}).get('路') or {}).get('W109') or []
W109原生 = None
_詞數 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100, 'dozen': 12, 'half': Fraction(1, 2), 'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3, 'quarter': Fraction(1, 4), 'third': Fraction(1, 3), 'once': 1, 'pair': 2, 'couple': 2}
_數式 = '\\d+(?:,\\d{3})*(?:\\.\\d+)?'
_阿 = re.compile('(?<![\\w.])\\$?(' + _數式 + ')(?![\\w])')

def _句數(s):
    out = set()
    for m in re.finditer('(?<![\\w./])(\\d+)\\s*/\\s*(\\d+)(?![\\w/])', s):
        out.add(Fraction(int(m.group(1)), int(m.group(2))))
    for m in _阿.finditer(s):
        try:
            v = Fraction(m.group(1).replace(',', ''))
            out.add(v)
            out.add(v / 100)
        except Exception:
            pass
    for w in re.findall('[a-z]+', s.lower()):
        if w in _詞數:
            out.add(Fraction(_詞數[w]))
    return out

def _行字面數(line):
    body = re.sub('"(?:[^"\\\\]|\\\\.)*"', '', line)
    body = re.sub('#\\s*\\S+\\s*$', '', body)
    out = []
    for a, b, x in re.findall('(?<![\\w./])(\\d+)/(\\d+)(?![\\w/])|(?<![\\w./])(' + _數式 + ')(?![\\w/])', body):
        out.append(Fraction(int(a), int(b)) if a else Fraction(x.replace(',', '')))
    return out

def 換數字檢查(pairs):
    可追 = 換後對 = 換題 = 0
    不可追例, 換錯例 = ([], [])
    新值 = [13, 17, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
    for p in pairs:
        s = p['原句']
        nums = [n for ln in p['卡行'] for n in _行字面數(ln)]
        有 = _句數(s)
        if all((n in 有 for n in nums)):
            可追 += 1
        elif len(不可追例) < 5:
            不可追例.append({'題': p['題'], '原句': s, '卡': p['卡行'][:2], '原句沒有': [str(n) for n in nums if n not in 有]})
        if re.search('\\d\\s*/\\s*\\d|%|\\bpercent\\b', s):
            continue
        orig = [m.group(1) for m in _阿.finditer(s)]
        uniq = [x for x in dict.fromkeys(orig) if Fraction(x.replace(',', '')) not in (0, 1, 2)]
        if not uniq:
            continue
        用 = [v for v in 新值 if Fraction(v) not in 有][:len(uniq)]
        if len(用) < len(uniq):
            continue
        mp = dict(zip(uniq, map(str, 用)))
        值表 = {Fraction(k.replace(',', '')): v for k, v in mp.items()}

        def sub(t):

            def f(m):
                try:
                    return 值表.get(Fraction(m.group(1).replace(',', '')), m.group(1))
                except Exception:
                    return m.group(1)
            return re.sub('(?<![\\w./])(' + _數式 + ')(?![\\w/])', f, t)
        s2 = sub(s)
        卡2 = [sub(l) for l in p['卡行']]
        全2 = [sub(x) if i + 1 == p['句號'] else x for i, x in enumerate(p['全句'])]
        換題 += 1
        n2 = [C.對句(l, 全2, None) for l in 卡2]
        g1 = sorted((v for o in _物(p['卡行']) for v in C.摘(o)['數']))
        g2 = sorted((v for o in _物(卡2) for v in C.摘(o)['數']))
        mpv = {Fraction(k.replace(',', '')): Fraction(v) for k, v in mp.items()}

        def 應(v):
            if v in mpv:
                return mpv[v]
            if -v in mpv:
                return -mpv[-v]
            return v
        want = sorted((應(v) for v in g1))
        if all((n == p['句號'] for n in n2)) and g2 == want:
            換後對 += 1
        elif len(換錯例) < 5:
            換錯例.append({'題': p['題'], '原句換後': s2, '卡換後': 卡2[:2], '對齊': n2, '讀出數': [str(x) for x in g2], '應為': [str(x) for x in want]})
    n = len(pairs)
    return {'句數': n, '卡數字可追到原句': 可追, '可追%': round(100 * 可追 / n, 1) if n else 0, '有可換數字的句': 換題, '換數字後對照仍對': 換後對, '仍對%': round(100 * 換後對 / 換題, 1) if 換題 else 0, '不可追例': 不可追例, '換後對不上例': 換錯例}

def main():
    前 = int(sys.argv[sys.argv.index('--前') + 1]) if '--前' in sys.argv else None
    t0 = time.time()
    資料 = 對照(前)
    pairs, b2, 常識, 問 = 資料
    print(f"對照：{len(pairs)} 句（{len({p['題'] for p in pairs})} 題），批次2 {len(b2)} 句只報總數；常識行 {常識}、ask 行 {問}", flush=True)
    res = {'說明': __doc__.split('\n比對')[0].strip(), '題數': len({p['題'] for p in pairs}), '句數': len(pairs), '標籤分布': dict(collections.Counter((t for p in pairs for t in p['標籤'])).most_common()), '換數字檢查': 換數字檢查(pairs), '基線': {}}
    print('換數字檢查', {k: v for k, v in res['換數字檢查'].items() if not k.endswith('例')}, flush=True)
    if '--只檢查' not in sys.argv:
        讀們 = [('共用程式讀題', 共用程式讀題), ('W109 轉接頭', W109轉接頭)]
        if W109原生:
            讀們.append(('W109 原生', W109原生))
        if '--讀題器' in sys.argv:
            spec = sys.argv[sys.argv.index('--讀題器') + 1]
            m, f = spec.split(':')
            讀們.append((spec, getattr(importlib.import_module(m), f)))
        for nm, fn in 讀們:
            r = 量(fn, nm, 資料=資料)
            res['基線'][nm] = r
            print(nm, r['統計'], flush=True)
            for t, v in list(r['依標籤'].items())[:6]:
                print('   ', t, v)
    res['秒'] = round(time.time() - t0, 1)
    out = HERE / ('result_逐句量尺.json' if not 前 else f'result_逐句量尺_前{前}.json')
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('寫入', out, res['秒'], '秒')
if __name__ == '__main__':
    main()
