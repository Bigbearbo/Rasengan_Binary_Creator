# -*- coding: utf-8 -*-
import collections, json, random, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
K = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(K / 'v5句到卡'))
import 標記_v8 as M
import 正規化金卡 as N
from 建資料_v5 import 拆, 句內數
OUT = HERE / 'v8資料'
數式 = '(?<![\\w./])\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w.]|/\\d)'
新述 = {'buy', 'cost', 'subset', 'share', 'each', 'ask'}

def rd(p):
    return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]

def 數(lines):
    return {x for l in lines for x in re.findall(數式, l)}

def 述(lines):
    return {re.match('\\s*([A-Za-z_][\\w\\- ]*?)\\s*\\(', l).group(1) for l in lines if re.match('\\s*([A-Za-z_][\\w\\- ]*?)\\s*\\(', l)}

def 句數全(s):
    return 句內數(s) | set(re.findall('\\d+(?:\\.\\d+)?/\\d+|\\d+\\.\\d+', s)) | ({'1/2'} if re.search('\\bhalf\\b', s, re.I) else set()) | ({'1/4'} if re.search('\\bquarter\\b', s, re.I) else set()) | ({'1/3'} if re.search('\\bthird\\b', s, re.I) else set())

def 檢查(句, 舊, 新):
    if not 新 or any((l.count('(') != l.count(')') for l in 新)):
        return '格式'
    if any((re.search('[(,]\\s*\\d+(?:/\\d+)?\\s+[a-z]', l) for l in 新)):
        return '格式 值欄混單位'
    s = 句數全(句)
    o = 數(舊)
    n = 數(新)
    if n - s - o - {'1'}:
        return f"多數字 {sorted(n - s - o - {'1'})}"
    if (o & s) - n:
        return f'少數字 {sorted((o & s) - n)}'
    if 述(新) - 述(舊) - 新述:
        return f'新述詞 {sorted(述(新) - 述(舊) - 新述)}'
    return None

def main():
    global OUT
    if '--v9' in sys.argv:
        OUT = HERE / 'v9資料'
    OUT.mkdir(exist_ok=True)
    快 = {}
    for l in (HERE / '改寫快取.jsonl').read_text(encoding='utf-8').splitlines():
        if l.strip():
            x = json.loads(l)
            快[x['key']] = x
    if '--v9' in sys.argv and (HERE / '改寫快取_補.jsonl').exists():
        組0 = {f'{g}|{k}': (句, M.行們(c)) for g, rows in M.組們().items() for k, _, 句, c in rows}
        for l in (HERE / '改寫快取_補.jsonl').read_text(encoding='utf-8').splitlines():
            if l.strip():
                x = json.loads(l)
                句, 舊 = 組0[x['key']]
                原 = 快.get(x['key'])
                原過 = 原 is not None and 檢查(句, 舊, [y.strip().rstrip('.') for y in 原['新卡']]) is None
                if not 原過 and 檢查(句, 舊, [y.strip().rstrip('.') for y in x['新卡']]) is None:
                    快[x['key']] = x
    組 = M.組們()
    新金 = {}
    計 = collections.Counter()
    退 = collections.Counter()
    例 = collections.defaultdict(list)
    for g, rows in 組.items():
        for k, 題, 句, cards in rows:
            舊 = M.行們(cards)
            卡 = 舊
            x = 快.get(f'{g}|{k}')
            if M.旗(句, cards):
                計[f'{g} 有旗'] += 1
                if x is None:
                    計[f'{g} 沒改寫結果'] += 1
                else:
                    why = 檢查(句, 舊, [l.strip().rstrip('.') for l in x['新卡']])
                    if why:
                        退[why.split()[0]] += 1
                        計[f'{g} 檢查退回'] += 1
                        if len(例['退' + why.split()[0]]) < 3:
                            例['退' + why.split()[0]].append({'key': k, '句': 句, '舊': 舊, '新': x['新卡'], '因': why})
                    else:
                        卡 = [l.strip().rstrip('.') for l in x['新卡']]
                        計[f'{g} 採用改寫'] += 1
            新 = N.正規v8(卡, 句)
            計[f'{g} 有變'] += 新 != 舊
            新金[g, k] = 新
    D4, D5, D6 = (K / 'v4句到卡' / '資料', K / 'v5句到卡' / '資料', K / 'v6句到卡' / '資料')
    with open(OUT / 'dev.jsonl', 'w', encoding='utf-8') as f:
        for r in rd(D4 / 'dev.jsonl'):
            f.write(json.dumps({**r, 'completion': '\n'.join(新金['dev', f"{r['pid']}#{r['n']}"])}, ensure_ascii=False) + '\n')
    with open(OUT / 'v2.jsonl', 'w', encoding='utf-8') as f:
        for r in rd(D4 / 'v2.jsonl'):
            f.write(json.dumps({**r, 'gold': 新金['v2', f"{r['pid']}#{r['n']}"]}, ensure_ascii=False) + '\n')
    with open(OUT / 'var.jsonl', 'w', encoding='utf-8') as f:
        for r in rd(D4 / 'var.jsonl'):
            f.write(json.dumps({**r, 'gold': N.正規v8(M.行們(r['gold']), 拆(r['prompt'])[1])}, ensure_ascii=False) + '\n')
    with open(OUT / 'var10.jsonl', 'w', encoding='utf-8') as f:
        for r in rd(D5 / 'var10.jsonl'):
            f.write(json.dumps({**r, 'gold': N.正規v8(M.行們(r['gold']), 拆(r['prompt'])[1])}, ensure_ascii=False) + '\n')
    base = {r['key']: r for r in rd(D5 / 'train.jsonl')}
    n = 0
    with open(OUT / 'train_noSyn.jsonl', 'w', encoding='utf-8') as f:
        for r in rd(D6 / 'train_noSyn.jsonl'):
            bk = r['key'].replace('+率', '').replace('-neg', '')
            assert bk in base, bk
            f.write(json.dumps({'key': r['key'], 'src': r['src'], 'prompt': r['prompt'], 'completion': '\n'.join(新金['train', bk])}, ensure_ascii=False) + '\n')
            n += 1
    摘 = {'計': dict(計), '退回原因': dict(退), 'train_noSyn': n, '退回例': 例}
    (OUT / '檢查紀錄.json').write_text(json.dumps(摘, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps({k: v for k, v in 摘.items() if k != '退回例'}, ensure_ascii=False, indent=1))
    rng = random.Random(8)
    for g in ('v2', 'dev'):
        變 = [(k, 句, M.行們(c), 新金[g, k]) for k, 題, 句, c in 組[g] if 新金[g, k] != M.行們(c)]
        for k, 句, 舊, 新 in rng.sample(變, min(10, len(變))):
            print(f'[{g}] {k} {句}\n   舊 {舊}\n   新 {新}')
if __name__ == '__main__':
    main()
