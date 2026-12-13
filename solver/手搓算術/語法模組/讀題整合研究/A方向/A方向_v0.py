# -*- coding: utf-8 -*-
import collections, hashlib, json, os, random, sys, time
from fractions import Fraction as F
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
W2 = os.path.join(GM, '讀題統合v2_視窗Claude', '正規句試跑')
for p in (os.path.join(GM, '資訊句'), os.path.join(GM, '讀題整合研究'), W2, GM, '__internal__/ai-call'):
    if p not in sys.path:
        sys.path.insert(0, p)
_argv, sys.argv = (sys.argv, sys.argv[:1])
import 量_兩種寫法 as W
import 考v2_程式讀題 as K
import 填表_引導閱讀 as L
import 填表讀題 as T
import 填表_G1影子 as G1
import 範圍守門
sys.argv = _argv
import importlib.util as _u
_s = _u.spec_from_file_location('隱私篩', '__internal__/隱私篩.py')
PRIV = _u.module_from_spec(_s)
_s.loader.exec_module(PRIV)
家, 模型 = ('nvidia', 'nvidia/nemotron-3.5-lightning-30b-a3b')
只快取 = '只快取' in sys.argv[1:]
CACHE = os.path.join(HERE, 'A方向_v0_快取.jsonl')
OUT = os.path.join(HERE, 'result.json')
計 = collections.Counter()

def 指紋(提示, 設定):
    h = hashlib.sha256(提示.encode('utf-8')).hexdigest()
    return hashlib.sha256(json.dumps([家, 模型, h, 設定], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:24]

def _讀快取():
    d = {}
    if os.path.exists(CACHE):
        for l in open(CACHE, encoding='utf-8'):
            if l.strip():
                x = json.loads(l)
                d[x['指紋']] = x
    return d
快 = _讀快取()

def 問(prompts, maxtok):
    import 免費AI池 as pool
    設定 = {'max_tokens': max(int(maxtok), 40), 'timeout': 90}
    outs = []
    for p in prompts:
        ok, p2, why = PRIV.check(p)
        if not ok:
            計['隱私擋'] += 1
            outs.append(None)
            continue
        k = 指紋(p2, 設定)
        if k in 快:
            計['命中'] += 1
            outs.append(快[k]['回'])
            continue
        if 只快取:
            計['快取沒有'] += 1
            outs.append(None)
            continue
        t = None
        for i in range(3):
            try:
                time.sleep(random.uniform(1.5, 3.5))
                t = pool.ask(家, p2, model=模型, max_tokens=設定['max_tokens'], timeout=設定['timeout'])
                計['新呼叫'] += 1
                break
            except Exception as e:
                計['重試'] += 1
                time.sleep(random.uniform(8, 20))
        if t is not None:
            列 = {'指紋': k, '家': 家, '模型': 模型, '提示雜湊': hashlib.sha256(p2.encode()).hexdigest()[:16], '設定': 設定, '回': t}
            快[k] = 列
            open(CACHE, 'a', encoding='utf-8').write(json.dumps(列, ensure_ascii=False) + '\n')
        outs.append(t)
    return (outs, 0.0)
L._ask = 問
L.PROG2 = True

def _值(v, g):
    try:
        return '對' if F(str(v)) == F(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def 判短(p, g):
    t = p.t
    tb = p.table(getattr(p, 'qrel', None) or '_')
    v = {'表': tb, 'qrel': getattr(p, 'qrel', None), '鏈': p.chain}
    brain = T.跑(t, T.解析表(tb), 覆蓋線=False, G1影子=False) if v['qrel'] else {'status': 'refused', 'value': None, '拒答原因': '所求沒問出來'}
    out = {}
    for typ in (False, True):
        for strict in (False, True):
            b = brain
            if typ and v['qrel'] and (not L.型別(t['Q'], v['qrel'])):
                b = {'status': 'refused', 'value': None, '拒答原因': '所求型別檢查'}
            if strict and (why := L.必要格拒(v, t)):
                b = {'status': 'refused', 'value': None, '拒答原因': '必要格被拒：' + why}
            tag = ('＋型別' if typ else '') + ('＋必要格' if strict else '')
            for g1, bb in (('G1關', b), ('G1開', G1.套用(t, b))):
                out[g1 + tag] = ('拒' if bb.get('status') != 'ok' else _值(bb.get('value'), g), bb.get('value'), bb.get('拒答原因'))
    return (out, brain, v)
主檔 = 'G1開＋型別＋必要格'

def 跑(題們, tag):
    逐 = {}
    待 = {}
    for pid, q, g in 題們:
        r = K.主線(q)
        if r['status'] == 'ok':
            逐[pid] = {'標答': g, '路由': '①程式：' + r['路由'], '值': r['value'], '判': _值(r['value'], g), '短問題數': 0}
        else:
            逐[pid] = {'標答': g, '①拒因': str(r.get('逐句多路拒因'))[:160]}
            待[pid] = q
    print(tag, '①程式讀：答', len(題們) - len(待), '／拒', len(待), flush=True)
    P, _ = L._run(待, tag) if 待 else ({}, 0)
    for pid, p in P.items():
        g = 逐[pid]['標答']
        res, brain, v = 判短(p, g)
        問過 = [c for c in p.chain if c.get('答') is not None]
        j, val, why = res[主檔]
        逐[pid].update({'路由': '②短問題', '判': j, '值': val, '拒因': why or (None if j != '拒' else brain.get('拒答原因')), '短問題數': len(問過), '各檔': {k: x[0] for k, x in res.items()}, '鏈': p.chain, '表': v['表'], 'qrel': v['qrel']})
    return 逐

def 統計(逐):
    c = collections.Counter((x['判'] for x in 逐.values()))
    各 = collections.defaultdict(collections.Counter)
    for x in 逐.values():
        for k, j in (x.get('各檔') or {}).items():
            各[k][j] += 1
        if '各檔' not in x:
            for k in 各.keys() or []:
                pass
    return dict(c)

def main():
    題們 = [(p, q, g) for p, q, g in W.題目們() if 範圍守門.可用(p, q)]
    if '換數字' in sys.argv[1:]:
        X = json.load(open(os.path.join(HERE, '換數字題.json'), encoding='utf-8'))
        逐 = 跑([(x['題號'], x['q'], x['標答']) for x in X], '換數字')
        d = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
        d['換數字'] = {'統計': 統計(逐), '逐題': 逐, '計數': dict(計)}
        json.dump(d, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
        print('換數字', 統計(逐), dict(計))
        return
    逐 = 跑(題們, '38題')
    舊 = json.load(open(os.path.join(W2, 'result_兩種寫法_legacy76.json'), encoding='utf-8'))
    列式 = {x['題號']: x['列式']['判'] for x in 舊['逐題']}
    事件 = {x['題號']: x['事件']['判'] for x in 舊['逐題']}
    短題 = [x for x in 逐.values() if x['路由'] == '②短問題']
    拒因 = collections.Counter(((x.get('拒因') or '')[:40] for x in 逐.values() if x['判'] == '拒'))
    各檔 = collections.defaultdict(collections.Counter)
    for x in 逐.values():
        for k in x.get('各檔') or {}:
            pass
    for k in 短題[0]['各檔'] if 短題 else {}:
        for x in 逐.values():
            各檔[k][x['各檔'][k] if '各檔' in x else x['判']] += 1
    out = {'說明': __doc__.split('\n\n')[1].strip(), '服務商': 家, '模型': 模型, '題數': len(逐), '主檔': 主檔, 'A_v0': 統計(逐), '①程式讀': dict(collections.Counter((x['判'] for x in 逐.values() if x['路由'].startswith('①')))), '②短問題': dict(collections.Counter((x['判'] for x in 短題))), '各檔（①＋②）': {k: dict(v) for k, v in 各檔.items()}, '列式（legacy76 同批）': dict(collections.Counter((列式.get(p, '沒有') for p in 逐))), '事件（legacy76 同批）': dict(collections.Counter((事件.get(p, '沒有') for p in 逐))), '平均短問題數（全部 38 題）': round(sum((x['短問題數'] for x in 逐.values())) / max(len(逐), 1), 2), '平均短問題數（走②的題）': round(sum((x['短問題數'] for x in 短題)) / max(len(短題), 1), 2), '拒因前幾名': 拒因.most_common(8), '計數': dict(計), '對照': {p: {'A': 逐[p]['判'], '列式': 列式.get(p), '事件': 事件.get(p)} for p in 逐}, '逐題': 逐}
    json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print(json.dumps({k: v for k, v in out.items() if k not in ('逐題', '對照', '說明')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
