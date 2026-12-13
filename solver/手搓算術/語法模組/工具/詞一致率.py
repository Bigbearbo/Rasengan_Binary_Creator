# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import hashlib
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
根 = HERE.parent
sys.path.insert(0, str(根))
sys.path.insert(0, str(HERE))
出夾 = 根 / '分層' / '補規則_整理'
倍數族 = ['twice', 'double', 'doubled', 'two times', 'three times', 'triple', 'tripled', 'as much again', 'half as many', 'half as much', 'times as many', 'times as much']

def _取(a, 旗, 預):
    return a[a.index(旗) + 1] if 旗 in a and a.index(旗) + 1 < len(a) else 預

def 目標詞們():
    import 概念詞 as K
    詞 = []
    節 = K.節點們()
    for d in K._表():
        w = d.get('詞', '')
        if d.get('細類') in 節 and (not d.get('正規')) and re.fullmatch("[a-z][a-z' ]*", w):
            詞.append(w)
    排行 = 出夾 / '寫死詞排行.md'
    if 排行.exists():
        for l in 排行.read_text(encoding='utf-8').splitlines():
            m = re.match("^\\| \\d+ \\| ([a-z][a-z' ]*) \\|", l)
            if m:
                詞.append(m.group(1))
    return list(dict.fromkeys(詞 + 倍數族))

def 盲測號():
    s = set()
    夾 = 根.parent / '題集'
    for p in 夾.glob('*blind*.json'):
        try:
            d = json.loads(p.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        for r in d.get('rows', ()):
            if isinstance(r, dict):
                for k in ('id', 'index', 'row', 'train_index', 'idx'):
                    if k in r:
                        v = r[k]
                        s.add(str(v) if str(v).startswith('train-') else f'train-{v}')
    return s

def 題池():
    import 補規則 as B
    禁 = B.禁號() | 盲測號()
    池 = []
    for k, (q, g) in B.train題().items():
        if k not in 禁:
            池.append(('train', k, q))
    try:
        for k, q, g, _ in B.引擎().題集('外池'):
            if k not in 禁:
                池.append(('外池', k, q))
    except Exception:
        pass
    return 池

def _詞RE(w):
    return re.compile('(?<![a-z])' + re.escape(w).replace('\\ ', '\\s+') + '(?![a-z])', re.I)

def 抽題(詞們, 池, 每詞, 上限):
    選 = {}
    for w in 詞們:
        R = _詞RE(w)
        中 = sorted((x for x in 池 if R.search(x[2])), key=lambda x: hashlib.md5(x[1].encode()).hexdigest())
        for x in 中[:每詞]:
            選.setdefault(x[1], x)
    return sorted(選.values(), key=lambda x: hashlib.md5(x[1].encode()).hexdigest())[:上限]

def 跑(題們, 標):
    import 補規則 as B
    出 = 出夾 / f'詞一致率_{標}.jsonl'
    已 = {}
    if 出.exists():
        for l in 出.read_text(encoding='utf-8').splitlines():
            try:
                d = json.loads(l)
                已[d['號']] = d
            except ValueError:
                pass
    with open(出, 'a', encoding='utf-8') as f:
        for i, (尺, 號, q) in enumerate(題們, 1):
            if 號 in 已:
                continue
            try:
                r, ev = B.解一題(q, 取讀解=True)
                句們 = B.逐句(q, r, ev)
                rec = {'號': 號, '尺': 尺, '句': [{'句': o['句'], '讀': bool(o['規則']) and o['丟失'] is None} for o in 句們]}
            except Exception as e:
                rec = {'號': 號, '尺': 尺, '句': [], '錯': str(e)[:120]}
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
            f.flush()
            已[號] = rec
            if i % 20 == 0:
                print(f'  {i}/{len(題們)}', flush=True)
    return 已

def 彙總(紀錄, 詞們):
    表 = {}
    for w in 詞們:
        R = _詞RE(w)
        n = k = 0
        例讀, 例不 = ([], [])
        for 號, rec in 紀錄.items():
            for s in rec.get('句', ()):
                if R.search(s['句']):
                    n += 1
                    if s['讀']:
                        k += 1
                        例讀.append(號)
                    else:
                        例不.append(號)
        if n:
            表[w] = {'句': n, '讀': k, '率': k / n, '不一致': min(k, n - k), '例讀': 例讀[:2], '例不': 例不[:2]}
    return 表

def 寫md(表, 標, 題數):
    排 = sorted(表.items(), key=lambda kv: (-kv[1]['不一致'], -kv[1]['句'], kv[0]))
    行 = [f'# 詞一致率（{datetime.now():%m-%d %H:%M}；標 {標}；{題數} 題；工具\\詞一致率.py）', '', '一致率＝含這個詞的句子讀進來的比例（有基本讀法事件、沒有【丟失】）。依「不一致」排序＝有時讀得進、有時讀不進（少數那邊的句數）大的在前。', '這份就是「同一個詞每題不一定過」的實證（），拿來排下一族要收什麼；每族收完重跑，一致率應上升。', '', '| 名 | 詞 | 句數 | 讀進 | 一致率 | 不一致 | 讀進例 | 讀不進例 |', '|---|---|---|---|---|---|---|---|']
    for i, (w, d) in enumerate(排, 1):
        行.append(f"| {i} | {w} | {d['句']} | {d['讀']} | {d['率']:.0%} | {d['不一致']} | {'、'.join(d['例讀'])} | {'、'.join(d['例不'])} |")
    出 = 出夾 / ('詞一致率.md' if 標 == '收前' else f'詞一致率_{標}.md')
    出.write_text('\n'.join(行) + '\n', encoding='utf-8')
    return (出, 排)

def 比(a, b):

    def 讀(標):
        d = {}
        p = 出夾 / f'詞一致率_{標}.jsonl'
        for l in p.read_text(encoding='utf-8').splitlines():
            try:
                x = json.loads(l)
                d[x['號']] = x
            except ValueError:
                pass
        return d
    A, B_ = (讀(a), 讀(b))
    共 = {k: A[k] for k in A if k in B_}
    詞們 = 目標詞們()
    ta, tb = (彙總(共, 詞們), 彙總({k: B_[k] for k in 共}, 詞們))
    print(f'== 比 {a} → {b}（共同 {len(共)} 題）')
    for w in sorted(ta, key=lambda w: -(tb.get(w, {}).get('率', 0) - ta[w]['率'])):
        if w in tb and ta[w]['率'] != tb[w]['率']:
            print(f"  {w}: {ta[w]['讀']}/{ta[w]['句']} {ta[w]['率']:.0%} → {tb[w]['讀']}/{tb[w]['句']} {tb[w]['率']:.0%}")

def main():
    a = sys.argv[1:]
    if '--比' in a:
        i = a.index('--比')
        return 比(a[i + 1], a[i + 2])
    每詞, 上限, 標 = (int(_取(a, '--每詞', '12')), int(_取(a, '--上限', '360')), _取(a, '--標', '收前'))
    只 = _取(a, '--詞', '')
    詞們 = [x.strip() for x in 只.split(',') if x.strip()] if 只 else 目標詞們()
    try:
        首 = (根.parent.parent.parent / '系統資源.md').read_text(encoding='utf-8').splitlines()[0:3]
        if any(('危險' in x for x in 首)):
            raise SystemExit('記憶體危險，不跑')
    except OSError:
        pass
    池 = 題池()
    題們 = 抽題(詞們, 池, 每詞, 上限)
    print(f'== 詞一致率：目標詞 {len(詞們)}、池 {len(池)}、抽 {len(題們)} 題（每詞 ≤{每詞}）；標 {標}', flush=True)
    t0 = time.time()
    紀錄 = 跑(題們, 標)
    紀錄 = {k: v for k, v in 紀錄.items() if k in {x[1] for x in 題們}}
    表 = 彙總(紀錄, 詞們)
    出, 排 = 寫md(表, 標, len(紀錄))
    print(f'（{time.time() - t0:.0f}s；存 {出}）')
    for w, d in 排[:15]:
        print(f"  {w}: {d['讀']}/{d['句']} {d['率']:.0%}（不一致 {d['不一致']}）")
if __name__ == '__main__':
    main()
