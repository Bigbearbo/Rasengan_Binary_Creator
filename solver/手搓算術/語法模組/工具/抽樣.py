# -*- coding: utf-8 -*-
import collections, hashlib, json, random, sys
from pathlib import Path
本檔 = Path(__file__).resolve()
MOD = 本檔.parent.parent
sys.path.insert(0, str(本檔.parent))
import 題庫分類 as 類
維度們 = ('池', '階', '問型', '概念', '現況', '等價')

def 概念中(r, 要):
    for t in r['概念']:
        名 = t.split(':', 1)[-1]
        if any((名 == q or 名.startswith(q + '·') for q in 要)):
            return True
    return False

def 判(r):
    return (r.get('現況') or {}).get('判') or '無'

def 層值(r, 維):
    if 維 == '池':
        return r['池']
    if 維 == '階':
        return str(r.get('階'))
    if 維 == '問型':
        return r['特徵']['問型']
    if 維 == '概念':
        return next((t[2:] for t in r['概念'] if t.startswith('框:')), '無框')
    if 維 == '現況':
        return 判(r)
    if 維 == '等價':
        return r['等價']
    raise SystemExit(f"不認得的分層維度：{維}（可用 {'、'.join(維度們)}）")

def 篩(列們, 池=None, 概念=None, 現況=None, 等價=None):
    return [r for r in 列們 if (not 池 or r['池'] in 池) and (not 概念 or 概念中(r, 概念)) and (not 現況 or 判(r) in 現況) and (not 等價 or r['等價'] in 等價)]

def 配額(大小, 數):
    全 = sum(大小.values())
    if 數 >= 全:
        return dict(大小)
    理 = {k: 數 * n / 全 for k, n in 大小.items()}
    配 = {k: int(v) for k, v in 理.items()}
    剩 = 數 - sum(配.values())
    for k in sorted(理, key=lambda k: (-(理[k] - 配[k]), str(k)))[:剩]:
        配[k] += 1
    return 配

def 抽(數=300, 種子=1, 池=None, 概念=None, 現況=None, 等價=None, 分層=('池',), 每類一題=False, 列們=None, 印=None):
    列們 = 篩(列們 if 列們 is not None else 類.讀索引(), 池, 概念, 現況, 等價)
    列們.sort(key=lambda r: r['k'])
    先 = []
    if 每類一題:
        見 = {}
        for r in 列們:
            見.setdefault(r['等價'], r)
        先 = sorted(見.values(), key=lambda r: r['k'])
        if len(先) > 數:
            random.Random(f'{種子}|代表').shuffle(先)
            先 = sorted(先[:數], key=lambda r: r['k'])
        已 = {r['k'] for r in 先}
        列們 = [r for r in 列們 if r['k'] not in 已]
        數 = 數 - len(先)
    層們 = collections.defaultdict(list)
    for r in 列們:
        層們[tuple((層值(r, 維) for 維 in 分層))].append(r)
    配 = 配額({k: len(v) for k, v in 層們.items()}, max(0, 數))
    out = [dict(r, 層='代表') for r in 先]
    表 = []
    for 層 in sorted(層們, key=str):
        候 = list(層們[層])
        random.Random(f"{種子}|{'/'.join(層)}").shuffle(候)
        取 = sorted(候[:配[層]], key=lambda r: r['k'])
        out += [dict(r, 層='/'.join(層)) for r in 取]
        表.append(('/'.join(層), len(層們[層]), len(取)))
    if 印:
        if 先:
            print(f'  等價類代表 {len(先)}')
        for 層, n, m in 表:
            if m or len(表) <= 40:
                print(f'  {層:30} 池內 {n:5}  抽 {m}')
        print(f'  共抽 {len(out)}（符合條件 {len(列們) + len(先)}）')
    return out

def _參(a, 名, 預=None):
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _單(a, 名):
    v = _參(a, 名)
    return [x for x in v.split(',') if x] if v else None

def main(a):
    if not a or a[0] != '抽':
        print(__doc__)
        return 0 if not a else 2
    a = a[1:]
    分層 = tuple(_單(a, '--分層') or ['池'])
    參 = dict(數=int(_參(a, '--數', 300)), 種子=_參(a, '--種子', '1'), 池=_單(a, '--池'), 概念=_單(a, '--概念'), 現況=_單(a, '--現況'), 等價=_單(a, '--等價'), 分層=分層, 每類一題='--每類一題' in a)
    out = 抽(**參, 印=True)
    出 = _參(a, '--出')
    if not 出:
        h = hashlib.sha1(json.dumps(參, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:8]
        (類.夾 / '抽樣').mkdir(parents=True, exist_ok=True)
        出 = 類.夾 / '抽樣' / f"抽_{參['種子']}_{h}.jsonl"
    with open(出, 'w', encoding='utf-8') as f:
        for r in out:
            f.write(json.dumps({k: r[k] for k in ('k', '池', '號', '文', '標', '可', '層')}, ensure_ascii=False) + '\n')
    print(f'  → {出}')
    if '--列' in a:
        for r in out:
            print(f"  {r['k']}\t{判(r)}\t{r['層']}")
    return 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
