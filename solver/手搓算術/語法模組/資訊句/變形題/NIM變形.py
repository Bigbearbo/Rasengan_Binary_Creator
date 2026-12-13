# -*- coding: utf-8 -*-
import argparse, ast, json, random, re, sys, time, glob, os, urllib.error
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent.parent
CARDS = MOD / '分層' / '變形卡'
GEN = HERE / 'NIM變形_生成.jsonl'
CAND = CARDS / 'NIM候選_1203.jsonl'
SEED_GLOBS = ['A1三十一_*.jsonl', 'A1三十二_*.jsonl', 'A1三十三_*.jsonl', 'A1三十四_*.jsonl', '讀英文十四_*.jsonl', '讀英文十五_*.jsonl', '讀英文十六_*.jsonl', '讀英文十三_*.jsonl', 'A1三十六_*.jsonl', 'A1三十七_*.jsonl', 'A1三十八_*.jsonl', 'A1三十九_*.jsonl', 'A1四十_*.jsonl', 'A1四十一_*.jsonl', '讀英文十七_*.jsonl', '讀英文十八_*.jsonl', '讀英文十九_*.jsonl', '讀英文二十_*.jsonl', '讀英文二十一_*.jsonl', '讀英文二十二_*.jsonl', 'A1四十二_*.jsonl', 'A1四十三_*.jsonl', 'A1四十四_*.jsonl', '讀英文二十三_*.jsonl', '讀英文二十四_*.jsonl', '讀英文二十五_*.jsonl', '讀英文二十六_*.jsonl', '讀英文二十七_*.jsonl', '讀英文二一_*.jsonl', '讀英文二二_*.jsonl', '讀英文二三_*.jsonl', '讀英文二四_*.jsonl', '讀英文二五_*.jsonl', '讀英文二六_*.jsonl', '讀英文二七_*.jsonl', 'A1四十五_*.jsonl', '讀英文二九_*.jsonl', 'A1四十六_*.jsonl', '使用者規則一*.jsonl', 'A1四十七_*.jsonl', 'A1四十八_*.jsonl', '使用者規則二*.jsonl', '使用者規則三*.jsonl', '讀英文三一_*.jsonl', '讀英文三二_*.jsonl', 'A1四十九*.jsonl', 'A1五十_*.jsonl', '使用者規則四*.jsonl', '使用者規則五*.jsonl', '讀英文三三*.jsonl', 'A1五十一*.jsonl', '使用者規則六*.jsonl', '使用者規則七*.jsonl', '讀英文三四*.jsonl', '讀英文三五*.jsonl', 'A1五十二*.jsonl', 'A1五十三*.jsonl', '使用者規則八*.jsonl', '讀英文三六*.jsonl', '讀英文三七*.jsonl']
SEED = 20261203
PROMPT = 'You write math word problem variants. Original problem:\n"""{q}"""\nWrite {n} variants. Each variant must: change the numbers, change person names/object names, and reword the sentences. Keep the SAME problem type and the SAME arithmetic structure (same operations in the same order). Stay a self-contained English word problem.\nFor each variant give your own answer and a single Python arithmetic expression (numbers and + - * / ( ) only) that computes it.\nOutput ONLY a JSON list, no other text, like:\n[{{"q": "...", "answer": 12, "expr": "3*4"}}, ...]'

def 種子():
    out = []
    for g in SEED_GLOBS:
        for p in sorted(CARDS.glob(g)):
            if '預設關' in p.name:
                continue
            for ln in p.read_text(encoding='utf-8').splitlines():
                try:
                    d = json.loads(ln)
                except Exception:
                    continue
                if d.get('題') and d.get('期望') not in (None, ''):
                    out.append({'種子號': d.get('題號'), '題': d['題'], '標答': str(d['期望']), '檔': p.name})
    return out

def 安全算(expr):
    if not re.fullmatch('[\\d\\s.+\\-*/()]+', expr or ''):
        return None
    try:
        t = ast.parse(expr.strip(), mode='eval')

        def ev(n):
            if isinstance(n, ast.Expression):
                return ev(n.body)
            if isinstance(n, ast.Constant):
                return Fraction(str(n.value))
            if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
                v = ev(n.operand)
                return -v if isinstance(n.op, ast.USub) else v
            if isinstance(n, ast.BinOp):
                a, b = (ev(n.left), ev(n.right))
                if isinstance(n.op, ast.Add):
                    return a + b
                if isinstance(n.op, ast.Sub):
                    return a - b
                if isinstance(n.op, ast.Mult):
                    return a * b
                if isinstance(n.op, ast.Div):
                    return a / b
            raise ValueError
        return ev(t)
    except Exception:
        return None

def 轉分(x):
    try:
        return Fraction(str(x).replace(',', '').strip())
    except Exception:
        return None

def 叫NIM(prompt):
    sys.path.insert(0, '__internal__/ai-call')
    sys.path.insert(0, '__internal__/三方討論')
    import importlib
    pool = importlib.import_module('免費AI池')
    for k in range(4):
        try:
            return pool.ask('nvidia', prompt, model='輪流', max_tokens=1500, timeout=120, no_think=True)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(20 * (k + 1) + random.uniform(0, 10))
                continue
            if k >= 1:
                raise
            time.sleep(5)
        except Exception:
            if k >= 1:
                raise
            time.sleep(5)
    raise RuntimeError('NIM 重試用盡')

def 剖(text):
    m = re.search('\\[.*\\]', text or '', re.S)
    if not m:
        return []
    try:
        return [d for d in json.loads(m.group(0)) if isinstance(d, dict)]
    except Exception:
        return []

def 出(種子數, 變形數):
    sys.path.insert(0, '__internal__/三方討論')
    import 隱私篩
    seeds = 種子()
    random.Random(SEED).shuffle(seeds)
    seeds = seeds[:種子數]
    done = set()
    if GEN.exists():
        for ln in GEN.read_text(encoding='utf-8').splitlines():
            try:
                done.add(json.loads(ln)['種子號'])
            except Exception:
                pass
    st = {'calls': 0, 'seeds': 0, 'var': 0, 'void': 0}
    with open(GEN, 'a', encoding='utf-8') as f:
        for s in seeds:
            if s['種子號'] in done:
                continue
            ok, txt, why = 隱私篩.check(s['題'])
            if not ok:
                continue
            try:
                raw = 叫NIM(PROMPT.format(q=txt, n=變形數))
                st['calls'] += 1
            except Exception as e:
                print('NIM 失敗', s['種子號'], type(e).__name__)
                continue
            st['seeds'] += 1
            for i, d in enumerate(剖(raw)[:變形數]):
                q = str(d.get('q', '')).strip()
                a = 轉分(d.get('answer'))
                v = 安全算(str(d.get('expr', '')))
                原因 = None
                if not q:
                    原因 = '無題文'
                elif a is None:
                    原因 = '答不是數'
                elif v is None:
                    原因 = '算式不可算'
                elif v != a:
                    原因 = f'算式={v} 與NIM答 {a} 不符'
                rec = {'種子號': s['種子號'], '種子題': s['題'], '種子標答': s['標答'], '序': i, '題': q, 'NIM答': str(d.get('answer')), '算式': str(d.get('expr')), '作廢': 原因}
                f.write(json.dumps(rec, ensure_ascii=False) + '\n')
                f.flush()
                st['var'] += 1
                st['void'] += bool(原因)
            print(st, flush=True)
    print('出完', st)

def 驗():
    sys.path.insert(0, str(MOD))
    import 引擎
    rows = [json.loads(l) for l in GEN.read_text(encoding='utf-8').splitlines() if l.strip()]
    done = set()
    if CAND.exists():
        for ln in CAND.read_text(encoding='utf-8').splitlines():
            try:
                d = json.loads(ln)
                done.add((d['種子號'], d['序']))
            except Exception:
                pass
    cnt = {'對': 0, '拒': 0, '錯': 0}
    with open(CAND, 'a', encoding='utf-8') as f:
        for r in rows:
            if r['作廢'] or (r['種子號'], r['序']) in done:
                continue
            try:
                x = 引擎.解(r['題'])
            except Exception as e:
                x = {'答': None, '欄': '拒', '路': None, '步驟': [f'例外 {type(e).__name__}: {str(e)[:100]}'], '標記': [], '拒因': '例外'}
            ans = x.get('答')
            nim = 轉分(r['NIM答'])
            if x.get('欄') == '拒' or ans is None:
                類 = '拒'
            elif Fraction(ans) == nim:
                類 = '對'
            else:
                類 = '錯'
            cnt[類] += 1
            out = {'種子號': r['種子號'], '序': r['序'], '類': 類, '題': r['題'], 'NIM答': r['NIM答'], '算式': r['算式'], '引擎答': str(ans) if ans is not None else None, '欄': x.get('欄'), '路': x.get('路'), '種子題': r['種子題']}
            if 類 == '錯':
                out['引擎步驟'] = x.get('步驟', [])[:20]
                out['標記'] = x.get('標記', [])
            elif 類 == '拒':
                out['拒因'] = str(x.get('拒因', ''))[:200]
            f.write(json.dumps(out, ensure_ascii=False) + '\n')
            f.flush()
    print('引擎', cnt)
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('動作', choices=['出', '驗', '全'])
    ap.add_argument('--種子數', type=int, default=50)
    ap.add_argument('--變形數', type=int, default=3)
    ap.add_argument('--不排程', action='store_true')
    a = ap.parse_args()
    if not a.不排程:
        sys.path.insert(0, '__internal__/團隊系統')
        from 排程守門 import 守門
        守門('NIM變形', 'NIM變形題 種子→NIM→引擎', mb=700, 分=10)
    if a.動作 in ('出', '全'):
        出(a.種子數, a.變形數)
    if a.動作 in ('驗', '全'):
        驗()
