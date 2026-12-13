# -*- coding: utf-8 -*-
import ast
import collections
import datetime as dt
import json
import os
import re
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
表夾 = os.path.join(MOD, '英文階梯', '概念表_分')
出夾 = os.path.join(MOD, '分層', '圈圈圖')
_RE函式 = {'compile', 'match', 'search', 'fullmatch', 'finditer', 'findall', 'sub', 'split'}
修飾概念 = {'時間詞', '描述', '限定', '未來時', '連接', '時段', '副詞', '語氣'}
修飾字 = {'still', 'just', 'also', 'only', 'then', 'now', 'later', 'again', 'equally', 'evenly', 'all', 'of', 'the', 'a', 'an', 'his', 'her', 'their', 'its', 'some', 'in', 'total', 'altogether', 'away', 'more', 'already'}

def _讀詞表():
    詞概 = collections.defaultdict(collections.Counter)
    for fn in sorted(os.listdir(表夾)):
        if not fn.endswith('.jsonl') or fn.startswith('字換集合_') or 'WordNet' in fn or ('自查候選' in fn):
            continue
        for l in open(os.path.join(表夾, fn), encoding='utf-8-sig'):
            try:
                d = json.loads(l)
            except ValueError:
                continue
            w, c = (d.get('詞'), d.get('概念'))
            if not (isinstance(w, str) and isinstance(c, str)) or not re.fullmatch("[A-Za-z][A-Za-z' -]*", w):
                continue
            if c == '吸附' and str(d.get('細類', '')).startswith('吸附·'):
                c = d['細類'][3:]
            詞概[w.lower()][c] += 1
    return 詞概

def _讀集合():
    集 = {}
    for fn in sorted(os.listdir(表夾)):
        if not fn.startswith('字換集合_'):
            continue
        for l in open(os.path.join(表夾, fn), encoding='utf-8-sig'):
            try:
                d = json.loads(l)
            except ValueError:
                continue
            e = 集.setdefault(d['概念'], {'詞': [], '候選': None})
            e['詞'].append(d['詞'])
            if d.get('關係候選') and (not e['候選']):
                m = re.search('〔(?:吸附·)?([^〕]+)〕', d['關係候選'][0])
                e['候選'] = m.group(1) if m else None
    return 集

def _原形(w):
    w = w.lower()
    for 尾, 換 in (('ies', 'y'), ('es', ''), ('s', ''), ('ed', ''), ('ed', 'e'), ('ing', '')):
        if w.endswith(尾) and len(w) - len(尾) >= 2:
            yield (w[:-len(尾)] + 換)
    yield w

def _詞圈(w, 詞概):
    w = w.lower().strip()
    for f in (w, *_原形(w)):
        if f in 詞概:
            for c, _ in 詞概[f].most_common():
                if c != '句構':
                    return c
            return None
    return None

def _攤(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        a, b = (_攤(node.left), _攤(node.right))
        return None if a is None or b is None else a + b
    if isinstance(node, ast.JoinedStr):
        return ''.join((v.value if isinstance(v, ast.Constant) else '⟦變:f⟧' for v in node.values))
    if isinstance(node, ast.Call):
        fn = node.func.id if isinstance(node.func, ast.Name) else node.func.attr if isinstance(node.func, ast.Attribute) else ''
        if fn in ('_集', '集') and node.args and isinstance(node.args[0], ast.Constant):
            return f'⟦集:{node.args[0].value}⟧'
        if fn in ('_名式', '式'):
            return '⟦人⟧'
        if fn == 'escape':
            return '⟦詞:變⟧'
        if fn == 'join':
            return '⟦變:join⟧'
        return f'⟦變:{fn}⟧'
    if isinstance(node, ast.Name):
        return '⟦數⟧' if node.id in ('_數', '數', '_數式') else f'⟦變:{node.id}⟧'
    return None

def 樣式們(path):
    try:
        tree = ast.parse(open(path, encoding='utf-8-sig').read())
    except (SyntaxError, ValueError, OSError):
        return []
    out = []
    所在 = {}
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(fn):
                所在.setdefault(id(n), fn.name)
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and (n.func.attr in _RE函式) and isinstance(n.func.value, ast.Name) and (n.func.value.id == 're') and n.args:
            s = _攤(n.args[0])
            if s and re.search('[A-Za-z]{3}', s):
                out.append((所在.get(id(n), '<模組>'), n.lineno, s))
    return out
_數樣 = re.compile('^(?:\\\\d[\\\\d,.\\]\\[]*[+*]?|\\(\\\\d\\+[^)]*\\)|\\\\\\$\\?)')

def _切頂層(s):
    out, 深, 起 = ([], 0, 0)
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            i += 2
            continue
        if c == '[':
            j = s.find(']', i + 1)
            i = (j if j > 0 else i) + 1
            continue
        if c == '(':
            深 += 1
        elif c == ')':
            深 -= 1
        elif c == '|' and 深 == 0:
            out.append(s[起:i])
            起 = i + 1
        i += 1
    out.append(s[起:])
    return out

def 單元們(s, 詞概, 集表):
    s = s.replace('(?i)', '')
    out = []
    i = 0

    def 加(名, 可選=False):
        if 名:
            out.append((名, 可選))
    while i < len(s):
        c = s[i]
        if s.startswith('⟦', i):
            j = s.index('⟧', i)
            tok = s[i + 1:j]
            i = j + 1
            可選 = i < len(s) and s[i] in '?*'
            if tok == '人':
                加('人', 可選)
            elif tok == '數':
                加('數', 可選)
            elif tok.startswith('集:'):
                名 = tok[2:]
                e = 集表.get(名)
                圈 = (e or {}).get('候選')
                if not 圈 and e:
                    cs = collections.Counter((_詞圈(w, 詞概) for w in e['詞']))
                    cs.pop(None, None)
                    圈 = cs.most_common(1)[0][0] if cs else None
                加(圈 or f'集:{名}', 可選)
            else:
                加('任意', 可選)
            continue
        if c == '\\':
            nx = s[i + 1:i + 2]
            if nx == 'd':
                i += 2
                while i < len(s) and s[i] in '+*[],.\\d$?':
                    i += 1
                加('數')
                continue
            i += 2
            continue
        if c == '[':
            j = s.find(']', i + 1)
            cls = s[i:j + 1] if j > 0 else s[i:]
            i = (j if j > 0 else len(s)) + 1
            q = ''
            while i < len(s) and s[i] in '+*?{}0123456789,':
                q += s[i]
                i += 1
            if 'A-Z' in cls and 'a-z' in cls and ("'" not in cls) and (q.startswith('+') is False) and cls.startswith('[A-Z]'):
                加('人')
            elif cls.startswith('[^'):
                加('任意', True)
            elif 'a-z' in cls:
                加('名詞' if ' ' not in cls else '任意', '?' in q or '*' in q)
            continue
        if c == '(':
            深, j = (0, i)
            while j < len(s):
                if s[j] == '\\':
                    j += 2
                    continue
                if s[j] == '(':
                    深 += 1
                elif s[j] == ')':
                    深 -= 1
                    if 深 == 0:
                        break
                j += 1
            內 = s[i + 1:j]
            if 內.startswith('?:'):
                內 = 內[2:]
            elif 內.startswith('?P<'):
                內 = 內[內.index('>') + 1:]
            elif 內.startswith(('?=', '?!', '?<=', '?<!')):
                i = j + 1
                continue
            i = j + 1
            可選 = i < len(s) and s[i] in '?*'
            if 可選:
                i += 1
            枝 = _切頂層(內)
            if all((re.fullmatch("[A-Za-z' ]+", b.strip()) for b in 枝 if b.strip())) and any((b.strip() for b in 枝)):
                cs = collections.Counter()
                for b in 枝:
                    for w in b.split():
                        g = _詞圈(w, 詞概)
                        if g:
                            cs[g] += 1
                if cs:
                    加(cs.most_common(1)[0][0], 可選)
                else:
                    ws = [b.strip().lower() for b in 枝 if b.strip()]
                    加('修飾' if any((w.split()[0] in 修飾字 for w in ws)) else '詞:' + ws[0], 可選)
            else:
                子 = 單元們(枝[0], 詞概, 集表)
                for 名, 選 in 子:
                    加(名, 選 or 可選)
            continue
        if c == '.' and s[i + 1:i + 2] in ('*', '+'):
            i += 2
            if i < len(s) and s[i] == '?':
                i += 1
            加('任意', True)
            continue
        m = re.match("[A-Za-z][A-Za-z']*", s[i:])
        if m:
            w = m.group(0)
            i += len(w)
            可選 = i < len(s) and s[i] == '?'
            if 可選:
                可選 = False
                i += 1
            if len(w) <= 1:
                continue
            g = _詞圈(w, 詞概)
            加(g or ('修飾' if w.lower() in 修飾字 else '詞:' + w.lower()), 可選)
            continue
        i += 1
    return out

def 樣板檔():
    fs = [f for f in os.listdir(MOD) if f.endswith('.py') and (f.startswith('英文讀解') or f.startswith('英文樣板'))]
    return sorted(fs)

def 建(只檔=None, 印=print):
    詞概, 集表 = (_讀詞表(), _讀集合())
    樣板 = []
    for f in 只檔 or 樣板檔():
        for 函, 行, s in 樣式們(os.path.join(MOD, f)):
            u = 單元們(s, 詞概, 集表)
            主 = [n for n, 選 in u if not 選]
            if len(主) >= 2:
                樣板.append({'檔': f, '函式': 函, '行': 行, '單元': u, '主': 主})
    節點, 邊, 子 = (collections.Counter(), collections.Counter(), collections.defaultdict(set))
    繞 = collections.defaultdict(collections.Counter)
    for k, t in enumerate(樣板):
        主 = t['主']
        for n in set(主):
            節點[n] += 1
        for a, b in zip(主, 主[1:]):
            邊[a, b] += 1
        for L in (2, 3):
            for j in range(len(主) - L + 1):
                seg = tuple(主[j:j + L])
                if '任意' in seg or all((x.startswith('詞:') for x in seg)):
                    continue
                子[seg].add(k)
        前 = '（開頭）'
        for n, 選 in t['單元']:
            if 選:
                繞[前][n] += 1
            else:
                前 = n
    共用 = sorted(((seg, ks) for seg, ks in 子.items() if len(ks) >= 2), key=lambda x: (-len(x[1]), -len(x[0])))
    return {'樣板數': len(樣板), '樣板': 樣板, '節點': 節點, '邊': 邊, '共用': 共用, '繞回': 繞}

def _名(seg):
    return '→'.join((f'〔{x}〕' for x in seg))

def 輸出(r, 日=None, 印=print, A1七七=None):
    日 = 日 or dt.datetime.now().strftime('%m%d')
    os.makedirs(出夾, exist_ok=True)
    樣 = r['樣板']
    j = {'日期': dt.datetime.now().strftime('%Y-%m-%d %H:%M'), '樣板數': r['樣板數'], '節點': dict(r['節點'].most_common()), '邊數': len(r['邊']), '邊': [{'從': a, '到': b, '條': c} for (a, b), c in r['邊'].most_common()], '子圈共用': [{'子圈': list(seg), '共用樣板數': len(ks), '例': [f"{樣[k]['檔']}:{樣[k]['行']}（{樣[k]['函式']}）" for k in sorted(ks)[:5]]} for seg, ks in r['共用'][:300]], '繞回': {前: dict(c.most_common()) for 前, c in sorted(r['繞回'].items(), key=lambda kv: -sum(kv[1].values()))}, 'A1七七壓縮': A1七七}
    p = os.path.join(出夾, f'圈圈圖_{日}.json')
    json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    md = [f"# 圈圈圖摘要（{j['日期']}，工具\\樣板轉概念.py 圈圈圖）", '', f"英文樣板檔 {len(樣板檔())} 支、可讀成圈序列的樣式 {r['樣板數']} 條；圈（節點）{len(r['節點'])} 種、連線 {len(r['邊'])} 種。", '（粗剖析：regex 攤平成單元序列、字查概念表；夠用來數共用，不是完整語法。）', '', '## 前 20 個最被共用的子圈', '', '| # | 子圈 | 共用樣板數 | 例（檔:行） |', '|---|---|---|---|']
    for i, (seg, ks) in enumerate(r['共用'][:20], 1):
        ex = '；'.join((f"{樣[k]['檔']}:{樣[k]['行']}" for k in sorted(ks)[:2]))
        md.append(f'| {i} | {_名(seg)} | {len(ks)} | {ex} |')
    md += ['', '## 可繞回的修飾（可選單元掛在哪個圈後面，前 15）', '', '| 掛在 | 繞回的單元（次數） |', '|---|---|']
    for 前, c in sorted(r['繞回'].items(), key=lambda kv: -sum(kv[1].values()))[:15]:
        md.append(f'| 〔{前}〕 | ' + '、'.join((f'〔{n}〕×{k}' for n, k in c.most_common(6))) + ' |')
    if A1七七:
        md += ['', '## A1七七（已字換集合）壓成圖', '', f"樣式 {A1七七['樣式']} 條、單元總數 {A1七七['單元總數']} → 圖節點 {A1七七['節點']}、連線 {A1七七['邊']}；壓縮比（單元總數／(節點＋連線)）≈ {A1七七['壓縮比']}——越大＝越多部件可共用。"]
    open(os.path.join(出夾, '摘要.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
    印(f"圈圈圖：樣式 {r['樣板數']} 條、節點 {len(r['節點'])}、連線 {len(r['邊'])}、共用子圈（≥2 條）{len(r['共用'])} → {p}")
    for seg, ks in r['共用'][:8]:
        印(f'  {_名(seg)}：{len(ks)} 條')
    return p

def 主(印=print):
    r = 建(印=印)
    a = 建(只檔=['英文讀解_A1七七.py'], 印=印)
    單 = sum((len(t['主']) for t in a['樣板']))
    A = {'樣式': a['樣板數'], '單元總數': 單, '節點': len(a['節點']), '邊': len(a['邊']), '壓縮比': round(單 / max(1, len(a['節點']) + len(a['邊'])), 2)}
    return 輸出(r, A1七七=A, 印=印)
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    主()
