# -*- coding: utf-8 -*-
import collections, json, random, re
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[2]
SRC = MOD / '讀題整合研究' / '讀題器資料' / 'v1' / '句到卡.jsonl'
V2 = MOD / '讀題整合研究' / 'A方向' / '閱讀測驗v2' / '樣本.json'
GSM = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
OUT = HERE / '資料'
SEED = 354
卡數 = '(?<![\\w./])\\d+(?![\\w.]|/\\d)'

def 提示(題, 句):
    return f'Problem: {題}\nSentence: {句}\nCards:\n'

def main():
    OUT.mkdir(exist_ok=True)
    題文 = [json.loads(x)['question'] for x in GSM.read_text(encoding='utf-8').splitlines() if x.strip()]

    def 題(pid):
        assert pid.startswith('train-'), pid
        return ' '.join(題文[int(pid.split('-')[1])].split())
    rows = [json.loads(x) for x in SRC.read_text(encoding='utf-8').splitlines() if x.strip()]
    寫法計 = collections.Counter(((r['寫法'], r['切']) for r in rows))
    pk = [r for r in rows if r['寫法'].startswith('正版卡')]
    樣 = json.loads(V2.read_text(encoding='utf-8'))['rows']
    v2題 = {p['題'] for p in 樣}
    v2句 = {' '.join(p['原句'].split()).lower() for p in 樣}
    tr, dv, 剔 = ([], [], collections.Counter())
    for r in pk:
        s = ' '.join(r['英文句'].split())
        rec = {'pid': r['題號'], 'n': r['句號'], 'prompt': 提示(題(r['題號']), s), 'completion': '\n'.join(r['卡行']), 'src': '正版卡'}
        if r['切'] == 'train':
            if r['題號'] in v2題:
                剔['train：v2 題號'] += 1
                continue
            if s.lower() in v2句:
                剔['train：v2 同句'] += 1
                continue
            tr.append(rec)
        else:
            dv.append(rec)
    assert not {r['pid'] for r in tr} & {r['pid'] for r in dv}
    assert not {r['pid'] for r in tr} & v2題
    v2 = [{'pid': p['題'], 'n': p['句號'], 'prompt': 提示(' '.join(p['整題'].split()), ' '.join(p['原句'].split())), 'gold': p['卡行'], '標籤': p['標籤']} for p in 樣]
    rng = random.Random(SEED)
    cand = []
    for r in dv:
        s = r['prompt'].split('\nSentence: ')[1].split('\nCards:')[0]
        sn = re.findall('(?<![\\d.,/])\\d+(?![\\d.,/%])', s)
        cn = re.findall('(?<![\\w.,/])\\d+(?![\\w.,/])', r['completion'])
        if not sn or len(set(sn)) != len(sn) or set(cn) != set(sn) or ('$' in s and ',' in s):
            continue
        if any((int(x) in (0, 1) for x in sn)):
            continue
        cand.append((r, s, sn))
    rng.shuffle(cand)
    var = []
    for r, s, sn in cand[:30]:
        表 = {}
        for x in sn:
            while True:
                y = str(max(2, int(int(x) * rng.uniform(0.5, 1.9)) + rng.randint(1, 7)))
                if y != x and y not in 表.values() and (y not in sn):
                    break
            表[x] = y

        def sw(t, pat):
            return re.sub(pat, lambda m: 表.get(m.group(0), m.group(0)), t)
        s2 = sw(s, '(?<![\\d.,/])\\d+(?![\\d.,/%])')
        題原 = r['prompt'].split('Problem: ')[1].split('\nSentence: ')[0]
        題2 = 題原.replace(s, s2)
        var.append({'pid': r['pid'], 'n': r['n'], 'kind': 'orig', 'prompt': r['prompt'], 'gold': r['completion'].split('\n')})
        var.append({'pid': r['pid'], 'n': r['n'], 'kind': 'var', 'prompt': 提示(題2, s2), 'gold': sw(r['completion'], 卡數).split('\n'), '換': 表, '卡數全在句中': set(re.findall(卡數, r['completion'])) <= set(sn)})
    for name, d in (('train', tr), ('dev', dv), ('v2', v2), ('var', var)):
        with open(OUT / f'{name}.jsonl', 'w', encoding='utf-8') as f:
            for x in d:
                f.write(json.dumps(x, ensure_ascii=False) + '\n')
    摘 = {'寫法×切': {f'{a}|{b}': n for (a, b), n in 寫法計.items()}, 'train': len(tr), 'dev': len(dv), 'v2': len(v2), 'var對數': len(var) // 2, '變形候選': len(cand), '剔除': dict(剔)}
    (OUT / '摘要.json').write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(摘, ensure_ascii=False, indent=1))
    print(var[1]['prompt'][-200:], var[1]['gold'], var[0]['gold'])
if __name__ == '__main__':
    main()
