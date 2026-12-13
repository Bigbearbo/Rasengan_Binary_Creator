# -*- coding: utf-8 -*-
import ast
import io
import json
import os
import re
import subprocess
import sys
import tokenize
from collections import Counter, defaultdict
from pathlib import Path
庫 = Path('__internal__/Agent共用')
語法模組 = 庫 / '專案' / '手搓算術' / '語法模組'
無窗 = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
大檔行數 = 5000
整檔改寫段數 = 300
_樣板名RE = re.compile('^_?(?:[一二三四五六七八九十百]+[^\\W\\d_]*|問[^\\W\\d_]+|樣板_?\\w*|[A-Z]\\d+\\w*)$')
_開關呼叫RE = re.compile('\\b\\w*開\\(\\s*[\\"\']([^\\"\']+)[\\"\']')
_外呼RE = re.compile('\\b(_?[^\\W\\d]\\w*)\\.([^\\W\\d]\\w*)\\(')
_單號RE = re.compile('#(\\d{3})\\b')
_守衛RE = re.compile('^(?:if|elif)\\s+(?:not\\s+)?\\w*開\\([^()]*\\)\\s*:\\s*$')
_平凡RE = re.compile('^(?:else:|try:|finally:|pass|return(?:\\s+(?:None|True|False|\\w+))?|(?:el)?if\\s+(?:not\\s+)?\\w+\\s*:|break|continue)\\s*$')
_標準庫 = set(getattr(sys, 'stdlib_module_names', ())) | {'re', 'os', 'sys', 'json', 'math'}

def _git(*參, 允許失敗=False):
    r = subprocess.run(['git', '-C', str(庫), *參], capture_output=True, creationflags=無窗)
    if r.returncode and (not 允許失敗):
        raise RuntimeError(f"git {' '.join(參)} 失敗：{r.stderr.decode('utf-8', 'replace')[:300]}")
    return r.stdout.decode('utf-8', 'replace') if r.returncode == 0 else None

def _檔內容(版, 路):
    return _git('show', f'{版}:{路}', 允許失敗=True)

def _函式表(文):
    try:
        樹 = ast.parse(文)
    except SyntaxError:
        表, 行們 = ([], 文.splitlines())
        for i, ln in enumerate(行們, 1):
            m = re.match('(\\s*)(?:async\\s+)?def\\s+(\\w+)', ln)
            if m:
                縮 = len(m.group(1))
                j = i
                while j < len(行們) and (not 行們[j].strip() or len(行們[j]) - len(行們[j].lstrip()) > 縮):
                    j += 1
                表.append((i, j, m.group(2)))
        return (表, set())
    表, 文件行 = ([], set())

    def 走(節, 前綴):
        for c in ast.iter_child_nodes(節):
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                名 = 前綴 + c.name
                起 = min([c.lineno] + [d.lineno for d in getattr(c, 'decorator_list', [])])
                if not isinstance(c, ast.ClassDef):
                    表.append((起, c.end_lineno, 名))
                走(c, 名 + '.')
            else:
                走(c, 前綴)
            if isinstance(c, ast.Expr) and isinstance(getattr(c, 'value', None), ast.Constant) and isinstance(c.value.value, str):
                文件行.update(range(c.lineno, c.end_lineno + 1))
    走(樹, '')
    return (表, 文件行)

def _所屬(表, 行):
    最 = None
    for 起, 迄, 名 in 表:
        if 起 <= 行 <= 迄 and (最 is None or 起 >= 最[0]):
            最 = (起, 名)
    return 最[1] if 最 else '<模組層>'

def _去註解(ln):
    try:
        字串, 註, 碼 = ([], [], [])
        for t in tokenize.generate_tokens(io.StringIO(ln.strip() + '\n').readline):
            if t.type == tokenize.COMMENT:
                註.append(t.string)
            elif t.type == tokenize.STRING:
                字串.append(t.string)
        if 註:
            i = ln.rfind(註[0])
            return (ln[:i].rstrip(), ' '.join(註), 字串)
        return (ln.rstrip(), '', 字串)
    except (tokenize.TokenError, IndentationError, SyntaxError):
        i = ln.find('  #')
        程式 = ln[:i] if i >= 0 else ln
        註 = ln[i:] if i >= 0 else ''
        if 程式.strip().startswith('#'):
            return ('', 程式.strip(), [])
        return (程式.rstrip(), 註, re.findall('[rbfuRBFU]*(?:\\"(?:[^\\"\\\\]|\\\\.)*\\"|\'(?:[^\'\\\\]|\\\\.)*\')', 程式))

def _diff段(舊文, 新文):
    import difflib
    a, b = ((舊文 or '').splitlines(), 新文.splitlines())
    段們 = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag in ('replace', 'insert', 'delete'):
            段們.append((list(range(j1 + 1, j2 + 1)), i2 - i1))
    return 段們

def _git段(版, 路):
    d = _git('diff', '-U0', '--no-color', '--ignore-cr-at-eol', f'{版}^', 版, '--', 路, 允許失敗=True) or ''
    段們 = []
    for m in re.finditer('^@@ -\\d+(?:,(\\d+))? \\+(\\d+)(?:,(\\d+))? @@', d, re.M):
        刪 = int(m.group(1)) if m.group(1) is not None else 1
        起, 數 = (int(m.group(2)), int(m.group(3)) if m.group(3) is not None else 1)
        段們.append((list(range(起, 起 + 數)), 刪))
    return 段們

def _分析檔(路, 舊文, 新文, 段們):
    表, 文件行 = _函式表(新文)
    新行 = 新文.splitlines()
    模別名 = {m.group(2) or m.group(1).split('.')[-1] for m in re.finditer('^\\s*import\\s+([\\w.]+)(?:\\s+as\\s+(\\w+))?', 新文, re.M) if m.group(1).split('.')[0] not in _標準庫}
    舊字 = set(re.findall('[^\\W\\d]\\w*', 舊文 or ''))
    舊串 = set(re.findall('[rbfuRBFU]*(?:\\"(?:[^\\"\\\\\\n]|\\\\.)*\\"|\'(?:[^\'\\\\\\n]|\\\\.)*\')', 舊文 or ''))
    出 = []
    for 行號們, 刪 in 段們:
        依函式 = defaultdict(list)
        for n in 行號們:
            if 0 < n <= len(新行) and n not in 文件行:
                依函式[_所屬(表, n)].append(新行[n - 1])
        for 函, 行們 in 依函式.items():
            特徵, 概念, 外呼, 碼行, 加if, 字面 = (set(), set(), set(), [], False, set())
            for ln in 行們:
                程式, 註, 字串們 = _去註解(ln)
                概念 |= {'#' + x for x in _單號RE.findall(註 + ' ' + 程式)}
                s = 程式.strip()
                if not s:
                    continue
                開關們 = set(_開關呼叫RE.findall(s))
                概念 |= {'開關:' + x for x in 開關們}
                for 串 in 字串們:
                    內 = re.sub('^[rbfuRBFU]*[\\"\']|[\\"\']$', '', 串)
                    if 內 in 開關們 or len(內) < 2 or 串 in 舊串:
                        continue
                    字面.add(串)
                    特徵.add('串:' + (內 if len(內) <= 40 else 內[:37] + '…'))
                for a, b in _外呼RE.findall(s):
                    if a in 模別名:
                        外呼.add(f'{a}.{b}')
                for 名 in set(re.findall('[^\\W\\d]\\w*', re.sub('[rbfuRBFU]*(?:\\"(?:[^\\"\\\\]|\\\\.)*\\"|\'(?:[^\'\\\\]|\\\\.)*\')', ' ', s))):
                    if 名 not in 舊字 and len(名) >= 2 and (not 名.isascii()):
                        特徵.add('名:' + 名)
                if re.match('(?:el)?if\\b', s) and (not _守衛RE.match(s)):
                    加if = True
                if _守衛RE.match(s) or _平凡RE.match(s) or s.startswith('def ') or (_外呼RE.search(s) and any((f'{a}.{b}' in 外呼 for a, b in _外呼RE.findall(s)))):
                    continue
                碼行.append(s)
            if not any((_去註解(l)[0].strip() for l in 行們)):
                continue
            類 = '邏輯' if 字面 or len(碼行) >= 4 else '呼叫' if 外呼 or any(('(' in _去註解(l)[0] for l in 行們)) else '其他'
            出.append({'檔': 路, '函式': 函, '類': 類, '特徵': sorted(特徵), '概念': sorted(概念), '外呼': sorted(外呼), '加if': 加if, '行數': len(行們), '刪': 刪, '碼行': 碼行[:3]})
    return 出

def _判(段們, 新檔們, 主檔們):
    主段 = [d for d in 段們 if d['檔'] in 主檔們]
    邏 = [d for d in 主段 if d['類'] == '邏輯' and d['函式'] != '<模組層>']
    理由, 級 = ([], '乾淨')
    特函 = defaultdict(set)
    for d in 邏:
        for f in d['特徵']:
            if f.startswith('名:') and len(f) <= 4:
                continue
            特函[f].add(d['函式'])
    多 = sorted(((f, fs) for f, fs in 特函.items() if len(fs) >= 3), key=lambda x: -len(x[1]))
    if 多:
        級 = '散補'
        f, fs = 多[0]
        理由.append(f"同一特徵 {f} 出現在 {len(fs)} 個函式（{'、'.join(sorted(fs)[:6])}）" + (f'；另 {len(多) - 1} 個特徵也散' if len(多) > 1 else ''))
    概函 = defaultdict(set)
    for d in 邏:
        for c in d['概念']:
            概函[c].add(d['函式'])
    for c, fs in sorted(概函.items(), key=lambda x: -len(x[1])):
        if len(fs) >= 3:
            級 = '散補'
            理由.append(f"概念（單號／開關）{c} 的邏輯接在 {len(fs)} 個函式（{'、'.join(sorted(fs)[:6])}）")
            break
    樣 = sorted({d['函式'] for d in 邏 if d['加if'] and _樣板名RE.match(d['函式'].split('.')[-1])})
    if len(樣) >= 3:
        級 = '散補'
        理由.append(f"{len(樣)} 個樣板型函式各自加分支（{'、'.join(樣[:6])}）")
    邏函 = sorted({d['函式'] for d in 邏})
    if 級 == '乾淨' and len(邏函) >= 2:
        級 = '注意'
        理由.append(f"主程式 {len(邏函)} 個函式加了邏輯（{'、'.join(邏函[:6])}）")
    呼函 = defaultdict(set)
    for d in 主段:
        for c in d['外呼']:
            呼函[c].add(d['函式'])
    散呼 = sorted(((c, fs) for c, fs in 呼函.items() if len(fs) >= 3), key=lambda x: -len(x[1]))
    if 散呼 and 級 == '乾淨':
        級 = '注意'
    for c, fs in 散呼[:2]:
        理由.append(f'同一呼叫 {c} 接在 {len(fs)} 個函式（考慮收成一個階段掛點）')
    呼段 = [d for d in 主段 if d['類'] == '呼叫' and d['函式'] != '<模組層>']
    if 級 == '乾淨':
        if 呼段:
            理由.append(f"主程式每處一行呼叫 {len(呼段)} 處（{len({d['函式'] for d in 呼段})} 個函式）")
        if 新檔們:
            理由.append('概念在獨立檔：' + '、'.join((Path(p).name for p in 新檔們[:5])))
        if not 主段:
            理由.append('主程式沒改')
    建議 = ''
    if 級 == '散補':
        名 = [c for c in sorted(概函, key=lambda k: -len(概函[k]))][:1]
        建議 = f"；建議收成獨立積木檔（{(名[0] if 名 else '新概念')}），主程式每處留一行呼叫"
    return (級, '；'.join(理由) + 建議)

def _主檔(路, 新文):
    return 路.endswith('.py') and 新文.count('\n') >= 大檔行數

def 檢查(版):
    名們 = _git('show', '--no-renames', '--name-status', '--format=', 版).splitlines()
    標題 = (_git('log', '-1', '--format=%s', 版) or '').strip()
    段們, 新檔們, 主檔們, 略過 = ([], [], set(), [])
    for ln in 名們:
        p = ln.split('\t')
        if len(p) < 2 or not p[-1].endswith('.py'):
            continue
        狀, 路 = (p[0], p[-1])
        if 狀.startswith('D'):
            continue
        新文 = _檔內容(版, 路) or ''
        舊文 = _檔內容(f'{版}^', 路) if not 狀.startswith('A') else ''
        if 狀.startswith('A'):
            新檔們.append(路)
            continue
        g段 = _git段(版, 路)
        if len(g段) > 整檔改寫段數:
            略過.append(Path(路).name)
            continue
        if _主檔(路, 新文):
            主檔們.add(路)
        段們 += _分析檔(路, 舊文, 新文, g段)
    級, 理由 = _判(段們, 新檔們, 主檔們)
    if 略過:
        理由 = (理由 + '；' if 理由 else '') + f'整檔改寫略過（>{整檔改寫段數} 段，多半是換行／格式）：' + '、'.join(略過)
    return {'版': _git('rev-parse', '--short=9', 版).strip(), '標題': 標題, '判定': 級, '理由': 理由, '段們': 段們}

def 檢查檔對(舊路, 新路, 名=None):
    舊文 = Path(舊路).read_text(encoding='utf-8')
    新文 = Path(新路).read_text(encoding='utf-8')
    路 = 名 or Path(新路).name
    段們 = _分析檔(路, 舊文, 新文, _diff段(舊文, 新文))
    級, 理由 = _判(段們, [], {路} if _主檔(路, 新文) else set())
    return {'版': f'{Path(舊路).name}→{Path(新路).name}', '標題': '', '判定': 級, '理由': 理由, '段們': 段們}

def _一行(r):
    return f"{r['判定']}  {r['版']}  {r['理由'] or '-'}  ｜{r['標題'][:50]}"

def 最近(天=1):
    版們 = (_git('log', f'--since={天}.days', '--format=%H', '--', '*.py') or '').split()
    return [檢查(v) for v in 版們]

def 每日(天=1):
    結果 = 最近(天)
    壞 = [r for r in 結果 if r['判定'] != '乾淨']
    if not 壞:
        return ('', 結果)
    行 = [f"〔散補檢查 #474〕最近 {天} 天 {len(結果)} 個提交，散補 {sum((r['判定'] == '散補' for r in 壞))}、注意 {sum((r['判定'] == '注意' for r in 壞))}（只通報）："]
    行 += ['  ' + _一行(r) for r in 壞[:10]]
    return ('\n'.join(行), 結果)

def 盤點(檔='英文讀解.py'):
    p = Path(檔) if Path(檔).is_absolute() else 語法模組 / 檔
    文 = p.read_text(encoding='utf-8')
    樹 = ast.parse(文)
    表, _ = _函式表(文)
    函名 = {n.name for n in ast.walk(樹) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    別名 = {}
    for n in 樹.body:
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name.split('.')[0] not in _標準庫:
                    別名[a.asname or a.name] = a.name
    註冊 = defaultdict(set)
    for n in 樹.body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
            元 = [x.id for x in ast.walk(n.value) if isinstance(x, ast.Name) and x.id in 函名]
            if len(元) >= 2:
                註冊[n.targets[0].id] |= set(元)
    掛點 = []
    for n in ast.walk(樹):
        if isinstance(n, ast.For) and isinstance(n.iter, ast.Name) and (n.iter.id in 註冊) and isinstance(n.target, ast.Name):
            掛點.append((n.iter.id, _所屬(表, n.lineno), n.lineno, len(註冊[n.iter.id])))
    呼 = defaultdict(lambda: defaultdict(set))
    for n in ast.walk(樹):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and (n.func.value.id in 別名):
            呼[n.func.value.id][n.func.attr].add(_所屬(表, n.lineno))
    概 = defaultdict(set)
    開 = defaultdict(set)
    for i, ln in enumerate(文.splitlines(), 1):
        if '#' in ln:
            for x in _單號RE.findall(ln):
                概['#' + x].add(_所屬(表, i))
        for x in _開關呼叫RE.findall(ln):
            開[x].add(_所屬(表, i))
    行 = [f'盤點 {p.name}（{文.count(chr(10))} 行）', f'階段掛點 {len(掛點)} 個（for f in 註冊表）：']
    行 += [f'  {名}  在 {函}:{ln}  登記 {k} 個' for 名, 函, ln, k in 掛點]
    總呼 = sorted(((a, sum((len(v) for v in d.values())), len(set().union(*d.values())), len(d)) for a, d in 呼.items()), key=lambda x: -x[1])
    行.append(f'外部模組個別呼叫：{len(總呼)} 個模組、{sum((x[1] for x in 總呼))} 處（前 12）：')
    行 += [f'  {a}（{別名[a]}）：{n} 處、{f} 個函式、{k} 個不同函式名' for a, n, f, k in 總呼[:12]]
    散呼 = sorted(((f'{a}.{b}', len(fs)) for a, d in 呼.items() for b, fs in d.items() if len(fs) >= 3), key=lambda x: -x[1])
    行.append(f'同一外部函式接在 ≥3 函式：{len(散呼)} 個' + ('（' + '、'.join((f'{c}×{k}' for c, k in 散呼[:8])) + '）' if 散呼 else ''))
    概多 = sorted(((c, len(fs)) for c, fs in 概.items() if len(fs) >= 3), key=lambda x: -x[1])
    行.append(f'概念（#單號註解）接 ≥3 函式：{len(概多)} 個（前 10）：' + '、'.join((f'{c}×{k}' for c, k in 概多[:10])))
    開多 = sorted(((c, len(fs)) for c, fs in 開.items() if len(fs) >= 3), key=lambda x: -x[1])
    行.append(f'開關接 ≥3 函式：{len(開多)} 個（前 10）：' + '、'.join((f'{c}×{k}' for c, k in 開多[:10])))
    return '\n'.join(行)

def 執行期(題數=30, 題檔=None, 門=3):
    題檔 = Path(題檔) if 題檔 else 語法模組 / '造表線' / '量測' / 'GPT開發題.jsonl'
    if any((k in str(題檔) for k in ('保留', 'test', '驗收半', '盲測', '隨機驗收', '封存'))):
        raise SystemExit('不碰 保留／test／驗收半／盲測／隨機驗收／封存')
    題們 = []
    with open(題檔, encoding='utf-8') as f:
        for ln in f:
            if ln.strip():
                d = json.loads(ln)
                題們.append(d.get('題目') or d.get('題') or d.get('question'))
            if len(題們) >= 題數:
                break
    sys.path.insert(0, str(語法模組))
    os.chdir(語法模組)
    import 英文讀解 as E
    根 = str(語法模組).lower()
    每題次 = defaultdict(list)
    連環 = Counter()
    堆 = []
    計 = Counter()

    def prof(frame, ev, arg):
        if ev not in ('call', 'return'):
            return
        co = frame.f_code
        fn = co.co_filename.lower()
        if not fn.startswith(根) or '\\工具\\' in fn or co.co_name.startswith('<'):
            return
        鍵 = (Path(co.co_filename).name, co.co_name)
        if ev == 'call':
            if 鍵 in 堆 and 堆[-1] != 鍵:
                i = len(堆) - 1 - 堆[::-1].index(鍵)
                鏈 = 堆[i:] + [鍵]
                連環[' → '.join((f'{a[:-3]}.{b}' for a, b in 鏈[:5])) + (' …' if len(鏈) > 5 else '')] += 1
            堆.append(鍵)
            計[鍵] += 1
        elif 堆:
            堆.pop()
    主名 = '英文讀解.py'
    for q in 題們:
        計.clear()
        堆.clear()
        sys.setprofile(prof)
        try:
            E.解(q)
        except Exception:
            pass
        finally:
            sys.setprofile(None)
        for k, v in 計.items():
            每題次[k].append(v)
    n = len(題們)
    列 = []
    for (檔, 函), vs in 每題次.items():
        if 檔 == 主名:
            continue
        mx = max(vs)
        if mx >= 門:
            列.append((檔, 函, len(vs), sum(vs) / len(vs), mx))
    列.sort(key=lambda x: -x[4])
    行 = [f'執行期 {n} 題（{題檔.name}）：積木檔片段每題觸發 ≥{門} 次的 {len(列)} 個（前 15；題數／平均／最多）：']
    行 += [f'  {檔[:-3]}.{函}  {k}/{n} 題  平均 {a:.1f}  最多 {m}' for 檔, 函, k, a, m in 列[:15]]
    跨 = {k: v for k, v in 連環.items()}
    行.append(f'連環叫（A→…→A，不含直接自遞迴）{len(跨)} 種（前 10）：')
    行 += [f'  {k}  ×{v}' for k, v in sorted(跨.items(), key=lambda x: -x[1])[:10]]
    return '\n'.join(行)

def main(argv):
    global 大檔行數
    詳 = '--詳' in argv
    旗 = {a.split('=', 1)[0]: a.split('=', 1)[1] if '=' in a else '' for a in argv if a.startswith('--')}
    if '--大檔' in 旗:
        大檔行數 = int(旗['--大檔'])
    位 = [a for a in argv if not a.startswith('--')]
    if not 位:
        print(__doc__)
        return 0
    if 位[0] == '盤點':
        print(盤點(位[1] if len(位) > 1 else '英文讀解.py'))
        return 0
    if 位[0] == '執行期':
        print(執行期(int(旗.get('--題') or 30), 旗.get('--檔') or None))
        return 0
    if 位[0] == '最近':
        rs = 最近(int(旗.get('--天') or 1))
    elif 位[0] == '檔對':
        rs = [檢查檔對(位[1], 位[2], 旗.get('--名') or None)]
    elif '..' in 位[0]:
        a, b = 位[0].split('..', 1)
        rs = [檢查(v) for v in reversed((_git('rev-list', f'{a}..{b}', '--', '*.py') or '').split())]
    else:
        rs = [檢查(v) for v in 位]
    for r in rs:
        print(_一行(r))
        if 詳:
            for d in r['段們']:
                if d['類'] != '其他':
                    print(f"    [{d['類']}] {Path(d['檔']).name}:{d['函式']}  行{d['行數']}  概念{d['概念']}  外呼{d['外呼']}  特徵{d['特徵'][:4]}")
    return 0
if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    sys.exit(main(sys.argv[1:]))
