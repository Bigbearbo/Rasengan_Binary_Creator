# -*- coding: utf-8 -*-
from __future__ import annotations
import concurrent.futures as cf
import hashlib
import io
import json
import random
import re
import sys
import threading
import time
import zipfile
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
sys.path.insert(0, str(PARENT))
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ai-call')
import 校正卡 as K
APP = Path('__internal__/視窗AI(APP)用')
PACK_ZIP = APP / '20261127_給視窗GPT_世界引擎輸入包_資訊句.zip'
OUT_ZIP = APP / '20261128_給視窗GPT_世界引擎輸入包_資訊句_校正版.zip'
OUT_MD = APP / '20261128_給視窗GPT_世界引擎輸入包_資訊句_校正版.md'
GPT_PACK = APP / '20261128_給視窗GPT_讀題卡重填_題目.md'
CACHE = HERE / '重填_快取.jsonl'
RES = HERE / 'result.json'
SEED = 20261128
每分鐘 = 20
_lk = threading.Lock()
ST = {'叫': 0, '快取': 0, '429': 0, '失敗': 0, '停': False, '上次': 0.0}
_cache = None

class 停下(RuntimeError):
    pass

def _ck(p):
    return hashlib.sha1(p.encode()).hexdigest()

def _load_cache():
    global _cache
    if _cache is None:
        _cache = {}
        if CACHE.exists():
            for x in CACHE.read_text(encoding='utf-8').splitlines():
                try:
                    r = json.loads(x)
                    _cache[r['k']] = r['t']
                except (ValueError, KeyError):
                    pass
    return _cache

def 問(prompt):
    import urllib.error
    import 免費AI池 as pool
    c = _load_cache()
    k = _ck(prompt)
    if k in c:
        ST['快取'] += 1
        return c[k]
    if ST['停']:
        raise 停下('429 太多，停')
    with _lk:
        wait = ST['上次'] + 60 / 每分鐘 - time.time()
        if wait > 0:
            time.sleep(wait)
        ST['上次'] = time.time()
        ST['叫'] += 1
    t = ''
    for att in range(2):
        try:
            t = pool.ask('nvidia', prompt, max_tokens=1600, timeout=100) or ''
            break
        except urllib.error.HTTPError as e:
            if e.code == 429:
                with _lk:
                    ST['429'] += 1
                    if ST['429'] >= 6:
                        ST['停'] = True
                time.sleep(20)
                continue
            ST['失敗'] += 1
            break
        except Exception:
            ST['失敗'] += 1
            time.sleep(5)
    t = re.sub('<think>.*?</think>', '', t, flags=re.S).strip()
    if t:
        with _lk:
            c[k] = t
            with open(CACHE, 'a', encoding='utf-8') as f:
                f.write(json.dumps({'k': k, 't': t}, ensure_ascii=False) + '\n')
    return t

def 變形驗(pid, q, sents, card, 份, rng):
    F = K.env()['F']
    e = K.評(sents, card)[0]
    ref = e.get('lines') or []
    out = []
    if e['status'] != 'ok' or not ref:
        return [{'判': '換不出', '原因': '改後卡重現不 ok'}]
    for i in range(份):
        v = F.變形(q, ref, rng)
        if '失敗' in v:
            out.append({'判': '換不出', '原因': v['失敗'][:80]})
            if v['失敗'].startswith('題目沒有'):
                break
            continue
        s2 = F.R.sentences(v['q'])
        lines2, _ = F.模型讀題(s2, 模型=問)
        r2 = F.回饋修正(s2, lines2, 來回次數=1, 模型=問)
        j = K.env()['S'].judge(r2['value'], v['標答']) if r2['status'] == 'ok' else '拒'
        out.append({'判': j, '換數字題': v['q'], '對位': v['map'], '部分換': v['部分換'], '新答': r2['value'], '讀法': [b for _, b in lines2][:12]})
    return out

def _vstat(xs):
    c = Counter((x['判'] for x in xs))
    return {k: c.get(k, 0) for k in ('對', '錯', '拒', '換不出')}

def cmd_驗候選(a):
    PR = K._pr()
    G = [g for g in K.載入().values() if g['狀態'] == '候選' and g.get('新卡')]
    pri = {'v5補v7': 0, 'R6跨句歸位': 1, '#352填表': 2}
    random.Random(SEED).shuffle(G)
    G = sorted(G, key=lambda g: pri.get(g.get('來源'), 3))[:a.上限]
    jobs = [(g, random.Random(f"{SEED}|{g['組']}")) for g in G]

    def run(job):
        g, r = job
        P = PR[g['題號']]
        try:
            vs = 變形驗(g['題號'], P['q'], P['句'], g['新卡'], a.份, r)
        except 停下:
            return (g, None)
        return (g, vs)
    done = []
    with cf.ThreadPoolExecutor(2) as ex:
        for g, vs in ex.map(run, jobs):
            if vs is None:
                done.append({'組': g['組'], '判': '沒跑（429 停）'})
                continue
            st = _vstat(vs)
            up = K.變形判定(st)
            if up:
                K.升級(g['組'], '已驗', {'實驗': '校正卡 第7步 驗候選（程式換數字＋NIM 池從零讀 v7＋回饋 1 回合）', '變形': st, '檔': '資訊句/校正卡/result.json「驗候選」'})
            done.append({'組': g['組'], '題號': g['題號'], '來源': g.get('來源'), '變形': st, '升已驗': up, '件': [{k: x.get(k) for k in ('判', '換數字題', '對位', '新答', '原因')} for x in vs]})
            print(g['題號'], st, '升' if up else '', flush=True)
    res = _res()
    res['驗候選'] = {'說明': '候選組各做換數字變形（份數 %d），小模型 NIM 池從零讀 v7 提示＋回饋 1 回合；變形對≥1、錯=0 → 已驗' % a.份, '組數': len(G), '升已驗': sum((bool(x.get('升已驗')) for x in done)), '變形件': dict(sum((Counter(x['變形']) for x in done if '變形' in x), Counter())), '呼叫': dict(ST), '組': done}
    _save(res)
    print(json.dumps({k: v for k, v in res['驗候選'].items() if k != '組'}, ensure_ascii=False))

def 讀包(path=PACK_ZIP):
    with zipfile.ZipFile(path) as z:
        name = next((n for n in z.namelist() if n.endswith('problems.jsonl')))
        rows = [json.loads(x) for x in z.read(name).decode('utf-8').split('\n') if x.strip()]
    return rows

def 包行(lines):
    return [(K.句號(b, 0), K.正規(b) + '.') for b in lines]

def 檢查(sents, lines):
    e, rows, fix = K.評(sents, lines)
    why = str(e.get('拒答原因') or '')
    cls = set()
    for r in rows or []:
        g = str(r.get('守門') or '')
        if g.startswith('數字無出處'):
            cls.add('數字無出處')
        elif g.startswith('數字與單位不符'):
            cls.add('單位')
    if e['status'] != 'ok':
        if why.startswith(('換算單位不符', '單位不符')):
            cls.add('單位')
        if why.startswith(('所求', '指代找不到', '找不到量', '資料不足')) or ('所求' in why and (not why.startswith('未讀跟所求有關'))):
            cls.add('所求窄化')
        if why.startswith(('有字面數沒用到', '未讀跟所求有關')):
            cls.add('未用事實')
    return (e, rows, cls)

def cmd_重填(a):
    F = K.env()['F']
    PR = K._pr()
    pack = 讀包()
    rng = random.Random(SEED)
    order = list(range(len(pack)))
    rng.shuffle(order)
    picked, scan = ([], Counter())
    for i in order:
        x = pack[i]
        p = x['id']
        if not K._可用(p) or p not in PR:
            continue
        lines = 包行(x['reads']['A']['lines'])
        if not lines:
            scan['A 讀是空的'] += 1
            continue
        sents = x['sentences']
        e, rows, cls = 檢查(sents, lines)
        scan['掃'] += 1
        for c in cls:
            scan[c] += 1
        if e['status'] == 'ok' or not cls:
            continue
        items = F.指正(sents, lines, e, rows)
        if not items:
            scan['有標錯但產生不出指正'] += 1
            continue
        picked.append({'題號': p, 'q': x['question'], '句': sents, 'lines': lines, '類': sorted(cls), '前': e, '讀來源': x.get('讀來源')})
        if len(picked) >= a.題:
            break
    print('抽到', len(picked), dict(scan), flush=True)

    def run(it):
        try:
            r = F.回饋修正(it['句'], it['lines'], 來回次數=1, 模型=問)
        except 停下:
            return (it, None)
        return (it, r)
    done = []
    with cf.ThreadPoolExecutor(2) as ex:
        for it, r in ex.map(run, picked):
            done.append((it, r))
            print('重填', len(done), it['題號'], None if r is None else (r['status'], r['value']), flush=True)
    rows_out, c0, c1, ids = ([], Counter(), Counter(), {'救': [], '新錯': []})
    left = []
    for it, r in done:
        p = it['題號']
        j0 = K.判(p, it['前'])
        if r is None:
            left.append(it)
            rows_out.append({'題號': p, '類': it['類'], '前': j0, '後': '沒跑（429 停）'})
            c0[j0] += 1
            c1[j0] += 1
            continue
        h = next((x for x in reversed(r['回合']) if x.get('status') == 'ok'), None)
        j1 = K.判(p, {'status': r['status'], 'value': r['value']})
        c0[j0] += 1
        c1[j1] += 1
        new = [(int(n), b) for n, b in (h or r['回合'][-1]).get('lines') or it['lines']]
        changed = sorted((K.正規(b) for _, b in new)) != sorted((K.正規(b) for _, b in it['lines']))
        row = {'題號': p, '類': it['類'], '前': j0, '後': j1, '卡有改': changed, '拒因前': it['前'].get('拒答原因'), '拒因後': None if r['status'] == 'ok' else r['回合'][-1].get('拒答原因'), '指正': r['回合'][1].get('指正') if len(r['回合']) > 1 else None, '改後卡': [b for _, b in new]}
        if j0 != '對' and j1 == '對':
            ids['救'].append(p)
            try:
                vs = 變形驗(p, it['q'], it['句'], new, a.份, random.Random(f'{SEED}|{p}'))
            except 停下:
                vs = [{'判': '換不出', '原因': '429 停，變形沒跑'}]
            st = _vstat(vs)
            ok = K.變形判定(st)
            row['變形'] = st
            row['變形件'] = [{k: x.get(k) for k in ('判', '換數字題', '新答', '原因')} for x in vs]
            ev = {'實驗': '校正卡 第7步 重填迴圈（世界引擎輸入包 A 讀；程式檢查標錯 → 回饋修正 指正模式，NIM 池，來回 1）', '檔': '資訊句/校正卡/result.json「重填」', '程式檢查': it['類'], '重現': {'程式腦': r['value'], '判': '對'}, '凍結後判對': True, '變形': st | {'來源': '程式換數字＋NIM 池從零讀 v7＋回饋 1 回合'}}
            row['登記'] = K.登記卡(p, it['lines'], new, (it.get('讀來源') or 'v7') + '/A', ev, '程式檢查＋小模型（NIM 池）＋Claude子代理-校正卡', '已驗' if ok else '候選', 來源='重填迴圈')
            row['狀態'] = '已驗' if ok else '候選'
        elif j1 == '錯' and j0 != '錯':
            ids['新錯'].append(p)
        rows_out.append(row)
    if left:
        寫GPT包(left)
    res = _res()
    res['重填'] = {'說明': f'世界引擎輸入包 3,120 題固定種子 {SEED} 打亂，A 讀（v7，無則 v5）跑程式檢查，取前 {a.題} 題有標錯且指正得出的；回饋修正 指正模式來回 1（NIM 池輪流、並行 2、每分鐘 ≤20）；全部重填完才判分', '掃描': dict(scan), '題數': len(picked), '前': dict(c0), '後': dict(c1), '卡被改': sum((bool(x.get('卡有改')) for x in rows_out)), '救': ids['救'], '新錯': ids['新錯'], '救後換數字也對（已驗）': [x['題號'] for x in rows_out if x.get('狀態') == '已驗'], '類別×後': {c: dict(Counter((x['後'] for x in rows_out if c in x['類']))) for c in ('數字無出處', '單位', '所求窄化', '未用事實')}, '沒跑（交GPT）': [x['題號'] for x in left], '呼叫': dict(ST), '題': rows_out}
    _save(res)
    print(json.dumps({k: v for k, v in res['重填'].items() if k != '題'}, ensure_ascii=False, default=str))

def 寫GPT包(items):
    F = K.env()['F']
    parts = ['# 給視窗GPT：讀題卡重填（2026-11-28，Claude子代理-校正卡）\n\n世界引擎輸入包的卡，程式檢查標錯、NIM 小模型重填 1 回合後仍拒（或 NIM 限流沒跑到）的題交你。每題：原題斷句、目前的資訊句、程式找到的問題。請照每題最後的規則只重寫被指出的句號，回覆存成 `20261128_給視窗GPT_讀題卡重填_回覆.md`，格式：`### 題號` 下一行一句 `#n: line`。本機用 回饋修正.套回 換行、重跑全部守門、凍結後判分，判對再做換數字變形。\n']
    for it in items:
        e, rows, _ = 檢查(it['句'], it['lines'])
        its = F.指正(it['句'], it['lines'], e, rows)
        parts.append(f"\n### {it['題號']}\n" + F.指正文字(it['句'], it['lines'], its).split('\n\n', 2)[-1] + '\n')
    GPT_PACK.write_text(''.join(parts), encoding='utf-8')

def cmd_出包(a):
    pack = 讀包()
    out, c = ([], Counter())
    for x in pack:
        p = x['id']
        base = 包行(x['reads']['A']['lines'])
        t = K.取卡(p, base=base)
        y = dict(x)
        if t['套用']:
            sents = x['sentences']
            y['reads'] = dict(x['reads'])
            y['reads']['A'] = {'status': '校正卡', '拒答原因': None, 'lines': [f'''{K.正規(b)}. "{(sents[n - 1] if 1 <= n <= len(sents) else '')}" #{n}''' for n, b in t['lines']]}
            y['校正'] = [{'組': g['組'], '方式': g['方式']} for g in t['套用']]
            y['讀來源'] = f"{x.get('讀來源')}＋校正卡"
            c['換成校正卡'] += 1
        out.append(y)
    buf = io.BytesIO()
    with zipfile.ZipFile(PACK_ZIP) as zin, zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zout:
        for n in zin.namelist():
            data = zin.read(n)
            if n.endswith('problems.jsonl'):
                data = ('\n'.join((json.dumps(r, ensure_ascii=False) for r in out)) + '\n').encode('utf-8')
            zout.writestr(n, data)
    OUT_ZIP.write_bytes(buf.getvalue())
    ch = [r for r in out if r.get('校正')]
    OUT_MD.write_text(f"# 給視窗GPT／G1：世界引擎輸入包（資訊句，校正版，2026-11-28）\n\n跟 `{PACK_ZIP.name}` 同格式、同 3,120 題；只差：有「已驗」校正卡的題，`reads.A` 換成校正卡（`status`＝`校正卡`，多一欄 `校正`＝用了哪一組更正、逐句或整卡），`讀來源` 後面加「＋校正卡」。B 讀不動。\n這次換掉 {len(ch)} 題：{', '.join((r['id'] for r in ch))}。\n\n已驗＝凍結後程式腦判對，而且程式換數字的變形題由另一次獨立讀題也答對（至少 1 個對、0 個錯）。校正紀錄：`專案\\手搓算術\\語法模組\\資訊句\\校正卡\\校正紀錄.jsonl`；取卡：`校正卡.取卡(題號)`。\nG1 之後請吃這份；正式差集仍由本機跑。\n", encoding='utf-8')
    res = _res()
    res['校正版輸入包'] = {'檔': str(OUT_ZIP), '說明檔': str(OUT_MD), '題數': len(out), **dict(c), '換掉的題': [{'題號': r['id'], '校正': r['校正']} for r in ch]}
    _save(res)
    print(json.dumps(res['校正版輸入包'], ensure_ascii=False))

def _res():
    return json.loads(RES.read_text(encoding='utf-8')) if RES.exists() else {}

def _save(res):
    RES.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    v = sp.add_parser('驗候選')
    v.add_argument('--份', type=int, default=1)
    v.add_argument('--上限', type=int, default=20)
    r = sp.add_parser('重填')
    r.add_argument('--題', type=int, default=60)
    r.add_argument('--份', type=int, default=2)
    sp.add_parser('出包')
    a = ap.parse_args()
    {'驗候選': cmd_驗候選, '重填': cmd_重填, '出包': cmd_出包}[a.cmd](a)
