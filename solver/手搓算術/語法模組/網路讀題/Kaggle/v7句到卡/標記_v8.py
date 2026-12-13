# -*- coding: utf-8 -*-
import collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
K = HERE.parent
sys.path.insert(0, str(K / 'v5句到卡'))
from 建資料_v5 import 拆, 句內數
卡數 = '(?<![\\w./])\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w.]|/\\d)'

def rd(p):
    return [json.loads(x) for x in Path(p).read_text(encoding='utf-8').splitlines() if x.strip()]

def 行們(cards):
    return [re.sub('\\s*\\.?\\s*(".*)?$', '', l.strip()) for l in cards if l.strip()]

def 旗(句, cards):
    f = set()
    有 = 句內數(句)
    ls = 行們(cards)
    for l in ls:
        if l.startswith('ask('):
            if re.search('\\b(add|sub|mul|div|ceil|floor)\\(', l):
                f.add('問句')
            continue
        nums = set(re.findall(卡數, l))
        if '?' in l and (not nums & 有) and (not re.search('\\b(half|twice|thrice|doubl\\w*|tripl\\w*|times|those|them|it|than|as (?:many|much)|same)\\b', 句, re.I)):
            f.add('推論')
        if re.search('\\d/\\d|%', l) and re.search('\\b(mul|div)\\(', l) and (l.count('?') >= 2):
            f.add('比例')
        if re.match('(pay|spend|paid|spent)\\(', l):
            f.add('付錢')
    if re.search('\\b(paid|spent|pays|spends|pay|spend)\\b', 句, re.I) and (not any((l.startswith('cost(') for l in ls))):
        f.add('付錢')
    if re.search('\\b(buy|buys|bought|purchase[sd]?)\\b', 句, re.I) and (not any((l.startswith('buy(') for l in ls))):
        f.add('購買')
    if 句.rstrip().endswith('?') and (not any((l.startswith('ask(') for l in ls))):
        f.add('問句')
    return f

def 組們():
    D4, D5 = (K / 'v4句到卡' / '資料', K / 'v5句到卡' / '資料')
    out = {}
    out['train'] = [(r['key'], *拆(r['prompt']), r['completion'].split('\n')) for r in rd(D5 / 'train.jsonl')]
    out['dev'] = [(f"{r['pid']}#{r['n']}", *拆(r['prompt']), r['completion'].split('\n')) for r in rd(D4 / 'dev.jsonl')]
    out['v2'] = [(f"{r['pid']}#{r['n']}", *拆(r['prompt']), r['gold']) for r in rd(D4 / 'v2.jsonl')]
    return out
if __name__ == '__main__':
    for 名, rows in 組們().items():
        c = collections.Counter()
        任 = 0
        for k, 題, 句, cards in rows:
            f = 旗(句, cards)
            c.update(f)
            任 += bool(f)
        print(名, len(rows), '有旗', 任, dict(c))
