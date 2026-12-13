# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import math
import re
from collections import Counter, defaultdict
import 略過名詞化 as Z
_數詞 = '\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|dozen)\\b'
_虛 = set('the a an of to in on at for and or is are was were it its this that with by from as be his her their she he they has have had x n'.split())

def 骨架(s):
    t = Z.摺(s.strip())[0]
    t = re.sub("(?<=[a-z,;] )(?:[A-Z][a-z]+(?:'s)?)(?: [A-Z][a-z]+)*", 'X', t)
    t = re.sub("^(?:[A-Z][a-z]+)(?='s| (?:has|had|have|is|was|buys|bought|gets|got|wants|needs|eats|ate|sells|sold|gives|gave|makes|made|spends|spent|earns|earned|takes|took|reads|read|runs|ran|walks|pays|paid|saves|saved|can|will|went|goes)\\b)", 'X', t)
    t = t.lower()
    t = re.sub('\\$?\\d[\\d,]*(?:\\.\\d+)?%?(?:/\\d+)?', 'N', t)
    t = re.sub(_數詞, 'N', t)
    t = re.sub('\\b(?:a|one) (half|third|quarter|fourth|fifth)\\b|\\bhalf\\b|\\btwice\\b|\\bdouble\\b|\\btriple\\b', 'N', t)
    return re.sub('\\s+', ' ', re.sub("[^a-zN X%$'-]", ' ', t.replace('x', 'x'))).strip()

def _詞(sk):
    w = sk.split()
    return Counter(w) + Counter((' '.join(p) for p in zip(w, w[1:])))

def _概念(lines):
    return tuple(sorted(Counter((re.match('\\s*([a-z_]+)\\(', l).group(1) for l in lines if re.match('\\s*([a-z_]+)\\(', l))).items()))

class 庫:

    def __init__(self, 條):
        self.條 = 條
        df = Counter()
        for e in 條:
            df.update(set(e['_詞']))
        n = max(len(條), 1)
        self.idf = {w: math.log((n + 1) / (c + 0.5)) for w, c in df.items()}

    def _重(self, w):
        base = self.idf.get(w, math.log(len(self.條) + 1))
        return base * (0.3 if all((x in _虛 for x in w.split())) else 1.0)

    def 查(self, 句, k=3, 排除題號=None, 只要問句=None):
        q = _詞(骨架(句))
        qn = math.sqrt(sum(((self._重(w) * c) ** 2 for w, c in q.items()))) or 1
        out = []
        for e in self.條:
            if e['題號'] == 排除題號:
                continue
            if 只要問句 is not None and e['問句'] != 只要問句:
                continue
            dot = sum((self._重(w) ** 2 * c * e['_詞'][w] for w, c in q.items() if w in e['_詞']))
            if dot:
                out.append((dot / (qn * e['_模']), e))
        out.sort(key=lambda x: -x[0])
        return [dict({k_: v for k_, v in e.items() if not k_.startswith('_')}, 分=round(s, 3)) for s, e in out[:k]]

def 建(卡們):
    by = defaultdict(list)
    for x in 卡們:
        for l in x['卡']:
            m = re.match('^(.*?)\\.\\s*"(.*)"\\s*#(\\d+)\\s*$', l, re.S)
            if m and (not l.startswith('unread(')):
                by[x['題號'], m.group(2)].append(m.group(1).strip())
    條 = []
    for (pid, 句), lines in by.items():
        sk = 骨架(句)
        e = {'題號': pid, '原句': 句, '骨架': sk, '讀法': lines, '概念': _概念(lines), '問句': any((l.startswith('ask(') for l in lines)), '_詞': _詞(sk)}
        條.append(e)
    k = 庫(條)
    for e in 條:
        e['_模'] = math.sqrt(sum(((k._重(w) * c) ** 2 for w, c in e['_詞'].items()))) or 1
    return k

def 讀卡檔(*paths):
    out = []
    for p in paths:
        out += [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
    return out
