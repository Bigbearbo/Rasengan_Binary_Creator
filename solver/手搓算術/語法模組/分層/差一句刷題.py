# -*- coding: utf-8 -*-
import collections
import hashlib
import json
import os
import random
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (HERE, MOD, MOD / '工具', MOD / '英文階梯'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
團隊 = Path('__internal__/團隊系統')
身分 = '差一句刷題線第一任'
全尺 = '隨機開發,尺二,開發,外池,NIM'
禁尺 = {'驗收半', '隨機驗收'}
import 候選規則產生器 as C
出夾 = C.出夾
工作夾 = C.工作夾
日 = os.environ.get('差一句日') or time.strftime('%Y-%m-%d')

def _參(名, 預=None):
    if 名 in sys.argv:
        i = sys.argv.index(名)
        if i + 1 < len(sys.argv) and (not sys.argv[i + 1].startswith('--')):
            return sys.argv[i + 1]
        return True
    return 預

def _解壓預設():
    舊 = os.environ.pop('子句解壓', None)
    try:
        import 英文讀解_子句解壓 as Z
        v = '1' if Z.開() else '0'
    except Exception:
        v = '0'
    if 舊 is not None:
        os.environ['子句解壓'] = 舊
    C.基線解壓[0] = v
    return v

def 口徑():
    d = {'開關': C.引擎開關, '子句解壓': C.基線解壓[0], '掛法': '現行主線', '程式': '差一句v1'}
    return hashlib.sha256(json.dumps(d, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:8]

def 題們(尺):
    assert 尺 not in 禁尺, '驗收半／隨機驗收不准看逐題'
    import 比率骨架_量 as M
    return M.題們(尺)

def 快取檔(尺):
    return 工作夾 / f'差一句_{C.版()}_{口徑()}_{尺}.json'

def 最新快取(尺):
    fs = sorted(工作夾.glob(f'差一句_*_{口徑()}_{尺}.json'), key=lambda p: p.stat().st_mtime)
    return fs[-1] if fs else None

def 是差一句(卡們):
    return bool(卡們) and len({x[0] for x in 卡們}) == 1

def _存(檔, d):
    暫 = 檔.with_suffix('.tmp')
    for n in range(10):
        try:
            暫.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
            os.replace(暫, 檔)
            return
        except OSError:
            time.sleep(2 + n)
    raise

def 找(尺們, 前=None):
    for 尺 in 尺們:
        檔 = 最新快取(尺) or 快取檔(尺)
        舊 = json.load(open(檔, encoding='utf-8')) if 檔.exists() else {'版': C.版(), '口徑': 口徑(), '尺': 尺, '題': {}}
        ts = 題們(尺)
        if 前:
            ts = ts[:int(前)]
        t0 = time.time()
        新 = 0
        for n, (號, q, g, _s) in enumerate(ts, 1):
            if 號 in 舊['題']:
                continue
            r = C.解(q)
            d = {'欄': r.get('欄'), '答': None if r.get('答') is None else str(r['答']), '標': None if g is None else str(g), '對': C.答對(r, g) if g is not None else None, '拒因': str(r.get('拒因') or '')[:200]}
            if r.get('欄') == '拒':
                卡 = C.卡住句(q, r.get('拒因'))
                d['卡'] = [list(x) for x in 卡]
                d['差一句'] = 是差一句(卡)
            舊['題'][號] = d
            新 += 1
            if 新 % 50 == 0:
                _存(檔, 舊)
                print(f'   {尺} {n}/{len(ts)}（{time.time() - t0:.0f} 秒）', flush=True)
        _存(檔, 舊)
        計 = collections.Counter((v['欄'] for v in 舊['題'].values()))
        差 = sum((1 for v in 舊['題'].values() if v.get('差一句')))
        print(f"① {尺} {len(舊['題'])} 題（新算 {新}，{time.time() - t0:.0f} 秒）：主 {計['主']}／通報 {計['通報']}／拒 {計['拒']}｜差一句 {差}", flush=True)

def 讀全部(尺們=None):
    out = {}
    for 尺 in 尺們 or 全尺.split(','):
        p = 最新快取(尺)
        if not p:
            continue
        d = json.load(open(p, encoding='utf-8'))
        文 = {號: (q, g) for 號, q, g, _s in 題們(尺)}
        out[尺] = (d, 文)
    return out

def 差一句們(全):
    out = []
    for 尺, (d, 文) in 全.items():
        for 號, v in d['題'].items():
            if v.get('差一句') and 號 in 文 and (v.get('標') is not None):
                k, s = (v['卡'][0][0], v['卡'][0][1])
                out.append((尺, 號, 文[號][0], 文[號][1], k, s))
    return out

def 群表(差們):
    群 = collections.defaultdict(list)
    for 尺, 號, q, g, k, s in 差們:
        tok = C.剖([s])[0]
        群[C.群鍵(tok)].append((尺, 號, s))
    return dict(sorted(群.items(), key=lambda kv: -len(kv[1])))
_改寫題 = 'A very simple rule-based reader of math word problems can read every sentence of the problem below EXCEPT one.\nRewrite ONLY that one sentence into 1-3 short, plain English sentences the simple reader understands.\nRules: keep every number, name and object word exactly as written; do NOT compute anything, do NOT add new numbers, do NOT answer the question; keep the meaning exactly. If the sentence is a question, rewrite it as a simpler question.\nPatterns the reader knows (examples): "Tom has 5 apples." "Tom gives 3 apples to Ann." "Tom buys 4 pens." "Each pen costs $2." "Ann has 3 more apples than Tom." "Ann has 2 times as many apples as Tom." "Tom eats 2 apples." "Tom works 8 hours each day." "Tom sells half of the apples." "How many apples does Tom have now?"\nGive up to 3 ALTERNATIVE rewrites. Each alternative is ONE line starting with "R: " and contains ALL its short sentences on that same line (e.g. "R: Tom buys 5 pens. Each pen costs $2."). No other text.\n\nProblem: {q}\n\nSentence the reader cannot read: {s}'
_數詞 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000, 'dozen': 12, 'twice': 2, 'double': 2, 'doubled': 2, 'triple': 3, 'tripled': 3, 'thrice': 3, 'half': Fraction(1, 2), 'third': Fraction(1, 3), 'quarter': Fraction(1, 4), 'fourth': Fraction(1, 4), 'fifth': Fraction(1, 5), 'pair': 2, 'couple': 2}

def _數們(s):
    out = []
    for m in re.finditer('\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?', s):
        try:
            out.append(Fraction(m.group(0).replace(',', '')))
        except Exception:
            pass
    return out

def _可用數(s):
    v = set(_數們(s))
    for w in re.findall('[a-z]+', s.lower()):
        if w in _數詞:
            v.add(Fraction(_數詞[w]))
        if w.endswith('s') and w[:-1] in _數詞:
            v.add(Fraction(_數詞[w[:-1]]))
    if '%' in s or 'percent' in s.lower():
        v |= {Fraction(100)} | {x / 100 for x in list(v)}
    v |= {Fraction(1), Fraction(1, 2) if 'half' in s.lower() else Fraction(1)}
    return v

def 數守(原, 改):
    可 = _可用數(原)
    新 = _數們(改)
    if any((x not in 可 for x in 新)):
        return (False, '新增數字')
    if any((x not in 新 and x not in _可用數(改) for x in _數們(原))):
        return (False, '丟數字')
    return (True, '')
_上次 = [0.0]

def 模型改寫(尺, 號, q, s):
    if 號.startswith('train-'):
        try:
            import 取題
            if 取題.是保留(號):
                return ([], '保留題不送')
        except Exception as e:
            return ([], f'是保留查不到：{type(e).__name__}')
    sys.path.insert(0, '__internal__/三方討論')
    import 隱私篩
    ok, 送, 因 = 隱私篩.check(q)
    if not ok:
        return ([], f'隱私篩擋下：{因}')
    等 = 3.5 + random.uniform(0, 1.5) - (time.time() - _上次[0])
    if 等 > 0:
        time.sleep(等)
    try:
        家, 回 = C._T()._叫模型(_改寫題.format(q=送, s=s))
    except Exception as e:
        return ([], f'模型叫不到：{e}')
    finally:
        _上次[0] = time.time()
    return (_拆回(回), 家)

def _拆回(回):
    out = []
    for l in re.sub('<think>.*?</think>', '', 回 or '', flags=re.S).splitlines():
        m = re.match('\\s*(?:R\\s*[:：]|\\d+[.)]|-)\\s*(.+)', l)
        if m:
            x = m.group(1).strip().strip('"').strip()
            if x and x not in out:
                out.append(x)
    return out[:3]

def 提議檔():
    return 出夾 / f'差一句_提議_{日}.jsonl'

def 提議(前=None):
    sys.path.insert(0, str(團隊 / 'ZeroGPU'))
    import zerogpu
    差們 = 差一句們(讀全部())
    if 前:
        差們 = 差們[:int(前)]
    p = 提議檔()
    已 = {json.loads(l)['題號'] for l in open(p, encoding='utf-8') if l.strip()} if p.exists() else set()
    待 = []
    for 尺, 號, q, g, k, s in 差們:
        if 號 in 已:
            continue
        if 號.startswith('train-'):
            try:
                import 取題
                if 取題.是保留(號):
                    continue
            except Exception:
                continue
        待.append((尺, 號, s, _改寫題.format(q=q, s=s) + '\n/no_think'))
    print(f'② 提議 待送 {len(待)} 題（ZeroGPU）', flush=True)
    for i in range(0, len(待), 24):
        part = 待[i:i + 24]
        try:
            outs, skip = zerogpu.ask_batch([x[3] for x in part], max_new_tokens=400)
        except Exception as e:
            print('   ZeroGPU 停：', e, flush=True)
            break
        with open(p, 'a', encoding='utf-8') as f:
            for n, (尺, 號, s, _pr) in enumerate(part):
                if outs[n] is None:
                    continue
                f.write(json.dumps({'尺': 尺, '題號': 號, '卡住句': s, '改寫': _拆回(outs[n]), '家': 'zerogpu:Qwen3-8B', '略': skip.get(n)}, ensure_ascii=False) + '\n')
        print(f'   提議 {min(i + 24, len(待))}/{len(待)}（成功 {sum((1 for o in outs if o))}）', flush=True)

def 刷檔(用模型=True, 用拼=True):
    return 出夾 / f"差一句_{日}{('' if 用模型 and 用拼 else '_模型' if 用模型 else '_拼')}.jsonl"

def 刷列們():
    out = []
    for p in sorted(出夾.glob(f'差一句_{日}*.jsonl')):
        if p.stem.endswith(('_機制', '_摘要', '_抽象註')) or '_提議_' in p.name:
            continue
        out += [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
    return out

def 刷(前=None, 用模型=True, 用拼=True):
    提 = {}
    if 提議檔().exists():
        for l in open(提議檔(), encoding='utf-8'):
            if l.strip():
                d = json.loads(l)
                提[d['尺'], d['題號']] = d
    全 = 讀全部()
    差們 = 差一句們(全)
    if _參('--只尺'):
        差們 = [x for x in 差們 if x[0] in _參('--只尺').split(',')]
    if 前:
        差們 = 差們[:int(前)]
    p = 刷檔(用模型, 用拼)
    已 = {json.loads(l)['題號'] for l in open(p, encoding='utf-8') if l.strip()} if p.exists() else set()
    t0 = time.time()
    for n, (尺, 號, q, g, k, s) in enumerate(差們, 1):
        if 號 in 已:
            continue
        列 = {'尺': 尺, '題號': 號, '卡住句': s, '句序': k, '標': str(g), '拼': [], '模型': [], '試記': []}
        卡們 = [tuple(x) for x in 全[尺][0]['題'][號]['卡']]
        if 用拼:
            試記 = []
            cs = []
            try:
                cs = C.拼(號, q, g, 卡們, 試記) or C.拼de(號, q, g, 卡們, 試記) or C.拼fg(號, q, g, 卡們, 試記)
            except Exception as e:
                列['拼錯'] = f'{type(e).__name__}: {e}'[:200]
            列['拼'] = [{k2: v for k2, v in c.items() if k2 != '組件'} | ({'組件': c['組件']} if c.get('組件') else {}) for c in cs]
            列['試記'] = 試記
        if 用模型:
            if 提.get((尺, 號), {}).get('改寫'):
                alts, 家 = (提[尺, 號]['改寫'], 提[尺, 號]['家'])
            else:
                alts, 家 = 模型改寫(尺, 號, q, s)
            列['模型家'] = 家
            句們 = C.切句(q)
            for a in alts:
                守, 因 = 數守(s, a)
                if not 守:
                    列['模型'].append({'改寫': a, '結': '作廢', '因': 因})
                    continue
                q2 = C._換句(q, 句們, k, a) if k < len(句們) and 句們[k] == s else q.replace(s, a, 1)
                r = C.解(q2)
                結 = '對' if C.答對(r, g) else '錯' if r.get('欄') == '主' else '拒'
                列['模型'].append({'改寫': a, '結': 結, '答': None if r.get('答') is None else str(r['答']), '拒因': str(r.get('拒因') or '')[:80]})
        with open(p, 'a', encoding='utf-8') as f:
            f.write(json.dumps(列, ensure_ascii=False, default=str) + '\n')
        對拼 = '拼✓' if 列['拼'] else ''
        對模 = '模✓' if any((x['結'] == '對' for x in 列['模型'])) else ''
        print(f'   ② {n}/{len(差們)} {尺} {號} {對拼}{對模}（{time.time() - t0:.0f} 秒）', flush=True)
_NP詞性 = {'DET', 'NUM', 'ADJ', 'NOUN', 'PROPN', 'PRON'}

def _片語們(tok):
    out, i = ([], 0)
    while i < len(tok):
        if tok[i][2] in _NP詞性 or tok[i][0] == '$':
            j = i
            while j < len(tok) and (tok[j][2] in _NP詞性 or tok[j][0] == '$' or tok[j][3] == 'POS'):
                j += 1
            out.append((i, j))
            i = j
        else:
            i += 1
    return out

def _文(tok, i, j):
    return ''.join((t[0] + (' ' if t[6] and n < j - 1 else '') for n, t in enumerate(tok[i:j], i))).strip()

def _找詞(文, 片):
    return re.search('(?<![\\w$])' + re.escape(片) + '(?![\\w])', 文, re.I)
_字母 = [c for c in 'ABCDEFGHIJKLMNOPQRSTUVW']

def 抽象(原, 改):
    import 句型改寫 as JX
    原 = 原.strip()
    改 = 改.strip()
    tok = C.剖([原])[0]
    槽 = []
    for i, j in _片語們(tok):
        while i < j and (tok[i][2] == 'PRON' or tok[i][0].lower() in ('many', 'much', 'more', 'less', 'fewer')):
            i += 1
        if i >= j:
            continue
        片 = _文(tok, i, j)
        cand = [片]
        i2 = i
        while i2 < j - 1 and tok[i2][2] in ('DET', 'PRON') and (tok[i2][0] != '$'):
            i2 += 1
        if not _找詞(改, 片) and i2 > i and _找詞(改, _文(tok, i2, j)):
            cand = [_文(tok, i2, j)]
        elif not _找詞(改, 片):
            cand = [_文(tok, n, n + 1) if tok[n][0] != '$' else None for n in range(i, j) if tok[n][2] in ('NUM', 'PROPN') or tok[n][0] == '$']
            cand = [x for x in cand if x]
            合 = []
            for n in range(i, j - 1):
                if tok[n][0] == '$' and tok[n + 1][2] == 'NUM':
                    合.append('$' + tok[n + 1][0])
            cand = 合 + [x for x in cand if not any((x in y for y in 合))]
        for 片2 in cand:
            if not 片2 or not JX.是名詞片語(片2) or (not _找詞(改, 片2)):
                continue
            m = _找詞(原, 片2)
            if m and (not any((a < m.end() and m.start() < b for a, b, _ in 槽))):
                槽.append((m.start(), m.end(), 片2))
    if not 槽 or len(槽) > len(_字母):
        return None
    槽.sort()

    def 小(s):
        return re.sub('(?<![A-Za-z])([A-Z])(?![A-Za-z])', lambda m: m.group(1).lower(), s)
    左, 右, 前 = ('', 改, 0)
    名 = {}
    for n, (a, b, t) in enumerate(槽):
        L = _字母[n]
        名[L] = t
        左 += 小(原[前:a]) + L
        前 = b
    左 += 小(原[前:])
    佔 = []
    for L, t in sorted(名.items(), key=lambda kv: -len(kv[1])):
        m = None
        for mm in re.finditer('(?<![\\w$])' + re.escape(t) + '(?![\\w])', 右, re.I):
            if not any((a < mm.end() and mm.start() < b for a, b in 佔)):
                m = mm
                break
        if not m:
            return None
        右 = 右[:m.start()] + '\x00' + L + '\x00' + 右[m.end():]
        佔 = [(a, b) for a, b in 佔]
        佔 = [(mm.start(), mm.end()) for mm in re.finditer('\\x00[A-W]\\x00', 右)]
    右 = ''.join((x[1] if re.fullmatch('\\x00[A-W]\\x00', x) else 小(x) for x in re.split('(\\x00[A-W]\\x00)', 右)))
    左 = re.sub('\\s*[.!]\\s*$', '', 左)
    右 = re.sub('\\s*[.!]\\s*$', '', 右)
    if re.search('(?<![A-Za-z])[XYZ](?![A-Za-z])', 左 + ' ' + 右):
        return None
    槽位, 錯 = JX.編譯(左, 右)
    if 錯:
        return None
    return {'左句型': 左, '右句型': 右, '槽位': 槽位, '例': 名}
_句首詞 = {'each', 'every', 'the', 'there', 'then', 'they', 'he', 'she', 'it', 'his', 'her', 'their', 'after', 'later', 'now', 'in', 'on', 'at', 'a', 'an', 'this', 'that', 'these', 'those', 'so', 'also', 'we', 'i', 'how', 'what', 'all', 'both'}

def 洩漏(規, q, 原句):
    import 句型改寫 as JX
    左字 = {w.lower() for w in re.findall('[A-Za-z]+', 規['左句型']) if not (len(w) == 1 and w.isupper())}
    別處 = q.replace(原句, ' ')
    out = []
    for s in re.split('(?<=[.?!])\\s+|\\.\\s', 規['右句型']):
        ws = re.findall('[A-Za-z]+', s)
        for n, w in enumerate(ws):
            if len(w) == 1 and w.isupper():
                continue
            lw = w.lower()
            if lw in 左字 or lw in JX.功能字:
                continue
            if w[0].isupper() and n > 0:
                out.append(w)
            elif w[0].isupper() and lw not in _句首詞:
                out.append(w)
            elif not C._T()._已會詞(lw) and any((re.search(f'(?i)\\b{re.escape(x)}\\b', 別處) for x in {lw, lw + 's', lw.rstrip('s')} if len(x) > 2)):
                out.append(w)
    return out

def 泛化(規, 原句):
    import 句型改寫 as JX
    tok = C.剖([原句])[0]
    動 = [t[0] for t in tok if t[2] == 'VERB' and t[1] not in ('be', 'have', 'do')]
    for v in 動:
        pat = f'(?<![A-Za-z]){re.escape(v)}(?![A-Za-z])'
        if len(re.findall(pat, 規['左句型'])) == 1 and len(re.findall(pat, 規['右句型'])) == 1:
            左, 右 = (re.sub(pat, 'X', 規['左句型']), re.sub(pat, 'X', 規['右句型']))
            槽, 錯 = JX.編譯(左, 右)
            if not 錯:
                return {'左句型': 左, '右句型': 右, '槽位': 槽, '例': 規.get('例')}
    return None

def 家族(key):
    return re.sub('(?:-換\\d+)?(?:#\\d+)?$', '', key)

def 套規則(q, 規則):
    import 句型改寫 as JX
    return JX.改寫迴圈(q, [規則], 輪=3, 解壓=True)[0]

def _機制id(左, 右):
    return '差一句-' + hashlib.md5(f'{左}=>{右}'.encode()).hexdigest()[:8]

def 機制(學=True):
    全 = 讀全部()
    刷列 = 刷列們()
    文 = {(尺, 號): qg for 尺, (d, 文們) in 全.items() for 號, qg in 文們.items()}
    基 = {(尺, 號): v for 尺, (d, _w) in 全.items() for 號, v in d['題'].items()}
    機們 = {}
    for 列 in 刷列:
        q, g = 文[列['尺'], 列['題號']]
        for x in 列['模型']:
            if x['結'] != '對':
                continue
            規 = 抽象(列['卡住句'], x['改寫'])
            if not 規:
                列.setdefault('抽象失敗', []).append(x['改寫'])
                continue
            漏 = 洩漏(規, q, 列['卡住句'])
            if 漏:
                列.setdefault('抽象洩漏', []).append({'模板': f"{規['左句型']} => {規['右句型']}", '洩漏字': 漏})
                continue
            成 = False
            for 規2, 型 in ((規, 'm'), (泛化(規, 列['卡住句']), 'm泛')):
                if not 規2:
                    continue
                mid = _機制id(規2['左句型'], 規2['右句型'])
                q2 = 套規則(q, {'id': mid, **規2})
                r = C.解(q2) if q2 != q else {'欄': '拒'}
                if not C.答對(r, g):
                    列.setdefault('抽象不準', []).append({'模板': f"{規2['左句型']} => {規2['右句型']}", '改後': q2 != q, '答': r.get('答')})
                    continue
                m = 機們.setdefault(mid, {'id': mid, '拼法': 型, '左句型': 規2['左句型'], '右句型': 規2['右句型'], '槽位': 規2['槽位'], '來源題': [], '例': {'原句': 列['卡住句'], '改寫': x['改寫'], '題': 列['題號'], '尺': 列['尺']}})
                m['來源題'].append(f"{列['尺']}:{列['題號']}")
                成 = True
            if 成:
                break
    for 列 in 刷列:
        for c in 列['拼']:
            鍵 = f"{c['拼法']}|{c.get('觸發詞')}|{c.get('句型')}|{c.get('右')}"
            mid = '差一句拼-' + hashlib.md5(鍵.encode()).hexdigest()[:8]
            m = 機們.setdefault(mid, {'id': mid, '拼法': c['拼法'], '候選': dict(c, id=mid), '左句型': c.get('左說') or c.get('觸發詞'), '右句型': c.get('右'), '來源題': [], '例': {'原句': 列['卡住句'], '改寫': c.get('說明'), '題': 列['題號'], '尺': 列['尺']}})
            m['來源題'].append(f"{列['尺']}:{列['題號']}")
    print(f"③ 機制（去重後）{len(機們)}：m {sum((1 for m in 機們.values() if m['拼法'].startswith('m')))}、拼 {sum((1 for m in 機們.values() if not m['拼法'].startswith('m')))}", flush=True)
    for m in 機們.values():
        救, 錯, 對變, 觸 = ([], [], [], 0)
        for (尺, 號), (q, g) in 文.items():
            v = 基.get((尺, 號))
            if not v or g is None:
                continue
            if m['拼法'].startswith('m'):
                q2 = 套規則(q, m)
                if q2 == q:
                    continue
                觸 += 1
                r = C.解(q2)
            else:
                if v['欄'] != '拒':
                    continue
                詞 = (m['候選'].get('組件') or [m['候選']])[0].get('觸發詞') or ''
                if m['候選']['拼法'].split('+')[0] in ('a', 'b', 'b寬') and 詞 and (詞.lower() not in q.lower()):
                    continue
                x = C.觸發(m['候選'], q)
                if x is None:
                    continue
                觸 += 1
                r = C.解(x[0], 解壓=x[1])
            對 = C.答對(r, g)
            新答 = None if r.get('答') is None else str(r['答'])
            if v.get('對'):
                if not 對:
                    對變.append(f'{尺}:{號}')
                    錯.append(f'{尺}:{號}')
            elif 對:
                救.append(f'{尺}:{號}')
            elif r.get('欄') == '主' and (v['欄'] == '拒' or 新答 != v.get('答')):
                錯.append(f'{尺}:{號}')
        m.update(觸發=觸, 救=救, 錯=錯, 對變=對變)
        卡們 = []
        T = C._T()
        for key in 救[:4]:
            尺, 號 = key.split(':', 1)
            q, g = 文[尺, 號]
            x, 因 = T.拆巧合換數字(q, g)
            if not x:
                continue
            if m['拼法'].startswith('m'):
                q2 = 套規則(x[0], m)
                r = C.解(q2)
            else:
                r = C.套解(x[0], [m['候選']])
            卡們.append({'題': x[0], '期望': x[1], '得': None if r.get('答') is None else str(r['答']), '過': C.答對(r, x[1]), '來源': key})
        m['換數字卡'] = 卡們
        m['救家族'] = sorted({家族(k) for k in 救})
        m['門'] = {'換數字卡': bool(卡們) and all((c['過'] for c in 卡們)), '範圍外0變': not 對變, '淨效益': len(錯) * 10 <= len(救), '救≥2': len(m['救家族']) >= 2}
        m['收'] = all(m['門'].values())
        print(f"   {m['id']} [{m['拼法']}] 觸發 {觸} 救 {len(救)} 錯 {len(錯)} 對變 {len(對變)} 卡 {sum((c['過'] for c in 卡們))}/{len(卡們)} → {('收' if m['收'] else '不收')}｜{m['左句型']} => {m['右句型']}", flush=True)
    if 學:
        T = C._T()
        for m in 機們.values():
            if not m['收']:
                continue
            尺, 號 = m['救'][0].split(':', 1)
            q, g = 文[尺, 號]
            try:
                if m['拼法'].startswith('m'):
                    行 = T.學(q, str(g), {'層': '句型', '左': m['左句型'], '右': m['右句型']}, 排程=False, 來源='差一句')
                elif m['拼法'] in ('a', 'b', 'b寬'):
                    c = m['候選']
                    右 = c['右']
                    if c['左說'].endswith('ed'):
                        import 句型改寫 as JX
                        原 = re.sub('(?<=[a-z])e?d$', '', 右) if 右.endswith('ed') and (not JX.原形(右)) else JX.原形(右) or 右
                        右 = JX.過去(原)
                    行 = T.學(q, str(g), {'層': '詞', '左': c['左說'], '右': 右}, 排程=False, 來源='差一句', 依據=c.get('依據'))
                elif m['拼法'] == 'e' and (m['候選'].get('條目') or {}).get('左句型'):
                    條 = m['候選']['條目']
                    行 = T.學(q, str(g), {'層': '句型', '左': 條['左句型'], '右': 條['右句型']}, 排程=False, 來源='差一句')
                else:
                    行 = ['（拼法 %s 是條目／整題改寫，不走詞層學；記在機制表）' % m['拼法']]
            except Exception as e:
                行 = [f'學() 例外 {type(e).__name__}: {e}']
            m['學'] = [str(x)[:300] for x in 行]
            print('   學：', m['id'], ' / '.join(m['學'])[:300], flush=True)
    (出夾 / f'差一句_{日}_機制.jsonl').write_text(''.join((json.dumps(m, ensure_ascii=False, default=str) + '\n' for m in 機們.values())), encoding='utf-8')
    (出夾 / f'差一句_{日}_抽象註.json').write_text(json.dumps([{k: x[k] for k in ('尺', '題號', '卡住句', '抽象失敗', '抽象不準', '抽象洩漏') if k in x} for x in 刷列 if x.get('抽象失敗') or x.get('抽象不準') or x.get('抽象洩漏')], ensure_ascii=False, indent=0, default=str), encoding='utf-8')
    差們 = 差一句們(全)
    收們 = [m for m in 機們.values() if m['收']]
    差鍵 = {f'{尺}:{號}' for 尺, 號, *_ in 差們}
    救差 = {k for m in 收們 for k in m['救'] if k in 差鍵}
    各尺 = collections.Counter((尺 for 尺, *_ in 差們))
    門剩 = {'候選': len(機們), '過換數字卡': sum((1 for m in 機們.values() if m['門']['換數字卡'])), '再過範圍外0變': sum((1 for m in 機們.values() if m['門']['換數字卡'] and m['門']['範圍外0變'])), '再過淨效益': sum((1 for m in 機們.values() if m['門']['換數字卡'] and m['門']['範圍外0變'] and m['門']['淨效益'])), '再過救≥2（收）': len(收們)}
    摘 = {'日期': 日, '版': C.版(), '口徑': 口徑(), '子句解壓': C.基線解壓[0], '各尺差一句': dict(各尺), '差一句': len(差們), '刷過': len(刷列), '拼救原題': sum((1 for x in 刷列 if x['拼'])), '模型救原題': sum((1 for x in 刷列 if any((y['結'] == '對' for y in x['模型'])))), '模型作廢': sum((1 for x in 刷列 for y in x['模型'] if y['結'] == '作廢')), '門': 門剩, '收下機制救題': len({k for m in 收們 for k in m['救']}), '其中差一句': len(救差), '自學率': round(len(救差) / max(1, len(差們)), 4)}
    (出夾 / f'差一句_{日}_摘要.json').write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    自學率記(摘, 收們)
    print(json.dumps(摘, ensure_ascii=False), flush=True)
    return 摘

def 自學率記(摘, 收們):
    p = 出夾 / '自學率.jsonl'
    舊 = [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()] if p.exists() else []
    鑰 = (日, '差一句:五尺')
    前列 = next((x for x in 舊 if (x.get('日期'), x.get('題集')) == 鑰), {})
    列 = {'日期': 日, '版': 摘['版'], '題集': '差一句:五尺', '差一句題': 摘['差一句'], '各尺': 摘['各尺差一句'], '提出': 摘['門']['候選'], '自提自驗可上線': len(收們), '救題': 摘['收下機制救題'], '差一句刷出機制': 摘['其中差一句'], '自學率': 摘['自學率'], '裁定開': 前列.get('裁定開', 0), '程式版': '差一句v1'}
    舊 = [x for x in 舊 if (x.get('日期'), x.get('題集')) != 鑰] + [列]
    p.write_text(''.join((json.dumps(x, ensure_ascii=False) + '\n' for x in 舊)), encoding='utf-8')

def 報():
    全 = 讀全部()
    差們 = 差一句們(全)
    print('各尺差一句：', dict(collections.Counter((x[0] for x in 差們))), '共', len(差們))
    for k, v in list(群表(差們).items())[:25]:
        print(f'{len(v):4d}  {k}  例 {v[0][0]}:{v[0][1]}「{v[0][2][:90]}」')
    p = 出夾 / f'差一句_{日}_機制.jsonl'
    if p.exists():
        print('\n| 機制 | 拼法 | 模板 | 救 | 錯 | 門 | 例句 |')
        for l in open(p, encoding='utf-8'):
            m = json.loads(l)
            print(f"| {m['id']} | {m['拼法']} | {m['左句型']} => {m['右句型']} | {len(m['救'])} | {len(m['錯'])} | {m['門']} | {m['例']['原句'][:70]} |")

def main():
    _解壓預設()
    C.拼de開[0] = True
    C.寬試[0] = True
    if _參('--快'):
        C.每層試上限, C.鏈深, C.每題試上限de = (4, 2, 2)
    a = sys.argv[1] if len(sys.argv) > 1 else '報'
    if a in ('找', '刷', '機制'):
        sys.path.insert(0, str(團隊))
        import 排程守門
        排程守門.守門(身分, f'差一句 {a}', mb=900, 分=60 if a == '找' else 30, 直跑MB=1300)
    if a == '找':
        找((_參('--尺') or 全尺).split(','), 前=_參('--前'))
    elif a == '提議':
        提議(前=_參('--前'))
    elif a == '刷':
        刷(前=_參('--前'), 用模型='--不模型' not in sys.argv, 用拼='--不拼' not in sys.argv)
    elif a == '機制':
        機制(學='--不學' not in sys.argv)
    else:
        報()
if __name__ == '__main__':
    main()
