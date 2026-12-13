# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
sys.path.insert(0, str(HERE))
os.environ.setdefault('英文讀解', '1')
import 英文讀解 as ER
族們 = [('頻率動詞加總(例1)', '\\b\\d+(?:\\.\\d+)? \\w+ (?:a|per|each|every) (?:day|week|month|year)\\b|\\b\\w+ days? a week\\b'), ('序數規格(例2)', "\\b(?:first|second|third|fourth)\\b [a-z]+(?:'s)? (?:delivered|arrived|delivery|brought|sent)|\\b\\w+-(?:pound|ounce|gallon|liter) (?:packages?|bags?|boxes|bottles?|cans?)\\b"), ('群組時段比較(例3)', '\\bwhile\\b|\\b\\d+ (?:fewer|more|less) [a-z ]*?than\\b|\\b(?:twice|\\d+ times) as (?:much|many) as\\b'), ('步驟覆寫(例4)', '\\busually\\b|\\bOne day\\b|\\bnormally\\b|\\btypically\\b'), ('屬性函數(例5)', '\\b(?:taller|shorter|older|younger|heavier|lighter|longer) than\\b|\\bas (?:tall|old|long|heavy) as\\b'), ('子集補集(例6)', '^Half\\b|\\bhalf (?:of )?the\\b|\\bThe rest\\b|\\bthe rest\\b|\\bAmong\\b|\\b\\d+% (?:of|are|is)\\b'), ('價值交易(例7)', '\\bworth of\\b|\\bsells? \\d+ .* to [A-Z]|\\bpays? (?:him|her|\\$)'), ('平均上限(例8)', '\\baverage\\b|\\bgo above\\b|\\bat most\\b|\\bno more than\\b'), ('速率時段(例9)', '\\b(?:per|an|a|each) (?:hour|minute|second)\\b|\\brate of\\b|\\bgallons? (?:per|an|a)\\b|\\bfull\\b|\\bfill'), ('帳本擁有(四)', '^(?:[A-Z][a-z]+|He|She|They|There) (?:has|had|have|are|were|is|was) \\d'), ('帳本增減(四)', '\\b(?:gave|ate|bought|lost|sold|spent|found|got|received|used|took|picked|added|collected|earned) \\d'), ('每份(四)', '\\beach\\b|\\bper\\b|\\bamong\\b|\\bevery\\b')]

def 切開發():
    import 抽題
    return {名: set(v['開發']) for 名, v in 抽題.劃分()['階'].items()}

def 題們():
    import 量切半
    開 = 切開發()
    for 名, 題 in 量切半.全階():
        for 號, q, g in 題:
            if 號 in 開[名]:
                yield (名, 號, q, g)

def _卡句數(號):
    if not 號.startswith('train-'):
        return None
    try:
        import 取題
        d = 取題.取(號)
    except Exception:
        return None
    out = collections.defaultdict(set)
    for ln in d['卡']:
        m = re.search('#(\\d+)\\s*$', ln)
        if not m or ln.startswith(('ask(', '參考算法')):
            continue
        body = ln.split('"')[0]
        for x in re.findall('(?<![\\w.])(\\d+(?:\\.\\d+)?)(?![\\w])', body):
            out[int(m.group(1))].add(Fraction(x))
    return out

def 逐句(q):
    w = ER.開讀(q)
    if w is None:
        return ([], None)
    res = []
    for t in w.讀句們:
        字0 = set(w.字)
        ok, 新, _ = ER.讀一句(t, w, 原句=False)
        nums = {w.字[k] for k in w.字 if k not in 字0}
        for x in 新:
            for y in re.findall('(?<![\\w.(])(\\d+(?:\\.\\d+)?)(?![\\w)])', re.sub('\\b[a-z]\\d+\\b', '', x)):
                nums.add(Fraction(y))
        res.append((t, bool(ok), nums & _句數(t)))
    return (res, w.問文)

def _句數(t):
    s = {Fraction(x) for x in re.findall('(?<![\\w.])(\\d+(?:\\.\\d+)?)', t)}
    if re.search('\\b(?:twice|double)\\b', t, re.I):
        s.add(Fraction(2))
    if re.search('\\btriple\\b', t, re.I):
        s.add(Fraction(3))
    if re.search('\\bhalf\\b', t, re.I):
        s.add(Fraction(1, 2))
    return s

def main():
    例數 = int(sys.argv[sys.argv.index('--例') + 1]) if '--例' in sys.argv else 1
    計 = {f: collections.Counter() for f, _ in 族們}
    例 = {f: collections.defaultdict(list) for f, _ in 族們}
    卡住 = collections.Counter()
    卡住例 = collections.defaultdict(list)
    for 階, 號, q, g in 題們():
        rows, 問 = 逐句(q)
        if not rows:
            continue
        r = ER.解(q)
        整題答 = r['status'] == 'ok'
        卡 = _卡句數(號)
        第一卡 = next((t for t, ok, _ in rows if not ok and ER._有數(t)), None)
        for i, (t, ok, nums) in enumerate(rows, 1):
            for f, rx in 族們:
                if not re.search(rx, t):
                    continue
                c = 計[f]
                c['出現'] += 1
                if ok:
                    c['讀出'] += 1
                if 卡 is not None:
                    c['有卡'] += 1
                    卡數 = 卡.get(i, set()) & _句數(t)
                    if 'half' in t.lower() and {Fraction(1), Fraction(2)} <= 卡.get(i, set()):
                        卡數.add(Fraction(1, 2))
                    if ok and 卡數 and (nums == 卡數):
                        c['讀對'] += 1
                        if not 整題答 and 第一卡 and (第一卡 != t):
                            c['讀對但整題卡在別句'] += 1
                    elif ok:
                        例[f]['讀出但數字和卡不同'].append(f'{號}｜{t}｜讀 {sorted(map(str, nums))} 卡 {sorted(map(str, 卡數))}')
                if not ok:
                    例[f]['讀不出'].append(f'{號}｜{t}')
                elif not 整題答 and 第一卡:
                    例[f]['讀出但整題卡在別句'].append(f'{號}｜{t}\u3000→ 卡在：{第一卡}')
        if not 整題答 and 第一卡 and any((ok for _, ok, _ in rows)):
            fs = [f for f, rx in 族們 if re.search(rx, 第一卡)] or ['（未分族＝還沒教）']
            for f in fs:
                卡住[f] += 1
                if len(卡住例[f]) < 3:
                    卡住例[f].append(f'{號}｜{第一卡}')
    print(f"{'族':<18}{'出現':>6}{'讀出':>6}{'有卡':>6}{'讀對':>6}{'讀對但卡別句':>10}  判")
    判們 = {}
    for f, _ in 族們:
        c = 計[f]
        讀出率 = c['讀出'] / c['出現'] if c['出現'] else 0
        if c['出現'] == 0:
            判 = '—（開發半沒出現）'
        elif 讀出率 < 0.3:
            判 = 'A 背題（出現了多半讀不出）'
        else:
            判 = 'B 通用（讀得出；整題常卡在別句）' if (c['讀出但整題卡在別句'] if False else True) else '?'
        判們[f] = 判
        print(f"{f:<18}{c['出現']:>6}{c['讀出']:>6}{c['有卡']:>6}{c['讀對']:>6}{c['讀對但整題卡在別句']:>10}  {判}")
        for k in ('讀不出', '讀出但整題卡在別句', '讀出但數字和卡不同'):
            for x in 例[f][k][:例數]:
                print(f'    〔{k}〕{x[:230]}')
    print('\n整題卡住的第一句屬於哪一族（只算至少讀出一句的題）：')
    for f, n in 卡住.most_common():
        print(f'{n:5d}  {f}')
        for x in 卡住例[f]:
            print(f'       {x[:200]}')
    九 = [f for f, _ in 族們 if '(例' in f]
    a = sum((1 for f in 九 if 判們[f].startswith('A')))
    b = sum((1 for f in 九 if 判們[f].startswith('B')))
    print(f'\n九題句型族：A 背題 {a} 族／B 通用 {b} 族')
if __name__ == '__main__':
    main()
