# -*- coding: utf-8 -*-
import sys, os, json, re, hashlib, threading, collections, time
from concurrent.futures import ThreadPoolExecutor
PKG, OUT = (sys.argv[1], sys.argv[2])
LIMIT = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else None
NOCALL = '--no-call' in sys.argv
MAX_CALLS = 800
MOD = '__internal__/資訊句'
sys.path.insert(0, MOD)
sys.path.insert(0, '__internal__/ai-call')
import 解析, 範圍守門
import 免費AI池
REQ = '__internal__/B8-GOAL-REPAIR.json'
os.makedirs(OUT, exist_ok=True)
CACHE = os.path.join(OUT, 'cache.jsonl')
req = json.load(open(REQ, encoding='utf-8'))
P = {}
for f in ('problems.jsonl', 'positives.jsonl'):
    for l in open(os.path.join(PKG, f), encoding='utf-8'):
        o = json.loads(l)
        P.setdefault(o['id'], o)
ARITH = {'加', '減', '乘', '除', '負'}
RESERVED = {'？', '?', '—', '-', '起', '現在', '外', '全部'}
NUM_RE = re.compile('^-?\\d+(?:\\.\\d+)?(?:/\\d+)?$')

def sha_lines(L):
    return hashlib.sha256(json.dumps(L, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()

def atoms(x, out):
    if isinstance(x, dict):
        for a in x.get('參數', []):
            atoms(a, out)
    elif isinstance(x, list):
        for a in x:
            atoms(a, out)
    elif x is not None:
        out.append(str(x))
    return out

def has_arith(x):
    if isinstance(x, dict):
        return x.get('概念') in ARITH or any((has_arith(a) for a in x.get('參數', [])))
    if isinstance(x, list):
        return any((has_arith(a) for a in x))
    return False

def nums_in_text(t):
    return {m.replace(',', '') for m in re.findall('\\d[\\d,]*(?:\\.\\d+)?', t)}

def example(pid, read):
    o = P[pid]
    L = o['reads'][read]['lines']
    facts = [l for l in L if not l.startswith('ask(')]
    ask = [l for l in L if l.startswith('ask(')][0]
    return (o['question'], facts, ask)
EX = [example('train-2203', 'A'), example('train-4138', 'A')]

def ask_body(line):
    k = 解析._body_end(line)
    return (line[:k], line[k:])

def build_prompt(o, facts, ask, qsent):
    ex_txt = ''
    for i, (q, f, a) in enumerate(EX, 1):
        b, _ = ask_body(a)
        ex_txt += f'Example {i}\nProblem: {q}\nFact lines:\n' + '\n'.join(f) + f'\nGood ask line:\nASK: {b}\n\n'
    ob, _ = ask_body(ask)
    return f"Answer directly. Keep your internal thinking very short (a few sentences); the whole job is one line.\nYou rewrite ONE line of a structured reading of a math word problem: the final ask(...) line.\nThe fact lines are fixed and must not change. The current ask line contains arithmetic (add/sub/mul/div/neg); a downstream world engine rejects that. It needs ask to name the goal explicitly, as ONE quantity, with no arithmetic.\n\nRules:\n- Output a single ask(...) with ONE concept inside, normally have(OWNER, UNIT, ?, SCOPE). Other single concepts are allowed if clearly better (e.g. revenue(OWNER, -), shortfall(OWNER, UNIT), differ(A, B, UNIT, ?), output(OWNER, UNIT)).\n- NO add, sub, mul, div, neg anywhere. Do not compute anything. Do not write any number that is not written in the question sentence.\n- OWNER (target identity) must be spelled exactly as an owner/name already used in the fact lines (same lowercase spelling).\n- UNIT must be spelled exactly as a unit/item word used in the fact lines when possible.\n- SCOPE is start, now, - (no time), or an event/time tag that already appears in the fact lines.\n- Then list the three fields.\n\n{ex_txt}Now this problem.\nProblem: {o['question']}\nQuestion sentence: {qsent}\nFact lines (fixed):\n{chr(10).join(facts)}\nCurrent ask (rejected because it contains arithmetic):\n{ob}\n\nReply with exactly these 4 lines and nothing else:\nASK: ask(...)\ntarget_identity: ...\nunit: ...\ntime_or_activity_scope: ...\n"
_lock = threading.Lock()
cache = {}
if os.path.exists(CACHE):
    for l in open(CACHE, encoding='utf-8'):
        r = json.loads(l)
        if '429' in (r.get('err') or ''):
            continue
        cache[r['key']] = r
calls = {'n': len(cache)}
import urllib.request as _ur
_Req = _ur.Request
NOTHINK = '--think' not in sys.argv

def _req(url, data=None, *a, **kw):
    if NOTHINK and data and (b'glm' in data):
        d = json.loads(data)
        d['chat_template_kwargs'] = {'enable_thinking': False}
        data = json.dumps(d).encode()
    return _Req(url, data, *a, **kw)
_ur.Request = _req

def call(key, prompt):
    if key in cache and cache[key].get('reply'):
        return cache[key]
    with _lock:
        if calls['n'] >= MAX_CALLS or NOCALL:
            return {'key': key, 'reply': None, 'err': '上限或不呼叫'}
        calls['n'] += 1
    models = ['z-ai/glm-5.3-flash', None, None, None]
    for attempt, m in enumerate(models):
        try:
            rep = 免費AI池.ask('nvidia', prompt, model=m, max_tokens=1600, timeout=300)
            rec = {'key': key, 'reply': rep, 'err': None, 'model': m or 'nemotron-3.5-lightning'}
            break
        except Exception as e:
            rec = {'key': key, 'reply': None, 'err': f'{type(e).__name__}: {e}'[:300]}
            if '429' in rec['err'] and attempt < len(models) - 1:
                with _lock:
                    calls['r429'] = calls.get('r429', 0) + 1
                if m is None:
                    time.sleep(15 + 10 * attempt)
                continue
            break
    with _lock:
        cache[key] = rec
        with open(CACHE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    return rec

def parse_reply(rep):
    out = {}
    for line in (rep or '').splitlines():
        line = line.strip().strip('`*').strip()
        m = re.match('^(ASK|target_identity|unit|time_or_activity_scope)\\s*[:：]\\s*(.+)$', line, re.I)
        if m:
            k = m.group(1)
            out['ASK' if k.upper() == 'ASK' else k.lower()] = m.group(2).strip()
    return out

def validate(o, facts, ask, rep):
    f = parse_reply(rep)
    if 'ASK' not in f:
        return (False, '回覆格式：沒有 ASK 行', None, f)
    body = f['ASK'].rstrip('.').strip()
    if not body.startswith('ask('):
        return (False, '回覆格式：不是 ask(...)', None, f)
    for k in ('target_identity', 'unit', 'time_or_activity_scope'):
        if not f.get(k):
            return (False, '三欄位缺漏', None, f)
    _, tail = ask_body(ask)
    k = 解析._body_end(body)
    if body[k:].strip():
        return (False, '解析：ask 後面多東西', None, f)
    newline = body + tail
    s = 解析.parse_one(newline)
    if s['概念'] != '問題':
        why = s['參數'][1] if s['概念'] == '未讀' else s['概念']
        return (False, '解析失敗', newline, dict(f, 解析錯=str(why)[:120]))
    tgt = s['參數'][0]
    if not isinstance(tgt, dict):
        return (False, '所求不是概念', newline, f)
    if tgt.get('概念') == '問題':
        return (False, 'ask 巢狀 ask', newline, f)
    NOVAL = {'產出', '營收', '利潤', '還差', '價值', '年齡', '個數'}
    if tgt.get('概念') not in NOVAL and (not any((str(a).startswith('？') for a in atoms(tgt, [])))):
        return (False, '所求沒有 ? 未知欄', newline, f)
    if tgt.get('概念') == '擁有' and (not str(tgt['參數'][2]).startswith('？')):
        return (False, '所求沒有 ? 未知欄', newline, f)
    au = {a.lower() for a in atoms(tgt, [])}
    fu = f['unit'].strip().lower()
    if fu not in au and fu.rstrip('s') not in au and (fu + 's' not in au):
        return (False, '欄位與 ask 單位不一致', newline, f)
    p0 = tgt.get('參數', [None])[0]
    if isinstance(p0, str) and f['target_identity'].strip().lower() not in (p0.lower(), '-', '—') and (p0 not in RESERVED):
        return (False, '欄位與 ask 主體不一致', newline, f)
    if has_arith(tgt):
        return (False, '仍有算式', newline, f)
    fact_objs = [解析.parse_one(l) for l in facts]
    fatoms = set()
    fnums = set()
    for fo in fact_objs:
        for a in atoms(fo, []) if fo['概念'] != '未讀' else []:
            (fnums if NUM_RE.match(a) else fatoms).add(a.lower())
    qsent = s.get('原文') or ''
    qnums = nums_in_text(qsent)
    A = atoms(tgt, [])
    for a in A:
        if NUM_RE.match(a):
            if a not in qnums and a not in fnums:
                return (False, 'ask 有原文以外的數', newline, f)
    names = [a for a in A if a not in RESERVED and (not NUM_RE.match(a)) and (not a.startswith('？'))]
    first = tgt['參數'][0] if tgt.get('參數') else None
    if isinstance(first, str) and first not in RESERVED and (first.lower() not in fatoms):
        return (False, '主體名不在事實行', newline, f)
    for a in names:
        if a.lower() not in fatoms and a.lower() not in qsent.lower():
            return (False, '名字/單位不在事實行', newline, f)
    return (True, None, newline, f)

def main():
    items = [('wide_held', x) for x in req['wide_held']] + [('wide_correct_controls', x) for x in req['wide_correct_controls']]
    ok_scope = []
    skipped = collections.Counter()
    for grp, x in items:
        if not 範圍守門.可用(x['id']):
            skipped['範圍守門排除'] += 1
            continue
        o = P[x['id']]
        L = o['reads'][x['read']]['lines']
        if sha_lines(L) != x['input_lines_sha256']:
            skipped['sha 不符'] += 1
            continue
        ok_scope.append((grp, x))
    if LIMIT:
        ok_scope = ok_scope[:LIMIT]

    def work(gx):
        grp, x = gx
        o = P[x['id']]
        L = o['reads'][x['read']]['lines']
        facts, ask = (L[:-1], L[-1])
        m = re.search('#(\\d+)\\s*$', ask)
        qsent = o['sentences'][int(m.group(1)) - 1] if m else o['sentences'][-1]
        prompt = build_prompt(o, facts, ask, qsent)
        k1 = f"{x['id']}|{x['read']}|v1"
        if k1 in cache and cache[k1].get('reply'):
            rec = cache[k1]
        else:
            k2, k3 = (f"{x['id']}|{x['read']}|v2", f"{x['id']}|{x['read']}|v2b")
            rec = cache[k2] if k2 in cache else call(k2, prompt)
            if not rec.get('reply') and (k3 in cache or '--retry' in sys.argv):
                rec = cache[k3] if k3 in cache else call(k3, prompt)
        if not rec.get('reply'):
            return dict(grp=grp, id=x['id'], read=x['read'], ok=False, why='呼叫失敗' if rec.get('err') else '回覆空白（思考耗盡）', orig_ask=ask, new_ask=None, fields={}, facts=facts)
        okv, why, newline, fields = validate(o, facts, ask, rec['reply'])
        return dict(grp=grp, id=x['id'], read=x['read'], ok=okv, why=why, orig_ask=ask, new_ask=newline, fields=fields, facts=facts, sha_facts_unchanged=sha_lines(facts + [ask]) == x['input_lines_sha256'])
    with ThreadPoolExecutor(int(os.environ.get('NTH', '20'))) as ex:
        res = list(ex.map(work, ok_scope))
    json.dump({'skipped': skipped, 'calls': calls['n'], 'r429': calls.get('r429', 0), 'res': res}, open(os.path.join(OUT, 'repair_raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    c = collections.Counter(((r['grp'], r['ok'], r['why']) for r in res))
    print('calls', calls['n'], dict(skipped))
    for k, v in c.most_common():
        print(k, v)
if __name__ == '__main__':
    main()
