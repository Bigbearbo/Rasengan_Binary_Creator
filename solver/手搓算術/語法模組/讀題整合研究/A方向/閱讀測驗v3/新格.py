# -*- coding: utf-8 -*-
import json, random, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2]))
import 程式出題 as G
from 取題 import 是保留
PH, PHD = (G.PH, G.PHD)

def 葉們(t, path=()):
    out = []
    f, a = t
    if f in ('add', 'sub') and len(a) == 2 and (sum((1 for x in a if G.has_q(x) or (isinstance(x, tuple) and G.has_q(x)))) == 1) and any((isinstance(x, str) and G.num(x) is not None for x in a)) and (len(path) > 0):
        out.append((path, '向', f))
    for i, x in enumerate(a):
        p = path + (i,)
        if isinstance(x, tuple):
            out += 葉們(x, p)
        elif isinstance(x, str):
            s = x.strip()
            if s in ('-', '?', 'x', '', 'start') or PH in s:
                continue
            if f in G.OPS and G.num(s) is None:
                continue
            if len(path) == 0 and i == 0:
                continue
            if len(path) == 0 and i == 1 and (len(a) >= 3) and (G.num(s) is None):
                continue
            if len(path) == 0 and i == len(a) - 1 and (len(a) >= 4) and (G.num(s) is None) and (f in ('rate',)):
                out.append((p, '葉', s))
                continue
            out.append((p, '葉', s))
    return out

def 換葉(t, path, new):
    if not path:
        return new
    f, a = t
    a = list(a)
    a[path[0]] = 換葉(a[path[0]], path[1:], new) if len(path) > 1 else new
    return (f, a)

def 轉文(t):
    if isinstance(t, str):
        return t
    f, a = t
    return f'{f}(' + ', '.join((轉文(x) for x in a)) + ')'

def 取葉(t, path):
    for i in path:
        t = t[1][i]
    return t

def 向換(t, path):
    return t

def 抽(種子, 個數, 前綴, 排除題, 池='卡住.json'):
    rnd = random.Random(種子)
    卡住 = json.loads((HERE / 池).read_text(encoding='utf-8'))
    cand = []
    for x in 卡住:
        k = x['題']
        if k in 排除題 or not x.get('卡住句') or 是保留(k):
            continue
        card = G.正版卡(k)
        if not card:
            continue
        cand.append((k, x['卡住句'], card))
    rnd.shuffle(cand)
    out = []
    for k, 句們, card in cand:
        if len(out) >= 個數:
            break
        s = rnd.choice(句們)
        n = s['句號']
        行們 = []
        for i, l in enumerate(card):
            if G.句號(l) != n:
                continue
            tx = G.清行(l)
            if re.match('(ask|參考算法|equation|offer|job|same|is|default|rest)\\b', tx):
                continue
            t = G.parse(tx)
            if not isinstance(t, tuple):
                continue
            行們.append((i, t))
        if not 行們:
            continue
        i, t = rnd.choice(行們)
        cs = 葉們(t)
        if not cs:
            continue
        path, 種, 內容 = rnd.choice(cs)
        if 種 == '向':
            tt = t
            sub = 取葉(t, path[:-1]) if False else None
            node = 取葉(t, path) if path else t
            新 = (PHD, node[1])
            新樹 = 換葉(t, path, 新) if path else 新
            行 = 轉文(新樹)
            槽, 正 = ('向', {'代': f'^{內容}$'})
        else:
            節 = 換葉(t, path, PH)
            行 = 轉文(節)
            if G.num(內容) is not None:
                槽, 正 = ('值', {'值': str(G.num(內容))})
            else:
                槽, 正 = ('參', {'代': '\\b' + re.escape(G.norm(內容)) + '\\b'})
        out.append({'id': f'{前綴}{len(out) + 1:02d}', '題': k, '句號': n, '行': 行, '槽類': 槽, '正': 正})
    return out

def 看(格們):
    for g in 格們:
        k = g['題']
        print(f"=== {g['id']} {k} 卡住的是第 {g['句號']} 句")
        for j, s in enumerate(G.句們(k), 1):
            print(f'  S{j}: {s}')
        print('  空格行:', g['行'], f"[{g['槽類']}]")
        card = G.正版卡(k)
        m = G.格行模(g['行'])
        for l in card:
            if m.match(G.norm(G.清行(l))):
                continue
            print('  卡:', re.sub('"[^"]*"', '', l).strip())
if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    種子, 個數, 前綴, 輸出 = (int(args[0]), int(args[1]), args[2], args[3])
    排除 = set()
    全 = ['格50.json', '保留30.json'] + sorted((x.name for x in HERE.glob('新開發30*.json'))) + sorted((x.name for x in HERE.glob('新保留30*.json')))
    for f in 全:
        p = HERE / f
        if p.exists() and f != 輸出:
            排除 |= {g['題'] for g in json.loads(p.read_text(encoding='utf-8')).get('格', [])}
    池 = next((x.split('=', 1)[1] for x in sys.argv if x.startswith('--池=')), '卡住.json')
    格 = 抽(種子, 個數, 前綴, 排除, 池)
    if '--看' in sys.argv:
        看(格)
    else:
        (HERE / 輸出).write_text(json.dumps({'說明': f'R三 12-02：新格.py 種子 {種子} 機械抽格（排除開發50／舊保留30／其他新集）。', '格': 格}, ensure_ascii=False, indent=1), encoding='utf-8')
        print('寫出', 輸出, len(格))
