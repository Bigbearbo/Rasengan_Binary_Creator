# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
from collections import Counter, OrderedDict
import json
from pathlib import Path
import re
import subprocess
import sys
import types
HERE = Path(__file__).resolve().parent
REPO = Path('__internal__/Agent共用')
BRAIN_REL = '專案/手搓算術/語法模組/資訊句/程式腦.py'
DSDIR = Path('__internal__/視窗AI(APP)用\\視窗DeepSeek試讀')
APP = Path('__internal__/視窗AI(APP)用')
V5_FORMAL = HERE / '探索模式全量_正式_W70全量_v5_B10語意守門_20261126.json'
WHO = 'Claude子代理（缺口推薦v2）'
DATE = '20261126'
R = None
B = None
X = None

def load_brain(rev='HEAD'):
    global R, B, X
    real = HERE / '程式腦.py'
    if rev == '工作區':
        src = real.read_text(encoding='utf-8')
    else:
        src = subprocess.run(['git', '-C', str(REPO), 'show', f'{rev}:{BRAIN_REL}'], capture_output=True, check=True).stdout.decode('utf-8')
    sys.path.insert(0, str(HERE))
    mod = types.ModuleType('程式腦')
    mod.__file__ = str(real)
    sys.modules['程式腦'] = mod
    exec(compile(src, str(real), 'exec'), mod.__dict__)
    B = mod
    import 讀題_LLM as _R
    import 探索模式 as _X
    R, X = (_R, _X)
    R.use_prompt('v5')
    B.engine_value('1')
    return src

def brain_id(rev):
    if rev == '工作區':
        return '工作區'
    return subprocess.run(['git', '-C', str(REPO), 'rev-parse', '--short=8', rev], capture_output=True, check=True).stdout.decode().strip()

def questions():
    qs = {}
    for x in R.UNSOLVED.read_text(encoding='utf-8').split('\n'):
        if x.strip():
            r = json.loads(x)
            qs[r['id']] = r['question']
    return qs

def ds_packs():
    dirs = [DSDIR] + [DSDIR / f'第{k}包' for k in range(2, 16)]
    for d in dirs:
        if not (d / '題號.json').exists():
            continue
        ids = json.loads((d / '題號.json').read_text(encoding='utf-8'))
        reply = '\n'.join((f.read_text(encoding='utf-8') for f in sorted(d.glob('3*回覆*.txt'))))
        parts = re.split('(?:^|\\n)[#=\\s]*題\\s*(\\d+)[^\\n]*', reply)
        blocks = {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}
        for k, pid in enumerate(ids, 1):
            yield ('第1包' if d == DSDIR else d.name, k, pid, blocks.get(k, ''))

def ds_deformula():
    import ast
    src = (DSDIR / '去算式檢查.py').read_text(encoding='utf-8')
    tree = ast.parse(src)
    for n in tree.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', None) == 'ASK':
            return ast.literal_eval(n.value)
    return {}
OPS = ('add(', 'sub(', 'mul(', 'div(', 'convert(')

def deformula(txt, ask):
    out = []
    for x in txt.splitlines():
        m = re.match('^(\\s*#\\d+\\s*:\\s*)ask\\(', x)
        if m and any((o in x.split('ask(', 1)[1] for o in OPS)):
            out.append(m.group(1) + ask)
        else:
            out.append(x)
    return '\n'.join(out)
ORIG_ASK = {}

def sources(which=('v5', 'ds')):
    qs = questions()
    if 'v5' in which:
        T = json.loads(V5_FORMAL.read_text(encoding='utf-8'))['題']
        for t in T:
            pid = t['id']
            if pid in R.V5_EXAMPLE_IDS or pid not in qs:
                continue
            reads = []
            for v in ('A', 'B'):
                hit = R.cache_get(f'{pid}|{v}|{R.PROMPT_HASH[v]}')
                if hit and (not hit.get('err')):
                    reads.append((v, hit['reply']))
            if reads and reads[0][0] == 'A':
                yield ('v5', pid, R.sentences(qs[pid]), reads)
    if 'ds' in which:
        ask = ds_deformula()
        for pk, k, pid, txt in ds_packs():
            if not txt.strip() or pid not in qs:
                continue
            orig = [re.sub('^\\s*#\\d+\\s*:\\s*', '', x) for x in txt.splitlines() if re.match('^\\s*#\\d+\\s*:\\s*ask\\(', x)]
            if pid in ask:
                txt = deformula(txt, ask[pid])
            ORIG_ASK[pid] = orig
            yield ('視窗DeepSeek', pid, R.sentences(qs[pid]), [(f'{pk}#{k}' + ('（去算式）' if pid in ask else ''), txt)])

def _自動放積木(sents, reply):
    try:
        if not getattr(B, '_RULE_FORCE', {}).get('自動放積木', 1):
            return reply
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        if not int(團隊參數.get('自動放積木_套用', 1)):
            return reply
        if str(HERE / '自動放積木') not in sys.path:
            sys.path.insert(0, str(HERE / '自動放積木'))
        import 自動放積木
        return 自動放積木.套用(sents, reply)
    except Exception:
        return reply

def run_read(sents, reply, semantic=True):
    reply = _自動放積木(sents, reply)
    objs, rows = R.build(sents, reply)
    try:
        r = B.solve(objs)
    except Exception as e:
        r = {'status': 'refused', 'value': None, 'prefix': None, '拒答原因': f'例外：{type(e).__name__}: {e}', '拒答類': '資料不足', '缺口': []}
    r = dict(r)
    if r['status'] == 'ok':
        miss = R.unused_literals(sents, objs, r['prefix'])
        if miss:
            r.update(status='refused', value=None, 拒答原因=f"有字面數沒用到：{', '.join(map(str, miss[:3]))}", 拒答類='答案守門')
        elif R.ABLATE and R.unused_fact(objs, r['value']):
            r.update(status='refused', value=None, 拒答原因=f"有資訊句沒用到：{R.unused_fact(objs, r['value'])}", 拒答類='答案守門')
        elif B.Fraction(r['value']).denominator != 1:
            r.update(status='refused', value=None, 拒答原因=f"非整數答案：{r['value']}", 拒答類='答案守門')
        elif semantic:
            g = X.語意守門(sents, objs)
            if g:
                r.update(status='refused', value=None, 拒答原因=g[0], 拒答類='答案守門')
    lines = R.解析.render(objs, '英')
    return {'status': r['status'], 'value': str(r['value']) if r.get('value') is not None else None, '拒答原因': r.get('拒答原因'), '拒答類': r.get('拒答類'), '缺口': r.get('缺口') or [], '未讀': [{'句號': o.get('句號'), '原文': (o.get('參數') or [None])[0], '理由': (o.get('參數') or [None, None])[1]} for o in objs if o.get('概念') == '未讀'], '資訊句': lines}

def run_problem(src, pid, sents, reads):
    out = []
    for v, reply in reads:
        x = run_read(sents, reply)
        x['讀'] = v
        out.append(x)
        if x['status'] != 'ok':
            return ({'status': 'refused', 'value': None}, x, out)
    if len(out) == 1:
        if src == 'v5':
            return ({'status': 'refused', 'value': None, '原因': 'B 未快取'}, None, out)
        return ({'status': 'ok', 'value': out[0]['value']}, None, out)
    if B.Fraction(out[0]['value']) == B.Fraction(out[1]['value']):
        return ({'status': 'ok', 'value': out[0]['value']}, None, out)
    return ({'status': 'refused', 'value': None, '原因': '兩次讀題答值不一致'}, None, out)

def _w(t, n=40):
    t = re.sub('\\$?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?', 'N', str(t or ''))
    t = re.sub('[\\"\'“”`]', '', t)
    t = re.sub('#N', '', t)
    return re.sub('\\s+', ' ', t).strip()[:n]
GUARD_HEADS = ('數字無出處', '角色無出處', '引用的角色無出處', '數字與單位不符', '純字面運算', '格式', 'skip 但句中有數', 'LLM 漏寫', '時間邊界', '速率分母', 'times more', '分數截斷', '列舉無出處', '面積邊無出處')
CTX = {'sents': []}
NUMS = re.compile('\\d[\\d,]*(?:\\.\\d+)?')
LLM_UNREAD_KW = [('averag', '平均'), ('ratio', '比例'), ('age', '年齡'), ('percent|tax|interest|discount', '百分比／稅／折扣'), ("clock|time zone|o'clock|a\\.m|p\\.m", '時刻'), ('half of|combined|sum of|twice the', '式子組合'), ('algebra|equation|unknown', '聯立／反求'), ('no quantity|no amount|pure|context|no number', '無量（敘事句）'), ('sequence|then|after', '事件序列'), ('each|per', '每單位關係'), ('differ|more than|less than|fewer', '比較')]

def _frac(x):
    from fractions import Fraction
    try:
        return Fraction(str(x).replace(',', ''))
    except Exception:
        return None

def _num_sig(reason, src):
    bad = [_frac(x) for x in re.findall('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', str(reason).split('數字無出處', 1)[-1])]
    bad = [x for x in bad if x is not None]
    here = {_frac(x) for x in NUMS.findall(src or '')} - {None}
    allp = {_frac(x) for s in CTX['sents'] for x in NUMS.findall(s)} - {None}
    if not bad:
        return ('讀題', '讀題:數字無出處:其他')
    b = bad[0]
    if ':' in (src or '') and re.search('\\d+\\s*:\\s*\\d+', src) and (b.denominator != 1):
        return ('讀題', '讀題:數字無出處:比例 a:b 寫成分數')
    if b.denominator != 1 and (b.numerator in here or b.denominator in here):
        return ('讀題', '讀題:數字無出處:分數／百分換寫')
    if b in allp:
        return ('讀題', '讀題:數字無出處:引用別句的數（跨句）')
    pool = list(here | allp)
    for i, p in enumerate(pool):
        for q in pool[i:]:
            if b in (p + q, p * q, abs(p - q)) or (q and b == p / q) or (p and b == q / p):
                return ('組合層', '讀題:數字無出處:LLM 先算好（該交組合層）')
    if re.search('\\b(twice|double|triple|dozen|half|third|quarter|couple|pair|both|week|year|hour|minute)', src or '', re.I):
        return ('讀題', '讀題:數字無出處:隱含數（詞→數）')
    return ('讀題', '讀題:數字無出處:其他')

def _unread_sig(reason, src=''):
    r = str(reason or '')
    r = re.sub('^(未讀|句型未支援|出處守門)[：:]\\s*', '', r)
    if '數字無出處' in r:
        return _num_sig(r, src)
    if r.startswith('格式'):
        m = re.search('格式[：:]\\s*(.*)', r)
        return ('讀題', '讀題:格式:' + _w(re.split('[（(：:]', m.group(1) if m else '')[0], 24))
    if r.startswith('資料不足'):
        return ('讀題', '讀題:LLM 卡上寫 ?／—（缺值）')
    if not re.search('[一-鿿]', r[:6]):
        low = r.lower()
        for pat, name in LLM_UNREAD_KW:
            if re.search(pat, low):
                return ('讀題', '讀題:LLM 寫 unread:' + name)
        return ('讀題', '讀題:LLM 寫 unread:其他')
    for h in GUARD_HEADS:
        if r.startswith(h):
            return ('讀題', '守門:' + h)
    if 'no ask target' in r or '命令' in r:
        return ('讀題', '讀題:問句無目標')
    return ('讀題', '讀題:未讀:' + _w(re.split('[（(：:]', r)[0], 24))
DATA_RULES = [('缺 .+?@\\d+ 的值', '資料不足:量沒有值（沒有句子接到）'), ('句#?\\d* ?的量是 ？', '資料不足:卡上量寫成 ?（題面沒給）'), ('指代找不到（(\\S+)', '資料不足:指代找不到:{0}'), ('指代不唯一（(\\S+)', '資料不足:指代不唯一:{0}'), ('指代詞不認得', '資料不足:指代詞不認得'), ('所求不明', '資料不足:所求不明'), ('所求加總找不到量', '缺組合:所求加總找不到量（類別加總）'), ('營收缺(\\S+?)（', '資料不足:營收缺{0}'), ('子集比例缺群', '資料不足:子集比例缺群'), ('均分所求只用在問題', '資料不足:均分所求只用在問題'), ('預設值只收', '知識庫:預設值（知識庫沒有）'), ('換算速率方向不明', '資料不足:換算速率方向不明'), ('沒有問題句', '讀題:沒有問題句（問句未讀）'), ('缺值（？）', '資料不足:卡上量寫成 ?（題面沒給）'), ('缺值（—）', '資料不足:卡上主體寫成 —'), ('解題器（(\\w+)', '資料不足:解題器 {0}')]

def _data_sig(w):
    for pat, out in DATA_RULES:
        m = re.search(pat, w)
        if m:
            sig = out.format(*m.groups())
            layer = '知識庫' if sig.startswith('知識庫') else '讀題' if sig.startswith('讀題') else '組合層'
            return (layer, sig)
    return ('組合層', '資料不足:' + _w(re.split('[（(：:]', re.sub('^資料不足[：:]?\\s*', '', w))[0], 24))

def _line_concept(lines, n):
    for ln in lines or []:
        if n and ln.endswith(f'#{n}') and (not ln.startswith('unread(')):
            m = re.match('([a-z]+)\\(', ln)
            if m:
                return m.group(1)
    return '?'

def _shape(e):
    s = re.sub('\\b(have|quantity|cost|price|rate|each|total|count|ref|duration|revenue|share|times|differ)\\((?:[^()]|\\([^()]*\\))*\\)', 'Q', e)
    s = re.sub('(?<![\\w.])-?\\d+(?:\\.\\d+)?(?:/\\d+)?', 'N', s)
    s = re.sub('\\s+', '', s)
    return s[:40]

def _tree(s):
    pos = 0

    def node():
        nonlocal pos
        m = re.match('[A-Za-z]+', s[pos:])
        if not m:
            pos += 1
            return 'Q'
        tok = m.group(0)
        pos += len(tok)
        if pos < len(s) and s[pos] == '(':
            pos += 1
            kids = []
            while pos < len(s) and s[pos] != ')':
                kids.append(node())
                if pos < len(s) and s[pos] == ',':
                    pos += 1
            pos += 1
            return (tok, kids)
        return tok
    try:
        return node()
    except Exception:
        return 'Q'

def _shape_name(sh):
    t = _tree(sh)
    if not isinstance(t, tuple):
        return '其他'
    op, k = t
    leaf = lambda x: not isinstance(x, tuple)
    if op == 'convert':
        return '單位換算'
    if op == 'add':
        if all((leaf(x) for x in k)):
            return '加總（Σ）'
        if all((isinstance(x, tuple) and x[0] == 'mul' for x in k)):
            return 'Σ（量×單價）'
        return '加總（含子式）'
    if op == 'sub':
        if len(k) == 2 and leaf(k[0]) and isinstance(k[1], tuple) and (k[1][0] == 'add'):
            return '其餘＝整體−Σ部分'
        if all((leaf(x) for x in k)):
            return '整體−部分／差'
        return '差（含子式）'
    if op == 'div':
        if isinstance(k[0], tuple) and k[0][0] == 'sub':
            return '（整體−部分）÷份／還差÷速率'
        if isinstance(k[0], tuple) and k[0][0] == 'add':
            return 'Σ÷個數（平均／百分比）'
        if all((leaf(x) for x in k)):
            return '量÷量（每份／速率反求）'
        return '除（含子式）'
    if op == 'mul':
        if all((leaf(x) for x in k)):
            return '量×量（單價／倍數鏈）'
        if any((isinstance(x, tuple) and x[0] in ('add', 'sub') for x in k)):
            return '（Σ或差）×量'
        return '乘（含子式）'
    return '其他'

def _ask_sig(lines):
    for ln in lines or []:
        if ln.startswith('ask('):
            body = ln.split(' "')[0][4:-2] if ln.split(' "')[0].endswith(').') else ln.split(' "')[0][4:]
            if re.search('\\b(add|sub|mul|div|convert)\\(', body):
                sh = _shape(body)
                return ('組合層', f'缺組合:{_shape_name(sh)}')
    return None

def _struct_sig(what):
    w = str(what or '')
    m = re.search('概念未支援[：:]?\\s*([^\\s，,；;（(]+)', w)
    if m:
        return ('核心', '缺結構:概念未支援:' + m.group(1))
    m = re.search('式子概念未支援[：:]?\\s*([^\\s，,；;（(]+)', w)
    if m:
        return ('核心', '缺結構:式子概念未支援:' + m.group(1))
    for k in ('面積只收長方形兩邊', '清單不能當單值', '問題句不只一個', '條件句不只一個'):
        if k in w:
            return ('核心', '缺結構:' + k)
    if '沒有問題句' in w or ('問句' in w and '未讀' in w):
        return ('讀題', '讀題:問句未讀')
    if '解題器' in w or 'unsupported' in w:
        return ('組合層', '缺結構:解題器不支援:' + _w(re.sub('.*解題器[^：:]*[：:]?', '', w), 30))
    return ('核心', '缺結構:' + _w(re.sub('^缺結構[：:]?', '', w), 30))

def signatures(x, sents=()):
    CTX['sents'] = list(sents)
    S = OrderedDict()
    cls = x.get('拒答類')
    why = str(x.get('拒答原因') or '')
    gaps = x.get('缺口') or []
    lines = x.get('資訊句') or []
    unread_by_n = {u['句號']: u for u in x.get('未讀') or []}

    def add(layer, sig, g):
        S.setdefault(sig, (layer, g))
    if cls == '答案守門':
        head = re.split('[：:]', why)[0]
        if head.startswith('有字面數沒用到'):
            v = why.split('：', 1)[-1].split(',')[0].strip()
            c = next((re.match('([a-z]+)\\(', ln).group(1) for ln in lines if re.match('[a-z]+\\(', ln) and (not ln.startswith(('unread(', 'ask('))) and re.search(f'(?<![\\d.]){re.escape(v)}(?![\\d.])', ln.split(' "')[0])), '?')
            add('組合層', f'答案守門:有字面數沒用到（{c} 句的數沒進答案）', {'缺什麼': why})
        elif head.startswith('有資訊句沒用到'):
            m = re.search('：\\s*([a-z]+)\\(', why)
            add('組合層', f"答案守門:有資訊句沒用到（{(m.group(1) if m else '?')}）", {'缺什麼': why})
        elif head.startswith('非整數'):
            add('讀題', '答案守門:非整數答案', {'缺什麼': why})
        else:
            add('讀題', '答案守門:語意:' + _w(head, 20), {'缺什麼': why})
        return S
    ask = _ask_sig(lines) or _ask_sig(x.get('原ask') or [])
    for g in gaps:
        w = str(g.get('缺什麼') or '')
        n = g.get('句號')
        if w.startswith('缺知識'):
            m = re.match('缺知識[：:]\\s*(.+?)(?: 換算| 的語境| 是一組| 查不到|：|（|$)', w)
            kw = (m.group(1) if m else _w(w[4:], 20)).strip()
            if '的語境' in w:
                add('知識庫', f'缺知識:{_w(kw, 20)} 語境', g)
            elif '是一組' in w:
                add('知識庫', '缺知識:量詞組換算（pair／dozen…）', g)
            else:
                add('知識庫', f'缺知識:{_w(kw, 24)}', g)
        elif w.startswith('缺綁定'):
            c = _line_concept(lines, n)
            add('組合層', f'缺綁定:{c} 句沒接到所求' if re.search('沒接到所求|未連到所求|未連到', w) else '缺綁定:' + _w(re.split('[（(]', w[4:])[0], 24), g)
        elif w.startswith('條件矛盾'):
            add('讀題', '條件矛盾（多半是卡寫重／寫錯時點）', g)
        elif w.startswith('守門'):
            add('守門', '守門:' + _w(re.split('[（(：:]', w[3:].lstrip('：:'))[0], 24), g)
        elif w.startswith(('缺結構', '解題器不支援')):
            ly, sg = _struct_sig(w)
            if ask and sg.startswith('缺結構:解題器不支援'):
                ly, sg = ask
            add(ly, sg, g)
        elif w.startswith(('句型未支援', '出處守門', '讀不懂')) or n in unread_by_n:
            u = unread_by_n.get(n) or {}
            r0 = w if '數字無出處' in w or not u.get('理由') else u.get('理由')
            add(*_unread_sig(r0, u.get('原文') or g.get('原文')), g)
        elif w.startswith(('資料不足', '缺 ')):
            ly, sg = _data_sig(w)
            if ask and ly == '組合層':
                ly, sg = ask
            add(ly, sg, g)
        elif cls in ('資料不足', '缺綁定', None):
            ly, sg = _data_sig(w)
            if ask and ly == '組合層':
                ly, sg = ask
            add(ly, sg, g)
        else:
            add('核心', f'{cls}:' + _w(re.split('[（(：:]', w)[0], 24), g)
    if not S:
        head = _w(re.split('[：:（(]', why)[0], 24)
        if cls == '守門':
            add('守門', '守門:' + head, {'缺什麼': why})
        elif cls == '條件矛盾':
            add('讀題', '條件矛盾（多半是卡寫重／寫錯時點）', {'缺什麼': why})
        elif ask:
            add(*ask, {'缺什麼': why})
        else:
            ly, sg = _data_sig(why)
            add(ly, sg, {'缺什麼': why})
    return S

def snapshot(rev, which=('v5', 'ds'), limit=0):
    load_brain(rev)
    bid = brain_id(rev)
    P = OrderedDict()
    n = 0
    for src, pid, sents, reads in sources(which):
        n += 1
        if limit and n > limit:
            break
        final, bad, out = run_problem(src, pid, sents, reads)
        if bad is not None and src != 'v5':
            bad['原ask'] = ORIG_ASK.get(pid, [])
        key = f'{src}|{pid}'
        rec = {'來源': src, '題號': pid, 'final': final['status'], '值': final.get('value'), '讀': [{'讀': x['讀'], 'status': x['status'], '值': x['value']} for x in out]}
        if bad is not None:
            S = signatures(bad, sents)
            rec.update({'拒答類': bad.get('拒答類'), '拒答原因': (bad.get('拒答原因') or '')[:300], '讀法': bad['讀'], '簽名': [{'簽名': k, '層': v[0], '句號': v[1].get('句號'), '原文': (v[1].get('原文') or '')[:240], '缺什麼': (v[1].get('缺什麼') or '')[:240]} for k, v in S.items()], '資訊句': bad['資訊句'][:40]})
        elif final['status'] != 'ok':
            rec.update({'拒答類': '讀題', '拒答原因': final.get('原因'), '簽名': [{'簽名': '讀題:' + (final.get('原因') or '?'), '層': '讀題', '句號': None, '原文': '', '缺什麼': final.get('原因')}], '資訊句': out[0]['資訊句'][:40] if out else []})
        P[key] = rec
        if n % 500 == 0:
            print(f'…{n}', file=sys.stderr, flush=True)
    doc = {'作者': WHO, '程式腦': bid, '來源': list(which), '題數': len(P), '說明': '已存資訊句（v5 讀題 A/B 快取、視窗 DeepSeek 回覆；58 題去算式 ask）交此版程式腦重算；不含答案。', '題': P}
    tag = 'HEAD' if rev == 'HEAD' else bid
    p = HERE / f'缺口快照_{tag}.json'
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    c = Counter((r['final'] for r in P.values()))
    print(f'快照 {p.name}：程式腦 {bid}，{len(P)} 題，{dict(c)}')
    return p

def build_list(snap_path, top_md=20):
    D = json.loads(Path(snap_path).read_text(encoding='utf-8'))
    P = D['題']
    C = OrderedDict()
    for key, r in P.items():
        if r['final'] == 'ok' or not r.get('簽名'):
            continue
        sigs = r['簽名']
        only = len(sigs) == 1
        for s in sigs:
            e = C.setdefault(s['簽名'], {'簽名': s['簽名'], '層': s['層'], '題數': 0, '只差這一個': 0, '題': [], '例': []})
            e['題數'] += 1
            e['只差這一個'] += only
            e['題'].append({'鍵': key, '只差這一個': only})
            if len(e['例']) < 3 or (only and (not all((x['只差這一個'] for x in e['例'])))):
                ex = {'鍵': key, '題號': r['題號'], '來源': r['來源'], '讀法': r.get('讀法'), '只差這一個': only, '句號': s['句號'], '原句': s['原文'], '缺什麼': s['缺什麼'], '拒答原因': r.get('拒答原因'), '該句資訊句': [ln for ln in r.get('資訊句', []) if s['句號'] and ln.endswith(f"#{s['句號']}")][:3] or r.get('資訊句', [])[:3]}
                if len(e['例']) >= 3:
                    for i, x in enumerate(e['例']):
                        if not x['只差這一個']:
                            e['例'][i] = ex
                            break
                else:
                    e['例'].append(ex)
    rank = sorted(C.values(), key=lambda e: (-e['只差這一個'], -e['題數'], e['簽名']))
    for i, e in enumerate(rank, 1):
        e['名次'] = i
        e['可能救回'] = e['只差這一個']
    refused = sum((1 for r in P.values() if r['final'] != 'ok'))
    by_layer = Counter()
    for e in rank:
        by_layer[e['層']] += e['只差這一個']
    doc = {'作者': WHO, '日期': DATE, '快照': Path(snap_path).name, '程式腦': D['程式腦'], '題數': len(P), '拒答題': refused, '只差一個缺口的題': sum((1 for r in P.values() if r['final'] != 'ok' and len(r.get('簽名') or []) == 1)), '簽名數': len(rank), '依層_只差這一個題數': dict(by_layer), '排序說明': '可能救回＝只差這一個（該題所有缺口去重後只剩這一種：其他句都過）；同分看總題數。只看拒答本身排序，不看答案。', '類': rank}
    jp = HERE / '缺口清單_最新.json'
    jp.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    md = [f'# 缺口清單（最新）', '', f"寫：{WHO}，{DATE}。快照 `{Path(snap_path).name}`（程式腦 {D['程式腦']}）。{len(P)} 題裡拒答 {refused} 題，其中 {doc['只差一個缺口的題']} 題只差一個缺口。簽名 {len(rank)} 種。依層（只差這一個的題數）：" + '、'.join((f'{k} {v}' for k, v in by_layer.most_common())) + '。', '', '排序＝「補上這一類就可能救回的題數」＝只差這一個缺口的題數；重試：`python -B -X utf8 重試受影響題.py "<簽名>"`。', '', '| 名次 | 簽名 | 層 | 可能救回 | 總題數 |', '|---:|---|---|---:|---:|']
    for e in rank[:top_md]:
        md.append(f"| {e['名次']} | `{e['簽名']}` | {e['層']} | {e['只差這一個']} | {e['題數']} |")
    md.append('')
    for e in rank[:top_md]:
        md.append(f"## {e['名次']}. `{e['簽名']}`（{e['層']}；可能救回 {e['只差這一個']}／{e['題數']} 題）")
        for x in e['例'][:3]:
            md.append(f"- {x['題號']}（{x['來源']} {x['讀法']}{('，只差這一個' if x['只差這一個'] else '')}）句#{x['句號']}：「{(x['原句'] or '')[:160]}」")
            md.append(f"  - 資訊句：`{' ／ '.join(x['該句資訊句'])[:220]}`")
            md.append(f"  - 拒答：{(x['缺什麼'] or x['拒答原因'] or '')[:200]}")
        md.append('')
    (HERE / '缺口清單_最新.md').write_text('\n'.join(md), encoding='utf-8')
    print(f"清單 {jp.name}：拒答 {refused}，簽名 {len(rank)}，只差一個 {doc['只差一個缺口的題']}")
    for e in rank[:12]:
        print(f"  {e['名次']:>2} {e['層']:<4} 救{e['只差這一個']:>4} 總{e['題數']:>4} {e['簽名']}")
    return (jp, rank)
NUM_PAIR = re.compile('(\\$)?(\\d[\\d,]*(?:\\.\\d+)?)(\\s*%| percent)?(?:[\\s-]+(?:of\\s+)?([A-Za-z]+))?')

def _facts(src, lines):
    out = {}
    for k, m in enumerate(NUM_PAIR.finditer(src or ''), 1):
        val = m.group(2).replace(',', '')
        unit = 'dollar' if m.group(1) else 'percent' if m.group(3) else (m.group(4) or '').lower() or None
        role = None
        for ln in lines:
            mm = re.match('\\s*([a-z]+)\\((.*)\\)\\.', ln.split(' "')[0])
            if mm and re.search(f'(?<![\\d.]){re.escape(val)}(?![\\d.])', mm.group(2)):
                role = f'{mm.group(1)}.arg'
                break
        out[f'n{k}'] = {'source': src, 'token': m.group(0).strip(), 'value': val, 'role': role or '待建造助手判定', 'unit': unit or '待判定'}
    return out

def contracts(rank, top=15):
    C = []
    pick = [e for e in rank if e['層'] == '組合層' and (not e['簽名'].startswith('答案守門'))][:top]
    for e in pick:
        cid = f'auto_gap_v2_{DATE}_{len(C) + 1:02d}'
        C.append({'id': cid, 'name': cid, '簽名': e['簽名'], '層': e['層'], '名次': e['名次'], '題數': e['題數'], '只差這一個': e['只差這一個'], 'adapter': 'source_bound_semantic_frame', 'strict_gap': None, 'meaning': f"自動候選（未人工檢查）：{e['簽名']}。只差這一個的題 {e['只差這一個']}、總 {e['題數']} 題。請建造助手判斷是真缺組合（程式腦該會串）還是讀題寫法可繞過；做成積木後用 重試受影響題.py 驗。", 'target': 'qty', 'params': {}, 'required_slots': [], 'constraints': {'source_bound': '每個數值槽都要是原文子字串（admission.bind：source in question、token in source）', 'role_required': True, 'scope': '同一題、同一時點；跨句引用要帶句號'}, 'ops': ['add', 'sub', 'mul', 'div'], 'max_nodes': 7, 'premises': ['數字出處、單位綁定、角色出處三道守門照舊（程式腦 B4／B10／B12）'], 'preserve_source_slots': ['原文', '句號', '位置'], 'admission_cases': [{'source': x['題號'], '來源': x['來源'], 'question_sentence': x['原句'], '句號': x['句號'], 'reader_lines': x['該句資訊句'], '缺什麼': x['缺什麼'], '只差這一個': x['只差這一個'], 'facts': _facts(x['原句'], x['該句資訊句'])} for x in e['例']], '重試': f'''python -B -X utf8 重試受影響題.py "{e['簽名']}"'''})
    doc = {'version': 2, '作者': f'{WHO}，{DATE}，#334 缺口推薦 v2（）', '說明': '缺口推薦 v2 自動產生：同簽名歸類、依「只差這一個缺口」的題數排序（名次＝建造順序建議）。格式沿用 v1（CONTRACTS_自動_缺組合_<日期>.json）＋簽名／名次／重試指令。params／required_slots 留空；不含標準答案。', '來源': 'v5 全量讀題快取（W70 未解開發題，GSM8K train）＋視窗 DeepSeek 15 包；test 與盲測不讀', 'contracts': C}
    p = APP / f'CONTRACTS_自動_缺組合v2_{DATE}.json'
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'contracts {p.name}：{len(C)} 條')
    return (p, len(C))

def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    a1 = sp.add_parser('快照')
    a1.add_argument('--腦', default='HEAD')
    a1.add_argument('--來源', default='v5,ds')
    a1.add_argument('--上限', type=int, default=0)
    a2 = sp.add_parser('清單')
    a2.add_argument('--快照', default=str(HERE / '缺口快照_HEAD.json'))
    a2.add_argument('--前', type=int, default=15)
    a = ap.parse_args()
    if a.cmd == '快照':
        snapshot(a.腦, tuple(a.來源.split(',')), a.上限)
    else:
        _, rank = build_list(a.快照)
        contracts(rank, a.前)
if __name__ == '__main__':
    main()
