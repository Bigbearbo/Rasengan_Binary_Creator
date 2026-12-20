# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
import 省略指回

def _切(q: str) -> list[str]:
    import 題文正規
    return 題文正規.切句(q)

def _人名主(s: str, q: str):
    from 句子成分 import 是人名
    m = re.match('^([A-Z][a-z]+) (?!and\\b|or\\b)[a-z]', s)
    return m.group(1) if m and 是人名(m.group(1), q) else None

def 生成(q: str) -> list[dict]:
    句們 = _切(q)
    if len(句們) < 3:
        return []
    出 = []
    身 = 句們[:-1]
    主們 = [_人名主(s, q) for s in 身]
    名們 = {n for s in 句們 for n in re.findall('\\b[A-Z][a-z]+\\b', s) if _人名主(n + ' x', q)}
    from 句子成分 import 是人名
    名們 |= {n for s in 句們 for n in re.findall('\\b[A-Z][a-z]+\\b', s) if 是人名(n, q)}
    for i in range(1, len(身)):
        P = 主們[i]
        if not P or 主們[i - 1] != P:
            continue
        性 = 省略指回._性別(P)
        if 性 not in ('m', 'f') or any((n != P and 省略指回._性別(n) in (性, None) for n in 名們)):
            continue
        代 = 'He' if 性 == 'm' else 'She'
        新 = 句們[:i] + [代 + 身[i][len(P):]] + 句們[i + 1:]
        出.append({'省略題': ' '.join(新), '補': [{'句型': '主詞→代名', '句': i, '原': P, '省': 代}]})
        break
    物們 = {省略指回._幹(x) for s in 身 for x in re.findall('\\b\\d+(?:\\.\\d+)? (?:[a-z]+ )?([a-z]+s)\\b', s)}
    for i in range(1, len(身)):
        s = 身[i]
        m = re.search("\\b(?P<n>\\d+(?:\\.\\d+)?|\\d+/\\d+) of (?P<P>[A-Z][a-z]+)'s (?P<x>[a-z]+s)\\b", s)
        if m and len(物們) == 1:
            持 = {主們[j] for j in range(i) if 主們[j] and re.search(f"\\b\\d+(?:\\.\\d+)? (?:[a-z]+ )?{re.escape(m['x'])}\\b", 身[j])}
            if 持 == {m['P']}:
                新 = 句們[:i] + [s[:m.start()] + f"{m['n']} of them" + s[m.end():]] + 句們[i + 1:]
                出.append({'省略題': ' '.join(新), '補': [{'句型': 'of them→物種', '句': i, '原': f"{m['P']}'s {m['x']}", '省': 'them'}]})
                break
        P = 主們[i]
        m = re.search('\\b(?P<v>[a-z]+) (?P<n>\\d+) (?P<x>[a-z]+s)\\b', s)
        if m and m['v'] not in 省略指回.載()['生成動詞']:
            m = None
        if not P or not m or len(物們) != 1 or (省略指回._幹(m['x']) not in 物們):
            continue
        if not any((主們[j] == P and re.search(f"\\b\\d+ {re.escape(m['x'])}\\b", 身[j]) for j in range(i))):
            continue
        新 = 句們[:i] + [s[:m.start('n')] + f"{m['n']} of them" + s[m.end('x'):]] + 句們[i + 1:]
        出.append({'省略題': ' '.join(新), '補': [{'句型': 'of them→物種（主詞＝帳主）', '句': i, '原': m['x'], '省': 'them'}]})
        break
    return 出

def main(argv):
    if not argv:
        print(__doc__)
        return 2
    檔, 出檔 = (argv[0], argv[argv.index('--出') + 1] if '--出' in argv else None)
    上限 = int(argv[argv.index('--上限') + 1]) if '--上限' in argv else 10 ** 9
    見, 列 = (set(), [])
    for l in open(檔, encoding='utf-8'):
        d = json.loads(l)
        q = d.get('原題') or d.get('題目') or d.get('題')
        if not q or q in 見:
            continue
        見.add(q)
        for k, g in enumerate(生成(q)):
            列.append({'題號': f"省略-{d.get('題號', len(見))}-{k}", '原題': q, '題目': g['省略題'], '標答': d.get('標答'), '補': g['補']})
        if len(列) >= 上限:
            break
    計 = {}
    for r in 列:
        for b in r['補']:
            計[b['句型']] = 計.get(b['句型'], 0) + 1
    print(f'原題 {len(見)}、省略題 {len(列)}：{計}')
    if 出檔:
        with open(出檔, 'w', encoding='utf-8', newline='\n') as f:
            for r in 列:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
    return 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
