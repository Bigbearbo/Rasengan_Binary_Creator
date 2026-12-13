# -*- coding: utf-8 -*-
import sys, json, argparse, concurrent.futures as cf, collections, pickle
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import 變形題工廠 as F
S = F.S
DSP = F.OUTD / 'ds讀結果.json'
WHO = 'Claude子代理-變形題DeepSeek'

def setup():
    S.setup()
    R = S.R
    R.ds = S.REAL_DS
    R.CACHE = F.OUTD / '讀題快取_ds.jsonl'
    R._cache = None
    R.WHO = WHO
    R.use_prompt('v7')
    S._wrap_guards()
    R._未用資訊.set(S.MODE)
    return R

def cmd_read(a):
    R = setup()
    rows = [json.loads(l) for l in F.JL.read_text(encoding='utf-8').splitlines()]
    done = json.loads(DSP.read_text(encoding='utf-8')) if DSP.exists() else {}
    todo = [r for r in rows if r['id'] not in done]
    stop = {'x': False}

    def one(r):
        if stop['x']:
            return (r['id'], None)
        x = R.read_once_ext('dsvar-' + r['id'], 'A', R.sentences(r['q']))
        d = S.slim(x) | {'err': (x.get('rec') or {}).get('err')}
        if d['err'] and '上限' in d['err']:
            stop['x'] = True
            return (r['id'], None)
        return (r['id'], d)
    with cf.ThreadPoolExecutor(a.並行) as ex:
        for f in cf.as_completed([ex.submit(one, r) for r in todo]):
            i, d = f.result()
            if d is not None:
                done[i] = d
    DSP.write_text(json.dumps(done, ensure_ascii=False), encoding='utf-8')
    print('進度', len(done), '/', len(rows), '停於上限' if stop['x'] else '完')

def cmd_judge(a):
    S.setup()
    rows = {json.loads(l)['id']: json.loads(l) for l in F.JL.read_text(encoding='utf-8').splitlines()}
    done = json.loads(DSP.read_text(encoding='utf-8'))
    PR = pickle.loads(S.PKL.read_bytes())
    cnt = {t: collections.Counter() for t in 'ab'}
    bad = []
    ref = []
    for i, d in done.items():
        r = rows[i]
        t = r['型']
        if d.get('err'):
            cnt[t]['讀失敗'] += 1
            continue
        if d['status'] != 'ok':
            cnt[t]['拒'] += 1
            ref.append((r, d))
            continue
        j = S.judge(d['value'], r['答'])
        cnt[t][j] += 1
        if j == '錯':
            bad.append((r, d))
    out = {'說明': '原題皆 DeepSeek v7 A 讀對（選題條件），配對基準＝100%', '進度': f'{len(done)}/{len(rows)}', 'a': dict(cnt['a']), 'b': dict(cnt['b'])}

    def ex(r, d):
        return {'id': r['id'], '原句': r['原q'], '新句': r['q'], '標答': r['答'], '數字對應': r.get('數字對應'), '新讀值': d.get('value'), '拒因': d.get('拒答原因'), '原讀法': PR[r['原題']]['源']['v7']['A']['lines'], '新讀法': d['lines']}
    out['變錯'] = [ex(r, d) for r, d in bad]
    out['變拒例'] = [ex(r, d) for r, d in ref[:8]]
    (F.OUTD / 'ds配對判分.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: out[k] for k in ('進度', 'a', 'b')}, ensure_ascii=False), '變錯', len(bad))
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['讀', '判'])
    ap.add_argument('--並行', type=int, default=6)
    a = ap.parse_args()
    (cmd_read if a.cmd == '讀' else cmd_judge)(a)
