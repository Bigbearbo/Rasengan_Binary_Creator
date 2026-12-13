# -*- coding: utf-8 -*-
import json, os, random, re, sys, time, collections
sys.path.insert(0, '__internal__/語法模組')
sys.path.insert(0, '__internal__/ai-call')
sys.path.insert(0, '__internal__/三方討論')
import 免費AI池 as pool
import 隱私篩
from 分層 import 問句合計 as QS, 問句改所求 as R
語 = '__internal__/語法模組'
診 = os.path.join(語, '補積木小助手', '逐題診斷')
出 = os.path.join(語, '補積木小助手', '變形問句')
os.makedirs(出, exist_ok=True)
快取 = os.path.join(出, '_模型回覆快取.json')
NIM = ['z-ai/glm-5.3-flash', 'minimaxai/minimax-m3.1-flash']
GROQ_TRIG = ('left', 'remain', 'change', 'each', 'average', 'more', 'total', 'altogether', 'all', 'spend', 'pay', 'cost', 'both', 'combined')

def 形狀(q):
    s = q.lower()
    cat, _ = QS.問句說法(q)
    return (cat, bool(R.剩字.search(s)), bool(R.不收.search(s)))

def 數名(q):
    nums = re.findall('\\d+(?:\\.\\d+)?', q)
    names = re.findall('(?<![.?!]\\s)(?<!^)\\b[A-Z][a-z]+', q)
    return (sorted(nums), sorted(set(names)))

def 題目們():
    import glob
    保留 = set()
    for f in glob.glob(os.path.join(語, '正版卡', '批次*_寫手A.jsonl')):
        m = re.search('批次(\\d+)', f)
        if m and 25 <= int(m.group(1)) <= 32:
            for l in open(f, encoding='utf-8'):
                if l.strip():
                    保留.add(json.loads(l)['題號'])
    挑, 其他 = ([], [])
    for i in range(4):
        for l in open(os.path.join(診, f'診斷{i}.jsonl'), encoding='utf-8'):
            if not l.strip():
                continue
            x = json.loads(l)
            if x['題號'] in 保留 or x.get('太特定'):
                continue
            (挑 if '問句' in x.get('類', '') else 其他).append(x)
    觸 = [x for x in 其他 if any((w in str(x.get('句型觸發', '')).lower() for w in GROQ_TRIG))]
    want = 挑 + 觸[:max(0, 120 - len(挑))]
    卡 = {}
    for f in glob.glob(os.path.join(語, '正版卡', '批次*_寫手A.jsonl')) + [os.path.join(語, '正版卡', '正版卡_共用.jsonl')]:
        for l in open(f, encoding='utf-8'):
            if not l.strip():
                continue
            try:
                y = json.loads(l)
            except Exception:
                continue
            if isinstance(y, dict) and '卡' in y and (y.get('題號') not in 卡):
                卡[y['題號']] = y['卡']
    out = []
    for x in want:
        c = 卡.get(x['題號']) or []
        q = None
        for s in c:
            if s.startswith('ask('):
                m = re.search('"([^"]+)"', s)
                if m:
                    q = m.group(1)
        if q and '?' in q:
            out.append((x['題號'], x.get('類', ''), q))
    return out

def 存(d):
    json.dump(d, open(快取, 'w', encoding='utf-8'), ensure_ascii=False)

def 叫(服, 提示, model=None):
    for t in range(3):
        try:
            time.sleep(random.uniform(3.2, 5.0))
            o = pool.ask(服, 提示, model=model, max_tokens=900, timeout=120, no_think=服 == 'nvidia')
            if o and str(o).strip():
                return str(o)
        except Exception as e:
            time.sleep(random.uniform(10, 30))
    return ''

def 取json(s):
    m = re.search('\\{.*\\}', s or '', re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except Exception:
        return None
改寫提示 = 'Rewrite this math word-problem question. Keep every number, person name and object EXACTLY the same.\nGive 3 paraphrases with the SAME meaning but different wording, and 1 \'opposite\' version whose question asks something different (e.g. \'in total\' -> \'how many are left\', \'left\' -> \'in total\', \'how many more\' -> \'how many altogether\').\nAnswer ONLY JSON: {{"same": ["...", "...", "..."], "opposite": "..."}}\n\nQuestion: {q}'
判提示 = 'Original question: {q}\nFor each candidate, answer whether it asks for EXACTLY the same quantity as the original (same/different). Answer ONLY JSON: {{"verdicts": ["same"|"different", ...]}}\n\nCandidates:\n{c}'

def main():
    d = json.load(open(快取, encoding='utf-8')) if os.path.exists(快取) else {}
    題 = 題目們()
    print('題數', len(題), flush=True)
    for n, (tid, 類, q) in enumerate(題):
        ok, txt, why = 隱私篩.check(q)
        if not ok:
            continue
        if tid in d and d[tid].get('judge'):
            continue
        r = d.get(tid, {})
        if not r.get('gen'):
            m = NIM[n % 2]
            r = {'q': q, '類': 類, 'gen_model': m, 'gen': 叫('nvidia', 改寫提示.format(q=txt), m)}
        g = 取json(r['gen']) or {}
        cand = [s for s in (g.get('same') or [])[:3] if isinstance(s, str)] + ([g['opposite']] if isinstance(g.get('opposite'), str) else [])
        r['cand'] = cand
        if cand:
            r['judge'] = 叫('groq', 判提示.format(q=txt, c='\n'.join((f'{i + 1}. {s}' for i, s in enumerate(cand)))))
        else:
            r['judge'] = '(無候選)'
        d[tid] = r
        存(d)
        if n % 10 == 0:
            print(n, tid, flush=True)
    驗(d)

def 驗(d):
    rows, 缺 = ([], collections.Counter())
    缺例 = collections.defaultdict(list)
    缺字 = collections.defaultdict(collections.Counter)
    統 = collections.Counter()
    for tid, r in d.items():
        q, cand = (r['q'], r.get('cand') or [])
        v = (取json(r.get('judge')) or {}).get('verdicts') or []
        n0, s0 = (數名(q), 形狀(q))
        g = 取json(r.get('gen')) or {}
        ns = len([s for s in (g.get('same') or [])[:3] if isinstance(s, str)])
        for i, s in enumerate(cand):
            typ = '同義' if i < ns else '反例'
            gv = str(v[i]).lower() if i < len(v) else ''
            want = 'same' if typ == '同義' else 'different'
            數名同 = 數名(s) == n0
            s1 = 形狀(s)
            if typ == '同義':
                積木一致 = s1 == s0
            else:
                積木一致 = s1 != s0 or s1[0] is None
            模型可信 = 數名同 and gv == want
            if not 模型可信:
                判 = '模型問題'
            elif 積木一致:
                判 = '收'
            else:
                判 = '積木缺口'
                停 = {'the', 'a', 'an', 'of', 'to', 'in', 'is', 'are', 'does', 'do', 'did', 'will', 'how', 'many', 'much', 'what', 'she', 'he', 'they', 'her', 'his', 'their', 'have', 'has', 'be', 'been', 'that', 'this', 'for', 'and', 'if', 'at'}
                新字 = [w for w in sorted(set(re.findall('[a-z]+', s.lower())) - set(re.findall('[a-z]+', q.lower()))) if w not in 停]
                k = f"{typ}｜原{s0[0]}{('＋剩' if s0[1] else '')}{('＋不收' if s0[2] else '')}→讀成{s1[0]}{('＋剩' if s1[1] else '')}{('＋不收' if s1[2] else '')}"
                缺[k] += 1
                缺例[k].append((tid, q, s))
                for w in 新字:
                    缺字[k][w] += 1
            統[判] += 1
            rows.append({'題號': tid, '原句': q, '改寫': s, '類型': typ, '生成': r.get('gen_model'), '生成判': 'same' if typ == '同義' else 'different', 'groq判': gv, '數名同': 數名同, '原形狀': list(s0), '積木讀出': list(s1), '積木一致': 積木一致, '判': 判})
    with open(os.path.join(出, '候選.jsonl'), 'w', encoding='utf-8') as f:
        for x in rows:
            f.write(json.dumps(x, ensure_ascii=False) + '\n')
    L = ['# 變形問句：積木缺口（#359，Claude子代理-變形問句工廠，11-30）', '', f"題 {len(d)}；改寫 {len(rows)} 句：收 {統['收']}、模型問題 {統['模型問題']}、積木缺口 {統['積木缺口']}。", '形狀＝(問句合計.問句說法 類別, 問句改所求 剩字, 不收字)。同義句形狀要跟原句一樣；反例句要不一樣或讀不出。', '', '反例句形狀跟原句一樣＝形狀太粗（例：more 和 fewer 都只讀成「反向」），不一定是積木錯；同義句讀成別的形狀＝積木沒認出這個說法。', '', '| 缺口（類型｜原形狀→讀成） | 句數 | 改寫多出最多的字（觸發片語候選） | 例（題號：原句 → 改寫） |', '|---|---|---|---|']
    for k, c in 缺.most_common():
        t, a, b = 缺例[k][0]
        字 = '、'.join((f'{w} {n}' for w, n in 缺字[k].most_common(8)))
        L.append(f'| {k} | {c} | {字} | {t}：{a[:90]} → {b[:90]} |')
    open(os.path.join(出, '積木缺口.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(dict(統), flush=True)
分層 = os.path.join(語, '分層')
整題快取 = os.path.join(出, '_整題快取.json')
NIM整題 = ['z-ai/glm-5.3-flash', 'minimaxai/minimax-m3.1-flash', 'nvidia/nemotron-3.5-lightning-30b-a3b']
禁來源 = ('驗收半', '盲測', 'test', 'Orca', '保留')
NW = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'twice': 2, 'double': 2, 'half': 0.5, 'triple': 3, 'dozen': 12}
類名 = {'inversion': '倒裝', 'passive': '被動', 'split': '並列', 'relative': '關係子句'}
整題提示 = 'Below is a math word problem. Do two things.\n(A) Write 3 paraphrases that keep the SAME meaning and EXACTLY the same numbers (digits stay digits; do not add or drop any number). People and object names may change. Each of the 3 must use a DIFFERENT sentence-structure change chosen from: inversion (reorder clauses / fronted phrase), passive (use passive voice), split (split a combined clause into separate sentences, or merge into a coordinated one), relative (use a relative clause such as who/which/that).\n(B) Write 1 version with the same story but DIFFERENT numbers (change every number, keep it solvable with whole-number answer) and give its numeric answer.\nAnswer ONLY JSON: {{"paraphrases": [{{"type": "inversion|passive|split|relative", "question": "..."}}, x3], "renumbered": {{"question": "...", "answer": <number>}}}}\n\nProblem: {q}'
重算提示 = 'Solve this math word problem. Reply with ONLY the final number (no units, no words).\n\nProblem: {q}'
整題判提示 = 'Original: {q}\nFor each candidate decide whether it describes the SAME problem with the SAME meaning and the SAME answer (same/different). Answer ONLY JSON: {{"verdicts": ["same"|"different", ...]}}\n\nCandidates:\n{c}'

def 數集(s):
    t = s.lower()
    out = [float(x.replace(',', '')) for x in re.findall('\\d[\\d,]*(?:\\.\\d+)?', t)]
    out += [NW[w] for w in re.findall('[a-z]+', t) if w in NW]
    return sorted(out)

def 取數(s):
    m = re.findall('-?\\d[\\d,]*(?:\\.\\d+)?', str(s or ''))
    return float(m[-1].replace(',', '')) if m else None

def 叫整(服, 提示, model=None, n=0):
    試 = [('nvidia', NIM整題[(n + k) % 3]) for k in range(3)] if 服 == 'nvidia' else [(服, model)]
    if 服 == 'nvidia' and model:
        試 = [('nvidia', model)] + [x for x in 試 if x[1] != model]
    試 += [('groq', None)] if 服 == 'nvidia' else []
    for s, m in 試:
        try:
            time.sleep(random.uniform(3.2, 5.0) if s == 'nvidia' else random.uniform(0.5, 1.5))
            o = pool.ask(s, 提示, model=m, max_tokens=2000, timeout=120, no_think=s == 'nvidia')
            if o and str(o).strip():
                return (str(o), s, m)
        except Exception:
            time.sleep(random.uniform(5, 15))
    return ('', None, None)

def 整題(檔們):
    快 = json.load(open(整題快取, encoding='utf-8')) if os.path.exists(整題快取) else {}
    題 = []
    for f in 檔們:
        if any((w in os.path.basename(f) for w in 禁來源)) or 'GPT' not in os.path.basename(f):
            print('跳過非公開 GPT 檔', f)
            continue
        for l in open(f, encoding='utf-8'):
            if not l.strip():
                continue
            x = json.loads(l)
            題.append((x.get('id') or x.get('題號'), x.get('question') or x.get('題目'), str(x.get('answer', x.get('標答'))), os.path.basename(f)))
    print('題數', len(題), flush=True)
    收, 丟 = ([], [])
    統 = collections.Counter()
    for n, (tid, q, a, src) in enumerate(題):
        ok, txt, why = 隱私篩.check(q)
        if not ok:
            丟.append({'id': tid, '原因': '隱私篩:' + why})
            continue
        r = 快.get(tid) or {}
        if not r.get('gen') or 取json(r['gen']) is None:
            r.pop('judge', None)
            r.pop('solve', None)
            o, s, m = 叫整('nvidia', 整題提示.format(q=txt), n=n)
            r = {'gen': o, 'gen_model': m, 'gen_svc': s}
        g = 取json(r['gen']) or {}
        ps = [p for p in g.get('paraphrases') or [] if isinstance(p, dict) and isinstance(p.get('question'), str)][:3]
        if not r.get('judge') and ps:
            r['judge'], _, _ = 叫整('groq', 整題判提示.format(q=txt, c='\n'.join((f"{i + 1}. {p['question']}" for i, p in enumerate(ps)))))
        v = [str(x).lower() for x in (取json(r.get('judge')) or {}).get('verdicts') or []]
        n0 = 數集(q)
        if not ps:
            丟.append({'id': tid, '原因': '模型沒給換說法／JSON壞'})
        for i, p in enumerate(ps):
            c = p['question'].strip()
            lab = 類名.get(str(p.get('type')).lower(), None)
            why = None
            if lab is None:
                why = '變形類不明'
            elif 數集(c) != n0:
                why = '數字集合不同'
            elif c.lower() == q.lower():
                why = '與原題相同'
            elif i >= len(v) or v[i] != 'same':
                why = 'groq判不同義'
            if why:
                丟.append({'id': f'{tid}-v{i + 1}', '原因': why, 'question': c})
            else:
                收.append({'id': f'{tid}-v{i + 1}', 'question': c, 'answer': a, '原題': q, '變形類': lab})
        rn = g.get('renumbered') if isinstance(g.get('renumbered'), dict) else {}
        nq, na = (rn.get('question'), 取數(rn.get('answer')))
        vid = f'{tid}-v4'
        if not isinstance(nq, str) or na is None:
            丟.append({'id': vid, '原因': '模型沒給換數字題／答案'})
        else:
            ok2, t2, _ = 隱私篩.check(nq)
            if 'solve' not in r:
                o, s, m = 叫整('nvidia', 重算提示.format(q=nq), model=NIM整題[(NIM整題.index(r['gen_model']) + 1) % 3] if r.get('gen_model') in NIM整題 else None, n=n + 1)
                r['solve'], r['solve_model'] = (o, m)
            sv = 取數(r['solve'])
            if not (數集(nq) and 數集(nq) != n0):
                丟.append({'id': vid, '原因': '換數字題數字沒變／沒數字', 'question': nq})
            elif sv is None or abs(sv - na) > 1e-06:
                丟.append({'id': vid, '原因': f'兩模型答案不一致({na} vs {sv})', 'question': nq})
            else:
                收.append({'id': vid, 'question': nq.strip(), 'answer': str(int(na)) if na == int(na) else str(na), '原題': q, '變形類': '換數字'})
        快[tid] = r
        json.dump(快, open(整題快取, 'w', encoding='utf-8'), ensure_ascii=False)
        if n % 10 == 0:
            print(n, tid, len(收), len(丟), flush=True)
    with open(os.path.join(分層, 'GPT變形_1208.jsonl'), 'w', encoding='utf-8') as f:
        for x in 收:
            f.write(json.dumps(x, ensure_ascii=False) + '\n')
    with open(os.path.join(分層, 'GPT變形_1208_丟棄.jsonl'), 'w', encoding='utf-8') as f:
        for x in 丟:
            f.write(json.dumps(x, ensure_ascii=False) + '\n')
    why = collections.Counter((re.sub('\\(.*', '', x['原因']) for x in 丟))
    print('題', len(題), '收', len(收), '丟', len(丟), dict(why), flush=True)
if __name__ == '__main__':
    if '--整題' in sys.argv:
        整題(sys.argv[sys.argv.index('--整題') + 1:])
    elif '驗' in sys.argv:
        驗(json.load(open(快取, encoding='utf-8')))
    else:
        main()
