# -*- coding: utf-8 -*-
import json, os, re, ast, operator as op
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
    return re.sub('\\)\\s+\\"', '). "', l.strip())
n = 0
seen = set()
out = []
for l in open(os.path.join(HERE, '變形原題6.jsonl'), encoding='utf-8'):
    x = json.loads(l)
    try:
        card = [正規(c) for c in x['卡'] if isinstance(c, str)]
        if not card or not card[-1].startswith('ask('):
            continue
        card = [c if re.search('#(\\d+|常識)\\s*$', c) else c + f' #{i + 1}' for i, c in enumerate(card)]
        v = ev(ast.parse(x['expr'].strip(), mode='eval'))
        if v.denominator != 1 or v <= 0:
            continue
    except Exception:
        continue
    if tuple(card) in seen:
        continue
    seen.add(tuple(card))
    n += 1
    out.append({'題號': f'變形-獵1203m-{n:03d}', '期望': str(int(v)), '來源': x['來源'], '原題': x['原題'], '種': x['種'], '型': x['型'], '題': x.get('題'), '卡': card})
with open(os.path.join(HERE, '模型卡_6.jsonl'), 'w', encoding='utf-8') as g:
    for o in out:
        g.write(json.dumps(o, ensure_ascii=False) + '\n')
print('模型卡', len(out))
