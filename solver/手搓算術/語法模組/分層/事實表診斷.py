# -*- coding: utf-8 -*-
import collections
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
預設帳 = '__internal__/m74帳.jsonl'
紀錄夾 = Path('__internal__/診斷紀錄')

def _環境():
    os.chdir(MOD)
    for p in (str(MOD), str(MOD / '工具')):
        if p not in sys.path:
            sys.path.insert(0, p)
    os.environ.update({'結果沿用': '0', '引擎後備秒': '0', '指揮前置量測': '1'})

def _載模組(名, 路徑):
    s = importlib.util.spec_from_file_location(名, 路徑)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

def 讀帳(p):
    d = {}
    for l in open(p, encoding='utf-8'):
        if l.strip():
            r = json.loads(l)
            d[r['尺'], r['號']] = r
    return d

def _題們(帳):
    _環境()
    return _載模組('受影響題', MOD / '工具' / '受影響題.py').載題(帳)

def _找題(號們, 帳):
    題 = _題們(帳)
    由號 = {k[1]: (k, v) for k, v in 題.items()}
    return ([(h, 由號[h][1]) for h in 號們 if h in 由號], [h for h in 號們 if h not in 由號])

def 逐題比(帳A, 帳B, 只變=True):
    A, B = (讀帳(帳A), 讀帳(帳B))
    變 = collections.Counter()
    列 = []
    for k in sorted(set(A) | set(B), key=lambda x: (x[0], str(x[1]))):
        a = (A.get(k) or {}).get('事實表', {}).get('判')
        b = (B.get(k) or {}).get('事實表', {}).get('判')
        if a != b:
            變[k[0], a, b] += 1
            bb = (B.get(k) or {}).get('事實表', {})
            列.append({'尺': k[0], '號': k[1], '舊': a, '新': b, '答': bb.get('答'), '因': (bb.get('因') or '')[:80]})
    各尺 = {}
    for k, r in B.items():
        各尺.setdefault(k[0], collections.Counter())[r['事實表']['判']] += 1
    return {'變': 列, '變計': {f'{k[0]}:{k[1]}→{k[2]}': v for k, v in sorted(變.items(), key=str)}, '各尺': {k: dict(v) for k, v in 各尺.items()}}

def 拒因標籤(因):
    m = re.match('\\s*(【[^】]*】)', 因 or '')
    return m.group(1) if m else '（無標籤）'

def 拒因分群(帳, 樣們=None, 壞檔=None):
    帳們 = 讀帳(帳)
    題 = _題們(帳)
    由號 = {k[1]: v for k, v in 題.items()}
    壞 = {x['號']: x for x in json.load(open(壞檔, encoding='utf-8'))} if 壞檔 else {}
    群 = collections.defaultdict(list)
    for k, r in 帳們.items():
        e = r['事實表']
        if e['判'] != '拒':
            continue
        t = 由號.get(k[1], {})
        文 = t.get('文') or t.get('題') or ''
        項 = {'號': k[1], '標': t.get('標'), '尺': k[0], '因': (e.get('因') or '')[:90]}
        if k[1] in 壞:
            項['壞數'] = len(壞[k[1]]['壞'])
        if 樣們:
            for 名, p in 樣們.items():
                g = re.search(p, 文, re.I)
                if g:
                    項2 = dict(項, 句=文[max(0, g.start() - 5):g.end() + 30].replace('\n', ' '))
                    群[名].append(項2)
        else:
            群[拒因標籤(e.get('因'))].append(項)
    return dict(群)

def _起讀者(題文):
    _環境()
    import 指揮前置 as 指
    import 每句出事實 as M
    q = 指.題面正規化(題文)
    句們 = M._句們(q)
    讀 = M._讀者()
    讀.子類 = M._子類表(句們)
    讀.原文 = q
    讀.句們 = 句們
    讀.問年 = bool(re.search('(?i)\\bhow old\\b|\\bhow many years\\b[^?]*\\b(?:old|ages?|age)\\b', 句們[-1])) if 句們 else False
    return (M, 讀, q, 句們)

def _簿現況(讀):
    簿 = 讀.簿
    return {'物': dict(簿.物), '事實': [list(map(str, f)) for f in 簿.事實[:14]], '未接': sorted(getattr(讀, '未接', None) or [])}

def 讀簿(題文):
    M, 讀, q, 句們 = _起讀者(題文)
    壞 = None
    for i, s in enumerate(句們[:-1]):
        e = M._讀一句(讀, i, s)
        if e:
            壞 = (i, e)
            break
    import 世界事實 as W
    W.懸空接起始(讀)
    return {'正規化題': q, '句們': 句們, '身壞': 壞, '簿': _簿現況(讀)}

def 問因(題文, 末句=None):
    M, 讀, q, 句們 = _起讀者(題文)
    if 末句:
        句們[-1] = 末句
    壞 = None
    for i, s in enumerate(句們[:-1]):
        e = M._讀一句(讀, i, s)
        if e:
            壞 = (i, e)
            break
    import 世界事實 as W
    W.懸空接起始(讀)
    快 = M._簿快照(讀)
    out = {'末句': 句們[-1], '身壞': 壞, '問': str(M._問(讀, 句們[-1]))[:150], '各讀者': {}}
    M._簿還原(讀, 快)
    for 名, f in M._問讀者們():
        M._簿還原(讀, 快)
        try:
            r = f(讀, 句們[-1])
        except Exception as e:
            r = 'EXC ' + repr(e)
        out['各讀者'][名] = str(r)[:150]
    return out

def _版():
    try:
        return subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=str(MOD), capture_output=True, text=True, timeout=20).stdout.strip() or '?'
    except (OSError, subprocess.SubprocessError):
        return '?'

def _範圍(q, s, pos):
    while pos < len(q) and q[pos].isspace():
        pos += 1
    for t in (s, s.rstrip('.?!')):
        i = q.find(t, pos)
        if i >= 0 and i - pos < 40:
            return (i, i + len(t))
    return (pos, min(len(q), pos + len(s)))

def 診斷紀錄(題文, 號=None, 標=None, 版=None):
    M, 讀, q, 句們 = _起讀者(題文)
    步驟 = []
    pos = 0
    第一壞 = None
    for i, s in enumerate(句們[:-1]):
        前 = len(讀.簿.事實)
        e = M._讀一句(讀, i, s)
        起, 迄 = _範圍(q, s, pos)
        pos = 迄
        新增 = [list(map(str, f)) for f in 讀.簿.事實[前:前 + 6]]
        步驟.append({'序': i, '句': s, '原文範圍': [起, 迄], '是否提問': False, '讀結果': e or '讀成', '讀句源': (getattr(讀, '讀句源', {}) or {}).get(i), '新增事實': 新增})
        if e and 第一壞 is None:
            第一壞 = i
            break
    所求 = []
    if 第一壞 is None and 句們:
        import 世界事實 as W
        W.懸空接起始(讀)
        s = 句們[-1]
        e = M._讀問(讀, s)
        起, 迄 = _範圍(q, s, pos)
        步驟.append({'序': len(句們) - 1, '句': s, '原文範圍': [起, 迄], '是否提問': s.endswith('?'), '讀結果': e or '讀成', '讀句源': getattr(讀, '讀問源', None), '新增事實': []})
        所求 = [{'名': n, '角色': c.get('角色'), '文': c.get('文')} for n, c in 讀.簿.量角色.items() if str(c.get('角色', '')).startswith('所求')]
        if e:
            第一壞 = '問句'
    import 指揮前置 as 指
    r = 指.事實表答(題文)
    結果 = {'判': r.get('判'), '答': r.get('答'), '因': (r.get('因') or '')[:200]}
    預期 = {'標': 標}
    差 = ''
    if 標 is not None:
        if r.get('判') != '答':
            差 = f"標 {標}，得 拒（{結果['因'][:60]}）"
        else:
            try:
                同 = abs(float(r['答']) - float(標)) < 1e-06
            except (TypeError, ValueError):
                同 = str(r['答']).strip() == str(標).strip()
            差 = '' if 同 else f"標 {標}，得 {r['答']}"
            if not 同 and 第一壞 is None:
                第一壞 = '全讀成答錯'
    elif r.get('判') != '答':
        差 = f"得 拒（{結果['因'][:60]}）"
    備註 = None
    if r.get('判') == '答' and (not 差) and (第一壞 is not None):
        備註, 第一壞 = (f"每句出事實讀者沒讀成（{第一壞}），答案由別條路給（{r.get('來源') or r.get('類') or '?'}）", None)
    return {'版': 版 or _版(), '題號': 號, '題文': 題文, '正規化題': q, '步驟': 步驟, '所求': 所求, '第一個出錯步驟': 第一壞, '備註': 備註, '結果': 結果, '預期': 預期, '預期差異': 差, '時間': time.strftime('%Y-%m-%d %H:%M:%S')}

def 存紀錄(紀錄們, 檔=None):
    檔 = Path(檔) if 檔 else 紀錄夾 / f"{time.strftime('%Y%m%d')}.jsonl"
    檔.parent.mkdir(parents=True, exist_ok=True)
    with open(檔, 'a', encoding='utf-8', newline='\n') as f:
        for r in 紀錄們:
            f.write(json.dumps(r, ensure_ascii=False, default=str) + '\n')
    return 檔

def _neonv2():
    sys.path.insert(0, '__internal__/neon_v2')
    import neonv2 as N
    import 因果模擬 as CS
    吸 = next(MOD.rglob('吸附.jsonl'))
    R = N.SentenceAdhesionReader(N.AdhesionLexicon(吸, Path('__internal__/吸附_增量候選_1218.jsonl')))
    return lambda 文: N._run_with_causal_sim(R, CS, 文)

def 外部讀題器跑尺(讀題器, 帳, 出補題=None):
    _環境()
    f = _neonv2() if 讀題器 == 'neonv2' else getattr(__import__(讀題器.split(':')[0]), 讀題器.split(':')[1])
    題 = _題們(帳)
    舊帳 = 讀帳(帳)
    計 = collections.defaultdict(collections.Counter)
    錯, 補 = ([], [])
    for k, t in 題.items():
        標 = t.get('標')
        if 標 is None:
            continue
        try:
            判, 值, 因 = f(t['文'])
        except Exception:
            計[k[0]]['例外'] += 1
            continue
        if 判 != '答':
            計[k[0]]['拒'] += 1
            continue
        try:
            ok = abs(float(值) - float(標)) < 1e-06
        except (TypeError, ValueError):
            ok = False
        舊 = ((舊帳.get(k) or {}).get('事實表') or {}).get('判')
        if ok:
            計[k[0]]['對'] += 1
            if 舊 not in ('對', '錯'):
                計[k[0]]['對且帳沒答'] += 1
                補.append(list(k))
        else:
            計[k[0]]['錯'] += 1
            錯.append({'尺': k[0], '號': k[1], '得': str(值), '標': 標, '題': t['文'][:100]})
    if 出補題:
        Path(出補題).write_text(json.dumps(補, ensure_ascii=False), encoding='utf-8')
    return {'各尺': {k: dict(v) for k, v in 計.items()}, '錯例': 錯[:10], '補題數': len(補)}

def main(a):
    kv = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in a if x.startswith('--') and '=' in x}
    位 = [x for x in a if not x.startswith('--')]
    指 = 位[0] if 位 else ''
    帳 = kv.get('--帳', 預設帳)
    P = lambda o: print(json.dumps(o, ensure_ascii=False, indent=1))
    if 指 == '逐題比' and len(位) >= 3:
        r = 逐題比(位[1], 位[2])
        for x in r['變']:
            print(x['尺'], x['號'], x['舊'], '→', x['新'], x['答'], x['因'])
        print('—')
        P({'變計': r['變計'], '各尺': r['各尺']})
        return 0
    if 指 == '拒因分群':
        樣 = {}
        for x in a:
            if x.startswith('--樣='):
                n, _, p = x[5:].partition('=')
                樣[n] = p
        r = 拒因分群(帳, 樣 or None, kv.get('--壞檔'))
        最少 = int(kv.get('--最少', 1))
        for n, v in sorted(r.items(), key=lambda x: -len(x[1])):
            if len(v) >= 最少:
                print(f'== {n}  {len(v)} 題' + (f"（壞≤1：{sum((1 for x in v if x.get('壞數', 9) <= 1))}）" if any(('壞數' in x for x in v)) else ''))
                for x in v[:12]:
                    print('  ', x['號'], x['標'], x.get('壞數', ''), '|', x.get('句') or x['因'])
        return 0
    if 指 in ('簿', '問因', '紀錄'):
        if '--題' in kv:
            題們 = [(kv.get('--號', '題'), {'文': kv['--題'], '標': kv.get('--標')})]
        else:
            題們, 缺 = _找題([x for x in kv.get('--號', '').split(',') if x], 帳)
            if 缺:
                print('找不到題號：', 缺)
        out = []
        for 號, t in 題們:
            文 = t.get('文') or t.get('題')
            if 指 == '簿':
                print('==', 號, '標', t.get('標'))
                P(讀簿(文))
            elif 指 == '問因':
                print('==', 號, '標', t.get('標'))
                P(問因(文, kv.get('--末句')))
            else:
                out.append(診斷紀錄(文, 號, kv.get('--標') or t.get('標')))
        if 指 == '紀錄':
            for r in out:
                print(f"{r['題號']}｜第一個出錯步驟 {r['第一個出錯步驟']}｜{r['預期差異'] or '無差異'}")
            print('存到', 存紀錄(out, kv.get('--出')))
        return 0
    if 指 == '外尺':
        P(外部讀題器跑尺(kv.get('--讀題器', 'neonv2'), 帳, kv.get('--出補題')))
        return 0
    print(__doc__)
    return 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
