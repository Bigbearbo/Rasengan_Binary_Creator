# -*- coding: utf-8 -*-
from __future__ import annotations
import concurrent.futures as cf
import hashlib
import json
import random
import re
import sys
import threading
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/團隊系統')
import 讀法修補 as M
WHO = 'Claude子代理（#350 回饋修正）'
OUTD = HERE / '讀法修補' / '回饋修正'
預設模型 = 'nvidia:z-ai/glm-5.3-flash'
備援模型 = 'nvidia/nemotron-3.5-lightning-30b-a3b'
S = R = B = None
_lk = threading.Lock()
呼叫 = {'次': 0, '上限': None, '失敗': 0, '依模型': Counter()}

def setup():
    global S, R, B
    M.setup()
    S, R, B = (M.S, M.R, M.B)
    R.use_prompt('v7')
    return S

def 來回次數預設():
    try:
        import 團隊參數
        return int(團隊參數.get('回饋修正來回次數', 2))
    except Exception:
        return 2

class 超過上限(RuntimeError):
    pass

def 叫模型(prompt, 模型=None, max_tokens=1600):
    模型 = 模型 or 預設模型
    if callable(模型):
        return 模型(prompt)
    with _lk:
        if 呼叫['上限'] is not None and 呼叫['次'] >= 呼叫['上限']:
            raise 超過上限('呼叫數到上限')
        呼叫['次'] += 1
        呼叫['依模型'][模型] += 1
    try:
        if 模型 == 'zerogpu':
            sys.path.insert(0, '__internal__/ZeroGPU')
            import zerogpu
            outs, _ = zerogpu.ask_batch([prompt], max_tokens)
            t = outs[0] or ''
        else:
            sys.path.insert(0, '__internal__/ai-call')
            import 免費AI池 as pool
            name, _, model = 模型.partition(':')
            t = ''
            for k in range(2):
                try:
                    t = pool.ask(name, prompt, model=model or None, max_tokens=max_tokens, timeout=150)
                    break
                except Exception as e:
                    code = getattr(e, 'code', None)
                    if code == 429 and name == 'nvidia' and 備援模型 and (k == 1):
                        with _lk:
                            呼叫['備援'] = 呼叫.get('備援', 0) + 1
                        t = pool.ask('nvidia', prompt, model=備援模型, max_tokens=max_tokens, timeout=150)
                        break
                    if k == 1 or code not in (429, 500, 502, 503, None):
                        raise
                    time.sleep(8)
    except 超過上限:
        raise
    except Exception:
        with _lk:
            呼叫['失敗'] += 1
        return ''
    return re.sub('<think>.*?</think>', '', t or '', flags=re.S).strip()
概念英 = R_EN = None

def _概念詞(body):
    return re.findall('\\b([a-z]+)\\(', body or '')

def _格式(bodies):
    out = []
    for w in dict.fromkeys((w for b in bodies for w in _概念詞(b))):
        h = R._concept_hint(w)
        if h:
            out.append(h)
    return out

def _ascii(t):
    return re.sub('\\s+', ' ', re.sub('[^\\x00-\\x7f]+', ' ', t or '')).strip()

def 指正(sents, lines, e, rows):
    items = {}

    def add(n, why):
        if not isinstance(n, int) or not 1 <= n <= len(sents):
            return
        d = items.setdefault(n, {'n': n, '原文': sents[n - 1], '行': [b for m, b in lines if m == n], '問題': []})
        if why not in d['問題']:
            d['問題'].append(why)
    ask_n = next((n for n, b in reversed(lines) if b.lstrip().startswith('ask(')), len(sents))
    for r in rows or []:
        g = str(r.get('守門') or '')
        n = r.get('n')
        if not g:
            continue
        if g.startswith('數字無出處'):
            add(n, f"the number(s) {g.split('：', 1)[-1]} in your line do not appear in this sentence. Use only numbers written in the sentence; if a unit change is needed, keep the sentence's number and unit (e.g. 1 hour stays duration(x, act, 1, hour)) and let the program convert, or write convert(1, hour, minute)")
        elif g.startswith('格式'):
            add(n, f"the line could not be parsed ({g.split('：', 1)[-1][:120]}); check the number of arguments against the format below")
        elif g.startswith('純字面運算'):
            add(n, "do not do arithmetic on the sentence's numbers yourself (e.g. mul(2, 3)); write each fact with its own number")
        elif g.startswith('數字與單位不符'):
            add(n, f"a number is bound to the wrong unit ({g.split('：', 1)[-1]}); keep each number with the word next to it")
        elif g.startswith(('角色無出處', '引用的角色無出處')):
            add(n, 'the owner/name in your line is not mentioned in this sentence or earlier; use the name from the text')
        elif g.startswith('skip'):
            add(n, 'you wrote skip but the sentence has a number; write the fact')
        elif g.startswith('漏寫'):
            add(n, 'this sentence has a number but you wrote no line for it')
    why = str(e.get('拒答原因') or '')
    if items:
        why = ''
    bad_rows = {(r.get('n'), r.get('行')) for r in rows or [] if r.get('守門')}
    if why.startswith('有字面數沒用到'):
        nums = re.findall('-?\\d+(?:/\\d+)?', why.split('：', 1)[-1])
        for x in nums[:3]:
            hit = [n for n, b in lines if re.search(f"(?<![\\d/]){re.escape(x.lstrip('-'))}(?![\\d/])", b)]
            for n in hit[:2]:
                add(n, f"the number {x.lstrip('-')} is written here but the question's ask does not use it; check whether this fact is linked to the asked amount (same owner/item names as in the ask)")
        add(ask_n, f"the ask does not use {', '.join((n.lstrip('-') for n in nums[:3]))}; make the ask refer to the facts that hold them")
    elif why.startswith('未讀跟所求有關'):
        t = why.split('：', 1)[-1].strip()
        hit = [k for k, s in enumerate(sents, 1) if s.strip() == t or (t and t[:40] in s)]
        for n in hit[:1]:
            add(n, 'this sentence was not read into a usable fact, but the question needs its amount; write it as a fact')
    elif why.startswith('沒有問題句'):
        add(ask_n if ask_n <= len(sents) else len(sents), 'there is no valid ask line for the question; write ask(...) for what is asked, using only numbers in that sentence (usually none: refer to the facts with ? instead)')
    elif why.startswith(('指代找不到', '指代不唯一', '找不到量', '換算單位不符', '單位不符', '資料不足', '缺值')):
        facts = [b for n, b in lines if not b.lstrip().startswith(('ask(', 'unread(')) and (n, b.strip().strip('`')) not in bad_rows]
        msg = {'指代找不到': 'the ask refers to an amount that no fact line has', '指代不唯一': 'the ask refers to an amount that matches more than one fact line', '找不到量': 'the ask needs an amount (owner/item) that no fact gives', '換算單位不符': 'convert(...) is applied to an amount whose unit is not the from-unit', '單位不符': 'the units in the ask do not match', '資料不足': 'the asked amount is not connected to any fact', '缺值': 'a referenced fact has no value'}
        k = next((x for x in msg if why.startswith(x)))
        det = _ascii(why.split('：', 1)[-1])[:120]
        add(ask_n, f"{msg[k]} ({det}). Refer to facts exactly as written: same predicate (e.g. duration(...) for a duration fact, have(...) for a have fact), same owner and item, with ?. Fact lines now: {' | '.join(facts)[:600]}")
    elif why.startswith('解題器'):
        det = _ascii(why)[:80]
        add(ask_n, f"the facts are not enough or contradict each other ({det}); check each sentence's amount is written once, with the right owner/item and time (start/now), and that the ask uses those names")
    elif why and (not items):
        add(ask_n, f'the program could not compute the ask ({_ascii(why)[:160]}); check that the ask refers to the facts by the same predicate, owner and item')
    return [items[k] for k in sorted(items)]

def _概念表():
    p = R.PROMPTS['A']
    i = p.find('Concepts (')
    j = p.find('\n\n', i + 20)
    return p[i:j if j > 0 else i + 4000]

def 指正文字(sents, lines, items):
    ctx = '\n'.join((f'#{k}: {s}' for k, s in enumerate(sents, 1)))
    cur = '\n'.join((f'#{n}: {b}' for n, b in lines))
    fl = []
    for d in items:
        fmt = _格式(d['行'])
        fl.append(f'''Sentence #{d['n']}: "{d['原文']}"\n  your line(s): ''' + (' | '.join(d['行']) or '(none)') + '\n  problem: ' + ' ; '.join(d['問題']) + ('\n  formats: ' + ' ; '.join(fmt) if fmt else ''))
    ns = ', '.join((f"#{d['n']}" for d in items))
    return f'You wrote info sentences (a small predicate language) for a math word problem. A program checked them and found problems in {ns}. Rewrite ONLY the lines of {ns}. Keep every other line as it is (do not output them).\n\n{_概念表()}\n\nProblem sentences:\n{ctx}\n\nAll your current lines:\n{cur}\n\nProblems found:\n' + '\n'.join(fl) + f'\n\nRules: use only numbers written in that sentence; do not compute anything yourself; refer to other facts with ?. Output only the corrected lines, one per line, as  #n: line  (n in {ns}). No explanations.'
_LINE = re.compile('^\\s*#\\s*(\\d+)\\s*[:：]\\s*(.+?)\\s*$')

def 套回(lines, reply, ns):
    got, extra = ({}, [])
    for x in (reply or '').splitlines():
        m = _LINE.match(x.strip().strip('`'))
        if not m:
            continue
        n, b = (int(m.group(1)), m.group(2).strip().strip('`'))
        if n in ns:
            got.setdefault(n, []).append(b if b.endswith('.') else b + '.')
        else:
            extra.append(f'#{n}: {b}')
    if not got:
        return (None, extra)
    out, done = ([], set())
    for n, b in lines:
        if n in got:
            if n not in done:
                out += [(n, x) for x in got[n]]
                done.add(n)
        else:
            out.append((n, b))
    for n in sorted(set(got) - done):
        k = next((i for i, (m, _) in enumerate(out) if m > n), len(out))
        out[k:k] = [(n, x) for x in got[n]]
    return (out, extra)

def _評全(sents, lines):
    reply = '\n'.join((f'#{n}: {b}' for n, b in lines))
    try:
        objs, rows = R.build(sents, reply)
        e = S.evaluate(sents, objs)
    except RecursionError:
        return ({'status': 'refused', 'value': None, '拒答原因': '例外：解析遞迴', 'lines': []}, [], None)
    fix = None
    if e['status'] != 'ok':
        r = M.修補(sents, lines)
        if r['status'] == 'ok':
            fix = r['修補']
            e = {'status': 'ok', 'value': r['value'], '拒答原因': None, 'lines': fix.get('資訊句') or [], 'objs': []}
    return (e, rows, fix)

def _白(x):
    if isinstance(x, dict):
        return R.解析._one(x, True)
    if isinstance(x, list):
        return '[' + ', '.join((_白(y) for y in x)) + ']'
    return {'起': 'start', '現在': 'now', '—': '-', '？': '?'}.get(str(x), str(x))

def 白話(body):
    s = M.讀行(body)
    f = M.完整(s) if s else None
    if not f:
        return body
    c, a = (f['概念'], [_白(x) for x in f['參數']])
    t = {'擁有': lambda: f'{a[0]} has {a[2]} {a[1]}' + (f' (at {a[3]})' if a[3] not in ('-',) else ''), '變化': lambda: f"{a[0]}'s {a[1]} changes by {a[2]}", '移轉': lambda: f'{a[0]} gives {a[3]} {a[2]} to {a[1]}', '速率': lambda: f"{(a[0] if a[0] != '-' else 'each')}: {a[2]} {a[1]} per {a[3]}", '單價': lambda: f'one {a[0]} costs {a[1]} dollars' + (f' per {a[2]}' if a[2] not in ('-',) else ''), '時段': lambda: f'{a[0]} spends {a[2]} {a[3]} on {a[1]}', '數量': lambda: f'amount {a[0]} {a[1]}' + (f' ({a[2]})' if a[2] not in ('-',) else ''), '比較倍': lambda: f'{a[0]} has {a[3]} times as much {a[2]} as {a[1]}', '比較差': lambda: f'{a[0]} has {a[3]} more {a[2]} than {a[1]}', '成本': lambda: f'{a[0]} spends {a[2]} dollars on {a[1]}', '比例份': lambda: f'{a[1]} is {a[2]} of {a[0]}', '購買': lambda: f'{a[0]} buys {a[2]} {a[1]} at {a[3]}'}.get(c)
    try:
        return (t() if t else body.rstrip('.')) + f"   [{body.rstrip('.')}]"
    except Exception:
        return body

def 缺口(sents, lines, e, rows):
    items = 指正(sents, lines, e, rows)
    bad_rows = {(r.get('n'), (r.get('行') or '').strip()) for r in rows or [] if r.get('守門')}
    gaps = []
    for d in items:
        n = d['n']
        mine = [b for m, b in lines if m == n]
        swap = [b for b in mine if (n, b.strip().strip('`')) in bad_rows or (n, b.strip()) in bad_rows]
        is_ask = any((b.lstrip().startswith('ask(') for b in mine)) and (not swap)
        if is_ask:
            swap = [b for b in mine if b.lstrip().startswith('ask(')]
        if not swap and (not mine):
            swap = []
        gaps.append({'n': n, '原文': d['原文'], '換': swap, '留': [b for b in mine if b not in swap], '問句': is_ask, '問題': d['問題']})
    if 句型提問:
        have = {g['n'] for g in gaps}
        for n, s in enumerate(sents, 1):
            if n in have or s.rstrip().endswith('?') or re.search('\\bhow (much|many) (more|less|fewer)\\b', s, re.I):
                continue
            o = [x for x in _句型().標記(s)['開'] if x[0] in 句型問類]
            if not o:
                continue
            mine = [b for m, b in lines if m == n]
            gaps.append({'n': n, '原文': s, '換': mine, '留': [], '問句': False, '問題': [], '句型': o})
    return gaps
句型提問 = True
句型問類 = ('多少比', '倍同', '半同', '同')
_句型模 = {}

def _句型():
    if 'm' not in _句型模:
        sys.path.insert(0, str(HERE.parent / '句法讀題'))
        import 句型標記
        _句型模['m'] = 句型標記
    return _句型模['m']
_句型話 = {'多少比': 'more/fewer/less than WHOM or WHAT', '倍同': 'times as many/much as WHOM or WHAT', '半同': 'half as many/much as WHOM or WHAT', '同': 'the same as WHOM or WHAT'}

def 聚焦文字(sents, lines, gaps):
    gap_n = {g['n'] for g in gaps}
    swapped = {(g['n'], b) for g in gaps for b in g['換']}
    locked = [(n, b) for n, b in lines if (n, b) not in swapped and (not b.lstrip().startswith(('unread(', 'ask('))) and (n not in gap_n or b in next((g['留'] for g in gaps if g['n'] == n)))]
    known = '\n'.join((f'- #{n}: {白話(b)}' for n, b in locked)) or '- (none yet)'
    qs = []
    for g in gaps:
        nums = sorted({x for x in re.findall('\\d[\\d,]*(?:\\.\\d+)?', g['原文'])}, key=lambda s: float(s.replace(',', '')))
        numtxt = f" Numbers written in it: {', '.join(nums)}." if nums else ' It writes no digits.'
        if g.get('句型'):
            nm, w, _ = g['句型'][0]
            cur = ' | '.join(g['換']) or '(no line yet)'
            qs.append(f'''Sentence #{g['n']}: "{g['原文']}" says "{w}" without naming the base: it means {_句型話[nm]}? (usually an amount named earlier). Current line(s): {cur}\n  Reply with only the line(s) for #{g['n']}, naming that base explicitly (e.g. differ(target, base, item, -10) or times(target, base, item, k)).''')
        elif g['問句']:
            qs.append(f'''Sentence #{g['n']} (the question): "{g['原文']}"\n  Still unknown: which known amount (whose what, in which unit) is it asking for, and how do the known facts combine into it? Reply with ONE line #{g['n']}: ask(...) that refers to the known facts exactly as written (same predicate, owner, item) with ?.''')
        else:
            have = f" Already known from it: {'; '.join((白話(b) for b in g['留']))}." if g['留'] else ''
            qs.append(f'''Sentence #{g['n']}: "{g['原文']}"{numtxt}{have}\n  Still unknown: what fact does this sentence add? Reply with only the missing line(s) #{g['n']}: ..., using only the numbers written in this sentence (keep its unit; the program converts units).''')
    ns = ', '.join((f"#{g['n']}" for g in gaps))
    return f'A program is solving a math word problem from small fact lines. Most facts are already confirmed and locked:\n{known}\n\nOnly {ns} still has a gap.\n\n' + '\n'.join(qs) + f'\n\nFormats you may use:\n{_概念表()}\n\nOutput only lines for {ns}, as  #n: line . No explanations.'

def 套回聚焦(lines, reply, gaps):
    ns = {g['n'] for g in gaps}
    got, extra = ({}, [])
    for x in (reply or '').splitlines():
        m = _LINE.match(x.strip().strip('`'))
        if not m:
            continue
        n, b = (int(m.group(1)), m.group(2).strip().strip('`'))
        b = b if b.endswith('.') else b + '.'
        got.setdefault(n, []).append(b) if n in ns else extra.append(f'#{n}: {b}')
    if not got:
        return (None, extra)
    out, done = ([], set())
    by = {g['n']: g for g in gaps}
    for n, b in lines:
        if n in got:
            if b in by[n]['換']:
                if n not in done:
                    out += [(n, x) for x in got[n] if x not in by[n]['留']]
                    done.add(n)
                continue
            out.append((n, b))
            if n not in done and (not by[n]['換']):
                pass
        else:
            out.append((n, b))
    for n in sorted(set(got) - done):
        k = max((i + 1 for i, (m, _) in enumerate(out) if m <= n), default=0)
        out[k:k] = [(n, x) for x in got[n] if x not in by[n]['留']]
    return (out, extra)

def 回饋修正(sents, lines, 來回次數=None, 模型=None, 模式='指正', 判官=None, 說法=None, 改法=None, 讀題提示=None, 前置修補=None, 範例庫=None, 題號=None):
    if 判官 is not None or 說法 is not None or 改法 is not None:
        return 回話迴圈(sents, lines, 判官=判官 or '寬', 說法=說法 or 預設說法, 改法=改法 or '整張', 來回=來回次數預設() if 來回次數 is None else 來回次數, 模型=模型, 讀題提示=讀題提示, 前置修補=True if 前置修補 is None else 前置修補, 範例庫=範例庫, 題號=題號)
    if 模式 == '聚焦':
        return _聚焦修正(sents, lines, 來回次數, 模型)
    N = 來回次數預設() if 來回次數 is None else 來回次數
    lines = [(int(n), b) for n, b in lines if b]
    e, rows, fix = _評全(sents, lines)
    hist = [{'回合': 0, 'status': e['status'], 'value': e.get('value'), '拒答原因': e.get('拒答原因'), '修補': fix, 'lines': lines}]
    cur = lines
    for k in range(1, N + 1):
        if e['status'] == 'ok':
            break
        items = 指正(sents, cur, e, rows)
        if not items:
            hist.append({'回合': k, 'status': 'refused', '拒答原因': '產生不出指正', '停': True})
            break
        prompt = 指正文字(sents, cur, items)
        reply = 叫模型(prompt, 模型)
        if not (reply or '').strip() and (not callable(模型)):
            reply = 叫模型(prompt, 模型)
        new, extra = 套回(cur, reply, {d['n'] for d in items})
        h = {'回合': k, '指正': items, '提示字數': len(prompt), '回覆': reply, '越界行': extra}
        if new is None:
            h.update(status='refused', value=None, 拒答原因='模型沒回可用的行（' + (e.get('拒答原因') or '') + '）', lines=cur)
            hist.append(h)
            continue
        cur = new
        e, rows, fix = _評全(sents, cur)
        h.update(status=e['status'], value=e.get('value'), 拒答原因=e.get('拒答原因'), 修補=fix, lines=cur)
        hist.append(h)
    last_ok = next((h for h in reversed(hist) if h.get('status') == 'ok'), None)
    vals = {str(h['value']) for h in hist if h.get('status') == 'ok'}
    return {'status': 'ok' if last_ok else 'refused', 'value': last_ok['value'] if last_ok else None, '回合': hist, '用到回合': last_ok['回合'] if last_ok else None, '答值不一致': len(vals) > 1}

def _聚焦修正(sents, lines, 來回次數=None, 模型=None):
    N = 來回次數預設() if 來回次數 is None else 來回次數
    lines = [(int(n), b) for n, b in lines if b]
    e, rows, fix = _評全(sents, lines)
    hist = [{'回合': 0, 'status': e['status'], 'value': e.get('value'), '拒答原因': e.get('拒答原因'), '修補': fix, 'lines': lines}]
    cur = lines
    for k in range(1, N + 1):
        if e['status'] == 'ok':
            break
        gaps = 缺口(sents, cur, e, rows)
        if not gaps:
            hist.append({'回合': k, 'status': 'refused', '拒答原因': '推不出缺口', '停': True})
            break
        prompt = 聚焦文字(sents, cur, gaps)
        reply = 叫模型(prompt, 模型)
        if not (reply or '').strip() and (not callable(模型)):
            reply = 叫模型(prompt, 模型)
        new, extra = 套回聚焦(cur, reply, gaps)
        h = {'回合': k, '缺口': gaps, '提示': prompt, '提示字數': len(prompt), '回覆': reply, '越界行': extra, '用到句型問題': any((g.get('句型') for g in gaps))}
        if new is None:
            h.update(status='refused', value=None, 拒答原因='模型沒回可用的行', lines=cur)
            hist.append(h)
            continue
        cur = new
        e, rows, fix = _評全(sents, cur)
        h.update(status=e['status'], value=e.get('value'), 拒答原因=e.get('拒答原因'), 修補=fix, lines=cur)
        hist.append(h)
    last_ok = next((h for h in reversed(hist) if h.get('status') == 'ok'), None)
    return {'status': 'ok' if last_ok else 'refused', 'value': last_ok['value'] if last_ok else None, '回合': hist, '用到回合': last_ok['回合'] if last_ok else None}

def 第k回合(res, k):
    hs = [h for h in res['回合'] if h['回合'] <= k]
    h = hs[-1]
    return (h.get('status'), h.get('value')) if h.get('status') == 'ok' else ('refused', None)
預設說法 = ('拒因', '白話')
說法零件 = ('定位', '拒因', '格式', '白話', '範例', '聚焦')
_G = HERE.parent
_模 = {}

def _分層():
    if 'C' not in _模:
        sys.path.insert(0, str(_G))
        from 分層 import 轉換層 as C
        import 解析 as J
        _模['C'], _模['J'] = (C, J)
    return (_模['C'], _模['J'])

def _判讀題():
    if 'P' not in _模:
        sys.path.insert(0, str(_G / '讀題統合v2_視窗Claude' / '經驗庫'))
        import 判讀題 as P
        _模['P'] = P
    return _模['P']

def 安全回饋(reason):
    m = re.match('式子裡的數 (\\S+) 題目裡找不到', str(reason or ''))
    if m:
        return f'The number {m.group(1)} in your ask/equation is not written in the problem; it looks computed by you. Use only numbers from the text and let the program do the arithmetic (refer to facts with ?).'
    try:
        return _判讀題().回饋(reason)
    except Exception:
        return 'The program could not use this reading: ' + str(reason).replace('{', '(').replace('}', ')')

def 成文(sents, lines):
    return '\n'.join((f'''{(b if b.endswith('.') else b + '.')} "{(sents[n - 1] if 1 <= n <= len(sents) else '')}" #{n}''' for n, b in lines))
_卡行 = re.compile('\\s*(.*?\\)\\.?)\\s*(?:".*")?\\s*(?:#(\\d+))?\\s*$')

def 解卡(文):
    out = []
    for x in str(文 or '').splitlines():
        m = _LINE.match(x.strip().strip('`'))
        if m:
            b = m.group(2).strip().strip('`')
            out.append((int(m.group(1)), b if b.endswith('.') else b + '.'))
            continue
        if not re.match('\\s*[a-z_]+\\(', x):
            continue
        m = _卡行.match(x.strip())
        if m and m.group(2):
            b = m.group(1)
            out.append((int(m.group(2)), b if b.endswith('.') else b + '.'))
    return out

def _雜湊(paths):
    h = hashlib.sha1()
    for p in sorted(paths, key=lambda p: p.name):
        h.update(p.name.encode('utf-8'))
        h.update(p.read_bytes())
    return h.hexdigest()[:12]

def 判官版本(名):
    if callable(名):
        return f"自訂:{getattr(名, '__name__', '函式')}"
    if 名 == '嚴':
        fs = [HERE / x for x in ('程式腦.py', '解析.py', '讀法修補.py', '讀題_LLM.py', '缺一塊全掃.py', '回饋修正.py')]
        return f'嚴:資訊句_評全@{_雜湊([p for p in fs if p.exists()])}'
    fs = [p for p in (_G / '分層').glob('*.py') if not p.name.startswith('測試')] + [HERE / '解析.py']
    return f'{名}:分層核心@{_雜湊(fs)}'

def _分層判(開名, 用題文):

    def 判(sents, 文):
        C, J = _分層()
        ls = [l.strip() for l in str(文 or '').splitlines() if re.match('\\s*[a-z_]+\\(', l)]
        if not ls and 解卡(文):
            ls = 成文(sents, 解卡(文)).splitlines()
        try:
            ps = J.parse(ls) if ls else []
        except Exception:
            ps = []
        if not ps:
            a = {'status': '拒', 'value': None, 'reason': '沒有可解析的行'}
        else:
            try:
                a = C.答(ps, 開=C.寬 if 開名 == '寬' else C.預設開, 題文=' '.join(sents) if 用題文 else None)
            except Exception as ex:
                a = {'status': '拒', 'value': None, 'reason': f'例外 {type(ex).__name__}'}
        if a['status'] == 'ok':
            return {'status': 'ok', 'value': a.get('value'), '拒因': None, '拒因英': None, '定位': []}
        why = str(a.get('reason') or '')
        英 = 安全回饋(why)
        lines = 解卡(文)
        定位 = [{'n': n, '原文': sents[n - 1], '行': [b for m, b in lines if m == n], '問題': [英]} for n in dict.fromkeys((int(x) for x in re.findall('第\\s*(\\d+)\\s*句', why))) if 1 <= n <= len(sents)]
        return {'status': 'refused', 'value': None, '拒因': why, '拒因英': 英, '定位': 定位}
    return 判

def _嚴判(sents, 文):
    lines = 解卡(文)
    try:
        e, rows, fix = _評全(sents, lines)
    except Exception as ex:
        return {'status': 'refused', 'value': None, '拒因': f'例外 {type(ex).__name__}', '拒因英': 'The program could not read these lines.', '定位': []}
    if e['status'] == 'ok':
        return {'status': 'ok', 'value': e.get('value'), '拒因': None, '拒因英': None, '定位': [], '修補': fix}
    items = 指正(sents, lines, e, rows)
    英 = 'The program refused this reading. ' + ' '.join((f"#{d['n']}: {d['問題'][0]}" for d in items[:3])) if items else 'The program could not compute the ask (' + (_ascii(e.get('拒答原因')) or 'no details') + ').'
    return {'status': 'refused', 'value': None, '拒因': str(e.get('拒答原因') or ''), '拒因英': 英[:900], '定位': items}
判官表 = {'寬': _分層判('寬', False), '寬出處': _分層判('寬', True), '分層嚴': _分層判('嚴', True), '嚴': _嚴判}

def 取判官(判官):
    if callable(判官):
        return 判官
    if 判官 not in 判官表:
        raise ValueError(f"判官要是 {'／'.join(判官表)} 或函式，收到 {判官!r}")
    return 判官表[判官]

def 白話段(文):
    out = []
    for n, b in 解卡(文):
        try:
            out.append(f'  #{n}: ' + 白話(b))
        except Exception:
            out.append(f'  #{n}: {b}')
    return 'What the program understood from your lines:\n' + '\n'.join(out)

def 回話文字(sents, 文, j, 說法=預設說法, 範例庫=None, 題號=None):
    bad = [x for x in 說法 if x not in 說法零件]
    if bad:
        raise ValueError(f'說法零件只有 {說法零件}，收到 {bad}')
    lines = 解卡(文)
    定位 = j.get('定位') or []
    parts = []
    if '定位' in 說法:
        for d in 定位:
            t = f'''Sentence #{d['n']}: "{d['原文']}"\n  your line(s): ''' + (' | '.join(d['行']) or '(none)') + '\n  problem: ' + ' ; '.join(d['問題'])
            if '格式' in 說法 and _格式(d['行']):
                t += '\n  formats: ' + ' ; '.join(_格式(d['行']))
            parts.append(t)
    if '拒因' in 說法:
        parts.append('Program check: ' + (j.get('拒因英') or 'The program could not use these lines.'))
    if '格式' in 說法 and '定位' not in 說法:
        fmt = _格式([b for _, b in lines])
        if fmt:
            parts.append('Formats of the concepts you used: ' + ' ; '.join(fmt))
    if '白話' in 說法:
        parts.append(白話段(文))
    if '範例' in 說法 and 範例庫 is not None:
        ns = [d['n'] for d in 定位] or [n for n, s in enumerate(sents, 1) if not s.rstrip().endswith('?')]
        ex = []
        for n in ns[:3]:
            for e in 範例庫.查(sents[n - 1], k=2, 排除題號=題號):
                ex.append(f'''  "{e['原句']}" -> ''' + ' | '.join(e['讀法']))
        if ex:
            parts.append('Similar sentences that were read correctly before:\n' + '\n'.join(ex))
    if '聚焦' in 說法:
        gap = {d['n'] for d in 定位}
        locked = [(n, b) for n, b in lines if n not in gap and (not b.lstrip().startswith(('ask(', 'unread(')))]
        parts.append('These facts look fine; keep them:\n' + ('\n'.join((f'  #{n}: {白話(b)}' for n, b in locked)) or '  (none)') + ('\nOnly ' + ', '.join((f'#{n}' for n in sorted(gap))) + ' still has a gap: what fact or ask is missing there?' if gap else ''))
    return '\n'.join(parts)

def 整張提示(原prompt, 文, 話):
    return 原prompt + '\n\n---\nYour previous answer for the problem above:\n' + 文.strip() + '\n\nA program read your lines and reports:\n' + 話 + '\n\nRewrite the WHOLE answer for this problem: same line format (one fact per line, ending with the quoted source sentence and #n), same concepts, exactly one ask(...). Fix the problems pointed out; keep lines that were fine. Use only numbers written in the text. Output only the lines.'

def 回話迴圈(sents, 卡, *, 判官='寬', 說法=預設說法, 改法='整張', 來回=1, 模型=None, 前置修補=True, 讀題提示=None, 範例庫=None, 題號=None):
    if 改法 not in ('整張', '指出句'):
        raise ValueError(f'改法要是 整張／指出句，收到 {改法!r}')
    if R is None:
        setup()
    J = 取判官(判官)
    名 = 判官 if isinstance(判官, str) else 判官版本(判官)
    文 = 卡 if isinstance(卡, str) else 成文(sents, [(int(n), b) for n, b in 卡 if b])
    原prompt = 讀題提示 or R.PROMPTS['A'] + '\n\n' + R.user_msg(sents)
    j = J(sents, 文)
    hist = [{'回合': 0, 'status': j['status'], 'value': j.get('value'), '拒因': j.get('拒因'), '卡': 文}]
    if j['status'] != 'ok' and 前置修補 and (判官 != '嚴') and 解卡(文):
        try:
            r = M.修補(sents, 解卡(文))
        except Exception:
            r = {'status': '例外'}
        if r['status'] == 'ok':
            文2 = 成文(sents, r['修補']['lines'])
            j2 = J(sents, 文2)
            hist.append({'回合': 0, '前置修補': r['修補']['動作'], 'status': j2['status'], 'value': j2.get('value'), '拒因': j2.get('拒因'), '卡': 文2})
            if j2['status'] == 'ok':
                文, j = (文2, j2)
    for k in range(1, 來回 + 1):
        if j['status'] == 'ok':
            break
        h = {'回合': k, '拒因': j.get('拒因'), '定位': j.get('定位')}
        if 改法 == '指出句':
            items = j.get('定位') or []
            if not items:
                h.update(status='refused', value=None, 拒因='判官沒給定位（指出句改法要定位）', 停=True)
                hist.append(h)
                break
            cur = 解卡(文)
            prompt = 指正文字(sents, cur, items)
            extra_parts = tuple((x for x in 說法 if x in ('白話', '範例', '聚焦')))
            if extra_parts:
                prompt += '\n\nMore from the program:\n' + 回話文字(sents, 文, j, extra_parts, 範例庫, 題號)
            h['回話'] = prompt
            reply = 叫模型(prompt, 模型)
            new, extra = 套回(cur, reply, {d['n'] for d in items})
            新文 = 成文(sents, new) if new is not None else None
            h.update(回覆=reply, 越界行=extra)
        else:
            話 = 回話文字(sents, 文, j, 說法, 範例庫, 題號)
            prompt = 整張提示(原prompt, 文, 話)
            h['回話'] = 話
            reply = 叫模型(prompt, 模型)
            新文 = reply if (reply or '').strip() else None
            h.update(回覆=reply, 越界行=[])
        h['提示字數'] = len(prompt)
        if 新文 is None:
            h.update(status='refused', value=None, 拒因='模型沒回可用的行（' + str(j.get('拒因') or '') + '）', 卡=文)
            hist.append(h)
            continue
        文 = 新文
        j = J(sents, 文)
        h.update(status=j['status'], value=j.get('value'), 判後拒因=j.get('拒因'), 卡=文)
        hist.append(h)
    return {'status': j['status'], 'value': j.get('value'), '拒因': j.get('拒因'), '判官': 名, '判官版本': 判官版本(判官), '說法': list(說法), '改法': 改法, '卡': 文, 'lines': 解卡(文), '回合': hist, '用到回合': next((h['回合'] for h in reversed(hist) if h.get('status') == 'ok'), None) if j['status'] == 'ok' else None}
_NUM = re.compile('\\d+\\s*/\\s*\\d+|\\d[\\d,]*(?:\\.\\d+)?')
_INT = re.compile('(?<![\\w.:/,-])(?:\\d{1,3}(?:,\\d{3})+|\\d+)(?!(?:st|nd|rd|th)\\b|[\\__internal__/d)')

def _fs(n):
    return str(n.numerator) if n.denominator == 1 else f'{n.numerator}/{n.denominator}'

def 換數字(q, rng):
    allnums = set()
    for m in _NUM.findall(q):
        try:
            allnums.add(Fraction(m.replace(',', '').replace(' ', '').rstrip('.')))
        except (ValueError, ZeroDivisionError):
            pass
    mp = {}
    for m in _INT.finditer(q):
        v = Fraction(m.group(0).replace(',', ''))
        if v in mp:
            continue
        pct = bool(re.match('\\s*(%|percent)', q[m.end():m.end() + 9], re.I)) and v < 100
        n = int(v)
        for _ in range(50):
            if pct:
                x = rng.choice([y for y in range(5, 100, 5) if y != n])
            elif n <= 10:
                x = rng.randint(2, 12)
            else:
                x = rng.randint(max(2, int(n * 0.5)), int(n * 1.5) + 2)
            if x != n and Fraction(x) not in allnums | set(mp.values()):
                break
        mp[v] = Fraction(x)
    return (_INT.sub(lambda m: _fs(mp[Fraction(m.group(0).replace(',', ''))]), q), mp)

def 變形(q, ref_lines, rng, tries=5):
    """失敗回 {"失敗": 原因}。讀法沒用到的原文數（干擾數、讀法寫成別的形式）：第一輪全換，換不進讀法就改成「只換讀法用到的數」
    （沒用到的數留原值，不影響標答），記 部分換。"""
    sys.path.insert(0, str(HERE / '變形題'))
    import 變形題工廠 as FAC
    why = Counter()
    for k in range(tries * 2):
        nq, mp = 換數字(q, rng)
        if not mp:
            return {'失敗': '題目沒有可換的阿拉伯整數'}
        part = False
        try:
            objs0 = R.解析.parse(ref_lines)
            objs, used = FAC.sub_objs(objs0, mp)
            if not set(mp) <= used:
                if k < tries:
                    why['有數換不進讀法'] += 1
                    continue
                keep = {x: y for x, y in mp.items() if x in used}
                if not keep:
                    why['讀法沒用到任何可換的數'] += 1
                    continue
                mp, part = (keep, True)
                nq = _INT.sub(lambda m: _fs(mp.get(Fraction(m.group(0).replace(',', '')), Fraction(m.group(0).replace(',', '')))), q)
                objs, used = FAC.sub_objs(objs0, mp)
            r = B.solve(objs)
        except Exception as e:
            why[f'例外 {type(e).__name__}'] += 1
            continue
        if r['status'] != 'ok':
            why['程式腦算不出新題'] += 1
            continue
        v = Fraction(r['value'])
        if v.denominator == 1 and v > 0:
            return {'q': nq, 'map': {str(x): str(y) for x, y in mp.items()}, '標答': str(v), '部分換': part}
        why['新答案不是正整數'] += 1
    return {'失敗': '；'.join((f'{x}×{n}' for x, n in why.most_common()))}

def 模型讀題(sents, 模型=None):
    prompt = R.PROMPTS['A'] + '\n\n' + R.user_msg(sents)
    t = 叫模型(prompt, 模型, max_tokens=1500)
    rows = R.last_attempt(t)
    out = []
    for x in rows:
        m = R.LINE_RE.match(x)
        if m:
            out.append((int(m.group(1)), m.group(2).strip().strip('`')))
    return (out, t)

def _載B():
    items = M.量B()
    return {p: (sents, M.從rows(x['rows']), q) for p, (sents, x, q) in items.items()}

def _載A(n, seed=20261127):
    import pickle
    import 範圍守門
    PR = pickle.loads(S.PKL.read_bytes())
    ids = sorted((p for p, P in PR.items() if 範圍守門.可用(p, P['q']) and P['基準']['寬']['status'] != 'ok'), key=lambda s: int(s.split('-')[-1]))
    random.Random(seed).shuffle(ids)
    out = {}
    for p in ids:
        P = PR[p]
        for src in ('v7', 'v5', '視窗DeepSeek'):
            x = (P['源'].get(src) or {}).get('A')
            if x is not None and S.real(x):
                out[p] = (P['句'], M.從rows(x['rows']), P['q'], src)
                break
        if len(out) >= n:
            break
    return out

def cmd_量(a):
    setup()
    OUTD.mkdir(parents=True, exist_ok=True)
    呼叫['上限'] = a.上限
    N = 3
    batches = {'B': _載B(), 'A': _載A(a.A題)}
    res = {b: {} for b in batches}
    state = {}
    for b, items in batches.items():
        for p, it in items.items():
            sents, lines = (it[0], it[1])
            e, rows, fix = _評全(sents, lines)
            state[b, p] = {'sents': sents, 'cur': lines, 'e': e, 'rows': rows, 'hist': [{'回合': 0, 'status': e['status'], 'value': e.get('value'), '拒答原因': e.get('拒答原因'), '修補': fix, 'lines': lines}]}
    保留 = a.變形保留
    呼叫['上限'] = a.上限 - 保留

    def one_round(key, k):
        st = state[key]
        if st['e']['status'] == 'ok' or st.get('停'):
            return
        items = 指正(st['sents'], st['cur'], st['e'], st['rows'])
        if not items:
            st['停'] = True
            st['hist'].append({'回合': k, 'status': 'refused', '拒答原因': '產生不出指正'})
            return
        prompt = 指正文字(st['sents'], st['cur'], items)
        reply = 叫模型(prompt)
        if not (reply or '').strip():
            reply = 叫模型(prompt)
        new, extra = 套回(st['cur'], reply, {d['n'] for d in items})
        h = {'回合': k, '指正': items, '提示字數': len(prompt), '回覆': reply, '越界行': extra}
        if new is None:
            h.update(status='refused', value=None, 拒答原因='模型沒回可用的行')
        else:
            st['cur'] = new
            st['e'], st['rows'], fix = _評全(st['sents'], new)
            h.update(status=st['e']['status'], value=st['e'].get('value'), 拒答原因=st['e'].get('拒答原因'), 修補=fix, lines=new)
        st['hist'].append(h)
    calls_at = {0: 0}
    for k in range(1, N + 1):
        todo = [key for key, st in state.items() if st['e']['status'] != 'ok' and (not st.get('停'))]
        room = (a.上限 - 保留 - 呼叫['次']) // 2
        todo = todo[:max(0, room)]
        print(f'回合 {k}：{len(todo)} 題', flush=True)
        with cf.ThreadPoolExecutor(a.並行) as ex:
            list(ex.map(lambda key: _safe(one_round, key, k), todo))
        calls_at[k] = 呼叫['次']
        print(f"  累計呼叫 {呼叫['次']}（失敗 {呼叫['失敗']}）", flush=True)
    gold = S.X.load_gold()
    out = {'作者': WHO, '日期': '2026-11-27', '模型': 預設模型, '批': {}, '累計呼叫': calls_at}
    rescued = []
    for b in batches:
        tab = {}
        for k in range(N + 1):
            c = Counter()
            for (bb, p), st in state.items():
                if bb != b:
                    continue
                hs = [h for h in st['hist'] if h['回合'] <= k]
                h = next((x for x in reversed(hs) if x.get('status') == 'ok'), None)
                c['對' if h and S.judge(h['value'], gold[p]) == '對' else '錯' if h else '拒'] += 1
            tab[f'N={k}'] = dict(c)
        ids = {}
        for (bb, p), st in state.items():
            if bb != b:
                continue
            j0 = st['hist'][0]
            j0 = S.judge(j0['value'], gold[p]) if j0['status'] == 'ok' else '拒'
            h = next((x for x in reversed(st['hist']) if x.get('status') == 'ok'), None)
            jn = S.judge(h['value'], gold[p]) if h else '拒'
            if j0 != jn:
                ids.setdefault(f'{j0}→{jn}', []).append(p)
                if j0 == '拒' and jn == '對' and (h['回合'] > 0):
                    rescued.append((b, p, h))
                    sys.path.insert(0, str(HERE / '校正卡'))
                    import 校正卡
                    校正卡.自動登記(p, st['hist'][0]['lines'], h['lines'], f'#350 回饋修正 批{b}', '小模型＋回饋修正', '#350回饋修正')
            vals = {str(x['value']) for x in st['hist'] if x.get('status') == 'ok'}
            if len(vals) > 1:
                ids.setdefault('回合間答值不一致', []).append(p)
        out['批'][b] = {'題數': len(batches[b]), '每回合': tab, '變化題號': {k: sorted(v) for k, v in ids.items()}}
    rng = random.Random(20261127)
    var = []
    呼叫['上限'] = a.上限
    for b, p, h in rescued:
        it = batches[b][p]
        q = it[2]
        ref = _評全(state[b, p]['sents'], h['lines'])[0].get('lines') or [] if h.get('lines') else []
        v = 變形(q, ref, rng) if ref else {'失敗': '沒有參考讀法'}
        if '失敗' in v:
            var.append({'批': b, '題號': p, '判': '換不出', '原因': v['失敗']})
            continue
        try:
            sents2 = R.sentences(v['q'])
            lines2, raw = 模型讀題(sents2)
            r2 = 回饋修正(sents2, lines2, 來回次數=N)
        except 超過上限:
            var.append({'批': b, '題號': p, '判': '額度用完'})
            continue
        j = S.judge(r2['value'], v['標答']) if r2['status'] == 'ok' else '拒'
        var.append({'批': b, '題號': p, '換數字題': v['q'], '對位': v['map'], '新標答': v['標答'], '新答': r2['value'], '用到回合': r2['用到回合'], '判': j})
    vc = Counter((x['判'] for x in var))
    out['換數字重跑'] = {'救回題數': len(rescued), '統計': dict(vc), '換數字還對比例': f"{vc['對']}/{len(var)}" if var else None, '題': var}
    out['總呼叫'] = 呼叫['次']
    out['呼叫失敗'] = 呼叫['失敗']
    exs = []
    for b, p, h in rescued[:6]:
        st = state[b, p]
        fb = next((x for x in st['hist'] if x['回合'] == h['回合']))
        exs.append({'批': b, '題號': p, '原文': batches[b][p][2], '原讀法': [x for _, x in batches[b][p][1]], '第0回合拒因': st['hist'][0]['拒答原因'], '程式指正': fb.get('指正'), '模型改後': fb.get('回覆'), '程式腦答': h['value'], '標答': gold[p], '判': S.judge(h['value'], gold[p]), '回合': h['回合']})
    out['例'] = exs
    detail = {f'{b}|{p}': st['hist'] for (b, p), st in state.items() if len(st['hist']) > 1}
    (OUTD / '逐題.json').write_text(json.dumps(detail, ensure_ascii=False, default=str), encoding='utf-8')
    (OUTD / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: out[k] for k in ('批', '累計呼叫', '總呼叫')}, ensure_ascii=False, default=str)[:3000])
    print('換數字', out['換數字重跑']['統計'], out['換數字重跑']['換數字還對比例'])

def cmd_換數字(a):
    import pickle
    setup()
    呼叫['上限'] = a.上限
    res = json.loads((OUTD / 'result.json').read_text(encoding='utf-8'))
    det = json.loads((OUTD / '逐題.json').read_text(encoding='utf-8'))
    PR = pickle.loads(S.PKL.read_bytes())
    N = 來回次數預設()
    rescued = []
    for b, v in res['批'].items():
        for p in v['變化題號'].get('拒→對', []):
            hist = det.get(f'{b}|{p}') or []
            h = next((x for x in reversed(hist) if x.get('status') == 'ok'), None)
            if h and h['回合'] > 0:
                rescued.append((b, p, h))
    rng = random.Random(a.種子)
    jobs = []
    for b, p, h in rescued:
        P = PR[p]
        lines = [(int(n), x) for n, x in h['lines']]
        ref = _評全(P['句'], lines)[0].get('lines') or []
        jobs.append({'批': b, '題號': p, '型': '原題對照', 'q': P['q'], '標答': None})
        for i in range(a.份):
            v = 變形(P['q'], ref, rng) if ref else {'失敗': '沒有參考讀法'}
            if '失敗' in v:
                jobs.append({'批': b, '題號': p, '型': f'變形{i + 1}', '判': '換不出', '原因': v['失敗']})
                if v['失敗'].startswith('題目沒有'):
                    break
                continue
            jobs.append({'批': b, '題號': p, '型': f'變形{i + 1}', 'q': v['q'], '標答': v['標答'], '對位': v['map'], '部分換': v['部分換']})
    gold = S.X.load_gold()

    def run(j):
        if 'q' not in j:
            return j
        try:
            sents = R.sentences(j['q'])
            lines, raw = 模型讀題(sents)
            r = 回饋修正(sents, lines, 來回次數=N)
        except 超過上限:
            return dict(j, 判='額度用完')
        g = j['標答'] or gold[j['題號']]
        per = {}
        for k in range(N + 1):
            st, val = 第k回合(r, k)
            per[f'N={k}'] = S.judge(val, g) if st == 'ok' else '拒'
        return dict(j, 標答=g, 新答=r['value'], 用到回合=r['用到回合'], 每回合=per, 判=per[f'N={N}'], 讀法=[x for _, x in lines], 回合=[{kk: h.get(kk) for kk in ('回合', 'status', 'value', '拒答原因', '回覆')} for h in r['回合']])
    with cf.ThreadPoolExecutor(a.並行) as ex:
        done = list(ex.map(run, jobs))
    stat = {}
    for t in ('原題對照', '變形'):
        xs = [x for x in done if x['型'].startswith(t)]
        c = Counter((x['判'] for x in xs))
        per = {f'N={k}': dict(Counter((x['每回合'][f'N={k}'] for x in xs if '每回合' in x))) for k in range(N + 1)}
        stat[t] = {'件數': len(xs), '統計': dict(c), '每回合': per}
    v_ok = [x for x in done if x['型'].startswith('變形') and '每回合' in x]
    by_p = {}
    for x in v_ok:
        by_p.setdefault(x['題號'], []).append(x['判'] == '對')
    sys.path.insert(0, str(HERE / '校正卡'))
    import 校正卡
    for b, p, h in rescued:
        校正卡.自動補變形(p, h['lines'], [x['判'] for x in v_ok if x['題號'] == p], '#350 回饋修正 換數字')
    res['換數字重跑'] = {'說明': f'救回 {len(rescued)} 題，每題 {a.份} 個程式換數字變形（a 型：只換阿拉伯整數；標答＝救回那題最後答對的資訊句照同一對位換數、程式腦重算；讀法沒用到的數第二輪起不換＝部分換）＋1 個原題對照，全部由 {預設模型} 從零讀 v7 提示再回饋修正（來回 {N}）。原讀題模型（Qwen／DeepSeek）沒用：ZeroGPU 今日已超 1,500 秒、DeepSeek 付費。', '救回題數': len(rescued), '統計': stat, '換數字還對比例（變形件）': f"{sum((x['判'] == '對' for x in v_ok))}/{len(v_ok)}", '至少一個變形對的題': f'{sum((any(v) for v in by_p.values()))}/{len(by_p)}', '換不出': [{k: x[k] for k in ('批', '題號', '型', '原因')} for x in done if x.get('判') == '換不出'], '題': done, '呼叫': 呼叫['次'], '呼叫失敗': 呼叫['失敗']}
    (OUTD / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in res['換數字重跑'].items() if k not in ('題',)}, ensure_ascii=False, default=str)[:4000])

def _safe(fn, *a):
    try:
        return fn(*a)
    except 超過上限:
        return None
    except Exception as e:
        print('例外', a[0], type(e).__name__, str(e)[:200], flush=True)
if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    q = sp.add_parser('量')
    q.add_argument('--A題', type=int, default=300)
    q.add_argument('--上限', type=int, default=1200)
    q.add_argument('--變形保留', type=int, default=150)
    q.add_argument('--並行', type=int, default=6)
    w = sp.add_parser('換數字')
    w.add_argument('--上限', type=int, default=400)
    w.add_argument('--份', type=int, default=3)
    w.add_argument('--種子', type=int, default=20261127)
    w.add_argument('--並行', type=int, default=6)
    a = ap.parse_args()
    (cmd_量 if a.cmd == '量' else cmd_換數字)(a)
