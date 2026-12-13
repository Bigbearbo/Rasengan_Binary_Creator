# -*- coding: utf-8 -*-
import collections, json, random, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
V5, V4 = (HERE.parent / 'v5句到卡' / '資料', HERE.parent / 'v4句到卡' / '資料')
GZ = HERE.parents[2] / '組題器'
OUT = HERE / '資料'
SEED = 3546
卡數 = '(?<![\\w./])\\d+(?![\\w.]|/\\d)'
整數 = '(?<![\\d.,/])\\d+(?![\\d]|[.,/]\\d)'
import sys
sys.path.insert(0, str(HERE.parent / 'v5句到卡'))
from 建資料_v5 import 拆, 提示, 句內數

def rd(p):
    return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]

def 正版率(行):
    return re.sub('rate\\(([^,()]+), ([^,()]+), ([^,()]+), each\\)', lambda m: f'rate(-, {m.group(2)}, {m.group(3)}, {m.group(1)})', 行)

def 合成(禁題):
    out, 計 = ([], collections.Counter())

    def 收(編號, 英, 卡, 種):
        if 種 in 禁題:
            計['種子在 dev/v2（不收）'] += 1
            return
        句們 = re.split('(?<=[.?!])\\s+', ' '.join(英.split()))
        卡 = [正版率(c.strip().rstrip('.')) for c in 卡]
        if len(句們) != len(卡):
            計['句數≠卡數（不收）'] += 1
            return
        for n, (s, c) in enumerate(zip(句們, 卡), 1):
            out.append({'key': f's-{編號}-{n}', 'pid': 編號, 'n': n, 'src': '組題合成', 'prompt': 提示(' '.join(句們), s), 'completion': c})
        計['收題'] += 1
    for r in rd(GZ / '組題_卡.jsonl'):
        if r.get('讀得回'):
            收(r['編號'], r['英文'], r['讀回卡'], r['種子']['題號'])
        else:
            計['組題_卡 讀不回'] += 1
    for r in rd(GZ / '高階卡.jsonl'):
        if r.get('讀回') and r.get('說得出'):
            收(r['編號'], r['英文'], r['卡'], r['種子']['題號'])
        else:
            計['高階 讀不回'] += 1
    return (out, 計)

def main():
    rng = random.Random(SEED)
    base = rd(V5 / 'train.jsonl')
    neg = rd(V5 / 'neg.jsonl')
    dv, v2 = (rd(V4 / 'dev.jsonl'), rd(V4 / 'v2.jsonl'))
    禁題 = {r['pid'] for r in dv} | {r['pid'] for r in v2}
    計 = collections.Counter()
    train = [dict(r) for r in base]
    for r in base:
        _, s = 拆(r['prompt'])
        if 'rate(' in r['completion'] or re.search('\\b(each|per|every)\\b', s, re.I):
            train.append({**r, 'key': r['key'] + '+率', 'src': r['src'] + '+率加權'})
            計['率加權'] += 1
    bykey = {r['key']: r for r in base}
    cand = []
    for k, xs in collections.defaultdict(list, {}).items():
        pass
    negby = collections.defaultdict(list)
    for x in neg:
        negby[x['key']].append(x)
    for k, xs in negby.items():
        r = bykey.get(k)
        if not r:
            continue
        題, s = 拆(r['prompt'])
        有 = 句內數(s) | set(re.findall(卡數, r['completion']))
        別 = {x for x in re.findall(整數, 題.replace(s, ' ')) if int(x) > 2 and x not in 有}
        if 別:
            cand.append(k)
    rng.shuffle(cand)
    for k in cand[:1500]:
        x = negby[k][0]
        train.append({'key': k + '-neg', 'pid': bykey[k]['pid'], 'n': bykey[k]['n'], 'src': '別句換數(新尺)', 'prompt': x['prompt'], 'completion': x['completion']})
    計['負例候選（別句有外數）'] = len(cand)
    計['負例收'] = min(1500, len(cand))
    syn, 計syn = 合成(禁題)
    題們 = sorted({r['pid'] for r in syn})
    rng.shuffle(題們)
    留 = set(題們[:max(1, len(題們) // 10)])
    syn_eval = [r for r in syn if r['pid'] in 留]
    syn_tr = [r for r in syn if r['pid'] not in 留]
    上限 = int(0.25 * len(train))
    if len(syn_tr) > 上限:
        rng.shuffle(syn_tr)
        syn_tr = syn_tr[:上限]
    noSyn = list(train)
    train = train + syn_tr
    rng.shuffle(train)
    rng.shuffle(noSyn)
    trp = {r['pid'] for r in train}
    assert not trp & 禁題, 'train 跨 dev/v2'
    for name, d in (('train', train), ('train_noSyn', noSyn), ('syn_eval', syn_eval)):
        with open(OUT / f'{name}.jsonl', 'w', encoding='utf-8') as f:
            for x in d:
                f.write(json.dumps(x, ensure_ascii=False) + '\n')
    摘 = {'train': len(train), 'train_noSyn': len(noSyn), '合成佔比%': round(100 * len(syn_tr) / len(train), 1), 'train來源': dict(collections.Counter((r['src'] for r in train))), 'syn_eval句': len(syn_eval), 'syn_eval題': len(留), '計': dict(計), '合成計': dict(計syn)}
    (OUT / '摘要.json').write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(摘, ensure_ascii=False, indent=1))
    for r in [x for x in syn_tr if 'rate(' in x['completion']][:2] + syn_tr[:1]:
        print('合成例：', 拆(r['prompt'])[1], '→', r['completion'])
if __name__ == '__main__':
    main()
