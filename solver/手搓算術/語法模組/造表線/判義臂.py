# -*- coding: utf-8 -*-
import json, os, re, sys, collections
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get('語法模組') or os.path.dirname(HERE))
sys.path.insert(0, HERE)
_詞 = 'one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand half twice double triple dozen quarter third'.split()

def _數包(s):
    c = collections.Counter((x.replace(',', '') for x in re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?', s)))
    低 = s.lower()
    for w in _詞:
        n = len(re.findall('\\b' + w + 's?\\b', 低))
        if n:
            c['詞:' + w] = n
    return c

def _樹(q, 金):
    import 造表2 as Z
    try:
        v, t = Z.解(re.sub('\\s+', ' ', q).strip())
    except Exception as e:
        v, t = (None, '例外 ' + repr(e)[:50])
    if v is None:
        return ('拒', str(t).split('\n')[0][:80])
    try:
        return ('對' if F(str(v)) == F(str(金)) else '錯', str(v))
    except Exception:
        return ('錯', str(v))
if __name__ == '__main__':
    L = [json.loads(l) for l in open(sys.argv[1], encoding='utf-8') if l.strip().startswith('{')]
    c0, c1, out = (collections.Counter(), collections.Counter(), [])
    for d in L:
        a0, s0 = _樹(d['problem'], d['answer'])
        c0[a0] += 1
        r = {'id': d['id'], '原句': a0, '原句說': s0}
        if d.get('改寫'):
            if _數包(d['改寫']) != _數包(d['problem']):
                r.update(改寫='不算', 改寫說='甲：改寫動了數字')
                c1['不算（動了數字）'] += 1
            else:
                a1, s1 = _樹(d['改寫'], d['answer'])
                r.update(改寫=a1, 改寫說=s1)
                c1[a1] += 1
        out.append(r)
        if r.get('改寫') in ('錯', '不算') or a0 == '錯':
            print(r)
    print('第零臂（原句）', dict(c0))
    print('改寫臂', dict(c1))
    if len(sys.argv) > 2:
        json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
