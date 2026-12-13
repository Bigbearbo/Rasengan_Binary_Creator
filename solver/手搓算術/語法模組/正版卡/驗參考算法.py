# -*- coding: utf-8 -*-
import json, re, sys
from fractions import Fraction as F
from pathlib import Path
這裡 = Path(__file__).parent
官方 = (這裡.parent / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl').read_text(encoding='utf-8').splitlines()
標 = {}
for i, l in enumerate(官方):
    d = json.loads(l)
    m = re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
    標[d.get('id') or f'train-{i}'] = F(m.group(1).replace(',', '')) if m else None

def 切(s):
    out, depth, cur = ([], 0, '')
    for ch in s:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out

def 解(s):
    s = s.strip()
    m = re.match('^([^()]+?)\\((.*)\\)$', s, re.S)
    if not m:
        return None
    return (m.group(1).strip(), 切(m.group(2)))

def 事實列(卡):
    out = []
    for l in 卡:
        l = l.strip()
        m = re.match('^(.*?\\))(?:\\.\\s*\\".*\\"\\s*#\\d+|\\s*#常識|\\s*#\\d+)$', l, re.S)
        if not m:
            raise ValueError('格式不對：' + l[:80])
        r = 解(m.group(1))
        if r:
            out.append(r)
    return out

def 算(s, 事, 深=0):
    if 深 > 40:
        raise RecursionError('太深')
    s = s.strip()
    if re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', s):
        return F(s)
    r = 解(s)
    if r is None:
        raise ValueError('不是數也不是式：' + s)
    名, 參 = r
    if 名 in ('add', 'sub', 'mul', 'div'):
        v = [算(a, 事, 深 + 1) for a in 參]
        x = v[0]
        for y in v[1:]:
            x = x + y if 名 == 'add' else x - y if 名 == 'sub' else x * y if 名 == 'mul' else x / y
        return x
    if 名 == 'count':
        return F(len(參))
    q = [i for i, a in enumerate(參) if a.strip() == '?']
    if len(q) != 1:
        raise ValueError('要剛好一個 ?：' + s)
    for n2, p2 in 事:
        if n2 == 名 and len(p2) == len(參) and all((i == q[0] or p2[i].strip() == 參[i].strip() for i in range(len(參)))):
            return 算(p2[q[0]], 事, 深 + 1)
    raise LookupError('找不到事實行：' + s)

def 驗(檔):
    對 = 錯 = 壞 = 0
    for l in Path(檔).read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        x = json.loads(l)
        try:
            事 = 事實列(x['卡'])
            參 = [r for r in 事 if r[0] == '參考算法']
            事 = [r for r in 事 if r[0] != '參考算法']
            v = 算(參[-1][1][0], 事)
        except Exception as e:
            壞 += 1
            print('壞', x['題號'], type(e).__name__, e)
            continue
        if v == 標.get(x['題號']):
            對 += 1
        else:
            錯 += 1
            print('不符', x['題號'], '算出', float(v), '標答', float(標[x['題號']]) if 標.get(x['題號']) is not None else None)
    print(f'算得出標答 {對}／不符 {錯}／算不動 {壞}')
if __name__ == '__main__':
    驗(sys.argv[1])
