# -*- coding: utf-8 -*-
import collections
import contextlib
import ctypes
import io
import json
import os
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
團 = MOD.parents[1] / '團隊系統'
sys.path[:0] = [str(HERE), str(MOD)]
sys.path.append(str(團))
import 一題
import Space回歸 as S
import 爭議題
設 = json.loads((HERE / '舊題全掃_名單.json').read_text(encoding='utf-8'))
狀態檔 = HERE / '舊題全掃_狀態.json'
保護 = re.compile(設['保護'], re.I)
輸出欄 = set(設['輸出欄'])
_沒 = object()

def _中(q):
    return len(re.findall('[一-鿿]', q)) > len(re.findall('[A-Za-z]', q))

def _讀列(p):
    文 = p.read_text(encoding='utf-8-sig')
    if p.suffix == '.json':
        r = json.loads(文)
        return r if isinstance(r, list) else r.get('題') if isinstance(r.get('題'), list) else []
    列 = []
    for l in 文.splitlines():
        if l.strip():
            try:
                列.append(json.loads(l))
            except ValueError:
                pass
    return 列

def _標(d):
    for k in 設['標欄']:
        if k in d:
            return d[k]
    return _沒

def _卡拼題(卡):
    句們 = [m[1] for x in 卡 if isinstance(x, str) and (m := re.search('"(.+)"\\s*#\\d+\\s*$', x))]
    文 = ' '.join(dict.fromkeys(句們))
    return 文 if '?' in 文 or re.search('\\b(?:How|What|Find|Calculate)\\b', 文) else None

def 載(p, 特):
    if p.suffix == '.txt':
        out = []
        for r in S.讀題(str(p)):
            out.append({'題號': r['題號'].split('#')[-1], '題目': r['題目'], '標答': None if str(r['標答']).strip() in 設['拒標'] else str(r['標答'])})
        return (out, '' if out else '沒有 Answer: 標答')
    列 = [d for d in _讀列(p) if isinstance(d, (dict, list))]
    if not 列:
        return ([], '不是題目清單')
    if isinstance(列[0], list):
        列 = [{'題號': d[0], '題目': d[1], '標答': d[2]} for d in 列 if len(d) >= 3]
    if 輸出欄 & set(列[0]) and (not 特):
        return ([], '是跑題的輸出，不是題檔（欄：' + '、'.join(sorted(輸出欄 & set(列[0]))) + '）')
    out = []
    for i, d in enumerate(列, 1):
        if any((str(d.get(k)) != v for k, v in (特.get('只收') or {}).items())):
            continue
        q = next((d[k] for k in 設['題欄'] if isinstance(d.get(k), str) and (' ' in d[k] or _中(d[k]))), None) or (_卡拼題(d['卡']) if isinstance(d.get('卡'), list) else None)
        g = d.get(特['標欄'], _沒) if 特.get('標欄') else _標(d)
        if not q or g is _沒 or q.endswith('…'):
            continue
        if d.get('爭議') or str(g).startswith('爭議'):
            out.append({'題號': '爭議', '題目': ' '.join(q.split()), '標答': None, '爭議': True})
            continue
        拒 = bool(d.get('應拒') or d.get('該拒答') or d.get('should_reject')) or str(g).strip() in 設['拒標']
        if g is None and (not 拒):
            continue
        號 = str(next((d[k] for k in 設['號欄'] if d.get(k) not in (None, '')), i))
        if 保護.search(str(d.get('來源', '')) + ' ' + str(d.get('尺', ''))) and p.name not in 設['本機可跑'] or re.match('test-', 號):
            continue
        out.append({'題號': 號, '題目': ' '.join(q.split()), '標答': None if 拒 else str(g), '可接受': [str(x) for x in d.get('可接受') or []] if isinstance(d.get('可接受'), list) else []})
    return (S.套修正(out), '' if out else '找不到題欄或標答欄')

def 名單(大池=False, 只檔=None):
    收, 跳 = ([], [])
    們 = [p for 夾 in 設['夾'] for p in sorted((MOD / 夾).iterdir()) if p.is_file()] + [MOD / x for x in 設['另加']]
    for p in 們:
        名 = p.relative_to(MOD).as_posix().replace('分層/', '', 1)
        if p.suffix not in ('.jsonl', '.json', '.txt') or p.name.startswith(tuple(設['輸出開頭'])) or (只檔 and (not re.search(只檔, 名))):
            continue
        特 = 設['特別'].get(p.name, {})
        if 保護.search(p.name) or S.禁.search(p.name):
            跳.append((名, '保護題（沒打開）'))
        elif 特.get('跳過') or (特.get('大池') and (not 大池)):
            跳.append((名, 特.get('跳過') or '大池：' + 特['大池']))
        elif p.stat().st_size > 20000000.0:
            跳.append((名, '超過 20 MB'))
        else:
            題們, 因 = 載(p, 特)
            (收 if 題們 else 跳).append((名, 題們 or 因))
    return (收, 跳)

def _修正表():
    表 = {}
    for l in open(爭議題.帳, encoding='utf-8'):
        d = json.loads(l) if l.strip() else {}
        if d and d.get('類別') != '爭議':
            表[str(d['題號'])] = d
    return 表

def 併(收):
    表, 爭, 修 = ({}, set(), _修正表())
    for 名, 題們 in 收:
        for t in 題們:
            k = S._鍵(t['題目'])
            if t.get('爭議') or 爭議題.是(t['題號'], t['題目']):
                爭.add(k)
                continue
            m = 修.get(t['題號'])
            if m and str(m.get('原標答')) == str(t['標答']):
                t['標答'] = str(m['修正標答'])
            e = 表.setdefault(k, {'題': t['題目'], '標們': [], '處': []})
            e['處'].append(f"{名}｜{t['題號']}")
            if not any((x == t['標答'] or (x and t['標答'] and S._同(x, t['標答'])) for x, _ in e['標們'])):
                e['標們'].append((t['標答'], t.get('可接受') or []))
    for k in 爭:
        表.pop(k, None)
    return (表, len(爭))

def 判(答, 標, 可接受=()):
    if 標 is None:
        return '對' if 答 is None else '該拒卻答'
    if 答 is None:
        return '拒'
    return '對' if any((S._同(答, S.標答拆(x)[0]) for x in (標, *可接受))) else '錯'

def _等記憶體(低MB=1500):

    class M(ctypes.Structure):
        _fields_ = [('長', ctypes.c_ulong), ('載', ctypes.c_ulong)] + [(f'x{i}', ctypes.c_ulonglong) for i in range(7)]
    while True:
        m = M()
        m.長 = ctypes.sizeof(M)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        if m.x1 / 2 ** 20 >= 低MB:
            return
        print(f'記憶體剩 {m.x1 / 2 ** 20:.0f} MB，等 30 秒', flush=True)
        time.sleep(30)

def _跑(題, Z):
    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            r = Z.事實表答(題)
        except Exception as e:
            r = {'判': '拒', '因': f'【例外】{e!r}'}
    答 = r.get('答') if r.get('判') == '答' else None
    return {'answer': str(答) if isinstance(答, Fraction) else 答, 'column': r.get('答者') or Z.答者(r), 'reason': str(r.get('因') or '')[:300], 'source': str(r.get('來源') or '')[:200], 'unit': r.get('單位'), 'display': r.get('答顯示'), 'sentence': r.get('答句'), 'hw': '本機', 'lex': S.詞庫, '秒': round(time.time() - t0, 2)}

def 主(a):

    def 取(k, d=None):
        return a[a.index(k) + 1] if k in a else d
    全, 只有帳, 上限 = ('--全' in a, '--只有帳' in a, int(取('--前', 10 ** 9)))
    收, 跳 = 名單('--大池' in a, 取('--檔'))
    中文 = sum((_中(t['題目']) for _, 們 in 收 for t in 們))
    收 = [(名, [t for t in 們 if not _中(t['題目'])]) for 名, 們 in 收]
    收 = [(名, 們) for 名, 們 in 收 if 們]
    表, 爭 = 併(收)
    print(f'收 {len(收)} 檔 {sum((len(x) for _, x in 收))} 列，去重後 {len(表)} 題；爭議跳過 {爭} 題；跳過 {len(跳)} 檔；中文題 {中文} 列不掃（用 驗證.py 跑）')
    if '--名單' in a:
        for 名, x in 收:
            print(f'收\t{名}\t{len(x)}')
        for 名, 因 in 跳:
            print(f'跳\t{名}\t{因}')
        return 0
    狀 = json.loads(狀態檔.read_text(encoding='utf-8')) if 狀態檔.exists() else {'錯': [], '跑過': []}
    跑過, 上次錯 = (set(狀['跑過']), set(狀['錯']))
    選 = [k for k in 表 if 全 or 只有帳 or k in 上次錯 or (k[:10] not in 跑過)]
    if hasattr(ctypes, 'windll'):
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass(ctypes.c_void_p(k32.GetCurrentProcess()), 16384)
    帳庫 = 一題._查帳準備([])
    if not 帳庫:
        sys.exit('開不了結果帳（或有改行為的環境變數），不跑')
    c, 紋, 帳S, 重算 = 帳庫
    S.詞庫 = 帳S.詞庫
    出 = Path(取('--出') or f"__internal__/舊題全掃{('全' if 全 or 只有帳 else '快')}_{紋}.jsonl")
    出.parent.mkdir(parents=True, exist_ok=True)
    print(f"版本 {紋}；{('慢版' if 全 or 只有帳 else '快版')}選 {len(選)} 題 → {出}", flush=True)
    結, 缺 = ({}, [])
    for k in 選:
        x = 帳S.查帳(c, 紋, 表[k]['題'])
        if x:
            結[k] = x
        else:
            缺.append(k)
    print(f'帳裡直接回 {len(結)} 題，要跑 {len(缺)} 題', flush=True)
    待, t0, t1 = ([], time.time(), time.time())

    def 存():
        if 待 and 重算() != 紋:
            sys.exit('跑的途中程式被改過，沒存的這段不算；重下同一句')
        for k in 待:
            帳S.入帳(c, 紋, 表[k]['題'], dict(結[k], verdict={'該拒卻答': '錯'}.get(判(結[k]['answer'], *表[k]['標們'][0]), 判(結[k]['answer'], *表[k]['標們'][0])), gold=表[k]['標們'][0][0]))
        c.commit()
        待.clear()
    if 缺 and (not 只有帳):
        import 指揮前置 as Z
        for i, k in enumerate(缺[:上限], 1):
            if i % 20 == 1:
                _等記憶體()
            結[k] = _跑(表[k]['題'], Z)
            待.append(k)
            if time.time() - t1 > 120:
                存()
                t1 = time.time()
                print(f'  {i}/{len(缺)} 題，{t1 - t0:.0f} 秒', flush=True)
        存()
        print(f'實跑 {min(len(缺), 上限)} 題 {time.time() - t0:.0f} 秒', flush=True)
    c.close()
    計, 者計, 列 = (collections.Counter(), collections.defaultdict(collections.Counter), [])
    for k in 選:
        if k not in 結:
            continue
        x, e = (結[k], 表[k])
        答 = x.get('answer') if x.get('answer') not in ('', 'None') else None
        另收 = [y for 處 in e['處'] for y in 設['另收'].get(處.split('｜')[-1], ())]
        判們 = {'對'} if any((判(答, None if y == '拒' else y) == '對' for y in 另收)) else {判(答, g, 可) for g, 可 in e['標們']}
        果 = next(iter(判們)) if len(e['標們']) == 1 or (另收 and 判們 == {'對'}) else '標答互相矛盾' if 判們 & {'對', '拒'} else '錯'
        計[果] += 1
        者計[x.get('column') or '（沒記）'][果] += 1
        列.append({'鍵': k, '果': 果, '答': x.get('answer'), '標': [g if g is not None else '拒' for g, _ in e['標們']], '答者': x.get('column'), '題': e['題'], '處': e['處'], '因': x.get('reason'), '來源': x.get('source'), '秒': x.get('秒')})
    with open(出, 'w', encoding='utf-8', newline='\n') as f:
        for r in 列:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    for 果 in ('錯', '該拒卻答', '標答互相矛盾'):
        們 = [r for r in 列 if r['果'] == 果]
        print(f'\n== {果} {len(們)} 題（檔｜題號｜答｜標｜答者）')
        for r in 們[:int(取('--列', 60))]:
            另 = '（另 %d 處）' % (len(r['處']) - 1) if len(r['處']) > 1 else ''
            print('｜'.join((r['處'][0] + 另, str(r['答']), '／'.join(r['標']), str(r['答者']))))
    print('\n== 依答者')
    for 者, n in sorted(者計.items(), key=lambda x: -x[1]['錯'] - x[1]['該拒卻答']):
        print(f'{者}\t' + '／'.join((f'{k} {n[k]}' for k in ('對', '錯', '該拒卻答', '拒', '標答互相矛盾') if n[k])))
    print(f'\n合計 {len(列)} 題：' + '／'.join((f'{k} {計[k]}' for k in ('對', '錯', '該拒卻答', '拒', '標答互相矛盾'))) + (f'；還有 {len(選) - len(列)} 題沒跑' if len(選) > len(列) else ''))
    跑了, 錯了 = ({r['鍵'] for r in 列}, {r['鍵'] for r in 列 if r['果'] in ('錯', '該拒卻答')})
    狀 = {'時間': time.strftime('%m-%d %H:%M'), '版本': 紋, '錯': sorted(上次錯 - 跑了 | 錯了), '跑過': sorted(跑過 | {k[:10] for k in 跑了})}
    狀態檔.write_text(json.dumps(狀, ensure_ascii=False, indent=0), encoding='utf-8', newline='\n')
    return 1 if 計['錯'] else 0
if __name__ == '__main__':
    sys.exit(主(sys.argv[1:]))
