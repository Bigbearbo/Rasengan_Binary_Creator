# -*- coding: utf-8 -*-
import collections, json, random, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[2]
V4 = HERE.parent / 'v4句到卡' / '資料'
NEW = MOD / '讀題整合研究' / '讀題器資料' / 'v2換說法' / '句到卡_換說法.jsonl'
OUT = HERE / '資料'
SEED = 3545
卡數 = '(?<![\\w./])\\d+(?![\\w.]|/\\d)'
句數 = '(?<![\\d.])\\d+(?:,\\d{3})*(?!\\d|\\.\\d)'
字數 = {w: str(i) for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
字數.update(thirty='30', forty='40', fifty='50', sixty='60', seventy='70', eighty='80', ninety='90', hundred='100', thousand='1000', dozen='12', triple='3', thrice='3', quarter='4', third='3')
整數 = '(?<![\\d.,/])\\d+(?![\\d]|[.,/]\\d)'

def 句內數(s):
    有 = {x.replace(',', '') for x in re.findall(句數, s)}
    有 |= {字數[w] for w in re.findall('[a-z]+', s.lower()) if w in 字數}
    return 有

def 外來(行, s):
    有 = 句內數(s)
    return sorted({x for l in 行 for x in re.findall(卡數, l) if x not in 有 and int(x) > 2})

def 提示(題, 句):
    return f'Problem: {題}\nSentence: {句}\nCards:\n'

def 拆(p):
    return (p.split('Problem: ', 1)[1].split('\nSentence: ')[0], p.split('\nSentence: ', 1)[1].split('\nCards:')[0])

def rd(p):
    return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]

def 別句換數(題, 句, 卡, rng):
    i = 題.find(句)
    if i < 0:
        return None
    前, 後 = (題[:i], 題[i + len(句):])
    禁 = 句內數(句) | set(re.findall(卡數, 卡))
    n = [0]

    def sw(m):
        x = m.group(0)
        for _ in range(50):
            y = str(max(3, int(int(x) * rng.uniform(0.4, 2.2)) + rng.randint(1, 9)))
            if y != x and y not in 禁:
                n[0] += 1
                return y
        return x
    前2, 後2 = (re.sub(整數, sw, 前), re.sub(整數, sw, 後))
    return 前2 + 句 + 後2 if n[0] else None

def main():
    OUT.mkdir(exist_ok=True)
    tr4, dv, v2, var = (rd(V4 / 'train.jsonl'), rd(V4 / 'dev.jsonl'), rd(V4 / 'v2.jsonl'), rd(V4 / 'var.jsonl'))
    rng = random.Random(SEED)
    計 = collections.Counter()
    train, neg = ([], [])
    for k, r in enumerate(tr4):
        題, 句 = 拆(r['prompt'])
        key = f'b{k}'
        train.append({'key': key, 'pid': r['pid'], 'n': r['n'], 'src': '正版卡', 'prompt': r['prompt'], 'completion': r['completion']})
        if 外來(r['completion'].split('\n'), 句):
            計['金卡有外來數（不做負例）'] += 1
            continue
        for j in range(2):
            t2 = 別句換數(題, 句, r['completion'], rng)
            if t2:
                neg.append({'key': key, 'j': j, 'src': '別句換數', 'prompt': 提示(t2, 句), 'completion': r['completion']})
                計['負例'] += 1
    for r in rd(NEW):
        assert r['切'] == 'train'
        p4 = next((x for x in tr4 if x['pid'] == r['題號'] and x['n'] == r['句號']), None)
        if p4 is None:
            計['換說法：v4 train 找不到原句（跳過）'] += 1
            continue
        題, 句 = 拆(p4['prompt'])
        新 = ' '.join(r['英文句'].split())
        原 = ' '.join(r['原句'].split())
        if 原 != 句 or 句 not in 題:
            計['換說法：原句對不上（跳過）'] += 1
            continue
        train.append({'key': f'n{len(train)}', 'pid': r['題號'], 'n': r['句號'], 'src': r['種類'], 'prompt': 提示(題.replace(句, 新), 新), 'completion': '\n'.join(r['卡行'])})
        計[r['種類']] += 1
    trp = {r['pid'] for r in train}
    assert not trp & {r['pid'] for r in dv}, 'train 跨 dev'
    assert not trp & {r['pid'] for r in v2}, 'train 跨 v2'
    用過 = {(r['pid'], r['n']) for r in var}
    cand = []
    for r in dv:
        題, s = 拆(r['prompt'])
        if (r['pid'], r['n']) in 用過:
            continue
        sn = re.findall('(?<![\\d.,/])\\d+(?![\\d.,/%])', s)
        cn = re.findall(卡數, r['completion'])
        if not sn or len(set(sn)) != len(sn) or set(cn) != set(sn) or any((int(x) in (0, 1) for x in sn)) or ('$' in s and ',' in s):
            continue
        cand.append((r, 題, s, sn))
    rng.shuffle(cand)
    var10 = []
    for r, 題, s, sn in cand[:10]:
        表 = {}
        for x in sn:
            while True:
                y = str(max(2, int(int(x) * rng.uniform(0.5, 1.9)) + rng.randint(1, 7)))
                if y != x and y not in 表.values() and (y not in sn):
                    break
            表[x] = y
        s2 = re.sub('(?<![\\d.,/])\\d+(?![\\d.,/%])', lambda m: 表.get(m.group(0), m.group(0)), s)
        var10.append({'pid': r['pid'], 'n': r['n'], 'kind': 'orig', 'prompt': r['prompt'], 'gold': r['completion'].split('\n')})
        var10.append({'pid': r['pid'], 'n': r['n'], 'kind': 'var', 'prompt': 提示(題.replace(s, s2), s2), 'gold': re.sub(卡數, lambda m: 表.get(m.group(0), m.group(0)), r['completion']).split('\n'), '換': 表, '卡數全在句中': True})
    for name, d in (('train', train), ('neg', neg), ('var10', var10)):
        with open(OUT / f'{name}.jsonl', 'w', encoding='utf-8') as f:
            for x in d:
                f.write(json.dumps(x, ensure_ascii=False) + '\n')
    摘 = {'train': len(train), 'train來源': dict(collections.Counter((r['src'] for r in train))), 'neg': len(neg), 'var10對數': len(var10) // 2, 'var10候選': len(cand), '計': dict(計), 'train題數': len(trp)}
    (OUT / '摘要.json').write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(摘, ensure_ascii=False, indent=1))
    ex = neg[5]
    print('負例例：', 拆(ex['prompt'])[0][:300], '\n句：', 拆(ex['prompt'])[1], '\n卡：', ex['completion'])
    print('原：', 拆(train[int(ex['key'][1:])]['prompt'])[0][:300])
    print('var10 例：', var10[1]['prompt'][-160:], var10[1]['gold'], var10[0]['gold'])
if __name__ == '__main__':
    main()
