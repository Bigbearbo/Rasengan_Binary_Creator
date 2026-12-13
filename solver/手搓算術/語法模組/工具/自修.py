# -*- coding: utf-8 -*-
import collections
import json
import os
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, HERE, MOD / '分層', MOD / '英文階梯'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
身分 = '自修迴圈一任'
來源名 = '自修'
池檔 = MOD / '分層' / '自修_池.json'
摘要檔 = MOD / '分層' / '自修_摘要.json'
差一句快取夾 = MOD / '分層' / '候選規則' / '_工作'
禁 = re.compile('test|封存|驗收半|隨機驗收|盲測|保留', re.I)

def 開():
    v = os.environ.get('自修')
    if v is None:
        try:
            sys.path.insert(0, '__internal__/團隊系統')
            import 團隊參數
            v = 團隊參數.get('自修', '1')
        except Exception:
            v = '1'
    return str(v) not in ('0', 'false', 'False')

def _C():
    import 候選規則產生器 as C
    return C

def _T():
    import 訂正吸收 as T
    return T

def _四():
    import 訂正四任 as F
    return F

def 解(q):
    return _C().解(q)

def 答對(r, g):
    return _C().答對(r, g)

def 切句(q):
    return _C().切句(q)

def _副池():
    out = []
    for d in map(json.loads, (MOD / '分層' / 'GPT外部回歸_1208.jsonl').read_text(encoding='utf-8').splitlines()):
        if d.get('標答') not in (None, '拒'):
            out.append(('外部回歸', d['題號'], d['題目'], d['標答']))
    for l in (MOD / '分層' / 'GPT新題_1207.jsonl').read_text(encoding='utf-8').splitlines():
        if l.strip():
            d = json.loads(l)
            if d.get('標答') not in (None, '拒'):
                out.append(('GPT開發', d['題號'], d['題目'], d['標答']))
    for l in (MOD / '分層' / 'GPT事件題_1208b.jsonl').read_text(encoding='utf-8').splitlines():
        if l.strip():
            d = json.loads(l)
            out.append(('GPT事件', d['id'], d['question'], d['answer']))
    return out

def _題們(尺, 重算):
    import 引擎
    if 尺 == '副':
        return _副池()
    assert 尺 in ('外池', '開發'), 尺
    全 = [(尺, k, q, g) for k, q, g, _s in 引擎.題集(尺)]
    if 重算:
        return 全
    fs = sorted(差一句快取夾.glob(f'差一句_*_{尺}.json'), key=lambda p: p.stat().st_mtime)
    if not fs:
        return 全
    舊 = json.load(open(fs[-1], encoding='utf-8'))['題']
    return [t for t in 全 if t[1] in 舊 and 舊[t[1]].get('欄') != '主']
_吃字快 = {}

def 剩字(q, 卡句們):
    out = []
    try:
        import 事件框架 as EF
        x = EF.讀(q)
        for w in x.get('剩字') or []:
            w = str(w).strip().lower()
            if w and any((re.search(f'(?i)\\b{re.escape(w)}\\b', s) for s in 卡句們)) and (w not in out):
                out.append(w)
    except Exception:
        pass
    if out:
        return (out, '事件框架')
    nlp = _四()._nlp()
    T = _T()
    if nlp is None:
        return ([], '無')
    for s in 卡句們:
        try:
            doc = nlp(s)
        except Exception:
            continue
        for i, t in enumerate(doc):
            if t.pos_ not in ('VERB', 'ADJ', 'ADV') or not t.text.isalpha() or t.text.lower() in T._功能:
                continue
            w = t.text.lower()
            nx = doc[i + 1].text.lower() if i + 1 < len(doc) and doc[i + 1].dep_ == 'prt' else ''
            if t.pos_ == 'VERB' and T._已會詞(w) and (not nx):
                continue
            if t.pos_ != 'VERB' and T._碼知(w):
                continue
            片 = w + (' ' + nx if nx else '')
            if 片 not in out:
                out.append(片)
    return (out, 'spaCy')

def 卡點(q, r):
    卡 = _C().卡住句(q, r.get('拒因'))
    卡 = [x for x in 卡 if x[0] >= 0]
    序 = sorted({x[0] for x in 卡})
    句們 = 切句(q)
    卡句們 = [句們[k] for k in 序 if k < len(句們)]
    剩, 源 = 剩字(q, 卡句們) if 卡句們 else ([], '無')
    思 = [str(x) for x in r.get('思考') or r.get('思考句') or []][:6]
    return {'卡': [list(x) for x in 卡], '序': 序, '差': len(序), '卡句': 卡句們, '剩字': 剩, '剩字來源': 源, '思考': 思, '拒因': str(r.get('拒因') or '')[:160]}
逐題檔 = {'外池': MOD / '分層' / '儀表_觸發_外池.jsonl', '隨機開發': MOD / '分層' / '儀表_觸發_隨機開發.jsonl'}

def 池(尺們=('外池', '隨機開發'), 重算=False):
    import 引擎
    out = {'日期': time.strftime('%Y-%m-%d %H:%M'), '題': [], '來源': {}}
    計 = collections.Counter()
    for 尺 in 尺們:
        p = 逐題檔[尺]
        拒 = {x['題號'] for x in map(json.loads, p.read_text(encoding='utf-8').splitlines()) if x.get('判') == '拒'}
        fs = sorted(差一句快取夾.glob(f'差一句_*_{尺}.json'), key=lambda f: f.stat().st_mtime)
        快 = json.load(open(fs[-1], encoding='utf-8'))['題'] if fs else {}
        out['來源'][尺] = {'拒答名單': p.name, '卡快取': fs[-1].name if fs else None}
        for k, q, g, _s in 引擎.題集(尺):
            if k not in 拒 or 禁.search(str(k)):
                continue
            計[尺, '拒'] += 1
            v = 快.get(k) or {}
            差 = len({x[0] for x in v.get('卡') or []}) if '卡' in v else None
            計[尺, '差?' if 差 is None else '差3+' if 差 > 2 else f'差{差}'] += 1
            if 差 in (1, 2) or 差 is None:
                out['題'].append({'尺': 尺, '號': k, '題': q, '標': str(g), '差估': 差, '卡句估': [x[1] for x in v.get('卡') or []]})
    out['題'].sort(key=lambda d: (d['差估'] or 9, len(d['題'])))
    out['計'] = {f'{a}|{b}': v for (a, b), v in 計.items()}
    池檔.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
    for s in 尺們:
        print(f"   {s}：拒 {計[s, '拒']}｜差1 {計[s, '差1']}｜差2 {計[s, '差2']}｜差3+ {計[s, '差3+']}｜差0 {計[s, '差0']}｜快取沒有 {計[s, '差?']}")
    return out

def 舊池(尺們=('外池', '開發', '副'), 重算=False):
    out = {'日期': time.strftime('%Y-%m-%d %H:%M'), '題': []}
    計 = collections.Counter()
    for 尺 in 尺們:
        ts = _題們(尺, 重算)
        t0 = time.time()
        for n, (s, 號, q, g) in enumerate(ts, 1):
            if 禁.search(str(號)):
                continue
            r = 解(q)
            if r.get('欄') != '拒':
                計[s, '非拒'] += 1
                continue
            計[s, '拒'] += 1
            k = 卡點(q, r)
            if k['差'] in (1, 2):
                計[s, f"差{k['差']}"] += 1
                out['題'].append({'尺': s, '號': 號, '題': q, '標': str(g), **k})
            if n % 100 == 0:
                print(f'   {尺} {n}/{len(ts)}（{time.time() - t0:.0f} 秒）', flush=True)
        print(f'① {尺}：{len(ts)} 題（{time.time() - t0:.0f} 秒）', flush=True)
    out['題'].sort(key=lambda d: (d['差'], len(d['剩字']) or 9, d['尺']))
    out['計'] = {f'{a}|{b}': v for (a, b), v in 計.items()}
    池檔.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding='utf-8')
    for s in sorted({a for a, _b in 計}):
        print(f"   {s}：拒 {計[s, '拒']}｜差1 {計[s, '差1']}｜差2 {計[s, '差2']}")
    return out

def _詞層(左, 右):
    return {'層': '詞', '左': 左.lower(), '右': 右, '範圍': None}

def _套(q, 訂, 卡句=None):
    T = _T()
    if 訂.get('層') == '詞':
        q2 = T._換字(q, 訂['左'], 訂['右'])
    elif 訂.get('解釋'):
        a, b = 訂['解釋']
        q2 = q.replace(a, b, 1)
    else:
        return None
    return q2 if q2 != q else None

def 候選a(d, 族們):
    T = _T()
    out = []
    字們 = list(d['剩字'])
    nlp = _四()._nlp()
    if nlp is not None:
        動 = []
        for s in d['卡句']:
            try:
                動 += [t.text.lower() for t in nlp(s) if t.pos_ == 'VERB' and t.text.isalpha()]
            except Exception:
                pass
        字們 = [w for w in 字們 if w.split()[0] in 動] + [w for w in 動 if w not in 字們]
    for 剩 in list(dict.fromkeys(字們))[:5]:
        for 族 in 族們:
            for n in 族[:5]:
                訂 = {'層': '概念', '左': 剩, '節點': n['節點']}
                try:
                    詞, _因 = T._概念轉詞(訂)
                except Exception:
                    詞 = None
                if not 詞 or 詞['右'].lower() == 剩.lower():
                    continue
                out.append({'源': 'a', '行': f"概念: {剩} => {n['節點']}", '訂': 訂, '套': 詞, '節點': n['節點']})
    return out
_近庫 = []

def _近似庫():
    if not _近庫:
        try:
            import 近似讀法 as NR
            _近庫.append((NR, NR.預設庫() if NR.nlp() is not None else None))
        except Exception:
            _近庫.append((None, None))
    return _近庫[0]

def 候選b(d):
    NR, 庫 = _近似庫()
    out = []
    if NR is None or 庫 is None:
        return out
    for s in d['卡句']:
        try:
            鄰, _ = NR.近鄰(s, 庫, '詞網', None, 上限=3)
        except Exception:
            continue
        for _分, 文, 換, k in 鄰:
            if len(換) == 1:
                m = re.match('(.+?)→(.+?)（', 換[0])
                if m:
                    out.append({'源': 'b', '行': f'訂正: {m.group(1)} = {m.group(2)}', '訂': _詞層(m.group(1), m.group(2)), '套': _詞層(m.group(1), m.group(2)), '近鄰': k['號']})
                    continue
            訂 = {'層': '句型', '解釋': [s, 文]}
            out.append({'源': 'b', '行': f'解釋: {s} => {文}', '訂': 訂, '套': 訂, '近鄰': k['號']})
    return out
_名式 = re.compile('\\b[A-Z][a-z]+\\b')
_數式 = re.compile('\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?%?')
_非名 = {'The', 'A', 'An', 'He', 'She', 'They', 'It', 'His', 'Her', 'Their', 'If', 'In', 'On', 'At', 'How', 'What', 'Each', 'Every', 'After', 'Before', 'Then', 'There', 'This', 'That', 'One', 'Two', 'Some', 'All', 'Both', 'When', 'Of', 'For', 'To', 'By', 'With'}
_節點表 = {}

def _節點例們():
    if not _節點表:
        p = MOD / '英文階梯' / '概念表.jsonl'
        for l in open(p, encoding='utf-8'):
            if not l.strip():
                continue
            x = json.loads(l)
            if not x.get('概念') or not x.get('詞'):
                continue
            名 = f"{x['概念']}·{x['詞']}" if x.get('細類') == '節點' else f"{x['概念']}·{x.get('細類') or ''}"
            e = str(x.get('例') or '').split('→')[0].strip()
            if e and '(?' not in e:
                v = _節點表.setdefault(名, [])
                for s in 切句(e):
                    if s not in v:
                        v.append((s, bool(x.get('標準句'))))
    return _節點表

def _填(模, 句):
    數們, 模數 = (_數式.findall(句), _數式.findall(模))
    if len(數們) != len(模數) or not 數們:
        return None
    if 模.rstrip().endswith('?') != 句.rstrip().endswith('?'):
        return None
    if not re.match('^[A-Z\\$\\d]', 模.strip()) or not re.search('[.?!]$', 模.strip()):
        return None
    nlp = _四()._nlp()

    def 人名(s):
        if nlp is None:
            return [w for w in dict.fromkeys(_名式.findall(s)) if w not in _非名]
        try:
            return list(dict.fromkeys((t.text for t in nlp(s) if t.pos_ == 'PROPN' and t.text not in _非名)))
        except Exception:
            return []
    名們, 模名 = (人名(句), 人名(模))
    if len(模名) > len(名們):
        return None
    物們 = [m.group(1) for m in re.finditer('\\d\\S*\\s+([a-z]+)', 句)]
    模物 = [m.group(1) for m in re.finditer('\\d\\S*\\s+([a-z]+)', 模)]
    it = iter(數們)
    out = _數式.sub(lambda m: next(it), 模)
    for a, b in zip(模名, 名們):
        out = re.sub(f'\\b{a}\\b', b, out)
    if len(模物) == len(物們):
        for a, b in zip(模物, 物們):
            if a != b:
                out = re.sub(f'(\\d\\S*\\s+){a}\\b', lambda m: m.group(1) + b, out, count=1)
    return out if out != 句 else None

def 候選c(d, 族們):
    表 = _節點例們()
    out = []
    for s, 族 in zip(d['卡句'], 族們):
        for n in 族[:5]:
            for 模, 標 in 表.get(n['節點'], [])[:4]:
                文 = _填(模, s)
                if not 文:
                    continue
                訂 = {'層': '句型', '解釋': [s, 文]}
                out.append({'源': 'c', '行': f'解釋: {s} => {文}', '訂': 訂, '套': 訂, '節點': n['節點'], '標準句': 標})
    return out

def 候選們(d):
    F = _四()
    族們 = []
    for s in d['卡句']:
        try:
            族們.append(F.附近概念族(s, 5))
        except Exception:
            族們.append([])
    d['附近'] = [[n['節點'] for n in 族] for 族 in 族們]
    cs = 候選a(d, 族們) + 候選b(d) + 候選c(d, 族們)
    見, out = (set(), [])
    for c in cs:
        if c['行'] not in 見:
            見.add(c['行'])
            out.append(c)
    return out

def 篩(d, cs, 上限=40):
    中 = []
    for c in cs[:上限]:
        q2 = _套(d['題'], c['套'])
        if not q2:
            c['篩'] = '沒套上'
            continue
        r2 = 解(q2)
        c['篩答'] = None if r2.get('答') is None else str(r2['答'])
        c['篩'] = '中' if 答對(r2, d['標']) else '拒' if r2.get('欄') != '主' else '錯'
        if c['篩'] == '中':
            中.append(c)
    return 中

class 暫存候選:

    def __enter__(self):
        T = _T()
        self.舊 = T.CAND
        self.夾 = Path(tempfile.mkdtemp(prefix='自修_'))
        self.檔 = self.夾 / '訂正候選.jsonl'
        shutil.copyfile(T.正式CAND, self.檔)
        T.CAND = self.檔
        T._快['mtime'] = None
        return self

    def __exit__(self, *a):
        T = _T()
        T.CAND = self.舊
        T._快['mtime'] = None
        shutil.rmtree(self.夾, ignore_errors=True)

def 過門(題, 答, c):
    T = _T()
    訂 = c['訂']
    if 訂.get('解釋'):
        訂 = T.解析(c['行']) or 訂
    with 暫存候選():
        結 = T.學並檢測(題, 答, dict(訂), 來源=來源名)
    return 結

def 落地(列們, 依據):
    T = _T()
    收 = []
    for x in 列們:
        if x.get('狀態') != '自學':
            continue
        x = dict(x, 來源=來源名, 標籤='自修', 自修=依據)
        收.append(x)
    return T.落地(收) if 收 else {'新增': 0, '更新': 0, '略': 0}

def 一題(d, 印=False):
    cs = 候選們(d)
    中 = 篩(d, cs)
    d['候選數'] = len(cs)
    d['候選源'] = dict(collections.Counter((c['源'] for c in cs)))
    d['命中'] = [{k: c.get(k) for k in ('源', '行', '節點', '近鄰', '篩答')} for c in 中]
    d['類'] = '無候選' if not cs else '沒命中' if not 中 else '單一' if len(中) == 1 else '多解'
    if 印:
        print(f"[{d['尺']} {d['號']}] 差{d['差']} 卡句={d['卡句']} 剩字={d['剩字']}（{d['剩字來源']}）")
        print(f"   附近：{d['附近']}")
        for c in cs[:40]:
            print(f"   {c['源']} {c.get('篩', '-')}{('' if c.get('篩答') is None else ' 答' + c['篩答'])}｜{c['行'][:140]}")
    return (d, 中)
篩檔 = MOD / '分層' / '自修_篩.jsonl'
門檔 = MOD / '分層' / '自修_門.jsonl'

def _讀行(p):
    return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()] if p.exists() else []

def 篩段(段=None):
    P = json.loads(池檔.read_text(encoding='utf-8'))
    a, b = (int(x) if x else None for x in (段 or ':').split(':'))
    題們 = P['題'][a:b]
    已 = {x['號'] for x in _讀行(篩檔)}
    t0, n新 = (time.time(), 0)
    for n, d in enumerate(題們, 1):
        if d['號'] in 已:
            continue
        r = 解(d['題'])
        if r.get('欄') != '拒':
            d = dict(d, 類='現在不拒', 差=None, 命中=[])
        else:
            d.update(卡點(d['題'], r))
            if d['差'] not in (1, 2):
                d = dict(d, 類=f"差{d['差']}", 命中=[])
            else:
                d, 中 = 一題(d)
                d['命中'] = [{k: c.get(k) for k in ('源', '行', '訂', '節點', '近鄰', '篩答')} for c in 中]
        with open(篩檔, 'a', encoding='utf-8') as f:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
        n新 += 1
        if n % 20 == 0:
            print(f'   ②③ {n}/{len(題們)}（{time.time() - t0:.0f} 秒）', flush=True)
    print(f"②③ 段 {段 or '全'}：新做 {n新} 題（{time.time() - t0:.0f} 秒）", flush=True)

def 門段(門上限=10, 不落地=False):
    規 = collections.OrderedDict()
    for d in _讀行(篩檔):
        for c in d.get('命中') or []:
            g = 規.setdefault(c['行'], {'c': c, '題': []})
            g['題'].append((d['尺'], d['號'], d['題'], d['標'], d['類']))
    門們 = _讀行(門檔)
    已送 = {x['行'] for x in 門們}
    已救 = {h for x in 門們 if x['生效'] for h in x['題']}
    排 = sorted(規.values(), key=lambda g: (-len(g['題']), 0 if any((t[4] == '單一' for t in g['題'])) else 1))
    n = 0
    for g in 排:
        if n >= 門上限:
            break
        if g['c']['行'] in 已送 or all((t[1] in 已救 for t in g['題'])):
            continue
        尺, 號, q, 標, 類 = g['題'][0]
        t1 = time.time()
        try:
            結 = 過門(q, 標, g['c'])
        except Exception as e:
            結 = {'行': [f'例外 {type(e).__name__}: {e}'[:200]], '生效': False}
        x = {'行': g['c']['行'], '源': g['c']['源'], '題': [t[1] for t in g['題']], '類': [t[4] for t in g['題']], '生效': bool(結.get('生效')), '門檻': 結.get('門檻'), '說': [str(s)[:240] for s in 結.get('行', [])][:5], '秒': round(time.time() - t1)}
        if 結.get('生效'):
            已救.update(x['題'])
            if not 不落地:
                x['落地'] = 落地(結.get('列') or [], {'題': x['題'][:5], '源': x['源'], '類': x['類'][:5], '規則': x['行']})
        with open(門檔, 'a', encoding='utf-8') as f:
            f.write(json.dumps(x, ensure_ascii=False) + '\n')
        n += 1
        說 = x['門檻'] or (x['說'][-1] if x['說'] else '')
        print(f"   ④ {('過' if x['生效'] else '沒過')}｜{x['行'][:100]}｜{x['秒']} 秒｜{說[:160]}", flush=True)
    return 摘()

def 摘():
    結果, 門們 = (_讀行(篩檔), _讀行(門檔))
    計 = collections.Counter((d['類'] for d in 結果))
    源中 = collections.Counter((s for d in 結果 for s in {c['源'] for c in d.get('命中') or []}))
    單源 = collections.Counter((d['命中'][0]['源'] for d in 結果 if d['類'] == '單一'))
    做 = [d for d in 結果 if d.get('差') in (1, 2)]
    規則數 = len({c['行'] for d in 結果 for c in d.get('命中') or []})
    out = {'日期': time.strftime('%Y-%m-%d %H:%M'), '池題': len(json.loads(池檔.read_text(encoding='utf-8'))['題']), '已篩題': len(結果), '類': dict(計), '差1': sum((d['差'] == 1 for d in 做)), '差2': sum((d['差'] == 2 for d in 做)), '生得出候選': len(做) - 計['無候選'], '單一': 計['單一'], '多解': 計['多解'], '沒命中': 計['沒命中'], '單一命中比例': round(計['單一'] / max(1, 計['單一'] + 計['多解']), 3), '命中規則（不重複）': 規則數, '各源命中題': dict(源中), '單一命中的來源': dict(單源), '送門': len(門們), '過門': sum((x['生效'] for x in 門們)), '過門規則': [x['行'] for x in 門們 if x['生效']]}
    摘要檔.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out

def 跑(段=None, 不落地=False, 門上限=10):
    if not 開():
        print('開關 自修=0：不跑')
        return
    篩段(段)
    return 門段(門上限, 不落地)

def _判(r, g):
    if 答對(r, g):
        return '對'
    return '拒' if r.get('欄') != '主' or r.get('答') is None else '錯'

def 量():
    T = _T()
    ids = [d['id'] for d in T.讀候選() if d.get('來源') == 來源名 and d.get('狀態') == '自學' and d.get('id')]
    print(f'自修規則 {len(ids)} 條：{ids}')
    if not ids:
        return {}
    關 = ','.join(ids)

    def 兩臂(q):
        舊 = os.environ.get('訂正候選關')
        os.environ['訂正候選關'] = ','.join((x for x in (舊 or '').split(',') + ids if x))
        try:
            r0 = 解(q)
        finally:
            os.environ.pop('訂正候選關', None) if 舊 is None else os.environ.__setitem__('訂正候選關', 舊)
        return (r0, 解(q))

    def 觸發(q):
        try:
            return any((any((f'#{i} ' in u for i in ids)) for u in T.正規化(q)[1]))
        except Exception:
            return False
    計 = collections.Counter()
    例 = []
    P = json.loads(池檔.read_text(encoding='utf-8'))
    做過 = set()
    for x in _讀行(篩檔):
        if x.get('類') in ('單一', '多解', '沒命中', '無候選'):
            做過.add(x['號'])
    for d in P['題']:
        if 做過 and d['號'] not in 做過:
            continue
        r1 = 解(d['題'])
        j = _判(r1, d['標'])
        計[f'池|拒→{j}'] += 1
        if j == '對':
            例.append(f"池 {d['號']} 拒→對")
    import 引擎
    舊題 = []
    for l in (MOD / '分層' / 'GPT新題_1207.jsonl').read_text(encoding='utf-8').splitlines():
        if l.strip():
            x = json.loads(l)
            舊題.append(('GPT回歸', x['題號'], x['題目'], x['標答']))
    for 尺, k, q, g in 舊題:
        if 尺 == 'GPT回歸':
            r = 解(q)
            j = ('對' if r.get('欄') != '主' or r.get('答') is None else '錯') if g == '拒' else _判(r, g)
            計[f'GPT回歸|現在{j}'] += 1
        if not q or not 觸發(q):
            continue
        計[f'{尺}|觸發'] += 1
        if g in ('拒', None):
            continue
        r0, r1 = 兩臂(q)
        j0, j1 = (_判(r0, g), _判(r1, g))
        if j0 != j1:
            計[f'{尺}|{j0}→{j1}'] += 1
            例.append(f'{尺} {k} {j0}→{j1}')
    out = {'日期': time.strftime('%Y-%m-%d %H:%M'), '規則': ids, '計': dict(計), '例': 例[:40]}
    (MOD / '分層' / '自修_量.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out

def 題(q, g):
    r = 解(q)
    if r.get('欄') != '拒':
        print(f"沒拒答：欄 {r.get('欄')} 答 {r.get('答')}")
        return
    d = {'尺': '單題', '號': '-', '題': q, '標': str(g), **卡點(q, r)}
    一題(d, 印=True)

def main():
    a = sys.argv[1:]
    取 = lambda k, 預=None: a[a.index(k) + 1] if k in a else 預
    if not a:
        print(__doc__)
    elif a[0] == '池':
        池(tuple((取('--尺') or '外池,隨機開發').split(',')))
    elif a[0] == '舊池':
        舊池(tuple((取('--尺') or '副').split(',')), '--重算' in a)
    elif a[0] == '跑':
        跑(取('--段'), '--不落地' in a, int(取('--門上限', 10)))
    elif a[0] == '篩':
        篩段(取('--段'))
    elif a[0] == '門':
        門段(int(取('--門上限', 10)), '--不落地' in a)
    elif a[0] == '摘':
        摘()
    elif a[0] == '量':
        量()
    elif a[0] == '題':
        題(a[1], a[2])
    else:
        print(__doc__)
if __name__ == '__main__':
    main()
