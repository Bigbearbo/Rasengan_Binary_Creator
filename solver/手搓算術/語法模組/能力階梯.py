# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
from pathlib import Path
G = Path(__file__).resolve().parent
sys.path.insert(0, str(G))
import 取題
表 = json.loads((G / '能力階梯.json').read_text(encoding='utf-8'))
卡詞階 = 表['卡詞→階']
運算 = re.compile('\\b(add|sub|mul|div)\\(')
期初 = re.compile('\\b(first|start|original|initial|begin\\w*)\\b', re.I)
裁判版 = 'v2 前向方程比主＋物＋時點（L 第十三任 12-01，train-1379）'

def _頂層參數(s, i):
    參, 深, 起 = ([], 1, i)
    while i < len(s) and 深:
        c = s[i]
        if c in '([':
            深 += 1
        elif c in ')]':
            深 -= 1
        if c == ',' and 深 == 1 or 深 == 0:
            參.append(s[起:i].strip().lower())
            起 = i + 1
        i += 1
    return (參, i)
_運算頭 = {'add', 'sub', 'mul', 'div', 'differ', 'round', 'sum', 'floor', 'ceil'}

def _前向方程_v1(s):
    m = re.match('\\s*equation\\((\\w+)\\(\\s*([^,]+),(.*)$', s)
    if not m:
        return False
    head, subj, rest = (m.group(1), m.group(2).strip(), m.group(3))
    depth, i = (1, 0)
    while i < len(rest) and depth:
        depth += {'(': 1, ')': -1}.get(rest[i], 0)
        i += 1
    左, 右 = (rest[:i], rest[i:])
    return '?' in 左 and re.search(f'\\b{head}\\(\\s*{re.escape(subj)}\\s*,', 右) is None

def _格們(s):
    out = set()
    for n in re.finditer('\\b([a-z_]+)\\(', s):
        if n.group(1) in _運算頭 or n.group(1) in ('equation', 'ask'):
            continue
        參, _ = _頂層參數(s, n.end())
        if len(參) >= 2:
            out.add((n.group(1), 參[0], 參[1], 參[3] if len(參) > 3 else None))
    return out

def _同格(a, b):
    return a[:3] == b[:3] and (a[3] is None or b[3] is None or a[3] == b[3])

def _聯立(s, 左格, 右格, 卡):
    行們 = [l.split(' "')[0].strip() for l in 卡]
    for x in 行們:
        m = re.match('([a-z_]+)\\(', x)
        if not m or m.group(1) in ('equation', 'ask', '參考算法') or m.group(1) in _運算頭:
            continue
        參, _ = _頂層參數(x, m.end())
        if len(參) >= 2 and _同格(左格, (m.group(1), 參[0], 參[1], 參[3] if len(參) > 3 else None)):
            return True
    for x in 行們:
        m = re.match('rest\\(([^,()]+),([^,()]+)\\)', x)
        if m and 左格[1] == m.group(1).strip().lower() and any((y[1] == 左格[1] and y[2] == m.group(2).strip().lower() for y in 右格)):
            return True
    eqs = [x for x in 行們 if x.startswith('equation(') and x != s.strip()]
    左格 = {左格}
    for e in eqs:
        m = re.match('\\s*equation\\((\\w+)\\(', e)
        if not m:
            continue
        它左, j = _頂層參數(e, m.end())
        if m.group(1) in _運算頭:
            if any((_同格(x, y) for x in 左格 for y in _格們(e))):
                return True
        elif len(它左) >= 2:
            它格 = (m.group(1), 它左[0], 它左[1], 它左[3] if len(它左) > 3 else None)
            if any((_同格(它格, y) for y in 右格)) and any((_同格(x, y) for x in 左格 for y in _格們(e[j:]))):
                return True
    return False

def _前向方程(s, 卡=None):
    m = re.match('\\s*equation\\((\\w+)\\(', s)
    if not m:
        return False
    head = m.group(1)
    if head in _運算頭:
        return _前向方程_v1(s)
    左, j = _頂層參數(s, m.end())
    if '?' not in 左 or len(左) < 2:
        return False
    左格 = (head, 左[0], 左[1], 左[3] if len(左) > 3 else None)
    右格 = _格們(s[j:])
    if any((_同格(左格, y) for y in 右格)):
        return False
    if 卡 is not None and _聯立(s, 左格, 右格, 卡):
        return False
    return True
_格 = re.compile('\\b([a-z_]+)\\((?=\\s*([^,()]+)[,)])')

def _主詞們(s):
    return {m.group(2).strip().lower() for m in _格.finditer(s) if m.group(1) not in ('ask', 'add', 'sub', 'mul', 'div', 'round', 'sum', 'floor', 'ceil')}
_主物 = re.compile('\\b([a-z_]+)\\(\\s*([^,()\\[\\]]+),\\s*([^,()\\[\\]]+)[,)]')
_列 = re.compile('\\[([^\\]]*)\\]')

def _物們(s, 只要=None):
    return {m.group(3).strip().lower() for m in _主物.finditer(s) if m.group(1) not in ('ask', 'add', 'sub', 'mul', 'div', 'round', 'sum', 'floor', 'ceil') and (只要 is None or 只要(m.group(1)))}

def _列員們(s):
    return {x.strip().lower() for m in _列.finditer(s) for x in m.group(1).split(',') if x.strip()}

def 依賴行(卡):
    頭 = [l.split(' "')[0] for l in 卡 if l.lstrip().startswith(('ask(', '參考算法('))]
    種 = set().union(*(_主詞們(h) for h in 頭)) if 頭 else set()
    物 = set().union(*(_物們(h) for h in 頭)) if 頭 else set()
    存量 = set().union(*(_物們(h, lambda p: p == 'have') for h in 頭)) if 頭 else set()
    行們 = [l for l in 卡 if not l.lstrip().startswith(('ask(', '參考算法('))]
    收 = set()
    while True:
        新 = False
        for i, l in enumerate(行們):
            if i in 收:
                continue
            s = l.split(' "')[0]
            主們 = _主詞們(s)
            列員 = _列員們(s)
            事件物 = _物們(s, lambda p: 卡詞階.get(p) == 4)
            if 主們 & 種 or 列員 & (種 | 物) or 事件物 & 存量:
                收.add(i)
                種 |= 主們 | 列員
                物 |= _物們(s)
                存量 |= _物們(s, lambda p: p == 'have')
                新 = True
        if not 新:
            break
    return [行們[i] for i in sorted(收)] or 行們

def _所求單格期初(asks):
    for a in asks:
        s = a.split(' "')[0].strip()
        m = re.match('ask\\((\\w+)\\((.*)\\)\\)\\.?\\s*$', s)
        if not m or m.group(1) in ('add', 'sub', 'mul', 'div', 'sum', 'round', 'floor', 'ceil'):
            continue
        尾 = m.group(2).rsplit(',', 1)[-1].strip()
        if 期初.search(尾):
            return True
    return False
目標謂詞 = {'goal', 'target', 'threshold', 'quota'}
目標標 = {'goal', 'target'}
_運 = {'add', 'sub', 'mul', 'div', 'sum', 'round', 'floor', 'ceil'}

def _樹(s):
    s = s.strip().rstrip('.').strip()
    i = 0

    def 項():
        nonlocal i
        j, d = (i, 0)
        while i < len(s):
            c = s[i]
            if c in '([':
                if c == '(' and d == 0:
                    名 = s[j:i].strip()
                    i += 1
                    子 = []
                    while i < len(s) and s[i] != ')':
                        子.append(項())
                        if i < len(s) and s[i] == ',':
                            i += 1
                    i += 1
                    return (名, 子)
                d += 1
            elif c in '])':
                if d == 0:
                    break
                d -= 1
            elif c == ',' and d == 0:
                break
            i += 1
        return s[j:i].strip()
    try:
        return 項()
    except (IndexError, RecursionError):
        return None

def _節點們(t, 父=None):
    if isinstance(t, tuple):
        yield (t, 父)
        for c in t[1]:
            yield from _節點們(c, t)

def _原子(t):
    return {c.strip().lower() for c in t[1] if isinstance(c, str)} if isinstance(t, tuple) else set()

def _目標格(t):
    if not isinstance(t, tuple) or not t[1]:
        return False
    頭 = t[1][0].strip().lower() if isinstance(t[1][0], str) else ''
    尾 = t[1][-1].strip().lower() if isinstance(t[1][-1], str) else ''
    return t[0] in 目標謂詞 or 頭 in 目標標 or (尾 in 目標標 and t[0] != 'rate')

def _格鍵(t):
    a = [c.strip().lower() if isinstance(c, str) else None for c in t[1][:2]]
    return (t[0],) + tuple(a)

def _主(t):
    return t[1][0].strip().lower() if isinstance(t, tuple) and t[1] and isinstance(t[1][0], str) else None

def _要反解(所求樹, 目標行):
    鍵 = set()
    for t in 目標行:
        for n, _ in _節點們(t):
            if _目標格(n):
                鍵.add(_格鍵(n))
                鍵 |= {_格鍵(c) for c in n[1] if isinstance(c, tuple)}

    def 是目標(n):
        return isinstance(n, tuple) and n[0] not in _運 and (_目標格(n) or _格鍵(n) in 鍵)
    for t in 所求樹:
        if not t[1] or not isinstance(t[1][0], tuple):
            continue
        q = t[1][0]
        if q[0] not in _運:
            真目標 = [n for g in 目標行 for n, _ in _節點們(g) if _目標格(n) and (n[0] != 'threshold' or any((isinstance(c, tuple) for c in n[1])) or _主(n) == _主(q))]
            if 真目標:
                return True
            continue
        for n, _ in _節點們(q):
            if n[0] == 'div' and n[1] and isinstance(n[1][0], tuple):
                if any((m[0] == 'sub' and any((是目標(x) for x, _ in _節點們(m))) for m, _ in _節點們(n[1][0]))):
                    return True
    return False

def 結構訊號(卡, 看行):
    訊, 帳詞, 重述 = ([], set(), False)
    asks = [l.split(' "')[0] for l in 卡 if l.lstrip().startswith(('ask(', '參考算法('))]
    事實樹 = [t for t in (_樹(l.split(' "')[0]) for l in 看行 if not l.lstrip().startswith(('ask(', '參考算法('))) if t]
    有值鍵 = {_格鍵(t) for t in 事實樹 if t[0] not in 目標謂詞 and t[1] and (not any((isinstance(c, str) and c.strip() == '?' for c in t[1])))}
    for t in 事實樹:
        if t[0] == 'threshold':
            內 = [c for c in t[1] if isinstance(c, tuple)]
            if 內 and _格鍵(內[0]) in 有值鍵:
                重述 = True
    所求樹 = [t for t in (_樹(a) for a in asks if a.lstrip().startswith('ask(')) if t]
    所求單格目標 = any((len(t[1]) == 1 and isinstance(t[1][0], tuple) and _目標格(t[1][0]) for t in 所求樹))
    目標行 = [t for t in 事實樹 if any((_目標格(n) for n, _ in _節點們(t)))]
    if 目標行 and (not 所求單格目標) and _要反解(所求樹, 目標行):
        訊.append((5, '結構 目標反解（所求是達到目標要的量／時間）', 目標行[0][0]))
    for a in asks:
        t = _樹(a)
        if not t:
            continue
        父表 = {id(n): p for n, p in _節點們(t)}
        for n, p in _節點們(t):
            if 卡詞階.get(n[0]) != 4:
                continue
            頂 = None
            while p is not None and p[0] in ('add', 'sub', 'sum'):
                頂, p = (p, 父表.get(id(p)))
            if 頂 is None:
                continue
            人 = _原子(n)
            if any((m[0] == 'have' and m[1] and isinstance(m[1][0], str) and (m[1][0].strip().lower() in 人) for m, _ in _節點們(頂))):
                帳詞.add(n[0])
    if 帳詞:
        訊.append((4, f"結構 帳本（事件 {'、'.join(sorted(帳詞))} 加減在同主存量上）", ''))
    return (訊, 帳詞, 重述)

def 分階(卡, 只看所求=True, 靜音詞=(), 結構=False):
    訊 = []
    asks = [l for l in 卡 if l.lstrip().startswith('ask(')]
    參 = [l for l in 卡 if l.lstrip().startswith('參考算法(')]
    看 = 依賴行(卡) + asks if 只看所求 else 卡
    帳詞, 重述 = (set(), False)
    if 結構:
        結訊, 帳詞, 重述 = 結構訊號(卡, 看)
        訊 += 結訊
        靜音詞 = set(靜音詞) - 帳詞
    for l in 看:
        s = l.split(' "')[0]
        for w in re.findall('\\b([a-z_]+)\\(', s):
            if w in 靜音詞:
                continue
            if w == 'threshold' and 重述:
                continue
            if w == 'equation' and _前向方程(s, 卡):
                訊.append((3, '前向方程（左邊單格、右邊不含它）＝值是式子，降回階3', s.strip()[:90]))
            elif w in 卡詞階:
                訊.append((卡詞階[w], f'詞 {w}', s.strip()[:90]))
        if '#常識' in l or s.lstrip().startswith('default('):
            訊.append((0, '常識值', s.strip()[:90]))
    式 = ' '.join((a.split(' "')[0] for a in 參 or asks))
    n = len(運算.findall(式))
    if n >= 2:
        訊.append((3, f'所求式 {n} 個運算（多步）', 式[:90]))
    elif n == 1:
        訊.append((2, '所求式 1 個運算', 式[:90]))
    事件 = any((a == 4 for a, _, _ in 訊))
    if 事件 and (_所求單格期初(asks) if 只看所求 else any((期初.search(a) for a in asks))):
        訊.append((5, '所求是期初、卡上有事件（反解）', asks[0].split(' "')[0][:90]))
    if len(asks) > 1:
        訊.append((6, f'{len(asks)} 個所求（組合）', ''))
    階 = max((a for a, _, _ in 訊), default=1)
    return (階, sorted(訊, key=lambda x: -x[0]))

def 主鏈判():
    p = G / '分層' / 'result_執行器_方言.json'
    try:
        d = json.loads(p.read_text(encoding='utf-8'))['逐題（只開發）']
        return {k: v.get('主鏈', {}).get('判') for k, v in d.items()}
    except (OSError, ValueError, KeyError):
        return {}

def main(a):
    if a and (not a[0].startswith('--')):
        for k in a:
            try:
                d = 取題.取(k)
            except Exception as e:
                print(f'✗ {k}：{e}')
                continue
            階, 訊 = 分階(d['卡'])
            print(f"== {k}：第 {階} 階（{表['階'][str(階)]['名']}）")
            for x in 訊[:6]:
                print(f'  階{x[0]}｜{x[1]}｜{x[2]}')
        return 0
    判 = 主鏈判()
    分 = collections.defaultdict(list)
    for d in 取題.開發題():
        階, 訊 = 分階(d['卡'])
        分[階].append((d['題號'], 訊[0][1] if 訊 else '', d['題目'][:110]))
    out = {}
    for 階 in sorted(分):
        L = 分[階]
        c = collections.Counter((判.get(k) for k, _, _ in L))
        out[str(階)] = {'名': 表['階'][str(階)]['名'], '題數': len(L), '對': c.get('對', 0), '錯': c.get('錯', 0), '拒': c.get('拒', 0), '沒量到': c.get(None, 0), '例': [{'題': k, '升階訊號': s, '題目': q} for k, s, q in L[:3]]}
        o = out[str(階)]
        print(f"第 {階} 階 {o['名']}：{o['題數']} 題｜對 {o['對']}／錯 {o['錯']}／拒 {o['拒']}" + (f"／沒量到 {o['沒量到']}" if o['沒量到'] else ''))
        for e in o['例']:
            print(f"    {e['題']}（{e['升階訊號']}）{e['題目']}")
    p = G / '能力階梯_分佈.json'
    舊 = {}
    try:
        舊 = json.loads(p.read_text(encoding='utf-8')).get('逐題階', {})
    except (OSError, ValueError):
        pass
    if '--對照' in a:
        舊 = json.loads(Path(a[a.index('--對照') + 1]).read_text(encoding='utf-8'))
    新 = {k: 階 for 階 in 分 for k, _, _ in 分[階]}
    out['裁判版'] = 裁判版
    out['換階'] = [{'題': k, '舊': 舊[k], '新': v} for k, v in 新.items() if k in 舊 and 舊[k] != v]
    out['逐題階'] = 新
    print(f"裁判版：{裁判版}｜換階 {len(out['換階'])} 張")
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
