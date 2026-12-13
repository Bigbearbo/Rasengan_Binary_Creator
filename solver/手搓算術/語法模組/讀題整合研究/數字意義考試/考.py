# -*- coding: utf-8 -*-
import collections, glob, json, re, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
V2 = MOD / '讀題整合研究' / 'A方向' / '閱讀測驗v2'
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究', MOD / '讀題整合研究' / 'A方向', MOD / '分層', V2):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 對照正版卡 as C
import 逐句量尺 as Q
from 分層 import 正版卡翻譯 as T

def _保留批次題():
    out = set()
    for n in range(25, 33):
        for f in glob.glob(str(MOD / '正版卡' / f'批次{n}_*.jsonl')):
            for l in Path(f).read_text(encoding='utf-8').splitlines():
                if l.strip():
                    try:
                        out.add(json.loads(l)['題號'])
                    except Exception:
                        pass
    return out
_詞數 = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000, 'million': 1000000, 'half': Fraction(1, 2), 'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3, 'dozen': 12, 'quarter': Fraction(1, 4), 'third': Fraction(1, 3), 'fourth': Fraction(1, 4), 'fifth': Fraction(1, 5)}
_數式 = re.compile('(?<![\\w.,/])\\$?(\\d{1,3}(?:,\\d{3})+|\\d+)(\\.\\d+)?(?:/(\\d+))?(%| percent)?(?![\\d]|[.,]\\d)')

def 句中數位(s):
    out = []
    for m in _數式.finditer(s):
        v = Fraction(m.group(1).replace(',', '') + (m.group(2) or ''))
        if m.group(3):
            v = v / int(m.group(3))
        if m.group(4):
            v = v / 100
        out.append((v, m.group(0), m.start(), m.end()))
    for m in re.finditer('(?<![\\w-])(' + '|'.join(_詞數) + ')(?![\\w-])', s, re.I):
        w = m.group(1).lower()
        if w in ('third', 'fourth', 'fifth') and (not re.search('\\b(a|one|two|three)[ -]' + w, s, re.I)):
            continue
        out.append((Fraction(_詞數[w]), m.group(1), m.start(1), m.end(1)))
    return out

def 句中數(s):
    return [(v, w) for v, w, _, _ in 句中數位(s)]

def _錢字(s, w, 迄):
    return w.startswith('$') or re.match('\\s*(dollars?|cents?|bucks?)\\b', s[迄:], re.I) is not None
_時字 = {'—', '-', '', '？', '?', '起', '現在', '末', 'start', 'end', 'now', 'before', 'after', 'initially', 'left'}
_錢 = {'dollar', 'usd', 'money', '$', 'cent', 'buck', '錢'}
_純算 = {'乘', '除', '加', '減', '負', '分數', '次方', '倍'}

def _根(w):
    w = str(w).strip().lower()
    if not w:
        return ''
    r = C._詞元(w.split()[-1]) or w.split()[-1]
    return '錢' if r in _錢 or w in _錢 else r
_虛 = {'of', 'a', 'an', 'the', 'per', 'each', 'left', 'in', 'on', 'for', 'to', 'and', 'with', 'total', 'number'}

def _單根們(u):
    u = str(u).strip().lower()
    if not u:
        return set()
    if u in _錢:
        return {'錢'}
    前 = re.split('\\s+of\\s+', u)[0]
    ws = [w for w in re.split('[\\s：:_-]+', 前) if w and w not in _虛]
    if not ws:
        return set()
    w = ws[-1]
    r = C._詞元(w) or w
    return {'錢' if r in _錢 or w in _錢 else r}

def _同主(a, b):
    return bool(a) and a == b
_代 = {'he', 'she', 'they', 'it', 'him', 'her', 'them', 'i', 'we', 'you', 'his', 'their'}

def _時類(x):
    x = str(x).strip().lower()
    if x in ('—', '-', '', '現在', 'now', '現'):
        return '現'
    if x in ('起', 'start', 'before', 'initially', 'beginning', 'at first'):
        return '起'
    if x in ('末', 'end', 'left', 'after', 'final', 'later'):
        return '末'
    return '其他'

def _是數(x):
    return isinstance(x, str) and C._數.match(x.strip()) is not None

def _字們(args):
    return [a for a in args if isinstance(a, str) and (not _是數(a)) and (a.strip() not in _時字)]

def _簽(obj, 數位):
    c = obj.get('概念')
    a = obj.get('參數', [])
    if c == '比例' and len(a) >= 3 and isinstance(a[0], list) and isinstance(a[1], list):
        j = 數位[1] if isinstance(數位, tuple) else 0
        主 = a[0][j] if j < len(a[0]) else a[0][0] if a[0] else ''
        return (_根(主), _單根們(a[2]) if isinstance(a[2], str) else set(), '比例')
    字 = _字們(a)
    if c in ('移轉', '賣出', '比較差', '比較倍') and len(字) >= 3:
        主, 單 = (字[0], 字[2:])
    elif c == '單價':
        主, 單 = (字[0] if 字 else '', ['錢'])
    elif 字 and 字[0] == '名值' and (len(字) > 1) and ('·' in 字[1]):
        段 = 字[1].split('·')
        主, 單 = (段[1] if len(段) > 1 else '', 段[2:3])
    else:
        主, 單 = (字[0] if 字 else '', 字[1:])
    角 = c
    if c in ('擁有', '變化') and a:
        角 = f"{c}@{(_時類(a[-1]) if isinstance(a[-1], str) else '其他')}"
    單們 = set()
    for u in 單:
        單們 |= _單根們(u)
    return (_根(主), 單們, 角)

def 格們(lines):
    out = []
    try:
        objs = C.解(T.翻(list(lines)))
    except Exception:
        return out

    def 走(x, 具名, 位):
        if isinstance(x, dict):
            c = x.get('概念')
            有字 = any((isinstance(a, str) and (not _是數(a)) and (a.strip() not in _時字) for a in x.get('參數', [])))
            新 = x if c not in _純算 and (有字 or 具名 is None) else 具名
            for i, a in enumerate(x.get('參數', [])):
                走(a, 新, i if 新 is x else 位)
        elif isinstance(x, (list, tuple)):
            for j, a in enumerate(x):
                走(a, 具名, (位, j) if not isinstance(位, tuple) else 位)
        elif _是數(x) and 具名 is not None:
            v = C._值(x)
            if v is not None:
                out.append((v,) + _簽(具名, 位))
    for o in objs:
        走(o, None, 0)
    return out

def 標答(pairs, R):
    保 = _保留批次題()
    out = []
    全卡數 = {}
    for p in pairs:
        k = p['題']
        if k in 保:
            continue
        if k not in 全卡數:
            ls = [l for l in R.get(k, []) if not C.是常識(l) and (not l.lstrip().startswith('參考算法('))]
            全卡數[k] = collections.Counter((g[0] for g in 格們(ls)))
            for l in ls:
                if l.lstrip().startswith('ask('):
                    for v, _ in 句中數(l):
                        全卡數[k][v] += 1
        gs = 格們(p['卡行'])
        數們 = 句中數位(p['原句'])
        出現 = collections.Counter((x[0] for x in 數們))
        已用 = collections.defaultdict(set)
        for v, w, _起, 迄 in 數們:
            hit = [g for g in gs if g[0] == v]
            if hit:
                sigs = {(g[1], frozenset(g[2]), g[3]) for g in hit}
                多 = sorted(sigs, key=lambda s: (str(s[0]), sorted(s[1]), str(s[2]))) if len(sigs) > 1 and len(sigs) == 出現[v] else None
                if len(sigs) == 1 or 多:
                    錢 = _錢字(p['原句'], w, 迄)
                    if 多:
                        剩 = [s for s in 多 if s not in 已用[v]] or 多
                        候 = [s for s in 剩 if '錢' in s[1]] or [s for s in 剩 if not s[1]] if 錢 else [s for s in 剩 if '錢' not in s[1]]
                        if len(候) == 1:
                            s, 加錢 = (候[0], 錢)
                        else:
                            s, 加錢 = (剩[0], False)
                        已用[v].add(s)
                        g = (v, s[0], s[1], s[2])
                    else:
                        g = hit[0]
                        加錢 = 錢 and 出現[v] == 1
                    單 = set(g[2])
                    if 加錢:
                        單.add('錢')
                    out.append({'題': k, '句號': p['句號'], '原句': p['原句'], '數': str(v), '字': w, '類': '相關', '標': {'主人': g[1], '單位': sorted(單), '角色': g[3]}})
                else:
                    out.append({'題': k, '句號': p['句號'], '原句': p['原句'], '數': str(v), '字': w, '類': '不定', '標': None})
            elif 全卡數[k][v]:
                out.append({'題': k, '句號': p['句號'], '原句': p['原句'], '數': str(v), '字': w, '類': '不定', '標': None})
            else:
                out.append({'題': k, '句號': p['句號'], '原句': p['原句'], '數': str(v), '字': w, '類': '無關', '標': None})
    return out

def _一格級(t, g):
    級 = 0
    if set(t['單位']) & g[2] or (not t['單位'] and (not g[2])):
        級 = 1
        if _同主(t['主人'], g[1]) or (t['主人'] in _代 and g[1]):
            級 = 2
            if t['角色'] == g[3]:
                級 = 3
    return 級

def _衝突上限(級, b, 別們):
    for g in 別們:
        if not g[2] & b[2] and (g[2] or b[2]):
            級 = 0
        elif g[1] != b[1] and (not (g[1] in _代 or b[1] in _代)):
            級 = min(級, 1)
        elif g[3] != b[3]:
            級 = min(級, 2)
    return 級

def 判組(標組, 讀格):
    import itertools
    簽們 = [json.dumps(t['標'], sort_keys=True, ensure_ascii=False) for t in 標組]
    if len(set(簽們)) < len(簽們):
        唯 = list(dict.fromkeys(簽們))
        r = 判組([標組[簽們.index(s)] for s in 唯], 讀格)
        return [r[唯.index(s)] for s in 簽們]
    v = Fraction(標組[0]['數'])
    hit = [g for g in 讀格 if g[0] == v]
    n, m = (len(標組), len(hit))
    if not hit:
        return [(0, False, None)] * n
    級表 = [[_一格級(t['標'], g) for g in hit] for t in 標組]
    最, 最配 = (-1, None)
    if n * m <= 64:
        for 選 in itertools.permutations(range(m), min(n, m)):
            for 誰 in itertools.permutations(range(n), m) if n > m else [range(n)]:
                配 = dict(zip(誰, 選))
                s = sum((級表[i][j] for i, j in 配.items()))
                if s > 最:
                    最, 最配 = (s, 配)
    else:
        配, 用 = ({}, set())
        for i in range(n):
            j = max((j for j in range(m) if j not in 用), key=lambda j: 級表[i][j], default=None)
            if j is not None:
                配[i] = j
                用.add(j)
        最配 = 配
    別們 = [hit[j] for j in range(m) if j not in set(最配.values())]
    out = []
    for i in range(n):
        if i not in 最配:
            out.append((0, False, None))
            continue
        b = hit[最配[i]]
        out.append((_衝突上限(級表[i][最配[i]], b, 別們), True, b))
    return out

def 判一數(標, 讀格):
    v = Fraction(標['數'])
    if 標['類'] == '無關':
        hit = [g for g in 讀格 if g[0] == v]
        return (3 if not hit else 0, bool(hit), hit[0] if hit else None)
    return 判組([標], 讀格)[0]

def 多報(讀, 標們):
    該 = collections.defaultdict(set)
    句們 = set()
    for t in 標們:
        k = (t['題'], t['句號'])
        句們.add(k)
        if t['類'] != '無關':
            該[k].add(Fraction(t['數']))
    總 = 多 = 0
    for k, ls in 讀.items():
        if k not in 句們:
            continue
        for g in 格們(ls):
            總 += 1
            多 += g[0] not in 該[k]
    return {'數字格': 總, '多報格': 多, '多報率%': round(100 * 多 / max(1, 總), 1)}

def 統計(標們, 讀):
    c = collections.Counter()
    例 = []
    組 = collections.defaultdict(list)
    for t in 標們:
        if t['類'] == '相關' and (t['題'], t['句號']) in 讀:
            組[t['題'], t['句號'], t['數']].append(t)
    組判 = {}
    for k, ts in 組.items():
        for t, r in zip(ts, 判組(ts, 格們(讀[k[:2]]))):
            組判[id(t)] = r
    for t in 標們:
        key = (t['題'], t['句號'])
        if key not in 讀 or t['類'] == '不定':
            continue
        級, 有, g = 組判[id(t)] if t['類'] == '相關' else 判一數(t, 格們(讀[key]))
        if t['類'] == '無關':
            c['無關'] += 1
            c['無關對'] += 級 == 3
            continue
        c['相關'] += 1
        c['說'] += 有
        for i in (1, 2, 3):
            c[f'{i}級'] += 級 >= i
        if len(例) < 400:
            例.append({**{k: t[k] for k in ('題', '句號', '原句', '數', '字', '標')}, '讀': 讀[key][:4], '讀格': (g[1], sorted(g[2]), g[3]) if g else None, '級': 級})
    n = max(1, c['相關'])
    return ({'相關數': c['相關'], '覆蓋%': round(100 * c['說'] / n, 1), '一級 單位%': round(100 * c['1級'] / n, 1), '二級 單位＋主人%': round(100 * c['2級'] / n, 1), '三級 全對%': round(100 * c['3級'] / n, 1), '無關數': c['無關'], '無關說得出%': round(100 * c['無關對'] / max(1, c['無關']), 1), **多報(讀, 標們)}, 例)

def _v2():
    import 閱讀測驗v2 as M
    import 量_多家 as MD
    樣 = M._讀(M.樣本檔, None)
    rows = 樣['rows']
    全句 = {p['題']: p['全句'] for p in rows}
    d = M.全讀()
    家們 = {'ultra': 'nvidia/nemotron-3-ultra-550b-a55b:free', 'minimax': 'nim/minimaxai/minimax-m3.1-flash', 'Qwen3-8B': M.QWEN}
    out = {}
    for 名, 家 in 家們.items():
        A = {k: v for k, v in d.get(f'a|{家}', {}).items() if v.get('回')}
        讀 = {}
        for p in rows:
            if p['題'] in A:
                讀[p['題'], p['句號']] = MD.行們(A, p, 全句, True)
        out[名] = 讀
    if '--不程式' in sys.argv:
        return (rows, out)
    out['程式（逐句多路）'] = {(p['題'], p['句號']): Q.共用程式讀題(p['原句'], p['整題'], p['句號'], p['全句']) for p in rows}
    return (rows, out)

def 考(讀題函式, 名稱='讀題器', 範圍='v2', 標們=None, 資料=None):
    pairs, _, _, _ = 資料 or Q.對照()
    if 範圍 == 'v2':
        import 閱讀測驗v2 as M
        keys = {(p['題'], p['句號']) for p in M._讀(M.樣本檔, None)['rows']}
        pairs = [p for p in pairs if (p['題'], p['句號']) in keys]
    讀 = {}
    for p in pairs:
        try:
            讀[p['題'], p['句號']] = [str(x) for x in 讀題函式(p['原句'], p['整題'], p['句號'], p['全句']) or []]
        except Exception:
            讀[p['題'], p['句號']] = []
    標們 = 標們 or [json.loads(l) for l in (HERE / '標答.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    return 統計(標們, 讀)

def 考檔(path, 名稱='讀題器', 標們=None):
    讀 = {}
    for l in Path(path).read_text(encoding='utf-8').splitlines():
        if l.strip():
            x = json.loads(l)
            讀[x['題'], int(x['句號'])] = x.get('行') or []
    標們 = 標們 or [json.loads(l) for l in (HERE / '標答.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    return 統計(標們, 讀)

def main():
    t0 = time.time()
    資料 = Q.對照()
    pairs = 資料[0]
    R, _, _ = C.卡們()
    標們 = 標答(pairs, R)
    (HERE / '標答.jsonl').write_text(''.join((json.dumps(t, ensure_ascii=False) + '\n' for t in 標們)), encoding='utf-8')
    計 = collections.Counter((t['類'] for t in 標們))
    res = {'說明': __doc__.split('\n\n')[1].strip(), '標答': {'句數': len({(t['題'], t['句號']) for t in 標們}), '數字': len(標們), **計}, 'v2 樣本': {}, '開發全部': {}}
    print('標答', res['標答'], flush=True)
    if '--只標答' in sys.argv:
        return
    rows, 家讀 = _v2()
    keys = {(p['題'], p['句號']) for p in rows}
    v2標 = [t for t in 標們 if (t['題'], t['句號']) in keys]
    res['v2 樣本']['標答'] = dict(collections.Counter((t['類'] for t in v2標)))
    例們 = {}
    for 名, 讀 in 家讀.items():
        s, 例 = 統計(v2標, 讀)
        res['v2 樣本'][名] = s
        例們[名] = 例
        print(名, s, flush=True)
    if '--全程式' in sys.argv:
        s, 例 = 統計(標們, {(p['題'], p['句號']): Q.共用程式讀題(p['原句'], p['整題'], p['句號'], p['全句']) for p in pairs})
        res['開發全部']['程式（逐句多路）'] = s
        print('開發全部 程式', s, flush=True)
    res['秒'] = round(time.time() - t0)
    (HERE / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    (HERE / '例.json').write_text(json.dumps(例們, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(res, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    main()
