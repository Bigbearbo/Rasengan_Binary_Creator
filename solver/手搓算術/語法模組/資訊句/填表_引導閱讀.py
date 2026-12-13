# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ZeroGPU')
import 填表讀題 as T
import 填表_選擇題 as C
import 填表第2輪 as P2
LOG = T.OUTD / '引導閱讀_回覆.json'
OUT = T.OUTD / 'result_引導閱讀.json'
TOK_FRAG, TOK_OPT = (20, 20)
PRON = {'he', 'she', 'they', 'him', 'her', 'his', 'their', 'them', 'it', 'its', 'i', 'we', 'you'}
CMP = [('more than', '\\bmore\\b|\\bextra\\b|\\bolder\\b|\\btaller\\b|\\blonger\\b'), ('less than', '\\bless\\b|\\bfewer\\b|\\byounger\\b|\\bshorter\\b'), ('times', '\\btimes\\b|\\btwice\\b|\\bdouble\\b|\\btriple\\b|\\bas many\\b|\\bas much\\b'), ('part', '\\bhalf\\b|%|\\bpercent\\b|\\bthirds?\\b|\\bquarters?\\b|\\bfourths?\\b|\\bfifths?\\b|\\bsixths?\\b|\\btenths?\\b')]
GEMINI_FIX = {'train-2030#r1': '21/2', 'train-2030#r2': '7', 'train-4925#r2': '70', 'train-439#r1': '56'}
GEMINI_DROP = {'train-1153#r1', 'train-1153#r2'}

def _norm(s):
    return re.sub('\\s+', ' ', re.sub('[\\"“”\'.,!?;:]', ' ', (s or '').lower())).strip()

def _frag(ans, text):
    a = _norm((ans or '').split('\n')[0].replace('Answer', ''))
    a = re.sub('^(the|a|an)\\s+', '', a)
    return a if a and len(a) <= 80 and (a in _norm(text)) else None

def _letter(ans, n):
    m = re.search('\\b([A-F])\\b', (ans or '').strip().upper()[:10])
    if not m:
        return None
    i = 'ABCDEF'.index(m.group(1))
    return i if i < n else None
OTHER = "Other: none of these fits. Write Other: and a short answer in the passage's words"
ASKTAIL = '\nAnswer with one letter, or write Other: and a short answer.\nAnswer:'

def _opts_text(descs):
    descs = list(descs)
    return '\n'.join((f"{'ABCDEF'[i]}. {d}" for i, d in enumerate(descs + [OTHER])))

def _pick(ans, opts):
    a = (ans or '').strip()
    m = re.search('other\\s*[:：]\\s*(.+)', a, re.I | re.S)
    if m:
        return (None, '其他', m.group(1).split('\n')[0].strip() or None)
    i = _letter(a, len(opts) + 1)
    if i is None:
        return (None, False, None)
    if i == len(opts):
        return (None, '其他', None)
    return (opts[i], True, None)

def _other_when(s):
    s = (s or '').lower()
    if re.search('\\b(start|begin\\w*|first|original\\w*|initial\\w*)\\b', s):
        return 'start'
    if re.search('\\b(now|end|left|after|remain\\w*|final\\w*)\\b', s):
        return 'now'
    return None

def 型別(qtext, rel):
    q = (qtext or '').lower()
    r = rel or ''
    if re.search('\\b(each|per|equally|share|shared|split)\\b', q) and (not re.search('\\bsplit\\b|/|\\bper\\b', r)):
        return False
    if re.search('\\b(left|remain\\w*)\\b', q) and (not re.search('\\b(left of|diff of)\\b', r)):
        return False
    return True
CACHE = T.OUTD / '引導閱讀_快取.json'
REPLAY = False
PROG2 = False
MISS = Counter()
V3 = True
ASKTAIL3 = '\nReply with one line only: one letter, or Other: and a short answer.\nAnswer:'
EVENT_ACT = {'gives', 'gets', 'spends', 'sells', 'loses', 'takes', 'earns', 'costs'}
SUBJ_PRON = {'he', 'she', 'they', 'i', 'we', 'you'}
POSS_PRON = {'her', 'his', 'their', 'my', 'our', 'your'}

def _subj_pron(text):
    ws = re.findall('[A-Za-z]+', text)
    if not ws or ws[0].lower() not in SUBJ_PRON:
        return None
    return ws[0].lower()
PLACE = {'washington', 'dc', 'city', 'york', 'county', 'state', 'park', 'street', 'avenue', 'mall', 'school', 'university', 'college', 'zoo', 'museum', 'beach', 'lake', 'river', 'mountain', 'island', 'inc', 'co', 'store', 'bay', 'cove', 'office'}

def _drop_places(who, q):
    keep = []
    for w in who:
        occ = list(re.finditer(f'(?i)(?<![A-Za-z]){re.escape(w)}(?![A-Za-z])', q))
        caps = [m for m in occ if m.group(0)[:1].isupper()]

        def placey(m):
            pre = re.findall('[A-Za-z]+', q[:m.start()])[-1:]
            post = re.match('\\s+([A-Z][a-z]*)', q[m.end():])
            pre = pre[0].lower() if pre else ''
            return pre in ('in', 'at', 'from') or (pre == 'to' and post is not None)
        if w in PLACE or any((m.group(0).isupper() and len(m.group(0)) >= 2 for m in caps)) or (caps and all((placey(m) for m in caps))):
            continue
        keep.append(w)
    return keep

def _ask(prompts, maxtok):
    if not prompts:
        return ([], 0.0)
    cache = json.loads(CACHE.read_text(encoding='utf-8')) if CACHE.exists() else {}
    need = list(dict.fromkeys((p for p in prompts if p not in cache)))
    used = 0.0
    MISS['快取有'] += len(set(prompts)) - len(need)
    if need and REPLAY:
        MISS['快取沒有'] += len(need)
        return ([cache.get(p) for p in prompts], 0.0)
    if need:
        outs, used = C._ask(need, maxtok)
        for p, o in zip(need, outs or []):
            if o is not None:
                cache[p] = o
        CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding='utf-8')
    return ([cache.get(p) for p in prompts], used or 0.0)

def _head(t):
    return 'Read the passage and answer the reading question. Do not solve the math problem.\n\nPassage: ' + t['q'] + '\n\n'

def _what_of(t, frag):
    cands = sorted(set(t['候選']['things'] + t['候選']['units']), key=lambda w: (-len(w), w))
    for w in cands:
        if re.search(f'\\b{re.escape(w)}(s|es)?\\b', frag):
            return w
    return None

def _who_of(t, frag, prev):
    for w in t['候選']['who']:
        if re.search(f'\\b{re.escape(w)}\\b', frag):
            return w
    if frag.split()[-1:] and frag.split()[-1] in PRON:
        return prev
    return None

class 題:

    def __init__(self, key, q):
        self.k, self.t = (key, T.出表(q))
        if V3:
            self.t = dict(self.t, 候選=dict(self.t['候選'], who=_drop_places(self.t['候選']['who'], q)))
        self.rows = {}
        self.chain = []
        self.order = [c['id'] for c in self.t['子句']]
        self.nums = {n['id']: n for n in self.t['數字']}
        self.stop = None
        self.extra = []

    def _clause(self, n):
        cid = 'Qx' if n['子句'] == 'Q' else n['子句']
        c = next((x for x in self.t['子句'] + self.extra if x['id'] == cid), None)
        if c is None:
            sn = n.get('句') or self.t['qn']
            text = self.t['Q'] if sn == self.t['qn'] or sn > len(self.t['sents']) else self.t['sents'][sn - 1]
            c = {'id': cid, 'text': text, '鎖': {}, '無數字': False}
            self.extra.append(c)
            self.order.append(c['id'])
        return c

    def log(self, step, cell, q, a, ok, val):
        self.chain.append({'步': step, '格': cell, '問': q.split('\n\n')[-1][:300], '答': a, '驗': ok, '值': val})

    def q1(self):
        if V3:
            return self.q1_v3()
        out = []
        for c in self.t['子句']:
            if c['無數字']:
                continue
            if c['鎖'].get('who'):
                self.rows.setdefault(c['id'], {})['who'] = c['鎖']['who']
                continue
            out.append((c['id'], _head(self.t) + f'''Sentence: "{c['text']}"\nQuestion: Who is this sentence about? Copy the name or words from the passage.\nAnswer:'''))
        return out

    def _names_in(self, s):
        return [w for w in self.t['候選']['who'] if re.search(f'\\b{re.escape(w)}\\b', s.lower())]

    def _verb_word(self, s):
        return next((w for w in re.findall('[a-z]+', s.lower()) if w in T.ACT_NORM or w in T.ACT_ALIAS), None)

    def q1_v3(self):
        out = []
        seen = []
        for c in self.t['子句']:
            names = self._names_in(c['text'])
            if c['無數字']:
                seen += [n for n in names if n not in seen]
                continue
            first = _subj_pron(c['text'])
            ws = re.findall('[A-Za-z]+', c['text'])
            poss = (ws[0].lower(), ws[1].lower()) if len(ws) > 1 and ws[0].lower() in POSS_PRON and (not names) else None
            if c['鎖'].get('who'):
                w, how = (c['鎖']['who'], '出表器已鎖')
            elif first and len(seen) == 1:
                w, how = (seen[0], f'代名詞 "{first}"＝前文唯一人名')
            elif first and len(seen) > 1:
                opts = seen[::-1][:4]
                if first in ('they', 'we'):
                    opts = [' and '.join(seen[:4])] + opts[:3]
                out.append((c['id'], _head(self.t) + f'''Sentence: "{c['text']}"\nQuestion: In this sentence, who is "{first.capitalize()}"?\n''' + _opts_text((' and '.join((x.title() for x in o.split(' and '))) for o in opts)) + ASKTAIL3, opts))
                seen += [n for n in names if n not in seen]
                continue
            elif len(names) == 1:
                w, how = (names[0], '句中唯一人名')
            elif len(names) > 1:
                vb = self._verb_word(c['text'])
                ask = f'who {vb} this amount?' if vb else 'whose amount is this?'
                out.append((c['id'], _head(self.t) + f'''Sentence: "{c['text']}"\nQuestion: In this sentence, {ask}\n''' + _opts_text((o.title() for o in names)) + ASKTAIL3, names))
                seen += [n for n in names if n not in seen]
                continue
            elif poss and len(seen) > 1:
                np_ = f'{poss[0].capitalize()} {poss[1]}'
                opts = seen[::-1][:4]
                out.append((c['id'], _head(self.t) + f'''Sentence: "{c['text']}"\nQuestion: In this sentence, "{np_}" means whose {poss[1]}?\n''' + _opts_text((o.title() for o in opts)) + ASKTAIL3, opts))
                continue
            elif seen:
                w, how = (seen[-1], '句中沒有人名，沿用前文人物')
            else:
                w, how = ('-', '句中沒有人名、前文也沒有，填 -')
            self.log('①人物', f"{c['id']}.who", f'（程式定，不問：{how}）', None, bool(w), w)
            self.rows.setdefault(c['id'], {})['who'] = w
            seen += [n for n in names if n not in seen]
        return out

    def a1(self, rid, q, a, opts=None):
        if opts is not None:
            v, ok, oth = _pick(a, opts)
            if ok == '其他':
                v = (self._names_in(oth or '') or [None])[0]
                ok = '其他：' + ('解析得' if v else '解析不了')
            self.log('①人物', f'{rid}.who', q, a, ok, v)
            self.rows.setdefault(rid, {})['who'] = v
            return
        prev = None
        for r in self.order:
            if r == rid:
                break
            prev = self.rows.get(r, {}).get('who', prev)
        f = _frag(a, self.t['q'])
        w = _who_of(self.t, f, prev) if f else None
        self.log('①人物', f'{rid}.who', q, a, bool(w), w)
        self.rows.setdefault(rid, {})['who'] = w

    def _prog_what(self, n, text):
        m = re.search(f"(?<![\\w.]){re.escape(n['字'])}(?![\\w])", text)
        if not m:
            return None
        after = ' '.join(re.findall('[A-Za-z]+', text[m.end():])[:5]).lower()
        before = ' '.join(re.findall('[A-Za-z]+', text[:m.start()])[-5:]).lower()
        return (_what_of(self.t, after) if after else None) or (_what_of(self.t, before) if before else None)

    def q2(self):
        out = []
        for n in self.t['數字']:
            c = self._clause(n)
            if PROG2:
                w = self._prog_what(n, c['text'])
                self.log('②數字指什麼', f"{n['id']}.what", '（程式抽片段，不問）', None, bool(w), w)
                self.rows.setdefault(c['id'], {}).setdefault('nums', []).append((n['id'], w))
                continue
            who = self.rows.get(c['id'], {}).get('who')
            ctx = f'This sentence is about {who}.\n' if who else ''
            if V3:
                ctx = f'{who.title()} is the person here.\n' if who not in (None, '-', '_') else ''
            out.append((n['id'], _head(self.t) + f'''Sentence: "{c['text']}"\n{ctx}Question: In this sentence, "{n['字']}" is the number of what? Copy the words from the sentence.''' + (' Reply with one line only.' if V3 else '') + '\nAnswer:'))
        return out

    def a2(self, nid, q, a):
        n = self.nums[nid]
        c = self._clause(n)
        f = _frag(a, c['text'])
        w = _what_of(self.t, f) if f else None
        self.log('②數字指什麼', f'{nid}.what', q, a, bool(w), w)
        r = self.rows.setdefault(c['id'], {})
        r.setdefault('nums', []).append((nid, w))

    def build_rows(self):
        for c in self.t['子句']:
            r = self.rows.get(c['id'])
            if r is None or not r.get('nums'):
                continue
            cmp_ = [(nid, w) for nid, w in r['nums'] if self.nums[nid]['種'] in ('times', 'fraction', 'percent')]
            plain = [(nid, w) for nid, w in r['nums'] if (nid, w) not in cmp_]
            r['what'] = (plain or cmp_)[0][1]
            r['number'] = plain[0][0] if plain and (not cmp_) else '?'
            r['cmpnum'] = cmp_[0][0] if cmp_ else plain[0][0] if plain and self._cmpword(c['text']) else None
            if r['cmpnum'] and r['number'] == r['cmpnum']:
                r['number'] = '?'
            verb = next((T.ACT_NORM.get(w) or T.ACT_ALIAS.get(w) for w in re.findall('[a-z]+', c['text'].lower()) if w in T.ACT_NORM or w in T.ACT_ALIAS), None)
            r['action'] = verb if verb in T.ACTIONS else 'has'
            r['text'] = c['text']

    def _cmpword(self, s):
        return any((re.search(p, s.lower()) for _, p in CMP))

    def _about(self, r):
        who, what = (r.get('who'), r.get('what'))
        who = None if who in ('-', '_') else who
        if who and what:
            return f'This sentence is about {who.title()} and {what}.\n'
        if who or what:
            return f"This sentence is about {(who or '').title() or what}.\n"
        return ''

    def q3(self):
        if V3:
            return self.q3_v3()
        out = []
        for rid, r in self.rows.items():
            if 'text' not in r:
                continue
            s = r['text'].lower()
            opts = ['start', 'now']
            if re.search('\\b(left|now|remain\\w*|after|end|still)\\b', s):
                opts = ['now']
            elif rid == self.order[0] or not re.search('\\b(then|later|after|gave|gives|lost|spent|sold|ate|used)\\b', s):
                opts = ['start']
            if len(opts) == 1:
                r['when'] = opts[0]
                self.log('③時點', f'{rid}.when', '（程式篩剩 1 個，不問）', None, True, opts[0])
                continue
            out.append((rid, _head(self.t) + f'''Sentence: "{r['text']}"\nThis sentence is about {r.get('who')} and {r.get('what')}.\nQuestion: Is this amount what there was at the start, or what there is now (after the changes)?\n''' + _opts_text(['start', 'now']) + ASKTAIL, opts))
        return out

    def q3_v3(self):
        out = []
        for rid, r in self.rows.items():
            if 'text' not in r:
                continue
            s = r['text'].lower()
            if r.get('action') in EVENT_ACT:
                r['when'] = '-'
                self.log('③時點', f'{rid}.when', f"（事件句「{r['action']}」不問時點，填 -）", None, True, '-')
                continue
            if r.get('action') == 'has' and (not self._verb_word(r['text'])) and (not re.search('\\b(has|have|had|is|are|was|were|there|contains?|holds?|owns?)\\b', s)):
                if r.get('who') in (None, '-', '_') or not r.get('what'):
                    continue
                opts = ['gets', 'gives']
                out.append((rid, _head(self.t) + f'''Sentence: "{r['text']}"\nQuestion: In this sentence, does {r['who'].title()} gain these {r['what']} or lose them?\n''' + _opts_text(['gains them', 'loses them']) + ASKTAIL3, opts, '方向'))
                continue
            opts = ['start', 'now']
            if re.search('\\b(left|now|remain\\w*|after|end|still)\\b', s):
                opts = ['now']
            elif rid == self.order[0] or not re.search('\\b(then|later|after)\\b', s):
                opts = ['start']
            if len(opts) == 1:
                r['when'] = opts[0]
                self.log('③時點', f'{rid}.when', '（狀態句，程式篩剩 1 個，不問）', None, True, opts[0])
                continue
            out.append((rid, _head(self.t) + f'''Sentence: "{r['text']}"\n{self._about(r)}Question: Is this amount what there was at the start, or what there is now (after the changes)?\n''' + _opts_text(['start', 'now']) + ASKTAIL3, opts))
        return out

    def a3(self, rid, q, a, opts, kind=None):
        if kind == '方向':
            v, ok, oth = _pick(a, opts)
            if ok == '其他':
                o = (oth or '').lower()
                v = 'gets' if re.search('\\b(gain|get|receive|earn)', o) else 'gives' if re.search('\\b(lose|give|spend|pay)', o) else None
                ok = '其他：' + ('解析得' if v else '解析不了')
            self.log('③方向', f'{rid}.action', q, a, ok, v)
            if v:
                self.rows[rid]['action'] = v
                self.rows[rid]['when'] = '-'
            return
        v, ok, oth = _pick(a, opts)
        if ok == '其他':
            v = _other_when(oth)
            ok = '其他：' + ('解析得' if v else '解析不了')
        self.log('③時點', f'{rid}.when', q, a, ok, v)
        self.rows[rid]['when'] = v

    def q4(self):
        out = []
        prev_ids = []
        for rid in self.order:
            r = self.rows.get(rid)
            if not r or 'text' not in r:
                continue
            if r.get('cmpnum'):
                kinds = [k for k, p in CMP if re.search(p, r['text'].lower())]
                base = [b for b in prev_ids[::-1] if self.rows[b].get('what') and r.get('what') and (self.rows[b]['what'] == r['what'] or self.rows[b]['what'].split()[-1] == r['what'].split()[-1])]
                base = base or prev_ids[::-1]
                if V3:
                    base = [b for b in base if self.rows[b].get('who') and self.rows[b].get('what')]
                opts = []
                for b in base[:2]:
                    for k in kinds or ['times', 'more than', 'less than', 'part']:
                        opts.append(f"{r['cmpnum']} {k} {b}" if k != 'part' else f"part {r['cmpnum']} of {b}")
                opts = list(dict.fromkeys(opts))[:4]
                if not opts:
                    r['relation'] = None
                elif len(opts) == 1:
                    r['relation'] = opts[0]
                    self.log('④關係', f'{rid}.relation', '（程式篩剩 1 個，不問）', None, True, opts[0])
                elif V3:
                    desc = _opts_text((self._say3(o) for o in opts))
                    out.append((rid, _head(self.t) + f'''Sentence: "{r['text']}"\n{self._about(r)}Question: In this sentence, what is "{self.nums[r['cmpnum']]['字']}" compared with?\n{desc}''' + ASKTAIL3, opts))
                else:
                    desc = _opts_text((self._say(o) for o in opts))
                    out.append((rid, _head(self.t) + f'''Sentence: "{r['text']}"\nThis sentence is about {r.get('who')} and {r.get('what')}.\nQuestion: How is this amount found?\n{desc}''' + ASKTAIL, opts))
            prev_ids.append(rid)
        return out

    def _other_rel(self, rid, text):
        if not text:
            return None
        if re.search("\\b(none of (these|the above|them)|no(ne)? fits?|doesn'?t fit|not (listed|sure)|n/?a)\\b", text.lower()):
            return None
        import 填表_閱讀問 as RQ
        try:
            return RQ.映射(self.t, self.table('_'), rid, 'relation', text)
        except Exception:
            return None

    def _say(self, o):
        m = re.match('(?:part )?(N\\d+) (?:(times|more than|less than) |of )?(S\\w+)', o)
        if not m:
            return o
        n, k, b = (m.group(1), m.group(2) or 'part of', m.group(3))
        rb = self.rows.get(b, {})
        word = self.nums[n]['字']
        base = f'''{rb.get('who') or '-'}'s {rb.get('what') or 'amount'} ("{rb.get('text', '')[:60]}")'''
        return {'times': f'{word} times {base}', 'more than': f'{word} more than {base}', 'less than': f'{word} less than {base}', 'part of': f'{word} of {base}'}[k]

    def _say3(self, o):
        m = re.match('(?:part )?(N\\d+) (?:(times|more than|less than) |of )?(S\\w+)', o)
        if not m:
            return o
        n, k, b = (m.group(1), m.group(2) or 'part of', m.group(3))
        rb = self.rows.get(b, {})
        word = self.nums[n]['字']
        bn = rb.get('number')
        amt = f"the {self.nums[bn]['字']} {rb['what']}" if bn in self.nums else f"the {rb['what']}"
        base = f'''{amt} in "{rb.get('text', '')[:70]}"'''
        return {'times': f'{word} times {base}', 'more than': f'{word} more than {base}', 'less than': f'{word} less than {base}', 'part of': f'{word} of {base}'}[k]

    def a4(self, rid, q, a, opts):
        v, ok, oth = _pick(a, opts)
        if ok == '其他':
            v = self._other_rel(rid, oth)
            ok = '其他：' + ('解析得' if v else '解析不了')
        self.log('④關係', f'{rid}.relation', q, a, ok, v)
        self.rows[rid]['relation'] = v

    def table(self, qrel):
        lines = []
        for rid in self.order:
            r = self.rows.get(rid)
            if not r or 'text' not in r:
                continue
            rel = r.get('relation') or '-'
            if r.get('cmpnum') and (not r.get('relation')):
                rel = '_'
            lines.append(' | '.join([rid, r.get('who') or '_', r.get('action') or 'has', r.get('number') or '_', r.get('what') or '_', r.get('when') or '_', rel]))
        qwho = next((w for w in self.t['候選']['who'] if re.search(f'\\b{re.escape(w)}\\b', self.t['Q'].lower())), '-')
        whats = [r.get('what') for r in self.rows.values() if r.get('what')]
        ql = self.t['Q'].lower()
        qwhat = next((w for w in sorted(set(whats), key=lambda w: (-len(w), w)) if re.search(f'\\b{re.escape(w)}(s|es)?\\b', ql)), None) or next((w for w in sorted(set(whats), key=lambda w: (-len(w), w)) if re.search(f'\\b{re.escape(w.split()[-1])}(s|es)?\\b', ql)), None) or _what_of(self.t, ql) or '_'
        lines.append(' | '.join(['Q', qwho, 'has', '?', qwhat, 'now', qrel]))
        return '\n'.join(lines)

    def q5(self):
        ids = [rid for rid in self.order if self.rows.get(rid, {}).get('text')]
        opts = []
        if len(ids) >= 2:
            opts += [f"sum of {', '.join(ids)}", f'diff of {ids[-1]}, {ids[0]}', f"left of {ids[0]} after {', '.join(ids[1:])}"]
            for w in {self.rows[i].get('what') for i in ids}:
                same = [i for i in ids if self.rows[i].get('what') == w]
                if 1 < len(same) < len(ids):
                    opts.append(f"sum of {', '.join(same)}")
        opts += ['-'] + [f'same as {i}' for i in ids[::-1][:2]]
        keep = []
        for o in dict.fromkeys(opts):
            r = T.跑(self.t, T.解析表(self.table(o)), 覆蓋線=False, G1影子=False)
            v = r.get('value')
            try:
                fv = Fraction(str(v)) if r['status'] == 'ok' else None
            except (ValueError, ZeroDivisionError):
                fv = None
            if fv is not None and fv > 0:
                keep.append((o, v))
        self.q5opts = keep[:4]
        if not self.q5opts:
            self.log('⑤所求', 'Q.relation', '（程式篩：0 個選項能算出合理值）', None, False, None)
            return []
        desc = _opts_text((self._sayq(o) for o, _ in self.q5opts))
        return [('Q', _head(self.t) + f'''Question in the passage: "{self.t['Q']}"\nQuestion: Which amount does it ask for?\n{desc}''' + (ASKTAIL3 if V3 else ASKTAIL), [o for o, _ in self.q5opts])]

    def _sayq(self, o):

        def nm(i):
            r = self.rows.get(i, {})
            if V3:
                if r.get('who') not in (None, '-', '_') and r.get('what'):
                    return f'''{r['who'].title()}'s {r['what']} ("{r.get('text', '')[:50]}")'''
                if r.get('what'):
                    return f'''the {r['what']} in "{r.get('text', '')[:50]}"'''
                return f'''the amount in "{r.get('text', '')[:60]}"'''
            return f"{r.get('who') or '-'}'s {r.get('what') or 'amount'}"
        m = re.match('(sum of|diff of|left of|same as) (.+)', o)
        if o == '-':
            return 'the amount asked about itself (no combining)'
        if not m:
            return o
        k, rest = (m.group(1), m.group(2))
        if k == 'left of':
            a, b = rest.split(' after ')
            return f'{nm(a)} minus ' + ' and '.join((nm(x) for x in b.split(', ')))
        ids = rest.split(', ')
        return {'sum of': 'the total of ' + ', '.join((nm(i) for i in ids)), 'diff of': f'the difference between {nm(ids[0])} and {nm(ids[-1])}', 'same as': f'just {nm(ids[0])}'}[k]

    def a5(self, rid, q, a, opts):
        v, ok, oth = _pick(a, opts)
        if ok == '其他':
            v = self._other_rel('Q', oth)
            ok = '其他：' + ('解析得' if v else '解析不了')
        self.log('⑤所求', 'Q.relation', q, a, ok, v)
        self.qrel = v

def _run(items, tag):
    P = {k: 題(k, q) for k, q in items.items()}
    used = 0.0
    for step in ('1', '2', 'build', '3', '4', '5'):
        if step == 'build':
            for p in P.values():
                p.build_rows()
            continue
        todo = []
        for p in P.values():
            for x in getattr(p, 'q' + step)():
                todo.append((p, x))
        tok = TOK_FRAG if step in ('1', '2') else TOK_OPT
        outs, u = _ask([x[1] for _, x in todo], tok)
        used += u
        for (p, x), o in zip(todo, outs):
            getattr(p, 'a' + step)(x[0], x[1], o, *x[2:])
        print(tag, '步', step, '問', len(todo), 'GPU秒累計', round(used, 1), flush=True)
        if outs and all((o is None for o in outs)):
            print('預算用完，停', flush=True)
            break
    return (P, used)

def _save(tag, P, used, extra=None):
    d = json.loads(LOG.read_text(encoding='utf-8')) if LOG.exists() else {}
    d[tag] = {'GPU秒': round(used, 1), '題': {k: {'鏈': p.chain, '表': p.table(getattr(p, 'qrel', None) or '_'), 'qrel': getattr(p, 'qrel', None), **(extra or {}).get(k, {})} for k, p in P.items()}}
    LOG.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')

def cmd_問(n=50):
    import 填表_改錯 as G
    side = C._side()
    base = json.loads(G.OUT.read_text(encoding='utf-8'))['Qwen首輪_修正後']
    ids = [k for k, r in base.items() if r.get('判') == '拒' and r['status'] not in ('沒回', '格式錯')][:n]
    P, used = _run({k: side['題'][k]['q'] for k in ids}, '155')
    _save('155', P, used)

def 改寫考卷():
    import 填表_G1影子_改寫 as R
    d = json.loads(R.OUT.read_text(encoding='utf-8'))
    out = {}
    for k, v in d['逐題'].items():
        for i, rw in enumerate(v.get('改寫') or []):
            key = f'{k}#r{i + 1}'
            if '新標答' not in rw or key in GEMINI_DROP:
                continue
            out[key] = {'q': rw['題'], '標答': GEMINI_FIX.get(key, rw['新標答'])}
    return out

def cmd_改寫問():
    X = 改寫考卷()
    P, used = _run({k: v['q'] for k, v in X.items()}, '改寫')
    _save('改寫', P, used, {k: {'標答': v['標答']} for k, v in X.items()})

def 必要格拒(v, t):
    rows = {}
    for line in v['表'].splitlines():
        c = [x.strip() for x in line.split('|')]
        rows[c[0]] = c
    ref = lambda s: [x for x in re.findall('\\b(S\\w+|Qx)\\b', s or '') if x in rows]
    need = set(ref(v.get('qrel'))) or {r for r in rows if r != 'Q'}
    changed = True
    while changed:
        changed = False
        for r in list(need):
            for x in ref(rows[r][6] if len(rows[r]) > 6 else ''):
                if x not in need:
                    need.add(x)
                    changed = True
    for r in sorted(need):
        bad = [i for i, x in enumerate(rows[r]) if x == '_']
        if bad:
            return f'{r} 有空格'
    n2c = {n['id']: 'Qx' if n['子句'] == 'Q' else n['子句'] for n in t['數字']}
    for c in v['鏈']:
        rid = c['格'].split('.')[0]
        rid = n2c.get(rid, rid)
        if (c['驗'] is False or c['驗'] is None or c['驗'] == '其他：解析不了') and (rid in need or rid == 'Q'):
            return f"{c['格']} 被拒"
    return None

def cmd_評():
    import 填表_G1影子 as G1
    side = C._side()
    d = json.loads(LOG.read_text(encoding='utf-8'))
    S, gold, s351 = C._gold()
    out = {'說明': __doc__.split('\n\n')[1].strip()}
    gpt = T.解析回覆(C.GPT_REPLY.read_text(encoding='utf-8'))
    for tag, blk in d.items():
        res, steps, ex = ({}, Counter(), None)
        silver = Counter()
        for k, v in blk['題'].items():
            q = side['題'][k]['q'] if tag == '155' else 改寫考卷()[k]['q']
            t = T.出表(q)
            row = {}

            def judge(r):
                if r['status'] != 'ok':
                    return '拒'
                if tag == '155':
                    return P2._judge(r, side['題'][k], gold, S, s351)
                return '對' if Fraction(str(r['value'])) == Fraction(v['標答']) else '錯'
            brain = T.跑(t, T.解析表(v['表']), 覆蓋線=False, G1影子=False) if v.get('qrel') else {'status': 'refused', 'value': None}
            for typ in (False, True):
                for strict in (False, True):
                    b = brain
                    if typ and v.get('qrel') and (not 型別(t['Q'], v['qrel'])):
                        b = {'status': 'refused', 'value': None, '拒答原因': '所求型別檢查'}
                    if strict and 必要格拒(v, t):
                        b = {'status': 'refused', 'value': None, '拒答原因': '必要格被拒：' + 必要格拒(v, t)}
                    tag2 = ('＋型別' if typ else '') + ('＋必要格' if strict else '')
                    row['G1關' + tag2] = judge(b)
                    row['G1開' + tag2] = judge(G1.套用(t, b))
            row['值'] = brain.get('value')
            oth = [c for c in v['鏈'] if isinstance(c['驗'], str) and c['驗'].startswith('其他')]
            row['Other'] = '沒用' if not oth else '用了且解析得' if all((c['驗'] == '其他：解析得' for c in oth)) else '用了但解析不了'
            res[k] = row
            for c in v['鏈']:
                steps[c['步'], '合格' if c['驗'] else '不合格'] += 1
            if tag == '155' and k in gpt:
                rg = T.跑(t, T.解析表(gpt[k]), 覆蓋線=False, G1影子=False)
                if rg['status'] == 'ok' and P2._judge(rg, side['題'][k], gold, S, s351) == '對':
                    grows = {x['id']: (list(x['cells']) + ['-'] * 6)[:6] for x in T.解析表(gpt[k])}
                    mine = {x['id']: (list(x['cells']) + ['-'] * 6)[:6] for x in T.解析表(v['表'])}
                    for rid, gc in grows.items():
                        if rid in mine:
                            for i, nm in ((0, '①who'), (3, '②what'), (4, '③when'), (5, '④⑤relation')):
                                a, b = (mine[rid][i].strip('{} ').lower(), gc[i].strip('{} ').lower())
                                if b not in ('-', '_', ''):
                                    silver[nm, '同' if a == b else '異'] += 1
            if ex is None and row['G1關'] == '對':
                ex = {'題': k, '原文': q, '鏈': v['鏈'], '表': v['表'], '判': row}
        grp = lambda k: '改數' if tag == '155' and side['題'][k]['批'] == '變形' else '原題' if tag == '155' else '改寫'
        tab = {m: {g: dict(Counter((r[m] for k, r in res.items() if grp(k) == g))) for g in sorted({grp(k) for k in res})} for m in [g + a + b for a in ('', '＋型別') for b in ('', '＋必要格') for g in ('G1關', 'G1開')]}
        out[tag] = {'題數': len(res), 'GPU秒': blk['GPU秒'], '判分': tab, '每步格數（合格＝片段原文找得到／字母看得懂且對得上）': {f'{a}｜{b}': c for (a, b), c in sorted(steps.items())}, '銀標準逐格（GPT 首輪判對的表）': {f'{a}｜{b}': c for (a, b), c in sorted(silver.items())}, '選單／Other 分開（G1關＋型別）': {o: dict(Counter((r['G1關＋型別'] for r in res.values() if r['Other'] == o))) for o in ('沒用', '用了且解析得', '用了但解析不了')}, '對': sorted((k for k, r in res.items() if r['G1關'] == '對')), '錯': sorted((k for k, r in res.items() if r['G1關'] == '錯')), '例': ex or (lambda k: {'題': k, '鏈': blk['題'][k]['鏈'], '表': blk['題'][k]['表']})(next(iter(blk['題']))), '逐題': res}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({t: {k: v for k, v in b.items() if k not in ('逐題', '例')} for t, b in out.items() if t != '說明'}, ensure_ascii=False, indent=1))

def cmd_程式2():
    global REPLAY, PROG2, LOG, OUT
    REPLAY, PROG2 = (True, True)
    LOG, OUT = (T.OUTD / '引導閱讀_回覆_程式2.json', T.OUTD / 'result_引導閱讀_程式2.json')
    if LOG.exists():
        LOG.unlink()
    import 填表_改錯 as G
    side = C._side()
    old = json.loads((T.OUTD / '引導閱讀_回覆.json').read_text(encoding='utf-8'))
    P, _ = _run({k: side['題'][k]['q'] for k in old['155']['題']}, '155')
    _save('155', P, 0.0)
    X = 改寫考卷()
    P, _ = _run({k: v['q'] for k, v in X.items()}, '改寫')
    _save('改寫', P, 0.0, {k: {'標答': v['標答']} for k, v in X.items()})
    print('快取', dict(MISS), flush=True)
    cmd_評()
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    if cmd == '問':
        cmd_問(int(sys.argv[2]) if len(sys.argv) > 2 else 50)
    elif cmd == '改寫問':
        cmd_改寫問()
    elif cmd == '評':
        cmd_評()
    elif cmd == '程式2':
        cmd_程式2()
