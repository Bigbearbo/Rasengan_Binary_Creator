# -*- coding: utf-8 -*-
import glob, json, math, os, random, re, subprocess, sys, threading, time, traceback
if os.path.isdir('/kaggle'):
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'transformers>=4.56,<5', 'peft>=0.17,<0.19'], check=False)
    subprocess.run([sys.executable, '-m', 'pip', 'uninstall', '-y', '-q', 'torchao'], check=False)
os.environ.setdefault('PYTORCH_CUDA_ALLOC_CONF', 'expandable_segments:True')
import torch
import torch.nn as nn
import torch.nn.functional as F
from peft import LoraConfig, get_peft_model
from transformers import AutoModel, AutoModelForCausalLM, AutoTokenizer, LogitsProcessor
OUT = os.environ.get('K_OUT', '/kaggle/working')
INP = os.environ.get('K_IN', '/kaggle/input')
SMOKE = int(os.environ.get('K_SMOKE', '0'))
src = os.path.dirname(glob.glob(INP + '/**/碼表_v10讀題頁.json', recursive=True)[0])
rd = lambda f: [json.loads(x) for x in open(os.path.join(src, f), encoding='utf-8') if x.strip()]
TR, EV = (rd('train.jsonl'), rd('eval.jsonl'))

def 類最多(r):
    c = {}
    for k in r['表']:
        c[k[0]] = c.get(k[0], 0) + 1
    return max(c.values()) if c else 0
n_TR全 = len(TR)
TR = [r for r in TR if 類最多(r) <= 7]
實際索引 = {'訓練': set(), '未見': set()}
表 = json.load(open(os.path.join(src, '碼表_v10讀題頁.json'), encoding='utf-8'))
BASE = 'Qwen/Qwen2.5-1.5B-Instruct'
EPOCHS, LR = (3, 0.0002)
if SMOKE:
    TR, EV, BASE, EPOCHS = (TR[:16], EV[:6], 'Qwen/Qwen2.5-0.5B-Instruct', 1)
LOAD = threading.Lock()
LOG = {'n_train': len(TR), 'n_eval': len(EV), 'jobs': {}}
頭們 = list(表['頭'])
原們 = list(表['原'])
代號 = [f'{k}{i}' for k in 'PON' for i in range(1, 16)]
詞 = ['<句號>'] + [f'<頭:{h}>' for h in 頭們] + [f'<原:{a}>' for a in 原們] + ['<指原>', '<指單>', '<數>'] + [f'<@{i}>' for i in range(128)] + [f'<{c}>' for c in 代號] + ['<L1>', '<L2>', '<L3>']

def 位元(w):
    b = [0] * 21

    def put(v, a, n):
        for k in range(n):
            b[a + k] = v >> n - 1 - k & 1
    if w == '<句號>':
        b[0] = 1
        put(表['句號'], 4, 7)
    elif w.startswith('<頭:'):
        h = w[3:-1]
        b[1] = 1
        put(表['頭'][h], 4, 7)
        put(int(h.split('/')[1]), 11, 3)
    elif w.startswith('<原:'):
        b[2] = 1
        put(表['原'][w[3:-1]], 4, 7)
    elif w.startswith('<@'):
        b[3] = 1
        put(int(w[2:-1]), 4, 7)
    elif re.fullmatch('<[PON]\\d+>', w):
        b[3] = 1
        put({'P': 1, 'O': 2, 'N': 3}[w[1]], 14, 2)
        put(int(w[2:-1]) - 1, 16, 4)
    else:
        b[3] = 1
        b[20] = 1
    return b

def 動轉詞(動):
    out = []
    for a in 動:
        if a[0] == '句號':
            out.append('<句號>')
        elif a[0] == '詞':
            out.append(f'<頭:{a[1]}>')
        elif a[0] == '原':
            out.append(f'<原:{a[1]}>')
        elif a[0] == '碼':
            out.append(f'<{a[1]}>')
        elif a[0] == '數':
            out += ['<數>', f'<@{a[1]}>']
        elif a[0] == '指':
            out += ['<指單>' if a[3] == '單' else '<指原>', f'<@{a[1]}>', f'<@{a[2]}>']
    return out

def 數值(t):
    t = t.lower().replace(',', '')
    if re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', t):
        return t.rstrip('0').rstrip('.') if '.' in t and '/' not in t else t
    return None

def 單數(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('sses', 'xes', 'ches', 'shes')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith(('ss', 'us', 'is'))) and (len(w) > 3):
        return w[:-1]
    return w

def span字(r, i, j, 單):
    s = re.sub('\\s+', ' ', r['text'][r['起迄'][i][0]:r['起迄'][j][1]].lower()).strip()
    if 單:
        ws = s.split(' ')
        ws[-1] = 單數(ws[-1])
        s = ' '.join(ws)
    return s

def 詞轉卡(ws, r):
    pos, 行 = (0, [])

    def 讀():
        nonlocal pos
        w = ws[pos]
        pos += 1
        if w.startswith('<頭:'):
            名, n = w[3:-1].split('/')
            if 名 == 'neg':
                return '-' + 讀()
            return f"{名}({', '.join((讀() for _ in range(int(n))))})"
        if w.startswith('<原:'):
            return w[3:-1]
        if re.fullmatch('<[PON]\\d+>', w):
            return r['表'].get(w[1:-1], '未讀')
        if w == '<數>':
            i = int(ws[pos][2:-1])
            pos += 1
            return 數值(r['toks'][i]) or r['toks'][i].lower()
        if w in ('<指原>', '<指單>'):
            i, j = (int(ws[pos][2:-1]), int(ws[pos + 1][2:-1]))
            pos += 2
            return span字(r, i, j, w == '<指單>')
        raise ValueError(w)
    try:
        while pos < len(ws) and ws[pos] != '<句號>':
            行.append(讀())
    except (ValueError, IndexError):
        pass
    return 行

class 文法(LogitsProcessor):

    def __init__(s, tok, r, 臂, n_prompt):
        s.tok, s.r, s.臂, s.n0 = (tok, r, 臂, n_prompt)
        s.id = {w: tok.convert_tokens_to_ids(w) for w in 詞}
        L = len(r['toks'])
        s.頭 = [s.id[f'<頭:{h}>'] for h in 頭們 if not h.startswith(('ask/', 'neg/'))]
        s.ask = [s.id['<頭:ask/1>']]
        s.參 = [s.id[f'<原:{a}>'] for a in 原們] + [s.id['<指原>'], s.id['<指單>'], s.id['<頭:neg/1>']]
        s.參 += [s.id['<數>']] if 臂 == 'B' else [s.id[f'<{c}>'] for c in r['表']]
        s.位 = [s.id[f'<@{i}>'] for i in range(min(L, 128))]
        s.inv = {v: k for k, v in s.id.items()}

    def 合法(s, ws):
        堆, 待位 = ([], 0)
        for w in ws:
            if 待位:
                待位 -= 1
                continue
            if 堆:
                父, k, n = 堆.pop()
                if k + 1 < n:
                    堆.append((父, k + 1, n))
            if w.startswith('<頭:'):
                堆.append((w, 0, int(w[3:-1].split('/')[1])))
            elif w == '<數>':
                待位 = 1
            elif w in ('<指原>', '<指單>'):
                待位 = 2
        if 待位:
            return s.位
        if not 堆:
            return s.頭 + s.ask + [s.id['<句號>']]
        if 堆[-1][0] == '<頭:ask/1>':
            return s.頭
        if 堆[-1][0] == '<頭:neg/1>':
            return [x for x in s.參 if s.inv[x] == '<數>' or s.inv[x].startswith('<N') or s.inv[x].startswith('<原:')]
        return s.參

    def __call__(s, ids, scores):
        for b in range(ids.shape[0]):
            ws = [s.inv.get(int(t), '?') for t in ids[b, s.n0:]]
            m = torch.full_like(scores[b], float('-inf'))
            m[s.合法(ws)] = 0
            scores[b] = scores[b] + m
        return scores

def 提示(r, 臂):
    句 = r['prompt'].split('\nSentence: ', 1)[1].split('\nCards:')[0]
    if 臂 == 'A':
        return r['prompt']
    if 臂 == 'B':
        t = ' '.join((f'[{i}]{w}' for i, w in enumerate(r['toks'])))
        return f'Tokens: {t}\nSentence: {句}\nSlots:'
    t = ' '.join(((f'<{c}>' if c else w.lower()) + ('' if g == 0 else '') for c, w, g in zip(r['碼'], r['toks'], r['段'])))
    sent = ' '.join((f'[{i}]' + (f'<{c}>' if c else w.lower()) for i, (c, w, g) in enumerate(zip(r['碼'], r['toks'], r['段'])) if g))
    return f'Problem: {t}\nSentence: {sent}\nSlots:'

def 目標(r, 臂):
    return '\n'.join(r['gold']) if 臂 == 'A' else ''.join(動轉詞(r['B動' if 臂 == 'B' else 'C動']))

def 重排(r, rng=None, 起=None):
    m = {}
    for k in 'PON':
        old = sorted({c for c in r['表'] if c[0] == k}, key=lambda c: int(c[1:]))
        if 起:
            if 起 + len(old) - 1 > 15:
                return None
            new = list(range(起, 起 + len(old)))
            實際索引['未見'].update(new)
        else:
            assert len(old) <= 8, '教材該先濾掉'
            new = rng.sample(range(1, 9), len(old))
            實際索引['訓練'].update(new)
        m.update({o: f'{k}{n}' for o, n in zip(old, new)})
    r2 = dict(r, 碼=[m.get(c, c) for c in r['碼']], 表={m.get(c, c): v for c, v in r['表'].items()}, C動=[['碼', m.get(a[1], a[1])] if a[0] == '碼' else a for a in r['C動']])
    return r2

def 載(g, 臂):
    tok = AutoTokenizer.from_pretrained(BASE, padding_side='left')
    tok.pad_token = tok.pad_token or tok.eos_token
    if 臂 != 'A':
        tok.add_special_tokens({'additional_special_tokens': 詞})
    with LOAD:
        M = (AutoModel if 臂 == 'D' else AutoModelForCausalLM).from_pretrained(BASE, torch_dtype=torch.float32).to(f'cuda:{g}')
    if 臂 != 'A':
        M.resize_token_embeddings(len(tok))
        E = M.get_input_embeddings().weight
        with torch.no_grad():
            R = torch.randn(21, E.shape[1], generator=torch.Generator().manual_seed(354)).to(E) * E.std()
            for w in 詞:
                if 臂 == 'Cp':
                    E[tok.convert_tokens_to_ids(w)] = E[:-len(詞)].mean(0) + torch.randn(E.shape[1], device=E.device, dtype=E.dtype) * E.std()
                else:
                    E[tok.convert_tokens_to_ids(w)] = E[:-len(詞)].mean(0) + torch.tensor(位元(w), dtype=E.dtype, device=E.device) @ R
    cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'], modules_to_save=None if 臂 == 'A' else ['embed_tokens', 'lm_head'] if 臂 != 'D' else ['embed_tokens'])
    M.gradient_checkpointing_enable()
    M.enable_input_require_grads()
    return (tok, get_peft_model(M, cfg))

def 訓生成(g, 臂):
    dev = f'cuda:{g}'
    tok, M = 載(g, 臂)
    rng = random.Random(354)
    opt = torch.optim.AdamW([p for p in M.parameters() if p.requires_grad], lr=LR)
    bs = 8
    steps = 3 if SMOKE else math.ceil(EPOCHS * len(TR) / bs)
    M.train()
    for s in range(steps):
        rows = [rng.choice(TR) for _ in range(bs)]
        rows = [重排(r, rng) if 臂 in ('C', 'Cp') else r for r in rows]
        P = [tok(提示(r, 臂), add_special_tokens=False).input_ids[-480:] for r in rows]
        C = [tok(目標(r, 臂), add_special_tokens=False).input_ids[:200] + [tok.eos_token_id] for r in rows]
        L = max((len(p) + len(c) for p, c in zip(P, C)))
        ids = torch.full((bs, L), tok.pad_token_id)
        lab = torch.full((bs, L), -100)
        att = torch.zeros(bs, L, dtype=torch.long)
        for i, (p, c) in enumerate(zip(P, C)):
            ids[i, :len(p) + len(c)] = torch.tensor(p + c)
            lab[i, len(p):len(p) + len(c)] = torch.tensor(c)
            att[i, :len(p) + len(c)] = 1
        for gr in opt.param_groups:
            gr['lr'] = LR * min(1, (s + 1) / 30) * 0.5 * (1 + math.cos(math.pi * s / steps))
        with torch.autocast('cuda', dtype=torch.float16):
            loss = M(input_ids=ids.to(dev), attention_mask=att.to(dev), labels=lab.to(dev)).loss
        loss.backward()
        torch.nn.utils.clip_grad_norm_(M.parameters(), 1.0)
        opt.step()
        opt.zero_grad()
        if (s + 1) % 50 == 0 or SMOKE:
            print(f'[{臂}] {s + 1}/{steps} {float(loss):.4f}', flush=True)
    M.eval()
    M.gradient_checkpointing_disable()
    M.config.use_cache = True

    def 讀(r):
        if r is None:
            return None
        e = tok(提示(r, 臂), return_tensors='pt', add_special_tokens=False).to(dev)
        kw = {} if 臂 == 'A' else {'logits_processor': [文法(tok, r, 臂, e.input_ids.shape[1])]}
        o = M.generate(**e, max_new_tokens=200, do_sample=False, pad_token_id=tok.pad_token_id, **kw)[0, e.input_ids.shape[1]:]
        if 臂 == 'A':
            txt = tok.decode(o, skip_special_tokens=True).strip()
            return [l for l in txt.splitlines() if l.strip()]
        return 詞轉卡(tok.convert_ids_to_tokens(o.tolist()), r)
    with torch.no_grad():
        out = {臂: [讀(r) for r in EV]}
        if 臂 in ('C', 'Cp'):
            out[臂 + '_未見'] = [讀(重排(r, 起=9)) for r in EV]
    return out
行類 = ['無'] + [h for h in 頭們 if not h.startswith(('ask/', 'neg/'))]
行類 += ['ask:' + h for h in 行類[1:]]
填類 = ['取原', '取單', '取負'] + 原們

def D標(r):
    動 = r['B動']
    pos = 0
    lc, fc, tg = ([0] * 3, [[-100] * 4 for _ in range(3)], [[0] * 12 for _ in r['toks']])
    for k in range(3):
        if 動[pos][0] == '句號':
            break
        ask = 動[pos] == ['詞', 'ask/1']
        pos += ask
        h = 動[pos][1]
        pos += 1
        key = ('ask:' if ask else '') + h
        if key not in 行類:
            return None
        lc[k] = 行類.index(key)
        for i in range(int(h.split('/')[1])):
            a = 動[pos]
            pos += 1
            neg = False
            if a == ['詞', 'neg/1']:
                neg, a = (True, 動[pos])
                pos += 1
            if a[0] == '原':
                if neg or a[1] == '未讀' or a[1] not in 填類:
                    return None
                fc[k][i] = 填類.index(a[1])
            elif a[0] == '數':
                fc[k][i] = 2 if neg else 0
                tg[a[1]][k * 4 + i] = 1
            elif a[0] == '指':
                fc[k][i] = 1 if a[3] == '單' else 0
                tg[a[1]][k * 4 + i] = 1
                for j in range(a[1] + 1, a[2] + 1):
                    tg[j][k * 4 + i] = 2
            else:
                return None
    return (lc, fc, tg) if 動[pos][0] == '句號' else None

class 標頭(nn.Module):

    def __init__(s, d):
        super().__init__()
        s.標 = nn.Linear(d, 36)
        s.行 = nn.Linear(d, len(行類))
        s.格 = nn.Embedding(4, d)
        s.填 = nn.Linear(d, len(填類))

def D輸入(tok, r):
    ids, first = ([], [])
    for c, w in zip(r['碼'], r['toks']):
        first.append(len(ids))
        ids += tok(f'<{c}>' if c else ' ' + w.lower(), add_special_tokens=False).input_ids
    ids = ids[-500:]
    off = max(0, len(first) and first[-1] - 499)
    first = [f - off for f in first]
    ids += [tok.convert_tokens_to_ids(f'<L{k}>') for k in (1, 2, 3)]
    return (ids, first)

def 訓D(g):
    dev = f'cuda:{g}'
    tok, M = 載(g, 'D')
    H = 標頭(M.config.hidden_size).to(dev)
    rng = random.Random(354)
    可 = [r for r in TR if D標(r)]
    opt = torch.optim.AdamW([p for p in M.parameters() if p.requires_grad] + list(H.parameters()), lr=LR)
    steps = 3 if SMOKE else math.ceil(EPOCHS * len(可) / 8)
    M.train()

    def 前(r):
        ids, first = D輸入(tok, r)
        with torch.autocast('cuda', dtype=torch.float16):
            h = M(input_ids=torch.tensor([ids], device=dev)).last_hidden_state[0].float()
        q = h[-3:]
        ht = h[[max(0, f) for f in first]]
        return (H.標(ht).view(len(first), 12, 3), H.行(q), H.填(q[:, None] + H.格.weight[None]))
    for s in range(steps):
        loss = 0
        for _ in range(8):
            r = 重排(rng.choice(可), rng)
            lc, fc, tg = D標(r)
            t, l, f = 前(r)
            loss = loss + F.cross_entropy(t.reshape(-1, 3), torch.tensor(tg, device=dev).reshape(-1)) + F.cross_entropy(l, torch.tensor(lc, device=dev)) + F.cross_entropy(f.reshape(-1, f.shape[-1]), torch.tensor(fc, device=dev).reshape(-1), ignore_index=-100)
        (loss / 8).backward()
        opt.step()
        opt.zero_grad()
    M.eval()

    def 讀(r):
        if r is None:
            return None
        if True:
            t, l, f = 前(r)
            P = t.softmax(-1)
            行 = []
            for k in range(3):
                c = 行類[int(l[k].argmax())]
                if c == '無':
                    continue
                ask = c.startswith('ask:')
                h = c[4:] if ask else c
                名, n = h.split('/')
                a_ = []
                for i in range(int(n)):
                    fl = 填類[int(f[k, i].argmax())]
                    if fl in ('取原', '取單', '取負'):
                        st = int(P[:, k * 4 + i, 1].argmax())
                        j = st
                        while j + 1 < len(P) and j - st < 5 and (P[j + 1, k * 4 + i, 2] > 0.5):
                            j += 1
                        v = 數值(r['toks'][st]) if st == j else None
                        v = v or span字(r, st, j, fl == '取單')
                        a_.append('-' + v if fl == '取負' else v)
                    else:
                        a_.append(fl)
                x = f"{名}({', '.join(a_)})"
                行.append(f'ask({x})' if ask else x)
            return 行
    with torch.no_grad():
        return {'D': [讀(r) for r in EV], 'D_未見': [讀(重排(r, 起=9)) for r in EV]}

def 跑(臂們, g):
    torch.cuda.set_device(g)
    for 臂 in 臂們:
        t0 = time.time()
        L = LOG['jobs'][臂] = {'gpu': g}
        try:
            outs = 訓D(g) if 臂 == 'D' else 訓生成(g, 臂)
            for 名, preds in outs.items():
                with open(f'{OUT}/pred_{名}.jsonl', 'w', encoding='utf-8') as f:
                    for r, p in zip(EV, preds):
                        if p is None:
                            continue
                        f.write(json.dumps({'set': r['set'], 'pid': r['pid'], 'n': r['n'], 'kind': r['kind'], 'pred': '\n'.join(p)}, ensure_ascii=False) + '\n')
            L['secs'] = round(time.time() - t0)
        except Exception:
            L['error'] = traceback.format_exc()[-2000:]
            print(臂, L['error'], flush=True)
        torch.cuda.empty_cache()
LOG['教材'] = {'train 全部': n_TR全, '每類代號 ≤7（用這份）': len(TR)}
跑(['A', 'B', 'C', 'Cp', 'D'], 0)
LOG['索引檢查'] = {'訓練全在 1..8': all((1 <= i <= 8 for i in 實際索引['訓練'])), '未見全在 9..15': all((9 <= i <= 15 for i in 實際索引['未見'])), '不重疊': not 實際索引['訓練'] & 實際索引['未見'], '訓練': sorted(實際索引['訓練']), '未見': sorted(實際索引['未見'])}
json.dump(LOG, open(f'{OUT}/log.json', 'w'), ensure_ascii=False, indent=1)
print('done', json.dumps(LOG, ensure_ascii=False)[:2000], flush=True)
