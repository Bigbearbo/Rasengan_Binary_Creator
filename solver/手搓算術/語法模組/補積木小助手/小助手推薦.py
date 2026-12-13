# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
from pathlib import Path
這裡 = Path(__file__).resolve().parent
MOD = 這裡.parent
sys.path.insert(0, str(MOD))
import 取題
import 能力階梯 as LA
import 螺旋宣告 as D
經驗檔 = 這裡 / '前測紀錄.jsonl'
結果檔 = 這裡 / '小助手推薦_留一.json'
卡轉螺 = LA.表['卡詞→螺旋詞']
運算轉螺 = {'add': '式加', 'sub': '式減', 'mul': '式乘', 'div': '式除'}
所求詞 = {'have': '擁有', 'rate': '速率', 'price': '單價', 'cost': '單價'}
保底筆數, 保底信任, 借經驗靜音 = (5, 0.3, 0.3)
_不算詞 = {'ask', 'add', 'sub', 'mul', 'div', 'sum', 'round', 'floor', 'ceil'}

def 卡詞們(卡):
    s = set()
    for l in 卡:
        x = l.split(' "')[0]
        for w in re.findall('\\b([a-z_]+)\\(', x):
            if w == 'equation' and LA._前向方程(x, 卡):
                continue
            if w in 卡轉螺:
                s.add(卡轉螺[w])
            elif w in 運算轉螺:
                s.add(運算轉螺[w])
            elif LA.卡詞階.get(w) == 4:
                s.add('增加')
    return s

def 謂詞們(卡):
    行 = LA.依賴行(卡) + [l for l in 卡 if l.lstrip().startswith('ask(')]
    return {w for l in 行 for w in re.findall('\\b([a-z_]+)\\(', l.split(' "')[0]) if w not in _不算詞}

def 取w(訊, h):
    for 階, 理由, 行 in 訊:
        if 階 != h:
            continue
        m = re.match('詞 (\\w+)', 理由)
        if m:
            w = m.group(1)
            return 卡轉螺.get(w) or ('增加' if LA.卡詞階.get(w) == 4 else w)
        if '前向方程' in 理由 or 理由.startswith('所求式'):
            m2 = re.search('\\b(add|sub|mul|div)\\(', 行)
            return 運算轉螺[m2.group(1)] if m2 else '式乘'
        if '目標反解' in 理由:
            return '目標'
        if '反解' in 理由:
            for a, r, _ in 訊:
                m3 = re.match('詞 (\\w+)', r)
                if a == 4 and m3:
                    return 卡轉螺.get(m3.group(1), '增加')
            return '增加'
        if '組合' in 理由:
            return '問題（多個）'
        if '常識' in 理由:
            return '式常'
    return '擁有'

def 頂詞(訊, h):
    return {m.group(1) for a, r, _ in 訊 if a == h for m in [re.match('詞 (\\w+)', r)] if m}

def 取吐(卡):
    asks = [l.split(' "')[0] for l in 卡 if l.lstrip().startswith('ask(')]
    if not asks:
        return '擁有'
    m = re.match('\\s*ask\\((\\w+)\\(', asks[0])
    return 所求詞.get(m.group(1), '擁有') if m else '擁有'

def _塊名(s):
    return re.split('[（(]', str(s))[0].strip()
池法 = '新'
禁罰 = 1.0
鄰距 = 1
源權 = 2.0
靜音保底 = '依賴'
排除源 = set()
_字停 = _不算詞 | {'ask', 'each', 'per', 'the', 'and', 'dollar', 'dollars', 'start', 'end', 'now', 'total'}
同義歸一 = True
同義 = {'收入': ('income', 'salary', 'wage', 'earn', 'earning', 'paycheck', 'pay check', 'allowance', 'stipend'), '利潤': ('profit', 'gain', 'net', 'markup', 'margin'), '營收': ('revenue', 'sale', 'gross', 'proceed', 'takings'), '預算': ('budget', 'fund', 'saving', 'afford'), '成本': ('cost', 'expense', 'spending', 'charge', 'fee', 'bill')}
_同義表 = {w: k for k, ws in 同義.items() for w in ws}

def 卡字(卡):
    s = set()
    for l in 卡:
        x = l.split(' "')[0]
        if x.lstrip().startswith('參考算法('):
            continue
        for t in re.findall('[a-z][a-z_\\-]+', x.lower()):
            if len(t) >= 3 and t not in _字停:
                t = t[:-1] if t.endswith('s') and len(t) > 4 and (not t.endswith('ss')) else t
                s.add(t)
                if 同義歸一 and t in _同義表:
                    s.add('=' + _同義表[t])
    return s

def 宣名(s):
    s = str(s or '')
    名們 = [d['名'] for d in D.載入()['宣告']]
    有 = sorted((n for n in 名們 if n in s), key=len, reverse=True)
    if 有:
        return 有[0]
    b = _塊名(s)
    return next((n for n in 名們 if _塊名(n) == b), b)
問句讀 = True
問權 = 1.0
池限 = None
只本洞剔 = False
問字併 = True
_剩字 = re.compile('\\b(left|remain|remains|remaining|rest|leftover)\\b')
_合計字 = re.compile('\\b(total|altogether|in all|combined|sum|together|overall|in total)\\b')
_群字 = re.compile('\\b(?:the|all|those|these)\\s+(?:two|three|four|five|six|seven|eight|nine|ten|\\d+)\\s+[a-z]+|\\bboth\\b|\\beach of the\\b')

def 問句(題):
    t = str(取題.取(題).get('題目') or '')
    句們 = [s.strip() for s in re.split('(?<=[.!?])\\s+', t) if s.strip()]
    問 = [s for s in 句們 if s.endswith('?')]
    return (問[-1] if 問 else 句們[-1] if 句們 else '').lower()

def 問段(題):
    q = 問句(題)
    ms = list(re.finditer('\\b(how|what|which|calculate|find|determine)\\b', q))
    return q[ms[-1].start():] if ms else q

def 問字(題):
    s = set()
    if not 問字併:
        return s
    for t in re.findall('[a-z][a-z\\-]+', 問段(題)):
        if len(t) >= 3 and t not in _字停 and (t not in ('how', 'many', 'much', 'what', 'does', 'did', 'will', 'was', 'were', 'has', 'have', 'this', 'that', 'for')):
            t = t[:-1] if t.endswith('s') and len(t) > 4 and (not t.endswith('ss')) else t
            s.add('q:' + t)
    return s

def 題字(題):
    卡 = 取題.取(題)['卡']
    return 卡字(卡) | (問字(題) if 問句讀 else set())

def 算式所求(卡):
    a = next((l.split(' "')[0] for l in 卡 if l.lstrip().startswith('ask(')), '')
    m = re.match('\\s*ask\\((add|sub|mul|div)\\(', a)
    return m.group(1) if m else None

def _事實行(卡):
    out = []
    for l in 卡:
        x = l.split(' "')[0].strip()
        if x.startswith(('ask(', '參考算法(')) or '#常識' in l:
            continue
        m = re.match('([a-z_]+)\\(\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*,', x)
        if m:
            out.append(m.groups())
    return out

def 觸發(題, 卡=None):
    卡 = 卡 or 取題.取(題)['卡']
    q = 問段(題)
    op = 算式所求(卡)
    a = next((l.split(' "')[0] for l in 卡 if l.lstrip().startswith('ask(')), '')
    事 = _事實行(卡)
    標 = set()
    if op:
        標.add('算式所求')
    if _剩字.search(q):
        標.add('問剩')
    if _合計字.search(q):
        標.add('問合計')
    if _群字.search(q):
        標.add('問群')
    by = collections.defaultdict(set)
    for p, o, x in 事:
        by[p].add((o, x))
    同謂 = any((len({o for o, _ in v}) >= 2 or len({x for _, x in v}) >= 2 for p, v in by.items() if len(v) >= 2))
    if 同謂:
        標.add('同謂詞多行')
    m = re.match('\\s*ask\\(([a-z_]+)\\(\\s*([^,()]+?)\\s*,\\s*([^,()]+?)\\s*,', a)
    if m and (not op) and (m.group(1) in by) and (m.group(3) not in {x for _, _, x in 事}):
        標.add('所求物不在卡')
    if any((p in ('subset', 'ratio') for p, _, _ in 事)) or re.search('\\b(subset|ratio)\\(', ' '.join(卡)):
        標.add('卡有子集')
    if re.search('mul\\(\\s*\\d+/\\d+', a):
        標.add('所求乘分數')
    分 = {}
    if op and '問剩' in 標 and ('所求乘分數' not in 標):
        分['問句改所求·算'] = 2.0
    if ('問合計' in 標 or '問群' in 標) and 同謂 and (op in ('add',) or (op == 'mul' and 'add(' in a) or '所求物不在卡' in 標):
        分['家族合計'] = 2.0
    if op and '卡有子集' in 標 and ('div(' in a) and re.search('\\b(subset|ratio)\\(', a):
        分['比例網'] = 2.0
    if 骨架讀:
        骨架分 = 問句骨架(q, 卡, 事, 標)
        for k, v in 骨架分.items():
            if k == '-問句改所求·算':
                分.pop('問句改所求·算', None)
            else:
                分[k] = max(分.get(k, 0), v)
    return (分, 標)
骨架讀 = True
骨架關 = set()
_同數 = re.compile('\\bthe same (?:number|amount|quantity|count) of\\b[^?]*?\\bas\\b|\\bas many [a-z ]+? as\\b|\\bas much [a-z ]+? as\\b')
_否定 = re.compile("\\b(?:not|never|no longer|yet|don't|doesn't|didn't|haven't|hasn't|aren't|isn't|weren't|wasn't)\\b|n't\\b")
_比較 = re.compile('\\b(?:longer|shorter|taller|heavier|lighter|older|younger|farther|further|faster|slower|cheaper|bigger|larger|smaller|higher|lower|difference)\\b')
_多少於 = re.compile('\\bhow (?:many|much)\\b[^?]*?\\b(?:more|fewer|less)\\b[^?]*?\\bthan\\b')

def 問句骨架(q, 卡, 事, 標):
    out = {}
    謂 = {p for p, _, _ in 事}
    有 = lambda k: k not in 骨架關
    if 有('同數') and _同數.search(q):
        out['目標差額'] = 2.0
    if 有('補集') and '卡有子集' in 標 and _否定.search(q):
        out['百分比補集'] = 2.0
    if 有('比較') and (_比較.search(q) or _多少於.search(q)):
        out['差額'] = 2.0
    if 有('純率剩') and '問剩' in 標 and ('算式所求' in 標) and 謂 and (謂 <= {'rate'}):
        out['差額'] = 2.5
        out['-問句改所求·算'] = 1.0
    return out
_源 = {}
源加前瞻 = True

def 前瞻來源():
    import 前瞻考 as Q
    return [(宣名(r['實際塊']), r['題號']) for r in Q.讀() if r.get('實際塊')]

def 源索引():
    if not _源:
        import math
        塊源 = collections.defaultdict(list)
        宣們 = D.載入()['宣告']
        對 = [(d['名'], h) for d in 宣們 for h in D.來源洞們(d['名'], 宣們) if str(h).startswith('train-')]
        對 += [(宣名(e['實際塊']), e['題號']) for e in 讀經驗()]
        if 源加前瞻:
            對 += 前瞻來源()
        對 = list(dict.fromkeys(對))
        for 名, h in 對:
            try:
                塊源[名].append((h, 題字(h)))
            except Exception:
                continue
        df = collections.Counter((t for v in 塊源.values() for _, s in v for t in s))
        N = sum((len(v) for v in 塊源.values()))
        _源['塊'] = 塊源
        _源['idf'] = collections.defaultdict(lambda: math.log(N + 1) + 1, {t: math.log((N + 1) / (c + 1)) + 1 for t, c in df.items()})
    return _源

def _餘弦(a, b, idf):
    if not a or not b:
        return 0.0
    w = lambda s: sum((idf[t] ** 2 for t in s)) ** 0.5
    return sum((idf[t] ** 2 for t in a & b)) / (w(a) * w(b))

def 源相似(字, 名, 排除=()):
    S = 源索引()
    return max((_餘弦(字, s, S['idf']) for h, s in S['塊'].get(名, []) if h not in 排除), default=0.0)

def 候選池(h, w, 吐, 螺, 字, 排除=(), 加分=None):
    out = []
    加分 = 加分 or {}
    for d in D.載入()['宣告']:
        if not d.get('吃') or not isinstance(d.get('階'), int):
            continue
        if 池限 is not None and d['名'] not in 池限:
            continue
        if 只本洞剔 and 排除:
            源們 = {h0 for h0 in D.來源洞們(d['名'], D.載入()['宣告']) if str(h0).startswith('train-')}
            if 源們 and 源們 <= set(排除):
                continue
        if d['名'] in 加分:
            out.append((round(10 + 問權 * 加分[d['名']] + 源權 * 源相似(字, d['名'], 排除), 4), d['名']))
            continue
        階們 = {d['階']} | {x for x in d.get('混階') or [] if isinstance(x, int)}
        距 = min((abs(h - s) for s in 階們))
        if 距 > 1 or d.get('吐') != 吐:
            continue
        撞禁 = bool({D._詞(y) for y in d.get('禁', [])} & set(螺))
        if 撞禁 and 禁罰 is None:
            continue
        吃 = {D._詞(y) for y in d['吃']}
        分 = 源權 * 源相似(字, d['名'], 排除) + (w in 吃) + 0.5 * (距 == 0) + 0.5 * len(set(螺) & 吃) / max(1, len(螺)) - (禁罰 or 0) * 撞禁
        out.append((round(分, 4), d['名']))
    return sorted(out, key=lambda x: -x[0])

def 讀經驗(排除=()):
    out = {}
    for l in 經驗檔.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        if r.get('判') in ('同', '近', '錯') and r.get('實際階') is not None and (r['題號'] not in 排除):
            out[r['題號']] = {'題號': r['題號'], '實際階': r['實際階'], '實際塊': _塊名(r.get('實際塊', ''))}
    return list(out.values())

def 經驗特徵(經驗們):
    out = []
    for e in 經驗們:
        卡 = 取題.取(e['題號'])['卡']
        h, 訊 = LA.分階(卡, 只看所求=True, 結構=True)
        out.append(dict(e, h=h, 頂=頂詞(訊, h), 詞=謂詞們(卡), 帳=帳詞(卡)))
    return out

def 帳詞(卡):
    return LA.結構訊號(卡, LA.依賴行(卡) + [l for l in 卡 if l.lstrip().startswith('ask(')])[1]

def 校準表(特):
    對, 錯, 類對, 類錯 = (collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter())
    for e in 特:
        for w in e['頂']:
            推高 = e['h'] > e['實際階']
            (錯 if 推高 else 對)[w] += 1
            (類錯 if 推高 else 類對)[LA.卡詞階.get(w), w in e.get('帳', ())] += 1

    def 信任(w, 帳=False):
        if 對[w] + 錯[w] >= 2:
            return (對[w] + 1) / (對[w] + 錯[w] + 2)
        c = (LA.卡詞階.get(w), 帳)
        n = 類對[c] + 類錯[c]
        if n >= 2:
            t = (類對[c] + 1) / (n + 2)
            if n < 保底筆數:
                t = max(t, 保底信任)
            return t + (0.5 - 借經驗靜音)
        return 0.5
    升 = {}
    for w in set().union(*(e['詞'] for e in 特)) if 特 else ():
        有 = [e for e in 特 if w in e['詞']]
        低 = [e for e in 有 if e['實際階'] > e['h']]
        if len(低) >= 2 and len(低) > len(有) - len(低):
            升[w] = min((e['實際階'] for e in 低))
    明細 = {w: {'對': 對[w], '錯': 錯[w], '信任': round(信任(w), 2)} for w in set(對) | set(錯)}
    明細.update({f"類·階{c[0]}{('·帳' if c[1] else '')}": {'對': 類對[c], '錯': 類錯[c]} for c in set(類對) | set(類錯)})
    return (信任, 升, 明細)

def 推薦(題, 模式='經驗', 特=None):
    d = 取題.取(題)
    卡 = d['卡']
    靜音, 升, 鄰 = (set(), {}, None)
    if 模式 == '冷':
        h, 訊 = LA.分階(卡, 只看所求=False)
    else:
        if 模式 == '經驗' and 特:
            信任, 升, _ = 校準表(特)
            卡上 = {w for l in 卡 for w in re.findall('\\b([a-z_]+)\\(', l.split(' "')[0]) if w in LA.卡詞階}
            帳 = 帳詞(卡)
            靜音 = {w for w in 卡上 if 信任(w, w in 帳) < 0.5} - 帳
            if 靜音保底 == '依賴':
                依 = {x for l in LA.依賴行(卡) for x in re.findall('\\b([a-z_]+)\\(', l.split(' "')[0])}
                靜音 -= {x for x in 依 if LA.卡詞階.get(x) == 4}
            elif 靜音保底 == '帳本':
                靜音 -= set().union(*(e.get('帳', set()) for e in 特))
        h, 訊 = LA.分階(卡, 只看所求=True, 靜音詞=靜音, 結構=模式 in ('結構', '經驗'))
    詞 = 謂詞們(卡)
    依據 = next((r for a, r, _ in 訊 if a == h), '')
    if 模式 == '經驗' and 特:
        h升 = max((升[w] for w in 詞 if w in 升), default=None)
        if h升 is not None and h升 > h:
            依據 = f"經驗升階（{'、'.join(sorted((w for w in 詞 if 升.get(w) == h升)))} 過去都被低估）"
            h = h升
        分 = sorted(((len(詞 & e['詞']) / max(1, len(詞 | e['詞'])), e) for e in 特), key=lambda x: -x[0])
        if 分 and 分[0][0] >= 0.3:
            鄰 = 分[0][1]
    w = 取w(訊, h)
    吐 = 取吐(卡)
    螺 = 卡詞們(卡)
    加分, 標 = 觸發(題, 卡) if 問句讀 else ({}, set())
    if 問句讀 and '算式所求' in 標 and str(w).startswith('式') and {'問合計', '問群'} & 標:
        w = '式加'
    if 池法 == '舊':
        候 = D.候選(h, w, 吐, 螺)
        混 = [x['名'] for x in D.載入()['宣告'] if x['名'] not in 候 and h in (x.get('混階') or []) and (w in {D._詞(y) for y in x.get('吃') or []}) and (x.get('吐') == 吐) and (not {D._詞(y) for y in x.get('禁', [])} & 螺)]
        候 = 候 + 混
    else:
        候 = [n for _, n in 候選池(h, w, 吐, 螺, 題字(題), 排除={題} | set(排除源), 加分=加分)]
    if 鄰 and abs(鄰['實際階'] - h) <= (0 if 池法 == '舊' else 鄰距) and (not (問句讀 and 加分)):
        n = 宣名(鄰['實際塊']) if 池法 != '舊' else 鄰['實際塊']
        候 = [n] + [c for c in 候 if c != n]
    候 = 候[:3]
    宣 = {x['名']: x for x in D.載入()['宣告']}
    if len(候) == 1:
        句 = f"(答 {宣.get(候[0], {}).get('前綴', '?')} {候[0]} 階{h} 依據 (訊號 {依據}) (吃 {w}) (吐 {吐}))"
    elif 候:
        句 = f"(疑 階{h}·{w} 候選 {' '.join(候)})"
    else:
        句 = f'(缺 積木 階{h} 吃 {w} 吐 {吐})'
    return dict(題=題, 題目=d['題目'][:120], 模式=模式, h=h, w=w, 吐=吐, 依據=依據, 靜音=sorted(靜音 & 詞), 鄰=(鄰 or {}).get('題號'), 候選=候, 回話=句, 觸發=加分, 問句標籤=sorted(標))

def 判(r, 實, 實階):
    if 宣名(實) in {宣名(c) for c in r['候選']}:
        return '同'
    return '近' if r['h'] == 實階 else '錯'

def 裁判階(題):
    import 前瞻考 as Q
    return Q.實際階(題)

def cmd_留一(a):
    全 = 讀經驗()
    額外 = []
    if '--加回測' in a:
        額外 = [{'題號': k, '實際階': v[1], '實際塊': v[0]} for k, v in 回測.items()]
    if '--驗保底' in a:
        全 = 全 + [{'題號': k, '實際階': 回測[k][1], '實際塊': 回測[k][0]} for k in 保底洞]
    特全 = 經驗特徵(全 + 額外)
    rows, 計, 計登 = ([], {m: collections.Counter() for m in ('冷', '只看所求', '結構', '經驗')}, {})
    計登 = {m: collections.Counter() for m in 計}
    for e in 全:
        特 = [x for x in 特全 if x['題號'] != e['題號']]
        裁 = 裁判階(e['題號'])
        row = {'題': e['題號'], '實際塊': e['實際塊'], '實際階（登記）': e['實際階'], '實際階（裁判）': 裁}
        for m in 計:
            r = 推薦(e['題號'], m, 特)
            j, j登 = (判(r, e['實際塊'], 裁), 判(r, e['實際塊'], e['實際階']))
            計[m][j] += 1
            計登[m][j登] += 1
            row[m] = {'判': j, '判（登記階）': j登, 'h': r['h'], '候選': r['候選'], '依據': r['依據'], '靜音': r['靜音'], '鄰': r['鄰'], '回話': r['回話']}
        rows.append(row)
        print(e['題號'], f"實 {e['實際塊']}／裁{裁}／登{e['實際階']}", '｜'.join((f"{m} {row[m]['判']} h{row[m]['h']} {row[m]['候選']}" for m in 計)))
    摘 = {m: {k: c.get(k, 0) for k in ('同', '近', '錯')} for m, c in 計.items()}
    摘登 = {m: {k: c.get(k, 0) for k in ('同', '近', '錯')} for m, c in 計登.items()}
    print('留一（' + ('前測＋回測' if 額外 else '只用前測') + f'經驗，{len(全)} 洞；池法 {池法}、靜音保底 {靜音保底}）')
    print('  裁判（照卡分階，主）：', 摘)
    print('  登記階（舊判法，參考）：', 摘登)
    out = {'說明': '每洞只用其他洞的經驗推；判 同＝實際積木在前 3 候選、近＝階對、錯＝階不對。L 第十二任：摘要＝前瞻考裁判（照卡分階），摘要（登記階）＝舊判法', '經驗': '前測＋回測' if 額外 else '前測', '池法': 池法, '靜音保底': 靜音保底, '摘要': 摘, '摘要（登記階）': 摘登, '校準表（全部經驗）': 校準表(特全)[2], '逐洞': rows}
    p = 結果檔.with_name(結果檔.stem + ('_加回測' if 額外 else '') + ('_驗保底' if '--驗保底' in a else '') + '.json')
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    return out
回測 = {**{f'train-{k}': ('其餘', 3, c) for k, c in [(1803, '25b8fa7b'), (2858, '25b8fa7b'), (1343, '48bd598e'), (1358, '48bd598e'), (2270, '9ed4d2ee'), (3183, '9ed4d2ee'), (2584, '9ed4d2ee'), (2299, 'c5bc8267'), (612, 'c5bc8267'), (1814, 'c5bc8267'), (3026, '4ab36478'), (55, '4ab36478'), (3153, '4ab36478'), (1987, 'b6c12fe5'), (1371, 'b6c12fe5'), (2142, 'b6c12fe5'), (1376, 'b6c12fe5'), (1350, 'f742c30f'), (1356, 'f742c30f'), (1240, '906c0994'), (2141, '906c0994'), (477, 'cba8d1b7'), (2991, 'cba8d1b7'), (1655, 'fbdad69f'), (1192, 'fbdad69f')]}, **{f'train-{k}': ('收入扣項', 3, c) for k, c in [(2102, 'e0b53e7f'), (332, 'cfa4b9b2'), (801, 'cfa4b9b2')]}, **{f'train-{k}': ('利潤', 4, c) for k, c in [(3307, '6c70c1b2'), (2701, '9cf45dac'), (2576, '9cf45dac'), (3479, '9cf45dac'), (15, 'c3982a96'), (1076, 'c3982a96'), (2251, 'c3982a96'), (2392, 'c3982a96')]}, 'train-1346': ('比例倒推', 5, 'c94a1b80'), 'train-1249': ('進度其餘', 3, 'c1141998'), 'train-1210': ('比例鏈', 3, '6c35f676'), 'train-1234': ('比例鏈', 3, '059f1509'), 'train-89': ('分段計價', 3, '059f1509'), 'train-1230': ('量綱鏈', 3, 'ccf1c3f8'), 'train-1111': ('量綱鏈', 3, '21810a27'), 'train-904': ('量綱鏈', 3, '729a5dd4'), 'train-293': ('量綱鏈', 3, 'a52dc5e5'), 'train-443': ('量綱鏈', 3, 'a52dc5e5'), 'train-1810': ('量綱鏈', 3, 'c989d35b'), 'train-745': ('量綱鏈', 3, 'c989d35b'), 'train-900': ('量綱鏈', 3, 'c989d35b'), 'train-5548': ('量綱鏈', 3, '9f13303c'), 'train-86': ('量綱鏈', 3, '9f13303c'), 'train-910': ('量綱鏈', 3, 'eaf7e906'), 'train-2148': ('量綱鏈', 3, 'eba8a72f'), 'train-1542': ('量綱鏈', 3, 'eba8a72f'), 'train-1979': ('量綱鏈', 3, '82284551'), 'train-3457': ('量綱鏈', 3, '82284551'), 'train-5657': ('量綱鏈', 3, '3d210b12'), 'train-948': ('量綱鏈', 3, '61cc190c'), 'train-2140': ('量綱鏈', 3, 'cc9a240f'), 'train-1682': ('量綱鏈', 3, '9f228666'), 'train-446': ('守恆帳本', 4, '1f205a7c'), 'train-1090': ('守恆帳本', 4, '886c797c'), 'train-1209': ('守恆帳本', 4, '144ca81b'), 'train-1245': ('守恆帳本', 4, '144ca81b'), 'train-3346': ('守恆帳本', 4, 'ef42887b'), 'train-799': ('家族合計', 2, 'cdd1aae2'), 'train-1042': ('差額', 2, 'b4a1c9f2'), 'train-1389': ('差額', 2, 'b4a1c9f2'), 'train-1503': ('名稱對齊', 0, 'e642e76b'), 'train-1954': ('名稱對齊', 0, 'e642e76b'), 'train-76': ('名稱對齊', 0, 'e642e76b')}
保底洞 = ['train-446', 'train-1209', 'train-1245']

def cmd_回測(a):
    C = collections.Counter()
    for 題, (實, 實階, _) in 回測.items():
        try:
            r = 推薦(題, '只看所求')
        except Exception as e:
            print(題, '取不到', type(e).__name__)
            continue
        C[判(r, 實, 實階)] += 1
    print('回測（後見之明，只看所求、不用經驗）', dict(C))

def cmd_推(a):
    import os
    特 = 經驗特徵(讀經驗(排除=set(a)))
    版 = (os.environ.get('鎖版跑') or '')[:8] or '沒鎖版（工作區）'
    for 題 in a:
        r = 推薦(題, '經驗', 特)
        r['commit'] = 版
        print(json.dumps(r, ensure_ascii=False))

def _排名(題, 實, 特):
    global 池法
    r = 推薦(題, '經驗', 特)
    卡 = 取題.取(題)['卡']
    if 池法 == '舊':
        return (r, 0)
    全 = [n for _, n in 候選池(r['h'], r['w'], r['吐'], 卡詞們(卡), 題字(題), 排除={題} | 排除源, 加分=r.get('觸發'))]
    實 = 宣名(實)
    return (r, 全.index(實) + 1 if 實 in 全 else 0)

def cmd_前瞻診(a):
    import 前瞻考 as Q
    列 = {}
    for r in Q.讀():
        if r.get('實際塊') and r['題號'] not in 列:
            列[r['題號']] = r
    特 = 經驗特徵(讀經驗(排除=set(列)))
    C = collections.Counter()
    for 題, x in 列.items():
        實 = 宣名(x['實際塊'])
        r, 名次 = _排名(題, 實, 特)
        j = 判(r, 實, Q.實際階(題))
        C[j] += 1
        print(題, '實', 實, '裁判階', Q.實際階(題), '| 推 h', r['h'], r['w'], '靜', r['靜音'], '候', r['候選'], '→ 名次', 名次, j)
    print(f'前瞻診（池法 {池法}、靜音保底 {靜音保底}；後見之明，只當診斷）：', dict(C))

def cmd_封存(a):
    import datetime
    import subprocess
    團隊系統 = '__internal__/團隊系統'
    if 團隊系統 not in sys.path:
        sys.path.insert(0, 團隊系統)
    import 鎖版跑
    鎖版跑.自動鎖(__file__)
    import 前瞻考 as Q
    記錄者 = '?'
    if '--記錄者' in a:
        i = a.index('--記錄者')
        記錄者 = a[i + 1]
        a = a[:i] + a[i + 2:]
    版 = subprocess.run(['git', '-C', str(這裡), 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
    import os
    鎖 = os.environ.get('鎖版跑')
    if 鎖:
        版 = 鎖[:8]
    髒 = 0 if 鎖 else subprocess.run(['git', '-C', str(這裡), 'diff', '--quiet', 'HEAD', '--', str(Path(__file__).resolve())]).returncode
    if 髒:
        raise SystemExit('小助手推薦.py 有沒提交的改動：先提交再封存（commit 欄要能重現推薦）')
    特 = 經驗特徵(讀經驗(排除=set(a)))
    行 = []
    for 題 in a:
        r = 推薦(題, '經驗', 特)
        卡 = 取題.取(題)['卡']
        池 = 候選池(r['h'], r['w'], r['吐'], 卡詞們(卡), 題字(題), 排除={題}, 加分=r.get('觸發')) if 池法 != '舊' else []
        行.append({'題號': 題, '推薦': r['回話'], 'h': r['h'], 'w': r['w'], '依據': r['依據'], '靜音': r['靜音'], '鄰': r['鄰'], '候選前10': [[n, s] for s, n in 池[:10]], '池法': 池法, '靜音保底': 靜音保底, '問句讀': 問句讀, '觸發': r.get('觸發'), '問句標籤': r.get('問句標籤'), '狀態': '未救（前瞻；' + ('問句讀' if 問句讀 else 'L 第十二任 新池') + '）', '推於': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'commit': 版, '記錄者': 記錄者, '實際塊': None, '實際階': None, '判': None})
        print(題, r['回話'])
    with open(Q.考檔, 'a', encoding='utf-8') as f:
        f.write(''.join((json.dumps(x, ensure_ascii=False) + '\n' for x in 行)))
    print(f'已附加 {len(行)} 列到 {Q.考檔}（commit {版}）→ 立刻提交封存')

def cmd_回測救洞(a):
    global 池限, 只本洞剔, 排除源
    import 前瞻考 as Q
    嚴 = '--嚴' in a
    列 = {}
    for r in Q.讀():
        if r.get('實際塊') and r['題號'] not in 列:
            列[r['題號']] = r
    輪24 = {k for k, r in 列.items() if r.get('記錄者') in ('L線長第十三任', 'L線長第十四任')}
    經全 = 讀經驗()
    特全 = 經驗特徵(經全)
    只本洞剔 = True
    C, C24, 逐 = (collections.Counter(), collections.Counter(), [])
    for 題, x in 列.items():
        實 = 宣名(x['實際塊'])
        特 = [e for e in 特全 if e['題號'] != 題]
        排除源 = {題}
        池限 = None
        if 嚴:
            推時 = Q.推時宣告(x.get('commit'))
            池限 = {d['名'] for d in 推時} if 推時 else None
        r, 名次 = _排名(題, 實, 特)
        中 = 實 in {宣名(c) for c in r['候選']}
        宣們 = D.載入()['宣告']
        源們 = {h0 for h0 in D.來源洞們(實, 宣們) if str(h0).startswith('train-')}
        可猜 = 實 in {d['名'] for d in 宣們} and (not (源們 and 源們 <= {題})) and (池限 is None or 實 in 池限)
        for c in (C, C24) if 題 in 輪24 else (C,):
            c['同' if 中 else '否'] += 1
            c['可猜' if 可猜 else '不可猜'] += 1
            if 可猜:
                c['可猜中同' if 中 else '可猜沒中'] += 1
        逐.append({'題': 題, '實際塊': 實, '候選': r['候選'], '名次': 名次, '同': 中, '可猜': 可猜, '觸發': r.get('觸發'), '問句標籤': r.get('問句標籤')})
        print(題, '實', 實, '| 候', r['候選'], '名次', 名次, '同' if 中 else '', '' if 可猜 else '（不可猜：池裡沒有／只為它做）', r.get('觸發') or '')
    池限, 只本洞剔, 排除源 = (None, False, set())
    摘 = {'全部救洞': dict(C, 洞數=len(列)), '第十三＋十四輪': dict(C24, 洞數=len(輪24))}
    print(f"救洞回測（{('嚴：推時池' if 嚴 else '寬：現池')}；問句讀 {問句讀}）：", 摘)
    p = 這裡 / '小助手推薦_救洞回測.json'
    舊 = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
    舊[f"{('嚴' if 嚴 else '寬')}·{('問句讀' if 問句讀 else '舊法')}{('' if 問字併 or not 問句讀 else '·不問字')}"] = {'摘要': 摘, '逐洞': 逐}
    舊['說明'] = 'L 第十五任：已救前瞻洞回測。只用救之前就有的資訊（卡＋題目問句）；本洞不當來源、不當經驗；來源只有本洞的宣告剔出池。嚴＝池限推薦當下 commit 的宣告。同＝實際塊在前 3；可猜＝實際塊在池裡且不是只為本洞做的。注意：944／1048／1688／2395／1534 是觸發規則的來源（樣本內），其餘洞是樣本外。'
    p.write_text(json.dumps(舊, ensure_ascii=False, indent=1), encoding='utf-8')
骨架樣本外 = ['train-1228', 'train-2394', 'train-2993', 'train-922', 'train-2735', 'train-82', 'train-1043', 'train-1218', 'train-1498', 'train-1963', 'train-1225', 'train-1392', 'train-325', 'train-1848', 'train-2709', 'train-29']

def _家族(名):
    return re.split('[·（(]', str(名))[0].strip()

def cmd_骨架考(a):
    global 池限, 只本洞剔, 排除源
    import 前瞻考 as Q
    宣們 = D.載入()['宣告']
    甲 = {}
    for r in Q.讀():
        if r.get('實際塊') and r['題號'] not in 甲:
            甲[r['題號']] = {_家族(宣名(r['實際塊']))}
    乙 = {h: {_家族(d['名']) for d in 宣們 if h in D.來源洞們(d['名'], 宣們)} for h in 骨架樣本外}
    經全 = 讀經驗()
    特全 = 經驗特徵(經全)
    只本洞剔 = True
    for 組名, 組 in (('甲 樣本內（前瞻考已救洞）', 甲), ('乙 樣本外（新抽）', 乙)):
        C = collections.Counter()
        for 題, 真 in 組.items():
            排除源 = {題}
            try:
                r = 推薦(題, '經驗', [e for e in 特全 if e['題號'] != 題])
            except Exception as e:
                C['取不到'] += 1
                continue
            家 = [_家族(宣名(c)) for c in r['候選']]
            一, 三 = (bool(家[:1] and 家[0] in 真), bool(set(家) & 真))
            C['洞'] += 1
            C['第一同'] += 一
            C['前3同'] += 三
            if '-v' in a:
                print(' ', 題, '真', sorted(真), '候', r['候選'], '觸發', r.get('觸發') or '', '同' if 三 else '')
        print(f'{組名}（骨架讀 {骨架讀}，關 {sorted(骨架關)}）：', dict(C))
    排除源, 只本洞剔 = (set(), False)

def cmd_源留一(a):
    import 前瞻考 as Q
    S = 源索引()
    屬 = collections.defaultdict(set)
    for 名, v in S['塊'].items():
        for h, _ in v:
            屬[h].add(名)
    全經 = 讀經驗()
    特全 = 經驗特徵(全經)
    C, 逐 = (collections.Counter(), [])
    for 題 in sorted(屬):
        特 = [x for x in 特全 if x['題號'] != 題]
        try:
            r = 推薦(題, '經驗', 特)
            裁 = Q.實際階(題)
        except Exception as e:
            C['取不到'] += 1
            continue
        j = '同' if {宣名(c) for c in r['候選']} & 屬[題] else '近' if r['h'] == 裁 else '錯'
        C[j] += 1
        逐.append((題, sorted(屬[題]), r['候選'], j))
    if '-v' in a:
        for x in 逐:
            print(*x)
    print(f'源留一（{len(屬)} 洞；池法 {池法}、靜音保底 {靜音保底}）：', dict(C))
if __name__ == '__main__':
    sys.path.insert(0, '__internal__/團隊系統')
    import 鎖版跑 as _鎖版跑
    _鎖版跑.自動鎖(__file__)
    a = sys.argv[1:]
    for x in list(a):
        if x == '--舊池':
            池法 = '舊'
            a.remove(x)
        elif x.startswith('--禁罰='):
            v = x.split('=', 1)[1]
            禁罰 = None if v == '硬' else float(v)
            a.remove(x)
        elif x.startswith('--鄰距='):
            鄰距 = int(x.split('=', 1)[1])
            a.remove(x)
        elif x.startswith('--源權='):
            源權 = float(x.split('=', 1)[1])
            a.remove(x)
        elif x.startswith('--靜音='):
            靜音保底 = x.split('=', 1)[1]
            a.remove(x)
        elif x == '--不同義':
            同義歸一 = False
            a.remove(x)
        elif x == '--不源加前瞻':
            源加前瞻 = False
            a.remove(x)
        elif x == '--不問句':
            問句讀 = False
            a.remove(x)
        elif x == '--不問字':
            問字併 = False
            a.remove(x)
        elif x == '--不骨架':
            骨架讀 = False
            a.remove(x)
        elif x.startswith('--不骨架='):
            骨架關 = set(x.split('=', 1)[1].split(','))
            a.remove(x)
    {'骨架考': cmd_骨架考, '留一': cmd_留一, '回測': cmd_回測, '推': cmd_推, '前瞻診': cmd_前瞻診, '源留一': cmd_源留一, '封存': cmd_封存, '回測救洞': cmd_回測救洞}.get(a[0] if a else '', lambda _: print(__doc__))(a[1:])
