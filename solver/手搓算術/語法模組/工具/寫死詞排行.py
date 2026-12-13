# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import re
import sys
from datetime import datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
根 = HERE.parent
sys.path.insert(0, str(根))
_字串RE = re.compile('(?:[rRbBuUfF]{0,2})("(?:[^"\\\\\\n]|\\\\.)*"|\'(?:[^\'\\\\\\n]|\\\\.)*\')')
_停 = set('the a an of to in on at for and or but is are was were be been it its this that these those he she they them his her\ntheir him we you i my your our as by with from not no if so do does did has have had will would can could than then some each\nevery per one two three how many much what who which when where there here all any more less only also just very into out up\ndown over off about after before now same other another\nutf json jsonl main none len train result name type gent value status ask group encoding true false print key keys path file test\nid ids list dict str int float self args kw cls ok err error'.split())
_停 -= {'then', 'after', 'before', 'more', 'less', 'than', 'each', 'every', 'per', 'all', 'now', 'only', 'also', 'out', 'up', 'down', 'over', 'off'}
_regex碎 = re.compile('\\\\[bBsSdDwW]|\\(\\?[:!=<]|[\\[\\]{}()|+*?^$]')

def _詞們(字面):
    t = re.sub('[|()\\[\\]]', ' zzsep ', 字面)
    t = _regex碎.sub(' ', t)
    t = re.sub('\\\\.', ' ', t)
    toks = re.findall("[a-z][a-z']+", t.lower())
    return toks

def 掃(檔們):
    單, 組 = (collections.defaultdict(set), collections.defaultdict(set))
    次 = collections.Counter()
    for p in 檔們:
        try:
            文 = p.read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        for l in 文.splitlines():
            s = l.lstrip()
            if s.startswith('#'):
                continue
            for m in _字串RE.finditer(l):
                if not re.search('[ |]|\\\\b', m.group(1)):
                    continue
                toks = _詞們(m.group(1))
                for i, w in enumerate(toks):
                    if w == 'zzsep':
                        continue
                    if len(w) >= 3 and w not in _停:
                        單[w].add(p.name)
                        次[w] += 1
                    for n in (2, 3):
                        g = toks[i:i + n]
                        if len(g) == n and 'zzsep' not in g and (not all((x in _停 for x in g))) and (g[0] not in {'the', 'a', 'an'}) and (g[-1] not in {'the', 'a', 'an', 'of', 'to'}):
                            k = ' '.join(g)
                            組[k].add(p.name)
                            次[k] += 1
    return (單, 組, 次)

def 已收():
    try:
        import 概念詞 as K
        節 = K.節點們()
        return {d['詞']: d['細類'] for d in K._表() if d.get('細類') in 節}
    except Exception:
        return {}

def main():
    a = sys.argv[1:]
    前 = int(a[a.index('--前') + 1]) if '--前' in a else 30
    出 = Path(a[a.index('--出') + 1]) if '--出' in a else 根 / '分層' / '補規則_整理' / '寫死詞排行.md'
    檔們 = [p for p in 根.rglob('*.py') if not any((x in p.parts for x in ('分層', '__pycache__', '封存', '發布'))) and p.name != '概念詞.py']
    單, 組, 次 = 掃(檔們)
    收 = 已收()
    行 = [f'# 寫死詞排行（{datetime.now():%m-%d %H:%M}；工具\\寫死詞排行.py；掃 {len(檔們)} 個 .py 的字串字面值）', '', '依「出現在幾個檔」排序。已收＝概念表（含 概念表_分）節點已有這個說法。照排名一族一族收（）。', '']
    for 標, 表 in (('單詞', 單), ('詞組（2～3 字）', 組)):
        排 = sorted(表.items(), key=lambda kv: (-len(kv[1]), -次[kv[0]], kv[0]))[:前]
        行 += [f'## {標} 前 {前}', '', '| 名 | 詞 | 檔數 | 次數 | 已收進節點 | 例（檔） |', '|---|---|---|---|---|---|']
        for i, (w, fs) in enumerate(排, 1):
            行.append(f"| {i} | {w} | {len(fs)} | {次[w]} | {收.get(w, '—')} | {'、'.join(sorted(fs)[:3])} |")
        行.append('')
    出.parent.mkdir(parents=True, exist_ok=True)
    出.write_text('\n'.join(行) + '\n', encoding='utf-8')
    print('\n'.join(行[:前 + 8]))
    print(f'（存 {出}）')
if __name__ == '__main__':
    main()
