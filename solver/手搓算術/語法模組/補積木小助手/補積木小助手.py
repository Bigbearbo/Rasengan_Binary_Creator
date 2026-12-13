# -*- coding: utf-8 -*-
import argparse
import collections
import json
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
INFO = MOD / '資訊句'
預設來源 = MOD / '吸收讀題' / '資料_1577.json'
_TOK = re.compile('\\s*(?:(\\()|(\\))|(\\[)|(\\])|(,)|("(?:[^"\\\\]|\\\\.)*")|([^\\s(),\\[\\]"]+))')

def 剖析(s):
    toks, i = ([], 0)
    while i < len(s):
        m = _TOK.match(s, i)
        if not m or m.end() == i:
            break
        i = m.end()
        for k, g in enumerate(m.groups()):
            if g is not None:
                toks.append((g if k < 5 else 'str' if k == 5 else 'atom', g))
                break
    pos = [0]

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else (None, None)

    def take():
        t = peek()
        pos[0] += 1
        return t

    def node():
        k, v = take()
        if k == '[':
            items = []
            while peek()[0] not in (']', None):
                items.append(node())
                if peek()[0] == ',':
                    take()
            take()
            return ('list', items)
        if k in ('atom', 'str'):
            if peek()[0] == '(':
                take()
                args = []
                while peek()[0] not in (')', None):
                    args.append(node())
                    if peek()[0] == ',':
                        take()
                take()
                return (v, args)
            return ('atom', v)
        return ('atom', v or '')
    return node()

def 主式(line):
    m = re.match('^(.*?\\))\\s*(?:\\.\\s*)?(?:"|$)', line)
    return (m.group(1) if m else line).rstrip('. ')
葉型 = {'have': '量', 'rate': '率', 'price': '價', 'duration': '時段', 'quantity': '數', 'ref': '量', 'cost': '成本', 'age': '歲', 'goal': '目標', 'count': '個數', 'output': '產出', 'partof': '合計', 'differ': '差', 'revenue': '營收', 'profit': '利潤', 'shortfall': '還差', 'worth': '價值', 'split': '均分', 'each': '每份', 'share': '比例份', 'times': '倍', 'subset': '子集', 'lost': '遺失', 'chance': '機率', 'area': '面積'}
算 = {'add', 'sub', 'mul', 'div', 'neg', 'convert'}
_NUM = re.compile('^-?\\d+(?:\\.\\d+)?(?:/\\d+)?%?$')

def 骨架(n):
    h, a = n
    if h == 'atom':
        return 'N' if _NUM.match(a[1:] if a.startswith('-') else a) or _NUM.match(a) else '詞'
    if h == 'list':
        return '[' + ','.join((骨架(x) for x in a)) + ']'
    if h in 算:
        if h == 'convert':
            return '換算(' + 骨架(a[0]) + ')' if a else '換算()'
        parts = [骨架(x) for x in a]
        if h in ('add', 'mul'):
            parts.sort()
            if h == 'add' and len(parts) > 2 and (len(set(parts)) == 1):
                parts = [parts[0], '…']
        return f'{h}(' + ','.join(parts) + ')'
    return 葉型.get(h, h)
既有 = {'價值': ('角色＋背包', 'worth(P, X)／buy 事件＋cost'), '率累計': ('事件觸發（每…）', 'rate 句＋問 have／output'), '率鏈': ('事件觸發（每…）', '多條 rate 串接（程式腦速率鏈）'), '合計': ('團體', 'partof(?, [A, B…], X)'), '剩餘': ('時間軸', 'change 事件＋ask(have(P, X, ?, now))'), '每份': ('團體', 'split(總, 份數, X, 群, 每人)'), '倍': ('角色關係／比較', 'times(A, B, X, k)'), '差': ('角色關係／比較', 'differ(A, B, X, d)'), '換算': ('知識庫', 'convert(值, 原單位, 目標單位)')}
_基本葉 = {'量', '數', '時段', '合計', 'N', '目標', '個數', '產出', '成本', '營收', '歲', '還差', '面積', '子集', '遺失', '比例份', '每份', '倍', '差', '價值', '率累計', '剩餘', '均分'}
_像量 = {'換算', '量', '數', '時段', '合計', '目標', '個數', '產出', '成本', '營收', '歲', '還差', '面積', '子集', '遺失', '比例份', '價值', '率累計', '剩餘', '每份', '均分', '倍', '差'}

def 化簡(n, 缺):
    h, a = n
    if h == 'atom':
        return 'N' if _NUM.match(a) else '詞'
    if h == 'list':
        return '清單'
    if h not in 算:
        return 葉型.get(h, h)
    if h == 'convert':
        return '換算'
    kids = [化簡(x, 缺) for x in a]
    if h == 'neg':
        return kids[0] if kids else 'N'
    if h == 'add':
        if all((k in _像量 or k == 'N' for k in kids)):
            return '合計'
        if all((k in ('價', 'N') for k in kids)):
            return '價'
        if all((k in ('率', 'N') for k in kids)):
            缺.append('合併速率（率＋率）')
            return '率'
    if h == 'sub' and len(kids) == 2 and all((k in _像量 or k == 'N' for k in kids)):
        return '剩餘' if kids[1] != 'N' or kids[0] != 'N' else 'N'
    if h == 'mul' and len(kids) >= 2:
        s = sorted(kids)
        if '價' in s and all((k in _像量 or k in ('N', '價') for k in s)) and (s.count('價') == 1):
            return '價值'
        if '率' in s and all((k in _像量 or k in ('N', '率', '價') for k in s)):
            return '率鏈' if s.count('率') > 1 else '率累計'
        if s.count('N') == len(s) - 1:
            return '倍'
        if all((k in _像量 for k in s)):
            缺.append('乘積（長×寬／組數×每組）')
            return '量'
    if h == 'div' and len(kids) == 2:
        x, y = kids
        if x in _像量 and y in ('N', '個數', '量', '數', '合計'):
            return '每份'
        if x in _像量 and y in ('率', '率累計', '率鏈'):
            sig = '反向速率（量÷率＝要幾份／幾小時）'
            缺.append(sig)
            return '量'
        if x == 'N' and y == 'N':
            return 'N'
    sig = f'{h}(' + ','.join(sorted(kids) if h in ('add', 'mul') else kids) + ')'
    缺.append(sig)
    return '量'

def 葉子(n, out):
    h, a = n
    if h in 算 or h == 'list':
        for x in a:
            葉子(x, out)
    elif h != 'atom':
        out.append(n)
    return out

def 原文(n):
    h, a = n
    if h == 'atom':
        return a
    if h == 'list':
        return '[' + ', '.join((原文(x) for x in a)) + ']'
    return f'{h}(' + ', '.join((原文(x) for x in a)) + ')'

def _m(p):
    return lambda s: re.fullmatch(p, s) is not None
分層表 = [(_m('mul\\(價,量\\)|mul\\(量,價\\)'), '句型', '角色＋背包', 'worth 價值', '數量×單價＝價值；程式腦已有「價值（主體，物）」', 'ask(worth(P, X))'), (_m('mul\\(數,價\\)|mul\\(價,數\\)|mul\\(N,價\\)|mul\\(價,N\\)'), '句型', '事件', 'cost 成本', '買 N 個×單價＝花費；寫成 buy／cost 事件', 'buy(P, X, N, 單價) → ask(cost(P, X, ?))'), (_m('add\\((量|合計),…\\)|add\\((量|合計),(量|合計)\\)'), '句型', '團體', 'partof 部分整體', '幾個人／幾樣東西相加＝合計；程式腦已有「部分整體」', 'ask(partof(?, [A, B, …], X))'), (_m('mul\\(率,時段\\)|mul\\(時段,率\\)'), '句型', '事件觸發', 'output 產出', '速率×時間＝產出；程式腦已有「產出（主體，單位）」', 'ask(output(P, X))'), (_m('sub\\(量,量\\)'), '句型', '時間軸', 'have 某時點', '原有−後來＝兩時點差；或先寫 change 事件，問現在的 have', 'change(P, X, -N) → ask(have(P, X, ?, now))'), (_m('div\\(量,量\\)|div\\(量,N\\)|div\\(合計,N\\)|div\\(合計,量\\)'), '句型', '團體', 'split 均分', '總量÷份數＝每份；團體元件（發給團體＝每人份）', 'ask(split(總, 份數, X, 群, 每人))'), (_m('換算\\(.*\\)|mul\\(N,量\\)|mul\\(量,N\\)|div\\(量,N\\)'), '知識庫', '—', 'convert 換算', '只乘除常數：多半是單位換算（×60、÷12）或倍數，檢查是否換算', 'convert(值, 原單位, 目標單位)')]

def 判層(sk):
    for f, 層, 元件, 積木, 說明, 介面 in 分層表:
        if f(sk):
            return (層, 元件, 積木, 說明, 介面)
    元件 = 猜元件(sk)
    return ('因果模擬能力', 元件, '（新積木）', 新積木說明(sk), '待設計')

def 猜元件(sk):
    if '時段' in sk and '率' in sk:
        return '一維線／事件觸發'
    if '率' in sk:
        return '事件觸發（每…）'
    if '價' in sk or '成本' in sk:
        return '事件（買賣）'
    if 'div' in sk:
        return '團體'
    if 'sub' in sk:
        return '時間軸（前後差）'
    if 'add' in sk:
        return '團體（合計）'
    return '角色＋背包'

def 新積木說明(sk):
    d = sk.count('(')
    return f'{d} 層組合；沒有單一具名積木能表達，候選新積木或由兩塊既有積木串起'
自診資料夾 = MOD / '讀題整合研究' / 'A方向' / '自診缺口'

def 收自診(res, 跑=False):
    if 跑:
        import subprocess
        subprocess.run([sys.executable, '-B', '-X', 'utf8', str(自診資料夾 / '自診.py')], check=True)
    p = 自診資料夾 / '待審.jsonl'
    if not p.exists():
        res['自診'] = '沒有 待審.jsonl（先跑 --自診）'
        return res
    審 = [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
    舊 = {c['骨架']: c for c in res['卡']}
    併, 新 = (0, 0)
    for c in 審:
        if c['骨架'] in 舊:
            o = 舊[c['骨架']]
            for k in ('推薦位置', '讀法候選', '標答驗算', '回推', '自報缺口', '狀態', '理由'):
                o[k] = c.get(k)
            o['來源'] = '小助手＋自診'
            o['自診題數'] = c['題數']
            併 += 1
        else:
            res['卡'].append(c)
            新 += 1
    res['自診'] = {'待審卡': len(審), '併進既有骨架': 併, '新卡': 新}
    return res

def 載入(path):
    d = json.load(open(path, encoding='utf-8'))
    題 = d.get('題', d)
    return 題 if isinstance(題, dict) else {r['id']: r for r in 題}

def 跑(來源, 前):
    題 = 載入(來源)
    組 = collections.defaultdict(list)
    無算 = 0
    for pid, r in 題.items():
        for ln in r.get('lines', []):
            e = 主式(ln)
            if not e.startswith('ask('):
                continue
            t = 剖析(e)
            if not t[1]:
                continue
            body = t[1][0]
            if body[0] not in 算:
                無算 += 1
                continue
            sk = 骨架(body)
            組[sk].append({'題': pid, 'ask': 原文(body), '問句': next((s for s in r.get('句', []) if '?' in s), r['句'][-1] if r.get('句') else ''), '值': r.get('值')})
    缺計 = collections.defaultdict(list)
    用計 = collections.Counter()
    全既有 = 0
    for sk, ex in 組.items():
        for e in ex:
            t = 剖析(e['ask'])
            缺 = []
            化簡(t, 缺)
            用 = set()
            _收用(t, 用)
            for b in 用:
                用計[b] += 1
            if not 缺:
                全既有 += 1
            for s in set(缺):
                缺計[s].append(e)
    積木卡 = []
    for s, ex in sorted(缺計.items(), key=lambda kv: -len(kv[1])):
        積木卡.append({'缺的組合': s, '題數': len({e['題'] for e in ex}), '世界元件': 猜元件(s.replace('需時', '時段率')), '例': ex[:3], '反例候選': 反例候選(s, ex)})
    卡 = []
    for sk, ex in sorted(組.items(), key=lambda kv: -len(kv[1])):
        層, 元件, 積木, 說明, 介面 = 判層(sk)
        卡.append({'骨架': sk, '題數': len({e['題'] for e in ex}), '層': 層, '世界元件': 元件, '積木': 積木, '說明': 說明, '建議介面': 介面, '例': ex[:3], '反例候選': 反例候選(sk, ex)})
    return {'來源': str(來源), '題數': len(題), 'ask無算法': 無算, '骨架種數': len(組), '卡': 卡[:前] if 前 else 卡, '全部卡數': len(卡), 'ask有算法題數': sum((len(v) for v in 組.values())), '全由既有積木組成': 全既有, '既有積木使用': dict(用計.most_common()), '缺積木卡': 積木卡, '分層統計': dict(collections.Counter((c['層'] for c in 卡))), '分層題數': {k: sum((c['題數'] for c in 卡 if c['層'] == k)) for k in ('句型', '知識庫', '因果模擬能力')}}

def _收用(n, 用):
    h, a = n
    if h in 算 and h != 'neg':
        b = 化簡(n, [])
        if b in 既有:
            用.add(b)
    if h in 算 or h == 'list':
        for x in a:
            _收用(x, 用)

def 反例候選(sk, ex):
    kw = collections.Counter()
    by = {}
    for e in ex:
        m = re.search('\\b(how many more|how much more|how many|how much|how long|how far|what percent|what is|total|left|remain\\w*|each|per|altogether|in all)\\b', e['問句'].lower())
        k = m.group(1) if m else '（其他）'
        kw[k] += 1
        by.setdefault(k, e)
    main = kw.most_common(1)[0][0] if kw else None
    return [{'問句關鍵': k, '題數': n, '例': by[k]['題'], '問句': by[k]['問句'][:120]} for k, n in kw.most_common() if k != main][:2]

def 寫出(res, out_dir):
    json.dump(res, open(out_dir / '建議卡.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    L = [f"# 補積木建議卡（補積木小助手.py；來源 {Path(res['來源']).name}，{res['題數']} 題）", '', f"ask 裡寫了算法的骨架 {res['骨架種數']} 種（ask 沒算法的 {res['ask無算法']} 題不列）。分層題數：" + '、'.join((f'{k} {v}' for k, v in res['分層題數'].items())), '', '| # | 骨架 | 題數 | 層 | 世界元件 | 積木 | 建議介面 |', '|---|---|---:|---|---|---|---|']
    for i, c in enumerate(res['卡'], 1):
        L.append(f"| {i} | `{c['骨架']}` | {c['題數']} | {c['層']} | {c['世界元件']} | {c['積木']} | `{c['建議介面']}` |")
    L.append('')
    for i, c in enumerate(res['卡'][:20], 1):
        L += [f"## {i}. `{c['骨架']}`（{c['題數']} 題，{c['層']}）", '', f"- {c['說明']}"]
        for e in c['例']:
            L.append(f"- 例 {e['題']}：{str(e.get('問句') or e.get('自報') or '')[:140]}  →  `{str(e.get('ask') or '—')[:160]}`（值 {e.get('值')}）")
        if c.get('自報缺口'):
            L.append(f"- 自診（{c.get('來源')}）：{c['自報缺口']}\u3000推薦位置：{c.get('推薦位置')}\u3000狀態：{c.get('狀態')}")
        for r in c['反例候選']:
            L.append(f"- 反例候選（問句「{r['問句關鍵']}」{r['題數']} 題）{r['例']}：{r['問句']}")
        L.append('')
    open(out_dir / '建議卡.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    K = res['缺積木卡']
    L2 = ['# 缺積木建議卡（補積木小助手.py v1.1，Claude）', '', f"來源 {Path(res['來源']).name}：{res['題數']} 題裡 ask 寫了算法的 {res['ask有算法題數']} 題；**{res['全由既有積木組成']} 題全部能用既有積木組出**（→ 句型層：讀題器改寫成世界事件＋問未知數即可），其餘至少缺一塊。", '', '既有積木使用次數：' + '、'.join((f'{k} {v}' for k, v in res['既有積木使用'].items())), '', '| # | 缺的組合 | 題數 | 世界元件 | 建議積木介面 |', '|---|---|---:|---|---|']
    for i, c in enumerate(K[:30], 1):
        L2.append(f"| {i} | {c['缺的組合']} | {c['題數']} | {c['世界元件']} | {介面建議.get(c['缺的組合'], '待設計')} |")
    L2.append('')
    for i, c in enumerate(K[:10], 1):
        L2 += [f"## {i}. {c['缺的組合']}（{c['題數']} 題）", '']
        for e in c['例']:
            L2.append(f"- 例 {e['題']}：{e['問句'][:140]} → DeepSeek 寫 `{e['ask'][:170]}`（值 {e['值']}）")
        for r in c['反例候選']:
            L2.append(f"- 反例候選（問句「{r['問句關鍵']}」{r['題數']} 題）{r['例']}：{r['問句']}")
        L2.append('')
    open(out_dir / '缺積木卡.md', 'w', encoding='utf-8').write('\n'.join(L2) + '\n')
介面建議 = {'反向速率（量÷率＝要幾份／幾小時）': '有 have(P, 分子, n) 與 rate(-, 分子, k, 分母) → 問 have(P, 分母, ?)＝n÷k（要幾包／幾趟／幾小時）；need to buy 類要進位。11-27 實測程式腦拒答（缺綁定）', '乘積（長×寬／組數×每組）': '二維平面 area(區, [長, 寬], 單位)；或團體：組數×每組（pergroup／rate）', '合併速率（率＋率）': '事件觸發：多主體同時做或每天不同，rate 相加', 'add(價,價值)': '價值的合計：partof 收 worth（一張桌子＋4 張椅子）', 'sub(率,率)': '淨速率：進水−漏水（事件觸發）', 'div(量,換算)': '速度＝距離÷時間（一維線），先換算時間單位'}
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--來源', default=str(預設來源))
    ap.add_argument('--前', type=int, default=0)
    ap.add_argument('--自診', action='store_true', help='先跑 讀題整合研究\\A方向\\自診缺口\\自診.py（給標答驗算、自己報缺口）')
    ap.add_argument('--收自診', action='store_true', help='把 自診缺口\\待審.jsonl 併進同一份建議卡（同欄位＋讀法候選／標答驗算／回推／自報缺口）')
    a = ap.parse_args()
    res = 跑(Path(a.來源), a.前)
    if a.自診 or a.收自診:
        res = 收自診(res, 跑=a.自診)
    寫出(res, HERE)
    print(json.dumps({k: res[k] for k in ('題數', 'ask有算法題數', '全由既有積木組成', '骨架種數', '既有積木使用')}, ensure_ascii=False))
    for c in res['缺積木卡'][:10]:
        print(c['題數'], c['缺的組合'])
