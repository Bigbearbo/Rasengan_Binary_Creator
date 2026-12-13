# -*- coding: utf-8 -*-
import sys, json, re, zipfile, time, random, hashlib, collections
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ai-call')
import 回話再讀 as M
import 讀題包 as RB
import 免費AI池 as pool
FB, P = (M.FB, M.P)
模型 = 'nvidia/nemotron-3.5-lightning-30b-a3b'
CACHE = HERE / '回覆_三臂_nemotron.jsonl'
RES = HERE / '結果_三臂_nemotron.json'
變形份 = 3
_原回饋 = P.回饋

def 安全回饋(reason):
    try:
        return _原回饋(reason)
    except Exception:
        return 'The program could not use this reading: ' + str(reason).replace('{', '(').replace('}', ')')
_c = {}
if CACHE.exists():
    for l in CACHE.read_text(encoding='utf-8').splitlines():
        if l.strip():
            d = json.loads(l)
            _c[d['k']] = d['t']
ST = {'叫': 0, '快取': 0, '失敗': 0, '隱私篩擋': 0, '上次': 0.0, '連敗': 0}

def 叫(prompt):
    k = hashlib.sha1(prompt.encode()).hexdigest()
    if k in _c:
        ST['快取'] += 1
        return _c[k]
    ok, _, why = M.隱私篩.check(prompt, max_len=14000)
    if not ok:
        ST['隱私篩擋'] += 1
        print('隱私篩不送', why, flush=True)
        return ''
    if ST['連敗'] >= 6:
        return ''
    t = ''
    for att in range(4):
        wait = ST['上次'] + 3.0 + random.uniform(0.5, 2.5) - time.time()
        if wait > 0:
            time.sleep(wait)
        ST['上次'] = time.time()
        ST['叫'] += 1
        try:
            t = pool.ask('nvidia', prompt, model=模型, max_tokens=1200, timeout=150) or ''
            t = re.sub('<think>.*?</think>', '', t, flags=re.S).strip()
            if t:
                break
        except Exception as e:
            print('失敗', repr(e)[:120], flush=True)
            time.sleep(20 + 10 * att)
    if not t:
        ST['失敗'] += 1
        ST['連敗'] += 1
        return ''
    ST['連敗'] = 0
    _c[k] = t
    with open(CACHE, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'k': k, 't': t}, ensure_ascii=False) + '\n')
    return t

def 寬(txt):
    a = M.判(txt)
    return {'status': 'ok' if a['status'] == 'ok' else '拒', 'value': a.get('value'), 'reason': a.get('reason') or ''}

def 嚴(sents, txt):
    lines = M.卡行(txt)
    if not lines:
        return {'status': '拒', 'value': None, 'reason': '沒有可解析的行'}
    try:
        e, rows, fix = FB._評全(sents, lines)
    except Exception as ex:
        return {'status': '拒', 'value': None, 'reason': f'例外 {type(ex).__name__}'}
    return {'status': 'ok' if e['status'] == 'ok' else '拒', 'value': e.get('value'), 'reason': str(e.get('拒答原因') or '')}

def 分(j, g):
    if j['status'] != 'ok':
        return '拒'
    try:
        return '對' if F(str(j['value'])) == F(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def 成文(sents, lines):
    return '\n'.join((f'''{(b if b.endswith('.') else b + '.')} "{(sents[n - 1] if 1 <= n <= len(sents) else '')}" #{n}''' for n, b in lines))

def 白話段(txt):
    out = []
    for n, b in M.卡行(txt):
        try:
            out.append(f'  #{n}: ' + FB.白話(b))
        except Exception:
            out.append(f'  #{n}: {b}')
    return 'What the program understood from your lines:\n' + '\n'.join(out)

def 臂(名, sents, read_prompt, txt):
    if 名 in ('甲', '乙'):
        j = 寬(txt)
        if j['status'] == 'ok':
            return (txt, {'觸發': False})
        話 = 'The program could not use these lines (no details given).' if 名 == '甲' else 'Program check: ' + 安全回饋(j['reason']) + '\n' + 白話段(txt)
        new = 叫(M.提示(read_prompt, txt, 話))
        return (new or txt, {'觸發': True, '回話': 話, '回覆': new, '空回覆': not new})
    j = 嚴(sents, txt)
    if j['status'] == 'ok':
        return (txt, {'觸發': False})
    lines = M.卡行(txt)
    rec = {'觸發': True}
    try:
        r = FB.回饋修正(sents, lines, 來回次數=1, 模型=叫)
    except Exception as ex:
        rec['例外'] = repr(ex)[:120]
        return (txt, rec)
    h = r['回合'][-1]
    rec.update(回話=FB.指正文字(sents, lines, h['指正']) if h.get('指正') else h.get('拒答原因'), 回覆=h.get('回覆'), 越界行=h.get('越界行'))
    new = h.get('lines') or lines
    return (成文(sents, new), rec)

def 讀題提示(sents):
    return RB.說明 + '\nProblem:\n' + '\n'.join((f'#{n} {s}' for n, s in enumerate(sents, 1))) + '\nOutput:\n'

def 卡數(txt):
    s = set()
    for l in txt.splitlines():
        body = l.split(' "', 1)[0]
        s |= {F(x) for x in re.findall('(?<![\\w.])\\d+(?![\\w.])', body)}
    return s

def 換卡(txt, mp):
    out = []
    for l in txt.splitlines():
        body, sep, rest = l.partition(' "')
        body = re.sub('(?<![\\w.])\\d+(?![\\w.])', lambda m: FB._fs(mp.get(F(m.group(0)), F(m.group(0)))), body)
        out.append(body + sep + rest)
    return '\n'.join(out)

def 換句(s, mp):
    return FB._INT.sub(lambda m: FB._fs(mp.get(F(m.group(0).replace(',', '')), F(m.group(0).replace(',', '')))), s)

def 變形(名, pid, sents, card, 判官們, rng):
    q = ' '.join(sents)
    used = 卡數(card)
    why = collections.Counter()
    for _ in range(12):
        nq, mp = FB.換數字(q, rng)
        mp = {k: v for k, v in mp.items() if k in used}
        if not mp:
            return {'判': '換不出', '原因': '卡沒用到可換的數'}
        s2 = [換句(s, mp) for s in sents]
        c2 = 換卡(card, mp)
        golds = {}
        for jn in 判官們:
            j = 寬(c2) if jn == '寬' else 嚴(s2, c2)
            if j['status'] != 'ok':
                why[f'{jn}判算不出換數卡'] += 1
                break
            v = F(str(j['value']))
            if v.denominator != 1 or v <= 0:
                why['新答案不是正整數'] += 1
                break
            golds[jn] = str(v)
        if len(golds) == len(判官們):
            break
    else:
        return {'判': '換不出', '原因': '；'.join((f'{x}×{n}' for x, n in why.most_common()))}
    rp = 讀題提示(s2)
    r1 = 叫(rp)
    fin, rec = 臂(名, s2, rp, r1)
    js = {jn: 分(寬(fin) if jn == '寬' else 嚴(s2, fin), golds[jn]) for jn in golds}
    return {'判': js, '題': ' '.join(s2), '對位': {str(k): str(v) for k, v in mp.items()}, '標答': golds, '初讀': r1, '最終': fin, '回話': rec.get('回話')}

def main():
    M.P.回饋 = 安全回饋
    FB.setup()
    probs = {d['id']: d['sentences'] for d in (json.loads(l) for l in zipfile.ZipFile(M.ZIP).open('problems.jsonl'))}
    pack = {r['key']: r['prompt'] for r in M.讀jsonl(M.PACK)}
    第一 = {r['key']: r['answer'] for r in M.讀jsonl(M.R1) if r['key'].endswith('|無經驗')}
    for k in 第一:
        assert k.startswith('train-')
    跑 = {}
    for key, txt in 第一.items():
        pid = key.split('|')[0]
        for 名 in ('甲', '乙', '丙'):
            fin, rec = 臂(名, probs[pid], pack[key], txt)
            跑[pid, 名] = (fin, rec)
            if rec.get('觸發'):
                print(pid, 名, '叫', ST['叫'], '快取', ST['快取'], flush=True)
    gold = json.load(zipfile.ZipFile(M.ZIP).open('gold.json'))
    逐 = collections.defaultdict(dict)
    for key, txt in 第一.items():
        pid = key.split('|')[0]
        s, g = (probs[pid], gold[pid])
        前 = {'寬': 分(寬(txt), g), '嚴': 分(嚴(s, txt), g)}
        逐[pid]['第一輪'] = 前
        for 名 in ('甲', '乙', '丙'):
            fin, rec = 跑[pid, 名]
            後 = {'寬': 分(寬(fin), g), '嚴': 分(嚴(s, fin), g)}
            逐[pid][名] = {'後': 後, '觸發': rec.get('觸發'), '空回覆': rec.get('空回覆'), '回話': rec.get('回話'), '回覆': rec.get('回覆'), '最終卡': fin}
    統 = {}
    for 名 in ('甲', '乙', '丙'):
        d = {'觸發題數': sum((1 for p in 逐 if 逐[p][名]['觸發']))}
        for jn in ('寬', '嚴'):
            前c = collections.Counter((逐[p]['第一輪'][jn] for p in 逐))
            後c = collections.Counter((逐[p][名]['後'][jn] for p in 逐))
            d[jn] = {'前': dict(前c), '後': dict(後c), '救': sorted((p for p in 逐 if 逐[p]['第一輪'][jn] != '對' and 逐[p][名]['後'][jn] == '對')), '掉對': sorted((p for p in 逐 if 逐[p]['第一輪'][jn] == '對' and 逐[p][名]['後'][jn] != '對')), '新錯': sorted((p for p in 逐 if 逐[p]['第一輪'][jn] != '錯' and 逐[p][名]['後'][jn] == '錯'))}
        統[名] = d
    變 = {}
    for 名 in ('甲', '乙', '丙'):
        救 = collections.defaultdict(list)
        for jn in ('寬', '嚴'):
            for p in 統[名][jn]['救']:
                救[p].append(jn)
        for p, jns in sorted(救.items()):
            card = 逐[p][名]['最終卡']
            vs = [變形(名, p, probs[p], card, jns, random.Random(f'{名}|{p}|{i}')) for i in range(變形份)]
            變[f'{名}|{p}'] = {'救回判官': jns, '件': vs}
            print('變形', 名, p, [v['判'] for v in vs], flush=True)
    for 名 in ('甲', '乙', '丙'):
        for jn in ('寬', '嚴'):
            c = collections.Counter()
            題過 = []
            for k, v in 變.items():
                if not k.startswith(名 + '|') or jn not in v['救回判官']:
                    continue
                js = [x['判'][jn] if isinstance(x['判'], dict) else x['判'] for x in v['件']]
                c.update(js)
                if js.count('對') >= 1 and js.count('錯') == 0:
                    題過.append(k.split('|')[1])
            統[名][jn]['換數字'] = {'件': dict(c), '過的題（≥1對0錯）': 題過}
    RES.write_text(json.dumps({'模型': 模型, '呼叫': ST, '判官版本': '分層核心 現行（11-29）＋資訊句 _評全（R1/R3/R6 預設）', '統計': 統, '逐題': 逐, '變形': 變}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({'呼叫': ST, '統計': 統}, ensure_ascii=False, default=str))
if __name__ == '__main__':
    main()
