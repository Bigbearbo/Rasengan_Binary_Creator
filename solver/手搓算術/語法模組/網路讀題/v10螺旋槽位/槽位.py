# -*- coding: utf-8 -*-
import collections
import json
import random
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
資料夾 = HERE.parent / 'Kaggle' / 'v7句到卡' / 'v9資料'
P線 = HERE.parents[1] / '讀題整合研究' / 'P線' / '逐句_主線現況.jsonl'
碼表檔 = HERE / '碼表_v10讀題頁.json'
最長輸入 = 128
代號上限 = 15
輸入容量 = 7
範圍頭 = {'have', 'give', 'change'}
概念名 = {'have': '擁有', 'give': '移轉', 'change': '變化', 'ask': '所求'}
角色名 = {'have': ['主體', '物', '值', '時點'], 'give': ['給方', '收方', '物', '值'], 'change': ['主體', '物', '值', '時點'], 'ask': ['目標']}

def 切參(s):
    s = s.strip()
    m = re.match('^([A-Za-z_][\\w ]*?)\\s*\\(', s)
    if not m or not s.endswith(')'):
        return (None, s)
    名, body = (m.group(1).strip(), s[m.end():-1])
    out, d, cur = ([], 0, '')
    for ch in body:
        if ch == '(':
            d += 1
        elif ch == ')':
            d -= 1
            if d < 0:
                return (None, s)
        if ch == ',' and d == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if d != 0:
        return (None, s)
    out.append(cur.strip())
    return (名.lower(), out)

def 樹(s):
    名, a = 切參(s)
    if 名 is None:
        return s.strip().lower()
    return (名, [樹(x) for x in a])

def 寫(t):
    return t if isinstance(t, str) else f"{t[0]}({', '.join((寫(x) for x in t[1]))})"

def 在範圍(lines):
    if not lines:
        return False
    for l in lines:
        t = 樹(l)
        if isinstance(t, str):
            return False
        if t[0] == 'ask':
            if len(t[1]) != 1 or isinstance(t[1][0], str):
                return False
            t = t[1][0]
        if t[0] not in 範圍頭 or any((not isinstance(x, str) for x in t[1])):
            return False
    return True
字數 = {w: str(i) for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
字數.update(thirty='30', forty='40', fifty='50', sixty='60', seventy='70', eighty='80', ninety='90', hundred='100', thousand='1000', dozen='12')
_非人名 = set('the a an if he she it they we you i his her their its this that there what how when after before each every on in at for of and but so then mr mrs ms dr st mr. mrs. ms. dr. monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december'.split())

def 單數(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('sses', 'xes', 'ches', 'shes')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith(('ss', 'us', 'is'))) and (len(w) > 3):
        return w[:-1]
    return w

def 數值(t):
    t = t.lower().replace(',', '')
    if re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', t):
        if '.' in t and '/' not in t:
            t = t.rstrip('0').rstrip('.')
        return t
    return 字數.get(t)

def 是數(s):
    return bool(re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?%?', s))
_nlp = None

def nlp():
    global _nlp
    if _nlp is None:
        import spacy
        _nlp = spacy.load('en_core_web_sm', disable=['ner'])
    return _nlp

def 拆題(prompt):
    題 = prompt.split('Problem: ', 1)[1].split('\nSentence: ', 1)[0]
    句 = prompt.split('\nSentence: ', 1)[1].split('\nCards:')[0]
    return (題, 句)
_快取 = {}

def 輸入(prompt):
    if prompt in _快取:
        return _快取[prompt]
    題, 句 = 拆題(prompt)
    i = 題.find(句)
    if i < 0:
        text = 題 + ' ' + 句
        s0 = len(題) + 1
    else:
        text = 題
        s0 = i
    s1 = s0 + len(句)
    doc = nlp()(text)
    T = [t for t in doc if not t.is_space]
    段 = [1 if s0 <= t.idx < s1 else 0 for t in T]
    idx = [k for k, g in enumerate(段) if g] or [len(T) - 1]
    hi = min(idx[-1] + 1, idx[0] + 最長輸入)
    lo = max(0, hi - 最長輸入)
    hi = min(len(T), max(hi, lo + 最長輸入))
    T, 段 = (T[lo:hi], 段[lo:hi])
    碼, 表, 片, 見 = ([], {}, {}, {})
    超出 = collections.Counter()
    鍵們 = []
    for k, t in enumerate(T):
        w = t.text
        v = 數值(w) if (t.like_num or re.match('\\d', w)) and w.lower() not in ('a', 'an') else None
        if v is not None:
            key = ('N', k, v)
        elif t.pos_ == 'PROPN' and w.lower() not in _非人名 and w[:1].isupper() and w.isalpha():
            key = ('P', w.lower())
        elif t.pos_ == 'NOUN' and w.isalpha():
            key = ('O', 單數(w))
        else:
            key = None
        鍵們.append(key)
    允許 = set()
    for 類 in 'PON':
        本 = []
        上 = {}
        for k, key in enumerate(鍵們):
            if key and key[0] == 類:
                if 段[k]:
                    if key not in 本:
                        本.append(key)
                else:
                    上[key] = k
        if len(本) > 輸入容量:
            超出[類] += len(本) - 輸入容量
        取 = 本[:輸入容量]
        餘 = 輸入容量 - len(取)
        取 += [q for q in sorted((q for q in 上 if q not in 取), key=lambda q: -上[q])][:max(0, 餘)]
        允許.update(取)
    n見 = collections.Counter()
    for k, (t, key) in enumerate(zip(T, 鍵們)):
        c = ''
        if key and key in 允許:
            if key not in 見:
                n見[key[0]] += 1
                見[key] = f'{key[0]}{n見[key[0]]}'
                表[見[key]] = key[2] if key[0] == 'N' else key[1]
            c = 見[key]
        碼.append(c)
    out = {'toks': [t.text for t in T], 'low': [t.text.lower() for t in T], '段': 段, '起迄': [(t.idx, t.idx + len(t.text)) for t in T], 'text': text, '碼': 碼, '表': 表, '片': 片, '不夠': dict(超出)}
    _快取[prompt] = out
    return out

def 顯示輸入(inp):
    return ' '.join((c or w for c, w in zip(inp['碼'], inp['low'])))

def span字(inp, i, j, 形):
    a, b = (inp['起迄'][i][0], inp['起迄'][j][1])
    s = re.sub('\\s+', ' ', inp['text'][a:b].lower()).strip()
    if 形 == '單':
        ws = s.split(' ')
        ws[-1] = 單數(ws[-1])
        s = ' '.join(ws)
    return s

def 找span(inp, 字, 最長=6):
    n, best = (len(inp['toks']), None)
    頭 = 字.split(' ')[0][:3]
    for 形 in ('原', '單'):
        for i in range(n):
            if not inp['low'][i].startswith(頭):
                continue
            for j in range(i, min(n, i + 最長)):
                if span字(inp, i, j, 形) == 字:
                    cand = (0 if inp['段'][i] else 1, j - i, i, j, 形)
                    best = min(best, cand) if best else cand
        if best:
            break
    return None if best is None else (best[2], best[3], best[4])

def 找數(inp, 字):
    for 偏 in (1, 0):
        for i, w in enumerate(inp['low']):
            if inp['段'][i] == 偏 and 數值(w) == 字:
                return i
    return None

def 碼字(inp, c):
    return inp['表'].get(c, c)

def 找碼(inp, 字):
    for c, v in inp['表'].items():
        if c[0] in 'PO' and v == 字:
            return c
    return None

def 數碼(inp, 字):
    i = 找數(inp, 字)
    return None if i is None or not inp['碼'][i].startswith('N') else inp['碼'][i]
頭碼 = {'have': 32, 'give': 33, 'change': 34, 'ask': 35}
句號碼 = 30
原子固定 = ['-', '?', '未讀', 'start', 'end', 'now', 'before', 'after', 'already', 'later', 'each', 'total']

def 原子化(t, inp, 臂):
    if t in 原子固定:
        return (('原', t), True)
    if 臂 == 'C':
        c = 數碼(inp, t) if 是數(t) else 找碼(inp, t)
        if c:
            return (('碼', c), True)
        if not 是數(t):
            sp = 找span(inp, t)
            if sp:
                return (('指',) + sp, True)
    elif 是數(t):
        i = 找數(inp, t)
        if i is not None:
            return (('數', i), True)
    else:
        sp = 找span(inp, t)
        if sp:
            return (('指',) + sp, True)
    return (('原', t), False)

def 建碼表(列們, 最少=3):
    原 = collections.Counter()
    for r in 列們:
        inp = 輸入(r['prompt'])
        for l in 金行(r):
            for t in 原子們(樹(l)):
                a, ok = 原子化(t, inp, 'C')
                if not ok and (not (t.startswith('-') and 原子化(t[1:], inp, 'C')[1])):
                    原[t] += 1
    原表 = {w: i for i, w in enumerate(原子固定)}
    for w, c in 原.most_common():
        if c < 最少 or len(原表) >= 126:
            break
        原表.setdefault(w, len(原表))
    頭表 = {}
    for 名, 碼 in 頭碼.items():
        for n in (1,) if 名 == 'ask' else (3, 4):
            頭表[f'{名}/{n}'] = 碼
    頭表['neg/1'] = 11
    return {'頭': 頭表, '原': 原表, '句號': 句號碼, '說明': '頭＝頭詞頁（名/元數 → 7 位詞碼，元數另 3 位）；原＝原子頁 7 位；代號頁＝類 2 位＋索引 4 位＋片語旗 1 位；句號 30（控制段句號）；臂 B 指標＝7 位資料詞（輸入位置 0..127）'}

def 原子們(t):
    if isinstance(t, str):
        yield t
    else:
        for x in t[1]:
            yield from 原子們(x)

def 載碼表():
    return json.loads(碼表檔.read_text(encoding='utf-8'))

def 編(卡行們, inp, 碼表, 臂='C'):
    動, 缺 = ([], [])

    def 走(t):
        if isinstance(t, str) and re.fullmatch('-\\d+(?:\\.\\d+)?(?:/\\d+)?', t) and 原子化(t[1:], inp, 臂)[1]:
            動.append(('詞', 'neg/1'))
            t = t[1:]
        if isinstance(t, str):
            a, ok = 原子化(t, inp, 臂)
            if not ok:
                if t in 碼表['原']:
                    a = ('原', t)
                else:
                    缺.append(t)
                    a = ('原', '未讀')
            動.append(a)
            return
        k = f'{t[0]}/{len(t[1])}'
        if k not in 碼表['頭']:
            缺.append(k)
            動.append(('原', '未讀'))
            return
        動.append(('詞', k))
        for x in t[1]:
            走(x)
    for l in 卡行們:
        走(樹(l))
    動.append(('句號',))
    return (動, 缺)

def 角色(堆):
    return 堆[-1][:2] if 堆 else ('行首', 0)

def 推進(堆, a):
    if 堆:
        父, k, n = 堆.pop()
        if k + 1 < n:
            堆.append((父, k + 1, n))
    if a[0] == '詞':
        n = int(a[1].split('/')[1])
        堆.append((a[1], 0, n))
    return 堆

def 角色們(動):
    角, 堆 = ([], [])
    for a in 動:
        角.append(角色(堆))
        推進(堆, a)
    return 角

def 解(動, inp):
    行們, pos = ([], 0)

    def 讀():
        nonlocal pos
        if pos >= len(動):
            raise ValueError('截斷')
        a = 動[pos]
        pos += 1
        if a[0] == '原':
            return a[1]
        if a[0] == '碼':
            return 碼字(inp, a[1])
        if a[0] == '數':
            return 數值(inp['low'][a[1]]) or inp['low'][a[1]]
        if a[0] == '指':
            return span字(inp, a[1], a[2], a[3])
        if a[0] == '詞':
            名, n = a[1].split('/')
            if 名 == 'neg':
                return '-' + 讀()
            return f"{名}({', '.join((讀() for _ in range(int(n))))})"
        raise ValueError('句號在參數位')
    while pos < len(動) and 動[pos][0] != '句號':
        try:
            行們.append(讀())
        except ValueError:
            break
    return 行們

def 顯示(動, inp=None):
    out = []
    for a in 動:
        if a[0] == '詞':
            名, n = a[1].split('/')
            out.append('負號' if 名 == 'neg' else f'{概念名[名]}/{n}')
        elif a[0] == '原':
            out.append(a[1])
        elif a[0] == '碼':
            out.append(a[1])
        elif a[0] == '數':
            out.append(f'數@{a[1]}' + (f"[{inp['toks'][a[1]]}]" if inp else ''))
        elif a[0] == '指':
            out.append(f"指@{a[1]}-{a[2]}{('單' if a[3] == '單' else '')}" + (f'[{span字(inp, a[1], a[2], a[3])}]' if inp else ''))
        else:
            out.append('句號')
    return ' '.join(out)
行數E, 格數E = (3, 4)

def 通道們(動, 角s):
    k = -1
    out = []
    前 = -1
    for a, g in zip(動, 角s):
        if g[0] == '行首':
            k += 1
            ch = -1
        elif g[0] == 'neg/1':
            ch = 前
        else:
            i = g[1]
            ch = k * 格數E + i if 0 <= k < 行數E and i < 格數E else -1
        out.append(ch)
        前 = ch
    return out

def 標目標(動, 角s, L):
    tg = [[0] * (行數E * 格數E) for _ in range(L)]
    for a, ch in zip(動, 通道們(動, 角色們(動))):
        if ch < 0:
            continue
        if a[0] == '數' and a[1] < L:
            tg[a[1]][ch] = 1
        elif a[0] == '指' and a[1] < L:
            tg[a[1]][ch] = 1
            for j in range(a[1] + 1, min(a[2], L - 1) + 1):
                tg[j][ch] = 2
    return tg
_給出動 = set('give gives gave given giving sell sells sold selling pay pays paid paying lend lends lent lending hand hands handed donate donates donated send sends sent sending deliver delivers delivered distribute distributed share shared offer offered'.split())
_收入動 = set('receive receives received receiving get gets got gotten getting buy buys bought buying take takes took taken taking borrow borrows borrowed borrowing collect collected'.split())
_略過 = set('the a an his her their its my our your this that these those some all'.split())
_助動 = set('has have had did does do will would then also now just'.split())

def 提示(inp):
    low, 碼 = (inp['low'], inp['碼'])
    n = len(low)
    動 = [1 if w in _給出動 else 2 if w in _收入動 else 0 for w in low]
    角 = [0] * n
    for k in range(n):
        if not 碼[k] or 碼[k][0] not in 'PO':
            continue
        j, 見 = (k - 1, 0)
        while j >= 0 and k - j <= 4 and (low[j] in _略過 or 碼[j] == 碼[k] or low[j] in ('and', ',')):
            j -= 1
        if j >= 0 and k - j <= 4 and (low[j] in ('from', 'to')):
            角[k] = 1 if low[j] == 'from' else 2
            continue
        if j >= 0 and 動[j] == 1 and (k - j <= 3):
            角[k] = 2
            continue
        j2 = k + 1
        while j2 < n and low[j2] in _助動:
            j2 += 1
        if j2 < n and 動[j2]:
            角[k] = 1 if 動[j2] == 1 else 2
    return list(zip(動, 角))
時序 = {'start': 0, 'before': 1, '-': 2, 'already': 3, 'after': 3, 'later': 3, 'now': 4, 'end': 4}

def R合法(行們):
    已 = set()
    for k, l in enumerate(行們):
        t = 樹(l)
        if isinstance(t, str):
            continue
        定 = None
        if t[0] != 'ask' and t[1] and isinstance(t[1][-1], str) and re.fullmatch('r\\d+', t[1][-1]):
            定 = t[1][-1]
        引 = list(原子們(t))
        if 定:
            引 = 引[:-1]
        for a in 引:
            if re.fullmatch('r\\d+', a) and a not in 已:
                return (False, f'第 {k + 1} 行引用 {a.upper()}，但前面沒有定義')
        if 定:
            if 定 in 已:
                return (False, f'第 {k + 1} 行重複定義 {定.upper()}')
            已.add(定)
    return (True, '')

def 時間序(行們):

    def 時(l):
        t = 樹(l)
        if isinstance(t, str):
            return 2
        if t[0] == 'ask':
            return 9
        a = t[1]
        tag = a[3] if t[0] in ('have', 'change') and len(a) == 4 else '-'
        return 時序.get(tag, 2)
    return sorted(行們, key=時)

def rd(f):
    return [json.loads(x) for x in Path(f).read_text(encoding='utf-8').splitlines() if x.strip()]

def 金行(r):
    if 'completion' in r:
        return [寫(樹(l.strip())) for l in r['completion'].split('\n') if l.strip()]
    return [寫(樹(l.strip())) for l in r['gold'] if l.strip()]

def 程式狀態():
    ps = rd(P線)
    return ({(p['題'], p['句號']): p['判'] for p in ps}, {p['原句'].strip().lower(): p['判'] for p in ps})
隔離統計 = {}

def 題鍵(prompt):
    return ' '.join(拆題(prompt)[0].casefold().split())

def 取資料(seed=354, n_train=500):
    鍵, 文 = 程式狀態()
    ev, 全 = ([], [])
    評題 = set()
    for 集, f in (('dev', 'dev.jsonl'), ('v2', 'v2.jsonl')):
        for r in rd(資料夾 / f):
            評題.add(題鍵(r['prompt']))
            g = 金行(r)
            if not 在範圍(g):
                continue
            st = 鍵.get((r['pid'], r['n']), '無')
            x = {'set': 集, 'pid': r['pid'], 'n': r['n'], 'kind': r.get('kind', ''), 'prompt': r['prompt'], 'gold': g, '程式': st}
            全.append(x)
            if st in ('沒讀', '讀錯'):
                ev.append(x)
    評句 = {拆題(x['prompt'])[1].strip().lower() for x in 全}
    池 = []
    統 = {'train_noSyn總句': 0, '整題重疊句(全部train)': 0, '整題重疊題(全部train)': set(), '舊池(逐句去重)': 0, '舊池中整題重疊句': 0, '舊池中整題重疊題': set(), '新池': 0, '評題數': len(評題)}
    for r in rd(資料夾 / 'train_noSyn.jsonl'):
        統['train_noSyn總句'] += 1
        重 = 題鍵(r['prompt']) in 評題
        if 重:
            統['整題重疊句(全部train)'] += 1
            統['整題重疊題(全部train)'].add(題鍵(r['prompt']))
        g = 金行(r)
        s = 拆題(r['prompt'])[1].strip().lower()
        if not 在範圍(g) or s in 評句 or 文.get(s) == '一致':
            continue
        統['舊池(逐句去重)'] += 1
        if 重:
            統['舊池中整題重疊句'] += 1
            統['舊池中整題重疊題'].add(題鍵(r['prompt']))
            continue
        統['新池'] += 1
        池.append({'set': 'train', 'pid': r['key'], 'n': 0, 'prompt': r['prompt'], 'gold': g, '程式': 文.get(s, '無')})
    for k in ('整題重疊題(全部train)', '舊池中整題重疊題'):
        統[k] = len(統[k])
    隔離統計.clear()
    隔離統計.update(統)
    random.Random(seed).shuffle(池)
    return (池[:n_train], ev, 全, len(池))

def 寫隔離收據(池, 評):
    import hashlib

    def sh(b):
        return hashlib.sha256(b).hexdigest()
    收 = {'整題隔離': dict(隔離統計), '輸入SHA256': {f: sh((資料夾 / f).read_bytes()) for f in ('train_noSyn.jsonl', 'dev.jsonl', 'v2.jsonl')}, 'P線SHA256': sh(P線.read_bytes()), '槽位.py SHA256': sh(Path(__file__).read_bytes()), '新訓練池pid清單SHA256': sh('\n'.join(sorted((str(r['pid']) for r in 池))).encode('utf-8')), '評分集pid清單SHA256': sh('\n'.join(sorted((f"{r['pid']}#{r['n']}" for r in 評))).encode('utf-8'))}
    (HERE / '結果_整題隔離.json').write_text(json.dumps(收, ensure_ascii=False, indent=1), encoding='utf-8')
    return 收

def 覆蓋(碼表, 列們, 臂):
    同, 無缺, 缺計 = (0, 0, collections.Counter())
    for r in 列們:
        inp = 輸入(r['prompt'])
        動, 缺 = 編(r['gold'], inp, 碼表, 臂)
        同 += 解(動, inp) == r['gold']
        無缺 += not 缺
        for x in 缺:
            缺計['數' if 是數(x) else '名'] += 1
    n = max(1, len(列們))
    return {'句數': len(列們), '來回字串全同%': round(100 * 同 / n, 1), '無未讀%': round(100 * 無缺 / n, 1), '缺': dict(缺計)}

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else '建表'
    tr, ev, 全, n池 = 取資料(n_train=10 ** 9)
    if cmd == '建表':
        表 = 建碼表(tr)
        碼表檔.write_text(json.dumps(表, ensure_ascii=False, indent=1), encoding='utf-8')
        print(json.dumps(寫隔離收據(tr, ev), ensure_ascii=False, indent=1))
        print(f"範圍內 train 池 {n池}、eval（程式沒讀／讀錯）{len(ev)}、eval 全範圍 {len(全)}；原子頁 {len(表['原'])}")
        out = {k: {臂: 覆蓋(表, rows, 臂) for 臂 in ('B', 'C')} for k, rows in (('train池', tr), ('eval', ev))}
        print(json.dumps(out, ensure_ascii=False, indent=1))
        (HERE / '結果_覆蓋.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    elif cmd == '例':
        表 = 載碼表()
        for r in tr + ev:
            if str(r['pid']).startswith(sys.argv[2]):
                inp = 輸入(r['prompt'])
                print('句：', 拆題(r['prompt'])[1])
                print('網路看到：', 顯示輸入(inp))
                print('代號表：', inp['表'], inp['片'])
                print('金卡：', r['gold'])
                for 臂 in ('B', 'C'):
                    動, 缺 = 編(r['gold'], inp, 表, 臂)
                    print(f'臂{臂}：', 顯示(動, inp), '→', 解(動, inp), '缺', 缺)
                break
if __name__ == '__main__':
    main()
