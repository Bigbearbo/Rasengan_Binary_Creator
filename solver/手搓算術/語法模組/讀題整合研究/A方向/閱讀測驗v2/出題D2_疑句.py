# -*- coding: utf-8 -*-
import collections, hashlib, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
詞 = '詞' in sys.argv[2:]
例 = '例' in sys.argv[2:]
例3 = '例3' in sys.argv[2:]
例 = 例 or 例3
詞 = 詞 or 例
import 比例讀法
濾 = '濾' in sys.argv[2:] or 詞
_argv, sys.argv = (sys.argv, sys.argv[:1])
import 閱讀測驗v2 as V
sys.argv = _argv
sys.path.insert(0, str(V.MOD))
from 取題 import 是保留
Q, C, O = (V.Q, V.C, V.O)
UL = 'nvidia/nemotron-3-ultra-550b-a55b:free'
版標 = 'D5' if 例 else 'D4' if 詞 else 'D3' if 濾 else 'D2'
OUT = HERE / f'result_{版標}.json'
_稱號 = {'Mr', 'Mrs', 'Ms', 'Dr', 'Miss', 'Sir', 'Mister'}

def 只人名(候, 文):
    低 = re.findall('\\b[a-z]+\\b', 文)
    好 = [n for n in 候 if n[:1].isupper() and n.split()[0] not in _稱號 and (n.lower() not in 低)]
    return 好 or 候
_nlp = None

def 主詞名詞(文):
    global _nlp
    if _nlp is None:
        import spacy
        _nlp = spacy.load('en_core_web_sm')
    out = []
    for t in _nlp(文):
        if t.pos_ != 'NOUN' or t.dep_ not in ('nsubj', 'nsubjpass', 'poss') or t.ent_type_ in ('DATE', 'TIME', 'MONEY', 'QUANTITY', 'CARDINAL'):
            continue
        w = t.text.lower()
        if len(w) > 2 and w not in out:
            out.append(w)
    return out

def 比例候選(文, 含人=False, 上限=6):
    主詞名詞('x')
    out = []
    for c in _nlp(文).noun_chunks:
        if c.root.ent_type_ in (('DATE', 'TIME') if 含人 else ('PERSON', 'DATE', 'TIME')) or c.root.lemma_.lower() in ('ratio', 'he', 'she', 'it', 'they', 'i', 'we', 'you'):
            continue
        toks = [t for t in c if t.pos_ not in ('DET', 'PRON', 'NUM') and (not t.is_punct) and (t.dep_ != 'poss')]
        if not toks:
            continue
        原 = ' '.join((t.text.lower() for t in toks))
        顯 = ' '.join([t.text.lower() for t in toks[:-1]] + [toks[-1].lemma_.lower()])
        if all((顯 != o[0] for o in out)):
            out.append((顯, 原))
    return out[:上限]

def 每首(句):
    主詞名詞('x')
    片 = list(_nlp(句).noun_chunks)

    def 數(c):
        for t in c:
            if t.like_num:
                return 比例讀法._值(t.text) or (int(t.text) if t.text.isdigit() else None)
        return 1 if c[0].lower_ in ('a', 'an', 'one') else None
    名 = lambda c: c.root.lemma_.lower()
    y = next((c for c in 片 if c.start >= 1 and c.root.pos_ == 'NOUN'), None)
    if y is None:
        return None
    M = 數(y) or 1
    x = next((c for c in 片 if c.start >= y.end and any((t.like_num for t in c))), None)
    if x is None or 數(x) is None:
        return None
    if 比例讀法.是率(名(x), 名(y)):
        return '率'
    return (名(y), M, 名(x), 數(x))

def 比例格3(句, 句號, 全句, 臂, 步):
    r = 比例讀法.找比例(句)
    if r is None:
        return (None, set())
    if r['類'] == '率':
        步.append({'格': '比例', '不碰': 'rate（兩邊度量詞不同／單邊度量詞／Y 帶事件從句）', 'X': r['X'], 'Y': r['Y']})
        return (None, set())
    if r['類'] == '每M':
        步.append({'格': '比例', '程式直接定': f"{r['N']} {r['X']} 對 {r['M']} {r['Y']}", '由': 'N X for every M Y'})
        return (f"ratio([{r['X']}, {r['Y']}], [{r['N']}, {r['M']}])", {str(r['N']), str(r['M'])})
    if r['類'] == '每首':
        t = 每首(句)
        if t is None or t == '率':
            步.append({'格': '比例', '不碰': 'For every 句取不到兩邊或是 rate'})
            return (None, set())
        Y, M, X, N = t
        步.append({'格': '比例', '程式直接定': f'{M} {Y} 對 {N} {X}', '由': 'For every M Y …N X'})
        return (f'ratio([{Y}, {X}], [{M}, {N}])', {str(M), str(N)})
    數們 = r['數']
    k = len(數們)
    候 = 比例候選(句, 含人=k == 3, 上限=8 if k == 3 else 6)
    if len(候) < k:
        return (None, set())
    字 = 'two' if k == 2 else 'three'
    疑 = 疑句('比例', 句號, ':'.join(數們), 'ratio', [c[0] for c in 候])
    問句 = f"In S{句號}, the ratio {':'.join(數們)} compares which {字} things, in order? Choose {字} from: " + ', '.join((c[0] for c in 候)) + '.'
    答 = 問一(提示(全句, 句號, 問句).replace('Answer with one name only.', f'Answer with the {字} things only, in order, separated by a comma.'), 臂)
    低 = (答 or '').lower()
    命 = []
    for 顯, 原 in 候:
        pos = [低.find(x) for x in (顯, 原) if x in 低]
        if pos:
            命.append((min(pos), 顯))
    命.sort()
    if len(命) >= k:
        步.append({'格': '比例', '疑': 疑, '問句': 問句, '答': 答, '驗': '過'})
        return (f"ratio([{', '.join((c[1] for c in 命[:k]))}], [{', '.join(數們)}])", set(數們))
    步.append({'格': '比例', '疑': 疑, '問句': 問句, '答': 答, '驗': f'沒命中{k}個候選→照舊'})
    return (None, set())

def 比例格(句, 句號, 全句, 臂, 步):
    if 例3:
        return 比例格3(句, 句號, 全句, 臂, 步)
    m = re.search('\\b(\\d+)\\s*:\\s*(\\d+)\\b', 句) or re.search('\\bratio of (\\d+) to (\\d+)\\b', 句, re.I)
    if m:
        a, b = (m.group(1), m.group(2))
        候 = 比例候選(句)
        if len(候) < 2:
            return (None, set())
        疑 = 疑句('比例', 句號, f'{a}:{b}', 'ratio', [c[0] for c in 候])
        問句 = f'In S{句號}, the ratio {a}:{b} compares which two things, in order? Choose two from: ' + ', '.join((c[0] for c in 候)) + '.'
        答 = 問一(提示(全句, 句號, 問句).replace('Answer with one name only.', 'Answer with the two things only, in order, separated by a comma.'), 臂)
        低 = (答 or '').lower()
        命 = []
        for 顯, 原 in 候:
            pos = [低.find(x) for x in (顯, 原) if x in 低]
            if pos:
                命.append((min(pos), 顯))
        命.sort()
        if len(命) >= 2:
            步.append({'格': '比例', '疑': 疑, '問句': 問句, '答': 答, '驗': '過'})
            return (f'ratio([{命[0][1]}, {命[1][1]}], [{a}, {b}])', {a, b})
        步.append({'格': '比例', '疑': 疑, '問句': 問句, '答': 答, '驗': '沒命中兩個候選→照舊'})
        return (None, set())
    m = re.search('\\b(\\d+) ([a-z ]+?) for every (?:one |a |an |1 )?([a-z ]+?)(?:,|\\.|\\?| and )', 句, re.I)
    if m:
        N, X, Y = (m.group(1), m.group(2).lower().strip(), m.group(3).lower().strip())
        步.append({'格': '比例', '程式直接定': f'{N} {X} 對 1 {Y}', '由': 'N X for every Y'})
        return (f'ratio([{X}, {Y}], [{N}, 1])', {N})
    return (None, set())
AQ = V._接問()
X, Qw, zerogpu = (AQ.X, AQ.Qw, AQ.zerogpu)
_v = AQ.版們['v7']

def 疑句(種類, 句號, N, 物, 候):
    return f"(疑 {種類} S{句號} (數 {N} {物}) 候選 {' '.join((c.replace(' ', '_') for c in 候))})"
_樣 = {'主人': 'In S{n}, who has the {N} {物}?', '給方': 'In S{n}, who gives away, uses up or loses the {N} {物}?', '率主': 'In S{n}, who gets {N} {物} for each {每}?', '部主': 'In S{n}, whose {物} is the {N} a part of?', '比主': 'In S{n}, who has {N} {比} {物} than someone else?'}
_種格 = {'有': '主人', '變': '給方', '率': '率主', '部': '部主', '比': '比主'}

def 疑轉問(疑, **kw):
    m = re.match('\\(疑 (\\S+) S(\\d+) \\(數 (\\S+) (.*?)\\) 候選 (.*)\\)$', 疑)
    種類, n, N, 物, 候 = (m.group(1), m.group(2), m.group(3), m.group(4), [c.replace('_', ' ') for c in m.group(5).split()])
    return (_樣[種類].format(n=n, N=N, 物=物, **kw) + ' Choose one: ' + ', '.join(候) + '.', 候)

def 提示(全句, 句號, 問句):
    題 = '\n'.join((f'S{i}: {s}' for i, s in enumerate(全句[:句號], 1)))
    return f'Read the problem, then answer one short question. Do not solve the problem.\n\n{題}\n\nQuestion: {問句}\nAnswer with one name only.\nAnswer:'

def 收答(a, 候):
    a = (a or '').lower()
    hit = [c for c in 候 if re.search('\\b' + re.escape(c.lower()) + '\\b', a)]
    return hit[0] if len(hit) == 1 else None

def 讀一句(全句, 句號, 臂, 問主=True):
    上文, 句 = (' '.join(全句[:句號]), 全句[句號 - 1])
    v = _v
    數們 = X.抽數(句)
    步, 行, 已種 = ([], [], [])
    if 例 and 問主:
        比行, 去 = 比例格(句, 句號, 全句, 臂, 步)
        if 比行:
            行.append(比行)
            數們 = [x for x in 數們 if x['字'].strip() not in 去]
    if not 數們 and (not 行):
        return (None, '轉不出', 步)
    人 = X.名字們(上文, 句)
    for j, x in enumerate(數們):
        N, 物, 數 = (x['字'].strip(), x['物'], X._vs(x['值']))
        主候 = [n for n in 人 if n.lower() != 物]
        主 = 主候[0] if 主候 else 'it'
        if j >= 3:
            種, 參 = next(((t, p) for xx, t, p in reversed(已種) if xx['錢'] == x['錢']), 已種[-1][1:])
            步.append({'格': '種類', '問': N, '程式鎖': 種, '由': '繼承'})
        else:
            ks = AQ.可種(句, x, v)
            種, 參 = ('有', None)
            if x['百'] or x['值'].denominator != 1:
                種 = '部'
                步.append({'格': '種類', '問': N, '程式鎖': '部', '由': '百分比／分數'})
            if 種 == '有' and '價' in ks:
                a = AQ.短(上文, 句, v['價問'].format(N=N), 'v7', 臂)
                步.append({'格': '價', '疑': 疑句('價', 句號, N, 物, ['each', 'total']), '問': N, '答': a})
                if a.startswith('yes'):
                    種 = '價'
            d = AQ.附每(句, x)
            if 種 == '有' and d == 'one':
                種, 參 = ('價', None) if x['錢'] else ('率', 'one')
                步.append({'格': '種類', '問': N, '程式鎖': 種, '由': '數後 each'})
            if 種 == '有' and d and (d != 'one') and (d != 物):
                種, 參 = ('率', d)
                步.append({'格': '每', '問': N, '程式鎖': d, '由': '數字自帶每'})
            if 種 == '有' and '比' in ks:
                a = AQ.短(上文, 句, v['比問'].format(N=N), 'v7', 臂)
                步.append({'格': '比', '疑': 疑句('比式', 句號, N, 物, ['more', 'less', 'times']), '問': N, '答': a})
                if a[:4] in ('more', 'less') or a.startswith('times'):
                    種, 參 = ('比', a[:4])
            if 種 == '有' and AQ.方向(句, x) == -1:
                a = AQ.短(上文, 句, v['變問'].format(N=N, 物=物, 主=主), 'v7', 臂)
                步.append({'格': '增減', '疑': 疑句('增減', 句號, N, 物, ['lose', 'keep']), '問': N, '答': a})
                if a.startswith('yes'):
                    種, 參 = ('變', -1)
            if 問主 and 濾 and (種 in _種格):
                人只 = [n for n in 只人名(主候, 上文 + ' ' + 句) if n.lower() != 物]
                if 詞:
                    人只 += [n for n in 主詞名詞(上文 + ' ' + 句) if n not in 人只 and n not in 物.split()][:3]
                if len(人只) == 1 and 人只[0] != 主候[0]:
                    步.append({'格': '主人', '程式直接定': 人只[0], '程式原本': 主, '驗': '候選只剩一個人名'})
                    主 = 人只[0]
                主候 = 人只 if len(人只) >= 2 else 主候[:1]
            if 問主 and 種 in _種格 and (len(主候) >= 2):
                候 = 主候[:4]
                疑 = 疑句(_種格[種], 句號, N, 物, 候)
                問句, 候 = 疑轉問(疑, 每=參 or 'one', 比={'more': 'more', 'less': 'fewer'}.get(參, 'times as many'))
                a = 問一(提示(全句, 句號, 問句), 臂)
                選 = 收答(a, 候)
                步.append({'格': '主人', '疑': 疑, '問句': 問句, '答': a, '驗': '過' if 選 else '沒命中候選→用程式第一個', '程式原本': 主})
                if 選:
                    主 = 選
        已種.append((x, 種, 參))
        if 種 == '有':
            行.append(f'have({主}, {物}, {數}, -)')
        elif 種 == '價':
            行.append(f"price({(物 if 物 != 'dollar' else 'item')}, {數}, each)")
        elif 種 == '部':
            後 = 句[x['起'] + len(x['字']):].lower()
            if re.match('\\s*(?:of|percent of)\\s+(?:the|all|them|his|her|their)\\b', 後):
                行.append(f'subset({主}, {物}, {數})')
            else:
                行.append(f'percent({主}, {物}, {數})')
        elif 種 == '率':
            行.append(f'rate({主}, {物}, {數}, {參})')
        elif 種 == '變':
            行.append(f'change({主}, {物}, -{數})')
        elif 種 == '比':
            基 = next((n for n in 人 if n != 主), 'before')
            ref = f'have({基}, {物}, ?, -)'
            e = {'more': f'add({ref}, {數})', 'less': f'sub({ref}, {數})'}.get(參, f'mul({數}, {ref})')
            行.append(f'have({主}, {物}, {e}, -)')
    return (行, None, 步)

def 問一(p, 臂):
    if 臂 == '全否':
        return 'no'
    if 臂 == 'qwen':
        ok, p2, _ = O.PRIV.check(p)
        if not ok:
            return ''
        k = Qw.指紋(p)
        if k in Qw.快:
            return re.sub('<think>.*?</think>', '', Qw.快[k]['回'] or '', flags=re.S).strip()
        if p not in Qw.待:
            Qw.待.append(p)
        raise AQ.待答()
    t = O.問(臂, p, 上限=40) or ''
    return re.sub('<think>.*?</think>', '', t, flags=re.S).strip()
AQ.問 = 問一

def _目():
    樣 = V._讀(V.樣本檔, None)
    程 = V._讀(V.讀檔, {})['程式']
    rows = [p for p in 樣['rows'] if not 是保留(p['題'])]
    return (樣, rows, 程, [p for p in rows if V.程式狀(程[f"{p['題']}#{p['句號']}"]) != '讀'])

def _存臂(名, d):
    V._存(HERE / f'讀出_{版標}_{名}.json', d)

def 跑(臂名):
    _, _, _, 目 = _目()
    臂 = {'qwen': 'qwen', 'ultra': UL, '全否': '全否'}[臂名]
    for 輪 in range(1, 11):
        Qw.待.clear()
        d = {}
        for p in 目:
            try:
                行, 不, 步 = 讀一句(p['全句'], p['句號'], 臂)
            except AQ.待答:
                continue
            except O.額度用完 as e:
                print('額度用完：', e)
                _存臂(臂名, d)
                return
            except Exception as e:
                行, 不, 步 = (None, f'例外 {type(e).__name__}', [])
            d[f"{p['題']}#{p['句號']}"] = {'行': 行 or [], '不': 不, '步': 步}
        print(f'  {臂名} 第 {輪} 輪：答完 {len(d)}／{len(目)}，新題 {len(Qw.待)}', flush=True)
        _存臂(臂名, d)
        if 臂 != 'qwen' or not Qw.待:
            break
        try:
            outs, _sk = zerogpu.ask_batch(list(Qw.待), max_new_tokens=Qw.設定['max_new_tokens'])
        except RuntimeError as e:
            print('  ZeroGPU 停：', e, flush=True)
            break
        with Qw.CACHE.open('a', encoding='utf-8') as f:
            for p, o in zip(Qw.待, outs):
                if o is None:
                    continue
                列 = {'指紋': Qw.指紋(p), '家': 'zerogpu', '模型': Qw.模型, '提示雜湊': hashlib.sha256(p.encode()).hexdigest()[:16], '設定': Qw.設定, '版': 'v9疑句', '回': o}
                Qw.快[列['指紋']] = 列
                f.write(json.dumps(列, ensure_ascii=False) + '\n')
        print(f'  ZeroGPU 今天 {zerogpu._today_used()}', flush=True)

def _首(m):
    return Q._根(m['字'][0]) if m['字'] else ''

def 判主(pred, gold):
    r = Q.判句(pred, gold)
    if r != '一致':
        return r
    pool = [C.摘(o) for o in Q._物(pred)]
    for g in (C.摘(o) for o in Q._物(gold)):
        j = next((i for i, p in enumerate(pool) if p['數'] == g['數'] and p['概'] == g['概'] and (_首(p) == _首(g))), None)
        if j is None:
            return '部分'
        pool.pop(j)
    return '一致'

def 判():
    O.只快取 = True
    樣, rows, 程, 目 = _目()
    q, G = C.官方()
    sid = lambda p: f"{p['題']}#{p['句號']}"
    表, 逐表, 例 = ({}, {}, [])
    for 名 in ('qwen', 'ultra', '全否'):
        f = HERE / f'讀出_{版標}_{名}.json'
        if not f.exists():
            continue
        B9 = V._讀(f, {})
        臂 = {'qwen': 'qwen', 'ultra': UL, '全否': '全否'}[名]
        B7 = {}
        for p in 目:
            try:
                行, 不, _ = 讀一句(p['全句'], p['句號'], 臂, 問主=False)
            except AQ.待答:
                行 = None
            B7[sid(p)] = 行 or []
        rs = [p for p in 目 if sid(p) in B9]
        版們 = [('v7', lambda p: B7[sid(p)]), ('v9 疑句問主人', lambda p: B9[sid(p)]['行'])]
        if 版標 == 'D5':
            f4 = HERE / f'讀出_D4_{名}.json'
            if f4.exists():
                B4 = V._讀(f4, {})
                版們.insert(1, ('v11（D4，無比例格）', lambda p: B4[sid(p)]['行'] if sid(p) in B4 else []))
        for 版, 取 in 版們:
            嚴, 逐嚴 = V.量讀(rs, 取)
            主, 逐主 = V.量讀(rs, 取, 判主)
            整 = collections.Counter()
            for k in sorted({p['題'] for p in rs}):
                ps = [p for p in 樣['rows'] if p['題'] == k]
                讀 = {p['句號']: 程[sid(p)] if V.程式狀(程[sid(p)]) == '讀' else 取(p) if p in rs else [] for p in ps}
                整[V.整題(k, V.卡全(k), 讀, G.get(k))[0]] += 1
            表[f'{名}｜{版}'] = {'嚴判': 嚴['總'], '嚴判＋主人': 主['總'], '整題（規則1b）': dict(整)}
            逐表[f'{名}｜{版}'] = 逐主
        問, 改, 救, 傷 = (0, 0, 0, 0)
        for p in rs:
            步 = [s for s in B9[sid(p)]['步'] if s.get('格') == '主人']
            問 += len(步)
            改 += sum((1 for s in 步 if s['驗'] == '過' and s['答'] and s.get('程式原本') and (收答(s['答'], [s['程式原本']]) is None)))
            a, b = (逐表[f'{名}｜v7'].get(sid(p)), 逐表[f'{名}｜v9 疑句問主人'].get(sid(p)))
            救 += a != '一致' and b == '一致'
            傷 += a == '一致' and b != '一致'
            if 名 != '全否' and a != '一致' and (b == '一致') and (len(例) < 3):
                例.append({'臂': 名, '題': p['題'], '句': p['原句'], '卡': p['卡行'][:3], '主人格': 步, 'v7 讀成': B7[sid(p)], 'v9 讀成': B9[sid(p)]['行'], '判（嚴判＋主人）': f'v7 {a} → v9 {b}'})
        表[f'{名}｜主人格'] = {'句數': len(rs), '問主人題數': 問, '模型改掉程式第一個': 改, '救（嚴判＋主人）': 救, '傷': 傷}
    out = {'說明': 'v9＝v7＋卡住的主人格改用 (疑 主人 S# …) → 英文問句；同 347 句（程式沒讀／歧義）', '臂': 表, '例': 例}
    V._存(OUT, out)
    print(json.dumps(out, ensure_ascii=False, indent=1)[:6000])
if __name__ == '__main__':
    {'qwen': lambda: 跑('qwen'), 'ultra': lambda: 跑('ultra'), '全否': lambda: 跑('全否'), '判': 判}[sys.argv[1]]()
