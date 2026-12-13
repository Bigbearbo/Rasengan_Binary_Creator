# -*- coding: utf-8 -*-
import ast
import collections
import json
import os
import re
import sys
MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import 程式連線表 as _連
字組 = re.compile("(?<![A-Za-z\\\\])\\((\\?:)?((?:[a-z][a-z' ]*\\|){2,}[a-z][a-z' ]*)\\)")
整串 = re.compile("^((?:[a-z][a-z' ]*\\|){2,}[a-z][a-z' ]*)$")
單名 = '([A-Z][a-z]+)'
疑組 = re.compile('(?<![A-Za-z\\\\])\\((?:\\?:)?((?:[^()|]+\\|){2,}[^()|]+)\\)')
短名 = {'m', 's', 't', 'x', 'p', 'pat', 'mq', 'mx', 'm2', 'm3', 'm4', 'r', 'q', 'rx', 're', 'w'}

def _字元位(行們, 行, 位元):
    return len(行們[行 - 1].encode('utf-8')[:位元].decode('utf-8'))

def _字面(v):
    if '"' not in v and (not v.endswith('\\')) and ('\n' not in v):
        return 'r"' + v + '"'
    if "'" not in v and (not v.endswith('\\')) and ('\n' not in v):
        return "r'" + v + "'"
    return repr(v)

def _概念表群():
    群 = collections.defaultdict(set)
    夾 = os.path.join(MOD, '英文階梯', '概念表_分')
    for fn in sorted(os.listdir(夾)):
        if not fn.endswith('.jsonl') or fn.startswith('字換集合_'):
            continue
        for l in open(os.path.join(夾, fn), encoding='utf-8-sig'):
            try:
                d = json.loads(l)
            except ValueError:
                continue
            w, c = (d.get('詞'), d.get('概念'))
            if isinstance(w, str) and isinstance(c, str) and re.fullmatch("[A-Za-z][A-Za-z' -]*", w) and (d.get('細類') != '節點'):
                群[d.get('細類') or c].add(w.lower())
    return 群

def _歸(ws, 全):
    out = set()
    for w in ws:
        w = w.lower().strip()
        out.add(next((f for f in _連.原形們(w) if f in 全), w) if w not in 全 else w)
    return out

def 關係候選(成員, 群, 全):
    M = _歸(成員, 全)
    out = []
    for k, G in 群.items():
        交 = M & G
        if not 交:
            continue
        關 = '相同' if M == G else '子集' if M < G else '超集' if M > G else '交集'
        out.append((len(交), 關, k, len(G)))
    out.sort(key=lambda x: (-x[0], x[3]))
    return [f'{關}〔{k}〕共 {n}／本 {len(M)}／彼 {g}' for n, 關, k, g in out[:3]]

def 計畫(path, 前綴):
    原 = open(path, encoding='utf-8-sig').read()
    if 'from 集合名 import 集 as _集' in 原:
        raise SystemExit(f'{os.path.basename(path)} 已經換過（有 from 集合名 import …），不重複換')
    樹 = ast.parse(原)
    行們 = 原.splitlines(keepends=True)
    父 = {}
    for 節 in ast.walk(樹):
        for 子 in ast.iter_child_nodes(節):
            父[子] = 節
    文件 = set()
    for 節 in ast.walk(樹):
        if isinstance(節, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and 節.body and isinstance(節.body[0], ast.Expr) and isinstance(節.body[0].value, ast.Constant):
            文件.add(節.body[0].value)
    集們 = {}
    名用 = collections.Counter()
    換們, 人工 = ([], [])

    def 取名(節, 成員):
        if 成員 in 集們:
            return 集們[成員]
        上, 變, 函 = (父.get(節), None, None)
        while 上 is not None:
            if 變 is None and isinstance(上, ast.Assign) and isinstance(上.targets[0], ast.Name):
                變 = 上.targets[0].id
            if isinstance(上, (ast.FunctionDef, ast.AsyncFunctionDef)):
                函 = 上.name
                break
            上 = 父.get(上)
        基 = (變 or '').lstrip('_')
        if len(基) < 2 or 變 in 短名 or 基 in 短名:
            基 = (函 or '頂層').lstrip('_') + '_字'
        名用[基] += 1
        名 = f'{前綴}·{基}' + (f'_{名用[基]}' if 名用[基] > 1 else '')
        集們[成員] = 名
        return 名
    for 節 in ast.walk(樹):
        if not (isinstance(節, ast.Constant) and isinstance(節.value, str)) or 節 in 文件 or isinstance(父.get(節), ast.JoinedStr):
            continue
        v = 節.value
        片 = []
        m整 = 整串.match(v)
        if m整:
            成員 = tuple(m整.group(1).split('|'))
            片.append((0, len(v), f'_集("{取名(節, 成員)}")'))
        else:
            for m in 字組.finditer(v):
                成員 = tuple(m.group(2).split('|'))
                片.append((m.start(2), m.end(2), f'_集("{取名(節, 成員)}")'))
            i = v.find(單名)
            while i >= 0:
                片.append((i + 1, i + len(單名) - 1, '_名式()'))
                i = v.find(單名, i + 1)
            for m in 疑組.finditer(v):
                if not any((a <= m.start(1) < b for a, b, _ in 片)) and len(m.group(1).split('|')) >= 3 and re.search('[a-z]{3,}', m.group(1)):
                    人工.append((節.lineno, m.group(0)[:70]))
        if not 片:
            continue
        片.sort()
        段, 前 = ([], 0)
        for a, b, code in 片:
            if v[前:a]:
                段.append(_字面(v[前:a]))
            段.append(code)
            前 = b
        if v[前:]:
            段.append(_字面(v[前:]))
        換們.append((節, '(' + ' + '.join(段) + ')'))
    return (原, 行們, 樹, 集們, 換們, 人工)

def 寫(path, 前綴, 原, 行們, 樹, 集們, 換們):
    行們 = list(行們)
    for 節, 新 in sorted(換們, key=lambda x: (x[0].lineno, x[0].col_offset), reverse=True):
        a行, b行 = (節.lineno, 節.end_lineno)
        a = _字元位(行們, a行, 節.col_offset)
        b = _字元位(行們, b行, 節.end_col_offset)
        if a行 == b行:
            s = 行們[a行 - 1]
            行們[a行 - 1] = s[:a] + 新 + s[b:]
        else:
            頭, 尾 = (行們[a行 - 1][:a], 行們[b行 - 1][b:])
            行們[a行 - 1:b行] = [頭 + 新 + 尾]
    末 = max((n.end_lineno for n in 樹.body if isinstance(n, (ast.Import, ast.ImportFrom))))
    行們.insert(末, 'from 集合名 import 集 as _集, 式 as _名式      # 字換集合（ 寫死字表／單名主詞換成集合；工具\\字換集合.py 產生）\n')
    新文 = ''.join(行們)
    ast.parse(新文)
    換行 = '\r\n' if b'\r\n' in open(path, 'rb').read(4096) else '\n'
    open(path, 'w', encoding='utf-8', newline=換行).write(新文)
    群 = _概念表群()
    全 = set().union(*群.values()) if 群 else set()
    資料 = os.path.join(MOD, '英文階梯', '概念表_分', f'字換集合_{前綴}.jsonl')
    with open(資料, 'w', encoding='utf-8', newline='\n') as f:
        for 成員, 名 in sorted(集們.items(), key=lambda kv: kv[1]):
            關 = 關係候選(成員, 群, 全)
            for i, w in enumerate(成員):
                d = {'詞': w, '概念': 名, '序': i, '來源': f'{os.path.relpath(path, MOD)}（字換集合 12-13）'}
                if i == 0:
                    d['關係候選'] = 關
                f.write(json.dumps(d, ensure_ascii=False) + '\n')
    return 資料

def main(a):
    if not a or a[0].startswith('--'):
        print(__doc__)
        return
    path = os.path.abspath(a[0])
    前綴 = a[a.index('--前綴') + 1] if '--前綴' in a else os.path.splitext(os.path.basename(path))[0]
    原, 行們, 樹, 集們, 換們, 人工 = 計畫(path, 前綴)
    群 = _概念表群()
    全 = set().union(*群.values()) if 群 else set()
    n名 = sum((c.count('_名式()') for _, c in 換們))
    n集 = sum((c.count('_集(') for _, c in 換們))
    print(f'{os.path.basename(path)}：換 {len(換們)} 個字串常數｜字表 {n集} 處 → {len(集們)} 個集合｜單名主詞 {n名} 處｜需人工 {len(人工)} 處')
    for 成員, 名 in sorted(集們.items(), key=lambda kv: kv[1]):
        print(f"  {名}（{len(成員)}）：{'|'.join(成員[:8])}{('…' if len(成員) > 8 else '')}")
        for r in 關係候選(成員, 群, 全):
            print(f'      關係候選 {r}')
    for 行, s in 人工:
        print(f'  需人工 第{行}行：{s}')
    if '--寫' in a:
        print('已寫：', 寫(path, 前綴, 原, 行們, 樹, 集們, 換們))
if __name__ == '__main__':
    main(sys.argv[1:])
