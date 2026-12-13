# -*- coding: utf-8 -*-
import json
import re
import sys
from functools import lru_cache
from pathlib import Path
G = Path(__file__).resolve().parent
卡夾 = G / '正版卡'

class 保留題錯誤(Exception):
    pass

def _範圍():
    sys.path.insert(0, str(G / '資訊句'))
    try:
        import 範圍守門
    finally:
        sys.path.pop(0)
    return 範圍守門

@lru_cache(maxsize=1)
def _表():
    out = {}
    for f in [卡夾 / '正版卡_共用.jsonl'] + sorted(卡夾.glob('批次*_寫手A.jsonl')):
        if not f.exists():
            continue
        批 = f.name.split('_寫手')[0]
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                d = json.loads(l)
                out.setdefault(d['題號'], {'批次': 批, '卡': d.get('卡', []), '檔': f.name})
    return out

@lru_cache(maxsize=1)
def _題目():
    out = {}
    for f in sorted(卡夾.glob('批次*_題目.jsonl')):
        for l in f.read_text(encoding='utf-8').splitlines():
            if l.strip():
                d = json.loads(l)
                out.setdefault(d['題號'], {'題目': d.get('question', ''), '句子': d.get('sentences', [])})
    p = G / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    for i, l in enumerate(p.read_text(encoding='utf-8').splitlines()):
        if l.strip():
            d = json.loads(l)
            k = d.get('id') or f'train-{i}'
            if k not in out or not out[k]['題目']:
                q = d.get('question', '')
                out[k] = {'題目': q, '句子': re.split('(?<=[.?!])\\s+', q.strip()) if q else []}
    return out

@lru_cache(maxsize=1)
def _標答():
    t = {}
    p = G / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
    for i, l in enumerate(p.read_text(encoding='utf-8').splitlines()):
        if l.strip():
            d = json.loads(l)
            m = re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
            t[d.get('id') or f'train-{i}'] = m.group(1).replace(',', '') if m else None
    return t

def 是保留(題號):
    sys.path.insert(0, str(G))
    try:
        import 抽題
    finally:
        sys.path.pop(0)
    劃 = 抽題.劃分()
    if 題號 in 劃['驗收'] or 題號 in 劃['永久排除'] or 題號 in 劃['近似驗收半']:
        return True
    u = 抽題.題號用途(題號)
    if u == '保留':
        return True
    if not 題號.startswith('train-'):
        return u is None
    return not _範圍().可用(題號, _題目().get(題號, {}).get('題目') or None)

@lru_cache(maxsize=1)
def _老實():
    p = 卡夾 / '老實卡' / '老實卡_v1.jsonl'
    out = {}
    if p.exists():
        for l in p.read_text(encoding='utf-8').splitlines():
            if l.strip() and (d := json.loads(l)).get('卡'):
                out[d['題號']] = d
    return out

def 老實卡(題號, 算式卡):
    import hashlib
    r = _老實().get(題號)
    if not r or r.get('算式卡雜湊') != hashlib.sha256(json.dumps(list(算式卡), ensure_ascii=False).encode('utf-8')).hexdigest()[:12]:
        return None
    return r

def 取(題號, 標答=False, 版='算式'):
    if 是保留(題號):
        raise 保留題錯誤(f'{題號} 是保留題，取題程式不給內容（只能看總數）')
    x = _表().get(題號)
    if x is None:
        raise KeyError(f'{題號} 不在正版卡裡')
    d = {'題號': 題號, '批次': x['批次'], **_題目().get(題號, {'題目': '', '句子': []}), '卡': list(x['卡']), '卡版': '算式'}
    if 版 == '老實' and (r := 老實卡(題號, x['卡'])):
        d.update(卡=list(r['卡']), 卡版='老實', 老實狀=r.get('老實狀'))
    elif 版 not in ('算式', '老實'):
        raise ValueError(f'版＝{版}：只收 算式／老實')
    if 標答:
        d['標答'] = _標答().get(題號)
    return d

def 開發題(標答=False, 版='算式'):
    for k in sorted(_表(), key=lambda s: int(s.split('-')[-1]) if s.split('-')[-1].isdigit() else 0):
        if not 是保留(k):
            yield 取(k, 標答=標答, 版=版)

def 保留總數():
    return sum((1 for k in _表() if 是保留(k)))

def 篩(題號們):
    keep = [k for k in 題號們 if not 是保留(k)]
    return (keep, len(題號們) - len(keep))

def _main(a):
    if not a:
        print(__doc__)
        return 0
    if a[0] == '--數':
        n = sum((1 for _ in _表()))
        r = 保留總數()
        print(f'正版卡 {n} 題：開發 {n - r}、保留 {r}（保留只給數字）')
        return 0
    if a[0] == '--清單':
        n = int(a[1]) if len(a) > 1 else 50
        for i, d in enumerate(開發題()):
            if i >= n:
                break
            print(d['題號'])
        return 0
    if a[0] == '--篩':
        s = Path(a[1]).read_text(encoding='utf-8')
        try:
            ids = json.loads(s)
        except json.JSONDecodeError:
            ids = [x.strip() for x in s.splitlines() if x.strip()]
        keep, n = 篩([str(x) for x in ids])
        print('\n'.join(keep))
        print(f'（擋掉保留題 {n} 個）', file=sys.stderr)
        return 0
    for k in a:
        if k.startswith('--'):
            continue
        try:
            d = 取(k, 標答='--標答' in a, 版='老實' if '--老實' in a else '算式')
        except 保留題錯誤 as e:
            print(f'✗ {e}')
            continue
        except KeyError as e:
            if k.startswith('--'):
                continue
            print(f'✗ {e}')
            continue
        print(f"== {d['題號']}（{d['批次']}；{d['卡版']}卡）")
        print(d['題目'])
        print('\n'.join(d['卡']))
        if '標答' in d:
            print('標答：', d['標答'])
    return 0
if __name__ == '__main__':
    sys.exit(_main(sys.argv[1:]))
