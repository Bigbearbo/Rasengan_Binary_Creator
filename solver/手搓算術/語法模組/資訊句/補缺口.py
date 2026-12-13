# -*- coding: utf-8 -*-
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import re
import sys
import threading
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 解析
import 程式腦
import 讀題_LLM as R
WHO = 'Claude子代理（混合讀題）'
CACHE = HERE / '補缺口_快取.jsonl'
STATES = ('讀懂', '部分', '未讀', '問句未讀')
FILL_MODE = '\n\nGAP-FILL MODE (this request is different from the examples above).\nA rule-based reader has already read part of the problem. You get:\n  1. the whole problem, sentences numbered #n;\n  2. CONFIRMED lines: info sentences the rule reader already wrote. They are fixed. Do not change, repeat, or contradict them;\n  3. GAPS: the sentences (or parts of sentences) the rule reader could not read.\nWrite lines ONLY for the gap sentence numbers, in the same `#n: concept(args).` format as above\n(or `#n: skip`, or `#n: unread("...", reason).` when you cannot read it).\nFor a PARTIAL gap, write only the facts that are missing from that sentence; the confirmed facts stay as they are.\nFor a QUESTION gap, write the `#n: ask(...)` line. Use the same owner/item names as the confirmed lines when they mean the same thing.\nEvery owner/person you write must be named in that sentence, or be what its pronoun (he/she/they/it...) refers to earlier in the problem.\nEvery number must be written in that sentence. Do not compute anything.'
PROMPTS_FILL = {'A': R.PROMPTS_V5['A'] + FILL_MODE, 'B': R.PROMPTS_V5['B'] + FILL_MODE}
PROMPT_HASH_FILL = {k: hashlib.sha1(v.encode()).hexdigest()[:10] for k, v in PROMPTS_FILL.items()}
_lock = threading.Lock()
_ds_lock = threading.Lock()
_cache = None

def _cache_get(key):
    global _cache
    with _lock:
        if _cache is None:
            _cache = {}
            if CACHE.exists():
                for line in CACHE.read_text(encoding='utf-8').split('\n'):
                    if line.strip():
                        r = json.loads(line)
                        _cache[r['key']] = r
        return _cache.get(key)

def _cache_put(rec):
    with _lock:
        _cache[rec['key']] = rec
        with open(CACHE, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')

def _bare(line):
    return re.split('\\s+"', line.strip(), maxsplit=1)[0].strip()

def gaps_of(j):
    out = []
    for s in j['句']:
        st = s.get('狀態')
        if st not in STATES:
            raise ValueError(f"狀態不認得：{st}（句 {s.get('句號')}）")
        if st != '讀懂':
            out.append((s['句號'], st, s.get('缺口') or []))
    return out

def user_msg(j):
    lines = ['PROBLEM:'] + [f"#{s['句號']} {s['原文']}" for s in j['句']]
    conf = [f"#{s['句號']}: {_bare(x)}" for s in j['句'] for x in s.get('資訊句') or []]
    lines += ['', 'CONFIRMED (fixed, do not change or repeat):'] + (conf or ['(none)'])
    lines += ['', 'GAPS (write lines only for these):']
    for n, st, gs in gaps_of(j):
        if st == '問句未讀':
            lines.append(f'#{n} question: write the ask(...) line')
        elif st == '未讀':
            lines.append(f'#{n} unread: whole sentence')
        else:
            parts = []
            for g in gs:
                src = j['原文'][g['位置'][0]:g['位置'][1]] if g.get('位置') else ''
                rel = g.get('缺的關係') or '?'
                parts.append(f'"{src}" (missing: {rel})' if src else f'(missing: {rel})')
            lines.append(f'#{n} partial: ' + ('; '.join(parts) or 'missing part'))
    return '\n'.join(lines) + '\nAnswer:'

def _call_ds(system, user, pid, v='A'):
    key = f'{pid}|fill{v}|{PROMPT_HASH_FILL[v]}|{hashlib.sha1(user.encode()).hexdigest()[:12]}'
    hit = _cache_get(key)
    if hit:
        return (hit, True)
    import ds
    msgs = [{'role': 'system', 'content': system}, {'role': 'user', 'content': user}]
    t0, err, text, cost, last = (time.time(), None, '', 0.0, {})
    for _ in range(2):
        try:
            with _ds_lock:
                text, cost, _ = ds.chat(msgs, model='flash', max_tokens=1200, who=WHO, reasoning={'enabled': False})
                last = dict(getattr(ds.chat, 'last', {}) or {})
            err = None
            break
        except Exception as e:
            err = f'{type(e).__name__}: {e}'[:300]
            if '上限' in str(e):
                break
    rec = {'key': key, 'id': pid, 'reply': text, 'cost': cost, 'in': last.get('in'), 'out': last.get('out'), 'cached': last.get('cached'), 'sec': round(time.time() - t0, 1), 'err': err}
    if err is None:
        _cache_put(rec)
    return (rec, False)
FALLBACK_WHOLE = True
V5_HASH = {k: hashlib.sha1(v.encode()).hexdigest()[:10] for k, v in R.PROMPTS_V5.items()}

def _call_whole(sents, pid, v, q=None):
    hit = R.cache_get(f'{pid}|{v}|{V5_HASH[v]}')
    norm = lambda xs: [re.sub('[.?!\\s]+$', '', x.strip()) for x in xs]
    v5s = R.sentences(q or ' '.join(sents))
    same_split = norm(sents) == norm(v5s)
    if hit and (not hit.get('err')) and same_split:
        return (hit, True)
    return _call_ds(R.PROMPTS_V5[v], R.user_msg(sents), pid, v)

def _key(o):
    c, a = (o.get('概念'), o.get('參數', []))
    w = lambda x: 程式腦.word(x) if isinstance(x, str) else json.dumps(x, ensure_ascii=False, sort_keys=True)
    if c == '擁有' and len(a) >= 3:
        t = a[3] if len(a) > 3 and a[3] not in 程式腦.NONE else 'start'
        return ((c, w(a[0]), w(a[1]), str(t)), a[2])
    if c in ('單價', '速率') and len(a) >= 3:
        return ((c,) + tuple((w(x) for i, x in enumerate(a) if i != 2)), a[2])
    return (None, None)

def _is_value(v):
    return v not in 程式腦.NONE and v != '？' and (not (isinstance(v, str) and 程式腦.is_unknown(v)))

def conflicts(cand, confirmed):
    k, v = _key(cand)
    if k is None or not _is_value(v):
        return None
    for o in confirmed:
        k2, v2 = _key(o)
        if k2 == k and _is_value(v2) and (解析._one({'概念': 'x', '參數': [v]}, True) != 解析._one({'概念': 'x', '參數': [v2]}, True)):
            return f'跟規則已確認的 {解析._one(o, True)} 衝突'
    return None

def parse_confirmed(j):
    out = []
    for s in j['句']:
        for x in s.get('資訊句') or []:
            x = x.strip()
            text = x if '"' in x else f"{x.rstrip()} {解析._quote(s['原文'], True)}"
            text = re.sub('\\s*#\\d+\\s*$', '', text) + f" #{s['句號']}"
            o = 解析.parse_one(text)
            o['句號'] = s['句號']
            o['來源'] = '規則'
            out.append(o)
    return out

def 補(j, 呼叫=None, 變體='A'):
    j = json.loads(json.dumps(j, ensure_ascii=False))
    gaps = gaps_of(j)
    res = {**j, '補': {'變體': 變體, '花費': 0.0, 'token入': 0, 'token出': 0, '快取': None, '回覆': None, '錯誤': None}}
    if not gaps:
        return res
    sents = [s['原文'] for s in j['句']]
    if [s['句號'] for s in j['句']] != list(range(1, len(sents) + 1)):
        raise ValueError('句號要從 1 連號')
    whole = FALLBACK_WHOLE and (not any((s.get('資訊句') for s in j['句'])))
    system = R.PROMPTS_V5[變體] if whole else PROMPTS_FILL[變體]
    user = R.user_msg(sents) if whole else user_msg(j)
    res['補']['整題讀'] = whole
    if 呼叫 is not None:
        reply, rec = (呼叫(system, user), None)
    else:
        rec, cached = _call_whole(sents, j.get('題號', '?'), 變體, j.get('原文')) if whole else _call_ds(system, user, j.get('題號', '?'), 變體)
        reply = rec['reply']
        res['補'].update(花費=0.0 if cached else rec['cost'], token入=0 if cached else rec['in'] or 0, token出=0 if cached else rec['out'] or 0, 快取=cached, 錯誤=rec['err'], 原花費=rec['cost'], 原token入=rec['in'] or 0)
    res['補']['回覆'] = reply
    want = {n for n, _, _ in gaps}
    lines = [x for x in R.last_attempt(reply or '') if (m := R.LINE_RE.match(x)) and int(m.group(1)) in want]
    objs, rows = R.build(sents, '\n'.join(lines))
    objs = [o for o in objs if o.get('句號') in want]
    confirmed = parse_confirmed(j)
    by_n = {}
    for o in objs:
        by_n.setdefault(o['句號'], []).append(o)
    for s in j['句']:
        if s['句號'] not in want:
            continue
        n = s['句號']
        pos = s.get('位置') or [0, len(j['原文'])]
        cands = by_n.get(n, [])
        conf_here = [o for o in confirmed if o['句號'] == n]
        bad = [conflicts(o, confirmed) for o in cands]
        bad = [b for b in bad if b]
        cands = [o for o in cands if not any((解析._one(o, True) == 解析._one(c, True) for c in conf_here))]
        if bad:
            s['補狀態'], s['補句'], s['補說明'] = ('衝突', [], bad[0])
            continue
        good = [o for o in cands if o['概念'] != '未讀']
        held = [o for o in cands if o['概念'] == '未讀']
        if s['狀態'] == '問句未讀' and (not any((o['概念'] == '問題' for o in good))):
            good = []
        s['補句'] = [{'資訊句': 解析.render([o], '英')[0].split(' "')[0], '句號': n, '位置': pos, '來源': 'DeepSeek', '物件': o} for o in good]
        if good and (not held):
            s['補狀態'] = '補上'
        elif good:
            s['補狀態'], s['補說明'] = ('部分補上', str(held[0]['參數'][1]))
            s['補擋下'] = held
        elif held:
            s['補狀態'], s['補說明'] = ('守門擋下', str(held[0]['參數'][1]))
            s['補擋下'] = held
        elif any((r.get('n') == n and str(r.get('行', '')).lower().rstrip('.') == 'skip' for r in rows)):
            s['補狀態'] = 'skip'
        else:
            s['補狀態'] = '沒補'
    return res
