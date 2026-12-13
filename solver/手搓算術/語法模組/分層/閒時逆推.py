# -*- coding: utf-8 -*-
import json
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
from urllib.request import Request, urlopen
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
共用 = Path('__internal__/Agent共用')
帳檔 = HERE / '逆推帳.jsonl'
摘要檔 = 共用 / '白板' / '逆推摘要.md'
待論檔 = 共用 / '白板' / '關著待討論.md'
預設檔 = MOD / '常識' / '常識預設.json'
池檔 = MOD / '英文階梯' / 'orca池_逆推題池.jsonl'
池表 = MOD / '英文階梯' / 'orca池.json'
原始 = Path('__internal__/orca_raw.jsonl')
自家檔 = MOD / '英文階梯' / '自家Orca.json'
連線檔 = Path('__internal__/連線.json')
資源檔 = 共用 / '系統資源.md'
train檔 = MOD / '資訊句' / '自動放積木' / '資料' / 'gsm8k_train_官方.jsonl'
身分 = 'Claude子代理-閒時逆推線第一任'

class 服務:

    def __init__(self):
        if str(MOD) not in sys.path:
            sys.path.insert(0, str(MOD))
        from 服務量測 import 自學連線檔
        self.檔 = Path(自學連線檔('閒時逆推') or 連線檔)
        self.設 = json.loads(self.檔.read_text(encoding='utf-8'))
        self.次 = 0

    def _打(self, 路, 值, timeout=180):
        req = Request(f"http://127.0.0.1:{int(self.設['port'])}{路}", data=json.dumps(值, ensure_ascii=False).encode('utf-8'), headers={'Content-Type': 'application/json', 'Authorization': f"Bearer {self.設['token']}"})
        with urlopen(req, timeout=timeout) as res:
            return json.load(res)

    def 閒(self):
        try:
            s = self._打('/status', {}, timeout=10)
        except Exception as e:
            return (False, f'服務連不上：{e}')
        if s.get('active') or s.get('queued'):
            return (False, f"服務忙 active={s.get('active')} queued={s.get('queued')}")
        return (True, s.get('code', '')[:9])

    def 解(self, 題):
        self.次 += 1
        r = self._打('/solve', {'question': 題})['result']
        答 = r.get('答') if r.get('欄') == '主' else None
        return {'欄': r.get('欄'), '答': None if 答 is None else str(答), '拒因': str(r.get('拒因') or '')[:160], '通報答': None if r.get('欄') != '通報' else None if r.get('答') is None else str(r.get('答'))}

def 資源危險():
    try:
        頭 = 資源檔.read_text(encoding='utf-8').splitlines()[:3]
    except OSError:
        return False
    return any(('危險' in l for l in 頭))

def _分(x):
    if x is None:
        return None
    try:
        return Fraction(str(x).replace(',', '').replace('$', '').strip())
    except Exception:
        return None

def 判(答, 標):
    a, g = (_分(答), _分(標))
    if a is None:
        return '拒'
    if g is None:
        return '標壞'
    if a == g or abs(a - g) <= Fraction(1, 10000) * max(1, abs(g)):
        return '對'
    return '錯'
_句切 = re.compile('(?<=[.!?])\\s+')
_非名 = set('The A An If In On At For How What Which When Where Who Why He She They It Its There Then Each Every After Before During\nWhile Also But And So This That These Those His Her Their Our My Your We You I One Two Three Four Five Six Seven Eight Nine Ten\nMonday Tuesday Wednesday Thursday Friday Saturday Sunday January February March April May June July August September October\nNovember December Find Calculate Assuming Some All Both Half Today Tomorrow Yesterday Last Next First Second Third'.split())

def _句們(題):
    return [s for s in _句切.split(題.strip()) if s]

def _問句(題):
    ss = _句們(題)
    return ss[-1] if ss else ''

def 人名們(題):
    out = []
    for m in re.finditer('\\b(?:(?:Mr|Mrs|Ms|Dr|Uncle|Aunt|Grandma|Grandpa|Coach)\\.?\\s)?[A-Z][a-z]+(?:\\s[A-Z][a-z]+)?\\b', 題):
        w = m.group(0)
        頭 = w.split()[0].rstrip('.')
        if 頭 in _非名:
            w = ' '.join(w.split()[1:])
            if not w or w.split()[0] in _非名:
                continue
        if w not in out:
            out.append(w)
    return out

def 群們(題):
    out = []
    for pat in ('\\b([A-Z][a-z]+ and [A-Z][a-z]+)\\b', '\\b([A-Z][a-z]+ and (?:his|her) [a-z]+s)\\b', '\\b((?:the|The) [a-z]+ (?:team|class|family|group|club|band|pair|couple))\\b', '\\b(Team [A-Z][a-z]+(?: [A-Z][a-z]+)?)\\b'):
        for m in re.finditer(pat, 題):
            g = m.group(1)
            g = 'the' + g[3:] if g.startswith('The ') else g
            if g not in out:
                out.append(g)
    return out

def _換代名(題, 候選, 型):
    if 型 == 'they':
        對 = [('\\bThey\\b', 候選[0].upper() + 候選[1:]), ('\\bthey\\b', 候選), ('\\btheir\\b', 候選 + "'s"), ('\\bTheir\\b', 候選 + "'s"), ('\\bthem\\b', 候選)]
    else:
        對 = [('\\bHe\\b', 候選), ('\\bhe\\b', 候選), ('\\bShe\\b', 候選), ('\\bshe\\b', 候選), ('\\bhis\\b', 候選 + "'s"), ('\\bHis\\b', 候選 + "'s"), ('\\bhim\\b', 候選)]
    for p, r in 對:
        題 = re.sub(p, r, 題)
    return 題

def 偵_指涉(題, 拒因):
    if 'they 沒有前文主詞群' in 拒因:
        型, 候 = ('they', 群們(題) + 人名們(題)[:2])
    elif '沒有前文主詞' in 拒因:
        型, 候 = ('he', 人名們(題))
    else:
        return None
    候 = [c for c in 候 if c][:3]
    if not 候:
        return None
    return {'種類': '指涉', '缺格': f'代名詞 {型} 的指涉', '型': '選', '候選': 候, '補': lambda v, 題=題, 型=型: _換代名(題, v, 型), '首鎖': 候[0]}
_介 = '(?:in|on|at|during)(?!\\s+(?:each|every|per|a|an)\\b)'

def 偵_列舉承接(題, 拒因):
    新, 名 = ([], None)
    for s in _句們(題):
        m = re.search('\\b\\d+(?:\\.\\d+)?\\s+((?:[a-z-]+\\s){0,2}?[a-z]+s)\\s+' + _介 + '\\b', s)
        t = s
        if m:
            n = m.group(1).split()[-1]
            t2 = s[:m.end()] + re.sub('(,\\s+(?:and\\s+)?|\\band\\s+)(\\d+(?:\\.\\d+)?)\\s+(?=' + _介 + '\\b)', lambda k: f'{k.group(1)}{k.group(2)} {n} ', s[m.end():])
            if t2 != s:
                t, 名 = (t2, n)
        m2 = re.search('\\b\\d+\\s+(?:[a-z-]+\\s){0,2}?((?:[a-z-]+\\s)?[a-z]+s)\\b[^.]*?\\b(\\d+)\\s+([a-z-]+)\\s+ones\\b', t)
        if m2:
            head = m2.group(1)
            t = re.sub('\\b(\\d+)\\s+([a-z-]+)\\s+ones\\b', lambda k: f'{k.group(1)} {k.group(2)} {head}', t, count=1)
            名 = 名 or head
        新.append(t)
    if 名 is None:
        return None
    補後 = ' '.join(新)
    return {'種類': '列舉名詞承接', '缺格': '列舉中裸數的名詞', '型': '定', '值': 名, '補': lambda v, x=補後: x}
_期 = [('week', '\\b(?:a|per|each|every) day\\b|\\bdaily\\b', '\\bweeks?\\b', '\\b(?:\\d+|one|two|three|four|five|six|seven)\\s+days?\\s+(?:a|per|in a|each|every|of the)\\s+week\\b|\\bweekdays?\\b|\\bwork(?:ing)? days?\\b|\\bschool days?\\b|\\bMonday\\b|\\bFriday\\b', 'There are 7 days in a week.', 'week/day', 7), ('hour', '\\b(?:a|per|each|every) minute\\b', '\\bhours?\\b', '\\b60 minutes\\b', 'There are 60 minutes in an hour.', 'hour/minute', 60), ('year', '\\b(?:a|per|each|every) month\\b|\\bmonthly\\b', '\\byears?\\b', '\\b12 months\\b', 'There are 12 months in a year.', 'year/month', 12)]

def 偵_期換算(題, 拒因):
    q = _問句(題)
    for 名, 率, 問, 明, 句, 鍵, 值 in _期:
        if re.search(率, 題, re.I) and re.search(問, q, re.I) and (not re.search(明, 題, re.I)):
            ss = _句們(題)
            補後 = ' '.join(ss[:-1] + [句, ss[-1]])
            return {'種類': '期換算因子', '缺格': f"1 {名} 幾{鍵.split('/')[1]}", '型': '定', '值': f'{鍵}={值}', '補': lambda v, x=補後: x}
    return None

def 偵_量詞(題, 拒因):
    if re.search('\\bdozens?\\b', 題, re.I) and (not re.search('\\b12\\b[^.]*\\bdozen|\\bdozen\\b[^.]*\\b12\\b', 題, re.I)):
        ss = _句們(題)
        補後 = ' '.join(ss[:-1] + ['One dozen is 12.', ss[-1]])
        return {'種類': '量詞換算', '缺格': '1 dozen 幾個', '型': '定', '值': 'dozen=12', '補': lambda v, x=補後: x}
    return None

def 偵_起始量(題, 拒因):
    m = re.search('\\bhow many ([a-z]+(?: [a-z]+)?) (?:does|do|did|will) ((?:his |her |their )?[A-Za-z]+(?: [A-Z][a-z]+)?) (?:have|has|own)\\b', _問句(題), re.I)
    if not m:
        return None
    物, 人 = (m.group(1), m.group(2))
    前 = ' '.join(_句們(題)[:-1])
    人頭 = 人.split()[-1]
    if re.search('\\b' + re.escape(人頭) + '\\b\\s+(?:has|had|have|owns|owned|started with|starts with)\\s+(?:\\$?\\d|a |an |some |several )', 前, re.I):
        return None
    人主 = 人[0].upper() + 人[1:]
    return {'種類': '起始量為零', '缺格': f'{人} 的 {物} 起始量', '型': '值', '預設': 0, '補': lambda v, 題=題, 人主=人主, 物=物: f'{人主} had {v} {物} at first. ' + 題}

def 偵_讀不出句(題, 拒因):
    m = re.search('第 (\\d+) 句讀不出', 拒因)
    if m:
        return {'種類': '原文句未接', '缺格': f'第 {m.group(1)} 句的數量', '型': '①'}
    m = re.search('問句的條件讀不出：(.{0,60})', 拒因)
    if m:
        return {'種類': '條件句未接', '缺格': '問句 If 條件裡的量', '型': '①'}
    return None
種類們 = [偵_列舉承接, 偵_期換算, 偵_量詞, 偵_指涉, 偵_起始量, 偵_讀不出句]
定型種類 = {'列舉名詞承接', '期換算因子', '量詞換算', '起始量為零'}
_拒因缺格式 = re.compile('未知量不夠|沒有 @|同單位的量|沒說場所|沒有前文|資訊丟失|條件讀不出')

def 文偵(題):
    return [d(題, '')['種類'] for d in (偵_列舉承接, 偵_期換算, 偵_量詞) if d(題, '')]

def 逆推一題(S, 號, 題, 標, 源):
    列 = {'題號': 號, '源': 源, '時間': time.strftime('%Y-%m-%d %H:%M'), '標': str(標)}
    r0 = S.解(題)
    列.update(原欄=r0['欄'], 原拒因=r0['拒因'][:120])
    if r0['答'] is not None:
        列.update(缺格=None, 類='已答', 原答=r0['答'], 原判=判(r0['答'], 標))
        return 列
    偵 = [d for d in (f(題, r0['拒因']) for f in 種類們) if d]
    if not 偵:
        列.update(缺格=None, 類='未偵測', 說明='拒因／題文沒有缺一格的訊號')
        return 列
    試 = []
    for d in 偵[:2]:
        結 = _試(S, d, 題, 標)
        試.append(結)
        if 結['類'] in ('①', '②', '③'):
            break
    主 = next((t for t in 試 if t['類'] in ('②', '①', '③')), 試[0])
    列.update({k: 主[k] for k in ('種類', '缺格', '類', '逆推值', '補上', '補後答', '補後結果', '說明') if k in 主})
    if len(試) > 1:
        列['其他試'] = [{k: t.get(k) for k in ('種類', '類', '補後結果')} for t in 試 if t is not 主]
    列['服務次'] = S.次
    return 列

def _試(S, d, 題, 標):
    t = {'種類': d['種類'], '缺格': d['缺格']}
    型 = d['型']
    if 型 == '①':
        t.update(類='①', 逆推值='原文已寫（拒因點名）', 補上=False, 補後結果='未試', 說明='交讀英文線')
        return t
    if 型 == '定':
        r = S.解(d['補'](None))
        j = 判(r['答'], 標)
        t.update(逆推值=d['值'], 補上=j == '對', 補後答=r['答'], 補後結果=j)
        if j == '對':
            t.update(類='②', 說明='補規範預設後引擎自算＝標答；只有一種讀法')
        elif j == '錯':
            t.update(類='非單格', 說明=f"補後答 {r['答']}≠標答：還缺別的或讀錯（{r['拒因'][:40]}）")
        else:
            t.update(類='非單格', 說明=f"補後仍拒：{r['拒因'][:60]}")
        return t
    if 型 == '選':
        結 = {}
        for c in d['候選']:
            r = S.解(d['補'](c))
            結[c] = r['答']
        有 = {c: a for c, a in 結.items() if a is not None}
        中 = [c for c, a in 有.items() if 判(a, 標) == '對']
        t['候選答'] = 結
        if not 有:
            t.update(類='非單格', 逆推值=None, 補上=False, 補後結果='拒', 說明='每個候選指涉補上都還是拒答')
            return t
        異 = len({_分(a) for a in 有.values()})
        if 異 == 1 or d['首鎖'] in 中:
            v = 中[0] if 中 else None
            if d['首鎖'] in 中:
                v = d['首鎖']
            t.update(類='①', 逆推值=v, 補上=False, 補後答=有.get(v) if v else next(iter(有.values())), 補後結果='對' if 中 else '錯', 說明='指涉對象原文有寫' + ('（首次鎖定即得）' if v == d['首鎖'] else '（候選答都一樣）') + '，程式沒接上 → 交讀英文線')
        else:
            t.update(類='③', 逆推值=中[0] if 中 else None, 補上=False, 補後答=None, 補後結果='不補', 說明=f"候選指涉給不同答案 {有}，首次鎖定 {d['首鎖']} 不對 → 兩種以上讀法，進長尾")
        return t
    r0 = S.解(d['補'](d['預設']))
    j0 = 判(r0['答'], 標)
    t.update(補後答=r0['答'], 補後結果=j0)
    if j0 == '對':
        t.update(類='②', 逆推值=d['預設'], 補上=True, 說明='補預設值後引擎自算＝標答')
        return t
    if r0['答'] is None:
        t.update(類='非單格', 逆推值=None, 補上=False, 說明=f"補預設後仍拒：{r0['拒因'][:60]}")
        return t
    r1 = S.解(d['補'](1))
    a0, a1, g = (_分(r0['答']), _分(r1['答']), _分(標))
    if a1 is None or a1 == a0 or g is None:
        t.update(類='非單格', 逆推值=None, 補上=False, 說明='起始量變了答案不變／拒 → 這格不是缺的那格')
        return t
    v = (g - a0) / (a1 - a0) * (1 - 0)
    原數 = {_分(x) for x in re.findall('\\d+(?:\\.\\d+)?', 題)}
    t.update(逆推值=str(v), 補上=False)
    if v in 原數:
        t.update(類='①', 說明=f'逆推起始量 {v} 原文有出現 → 程式沒接上')
    else:
        t.update(類='非單格', 說明=f'逆推起始量 {v} 不是預設、原文也沒有 → 不是規範省略')
    return t

def _排除號():
    out = {'train-373'}
    if str(MOD) not in sys.path:
        sys.path.insert(0, str(MOD))
    import 抽題
    劃 = 抽題.劃分()
    out |= 劃['驗收'] | 劃['永久排除'] | 劃['近似驗收半']
    try:
        out |= set(json.load(open(MOD / '英文階梯' / '隨機池.json', encoding='utf-8'))['驗收'])
    except OSError:
        pass
    return out

def 已做():
    s = set()
    if 帳檔.exists():
        for l in 帳檔.open(encoding='utf-8'):
            if l.strip():
                s.add(json.loads(l)['題號'])
    return s

def 池題(要):
    列 = {r[0]: r for r in json.load(open(池表, encoding='utf-8'))['列']}
    要 = {k for k in 要 if k in 列 and (not 列[k][2])}
    out = {}
    with 原始.open(encoding='utf-8') as f:
        for l in f:
            i = l.find('"id": "')
            k = l[i + 7:i + 18] if i >= 0 else ''
            if k in 要:
                d = json.loads(l)
                out[k] = (d['question'], 列[k][1])
    return out

def 選題(源, n):
    做, 排 = (已做(), _排除號())
    if 源 == '自家':
        rows = json.load(open(自家檔, encoding='utf-8'))['rows']
        c = [(r['id'], r['question'], r['expected']) for r in rows if r.get('pool') == '主池' and r['id'] not in 做 and (r.get('original_id') not in 排)]
        c.sort(key=lambda x: (not 文偵(x[1]),))
        return c[:n]
    池 = [json.loads(l) for l in 池檔.open(encoding='utf-8') if l.strip()]
    池 = [p for p in 池 if p['題號'] not in 做 and p['題號'] not in 排 and (not p['題號'].startswith(('test', 'train')))]
    先 = [p['題號'] for p in 池 if _拒因缺格式.search(p['拒因'])]
    題 = 池題({p['題號'] for p in 池})
    c = [(k, 題[k][0], 題[k][1]) for k in 題 if 文偵(題[k][0])]
    c += [(k, 題[k][0], 題[k][1]) for k in 先 if k in 題 and (not 文偵(題[k][0]))]
    return c[:n]

def 跑(argv):
    n = int(_參(argv, '--批', 20))
    源 = _參(argv, '--源', '池')
    if 資源危險():
        print('系統資源危險，跳過')
        return 0
    S = 服務()
    閒, 訊 = S.閒()
    if not 閒:
        print(f'忙，跳過（{訊}）')
        return 0
    題們 = 選題(源, n)
    print(f'服務 {S.檔.name} {訊} 閒；本批 {len(題們)} 題（源 {源}）')
    計 = {}
    with 帳檔.open('a', encoding='utf-8') as f:
        for 號, 題, 標 in 題們:
            閒, 訊 = S.閒()
            if not 閒:
                print(f'中途服務變忙（{訊}），收工')
                break
            try:
                列 = 逆推一題(S, 號, 題, 標, 源)
            except Exception as e:
                列 = {'題號': 號, '源': 源, '類': '服務錯', '說明': str(e)[:120]}
            f.write(json.dumps(列, ensure_ascii=False) + '\n')
            f.flush()
            計[列['類']] = 計.get(列['類'], 0) + 1
            print(f"{號} {列['類']} {列.get('種類', '')} {列.get('逆推值', '')} {列.get('補後結果', '')}")
    print('本批', 計, '服務次', S.次)
    寫摘要()
    return 0

def _參(argv, 名, 預):
    for i, x in enumerate(argv):
        if x == 名 and i + 1 < len(argv):
            return argv[i + 1]
        if x.startswith(名 + '='):
            return x.split('=', 1)[1]
    return 預

def 帳():
    if not 帳檔.exists():
        return []
    return [json.loads(l) for l in 帳檔.open(encoding='utf-8') if l.strip()]

def 已登記種類():
    d = json.load(open(預設檔, encoding='utf-8'))['預設']
    名 = {'期換算因子': '期換算因子', '起始量為零': '起始量為零', '量詞換算': '裸數單位'}
    return {k for k, v in 名.items() if v in d} | {k for k in d}

def 寫摘要():
    rows = 帳()
    from collections import Counter, defaultdict
    類 = Counter((r.get('類') for r in rows))
    種 = defaultdict(Counter)
    例 = {}
    for r in rows:
        if r.get('種類'):
            種[r['種類']][r.get('類')] += 1
            種[r['種類']]['補上'] += bool(r.get('補上'))
            if r.get('類') in ('①', '②', '③') and r['種類'] not in 例:
                例[r['種類']] = r
    登 = 已登記種類()
    L = [f"# 逆推摘要（{身分}；{time.strftime('%m-%d %H:%M')} 由 分層\\閒時逆推.py 摘要 自動重寫）", '', '。帳：`分層\\逆推帳.jsonl`。', '標答只用來驗收逆推出的那一格；引擎答案只來自補句後重算。', '', f'- 總 {len(rows)} 題：' + '、'.join((f'{k} {v}' for k, v in 類.most_common())), '', '| 省略種類 | 出現 | ① | ② | ③ | 非單格 | 補上 | 常識預設已登記 |', '|---|---|---|---|---|---|---|---|']
    for k, c in sorted(種.items(), key=lambda x: -sum((v for kk, v in x[1].items() if kk != '補上'))):
        tot = sum((v for kk, v in c.items() if kk != '補上'))
        L.append(f"| {k} | {tot} | {c['①']} | {c['②']} | {c['③']} | {c['非單格']} | {c['補上']} | {('是' if k in 登 else '否')} |")
    L += ['', '## 還差什麼概念', '']
    for k, c in 種.items():
        if c['非單格']:
            L.append(f"- {k}：{c['非單格']} 題補上這格還算不出 → 不只缺一塊（多半同題還有讀題缺口），先看 ① 線")
        if c['②'] and k not in 登:
            L.append(f"- {k}：② {c['②']} 題、尚未登記常識預設（滿 3 題一致就登記）")
        if c['②'] and k in 登:
            L.append(f"- {k}：已登記預設但引擎拒答時沒自己套上（② {c['②']} 題）→ 讀英文線接 `閒時逆推.補預設(題文)` 當拒答後重讀")
    L += ['', '## 每類一例', '']
    for k, r in 例.items():
        L.append(f"- {k}（{r['類']}）`{r['題號']}`：缺 {r.get('缺格')} → 逆推 {r.get('逆推值')} → 補後 {r.get('補後答')}（{r.get('補後結果')}）；{r.get('說明', '')}")
    L += ['', '巡檢叫起：`python -B -X utf8 分層\\閒時逆推.py 跑 --批 20`（在 語法模組\\ 底下；忙就自己退）。', '']
    摘要檔.write_text('\n'.join(L), encoding='utf-8')

def 登記檢查(argv):
    from collections import defaultdict
    群 = defaultdict(list)
    for r in 帳():
        if r.get('類') == '②' and r.get('補後結果') == '對':
            群[r['種類']].append(r)
    登 = 已登記種類()
    for k, rs in 群.items():
        值 = {str(r.get('逆推值')) for r in rs}
        print(f"{k}: ② {len(rs)} 題；逆推值 {sorted(值)[:6]}；{('已登記' if k in 登 else '未登記')}")
    return 0

def 補預設(題文):
    d = json.load(open(預設檔, encoding='utf-8'))['預設']
    out = []
    for f, 鍵 in ((偵_列舉承接, '列舉名詞承接'), (偵_期換算, '期換算因子'), (偵_量詞, '裸數單位')):
        x = f(題文, '')
        if x and 鍵 in d and d[鍵].get('開', True):
            out.append((x['種類'], x['補'](None)))
    return out

def 淨效益(argv):
    種 = _參(argv, '--種類', '列舉名詞承接')
    上限 = int(_參(argv, '--上限', 200))
    f = {'列舉名詞承接': 偵_列舉承接, '期換算因子': 偵_期換算, '量詞換算': 偵_量詞}[種]
    排 = _排除號()
    觸 = []
    for i, l in enumerate(train檔.open(encoding='utf-8')):
        if not l.strip():
            continue
        d = json.loads(l)
        k = d.get('id') or f'train-{i}'
        if k in 排:
            continue
        x = f(d['question'], '')
        if x:
            m = re.search('####\\s*(-?[\\d,\\.]+)', d.get('answer', ''))
            觸.append((k, d['question'], m.group(1).replace(',', '') if m else None, x))
    print(f'train（扣驗收）偵測到 {種}：{len(觸)} 題；本次上限 {上限}')
    S = 服務()
    計 = {'原已答': 0, '救回': 0, '新錯': 0, '仍拒': 0}
    救, 錯 = ([], [])
    for k, q, g, x in 觸[:上限]:
        閒, 訊 = S.閒()
        if not 閒:
            print(f'服務變忙（{訊}），停在 {k}')
            break
        r = S.解(q)
        if r['答'] is not None:
            計['原已答'] += 1
            continue
        r2 = S.解(x['補'](None))
        j = 判(r2['答'], g)
        if j == '對':
            計['救回'] += 1
            救.append(k)
        elif j == '錯':
            計['新錯'] += 1
            錯.append((k, r2['答'], g))
        else:
            計['仍拒'] += 1
    print(json.dumps({'種類': 種, **計, '救回例': 救[:10], '新錯例': 錯[:10]}, ensure_ascii=False))
    return 0

def main(argv):
    if not argv:
        print(__doc__)
        return 0
    c = argv[0]
    if c == '跑':
        return 跑(argv[1:])
    if c == '摘要':
        寫摘要()
        return 0
    if c == '登記檢查':
        return 登記檢查(argv[1:])
    if c == '淨效益':
        return 淨效益(argv[1:])
    print(__doc__)
    return 2
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
