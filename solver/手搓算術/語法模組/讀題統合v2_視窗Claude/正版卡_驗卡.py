# -*- coding: utf-8 -*-
import json, sys, re
from fractions import Fraction
sys.dont_write_bytecode = True
sys.path.insert(0, '__internal__/程式腦補缺')
sys.path.insert(0, '__internal__/資訊句')
import 卡重判 as K
K.setup()
P, gold = K.載入()
P = {d['id']: d for d in P}

def 補引號(sents, l):
    m = re.match('(.*?)\\s*#(\\d+)\\s*$', l.strip())
    body, n = (m.group(1), int(m.group(2))) if m else (l.strip(), None)
    body = body.rstrip('.') + '.'
    if n:
        return f'{body} "{sents[n - 1]}" #{n}'
    return body

def 行守門(sents, lines):
    B = K.S.B
    allow = set()
    for t in sents:
        allow |= B.allowed_numbers(t)
    text = ' '.join(sents)
    bad = []
    for i, l in enumerate(lines, 1):
        o = K.S.R.解析.parse_one(l)
        if o.get('概念') == '未讀':
            bad.append((i, '解析：' + str(o.get('參數'))[:60]))
            continue
        try:
            w = B.provenance_check(o, allow, text)
        except Exception as e:
            w = '例外：' + type(e).__name__
        if w:
            bad.append((i, w))
    return bad

def 驗(cards, only=None):
    out = {}
    for k, ls in cards.items():
        if only and k not in only:
            continue
        sents = P[k]['sentences']
        lines = [補引號(sents, l) for l in ls]
        r = K.判一讀(sents, lines)
        st, v = (r['status'], r.get('value'))
        g = gold.get(k)
        j = '拒' if st != 'ok' else '對' if K.同(v, g) else '錯'
        out[k] = {'判': j, '值': v, '標': g, '拒因': r.get('拒答原因'), 'lines': lines, '行守門': 行守門(sents, lines)}
    return out
if __name__ == '__main__':
    cards = json.load(open(sys.argv[1], encoding='utf-8'))
    only = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
    res = 驗(cards, only)
    from collections import Counter
    for k, v in res.items():
        print(k, v['判'], v['值'], '標', v['標'], '|', (v['拒因'] or '')[:100], v['行守門'] if v['判'] != '對' else '')
    print(dict(Counter((v['判'] for v in res.values()))))
    if len(sys.argv) > 3:
        json.dump(res, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
