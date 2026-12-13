# -*- coding: utf-8 -*-
import collections, hashlib, json, re, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ZeroGPU')
_argv, sys.argv = (sys.argv, sys.argv[:1])
import 逐句閱讀測驗 as X
sys.argv = _argv
import zerogpu
模型 = 'Qwen3-8B@Bigbearbo/free-reader'
設定 = {'max_new_tokens': 48}
CACHE = HERE / '快取_qwen.jsonl'
OUT = HERE / 'result_qwen臂.json'
快 = {}
if CACHE.exists():
    for l in CACHE.read_text(encoding='utf-8').splitlines():
        if l.strip():
            x = json.loads(l)
            快[x['指紋']] = x
待 = []
計 = collections.Counter()

def 指紋(p):
    h = hashlib.sha256(p.encode('utf-8')).hexdigest()
    return hashlib.sha256(json.dumps(['zerogpu', 模型, h, 設定], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:24]

def 問(p):
    k = 指紋(p)
    if k in 快:
        計['命中'] += 1
        t = 快[k]['回']
        return re.sub('<think>.*?</think>', '', t or '', flags=re.S).strip() if t else t
    if p not in 待:
        待.append(p)
    return None
X.問 = 問

def main():
    t0 = time.time()
    Q, G = X.C.官方()
    R, 來, 寫 = X.C.卡們()
    rows, 前10 = X.讀不出句們(Q, R, 寫)
    pick = X.抽樣(rows, 前10)
    for 輪 in range(1, 7):
        待.clear()
        for r in pick:
            X.讀一句(r['上文'], r['句'])
        print(f'第 {輪} 輪：新題 {len(待)}', flush=True)
        if not 待:
            break
        try:
            outs, skipped = zerogpu.ask_batch(list(待), max_new_tokens=設定['max_new_tokens'])
        except RuntimeError as e:
            print('ZeroGPU 停：', e, flush=True)
            break
        計['新呼叫'] += sum((o is not None for o in outs))
        計['略過或失敗'] += sum((o is None for o in outs))
        with CACHE.open('a', encoding='utf-8') as f:
            for p, o in zip(待, outs):
                if o is None:
                    continue
                列 = {'指紋': 指紋(p), '家': 'zerogpu', '模型': 模型, '提示雜湊': hashlib.sha256(p.encode()).hexdigest()[:16], '設定': 設定, '回': o}
                快[列['指紋']] = 列
                f.write(json.dumps(列, ensure_ascii=False) + '\n')
    逐 = []
    計類 = collections.Counter()
    型計 = collections.defaultdict(collections.Counter)
    for r in pick:
        gold = X.C.解(X.T.翻(r['卡']))
        行, 不, 記 = X.讀一句(r['上文'], r['句'])
        類 = 不 if 不 else X.判(行, gold)
        計類[類] += 1
        型計[r['類']][類] += 1
        逐.append({'題': r['題'], '句號': r['句號'], '句': r['句'], '類': r['類'], '行': 行, '判': 類, '問答': 記['題']})
    型表 = sorted(((c, dict(v), v['對'] / sum(v.values())) for c, v in 型計.items() if sum(v.values()) >= 5), key=lambda t: -t[2])
    res = {'模型': 模型, '設定': 設定, '逐句四類': dict(計類), '依句型（≥5 句）正確率': [{'句型': c, '計': v, '對率': round(x, 3)} for c, v, x in 型表], '呼叫': dict(計), 'ZeroGPU 今天': zerogpu._today_used(), '秒': round(time.time() - t0, 1), '平均每句問幾題': round(sum((len(x['問答']) for x in 逐)) / max(1, len(逐)), 2), '逐句': 逐}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('Qwen 臂', dict(計類), dict(計), res['ZeroGPU 今天'])
if __name__ == '__main__':
    main()
