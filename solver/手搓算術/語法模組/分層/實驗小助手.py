# -*- coding: utf-8 -*-
import collections, json, os, re, sys, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent
sys.path[:0] = [str(G), str(G / '資訊句')]
try:
    sys.path.insert(0, str(G.parent.parent / '團隊系統'))
    import 無窗
except Exception:
    pass
if __name__ == '__main__' and sys.argv[1:2] == ['規則對拍']:
    from 規則驗收 import main as 規則對拍
    raise SystemExit(規則對拍(sys.argv[2:]))
from 分層 import 快驗 as Q
待修檔 = HERE / '逐題解待修.md'
紀錄檔 = HERE / '實驗小助手紀錄.jsonl'
分段回條檔 = HERE / '實驗小助手_分段回條.jsonl'
_雜湊 = re.compile('^\\s*([0-9a-f]{7,12})\\b')
預檢檔 = HERE / '實驗小助手_鎖版預檢.jsonl'

def _鎖前(版, 段, 入口, 命令=None, 固定磁碟=()):
    import ast, hashlib, os
    sha = Q.git('rev-parse', '--verify', f'{版}^{{commit}}').strip()
    根 = Path(Q.根)
    候選根 = (入口.parent, G, G / '資訊句', G / '英文階梯', HERE, 團隊)

    def 路(p):
        return p.relative_to(根).as_posix()
    封存 = set(Q.git('ls-tree', '-r', '--name-only', sha, '--', 路(G), 路(團隊)).splitlines())
    磁碟 = set(固定磁碟)
    問題, 來源 = ([], {})
    try:
        原碼 = Q.版檔(f'{sha}:{路(入口)}') if 路(入口) in 封存 else None
        if 原碼 is None or (命令 and (not any((isinstance(n, ast.FunctionDef) and n.name == 命令 for n in ast.parse(原碼).body)))):
            磁碟.add(入口)
        for p in sorted({入口, *磁碟}):
            字 = p.read_text(encoding='utf-8-sig') if p in 磁碟 else 原碼
            來源[路(p)] = {'位置': '磁碟' if p in 磁碟 else 'Git', '內容SHA256_LF': hashlib.sha256(字.encode('utf-8')).hexdigest()}
            if p not in 磁碟:
                continue
            for n in ast.walk(ast.parse(字, filename=str(p))):
                if isinstance(n, ast.Import):
                    名們, 底 = ([a.name for a in n.names], 候選根)
                elif isinstance(n, ast.ImportFrom):
                    名們 = ([n.module] if n.module else []) + [f'{n.module}.{a.name}' if n.module else a.name for a in n.names if a.name != '*']
                    底 = (p.parents[n.level - 1],) if 0 < n.level <= len(p.parents) else 候選根
                else:
                    continue
                for 名 in 名們:
                    if 名.split('.')[0] in sys.stdlib_module_names:
                        continue
                    for d in 底:
                        模組 = d.joinpath(*名.split('.'))
                        本機 = next((x for x in (模組.with_suffix('.py'), 模組 / '__init__.py') if x.is_relative_to(根) and (路(x) in 封存 or x.is_file())), None)
                        if 本機 is None:
                            continue
                        if 路(本機) not in 封存 and 本機 not in 磁碟:
                            問題.append(f'{路(p)}:{n.lineno} import {名} 缺 {路(本機)}')
                        break
    except (OSError, SyntaxError, UnicodeError) as e:
        問題.append(f'{type(e).__name__}: {e}')
    報 = {'時間': time.strftime('%Y-%m-%d %H:%M:%S'), '段': 段, '版': sha, '來源': 來源, '問題': sorted(set(問題)), '通過': not 問題}
    with 預檢檔.open('a', encoding='utf-8') as f:
        f.write(json.dumps(報, ensure_ascii=False) + '\n')
    if 問題:
        print('    鎖版預檢擋下 ' + 段 + ' ' + sha[:8] + '：' + '；'.join(報['問題']), flush=True)
    return (報, os.pathsep.join(map(str, sorted(磁碟))))

def _欄(行):
    s = 行.strip()
    if not s.startswith('|'):
        return None
    return [c.strip() for c in s.strip('|').split('|')]
_第一格雜湊 = re.compile('commit\\s*([0-9a-f]{7,12})\\b')
_記號 = re.compile('git log[「『\\"]([^」』\\"]+)[」』\\"]')
_記號快取 = {}

def _取commit(格):
    m = _雜湊.match(格) or _第一格雜湊.search(格)
    if m:
        return m.group(1)[:8]
    m = _記號.search(格)
    if not m:
        return None
    k = m.group(1)
    if k not in _記號快取:
        r = Q.git('log', '-n1', '--format=%h', f'--grep=^{re.escape(k)}', '--', Q.相G + '/*.py', ok=True).strip()
        _記號快取[k] = r[:8] or None
    return _記號快取[k]

def 待批行():
    行們 = 待修檔.read_text(encoding='utf-8').splitlines()
    out, 在 = ([], False)
    for i, l in enumerate(行們):
        if l.startswith('## '):
            在 = l.startswith('## 待批')
            continue
        if not 在 or l.startswith('###'):
            if l.startswith('###'):
                在 = False
            continue
        c = _欄(l)
        if not c or len(c) < 7 or c[0] in ('commit',) or (set(c[0]) <= set('-')):
            continue
        提 = _取commit(c[0])
        if not 提:
            continue
        結 = c[-1]
        out.append({'行號': i, 'commit': 提, '開關': c[1], '階': c[2], '吃吐': c[3], '兄弟': c[4], '線長': c[5], '結果': 結, '已批': bool(re.search('批\\d+[a-z]?\\s*(過|退回)|方言通過|批次通過', 結))})
    return out
正確格式 = '待批行第一格要寫成其中一種：①開頭就是雜湊「bbaf2dfe（…）」；②「（X 第N任；commit bbaf2dfe；…）」；③「（X 第N任；commit 見 git log「提交訊息開頭關鍵字」）」（關鍵字要是已提交、有改 .py 那個 commit 的訊息開頭）。整行至少 7 格（commit｜開關｜階｜吃吐｜兄弟｜線長｜結果）。'

def 查待批新行(舊文字=None, *, 新文字=None, 新行=None):
    if 新行 is None and 舊文字 is None:
        舊文字 = Q.git('show', 'HEAD:' + 待修檔.resolve().relative_to(Q.根.resolve()).as_posix(), ok=True)
    舊集 = set((舊文字 or '').splitlines())
    壞, 在 = ([], False)
    文 = 待修檔.read_text(encoding='utf-8') if 新文字 is None else 新文字
    for i, l in enumerate(文.splitlines(), 1):
        if l.startswith('## '):
            在 = l.startswith('## 待批')
            continue
        if l.startswith('###'):
            在 = False
        if not 在 or (l in 舊集 if 新行 is None else i not in 新行):
            continue
        c = _欄(l)
        if not c or c[0] in ('commit',) or set(c[0]) <= set('-'):
            continue
        if len(c) < 7:
            壞.append((i, f'只有 {len(c)} 格（要 ≥7；結果欄裡不要再用「|」）', l[:60]))
        elif not _取commit(c[0]):
            壞.append((i, '第一格讀不出 commit 雜湊（守候會當成沒登記）', l[:60]))
    return 壞

def 條件不明(r):
    吃吐, 階 = (r['吃吐'], r['階'])
    if '→' not in 吃吐 or re.search('待補|不明', 吃吐) or 吃吐.strip() in ('?', '？', '—', '-'):
        return '吃吐沒寫齊'
    if not 階 or 階 in ('—', '-') or 階.startswith('估') or re.search('[?？]', 階):
        return '階沒標'
    return None

def 鏈(舊, 新):
    out = []
    文 = Q.git('log', '--reverse', '--name-only', '--format=%x01%H%x02%ct%x02%s', f'{舊}..{新}', '--', Q.相G)
    for 塊 in 文.split('\x01')[1:]:
        頭, _, 檔們 = 塊.partition('\n')
        c, ct, 訊息 = (頭.split('\x02') + ['', ''])[:3]
        改 = [x.strip() for x in 檔們.splitlines() if x.strip().endswith('.py')]
        if 改:
            out.append({'commit': c[:8], '改': 改, '訊息': 訊息.strip()[:70], '時': int(ct) if ct.strip().isdigit() else 0})
    return out

def 分段(鏈們, 登記, 段上限=6):
    段們 = []
    for x in 鏈們:
        r = 登記.get(x['commit'])
        if r is None:
            種, 說 = ('未登記', x['訊息'])
        else:
            不明 = 條件不明(r)
            種, 說 = ('條件不明', 不明) if 不明 else ('清楚', r['線長'])
        if 段們 and 種 != '條件不明' and (段們[-1]['種'] == 種) and (len(段們[-1]['commits']) < 段上限):
            段們[-1]['commits'].append(x['commit'])
            段們[-1]['說'].append(說)
        else:
            段們.append({'種': 種, 'commits': [x['commit']], '說': [說]})
    return 段們
_不影響副檔 = ('.md', '.log', '.txt')

def _去說明樹(src):
    import ast
    t = ast.parse(src)
    for n in ast.walk(t):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body:
            b = n.body[0]
            if isinstance(b, ast.Expr) and isinstance(getattr(b, 'value', None), ast.Constant) and isinstance(b.value.value, str):
                n.body = n.body[1:] or [ast.Pass()]
    return ast.dump(t, include_attributes=False)

def 等價提交(c):
    名們 = Q.git('diff-tree', '--no-commit-id', '--name-only', '-r', c, ok=True).splitlines()
    py = [n for n in 名們 if n.endswith('.py')]
    if not py or any((not n.endswith(('.py', *_不影響副檔)) for n in 名們)):
        return None
    for n in py:
        try:
            舊, 新 = (Q.版檔(f'{c}^:{n}'), Q.版檔(f'{c}:{n}'))
            if _去說明樹(舊) != _去說明樹(新):
                return None
        except (SystemExit, SyntaxError, ValueError):
            return None
    return f'{len(py)} 個 .py 語法樹不變（只改註解／排版／說明）'

def _判在(c, 題們, 夾, 旗=(), *, 讀檔=None):
    argv = Q.路們['方言'] + list(旗) + [f'--標籤=小助手{c}']
    p, o = Q.開臂(f'二分{c}', c, None, sorted(題們), argv, 夾)
    R = Q.讀臂(p, o)[0]
    if 讀檔 is not None:
        實讀 = Q._讀檔記.get(str(o))
        if not isinstance(實讀, dict) or any((k in 讀檔 and 讀檔[k] != v for k, v in 實讀.items())):
            raise ValueError('逐版量測的讀檔資料不一致')
        讀檔.update(實讀)
    return {k: (R.get(k) or {}).get('判') for k in 題們}

def 二分(題們, 頭, 段, 夾, 判在=None, 舊帳界=None):
    out, 記 = ({}, {})
    判在 = 判在 or _判在

    def 判(i, qs):
        k = (i, tuple(sorted(qs)))
        if k not in 記:
            try:
                記[k] = 判在(段[i], qs, 夾)
            except SystemExit as e:
                print(f'  二分：{段[i]} 跑不起來（{str(e).strip().splitlines()[-1][:100]}）', flush=True)
                記[k] = None
        return 記[k]

    def 找(qs, lo, hi):
        if not qs:
            return
        if hi - lo == 1:
            for q in qs:
                out[q] = 段[hi]
            return
        mid = (lo + hi) // 2
        R = 判(mid, qs)
        if R is None:
            if mid + 1 < hi:
                R2 = 判(mid + 1, qs)
                if R2 is not None:
                    錯 = [q for q in qs if R2[q] == '錯']
                    找(錯, lo, mid + 1)
                    找([q for q in qs if q not in 錯], mid + 1, hi)
                    return
            for q in qs:
                out[q] = 段[hi] + '（區間 ' + (段[lo] if lo >= 0 else 頭) + '…' + 段[hi] + '，中間跑不起來）'
            return
        錯 = [q for q in qs if R[q] == '錯']
        找(錯, lo, mid)
        找([q for q in qs if q not in 錯], mid, hi)
    找(list(題們), -1, len(段) - 1)
    結 = {}
    改 = {c: set(Q.git('diff-tree', '--no-commit-id', '--name-only', '-r', c, '--', Q.相G).split()) for c in 段}
    待拆 = collections.defaultdict(list)
    for q, c in out.items():
        if '（' in c:
            結[q] = (c, None)
            二分.說[q] = '中間提交跑不起來，二分只縮到區間（拆不開：缺一臂結果）'
            continue
        前 = 段[:段.index(c)]
        撞 = [p for p in 前 if 改[p] & 改[c]]
        if not 撞:
            結[q] = (c, True)
        elif 舊帳界 and _祖先(c, 舊帳界):
            結[q] = (c, True)
            二分.說[q] = f'舊帳：{c} 在本批起點 {Q.短(舊帳界)} 之前（之前的批已量到、已判退），本批提交不是元凶'
        else:
            待拆[c, tuple(撞)].append(q)
    for (c, 撞), qs in 待拆.items():
        for q, (元, 單, 說) in 拆元凶(c, list(撞), 頭, qs, 夾, 判在).items():
            結[q] = (元, 單)
            二分.說[q] = 說
            if 單 is False and 說.startswith('互撞：'):
                結[q + '（互撞另一塊）'] = (說.split('＋')[0][3:], False)
                二分.說[q + '（互撞另一塊）'] = 說
    return 結
二分.說 = {}

def _合成(基, 加=None, 減=None):
    import os, subprocess
    if 加:
        參 = ['merge-tree', '--write-tree', f'--merge-base={加}^', 基, 加]
    else:
        參 = ['merge-tree', '--write-tree', f'--merge-base={減}', 基, f'{減}^']
    r = subprocess.run(['git', '-c', 'core.quotepath=false', *參], cwd=Q.根, capture_output=True)
    樹 = r.stdout.decode('utf-8', 'replace').split('\n')[0].strip()
    if r.returncode or not re.fullmatch('[0-9a-f]{40}', 樹):
        return None
    env = dict(os.environ, GIT_AUTHOR_NAME='實驗小助手', GIT_AUTHOR_EMAIL='helper@local', GIT_COMMITTER_NAME='實驗小助手', GIT_COMMITTER_EMAIL='helper@local')
    r = subprocess.run(['git', 'commit-tree', 樹, '-p', Q.git('rev-parse', 基).strip(), '-m', f"小助手拆元凶 {('＋' + 加[:8] if 加 else '－' + 減[:8])} 於 {基[:8]}"], cwd=Q.根, capture_output=True, env=env)
    sha = r.stdout.decode().strip()
    if r.returncode or not re.fullmatch('[0-9a-f]{40}', sha):
        return None
    _加共用版(sha)
    return sha

def _加共用版(sha):
    import os
    夾 = os.environ.get('鎖版資料快照')
    if not 夾:
        return
    p = Path(夾) / '清單.json'
    try:
        清 = json.loads(p.read_text(encoding='utf-8'))
        if 清.get('共用版') and sha not in 清['共用版']:
            清['共用版'] = sorted({*清['共用版'], sha})
            p.write_text(json.dumps(清, ensure_ascii=False, indent=1), encoding='utf-8')
    except (OSError, ValueError):
        pass

def 拆元凶(c, 撞, 頭, 題們, 夾, 判在, 最多=None, *, 嚴格=False, 配對=None):
    最多 = 最多 or int(_團參('小助手拆元凶上限', 4))
    out, 剩 = ({}, list(題們))

    def 試(sha, qs):
        try:
            R = 判在(sha, qs, 夾)
        except SystemExit:
            return None
        if 嚴格 and any((R.get(q) not in ('好', '錯') for q in qs)):
            return None
        return {q: R.get(q) == '錯' for q in qs}
    單 = _合成(頭, 加=c)
    單果 = 試(單, 剩) if 單 else None
    if 單果:
        for q in [q for q in 剩 if 單果[q]]:
            out[q] = (c, True, f'單疊：只把 {c} 疊在 {Q.短(頭)} 上就錯（前面同檔 {len(撞)} 塊不需要）→ 自己的錯')
        剩 = [q for q in 剩 if not 單果[q]]
    拿掉衝突 = []
    for p in list(reversed(撞))[:最多]:
        if not 剩:
            break
        少 = _合成(c, 減=p)
        果 = 試(少, 剩) if 少 else None
        if 果 is None:
            拿掉衝突.append(p)
            continue
        for q in [q for q in 剩 if not 果[q] and (not 嚴格 or 單果 is not None)]:
            if 配對 is not None:
                配對[q] = p
            out[q] = (c, False, f'互撞：{p}＋{c} 一起才錯（{c} 上拿掉 {p} 就好' + ('；單疊不錯' if 單果 else '；單疊有合併衝突') + '）→ 兩塊都退')
        剩 = [q for q in 剩 if q not in out]
    全試 = not 拿掉衝突 and len(撞) <= 最多
    for q in 剩:
        if 單果 is None and 全試 and (not 嚴格):
            out[q] = (c, True, f"單疊{('有合併衝突' if 單 is None else '跑不起來')}；在 {c} 上逐一拿掉同檔前塊 {len(撞)} 塊都還錯 → 自己的錯")
            continue
        因 = []
        if 單果 is not None:
            因.append(f'只疊 {c} 不錯（要和更早的改動一起）')
        else:
            因.append('單疊' + ('有合併衝突' if 單 is None else '跑不起來'))
        if 拿掉衝突:
            因.append('拿掉 ' + '、'.join(拿掉衝突) + ' 有合併衝突或跑不起來、量不到')
        if len(撞) > 最多:
            因.append(f'同檔前塊 {len(撞)} 塊只試最近 {最多} 塊（團隊參數 小助手拆元凶上限）')
        if 全試:
            因.append('逐一拿掉每塊同檔前塊都還錯（需三塊以上一起，或依賴不同檔的前塊）')
        out[q] = (c, None, '拆不開：' + '；'.join(因))
    return out
_退步類 = {'對→錯', '拒→錯', '對→拒'}
_有效判 = {'對', '錯', '拒', '差', '近'}

def _退步(舊, 新):
    if 新 not in _有效判:
        return None
    return '錯' if f'{舊}→{新}' in _退步類 else '好'

def _改動位置(c):
    if str(團隊) not in sys.path:
        sys.path.insert(0, str(團隊))
    from 互撞經驗 import 改函式
    out = {}
    for rel in Q.git('diff', '--name-only', c + '^', c, '--', Q.相G).splitlines():
        if not rel.endswith('.py'):
            continue
        try:
            a = Q.版檔(f'{c}^:{rel}', ok=True)
            b = Q.版檔(f'{c}:{rel}', ok=True)
            out[rel] = 改函式(a, b)
        except (SyntaxError, UnicodeError):
            out[rel] = set()
    return out

def _同函式(a, b):
    return [{'檔': rel, '函式': fn} for rel in sorted(a.keys() & b.keys()) for fn in sorted(a[rel] & b[rel])]

def 逐版(頭, 段, 退步題, 夾, 判在, 改動=None, 改動摘要=None):
    if not 退步題:
        return ({}, {}, [], {})
    題們 = sorted(退步題)
    舊, 尾判 = ({}, {})
    for q, t in 退步題.items():
        舊[q], 尾判[q] = t.split('→')

    def 試(c):
        try:
            return 判在(c, 題們, 夾)
        except SystemExit:
            return {}
    開 = 試(頭)
    歷 = [(c, 試(c)) for c in 段]
    結, 說, 經驗, 軌跡 = ({}, {}, [], {})
    改動 = 改動 or _改動位置
    改動摘要 = 改動摘要 or (lambda c: Q.git('log', '-1', '--format=%an｜%s', c).strip())
    位置 = {}
    待拆 = collections.defaultdict(list)
    for q in 題們:
        列 = [(c, r.get(q)) for c, r in 歷]
        軌跡[q] = [[頭, 開.get(q)], *[list(x) for x in 列]]
        if 開.get(q) != 舊[q] or 列[-1][1] != 尾判[q]:
            結[q] = (段[-1], None)
            說[q] = '段頭或段尾的只題判分與原比較不一致'
            continue
        i = next((i for i, (_, 判) in enumerate(列) if _退步(舊[q], 判) == '錯'))
        c = 段[i]
        if any((_退步(舊[q], 判) is None for _, 判 in 列[:i])):
            結[q] = (c, None)
            說[q] = '首個已見退步之前缺少判分，無法定位第一個提交'
            continue
        if not i:
            結[q] = (c, True)
            說[q] = f'逐版：{c} 是段內首個退步提交'
            continue
        for p in 段[:i + 1]:
            if p not in 位置:
                位置[p] = 改動(p)
        前 = 段[:i]
        同檔 = [p for p in 前 if 位置[p].keys() & 位置[c].keys()]
        同函 = [p for p in 同檔 if _同函式(位置[p], 位置[c])]
        候 = tuple([p for p in 前 if p not in 同檔] + [p for p in 同檔 if p not in 同函] + 同函)
        待拆[c, 候, tuple(同函)].append(q)

    def 對拍(c, qs, 夾):
        r = 判在(c, qs, 夾)
        return {q: _退步(舊[q], r.get(q)) for q in qs}
    for (c, 候, 同函), qs in 待拆.items():
        配對 = {}
        for q, (元, 單, 訊) in 拆元凶(c, 候, 頭, qs, 夾, 對拍, 嚴格=True, 配對=配對).items():
            結[q] = (元, 單)
            前函 = f'，最近的同函式前提交 {同函[-1]}' if 同函 else ''
            說[q] = f'逐版首退 {c}{前函}；{訊}'
            if 單 is False:
                p = 配對[q]
                k = q + '（互撞另一塊）'
                結[k], 說[k] = ((p, False), 說[q])
                經驗.append({'題': q, '提交': [p, c], '改動': [改動摘要(p), 改動摘要(c)], '位置': _同函式(位置[p], 位置[c]) or [{'檔': rel, '函式': None} for rel in sorted(位置[p].keys() & 位置[c].keys())], '同函式前版': 同函[-1] if 同函 else None, '證據': 訊, '處置': '兩提交退回，由原線合併後重驗', '合併法': None})
    return (結, 說, 經驗, 軌跡)

def _逐版提交(頭, 尾):
    段 = Q.git('rev-list', '--first-parent', '--reverse', f'{頭}..{尾}').splitlines()
    if not 段 or Q.短(段[0] + '^') != 頭:
        raise ValueError('段頭不在段尾的第一父鏈')
    return [c[:8] for c in 段]

def _方言逐版(頭, 尾, 退步題, 夾):
    from 取題 import 篩
    開發, 數 = 篩(退步題)
    可跑 = {q: 退步題[q] for q in 開發}
    if not 可跑:
        return ({}, {}, [], {}, 數)
    try:
        段 = _逐版提交(頭, 尾)
        讀檔 = {}
        結, 說, 經驗, 軌跡 = 逐版(頭, 段, 可跑, 夾, lambda c, qs, 夾: _判在(c, qs, 夾, 讀檔=讀檔))
        if Q.讀檔指紋(讀檔) is None:
            raise ValueError('逐版量測的資料已變動')
    except (ValueError, OSError, SystemExit) as e:
        結 = {q: (尾, None) for q in 可跑}
        說 = {q: f'逐版未完成：{type(e).__name__} {str(e)[:120]}' for q in 可跑}
        經驗, 軌跡 = ([], {})
    return (結, 說, 經驗, 軌跡, 數)

def _團參(名, 預設):
    try:
        if str(團隊) not in sys.path:
            sys.path.insert(0, str(團隊))
        import 團隊參數 as P
        return P.get(名, 預設)
    except Exception:
        return 預設

def 單題重驗(c, 題們, 夾, 整批判):
    out = {}
    for q in 題們:
        try:
            j = _判在(c, [q], 夾)[q]
        except SystemExit:
            out[q] = (None, False)
            continue
        out[q] = (j, j is not None and j != 整批判.get(q))
    return out

def 外洩(題, 版='HEAD', 夾=None, 候=None, 印出=True):
    夾 = Path(夾 or tempfile.mkdtemp(prefix='外洩_'))
    候 = [k for k in 候 or list(Q.開發題()) if k != 題]
    步 = []
    倒 = [False]

    def 判(qs):
        argv = Q.路們['方言'] + [f'--標籤=外洩{len(步)}']
        p, o = Q.開臂(f'外洩{len(步)}', 版, None, sorted(set(qs) | {題}), argv, 夾, 倒序=倒[0])
        R = Q.讀臂(p, o)[0]
        r = R.get(題) or {}
        步.append({'題數': len(qs), '頭': qs[0] if qs else None, '尾': qs[-1] if qs else None, '判': r.get('判'), '答': r.get('值'), **({'倒序': True} if 倒[0] else {})})
        if 印出:
            print(f"  外洩 {題}：跟 {len(qs)} 題一起{('（倒序）' if 倒[0] else '')} → {r.get('判')}（{r.get('值')}）", flush=True)
        return r.get('判')
    單 = 判([])
    整 = 判(候)
    if 整 == 單:
        try:
            sys.path.insert(0, str(Path(Q.根) / '專案' / '團隊系統'))
            import 團隊參數 as _參
            開倒 = str(_參.get('外洩倒序', 1)) != '0'
        except Exception:
            開倒 = True
        if 開倒:
            倒[0] = True
            整 = 判(候)
        if 整 == 單:
            return {'題': 題, '元凶': None, '整批判': 整, '單題判': 單, '趟': len(步), '步': 步, '說': '整批（正序、倒序）和單題一樣，重現不了' if 開倒 else '整批和單題一樣，重現不了'}
    while len(候) > 1:
        半 = 候[:len(候) // 2]
        候 = 半 if 判(半) != 單 else 候[len(候) // 2:]
    元 = 候[0]
    確 = 判([元])
    序 = '（倒序）' if 倒[0] else ''
    return {'題': 題, '元凶': 元 if 確 != 單 else None, '整批判': 整, '單題判': 單, '趟': len(步), '步': 步, '倒序': 倒[0], '說': f'只跟 {元} 一起跑{序}就 {確}' if 確 != 單 else f'對半砍到 {元}{序}，但單跟它跑沒重現（可能要兩題以上一起）'}

def _祖先(a, b):
    import subprocess
    return subprocess.run(['git', 'merge-base', '--is-ancestor', a, b], cwd=Q.根, capture_output=True, timeout=60).returncode == 0

def _上限批號():
    s = 待修檔.read_text(encoding='utf-8')
    ns = [int(n) for n in re.findall('^\\|\\s*批(\\d+)', s, re.M)] + [int(n) for n in re.findall('批(\\d+)[a-z]?\\s*(?:過|退回)', s)]
    try:
        for l in 紀錄檔.read_text(encoding='utf-8').splitlines():
            m = re.match('\\{"批": (\\d+)', l)
            if m:
                ns.append(int(m.group(1)))
    except OSError:
        pass
    if 分段回條檔.exists():
        with 分段回條檔.open(encoding='utf-8') as f:
            for line in f:
                if (m := re.match('\\{"批": (\\d+), "輪":', line)):
                    ns.append(int(m[1]))
    return max(ns) if ns else 0

def 確保覆蓋(版):
    try:
        from 分層 import 細選 as XS
        XS.確保覆蓋(版)
    except (Exception, SystemExit) as e:
        print(f'覆蓋快取重建失敗（照既有細選及檔案層級驗收）：{type(e).__name__}: {str(e)[:200]}', flush=True)

def _固定對拍(列, 新):
    from 規則批後 import 固定待批
    return 固定待批(列, 新, HERE / '規則對拍待批', _祖先)

def _固定對拍結果(固定, 新, 批):
    from 規則批後 import 批後
    return 批後(固定, None, {}, 新, f'{批}.固定', HERE / '規則對拍待批', 退回卡夾, 祖先=_祖先)

def _方言快驗(頭, 尾, 上限=1500):
    return Q.跑(舊=頭, 新=尾, 旗=[], 上限=上限, 路名=('方言',), 用快取=True, 細選=True, 收退步題=True)

def _方言全段一致(報):
    方言 = 報['路']['方言']
    題數 = 報['跑題數']
    return 報['通過'] and (not 報['影響太大']) and (題數 > 0) and 方言['主欄同名'] and (not 方言['變動']) and (not 方言['退步題']) and (not (方言.get('細選抽檢') or {}).get('有變')) and (sum(方言['舊'].values()) == sum(方言['新'].values()) == 題數)

def _存分段回條(批, 輪, 起版, 迄版, 段):
    row = {'批': 批, '輪': 輪, '起版': 起版, '迄版': 迄版, '時間': time.strftime('%Y-%m-%d %H:%M'), '階段': '方言', '段': 段}
    with 分段回條檔.open('a', encoding='utf-8') as f:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')
        f.flush()
        os.fsync(f.fileno())

def 跑(舊, 新='HEAD', 段上限=6, 寫帳=True, 查外洩=True):
    t0 = time.time()
    舊c, 新c = (Q.短(舊), Q.短(新))
    列 = 待批行()
    固定 = {} if '--不要引擎段' in sys.argv else _固定對拍(列, 新c)
    登記 = {r['commit']: r for r in 列}
    鏈們 = 鏈(舊c, 新c)
    在鏈 = {x['commit'] for x in 鏈們}
    for r in 列:
        if r['commit'] not in 在鏈:
            for c in 在鏈:
                if c.startswith(r['commit']) or r['commit'].startswith(c):
                    登記[c] = r
    段們 = 分段(鏈們, 登記, 段上限)
    漏, 早 = ([], 0)
    for r in 列:
        if r['已批'] or r['commit'] in 在鏈 or any((c.startswith(r['commit']) for c in 在鏈)):
            continue
        if _祖先(r['commit'], 舊c):
            早 += 1
        else:
            漏.append(r)
    if 早:
        print(f'  待批表上 {早} 行沒標批、但在 {舊c} 之前（更早的批已涵蓋）', flush=True)
    批 = _上限批號() + 1
    print(f'批{批}：{舊c} → {新c}，鏈上 {len(鏈們)} 個改 .py 的 commit，分 {len(段們)} 段', flush=True)
    for i, s in enumerate(段們):
        print(f"  段{i + 1}（{s['種']}）：{'、'.join(s['commits'])}", flush=True)
    if 漏:
        print(f"  待批表上沒標批、也不在這段鏈上：{'、'.join((r['commit'] for r in 漏))}（可能在 {舊c} 之前已被涵蓋，或還沒提交）", flush=True)
    if not 鏈們:
        if not 固定:
            print('鏈上沒有改到 .py 的 commit，沒事做')
            return None
        總 = {'批': 批, '舊': 舊c, '新': 新c, '時間': time.strftime('%Y-%m-%d %H:%M'), '段': [], '秒': 0, '漏': [], '引擎': {'固定規則對拍': _固定對拍結果(固定, 新c, 批)}}
        總.update(方言狀態='方言不適用', 英文狀態='英文不適用')
        with open(紀錄檔, 'a', encoding='utf-8') as f:
            f.write(json.dumps(總, ensure_ascii=False) + '\n')
        if 寫帳:
            if (阻擋 := _預檢擋(總)):
                寫等人(總, 阻擋)
            else:
                寫(總, 登記)
        return 總
    分段秒 = {}
    t1 = time.time()
    if '--不建覆蓋' not in sys.argv:
        確保覆蓋(舊c)
    分段秒['覆蓋'] = round(time.time() - t1, 1)
    夾 = Path(tempfile.mkdtemp(prefix='小助手_'))
    起版, 迄版 = (Q.git('rev-parse', f'{c}^{{commit}}').strip() for c in (舊c, 新c))
    輪 = os.environ.get('實驗小助手批輪') or 夾.name
    頭 = 舊c
    連退 = 0
    報段 = []
    整段報 = None
    方言段們 = 段們
    if len(段們) > 1 and '--英文逐段' not in sys.argv:
        探 = _方言快驗(舊c, 新c, len(Q.開發題()))
        分段秒['方言整段'] = 探['秒']
        if _方言全段一致(探):
            整段報 = 探
            方言段們 = [{'種': '整段', 'commits': [c for s in 段們 for c in s['commits']]}]
            print(f'  方言整段一致，{len(段們)} 段合併計帳', flush=True)
        else:
            print(f'  方言整段有變或證據不完整，依原 {len(段們)} 段定位', flush=True)
    二分.說.clear()
    for i, s in enumerate(方言段們):
        尾 = 新c if 整段報 is not None else s['commits'][-1]
        等 = None if 整段報 is not None or '--不要等價自動' in sys.argv else [等價提交(c) for c in s['commits']]
        if 等 and all(等):
            報段.append({'段': i + 1, '種': s['種'], '頭': 頭, '尾': 尾, 'commits': s['commits'], '秒': 0, '題數': 0, '對→拒重驗': {}, '舊': {}, '新': {}, '變動': {}, '例': {}, '新錯數': 0, '元凶': {}, '通過': True, '等價': '；'.join(等)})
            _存分段回條(批, 輪, 起版, 迄版, 報段[-1])
            print(f'  段{i + 1} {頭}→{尾}：等價（自動）{等[0]}，不量方言段', flush=True)
            頭 = 尾
            continue
        報 = 整段報 if 整段報 is not None else _方言快驗(頭, 尾)
        r = 報['路']['方言']
        from 取題 import 篩
        可追, 未追數 = 篩(r['退步題'])
        退步題 = {q: r['退步題'][q] for q in 可追}
        新錯數 = r['變動'].get('對→錯', 0) + r['變動'].get('拒→錯', 0)
        整判 = {q: t.split('→')[1] for q, t in 退步題.items()}
        重 = 單題重驗(尾, list(整判), 夾, 整判) if 整判 else {}
        外 = {q: v[0] for q, v in 重.items() if v[1]}
        新錯數 -= sum((1 for q in 外 if 整判[q] == '錯'))
        可重現 = {q: t for q, t in 退步題.items() if q not in 外 and 重.get(q, (None, False))[0] is not None}
        if 可重現:
            print(f'  段{i + 1} 逐版只題 {len(可重現)} 道退步開發題', flush=True)
        元凶, 逐版說, 經驗, 軌跡, 再擋 = ({}, {}, [], {}, 0)
        if 可重現:
            元凶, 逐版說, 經驗, 軌跡, 再擋 = _方言逐版(頭, 尾, 可重現, Path(tempfile.mkdtemp(prefix='小助手_逐版_', dir=夾)))
        for q in set(退步題) - 可重現.keys() - 外.keys():
            元凶[q] = (尾, None)
            逐版說[q] = '段尾單題重驗未取得判分'
        對拒 = {}
        for q in (q for q, t in 退步題.items() if t == '對→拒'):
            j = 重.get(q, (None, False))[0]
            對拒[q] = '重驗跑不起來（需人看）' if j is None else f'整批拒、單題{j}（狀態外洩嫌疑，需人看）' if q in 外 else '單題也拒（已逐版定位）' if q in 元凶 and 元凶[q][1] is not None else '單題也拒（需人看）'
        外洩報 = {}
        for q, j in 外.items():
            print(f'  段{i + 1} {q}：整批 {整判[q]}、單題 {j} → 狀態外洩嫌疑', flush=True)
            if 查外洩:
                try:
                    外洩報[q] = 外洩(q, 尾, 夾)
                    print(f"    → {外洩報[q]['說']}", flush=True)
                except SystemExit as e:
                    外洩報[q] = {'說': '外洩定位跑不起來：' + str(e).strip().splitlines()[-1][:100]}
        報段.append({'段': i + 1, '種': s['種'], '頭': 頭, '尾': 尾, 'commits': s['commits'], '秒': 報['秒'], '題數': 報['跑題數'], '對→拒重驗': 對拒, '舊': r['舊'], '新': r['新'], '變動': r['變動'], '例': r['例'], '新錯數': 新錯數, '元凶': {q: list(v) for q, v in 元凶.items()}, '通過': (報['通過'] or 新錯數 == 0) and (not 元凶) and (not 未追數 + 再擋), '元凶說': 逐版說, '逐版': 軌跡, '互撞經驗': 經驗, '未逐題數': 未追數 + 再擋, '外洩': {q: {'整批': 整判[q], '單題': j, **{k: v for k, v in 外洩報.get(q, {}).items() if k != '步'}} for q, j in 外.items()}, '細選抽檢有變': (r.get('細選抽檢') or {}).get('有變'), '快取': r.get('取自快取')})
        _存分段回條(批, 輪, 起版, 迄版, 報段[-1])
        報段[-1]['方言通過'] = 報段[-1]['通過']
        if 整段報 is None:
            分段秒['方言段'] = round(分段秒.get('方言段', 0) + 報['秒'], 1)
        if '--不要英文段' not in sys.argv and '--英文逐段' in sys.argv and _動到英文(頭, 尾):
            t1 = time.time()
            英 = 英文段(頭, 尾, 夾)
            分段秒['英文段'] = round(分段秒.get('英文段', 0) + time.time() - t1, 1)
            報段[-1]['英文'] = 英
            if isinstance(英.get('尺'), dict):
                try:
                    _存英文(批, 英['尺'])
                except OSError:
                    pass
            if 英.get('退步'):
                _英文逐版(批, 報段[-1], 英, 夾)
            print(f'  段{i + 1} 英文讀解：' + ('退步 ' + '；'.join(英['退步']) if 英.get('退步') else '通過' if '尺' in 英 else '沒量成：' + str(英.get('錯誤'))), flush=True)
        print(f"  段{i + 1} {頭}→{尾}：對 {r['舊'].get('對')}→{r['新'].get('對')}、錯 {r['舊'].get('錯')}→{r['新'].get('錯')}，變動 {r['變動'] or '無'}，{報['秒']} 秒，{('通過' if 報段[-1]['通過'] else '有新錯')}", flush=True)
        細 = 報.get('細選') or {}
        退了 = bool(細) and 細.get('函式層級題數') is None
        if 退了 and 連退 == 0 and (i < len(方言段們) - 1) and ('--不建覆蓋' not in sys.argv) and ('--要段後重建' in sys.argv) and 報段[-1]['通過']:
            print(f'  段{i + 1} 細選退回檔案層級 → 覆蓋快取重建在 {尾}（後面的段才選得準）', flush=True)
            確保覆蓋(尾)
        連退 = 連退 + 1 if 退了 else 0
        頭 = 尾
    if '--不要英文段' not in sys.argv and '--英文逐段' not in sys.argv and 報段 and _動到英文(舊c, 新c):
        t1 = time.time()
        英文尾們 = [s['commits'][-1] for s in 段們] if 整段報 is not None else [s['尾'] for s in 報段]
        整, 凶段, 英 = 英文批(舊c, 英文尾們, 夾)
        分段秒['英文段'] = round(time.time() - t1, 1)
        s = 報段[凶段 if 凶段 is not None and 整段報 is None else -1]
        英段 = s
        if 凶段 is not None and 整段報 is not None:
            英段 = {**s, '段': 凶段 + 1, '頭': 英文尾們[凶段 - 1] if 凶段 else 舊c, '尾': 英文尾們[凶段], 'commits': 段們[凶段]['commits']}
            s['英文定位'] = {k: 英段[k] for k in ('段', '頭', '尾', 'commits')}
        s['英文'] = 英
        if 凶段 is not None:
            if 整 is not 英:
                整.pop('快照兩臂', None)
            s['英文整批'] = 整
        if isinstance(整.get('尺'), dict):
            try:
                _存英文(批, 整['尺'])
            except OSError:
                pass
        if 英.get('退步'):
            _英文逐版(批, 英段, 英, 夾)
            if 英段 is not s:
                for k in ('通過', '新錯數', '元凶說', '英文逐版'):
                    if k in 英段:
                        s[k] = 英段[k]
        print(f'  英文讀解（整批 {舊c}→{新c}）：' + (f"退步在段{英段['段']}（{英段['頭']}→{英段['尾']}）" + '；'.join(英['退步']) if 英.get('退步') else '通過' if '尺' in 英 else '沒量成：' + str(英.get('錯誤'))), flush=True)
    引擎報 = None
    if '--不要引擎段' not in sys.argv and 報段 and all((s['通過'] for s in 報段)):
        t1 = time.time()
        from 規則批後 import 登記要求
        規則要求 = {c: m for c, m in 登記要求(列, 在鏈).items() if c not in 固定}
        引擎報 = 引擎段(新c, 夾, 批, 規則要求, 舊c)
        分段秒['引擎'] = round(time.time() - t1, 1)
        for k, v in (引擎報.get('元凶') or {}).items():
            c8 = v[0][:8]
            s = next((x for x in 報段 if any((c8 == y[:8] for y in x['commits']))), 報段[-1])
            s['通過'] = False
            s['新錯數'] += 1
            s['元凶'][k] = v
            if k in (引擎報.get('元凶說') or {}):
                s.setdefault('元凶說', {})[k] = 引擎報['元凶說'][k]
        print('  引擎段：' + ('沒量成：' + str(引擎報.get('錯誤')) if '錯誤' in 引擎報 else '規則對拍待審' if (引擎報.get('規則對拍') or {}).get('待審') else 引擎報.get('說') or ('退步 ' + '；'.join(引擎報['退步']) if 引擎報['退步'] else f"通過（比 {引擎報['基準']}）")), flush=True)
    if 固定:
        引擎報 = 引擎報 or {}
        引擎報['固定規則對拍'] = _固定對拍結果(固定, 新c, 批)
    總 = {'批': 批, '舊': 舊c, '新': 新c, '時間': time.strftime('%Y-%m-%d %H:%M'), '段': 報段, '秒': round(time.time() - t0, 1), '漏': [r['commit'] for r in 漏], '分段秒': 分段秒, '方言狀態': '方言通過' if all((s.get('方言通過', s['通過']) for s in 報段)) else '方言有退步'}
    print('  分段秒 ' + json.dumps(分段秒, ensure_ascii=False), flush=True)
    if 引擎報 is not None:
        總['引擎'] = 引擎報
    總['英文狀態'] = _英文狀態(總)
    with open(紀錄檔, 'a', encoding='utf-8') as f:
        f.write(json.dumps(總, ensure_ascii=False) + '\n')
    if 寫帳:
        if (阻擋 := _預檢擋(總)):
            寫等人(總, 阻擋)
        else:
            寫(總, 登記)
    印(總)
    _保留快照(批, 夾)
    for pat in ('英文_*.json', '引擎*.json'):
        for f in Path(夾).glob(pat):
            f.unlink(missing_ok=True)
    if '--不要量速度' not in sys.argv:
        try:
            print('  ' + 速度說(量速度(新c)), flush=True)
        except Exception as e:
            print('  量速度 失敗：', type(e).__name__, str(e)[:100], flush=True)
    if '--不要填開發目標' not in sys.argv and all((s['通過'] for s in 報段)):
        try:
            print('  ' + 填開發目標(總), flush=True)
        except Exception as e:
            print('  填開發目標 失敗：', type(e).__name__, str(e)[:200], flush=True)
    if '--不建覆蓋' not in sys.argv and all((s['通過'] for s in 報段)):
        確保覆蓋(新c)
    return 總
速度檔 = HERE / '實驗小助手_速度.jsonl'

def 量速度(版='HEAD'):
    import os, subprocess
    from 分層 import 量速度 as S
    sha = Q.git('rev-parse', 版).strip()[:8]
    夾 = Path(tempfile.mkdtemp(prefix='速度_'))
    鎖 = [sys.executable, '-B', '-X', 'utf8', str(團隊 / '鎖版跑.py'), f'--版={sha}']
    題們 = S.樣本()
    報 = {'版': sha, '時間': time.strftime('%Y-%m-%d %H:%M'), '樣本題數': len(題們)}
    磁碟尺 = (HERE / '量速度.py', HERE / '量_正版卡全部.py')
    預檢, 磁碟 = _鎖前(sha, '速度', 磁碟尺[0], 固定磁碟=磁碟尺)
    報['鎖版預檢'] = 預檢
    if not 預檢['通過']:
        報.update({路: {'失敗': '鎖版預檢'} for 路 in ('英文', '倉鼠', '方言')})
        with 速度檔.open('a', encoding='utf-8') as fh:
            fh.write(json.dumps(報, ensure_ascii=False) + '\n')
        return 報
    鎖[-1] = f"--版={預檢['版']}"

    def 跑子(名, 命令, env=None):
        try:
            return subprocess.run(命令, cwd=str(G), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=900, env=dict(env or os.environ, 鎖版磁碟=磁碟)).returncode
        except subprocess.TimeoutExpired:
            return -1
    for 路 in ('英文', '倉鼠'):
        f = 夾 / f'{路}.json'
        rc = 跑子(路, 鎖 + ['分層/量速度.py', 路, '--出', str(f)])
        報[路] = S.統計(list(json.loads(f.read_text(encoding='utf-8'))['毫秒'].values())) if rc == 0 and f.exists() else {'失敗': rc}
    f = 夾 / '方言.json'
    env = dict(os.environ, **{'每題耗時檔': str(f)})
    rc = 跑子('方言', 鎖 + ['分層/量_正版卡全部.py', '--方言', '--只問未知', '--只題=' + ','.join(題們)], env)
    if rc == 0 and f.exists():
        d = json.loads(f.read_text(encoding='utf-8'))
        報['方言'] = S.統計([d[k] for k in 題們 if k in d])
    else:
        報['方言'] = {'失敗': rc}
    with open(速度檔, 'a', encoding='utf-8') as fh:
        fh.write(json.dumps(報, ensure_ascii=False) + '\n')
    return 報
_英檔特徵 = ('/英文階梯/', '英文讀解', '英文拆接', '英文樣板', '/語形/', '常識/', '言語行為', '/知識庫/', '工具/訂正吸收', '/變形卡/', '/單位', '量切半', '抽題')

def _動到英文(頭, 尾):
    名們 = Q.git('diff', '--name-only', f'{頭}..{尾}', '--', Q.相G, ok=True).splitlines()
    return any((n.endswith(('.py', '.json', '.jsonl')) and any((t in n for t in _英檔特徵)) for n in 名們))

def 英文批(頭, 尾們, 夾):
    整 = 英文段(頭, 尾們[-1], 夾)
    if not 整.get('退步') or '尺' not in 整 or len(尾們) == 1:
        return (整, len(尾們) - 1 if 整.get('退步') else None, 整)
    lo, hi, 凶 = (0, len(尾們) - 1, 整)
    while lo < hi:
        mid = (lo + hi) // 2
        r = 英文段(頭, 尾們[mid], 夾)
        if r.get('退步') or '尺' not in r:
            hi, 凶 = (mid, r)
        else:
            lo = mid + 1
    print(f'    英文二分：第一個有退步的段尾＝{尾們[hi]}（段{hi + 1}）', flush=True)
    return (整, hi, 凶)
英文快取夾 = Path(tempfile.gettempdir()) / '小助手_英文快取'

def _英文快取鍵(預檢):
    import os
    import hashlib
    保留帳 = hashlib.sha256((G / '正版卡' / '題塊帳本.json').read_bytes() + (G / '英文階梯' / '切半.json').read_bytes()).hexdigest()
    來源 = hashlib.sha256(json.dumps((預檢['來源'], 保留帳), sort_keys=True).encode()).hexdigest()
    G1臂 = {'0': '關', '1': '開'}.get(os.environ.get('G1事件橋'), '預設')
    return f"英文_v5_{_內容鍵(預檢['版'])}_{來源}_{G1臂}.json"

def _內容鍵(sha):
    import hashlib
    樹 = [Q.git('rev-parse', f'{sha}:{p.relative_to(Path(Q.根)).as_posix()}', ok=True).strip() for p in (G, 團隊)]
    if not all((re.fullmatch('[0-9a-f]{40}', t) for t in 樹)):
        return sha
    return 't' + hashlib.sha256('|'.join(樹).encode()).hexdigest()[:24]

def _英文快取清(留=6):
    try:
        檔們 = sorted(英文快取夾.glob('英文_*.json'), key=lambda p: p.stat().st_mtime, reverse=True)
    except OSError:
        return
    for p in 檔們[留:]:
        p.unlink(missing_ok=True)

def 英文快照(sha, 夾, 收據=None, *, 期待鍵=None, 只用快取=False):
    import shutil
    import subprocess
    取證 = G / '英文階梯' / '英文退回卡.py'
    保留入口 = (G / '取題.py', G / '抽題.py', G / '資訊句' / '範圍守門.py')
    預檢, 磁碟 = _鎖前(sha, '英文快照', 取證, '快照', 固定磁碟=(取證, G / '引擎退回卡.py', *保留入口))
    if 收據 is not None:
        收據.append(預檢)
    if not 預檢['通過']:
        return None
    sha = 預檢['版']
    try:
        同源鍵 = _英文快取鍵(預檢)
    except OSError:
        print('    英文快照失敗：無法讀取取題保留帳本', flush=True)
        return None
    預檢['快取鍵'] = 同源鍵
    if 期待鍵 is not None and 期待鍵 != 同源鍵:
        預檢['說明'] = '補驗內容鍵已變'
        return None
    f = Path(夾) / 同源鍵
    if f.exists():
        return f
    鍵 = None if '--不用英文快取' in sys.argv else 同源鍵
    if 鍵 and (not (英文快取夾 / 鍵).exists()):
        try:
            我 = _內容鍵(sha)
            尾 = 鍵.split(我, 1)[1]
            for p in 英文快取夾.glob('英文_v4_*' + 尾):
                if _內容鍵(p.name[len('英文_v4_'):-len(尾)]) == 我:
                    鍵 = p.name
                    break
        except (SystemExit, OSError, IndexError):
            pass
    if 鍵 and (英文快取夾 / 鍵).exists():
        快 = json.loads((英文快取夾 / 鍵).read_text(encoding='utf-8'))
        if 快.get('版') != sha:
            快['來自版'], 快['版'] = (快.get('版'), sha)
            f.write_text(json.dumps(快, ensure_ascii=False), encoding='utf-8')
        else:
            shutil.copyfile(英文快取夾 / 鍵, f)
        print(f'    英文快照 {sha} 取自快取（內容鍵）', flush=True)
        return f
    if 只用快取:
        預檢['說明'] = '原基準快取不在'
        return None
    import os
    env = dict(os.environ, 鎖版磁碟=磁碟)
    逾時 = int(_團參('小助手英文快照逾時秒', 7200))
    try:
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(團隊 / '鎖版跑.py'), f'--版={sha}', '英文階梯/英文退回卡.py', '快照', '--出', str(f)], cwd=str(G), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=逾時, env=env, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    except subprocess.TimeoutExpired:
        print(f'    英文快照逾時（{逾時} 秒）', sha, flush=True)
        if 收據 is not None:
            收據.append({'版': sha, '通過': True, '說明': f'英文快照逾時 {逾時} 秒'})
        return None
    if r.returncode or not f.exists():
        print('    英文快照失敗', sha, (r.stdout + r.stderr)[-200:], flush=True)
        例 = _例外抽(r.stdout + '\n' + r.stderr)
        if 收據 is not None and 例:
            收據.append({'版': sha, '通過': True, '說明': '快照跑不起來', '例外': 例})
        return None
    if 鍵:
        try:
            英文快取夾.mkdir(exist_ok=True)
            shutil.copyfile(f, 英文快取夾 / 鍵)
            _英文快取清()
        except OSError:
            pass
    return f

def _例外抽(文):
    for 行 in reversed([x.strip() for x in (文 or '').splitlines() if x.strip()]):
        m = re.match('^((?:\\w+\\.)*\\w*(?:Error|Exception|Exit))\\s*:?\\s*(.*)$', 行)
        if m:
            return {'型': m.group(1), '首行': 行[:200]}
    return None

def _不可跑版們():
    out = {}
    if 英文補驗檔.exists():
        for 行 in 英文補驗檔.read_text(encoding='utf-8').splitlines():
            try:
                r = json.loads(行)
            except ValueError:
                continue
            if r.get('類') == '版不可跑':
                out[r['版'][:8]] = r
    return out

def _記不可跑(版, 例):
    已 = _不可跑版們()
    if 版[:8] in 已:
        return
    with 英文補驗檔.open('a', encoding='utf-8') as f:
        f.write(json.dumps({'類': '版不可跑', '版': 版, '型': 例['型'], '首行': 例['首行'], '時間': time.strftime('%Y-%m-%d %H:%M')}, ensure_ascii=False) + '\n')

def _不可跑清單(版們):
    已 = _不可跑版們()
    return [{'版': v, '型': 已.get(v, {}).get('型'), '首行': 已.get(v, {}).get('首行')} for v in sorted(版們)]

def _祖(a, b):
    return not Q.git('rev-list', '-n1', a, '--not', b, ok=True).strip()

def _新端候選(尾, 壞版):
    頭 = Q.短('HEAD')
    鏈們 = [x['commit'] for x in 鏈(Q.短(尾), 頭)]
    候 = [頭] + [鏈們[i] for i in (len(鏈們) * 3 // 4, len(鏈們) // 2) if 鏈們 and i < len(鏈們)]
    return [c for i, c in enumerate(候) if c not in 壞版 and c not in 候[:i]]

def _舊端候選(頭, 壞版):
    候 = []
    for r in reversed(_紀錄們()):
        for k in ('新', '舊'):
            c = Q.短(r[k]) if r.get(k) else None
            if c and c not in 壞版 and (c not in 候) and (c != Q.短(頭)) and _祖(c, 頭):
                候.append(c)
    return 候

def 跨窗計畫(頭, 尾, 已壞=None):
    壞 = set(已壞 if 已壞 is not None else _不可跑版們())
    舊候 = _舊端候選(頭, 壞) if Q.短(頭) in 壞 else [Q.短(頭)]
    新候 = _新端候選(尾, 壞) if Q.短(尾) in 壞 else [Q.短(尾)]
    return (舊候, 新候, sorted(壞))

def 英文段(頭, 尾, 夾, *, 補驗=None, _量=None, 試上限=4):
    量 = _量 or _英文段內
    已 = _不可跑版們()
    預壞 = [Q.短(v) for v in (頭, 尾) if Q.短(v) in 已]
    if 預壞:
        結, 壞版 = ({'錯誤': '版不可跑（帳上已記）', '退步': [], '鎖版預檢': []}, set(已))
    else:
        結 = 量(頭, 尾, 夾, 補驗=補驗)
        新壞 = [(x['版'][:8], x['例外']) for x in 結.get('鎖版預檢', []) if x.get('例外')]
        for v, 例 in 新壞:
            _記不可跑(v, 例)
        壞版 = set(已) | {v for v, _ in 新壞}
        if '錯誤' not in 結 or not 新壞:
            return 結
    舊候 = _舊端候選(頭, 壞版) if Q.短(頭) in 壞版 else [Q.短(頭)]
    新候 = _新端候選(尾, 壞版) if Q.短(尾) in 壞版 else [Q.短(尾)]
    試 = 0
    for 新c in 新候:
        for 舊c in 舊候:
            if 試 >= 試上限:
                break
            試 += 1
            新結 = 量(舊c, 新c, 夾, 補驗=None)
            for x in 新結.get('鎖版預檢', []):
                if x.get('例外'):
                    _記不可跑(x['版'], x['例外'])
                    壞版.add(x['版'][:8])
            if '錯誤' not in 新結:
                新結['跨窗'] = {'跨窗': True, '實量舊': 舊c, '實量新': 新c, '原舊': Q.短(頭), '原新': Q.短(尾), '不可跑': _不可跑清單(壞版)}
                return 新結
            if 新c in 壞版:
                break
    結['跨窗'] = {'跨窗': False, '原舊': Q.短(頭), '原新': Q.短(尾), '不可跑': _不可跑清單(壞版), '說': '外找不到可跑版本，維持未量'}
    return 結

def _英文段內(頭, 尾, 夾, *, 補驗=None):
    import hashlib, subprocess
    收據 = []
    補驗 = 補驗 or {}
    a = 英文快照(頭, 夾, 收據, 期待鍵=補驗.get('舊鍵'), 只用快取=bool(補驗))
    if a:
        舊摘要 = hashlib.sha256(a.read_bytes()).hexdigest()
        if 補驗 and 舊摘要 != 補驗['舊SHA256']:
            return {'錯誤': '原基準快取內容已變', '退步': [], '鎖版預檢': 收據}
        舊據 = 收據[0]
        b = 英文快照(尾, 夾, 收據, 期待鍵=補驗.get('新鍵'))
    else:
        b = None

    def 未量(原因):
        結 = {'錯誤': 原因, '退步': [], '鎖版預檢': 收據}
        if a and len(收據) > 1 and (新鍵 := 收據[1].get('快取鍵')):
            結['補驗'] = {'舊': 舊據['版'], '新': 收據[1]['版'], '舊鍵': 舊據['快取鍵'], '新鍵': 新鍵, '舊SHA256': 舊摘要}
        return 結
    if not a or not b:
        if any((not x['通過'] for x in 收據)):
            return 未量('鎖版預檢擋下')
        return 未量(next((x['說明'] for x in reversed(收據) if x.get('說明')), '快照跑不起來'))
    try:
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(G / '英文階梯' / '外池.py'), '比', str(a), str(b)], cwd=str(G), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
    except subprocess.TimeoutExpired:
        return 未量('英文比較逾時 300 秒')
    for 行 in r.stdout.splitlines():
        if 行.startswith('英文結果 ') and r.returncode in (0, 1):
            try:
                結 = json.loads(行[len('英文結果 '):])
            except ValueError:
                break
            if not isinstance(結, dict) or not 結.get('尺'):
                break
            if 結.get('退步'):
                結['快照兩臂'] = [str(a), str(b)]
            return {**結, '鎖版預檢': 收據}
    return 未量((r.stdout + r.stderr)[-200:] or '英文比較缺量尺')

def _寫英文退回卡(批, 段, 結):
    路徑 = 結.pop('快照兩臂', None)
    if not 路徑:
        return
    try:
        from 英文階梯.英文退回卡 import 寫卡
        舊, 新 = (json.loads(Path(p).read_text(encoding='utf-8')) for p in 路徑)
        if [舊.get('版'), 新.get('版')] != [x['版'] for x in 結['鎖版預檢']]:
            raise ValueError('英文快照版別與比較兩臂不符')
        出 = 退回卡夾 / f'批{批}.英文.段{段}.jsonl'
        報 = 寫卡(舊, 新, 出, 批, 段, 結['尺'])
        結['退回卡'] = {'檔': str(出.relative_to(G)), **報}
    except (OSError, ImportError, ValueError, KeyError, TypeError) as e:
        結['退回卡'] = {'錯誤': f'{type(e).__name__}: {e}'[:200]}

def _英文判在(c, 題們, 夾, 證據):
    import os
    import subprocess
    入口 = G / '英文階梯' / '英文退回卡.py'
    預檢, 磁碟 = _鎖前(c, '英文逐版', 入口, '只題', 固定磁碟=(入口, G / '引擎退回卡.py', G / '取題.py', G / '抽題.py', G / '資訊句' / '範圍守門.py'))
    if not 預檢['通過']:
        raise SystemExit('英文只題鎖版預檢未通過')
    版 = 預檢['版']
    in_path = Path(夾) / f'目標_{版}.json'
    out_path = Path(夾) / f'英文_{版}.json'
    in_path.write_text(json.dumps({q: 證據[q] for q in 題們}, ensure_ascii=False), encoding='utf-8')
    out_path.unlink(missing_ok=True)
    try:
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(團隊 / '鎖版跑.py'), f'--版={版}', '英文階梯/英文退回卡.py', '只題', '--目標', str(in_path), '--出', str(out_path)], cwd=G, capture_output=True, env=dict(os.environ, 鎖版磁碟=磁碟), timeout=300)
    except subprocess.TimeoutExpired as e:
        raise SystemExit('英文只題逾時') from e
    if r.returncode or not out_path.exists():
        raise SystemExit('英文只題未取得結果')
    d = json.loads(out_path.read_text(encoding='utf-8'))
    if d.get('版') != 版 or not isinstance(d.get('判'), dict):
        raise ValueError('英文只題結果版別錯')
    return d['判']

def _英文逐版(批, 段, 英, 夾):
    from 取題 import 篩
    _寫英文退回卡(批, 段['段'], 英)
    段['通過'] = False
    段['新錯數'] += len(英['退步'])
    摘 = []
    try:
        證據, 類, 重複 = ({}, {}, set())
        if (路 := (英.get('退回卡') or {}).get('檔')):
            with (G / 路).open(encoding='utf-8') as f:
                for line in f:
                    card = json.loads(line)
                    q = card.get('題號')
                    if not q or '#' in q or card.get('類') not in _退步類:
                        continue
                    if q in 證據:
                        重複.add(q)
                    類[q] = card['類']
                    證據[q] = {k: card[k] for k in ('尺', '題面指紋', '評分指紋')}
        開發, _ = 篩(類.keys() - 重複)
        類 = {q: 類[q] for q in 開發}
        for reason in 英['退步']:
            m = re.fullmatch('(開發半|外池)退步 (\\d+) 題', reason)
            if m is None or sum((證據[q]['尺'] == m[1] for q in 類)) != int(m[2]):
                摘.append(reason)
        if 類:
            版們 = _逐版提交(段['頭'], 段['尾'])
            小夾 = Path(tempfile.mkdtemp(prefix='小助手_英文逐版_', dir=夾))
            元, 說, 經驗, 軌跡 = 逐版(段['頭'], 版們, 類, 小夾, lambda c, qs, 夾: _英文判在(c, qs, 夾, 證據))
            段['元凶'].update({f'英文 {q}': list(v) for q, v in 元.items()})
            段.setdefault('元凶說', {}).update({f'英文 {q}': 訊 for q, 訊 in 說.items()})
            段.setdefault('互撞經驗', []).extend(經驗)
            段['英文逐版'] = 軌跡
    except (ValueError, KeyError, OSError, SystemExit) as e:
        摘 = [*英['退步'], f'英文逐版未完成（{type(e).__name__}）']
    if 摘:
        段['元凶']['英文讀解退步：' + '；'.join(摘)[:120]] = [段['尾'], None]

def 速度說(報):
    return '每題毫秒（中位／P90）：' + '；'.join((f"{路} {報[路].get('中位毫秒')}／{報[路].get('P90毫秒')}" if '失敗' not in 報[路] else f"{路} 量不到(rc {報[路]['失敗']})" for 路 in ('英文', '倉鼠', '方言')))
引擎上批檔 = HERE / '實驗小助手_引擎上批.json'
引擎檔 = G / '引擎.py'
引擎段記 = HERE / '實驗小助手_引擎段.log'
引擎段逾時 = 5400

class _跑果:

    def __init__(self, rc, 輸出):
        self.returncode, self.stdout, self.stderr = (rc, 輸出, '')

def _引擎跑(sha, 參, 逾時=None, 收據=None):
    import os
    if str(團隊) not in sys.path:
        sys.path.insert(0, str(團隊))
    from 安全啟動 import 跑 as 安全跑
    逾時 = 逾時 or int(next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--引擎段逾時=')), 引擎段逾時))
    預檢, 磁碟 = _鎖前(sha, '引擎' + 參[0], 引擎檔, '快照' if 參[0] == '快照' else None)
    if 收據 is not None:
        收據.append(預檢)
    if not 預檢['通過']:
        return _跑果(2, '鎖版預檢擋下：' + '；'.join(預檢['問題']))
    sha = 預檢['版']
    env = dict(os.environ, 鎖版磁碟=磁碟)
    with open(引擎段記, 'a', encoding='utf-8') as fh:
        fh.write(f"\n===== {time.strftime('%m-%d %H:%M:%S')} {sha} {' '.join(參[:1])}（逾時 {逾時} 秒）=====\n")
    print(f'    引擎段 {參[0]} {sha} 開跑（進度看 {引擎段記.name}；逾時 {逾時} 秒）', flush=True)
    t0 = time.time()
    try:
        rc, 輸出 = 安全跑([sys.executable, '-B', '-X', 'utf8', '-u', str(團隊 / '鎖版跑.py'), f'--版={sha}', '引擎.py', *參], str(引擎段記), 逾時, cwd=str(G), env=env, 排程=False, 追加=True)
    except TypeError:
        rc, 輸出 = 安全跑([sys.executable, '-B', '-X', 'utf8', '-u', str(團隊 / '鎖版跑.py'), f'--版={sha}', '引擎.py', *參], str(引擎段記), 逾時, cwd=str(G), env=env, 排程=False)
    except Exception as e:
        rc, 輸出 = (-1, f'{type(e).__name__}: {e}')
    print(f'    引擎段 {參[0]} {sha} 結束 rc={rc}，{time.time() - t0:.0f} 秒', flush=True)
    return _跑果(rc, 輸出 or '')
快照保留夾 = Path(tempfile.gettempdir()) / '小助手_快照保留'

def _引擎快取鍵(sha):
    import hashlib, os
    夾 = os.environ.get('鎖版資料快照')
    try:
        資 = json.loads((Path(夾) / '清單.json').read_text(encoding='utf-8'))['雜湊'] if 夾 else None
    except (OSError, ValueError, KeyError):
        資 = None
    if not 資 or '--不用引擎快取' in sys.argv:
        return None
    環 = sorted(((k, v) for k, v in os.environ.items() if not k.startswith(('鎖版', 'MEMSCHED')) and k not in ('訂正候選檔',)))
    旗 = sorted((a for a in sys.argv if a.startswith('--引擎')))
    return '引擎_' + hashlib.sha256(json.dumps([_內容鍵(sha), 資, 環, 旗, sys.version], ensure_ascii=False).encode()).hexdigest()[:24] + '.json'

def _保留快照(批, 夾):
    import shutil
    if 批 is None:
        return
    try:
        目 = 快照保留夾 / f'批{批}'
        目.mkdir(parents=True, exist_ok=True)
        for p in Path(夾).glob('引擎*.json'):
            if not p.name.startswith('引擎只題_') and '.暫存' not in p.name:
                shutil.copyfile(p, 目 / p.name)
        留 = int(_團參('小助手快照保留批數', 6))
        批們 = sorted((d for d in 快照保留夾.glob('批*') if d.is_dir() and d.name[1:].isdigit()), key=lambda d: int(d.name[1:]))
        for d in 批們[:-留] if 留 > 0 else 批們:
            shutil.rmtree(d, ignore_errors=True)
        快們 = sorted((快照保留夾 / '快取').glob('引擎_*.json'), key=lambda p: p.stat().st_mtime, reverse=True)
        for p in 快們[2 * 留:]:
            p.unlink(missing_ok=True)
    except OSError as e:
        print(f'  快照保留失敗（不擋整批）：{e}', flush=True)

def _引擎觀察快照(sha, 夾, 收據, 規則觀察):
    import os
    from 等價檢查 import SCHEMAS, digest, 文件指紋, read_json, 判分規則題序
    from 規則批後 import 分尺
    規檔, 尺, 口徑 = 規則觀察
    if 尺 not in 分尺 or not re.fullmatch('[a-f0-9]{8,40}', sha):
        raise ValueError('規則觀察需要公開量尺和指定提交')
    digest(口徑, '規則觀察口徑')
    if not os.environ.get('鎖版資料快照'):
        raise ValueError('規則觀察需要開批凍結資料快照')
    版 = Q.git('rev-parse', '--verify', f'{sha}^{{commit}}').strip()
    規檔 = Path(規檔).resolve()
    判檔 = (Path(夾) / f'{規檔.stem}.判分.json').resolve()
    if 規檔 in (判檔, (Path(夾) / f'引擎_{sha}.json').resolve(), (Path(夾) / f'引擎_{版}.json').resolve()) or 規檔.exists() or 判檔.exists():
        raise FileExistsError('規則觀察與判分快照需要不同的新檔')
    with tempfile.TemporaryDirectory(dir=判檔.parent, prefix='規則快照-') as tmp:
        判暫, 規暫 = (Path(tmp) / name for name in ('判分.json', '觀察.json'))
        參 = ['快照', '--出', str(判暫), '--規則觀察', str(規暫), '--規則尺', 尺, '--規則口徑', 口徑]
        逐題秒 = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--引擎逐題逾時=')), None)
        if 逐題秒 is not None:
            參.extend(['--逐題逾時', 逐題秒])
        r = _引擎跑(版, 參, 收據=收據)
        if r.returncode or not 判暫.is_file() or (not 規暫.is_file()):
            print(f'    引擎規則快照 {sha} 缺同次收據（rc={r.returncode}）：{str(r.stdout)[-300:]}', flush=True)
            return None
        try:
            判, 觀 = (read_json(判暫), read_json(規暫))
            題, ids = (觀['題'], 判分規則題序(判[尺]))
            digest(判['資料指紋']['凍結SHA256'], '凍結資料指紋')
            if 判.get('未補驗') or 判['版'] != 版 or 觀['版'] != 版 or (觀['格式'] != SCHEMAS['快照']) or (觀['口徑'] != 口徑) or (not ids) or (list(題) != ids) or (觀.get('引擎快照') != {'尺': 尺, '判分SHA256': 文件指紋(判)}) or (判.get('規則觀察') != {'尺': 尺, '逐題SHA256': 文件指紋(題)}):
                raise ValueError('同次判分與觀察的版本、口徑、題序或指紋不符')
        except (OSError, KeyError, TypeError, ValueError) as e:
            print(f'    引擎規則快照 {sha} 不可比：{e}', flush=True)
            return None
        with 判檔.open('xb') as f:
            f.write(判暫.read_bytes())
        with 規檔.open('xb') as f:
            f.write(規暫.read_bytes())
    return 判檔

def 引擎快照(sha, 夾, 收據=None, *, 規則觀察=None):
    if 規則觀察 is not None:
        return _引擎觀察快照(sha, 夾, 收據, 規則觀察)
    import shutil
    f = Path(夾) / f'引擎_{sha}.json'
    if f.exists():
        return f
    鍵 = _引擎快取鍵(sha)
    快 = 快照保留夾 / '快取' / 鍵 if 鍵 else None
    if 快 and 快.exists():
        d = json.loads(快.read_text(encoding='utf-8'))
        全 = Q.git('rev-parse', sha).strip()
        if d.get('版') != 全:
            d['來自版'], d['版'] = (d.get('版'), 全)
        f.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
        print(f'    引擎快照 {sha} 取自快取（程式樹＋凍結資料＋環境相同）', flush=True)
        return f
    候 = f.with_name(f.stem + '.暫存.json')
    if 候.exists():
        候.unlink()
    參 = ['快照', '--出', str(候)]
    逐題秒 = next((x.split('=', 1)[1] for x in sys.argv if x.startswith('--引擎逐題逾時=')), None)
    if '--引擎計時' in sys.argv or 逐題秒 is not None:
        參.extend(['--快照收據', str(f.with_name(f.stem + '.計時.json'))])
    if 逐題秒 is not None:
        參.extend(['--逐題逾時', 逐題秒])
    r = _引擎跑(sha, 參, 收據=收據)
    if r.returncode or not 候.exists():
        if 候.exists():
            候.replace(f.with_name(f.stem + '.待補驗.json'))
        print('    引擎快照沒量成（逾時或失敗；照常寫帳）', sha, str(r.stdout)[-300:], flush=True)
        return None
    候.replace(f)
    if 快 and (not json.loads(f.read_text(encoding='utf-8')).get('未補驗')):
        try:
            快.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, 快)
        except OSError:
            pass
    return f

def 引擎增量對拍(基準, 清單, 交件):
    import tempfile
    基準, 清單, 交件 = (Path(p).resolve() for p in (基準, 清單, 交件))
    if 交件.exists():
        raise SystemExit('引擎增量對拍：請指定新的 --出 檔')
    版 = json.loads(清單.read_bytes())['目標版']
    if not isinstance(版, str) or len(版) != 40 or any((x not in '0123456789abcdef' for x in 版)):
        raise SystemExit('引擎增量對拍：目標版須完整 commit SHA')
    with tempfile.TemporaryDirectory(dir=交件.parent) as spool:
        snaps, receipts = ({}, {})
        for 臂, flags in (('增量', ['--增量基準', str(基準), '--影響清單', str(清單)]), ('全量', [])):
            snap = Path(spool) / f'{臂}.json'
            receipt = Path(spool) / f'{臂}-收據.json'
            r = _引擎跑(版, ['快照', '--出', str(snap), '--快照收據', str(receipt), '--影子對拍', *flags])
            if r.returncode or not snap.is_file() or (not receipt.is_file()):
                raise SystemExit(f'引擎增量對拍：{臂}未量成，見既有引擎段紀錄')
            snaps[臂] = json.loads(snap.read_bytes())
            receipts[臂] = json.loads(receipt.read_bytes())
        辨 = {}
        for 尺 in ('開發半', '外池'):
            a, b = (snaps[臂][尺] for 臂 in ('全量', '增量'))
            辨[尺] = None if a['ids'] != b['ids'] else sum((x != y for x, y in zip(zip(a['判'], a['通報判'], a['通報位']), zip(b['判'], b['通報判'], b['通報位']))))
        一致 = snaps['全量'] == snaps['增量']
        有沿用 = any((x['沿用'] for x in receipts['增量']['尺'].values()))
        報 = {'版': 版, '驗證': '通過' if 一致 and 有沿用 else '全量回退' if 一致 else '不一致', '逐題差': 辨, '驗收半彙總一致': snaps['全量']['驗收半'] == snaps['增量']['驗收半'], '量測': receipts}
        with 交件.open('x', encoding='utf-8') as f:
            json.dump(報, f, ensure_ascii=False, indent=2)
    return 報

def _引擎判在(c, 題們, 夾, 舊判=None):
    f = Path(夾) / f'引擎只題_{c}_{len(題們)}_{abs(hash(tuple(sorted(題們)))) % 10 ** 8}.json'
    r = _引擎跑(c, ['只題', '--只題=' + ','.join(sorted(題們)), '--出', str(f)], 逾時=1800)
    if r.returncode or not f.exists():
        raise SystemExit(f'引擎只題 跑不起來：{(r.stdout + r.stderr)[-200:]}')
    d = json.loads(f.read_text(encoding='utf-8'))
    舊判 = 舊判 or {}

    def 新(x):
        x = str(x or '')
        return '例外' if x.startswith('例外') else x
    return {q: '錯' if 舊判.get(q) in ('對', '該拒而拒') and 新(d.get(q)) in ('錯', '拒', '例外') or (舊判.get(q) == '拒' and 新(d.get(q)) in ('錯', '例外')) else '好' for q in 題們}

def 開批共用快照(舊c, 新c):
    import os
    if str(團隊) not in sys.path:
        sys.path.insert(0, str(團隊))
    import 鎖版跑 as L
    根 = Q.git('rev-parse', '--show-toplevel').strip()
    全 = [Q.git('rev-parse', x).strip() for x in (舊c, 新c)]
    共用版 = sorted({*全, *Q.git('rev-list', f'{全[0]}..{全[1]}').split()})
    原 = os.environ.get('鎖版資料快照')

    def 還原():
        if 原 is None:
            os.environ.pop('鎖版資料快照', None)
        else:
            os.environ['鎖版資料快照'] = 原
    清 = L.拍資料快照(根, 全[1], (), who='實驗小助手 引擎段', 指令=f'開批共用快照 {全[0][:8]}..{全[1][:8]}', 模式='共用', 共用版=共用版)
    return (清, 還原)

def 引擎段(新c, 夾, 批=None, 規則要求=None, 舊c=None):
    還原 = None
    try:
        if 引擎上批檔.exists():
            上版 = json.loads(引擎上批檔.read_text(encoding='utf-8'))['版']
            try:
                清, 還原 = 開批共用快照(上版, 新c)
                print(f"    引擎段 共用資料快照 {清['雜湊']}（{len(清['共用版'])} 個提交共用）", flush=True)
            except Exception as e:
                print(f'    引擎段 共用資料快照沒拍成（{type(e).__name__}: {e}）；各臂照舊自己拍', flush=True)
        return _引擎段(新c, 夾, 共用=還原 is not None, 批=批, 規則要求=規則要求, 舊c=舊c)
    finally:
        if 還原:
            還原()
退回卡夾 = HERE / '退回卡'

def 寫退回卡(批, 舊檔, 新檔, 元凶=None, 夾=None, 出夾=None):
    import subprocess
    出夾 = Path(出夾 or 退回卡夾)
    出 = 出夾 / (f'批{批}.jsonl' if 批 is not None else time.strftime('手動_%m%d-%H%M%S.jsonl'))
    try:
        舊 = json.loads(Path(舊檔).read_text(encoding='utf-8'))
        尺of = {q: 名 for 名 in ('開發半', '外池') for q in (舊.get(名) or {}).get('ids') or []}
        首差 = {f'{尺of[k[3:]]}|{k[3:]}': f'元凶 {v[0]}' + ('' if v[1] else '（可能互撞）') for k, v in (元凶 or {}).items() if k.startswith('引擎 ') and k[3:] in 尺of}
        首差檔 = Path(夾 or 出夾) / f'退回卡首差_{批}.json'
        首差檔.parent.mkdir(parents=True, exist_ok=True)
        首差檔.write_text(json.dumps(首差, ensure_ascii=False), encoding='utf-8')
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(G / '引擎退回卡.py'), str(舊檔), str(新檔), '--出', str(出), f'--批={批}', f'--首差檔={首差檔}'], cwd=str(G), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=600)
        首差檔.unlink(missing_ok=True)
        計 = next((json.loads(x[len('退回卡 '):]) for x in r.stdout.splitlines() if x.startswith('退回卡 ')), None)
        if r.returncode or 計 is None:
            return {'錯誤': (r.stdout + r.stderr)[-200:]}
        try:
            檔 = str(出.relative_to(G))
        except ValueError:
            檔 = str(出)
        return {'檔': 檔, '計': 計}
    except Exception as e:
        return {'錯誤': f'{type(e).__name__}: {e}'[:200]}

def _引擎段(新c, 夾, 共用=False, 批=None, 規則要求=None, 舊c=None):
    import subprocess
    from 規則批後 import 批後

    def 規則檢查(out, 舊=None, 新=None):
        if 規則要求:
            out['規則對拍'] = 批後(規則要求, 舊, 新 or {}, 新c, 批, HERE / '規則對拍待批', 退回卡夾)
        return out
    收據 = []
    b = 引擎快照(新c, 夾, 收據)
    if not b:
        return 規則檢查({'錯誤': '鎖版預檢擋下' if any((not x['通過'] for x in 收據)) else '引擎快照跑不起來', '退步': [], '鎖版預檢': 收據})
    新 = json.loads(b.read_text(encoding='utf-8'))
    if not 引擎上批檔.exists():
        out = 規則檢查({'基準': None, '說': '第一次：只存基準', '尺': {k: v.get('計') for k, v in 新.items() if isinstance(v, dict)}, '退步': []}, 新=新)
        if not 規則要求:
            引擎上批檔.write_text(json.dumps({'版': 新c, '快照': 新}, ensure_ascii=False), encoding='utf-8')
        return out
    上 = json.loads(引擎上批檔.read_text(encoding='utf-8'))
    舊臂重建 = None
    if 共用 and 上['快照'].get('資料指紋') != 新.get('資料指紋') and (新.get('資料指紋') or {}).get('凍結SHA256'):
        重 = 引擎快照(上['版'], 夾, 收據)
        if 重:
            上 = {**上, '快照': json.loads(重.read_text(encoding='utf-8'))}
            舊臂重建 = '資料指紋不同 → 上批版用同一份共用資料重建舊臂'
        else:
            舊臂重建 = '資料指紋不同、舊臂重建沒量成 → 照舊比（差異可能含資料變動）'
        print(f'    引擎段 {舊臂重建}', flush=True)
    a = Path(夾) / f"引擎上批_{上['版']}.json"
    a.write_text(json.dumps(上['快照'], ensure_ascii=False), encoding='utf-8')
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(引擎檔), '比', str(a), str(b)], cwd=str(G), capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
    結 = next((json.loads(x[len('引擎結果 '):]) for x in r.stdout.splitlines() if x.startswith('引擎結果 ')), None)
    if 結 is None:
        return 規則檢查({'錯誤': (r.stdout + r.stderr)[-200:], '退步': []})
    out = 規則檢查({'基準': 上['版'], '結果': 結, '退步': 結['退步'], '元凶': {}, '鎖版預檢': 收據}, 上, 新)
    if 舊臂重建:
        out['舊臂重建'] = 舊臂重建
    if not 結['退步']:
        if not (out.get('規則對拍') or {}).get('待審'):
            引擎上批檔.write_text(json.dumps({'版': 新c, '快照': 新}, ensure_ascii=False), encoding='utf-8')
        return out
    舊判 = {}
    for 名 in ('開發半', '外池'):
        o = 上['快照'].get(名) or {}
        for i, q in enumerate(o.get('ids', [])):
            舊判[q] = {'O': '對', 'X': '錯', 'D': '差', 'B': '壞', 'R': '近'}.get(o['判'][i], '拒')
    壞 = [q for 名 in ('開發半', '外池') for q in (結['尺'].get(名) or {}).get('退步題', [])]
    鏈c = [x['commit'] for x in 鏈(上['版'], 新c)]
    說 = out['元凶說'] = {}
    if 壞:
        出 = 出處比(上['快照'], 新, 壞, 上['版'], 新c)
        for q, (c, 單, 句) in 出.items():
            out['元凶'][f'引擎 {q}'] = [c, 單]
            說[f'引擎 {q}'] = 句
        帳 = _舊帳(上['版'], 舊c, [q for q in 壞 if q not in 出]) if 舊c else {}
        for q, (c, 句) in 帳.items():
            out['元凶'][f'引擎 {q}'] = [c, True]
            說[f'引擎 {q}'] = 句
        壞 = [q for q in 壞 if q not in 出 and q not in 帳]
        if 出 or 帳:
            print(f'    引擎段 出處比點名 {len(出)} 題、舊帳延續 {len(帳)} 題，剩 {len(壞)} 題二分', flush=True)
    if 壞 and 鏈c:
        元 = 二分(壞, 上['版'], 鏈c, 夾, 判在=lambda c, qs, 夾: _引擎判在(c, qs, 夾, 舊判), 舊帳界=舊c) if len(鏈c) > 1 else {q: (鏈c[-1], True) for q in 壞}
        out['元凶'].update({f'引擎 {q}': list(v) for q, v in 元.items()})
        說.update({f'引擎 {q}': 二分.說[q] for q in 元 if q in 二分.說})
    elif 壞:
        out['元凶'].update({f'引擎 {q}': [新c + '（上批..新 沒有改 .py 的 commit，資料檔變動？）', None] for q in 壞})
        說.update({f'引擎 {q}': '拆不開：上批版..新 之間沒有改 .py 的提交（差異來自資料檔或團隊參數，不是程式）' for q in 壞})
    if (驗收警示 := _引擎驗收退步(結)):
        out['元凶'][驗收警示] = [新c + '（驗收半）', None]
        說[驗收警示] = '拆不開：驗收半只留合計與分階計數，規矩不准逐題、不准二分到題' + _驗收同上批(上['版'], 結)
    out['退回卡'] = 寫退回卡(批, a, b, out['元凶'], 夾)
    print('    引擎段 退回卡：' + (f"{out['退回卡']['檔']} " + json.dumps(out['退回卡']['計'], ensure_ascii=False) if '檔' in out['退回卡'] else '沒寫成：' + out['退回卡']['錯誤']), flush=True)
    return out
_事件欄 = {'規則', '版本', '輸入', '輸出', '前置量'}

def _事件們(作答):
    if not isinstance(作答, dict) or not isinstance((ev := 作答.get('事件')), list) or (not ev):
        return None
    for e in ev:
        if not isinstance(e, dict) or set(e) != _事件欄:
            return None
        if not isinstance(e['規則'], str) or not e['規則']:
            return None
        if not isinstance(e['版本'], str) or not re.fullmatch('[0-9a-f]{64}', e['版本']):
            return None
        if not isinstance(e['輸入'], dict) or not isinstance(e['輸出'], dict):
            return None
        if not isinstance(e['前置量'], list) or any((not isinstance(k, str) for k in e['前置量'])):
            return None
    末 = ev[-1]
    if 末['規則'] != '引擎採用' or not {'最終答', '最終欄'} <= 末['輸出'].keys():
        return None
    if (末['輸出']['最終答'], 末['輸出']['最終欄']) != (作答.get('答'), 作答.get('欄')):
        return None
    return ev

def _取值鏈(ev):
    上游, 已寫 = ([], {})
    for i, e in enumerate(ev):
        上游.append({k: 已寫.get(k) for k in e['前置量']})
        for k in e['輸出']:
            已寫[k] = i
    return 上游

def 分歧規則(舊ev, 新ev):
    不足 = ([], '事件鏈缺少可對照的取值證據')
    if not 舊ev or not 新ev:
        return 不足
    a, b = (舊ev[-1], 新ev[-1])
    if a['規則'] != '引擎採用' or b['規則'] != '引擎採用':
        return 不足
    if not {'最終答', '最終欄'} <= a['輸出'].keys() & b['輸出'].keys():
        return 不足
    舊鏈, 新鏈 = (_取值鏈(舊ev), _取值鏈(新ev))
    堆 = [(len(舊ev) - 1, len(新ev) - 1, k) for k in ('最終答', '最終欄')]
    看過, 候 = (set(), {})
    while 堆:
        項 = i, j, k = 堆.pop()
        if 項 in 看過:
            continue
        看過.add(項)
        a, b = (舊ev[i], 新ev[j])
        if a['輸出'][k] == b['輸出'][k]:
            continue
        甲, 乙 = (舊鏈[i], 新鏈[j])
        if a['規則'] != b['規則'] or 甲.keys() != 乙.keys():
            return 不足
        if any((甲[u] is None or 乙[u] is None for u in 甲)):
            return 不足
        值對 = {u: (舊ev[甲[u]]['輸出'][u], 新ev[乙[u]]['輸出'][u]) for u in 甲}
        變量 = [u for u, (x, y) in 值對.items() if x != y]
        if a['版本'] != b['版本']:
            if 變量 or a['輸入'] != b['輸入']:
                return 不足
            候[j] = b
        elif 變量:
            舊入, 新入 = (a['輸入'], b['輸入'])
            if 舊入.keys() != 新入.keys():
                return 不足
            if any(((舊入[v], 新入[v]) not in 值對.values() for v in 舊入 if 舊入[v] != 新入[v])):
                return 不足
            堆.extend(((甲[u], 乙[u], u) for u in 變量))
        else:
            return 不足
    if len(候) != 1:
        return ([], '事件鏈沒有唯一的改版候選')
    e = next(iter(候.values()))
    return ([e], '第一個可對照的分歧：' + e['規則'])

def _規則提交(規則, 上版, 新c):
    if len(規則) < 2:
        return None
    r = Q.git('log', '--format=%H', f'-G{re.escape(規則)}', f'{上版}..{新c}', '--', Q.相G + '/*.py', ok=True).split()
    return r[0][:8] if len(r) == 1 and re.fullmatch('[0-9a-f]{40}|[0-9a-f]{64}', r[0]) else None

def 出處比(舊快照, 新快照, 題們, 上版, 新c):
    out = {}
    出處比.記錄不足 = len(題們)
    for 欄 in ('資料指紋', '快照口徑'):
        if not 舊快照.get(欄) or 舊快照[欄] != 新快照.get(欄):
            return out

    def 表(快):
        d = {}
        for 尺 in ('開發半', '外池'):
            o = 快.get(尺) or {}
            ids, 作答 = (o.get('ids') or [], o.get('原始作答') or [])
            if len(ids) != len(作答):
                continue
            for q, a in zip(ids, 作答):
                d[q] = None if q in d else a
        return d
    舊表, 新表 = (表(舊快照), 表(新快照))
    for q in 題們:
        a, b = (_事件們(舊表.get(q)), _事件們(新表.get(q)))
        候, 說 = 分歧規則(a, b)
        if not 候:
            continue
        c = _規則提交(候[0]['規則'], 上版, 新c)
        if c:
            out[q] = (c, True, f'出處比 已記錄的首差：{說} → {c}（不用重跑）')
    出處比.記錄不足 = len(題們) - len(out)
    return out

def 出處計數(舊快照, 新快照, 尺='驗收半'):
    a, b = (x.get(尺) or {} for x in (舊快照, 新快照))
    ra, rb = (a.get('規則計數'), b.get('規則計數'))
    if not isinstance(ra, dict) or not isinstance(rb, dict):
        return None
    return {k: rb.get(k, 0) - ra.get(k, 0) for k in sorted(set(ra) | set(rb)) if rb.get(k, 0) != ra.get(k, 0)}

def _舊帳(上版, 舊c, 題們):
    if not 題們:
        return {}
    for r in reversed(_紀錄們()):
        e = r.get('引擎') or {}
        if not (r.get('新') and (r['新'].startswith(舊c[:8]) or 舊c.startswith(r['新']))):
            continue
        if not (e.get('基準') and (e['基準'].startswith(上版[:8]) or 上版.startswith(e['基準']))):
            return {}
        元 = e.get('元凶') or {}
        out = {}
        for q in 題們:
            v = 元.get(f'引擎 {q}')
            if not v or '（' in v[0]:
                continue
            if _祖先(v[0], 舊c):
                out[q] = (v[0], f"舊帳延續：批{r['批']} 同一基準 {上版[:8]} 已量到這題退步、元凶 {v[0]}（在本批起點 {舊c[:8]} 之前，已判退）；本批提交不是元凶")
        return out
    return {}

def _驗收同上批(上版, 結):
    新 = ((結.get('尺') or {}).get('驗收半') or {}).get('新')
    for r in reversed(_紀錄們()):
        e = r.get('引擎') or {}
        if e.get('基準') and (e['基準'].startswith(上版[:8]) or 上版.startswith(e['基準'])) and e.get('結果'):
            舊新 = ((e['結果'].get('尺') or {}).get('驗收半') or {}).get('新')
            if 舊新 and 新 and (舊新 == 新):
                return f"（和批{r['批']} 同一基準下的新臂合計一字不差：多半是舊帳延續，但合計相同不能證明是同一題）"
            return ''
    return ''
英文最新檔 = HERE / '實驗小助手_最新英文.json'

def _引擎驗收退步(結果):
    證據 = 結果['尺'].get('驗收半', {})
    警示 = [x for x in 結果['退步'] if x.startswith('驗收半')]
    if not 警示:
        return None
    說明 = '；'.join(警示)
    if (原因 := 證據.get('分組狀態')):
        說明 += f'（{原因}）'
    elif '分組' not in 證據:
        說明 += '（舊比對結果未提供分組）'
    return f'引擎 {說明}（驗收半只留計數，不能逐題二分，需人看）'

def _存英文(批, 尺們):
    新 = {}
    for k, v in 尺們.items():
        if isinstance(v, dict) and '新' in v:
            新[k] = {'新': v['新']}
        elif isinstance(v, dict) and '判' in v:
            c = collections.Counter(v['判'])
            新[k] = {'新': {'對': c['O'], '錯': c['X'], '拒': c['-']}}
    if '外池' in 新:
        英文最新檔.write_text(json.dumps({'批': 批, '尺': {k: x['新'] for k, x in 新.items()}}, ensure_ascii=False), encoding='utf-8')

def _最近英文():
    try:
        存 = json.loads(英文最新檔.read_text(encoding='utf-8'))
        return (存['批'], 存['尺'])
    except (OSError, ValueError, KeyError):
        pass
    try:
        行們 = 紀錄檔.read_text(encoding='utf-8').splitlines()
    except OSError:
        return None
    for l in reversed(行們):
        try:
            r = json.loads(l)
        except ValueError:
            continue
        for s in reversed(r.get('段', [])):
            尺 = (s.get('英文') or {}).get('尺')
            if 尺 and isinstance(尺.get('外池'), dict) and ('新' in 尺['外池']):
                return (r.get('批'), {k: v['新'] for k, v in 尺.items() if isinstance(v, dict) and '新' in v})
    return None

def 填開發目標(總=None, path=None):
    sys.path.insert(0, str(團隊))
    import 開發目標 as T
    path = path or T.目標檔
    批 = (總 or {}).get('批')
    標 = f'批{批}' if 批 else '手動'
    時 = time.strftime('%m-%d %H:%M')
    各線, 可比 = ({}, {})
    英 = _最近英文()
    if 英:
        b, 尺 = 英
        外 = 尺['外池']
        各線['英文讀解', '外池'] = f"對 {外.get('對', 0)}／錯 {外.get('錯', 0)}／拒 {外.get('拒', 0)}（批{b}量，外池）"
        可比['英文讀解', '外池'] = {'對': 外.get('對', 0), '錯': 外.get('錯', 0)}
        if isinstance(尺.get('驗收半'), dict):
            半 = 尺['驗收半']
            各線['英文讀解', '驗收半'] = f"對 {半.get('對', 0)}／錯 {半.get('錯', 0)}／拒 {半.get('拒', 0)}（批{b}量）"
            可比['英文讀解', '驗收半'] = {'答': 半.get('對', 0) + 半.get('錯', 0), '對': 半.get('對', 0), '錯': 半.get('錯', 0)}
    try:
        快 = json.loads((團隊.parent / '倉鼠' / '詞層' / '只問未知快照.json').read_text(encoding='utf-8'))
        計 = 快['計']
        各線['倉鼠', '全開發'] = f"對 {計.get('對', 0)}／錯 {計.get('錯', 0)}／拒 {計.get('拒', 0)}（快照 {(快.get('版') or {}).get('commit', '?')[:8]}，{快.get('時間', '')}）"
        可比['倉鼠', '全開發'] = {'對': 計.get('對', 0), '錯': 計.get('錯', 0)}
    except (OSError, ValueError, KeyError):
        pass
    try:
        if 總 and 總.get('段'):
            最後 = 總['段'][-1]
        else:
            最後 = next((json.loads(l) for l in reversed(紀錄檔.read_text(encoding='utf-8').splitlines()) if l.strip()))['段'][-1]
        新 = 最後['新']
        各線['主鏈方言', '全開發'] = f"細選樣本 {最後.get('題數')} 題：對 {新.get('對', 0)}／錯 {新.get('錯', 0)}／拒 {新.get('拒', 0)}（{標}，不是全開發；全開發數字看全卡補驗）"
    except (OSError, ValueError, KeyError, IndexError, StopIteration):
        pass
    try:
        速 = json.loads([l for l in 速度檔.read_text(encoding='utf-8').splitlines() if l.strip()][-1])
        各線['每題速度', ''] = '中位／P90 毫秒：' + '；'.join((f"{路} {速[路].get('中位毫秒')}／{速[路].get('P90毫秒')}" for 路 in ('英文', '倉鼠', '方言') if isinstance(速.get(路), dict) and '中位毫秒' in 速[路])) + f"（版 {速.get('版')}）"
    except (OSError, ValueError, IndexError, KeyError):
        pass
    各線 = {k: f'{v}｜{標} {時}' for k, v in 各線.items()}
    沒找到 = T.填最新(各線, path)
    落 = T.落後(可比, path)
    T.通知秘書(落)
    return f'開發目標已填 {len(各線) - len(沒找到)} 列' + (f'（表裡找不到 {沒找到}）' if 沒找到 else '') + '；落後 ' + (f'{len(落)} 條：' + '；'.join(落) if 落 else '0 條')

def 印(總):
    壞 = {c for s in 總['段'] for c, _ in s['元凶'].values()}
    拒對 = sum((s['變動'].get('拒→對', 0) for s in 總['段']))
    引 = 總.get('引擎')
    引說 = '' if 引 is None else '；引擎段 沒量成（分段已通過，整批待引擎補驗）' if '錯誤' in 引 else '；規則對拍待審' if (引.get('規則對拍') or {}).get('待審') else '；引擎段 退步' if 引.get('退步') else '；引擎段 通過'
    print(f"批{總['批']} {總['舊']}→{總['新']}：{len(總['段'])} 段、{總['秒']} 秒；拒→對 {拒對}；" + (('已量段 0 新錯，英文待補驗' if _英文未量項(總) else '0 新錯，各段通過' if 引 is not None and ('錯誤' in 引 or (引.get('規則對拍') or {}).get('待審')) else '0 新錯，全部通過') if not 壞 else '退回 ' + '、'.join(sorted(壞))) + 引說 + f"；{總.get('方言狀態', '方言已量' if 總['段'] else '方言不適用')}；{_英文狀態(總)}")
    for s in 總['段']:
        for q, v in (s.get('對→拒重驗') or {}).items():
            print(f"  段{s['段']} 對→拒 {q}：{v}")
        for q, v in (s.get('外洩') or {}).items():
            print(f"  段{s['段']} 狀態外洩嫌疑 {q}：整批 {v['整批']}、單題 {v['單題']}；{v.get('說', '沒定位')}（需人看）")
        for q, (c, 單) in s['元凶'].items():
            print(f'  {q} ← {c}' + _元凶句(s, q, 單))

def _元凶句(s, q, 單):
    說 = (s.get('元凶說') or {}).get(q)
    if 說:
        return f'（{說}）' + ('（需人看）' if 單 is None else '')
    return '（自己的錯）' if 單 else '（段內前面有塊改同檔，可能互撞，需人看）'

def 寫(總, 登記, 記帳行=True):
    批 = 總['批']
    壞 = collections.defaultdict(list)
    說表 = {}
    for s in 總['段']:
        for q, (c, 單) in s['元凶'].items():
            壞[c[:8]].append((q, 單))
            if (s.get('元凶說') or {}).get(q):
                說表[q] = _元凶句(s, q, 單)
    過段 = [s for s in 總['段'] if s['通過']]
    if _英文未量項(總):
        raise ValueError('英文未量：留在待補驗，不能標批過')
    s = 待修檔.read_text(encoding='utf-8')
    行們 = s.split('\n')
    待 = {r['commit']: r for r in 待批行()}
    固定結果 = ((總.get('引擎') or {}).get('固定規則對拍') or {}).get('結果', [])
    固定碼 = {r['提交'] for r in 固定結果}
    for s段 in 總['段']:
        for c in s段['commits']:
            r = 待.get(c) or next((v for k, v in 待.items() if c.startswith(k) or k.startswith(c)), None)
            if r is None or r['已批'] or r['commit'] in 固定碼:
                continue
            l = 行們[r['行號']].rstrip()
            if c in 壞:
                標 = f'**批{批} 退回**：新錯 ' + '、'.join((q + 說表.get(q, '（可能互撞，需人看）' if not 單 else '') for q, 單 in 壞[c])) + '（實驗小助手）'
                卡檔 = ((s段.get('英文') or {}).get('退回卡') or {}).get('檔') or ((總.get('引擎') or {}).get('退回卡') or {}).get('檔')
                if 卡檔:
                    標 += f'；逐題卡 {卡檔}'
            elif s段['通過']:
                標 = f'**批{批} 過**'
            else:
                標 = f'**批{批} 同段有新錯、本塊不是元凶**'
            末 = l[:-1].rstrip() if l.endswith('|') else l
            前, _, 結 = 末.rpartition('|')
            結 = 結.strip()
            行們[r['行號']] = f"{前}| {(結 + '｜' + 標 if 結 and 結 not in ('—', '-') else 標)} |"
    for 已驗 in 固定結果:
        r = 待.get(已驗['提交'])
        if r and (not r['已批']) and (已驗['狀態'] == '樣本一致'):
            前, _, 結 = 行們[r['行號']].rstrip().removesuffix('|').rpartition('|')
            行們[r['行號']] = f"{前}| {結.strip()}｜**批{批} 過**：規則對拍 {已驗['題數']} 題逐題一致 |"
    放 = '；'.join((f"段{x['段']}（{x['種']}）{x['頭']}→{'→'.join(x['commits'])}" for x in 總['段']))
    拒對 = sum((x['變動'].get('拒→對', 0) for x in 總['段']))
    拒對例 = '、'.join((q.replace('train-', '') for x in 總['段'] for q in x['例'].get('拒→對', [])))
    對拒 = '；'.join((f'對→拒 {q}：{v}' for x in 總['段'] for q, v in (x.get('對→拒重驗') or {}).items()))
    新錯 = sum((x['新錯數'] for x in 總['段']))
    外洩 = '；'.join((f"**狀態外洩嫌疑** {q}（整批 {v['整批']}、單題 {v['單題']}；{v.get('說', '沒定位')}；需人看）" for x in 總['段'] for q, v in (x.get('外洩') or {}).items()))
    結果 = f"**{('批次通過' if not 壞 and len(過段) == len(總['段']) else '有退回')}**（實驗小助手）。各段拒→對 共 {拒對}（{拒對例}）" + (f'；{對拒}' if 對拒 else '') + (f'；{外洩}' if 外洩 else '') + ('' if not 壞 else '；退回 ' + '、'.join((f"{c}（{'、'.join((q for q, _ in v))}）" for c, v in 壞.items()))) + (f"；鏈外待批沒標：{'、'.join(總['漏'])}" if 總['漏'] else '')
    結果 += f"；{總.get('方言狀態', '方言已量' if 總['段'] else '方言不適用')}；{_英文狀態(總)}"
    方言量法 = '整段對拍' if len(總['段']) == 1 and 總['段'][0]['種'] == '整段' else '分段累積疊加'
    新行 = f"| 批{批} | {放} | 快驗 方言 {方言量法}（實驗小助手；逐段紀錄在 `實驗小助手紀錄.jsonl`、逐題在 `快驗紀錄.jsonl`） | {總['時間'][5:]} | **{總['秒']:.0f} 秒** | **{新錯}** | {結果} |"
    i帳 = next((i for i, l in enumerate(行們) if l.startswith('### 批次記帳')))
    j = i帳 + 1
    while j < len(行們) and (not 行們[j].startswith('|')):
        j += 1
    while j < len(行們) and 行們[j].startswith('|'):
        j += 1
    插 = [新行]
    退回行 = [f'**批{批} 退回**（實驗小助手）：{c} 新錯 ' + '、'.join((q for q, _ in v)) + ('；拆不開，交 X 線長看：' + '；'.join((說表.get(q, '段內前面有塊改同檔') for q, 單 in v if 單 is None)) if any((單 is None for _, 單 in v)) else '；互撞已拆出（' + '；'.join((說表[q] for q, 單 in v if 單 is False and q in 說表)) + '），交兩塊的原線長修' if any((單 is False for _, 單 in v)) else '；交原線長修（照「守門＝查錯」）') for c, v in 壞.items()]
    if not 記帳行:
        插 = []
    行們[j:j] = 插 + ([''] + 退回行 if 退回行 else [])
    待修檔.write_text('\n'.join(行們), encoding='utf-8')
    if 過段 and (not 壞):
        try:
            Q.登記(過段[-1]['尾'])
        except SystemExit as e:
            print('  登記待全卡失敗：', e)
        if '--不等閒' not in sys.argv:
            try:
                from 分層 import 全卡補驗
                print('  ' + 全卡補驗.背景等閒())
            except Exception as e:
                print('  全卡補驗 等閒 沒開成：', e)
守候鎖 = HERE / '實驗小助手_守候.pid'
守候停檔 = HERE / '實驗小助手_守候.停'
守候記 = HERE / '實驗小助手_守候.log'
守候批記 = HERE / '實驗小助手_守候_批.log'
英文補驗檔 = HERE / '實驗小助手_英文補驗.jsonl'
等人檔 = HERE / '實驗小助手_等人.jsonl'
團隊 = Path('__internal__/團隊系統')

def _記(*x):
    print(time.strftime('%m-%d %H:%M'), *x, flush=True)

def _活著(pid):
    import ctypes
    import ctypes.wintypes as w
    k = ctypes.WinDLL('kernel32', use_last_error=True)
    k.OpenProcess.restype = w.HANDLE
    k.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
    k.GetExitCodeProcess.argtypes = [w.HANDLE, ctypes.POINTER(w.DWORD)]
    k.CloseHandle.argtypes = [w.HANDLE]
    h = k.OpenProcess(4096, False, int(pid))
    if not h:
        return ctypes.get_last_error() == 5
    try:
        碼 = w.DWORD()
        return not k.GetExitCodeProcess(h, ctypes.byref(碼)) or 碼.value == 259
    finally:
        k.CloseHandle(h)

def 守候中():
    try:
        pid = int(守候鎖.read_text(encoding='utf-8').split()[0])
    except (OSError, ValueError, IndexError):
        return None
    return pid if _活著(pid) else None

def _紀錄們():
    if not 紀錄檔.exists():
        return []
    out = []
    for l in 紀錄檔.read_text(encoding='utf-8').splitlines():
        try:
            out.append(json.loads(l))
        except ValueError:
            pass
    return out

def 上批終點():
    r = _紀錄們()
    return r[-1]['新'] if r else None

def 待開(舊):
    新 = Q.短('HEAD')
    鏈們 = 鏈(Q.短(舊), 新)
    列 = 待批行()
    固定 = _固定對拍(列, 新)
    out = []
    for r in 列:
        if r['已批']:
            continue
        c = next((x['commit'] for x in 鏈們 if x['commit'].startswith(r['commit']) or r['commit'].startswith(x['commit'])), None)
        c = c or (r['commit'] if r['commit'] in 固定 else None)
        if c and c not in [y for y, _ in out]:
            out.append((c, int(Q.git('log', '-1', '--format=%ct', c).strip())))
    return sorted(out, key=lambda x: x[1])

def _英文未量項(總):
    return [(i, 欄, 報) for i, s in enumerate(總['段']) for 欄 in ('英文', '英文整批') if 欄 in s for 報 in (s[欄],) if '錯誤' in 報 or not 報.get('尺')]

def _英文未量(總):
    return [f"段{總['段'][i]['段']} {欄}未量成：{報.get('錯誤') or '缺量尺'}" for i, 欄, 報 in _英文未量項(總)]

def _英文狀態(總):
    if _英文未量項(總):
        return '英文未量'
    return '英文已量' if any(('英文' in s or '英文整批' in s for s in 總['段'])) else '英文不適用'

def _預檢擋(總):
    各段 = [*(s.get(欄) or {} for s in 總['段'] for 欄 in ('英文', '英文整批')), 總.get('引擎') or {}]
    因 = [f"{預檢['段']} {預檢['版'][:8]} 鎖版預檢擋下（見 {預檢檔.name}）" for 段 in 各段 for 預檢 in 段.get('鎖版預檢', []) if not 預檢['通過']]
    因.extend(_英文未量(總))
    for 欄 in ('規則對拍', '固定規則對拍'):
        對拍 = 各段[-1].get(欄) or {}
        if 對拍.get('待審'):
            因.append(欄 + '待審 ' + '、'.join(對拍['待審']) + '（' + (對拍.get('退回卡') or 對拍.get('寫卡錯誤', '見批次紀錄')) + '）')
    return 因

def 需人看(總):
    因 = []
    因.extend(_預檢擋(總))
    for s in 總['段']:
        if s.get('未逐題數'):
            因.append(f"段{s['段']} {s['未逐題數']} 題的逐題重驗未獲允許，只留總數")
        for q, v in (s.get('外洩') or {}).items():
            因.append(f"段{s['段']} 狀態外洩嫌疑 {q}（整批 {v['整批']}、單題 {v['單題']}；{v.get('說', '沒定位')}）")
        for q, (c, 單) in s['元凶'].items():
            說 = (s.get('元凶說') or {}).get(q)
            if 單 is None or (not 單 and (not 說)):
                因.append(f"段{s['段']} {q} ← {c}（{說 or '段內前面有塊改同檔，可能兩塊互撞／中間跑不起來'}）")
        for q, v in (s.get('對→拒重驗') or {}).items():
            if '需人看' in v:
                因.append(f"段{s['段']} 對→拒 {q}：{v}")
        if s['變動'].get('錯值變'):
            因.append(f"段{s['段']} 標答可疑：錯值變 {s['變動']['錯值變']} 題（{'、'.join(s['例'].get('錯值變', []))}；兩版都錯、答案不同）")
    return 因

def 推播(說, 鍵):
    import subprocess
    try:
        r = subprocess.run([sys.executable, '-X', 'utf8', str(團隊 / '提醒.py'), '加', '--給', 'Claude', '--何時', time.strftime('%m-%d %H:%M'), '--說', 說[:900], '--急', '急', '--合併鍵', 鍵, '--開單人', '實驗小助手守候'], capture_output=True, text=True, errors='replace', timeout=60)
        return (r.stdout or r.stderr or '').strip()[:200]
    except Exception as e:
        return f'推播失敗：{e}'

def 寫等人(總, 因):
    批 = 總['批']
    行們 = 待修檔.read_text(encoding='utf-8').split('\n')
    放 = '；'.join((f"段{x['段']}（{x['種']}）{x['頭']}→{'→'.join(x['commits'])}" for x in 總['段']))
    拒對 = sum((x['變動'].get('拒→對', 0) for x in 總['段']))
    新行 = f"| 批{批} | {放} | 快驗 方言 分段累積疊加（實驗小助手 **守候**自己開的；逐段在 `實驗小助手紀錄.jsonl`） | {總['時間'][5:]} | **{總['秒']:.0f} 秒** | **{sum((x['新錯數'] for x in 總['段']))}** | {總.get('方言狀態', '方言已量' if 總['段'] else '方言不適用')}；{_英文狀態(總)}；**停、等人看**（待批行沒標）：{'；'.join(因)}；拒→對 {拒對}。看完：`實驗小助手.py 守候 放 {批}` |"
    i帳 = next((i for i, l in enumerate(行們) if l.startswith('### 批次記帳')))
    j = i帳 + 1
    while j < len(行們) and (not 行們[j].startswith('|')):
        j += 1
    while j < len(行們) and 行們[j].startswith('|'):
        j += 1
    行們[j:j] = [新行]
    待修檔.write_text('\n'.join(行們), encoding='utf-8')
    with open(等人檔, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'批': 批, '因': 因, '總': 總, '時間': time.strftime('%Y-%m-%d %H:%M'), '狀態': '等人'}, ensure_ascii=False) + '\n')

def 放(批):
    列 = [json.loads(l) for l in 等人檔.read_text(encoding='utf-8').splitlines() if l.strip()] if 等人檔.exists() else []
    x = next((r for r in reversed(列) if r['批'] == int(批) and r['狀態'] == '等人'), None)
    if x is None:
        raise SystemExit(f'等人檔裡沒有 批{批}（或已放）')
    if ((x['總'].get('引擎') or {}).get('規則對拍') or {}).get('待審'):
        raise SystemExit(f'批{批} 規則對拍尚待驗，請補齊後走原批次補驗')
    總 = _套英文補驗(x['總'])
    if _英文未量項(總):
        raise SystemExit(f'批{批} 英文未量成，請先補齊原批次英文量尺')
    寫(總, {}, 記帳行=False)
    x['狀態'] = '已放 ' + time.strftime('%m-%d %H:%M')
    等人檔.write_text(''.join((json.dumps(r, ensure_ascii=False) + '\n' for r in 列)), encoding='utf-8')
    print(f'批{批} 已放：待批行照原結果標了')

def _未結回條(輪):
    if not 分段回條檔.exists():
        return ''
    with 分段回條檔.open(encoding='utf-8') as f:
        已存 = sum((1 for l in f if l.endswith('\n') and f'"輪": "{輪}"' in l))
    return f'已保存 {已存} 筆方言分段回條，整批仍待驗。\n' if 已存 else ''

def _英文補驗紀錄():
    if not 英文補驗檔.exists():
        return {}
    版們 = {}
    for 行 in 英文補驗檔.read_text(encoding='utf-8').splitlines():
        try:
            r = json.loads(行)
            版們[r['批'], r['舊'], r['新']] = r
        except (ValueError, KeyError):
            continue
    return 版們

def _英文補驗加(總, **欄):
    with 英文補驗檔.open('a', encoding='utf-8') as f:
        f.write(json.dumps({**{k: 總[k] for k in ('批', '舊', '新')}, **欄}, ensure_ascii=False) + '\n')
        f.flush()
        os.fsync(f.fileno())

def _套英文補驗(總):
    from copy import deepcopy
    r = _英文補驗紀錄().get((總['批'], 總['舊'], 總['新']), {})
    if r.get('狀態', '').startswith('併入跨窗批') and r.get('來源狀態') == '跨窗已量無退步' and r.get('尺們'):
        結 = deepcopy(總)
        for i, 欄, _ in _英文未量項(總):
            結['段'][i][欄] = r['尺們'][0][2]
        結['英文狀態'] = _英文狀態(結)
        return 結
    if r.get('狀態') not in ('已量無退步', '跨窗已量無退步'):
        return 總
    結 = deepcopy(總)
    for i, 欄, 報 in r['尺們']:
        結['段'][i][欄] = 報
    結['英文狀態'] = _英文狀態(結)
    return 結

def _找英文待補(歷史, 已補):
    for 總 in reversed(歷史):
        項 = _英文未量項(總)
        if 項 and all((報.get('補驗') for _, _, 報 in 項)):
            鍵 = (總['批'], 總['舊'], 總['新'])
            if 鍵 not in 已補:
                return 總
            舊 = 已補[鍵]
            if 舊.get('狀態') == '未量' and (not 舊.get('跨窗已試')) and any((r.get('錯誤') == '快照跑不起來' for _, _, r in 舊.get('尺們', []))):
                return 總
    return None

def _補英文新端(總):
    尺們 = []
    with tempfile.TemporaryDirectory(prefix='小助手_補英文_') as 夾:
        for i, 欄, 報 in _英文未量項(總):
            鎖 = 報['補驗']
            結 = 英文段(鎖['舊'], 鎖['新'], 夾, 補驗=鎖)
            結.pop('快照兩臂', None)
            尺們.append([i, 欄, 結])
    狀態 = '未量' if any((not r.get('尺') or '錯誤' in r for _, _, r in 尺們)) else '已量有退步' if any((r.get('退步') for _, _, r in 尺們)) else '已量無退步'
    跨 = next((r['跨窗'] for _, _, r in 尺們 if r.get('跨窗', {}).get('跨窗')), None)
    if 跨 and 狀態 != '未量':
        狀態 = '跨窗' + 狀態
    elif any((r.get('跨窗') for _, _, r in 尺們)) and 狀態 == '未量':
        狀態 = '跨窗未量'
    _英文補驗加(總, 狀態=狀態, 尺們=尺們, 跨窗已試=True, **{'跨窗': 跨} if 跨 else {})
    if 跨:
        _併入跨窗批(總, 跨, 狀態, 尺們)
    return 狀態

def _併入跨窗批(總, 跨, 來源狀態=None, 尺們=None):
    實舊, 實新 = (跨['實量舊'], 跨['實量新'])
    已 = _英文補驗紀錄()
    for r in _紀錄們():
        if r['批'] == 總['批'] or (r['批'], r['舊'], r['新']) in 已 or (not _英文未量項(r)):
            continue
        try:
            蓋 = _祖(實舊, r['舊']) and _祖(r['新'], 實新)
        except (SystemExit, OSError):
            continue
        if 蓋:
            _英文補驗加(r, 狀態=f"併入跨窗批 {總['批']}", 跨窗批=總['批'], 實量舊=實舊, 實量新=實新, 來源狀態=來源狀態, 尺們=尺們)

def _開英文補驗(總):
    if str(團隊) not in sys.path:
        sys.path.insert(0, str(團隊))
    from 安全啟動 import 開
    _英文補驗加(總, 狀態='開始')
    h = 開([sys.executable, '-B', '-X', 'utf8', str(HERE / '實驗小助手.py'), '補英文', str(總['批'])], 出檔=守候批記, 逾時秒=4 * 3600, cwd=G, 排程=False, 追加=True)
    rc = h.等(丟例外=False)
    記 = _英文補驗紀錄()[總['批'], 總['舊'], 總['新']]
    狀態 = 記['狀態']
    if 狀態 == '開始':
        狀態 = f'未結 rc={rc}'
        _英文補驗加(總, 狀態=狀態)
    訊 = f"批{總['批']} 英文補驗：{狀態}（見 {英文補驗檔.name}）"
    if 記.get('跨窗'):
        跨 = 記['跨窗']
        訊 = f"批{總['批']} 英文跨窗量測：原區間 {跨['原舊']}→{跨['原新']} 有版本跑不起來（" + '、'.join((f"{x['版']} {x.get('型')}" for x in 跨['不可跑'])) + f"），改量 {跨['實量舊']}→{跨['實量新']}；狀態 {狀態}"
    _記帳行加(總['批'], 訊)
    _記(訊 + '；推播：' + 推播(訊, f"補英文{總['批']}"))

def _開一批(舊, 新):
    if str(團隊) not in sys.path:
        sys.path.insert(0, str(團隊))
    from 安全啟動 import 開
    from uuid import uuid4
    輪 = uuid4().hex
    前 = len(_紀錄們())
    with open(守候批記, 'a', encoding='utf-8') as f:
        f.write(f"\n===== {time.strftime('%Y-%m-%d %H:%M')} 跑 --舊={舊} =====\n")
    h = 開([sys.executable, '-B', '-X', 'utf8', str(HERE / '實驗小助手.py'), '跑', f'--舊={舊}', f'--新={新}', '--不寫帳', '--不等閒'], 出檔=守候批記, 逾時秒=4 * 3600, cwd=G, 排程=False, 追加=True, env={**os.environ, '實驗小助手批輪': 輪})
    _記(f'開批 pid {h.pid}（--舊={舊}；輸出 {守候批記.name}）')
    rc = h.等(丟例外=False)
    後 = _紀錄們()
    if len(後) <= 前:
        return (None, rc, _未結回條(輪) + h.輸出(尾=400))
    return (後[-1], rc, '')
未登記照開分 = 180
批估MB = 700

def 該開(舊, 張數=3, 等分=60):
    說們 = []
    新們 = 待開(舊)
    if not 新們:
        未登們 = 鏈(Q.短(舊), Q.短('HEAD'))
        if 未登們:
            時們 = [(x['commit'], x['時'] or int(Q.git('log', '-1', '--format=%ct', x['commit']).strip())) for x in 未登們]
            未登分 = (time.time() - min((t for _, t in 時們))) / 60
            if 未登分 >= 未登記照開分:
                說們.append(f'{舊}..HEAD 沒有新登記，但未登記程式提交 {len(時們)} 個、最舊等 {未登分:.0f} 分 → 照開')
                新們 = sorted(時們, key=lambda x: x[1])
            else:
                說們.append(f'{舊}..HEAD 沒有新登記；未登記程式提交 {len(時們)} 個、最舊等 {未登分:.0f} 分（未滿 {未登記照開分}），不開')
                return ([], 說們)
        if not 新們:
            說們.append(f'{舊}..HEAD 沒有新登記，不開')
            return ([], 說們)
    最舊分 = (time.time() - 新們[0][1]) / 60
    if len(新們) < 張數 and 最舊分 < 等分:
        說們.append(f"新登記 {len(新們)} 個（{'、'.join((c for c, _ in 新們))}），最舊等 {最舊分:.0f} 分，還不開")
        return ([], 說們)
    return (新們, 說們)

def 記憶體夠():
    if str(團隊) not in sys.path:
        sys.path.insert(0, str(團隊))
    import 記憶體排程 as M
    av = M.avail_mb()
    要 = M.直跑下限MB + 批估MB
    return (av >= 要, f'可用記憶體 {av:.0f} MB（開批要 ≥{要}＝保底 {M.直跑下限MB}＋批 {批估MB}）')

def _碼指紋():
    out = []
    for p in (Path(__file__).resolve(), Path(Q.__file__).resolve(), Path(__file__).resolve().with_name('事實表量測.py')):
        try:
            st = p.stat()
            out.append((str(p), st.st_mtime_ns, st.st_size))
        except OSError:
            out.append((str(p), None, None))
    return tuple(out)

def 乾跑(舊=None, 張數=3, 等分=60, 段上限=6):
    if (待補 := _找英文待補(_紀錄們(), _英文補驗紀錄())):
        夠, 記說 = 記憶體夠()
        print(f"批{待補['批']} 待補英文新端；{記說} → {('可開' if 夠 else '延到下輪')}")
        for _, _, 報 in _英文未量項(待補):
            鎖 = 報.get('補驗')
            if 鎖:
                舊候, 新候, 壞 = 跨窗計畫(鎖['舊'], 鎖['新'])
                if 舊候 != [Q.短(鎖['舊'])] or 新候 != [Q.短(鎖['新'])]:
                    print(f"  跨窗計畫：原 {Q.短(鎖['舊'])}→{Q.短(鎖['新'])}；改量 舊候 {舊候[:3]} × 新候 {新候[:3]}（帳上不可跑 {壞}）")
        return 1 if 夠 else 0
    舊 = 舊 or 上批終點()
    p = 守候中()
    print(f'守候 pid {p}' + ('' if p else '（沒在跑）') + f"；上批終點 {舊}；HEAD {Q.短('HEAD')}")
    if p and 守候鎖.exists():
        print('  守候鎖：' + 守候鎖.read_text(encoding='utf-8').strip())
    新們, 說們 = 該開(舊, 張數, 等分)
    for s in 說們:
        print('  ' + s)
    if not 新們:
        print('→ 這輪不開')
        return 0
    夠, 記說 = 記憶體夠()
    print(f"  {記說} → {('過' if 夠 else '不夠，守候會延到下輪')}")
    登記 = {r['commit']: r for r in 待批行()}
    段們 = 分段(鏈(Q.短(舊), Q.短('HEAD')), 登記, 段上限)
    print(f"→ 會開一批：{舊}→{Q.短('HEAD')}，{len(新們)} 個提交、{len(段們)} 段：")
    for i, s in enumerate(段們, 1):
        print(f"  段{i}（{s['種']}）：" + '、'.join((f'{c}（{str(d)[:40]}）' for c, d in zip(s['commits'], s['說']))))
    return len(段們)

def 守候一次(張數=3, 等分=60, 舊=None, 失敗=None):
    try:
        import 事實表量測 as _事
        _說 = _事.tick(_記)
        if '沒事' not in _說:
            _記(_說)
    except Exception as e:
        _記(f'事實表量測 tick 例外 {type(e).__name__}: {str(e)[:120]}')
    if (HERE / '實驗小助手_舊路停.txt').exists():
        return (False, 失敗)
    舊 = 舊 or 上批終點()
    if not 舊:
        _記('沒有上一批終點（實驗小助手紀錄.jsonl 空），要給 --舊=')
        return (False, 失敗)
    if (總 := _找英文待補(_紀錄們(), _英文補驗紀錄())):
        夠, 記說 = 記憶體夠()
        if not 夠:
            _記(f"批{總['批']} 待補英文；{記說}，延到下輪")
            return (False, 失敗)
        _開英文補驗(總)
        return (True, 失敗)
    新們, 說們 = 該開(舊, 張數, 等分)
    for s in 說們:
        _記(s)
    if not 新們:
        return (False, 失敗)
    最舊分 = (time.time() - 新們[0][1]) / 60
    夠, 記說 = 記憶體夠()
    if not 夠:
        _記(f'該開批但{記說}，延到下輪（不算失敗）')
        return (False, 失敗)
    頭 = Q.短('HEAD')
    if 失敗 == (舊, 頭):
        _記(f'{舊}→{頭} 上次跑不起來、已推播，HEAD 沒動不重試')
        return (False, 失敗)
    _記(f'開一批：{舊}→{頭}（新登記 {len(新們)} 個、最舊等 {最舊分:.0f} 分）')
    總, rc, 尾 = _開一批(舊, 頭)
    if 總 is None:
        if rc in (3221225786, -1073741510) and 失敗 != ('中斷', 舊):
            _記('被中斷（rc=0xC000013A），推播：' + 推播(f'實驗小助手守候：批次 {舊}→{頭} 被中斷（rc=0xC000013A，非程式錯），下一輪自動重排一次', f'守候中斷{舊}'))
            return (True, ('中斷', 舊))
        _記(f'跑不起來 rc={rc}，推播：' + 推播(f'實驗小助手守候：批次 {舊}→{頭} 跑不起來（rc={rc}）。輸出尾：{尾[:500]}', f'守候跑不起來{舊}'))
        return (True, (舊, 頭))
    因 = 需人看(總)
    if 因:
        寫等人(總, 因)
        _記(f"批{總['批']} 判不了 {len(因)} 件 → 停、等人看；推播：" + 推播(f"實驗小助手守候 批{總['批']} {總['舊']}→{總['新']} 停、等人看：{'；'.join(因)}。看完 `實驗小助手.py 守候 放 {總['批']}`；其他批照常", f"守候批{總['批']}"))
    else:
        寫(總, {})
        印(總)
        _引 = 總.get('引擎')
        _引說 = '' if _引 is None else '；引擎未量成，整批待補驗' if '錯誤' in _引 else '；引擎退步' if _引.get('退步') else ''
        _記(f"批{總['批']} {總['舊']}→{總['新']} 寫帳完（{('分段通過' if all((s['通過'] for s in 總['段'])) else '有退回')}{_引說}）")
    if not 總['段']:
        return (True, None)
    if 守門帳開:
        _記(f"批{總['批']} 收工 → 守門觸發帳：" + 批後守門帳(總['批']))
    if '--不要倉鼠回歸' not in sys.argv:
        try:
            import subprocess
            回歸 = HERE.parents[2] / '倉鼠' / '詞層' / '只問未知回歸.py'
            r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(回歸), '--who=守候倉鼠回歸', '--樣本=200'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=40 * 60, cwd=str(回歸.parent))
            if r.returncode == 0:
                說 = '倉鼠回歸 0 退步'
            elif r.returncode == 1:
                說 = '倉鼠回歸 有退步：' + (r.stdout.strip().splitlines() or [''])[-1][:200]
                推播(f"實驗小助手守候 批{總['批']} 倉鼠只問未知回歸有 對→拒／對→錯：{r.stdout[-400:]}", f"倉鼠回歸{總['批']}")
            else:
                說 = f'倉鼠回歸 沒跑成（rc={r.returncode}）'
            _記帳行加(總['批'], 說)
            _記(f"批{總['批']} 收工 → {說}")
        except Exception as e:
            _記(f"批{總['批']} 倉鼠回歸 例外 {type(e).__name__}")
    if '--不要自學檢' not in sys.argv:
        try:
            _記(f"批{總['批']} 收工 → " + 每日自學檢(總['批']))
        except Exception as e:
            _記(f"批{總['批']} 自學檢 例外 {type(e).__name__}")
    if '--不要訂正重驗' not in sys.argv:
        try:
            import subprocess
            r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(團隊 / 'GPT訂正重吃.py'), '每日重驗'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30 * 60, cwd=str(團隊), creationflags=134217728)
            _記(f"批{總['批']} 收工 → " + (r.stdout.strip().splitlines() or [f'訂正每日重驗 rc={r.returncode}'])[-1][:300])
        except Exception as e:
            _記(f"批{總['批']} 訂正每日重驗 例外 {type(e).__name__}")
    try:
        import subprocess
        待辦夾 = HERE.parents[3] / '待辦'
        subprocess.run([sys.executable, '-B', str(待辦夾 / '待辦.py'), '做', '359', f"守候自動：批{總['批']} {總['舊']}→{總['新']} 收工（{('停等人' if 因 else '寫帳完')}）"], capture_output=True, timeout=60, cwd=str(待辦夾))
    except Exception:
        pass
    return (True, None)

def 每日自學檢(批):
    import os, subprocess
    外池檔 = G / '英文階梯' / '外池.py'
    紀錄 = G / '英文階梯' / '自學檢紀錄.jsonl'
    sys.path.insert(0, str(G / '英文階梯'))
    import 外池 as _W
    if _W.自學檢今天跑過():
        return '自學檢 今天跑過'
    預檢, 磁碟 = _鎖前('HEAD', '每日自學檢', 外池檔, '自學檢')
    if not 預檢['通過']:
        return '自學檢 鎖版預檢擋下：' + '；'.join(預檢['問題'])
    env = dict(os.environ, 自學檢紀錄檔=str(紀錄), 鎖版磁碟=磁碟, PYTHONIOENCODING='utf-8')
    r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(團隊 / '鎖版跑.py'), f"--版={預檢['版']}", '英文階梯/外池.py', '自學檢'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=90 * 60, cwd=str(G), env=env)
    尾 = [l for l in r.stdout.splitlines() if l.startswith(('  [', '自學檢：'))]
    if r.returncode == 0:
        return '自學檢 0 變差'
    if r.returncode == 1 and 尾:
        說 = '；'.join(尾[-6:])[:600]
        推播(f'實驗小助手守候 批{批} 每日自學檢：自學規則開了反而變差（對→拒／對→錯／拒→錯）＋元凶規則：{說}。看 英文階梯\\自學檢紀錄.jsonl，停用或收窄那條', f"自學檢{time.strftime('%m%d')}")
        return '自學檢 有變差：' + 尾[-1]
    return f'自學檢 沒跑成（rc={r.returncode}）{(r.stdout + r.stderr)[-200:]}'
守門帳開 = '--不要守門帳' not in sys.argv
守門帳歷史 = HERE / '實驗小助手_守門帳.jsonl'

def _記帳行加(批, 字):
    行們 = 待修檔.read_text(encoding='utf-8').split('\n')
    i帳 = next((i for i, l in enumerate(行們) if l.startswith('### 批次記帳')), None)
    if i帳 is None:
        return False
    for j in range(len(行們) - 1, i帳, -1):
        if 行們[j].startswith(f'| 批{批} |') and 行們[j].rstrip().endswith('|'):
            行們[j] = 行們[j].rstrip()[:-1].rstrip() + f'；{字} |'
            待修檔.write_text('\n'.join(行們), encoding='utf-8')
            return True
    return False

def 守門帳未啟動(開始, 夾=None):
    log = Path(夾 or HERE / '.守門帳') / '現行.log'
    try:
        return log.stat().st_mtime < 開始 - 2
    except OSError:
        return True

def 批後守門帳(批):
    if str(團隊) not in sys.path:
        sys.path.insert(0, str(團隊))
    import 安全啟動
    摘 = HERE / '.守門帳' / '摘要.json'
    摘.parent.mkdir(exist_ok=True)
    開始 = time.time()
    try:
        rc, 文 = 安全啟動.跑([sys.executable, '-B', '-X', 'utf8', str(HERE / '守門觸發帳.py')], HERE / '.守門帳' / '守候呼叫.log', 3 * 60 * 60, cwd=G, 排程=False)
    except Exception as e:
        rc, 文 = (f'例外 {type(e).__name__}', str(e))
    try:
        d = json.loads(摘.read_text(encoding='utf-8'))
    except Exception:
        d = None
    if rc or d is None or d.get('時間', 0) < 開始:
        if 守門帳未啟動(開始):
            說 = f'守門帳 未啟動（排程延後，rc={rc}；下批再補，不拿舊數）'
            _記帳行加(批, 說)
            return 說
        說 = f'守門帳 執行失敗（rc={rc}；不拿舊數）'
        _記帳行加(批, 說)
        return 說 + '；推播：' + 推播(f'實驗小助手守候 批{批} 收工後 守門觸發帳 執行失敗（rc={rc}）。輸出尾：{str(文)[-300:]}', f'守門帳壞{批}')
    錯, 對 = (d['拒→錯'], d['拒→對'])
    前 = None
    if 守門帳歷史.exists():
        列 = [json.loads(l) for l in 守門帳歷史.read_text(encoding='utf-8').splitlines() if l.strip()]
        前 = 列[-1] if 列 else None
    with open(守門帳歷史, 'a', encoding='utf-8') as f:
        f.write(json.dumps({'批': 批, '時間': time.strftime('%Y-%m-%d %H:%M'), '版': d.get('版'), '拒→錯': 錯, '拒→對': 對, '指紋差': d.get('指紋差')}, ensure_ascii=False) + '\n')
    增錯 = sorted(set(錯) - set(前['拒→錯'])) if 前 else []
    增對 = sorted(set(對) - set(前['拒→對'])) if 前 else []
    說 = f'守門帳 拒→錯 {len(錯)}' + (f"（前次 {len(前['拒→錯'])}）" if 前 else '') + f'、誤擋好答案 {len(對)}' + (f"（前次 {len(前['拒→對'])}）" if 前 else '')
    if d.get('指紋差'):
        說 += '（兩臂間程式有變，數可能含時差）'
    _記帳行加(批, 說)
    if 前 and (len(錯) > len(前['拒→錯']) or len(對) > len(前['拒→對'])):
        return 說 + '；增加 → 推播：' + 推播(f"實驗小助手守候 批{批} 守門觸發帳 變多：{說}。新增 拒→錯 {'、'.join(增錯) or '無'}；新增 誤擋 {'、'.join(增對) or '無'}。看 分層\\守門觸發帳.md 第 5、6 節，派 A1（守門）／A2／A3", f'守門帳增{批}')
    return 說

def _心跳(秒):
    try:
        import os
        try:
            st = json.loads((HERE / '實驗小助手_事實表狀態.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            st = {}
        跑 = st.get('跑中') or {}
        行 = f"{time.strftime('%m-%d %H:%M')} 心跳 pid {os.getpid()} 這輪 {秒:.0f} 秒｜事實表：跑中 {(str(跑.get('類')) + ' ' + str(跑.get('參'))[:8] if 跑 else '無')}、最後看過HEAD {str(st.get('最後看過HEAD'))[:8]}、最後全尺通過版 {str(st.get('最後全尺通過版'))[:8]}\n"
        with open(守候記, 'a', encoding='utf-8') as f:
            f.write(行)
    except Exception:
        pass

def 守候(每分=10, 張數=3, 等分=60, 舊=None, 一輪=False):
    import os
    舊pid = 守候中()
    if 舊pid and 舊pid != os.getpid():
        print(f'已有 守候 在跑（pid {舊pid}），不重開')
        return
    守候鎖.write_text(f"{os.getpid()} {time.strftime('%Y-%m-%d %H:%M')}", encoding='utf-8')
    try:
        守候停檔.unlink()
    except OSError:
        pass
    _記(f'守候開始 pid {os.getpid()}：每 {每分} 分看一次；新登記 ≥{張數} 個或最舊等 ≥{等分} 分就開批')
    失敗 = None
    指紋 = _碼指紋()
    try:
        while True:
            if 守候停檔.exists():
                _記('收到 守候 --停，結束')
                return
            if not 一輪 and _碼指紋() != 指紋:
                try:
                    for p, _, _ in _碼指紋():
                        compile(Path(p).read_text(encoding='utf-8'), p, 'exec')
                except (OSError, SyntaxError, ValueError) as e:
                    _記(f'原始碼改了但編不過（{type(e).__name__}: {e}），先用舊碼守著')
                    指紋 = _碼指紋()
                    continue
                參 = [x for x in sys.argv[2:] if x not in ('--背景', '--一輪') and (not x.startswith('--舊='))]
                try:
                    守候鎖.unlink()
                except OSError:
                    pass
                _記('原始碼改了（實驗小助手.py／快驗.py）→ 交棒：' + 背景守候(參))
                return
            _輪始 = time.time()
            try:
                開了, 失敗 = 守候一次(張數, 等分, 舊, 失敗)
            except Exception:
                import traceback
                開了 = False
                _記('這輪出錯：\n' + traceback.format_exc()[-1500:])
            _心跳(time.time() - _輪始)
            舊 = None
            if 一輪 and 開了:
                _記('--一輪：開過一批，結束')
                return
            到 = time.time() + 每分 * 60
            while time.time() < 到 and (not 守候停檔.exists()):
                time.sleep(10)
    finally:
        try:
            if 守候鎖.read_text(encoding='utf-8').split()[0] == str(os.getpid()):
                守候鎖.unlink()
        except OSError:
            pass

def 背景守候(參=()):
    import subprocess
    舊 = 守候中()
    if 舊:
        return f'已有 守候 在跑（pid {舊}）'
    旗 = 134217728 | 512
    cmd = [sys.executable, '-B', '-X', 'utf8', str(HERE / '實驗小助手.py'), '守候'] + list(參)
    out = open(守候記, 'a', encoding='utf-8')
    env = {k: v for k, v in __import__('os').environ.items() if k != 'MEMSCHED_HELD'}
    for 加 in (16777216, 0):
        try:
            p = subprocess.Popen(cmd, cwd=str(G), stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=旗 | 加, close_fds=True, env=env)
            return f'已開 守候（pid {p.pid}；紀錄 {守候記.name}）'
        except OSError:
            continue
    return '守候 開不起來'
if __name__ == '__main__':
    a = sys.argv[1:]
    kv = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in a if x.startswith('--') and '=' in x}
    if a[:1] == ['引擎規則快照']:
        必 = ('--版', '--規則觀察', '--規則尺', '--規則口徑')
        if not all((kv.get(k) for k in 必)):
            raise SystemExit('要給 --版=提交 --規則觀察=新檔.json --規則尺=開發半|外池 --規則口徑=SHA256')
        版, 檔, 尺, 口徑 = (kv[k] for k in 必)
        try:
            判檔 = 引擎快照(版, Path(檔).resolve().parent, 規則觀察=(檔, 尺, 口徑))
        except (OSError, ValueError) as e:
            raise SystemExit(str(e)) from None
        if 判檔 is None:
            raise SystemExit('沒有完整的同次觀察')
        print(f'引擎同次快照 {判檔}；逐題觀察 {Path(檔).resolve()}')
        sys.exit(0)
    if a[:1] == ['引擎增量對拍']:
        必 = ('--基準', '--影響清單', '--出')
        if not all((k in kv for k in 必)):
            raise SystemExit('要給 --基準=快照.json --影響清單=清單.json --出=RESULT.json')
        報 = 引擎增量對拍(*(kv[k] for k in 必))
        print(json.dumps(報, ensure_ascii=False))
        sys.exit(0 if 報['驗證'] == '通過' else 1)
    if a[:1] == ['守候']:
        if '--停' in a:
            守候停檔.write_text(time.strftime('%Y-%m-%d %H:%M'), encoding='utf-8')
            p = 守候中()
            print(f'已請 守候（pid {p}）停：最多 10 秒內結束；正在跑的那批跑完才停' if p else '沒有 守候 在跑（停檔已寫，下次開會先清掉）')
        elif a[1:2] == ['放'] and len(a) > 2:
            放(a[2])
        elif '--乾跑' in a:
            乾跑(kv.get('--舊'), int(kv.get('--張', 3)), int(kv.get('--等', 60)))
        elif '--狀態' in a:
            print('守候 pid', 守候中(), '；上批終點', 上批終點(), '；等人', [r['批'] for r in (json.loads(l) for l in (等人檔.read_text(encoding='utf-8').splitlines() if 等人檔.exists() else []) if l.strip()) if r['狀態'] == '等人'])
        elif '--背景' in a:
            print(背景守候([x for x in a[1:] if x != '--背景']))
        else:
            守候(int(kv.get('--每', 10)), int(kv.get('--張', 20)), int(kv.get('--等', 180)), kv.get('--舊'), '--一輪' in a)
        sys.exit(0)
    if a[:1] == ['補英文'] and len(a) == 2:
        待補 = next((r for r in reversed(_紀錄們()) if r['批'] == int(a[1])), None)
        if 待補 is None:
            raise SystemExit('找不到原批次')
        鍵 = (待補['批'], 待補['舊'], 待補['新'])
        if _英文補驗紀錄().get(鍵, {}).get('狀態') != '開始':
            raise SystemExit('只接受守候登記的英文補驗')
        Q.排程('實驗小助手', f'批{a[1]} 補英文新端', 700, 10)
        print(_補英文新端(待補))
        sys.exit(0)
    if a[:1] == ['事實表']:
        import 事實表量測 as _事
        sys.exit(_事.main(a[1:]))
    if a[:1] == ['診斷']:
        import 事實表診斷 as _診
        sys.exit(_診.main(a[1:]))
    if a[:1] == ['量速度']:
        Q.排程('實驗小助手', '實驗小助手 量速度', 700, 5)
        print(速度說(量速度(kv.get('--版', 'HEAD'))))
        sys.exit(0)
    if a[:1] == ['填目標']:
        if '--英文快照' in kv:
            _存英文('手動', json.loads(Path(kv['--英文快照']).read_text(encoding='utf-8')))
        print(填開發目標())
        sys.exit(0)
    if a[:1] == ['查待批']:
        if a[1:] == ['--暫存輸入']:
            資料 = json.load(sys.stdin)
            壞 = 查待批新行(新文字=資料['文'], 新行=set(資料['行']))
        else:
            壞 = 查待批新行()
        for i, 因, 頭 in 壞:
            print(f'✗ 逐題解待修.md 第 {i} 行：{因}：{頭}…')
        if 壞:
            print(正確格式)
        else:
            print('待批新行 都讀得出 commit')
        sys.exit(1 if 壞 else 0)
    if a[:1] == ['看']:
        列 = 待批行()
        未 = [r for r in 列 if not r['已批']]
        print(f'待批表 {len(列)} 行，未標批 {len(未)}：')
        for r in 未:
            print(f"  {r['commit']}\u3000{r['線長']}\u3000{條件不明(r) or '條件清楚'}")
        if '--舊' in kv:
            登記 = {r['commit']: r for r in 列}
            ch = 鏈(Q.短(kv['--舊']), Q.短(kv.get('--新', 'HEAD')))
            for i, s in enumerate(分段(ch, 登記, int(kv.get('--段上限', 6)))):
                print(f"  段{i + 1}（{s['種']}）：" + '、'.join((f'{c}（{d}）' for c, d in zip(s['commits'], s['說']))))
    elif a[:1] == ['跑']:
        if '--舊' not in kv:
            raise SystemExit('要給 --舊=<上一批的終點 commit>')
        import os
        from 服務量測 import 自學連線檔
        if (_自學 := 自學連線檔('實驗小助手')):
            os.environ.setdefault('引擎服務連線檔', _自學)
        Q.排程('實驗小助手', '實驗小助手 批次快驗 ' + kv['--舊'] + '→' + kv.get('--新', 'HEAD'), 700, 10)
        總 = 跑(kv['--舊'], kv.get('--新', 'HEAD'), int(kv.get('--段上限', 6)), '--不寫帳' not in a, '--不查外洩' not in a)
        sys.exit(0 if 總 is None or all((s['通過'] for s in 總['段'])) else 1)
    elif a[:1] == ['外洩'] and len(a) > 1:
        Q.排程('實驗小助手', '實驗小助手 外洩定位 ' + a[1], 400, 15)
        r = 外洩(a[1], kv.get('--版', 'HEAD'))
        print(json.dumps({k: v for k, v in r.items() if k != '步'}, ensure_ascii=False))
    else:
        print(__doc__)
