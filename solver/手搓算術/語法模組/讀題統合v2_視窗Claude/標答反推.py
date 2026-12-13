# -*- coding: utf-8 -*-
import sys, json, re, zipfile, time, itertools, collections
from fractions import Fraction as F
from pathlib import Path
WN = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'half': F(1, 2), 'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3, 'dozen': 12, 'quarter': F(1, 4), 'third': F(1, 3), 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'fifty': 50, 'hundred': 100, 'thousand': 1000}
KC = [100, 12, 7, 60, 24, 52, 365, 2]

def 數(formal):
    out = []
    for a, b in re.findall('(?<![\\w.])(\\d+(?:\\.\\d+)?)(?:/(\\d+(?:\\.\\d+)?))?(?![\\w]*\\()', formal.replace(',', '')):
        try:
            v = F(a) / F(b) if b else F(a)
        except ZeroDivisionError:
            continue
        out.append(v)
    seen, res = (collections.Counter(), [])
    for v in out:
        if seen[v] < 2:
            seen[v] += 1
            res.append(v)
    return res

def 可達(nums, gold, k=4, 限=40000):
    nums = nums[:9]
    n = len(nums)
    lv = {1 << i: {nums[i]} for i in range(n)}
    if gold in nums:
        return 1
    for size in range(2, k + 1):
        new = collections.defaultdict(set)
        for m1, v1 in list(lv.items()):
            b1 = bin(m1).count('1')
            for m2, v2 in list(lv.items()):
                if m1 & m2 or b1 + bin(m2).count('1') != size or m1 > m2:
                    continue
                t = new[m1 | m2]
                for a in v1:
                    for b in v2:
                        for r in (a + b, a - b, b - a, a * b, a / b if b else None, b / a if a else None):
                            if r is None or r < 0 or r.denominator > 1000 or (r > 10 ** 9):
                                continue
                            if r == gold:
                                return size
                            if len(t) < 限:
                                t.add(r)
        for m, v in new.items():
            lv.setdefault(m, set()).update(v)
    return 0
if __name__ == '__main__':
    z = zipfile.ZipFile(sys.argv[1])
    上限 = float(sys.argv[4]) if len(sys.argv) > 4 else 1000000000.0
    P = {d['id']: d for d in (json.loads(l) for l in z.open('problems.jsonl'))}
    gold = json.load(z.open('gold.json'))
    R = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))['逐題']
    outp = Path(sys.argv[3])
    done = json.loads(outp.read_text(encoding='utf-8'))['逐題'] if outp.exists() else {}
    t0 = time.time()
    for k, pts in R.items():
        if k in done or not pts or any((p['可問'] for p in pts)):
            continue
        if time.time() - t0 > 上限:
            break
        d = P[k]
        L = d['reads']['A']['lines']
        forms = [l.split(' "')[0] for l in L]
        try:
            g = F(str(gold[k]).replace(',', ''))
        except Exception:
            done[k] = {'級': '標答非數'}
            continue
        nums = 數(' '.join((f for f in forms if not f.startswith('ask('))))
        words = [F(WN[w]) for w in re.findall('[a-z]+', d['question'].lower()) if w in WN]
        words = list(dict.fromkeys(words))[:3]
        級, 用 = ('丁', 0)
        for name, extra in (('甲', []), ('乙', words), ('丙', None)):
            if name == '丙':
                for c in KC:
                    用 = 可達(nums + [F(c)], g, 4 if len(nums) <= 7 else 3)
                    if 用:
                        break
            elif name == '甲' or extra:
                用 = 可達(nums + extra, g, 4 if len(nums) + len(extra) <= 8 else 3)
            if 用:
                級 = name
                break
        facts = ' '.join((f for f in forms if not f.startswith('ask('))).lower()
        ask = next((f for f in forms if f.startswith('ask(')), '')
        ents = [x.strip() for x in re.findall('\\(([^(),?]+),\\s*([^(),?]+),', ask) for x in x if x.strip() not in ('-', '?')]
        done[k] = {'級': 級, '運算元': 用, '數的個數': len(nums), '重複行': len(forms) != len(set(forms)), '所求詞沒在事實句': [e for e in ents if e.lower() not in facts][:3], '拒因': next((x.split('：')[0] for x in d['程式腦拒因'] if not x.startswith(('LLM', '無讀取'))), '?')}
    c = collections.Counter((v['級'] for v in done.values()))
    by = collections.defaultdict(collections.Counter)
    for v in done.values():
        if '拒因' in v:
            by[v['拒因']][v['級']] += 1
    flags = {'甲裡有重複行': sum((1 for v in done.values() if v['級'] == '甲' and v.get('重複行'))), '甲裡所求詞沒在事實句': sum((1 for v in done.values() if v['級'] == '甲' and v.get('所求詞沒在事實句'))), '甲且兩個旗標都沒有': sum((1 for v in done.values() if v['級'] == '甲' and (not v.get('重複行')) and (not v.get('所求詞沒在事實句'))))}
    待 = sum((1 for k, p in R.items() if p and (not any((x['可問'] for x in p))) and (k not in done)))
    outp.write_text(json.dumps({'說明': __doc__, '統計': dict(c), '旗標': flags, '依拒因': {k: dict(v) for k, v in by.items()}, '未跑': 待, '逐題': done}, ensure_ascii=False, indent=0), encoding='utf-8')
    print('已跑', len(done), '未跑', 待, dict(c), flags)
