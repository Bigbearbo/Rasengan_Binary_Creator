# -*- coding: utf-8 -*-
import ast
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
HERE = Path(__file__).resolve().parent
模組根 = HERE.parent
共用 = 模組根.parents[2]
白板 = 共用 / '白板'
登記檔 = 白板 / '規則補驗登記.json'
NOWIN = getattr(subprocess, 'CREATE_NO_WINDOW', 0)

def git(*a):
    r = subprocess.run(['git', '-C', str(共用), *a], capture_output=True, encoding='utf-8', errors='replace', creationflags=NOWIN)
    return r.stdout

def 讀白名單():
    sys.path.insert(0, str(模組根))
    try:
        from 引擎服務開關 import 讀開關註解
        return 讀開關註解()
    finally:
        sys.path.pop(0)

def 載原始碼():
    檔 = {}
    for p in sorted(模組根.rglob('*.py')):
        if any((x in p.parts for x in ('__pycache__', '封存'))):
            continue
        try:
            檔[p] = p.read_text(encoding='utf-8')
        except Exception:
            pass
    return 檔
_值 = {'1': '開', '0': '關', '': '關', 'true': '開', 'false': '關'}
_行索引 = {}

def 行索引(檔):
    if not _行索引:
        for p, s in 檔.items():
            _行索引[p] = [x for x in s.splitlines() if 'environ' in x or '.get(' in x]
    return _行索引
_預設行 = {}

def 預設行索引(檔):
    if not _預設行:
        for p, s in 檔.items():
            _預設行[p] = [x for x in s.splitlines() if '預設' in x or '=0 關' in x]
    return _預設行

def 預設(名, 註, 檔):
    q = re.escape(名)
    令 = f'"{名}"'
    候 = [(p, 行) for p, 行們 in 行索引(檔).items() for 行 in 行們 if 令 in 行 or f"'{名}'" in 行]
    Q = '["\']'
    型 = [re.compile('environ\\.get\\(\\s*' + Q + q + Q + '\\s*,\\s*' + Q + '([^"\']*)' + Q + '\\s*\\)'), re.compile('(?:團隊參數|參數)\\.get\\(\\s*' + Q + q + Q + '\\s*,\\s*([^)\\s,]+)\\s*\\)')]
    for p, 行 in 候:
        for pat in 型:
            m = pat.search(行)
            if m:
                v = m.group(1).strip('"\'').lower()
                if v in _值:
                    return (_值[v], f'程式 {p.name}')
    無預設 = re.compile('environ\\.get\\(\\s*' + Q + q + Q + '\\s*\\)')
    for p, 行 in 候:
        if re.search('environ\\.get\\(\\s*' + Q + q + Q, 行):
            if re.search('!=\\s*' + Q + '0' + Q + '|not in \\(' + Q + '0', 行):
                return ('開', f'程式 {p.name}')
            if re.search('==\\s*' + Q + '1' + Q + '|in \\(' + Q + '1', 行) or 無預設.search(行):
                return ('關', f'程式 {p.name}')
    if re.search('預設\\s*(?:開|1|=1)', 註) and (not re.search('預設關|預設\\s*0', 註)):
        return ('開', '註解')
    if re.search('預設\\s*(?:關|0)|=1\\s*才開', 註):
        return ('關', '註解')
    if 名.startswith('--不要'):
        return ('開', '旗標（不帶＝照常）')
    for p, 行們 in 預設行索引(檔).items():
        for 行 in 行們:
            if 名 in 行:
                if re.search('預設\\s*(?:關|0)|=1\\s*才開|預設\\s*off', 行) and (not re.search('預設\\s*(?:開|1)', 行)):
                    return ('關', f'註解 {p.name}')
                if re.search('預設\\s*(?:開|1)|=0\\s*關', 行):
                    return ('開', f'註解 {p.name}')
    return ('?', '未知')

def 回復(名, 預):
    if 名.startswith('--不要'):
        return f'不帶 {名}（此旗標本身就是關掉某功能；要還原＝去掉它）'
    if 名.startswith('--'):
        return f'不帶 {名}'
    if 預 == '關':
        return f'不設（預設已關）；開著要回復＝{名}=0'
    return f'{名}=0'
_段們 = {}

def 最內函式(名, 檔):
    令 = f'"{名}"'
    out = []
    for p, s in 檔.items():
        if 令 not in s:
            continue
        if p not in _段們:
            try:
                _段們[p] = [(n.lineno, n.end_lineno, n.name) for n in ast.walk(ast.parse(s)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
            except SyntaxError:
                _段們[p] = []
        段 = _段們[p]
        for i, 行 in enumerate(s.splitlines(), 1):
            if 令 in 行:
                含 = [x for x in 段 if x[0] <= i <= x[1]]
                if 含:
                    f = min(含, key=lambda x: x[1] - x[0])[2]
                    if f not in out:
                        out.append(f)
    return out[:12]

def 身分(主旨):
    m = re.match('([^：:（(]{2,24})[：:（(]', 主旨)
    return m.group(1) if m else ''

def 交件數字(內文):
    出 = []
    for k in ('新錯', '救'):
        for m in re.finditer(k + '\\s*[=:：]?\\s*(\\d+)', 內文):
            出.append(f'{k} {m.group(1)}')
            break
    return '、'.join(出)

def 白名單史():
    根 = '專案/手搓算術/語法模組/'
    舊 = 根 + '引擎服務.py'
    新 = 根 + '宣告/引擎服務開關/'
    文 = git('-c', 'core.quotepath=false', 'log', '-p', '-U0', '--no-renames', '--format=@@C|%h|%aI|%s', '--', 舊, 新)
    舊集, 新集, 史 = (set(), set(), defaultdict(list))
    目前, 檔 = (None, '')

    def 記錄():
        for 名 in 舊集 | 新集 - 已搬:
            史[名].append(目前)
        舊集.clear()
        新集.clear()
    已搬 = set()
    for 行 in 文.splitlines():
        if 行.startswith('@@C|'):
            記錄()
            已搬.clear()
            目前, 檔 = (tuple(行.split('|', 3)[1:]), '')
        elif 行.startswith('+++ b/'):
            檔 = 行[len('+++ b/'):]
        elif 行.startswith('+++'):
            檔 = ''
        elif 檔 == 舊 and 行.startswith('-') and (not 行.startswith('---')):
            已搬.update(re.findall('"([^"\\s]+)"', 行))
        elif 檔 == 舊 and 行.startswith('+'):
            舊集.update(re.findall('"([^"\\s]+)"', 行))
        elif 檔.startswith(新) and 行.startswith('+'):
            m = re.match('^\\+\\s*"([^"\\s]+)"\\s*:', 行)
            if m:
                新集.add(m[1])
    記錄()
    return 史

def 最近提及(名):
    x = git('log', '-1', '-F', '--grep=' + 名, '--format=%h|%aI|%s').strip()
    return x.split('|', 2) if x else None

def 一條(名, 註, 檔, 登記, 史):
    列 = 史.get(名, [])
    首 = list(列[-1]) if 列 else None
    近 = 最近提及(名) or (list(列[0]) if 列 else None)
    內文 = git('log', '-1', '--format=%B', 首[0]) if 首 else ''
    預, 依 = 預設(名, 註, 檔)
    補 = 登記.get(名)
    return {'ID': 名, '首次加入': f'{首[1][:16]} {首[0]}' if 首 else '', '加入者': 身分(首[2]) if 首 else '', '最近改動': f'{近[1][:16]} {近[0]}' if 近 else '', '預設': 預, '預設依據': 依, '回復': 回復(名, 預), '來源commit': 首[0] if 首 else '', '主旨': 首[2][:80] if 首 else '', '交件數字': 交件數字(內文), '補驗狀態': '已補驗 ' + 補.get('日期', '') + (' ' + 補['備註'] if 補.get('備註') else '') if 補 else '未補驗', '函式': 最內函式(名, 檔), '說明': 註[:120]}

def 自學GPT節():
    檔 = 模組根 / '英文階梯' / '訂正候選.jsonl'
    try:
        列 = [json.loads(l) for l in 檔.read_text(encoding='utf-8').splitlines() if l.strip()]
    except (OSError, ValueError):
        return []
    列 = [d for d in 列 if d.get('標記') == '自學規則（GPT 訂正）']
    if not 列:
        return []
    out = ['', f'## 自學規則（GPT 訂正）共 {len(列)} 條（GPT出題監看 吃訂正 → 自學服務 /learn；回復＝環境變數 訂正候選關=<id>）', '', '| id | 層 | 左 | 右 | 狀態 | 日期 | 舊題檢測 | 來源題 |', '|---|---|---|---|---|---|---|---|']
    for d in 列:
        檢 = d.get('舊題檢測') or {}
        out.append('| ' + ' | '.join((str(x).replace('|', '/') for x in (d.get('id'), d.get('層'), d.get('左'), d.get('右英') or d.get('右'), d.get('狀態'), d.get('日期'), f"{檢.get('題數')} 題 救 {檢.get('救')} 壞 {檢.get('壞')}", (d.get('來源題') or '')[:60]))) + ' |')
    return out

def main():
    a = sys.argv[1:]
    登記 = json.loads(登記檔.read_text(encoding='utf-8')) if 登記檔.exists() else {}
    if a and a[0] == '--補驗':
        登記[a[1]] = {'日期': date.today().strftime('%m-%d'), '備註': a[2] if len(a) > 2 else ''}
        登記檔.write_text(json.dumps(登記, ensure_ascii=False, indent=1), encoding='utf-8')
        print('已登記補驗', a[1])
    白 = 讀白名單()
    檔 = 載原始碼()
    史 = 白名單史()
    列 = [一條(n, 註, 檔, 登記, 史) for n, 註 in 白.items()]
    列.sort(key=lambda r: r['首次加入'], reverse=True)
    (白板 / '規則變更帳.json').write_text(json.dumps({'產生': date.today().isoformat(), '規則': 列}, ensure_ascii=False, indent=1), encoding='utf-8')
    md = ['# 規則變更帳（自動產生；別手改，改 工具\\規則變更帳.py 或用 --補驗 登記）', '', f'共 {len(列)} 條，來源 服務開關宣告＋Git 變更紀錄。回復＝把那個開關設成表上寫的值，不用改程式。補驗登記在 白板\\規則補驗登記.json。', '', '| ID | 首次加入 | 加入者 | 最近改動 | 預設 | 回復 | 來源commit | 交件數字 | 補驗狀態 |', '|---|---|---|---|---|---|---|---|---|']
    for r in 列:
        md.append('| ' + ' | '.join((str(r[k]).replace('|', '/') for k in ('ID', '首次加入', '加入者', '最近改動', '預設', '回復', '來源commit', '交件數字', '補驗狀態'))) + ' |')
    md += 自學GPT節()
    (白板 / '規則變更帳.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
    未 = sum((1 for r in 列 if r['補驗狀態'] == '未補驗'))
    print(f"規則變更帳：{len(列)} 條（未補驗 {未}；預設未知 {sum((1 for r in 列 if r['預設'] == '?'))}）")
if __name__ == '__main__':
    main()
