# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import os
import random
import re
import subprocess
import sys
import time
from datetime import date, datetime
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
根 = HERE.parent
共用 = 根.parents[2]
白板 = 共用 / '白板'
分層 = 根 / '分層'
驗夾 = 分層 / '補規則_驗'
快取夾 = Path(os.environ.get('TEMP', str(根))) / '補規則快取'
快照保留 = Path(os.environ.get('TEMP', '')) / '小助手_快照保留'
NOWIN = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
os.chdir(根)
for _p in (根, HERE, 根.parents[1] / '團隊系統'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
try:
    import 無窗
except Exception:
    pass
os.environ.setdefault('引擎後備秒', '0')

def 印(*a):
    print(*a, flush=True)

def 白名單():
    import 規則變更帳 as 帳
    return 帳.讀白名單()

def 變更帳():
    p = 白板 / '規則變更帳.json'
    if not p.exists():
        return {}
    return {r['ID']: r for r in json.loads(p.read_text(encoding='utf-8'))['規則']}

class 探針:

    def __init__(self, 名們):
        self.名們 = set(名們)
        self.讀 = set()
        self.開 = False

    def 裝(self):
        針 = self
        基 = type(os.environ)

        class _錄環境(基):

            def __getitem__(self, k):
                if 針.開 and k in 針.名們:
                    針.讀.add(k)
                return 基.__getitem__(self, k)

            def __contains__(self, k):
                if 針.開 and k in 針.名們:
                    針.讀.add(k)
                return 基.__contains__(self, k)
        os.environ.__class__ = _錄環境

        class _錄argv(list):

            def __contains__(self, k):
                if 針.開 and k in 針.名們:
                    針.讀.add(k)
                return list.__contains__(self, k)
        sys.argv = _錄argv(sys.argv)
        try:
            import 團隊參數 as 參
            原 = 參.get

            def get(名稱, 預設=None):
                if 針.開 and 名稱 in 針.名們:
                    針.讀.add(名稱)
                return 原(名稱, 預設)
            參.get = get
        except Exception:
            pass

    def 起(self):
        self.讀 = set()
        self.開 = True

    def 停(self):
        self.開 = False
        return set(self.讀)
_引擎 = None

def 引擎():
    global _引擎
    if _引擎 is None:
        import 引擎 as E
        _引擎 = E
    return _引擎
TRAIN檔 = 根 / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
_train = None

def train題():
    global _train
    if _train is None:
        禁 = set(json.loads((根 / '英文階梯' / '隨機池.json').read_text(encoding='utf-8'))['驗收'])
        _train = {}
        for i, l in enumerate(open(TRAIN檔, encoding='utf-8')):
            if not l.strip():
                continue
            d = json.loads(l)
            k = d.get('id') or f'train-{i}'
            if k in 禁:
                continue
            m = re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
            _train[k] = (d['question'], m.group(1).replace(',', '') if m else None)
    return _train
_禁號 = None

def 禁號():
    global _禁號
    if _禁號 is None:
        _禁號 = set(json.loads((根 / '英文階梯' / '隨機池.json').read_text(encoding='utf-8'))['驗收'])
        try:
            _禁號 |= {號 for 半, 階, 號, q, g in 引擎()._外池模().切半題() if 半 == '驗收'}
        except Exception:
            pass
    return _禁號

def 查題(號):
    if re.search('(?i)\\btest\\b|盲測|封存', 號) or 號 in 禁號():
        raise SystemExit(f'{號} 是驗收半／隨機驗收／test，不准逐題看')
    t = train題()
    if 號 in t:
        return ('train', 號, *t[號])
    for 尺 in ('外池', '開發', '隨機開發'):
        for k, q, g, _ in 引擎().題集(尺):
            if k == 號:
                return (尺, k, q, g)
    raise SystemExit(f'找不到題號 {號}（只查 train／外池／開發／隨機開發）')

def 最新快照():
    if not 快照保留.exists():
        return None
    候 = [p for p in 快照保留.rglob('引擎_*.json') if p.stat().st_size > 5000000]
    return max(候, key=lambda p: p.stat().st_mtime) if 候 else None

def 快照索引():
    p = 最新快照()
    if not p:
        return ({}, None)
    return (_快照索引檔(p), p)

def _快照索引檔(p):
    快取夾.mkdir(parents=True, exist_ok=True)
    c = 快取夾 / f'索引_{p.parent.name}_{p.stem}_{int(p.stat().st_mtime)}.json'
    if c.exists():
        return json.loads(c.read_text(encoding='utf-8'))
    j = json.loads(p.read_text(encoding='utf-8'))
    out = {}
    for 尺, v in j.items():
        if not isinstance(v, dict) or '原始作答' not in v:
            continue
        for 號, 判, 作 in zip(v['ids'], v['判'], v['原始作答']):
            事 = sorted({e['規則'] for e in (作.get('事件', ()) if isinstance(作, dict) else ()) if e['規則'] != '引擎採用'})
            out[號] = {'尺': 尺, '判': 判, '事件': 事}
    c.write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
    return out

def 事件統計(索引):
    表 = collections.defaultdict(collections.Counter)
    for 號, d in 索引.items():
        字 = {'O': '對', 'X': '錯', '-': '拒'}.get(d['判'], '其他')
        for n in d['事件']:
            表[n][字] += 1
            表[n]['觸發'] += 1
    return 表

def 邊界():
    p = 分層 / '邊界探測_結果.jsonl'
    return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()] if p.exists() else []

def 邊界率(列):
    表 = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    for x in 列:
        k = 表[x['規則']][x['擾動']]
        k[1] += 1
        if x['擾動'] == '反例_計畫' and x['判'] == '太寬' or (x['擾動'] != '反例_計畫' and x['判'] != '同義'):
            k[0] += 1
    return 表

def _詞(s):
    s = re.sub('\\d[\\d,./]*', '#', s.lower())
    return set(re.findall('[a-z#]+', s)) - {'the', 'a', 'an', 'of', 'to', 'and', 'in', 'on', 'for', 'at'}

def 相似(a, b):
    A, B = (_詞(a), _詞(b))
    return len(A & B) / max(1, len(A | B))
上提組 = set()

def 上位組():
    p = 白板 / '單句型規則帳.md'
    組, out = (None, {})
    if not p.exists():
        return out
    for 行 in p.read_text(encoding='utf-8').splitlines():
        m = re.match('^#{2,3}\\s+(.+)', 行)
        if m:
            組 = m.group(1).strip() if 行.startswith('### ') else 組
            if 行.startswith('## ') and '補規則工作台登記' in 行:
                組 = '（補規則工作台登記）'
            continue
        if 組 and '已往上提' in 行:
            上提組.add(組)
        if 組 and 行.startswith('|') and (not re.match('^\\|\\s*(-|規則)', 行)):
            名 = 行.split('|')[1].strip().strip('`')
            名 = re.sub('^（[^）]*）', '', 名).strip()
            if 名 and len(名) <= 30:
                for 子 in re.split('[／/、]', 名):
                    子 = 子.strip()
                    if 子:
                        out.setdefault(子, 組)
    return out

def 找組(名, 組表):
    鍵們 = [名, re.sub('^(事件句正規|思考迴圈|讀解)_', '', 名)]
    for k in 鍵們:
        for 規, 組 in 組表.items():
            if k == 規 or (len(規) >= 3 and 規 in k):
                return (組, [x for x, g in 組表.items() if g == 組 and x != 規][:6])
    return (None, [])
_號樣 = re.compile('\\b((?:train|svamp-chal|asdiv-[a-z]+|mawps)-[A-Za-z0-9]+)|(?<![\\w-])(\\d{3,4})(?![\\w%.])')
_關鍵 = [('\\baverage\\b', '平均'), ('%|\\bpercent', '百分'), ('\\$|\\bcost|\\bprice|\\bpay|\\bdollars?\\b', '價'), ('\\beach\\b|\\bper\\b|\\bevery\\b', '每'), ('\\bmore\\b|\\bfewer\\b|\\bless\\b|\\bthan\\b', '比較'), ('\\btotal\\b|\\baltogether\\b|\\bin all\\b', '合計'), ('\\brest\\b|\\bremain', '其餘'), ('\\btwice\\b|\\btimes\\b|\\bhalf\\b', '倍'), ('\\bhours?\\b|\\bminutes?\\b|\\bweeks?\\b|\\bdays?\\b', '單位'), ('\\byears? old\\b|\\bage\\b', '年齡')]

def 同區域未解(q, 關鍵, 本號, 思拒=None, 上限=5):
    鍵 = list(dict.fromkeys(list(關鍵) + [k for pat, k in _關鍵 if re.search(pat, q, re.I)]))
    候 = []
    for 檔 in (白板 / '修不好原因帳.md', 白板 / '差距題_工具缺口.md', 分層 / '思考迴圈_覆蓋.md'):
        if not 檔.exists():
            continue
        for 行 in 檔.read_text(encoding='utf-8').splitlines():
            分 = sum((1 for k in 鍵 if k and k in 行))
            if not 分:
                continue
            for m in _號樣.finditer(行):
                號 = m.group(1) or (f'train-{m.group(2)}' if 'train' in 行 or '開發' in 行 or '隨機' in 行 else None)
                if 號:
                    候.append((分, 號, 檔.name, 行.strip()[:70]))
    if 思拒:
        p = 分層 / '思考迴圈_量_改後.jsonl'
        if p.exists():
            for l in p.read_text(encoding='utf-8').splitlines():
                r = json.loads(l)
                if r.get('判') == '拒' and r.get('拒因') == 思拒:
                    候.append((0.5, r['題號'], p.name, '同拒因：' + 思拒[:50]))
    候.sort(key=lambda x: -x[0])
    out, 看 = ([], set())
    for 分, 號, 檔, 行 in 候:
        if 號 in 看 or 號 == 本號 or 號 in 禁號():
            continue
        看.add(號)
        out.append((號, 檔, 行))
        if len(out) >= 上限:
            break
    return (out, 鍵)
_git新錯 = None

def git新錯行():
    global _git新錯
    if _git新錯 is None:
        r = subprocess.run(['git', '-C', str(共用), 'log', '-600', '--format=@@%h|%s%n%b'], capture_output=True, encoding='utf-8', errors='replace', creationflags=NOWIN)
        _git新錯, 頭 = ([], '')
        for 行 in (r.stdout or '').splitlines():
            if 行.startswith('@@'):
                頭 = 行[2:].split('|', 1)[0]
                行 = 行.split('|', 1)[-1]
            if '新錯' in 行 and re.search('(?:train|svamp|asdiv|mawps)-\\w+', 行):
                _git新錯.append((頭, 行.strip()))
    return _git新錯

def 墓碑(鍵, 規則們, 本號=None, 上限=8):
    鍵 = [k for k in 鍵 if k]
    規短 = {n.replace('基本讀法 ', '', 1) for n in 規則們}
    規字 = {re.sub('^(事件句正規|思考迴圈|讀解)_', '', n) for n in 規則們 if not n.startswith('基本讀法')}
    out = []

    def 中(文):
        return any((k in 文 for k in 鍵)) or any((len(w) >= 2 and w in 文 for w in 規字))
    p = 根 / '英文階梯' / '標答修正.jsonl'
    if p.exists():
        for l in p.read_text(encoding='utf-8').splitlines():
            if not l.strip():
                continue
            d = json.loads(l)
            if d['題號'] != 本號 and d['題號'] not in 禁號() and 中(d.get('理由', '') + d.get('類別', '')):
                out.append({'來源': '標答修正', '題號': d['題號'], '說明': f"{d.get('類別')}：{d.get('理由', '')[:60]}"})
    for x in 邊界():
        if x['擾動'] == '反例_計畫' and x['判'] == '太寬' and (x['規則'] in 規短):
            out.append({'來源': '邊界反例（太寬）', '題號': x['題號'], '說明': f"{x['新句'][:60]} 仍讀成 {x['新值']}", '換句': (x['句'], x['新句']), '原值': x['原值']})
    for h, 行 in git新錯行():
        if 中(行):
            for 號 in re.findall('(?:train|svamp-chal|asdiv-[a-z]+|mawps)-\\w+', 行)[:3]:
                if 號 != 本號 and 號 not in 禁號():
                    out.append({'來源': f'交件新錯 {h}', '題號': 號, '說明': 行[:60]})
    看, 結, 源計 = (set(), [], collections.Counter())
    每源 = max(2, 上限 // 3)
    for x in out:
        k = (x['題號'], x.get('換句'))
        源 = x['來源'].split()[0]
        if k not in 看 and 源計[源] < 每源:
            看.add(k)
            源計[源] += 1
            結.append(x)
    return 結[:上限]

def 解一題(q, 開關=None, 取讀解=False):
    import 規則事件 as 事
    with 事.收集(True) as ev:
        r = 引擎().解(q, 開關, 取讀解=取讀解)
    return (r, list(ev))

def _正(s):
    return re.sub('\\s+', ' ', s.strip().rstrip('.!?').lower())

def 逐句(q, r, ev):
    from 句子成分 import 切句
    句們 = [x.strip() for x in 切句(q, 模式='句號') if x.strip()]
    讀 = r.get('讀解') or {}
    丟, 可讀 = ({}, {})
    for x in list(讀.get('過程', ())) + list(讀.get('通報', ())):
        x = str(x)
        m = re.match('^【丟失】第 (\\d+) 句讀不出（(.*?)），裡面的數量沒進等式：(.+)$', x)
        if m:
            丟[m.group(3)] = m.group(2)
        m = re.match('^【可讀】第 (\\d+) 句：(.+)$', x)
        if m:
            可讀[int(m.group(1))] = m.group(2)
    基 = [(e['規則'][5:], e['輸入'].get('句', ''), e['輸出'].get('新增步驟', [])) for e in ev if e['規則'].startswith('基本讀法 ')]
    丟序 = list(丟)
    out = []
    for i, s in enumerate(句們):
        對上 = [(名, 句, 步) for 名, 句, 步 in 基 if 句 and (相似(句, s) >= 0.45 or _正(句) in _正(s))]
        丟因 = next((丟[c] for c in 丟序 if 相似(c, s) >= 0.5 or _正(c) in _正(s) or _正(s) in _正(c)), None)
        out.append({'序': i + 1, '句': s, '規則': list(dict.fromkeys((n for n, _, _ in 對上))), '讀成': 對上[-1][2] if 對上 else [], '改寫': 對上[-1][1] if 對上 else '', '丟失': 丟因, '可讀': None})
    for x in 讀.get('過程', ()):
        m = re.match('^【丟失】第 (\\d+) 句讀不出（.*?），裡面的數量沒進等式：(.+)$', str(x))
        if m and int(m.group(1)) in 可讀:
            for o in out:
                if o['丟失'] is not None and (相似(m.group(2), o['句']) >= 0.5 or _正(m.group(2)) in _正(o['句'])):
                    o['可讀'] = 可讀[int(m.group(1))]
    return out

def 最近邊界(s, 邊列, 率, n=3):
    分 = []
    for x in 邊列:
        a, b = (相似(s, x['句']), 相似(s, x.get('新句') or ''))
        分.append((max(a, b), b > a, x))
    分.sort(key=lambda t: -t[0])
    out, 看 = ([], set())
    for sc, 像擾動, x in 分:
        k = (x['規則'], x['擾動'] if 像擾動 else '')
        if k in 看 or sc < 0.12:
            continue
        看.add(k)
        f, t = 率[x['規則']][x['擾動']]
        out.append(f"{x['規則']}（相似 {sc:.2f}；" + (f"像「{x['擾動']}」擾動：{x['判']}，此規則該擾動失敗 {f}／{t}" if 像擾動 else f"原句 {x['題號']}「{x['句'][:40]}」") + '）')
        if len(out) >= n:
            break
    return out

def 規則狀態列(名, 帳, 率, 統, 組表, 註=''):
    行 = []
    r = 帳.get(名)
    if r:
        行.append(f"變更帳：首次 {r['首次加入'][:16]}（{r['加入者']}）預設 {r['預設']}；回復 {r['回復']}；{r['補驗狀態']}")
    elif 註 is not None and 名 in 白名單快取():
        行.append(f'變更帳：帳上沒有（帳產生後才加入；跑 工具\\規則變更帳.py 重產）；白名單註：{白名單快取()[名][:60]}')
    邊 = 率.get(名.replace('基本讀法 ', '', 1))
    if 邊:
        總f, 總t = (sum((v[0] for v in 邊.values())), sum((v[1] for v in 邊.values())))
        細 = '、'.join((f'{k} {v[0]}/{v[1]}' for k, v in sorted(邊.items(), key=lambda kv: -kv[1][0]) if v[0]))[:90]
        行.append(f'邊界地圖：失敗 {總f}／{總t}' + (f'（{細}）' if 細 else ''))
    組, 兄 = 找組(名, 組表)
    if 組:
        n = sum((1 for g in 組表.values() if g == 組))
        密 = '已有上位規則覆蓋（新特例掛別名，別另開）' if 組 in 上提組 else f'兄弟 {n} 條、還沒上提 → 該整併' if n >= 4 else f'兄弟 {n} 條'
        行.append(f"上位組：{組}；{密}；兄弟 {'、'.join(兄) or '—'}")
    s = 統.get(名)
    if s:
        行.append(f"快照觸發 {s['觸發']} 題：對 {s['對']}／錯 {s['錯']}／拒 {s['拒']}／其他 {s['其他']}")
    return 行
_白 = None

def 白名單快取():
    global _白
    if _白 is None:
        _白 = 白名單()
    return _白

def 思考迴圈工具開關():
    p = 根 / '思考迴圈.py'
    out = {}
    for m in re.finditer('工具\\("([^"]+)",\\s*"[^"]*",\\s*"[^"]*",\\s*"([^"]*)"', p.read_text(encoding='utf-8')):
        k = re.search('思考迴圈_\\w+', m.group(2))
        if k:
            out[m.group(1)] = k.group(0)
    return out

def 看(參):
    試關 = int(_取旗(參, '--試關', '12'))
    目標 = ' '.join(參).strip()
    if not 目標:
        raise SystemExit('看 要給題號或題文')
    if re.fullmatch('[\\w-]+', 目標) and (not re.search('\\s', 目標)):
        尺, 號, q, g = 查題(目標)
    else:
        尺, 號, q, g = ('貼題', '—', 目標, None)
    白 = 白名單快取()
    針 = 探針(白)
    針.裝()
    t0 = time.time()
    針.起()
    r, ev = 解一題(q, 取讀解=True)
    讀過 = 針.停()
    秒 = time.time() - t0
    判 = 引擎().判(r['答'], g, r.get('步驟')) if g is not None else '—'
    印(f"== 看 {號}（{尺}）答 {(r['答'] if r['答'] is not None else '—')}／標 {g or '—'} → {判}；欄 {r['欄']}；路 {r['路'] or '—'}；{秒:.1f}s")
    印('題：' + re.sub('\\s+', ' ', q)[:300])
    帳, 組表 = (變更帳(), 上位組())
    邊列 = 邊界()
    率 = 邊界率(邊列)
    索引, 快 = 快照索引()
    統 = 事件統計(索引)
    句們 = 逐句(q, r, ev)
    印('\n-- 逐句（基本讀法事件；改寫＝讀法先把句子改成什麼）')
    沒讀 = []
    for o in 句們:
        if o['規則']:
            讀成 = '；'.join(o['讀成'])[:110]
            印(f"  {o['序']}. ✓ {o['句'][:90]}")
            印(f"       規則 {'、'.join(o['規則'])}" + (f"｜改寫 {o['改寫'][:60]}" if _正(o['改寫']) != _正(o['句']) else '') + (f'｜讀成 {讀成}' if 讀成 else ''))
        elif o['句'].endswith('?'):
            印(f"  {o['序']}. ？ {o['句'][:90]}（問句）")
        else:
            沒讀.append(o)
            印(f"  {o['序']}. ✗ {o['句'][:90]}" + (f"｜丟失：{o['丟失']}" if o['丟失'] else '｜沒有基本讀法事件'))
            if o['可讀']:
                印(f"       可讀欄 {o['可讀']}")
            for x in 最近邊界(o['句'], 邊列, 率):
                印(f'       最近規則 {x}')
    思 = [x for x in r.get('步驟', ()) if str(x).startswith('［思考迴圈］')]
    思工具 = re.findall('工具：(.+?)）', 思[0])[0].split('→') if 思 and '工具：' in 思[0] else []
    思拒 = None
    if 思 and '沒答' in 思[0]:
        思拒 = 思[0].split('：', 1)[-1]
    印('\n-- 執行順序（引擎路序；每句＝依序試過的讀法，最後一個＝採用）')
    for x in r.get('步驟', ()):
        x = str(x)
        if re.match('^［[^］]+］', x):
            印('  → ' + x[:150])
    for 名, v in (r.get('各路') or {}).items():
        if v.get('判') == '拒' and (not any((str(x).startswith(f'［{名}］') for x in r.get('步驟', ())))):
            印(f"  → ［{名}］拒：{str(v.get('拒因'))[:100]}")
    讀程 = [str(x) for x in (r.get('讀解') or {}).get('過程', ())]
    for x in 讀程:
        if re.search('樣板）$|^（|說法表|承諾|守門|擋|沒答', x):
            印('     英文讀解：' + x[:140])
    for e in ev:
        if not e['規則'].startswith('基本讀法 ') and e['規則'] not in ('引擎採用',):
            out = e.get('輸出') or {}
            印(f"     事件 {e['規則']} → " + (f"拒：{out.get('拒因')}" if out.get('拒因') else json.dumps(out, ensure_ascii=False)[:90]))
    印('\n-- 診斷')
    問 = [o for o in 句們 if o['句'].endswith('?')]
    主拒 = str((r.get('各路') or {}).get('英文讀解', {}).get('拒因') or '')
    if 沒讀:
        o = 沒讀[0]
        印(f"  卡在：讀句層（第 {o['序']} 句；共 {len(沒讀)} 句主讀法沒讀進）")
        印(f"  為什麼：{o['丟失'] or '沒有基本讀法事件'}" + (f"；可讀欄 {o['可讀']}" if o['可讀'] else ''))
        族 = re.findall('近似族 \\[([^\\]]+)\\]', o['可讀'] or '')
        近 = 最近邊界(o['句'], 邊列, 率, 1)
        if 族 and 族[0] != '—':
            印(f"  最接近但被擋：近似族「{族[0].split('：')[0]}」，擋它的條件：{族[0].split('：', 1)[-1]}")
        if 近:
            印(f'  最接近的現成規則：{近[0]}')
        印('  該補：' + (f"把近似族「{族[0].split('：')[0]}」的缺件補上（{族[0].split('：', 1)[-1]}）" if 族 and 族[0] != '—' else f"把 {近[0].split('（')[0]} 擴到這種句子" if 近 else '新句型（帳上沒有近似規則）'))
    elif r['答'] is None and re.search('問句|所求', 主拒):
        印(f"  卡在：問句層（{(問[0]['句'][:80] if 問 else '—')}）\n  為什麼：{主拒}\n  該補：問句所求（問句規則.py／思考迴圈_所求）")
    elif r['答'] is None:
        斷 = next((x for x in 讀程 if x.startswith('沒答')), 主拒)
        印(f'  卡在：解題層（句子都讀進了）；第一個斷點：{斷[:120]}' + (f'；思考迴圈：{思拒[:80]}' if 思拒 else ''))
        印('  該補：' + (f'思考迴圈工具（拒因 {思拒[:60]}）' if 思拒 else '解題積木（看上面斷點）'))
    else:
        印(f"  已答（{判}）；路 {r['路']}" + ('；主讀法仍沒讀進的句子：無' if not 沒讀 else ''))
    if 沒讀 and r['答'] is not None:
        印(f"  註：本題已由 {r['路']} 答出（{判}），上面是主讀法的缺口")
    印('\n-- 相關規則狀態')
    工開 = 思考迴圈工具開關()
    相關 = list(dict.fromkeys([n for o in 句們 for n in ['基本讀法 ' + x for x in o['規則']]] + [n for n in r.get('觸發', ()) if not n.startswith('基本讀法 ')] + [工開[t] for t in 思工具 if t in 工開]))
    for 名 in 相關:
        印(f'  ● {名}')
        for 行 in 規則狀態列(名, 帳, 率, 統, 組表) or ['（沒有帳／邊界／快照資料）']:
            印(f'      {行}')
    印(f"\n-- 本題查過的規則開關 {len(讀過)} 個（讀過≠有作用）：{'、'.join(sorted(讀過))[:300]}")
    有作用 = []
    if 試關 and 讀過:
        路字 = str(r.get('路') or '')
        候 = [n for n in sorted(讀過, key=lambda n: (n not in 相關, not (路字 and (n == 路字 or n.startswith(路字 + '_'))), n)) if not n.startswith('--') and n not in ('引擎後備秒', '觸發痕跡')]
        候 = [n for n in 候 if 帳.get(n, {}).get('預設') != '關'][:試關]
        for n in 候:
            r2, _ = 解一題(q, [f'{n}=0'])
            if r2['答'] != r['答'] or r2['欄'] != r['欄']:
                有作用.append((n, r2['答'], r2['欄']))
        印(f'  試關 {len(候)} 個（=0 重跑）；答案或欄位會變的：' + ('、'.join((f"{n}（關了→{(a if a is not None else '—')}／{c}）" for n, a, c in 有作用)) or '無'))
        for n, _, _ in 有作用:
            if n not in 相關:
                印(f'  ● {n}')
                for 行 in 規則狀態列(n, 帳, 率, 統, 組表) or ['（沒有帳／邊界／快照資料）']:
                    印(f'      {行}')
    關鍵 = []
    for o in 沒讀:
        if o['可讀']:
            關鍵 += re.findall('近似族 \\[([^：\\]]+)', o['可讀'])
    關鍵 += [re.sub('（.*', '', t) for t in 思工具]
    for 名 in 相關:
        組, _ = 找組(名, 組表)
        if 組:
            關鍵.append(re.sub('^[A-Z]\\.\\s*', '', 組).split('（')[0][:6])
    未, 鍵 = 同區域未解(q, 關鍵, 號, 思拒)
    印(f"\n-- 同區域還沒解的題（關鍵字 {'、'.join(鍵) or '—'}）")
    for 號2, 檔, 行 in 未:
        印(f'  {號2:<16}{檔}｜{行}')
    if not 未:
        印('  （帳裡沒找到同區域題號）')
    碑 = 墓碑(鍵, 相關 + [n for n, _, _ in 有作用], 號)
    印(f'\n-- 同區歷史反例（墓碑；補完規則先拿這些跑：驗 會自動帶進池）')
    for x in 碑:
        印(f"  {x['題號']:<16}{x['來源']}｜{x['說明']}")
    if not 碑:
        印('  （沒有）')
    if 快:
        印(f'\n（快照：{快.parent.name}\\{快.name}，開發半＋外池；邊界地圖 {len(邊列)} 筆）')

def _取旗(a, 旗, 預=None):
    if 旗 in a:
        i = a.index(旗)
        v = a[i + 1]
        del a[i:i + 2]
        return v
    return 預

def 資源危險():
    p = 共用 / '系統資源.md'
    try:
        return '危險' in p.read_text(encoding='utf-8').splitlines()[2]
    except Exception:
        return False
回歸集們 = (('回歸GPT', 分層 / 'GPT新題_1207.jsonl'), ('回歸外部', 分層 / 'GPT外部回歸_1208.jsonl'))

def 外判(答, 標):

    def 數(s):
        return sorted((round(float(x.replace(',', '')), 6) for x in re.findall('-?\\d+(?:,\\d{3})*(?:\\.\\d+)?', str(s))))
    if 答 is None:
        return '對' if 標 == '拒' else '拒'
    if 標 == '拒':
        return '錯'
    return '對' if 數(答) == 數(標) else '錯'

def 候選池(名, 拒樣, 對照, 含, 指定, 種子=1207, 全外池=False, train含=0, 回歸=True):
    索引, _ = 快照索引()
    帳 = 變更帳()
    t = train題()
    外 = {k: (q, g) for k, q, g, _ in 引擎().題集('外池') if k not in 禁號()}
    池 = collections.OrderedDict()
    if 回歸:
        for 尺, p in 回歸集們:
            if p.exists():
                for l in p.read_text(encoding='utf-8').splitlines():
                    if l.strip():
                        d = json.loads(l)
                        池[f"{尺}:{d['題號']}"] = (尺, d['題目'], str(d['標答']), '回歸集')
    pat0 = re.compile(含, re.I) if 含 else None
    if 全外池:
        for k, (q, g) in 外.items():
            if not pat0 or pat0.search(q):
                池.setdefault(k, ('外池', q, g, '全外池'))
    if train含:
        候t = [k for k, (q, g) in t.items() if not pat0 or pat0.search(q)]
        random.Random(種子).shuffle(候t)
        for k in 候t[:train含]:
            池.setdefault(k, ('train', *t[k], 'train含'))
    for 號 in 指定:
        if 號 in 禁號():
            continue
        if 號 in t:
            池[號] = ('train', *t[號], '指定')
        elif 號 in 外:
            池[號] = ('外池', *外[號], '指定')
    函式 = set(帳.get(名, {}).get('函式', ())) - {'開', '服務', 'main', '_解', '一題', '跑', '算', 'f', '__init__'}
    if 函式:
        for 號, d in 索引.items():
            if 號 in 外 and any((any((f in e.split() for f in 函式)) for e in d['事件'])):
                池.setdefault(號, ('外池', *外[號], '事件命中'))
    pat = re.compile(含, re.I) if 含 else None
    rnd = random.Random(種子)
    拒外 = [k for k, d in 索引.items() if d['判'] == '-' and k in 外 and (not pat or pat.search(外[k][0]))]
    拒train = []
    p = 分層 / '落實全量.jsonl'
    if p.exists():
        for l in p.read_text(encoding='utf-8').splitlines():
            d = json.loads(l)
            if d.get('主值') is None and d['題號'] in t and (not pat or pat.search(t[d['題號']][0])):
                拒train.append(d['題號'])
    rnd.shuffle(拒外)
    rnd.shuffle(拒train)
    半 = 拒樣 // 2
    for k in 拒外[:半]:
        池.setdefault(k, ('外池', *外[k], '拒答樣本'))
    for k in 拒train[:拒樣 - min(半, len(拒外))]:
        池.setdefault(k, ('train', *t[k], '拒答樣本'))
    註 = 白名單快取().get(名, '')
    鍵 = [re.sub('^(事件句正規|思考迴圈|讀解)_', '', 名)] + [k for _, k in _關鍵 if k in 註]
    碑 = 墓碑(鍵, [名], None, 上限=20)
    for x in 碑:
        號 = x['題號']
        if 號 in t:
            q, g = t[號]
        elif 號 in 外:
            q, g = 外[號]
        else:
            continue
        if x.get('換句'):
            舊句, 新句 = x['換句']
            if 舊句 in q:
                池.setdefault(號 + '#反例', ('反例', q.replace(舊句, 新句, 1), None, '墓碑反例'))
        else:
            池.setdefault(號, ('train' if 號 in t else '外池', q, g, '墓碑'))
    對們 = [k for k, d in 索引.items() if d['判'] == 'O' and k in 外 and (not pat or pat.search(外[k][0]))]
    rnd.shuffle(對們)
    for k in 對們[:對照]:
        池.setdefault(k, ('外池', *外[k], '對照'))
    return (池, {'拒外候': len(拒外), '拒train候': len(拒train)})

def _題指(q):
    import hashlib
    return hashlib.sha256(q.encode('utf-8')).hexdigest()[:20]

def 版指紋():
    import hashlib
    h = hashlib.sha256()
    for 參 in (['rev-parse', 'HEAD'], ['diff', 'HEAD', '--', '專案/手搓算術/語法模組/*.py', '專案/手搓算術/語法模組/**/*.json', '團隊參數.json']):
        r = subprocess.run(['git', '-C', str(共用), *參], capture_output=True, creationflags=NOWIN)
        h.update(r.stdout or b'')
    return h.hexdigest()

def 基線快取(指):
    p = 快取夾 / f'臂_{指[:16]}.jsonl'
    out = {}
    if p.exists():
        for l in p.read_text(encoding='utf-8').splitlines():
            if l.strip():
                d = json.loads(l)
                out[d['k']] = d['v']
    return out

def 存快取(指, k, v):
    快取夾.mkdir(parents=True, exist_ok=True)
    with open(快取夾 / f'臂_{指[:16]}.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps({'k': k, 'v': v}, ensure_ascii=False) + '\n')

def 變形們(q, 上限=5):
    import importlib
    探 = importlib.import_module('分層.邊界探測') if (根 / '分層' / '__init__.py').exists() else None
    if 探 is None:
        sys.path.insert(0, str(分層))
        import 邊界探測 as 探
    from 句子成分 import 切句
    句們 = [x.strip() for x in 切句(q, 模式='句號') if x.strip()]
    out = []
    for 種 in ('數字改大', '同義動詞', '過去改現在', '單複互換', '插入片語', '主動改被動'):
        for i, s in enumerate(句們):
            if s.endswith('?') or not re.search('\\d', s) or s not in q:
                continue
            try:
                x = 探.擾動函式[種](s, {'前文': ' '.join(句們[:i])})
            except Exception:
                x = None
            if x and x[0] != s:
                out.append((種, q.replace(s, x[0], 1), x[1]))
                break
        if len(out) >= 上限:
            break
    return out

def 驗(參):
    if not 參:
        raise SystemExit('驗 要給開關名')
    名 = 參.pop(0)
    拒樣 = int(_取旗(參, '--拒樣', '120'))
    對照 = int(_取旗(參, '--對照', '40'))
    含 = _取旗(參, '--含')
    指定 = [x for x in (_取旗(參, '--題', '') or '').split(',') if x]
    變形題 = int(_取旗(參, '--變形題', '5'))
    雲門檻 = int(_取旗(參, '--雲門檻', '600'))
    train含 = int(_取旗(參, '--train含', '0'))
    全外池 = '--全外池' in 參
    回歸 = '--不回歸' not in 參
    白 = 白名單快取()
    if 名 not in 白:
        印(f'注意：{名} 不在 引擎服務.開關白名單（服務那邊關不掉；登 會提醒加）')
    關 = f'{名}' if 名.startswith('--') else f'{名}=0'
    池, 計 = 候選池(名, 拒樣, 對照, 含, 指定, 全外池=全外池, train含=train含, 回歸=回歸)
    印(f"== 驗 {名}：候選池 {len(池)} 題（{dict(collections.Counter((v[3] for v in 池.values())))}；可抽拒答 外池 {計['拒外候']}／train {計['拒train候']}）")
    if len(池) > 雲門檻 or 資源危險():
        印(f'池 {len(池)} 題 > --雲門檻 {雲門檻} 或記憶體危險 → 不在本機跑。Kaggle：python -B -X utf8 專案\\團隊系統\\雲端量測.py 打包／上傳／送（目前雲端量測是單臂全量；要兩臂請各打一包、其中一包 團隊參數 設 {名}=0，再用 雲端量測.py 比對）')
        return
    針 = 探針(set(白) | {名})
    針.裝()
    t0 = time.time()
    指 = 版指紋()
    快 = 基線快取(指)
    印(f'  版指紋 {指[:12]}（HEAD＋語法模組未提交改動）；快取已有 {len(快)} 筆（同程式、同開關、同題文直接沿用，不重算）')
    沿用 = 0

    def 跑(q, g, 臂, 尺=''):
        nonlocal 沿用
        k = f'{臂}|{_題指(q)}'
        if k in 快 and '路' in 快[k]:
            v = dict(快[k])
            沿用 += 1
        else:
            針.起()
            try:
                r = 引擎().解(q, None if 臂 == '新' else [關])
            except Exception as e:
                r = {'答': None, '欄': '拒', '拒因': f'{type(e).__name__}: {e}', '步驟': []}
            讀 = 名 in 針.停()
            v = {'答': None if r['答'] is None else str(r['答']), '欄': r['欄'], '讀': 讀, '路': r.get('路'), '步驟': [str(x) for x in r.get('步驟', ())]}
            快[k] = v
            存快取(指, k, v)
            v = dict(v)
        答 = v['答'] if v['欄'] == '主' else None
        if g is None:
            v['判'] = '—'
        elif 尺 == '回歸外部' or g == '拒':
            v['判'] = 外判(答, g)
        else:
            v['判'] = 引擎().判(答, g, v.get('步驟'))
        v.pop('步驟', None)
        return v
    新 = {}
    for i, (號, (尺, q, g, 由)) in enumerate(池.items(), 1):
        新[號] = {'尺': 尺, '由': 由, **跑(q, g, '新', 尺)}
        if i % 25 == 0:
            印(f"  新臂 {i}/{len(池)}，觸發 {sum((1 for v in 新.values() if v['讀']))}，{time.time() - t0:.0f}s")
    觸 = [k for k, v in 新.items() if v['讀']]
    印(f'  新臂完：{len(池)} 題，查過 {名} 的（觸發子集）{len(觸)} 題，{time.time() - t0:.0f}s')
    if not 觸:
        印(f'  觸發子集 0：可能這個開關在匯入時讀（探針看不到）、或候選池沒碰到它。改用 --題 指定、--含 過濾，或整池兩臂（--雲門檻）')
    舊 = {}
    for 號 in 觸:
        尺, q, g, 由 = 池[號]
        舊[號] = 跑(q, g, f'舊{關}', 尺)
    印(f'  舊臂完：{len(觸)} 題；沿用快取 {沿用} 筆；{time.time() - t0:.0f}s')
    碑變 = [號 for 號 in 觸 if 池[號][3] == '墓碑反例' and 舊[號]['答'] != 新[號]['答']]
    碑錯 = [號 for 號 in 觸 if 池[號][3] == '墓碑' and 新[號]['判'] == '錯']
    觸 = [號 for 號 in 觸 if 池[號][3] != '墓碑反例']
    救, 錯, 退, 變, 等 = ([], [], [], [], 0)
    for 號 in 觸:
        a, b = (舊[號], 新[號])
        if b['判'] == '對' and a['判'] != '對':
            救.append(號)
        elif b['判'] == '錯' and a['判'] != '錯':
            錯.append(號)
        elif a['判'] == '對' and b['判'] == '拒':
            退.append(號)
        if a['答'] is not None and a['欄'] == '主':
            if a['答'] == b['答'] and b['欄'] == '主':
                等 += 1
            else:
                變.append(號)
    舊有答 = sum((1 for 號 in 觸 if 舊[號]['答'] is not None and 舊[號]['欄'] == '主'))
    印(f'\n-- 兩臂（觸發子集 {len(觸)} 題；舊臂＝{關}）')
    印(f"  救 {len(救)}：{'、'.join(救[:15]) or '—'}")
    印(f"  新錯 {len(錯)}：{'、'.join(錯[:15]) or '—'}")
    印(f"  退（對→拒）{len(退)}：{'、'.join(退[:15]) or '—'}")
    印(f'  等價：舊臂主答欄有答 {舊有答} 題，答案不變 {等} 題' + (f"；變了 {len(變)}：{'、'.join(變[:10])}" if 變 else '（全等）'))
    路變 = [號 for 號 in 觸 if (舊[號].get('路') or '') != (新[號].get('路') or '')]
    印(f'  路變（換別條先答；Gemini ② 順序依賴）{len(路變)}：' + ('、'.join((f"{號}（{舊[號].get('路') or '拒'}→{新[號].get('路') or '拒'}）" for 號 in 路變[:10])) or '—'))
    回歸結 = {}
    for 尺0, _ in 回歸集們:
        號們 = [號 for 號, v in 新.items() if v['尺'] == 尺0]
        if not 號們:
            continue
        新計 = collections.Counter((新[號]['判'] for 號 in 號們))
        舊計 = collections.Counter(((舊[號] if 號 in 舊 else 新[號])['判'] for 號 in 號們))
        回歸結[尺0] = {'新': dict(新計), '舊': dict(舊計), '錯題': [號 for 號 in 號們 if 新[號]['判'] == '錯']}
        印(f"  {尺0} {len(號們)} 題：新臂 對 {新計['對']}／錯 {新計['錯']}／拒 {新計['拒']}；舊臂 對 {舊計['對']}／錯 {舊計['錯']}／拒 {舊計['拒']}" + (f"；新臂錯 {'、'.join(回歸結[尺0]['錯題'][:8])}" if 回歸結[尺0]['錯題'] else ''))
    n碑 = sum((1 for v in 池.values() if v[3] in ('墓碑', '墓碑反例')))
    印(f"  墓碑（同區歷史反例）{n碑} 題：新臂答錯 {len(碑錯)}：{'、'.join(碑錯) or '—'}；反例句兩臂答案不同 {len(碑變)}：{'、'.join(碑變) or '—'}")
    印(f'\n-- 換數字／換說法（救回題前 {變形題} 題，每題 3～5 個邊界探測擾動；只跑新臂）')
    變結 = []
    for 號 in 救[:變形題]:
        尺, q, g, 由 = 池[號]
        原 = 新[號]['答']
        for 種, q2, 說 in 變形們(q):
            r = 引擎().解(q2)
            答 = str(r['答']) if r['欄'] == '主' and r['答'] is not None else None
            if 種 == '數字改大':
                ok = 答 is not None and 答 != 原
            else:
                ok = 答 == 原
            變結.append({'題號': 號, '擾動': 種, '改': 說, '答': 答, '原答': 原, '過': ok})
            印(f"  {號} {種}（{說}）→ {(答 if 答 is not None else '拒')} {('✓' if ok else '✗')}")
    if not 救:
        印('  （沒有救回題，略過）')
    過 = sum((1 for x in 變結 if x['過']))
    門 = len(錯) <= len(救) / 10
    if not 救 and (not 錯) and (not 變) and (not 路變):
        判定 = '等價（觸發子集答案、路全同；重構／合併可收）'
    elif not 救 and (not 錯):
        判定 = '無效益（觸發子集內沒救也沒錯）'
    else:
        判定 = ('可進主答欄' if 門 else '不可進主答欄（錯 > 救 1/10；照預設開、改通報欄或修）') + f'：救 {len(救)}／錯 {len(錯)}'
    印(f'\n== 淨效益：救 {len(救)}、新錯 {len(錯)}、退 {len(退)}；變形 {過}/{len(變結)} 過；判定 {判定}')
    驗夾.mkdir(exist_ok=True)
    結 = {'開關': 名, '時間': datetime.now().strftime('%m-%d %H:%M'), '池': len(池), '觸發': len(觸), '救': 救, '新錯': 錯, '退': 退, '等價': {'舊有答': 舊有答, '不變': 等, '變': 變}, '變形': 變結, '判定': 判定, '路變': 路變, '回歸': 回歸結, '參數': {'拒樣': 拒樣, '對照': 對照, '含': 含, '題': 指定, '全外池': 全外池, 'train含': train含}, '秒': round(time.time() - t0)}
    (驗夾 / f"{名.strip('-')}.json").write_text(json.dumps(結, ensure_ascii=False, indent=1), encoding='utf-8')
    印(f"（存 {驗夾 / (名.strip('-') + '.json')}；{結['秒']}s）")
規則帳檔 = 白板 / '補規則帳.jsonl'

def 記帳(列: dict) -> str:
    舊 = [json.loads(l) for l in 規則帳檔.read_text(encoding='utf-8').splitlines() if l.strip()] if 規則帳檔.exists() else []
    號 = f'R{len(舊) + 1:04d}'
    列 = {'號': 號, '時間': datetime.now().strftime('%m-%d %H:%M'), **列}
    with open(規則帳檔, 'a', encoding='utf-8') as f:
        f.write(json.dumps(列, ensure_ascii=False) + '\n')
    return 號

def 開關位置(名, 上限=6):
    out = []
    pat = re.compile('["\']' + re.escape(名.lstrip('-')) + '[="\']')
    for p in sorted(根.glob('*.py')):
        try:
            for i, 行 in enumerate(p.read_text(encoding='utf-8').splitlines(), 1):
                if pat.search(行):
                    out.append(f'{p.name}:{i}')
                    if len(out) >= 上限:
                        return out
        except (OSError, UnicodeDecodeError):
            continue
    return out

def 讀收據(路):
    p = Path(路)
    txt = p.read_text(encoding='utf-8')
    if p.suffix == '.jsonl':
        救, 錯, 退, n = ([], [], [], 0)
        for l in txt.splitlines():
            if not l.strip():
                continue
            d = json.loads(l)
            舊判, 新判 = (d.get('舊判'), d.get('新判'))
            if 舊判 is None and '標' in d:
                舊判 = '拒' if d.get('舊') in (None, '') else '對' if str(d['舊']) == str(d['標']) else '錯'
                新判 = '拒' if d.get('新') in (None, '') else '對' if str(d['新']) == str(d['標']) else '錯'
            n += 1
            if 新判 == '對' and 舊判 != '對':
                救.append(d['題號'])
            elif 新判 == '錯' and 舊判 != '錯':
                錯.append(d['題號'])
            elif 舊判 == '對' and 新判 == '拒':
                退.append(d['題號'])
        return {'觸發': n, '救': 救, '新錯': 錯, '退': 退, '判定': f'收據 {p.name}：{n} 題', '來源': str(p)}
    v = json.loads(txt)
    return {'觸發': v.get('觸發', len(v.get('救', [])) + len(v.get('新錯', []))), '救': list(v.get('救', [])), '新錯': list(v.get('新錯', [])), '退': list(v.get('退', [])), '判定': v.get('判定', f'收據 {p.name}'), '時間': v.get('時間'), '池': v.get('池'), '開關': v.get('開關'), '來源': str(p)}

def 登(參):
    if len(參) < 2:
        raise SystemExit('登 <開關名> "<說明>" [--上位 組] [--誰 名] [--收據 檔] [--位置 檔:行]')
    上位 = _取旗(參, '--上位')
    誰 = _取旗(參, '--誰', '人（未註明）')
    收據 = _取旗(參, '--收據')
    位置參 = _取旗(參, '--位置')
    例題 = _取旗(參, '--例')
    例標 = _取旗(參, '--例標')
    名, 說明 = (參[0], 參[1])
    p = 驗夾 / f"{名.strip('-')}.json"
    v = None
    if 收據:
        v = 讀收據(收據)
        印(f"收據：{v['來源']}（觸發 {v['觸發']}；救 {len(v['救'])}、新錯 {len(v['新錯'])}、退 {len(v['退'])}）")
    elif p.exists():
        v = json.loads(p.read_text(encoding='utf-8'))
    有效 = bool(v) and v.get('開關', 名) == 名 and (v.get('觸發', 0) > 0)
    淨 = ''
    if 有效:
        淨 = f"補規則工作台 {('收據' if 收據 else '驗')} {v.get('時間') or ''}：池 {v.get('池') or '—'}／觸發 {v['觸發']}；救 {len(v['救'])}、新錯 {len(v['新錯'])}、退 {len(v['退'])}；{v.get('判定', '')}"
        備註 = 說明 + '｜' + 淨 + '｜本機快驗；全量待補驗（Kaggle 雲端量測）'
        r = subprocess.run([sys.executable, '-B', '-X', 'utf8', str(HERE / '規則變更帳.py'), '--補驗', 名, 備註], capture_output=True, encoding='utf-8', errors='replace', creationflags=NOWIN, cwd=str(根))
        印((r.stdout or '').strip() or (r.stderr or '')[-400:])
    else:
        印(f'注意：{收據 or p.name} 無此開關的有效觸發結果；只登說明，補驗狀態維持原值')
    位置 = [位置參] if 位置參 else 開關位置(名)
    號 = 記帳({'規則': 名, '誰': 誰, '來源類': '人', '說明': 說明, '救': (v or {}).get('救', []) if 有效 else [], '壞': (v or {}).get('新錯', []) + (v or {}).get('退', []) if 有效 else [], '位置': 位置, '淨效益': 淨 or '未驗', '收據': (v or {}).get('來源') or (str(p) if 有效 else None)})
    印(f"規則帳：{號}（白板\\補規則帳.jsonl；位置 {'、'.join(位置) or '—'}）")
    if 名 not in 白名單快取():
        印(f'提醒：{名} 未登記；請在 宣告/引擎服務開關/ 新增該功能的 JSON，內容為 {{"{名}": "誰、日期、說明與預設值"}}')
    else:
        印(f'白名單：{名} 已在 引擎服務.開關白名單')
    組表 = 上位組()
    組, _ = 找組(名, 組表)
    候 = 上位 or (f'{組}（自動猜，待確認）' if 組 else '（未定，待確認）')
    帳檔 = 白板 / '單句型規則帳.md'
    原 = 帳檔.read_bytes()
    nl = '\r\n' if b'\r\n' in 原 else '\n'
    頭 = '## 補規則工作台登記（工具\\補規則.py 登 寫入；候選上位標「待確認」的要人看）'
    加 = [] if 原.endswith(b'\n') else ['']
    if 頭.encode('utf-8') not in 原:
        加 += ['', 頭, '| 規則 | 候選上位 | 登記日 | 說明 | 淨效益 |', '|---|---|---|---|---|']
    加.append(f"| {名} | {候} | {date.today():%m-%d} | {號}：{說明.replace('|', '/')} | {淨.replace('|', '/') or '未驗'} |")
    with open(帳檔, 'ab') as f:
        f.write((nl.join(加) + nl).encode('utf-8'))
    印(f'單句型規則帳：已加一列（候選上位 {候}）')
    _自動譜(名)
    _自動同構(名, (v or {}).get('救', []) if 有效 else [], 例題, 例標)

def _訂正位置(id_):
    候 = [根 / '英文階梯' / '訂正候選.jsonl']
    if os.environ.get('訂正候選檔'):
        候.insert(0, Path(os.environ['訂正候選檔']))
    for p in 候:
        try:
            for i, l in enumerate(p.read_text(encoding='utf-8').splitlines(), 1):
                if f'"id": "{id_}"' in l:
                    return f'{(p.relative_to(根) if 根 in p.parents else p)}:{i}'
        except (OSError, UnicodeDecodeError):
            continue
    return f'英文階梯\\訂正候選.jsonl id={id_}（自學服務版本庫；回復＝訂正候選關={id_}）'

def 登訂正(參):
    吃帳 = 分層 / 'GPT訂正吃帳.jsonl'
    if not 吃帳.exists():
        印('沒有 分層\\GPT訂正吃帳.jsonl')
        return
    已 = set()
    if 規則帳檔.exists():
        已 = {json.loads(l).get('規則') for l in 規則帳檔.read_text(encoding='utf-8').splitlines() if l.strip()}
    n = 0
    for l in 吃帳.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        d = json.loads(l)
        if d.get('狀態') != '生效' or not d.get('id'):
            continue
        名 = f"GPT訂正:{d['id']}"
        if 名 in 已:
            continue
        舊題 = d.get('舊題') or {}
        號 = 記帳({'規則': 名, '誰': 'GPT 訂正（GPT出題監看 吃訂正）', '來源類': 'GPT 訂正', '說明': d.get('寫法') or d.get('訂正行'), '救': [d['題號']], '壞': [], '救數': 舊題.get('救'), '壞數': 舊題.get('壞'), '位置': [_訂正位置(d['id'])], '淨效益': f"舊題檢測（外池＋train＋GPT 觸發子集）{舊題.get('題數')} 題 救 {舊題.get('救')} 壞 {舊題.get('壞')}；吃時 {d.get('吃時')}", '收據': '分層\\GPT訂正吃帳.jsonl'})
        已.add(名)
        n += 1
        印(f"  {號} {名}｜{(d.get('寫法') or '')[:80]}")
    印(f'登訂正：新登 {n} 條（規則帳 白板\\補規則帳.jsonl）')
_整理排除 = re.compile('發布|封存|讀題統合|讀題整合|測試|__pycache__|Kaggle|正版卡|組題器|網路讀題|吸收讀題|積木架構|讀法收割|補積木小助手|詞分類|知識庫|語形|入口體檢|英文階梯|自動放積木|候選規則')

def 整理檔們(全=False):
    if 全:
        return [p for p in 根.rglob('*.py') if not _整理排除.search(str(p.relative_to(根)))]
    out = sorted(根.glob('*.py'))
    for 子 in ('資訊句', '句法讀題'):
        out += sorted((根 / 子).glob('*.py'))
    return out

def _規整(s):
    s = s.lower().replace('\\ ', ' ').replace('\\s+', ' ').replace('\\s', ' ')
    s = re.sub('\\\\b|\\(\\?:|\\(\\?i\\)|\\)\\?|\\?', ' ', s)
    return s

def _區詞(區):
    import 概念詞 as K
    節們 = K.節點們()
    if 區 in 節們:
        家 = [n for n in 節們 if n == 區 or n.startswith(區 + '·') or n.startswith(區)]
        片 = {}
        for n in 家:
            for d in K._說法行(n):
                if d.get('正規'):
                    continue
                if d.get('詞類') == '動詞':
                    頭, *尾 = d['詞'].split()
                    for 形 in K.詞形(頭):
                        片[' '.join([形, *尾])] = d['詞']
                else:
                    片[d['詞']] = d['詞']
        return (f"概念節點 {區}（家族 {'、'.join(家)}）", 片, 區, [])
    詞們 = [w.strip() for w in re.split('[,，、]', 區) if w.strip()]
    片, 原們 = ({}, [])
    for w in 詞們:
        片[w.lower()] = w
        if ' ' not in w:
            形 = K.詞形(w.lower())
            if len(形) > 1:
                原們.append(w.lower())
                for x in 形:
                    片[x] = w
    return (f"詞 {'、'.join(詞們)}", 片, None, 原們)

def _所在函式(樹行, 行號):
    best = None
    for 起, 迄, 名 in 樹行:
        if 起 <= 行號 <= 迄 and (best is None or 起 >= best[0]):
            best = (起, 迄, 名)
    return best

def _函式表(src):
    import ast
    try:
        樹 = ast.parse(src)
    except SyntaxError:
        return []
    out = []
    for n in ast.walk(樹):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            起 = min([n.lineno] + [d.lineno for d in n.decorator_list])
            out.append((起, n.end_lineno, n.name, n.lineno))
    return [(a, b, c) for a, b, c, _ in out]

def _組們(行):
    組 = []
    for m in re.finditer('\\((?:\\?:|\\?P<\\w+>)?([^()]*\\|[^()]*)\\)', 行):
        組.append([_規整(t).strip() for t in m.group(1).split('|')])
    字串 = re.findall('["\']([A-Za-z][A-Za-z\' ]{0,30})["\']', 行)
    if len(字串) >= 2:
        組.append([x.lower() for x in 字串])
    return 組

def _詞形群(組, 只原=None):
    if str(根 / '語形') not in sys.path:
        sys.path.insert(0, str(根 / '語形'))
    import 還原 as R
    群 = collections.defaultdict(set)
    for t in 組:
        if not re.fullmatch('[a-z]+', t or ''):
            continue
        for 詞性, 原, *_ in R._候選(t):
            if 詞性 == 'v':
                群[原].add(t)
    return {k: sorted(v) for k, v in 群.items() if len(v) >= 2 and (not 只原 or k in 只原)}

class _行追蹤:

    def __init__(self, 目標):
        self.目標 = 目標
        self.到 = collections.Counter()
        self.出 = collections.Counter()
        self.進 = collections.Counter()
        self._本題到, self._本題出, self._本題進 = (set(), set(), set())

    def 題始(self):
        self._本題到, self._本題出, self._本題進 = (set(), set(), set())

    def 題終(self):
        for k in self._本題到:
            self.到[k] += 1
        for k in self._本題出:
            self.出[k] += 1
        for k in self._本題進:
            self.進[k] += 1
        return set(self._本題到)
    _碼: dict = {}

    def __call__(self, frame, event, arg):
        if event != 'call':
            return None
        c = frame.f_code
        k = self._碼.get(c)
        if k is None:
            k = self._碼[c] = (os.path.normcase(os.path.abspath(c.co_filename)), c.co_firstlineno)
        行們 = self.目標.get(k)
        if 行們 is None:
            return None
        self._本題進.add(k)

        def 局(f, ev, a):
            if ev == 'line' and f.f_lineno in 行們:
                self._本題到.add((k[0], f.f_lineno))
            elif ev == 'return' and a not in (None, False, (), [], {}, ''):
                self._本題出.add(k)
            return 局
        return 局

def 整理(參):
    跑數 = int(_取旗(參, '--跑', '40'))
    出 = _取旗(參, '--出')
    全 = '--全' in 參
    參 = [x for x in 參 if x != '--全']
    if not 參:
        raise SystemExit('整理 <區>：概念節點名（起點）／逗號分隔的詞（give,gave）／開關名')
    區 = ' '.join(參)
    if str(根 / '語形') not in sys.path:
        sys.path.insert(0, str(根 / '語形'))
    import 概念詞 as K
    標題, 片, 節點, 原們 = _區詞(區)
    if not 片:
        raise SystemExit(f'{區}：不是概念節點，也拆不出詞')
    基底 = {d['詞'] for n, nd in K.節點們().items() if 節點 and n.startswith(節點) and (not nd.get('上位')) for d in K._說法行(n)} if 節點 else set()
    印(f'== 整理 {標題}；片語 {len(片)} 個（含自動展開的詞形）；只列不改')
    片序 = sorted(片, key=len, reverse=True)
    片RE = re.compile('(?<![a-z])(' + '|'.join((re.escape(x) for x in 片序)) + ')(?![a-z])')
    手寫, 已接, 詞形行, 不規表, 函式們 = ([], [], [], [], {})
    檔們 = 整理檔們(全)
    for p in 檔們:
        if p.name == '概念詞.py':
            continue
        try:
            src = p.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError):
            continue
        if not 片RE.search(_規整(src)) and (not (原們 and any((w in src for w in 原們)))):
            continue
        函 = _函式表(src)
        行們 = src.splitlines()
        for i, 行 in enumerate(行們, 1):
            s = 行.strip()
            if s.startswith('#'):
                continue
            碼 = re.split('\\s#\\s|\\s{2,}#', 行)[0]
            規 = _規整(碼)
            中 = sorted({片[m.group(1)] for m in 片RE.finditer(規)})
            if '概念詞.' in 碼:
                已接.append({'位置': f'{p.relative_to(根)}:{i}', '碼': s[:110]})
                continue
            for 組 in _組們(碼):
                群 = _詞形群(組, set(原們) | ({w.split()[0] for w in 片.values() if ' ' in w} if 節點 else set()) or None)
                for 原, 形們 in 群.items():
                    if 中 or 原們:
                        詞形行.append({'位置': f'{p.relative_to(根)}:{i}', '原形': 原, '形': 形們})
            if len(re.findall('"([a-z]+)":\\s*"([a-z]+)"', 碼)) >= 3:
                對 = re.findall('"([a-z]+)":\\s*"([a-z]+)"', 碼)
                if sum((1 for a, b in 對 if a != b and any((x[0] == 'v' and x[1] == b for x in __import__('還原')._候選(a))))) >= 3:
                    不規表.append({'位置': f'{p.relative_to(根)}:{i}', '對數': len(對), '例': '、'.join((f'{a}→{b}' for a, b in 對[:4]))})
            if len(中) < (1 if 原們 else 2) or not re.search('[\\"\'|]', 碼) or (基底 and (not set(中) & 基底)):
                continue
            多 = []
            for 組 in _組們(碼):
                if any((片RE.fullmatch(t or '') for t in 組)):
                    多 += [t for t in 組 if t and (not 片RE.fullmatch(t))]
            fn = _所在函式(函, i)
            rec = {'位置': f'{p.relative_to(根)}:{i}', '檔': str(p), '行': i, '詞': 中, '多出': sorted(set(多))[:6], '函式': fn[2] if fn else '（模組層，匯入時執行）', '函式起': fn[0] if fn else None, '碼': s[:120]}
            手寫.append(rec)
            if fn:
                函式們.setdefault((os.path.normcase(str(p)), fn[0]), set()).add(i)
    表行 = []
    tp = 根 / '英文階梯' / '說法表.jsonl'
    for i, l in enumerate(tp.read_text(encoding='utf-8').splitlines(), 1):
        if not l.strip():
            continue
        d = json.loads(l)
        說 = d.get('說法', '')
        if '{起點' in 說 and 節點:
            已接.append({'位置': f'英文階梯\\說法表.jsonl:{i}', '碼': f"{d.get('族')}｜{說[:70]}"})
            continue
        中 = sorted({片[m.group(1)] for m in 片RE.finditer(_規整(說))})
        if len(中) >= 2:
            表行.append({'位置': f'英文階梯\\說法表.jsonl:{i}', '族': d.get('族'), '詞': 中})
    跑結 = {}
    if 跑數 and 函式們 and (not 資源危險()):
        pat = re.compile('(?i)(?<![a-z])(' + '|'.join((re.escape(x) for x in 片序)) + ')(?![a-z])')
        外 = [(k, q, g) for k, q, g, _ in 引擎().題集('外池') if k not in 禁號() and pat.search(q)]
        tr = [(k, q, g) for k, (q, g) in train題().items() if pat.search(q)]
        rnd = random.Random(1208)
        rnd.shuffle(外)
        rnd.shuffle(tr)
        題們 = 外[:跑數 // 2] + tr[:跑數 - min(len(外), 跑數 // 2)]
        印(f'-- 執行期：抽含關鍵詞的 外池 {min(len(外), 跑數 // 2)}／train {len(題們) - min(len(外), 跑數 // 2)} 題（候選 外池 {len(外)}／train {len(tr)}），追蹤 {sum((len(v) for v in 函式們.values()))} 行')
        追 = _行追蹤(函式們)
        import threading
        t0 = time.time()
        路計 = collections.Counter()
        for k, q, g in 題們:
            追.題始()
            sys.settrace(追)
            threading.settrace(追)
            try:
                r = 引擎().解(q)
            except Exception:
                r = {'答': None, '欄': '拒', '路': None}
            finally:
                sys.settrace(None)
                threading.settrace(None)
            到 = 追.題終()
            路計[r.get('路') or '拒'] += 1
            for 檔, 行 in 到:
                跑結.setdefault((檔, 行), []).append((k, r.get('路') or '拒'))
        印(f'   {len(題們)} 題 {time.time() - t0:.0f}s；路 {dict(路計)}')
    elif 跑數 and 資源危險():
        印('-- 執行期：記憶體危險，略過（只做靜態）')
    從沒, 搶先, 有出 = ([], [], [])
    已跑 = '追' in locals()
    if 已跑:
        for rec in 手寫:
            if rec['函式起'] is None:
                continue
            k = (os.path.normcase(rec['檔']), rec['函式起'])
            到 = 跑結.get((k[0], rec['行']), [])
            if not 到:
                從沒.append(rec)
            elif 追.出[k] == 0:
                rec['到'] = len(到)
                rec['答路'] = dict(collections.Counter((x[1] for x in 到)))
                搶先.append(rec)
            else:
                rec['到'], rec['出'] = (len(到), 追.出[k])
                有出.append(rec)
    檔數 = len({r['位置'].split(':')[0] for r in 手寫})
    印(f'\n① 手寫一套（同一組詞各檔自己寫；{檔數} 個檔 {len(手寫)} 行，說法表 {len(表行)} 行；已接概念詞 {len(已接)} 處）')
    集 = collections.defaultdict(list)
    for r in 手寫:
        集[tuple(r['詞'])].append(r['位置'])
    for 詞組, 位們 in sorted(集.items(), key=lambda kv: -len(kv[1]))[:8]:
        印(f"   {len(位們)} 處寫同一組 {len(詞組)} 詞〔{'／'.join(詞組)[:70]}〕：{'、'.join(位們[:4])}{(' …' if len(位們) > 4 else '')}")
    多 = collections.Counter((x for r in 手寫 for x in r['多出']))
    if 多:
        印(f"   各處多出來的詞（衍生節點候選）：{'、'.join((f'{w}×{n}' for w, n in 多.most_common(8)))}")
    for r in 表行[:5]:
        印(f"   說法表 {r['位置']}（{r['族']}）內嵌 {'／'.join(r['詞'])} → 改 {{{節點 or '節點'}…}} 佔位")
    印(f'\n② 手寫詞形 {len(詞形行)} 處、手寫不規則表 {len(不規表)} 個（→ 概念詞.詞形(原形)）')
    for r in 詞形行[:6]:
        印(f"   {r['位置']}：{r['原形']} ← {'|'.join(r['形'])}")
    for r in 不規表[:4]:
        印(f"   {r['位置']}：不規則對照 {r['對數']} 對（{r['例']}…）")
    if 已跑:
        印(f'\n③ 從沒觸發（抽到含關鍵詞的題，這行一次都沒到）{len(從沒)} 行')
        for r in 從沒[:8]:
            印(f"   {r['位置']}（{r['函式']}）{r['碼'][:70]}")
        印(f'\n④ 被別條搶先（到過，但所在函式每次都沒回結果；答案來自別條）{len(搶先)} 行')
        for r in 搶先[:8]:
            印(f"   {r['位置']}（{r['函式']}）到 {r['到']} 題，答案路 {r['答路']}")
        印(f'   有出結果的 {len(有出)} 行：' + '、'.join((f"{r['位置']}（到 {r['到']}／出 {r['出']}）" for r in 有出[:6])))
    模組層 = [r for r in 手寫 if r['函式起'] is None]
    if 模組層:
        印(f"   模組層（匯入時就讀成常數，探針／行追蹤看不到）：{'、'.join((r['位置'] for r in 模組層[:6]))}")
    印('\n== 整理建議（只列不改）')
    if 節點:
        印(f'  1. 手寫一套的 {len(手寫)} 行改 概念詞.正規("{節點}·<衍生>")；多出來的詞寫成衍生節點自己的說法（不准在呼叫端補差異）')
    else:
        印(f'  1. 同一組詞寫了 {len(手寫)} 處：在 英文階梯\\概念表.jsonl 開概念節點（概念＝時點以外的照概念表格式），呼叫端改 概念詞.正規')
    if 詞形行 or 不規表:
        印('  2. 手寫詞形改 概念詞.詞形(原形)（語形表＋還原反查，不再一個字一個字寫）')
    if 從沒:
        印(f'  3. 從沒觸發的 {len(從沒)} 行：先看上游是不是已經擋掉（看 train 題號跑 看），確定死碼再退休')
    if 搶先:
        印(f'  4. 被搶先的 {len(搶先)} 行：合併時確認順序（驗 會印「路變」），別讓合併後換別條先答')
    結 = {'區': 區, '標題': 標題, '時間': datetime.now().strftime('%m-%d %H:%M'), '手寫': 手寫, '說法表': 表行, '已接': 已接, '詞形': 詞形行, '不規則表': 不規表, '從沒觸發': 從沒, '被搶先': 搶先, '有出': 有出}
    夾 = 分層 / '補規則_整理'
    夾.mkdir(exist_ok=True)
    檔名 = re.sub('[^\\w·]+', '_', 區)[:40]
    路 = Path(出) if 出 else 夾 / f'{檔名}.json'
    路.write_text(json.dumps(結, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    印(f'（存 {路}）')
_字串RE = re.compile('(?:[rRbBuUfF]{0,2})("(?:[^"\\\\\\n]|\\\\.)*"|\'(?:[^\'\\\\\\n]|\\\\.)*\')')

def _節點詞表():
    if str(根) not in sys.path:
        sys.path.insert(0, str(根))
    import 概念詞 as K
    節 = K.節點們()
    表 = {}
    for d in K._表():
        if d.get('細類') in 節 and (not d.get('正規')) and re.fullmatch("[a-z][a-z' ]*", d.get('詞', '')):
            表.setdefault(d['詞'], d['細類'])
    return dict(sorted(表.items(), key=lambda kv: -len(kv[0])))

def 查寫死(新增行們, 表=None):
    表 = 表 if 表 is not None else _節點詞表()
    if not 表:
        return []
    詞RE = re.compile('(?<![a-z])(' + '|'.join((re.escape(w) for w in 表)) + ')(?![a-z])', re.I)
    out = []
    for 檔, 號, 文 in 新增行們:
        if '概念詞.' in 文 or 文.lstrip().startswith('#'):
            continue
        碼 = 文.split(' #', 1)[0] if '"' not in 文.split(' #', 1)[-1] else 文
        詞們 = []
        for m in _字串RE.finditer(碼):
            字面 = re.sub('(?<!\\\\)\\\\[bBAZz]', ' ', m.group(1))
            for w in 詞RE.findall(字面):
                w = w.lower()
                if w not in 詞們:
                    詞們.append(w)
        if 詞們:
            out.append((檔, 號, 詞們, sorted({表[w] for w in 詞們})))
    return out

def _diff新增(參):
    import subprocess
    if 參 and 參[0] not in ('diff', '--cached'):
        行們 = []
        for p in 參:
            pp = Path(p)
            for i, l in enumerate(pp.read_text(encoding='utf-8', errors='replace').splitlines(), 1):
                行們.append((str(pp), i, l))
        return 行們
    限檔 = len(參) > 1
    if 限檔 and (參[:2] != ['--cached', '--'] or not 參[2:]):
        raise ValueError('查 --cached -- 需要至少一條倉庫相對路徑')
    目標 = [f':(top,literal){p}' for p in 參[2:]] if 限檔 else ['*.py']
    版 = '--cached' if 參 and 參[0] == '--cached' else 'HEAD'
    cmd = ['git', '-c', 'core.quotePath=false', 'diff', '-U0', '--inter-hunk-context=0', '--no-color', '--no-ext-diff', '--no-textconv', 版, '--', *目標]
    r = subprocess.run(cmd, cwd=共用 if 限檔 else 根, capture_output=True, text=True, encoding='utf-8', errors='replace', creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if r.returncode:
        raise RuntimeError(f'git diff exit {r.returncode}：{r.stderr.strip()[:160]}')
    行們, 檔, 號 = ([], None, None)
    for l in r.stdout.splitlines():
        if l.startswith('diff --git '):
            檔, 號 = (None, None)
        elif 號 is None and l.startswith('+++ b/'):
            檔 = l[len('+++ b/'):].split('\t', 1)[0]
        elif (m := re.match('^@@ -\\d+(?:,\\d+)? \\+(\\d+)(?:,\\d+)? @@', l)):
            號 = int(m.group(1))
        elif 檔 is not None and 號 is not None:
            if l.startswith('+'):
                行們.append((檔, 號, l[1:]))
                號 += 1
            elif l.startswith(' '):
                號 += 1
    return 行們
取名樹 = (('運算', '這個詞會不會『綁住附近的詞』（否定／限定／比例／並列／每／倍）？', ('never', 'not', 'no', "didn't", "doesn't", "don't", 'only', 'just', 'exactly', 'at least', 'at most', 'half', 'third', 'quarter', 'and', 'or', 'both', 'as well as', 'each', 'every', 'per', 'apiece', 'times', 'twice', 'double', 'triple'), {'否定': ('never', 'not', 'no', "didn't", "doesn't", "don't"), '限定': ('only', 'just', 'exactly', 'at least', 'at most'), '比例': ('half', 'third', 'quarter'), '並列': ('and', 'or', 'both', 'as well as'), '每': ('each', 'every', 'per', 'apiece'), '倍': ('times', 'twice', 'double', 'triple')}), ('模態', '（不綁）這件事『沒真的發生』嗎（承諾／計畫／假設／未知量）？', ('promise', 'promised', 'plan', 'planned', 'intend', 'intended', 'would', 'if', 'might', 'may', 'could', 'instead', 'unknown', 'some number'), {'承諾': ('promise', 'promised'), '計畫': ('plan', 'planned', 'intend', 'intended', 'meant to', 'going to'), '假設': ('if', 'would', 'suppose'), '替代': ('instead',), '可能': ('might', 'may', 'could'), '未知': ('unknown', 'some number')}), ('移轉', '會改帳，而且是『從一個主人到另一個主人』嗎？', ('give', 'gives', 'gave', 'hand', 'hands', 'handed', 'pass', 'passes', 'passed', 'lend', 'lent', 'send', 'sent', 'donate', 'donated', 'share with', 'return', 'returned', 'trade', 'traded', 'put', 'puts', 'pack', 'packs', 'packed', 'load', 'loaded', 'into'), {'送出': ('give', 'gives', 'gave', 'hand', 'hands', 'handed', 'pass', 'passes', 'passed', 'lend', 'lent', 'send', 'sent', 'donate', 'donated'), '放入': ('put', 'puts', 'pack', 'packs', 'packed', 'load', 'loaded', 'into'), '還回': ('return', 'returned', 'back'), '交換': ('trade', 'traded', 'swap')}), ('消耗', '會改帳，而且是『離開帳本、不到別人手上』嗎（花／吃／用／丟／壞／賣）？', ('spend', 'spends', 'spent', 'eat', 'eats', 'ate', 'use', 'uses', 'used', 'lose', 'loses', 'lost', 'break', 'broke', 'throw', 'threw', 'drop', 'dropped', 'sell', 'sells', 'sold', 'pay', 'pays', 'paid'), {'花費': ('spend', 'spends', 'spent', 'pay', 'pays', 'paid'), '吃用': ('eat', 'eats', 'ate', 'use', 'uses', 'used', 'drink'), '損失': ('lose', 'loses', 'lost', 'break', 'broke', 'drop', 'dropped', 'throw', 'threw'), '賣出': ('sell', 'sells', 'sold')}), ('變化', '會改帳，而且是『自己變多或變少（沒有對方）』嗎（買到／撿到／賺到／長大）？', ('buy', 'buys', 'bought', 'find', 'finds', 'found', 'earn', 'earns', 'earned', 'get', 'gets', 'got', 'receive', 'received', 'grow', 'grew', 'pick', 'picked', 'collect', 'collected', 'increase', 'decrease'), {'取得': ('buy', 'buys', 'bought', 'find', 'finds', 'found', 'get', 'gets', 'got', 'receive', 'received', 'pick', 'picked', 'collect', 'collected'), '賺': ('earn', 'earns', 'earned'), '增減': ('grow', 'grew', 'increase', 'decrease')}), ('均分', '是『平均分給幾份』嗎？', ('equally', 'evenly', 'split', 'divide', 'divided'), {'整件分配': ('equally', 'evenly', 'split', 'divide', 'divided')}), ('倒推', '是『最後剩多少、要推回去』的說法嗎？', ('left with', 'remained at the end', 'ended up with', 'was left'), {'剩餘': ('left with', 'ended up', 'was left', 'remained')}), ('起點', '是在講『事件發生之前（一開始）』的量嗎？', ('originally', 'initially', 'at first', 'start with', 'begin with', 'to begin', 'to start', 'in the beginning', 'at the start', 'at the beginning', 'at the very start', 'at the outset'), {'動詞': ('start with', 'begin with', 'started with', 'began with'), '問句': ('how many', 'how much')}), ('時序', '是只說『事件先後順序』、本身不帶量的副詞嗎？', ('then', 'later', 'after that', 'afterward', 'afterwards', 'next', 'subsequently', 'after this', 'immediately', 'right away', 'soon', 'shortly', 'finally', 'eventually', 'in the end', 'at last'), {'立即': ('immediately', 'right away', 'soon', 'shortly'), '最終': ('finally', 'eventually', 'in the end', 'at last'), '接續': ('then', 'later', 'after', 'afterward', 'afterwards', 'next', 'subsequently')}), ('時點', '是在講『某個時刻（現在／最後／之前）』嗎？', ('now', 'at the end', 'currently', 'before', 'earlier', 'previously'), {'現在': ('now', 'currently'), '結尾': ('at the end', 'by the end'), '之前': ('before', 'earlier', 'previously')}), ('合計', '是把幾個量『加起來問總共』嗎？', ('total', 'altogether', 'in all', 'combined', 'together', 'sum'), {'全部': ('total', 'altogether', 'in all', 'combined', 'together', 'sum')}), ('比較', '是『A 比 B 多／少／幾倍』嗎？', ('more than', 'fewer than', 'less than', 'times as', 'twice as', 'older than', 'younger than'), {'差': ('more than', 'fewer than', 'less than', 'older than', 'younger than'), '倍': ('times as', 'twice as', 'half as')}), ('速率', '是『每段時間做多少』嗎？', ('per hour', 'per minute', 'per day', 'per week', 'a day', 'an hour', 'every day', 'every hour'), {'每時間': ('per hour', 'per minute', 'per day', 'per week', 'a day', 'an hour', 'every day', 'every hour')}), ('週期', '是『一段時間做幾次』嗎？', ('times a', 'times per', 'twice a', 'once a'), {'次數': ('times a', 'times per', 'twice a', 'once a')}), ('比率', '是『每一個／百分之／幾分之幾』嗎？', ('per', 'each', 'every', 'apiece', 'percent', '%', 'half of', 'third of', 'quarter of'), {'每單位': ('per', 'each', 'every', 'apiece'), '百分': ('percent', '%'), '分數': ('half of', 'third of', 'quarter of')}), ('組成', '是『整體由哪些部分組成／裝了多少』嗎？', ('of them', 'of these', 'contains', 'consists', 'made of', 'in each'), {'部分與全體': ('of them', 'of these', 'contains', 'consists', 'made of', 'in each')}))
大類清單 = tuple((t[0] for t in 取名樹))
_名格式 = re.compile('^[一-鿿]+(?:·[一-鿿]+){0,2}$')

def 正規化說法(s: str) -> str:
    s = re.sub("[^\\w\\s'%]", ' ', str(s).lower())
    return re.sub('\\s+', ' ', s).strip()

def _含(墊: str, c: str) -> bool:
    return f' {c} ' in 墊

def 取名提議(說法: str):
    w = 正規化說法(說法)
    節, 說 = _全節點()
    有 = sorted((n for n, s in 說.items() if w in {正規化說法(x) for x in s} and any((n == m for m, _, _ in 節))))
    if 有:
        return (有[0], f'既有節點已有這個說法 → 用 {有[0]}（不另開）', 有)
    墊 = f' {w} '
    for 大, 問, 線, 角 in 取名樹:
        if any((_含(墊, c) for c in 線)):
            角名 = next((r for r, cs in 角.items() if any((_含(墊, c) for c in cs))), '未定')
            近 = sorted((n for n, _, _ in 節 if n.split('·')[0] == 大))
            if 角名 == '未定' and 大 in 近:
                return (大, f'判定問題「{問}」→ 是；沒有特定角色 → 基底節點 {大}', 近)
            名 = f'{大}·{角名}'
            return (名, f'判定問題「{問}」→ 是；角色 {角名}', 近)
    return ('未分類', '取名樹每一題都不是 → 先在群組講，確定新大類（不准自創同義大類）', [])

def 取名(參):
    if not 參:
        raise SystemExit('取名 <說法>（例：取名 "shortly afterwards"）')
    說法 = ' '.join(參)
    if re.search('\\s[+＋]\\s|＋', 說法):
        部 = [x.strip() for x in re.split('\\s*[+＋]\\s*', 說法) if x.strip()]
        名們 = [取名提議(x)[0] for x in 部]
        印(f"取名（組合）：{' ＋ '.join(部)}")
        for x, n in zip(部, 名們):
            印(f'  「{x}」→ {n}')
        印(f'  提議組合名：{組合排序(名們)}（照 英文階梯\\概念序.json 大類序、細類序排；誰寫都同一串）')
        return
    名, 理由, 近 = 取名提議(說法)
    節, _ = _全節點()
    印(f'取名：「{說法}」→ 正規化「{正規化說法(說法)}」')
    印(f'  提議節點名：{名}')
    印(f'  理由：{理由}')
    if 名.endswith('·未定'):
        大 = 名.split('·')[0]
        印(f"  角色名只准用：{'、'.join(next((t[3] for t in 取名樹 if t[0] == 大)))}（不准用詞名）")
    if 名 in {n for n, _, _ in 節} and (not 理由.startswith('既有')):
        印(f'  撞名：{名} 已存在 → 把說法加進這個節點（或它的衍生節點），不要另開')
    if 近:
        印(f"  同大類已有節點：{'、'.join(近)}")
    印('  大類判定順序：' + ' → '.join(大類清單))
    if 名 != '未分類':
        _自動譜(說法)

def _全節點():
    if str(根) not in sys.path:
        sys.path.insert(0, str(根))
    import 概念詞 as K
    節, 說 = ([], collections.defaultdict(set))
    for f in K._檔們():
        try:
            行們 = f.read_text(encoding='utf-8').splitlines()
        except OSError:
            continue
        for l in 行們:
            try:
                d = json.loads(l)
            except ValueError:
                continue
            if d.get('細類') == '節點':
                節.append((d.get('詞', ''), d, f.name))
            elif d.get('細類'):
                for 類 in d['細類'] if isinstance(d['細類'], list) else [d['細類']]:
                    if isinstance(類, str):
                        說[類].add(d.get('詞', '').lower())
    return (節, 說)

def 查名():
    節, 說 = _全節點()
    out = []
    名數 = collections.Counter((n for n, _, _ in 節))
    for n, d, f in 節:
        大 = n.split('·')[0]
        if 大 not in 大類清單:
            out.append(f"大類不在清單：{n}（{f}）→ 大類只能用 {'、'.join(大類清單)}；同義大類請併入")
        elif not _名格式.fullmatch(n):
            out.append(f'名字格式：{n}（{f}）→ 只准中文＋全形「·」，<大類>·<角色>[·<更細>]，不准英文詞名／半形點')
        if 大 == '運算' and '·' in n and (not re.fullmatch('(?:左|右|兩側)·(?:名詞片語|動詞片語|數量|子句|句)', str(d.get('綁定', '')))):
            out.append(f'運算節點缺綁定：{n}（{f}）→ 加「綁定」欄＝<左|右|兩側>·<名詞片語|動詞片語|數量|子句|句>，例 右·名詞片語')
    for 細, s in 說.items():
        if 細 in 名數:
            for x in s:
                if x != 正規化說法(x) and (not re.search('[(\\[?*+|\\\\]', x)):
                    out.append(f'說法沒正規化：{細} 的「{x}」→「{正規化說法(x)}」（小寫、單空格、去標點）')
    for n, c in 名數.items():
        if c > 1:
            out.append(f'撞名：{n} 出現 {c} 次 → 已有節點，請併入或改成衍生節點')
    上 = {n: set(d.get('上位', ())) for n, d, _ in 節}

    def 祖(n, 看=()):
        s = set()
        for p in 上.get(n, ()):
            if p not in 看:
                s |= {p} | 祖(p, (*看, n))
        return s
    名們 = list(dict.fromkeys((n for n, _, _ in 節)))
    for i, a in enumerate(名們):
        for b in 名們[i + 1:]:
            A, B = (說.get(a, set()), 說.get(b, set()))
            if len(A) < 2 or len(B) < 2 or a in 祖(b) or (b in 祖(a)):
                continue
            重 = A & B
            if len(重) / min(len(A), len(B)) >= 0.5:
                out.append(f"內容重複：{a} 與 {b} 說法重疊 {len(重)}/{min(len(A), len(B))}（{'、'.join(sorted(重))[:60]}）→ 疑似同概念換名，請併入或設上位")
    return out

def 查(參):
    名報 = [] if 參[:2] == ['--cached', '--'] else 查名() + 查順序()
    if 名報:
        印(f'查 取名：{len(名報)} 筆（只通報）')
        for x in 名報[:50]:
            印('  ' + x)
    if 參 and 參[0] == '名':
        if not 名報:
            印('查 取名：沒有問題')
        return
    表 = _節點詞表()
    提示 = 查寫死(_diff新增(參), 表)
    if not 提示:
        印(f'查：新增行沒有寫死概念表詞（比對 {len(表)} 個節點說法）')
        return
    重寫 = [x for x in 提示 if len(x[2]) >= 2]
    印(f'查：{len(提示)} 行寫死了概念表已有的詞，其中 {len(重寫)} 行疑似重寫節點（≥2 個說法；只提示，不擋）')
    for 檔, 號, 詞們, 節們 in sorted(提示, key=lambda x: -len(x[2]))[:200]:
        頭 = f'疑似重寫 {節們[0]}' if len(詞們) >= 2 else '寫死'
        印(f'''  {檔}:{號} {頭}〔{'／'.join(詞們)}〕→ 請改用 概念詞.正規("{節們[0]}")''' + (f"（另 {'、'.join(節們[1:])}）" if len(節們) > 1 else '') + '；例外放節點「例外們」欄')
    if len(提示) > 200:
        印(f'  …另 {len(提示) - 200} 行')

def _概念序():
    try:
        d = json.loads((根 / '英文階梯' / '概念序.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return ({}, {})
    大 = {x['名']: x['序'] for x in d.get('大類', ())}
    細 = {k: {r: i for i, r in enumerate(v, 1)} for k, v in d.get('細類', {}).items()}
    return (大, 細)

def 組合排序(名們) -> str:
    大, 細 = _概念序()

    def 鍵(n):
        p = n.split('·')
        return (大.get(p[0], 999), 細.get(p[0], {}).get(p[1] if len(p) > 1 else '', 0 if len(p) == 1 else 999), n)
    return '＋'.join(sorted(dict.fromkeys((x.strip() for x in 名們 if x.strip())), key=鍵))

def 查順序():
    大, 細 = _概念序()
    out = []
    if str(根) not in sys.path:
        sys.path.insert(0, str(根))
    import 概念詞 as K
    來源 = [(f.name, f) for f in K._檔們()] + [('訂正候選.jsonl', 根 / '英文階梯' / '訂正候選.jsonl')]
    for 名, f in 來源:
        try:
            文 = f.read_text(encoding='utf-8')
        except OSError:
            continue
        for m in re.finditer('[一-鿿·]+(?:\\s*[＋+]\\s*[一-鿿·]+)+', 文):
            部 = [x.strip() for x in re.split('[＋+]', m.group(0))]
            if not all(('·' in x and x.split('·')[0] in 大 for x in 部)):
                continue
            對 = 組合排序(部)
            if m.group(0).replace('+', '＋').replace(' ', '') != 對:
                out.append(f'組合名順序：{名}「{m.group(0)}」→ 應寫「{對}」（照 英文階梯\\概念序.json 大類序、細類序；用全形＋）')
    for k, v in 細.items():
        if k not in 大:
            out.append(f'概念序：細類表有大類 {k}，但大類序號表沒有 → 附加在大類尾端')
    return out
_譜叫RE = re.compile('(?:規則語言|概念詞|_K|K)\\.(?:編譯|正規i?|說法|例外們?|值表?)\\(\\s*["\']([^"\']+)["\']')
_譜叫變RE = re.compile('(?:規則語言|概念詞|_K|K)\\.(?:編譯|正規i?|說法|例外們?|值表?)\\(\\s*([A-Za-z_一-鿿]\\w*)\\s*[,)]')
_譜常RE = re.compile('^([A-Za-z_一-鿿]\\w*)\\s*=\\s*["\']([^"\']+)["\']\\s*(?:#.*)?$')
_譜位RE = re.compile('^(.+?\\.(?:py|jsonl)):(\\d+)$')
_譜快: dict = {}

def _名界(名):
    return re.compile('(?<![一-鿿·])' + re.escape(名) + '(?![一-鿿·])')

def _譜表():
    if '表' not in _譜快:
        節列, _ = _全節點()
        節 = {}
        for n, d, _f in 節列:
            節.setdefault(n, d)
        子 = collections.defaultdict(list)
        for n, d in 節.items():
            for p in d.get('上位', ()):
                子[p].append(n)
        _譜快['表'] = (節, 子)
    return _譜快['表']

def _上位(名):
    節, _ = _譜表()
    if 名 in 節:
        return list(節[名].get('上位') or ())
    大 = 名.split('·')[0]
    return [大] if 大 != 名 and 大 in 節 else []

def _核心(大):
    try:
        d = json.loads((根 / '英文階梯' / '概念序.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    核 = next((x.get('歸屬核心詞') for x in d.get('大類', ()) if x.get('名') == 大), None)
    序 = next((x.get('序') for x in d.get('核心詞', ()) if x.get('名') == 核), None)
    return f'{核}({序:02d})' if 核 and isinstance(序, int) else 核

def 樹幹(名):
    節, _ = _譜表()
    out = []

    def 走(n, 路):
        父們 = [p for p in _上位(n) if p not in 路]
        if not 父們:
            尾 = list(路)
            大 = n.split('·')[0]
            if 大 != n:
                尾.append(大 if 大 in 節 else f'{大}（大類）')
            尾.append(_核心(大) or f'（大類「{大}」不在 概念序.json → 接不到核心詞；名字要是 <大類>·<角色>）')
            out.append(尾)
            return
        for p in 父們:
            走(p, 路 + [p])
    走(名, [名])
    return out

def _祖(名):
    s, 待 = ([], list(_上位(名)))
    while 待:
        p = 待.pop()
        if p not in s:
            s.append(p)
            待 += _上位(p)
    return s

def _下層(名):
    _, 子 = _譜表()
    out, 待 = ([], list(子.get(名, ())))
    while 待:
        c = 待.pop(0)
        if c not in out:
            out.append(c)
            待 += 子.get(c, ())
    return out

def 支線(名):
    節, 子 = _譜表()
    父們 = _上位(名)
    out = {}
    for p in 父們:
        out[p] = sorted((x for x in 子.get(p, ()) if x != 名))
    if not 父們:
        大 = 名.split('·')[0]
        out[f'{大}（大類根）'] = sorted((n for n, d in 節.items() if n != 名 and n.split('·')[0] == 大 and (not d.get('上位'))))
    return (out, _下層(名))

def _引用表():
    if '引' in _譜快:
        return _譜快['引']
    節, _ = _譜表()
    引 = collections.defaultdict(list)
    for p in 整理檔們() + sorted((根 / '工具').glob('*.py')):
        if p.name in ('概念詞.py', '規則語言.py', '補規則.py'):
            continue
        try:
            行們 = p.read_text(encoding='utf-8').splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        常 = {m.group(1): m.group(2) for l in 行們 for m in [_譜常RE.match(l)] if m and m.group(2) in 節}
        for i, l in enumerate(行們, 1):
            if l.lstrip().startswith('#') or ('規則語言.' not in l and '概念詞.' not in l and ('K.' not in l)):
                continue
            for m in _譜叫RE.finditer(l):
                if m.group(1) in 節:
                    引[m.group(1)].append(f'{p.relative_to(根)}:{i}')
            for m in _譜叫變RE.finditer(l):
                if m.group(1) in 常:
                    引[常[m.group(1)]].append(f'{p.relative_to(根)}:{i}')
    界們 = {n: _名界(n) for n in 節}
    for 檔 in (根 / '英文階梯' / '說法表.jsonl', 根 / '英文階梯' / '訂正候選.jsonl'):
        try:
            行們 = 檔.read_text(encoding='utf-8').splitlines()
        except OSError:
            continue
        for i, l in enumerate(行們, 1):
            for n, pat in 界們.items():
                if n in l and ('{' + n + '}' in l if 檔.name == '說法表.jsonl' else pat.search(l)):
                    引[n].append(f'英文階梯\\{檔.name}:{i}')
    引 = collections.defaultdict(list, {n: list(dict.fromkeys(v)) for n, v in 引.items()})
    _譜快['引'] = 引
    return 引

def _樣本(名):
    import 概念詞 as K
    try:
        行們 = K._說法行(名)
    except ValueError:
        return (set(), False)
    out, 有正 = (set(), False)
    for d in 行們:
        if d.get('正規'):
            有正 = True
            continue
        字 = d['詞'].lower().split()
        if d.get('詞類') == '動詞' and 字:
            out |= {' '.join([f] + 字[1:]) for f in K.詞形(字[0])}
        elif 字:
            out.add(' '.join(字))
    return (out, 有正)

def _節點正規(名, 新=None):
    import 概念詞 as K
    try:
        R = K.正規(名) if 名 in K.節點們() else ''
    except (KeyError, ValueError):
        R = ''
    if R == '(?:)':
        R = ''
    if 新:
        R = '(?:' + '|'.join((x for x in (R, re.escape(新).replace('\\ ', ' ')) if x)) + ')'
    return R

def _蓋(R, 樣本們):
    if not R or not 樣本們:
        return False
    pat = re.compile("(?<![a-z'])" + R + "(?![a-z'])", re.I)
    return all((pat.search(s) for s in 樣本們))

def _位分(位):
    m = _譜位RE.match(位)
    return (m.group(1), int(m.group(2))) if m else (位, 0)

def _先後(新位們, 舊位們):
    確, 疑 = ([], [])
    for 舊 in 舊位們:
        f, i = _位分(舊)
        前 = [x for x in 新位們 if _位分(x)[0] == f and 0 < _位分(x)[1] < i]
        (確 if 前 and f.endswith('.py') else 疑).append(f'{舊}' + (f'（同檔 {前[0]} 在前）' if 前 and f.endswith('.py') else ''))
    return (確, 疑)

def _靜態節點(名, 新, 印出, 簡):
    節, _ = _譜表()
    引 = _引用表()
    下 = _下層(名)
    新位 = [x for n in [名] + 下 for x in 引.get(n, ())]
    R後, R前 = (_節點正規(名, 新), _節點正規(名))
    祖 = set(_祖(名))
    新蓋, 原蓋, 被含 = ([], [], [])
    for m in 節:
        if m == 名 or m in 下:
            continue
        樣, _有正 = _樣本(m)
        if not 樣:
            continue
        if _蓋(R後, 樣):
            (原蓋 if _蓋(R前, 樣) else 新蓋).append(m)
        if 新 and m not in 祖 and _蓋(_節點正規(m), {正規化說法(新)}):
            被含.append(m)
    印出(f'③ 會被蓋掉的子集（靜態；新規則正則全包含舊規則的說法，且呼叫端先執行）')
    if 新:
        印出(f"   加「{新}」後才變成全包含：{'、'.join(新蓋) or '無'}")
    for m in 新蓋 + ([] if 簡 else 原蓋):
        確, 疑 = _先後(新位, 引.get(m, ()))
        標 = '新' if m in 新蓋 else '祖（繼承本來就全含）' if m in 祖 else '原本就全含'
        if 確 or 疑:
            印出(f"   [{標}] {m}：會被蓋 {'、'.join(確[:4]) or '—'}；順序未定 {'、'.join(疑[:4]) or '—'}{(' …' if len(疑) > 4 else '')}")
        else:
            印出(f'   [{標}] {m}：沒有呼叫端（只在資料層）')
    if 簡 and 原蓋:
        印出(f"   原本就全包含（含繼承的祖先）{len(原蓋)} 個：{'、'.join(原蓋)}")
    if not (新 or 新蓋 or 原蓋):
        印出('   無（沒有別的節點說法被它全包含）')
    if 被含:
        印出(f"   反向：新說法「{新}」已被 {'、'.join(被含)} 全包含 → 那些節點的呼叫端若先執行，這個說法在那裡會先被吃掉")
    return 新蓋 + 原蓋

def _句型樣本(左):
    out = []
    for 填 in ('Tom', '12'):
        s = re.sub('(?<![A-Za-z])([A-W])(?![A-Za-z])', 填, 左).strip()
        out.append(s if re.search('[.?!]$', s) else s + '.')
    return out

def _靜態訂正(d, 印出):
    列們 = [json.loads(l) for l in (根 / '英文階梯' / '訂正候選.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    序 = {x.get('id'): i for i, x in enumerate(列們)}
    活 = [x for x in 列們 if x.get('id') != d.get('id') and x.get('狀態') in ('自學', '候選') and (x.get('層') == d.get('層'))]
    印出('③ 會被蓋掉的子集（靜態；訂正候選）')
    if d.get('層') == '詞':
        L = 正規化說法(d.get('左', ''))
        同 = [x for x in 活 if 正規化說法(x.get('左', '')) == L]
        長 = [x for x in 活 if L and L != 正規化說法(x.get('左', '')) and (f' {L} ' in f" {正規化說法(x.get('左', ''))} ")]
        短 = [x for x in 活 if x.get('左') and L != 正規化說法(x['左']) and (f" {正規化說法(x['左'])} " in f' {L} ')]
        for x in 同:
            印出(f"   同左衝突 #{x['id']}「{x['左']}→{x.get('右英') or x.get('右')}」（{x.get('狀態')}）：只會選一條（試驗中優先，否則帳 對−錯 高者）→ 輸的那條整條不執行")
        for x in 短:
            印出(f"   新規則較長、會先搶 #{x['id']}「{x['左']}」（長的先；只在重疊處，非全蓋）")
        for x in 長:
            印出(f"   反向：#{x['id']}「{x['左']}」較長、在重疊處先搶新規則")
        if not (同 or 短 or 長):
            印出('   無（沒有同左／互含的詞層規則）')
        return
    try:
        if str(HERE) not in sys.path:
            sys.path.insert(0, str(HERE))
        import 句型改寫 as JX
    except Exception as e:
        印出(f'   句型改寫 載不進來（{e}）→ 略過')
        return
    新左 = d.get('左句型') or d.get('左') or ''

    def 含(大, 小):
        樣 = [s for s in _句型樣本(小) if JX._配(s, 小)]
        return bool(樣) and all((JX._配(s, 大) for s in 樣))
    蓋, 被 = ([], [])
    for x in 活:
        舊左 = x.get('左句型') or x.get('左') or ''
        if not 舊左 or 舊左 == 新左:
            continue
        try:
            if 含(新左, 舊左) and 序.get(d.get('id'), 1000000000.0) < 序.get(x.get('id'), -1):
                蓋.append(x)
            elif 含(舊左, 新左) and 序.get(x.get('id'), 1000000000.0) < 序.get(d.get('id'), -1):
                被.append(x)
        except Exception:
            continue
    for x in 蓋:
        印出(f"   會被蓋 #{x['id']}「{x.get('左句型')}」：新規則檔序在前、全包含它（一句只改一次）")
    for x in 被:
        印出(f"   反向：新規則被 #{x['id']}「{x.get('左句型')}」全包含且它檔序在前 → 新規則永遠不會執行")
    if not (蓋 or 被):
        印出('   無（句型樣本互不全含；樣本＝槽位填 Tom／12）')

def _儀表計():
    out = {}
    快取夾.mkdir(parents=True, exist_ok=True)
    for p in sorted(分層.glob('儀表_觸發_*.jsonl')):
        尺 = p.stem.replace('儀表_觸發_', '')
        mt = int(p.stat().st_mtime)
        c = 快取夾 / f'儀表計_{尺}_{mt}.json'
        if c.exists():
            j = json.loads(c.read_text(encoding='utf-8'))
        else:
            計, n = (collections.Counter(), 0)
            with open(p, encoding='utf-8') as f:
                for l in f:
                    try:
                        d = json.loads(l)
                    except ValueError:
                        continue
                    n += 1
                    鍵 = set()
                    for t in d.get('觸發', ()):
                        if t.startswith('概:'):
                            部 = t[2:].split('|')
                            鍵 |= {f'概:{部[0]}|{部[-1]}', f'概節點:{部[-1]}'}
                        else:
                            鍵.add(t)
                    鍵 |= {f'開:{x}' for x in d.get('開關讀', ())}
                    計.update(鍵)
            j = {'題': n, '計': 計}
            c.write_text(json.dumps(j, ensure_ascii=False), encoding='utf-8')
        前 = sorted((x for x in 快取夾.glob(f'儀表計_{尺}_*.json') if int(x.stem.rsplit('_', 1)[1]) < mt), key=lambda x: int(x.stem.rsplit('_', 1)[1]))
        out[尺] = {'時': mt, '題': j['題'], '計': j['計'], '前': json.loads(前[-1].read_text(encoding='utf-8'))['計'] if 前 else None, '前時': int(前[-1].stem.rsplit('_', 1)[1]) if 前 else None}
    return out

def _快照兩批():
    if not 快照保留.exists():
        return []
    候 = sorted((p for p in 快照保留.rglob('引擎_*.json') if p.stat().st_size > 5000000), key=lambda p: p.stat().st_mtime, reverse=True)
    out = []
    for p in 候[:2]:
        索 = _快照索引檔(p)
        out.append((p, collections.Counter((n for v in 索.values() for n in v['事件']))))
    return out

def _動態(新鍵, 相關詞, 印出, 簡):
    印出('④ 動態（不自己跑全量；讀 規則儀表 逐題觸發＋小助手快照逐題事件＋整理 被搶先）')
    有新 = False

    def 列歸零(前, 後, 標):
        零 = [(k, v) for k, v in 前.items() if v > 0 and (not 後.get(k)) and (not any((k == x or k.startswith(x) for x in 新鍵)))]
        零.sort(key=lambda kv: (not any((w in kv[0] for w in 相關詞)), -kv[1]))
        相 = [x for x in 零 if any((w in x[0] for w in 相關詞))]
        印出(f'   {標}：上線前後觸發歸零 {len(零)} 條（相關 {len(相)}）' + ('：' + '、'.join((f'{k}（{v}→0）' for k, v in (相 or 零)[:8])) if 零 else ''))
    try:
        儀 = _儀表計()
    except Exception as e:
        儀 = {}
        印出(f'   儀表讀不到：{e}')
    for 尺, v in 儀.items():
        後新 = sum((c for k, c in v['計'].items() if any((k == x or k.startswith(x) for x in 新鍵))))
        時 = datetime.fromtimestamp(v['時']).strftime('%m-%d %H:%M')
        if not 後新:
            印出(f"   儀表 {尺}（{時}，{v['題']} 題）：新規則觸發 0")
            continue
        有新 = True
        if v['前'] is None:
            印出(f'   儀表 {尺}（{時}）：新規則觸發 {後新} 題；沒有更早一批的計數可比（本批已記，下一批出來再比）')
            continue
        前新 = sum((c for k, c in v['前'].items() if any((k == x or k.startswith(x) for x in 新鍵))))
        標 = f"儀表 {尺}（{datetime.fromtimestamp(v['前時']):%m-%d %H:%M} → {時}；新規則 {前新}→{後新}）"
        列歸零(v['前'], v['計'], 標 + ('' if not 前新 else '；新規則前一批就有，歸零不一定是它造成'))
    if not 簡 and (not 資源危險()):
        try:
            兩 = _快照兩批()
        except Exception as e:
            兩 = []
            印出(f'   快照讀不到：{e}')
        字 = [x.split(':', 1)[-1].split('|')[0] for x in 新鍵]
        if 兩:
            後p, 後 = 兩[0]
            後新 = sum((c for k, c in 後.items() if any((w and w in k for w in 字))))
            if 後新 and len(兩) > 1:
                有新 = True
                前p, 前 = 兩[1]
                前新 = sum((c for k, c in 前.items() if any((w and w in k for w in 字))))
                列歸零(前, 後, f'快照事件 {前p.parent.name}/{前p.stem[:14]} → {後p.parent.name}/{後p.stem[:14]}（新規則 {前新}→{後新}）')
            else:
                印出(f'   快照事件 {後p.parent.name}/{後p.stem[:14]}：新規則觸發 {後新}' + ('' if 後新 else '（事件名對不上或還沒上線）'))
    搶 = []
    for p in sorted((分層 / '補規則_整理').glob('*.json')):
        try:
            j = json.loads(p.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        for r in j.get('被搶先', ()):
            if any((w in r.get('位置', '') or w in ' '.join(r.get('詞', ())) for w in 相關詞)):
                搶.append(f"{r['位置']}（{r.get('函式')}；到 {r.get('到')} 題，答案路 {r.get('答路')}；整理 {j.get('區')} {j.get('時間')}）")
    if 搶:
        印出(f'   整理 行級追蹤「被別條搶先」相關 {len(搶)} 行：' + '；'.join(搶[:5]))
    if not 有新:
        印出('   → 動態待小助手批（新規則在現有逐題結果裡還沒觸發；小助手跑完下一批再跑「譜」比前後）')

def _譜目標(t):
    節, _ = _譜表()
    if t in 節:
        return {'種': '節點', '節點們': [t], '名': t}
    m = _譜位RE.match(t.replace('/', '\\'))
    if m:
        f, i = (m.group(1), int(m.group(2)))
        p = 根 / f if (根 / f).exists() else 根 / '英文階梯' / f
        行 = p.read_text(encoding='utf-8').splitlines()[i - 1]
        if p.name == '訂正候選.jsonl':
            return {'種': '訂正', '訂正列': json.loads(行), '節點們': [n for n in 節 if _名界(n).search(行)], '名': t, '位置': t}
        節們 = list(dict.fromkeys([x for x in _譜叫RE.findall(行) if x in 節] + [n for n in 節 if '{' + n + '}' in 行]))
        return {'種': '位置', '節點們': 節們, '名': t, '位置': t, '行': 行.strip()}
    if re.fullmatch('[0-9a-f]{8,12}', t):
        for i, l in enumerate((根 / '英文階梯' / '訂正候選.jsonl').read_text(encoding='utf-8').splitlines(), 1):
            if f'"id": "{t}"' in l:
                return {'種': '訂正', '訂正列': json.loads(l), '節點們': [n for n in 節 if _名界(n).search(l)], '名': t, '位置': f'英文階梯\\訂正候選.jsonl:{i}'}
    位們 = 開關位置(t) if re.fullmatch('[\\w\\-·]+', t) and (not re.fullmatch("[a-z' ]+", t)) else []
    if 位們:
        反 = collections.defaultdict(list)
        for n, 們 in _引用表().items():
            for x in 們:
                反[_位分(x)[0]].append((_位分(x)[1], n))
        節們 = []
        for x in 位們:
            f, i = _位分(x)
            try:
                src = (根 / f).read_text(encoding='utf-8')
            except OSError:
                continue
            fn = _所在函式(_函式表(src), i)
            中 = [n for j, n in 反.get(f, ()) if fn and fn[0] <= j <= fn[1]]
            if not 中 and src.count('\n') < 600:
                中 = [n for _j, n in 反.get(f, ())]
            節們 = list(dict.fromkeys(節們 + 中))
        return {'種': '開關', '節點們': 節們, '名': t, '位置們': 位們}
    名, 理由, _ = 取名提議(t)
    return {'種': '說法', '節點們': [] if 名 == '未分類' else [名], '新說法': 正規化說法(t), '名': t, '取名': (名, 理由)}

def 譜(參, 印出=None):
    印出 = 印出 or 印
    參 = list(參)
    新 = _取旗(參, '--新說法')
    簡 = '--簡' in 參
    參 = [x for x in 參 if x != '--簡']
    if not 參:
        raise SystemExit('譜 <節點｜訂正 id｜檔:行｜開關名｜英文說法> [--新說法 "…"] [--簡]（例：譜 起點·持有 --新說法 "at the outset"）')
    t = 參[0] if len(參) == 1 else ' '.join(參)
    目 = _譜目標(t)
    新 = 正規化說法(新) if 新 else 目.get('新說法')
    節們 = 目['節點們']
    印出(f"== 譜 {目['名']}（{目['種']}{('；新說法「' + 新 + '」' if 新 else '')}）；只通報、不改")
    if 目.get('取名'):
        印出(f"   取名：{目['取名'][0]}（{目['取名'][1]}）")
    if 目.get('行'):
        印出(f"   行：{目['行'][:120]}")
    if 目.get('位置們'):
        印出(f"   開關讀的位置：{'、'.join(目['位置們'])}")
    引 = _引用表()
    相關 = set(節們)
    if not 節們 and 目['種'] != '訂正':
        印出('① 上層：這條規則沒有接概念節點（沒呼叫 規則語言.編譯(節點)）→ 樹幹接不上；請先 取名、改用 編譯(節點)')
    for n in 節們:
        路們 = 樹幹(n)
        印出(f'① 上層（樹幹）{n}：' + '；'.join((' → '.join(p) for p in 路們)))
        夥, 下 = 支線(n)
        for 幹, 們 in 夥.items():
            印出(f'② 支線夥伴（同樹幹 {幹}）：{len(們)} 個')
            for x in 們:
                相關.add(x)
                位 = 引.get(x, ())
                印出(f"   {x}：{'、'.join(位[:5]) or '（沒有規則引用）'}{(' …' if len(位) > 5 else '')}")
        if 下:
            印出(f'   下層（繼承 {n}，新說法會一起帶到）：' + '、'.join((f'{x}（引用 {len(引.get(x, ()))}）' for x in 下)))
            相關 |= set(下)
        印出(f"   {n} 自己的引用：{'、'.join(引.get(n, ())[:6]) or '（沒有）'}")
    if 目['種'] == '訂正':
        d = 目['訂正列']
        印出(f"   訂正 #{d.get('id')}（{d.get('層')}／{d.get('狀態')}）：{d.get('左句型') or d.get('左')} => {d.get('右句型') or d.get('右英') or d.get('右')}")
        _靜態訂正(d, 印出)
    蓋們 = []
    for n in 節們[:3]:
        蓋們 += _靜態節點(n, 新, 印出, 簡)
    相關 |= set(蓋們)
    新鍵 = []
    for n in 節們:
        新鍵 += [f'概:{新}|{n}'] if 新 else [f'概節點:{n}'] + [f'概節點:{x}' for x in _下層(n)]
    if 目['種'] == '訂正':
        新鍵.append(f"訂:{目['訂正列'].get('id')}")
    if 目['種'] == '開關':
        新鍵.append(f"開:{目['名']}")
    位詞 = {_位分(x)[0] for n in 相關 for x in 引.get(n, ())}
    _動態(新鍵, sorted(相關 | 位詞), 印出, 簡)

def _自動譜(名, 新說法=None):
    if os.environ.get('補規則_自動譜', '1') == '0':
        return
    印('\n-- 自動譜（補規則_自動譜=0 關；只通報）')
    try:
        譜([名, '--簡'] + (['--新說法', 新說法] if 新說法 else []))
    except (SystemExit, Exception) as e:
        印(f'   譜 沒跑成：{e}')

def 同構(參):
    import 同構偵測
    同構偵測.同構(參, 印=印)

def _自動同構(名, 救=(), 例=None, 例標=None):
    try:
        import 同構偵測
        if not 同構偵測.開著():
            return
        if 例:
            印('\n-- 搶答檢查（同構檢查=0 關；只通報）')
            同構偵測.搶答提示(名, 例, 印=印)
        if 例 and 例標:
            印('\n-- 同構檢查（同構檢查=0 關；只通報）')
            同構偵測.提示(例, 例標, 印=印) or 印('   沒有同構的既有路線')
            例 = None
        if 例 or 救:
            同構偵測.自動同構(名, 救, 例, 印=印)
    except (SystemExit, Exception) as e:
        印(f'   同構檢查沒跑成：{e}')

def 搶答(參):
    import 同構偵測
    同構偵測.搶答(參, 印=印)

def main():
    a = sys.argv[1:]
    指令 = {'看': 看, '驗': 驗, '登': 登, '登訂正': 登訂正, '整理': 整理, '查': 查, '取名': 取名, '譜': 譜, '同構': 同構, '搶答': 搶答}
    if not a or a[0] not in 指令:
        raise SystemExit(__doc__)
    指令[a[0]](a[1:])
if __name__ == '__main__':
    main()
