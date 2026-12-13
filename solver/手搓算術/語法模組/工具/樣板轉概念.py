# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import importlib
import json
import os
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
根 = HERE.parent
出夾 = 根 / '分層' / '樣板轉概念'
簽名檔 = 出夾 / '樣板簽名.jsonl'
題簽檔 = 出夾 / '題簽名.jsonl'
群檔 = 出夾 / '候選概念.json'
群報 = 出夾 / '候選概念.md'
線況檔 = 出夾 / '樣板線況.json'
GPT400 = 根 / '分層' / '螺旋語長成' / 'GPT開發池_抽樣.jsonl'
禁字 = ('保留', 'test', '驗收半', '盲測', '隨機驗收', '封存')
for _p in (HERE, 根, 根 / '造表線', 根.parents[1] / '團隊系統'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
_樣板RE = re.compile('（([^（）：]{1,24})：([^（）]*?) 樣板）')
_代號RE = re.compile('（((?:A1|A7|F2|G1|F1|讀英文)[一二三四五六七八九十百零〇兩\\d]+)\\s+([^：（）\\s]{1,14})[：）]')
_概念RE = re.compile('大修 概念觸發·[^：]*：(.+)）\\s*$', re.M)
_思考RE = re.compile('［思考迴圈］[^（\\n]*（工具：(.+)）\\s*$', re.M)

def 路線(r):
    字 = [str(x) for x in list(r.get('步驟') or ()) + list((r.get('讀解') or {}).get('過程', ()))]
    字 = [x for x in 字 if not x.startswith('［倉鼠雙算］')]
    全 = '\n'.join(字)
    m = _概念RE.findall(全)
    if m:
        return '概念:' + m[-1].strip()
    路 = str(r.get('路') or '拒')
    if '造表線' in 路:
        return '樹'
    m = _樣板RE.findall(全)
    if m:
        a, b = m[-1]
        return f'樣板:{a.strip()}：{b.strip()}'
    m = _代號RE.findall(全)
    if m:
        return f'樣板:{m[-1][0]} {m[-1][1]}'
    m = _思考RE.findall(全)
    if m:
        return '思考迴圈:' + m[-1].strip()
    觸 = [str(x)[5:].split()[0] for x in r.get('觸發') or () if str(x).startswith('基本讀法 ')]
    if 觸:
        return '基本讀法·' + 觸[-1]
    for 前 in ('單價表', '事件框架', '短句'):
        if any((x.startswith(前) for x in 字)):
            return '讀法·' + 前
    return 路
_字組 = None

def _字組表():
    global _字組
    if _字組 is None:
        表 = json.loads((根 / '介面' / '組塊表.json').read_text(encoding='utf-8'))
        out = []
        for 名, v in (表.get('字組') or {}).items():
            if not isinstance(v, dict) or str(v.get('核心詞', '')).startswith('結構'):
                continue
            字們 = [re.escape(w) for w in v.get('字') or () if isinstance(w, str) and w.strip()]
            字們 += [w for w in v.get('式') or () if isinstance(w, str)]
            if 字們:
                out.append((re.compile('(?<![\\w])(?:' + '|'.join(字們) + ')(?![\\w])', re.I), str(v.get('核心詞'))))
        for 名, 說 in (表.get('描述詞') or {}).items():
            字們 = [re.escape(w) for w in 說 if isinstance(w, str)]
            if 字們:
                out.append((re.compile('(?<![\\w])(?:' + '|'.join(字們) + ')(?![\\w])', re.I), '描述·' + 名))
        _字組 = out
    return _字組

def _動向(q, 要詞=False):
    try:
        import 動向字典 as D
        from nltk.corpus import wordnet as wn
    except Exception:
        return ({}, []) if 要詞 else {}
    計 = collections.Counter()
    詞 = []
    for w in set(re.findall('[A-Za-z]+', q)):
        if w[0].isupper():
            continue
        L = wn.morphy(w.lower(), 'v')
        if not L:
            continue
        try:
            方, _ = D.查(L)
        except Exception:
            continue
        if 方 in ('+', '-'):
            計['得' if 方 == '+' else '失'] += 1
            詞.append(L)
    return (dict(計), sorted(詞)) if 要詞 else dict(計)

def 題維度(q, 索引列=None):
    標籤 = (索引列 or {}).get('概念', ())
    框核 = sorted((t for t in 標籤 if t.startswith(('框:', '核:'))))
    節 = sorted((t for t in 標籤 if t.startswith('節:')))
    字核 = sorted({核 for 正, 核 in _字組表() if 正.search(q)})
    動, 動詞 = _動向(q, 要詞=True)
    return {'框核': 框核, '節': 節, '字核': 字核, '動向': 動, '動詞': 動詞}

def 骨架(q, 標):
    try:
        import 同構偵測 as S
        from 算式求值 import 逆推
        樹 = 逆推(q, 標) if 標 not in (None, '', '拒') else None
        return (S.骨架(樹) if 樹 else None, 樹)
    except Exception:
        return (None, None)

def 換數字(q, 樹):
    from 算式求值 import 求值
    if not 樹:
        return None
    葉 = []

    def 收(n):
        if n[0] == 'atom':
            葉.append(n[1])
        else:
            for x in n[1]:
                收(x)
    收(樹)
    if not 葉 or not all((re.fullmatch('\\d+', str(a)) for a in 葉)):
        return None
    原 = 求值(樹)
    偏 = (1, 2, 4, 8, 16, 32, 64, 128)
    for k in (1, 2, 3, 5):
        對照 = {a: str(int(a) + k * 偏[i % len(偏)]) for i, a in enumerate(dict.fromkeys(葉))}

        def 換(n):
            return ('atom', 對照.get(n[1], n[1])) if n[0] == 'atom' else (n[0], [換(x) for x in n[1]])
        v = 求值(換(樹))
        if v is None or v <= 0 or v.denominator != 1 or (v == 原):
            continue
        新 = q
        for a, b in sorted(對照.items(), key=lambda x: -len(x[0])):
            新 = re.sub(f'(?<![\\d.]){re.escape(a)}(?![\\d.])', b, 新, count=1)
        return (新, str(v))
    return None

def _讀jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding='utf-8').splitlines() if l.strip()]

def 取題(數=300, 種子=1, 加GPT400=True):
    import 抽樣
    題們 = {r['k']: r for r in 抽樣.抽(數=數, 種子=種子)}
    if 加GPT400 and GPT400.exists():
        for r in _讀jsonl(GPT400):
            題們.setdefault(r['k'], r)
    out = [r for r in 題們.values() if r.get('文') and (not any((w in str(r.get('池', '')) + str(r.get('k', '')) for w in 禁字)))]
    return out

def _索引():
    p = 根 / '題庫分類' / '索引.jsonl'
    return {d['k']: d for d in _讀jsonl(p)} if p.exists() else {}

def 跑引擎(題們, 不等=False, 印=print, 沿用=False):
    import 補規則 as B
    指 = B.版指紋()
    p = B.快取夾 / f'樣板轉概念_{指[:16]}.jsonl'
    if 沿用 and (not p.exists()):
        舊 = sorted(B.快取夾.glob('樣板轉概念_*.jsonl'), key=lambda x: x.stat().st_mtime)
        if 舊:
            p = 舊[-1]
            指 = p.stem.split('_', 1)[1]
            印(f'（沿用最近盤點快取 版 {指[:8]}；要最新版請先跑 盤點）')
            題們 = [x for x in 題們]
    快 = {}
    if p.exists():
        for l in p.read_text(encoding='utf-8').splitlines():
            if l.strip():
                d = json.loads(l)
                快[d['k']] = d['v']
    缺 = [x for x in 題們 if B._題指(x['文']) not in 快]
    if 缺 and 沿用:
        題們 = [x for x in 題們 if B._題指(x['文']) in 快]
        缺 = []
    if 缺:
        from 排程守門 import 守門
        if 不等:
            sys.argv.append('--不等')
        守門('樣板轉概念', f'樣板轉概念 盤點 {len(缺)} 題（版 {指[:8]}）', mb=700, 分=max(5, len(缺) // 20))
        os.chdir(根)
        t0 = time.time()
        p.parent.mkdir(parents=True, exist_ok=True)
        for i, x in enumerate(缺, 1):
            try:
                r, _ = B.解一題(x['文'], 取讀解=True)
                v = {'答': None if r.get('答') is None else str(r['答']), '欄': r.get('欄'), '路線': 路線(r)}
            except Exception as e:
                v = {'答': None, '欄': '例外', '路線': f'例外:{type(e).__name__}'}
            k = B._題指(x['文'])
            快[k] = v
            with open(p, 'a', encoding='utf-8') as f:
                f.write(json.dumps({'k': k, 'v': v}, ensure_ascii=False) + '\n')
            if i % 50 == 0:
                印(f'  …{i}/{len(缺)}（{time.time() - t0:.0f}s）')
    for x in 題們:
        x.update(快[B._題指(x['文'])])
        x['判'] = B.外判(x['答'], x.get('標')) if x.get('標') is not None else '—'
    return (題們, 指)
狀態們 = ('待概念化', '已退役', '真長尾')

def 讀線況():
    return json.loads(線況檔.read_text(encoding='utf-8')) if 線況檔.exists() else {}

def 寫線況(d):
    出夾.mkdir(parents=True, exist_ok=True)
    線況檔.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')

def _是樣板(名):
    return not 名.startswith(('概念:', '樹', '拒', '例外'))

def 盤點(數=300, 種子=1, 加GPT400=True, 不等=False):
    題們 = 取題(數, 種子, 加GPT400)
    print(f'題 {len(題們)}（抽樣 {數}／種子 {種子}' + ('＋GPT開發池400' if 加GPT400 else '') + '）')
    題們, 指 = 跑引擎(題們, 不等)
    索 = _索引()
    出夾.mkdir(parents=True, exist_ok=True)
    逐 = []
    for x in 題們:
        if x['欄'] != '主':
            continue
        sk, _ = 骨架(x['文'], x.get('標'))
        維 = 題維度(x['文'], 索.get(x['k']))
        逐.append({'k': x['k'], '路線': x['路線'], '判': x['判'], '答': x['答'], '標': x.get('標'), '骨架': sk, **維})
    題簽檔.write_text(''.join((json.dumps(d, ensure_ascii=False) + '\n' for d in 逐)), encoding='utf-8')
    況 = 讀線況()
    組 = collections.defaultdict(list)
    for d in 逐:
        組[d['路線']].append(d)
    行們 = []
    for 名, ds in sorted(組.items(), key=lambda x: -len(x[1])):
        n = len(ds)
        簽 = collections.Counter(((d['骨架'] or '（逆推不到）', '｜'.join(d['框核']) or '（無框核）') for d in ds))
        字核 = collections.Counter((c for d in ds for c in d['字核']))
        動 = collections.Counter()
        for d in ds:
            動.update(d['動向'])
        狀 = 況.get(名, {}).get('狀態') or ('待概念化' if _是樣板(名) else '—')
        行們.append({'路線': 名, '樣板': _是樣板(名), '命中': n, '對': sum((d['判'] == '對' for d in ds)), '錯': sum((d['判'] == '錯' for d in ds)), '簽名': [{'骨架': a, '框核': b, '題數': c} for (a, b), c in 簽.most_common(3)], '字核': [k for k, c in 字核.most_common() if c >= max(1, n // 2)], '動向': dict(動), '狀態': 狀, **{k: v for k, v in 況.get(名, {}).items() if k != '狀態'}})
    簽名檔.write_text(''.join((json.dumps(d, ensure_ascii=False) + '\n' for d in 行們)), encoding='utf-8')
    樣 = [d for d in 行們 if d['樣板']]
    print(f"版 {指[:8]}：主答 {len(逐)} 題、{len(行們)} 條路線（樣板線 {len(樣)} 條、命中 {sum((d['命中'] for d in 樣))} 題）→ {簽名檔.relative_to(根)}")
    for d in 行們[:15]:
        print(f"  {d['命中']:>4}  對{d['對']:>4} 錯{d['錯']:>3}  {d['路線'][:60]}  〔{d['狀態']}〕")
    return 行們

def _好對準(文):
    數們 = list(re.finditer('\\$?\\d[\\d,]*(?:\\.\\d+)?', 文))
    if not 數們:
        return 0.0
    好 = 0
    for m in 數們:
        後 = 文[m.end():m.end() + 25].lower()
        if re.match('\\s*(?:%|percent\\b|[a-z]{2,})', 後) and (not re.match('\\s*(?:times|of|more|less|fewer|than|and|or|to|in|on|at|for|by|each|per)\\b', 後)):
            好 += 1
        elif re.match('\\s*times\\s+as\\s+(?:many|much)\\b', 後) or re.match('\\s*(?:each|per)\\b', 後):
            好 += 1
    return 好 / len(數們)
_行數快取 = None

def _樣板行數(路們):
    global _行數快取
    import ast
    if _行數快取 is None:
        表 = {}
        for p in list(根.glob('英文樣板_*.py')) + list(根.glob('英文讀解*.py')):
            try:
                樹 = ast.parse(p.read_text(encoding='utf-8'))
            except (SyntaxError, UnicodeDecodeError):
                continue
            for n in ast.walk(樹):
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    表.setdefault(n.name, 0)
                    表[n.name] += getattr(n, 'end_lineno', n.lineno) - n.lineno + 1
        _行數快取 = 表
    總, 中 = (0, 0)
    for 路 in 路們:
        尾 = re.split('[：:·\\s]', 路.split('樣板:')[-1])
        for 名 in reversed([x for x in 尾 if x]):
            名 = re.sub('\\d+$', '', 名)
            if 名 in _行數快取:
                總 += _行數快取[名]
                中 += 1
                break
    return f'{總}（對到 {中}/{len(路們)} 條）'

def _反例(ds, 逐, 索, 上限=3):
    鍵 = lambda d: (tuple(sorted(d['字核'])), tuple(sorted(d['動向'])))
    本鍵 = collections.Counter((鍵(d) for d in ds)).most_common(1)[0][0]
    本骨 = ds[0]['骨架']
    本節 = collections.Counter((t for d in ds for t in d.get('節', ())))
    本節常 = {t for t, n in 本節.items() if n >= len(ds) / 2}
    本k = {d['k'] for d in ds}
    異算, 異節, 差標 = ([], [], collections.Counter())
    for d in 逐:
        if d['k'] in 本k or 鍵(d) != 本鍵 or (not d.get('骨架')):
            continue
        節 = set(d.get('節', ()))
        差 = sorted(節 - 本節常 | 本節常 - 節)
        if d['骨架'] != 本骨:
            異算.append((d, 差))
        elif 差:
            異節.append((d, 差))
        else:
            continue
        差標.update(差)

    def 列(xs, 類):
        return [{'類': 類, 'k': d['k'], '骨架': d['骨架'], '差': 差, '文': (索.get(d['k']) or {}).get('文', '')[:160]} for d, 差 in xs[:上限]]
    槽 = [t.split(':', 1)[-1] for t, _ in 差標.most_common(6)]
    return (列(異算, '同詞異算') + 列(異節, '同詞同算異節'), 槽)

def _共同上位(動詞們):
    try:
        from nltk.corpus import wordnet as wn
    except Exception:
        return None
    集 = [wn.synsets(v, 'v')[0] for v, _ in collections.Counter(動詞們).most_common(3) if wn.synsets(v, 'v')]
    if not 集:
        return None
    if len(集) == 1:
        return 集[0].lemmas()[0].name()
    共 = 集[0]
    for s in 集[1:]:
        c = 共.lowest_common_hypernyms(s)
        if not c:
            return f'代表動詞 {集[0].lemmas()[0].name()}'
        共 = c[0]
    return 共.lemmas()[0].name()

def _概念簽名(逐):
    簽 = collections.defaultdict(lambda: {'骨架': collections.Counter(), '框核': collections.Counter(), '題': 0})
    for d in 逐:
        if d['路線'].startswith('概念:'):
            s = 簽[d['路線'][3:]]
            s['題'] += 1
            if d.get('骨架'):
                s['骨架'][d['骨架']] += 1
            s['框核'].update(d['框核'])
    return 簽

def _建議(群, 概簽, 觸發名們):
    最, 分 = (None, 0.0)
    for 名, s in 概簽.items():
        骨中 = s['骨架'][群['骨架']] / max(1, s['題'])
        框們 = set((k for k, n in s['框核'].items() if n >= s['題'] / 2))
        框中 = len(框們 & set(群['框核'])) / max(1, len(框們 | set(群['框核'])))
        v = 0.6 * 骨中 + 0.4 * 框中
        if v > 分:
            最, 分 = (名, v)
    上位 = _共同上位(群.get('動詞們') or [])
    框名 = '、'.join((t.split(':', 1)[1] for t in 群['框核'] if t.startswith('框:'))) or '、'.join((t.split(':', 1)[1] for t in 群['框核'])) or '（無框）'
    if 分 < 0.5:
        框字 = [t.split(':', 1)[1] for t in 群['框核'] if t.startswith('框:')]
        對 = next((n for n in 觸發名們 for f in 框字 if f and n.startswith(f)), None)
        if 對:
            最, 分 = (對, 0.5)
    名 = (最 if 分 >= 0.5 else None) or f"{框名}·{上位 or '（動詞無共同上位）'}"
    if not 名.strip('·'):
        名 = 框名
    return {'建議概念名': 名, '固定維度': 群['框核'] + 群['共同字核'], '變動槽位': 群['槽位提示'] + [x for x in 群['相異字核'] if x not in 群['槽位提示']][:4], '建議接': f'現有積木 {最}（相似 {分:.2f}）' if 分 >= 0.5 else f'需新積木（最近 {最}，相似 {分:.2f}）' if 最 else '需新積木（概念觸發表沒有相近的）', '動詞共同上位': 上位, '信心': round(群['對'] / max(1, 群['命中']), 2), '信心說明': '群內樣板答案在開發題上＝標答的比例（低＝樣板本身不穩，先別照它定概念）', '觸發表名': [n for n in 觸發名們 if 最 and (n.startswith(最) or 最.startswith(n))][:2]}

def _觸發表名():
    try:
        d = json.loads((根 / '介面' / '概念觸發.json').read_text(encoding='utf-8'))
    except Exception:
        return []
    return [x['概念'] for v in d.values() if isinstance(v, list) for x in v if isinstance(x, dict) and '概念' in x]

def 分群(最少=3):
    if not 題簽檔.exists():
        raise SystemExit('先跑 盤點')
    逐 = _讀jsonl(題簽檔)
    索 = _索引()
    頻 = collections.Counter((c for d in 逐 for c in set(d['字核'])))
    泛 = {c for c, n in 頻.items() if n > len(逐) / 2}
    for d in 逐:
        d['字核'] = [c for c in d['字核'] if c not in 泛]
        if '動詞' not in d:
            d['動詞'] = _動向((索.get(d['k']) or {}).get('文', ''), 要詞=True)[1]
    群 = collections.defaultdict(list)
    for d in 逐:
        if not _是樣板(d['路線']) or not d['骨架']:
            continue
        群[d['骨架'], tuple(d['框核'])].append(d)
    列 = []
    for (sk, 框核), ds in 群.items():
        if len(ds) < 最少:
            continue
        路們 = collections.Counter((d['路線'] for d in ds))
        字核 = collections.Counter((c for d in ds for c in d['字核']))
        共 = [k for k, c in 字核.items() if c == len(ds)]
        異 = sorted((k for k, c in 字核.items() if 0 < c < len(ds)))
        例 = []
        for d in ds[:3]:
            文 = (索.get(d['k']) or {}).get('文', '')
            _, 樹 = 骨架(文, d.get('標'))
            換 = 換數字(文, 樹)
            例.append({'k': d['k'], '文': 文, '標': d.get('標'), '答': d['答'], '判': d['判'], '換數字': 換})
        反例, 槽 = _反例(ds, 逐, 索)
        列.append({'反例': 反例, '槽位提示': 槽, '骨架': sk, '框核': list(框核), '命中': len(ds), '對': sum((d['判'] == '對' for d in ds)), '錯': sum((d['判'] == '錯' for d in ds)), '路線': dict(路們.most_common()), '共同字核': sorted(共), '相異字核': 異, '例': 例, '題': [d['k'] for d in ds], '動詞們': [v for d in ds for v in d.get('動詞', ())], '對準容易度': round(sum((_好對準((索.get(d['k']) or {}).get('文', '')) for d in ds)) / len(ds), 2), '歸類度': {'樣板條數': len(路們), '程式行數': _樣板行數(路們)}})
    列.sort(key=lambda x: -(x['命中'] * (0.2 + x['對準容易度'])))
    概簽 = _概念簽名(逐)
    觸名 = _觸發表名()
    for i, x in enumerate(列, 1):
        x['編號'] = f'C{i:03d}'
        x['建議'] = _建議(x, 概簽, 觸名)
        x.pop('動詞們', None)
    出夾.mkdir(parents=True, exist_ok=True)
    群檔.write_text(json.dumps(列, ensure_ascii=False, indent=1), encoding='utf-8')
    L = ['# 候選概念（樣板反推；工具\\樣板轉概念.py 分群 產生）', '', f"{time.strftime('%m-%d %H:%M')}｜同「算式骨架（逆推，跟路線無關）＋框核維度」的樣板命中題歸一群。", '一群 ≥2 條路線＝同一個概念被拆成好幾個樣板（說法不同）→ 優先收成一個概念積木；一條路線獨佔＝那條樣板就是該概念的現成實作。', '收成積木後跑 `換手驗 <編號> <模組.函式>`；驗收另需別人寫的真盲。', '', '排序＝命中 × 對準容易度（：很容易對準的就很適合概念化）；歸類度＝收掉幾條樣板／約幾行程式。', '', '| 編號 | 命中 | 對準 | 對／錯 | 歸類度（樣板／行） | 骨架 | 建議概念名 | 建議接 | 信心 |', '|---|---|---|---|---|---|---|---|---|']
    for x in 列[:40]:
        b = x['建議']
        L.append(f"| {x['編號']} | {x['命中']} | {x['對準容易度']} | {x['對']}／{x['錯']} | {x['歸類度']['樣板條數']}／{x['歸類度']['程式行數']} | `{x['骨架'][:36]}` | {b['建議概念名'][:28]} | {b['建議接'][:36]} | {b['信心']} |")
    L.append('')
    for x in 列[:20]:
        b = x['建議']
        L += [f"## {x['編號']}｜{x['骨架']}｜命中 {x['命中']}（對 {x['對']}、錯 {x['錯']}）", '', f"- **建議**：概念名「{b['建議概念名']}」；{b['建議接']}；信心 {b['信心']}（{b['信心說明']}）", f"  - 固定維度：{'、'.join(b['固定維度']) or '—'}；變動槽位：{'、'.join(b['變動槽位']) or '—'}；動詞共同上位 {b['動詞共同上位'] or '—'}", '- 路線：' + '；'.join((f'{k} ×{v}' for k, v in x['路線'].items())), '- 共同維度：框核 ' + ('、'.join(x['框核']) or '—') + '；字核 ' + ('、'.join(x['共同字核']) or '—'), '- 相異處（只部分題有＝說法／情境不同）：' + ('、'.join(x['相異字核']) or '—'), '- 槽位提示（反例跟本群差在的節標籤 → 積木要分開的槽）：' + ('、'.join(x['槽位提示']) or '—')]
        for e in x['反例']:
            L.append(f"  - 反例〔{e['類']}〕{e['k']}（骨架 {e['骨架']}；差 {'、'.join(e['差']) or '—'}）：{e['文']}")
        L.append('- 代表題：')
        for e in x['例']:
            L.append(f"  - {e['k']}（標 {e['標']}、答 {e['答']}、{e['判']}）：{e['文'][:160]}")
            if e['換數字']:
                L.append(f"    - 換數字：{e['換數字'][0][:160]} → {e['換數字'][1]}")
        L.append('')
    群報.write_text('\n'.join(L), encoding='utf-8')
    print(f'候選概念 {len(列)} 群（每群 ≥{最少} 題）→ {群報.relative_to(根)}')
    for x in 列[:10]:
        b = x['建議']
        print(f"  {x['編號']} 命中 {x['命中']:>3}  路線 {len(x['路線'])}  {x['骨架'][:30]}  → {b['建議概念名'][:28]}｜{b['建議接'][:36]}｜信心 {b['信心']}")
    return 列

def _取答(v):
    if v is None:
        return None
    if isinstance(v, dict):
        v = v.get('值', v.get('答'))
    elif isinstance(v, (tuple, list)):
        v = v[0] if v else None
    return None if v is None else str(v)

def _同(a, b):
    try:
        return Fraction(str(a).replace(',', '')) == Fraction(str(b).replace(',', ''))
    except (ValueError, ZeroDivisionError):
        return str(a).strip().lower() == str(b).strip().lower()

def _最小對照(同們, 異們, 索):
    詞 = lambda k: set(re.findall('[a-z]+', ((索.get(k) or {}).get('文') or '').lower()))
    最 = None
    for a, _ in 同們[:40]:
        for b, 新 in 異們[:40]:
            A, B = (詞(a['k']), 詞(b['k']))
            if not A or not B:
                continue
            d = len(A ^ B)
            if 最 is None or d < 最[0]:
                最 = (d, a, b, 新, sorted(A - B)[:6], sorted(B - A)[:6])
    if not 最:
        return None
    _, a, b, 新, 少, 多 = 最
    return {'同': {'k': a['k'], '答': a['答']}, '異': {'k': b['k'], '樣板答': b['答'], '概念答': 新, '標': b.get('標')}, '差字': {'同題有': 少, '異題有': 多}}

def 換手驗(編號, 函式名):
    列 = json.loads(群檔.read_text(encoding='utf-8')) if 群檔.exists() else []
    if 編號.startswith('路線:'):
        關 = 編號[3:]
        ks = [d['k'] for d in _讀jsonl(題簽檔) if 關 in d['路線']]
        x = {'編號': 編號, '骨架': f'路線含「{關}」', '題': ks, '路線': dict(collections.Counter((d['路線'] for d in _讀jsonl(題簽檔) if 關 in d['路線'])))}
    else:
        x = next((g for g in 列 if g['編號'] == 編號), None)
    if not x or not x['題']:
        raise SystemExit(f'沒有候選概念／路線 {編號}（先跑 分群；或用 路線:<關鍵字>）')
    模, _, 函 = 函式名.rpartition('.')
    os.chdir(根)
    f = getattr(importlib.import_module(模), 函)
    索 = _索引()
    逐 = {d['k']: d for d in _讀jsonl(題簽檔)}
    同, 異, 不接 = ([], [], [])
    for k in x['題']:
        d = 逐.get(k)
        文 = (索.get(k) or {}).get('文')
        if not d or not 文:
            continue
        try:
            新 = _取答(f(文))
        except Exception as e:
            新 = None
            d = dict(d, 例外=type(e).__name__)
        (不接 if 新 is None else 同 if _同(新, d['答']) else 異).append((d, 新))
    print(f"{編號}（{x['骨架']}；{len(x['題'])} 題）× {函式名}：同 {len(同)}、異 {len(異)}、概念沒接 {len(不接)}")
    況 = 讀線況()
    now = time.strftime('%Y-%m-%d %H:%M')
    for 路 in x['路線']:
        mine = [t for t in 同 + 異 + 不接 if t[0]['路線'] == 路]
        if not mine:
            continue
        我同 = [t for t in mine if t in 同]
        我異 = [t for t in mine if t in 異]
        我缺 = [t for t in mine if t in 不接]
        缺口 = [{'k': t[0]['k'], '樣板答': t[0]['答'], '標': t[0].get('標')} for t in 我缺]
        if not 我異 and (not 我缺):
            況[路] = {'狀態': '已退役', '被': 函式名, '群': 編號, '時間': now, '依據': f'換手驗 {len(mine)} 題全同'}
            print(f'  ✔ {路}：{len(mine)} 題全同 → 已退役（只記狀態，不刪碼；退役前還要別人寫的真盲）')
        elif not 我異:
            況[路] = {'狀態': '待概念化', '母概念': 函式名, '群': 編號, '讀句缺口': 缺口, '時間': now, '依據': f'換手驗 同 {len(我同)}、概念沒接 {len(我缺)}（讀句缺口，不算長尾）'}
            print(f'  … {路}：同 {len(我同)}、概念沒接 {len(我缺)} → 仍 待概念化；{len(我缺)} 題記成 {函式名} 的讀句缺口')
        else:
            全核 = collections.Counter((c for t in mine for c in t[0]['字核'] + t[0].get('節', [])))
            差核 = collections.Counter((c for t in 我異 for c in t[0]['字核'] + t[0].get('節', [])))
            維 = [c for c, n in 差核.most_common() if n / len(我異) > 全核[c] / len(mine) + 0.2][:3] or ['（未明）']
            對照 = _最小對照(我同 or 同, 我異, 索)
            況[路] = {'狀態': '真長尾' if 對照 else '待概念化', '掛在': 函式名, '群': 編號, '差在': 維, '最小對照': 對照, '讀句缺口': 缺口, '時間': now, '依據': f'換手驗 同 {len(我同)}、異 {len(我異)}、沒接 {len(我缺)}'}
            if 對照:
                print(f"  ↳ {路}：同 {len(我同)}／異 {len(我異)} → 真長尾，掛在 {函式名}，差在 {'、'.join(維)}")
                print(f"      最小對照：{對照['同']['k']}（概念＝樣板 {對照['同']['答']}）vs {對照['異']['k']}（樣板 {對照['異']['樣板答']}、概念 {對照['異']['概念答']}、標 {對照['異']['標']}）；差字 {對照['差字']}")
            else:
                print(f'  ? {路}：異 {len(我異)} 但找不到同群可對照的題 → 證據不足，仍 待概念化（不記長尾）')
            for t, 新 in 我異[:3]:
                print(f"      {t[0]['k']}：樣板 {t[0]['答']}、概念 {新}、標 {t[0].get('標')}")
    寫線況(況)
    print('提醒：已退役／真長尾 只是開發池的換手結果；正式取代前要 Claude 量別人寫的真盲（實作者不讀）。')

def 線況():
    if not 簽名檔.exists():
        raise SystemExit('先跑 盤點')
    行們 = [d for d in _讀jsonl(簽名檔) if d.get('樣板')]
    況 = 讀線況()
    計 = collections.Counter()
    題 = collections.Counter()
    for d in 行們:
        s = 況.get(d['路線'], {}).get('狀態') or '待概念化'
        計[s] += 1
        題[s] += d['命中']
    總 = sum(題.values()) or 1
    print(f"樣板線況（{簽名檔.stat().st_mtime and time.strftime('%m-%d %H:%M', time.localtime(簽名檔.stat().st_mtime))} 盤點；開發池主答命中）：")
    for s in 狀態們:
        print(f'  {s}：{計[s]} 條、命中 {題[s]} 題（{100 * 題[s] / 總:.1f}%）')
    長 = [(k, v) for k, v in 況.items() if v.get('狀態') == '真長尾']
    for k, v in 長[:10]:
        對 = v.get('最小對照') or {}
        print(f"    真長尾 {k} → 掛在 {v.get('掛在')}，差在 {'、'.join(v.get('差在') or [])}；最小對照 {對.get('同', {}).get('k')} vs {對.get('異', {}).get('k')}")
    缺 = collections.Counter()
    for v in 況.values():
        for _ in v.get('讀句缺口') or ():
            缺[v.get('母概念') or v.get('掛在')] += 1
    if 缺:
        print('  讀句缺口（概念積木讀不進來，不算長尾）：' + '；'.join((f'{k} {n} 題' for k, n in 缺.most_common())))

def _倍數詞表():
    表 = json.loads((根 / '介面' / '數字詞表.json').read_text(encoding='utf-8'))
    因 = {}
    for w, v in (表.get('名詞') or {}).items():
        try:
            f = Fraction(str(v.get('值')))
        except (ValueError, ZeroDivisionError, TypeError):
            continue
        依 = str(v.get('依據') or '')
        if f != 1 and f > 0 and (v.get('種類') == '量詞') and (not w.isdigit()) and (依.startswith('倍數詞') or (依.startswith('分數詞') and f == Fraction(1, 2))):
            因[w.lower()] = f
    組 = json.loads((根 / '介面' / '組塊表.json').read_text(encoding='utf-8'))['字組'].get('簡單帳·倍', {})
    動 = {}
    for w in 組.get('字', ()):
        幹 = re.sub('(?:s|d|ed)$', '', w.lower())
        f = next((因[k] for k in 因 if k.startswith(幹) or 幹.startswith(k.rstrip('e'))), None)
        if f is None and 幹.startswith('halv'):
            f = 因.get('half')
        動[w.lower()] = f
    return (因, 動)

def _倍數出現(文, 因, 動):
    from 算式求值 import _詞數
    out = []
    低 = 文.lower()
    數 = '|'.join(sorted((re.escape(w) for w in _詞數 if isinstance(_詞數[w], int)), key=len, reverse=True))
    pats = [('詞', re.compile('\\b(' + '|'.join(map(re.escape, sorted(因, key=len, reverse=True))) + ')\\b')), ('動', re.compile('\\b(' + '|'.join(map(re.escape, sorted(動, key=len, reverse=True))) + ')\\b')), ('N倍', re.compile('\\b(\\d+|' + 數 + ')\\s+times\\b'))]
    for 類, p in pats:
        for m in p.finditer(低):
            w = m.group(1)
            if 類 == 'N倍':
                k = Fraction(int(w)) if w.isdigit() else Fraction(_詞數[w])
            elif 類 == '動':
                k = 動.get(w)
            else:
                k = 因.get(w)
            後 = 低[m.end():m.end() + 70]
            前 = 低[max(0, m.start() - 40):m.start()]
            if re.match('\\s*(?:as\\s+(?:many|much|long|far|old|tall|fast|big|heavy)\\b.*?\\bas\\b|more\\b|less\\b|fewer\\b|\\w+er\\s+than\\b|the\\s+(?:number|amount|price|cost)\\s+of\\b)', 後):
                型 = '比較'
            elif 類 == '動' and (not re.match('\\s*(?:as|the\\s+number)\\b', 後)):
                型 = '變化'
            elif 類 == '詞' and re.match('\\s*(?:his|her|their|its|the|my|our)\\b', 後) and re.search('\\b(?:he|she|they|it|\\w+)\\s*$', 前):
                型 = '變化'
            elif 類 == '詞' and re.match('\\s*(?:[.,;!?]|and\\b|then\\b|in\\s+a\\s+row\\b|$)', 後) and re.search('\\d|\\b(?:' + 數 + ')\\b', 前):
                型 = '事件次數'
            elif re.match('\\s*(?:of|a|an|per|each|every)\\b', 後):
                型 = '部分／頻率'
            else:
                型 = '其他'
            if re.match('\\s*more\\b', 後) and 類 in ('詞', 'N倍'):
                方 = f"×{k} 或 ×{(k + 1 if k else '?')}（『more』歧義）"
            elif k is not None and k < 1:
                方 = f'×{k}（縮）'
            else:
                方 = f'×{k}' if k is not None else '×?'
            窗 = 前[-25:] + ' ' + 後[:50]
            if re.search('\\b(?:cost|costs|price|prices|dollars?|cents?|pay|paid|charge|charges)\\b', 窗) or '$' in 窗:
                對象 = '價格'
            elif re.search('\\b(?:fast|speed|per\\s+hour|rate|mph)\\b', 窗):
                對象 = '率'
            elif 型 == '比較':
                對象 = '另一實體的量'
            elif 型 == '變化':
                對象 = '自己的量（總量）'
            elif 型 == '事件次數':
                對象 = '每次的量'
            else:
                對象 = '（未定）'
            out.append({'詞': w, '因子': str(k) if k is not None else '?', '型': 型, '方向': 方, '對象': 對象})
    return out

def 倍數群(數=300, 種子=1, 加GPT400=True):
    因, 動 = _倍數詞表()
    題們 = 取題(數, 種子, 加GPT400)
    題們, 指 = 跑引擎(題們, 沿用=True)
    中 = []
    for x in 題們:
        occ = _倍數出現(x['文'], 因, 動)
        if occ:
            中.append((x, occ))
    樣 = collections.defaultdict(lambda: collections.Counter())
    格 = collections.defaultdict(lambda: collections.Counter())
    例 = collections.defaultdict(list)
    for x, occ in 中:
        路 = x['路線'] if x['欄'] == '主' else f"（{x['欄']}）"
        樣[路][x['判']] += 1
        for o in occ:
            鍵 = (o['型'], o['方向'].split('（')[0] if '歧義' not in o['方向'] else o['方向'], o['對象'])
            格[鍵][x['判']] += 1
            if len(例[鍵]) < 2:
                例[鍵].append((x, o))
    樣板路 = [r for r in 樣 if _是樣板(r) and (not r.startswith('（'))]
    主 = sum((1 for x, _ in 中 if x['欄'] == '主'))
    L = ['# 倍數詞群（第一個示範群；工具\\樣板轉概念.py 倍數群 產生）', '', f"{time.strftime('%m-%d %H:%M')}｜版 {指[:8]}｜開發題 {len(題們)} 題中含倍數詞 {len(中)} 題（主答 {主}、其餘拒／通報）。", '。', '詞從 介面\\數字詞表.json（因子）＋組塊表 字組「簡單帳·倍」（變化動詞）＋句型 N times；簽名歸一＝**倍數詞(因子 k)，共同運算＝×k**。', '', f'- 樣板路線 {len(樣板路)} 條、命中題 {sum((sum(樣[r].values()) for r in 樣板路))}（全部路線 {len(樣)} 條）', f"- 對準容易度（作用對象由句法直接定出的出現比例）：{sum((c for k, cs in 格.items() if k[2] != '（未定）' for c in cs.values())) / max(1, sum((c for cs in 格.values() for c in cs.values()))):.2f}", f'- 歸類度：可收掉樣板 {len(樣板路)} 條、程式約 {_樣板行數(樣板路)} 行', '- 反例對（Codex 22:24，共用乘法積木、對象槽不同）：「got 3 stickers twice」＝事件次數（乘每次的 3）vs「doubled her count」＝變化（乘總量）', '- 要保留的區分（＝概念積木的槽位）：①型＝比較（兩實體：twice as many as A）／變化（同一實體前後：doubles his stickers）／部分頻率（half of、twice a week）②方向＝×k／×1/k／『k times more』歧義 ③作用對象＝另一實體的量／自己的量／價格／率', '', '## 型 × 方向 × 對象（對／錯／拒）', '', '| 型 | 方向 | 對象 | 對 | 錯 | 拒 | 例 |', '|---|---|---|---|---|---|---|']
    for 鍵, c in sorted(格.items(), key=lambda kv: -sum(kv[1].values())):
        e = 例[鍵][0][0]
        L.append(f"| {鍵[0]} | {鍵[1]} | {鍵[2]} | {c['對']} | {c['錯']} | {c['拒'] + c.get('—', 0)} | {e['k']}：{e['文'][:90]} |")
    L += ['', '## 路線（誰在答倍數題）', '', '| 路線 | 對 | 錯 | 拒 |', '|---|---|---|---|']
    for r, c in sorted(樣.items(), key=lambda kv: -sum(kv[1].values())):
        L.append(f"| {r[:70]} | {c['對']} | {c['錯']} | {c['拒']} |")
    L += ['', '## 修法方向', '', '- 一個「倍數」概念積木：讀出 (型, 因子 k, 作用對象) 三槽 → 比較＝新實體量＝k×對象量；變化＝對象帳 ×k（之後的事件接在新帳上）；部分＝k×整體。', '- 『k times more』歧義照 爭議題 規矩：兩讀法都算，主答欄不交、通報欄附兩答。', '- ⑬ 真盲「doubles … then adds 7」錯＝變化型沒套（帳沒 ×2 就接 +7）：變化型做成帳上的事件就是修法。', '- 換手驗：積木寫好後 `換手驗 <群> 倍數.解`；本群樣板路線目前都記 待概念化（群＝倍數詞）。']
    出夾.mkdir(parents=True, exist_ok=True)
    (出夾 / '倍數群.md').write_text('\n'.join(L), encoding='utf-8')
    況 = 讀線況()
    for r in 樣板路:
        況.setdefault(r, {'狀態': '待概念化'})
        況[r].setdefault('候選群', [])
        if '倍數詞' not in 況[r]['候選群']:
            況[r]['候選群'].append('倍數詞')
    寫線況(況)
    print(f"倍數詞群：含倍數詞 {len(中)} 題（主答 {主}）、樣板路線 {len(樣板路)} 條 → {(出夾 / '倍數群.md').relative_to(根)}")
    for 鍵, c in sorted(格.items(), key=lambda kv: -sum(kv[1].values()))[:10]:
        print(f"  {鍵[0]}｜{鍵[1]}｜{鍵[2]}：對 {c['對']} 錯 {c['錯']} 拒 {c['拒']}")

def main(a):
    if not a or a[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    取 = lambda 名, 預: a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預
    if a[0] == '盤點':
        盤點(int(取('--數', 300)), int(取('--種子', 1)), '--不加GPT400' not in a, '--不等' in a)
    elif a[0] == '分群':
        分群(int(取('--最少', 3)))
    elif a[0] == '換手驗' and len(a) >= 3:
        換手驗(a[1], a[2])
    elif a[0] == '線況':
        線況()
    elif a[0] == '倍數群':
        倍數群(int(取('--數', 300)), int(取('--種子', 1)), '--不加GPT400' not in a)
    elif a[0] == '圈圈圖':
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import 圈圈圖
        圈圈圖.主()
    else:
        print(__doc__)
        return 1
    return 0
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1:]))
