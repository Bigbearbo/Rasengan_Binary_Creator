# -*- coding: utf-8 -*-
import json, random, re, sys, time, hashlib
from collections import defaultdict
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[2]
sys.path.insert(0, str(MOD))
from 取題 import 取, 是保留
import importlib.util as _u
_s = _u.spec_from_file_location('隱私篩', '__internal__/隱私篩.py')
PRIV = _u.module_from_spec(_s)
_s.loader.exec_module(PRIV)
題檔 = HERE / '上限題50.json'
快取 = HERE / '快取_上限.jsonl'
OUT = HERE / 'result_上限.json'
NIM們 = ['minimaxai/minimax-m3.1-flash', 'z-ai/glm-5.3-flash', 'nvidia/nemotron-3.5-lightning-30b-a3b']
QWEN = 'qwen3-8b（ZeroGPU）'
字 = 'ABCD'

def 題們():
    return json.loads(題檔.read_text(encoding='utf-8'))['題']

def 題面(k):
    sys.path.insert(0, str(MOD))
    import 共用前處理 as P
    ss = P.sentences(取(k)['題目'])
    return '\n'.join((f'S{i}: {s}' for i, s in enumerate(ss, 1)))

def 選項(t):
    o = list(range(len(t['選'])))
    random.Random(t['id']).shuffle(o)
    return ([t['選'][i] for i in o], o.index(0))

def 提示(t, 形):
    head = f'''Read the problem. Do not solve it. Answer one reading question about it.\n\n{題面(t['題'])}\n\nQuestion: In S{t['句號']}, fill the blank so the short sentence says what S{t['句號']} says:\n"{t['空句']}"\n'''
    if 形 == '選':
        opts = 選項(t)[0] + ['Other (none of these)']
        return head + ''.join((f'{字[i]}) {o}\n' for i, o in enumerate(opts))) + 'Reply with one letter only.'
    return head + 'Reply with only the words that go in the blank.'

def _鍵(模型, p):
    return hashlib.sha256((模型 + '\n' + p).encode('utf-8')).hexdigest()[:24]

def _快():
    d = {}
    if 快取.exists():
        for l in 快取.read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                d[x['鍵']] = x
    return d

def _記(模型, p, 回):
    with 快取.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'鍵': _鍵(模型, p), '模型': 模型, '回': 回, '時間': time.strftime('%m-%d %H:%M:%S')}, ensure_ascii=False) + '\n')

def 全部提示():
    out = []
    for t in 題們():
        assert not 是保留(t['題']), t['題']
        for 形 in ('選', '填'):
            out.append((t['id'], 形, 提示(t, 形)))
    return out

def _淨(o):
    return re.sub('<think>.*?</think>', '', o or '', flags=re.S).strip()

def 跑nim():
    sys.path.insert(0, '__internal__/ai-call')
    import 免費AI池 as pool
    d = _快()
    工 = [(m, i, f, p) for i, f, p in 全部提示() for m in NIM們]
    random.Random(1202).shuffle(工)
    n = 0
    for m, i, f, p in 工:
        if _鍵(m, p) in d:
            continue
        ok, p2, why = PRIV.check(p)
        if not ok:
            print('隱私篩擋', i, f, why)
            continue
        o = None
        for 次 in range(3):
            try:
                time.sleep(random.uniform(2.0, 4.0))
                o = _淨(pool.ask('nvidia', p2, model=m, max_tokens=300, timeout=120, no_think=True))
                break
            except Exception as e:
                print('  重試', m, type(e).__name__, str(e)[:80], flush=True)
                time.sleep(random.uniform(10, 30))
        if o is not None:
            _記(m, p, o)
            n += 1
        if n % 20 == 0:
            print('nim', n, flush=True)
    print('nim 完', n)

def 跑qwen():
    sys.path.insert(0, '__internal__/ZeroGPU')
    import zerogpu
    d = _快()
    待 = [(i, f, p) for i, f, p in 全部提示() if _鍵(QWEN, p) not in d]
    for s in range(0, len(待), 10):
        part = 待[s:s + 10]
        try:
            outs, sk = zerogpu.ask_batch([p + '\n/no_think' for _, _, p in part], max_new_tokens=200, chunk=10)
        except RuntimeError as e:
            print('ZeroGPU 停：', e)
            break
        for (i, f, p), o in zip(part, outs):
            if o is not None:
                _記(QWEN, p, _淨(o))
        print('qwen', s + len(part), '/', len(待), zerogpu._today_used(), flush=True)

def 判一(t, 形, 回):
    if 回 is None:
        return '沒跑'
    a = 回.strip()
    if not a:
        return '空'
    if 形 == '選':
        m = re.match('^\\W*([A-D])\\b', a) or re.search('\\b([A-D])\\)', a) or re.search('(?:answer|Answer)\\W*([A-D])\\b', a)
        if not m:
            return '答非所問'
        k = 字.index(m.group(1))
        if k == len(t['選']):
            return '選其他'
        return '對' if k == 選項(t)[1] else '錯'
    low = a.lower().strip().strip('"').strip()
    for r in t.get('填錯', []):
        if re.search(r, low):
            return '錯'
    if all((re.search(r, low) for r in t['填答'])) if t.get('填全') else any((re.search(r, low) for r in t['填答'])):
        return '對'
    return '錯'

def 判():
    d = _快()
    臂們 = NIM們 + [QWEN]
    rows, 表 = ([], defaultdict(lambda: defaultdict(lambda: defaultdict(int))))
    錯因 = json.loads((HERE / '錯因.json').read_text(encoding='utf-8'))['錯因']
    錯因計 = defaultdict(lambda: defaultdict(int))
    for t in 題們():
        for 形 in ('選', '填'):
            p = 提示(t, 形)
            for 臂 in 臂們:
                x = d.get(_鍵(臂, p))
                回 = x['回'] if x else None
                j = 判一(t, 形, 回)
                if j == '沒跑':
                    continue
                因 = None
                if j != '對':
                    因 = {'空': '空回', '選其他': '選其他'}.get(j) or next((v for k, v in 錯因.items() if k.startswith(f"{t['id']}|{形}|") and 臂.startswith(k.split('|')[2])), '未分類')
                    錯因計[臂][因] += 1
                rows.append({'id': t['id'], '題': t['題'], '類': t['類'], '形': 形, '臂': 臂, '判': j, '錯因': 因, '回': 回})
                for 類 in (t['類'], '全部'):
                    表[臂][f'{類}|{形}'][j] += 1
    摘 = {}
    for 臂, by in 表.items():
        摘[臂] = {k: {'題數': sum(c.values()), '對': c['對'], '對率': round(c['對'] / max(1, sum(c.values())), 3), **{kk: v for kk, v in c.items() if kk != '對'}} for k, c in sorted(by.items())}
    OUT.write_text(json.dumps({'摘要': 摘, '錯因': {k: dict(v) for k, v in 錯因計.items()}, '逐筆': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    for 臂, c in 錯因計.items():
        print('錯因', 臂, dict(c))
    for 臂, by in 摘.items():
        print('==', 臂)
        for k, c in by.items():
            print(f"  {k:8s} {c['對']}/{c['題數']} ({c['對率']:.0%})  ", {kk: v for kk, v in c.items() if kk not in ('題數', '對', '對率')})
if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else '判'
    if cmd == '印':
        for i, f, p in 全部提示()[:4]:
            print(p, '\n-----')
    else:
        {'nim': 跑nim, 'qwen': 跑qwen, '判': 判}[cmd]()
