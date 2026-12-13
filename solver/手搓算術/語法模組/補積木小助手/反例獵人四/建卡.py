# -*- coding: utf-8 -*-
import json, os, re, sys, ast, operator as op
START = int(sys.argv[1]) if len(sys.argv) > 1 else 0
PRE = sys.argv[2] if len(sys.argv) > 2 else ''
OUTF = sys.argv[3] if len(sys.argv) > 3 else '候選卡_1202.jsonl'
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
OPS = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv, ast.USub: op.neg}

def ev(n):
    if isinstance(n, ast.Expression):
        return ev(n.body)
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
        return Fraction(str(n.value))
    if isinstance(n, ast.BinOp) and type(n.op) in OPS:
        return OPS[type(n.op)](ev(n.left), ev(n.right))
    if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
        return OPS[type(n.op)](ev(n.operand))
    raise ValueError('expr')

def 正規(l):
    l = l.strip()
    l = re.sub('\\)\\s+\\"', '). "', l)
    return l
out, seen, n = ([], set(), 0)
for i, l in enumerate(open(os.path.join(HERE, '變形原題.jsonl'), encoding='utf-8')):
    if i < START:
        continue
    x = json.loads(l)
    try:
        card = [正規(c) for c in x['卡'] if isinstance(c, str)]
        if not card or not card[-1].startswith('ask('):
            continue
        e = x['expr'].strip()
        if e.upper() == 'REFUSE':
            期 = '拒'
        else:
            v = ev(ast.parse(e, mode='eval'))
            if v.denominator != 1 or v < 0:
                continue
            期 = str(int(v))
    except Exception:
        continue
    key = tuple(card)
    if key in seen:
        continue
    seen.add(key)
    n += 1
    out.append({'題號': f'變形-獵1202{PRE}-{n:03d}', '期望': 期, '來源': x['來源'], '原題': x['原題'], '種': x['種'], '題': x.get('題'), '卡': card})
with open(os.path.join(HERE, OUTF), 'w', encoding='utf-8') as f:
    for o in out:
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
print('候選', len(out))
