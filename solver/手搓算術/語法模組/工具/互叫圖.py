# -*- coding: utf-8 -*-
import ast, collections, pathlib, sys
sys.setrecursionlimit(9999)
T = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]
頂 = ['描述入口', '看表', '走新入口', '接基本行', '到哪', '七格', '是誰的', '補空格', '補省略', '問句還原', '整題零件', '事實種類', '讀者寫行', '分開說', '切先後', '少算了一筆', '問的跟算的', '拆價', '率讀者', '付錢加減', '買賣三帳', '問平均'] + [p.stem for p in T.glob('事實_*.py')]
檔 = {n: T / f'{n}.py' for n in 頂 if (T / f'{n}.py').exists()}
for d in ('概念', '基本', '文法部件'):
    for p in (T / d).glob('*.py'):
        if not p.stem.startswith(('測試_', '試算_')):
            檔[d if p.stem == '__init__' else f'{d}.{p.stem}'] = p
邊, 用 = (collections.defaultdict(set), collections.defaultdict(set))
for 名, p in 檔.items():
    包 = 名.split('.')[0] if p.parent != T else ''
    樹 = ast.parse(p.read_text(encoding='utf-8-sig'))
    別 = {}
    for n in ast.walk(樹):
        找 = []
        if isinstance(n, ast.Import):
            找 = [(a.name, a.asname or a.name.split('.')[-1]) for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            底 = n.module or (包 if n.level else '')
            if n.level and n.module:
                底 = f'{包}.{n.module}'
            for a in n.names:
                找.append((f'{底}.{a.name}' if f'{底}.{a.name}' in 檔 else 底, a.asname or a.name))
                if 底 in 檔 and f'{底}.{a.name}' not in 檔:
                    用[名, 底].add(a.name)
        for m, 叫 in 找:
            if m in 檔 and m != 名:
                邊[名].add(m)
                別[叫] = m
    for n in ast.walk(樹):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and (n.value.id in 別):
            用[名, 別[n.value.id]].add(n.attr)

def 圈(邊):
    號, 低, 堆, 上, 果, k = ({}, {}, [], set(), [], [0])

    def 走(v):
        號[v] = 低[v] = k[0]
        k[0] += 1
        堆.append(v)
        上.add(v)
        for w in 邊.get(v, ()):
            if w not in 號:
                走(w)
                低[v] = min(低[v], 低[w])
            elif w in 上:
                低[v] = min(低[v], 號[w])
        if 低[v] == 號[v]:
            c = []
            while True:
                w = 堆.pop()
                上.discard(w)
                c.append(w)
                if w == v:
                    break
            if len(c) > 1:
                果.append(c)
    for v in 檔:
        if v not in 號:
            走(v)
    return sorted(果, key=len, reverse=True)
print('檔', len(檔), '｜圈', [len(c) for c in 圈(邊)])
去 = {a: {b for b in s if b != '描述入口' or a in ('走新入口',)} for a, s in 邊.items()}
圈2 = 圈(去)
print('不叫描述入口以後', [len(c) for c in 圈2])
print('最大圈', '、'.join(sorted(圈2[0])) if 圈2 else '')
print('── 叫描述入口的')
[print(a, sorted(用[a, '描述入口'])) for a in sorted(邊) if '描述入口' in 邊[a]]
print('── 兩支直接互叫')
[print(a, '⇄', b, sorted(用[a, b])[:6], sorted(用[b, a])[:6]) for a in sorted(去) for b in sorted(去[a]) if a < b and a in 去.get(b, ())]
