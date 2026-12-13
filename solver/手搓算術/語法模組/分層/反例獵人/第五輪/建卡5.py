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
out = json.load(open(os.path.join(HERE, '卡_程式.json'), encoding='utf-8'))
seen = {tuple(x['卡']) for x in out}
n = 0
f = os.path.join(HERE, '變形原題5.jsonl')
if os.path.exists(f):
    for l in open(f, encoding='utf-8'):
        x = json.loads(l)
        try:
            card = [正規(c) for c in x['卡'] if isinstance(c, str)]
            if not card or not card[-1].startswith('ask('):
                continue
            if not all((re.search('#(\\d+|常識)\\s*$', c) for c in card)):
                card = [c if re.search('#(\\d+|常識)\\s*$', c) else c + f' #{i + 1}' for i, c in enumerate(card)]
            e = x['expr'].strip()
            if e.upper().startswith('REFUSE'):
                期 = '拒'
            else:
                v = ev(ast.parse(e, mode='eval'))
                if v.denominator != 1 or v < 0:
                    continue
                期 = str(int(v))
        except Exception:
            continue
        if tuple(card) in seen:
            continue
        seen.add(tuple(card))
        n += 1
        out.append({'題號': f'變形-獵1205m-{n:03d}', '期望': 期, '來源': x['來源'], '原題': x['原題'], '種': x['種'], '題': x.get('題'), '卡': card})
with open(os.path.join(HERE, '候選卡_5.jsonl'), 'w', encoding='utf-8') as g:
    for o in out:
        g.write(json.dumps(o, ensure_ascii=False) + '\n')
print('總', len(out), '模型卡', n)
