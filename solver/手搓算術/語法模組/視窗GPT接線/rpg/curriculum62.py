# -*- coding: utf-8 -*-
from pathlib import Path
from collections import deque, Counter
import hashlib, json, random
ROOT = Path(__file__).resolve().parent
from native42 import Engine, Recipe
F = ('hp', 'x', 'y', 'air', 'item', 'done')
CAPS = dict(hp=1, x=8, y=4, air=1, item=1, done=1)
MOVES = {'L': (-1, 0), 'R': (1, 0), 'U': (0, 1), 'D': (0, -1), 'J': (0, 0), 'A': (-1, 0), 'B': (1, 0), 'W': (0, 0), 'C': (0, 0), 'F': (0, 0)}
JUMP = {'J', 'A', 'B'}
KINDS = ('text', 'platform', 'grid')
CAP = 16384
MODES = ('primitive', 'local', 'shared')
P = json.loads((ROOT / 'protocol62.json').read_text())

def dump(x):
    return (json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False) + '\n').encode()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def write(p, x):
    p.write_bytes(dump(x))

def pos(s):
    return (s['x'], s['y'])

def key(s):
    return tuple((s[f] for f in F))

def initial(m):
    return dict(hp=1, x=m['start'][0], y=m['start'][1], air=0, item=0, done=0)

def target(m, s):
    return tuple(m['exit'] if s['item'] else m['item'])

def dist(m, s):
    tx, ty = target(m, s)
    if m.get('metric') == 'ladder' and m['kind'] == 'platform' and (s['y'] != ty):
        return min((abs(s['x'] - x) + abs(tx - x) for x in m['ladders'])) + abs(s['y'] - ty)
    return abs(s['x'] - tx) + abs(s['y'] - ty)

def signs(m, s):
    t = target(m, s)
    return (t[0] < s['x'], t[1] < s['y'])

def orient(m, s, a):
    sx, sy = signs(m, s)
    return a.translate(str.maketrans(('LRAB' if sx else '') + ('UD' if sy else ''), ('RLBA' if sx else '') + ('DU' if sy else '')))

def legal(m, s):
    if not s['hp'] or s['done']:
        return ()
    out = []
    p = pos(s)
    kind = m['kind']
    for a, (dx, dy) in MOVES.items():
        if a in JUMP and (kind != 'platform' or s['air']):
            continue
        if a == 'W' and (not s['air']):
            continue
        if a in 'UD' and (kind == 'text' or (kind == 'platform' and (s['air'] or p[0] not in m['ladders']))):
            continue
        if a == 'C' and (s['air'] or s['item'] or p != tuple(m['item'])):
            continue
        if a == 'F' and (s['air'] or not s['item'] or p != tuple(m['exit'])):
            continue
        q = (p[0] + dx, p[1] + dy)
        if not (0 <= q[0] < m['w'] and 0 <= q[1] < m['h']):
            continue
        if list(q) in m['walls'] or (m['gate'] == list(q) and (not s['item'])):
            continue
        out.append(a)
    return tuple(out)

def event(m, s, a):
    if a not in legal(m, s):
        raise ValueError('illegal')
    n = s.copy()
    dx, dy = MOVES[a]
    n['x'] += dx
    n['y'] += dy
    height = 2 if a in JUMP else s['air']
    n['air'] = max(0, height - 1)
    if list(pos(n)) in m['pits'] and height < 2:
        n['hp'] = 0
    if a == 'C':
        n['item'] = 1
    if a == 'F':
        n['done'] = 1
    take = {f: s[f] for f in F if s[f] and s[f] != n[f]}
    give = {f: n[f] for f in F if n[f] and s[f] != n[f]}
    assert take or give
    return Recipe(1, take, give, min_hp=1)

class Model:

    def __init__(self, m, engine):
        self.m = m
        self.engine = engine
        self.cache = {}
        self.requests = 0
        self.native = 0

    def step(self, s, a):
        self.requests += 1
        k = key(s) + (a,)
        if k not in self.cache:
            r = self.engine.settle(s, event(self.m, s, a), [], a)
            self.native += 1
            if r['status'] != 'applied':
                raise RuntimeError(r['reason'])
            self.cache[k] = r['after']
        return self.cache[k].copy()

def schedule():
    rng = random.Random(P['seed'])
    cases = []
    for kind in KINDS:
        for i in range(P['train_per_kind'] + P['test_per_kind']):
            m = dict(id=f'{kind}-{i}', kind=kind, split='train' if i < P['train_per_kind'] else 'test', walls=[], pits=[], ladders=[], gate=None)
            if kind == 'text':
                w = rng.randrange(5, 10)
                m.update(w=w, h=1, start=[rng.randrange(0, 2), 0], item=[w - 1, 0], exit=[0, 0])
            elif kind == 'platform':
                w = rng.randrange(8, 10)
                pit = rng.randrange(2, 4)
                lad = pit + 2
                m.update(w=w, h=2, start=[0, 0], item=[w - 1, 1], exit=[0, 0], pits=[[pit, 0]], ladders=[lad])
            else:
                gap = rng.randrange(5)
                m.update(w=5, h=5, start=[0, rng.randrange(5)], item=[1, rng.randrange(5)], exit=[4, rng.randrange(5)], gate=[2, gap], walls=[[2, y] for y in range(5) if y != gap])
            if i % 2:
                for f in ('start', 'item', 'exit', 'gate'):
                    if m[f] is not None:
                        m[f] = [m['w'] - 1 - m[f][0], m[f][1]]
                for f in ('pits', 'walls'):
                    m[f] = [[m['w'] - 1 - x, y] for x, y in m[f]]
                m['ladders'] = [m['w'] - 1 - x for x in m['ladders']]
            cases.append(m)
    return cases

class Memory:

    def __init__(self, b=None):
        self.b = b if b is not None else self.encode({})
        self.decode()

    @staticmethod
    def encode(rows):
        data = dump({'version': 'r62-v1', 'rows': [list(k) + list(rows[k]) for k in sorted(rows)]})
        if len(data) > CAP:
            raise ValueError('capacity')
        return data

    def decode(self):
        d = json.loads(self.b)
        if d['version'] != 'r62-v1':
            raise ValueError('version')
        r = {}
        for g, p, h, a, e, i, c in d['rows']:
            k = (g, p, h, a)
            if k in r or not (0 <= g <= 3 and 0 <= p <= 2 and (h in (0, 1)) and (2 <= len(a) <= 4) and all((x in MOVES for x in a)) and (type(e) == type(i) == type(c) == int) and (e >= 0) and (i >= 0) and (1 <= c <= 65535)):
                raise ValueError('row')
            r[k] = (e, i, c)
        if self.encode(r) != self.b:
            raise ValueError('noncanonical')
        return r

    def prior(self):
        self.b = (ROOT / 'start_memory.json').read_bytes()
        self.decode()

    def learn(self, m, tr, e):
        assert tr[-1]['after']['done'] and all((t['after']['hp'] == 1 for t in tr))
        r = self.decode()
        old = self.b
        g = KINDS.index(m['kind'])
        rejected = 0
        for i, t in enumerate(tr):
            s = t['before']
            p = s['item']
            for j in range(i + 1, min(len(tr), i + 4)):
                n = tr[j]['after']
                if tr[j]['before']['item'] != p:
                    break
                if not (n['item'] != p or n['done'] or (not n['air'] and dist(m, n) < dist(m, s))):
                    continue
                a = orient(m, s, ''.join((x['action'] for x in tr[i:j + 1])))
                k = (g, p, s['air'], a)
                prev = r.get(k)
                r[k] = (prev[0], prev[1], min(65535, prev[2] + 1)) if prev else (e, i, 1)
                try:
                    self.b = self.encode(r)
                except ValueError:
                    if prev:
                        r[k] = prev
                    else:
                        del r[k]
                    rejected += 1
        self.b = self.encode(r)
        return {'before_bytes': len(old), 'after_bytes': len(self.b), 'rows': len(r), 'rejected_updates': rejected, 'changed_bytes': sum((a != b for a, b in zip(old, self.b))) + abs(len(old) - len(self.b))}

    def candidates(self, m, s, mode):
        r = self.decode()
        g = KINDS.index(m['kind'])
        best = {}
        scanned = 0
        for (src, phase, h, a), (e, i, c) in r.items():
            scanned += 1
            if h != s['air'] or phase not in (s['item'], 2) or (mode == 'local' and src != g):
                continue
            acts = orient(m, s, a)
            if acts[0] not in legal(m, s):
                continue
            dx = sum((MOVES[v][0] for v in acts))
            dy = sum((MOVES[v][1] for v in acts))
            tx, ty = target(m, s)
            gain = dist(m, s) - dist(m, {**s, 'x': s['x'] + dx, 'y': s['y'] + dy})
            finish = int(acts[-1] == ('F' if s['item'] else 'C'))
            if not finish and gain <= 0:
                continue
            rank = (-finish, -gain, len(acts), src != g, -c, src, acts, e, i)
            v = (rank, src, phase, h, a, e, i, c, acts)
            if acts not in best or rank < best[acts][0]:
                best[acts] = v
        return (sorted(best.values(), key=lambda z: z[0])[:P['candidate_limit']], scanned)

def subgoal(start, n):
    return n['hp'] == 1 and (n['done'] == 1 if start['item'] else n['item'] == 1)

def trace(model, s, actions):
    tr = []
    cur = s
    for a in actions:
        if a not in legal(model.m, cur):
            return (tr, 'illegal')
        nxt = model.step(cur, a)
        tr.append({'before': cur, 'action': a, 'after': nxt})
        cur = nxt
        if not cur['hp']:
            return (tr, 'damage')
    return (tr, 'ok')

def bfs(model, start):
    q = deque([(start, '')])
    seen = {key(start)}
    expanded = 0
    while q and expanded < P['max_expansions']:
        s, acts = q.popleft()
        expanded += 1
        if subgoal(start, s):
            return (acts, expanded)
        for a in legal(model.m, s):
            n = model.step(s, a)
            k = key(n)
            if n['hp'] and k not in seen:
                seen.add(k)
                q.append((n, acts + a))
    return (None, expanded)

def play(m, mem, mode, engine, live_engine):
    model = Model(m, engine)
    live = Model(m, live_engine)
    s = initial(m)
    tr = []
    segments = []
    stats = Counter()
    attempts = []
    for iteration in range(P['max_segments']):
        if s['done']:
            break
        path = None
        src = None
        loc = None
        if mode != 'primitive':
            candidates, n = mem.candidates(m, s, mode)
            stats['rows_scanned'] += n
            for rank, sg, phase, h, a, e, i, c, acts in candidates:
                stats['macro_trials'] += 1
                tt, reason = trace(model, s, acts)
                if reason == 'ok':
                    n = tt[-1]['after']
                    if subgoal(s, n) or (n['item'] == s['item'] and (not n['air']) and (dist(m, n) < dist(m, s))):
                        path = acts
                        src = sg
                        loc = [sg, phase, h, a, e, i, c]
                        reason = 'accepted'
                    else:
                        reason = 'no_safe_progress'
                attempts.append({'state': s, 'memory': [sg, phase, h, a, e, i, c], 'actions': acts, 'result': reason})
                if path:
                    break
        if path is None:
            path, n = bfs(model, s)
            stats['search_calls'] += 1
            stats['expansions'] += n
            if path is None:
                break
        tt, reason = trace(model, s, path)
        assert reason == 'ok'
        lt, reason = trace(live, s, path)
        assert reason == 'ok' and lt == tt
        end = lt[-1]['after']
        segments.append({'start': len(tr), 'length': len(path), 'source': src, 'locator': loc, 'actions': path})
        tr += lt
        if src is not None:
            stats['macro_uses'] += 1
            stats['macro_beats'] += len(path)
            if src != KINDS.index(m['kind']):
                stats['cross_uses'] += 1
                stats['cross_beats'] += len(path)
            if src == 3:
                stats['r61_uses'] += 1
        s = end
    return dict(map=m['id'], kind=m['kind'], split=m['split'], success=bool(s['done']), final=s, trace=tr, segments=segments, attempts=attempts, stats={**stats, 'model_requests': model.requests, 'model_native': model.native, 'live_requests': live.requests, 'live_native': live.native, 'beats': len(tr)})
