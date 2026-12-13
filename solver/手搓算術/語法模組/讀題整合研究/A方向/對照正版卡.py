# -*- coding: utf-8 -*-
import collections, glob, json, re, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
for p in (MOD, MOD / '資訊句', MOD / '句法讀題', MOD / '讀題整合研究'):
    sys.path.insert(0, str(p))
import 解析 as J
from 分層 import 正版卡翻譯 as T
import 範圍守門 as 守門
卡夾 = MOD / '正版卡'
前 = int(sys.argv[sys.argv.index('--前') + 1]) if '--前' in sys.argv else None

def 官方():
    rows = (MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl').read_text(encoding='utf-8').splitlines()
    q, g = ({}, {})
    for i, l in enumerate(rows):
        if not l.strip():
            continue
        d = json.loads(l)
        q[f'train-{i}'] = d['question']
        m = re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
        g[f'train-{i}'] = m.group(1).replace(',', '') if m else None
    return (q, g)

def 卡們():
    R, 來, 句 = ({}, {}, {})
    for f in [卡夾 / '正版卡_共用.jsonl'] + sorted(map(Path, glob.glob(str(卡夾 / '批次*_寫手A.jsonl')))):
        if f.stem.startswith('批次2_'):
            continue
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                if x['題號'] not in R:
                    R[x['題號']] = x['卡']
                    來[x['題號']] = f.stem
    for f in glob.glob(str(卡夾 / '批次*_題目.jsonl')):
        if Path(f).stem.startswith('批次2_'):
            continue
        for l in Path(f).read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                句[x['題號']] = x.get('sentences') or []
    return (R, 來, 句)

def 卡判():
    p = MOD / '分層' / 'result_正版卡全部.json'
    d = json.loads(p.read_text(encoding='utf-8'))
    return {k: v['判'] for k, v in d['結果']['全功能']['逐題（不含批次2）'].items()}

def _nz(s):
    return re.sub('[^a-z0-9$%]+', ' ', str(s).lower()).strip()

def _句鍵(s):
    return re.sub('\\s+', ' ', _nz(s))
_數 = re.compile('^-?\\$?\\d[\\d,]*(\\.\\d+)?(/\\d+)?%?$')

def _值(x):
    s = str(x).strip().replace('$', '').replace(',', '')
    pct = s.endswith('%')
    s = s.rstrip('%')
    try:
        v = Fraction(s)
        return v / 100 if pct else v
    except Exception:
        return None

def _平(x, out):
    if isinstance(x, dict):
        if x.get('概念'):
            out['概'].append(x['概念'])
        for a in x.get('參數', []):
            _平(a, out)
    elif isinstance(x, (list, tuple)):
        for a in x:
            _平(a, out)
    else:
        v = _值(x) if _數.match(str(x).strip()) else None
        if v is not None:
            out['數'].append(v)
        elif str(x).strip() not in ('?', '？', '-', '—', ''):
            out['字'].append(_nz(x))

def 摘(obj):
    o = {'概': [], '數': [], '字': []}
    _平(obj, o)
    return {'概': obj.get('概念'), '內概': sorted(set(o['概'][1:])), '數': sorted(o['數']), '字': o['字']}

def 解(lines):
    out = []
    for o in J.parse(lines):
        if o.get('概念') != '未讀':
            out.append(o)
    return out

def 引句(line):
    m = re.search('"((?:[^"\\\\]|\\\\.)*)"\\s*(#\\s*\\d+)?\\s*$', line.strip())
    return m.group(1) if m else None

def 句號(line):
    m = re.search('#\\s*(\\d+)\\s*$', line.strip())
    return int(m.group(1)) if m else None

def 對句(line, 程句, 寫句):
    t = 引句(line)
    if not t:
        n = 句號(line)
        if n and 寫句 and (1 <= n <= len(寫句)):
            t = 寫句[n - 1]
    if not t:
        return None
    k = _句鍵(t)
    if not k:
        return None
    for i, s in enumerate(程句, 1):
        if _句鍵(s) == k:
            return i
    for i, s in enumerate(程句, 1):
        ks = _句鍵(s)
        if k in ks or (len(ks) > 12 and ks in k):
            return i
    frag = [w for w in re.split('\\s*…\\s*|\\.\\.\\.', t) if len(_句鍵(w)) > 8]
    for i, s in enumerate(程句, 1):
        if frag and all((_句鍵(w) in _句鍵(s) for w in frag)):
            return i
    return None

def 是常識(line):
    return bool(re.search('(#\\s*常識|\\.\\s*常識)\\s*$', line.strip()))

def 涵蓋(程式物, 卡物):
    pool = [摘(o) for o in 程式物]
    逐字 = True
    for c in (摘(o) for o in 卡物):
        hit = None
        for j, p in enumerate(pool):
            if p['數'] == c['數'] and (p['概'] == c['概'] or (not c['數'] and p['概'] == c['概'])):
                hit = j
                break
        if hit is None:
            return (False, False)
        if pool[hit]['字'] != c['字']:
            逐字 = False
        pool.pop(hit)
    return (True, 逐字)
_功能 = set('each per for of more less than times as many much half twice double triple thrice third quarter fourth\nevery total left rest remaining remain percent % and then to from in on at by with after before twice already still\nanother other others same all both only if how what is are was were has have had does did do will would can could\nthere their his her its they he she it them some every each whole rest one two three four five ten hundred dozen\npair week weeks day days hour hours minute minutes month months year years mile miles cost costs price each\n'.split())
_不規則 = {'bought': 'buy', 'sold': 'sell', 'gave': 'give', 'spent': 'spend', 'paid': 'pay', 'ate': 'eat', 'made': 'make', 'took': 'take', 'got': 'get', 'had': 'have', 'has': 'have', 'ran': 'run', 'drove': 'drive', 'lost': 'lose', 'found': 'find', 'won': 'win', 'saw': 'see', 'read': 'read', 'wrote': 'write', 'left': 'leave', 'kept': 'keep', 'brought': 'bring', 'caught': 'catch', 'built': 'build', 'grew': 'grow', 'drew': 'draw', 'threw': 'throw', 'is': 'be', 'are': 'be', 'was': 'be', 'were': 'be', 'does': 'do', 'did': 'do', 'costs': 'cost', 'cost': 'cost'}
_代 = set('he she it they we i you his her their its this that these those there'.split())
_冠 = set('a an the'.split())

def _詞元(w):
    w = w.lower()
    if w in _不規則:
        return _不規則[w]
    if w.endswith(('ies', 'ied')) and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('ches', 'shes', 'sses', 'xes', 'zes')):
        return w[:-2]
    if w.endswith('ing') and len(w) > 5:
        return w[:-3]
    if w.endswith('ed') and len(w) > 4:
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def 句型(s):
    toks = re.findall("\\$?\\d[\\d,]*(?:\\.\\d+)?%?|[A-Za-z]+(?:'[a-z]+)?|[%]", s)
    out, verb = ([], None)
    for i, t in enumerate(toks):
        lw = t.lower()
        if re.match('^\\$\\d', t):
            x = '$P'
        elif re.match('^\\d', t):
            x = 'N%' if t.endswith('%') else 'N'
        elif t[0].isupper() and i > 0 and (lw not in _功能) and (lw not in _代):
            x = 'X'
        elif i == 0 and t[0].isupper() and (lw not in _功能) and (lw not in _代) and (lw not in _冠):
            x = 'X'
        elif lw in _代:
            x = 'X'
        elif lw in _冠:
            continue
        elif lw in _功能:
            x = lw
        elif verb is None and out and (out[-1] in ('X',)) and (not lw.endswith('ly')):
            verb = _詞元(lw)
            x = verb
        else:
            x = 'Y'
        if out and out[-1] == x and (x in ('Y', 'X')):
            continue
        out.append(x)
    樣 = ' '.join(out)
    return (verb or '?', 樣)
_標 = [('$P each/per', '\\$\\d[\\d,.]*\\s*(each|per|a|an|apiece)\\b|\\b(each|per|apiece)\\b.*\\$\\d|\\$\\d[\\d,.]*\\s+for\\s+(each|every)'), ('每 N', '\\b(each|per|every|a day|a week|an hour|a month|a year)\\b'), ('N%', '\\d+(\\.\\d+)?\\s*%|\\bpercent\\b'), ('分數詞', '\\b(half|third|quarter|fourth|fifth|\\d+/\\d+)\\b'), ('倍數', '\\b(twice|double|triple|thrice|times)\\b'), ('比較 than', '\\b(more|less|fewer|older|younger|longer|shorter|taller|bigger|smaller|cheaper|higher|lower)\\b[^.]*\\bthan\\b'), ('as many as', '\\bas (many|much|long|old)\\b[^.]*\\bas\\b'), ('剩下 rest/left', '\\b(rest|remaining|remainder|left|leftover)\\b'), ('合計 total', '\\b(total|altogether|in all|combined|together)\\b'), ('條件 if/when', '^\\s*(if|when|after|before|since|once)\\b'), ('時間序 then', '\\b(then|later|next|afterwards|the next day|the following)\\b'), ('並列多數', '\\d[^.,]*\\band\\b[^.,]*\\d')]
_常動 = {'be', 'have', 'buy', 'sell', 'give', 'spend', 'pay', 'cost', 'earn', 'make', 'eat', 'take', 'get', 'need', 'want', 'use', 'save', 'read', 'walk', 'run', 'drive', 'work', 'plant', 'pick', 'collect', 'find', 'lose', 'win', 'bake', 'cook', 'drink', 'grow', 'charge', 'rent', 'travel', 'fill', 'receive', 'decide', 'plan', 'keep', 'bring', 'put', 'owe', 'borrow', 'lend', 'share', 'split', 'divide', 'build', 'paint', 'write', 'sleep', 'watch', 'play', 'score', 'jog', 'swim', 'ride', 'fly', 'mow', 'wash', 'clean', 'order', 'donate', 'cut', 'add', 'remove', 'leave', 'go', 'come', 'visit', 'invite', 'pack', 'fold', 'sew', 'knit', 'type', 'print', 'deliver', 'produce', 'contain', 'hold', 'weigh', 'measure', 'last', 'require', 'send', 'sit', 'stand', 'throw', 'catch', 'practice'}

def 主動詞(s):
    弱 = None
    for t in re.findall('[A-Za-z]+', s):
        lw = t.lower()
        l = _不規則.get(lw) or _詞元(lw)
        if l not in _常動 and l + 'e' in _常動:
            l = l + 'e'
        if l in ('be', 'have'):
            弱 = 弱 or l
            continue
        if l in _常動:
            return l
    return 弱 or '?'

def 類鍵(s):
    tags = [n for n, p in _標 if re.search(p, s, flags=re.I)]
    return f'{主動詞(s)} · ' + ('＋'.join(tags) if tags else '單純')

def main():
    import 考v2_程式讀題 as K2
    import 逐句多路 as M
    import 共用前處理 as P
    Q, G = 官方()
    R, 來, 寫句表 = 卡們()
    卡判表 = 卡判()
    ids = sorted(R, key=lambda k: int(k.split('-')[1]))
    ids = [k for k in ids if 守門.可用(k, Q.get(k))]
    if 前:
        ids = ids[:前]
    句計 = collections.Counter()
    常識行 = 0
    缺 = collections.defaultdict(list)
    錯類 = collections.defaultdict(list)
    整 = collections.Counter()
    上限 = []
    問 = collections.Counter()
    逐題 = {}
    t0 = time.time()
    for n_i, k in enumerate(ids, 1):
        q = Q[k]
        try:
            r = K2.主線(q)
            st, v = (r.get('status'), r.get('value'))
        except Exception as e:
            st, v, r = ('crash', None, {'路由': f'例外 {type(e).__name__}'})
        判 = K2.judge('ok' if st == 'ok' else 'refused', v, G.get(k))
        整[判] += 1
        if 卡判表.get(k) == '對' and 判 == '拒':
            上限.append(k)
        try:
            rr = M.讀(q)
            rows = rr.get('逐句') or []
            p_ask = rr.get('ask')
        except Exception as e:
            rows, p_ask = ([], None)
        程句 = P.sentences(q)
        卡行 = T.翻([l for l in R[k]])
        原行 = R[k]
        by句 = collections.defaultdict(list)
        ask行 = []
        for raw in 原行:
            if 是常識(raw):
                常識行 += 1
                continue
            if raw.lstrip().startswith('ask('):
                ask行.append(raw)
                continue
            n = 對句(raw, 程句, 寫句表.get(k))
            if n is not None:
                by句[n].append(raw)
        題記 = {'整題': 判, '卡判': 卡判表.get(k), '路由': r.get('路由'), '句': []}
        for row in rows:
            n, s = (row['句號'], row['原句'])
            gold_raw = by句.get(n)
            if not gold_raw:
                continue
            gold = 解(T.翻(gold_raw))
            if not gold:
                continue
            cand = row.get('路') or {}
            if not cand:
                類 = '讀不出'
            else:
                ok_any, 字同 = (False, False)
                for 路名, ls in cand.items():
                    o = 解(ls)
                    ok, same = 涵蓋(o, gold)
                    if ok:
                        ok_any, 字同 = (True, same)
                        break
                if ok_any and row.get('判', '').startswith('用'):
                    類 = '讀對'
                else:
                    類 = '讀錯'
            句計[類] += 1
            if 類 == '讀不出':
                缺[類鍵(s)].append({'題': k, '句': s, '卡': gold_raw[:3]})
            elif 類 == '讀錯':
                gk = '+'.join(sorted({o['概念'] for o in gold}))
                pk = '／'.join((f'{nm}:' + ('+'.join(sorted({o['概念'] for o in 解(ls)}) or ['未讀']) if ls else '讀成沒有事實') for nm, ls in cand.items()))
                衝 = '衝突' if row.get('判') == '衝突' else ''
                錯類[f"卡 {gk} ← 程式 {(pk.split(':', 1)[-1] if len(cand) == 1 else '多路')}{('（' + 衝 + '）' if 衝 else '')}"].append({'題': k, '句': s, '卡': gold_raw[:3], '程式': {nm: ls[:3] for nm, ls in cand.items()}})
            題記['句'].append({'句號': n, '類': 類})
        if ask行:
            if p_ask is None:
                問['讀不出'] += 1
            else:
                g = 解(T.翻(ask行))
                try:
                    pa = 解([p_ask if str(p_ask).startswith('ask(') else f'ask({p_ask})'])
                except Exception:
                    pa = []
                ok = bool(g and pa) and 摘(g[0])['數'] == 摘(pa[0])['數']
                問['數值相同' if ok else '讀出但不同'] += 1
        逐題[k] = 題記
        if n_i % 50 == 0:
            print(f'{n_i}/{len(ids)} {time.time() - t0:.0f}s 句{dict(句計)} 整{dict(整)}', flush=True)
    缺排 = sorted(缺.items(), key=lambda kv: -len(kv[1]))
    錯排 = sorted(錯類.items(), key=lambda kv: -len(kv[1]))
    res = {'說明': '程式讀題 vs 正版卡（批次2 保留集排除）；句子層級四類＋整題兩個數。正版卡是答案，只出排名，不反寫規則。', '題數': len(ids), '秒': round(time.time() - t0, 1), '句子層級': {**dict(句計), '常識行（正版卡多寫）': 常識行}, '問句': dict(問), '整題_程式讀': dict(整), '正版卡答對而程式拒（補讀題規則能救的上限）': len(上限), '上限題號': 上限, '讀不出句型前50': [{'句型': a, '句數': len(b), '題數': len({x['題'] for x in b}), '例': b[:2]} for a, b in 缺排[:50]], '讀錯類前30': [{'類': a, '句數': len(b), '例': b[:3]} for a, b in 錯排[:30]], '逐題': 逐題}
    (HERE / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    md = ['# 程式讀題 vs 正版卡：讀不出的句型排名（前 30）', '', f'題數 {len(ids)}（批次2 保留集排除）。句子層級：{dict(句計)}，正版卡常識行 {常識行}。', f'整題（程式讀）：{dict(整)}；正版卡答對而程式拒：{len(上限)} 題（補讀題規則能救的上限）。', '', '句型樣板：X＝人名／代名詞、N＝數、$P＝錢、Y＝名詞片段；動詞取原形。由 `對照正版卡.py` 產生，正版卡只當答案，不反寫規則。', '', '| # | 句型 | 句數 | 題數 | 例句（正版卡寫法） |', '|---|---|---|---|---|']
    for i, (a, b) in enumerate(缺排[:30], 1):
        ex = '<br>'.join((f"{x['題']}：{x['句'][:110]}<br>\u3000→ `{(x['卡'][0] if x['卡'] else '')[:110]}`" for x in b[:2]))
        md.append(f"| {i} | `{a}` | {len(b)} | {len({x['題'] for x in b})} | {ex} |")
    md += ['', '## 讀錯類（前 15）', '', '| 類 | 句數 | 例 |', '|---|---|---|']
    for a, b in 錯排[:15]:
        x = b[0]
        prog = '；'.join((f"{nm}: {' ／ '.join(ls)[:120]}" for nm, ls in x['程式'].items()))
        md.append(f"| {a} | {len(b)} | {x['題']}：{x['句'][:90]}<br>卡：`{x['卡'][0][:100]}`<br>程式：`{prog}` |")
    (HERE / '缺口句型排名.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    print('句子', dict(句計), '常識行', 常識行, '問句', dict(問))
    print('整題', dict(整), '上限', len(上限))
    for a, b in 缺排[:10]:
        print(len(b), a)
if __name__ == '__main__':
    main()
